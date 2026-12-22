"""Seletor de idioma com busca por nome (22/12/2026).

Pedido do Jonathan ao testar o /idioma no celular: "não apareceu
todos os idiomas; seria melhor um seletor com busca por nome". Dois
problemas corrigidos:

1. RÓTULO DE NAVEGAÇÃO TROADO: _PAGE_LABELS era indexado pela página
   de DESTINO — na página 0 o botão dizia "⬅️ Back / Voltar"
   (escondendo os outros 15 idiomas) e na página 1, "➡️ More / Mais".
   Agora o rótulo segue a página ATUAL/direção: página 0 →
   "➡️ Mais idiomas / More"; página 1 → "⬅️ Voltar / Back".

2. BUSCA POR NOME: o Telegram não tem campo de busca em teclado
   inline; o equivalente é o botão "🔎 Buscar idioma / Search"
   (callback lang:search) → o bot pede o nome digitado → a próxima
   mensagem é a busca (language.search_languages): 1 match aplica o
   idioma pelo mesmo caminho do toque; vários mostram teclado só
   com os matches; 0 avisa e reexibe o seletor. Pendência limpa em
   comando, em qualquer callback e em todo desfecho; dentro do fluxo
   de reserva a busca NÃO sequestra a mensagem; sem pendência, nome
   de idioma digitado é conversa normal.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.i18n import SELECTOR_PROMPT, t  # noqa: E402
from bots.language import (  # noqa: E402
    LANGUAGE_NAMES,
    search_languages,
    search_languages_fuzzy,
)
from bots.langselect import (  # noqa: E402
    build_keyboard,
    build_matches_keyboard,
    parse_callback,
)
from bots.service import BotService  # noqa: E402
from test_contingencia import FakeAdapter, SwitchableAI  # noqa: E402
from test_correcao_20261222 import callbacks_of, make_service  # noqa: E402


def nav_button(markup, target_page: int) -> dict:
    for row in markup["inline_keyboard"]:
        for btn in row:
            if btn.get("callback_data") == f"lang:page:{target_page}":
                return btn
    raise AssertionError(f"sem botão de navegação pra página {target_page}")


def search_button(markup) -> dict | None:
    for row in markup["inline_keyboard"]:
        for btn in row:
            if btn.get("callback_data") == "lang:search":
                return btn
    return None


class RotulosPaginaTest(unittest.TestCase):
    def test_pagina_0_avanca(self):
        btn = nav_button(build_keyboard(0), 1)
        self.assertEqual(btn["text"], "➡️ Mais idiomas / More")

    def test_pagina_1_volta(self):
        btn = nav_button(build_keyboard(1), 0)
        self.assertEqual(btn["text"], "⬅️ Voltar / Back")

    def test_botao_de_busca_nas_duas_paginas(self):
        for page in (0, 1):
            btn = search_button(build_keyboard(page))
            self.assertIsNotNone(btn, f"página {page}")
            self.assertEqual(btn["text"], "🔎 Buscar idioma / Search")

    def test_prompt_avisa_da_busca(self):
        self.assertIn("🔎", SELECTOR_PROMPT)

    def test_parse_callback_search(self):
        self.assertEqual(parse_callback("lang:search"), ("search", ""))

    def test_teclado_de_matches_so_tem_os_matches(self):
        kb = build_matches_keyboard(["ms", "id"])
        self.assertEqual(callbacks_of(kb), ["lang:set:ms", "lang:set:id"])


class SearchLanguagesTest(unittest.TestCase):
    def test_nomes_exatos(self):
        self.assertEqual(search_languages("polski"), ["pl"])
        self.assertEqual(search_languages("한국어"), ["ko"])
        self.assertEqual(search_languages("Türkçe"), ["tr"])
        self.assertEqual(search_languages("português"), ["pt-BR"])
        self.assertEqual(search_languages("हिन्दी"), ["hi"])

    def test_nomes_em_pt_e_apelidos(self):
        self.assertEqual(search_languages("turco"), ["tr"])
        self.assertEqual(search_languages("mandarin"), ["zh-CN"])
        self.assertEqual(search_languages("mandarim"), ["zh-CN"])
        self.assertEqual(search_languages("tagalog"), ["fil"])
        self.assertEqual(search_languages("farsi"), ["fa"])
        self.assertEqual(search_languages("persa"), ["fa"])
        self.assertEqual(search_languages("english"), ["en"])

    def test_bahasa_casa_os_dois(self):
        self.assertEqual(search_languages("bahasa"), ["ms", "id"])
        self.assertEqual(search_languages("bahasa indonesia"), ["id"])

    def test_codigo_casa(self):
        self.assertEqual(search_languages("en"), ["en"])
        self.assertEqual(search_languages("pt"), ["pt-BR"])

    def test_sem_match(self):
        self.assertEqual(search_languages("xyzqq"), [])
        self.assertEqual(search_languages(""), [])


class BuscaFlowTest(unittest.TestCase):
    def setUp(self):
        self.lh, self.jtm = make_service("los_hombres"), make_service("jontattomasso")

    def _abre_busca(self, svc, chat, language_code=None):
        return svc.handle_callback(chat, "lang:search", "cbq", 10, language_code)

    def test_callback_pede_o_nome_no_idioma_do_usuario(self):
        out = self._abre_busca(self.jtm, 42, language_code="de")
        self.assertEqual(out.text, t("lang_search_ask", "de"))
        self.assertTrue(self.jtm._lang_search_pending(42))

    def test_um_match_aplica_e_confirma(self):
        self._abre_busca(self.jtm, 42)
        out = self.jtm.reply_full(42, "polski")
        self.assertEqual(self.jtm.saved_language(42), "pl")
        chosen = t("lang_chosen", "pl", name=LANGUAGE_NAMES["pl"])
        self.assertIn(chosen, out.text)
        self.assertIn(t("start_jtm", "pl"), out.text)
        self.assertFalse(self.jtm._lang_search_pending(42))

    def test_um_match_coreano_e_turco(self):
        self._abre_busca(self.lh, 43)
        self.lh.reply_full(43, "한국어")
        self.assertEqual(self.lh.saved_language(43), "ko")
        self._abre_busca(self.lh, 44)
        self.lh.reply_full(44, "turco")
        self.assertEqual(self.lh.saved_language(44), "tr")

    def test_varios_matches_mostram_teclado_e_limpam(self):
        self._abre_busca(self.jtm, 45)
        out = self.jtm.reply_full(45, "bahasa")
        self.assertEqual(out.text, t("lang_search_choose", "pt-BR"))
        self.assertEqual(callbacks_of(out.reply_markup), ["lang:set:ms", "lang:set:id"])
        self.assertIsNone(self.jtm.saved_language(45))
        self.assertFalse(self.jtm._lang_search_pending(45))
        # Pendência limpa: digitar outro nome NÃO aplica nada.
        self.jtm.reply_full(45, "polski")
        self.assertIsNone(self.jtm.saved_language(45))

    def test_toque_no_match_aplica(self):
        self._abre_busca(self.jtm, 46)
        self.jtm.reply_full(46, "bahasa")
        self.jtm.handle_callback(46, "lang:set:id", "cbq", 11)
        self.assertEqual(self.jtm.saved_language(46), "id")

    def test_sem_match_avisa_reexibe_seletor_e_limpa(self):
        self._abre_busca(self.jtm, 47)
        out = self.jtm.reply_full(47, "xyzqq")
        self.assertEqual(out.text, t("lang_search_not_found", "pt-BR"))
        self.assertTrue(
            any(cb.startswith("lang:set:") for cb in callbacks_of(out.reply_markup))
        )
        self.assertIsNone(self.jtm.saved_language(47))
        self.assertFalse(self.jtm._lang_search_pending(47))

    def test_comando_limpa_pendencia(self):
        self._abre_busca(self.jtm, 48)
        self.jtm.reply_full(48, "/start")
        self.assertFalse(self.jtm._lang_search_pending(48))
        self.jtm.reply_full(48, "polski")
        self.assertIsNone(self.jtm.saved_language(48))

    def test_outro_callback_limpa_pendencia(self):
        self._abre_busca(self.jtm, 49)
        self.jtm.handle_callback(49, "lang:page:1", "cbq", 10)
        self.assertFalse(self.jtm._lang_search_pending(49))

    def test_nome_sem_pendencia_e_conversa_normal(self):
        out = self.jtm.reply_full(50, "polski")
        self.assertIsNone(self.jtm.saved_language(50))
        self.assertNotIn(t("lang_chosen", "pl", name="Polski"), out.text)


class BuscaNaoSequestraReservaTest(unittest.TestCase):
    def test_busca_pendente_nao_sequestra_o_fluxo(self):
        cfg = ServiceConfig(openai_api_key="fake", openai_model="fake", agenda_ativa=True)
        svc = BotService(
            ORGS["los_hombres"], cfg,
            ai=SwitchableAI(failing=True),
            notify_fn=lambda *_: None,
            calendar_adapter=FakeAdapter(),
        )
        chat = 60
        svc.reply_full(chat, "quero agendar")
        self.assertTrue(svc.booking.in_flow("los_hombres", chat))
        svc.handle_callback(chat, "lang:search", "cbq", 10)
        self.assertTrue(svc._lang_search_pending(chat))
        out = svc.reply_full(chat, "polski")
        # Quem respondeu foi o fluxo (etapa/não-entendi), não a busca:
        # idioma nenhum foi aplicado e o fluxo segue aberto.
        self.assertIsNone(svc.saved_language(chat))
        self.assertNotIn(t("lang_chosen", "pl", name="Polski"), out.text)
        self.assertTrue(svc.booking.in_flow("los_hombres", chat))


class FuzzySearchTest(unittest.TestCase):
    """Tolerância a erro de digitação (22/12/2026): o Jonathan
    digitou "Wnglish" (W vizinho do E) e caiu no "não encontrei"."""

    def test_typos_citados_viajam_como_gatilho_exato(self):
        self.assertEqual(search_languages("Wnglish"), ["en"])
        self.assertEqual(search_languages("inglish"), ["en"])
        self.assertEqual(search_languages("englis"), ["en"])

    def test_apelidos_que_o_fuzzy_nao_alcanca(self):
        # "portuga" está a distância 3 de "portugues" (fora do limiar)
        # e "aleman" é o nome do alemão em espanhol: gatilhos exatos.
        self.assertEqual(search_languages("portuga"), ["pt-BR"])
        self.assertEqual(search_languages("aleman"), ["de"])

    def test_fuzzy_distancias_reais(self):
        # Transposição de vizinhas custa 1 (Damerau-Levenshtein).
        self.assertEqual(search_languages_fuzzy("Enlgish"), [("en", 1)])
        # "franse" x "frances" (nome PT normalizado): distância 2.
        self.assertEqual(search_languages_fuzzy("franse"), [("fr", 2)])
        # "bahsa" x token "bahasa": distância 1 nos DOIS idiomas.
        self.assertEqual(
            search_languages_fuzzy("bahsa"), [("ms", 1), ("id", 1)]
        )

    def test_fuzzy_gibberish_sem_candidato(self):
        self.assertEqual(search_languages_fuzzy("xyzqq"), [])
        self.assertEqual(search_languages_fuzzy("asdf"), [])

    def test_exato_vence_o_fuzzy(self):
        # Sem acento casa EXATO pela normalização — fuzzy nem entra.
        self.assertEqual(search_languages("portugues"), ["pt-BR"])
        # "bahasa" segue ms+id pela via exata/contém, não pelo fuzzy.
        self.assertEqual(search_languages("bahasa"), ["ms", "id"])
        # Código curto ambíguo casa o código exato antes de tudo.
        self.assertEqual(search_languages("en"), ["en"])
        # Nome PT curto não é desviado ("árabe" sem acento = exato).
        self.assertEqual(search_languages("arabe"), ["ar"])


class BuscaFuzzyFlowTest(unittest.TestCase):
    def setUp(self):
        self.lh, self.jtm = make_service("los_hombres"), make_service("jontattomasso")

    def _abre_busca(self, svc, chat):
        return svc.handle_callback(chat, "lang:search", "cbq", 10)

    def test_wnglish_aplica_english(self):
        self._abre_busca(self.jtm, 70)
        out = self.jtm.reply_full(70, "Wnglish")
        self.assertEqual(self.jtm.saved_language(70), "en")
        self.assertIn(t("lang_chosen", "en", name="English"), out.text)

    def test_transposicao_distancia_1_aplica_direto(self):
        self._abre_busca(self.lh, 71)
        self.lh.reply_full(71, "Enlgish")
        self.assertEqual(self.lh.saved_language(71), "en")

    def test_franse_distancia_2_pede_confirmacao(self):
        self._abre_busca(self.jtm, 72)
        out = self.jtm.reply_full(72, "franse")
        self.assertEqual(out.text, t("lang_search_did_you_mean", "pt-BR"))
        self.assertEqual(
            callbacks_of(out.reply_markup), ["lang:set:fr", "lang:search"]
        )
        # NÃO aplicou sozinho; pendência limpa (o toque resolve).
        self.assertIsNone(self.jtm.saved_language(72))
        self.assertFalse(self.jtm._lang_search_pending(72))
        self.jtm.handle_callback(72, "lang:set:fr", "cbq", 11)
        self.assertEqual(self.jtm.saved_language(72), "fr")

    def test_bahsa_dois_candidatos_no_teclado(self):
        self._abre_busca(self.jtm, 73)
        out = self.jtm.reply_full(73, "bahsa")
        self.assertEqual(out.text, t("lang_search_did_you_mean", "pt-BR"))
        self.assertEqual(
            callbacks_of(out.reply_markup),
            ["lang:set:ms", "lang:set:id", "lang:search"],
        )
        self.assertIsNone(self.jtm.saved_language(73))

    def test_botao_buscar_de_novo_rearma_a_pendencia(self):
        self._abre_busca(self.jtm, 74)
        self.jtm.reply_full(74, "bahsa")
        self.jtm.handle_callback(74, "lang:search", "cbq", 12)
        self.assertTrue(self.jtm._lang_search_pending(74))
        self.jtm.reply_full(74, "polski")
        self.assertEqual(self.jtm.saved_language(74), "pl")

    def test_gibberish_continua_nao_encontrou(self):
        self._abre_busca(self.jtm, 75)
        out = self.jtm.reply_full(75, "xyzqq")
        self.assertEqual(out.text, t("lang_search_not_found", "pt-BR"))
        self.assertIsNone(self.jtm.saved_language(75))


if __name__ == "__main__":
    unittest.main()
