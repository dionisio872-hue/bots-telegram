"""Testes das definições do Jonathan de 19/12/2026.

1. Preços dos bots sincronizados com o catálogo público oficial
   (GET /api/public/catalog, conferido ao vivo em 19/12/2026):
   HOT e Tântrica Casal estão no catálogo SEM preço publicado → o
   cartão exibe "Valor sob consulta" (tratamento oficial do site);
   Hidrotantra e Grupo às Cegas nem constam → campo omitido.
2. Política de cancelamento LH: menos de 8h de antecedência → sinal
   retido (FAQ informativa pré-handoff; cancelar de fato = handoff).
3. Estacionamento LH: rua dos dois estúdios; Savassi = Hotel Inn com
   desconto (FAQ determinística).
4. Reembolso JTM: resolvido direto na plataforma de pagamento (FAQ
   pré-handoff) com a notificação interna ao Jonathan mantida.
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

from bots.booking import technique_price, technique_price_display  # noqa: E402
from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.faq import route_faq  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.service import BotService  # noqa: E402

LH = ORGS["los_hombres"]
JTM = ORGS["jontattomasso"]


class FakeAI:
    def __init__(self):
        self.calls: list = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "RESPOSTA-DA-IA-FAKE"


class FakeAdapter:
    def fetch_events(self, start, end):
        return []

    def create_event(self, **kw):
        return {"id": "evt"}


# Snapshot do catálogo público oficial conferido ao vivo em 19/12/2026
# (price_cents → texto de exibição), já com o casamento de nomes
# catálogo → nome da técnica no bot (links JSON).
CATALOGO_PRECOS = {
    "Nuru Summa": "R$ 499,00",            # Massagem Nuru Summa 49900
    "Relaxante Sensual": "R$ 320,00",     # Relaxante Sensual 32000
    "Relaxante 4 Mãos": "R$ 650,00",      # Massagem 4 Mãos 65000
    "Ventosa — Micael": "R$ 250,00",      # Ventosaterapia com massagem 25000
    "Miofacial": "R$ 230,00",             # Massagem Miofascial - Micael 23000
    "Tantra Experience": "R$ 400,00",     # Tantra Experience 40000
    "Nuru Casal": "R$ 650,00",            # Nuru para Casais 65000
    "Tie and Teaser (BDSM)": "R$ 450,00",  # Tie and Teaser 45000
    "Blind Experience": "R$ 499,00",      # Blind Experience 49900
    "Podoloterapia": "R$ 449,00",         # Podoloterapia 44900
    "Burn": "R$ 399,00",                  # Massagem Burn 39900
    "Summa Experientia": "R$ 1.350,00",   # Summa Experientia 135000
    "Dos Deuses": "R$ 750,00",            # Massagem dos Deuses 75000
    "Quick Massage": "R$ 250,00",         # Quick Massagem 25000
    "Tantra Mútua": "R$ 499,00",          # Tantra Mútua 49900
}


class PrecosCatalogoTest(unittest.TestCase):
    def test_precos_batem_com_o_catalogo(self):
        for nome, esperado in CATALOGO_PRECOS.items():
            with self.subTest(tecnica=nome):
                self.assertEqual(technique_price(nome), esperado)
                self.assertEqual(technique_price_display(nome), esperado)

    def test_sem_preco_publicado_vira_sob_consulta(self):
        # No catálogo com price_cents vazio: sem preço na tabela de
        # dados, mas o cartão exibe o tratamento oficial do site.
        for nome in ("HOT", "Tântrica Casal"):
            with self.subTest(tecnica=nome):
                self.assertIsNone(technique_price(nome))
                self.assertEqual(technique_price_display(nome), "sob consulta")

    def test_fora_do_catalogo_omite_o_valor(self):
        # Nem constam do catálogo público: nenhum valor exibido.
        for nome in ("Hidrotantra", "Grupo às Cegas"):
            with self.subTest(tecnica=nome):
                self.assertIsNone(technique_price(nome))
                self.assertIsNone(technique_price_display(nome))


class CartaoSobConsultaTest(unittest.TestCase):
    """O cartão da técnica (via callbacks bk:) mostra 'Valor sob consulta'."""

    def setUp(self):
        cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake", agenda_ativa=True)
        self.svc = BotService(
            LH, cfg, ai=FakeAI(), calendar_adapter=FakeAdapter(),
            notify_fn=lambda t: None,
        )

    def _abre_cartao(self, chat: int, indice: int):
        self.svc.reply_full(chat, "quero agendar")
        self.svc.handle_callback(chat, "bk:u:savassi", "cq1")
        return self.svc.handle_callback(chat, f"bk:t:{indice}", "cq2")

    def test_cartao_hot_sob_consulta(self):
        out = self._abre_cartao(910, 10)  # HOT
        self.assertIn("Valor sob consulta", out.text)
        self.assertNotIn("R$", out.text)

    def test_cartao_tantrica_casal_sob_consulta(self):
        out = self._abre_cartao(911, 17)  # Tântrica Casal
        self.assertIn("Valor sob consulta", out.text)
        self.assertNotIn("R$", out.text)

    def test_cartao_com_preco_publicado(self):
        out = self._abre_cartao(912, 5)  # Nuru Summa
        self.assertIn("R$ 499,00", out.text)


class PoliticaCancelamentoTest(unittest.TestCase):
    def test_pergunta_sobre_a_politica_eh_faq(self):
        hit = route_faq(LH, "Qual a política de cancelamento?", "pre")
        self.assertIsNotNone(hit)
        self.assertIn("8 horas", hit.answer)
        self.assertIn("sinal fica retido", hit.answer)
        self.assertIn("https://wa.me/5531983244713", hit.answer)

    def test_pergunta_sobre_perder_o_sinal_eh_faq(self):
        hit = route_faq(LH, "Se eu cancelar perco o sinal?", "pre")
        self.assertIsNotNone(hit)
        self.assertIn("sinal fica retido", hit.answer)

    def test_cancelar_de_fato_continua_handoff(self):
        # A AÇÃO de cancelar não é FAQ: segue pro WhatsApp do estúdio.
        self.assertIsNone(route_faq(LH, "Quero cancelar minha reserva", "pre"))
        h = route_handoff(LH, "Quero cancelar minha reserva")
        self.assertIsNotNone(h)
        self.assertEqual(h.target_url, "https://wa.me/5531983244713")


class EstacionamentoTest(unittest.TestCase):
    def test_estacionamento_eh_faq(self):
        hit = route_faq(LH, "Tem estacionamento no local?", "post")
        self.assertIsNotNone(hit)
        self.assertIn("estacionamento na rua", hit.answer)
        self.assertIn("Hotel Inn", hit.answer)
        self.assertIn("desconto", hit.answer)

    def test_onde_estaciono_eh_faq(self):
        hit = route_faq(LH, "Onde estaciono meu carro?", "post")
        self.assertIsNotNone(hit)
        self.assertIn("Hotel Inn", hit.answer)


class ReembolsoJtmTest(unittest.TestCase):
    def test_reembolso_eh_faq_na_plataforma(self):
        hit = route_faq(JTM, "Quero meu reembolso", "pre")
        self.assertIsNotNone(hit)
        self.assertIn("plataforma", hit.answer)
        self.assertIn("e-mail da sua compra", hit.answer)
        self.assertIn("https://t.me/Jontattomasso_bot", hit.answer)

    def test_reembolso_mantem_notificacao_interna(self):
        hit = route_faq(JTM, "Quero meu reembolso", "pre")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.critical_category, "reembolso")

    def test_reembolso_notifica_o_jonathan_no_servico(self):
        notes: list[str] = []
        cfg = ServiceConfig(openai_api_key="<redacted>", openai_model="fake")
        svc = BotService(JTM, cfg, ai=FakeAI(), notify_fn=notes.append)
        out = svc.reply_full(920, "Quero meu reembolso")
        self.assertIn("plataforma", out.text)
        self.assertTrue(notes, "a notificação interna deveria ter disparado")
        self.assertIn("reembolso", notes[0].lower())

    def test_cancelar_assinatura_continua_handoff(self):
        # Só o reembolso mudou de caminho; cancelar assinatura segue
        # pro bot de vendas/suporte como antes.
        self.assertIsNone(route_faq(JTM, "Como cancelo minha assinatura?", "pre"))
        h = route_handoff(JTM, "Como cancelo minha assinatura?")
        self.assertIsNotNone(h)


if __name__ == "__main__":
    unittest.main()
