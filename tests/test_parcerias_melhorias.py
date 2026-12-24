"""Melhorias de Parcerias aplicadas em 24/12/2026 (relatório, seção 3):

- Melhoria 1: fluxo de qualificação guiada por botões (parc:) nas
  duas frentes, com escape híbrido, cancelar e botão antigo.
- Melhoria 2: sub-FAQs de parceria determinísticas em en/es.
- Melhoria 3: digest diário de parcerias (1x/dia após 20:00, só com
  eventos) — o alerta imediato continua.
- Melhoria 4: log rotativo de eventos de parceria (teto 200).

Sem rede: IA stubada fora (429)."""
from __future__ import annotations

import os
import sys
import unittest
import urllib.error
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots import parcerialog  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.state import ConversationStateStore  # noqa: E402

JTM = ORGS["jontattomasso"]
EMAIL = "agenciajontattomasso@gmail.com"
FORM = "https://jontattomasso.com/parcerias/cadastre-seu-canal/"
SP = ZoneInfo("America/Sao_Paulo")


class FailingAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        raise urllib.error.HTTPError(
            "https://api.openai.com/v1/chat/completions",
            429, "Too Many Requests", {}, None,
        )


def make_service(alerts: list) -> BotService:
    cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake")
    return BotService(JTM, cfg, ai=FailingAI(), notify_fn=alerts.append)


def callbacks_of(markup) -> list[str]:
    return [
        btn.get("callback_data", "")
        for row in (markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("callback_data")
    ]


class TestFluxoMarca(unittest.TestCase):
    def test_conclusao_marca(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9101
        # Passo 0: FAQ de parceria traz os botões de qualificação.
        out = svc.reply_full(chat, "Vocês fazem parcerias?")
        cbs = callbacks_of(out.reply_markup)
        self.assertIn("parc:start:marca", cbs)
        self.assertIn("parc:start:canal", cbs)
        # Início pela frente A.
        out = svc.handle_callback(chat, "parc:start:marca", "q1")
        self.assertIn("o que você quer divulgar", out.text.lower())
        self.assertTrue(svc.parcerias.in_flow(JTM.org_id, chat))
        # Etapa 1: texto livre.
        out = svc.reply_full(chat, "Minha loja de roupas fitness")
        self.assertIn("objetivo", out.text.lower())
        # Etapa 2: botão de objetivo.
        out = svc.handle_callback(chat, "parc:obj:vendas", "q2")
        self.assertIn("prazo", out.text.lower())
        # Etapa 3: botão de prazo → conclui.
        out = svc.handle_callback(chat, "parc:prazo:mes", "q3")
        self.assertIn(EMAIL, out.text)
        self.assertIn("Minha loja de roupas fitness", out.text)
        self.assertIn("SOB CONSULTA", out.text)
        self.assertNotIn("R$", out.text)
        self.assertFalse(svc.parcerias.in_flow(JTM.org_id, chat))
        # Notificação interna com o lead completo.
        joined = "\n".join(alerts)
        self.assertIn("Qualificação de parceria — MARCA", joined)
        self.assertIn("Minha loja de roupas fitness", joined)
        # Evento de qualificação no log (frente A).
        evs = [e for e in parcerialog.get_events(svc.state) if e["tipo"] == "qualificacao"]
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["frente"], "A")


class TestFluxoCanal(unittest.TestCase):
    def test_conclusao_canal_com_nicho_outro(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9102
        out = svc.handle_callback(chat, "parc:start:canal", "q1")
        self.assertIn("link", out.text.lower())
        out = svc.reply_full(chat, "https://instagram.com/meucanal")
        self.assertIn("nicho", out.text.lower())
        # Nicho "outro" → etapa de texto livre.
        out = svc.handle_callback(chat, "parc:nicho:outro", "q2")
        self.assertIn("escreve", out.text.lower())
        out = svc.reply_full(chat, "humor e memes")
        self.assertIn("audiência", out.text.lower())
        out = svc.handle_callback(chat, "parc:aud:10a100k", "q3")
        self.assertIn("tabela", out.text.lower())
        out = svc.handle_callback(chat, "parc:tab:sim", "q4")
        # Fim: formulário oficial + "não garante contratação".
        self.assertIn(FORM, out.text)
        self.assertIn("não garante contratação", out.text)
        self.assertIn("https://instagram.com/meucanal", out.text)
        self.assertFalse(svc.parcerias.in_flow(JTM.org_id, chat))
        joined = "\n".join(alerts)
        self.assertIn("Qualificação de parceria — CANAL", joined)
        self.assertIn("humor e memes", joined)
        evs = [e for e in parcerialog.get_events(svc.state) if e["tipo"] == "qualificacao"]
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["frente"], "B")


class TestFluxoEscapeECancelar(unittest.TestCase):
    def _start_marca(self, svc, chat):
        svc.handle_callback(chat, "parc:start:marca", "q0")

    def test_escape_hibrido_responde_e_reapresenta(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9103
        self._start_marca(svc, chat)
        # Pergunta de FAQ no meio do fluxo: responde e reapresenta a etapa.
        out = svc.reply_full(chat, "Quais os formatos de divulgação?")
        self.assertIn("formatos de divulgação estão na vitrine", out.text)
        self.assertIn("Continuando sua qualificação de parceria:", out.text)
        self.assertIn("o que você quer divulgar", out.text.lower())
        self.assertTrue(svc.parcerias.in_flow(JTM.org_id, chat))
        self.assertEqual(svc.parcerias.current_step(JTM.org_id, chat), "marca_produto")

    def test_valor_no_meio_vai_pro_handoff_e_fluxo_continua(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9104
        self._start_marca(svc, chat)
        out = svc.reply_full(chat, "Meu orçamento é R$ 5.000, podem fechar?")
        # Valor nunca é resposta de etapa: handoff responde, etapa volta.
        self.assertIn("Continuando sua qualificação de parceria:", out.text)
        self.assertTrue(svc.parcerias.in_flow(JTM.org_id, chat))
        self.assertEqual(svc.parcerias.current_step(JTM.org_id, chat), "marca_produto")
        # E o fluxo ainda conclui normalmente depois.
        svc.reply_full(chat, "Uma marca de suplementos")
        svc.handle_callback(chat, "parc:obj:alcance", "q5")
        out = svc.handle_callback(chat, "parc:prazo:imediato", "q6")
        self.assertIn(EMAIL, out.text)

    def test_cancelar_por_callback(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9105
        self._start_marca(svc, chat)
        out = svc.handle_callback(chat, "parc:cancel", "q7")
        self.assertIn("cancelei", out.text.lower())
        self.assertFalse(svc.parcerias.in_flow(JTM.org_id, chat))

    def test_cancelar_por_texto(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9106
        svc.handle_callback(chat, "parc:start:canal", "q8")
        out = svc.reply_full(chat, "cancelar")
        self.assertIn("cancelei", out.text.lower())
        self.assertFalse(svc.parcerias.in_flow(JTM.org_id, chat))

    def test_botao_antigo_reapresenta_etapa_atual(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9107
        self._start_marca(svc, chat)
        svc.reply_full(chat, "Loja de cosméticos")
        # Botão de prazo com a conversa ainda no objetivo = etapa antiga.
        out = svc.handle_callback(chat, "parc:prazo:mes", "q9")
        self.assertIn("objetivo", out.text.lower())
        self.assertEqual(svc.parcerias.current_step(JTM.org_id, chat), "marca_objetivo")


class TestSubFaqsEnEs(unittest.TestCase):
    CASOS = [
        # (texto, idioma, reason, marcadores)
        ("I want to hire Jonathan to promote my brand", "en", "faq_parcerias_contratar",
         ["parcerias/me-contrate", "sob consulta"]),
        ("Quiero contratar a Jonathan para anunciar mi marca", "es", "faq_parcerias_contratar",
         ["parcerias/me-contrate", "sob consulta"]),
        ("How do I register my channel?", "en", "faq_parcerias_cadastro",
         ["parcerias/cadastre-seu-canal", "tabela"]),
        ("¿Cómo registro mi canal?", "es", "faq_parcerias_cadastro",
         ["parcerias/cadastre-seu-canal", "tabela"]),
        ("Do you accept barter?", "en", "faq_parcerias_permuta",
         ["permuta", EMAIL]),
        ("¿Aceptan permuta?", "es", "faq_parcerias_permuta",
         ["permuta", EMAIL]),
        ("What formats do you offer?", "en", "faq_parcerias_formatos",
         ["stories", "reels"]),
        ("¿Qué formatos ofrecen?", "es", "faq_parcerias_formatos",
         ["stories", "reels"]),
        ("How long do you take to respond?", "en", "faq_parcerias_prazo",
         ["prazo garantido"]),
        ("¿Cuánto tardan en responder?", "es", "faq_parcerias_prazo",
         ["prazo garantido"]),
        ("I'm from another country, can we partner?", "en", "faq_parcerias_escopo",
         ["internaciona", "betim"]),
        ("Soy de otro país, ¿puedo anunciar?", "es", "faq_parcerias_escopo",
         ["internaciona", "betim"]),
        ("What are the partnership models?", "en", "faq_parcerias_modelos",
         ["afiliado", "permuta"]),
        ("¿Cuáles son los modelos de alianza?", "es", "faq_parcerias_modelos",
         ["afiliado", "permuta"]),
    ]

    def test_sub_faqs_en_es(self):
        for text, lang, reason, markers in self.CASOS:
            hit = route_faq(JTM, text, "pre", lang)
            self.assertIsNotNone(hit, (text, lang))
            self.assertEqual(hit.reason, reason, (text, lang))
            for m in markers:
                self.assertIn(m.casefold(), hit.answer.casefold(), (text, lang, m))
            self.assertNotIn("R$", hit.answer, (text, lang))


class TestLogEDigest(unittest.TestCase):
    def _store(self) -> ConversationStateStore:
        return ConversationStateStore(None)

    def test_teto_rotativo_200(self):
        store = self._store()
        for i in range(205):
            parcerialog.record_event(
                store, org_id="jontattomasso", chat_id=1, tipo="faq",
                texto=f"pergunta {i}",
            )
        evs = parcerialog.get_events(store)
        self.assertEqual(len(evs), 200)
        self.assertEqual(evs[-1]["texto"], "pergunta 204")
        self.assertEqual(evs[0]["texto"], "pergunta 5")

    def test_digest_dispara_uma_vez_apos_20h(self):
        store = self._store()
        sent: list = []
        parcerialog.record_event(
            store, org_id="jontattomasso", chat_id=42, tipo="handoff",
            frente="A", texto="quero fechar parceria",
        )
        today = datetime.now(SP).date()
        antes = datetime(today.year, today.month, today.day, 19, 0, tzinfo=SP)
        depois = datetime(today.year, today.month, today.day, 20, 30, tzinfo=SP)
        self.assertFalse(parcerialog.maybe_send_digest(store, sent.append, now=antes))
        self.assertEqual(sent, [])
        self.assertTrue(parcerialog.maybe_send_digest(store, sent.append, now=depois))
        self.assertEqual(len(sent), 1)
        self.assertIn("📋 Parcerias de hoje (1)", sent[0])
        # Segunda chamada no mesmo dia: não repete.
        self.assertFalse(parcerialog.maybe_send_digest(store, sent.append, now=depois))
        self.assertEqual(len(sent), 1)

    def test_digest_sem_eventos_silencio(self):
        store = self._store()
        sent: list = []
        today = datetime.now(SP).date()
        depois = datetime(today.year, today.month, today.day, 21, 0, tzinfo=SP)
        self.assertFalse(parcerialog.maybe_send_digest(store, sent.append, now=depois))
        self.assertEqual(sent, [])

    def test_eventos_registrados_pelo_service(self):
        alerts: list = []
        svc = make_service(alerts)
        chat = 9108
        svc.reply_full(chat, "Como faço pra cadastrar meu canal?")
        svc.reply_full(chat, "Quero fechar uma parceria de R$ 10 mil com exclusividade")
        tipos = [e["tipo"] for e in parcerialog.get_events(svc.state)]
        self.assertIn("faq", tipos)
        self.assertIn("handoff", tipos)
        frentes = {e["tipo"]: e["frente"] for e in parcerialog.get_events(svc.state)}
        self.assertEqual(frentes["faq"], "B")
        self.assertEqual(frentes["handoff"], "A")


if __name__ == "__main__":
    unittest.main()
