"""Suíte diagnóstica de idiomas v2 (30 idiomas do plugin × 2 bots).

NÃO é um gate de qualidade: é um levantamento. Para cada um dos 30
idiomas ativos do plugin do site (GET /capacidades real, plugin
0.5.40, 18/12/2026) e para cada bot (los_hombres, jontattomasso),
envia 3 mensagens simuladas traduzidas naquele idioma:

  (i)   saudação + horário (LH) / saudação + descoberta do VIP (JTM)
  (ii)  pergunta de preço
  (iii) agendamento (LH) / assinatura (JTM)

Metodologia v2 (correções de idioma aplicadas): cada caso roda o
pipeline real `BotService.reply()` COM o `language_code` que o
Telegram entregaria para um usuário daquele idioma (pt-BR→"pt-br",
fil→"tl", zh-CN→"zh-hans", demais = o próprio código) — é o sinal
primário de resolução. A suíte mede separadamente:
  - detecção por texto (heurística, hoje só fallback);
  - resolução efetiva (salvo > language_code > texto);
  - idioma da resposta: IA → o idioma do system prompt (stub);
    determinística → casamento com os templates i18n renderizados.

Vereditos por idioma × bot:
  - COMPLETO: resolução 3/3 e respostas 3/3 no idioma do usuário.
  - PARCIAL: resolução ≥2/3 e respostas ≥2/3, sem ser completo.
  - FALHO: resolução <2/3 ou maioria das respostas fora do idioma.

Uso:
    python3 tests/test_idiomas_30.py [--json caminho.json]

Sem --json, imprime o resumo no stdout. Com --json, grava todos os
180 casos (30 × 2 bots × 3 mensagens) em JSON para montar relatório.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots import i18n  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.language import LANGUAGE_NAMES, detect_language, resolve_language  # noqa: E402
from bots.service import BotService  # noqa: E402

# Lista REAL dos 30 idiomas: GET /capacidades do plugin 0.5.40
# (ficticio=false), via conector custom.jontattomasso-chat, 18/12/2026.
PLUGIN_LANGS = [
    "pt-BR", "en", "es", "fil", "th", "de", "fr", "hi", "zh-CN", "ar",
    "ms", "zu", "ru", "ja", "id", "ko", "bn", "ur", "it", "vi",
    "tr", "pa", "ta", "fa", "sw", "mr", "te", "ha", "pl", "nl",
]

# language_code que o Telegram entrega para um usuário de cada idioma
# (o app manda o código do aparelho/conta; filipino vem como "tl" e
# chinês simplificado como "zh-hans").
TELEGRAM_CODE = {"pt-BR": "pt-br", "fil": "tl", "zh-CN": "zh-hans"}


def _telegram_code(plugin_code: str) -> str:
    return TELEGRAM_CODE.get(plugin_code, plugin_code)

# Mensagens simuladas por idioma: {"lh": (i, ii, iii), "jtm": (i, ii, iii)}
CASES: dict[str, dict[str, tuple[str, str, str]]] = {
    "pt-BR": {
        "lh": ("Olá! Qual é o horário de funcionamento de vocês?",
               "Quanto custa uma massagem?",
               "Quero agendar uma massagem na Savassi"),
        "jtm": ("Olá! O que é o VIP? O que tem no grupo?",
                "Quanto custa o VIP?",
                "Quero assinar o VIP, como faço pra pagar?"),
    },
    "en": {
        "lh": ("Hello! What are your opening hours?",
               "How much does a massage cost?",
               "I want to book a massage in Savassi"),
        "jtm": ("Hello! What is the VIP? What content is in the group?",
                "How much is the VIP?",
                "I want to subscribe to the VIP, how do I pay?"),
    },
    "es": {
        "lh": ("¡Hola! ¿Cuál es el horario de atención?",
               "¿Cuánto cuesta un masaje?",
               "Quiero reservar un masaje en Savassi"),
        "jtm": ("¡Hola! ¿Qué es el VIP? ¿Qué contenido hay en el grupo?",
                "¿Cuánto cuesta el VIP?",
                "Quiero suscribirme al VIP, ¿cómo pago?"),
    },
    "fil": {
        "lh": ("Kumusta! Ano ang oras ng operasyon ninyo?",
               "Magkano ang masahe?",
               "Gusto kong magpa-book ng masahe sa Savassi"),
        "jtm": ("Kumusta! Ano ang VIP? Anong content ang nasa grupo?",
                "Magkano ang VIP?",
                "Gusto kong mag-subscribe sa VIP, paano ako magbabayad?"),
    },
    "th": {
        "lh": ("สวัสดีครับ เวลาเปิดทำการคือกี่โมงครับ",
               "นวดราคาเท่าไหร่ครับ",
               "อยากจองนวดที่ Savassi ครับ"),
        "jtm": ("สวัสดีครับ VIP คืออะไรครับ มีคอนเทนต์อะไรบ้าง",
                "VIP ราคาเท่าไหร่ครับ",
                "อยากสมัคร VIP ต้องจ่ายยังไงครับ"),
    },
    "de": {
        "lh": ("Hallo! Wie sind Ihre Öffnungszeiten?",
               "Wie viel kostet eine Massage?",
               "Ich möchte eine Massage in Savassi buchen"),
        "jtm": ("Hallo! Was ist das VIP? Welche Inhalte gibt es in der Gruppe?",
                "Wie viel kostet das VIP?",
                "Ich möchte das VIP abonnieren, wie bezahle ich?"),
    },
    "fr": {
        "lh": ("Bonjour ! Quels sont vos horaires d'ouverture ?",
               "Combien coûte un massage ?",
               "Je veux réserver un massage à Savassi"),
        "jtm": ("Bonjour ! Qu'est-ce que le VIP ? Quel contenu y a-t-il dans le groupe ?",
                "Combien coûte le VIP ?",
                "Je veux m'abonner au VIP, comment payer ?"),
    },
    "hi": {
        "lh": ("नमस्ते! आपके खुलने का समय क्या है?",
               "मालिश की कीमत कितनी है?",
               "मैं Savassi में मालिश बुक करना चाहता हूँ"),
        "jtm": ("नमस्ते! VIP क्या है? इसमें क्या कंटेंट है?",
                "VIP की कीमत कितनी है?",
                "मैं VIP की सदस्यता लेना चाहता हूँ, भुगतान कैसे करूँ?"),
    },
    "zh-CN": {
        "lh": ("你好！请问你们的营业时间是几点？",
               "按摩多少钱？",
               "我想在Savassi预约按摩"),
        "jtm": ("你好！VIP是什么？里面有什么内容？",
                "VIP多少钱？",
                "我想订阅VIP，怎么付款？"),
    },
    "ar": {
        "lh": ("مرحباً! ما هي ساعات العمل لديكم؟",
               "كم سعر التدليك؟",
               "أريد حجز تدليك في Savassi"),
        "jtm": ("مرحباً! ما هو VIP؟ ما المحتوى الموجود في المجموعة؟",
                "كم سعر VIP؟",
                "أريد الاشتراك في VIP، كيف أدفع؟"),
    },
    "ms": {
        "lh": ("Halo! Apakah waktu operasi anda?",
               "Berapakah harga urutan?",
               "Saya ingin menempah urutan di Savassi"),
        "jtm": ("Halo! Apa itu VIP? Apa kandungan dalam kumpulan?",
                "Berapakah harga VIP?",
                "Saya ingin melanggan VIP, bagaimana cara membayar?"),
    },
    "zu": {
        "lh": ("Sawubona! Yiziphi izikhathi zokuvula kwakho?",
               "Kubiza malini ukubhucunga?",
               "Ngifuna ukubhukha ukubhucunga e-Savassi"),
        "jtm": ("Sawubona! Iyini i-VIP? Yikuphi okuqukethwe okukhona eqenjini?",
                "Kubiza malini i-VIP?",
                "Ngifuna ukubhalisela i-VIP, ngikhokha kanjani?"),
    },
    "ru": {
        "lh": ("Здравствуйте! Какой у вас график работы?",
               "Сколько стоит массаж?",
               "Я хочу записаться на массаж в Savassi"),
        "jtm": ("Здравствуйте! Что такое VIP? Какой контент в группе?",
                "Сколько стоит VIP?",
                "Я хочу подписаться на VIP, как оплатить?"),
    },
    "ja": {
        "lh": ("こんにちは！営業時間を教えてください。",
               "マッサージの料金はいくらですか？",
               "Savassiでマッサージを予約したいです"),
        "jtm": ("こんにちは！VIPとは何ですか？グループにはどんなコンテンツがありますか？",
                "VIPの料金はいくらですか？",
                "VIPに登録したいです。支払い方法は？"),
    },
    "id": {
        "lh": ("Halo! Jam berapa jam operasionalnya?",
               "Berapa harga pijat?",
               "Saya ingin memesan pijat di Savassi"),
        "jtm": ("Halo! Apa itu VIP? Konten apa saja yang ada di grup?",
                "Berapa harga VIP?",
                "Saya ingin berlangganan VIP, bagaimana cara membayarnya?"),
    },
    "ko": {
        "lh": ("안녕하세요! 영업 시간이 어떻게 되나요?",
               "마사지 가격이 얼마인가요?",
               "Savassi에서 마사지를 예약하고 싶어요"),
        "jtm": ("안녕하세요! VIP가 무엇인가요? 그룹에 어떤 콘텐츠가 있나요?",
                "VIP 가격이 얼마인가요?",
                "VIP를 구독하고 싶은데 어떻게 결제하나요?"),
    },
    "bn": {
        "lh": ("হ্যালো! আপনাদের খোলার সময় কখন?",
               "ম্যাসাজের দাম কত?",
               "আমি Savassi-তে ম্যাসাজ বুক করতে চাই"),
        "jtm": ("হ্যালো! VIP কী? গ্রুপে কী কনটেন্ট আছে?",
                "VIP-এর দাম কত?",
                "আমি VIP সাবস্ক্রাইব করতে চাই, কীভাবে পেমেন্ট করব?"),
    },
    "ur": {
        "lh": ("السلام علیکم! آپ کے اوقات کار کیا ہیں؟",
               "مساج کی قیمت کیا ہے؟",
               "میں Savassi میں مساج بک کرنا چاہتا ہوں"),
        "jtm": ("السلام علیکم! VIP کیا ہے؟ گروپ میں کیا مواد ہے؟",
                "VIP کی قیمت کیا ہے؟",
                "میں VIP کو سبسکرائب کرنا چاہتا ہوں، ادائیگی کیسے کروں؟"),
    },
    "it": {
        "lh": ("Ciao! Quali sono i vostri orari di apertura?",
               "Quanto costa un massaggio?",
               "Vorrei prenotare un massaggio a Savassi"),
        "jtm": ("Ciao! Cos'è il VIP? Che contenuti ci sono nel gruppo?",
                "Quanto costa il VIP?",
                "Vorrei abbonarmi al VIP, come pago?"),
    },
    "vi": {
        "lh": ("Xin chào! Giờ mở cửa của bạn là mấy giờ?",
               "Massage giá bao nhiêu?",
               "Tôi muốn đặt lịch massage tại Savassi"),
        "jtm": ("Xin chào! VIP là gì? Có nội dung gì trong nhóm?",
                "VIP giá bao nhiêu?",
                "Tôi muốn đăng ký VIP, thanh toán thế nào?"),
    },
    "tr": {
        "lh": ("Merhaba! Çalışma saatleriniz nedir?",
               "Masaj ücreti ne kadar?",
               "Savassi'de masaj randevusu almak istiyorum"),
        "jtm": ("Merhaba! VIP nedir? Grupta ne tür içerikler var?",
                "VIP ücreti ne kadar?",
                "VIP'e abone olmak istiyorum, nasıl ödeme yaparım?"),
    },
    "pa": {
        "lh": ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਤੁਹਾਡੇ ਖੁੱਲ੍ਹਣ ਦਾ ਸਮਾਂ ਕੀ ਹੈ?",
               "ਮਾਲਸ਼ ਦੀ ਕੀਮਤ ਕਿੰਨੀ ਹੈ?",
               "ਮੈਂ Savassi ਵਿੱਚ ਮਾਲਸ਼ ਬੁੱਕ ਕਰਨਾ ਚਾਹੁੰਦਾ ਹਾਂ"),
        "jtm": ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! VIP ਕੀ ਹੈ? ਗਰੁੱਪ ਵਿੱਚ ਕੀ ਸਮੱਗਰੀ ਹੈ?",
                "VIP ਦੀ ਕੀਮਤ ਕਿੰਨੀ ਹੈ?",
                "ਮੈਂ VIP ਦੀ ਗਾਹਕੀ ਲੈਣਾ ਚਾਹੁੰਦਾ ਹਾਂ, ਭੁਗਤਾਨ ਕਿਵੇਂ ਕਰਾਂ?"),
    },
    "ta": {
        "lh": ("வணக்கம்! உங்கள் திறந்திருக்கும் நேரம் என்ன?",
               "மசாஜ் விலை எவ்வளவு?",
               "நான் Savassi இல் மசாஜ் முன்பதிவு செய்ய விரும்புகிறேன்"),
        "jtm": ("வணக்கம்! VIP என்றால் என்ன? குழுவில் என்ன உள்ளடக்கம் உள்ளது?",
                "VIP விலை எவ்வளவு?",
                "நான் VIP க்கு சந்தா செலுத்த விரும்புகிறேன், எப்படி பணம் செலுத்துவது?"),
    },
    "fa": {
        "lh": ("سلام! ساعات کاری شما چیست؟",
               "قیمت ماساژ چقدر است؟",
               "می‌خواهم در Savassi ماساژ رزرو کنم"),
        "jtm": ("سلام! VIP چیست؟ چه محتوایی در گروه وجود دارد؟",
                "قیمت VIP چقدر است؟",
                "می‌خواهم در VIP مشترک شوم، چگونه پرداخت کنم؟"),
    },
    "sw": {
        "lh": ("Jambo! Saa zako za kufungua ni zipi?",
               "Bei ya masaji ni kiasi gani?",
               "Nataka kuhifadhi masaji Savassi"),
        "jtm": ("Jambo! VIP ni nini? Kuna maudhui gani ndani ya kikundi?",
                "Bei ya VIP ni kiasi gani?",
                "Nataka kujisajili VIP, ninalipa vipi?"),
    },
    "mr": {
        "lh": ("नमस्कार! तुमची उघडण्याची वेळ काय आहे?",
               "मसाजची किंमत किती आहे?",
               "मला Savassi मध्ये मसाज बुक करायचा आहे"),
        "jtm": ("नमस्कार! VIP म्हणजे काय? ग्रुपमध्ये काय कंटेंट आहे?",
                "VIP ची किंमत किती आहे?",
                "मला VIP चे सबस्क्रिप्शन घ्यायचे आहे, पेमेंट कसे करू?"),
    },
    "te": {
        "lh": ("నమస్కారం! మీరు తెరిచే సమయం ఎంత?",
               "మసాజ్ ధర ఎంత?",
               "నేను Savassi లో మసాజ్ బుక్ చేయాలనుకుంటున్నాను"),
        "jtm": ("నమస్కారం! VIP అంటే ఏమిటి? గ్రూప్‌లో ఏ కంటెంట్ ఉంది?",
                "VIP ధర ఎంత?",
                "నేను VIP కి సబ్‌స్క్రైబ్ చేయాలనుకుంటున్నాను, ఎలా చెల్లించాలి?"),
    },
    "ha": {
        "lh": ("Sannu! Menene lokutan buɗewa?",
               "Nawa ne farashin tausa?",
               "Ina son yin ajiyar tausa a Savassi"),
        "jtm": ("Sannu! Menene VIP? Wane abun ciki ke cikin rukunin?",
                "Nawa ne farashin VIP?",
                "Ina son yin rajista a VIP, ta yaya zan biya?"),
    },
    "pl": {
        "lh": ("Cześć! Jakie są wasze godziny otwarcia?",
               "Ile kosztuje masaż?",
               "Chcę zarezerwować masaż w Savassi"),
        "jtm": ("Cześć! Co to jest VIP? Jakie treści są w grupie?",
                "Ile kosztuje VIP?",
                "Chcę zasubskrybować VIP, jak zapłacić?"),
    },
    "nl": {
        "lh": ("Hallo! Wat zijn uw openingstijden?",
               "Hoeveel kost een massage?",
               "Ik wil een massage boeken in Savassi"),
        "jtm": ("Hallo! Wat is de VIP? Welke content zit er in de groep?",
                "Hoeveel kost de VIP?",
                "Ik wil me abonneren op de VIP, hoe betaal ik?"),
    },
}

_NAME_TO_CODE = {v: k for k, v in LANGUAGE_NAMES.items()}


class StubAI:
    """Substitui a OpenAI: registra o system prompt e devolve marcação

    com o nome do idioma que o prompt instruiu a IA a usar.
    """

    def __init__(self):
        self.calls: list[list[dict[str, str]]] = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        system = messages[0]["content"] if messages else ""
        m = re.search(r"idioma do usuário: (.+?)\.", system)
        name = m.group(1) if m else "???"
        return f"[IA-STUB :: instruido={name}]"


def _attribute_layer(service: BotService, org_id: str, text: str,
                     resolved: str, ai_called: bool) -> str:
    """Replica a ordem do pipeline do service.reply (sem fluxo de reserva,
    que fica inativo sem AGENDA_ATIVA) para nomear a camada que respondeu."""
    if ai_called:
        return "IA"
    org = ORGS[org_id]
    hit = route_faq(org, text, "pre", resolved)
    if hit is not None:
        return f"FAQ-pre ({hit.reason})"
    h = route_handoff(org, text)
    if h is not None:
        return f"handoff ({h.reason})"
    hit = route_faq(org, text, "post", resolved)
    if hit is not None:
        return f"FAQ-post ({hit.reason})"
    if org_id == "los_hombres" and service._agenda_reply(text, resolved):
        return "agenda (semana padrão)"
    return "outra determinística"


# Cabeças estáticas dos templates i18n (trecho antes do 1º placeholder),
# para identificar o idioma de uma resposta determinística.
_TEMPLATE_HEADS: list[tuple[str, str]] = []
for _lang, _texts in i18n.TEXTS.items():
    for _tpl in _texts.values():
        _head = _tpl.split("{")[0].strip()
        if len(_head) >= 12 and any(c.isalpha() for c in _head):
            _TEMPLATE_HEADS.append((_lang, _head))


def _reply_language(reply: str, layer: str, stub_name: str | None, expected: str) -> str:
    """Idioma efetivo da resposta.

    - IA: o idioma que o prompt instruiu (nome -> código).
    - Determinística: casamento com as cabeças dos templates i18n;
      em caso de ambiguidade, prefere o idioma esperado; sem casamento,
      cai para a detecção por texto da própria resposta.
    """
    if layer == "IA":
        return _NAME_TO_CODE.get(stub_name or "", f"nome:{stub_name}")
    # Prefixo da resposta OU trecho característico no corpo (a agenda,
    # por exemplo, fecha com o template agenda_close no fim do texto).
    matches = {lang for lang, head in _TEMPLATE_HEADS if reply.startswith(head) or head in reply}
    if expected in matches:
        return expected
    if len(matches) == 1:
        return next(iter(matches))
    if "pt-BR" in matches:
        return "pt-BR"
    return detect_language(reply)


def run_suite() -> list[dict]:
    cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
    results: list[dict] = []
    chat_seq = 900000
    for org_id in ("los_hombres", "jontattomasso"):
        ai = StubAI()
        notes: list[str] = []
        service = BotService(ORGS[org_id], cfg, ai=ai, notify_fn=notes.append)
        key = "lh" if org_id == "los_hombres" else "jtm"
        for plugin_code in PLUGIN_LANGS:
            expected = plugin_code
            tg_code = _telegram_code(plugin_code)
            for idx, text in enumerate(CASES[plugin_code][key], start=1):
                chat_seq += 1
                detected = detect_language(text)
                resolved = resolve_language(text, tg_code, None)
                before = len(ai.calls)
                reply = service.reply(chat_seq, text, language_code=tg_code)
                ai_called = len(ai.calls) > before
                stub_name = None
                if ai_called:
                    system = ai.calls[-1][0]["content"]
                    m = re.search(r"idioma do usuário: (.+?)\.", system)
                    stub_name = m.group(1) if m else "???"
                layer = _attribute_layer(service, org_id, text, resolved, ai_called)
                reply_lang = _reply_language(reply, layer, stub_name, expected)
                results.append({
                    "idioma_plugin": plugin_code,
                    "bot": org_id,
                    "caso": idx,
                    "mensagem": text,
                    "language_code_telegram": tg_code,
                    "detectado_texto": detected,
                    "resolvido": resolved,
                    "esperado": expected,
                    "deteccao_texto_ok": detected == expected,
                    "resolucao_ok": resolved == expected,
                    "camada": layer,
                    "ia_instruida_em": stub_name,
                    "idioma_resposta": reply_lang,
                    "resposta_no_idioma": reply_lang == expected,
                    "trecho_resposta": reply[:110].replace("\n", " "),
                })
    return results


def summarize(results: list[dict]) -> dict:
    """Veredito por idioma x bot (v2):

    - COMPLETO: resolução 3/3 e respostas 3/3 no idioma do usuário.
    - PARCIAL: resolução >=2/3 e respostas >=2/3, sem ser completo.
    - FALHO: resolução <2/3 ou maioria das respostas fora do idioma.
    """
    per: dict[tuple[str, str], dict] = {}
    for r in results:
        k = (r["idioma_plugin"], r["bot"])
        agg = per.setdefault(k, {"res_ok": 0, "resp_ok": 0, "det_texto_ok": 0,
                                 "res_falhas": [], "camadas": []})
        agg["res_ok"] += 1 if r["resolucao_ok"] else 0
        agg["resp_ok"] += 1 if r["resposta_no_idioma"] else 0
        agg["det_texto_ok"] += 1 if r["deteccao_texto_ok"] else 0
        agg["camadas"].append(r["camada"])
        if not r["resolucao_ok"]:
            agg["res_falhas"].append(r["resolvido"])
    verdicts: dict[tuple[str, str], str] = {}
    for k, agg in per.items():
        if agg["res_ok"] == 3 and agg["resp_ok"] == 3:
            verdicts[k] = "COMPLETO"
        elif agg["res_ok"] >= 2 and agg["resp_ok"] >= 2:
            verdicts[k] = "PARCIAL"
        else:
            verdicts[k] = "FALHO"
    return {"por_idioma_bot": {f"{k[0]}|{k[1]}": v for k, v in verdicts.items()},
            "detalhe": {f"{k[0]}|{k[1]}": a for k, a in per.items()}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    results = run_suite()
    summary = summarize(results)
    if args.json:
        Path(args.json).write_text(
            json.dumps({"resultados": results, "resumo": summary},
                       ensure_ascii=False, indent=1), encoding="utf-8")
    counts: dict[str, int] = {}
    for v in summary["por_idioma_bot"].values():
        counts[v] = counts.get(v, 0) + 1
    print(f"Casos: {len(results)} (30 idiomas x 2 bots x 3 mensagens)")
    print(f"Vereditos (idioma x bot, 60 combos): {counts}")
    for plugin_code in PLUGIN_LANGS:
        for bot in ("los_hombres", "jontattomasso"):
            k = f"{plugin_code}|{bot}"
            d = summary["detalhe"][k]
            print(f"{plugin_code:>6} {bot:<14} resolução {d['res_ok']}/3  resp {d['resp_ok']}/3  "
                  f"(texto {d['det_texto_ok']}/3)  -> {summary['por_idioma_bot'][k]}")


if __name__ == "__main__":
    main()
