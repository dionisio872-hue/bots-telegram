"""Regressão: notificação do comprovante do sinal NÃO pode duplicar.

Prova ao vivo de 25/12/2026 22:17: ao enviar a foto do comprovante na
etapa do sinal, o Jonathan recebeu DUAS mensagens idênticas com o texto
"[Los Hombres] Comprovante do sinal recebido pelo bot". Causa:
AlertDispatcher.dispatch mandava o texto do alerta como mensagem avulsa
(deliver_with_retries) E encaminhava a foto/documento com o MESMO texto
inteiro como legenda — duas entregas, mesmo conteúdo.

Correção: com mídia, a notificação sai UMA vez — a legenda do
encaminhamento carrega o texto completo; o texto avulso só entra como
reserva se o encaminhamento da mídia falhar (canal marcado False e
alerta crítico, nunca silencioso).
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

os.environ.setdefault("BOT_TOKEN_LH", "000000:testelocal")
os.environ.setdefault("BOT_TOKEN_JTM", "000000:testelocal")

from bots.alerts import (  # noqa: E402
    TIPO_SINAL_COMPROVANTE,
    AlertDispatcher,
    AlertOutbox,
)
from bots.state import ConversationStateStore  # noqa: E402

TEXTO = (
    "🔔 [Los Hombres] Comprovante do sinal recebido pelo bot\n"
    "Comprovante do sinal — Nuru Summa em Savassi — 30/12 09:00 — "
    "Cliente Teste — tel 31 98765-4321"
)


def _dispatcher(notify, media):
    outbox = AlertOutbox(ConversationStateStore(), "los_hombres")
    return AlertDispatcher(outbox, notify, media_fn=media)


class ComprovanteSemDuplicarTest(unittest.TestCase):
    def test_comprovante_gera_exatamente_uma_notificacao(self):
        notes: list[str] = []
        medias: list[tuple] = []

        def media_fn(file_id, kind, caption):
            medias.append((file_id, kind, caption))
            return True

        dispatcher = _dispatcher(notes.append, media_fn)
        alert = dispatcher.dispatch(
            tipo=TIPO_SINAL_COMPROVANTE,
            resumo="Comprovante do sinal — Nuru Summa em Savassi",
            texto=TEXTO,
            media=("file-123", "photo"),
        )
        # A notificação (o texto completo) chega UMA vez: na legenda
        # da foto encaminhada — e NENHUMA vez como mensagem avulsa.
        entregas = [n for n in notes if TEXTO in n] + [
            m for m in medias if TEXTO in (m[2] or "")
        ]
        self.assertEqual(len(entregas), 1, f"entregas ao Jonathan: {entregas}")
        self.assertEqual(notes, [], "texto avulso duplicou a notificação")
        self.assertEqual(len(medias), 1, "a foto do comprovante tem de ser encaminhada")
        self.assertEqual(medias[0][0], "file-123")
        self.assertEqual(medias[0][1], "photo")
        canais = alert["canais"]
        self.assertIs(canais["comprovante"], True)
        self.assertIs(canais["telegram"], True)
        self.assertFalse(alert["critico"])

    def test_falha_da_midia_cai_pro_texto_uma_vez(self):
        notes: list[str] = []

        def media_fn(file_id, kind, caption):
            raise RuntimeError("telegram fora do ar (fake)")

        dispatcher = _dispatcher(notes.append, media_fn)
        alert = dispatcher.dispatch(
            tipo=TIPO_SINAL_COMPROVANTE,
            resumo="Comprovante do sinal — Nuru Summa em Savassi",
            texto=TEXTO,
            media=("file-123", "photo"),
        )
        # Mídia falhou: o texto avulso é a reserva e sai UMA vez.
        self.assertEqual(notes, [TEXTO])
        canais = alert["canais"]
        self.assertIs(canais["comprovante"], False)
        self.assertIs(canais["telegram"], True)
        self.assertTrue(alert["critico"], "comprovante não entregue é crítico")

    def test_alerta_sem_midia_segue_texto_unico(self):
        notes: list[str] = []
        dispatcher = _dispatcher(notes.append, None)
        alert = dispatcher.dispatch(
            tipo="solicitacao",
            resumo="Solicitação qualquer",
            texto="alerta sem mídia",
        )
        self.assertEqual(notes, ["alerta sem mídia"])
        self.assertIs(alert["canais"]["telegram"], True)
        self.assertNotIn("comprovante", alert["canais"])


if __name__ == "__main__":
    unittest.main()
