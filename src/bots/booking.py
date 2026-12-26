"""Fluxo de reserva em etapas da Los Hombres (Fase C / Parte 4 do plano).

Máquina de estados por chat, atrás da flag AGENDA_ATIVA (desligada por
padrão) e só com o adaptador Google Calendar disponível. Sem adaptador,
o bot segue como hoje (sugestão por semana padrão + agendador/WhatsApp).

Etapas: unidade → técnica → slot livre real → nome → telefone → SINAL
→ revisão → registro. O registro cria o evento "SOLICITAÇÃO LH —
{Técnica} — {Nome}" na agenda comum e avisa o Jonathan na hora. O bot
confirma sozinho SÓ a solicitação — a confirmação da reserva continua
com o estúdio (frase-regra da Parte 4.5). "Cancelar" dentro do fluxo
sai do fluxo (não cancela reserva existente — isso continua sendo
handoff ao WhatsApp).

ETAPA DO SINAL (25/12/2026, pré-requisito do registro): depois do
telefone, o cliente escolhe [Já paguei — enviar comprovante] (coleta
foto/documento + data do pagamento; o comprovante é encaminhado ao
Jonathan na hora e o evento sai com o sufixo "— SINAL A CONFERIR"),
[Preciso dos dados do Pix] (alerta urgente "cliente aguardando dados
do sinal"; a CHAVE PIX NUNCA É EXIBIDA PELO BOT — os dados chegam pelo
WhatsApp oficial) ou [Continuar sem comprovante] (registra com o
sufixo "— SEM SINAL" e alerta crítico). Sem comprovante e sem a
escolha explícita, o fluxo NÃO registra.

ENTREGA VERIFICADA (25/12/2026, estratégia de 5 métodos): o registro
só vira "Pedido registrado ✅" quando o evento foi criado (com leitura
de volta, quando há leitor) E o alerta ao Jonathan foi entregue
(Telegram com até 3 tentativas, via AlertDispatcher). Cada canal
registra sucesso/falha no alerta (outbox exposta no /healthz pra
vigia despachar WhatsApp/e-mail/Agenda Mensal). Falha de canal NUNCA
é silenciosa: o cliente ouve a versão "anotado, confirmação pelo
WhatsApp" e o alerta sobe como crítico.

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

from .agenda import TZ, CalendarEvent, format_slots, generate_slots, is_holiday, now_sp, slot_label, today_sp
from .alerts import (
    TIPO_SINAL_COMPROVANTE,
    TIPO_SINAL_DADOS,
    TIPO_SOLICITACAO,
    TIPO_SOLICITACAO_FALHA,
    AlertDispatcher,
    AlertOutbox,
)
from .buttons import (
    booking_card_keyboard,
    booking_review_keyboard,
    booking_sinal_date_keyboard,
    booking_sinal_keyboard,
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

# Dia da semana por extenso em pt-BR (a revisão NÃO usa strftime('%a'):
# no servidor, com locale C, saía "Wed 30/12" — print do Jonathan de
# 25/12/2026).
_WEEKDAY_FULL = (
    "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
    "sexta-feira", "sábado", "domingo",
)

# Etapa do sinal: escolhas por texto (os botões são o caminho principal).
# Ordem de casamento em _step_sinal: "sem comprovante"/"continuar"
# explícito → dados do Pix → já paguei → resto do "depois/não paguei"
# (que na prática é continuar sem comprovante).
_SINAL_SEM_EXPLICITO_RE = re.compile(r"\b(sem comprovante|continuar sem|continuar)\b")
_SINAL_PAGO_RE = re.compile(r"\b(ja paguei|paguei|ja fiz o pix|fiz o pix|pago|ja paguei o sinal)\b")
_SINAL_DADOS_RE = re.compile(r"\b(dados|chave|pix|conta)\b")
_SINAL_SEM_RE = re.compile(r"\b(depois|agora nao|nao paguei|nao tenho)\b")
_DATE_BR_RE = re.compile(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?")

_PROOF_KINDS = ("photo", "document")

_SINAL_PROMPT = (
    "Pra segurar esse horário, o estúdio pede um sinal a partir de R$ 30,00 via Pix. "
    "Você já pagou o sinal?"
)

_SINAL_PROOF_PROMPT = (
    "Beleza! Manda aqui a foto ou o arquivo do comprovante do sinal 📎 "
    "(pode ser print do Pix ou o PDF do banco)."
)


def _parse_payment_date(text: str) -> str | None:
    """Data do pagamento do sinal → 'DD/MM/AAAA'; None se não entender.

    Aceita 'hoje'/'agora', 'ontem' e DD/MM[/AAAA] digitado.
    """
    norm = _norm(text or "")
    words = norm.split()
    if "hoje" in words or "agora" in words:
        return today_sp().strftime("%d/%m/%Y")
    if "ontem" in words:
        return (today_sp() - timedelta(days=1)).strftime("%d/%m/%Y")
    match = _DATE_BR_RE.search(text or "")
    if match:
        day, month = int(match.group(1)), int(match.group(2))
        year = int(match.group(3)) if match.group(3) else today_sp().year
        if year < 100:
            year += 2000
        try:
            from datetime import date as _date

            return _date(year, month, day).strftime("%d/%m/%Y")
        except ValueError:
            return None
    return None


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
        alerts: AlertDispatcher | None = None,
        event_reader: Callable[[str], dict] | None = None,
    ):
        self._store = store
        self._events = events_provider
        self._create = event_creator
        self._notify = notify_fn
        # Entrega verificada (25/12/2026): despachante de alertas com
        # outbox + leitor de volta do Calendar. Sem despachante
        # injetado, um é montado sob demanda a partir do store/notify
        # (testes e usos diretos do fluxo) — ver _get_alerts.
        self._alerts = alerts
        self._reader = event_reader
        self._techniques = [t.name for t in get_catalog().techniques]

    def _get_alerts(self, org_id: str) -> AlertDispatcher:
        if self._alerts is None:
            self._alerts = AlertDispatcher(
                AlertOutbox(self._store, org_id), self._notify
            )
        return self._alerts

    # ---------- estado ----------

    def in_flow(self, org_id: str, chat_id: int) -> bool:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        return bool(state and state.get("flow") == FLOW_NAME)

    def cancel_flow(self, org_id: str, chat_id: int) -> None:
        """Encerra o fluxo sem registrar nada (ex.: guarda de grupo)."""
        self._store.clear(org_id, chat_id)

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

    def _sinal_prompt(self) -> BookingReply:
        return BookingReply(_SINAL_PROMPT, reply_markup=booking_sinal_keyboard())

    def _sinal_line(self, state: dict) -> str | None:
        status = state.get("sinal_status")
        if status == "comprovante":
            return (
                f"• Sinal: comprovante enviado (pagamento em {state.get('sinal_data', '')})"
                " — a conferir pelo estúdio"
            )
        if status == "sem_comprovante":
            return "• Sinal: sem comprovante — o estúdio trata na confirmação"
        return None

    def _review_text(self, state: dict, phone_display: str | None = None) -> str:
        slot = datetime.fromisoformat(state["slot"])
        lines = [
            "Confere seu pedido:",
            f"• Técnica: {state['technique']}",
            f"• Unidade: {state['unit']}",
            f"• Dia e hora: {_WEEKDAY_FULL[slot.weekday()]} {slot.strftime('%d/%m')} "
            f"às {slot.strftime('%H:%M')}",
            f"• Nome: {state['name']}",
            f"• Telefone: {phone_display or state.get('phone', '')}",
        ]
        sinal = self._sinal_line(state)
        if sinal:
            lines.append(sinal)
        lines.append("Responda SIM para registrar o pedido, ou CORRIGIR para recomeçar.")
        return "\n".join(lines)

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
        if step == "sinal":
            return self._sinal_prompt()
        if step == "sinal_proof":
            return BookingReply(_SINAL_PROOF_PROMPT)
        if step == "sinal_date":
            return BookingReply(
                "Comprovante recebido ✅ Em que data foi feito o pagamento? "
                "Toque em [Hoje / agora] ou digita a data (ex.: 25/12).",
                reply_markup=booking_sinal_date_keyboard(),
            )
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
        if step == "sinal":
            norm = _norm(text)
            return bool(
                _SINAL_SEM_EXPLICITO_RE.search(norm)
                or _SINAL_PAGO_RE.search(norm)
                or _SINAL_DADOS_RE.search(norm)
                or _SINAL_SEM_RE.search(norm)
            )
        if step == "sinal_proof":
            # A resposta da etapa é a MÍDIA do comprovante — texto aqui
            # é conversa (escape) ou reapresentação da etapa.
            return False
        if step == "sinal_date":
            return _parse_payment_date(text) is not None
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
            "sinal": self._step_sinal,
            "sinal_proof": self._step_sinal_proof,
            "sinal_date": self._step_sinal_date,
            "review": self._step_review,
        }.get(step, self._step_unit)
        return handler(org_id, chat_id, state, text)

    def handle_media(
        self, org_id: str, chat_id: int, kind: str, file_id: str | None = None
    ) -> BookingReply | None:
        """Mídia recebida com o fluxo aberto. Só a etapa sinal_proof
        consome mídia (foto/documento = comprovante do sinal): guarda o
        file_id, encaminha ao Jonathan NA HORA pelos canais verificados
        e avança pra data do pagamento. Qualquer outra mídia/etapa
        devolve None — quem chama dá o tratamento padrão de mídia e
        reapresenta a etapa (nada é registrado sem comprovante)."""
        state = self._get(org_id, chat_id)
        if state is None or state.get("step") != "sinal_proof":
            return None
        if kind not in _PROOF_KINDS or not file_id:
            return None
        state["sinal_file_id"] = file_id
        state["sinal_file_kind"] = kind
        slot = datetime.fromisoformat(state["slot"])
        resumo = (
            f"Comprovante do sinal — {state['technique']} em {state['unit']} — "
            f"{slot.strftime('%d/%m %H:%M')} — {state['name']} — tel {state['phone']}"
        )
        alert = self._get_alerts(org_id).dispatch(
            tipo=TIPO_SINAL_COMPROVANTE,
            resumo=resumo,
            texto=(
                f"🔔 [Los Hombres] Comprovante do sinal recebido pelo bot\n{resumo}\n"
                "A solicitação completa sai quando o cliente informar a data do pagamento."
            ),
            media=(file_id, kind),
        )
        canais = alert.get("canais") or {}
        state["sinal_forward_ok"] = bool(canais.get("comprovante"))
        state["step"] = "sinal_date"
        self._save(org_id, chat_id, state)
        return BookingReply(
            "Comprovante recebido ✅ Em que data foi feito o pagamento? "
            "Toque em [Hoje / agora] ou digita a data (ex.: 25/12).",
            reply_markup=booking_sinal_date_keyboard(),
            callback_text="Comprovante recebido",
        )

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

        if data in ("bk:p:pago", "bk:p:dados", "bk:p:sem"):
            # Da etapa do comprovante também dá pra mudar de ideia
            # (ex.: continuar sem comprovante) sem cancelar o fluxo.
            if step not in ("sinal", "sinal_proof"):
                return self._stale(state, org_id, chat_id)
            choice = data.rsplit(":", 1)[1]
            return self._sinal_choose(org_id, chat_id, state, choice)

        if data == "bk:p:data:hoje":
            if step != "sinal_date":
                return self._stale(state, org_id, chat_id)
            state["sinal_data"] = today_sp().strftime("%d/%m/%Y")
            state["sinal_status"] = "comprovante"
            state["step"] = "review"
            self._save(org_id, chat_id, state)
            return BookingReply(
                self._review_text(state),
                reply_markup=booking_review_keyboard(),
                callback_text="Data registrada",
            )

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
        # per_day=2: a oferta espalha por vários dias — sem o teto por
        # dia, o limite era consumido pelos primeiros horários do
        # primeiro dia do ranking e "amanhã" nem aparecia (25/12/2026).
        slots = generate_slots(
            events, unit=unit, duration_min=duration, start=start, limit=6, per_day=2
        )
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

    def _day_slots(self, state: dict, day) -> list[datetime] | None:
        """Slots reais de UM dia específico (regeneração dirigida):
        cruza a agenda de verdade, com duração da técnica do fluxo.
        None = a leitura FALHOU (diferente de dia lotado/fechado —
        quem chama não pode afirmar 'lotado' sem ter lido a agenda)."""
        duration = technique_duration(state["technique"])
        try:
            events = self._events(start_dt(day), start_dt(day) + timedelta(days=1))
        except Exception:  # noqa: BLE001
            log.exception("Falha ao ler a agenda pro dia %s no fluxo", day)
            return None
        return [
            s.start
            for s in generate_slots(
                events, unit=state["unit"], duration_min=duration,
                start=day, days_ahead=1, limit=5,
            )
        ]

    def _step_slot(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        slots = state.get("slots") or []
        chosen: str | None = None
        if text.strip().isdigit():
            idx = int(text.strip())
            if 1 <= idx <= len(slots):
                chosen = slots[idx - 1]
        else:
            # "hoje", "amanhã" ou nome do dia: o dia nomeado é SEMPRE
            # a ocorrência mais próxima (nome do dia = a próxima
            # segunda/terça/...; nunca um dia homônimo distante que
            # por acaso esteja na oferta — a bateria de 25/12/2026
            # pegou "sábado" caindo num sábado de outra semana).
            norm = _norm(text)
            target_date = None
            if "hoje" in norm.split():
                target_date = today_sp()
            elif "amanha" in norm.split():
                target_date = today_sp() + timedelta(days=1)
            else:
                for word, num in _WEEKDAY_NUM.items():
                    if word in norm.split():
                        delta = (num - today_sp().weekday()) % 7
                        target_date = today_sp() + timedelta(days=delta)
                        break
            if target_date is not None:
                for raw in slots:
                    if datetime.fromisoformat(raw).date() == target_date:
                        chosen = raw
                        break
            if chosen is None and target_date is not None:
                # O dia nomeado NÃO está na oferta (a oferta é uma
                # amostra de 6): regenera os slots DAQUELE dia na
                # agenda real em vez de repetir a lista errada — era
                # o "amanhã não existe" de 25/12/2026.
                day_starts = self._day_slots(state, target_date)
                label = (
                    f"{_WEEKDAY_FULL[target_date.weekday()]} "
                    f"{target_date.strftime('%d/%m')}"
                )
                if day_starts is None:
                    self._save(org_id, chat_id, state)
                    starts = [datetime.fromisoformat(s) for s in slots]
                    return self._slots_reply(
                        state, starts,
                        "Não consegui consultar a agenda desse dia agora. "
                        "Olha as opções que eu já tenho aqui:",
                    )
                if day_starts:
                    state["slots"] = [s.isoformat() for s in day_starts]
                    self._save(org_id, chat_id, state)
                    header = f"Horários livres de {label} para {state['technique']} em {state['unit']}:"
                    return self._slots_reply(state, day_starts, header)
                if target_date.weekday() == 6:
                    reason = f"Domingo a gente não atende — {label} está fechado."
                elif is_holiday(target_date):
                    reason = f"{label} é feriado — a gente não agenda nesse dia."
                else:
                    reason = f"Em {label} não tem horário livre pra essa técnica."
                self._save(org_id, chat_id, state)
                starts = [datetime.fromisoformat(s) for s in slots]
                return self._slots_reply(
                    state, starts, reason + " Olha as opções mais próximas:"
                )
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
        # Etapa do sinal (25/12/2026): pré-requisito ANTES da revisão —
        # sem passar por ela, nada é registrado.
        state["step"] = "sinal"
        self._save(org_id, chat_id, state)
        return self._sinal_prompt()

    # ---------- etapa do sinal ----------

    def _sinal_choose(self, org_id: str, chat_id: int, state: dict, choice: str) -> BookingReply:
        """As três saídas da etapa do sinal (botão ou texto)."""
        if choice == "pago":
            state["step"] = "sinal_proof"
            self._save(org_id, chat_id, state)
            return BookingReply(_SINAL_PROOF_PROMPT, callback_text="Manda o comprovante")
        if choice == "dados":
            # Alerta URGENTE ao Jonathan (canais verificados): cliente
            # aguardando os dados do sinal. A chave Pix NUNCA sai pelo
            # bot — os dados chegam pelo WhatsApp oficial do estúdio.
            slot = datetime.fromisoformat(state["slot"])
            resumo = (
                f"Aguardando dados do sinal — {state['technique']} em {state['unit']} — "
                f"{slot.strftime('%d/%m %H:%M')} — {state['name']} — tel https://wa.me/{state['phone']}"
            )
            self._get_alerts(org_id).dispatch(
                tipo=TIPO_SINAL_DADOS,
                resumo=resumo,
                texto=build_alert(
                    "Los Hombres", "sinal_dados", chat_id, resumo,
                    action_note="Enviar os dados do Pix do sinal pelo WhatsApp oficial do estúdio.",
                ),
                critico=True,
            )
            state["sinal_dados_solicitados"] = True
            state["step"] = "sinal"
            self._save(org_id, chat_id, state)
            return BookingReply(
                "Te passei pra equipe agora ✅ Os dados oficiais do sinal chegam pra você "
                "pelo WhatsApp do estúdio: (31) 98324-4713. Assim que pagar, volta aqui e "
                "toca em [✅ Já paguei — enviar comprovante]. Se preferir, pode continuar "
                "sem comprovante que o estúdio acerta o sinal com você na confirmação.",
                reply_markup=booking_sinal_keyboard(),
                callback_text="Equipe avisada",
            )
        # "sem": escolha explícita de continuar sem comprovante.
        state["sinal_status"] = "sem_comprovante"
        state["step"] = "review"
        self._save(org_id, chat_id, state)
        return BookingReply(
            self._review_text(state),
            reply_markup=booking_review_keyboard(),
            callback_text="Sem comprovante",
        )

    def _step_sinal(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        norm = _norm(text)
        if _SINAL_SEM_EXPLICITO_RE.search(norm):
            return self._sinal_choose(org_id, chat_id, state, "sem")
        if _SINAL_DADOS_RE.search(norm):
            return self._sinal_choose(org_id, chat_id, state, "dados")
        if _SINAL_PAGO_RE.search(norm):
            return self._sinal_choose(org_id, chat_id, state, "pago")
        if _SINAL_SEM_RE.search(norm):
            return self._sinal_choose(org_id, chat_id, state, "sem")
        self._save(org_id, chat_id, state)
        return BookingReply(
            "É sobre o sinal (a partir de R$ 30,00 via Pix): você já pagou, "
            "precisa dos dados do Pix, ou prefere continuar sem comprovante?",
            reply_markup=booking_sinal_keyboard(),
        )

    def _step_sinal_proof(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        """Texto na etapa do comprovante: a etapa espera a MÍDIA.
        Nada é registrado com texto no lugar do comprovante."""
        self._save(org_id, chat_id, state)
        return BookingReply(
            "Pra valer o sinal, preciso da foto ou do arquivo do comprovante 📎 "
            "Manda aqui que eu encaminho pra equipe na hora. "
            "Se não tiver o comprovante agora, a gente continua sem ele:",
            reply_markup=booking_sinal_keyboard(),
        )

    def _step_sinal_date(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        parsed = _parse_payment_date(text)
        if parsed is None:
            self._save(org_id, chat_id, state)
            return BookingReply(
                "Não entendi a data. Toque em [Hoje / agora] ou digita no formato 25/12.",
                reply_markup=booking_sinal_date_keyboard(),
            )
        state["sinal_data"] = parsed
        state["sinal_status"] = "comprovante"
        state["step"] = "review"
        self._save(org_id, chat_id, state)
        return BookingReply(
            self._review_text(state), reply_markup=booking_review_keyboard()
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
        sinal_status = state.get("sinal_status")
        suffix = ""
        if sinal_status == "comprovante":
            suffix = " — SINAL A CONFERIR"
        elif sinal_status == "sem_comprovante":
            suffix = " — SEM SINAL"
        title = f"SOLICITAÇÃO LH — {state['technique']} — {state['name']}{suffix}"
        desc_lines = [
            f"Telefone do cliente: {state['phone']}",
            "Origem: Bot Telegram @LosHombresIA_bot",
            f"Chat_id: {chat_id}",
            f"Técnica: {state['technique']}",
        ]
        if sinal_status == "comprovante":
            desc_lines.append(
                f"Sinal: comprovante recebido pelo bot em {state.get('sinal_data', '')} "
                f"(pagamento informado pelo cliente). Comprovante file_id: "
                f"{state.get('sinal_file_id', '')} — A CONFERIR."
            )
        elif sinal_status == "sem_comprovante":
            desc_lines.append("Sinal: cliente continuou SEM comprovante — tratar na confirmação.")
        if state.get("sinal_dados_solicitados"):
            desc_lines.append("Cliente solicitou os dados do Pix pelo bot (alerta enviado).")
        desc_lines.append("Aguardando confirmação do Jonathan.")
        description = "\n".join(desc_lines)
        resumo = (
            f"{state['technique']} em {state['unit']} — {slot_start.strftime('%d/%m %H:%M')} — "
            f"{state['name']} — tel https://wa.me/{state['phone']}"
            + (
                f" — sinal: comprovante de {state.get('sinal_data', '')} a conferir"
                if sinal_status == "comprovante"
                else " — SEM SINAL" if sinal_status == "sem_comprovante" else ""
            )
        )
        alerts = self._get_alerts(org_id)
        try:
            created = self._create(
                title=title,
                start=slot_start,
                end=slot_end,
                location=state["unit"],
                description=description,
            )
        except Exception:  # noqa: BLE001 — conflito/rede: reoferta outro slot
            log.exception("Falha ao criar o evento SOLICITAÇÃO")
            # Zero falha silenciosa: a falha de registro TAMBÉM alerta.
            alerts.dispatch(
                tipo=TIPO_SOLICITACAO_FALHA,
                resumo=f"FALHA ao registrar: {resumo}",
                texto=build_alert(
                    "Los Hombres", "solicitacao_falha", chat_id, resumo,
                    action_note="O evento NÃO foi criado (erro/conflito). O cliente foi reofertado outro horário.",
                ),
                canais={"calendario": False},
                critico=True,
            )
            state.pop("slot", None)
            state.pop("slots", None)
            return BookingReply(
                "Esse horário acabou de ficar indisponível. Deixa eu te mostrar outras opções:\n"
                + self._offer_slots(org_id, chat_id, state).text
            )
        # Método 1: leitura de volta do evento criado.
        canais: dict[str, bool | None] = {}
        event_id = created.get("id") if isinstance(created, dict) else None
        if self._reader is not None:
            try:
                self._reader(str(event_id or ""))
                canais["calendario"] = True
            except Exception:  # noqa: BLE001 — sem leitura de volta = não entregue
                log.exception("Leitura de volta do evento %s falhou", event_id)
                canais["calendario"] = False
        else:
            canais["calendario"] = None
        if sinal_status == "comprovante":
            canais["comprovante"] = bool(state.get("sinal_forward_ok"))
        self._store.clear(org_id, chat_id)
        # Métodos 2+3: Telegram verificado (até 3 tentativas) + outbox.
        alert = alerts.dispatch(
            tipo=TIPO_SOLICITACAO,
            resumo=resumo,
            texto=build_alert(
                "Los Hombres",
                "reserva_solicitada",
                chat_id,
                resumo,
                action_note="Evento SOLICITAÇÃO criado na agenda comum. Confirmar com o cliente pelo WhatsApp.",
            ),
            canais=canais,
            critico=(sinal_status == "sem_comprovante"),
        )
        canais_finais = alert.get("canais") or {}
        telegram_ok = canais_finais.get("telegram") is True
        calendario_ok = canais_finais.get("calendario") is not False
        if telegram_ok and calendario_ok:
            sinal_txt = (
                "Seu comprovante do sinal foi encaminhado pra conferência do estúdio. "
                if sinal_status == "comprovante"
                else "Sobre o sinal (a partir de R$ 30,00 via Pix), o estúdio acerta "
                "com você na confirmação, pelo WhatsApp. "
                if sinal_status == "sem_comprovante"
                else ""
            )
            return BookingReply(
                "Pedido registrado ✅ Já enviei sua solicitação ao estúdio e ela entrou na agenda "
                "como SOLICITAÇÃO. A confirmação da reserva chega pelo WhatsApp (31) 98324-4713. "
                + sinal_txt
                + "Qualquer mudança, chama por lá.",
                callback_text="Pedido registrado ✅",
            )
        # Canal direto falhou (registrado no alerta, que sobe crítico
        # pra vigia cobrir pelos métodos 4 e 5): o cliente NÃO ouve
        # "registrado" — ouve que o pedido foi anotado e a confirmação
        # vem pelo WhatsApp.
        return BookingReply(
            "Pedido anotado ✅ Sua solicitação entrou na agenda como SOLICITAÇÃO, "
            "mas não consegui avisar a equipe neste instante — não se preocupe: "
            "a solicitação está registrada e a confirmação chega pelo WhatsApp "
            "(31) 98324-4713. Qualquer mudança, chama por lá.",
            callback_text="Pedido anotado",
        )


def start_dt(day) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=TZ)
