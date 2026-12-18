"""Núcleo webhook dos bots de IA do Telegram — framework-neutro, só stdlib.

Diferença para o serviço de polling (src/bots/service.py): aqui quem chama é
o Telegram, via POST, quando chega mensagem. A lógica de resposta é a MESMA
(BotService.reply: /start, handoff, agenda, idioma, IA com a base da org).

Rotas expostas (ver montar_*.py):
  POST /telegram/loshombres    -> bot @LosHombresIA_bot
  POST /telegram/jontattomasso -> bot @JontattomassoIA_bot

Segurança: cada rota tem um secret próprio (WEBHOOK_SECRET_LH /
WEBHOOK_SECRET_JTM), enviado pelo Telegram no header
"X-Telegram-Bot-Api-Secret-Token" quando o webhook é registrado com
secret_token. Sem o header correto, a requisição é rejeitada (403).

Resposta rápida: por padrão (defer=True) o handler valida, enfileira o
processamento numa thread e devolve 200 na hora — o Telegram não fica
esperando a IA responder. Nos testes, defer=False processa na hora.
"""
from __future__ import annotations

import hmac
import json
import logging
import os
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

# Permite importar o pacote src/bots: tenta os layouts conhecidos
# (webhook.py na raiz do repo, com src/ ao lado; ou numa subpasta, com src/ no pai).
for _candidate in (Path(__file__).resolve().parents[0] / "src", Path(__file__).resolve().parents[1] / "src"):
    if (_candidate / "bots").is_dir():
        if str(_candidate) not in sys.path:
            sys.path.insert(0, str(_candidate))
        break

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402
from bots.telegram import media_kind  # noqa: E402

log = logging.getLogger(__name__)

SECRET_HEADER = "x-telegram-bot-api-secret-token"  # comparar sem caixa

# org_id -> (trecho da rota, variável de ambiente do secret)
ROUTES: dict[str, tuple[str, str]] = {
    "los_hombres": ("loshombres", "WEBHOOK_SECRET_LH"),
    "jontattomasso": ("jontattomasso", "WEBHOOK_SECRET_JTM"),
}
PATH_TO_ORG: dict[str, str] = {f"/telegram/{slug}": org for org, (slug, _) in ROUTES.items()}


@dataclass
class WebhookResult:
    status: int
    payload: dict


class BotResponder:
    """Liga o BotService (lógica) ao envio de mensagem do bot da org."""

    def __init__(self, service: BotService, send_fn: Callable[[int, str], dict] | None = None):
        self.service = service
        self._send = send_fn or service.telegram.send_message

    def handle_text(self, chat_id: int, text: str) -> None:
        answer = self.service.reply(chat_id, text)
        self._send(chat_id, answer)

    def handle_media(self, chat_id: int, kind: str) -> None:
        answer = self.service.reply_media(chat_id, kind)
        self._send(chat_id, answer)


class WebhookDispatcher:
    """Valida secret + interpreta o update + despacha para o responder da org."""

    def __init__(self, responders: dict[str, BotResponder], secrets: dict[str, str]):
        self.responders = responders
        self.secrets = secrets

    def handle(self, org_id: str, headers: dict, body: bytes, defer: bool = True) -> WebhookResult:
        if org_id not in self.responders:
            return WebhookResult(404, {"ok": False, "error": "rota desconhecida"})

        expected = self.secrets.get(org_id, "")
        provided = ""
        for key, value in (headers or {}).items():
            if key.lower() == SECRET_HEADER:
                provided = value or ""
                break
        if not expected or not provided or not hmac.compare_digest(provided, expected):
            return WebhookResult(403, {"ok": False, "error": "secret inválido"})

        try:
            update = json.loads(body.decode("utf-8")) if body else {}
        except (ValueError, UnicodeDecodeError):
            return WebhookResult(400, {"ok": False, "error": "JSON inválido"})

        msg = update.get("message") or update.get("edited_message") or {}
        chat = msg.get("chat") or {}
        if "id" not in chat:
            # Update sem chat de mensagem (entrada no grupo, callback etc.): aceita e ignora.
            return WebhookResult(200, {"ok": True, "ignored": True})

        responder = self.responders[org_id]
        chat_id = chat["id"]
        text = msg.get("text") or msg.get("caption") or ""
        kind = "" if text else (media_kind(msg) or "")
        if not text and not kind:
            return WebhookResult(200, {"ok": True, "ignored": True})

        if defer:
            threading.Thread(
                target=self._safe_handle, args=(responder, chat_id, text, kind), daemon=True
            ).start()
        else:
            self._safe_handle(responder, chat_id, text, kind)
        return WebhookResult(200, {"ok": True})

    @staticmethod
    def _safe_handle(responder: BotResponder, chat_id: int, text: str, kind: str = "") -> None:
        try:
            if kind:
                responder.handle_media(chat_id, kind)
            else:
                responder.handle_text(chat_id, text)
        except Exception:  # noqa: BLE001 — erro de IA/rede não pode virar retry do Telegram
            log.exception("Erro ao processar update (chat %s)", chat_id)


def build_dispatcher(service_config: ServiceConfig | None = None) -> WebhookDispatcher:
    """Monta o dispatcher real a partir das variáveis de ambiente.

    Exige BOT_TOKEN_LH, BOT_TOKEN_JTM, OPENAI_API_KEY e os dois
    WEBHOOK_SECRET_* definidos (ver .env.example).
    """
    cfg = service_config or ServiceConfig()
    cfg.require_openai()
    responders: dict[str, BotResponder] = {}
    secrets: dict[str, str] = {}
    for org_id, (_, secret_env) in ROUTES.items():
        org = ORGS[org_id]
        if not org.token:
            raise RuntimeError(f"Token ausente para {org_id}: defina {org.token_env}.")
        secret = os.environ.get(secret_env, "")
        if not secret:
            raise RuntimeError(f"Secret do webhook ausente: defina {secret_env}.")
        responders[org_id] = BotResponder(BotService(org, cfg))
        secrets[org_id] = secret
    return WebhookDispatcher(responders, secrets)
