"""Estado de conversa persistente (F-7, mínimo viável).

Guarda o estado dos fluxos em etapas (hoje: reserva da Los Hombres) por
(org, chat_id) num arquivo JSON em disco — caminho configurável por
BOT_STATE_FILE. Sem a variável (ou se o disco falhar), cai para memória:
o fluxo continua funcionando, só não sobrevive a restart.

Formato do arquivo: {"org_id:chat_id": {"updated_at": <epoch>, ...estado...}}
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

log = logging.getLogger(__name__)


class ConversationStateStore:
    def __init__(self, path: str | Path | None = None):
        self._path = Path(path) if path else None
        self._lock = threading.Lock()
        self._data: dict[str, dict] = {}
        if self._path is not None:
            self._load()

    @classmethod
    def from_env(cls) -> "ConversationStateStore":
        return cls(os.environ.get("BOT_STATE_FILE") or None)

    # ---------- persistência ----------

    def _load(self) -> None:
        try:
            if self._path and self._path.exists():
                self._data = json.loads(self._path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 — arquivo corrompido não derruba o bot
            log.exception("Falha ao ler o arquivo de estado %s; começando vazio", self._path)
            self._data = {}

    def _save(self) -> None:
        if self._path is None:
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self._path)
        except Exception:  # noqa: BLE001 — sem disco, o estado vive em memória
            log.exception("Falha ao gravar o arquivo de estado %s; seguindo em memória", self._path)

    # ---------- API ----------

    @staticmethod
    def _key(org_id: str, chat_id: int) -> str:
        return f"{org_id}:{chat_id}"

    def get(self, org_id: str, chat_id: int, max_age_s: float | None = None) -> dict | None:
        with self._lock:
            state = self._data.get(self._key(org_id, chat_id))
            if state is None:
                return None
            if max_age_s is not None and time.time() - float(state.get("updated_at", 0)) > max_age_s:
                self._data.pop(self._key(org_id, chat_id), None)
                self._save()
                return None
            return dict(state)

    def set(self, org_id: str, chat_id: int, state: dict) -> None:
        with self._lock:
            state = dict(state)
            state["updated_at"] = time.time()
            self._data[self._key(org_id, chat_id)] = state
            self._save()

    def clear(self, org_id: str, chat_id: int) -> None:
        with self._lock:
            if self._data.pop(self._key(org_id, chat_id), None) is not None:
                self._save()
