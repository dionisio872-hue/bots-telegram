"""Cliente mínimo da Bot API do Telegram (getUpdates/sendMessage) — stdlib."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request


class TelegramClient:
    def __init__(self, token: str):
        if not token:
            raise RuntimeError("Token do bot vazio — defina a variável de ambiente do bot.")
        self._base = f"https://api.telegram.org/bot{token}"

    def _call(self, method: str, params: dict, timeout_s: int = 40) -> dict:
        url = f"{self._base}/{method}?{urllib.parse.urlencode(params)}"
        with urllib.request.urlopen(url, timeout=timeout_s) as resp:  # noqa: S310 (API oficial)
            data = json.loads(resp.read().decode("utf-8"))
        if not data.get("ok"):
            raise RuntimeError(f"Telegram {method} falhou: {data.get('description', data)}")
        return data["result"]

    def get_updates(self, offset: int | None, timeout_s: int = 30) -> list[dict]:
        params: dict = {"timeout": timeout_s}
        if offset is not None:
            params["offset"] = offset
        return self._call("getUpdates", params, timeout_s=timeout_s + 10)

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict | None = None,
        parse_mode: str | None = None,
    ) -> dict:
        # Telegram limita a 4096 caracteres por mensagem.
        params: dict = {"chat_id": chat_id, "text": text[:4096]}
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup, ensure_ascii=False)
        if parse_mode:
            params["parse_mode"] = parse_mode
        return self._call("sendMessage", params)

    def send_photo(self, chat_id: int, file_id: str, caption: str = "") -> dict:
        """Reenvia uma foto já existente no Telegram pelo file_id
        (comprovante do sinal → Jonathan, etapa do sinal 25/12/2026)."""
        params: dict = {"chat_id": chat_id, "photo": file_id}
        if caption:
            params["caption"] = caption[:1024]
        return self._call("sendPhoto", params)

    def send_document(self, chat_id: int, file_id: str, caption: str = "") -> dict:
        """Reenvia um documento pelo file_id (comprovante em arquivo)."""
        params: dict = {"chat_id": chat_id, "document": file_id}
        if caption:
            params["caption"] = caption[:1024]
        return self._call("sendDocument", params)

    def edit_message_reply_markup(self, chat_id: int, message_id: int, reply_markup: dict) -> dict:
        return self._call(
            "editMessageReplyMarkup",
            {
                "chat_id": chat_id,
                "message_id": message_id,
                "reply_markup": json.dumps(reply_markup, ensure_ascii=False),
            },
        )

    def answer_callback_query(self, callback_query_id: str, text: str | None = None) -> dict:
        params: dict = {"callback_query_id": callback_query_id}
        if text:
            params["text"] = text[:200]
        return self._call("answerCallbackQuery", params)


_MEDIA_KEYS: tuple[tuple[str, str], ...] = (
    ("photo", "photo"),
    ("voice", "voice"),
    ("audio", "audio"),
    ("video_note", "video"),
    ("video", "video"),
    ("animation", "video"),
    ("sticker", "sticker"),
    ("document", "document"),
)


def media_kind(message: dict) -> str | None:
    """Tipo de mídia de uma mensagem sem texto (P0-1); None se não houver."""
    for key, kind in _MEDIA_KEYS:
        if key in message:
            return kind
    return None
