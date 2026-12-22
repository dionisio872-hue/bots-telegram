"""Detecção e resolução de idioma dos bots (30 idiomas do plugin).

Ordem de resolução (service.py) — regra do Jonathan, 22/12/2026,
"a fala do usuário manda" (correção pós-ao vivo do seletor 1x):
  1. TEXTO com detecção CONFIANTE (`detect_language_confident`) —
     vence inclusive a preferência salva e o `language_code`. Motivo:
     o Telegram de brasileiro manda language_code="pt" em TODA
     mensagem; com a ordem antiga (salvo > code > texto), quem
     escrevia em inglês recebia português e o seletor nunca disparava
     (provado ao vivo e em reprodução: detect_language("Hello are you
     speack germany") = en, mas resolve_language(..., "pt") = pt-BR);
  2. preferência SALVA do usuário (seletor de idioma no /start);
  3. `language_code` que o Telegram entrega em toda mensagem
     (normalizado por `normalize_language_code`);
  4. heurística de texto (fallback) e, no limite, o padrão pt-BR.

Texto confiante ≠ salvo NÃO sobrescreve o salvo: vale só pra aquela
mensagem; a troca definitiva continua sendo pelo seletor.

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
import unicodedata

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
# Busca de idioma por nome (seletor com busca, 22/12/2026)
# ---------------------------------------------------------------------------
# O usuário digita o nome do idioma ("Polski", "Türkçe", "한국어",
# "turco", "mandarin"...) e o bot reconhece. Índice por código: nome
# nativo (LANGUAGE_NAMES), nome em inglês, nome em português, o
# próprio código ("pt", "en", "zh-cn") e apelidos comuns. Casamento
# com normalização (minúsculas, sem acentos/marcas combinantes):
# exato > começa com > contém; desempate pela ordem de LANGUAGE_CODES.

# Nome em inglês de cada idioma.
LANGUAGE_NAMES_EN: dict[str, str] = {
    "pt-BR": "Portuguese", "en": "English", "es": "Spanish",
    "fil": "Filipino", "th": "Thai", "de": "German", "fr": "French",
    "hi": "Hindi", "zh-CN": "Chinese", "ar": "Arabic", "ms": "Malay",
    "zu": "Zulu", "ru": "Russian", "ja": "Japanese", "id": "Indonesian",
    "ko": "Korean", "bn": "Bengali", "ur": "Urdu", "it": "Italian",
    "vi": "Vietnamese", "tr": "Turkish", "pa": "Punjabi", "ta": "Tamil",
    "fa": "Persian", "sw": "Swahili", "mr": "Marathi", "te": "Telugu",
    "ha": "Hausa", "pl": "Polish", "nl": "Dutch",
}

# Nome em português de cada idioma.
LANGUAGE_NAMES_PT: dict[str, str] = {
    "pt-BR": "português", "en": "inglês", "es": "espanhol",
    "fil": "filipino", "th": "tailandês", "de": "alemão", "fr": "francês",
    "hi": "hindi", "zh-CN": "chinês", "ar": "árabe", "ms": "malaio",
    "zu": "zulu", "ru": "russo", "ja": "japonês", "id": "indonésio",
    "ko": "coreano", "bn": "bengali", "ur": "urdu", "it": "italiano",
    "vi": "vietnamita", "tr": "turco", "pa": "punjabi", "ta": "tâmil",
    "fa": "persa", "sw": "suaíli", "mr": "marati", "te": "télugo",
    "ha": "hauçá", "pl": "polonês", "nl": "holandês",
}

# Apelidos e grafias alternativas que o usuário realmente digita.
# Inclui ERROS DE DIGITAÇÃO comuns como gatilhos exatos (pedido do
# Jonathan, 22/12/2026, depois de digitar "Wnglish" no celular e cair
# no "não encontrei"). A camada PRINCIPAL contra typo é o fuzzy
# (`search_languages_fuzzy`, distância de Damerau-Levenshtein) — os
# apelidos daqui são complemento: só entram erros que o fuzzy NÃO
# alcança (ex.: "portuga", distância 3 de "portugues") ou que valem
# ter comportamento determinístico (ex.: "aleman", que em espanhol é
# o nome certo do alemão; "wnglish"/"inglish"/"englis", os typos que
# ele mesmo citou).
LANGUAGE_SEARCH_ALIASES: dict[str, tuple[str, ...]] = {
    "pt-BR": ("português brasileiro", "brazilian portuguese", "brasileiro",
              "portuga"),
    "en": ("wnglish", "inglish", "englis"),
    "es": ("castelhano", "castilian", "español"),
    "fil": ("tagalog", "tagalo"),
    "de": ("aleman",),
    "zh-CN": ("mandarin", "mandarim", "mandarin chinese", "chinês simplificado"),
    "fa": ("farsi",),
    "ko": ("hangul",),
    "pa": ("panjabi",),
    "bn": ("bangla",),
    "nl": ("neerlandês",),
    "ja": ("nihongo",),
}


def _normalize_search(text: str) -> str:
    """Minúsculas, sem acentos nem marcas combinantes, só alfanumérico
    separado por espaços. Aplicada IGUAL na consulta e nos termos do
    índice — escritas com marcas próprias (devanágari, tâmil, hangul)
    casam porque os dois lados passam pela mesma normalização."""
    decomposed = unicodedata.normalize("NFD", (text or "").lower())
    stripped = "".join(
        ch for ch in decomposed if unicodedata.category(ch) not in ("Mn", "Me")
    )
    return " ".join(
        "".join(ch if ch.isalnum() else " " for ch in stripped).split()
    )


def _search_terms(code: str) -> tuple[str, ...]:
    terms = [
        LANGUAGE_NAMES[code],
        LANGUAGE_NAMES_EN[code],
        LANGUAGE_NAMES_PT[code],
        code,
        code.split("-")[0],
        *LANGUAGE_SEARCH_ALIASES.get(code, ()),
    ]
    return tuple(dict.fromkeys(_normalize_search(t) for t in terms if t))


_SEARCH_INDEX: dict[str, tuple[str, ...]] = {
    code: _search_terms(code) for code in LANGUAGE_CODES
}


def search_languages_scored(query: str) -> list[tuple[str, int]]:
    """Códigos que casam com o nome digitado, COM a força do
    casamento: [(código, força)] — 3 = termo inteiro/código exato,
    2 = prefixo de um termo, 1 = contém (substring). Ordenado da
    força maior pra menor, desempate pela ordem de LANGUAGE_CODES.

    A força importa (mega-bateria 22/12/2026, BUG 1): match ÚNICO
    fraco aplicava o idioma ERRADO em silêncio — "Thi" casava por
    CONTÉM dentro de "marathi" (mr) e "Tail" por PREFIXO de
    "tailandes" (th), e o fluxo aplicava direto. Quem chama decide
    pela força: direto só com exato (3); prefixo/contém (2/1) viram
    candidatos pra confirmação, salvo resgate do fuzzy."""
    q = _normalize_search(query)
    if not q:
        return []
    scored: list[tuple[int, int, str]] = []
    for position, code in enumerate(LANGUAGE_CODES):
        best = 0
        for term in _SEARCH_INDEX[code]:
            if term == q:
                best = max(best, 3)
            elif term.startswith(q):
                best = max(best, 2)
            elif len(q) >= 3 and (q in term or (len(term) >= 3 and term in q)):
                best = max(best, 1)
        if best:
            scored.append((-best, position, code))
    scored.sort()
    return [(code, -neg) for neg, _pos, code in scored]


def search_languages(query: str) -> list[str]:
    """Códigos que casam com o nome digitado, do casamento mais forte
    pro mais fraco (exato > começa com > contém; contém só com
    consulta de 3+ letras, pra "en"/"pt" não pescarem substrings).
    Lista vazia = nada encontrado."""
    return [code for code, _strength in search_languages_scored(query)]


# ---------------------------------------------------------------------------
# Busca tolerante a erro de digitação (fuzzy, 22/12/2026)
# ---------------------------------------------------------------------------
# Pedido do Jonathan: digitou "Wnglish" (o W é vizinho do E no
# teclado) e o bot respondeu "não encontrei". Quando o casamento
# exato/começa/contém de `search_languages` volta VAZIO, esta camada
# compara a consulta com cada termo do índice pela distância de
# Damerau-Levenshtein — substituição, inserção, deleção e TRANSPOSIÇÃO
# de letras vizinhas custam 1 (transposição cobre o erro clássico de
# digitar as letras fora de ordem, ex.: "Enlgish"). Limiar por tamanho
# do termo: ≤1 até 5 letras; ≤2 nos maiores. Termos comparados: os do
# índice E cada palavra deles ("bahasa" sozinho, de "Bahasa Melayu"/
# "Bahasa Indonesia" — é assim que "bahsa" acha ms E id).
# Quem chama (service) decide: 1 candidato a distância 1 = erro óbvio
# de uma tecla, aplica direto; vários candidatos ou distância 2 =
# "você quis dizer…?" com teclado de confirmação.


def _dl_distance(a: str, b: str, limit: int) -> int:
    """Damerau-Levenshtein (string alignment ótimo) com corte:
    retorna `limit + 1` assim que a distância passa do limite."""
    la, lb = len(a), len(b)
    if abs(la - lb) > limit:
        return limit + 1
    if a == b:
        return 0
    prev2: list[int] | None = None
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        row_min = cur[0]
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if (
                i > 1 and j > 1 and prev2 is not None
                and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]
            ):
                cur[j] = min(cur[j], prev2[j - 2] + 1)
            row_min = min(row_min, cur[j])
        if row_min > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[lb]


def _fuzzy_terms(code: str) -> tuple[str, ...]:
    """Termos do índice + palavras individuais deles (≥3 letras).

    Correção 22/12/2026 (mega-bateria, BUG 1): os CÓDIGOS de 2
    letras ("hi", "ko", "pl"...) saíram do índice fuzzy — uma
    consulta de 3 letras fica a distância 1 de vários códigos e o
    ruído empatava o vencedor claro ("Thi" empatava th × hi pelo
    código "hi"; o tailandês é via "thai", distância 1, único).
    Código é pra casamento EXATO (search_languages), não pra fuzzy."""
    terms: list[str] = []
    for term in _SEARCH_INDEX[code]:
        if len(term) >= 3:
            terms.append(term)
        terms.extend(w for w in term.split() if len(w) >= 3)
    return tuple(dict.fromkeys(terms))


_FUZZY_INDEX: dict[str, tuple[str, ...]] = {
    code: _fuzzy_terms(code) for code in LANGUAGE_CODES
}


def _fuzzy_limit(term: str) -> int:
    return 1 if len(term) <= 5 else 2


def search_languages_fuzzy(query: str) -> list[tuple[str, int]]:
    """Candidatos por semelhança de digitação: [(código, distância)],
    únicos por idioma (vale a MENOR distância do idioma), ordenados
    por (distância, menor termo que casou, ordem de LANGUAGE_CODES),
    no máximo 3. Só faz sentido chamar quando `search_languages`
    voltou vazio — exato sempre vence o fuzzy (é o que protege "en",
    "bahasa" e os nomes curtos de desvio)."""
    q = _normalize_search(query)
    if len(q) < 3:
        return []
    best: dict[str, tuple[int, int, int]] = {}
    for position, code in enumerate(LANGUAGE_CODES):
        for term in _FUZZY_INDEX[code]:
            limit = _fuzzy_limit(term)
            d = _dl_distance(q, term, limit)
            if d <= limit:
                candidate = (d, len(term), position)
                if code not in best or candidate < best[code]:
                    best[code] = candidate
    ranked = sorted(best.items(), key=lambda item: item[1])
    return [(code, dist) for code, (dist, _len, _pos) in ranked[:3]]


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
    """Resolve o idioma efetivo: TEXTO CONFIANTE > salvo > code > padrão.

    A fala do usuário manda (regra 22/12/2026): se o texto tem idioma
    detectável com confiança, é ele — mesmo contra a preferência salva
    e contra o language_code (o Telegram de brasileiro manda "pt" em
    toda mensagem). Sem texto confiante, vale a ordem clássica:
    salvo > language_code > heurística de texto > padrão.
    """
    confident = detect_language_confident(text)
    if confident is not None:
        return confident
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


def _detect_script_confident(text: str) -> str | None:
    """Idioma pela escrita, só quando a escrita é evidência CONFIÁVEL.

    Escritas exclusivas de um dos 30 idiomas (kana, hangul, thai,
    bengali, gurmukhi, tamil, telugu, cirílico, han) decidem sozinhas.
    Nas escritas COMPARTILHADAS, a desambiguação precisa de evidência
    positiva, senão o palpite de `_detect_by_script` não é confiável:
    - devanágari (hi × mr): algum marcador de hi ou de mr no texto;
    - arábica (ar × fa × ur): letra exclusiva do urdu (ے ھ ڑ ٹ ڈ ں), ou
      o idioma vencedor com ≥2 marcadores. Com 1 só, o "marcador" pode
      ser substring de outra palavra — caso real: o "سلام" (fa) dentro
      da saudação árabe/urdu "السلام علیکم" chutava ur → fa.
    Retorna None quando há escrita não-latina sem evidência bastante
    (e também quando não há escrita nenhuma — quem chama distingue os
    dois casos com `_detect_by_script`).
    """
    # Kana ANTES do Han, como em _detect_by_script.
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
        if _count_markers(text, _MR_MARKERS) or _count_markers(text, _HI_MARKERS):
            return _detect_devanagari(text)
        return None
    if (
        _has_range(text, 0x0600, 0x06FF)
        or _has_range(text, 0x0750, 0x077F)
        or _has_range(text, 0x08A0, 0x08FF)
    ):
        if any(ch in text for ch in _UR_CHARS):
            return "ur"
        norm = _normalize_arabic(text)
        scores = {
            "ur": _count_markers(norm, _UR_WORDS),
            "fa": _count_markers(norm, _FA_WORDS),
            "ar": _count_markers(norm, _AR_WORDS),
        }
        if max(scores.values()) >= 2:
            return _detect_arabic_script(text)
        return None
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
           "massage", "où", "vous", "bonjour", "avez", "quel", "contenu",
           # Correção 22/12/2026 (BUG 6): "coûte" faltava — "Combien
           # coûte le VIP?" pontuava 1 marcador só e não detectava.
           "coûte", "coute"),
    "it": ("grazie", "voglio", "quanto", "costa", "prezzo", "orario", "orari", "prenotare",
           "massaggio", "dove", "ciao", "avete", "vorrei", "quali", "sono", "vostri",
           "apertura", "contenuti", "gruppo", "abbonarmi", "pago", "cos",
           # Correção 22/12/2026 (BUG 6): "il" (artigo italiano) —
           # "Quanto costa il VIP?" parava em 2 × 1 pro pt ("quanto"
           # é marcador dos dois) e a folga exigida não fechava.
           "il"),
    # Correção 22/12/2026 (mega-bateria, BUG 2): o alemão NÃO detectava
    # nas frases mais comuns de cliente — "Guten Tag, haben Sie
    # samstags geöffnet?", "Hallo, was kostet eine
    # Entspannungsmassage?", "Gibt es jede Woche neue Videos?" —
    # porque faltavam as stopwords básicas (was, kostet, sie, gibt,
    # es, ist, der, die, das, ein, eine, und, sind, geöffnet...) e o
    # placar ficava em 1 marcador, abaixo do limiar. "was" também
    # existe em nl, mas nl NÃO tem "was" na lista dele (tem "wat"):
    # o desempate é pelo CONJUNTO (kostet/sie/geöffnet são só de).
    "de": ("danke", "möchte", "moechte", "wie", "viel", "preis", "termin", "buchen",
           "massage", "wo", "hallo", "haben", "ich", "welche", "inhalte", "gruppe",
           "was", "kostet", "sie", "gibt", "es", "ist", "der", "die", "das",
           "ein", "eine", "und", "sind", "für", "auch", "bitte", "guten", "tag",
           "jede", "jeden", "woche", "neue", "samstags", "geöffnet", "geoffnet",
           "offen"),
    "pt-BR": ("obrigado", "obrigada", "quero", "quanto", "custa", "preço", "preco", "horário", "horario",
              "agendar", "reservar", "massagem", "você", "voce", "onde", "fica", "para", "com",
              "vocês", "funcionamento", "posso", "pra", "pro", "sinal", "não", "nao", "está",
              "estou", "também", "fazer", "preciso", "consigo", "me", "passa"),
    "fil": ("kumusta", "ano", "ang", "ng", "magkano", "gusto", "kong", "paano", "ako",
            "ninyo", "anong", "nasa", "oras", "operasyon", "masahe", "magbabayad", "grupo"),
    # Correção 22/12/2026 (mega-bateria, BUG 3): indonésio era lido
    # como MALAIO ("Halo! Apakah ada video baru tiap minggu?" →
    # ms 2 × id 0) e o provisório errado envenenava a conversa.
    # ms ganha reforços que são malaio de verdade (selamat petang,
    # baharu = "novo" na grafia malaia, setiap, urut); id ganha os
    # marcadores coloquiais indonésios (tiap — o "setiap" coloquial,
    # banget, nggak, kok, sih, dong, deh, biaya) e os compartilhados
    # que faltavam (apakah, ada, halo — usados nos dois idiomas, mas
    # sem eles o id nem pontuava nas próprias frases).
    "ms": ("apakah", "berapakah", "urutan", "menempah", "kandungan", "kumpulan", "melanggan",
           "waktu", "operasi", "anda", "saya", "ingin", "apa", "itu", "bagaimana", "cara",
           "membayar", "harga", "dalam", "halo",
           "selamat", "baharu", "setiap", "urut"),
    "id": ("berapa", "pijat", "operasionalnya", "memesan", "konten", "saja", "yang", "grup",
           "berlangganan", "membayarnya", "jam", "saya", "ingin", "apa", "itu", "bagaimana", "cara",
           "apakah", "ada", "halo", "tiap", "biaya",
           "banget", "nggak", "enggak", "kok", "sih", "dong", "deh"),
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


def _latin_scores(words: list[str]) -> dict[str, int]:
    """Placar de stopwords dos idiomas latinos sobre os tokens.

    Correção 22/12/2026 (mega-bateria, BUG 2): alemão compõe
    palavras — "massage" dentro de "Entspannungsmassage" (e
    "inhalte" dentro de "Videoinhalte") NÃO casava por palavra
    inteira. Agora, um token que TERMINA num marcador longo (≥5
    letras) do idioma conta 1 ponto — MAS só quando o idioma já tem
    pelo menos 1 marcador EXATO no texto (o composto confirma um
    idioma já indicado; sozinho, não indica nada)."""
    scores = {
        lang: sum(1 for w in words if w in stops)
        for lang, stops in _STOPWORDS.items()
    }
    for lang, stops in _STOPWORDS.items():
        if scores[lang] < 1:
            continue
        long_stops = tuple(s for s in stops if len(s) >= 5)
        scores[lang] += sum(
            1
            for w in words
            if w not in stops
            and any(len(w) > len(s) + 2 and w.endswith(s) for s in long_stops)
        )
    return scores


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
    scores = _latin_scores(words)
    # Empate: pt-BR vence — é o idioma da casa; palavras curtas e
    # compartilhadas ("pago", "quanto", "reservar") não podem virar a
    # conversa de um brasileiro para it/es por ordem de dicionário.
    best = max(scores, key=lambda k: (scores[k], k == "pt-BR"))
    if scores[best] == 0:
        return default
    return best


def detect_language_confident(text: str) -> str | None:
    """Idioma do texto SÓ quando a evidência é inequívoca; senão None.

    É o sinal que manda na resolução (`resolve_language`): a fala do
    usuário vence preferência salva e language_code — mas só com
    detecção confiante, pra palavra solta ou frase ambígua não
    sequestrar a conversa de ninguém.

    Confiante:
    - escrita distinta presente (`_detect_script_confident`), com
      evidência positiva nas escritas compartilhadas;
    - alfabeto latino com placar de stopwords decisivo:
      * vencedor com ≥2 marcadores e SEM empate no topo;
      * sendo pt-BR o vencedor, basta isso — "me passa o link do
        site" (pt 2 × nl 1) é pt-BR confiante;
      * vencendo OUTRO idioma com algum marcador pt-BR no texto
        (frase mista), exige folga: ≥3 marcadores E ≥ pt+2. Na
        dúvida entre pt-BR e outro em frase curta mista, pt-BR
        vence — o salvo/language_code decide.

    NÃO confiante (retorna None): texto vazio, gibberish ("asdf qwer"
    — placar 0 em tudo), palavra isolada ("hello", "obrigado" —
    placar 1) e empate no topo do placar.
    """
    if not text or not text.strip():
        return None
    if _detect_by_script(text) is not None:
        # Há escrita não-latina: ela decide — com evidência, ou nada.
        return _detect_script_confident(text)
    words = re.findall(r"[^\W\d_]+", text.lower())
    if not words:
        return None
    scores = _latin_scores(words)
    best = max(scores, key=lambda k: (scores[k], k == "pt-BR"))
    top = scores[best]
    if top < 2:
        return None
    if any(scores[other] == top for other in scores if other != best):
        return None  # empate no topo = ambíguo
    if best == "pt-BR":
        return "pt-BR"
    pt = scores["pt-BR"]
    if pt and top < max(3, pt + 2):
        return None  # frase mista com pt: outro idioma só vence com folga
    return best


def detect_language_margin(text: str) -> int | None:
    """Margem do idioma CONFIANTE sobre o 2º colocado; None quando
    não há detecção confiante.

    Escrita decisiva (kana, hangul, cirílico...) vale margem grande
    (99): a escrita não é palpite. No alfabeto latino, é a diferença
    de placar entre o vencedor e o melhor dos outros.

    Uso (mega-bateria 22/12/2026, BUG 3): o service só fixa o idioma
    PROVISÓRIO de uma detecção por texto quando a margem é > 1 —
    vitória apertada (ex.: ms × id por 1 marcador) responde no
    vencedor e mostra o seletor, mas NÃO fixa: a próxima mensagem
    do usuário ainda pode corrigir o rumo."""
    confident = detect_language_confident(text)
    if confident is None:
        return None
    if _detect_by_script(text) is not None:
        return 99
    words = re.findall(r"[^\W\d_]+", text.lower())
    scores = _latin_scores(words)
    top = scores[confident]
    second = max(
        (s for lang, s in scores.items() if lang != confident), default=0
    )
    return top - second
