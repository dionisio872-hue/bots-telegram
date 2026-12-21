"""Testes da Fase 2 do plano híbrido (21/12/2026):

- conversa básica (saudação/agradecimento/despedida) é determinística,
  nos idiomas, e nunca chama a IA;
- com a IA fora do ar, a resposta de conversa livre é o fallback COM o
  menu de contingência, e os botões do menu respondem o padronizado;
- o alerta de IA indisponível/restaurada sai 1x por episódio.
"""
from __future__ import annotations

import os
import sys
import unittest
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.service import BotService  # noqa: E402


def http_429() -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        "https://api.openai.com/v1/chat/completions", 429, "Too Many Requests", {}, None
    )


class SwitchableAI:
    """IA que pode ser ligada/desligada no meio do teste."""

    def __init__(self, failing: bool = False):
        self.calls: list = []
        self.failing = failing

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        if self.failing:
            raise http_429()
        return "RESPOSTA-DA-IA-FAKE"


class FakeAdapter:
    def __init__(self, events=None):
        self.created: list = []
        self._events = events or []

    def fetch_events(self, start, end):
        return list(self._events)

    def create_event(self, **kw):
        self.created.append(kw)
        return {"id": "evt"}


def make_service(org_id: str, ai=None, notes=None, booking: bool = False):
    cfg = ServiceConfig(
        openai_api_key="<redacted>", openai_model="fake", agenda_ativa=booking
    )
    kwargs = dict(
        ai=ai if ai is not None else SwitchableAI(),
        notify_fn=(notes.append if notes is not None else (lambda t: None)),
    )
    if booking:
        kwargs["calendar_adapter"] = FakeAdapter()
    return BotService(ORGS[org_id], cfg, **kwargs)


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


class SmalltalkTest(unittest.TestCase):
    def test_saudacao_seca_nao_chama_ia(self):
        for org_id, start_key in (("los_hombres", "start_lh"), ("jontattomasso", "start_jtm")):
            ai = SwitchableAI()
            svc = make_service(org_id, ai=ai)
            out = svc.reply_full(101, "oi", language_code="pt-br")
            self.assertEqual(out.text, t(start_key, "pt-BR"), org_id)
            self.assertEqual(ai.calls, [], org_id)
            # Saudação ganha os botões de destino do /start.
            self.assertTrue(out.reply_markup, org_id)

    def test_saudacao_em_outros_idiomas(self):
        ai = SwitchableAI()
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(102, "hello", language_code="en")
        self.assertEqual(out.text, t("start_jtm", "en"))
        out = svc.reply_full(103, "こんにちは", language_code="ja")
        self.assertEqual(out.text, t("start_jtm", "ja"))
        self.assertEqual(ai.calls, [])

    def test_agradecimento_e_despedida(self):
        ai = SwitchableAI()
        svc = make_service("los_hombres", ai=ai)
        self.assertEqual(svc.reply(104, "obrigado"), t("smalltalk_thanks", "pt-BR"))
        self.assertEqual(svc.reply(104, "valeu!"), t("smalltalk_thanks", "pt-BR"))
        self.assertEqual(svc.reply(104, "tchau"), t("smalltalk_bye", "pt-BR"))
        self.assertEqual(
            svc.reply(104, "thanks", language_code="en"), t("smalltalk_thanks", "en")
        )
        self.assertEqual(svc.reply(104, "🙏"), t("smalltalk_thanks", "pt-BR"))
        self.assertEqual(ai.calls, [])

    def test_emoji_de_saudacao(self):
        svc = make_service("los_hombres", ai=SwitchableAI())
        self.assertEqual(svc.reply(105, "👋"), t("start_lh", "pt-BR"))

    def test_saudacao_com_pergunta_nao_e_saudacao(self):
        # "oi, quanto custa...?" é a PERGUNTA que manda — não a saudação.
        svc = make_service("jontattomasso", ai=SwitchableAI())
        out = svc.reply_full(106, "oi, quanto custa o vip?", language_code="pt-br")
        self.assertIn("R$ 59,90", out.text)


class ContingenciaTest(unittest.TestCase):
    def test_fallback_lh_com_menu_de_contingencia(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.reply_full(201, "me conta uma curiosidade sobre massagem tântrica")
        self.assertIn("instabilidade", out.text)
        cbs = callbacks_of(out.reply_markup)
        self.assertEqual(cbs, ["menu:tecnicas", "menu:agendar", "menu:endereco"])
        self.assertIn("https://wa.me/5531983244713", urls_of(out.reply_markup))

    def test_fallback_jtm_com_menu_de_contingencia(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(202, "me indica um filme bom pra hoje à noite")
        self.assertIn("instabilidade", out.text)
        self.assertIn("menu:vip", callbacks_of(out.reply_markup))
        urls = urls_of(out.reply_markup)
        self.assertIn("https://jontattomasso.com/", urls)
        self.assertIn("https://t.me/jontattomassocanal1", urls)

    def test_botoes_do_menu_respondem_sem_ia(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.handle_callback(203, "menu:tecnicas", "cq1", 1, "pt-br")
        self.assertIn("R$", out.text)  # tabela-resumo de preços
        out = svc.handle_callback(203, "menu:endereco", "cq2", 1, "pt-br")
        self.assertIn("Rua Tomé de Souza, 503, ap. 208", out.text)
        self.assertEqual(ai.calls, [])  # nada disso tocou na IA

    def test_menu_agendar_sem_booking_mostra_horarios(self):
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True))
        out = svc.handle_callback(204, "menu:agendar", "cq", 1, "pt-br")
        self.assertEqual(out.text, t("faq_horarios_lh", "pt-BR"))
        self.assertTrue(urls_of(out.reply_markup))

    def test_menu_agendar_com_booking_abre_o_fluxo(self):
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True), booking=True)
        out = svc.handle_callback(205, "menu:agendar", "cq", 1, "pt-br")
        self.assertTrue(svc.booking.in_flow("los_hombres", 205))
        self.assertIn("bk:u:savassi", callbacks_of(out.reply_markup))

    def test_menu_vip_jtm(self):
        svc = make_service("jontattomasso", ai=SwitchableAI(failing=True))
        out = svc.handle_callback(206, "menu:vip", "cq", 1, "pt-br")
        self.assertIn("R$ 59,90", out.text)
        self.assertIn("https://t.me/Jontattomasso_bot", urls_of(out.reply_markup))

    def test_menu_desconhecido_e_ignorado(self):
        svc = make_service("los_hombres", ai=SwitchableAI())
        self.assertIsNone(svc.handle_callback(207, "menu:nada", "cq", 1, "pt-br"))


class AlertaIaTest(unittest.TestCase):
    def test_alerta_de_queda_e_restauracao_uma_vez(self):
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai, notes=notes)
        svc.reply(301, "me indica um filme bom pra hoje")
        svc.reply(301, "e um livro bom?")
        downs = [n for n in notes if "IA INDISPONÍVEL" in n]
        self.assertEqual(len(downs), 1, notes)  # 1x por episódio (429 = dura)
        self.assertIn("429", downs[0])
        ai.failing = False
        svc.reply(301, "voltou?")
        ups = [n for n in notes if "IA RESTAURADA" in n]
        self.assertEqual(len(ups), 1, notes)
        svc.reply(301, "mais uma pergunta livre qualquer")
        self.assertEqual(len([n for n in notes if "IA RESTAURADA" in n]), 1)

    def test_pergunta_padronizada_com_ia_fora_nao_alerta(self):
        # FAQ determinística responde antes da IA: nenhuma falha, nenhum alerta.
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai, notes=notes)
        out = svc.reply_full(302, "quanto custa o vip?", language_code="pt-br")
        self.assertIn("R$ 59,90", out.text)
        self.assertEqual(ai.calls, [])
        self.assertEqual(notes, [])


if __name__ == "__main__":
    unittest.main()
