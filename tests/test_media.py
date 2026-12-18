"""Testes do P0-1: updates sem texto (foto/áudio/vídeo/sticker/documento).

Antes, o bot ficava em silêncio. Agora cada tipo ganha uma resposta padrão
por organização — comprovante orienta pro WhatsApp, áudio pede texto etc.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.telegram import media_kind  # noqa: E402
from webhook import BotResponder, WebhookDispatcher  # noqa: E402

SECRETS = {"los_hombres": "segredo-lh", "jontattomasso": "segredo-jtm"}


class FakeAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        return "RESPOSTA-DA-IA-FAKE"


class MediaKindTest(unittest.TestCase):
    def test_mapeia_tipos(self):
        self.assertEqual(media_kind({"photo": [{"file_id": "x"}]}), "photo")
        self.assertEqual(media_kind({"voice": {"file_id": "x"}}), "voice")
        self.assertEqual(media_kind({"audio": {"file_id": "x"}}), "audio")
        self.assertEqual(media_kind({"video": {"file_id": "x"}}), "video")
        # video_note e animation são normalizados para "video" (mesma resposta padrão)
        self.assertEqual(media_kind({"video_note": {"file_id": "x"}}), "video")
        self.assertEqual(media_kind({"animation": {"file_id": "x"}}), "video")
        self.assertEqual(media_kind({"sticker": {"file_id": "x"}}), "sticker")
        self.assertEqual(media_kind({"document": {"file_id": "x"}}), "document")
        self.assertIsNone(media_kind({"text": "oi"}))
        self.assertIsNone(media_kind({}))


class MediaReplyTest(unittest.TestCase):
    def setUp(self):
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        self.lh = BotService(ORGS["los_hombres"], cfg, ai=FakeAI())
        self.jtm = BotService(ORGS["jontattomasso"], cfg, ai=FakeAI())

    def test_lh_foto_orienta_comprovante(self):
        r = self.lh.reply_media(1, "photo")
        self.assertIn("comprovante", r)
        self.assertIn("wa.me/5531983244713", r)

    def test_lh_documento_orienta_comprovante(self):
        r = self.lh.reply_media(1, "document")
        self.assertIn("wa.me/5531983244713", r)

    def test_lh_audio_pede_texto(self):
        r = self.lh.reply_media(1, "voice")
        self.assertIn("áudio", r)
        self.assertIn("texto", r)

    def test_lh_video_nao_assiste(self):
        r = self.lh.reply_media(1, "video")
        self.assertIn("não consigo assistir", r)

    def test_lh_sticker_responde(self):
        r = self.lh.reply_media(1, "sticker")
        self.assertTrue(r.strip())

    def test_jtm_foto_print_de_erro(self):
        r = self.jtm.reply_media(1, "photo")
        self.assertIn("Jontattomasso_bot", r)
        self.assertIn("Já sou assinante", r)

    def test_jtm_audio_pede_texto(self):
        r = self.jtm.reply_media(1, "audio")
        self.assertIn("áudio", r)

    def test_jtm_video_direciona(self):
        r = self.jtm.reply_media(1, "video")
        self.assertIn("jontattomasso.com", r)


class MediaWebhookTest(unittest.TestCase):
    def setUp(self):
        self.sent: list[tuple[int, str]] = []
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        responders = {}
        for org_id in SECRETS:
            service = BotService(ORGS[org_id], cfg, ai=FakeAI())
            responders[org_id] = BotResponder(
                service, send_fn=lambda cid, txt: self.sent.append((cid, txt)) or {}
            )
        self.d = WebhookDispatcher(responders, SECRETS)

    def _dispatch(self, org, secret, update):
        body = json.dumps(update).encode()
        return self.d.handle(org, {"X-Telegram-Bot-Api-Secret-Token": secret}, body, defer=False)

    def test_voice_jtm_responde(self):
        update = {"update_id": 9, "message": {"chat": {"id": 42}, "voice": {"file_id": "v"}}}
        r = self._dispatch("jontattomasso", "segredo-jtm", update)
        self.assertEqual(r.status, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertIn("áudio", self.sent[0][1])

    def test_sticker_lh_responde(self):
        update = {"update_id": 10, "message": {"chat": {"id": 42}, "sticker": {"file_id": "s"}}}
        r = self._dispatch("los_hombres", "segredo-lh", update)
        self.assertEqual(r.status, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertTrue(self.sent[0][1].strip())


if __name__ == "__main__":
    unittest.main()
