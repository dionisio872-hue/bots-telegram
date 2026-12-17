"""Roteamento de handoff: quando o bot deve encaminhar em vez de responder.

Regras:
- Los Hombres: confirmação, remarcação, cancelamento, pagamento/sinal e
  pedido de humano vão para o WhatsApp do estúdio (wa.me/5531983244713).
- Jontattomasso: assinatura/pagamento/acesso VIP vão para o bot de vendas
  MadBot (@Jontattomasso_bot); orçamento de tatuagem vai para o WhatsApp do
  estúdio (31) 99126-6270; o resto, para o site oficial.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .config import OrgConfig


@dataclass(frozen=True)
class Handoff:
    target_label: str
    target_url: str  # "" quando o destino é um @ de bot (sem URL direta útil além de t.me)
    reason: str


def _has(text: str, *patterns: str) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


_HUMAN = (r"\bhumano\b", r"\batendente\b", r"\bpessoa de verdade\b", r"falar com (alguém|alguem|vocês|voces)",
          r"\bspeak to (a )?human\b", r"\bagente\b")
_LH_STUDIO = (
    r"\bconfirm(ar|ação|acao)\b.*\b(reserva|horário|horario|agendamento)\b",
    r"\bremarc", r"\bcancel", r"\bsinal\b", r"\bcomprovante\b", r"\bjá paguei\b", r"\bja paguei\b",
    r"\breschedule\b", r"\bcancel my\b",
)
_JTM_SALES = (
    r"\bassinar\b", r"\bassinatura\b", r"\brenovar\b", r"\bpagar\b", r"\bpagamento\b",
    r"\bvip\b", r"\bplano", r"\bsubscri", r"\brenew\b", r"\bpay\b",
)
_JTM_TATTOO = (r"\btatuagem\b", r"\btattoo\b", r"\borçamento\b.*\btatu", r"\bfechar.*braço\b")


def route_handoff(org: OrgConfig, text: str) -> Handoff | None:
    """Retorna o handoff apropriado, ou None se o bot pode responder."""
    t = text or ""
    if org.org_id == "los_hombres":
        if _has(t, *_HUMAN) or _has(t, *_LH_STUDIO):
            return Handoff(
                target_label=org.handoff_human_label,
                target_url=org.handoff_human_url,
                reason="confirmacao_remarcacao_cancelamento_pagamento_ou_humano",
            )
        return None

    if org.org_id == "jontattomasso":
        if _has(t, *_JTM_TATTOO):
            return Handoff(
                target_label="WhatsApp do estúdio de tatuagem (31) 99126-6270",
                target_url=org.tattoo_whatsapp,
                reason="orcamento_tatuagem_so_pelo_whatsapp_do_estudio",
            )
        if _has(t, *_JTM_SALES) or _has(t, *_HUMAN):
            return Handoff(
                target_label=f"bot de vendas {org.sales_bot}",
                target_url=f"https://t.me/{org.sales_bot.lstrip('@')}",
                reason="assinatura_pagamento_acesso_vip",
            )
        return None

    return None
