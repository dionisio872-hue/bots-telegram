"""Serviço: polling da Bot API + roteamento (handoff/agenda/IA) por organização."""
from __future__ import annotations

import logging
import re
import threading
from datetime import date, datetime

from .agenda import CalendarEvent, format_suggestions, suggest_dates
from .ai import OpenAIClient
from .config import OrgConfig, ServiceConfig
from .handoff import route_handoff
from .language import detect_language
from .prompt import build_system_prompt
from .telegram import TelegramClient

log = logging.getLogger(__name__)

START_MESSAGES = {
    "jontattomasso": (
        "Olá! Sou o atendimento virtual do Jontattomasso. Posso tirar dúvidas sobre "
        "assinatura VIP, conteúdos e tatuagem. Como posso ajudar?"
    ),
    "los_hombres": (
        "Olá! Bem-vindo ao Los Hombres. Posso ajudar com técnicas, valores, "
        "unidades (Savassi e Betim) e agendamento. Como posso ajudar?"
    ),
}

_UNIT_RE = {
    "Savassi": re.compile(r"\bsavassi\b", re.IGNORECASE),
    "Betim": re.compile(r"\bbetim\b", re.IGNORECASE),
}
_BOOKING_RE = re.compile(r"\bagendar\b|\bhor[aá]rio\b|\bvaga\b|\breservar\b|\bbook\b|\bschedule\b", re.IGNORECASE)


class BotService:
    """Um bot (uma organização). O estado de conversa fica em memória (v1)."""

    def __init__(self, org: OrgConfig, service_config: ServiceConfig, ai: OpenAIClient | None = None):
        self.org = org
        self.cfg = service_config
        self.telegram = TelegramClient(org.token)
        self.ai = ai or OpenAIClient(service_config)
        self._history: dict[int, list[dict[str, str]]] = {}
        # Fonte de eventos da agenda comum — injetável (testes/stub).
        # Em produção, ligar ao adaptador Google Calendar (ver agenda.py).
        self.events_provider = lambda start, end: []  # noqa: E731

    # ---------- núcleo testável (sem rede) ----------

    def reply(self, chat_id: int, text: str) -> str:
        """Decide a resposta para uma mensagem de texto."""
        text = (text or "").strip()
        if text.startswith("/start"):
            return START_MESSAGES[self.org.org_id]
        if not text:
            return "Pode me mandar sua dúvida em texto que eu te ajudo."

        handoff = route_handoff(self.org, text)
        if handoff is not None:
            return (
                f"Isso quem resolve é o canal oficial: {handoff.target_label}"
                + (f" — {handoff.target_url}" if handoff.target_url else "")
                + ". Posso ajudar com mais alguma dúvida?"
            )

        if self.org.org_id == "los_hombres":
            agenda_reply = self._agenda_reply(text)
            if agenda_reply:
                return agenda_reply

        language = detect_language(text)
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

    def _agenda_reply(self, text: str) -> str | None:
        unit = next((u for u, rx in _UNIT_RE.items() if rx.search(text)), None)
        if unit is None or not _BOOKING_RE.search(text):
            return None
        now = datetime.now()
        events: list[CalendarEvent] = self.events_provider(now, now.replace(day=28))
        suggestions = suggest_dates(events, unit, start=date.today(), days_ahead=14, limit=5)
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
                if "text" not in msg or "id" not in chat:
                    continue
                try:
                    answer = self.reply(chat["id"], msg["text"])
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
