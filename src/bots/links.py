"""Cadastro de links da Los Hombres (C-3): carrega o knowledge/los_hombres_links.json.

Antes, o arquivo existia na pasta mas o código só lia os .md — o bot não
montava link por técnica. Agora o JSON é a fonte estruturada de destinos:
apresentação, agendamento e formulário (anamnese) por técnica, além dos
destinos gerais (site, tabela, quiz, agendamento, formulário, WhatsApp).

F-4: links do formulário ganham `?lang=` conforme o idioma detectado
(o formulário aceita pt, en, es, fr, it, de e zh — ver guia na base).

Validação: em 17/12/2026 todos os URLs do JSON responderam HTTP 200
(conferência manual registrada no plano). As âncoras #massagem-* das
páginas de apresentação retornam 200 mas o site não tem esses IDs como
deep link (limitação conhecida do site, registrada em
telegram-plano/validacao-links-2026-12-17.md) — os links continuam sendo
os oficiais documentados.
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .config import KNOWLEDGE_DIR

LINKS_FILE = "los_hombres_links.json"
FORM_LANGS = ("pt", "en", "es", "fr", "it", "de", "zh")


@dataclass(frozen=True)
class TechniqueLinks:
    id: str
    name: str
    reference: str
    presentation: str | None
    booking: str | None
    form: str | None
    state: str


def _norm(text: str) -> str:
    """minúsculas, sem acento, só alfanumérico e espaços — para casar nomes.

    Correção 22/12/2026 (mega-bateria, BUG 5): os espaços são
    COLAPSADOS no fim. Sem isso, a pontuação do nome virava espaço
    extra — _norm("Ventosa — Micael") era "ventosa   micael" (3
    espaços: o travessão + os espaços ao redor), a chave do nome
    canônico não batia com o alias "ventosa micael" (1 espaço) e a
    técnica ficava inalcançável por find_technique, embora o alias
    "ventosa" já existisse no papel."""
    text = unicodedata.normalize("NFKD", (text or "").lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", text).split())


# Nomes alternativos/curtos que os clientes usam -> nome canônico do JSON.
_ALIASES: dict[str, str] = {
    "nuru": "nuru summa",
    "nuru summa": "nuru summa",
    "relaxante": "relaxante sensual",
    "4 maos": "relaxante 4 maos",
    "quatro maos": "relaxante 4 maos",
    "massagem 4 maos": "relaxante 4 maos",
    "cegas": "grupo as cegas",
    "as cegas": "grupo as cegas",
    "ventosa": "ventosa micael",
    "ventosaterapia": "ventosa micael",
    "miofascial": "miofacial",
    "quick": "quick massage",
    "quick massage": "quick massage",
    "tantra": "tantra experience",
    "casal": "nuru casal",
    "hot": "hot",
    "burn": "burn",
    # Correção 22/12/2026: o cliente escreve o nome por extenso
    # ("Tântrica para Casais") e o nome do catálogo é "Tântrica Casal" —
    # sem o alias, find_technique devolvia None e a pergunta de preço
    # caía no fallback (bateria sem IA, casos 46/48 e conversacional).
    "tantrica casal": "tantrica casal",
    "tantrica para casais": "tantrica casal",
    "tantrica casais": "tantrica casal",
    "tantrica para casal": "tantrica casal",
}


class LinksCatalog:
    """Catálogo de destinos da Los Hombres carregado do JSON."""

    # Tokens genéricos demais pra virar apelido sozinhos, mesmo
    # quando são únicos no catálogo: "grupo" (o cliente fala "o
    # grupo" de qualquer coisa), "dos"/"para"/"and" (preposições),
    # "massage" (é "massagem" em inglês, palavra da conversa toda).
    _TOKEN_ALIAS_STOP = {"and", "as", "dos", "para", "de", "do", "da", "grupo", "massage"}

    def __init__(self, data: dict):
        self.destinations: dict[str, str] = dict(data.get("destinos") or {})
        self.techniques: list[TechniqueLinks] = [
            TechniqueLinks(
                id=t.get("id", ""),
                name=t.get("nome", ""),
                reference=t.get("referencia", ""),
                presentation=t.get("apresentacao"),
                booking=t.get("agendamento"),
                form=t.get("formulario"),
                state=t.get("estado", ""),
            )
            for t in data.get("tecnicas") or []
        ]
        self._by_norm: dict[str, TechniqueLinks] = {}
        for tech in self.techniques:
            self._by_norm[_norm(tech.name)] = tech
        for alias, canonical in _ALIASES.items():
            target = self._by_norm.get(_norm(canonical))
            if target is not None:
                self._by_norm.setdefault(_norm(alias), target)
        # Correção 22/12/2026 (mega-bateria, BUG 5): apelido
        # DERIVADO — o token distintivo de cada técnica vira nome
        # pesquisável. Regra: token (≥4 letras, fora da stoplist)
        # que aparece no nome de UMA técnica só do catálogo vira
        # apelido dela. É o que alcança "micael" (de "Ventosa —
        # Micael": nenhum cliente digita o nome completo), "blind",
        # "bdsm", "teaser", "experientia", "tradicional", "casais",
        # "sensual", "deuses"... Token compartilhado NÃO vira
        # apelido ("summa" está em Nuru Summa e Summa Experientia;
        # "relaxante"/"nuru"/"tantra"/"casal" idem — esses seguem
        # nos aliases explícitos acima, com o destino decidido).
        token_count: dict[str, int] = {}
        token_owner: dict[str, TechniqueLinks] = {}
        for tech in self.techniques:
            for token in set(_norm(tech.name).split()):
                token_count[token] = token_count.get(token, 0) + 1
                token_owner[token] = tech
        for token, count in token_count.items():
            if (
                count == 1
                and len(token) >= 4
                and token not in self._TOKEN_ALIAS_STOP
            ):
                self._by_norm.setdefault(token, token_owner[token])

    @classmethod
    def load(cls, path: Path | None = None) -> "LinksCatalog":
        path = path or (KNOWLEDGE_DIR / LINKS_FILE)
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def find_technique(self, text: str) -> TechniqueLinks | None:
        """Acha a técnica citada no texto (nome canônico ou apelido)."""
        norm = f" {_norm(text)} "
        # Nome mais longo primeiro, para "nuru casal" vencer "nuru".
        for name in sorted(self._by_norm, key=len, reverse=True):
            if name and f" {name} " in norm:
                return self._by_norm[name]
        return None

    def form_url(self, technique: TechniqueLinks | None, language: str = "pt-BR") -> str:
        """URL do formulário (da técnica ou o geral) com ?lang= do idioma (F-4)."""
        url = (technique.form if technique and technique.form else None) or self.destinations.get("formulario", "")
        return with_lang(url, language)


def with_lang(url: str, language: str = "pt-BR") -> str:
    """Aplica ?lang= (ou &lang=) nas URLs do formulário, se o idioma for aceito.

    Só mexe em URLs do domínio do formulário (chatgpt.site); demais URLs
    voltam intactas. Idiomas fora da lista do formulário caem para pt.
    """
    if not url or "chatgpt.site" not in url:
        return url
    lang = (language or "pt-BR").split("-")[0].lower()
    if lang not in FORM_LANGS:
        lang = "pt"
    if "lang=" in url:
        return re.sub(r"lang=[a-zA-Z-]+", f"lang={lang}", url)
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}lang={lang}"


_CATALOG: LinksCatalog | None = None


def get_catalog() -> LinksCatalog:
    """Catálogo singleton (carrega o JSON uma vez por processo)."""
    global _CATALOG
    if _CATALOG is None:
        _CATALOG = LinksCatalog.load()
    return _CATALOG
