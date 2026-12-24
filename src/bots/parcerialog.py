"""Log de eventos de Parcerias JG + resumo diário (Melhorias 3 e 4 —
relatório de Parcerias, 24/12/2026).

Duas funções sobre o MESMO log persistido (ConversationStateStore,
chave própria "parcerias#events"):

1. MINERAÇÃO (Melhoria 4 — banco vivo): toda mensagem classificada
   como intenção de parceria (FAQ faq_parcerias*, handoff
   parceria_comercial e qualificação concluída) é registrada com
   texto, idioma e rota — teto de 200 itens, rotativo (os mais novos
   ficam). É a matéria-prima pra minerar grafias e intenções REAIS e
   realimentar o banco de 300 perguntas (script de comparação:
   ~/workspace/telegram-plano/minerar-parcerias.py; rotina mensal
   junto da conferência de saúde dos bots).

2. RESUMO DIÁRIO (Melhoria 3): uma vez por dia, na primeira
   atividade do serviço depois das 20:00 (America/Sao_Paulo), se
   houve eventos de parceria naquele dia, o Jonathan recebe UMA
   mensagem consolidada "📋 Parcerias de hoje (N): ..." e o dia é
   marcado como enviado. Sem eventos = sem mensagem.

RESSALVAS (documentadas de propósito):
- O ALERTA IMEDIATO de parceria CONTINUA existindo (handoff com
  notify_category e a notificação de qualificação concluída avisam
  na hora, como sempre). O digest é ADICIONAL — a troca definitiva
  por digest-only fica pra avaliação com volume real, como o
  relatório recomendou. NÃO remover o alerta imediato daqui.
- No Render Free o disco é EFÊMERO: o arquivo de estado some em
  restart/redeploy. O registro DURÁVEL de cada parceria continua
  sendo a notificação no Telegram do Jonathan; este log é a cópia
  de trabalho pra mineração e pro digest do dia.
- Falha de log/digest NUNCA pode travar o atendimento: tudo aqui
  engole exceção e segue.
"""
from __future__ import annotations

import logging
from datetime import datetime

from .agenda import now_sp
from .notify import safe_notify
from .state import ConversationStateStore

log = logging.getLogger(__name__)

EVENTS_ORG = "parcerias#events"
DIGEST_ORG = "parcerias#digest"
LOG_CHAT_ID = 0
MAX_EVENTS = 200  # teto rotativo do log (Melhoria 4)
DIGEST_HOUR = 20  # resumo sai na 1ª atividade após as 20:00 (SP)

_TIPO_LABEL = {
    "faq": "Pergunta de parceria",
    "handoff": "Proposta/negociação de parceria",
    "qualificacao": "Qualificação de parceria concluída",
}
_FRENTE_LABEL = {
    "A": "Marca — Me contrate",
    "B": "Canal — Cadastre seu canal",
}


def record_event(
    store: ConversationStateStore,
    *,
    org_id: str,
    chat_id: int,
    tipo: str,
    frente: str = "",
    idioma: str = "",
    rota: str = "",
    texto: str = "",
    resumo: str = "",
) -> None:
    """Registra um evento de parceria no log (teto rotativo de 200).

    tipo: "faq" | "handoff" | "qualificacao". Nunca levanta exceção.
    """
    try:
        now = now_sp()
        state = store.get(EVENTS_ORG, LOG_CHAT_ID) or {}
        events = list(state.get("events") or [])
        events.append(
            {
                "ts": now.timestamp(),
                "date": now.date().isoformat(),
                "time": now.strftime("%H:%M"),
                "org": org_id,
                "chat_id": chat_id,
                "tipo": tipo,
                "frente": frente,
                "idioma": idioma,
                "rota": rota,
                "texto": (texto or "")[:200],
                "resumo": (resumo or "")[:400],
            }
        )
        store.set(EVENTS_ORG, LOG_CHAT_ID, {"events": events[-MAX_EVENTS:]})
    except Exception:  # noqa: BLE001 — log nunca derruba o atendimento
        log.exception("Falha ao registrar evento de parceria (ignorada)")


def get_events(store: ConversationStateStore) -> list[dict]:
    """Todos os eventos do log, do mais antigo pro mais novo."""
    try:
        state = store.get(EVENTS_ORG, LOG_CHAT_ID) or {}
        return list(state.get("events") or [])
    except Exception:  # noqa: BLE001
        log.exception("Falha ao ler o log de parcerias (ignorada)")
        return []


def events_on(store: ConversationStateStore, date_iso: str) -> list[dict]:
    return [ev for ev in get_events(store) if ev.get("date") == date_iso]


def _format_event(ev: dict) -> str:
    tipo = _TIPO_LABEL.get(str(ev.get("tipo", "")), str(ev.get("tipo", "")))
    frente = _FRENTE_LABEL.get(str(ev.get("frente", "")), "")
    detail = str(ev.get("resumo") or ev.get("texto") or "").replace("\n", " ")[:110]
    head = f"{ev.get('time', '')} — {tipo}"
    if frente:
        head += f" · {frente}"
    return f"• {head}: {detail} (chat {ev.get('chat_id', '?')})"


def maybe_send_digest(
    store: ConversationStateStore,
    notify_fn,
    now: datetime | None = None,
) -> bool:
    """Resumo diário de parcerias (Melhoria 3). Retorna True se enviou.

    Dispara UMA vez por dia, na primeira chamada após as 20:00 (SP),
    somente se houver eventos naquele dia. O alerta imediato de cada
    parceria continua separado — isto é o consolidado do dia.
    """
    if notify_fn is None:
        return False
    try:
        now = now or now_sp()
        if now.hour < DIGEST_HOUR:
            return False
        today = now.date().isoformat()
        digest_state = store.get(DIGEST_ORG, LOG_CHAT_ID) or {}
        if digest_state.get("date") == today:
            return False
        todays = events_on(store, today)
        if not todays:
            return False
        lines = [f"📋 Parcerias de hoje ({len(todays)}):"]
        lines.extend(_format_event(ev) for ev in todays)
        lines.append(
            "(Resumo consolidado do dia — os alertas imediatos de cada "
            "parceria continuam valendo.)"
        )
        safe_notify(notify_fn, "\n".join(lines))
        store.set(DIGEST_ORG, LOG_CHAT_ID, {"date": today, "sent_at": now.isoformat()})
        return True
    except Exception:  # noqa: BLE001 — digest nunca derruba o atendimento
        log.exception("Falha no resumo diário de parcerias (ignorada)")
        return False
