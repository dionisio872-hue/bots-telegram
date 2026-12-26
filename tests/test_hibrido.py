"""Testes do FLUXO HÍBRIDO de agendamento (19/12/2026).

Botões selecionáveis nas etapas (callbacks bk:), cartão da técnica com
só os dados reais, escape híbrido (pergunta livre no meio do fluxo é
respondida pelo pipeline normal SEM sair do fluxo, com a etapa
reapresentada), "horário hoje" sem unidade consultando a agenda real e
leitura de calendários tolerante a falha parcial. Tudo com fakes.
"""
from __future__ import annotations

import os
import re
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.agenda import TZ  # noqa: E402
from bots.booking import BookingFlow  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.google_calendar import (  # noqa: E402
    CalendarUnavailable,
    GoogleCalendarAdapter,
    ServiceAccountAuth,
)
from bots.service import BotService  # noqa: E402
from bots.state import ConversationStateStore  # noqa: E402

ORG = "los_hombres"


class FakeAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        return "RESPOSTA-DA-IA-FAKE"


class FakeAdapter:
    def __init__(self, events=None, fail=False):
        self.created = []
        self._events = events or []
        self._fail = fail

    def fetch_events(self, start, end):
        if self._fail:
            raise RuntimeError("agenda fora do ar (fake)")
        return list(self._events)

    def create_event(self, **kw):
        self.created.append(kw)
        return {"id": "evt"}


def make_service(adapter=None, notes=None):
    cfg = ServiceConfig(openai_api_key="teste", openai_model="fake", agenda_ativa=True)
    return BotService(
        ORGS["los_hombres"], cfg, ai=FakeAI(),
        calendar_adapter=adapter if adapter is not None else FakeAdapter(),
        notify_fn=(notes.append if notes is not None else (lambda t: None)),
    )


def callbacks_of(markup) -> list[str]:
    return [
        btn.get("callback_data", "")
        for row in (markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("callback_data")
    ]


def urls_of(markup) -> list[str]:
    return [
        btn.get("url", "")
        for row in (markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("url")
    ]


class BotoesFluxoTest(unittest.TestCase):
    """Fluxo completo só por botões (callbacks bk:), com cartão da técnica."""

    def test_fluxo_completo_por_botoes(self):
        notes: list[str] = []
        adapter = FakeAdapter()
        svc = make_service(adapter, notes)
        chat = 900

        out = svc.reply_full(chat, "quero agendar")
        self.assertIn("bk:u:savassi", callbacks_of(out.reply_markup))
        self.assertIn("bk:u:betim", callbacks_of(out.reply_markup))

        out = svc.handle_callback(chat, "bk:u:savassi", "cq1")
        cbs = callbacks_of(out.reply_markup)
        self.assertEqual(len([c for c in cbs if c.startswith("bk:t:")]), 22)

        # Cartão da Nuru Summa (índice 5): descrição + preço reais, sem duração oficial.
        out = svc.handle_callback(chat, "bk:t:5", "cq2")
        self.assertIn("Nuru Summa", out.text)
        self.assertIn("Vivência corporal e sensorial", out.text)
        self.assertIn("R$ 499,00", out.text)
        self.assertNotIn("Duração", out.text)
        self.assertIn("bk:tc:5", callbacks_of(out.reply_markup))
        self.assertIn("bk:tl", callbacks_of(out.reply_markup))
        self.assertTrue(any("massagem-nuru-summa" in u for u in urls_of(out.reply_markup)))

        # Voltar à lista e abrir a Summa Experientia (14): tem duração E preço.
        out = svc.handle_callback(chat, "bk:tl", "cq3")
        self.assertIn("bk:t:14", callbacks_of(out.reply_markup))
        out = svc.handle_callback(chat, "bk:t:14", "cq4")
        self.assertIn("Summa Experientia", out.text)
        self.assertIn("90 minutos", out.text)
        self.assertIn("R$ 1.350,00", out.text)

        out = svc.handle_callback(chat, "bk:tc:14", "cq5")
        self.assertIn("Horários livres", out.text)
        self.assertIn("bk:s:1", callbacks_of(out.reply_markup))

        out = svc.handle_callback(chat, "bk:s:1", "cq6")
        self.assertIn("nome", out.text.lower())

        out = svc.reply_full(chat, "Carlos Teste")
        self.assertIn("telefone", out.text.lower())

        out = svc.reply_full(chat, "31 98765-4321")
        # Etapa do sinal (25/12/2026): depois do telefone, os botões do
        # sinal — a revisão só vem depois da escolha.
        self.assertIn("bk:p:pago", callbacks_of(out.reply_markup))
        self.assertIn("bk:p:dados", callbacks_of(out.reply_markup))
        self.assertIn("bk:p:sem", callbacks_of(out.reply_markup))

        out = svc.handle_callback(chat, "bk:p:sem", "cq6b")
        self.assertIn("Confere seu pedido", out.text)
        self.assertIn("bk:r:sim", callbacks_of(out.reply_markup))
        self.assertIn("bk:r:nao", callbacks_of(out.reply_markup))
        self.assertIn("bk:cancel", callbacks_of(out.reply_markup))

        out = svc.handle_callback(chat, "bk:r:sim", "cq7")
        self.assertIn("Pedido registrado", out.text)
        self.assertEqual(len(adapter.created), 1)
        self.assertEqual(
            adapter.created[0]["title"],
            "SOLICITAÇÃO LH — Summa Experientia — Carlos Teste — SEM SINAL",
        )
        self.assertEqual(adapter.created[0]["location"], "Savassi")
        self.assertEqual(len(notes), 1)
        self.assertIn("SOLICITAÇÃO", notes[0])
        self.assertFalse(svc.booking.in_flow(ORG, chat))

    def test_cartao_sem_dados_nao_inventa(self):
        svc = make_service()
        chat = 901
        svc.reply_full(chat, "quero agendar")
        svc.handle_callback(chat, "bk:u:betim", "cq1")
        # HOT (índice 10): está no catálogo SEM preço publicado — o cartão
        # exibe o tratamento oficial do site ("Valor sob consulta",
        # 19/12/2026), sem duração oficial e sem a "referencia" do JSON
        # (nota interna) — o cartão não inventa nenhum valor.
        out = svc.handle_callback(chat, "bk:t:10", "cq2")
        self.assertIn("HOT", out.text)
        self.assertIn("Valor sob consulta", out.text)
        self.assertNotIn("R$", out.text)
        self.assertNotIn("Duração", out.text)
        self.assertNotIn("revisar", out.text)

    def test_botao_antigo_reapresenta_etapa(self):
        svc = make_service()
        chat = 902
        svc.reply_full(chat, "quero agendar")
        svc.handle_callback(chat, "bk:u:savassi", "cq1")
        # Botão da etapa de unidade de novo (stale): reapresenta a técnica.
        out = svc.handle_callback(chat, "bk:u:betim", "cq2")
        self.assertIn("bk:t:1", callbacks_of(out.reply_markup))
        self.assertEqual(svc.booking.current_step(ORG, chat), "technique")

    def test_cancelar_por_botao(self):
        svc = make_service()
        chat = 903
        svc.reply_full(chat, "quero agendar")
        out = svc.handle_callback(chat, "bk:cancel", "cq1")
        self.assertIn("nada foi registrado", out.text)
        self.assertFalse(svc.booking.in_flow(ORG, chat))

    def test_precos_com_pontuacao_no_nome(self):
        # Regressão: _norm transforma "(BDSM)"/"—" em espaços extras e a
        # chave da tabela de preços precisa colapsar os espaços.
        from bots.booking import technique_price

        self.assertEqual(technique_price("Tie and Teaser (BDSM)"), "R$ 450,00")
        self.assertEqual(technique_price("Ventosa — Micael"), "R$ 250,00")
        self.assertIsNone(technique_price("HOT"))

    def test_digitado_continua_funcionando(self):
        flow = BookingFlow(
            ConversationStateStore(), lambda s, e: [], lambda **kw: {"id": "x"},
        )
        r = flow.start(ORG, 42, "quero agendar")
        self.assertIsNotNone(r.reply_markup)
        r = flow.handle(ORG, 42, "Savassi")
        self.assertIn("Qual técnica", r)
        r = flow.handle(ORG, 42, "5")  # número da lista, como antes
        self.assertIn("Horários livres", r)


class EscapeHibridoTest(unittest.TestCase):
    def _ate_tecnica(self, svc, chat):
        svc.reply_full(chat, "quero agendar")
        svc.reply_full(chat, "Savassi")
        self.assertEqual(svc.booking.current_step(ORG, chat), "technique")

    def test_pergunta_de_preco_no_meio_do_fluxo(self):
        svc = make_service()
        chat = 910
        self._ate_tecnica(svc, chat)
        out = svc.reply_full(chat, "quanto custa a tântrica?")
        # Resposta da FAQ de preços + etapa reapresentada COM botões.
        # Ajuste 22/12/2026 (mega-bateria, BUG 5): "tântrica" agora
        # ACHA a técnica (apelido derivado do token único de
        # "Tântrica Casal") e a resposta é o CARTÃO dela — "Valor
        # sob consulta", o tratamento oficial da técnica sem preço
        # publicado (correção D2). A expectativa antiga ("R$" da
        # lista-resumo genérica) codificava o comportamento bugado:
        # a técnica nomeada não era encontrada e caía no resumo.
        self.assertIn("Tântrica Casal", out.text)
        self.assertIn("Valor sob consulta", out.text)
        self.assertIn("Continuando seu agendamento", out.text)
        self.assertIn("bk:t:1", callbacks_of(out.reply_markup))
        # Estado preservado: a resposta da etapa continua o fluxo.
        self.assertTrue(svc.booking.in_flow(ORG, chat))
        self.assertEqual(svc.booking.current_step(ORG, chat), "technique")
        out = svc.reply_full(chat, "5")
        self.assertIn("Horários livres", out.text)

    def test_pergunta_livre_ia_no_meio_do_fluxo(self):
        svc = make_service()
        chat = 911
        svc.reply_full(chat, "quero agendar")
        out = svc.reply_full(chat, "o que você acha de música clássica?")
        self.assertIn("RESPOSTA-DA-IA-FAKE", out.text)
        self.assertIn("Continuando seu agendamento", out.text)
        self.assertIn("bk:u:savassi", callbacks_of(out.reply_markup))
        self.assertTrue(svc.booking.in_flow(ORG, chat))
        self.assertEqual(svc.booking.current_step(ORG, chat), "unit")
        out = svc.reply_full(chat, "Betim")
        self.assertIn("Qual técnica", out.text)

    def test_pergunta_sobre_tatuagem_nao_vira_erro_de_tecnica(self):
        # O bug original: pergunta fora do fluxo no meio dele recebia
        # "Não reconheci a técnica".
        svc = make_service()
        chat = 912
        self._ate_tecnica(svc, chat)
        out = svc.reply_full(chat, "vocês fazem tatuagem?")
        self.assertNotIn("Não reconheci a técnica", out.text)
        self.assertIn("Continuando seu agendamento", out.text)
        self.assertTrue(svc.booking.in_flow(ORG, chat))
        self.assertEqual(svc.booking.current_step(ORG, chat), "technique")

    def test_resposta_curta_invalida_continua_no_fluxo(self):
        svc = make_service()
        chat = 913
        self._ate_tecnica(svc, chat)
        out = svc.reply_full(chat, "xyzabc")
        self.assertIn("Não reconheci a técnica", out.text)
        self.assertIn("bk:t:1", callbacks_of(out.reply_markup))
        self.assertTrue(svc.booking.in_flow(ORG, chat))


class AgendaHojeTest(unittest.TestCase):
    def test_horario_hoje_sem_unidade_consulta_agenda(self):
        svc = make_service(FakeAdapter(events=[]))
        out = svc.reply_full(920, "você tem horário pra hoje?")
        self.assertIn("Savassi", out.text)
        self.assertIn("Betim", out.text)
        self.assertRegex(out.text, r"\d{2}:\d{2}")
        self.assertNotIn("RESPOSTA-DA-IA-FAKE", out.text)
        self.assertIn(
            "https://www.loshombres.com.br/agendar", urls_of(out.reply_markup)
        )

    def test_horario_hoje_com_agenda_fora_do_ar(self):
        svc = make_service(FakeAdapter(fail=True))
        out = svc.reply_full(921, "tem vaga hoje?")
        # Nunca silêncio: horários de funcionamento + botão do agendador.
        self.assertIn("horário de atendimento", out.text)
        self.assertIn(
            "https://www.loshombres.com.br/agendar", urls_of(out.reply_markup)
        )


SA_DATA = {
    "client_email": "bots@projeto-teste.iam.gserviceaccount.com",
    "private_key": "-----BEGIN PRIVATE KEY-----\nfalso\n-----END PRIVATE KEY-----\n",
    "token_uri": "https://oauth2.googleapis.com/token",
}


def _adapter(http):
    auth = ServiceAccountAuth(
        SA_DATA, signer=lambda msg: b"s",
        http=lambda u, d, h: {"access_token": "t", "expires_in": 3600},
    )
    return GoogleCalendarAdapter(auth, ["calBom", "calRuim"], http=http)


class CalendarioRobustoTest(unittest.TestCase):
    def test_um_calendario_falhando_os_outros_retornam(self):
        def http(url, data, headers):
            if "calRuim" in url:
                raise RuntimeError("404 do calendário (fake)")
            return {"items": [{
                "summary": "Evento bom",
                "start": {"dateTime": "2026-12-21T09:00:00-03:00"},
                "end": {"dateTime": "2026-12-21T10:00:00-03:00"},
            }]}

        adapter = _adapter(http)
        start = datetime(2026, 12, 21, 0, 0, tzinfo=TZ)
        events = adapter.fetch_events(start, start + timedelta(days=1))
        self.assertEqual([e.title for e in events], ["Evento bom"])

    def test_todos_falhando_levanta_calendar_unavailable(self):
        def http(url, data, headers):
            raise RuntimeError("tudo fora (fake)")

        adapter = _adapter(http)
        start = datetime(2026, 12, 21, 0, 0, tzinfo=TZ)
        with self.assertRaises(CalendarUnavailable):
            adapter.fetch_events(start, start + timedelta(days=1))


if __name__ == "__main__":
    unittest.main()
