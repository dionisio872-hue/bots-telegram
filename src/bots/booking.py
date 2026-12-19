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

FLUXO HÍBRIDO (19/12/2026, pedido do Jonathan): as etapas têm botões
selecionáveis (unidade, técnica, horário, revisão) e tocar numa técnica
abre o CARTÃO dela (descrição/duração/preço/links — só o que existe nos
dados reais) antes de confirmar. O texto digitado continua valendo em
todas as etapas. E quem está no fluxo pode perguntar qualquer outra
coisa no meio: o service.py decide (is_plausible_answer) o que é
resposta da etapa e o que é pergunta livre — pergunta livre é respondida
pela IA/FAQ SEM sair do fluxo, com a etapa reapresentada ao final
(current_prompt).
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from typing import Callable

from .agenda import TZ, CalendarEvent, format_slots, generate_slots, now_sp, slot_label, today_sp
from .buttons import (
    booking_card_keyboard,
    booking_review_keyboard,
    booking_slots_keyboard,
    booking_techniques_keyboard,
    booking_unit_keyboard,
)
from .links import _norm, get_catalog
from .notify import build_alert, safe_notify
from .state import ConversationStateStore

log = logging.getLogger(__name__)

FLOW_NAME = "booking_lh"
FLOW_TIMEOUT_S = 30 * 60  # etapa expira em 30 min (Parte 4.3)
DEFAULT_DURATION_MIN = 60  # técnicas sem duração oficial no catálogo
BUFFER_MIN = 15

# Durações oficiais (min) — fonte: catálogo público do formulário,
# consultado em 17/12/2026 (GET /api/public/catalog) e reconferido ao
# vivo em 19/12/2026, quando entraram Relaxante para Casais (60) e
# Fisting (40). As demais técnicas não têm duração publicada no
# catálogo: vale DEFAULT_DURATION_MIN até o Jonathan confirmar a grade
# (item pendente no relatório de implantação).
DURATIONS_MIN: dict[str, int] = {
    "summa experientia": 90,
    "tantra mutua": 60,
    "relaxante para casais": 60,
    "fisting": 40,
}

# Preços oficiais (texto pronto p/ exibição) — fonte: catálogo público
# oficial (GET https://los-hombres-v5-previa.dionisio872.chatgpt.site/
# api/public/catalog, chave "massages", price_cents), conferido ao vivo em
# 19/12/2026: os 18 valores abaixo batem com o catálogo, sem divergências
# (em 19/12/2026 entraram Relaxante Tradicional, Relaxante para Casais e
# Fisting, aprovados pelo Jonathan).
# Chave = nome normalizado da técnica no JSON de links (o casamento
# catálogo→bot está documentado no relatório de sincronização de
# 19/12/2026: ex. "Massagem dos Deuses" = Dos Deuses, "Quick Massagem" =
# Quick Massage, "Ventosaterapia com massagem" = Ventosa — Micael).
# Técnica fora da tabela NÃO tem preço exibido (nunca inventar):
# Hidrotantra e Grupo às Cegas nem constam do catálogo público.
PRICES: dict[str, str] = {
    "relaxante sensual": "R$ 320,00",
    "tantra experience": "R$ 400,00",
    "quick massage": "R$ 250,00",
    "miofacial": "R$ 230,00",
    "nuru summa": "R$ 499,00",
    "tantra mutua": "R$ 499,00",
    "podoloterapia": "R$ 449,00",
    "blind experience": "R$ 499,00",
    "dos deuses": "R$ 750,00",
    "burn": "R$ 399,00",
    "tie and teaser bdsm": "R$ 450,00",
    "summa experientia": "R$ 1.350,00",
    "relaxante 4 maos": "R$ 650,00",
    "nuru casal": "R$ 650,00",
    "ventosa micael": "R$ 250,00",
    "relaxante tradicional": "R$ 250,00",
    "relaxante para casais": "R$ 400,00",
    "fisting": "R$ 599,00",
}

# Técnicas que ESTÃO no catálogo público mas SEM preço publicado
# (price_cents vazio): o tratamento oficial do site para elas é
# "valor sob consulta" — o cartão exibe isso em vez de omitir o campo
# (definição do Jonathan, 19/12/2026). Não é preço inventado: é a
# ausência oficial de preço, dita com as palavras do próprio site.
PRICE_ON_REQUEST: set[str] = {"hot", "tantrica casal"}

# Trechos da "referencia" do JSON que são NOTA INTERNA de revisão, não
# descrição pro cliente — nesses casos o cartão omite a descrição.
_INTERNAL_NOTE_MARKERS = (
    "a revisar",
    "precisam de conferencia",
    "precisa ser conferido",
)

_CANCEL_RE = re.compile(r"^\s*(cancelar|cancela|para|parar|sair|desistir)\s*[.!]?\s*$", re.IGNORECASE)
_YES_RE = re.compile(r"^\s*(sim|confirmo|confirmar|pode registrar|isso|correto|ok)\b", re.IGNORECASE)
_NO_RE = re.compile(r"^\s*(n[ãa]o|corrigir|recome[çc]ar|errado)\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"\D")
_DAY_WORD_RE = re.compile(
    r"\b(hoje|amanha|segunda|terca|quarta|quinta|sexta|sabado|domingo)\b"
)

_CANCEL_TEXT = (
    "Tudo bem, saí do agendamento por aqui — nada foi registrado neste fluxo. "
    "Se você queria cancelar ou mudar uma reserva JÁ feita, isso é direto com o "
    "estúdio no WhatsApp: https://wa.me/5531983244713"
)

_WEEKDAY_NUM = {
    "segunda": 0, "terca": 1, "quarta": 2, "quinta": 3,
    "sexta": 4, "sabado": 5, "domingo": 6,
}


class BookingReply(str):
    """Resposta do fluxo: o texto (é uma str) + teclado inline opcional.

    Herdar de str mantém compatível quem só consome o texto
    (service.reply, testes antigos); quem entrega a mensagem usa
    .reply_markup. Em callbacks, .callback_text é o toast curto do botão.
    """

    def __new__(cls, text: str = "", reply_markup: dict | None = None, callback_text: str | None = None):
        obj = super().__new__(cls, text or "")
        obj.reply_markup = reply_markup
        obj.callback_text = callback_text
        return obj

    @property
    def text(self) -> str:
        return str(self)


def _key(technique_name: str) -> str:
    """Chave de busca nas tabelas: _norm sem espaços duplicados (a
    pontuação do nome vira espaço extra — 'Tie and Teaser (BDSM)')."""
    return " ".join(_norm(technique_name).split())


def technique_duration(technique_name: str) -> int:
    return DURATIONS_MIN.get(_key(technique_name), DEFAULT_DURATION_MIN)


def technique_price(technique_name: str) -> str | None:
    """Preço oficial da técnica (texto) ou None se não está na tabela."""
    return PRICES.get(_key(technique_name))


def technique_price_display(technique_name: str) -> str | None:
    """Texto de valor para exibição no cartão da técnica.

    Preço publicado → o valor. Técnica do catálogo sem preço publicado
    (PRICE_ON_REQUEST) → "sob consulta", o tratamento oficial do site.
    Fora do catálogo → None (o cartão omite o campo; nunca inventar).
    """
    price = technique_price(technique_name)
    if price:
        return price
    if _key(technique_name) in PRICE_ON_REQUEST:
        return "sob consulta"
    return None


def _official_duration(technique_name: str) -> int | None:
    """Duração oficial publicada; None = sem duração oficial (não exibir)."""
    return DURATIONS_MIN.get(_key(technique_name))


def _card_description(reference: str | None) -> str | None:
    """Descrição do cartão a partir da 'referencia' do JSON; None quando
    o campo é nota interna de revisão ou está vazio."""
    ref = (reference or "").strip()
    if not ref:
        return None
    norm = _norm(ref)
    if any(marker in norm for marker in _INTERNAL_NOTE_MARKERS):
        return None
    return ref


def _valid_phone(text: str) -> str | None:
    """Normaliza telefone BR para dígitos com DDI; None se inválido."""
    digits = _PHONE_RE.sub("", text or "")
    if digits.startswith("55") and len(digits) in (12, 13):
        return digits
    if len(digits) in (10, 11):
        return "55" + digits
    return None


def _is_cancel(text: str) -> bool:
    return bool(_CANCEL_RE.match(text) or re.search(r"\bcancel", text, re.IGNORECASE))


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

    def current_step(self, org_id: str, chat_id: int) -> str | None:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        if not state or state.get("flow") != FLOW_NAME:
            return None
        return str(state.get("step", "unit"))

    def _get(self, org_id: str, chat_id: int) -> dict | None:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        if not state or state.get("flow") != FLOW_NAME:
            return None
        return state

    def _save(self, org_id: str, chat_id: int, state: dict) -> None:
        state["flow"] = FLOW_NAME
        self._store.set(org_id, chat_id, state)

    # ---------- prompts das etapas (texto + botões) ----------

    def _unit_prompt(self) -> BookingReply:
        return BookingReply(
            "Vamos registrar seu pedido de agendamento. Para qual unidade: Savassi ou Betim?",
            reply_markup=booking_unit_keyboard(),
        )

    def _technique_prompt(self, state: dict) -> BookingReply:
        lista = "\n".join(f"{i}. {name}" for i, name in enumerate(self._techniques, start=1))
        return BookingReply(
            f"Unidade: {state['unit']}. Qual técnica você quer? "
            f"Toque numa técnica para ver os detalhes, ou responda com o número ou o nome:\n{lista}",
            reply_markup=booking_techniques_keyboard(self._techniques),
        )

    def _card_reply(self, index: int) -> BookingReply:
        """Cartão da técnica: só os campos que existem nos dados reais."""
        tech = get_catalog().techniques[index - 1]
        lines = [f"💆 {tech.name}"]
        description = _card_description(tech.reference)
        if description:
            lines.append(description)
        duration = _official_duration(tech.name)
        if duration:
            lines.append(f"⏱ Duração: {duration} minutos")
        price = technique_price(tech.name)
        if price:
            lines.append(f"💰 Valor: {price}")
        elif technique_price_display(tech.name):
            # Sem preço publicado no catálogo: a frase oficial do site.
            lines.append("💰 Valor sob consulta")
        lines.append("\nQuer essa técnica?")
        catalog = get_catalog()
        form = catalog.form_url(tech) if tech.form else None
        return BookingReply(
            "\n".join(lines),
            reply_markup=booking_card_keyboard(index, tech.presentation, form),
            callback_text=tech.name,
        )

    def _slots_reply(self, state: dict, slot_starts: list[datetime], header: str) -> BookingReply:
        from .agenda import Slot

        slots = [Slot(start=s, end=s, preferred_units=(), matches_unit=True) for s in slot_starts]
        labels = [slot_label(s) for s in slot_starts]
        return BookingReply(
            header + "\n" + format_slots(slots) + "\nToque num horário ou responda com o número.",
            reply_markup=booking_slots_keyboard(labels),
        )

    def _review_text(self, state: dict, phone_display: str | None = None) -> str:
        slot = datetime.fromisoformat(state["slot"])
        return (
            "Confere seu pedido:\n"
            f"• Técnica: {state['technique']}\n"
            f"• Unidade: {state['unit']}\n"
            f"• Dia e hora: {slot.strftime('%a %d/%m')} às {slot.strftime('%H:%M')}\n"
            f"• Nome: {state['name']}\n"
            f"• Telefone: {phone_display or state.get('phone', '')}\n"
            "Responda SIM para registrar o pedido, ou CORRIGIR para recomeçar."
        )

    def current_prompt(self, org_id: str, chat_id: int) -> BookingReply | None:
        """Re-renderiza a etapa atual (texto + botões), sem mudar o estado.

        Usado pelo escape híbrido: depois de responder uma pergunta livre,
        o service reapresenta a etapa com esta saída.
        """
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        step = state.get("step", "unit")
        if step == "unit":
            return self._unit_prompt()
        if step == "technique":
            return self._technique_prompt(state)
        if step == "technique_card":
            idx = state.get("card_index")
            if idx:
                return self._card_reply(int(idx))
            return self._technique_prompt(state)
        if step == "slot":
            starts = [datetime.fromisoformat(s) for s in state.get("slots") or []]
            if not starts:
                return self._offer_slots(org_id, chat_id, state)
            header = (
                f"Horários livres para {state['technique']} em {state['unit']} "
                "(sugestões da agenda — a confirmação é do estúdio):"
            )
            return self._slots_reply(state, starts, header)
        if step == "name":
            return BookingReply("Qual o nome de quem será atendido?")
        if step == "phone":
            return BookingReply("Qual seu telefone/WhatsApp com DDD (para o estúdio confirmar)?")
        if step == "review":
            return BookingReply(
                self._review_text(state), reply_markup=booking_review_keyboard()
            )
        return self._unit_prompt()

    # ---------- plausibilidade (escape híbrido) ----------

    def is_plausible_answer(self, org_id: str, chat_id: int, text: str) -> bool:
        """True se o texto parece resposta da etapa atual (aí é do fluxo).

        False NÃO significa erro: significa "provavelmente é outra
        conversa" — o service decide o escape (FAQ/handoff/pergunta).
        Cancelar conta como plausível (quem trata é o próprio fluxo).
        """
        state = self._get(org_id, chat_id)
        if state is None:
            return False
        text = (text or "").strip()
        if not text:
            return False
        if _is_cancel(text):
            return True
        step = state.get("step", "unit")
        lowered = text.lower()
        words = text.split()
        if step == "unit":
            return "savassi" in lowered or "betim" in lowered
        if step in ("technique", "technique_card"):
            # Pergunta NÃO é seleção, mesmo citando uma técnica pelo nome
            # ou apelido: "¿cuánto cuesta la sesión de tantra?" era
            # consumida como escolha da técnica e pulava pros horários
            # (bateria adversarial 19/12/2026). Pergunta vai pro escape
            # (FAQ/IA responde) e a etapa é reapresentada.
            if "?" in text or text.lstrip().startswith("¿"):
                return False
            if text.isdigit() and 1 <= int(text) <= len(self._techniques):
                return True
            if get_catalog().find_technique(text) is not None:
                return True
            return "?" not in text and len(words) <= 4
        if step == "slot":
            slots = state.get("slots") or []
            if text.isdigit() and 1 <= int(text) <= len(slots):
                return True
            return bool(_DAY_WORD_RE.search(_norm(text)))
        if step == "name":
            return "?" not in text and len(words) <= 5
        if step == "phone":
            return len(_PHONE_RE.sub("", text)) >= 8
        if step == "review":
            return bool(_YES_RE.match(text) or _NO_RE.match(text))
        return False

    # ---------- entrada (texto) ----------

    def start(self, org_id: str, chat_id: int, text: str) -> BookingReply:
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

    def handle(self, org_id: str, chat_id: int, text: str) -> BookingReply | None:
        """Processa a mensagem de quem está no fluxo; None se não estiver."""
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        text = (text or "").strip()
        if _is_cancel(text):
            self._store.clear(org_id, chat_id)
            return BookingReply(_CANCEL_TEXT)
        step = state.get("step", "unit")
        handler = {
            "unit": self._step_unit,
            "technique": self._step_technique,
            "technique_card": self._step_technique_card,
            "slot": self._step_slot,
            "name": self._step_name,
            "phone": self._step_phone,
            "review": self._step_review,
        }.get(step, self._step_unit)
        return handler(org_id, chat_id, state, text)

    # ---------- entrada (botões) ----------

    def handle_callback(self, org_id: str, chat_id: int, data: str) -> BookingReply | None:
        """Callback 'bk:' dos botões do fluxo; None se não for do fluxo.

        Botão de etapa antiga (stale) não quebra nada: reapresenta a
        etapa atual com os botões dela.
        """
        if not (data or "").startswith("bk:"):
            return None
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        if data == "bk:cancel":
            self._store.clear(org_id, chat_id)
            return BookingReply(_CANCEL_TEXT, callback_text="Agendamento cancelado")
        step = state.get("step", "unit")
        parts = data.split(":")

        if len(parts) == 3 and parts[1] == "u" and parts[2] in ("savassi", "betim"):
            if step != "unit":
                return self._stale(state, org_id, chat_id)
            state["unit"] = "Savassi" if parts[2] == "savassi" else "Betim"
            reply = self._advance(org_id, chat_id, state)
            return BookingReply(reply.text, reply_markup=reply.reply_markup,
                                callback_text=f"Unidade: {state['unit']}")

        if len(parts) == 3 and parts[1] == "t" and parts[2].isdigit():
            if step not in ("technique", "technique_card"):
                return self._stale(state, org_id, chat_id)
            idx = int(parts[2])
            if not 1 <= idx <= len(self._techniques):
                return self._stale(state, org_id, chat_id)
            return self._show_card(org_id, chat_id, state, idx)

        if data == "bk:tl":
            if step != "technique_card":
                return self._stale(state, org_id, chat_id)
            state.pop("card_index", None)
            state.pop("card_technique", None)
            state["step"] = "technique"
            self._save(org_id, chat_id, state)
            reply = self._technique_prompt(state)
            return BookingReply(reply.text, reply_markup=reply.reply_markup,
                                callback_text="Técnicas")

        if len(parts) == 3 and parts[1] == "tc" and parts[2].isdigit():
            if step != "technique_card":
                return self._stale(state, org_id, chat_id)
            idx = int(parts[2])
            if not 1 <= idx <= len(self._techniques):
                return self._stale(state, org_id, chat_id)
            state["technique"] = self._techniques[idx - 1]
            state.pop("card_index", None)
            state.pop("card_technique", None)
            reply = self._advance(org_id, chat_id, state)
            return BookingReply(reply.text, reply_markup=reply.reply_markup,
                                callback_text=f"Técnica: {state['technique']}")

        if len(parts) == 3 and parts[1] == "s" and parts[2].isdigit():
            if step != "slot":
                return self._stale(state, org_id, chat_id)
            slots = state.get("slots") or []
            idx = int(parts[2])
            if not 1 <= idx <= len(slots):
                return self._stale(state, org_id, chat_id)
            state["slot"] = slots[idx - 1]
            state["step"] = "name"
            self._save(org_id, chat_id, state)
            return BookingReply("Ótimo. Qual o nome de quem será atendido?",
                                callback_text="Horário escolhido")

        if data == "bk:r:sim":
            if step != "review":
                return self._stale(state, org_id, chat_id)
            return self._do_confirm(org_id, chat_id, state)

        if data == "bk:r:nao":
            if step != "review":
                return self._stale(state, org_id, chat_id)
            fresh: dict = {"step": "unit"}
            reply = self._advance(org_id, chat_id, fresh)
            return BookingReply(reply.text, reply_markup=reply.reply_markup,
                                callback_text="Recomeçando")

        return self._stale(state, org_id, chat_id)

    def _stale(self, state: dict, org_id: str, chat_id: int) -> BookingReply:
        """Botão de uma etapa que já passou: reapresenta a etapa atual."""
        prompt = self.current_prompt(org_id, chat_id)
        if prompt is None:
            return BookingReply("Esse botão era de uma etapa anterior.")
        return BookingReply(
            prompt.text, reply_markup=prompt.reply_markup,
            callback_text="Esse botão era de uma etapa anterior",
        )

    def _show_card(self, org_id: str, chat_id: int, state: dict, idx: int) -> BookingReply:
        state["step"] = "technique_card"
        state["card_index"] = idx
        state["card_technique"] = self._techniques[idx - 1]
        self._save(org_id, chat_id, state)
        return self._card_reply(idx)

    # ---------- etapas ----------

    def _advance(self, org_id: str, chat_id: int, state: dict) -> BookingReply:
        """Vai para a próxima etapa pendente e devolve a pergunta dela."""
        if not state.get("unit"):
            state["step"] = "unit"
            self._save(org_id, chat_id, state)
            return self._unit_prompt()
        if not state.get("technique"):
            state["step"] = "technique"
            self._save(org_id, chat_id, state)
            return self._technique_prompt(state)
        return self._offer_slots(org_id, chat_id, state)

    def _step_unit(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lowered = text.lower()
        if "betim" in lowered:
            state["unit"] = "Betim"
        elif "savassi" in lowered:
            state["unit"] = "Savassi"
        else:
            self._save(org_id, chat_id, state)
            return BookingReply(
                "Não entendi a unidade — é Savassi ou Betim?",
                reply_markup=booking_unit_keyboard(),
            )
        return self._advance(org_id, chat_id, state)

    def _step_technique(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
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
        prompt = self._technique_prompt(state)
        return BookingReply(
            "Não reconheci a técnica. Toque numa técnica para ver os detalhes, "
            "ou responda com o número ou o nome:\n"
            + "\n".join(f"{i}. {name}" for i, name in enumerate(self._techniques, start=1)),
            reply_markup=prompt.reply_markup,
        )

    def _step_technique_card(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        """Texto digitado com o cartão aberto: 'sim' confirma a técnica do
        cartão; outro nome/número troca o cartão; resto reapresenta."""
        if _YES_RE.match(text):
            idx = int(state.get("card_index") or 0)
            if idx:
                state["technique"] = self._techniques[idx - 1]
                state.pop("card_index", None)
                state.pop("card_technique", None)
                return self._advance(org_id, chat_id, state)
        tech = get_catalog().find_technique(text)
        if tech is not None:
            idx = self._techniques.index(tech.name) + 1
            return self._show_card(org_id, chat_id, state, idx)
        if text.strip().isdigit():
            idx = int(text.strip())
            if 1 <= idx <= len(self._techniques):
                return self._show_card(org_id, chat_id, state, idx)
        self._save(org_id, chat_id, state)
        card = self._card_reply(int(state.get("card_index") or 1))
        return BookingReply(
            "É essa técnica mesmo? Toque em ✅ Quero essa, ou em ⬅️ Ver outras técnicas.\n\n" + card.text,
            reply_markup=card.reply_markup,
        )

    def _offer_slots(self, org_id: str, chat_id: int, state: dict) -> BookingReply:
        unit = state["unit"]
        duration = technique_duration(state["technique"])
        start = today_sp()
        end = now_sp() + timedelta(days=14)
        try:
            events = self._events(start_dt(start), end)
        except Exception:  # noqa: BLE001 — agenda fora do ar não pode travar o atendimento
            log.exception("Falha ao ler a agenda no fluxo de reserva")
            self._store.clear(org_id, chat_id)
            return BookingReply(
                "Não consegui consultar a agenda agora. Você pode ver os horários no "
                "agendador oficial https://www.loshombres.com.br/agendar ou chamar o "
                "estúdio no WhatsApp: https://wa.me/5531983244713"
            )
        slots = generate_slots(events, unit=unit, duration_min=duration, start=start, limit=5)
        if not slots:
            self._store.clear(org_id, chat_id)
            return BookingReply(
                f"Não encontrei horário livre para {state['technique']} em {unit} nos próximos "
                "14 dias. Chama o estúdio no WhatsApp que eles veem uma alternativa: "
                "https://wa.me/5531983244713"
            )
        state["slots"] = [s.start.isoformat() for s in slots]
        state["step"] = "slot"
        self._save(org_id, chat_id, state)
        header = (
            f"Horários livres para {state['technique']} em {unit} "
            "(sugestões da agenda — a confirmação é do estúdio):"
        )
        return self._slots_reply(state, [s.start for s in slots], header)

    def _step_slot(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        slots = state.get("slots") or []
        chosen: str | None = None
        if text.strip().isdigit():
            idx = int(text.strip())
            if 1 <= idx <= len(slots):
                chosen = slots[idx - 1]
        else:
            # "hoje", "amanhã" ou nome do dia: primeiro horário desse dia.
            norm = _norm(text)
            target_weekday: int | None = None
            target_date = None
            if "hoje" in norm.split():
                target_date = today_sp()
            elif "amanha" in norm.split():
                target_date = today_sp() + timedelta(days=1)
            else:
                for word, num in _WEEKDAY_NUM.items():
                    if word in norm.split():
                        target_weekday = num
                        break
            for raw in slots:
                start = datetime.fromisoformat(raw)
                if target_date is not None and start.date() == target_date:
                    chosen = raw
                    break
                if target_weekday is not None and start.weekday() == target_weekday:
                    chosen = raw
                    break
        if chosen is not None:
            state["slot"] = chosen
            state["step"] = "name"
            self._save(org_id, chat_id, state)
            return BookingReply("Ótimo. Qual o nome de quem será atendido?")
        self._save(org_id, chat_id, state)
        starts = [datetime.fromisoformat(s) for s in slots]
        header = "Responda com o número de um dos horários da lista, por favor."
        return self._slots_reply(state, starts, header)

    def _step_name(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        name = text.strip()
        if len(name) < 2:
            self._save(org_id, chat_id, state)
            return BookingReply("Qual o nome de quem será atendido?")
        state["name"] = name[:80]
        state["step"] = "phone"
        self._save(org_id, chat_id, state)
        return BookingReply(
            f"Obrigado, {name.split()[0]}. Qual seu telefone/WhatsApp com DDD (para o estúdio confirmar)?"
        )

    def _step_phone(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        phone = _valid_phone(text)
        if phone is None:
            self._save(org_id, chat_id, state)
            return BookingReply("Não consegui entender o telefone. Manda com DDD, por favor (ex.: 31 98765-4321).")
        state["phone"] = phone
        state["step"] = "review"
        self._save(org_id, chat_id, state)
        return BookingReply(
            self._review_text(state, phone_display=text.strip()),
            reply_markup=booking_review_keyboard(),
        )

    def _step_review(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        if _NO_RE.match(text):
            fresh: dict = {"step": "unit"}
            return self._advance(org_id, chat_id, fresh)
        if not _YES_RE.match(text):
            self._save(org_id, chat_id, state)
            return BookingReply(
                "Responda SIM para registrar o pedido, ou CORRIGIR para recomeçar.",
                reply_markup=booking_review_keyboard(),
            )
        return self._do_confirm(org_id, chat_id, state)

    def _do_confirm(self, org_id: str, chat_id: int, state: dict) -> BookingReply:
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
            return BookingReply(
                "Esse horário acabou de ficar indisponível. Deixa eu te mostrar outras opções:\n"
                + self._offer_slots(org_id, chat_id, state).text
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
        return BookingReply(
            "Pedido registrado ✅ Já enviei sua solicitação ao estúdio e ela entrou na agenda "
            "como SOLICITAÇÃO. A confirmação da reserva chega pelo WhatsApp (31) 98324-4713. "
            "Para a reserva valer, o estúdio pede um sinal a partir de R$ 30,00 via Pix — os "
            "dados oficiais do sinal são enviados na confirmação, pelo WhatsApp. "
            "Qualquer mudança, chama por lá.",
            callback_text="Pedido registrado ✅",
        )


def start_dt(day) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=TZ)
