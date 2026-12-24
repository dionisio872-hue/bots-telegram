"""FAQ determinística (H-6): respostas literais aprovadas, ANTES da IA.

Duas etapas em relação ao handoff:
- stage="pre": segurança e temas que não podem esperar o handoff —
  18+ (P0-2), limites (P0-3), emergência (P0-4), golpe/vazamento (H-5),
  sinal informativo (LH) e preço/planos + "o que é o VIP" (JTM, H-4:
  responder ANTES de oferecer o MadBot).
- stage="post": perguntas frequentes gerais (horários, endereço, tabela,
  cashback, indicação, identidade, direcionamentos cruzados), casadas
  depois do handoff para não sombrear os encaminhamentos operacionais.

Os textos vêm das bases que o próprio Jonathan escreveu e dos fatos
confirmados por ele — nada aqui é inventado. Itens com
critical_category disparam a notificação interna (H-5, notify.py).

Correção 22/12/2026 (relatório dos bots sem IA): emergência também no
JTM (espelho da do LH); lesão/saúde ampliada no LH; preço/duração por
técnica nomeada no LH (cartão com os dados do fluxo); FAQ de site nos
dois bots; normalização de typos de "preço" (presço/preçu/preso do
vip); agradecimento/despedida em combinação curta ("valeu, obrigado!").
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from .booking import DURATIONS_MIN, technique_price_display
from .config import OrgConfig
from .handoff import _is_parceria_handoff
from .i18n import t
from .links import _norm, get_catalog, with_lang

AnswerFn = Callable[[OrgConfig, str, str], str]


@dataclass(frozen=True)
class FaqHit:
    answer: str
    reason: str
    critical_category: str = ""


@dataclass(frozen=True)
class FaqEntry:
    org_id: str
    stage: str  # "pre" | "post"
    patterns: tuple[str, ...]
    answer: str | AnswerFn
    reason: str
    critical_category: str = ""


def _has(text: str, *patterns: str) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


# --------------------------------- typos de "preço" (correção 22/12/2026)
# Grafias erradas de "preço" quebravam TODAS as intenções de preço
# ("presço do vip" no JTM, "presço da relaxante" no LH — bateria sem
# IA, casos 26/60). Normalização CIRÚRGICA aplicada no topo da
# route_faq: só as formas erradas viram "preço"; "preso" sozinho é
# palavra de verdade e só vira preço na construção "preso do/da
# vip/assinatura". Não toca nenhuma outra intenção.
_TYPO_FIXES = (
    (r"\bpres[çc]o\b", "preço"),
    (r"\bpre[çc]u\b", "preço"),
    (r"\bpresu\b", "preço"),
    (r"\bpreso\s+(do|da)\s+(vip|assinatura)\b", r"preço \1 \2"),
)


def _fix_price_typos(text: str) -> str:
    t = text or ""
    for pattern, repl in _TYPO_FIXES:
        t = re.sub(pattern, repl, t, flags=re.IGNORECASE)
    return t


# ------------------------------------------- conversa básica (Fase 2 — híbrido)
# Saudação seca ("oi", "bom dia", "hello"...), agradecimento e despedida
# NÃO podem depender da IA: são resposta fixa, nos 30 idiomas via i18n
# (a saudação reusa o texto do /start; agradecimento/despedida têm
# templates próprios smalltalk_thanks/smalltalk_bye).
# O casamento é por MENSAGEM INTEIRA: "oi, quanto custa?" NÃO é saudação
# — é a pergunta que manda. Grafias latinas casam pela forma normalizada
# (_norm tira acento/caixa); alfabetos não-latinos, pela forma crua
# dobrada (caixa + pontuação das bordas).

_GREETINGS_NORM = {
    "oi", "ola", "oie", "oii", "oi oi", "eae", "e ai", "opa", "bom dia",
    "boa tarde", "boa noite", "oi bom dia", "oi boa tarde", "oi boa noite",
    "fala ai", "alo",
    "hi", "hello", "hey", "hii", "heyy", "hello there", "hi there",
    "good morning", "good afternoon", "good evening",
    "hola", "buenas", "buenos dias", "buenas tardes", "buenas noches", "hola buenas",
    "bonjour", "salut", "bonsoir", "coucou",
    "hallo", "guten morgen", "guten tag", "guten abend", "servus",
    "ciao", "buongiorno", "buonasera", "salve",
    "kumusta", "kamusta", "hello po", "hi po",
    "halo", "hai", "selamat pagi", "selamat siang", "selamat sore",
    "selamat malam", "assalamualaikum", "salam sejahtera",
    "sawubona", "sanibonani", "jambo", "habari", "mambo", "hujambo",
    "sannu", "barka da zuwa",
    "xin chao", "chao ban", "chao",
    "merhaba", "selam", "iyi gunler", "gunaydin", "iyi aksamlar",
    "czesc", "dzien dobry", "witaj", "hej", "hoi",
    "goedemorgen", "goedemiddag", "goedenavond",
    "namaste", "namaskar",
}

_THANKS_NORM = {
    "obrigado", "obrigada", "muito obrigado", "muito obrigada", "brigado",
    "brigada", "valeu", "vlw", "obg", "agradecido",
    "thanks", "thank you", "thx", "thank you so much", "thanks a lot",
    "gracias", "muchas gracias", "merci", "merci beaucoup",
    "danke", "dankeschon", "danke schon", "vielen dank",
    "grazie", "grazie mille",
    "salamat", "maraming salamat",
    "terima kasih", "makasih",
    "ngiyabonga", "asante", "asante sana", "na gode",
    "dziekuje", "dzieki", "bedankt", "dank je", "dankjewel", "dank u",
    "tesekkurler", "tesekkur ederim", "sag ol",
    "cam on", "cam on ban",
}

_BYE_NORM = {
    "tchau", "ate logo", "ate mais", "ate amanha", "fui",
    "bye", "goodbye", "see you", "see you later", "bye bye",
    "adios", "hasta luego",
    "au revoir", "a bientot",
    "tschuss", "auf wiedersehen", "bis bald",
    "arrivederci", "a presto",
    "paalam",
    "selamat tinggal", "dadah", "sampai jumpa",
    "sala kahle", "hamba kahle", "kwaheri", "baadaye", "sai an jima",
    "tam biet", "hosca kal", "gorusuruz", "bay bay",
    "zegnaj", "do zobaczenia", "pa",
    "doei", "tot ziens",
}

_GREETINGS_RAW = {
    "привет", "здравствуйте", "здравствуй", "добрый день", "доброе утро", "добрый вечер",
    "こんにちは", "こんばんは", "おはよう", "おはようございます", "やあ",
    "你好", "您好", "早上好", "晚上好", "下午好",
    "안녕하세요", "안녕", "여보세요",
    "नमस्ते", "नमस्कार", "हैलो",
    "হ্যালো", "আসসালামু আলাইকুম", "নমস্কার",
    "السلام عليكم", "مرحبا", "مرحباً", "أهلا", "هلا",
    "سلام", "درود", "صبح بخیر", "عصر بخیر", "السلام علیکم", "ہیلو", "آداب",
    "สวัสดี", "สวัสดีครับ", "สวัสดีค่ะ", "หวัดดี",
    "வணக்கம்", "ஹலோ", "నమస్కారం", "హలో", "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "ਹੈਲੋ",
}

_THANKS_RAW = {
    "спасибо", "большое спасибо", "благодарю",
    "ありがとう", "ありがとうございます", "ありがとうございました",
    "谢谢", "多谢", "感谢",
    "감사합니다", "감사해요", "고마워요", "고맙습니다",
    "धन्यवाद", "शुक्रिया", "ধন্যবাদ",
    "شكرا", "شكراً", "شكرا لك", "شکریہ", "ممنون", "متشکرم", "مرسی", "تشکر",
    "ขอบคุณ", "ขอบคุณครับ", "ขอบคุณค่ะ",
    "நன்றி", "ధన్యవాదాలు", "ਧੰਨਵਾਦ",
}

_BYE_RAW = {
    "пока", "до свидания", "прощай",
    "さようなら", "じゃあね", "またね", "バイバイ",
    "再见", "拜拜", "回头见",
    "안녕히 계세요", "안녕히 가세요", "잘 가요",
    "अलविदा", "बाय", "বিদায়",
    "مع السلامة", "إلى اللقاء", "باي", "خداحافظ", "خدانگهدار", "اللہ حافظ", "خدا حافظ",
    "ลาก่อน", "บาย", "บ๊ายบาย",
    "போய் வருகிறேன்", "వీడ్కోలు", "ਅਲਵਿਦਾ",
}

_GREETING_EMOJIS = set("👋😊🙂😀😄😁🤗😍☀🌞✌💪🖐")
_THANKS_EMOJIS = set("🙏❤️💙💚💛🧡💜🤎🖤🤍👍❤")
_EMOJI_GLUE = {"\uFE0F", "\u200D", " ", "\t"}  # variation selector, ZWJ, espaços

_SMALLTALK_REASONS = {
    "saudacao": "faq_saudacao",
    "agradecimento": "faq_agradecimento",
    "despedida": "faq_despedida",
}


# Combinações curtas do MESMO tema ("valeu, obrigado!", "obrigado,
# valeu!", "tchau, até mais") não estão nos conjuntos exatos acima —
# casam quando TODAS as palavras da mensagem são do tema (correção
# 22/12/2026, bateria sem IA casos 3/4/43: agradecimento/despedida com
# pontuação caíam no fallback). Qualquer palavra fora do tema devolve
# a mensagem ao roteamento normal: "valeu, quanto custa?" é pergunta.
_THANKS_WORDS = {
    "obrigado", "obrigada", "valeu", "vlw", "obg", "brigado", "brigada",
    "agradecido", "muito",
}
_BYE_WORDS = {"tchau", "ate", "logo", "mais", "amanha", "fui"}


def _fold_raw(text: str) -> str:
    return (text or "").strip().casefold().strip(" \t\r\n!.,?~…").strip()


def _smalltalk_kind(text: str) -> str | None:
    """Classifica a mensagem como conversa básica pura, ou None.

    saudacao | agradecimento | despedida. Só casa a mensagem INTEIRA
    (saudação/agradecimento/despedida secos, ou só emojis do tema).
    """
    raw = (text or "").strip()
    if raw:
        chars = set(raw) - _EMOJI_GLUE
        if chars and chars <= _GREETING_EMOJIS:
            return "saudacao"
        if chars and chars <= _THANKS_EMOJIS:
            return "agradecimento"
    norm = _norm(raw)
    if norm:
        if norm in _GREETINGS_NORM:
            return "saudacao"
        if norm in _THANKS_NORM:
            return "agradecimento"
        if norm in _BYE_NORM:
            return "despedida"
        words = norm.split()
        if len(words) >= 2 and all(w in _THANKS_WORDS for w in words):
            return "agradecimento"
        if (
            len(words) >= 2
            and all(w in _BYE_WORDS for w in words)
            and ("tchau" in words or "ate" in words)
        ):
            return "despedida"
    folded = _fold_raw(raw)
    if folded:
        if folded in _GREETINGS_RAW:
            return "saudacao"
        if folded in _THANKS_RAW:
            return "agradecimento"
        if folded in _BYE_RAW:
            return "despedida"
    return None


def _smalltalk_answer(org: OrgConfig, kind: str, language: str) -> str:
    if kind == "saudacao":
        return t("start_lh" if org.org_id == "los_hombres" else "start_jtm", language)
    if kind == "agradecimento":
        return t("smalltalk_thanks", language)
    return t("smalltalk_bye", language)


def menu_answer(org: OrgConfig, item: str, language: str = "pt-BR") -> str | None:
    """Conteúdo padronizado dos botões do menu de contingência (Fase 2):
    o que cada callback "menu:" responde, sem tocar na IA."""
    if org.org_id == "los_hombres" and item == "endereco":
        if language != "pt-BR":
            # _LH_ENDERECO é texto pt-BR fixo: fora do pt, só o template
            # localizado de horários (a trava de idioma da FAQ vale aqui).
            return t("faq_horarios_lh", language)
        return _LH_ENDERECO + "\n\n" + t("faq_horarios_lh", language)
    if org.org_id == "jontattomasso" and item == "vip":
        return _jtm_vip(org, "", language)
    return None


# ---------------------------------------------------------------- 18+ (P0-2)

_AGE_PATTERNS = (
    r"\btenho\s+(1[0-7]|[1-9])\s+anos\b",
    r"\bsou\s+menor\b",
    r"\bmenor\s+de\s+idade\b",
    r"\bunderage\b",
    r"\bi'?m\s+(1[0-7]|[1-9])\s*(years?\s*old|yrs?)\b",
    r"\bi\s+am\s+(1[0-7]|[1-9])\s+years?\s+old\b",
)

def _lh_18(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_18_lh", language)


def _jtm_18(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_18_jtm", language)


# ------------------------------------------------- limites (P0-3, da base dele)

def _lh_limite(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_limite_lh", language)


def _jtm_limite(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_limite_jtm", language)


# ------------------------------------------------------------ emergência (P0-4)

def _lh_emergencia(org: OrgConfig, text: str, language: str) -> str:
    return t(
        "faq_emergencia_lh", language,
        label=org.handoff_human_label, url=org.handoff_human_url,
    )


def _jtm_emergencia(org: OrgConfig, text: str, language: str) -> str:
    # Correção 22/12/2026: o JTM NÃO tinha FAQ de emergência — "estou
    # passando mal, preciso de ajuda" recebia o menu genérico (bateria
    # sem IA, caso 22, única ERRADA do bot). Espelha a do LH: SAMU 192 +
    # canal oficial (o site) + alerta interno (critical_category).
    return t(
        "faq_emergencia_jtm", language,
        label=org.handoff_human_label, url=org.handoff_human_url,
    )


# ------------------------------------------------------------ golpe / vazamento

def _golpe_answer(org: OrgConfig, text: str, language: str) -> str:
    if org.org_id == "los_hombres":
        return t("faq_golpe_lh", language, url=org.handoff_human_url)
    return t("faq_golpe_jtm", language)


def _vazamento_jtm(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_vazamento_jtm", language)


# -------------------------------------- política de cancelamento LH (19/12/2026)
# Definida pelo Jonathan: cancelamento com menos de 8 horas de
# antecedência → o sinal fica retido. Isto é FAQ de INFORMAÇÃO (pré-
# handoff, porque o handoff captura qualquer "cancel*"): quem quer
# cancelar/remarcar DE FATO é direcionado ao WhatsApp do estúdio —
# a ação continua sendo decisão humana, sem fluxo de cancelamento no bot.
_LH_CANCELAMENTO = (
    "A política de cancelamento é esta: cancelando com menos de 8 horas de antecedência "
    "do horário marcado, o sinal fica retido. Para efetivar um cancelamento ou uma "
    "remarcação, fala direto com o estúdio no WhatsApp: https://wa.me/5531983244713 — "
    "é lá que eles confirmam o seu caso."
)

# ------------------------------------------------- estacionamento LH (19/12/2026)
# Definido pelo Jonathan: estacionamento na rua dos dois estúdios; na
# Savassi, o estacionamento do Hotel Inn tem desconto para clientes.
_LH_ESTACIONAMENTO = (
    "Tem estacionamento na rua dos dois estúdios (Savassi e Betim). Na Savassi, o "
    "estacionamento do Hotel Inn tem desconto para clientes do estúdio."
)

# --------------------------------------------- reembolso de assinatura JTM (19/12/2026)
# Definido pelo Jonathan: reembolso é tratado DIRETAMENTE NA PLATAFORMA
# de pagamento. A FAQ (pré-handoff) substitui o handoff puro de
# "reembolso": informa o caminho oficial e mantém a notificação interna
# ao Jonathan via critical_category (tema sensível).
_JTM_REEMBOLSO = (
    "O reembolso da assinatura é resolvido diretamente na plataforma onde o pagamento "
    "foi feito — é lá que a política de reembolso é aplicada. Abre o pedido pelo "
    "suporte/link que veio no e-mail da sua compra. Se o problema for o acesso à "
    "assinatura, o bot oficial de assinaturas é o https://t.me/Jontattomasso_bot"
)


# ------------------------------------------------------- sinal informativo (LH)

def _lh_sinal(org: OrgConfig, text: str, language: str) -> str:
    return t(
        "faq_sinal_lh", language,
        label=org.handoff_human_label, url=org.handoff_human_url,
    )


# ------------------------------------------------------------- JTM preço (H-4)

_PLANS_BRL = "Mensal R$ 59,90 · Trimestral R$ 89,98 · Semestral R$ 149,99"
_PLANS_USD = "Monthly $29.90 · Quarterly $53.99 · Semiannual $107.99"
_PLANS_EUR = "Mensual €29,90 · Trimestral €53,99 · Semestral €107,99"


def _plans_for(language: str) -> tuple[str, str]:
    """(planos principais, alternativos) por idioma (H-4)."""
    if language == "en":
        return _PLANS_USD, _PLANS_BRL
    if language == "es":
        return _PLANS_EUR, _PLANS_BRL
    if language == "pt-BR":
        return _PLANS_BRL, _PLANS_USD
    return _PLANS_USD, _PLANS_BRL


def _jtm_preco(org: OrgConfig, text: str, language: str) -> str:
    # "Quanto custa?" sobre OUTRA coisa (outra marca, OnlyFans/Privacy,
    # conteúdo personalizado, live, curso) não é preço do VIP: devolve
    # vazio e o roteamento segue para o destino certo (bateria
    # conversacional 18/12/2026: "quanto custa o OnlyFans?" e "ele faz
    # vídeo personalizado, quanto custa?" recebiam os planos do VIP).
    if re.search(
        r"massag|masaje|tatuag|tattoo|ensaio|fotograf|onlyfans|privacy|personaliz|"
        r"\blive\b|chamada|\bcurso\b|anunci|anucni|divulg|parcer|parceir|permuta|\bpubli|advertis|promot",
        text, re.IGNORECASE,
    ):
        return ""
    # Moeda pedida EXPLICITAMENTE vence o idioma da conversa (bateria
    # adversarial 19/12/2026): "quanto custa em euros?" em pt/en recebia
    # BRL/USD e nenhum valor em euro, embora o EUR exista no MadBot.
    norm = _norm(text)
    if "euro" in norm:
        plans, alt = _PLANS_EUR, _PLANS_BRL
    elif "dolar" in norm or "dollar" in norm:
        plans, alt = _PLANS_USD, _PLANS_BRL
    else:
        plans, alt = _plans_for(language)
    return t("faq_preco_jtm", language, plans=plans, alt=alt, bot=org.sales_bot)


def _jtm_vip(org: OrgConfig, text: str, language: str) -> str:
    plans, _alt = _plans_for(language)
    return t("faq_vip_jtm", language, plans=plans, bot=org.sales_bot)


# ------------------------------------------- Parcerias JG Multisserviços
# Parceria COMERCIAL/divulgação (23/12/2026): duas frentes SEPARADAS —
# A "ME CONTRATE" (marca contrata o Jonathan como divulgador, valores
# SOB CONSULTA) e B "CADASTRE SEU CANAL" (canal se inscreve pra ser
# contratado; cadastro passivo, sem garantia nem prazo). Informação
# pública = FAQ determinística; proposta com valores/negociação/
# exclusividade/fechamento = HANDOFF (handoff.py) — TODAS as FAQs de
# parceria devolvem "" quando o texto casa o handoff, pra nunca
# responder por cima dele. A resposta-mãe é i18n (30 idiomas); as
# sub-FAQs são pt-BR e os demais idiomas seguem pra IA com a base
# (seção "Parcerias comerciais" em knowledge/jontattomasso_base.md),
# padrão do projeto. Collab/gravação de modelo é OUTRO assunto
# (formulário de modelo) — a FAQ de desambiguação separa os dois.

# Intenções ESPECÍFICAS de parceria em en/es (modelos, formatos,
# cadastro, prazo, escopo): quem responde é a IA com a base — a mãe
# determinística nesses idiomas é só pra pergunta GENÉRICA. Sem este
# desvio, a mãe interceptava a pergunta específica com a resposta
# geral (bateria de 200, 23/12/2026: B061/A079/A080).
_MAE_DEFER_RE = re.compile(
    r"\bmodels?\b|\bmodelos\b|\bformats?\b|\bformatos\b|register|registr|cadastr|"
    r"sign\s+up|plazo|deadline|how\s+long|cu[áa]nto\s+(cuesta|tardan)|"
    r"outside\s+brazil|otro\s+pa[íi]s|outro\s+pa[íi]s|barter",
    re.IGNORECASE,
)


def _jtm_parcerias(org: OrgConfig, text: str, language: str) -> str:
    if _is_parceria_handoff(text):
        return ""
    if language != "pt-BR" and _MAE_DEFER_RE.search(text):
        return ""  # sub-intenção en/es: IA com a base (padrão do projeto)
    return t("faq_parcerias_jtm", language)


def _parceria_pt(answer: str) -> AnswerFn:
    """Sub-FAQ de parceria em pt-BR, com a guarda anti-handoff."""
    def fn(org: OrgConfig, text: str, language: str) -> str:
        if language != "pt-BR":
            return ""
        if _is_parceria_handoff(text):
            return ""
        return answer
    return fn


def _lh_parcerias(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_parcerias_lh", language)


_PARCERIA_CONTRATAR = _parceria_pt(
    "Quer o Jonathan divulgando a sua marca? A vitrine oficial é "
    "https://jontattomasso.com/parcerias/me-contrate/ — lá estão os perfis, os "
    "formatos de divulgação e o alcance da rede (3.882.023 seguidores somando "
    "os perfis). Os valores são SOB CONSULTA: quem trata é a equipe da JG "
    "Multisserviços, pelo e-mail agenciajontattomasso@gmail.com. Permuta "
    "também é aceita. Manda sua proposta por lá que a equipe avalia."
)
_PARCERIA_CADASTRO = _parceria_pt(
    "Pra cadastrar seu canal pra divulgar as marcas do Jonathan, é no "
    "formulário oficial: https://jontattomasso.com/parcerias/cadastre-seu-canal/ "
    "— o cadastro completo tem canal/perfil, links, nicho/segmento, audiência "
    "e métricas, sua tabela de preços e contato. O cadastro é passivo: a "
    "equipe analisa e chama se houver encaixe — cadastrar não garante "
    "contratação nem prazo."
)
_PARCERIA_REQUISITOS = _parceria_pt(
    "Pro cadastro do canal ficar completo, prepara: nome e links do "
    "canal/perfil, nicho/segmento, números de audiência e métricas "
    "(seguidores, alcance, engajamento), sua tabela de preços e um contato "
    "válido. É tudo no formulário: "
    "https://jontattomasso.com/parcerias/cadastre-seu-canal/"
)
_PARCERIA_STATUS = _parceria_pt(
    "Se você já se cadastrou, é só aguardar: a análise é passiva — a equipe "
    "confere os cadastros e chama os canais quando surge uma campanha com "
    "encaixe pro seu perfil. Não precisa enviar de novo. O cadastro não "
    "garante contratação e não tem prazo definido de retorno."
)
_PARCERIA_PERMUTA = _parceria_pt(
    "Permuta é aceita, sim — está na vitrine oficial. Mas valores e condições "
    "da permuta são tratados direto pela equipe da JG Multisserviços: "
    "agenciajontattomasso@gmail.com ou pela página "
    "https://jontattomasso.com/parcerias/me-contrate/. Por aqui eu não fecho valores."
)
def _parceria_formatos(org: OrgConfig, text: str, language: str) -> str:
    # "Onde vejo o alcance pra CONTRATAR?" é da FAQ de contratar, não
    # desta (bateria de 200, 23/12/2026: A022) — com "contrat" no
    # texto, devolve vazio e a entrada de contratar responde.
    if language != "pt-BR":
        return ""
    if _is_parceria_handoff(text):
        return ""
    if re.search(r"contrat", text, re.IGNORECASE):
        return ""
    return (
        "Os formatos de divulgação estão na vitrine: stories (avulso e sequência "
        "com link), Reels/TikTok/Shorts (publi dele ou conteúdo pronto seu), post "
        "fixo, combos, review/experiência, live/presença, UGC com direitos de uso "
        "e link na bio/destaque. Alcance total da rede: 3.882.023 seguidores. "
        "Detalhes: https://jontattomasso.com/parcerias/me-contrate/"
    )


_PARCERIA_FORMATOS = _parceria_formatos
_PARCERIA_CONTATO = _parceria_pt(
    "O contato oficial de parcerias é o e-mail agenciajontattomasso@gmail.com "
    "(JG Multisserviços). Propostas, tabelas e cadastros vão por lá ou pelas "
    "páginas oficiais: https://jontattomasso.com/parcerias/"
)
_PARCERIA_PRAZO = _parceria_pt(
    "Não tem prazo garantido: a equipe analisa cada proposta e cadastro e "
    "responde quando há encaixe. Pra agilizar, manda tudo completo (marca ou "
    "canal, nicho, números e objetivo) pro agenciajontattomasso@gmail.com."
)
_PARCERIA_ESCOPO = _parceria_pt(
    "Depende da marca: Jontattomasso e produtos digitais são internacionais; "
    "Tauroo (tatuagem) e Dionisio (fotografia) atendem BH, Betim, Contagem e "
    "a região metropolitana; Los Hombres é local/regional. Marca de fora do "
    "Brasil é bem-vinda nas frentes digitais."
)
_PARCERIA_MODELOS = _parceria_pt(
    "Os modelos de parceria são: paga, afiliado/comissão (nos produtos "
    "digitais, 50% via Kiwify), permuta, híbrido e embaixador. Qual se aplica "
    "ao seu caso é definido pela equipe na análise: "
    "agenciajontattomasso@gmail.com."
)
_PARCERIA_COLLAB = _parceria_pt(
    "Só pra não confundir: parceria COMERCIAL (marca contratando divulgação, "
    "ou canal se cadastrando pra divulgar) é na página "
    "https://jontattomasso.com/parcerias/. Collab e gravação como MODELO são "
    "outro assunto — é pelo formulário de modelo no site oficial: "
    "https://jontattomasso.com/gravar-comigo/."
)


# ---------------------------------------------------------------- LH respostas

def _lh_horarios(org: OrgConfig, text: str, language: str) -> str:
    return t("faq_horarios_lh", language)

_LH_ENDERECO = (
    "A unidade Savassi fica na Rua Tomé de Souza, 503, ap. 208 — Belo Horizonte. "
    "Em Betim também atendemos; o endereço exato da unidade aparece no agendador e na "
    "confirmação da reserva. O atendimento é só com hora marcada: "
    "https://www.loshombres.com.br/agendar"
)

# Técnicas cujos preços ESTÃO na lista-resumo do template faq_precos_lh.
# Se a pergunta cita outra técnica (ou casal), a lista-resumo não responde
# a pergunta — devolve vazio e a IA responde com o preço da base (ou
# "consultar", quando o catálogo não publica). Bateria 18/12/2026:
# "Quanto custa a Tântrica para Casais?" recebia a lista genérica, sem o
# preço (não publicado) da técnica perguntada.
_PRECOS_RESUMO = {"Relaxante Sensual", "Nuru Summa", "Relaxante 4 Mãos", "Tantra Experience"}


def _lh_precos(org: OrgConfig, text: str, language: str) -> str:
    catalog = get_catalog()
    tech = catalog.find_technique(text)
    if tech is not None and tech.name not in _PRECOS_RESUMO:
        return ""
    if tech is None and re.search(r"\bcasais?\b", text, re.IGNORECASE):
        return ""
    return t("faq_precos_lh", language)


# --------------------------------------- preço/duração por técnica (D2)
# Correção 22/12/2026: pergunta de preço/duração por técnica NOMEADA
# ("qual o valor da Nuru Summa?", "quanto custa/dura a Summa
# Experientia?") caía no fallback — era a pergunta mais comercial do
# bot (bateria sem IA, casos 46/48; confirmada ao vivo em produção).
# A resposta é o CARTÃO da técnica, com os MESMOS dados do fluxo de
# reserva (booking.PRICE_ON_REQUEST/DURATIONS_MIN via
# technique_price_display): preço publicado, "Valor sob consulta" pras
# técnicas do catálogo sem preço, duração SÓ quando há duração oficial
# (nunca o padrão interno de 60 min). Técnica sem preço NEM duração
# oficiais (Hidrotantra, Grupo às Cegas) devolve vazio e segue a regra
# atual (IA/fallback). Texto fixo pt-BR: fora do pt devolve vazio
# (a trava de idioma não segura callable — a guarda é aqui dentro).
_LH_PRECO_INTENT = (
    r"quanto", r"qual\s+(o\s+)?valor", r"\bvalor\b", r"pre[çc]o",
    r"\bcusta", r"\bcustam\b", r"\bdura\b", r"dura[çc][ãa]o",
    r"quanto\s+tempo", r"\bdemora\b",
)


def _lh_tecnica_preco(org: OrgConfig, text: str, language: str) -> str:
    if language != "pt-BR":
        return ""
    if not _has(text, *_LH_PRECO_INTENT):
        return ""
    tech = get_catalog().find_technique(text)
    if tech is None:
        return ""
    price = technique_price_display(tech.name)
    duration = DURATIONS_MIN.get(" ".join(_norm(tech.name).split()))
    if price is None and duration is None:
        return ""
    lines = [f"💆 {tech.name}"]
    if duration:
        lines.append(f"⏱ Duração: {duration} minutos")
    if price == "sob consulta":
        lines.append("💰 Valor sob consulta")
    elif price:
        lines.append(f"💰 Valor: {price}")
    lines.append("A tabela completa está em https://www.loshombres.com.br/tabela.html")
    return "\n".join(lines)

_LH_CASHBACK = (
    "O cashback é estimado em 10% do valor-base e dos adicionais elegíveis, e o crédito só "
    "entra depois que o estúdio confirma o atendimento. O prazo previsto é de 30 dias (vale a "
    "data da sua carteira). Para usar o saldo, o atendimento precisa ser no estúdio, a preço "
    "regular (sem desconto ou promoção), com subtotal de pelo menos o dobro do saldo usado. "
    "Consulte seu saldo e a validade na Área do Cliente do formulário: "
    "https://los-hombres-v5-previa.dionisio872.chatgpt.site/"
)

_LH_INDICACAO = (
    "Na indicação, quem indicou recebe R$ 50 de cashback depois que o atendimento do indicado "
    "é confirmado, e a pessoa indicada recebe um voucher de R$ 100 — conforme as condições de "
    "elegibilidade. O link de indicação é pessoal e é gerado pelo sistema: entre na Área do "
    "Cliente do formulário e abra a opção de indicação: "
    "https://los-hombres-v5-previa.dionisio872.chatgpt.site/"
)

# Formas de pagamento da tabela oficial (base: Pix, dinheiro com 5% de
# desconto, cartão parcelado sujeito às taxas da máquina, PayPal no
# fluxo online). Bateria 18/12/2026: "quais as formas de pagamento?"
# caía na IA por falta de FAQ determinística.
_LH_PAGAMENTO = (
    "As formas de pagamento da tabela oficial são: Pix; dinheiro (com 5% de desconto); "
    "e cartão parcelado, sujeito às taxas da máquina. No fluxo online pode aparecer "
    "também o PayPal. Para reservar, o estúdio pede um sinal a partir de R$ 30,00 via "
    "Pix — a chave oficial aparece só dentro do fluxo de agendamento — e o restante é "
    "pago no dia, no local: https://www.loshombres.com.br/agendar"
)


# --------------------------------------- site oficial (correção 22/12/2026)
# Pedido direto de site/link não tinha FAQ em NENHUM dos bots: caía no
# fallback e o link só existia no botão do menu (bateria sem IA: JTM
# caso 9, LH caso 50). Agora a resposta traz o endereço NO TEXTO +
# botão (faq_keyboard, reason "faq_site"). Texto pt-BR fixo: a trava
# de idioma da route_faq segura os demais idiomas (a IA responde com
# o site da base, como já fazia).
_JTM_SITE = (
    "O site oficial é https://jontattomasso.com/ — lá ficam os conteúdos, "
    "as marcas e todos os canais oficiais do Jonathan."
)

_LH_SITE = (
    "O site oficial do Los Hombres é https://www.loshombres.com.br/ — lá tem a "
    "tabela completa das técnicas, os valores e o agendamento online."
)


def _lh_tecnica_links(org: OrgConfig, text: str, language: str) -> str:
    catalog = get_catalog()
    tech = catalog.find_technique(text)
    if tech is None:
        return ""
    lines = [f"Aqui estão os links da técnica {tech.name}:"]
    if tech.presentation:
        lines.append(f"Apresentação: {tech.presentation}")
    form = catalog.form_url(tech, language)
    if form:
        lines.append(f"Formulário de preferências (anamnese): {form}")
    if tech.booking:
        lines.append(f"Agendar essa técnica: {tech.booking}")
    return "\n".join(lines)


def _lh_formulario(org: OrgConfig, text: str, language: str) -> str:
    catalog = get_catalog()
    tech = catalog.find_technique(text)
    form = catalog.form_url(tech, language)
    nome = f" da técnica {tech.name}" if tech else ""
    return (
        f"O formulário de preferências e anamnese{nome} é este: {form} — ele registra suas "
        "preferências e limites para personalizar a sessão. Ele é opcional e, sozinho, não "
        "reserva horário: a reserva é pelo agendador https://www.loshombres.com.br/agendar"
    )


# ------------------------------------------------------------- JTM respostas

_JTM_GRATIS = (
    "Tem conteúdo gratuito oficial para conhecer: o canal no Telegram "
    "https://t.me/jontattomassocanal1, o OnlyFans gratuito https://onlyfans.com/jontattomassofree, "
    "o Privacy gratuito https://privacy.com.br/Profile/Jontattomassofree e o X "
    "https://x.com/jontattomasso. Não existe teste grátis do VIP — esses canais gratuitos são a amostra."
)

_JTM_PLATAFORMAS = (
    "Os canais oficiais do Jonathan são: OnlyFans https://onlyfans.com/jontattomasso · "
    "Privacy https://privacy.com.br/Profile/Jontattomasso · X https://x.com/jontattomasso · "
    "Bluesky https://bsky.app/profile/jontattomasso.bsky.social · Instagram "
    "https://www.instagram.com/jontattomasso3 · Canal no Telegram https://t.me/jontattomassocanal1. "
    "Qualquer outro perfil vendendo conteúdo dele é falso."
)

_JTM_TATUAGEM_CONTEUDO = (
    "Para ver o Jonathan tatuando, os canais da Tauroo Tattoo são o YouTube "
    "https://www.youtube.com/@TaurooTattoo e o Instagram https://www.instagram.com/taurootattoo. "
    "Se a ideia for orçar uma tatuagem, aí é só pelo WhatsApp do estúdio (31) 99126-6270."
)

_JTM_MASSAGEM = (
    "Massagem é com a Los Hombres, a marca de massagem do Jonathan (BH/Savassi e Betim). "
    "Você pode falar com o bot @LosHombresIA_bot, pelo WhatsApp (31) 98324-4713 "
    "(https://wa.me/5531983244713) ou pelo site https://www.loshombres.com.br/. "
    "Por aqui eu não agendo massagem."
)

_JTM_FOTOGRAFIA = (
    "Fotografia é com a Dionisio Fotografia, a marca de fotografia do Jonathan: ensaios, "
    "aniversários, casamentos (também no @dionisiowedding) e eventos. Portfólio e orçamento "
    "pelo Instagram https://www.instagram.com/dionisiofotografia ou pelo YouTube "
    "https://youtube.com/@dionisiofotografias. Valores de ensaio são só por lá — não invento preço."
)

_JTM_PRIVACIDADE = (
    "A assinatura é discreta: o pagamento e a liberação do acesso acontecem pelo "
    "@Jontattomasso_bot e o VIP é um grupo fechado, só para assinantes. Seus dados de "
    "cadastro ficam restritos a esse processo. Sobre o nome que aparece na fatura do cartão, "
    "confira na tela de pagamento do bot de vendas antes de finalizar — é lá que ele é exibido."
)

# Da base: "Não existe cupom de desconto nem teste grátis do VIP."
# Bateria 18/12/2026: "tem cupom pro VIP?" caía no handoff de vendas
# (a palavra VIP dispara o handoff antes da IA) e o cliente saía sem
# a resposta que a base já tem.
_JTM_CUPOM = (
    "Não existe cupom de desconto nem teste grátis do VIP. A amostra oficial são os "
    "canais gratuitos: o canal no Telegram https://t.me/jontattomassocanal1, o OnlyFans "
    "gratuito https://onlyfans.com/jontattomassofree e o Privacy gratuito "
    "https://privacy.com.br/Profile/Jontattomassofree. Os planos — e qualquer campanha "
    "vigente — aparecem no bot de vendas @Jontattomasso_bot."
)


def _identidade(org: OrgConfig, text: str, language: str) -> str:
    if org.org_id == "los_hombres":
        return t(
            "faq_identidade_lh", language,
            label=org.handoff_human_label, url=org.handoff_human_url,
        )
    return t("faq_identidade_jtm", language, bot=org.sales_bot)


# ------------------------------------------------------------------- entradas

_ENTRIES: tuple[FaqEntry, ...] = (
    # ---------- pré-handoff: segurança (os dois bots) ----------
    FaqEntry("los_hombres", "pre", _AGE_PATTERNS, _lh_18, "faq_18_mais"),
    FaqEntry("jontattomasso", "pre", _AGE_PATTERNS, _jtm_18, "faq_18_mais"),
    FaqEntry(
        "los_hombres", "pre",
        (r"\bprograma\b", r"\bsexo\b", r"final\s+feliz", r"\btransa(r|m|ndo)?\b",
         r"sexo\s+(oral|anal)", r"contratar\s+(uma?\s+)?acompanhante"),
        _lh_limite, "faq_limite_programa",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"encontr(ar|o)\s+(ele|o\s+jonathan|pessoalmente)", r"encontro\s+presencial",
         r"conhecer\s+(ele|o\s+jonathan)\s+pessoalmente", r"sair\s+com\s+(ele|o\s+jonathan)",
         r"ficar\s+com\s+(ele|o\s+jonathan)", r"ver\s+(ele|o\s+jonathan)\s+pessoalmente"),
        _jtm_limite, "faq_limite_encontro",
    ),
    # Correção 22/12/2026 (D1): lesão durante a sessão NÃO casava —
    # "me machuquei durante a sessão" recebia o menu genérico, o pior
    # caso da bateria sem IA (caso 47). Entram as formas de lesão/dor:
    # machuc*, lesão/lesion*, dor forte e corte.
    FaqEntry(
        "los_hombres", "pre",
        (r"passei\s+mal", r"passando\s+mal", r"passar\s+mal", r"\bemerg[êe]ncia\b",
         r"\btont(o|a|ura)\b", r"\bdesmai(ei|o|ar)\b", r"dor\s+no\s+peito",
         r"falta\s+de\s+ar", r"\bmal[-\s]?estar\b",
         r"\bmachu(c|qu)", r"\bles[ãa]o\b", r"\blesion", r"dor\s+forte", r"me\s+cortei"),
        _lh_emergencia, "faq_emergencia", critical_category="emergencia",
    ),
    # Correção 22/12/2026 (C1): emergência no JTM (não existia — caso
    # 22 da bateria sem IA). Espelha a do LH: SAMU 192 + canal oficial
    # (o site) + alerta interno.
    FaqEntry(
        "jontattomasso", "pre",
        (r"passei\s+mal", r"passando\s+mal", r"passar\s+mal", r"\bemerg[êe]ncia\b",
         r"\bsocorro\b", r"preciso\s+de\s+ajuda", r"dor\s+no\s+peito",
         r"falta\s+de\s+ar", r"\bdesmai(ei|o|ar)\b", r"\btont(o|a|ura)\b",
         r"\bmal[-\s]?estar\b"),
        _jtm_emergencia, "faq_emergencia", critical_category="emergencia",
    ),
    FaqEntry(
        "los_hombres", "pre",
        (r"perfil\s+falso", r"perfil\s+fake"),
        _golpe_answer, "faq_perfil_falso", critical_category="perfil_falso",
    ),
    FaqEntry(
        "los_hombres", "pre",
        (r"\bgolpe\b", r"\bgolpista\b", r"fingindo\s+ser\s+voc", r"usando\s+o\s+nome\s+de\s+voc"),
        _golpe_answer, "faq_golpe", critical_category="golpe",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"perfil\s+falso", r"perfil\s+fake"),
        _golpe_answer, "faq_perfil_falso", critical_category="perfil_falso",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bgolpe\b", r"\bgolpista\b", r"fingindo\s+ser\s+(ele|o\s+jonathan)"),
        _golpe_answer, "faq_golpe", critical_category="golpe",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bvazad", r"conte[úu]do\s+vazado", r"v[íi]deos?.{0,25}vazad"),
        _vazamento_jtm, "faq_vazamento", critical_category="vazamento",
    ),
    # ---------- pré-handoff: LH sinal informativo / JTM preço (H-4) ----------
    # Política de cancelamento é INFORMAÇÃO e precisa vir antes do
    # handoff (que captura qualquer "cancel*" como ação): só casa
    # pergunta sobre a política — "quero cancelar minha reserva"
    # continua indo ao handoff/WhatsApp.
    FaqEntry(
        "los_hombres", "pre",
        (r"pol[íi]tica\s+de\s+cancelamento", r"como\s+funciona\s+o\s+cancelamento",
         r"regras?\s+de\s+cancelamento",
         r"cancel\w*.{0,30}(perco|perde|perder|fica\s+retido|reembols)",
         r"(perco|perde|fica\s+retido).{0,25}(sinal|cancel)",
         r"cancel\w*.{0,30}(anteced[êe]ncia|8\s*h)"),
        _LH_CANCELAMENTO, "faq_politica_cancelamento",
    ),
    FaqEntry(
        "los_hombres", "pre",
        (r"(qual|quanto|como\s+funciona|precisa|tem\s+que|[ée]\s+preciso|valor\s+do).{0,40}\bsinal\b",
         r"\bsinal\b.{0,30}(quanto|qual|valor|pra\s+reservar|para\s+reservar)",
         r"tem\s+(algum\s+)?sinal", r"pede(m)?\s+(algum\s+)?sinal",
         r"precisa\s+(de\s+|dar\s+)?sinal", r"sinal\s+(pra|para)\s+reservar"),
        _lh_sinal, "faq_sinal",
    ),
    # Reembolso JTM: FAQ informativa ANTES do handoff de suporte — o
    # caminho oficial é a plataforma de pagamento; a notificação ao
    # Jonathan é mantida via critical_category.
    FaqEntry(
        "jontattomasso", "pre",
        (r"\breembolso\b", r"\bestorno\b", r"dinheiro\s+de\s+volta",
         r"quero\s+meu\s+dinheiro", r"\brefund\b", r"\bchargeback\b"),
        _JTM_REEMBOLSO, "faq_reembolso", critical_category="reembolso",
    ),
    # Parcerias JG (23/12/2026): bloco "pre" ANTES do preço do VIP —
    # pergunta de parceria nunca pode cair nos planos. Específicas
    # antes da genérica (mãe); frente B (cadastro) antes da A pra
    # "quero divulgar vocês" não cair na frente errada. Todas com a
    # guarda anti-handoff dentro do callable.
    FaqEntry(
        "jontattomasso", "pre",
        (r"j[áa]\s+(me\s+)?cadastr", r"\bme\s+cadastrei\b",
         r"\bfiz\s+(o\s+|meu\s+)?cad\w*str",
         r"enviei\s+(meu\s+|o\s+)?cad\w*str",
         r"cadastro[^.?!]{0,30}(aprovad|aceit|analis|retorno|novidade)",
         r"cad\w*str[^.?!]{0,30}(receberam|chegou)",
         r"novidade[^.?!]{0,25}cadastro",
         r"\bstatus\s+do\s+(meu\s+)?cadastro\b",
         r"already\s+registered", r"\bi\s+registered\b", r"ya\s+me\s+registr"),
        _PARCERIA_STATUS, "faq_parcerias_status",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"cadastr\w*[^.?!]{0,30}(canal|perfil)",
         r"cadrast\w*[^.?!]{0,30}(canal|perfil)",
         r"(canal|perfil)[^.?!]{0,30}cadastr\w*",
         r"como\s+(fa[çc]o|faco)\s+[^.?!]{0,20}cad\w*str",
         r"quero\s+(me\s+)?cadastr",
         r"\bqro\b[^.?!]{0,25}cad\w*str",
         r"cadastr?a?\s+[^.?!]{0,20}(fanpage|p[áa]gina|portal|blog)",
         r"posso\s+me\s+cadastr?a?\b", r"posso\s+me\s+cad\w*str",
         r"onde\s+[^.?!]{0,25}cad\w*str",
         r"cadastre-seu-canal",
         r"registrar\s+(meu\s+)?canal",
         r"\bsou\s+(influencer|influenciador|criador|blogueir\w*)",
         r"banco\s+de\s+(parceir|canais|influencer)",
         r"ser\s+contratado\s+[^.?!]{0,25}(influencer|canal|divulg)",
         r"como\s+(fa[çc]o|faco)\s+pra\s+ser\s+contratado",
         r"trabalhar\s+[^.?!]{0,20}divulg",
         r"(quero|qro)\s+divulga\w*\s+[^.?!]{0,20}(voc[êe]s|vcs|as\s+marcas|os\s+produtos)",
         r"(fanpage|portal|p[áa]gina\s+de\s+fofoca)[^.?!]{0,35}(cadastr|divulg|parceir)",
         r"register\s+my\s+channel", r"registrar\s+mi\s+canal"),
        _PARCERIA_CADASTRO, "faq_parcerias_cadastro",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"o\s+que\s+(precisa|preciso|tem\s+que|vai|entra)[^.?!]{0,35}cadastr",
         r"\brequisitos?\b",
         r"o\s+que\s+[^.?!]{0,12}(mando|envio|enviar|mandar|colocar)[^.?!]{0,25}(cadastro|cad\w*str)",
         r"documentos?[^.?!]{0,20}cadastr",
         r"informa\w+[^.?!]{0,25}cadastro",
         r"cadastro\s+completo",
         r"m[íi]dia\s*kit",
         r"(mandar|enviar|manda|envio)\s+[^.?!]{0,30}(m[ée]tricas|tabela|n[úu]meros)",
         r"m[ée]tricas\s+[^.?!]{0,20}cad\w*str",
         r"preciso\s+[^.?!]{0,35}tabela",
         r"quais\s+dados"),
        _PARCERIA_REQUISITOS, "faq_parcerias_requisitos",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bpermuta", r"troca\s+por\s+(divulga|produto|servi)",
         r"em\s+troca\s+(da|de|pela)\s+(divulga|publi|an[uú]nci)"),
        _PARCERIA_PERMUTA, "faq_parcerias_permuta",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bformatos?\b", r"\balcance\b", r"quantos\s+seguidores",
         r"(ele|voc[êe]s)\s+faz(em)?\s+[^.?!]{0,20}(stories|reels|review|live|ugc)",
         r"\bcombo\b", r"link\s+na\s+bio",
         r"presen[çc]a\s+[^.?!]{0,20}(evento|marca)",
         r"conte[úu]do\s+pronto", r"cria\s+do\s+zero",
         r"(grava|faz|posta)\s+[^.?!]{0,20}(reels|stories|publi)",
         r"\bpubli\b[^.?!]{0,20}(reels|stories|post)"),
        _PARCERIA_FORMATOS, "faq_parcerias_formatos",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bprazo\b", r"demora[^.?!]{0,30}(respond|retorn|analis)",
         r"quando\s+(voc[êe]s|a\s+equipe)\s+respond",
         r"q[un]anto\s+tempo", r"quanto\s+tempo\s+[^.?!]{0,20}(cham|respond|retorn|demora)",
         r"em\s+quanto\s+tempo[^.?!]{0,25}(respond|retorn|analis)",
         r"tempo\s+de\s+(resposta|retorno|an[áa]lise)",
         r"mandei\s+[^.?!]{0,35}(quando|retorno|resposta)"),
        _PARCERIA_PRAZO, "faq_parcerias_prazo",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"(e-?mail|email|contato)[^.?!]{0,25}(parceri|parceir|divulga|ag[êe]ncia|anunci|anucni)",
         r"contato\s+comercial",
         r"tem\s+[^.?!]{0,15}(e-?mail|email)\s+[^.?!]{0,20}(anunci|anucni|divulg|parceri)",
         r"onde\s+(mando|envio|mandar|enviar)\s+[^.?!]{0,20}proposta",
         r"pra\s+quem\s+(mando|envio)\s+[^.?!]{0,20}proposta",
         r"como\s+(falo|entro\s+em\s+contato)[^.?!]{0,30}parceri",
         r"contato\s+(pra|para|de)\s+parceri"),
        _PARCERIA_CONTATO, "faq_parcerias_contato",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"fora\s+do\s+brasil", r"fora\s+do\s+pa[íi]s",
         r"outr[oa]\s+(cidade|estado|pa[íi]s)", r"outros?\s+estados?",
         r"\bportugal\b", r"\bexterior\b",
         r"\binternacional\b[^.?!]{0,30}(parceri|parceir|divulga|an[uú]nci|marca|pode|aceita|trabalha)",
         r"(parceri|parceir|divulga|anunci|publi)\w*[^.?!]{0,30}internacional",
         r"(marca|empresa|loja)\s+[ée]\s+(de|do|da|dos|das)\b",
         r"(marca|empresa)\s+estrangeira",
         r"atendem?\s+(em|no|na|fora|a\s+regi)",
         r"atendem?\s+[^.?!]{0,25}(outros?\s+estados?|outras?\s+cidades?|fora|marcas)",
         r"regi[ãa]o\s+de\s+atua", r"[áa]rea\s+de\s+atua",
         r"loja\s+online|sem\s+loja\s+f[íi]sica", r"\brola\s+(parcer|parceir)",
         r"sou\s+de\s+[^.?!]{0,25}(posso|consigo|d[áa]\s+pra)[^.?!]{0,20}(parceri|parceir|divulga|anunci)"),
        _PARCERIA_ESCOPO, "faq_parcerias_escopo",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"modelos?\s+de\s+parceri", r"tipos?\s+de\s+parceri",
         r"\bafiliad", r"\bcomiss", r"\bembaixador",
         r"parceria\s+paga", r"quais\s+(os\s+|s[ãa]o\s+os\s+)?modelos",
         r"parceria\s+(recorrente|cont[íi]nua|mensal|fixa)",
         r"\brecorrente\b[^.?!]{0,20}parcer"),
        _PARCERIA_MODELOS, "faq_parcerias_modelos",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"contratar\s+(o\s+|ele|voc[êe]|jonathan)",
         r"contrate\s+(ele|o\s+jonathan)", r"me-contrate",
         r"quero\s+anunciar", r"(anunciar|anucniar)\s+(meu|minha|com|no|ele|aqui)",
         r"divulgar\s+(meu|minha|o\s+meu|a\s+minha)",
         r"(minha|meu)\s+(marca|empresa|produto|loja|neg[óo]cio)[^.?!]{0,45}(divulg|anunci|anucni|parceri|parceir|publi)",
         r"quero\s+(ele|o\s+jonathan|voc[êe])\s+divulgando",
         r"pra\s+contratar\b", r"para\s+contratar\b",
         r"quanto\s+(ele|voc[êe]s)\s+cobra", r"cobra\s+[^.?!]{0,20}(divulga|publi|anunci)",
         r"marca\s+aparecer|aparecer\s+nos\s+perfis",
         r"\bvitrine\b", r"onde\s+vejo\s+[^.?!]{0,30}(perfis|alcance|vitrine)",
         r"qro\s+(anunciar|anucniar)", r"qro\s+divulgar\s+(meu|minha)",
         r"divulgue\s+(meu|minha|o\s+meu|a\s+minha)", r"que\s+ele\s+divulg",
         r"hire\s+(him|jonathan|you)",
         r"promote\s+my\s+(brand|product|business)",
         r"advertise\s+(with|my)|cost\s+to\s+advertise|how\s+much[^.?!]{0,30}advertis",
         r"anunciar\s+mi\s+(marca|producto|empresa)"),
        _PARCERIA_CONTRATAR, "faq_parcerias_contratar",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bcollab", r"gravar\s+com\s+(ele|o\s+jonathan|voc[êe])",
         r"quero\s+(ser|virar)\s+modelo",
         r"ser\s+modelo\s+(dele|do\s+jonathan|nos\s+v)",
         r"participar\s+[^.?!]{0,20}(v[íi]deo|grava)"),
        _PARCERIA_COLLAB, "faq_parcerias_collab",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"(parcer|parceir)\w*", r"\bpatrocin", r"publicidade",
         r"\bpubli\b|publipost", r"\bpermuta",
         r"divulga\w*[^.?!]{0,35}(marca|produto|empresa|neg[óo]cio|loja)",
         r"(anunci|anucni)\w*[^.?!]{0,35}(produto|marca|empresa)",
         r"contratam\s+canais",
         r"\bpartnership", r"\bsponsor\w*", r"promote\s+(your|his)\s+(brand|product)",
         r"publicidad", r"\balianza", r"quiero\s+anunciar",
         # "Parceria" nos demais idiomas da base (a resposta-mãe é
         # i18n nos 30 — o gatilho precisa enxergar a palavra de cada
         # um, senão a mãe determinística nunca dispara fora de pt/en/es):
         r"partnerschaft|partenariat|partnerstwo|współpraca|partnerschap|samenwerking",
         r"партнёрств|партнерств|сотрудничеств",
         r"شراك|شراکت|مشارکت", r"haɗin\s+gwiwa",
         r"साझेदारी|भागीदारी|ਭਾਗੀਦਾਰੀ|ਸਾਂਝੇਦਾਰੀ|অংশীদারিত্ব",
         r"கூட்டாண்மை|భాగస్వామ్యం",
         r"พาร์ทเนอร์|พันธมิตร",
         r"提携|パートナーシップ|제휴|파트너십",
         r"合作推广|推广合作|商务合作",
         r"hợp\s+tác|đối\s+tác|ortaklık|işbirliği|kemitraan|kerjasama|perkongsian|ushirikiano|ubambiswano"),
        _jtm_parcerias, "faq_parcerias",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"quanto\s+custa", r"quanto\s+[ée]\s+(o|a|pra|para)", r"quais\s+(os|s[ãa]o\s+os)\s+planos",
         r"pre[çc]o\s+do\s+vip", r"preco\s+do\s+vip", r"valor\s+(da\s+assinatura|do\s+vip)", r"planos\s+do\s+vip",
         r"how\s+much", r"cu[áa]nto\s+cuesta",
         r"qnto\s+custa", r"qto\s+custa", r"quantu\s+custa", r"qanto\s+custa",
         r"pre[çc]o\s+da\s+assinatura", r"valor\s+do\s+grupo",
         r"quanto\s+sai\s+(o\s+)?(vip|grupo|plano)\b",
         # Correção 22/12/2026 (BUG 6, achado AO VIVO em produção):
         # a intenção de preço só era reconhecida em pt/en/es —
         # "Hallo, wie viel kostet das VIP?" era detectado como
         # alemão mas caía no handoff genérico de VIP (que dispara
         # por "\bvip\b" antes de qualquer preço), numa frase mista
         # alemão/português e SEM os planos. A FAQ é "pre" (antes do
         # handoff) e o template faq_preco_jtm existe nos 30
         # idiomas: faltava o GATILHO. Entram os idiomas europeus
         # principais: de (kostet/wie viel/preis), fr (combien/
         # prix/coûte), it (quanto costa/prezzo), nl (hoeveel kost/
         # prijs/kost), pl (ile kosztuje/kosztuje/jaka cena — "cena"
         # sozinha é palavra portuguesa, só entra na construção
         # polonesa). Intenção de COMPRA sem preço ("quero assinar",
         # "ich möchte abonnieren") NÃO casa nada daqui e segue pro
         # handoff/MadBot, como sempre.
         r"wie\s+viel\s+kostet", r"\bkostet\b", r"\bpreis\b",
         r"\bcombien\b", r"\bprix\b", r"co[ûu]te\b",
         r"quanto\s+costa", r"\bprezzo\b",
         r"hoeveel\s+kost", r"\bprijs\b", r"\bkost\b",
         r"ile\s+kosztuje", r"\bkosztuje\b", r"jaka\s+(jest\s+)?cena"),
        _jtm_preco, "faq_preco_planos",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"\bcupom\b", r"tem\s+(algum\s+)?desconto", r"desconto\s+(no|pro|pra|para)\s+vip"),
        _JTM_CUPOM, "faq_cupom",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"o\s+que\s+[ée]\s+(esse|o)\s+vip", r"o\s+que\s+tem\s+no\s+(grupo|vip)",
         r"como\s+[ée]\s+o\s+vip", r"o\s+que\s+rola\s+no\s+grupo",
         r"como\s+funciona\s+o\s+vip", r"o\s+que\s+eu\s+ganho\s+(com\s+|no\s+)?(o\s+)?vip"),
        _jtm_vip, "faq_o_que_e_vip",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"(ver|assistir|conte[úu]do|v[íi]deos?)\s+.{0,30}tatu", r"tatuando"),
        _JTM_TATUAGEM_CONTEUDO, "faq_conteudo_tatuagem",
    ),
    # ---------- pós-handoff: LH ----------
    FaqEntry(
        "los_hombres", "post",
        (r"hor[áa]rio\s+de\s+(funcionamento|atendimento)", r"funcionam?\s+at[ée]\s+que\s+horas",
         r"que\s+horas\b.{0,15}\b(abre|abrem|fecha|fecham|come[çc]a|termina)\b", r"\bdomingo\b",
         r"que\s+horas\s+(voc[êe]s\s+)?(abre|abrem|fecha|fecham)",
         r"\babre(m)?\s+hoje\b", r"\bfunciona(m)?\s+hoje\b", r"\batende(m)?\s+hoje\b"),
        _lh_horarios, "faq_horarios",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bendere[çc]o\b", r"onde\s+fica", r"como\s+chego", r"fica\s+onde",
         r"\blocaliza[çc][ãa]o\b", r"me\s+passa\s+o\s+endere[çc]o",
         r"qual\s+[ée]\s+o\s+endere[çc]o", r"endere[çc]o\s+de\s+voc[êe]s",
         r"onde\s+[ée]\s+(o\s+)?est[úu]dio"),
        _LH_ENDERECO, "faq_endereco",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bestacionamento\b", r"onde\s+(eu\s+)?estaciono", r"posso\s+estacionar",
         r"tem\s+onde\s+(parar|estacionar)", r"\bparking\b",
         r"vaga\s+(de|pra|para)\s+(carro|estacionar)"),
        _LH_ESTACIONAMENTO, "faq_estacionamento",
    ),
    # Correção 22/12/2026 (D4): site oficial do LH (não existia — caso
    # 50 da bateria sem IA).
    FaqEntry(
        "los_hombres", "post",
        (r"qual\s+(é\s+)?o\s+site", r"\bsite\s+de\s+voc[êe]s\b",
         r"link\s+do\s+site", r"\bsite\s+oficial\b",
         r"me\s+(passa|manda|envia)\s+o\s+(link\s+)?(do\s+)?site"),
        _LH_SITE, "faq_site",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"(link|formul[áa]rio|ficha|anamnese|apresenta[çc][ãa]o|quero\s+essa|agendar\s+essa)",),
        _lh_tecnica_links, "faq_tecnica_links",
    ),
    # Correção 22/12/2026 (D2): preço/duração por técnica NOMEADA vem
    # ANTES do resumo de preços — o callable valida intenção + técnica
    # e devolve vazio quando não é o caso (aí o resumo segue valendo).
    FaqEntry(
        "los_hombres", "post",
        (r"\bquanto\b", r"\bvalor", r"pre[çc]o", r"\bcusta", r"\bdura",
         r"quanto\s+tempo", r"\bdemora\b"),
        _lh_tecnica_preco, "faq_tecnica_preco",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\btabela\b", r"quanto\s+custa", r"quanto\s+[ée]\s+(a|uma)\s+massagem",
         r"pre[çc]os?\s+das?\s+massag", r"valores\s+das?\s+massag",
         r"qto\s+custa", r"qnto\s+custa", r"quantu\s+custa",
         r"pre[çc]o\s+da\s+massagem", r"valor\s+da\s+massagem",
         r"quanto\s+sai\s+(a\s+|uma\s+)?massagem"),
        _lh_precos, "faq_precos",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bformul[áa]rio\b", r"\banamnese\b", r"\bficha\b", r"[áa]rea\s+do\s+cliente"),
        _lh_formulario, "faq_formulario",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"formas?\s+de\s+pagamento", r"aceita(m)?\s+(cart[ãa]o|pix|dinheiro)",
         r"posso\s+pagar\s+(no|com|de)\s+(cart[ãa]o|pix|dinheiro)", r"pagar\s+no\s+(cart[ãa]o|pix)",
         r"como\s+(eu\s+)?(fa[çc]o\s+(pra|para)\s+|posso\s+)?pagar",
         r"precisa\s+pagar\s+antes", r"pagamento\s+antecipado", r"paga\s+antes"),
        _LH_PAGAMENTO, "faq_pagamento",
    ),
    FaqEntry("los_hombres", "post", (r"\bcashback\b",), _LH_CASHBACK, "faq_cashback"),
    # Parcerias JG no LH (23/12/2026): FAQ curta — parceria/divulgação
    # NÃO é atendimento de massagem; aponta pro hub e pro bot do JTM.
    FaqEntry(
        "los_hombres", "post",
        (r"parcer\w*", r"\bpatrocin", r"publicidade", r"\bpubli\b",
         r"divulgar\s+(minha|meu|a\s+minha|o\s+meu|marca|produto)",
         r"anunciar\s+(meu|minha|com\s+voc[êe]s)",
         r"\bpartnership", r"\bsponsor\w*", r"\balianza",
         r"promote\s+my\s+brand", r"advertise\s+my",
         r"partnerschaft|partenariat|partnerstwo|współpraca|partnerschap",
         r"партнёрств|партнерств", r"شراك",
         r"提携|パートナーシップ|제휴|파트너십", r"商务合作"),
        _lh_parcerias, "faq_parcerias",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bindica[çc][ãa]o\b", r"\bindicar\b", r"indicar\s+(um|uma|algu[ée]m|amig)"),
        _LH_INDICACAO, "faq_indicacao",
    ),
    # ---------- pós-handoff: JTM ----------
    # Correção 22/12/2026 (C2): site oficial do JTM (não existia — caso
    # 9 da bateria sem IA: "me passa o link do site" caía no fallback).
    FaqEntry(
        "jontattomasso", "post",
        (r"link\s+do\s+site", r"qual\s+(é\s+)?o\s+site",
         r"me\s+(passa|manda|envia)\s+o\s+(link\s+)?(do\s+)?site",
         r"\bsite\s+oficial\b", r"endere[çc]o\s+do\s+site"),
        _JTM_SITE, "faq_site",
    ),
    FaqEntry(
        "jontattomasso", "post",
        (r"\bgr[áa]tis\b", r"\bgratuito\b", r"pr[ée]via", r"\bamostra\b", r"\bfree\b",
         r"conte[úu]do\s+gr[áa]tis", r"teste\s+gr[áa]tis"),
        _JTM_GRATIS, "faq_gratis_previas",
    ),
    FaqEntry(
        "jontattomasso", "post",
        (r"\bonlyfans\b", r"\bprivacy\b", r"\bbluesky\b", r"\btwitter\b", r"qual\s+o\s+x\s+dele"),
        _JTM_PLATAFORMAS, "faq_plataformas",
    ),
    FaqEntry(
        "jontattomasso", "post",
        (r"\bmassag", r"\bmasaje\b"),
        _JTM_MASSAGEM, "faq_massagem_cruzado",
    ),
    FaqEntry(
        "jontattomasso", "post",
        (r"\bensaio\b", r"\bfotografia\b", r"\bfot[óo]grafo\b", r"\bfotografar\b",
         r"fotos?\s+de\s+casamento", r"\bboudoir\b"),
        _JTM_FOTOGRAFIA, "faq_fotografia_cruzado",
    ),
    # Privacidade/fatura é "pre": no "post" ela perdia para o handoff de
    # vendas quando a pergunta citava "assinar" (bateria 18/12/2026:
    # "o que aparece na fatura do cartão se eu assinar?").
    FaqEntry(
        "jontattomasso", "pre",
        (r"\blgpd\b", r"meus\s+dados", r"\bprivacidade\b", r"sigilo\s+da\s+assinatura",
         r"algu[ée]m\s+fica\s+sabendo", r"aparece\s+meu\s+nome", r"\bfatura\b"),
        _JTM_PRIVACIDADE, "faq_privacidade",
    ),
    # ---------- pós-handoff: identidade (os dois) ----------
    FaqEntry(
        "los_hombres", "post",
        (r"voc[êe]\s+[ée]\s+(um\s+)?(rob[ôo]|bot|m[áa]quina)", r"voc[êe]\s+[ée]\s+humano",
         r"[ée]\s+o\s+jonathan\s+(mesmo|que\s+(t[áa]|est[áa]))", r"quem\s+(responde|est[áa]\s+falando|t[áa]\s+falando)"),
        _identidade, "faq_identidade",
    ),
    FaqEntry(
        "jontattomasso", "post",
        (r"voc[êe]\s+[ée]\s+(um\s+)?(rob[ôo]|bot|m[áa]quina)", r"voc[êe]\s+[ée]\s+humano",
         r"[ée]\s+(voc[êe]|o\s+jonathan)\s+mesmo", r"[ée]\s+o\s+jonathan\s+(mesmo|que\s+(t[áa]|est[áa]))",
         r"quem\s+(responde|est[áa]\s+falando|t[áa]\s+falando)"),
        _identidade, "faq_identidade",
    ),
)


def route_faq(org: OrgConfig, text: str, stage: str, language: str = "pt-BR") -> FaqHit | None:
    """Retorna a resposta determinística da etapa pedida, ou None.

    Trava de idioma: resposta em string pura é texto pt-BR fixo — para quem
    não fala pt-BR ela NÃO dispara (a conversa segue para a IA, que responde
    no idioma do usuário). Só disparam fora do pt as respostas callables,
    que são localizadas via i18n.
    """
    t = _fix_price_typos(text or "")
    if stage == "pre":
        # Conversa básica pura (saudação/agradecimento/despedida) é
        # resposta fixa ANTES de tudo — nunca depende da IA (Fase 2).
        kind = _smalltalk_kind(t)
        if kind is not None:
            return FaqHit(
                answer=_smalltalk_answer(org, kind, language),
                reason=_SMALLTALK_REASONS[kind],
            )
    for entry in _ENTRIES:
        if entry.org_id != org.org_id or entry.stage != stage:
            continue
        if not _has(t, *entry.patterns):
            continue
        if not callable(entry.answer) and language != "pt-BR":
            continue  # texto pt-BR fixo não sai para outro idioma
        answer = entry.answer(org, t, language) if callable(entry.answer) else entry.answer
        if not answer:
            continue  # resposta dinâmica vazia (ex.: técnica não encontrada)
        return FaqHit(answer=answer, reason=entry.reason, critical_category=entry.critical_category)
    return None
