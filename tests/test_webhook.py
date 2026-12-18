"""Testes locais dos handlers webhook — sem rede, sem token real.

Usa o BotService de verdade (lógica de /start, handoff, agenda, idioma)
com IA falsa e envio falso injetados. Rode com:
  python3 -m unittest discover -s tests -v   (a partir de render-integration/)
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))  # render-integration/ (webhook.py)
sys.path.insert(0, str(HERE.parents[1] / "src"))  # bots-telegram/src (pacote bots)

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from webhook import BotResponder, WebhookDispatcher  # noqa: E402

SECRETS = {"los_hombres": "segredo-lh", "jontattomasso": "segredo-jtm"}


class FakeAI:
    def __init__(self):
        self.calls: list[list[dict]] = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "RESPOSTA-DA-IA-FAKE"


def make_update(text: str, chat_id: int = 123) -> bytes:
    return json.dumps(
        {
            "update_id": 1,
            "message": {
                "message_id": 10,
                "from": {"id": 999, "first_name": "Teste"},
                "chat": {"id": chat_id, "type": "private"},
                "text": text,
            },
        }
    ).encode("utf-8")


def header(secret: str) -> dict:
    return {"X-Telegram-Bot-Api-Secret-Token": secret}


def make_callback(data: str, chat_id: int = 123) -> bytes:
    return json.dumps(
        {
            "update_id": 9,
            "callback_query": {
                "id": "cb1",
                "from": {"id": 999, "first_name": "Teste", "language_code": "pt-br"},
                "message": {"message_id": 10, "chat": {"id": chat_id, "type": "private"}},
                "data": data,
            },
        }
    ).encode("utf-8")


class WebhookTest(unittest.TestCase):
    def setUp(self):
        self.sent: list[tuple[int, str]] = []
        self.ai = FakeAI()
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        responders = {}
        for org_id in SECRETS:
            service = BotService(ORGS[org_id], cfg, ai=self.ai)
            responders[org_id] = BotResponder(
                service, send_fn=lambda cid, txt: self.sent.append((cid, txt)) or {}
            )
        self.d = WebhookDispatcher(responders, SECRETS)

    def handle(self, org, headers, body):
        return self.d.handle(org, headers, body, defer=False)

    def test_start_los_hombres(self):
        # /start sem idioma salvo abre o seletor; o toque no idioma
        # dispara a boas-vindas da org.
        r = self.handle("los_hombres", header("segredo-lh"), make_update("/start"))
        self.assertEqual(r.status, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertIn("Escolha seu idioma", self.sent[0][1])
        self.assertEqual(self.ai.calls, [])  # /start não chama a IA
        r = self.handle("los_hombres", header("segredo-lh"), make_callback("lang:set:pt-BR"))
        self.assertEqual(r.status, 200)
        self.assertIn("Los Hombres", self.sent[-1][1])

    def test_start_jontattomasso(self):
        r = self.handle("jontattomasso", header("segredo-jtm"), make_update("/start"))
        self.assertEqual(r.status, 200)
        self.assertIn("Escolha seu idioma", self.sent[0][1])
        r = self.handle("jontattomasso", header("segredo-jtm"), make_callback("lang:set:pt-BR"))
        self.assertEqual(r.status, 200)
        self.assertIn("Jontattomasso", self.sent[-1][1])

    def test_secret_errado_403_sem_envio(self):
        r = self.handle("los_hombres", header("errado"), make_update("/start"))
        self.assertEqual(r.status, 403)
        self.assertEqual(self.sent, [])

    def test_secret_ausente_403(self):
        r = self.handle("los_hombres", {}, make_update("/start"))
        self.assertEqual(r.status, 403)
        self.assertEqual(self.sent, [])

    def test_secret_de_um_bot_nao_vale_no_outro(self):
        r = self.handle("jontattomasso", header("segredo-lh"), make_update("/start"))
        self.assertEqual(r.status, 403)

    def test_handoff_lh_remarcar_vai_pro_whatsapp(self):
        r = self.handle("los_hombres", header("segredo-lh"), make_update("preciso remarcar meu horário"))
        self.assertEqual(r.status, 200)
        self.assertIn("wa.me/5531983244713", self.sent[0][1])
        self.assertEqual(self.ai.calls, [])  # handoff não chama a IA

    def test_handoff_jtm_assinatura_vai_pro_madbot(self):
        r = self.handle("jontattomasso", header("segredo-jtm"), make_update("quero assinar o VIP"))
        self.assertEqual(r.status, 200)
        self.assertIn("Jontattomasso_bot", self.sent[0][1])

    def test_pergunta_livre_chama_ia_com_base_da_org(self):
        r = self.handle("los_hombres", header("segredo-lh"), make_update("quais técnicas vocês fazem?"))
        self.assertEqual(r.status, 200)
        self.assertEqual(self.sent[0][1], "RESPOSTA-DA-IA-FAKE")
        system = self.ai.calls[0][0]["content"]
        self.assertIn("Los Hombres", system)

    def test_update_sem_texto_foto_recebe_resposta(self):
        # P0-1: foto sem texto não é mais ignorada — o bot responde com a
        # orientação padrão (comprovante → WhatsApp oficial).
        body = json.dumps({"update_id": 2, "message": {"chat": {"id": 5}, "photo": []}}).encode()
        r = self.handle("los_hombres", header("segredo-lh"), body)
        self.assertEqual(r.status, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertIn("wa.me/5531983244713", self.sent[0][1])

    def test_update_sem_chat_200_ignorado(self):
        body = json.dumps({"update_id": 3, "my_chat_member": {"chat": {"id": -100}}}).encode()
        r = self.handle("los_hombres", header("segredo-lh"), body)
        self.assertEqual(r.status, 200)
        self.assertTrue(r.payload.get("ignored"))
        self.assertEqual(self.sent, [])

    def test_foto_com_legenda_trata_como_texto(self):
        body = json.dumps(
            {"update_id": 4, "message": {"chat": {"id": 5}, "photo": [], "caption": "/start"}}
        ).encode()
        r = self.handle("los_hombres", header("segredo-lh"), body)
        self.assertEqual(r.status, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertIn("Escolha seu idioma", self.sent[0][1])

    def test_json_invalido_400(self):
        r = self.handle("los_hombres", header("segredo-lh"), b"nao-e-json")
        self.assertEqual(r.status, 400)

    def test_rota_desconhecida_404(self):
        r = self.handle("outra_org", header("x"), make_update("/start"))
        self.assertEqual(r.status, 404)


if __name__ == "__main__":
    unittest.main()
