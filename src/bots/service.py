"""Serviço: polling da Bot API + roteamento por organização.

Ordem do roteamento (reply):
  /start · /help → fluxo de reserva em andamento (Fase C) → FAQ de
  segurança (18+, limites, emergência, golpe) → handoff (H-1/H-2, com
  notificação interna nos críticos, H-5) → início do fluxo de reserva →
  FAQ geral (H-6) → agenda por semana padrão → IA (com fallback).
Updates sem texto ganham resposta padrão por tipo de mídia (P0-1):
o bot nunca mais fica em silêncio.
"""
from __future__ import annotations

import logging
import re
import threading
from datetime import timedelta
from typing import Callable

from .agenda import CalendarEvent, format_suggestions, now_sp, suggest_dates, today_sp
from .ai import OpenAIClient
from .booking import BookingFlow
from .config import OrgConfig, ServiceConfig
from .faq import route_faq
from .google_calendar import GoogleCalendarAdapter
from .handoff import Handoff, route_handoff
from .language import detect_language
from .notify import build_alert, safe_notify
from .prompt import build_system_prompt
from .state import ConversationStateStore
from .telegram import TelegramClient, media_kind

log = logging.getLogger(__name__)

START_MESSAGES = {
    "jontattomasso": (
        "Olá! Sou o atendimento virtual do Jontattomasso. Posso tirar dúvidas sobre "
        "assinatura VIP, conteúdos e tatuagem. Como posso ajudar?\n\n"
        "Atendo por aqui 24h — mas não sou o Jonathan respondendo pessoalmente. "
        "Assinatura e acesso ao VIP são pelo bot de vendas @Jontattomasso_bot."
    ),
    "los_hombres": (
        "Olá! Bem-vindo ao Los Hombres. Posso ajudar com técnicas, valores, "
        "unidades (Savassi e Betim) e agendamento. Como posso ajudar?\n\n"
        "Atendo por aqui 24h. A equipe do estúdio responde no WhatsApp em horário "
        "de atendimento: seg a sex, 9h–19h; sáb, 9h–15h."
    ),
}

HELP_MESSAGES = {
    "jontattomasso": (
        "Posso te ajudar com:\n"
        "• Planos e conteúdo do VIP — me pergunta o valor ou o que tem no grupo\n"
        "• Conteúdo grátis e prévias — canal e perfis gratuitos oficiais\n"
        "• OnlyFans, Privacy, X e Bluesky — links oficiais\n"
        "• Tatuagem (Tauroo) — orçamento só pelo WhatsApp do estúdio (31) 99126-6270\n"
        "• Fotografia (Dionisio Fotografia) — ensaios, aniversários e casamentos\n"
        "• Massagem (Los Hombres) — bot @LosHombresIA_bot ou WhatsApp (31) 98324-4713\n"
        "• Gravar com o Jonathan, curso e parcerias — pelo site oficial\n"
        "• Suporte da assinatura (paguei e não recebi, acesso, reembolso) — @Jontattomasso_bot\n"
        "Site oficial: https://jontattomasso.com/"
    ),
    "los_hombres": (
        "Posso te ajudar com:\n"
        "• Técnicas e valores — a tabela oficial e os links de cada técnica\n"
        "• Qual técnica combina com você — o teste em https://www.loshombres.com.br/quiz.html\n"
        "• Agendamento — horários e unidades (Savassi e Betim)\n"
        "• Formulário de preferências/anamnese — o link da sua técnica, no seu idioma\n"
        "• Cashback e indicação — regras e Área do Cliente\n"
        "• Falar com o estúdio — WhatsApp (31) 98324-4713, seg a sex 9h–19h e sáb 9h–15h\n"
        "É só me mandar sua dúvida por texto."
    ),
}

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


def _media_reply(org: OrgConfig, kind: str) -> str:
    """Resposta padrão para update sem texto (P0-1), por tipo e organização."""
    if org.org_id == "los_hombres":
        wa = org.handoff_human_url
        if kind in ("photo", "document"):
            return (
                "Recebi seu arquivo. Se for o comprovante do sinal/pagamento, manda também "
                f"pelo {org.handoff_human_label}: {wa} — é por lá que o estúdio confirma. "
                "Se for outra coisa, me conta por texto o que você precisa."
            )
        if kind in ("voice", "audio"):
            return (
                "Recebi seu áudio, mas por aqui eu ainda não consigo ouvir áudios. "
                f"Pode me mandar por texto? Se for urgente, o WhatsApp do estúdio é {wa}."
            )
        if kind == "video":
            return (
                "Recebi seu vídeo, mas não consigo assistir vídeos por aqui. Me conta por "
                f"texto o que você precisa — ou chama o estúdio no WhatsApp: {wa}."
            )
        if kind == "sticker":
            return "Recebi! Me conta por texto como posso ajudar: técnicas, valores, unidades ou agendamento."
        return "Recebi sua mensagem. Me conta por texto como posso ajudar."
    # jontattomasso
    if kind in ("photo", "document"):
        return (
            "Recebi sua imagem. Se for um print de erro no pagamento ou no acesso, me "
            "descreve por texto o que aconteceu. O suporte da assinatura é no bot oficial "
            f"{org.sales_bot} — por lá, usa o botão \"Já sou assinante\"."
        )
    if kind in ("voice", "audio"):
        return (
            "Recebi seu áudio, mas por aqui eu ainda não consigo ouvir áudios. "
            "Pode me mandar por texto o que você precisa?"
        )
    if kind == "video":
        return (
            "Recebi seu vídeo, mas não consigo assistir nem enviar vídeos por aqui. "
            "O conteúdo oficial do Jonathan é no VIP, no OnlyFans e na Privacy — "
            "links no site https://jontattomasso.com/."
        )
    if kind == "sticker":
        return "Recebi! Me conta por texto como posso ajudar: VIP, conteúdo grátis, tatuagem ou outros projetos."
    return "Recebi sua mensagem. Me conta por texto como posso ajudar."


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
                store = state_store or ConversationStateStore(service_config.state_file or None)
                self.booking = BookingFlow(
                    store,
                    adapter.fetch_events,
                    adapter.create_event,
                    notify_fn=self._notify,
                )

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

    def reply_media(self, chat_id: int, kind: str) -> str:
        """Resposta para mensagem sem texto (foto, áudio, vídeo etc.)."""
        return _media_reply(self.org, kind)

    def reply(self, chat_id: int, text: str) -> str:
        """Decide a resposta para uma mensagem de texto."""
        text = (text or "").strip()
        if text.startswith("/start"):
            return START_MESSAGES[self.org.org_id]
        if text.startswith("/help") or text.startswith("/ajuda"):
            return HELP_MESSAGES[self.org.org_id]
        if not text:
            return "Pode me mandar sua dúvida em texto que eu te ajudo."

        language = detect_language(text)

        # Fluxo de reserva em andamento: a conversa é do fluxo, exceto
        # se for um tema de segurança (18+, emergência, limites, golpe).
        if self.booking is not None and self.booking.in_flow(self.org.org_id, chat_id):
            safety = route_faq(self.org, text, "pre", language)
            if safety is not None and safety.reason in _FLOW_SAFETY_REASONS:
                if safety.critical_category:
                    self._alert(safety.critical_category, chat_id, text, "Cliente estava no fluxo de reserva.")
                return safety.answer
            flow_answer = self.booking.handle(self.org.org_id, chat_id, text)
            if flow_answer is not None:
                return flow_answer

        # FAQ de segurança/informativa antes do handoff (P0-2/3/4, H-4).
        faq_pre = route_faq(self.org, text, "pre", language)
        if faq_pre is not None:
            if faq_pre.critical_category:
                self._alert(faq_pre.critical_category, chat_id, text)
            return faq_pre.answer

        handoff = route_handoff(self.org, text)
        if handoff is not None:
            if handoff.critical:
                self._alert(handoff.category, chat_id, text, "Cliente encaminhado ao canal oficial.")
            return self._handoff_reply(handoff)

        # Início do fluxo de reserva (Fase C; inativo sem flag/adaptador).
        if self.booking is not None and _BOOKING_START_RE.search(text):
            return self.booking.start(self.org.org_id, chat_id, text)

        # FAQ geral (H-6).
        faq_post = route_faq(self.org, text, "post", language)
        if faq_post is not None:
            if faq_post.critical_category:
                self._alert(faq_post.critical_category, chat_id, text)
            return faq_post.answer

        if self.org.org_id == "los_hombres":
            agenda_reply = self._agenda_reply(text)
            if agenda_reply:
                return agenda_reply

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
                return (
                    "Tive uma instabilidade agora e não consegui te responder direito. "
                    f"Chama no {self.org.handoff_human_label} que te atendem na hora: {self.org.handoff_human_url}"
                )
            return (
                "Tive uma instabilidade agora e não consegui te responder direito. "
                "Tenta de novo em alguns instantes — e o site oficial é https://jontattomasso.com/"
            )
        history.extend(
            [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
        )
        del history[: -self.cfg.history_limit * 2]
        return answer

    def _handoff_reply(self, handoff: Handoff) -> str:
        if handoff.reason == "suporte_assinatura":
            return (
                "Isso é suporte da sua assinatura — quem resolve é o bot oficial "
                f"{handoff.target_label}: {handoff.target_url}. Por lá, usa o botão "
                "\"Já sou assinante\" e, se tiver, manda o comprovante do pagamento. "
                "Posso ajudar com mais alguma dúvida?"
            )
        reply = (
            f"Isso quem resolve é o canal oficial: {handoff.target_label}"
            + (f" — {handoff.target_url}" if handoff.target_url else "")
            + ". Posso ajudar com mais alguma dúvida?"
        )
        if self.org.org_id == "los_hombres":
            # F-6: humano não é 24h — avisa o horário da equipe.
            reply += " A equipe responde no WhatsApp em horário de atendimento: seg a sex, 9h–19h; sáb, 9h–15h."
        return reply

    def _agenda_reply(self, text: str) -> str | None:
        unit = next((u for u, rx in _UNIT_RE.items() if rx.search(text)), None)
        if unit is None or not _BOOKING_RE.search(text):
            return None
        now = now_sp()
        events: list[CalendarEvent] = self.events_provider(now, now + timedelta(days=28))
        suggestions = suggest_dates(events, unit, start=today_sp(), days_ahead=14, limit=5)
        return (
            format_suggestions(suggestions, unit)
            + "\nPara fechar o horário, use o agendador oficial: https://www.loshombres.com.br/agendar"
            + f" — ou o {self.org.handoff_human_label}: {self.org.handoff_human_url}"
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
                msg = update.get("message") or {}
                chat = msg.get("chat") or {}
                if "id" not in chat:
                    continue
                try:
                    if "text" in msg:
                        answer = self.reply(chat["id"], msg["text"])
                    elif media_kind(msg) is not None:
                        answer = self.reply_media(chat["id"], media_kind(msg) or "")
                    else:
                        continue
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
