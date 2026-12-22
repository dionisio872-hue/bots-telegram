"""Detecção e resolução de idioma dos bots (30 idiomas do plugin).

Ordem de resolução (service.py):
  1. preferência SALVA do usuário (seletor de idioma no /start);
  2. `language_code` que o Telegram entrega em toda mensagem
     (sinal primário — normalizado por `normalize_language_code`);
  3. heurística de texto deste módulo (fallback).

Heurística de texto:
- escrita própria decide primeiro — kana (ja) ANTES do Han (zh-CN),
  porque japonês usa kanji mas só ele tem kana;
- escritas compartilhadas são desambiguadas por palavras-marcador:
  devanágari (hi × mr) e arábica (ar × fa × ur);
- alfabeto latino: pontuação por stopwords dos 16 idiomas latinos da
  lista, com conjuntos reforçados contra as colisões conhecidas
  (nl "hallo/massage", vi "massage", it × pt "quanto").

Na dúvida, pt-BR. Os códigos canônicos são os do plugin:
pt-BR, en, es, fil, th, de, fr, hi, zh-CN, ar, ms, zu, ru, ja, id,
ko, bn, ur, it, vi, tr, pa, ta, fa, sw, mr, te, ha, pl, nl.
"""
from __future__ import annotations

import re

# Os 30 idiomas do plugin (GET /capacidades, plugin 0.5.40, 18/12/2026).
LANGUAGE_CODES: tuple[str, ...] = (
    "pt-BR", "en", "es", "fil", "th", "de", "fr", "hi", "zh-CN", "ar",
    "ms", "zu", "ru", "ja", "id", "ko", "bn", "ur", "it", "vi",
    "tr", "pa", "ta", "fa", "sw", "mr", "te", "ha", "pl", "nl",
)

# Nome nativo de cada idioma (prompt da IA e botões do seletor).
LANGUAGE_NAMES: dict[str, str] = {
    "pt-BR": "Português (Brasil)",
    "en": "English",
    "es": "Español",
    "fil": "Filipino",
    "th": "ไทย",
    "de": "Deutsch",
    "fr": "Français",
    "hi": "हिन्दी",
    "zh-CN": "中文",
    "ar": "العربية",
    "ms": "Bahasa Melayu",
    "zu": "isiZulu",
    "ru": "Русский",
    "ja": "日本語",
    "id": "Bahasa Indonesia",
    "ko": "한국어",
    "bn": "বাংলা",
    "ur": "اردو",
    "it": "Italiano",
    "vi": "Tiếng Việt",
    "tr": "Türkçe",
    "pa": "ਪੰਜਾਬੀ",
    "ta": "தமிழ்",
    "fa": "فارسی",
    "sw": "Kiswahili",
    "mr": "मराठी",
    "te": "తెలుగు",
    "ha": "Hausa",
    "pl": "Polski",
    "nl": "Nederlands",
}

# Bandeira do botão do seletor (quando há uma clara).
LANGUAGE_FLAGS: dict[str, str] = {
    "pt-BR": "🇧🇷", "en": "🇬🇧", "es": "🇪🇸", "fil": "🇵🇭", "th": "🇹🇭",
    "de": "🇩🇪", "fr": "🇫🇷", "hi": "🇮🇳", "zh-CN": "🇨🇳", "ar": "🇸🇦",
    "ms": "🇲🇾", "zu": "🇿🇦", "ru": "🇷🇺", "ja": "🇯🇵", "id": "🇮🇩",
    "ko": "🇰🇷", "bn": "🇧🇩", "ur": "🇵🇰", "it": "🇮🇹", "vi": "🇻🇳",
    "tr": "🇹🇷", "pa": "🇮🇳", "ta": "🇮🇳", "fa": "🇮🇷", "sw": "🇰🇪",
    "mr": "🇮🇳", "te": "🇮🇳", "ha": "🇳🇬", "pl": "🇵🇱", "nl": "🇳🇱",
}

# ---------------------------------------------------------------------------
# Normalização do language_code do Telegram
# ---------------------------------------------------------------------------

_CODE_ALIASES: dict[str, str] = {
    "pt": "pt-BR",
    "pt-br": "pt-BR",
    "tl": "fil",          # Telegram usa tl para filipino/tagalo
    "fil": "fil",
    "zh": "zh-CN",
    "zh-hans": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-hans-cn": "zh-CN",
    "zh-hant": "zh-CN",   # o bot só tem zh-CN (simplificado, como o plugin)
    "zh-tw": "zh-CN",
    "zh-hk": "zh-CN",
    "zh-mo": "zh-CN",
    "zh-sg": "zh-CN",
}


def normalize_language_code(code: str | None) -> str | None:
    """Normaliza o language_code do Telegram para um dos 30 códigos.

    Retorna None quando o código não corresponde a nenhum dos 30
    idiomas suportados (aí vale a heurística de texto).
    """
    if not code:
        return None
    c = str(code).strip().lower().replace("_", "-")
    if not c:
        return None
    if c in _CODE_ALIASES:
        return _CODE_ALIASES[c]
    if c in LANGUAGE_NAMES:
        return c
    primary = c.split("-")[0]
    if primary in _CODE_ALIASES:
        return _CODE_ALIASES[primary]
    if primary in LANGUAGE_NAMES:
        return primary
    return None


def resolve_language(
    text: str = "",
    language_code: str | None = None,
    saved: str | None = None,
    default: str = "pt-BR",
) -> str:
    """Resolve o idioma efetivo: salvo > language_code > texto > padrão."""
    if saved and saved in LANGUAGE_NAMES:
        return saved
    from_code = normalize_language_code(language_code)
    if from_code is not None:
        return from_code
    return detect_language(text, default=default)


# ---------------------------------------------------------------------------
# Heurística de texto — escritas
# ---------------------------------------------------------------------------

def _has_range(text: str, lo: int, hi: int) -> bool:
    return any(lo <= ord(ch) <= hi for ch in text)


# Palavras-marcador para escritas compartilhadas (busca por substring,
# porque os tokenizadores latinos quebram as matras do devanágari).
_MR_MARKERS = (
    "म्हणजे", "आहे", "तुमची", "तुमच्या", "मला", "करायचा", "करायची",
    "मध्ये", "मसाजची", "नमस्कार", "उघडण्याची",
)
_HI_MARKERS = (
    "क्या", "मैं", "चाहता", "चाहती", "हूँ", "मालिश", "कीमत कितनी",
    "नमस्ते", "है", "बुक करना",
)

# Urdu tem letras que persa/árabe não usam: ے ھ ڑ ٹ ڈ ں
_UR_CHARS = "ےھڑٹڈں"
# Palavras-marcador (texto sem diacríticos arábicos, ver _normalize_arabic).
_UR_WORDS = ("ہے", "کیا", "میں", "نہیں", "آپ", "چاہتا", "ہوں", "ادائیگی", "سبسکرائب", "مساج", "کرنا")
_FA_WORDS = ("شما", "است", "چقدر", "چیست", "ماساژ", "خواه", "می‌", "در", "را", "سلام", "ساعات کاری", "رزرو", "مشترک", "چگونه", "پرداخت")
_AR_WORDS = ("مرحبا", "ما هي", "كم", "سعر", "أريد", "اريد", "الاشتراك", "كيف", "أدفع", "ادفع", "التدليك", "ساعات العمل", "حجز", "المحتوى", "المجموعة", "لديكم")


def _normalize_arabic(text: str) -> str:
    """Tira os diacríticos (harakat/tanwin) e unifica as formas do alif."""
    out = []
    for ch in text:
        o = ord(ch)
        if 0x064B <= o <= 0x0652 or o == 0x0670:
            continue
        if ch in "أإآ":
            ch = "ا"
        out.append(ch)
    return "".join(out)


def _count_markers(text: str, markers: tuple[str, ...]) -> int:
    return sum(1 for m in markers if m in text)


def _detect_arabic_script(text: str) -> str:
    """Desambigua ar × fa × ur dentro da escrita arábica."""
    if any(ch in text for ch in _UR_CHARS):
        return "ur"
    norm = _normalize_arabic(text)
    scores = {
        "ur": _count_markers(norm, _UR_WORDS),
        "fa": _count_markers(norm, _FA_WORDS),
        "ar": _count_markers(norm, _AR_WORDS),
    }
    best = max(scores, key=lambda k: scores[k])
    if scores[best] == 0:
        # Sem marcador: ی/ک (yeh/kaf persas) indicam fa/ur; senão, árabe.
        if "ی" in text or "ک" in text:
            return "fa"
        return "ar"
    if scores["ar"] == scores[best] and best != "ar" and ("ی" in text or "ک" in text):
        return best  # empate com árabe perde para fa/ur se há yeh/kaf persa
    return best


def _detect_devanagari(text: str) -> str:
    """Desambigua hi × mr dentro do devanágari."""
    mr = _count_markers(text, _MR_MARKERS)
    hi = _count_markers(text, _HI_MARKERS)
    return "mr" if mr > hi else "hi"


def _detect_by_script(text: str) -> str | None:
    # Kana ANTES do Han: japonês usa kanji, mas só ele tem kana (bug v1).
    if _has_range(text, 0x3040, 0x30FF):
        return "ja"
    if _has_range(text, 0xAC00, 0xD7AF):
        return "ko"
    if _has_range(text, 0x0E00, 0x0E7F):
        return "th"
    if _has_range(text, 0x0980, 0x09FF):
        return "bn"
    if _has_range(text, 0x0A00, 0x0A7F):
        return "pa"
    if _has_range(text, 0x0B80, 0x0BFF):
        return "ta"
    if _has_range(text, 0x0C00, 0x0C7F):
        return "te"
    if _has_range(text, 0x0900, 0x097F):
        return _detect_devanagari(text)
    if _has_range(text, 0x0600, 0x06FF) or _has_range(text, 0x0750, 0x077F) or _has_range(text, 0x08A0, 0x08FF):
        return _detect_arabic_script(text)
    if _has_range(text, 0x0400, 0x04FF):
        return "ru"
    if _has_range(text, 0x4E00, 0x9FFF):
        return "zh-CN"
    return None


# ---------------------------------------------------------------------------
# Heurística de texto — alfabeto latino (stopwords)
# ---------------------------------------------------------------------------
# Correção 22/12/2026 (bateria sem IA): textos curtos pt-BR caíam como
# HOLANDÊS porque "me" só existia na lista nl — "me passa o link do
# site", "ninguém vai me responder??" e "me machuquei durante a sessão"
# pontuavam 1×0 pro nl. "me" e "passa" entraram na lista pt-BR (são
# palavras portuguesas de verdade): no empate, o desempate pró-pt-BR
# decide. Inglês curto com typo ("speak germany", "speack") ganhou
# marcadores próprios em en ("speak", "speack", "german", "germany").

_STOPWORDS: dict[str, tuple[str, ...]] = {
    "en": ("thanks", "want", "how", "much", "price", "schedule", "book", "massage",
           "where", "when", "you", "the", "please", "hello", "have", "what", "is",
           "are", "speak", "speack", "german", "germany", "english"),
    "es": ("gracias", "quiero", "cuánto", "cuanto", "cuesta", "precio", "horario", "reservar",
           "masaje", "dónde", "donde", "usted", "hola", "tiene", "qué", "grupo"),
    "fr": ("merci", "veux", "combien", "prix", "horaire", "réserver", "reserver",
           "massage", "où", "vous", "bonjour", "avez", "quel", "contenu"),
    "it": ("grazie", "voglio", "quanto", "costa", "prezzo", "orario", "orari", "prenotare",
           "massaggio", "dove", "ciao", "avete", "vorrei", "quali", "sono", "vostri",
           "apertura", "contenuti", "gruppo", "abbonarmi", "pago", "cos"),
    "de": ("danke", "möchte", "moechte", "wie", "viel", "preis", "termin", "buchen",
           "massage", "wo", "hallo", "haben", "ich", "welche", "inhalte", "gruppe"),
    "pt-BR": ("obrigado", "obrigada", "quero", "quanto", "custa", "preço", "preco", "horário", "horario",
              "agendar", "reservar", "massagem", "você", "voce", "onde", "fica", "para", "com",
              "vocês", "funcionamento", "posso", "pra", "pro", "sinal", "não", "nao", "está",
              "estou", "também", "fazer", "preciso", "consigo", "me", "passa"),
    "fil": ("kumusta", "ano", "ang", "ng", "magkano", "gusto", "kong", "paano", "ako",
            "ninyo", "anong", "nasa", "oras", "operasyon", "masahe", "magbabayad", "grupo"),
    "ms": ("apakah", "berapakah", "urutan", "menempah", "kandungan", "kumpulan", "melanggan",
           "waktu", "operasi", "anda", "saya", "ingin", "apa", "itu", "bagaimana", "cara",
           "membayar", "harga", "dalam", "halo"),
    "id": ("berapa", "pijat", "operasionalnya", "memesan", "konten", "saja", "yang", "grup",
           "berlangganan", "membayarnya", "jam", "saya", "ingin", "apa", "itu", "bagaimana", "cara"),
    "zu": ("sawubona", "yiziphi", "izikhathi", "zokuvula", "kwakho", "kubiza", "malini",
           "ukubhucunga", "ngifuna", "ukubhukha", "iyini", "yikuphi", "okuqukethwe",
           "okukhona", "eqenjini", "ukubhalisela", "ngikhokha", "kanjani"),
    "vi": ("xin", "chào", "giờ", "mở", "cửa", "của", "bạn", "là", "mấy", "muốn", "đặt",
           "lịch", "tại", "tôi", "gì", "nhóm", "nội", "dung", "đăng", "ký", "thanh",
           "toán", "thế", "nào", "bao", "nhiêu", "giá", "có", "trong"),
    "tr": ("merhaba", "çalışma", "saatleriniz", "nedir", "masaj", "ücreti", "kadar",
           "randevusu", "almak", "istiyorum", "grupta", "içerikler", "abone", "olmak",
           "nasıl", "ödeme", "yaparım", "tür"),
    "sw": ("jambo", "saa", "zako", "za", "kufungua", "ni", "zipi", "bei", "ya", "masaji",
           "kiasi", "gani", "nataka", "kuhifadhi", "nini", "kuna", "maudhui", "ndani",
           "kikundi", "kujisajili", "ninalipa", "vipi"),
    "ha": ("sannu", "menene", "nawa", "ne", "farashin", "tausa", "ina", "son", "yin",
           "ajiyar", "wane", "abun", "ciki", "cikin", "rukunin", "rajista", "yaya",
           "zan", "biya", "buɗewa", "lokutan"),
    "pl": ("cześć", "jakie", "są", "wasze", "godziny", "otwarcia", "ile", "kosztuje",
           "masaż", "chcę", "zarezerwować", "grupie", "treści", "zasubskrybować",
           "jak", "zapłacić", "jest", "grupie"),
    "nl": ("wat", "zijn", "uw", "openingstijden", "hoeveel", "kost", "een", "boeken",
           "wil", "abonneren", "betaal", "welke", "content", "zit", "er", "groep",
           "ik", "hoe", "me"),
}


def detect_language(text: str, default: str = "pt-BR") -> str:
    """Retorna o código (um dos 30) do idioma provável do texto."""
    if not text or not text.strip():
        return default
    by_script = _detect_by_script(text)
    if by_script is not None:
        return by_script
    words = re.findall(r"[^\W\d_]+", text.lower())
    if not words:
        return default
    scores = {lang: sum(1 for w in words if w in stops) for lang, stops in _STOPWORDS.items()}
    # Empate: pt-BR vence — é o idioma da casa; palavras curtas e
    # compartilhadas ("pago", "quanto", "reservar") não podem virar a
    # conversa de um brasileiro para it/es por ordem de dicionário.
    best = max(scores, key=lambda k: (scores[k], k == "pt-BR"))
    if scores[best] == 0:
        return default
    return best
