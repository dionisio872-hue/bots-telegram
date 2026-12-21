"""Servidor HTTP dos bots de Telegram — só stdlib, entrypoint do serviço.

Rota B: serviço próprio dos bots no Render (plano Free).
Start command:  python main.py   (o Render injeta a porta na variável PORT.)

Rotas:
  POST /telegram/loshombres
  POST /telegram/jontattomasso
  GET  /healthz  -> {"ok": true, "ai": {...}} (health check do Render +
                    estado da IA por bot — Fase 1 do plano híbrido)
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from webhook import PATH_TO_ORG, build_dispatcher

dispatcher = build_dispatcher()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 (API do http.server)
        if self.path == "/healthz":
            # "ok" continua true mesmo com a IA fora: quem lê a seção
            # "ai" é a vigia do Muse (alerta de WhatsApp do plano).
            payload = {"ok": True, "ai": dispatcher.ai_health()}
            self._respond(200, json.dumps(payload).encode("utf-8"))
        else:
            self._respond(404, b'{"ok": false}')

    def do_POST(self) -> None:  # noqa: N802
        org_id = PATH_TO_ORG.get(self.path.split("?")[0])
        if org_id is None:
            self._respond(404, b'{"ok": false}')
            return
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        result = dispatcher.handle(org_id, dict(self.headers.items()), body)
        self._respond(result.status, json.dumps(result.payload).encode("utf-8"))

    def _respond(self, status: int, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:  # silencia o log padrão
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
