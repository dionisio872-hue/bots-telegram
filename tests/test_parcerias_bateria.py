"""Bateria de 200 atendimentos — Parcerias JG Multisserviços (23/12/2026).

Composição dos 200 casos:
- 30 perguntas-mãe, 1 por idioma da base (bot JTM), com o
  language_code que o Telegram entregaria;
- 164 casos amostrados do banco de 300 (tests/parcerias_300.json):
  TODOS os 38 de handoff + 126 de FAQ (semente fixa, estratificado
  por frente);
- 6 casos no bot Los Hombres (ponteiro de parcerias, pt/en/es).

TODOS rodam com a IA FORA (HTTP 429, como no incidente de 21/12/2026).
Uma sub-amostra de 40 (1 a cada 5) roda também com a IA stubada OK,
pra separar o que é determinístico do que depende da IA.

Vereditos:
- CERTA: resposta determinística com todos os marcadores esperados
  (e, no handoff, a notificação interna disparou);
- FRACA: resposta parcial, ou caso en/es de sub-FAQ que caiu no
  fallback sem IA (por desenho, quem responde é a IA com a base);
- ERRADA: rota errada, vazamento de preço (R$) em FAQ de parceria,
  handoff sem notificação, FAQ gerando notificação;
- SEM RESPOSTA: caso pt que caiu no fallback (a IA fora não salvou).

Uso:
    python3 tests/test_parcerias_bateria.py [--json caminho.json]
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import random
import sys
import urllib.error
from pathlib import Path

logging.disable(logging.CRITICAL)  # a IA fora loga traceback por caso (esperado)

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.i18n import LANGUAGE_CODES, t  # noqa: E402
from bots.service import BotService  # noqa: E402

# ------------------------------------------------------------ IA stubada


class FailingAI:
    """OpenAI fora do ar: HTTP 429 em toda chamada."""

    def chat(self, messages, timeout_s: int = 60) -> str:
        raise urllib.error.HTTPError(
            "https://api.openai.com/v1/chat/completions",
            429, "Too Many Requests", {}, None,
        )


class StubAI:
    """IA no ar (stub): devolve um texto marcador reconhecível."""

    def chat(self, messages, timeout_s: int = 60) -> str:
        return "[IA-STUB] resposta simulada da IA"


# ------------------------------------------------------------ casos-mãe

MOTHER_QUESTIONS: dict[str, str] = {
    "pt-BR": "Como funcionam as parcerias de vocês?",
    "en": "How do partnerships work with you?",
    "es": "¿Cómo funcionan las alianzas comerciales?",
    "fr": "Comment fonctionnent les partenariats ?",
    "de": "Wie funktionieren Partnerschaften bei euch?",
    "it": "Come funzionano le partnership?",
    "fil": "Paano gumagana ang partnerships sa inyo?",
    "ms": "Bagaimana perkongsian promosi berfungsi?",
    "id": "Bagaimana kemitraan promosi bekerja?",
    "zu": "Busebenza kanjani ubambiswano lwezentengiso?",
    "sw": "Ushirikiano wa matangazo unafanyaje kazi?",
    "ha": "Yaya haɗin gwiwar talla ke aiki?",
    "th": "พาร์ทเนอร์ชิปทำงานอย่างไร?",
    "hi": "साझेदारी कैसे काम करती है?",
    "ar": "كيف تعمل الشراكات التجارية؟",
    "ru": "Как работают партнёрства?",
    "ja": "提携はどうすればいいですか？",
    "ko": "제휴는 어떻게 하나요?",
    "zh-CN": "商务合作怎么进行？",
    "bn": "অংশীদারিত্ব কীভাবে কাজ করে?",
    "ur": "شراکت داری کیسے کام کرتی ہے؟",
    "vi": "Hợp tác quảng bá hoạt động thế nào?",
    "tr": "Ortaklıklar nasıl çalışıyor?",
    "pa": "ਸਾਂਝੇਦਾਰੀ ਕਿਵੇਂ ਕੰਮ ਕਰਦੀ ਹੈ?",
    "ta": "கூட்டாண்மை எப்படி செயல்படுகிறது?",
    "fa": "مشارکت‌های تبلیغاتی چطور کار می‌کنند؟",
    "mr": "भागीदारी कशी काम करते?",
    "te": "భాగస్వామ్యం ఎలా పని చేస్తుంది?",
    "pl": "Jak działa współpraca reklamowa?",
    "nl": "Hoe werken partnerschappen bij jullie?",
}

TELEGRAM_CODE = {"pt-BR": "pt-br", "fil": "tl", "zh-CN": "zh-hans"}
MOTHER_CONTEM = ["parcerias/me-contrate", "parcerias/cadastre-seu-canal"]

LH_CASES = [
    ("Você faz parceria pra divulgar marca?", "pt", "pt-BR"),
    ("Quero anunciar meu produto, vocês fazem publicidade?", "pt", "pt-BR"),
    ("Sou canal e quero parceria com as marcas de vocês", "pt", "pt-BR"),
    ("Do you do brand partnerships?", "en", "en"),
    ("I want to promote my brand with you", "en", "en"),
    ("¿Hacen alianzas comerciales?", "es", "es"),
]
LH_CONTEM = ["jontattomasso.com/parcerias", "@JontattomassoIA_bot"]


def build_cases() -> list[dict]:
    cases: list[dict] = []
    for lang in LANGUAGE_CODES:
        cases.append({
            "id": f"MAE-{lang}", "org": "jontattomasso", "frente": "MAE",
            "intencao": "mae", "idioma": lang, "estilo": "mae30",
            "pergunta": MOTHER_QUESTIONS[lang],
            "language_code": TELEGRAM_CODE.get(lang, lang),
            "camada": "faq", "reason": "faq_parcerias",
            "contem": MOTHER_CONTEM,
        })
    bank = json.loads((HERE.parent / "parcerias_300.json").read_text(encoding="utf-8"))
    handoffs = [c for c in bank if c["camada"] == "handoff"]
    faqs = [c for c in bank if c["camada"] == "faq"]
    rng = random.Random(20261223)
    faq_a = [c for c in faqs if c["frente"] == "A"]
    faq_b = [c for c in faqs if c["frente"] == "B"]
    rng.shuffle(faq_a)
    rng.shuffle(faq_b)
    sampled = handoffs + faq_a[:63] + faq_b[:63]
    langmap = {"pt": ("pt", "pt-BR"), "en": ("en", "en"), "es": ("es", "es")}
    for c in sampled:
        lc, lang = langmap[c["idioma"]]
        cases.append({
            "id": c["id"], "org": "jontattomasso", "frente": c["frente"],
            "intencao": c["intencao"], "idioma": lang, "estilo": c["estilo"],
            "pergunta": c["pergunta"], "language_code": lc,
            "camada": c["camada"], "reason": c["reason"], "contem": c["contem"],
        })
    for i, (pergunta, lc, lang) in enumerate(LH_CASES, 1):
        cases.append({
            "id": f"LH{i}", "org": "los_hombres", "frente": "LH",
            "intencao": "ponteiro", "idioma": lang, "estilo": "ponteiro",
            "pergunta": pergunta, "language_code": lc,
            "camada": "faq", "reason": "faq_parcerias", "contem": LH_CONTEM,
        })
    return cases


# ------------------------------------------------------------ execução


def _fallback(org_id: str, language: str) -> str:
    org = ORGS[org_id]
    if org_id == "los_hombres":
        return t(
            "ai_fallback_lh", language,
            label=org.handoff_human_label, url=org.handoff_human_url,
        )
    return t("ai_fallback_jtm", language)


def _run_case(case: dict, ai, chat_id: int) -> tuple[str, int]:
    alerts: list[str] = []
    cfg = ServiceConfig(openai_api_key="fake", openai_model="fake")
    svc = BotService(ORGS[case["org"]], cfg, ai=ai, notify_fn=alerts.append)
    out = svc.reply_full(chat_id, case["pergunta"], language_code=case["language_code"])
    return out.text or "", len(alerts)


def _verdict(case: dict, text: str, alerts: int) -> str:
    low = text.casefold()
    hits = [m for m in case["contem"] if m.casefold() in low]
    is_fallback = text == _fallback(case["org"], case["idioma"])
    if case["camada"] == "handoff":
        if len(hits) == len(case["contem"]) and alerts >= 1:
            return "CERTA"
        return "ERRADA"
    # camada faq
    if alerts >= 1:
        return "ERRADA"  # FAQ de parceria nunca notifica
    if "R$" in text:
        return "ERRADA"  # vazamento de preço / rota de planos
    if len(hits) == len(case["contem"]):
        return "CERTA"
    if is_fallback:
        return "SEM RESPOSTA" if case["idioma"] == "pt-BR" else "FRACA"
    if hits:
        return "FRACA"
    return "ERRADA"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="")
    args = parser.parse_args()

    cases = build_cases()
    assert len(cases) == 200, len(cases)
    results: list[dict] = []
    for i, case in enumerate(cases):
        text, alerts = _run_case(case, FailingAI(), 500_000 + i)
        verdict = _verdict(case, text, alerts)
        results.append({**case, "veredito": verdict, "alertas": alerts,
                        "resposta": text[:400]})

    # Sub-amostra de 40 com IA stubada OK (1 a cada 5).
    stub_results: list[dict] = []
    for j, case in enumerate(cases[::5]):
        text, _alerts = _run_case(case, StubAI(), 600_000 + j)
        base = results[j * 5]
        rota = "IA" if text.startswith("[IA-STUB]") else "deterministica"
        stub_results.append({
            "id": case["id"], "idioma": case["idioma"], "camada": case["camada"],
            "veredito_sem_ia": base["veredito"], "rota_com_ia": rota,
        })

    def placar(rows: list[dict], chave: str) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in rows:
            out[r[chave]] = out.get(r[chave], 0) + 1
        return out

    print("=" * 70)
    print(f"BATERIA PARCERIAS — {len(results)} casos, IA FORA (429)")
    print("Placar geral:", placar(results, "veredito"))
    for frente in ("A", "B", "MAE", "LH"):
        rows = [r for r in results if r["frente"] == frente]
        if rows:
            print(f"  frente {frente} ({len(rows)}):", placar(rows, "veredito"))
    falhas = [r for r in results if r["veredito"] in ("ERRADA", "SEM RESPOSTA")]
    print(f"Falhas duras (ERRADA/SEM RESPOSTA): {len(falhas)}")
    for r in falhas:
        print(f"  [{r['veredito']}] {r['id']} ({r['frente']}/{r['intencao']}/{r['idioma']}) "
              f"{r['pergunta']!r} -> {r['resposta'][:110]!r}")
    fracas = [r for r in results if r["veredito"] == "FRACA"]
    print(f"FRACA: {len(fracas)}")
    for r in fracas:
        print(f"  [FRACA] {r['id']} ({r['frente']}/{r['intencao']}/{r['idioma']}) {r['pergunta']!r}")
    det = sum(1 for s in stub_results if s["rota_com_ia"] == "deterministica")
    print(f"Sub-amostra IA OK ({len(stub_results)}): determinística {det}, "
          f"IA assumiu {len(stub_results) - det}")
    if args.json:
        Path(args.json).write_text(
            json.dumps({"resultados": results, "stub40": stub_results},
                       ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        print("JSON salvo em", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
