"""Seletor de idioma do /start: teclado inline com os 30 idiomas.

Duas páginas de 15 idiomas (2 colunas), navegação por callback.
Callback data:
  lang:set:<código>   → salva a preferência do usuário
  lang:page:<n>       → troca a página do teclado (editMessageReplyMarkup)
"""
from __future__ import annotations

from .i18n import SELECTOR_PROMPT
from .language import LANGUAGE_CODES, LANGUAGE_FLAGS, LANGUAGE_NAMES

PAGE_SIZE = 15
COLUMNS = 2

SET_PREFIX = "lang:set:"
PAGE_PREFIX = "lang:page:"

# Texto do botão de navegação (neutro, vale para qualquer idioma).
_PAGE_LABELS = {0: "➡️ More / Mais", 1: "⬅️ Back / Voltar"}


def page_count() -> int:
    return (len(LANGUAGE_CODES) + PAGE_SIZE - 1) // PAGE_SIZE


def build_keyboard(page: int = 0) -> dict:
    """reply_markup do Telegram com os idiomas da página pedida."""
    total = page_count()
    page = max(0, min(page, total - 1))
    chunk = LANGUAGE_CODES[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    rows: list[list[dict[str, str]]] = []
    for i in range(0, len(chunk), COLUMNS):
        row = []
        for code in chunk[i:i + COLUMNS]:
            label = f"{LANGUAGE_FLAGS.get(code, '🌐')} {LANGUAGE_NAMES[code]}"
            row.append({"text": label, "callback_data": f"{SET_PREFIX}{code}"})
        rows.append(row)
    other = (page + 1) % total
    rows.append([{"text": _PAGE_LABELS.get(other, "➡️"), "callback_data": f"{PAGE_PREFIX}{other}"}])
    return {"inline_keyboard": rows}


def parse_callback(data: str) -> tuple[str, str] | None:
    """Interpreta o callback_data do seletor: ('set', código) | ('page', n)."""
    if not data:
        return None
    if data.startswith(SET_PREFIX):
        code = data[len(SET_PREFIX):]
        return ("set", code) if code in LANGUAGE_NAMES else None
    if data.startswith(PAGE_PREFIX):
        raw = data[len(PAGE_PREFIX):]
        return ("page", raw) if raw.isdigit() else None
    return None


__all__ = ["SELECTOR_PROMPT", "build_keyboard", "page_count", "parse_callback"]
