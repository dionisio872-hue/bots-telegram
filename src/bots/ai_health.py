"""Saúde da IA por bot (Fase 1 do plano híbrido — 21/12/2026).

Cada chamada de IA registra sucesso ou falha (com a CLASSE do erro) no
rastreador da organização. O bot é considerado com a IA INDISPONÍVEL
quando acontece uma falha "dura" (401 = chave inválida/revogada, 429 =
limite/saldo da OpenAI) ou 2 falhas seguidas de qualquer classe.

O estado é exposto no /healthz (ver main.py) e quem alerta o Jonathan
é EXCLUSIVAMENTE a vigia externa do Muse, pelo WhatsApp. Este serviço
NÃO envia nenhuma mensagem sobre IA/instabilidade/erro a nenhum chat
(correção de 21/12/2026: o alerta interno via Telegram apareceu na
conversa com o cliente). Os retornos de record_failure/record_success
só sinalizam as TRANSIÇÕES de episódio no rastreador (usados em teste).
"""
from __future__ import annotations

import socket
import threading
import urllib.error
from datetime import datetime, timedelta

# Classes que derrubam a IA na primeira falha (causa dura, não transitória).
HARD_ERROR_CLASSES = frozenset({"401", "429"})

# Falhas seguidas (qualquer classe) que marcam indisponibilidade.
FAILURE_THRESHOLD = 2

# Dois alertas de indisponibilidade do mesmo bot: intervalo mínimo.
ALERT_MIN_INTERVAL = timedelta(hours=1)


def classify_ai_error(exc: BaseException) -> str:
    """Classe do erro de uma chamada de IA: 401 | 429 | 5xx | timeout | outro."""
    if isinstance(exc, urllib.error.HTTPError):
        code = exc.code or 0
        if code == 401:
            return "401"
        if code == 429:
            return "429"
        if 500 <= code <= 599:
            return "5xx"
        return "outro"
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return "timeout"
    if isinstance(exc, urllib.error.URLError):
        reason = exc.reason
        if isinstance(reason, (TimeoutError, socket.timeout)):
            return "timeout"
        if "timed out" in str(reason).lower() or "timeout" in str(reason).lower():
            return "timeout"
        return "outro"
    return "outro"


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


class AIHealth:
    """Estado de saúde da IA de UM bot (thread-safe: o webhook é multithread)."""

    def __init__(self, org_id: str):
        self.org_id = org_id
        self._lock = threading.Lock()
        self._consecutive_failures = 0
        self._last_error_class: str | None = None
        self._last_failure_at: datetime | None = None
        self._last_success_at: datetime | None = None
        self._streak_started_at: datetime | None = None
        self._down_since: datetime | None = None
        self._alerted_episode = False
        self._last_alert_at: datetime | None = None

    @property
    def is_down(self) -> bool:
        with self._lock:
            return self._down_since is not None

    @property
    def down_since(self) -> datetime | None:
        with self._lock:
            return self._down_since

    def record_failure(self, error_class: str, now: datetime) -> bool:
        """Registra uma falha. Retorna True na TRANSIÇÃO para
        indisponível de um episódio ainda não sinalizado (e fora do
        intervalo mínimo entre episódios) — sinalização interna do
        rastreador; nenhum alerta é enviado por este serviço."""
        with self._lock:
            self._consecutive_failures += 1
            self._last_error_class = error_class
            self._last_failure_at = now
            if self._consecutive_failures == 1:
                self._streak_started_at = now
            if self._down_since is None and (
                error_class in HARD_ERROR_CLASSES
                or self._consecutive_failures >= FAILURE_THRESHOLD
            ):
                self._down_since = self._streak_started_at or now
                if not self._alerted_episode and (
                    self._last_alert_at is None
                    or now - self._last_alert_at >= ALERT_MIN_INTERVAL
                ):
                    self._alerted_episode = True
                    self._last_alert_at = now
                    return True
            return False

    def record_success(self, now: datetime) -> bool:
        """Registra um sucesso. Retorna True se um episódio de
        indisponibilidade SINALIZADO acabou de encerrar (transição de
        restauração no rastreador; nenhum aviso sai deste serviço)."""
        with self._lock:
            was_down = self._down_since is not None
            alerted = self._alerted_episode
            self._consecutive_failures = 0
            self._last_success_at = now
            self._down_since = None
            self._streak_started_at = None
            self._alerted_episode = False
            return was_down and alerted

    def snapshot(self) -> dict:
        """Estado serializável para o /healthz (ver main.py)."""
        with self._lock:
            return {
                "status": "indisponivel" if self._down_since is not None else "ok",
                "last_error_class": self._last_error_class,
                "last_failure_at": _iso(self._last_failure_at),
                "last_success_at": _iso(self._last_success_at),
                "down_since": _iso(self._down_since),
                "consecutive_failures": self._consecutive_failures,
            }
