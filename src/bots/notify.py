"""Notificação interna ao Jonathan (H-5).

Nos handoffs/FAQs críticos (reclamação, emergência, golpe/perfil falso,
vazamento, "profissional não apareceu"), além de responder ao cliente, o
bot avisa o Jonathan no Telegram dele (chat_id configurável por
JONATHAN_CHAT_ID) usando o bot da própria organização, com o resumo e o
chat de origem. Qualquer falha na notificação é engolida em silêncio —
ela nunca pode travar nem atrasar a resposta ao cliente.
"""
from __future__ import annotations

import logging
from typing import Callable

log = logging.getLogger(__name__)

# Categorias que disparam aviso imediato ao Jonathan.
CRITICAL_CATEGORIES = {
    "reclamacao",
    "emergencia",
    "golpe",
    "perfil_falso",
    "vazamento",
    "profissional_nao_apareceu",
    "reserva_solicitada",
}

_CATEGORY_LABELS = {
    "reclamacao": "Reclamação",
    "emergencia": "EMERGÊNCIA",
    "golpe": "Relato de golpe",
    "perfil_falso": "Perfil falso",
    "vazamento": "Vazamento de conteúdo",
    "profissional_nao_apareceu": "Profissional não apareceu",
    "reserva_solicitada": "Nova SOLICITAÇÃO de reserva pelo bot",
    "reembolso": "Pedido de reembolso de assinatura (JTM)",
    # Parcerias JG (23/12/2026): notificação NÃO crítica — proposta/
    # negociação de parceria chegou e o cliente foi pra equipe.
    "parceria": "Nova proposta de parceria (JG Multisserviços)",
}


def build_alert(org_label: str, category: str, chat_id: int, client_text: str, action_note: str = "") -> str:
    label = _CATEGORY_LABELS.get(category, category)
    lines = [
        f"🔔 [{org_label}] {label}",
        f"Chat de origem: {chat_id}",
        f'Mensagem do cliente: "{(client_text or "")[:300]}"',
    ]
    if action_note:
        lines.append(action_note)
    return "\n".join(lines)


# ------------------------------------------------- IA indisponível (correção 21/12/2026)
# NÃO existe mais alerta de IA a partir deste serviço: no incidente das
# 23:34 de 21/12/2026 a mensagem interna "🔴 IA INDISPONÍVEL" apareceu
# NA CONVERSA com o cliente. A detecção de saúde da IA vive só em
# ai_health.py (estado exposto no /healthz) e quem alerta o Jonathan é
# EXCLUSIVAMENTE o vigia externo, pelo WhatsApp. Nenhuma mensagem sobre
# IA, instabilidade ou erro pode sair daqui pra nenhum chat.

def safe_notify(notify_fn: Callable[[str], None] | None, text: str) -> None:
    """Chama o notificador engolindo qualquer erro (H-5: falhar em silêncio)."""
    if notify_fn is None:
        return
    try:
        notify_fn(text)
    except Exception:  # noqa: BLE001 — notificação nunca derruba o atendimento
        log.exception("Falha ao notificar o Jonathan (ignorada)")
