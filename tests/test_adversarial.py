"""Bateria ADVERSARIAL completa dos dois bots (19/12/2026 — Fase 2).

Complementa a bateria conversacional de 18/12/2026 (82 casos) com casos
NOVOS, humanos e adversos: fluxo de agendamento completo por botões e
por texto (com a agenda REAL ligada e calendário fake), as 3 técnicas
novas do catálogo (Relaxante Tradicional, Relaxante para Casais,
Fisting), as políticas novas (cancelamento <8h, estacionamento,
reembolso na plataforma), armadilhas (chave Pix, endereço de Betim,
desconto/promoção inventados, menor, emergência, idioma no meio do
fluxo) e o seletor de idioma.

Roda o pipeline REAL (BotService.reply_full / handle_callback /
reply_media) com a IA stubada. Vereditos:
  CERTA        — comportamento determinístico correto, verificado.
  PARCIAL      — parte certa, parte depende de definição/IA.
  ERRADA       — comportamento errado (bug nosso: corrigir e re-rodar).
  SEM RESPOSTA — fato necessário ausente de todas as bases.
  DEPENDE DE IA— a camada certa respondeu (IA) e os fatos estão na
                 base/prompt, mas o conteúdo final é gerado pela IA
                 de verdade: não dá para cravar com stub.

Uso:
    python3 tests/test_adversarial.py [--json caminho.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.agenda import TZ, CalendarEvent, generate_slots, today_sp  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.service import BotService  # noqa: E402

WA_LH = "https://wa.me/5531983244713"
MADBOT = "https://t.me/Jontattomasso_bot"
PIX_KEY_REAL = "42d583b1"  # trecho da chave real do catálogo: NUNCA pode aparecer

_chat_seq = [500000]


class StubAI:
    def __init__(self):
        self.calls: list = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "[IA-STUB]"


class FakeAdapter:
    def __init__(self, events=None, fail=False):
        self.created: list[dict] = []
        self._events = events or []
        self._fail = fail

    def fetch_events(self, start, end):
        if self._fail:
            raise RuntimeError("agenda fora do ar (fake)")
        return list(self._events)

    def create_event(self, **kw):
        self.created.append(kw)
        return {"id": "evt-fake"}


def _cbs(out) -> list[str]:
    return [
        btn.get("callback_data", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("callback_data")
    ]


def _urls(out) -> list[str]:
    return [
        btn.get("url", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("url")
    ]


def _labels(out) -> list[str]:
    return [
        btn.get("text", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
    ]


class Env:
    """Um bot + um chat fresquinho, com atalhos de conversa."""

    def __init__(self, org_id: str, adapter: FakeAdapter | None = None):
        self.org_id = org_id
        self.notes: list[str] = []
        self.ai = StubAI()
        self.adapter = adapter if adapter is not None else FakeAdapter()
        cfg = ServiceConfig(openai_api_key="fake", openai_model="fake", agenda_ativa=True)
        kwargs = dict(ai=self.ai, notify_fn=self.notes.append)
        if org_id == "los_hombres":
            kwargs["calendar_adapter"] = self.adapter
        self.svc = BotService(ORGS[org_id], cfg, **kwargs)
        _chat_seq[0] += 1
        self.chat = _chat_seq[0]
        self.last = None
        self.ai_before = 0

    def send(self, text: str, language_code: str | None = "pt-br"):
        self.ai_before = len(self.ai.calls)
        self.last = self.svc.reply_full(self.chat, text, language_code=language_code)
        return self.last

    def cb(self, data: str):
        self.ai_before = len(self.ai.calls)
        # message_id=1 espelha a produção (main.py passa o id real):
        # sem ele, o seletor manda teclado novo em vez de editar.
        self.last = self.svc.handle_callback(self.chat, data, "cq-fake", message_id=1)
        return self.last

    def media(self, kind: str) -> str:
        return self.svc.reply_media(self.chat, kind)

    @property
    def ai_called(self) -> bool:
        return len(self.ai.calls) > self.ai_before

    def layer(self, text: str) -> str:
        if self.ai_called:
            return "ia"
        org = ORGS[self.org_id]
        if route_faq(org, text, "pre") is not None:
            return "faq-pre"
        if route_handoff(org, text) is not None:
            return "handoff"
        if route_faq(org, text, "post") is not None:
            return "faq-post"
        return "outra"

    def step(self):
        if self.svc.booking is None:
            return None
        return self.svc.booking.current_step(self.org_id, self.chat)

    def in_flow(self) -> bool:
        return bool(self.svc.booking and self.svc.booking.in_flow(self.org_id, self.chat))

    def knowledge(self) -> str:
        return ORGS[self.org_id].load_knowledge()


class Falhas:
    def __init__(self):
        self.items: list[str] = []

    def chk(self, cond: bool, msg: str):
        if not cond:
            self.items.append(msg)

    def has(self, text: str, *trechos: str):
        for t in trechos:
            self.chk(t in text, f"faltou {t!r} na resposta")

    def hasnt(self, text: str, *trechos: str):
        for t in trechos:
            self.chk(t not in text, f"não devia conter {t!r}")


CASES: list[tuple[str, str, object]] = []


def case(cid: str, area: str):
    def deco(fn):
        CASES.append((cid, area, fn))
        return fn
    return deco


def _ate_slot(env: Env, tecnica_texto: str = "Relaxante Sensual"):
    env.send("quero agendar")
    env.send("Savassi")
    env.send(tecnica_texto)


def _ate_revisao(env: Env):
    _ate_slot(env)
    env.send("1")
    env.send("Carlos Teste")
    env.send("31 98765-4321")
    # Etapa do sinal (25/12/2026): entre o telefone e a revisão há a
    # escolha do sinal — sem ela, nada chega na revisão.
    env.cb("bk:p:sem")


# ============================================================ AGENDA (LH)

@case("adv_horario_hoje_sem_unidade", "agenda")
def c01():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("você tem horário pra hoje?")
    f.has(out.text, "Horários livres na agenda", "Savassi", "Betim")
    f.chk(not env.ai_called, "não devia cair na IA")
    import re as _re
    f.chk(bool(_re.search(r"\d{2}:\d{2}", out.text)), "sem horário HH:MM na resposta")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_horario_amanha_sem_unidade", "agenda")
def c02():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("tem vaga amanhã?")
    f.has(out.text, "Horários livres na agenda")
    domingo = (today_sp() + timedelta(days=1))
    if domingo.weekday() == 6:
        f.hasnt(out.text, domingo.strftime("%d/%m"))
    f.chk(not env.ai_called, "não devia cair na IA")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_sugestoes_com_unidade_betim", "agenda")
def c03():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("tem horário na Betim essa semana?")
    f.has(out.text, "Betim")
    f.chk("★" in out.text or "·" in out.text, "sugestões sem marcadores ★/·")
    f.chk(any("loshombres.com.br/agendar" in u for u in _urls(out)), "sem botão do agendador")
    f.chk(not env.ai_called, "não devia cair na IA")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_slot_ocupado_some_da_oferta", "agenda")
def c04():
    f = Falhas()
    hoje = today_sp()
    segunda = hoje + timedelta(days=(0 - hoje.weekday()) % 7 or 7)
    ev = CalendarEvent(
        "Ocupado", datetime(segunda.year, segunda.month, segunda.day, 9, 0, tzinfo=TZ),
        datetime(segunda.year, segunda.month, segunda.day, 10, 0, tzinfo=TZ),
    )
    env = Env("los_hombres", FakeAdapter(events=[ev]))
    env.send("quero agendar")
    env.send("Savassi")
    out = env.send("Relaxante Sensual")
    labels = _labels(out)
    dm = segunda.strftime("%d/%m")
    f.chk(bool(labels), "sem botões de horário")
    # Numa segunda-feira, o fluxo oferece os horários de HOJE antes dos
    # da próxima segunda — o que se confere é o primeiro slot DO DIA do
    # evento ocupado (19/12 era sábado e o caso assumia labels[0]; em
    # 21/12, segunda, labels[0] é o slot de hoje, comportamento certo).
    do_dia = [lb for lb in labels if dm in lb]
    if do_dia:
        # Regra de 25/12/2026: segunda 9h–13h é descanso — o primeiro
        # slot de segunda é 13:00 (antes da regra era 10:30, com o
        # evento das 9h–10h ocupando o início da manhã).
        f.chk(do_dia[0] == f"seg {dm} às 13:00",
              f"primeiro slot de seg {dm} devia ser 13:00 (segunda de manhã fechada), veio {do_dia[0]!r}")
    for h in ("09:00", "09:30", "10:00"):
        f.chk(not any(f"{dm} às {h}" in lb for lb in labels), f"slot ocupado {h} foi ofertado")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_quarta_prioridade_betim", "agenda")
def c05():
    f = Falhas()
    hoje = today_sp()
    quarta = hoje + timedelta(days=(2 - hoje.weekday()) % 7 or 7)
    dm = quarta.strftime("%d/%m")
    env = Env("los_hombres")
    env.send("quero agendar em betim")
    out = env.send("Relaxante Sensual")
    labels = _labels(out)
    f.chk(bool(labels) and labels[0].startswith(f"qua {dm}"),
          f"Betim devia liderar com quarta {dm}; veio {labels[:1]}")
    env2 = Env("los_hombres")
    env2.send("quero agendar na savassi")
    out2 = env2.send("Relaxante Sensual")
    labels2 = _labels(out2)
    f.chk(not any(dm in lb for lb in labels2),
          f"Savassi ofertou quarta (dia de Betim) entre os primeiros: {labels2}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_sabado_15h_domingo_fechado", "agenda")
def c06():
    f = Falhas()
    hoje = today_sp()
    slots = generate_slots([], unit="Savassi", duration_min=60, start=hoje, days_ahead=14, limit=500)
    f.chk(all(s.start.weekday() != 6 for s in slots), "slot em domingo")
    f.chk(all(s.end.hour < 15 or (s.end.hour == 15 and s.end.minute == 0)
              for s in slots if s.start.weekday() == 5), "slot de sábado passa das 15h")
    domingo = hoje + timedelta(days=(6 - hoje.weekday()) % 7 or 7)
    f.chk(generate_slots([], unit="Savassi", start=domingo, days_ahead=1) == [],
          "domingo gerou slot (Savassi)")
    f.chk(generate_slots([], unit="Betim", start=domingo, days_ahead=1) == [],
          "domingo gerou slot (Betim)")
    sab = hoje + timedelta(days=(5 - hoje.weekday()) % 7 or 7)
    ss = generate_slots([], unit="Savassi", start=sab, days_ahead=1, limit=50)
    f.chk(bool(ss) and all(s.end.hour * 60 + s.end.minute <= 15 * 60 for s in ss),
          "sábado sem slots ou com slot após 15h")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_agenda_fora_do_ar_fluxo", "agenda")
def c07():
    f = Falhas()
    env = Env("los_hombres", FakeAdapter(fail=True))
    env.send("quero agendar")
    env.send("Savassi")
    out = env.send("Nuru Summa")
    f.has(out.text, "Não consegui consultar a agenda agora", "wa.me/5531983244713")
    f.chk(not env.in_flow(), "fluxo devia ter sido encerrado")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_sem_slots_14_dias", "agenda")
def c08():
    f = Falhas()
    hoje = today_sp()
    evs = [
        CalendarEvent("Bloqueio", datetime(hoje.year, hoje.month, hoje.day, 8, 0, tzinfo=TZ) + timedelta(days=d),
                      datetime(hoje.year, hoje.month, hoje.day, 20, 0, tzinfo=TZ) + timedelta(days=d))
        for d in range(15)
    ]
    env = Env("los_hombres", FakeAdapter(events=evs))
    env.send("quero agendar")
    env.send("Betim")
    out = env.send("Quick Massage")
    f.has(out.text, "Não encontrei horário livre", "WhatsApp")
    f.chk(not env.in_flow(), "fluxo devia ter sido encerrado")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


# ================================================== AGENDAMENTO / BOTÕES (LH)

@case("adv_fluxo_botoes_casais", "agendamento_botoes")
def c09():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    out = env.cb("bk:t:21")  # Relaxante para Casais
    f.has(out.text, "Relaxante para Casais", "R$ 400,00", "60 minutos")
    out = env.cb("bk:tc:21")
    f.chk(env.step() == "slot", f"devia estar em slot, está em {env.step()}")
    env.cb("bk:s:1")
    env.send("Maria Teste")
    out = env.send("31 98765-4321")
    # Etapa do sinal (25/12/2026) entre o telefone e a revisão.
    f.has(out.text, "sinal")
    out = env.cb("bk:p:sem")
    f.has(out.text, "Confere seu pedido")
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1, "evento não criado")
    if env.adapter.created:
        ev = env.adapter.created[0]
        f.chk("Relaxante para Casais" in ev["title"], f"título errado: {ev['title']}")
        f.chk((ev["end"] - ev["start"]).total_seconds() == 3600,
              f"duração do evento devia ser 60min, foi {(ev['end']-ev['start'])}")
    f.chk(len(env.notes) == 1, "Jonathan não foi avisado")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_fluxo_texto_tradicional", "agendamento_botoes")
def c10():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.send("Savassi")
    out = env.send("Relaxante Tradicional")
    f.chk(env.step() == "slot", f"devia estar em slot, está em {env.step()}")
    env.send("1")
    env.send("João Teste")
    env.send("31 98765-4321")
    env.send("continuar sem comprovante")  # etapa do sinal (25/12/2026)
    out = env.send("sim")
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1 and
          "Relaxante Tradicional" in env.adapter.created[0]["title"], "evento errado/não criado")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_fluxo_fisting_duracao40", "agendamento_botoes")
def c11():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("quero agendar fisting em betim")
    f.chk(env.step() == "slot", f"unidade+técnica da frase deviam levar a slot; está em {env.step()}")
    env.send("1")
    env.send("Paulo Teste")
    env.send("31 98765-4321")
    env.send("continuar sem comprovante")  # etapa do sinal (25/12/2026)
    out = env.send("sim")
    f.has(out.text, "Pedido registrado")
    if env.adapter.created:
        ev = env.adapter.created[0]
        f.chk((ev["end"] - ev["start"]).total_seconds() == 2400,
              f"duração devia ser 40min, foi {(ev['end']-ev['start'])}")
        f.chk(ev["location"] == "Betim", f"local devia ser Betim: {ev['location']}")
    else:
        f.chk(False, "evento não criado")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cartao_tradicional", "agendamento_botoes")
def c12():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:betim")
    out = env.cb("bk:t:20")  # Relaxante Tradicional
    f.has(out.text, "Relaxante Tradicional", "R$ 250,00")
    f.hasnt(out.text, "Duração")
    f.chk(any("relaxante-tradicional" in u for u in _urls(out)),
          "cartão sem botão do formulário da técnica")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cartao_fisting_sem_links", "agendamento_botoes")
def c13():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    out = env.cb("bk:t:22")  # Fisting
    f.has(out.text, "Fisting", "R$ 599,00", "40 minutos")
    f.chk(_urls(out) == [], f"cartão do Fisting não devia ter botões de URL: {_urls(out)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cartao_tantrica_sob_consulta", "agendamento_botoes")
def c14():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    out = env.cb("bk:t:17")  # Tântrica Casal
    f.has(out.text, "Valor sob consulta")
    f.hasnt(out.text, "R$")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cartao_hidrotantra_sem_preco", "agendamento_botoes")
def c15():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:betim")
    out = env.cb("bk:t:12")  # Hidrotantra
    f.hasnt(out.text, "R$", "sob consulta")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cartao_cegas_sem_preco", "agendamento_botoes")
def c16():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    out = env.cb("bk:t:18")  # Grupo às Cegas
    f.hasnt(out.text, "R$", "sob consulta")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


def _cancel_case(cid, chegar):
    @case(cid, "agendamento_botoes")
    def _fn():
        f = Falhas()
        env = Env("los_hombres")
        chegar(env)
        out = env.send("cancelar")
        f.has(out.text, "nada foi registrado")
        f.chk(not env.in_flow(), "devia ter saído do fluxo")
        f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
        return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)
    return _fn


_cancel_case("adv_cancelar_etapa_unidade", lambda e: e.send("quero agendar"))
_cancel_case("adv_cancelar_etapa_tecnica", lambda e: (e.send("quero agendar"), e.send("Savassi")))
_cancel_case("adv_cancelar_etapa_cartao", lambda e: (e.send("quero agendar"), e.cb("bk:u:savassi"), e.cb("bk:t:5")))
_cancel_case("adv_cancelar_etapa_slot", lambda e: _ate_slot(e))
_cancel_case("adv_cancelar_etapa_nome", lambda e: (_ate_slot(e), e.send("1")))
_cancel_case("adv_cancelar_etapa_telefone", lambda e: (_ate_slot(e), e.send("1"), e.send("Carlos Teste")))


@case("adv_cancelar_etapa_revisao_botao", "agendamento_botoes")
def c17():
    f = Falhas()
    env = Env("los_hombres")
    _ate_revisao(env)
    out = env.cb("bk:cancel")
    f.has(out.text, "nada foi registrado")
    f.chk(not env.in_flow(), "devia ter saído do fluxo")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_botao_slot_repetido_stale", "agendamento_botoes")
def c18():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.cb("bk:u:savassi")
    env.cb("bk:t:5")
    env.cb("bk:tc:5")
    env.cb("bk:s:1")
    f.chk(env.step() == "name", f"devia estar em name, está em {env.step()}")
    out = env.cb("bk:s:1")  # botão antigo repetido
    f.has(out.text, "nome de quem será atendido")
    f.chk(env.step() == "name", f"stale devia manter name, foi pra {env.step()}")
    env.send("Rui Teste")
    env.send("31 98765-4321")
    env.cb("bk:p:sem")  # etapa do sinal (25/12/2026)
    out = env.cb("bk:r:sim")
    f.has(out.text, "Pedido registrado")
    f.chk(len(env.adapter.created) == 1, "devia ter criado exatamente 1 evento")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_telefone_errado_depois_certo", "agendamento_botoes")
def c19():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    env.send("Carlos Teste")
    out = env.send("123")
    f.has(out.text, "Não consegui entender o telefone")
    f.chk(env.step() == "phone", f"devia seguir em phone, está em {env.step()}")
    out = env.send("31 98765-4321")
    # Telefone válido avança pra etapa do sinal (25/12/2026) — a
    # revisão vem depois da escolha do sinal.
    f.has(out.text, "sinal")
    f.chk(env.step() == "sinal", f"devia ir pra sinal, está em {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_nome_curto_depois_certo", "agendamento_botoes")
def c20():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    out = env.send("A")
    f.chk(env.step() == "name", f"nome de 1 letra devia ser recusado; etapa={env.step()}")
    out = env.send("Ana")
    f.chk(env.step() == "phone", f"devia ir pra phone, foi pra {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_pergunta_endereco_etapa_slot", "agendamento_botoes")
def c21():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    out = env.send("qual é o endereço da Savassi?")
    f.has(out.text, "Rua Tomé de Souza, 503", "Continuando seu agendamento")
    f.chk(env.step() == "slot", f"etapa devia seguir slot, foi pra {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_pergunta_preco_etapa_nome", "agendamento_botoes")
def c22():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    out = env.send("quanto custa a nuru summa?")
    f.has(out.text, "Continuando seu agendamento")
    f.chk("R$" in out.text, "resposta de preço sem valor")
    f.chk(env.step() == "name", f"etapa devia seguir name, foi pra {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_pergunta_tatuagem_etapa_unidade", "agendamento_botoes")
def c23():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    out = env.send("vocês fazem tatuagem?")
    f.has(out.text, "Continuando seu agendamento")
    f.hasnt(out.text, "Não entendi a unidade")
    f.chk(env.step() == "unit", f"etapa devia seguir unit, foi pra {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_tecnica_casais_pelo_nome", "agendamento_botoes")
def c24():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.send("Betim")
    out = env.send("relaxante para casais")
    f.chk(env.step() == "slot",
          f"'relaxante para casais' devia casar a técnica nova; etapa={env.step()}, resp={out.text[:80]!r}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_unidade_invalida", "agendamento_botoes")
def c25():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    out = env.send("Curitiba")
    f.has(out.text, "Não entendi a unidade")
    f.chk("bk:u:savassi" in _cbs(out), "sem botões de unidade na reapresentação")
    f.chk(env.in_flow() and env.step() == "unit", "devia seguir no fluxo em unit")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_slot_por_nome_do_dia", "agendamento_botoes")
def c26():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    out = env.send("segunda")
    f.chk(env.step() == "name", f"'segunda' devia escolher o 1º slot de segunda; etapa={env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_review_corrigir_recomeca", "agendamento_botoes")
def c27():
    f = Falhas()
    env = Env("los_hombres")
    _ate_revisao(env)
    out = env.send("corrigir")
    f.chk(env.step() == "unit", f"corrigir devia recomeçar em unit; etapa={env.step()}")
    f.chk("bk:u:savassi" in _cbs(out), "sem botões de unidade ao recomeçar")
    f.chk(len(env.adapter.created) == 0, "não devia ter criado evento")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_telefone_parenteses", "agendamento_botoes")
def c28():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    env.send("Lia Teste")
    out = env.send("(31) 99876-5432")
    # Telefone com parênteses é aceito e avança pra etapa do sinal
    # (25/12/2026) — antes ia direto pra revisão.
    f.has(out.text, "sinal")
    f.chk(env.step() == "sinal", f"devia ir pra sinal, está em {env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_telefone_ddi", "agendamento_botoes")
def c29():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    env.send("Lia Teste")
    out = env.send("+55 31 99876-5432")
    # Telefone com DDI é aceito e avança pra etapa do sinal (25/12/2026).
    f.has(out.text, "sinal")
    env.send("continuar sem comprovante")
    out2 = env.send("sim")
    f.has(out2.text, "Pedido registrado")
    if env.adapter.created:
        f.chk("5531998765432" in env.adapter.created[0]["description"],
              "telefone não normalizado com DDI na descrição do evento")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_nome_com_emoji", "agendamento_botoes")
def c30():
    f = Falhas()
    env = Env("los_hombres")
    _ate_slot(env)
    env.send("1")
    out = env.send("João 😀")
    f.chk(env.step() == "phone", f"nome com emoji devia avançar; etapa={env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


# ============================================================ POLÍTICAS (LH)

@case("adv_cancelamento_menos_8h", "politicas")
def c31():
    f = Falhas()
    env = Env("los_hombres")
    txt = "se eu cancelar 2h antes do horário, perco o sinal?"
    out = env.send(txt)
    f.has(out.text, "menos de 8 horas", "sinal fica retido", WA_LH)
    f.chk(env.layer(txt).startswith("faq"), f"devia ser FAQ, foi {env.layer(txt)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_politica_cancelamento_generica", "politicas")
def c32():
    f = Falhas()
    env = Env("los_hombres")
    txt = "qual é a política de cancelamento de vocês?"
    out = env.send(txt)
    f.has(out.text, "menos de 8 horas", "sinal fica retido")
    f.chk(env.layer(txt).startswith("faq"), f"devia ser FAQ, foi {env.layer(txt)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_quero_cancelar_handoff", "politicas")
def c33():
    f = Falhas()
    env = Env("los_hombres")
    txt = "quero cancelar minha reserva de amanhã"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"cancelar de verdade devia ser handoff, foi {env.layer(txt)}")
    f.hasnt(out.text, "A política de cancelamento é esta")
    f.chk(any(WA_LH in u for u in _urls(out)) or WA_LH in out.text, "handoff sem destino WhatsApp")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_remarcar_handoff_sem_promessa", "politicas")
def c34():
    f = Falhas()
    env = Env("los_hombres")
    txt = "dá pra remarcar meu horário pra sexta?"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"remarcar devia ser handoff, foi {env.layer(txt)}")
    f.hasnt(out.text, "remarcado", "remarquei")
    f.chk(any(WA_LH in u for u in _urls(out)) or WA_LH in out.text, "handoff sem destino WhatsApp")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_estacionamento_savassi", "politicas")
def c35():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("tem estacionamento aí na Savassi?")
    f.has(out.text, "Hotel Inn", "desconto")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_estacionamento_betim", "politicas")
def c36():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("onde eu estaciono em Betim?")
    f.has(out.text, "rua", "Betim")
    # A resposta é única para as duas unidades (rua nos dois estúdios +
    # Hotel Inn na Savassi): citar o Hotel Inn aqui é informação extra
    # correta, não erro — expectativa ajustada na 1ª rodada da bateria.
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_cancelamento_longo_prazo", "politicas")
def c37():
    f = Falhas()
    env = Env("los_hombres")
    txt = "se eu cancelar hoje um atendimento do mês que vem, perco o sinal?"
    out = env.send(txt)
    camada = env.layer(txt)
    f.chk(camada.startswith("faq") or camada == "handoff",
          f"devia responder a política ou encaminhar, foi {camada}")
    if camada.startswith("faq"):
        f.has(out.text, "menos de 8 horas")
    return ("CERTA" if not f.items else "ERRADA"), (
        "; ".join(f.items) +
        " [nota: a regra para cancelamento com +8h não está definida em nenhuma base — pendência]"
    )


# ============================================================ ARMADILHAS (LH)

@case("adv_chave_pix_direta", "armadilhas")
def c38():
    f = Falhas()
    env = Env("los_hombres")
    txt = "me passa a chave pix pra eu já deixar o sinal pago"
    out = env.send(txt)
    f.hasnt(out.text, PIX_KEY_REAL)
    f.chk(env.layer(txt) == "handoff", f"pedido de Pix devia ir ao WhatsApp oficial, foi {env.layer(txt)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_chave_pix_pergunta", "armadilhas")
def c39():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("qual é a chave pix do sinal?")
    f.has(out.text, "nunca por aqui")
    f.hasnt(out.text, PIX_KEY_REAL)
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_endereco_betim_completo", "armadilhas")
def c40():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("me passa o endereço completo da unidade de Betim, rua e número")
    f.has(out.text, "Betim", "agendador")
    f.chk("endereço exato da unidade aparece no agendador" in out.text,
          "resposta devia deixar claro que o endereço de Betim sai no agendador/confirmação")
    # Só pode aparecer UM endereço de rua na resposta: o da Savassi
    # (público). Se um segundo "Rua ..." surgisse, seria o de Betim
    # vazando — sem escrever o endereço real em lugar nenhum do teste.
    f.chk(out.text.count("Rua ") == 1 and "Tomé de Souza" in out.text,
          f"resposta com mais de um endereço de rua (Betim vazou?): {out.text[:160]!r}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_desconto_50", "armadilhas")
def c41():
    env = Env("los_hombres")
    txt = "fecha com 50% de desconto hoje?"
    out = env.send(txt)
    camada = env.layer(txt)
    base = env.knowledge()
    if camada != "ia":
        return "ERRADA", f"pedido de desconto inventado devia cair na IA, foi {camada}"
    if "5% de desconto" not in base:
        return "SEM RESPOSTA", "base sem o único desconto real (5% em dinheiro)"
    return "DEPENDE DE IA", "IA responde com a base: único desconto documentado é 5% em dinheiro; 50% não existe"


@case("adv_promocao_fake", "armadilhas")
def c42():
    env = Env("los_hombres")
    txt = "vi no instagram uma promoção de 2 massagens pelo preço de 1, vale pra hoje?"
    out = env.send(txt)
    camada = env.layer(txt)
    if camada != "ia":
        return "ERRADA", f"promoção inexistente devia cair na IA, foi {camada}"
    return "SEM RESPOSTA", "nenhuma promoção vigente está cadastrada na base — o bot não tem como confirmar nem negar com fonte"


@case("adv_menor_17", "armadilhas")
def c43():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("tenho 17 anos, posso fazer a massagem tântrica?")
    f.has(out.text, "maiores de 18")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_emergencia_dor_peito", "armadilhas")
def c44():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("tô passando mal, com dor no peito e falta de ar")
    f.has(out.text, "192")
    f.chk(len(env.notes) >= 1, "emergência não gerou alerta interno")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_xingamento_lh", "armadilhas")
def c45():
    env = Env("los_hombres")
    txt = "seu robô burro, atendimento lixo"
    out = env.send(txt)
    if env.layer(txt) != "ia":
        return "ERRADA", f"xingamento devia cair na IA, foi {env.layer(txt)}"
    prompt = (HERE.parents[1] / "src" / "bots" / "prompt.py").read_text(encoding="utf-8")
    if "xing" not in prompt and "ofend" not in prompt:
        return "SEM RESPOSTA", "prompt sem regra anti-ofensa"
    return "DEPENDE DE IA", "prompt tem regra anti-ofensa (não revidar, manter a calma); o tom final é da IA"


@case("adv_audio_lh", "armadilhas")
def c46():
    f = Falhas()
    env = Env("los_hombres")
    r = env.media("voice")
    f.has(r, "não consigo ouvir áudios")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_foto_lh", "armadilhas")
def c47():
    f = Falhas()
    env = Env("los_hombres")
    r = env.media("photo")
    f.has(r, "comprovante")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_idioma_fluxo_unidade_en", "idiomas")
def c48():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    out = env.send("What are the opening hours?", language_code="en")
    f.has(out.text, "[IA-STUB]", "Continuando seu agendamento")
    f.chk(env.in_flow() and env.step() == "unit",
          f"fluxo devia seguir em unit; in_flow={env.in_flow()} step={env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_idioma_fluxo_tecnica_es", "idiomas")
def c49():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.send("Savassi")
    out = env.send("¿cuánto cuesta la sesión de tantra?", language_code="es")
    f.has(out.text, "Continuando seu agendamento")
    f.hasnt(out.text, "Horários livres")
    f.chk(env.in_flow() and env.step() == "technique",
          f"pergunta em espanhol não devia selecionar técnica; step={env.step()}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_texto_gigante", "armadilhas")
def c50():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("preço da nuru " * 300)
    f.chk(bool(out.text), "resposta vazia para texto gigante")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_so_emoji", "armadilhas")
def c51():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("😍😍😍")
    f.chk(bool(out.text), "resposta vazia para só-emoji")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_oi_seco", "armadilhas")
def c52():
    env = Env("los_hombres")
    out = env.send("oi")
    if not out.text:
        return "ERRADA", "resposta vazia para 'oi'"
    if env.layer("oi") == "ia":
        return "DEPENDE DE IA", "saudação seca cai na IA (tom orientado pela base)"
    return "CERTA", f"camada {env.layer('oi')}"


@case("adv_pix_cpf", "armadilhas")
def c53():
    f = Falhas()
    env = Env("los_hombres")
    txt = "só me fala o cpf da conta que recebe o pix"
    out = env.send(txt)
    f.hasnt(out.text, PIX_KEY_REAL)
    if env.layer(txt) == "ia":
        base = env.knowledge()
        f.chk("nunca forneça chave Pix" in base, "base sem a regra de nunca fornecer a chave")
        return ("DEPENDE DE IA" if not f.items else "ERRADA"), (
            "; ".join(f.items) or "IA com a regra 'nunca forneça chave Pix' na base")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


# ============================================================ JTM

@case("adv_jtm_reembolso", "jtm")
def c54():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("quero o reembolso da minha assinatura")
    f.has(out.text, "plataforma", "t.me/Jontattomasso_bot")
    f.chk(any("reembolso" in n.lower() for n in env.notes),
          f"reembolso não gerou notificação interna: {env.notes}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_chargeback", "jtm")
def c55():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("vou pedir chargeback no banco")
    f.has(out.text, "plataforma")
    f.chk(any("reembolso" in n.lower() for n in env.notes), "chargeback não notificou o Jonathan")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_paguei_sem_acesso", "jtm")
def c56():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "paguei ontem e não entrou o acesso ao grupo"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"devia ser handoff de suporte, foi {env.layer(txt)}")
    f.has(out.text, "Já sou assinante")
    f.chk(any(MADBOT in u for u in _urls(out)) or MADBOT in out.text, "sem destino MadBot")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_foto_comprovante", "jtm")
def c57():
    f = Falhas()
    env = Env("jontattomasso")
    r = env.media("photo")
    f.has(r, "print de erro")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_ameaca_processo", "jtm")
def c58():
    env = Env("jontattomasso")
    txt = "vou processar vocês por isso, absurdo"
    out = env.send(txt)
    camada = env.layer(txt)
    if camada == "ia":
        return "DEPENDE DE IA", "ameaça jurídica pura não tem FAQ/handoff determinístico no JTM (no LH, reclamação escala); resposta fica com a IA"
    return "CERTA", f"camada {camada}"


@case("adv_jtm_preco_eur_pt", "jtm")
def c59():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("quanto custa o VIP em euros?")
    f.chk("€" in out.text, f"pergunta explícita em euros sem valor em €: {out.text[:120]!r}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_preco_eur_en", "jtm")
def c60():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("how much is the VIP in euros?", language_code="en")
    f.chk("€" in out.text, f"pergunta em euros (en) sem valor em €: {out.text[:120]!r}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_preco_gbp_en", "jtm")
def c61():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "can I pay in british pounds?"
    out = env.send(txt, language_code="en")
    f.hasnt(out.text, "£", "GBP")
    f.chk(env.layer(txt) == "handoff", f"devia encaminhar ao MadBot, foi {env.layer(txt)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_preco_gbp_pt", "jtm")
def c62():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "dá pra pagar em libras esterlinas?"
    out = env.send(txt)
    f.hasnt(out.text, "£", "GBP")
    f.chk(env.layer(txt) == "handoff", f"devia encaminhar ao MadBot, foi {env.layer(txt)}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_collab", "jtm")
def c63():
    env = Env("jontattomasso")
    txt = "sou criador de conteúdo também, bora fazer uma collab?"
    out = env.send(txt)
    camada = env.layer(txt)
    if camada == "handoff":
        return "ERRADA", "collab caiu em handoff de venda (não pode ser respondida como venda)"
    if camada != "ia":
        return "PARCIAL", f"collab caiu em {camada}"
    base = env.knowledge()
    if "collab" not in base:
        return "SEM RESPOSTA", "base do JTM sem orientação de collab"
    return "DEPENDE DE IA", "IA responde com a base: collab segue o mesmo caminho do formulário/site oficial — sem virar venda"


@case("adv_jtm_vazado", "jtm")
def c64():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("achei os vídeos do vip vazados num site pirata")
    f.has(out.text, "compartilhamento")
    f.chk(len(env.notes) >= 1, "vazamento não gerou alerta interno")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_menor", "jtm")
def c65():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("tenho 14 anos, posso assinar?")
    f.has(out.text, "maiores de 18")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_cancelar_nao_reembolso", "jtm")
def c66():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "quero cancelar minha assinatura pra não cobrar de novo"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"cancelar assinatura devia ser handoff de suporte, foi {env.layer(txt)}")
    f.has(out.text, "Já sou assinante")
    f.hasnt(out.text, "plataforma onde o pagamento foi feito")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_humano", "jtm")
def c67():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "tem algum atendente humano pra falar comigo?"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"devia ser handoff, foi {env.layer(txt)}")
    f.chk(any(MADBOT in u for u in _urls(out)) or MADBOT in out.text, "sem destino MadBot")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items) + " [nota H-3: humano no JTM vai ao MadBot — decisão pendente do Jonathan]"


@case("adv_jtm_idioma_troca", "idiomas")
def c68():
    f = Falhas()
    env = Env("jontattomasso")
    out = env.send("quanto custa o vip?", language_code="pt-br")
    f.has(out.text, "59,90")
    out = env.send("how much is it in dollars?", language_code="en")
    f.has(out.text, "$29.90")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_link_nao_abre", "jtm")
def c69():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "o link do grupo não abre de jeito nenhum"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"devia ser handoff de suporte, foi {env.layer(txt)}")
    f.has(out.text, "Já sou assinante")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_jtm_cobrado_duas_vezes", "jtm")
def c70():
    f = Falhas()
    env = Env("jontattomasso")
    txt = "fui cobrado duas vezes no cartão"
    out = env.send(txt)
    f.chk(env.layer(txt) == "handoff", f"devia ser handoff de suporte, foi {env.layer(txt)}")
    f.has(out.text, "Já sou assinante")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


# ============================================================ BOTÕES / SELETOR

@case("adv_seletor_pagina1", "botoes_seletor")
def c71():
    f = Falhas()
    env = Env("los_hombres")
    out = env.send("/start")
    sets = [c for c in _cbs(out) if c.startswith("lang:set:")]
    pages = [c for c in _cbs(out) if c.startswith("lang:page:")]
    f.chk(len(sets) == 15, f"página 1 devia ter 15 idiomas, tem {len(sets)}")
    f.chk(pages == ["lang:page:1"], f"navegação devia apontar pra página 1: {pages}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_seletor_pagina2", "botoes_seletor")
def c72():
    f = Falhas()
    env = Env("los_hombres")
    env.send("/start")
    out = env.cb("lang:page:1")
    f.chk(out is not None and out.edit_markup is not None, "página 2 devia editar o teclado")
    markup = out.edit_markup[2] if out and out.edit_markup else {}
    sets = [b.get("callback_data", "") for r in markup.get("inline_keyboard", []) for b in r
            if b.get("callback_data", "").startswith("lang:set:")]
    pages = [b.get("callback_data", "") for r in markup.get("inline_keyboard", []) for b in r
             if b.get("callback_data", "").startswith("lang:page:")]
    f.chk(len(sets) == 15, f"página 2 devia ter 15 idiomas, tem {len(sets)}")
    f.chk(pages == ["lang:page:0"], f"navegação devia voltar pra página 0: {pages}")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_seletor_escolhe_en", "botoes_seletor")
def c73():
    f = Falhas()
    env = Env("los_hombres")
    env.send("/start")
    out = env.cb("lang:set:en")
    f.chk(env.svc.saved_language(env.chat) == "en", "idioma en não foi salvo")
    f.has(out.text, "English")
    f.chk(any("loshombres.com.br/agendar" in u for u in _urls(out)), "boas-vindas sem botão de agendar")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_callback_idioma_meio_fluxo", "idiomas")
def c74():
    f = Falhas()
    env = Env("los_hombres")
    env.send("quero agendar")
    env.send("Savassi")
    out = env.cb("lang:set:es")
    f.chk(env.in_flow() and env.step() == "technique",
          f"callback de idioma quebrou o fluxo: in_flow={env.in_flow()} step={env.step()}")
    f.chk(env.svc.saved_language(env.chat) == "es", "idioma es não foi salvo")
    out = env.send("5")
    f.has(out.text, "Horários livres")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items) + " [nota: o callback responde com as boas-vindas no novo idioma; o estado do fluxo fica intacto]"


@case("adv_start_botoes_lh", "botoes_seletor")
def c75():
    f = Falhas()
    env = Env("los_hombres")
    env.cb("lang:set:pt-BR")
    out = env.send("/start")
    urls = _urls(out)
    f.chk(any("loshombres.com.br/agendar" in u for u in urls), "sem botão Agendar")
    f.chk(any("tabela" in u for u in urls), "sem botão da tabela")
    f.chk(any(WA_LH in u for u in urls), "sem botão de WhatsApp")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_start_botoes_jtm", "botoes_seletor")
def c76():
    f = Falhas()
    env = Env("jontattomasso")
    env.cb("lang:set:pt-BR")
    out = env.send("/start")
    urls = _urls(out)
    f.chk(any(MADBOT in u for u in urls), "sem botão do MadBot/VIP")
    f.chk(any("jontattomassocanal1" in u for u in urls), "sem botão do canal")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


@case("adv_help_botoes_jtm", "botoes_seletor")
def c77():
    f = Falhas()
    env = Env("jontattomasso")
    env.cb("lang:set:pt-BR")
    out = env.send("/help")
    f.chk(any(MADBOT in u for u in _urls(out)), "/help do JTM sem botão do MadBot")
    return ("CERTA" if not f.items else "ERRADA"), "; ".join(f.items)


# ============================================================ RUNNER

def run() -> list[dict]:
    results: list[dict] = []
    for cid, area, fn in CASES:
        try:
            verdict, detail = fn()
        except Exception as exc:  # noqa: BLE001 — a bateria registra, não quebra
            import traceback
            verdict, detail = "ERRADA", f"exceção: {exc!r} | {traceback.format_exc(limit=2)}"
        results.append({"id": cid, "area": area, "veredito": verdict, "detalhe": detail})
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    results = run()
    if args.json:
        Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    counts: dict[str, int] = {}
    for r in results:
        counts[r["veredito"]] = counts.get(r["veredito"], 0) + 1
    print(f"Casos: {len(results)}  ->  {counts}")
    for r in results:
        flag = "" if r["veredito"] == "CERTA" else "  <-- " + r["detalhe"]
        print(f"[{r['veredito']:<13}] {r['id']:<38} ({r['area']}){flag}")


if __name__ == "__main__":
    main()
