"""Detecção simples de idioma (heurística, sem rede).

Cobre os idiomas do site oficial e do formulário da Los Hombres
(pt, en, es, fr, it, de, zh) e mais alguns frequentes. Na dúvida, pt-BR.
"""
from __future__ import annotations

import re

_STOPWORDS: dict[str, tuple[str, ...]] = {
    "pt": ("obrigado", "quero", "quanto", "custa", "preço", "preco", "horário", "horario",
           "agendar", "massagem", "você", "voce", "onde", "fica", "tem", "para", "com"),
    "en": ("thanks", "want", "how", "much", "price", "schedule", "book", "massage",
           "where", "when", "you", "the", "please", "hello", "have"),
    "es": ("gracias", "quiero", "cuánto", "cuanto", "precio", "horario", "reservar",
           "masaje", "dónde", "donde", "usted", "hola", "tiene"),
    "fr": ("merci", "veux", "combien", "prix", "horaire", "réserver", "reserver",
           "massage", "où", "vous", "bonjour", "avez"),
    "it": ("grazie", "voglio", "quanto", "prezzo", "orario", "prenotare", "massaggio",
           "dove", "ciao", "avete", "vorrei"),
    "de": ("danke", "möchte", "moechte", "wie", "viel", "preis", "termin", "buchen",
           "massage", "wo", "hallo", "haben", "ich"),
}

_SCRIPT_RANGES: tuple[tuple[str, str, str], ...] = (
    # (idioma, início, fim) em blocos Unicode
    ("zh", "一", "鿿"),
    ("ja", "぀", "ヿ"),
    ("ko", "가", "힣"),
    ("ar", "؀", "ۿ"),
    ("ru", "Ѐ", "ӿ"),
    ("th", "฀", "๿"),
    ("hi", "ऀ", "ॿ"),
)


def detect_language(text: str, default: str = "pt-BR") -> str:
    """Retorna o código do idioma provável do texto."""
    if not text or not text.strip():
        return default
    for lang, start, end in _SCRIPT_RANGES:
        if any(start <= ch <= end for ch in text):
            return lang
    words = re.findall(r"[a-zà-ÿ]+", text.lower())
    if not words:
        return default
    scores = {lang: sum(1 for w in words if w in stops) for lang, stops in _STOPWORDS.items()}
    best = max(scores, key=scores.get)  # type: ignore[arg-type]
    if scores[best] == 0:
        return default
    return "pt-BR" if best == "pt" else best


LANGUAGE_NAMES = {
    "pt-BR": "português brasileiro",
    "en": "English",
    "es": "español",
    "fr": "français",
    "it": "italiano",
    "de": "Deutsch",
    "zh": "中文",
    "ja": "日本語",
    "ko": "한국어",
    "ar": "العربية",
    "ru": "русский",
    "th": "ไทย",
    "hi": "हिन्दी",
}
