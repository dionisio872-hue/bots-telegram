"""Testes da Fase 1 do plano híbrido (21/12/2026): classificação de
erros da IA, máquina de estados disponível→indisponível→restaurado,
throttle do alerta e o formato do estado exposto no /healthz.
"""
from __future__ import annotations

import os
import sys
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))  # webhook.py
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.ai_health import AIHealth, classify_ai_error  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from webhook import BotResponder, WebhookDispatcher  # noqa: E402

T0 = datetime(2026, 12, 21, 11, 12, tzinfo=timezone.utc)


def http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://api.openai.com/v1/chat/completions", code, "erro", {}, None)


class ClassifyTest(unittest.TestCase):
    def test_http_codes(self):
        self.assertEqual(classify_ai_error(http_error(401)), "401")
        self.assertEqual(classify_ai_error(http_error(429)), "429")
        self.assertEqual(classify_ai_error(http_error(500)), "5xx")
        self.assertEqual(classify_ai_error(http_error(503)), "5xx")
        self.assertEqual(classify_ai_error(http_error(404)), "outro")
        self.assertEqual(classify_ai_error(http_error(400)), "outro")

    def test_timeout(self):
        self.assertEqual(classify_ai_error(TimeoutError("estourou")), "timeout")
        url_err = urllib.error.URLError(TimeoutError("timed out"))
        self.assertEqual(classify_ai_error(url_err), "timeout")
        url_err2 = urllib.error.URLError("The read operation timed out")
        self.assertEqual(classify_ai_error(url_err2), "timeout")

    def test_outro(self):
        self.assertEqual(classify_ai_error(urllib.error.URLError("sem rota")), "outro")
        self.assertEqual(classify_ai_error(RuntimeError("qualquer")), "outro")
        self.assertEqual(classify_ai_error(ValueError("json ruim")), "outro")


class TrackerTest(unittest.TestCase):
    def test_falha_dura_derruba_na_hora_e_alerta_uma_vez(self):
        h = AIHealth("los_hombres")
        self.assertTrue(h.record_failure("429", T0))  # alerta agora
        self.assertTrue(h.is_down)
        # Mesmo episódio: falhas seguintes NÃO alertam de novo.
        self.assertFalse(h.record_failure("429", T0 + timedelta(minutes=1)))
        self.assertFalse(h.record_failure("5xx", T0 + timedelta(minutes=2)))

    def test_401_tambem_e_dura(self):
        h = AIHealth("jontattomasso")
        self.assertTrue(h.record_failure("401", T0))
        self.assertTrue(h.is_down)

    def test_duas_falhas_leves_derrubam(self):
        h = AIHealth("los_hombres")
        self.assertFalse(h.record_failure("5xx", T0))
        self.assertFalse(h.is_down)
        self.assertTrue(h.record_failure("timeout", T0 + timedelta(seconds=30)))
        self.assertTrue(h.is_down)
        # down_since = início da sequência de falhas, não a 2ª.
        self.assertEqual(h.down_since, T0)

    def test_sucesso_no_meio_reseta_a_sequencia(self):
        h = AIHealth("los_hombres")
        h.record_failure("5xx", T0)
        self.assertFalse(h.record_success(T0 + timedelta(minutes=1)))  # nunca caiu
        self.assertFalse(h.record_failure("5xx", T0 + timedelta(minutes=2)))
        self.assertFalse(h.is_down)  # sequência recomeçou do zero

    def test_restauracao_so_avisa_se_episodio_foi_alertado(self):
        h = AIHealth("los_hombres")
        h.record_failure("429", T0)  # alertado
        self.assertTrue(h.record_success(T0 + timedelta(minutes=5)))
        self.assertFalse(h.is_down)
        # Segundo sucesso seguido: nada a avisar.
        self.assertFalse(h.record_success(T0 + timedelta(minutes=6)))

    def test_throttle_um_alerta_por_hora(self):
        h = AIHealth("los_hombres")
        self.assertTrue(h.record_failure("429", T0))  # alerta 1
        self.assertTrue(h.record_success(T0 + timedelta(minutes=10)))  # restaura
        # Novo episódio 20 min depois: caiu, mas o alerta é suprimido.
        self.assertFalse(h.record_failure("429", T0 + timedelta(minutes=20)))
        self.assertTrue(h.is_down)
        # Como o episódio não foi alertado, a restauração também não avisa.
        self.assertFalse(h.record_success(T0 + timedelta(minutes=25)))
        # Passada 1h do último alerta, episódio novo alerta de novo.
        self.assertTrue(h.record_failure("401", T0 + timedelta(minutes=61)))

    def test_snapshot_formato(self):
        h = AIHealth("los_hombres")
        snap = h.snapshot()
        self.assertEqual(snap["status"], "ok")
        self.assertIsNone(snap["last_error_class"])
        self.assertIsNone(snap["down_since"])
        self.assertEqual(snap["consecutive_failures"], 0)
        h.record_failure("429", T0)
        snap = h.snapshot()
        self.assertEqual(snap["status"], "indisponivel")
        self.assertEqual(snap["last_error_class"], "429")
        self.assertEqual(snap["last_failure_at"], T0.isoformat())
        self.assertEqual(snap["down_since"], T0.isoformat())
        self.assertEqual(snap["consecutive_failures"], 1)
        h.record_success(T0 + timedelta(minutes=3))
        snap = h.snapshot()
        self.assertEqual(snap["status"], "ok")
        self.assertEqual(snap["last_success_at"], (T0 + timedelta(minutes=3)).isoformat())
        self.assertIsNone(snap["down_since"])


class FakeAI:
    def chat(self, messages, timeout_s: int = 60) -> str:
        return "RESPOSTA-DA-IA-FAKE"


class DispatcherHealthTest(unittest.TestCase):
    def test_ai_health_expoe_os_dois_bots(self):
        cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake")
        responders = {
            org_id: BotResponder(BotService(ORGS[org_id], cfg, ai=FakeAI()))
            for org_id in ("los_hombres", "jontattomasso")
        }
        dispatcher = WebhookDispatcher(responders, {"los_hombres": "s1", "jontattomasso": "s2"})
        health = dispatcher.ai_health()
        self.assertEqual(set(health), {"los_hombres", "jontattomasso"})
        for snap in health.values():
            self.assertEqual(
                set(snap),
                {"status", "last_error_class", "last_failure_at",
                 "last_success_at", "down_since", "consecutive_failures"},
            )
            self.assertEqual(snap["status"], "ok")


if __name__ == "__main__":
    unittest.main()
