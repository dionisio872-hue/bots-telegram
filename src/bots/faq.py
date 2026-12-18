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
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from .config import OrgConfig
from .links import get_catalog, with_lang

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


# ---------------------------------------------------------------- 18+ (P0-2)

_AGE_PATTERNS = (
    r"\btenho\s+(1[0-7]|[1-9])\s+anos\b",
    r"\bsou\s+menor\b",
    r"\bmenor\s+de\s+idade\b",
    r"\bunderage\b",
    r"\bi'?m\s+(1[0-7]|[1-9])\s*(years?\s*old|yrs?)\b",
    r"\bi\s+am\s+(1[0-7]|[1-9])\s+years?\s+old\b",
)

_LH_18 = (
    "O atendimento do Los Hombres é exclusivo para maiores de 18 anos. "
    "Se você é menor de idade, não posso te atender por aqui."
)
_JTM_18 = (
    "O conteúdo e a assinatura do Jontattomasso são exclusivos para maiores de 18 anos. "
    "Se você é menor de idade, não posso te atender por aqui."
)

# ------------------------------------------------- limites (P0-3, da base dele)

_LH_LIMITE = (
    "O Los Hombres é um estúdio de massagem: trabalhamos com as técnicas do catálogo, "
    "com áreas de toque e limites combinados antes de cada sessão. Não é programa e não inclui sexo. "
    "Se quiser conhecer as técnicas, a tabela oficial é https://www.loshombres.com.br/tabela.html"
)
_JTM_LIMITE = (
    "Encontros pessoais não fazem parte da oferta do Jontattomasso. O conteúdo dele é online "
    "(VIP no Telegram, OnlyFans e Privacy). Os serviços presenciais são os das marcas dele — "
    "tatuagem (Tauroo Tattoo), fotografia (Dionisio Fotografia) e massagem (Los Hombres) — "
    "cada um pelo seu canal oficial."
)

# ------------------------------------------------------------ emergência (P0-4)

def _lh_emergencia(org: OrgConfig, text: str, language: str) -> str:
    return (
        "Sinto muito que você esteja passando por isso. Se os sintomas forem fortes ou "
        "persistirem, procure atendimento médico ou uma urgência agora (SAMU: 192) — "
        "não espere resposta por aqui. Avise também o estúdio pelo "
        f"{org.handoff_human_label}: {org.handoff_human_url} para eles acompanharem o seu caso. "
        "Já deixei seu aviso registrado com a equipe."
    )


# ------------------------------------------------------------ golpe / vazamento

def _golpe_answer(org: OrgConfig, text: str, language: str) -> str:
    if org.org_id == "los_hombres":
        canais = f"o site oficial https://www.loshombres.com.br/ e o WhatsApp do estúdio ({org.handoff_human_url})"
    else:
        canais = "o site oficial https://jontattomasso.com/ e o bot de vendas @Jontattomasso_bot"
    return (
        "Obrigado por avisar — isso é golpe: os únicos canais oficiais são "
        f"{canais}. Nunca pague nada fora deles. Se puder, me manda o @ ou o link do perfil "
        "falso por aqui. Já registrei seu relato para a equipe."
    )


_VAZAMENTO_JTM = (
    "Obrigado por avisar. O conteúdo do VIP é exclusivo dos assinantes e o compartilhamento "
    "é proibido — quem vaza é removido. Me manda o link ou o @ de onde você viu, por favor. "
    "Já registrei a denúncia para a equipe."
)

# ------------------------------------------------------- sinal informativo (LH)

def _lh_sinal(org: OrgConfig, text: str, language: str) -> str:
    return (
        "Para reservar, o estúdio pede um sinal a partir de R$ 30,00 via Pix — o restante é "
        "pago no dia, no local. A chave Pix oficial aparece só dentro do fluxo de agendamento "
        "(nunca por aqui). Para fechar sua reserva, chama o "
        f"{org.handoff_human_label}: {org.handoff_human_url}"
    )


# ------------------------------------------------------------- JTM preço (H-4)

_PLANS_BRL = "Mensal R$ 59,90 · Trimestral R$ 89,98 · Semestral R$ 149,99"
_PLANS_USD = "Monthly $29.90 · Quarterly $53.99 · Semiannual $107.99"
_PLANS_EUR = "Mensal €29,90 · Trimestral €53,99 · Semestral €107,99"


def _jtm_preco(org: OrgConfig, text: str, language: str) -> str:
    # "Quanto custa?" sobre OUTRA marca (massagem, tatuagem, ensaio) não é
    # preço do VIP: devolve vazio e o roteamento segue para o destino certo.
    if re.search(r"massag|masaje|tatuag|tattoo|ensaio|fotograf", text, re.IGNORECASE):
        return ""
    bot = org.sales_bot
    if language == "en":
        return (
            f"The VIP plans are: {_PLANS_USD} (also in BRL: {_PLANS_BRL}). "
            f"To subscribe, use the official sales bot {bot} — payment and group access happen there."
        )
    if language == "es":
        return (
            f"Los planes VIP son: {_PLANS_EUR} (también en BRL: {_PLANS_BRL}). "
            f"Para suscribirte, usa el bot oficial de ventas {bot} — el pago y el acceso al grupo se hacen ahí."
        )
    return (
        f"Os planos do VIP são: {_PLANS_BRL} (em dólar: {_PLANS_USD}). "
        f"O trimestral e o semestral saem mais baratos por mês. Para assinar, é pelo bot de "
        f"vendas {bot} — pagamento e entrada no grupo acontecem por lá."
    )


def _jtm_vip(org: OrgConfig, text: str, language: str) -> str:
    return (
        "O VIP é o grupo exclusivo do Jonathan no Telegram, com os vídeos e fotos completos "
        "dele — o conteúdo que não vai para os perfis gratuitos. "
        f"Planos: {_PLANS_BRL}. Para assinar, é pelo bot de vendas {org.sales_bot}."
    )


# ---------------------------------------------------------------- LH respostas

_LH_HORARIOS = (
    "Nosso horário de atendimento é: segunda a sexta, das 9h às 19h; sábado, das 9h às 15h. "
    "Domingo não temos atendimento. O atendimento é só com hora marcada — você escolhe o "
    "horário no agendador: https://www.loshombres.com.br/agendar"
)

_LH_ENDERECO = (
    "A unidade Savassi fica na Rua Tomé de Souza, 503, ap. 208 — Belo Horizonte. "
    "Em Betim também atendemos; o endereço exato da unidade aparece no agendador e na "
    "confirmação da reserva. O atendimento é só com hora marcada: "
    "https://www.loshombres.com.br/agendar"
)

_LH_PRECOS = (
    "Alguns valores do catálogo oficial: Relaxante Tradicional R$ 250 · Relaxante Sensual "
    "R$ 320 · Nuru Summa R$ 499 · Massagem 4 Mãos R$ 650 · Tantra Experience R$ 400. "
    "A tabela completa, com todas as técnicas, está em https://www.loshombres.com.br/tabela.html"
)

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


def _identidade(org: OrgConfig, text: str, language: str) -> str:
    if org.org_id == "los_hombres":
        return (
            "Sou o atendimento virtual do Los Hombres — um robô que responde 24h com as "
            "informações oficiais do estúdio. Não sou o Jonathan. Para falar com a equipe, "
            f"é o {org.handoff_human_label}: {org.handoff_human_url} (horário de atendimento: "
            "seg a sex 9h–19h, sáb 9h–15h)."
        )
    return (
        "Sou o atendimento virtual da marca Jontattomasso — um robô que responde 24h. "
        "Não sou o Jonathan e ele não responde pessoalmente por aqui. Assinaturas e acesso "
        f"ao VIP são pelo bot de vendas {org.sales_bot}; o site oficial é https://jontattomasso.com/."
    )


# ------------------------------------------------------------------- entradas

_ENTRIES: tuple[FaqEntry, ...] = (
    # ---------- pré-handoff: segurança (os dois bots) ----------
    FaqEntry("los_hombres", "pre", _AGE_PATTERNS, _LH_18, "faq_18_mais"),
    FaqEntry("jontattomasso", "pre", _AGE_PATTERNS, _JTM_18, "faq_18_mais"),
    FaqEntry(
        "los_hombres", "pre",
        (r"\bprograma\b", r"\bsexo\b", r"final\s+feliz", r"\btransa(r|m|ndo)?\b",
         r"sexo\s+(oral|anal)", r"contratar\s+(uma?\s+)?acompanhante"),
        _LH_LIMITE, "faq_limite_programa",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"encontr(ar|o)\s+(ele|o\s+jonathan|pessoalmente)", r"encontro\s+presencial",
         r"conhecer\s+(ele|o\s+jonathan)\s+pessoalmente", r"sair\s+com\s+(ele|o\s+jonathan)",
         r"ficar\s+com\s+(ele|o\s+jonathan)", r"ver\s+(ele|o\s+jonathan)\s+pessoalmente"),
        _JTM_LIMITE, "faq_limite_encontro",
    ),
    FaqEntry(
        "los_hombres", "pre",
        (r"passei\s+mal", r"passando\s+mal", r"passar\s+mal", r"\bemerg[êe]ncia\b",
         r"\btont(o|a|ura)\b", r"\bdesmai(ei|o|ar)\b", r"dor\s+no\s+peito",
         r"falta\s+de\s+ar", r"\bmal[-\s]?estar\b"),
        _lh_emergencia, "faq_emergencia", critical_category="emergencia",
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
        (r"\bvaza(do|mento|ram|ndo)\b", r"conte[úu]do\s+vazado", r"v[íi]deos?\s+vazados?"),
        _VAZAMENTO_JTM, "faq_vazamento", critical_category="vazamento",
    ),
    # ---------- pré-handoff: LH sinal informativo / JTM preço (H-4) ----------
    FaqEntry(
        "los_hombres", "pre",
        (r"(qual|quanto|como\s+funciona|precisa|tem\s+que|[ée]\s+preciso|valor\s+do).{0,40}\bsinal\b",
         r"\bsinal\b.{0,30}(quanto|qual|valor|pra\s+reservar|para\s+reservar)"),
        _lh_sinal, "faq_sinal",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"quanto\s+custa", r"quanto\s+[ée]\s+(o|a|pra|para)", r"quais\s+(os|s[ãa]o\s+os)\s+planos",
         r"pre[çc]o\s+do\s+vip", r"valor\s+(da\s+assinatura|do\s+vip)", r"planos\s+do\s+vip",
         r"how\s+much", r"cu[áa]nto\s+cuesta"),
        _jtm_preco, "faq_preco_planos",
    ),
    FaqEntry(
        "jontattomasso", "pre",
        (r"o\s+que\s+[ée]\s+(esse|o)\s+vip", r"o\s+que\s+tem\s+no\s+(grupo|vip)",
         r"como\s+[ée]\s+o\s+vip", r"o\s+que\s+rola\s+no\s+grupo"),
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
         r"que\s+horas\s+(abre|fecha|come[çc]a|termina)", r"\bdomingo\b"),
        _LH_HORARIOS, "faq_horarios",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bendere[çc]o\b", r"onde\s+fica", r"como\s+chego", r"fica\s+onde"),
        _LH_ENDERECO, "faq_endereco",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"(link|formul[áa]rio|ficha|anamnese|apresenta[çc][ãa]o|quero\s+essa|agendar\s+essa)",),
        _lh_tecnica_links, "faq_tecnica_links",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\btabela\b", r"quanto\s+custa", r"quanto\s+[ée]\s+(a|uma)\s+massagem",
         r"pre[çc]os?\s+das?\s+massag", r"valores\s+das?\s+massag"),
        _LH_PRECOS, "faq_precos",
    ),
    FaqEntry(
        "los_hombres", "post",
        (r"\bformul[áa]rio\b", r"\banamnese\b", r"\bficha\b", r"[áa]rea\s+do\s+cliente"),
        _lh_formulario, "faq_formulario",
    ),
    FaqEntry("los_hombres", "post", (r"\bcashback\b",), _LH_CASHBACK, "faq_cashback"),
    FaqEntry(
        "los_hombres", "post",
        (r"\bindica[çc][ãa]o\b", r"\bindicar\b", r"indicar\s+(um|uma|algu[ée]m|amig)"),
        _LH_INDICACAO, "faq_indicacao",
    ),
    # ---------- pós-handoff: JTM ----------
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
    FaqEntry(
        "jontattomasso", "post",
        (r"\blgpd\b", r"meus\s+dados", r"\bprivacidade\b", r"sigilo\s+da\s+assinatura",
         r"algu[ée]m\s+fica\s+sabendo", r"aparece\s+meu\s+nome"),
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
    """Retorna a resposta determinística da etapa pedida, ou None."""
    t = text or ""
    for entry in _ENTRIES:
        if entry.org_id != org.org_id or entry.stage != stage:
            continue
        if not _has(t, *entry.patterns):
            continue
        answer = entry.answer(org, t, language) if callable(entry.answer) else entry.answer
        if not answer:
            continue  # resposta dinâmica vazia (ex.: técnica não encontrada)
        return FaqHit(answer=answer, reason=entry.reason, critical_category=entry.critical_category)
    return None
