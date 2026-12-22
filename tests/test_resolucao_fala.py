"""Correção da correção (22/12/2026, pós-ao vivo) — "a fala do usuário
manda" na resolução de idioma.

O seletor 1x passou nos testes locais mas FALHOU AO VIVO: o Telegram
do Jonathan (e de qualquer brasileiro) manda language_code="pt" em
TODA mensagem, e a ordem antiga (salvo > language_code > texto) nunca
consultava o texto — "Hello are you speack germany" recebia menu em
português e o seletor nunca disparava. Os testes locais não simulavam
language_code="pt" junto de texto estrangeiro.

Nova ordem (language.resolve_language): TEXTO CONFIANTE > salvo >
language_code > heurística. Os cenários (a)–(g) são os exatos do
pedido do Jonathan, todos com o language_code realista simulado.

Roda com a IA stubada em 429 (cenário do relatório sem IA): os casos
de conversa livre caem no fallback localizado, que é onde o idioma
resolvido aparece.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bots.i18n import t  # noqa: E402
from bots.language import detect_language_confident, resolve_language  # noqa: E402
from test_contingencia import SwitchableAI  # noqa: E402
from test_correcao_20261222 import has_selector, make_service  # noqa: E402

SPEACK = "Hello are you speack germany"  # o caso real do print (22/12)
LINK_SITE = "me passa o link do site"


class ConfiancaTest(unittest.TestCase):
    """O limiar de evidência de detect_language_confident."""

    def test_confiantes(self):
        self.assertEqual(detect_language_confident(SPEACK), "en")
        self.assertEqual(detect_language_confident(LINK_SITE), "pt-BR")
        self.assertEqual(detect_language_confident("Quanto custa o VIP?"), "pt-BR")
        self.assertEqual(detect_language_confident("How much is the VIP?"), "en")
        self.assertEqual(detect_language_confident("こんにちは"), "ja")
        self.assertEqual(detect_language_confident("नमस्ते"), "hi")
        self.assertEqual(detect_language_confident("नमस्कार"), "mr")

    def test_nao_confiantes(self):
        # Gibberish, vazio e palavra isolada NÃO trocam idioma sozinhos.
        for txt in ("asdf qwer", "", "hello", "obrigado", "thanks", "bonjour"):
            self.assertIsNone(detect_language_confident(txt), txt)
        # Escrita arábica compartilhada sem evidência bastante: a
        # saudação urdu NÃO pode ser chutada como persa.
        self.assertIsNone(detect_language_confident("السلام علیکم"))
        # Frase mista es × pt sem folga ("horario" é marcador dos dois).
        self.assertIsNone(
            detect_language_confident("¡Hola! ¿Cuál es el horario de atención?")
        )
        # Empate no topo (id × ms, 1 × 1).
        self.assertIsNone(detect_language_confident("Berapa harga VIP?"))

    def test_resolucao_ordem_nova(self):
        # Texto confiante vence salvo E language_code.
        self.assertEqual(resolve_language(SPEACK, "pt", "pt-BR"), "en")
        self.assertEqual(resolve_language(LINK_SITE, "en", "en"), "pt-BR")
        # Sem texto confiante: salvo > code > padrão.
        self.assertEqual(resolve_language("asdf qwer", "de", "fr"), "fr")
        self.assertEqual(resolve_language("asdf qwer", "de", None), "de")
        self.assertEqual(resolve_language("asdf qwer", "pt", None), "pt-BR")
        self.assertEqual(resolve_language("obrigado", None, "en"), "en")


class CenariosFalaTest(unittest.TestCase):
    """Os cenários (a)–(g) do pedido, nos dois bots quando aplicável."""

    def test_a_code_pt_texto_en_responde_en_com_seletor(self):
        # (a) language_code="pt", sem salvo, texto en confiante →
        # resposta em en + seletor anexado (JTM e LH). É o caso ao
        # vivo que falhou: o code "pt" NÃO pode mais vencer a fala.
        for org_id, key in (
            ("jontattomasso", "ai_fallback_jtm"),
            ("los_hombres", "ai_fallback_lh"),
        ):
            ai = SwitchableAI(failing=True)
            svc = make_service(org_id, ai=ai)
            out = svc.reply_full(9001, SPEACK, language_code="pt")
            self.assertEqual(out.text, t(key, "en"), org_id)
            self.assertTrue(has_selector(out.reply_markup), org_id)
            self.assertEqual(svc.saved_language(9001), "en", org_id)

    def test_b_code_pt_texto_pt_sem_seletor(self):
        # (b) language_code="pt", sem salvo, texto pt-BR confiante →
        # pt-BR, sem seletor.
        for org_id, trecho in (
            ("jontattomasso", "https://jontattomasso.com/"),
            ("los_hombres", "https://www.loshombres.com.br/"),
        ):
            ai = SwitchableAI(failing=True)
            svc = make_service(org_id, ai=ai)
            out = svc.reply_full(9002, LINK_SITE, language_code="pt")
            self.assertIn(trecho, out.text, org_id)
            self.assertFalse(has_selector(out.reply_markup), org_id)
            self.assertIsNone(svc.saved_language(9002), org_id)

    def test_c_code_en_texto_pt_responde_pt(self):
        # (c) language_code="en", sem salvo, texto pt-BR confiável →
        # resposta pt-BR (a fala vence o code nos dois sentidos).
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(9003, LINK_SITE, language_code="en")
        self.assertIn("https://jontattomasso.com/", out.text)
        self.assertFalse(has_selector(out.reply_markup))
        self.assertIsNone(svc.saved_language(9003))

    def test_d_salvo_pt_texto_en_responde_en_sem_tocar_no_salvo(self):
        # (d) salvo="pt-BR" explícito (pelo seletor), code="pt", texto
        # en confiante → resposta em en; o salvo CONTINUA pt-BR e a
        # próxima mensagem em pt responde em pt.
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        svc.handle_callback(9004, "lang:set:pt-BR", "cq", 1)
        self.assertEqual(svc.saved_language(9004), "pt-BR")
        out = svc.reply_full(9004, SPEACK, language_code="pt")
        self.assertEqual(out.text, t("ai_fallback_jtm", "en"))
        self.assertFalse(has_selector(out.reply_markup))  # seletor já visto
        self.assertEqual(svc.saved_language(9004), "pt-BR")  # salvo intacto
        out2 = svc.reply_full(9004, LINK_SITE, language_code="pt")
        self.assertIn("https://jontattomasso.com/", out2.text)
        self.assertEqual(svc.saved_language(9004), "pt-BR")

    def test_e_salvo_en_texto_en_sem_seletor_novo(self):
        # (e) salvo="en", texto en → sem seletor novo.
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        svc.handle_callback(9005, "lang:set:en", "cq", 1)
        out = svc.reply_full(9005, "How much is the VIP?", language_code="pt")
        self.assertIn("$29.90", out.text)  # FAQ de preço em inglês
        self.assertFalse(has_selector(out.reply_markup))
        self.assertEqual(svc.saved_language(9005), "en")

    def test_f_gibberish_code_pt_fica_pt(self):
        # (f) "asdf qwer" com language_code="pt" → pt-BR, sem troca e
        # sem seletor.
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(9006, "asdf qwer", language_code="pt")
        self.assertEqual(out.text, t("ai_fallback_jtm", "pt-BR"))
        self.assertFalse(has_selector(out.reply_markup))
        self.assertIsNone(svc.saved_language(9006))

    def test_g_segunda_mensagem_en_sem_seletor_de_novo(self):
        # (g) segunda mensagem em inglês do mesmo usuário → o seletor
        # NÃO aparece de novo (a provisória da 1ª segue valendo).
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out1 = svc.reply_full(9007, SPEACK, language_code="pt")
        self.assertTrue(has_selector(out1.reply_markup))
        out2 = svc.reply_full(9007, "How much is the VIP?", language_code="pt")
        self.assertIn("$29.90", out2.text)
        self.assertFalse(has_selector(out2.reply_markup))
        self.assertEqual(svc.saved_language(9007), "en")


if __name__ == "__main__":
    unittest.main()
