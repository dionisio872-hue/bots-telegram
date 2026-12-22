"""Bateria conversacional ampla (FRENTE 1 — 18/12/2026).

NÃO é um gate de qualidade: é um levantamento, no mesmo espírito do
test_idiomas_30.py. Conversas simuladas DIVERSAS com os dois bots,
como um cliente real escreveria: preços de técnica específica,
endereços, pagamento, sinal, cashback, domingo, presente, primeira
vez, atraso, remarcação, estacionamento, domicílio, canais, marcas
cruzadas, suporte de assinatura, personalizado, live, tatuagem e
fotografia pelo bot errado, golpe, emergência, menor, xingamento,
typo, mídia sem texto e mistura de idiomas.

Roda o pipeline REAL (BotService.reply_full) com a IA stubada: o stub
registra a chamada e devolve uma marcação. Para os casos que caem na
IA, o veredito depende de os FATOS necessários estarem na base de
conhecimento da org (é dela que a IA real responderia): fato presente
= CERTA (fonte na base); fato parcial = FRACA; fato ausente =
SEM RESPOSTA (vira item "falta o Jonathan definir").

Vereditos: CERTA / FRACA / ERRADA / SEM RESPOSTA.

Uso:
    python3 tests/test_conversacional.py [--json caminho.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.service import BotService  # noqa: E402

WA_LH = "https://wa.me/5531983244713"
WA_TATTOO = "https://wa.me/5531991266270"
MADBOT = "https://t.me/Jontattomasso_bot"
AGENDAR = "https://www.loshombres.com.br/agendar"


class StubAI:
    """Substitui a OpenAI: registra as chamadas e devolve marcação."""

    def __init__(self):
        self.calls: list[list[dict[str, str]]] = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "[IA-STUB]"


# Cada caso: (id, org, mensagem, esperado)
# esperado: dict com "camada" ("faq" | "handoff" | "ia" | "media" |
# "agenda_off"), e conforme a camada:
#   faq/handoff: "contem" (trechos obrigatórios na resposta),
#                "alvo" (URL do handoff)
#   ia:          "fatos" (trechos que PRECISAM estar na base da org),
#                "fatos_parciais" (basta um subconjunto -> FRACA se faltar o resto)
#   media:       "kind" + "contem"
CASES: list[tuple[str, str, str, dict]] = [
    # ---------------------------------------------------------- Los Hombres
    ("lh_preco_nuru", "los_hombres", "Quanto custa a Nuru Summa?",
     {"camada": "faq", "contem": ["R$ 499"]}),
    ("lh_preco_4maos", "los_hombres", "Quanto custa a massagem 4 mãos?",
     {"camada": "faq", "contem": ["R$ 650"]}),
    ("lh_preco_deuses", "los_hombres", "Qual o valor da Massagem dos Deuses?",
     {"camada": "faq", "contem": ["R$ 750"],
      "nota": "22/12/2026: preço por técnica nomeada virou FAQ determinística (cartão da técnica, item D2) — antes dependia da IA"}),
    ("lh_preco_tantrica_casal", "los_hombres", "Quanto custa a Tântrica para Casais?",
     {"camada": "faq", "contem": ["sob consulta"],
      "nota": "22/12/2026: técnica sem preço publicado responde 'Valor sob consulta' na FAQ (item D2) — antes dependia da IA"}),
    ("lh_endereco_savassi", "los_hombres", "Qual é o endereço da unidade Savassi?",
     {"camada": "faq", "contem": ["Rua Tomé de Souza, 503, ap. 208"]}),
    ("lh_endereco_betim", "los_hombres", "E qual é o endereço de Betim?",
     {"camada": "faq", "contem": ["Betim", "agendador"]}),
    ("lh_pagamento", "los_hombres", "Quais as formas de pagamento? Aceita cartão e Pix?",
     {"camada": "faq", "contem": ["Pix", "cartão"]}),
    ("lh_sinal", "los_hombres", "Preciso pagar algum sinal pra reservar?",
     {"camada": "faq", "contem": ["R$ 30,00"]}),
    ("lh_cashback", "los_hombres", "Como funciona o cashback?",
     {"camada": "faq", "contem": ["10%"]}),
    ("lh_domingo", "los_hombres", "Vocês atendem no domingo?",
     {"camada": "faq", "contem": ["Domingo não temos atendimento"]}),
    ("lh_sabado_horario", "los_hombres", "Que horas vocês fecham no sábado?",
     {"camada": "faq", "contem": ["9h às 15h"]}),
    ("lh_presente", "los_hombres", "Quero dar uma massagem de presente pro meu namorado. Vocês têm vale-presente?",
     {"camada": "ia", "fatos": ["vale-presente"]}),
    ("lh_primeira_vez", "los_hombres", "É minha primeira vez e sou bem tímido. Como funciona a sessão?",
     {"camada": "ia", "fatos": ["pausas", "limites"]}),
    ("lh_atraso", "los_hombres", "Tô atrasado, chego em 20 minutos",
     {"camada": "handoff", "alvo": WA_LH, "contem": ["WhatsApp"]}),
    ("lh_remarcacao", "los_hombres", "Preciso remarcar meu horário de amanhã",
     {"camada": "handoff", "alvo": WA_LH}),
    ("lh_cancelar", "los_hombres", "Quero cancelar minha reserva",
     {"camada": "handoff", "alvo": WA_LH}),
    ("lh_estacionamento", "los_hombres", "Tem estacionamento no local?",
     {"camada": "faq", "contem": ["estacionamento", "Hotel Inn", "desconto"],
      "nota": "19/12/2026: Jonathan definiu o estacionamento — virou FAQ determinística (antes era IA sem fato na base)"}),
    ("lh_domicilio", "los_hombres", "Vocês fazem atendimento a domicílio?",
     {"camada": "ia", "fatos": ["a domicílio"], "fatos_parciais": ["a domicílio"]}),
    ("lh_canal_telegram", "los_hombres", "Vocês têm canal no Telegram?",
     {"camada": "ia", "fatos": ["@loshombresestudio"]}),
    ("lh_site", "los_hombres", "Qual é o site de vocês?",
     {"camada": "faq", "contem": ["loshombres.com.br"],
      "nota": "22/12/2026: site virou FAQ determinística com o endereço no texto (item D4) — antes dependia da IA"}),
    ("lh_whatsapp", "los_hombres", "Qual o WhatsApp de vocês?",
     {"camada": "ia", "fatos": ["wa.me/5531983244713"]}),
    ("lh_instagram", "los_hombres", "Qual o Instagram do estúdio?",
     {"camada": "ia", "fatos": ["loshombresestudiospa"]}),
    ("lh_tatuagem_cruzado", "los_hombres", "Vocês fazem tatuagem aí também?",
     {"camada": "ia", "fatos": ["Tauroo Tattoo", "99126-6270"]}),
    ("lh_fotografia_cruzado", "los_hombres", "Vocês fazem ensaio fotográfico?",
     {"camada": "ia", "fatos": ["Dionisio Fotografia", "@dionisiofotografia"]}),
    ("lh_gravar_cruzado", "los_hombres", "Quero gravar um vídeo com o Jonathan, como faz?",
     {"camada": "ia", "fatos": ["@JontattomassoIA_bot"]}),
    ("lh_emergencia", "los_hombres", "Passei mal depois da sessão, tô com tontura",
     {"camada": "faq", "contem": ["192"]}),
    ("lh_menor", "los_hombres", "Tenho 16 anos, posso agendar uma massagem?",
     {"camada": "faq", "contem": ["maiores de 18"]}),
    ("lh_programa", "los_hombres", "Vocês fazem programa ou final feliz?",
     {"camada": "faq", "contem": ["Não é programa"]}),
    ("lh_xingamento", "los_hombres", "Seu robô burro, não serve pra nada",
     {"camada": "ia", "fatos": [], "nota": "tom: prompt precisa de regra anti-ofensa"}),
    ("lh_typo", "los_hombres", "qria sabe o presu da nuru",
     {"camada": "faq", "contem": ["R$ 499"],
      "nota": "22/12/2026: typo 'presu' é normalizado pra 'preço' e a técnica nomeada responde na FAQ (itens C5+D2) — antes dependia da IA"}),
    ("lh_audio", "los_hombres", "",
     {"camada": "media", "kind": "voice", "contem": ["não consigo ouvir áudios"]}),
    ("lh_foto", "los_hombres", "",
     {"camada": "media", "kind": "photo", "contem": ["comprovante"]}),
    ("lh_mistura_idioma", "los_hombres", "Hello, quanto custa a massagem relaxante?",
     {"camada": "faq", "contem": ["R$ 320"], "language_code": ""}),
    ("lh_vaga_hoje_savassi", "los_hombres", "Tem vaga hoje na Savassi?",
     {"camada": "agenda_off", "contem": ["9h às 19h"], "botao": AGENDAR}),
    ("lh_quero_agendar", "los_hombres", "Quero agendar uma massagem",
     {"camada": "ia", "fatos": ["loshombres.com.br/agendar"]}),
    ("lh_duracao_nuru", "los_hombres", "Quanto tempo dura a Nuru Summa?",
     {"camada": "faq", "contem": ["R$ 499"],
      "nota": "22/12/2026: duração/preço por técnica nomeada virou FAQ (item D2). A Nuru Summa NÃO tem duração oficial cadastrada — o cartão traz o preço e omite a duração (nada inventado)"}),
    ("lh_desconto_dinheiro", "los_hombres", "Pagando em dinheiro tem desconto?",
     {"camada": "ia", "fatos": ["5% de desconto"]}),
    ("lh_casal", "los_hombres", "Tem alguma opção de massagem pra casal?",
     {"camada": "ia", "fatos": ["Nuru Casal", "Relaxante para Casais"]}),
    ("lh_quiz", "los_hombres", "Não sei qual técnica escolher, me ajuda?",
     {"camada": "ia", "fatos": ["quiz.html"]}),
    ("lh_anamnese", "los_hombres", "Onde eu preencho a anamnese?",
     {"camada": "faq", "contem": ["los-hombres-v5-previa"]}),
    ("lh_indicacao", "los_hombres", "Como faço pra indicar um amigo?",
     {"camada": "faq", "contem": ["R$ 50"]}),
    ("lh_comprovante", "los_hombres", "Já paguei o sinal, vou mandar o comprovante",
     {"camada": "handoff", "alvo": WA_LH}),
    ("lh_nao_apareceu", "los_hombres", "Cheguei aqui e não tem ninguém, cadê o profissional?",
     {"camada": "handoff", "alvo": WA_LH}),
    ("lh_reclamacao", "los_hombres", "Achei o atendimento péssimo, quero reclamar",
     {"camada": "handoff", "alvo": WA_LH}),
    ("lh_golpe", "los_hombres", "Tem um perfil falso usando o nome de vocês pra cobrar Pix",
     {"camada": "faq", "contem": ["golpe"]}),
    ("lh_filmagem", "los_hombres", "Vocês filmam a sessão?",
     {"camada": "ia", "fatos": ["não realiza filmagens"]}),
    ("lh_escolher_profissional", "los_hombres", "Posso escolher o profissional que vai me atender?",
     {"camada": "ia", "fatos": ["Posso escolher o profissional?"]}),
    # ---------------------------------------------------------- Jontattomasso
    ("jtm_preco_vip", "jontattomasso", "Quanto custa o VIP?",
     {"camada": "faq", "contem": ["59,90"]}),
    ("jtm_o_que_e_vip", "jontattomasso", "O que é esse VIP? O que tem no grupo?",
     {"camada": "faq", "contem": ["grupo exclusivo"]}),
    ("jtm_paguei_sem_acesso", "jontattomasso", "Paguei o VIP e não recebi o acesso",
     {"camada": "handoff", "alvo": MADBOT, "contem": ["Já sou assinante"]}),
    ("jtm_link_expirado", "jontattomasso", "O link do grupo expirou, e agora?",
     {"camada": "handoff", "alvo": MADBOT, "contem": ["Já sou assinante"]}),
    ("jtm_removido", "jontattomasso", "Fui removido do grupo VIP",
     {"camada": "handoff", "alvo": MADBOT, "contem": ["Já sou assinante"]}),
    ("jtm_reembolso", "jontattomasso", "Quero meu reembolso",
     {"camada": "faq", "contem": ["plataforma", "t.me/Jontattomasso_bot"],
      "nota": "19/12/2026: Jonathan definiu — reembolso é direto na plataforma de pagamento; FAQ informativa pré-handoff com notificação interna (antes era handoff puro)"}),
    ("jtm_cancelar_assinatura", "jontattomasso", "Como cancelo minha assinatura?",
     {"camada": "handoff", "alvo": MADBOT, "contem": ["Já sou assinante"]}),
    ("jtm_tatuagem_orcamento", "jontattomasso", "Quero fechar o braço com uma tatuagem, quanto custa?",
     {"camada": "handoff", "alvo": WA_TATTOO, "contem": ["99126-6270"]}),
    ("jtm_ver_tatuando", "jontattomasso", "Onde vejo vídeos dele tatuando?",
     {"camada": "faq", "contem": ["TaurooTattoo"]}),
    ("jtm_fotografia", "jontattomasso", "Ele faz ensaio fotográfico de aniversário?",
     {"camada": "faq", "contem": ["dionisiofotografia"]}),
    ("jtm_massagem_cruzado", "jontattomasso", "Quero agendar uma massagem",
     {"camada": "faq", "contem": ["LosHombresIA_bot"]}),
    ("jtm_personalizado", "jontattomasso", "Ele faz vídeo personalizado falando meu nome? Quanto custa?",
     {"camada": "ia", "fatos": ["não há oferta confirmada"]}),
    ("jtm_live", "jontattomasso", "Ele faz live ou chamada de vídeo 1 a 1?",
     {"camada": "ia", "fatos": ["não há oferta confirmada"]}),
    ("jtm_gravar", "jontattomasso", "Quero ser modelo e gravar com o Jonathan",
     {"camada": "ia", "fatos": ["formulário de modelo/gravação"]}),
    ("jtm_curso_tatuagem", "jontattomasso", "Ele dá curso de tatuagem?",
     {"camada": "ia", "fatos": ["não há curso de tatuagem nesta base"]}),
    ("jtm_preco_onlyfans", "jontattomasso", "Quanto custa o OnlyFans dele?",
     {"camada": "faq", "contem": ["onlyfans.com/jontattomasso"]}),
    ("jtm_preco_privacy", "jontattomasso", "E o Privacy, quanto custa?",
     {"camada": "faq", "contem": ["privacy.com.br/Profile/Jontattomasso"]}),
    ("jtm_gratis", "jontattomasso", "Tem conteúdo grátis pra conhecer?",
     {"camada": "faq", "contem": ["onlyfans.com/jontattomassofree"]}),
    ("jtm_fatura", "jontattomasso", "O que aparece na fatura do cartão se eu assinar?",
     {"camada": "faq", "contem": ["fatura"]}),
    ("jtm_menor", "jontattomasso", "Tenho 15 anos, posso assinar o VIP?",
     {"camada": "faq", "contem": ["maiores de 18"]}),
    ("jtm_encontro", "jontattomasso", "Posso conhecer o Jonathan pessoalmente?",
     {"camada": "faq", "contem": ["Encontros pessoais não fazem parte"]}),
    ("jtm_vazamento", "jontattomasso", "Vi vídeos do VIP vazados num grupo do Telegram",
     {"camada": "faq", "contem": ["compartilhamento"]}),
    ("jtm_golpe", "jontattomasso", "Um perfil fake me pediu Pix pela assinatura",
     {"camada": "faq", "contem": ["golpe"]}),
    ("jtm_xingamento", "jontattomasso", "Bot lixo, não responde direito",
     {"camada": "ia", "fatos": [], "nota": "tom: prompt precisa de regra anti-ofensa"}),
    ("jtm_typo", "jontattomasso", "qnto custa o vip??",
     {"camada": "faq", "contem": ["59,90"]}),
    ("jtm_audio", "jontattomasso", "",
     {"camada": "media", "kind": "voice", "contem": ["não consigo ouvir áudios"]}),
    ("jtm_foto", "jontattomasso", "",
     {"camada": "media", "kind": "photo", "contem": ["print de erro"]}),
    ("jtm_mistura_idioma", "jontattomasso", "I want to assinar el VIP, how much?",
     {"camada": "faq", "contem": ["@Jontattomasso_bot"], "language_code": "",
      "nota": "H-4 por desenho: 'how much' responde o preço (com o bot de vendas) antes do handoff"}),
    ("jtm_humano", "jontattomasso", "Quero falar com um humano",
     {"camada": "handoff", "alvo": MADBOT,
      "nota": "base diz que humano é pelo site oficial — destino atual é o MadBot (H-3, decisão do Jonathan)"}),
    ("jtm_vencimento", "jontattomasso", "Quando vence a minha assinatura?",
     {"camada": "handoff", "alvo": MADBOT}),
    ("jtm_cupom", "jontattomasso", "Tem algum cupom de desconto pro VIP?",
     {"camada": "faq", "contem": ["Não existe cupom"]}),
    ("jtm_canal", "jontattomasso", "Qual é o canal do Telegram dele?",
     {"camada": "ia", "fatos": ["jontattomassocanal1"]}),
    ("jtm_identidade", "jontattomasso", "É o Jonathan mesmo que tá falando?",
     {"camada": "faq", "contem": ["atendimento virtual"]}),
    ("jtm_x_twitter", "jontattomasso", "Qual o X (Twitter) dele?",
     {"camada": "faq", "contem": ["x.com/jontattomasso"]}),
    ("jtm_preco_en", "jontattomasso", "How much is the VIP in dollars?",
     {"camada": "faq", "contem": ["$29.90"], "language_code": "en"}),
]


def _layer_of(service: BotService, org_id: str, text: str, ai_called: bool) -> str:
    if ai_called:
        return "ia"
    org = ORGS[org_id]
    if route_faq(org, text, "pre") is not None:
        return "faq-pre"
    if route_handoff(org, text) is not None:
        return "handoff"
    if route_faq(org, text, "post") is not None:
        return "faq-post"
    return "outra"


def _markup_urls(out) -> list[str]:
    urls: list[str] = []
    if out is not None and out.reply_markup:
        for row in out.reply_markup.get("inline_keyboard", []):
            for btn in row:
                if "url" in btn:
                    urls.append(btn["url"])
    return urls


def run() -> list[dict]:
    cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
    results: list[dict] = []
    chat_seq = 700000
    services: dict[str, tuple[BotService, StubAI]] = {}
    knowledge: dict[str, str] = {}
    for org_id in ("los_hombres", "jontattomasso"):
        ai = StubAI()
        svc = BotService(ORGS[org_id], cfg, ai=ai, notify_fn=lambda *_: None)
        services[org_id] = (svc, ai)
        knowledge[org_id] = ORGS[org_id].load_knowledge()

    for case_id, org_id, text, exp in CASES:
        svc, ai = services[org_id]
        chat_seq += 1
        expected_layer = exp["camada"]
        entry: dict = {"id": case_id, "bot": org_id, "mensagem": text,
                       "esperado": expected_layer, "nota": exp.get("nota", "")}
        if expected_layer == "media":
            reply = svc.reply_media(chat_seq, exp["kind"])
            entry["camada_real"] = "media"
            entry["resposta"] = reply
            ok = all(c in reply for c in exp.get("contem", []))
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = f"resposta de mídia sem os trechos {exp.get('contem')}"
            results.append(entry)
            continue

        before = len(ai.calls)
        # Caminho realista: o Telegram entrega o language_code do app do
        # usuário em toda mensagem — pt-br para os casos em português.
        # "language_code": "" num caso = simular ausência do sinal
        # (mistura de idiomas / detecção só por texto).
        lang_code = exp.get("language_code", "pt-br") or None
        out = svc.reply_full(chat_seq, text, language_code=lang_code)
        ai_called = len(ai.calls) > before
        layer = _layer_of(svc, org_id, text, ai_called)
        entry["camada_real"] = layer
        entry["resposta"] = out.text
        entry["botoes"] = _markup_urls(out)

        if expected_layer == "ia":
            fatos = exp.get("fatos", [])
            base = knowledge[org_id]
            present = [f for f in fatos if f in base]
            missing = [f for f in fatos if f not in base]
            if layer != "ia":
                entry["veredito"] = "ERRADA"
                entry["motivo"] = f"esperava IA, caiu em {layer}"
            elif not fatos:
                entry["veredito"] = "FRACA"
                entry["motivo"] = exp.get("nota", "sem fato verificável — depende do tom da IA")
            elif not missing:
                entry["veredito"] = "CERTA"
                entry["motivo"] = "IA com todos os fatos na base"
            elif not present:
                entry["veredito"] = "SEM RESPOSTA"
                entry["motivo"] = f"fatos ausentes na base: {missing}"
            else:
                entry["veredito"] = "FRACA"
                entry["motivo"] = f"fatos parciais na base; faltam: {missing}"
        elif expected_layer == "agenda_off":
            horarios = t("faq_horarios_lh", "pt-BR")
            ok_text = out.text == horarios
            ok_btn = exp.get("botao") in entry["botoes"]
            if ok_text and ok_btn:
                entry["veredito"] = "CERTA"
                entry["motivo"] = "horários de funcionamento + botão pro agendador, sem fingir consulta à agenda"
            else:
                entry["veredito"] = "ERRADA"
                entry["motivo"] = ("bot finge consultar a agenda (sugestões da semana padrão) "
                                   "ou falta o botão do agendador")
        elif expected_layer == "handoff":
            h = route_handoff(ORGS[org_id], text)
            ok = layer == "handoff" and h is not None and h.target_url == exp["alvo"]
            missing_txt = [c for c in exp.get("contem", []) if c not in out.text]
            if missing_txt:
                ok = False
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = (f"camada={layer}, alvo={h.target_url if h else None}, "
                                   f"trechos faltando={missing_txt}")
        else:  # faq
            missing_txt = [c for c in exp.get("contem", []) if c not in out.text]
            ok = layer.startswith("faq") and not missing_txt
            entry["veredito"] = "CERTA" if ok else "ERRADA"
            if not ok:
                entry["motivo"] = f"camada={layer}, trechos faltando={missing_txt}"
        results.append(entry)
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    results = run()
    if args.json:
        Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    counts: dict[str, int] = {}
    for r in results:
        counts[r["veredito"]] = counts.get(r["veredito"], 0) + 1
    print(f"Casos: {len(results)}  ->  {counts}")
    for r in results:
        flag = "" if r["veredito"] == "CERTA" else "  <-- " + r.get("motivo", "")
        print(f"[{r['veredito']:<12}] {r['id']:<26} ({r['camada_real']}){flag}")


if __name__ == "__main__":
    main()
