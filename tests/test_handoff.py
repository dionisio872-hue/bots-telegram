"""Testes dos handoffs novos (H-1/H-2) e da notificação interna (H-5)."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402

WA = "wa.me/5531983244713"


class FakeAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        return "RESPOSTA-DA-IA-FAKE"


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.notes: list[str] = []
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        self.lh = BotService(ORGS["los_hombres"], cfg, ai=FakeAI(), notify_fn=self.notes.append)
        self.jtm = BotService(ORGS["jontattomasso"], cfg, ai=FakeAI(), notify_fn=self.notes.append)

    # ---------- H-1: Los Hombres ----------

    def test_lh_atraso(self):
        r = self.lh.reply(1, "tô atrasado, chego em 20 min")
        self.assertIn(WA, r)
        self.assertEqual(self.notes, [])  # atraso não é crítico

    def test_lh_desistencia(self):
        r = self.lh.reply(1, "não vou conseguir ir hoje, tive um imprevisto")
        self.assertIn(WA, r)

    def test_lh_reagendar(self):
        r = self.lh.reply(1, "preciso reagendar pra hoje ainda")
        self.assertIn(WA, r)

    def test_lh_reclamacao_notifica(self):
        r = self.lh.reply(1, "quero fazer uma reclamação do atendimento de ontem")
        self.assertIn(WA, r)
        self.assertEqual(len(self.notes), 1)
        self.assertIn("Reclamação", self.notes[0])
        self.assertIn("Chat de origem: 1", self.notes[0])

    def test_lh_cobranca_errada(self):
        r = self.lh.reply(1, "vocês me cobraram um valor errado no pix")
        self.assertIn(WA, r)

    def test_lh_erro_agendador(self):
        r = self.lh.reply(1, "o agendador deu erro na hora de pagar")
        self.assertIn(WA, r)
        r2 = self.lh.reply(2, "tentei pagar no agendador e deu erro")
        self.assertIn(WA, r2)

    def test_lh_profissional_nao_apareceu_notifica(self):
        r = self.lh.reply(1, "cheguei aqui no estúdio e não tem ninguém")
        self.assertIn(WA, r)
        self.assertEqual(len(self.notes), 1)
        self.assertIn("não apareceu", self.notes[0])

    def test_lh_handoff_avisa_horario_humano(self):
        r = self.lh.reply(1, "preciso remarcar meu horário")
        self.assertIn("9h–19h", r)  # F-6

    # ---------- H-2: Jontattomasso (suporte antes de vendas) ----------

    def _assert_suporte(self, text: str):
        r = self.jtm.reply(1, text)
        self.assertIn("Jontattomasso_bot", r)
        self.assertIn("Já sou assinante", r)

    def test_jtm_paguei_sem_acesso(self):
        self._assert_suporte("paguei e não recebi o acesso")

    def test_jtm_fui_removido(self):
        self._assert_suporte("fui removido do grupo VIP")

    def test_jtm_link_expirou(self):
        self._assert_suporte("o link do grupo expirou")

    def test_jtm_paguei_duas_vezes(self):
        self._assert_suporte("paguei duas vezes sem querer")

    def test_jtm_reembolso(self):
        # 19/12/2026: definição do Jonathan — reembolso é resolvido
        # DIRETAMENTE NA PLATAFORMA de pagamento. Não é mais handoff
        # puro: a FAQ informativa (pré-handoff) responde o caminho
        # oficial e a notificação interna ao Jonathan é mantida.
        r = self.jtm.reply(1, "quero reembolso da assinatura")
        self.assertIn("plataforma", r)
        self.assertIn("t.me/Jontattomasso_bot", r)
        self.assertEqual(len(self.notes), 1)
        self.assertIn("reembolso", self.notes[0].lower())

    def test_jtm_erro_pagamento(self):
        self._assert_suporte("deu erro na hora de pagar")

    def test_jtm_vendas_continua_madbot(self):
        r = self.jtm.reply(1, "quero assinar o VIP")
        self.assertIn("Jontattomasso_bot", r)
        self.assertNotIn("Já sou assinante", r)

    # ---------- H-5: notificação falha em silêncio ----------

    def test_notify_quebrado_nao_derruba_resposta(self):
        def boom(_text):
            raise RuntimeError("telegram fora do ar")

        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        svc = BotService(ORGS["los_hombres"], cfg, ai=FakeAI(), notify_fn=boom)
        r = svc.reply(1, "quero fazer uma reclamação")
        self.assertIn(WA, r)


if __name__ == "__main__":
    unittest.main()
