"""Alertas de agendamento com entrega verificada (25/12/2026).

Estratégia de 5 métodos pra solicitação chegar ao Jonathan (estudo em
~/workspace/telegram-plano/estudo-agendamento-telegram-2026-12-25.md):
este módulo cobre os métodos 2 e 3 do lado do bot —

- Método 2: Telegram direto ao Jonathan com verificação e até 3
  tentativas (AlertDispatcher.dispatch via notify.deliver_with_retries).
- Método 3: outbox persistente de alertas (AlertOutbox) exposta no
  /healthz (seção "alertas", no padrão do ai_health) pra vigia do
  Muse consumir e despachar os métodos 4 (WhatsApp gravíssimo) e 5
  (e-mail + Agenda Mensal).

REGRA DE OURO: nenhuma falha de canal é silenciosa. Cada alerta nasce
com o resultado de cada canal (canais: nome -> True/False/None) e fica
na outbox por 48h; alerta com canal direto falho nasce `critico=True`.
O cliente só ouve "registrado" quando o evento + ao menos 1 canal
direto confirmaram — quem decide é o booking, com o retorno daqui.
"""
from __future__ import annotations

import logging
import threading
import time
import uuid
from typing import Callable

from .agenda import now_sp
from .notify import deliver_with_retries
from .state import ConversationStateStore

log = logging.getLogger(__name__)

OUTBOX_ORG_SUFFIX = "#alerts"
OUTBOX_CHAT_ID = 0
MAX_ALERTS = 50
PENDING_WINDOW_S = 48 * 3600  # a vigia cobre 48h; depois expira da lista

# Tipos de alerta do fluxo de reserva.
TIPO_SOLICITACAO = "solicitacao"
TIPO_SOLICITACAO_FALHA = "solicitacao_falha"
TIPO_SINAL_DADOS = "sinal_dados"
TIPO_SINAL_COMPROVANTE = "sinal_comprovante"


class AlertOutbox:
    """Caixa de saída persistente dos alertas de UMA organização.

    Mora no mesmo ConversationStateStore dos fluxos (chave
    "<org>#alerts", chat 0): sobrevive a restart quando BOT_STATE_FILE
    está definido; sem arquivo, vive em memória (degradação conhecida,
    igual ao restante do estado).
    """

    def __init__(self, store: ConversationStateStore, org_id: str):
        self._store = store
        self._org_key = f"{org_id}{OUTBOX_ORG_SUFFIX}"
        self._lock = threading.Lock()

    def _load(self) -> list[dict]:
        state = self._store.get(self._org_key, OUTBOX_CHAT_ID)
        if state and isinstance(state.get("alerts"), list):
            return [dict(a) for a in state["alerts"]]
        return []

    def _save(self, alerts: list[dict]) -> None:
        self._store.set(self._org_key, OUTBOX_CHAT_ID, {"alerts": alerts[-MAX_ALERTS:]})

    def add(self, alert: dict) -> dict:
        """Registra um alerta novo (gera id e criado_em se faltarem)."""
        with self._lock:
            alert = dict(alert)
            alert.setdefault("id", uuid.uuid4().hex[:12])
            alert.setdefault("criado_em", now_sp().isoformat())
            alert.setdefault("canais", {})
            alert.setdefault("critico", False)
            alerts = self._load()
            alerts.append(alert)
            self._save(alerts)
            return alert

    def update(self, alert_id: str, **fields) -> dict | None:
        with self._lock:
            alerts = self._load()
            for alert in alerts:
                if alert.get("id") == alert_id:
                    alert.update(fields)
                    self._save(alerts)
                    return dict(alert)
            return None

    def pending(self, max_age_s: float = PENDING_WINDOW_S) -> list[dict]:
        """Alertas dentro da janela de cobertura da vigia (48h),
        do mais recente pro mais antigo — é o que sai no /healthz."""
        cutoff = time.time() - max_age_s
        out: list[dict] = []
        for alert in self._load():
            try:
                created_ts = _iso_to_ts(str(alert.get("criado_em", "")))
            except ValueError:
                created_ts = None
            if created_ts is None or created_ts >= cutoff:
                out.append(alert)
        out.reverse()
        return out

    def snapshot(self) -> list[dict]:
        """Formato público do /healthz (método 3): id, tipo, resumo,
        criado_em, canais_ok e critico — nada além do necessário."""
        return [
            {
                "id": a.get("id"),
                "tipo": a.get("tipo"),
                "resumo": a.get("resumo", ""),
                "criado_em": a.get("criado_em"),
                "canais_ok": dict(a.get("canais") or {}),
                "critico": bool(a.get("critico", False)),
            }
            for a in self.pending()
        ]


def _iso_to_ts(value: str) -> float:
    from datetime import datetime

    return datetime.fromisoformat(value).timestamp()


class AlertDispatcher:
    """Despacha um alerta pelos canais diretos do bot e registra o
    resultado de cada canal na outbox (métodos 1–3 do lado do bot;
    o canal calendário é confirmado por quem cria o evento, via
    parâmetro `canais` — a leitura de volta mora no booking)."""

    def __init__(
        self,
        outbox: AlertOutbox,
        notify_fn: Callable[[str], object] | None,
        media_fn: Callable[[str, str, str], object] | None = None,
    ):
        self._outbox = outbox
        self._notify = notify_fn
        self._media = media_fn  # (file_id, kind, caption) -> ok/erro

    @property
    def outbox(self) -> AlertOutbox:
        return self._outbox

    def dispatch(
        self,
        *,
        tipo: str,
        resumo: str,
        texto: str,
        canais: dict[str, bool | None] | None = None,
        critico: bool = False,
        media: tuple[str, str] | None = None,
    ) -> dict:
        """Envia o alerta ao Jonathan (Telegram, até 3 tentativas) e,
        se `media` = (file_id, kind) vier junto, encaminha a mídia
        (comprovante) com a mesma régua. Registra TUDO na outbox e
        devolve o alerta gravado (com `canais` preenchido).

        `critico` é forçado quando algum canal direto falha — a vigia
        trata crítico com prioridade (métodos 4 e 5).
        """
        canais = dict(canais or {})
        ok_tg, tentativas = deliver_with_retries(self._notify, texto, attempts=3)
        canais["telegram"] = ok_tg
        if media is not None and self._media is not None:
            file_id, kind = media
            try:
                result = self._media(file_id, kind, texto)
                canais["comprovante"] = result is not False
            except Exception:  # noqa: BLE001 — registrado no alerta, nunca silencioso
                log.exception("Falha ao encaminhar a mídia do alerta ao Jonathan")
                canais["comprovante"] = False
        elif media is not None:
            canais["comprovante"] = False
        if not ok_tg or canais.get("comprovante") is False:
            critico = True
        alert = self._outbox.add(
            {
                "tipo": tipo,
                "resumo": resumo,
                "canais": canais,
                "critico": critico,
                "tentativas_telegram": tentativas,
            }
        )
        log.info(
            "alerta %s (%s) registrado: canais=%s critico=%s",
            alert["id"], tipo, canais, critico,
        )
        return alert
