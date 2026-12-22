"""Seletor de idioma do /start: teclado inline com os 30 idiomas.

Duas páginas de 15 idiomas (2 colunas), navegação por callback, mais
busca por nome (pedido do Jonathan, 22/12/2026): o Telegram não tem
campo de busca em teclado inline, então o botão "🔎 Buscar idioma"
faz o bot pedir o nome digitado e o service reconhece/aplica.
Callback data:
  lang:set:<código>   → salva a preferência do usuário
  lang:page:<n>       → troca a página do teclado (editMessageReplyMarkup)
  lang:search         → pede o nome do idioma por texto (service trata)
"""
from __future__ import annotations

from .i18n import SELECTOR_PROMPT
from .language import LANGUAGE_CODES, LANGUAGE_FLAGS, LANGUAGE_NAMES

PAGE_SIZE = 15
COLUMNS = 2

SET_PREFIX = "lang:set:"
PAGE_PREFIX = "lang:page:"
SEARCH_CALLBACK = "lang:search"

# Rótulos de navegação pela página ATUAL (direção do toque): na página
# 0 o botão AVANÇA ("Mais idiomas"); na última, ele VOLTA. Bug de
# 22/12/2026: o rótulo era indexado pela página de DESTINO, então a
# página 0 mostrava "⬅️ Back / Voltar" — escondendo os outros 15.
_FORWARD_LABEL = "➡️ Mais idiomas / More"
_BACK_LABEL = "⬅️ Voltar / Back"
_SEARCH_LABEL = "🔎 Buscar idioma / Search"


def page_count() -> int:
    return (len(LANGUAGE_CODES) + PAGE_SIZE - 1) // PAGE_SIZE


def _language_rows(codes) -> list[list[dict[str, str]]]:
    rows: list[list[dict[str, str]]] = []
    for i in range(0, len(codes), COLUMNS):
        row = []
        for code in codes[i:i + COLUMNS]:
            label = f"{LANGUAGE_FLAGS.get(code, '🌐')} {LANGUAGE_NAMES[code]}"
            row.append({"text": label, "callback_data": f"{SET_PREFIX}{code}"})
        rows.append(row)
    return rows


def build_keyboard(page: int = 0) -> dict:
    """reply_markup do Telegram com os idiomas da página pedida.

    Estrutura: idiomas da página · linha de busca · navegação (o
    rótulo diz a direção a partir da página atual).
    """
    total = page_count()
    page = max(0, min(page, total - 1))
    chunk = LANGUAGE_CODES[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    rows = _language_rows(chunk)
    rows.append([{"text": _SEARCH_LABEL, "callback_data": SEARCH_CALLBACK}])
    other = (page + 1) % total
    label = _FORWARD_LABEL if other > page else _BACK_LABEL
    rows.append([{"text": label, "callback_data": f"{PAGE_PREFIX}{other}"}])
    return {"inline_keyboard": rows}


def build_matches_keyboard(codes, with_search: bool = False) -> dict:
    """Teclado só com os idiomas achados na busca por nome.

    `with_search=True` (sugestões do fuzzy "você quis dizer…?")
    acrescenta a linha 🔎 Buscar idioma no fim: se nenhum candidato
    for o idioma da pessoa, ela tenta outro nome sem precisar
    reabrir o seletor."""
    rows = _language_rows(list(codes))
    if with_search:
        rows.append([{"text": _SEARCH_LABEL, "callback_data": SEARCH_CALLBACK}])
    return {"inline_keyboard": rows}


def parse_callback(data: str) -> tuple[str, str] | None:
    """Interpreta o callback_data do seletor:
    ('set', código) | ('page', n) | ('search', '')."""
    if not data:
        return None
    if data == SEARCH_CALLBACK:
        return ("search", "")
    if data.startswith(SET_PREFIX):
        code = data[len(SET_PREFIX):]
        return ("set", code) if code in LANGUAGE_NAMES else None
    if data.startswith(PAGE_PREFIX):
        raw = data[len(PAGE_PREFIX):]
        return ("page", raw) if raw.isdigit() else None
    return None


__all__ = [
    "SELECTOR_PROMPT", "build_keyboard", "build_matches_keyboard",
    "page_count", "parse_callback",
]
