"""Botões estilo app (FRENTE 2 — pedido do Jonathan, 18/12/2026).

Em vez de links soltos no texto, as mensagens-chave dos dois bots
ganham teclados inline com botões de URL:
- /start e boas-vindas: os destinos principais de cada organização;
- handoff: botão para o destino certo (WhatsApp LH / MadBot JTM /
  WhatsApp da tatuagem);
- FAQ: o link principal da resposta vira botão (agendador, tabela,
  técnica, formulário, MadBot, canal...);
- respostas da IA: se o texto cita um destino conhecido, o link
  principal vira botão abaixo da mensagem;
- agenda desligada: botão [📅 Ver horários e agendar] pro agendador.

Os rótulos ficam neste módulo (não no i18n) para não quebrar a trava
de completude dos templates × 30 idiomas: há rótulo em pt-BR, en,
es, fr, de, it e zh-CN; os demais idiomas caem para o inglês.
URLs são sempre os destinos oficiais já validados (knowledge/).
"""
from __future__ import annotations

import re

from .config import OrgConfig
from .handoff import Handoff
from .links import get_catalog

MADBOT_URL = "https://t.me/Jontattomasso_bot"
JTM_BOT_URL = "https://t.me/JontattomassoIA_bot"
PARCERIAS_URL = "https://jontattomasso.com/parcerias/"
PARC_CONTRATAR_URL = "https://jontattomasso.com/parcerias/me-contrate/"
PARC_CADASTRAR_URL = "https://jontattomasso.com/parcerias/cadastre-seu-canal/"
CANAL_JTM_URL = "https://t.me/jontattomassocanal1"
LH_BOT_URL = "https://t.me/LosHombresIA_bot"
YT_TAUROO_URL = "https://www.youtube.com/@TaurooTattoo"
IG_DIONISIO_URL = "https://www.instagram.com/dionisiofotografia"

_LABELS: dict[str, dict[str, str]] = {
    "book": {
        "pt-BR": "📅 Agendar", "en": "📅 Book now", "es": "📅 Reservar",
        "fr": "📅 Réserver", "de": "📅 Termin buchen", "it": "📅 Prenota",
        "zh-CN": "📅 预约",
    },
    "schedule": {
        "pt-BR": "📅 Ver horários e agendar", "en": "📅 See times & book",
        "es": "📅 Ver horarios y reservar", "fr": "📅 Voir les horaires et réserver",
        "de": "📅 Zeiten ansehen & buchen", "it": "📅 Vedi orari e prenota",
        "zh-CN": "📅 查看时间并预约",
    },
    "techniques": {
        "pt-BR": "💆 Técnicas e preços", "en": "💆 Techniques & prices",
        "es": "💆 Técnicas y precios", "fr": "💆 Techniques et tarifs",
        "de": "💆 Techniken & Preise", "it": "💆 Tecniche e prezzi",
        "zh-CN": "💆 项目与价格",
    },
    "table": {
        "pt-BR": "💆 Ver tabela completa", "en": "💆 Full price list",
        "es": "💆 Lista completa de precios", "fr": "💆 Tous les tarifs",
        "de": "💆 Komplette Preisliste", "it": "💆 Listino completo",
        "zh-CN": "💆 完整价目表",
    },
    "whatsapp": {
        "pt-BR": "📱 WhatsApp do estúdio", "en": "📱 Studio WhatsApp",
        "es": "📱 WhatsApp del estudio", "fr": "📱 WhatsApp du studio",
        "de": "📱 Studio-WhatsApp", "it": "📱 WhatsApp dello studio",
        "zh-CN": "📱 工作室 WhatsApp",
    },
    "site": {
        "pt-BR": "🌐 Site", "en": "🌐 Website", "es": "🌐 Sitio web",
        "fr": "🌐 Site web", "de": "🌐 Webseite", "it": "🌐 Sito web",
        "zh-CN": "🌐 网站",
    },
    "site_official": {
        "pt-BR": "🌐 Site oficial", "en": "🌐 Official site",
        "es": "🌐 Sitio oficial", "fr": "🌐 Site officiel",
        "de": "🌐 Offizielle Seite", "it": "🌐 Sito ufficiale",
        "zh-CN": "🌐 官方网站",
    },
    "form": {
        "pt-BR": "📝 Formulário de preferências", "en": "📝 Preferences form",
        "es": "📝 Formulario de preferencias", "fr": "📝 Formulaire de préférences",
        "de": "📝 Präferenzformular", "it": "📝 Modulo preferenze",
        "zh-CN": "📝 偏好表单",
    },
    "technique_book": {
        "pt-BR": "📅 Agendar essa técnica", "en": "📅 Book this technique",
        "es": "📅 Reservar esta técnica", "fr": "📅 Réserver cette technique",
        "de": "📅 Diese Technik buchen", "it": "📅 Prenota questa tecnica",
        "zh-CN": "📅 预约这个项目",
    },
    "quiz": {
        "pt-BR": "🎯 Fazer o teste", "en": "🎯 Take the quiz",
        "es": "🎯 Hacer el test", "fr": "🎯 Faire le test",
        "de": "🎯 Test machen", "it": "🎯 Fai il test", "zh-CN": "🎯 做测试",
    },
    "vip": {
        "pt-BR": "⭐ Assinar VIP", "en": "⭐ Join the VIP",
        "es": "⭐ Suscribirme al VIP", "fr": "⭐ Rejoindre le VIP",
        "de": "⭐ VIP beitreten", "it": "⭐ Abbonati al VIP", "zh-CN": "⭐ 订阅 VIP",
    },
    "sales_bot": {
        "pt-BR": "⭐ Bot de vendas", "en": "⭐ Sales bot",
        "es": "⭐ Bot de ventas", "fr": "⭐ Bot de vente",
        "de": "⭐ Verkaufsbot", "it": "⭐ Bot di vendita", "zh-CN": "⭐ 销售机器人",
    },
    "channel": {
        "pt-BR": "📣 Canal gratuito", "en": "📣 Free channel",
        "es": "📣 Canal gratuito", "fr": "📣 Chaîne gratuite",
        "de": "📣 Kostenloser Kanal", "it": "📣 Canale gratuito",
        "zh-CN": "📣 免费频道",
    },
    "youtube": {"pt-BR": "▶️ YouTube", "en": "▶️ YouTube"},
    "instagram": {"pt-BR": "📸 Instagram", "en": "📸 Instagram"},
    "lh_bot": {
        "pt-BR": "💆 Bot Los Hombres", "en": "💆 Los Hombres bot",
        "es": "💆 Bot Los Hombres", "fr": "💆 Bot Los Hombres",
        "de": "💆 Los Hombres Bot", "it": "💆 Bot Los Hombres",
        "zh-CN": "💆 Los Hombres 机器人",
    },
    "address_hours": {
        "pt-BR": "📍 Endereço e horários", "en": "📍 Address & hours",
        "es": "📍 Dirección y horarios", "fr": "📍 Adresse et horaires",
        "de": "📍 Adresse & Öffnungszeiten", "it": "📍 Indirizzo e orari",
        "zh-CN": "📍 地址与营业时间",
    },
    # Parcerias JG (23/12/2026): as duas frentes + hub.
    "parc_contratar": {
        "pt-BR": "📣 Quero contratar o Jonathan", "en": "📣 Hire Jonathan",
        "es": "📣 Quiero contratar a Jonathan", "fr": "📣 Engager Jonathan",
        "de": "📣 Jonathan buchen", "it": "📣 Ingaggia Jonathan",
        "zh-CN": "📣 聘请 Jonathan",
    },
    "parc_cadastrar": {
        "pt-BR": "📝 Cadastrar meu canal", "en": "📝 Register my channel",
        "es": "📝 Registrar mi canal", "fr": "📝 Inscrire ma chaîne",
        "de": "📝 Meinen Kanal registrieren", "it": "📝 Registra il mio canale",
        "zh-CN": "📝 注册我的频道",
    },
    "parc_pagina": {
        "pt-BR": "🌐 Página de Parcerias", "en": "🌐 Partnerships page",
        "es": "🌐 Página de Alianzas", "fr": "🌐 Page Partenariats",
        "de": "🌐 Partnerschaftsseite", "it": "🌐 Pagina Partnership",
        "zh-CN": "🌐 合作页面",
    },
    # Qualificação guiada de parcerias (Melhoria 1, 24/12/2026):
    # rótulos dos botões de callback parc:start:* (passo 0 do fluxo).
    "parc_start_marca": {
        "pt-BR": "📣 Sou marca/empresa", "en": "📣 I'm a brand/company",
        "es": "📣 Soy marca/empresa", "fr": "📣 Je suis une marque",
        "de": "📣 Ich bin eine Marke/Firma", "it": "📣 Sono un brand/azienda",
        "zh-CN": "📣 我是品牌/公司",
    },
    "parc_start_canal": {
        "pt-BR": "📝 Sou canal/influencer", "en": "📝 I'm a channel/creator",
        "es": "📝 Soy canal/influencer", "fr": "📝 Je suis une chaîne/créateur",
        "de": "📝 Ich bin Kanal/Creator", "it": "📝 Sono un canale/creator",
        "zh-CN": "📝 我是频道/创作者",
    },
    "jtm_bot": {
        "pt-BR": "📣 Bot de Parcerias (Jontattomasso)", "en": "📣 Partnerships bot (Jontattomasso)",
        "es": "📣 Bot de Alianzas (Jontattomasso)", "fr": "📣 Bot Partenariats (Jontattomasso)",
        "de": "📣 Partnerschafts-Bot (Jontattomasso)", "it": "📣 Bot Partnership (Jontattomasso)",
        "zh-CN": "📣 合作机器人 (Jontattomasso)",
    },
}


def label(key: str, language: str = "pt-BR") -> str:
    """Rótulo do botão no idioma do usuário (fallback: base do idioma → en → pt-BR)."""
    variants = _LABELS[key]
    if language in variants:
        return variants[language]
    base = (language or "").split("-")[0]
    for code, text in variants.items():
        if code.split("-")[0] == base:
            return text
    return variants.get("en") or variants["pt-BR"]


def _btn(key: str, url: str, language: str) -> dict:
    return {"text": label(key, language), "url": url}


def _kb(*rows: list[dict]) -> dict:
    return {"inline_keyboard": [row for row in rows if row]}


# ------------------------------------------------------------------ /start

def start_keyboard(org: OrgConfig, language: str = "pt-BR") -> dict:
    """Botões da boas-vindas: os destinos principais de cada org."""
    if org.org_id == "los_hombres":
        d = get_catalog().destinations
        return _kb(
            [_btn("book", d["agendamento"], language)],
            [_btn("techniques", d["tabela"], language), _btn("whatsapp", d["whatsapp"], language)],
            [_btn("site", d["site"], language)],
        )
    return _kb(
        [_btn("vip", MADBOT_URL, language)],
        [_btn("site_official", org.site_url, language), _btn("channel", CANAL_JTM_URL, language)],
    )


# ----------------------------------------------------------------- handoff

def handoff_keyboard(org: OrgConfig, handoff: Handoff, language: str = "pt-BR") -> dict | None:
    """Botão para o destino do handoff (o link principal sai do texto)."""
    if not handoff.target_url:
        return None
    if org.org_id == "los_hombres":
        return _kb([_btn("whatsapp", handoff.target_url, language)])
    if handoff.reason == "orcamento_tatuagem_so_pelo_whatsapp_do_estudio":
        return _kb([_btn("whatsapp", handoff.target_url, language)])
    if handoff.reason == "suporte_assinatura":
        return _kb([_btn("sales_bot", handoff.target_url, language)])
    if handoff.reason == "parceria_comercial":
        return _kb([_btn("parc_pagina", handoff.target_url, language)])
    return _kb([_btn("vip", handoff.target_url, language)])


# ---------------------------------------------------------------------- FAQ

def faq_keyboard(org: OrgConfig, reason: str, text: str, language: str = "pt-BR") -> dict | None:
    """Botão da FAQ pela razão que disparou (link principal da resposta)."""
    if reason == "faq_saudacao":
        # Saudação seca ganha os mesmos destinos do /start (Fase 2).
        return start_keyboard(org, language)
    if org.org_id == "los_hombres":
        d = get_catalog().destinations
        if reason == "faq_horarios":
            return _kb([_btn("schedule", d["agendamento"], language)])
        if reason == "faq_precos":
            return _kb([_btn("table", d["tabela"], language)])
        if reason == "faq_limite_programa":
            return _kb([_btn("table", d["tabela"], language)])
        if reason == "faq_tecnica_links":
            catalog = get_catalog()
            tech = catalog.find_technique(text)
            if tech is not None and tech.booking:
                return _kb([_btn("technique_book", tech.booking, language)])
            if tech is not None and tech.form:
                return _kb([_btn("form", catalog.form_url(tech, language), language)])
            return _kb([_btn("book", d["agendamento"], language)])
        if reason == "faq_formulario":
            catalog = get_catalog()
            tech = catalog.find_technique(text)
            return _kb([_btn("form", catalog.form_url(tech, language), language)])
        if reason in ("faq_sinal", "faq_emergencia", "faq_golpe", "faq_perfil_falso"):
            return _kb([_btn("whatsapp", org.handoff_human_url, language)])
        if reason in ("faq_cashback", "faq_indicacao"):
            return _kb([_btn("form", d["formulario"], language)])
        if reason == "faq_endereco":
            return _kb([_btn("schedule", d["agendamento"], language)])
        if reason == "faq_pagamento":
            return _kb([_btn("book", d["agendamento"], language)])
        # Correção 22/12/2026: cartão de preço por técnica (D2) ganha
        # agendar + tabela; FAQ de site (D4) ganha o botão do site.
        if reason == "faq_tecnica_preco":
            return _kb(
                [_btn("book", d["agendamento"], language)],
                [_btn("table", d["tabela"], language)],
            )
        if reason == "faq_site":
            return _kb([_btn("site", d["site"], language)])
        # Parcerias JG (23/12/2026): no LH é só o ponteiro pro hub e
        # pro bot que atende o assunto.
        if reason == "faq_parcerias":
            return _kb(
                [_btn("parc_pagina", PARCERIAS_URL, language)],
                [_btn("jtm_bot", JTM_BOT_URL, language)],
            )
        return None
    # jontattomasso
    if reason in ("faq_preco_planos", "faq_o_que_e_vip", "faq_privacidade"):
        return _kb([_btn("vip", MADBOT_URL, language)])
    if reason == "faq_cupom":
        return _kb([_btn("vip", MADBOT_URL, language)], [_btn("channel", CANAL_JTM_URL, language)])
    if reason in ("faq_gratis_previas", "faq_plataformas"):
        return _kb([_btn("channel", CANAL_JTM_URL, language)])
    if reason == "faq_conteudo_tatuagem":
        return _kb([{"text": label("youtube", language), "url": YT_TAUROO_URL}])
    if reason == "faq_fotografia_cruzado":
        return _kb([{"text": label("instagram", language), "url": IG_DIONISIO_URL}])
    if reason == "faq_massagem_cruzado":
        return _kb([_btn("lh_bot", LH_BOT_URL, language)])
    # Correção 22/12/2026: emergência (C1) e site (C2) do JTM ganham o
    # botão do site oficial, como golpe/perfil falso.
    if reason in ("faq_golpe", "faq_perfil_falso", "faq_emergencia", "faq_site"):
        return _kb([_btn("site_official", org.site_url, language)])
    if reason == "faq_identidade":
        return _kb([_btn("vip", MADBOT_URL, language)])
    # Parcerias JG (23/12/2026): as duas frentes + hub em TODAS as FAQs
    # de parceria (a mãe e as sub-FAQs) — é o destino da resposta.
    if reason == "faq_parcerias" or reason.startswith("faq_parcerias_"):
        return _kb(
            # Melhoria 1 (24/12): qualificação guiada — callbacks
            # parc:start:* abrem o fluxo; os links seguem abaixo.
            [
                {"text": label("parc_start_marca", language), "callback_data": "parc:start:marca"},
                {"text": label("parc_start_canal", language), "callback_data": "parc:start:canal"},
            ],
            [_btn("parc_contratar", PARC_CONTRATAR_URL, language)],
            [_btn("parc_cadastrar", PARC_CADASTRAR_URL, language)],
            [_btn("parc_pagina", PARCERIAS_URL, language)],
        )
    return None


# ------------------------------------------------------------------- agenda

def schedule_keyboard(language: str = "pt-BR") -> dict:
    """Agenda desligada: o destino é o agendador oficial."""
    d = get_catalog().destinations
    return _kb([_btn("schedule", d["agendamento"], language)])


def agenda_keyboard(language: str = "pt-BR") -> dict:
    """Agenda ligada (sugestões): fechar o horário é no agendador."""
    d = get_catalog().destinations
    return _kb([_btn("book", d["agendamento"], language)])


# ----------------------------------------------------------------------- IA

_URL_RE = re.compile(r"https?://[^\s)>\]]+")

# (trecho da URL citada na resposta, chave do rótulo, URL canônica ou None
# para usar a própria URL citada). A ordem é a prioridade: o primeiro
# destino conhecido que a resposta citar vira o botão.
_AI_TARGETS_LH: tuple[tuple[str, str, str | None], ...] = (
    ("loshombres.com.br/agendar?", "technique_book", None),
    ("loshombres.com.br/agendar", "schedule", "https://www.loshombres.com.br/agendar"),
    ("loshombres.com.br/tabela", "table", "https://www.loshombres.com.br/tabela.html"),
    ("loshombres.com.br/quiz", "quiz", "https://www.loshombres.com.br/quiz.html"),
    ("chatgpt.site", "form", None),
    ("wa.me/5531983244713", "whatsapp", "https://wa.me/5531983244713"),
    ("loshombres.com.br", "site", "https://www.loshombres.com.br/"),
)

_AI_TARGETS_JTM: tuple[tuple[str, str, str | None], ...] = (
    ("t.me/Jontattomasso_bot", "vip", MADBOT_URL),
    ("t.me/jontattomassocanal1", "channel", CANAL_JTM_URL),
    ("t.me/LosHombresIA_bot", "lh_bot", LH_BOT_URL),
    ("wa.me/5531991266270", "whatsapp", "https://wa.me/5531991266270"),
    ("youtube.com/@TaurooTattoo", "youtube", YT_TAUROO_URL),
    ("instagram.com/dionisiofotografia", "instagram", IG_DIONISIO_URL),
    ("jontattomasso.com", "site_official", "https://jontattomasso.com/"),
)


def ai_keyboard(org: OrgConfig, answer: str, language: str = "pt-BR") -> dict | None:
    """Se a resposta da IA cita um destino conhecido, o link principal
    vira botão abaixo da mensagem (um botão só — o principal)."""
    targets = _AI_TARGETS_LH if org.org_id == "los_hombres" else _AI_TARGETS_JTM
    urls = _URL_RE.findall(answer or "")
    for needle, key, canonical in targets:
        for url in urls:
            if needle in url:
                return _kb([_btn(key, canonical or url, language)])
    return None


# ------------------------------------------------- reserva (fluxo híbrido)
# Teclados das etapas do BookingFlow: botões selecionáveis em vez de
# número digitado (o digitado continua valendo). Callbacks "bk:" são
# roteados pelo service.handle_callback → booking.handle_callback.
# Rótulos em pt-BR: o fluxo de reserva inteiro é pt-BR (ver booking.py).

def booking_unit_keyboard() -> dict:
    return _kb([
        {"text": "Savassi", "callback_data": "bk:u:savassi"},
        {"text": "Betim", "callback_data": "bk:u:betim"},
    ])


def booking_techniques_keyboard(names: list[str]) -> dict:
    """1 botão por técnica, 2 colunas; índice 1-based (igual à lista numerada)."""
    buttons = [
        {"text": name, "callback_data": f"bk:t:{i}"}
        for i, name in enumerate(names, start=1)
    ]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    return _kb(*rows)


def booking_card_keyboard(index: int, presentation: str | None = None, form: str | None = None) -> dict:
    """Cartão da técnica: confirmar, voltar à lista e os links dela."""
    rows: list[list[dict]] = [
        [{"text": "✅ Quero essa", "callback_data": f"bk:tc:{index}"}],
        [{"text": "⬅️ Ver outras técnicas", "callback_data": "bk:tl"}],
    ]
    if presentation:
        rows.append([{"text": "🔗 Página da técnica", "url": presentation}])
    if form:
        rows.append([{"text": "📝 Formulário de preferências", "url": form}])
    return _kb(*rows)


def booking_slots_keyboard(labels: list[str]) -> dict:
    """1 botão por horário livre, com dia/hora no rótulo (índice 1-based)."""
    return _kb(*[
        [{"text": label, "callback_data": f"bk:s:{i}"}]
        for i, label in enumerate(labels, start=1)
    ])


def booking_review_keyboard() -> dict:
    return _kb(
        [{"text": "✅ Confirmar", "callback_data": "bk:r:sim"}],
        [
            {"text": "✏️ Corrigir", "callback_data": "bk:r:nao"},
            {"text": "❌ Cancelar", "callback_data": "bk:cancel"},
        ],
    )


def booking_sinal_keyboard() -> dict:
    """Etapa do sinal (25/12/2026): pré-requisito do registro.
    A chave Pix NUNCA aparece em botão nem em texto do bot."""
    return _kb(
        [{"text": "✅ Já paguei — enviar comprovante", "callback_data": "bk:p:pago"}],
        [{"text": "💳 Preciso dos dados do Pix", "callback_data": "bk:p:dados"}],
        [
            {"text": "➡️ Continuar sem comprovante", "callback_data": "bk:p:sem"},
            {"text": "❌ Cancelar", "callback_data": "bk:cancel"},
        ],
    )


def booking_sinal_date_keyboard() -> dict:
    """Data do pagamento do sinal: atalho hoje/agora + digitar a data."""
    return _kb(
        [{"text": "📅 Hoje / agora", "callback_data": "bk:p:data:hoje"}],
        [{"text": "❌ Cancelar", "callback_data": "bk:cancel"}],
    )


def group_private_keyboard() -> dict:
    """Grupo ≠ agendamento (25/12/2026): o fluxo é 1:1 — botão de URL
    pro chat privado do bot Los Hombres."""
    return _kb([{"text": "💬 Agendar no atendimento privado", "url": LH_BOT_URL}])


def fallback_keyboard(org: OrgConfig, language: str = "pt-BR") -> dict:
    """Fallback de IA fora do ar: botão pro canal oficial da org."""
    if org.org_id == "los_hombres":
        return _kb([_btn("whatsapp", org.handoff_human_url, language)])
    return _kb([_btn("site_official", org.site_url, language)])


# ------------------------------------------------- menu de contingência (Fase 2)
# Quando a IA falha, a resposta ao cliente carrega este menu: os botões
# de CONTEÚDO são callbacks "menu:" que o service responde com o texto
# padronizado (sem IA); os de destino são URLs oficiais.

def contingency_keyboard(org: OrgConfig, language: str = "pt-BR") -> dict:
    """Menu de contingência do fallback de IA (plano híbrido, parte A)."""
    if org.org_id == "los_hombres":
        return _kb(
            [{"text": label("techniques", language), "callback_data": "menu:tecnicas"}],
            [{"text": label("book", language), "callback_data": "menu:agendar"}],
            [{"text": label("address_hours", language), "callback_data": "menu:endereco"}],
            [_btn("whatsapp", org.handoff_human_url, language)],
        )
    return _kb(
        [{"text": label("vip", language), "callback_data": "menu:vip"}],
        [_btn("site_official", org.site_url, language), _btn("channel", CANAL_JTM_URL, language)],
    )
