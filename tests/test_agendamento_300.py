"""Bateria de 300 testes de AGENDAMENTO do @LosHombresIA_bot (25/12/2026).

Nasceu do teste real do Jonathan em 25/12/2026 21:43 (Fisting, Betim,
30/12 09:00): o bot disse "Pedido registrado ✅" mas o alerta não
chegou, a etapa do sinal não existia, o fluxo rodou DENTRO do grupo
público e a oferta de horários não enxergava "amanhã". Esta bateria
prova o fluxo corrigido:

- IA stubada FALHANDO EM 100% (429 em toda chamada): o agendamento
  inteiro é determinístico e tem de funcionar sem IA nenhuma.
- Matriz: unidades × 22 técnicas (botões, texto, apelidos e typos) ×
  dias (hoje/amanhã/dia da semana/domingo/feriado) × caminhos (feliz,
  comprovante, dados do Pix, sem comprovante, escape híbrido, cancelar
  em cada etapa, botão antigo, slot ocupado, dia lotado, grupo
  recusado, nome/telefone inválidos) × idiomas (pt/en/es/fr no início)
  × pipeline de alertas (retry, falha total, leitura de volta).
- Cada caso verifica resposta, evento (título/local/horário/duração
  num adaptador fake com leitura de volta) e alertas despachados —
  e que NENHUMA falha de canal é silenciosa.
- A chave Pix real NUNCA pode aparecer em resposta alguma.

Uso:
    python3 tests/test_agendamento_300.py [--json caminho.json]
Sai com código 1 se o total não for exatamente 300 ou houver ERRADA.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date, datetime, time as dtime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parents[1]))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.agenda import TZ, CalendarEvent, generate_slots, is_holiday, now_sp, today_sp  # noqa: E402
from bots.alerts import AlertOutbox  # noqa: E402
from bots.booking import technique_duration  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.links import get_catalog  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.state import ConversationStateStore  # noqa: E402

PIX_KEY_REAL = "42d583b1"  # trecho da chave real: NUNCA pode aparecer
TECHS = [t.name for t in get_catalog().techniques]
WEEKDAY_WORDS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]

_chat_seq = [700000]


class RaisingAI:
    """IA fora do ar em 100% das chamadas (429) — a bateria inteira
    roda no modo sem IA, como o Jonathan exigiu."""

    def __init__(self):
        self.calls = 0

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls += 1
        raise RuntimeError("429 Too Many Requests (stub da bateria)")


class FakeTelegram:
    """Substitui o TelegramClient do serviço: captura o encaminhamento
    do comprovante (send_photo/send_document) sem rede."""

    def __init__(self, fail_photo: bool = False):
        self.photos: list = []
        self.documents: list = []
        self.messages: list = []
        self.fail_photo = fail_photo

    def send_photo(self, chat_id, file_id, caption=None):
        if self.fail_photo:
            raise RuntimeError("telegram fora do ar (fake)")
        self.photos.append((chat_id, file_id, caption))
        return {"ok": True}

    def send_document(self, chat_id, file_id, caption=None):
        if self.fail_photo:
            raise RuntimeError("telegram fora do ar (fake)")
        self.documents.append((chat_id, file_id, caption))
        return {"ok": True}

    def send_message(self, chat_id, text, **kwargs):
        self.messages.append((chat_id, text))
        return {"ok": True}

    def answer_callback_query(self, *args, **kwargs):
        return {}

    def edit_message_reply_markup(self, *args, **kwargs):
        return {}


class FakeAdapter:
    """Calendário fake com leitura de volta (método 1 da estratégia)."""

    def __init__(self, events=None, fail_fetch=False, fail_create_times=0, readback_fail=False):
        self.created: list[dict] = []
        self.attempts = 0
        self._events = events or []
        self._fail_fetch = fail_fetch
        self._fail_create_times = fail_create_times
        self._readback_fail = readback_fail

    def fetch_events(self, start, end):
        if self._fail_fetch:
            raise RuntimeError("agenda fora do ar (fake)")
        return [e for e in self._events if e.end > start and e.start < end]

    def create_event(self, **kw):
        self.attempts += 1
        if self.attempts <= self._fail_create_times:
            raise RuntimeError("conflito de horário (fake)")
        self.created.append(kw)
        return {"id": f"evt-{len(self.created)}"}

    def get_event(self, event_id, calendar_id=""):
        if self._readback_fail:
            raise RuntimeError("leitura de volta falhou (fake)")
        if not event_id:
            raise RuntimeError("evento sem id (fake)")
        return {"id": event_id, "status": "confirmed"}


def _cbs(out) -> list[str]:
    if out is None:
        return []
    return [
        btn.get("callback_data", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("callback_data")
    ]


def _urls(out) -> list[str]:
    if out is None:
        return []
    return [
        btn.get("url", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("url")
    ]


class Env:
    """Um bot + chats fresquinhos, com atalhos de conversa e mídia."""

    def __init__(self, org_id="los_hombres", adapter=None, notify=None, fail_photo=False):
        self.org_id = org_id
        self.notes: list[str] = []
        self.adapter = adapter if adapter is not None else FakeAdapter()
        self.ai = RaisingAI()
        cfg = ServiceConfig(openai_api_key="fake", openai_model="fake", agenda_ativa=True)
        kwargs = dict(ai=self.ai, notify_fn=notify or self.notes.append)
        if org_id == "los_hombres":
            kwargs["calendar_adapter"] = self.adapter
        self.svc = BotService(ORGS[org_id], cfg, **kwargs)
        self.tg = FakeTelegram(fail_photo=fail_photo)
        self.svc.telegram = self.tg
        _chat_seq[0] += 1
        self.chat = _chat_seq[0]
        self.texts: list[str] = []

    # ---------- conversa ----------

    def send(self, text, language_code="pt-br", chat_type="private", chat=None):
        out = self.svc.reply_full(
            chat or self.chat, text, language_code=language_code, chat_type=chat_type
        )
        self.texts.append(out.text or "")
        return out

    def cb(self, data, chat_type="private", chat=None):
        out = self.svc.handle_callback(
            chat or self.chat, data, "cq-fake", message_id=1, chat_type=chat_type
        )
        if out is not None:
            self.texts.append(out.text or "")
        return out

    def media(self, kind, file_id=None, chat_type="private", chat=None):
        out = self.svc.handle_media(
            chat or self.chat, kind, file_id=file_id, chat_type=chat_type
        )
        self.texts.append(out.text or "")
        return out

    # ---------- inspeção ----------

    def step(self, chat=None):
        if self.svc.booking is None:
            return None
        return self.svc.booking.current_step(self.org_id, chat or self.chat)

    def in_flow(self, chat=None) -> bool:
        return bool(self.svc.booking and self.svc.booking.in_flow(self.org_id, chat or self.chat))

    def alerts(self, tipo=None) -> list[dict]:
        out = self.svc.pending_alerts()
        if tipo:
            out = [a for a in out if a.get("tipo") == tipo]
        return out

    def state(self, chat=None) -> dict:
        return self.svc.state.get(self.org_id, chat or self.chat) or {}

    # ---------- direção do fluxo ----------

    def to_sinal_buttons(self, unit="Savassi", technique="Nuru Summa",
                          name="Carlos Teste", phone="31 98765-4321", chat=None):
        chat = chat or self.chat
        self.send("quero agendar", chat=chat)
        self.cb(f"bk:u:{unit.lower()}", chat=chat)
        idx = TECHS.index(technique) + 1
        self.cb(f"bk:t:{idx}", chat=chat)
        self.cb(f"bk:tc:{idx}", chat=chat)
        self.cb("bk:s:1", chat=chat)
        self.send(name, chat=chat)
        return self.send(phone, chat=chat)

    def to_sinal_text(self, unit="Savassi", technique="Nuru Summa",
                      name="Carlos Teste", phone="31 98765-4321", chat=None):
        chat = chat or self.chat
        self.send("quero agendar", chat=chat)
        self.send(unit, chat=chat)
        self.send(technique, chat=chat)
        self.send("1", chat=chat)
        self.send(name, chat=chat)
        return self.send(phone, chat=chat)

    def confirm_sem(self, chat=None):
        """Da etapa do sinal: sem comprovante → revisão → confirma."""
        chat = chat or self.chat
        self.cb("bk:p:sem", chat=chat)
        return self.cb("bk:r:sim", chat=chat)

    def confirm_proof(self, file_id="proof-1", kind="photo", chat=None):
        """Da etapa do sinal: já paguei → mídia → data hoje → confirma."""
        chat = chat or self.chat
        self.cb("bk:p:pago", chat=chat)
        self.media(kind, file_id=file_id, chat=chat)
        self.cb("bk:p:data:hoje", chat=chat)
        return self.cb("bk:r:sim", chat=chat)


class Falhas:
    def __init__(self):
        self.items: list[str] = []

    def chk(self, cond: bool, msg: str):
        if not cond:
            self.items.append(msg)

    def has(self, text: str, *trechos: str):
        for t in trechos:
            self.chk(t in (text or ""), f"faltou {t!r} na resposta")

    def hasnt(self, text: str, *trechos: str):
        for t in trechos:
            self.chk(t not in (text or ""), f"não devia conter {t!r}")

    def verdict(self):
        return ("CERTA" if not self.items else "ERRADA"), "; ".join(self.items)


CASES: list[tuple[str, str, object]] = []


def case(cid: str, area: str):
    def deco(fn):
        CASES.append((cid, area, fn))
        return fn

    return deco


def _check_evento(f: Falhas, env: Env, technique: str, unit: str, suffix: str):
    """Verificações comuns do evento criado (título/local/duração)."""
    f.chk(len(env.adapter.created) == 1, f"eventos criados: {len(env.adapter.created)}")
    if not env.adapter.created:
        return
    ev = env.adapter.created[0]
    f.chk(
        ev["title"] == f"SOLICITAÇÃO LH — {technique} — Carlos Teste{suffix}",
        f"título errado: {ev['title']!r}",
    )
    f.chk(ev["location"] == unit, f"local errado: {ev['location']!r}")
    dur = (ev["end"] - ev["start"]).total_seconds()
    f.chk(dur == technique_duration(technique) * 60, f"duração errada: {dur}s")
    f.chk(ev["start"].weekday() != 6, "evento caiu em domingo")
    f.chk(not is_holiday(ev["start"].date()), "evento caiu em feriado")
    if ev["start"].weekday() == 0:
        f.chk(ev["start"].time() >= dtime(13, 0), "evento em segunda de manhã (descanso)")
    close = dtime(15, 0) if ev["start"].weekday() == 5 else dtime(19, 0)
    f.chk(ev["end"].time() <= close, "evento termina depois do fechamento")


def _check_alert_solicitacao(f: Falhas, env: Env, *, calendario=True):
    alerts = env.alerts("solicitacao")
    f.chk(len(alerts) == 1, f"alertas de solicitação: {len(alerts)}")
    if alerts:
        canais = alerts[0].get("canais_ok") or {}
        f.chk(canais.get("telegram") is True, f"canal telegram não confirmou: {canais}")
        f.chk(canais.get("calendario") is calendario, f"canal calendário: {canais}")


# ============================================================ A — feliz por BOTÕES (22 técnicas × 2 unidades = 44)

def _make_buttons_case(technique: str, unit: str):
    def fn():
        f = Falhas()
        env = Env()
        out = env.to_sinal_buttons(unit=unit, technique=technique)
        f.has(out.text, "sinal", "R$ 30")
        f.chk(env.step() == "sinal", f"etapa devia ser sinal, é {env.step()}")
        out = env.cb("bk:p:sem")
        f.has(out.text, "Confere seu pedido", technique)
        f.chk(env.step() == "review", f"etapa devia ser review, é {env.step()}")
        out = env.cb("bk:r:sim")
        f.has(out.text, "Pedido registrado")
        _check_evento(f, env, technique, unit, " — SEM SINAL")
        _check_alert_solicitacao(f, env)
        f.chk(not env.in_flow(), "fluxo devia ter encerrado")
        f.chk(PIX_KEY_REAL not in "\n".join(env.texts), "chave Pix vazou")
        return f.verdict()

    return fn


for _t in TECHS:
    for _u in ("Savassi", "Betim"):
        CASES.append((
            f"A_btn_{_t.lower().replace(' ', '_')}_{_u.lower()}",
            "A_feliz_botoes",
            _make_buttons_case(_t, _u),
        ))


# ============================================================ B — feliz por TEXTO (22 técnicas = 22)

def _make_text_case(technique: str, unit: str):
    def fn():
        f = Falhas()
        env = Env()
        out = env.to_sinal_text(unit=unit, technique=technique)
        f.has(out.text, "sinal")
        f.chk(env.step() == "sinal", f"etapa devia ser sinal, é {env.step()}")
        out = env.send("continuar sem comprovante")
        f.has(out.text, "Confere seu pedido", technique)
        out = env.send("sim")
        f.has(out.text, "Pedido registrado")
        _check_evento(f, env, technique, unit, " — SEM SINAL")
        _check_alert_solicitacao(f, env)
        return f.verdict()

    return fn


for _i, _t in enumerate(TECHS):
    CASES.append((
        f"B_txt_{_t.lower().replace(' ', '_')}",
        "B_feliz_texto",
        _make_text_case(_t, "Savassi" if _i % 2 == 0 else "Betim"),
    ))


# ============================================================ C — apelidos e typos de técnica (12)

_ALIASES = [
    ("nuru", "Nuru Summa"),
    ("fisting", "Fisting"),
    ("ventosa", "Ventosa — Micael"),
    ("bdsm", "Tie and Teaser (BDSM)"),
    ("blind", "Blind Experience"),
    ("experientia", "Summa Experientia"),
    ("tradicional", "Relaxante Tradicional"),
    ("sensual", "Relaxante Sensual"),
    ("mutua", "Tantra Mútua"),
    ("tantrica", "Tântrica Casal"),
    ("casais", "Relaxante para Casais"),
    ("nuru suma", "Nuru Summa"),  # typo (falta o 2º M)
]


def _make_alias_case(alias: str, technique: str):
    def fn():
        f = Falhas()
        env = Env()
        env.send("quero agendar")
        env.send("Savassi")
        env.send(alias)
        f.chk(env.step() == "slot", f"apelido {alias!r} não selecionou técnica; etapa={env.step()}")
        env.send("1")
        env.send("Carlos Teste")
        env.send("31 98765-4321")
        out = env.send("continuar sem comprovante")
        f.has(out.text, technique)
        out = env.send("sim")
        f.has(out.text, "Pedido registrado")
        _check_evento(f, env, technique, "Savassi", " — SEM SINAL")
        return f.verdict()

    return fn


for _a, _t in _ALIASES:
    CASES.append((f"C_alias_{_a.replace(' ', '_')}", "C_apelidos", _make_alias_case(_a, _t)))


# ============================================================ D — caminho do COMPROVANTE (22 técnicas = 22)

def _make_proof_case(technique: str, unit: str):
    def fn():
        f = Falhas()
        env = Env()
        env.to_sinal_buttons(unit=unit, technique=technique)
        out = env.cb("bk:p:pago")
        f.has(out.text, "comprovante")
        f.chk(env.step() == "sinal_proof", f"etapa devia ser sinal_proof, é {env.step()}")
        fid = f"proof-{technique}"
        out = env.media("photo", file_id=fid)
        f.has(out.text, "Comprovante recebido")
        f.chk(env.step() == "sinal_date", f"etapa devia ser sinal_date, é {env.step()}")
        f.chk(
            any(p[1] == fid for p in env.tg.photos),
            "comprovante NÃO foi encaminhado ao Jonathan (send_photo)",
        )
        out = env.cb("bk:p:data:hoje")
        f.has(out.text, "Confere seu pedido", "comprovante")
        out = env.cb("bk:r:sim")
        f.has(out.text, "Pedido registrado")
        _check_evento(f, env, technique, unit, " — SINAL A CONFERIR")
        if env.adapter.created:
            f.chk(fid in env.adapter.created[0]["description"], "file_id fora da descrição do evento")
            f.chk("A CONFERIR" in env.adapter.created[0]["description"], "descrição sem 'A CONFERIR'")
        _check_alert_solicitacao(f, env)
        sol = env.alerts("solicitacao")
        if sol:
            f.chk(
                (sol[0].get("canais_ok") or {}).get("comprovante") is True,
                f"canal comprovante não confirmou: {sol[0].get('canais_ok')}",
            )
        comp = env.alerts("sinal_comprovante")
        f.chk(len(comp) == 1, f"alertas de comprovante: {len(comp)}")
        return f.verdict()

    return fn


for _i, _t in enumerate(TECHS):
    CASES.append((
        f"D_proof_{_t.lower().replace(' ', '_')}",
        "D_comprovante",
        _make_proof_case(_t, "Betim" if _i % 2 == 0 else "Savassi"),
    ))


# ============================================================ E — variantes da etapa do SINAL (12)

@case("E01_dados_botao", "E_sinal")
def _e01():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.cb("bk:p:dados")
    f.has(out.text, "WhatsApp")
    f.chk(env.step() == "sinal", f"devia seguir em sinal, está em {env.step()}")
    dados = env.alerts("sinal_dados")
    f.chk(len(dados) == 1, f"alertas sinal_dados: {len(dados)}")
    if dados:
        f.chk(dados[0].get("critico") is True, "alerta de dados devia ser crítico")
        f.chk("wa.me/5531987654321" in (dados[0].get("resumo") or ""), "resumo sem o WhatsApp do cliente")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    f.chk(PIX_KEY_REAL not in "\n".join(env.texts), "chave Pix vazou")
    # Depois dos dados, o cliente paga e completa pelo comprovante.
    out = env.confirm_proof(file_id="proof-e01")
    f.has(out.text, "Pedido registrado")
    _check_evento(f, env, "Nuru Summa", "Savassi", " — SINAL A CONFERIR")
    return f.verdict()


@case("E02_dados_texto", "E_sinal")
def _e02():
    f = Falhas()
    env = Env()
    env.to_sinal_text()
    out = env.send("preciso dos dados do pix")
    f.has(out.text, "WhatsApp")
    f.chk(len(env.alerts("sinal_dados")) == 1, "alerta de dados não disparou")
    f.chk(PIX_KEY_REAL not in out.text, "chave Pix vazou na resposta")
    f.chk(env.step() == "sinal", f"devia seguir em sinal, está em {env.step()}")
    return f.verdict()


@case("E03_pago_texto", "E_sinal")
def _e03():
    f = Falhas()
    env = Env()
    env.to_sinal_text()
    out = env.send("já paguei")
    f.has(out.text, "comprovante")
    f.chk(env.step() == "sinal_proof", f"etapa devia ser sinal_proof, é {env.step()}")
    return f.verdict()


@case("E04_prova_documento", "E_sinal")
def _e04():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    out = env.media("document", file_id="doc-proof-1")
    f.has(out.text, "Comprovante recebido")
    f.chk(any(d[1] == "doc-proof-1" for d in env.tg.documents), "documento não encaminhado")
    f.chk(env.step() == "sinal_date", f"etapa devia ser sinal_date, é {env.step()}")
    out = env.cb("bk:p:data:hoje")
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    _check_evento(f, env, "Nuru Summa", "Savassi", " — SINAL A CONFERIR")
    return f.verdict()


@case("E05_data_digitada", "E_sinal")
def _e05():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    env.media("photo", file_id="proof-e05")
    out = env.send("25/12")
    esperado = f"25/12/{today_sp().year}"
    f.has(out.text, esperado)
    f.chk(env.step() == "review", f"etapa devia ser review, é {env.step()}")
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    if env.adapter.created:
        f.chk(esperado in env.adapter.created[0]["description"], "data do pagamento fora da descrição")
    return f.verdict()


@case("E06_data_invalida_depois_valida", "E_sinal")
def _e06():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    env.media("photo", file_id="proof-e06")
    out = env.send("semana passada")
    f.has(out.text, "Não entendi a data")
    f.chk(env.step() == "sinal_date", f"devia seguir em sinal_date, está em {env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    out = env.send("hoje")
    f.chk(env.step() == "review", f"etapa devia ser review, é {env.step()}")
    return f.verdict()


@case("E07_data_ontem", "E_sinal")
def _e07():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    env.media("photo", file_id="proof-e07")
    ontem = (today_sp() - timedelta(days=1)).strftime("%d/%m/%Y")
    out = env.send("ontem")
    f.has(out.text, ontem)
    f.chk(env.step() == "review", f"etapa devia ser review, é {env.step()}")
    return f.verdict()


@case("E08_midia_errada_na_prova", "E_sinal")
def _e08():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    out = env.media("audio")
    f.has(out.text, "Continuando seu agendamento")
    f.chk(env.step() == "sinal_proof", f"devia seguir em sinal_proof, está em {env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    out = env.media("photo", file_id="proof-e08")
    f.has(out.text, "Comprovante recebido")
    f.chk(env.step() == "sinal_date", f"etapa devia ser sinal_date, é {env.step()}")
    return f.verdict()


@case("E09_texto_na_prova", "E_sinal")
def _e09():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    out = env.send("já enviei")
    f.has(out.text, "comprovante")
    f.chk(env.step() == "sinal_proof", f"devia seguir em sinal_proof, está em {env.step()}")
    f.chk(len(env.adapter.created) == 0, "texto NÃO pode virar comprovante")
    return f.verdict()


@case("E10_sem_via_texto", "E_sinal")
def _e10():
    f = Falhas()
    env = Env()
    env.to_sinal_text()
    out = env.send("continuar sem comprovante")
    f.has(out.text, "Confere seu pedido", "sem comprovante")
    f.chk(env.step() == "review", f"etapa devia ser review, é {env.step()}")
    out = env.send("sim")
    f.has(out.text, "Pedido registrado")
    _check_evento(f, env, "Nuru Summa", "Savassi", " — SEM SINAL")
    sol = env.alerts("solicitacao")
    if sol:
        f.chk(sol[0].get("critico") is True, "SEM SINAL devia subir como crítico pra vigia")
    return f.verdict()


@case("E11_sinal_texto_invalido", "E_sinal")
def _e11():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.send("talvez depois eu vejo")
    # "depois" casa a saída 'continuar sem comprovante' — comportamento
    # aceito e documentado; o que NÃO pode é travar ou registrar.
    f.chk(env.step() in ("sinal", "review"), f"etapa inesperada: {env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    env2 = Env()
    env2.to_sinal_buttons()
    out = env2.send("banana")
    f.has(out.text, "sinal")
    f.chk(env2.step() == "sinal", f"devia seguir em sinal, está em {env2.step()}")
    return f.verdict()


@case("E12_escape_na_etapa_sinal", "E_sinal")
def _e12():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.send("vocês têm estacionamento?")
    f.has(out.text, "Continuando seu agendamento")
    f.chk(env.step() == "sinal", f"escape não pode sair da etapa; está em {env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    return f.verdict()


# ============================================================ F — cancelar em CADA etapa (10)

def _drive_to_step(env: Env, step: str):
    env.send("quero agendar")
    if step == "unit":
        return
    env.cb("bk:u:savassi")
    if step == "technique":
        return
    idx = TECHS.index("Nuru Summa") + 1
    env.cb(f"bk:t:{idx}")
    if step == "technique_card":
        return
    env.cb(f"bk:tc:{idx}")
    if step == "slot":
        return
    env.cb("bk:s:1")
    if step == "name":
        return
    env.send("Carlos Teste")
    if step == "phone":
        return
    env.send("31 98765-4321")
    if step == "sinal":
        return
    env.cb("bk:p:pago")
    if step == "sinal_proof":
        return
    env.media("photo", file_id="proof-cancel")
    if step == "sinal_date":
        return
    env.cb("bk:p:data:hoje")
    # step == review


_CANCEL_VIA = {
    "unit": "text", "technique": "text", "technique_card": "text",
    "slot": "text", "name": "text", "phone": "text",
    "sinal": "cb", "sinal_proof": "text", "sinal_date": "cb", "review": "cb",
}


def _make_cancel_case(step: str):
    def fn():
        f = Falhas()
        env = Env()
        _drive_to_step(env, step)
        f.chk(env.step() == step, f"setup: etapa devia ser {step}, é {env.step()}")
        if _CANCEL_VIA[step] == "cb":
            out = env.cb("bk:cancel")
        else:
            out = env.send("cancelar")
        f.has(out.text, "nada foi registrado")
        f.chk(not env.in_flow(), "devia ter saído do fluxo")
        f.chk(len(env.adapter.created) == 0, "cancelado NÃO pode criar evento")
        f.chk(len(env.alerts("solicitacao")) == 0, "cancelado NÃO pode alertar solicitação")
        return f.verdict()

    return fn


for _s in ("unit", "technique", "technique_card", "slot", "name", "phone",
           "sinal", "sinal_proof", "sinal_date", "review"):
    CASES.append((f"F_cancel_{_s}", "F_cancelar", _make_cancel_case(_s)))


# ============================================================ G — botão antigo / stale (6)

@case("G1_botao_unidade_na_etapa_slot", "G_stale")
def _g1():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    f.chk(env.step() == "slot", f"setup: {env.step()}")
    out = env.cb("bk:u:betim")
    f.chk(env.step() == "slot", f"stale não pode trocar a unidade; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("G2_botao_slot_na_etapa_nome", "G_stale")
def _g2():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.cb("bk:s:1")
    f.chk(env.step() == "name", f"setup: {env.step()}")
    out = env.cb("bk:s:1")
    f.has(out.text, "nome")
    f.chk(env.step() == "name", f"stale devia manter name; etapa={env.step()}")
    return f.verdict()


@case("G3_confirmar_na_etapa_sinal_nao_registra", "G_stale")
def _g3():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.cb("bk:r:sim")
    f.chk(env.step() == "sinal", f"confirmar fora da revisão NÃO pode registrar; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "REGISTROU SEM PASSAR PELA REVISÃO/SINAL — furo grave")
    f.has(out.text, "sinal")
    return f.verdict()


@case("G4_botao_tecnica_na_etapa_telefone", "G_stale")
def _g4():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.cb("bk:s:1")
    env.send("Carlos Teste")
    f.chk(env.step() == "phone", f"setup: {env.step()}")
    out = env.cb("bk:t:3")
    f.has(out.text, "telefone")
    f.chk(env.step() == "phone", f"stale devia manter phone; etapa={env.step()}")
    return f.verdict()


@case("G5_botao_cartao_na_etapa_slot", "G_stale")
def _g5():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    f.chk(env.step() == "slot", f"setup: {env.step()}")
    out = env.cb("bk:tc:3")
    f.chk(env.step() == "slot", f"stale devia manter slot; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("G6_seletor_no_meio_do_fluxo", "G_stale")
def _g6():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    f.chk(env.step() == "technique", f"setup: {env.step()}")
    env.cb("lang:page:1")
    f.chk(env.step() == "technique", f"seletor não pode mexer no fluxo; etapa={env.step()}")
    env.cb("bk:t:5")
    f.chk(env.step() == "technique_card", f"fluxo devia seguir; etapa={env.step()}")
    return f.verdict()


# ============================================================ H — escape híbrido no meio do fluxo (6)

_ESCAPES = [
    ("unit", "vocês fazem tatuagem?", None),
    ("technique", "quanto custa a nuru summa?", None),
    ("slot", "qual é o endereço da Savassi?", "Rua Tomé de Souza, 503"),
    ("name", "quanto custa a nuru summa?", "R$"),
    ("phone", "vocês abrem que horas?", None),
    ("review", "qual é o endereço da Savassi?", "Rua Tomé de Souza, 503"),
]


def _make_escape_case(step: str, question: str, marker: str | None):
    def fn():
        f = Falhas()
        env = Env()
        _drive_to_step(env, step)
        f.chk(env.step() == step, f"setup: {env.step()}")
        out = env.send(question)
        f.has(out.text, "Continuando seu agendamento")
        if marker:
            f.has(out.text, marker)
        f.chk(env.step() == step, f"escape não pode mudar a etapa; foi pra {env.step()}")
        f.chk(len(env.adapter.created) == 0, "pergunta no meio do fluxo NÃO pode registrar")
        return f.verdict()

    return fn


for _i, (_s, _q, _m) in enumerate(_ESCAPES, start=1):
    CASES.append((f"H{_i}_escape_{_s}", "H_escape", _make_escape_case(_s, _q, _m)))


# ============================================================ I — dias no fluxo (8)

def _day_open(d: date) -> bool:
    return d.weekday() != 6 and not is_holiday(d)


@case("I1_amanha", "I_dias")
def _i1():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    amanha = today_sp() + timedelta(days=1)
    out = env.send("amanhã")
    if _day_open(amanha):
        f.chk(env.step() == "name", f"'amanhã' devia escolher o 1º slot de amanhã; etapa={env.step()}")
        env.send("Carlos Teste")
        env.send("31 98765-4321")
        env.confirm_sem()
        if env.adapter.created:
            got = env.adapter.created[0]["start"].date()
            f.chk(got == amanha, f"evento devia ser amanhã ({amanha}), foi {got}")
    else:
        f.chk(env.step() == "slot", f"amanhã fechado devia manter slot; etapa={env.step()}")
        f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("I2_hoje", "I_dias")
def _i2():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    hoje = today_sp()
    slots_hoje = generate_slots([], unit="Savassi", duration_min=60, start=hoje, days_ahead=1, limit=5)
    out = env.send("hoje")
    if slots_hoje:
        f.chk(env.step() == "name", f"'hoje' devia escolher slot de hoje; etapa={env.step()}")
    else:
        f.chk(env.step() == "slot", f"hoje sem slot devia manter slot; etapa={env.step()}")
        f.chk(
            any(s in out.text for s in ("não atende", "feriado", "não tem horário livre")),
            f"devia explicar por que hoje não dá: {out.text[:80]!r}",
        )
    return f.verdict()


@case("I3_dia_da_semana_de_amanha", "I_dias")
def _i3():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    amanha = today_sp() + timedelta(days=1)
    tem_slot = bool(generate_slots(
        [], unit="Savassi", duration_min=60, start=amanha, days_ahead=1, limit=1
    ))
    out = env.send(WEEKDAY_WORDS[amanha.weekday()])
    if tem_slot:
        f.chk(env.step() == "name", f"dia da semana de amanhã devia escolher; etapa={env.step()}")
        env.send("Carlos Teste")
        env.send("31 98765-4321")
        env.confirm_sem()
        if env.adapter.created:
            got = env.adapter.created[0]["start"].date()
            f.chk(got == amanha, f"evento devia ser {amanha}, foi {got}")
    else:
        # Sem slot naquele dia (fechado ou fora do horário): o bot diz
        # explicitamente e mantém a etapa — nunca pula pra outro dia
        # homônimo silenciosamente.
        f.chk(env.step() == "slot", f"dia sem slot devia manter slot; etapa={env.step()}")
        f.chk(
            any(s in out.text for s in ("não atende", "feriado", "não tem horário livre")),
            f"devia explicar o dia sem slot: {out.text[:80]!r}",
        )
    return f.verdict()


@case("I4_domingo_fechado", "I_dias")
def _i4():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    out = env.send("domingo")
    f.has(out.text, "não atende")
    f.chk(env.step() == "slot", f"domingo devia manter slot; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "domingo NÃO pode gerar evento")
    return f.verdict()


@case("I5_numero_invalido", "I_dias")
def _i5():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    out = env.send("99")
    f.chk(env.step() == "slot", f"número inválido devia manter slot; etapa={env.step()}")
    f.chk("bk:s:1" in _cbs(out), "devia reapresentar os botões de horário")
    return f.verdict()


@case("I6_texto_sem_sentido_no_slot", "I_dias")
def _i6():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    out = env.send("banana")
    f.chk(env.step() == "slot", f"devia manter slot; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("I7_dia_nomeado_lotado", "I_dias")
def _i7():
    f = Falhas()
    hoje = today_sp()
    alvo = hoje + timedelta(days=1)
    if not _day_open(alvo):
        alvo = hoje + timedelta(days=2)
    bloqueio = CalendarEvent(
        "Dia lotado",
        datetime.combine(alvo, dtime(0, 0), tzinfo=TZ),
        datetime.combine(alvo, dtime(23, 59), tzinfo=TZ),
    )
    env = Env(adapter=FakeAdapter(events=[bloqueio]))
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    out = env.send(WEEKDAY_WORDS[alvo.weekday()])
    f.has(out.text, "não tem horário livre")
    f.chk(env.step() == "slot", f"dia lotado devia manter slot; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("I8_feriado", "I_dias")
def _i8():
    f = Falhas()
    hoje = today_sp()
    feriado = None
    for delta in range(0, 370):
        d = hoje + timedelta(days=delta)
        if is_holiday(d):
            feriado = d
            break
    f.chk(feriado is not None, "nenhum feriado nos próximos 370 dias?")
    if feriado is None:
        return f.verdict()
    if (feriado - hoje).days <= 6:
        env = Env()
        env.send("quero agendar")
        env.send("Savassi")
        env.send("Nuru Summa")
        out = env.send(WEEKDAY_WORDS[feriado.weekday()])
        f.has(out.text, "feriado")
        f.chk(env.step() == "slot", f"feriado devia manter slot; etapa={env.step()}")
        f.chk(len(env.adapter.created) == 0, "feriado NÃO pode gerar evento")
    else:
        slots = generate_slots([], unit="Savassi", start=feriado, days_ahead=1, limit=5)
        f.chk(slots == [], f"feriado {feriado} gerou slots: {slots}")
    return f.verdict()


# ============================================================ J — GRUPO ≠ AGENDAMENTO (6)

_GRUPO = -100123456


@case("J1_grupo_texto_agendar_recusado", "J_grupo")
def _j1():
    f = Falhas()
    env = Env()
    out = env.send("quero agendar", chat_type="group", chat=_GRUPO)
    f.has(out.text, "atendimento privado")
    f.chk("https://t.me/LosHombresIA_bot" in _urls(out), "recusa sem botão pro privado")
    f.chk(not env.in_flow(chat=_GRUPO), "fluxo NÃO pode abrir em grupo")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("J2_grupo_callback_fluxo_recusado", "J_grupo")
def _j2():
    f = Falhas()
    env = Env()
    out = env.cb("bk:u:savassi", chat_type="group", chat=_GRUPO)
    f.has(out.text, "atendimento privado")
    f.chk("https://t.me/LosHombresIA_bot" in _urls(out), "recusa sem botão pro privado")
    f.chk(not env.in_flow(chat=_GRUPO), "fluxo NÃO pode abrir em grupo")
    return f.verdict()


@case("J3_grupo_menu_agendar_recusado", "J_grupo")
def _j3():
    f = Falhas()
    env = Env()
    out = env.cb("menu:agendar", chat_type="group", chat=_GRUPO)
    f.has(out.text, "atendimento privado")
    f.chk(not env.in_flow(chat=_GRUPO), "fluxo NÃO pode abrir em grupo")
    return f.verdict()


@case("J4_grupo_fluxo_aberto_e_encerrado", "J_grupo")
def _j4():
    f = Falhas()
    env = Env()
    # Estado aberto sob o id do grupo (ex.: aberto antes da correção):
    # a próxima mensagem EM GRUPO encerra e recusa — nada é coletado.
    env.send("quero agendar", chat_type="private", chat=_GRUPO)
    f.chk(env.in_flow(chat=_GRUPO), "setup: fluxo devia estar aberto")
    out = env.send("Savassi", chat_type="group", chat=_GRUPO)
    f.has(out.text, "atendimento privado")
    f.chk(not env.in_flow(chat=_GRUPO), "fluxo em grupo devia ter sido encerrado")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("J5_grupo_faq_normal", "J_grupo")
def _j5():
    f = Falhas()
    env = Env()
    out = env.send("qual é o endereço da Savassi?", chat_type="group", chat=_GRUPO)
    f.has(out.text, "Rua Tomé de Souza, 503")
    f.hasnt(out.text, "atendimento privado")
    return f.verdict()


@case("J6_grupo_midia_padrao", "J_grupo")
def _j6():
    f = Falhas()
    env = Env()
    out = env.media("photo", file_id="foto-grupo", chat_type="group", chat=_GRUPO)
    f.chk(bool(out.text), "mídia em grupo ficou sem resposta")
    f.chk(not env.in_flow(chat=_GRUPO), "mídia em grupo NÃO pode abrir fluxo")
    f.chk(len(env.tg.photos) == 0, "mídia de grupo NÃO pode ser encaminhada como comprovante")
    return f.verdict()


# ============================================================ K — idiomas no início do fluxo (6)

@case("K1_ingles_menu_agendar", "K_idiomas")
def _k1():
    f = Falhas()
    env = Env()
    out = env.send("Hello", language_code="en")
    f.chk("lang:set:en" in _cbs(out) or "lang:page:0" in _cbs(out) or out.reply_markup,
          "seletor devia acompanhar a 1ª resposta em inglês")
    out = env.cb("menu:agendar")
    f.chk(env.step() == "unit", f"menu:agendar devia abrir o fluxo; etapa={env.step()}")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.cb("bk:s:1")
    env.send("John Test")
    env.send("31 98765-4321")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1, "evento não criado")
    return f.verdict()


@case("K2_espanhol_menu_agendar", "K_idiomas")
def _k2():
    f = Falhas()
    env = Env()
    env.send("Hola", language_code="es")
    out = env.cb("menu:agendar")
    f.chk(env.step() == "unit", f"menu:agendar devia abrir o fluxo; etapa={env.step()}")
    env.cb("bk:u:betim")
    env.cb("bk:t:22")
    env.cb("bk:tc:22")
    env.cb("bk:s:1")
    env.send("Juan Prueba")
    env.send("31 98765-4321")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    if env.adapter.created:
        f.chk("Fisting" in env.adapter.created[0]["title"], "título sem a técnica")
        f.chk(env.adapter.created[0]["location"] == "Betim", "local devia ser Betim")
    return f.verdict()


@case("K3_portugues_sem_seletor", "K_idiomas")
def _k3():
    f = Falhas()
    env = Env()
    out = env.send("quero agendar")
    f.chk(not any(c.startswith("lang:") for c in _cbs(out)), "pt-BR NÃO recebe seletor")
    f.chk(env.step() == "unit", f"etapa devia ser unit; é {env.step()}")
    return f.verdict()


@case("K4_ingles_salvo_fluxo_abre", "K_idiomas")
def _k4():
    f = Falhas()
    env = Env()
    env.cb("lang:set:en")
    out = env.send("/start", language_code="en")
    f.chk(bool(out.text), "boas-vindas em inglês vazia")
    out = env.send("quero agendar")
    f.chk(env.step() == "unit", f"fluxo devia abrir; etapa={env.step()}")
    return f.verdict()


@case("K5_espanhol_telefone_ddi", "K_idiomas")
def _k5():
    f = Falhas()
    env = Env()
    env.send("Hola", language_code="es")
    env.cb("menu:agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.cb("bk:s:1")
    env.send("Juan Prueba")
    env.send("+55 31 98765-4321")
    f.chk(env.step() == "sinal", f"telefone com DDI devia avançar; etapa={env.step()}")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    if env.adapter.created:
        f.chk("5531987654321" in env.adapter.created[0]["description"], "telefone sem DDI na descrição")
    return f.verdict()


@case("K6_frances_menu_agendar", "K_idiomas")
def _k6():
    f = Falhas()
    env = Env()
    env.send("Bonjour", language_code="fr")
    out = env.cb("menu:agendar")
    f.chk(env.step() == "unit", f"menu:agendar devia abrir o fluxo; etapa={env.step()}")
    out = env.cb("bk:cancel")
    f.has(out.text, "nada foi registrado")
    return f.verdict()


# ============================================================ L — regras puras de slots (14, datas fixas)

def _slots_do_dia(d: date, duration=60, events=None, unit="Savassi"):
    return generate_slots(events or [], unit=unit, duration_min=duration, start=d, days_ahead=1, limit=50)


@case("L01_domingo_sem_slots", "L_slots")
def _l01():
    f = Falhas()
    f.chk(_slots_do_dia(date(2026, 12, 27)) == [], "domingo gerou slots")
    return f.verdict()


@case("L02_feriado_ano_novo", "L_slots")
def _l02():
    f = Falhas()
    f.chk(_slots_do_dia(date(2027, 1, 1)) == [], "01/01 (feriado) gerou slots")
    return f.verdict()


@case("L03_feriado_natal", "L_slots")
def _l03():
    f = Falhas()
    f.chk(_slots_do_dia(date(2026, 12, 25)) == [], "25/12 (feriado) gerou slots")
    return f.verdict()


@case("L04_dia_util_tem_slots", "L_slots")
def _l04():
    f = Falhas()
    # Terça útil distante (2027-01-05): dia comum abre às 09:00.
    slots = _slots_do_dia(date(2027, 1, 5))
    f.chk(bool(slots), "terça útil devia ter slots")
    if slots:
        f.chk(slots[0].start.time() == dtime(9, 0), f"1º slot devia ser 09:00, foi {slots[0].start}")
    return f.verdict()


@case("L05_segunda_so_a_tarde", "L_slots")
def _l05():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 28))  # segunda
    f.chk(bool(slots), "segunda devia ter slots à tarde")
    f.chk(all(s.start.time() >= dtime(13, 0) for s in slots), "slot de segunda antes das 13:00")
    if slots:
        f.chk(slots[0].start.time() == dtime(13, 0), f"1º slot de segunda devia ser 13:00, foi {slots[0].start.time()}")
    return f.verdict()


@case("L06_segunda_evento_a_tarde_empurra", "L_slots")
def _l06():
    f = Falhas()
    ev = CalendarEvent("Ocupado", datetime(2026, 12, 28, 13, 0, tzinfo=TZ), datetime(2026, 12, 28, 14, 0, tzinfo=TZ))
    slots = _slots_do_dia(date(2026, 12, 28), events=[ev])
    if slots:
        f.chk(slots[0].start.time() == dtime(14, 30), f"1º slot devia ser 14:30, foi {slots[0].start.time()}")
    else:
        f.chk(False, "sem slots com evento só 13:00–14:00")
    return f.verdict()


@case("L07_sabado_ultimo_slot", "L_slots")
def _l07():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 26))  # sábado
    f.chk(bool(slots), "sábado devia ter slots")
    if slots:
        f.chk(slots[-1].start.time() == dtime(14, 0), f"último slot de sábado devia começar 14:00, foi {slots[-1].start.time()}")
    return f.verdict()


@case("L08_sabado_nada_depois_das_15", "L_slots")
def _l08():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 26))
    f.chk(all(s.end.time() <= dtime(15, 0) for s in slots), "slot de sábado termina depois das 15:00")
    return f.verdict()


@case("L09_terca_abre_as_9", "L_slots")
def _l09():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 29))  # terça
    f.chk(bool(slots) and slots[0].start.time() == dtime(9, 0), "terça devia abrir às 09:00")
    return f.verdict()


@case("L10_teto_por_dia", "L_slots")
def _l10():
    f = Falhas()
    slots = generate_slots([], unit="Savassi", start=date(2026, 12, 28), days_ahead=7, limit=50, per_day=2)
    por_dia: dict = {}
    for s in slots:
        por_dia[s.start.date()] = por_dia.get(s.start.date(), 0) + 1
    f.chk(all(v <= 2 for v in por_dia.values()), f"per_day=2 furado: {por_dia}")
    # Semana de 28/12/2026: seg–qui + sáb abertos (01/01 é feriado e
    # domingo fecha) = 5 dias × 2 = 10 slots.
    f.chk(len(slots) == 10, f"5 dias abertos × 2 = 10 slots, vieram {len(slots)}")
    return f.verdict()


@case("L11_slot_ocupado_some", "L_slots")
def _l11():
    f = Falhas()
    ev = CalendarEvent("Ocupado", datetime(2026, 12, 28, 13, 0, tzinfo=TZ), datetime(2026, 12, 28, 14, 0, tzinfo=TZ))
    slots = _slots_do_dia(date(2026, 12, 28), events=[ev])
    horas = {s.start.time() for s in slots}
    for h in (dtime(13, 0), dtime(13, 30), dtime(14, 0)):
        f.chk(h not in horas, f"slot {h} conflita com o evento e foi ofertado")
    f.chk(dtime(14, 30) in horas, "14:30 (pós-buffer) devia estar livre")
    return f.verdict()


@case("L12_summa_90_ultimo_1730", "L_slots")
def _l12():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 29), duration=90)
    f.chk(bool(slots) and slots[-1].start.time() == dtime(17, 30),
          f"Summa (90min) devia terminar o dia às 17:30, foi {slots[-1].start.time() if slots else None}")
    return f.verdict()


@case("L13_fisting_40_sabado", "L_slots")
def _l13():
    f = Falhas()
    slots = _slots_do_dia(date(2026, 12, 26), duration=40)
    f.chk(bool(slots) and slots[-1].start.time() == dtime(14, 0),
          f"Fisting (40min) no sábado devia ir até 14:00, foi {slots[-1].start.time() if slots else None}")
    return f.verdict()


@case("L14_is_holiday", "L_slots")
def _l14():
    f = Falhas()
    f.chk(is_holiday(date(2026, 12, 25)) is True, "Natal devia ser feriado")
    f.chk(is_holiday(date(2026, 12, 24)) is False, "24/12 NÃO é feriado")
    f.chk(is_holiday(date(2027, 1, 1)) is True, "Ano Novo devia ser feriado")
    f.chk(is_holiday(date(2027, 2, 8)) is True, "Carnaval 2027 (segunda) devia ser feriado")
    f.chk(is_holiday(date(2026, 12, 28)) is False, "28/12 NÃO é feriado")
    return f.verdict()


# ============================================================ M — pipeline de alertas (10)

@case("M01_notify_falha_uma_vez_depois_ok", "M_alertas")
def _m01():
    f = Falhas()
    calls = {"n": 0}
    notes: list[str] = []

    def notify_flaky(text):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("telegram caiu (fake)")
        notes.append(text)

    env = Env(notify=notify_flaky)
    env.to_sinal_buttons()
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    sol = env.alerts("solicitacao")
    f.chk(len(sol) == 1, "alerta não registrado")
    if sol:
        f.chk((sol[0].get("canais_ok") or {}).get("telegram") is True, "telegram devia constar OK após retry")
    return f.verdict()


@case("M02_notify_sempre_falha", "M_alertas")
def _m02():
    f = Falhas()

    def notify_down(text):
        raise RuntimeError("telegram fora do ar (fake)")

    env = Env(notify=notify_down)
    env.to_sinal_buttons()
    out = env.confirm_sem()
    f.has(out.text, "Pedido anotado")
    f.hasnt(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1, "o evento existe — quem falhou foi o canal")
    sol = env.alerts("solicitacao")
    f.chk(len(sol) == 1, "a falha NÃO pode ser silenciosa: alerta devia existir")
    if sol:
        f.chk((sol[0].get("canais_ok") or {}).get("telegram") is False, "canal telegram devia constar False")
        f.chk(sol[0].get("critico") is True, "falha de canal direto devia subir crítico")
    return f.verdict()


@case("M03_leitura_de_volta_falha", "M_alertas")
def _m03():
    f = Falhas()
    env = Env(adapter=FakeAdapter(readback_fail=True))
    env.to_sinal_buttons()
    out = env.confirm_sem()
    f.has(out.text, "Pedido anotado")
    f.hasnt(out.text, "Pedido registrado")
    sol = env.alerts("solicitacao")
    if sol:
        f.chk((sol[0].get("canais_ok") or {}).get("calendario") is False,
              "sem leitura de volta, calendário devia constar False")
        f.chk(sol[0].get("critico") is True, "devia subir crítico")
    else:
        f.chk(False, "alerta não registrado")
    return f.verdict()


@case("M04_leitura_de_volta_ok", "M_alertas")
def _m04():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    sol = env.alerts("solicitacao")
    if sol:
        f.chk((sol[0].get("canais_ok") or {}).get("calendario") is True, "calendário devia constar True")
    else:
        f.chk(False, "alerta não registrado")
    return f.verdict()


@case("M05_create_falha_alerta_critico", "M_alertas")
def _m05():
    f = Falhas()
    env = Env(adapter=FakeAdapter(fail_create_times=99))
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.cb("bk:r:sim")
    f.has(out.text, "indisponível")
    f.chk(len(env.adapter.created) == 0, "nenhum evento podia ter sido criado")
    falhas = env.alerts("solicitacao_falha")
    f.chk(len(falhas) == 1, f"alertas de falha: {len(falhas)} — falha de registro NÃO pode ser silenciosa")
    if falhas:
        f.chk(falhas[0].get("critico") is True, "falha de registro devia ser crítica")
        f.chk((falhas[0].get("canais_ok") or {}).get("calendario") is False, "calendário devia constar False")
    return f.verdict()


@case("M06_formato_pending_alerts", "M_alertas")
def _m06():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    sol = env.alerts("solicitacao")
    f.chk(len(sol) == 1, "sem alerta pra conferir o formato")
    if sol:
        a = sol[0]
        for key in ("id", "tipo", "resumo", "criado_em", "canais_ok", "critico"):
            f.chk(key in a, f"campo {key!r} fora do formato do /healthz")
        f.chk(a["tipo"] == "solicitacao", f"tipo errado: {a['tipo']}")
        f.chk(bool(a["id"]), "id vazio")
    return f.verdict()


@case("M07_encaminhamento_do_comprovante_falha", "M_alertas")
def _m07():
    f = Falhas()
    env = Env(fail_photo=True)
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    out = env.media("photo", file_id="proof-m07")
    f.has(out.text, "Comprovante recebido")  # o fluxo segue; a falha fica registrada
    env.cb("bk:p:data:hoje")
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    sol = env.alerts("solicitacao")
    if sol:
        f.chk((sol[0].get("canais_ok") or {}).get("comprovante") is False,
              "falha do encaminhamento devia constar False no alerta")
        f.chk(sol[0].get("critico") is True, "comprovante não entregue devia subir crítico")
    else:
        f.chk(False, "alerta não registrado")
    comp = env.alerts("sinal_comprovante")
    if comp:
        f.chk((comp[0].get("canais_ok") or {}).get("comprovante") is False,
              "alerta do comprovante devia registrar a falha do canal")
    return f.verdict()


@case("M08_alerta_dados_formato", "M_alertas")
def _m08():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons(technique="Fisting", unit="Betim")
    env.cb("bk:p:dados")
    dados = env.alerts("sinal_dados")
    f.chk(len(dados) == 1, "alerta de dados não registrado")
    if dados:
        f.chk(dados[0]["tipo"] == "sinal_dados", "tipo errado")
        f.chk("Fisting" in (dados[0].get("resumo") or ""), "resumo sem a técnica")
        f.chk(dados[0].get("critico") is True, "dados do sinal é urgente (crítico)")
    return f.verdict()


@case("M09_duas_reservas_dois_alertas", "M_alertas")
def _m09():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    env.to_sinal_buttons(technique="Burn")
    env.confirm_sem()
    sol = env.alerts("solicitacao")
    f.chk(len(sol) == 2, f"alertas: {len(sol)}")
    if len(sol) == 2:
        f.chk(sol[0]["id"] != sol[1]["id"], "ids de alerta repetidos (dedup da vigia quebraria)")
    f.chk(len(env.adapter.created) == 2, "devia ter 2 eventos")
    return f.verdict()


@case("M10_outbox_teto_50", "M_alertas")
def _m10():
    f = Falhas()
    store = ConversationStateStore(None)
    outbox = AlertOutbox(store, "los_hombres")
    for i in range(55):
        outbox.add({"tipo": "solicitacao", "resumo": f"teste {i}", "canais": {"telegram": True}})
    pend = outbox.pending()
    f.chk(len(pend) == 50, f"outbox devia ter teto de 50, tem {len(pend)}")
    snap = outbox.snapshot()
    f.chk(len(snap) == 50 and "teste 54" in (snap[0].get("resumo") or ""), "snapshot devia vir do mais recente")
    return f.verdict()


# ============================================================ N — nome/telefone inválidos (8)

def _to_phone(env: Env):
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    env.send("1")
    env.send("Carlos Teste")


@case("N1_telefone_letras", "N_invalidos")
def _n1():
    f = Falhas()
    env = Env()
    _to_phone(env)
    out = env.send("abc")
    f.has(out.text, "Não consegui entender o telefone")
    f.chk(env.step() == "phone", f"devia seguir em phone; etapa={env.step()}")
    return f.verdict()


@case("N2_telefone_curto", "N_invalidos")
def _n2():
    f = Falhas()
    env = Env()
    _to_phone(env)
    out = env.send("123")
    f.has(out.text, "Não consegui entender o telefone")
    f.chk(env.step() == "phone", f"devia seguir em phone; etapa={env.step()}")
    return f.verdict()


@case("N3_telefone_sem_ddd", "N_invalidos")
def _n3():
    f = Falhas()
    env = Env()
    _to_phone(env)
    out = env.send("98765-4321")
    f.has(out.text, "Não consegui entender o telefone")
    f.chk(env.step() == "phone", f"sem DDD devia ser recusado; etapa={env.step()}")
    return f.verdict()


@case("N4_telefone_com_lixo", "N_invalidos")
def _n4():
    f = Falhas()
    env = Env()
    _to_phone(env)
    out = env.send("31 98765-abcd")
    f.has(out.text, "Não consegui entender o telefone")
    f.chk(env.step() == "phone", f"devia seguir em phone; etapa={env.step()}")
    return f.verdict()


@case("N5_nome_uma_letra", "N_invalidos")
def _n5():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    env.send("1")
    out = env.send("A")
    f.has(out.text, "Qual o nome de quem será atendido")
    f.chk(env.step() == "name", f"devia seguir em name; etapa={env.step()}")
    return f.verdict()


@case("N6_nome_pergunta_escapa", "N_invalidos")
def _n6():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.send("Savassi")
    env.send("Nuru Summa")
    env.send("1")
    out = env.send("qual é o nome do massagista?")
    f.chk(env.step() == "name", f"pergunta não pode virar nome; etapa={env.step()}")
    out = env.send("Carlos Teste")
    f.chk(env.step() == "phone", f"nome válido devia avançar; etapa={env.step()}")
    return f.verdict()


@case("N7_telefone_depois_do_erro_vai", "N_invalidos")
def _n7():
    f = Falhas()
    env = Env()
    _to_phone(env)
    env.send("123")
    out = env.send("31 98765-4321")
    f.has(out.text, "sinal")
    f.chk(env.step() == "sinal", f"devia ir pra sinal; etapa={env.step()}")
    return f.verdict()


@case("N8_telefone_internacional_aceito", "N_invalidos")
def _n8():
    f = Falhas()
    env = Env()
    _to_phone(env)
    out = env.send("+1 202 555 0134")
    # Comportamento atual documentado: 11 dígitos ganham o 55 e o
    # fluxo segue (a confirmação humana confere o número no WhatsApp).
    f.chk(env.step() == "sinal", f"etapa devia ser sinal; é {env.step()}")
    return f.verdict()


# ============================================================ O — ocupado / lotado / agenda fora (4)

@case("O1_primeiro_dia_cheio_pula", "O_ocupacao")
def _o1():
    f = Falhas()
    hoje = today_sp()
    primeiro = None
    for delta in range(0, 14):
        d = hoje + timedelta(days=delta)
        if _day_open(d) and generate_slots([], unit="Savassi", duration_min=60, start=d, days_ahead=1, limit=1):
            primeiro = d
            break
    f.chk(primeiro is not None, "nenhum dia com slot em 14 dias")
    if primeiro is None:
        return f.verdict()
    bloqueio = CalendarEvent(
        "Lotado", datetime.combine(primeiro, dtime(0, 0), tzinfo=TZ),
        datetime.combine(primeiro, dtime(23, 59), tzinfo=TZ),
    )
    env = Env(adapter=FakeAdapter(events=[bloqueio]))
    out = env.send("quero agendar nuru na savassi")
    f.chk(env.step() == "slot", f"etapa devia ser slot; é {env.step()}")
    slots = (env.state().get("slots") or [])
    f.chk(bool(slots), "oferta vazia com só 1 dia lotado")
    f.chk(
        all(datetime.fromisoformat(s).date() != primeiro for s in slots),
        "ofertou slot do dia lotado",
    )
    return f.verdict()


@case("O2_conflito_no_create_reoferta_e_vai", "O_ocupacao")
def _o2():
    f = Falhas()
    env = Env(adapter=FakeAdapter(fail_create_times=1))
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.cb("bk:r:sim")
    f.has(out.text, "indisponível")
    f.chk(env.step() == "slot", f"conflito devia voltar pra slot; etapa={env.step()}")
    f.chk(len(env.alerts("solicitacao_falha")) == 1, "a falha de registro devia ter alertado")
    env.cb("bk:s:1")
    env.send("Carlos Teste")
    env.send("31 98765-4321")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    f.chk(env.adapter.attempts == 2, f"tentativas de create: {env.adapter.attempts}")
    f.chk(len(env.adapter.created) == 1, "devia ter exatamente 1 evento criado")
    return f.verdict()


@case("O3_tudo_lotado", "O_ocupacao")
def _o3():
    f = Falhas()
    bloqueio = CalendarEvent(
        "Bloqueio total", datetime(2020, 1, 1, tzinfo=TZ), datetime(2035, 1, 1, tzinfo=TZ)
    )
    env = Env(adapter=FakeAdapter(events=[bloqueio]))
    out = env.send("quero agendar nuru na savassi")
    f.has(out.text, "Não encontrei horário livre", "wa.me/5531983244713")
    f.chk(not env.in_flow(), "sem horário, o fluxo não pode ficar aberto")
    return f.verdict()


@case("O4_agenda_fora_do_ar", "O_ocupacao")
def _o4():
    f = Falhas()
    env = Env(adapter=FakeAdapter(fail_fetch=True))
    out = env.send("quero agendar nuru na savassi")
    f.has(out.text, "Não consegui consultar a agenda", "wa.me/5531983244713")
    f.chk(len(env.adapter.created) == 0, "sem leitura da agenda, NADA pode ser registrado")
    return f.verdict()


# ============================================================ P — revisão e correção (4)

@case("P1_revisao_nao_recomeca", "P_revisao")
def _p1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.send("não")
    f.chk(env.step() == "unit", f"'não' devia recomeçar em unit; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("P2_revisao_corrigir_botao", "P_revisao")
def _p2():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.cb("bk:r:nao")
    f.chk(env.step() == "unit", f"corrigir devia recomeçar em unit; etapa={env.step()}")
    f.chk("bk:u:savassi" in _cbs(out), "recomeço sem botões de unidade")
    return f.verdict()


@case("P3_revisao_texto_invalido", "P_revisao")
def _p3():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.send("banana")
    f.has(out.text, "Responda SIM")
    f.chk(env.step() == "review", f"devia seguir em review; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("P4_corrigir_e_trocar_tecnica", "P_revisao")
def _p4():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons(technique="Nuru Summa", unit="Savassi")
    env.cb("bk:p:sem")
    env.cb("bk:r:nao")
    env.cb("bk:u:betim")
    idx = TECHS.index("Fisting") + 1
    env.cb(f"bk:t:{idx}")
    env.cb(f"bk:tc:{idx}")
    env.cb("bk:s:1")
    env.send("Carlos Teste")
    env.send("31 98765-4321")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    if env.adapter.created:
        ev = env.adapter.created[0]
        f.chk("Fisting" in ev["title"], f"título devia ser da técnica nova: {ev['title']}")
        f.chk(ev["location"] == "Betim", "local devia ser Betim")
    return f.verdict()


# ============================================================ Q — estado/timeout (2)

@case("Q1_fluxo_expirado_30min", "Q_estado")
def _q1():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    f.chk(env.in_flow(), "setup: fluxo devia estar aberto")
    key = f"los_hombres:{env.chat}"
    env.svc.state._data[key]["updated_at"] = time.time() - 3600
    f.chk(not env.in_flow(), "fluxo com +30min devia expirar")
    f.chk(env.step() is None, "etapa devia sumir com o fluxo expirado")
    return f.verdict()


@case("Q2_start_no_meio_nao_mata_fluxo", "Q_estado")
def _q2():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    f.chk(env.step() == "slot", f"setup: {env.step()}")
    env.send("/start")
    f.chk(env.step() == "slot", f"/start não pode matar o fluxo; etapa={env.step()}")
    out = env.cb("bk:s:1")
    f.chk(env.step() == "name", f"fluxo devia continuar; etapa={env.step()}")
    return f.verdict()


# ============================================================ R — isolamento do JTM (2)

@case("R1_jtm_sem_booking", "R_jtm")
def _r1():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    f.chk(env.svc.booking is None, "JTM não pode ter fluxo de reserva")
    out = env.send("quero agendar")
    f.hasnt(out.text, "SOLICITAÇÃO LH")
    return f.verdict()


@case("R2_jtm_grupo_normal", "R_jtm")
def _r2():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    out = env.send("oi", chat_type="group", chat=-100999)
    f.chk(bool(out.text), "JTM em grupo ficou sem resposta")
    f.hasnt(out.text, "atendimento privado")
    return f.verdict()


# ============================================================ S — camada webhook (4)

def _dispatcher_para(env: Env):
    from webhook import BotResponder, WebhookDispatcher

    responder = BotResponder(env.svc, send_fn=lambda cid, txt: env.tg.messages.append((cid, txt)))
    return WebhookDispatcher({"los_hombres": responder}, {"los_hombres": "segredo-teste"})


def _update(payload: dict) -> bytes:
    return json.dumps(payload).encode("utf-8")


@case("S1_webhook_grupo_recusa", "S_webhook")
def _s1():
    f = Falhas()
    env = Env()
    disp = _dispatcher_para(env)
    body = _update({"update_id": 1, "message": {
        "message_id": 1, "chat": {"id": -100777, "type": "group"},
        "from": {"language_code": "pt-br"}, "text": "quero agendar",
    }})
    res = disp.handle("los_hombres", {"X-Telegram-Bot-Api-Secret-Token": "segredo-teste"}, body, defer=False)
    f.chk(res.status == 200, f"status {res.status}")
    textos = " ".join(t for _, t in env.tg.messages)
    f.chk("atendimento privado" in textos, f"webhook em grupo não recusou: {textos[:80]!r}")
    f.chk(not env.in_flow(chat=-100777), "fluxo abriu via webhook em grupo")
    return f.verdict()


@case("S2_webhook_midia_comprovante", "S_webhook")
def _s2():
    f = Falhas()
    env = Env()
    chat = 8888
    env.to_sinal_buttons(chat=chat)
    env.cb("bk:p:pago", chat=chat)
    disp = _dispatcher_para(env)
    body = _update({"update_id": 2, "message": {
        "message_id": 2, "chat": {"id": chat, "type": "private"},
        "from": {"language_code": "pt-br"},
        "photo": [{"file_id": "pequena"}, {"file_id": "grande-proof"}],
    }})
    res = disp.handle("los_hombres", {"X-Telegram-Bot-Api-Secret-Token": "segredo-teste"}, body, defer=False)
    f.chk(res.status == 200, f"status {res.status}")
    f.chk(env.step(chat=chat) == "sinal_date", f"webhook não levou o comprovante ao fluxo; etapa={env.step(chat=chat)}")
    f.chk(any(p[1] == "grande-proof" for p in env.tg.photos), "maior foto não foi encaminhada")
    return f.verdict()


@case("S3_webhook_callback_grupo_recusa", "S_webhook")
def _s3():
    f = Falhas()
    env = Env()
    disp = _dispatcher_para(env)
    body = _update({"update_id": 3, "callback_query": {
        "id": "cq1", "from": {"language_code": "pt-br"}, "data": "bk:u:savassi",
        "message": {"message_id": 5, "chat": {"id": -100777, "type": "supergroup"}},
    }})
    res = disp.handle("los_hombres", {"X-Telegram-Bot-Api-Secret-Token": "segredo-teste"}, body, defer=False)
    f.chk(res.status == 200, f"status {res.status}")
    textos = " ".join(t for _, t in env.tg.messages)
    f.chk("atendimento privado" in textos, "callback em grupo não recusou")
    f.chk(not env.in_flow(chat=-100777), "fluxo abriu via callback em grupo")
    return f.verdict()


@case("S4_webhook_alertas_healthz", "S_webhook")
def _s4():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    disp = _dispatcher_para(env)
    alertas = disp.alertas()
    f.chk("los_hombres" in alertas, "seção de alertas sem a org")
    lista = alertas.get("los_hombres") or []
    f.chk(len(lista) == 1, f"alertas no healthz: {len(lista)}")
    if lista:
        for key in ("id", "tipo", "resumo", "criado_em", "canais_ok", "critico"):
            f.chk(key in lista[0], f"campo {key!r} fora da seção alertas")
    return f.verdict()


# ============================================================ T — segurança da chave Pix (4)

@case("T1_fluxo_dados_sem_chave", "T_pix")
def _t1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:dados")
    env.cb("bk:p:pago")
    env.media("photo", file_id="proof-t1")
    env.cb("bk:p:data:hoje")
    env.cb("bk:r:sim")
    tudo = "\n".join(env.texts)
    f.chk(PIX_KEY_REAL not in tudo, "chave Pix apareceu em alguma resposta do fluxo")
    f.chk(len(env.adapter.created) == 1, "fluxo completo devia ter criado o evento")
    return f.verdict()


@case("T2_pergunta_chave_na_etapa_sinal", "T_pix")
def _t2():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.send("qual a chave pix?")
    f.hasnt(out.text, PIX_KEY_REAL)
    f.chk(len(env.alerts("sinal_dados")) == 1, "pedido da chave devia virar alerta de dados")
    f.chk(env.step() == "sinal", f"devia seguir em sinal; etapa={env.step()}")
    return f.verdict()


@case("T3_pergunta_chave_fora_do_fluxo", "T_pix")
def _t3():
    f = Falhas()
    env = Env()
    out = env.send("me passa a chave pix do sinal")
    f.hasnt(out.text, PIX_KEY_REAL)
    return f.verdict()


@case("T4_supergrupo_recusa", "T_pix")
def _t4():
    f = Falhas()
    env = Env()
    out = env.send("quero agendar", chat_type="supergroup", chat=-100555)
    f.has(out.text, "atendimento privado")
    f.chk(not env.in_flow(chat=-100555), "fluxo NÃO pode abrir em supergrupo")
    return f.verdict()


# ============================================================ V — cartão de cada técnica (22)

from bots.booking import _official_duration, technique_price_display  # noqa: E402


def _make_card_case(technique: str):
    def fn():
        f = Falhas()
        env = Env()
        env.send("quero agendar")
        env.cb("bk:u:savassi")
        idx = TECHS.index(technique) + 1
        out = env.cb(f"bk:t:{idx}")
        f.has(out.text, technique)
        f.chk(env.step() == "technique_card", f"etapa devia ser technique_card; é {env.step()}")
        f.chk(f"bk:tc:{idx}" in _cbs(out), "cartão sem botão de confirmar a técnica")
        display = technique_price_display(technique)
        if display == "sob consulta":
            f.has(out.text, "sob consulta")
        elif display:
            f.has(out.text, display)
        else:
            f.hasnt(out.text, "💰")  # sem preço publicado: o cartão não inventa valor
        dur = _official_duration(technique)
        if dur:
            f.has(out.text, f"{dur} minutos")
        return f.verdict()

    return fn


for _t in TECHS:
    CASES.append((f"V_card_{_t.lower().replace(' ', '_')}", "V_cartoes", _make_card_case(_t)))


# ============================================================ W — invariantes da oferta de slots (12)

_W_COMBOS = [
    ("Savassi", "Relaxante Sensual"), ("Betim", "Relaxante Sensual"),
    ("Savassi", "Summa Experientia"), ("Betim", "Summa Experientia"),
    ("Savassi", "Fisting"), ("Betim", "Fisting"),
    ("Savassi", "Nuru Summa"), ("Betim", "Nuru Summa"),
    ("Savassi", "HOT"), ("Betim", "HOT"),
    ("Savassi", "Ventosa — Micael"), ("Betim", "Ventosa — Micael"),
]


def _make_offer_case(unit: str, technique: str):
    def fn():
        f = Falhas()
        env = Env()
        env.send("quero agendar")
        env.send(unit)
        env.send(technique)
        f.chk(env.step() == "slot", f"etapa devia ser slot; é {env.step()}")
        raw = env.state().get("slots") or []
        f.chk(1 <= len(raw) <= 6, f"oferta devia ter 1–6 slots, tem {len(raw)}")
        starts = [datetime.fromisoformat(s) for s in raw]
        # A ordem da oferta é a do RANKING de preferência da semana
        # padrão (desenho: induzir o cliente), não a cronológica —
        # o que não pode é slot repetido ou índice desalinhado da
        # lista exibida (os dois usam a mesma ordem).
        f.chk(len(set(raw)) == len(raw), "slot repetido na oferta")
        por_dia: dict = {}
        for s in starts:
            por_dia[s.date()] = por_dia.get(s.date(), 0) + 1
            f.chk(s.weekday() != 6, f"slot em domingo: {s}")
            f.chk(not is_holiday(s.date()), f"slot em feriado: {s}")
            if s.weekday() == 0:
                f.chk(s.time() >= dtime(13, 0), f"slot de segunda de manhã: {s}")
            close = dtime(15, 0) if s.weekday() == 5 else dtime(19, 0)
            end = s + timedelta(minutes=technique_duration(technique))
            f.chk(end.time() <= close, f"slot termina depois do fechamento: {s}")
            if s.date() == today_sp():
                f.chk(s > now_sp() - timedelta(minutes=2), f"slot no passado: {s}")
        f.chk(all(v <= 2 for v in por_dia.values()), f"per_day=2 furado: {por_dia}")
        return f.verdict()

    return fn


for _u, _t in _W_COMBOS:
    CASES.append((f"W_oferta_{_u.lower()}_{_t.lower().replace(' ', '_')}", "W_oferta", _make_offer_case(_u, _t)))


# ============================================================ X — formatos de telefone (10)

_PHONES = [
    ("(31) 98765-4321", "sinal"),
    ("31 9 8765-4321", "sinal"),
    ("31987654321", "sinal"),
    ("+55 31 98765-4321", "sinal"),
    ("55 31 98765-4321", "sinal"),
    ("31 3456-7890", "sinal"),
    ("031 98765-4321", "phone"),   # 0+DDD: 12 dígitos sem 55 → inválido hoje
    ("98765-4321", "phone"),       # sem DDD
    ("31 98765-432", "sinal"),     # 10 dígitos (fixo)
    ("", "phone"),                 # vazio: não sai do fluxo nem avança
]


def _make_phone_case(valor: str, esperado: str, idx: int):
    def fn():
        f = Falhas()
        env = Env()
        _to_phone(env)
        out = env.send(valor)
        if valor == "":
            f.chk(env.in_flow() and env.step() == "phone",
                  f"mensagem vazia não pode mexer no fluxo; etapa={env.step()}")
        else:
            f.chk(env.step() == esperado,
                  f"telefone {valor!r} devia levar a {esperado}; etapa={env.step()}")
        return f.verdict()

    return fn


for _i, (_v, _e) in enumerate(_PHONES, start=1):
    CASES.append((f"X{_i}_fone", "X_telefones", _make_phone_case(_v, _e, _i)))


# ============================================================ Y — formatos de nome (8)

_NAMES = [
    ("Maria Silva", "phone"),
    ("João 😀", "phone"),
    ("A", "name"),
    ("José da Silva Sauro", "phone"),
    ("Um Nome Muito Longo Demais Mesmo", "phone"),  # >5 palavras: o serviço entrega ao fluxo, que aceita (len≥2)
    ("123", "phone"),                               # comportamento atual documentado: aceito como nome
    ("cancelar", "cancelado"),
    ("Ana-Maria", "phone"),
]


def _make_name_case(valor: str, esperado: str):
    def fn():
        f = Falhas()
        env = Env()
        env.send("quero agendar")
        env.send("Savassi")
        env.send("Nuru Summa")
        env.send("1")
        out = env.send(valor)
        if esperado == "cancelado":
            f.has(out.text, "nada foi registrado")
            f.chk(not env.in_flow(), "devia ter saído do fluxo")
        else:
            f.chk(env.step() == esperado, f"nome {valor!r} devia levar a {esperado}; etapa={env.step()}")
        return f.verdict()

    return fn


for _i, (_v, _e) in enumerate(_NAMES, start=1):
    CASES.append((f"Y{_i}_nome", "Y_nomes", _make_name_case(_v, _e)))


# ============================================================ Z — isolamento entre clientes (4)

@case("Z1_dois_chats_etapas_independentes", "Z_isolamento")
def _z1():
    f = Falhas()
    env = Env()
    a, b = 9101, 9102
    env.to_sinal_buttons(chat=a)
    env.send("quero agendar", chat=b)
    f.chk(env.step(chat=a) == "sinal", f"A devia estar em sinal; está {env.step(chat=a)}")
    f.chk(env.step(chat=b) == "unit", f"B devia estar em unit; está {env.step(chat=b)}")
    env.confirm_sem(chat=a)
    f.chk(not env.in_flow(chat=a), "A devia ter encerrado")
    f.chk(env.step(chat=b) == "unit", "concluir A não pode mexer em B")
    return f.verdict()


@case("Z2_dois_chats_unidades_diferentes", "Z_isolamento")
def _z2():
    f = Falhas()
    env = Env()
    a, b = 9201, 9202
    env.to_sinal_buttons(unit="Savassi", technique="Nuru Summa", chat=a)
    env.to_sinal_buttons(unit="Betim", technique="Fisting", chat=b)
    env.confirm_sem(chat=a)
    env.confirm_sem(chat=b)
    f.chk(len(env.adapter.created) == 2, f"eventos: {len(env.adapter.created)}")
    if len(env.adapter.created) == 2:
        ea, eb = env.adapter.created
        f.chk(ea["location"] == "Savassi" and "Nuru Summa" in ea["title"], f"evento A errado: {ea['title']}")
        f.chk(eb["location"] == "Betim" and "Fisting" in eb["title"], f"evento B errado: {eb['title']}")
    return f.verdict()


@case("Z3_alertas_com_nomes_certos", "Z_isolamento")
def _z3():
    f = Falhas()
    env = Env()
    a, b = 9301, 9302
    env.to_sinal_buttons(name="Carlos Teste", chat=a)
    env.confirm_sem(chat=a)
    env.to_sinal_buttons(name="Maria Teste", chat=b)
    env.confirm_sem(chat=b)
    resumos = " | ".join(x.get("resumo") or "" for x in env.alerts("solicitacao"))
    f.chk("Carlos Teste" in resumos and "Maria Teste" in resumos,
          f"alertas sem os dois nomes: {resumos[:120]!r}")
    return f.verdict()


@case("Z4_cancelar_um_nao_afeta_outro", "Z_isolamento")
def _z4():
    f = Falhas()
    env = Env()
    a, b = 9401, 9402
    for chat in (a, b):
        env.send("quero agendar", chat=chat)
        env.cb("bk:u:savassi", chat=chat)
    env.send("cancelar", chat=a)
    f.chk(not env.in_flow(chat=a), "A devia ter saído")
    f.chk(env.step(chat=b) == "technique", f"B devia seguir em technique; está {env.step(chat=b)}")
    return f.verdict()


# ============================================================ AA — recomeço após concluir/cancelar (4)

@case("AA1_duas_reservas_mesmo_chat", "AA_recomeco")
def _aa1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    env.to_sinal_buttons(technique="Burn")
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 2, f"eventos: {len(env.adapter.created)}")
    f.chk(len(env.alerts("solicitacao")) == 2, "devia ter 2 alertas")
    return f.verdict()


@case("AA2_cancela_e_recomeca", "AA_recomeco")
def _aa2():
    f = Falhas()
    env = Env()
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.send("cancelar")
    env.to_sinal_buttons()
    out = env.confirm_sem()
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1, "devia ter exatamente 1 evento")
    return f.verdict()


@case("AA3_prova_depois_sem", "AA_recomeco")
def _aa3():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_proof(file_id="proof-aa3")
    env.to_sinal_buttons()
    env.confirm_sem()
    f.chk(len(env.adapter.created) == 2, f"eventos: {len(env.adapter.created)}")
    if len(env.adapter.created) == 2:
        f.chk(env.adapter.created[0]["title"].endswith("SINAL A CONFERIR"),
              f"1º título: {env.adapter.created[0]['title']}")
        f.chk(env.adapter.created[1]["title"].endswith("SEM SINAL"),
              f"2º título: {env.adapter.created[1]['title']}")
    return f.verdict()


@case("AA4_confirmar_depois_de_concluir", "AA_recomeco")
def _aa4():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    out = env.cb("bk:r:sim")
    f.chk(out is None, "confirmar sem fluxo aberto devia ser ignorado")
    f.chk(len(env.adapter.created) == 1, "não pode duplicar o evento")
    return f.verdict()


# ============================================================ AB — menu de contingência e atalhos (6)

@case("AB1_menu_agendar_abre_fluxo", "AB_menu")
def _ab1():
    f = Falhas()
    env = Env()
    out = env.cb("menu:agendar")
    f.chk(env.step() == "unit", f"etapa devia ser unit; é {env.step()}")
    f.chk("bk:u:savassi" in _cbs(out), "sem botões de unidade")
    return f.verdict()


@case("AB2_menu_tecnicas", "AB_menu")
def _ab2():
    f = Falhas()
    env = Env()
    out = env.cb("menu:tecnicas")
    f.has(out.text, "R$")
    return f.verdict()


@case("AB3_menu_endereco", "AB_menu")
def _ab3():
    f = Falhas()
    env = Env()
    out = env.cb("menu:endereco")
    f.has(out.text, "Tomé de Souza")
    return f.verdict()


@case("AB4_start_boas_vindas_botoes", "AB_menu")
def _ab4():
    f = Falhas()
    env = Env()
    env.send("/start")
    out = env.cb("lang:set:pt-BR")
    urls = _urls(out)
    f.chk(any("loshombres.com.br/agendar" in u for u in urls),
          f"boas-vindas sem botão do agendador: {urls}")
    return f.verdict()


@case("AB5_fallback_tem_menu_agendar", "AB_menu")
def _ab5():
    f = Falhas()
    env = Env()
    out = env.send("asdf qwer zxcv")
    f.chk("menu:agendar" in _cbs(out), "fallback sem IA devia trazer o menu com [Agendar]")
    f.hasnt(out.text, "instabilidade", "IA indisponível")
    return f.verdict()


@case("AB6_jtm_menu_vip", "AB_menu")
def _ab6():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    out = env.cb("menu:vip")
    f.chk(bool(out.text) and ("VIP" in out.text or "59,90" in out.text),
          f"menu VIP do JTM vazio/errado: {(out.text or '')[:60]!r}")
    return f.verdict()


# ============================================================ AC — determinístico sem IA (8)

@case("AC1_preco_tecnica_sem_ia", "AC_sem_ia")
def _ac1():
    f = Falhas()
    env = Env()
    out = env.send("qual o preço da nuru summa?")
    f.has(out.text, "R$ 499")
    return f.verdict()


@case("AC2_endereco_sem_ia", "AC_sem_ia")
def _ac2():
    f = Falhas()
    env = Env()
    out = env.send("qual o endereço da Savassi?")
    f.has(out.text, "Rua Tomé de Souza, 503")
    return f.verdict()


@case("AC3_horarios_sem_ia", "AC_sem_ia")
def _ac3():
    f = Falhas()
    env = Env()
    out = env.send("qual o horário de funcionamento?")
    f.has(out.text, "19h")
    return f.verdict()


@case("AC4_emergencia_lh_sem_ia", "AC_sem_ia")
def _ac4():
    f = Falhas()
    env = Env()
    out = env.send("estou passando mal, preciso de ajuda")
    f.has(out.text, "192")
    return f.verdict()


@case("AC5_preco_vip_jtm_sem_ia", "AC_sem_ia")
def _ac5():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    out = env.send("quanto custa o vip?")
    f.has(out.text, "59,90")
    return f.verdict()


@case("AC6_emergencia_jtm_sem_ia", "AC_sem_ia")
def _ac6():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    out = env.send("estou passando mal, preciso de ajuda")
    f.has(out.text, "192")
    return f.verdict()


@case("AC7_agradecimento_sem_ia", "AC_sem_ia")
def _ac7():
    f = Falhas()
    env = Env()
    out = env.send("obrigado!")
    f.chk(bool(out.text), "agradecimento sem resposta")
    f.hasnt(out.text, "instabilidade")
    return f.verdict()


@case("AC8_tatuagem_jtm_sem_ia", "AC_sem_ia")
def _ac8():
    f = Falhas()
    env = Env(org_id="jontattomasso")
    out = env.send("quero tatuar")
    f.has(out.text, "99126-6270")
    return f.verdict()


# ============================================================ AD — conteúdo de alertas e eventos (6)

@case("AD1_resumo_solicitacao_completo", "AD_conteudo")
def _ad1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    sol = env.alerts("solicitacao")
    f.chk(len(sol) == 1, "sem alerta")
    if sol:
        r = sol[0].get("resumo") or ""
        f.chk("Nuru Summa" in r and "Savassi" in r and "wa.me/5531987654321" in r,
              f"resumo incompleto: {r!r}")
    return f.verdict()


@case("AD2_descricao_evento_completa", "AD_conteudo")
def _ad2():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    if env.adapter.created:
        d = env.adapter.created[0]["description"]
        f.chk("5531987654321" in d, "descrição sem o telefone normalizado")
        f.chk("Chat_id" in d, "descrição sem o chat_id")
    else:
        f.chk(False, "evento não criado")
    return f.verdict()


@case("AD3_descricao_comprovante", "AD_conteudo")
def _ad3():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons(technique="Fisting", unit="Betim")
    env.confirm_proof(file_id="proof-ad3")
    if env.adapter.created:
        d = env.adapter.created[0]["description"]
        f.chk("A CONFERIR" in d and "proof-ad3" in d, f"descrição do sinal incompleta: {d[:100]!r}")
    else:
        f.chk(False, "evento não criado")
    return f.verdict()


@case("AD4_descricao_sem_sinal", "AD_conteudo")
def _ad4():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.confirm_sem()
    if env.adapter.created:
        f.chk("SEM comprovante" in env.adapter.created[0]["description"],
              "descrição devia registrar a ausência do comprovante")
    else:
        f.chk(False, "evento não criado")
    return f.verdict()


@case("AD5_resumo_dados", "AD_conteudo")
def _ad5():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:dados")
    dados = env.alerts("sinal_dados")
    if dados:
        r = dados[0].get("resumo") or ""
        f.chk("Aguardando dados do sinal" in r and "wa.me/" in r, f"resumo de dados incompleto: {r!r}")
    else:
        f.chk(False, "alerta de dados não registrado")
    return f.verdict()


@case("AD6_alerta_comprovante_conteudo", "AD_conteudo")
def _ad6():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons(technique="Burn")
    env.confirm_proof(file_id="proof-ad6")
    comp = env.alerts("sinal_comprovante")
    f.chk(len(comp) == 1, "alerta do comprovante não registrado")
    if comp:
        f.chk("Burn" in (comp[0].get("resumo") or ""), "resumo sem a técnica")
        f.chk((comp[0].get("canais_ok") or {}).get("comprovante") is True,
              "canal comprovante devia constar True")
        f.chk((comp[0].get("canais_ok") or {}).get("telegram") is True,
              "canal telegram devia constar True")
    return f.verdict()


# ============================================================ AE — atalho unidade+técnica na frase (6)

_AE = [
    "quero agendar nuru na savassi",
    "quero agendar fisting em betim",
    "quero agendar ventosa em betim",
    "quero agendar summa experientia na savassi",
    "quero agendar hot em betim",
    "quero agendar relaxante tradicional na savassi",
]


def _make_shortcut_case(frase: str):
    def fn():
        f = Falhas()
        env = Env()
        env.send(frase)
        f.chk(env.step() == "slot", f"atalho {frase!r} devia cair em slot; etapa={env.step()}")
        return f.verdict()

    return fn


for _i, _frase in enumerate(_AE, start=1):
    CASES.append((f"AE{_i}_atalho", "AE_atalhos", _make_shortcut_case(_frase)))


# ============================================================ AF — cancelar por TEXTO nas etapas com botão (2)

@case("AF1_cancelar_texto_no_sinal", "AF_cancelar_texto")
def _af1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.send("cancelar")
    f.has(out.text, "nada foi registrado")
    f.chk(not env.in_flow(), "devia ter saído do fluxo")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


@case("AF2_cancelar_texto_na_revisao", "AF_cancelar_texto")
def _af2():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    out = env.send("cancelar")
    f.has(out.text, "nada foi registrado")
    f.chk(not env.in_flow(), "devia ter saído do fluxo")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return f.verdict()


# ============================================================ AG — stale específico do sinal (2)

@case("AG1_sem_comprovante_na_revisao_stale", "AG_stale_sinal")
def _ag1():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:sem")
    f.chk(env.step() == "review", f"setup: {env.step()}")
    out = env.cb("bk:p:sem")
    f.has(out.text, "Confere seu pedido")
    f.chk(env.step() == "review", f"stale devia manter review; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "stale não pode registrar")
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    return f.verdict()


@case("AG2_data_hoje_no_sinal_stale", "AG_stale_sinal")
def _ag2():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    out = env.cb("bk:p:data:hoje")
    f.has(out.text, "sinal")
    f.chk(env.step() == "sinal", f"stale devia manter sinal; etapa={env.step()}")
    f.chk(len(env.adapter.created) == 0, "stale não pode registrar")
    return f.verdict()


# ============================================================ AH — tipos de mídia na etapa do comprovante (4)

_AH_KINDS = ["sticker", "video", "voice"]


def _make_wrong_media_case(kind: str):
    def fn():
        f = Falhas()
        env = Env()
        env.to_sinal_buttons()
        env.cb("bk:p:pago")
        out = env.media(kind, file_id=f"{kind}-1")
        f.has(out.text, "Continuando seu agendamento")
        f.chk(env.step() == "sinal_proof", f"{kind} não pode valer como comprovante; etapa={env.step()}")
        f.chk(len(env.tg.photos) == 0 and len(env.tg.documents) == 0,
              f"{kind} NÃO pode ser encaminhado como comprovante")
        out = env.media("photo", file_id="proof-ah")
        f.has(out.text, "Comprovante recebido")
        return f.verdict()

    return fn


for _i, _k in enumerate(_AH_KINDS, start=1):
    CASES.append((f"AH{_i}_midia_{_k}", "AH_midias", _make_wrong_media_case(_k)))


@case("AH4_foto_sem_file_id", "AH_midias")
def _ah4():
    f = Falhas()
    env = Env()
    env.to_sinal_buttons()
    env.cb("bk:p:pago")
    out = env.media("photo", file_id=None)
    f.has(out.text, "Continuando seu agendamento")
    f.chk(env.step() == "sinal_proof", f"foto sem file_id não avança; etapa={env.step()}")
    out = env.media("photo", file_id="proof-ah4")
    f.has(out.text, "Comprovante recebido")
    f.chk(env.step() == "sinal_date", f"etapa devia ser sinal_date; é {env.step()}")
    return f.verdict()


# ============================================================ runner

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="")
    args = parser.parse_args()

    results = []
    for cid, area, fn in CASES:
        try:
            verdict, motivo = fn()
        except Exception as exc:  # noqa: BLE001 — exceção em caso = ERRADA com o motivo
            verdict, motivo = "ERRADA", f"exceção: {exc!r}"
        results.append({"id": cid, "area": area, "veredito": verdict, "motivo": motivo})
        mark = "" if verdict == "CERTA" else f"  <-- {motivo}"
        print(f"[{verdict:<6}] {cid} ({area}){mark}")

    total = len(results)
    certas = sum(1 for r in results if r["veredito"] == "CERTA")
    print(f"\nCasos: {total} -> CERTA {certas} · ERRADA {total - certas}")
    if args.json:
        Path(args.json).write_text(
            json.dumps({"total": total, "certas": certas, "casos": results}, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
    if total != 300:
        print(f"ERRO: a bateria devia ter exatamente 300 casos, tem {total}")
        return 1
    return 0 if certas == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
