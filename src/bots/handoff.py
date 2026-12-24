"""Roteamento de handoff: quando o bot deve encaminhar em vez de responder.

Regras:
- Los Hombres: confirmação, remarcação, cancelamento, pagamento/sinal e
  pedido de humano vão para o WhatsApp do estúdio (wa.me/5531983244713).
- Jontattomasso: assinatura/pagamento/acesso VIP vão para o bot de vendas
  MadBot (@Jontattomasso_bot); suporte de assinatura (paguei e não recebi,
  removido, link expirado, reembolso, erro no pagamento) também vai ao
  MadBot, mas com contexto de suporte (H-2); orçamento de tatuagem vai
  para o WhatsApp do estúdio (31) 99126-6270; o resto, para o site oficial.

Handoffs críticos (critical=True) disparam a notificação interna ao
Jonathan (H-5, notify.py): reclamação, profissional não apareceu.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .config import OrgConfig


@dataclass(frozen=True)
class Handoff:
    target_label: str
    target_url: str  # "" quando o destino é um @ de bot (sem URL direta útil além de t.me)
    reason: str
    critical: bool = False
    category: str = ""
    # Categoria de notificação interna NÃO crítica (ex.: "parceria"):
    # o service avisa o Jonathan mesmo sem critical=True.
    notify_category: str = ""


def _has(text: str, *patterns: str) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


_HUMAN = (r"\bhumano\b", r"\batendente\b", r"\bpessoa de verdade\b", r"falar com (alguém|alguem|vocês|voces)",
          r"\bspeak to (a )?human\b", r"\bagente\b")
_LH_STUDIO = (
    r"\bconfirm(ar|ação|acao)\b.*\b(reserva|horário|horario|agendamento)\b",
    r"\bremarc", r"\bcancel", r"\bsinal\b", r"\bcomprovante\b", r"\bjá paguei\b", r"\bja paguei\b",
    r"\breschedule\b", r"\bcancel my\b",
)
# H-1: novos gatilhos operacionais da Los Hombres.
_LH_ATRASO = (
    r"\batras(ad|o|ei|ando)\b", r"vou\s+chegar\s+atrasado", r"t[ôo]\s+a\s+caminho",
    r"t[ôo]\s+chegando", r"chego\s+em\s+\d+", r"estou\s+atrasado",
)
_LH_DESISTENCIA = (
    r"\breagend", r"n[ãa]o\s+vou\s+conseguir", r"n[ãa]o\s+vai\s+dar(\s+pra|\s+para)?\s*(ir|comparecer|hoje)?",
    r"\bimprevisto\b", r"n[ãa]o\s+consigo\s+ir", r"n[ãa]o\s+vou\s+poder\s+ir",
    r"surgiu\s+um\s+imprevisto",
)
_LH_PROBLEMAS = (
    r"cobraram\s+(um\s+)?valor\s+errado", r"cobran[çc]a\s+errada", r"cobran[çc]a\s+indevida",
    r"valor\s+errado", r"cobrado\s+errado", r"cobraram\s+errado",
    r"erro\s+no\s+(agendador|site|pagamento)", r"(agendador|site)\s+(deu|com)\s+erro",
    r"agendador.{0,25}erro", r"erro.{0,25}agendador",
    r"n[ãa]o\s+consigo\s+(agendar|pagar|reservar)", r"pagamento\s+no\s+site\s+falhou",
    r"deu\s+erro\s+(no|ao|pra|para)\s+(pagar|agendar)",
)
_LH_RECLAMACAO = (
    r"\breclama", r"\binsatisfeit", r"quero\s+reclamar", r"\bp[ée]ssim[oa]\s+atendimento",
    r"atendimento\s+(foi\s+)?(ruim|p[ée]ssimo|horr[íi]vel)",
    # Correção 22/12/2026 (D3): a reclamação por FORMA VERBAL não
    # escalava — "vocês atrasaram 40 minutos, quero meu dinheiro de
    # volta" caía no fallback, sem handoff e sem alerta (bateria sem
    # IA, caso 57). Atraso DO ESTÚDIO (atrasaram/atrasou/demorou) e
    # pedido de devolução entram aqui; "atrasado/atraso" continua
    # sendo o cliente atrasado (_LH_ATRASO, não-crítico).
    r"\batrasaram\b", r"\batrasou\b", r"\bdemorou\b", r"\bdemoraram\b",
    r"esperando\s+h[áa]\b",
    r"quero\s+meu\s+dinheiro\s+de\s+volta", r"dinheiro\s+de\s+volta",
    # Correção 22/12/2026 (mega-bateria, BUG 4): o pedido de falar
    # com o DONO/responsável e a indignação ("isso aqui é um
    # absurdo", "que vergonha") não casavam NENHUM gatilho — cliente
    # irritado recebia o menu genérico, sem handoff e sem alerta
    # (mesmo formato do caso Marcelo B da triagem). "vergonha" só
    # entra em construção de reclamação ("que vergonha", "uma
    # vergonha", "vergonha esse atendimento") — "sem vergonha"
    # solto pode ser brincadeira do cliente e NÃO escala.
    r"falar\s+com\s+o\s+dono", r"falar\s+com\s+o\s+respons[áa]vel",
    r"\babsurdo\b",
    r"que\s+vergonha", r"\buma\s+vergonha\b",
    r"vergonha\s+(esse|essa|isso|desse|dessa|do\s+atendimento|no\s+atendimento)",
)
_LH_NAO_APARECEU = (
    r"profissional\s+n[ãa]o\s+(apareceu|chegou|veio)", r"n[ãa]o\s+tem\s+ningu[ée]m",
    r"cad[êe]\s+o\s+(profissional|massagista)", r"cheguei\s+e\s+n[ãa]o\s+tinha\s+ningu[ée]m",
    r"n[ãa]o\s+apareceu\s+ningu[ée]m", r"t[ôo]\s+aqui\s+e\s+n[ãa]o\s+tem\s+ningu[ée]m",
)
_JTM_SALES = (
    r"\bassinar\b", r"\bassinatura\b", r"\brenovar\b", r"\bpagar\b", r"\bpagamento\b",
    r"\bvip\b", r"\bplano", r"\bsubscri", r"\brenew\b", r"\bpay\b",
)
# H-2: suporte de assinatura — vai ao MadBot com contexto de suporte.
_JTM_SUPPORT = (
    r"\bpaguei\b", r"n[ãa]o\s+recebi\s+(o\s+)?acesso", r"sem\s+acesso", r"cad[êe]\s+meu\s+acesso",
    r"fui\s+removido", r"removido\s+do\s+grupo", r"me\s+removeram",
    r"link\s+(do\s+grupo\s+)?(expirou|n[ãa]o\s+funciona|vencido)", r"o\s+link\s+n[ãa]o\s+abre",
    r"link.{0,30}n[ãa]o\s+funciona",
    # "o link do grupo não abre" — palavras entre "link" e o problema
    # (bateria adversarial 19/12/2026: caía na IA em vez do suporte).
    r"\blink\b.{0,30}n[ãa]o\s+(abre|funciona|carrega)",
    r"paguei\s+duas\s+vezes", r"pagamento\s+duplicado", r"cobr(aram|ado)\s+duas\s+vezes",
    r"\breembolso\b", r"dinheiro\s+de\s+volta", r"quero\s+meu\s+dinheiro",
    r"\bcancel(ar|amento|o|a)?\s+(minha\s+)?(assinatura|plano)\b", r"\bcancel my\b",
    r"erro\s+no\s+pagamento", r"erro\s+ao\s+pagar", r"erro.{0,15}pag", r"pagamento\s+falhou", r"n[ãa]o\s+entrou\s+o\s+acesso",
    # Reforço de suporte básico (Fase 2 — híbrido, 21/12/2026): variações
    # que caíam na IA sendo suporte padronizado de acesso ao grupo.
    r"n[ãa]o\s+consigo\s+entrar", r"n[ãa]o\s+entrou\s+no\s+grupo",
    r"grupo\s+n[ãa]o\s+aparece", r"cad[êe]\s+o\s+grupo",
    r"n[ãa]o\s+consigo\s+acessar", r"sem\s+acesso\s+ao\s+grupo",
    # Correção 22/12/2026 (C3): problema para ASSISTIR não escalava —
    # "não consigo ver os vídeos" caía no fallback (bateria sem IA,
    # caso 33). Vídeos que não carregam/não abrem = suporte.
    r"n[ãa]o\s+consigo\s+(ver|assistir)\s+(os\s+)?v[íi]deos",
    r"n[ãa]o\s+(abre|abrem|carrega|carregam)\s+(os\s+)?v[íi]deos",
    r"v[íi]deos?\s+n[ãa]o\s+(carrega|carregam|abre|abrem|funciona|funcionam|roda|rodam)",
    r"v[íi]deos?\s+n\s+(carrega|carregam|abre|abrem)",
    r"os\s+v[íi]deos\s+n[ãa]o",
    r"tela\s+preta",
)
# Correção 22/12/2026 (mega-bateria, BUG 4): o JTM não tinha
# NENHUM gatilho de reclamação — "falar com o dono", "absurdo",
# "que vergonha" caíam na IA/fallback, sem escalonamento nem
# alerta. Os mesmos gatilhos da LH entram aqui e viram handoff
# CRÍTICO pro bot de vendas (contexto de suporte) + alerta interno.
_JTM_RECLAMACAO = (
    r"\breclama", r"\binsatisfeit", r"quero\s+reclamar", r"\bp[ée]ssim[oa]\s+atendimento",
    r"atendimento\s+(foi\s+)?(ruim|p[ée]ssimo|horr[íi]vel)",
    r"falar\s+com\s+o\s+dono", r"falar\s+com\s+o\s+respons[áa]vel",
    r"\babsurdo\b",
    r"que\s+vergonha", r"\buma\s+vergonha\b",
    r"vergonha\s+(esse|essa|isso|desse|dessa|do\s+atendimento|no\s+atendimento)",
)
# Correção 21/12/2026: "quero tatuar" (verbo) NÃO casava — só
# "tatuagem"/"tattoo" estavam cobertos, e a forma curta caía na IA.
_JTM_TATTOO = (r"\btatuagem\b", r"\btatuar\b", r"\btattoo\b", r"\borçamento\b.*\btatu", r"\bfechar.*braço\b")

# Parcerias JG Multisserviços (23/12/2026): proposta com valores,
# negociação, exclusividade e fechamento de parceria COMERCIAL nunca
# são do bot — vão pra equipe com notificação interna NÃO crítica.
# Informação pública de parcerias é FAQ determinística (faq.py) e NÃO
# casa aqui. Exportado pra faq.py usar como guarda: texto que casa
# aqui nunca é respondido por FAQ de parceria.
PARCERIA_HANDOFF_PATTERNS: tuple[str, ...] = (
    r"fechar[^.?!]{0,30}(parcer|parceir|divulga|anunci|anucni|publi|neg[óo]cio)",
    r"(parcer|parceir)\w*[^.?!]{0,30}\bfechar\b",
    r"\bfechamento\b[^.?!]{0,30}(parcer|parceir|divulga|anunci|anucni|publi)",
    r"fechar\s+com\s+(voc[êe]s|vcs)\b",
    r"\bminha proposta\b[^.?!]{0,20}(é|:)",
    r"\bsegue (a |minha )?proposta\b",
    r"\bproposta\b[^.?!]{0,40}R\$\s?\d",
    r"(parcer\w*|parceir\w*|divulga\w*|an[uú]nci\w*|anucni\w*|publi\w*|permuta\w*)[^.?!]{0,40}R\$\s?\d",
    r"R\$\s?\d[\d.,]*[^.?!]{0,40}(parcer\w*|parceir\w*|divulga\w*|an[uú]nci\w*|anucni\w*|publi\w*|permuta\w*)",
    r"\bcobro\b[^.?!]{0,25}R\$\s?\d",
    r"R\$\s?\d[\d.,]*\s?(por|per)\s+(reels|stories|post|publi|divulga)",
    r"permuta\w*[^.?!]{0,40}(vale|valor|equival)",
    r"\bcontrato\s+(de|da|do|pra|para)\s+[^.?!]{0,20}(parcer|parceir|divulga|anunci|publi)",
    r"(parcer|parceir|divulga|anunci|publi)\w*[^.?!]{0,30}\bcontrato\b",
    r"\b(qro|qero|quero|vou|posso|preciso)\b[^.?!]{0,20}(mandar|enviar)\b[^.?!]{0,20}proposta\b",
    r"\b(pagar|pagamento)\b[^.?!]{0,30}(publi|divulga|anunci|anucni|parcer|parceir)",
    r"\bexclusividade\b",
    r"exclusiv\w*[^.?!]{0,30}(parcer|parceir|divulga|anunci|publi|marca|contrato)",
    r"negoci\w*[^.?!]{0,30}(valores|tabela|desconto|campanha|contrato)\b",
    r"negocia\b[^.?!]{0,35}(fixo|mensal)",
    # en/es: fechar/negociar a parceria também é da equipe.
    r"close\s+(the\s+)?(partnership|deal)",
    r"cerrar\s+[^.?!]{0,25}(alianza|acuerdo|trato)",
    r"negotiat\w*[^.?!]{0,30}(partnership|terms|deal)",
    r"negociar\s+[^.?!]{0,25}(alianza|publicidad|parcer)",
)
_PARCERIA_CONTEXT = (
    r"parcer|parceir|divulga|an[uú]nci|anucni|publi|permuta|patroc[ií]n|marca|canal|"
    r"tabela|proposta|contraproposta|campanha|partnership|alianza|brand|channel"
)


def _is_parceria_handoff(text: str) -> bool:
    """Proposta/valores/negociação/exclusividade de parceria comercial."""
    if _has(text, *PARCERIA_HANDOFF_PATTERNS):
        return True
    # "Negociar" sozinho é ambíguo (pode ser plano/VIP): só vira
    # parceria com palavra de contexto comercial na mesma mensagem.
    return bool(
        re.search(r"negoci|negotiat", text, re.IGNORECASE)
        and re.search(_PARCERIA_CONTEXT, text, re.IGNORECASE)
    )


def route_handoff(org: OrgConfig, text: str) -> Handoff | None:
    """Retorna o handoff apropriado, ou None se o bot pode responder."""
    t = text or ""
    if org.org_id == "los_hombres":
        if _has(t, *_LH_NAO_APARECEU):
            return Handoff(
                target_label=org.handoff_human_label,
                target_url=org.handoff_human_url,
                reason="profissional_nao_apareceu",
                critical=True,
                category="profissional_nao_apareceu",
            )
        if _has(t, *_LH_RECLAMACAO):
            return Handoff(
                target_label=org.handoff_human_label,
                target_url=org.handoff_human_url,
                reason="reclamacao",
                critical=True,
                category="reclamacao",
            )
        if (
            _has(t, *_HUMAN)
            or _has(t, *_LH_STUDIO)
            or _has(t, *_LH_ATRASO)
            or _has(t, *_LH_DESISTENCIA)
            or _has(t, *_LH_PROBLEMAS)
        ):
            return Handoff(
                target_label=org.handoff_human_label,
                target_url=org.handoff_human_url,
                reason="confirmacao_remarcacao_cancelamento_pagamento_ou_humano",
            )
        return None

    if org.org_id == "jontattomasso":
        # Pergunta sobre CURSO de tatuagem não é orçamento: a base responde
        # (não há curso de tatuagem; o curso é o Jornada do Criador).
        # Bateria 18/12/2026: "ele dá curso de tatuagem?" era desviado
        # para o WhatsApp do estúdio sem resposta.
        if _has(t, *_JTM_TATTOO) and not re.search(r"\bcurso\b", t, re.IGNORECASE):
            return Handoff(
                target_label="WhatsApp do estúdio de tatuagem (31) 99126-6270",
                target_url=org.tattoo_whatsapp,
                reason="orcamento_tatuagem_so_pelo_whatsapp_do_estudio",
            )
        if _has(t, *_JTM_RECLAMACAO):
            return Handoff(
                target_label=f"bot de vendas {org.sales_bot}",
                target_url=f"https://t.me/{org.sales_bot.lstrip('@')}",
                reason="reclamacao",
                critical=True,
                category="reclamacao",
            )
        if _is_parceria_handoff(t):
            return Handoff(
                target_label="Equipe JG Multisserviços — Parcerias",
                target_url="https://jontattomasso.com/parcerias/",
                reason="parceria_comercial",
                notify_category="parceria",
            )
        if _has(t, *_JTM_SUPPORT):
            return Handoff(
                target_label=f"bot de vendas {org.sales_bot}",
                target_url=f"https://t.me/{org.sales_bot.lstrip('@')}",
                reason="suporte_assinatura",
            )
        if _has(t, *_JTM_SALES) or _has(t, *_HUMAN):
            return Handoff(
                target_label=f"bot de vendas {org.sales_bot}",
                target_url=f"https://t.me/{org.sales_bot.lstrip('@')}",
                reason="assinatura_pagamento_acesso_vip",
            )
        return None

    return None
