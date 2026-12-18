"""Texto rico (FRENTE 2 — pedido do Jonathan, 18/12/2026).

As mensagens de boas-vindas e de ajuda ganham apresentação estilo app
no Telegram (parse_mode=HTML):
- título em negrito com o emoji da marca;
- corpo dentro de <blockquote> — é o "fundo" que o Telegram desenha
  atrás do texto (barra + fundo suave), sem exagero.

O texto puro (OutgoingMessage.text) NÃO muda — os textos pt-BR
aprovados e os templates dos 30 idiomas são os mesmos; o HTML é só a
camada de apresentação usada na entrega. O escape é total: nenhum
caractere do template pode virar marcação por acidente.
"""
from __future__ import annotations

import html

_TITLES = {
    "los_hombres": "💆 <b>Los Hombres</b>",
    "jontattomasso": "⭐ <b>Jontattomasso</b>",
}


def framed_html(org_id: str, plain_text: str) -> str:
    """Título em negrito + corpo em blockquote (fundo) para /start e /help."""
    title = _TITLES.get(org_id, "")
    body = f"<blockquote>{html.escape(plain_text)}</blockquote>"
    return f"{title}\n\n{body}" if title else body


def welcome_html(org_id: str, chosen_line: str, welcome_text: str) -> str:
    """Boas-vindas pós-seletor: linha da escolha (fora do quadro) + o
    texto de boas-vindas emoldurado."""
    return f"{html.escape(chosen_line)}\n\n{framed_html(org_id, welcome_text)}"
