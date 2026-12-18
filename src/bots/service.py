"""Serviço: polling da Bot API + roteamento por organização.

Ordem do roteamento (reply):
  /start (seletor de idioma na 1ª vez; depois, boas-vindas no idioma
  salvo) · /idioma e /language (reabrem o seletor) · /help → fluxo de
  reserva em andamento (Fase C) → FAQ de segurança (18+, limites,
  emergência, golpe) → handoff (H-1/H-2, com notificação interna nos
  críticos, H-5) → início do fluxo de reserva → FAQ geral (H-6) →
  agenda por semana padrão → IA (com fallback).
Updates sem texto ganham resposta padrão por tipo de mídia (P0-1):
o bot nunca mais fica em silêncio.

Idioma (v2): a preferência salva no seletor manda; depois o
language_code que o Telegram entrega em toda mensagem; a heurística
de texto é só o fallback. Respostas prontas saem do i18n (30 idiomas)
— nunca texto pt-BR fixo para quem não fala pt-BR.
"""
from __future__ import annotations

import logging
import re
import threading
from dataclasses import dataclass
from datetime import timedelta
from typing import Callable

from .agenda import CalendarEvent, format_suggestions, now_sp, suggest_dates, today_sp
from .ai import OpenAIClient
from .booking import BookingFlow
from .buttons import (
    agenda_keyboard,
    ai_keyboard,
    fallback_keyboard,
    faq_keyboard,
    handoff_keyboard,
    schedule_keyboard,
    start_keyboard,
)
from .config import OrgConfig, ServiceConfig
from .faq import route_faq
from .google_calendar import GoogleCalendarAdapter
from .handoff import Handoff, route_handoff
from .i18n import t
from .language import LANGUAGE_NAMES, resolve_language
from .langselect import SELECTOR_PROMPT, build_keyboard, parse_callback
from .notify import build_alert, safe_notify
from .prompt import build_system_prompt
from .rich import framed_html, welcome_html
from .state import ConversationStateStore
from .telegram import TelegramClient, media_kind

log = logging.getLogger(__name__)


@dataclass
class OutgoingMessage:
    """Resposta completa do bot: texto + efeitos colaterais no Telegram.

    reply_markup: teclado inline para anexar à mensagem enviada.
    edit_markup: (chat_id, message_id, markup) para trocar o teclado de
    uma mensagem existente (paginação do seletor de idioma).
    callback_answer: (callback_query_id, texto) para o toast do botão.
    html_text: versão rica (parse_mode=HTML) usada SÓ na entrega —
    o `text` puro continua sendo o texto aprovado (FRENTE 2).
    """

    text: str
    reply_markup: dict | None = None
    edit_markup: tuple[int, int, dict] | None = None
    callback_answer: tuple[str, str | None] | None = None
    html_text: str | None = None


def _start_key(org_id: str) -> str:
    return "start_lh" if org_id == "los_hombres" else "start_jtm"


def _help_key(org_id: str) -> str:
    return "help_lh" if org_id == "los_hombres" else "help_jtm"

# Razões de FAQ que interrompem até um fluxo de reserva em andamento.
_FLOW_SAFETY_REASONS = {
    "faq_18_mais", "faq_emergencia", "faq_limite_programa", "faq_limite_encontro",
    "faq_golpe", "faq_perfil_falso", "faq_vazamento",
}

_BOOKING_START_RE = re.compile(r"\b(agendar|reservar|marcar|agendamento)\b", re.IGNORECASE)

_UNIT_RE = {
    "Savassi": re.compile(r"\bsavassi\b", re.IGNORECASE),
    "Betim": re.compile(r"\bbetim\b", re.IGNORECASE),
}
_BOOKING_RE = re.compile(r"\bagendar\b|\bhor[aá]rio\b|\bvaga\b|\breservar\b|\bbook\b|\bschedule\b", re.IGNORECASE)


_MEDIA_KIND_KEY = {
    "photo": "photo", "document": "photo",
    "voice": "audio", "audio": "audio",
    "video": "video", "video_note": "video",
    "sticker": "sticker",
}


def _media_reply(org: OrgConfig, kind: str, language: str = "pt-BR") -> str:
    """Resposta padrão para update sem texto (P0-1), por tipo e organização,
    no idioma do usuário (templates i18n nos 30 idiomas)."""
    kind_key = _MEDIA_KIND_KEY.get(kind, "generic")
    if org.org_id == "los_hombres":
        return t(
            f"media_lh_{kind_key}", language,
            label=org.handoff_human_label, url=org.handoff_human_url,
        )
    return t(f"media_jtm_{kind_key}", language, bot=org.sales_bot)


class BotService:
    """Um bot (uma organização). Histórico de conversa em memória;

    o estado dos fluxos (reserva) é persistente quando BOT_STATE_FILE
    está definido (F-7).
    """

    def __init__(
        self,
        org: OrgConfig,
        service_config: ServiceConfig,
        ai: OpenAIClient | None = None,
        notify_fn: Callable[[str], None] | None = None,
        calendar_adapter: GoogleCalendarAdapter | None = None,
        state_store: ConversationStateStore | None = None,
    ):
        self.org = org
        self.cfg = service_config
        self.telegram = TelegramClient(org.token)
        self.ai = ai or OpenAIClient(service_config)
        self._notify_fn = notify_fn
        self._history: dict[int, list[dict[str, str]]] = {}
        # Estado persistente compartilhado: preferência de idioma (chave
        # "<org>#lang") e, quando ativo, o fluxo de reserva (Fase C).
        self.state = state_store or ConversationStateStore(service_config.state_file or None)
        # Fonte de eventos da agenda comum — injetável (testes/stub).
        self.events_provider = lambda start, end: []  # noqa: E731
        # Fluxo de reserva (Fase C): só existe com AGENDA_ATIVA + adaptador.
        self.booking: BookingFlow | None = None
        adapter = calendar_adapter
        if adapter is None and service_config.agenda_ativa:
            adapter = GoogleCalendarAdapter.from_env(
                service_config.google_sa_file, service_config.google_calendar_ids
            )
        if adapter is not None:
            self.events_provider = adapter.fetch_events
            if org.org_id == "los_hombres" and service_config.agenda_ativa:
                self.booking = BookingFlow(
                    self.state,
                    adapter.fetch_events,
                    adapter.create_event,
                    notify_fn=self._notify,
                )

    # ---------- preferência de idioma (seletor) ----------

    def _lang_org_key(self) -> str:
        # Chave separada no store: não colide com o estado do fluxo de reserva.
        return f"{self.org.org_id}#lang"

    def saved_language(self, chat_id: int) -> str | None:
        state = self.state.get(self._lang_org_key(), chat_id)
        if state and state.get("language") in LANGUAGE_NAMES:
            return str(state["language"])
        return None

    def _save_language(self, chat_id: int, language: str) -> None:
        self.state.set(self._lang_org_key(), chat_id, {"language": language})

    def _resolve_language(self, chat_id: int, text: str, language_code: str | None) -> str:
        return resolve_language(text, language_code, self.saved_language(chat_id))

    # ---------- notificação interna (H-5) ----------

    def _notify(self, text: str) -> None:
        if self._notify_fn is not None:
            self._notify_fn(text)
        else:
            self.telegram.send_message(self.cfg.jonathan_chat_id, text)

    def _alert(self, category: str, chat_id: int, client_text: str, action_note: str = "") -> None:
        alert = build_alert(self.org.display_name, category, chat_id, client_text, action_note)
        safe_notify(self._notify, alert)

    # ---------- núcleo testável (sem rede) ----------

    def reply_media(self, chat_id: int, kind: str, language_code: str | None = None) -> str:
        """Resposta para mensagem sem texto (foto, áudio, vídeo etc.),
        no idioma salvo/do Telegram do usuário."""
        language = self._resolve_language(chat_id, "", language_code)
        return _media_reply(self.org, kind, language)

    def reply(self, chat_id: int, text: str, language_code: str | None = None) -> str:
        """Decide a resposta para uma mensagem de texto (só o texto)."""
        return self.reply_full(chat_id, text, language_code).text

    def reply_full(
        self, chat_id: int, text: str, language_code: str | None = None
    ) -> OutgoingMessage:
        """Decide a resposta completa (texto + teclado/efeitos, se houver)."""
        text = (text or "").strip()
        saved = self.saved_language(chat_id)
        language = resolve_language(text, language_code, saved)

        if text.startswith("/start"):
            if saved:
                # Quem já escolheu idioma vai direto pras boas-vindas nele
                # — com os botões estilo app e o texto emoldurado (FRENTE 2).
                welcome = t(_start_key(self.org.org_id), language)
                return OutgoingMessage(
                    welcome,
                    reply_markup=start_keyboard(self.org, language),
                    html_text=framed_html(self.org.org_id, welcome),
                )
            return OutgoingMessage(SELECTOR_PROMPT, reply_markup=build_keyboard(0))
        if text.startswith("/idioma") or text.startswith("/language"):
            return OutgoingMessage(SELECTOR_PROMPT, reply_markup=build_keyboard(0))
        if text.startswith("/help") or text.startswith("/ajuda"):
            help_text = t(_help_key(self.org.org_id), language)
            return OutgoingMessage(
                help_text,
                reply_markup=start_keyboard(self.org, language),
                html_text=framed_html(self.org.org_id, help_text),
            )
        if not text:
            return OutgoingMessage(t("empty_text", language))

        # Fluxo de reserva em andamento: a conversa é do fluxo, exceto
        # se for um tema de segurança (18+, emergência, limites, golpe).
        if self.booking is not None and self.booking.in_flow(self.org.org_id, chat_id):
            safety = route_faq(self.org, text, "pre", language)
            if safety is not None and safety.reason in _FLOW_SAFETY_REASONS:
                if safety.critical_category:
                    self._alert(safety.critical_category, chat_id, text, "Cliente estava no fluxo de reserva.")
                return OutgoingMessage(safety.answer)
            flow_answer = self.booking.handle(self.org.org_id, chat_id, text)
            if flow_answer is not None:
                return OutgoingMessage(flow_answer)

        # FAQ de segurança/informativa antes do handoff (P0-2/3/4, H-4).
        faq_pre = route_faq(self.org, text, "pre", language)
        if faq_pre is not None:
            if faq_pre.critical_category:
                self._alert(faq_pre.critical_category, chat_id, text)
            return OutgoingMessage(
                faq_pre.answer,
                reply_markup=faq_keyboard(self.org, faq_pre.reason, text, language),
            )

        handoff = route_handoff(self.org, text)
        if handoff is not None:
            if handoff.critical:
                self._alert(handoff.category, chat_id, text, "Cliente encaminhado ao canal oficial.")
            return OutgoingMessage(
                self._handoff_reply(handoff, language),
                reply_markup=handoff_keyboard(self.org, handoff, language),
            )

        # Início do fluxo de reserva (Fase C; inativo sem flag/adaptador).
        if self.booking is not None and _BOOKING_START_RE.search(text):
            return OutgoingMessage(self.booking.start(self.org.org_id, chat_id, text))

        # FAQ geral (H-6).
        faq_post = route_faq(self.org, text, "post", language)
        if faq_post is not None:
            if faq_post.critical_category:
                self._alert(faq_post.critical_category, chat_id, text)
            return OutgoingMessage(
                faq_post.answer,
                reply_markup=faq_keyboard(self.org, faq_post.reason, text, language),
            )

        if self.org.org_id == "los_hombres":
            if self.booking is not None:
                # Agenda real ligada (Fase C): sugestões cruzadas com o
                # calendário comum + botão pro agendador.
                agenda_reply = self._agenda_reply(text, language)
                if agenda_reply:
                    return OutgoingMessage(
                        agenda_reply, reply_markup=agenda_keyboard(language)
                    )
            else:
                # FRENTE 2: com a agenda DESLIGADA o bot não pode fingir
                # que consultou o calendário (as "sugestões" da semana
                # padrão pareciam disponibilidade real). Pergunta de
                # horário/vaga com unidade → horários de funcionamento +
                # botão pro agendador oficial.
                agenda_off = self._agenda_off_reply(text, language)
                if agenda_off is not None:
                    return agenda_off

        history = self._history.setdefault(chat_id, [])
        messages = (
            [{"role": "system", "content": build_system_prompt(self.org, language)}]
            + history[-self.cfg.history_limit:]
            + [{"role": "user", "content": text}]
        )
        try:
            answer = self.ai.chat(messages)
        except Exception:  # noqa: BLE001 — IA fora do ar nunca pode virar silêncio pro cliente
            log.exception("Falha na IA de %s; respondendo fallback", self.org.org_id)
            if self.org.org_id == "los_hombres":
                return OutgoingMessage(
                    t(
                        "ai_fallback_lh", language,
                        label=self.org.handoff_human_label, url=self.org.handoff_human_url,
                    ),
                    reply_markup=fallback_keyboard(self.org, language),
                )
            return OutgoingMessage(
                t("ai_fallback_jtm", language),
                reply_markup=fallback_keyboard(self.org, language),
            )
        history.extend(
            [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
        )
        del history[: -self.cfg.history_limit * 2]
        # FRENTE 2: se a resposta cita um destino oficial, o link
        # principal vira botão abaixo da mensagem.
        return OutgoingMessage(answer, reply_markup=ai_keyboard(self.org, answer, language))

    def handle_callback(
        self,
        chat_id: int,
        data: str,
        callback_query_id: str = "",
        message_id: int | None = None,
        language_code: str | None = None,
    ) -> OutgoingMessage | None:
        """Callback dos botões inline — hoje, só o seletor de idioma."""
        parsed = parse_callback(data or "")
        if parsed is None:
            return None
        kind, value = parsed
        if kind == "page":
            markup = build_keyboard(int(value))
            answer = (callback_query_id, None) if callback_query_id else None
            if message_id:
                return OutgoingMessage("", edit_markup=(chat_id, message_id, markup), callback_answer=answer)
            return OutgoingMessage(SELECTOR_PROMPT, reply_markup=markup, callback_answer=answer)
        # kind == "set": salva a preferência e segue o atendimento no idioma.
        code = value if value in LANGUAGE_NAMES else "pt-BR"
        self._save_language(chat_id, code)
        chosen = t("lang_chosen", code, name=LANGUAGE_NAMES[code])
        welcome = t(_start_key(self.org.org_id), code)
        return OutgoingMessage(
            f"{chosen}\n\n{welcome}",
            reply_markup=start_keyboard(self.org, code),
            html_text=welcome_html(self.org.org_id, chosen, welcome),
            callback_answer=(callback_query_id, chosen) if callback_query_id else None,
        )

    def deliver(self, chat_id: int, out: OutgoingMessage) -> None:
        """Entrega uma OutgoingMessage pela API (polling)."""
        if out.callback_answer is not None:
            cq_id, cq_text = out.callback_answer
            if cq_id:
                self.telegram.answer_callback_query(cq_id, cq_text)
        if out.edit_markup is not None:
            e_chat, e_msg, markup = out.edit_markup
            self.telegram.edit_message_reply_markup(e_chat, e_msg, markup)
            if not out.text:
                return
        if out.text:
            if out.html_text:
                self.telegram.send_message(
                    chat_id, out.html_text,
                    reply_markup=out.reply_markup, parse_mode="HTML",
                )
            else:
                self.telegram.send_message(chat_id, out.text, reply_markup=out.reply_markup)

    def _handoff_reply(self, handoff: Handoff, language: str = "pt-BR") -> str:
        if handoff.reason == "suporte_assinatura":
            return t(
                "handoff_support", language,
                label=handoff.target_label, url=handoff.target_url,
            )
        target = handoff.target_label + (f" — {handoff.target_url}" if handoff.target_url else "")
        reply = t("handoff_generic", language, target=target)
        if self.org.org_id == "los_hombres":
            # F-6: humano não é 24h — avisa o horário da equipe.
            reply += t("handoff_hours_note", language)
        return reply

    def _agenda_trigger(self, text: str) -> str | None:
        """Unidade citada + intenção de horário/vaga/agendamento, ou None."""
        unit = next((u for u, rx in _UNIT_RE.items() if rx.search(text)), None)
        if unit is None or not _BOOKING_RE.search(text):
            return None
        return unit

    def _agenda_off_reply(self, text: str, language: str = "pt-BR") -> OutgoingMessage | None:
        """Agenda desligada (FRENTE 2): nada de fingir consulta ao
        calendário — horários de funcionamento + botão pro agendador."""
        if self._agenda_trigger(text) is None:
            return None
        return OutgoingMessage(
            t("faq_horarios_lh", language),
            reply_markup=schedule_keyboard(language),
        )

    def _agenda_reply(self, text: str, language: str = "pt-BR") -> str | None:
        unit = self._agenda_trigger(text)
        if unit is None:
            return None
        now = now_sp()
        events: list[CalendarEvent] = self.events_provider(now, now + timedelta(days=28))
        suggestions = suggest_dates(events, unit, start=today_sp(), days_ahead=14, limit=5)
        return format_suggestions(suggestions, unit, language) + t(
            "agenda_close", language,
            label=self.org.handoff_human_label, url=self.org.handoff_human_url,
        )

    # ---------- polling ----------

    def run_forever(self) -> None:
        offset: int | None = None
        log.info("Bot %s ouvindo (polling)...", self.org.org_id)
        while True:
            try:
                updates = self.telegram.get_updates(offset, timeout_s=self.cfg.poll_timeout_s)
            except Exception:  # noqa: BLE001 — polling não pode morrer por erro de rede
                log.exception("Erro no getUpdates de %s; tentando de novo em 5s", self.org.org_id)
                threading.Event().wait(5)
                continue
            for update in updates:
                offset = update["update_id"] + 1
                try:
                    if "callback_query" in update:
                        cq = update["callback_query"] or {}
                        cmsg = cq.get("message") or {}
                        cchat = cmsg.get("chat") or {}
                        if "id" not in cchat:
                            continue
                        out = self.handle_callback(
                            cchat["id"],
                            cq.get("data") or "",
                            cq.get("id") or "",
                            cmsg.get("message_id"),
                            (cq.get("from") or {}).get("language_code"),
                        )
                        if out is not None:
                            self.deliver(cchat["id"], out)
                        continue
                    msg = update.get("message") or {}
                    chat = msg.get("chat") or {}
                    if "id" not in chat:
                        continue
                    language_code = (msg.get("from") or {}).get("language_code")
                    if "text" in msg:
                        self.deliver(chat["id"], self.reply_full(chat["id"], msg["text"], language_code))
                    elif media_kind(msg) is not None:
                        answer = self.reply_media(chat["id"], media_kind(msg) or "", language_code)
                        self.telegram.send_message(chat["id"], answer)
                except Exception:  # noqa: BLE001
                    log.exception("Erro ao responder no bot %s", self.org.org_id)


def run_all(org_ids: list[str], service_config: ServiceConfig | None = None) -> None:
    from .config import ORGS

    cfg = service_config or ServiceConfig()
    cfg.require_openai()
    threads = []
    for org_id in org_ids:
        org = ORGS[org_id]
        if not org.token:
            raise RuntimeError(f"Token ausente para {org_id}: defina {org.token_env}.")
        service = BotService(org, cfg)
        thread = threading.Thread(target=service.run_forever, name=f"bot-{org_id}", daemon=True)
        thread.start()
        threads.append(thread)
    for thread in threads:
        thread.join()
