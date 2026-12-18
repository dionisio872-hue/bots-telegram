"""Fluxo de reserva em etapas da Los Hombres (Fase C / Parte 4 do plano).

Máquina de estados por chat, atrás da flag AGENDA_ATIVA (desligada por
padrão) e só com o adaptador Google Calendar disponível. Sem adaptador,
o bot segue como hoje (sugestão por semana padrão + agendador/WhatsApp).

Etapas: unidade → técnica → slot livre real → nome → telefone → revisão
→ registro. O registro cria o evento "SOLICITAÇÃO LH — {Técnica} — {Nome}"
na agenda comum e avisa o Jonathan na hora. O bot confirma sozinho SÓ a
solicitação — a confirmação da reserva continua com o estúdio (frase-regra
da Parte 4.5). "Cancelar" dentro do fluxo sai do fluxo (não cancela
reserva existente — isso continua sendo handoff ao WhatsApp).
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from typing import Callable

from .agenda import TZ, CalendarEvent, format_slots, generate_slots, now_sp, today_sp
from .links import get_catalog
from .notify import build_alert, safe_notify
from .state import ConversationStateStore

log = logging.getLogger(__name__)

FLOW_NAME = "booking_lh"
FLOW_TIMEOUT_S = 30 * 60  # etapa expira em 30 min (Parte 4.3)
DEFAULT_DURATION_MIN = 60  # técnicas sem duração oficial no catálogo
BUFFER_MIN = 15

# Durações oficiais (min) — fonte: catálogo público do formulário,
# consultado em 17/12/2026 (GET /api/public/catalog). As demais técnicas
# não têm duração publicada no catálogo: vale DEFAULT_DURATION_MIN até o
# Jonathan confirmar a grade (item pendente no relatório de implantação).
DURATIONS_MIN: dict[str, int] = {
    "summa experientia": 90,
    "tantra mutua": 60,
}

_CANCEL_RE = re.compile(r"^\s*(cancelar|cancela|para|parar|sair|desistir)\s*[.!]?\s*$", re.IGNORECASE)
_YES_RE = re.compile(r"^\s*(sim|confirmo|confirmar|pode registrar|isso|correto|ok)\b", re.IGNORECASE)
_NO_RE = re.compile(r"^\s*(n[ãa]o|corrigir|recome[çc]ar|errado)\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"\D")


def technique_duration(technique_name: str) -> int:
    from .links import _norm

    return DURATIONS_MIN.get(_norm(technique_name), DEFAULT_DURATION_MIN)


def _valid_phone(text: str) -> str | None:
    """Normaliza telefone BR para dígitos com DDI; None se inválido."""
    digits = _PHONE_RE.sub("", text or "")
    if digits.startswith("55") and len(digits) in (12, 13):
        return digits
    if len(digits) in (10, 11):
        return "55" + digits
    return None


class BookingFlow:
    """Fluxo de reserva da Los Hombres com estado persistente (F-7)."""

    def __init__(
        self,
        store: ConversationStateStore,
        events_provider: Callable[[datetime, datetime], list[CalendarEvent]],
        event_creator: Callable[..., dict],
        notify_fn: Callable[[str], None] | None = None,
    ):
        self._store = store
        self._events = events_provider
        self._create = event_creator
        self._notify = notify_fn
        self._techniques = [t.name for t in get_catalog().techniques]

    # ---------- estado ----------

    def in_flow(self, org_id: str, chat_id: int) -> bool:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        return bool(state and state.get("flow") == FLOW_NAME)

    def _save(self, org_id: str, chat_id: int, state: dict) -> None:
        state["flow"] = FLOW_NAME
        self._store.set(org_id, chat_id, state)

    # ---------- entrada ----------

    def start(self, org_id: str, chat_id: int, text: str) -> str:
        """Começa o fluxo aproveitando unidade/técnica já citadas na mensagem."""
        state: dict = {"step": "unit"}
        catalog = get_catalog()
        tech = catalog.find_technique(text)
        if tech is not None:
            state["technique"] = tech.name
        lowered = (text or "").lower()
        if "betim" in lowered:
            state["unit"] = "Betim"
        elif "savassi" in lowered:
            state["unit"] = "Savassi"
        return self._advance(org_id, chat_id, state)

    def handle(self, org_id: str, chat_id: int, text: str) -> str | None:
        """Processa a mensagem de quem está no fluxo; None se não estiver."""
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        if not state or state.get("flow") != FLOW_NAME:
            return None
        text = (text or "").strip()
        if _CANCEL_RE.match(text) or re.search(r"\bcancel", text, re.IGNORECASE):
            self._store.clear(org_id, chat_id)
            return (
                "Tudo bem, saí do agendamento por aqui — nada foi registrado neste fluxo. "
                "Se você queria cancelar ou mudar uma reserva JÁ feita, isso é direto com o "
                "estúdio no WhatsApp: https://wa.me/5531983244713"
            )
        step = state.get("step", "unit")
        handler = {
            "unit": self._step_unit,
            "technique": self._step_technique,
            "slot": self._step_slot,
            "name": self._step_name,
            "phone": self._step_phone,
            "review": self._step_review,
        }.get(step, self._step_unit)
        return handler(org_id, chat_id, state, text)

    # ---------- etapas ----------

    def _advance(self, org_id: str, chat_id: int, state: dict) -> str:
        """Vai para a próxima etapa pendente e devolve a pergunta dela."""
        if not state.get("unit"):
            state["step"] = "unit"
            self._save(org_id, chat_id, state)
            return "Vamos registrar seu pedido de agendamento. Para qual unidade: Savassi ou Betim?"
        if not state.get("technique"):
            state["step"] = "technique"
            self._save(org_id, chat_id, state)
            lista = "\n".join(f"{i}. {name}" for i, name in enumerate(self._techniques, start=1))
            return f"Unidade: {state['unit']}. Qual técnica você quer? Responda com o número ou o nome:\n{lista}"
        return self._offer_slots(org_id, chat_id, state)

    def _step_unit(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        lowered = text.lower()
        if "betim" in lowered:
            state["unit"] = "Betim"
        elif "savassi" in lowered:
            state["unit"] = "Savassi"
        else:
            self._save(org_id, chat_id, state)
            return "Não entendi a unidade — é Savassi ou Betim?"
        return self._advance(org_id, chat_id, state)

    def _step_technique(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        tech = get_catalog().find_technique(text)
        if tech is not None:
            state["technique"] = tech.name
            return self._advance(org_id, chat_id, state)
        if text.strip().isdigit():
            idx = int(text.strip())
            if 1 <= idx <= len(self._techniques):
                state["technique"] = self._techniques[idx - 1]
                return self._advance(org_id, chat_id, state)
        self._save(org_id, chat_id, state)
        return "Não reconheci a técnica. Responda com o número da lista ou o nome da técnica."

    def _offer_slots(self, org_id: str, chat_id: int, state: dict) -> str:
        unit = state["unit"]
        duration = technique_duration(state["technique"])
        start = today_sp()
        end = now_sp() + timedelta(days=14)
        try:
            events = self._events(start_dt(start), end)
        except Exception:  # noqa: BLE001 — agenda fora do ar não pode travar o atendimento
            log.exception("Falha ao ler a agenda no fluxo de reserva")
            self._store.clear(org_id, chat_id)
            return (
                "Não consegui consultar a agenda agora. Você pode ver os horários no "
                "agendador oficial https://www.loshombres.com.br/agendar ou chamar o "
                "estúdio no WhatsApp: https://wa.me/5531983244713"
            )
        slots = generate_slots(events, unit=unit, duration_min=duration, start=start, limit=5)
        if not slots:
            self._store.clear(org_id, chat_id)
            return (
                f"Não encontrei horário livre para {state['technique']} em {unit} nos próximos "
                "14 dias. Chama o estúdio no WhatsApp que eles veem uma alternativa: "
                "https://wa.me/5531983244713"
            )
        state["slots"] = [s.start.isoformat() for s in slots]
        state["step"] = "slot"
        self._save(org_id, chat_id, state)
        return (
            f"Horários livres para {state['technique']} em {unit} "
            "(sugestões da agenda — a confirmação é do estúdio):\n"
            + format_slots(slots)
            + "\nResponda com o número do horário que prefere."
        )

    def _step_slot(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        slots = state.get("slots") or []
        if text.strip().isdigit():
            idx = int(text.strip())
            if 1 <= idx <= len(slots):
                state["slot"] = slots[idx - 1]
                state["step"] = "name"
                self._save(org_id, chat_id, state)
                return "Ótimo. Qual o nome de quem será atendido?"
        self._save(org_id, chat_id, state)
        return "Responda com o número de um dos horários da lista, por favor."

    def _step_name(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        name = text.strip()
        if len(name) < 2:
            self._save(org_id, chat_id, state)
            return "Qual o nome de quem será atendido?"
        state["name"] = name[:80]
        state["step"] = "phone"
        self._save(org_id, chat_id, state)
        return f"Obrigado, {name.split()[0]}. Qual seu telefone/WhatsApp com DDD (para o estúdio confirmar)?"

    def _step_phone(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        phone = _valid_phone(text)
        if phone is None:
            self._save(org_id, chat_id, state)
            return "Não consegui entender o telefone. Manda com DDD, por favor (ex.: 31 98765-4321)."
        state["phone"] = phone
        state["step"] = "review"
        self._save(org_id, chat_id, state)
        slot = datetime.fromisoformat(state["slot"])
        return (
            "Confere seu pedido:\n"
            f"• Técnica: {state['technique']}\n"
            f"• Unidade: {state['unit']}\n"
            f"• Dia e hora: {slot.strftime('%a %d/%m')} às {slot.strftime('%H:%M')}\n"
            f"• Nome: {state['name']}\n"
            f"• Telefone: {text.strip()}\n"
            "Responda SIM para registrar o pedido, ou CORRIGIR para recomeçar."
        )

    def _step_review(self, org_id: str, chat_id: int, state: dict, text: str) -> str:
        if _NO_RE.match(text):
            fresh: dict = {"step": "unit"}
            return self._advance(org_id, chat_id, fresh)
        if not _YES_RE.match(text):
            self._save(org_id, chat_id, state)
            return "Responda SIM para registrar o pedido, ou CORRIGIR para recomeçar."
        slot_start = datetime.fromisoformat(state["slot"])
        duration = technique_duration(state["technique"])
        slot_end = slot_start + timedelta(minutes=duration)
        title = f"SOLICITAÇÃO LH — {state['technique']} — {state['name']}"
        description = (
            f"Telefone do cliente: {state['phone']}\n"
            "Origem: Bot Telegram @LosHombresIA_bot\n"
            f"Chat_id: {chat_id}\n"
            f"Técnica: {state['technique']}\n"
            "Aguardando confirmação do Jonathan e sinal do cliente."
        )
        try:
            self._create(
                title=title,
                start=slot_start,
                end=slot_end,
                location=state["unit"],
                description=description,
            )
        except Exception:  # noqa: BLE001 — conflito/rede: reoferta outro slot
            log.exception("Falha ao criar o evento SOLICITAÇÃO")
            state.pop("slot", None)
            state.pop("slots", None)
            return (
                "Esse horário acabou de ficar indisponível. Deixa eu te mostrar outras opções:\n"
                + self._offer_slots(org_id, chat_id, state)
            )
        self._store.clear(org_id, chat_id)
        alert = build_alert(
            "Los Hombres",
            "reserva_solicitada",
            chat_id,
            f"{state['technique']} em {state['unit']} — {slot_start.strftime('%d/%m %H:%M')} — "
            f"{state['name']} — tel https://wa.me/{state['phone']}",
            action_note="Evento SOLICITAÇÃO criado na agenda comum. Confirmar com o cliente pelo WhatsApp.",
        )
        safe_notify(self._notify, alert)
        return (
            "Pedido registrado ✅ Já enviei sua solicitação ao estúdio e ela entrou na agenda "
            "como SOLICITAÇÃO. A confirmação da reserva chega pelo WhatsApp (31) 98324-4713. "
            "Para a reserva valer, o estúdio pede um sinal a partir de R$ 30,00 via Pix — os "
            "dados oficiais do sinal são enviados na confirmação, pelo WhatsApp. "
            "Qualquer mudança, chama por lá."
        )


def start_dt(day) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=TZ)
