"""Testes do F-7: estado de conversa em JSON em disco, com fallback memória."""
from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

from bots.state import ConversationStateStore  # noqa: E402


class StateStoreTest(unittest.TestCase):
    def test_memoria_set_get_clear(self):
        store = ConversationStateStore()
        self.assertIsNone(store.get("los_hombres", 1))
        store.set("los_hombres", 1, {"flow": "booking_lh", "step": "unit"})
        self.assertEqual(store.get("los_hombres", 1)["step"], "unit")
        store.clear("los_hombres", 1)
        self.assertIsNone(store.get("los_hombres", 1))

    def test_isola_por_org_e_chat(self):
        store = ConversationStateStore()
        store.set("los_hombres", 1, {"a": 1})
        store.set("jontattomasso", 1, {"a": 2})
        self.assertEqual(store.get("los_hombres", 1)["a"], 1)
        self.assertEqual(store.get("jontattomasso", 1)["a"], 2)

    def test_persiste_em_disco(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "estado.json"
            ConversationStateStore(path).set("los_hombres", 7, {"flow": "booking_lh"})
            novo = ConversationStateStore(path)
            self.assertEqual(novo.get("los_hombres", 7)["flow"], "booking_lh")

    def test_expira_por_idade(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "estado.json"
            ConversationStateStore(path).set("los_hombres", 7, {"flow": "booking_lh"})
            data = json.loads(path.read_text(encoding="utf-8"))
            data["los_hombres:7"]["updated_at"] = time.time() - 10_000
            path.write_text(json.dumps(data), encoding="utf-8")
            novo = ConversationStateStore(path)
            self.assertIsNone(novo.get("los_hombres", 7, max_age_s=60))

    def test_arquivo_corrompido_nao_derruba(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "estado.json"
            path.write_text("{isso nao e json", encoding="utf-8")
            store = ConversationStateStore(path)
            self.assertIsNone(store.get("los_hombres", 1))
            store.set("los_hombres", 1, {"ok": True})
            self.assertTrue(store.get("los_hombres", 1)["ok"])


if __name__ == "__main__":
    unittest.main()
