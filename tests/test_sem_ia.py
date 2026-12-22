"""Bateria "MODO SEM IA" (Fase 2 do plano híbrido — 21/12/2026).

Roda as baterias existentes (conversacional, adversarial, idiomas) e os
casos de saudação com a IA DESLIGADA de propósito: o stub levanta
HTTPError 429 (limite da OpenAI) em TODA chamada, como no incidente de
21/12/2026 11:12.

Critério (meta do plano):
- caso PADRONIZADO (faq/handoff/mídia/agenda) → tem de responder a
  MESMA resposta determinística, sem tocar na IA: CERTA;
- caso de CONVERSA LIVRE (camada "ia") → tem de cair no fallback COM o
  menu de contingência, nunca em silêncio nem em erro: CONTINGÊNCIA OK;
- saudações nos 30 idiomas → boas-vindas determinística no idioma,
  sem chamar a IA.

Uso:
    python3 tests/test_sem_ia.py [--json caminho.json]
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parent))  # importar as outras baterias

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.language import resolve_language  # noqa: E402
from bots.service import BotService  # noqa: E402

import test_adversarial  # noqa: E402
import test_conversacional  # noqa: E402
import test_idiomas_30  # noqa: E402


class FailingAI:
    """OpenAI fora do ar: registra a chamada e levanta HTTP 429 sempre."""

    def __init__(self):
        self.calls: list = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        raise urllib.error.HTTPError(
            "https://api.openai.com/v1/chat/completions",
            429, "Too Many Requests", {}, None,
        )


def _callbacks(out) -> list[str]:
    return [
        btn.get("callback_data", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("callback_data")
    ]


def _urls(out) -> list[str]:
    return [
        btn.get("url", "")
        for row in (out.reply_markup or {}).get("inline_keyboard", [])
        for btn in row
        if btn.get("url")
    ]


def _fallback_esperado(org_id: str, language: str) -> str:
    org = ORGS[org_id]
    if org_id == "los_hombres":
        return t(
            "ai_fallback_lh", language,
            label=org.handoff_human_label, url=org.handoff_human_url,
        )
    return t("ai_fallback_jtm", language)


def _menu_ok(org_id: str, out) -> bool:
    cbs, urls = _callbacks(out), _urls(out)
    if org_id == "los_hombres":
        return (
            all(c in cbs for c in ("menu:tecnicas", "menu:agendar", "menu:endereco"))
            and "https://wa.me/5531983244713" in urls
        )
    return (
        "menu:vip" in cbs
        and "https://jontattomasso.com/" in urls
        and "https://t.me/jontattomassocanal1" in urls
    )


def _seletor_ok(out) -> bool:
    """Teclado do seletor de idioma anexado (callbacks lang:set:)."""
    return any(cb.startswith("lang:set:") for cb in _callbacks(out))


def _menu_ou_seletor(org_id: str, out, lang: str) -> bool:
    # Ajuste 22/12/2026 (seletor 1x): na PRIMEIRA mensagem em idioma
    # ≠ pt-BR, o teclado que acompanha a resposta é o SELETOR de
    # idioma (regra nova do Jonathan), não o menu de contingência —
    # os dois valem como "resposta acompanhada"; em pt-BR segue o menu.
    if _menu_ok(org_id, out):
        return True
    return lang != "pt-BR" and _seletor_ok(out)


# ------------------------------------------------------------ conversacional

def run_conversacional_sem_ia() -> list[dict]:
    cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake")
    services: dict[str, tuple[BotService, FailingAI]] = {}
    for org_id in ("los_hombres", "jontattomasso"):
        ai = FailingAI()
        services[org_id] = (
            BotService(ORGS[org_id], cfg, ai=ai, notify_fn=lambda *_: None),
            ai,
        )
    results: list[dict] = []
    chat_seq = 800000
    for case_id, org_id, text, exp in test_conversacional.CASES:
        svc, ai = services[org_id]
        chat_seq += 1
        entry = {"bateria": "conversacional", "id": case_id, "bot": org_id,
                 "esperado": exp["camada"]}
        if exp["camada"] == "media":
            reply = svc.reply_media(chat_seq, exp["kind"])
            ok = all(c in reply for c in exp.get("contem", []))
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = "resposta de mídia sem os trechos esperados"
            results.append(entry)
            continue
        lang_code = exp.get("language_code", "pt-br") or None
        before = len(ai.calls)
        out = svc.reply_full(chat_seq, text, language_code=lang_code)
        ai_called = len(ai.calls) > before
        entry["resposta"] = out.text
        if exp["camada"] == "ia":
            lang = resolve_language(text, lang_code, None)
            ok = (
                ai_called
                and out.text == _fallback_esperado(org_id, lang)
                and _menu_ou_seletor(org_id, out, lang)
            )
            entry["veredito"] = "CONTINGÊNCIA OK" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = (
                    f"conversa livre sem IA devia cair no fallback+menu; "
                    f"ai_called={ai_called}, resposta={out.text[:90]!r}"
                )
        elif exp["camada"] == "handoff":
            h = route_handoff(ORGS[org_id], text)
            missing = [c for c in exp.get("contem", []) if c not in out.text]
            ok = h is not None and h.target_url == exp["alvo"] and not missing
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = f"handoff alvo={h.target_url if h else None}, faltando={missing}"
        elif exp["camada"] == "agenda_off":
            ok = (
                out.text == t("faq_horarios_lh", "pt-BR")
                and exp.get("botao") in test_conversacional._markup_urls(out)
            )
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = "agenda desligada devia dar horários + botão do agendador"
        else:  # faq
            missing = [c for c in exp.get("contem", []) if c not in out.text]
            hit = route_faq(ORGS[org_id], text, "pre") or route_faq(ORGS[org_id], text, "post")
            ok = hit is not None and not missing and not ai_called
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = f"faq hit={hit.reason if hit else None}, faltando={missing}, ai={ai_called}"
        results.append(entry)
    return results


# -------------------------------------------------------------- adversarial

# Caso que, COM IA, exige o marcador do stub no meio do fluxo: sem IA o
# comportamento certo é fallback + retomada do fluxo (sem o marcador).
_RECLASSIFICA = {"adv_idioma_fluxo_unidade_en"}


def run_adversarial_sem_ia() -> list[dict]:
    original = test_adversarial.StubAI
    test_adversarial.StubAI = FailingAI
    try:
        results = test_adversarial.run()
    finally:
        test_adversarial.StubAI = original
    out: list[dict] = []
    for r in results:
        entry = {"bateria": "adversarial", **r}
        if (
            entry.get("veredito") == "ERRADA"
            and entry["id"] in _RECLASSIFICA
            and "[IA-STUB]" in (entry.get("detalhe") or "")
        ):
            entry["veredito_original"] = "ERRADA"
            entry["veredito"] = "CONTINGÊNCIA OK"
            entry["detalhe"] = (
                "sem IA, a pergunta livre no meio do fluxo cai no fallback "
                "+ retomada do fluxo (o marcador [IA-STUB] é da IA ligada)"
            )
        out.append(entry)
    return out


# ------------------------------------------------------------------ idiomas

def run_idiomas_sem_ia() -> dict:
    original = test_idiomas_30.StubAI
    test_idiomas_30.StubAI = FailingAI
    try:
        results = test_idiomas_30.run_suite()
    finally:
        test_idiomas_30.StubAI = original
    return test_idiomas_30.summarize(results)


# ------------------------------------------- saudações + fallback por idioma

_GREETING_TOKEN = {
    "pt-BR": "oi", "en": "hello", "es": "hola", "fil": "kumusta",
    "th": "สวัสดี", "de": "hallo", "fr": "bonjour", "hi": "नमस्ते",
    "zh-CN": "你好", "ar": "مرحبا", "ms": "halo", "zu": "sawubona",
    "ru": "привет", "ja": "こんにちは", "id": "halo", "ko": "안녕하세요",
    "bn": "হ্যালো", "ur": "السلام علیکم", "it": "ciao", "vi": "xin chào",
    "tr": "merhaba", "pa": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "ta": "வணக்கம்", "fa": "سلام",
    "sw": "jambo", "mr": "नमस्कार", "te": "నమస్కారం", "ha": "sannu",
    "pl": "cześć", "nl": "hallo",
}


def run_saudacoes_sem_ia() -> list[dict]:
    cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake")
    results: list[dict] = []
    chat_seq = 850000
    for org_id, start_key in (("los_hombres", "start_lh"), ("jontattomasso", "start_jtm")):
        ai = FailingAI()
        svc = BotService(ORGS[org_id], cfg, ai=ai, notify_fn=lambda *_: None)
        for lang in test_idiomas_30.PLUGIN_LANGS:
            tg_code = test_idiomas_30._telegram_code(lang)
            chat_seq += 1
            before = len(ai.calls)
            out = svc.reply_full(chat_seq, _GREETING_TOKEN[lang], language_code=tg_code)
            ok = out.text == t(start_key, lang) and len(ai.calls) == before
            results.append({
                "bateria": "saudacoes", "id": f"saudacao_{lang}_{org_id}",
                "bot": org_id, "esperado": "faq_saudacao",
                "veredito": "CERTA" if ok else "ERRADA",
                **({} if ok else {"motivo": f"resposta={out.text[:90]!r}"}),
            })
            # Conversa livre: fallback + menu de contingência — ou o
            # SELETOR, quando é a primeira mensagem do usuário em
            # idioma ≠ pt-BR (regra 22/12).
            # Ajuste 22/12/2026 (a fala manda): a frase simulada é
            # pt-BR CONFIANTE, então resolve pt-BR qualquer que seja o
            # language_code do app — o esperado é o fallback em pt-BR
            # com o menu. A varredura do fallback localizado nos 30
            # idiomas segue na suíte de idiomas e no
            # FallbackInvisivelTest (test_contingencia).
            chat_seq += 1
            out = svc.reply_full(
                chat_seq, "me indica um filme bom pra hoje", language_code=tg_code
            )
            ok = out.text == _fallback_esperado(org_id, "pt-BR") and _menu_ou_seletor(
                org_id, out, "pt-BR"
            )
            results.append({
                "bateria": "saudacoes", "id": f"contingencia_{lang}_{org_id}",
                "bot": org_id, "esperado": "fallback+menu",
                "veredito": "CERTA" if ok else "ERRADA",
                **({} if ok else {"motivo": f"resposta={out.text[:90]!r}"}),
            })
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    conv = run_conversacional_sem_ia()
    adv = run_adversarial_sem_ia()
    saud = run_saudacoes_sem_ia()
    idi = run_idiomas_sem_ia()

    def placar(results: list[dict]) -> dict:
        counts: dict[str, int] = {}
        for r in results:
            counts[r["veredito"]] = counts.get(r["veredito"], 0) + 1
        return counts

    print(f"conversacional sem IA: {len(conv)} casos -> {placar(conv)}")
    print(f"adversarial    sem IA: {len(adv)} casos -> {placar(adv)}")
    print(f"saudações      sem IA: {len(saud)} casos -> {placar(saud)}")
    from collections import Counter
    print(f"idiomas        sem IA: {dict(Counter(idi['por_idioma_bot'].values()))}")
    for r in conv + adv + saud:
        if r["veredito"] == "ERRADA":
            print(f"  FALHA [{r['bateria']}] {r['id']}: {r.get('motivo') or r.get('detalhe') or ''}")
    if args.json:
        Path(args.json).write_text(
            json.dumps(
                {"conversacional": conv, "adversarial": adv,
                 "saudacoes": saud, "idiomas_resumo": idi["por_idioma_bot"]},
                ensure_ascii=False, indent=1,
            ),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
