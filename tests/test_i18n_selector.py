"""Testes das correções de idioma v2: resolução, seletor e templates.

Cobre:
- normalize_language_code (tl→fil, zh-hans/zh-hant→zh-CN, pt→pt-BR);
- detecção por escrita: kana ANTES do Han (ja × zh), desambiguação
  ar × fa × ur e hi × mr, regressões pt × it/es em frases curtas;
- prioridade da resolução: salvo > language_code > texto;
- seletor de idioma: teclado (2 páginas × 15), callbacks, /start,
  /idioma, preferência persistida no state (sem colidir com a reserva);
- respostas determinísticas localizadas (handoff, /help, mídia) e a
  trava que impede texto pt-BR fixo de sair para outro idioma.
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

from bots import i18n  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.language import (  # noqa: E402
    LANGUAGE_CODES,
    LANGUAGE_NAMES,
    detect_language,
    normalize_language_code,
    resolve_language,
)
from bots.langselect import build_keyboard, page_count, parse_callback  # noqa: E402
from bots.service import BotService  # noqa: E402


class FakeAI:
    def __init__(self):
        self.calls = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "RESPOSTA-DA-IA-FAKE"


def make_services():
    ai = FakeAI()
    notes: list[str] = []
    cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
    lh = BotService(ORGS["los_hombres"], cfg, ai=ai, notify_fn=notes.append)
    jtm = BotService(ORGS["jontattomasso"], cfg, ai=ai, notify_fn=notes.append)
    return lh, jtm, ai


class NormalizeTest(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(normalize_language_code("tl"), "fil")
        self.assertEqual(normalize_language_code("zh-hans"), "zh-CN")
        self.assertEqual(normalize_language_code("zh-Hant"), "zh-CN")
        self.assertEqual(normalize_language_code("pt"), "pt-BR")
        self.assertEqual(normalize_language_code("pt-br"), "pt-BR")
        self.assertEqual(normalize_language_code("en-US"), "en")
        self.assertEqual(normalize_language_code("de"), "de")

    def test_desconhecido_retorna_none(self):
        self.assertIsNone(normalize_language_code("xx"))
        self.assertIsNone(normalize_language_code(""))
        self.assertIsNone(normalize_language_code(None))


class DetectTest(unittest.TestCase):
    def test_kana_antes_do_han(self):
        # Japonês com kanji NÃO pode virar chinês (bug v1).
        self.assertEqual(detect_language("営業時間を教えてください"), "ja")
        self.assertEqual(detect_language("营业时间是几点？"), "zh-CN")

    def test_arabico_desambiguado(self):
        self.assertEqual(detect_language("آپ کے اوقات کار کیا ہیں؟"), "ur")
        self.assertEqual(detect_language("ساعات کاری شما چیست؟"), "fa")
        self.assertEqual(detect_language("ما هي ساعات العمل لديكم؟"), "ar")

    def test_devanagari_desambiguado(self):
        self.assertEqual(detect_language("नमस्कार! तुमची उघडण्याची वेळ काय आहे?"), "mr")
        self.assertEqual(detect_language("नमस्ते! आपके खुलने का समय क्या है?"), "hi")

    def test_escritas_proprias(self):
        self.assertEqual(detect_language("হ্যালো! আপনাদের খোলার সময় কখন?"), "bn")
        self.assertEqual(detect_language("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਤੁਹਾਡੇ ਖੁੱਲ੍ਹਣ ਦਾ ਸਮਾਂ ਕੀ ਹੈ?"), "pa")
        self.assertEqual(detect_language("வணக்கம்! உங்கள் திறந்திருக்கும் நேரம் என்ன?"), "ta")
        self.assertEqual(detect_language("నమస్కారం! మీరు తెరిచే సమయం ఎంత?"), "te")
        self.assertEqual(detect_language("안녕하세요! 영업 시간이 어떻게 되나요?"), "ko")
        self.assertEqual(detect_language("สวัสดีครับ เวลาเปิดทำการคือกี่โมงครับ"), "th")

    def test_regressoes_pt(self):
        # Frases pt curtas com palavras compartilhadas não viram it/es.
        self.assertEqual(detect_language("posso encontrar o jonathan pessoalmente? pago bem"), "pt-BR")
        self.assertEqual(detect_language("quanto é o sinal pra reservar?"), "pt-BR")

    def test_latinos_conhecidos(self):
        self.assertEqual(detect_language("Hallo! Wat zijn uw openingstijden?"), "nl")
        self.assertEqual(detect_language("Xin chào! Giờ mở cửa của bạn là mấy giờ?"), "vi")
        self.assertEqual(detect_language("Ciao! Quali sono i vostri orari di apertura?"), "it")
        self.assertEqual(detect_language("¿Cuánto cuesta un masaje?"), "es")


class ResolveTest(unittest.TestCase):
    def test_prioridade_salvo_depois_codigo_depois_texto(self):
        self.assertEqual(resolve_language("bonjour", "fr", "de"), "de")
        self.assertEqual(resolve_language("bonjour", "fr", None), "fr")
        self.assertEqual(resolve_language("bonjour", None, None), "fr")
        self.assertEqual(resolve_language("bonjour", "xx", None), "fr")
        self.assertEqual(resolve_language("", None, None), "pt-BR")


class KeyboardTest(unittest.TestCase):
    def test_duas_paginas_cobrem_os_30(self):
        self.assertEqual(page_count(), 2)
        codes = []
        for page in range(page_count()):
            kb = build_keyboard(page)
            for row in kb["inline_keyboard"]:
                for btn in row:
                    data = btn["callback_data"]
                    if data.startswith("lang:set:"):
                        codes.append(data.split(":", 2)[2])
        self.assertEqual(sorted(codes), sorted(LANGUAGE_CODES))

    def test_botoes_tem_nome_e_navegacao(self):
        kb = build_keyboard(0)
        first = kb["inline_keyboard"][0][0]
        self.assertIn(LANGUAGE_NAMES["pt-BR"], first["text"])
        last_row = kb["inline_keyboard"][-1]
        self.assertTrue(last_row[0]["callback_data"].startswith("lang:page:"))

    def test_parse_callback(self):
        self.assertEqual(parse_callback("lang:set:fr"), ("set", "fr"))
        self.assertEqual(parse_callback("lang:page:1"), ("page", "1"))
        self.assertIsNone(parse_callback("lang:set:xx"))
        self.assertIsNone(parse_callback("outra:coisa"))
        self.assertIsNone(parse_callback(""))


class SelectorFlowTest(unittest.TestCase):
    def setUp(self):
        self.lh, self.jtm, self.ai = make_services()

    def test_start_sem_salvo_abre_seletor(self):
        out = self.lh.reply_full(42, "/start")
        self.assertEqual(out.text, i18n.SELECTOR_PROMPT)
        self.assertIsNotNone(out.reply_markup)

    def test_toque_salva_e_da_boas_vindas_no_idioma(self):
        out = self.lh.handle_callback(42, "lang:set:fr", "cb1", 10)
        self.assertIsNotNone(out)
        self.assertEqual(self.lh.saved_language(42), "fr")
        self.assertIn(i18n.t("lang_chosen", "fr", name=LANGUAGE_NAMES["fr"]), out.text)
        self.assertIn(i18n.t("start_lh", "fr"), out.text)
        self.assertEqual(out.callback_answer[0], "cb1")

    def test_start_com_salvo_vai_direto(self):
        self.lh.handle_callback(42, "lang:set:de")
        out = self.lh.reply_full(42, "/start")
        self.assertEqual(out.text, i18n.t("start_lh", "de"))
        # FRENTE 2 (18/12/2026): as boas-vindas ganham os botões estilo
        # app (URLs), NÃO o teclado do seletor de idioma.
        self.assertIsNotNone(out.reply_markup)
        callbacks = [
            btn.get("callback_data", "")
            for row in out.reply_markup["inline_keyboard"] for btn in row
        ]
        self.assertFalse(any(c.startswith("lang:") for c in callbacks))
        urls = [btn.get("url", "") for row in out.reply_markup["inline_keyboard"] for btn in row]
        self.assertTrue(any("loshombres.com.br/agendar" in u for u in urls))

    def test_idioma_reabre_seletor_mesmo_com_salvo(self):
        self.lh.handle_callback(42, "lang:set:de")
        for cmd in ("/idioma", "/language"):
            out = self.lh.reply_full(42, cmd)
            self.assertIsNotNone(out.reply_markup, cmd)

    def test_pagina_troca_teclado_sem_salvar(self):
        out = self.lh.handle_callback(42, "lang:page:1", "cb2", 10)
        self.assertIsNotNone(out)
        self.assertIsNotNone(out.edit_markup)
        self.assertEqual(out.edit_markup[1], 10)
        self.assertIsNone(self.lh.saved_language(42))

    def test_salvo_nao_colide_com_estado_da_reserva(self):
        self.lh.handle_callback(42, "lang:set:es")
        self.assertIsNone(self.lh.state.get("los_hombres", 42))

    def test_salvo_vence_language_code(self):
        # Ajuste 22/12/2026 (a fala manda): "How much is the VIP?" é
        # inglês CONFIANTE e agora vence até o salvo (cenário (d) de
        # test_resolucao_fala). Pra isolar salvo × language_code, o
        # texto aqui é propositalmente NÃO confiante ("preço" sozinho
        # não decide idioma) — e dispara a mesma FAQ de preço.
        self.jtm.handle_callback(7, "lang:set:de")
        r = self.jtm.reply(7, "preço do vip", language_code="en")
        self.assertEqual(r, i18n.t("faq_preco_jtm", "de",
                                   plans="Monthly $29.90 · Quarterly $53.99 · Semiannual $107.99",
                                   alt="Mensal R$ 59,90 · Trimestral R$ 89,98 · Semestral R$ 149,99",
                                   bot="@Jontattomasso_bot"))


class LocalizedDeterministicTest(unittest.TestCase):
    def setUp(self):
        self.lh, self.jtm, self.ai = make_services()

    def test_handoff_jtm_em_frances_via_language_code(self):
        # Ajuste 22/12/2026 (a fala manda): "I want to subscribe to
        # the VIP" é inglês confiante e agora responderia em inglês.
        # O texto aqui é francês CURTO sem evidência bastante ("veux"
        # sozinho não é confiante) — quem decide é o language_code,
        # que é o que este teste mede.
        r = self.jtm.reply(9, "je veux le VIP", language_code="fr")
        expected = i18n.t(
            "handoff_generic", "fr",
            target="bot de vendas @Jontattomasso_bot — https://t.me/Jontattomasso_bot",
        )
        self.assertEqual(r, expected)

    def test_help_lh_em_alemao(self):
        r = self.lh.reply(9, "/help", language_code="de")
        self.assertEqual(r, i18n.t("help_lh", "de"))

    def test_midia_lh_em_espanhol(self):
        r = self.lh.reply_media(9, "photo", language_code="es")
        expected = i18n.t("media_lh_photo", "es",
                          label="WhatsApp do estúdio Los Hombres",
                          url="https://wa.me/5531983244713")
        self.assertEqual(r, expected)

    def test_faq_string_pt_nao_dispara_em_outro_idioma(self):
        org = ORGS["jontattomasso"]
        self.assertIsNone(route_faq(org, "quero conteúdo grátis", "post", "fr"))
        self.assertIsNotNone(route_faq(org, "quero conteúdo grátis", "post", "pt-BR"))
        org_lh = ORGS["los_hombres"]
        self.assertIsNone(route_faq(org_lh, "qual o endereço?", "post", "de"))
        self.assertIsNotNone(route_faq(org_lh, "qual o endereço?", "post", "pt-BR"))

    def test_templates_completos_nos_30(self):
        keys = set(i18n.TEXTS["pt-BR"])
        self.assertEqual(set(i18n.TEXTS), set(LANGUAGE_CODES))
        for lang, texts in i18n.TEXTS.items():
            self.assertEqual(set(texts), keys, lang)


if __name__ == "__main__":
    unittest.main()
