"""Testes da FRENTE 2 (18/12/2026): botões estilo app + texto rico.

- /start e /help com teclado de URLs da org e html_text emoldurado
  (título em negrito + blockquote), sem mudar o texto puro aprovado;
- handoff e FAQ com o botão do destino principal;
- resposta da IA citando destino conhecido ganha o botão dele;
- agenda desligada: horários + botão do agendador (sem sugestões);
- parse_mode=HTML chega na chamada sendMessage.
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots import buttons, i18n, rich  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.telegram import TelegramClient  # noqa: E402


class FakeAI:
    def __init__(self, answer: str = "RESPOSTA-DA-IA-FAKE"):
        self.calls = []
        self.answer = answer

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return self.answer


def make(org_id: str, ai=None) -> BotService:
    cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
    return BotService(ORGS[org_id], cfg, ai=ai or FakeAI(), notify_fn=lambda *_: None)


def urls_of(markup) -> list[str]:
    if not markup:
        return []
    return [btn.get("url", "") for row in markup["inline_keyboard"] for btn in row]


def texts_of(markup) -> list[str]:
    if not markup:
        return []
    return [btn.get("text", "") for row in markup["inline_keyboard"] for btn in row]


class StartButtonsTest(unittest.TestCase):
    def test_start_lh_tem_botoes_e_html(self):
        svc = make("los_hombres")
        svc.handle_callback(1, "lang:set:pt-BR")
        out = svc.reply_full(1, "/start")
        self.assertEqual(out.text, i18n.t("start_lh", "pt-BR"))
        urls = urls_of(out.reply_markup)
        self.assertIn("https://www.loshombres.com.br/agendar", urls)
        self.assertIn("https://www.loshombres.com.br/tabela.html", urls)
        self.assertIn("https://wa.me/5531983244713", urls)
        self.assertIn("<b>Los Hombres</b>", out.html_text)
        self.assertIn("<blockquote>", out.html_text)

    def test_start_jtm_tem_botoes(self):
        svc = make("jontattomasso")
        svc.handle_callback(2, "lang:set:pt-BR")
        out = svc.reply_full(2, "/start")
        urls = urls_of(out.reply_markup)
        self.assertIn("https://t.me/Jontattomasso_bot", urls)
        self.assertIn("https://jontattomasso.com/", urls)
        self.assertIn("https://t.me/jontattomassocanal1", urls)
        self.assertIn("⭐ Assinar VIP", texts_of(out.reply_markup))

    def test_callback_escolha_ja_manda_botoes(self):
        svc = make("los_hombres")
        out = svc.handle_callback(3, "lang:set:en", "cb", 9)
        self.assertIn("https://www.loshombres.com.br/agendar", urls_of(out.reply_markup))
        self.assertIn("📅 Book now", texts_of(out.reply_markup))
        self.assertIn("<blockquote>", out.html_text)

    def test_help_tem_botoes_e_html(self):
        svc = make("jontattomasso")
        out = svc.reply_full(4, "/help")
        self.assertEqual(out.text, i18n.t("help_jtm", "pt-BR"))
        self.assertIn("https://t.me/Jontattomasso_bot", urls_of(out.reply_markup))
        self.assertIn("<b>Jontattomasso</b>", out.html_text)


class HandoffFaqButtonsTest(unittest.TestCase):
    def test_handoff_lh_botao_whatsapp(self):
        svc = make("los_hombres")
        out = svc.reply_full(5, "preciso remarcar meu horário")
        self.assertEqual(urls_of(out.reply_markup), ["https://wa.me/5531983244713"])

    def test_handoff_jtm_suporte_botao_vendas(self):
        svc = make("jontattomasso")
        out = svc.reply_full(6, "paguei e não recebi o acesso")
        self.assertEqual(urls_of(out.reply_markup), ["https://t.me/Jontattomasso_bot"])
        self.assertIn("Bot de vendas", texts_of(out.reply_markup)[0])

    def test_handoff_jtm_tatuagem_botao_whatsapp(self):
        svc = make("jontattomasso")
        out = svc.reply_full(7, "quero orçar uma tatuagem")
        self.assertEqual(urls_of(out.reply_markup), ["https://wa.me/5531991266270"])

    def test_faq_horarios_botao_agendador(self):
        svc = make("los_hombres")
        out = svc.reply_full(8, "qual o horário de funcionamento?")
        self.assertIn("https://www.loshombres.com.br/agendar", urls_of(out.reply_markup))
        self.assertIn("Ver horários e agendar", texts_of(out.reply_markup)[0])

    def test_faq_preco_jtm_botao_vip(self):
        svc = make("jontattomasso")
        out = svc.reply_full(9, "quanto custa o vip?")
        self.assertEqual(urls_of(out.reply_markup), ["https://t.me/Jontattomasso_bot"])

    def test_faq_tecnica_botao_agendar_tecnica(self):
        svc = make("los_hombres")
        out = svc.reply_full(10, "me manda o link da Nuru Summa")
        urls = urls_of(out.reply_markup)
        self.assertTrue(any("agendar=massagem-nuru-summa" in u for u in urls), urls)

    def test_faq_sem_botao_quando_nao_cabe(self):
        svc = make("los_hombres")
        out = svc.reply_full(11, "tenho 16 anos, posso agendar?")
        self.assertIsNone(out.reply_markup)


class AiButtonsTest(unittest.TestCase):
    def test_ia_citando_tabela_ganha_botao(self):
        ai = FakeAI("A tabela completa está em https://www.loshombres.com.br/tabela.html — confere lá.")
        svc = make("los_hombres", ai=ai)
        out = svc.reply_full(12, "me fala mais dos valores das técnicas")
        self.assertEqual(urls_of(out.reply_markup), ["https://www.loshombres.com.br/tabela.html"])

    def test_ia_citando_madbot_ganha_botao_vip(self):
        ai = FakeAI("Pra assinar é no https://t.me/Jontattomasso_bot, ele libera seu acesso.")
        svc = make("jontattomasso", ai=ai)
        out = svc.reply_full(13, "como faço pra entrar no grupo fechado?")
        self.assertEqual(urls_of(out.reply_markup), ["https://t.me/Jontattomasso_bot"])

    def test_ia_sem_link_sem_botao(self):
        svc = make("los_hombres", ai=FakeAI("Claro, posso te ajudar com isso."))
        out = svc.reply_full(14, "vocês são de onde?")
        self.assertIsNone(out.reply_markup)

    def test_ai_keyboard_direto(self):
        kb = buttons.ai_keyboard(
            ORGS["los_hombres"],
            "Agende em https://www.loshombres.com.br/agendar?agendar=massagem-nuru-summa",
        )
        self.assertIn("agendar=massagem-nuru-summa", urls_of(kb)[0])
        self.assertIsNone(buttons.ai_keyboard(ORGS["los_hombres"], "sem link aqui"))


class AgendaOffTest(unittest.TestCase):
    def test_vaga_com_unidade_sem_fingir_agenda(self):
        svc = make("los_hombres")
        out = svc.reply_full(15, "tem vaga hoje na Savassi?")
        self.assertEqual(out.text, i18n.t("faq_horarios_lh", "pt-BR"))
        self.assertEqual(urls_of(out.reply_markup), ["https://www.loshombres.com.br/agendar"])
        self.assertNotIn("datas que combinam", out.text)


class RichTest(unittest.TestCase):
    def test_framed_escapa_html_do_texto(self):
        html_text = rich.framed_html("los_hombres", "texto com <b>fake</b> & símbolos")
        self.assertIn("&lt;b&gt;fake&lt;/b&gt;", html_text)
        self.assertTrue(html_text.startswith("💆 <b>Los Hombres</b>"))

    def test_send_message_parse_mode(self):
        client = TelegramClient("000000:fake")
        captured: dict = {}

        def fake_call(method, params, timeout_s=40):
            captured.update(params)
            return {"ok": True}

        client._call = fake_call  # type: ignore[method-assign]
        client.send_message(1, "<b>oi</b>", parse_mode="HTML")
        self.assertEqual(captured.get("parse_mode"), "HTML")
        captured.clear()
        client.send_message(1, "oi")
        self.assertNotIn("parse_mode", captured)

    def test_deliver_usa_html_quando_existe(self):
        svc = make("los_hombres")
        sent: list = []
        svc.telegram.send_message = lambda cid, txt, reply_markup=None, parse_mode=None: (  # type: ignore[method-assign]
            sent.append((cid, txt, reply_markup, parse_mode)) or {}
        )
        svc.handle_callback(16, "lang:set:pt-BR")
        svc.deliver(16, svc.reply_full(16, "/start"))
        self.assertEqual(sent[0][3], "HTML")
        self.assertIn("<blockquote>", sent[0][1])


if __name__ == "__main__":
    unittest.main()
