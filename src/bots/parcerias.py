"""Qualificação guiada de Parcerias JG por botões (Melhoria 1 —
relatório de Parcerias, 24/12/2026).

Mini-fluxo determinístico no bot Jontattomasso, no MESMO estilo do
booking.py (máquina de estados no ConversationStateStore, escape
híbrido, [❌ Cancelar] em toda etapa, botão de etapa antiga
reapresenta a atual). Funciona SEM IA: quem responde é o service.py,
que decide (is_plausible_answer) o que é resposta da etapa e o que é
pergunta livre — pergunta livre vai pro pipeline normal e a etapa é
reapresentada ao final, com o estado intacto.

Início: pelos botões da resposta de Parcerias (faq_keyboard) —
passo 0 é a escolha da frente:
  [📣 Sou marca/empresa]  → callback parc:start:marca
  [📝 Sou canal/influencer] → callback parc:start:canal

FRENTE A (marca — ME CONTRATE):
  1. o que quer divulgar (texto livre curto)
  2. objetivo principal (botões: vendas / alcance / lançamento / outro)
  3. prazo pretendido (botões: imediato / este mês / só pesquisando)
FRENTE B (canal — CADASTRE SEU CANAL):
  1. link do canal/perfil principal (texto)
  2. nicho/segmento (botões dos segmentos das marcas + outro→texto)
  3. tamanho da audiência (botões por faixa)
  4. tem tabela de preços? (botões sim/não)

Fim das duas frentes: RESUMO completo → notificação interna ao
Jonathan (lead completo, categoria "parceria") + registro no log de
parcerias (parcerialog, tipo "qualificacao") + confirmação ao
cliente. Na frente A, a confirmação indica o e-mail
agenciajontattomasso@gmail.com pra proposta formal; na frente B,
aponta o formulário oficial (o cadastro formal continua lá — o
fluxo é a qualificação rápida) e repete que cadastrar não garante
contratação.

REGRA DURA: o fluxo NUNCA pede nem aceita valor/orçamento. Texto
com valor/proposta no meio NÃO é resposta plausível de nenhuma
etapa (is_plausible_answer devolve False) — o escape híbrido
responde pelo pipeline normal (handoff de parceria) e o fluxo
continua de onde estava.

Idiomas: pt-BR completo; en/es com templates próprios de todas as
etapas; demais idiomas caem pro inglês (mesmo fallback dos rótulos
de buttons.py) — a resposta-mãe e o convite (botões) já são i18n.
"""
from __future__ import annotations

import logging
import re
from typing import Callable

from . import parcerialog
from .booking import BookingReply
from .handoff import _is_parceria_handoff
from .links import _norm
from .notify import safe_notify
from .state import ConversationStateStore

log = logging.getLogger(__name__)

FLOW_NAME = "parcerias_jtm"
FLOW_TIMEOUT_S = 30 * 60

EMAIL = "agenciajontattomasso@gmail.com"
FORM_URL = "https://jontattomasso.com/parcerias/cadastre-seu-canal/"
HUB_URL = "https://jontattomasso.com/parcerias/"

# ---------------------------------------------------------------- textos
# pt-BR completo; en/es traduzidos; outros idiomas → en (fallback).

_TEXTS: dict[str, dict[str, str]] = {
    "pt-BR": {
        "start": "Vamos lá! Você é marca/empresa querendo contratar o Jonathan como divulgador, ou canal/influencer querendo se cadastrar pra divulgar as marcas dele?",
        "cancel": "Tudo bem, cancelei a qualificação por aqui — nada foi registrado neste fluxo. Se mudar de ideia, é só tocar de novo num dos botões de parceria ou ver a página oficial: https://jontattomasso.com/parcerias/",
        "marca_produto": "Perfeito! Você é marca/empresa. 🏷️\n\nO que você quer divulgar? Me conta em uma frase (produto, serviço ou a marca):",
        "marca_objetivo": "E qual é o objetivo principal dessa divulgação?",
        "marca_prazo": "Qual o prazo que você tem em mente?",
        "marca_done": (
            "Recebido! ✅ Sua qualificação foi registrada e a equipe da JG Multisserviços já foi avisada.\n\n"
            "Pra completar, manda sua proposta pro e-mail agenciajontattomasso@gmail.com — é por lá que a equipe avalia e responde. "
            "Os valores são sempre SOB CONSULTA e tratados direto com a equipe, nunca por este bot.\n\n"
            "Resumo do que você me contou:\n• O que divulgar: {produto}\n• Objetivo: {objetivo}\n• Prazo: {prazo}"
        ),
        "canal_link": "Perfeito! Você é canal/influencer. 📣\n\nQual o link do seu canal ou perfil principal? (pode colar a URL ou o @)",
        "canal_nicho": "Qual o nicho/segmento do seu canal? Toque numa opção ou escreva o seu:",
        "canal_nicho_outro": "Qual é o nicho/segmento do seu canal? Escreve em poucas palavras:",
        "canal_audiencia": "Qual o tamanho da sua audiência hoje (seguidores/inscritos no canal principal)?",
        "canal_tabela": "Você tem tabela de preços dos seus formatos?",
        "canal_done": (
            "Recebido! ✅ Sua qualificação foi registrada e a equipe da JG Multisserviços já foi avisada.\n\n"
            "O cadastro formal é no formulário oficial: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — "
            "completa lá pra entrar no banco de canais da JG. Lembrando: cadastrar não garante contratação — "
            "a equipe analisa e chama quando surge uma campanha com encaixe pro seu perfil.\n\n"
            "Resumo do que você me contou:\n• Canal: {link}\n• Nicho: {nicho}\n• Audiência: {audiencia}\n• Tabela de preços: {tabela}"
        ),
        "obj_vendas": "🎯 Vendas",
        "obj_alcance": "📣 Alcance/divulgação",
        "obj_lancamento": "🚀 Lançamento",
        "obj_outro": "✏️ Outro",
        "prazo_imediato": "⚡ Imediato",
        "prazo_mes": "🗓 Este mês",
        "prazo_pesquisando": "🔎 Só pesquisando",
        "nicho_tatuagem": "🖋 Tatuagem (Tauroo)",
        "nicho_fotografia": "📸 Fotografia (Dionisio)",
        "nicho_massagem": "💆 Massagem (Los Hombres)",
        "nicho_conteudo": "🔞 Conteúdo (Jontattomasso)",
        "nicho_digitais": "💻 Produtos digitais",
        "nicho_outro": "✏️ Outro",
        "aud_ate10k": "Até 10 mil",
        "aud_10a100k": "10–100 mil",
        "aud_100ka1m": "100 mil–1 mi",
        "aud_mais1m": "+1 mi",
        "tab_sim": "✅ Sim, tenho tabela",
        "tab_nao": "❌ Não tenho",
        "cancel_btn": "❌ Cancelar",
        "sim": "sim",
        "nao": "não",
    },
    "en": {
        "start": "Let's go! Are you a brand/company looking to hire Jonathan as a promoter, or a channel/creator looking to register to promote his brands?",
        "cancel": "No problem, I cancelled the qualification here — nothing was registered in this flow. If you change your mind, just tap one of the partnership buttons again or see the official page: https://jontattomasso.com/parcerias/",
        "marca_produto": "Great! You're a brand/company. 🏷️\n\nWhat do you want to promote? Tell me in one sentence (product, service or the brand):",
        "marca_objetivo": "And what is the main goal of this promotion?",
        "marca_prazo": "What timeframe do you have in mind?",
        "marca_done": (
            "Received! ✅ Your qualification was registered and the JG Multisserviços team has been notified.\n\n"
            "To complete it, send your proposal to agenciajontattomasso@gmail.com — that's where the team reviews and replies. "
            "Rates are always ON REQUEST (sob consulta) and handled directly with the team, never by this bot.\n\n"
            "Summary of what you told me:\n• What to promote: {produto}\n• Goal: {objetivo}\n• Timeframe: {prazo}"
        ),
        "canal_link": "Great! You're a channel/creator. 📣\n\nWhat's the link to your main channel or profile? (paste the URL or your @handle)",
        "canal_nicho": "What's your channel's niche/segment? Tap an option or type your own:",
        "canal_nicho_outro": "What's your channel's niche/segment? Write it in a few words:",
        "canal_audiencia": "How big is your audience today (followers/subscribers on your main channel)?",
        "canal_tabela": "Do you have a rate card for your formats?",
        "canal_done": (
            "Received! ✅ Your qualification was registered and the JG Multisserviços team has been notified.\n\n"
            "The formal registration is on the official form: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — "
            "complete it there to join JG's channel database. Remember: registering does not guarantee hiring — "
            "the team reviews sign-ups and reaches out when a campaign fits your profile.\n\n"
            "Summary of what you told me:\n• Channel: {link}\n• Niche: {nicho}\n• Audience: {audiencia}\n• Rate card: {tabela}"
        ),
        "obj_vendas": "🎯 Sales",
        "obj_alcance": "📣 Reach/promotion",
        "obj_lancamento": "🚀 Launch",
        "obj_outro": "✏️ Other",
        "prazo_imediato": "⚡ Right away",
        "prazo_mes": "🗓 This month",
        "prazo_pesquisando": "🔎 Just researching",
        "nicho_tatuagem": "🖋 Tattoo (Tauroo)",
        "nicho_fotografia": "📸 Photography (Dionisio)",
        "nicho_massagem": "💆 Massage (Los Hombres)",
        "nicho_conteudo": "🔞 Content (Jontattomasso)",
        "nicho_digitais": "💻 Digital products",
        "nicho_outro": "✏️ Other",
        "aud_ate10k": "Up to 10k",
        "aud_10a100k": "10–100k",
        "aud_100ka1m": "100k–1M",
        "aud_mais1m": "+1M",
        "tab_sim": "✅ Yes, I have one",
        "tab_nao": "❌ No, I don't",
        "cancel_btn": "❌ Cancel",
        "sim": "yes",
        "nao": "no",
    },
    "es": {
        "start": "¡Vamos! ¿Eres marca/empresa que quiere contratar a Jonathan como divulgador, o canal/influencer que quiere registrarse para divulgar sus marcas?",
        "cancel": "Sin problema, cancelé la calificación por aquí — no se registró nada en este flujo. Si cambias de idea, toca de nuevo uno de los botones de alianzas o mira la página oficial: https://jontattomasso.com/parcerias/",
        "marca_produto": "¡Perfecto! Eres marca/empresa. 🏷️\n\n¿Qué quieres divulgar? Cuéntame en una frase (producto, servicio o la marca):",
        "marca_objetivo": "¿Y cuál es el objetivo principal de esta divulgación?",
        "marca_prazo": "¿Qué plazo tienes en mente?",
        "marca_done": (
            "¡Recibido! ✅ Tu calificación fue registrada y el equipo de JG Multisserviços ya fue avisado.\n\n"
            "Para completar, envía tu propuesta al correo agenciajontattomasso@gmail.com — es por allí que el equipo evalúa y responde. "
            "Los valores son siempre SOB CONSULTA y se tratan directo con el equipo, nunca por este bot.\n\n"
            "Resumen de lo que me contaste:\n• Qué divulgar: {produto}\n• Objetivo: {objetivo}\n• Plazo: {prazo}"
        ),
        "canal_link": "¡Perfecto! Eres canal/influencer. 📣\n\n¿Cuál es el enlace de tu canal o perfil principal? (puedes pegar la URL o tu @)",
        "canal_nicho": "¿Cuál es el nicho/segmento de tu canal? Toca una opción o escribe el tuyo:",
        "canal_nicho_outro": "¿Cuál es el nicho/segmento de tu canal? Escríbelo en pocas palabras:",
        "canal_audiencia": "¿Qué tamaño tiene tu audiencia hoy (seguidores/suscriptores en el canal principal)?",
        "canal_tabela": "¿Tienes tabla de precios de tus formatos?",
        "canal_done": (
            "¡Recibido! ✅ Tu calificación fue registrada y el equipo de JG Multisserviços ya fue avisado.\n\n"
            "El registro formal es en el formulario oficial: https://jontattomasso.com/parcerias/cadastre-seu-canal/ — "
            "complétalo allí para entrar en el banco de canales de JG. Recuerda: registrarse no garantiza contratación — "
            "el equipo analiza y llama cuando surge una campaña con encaje para tu perfil.\n\n"
            "Resumen de lo que me contaste:\n• Canal: {link}\n• Nicho: {nicho}\n• Audiencia: {audiencia}\n• Tabla de precios: {tabela}"
        ),
        "obj_vendas": "🎯 Ventas",
        "obj_alcance": "📣 Alcance/divulgación",
        "obj_lancamento": "🚀 Lanzamiento",
        "obj_outro": "✏️ Otro",
        "prazo_imediato": "⚡ Inmediato",
        "prazo_mes": "🗓 Este mes",
        "prazo_pesquisando": "🔎 Solo investigando",
        "nicho_tatuagem": "🖋 Tatuaje (Tauroo)",
        "nicho_fotografia": "📸 Fotografía (Dionisio)",
        "nicho_massagem": "💆 Masaje (Los Hombres)",
        "nicho_conteudo": "🔞 Contenido (Jontattomasso)",
        "nicho_digitais": "💻 Productos digitales",
        "nicho_outro": "✏️ Otro",
        "aud_ate10k": "Hasta 10 mil",
        "aud_10a100k": "10–100 mil",
        "aud_100ka1m": "100 mil–1 mi",
        "aud_mais1m": "+1 mi",
        "tab_sim": "✅ Sí, tengo tabla",
        "tab_nao": "❌ No tengo",
        "cancel_btn": "❌ Cancelar",
        "sim": "sí",
        "nao": "no",
    },
}

_OBJETIVOS = ("vendas", "alcance", "lancamento", "outro")
_PRAZOS = ("imediato", "mes", "pesquisando")
_NICHOS = ("tatuagem", "fotografia", "massagem", "conteudo", "digitais", "outro")
_AUDIENCIAS = ("ate10k", "10a100k", "100ka1m", "mais1m")

_CANCEL_RE = re.compile(
    r"^\s*(cancelar|cancela|cancel|para|parar|sair|desistir)\s*[.!]?\s*$", re.IGNORECASE
)
_MONEY_RE = re.compile(
    r"R\$\s?\d|quanto\s+custa|qual\s+(o\s+)?valor|pre[çc]o\s+d|or[çc]amento\s+de",
    re.IGNORECASE,
)
_YES_RE = re.compile(r"^\s*(sim|s[íi]|yes|tenho|have|claro)\b", re.IGNORECASE)
_NO_RE = re.compile(r"^\s*(n[ãa]o|no|nunca|sem)\b", re.IGNORECASE)


def _txt(language: str, key: str) -> str:
    texts = _TEXTS.get(language) or _TEXTS["en"]
    return texts.get(key) or _TEXTS["pt-BR"][key]


def _kb(*rows: list[dict]) -> dict:
    return {"inline_keyboard": [row for row in rows if row]}


def _cancel_row(language: str) -> list[dict]:
    return [{"text": _txt(language, "cancel_btn"), "callback_data": "parc:cancel"}]


def _options_keyboard(language: str, prefix: str, values: tuple[str, ...], label_prefix: str) -> dict:
    rows = [
        [{"text": _txt(language, f"{label_prefix}_{v}"), "callback_data": f"parc:{prefix}:{v}"}]
        for v in values
    ]
    rows.append(_cancel_row(language))
    return _kb(*rows)


def _start_keyboard(language: str) -> dict:
    from .buttons import label

    return _kb(
        [
            {"text": label("parc_start_marca", language), "callback_data": "parc:start:marca"},
            {"text": label("parc_start_canal", language), "callback_data": "parc:start:canal"},
        ],
        _cancel_row(language),
    )


def _is_cancel(text: str) -> bool:
    return bool(_CANCEL_RE.match(text or "") or re.search(r"\bcancel", text or "", re.IGNORECASE))


def _has_money_or_proposal(text: str) -> bool:
    """Valor/proposta NUNCA é resposta de etapa: vai pro escape
    (handoff de parceria responde) e o fluxo continua."""
    return bool(_MONEY_RE.search(text or "") or _is_parceria_handoff(text or ""))


class ParceriasFlow:
    """Fluxo de qualificação de parcerias (só Jontattomasso)."""

    def __init__(
        self,
        store: ConversationStateStore,
        notify_fn: Callable[[str], None] | None = None,
        org_label: str = "Jontattomasso",
    ):
        self._store = store
        self._notify = notify_fn
        self._org_label = org_label

    # ---------- estado ----------

    def in_flow(self, org_id: str, chat_id: int) -> bool:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        return bool(state and state.get("flow") == FLOW_NAME)

    def current_step(self, org_id: str, chat_id: int) -> str | None:
        state = self._get(org_id, chat_id)
        return str(state.get("step", "escolha")) if state else None

    def _get(self, org_id: str, chat_id: int) -> dict | None:
        state = self._store.get(org_id, chat_id, max_age_s=FLOW_TIMEOUT_S)
        if not state or state.get("flow") != FLOW_NAME:
            return None
        return state

    def _save(self, org_id: str, chat_id: int, state: dict) -> None:
        state["flow"] = FLOW_NAME
        self._store.set(org_id, chat_id, state)

    @staticmethod
    def _lang(state: dict) -> str:
        return str(state.get("language") or "pt-BR")

    # ---------- prompts das etapas ----------

    def _prompt_for(self, state: dict) -> BookingReply:
        lang = self._lang(state)
        step = state.get("step", "escolha")
        if step == "escolha":
            return BookingReply(_txt(lang, "start"), reply_markup=_start_keyboard(lang))
        if step == "marca_produto":
            return BookingReply(_txt(lang, "marca_produto"), reply_markup=_kb(_cancel_row(lang)))
        if step == "marca_objetivo":
            return BookingReply(
                _txt(lang, "marca_objetivo"),
                reply_markup=_options_keyboard(lang, "obj", _OBJETIVOS, "obj"),
            )
        if step == "marca_prazo":
            return BookingReply(
                _txt(lang, "marca_prazo"),
                reply_markup=_options_keyboard(lang, "prazo", _PRAZOS, "prazo"),
            )
        if step == "canal_link":
            return BookingReply(_txt(lang, "canal_link"), reply_markup=_kb(_cancel_row(lang)))
        if step == "canal_nicho":
            return BookingReply(
                _txt(lang, "canal_nicho"),
                reply_markup=_options_keyboard(lang, "nicho", _NICHOS, "nicho"),
            )
        if step == "canal_nicho_outro":
            return BookingReply(_txt(lang, "canal_nicho_outro"), reply_markup=_kb(_cancel_row(lang)))
        if step == "canal_audiencia":
            return BookingReply(
                _txt(lang, "canal_audiencia"),
                reply_markup=_options_keyboard(lang, "aud", _AUDIENCIAS, "aud"),
            )
        if step == "canal_tabela":
            return BookingReply(
                _txt(lang, "canal_tabela"),
                reply_markup=_kb(
                    [
                        {"text": _txt(lang, "tab_sim"), "callback_data": "parc:tab:sim"},
                        {"text": _txt(lang, "tab_nao"), "callback_data": "parc:tab:nao"},
                    ],
                    _cancel_row(lang),
                ),
            )
        return BookingReply(_txt(lang, "start"), reply_markup=_start_keyboard(lang))

    def current_prompt(self, org_id: str, chat_id: int) -> BookingReply | None:
        """Re-renderiza a etapa atual (escape híbrido: reapresentar)."""
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        return self._prompt_for(state)

    # ---------- plausibilidade (escape híbrido) ----------

    def is_plausible_answer(self, org_id: str, chat_id: int, text: str) -> bool:
        """True se o texto parece resposta da etapa atual.

        Valor/proposta nunca é plausível (regra dura); pergunta
        (com "?") em etapa de texto também não — os dois vão pro
        escape e a etapa é reapresentada.
        """
        state = self._get(org_id, chat_id)
        if state is None:
            return False
        text = (text or "").strip()
        if not text:
            return False
        if _is_cancel(text):
            return True
        if _has_money_or_proposal(text):
            return False
        step = state.get("step", "escolha")
        words = text.split()
        if step == "escolha":
            return bool(re.search(r"marca|empresa|canal|influencer|brand|company|channel|creator", text, re.IGNORECASE))
        if step == "marca_produto":
            return "?" not in text and len(words) <= 20
        if step == "marca_objetivo":
            if re.search(r"venda|alcance|lan[çc]a|reach|sales|launch|venta|otro|outro|other", text, re.IGNORECASE):
                return True
            return "?" not in text and len(words) <= 6
        if step == "marca_prazo":
            if re.search(r"imediat|urgent|agora|hoje|m[êe]s|month|pesquis|estud|research|investig", text, re.IGNORECASE):
                return True
            return "?" not in text and len(words) <= 6
        if step == "canal_link":
            if re.search(r"https?://|www\.|\.com|\.br|t\.me|@[\w.]+", text):
                return True
            return "?" not in text and len(words) <= 6
        if step in ("canal_nicho", "canal_nicho_outro"):
            return "?" not in text and len(words) <= 8
        if step == "canal_audiencia":
            if re.search(r"\d|mil|milh|k\b|seguidor|inscrit|follower|subscriber|pequen|come[çc]ando", text, re.IGNORECASE):
                return True
            return "?" not in text and len(words) <= 5
        if step == "canal_tabela":
            return bool(_YES_RE.match(text) or _NO_RE.match(text)) or len(words) <= 3
        return False

    # ---------- entrada ----------

    def start(self, org_id: str, chat_id: int, language: str = "pt-BR", frente: str | None = None) -> BookingReply:
        """Começa o fluxo. frente="marca"/"canal" pula o passo 0."""
        state: dict = {"step": "escolha", "language": language}
        if frente in ("marca", "canal"):
            state["frente"] = frente
            state["step"] = "marca_produto" if frente == "marca" else "canal_link"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def handle(self, org_id: str, chat_id: int, text: str) -> BookingReply | None:
        """Processa texto de quem está no fluxo; None se não estiver."""
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        text = (text or "").strip()
        lang = self._lang(state)
        if _is_cancel(text):
            self._store.clear(org_id, chat_id)
            return BookingReply(_txt(lang, "cancel"))
        step = state.get("step", "escolha")
        handler = {
            "escolha": self._step_escolha,
            "marca_produto": self._step_marca_produto,
            "marca_objetivo": self._step_marca_objetivo,
            "marca_prazo": self._step_marca_prazo,
            "canal_link": self._step_canal_link,
            "canal_nicho": self._step_canal_nicho,
            "canal_nicho_outro": self._step_canal_nicho,
            "canal_audiencia": self._step_canal_audiencia,
            "canal_tabela": self._step_canal_tabela,
        }.get(step, self._step_escolha)
        return handler(org_id, chat_id, state, text)

    def handle_callback(self, org_id: str, chat_id: int, data: str, language: str = "pt-BR") -> BookingReply | None:
        """Callback 'parc:' — início (passo 0), opções e cancelar.

        parc:start:marca / parc:start:canal começam o fluxo mesmo
        fora dele (são os botões das respostas de parceria). Botão de
        etapa antiga reapresenta a etapa atual, como no booking.
        """
        if not (data or "").startswith("parc:"):
            return None
        if data in ("parc:start:marca", "parc:start:canal"):
            frente = data.rsplit(":", 1)[1]
            reply = self.start(org_id, chat_id, language, frente=frente)
            return BookingReply(
                reply.text, reply_markup=reply.reply_markup,
                callback_text="Vamos lá!" if language == "pt-BR" else None,
            )
        if data == "parc:start":
            return self.start(org_id, chat_id, language)
        state = self._get(org_id, chat_id)
        if state is None:
            return None
        lang = self._lang(state)
        if data == "parc:cancel":
            self._store.clear(org_id, chat_id)
            return BookingReply(_txt(lang, "cancel"), callback_text="Qualificação cancelada")
        step = state.get("step", "escolha")
        parts = data.split(":")

        if len(parts) == 3 and parts[1] == "obj" and parts[2] in _OBJETIVOS:
            if step != "marca_objetivo":
                return self._stale(org_id, chat_id)
            state["objetivo"] = _txt(lang, f"obj_{parts[2]}")
            state["step"] = "marca_prazo"
            self._save(org_id, chat_id, state)
            return self._with_callback(self._prompt_for(state), state["objetivo"])

        if len(parts) == 3 and parts[1] == "prazo" and parts[2] in _PRAZOS:
            if step != "marca_prazo":
                return self._stale(org_id, chat_id)
            state["prazo"] = _txt(lang, f"prazo_{parts[2]}")
            return self._finish_marca(org_id, chat_id, state)

        if len(parts) == 3 and parts[1] == "nicho" and parts[2] in _NICHOS:
            if step != "canal_nicho":
                return self._stale(org_id, chat_id)
            if parts[2] == "outro":
                state["step"] = "canal_nicho_outro"
                self._save(org_id, chat_id, state)
                return self._with_callback(self._prompt_for(state), "Outro nicho")
            state["nicho"] = _txt(lang, f"nicho_{parts[2]}")
            state["step"] = "canal_audiencia"
            self._save(org_id, chat_id, state)
            return self._with_callback(self._prompt_for(state), state["nicho"])

        if len(parts) == 3 and parts[1] == "aud" and parts[2] in _AUDIENCIAS:
            if step != "canal_audiencia":
                return self._stale(org_id, chat_id)
            state["audiencia"] = _txt(lang, f"aud_{parts[2]}")
            state["step"] = "canal_tabela"
            self._save(org_id, chat_id, state)
            return self._with_callback(self._prompt_for(state), state["audiencia"])

        if len(parts) == 3 and parts[1] == "tab" and parts[2] in ("sim", "nao"):
            if step != "canal_tabela":
                return self._stale(org_id, chat_id)
            state["tabela"] = _txt(lang, "sim" if parts[2] == "sim" else "nao")
            return self._finish_canal(org_id, chat_id, state)

        return self._stale(org_id, chat_id)

    @staticmethod
    def _with_callback(reply: BookingReply, callback_text: str) -> BookingReply:
        return BookingReply(reply.text, reply_markup=reply.reply_markup, callback_text=callback_text)

    def _stale(self, org_id: str, chat_id: int) -> BookingReply:
        prompt = self.current_prompt(org_id, chat_id)
        if prompt is None:
            return BookingReply("Esse botão era de uma etapa anterior.")
        return BookingReply(
            prompt.text, reply_markup=prompt.reply_markup,
            callback_text="Esse botão era de uma etapa anterior",
        )

    # ---------- etapas (texto) ----------

    def _step_escolha(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        norm = _norm(text)
        if re.search(r"canal|influencer|influenciador|criador|channel|creator", norm):
            state["frente"] = "canal"
            state["step"] = "canal_link"
        elif re.search(r"marca|empresa|brand|company|negocio|loja|produto", norm):
            state["frente"] = "marca"
            state["step"] = "marca_produto"
        else:
            self._save(org_id, chat_id, state)
            return self._prompt_for(state)
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_marca_produto(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        state["produto"] = text[:200]
        state["step"] = "marca_objetivo"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_marca_objetivo(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lang = self._lang(state)
        norm = _norm(text)
        if re.search(r"venda|vender|sales|venta", norm):
            state["objetivo"] = _txt(lang, "obj_vendas")
        elif re.search(r"alcance|reach|divulga|visibilidade|brand", norm):
            state["objetivo"] = _txt(lang, "obj_alcance")
        elif re.search(r"lanca|launch|estreia|lanzamiento", norm):
            state["objetivo"] = _txt(lang, "obj_lancamento")
        else:
            state["objetivo"] = text[:120]
        state["step"] = "marca_prazo"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_marca_prazo(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lang = self._lang(state)
        norm = _norm(text)
        if re.search(r"imediat|urgent|agora|hoje|asap|right away", norm):
            state["prazo"] = _txt(lang, "prazo_imediato")
        elif re.search(r"pesquis|estud|research|investig|pensando|curios", norm):
            state["prazo"] = _txt(lang, "prazo_pesquisando")
        elif re.search(r"mes|month|semana|week", norm):
            state["prazo"] = _txt(lang, "prazo_mes")
        else:
            state["prazo"] = text[:120]
        return self._finish_marca(org_id, chat_id, state)

    def _step_canal_link(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        state["link"] = text[:200]
        state["step"] = "canal_nicho"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_canal_nicho(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lang = self._lang(state)
        norm = _norm(text)
        mapped = None
        for key, rx in (
            ("tatuagem", r"tatua|tattoo"),
            ("fotografia", r"fotograf|photo"),
            ("massagem", r"massag|masaje|spa"),
            ("conteudo", r"conteudo|adult|conteúdo"),
            ("digitais", r"digital|curso|infoproduto|ebook"),
        ):
            if re.search(rx, norm):
                mapped = _txt(lang, f"nicho_{key}")
                break
        state["nicho"] = mapped or text[:120]
        state["step"] = "canal_audiencia"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_canal_audiencia(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lang = self._lang(state)
        norm = _norm(text)
        numbers = re.findall(r"\d+(?:[.,]\d+)?", norm)
        mapped = None
        if re.search(r"milhao|milhoes|millon|million|\b1m\b", norm):
            mapped = _txt(lang, "aud_mais1m")
        elif numbers:
            try:
                value = float(numbers[0].replace(".", "").replace(",", "."))
            except ValueError:
                value = 0
            if "mil" in norm or "k" in norm:
                if value >= 1000:
                    mapped = _txt(lang, "aud_mais1m")
                elif value >= 100:
                    mapped = _txt(lang, "aud_100ka1m")
                elif value >= 10:
                    mapped = _txt(lang, "aud_10a100k")
                else:
                    mapped = _txt(lang, "aud_ate10k")
            elif value >= 1_000_000:
                mapped = _txt(lang, "aud_mais1m")
            elif value >= 100_000:
                mapped = _txt(lang, "aud_100ka1m")
            elif value >= 10_000:
                mapped = _txt(lang, "aud_10a100k")
            else:
                mapped = _txt(lang, "aud_ate10k")
        state["audiencia"] = mapped or text[:120]
        state["step"] = "canal_tabela"
        self._save(org_id, chat_id, state)
        return self._prompt_for(state)

    def _step_canal_tabela(self, org_id: str, chat_id: int, state: dict, text: str) -> BookingReply:
        lang = self._lang(state)
        if _NO_RE.match(text):
            state["tabela"] = _txt(lang, "nao")
        elif _YES_RE.match(text):
            state["tabela"] = _txt(lang, "sim")
        else:
            self._save(org_id, chat_id, state)
            return self._prompt_for(state)
        return self._finish_canal(org_id, chat_id, state)

    # ---------- conclusão ----------

    def _finish_marca(self, org_id: str, chat_id: int, state: dict) -> BookingReply:
        lang = self._lang(state)
        summary = (
            "📣 Qualificação de parceria — MARCA (Me contrate)\n"
            f"• O que divulgar: {state.get('produto', '')}\n"
            f"• Objetivo: {state.get('objetivo', '')}\n"
            f"• Prazo: {state.get('prazo', '')}\n"
            f"• Chat de origem: {chat_id}\n"
            f"(Qualificação rápida pelo bot @JontattomassoIA_bot; a proposta formal é pelo e-mail {EMAIL}.)"
        )
        self._store.clear(org_id, chat_id)
        safe_notify(
            self._notify,
            f"🔔 [{self._org_label}] Nova qualificação de parceria (JG Multisserviços)\n{summary}",
        )
        parcerialog.record_event(
            self._store,
            org_id=org_id, chat_id=chat_id, tipo="qualificacao", frente="A",
            idioma=lang, rota="fluxo_qualificacao",
            resumo=f"O que divulgar: {state.get('produto', '')} · Objetivo: {state.get('objetivo', '')} · Prazo: {state.get('prazo', '')}",
        )
        return BookingReply(
            _txt(lang, "marca_done").format(
                produto=state.get("produto", ""),
                objetivo=state.get("objetivo", ""),
                prazo=state.get("prazo", ""),
            ),
            callback_text="Qualificação registrada ✅",
        )

    def _finish_canal(self, org_id: str, chat_id: int, state: dict) -> BookingReply:
        lang = self._lang(state)
        summary = (
            "📝 Qualificação de parceria — CANAL (Cadastre seu canal)\n"
            f"• Canal: {state.get('link', '')}\n"
            f"• Nicho: {state.get('nicho', '')}\n"
            f"• Audiência: {state.get('audiencia', '')}\n"
            f"• Tabela de preços: {state.get('tabela', '')}\n"
            f"• Chat de origem: {chat_id}\n"
            f"(Qualificação rápida pelo bot @JontattomassoIA_bot; o cadastro formal é no formulário {FORM_URL}.)"
        )
        self._store.clear(org_id, chat_id)
        safe_notify(
            self._notify,
            f"🔔 [{self._org_label}] Nova qualificação de parceria (JG Multisserviços)\n{summary}",
        )
        parcerialog.record_event(
            self._store,
            org_id=org_id, chat_id=chat_id, tipo="qualificacao", frente="B",
            idioma=lang, rota="fluxo_qualificacao",
            resumo=f"Canal: {state.get('link', '')} · Nicho: {state.get('nicho', '')} · Audiência: {state.get('audiencia', '')} · Tabela: {state.get('tabela', '')}",
        )
        return BookingReply(
            _txt(lang, "canal_done").format(
                link=state.get("link", ""),
                nicho=state.get("nicho", ""),
                audiencia=state.get("audiencia", ""),
                tabela=state.get("tabela", ""),
            ),
            callback_text="Qualificação registrada ✅",
        )
