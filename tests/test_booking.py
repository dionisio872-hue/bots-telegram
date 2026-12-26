"""Testes da Fase C: fluxo de reserva em etapas + slots reais da agenda.

Tudo com provedor/criador falsos — nenhuma rede. O fluxo só existe atrás
da flag AGENDA_ATIVA e com adaptador; sem eles, o bot segue como antes.
"""
from __future__ import annotations

import os
import sys
import unittest
from datetime import datetime, time, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.agenda import TZ, CalendarEvent, generate_slots, today_sp  # noqa: E402
from bots.booking import BookingFlow  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.state import ConversationStateStore  # noqa: E402

ORG = "los_hombres"
CHAT = 555


class FakeAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        return "RESPOSTA-DA-IA-FAKE"


def make_flow(events=None, creator=None, notes=None):
    created = []
    flow = BookingFlow(
        ConversationStateStore(),
        lambda start, end: list(events or []),
        creator or (lambda **kw: created.append(kw) or {"id": "evt1"}),
        notify_fn=(notes.append if notes is not None else None),
    )
    return flow, created


class GenerateSlotsTest(unittest.TestCase):
    @staticmethod
    def _next_weekday(target: int):
        d = today_sp() + timedelta(days=1)
        while d.weekday() != target:
            d += timedelta(days=1)
        return d

    def test_domingo_fechado(self):
        domingo = self._next_weekday(6)
        self.assertEqual(generate_slots([], unit="Savassi", start=domingo, days_ahead=1), [])

    def test_segunda_tem_slots_no_horario(self):
        segunda = self._next_weekday(0)
        slots = generate_slots([], unit="Savassi", start=segunda, days_ahead=1, limit=50)
        self.assertTrue(slots)
        for s in slots:
            self.assertEqual(s.start.weekday(), 0)
            self.assertGreaterEqual(s.start.hour, 9)
            self.assertLessEqual(s.end.hour, 19)

    def test_evento_bloqueia_o_dia(self):
        segunda = self._next_weekday(0)
        bloqueio = CalendarEvent(
            "Dia fechado",
            datetime.combine(segunda, time(0, 0), tzinfo=TZ),
            datetime.combine(segunda, time(23, 59), tzinfo=TZ),
        )
        self.assertEqual(generate_slots([bloqueio], unit="Savassi", start=segunda, days_ahead=1), [])


class BookingFlowTest(unittest.TestCase):
    def test_fluxo_completo_registra_solicitacao(self):
        notes: list[str] = []
        flow, created = make_flow(notes=notes)
        r = flow.start(ORG, CHAT, "quero agendar")
        self.assertIn("Savassi ou Betim", r)
        r = flow.handle(ORG, CHAT, "Savassi")
        self.assertIn("Qual técnica", r)
        r = flow.handle(ORG, CHAT, "Nuru Summa")
        self.assertIn("Horários livres", r)
        self.assertIn("1.", r)
        r = flow.handle(ORG, CHAT, "1")
        self.assertIn("nome", r.lower())
        r = flow.handle(ORG, CHAT, "Carlos Teste")
        self.assertIn("telefone", r.lower())
        r = flow.handle(ORG, CHAT, "31 98765-4321")
        # Etapa do sinal (25/12/2026): pré-requisito ANTES da revisão —
        # depois do telefone vem a pergunta do sinal, não a revisão.
        self.assertIn("sinal", r.lower())
        self.assertIn("R$ 30", r)
        r = flow.handle(ORG, CHAT, "continuar sem comprovante")
        self.assertIn("Confere seu pedido", r)
        self.assertIn("Nuru Summa", r)
        r = flow.handle(ORG, CHAT, "sim")
        self.assertIn("Pedido registrado", r)
        self.assertIn("R$ 30", r)  # sinal tratado na confirmação oficial
        self.assertEqual(len(created), 1)
        # Sem comprovante (escolha explícita) → sufixo SEM SINAL.
        self.assertEqual(created[0]["title"], "SOLICITAÇÃO LH — Nuru Summa — Carlos Teste — SEM SINAL")
        self.assertEqual(created[0]["location"], "Savassi")
        self.assertIn("5531987654321", created[0]["description"])
        self.assertEqual(len(notes), 1)
        self.assertIn("SOLICITAÇÃO", notes[0])
        self.assertIn("wa.me/5531987654321", notes[0])  # demanda sempre com o número clicável
        self.assertFalse(flow.in_flow(ORG, CHAT))

    def test_start_aproveita_unidade_e_tecnica(self):
        flow, _ = make_flow()
        r = flow.start(ORG, CHAT, "quero agendar nuru na savassi")
        self.assertIn("Horários livres", r)

    def test_cancelar_sai_do_fluxo(self):
        flow, _ = make_flow()
        flow.start(ORG, CHAT, "quero agendar")
        r = flow.handle(ORG, CHAT, "cancelar")
        self.assertIn("nada foi registrado", r)
        self.assertFalse(flow.in_flow(ORG, CHAT))

    def test_telefone_invalido_pede_de_novo(self):
        flow, _ = make_flow()
        flow.start(ORG, CHAT, "quero agendar")
        flow.handle(ORG, CHAT, "Betim")
        flow.handle(ORG, CHAT, "Quick Massage")
        flow.handle(ORG, CHAT, "1")
        flow.handle(ORG, CHAT, "Maria")
        r = flow.handle(ORG, CHAT, "abc")
        self.assertIn("Não consegui entender o telefone", r)
        self.assertTrue(flow.in_flow(ORG, CHAT))

    def test_conflito_ao_criar_reoferta_slots(self):
        calls = {"n": 0}

        def creator_falho(**kw):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("conflito de horário")
            return {"id": "evt2"}

        flow, _ = make_flow(creator=creator_falho)
        flow.start(ORG, CHAT, "quero agendar nuru em betim")
        flow.handle(ORG, CHAT, "1")
        flow.handle(ORG, CHAT, "João")
        flow.handle(ORG, CHAT, "31 99999-0000")
        # Etapa do sinal (25/12/2026) antes da revisão/confirmação.
        flow.handle(ORG, CHAT, "continuar sem comprovante")
        r = flow.handle(ORG, CHAT, "sim")
        self.assertIn("indisponível", r)
        self.assertTrue(flow.in_flow(ORG, CHAT))

    def test_sem_slots_oferece_whatsapp(self):
        bloqueio = CalendarEvent(
            "Bloqueio total",
            datetime(2020, 1, 1, tzinfo=TZ),
            datetime(2035, 1, 1, tzinfo=TZ),
        )
        flow, _ = make_flow(events=[bloqueio])
        r = flow.start(ORG, CHAT, "quero agendar nuru na savassi")
        self.assertIn("Não encontrei horário livre", r)
        self.assertIn("wa.me/5531983244713", r)
        self.assertFalse(flow.in_flow(ORG, CHAT))


class BookingServiceTest(unittest.TestCase):
    """Integração com o BotService: flag + adaptador ligam o fluxo."""

    class FakeAdapter:
        def __init__(self):
            self.created = []

        def fetch_events(self, start, end):
            return []

        def create_event(self, **kw):
            self.created.append(kw)
            return {"id": "evt"}

    def test_fluxo_liga_com_flag_e_adaptador(self):
        notes: list[str] = []
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake", agenda_ativa=True)
        svc = BotService(
            ORGS["los_hombres"], cfg, ai=FakeAI(),
            calendar_adapter=self.FakeAdapter(), notify_fn=notes.append,
        )
        self.assertIsNotNone(svc.booking)
        r = svc.reply(777, "quero agendar uma massagem")
        self.assertIn("Savassi ou Betim", r)
        r = svc.reply(777, "Savassi")
        self.assertIn("Qual técnica", r)

    def test_seguranca_interrompe_o_fluxo(self):
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake", agenda_ativa=True)
        svc = BotService(
            ORGS["los_hombres"], cfg, ai=FakeAI(),
            calendar_adapter=self.FakeAdapter(), notify_fn=lambda t: None,
        )
        svc.reply(778, "quero agendar")
        r = svc.reply(778, "passei mal, tô muito tonto")
        self.assertIn("192", r)
        self.assertTrue(svc.booking.in_flow("los_hombres", 778))

    def test_sem_flag_fluxo_nao_existe(self):
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        svc = BotService(ORGS["los_hombres"], cfg, ai=FakeAI())
        self.assertIsNone(svc.booking)
        # FRENTE 2 (18/12/2026): sem a flag, o bot NÃO finge consultar a
        # agenda — responde os horários de funcionamento e o destino é o
        # botão pro agendador oficial (reply_markup, fora do texto).
        out = svc.reply_full(779, "quero agendar na Savassi amanhã")
        self.assertIn("horário de atendimento", out.text)
        self.assertNotIn("datas que combinam", out.text)
        urls = [
            btn.get("url", "")
            for row in (out.reply_markup or {}).get("inline_keyboard", [])
            for btn in row
        ]
        self.assertIn("https://www.loshombres.com.br/agendar", urls)


if __name__ == "__main__":
    unittest.main()
