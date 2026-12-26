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
from bots.service import BotService, OutgoingMessage  # noqa: E402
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
        # Com send_fn injetado (testes), só o texto é entregue; teclado,
        # edição e toast de callback vão pela API real do serviço.
        self._custom_send = send_fn is not None

    def _deliver(self, chat_id: int, out: OutgoingMessage) -> None:
        tg = self.service.telegram
        if out.callback_answer is not None and not self._custom_send:
            cq_id, cq_text = out.callback_answer
            if cq_id:
                tg.answer_callback_query(cq_id, cq_text)
        if out.edit_markup is not None and not self._custom_send:
            e_chat, e_msg, markup = out.edit_markup
            tg.edit_message_reply_markup(e_chat, e_msg, markup)
            if not out.text:
                return
        if not out.text:
            return
        if out.html_text and not self._custom_send:
            # FRENTE 2: versão rica (título em negrito + blockquote) com
            # os botões estilo app, via parse_mode=HTML.
            tg.send_message(
                chat_id, out.html_text,
                reply_markup=out.reply_markup, parse_mode="HTML",
            )
        elif out.reply_markup is not None and not self._custom_send:
            tg.send_message(chat_id, out.text, reply_markup=out.reply_markup)
        else:
            self._send(chat_id, out.text)

    def handle_text(
        self,
        chat_id: int,
        text: str,
        language_code: str | None = None,
        chat_type: str = "private",
    ) -> None:
        out = self.service.reply_full(chat_id, text, language_code, chat_type=chat_type)
        self._deliver(chat_id, out)

    def handle_media(
        self,
        chat_id: int,
        kind: str,
        language_code: str | None = None,
        file_id: str | None = None,
        chat_type: str = "private",
    ) -> None:
        out = self.service.handle_media(
            chat_id, kind, file_id=file_id, chat_type=chat_type, language_code=language_code
        )
        self._deliver(chat_id, out)

    def handle_callback(
        self,
        chat_id: int,
        data: str,
        callback_query_id: str = "",
        message_id: int | None = None,
        language_code: str | None = None,
        chat_type: str = "private",
    ) -> None:
        out = self.service.handle_callback(
            chat_id, data, callback_query_id, message_id, language_code, chat_type=chat_type
        )
        if out is not None:
            self._deliver(chat_id, out)


class WebhookDispatcher:
    """Valida secret + interpreta o update + despacha para o responder da org."""

    def __init__(self, responders: dict[str, BotResponder], secrets: dict[str, str]):
        self.responders = responders
        self.secrets = secrets

    def ai_health(self) -> dict:
        """Estado da IA por bot para o /healthz (Fase 1 do plano híbrido).

        Formato por org_id: {"status": "ok"|"indisponivel",
        "last_error_class": "401"|"429"|"5xx"|"timeout"|"outro"|None,
        "last_failure_at": ISO-8601|None, "last_success_at": ISO-8601|None,
        "down_since": ISO-8601|None, "consecutive_failures": int}.
        """
        return {
            org_id: responder.service.ai_health.snapshot()
            for org_id, responder in self.responders.items()
        }

    def alertas(self) -> dict:
        """Alertas de agendamento pendentes por bot para o /healthz
        (método 3 da estratégia de entrega, 25/12/2026): a vigia do
        Muse lê esta seção e despacha os métodos 4 (WhatsApp
        gravíssimo) e 5 (e-mail + Agenda Mensal), com deduplicação
        por id. Formato por org_id: lista de {"id", "tipo", "resumo",
        "criado_em", "canais_ok", "critico"} — janela de 48h."""
        return {
            org_id: responder.service.pending_alerts()
            for org_id, responder in self.responders.items()
        }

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

        responder = self.responders[org_id]

        # Callback de botão inline (seletor de idioma): vem em callback_query,
        # com a mensagem original e o language_code de quem tocou.
        cq = update.get("callback_query")
        if cq:
            cmsg = cq.get("message") or {}
            cchat = cmsg.get("chat") or {}
            if "id" not in cchat:
                return WebhookResult(200, {"ok": True, "ignored": True})
            payload = (
                "callback",
                cchat["id"],
                cq.get("data") or "",
                cq.get("id") or "",
                cmsg.get("message_id"),
                (cq.get("from") or {}).get("language_code"),
                cchat.get("type") or "private",
            )
            if defer:
                threading.Thread(target=self._safe_dispatch, args=(responder, payload), daemon=True).start()
            else:
                self._safe_dispatch(responder, payload)
            return WebhookResult(200, {"ok": True})

        msg = update.get("message") or update.get("edited_message") or {}
        chat = msg.get("chat") or {}
        if "id" not in chat:
            # Update sem chat de mensagem (entrada no grupo etc.): aceita e ignora.
            return WebhookResult(200, {"ok": True, "ignored": True})

        chat_id = chat["id"]
        chat_type = chat.get("type") or "private"
        language_code = (msg.get("from") or {}).get("language_code")
        text = msg.get("text") or msg.get("caption") or ""
        kind = "" if text else (media_kind(msg) or "")
        if not text and not kind:
            return WebhookResult(200, {"ok": True, "ignored": True})

        # file_id da mídia: maior foto ou documento — é o que permite
        # o comprovante do sinal chegar ao fluxo (25/12/2026).
        file_id = None
        photos = msg.get("photo") or []
        if photos:
            file_id = (photos[-1] or {}).get("file_id")
        document = msg.get("document") or {}
        if document.get("file_id"):
            file_id = document["file_id"]

        payload = (
            ("media", chat_id, kind, language_code, file_id, chat_type)
            if kind
            else ("text", chat_id, text, language_code, chat_type)
        )
        if defer:
            threading.Thread(target=self._safe_dispatch, args=(responder, payload), daemon=True).start()
        else:
            self._safe_dispatch(responder, payload)
        return WebhookResult(200, {"ok": True})

    @staticmethod
    def _safe_dispatch(responder: BotResponder, payload: tuple) -> None:
        try:
            kind = payload[0]
            if kind == "callback":
                _, chat_id, data, cq_id, message_id, language_code, chat_type = payload
                responder.handle_callback(chat_id, data, cq_id, message_id, language_code, chat_type)
            elif kind == "media":
                _, chat_id, media, language_code, file_id, chat_type = payload
                responder.handle_media(chat_id, media, language_code, file_id, chat_type)
            else:
                _, chat_id, text, language_code, chat_type = payload
                responder.handle_text(chat_id, text, language_code, chat_type)
        except Exception:  # noqa: BLE001 — erro de IA/rede não pode virar retry do Telegram
            log.exception("Erro ao processar update (chat %s)", payload[1] if len(payload) > 1 else "?")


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
