"""Correção 22/12/2026 — seletor de idioma 1x + melhorias do relatório
dos bots sem IA (bateria-sem-ia-completa-2026-12-21.md).

Cobre:
  A) seletor de idioma UMA vez por usuário (1ª mensagem em idioma
     ≠ pt-BR → resposta no idioma detectado + seletor; provisória
     salva; toque no seletor sobrescreve; pt-BR nunca recebe);
  B) detecção de idioma: pt-BR curto não vira mais holandês; inglês
     curto com typo ("speack germany") detecta en; holandês de
     verdade continua nl;
  C) JTM: emergência determinística, FAQ de site, suporte de vídeos,
     smalltalk combinado ("valeu, obrigado!"), typo "presço do vip";
  D) LH: lesão/saúde na emergência, preço/duração por técnica
     nomeada, reclamação por forma verbal, FAQ de site, typos de
     intenção ("horari hj tem?", "presço da relaxante").

Roda com a IA stubada em 429 (o cenário do relatório): tudo aqui é
camada padronizada — a IA nunca pode ser chamada pros casos certos.
"""
from __future__ import annotations

import sys
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.language import detect_language  # noqa: E402
from bots.service import BotService  # noqa: E402
from test_contingencia import FakeAdapter, SwitchableAI  # noqa: E402

CFG = ServiceConfig(openai_api_key="fake", openai_model="fake")


def make_service(org_id, ai=None, notes=None, booking=False):
    kwargs = dict(
        ai=ai if ai is not None else SwitchableAI(failing=True),
        notify_fn=(notes.append if notes is not None else (lambda *_: None)),
    )
    if booking:
        kwargs["calendar_adapter"] = FakeAdapter()
    return BotService(ORGS[org_id], CFG, **kwargs)


def callbacks_of(markup) -> list[str]:
    out: list[str] = []
    for row in (markup or {}).get("inline_keyboard", []):
        for btn in row:
            if btn.get("callback_data"):
                out.append(btn["callback_data"])
    return out


def urls_of(markup) -> list[str]:
    out: list[str] = []
    for row in (markup or {}).get("inline_keyboard", []):
        for btn in row:
            if btn.get("url"):
                out.append(btn["url"])
    return out


def has_selector(markup) -> bool:
    return any(cb.startswith("lang:set:") for cb in callbacks_of(markup))


# --------------------------------------------------------------------- B

class DeteccaoIdiomaTest(unittest.TestCase):
    def test_pt_curto_nao_vira_holandes(self):
        # As 3 frases EXATAS da bateria sem IA (casos 9, 47 e o de
        # suporte) que a detecção classificava como nl.
        for frase in (
            "me passa o link do site",
            "ninguém vai me responder??",
            "me machuquei durante a sessão",
        ):
            self.assertEqual(detect_language(frase), "pt-BR", frase)

    def test_ingles_curto_com_typo(self):
        self.assertEqual(detect_language("Hello are you speack germany"), "en")
        self.assertEqual(detect_language("speak germany"), "en")
        self.assertEqual(detect_language("hello are you speak germany"), "en")

    def test_holandes_de_verdade_continua_nl(self):
        # Frases nl da suíte de idiomas — não podem regredir.
        for frase in (
            "Hallo! Wat zijn uw openingstijden?",
            "Hoeveel kost een massage?",
            "Ik wil een massage boeken in Savassi",
            "Hallo! Wat is de VIP? Welke content zit er in de groep?",
            "Hoeveel kost de VIP?",
            "Ik wil me abonneren op de VIP, hoe betaal ik?",
        ):
            self.assertEqual(detect_language(frase), "nl", frase)


# --------------------------------------------------------------------- A

class SeletorUmaVezTest(unittest.TestCase):
    def test_caso_real_speack_germany(self):
        # O caso que originou a regra (print do Jonathan, 22/12/2026):
        # "Hello are you speack germany" recebia menu em PORTUGUÊS.
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(7001, "Hello are you speack germany")
        self.assertEqual(out.text, t("ai_fallback_jtm", "en"))  # resposta em inglês
        self.assertTrue(has_selector(out.reply_markup))  # seletor junto
        self.assertEqual(svc.saved_language(7001), "en")  # provisória salva

    def test_seletor_nunca_repete(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        svc.reply_full(7002, "Hello are you speack germany")
        out = svc.reply_full(7002, "Merci beaucoup")  # outro idioma depois
        self.assertFalse(has_selector(out.reply_markup))
        # A conversa segue na provisória (en), mesmo sem toque no seletor.
        self.assertEqual(svc.saved_language(7002), "en")

    def test_toque_no_seletor_sobrescreve_a_provisoria(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        svc.reply_full(7003, "Hello are you speack germany")
        out = svc.handle_callback(7003, "lang:set:fr", callback_query_id="q1")
        self.assertEqual(svc.saved_language(7003), "fr")
        self.assertIn("français", out.text.lower())
        # E depois do toque, mensagem nova NÃO traz o seletor de novo.
        out2 = svc.reply_full(7003, "asdf qwer")
        self.assertFalse(has_selector(out2.reply_markup))

    def test_pt_br_nunca_recebe_seletor(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(7004, "oi, tudo bem?", language_code="pt-br")
        self.assertFalse(has_selector(out.reply_markup))
        self.assertIsNone(svc.saved_language(7004))

    def test_start_marca_a_flag(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.reply_full(7005, "/start")
        self.assertTrue(has_selector(out.reply_markup))  # /start segue igual
        out2 = svc.reply_full(7005, "Hello, how are you?")
        self.assertFalse(has_selector(out2.reply_markup))  # não repete

    def test_language_code_dispara_o_seletor(self):
        # Detecção pelo language_code do Telegram (texto neutro).
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.reply_full(7006, "asdf qwer", language_code="de")
        self.assertEqual(out.text, t("ai_fallback_lh", "de"))
        self.assertTrue(has_selector(out.reply_markup))
        self.assertEqual(svc.saved_language(7006), "de")


# --------------------------------------------------------------------- C

class JtmCorrecaoTest(unittest.TestCase):
    def test_emergencia_deterministica_com_alerta(self):
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai, notes=notes)
        out = svc.reply_full(7101, "estou passando mal, preciso de ajuda", language_code="pt-br")
        self.assertIn("192", out.text)
        self.assertIn("jontattomasso.com", out.text)
        self.assertIn("https://jontattomasso.com/", urls_of(out.reply_markup))
        self.assertEqual(ai.calls, [])
        self.assertTrue(any("EMERGÊNCIA" in n for n in notes), notes)

    def test_emergencia_socorro(self):
        hit = route_faq(ORGS["jontattomasso"], "socorro, é uma emergência", "pre")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_emergencia")
        self.assertEqual(hit.critical_category, "emergencia")

    def test_faq_site(self):
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai, notes=notes)
        out = svc.reply_full(7102, "me passa o link do site", language_code="pt-br")
        self.assertIn("https://jontattomasso.com/", out.text)
        self.assertIn("https://jontattomasso.com/", urls_of(out.reply_markup))
        self.assertEqual(ai.calls, [])
        self.assertEqual(notes, [])  # FAQ comum NÃO gera alerta

    def test_suporte_videos(self):
        for frase in (
            "não consigo ver os vídeos",
            "os videos n carregam",
            "não abre os vídeos",
            "videos nao carregam",
        ):
            h = route_handoff(ORGS["jontattomasso"], frase)
            self.assertIsNotNone(h, frase)
            self.assertIn("suporte", h.reason, frase)

    def test_smalltalk_combinado(self):
        svc = make_service("jontattomasso")
        self.assertEqual(
            svc.reply(7103, "valeu, obrigado!", language_code="pt-br"),
            t("smalltalk_thanks", "pt-BR"),
        )
        self.assertEqual(
            svc.reply(7103, "tchau, até mais", language_code="pt-br"),
            t("smalltalk_bye", "pt-BR"),
        )
        # Pergunta de verdade NÃO vira smalltalk.
        out = svc.reply_full(7104, "valeu, quanto custa o vip?", language_code="pt-br")
        self.assertIn("59,90", out.text)

    def test_typo_presco_do_vip(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("jontattomasso", ai=ai)
        out = svc.reply_full(7105, "presço do vip", language_code="pt-br")
        self.assertIn("59,90", out.text)
        self.assertEqual(ai.calls, [])


# --------------------------------------------------------------------- D

class LhCorrecaoTest(unittest.TestCase):
    def test_lesao_vai_pra_emergencia_com_alerta(self):
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai, notes=notes)
        out = svc.reply_full(7201, "me machuquei durante a sessão", language_code="pt-br")
        self.assertIn("192", out.text)
        self.assertIn("wa.me/5531983244713", out.text)
        self.assertEqual(ai.calls, [])
        self.assertTrue(any("EMERGÊNCIA" in n for n in notes), notes)

    def test_lesao_e_dor_forte(self):
        for frase in ("tive uma lesão no ombro", "estou com uma dor forte nas costas"):
            hit = route_faq(ORGS["los_hombres"], frase, "pre")
            self.assertIsNotNone(hit, frase)
            self.assertEqual(hit.reason, "faq_emergencia", frase)

    def test_preco_por_tecnica_nomeada(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.reply_full(7202, "qual o valor da Nuru Summa?", language_code="pt-br")
        self.assertIn("Nuru Summa", out.text)
        self.assertIn("R$ 499", out.text)
        self.assertIn("https://www.loshombres.com.br/agendar", urls_of(out.reply_markup))
        self.assertEqual(ai.calls, [])

    def test_preco_e_duracao_summa(self):
        hit = route_faq(ORGS["los_hombres"], "quanto custa a Summa Experientia?", "post")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_tecnica_preco")
        self.assertIn("R$ 1.350", hit.answer)
        self.assertIn("90 minutos", hit.answer)

    def test_duracao_nuru_sem_duracao_inventada(self):
        # Nuru Summa NÃO tem duração oficial: o cartão traz o preço e
        # OMITE a duração (nada de "60 minutos" padrão).
        hit = route_faq(ORGS["los_hombres"], "quanto tempo dura a Nuru Summa?", "post")
        self.assertIsNotNone(hit)
        self.assertIn("R$ 499", hit.answer)
        self.assertNotIn("Duração", hit.answer)

    def test_tecnica_sob_consulta(self):
        hit = route_faq(ORGS["los_hombres"], "Quanto custa a Tântrica para Casais?", "post")
        self.assertIsNotNone(hit)
        self.assertIn("sob consulta", hit.answer)

    def test_tecnica_sem_dado_segue_regra_atual(self):
        # Hidrotantra: sem preço e sem duração oficiais → a FAQ nova
        # NÃO responde (segue o caminho de antes).
        hit = route_faq(ORGS["los_hombres"], "quanto custa a Hidrotantra?", "post")
        self.assertTrue(hit is None or hit.reason != "faq_tecnica_preco")

    def test_resumo_de_precos_continua(self):
        # Pergunta genérica (sem técnica) continua no resumo de preços.
        hit = route_faq(ORGS["los_hombres"], "quanto custa uma massagem?", "post")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_precos")

    def test_reclamacao_verbal_escala_com_alerta(self):
        notes: list[str] = []
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai, notes=notes)
        out = svc.reply_full(
            7203, "vocês atrasaram 40 minutos, quero meu dinheiro de volta",
            language_code="pt-br",
        )
        self.assertIn("wa.me/5531983244713", out.text)
        self.assertTrue(any("Reclamação" in n for n in notes), notes)
        h = route_handoff(ORGS["los_hombres"], "vocês atrasaram 40 minutos")
        self.assertIsNotNone(h)
        self.assertTrue(h.critical)

    def test_cliente_atrasado_nao_vira_reclamacao(self):
        # "Tô atrasado" é o CLIENTE atrasado: handoff comum, sem alerta
        # crítico de reclamação.
        h = route_handoff(ORGS["los_hombres"], "Tô atrasado, chego em 20 minutos")
        self.assertIsNotNone(h)
        self.assertFalse(h.critical)

    def test_faq_site_lh(self):
        ai = SwitchableAI(failing=True)
        svc = make_service("los_hombres", ai=ai)
        out = svc.reply_full(7204, "qual o site de vocês?", language_code="pt-br")
        self.assertIn("loshombres.com.br", out.text)
        self.assertIn("https://www.loshombres.com.br/", urls_of(out.reply_markup))
        self.assertEqual(ai.calls, [])

    def test_typo_horari_vai_pra_agenda(self):
        ai = SwitchableAI(failing=True)
        cfg = ServiceConfig(
            openai_api_key="fake", openai_model="fake", agenda_ativa=True
        )
        svc = BotService(
            ORGS["los_hombres"], cfg, ai=ai,
            notify_fn=lambda *_: None, calendar_adapter=FakeAdapter(),
        )
        out = svc.reply_full(7205, "horari hj tem?", language_code="pt-br")
        self.assertNotEqual(out.text, t("ai_fallback_lh", "pt-BR"))
        self.assertIn("horário", out.text.lower())

    def test_typo_presco_da_relaxante(self):
        hit = route_faq(ORGS["los_hombres"], "presço da relaxante", "post")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.reason, "faq_tecnica_preco")
        self.assertIn("R$ 320", hit.answer)


if __name__ == "__main__":
    unittest.main()
