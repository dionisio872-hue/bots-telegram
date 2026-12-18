"""Testes do C-3 (catálogo de links carregado do JSON) e do F-4 (?lang=)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

from bots.links import get_catalog, with_lang  # noqa: E402


class LinksCatalogTest(unittest.TestCase):
    def setUp(self):
        self.catalog = get_catalog()

    def test_carrega_19_tecnicas(self):
        self.assertEqual(len(self.catalog.techniques), 19)

    def test_destinos_gerais(self):
        self.assertIn("loshombres.com.br", self.catalog.destinations["site"])
        self.assertIn("wa.me", self.catalog.destinations["whatsapp"])

    def test_acha_tecnica_por_apelido(self):
        tech = self.catalog.find_technique("quero a nuru")
        self.assertIsNotNone(tech)
        self.assertEqual(tech.name, "Nuru Summa")

    def test_nome_mais_longo_vence(self):
        tech = self.catalog.find_technique("quero nuru casal")
        self.assertIsNotNone(tech)
        self.assertEqual(tech.name, "Nuru Casal")

    def test_acha_4_maos(self):
        tech = self.catalog.find_technique("massagem 4 mãos pra casal de amigos")
        self.assertIsNotNone(tech)
        self.assertEqual(tech.name, "Relaxante 4 Mãos")

    def test_tecnica_inexistente(self):
        self.assertIsNone(self.catalog.find_technique("quero uma pizza"))

    def test_form_url_com_idioma(self):
        tech = self.catalog.find_technique("nuru")
        self.assertEqual(
            self.catalog.form_url(tech, "en"),
            "https://los-hombres-v5-previa.dionisio872.chatgpt.site/m/nuru?lang=en",
        )
        self.assertEqual(
            self.catalog.form_url(tech, "pt-BR"),
            "https://los-hombres-v5-previa.dionisio872.chatgpt.site/m/nuru?lang=pt",
        )

    def test_form_url_geral(self):
        self.assertEqual(
            self.catalog.form_url(None, "es"),
            "https://los-hombres-v5-previa.dionisio872.chatgpt.site/?lang=es",
        )


class WithLangTest(unittest.TestCase):
    def test_so_mexe_no_dominio_do_formulario(self):
        self.assertEqual(
            with_lang("https://www.loshombres.com.br/tabela.html", "en"),
            "https://www.loshombres.com.br/tabela.html",
        )

    def test_idioma_fora_da_lista_cai_para_pt(self):
        url = with_lang("https://los-hombres-v5-previa.dionisio872.chatgpt.site/m/nuru", "xx")
        self.assertIn("lang=pt", url)

    def test_preserva_query_existente(self):
        url = with_lang("https://x.dionisio872.chatgpt.site/m/a?foo=1", "de")
        self.assertIn("foo=1", url)
        self.assertIn("lang=de", url)


if __name__ == "__main__":
    unittest.main()
