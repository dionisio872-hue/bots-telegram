"""Configuração das organizações e do serviço.

Nenhum token fica hardcoded: os tokens vêm de variáveis de ambiente
(BOT_TOKEN_JTM / BOT_TOKEN_LH) e a chave da OpenAI de OPENAI_API_KEY.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = BASE_DIR / "knowledge"


@dataclass(frozen=True)
class OrgConfig:
    """Configuração de um bot (uma organização)."""

    org_id: str
    display_name: str
    token_env: str  # nome da variável de ambiente com o token do bot
    knowledge_files: tuple[str, ...]  # arquivos em knowledge/
    site_url: str
    handoff_human_url: str  # atendimento humano principal
    handoff_human_label: str
    sales_bot: str = ""  # @ do bot de vendas, quando houver
    tattoo_whatsapp: str = ""  # só Jontattomasso (orçamento de tatuagem)

    @property
    def token(self) -> str:
        return os.environ.get(self.token_env, "")

    def load_knowledge(self) -> str:
        parts: list[str] = []
        for name in self.knowledge_files:
            path = KNOWLEDGE_DIR / name
            parts.append(path.read_text(encoding="utf-8"))
        return "\n\n---\n\n".join(parts)


ORGS: dict[str, OrgConfig] = {
    "jontattomasso": OrgConfig(
        org_id="jontattomasso",
        display_name="Jontattomasso",
        token_env="BOT_TOKEN_JTM",
        knowledge_files=("jontattomasso_base.md",),
        site_url="https://jontattomasso.com/",
        handoff_human_url="https://jontattomasso.com/",
        handoff_human_label="site oficial",
        sales_bot="@Jontattomasso_bot",
        tattoo_whatsapp="https://wa.me/5531991266270",
    ),
    "los_hombres": OrgConfig(
        org_id="los_hombres",
        display_name="Los Hombres",
        token_env="BOT_TOKEN_LH",
        knowledge_files=("los_hombres_base.md", "los_hombres_guia.md"),
        site_url="https://www.loshombres.com.br/",
        handoff_human_url="https://wa.me/5531983244713",
        handoff_human_label="WhatsApp do estúdio Los Hombres",
    ),
}


@dataclass
class ServiceConfig:
    openai_api_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", "").strip())
    openai_model: str = field(default_factory=lambda: os.environ.get("OPENAI_MODEL", "gpt-6-luna"))
    poll_timeout_s: int = 30
    history_limit: int = 12  # mensagens de contexto por conversa

    def require_openai(self) -> None:
        if not self.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY não definida (veja .env.example).")
