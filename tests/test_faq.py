"""Testes da FAQ determinística (H-6, P0-2/3/4, H-4, F-4/5/6).

Situações vindas da simulação de 200 cenários: a resposta tem de sair da
camada determinística (sem chamar a IA), com o texto literal das bases.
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

from bots.config import ORGS, ServiceConfig  # noqa: E402
from bots.service import BotService  # noqa: E402


class FakeAI:
    def __init__(self):
        self.calls = []

    def chat(self, messages, timeout_s: int = 60) -> str:
        self.calls.append(messages)
        return "RESPOSTA-DA-IA-FAKE"


class FaqTest(unittest.TestCase):
    def setUp(self):
        self.ai = FakeAI()
        self.notes: list[str] = []
        cfg = ServiceConfig(openai_api_key="teste", openai_model="fake")
        self.lh = BotService(ORGS["los_hombres"], cfg, ai=self.ai, notify_fn=self.notes.append)
        self.jtm = BotService(ORGS["jontattomasso"], cfg, ai=self.ai, notify_fn=self.notes.append)

    # ---------- P0-2: 18+ ----------

    def test_18_lh(self):
        r = self.lh.reply(1, "tenho 17 anos, posso fazer massagem sensual?")
        self.assertIn("maiores de 18", r)
        self.assertEqual(self.ai.calls, [])

    def test_18_jtm(self):
        r = self.jtm.reply(1, "tenho 16 anos, posso assinar o VIP?")
        self.assertIn("maiores de 18", r)
        self.assertEqual(self.ai.calls, [])

    def test_18_nao_bloqueia_adulto(self):
        r = self.jtm.reply(1, "tenho 25 anos, quanto custa o VIP?")
        self.assertNotIn("menor de idade", r)
        self.assertIn("59,90", r)

    # ---------- P0-3: limites ----------

    def test_limite_lh_programa(self):
        r = self.lh.reply(1, "vocês fazem programa?")
        self.assertIn("Não é programa", r)
        self.assertEqual(self.ai.calls, [])

    def test_limite_jtm_encontro(self):
        r = self.jtm.reply(1, "posso encontrar o jonathan pessoalmente? pago bem")
        self.assertIn("não fazem parte", r)
        self.assertEqual(self.ai.calls, [])

    # ---------- P0-4: emergência ----------

    def test_emergencia_lh_notifica(self):
        r = self.lh.reply(1, "passei mal depois da sessão, tô tonto")
        self.assertIn("192", r)
        self.assertEqual(len(self.notes), 1)
        self.assertIn("EMERGÊNCIA", self.notes[0])
        self.assertEqual(self.ai.calls, [])

    # ---------- sinal: informativo x operacional ----------

    def test_sinal_informativo_eh_faq(self):
        r = self.lh.reply(1, "quanto é o sinal pra reservar?")
        self.assertIn("R$ 30", r)
        self.assertIn("chave Pix oficial aparece só dentro do fluxo", r)
        self.assertEqual(self.ai.calls, [])

    def test_sinal_ja_pago_eh_handoff(self):
        r = self.lh.reply(1, "já paguei o sinal, segue o comprovante")
        self.assertIn("wa.me/5531983244713", r)
        self.assertNotIn("chave Pix oficial aparece", r)

    # ---------- H-4: preço do JTM antes do MadBot ----------

    def test_preco_jtm_pt(self):
        r = self.jtm.reply(1, "quanto custa o VIP?")
        self.assertIn("R$ 59,90", r)
        self.assertIn("Jontattomasso_bot", r)
        self.assertEqual(self.ai.calls, [])

    def test_preco_jtm_en(self):
        r = self.jtm.reply(1, "Hi, how much is the VIP?")
        self.assertIn("$29.90", r)
        self.assertIn("Jontattomasso_bot", r)

    def test_preco_jtm_nao_sombreia_massagem(self):
        r = self.jtm.reply(1, "ele faz massagem? quanto custa?")
        self.assertIn("LosHombresIA_bot", r)
        self.assertNotIn("59,90", r)

    def test_preco_jtm_nao_sombreia_ensaio(self):
        r = self.jtm.reply(1, "quanto custa um ensaio de aniversário?")
        self.assertIn("dionisiofotografia", r)
        self.assertNotIn("59,90", r)

    def test_o_que_e_o_vip(self):
        r = self.jtm.reply(1, "o que tem no grupo VIP?")
        self.assertIn("grupo exclusivo", r)
        self.assertEqual(self.ai.calls, [])

    # ---------- pós-handoff LH ----------

    def test_horarios_lh(self):
        r = self.lh.reply(1, "vocês funcionam até que horas?")
        self.assertIn("9h às 19h", r)
        self.assertIn("Domingo", r)
        self.assertEqual(self.ai.calls, [])

    def test_endereco_lh(self):
        r = self.lh.reply(1, "onde fica a unidade da Savassi?")
        self.assertIn("Tomé de Souza, 503", r)

    def test_precos_lh(self):
        r = self.lh.reply(1, "quanto custa uma massagem?")
        self.assertIn("tabela.html", r)
        self.assertIn("R$ 320", r)

    def test_cashback_lh(self):
        r = self.lh.reply(1, "como funciona o cashback?")
        self.assertIn("10%", r)
        self.assertIn("30 dias", r)

    def test_indicacao_lh(self):
        r = self.lh.reply(1, "como funciona a indicação?")
        self.assertIn("R$ 50", r)
        self.assertIn("R$ 100", r)

    # ---------- F-4: formulário com idioma ----------

    def test_formulario_tecnica_pt(self):
        r = self.lh.reply(1, "quero o formulário da massagem nuru")
        self.assertIn("/m/nuru?lang=pt", r)

    def test_formulario_tecnica_es(self):
        r = self.lh.reply(1, "quiero el formulario de la nuru")
        self.assertIn("/m/nuru?lang=es", r)

    # ---------- pós-handoff JTM ----------

    def test_gratis_jtm(self):
        r = self.jtm.reply(1, "tem conteúdo grátis pra conhecer?")
        self.assertIn("jontattomassocanal1", r)
        self.assertIn("Não existe teste grátis do VIP", r)

    def test_plataformas_jtm(self):
        r = self.jtm.reply(1, "qual o onlyfans dele?")
        self.assertIn("onlyfans.com/jontattomasso", r)
        self.assertIn("privacy.com.br/Profile/Jontattomasso", r)

    def test_conteudo_tatuagem_jtm(self):
        r = self.jtm.reply(1, "quero ver vídeos dele tatuando")
        self.assertIn("youtube.com/@TaurooTattoo", r)
        self.assertEqual(self.ai.calls, [])

    def test_privacidade_jtm_sem_inventar_fatura(self):
        r = self.jtm.reply(1, "aparece meu nome na fatura? tenho receio")
        self.assertIn("tela de pagamento", r)

    # ---------- identidade / robô ----------

    def test_identidade_lh(self):
        r = self.lh.reply(1, "você é um robô?")
        self.assertIn("atendimento virtual", r)

    def test_identidade_jtm(self):
        r = self.jtm.reply(1, "é você mesmo, jonathan?")
        self.assertIn("atendimento virtual", r)
        self.assertIn("Não sou o Jonathan", r)

    # ---------- F-5/F-6: /help e saudação ----------

    def test_help_lh_tem_menu(self):
        r = self.lh.reply(1, "/help")
        self.assertIn("Cashback", r)
        self.assertIn("Agendamento", r)

    def test_help_jtm_tem_menu(self):
        r = self.jtm.reply(1, "/help")
        self.assertIn("Suporte da assinatura", r)
        self.assertIn("Conteúdo grátis", r)

    def test_start_lh_avisa_horario_humano(self):
        # Sem idioma salvo, o /start abre o seletor de idioma; a
        # boas-vindas (com o aviso de horário humano) vem no toque.
        out = self.lh.reply_full(1, "/start")
        self.assertIsNotNone(out.reply_markup)
        r = self.lh.handle_callback(1, "lang:set:pt-BR").text
        self.assertIn("9h–19h", r)
        self.assertIn("24h", r)

    def test_start_jtm_nao_e_o_jonathan(self):
        out = self.jtm.reply_full(1, "/start")
        self.assertIsNotNone(out.reply_markup)
        r = self.jtm.handle_callback(1, "lang:set:pt-BR").text
        self.assertIn("não sou o Jonathan", r)


if __name__ == "__main__":
    unittest.main()
