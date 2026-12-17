"""Cliente mínimo da OpenAI (chat completions) usando só a stdlib.

A chave vem de OPENAI_API_KEY (ServiceConfig) — nunca do código.
"""
from __future__ import annotations

import json
import urllib.request

from .config import ServiceConfig

API_URL = "https://api.openai.com/v1/chat/completions"


class OpenAIClient:
    def __init__(self, config: ServiceConfig):
        config.require_openai()
        self._key = config.openai_api_key
        self._model = config.openai_model

    def chat(self, messages: list[dict[str, str]], timeout_s: int = 60) -> str:
        payload = json.dumps({"model": self._model, "messages": messages}).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:  # noqa: S310 (URL fixa da OpenAI)
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
