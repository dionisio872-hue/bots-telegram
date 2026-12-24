"""Parcerias JG Multisserviços nos bots (23/12/2026).

Cobre: FAQs determinísticas de parceria no JTM (mãe i18n + sub-FAQs
pt-BR), a guarda anti-handoff (FAQ nunca responde proposta/valores),
o handoff de parceria com notificação interna NÃO crítica, a FAQ
curta no LH e os botões das duas frentes. Sem rede: IA stubada fora.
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

from bots.buttons import faq_keyboard, handoff_keyboard  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.service import BotService  # noqa: E402

JTM = ORGS["jontattomasso"]
LH = ORGS["los_hombres"]
HUB = "https://jontattomasso.com/parcerias/"
CONTRATAR = "https://jontattomasso.com/parcerias/me-contrate/"
CADASTRAR = "https://jontattomasso.com/parcerias/cadastre-seu-canal/"
EMAIL = "agenciajontattomasso@gmail.com"


class FailingAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        raise urllib.error.HTTPError(
            "https://api.openai.com/v1/chat/completions",
            429, "Too Many Requests", {}, None,
        )


def _urls(markup) -> list[str]:
    return [
        btn.get("url", "")
        for row in (markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("url")
    ]


class TestFaqParceriasJTM(unittest.TestCase):
    def hit(self, text: str, language: str = "pt-BR"):
        return route_faq(JTM, text, "pre", language)

    def test_mae_pt(self):
        hit = self.hit("Vocês fazem parcerias?")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_parcerias")
        self.assertIn(CONTRATAR, hit.answer)
        self.assertIn(CADASTRAR, hit.answer)

    def test_mae_outros_idiomas(self):
        for lang in ("en", "es", "de", "fr", "pl", "ru", "ja", "nl"):
            hit = self.hit("Quero saber sobre parcerias", language=lang)
            self.assertIsNotNone(hit, lang)
            self.assertEqual(hit.reason, "faq_parcerias", lang)
            self.assertEqual(hit.answer, t("faq_parcerias_jtm", lang), lang)

    def test_sub_faqs_pt(self):
        casos = {
            "Como faço pra cadastrar meu canal?": "faq_parcerias_cadastro",
            "Sou influencer, quero divulgar vocês": "faq_parcerias_cadastro",
            "O que precisa pra cadastrar o canal?": "faq_parcerias_cadastro",
            "Já me cadastrei, e agora?": "faq_parcerias_status",
            "Vocês aceitam permuta?": "faq_parcerias_permuta",
            "Quais os formatos de divulgação?": "faq_parcerias_formatos",
            "Qual o alcance total da rede?": "faq_parcerias_formatos",
            "Onde mando minha proposta?": "faq_parcerias_contato",
            "Qual o prazo de retorno?": "faq_parcerias_prazo",
            "Minha marca é dos Estados Unidos, tem parceria internacional?": "faq_parcerias_escopo",
            "Quais os modelos de parceria? Tem afiliado?": "faq_parcerias_modelos",
            "Quero anunciar meu produto com você": "faq_parcerias_contratar",
            "Quero fazer uma collab com ele": "faq_parcerias_collab",
        }
        for pergunta, reason in casos.items():
            hit = self.hit(pergunta)
            self.assertIsNotNone(hit, pergunta)
            self.assertEqual(hit.reason, reason, pergunta)

    def test_sub_faqs_sem_preco_do_jonathan(self):
        # Regra dura: nenhuma resposta de parceria passa valor dele.
        perguntas = [
            "Vocês fazem parcerias?", "Quero anunciar meu produto",
            "Como cadastro meu canal?", "Vocês aceitam permuta?",
            "Quais os formatos e o alcance?", "Quais os modelos de parceria?",
            "Qual o prazo de retorno?", "Onde mando proposta?",
        ]
        for pergunta in perguntas:
            hit = self.hit(pergunta)
            self.assertIsNotNone(hit, pergunta)
            self.assertNotIn("R$", hit.answer, pergunta)

    def test_faq_nao_rouba_handoff(self):
        # Proposta/valores/negociação: a FAQ de parceria devolve ""
        # (guarda) e quem responde é o handoff.
        for texto in (
            "Quero fechar parceria com vocês",
            "Minha proposta é R$ 1.500 por um stories",
            "Quero negociar os valores da parceria",
            "Vocês trabalham com exclusividade?",
        ):
            hit = self.hit(texto)
            self.assertTrue(
                hit is None or not hit.reason.startswith("faq_parcerias"),
                (texto, hit.reason if hit else None),
            )
            handoff = route_handoff(JTM, texto)
            self.assertIsNotNone(handoff, texto)
            self.assertEqual(handoff.reason, "parceria_comercial", texto)


class TestHandoffParceria(unittest.TestCase):
    def test_handoff_campos(self):
        handoff = route_handoff(JTM, "Segue minha proposta: R$ 3.000 por 3 stories")
        self.assertIsNotNone(handoff)
        self.assertEqual(handoff.reason, "parceria_comercial")
        self.assertEqual(handoff.target_url, HUB)
        self.assertFalse(handoff.critical)
        self.assertEqual(handoff.notify_category, "parceria")

    def test_negociar_vip_nao_e_parceria(self):
        # "Negociar" sem contexto comercial NÃO é parceria: é vendas.
        handoff = route_handoff(JTM, "Quero negociar o preço do plano VIP")
        self.assertIsNotNone(handoff)
        self.assertNotEqual(handoff.reason, "parceria_comercial")

    def test_conteudo_exclusivo_nao_e_exclusividade(self):
        handoff = route_handoff(JTM, "Quero ver o conteúdo exclusivo dele")
        self.assertTrue(
            handoff is None or handoff.reason != "parceria_comercial",
            handoff.reason if handoff else None,
        )

    def test_service_alerta_nao_critico(self):
        alerts: list[str] = []
        cfg = ServiceConfig(openai_api_key="fake", openai_model="fake")
        svc = BotService(JTM, cfg, ai=FailingAI(), notify_fn=alerts.append)
        out = svc.reply_full(777001, "Quero fechar parceria, minha proposta é R$ 2.000")
        self.assertIn(EMAIL, out.text)
        self.assertEqual(len(alerts), 1)
        self.assertIn("parceria", alerts[0].lower())
        self.assertIn(HUB, _urls(out.reply_markup))

    def test_service_faq_sem_alerta(self):
        alerts: list[str] = []
        cfg = ServiceConfig(openai_api_key="fake", openai_model="fake")
        svc = BotService(JTM, cfg, ai=FailingAI(), notify_fn=alerts.append)
        out = svc.reply_full(777002, "Como faço pra cadastrar meu canal?")
        self.assertIn(CADASTRAR, out.text)
        self.assertEqual(alerts, [])


class TestParceriasLH(unittest.TestCase):
    def test_faq_curta_lh(self):
        hit = route_faq(LH, "Vocês fazem parceria pra divulgar minha marca?", "post")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_parcerias")
        self.assertIn(HUB, hit.answer)
        self.assertIn("@JontattomassoIA_bot", hit.answer)

    def test_faq_curta_lh_en(self):
        hit = route_faq(LH, "Do you do partnerships?", "post", "en")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.answer, t("faq_parcerias_lh", "en"))


class TestBotoesParcerias(unittest.TestCase):
    def test_botoes_faq_jtm(self):
        markup = faq_keyboard(JTM, "faq_parcerias", "parcerias", "pt-BR")
        urls = _urls(markup)
        self.assertIn(CONTRATAR, urls)
        self.assertIn(CADASTRAR, urls)
        self.assertIn(HUB, urls)

    def test_botoes_handoff(self):
        handoff = route_handoff(JTM, "Quero negociar uma parceria")
        self.assertIsNotNone(handoff)
        self.assertIn(HUB, _urls(handoff_keyboard(JTM, handoff, "pt-BR")))

    def test_botoes_lh(self):
        markup = faq_keyboard(LH, "faq_parcerias", "parceria", "pt-BR")
        urls = _urls(markup)
        self.assertIn(HUB, urls)
        self.assertIn("https://t.me/JontattomassoIA_bot", urls)


if __name__ == "__main__":
    unittest.main()
