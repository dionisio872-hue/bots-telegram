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

Idioma: a FALA do usuário manda (regra do Jonathan, 22/12/2026,
correção pós-ao vivo): texto com detecção CONFIANTE vence a
preferência salva e o language_code do Telegram — que, no aparelho
de brasileiro, é "pt" em TODA mensagem (com a ordem antiga, quem
escrevia em inglês recebia português e o seletor nunca disparava).
Sem texto confiante, vale salvo > language_code > heurística de
texto. Texto confiante diferente do salvo responde naquele idioma
SÓ naquela mensagem — o salvo não é sobrescrito (a troca definitiva
é pelo seletor). Respostas prontas saem do i18n (30 idiomas) —
nunca texto pt-BR fixo para quem não fala pt-BR.

Seletor automático 1x (regra do Jonathan, 22/12/2026): a primeira
mensagem que resolve pra idioma ≠ pt-BR e diferente do salvo recebe
a resposta no idioma resolvido COM o teclado do seletor junto —
uma única vez por usuário (flag "<org>#selector" no state). Sem
preferência salva, o idioma resolvido vira provisória (salva); o
toque no seletor sobrescreve. Com salvo diferente, o seletor
acompanha a resposta mas o salvo NÃO é tocado. Exceção
anti-envenenamento (mega-bateria, BUG 3): detecção por texto com
margem ≤1 sobre o 2º colocado NÃO fixa a provisória — responde no
vencedor + seletor, sem salvar.

Busca por nome no seletor (22/12/2026): o botão "🔎 Buscar idioma"
(callback lang:search) grava pendência ("<org>#lang_search") e pede
o nome digitado; a PRÓXIMA mensagem de texto é tratada como busca
ANTES do pipeline normal — match EXATO único aplica o idioma (mesmo
caminho do toque), vários mostram teclado só com os matches, 0
avisa e reexibe o seletor. Comando ou qualquer callback limpa a
pendência, e dentro do fluxo de reserva a busca NÃO sequestra a
mensagem. Sem pendência, nome de idioma digitado é conversa normal.
Sem match exato, a busca tolera erro de digitação (fuzzy
Damerau-Levenshtein em language.py): 1 candidato a distância ≤1
aplica direto; vários ou distância 2 viram "você quis dizer…?" com
teclado de candidatos. Match único FRACO (prefixo/contém) NUNCA
aplica direto (mega-bateria, BUG 1: "Thi"→marati, "Tail"→tailandês
em silêncio) — vira candidato ou é resgatado pelo fuzzy.
"""
from __future__ import annotations

import logging
import re
import threading
from dataclasses import dataclass
from datetime import timedelta
from typing import Callable

from .agenda import (
    WEEKDAY_PT,
    CalendarEvent,
    format_suggestions,
    generate_slots,
    now_sp,
    suggest_dates,
    today_sp,
)
from .ai import OpenAIClient
from .ai_health import AIHealth, classify_ai_error
from .alerts import AlertDispatcher, AlertOutbox
from .booking import BookingFlow
from .buttons import (
    agenda_keyboard,
    ai_keyboard,
    contingency_keyboard,
    faq_keyboard,
    group_private_keyboard,
    handoff_keyboard,
    schedule_keyboard,
    start_keyboard,
)
from .config import OrgConfig, ServiceConfig
from .faq import menu_answer, route_faq
from .google_calendar import GoogleCalendarAdapter
from .handoff import Handoff, route_handoff
from .i18n import t
from .language import (
    LANGUAGE_NAMES,
    detect_language_margin,
    resolve_language,
    search_languages_fuzzy,
    search_languages_scored,
)
from .langselect import (
    SEARCH_CALLBACK,
    SELECTOR_PROMPT,
    build_keyboard,
    build_matches_keyboard,
    parse_callback,
)
from .links import _norm
from .notify import build_alert, safe_notify
from .parcerias import ParceriasFlow
from . import parcerialog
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


_QUESTION_START_RE = re.compile(
    r"^\W*(quanto|quantos|quanta|quantas|como|qual|quais|o que|onde|quando|"
    r"voce|voces|tem|fazem|aceita|aceitam|pode|podem)\b"
)


def _is_question(text: str) -> bool:
    """Pergunta reconhecível: tem '?' ou começa com palavra de pergunta
    (comparação sem acento — 'você'/'têm' viram 'voce'/'tem')."""
    if "?" in text:
        return True
    return bool(_QUESTION_START_RE.match(_norm(text)))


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
# Correção 22/12/2026 (D5): "horari" (typo comum, sem a sílaba final)
# entra no gatilho da agenda — "horari hj tem?" caía no fallback.
_BOOKING_RE = re.compile(r"\bagendar\b|\bhor[aá]rio\b|\bhorari\b|\bvaga\b|\breservar\b|\bbook\b|\bschedule\b", re.IGNORECASE)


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
        # Saúde da IA (Fase 1): cada chamada registra sucesso/falha com
        # classe do erro; o estado sai no /healthz e dispara os alertas.
        self.ai_health = AIHealth(org.org_id)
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
                # Entrega verificada (25/12/2026): o fluxo despacha os
                # alertas de agendamento pela outbox (método 3, exposta
                # no /healthz), com Telegram verificado em até 3
                # tentativas (método 2), leitura de volta do evento
                # (método 1) e encaminhamento do comprovante do sinal.
                self.alert_outbox = AlertOutbox(self.state, org.org_id)
                alerts = AlertDispatcher(
                    self.alert_outbox,
                    self._notify,
                    media_fn=self._forward_proof_media,
                )
                self.booking = BookingFlow(
                    self.state,
                    adapter.fetch_events,
                    adapter.create_event,
                    notify_fn=self._notify,
                    alerts=alerts,
                    # Adaptador sem get_event (fakes antigos): o canal
                    # calendário fica "não verificado" (None) no alerta.
                    event_reader=getattr(adapter, "get_event", None),
                )
        # Estado da agenda por organização (diagnóstico pós-deploy):
        # AGENDA_ATIVA ligada sem adaptador = booking NÃO subiu — warning
        # alto, porque o bot volta ao modo "horários + botão" em silêncio.
        if service_config.agenda_ativa and adapter is None:
            log.warning(
                "AGENDA_ATIVA=1 mas o adaptador Google Calendar não subiu em %s "
                "(GOOGLE_SA_FILE/GOOGLE_CALENDAR_IDS/cryptography?) — booking DESLIGADO",
                org.org_id,
            )
        log.info(
            "Bot %s: booking %s (agenda_ativa=%s, adaptador=%s)",
            org.org_id,
            "ON" if self.booking is not None else "OFF",
            service_config.agenda_ativa,
            "sim" if adapter is not None else "não",
        )
        # Fluxo de qualificação de parcerias (Melhoria 1, 24/12/2026):
        # só no Jontattomasso — determinístico, funciona SEM IA e sem
        # agenda; estado no mesmo store do booking/idioma.
        self.parcerias: ParceriasFlow | None = None
        if org.org_id == "jontattomasso":
            self.parcerias = ParceriasFlow(self.state, notify_fn=self._notify)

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

    # ---------- seletor de idioma: exibido 1x (regra 22/12/2026) ----------

    def _selector_org_key(self) -> str:
        return f"{self.org.org_id}#selector"

    def _selector_shown(self, chat_id: int) -> bool:
        state = self.state.get(self._selector_org_key(), chat_id)
        return bool(state and state.get("shown"))

    def _mark_selector_shown(self, chat_id: int) -> None:
        self.state.set(self._selector_org_key(), chat_id, {"shown": True})

    # ---------- busca por nome no seletor (22/12/2026) ----------

    def _lang_search_org_key(self) -> str:
        return f"{self.org.org_id}#lang_search"

    def _lang_search_pending(self, chat_id: int) -> bool:
        state = self.state.get(self._lang_search_org_key(), chat_id)
        return bool(state and state.get("pending"))

    def _set_lang_search_pending(self, chat_id: int) -> None:
        self.state.set(self._lang_search_org_key(), chat_id, {"pending": True})

    def _clear_lang_search_pending(self, chat_id: int) -> None:
        self.state.clear(self._lang_search_org_key(), chat_id)

    def _lang_search_reply(
        self, chat_id: int, text: str, language: str
    ) -> OutgoingMessage:
        """A mensagem com a pendência de busca ativa É o nome do
        idioma: 1 match aplica (mesmo caminho do toque no seletor),
        vários viram teclado só com os matches, 0 avisa + reexibe o
        seletor. A pendência é limpa em TODOS os desfechos — a busca
        nunca prende o usuário.

        Sem match exato, entra a tolerância a erro de digitação
        (22/12/2026, caso "Wnglish" do Jonathan): fuzzy por distância
        de Damerau-Levenshtein. UM candidato a distância ≤1 é erro
        óbvio de uma tecla → aplica direto; vários candidatos OU
        distância 2 → "você quis dizer…?" com os candidatos em
        teclado (o toque resolve) + botão de buscar de novo.

        Correção 22/12/2026 (mega-bateria, BUG 1 — o mais sério):
        match ÚNICO por PREFIXO/CONTÉM aplicava o idioma ERRADO em
        silêncio — "Thi" casava por contém dentro de "marathi" (mr)
        e "Tail" por prefixo de "tailandes" (th). Aplicação direta
        agora SÓ com: casamento EXATO (força 3 em
        search_languages_scored) ou fuzzy de distância ≤1 com
        vencedor único/claro. Match fraco (prefixo/contém) vira
        candidato no teclado — e o fuzzy pode RESGATAR a consulta:
        é ele que faz "Thi"→th e "Tail"→ta (o idioma certo) em vez
        do desvio silencioso."""
        scored = search_languages_scored(text)
        self._clear_lang_search_pending(chat_id)
        exact = [code for code, strength in scored if strength == 3]
        if len(exact) == 1:
            log.info("rota=busca-idioma org=%s chat=%s (1 match exato: %s)",
                     self.org.org_id, chat_id, exact[0])
            return self._language_applied_reply(chat_id, exact[0])
        if len(exact) > 1:
            log.info("rota=busca-idioma org=%s chat=%s (%d matches exatos)",
                     self.org.org_id, chat_id, len(exact))
            return OutgoingMessage(
                t("lang_search_choose", language),
                reply_markup=build_matches_keyboard(exact),
            )
        fuzzy = search_languages_fuzzy(text)
        if len(fuzzy) == 1 and fuzzy[0][1] <= 1:
            # Vencedor fuzzy ÚNICO a distância ≤1: erro óbvio de uma
            # tecla — aplica. É o resgate de "Thi"→th e "Tail"→ta:
            # o match fraco dizia mr/th, o fuzzy diz o idioma certo.
            log.info("rota=busca-idioma org=%s chat=%s (fuzzy d=%d: %s)",
                     self.org.org_id, chat_id, fuzzy[0][1], fuzzy[0][0])
            return self._language_applied_reply(chat_id, fuzzy[0][0])
        weak = [code for code, _strength in scored]
        fuzzy_codes = [code for code, _dist in fuzzy]
        if len(weak) > 1 and not any(c not in weak for c in fuzzy_codes):
            # Vários matches fracos e o fuzzy não traz idioma NOVO:
            # é o caso "bahasa" (ms × id) — teclado de escolha com
            # os matches, como sempre foi.
            log.info("rota=busca-idioma org=%s chat=%s (%d matches fracos)",
                     self.org.org_id, chat_id, len(weak))
            return OutgoingMessage(
                t("lang_search_choose", language),
                reply_markup=build_matches_keyboard(weak),
            )
        if fuzzy:
            # Fuzzy com vários candidatos (ou distância 2): "você
            # quis dizer…?" — em "Hasa", o fuzzy coloca o hauçá
            # (distância 1 de "hausa") NA FRENTE dos fracos ms/id.
            log.info("rota=busca-idioma org=%s chat=%s (fuzzy: %s)",
                     self.org.org_id, chat_id, fuzzy_codes)
            return OutgoingMessage(
                t("lang_search_did_you_mean", language),
                reply_markup=build_matches_keyboard(fuzzy_codes, with_search=True),
            )
        if weak:
            # Só match fraco (prefixo/contém) e fuzzy vazio: NADA é
            # aplicado — os fracos viram candidatos pra confirmação.
            log.info("rota=busca-idioma org=%s chat=%s (matches fracos: %s)",
                     self.org.org_id, chat_id, weak)
            return OutgoingMessage(
                t("lang_search_did_you_mean", language),
                reply_markup=build_matches_keyboard(weak, with_search=True),
            )
        log.info("rota=busca-idioma org=%s chat=%s (sem match)", self.org.org_id, chat_id)
        self._mark_selector_shown(chat_id)
        return OutgoingMessage(
            t("lang_search_not_found", language),
            reply_markup=build_keyboard(0),
        )

    def _language_applied_reply(
        self, chat_id: int, code: str, callback_answer=None
    ) -> OutgoingMessage:
        """Aplica o idioma escolhido (toque no seletor OU busca por
        nome): salva a preferência e segue o atendimento nele."""
        self._save_language(chat_id, code)
        chosen = t("lang_chosen", code, name=LANGUAGE_NAMES[code])
        welcome = t(_start_key(self.org.org_id), code)
        return OutgoingMessage(
            f"{chosen}\n\n{welcome}",
            reply_markup=start_keyboard(self.org, code),
            html_text=welcome_html(self.org.org_id, chosen, welcome),
            callback_answer=callback_answer,
        )

    def _resolve_language(self, chat_id: int, text: str, language_code: str | None) -> str:
        return resolve_language(text, language_code, self.saved_language(chat_id))

    # ---------- notificação interna (H-5) ----------

    def _notify(self, text: str) -> bool:
        """Notificação interna ao Jonathan. Devolve True/False pra
        entrega verificada (25/12/2026): quem chama com retry precisa
        saber se a entrega falhou. Uma notify_fn que devolve None
        (legado) conta como entregue — só False explícito ou exceção
        contam como falha."""
        if self._notify_fn is not None:
            return self._notify_fn(text) is not False
        return self.telegram.send_message(self.cfg.jonathan_chat_id, text) is not False

    def _forward_proof_media(self, file_id: str, kind: str, caption: str) -> bool:
        """Encaminha o comprovante do sinal (foto/documento) ao
        Jonathan no Telegram, com a legenda do alerta. False/exceção
        = canal falhou (o alerta registra — nunca silencioso)."""
        if kind == "document":
            return self.telegram.send_document(self.cfg.jonathan_chat_id, file_id, caption) is not False
        return self.telegram.send_photo(self.cfg.jonathan_chat_id, file_id, caption) is not False

    def pending_alerts(self) -> list[dict]:
        """Método 3 da estratégia de entrega (25/12/2026): alertas de
        agendamento pendentes (48h) pra seção "alertas" do /healthz —
        a vigia do Muse consome e despacha WhatsApp/e-mail/Agenda
        Mensal com deduplicação por id."""
        outbox = getattr(self, "alert_outbox", None)
        if outbox is None:
            return []
        return outbox.snapshot()

    def _alert(self, category: str, chat_id: int, client_text: str, action_note: str = "") -> None:
        alert = build_alert(self.org.display_name, category, chat_id, client_text, action_note)
        safe_notify(self._notify, alert)

    # ---------- núcleo testável (sem rede) ----------

    # ---------- grupo ≠ agendamento (25/12/2026) ----------

    _GROUP_CHAT_TYPES = ("group", "supergroup")

    def _is_group(self, chat_type: str | None) -> bool:
        return (chat_type or "private") in self._GROUP_CHAT_TYPES

    def _group_booking_refusal(self) -> OutgoingMessage:
        """Em grupo, o bot NÃO coleta nome/telefone nem roda o fluxo:
        responde com o botão pro chat privado do bot. (O teste do
        Jonathan de 25/12/2026 rodou o fluxo DENTRO do grupo público
        Los Hombres, expondo os dados pros membros.)"""
        return OutgoingMessage(
            "Agendamento é só no atendimento privado, pra proteger seus dados 💬\n"
            "Toque no botão abaixo pra abrir o chat privado comigo e a gente agenda por lá:",
            reply_markup=group_private_keyboard(),
        )

    def reply_media(self, chat_id: int, kind: str, language_code: str | None = None) -> str:
        """Resposta para mensagem sem texto (foto, áudio, vídeo etc.),
        no idioma salvo/do Telegram do usuário."""
        return self.handle_media(chat_id, kind, language_code=language_code).text

    def handle_media(
        self,
        chat_id: int,
        kind: str,
        file_id: str | None = None,
        chat_type: str = "private",
        language_code: str | None = None,
    ) -> OutgoingMessage:
        """Mídia recebida. No privado, com o fluxo na etapa do
        comprovante, a mídia é do FLUXO (comprovante do sinal) —
        foto/documento avança a etapa; outra mídia ganha o tratamento
        padrão + a etapa reapresentada. Fora disso (e sempre em
        grupo), vale o tratamento padrão de mídia (P0-1)."""
        language = self._resolve_language(chat_id, "", language_code)
        if (
            not self._is_group(chat_type)
            and self.booking is not None
            and self.booking.in_flow(self.org.org_id, chat_id)
        ):
            reply = self.booking.handle_media(self.org.org_id, chat_id, kind, file_id)
            if reply is not None:
                log.info("rota=flow:comprovante org=%s chat=%s", self.org.org_id, chat_id)
                return OutgoingMessage(reply.text, reply_markup=reply.reply_markup)
            reprompt = self.booking.current_prompt(self.org.org_id, chat_id)
            base = _media_reply(self.org, kind, language)
            if reprompt is not None:
                return OutgoingMessage(
                    f"{base}\n\nContinuando seu agendamento: {reprompt.text}",
                    reply_markup=reprompt.reply_markup,
                )
            return OutgoingMessage(base)
        return OutgoingMessage(_media_reply(self.org, kind, language))

    def reply(self, chat_id: int, text: str, language_code: str | None = None) -> str:
        """Decide a resposta para uma mensagem de texto (só o texto)."""
        return self.reply_full(chat_id, text, language_code).text

    # ---------- parcerias: log de eventos + digest diário ----------

    _PARC_FRENTE_POR_REASON = {
        "faq_parcerias_contratar": "A", "faq_parcerias_formatos": "A",
        "faq_parcerias_permuta": "A", "faq_parcerias_escopo": "A",
        "faq_parcerias_cadastro": "B", "faq_parcerias_requisitos": "B",
        "faq_parcerias_status": "B",
    }

    def _parcerias_digest_check(self) -> None:
        """Melhorias 3/4 (24/12/2026): na primeira atividade do
        serviço (JTM) após as 20:00 de São Paulo, se houve eventos
        de parceria hoje, envia UMA mensagem consolidada ao
        Jonathan. O alerta imediato de cada evento CONTINUA — o
        digest é adicional, não substituto. Falha aqui nunca pode
        quebrar o atendimento."""
        if self.org.org_id != "jontattomasso":
            return
        try:
            parcerialog.maybe_send_digest(self.state, self._notify)
        except Exception:  # noqa: BLE001
            log.exception("digest de parcerias falhou (ignorado)")

    def _parcerias_log(
        self, chat_id: int, tipo: str, reason: str, language: str, text: str, rota: str
    ) -> None:
        """Melhoria 4 (24/12/2026): toda mensagem classificada como
        intenção de parceria (FAQ ou handoff) entra no log rotativo
        (últimos 200) pra mineração futura de grafias/intenções."""
        if self.org.org_id != "jontattomasso":
            return
        frente = self._PARC_FRENTE_POR_REASON.get(reason, "")
        if reason == "parceria_comercial":
            frente = "A"
        parcerialog.record_event(
            self.state,
            org_id=self.org.org_id, chat_id=chat_id, tipo=tipo,
            frente=frente, idioma=language, rota=rota, texto=text,
        )

    def reply_full(
        self,
        chat_id: int,
        text: str,
        language_code: str | None = None,
        chat_type: str = "private",
    ) -> OutgoingMessage:
        """Decide a resposta completa (texto + teclado/efeitos, se houver)."""
        self._parcerias_digest_check()
        text = (text or "").strip()
        # GRUPO ≠ AGENDAMENTO (25/12/2026): em grupo/supergroup o fluxo
        # de reserva NÃO roda — nem inicia, nem continua (nome e
        # telefone ficariam expostos pros membros). Fluxo aberto em
        # grupo é encerrado sem registrar nada; intenção de agendar
        # recebe o botão pro chat privado. O restante do atendimento
        # em grupo (FAQ, informações) segue normal.
        if (
            self._is_group(chat_type)
            and self.org.org_id == "los_hombres"
            and self.booking is not None
        ):
            if self.booking.in_flow(self.org.org_id, chat_id):
                self.booking.cancel_flow(self.org.org_id, chat_id)
                log.info("rota=grupo-recusa org=%s chat=%s (fluxo encerrado)", self.org.org_id, chat_id)
                return self._group_booking_refusal()
            if _BOOKING_START_RE.search(text):
                log.info("rota=grupo-recusa org=%s chat=%s (início de fluxo)", self.org.org_id, chat_id)
                return self._group_booking_refusal()
        if text.startswith("/"):
            # Comando (/start, /idioma, /help...) cancela a busca de
            # idioma pendente: a próxima mensagem volta a ser conversa.
            self._clear_lang_search_pending(chat_id)
        saved = self.saved_language(chat_id)
        language = resolve_language(text, language_code, saved)
        # Seletor 1x (regra do Jonathan, 22/12/2026): a primeira vez
        # que a conversa resolve pra idioma ≠ pt-BR e esse idioma não
        # é o salvo do usuário, a resposta sai NO IDIOMA RESOLVIDO com
        # o teclado do seletor junto — uma única vez (flag no state).
        # Dispara pelo texto confiante OU pelo language_code,
        # independente um do outro; se o salvo já é exatamente esse
        # idioma, não anexa. pt-BR nunca recebe.
        pending_selector = (
            language != "pt-BR"
            and saved != language
            and not self._selector_shown(chat_id)
        )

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
            self._mark_selector_shown(chat_id)
            return OutgoingMessage(SELECTOR_PROMPT, reply_markup=build_keyboard(0))
        if text.startswith("/idioma") or text.startswith("/language"):
            self._mark_selector_shown(chat_id)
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

        # Busca de idioma pendente (botão 🔎 do seletor): a mensagem é
        # o nome do idioma e é tratada ANTES do pipeline normal —
        # EXCETO dentro do fluxo de reserva, onde a busca NÃO pode
        # sequestrar a resposta da etapa.
        in_booking_flow = (
            self.booking is not None
            and self.booking.in_flow(self.org.org_id, chat_id)
        )
        in_parcerias_flow = (
            self.parcerias is not None
            and self.parcerias.in_flow(self.org.org_id, chat_id)
        )
        if not in_booking_flow and not in_parcerias_flow and self._lang_search_pending(chat_id):
            return self._lang_search_reply(chat_id, text, language)

        # Fluxo de reserva em andamento — modo HÍBRIDO (19/12/2026):
        # segurança interrompe como antes; resposta plausível da etapa é
        # do fluxo; pergunta/FAQ/handoff FORA da etapa é respondido pelo
        # pipeline normal SEM sair do fluxo, com a etapa atual (e seus
        # botões) reapresentada ao final. Estado do fluxo intacto.
        if self.booking is not None and self.booking.in_flow(self.org.org_id, chat_id):
            safety = route_faq(self.org, text, "pre", language)
            if safety is not None and safety.reason in _FLOW_SAFETY_REASONS:
                if safety.critical_category:
                    self._alert(safety.critical_category, chat_id, text, "Cliente estava no fluxo de reserva.")
                log.info("rota=faq org=%s chat=%s (segurança dentro do fluxo)", self.org.org_id, chat_id)
                return OutgoingMessage(safety.answer)
            step = self.booking.current_step(self.org.org_id, chat_id) or "?"
            if self.booking.is_plausible_answer(self.org.org_id, chat_id, text):
                flow_answer = self.booking.handle(self.org.org_id, chat_id, text)
                if flow_answer is not None:
                    log.info("rota=flow:%s org=%s chat=%s", step, self.org.org_id, chat_id)
                    return OutgoingMessage(
                        flow_answer.text, reply_markup=flow_answer.reply_markup
                    )
            elif self._escape_applies(text, language):
                out = self._answer_normal(chat_id, text, language, allow_booking_start=False)
                log.info("rota=escape org=%s chat=%s (etapa %s preservada)", self.org.org_id, chat_id, step)
                reprompt = self.booking.current_prompt(self.org.org_id, chat_id)
                if reprompt is not None and self.booking.in_flow(self.org.org_id, chat_id):
                    return OutgoingMessage(
                        f"{out.text}\n\nContinuando seu agendamento: {reprompt.text}",
                        reply_markup=reprompt.reply_markup or out.reply_markup,
                    )
                return out
            else:
                # Nem resposta plausível nem pergunta: quem responde é o
                # próprio fluxo (a mensagem de "não entendi" da etapa).
                flow_answer = self.booking.handle(self.org.org_id, chat_id, text)
                if flow_answer is not None:
                    log.info("rota=flow:%s org=%s chat=%s (não reconhecido)", step, self.org.org_id, chat_id)
                    return OutgoingMessage(
                        flow_answer.text, reply_markup=flow_answer.reply_markup
                    )

        # Fluxo de QUALIFICAÇÃO DE PARCERIAS em andamento (Melhoria 1,
        # 24/12/2026) — mesmo desenho híbrido do booking: segurança
        # interrompe; resposta plausível é da etapa; pergunta fora da
        # etapa (inclusive valor/proposta, que NUNCA é resposta de
        # etapa) vai pro pipeline normal e a etapa é reapresentada.
        if self.parcerias is not None and self.parcerias.in_flow(self.org.org_id, chat_id):
            safety = route_faq(self.org, text, "pre", language)
            if safety is not None and safety.reason in _FLOW_SAFETY_REASONS:
                if safety.critical_category:
                    self._alert(safety.critical_category, chat_id, text, "Cliente estava na qualificação de parceria.")
                log.info("rota=faq org=%s chat=%s (segurança dentro da qualificação)", self.org.org_id, chat_id)
                return OutgoingMessage(safety.answer)
            step = self.parcerias.current_step(self.org.org_id, chat_id) or "?"
            if self.parcerias.is_plausible_answer(self.org.org_id, chat_id, text):
                flow_answer = self.parcerias.handle(self.org.org_id, chat_id, text)
                if flow_answer is not None:
                    log.info("rota=parc:%s org=%s chat=%s", step, self.org.org_id, chat_id)
                    return OutgoingMessage(
                        flow_answer.text, reply_markup=flow_answer.reply_markup
                    )
            elif self._escape_applies(text, language):
                out = self._answer_normal(chat_id, text, language, allow_booking_start=False)
                log.info("rota=escape-parc org=%s chat=%s (etapa %s preservada)", self.org.org_id, chat_id, step)
                reprompt = self.parcerias.current_prompt(self.org.org_id, chat_id)
                if reprompt is not None and self.parcerias.in_flow(self.org.org_id, chat_id):
                    return OutgoingMessage(
                        f"{out.text}\n\nContinuando sua qualificação de parceria: {reprompt.text}",
                        reply_markup=reprompt.reply_markup or out.reply_markup,
                    )
                return out
            else:
                flow_answer = self.parcerias.handle(self.org.org_id, chat_id, text)
                if flow_answer is not None:
                    log.info("rota=parc:%s org=%s chat=%s (não reconhecido)", step, self.org.org_id, chat_id)
                    return OutgoingMessage(
                        flow_answer.text, reply_markup=flow_answer.reply_markup
                    )

        out = self._answer_normal(chat_id, text, language)
        if pending_selector:
            # Primeira mensagem em outro idioma: anexa o seletor à
            # resposta (que já saiu no idioma resolvido). Sem salvo, o
            # idioma resolvido vira preferência provisória; COM salvo
            # diferente, o salvo NÃO é sobrescrito — a fala mandou na
            # resposta, não na preferência. Dentro do fluxo de reserva
            # o seletor NÃO é anexado (não rouba os botões da etapa) e
            # a flag fica pendente pra próxima mensagem fora do fluxo.
            if saved is None:
                # Anti-envenenamento (mega-bateria 22/12/2026, BUG 3):
                # detecção por TEXTO com margem fina (≤1 marcador
                # sobre o 2º colocado — o empate técnico ms × id) NÃO
                # fixa a provisória: a resposta sai no vencedor e o
                # seletor acompanha, mas a próxima mensagem ainda
                # pode corrigir o rumo. Margem None = idioma veio do
                # language_code (sem detecção de texto) → salva como
                # sempre; escrita decisiva vale margem 99 → salva.
                margin = detect_language_margin(text)
                if margin is None or margin > 1:
                    self._save_language(chat_id, language)
                else:
                    log.info(
                        "rota=seletor-1x org=%s chat=%s (provisório NÃO fixado: margem %d)",
                        self.org.org_id, chat_id, margin,
                    )
            self._mark_selector_shown(chat_id)
            log.info(
                "rota=seletor-1x org=%s chat=%s (provisório: %s)",
                self.org.org_id, chat_id, language,
            )
            return OutgoingMessage(
                out.text, reply_markup=build_keyboard(0), html_text=out.html_text
            )
        return out

    # ---------- escape híbrido ----------

    def _escape_applies(self, text: str, language: str) -> bool:
        """A mensagem (fora do fluxo) merece o pipeline normal? FAQ que
        casa, handoff que casa ou pergunta reconhecível."""
        if route_faq(self.org, text, "pre", language) is not None:
            return True
        if route_handoff(self.org, text) is not None:
            return True
        if route_faq(self.org, text, "post", language) is not None:
            return True
        return _is_question(text)

    # ---------- pipeline normal (fora do fluxo / escape) ----------

    def _answer_normal(
        self, chat_id: int, text: str, language: str, allow_booking_start: bool = True
    ) -> OutgoingMessage:
        """FAQ pré → handoff → início de reserva → FAQ pós → agenda → IA.

        allow_booking_start=False no escape híbrido: a pergunta livre de
        quem JÁ está no fluxo nunca reinicia/clobbera o fluxo dele.
        """
        # FAQ de segurança/informativa antes do handoff (P0-2/3/4, H-4).
        faq_pre = route_faq(self.org, text, "pre", language)
        if faq_pre is not None:
            if faq_pre.critical_category:
                self._alert(faq_pre.critical_category, chat_id, text)
            if faq_pre.reason == "faq_parcerias" or faq_pre.reason.startswith("faq_parcerias_"):
                self._parcerias_log(chat_id, "faq", faq_pre.reason, language, text, "faq_pre")
            log.info("rota=faq org=%s chat=%s", self.org.org_id, chat_id)
            return OutgoingMessage(
                faq_pre.answer,
                reply_markup=faq_keyboard(self.org, faq_pre.reason, text, language),
            )

        handoff = route_handoff(self.org, text)
        if handoff is not None:
            if handoff.critical:
                self._alert(handoff.category, chat_id, text, "Cliente encaminhado ao canal oficial.")
            elif handoff.notify_category:
                # Handoff com aviso interno não crítico (ex.: parceria
                # comercial — Jonathan acompanha sem ser emergência).
                self._alert(handoff.notify_category, chat_id, text, "Cliente encaminhado à equipe responsável.")
            if handoff.reason == "parceria_comercial":
                self._parcerias_log(chat_id, "handoff", handoff.reason, language, text, "handoff")
            log.info("rota=handoff org=%s chat=%s", self.org.org_id, chat_id)
            return OutgoingMessage(
                self._handoff_reply(handoff, language),
                reply_markup=handoff_keyboard(self.org, handoff, language),
            )

        # Início do fluxo de reserva (Fase C; inativo sem flag/adaptador).
        if allow_booking_start and self.booking is not None and _BOOKING_START_RE.search(text):
            started = self.booking.start(self.org.org_id, chat_id, text)
            log.info("rota=flow:start org=%s chat=%s", self.org.org_id, chat_id)
            return OutgoingMessage(started.text, reply_markup=started.reply_markup)

        # FAQ geral (H-6).
        faq_post = route_faq(self.org, text, "post", language)
        if faq_post is not None:
            if faq_post.critical_category:
                self._alert(faq_post.critical_category, chat_id, text)
            if faq_post.reason == "faq_parcerias" or faq_post.reason.startswith("faq_parcerias_"):
                self._parcerias_log(chat_id, "faq", faq_post.reason, language, text, "faq_post")
            log.info("rota=faq org=%s chat=%s", self.org.org_id, chat_id)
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
                    log.info("rota=agenda org=%s chat=%s", self.org.org_id, chat_id)
                    return OutgoingMessage(
                        agenda_reply, reply_markup=agenda_keyboard(language)
                    )
                # Pergunta de horário SEM unidade: horários reais de
                # hoje das duas unidades (nunca links soltos).
                today_reply = self._agenda_today_reply(text, language)
                if today_reply is not None:
                    log.info("rota=agenda org=%s chat=%s (hoje, sem unidade)", self.org.org_id, chat_id)
                    return today_reply
            else:
                # FRENTE 2: com a agenda DESLIGADA o bot não pode fingir
                # que consultou o calendário (as "sugestões" da semana
                # padrão pareciam disponibilidade real). Pergunta de
                # horário/vaga com unidade → horários de funcionamento +
                # botão pro agendador oficial.
                agenda_off = self._agenda_off_reply(text, language)
                if agenda_off is not None:
                    log.info("rota=agenda org=%s chat=%s (desligada)", self.org.org_id, chat_id)
                    return agenda_off

        history = self._history.setdefault(chat_id, [])
        messages = (
            [{"role": "system", "content": build_system_prompt(self.org, language)}]
            + history[-self.cfg.history_limit:]
            + [{"role": "user", "content": text}]
        )
        try:
            answer = self.ai.chat(messages)
        except Exception as exc:  # noqa: BLE001 — IA fora do ar nunca pode virar silêncio pro cliente
            # Registra a falha com a classe do erro no rastreador de
            # saúde (exposto no /healthz). O alerta ao Jonathan é SÓ do
            # vigia externo, pelo WhatsApp — NENHUMA mensagem sobre IA,
            # instabilidade ou erro sai deste serviço pra nenhum chat:
            # o cliente nunca pode perceber problema de IA (correção de
            # 21/12/2026, incidente do print das 23:34).
            error_class = classify_ai_error(exc)
            self.ai_health.record_failure(error_class, now_sp())
            log.exception(
                "Falha na IA de %s (classe %s); respondendo fallback",
                self.org.org_id, error_class,
            )
            log.info("rota=ia org=%s chat=%s (fallback)", self.org.org_id, chat_id)
            # Fase 2: o fallback carrega o MENU DE CONTINGÊNCIA — o
            # cliente se resolve no padronizado mesmo sem IA.
            if self.org.org_id == "los_hombres":
                return OutgoingMessage(
                    t(
                        "ai_fallback_lh", language,
                        label=self.org.handoff_human_label, url=self.org.handoff_human_url,
                    ),
                    reply_markup=contingency_keyboard(self.org, language),
                )
            return OutgoingMessage(
                t("ai_fallback_jtm", language),
                reply_markup=contingency_keyboard(self.org, language),
            )
        # Sucesso: só atualiza o rastreador de saúde — a restauração é
        # avisada pelo vigia externo (WhatsApp); daqui, nada é enviado.
        self.ai_health.record_success(now_sp())
        history.extend(
            [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
        )
        del history[: -self.cfg.history_limit * 2]
        log.info("rota=ia org=%s chat=%s", self.org.org_id, chat_id)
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
        chat_type: str = "private",
    ) -> OutgoingMessage | None:
        """Callback dos botões inline: fluxo de reserva (bk:), menu de
        contingência (menu:), qualificação de parcerias (parc:) e
        seletor de idioma (lang:)."""
        self._parcerias_digest_check()
        # GRUPO ≠ AGENDAMENTO (25/12/2026): botão do fluxo (bk:) ou o
        # [Agendar] do menu tocados NUM GRUPO não rodam o fluxo —
        # mesma recusa com botão pro privado dos textos.
        if (
            self._is_group(chat_type)
            and self.org.org_id == "los_hombres"
            and ((data or "").startswith("bk:") or (data or "") == "menu:agendar")
        ):
            if self.booking is not None and self.booking.in_flow(self.org.org_id, chat_id):
                self.booking.cancel_flow(self.org.org_id, chat_id)
            log.info("rota=grupo-recusa org=%s chat=%s (callback)", self.org.org_id, chat_id)
            refusal = self._group_booking_refusal()
            answer = (callback_query_id, "Agendamento é no chat privado 💬") if callback_query_id else None
            return OutgoingMessage(
                refusal.text, reply_markup=refusal.reply_markup, callback_answer=answer
            )
        if (data or "") != SEARCH_CALLBACK:
            # Qualquer callback cancela a busca de idioma pendente —
            # menos o próprio botão de busca, que a CRIA.
            self._clear_lang_search_pending(chat_id)
        if (data or "").startswith("menu:"):
            return self._menu_reply(chat_id, data, callback_query_id, language_code)
        if (data or "").startswith("parc:"):
            if self.parcerias is None:
                return None
            language = self._resolve_language(chat_id, "", language_code)
            reply = self.parcerias.handle_callback(self.org.org_id, chat_id, data, language)
            if reply is None:
                return None
            log.info("rota=parc:callback org=%s chat=%s", self.org.org_id, chat_id)
            answer = (callback_query_id, reply.callback_text) if callback_query_id else None
            return OutgoingMessage(
                reply.text, reply_markup=reply.reply_markup, callback_answer=answer
            )
        if (data or "").startswith("bk:"):
            if self.booking is None:
                return None
            reply = self.booking.handle_callback(self.org.org_id, chat_id, data)
            if reply is None:
                return None
            log.info("rota=flow:callback org=%s chat=%s", self.org.org_id, chat_id)
            answer = (callback_query_id, reply.callback_text) if callback_query_id else None
            return OutgoingMessage(
                reply.text, reply_markup=reply.reply_markup, callback_answer=answer
            )
        parsed = parse_callback(data or "")
        if parsed is None:
            return None
        # Qualquer toque no seletor conta como "já viu" (regra 22/12/2026).
        self._mark_selector_shown(chat_id)
        kind, value = parsed
        if kind == "search":
            # Botão 🔎: grava a pendência e pede o nome do idioma no
            # idioma resolvido atual do usuário, com exemplos.
            self._set_lang_search_pending(chat_id)
            language = self._resolve_language(chat_id, "", language_code)
            answer = (callback_query_id, None) if callback_query_id else None
            return OutgoingMessage(
                t("lang_search_ask", language), callback_answer=answer
            )
        if kind == "page":
            markup = build_keyboard(int(value))
            answer = (callback_query_id, None) if callback_query_id else None
            if message_id:
                return OutgoingMessage("", edit_markup=(chat_id, message_id, markup), callback_answer=answer)
            return OutgoingMessage(SELECTOR_PROMPT, reply_markup=markup, callback_answer=answer)
        # kind == "set": salva a preferência e segue o atendimento no idioma.
        code = value if value in LANGUAGE_NAMES else "pt-BR"
        chosen = t("lang_chosen", code, name=LANGUAGE_NAMES[code])
        return self._language_applied_reply(
            chat_id, code,
            callback_answer=(callback_query_id, chosen) if callback_query_id else None,
        )

    def _menu_reply(
        self,
        chat_id: int,
        data: str,
        callback_query_id: str = "",
        language_code: str | None = None,
    ) -> OutgoingMessage | None:
        """Botões do menu de contingência (Fase 2): respondem o conteúdo
        padronizado do item, sem IA. Item desconhecido → None (ignora)."""
        language = self._resolve_language(chat_id, "", language_code)
        item = data.split(":", 1)[1] if ":" in data else ""
        answer = (callback_query_id, None) if callback_query_id else None
        if self.org.org_id == "los_hombres":
            if item == "tecnicas":
                return OutgoingMessage(
                    t("faq_precos_lh", language),
                    reply_markup=faq_keyboard(self.org, "faq_precos", "", language),
                    callback_answer=answer,
                )
            if item == "endereco":
                return OutgoingMessage(
                    menu_answer(self.org, "endereco", language)
                    or t("faq_horarios_lh", language),
                    reply_markup=faq_keyboard(self.org, "faq_endereco", "", language),
                    callback_answer=answer,
                )
            if item == "agendar":
                if self.booking is not None:
                    started = self.booking.start(self.org.org_id, chat_id, "agendar")
                    log.info("rota=flow:start org=%s chat=%s (menu)", self.org.org_id, chat_id)
                    return OutgoingMessage(
                        started.text,
                        reply_markup=started.reply_markup,
                        callback_answer=answer,
                    )
                return OutgoingMessage(
                    t("faq_horarios_lh", language),
                    reply_markup=schedule_keyboard(language),
                    callback_answer=answer,
                )
            return None
        if item == "vip":
            return OutgoingMessage(
                menu_answer(self.org, "vip", language) or "",
                reply_markup=faq_keyboard(self.org, "faq_o_que_e_vip", "", language),
                callback_answer=answer,
            )
        return None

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

    # Texto aprovado pelo Jonathan para orçamento de tatuagem (modelo
    # oficial de atendimento, pt-BR).
    _TATTOO_REPLY_PT = (
        "Oie, querido! Os orçamentos são feitos exclusivamente pelo WhatsApp "
        "do estúdio. Lembrando que atendo a região de BH/MG. Chama só se for "
        "do seu interesse: (31) 99126-6270"
    )

    def _handoff_reply(self, handoff: Handoff, language: str = "pt-BR") -> str:
        if (
            handoff.reason == "orcamento_tatuagem_so_pelo_whatsapp_do_estudio"
            and language == "pt-BR"
        ):
            return self._TATTOO_REPLY_PT
        if handoff.reason == "suporte_assinatura":
            return t(
                "handoff_support", language,
                label=handoff.target_label, url=handoff.target_url,
            )
        if handoff.reason == "parceria_comercial":
            return t("handoff_parcerias_jtm", language)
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
        try:
            events: list[CalendarEvent] = self.events_provider(now, now + timedelta(days=28))
        except Exception:  # noqa: BLE001 — agenda fora do ar: cai pro caminho de hoje/fallback
            log.exception("Falha ao ler a agenda nas sugestões de %s", self.org.org_id)
            return None
        suggestions = suggest_dates(events, unit, start=today_sp(), days_ahead=14, limit=5)
        return format_suggestions(suggestions, unit, language) + t(
            "agenda_close", language,
            label=self.org.handoff_human_label, url=self.org.handoff_human_url,
        )

    def _agenda_today_reply(self, text: str, language: str = "pt-BR") -> OutgoingMessage | None:
        """Pergunta de horário/vaga SEM unidade (agenda ligada): consulta
        a agenda real UMA vez e responde os horários livres de HOJE de
        Savassi e Betim (duração 60). Unidade sem nada hoje mostra o
        próximo dia com vaga (até 7 dias). Erro de leitura → horários de
        funcionamento + botão do agendador (nunca silêncio, nunca fingir
        que consultou)."""
        if any(rx.search(text) for rx in _UNIT_RE.values()):
            return None  # com unidade, quem responde é o _agenda_reply
        if not _BOOKING_RE.search(text):
            return None
        today = today_sp()
        now = now_sp()
        try:
            events = self.events_provider(now, now + timedelta(days=8))
        except Exception:  # noqa: BLE001
            log.exception("Falha ao ler a agenda (horários de hoje) em %s", self.org.org_id)
            return OutgoingMessage(
                t("faq_horarios_lh", language),
                reply_markup=schedule_keyboard(language),
            )
        lines = ["🗓 Horários livres na agenda:"]
        found = False
        for unit in ("Savassi", "Betim"):
            slots = generate_slots(
                events, unit=unit, duration_min=60, start=today, days_ahead=1, limit=5
            )
            when = "hoje"
            if not slots:
                for offset in range(1, 8):
                    day = today + timedelta(days=offset)
                    slots = generate_slots(
                        events, unit=unit, duration_min=60, start=day, days_ahead=1, limit=3
                    )
                    if slots:
                        when = f"{WEEKDAY_PT[day.weekday()]} {day.strftime('%d/%m')}"
                        break
            if slots:
                found = True
                times = ", ".join(s.start.strftime("%H:%M") for s in slots)
                lines.append(f"• {unit} — {when}: {times}")
        if not found:
            return OutgoingMessage(
                "Não encontrei horário livre nas duas unidades nos próximos 7 dias. "
                "Chama o estúdio no WhatsApp que eles veem uma alternativa: "
                "https://wa.me/5531983244713",
                reply_markup=agenda_keyboard(language),
            )
        lines.append(
            "\nQuer agendar? Me diz a técnica e a unidade que eu já abro seu "
            "pedido por aqui — ou agenda direto pelo botão abaixo."
        )
        return OutgoingMessage("\n".join(lines), reply_markup=agenda_keyboard(language))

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
                            chat_type=cchat.get("type") or "private",
                        )
                        if out is not None:
                            self.deliver(cchat["id"], out)
                        continue
                    msg = update.get("message") or {}
                    chat = msg.get("chat") or {}
                    if "id" not in chat:
                        continue
                    language_code = (msg.get("from") or {}).get("language_code")
                    chat_type = chat.get("type") or "private"
                    if "text" in msg:
                        self.deliver(
                            chat["id"],
                            self.reply_full(
                                chat["id"], msg["text"], language_code, chat_type=chat_type
                            ),
                        )
                    elif media_kind(msg) is not None:
                        # file_id da mídia (maior foto / documento):
                        # é o que permite o comprovante do sinal chegar
                        # ao fluxo e ser encaminhado ao Jonathan.
                        file_id = None
                        photos = msg.get("photo") or []
                        if photos:
                            file_id = (photos[-1] or {}).get("file_id")
                        document = msg.get("document") or {}
                        if document.get("file_id"):
                            file_id = document["file_id"]
                        self.deliver(
                            chat["id"],
                            self.handle_media(
                                chat["id"],
                                media_kind(msg) or "",
                                file_id=file_id,
                                chat_type=chat_type,
                                language_code=language_code,
                            ),
                        )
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
