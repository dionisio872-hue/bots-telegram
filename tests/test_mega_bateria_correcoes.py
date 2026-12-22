"""Correções dos bugs da MEGA-BATERIA de 22/12/2026 (+ BUG 6, ao vivo).

Fonte: telegram-plano/mega-bateria-2026-12-22.md. Só os bugs
classificados como REAIS no relatório — as limitações aceitáveis
ficaram fora de propósito.

BUG 1 — a busca de idioma APLICAVA idioma errado em silêncio:
"Thi" casava por CONTÉM dentro de "marathi" (mr) e "Tail"/"tâil"
por PREFIXO de "tailandes" (th), e match único era aplicado
direto. Agora: direto só com match EXATO (força 3) ou fuzzy de
distância ≤1 com vencedor único; match fraco vira candidato no
teclado "você quis dizer…?" — e o fuzzy resgata "Thi"→th e
"Tail"→ta, o idioma CERTO. Os códigos de 2 letras saíram do índice
fuzzy (empatavam o vencedor: "Thi" × código "hi").

BUG 2 — alemão não detectava nas frases mais comuns: faltavam
stopwords básicas (was, kostet, sie, gibt, geöffnet...) e
"massage" dentro de compostos (Entspannungsmassage) não casava.
Stopwords entraram e o placar latino (_latin_scores) conta token
que termina num marcador longo do idioma quando o idioma já tem
marcador exato no texto.

BUG 3 — indonésio lido como malaio e o provisório errado
ENVENENAVA a conversa: id ganhou os marcadores coloquiais
(tiap, banget, nggak, kok, sih, dong, deh, biaya, apakah, ada,
halo), ms ganhou reforços (selamat, baharu, setiap, urut) e a
regra anti-envenenamento entrou: detecção por texto com margem
≤1 sobre o 2º colocado NÃO fixa o idioma provisório.

BUG 4 — reclamação "falar com o dono / isso é um absurdo" não
escalava na LH (fallback genérico, sem handoff, sem alerta).
Gatilhos novos em _LH_RECLAMACAO e o equivalente criado no JTM
(_JTM_RECLAMACAO, handoff crítico + alerta).

BUG 5 — "presço da ventosa?" não achava a técnica: o _norm não
colapsava espaços ("Ventosa — Micael" virava "ventosa   micael"
e o alias não batia) e faltava apelido curto pros tokens
distintivos. _norm colapsa; token ÚNICO no catálogo (≥4 letras,
fora da stoplist) vira apelido derivado: micael, blind, bdsm,
experientia, tradicional...

BUG 6 (ao vivo, 22/12 11:50) — "Hallo, wie viel kostet das VIP?"
era detectado como alemão mas caía no handoff genérico de VIP,
sem preço: a intenção de preço do JTM só existia em pt/en/es.
Gatilhos de preço de/fr/it/nl/pl entraram na FAQ faq_preco_planos
(pré-handoff); o template já existia nos 30 idiomas. Compra sem
preço ("quero assinar o vip") segue pro handoff/MadBot.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bots.config import ORGS  # noqa: E402
from bots.handoff import route_handoff  # noqa: E402
from bots.i18n import t  # noqa: E402
from bots.language import (  # noqa: E402
    detect_language,
    detect_language_confident,
    detect_language_margin,
    resolve_language,
    search_languages_fuzzy,
    search_languages_scored,
)
from bots.links import get_catalog  # noqa: E402
from test_contingencia import SwitchableAI  # noqa: E402
from test_correcao_20261222 import callbacks_of, has_selector, make_service  # noqa: E402

WA_LH = "wa.me/5531983244713"


def _busca(svc, chat, query):
    svc.handle_callback(chat, "lang:search", "cbq", 10)
    return svc.reply_full(chat, query)


# ---------------------------------------------------------------- BUG 1

class Bug1BuscaNaoAplicaErradoTest(unittest.TestCase):
    def setUp(self):
        self.jtm = make_service("jontattomasso", ai=SwitchableAI(failing=True))

    def test_forca_do_match_exposta(self):
        # O match que desviava era FRACO (contém/prefixo), não exato.
        self.assertEqual(search_languages_scored("Thi"), [("mr", 1)])
        self.assertEqual(search_languages_scored("Tail"), [("th", 2)])
        self.assertEqual(
            search_languages_scored("Hasa"), [("ms", 1), ("id", 1)]
        )
        self.assertEqual(search_languages_scored("polski"), [("pl", 3)])

    def test_thi_nao_aplica_marati(self):
        out = _busca(self.jtm, 301, "Thi")
        # Quem queria TAILANDÊS: o fuzzy (thai, distância 1, único)
        # resgata e aplica o idioma CERTO — nunca o marati do contém.
        self.assertEqual(self.jtm.saved_language(301), "th")
        self.assertNotEqual(self.jtm.saved_language(301), "mr")
        self.assertIn(t("lang_chosen", "th", name="ไทย"), out.text)

    def test_tail_nao_aplica_tailandes(self):
        for chat, query in ((302, "Tail"), (303, "tâil")):
            _busca(self.jtm, chat, query)
            # Quem queria TÂMIL recebe tâmil (fuzzy: tamil, d=1).
            self.assertEqual(self.jtm.saved_language(chat), "ta", query)
            self.assertNotEqual(self.jtm.saved_language(chat), "th", query)

    def test_hasa_nao_aplica_e_mostra_hauca_primeiro(self):
        out = _busca(self.jtm, 304, "Hasa")
        # Nada aplicado: os fracos ms/id (contém em "bahasa") não
        # mandam mais; o teclado traz o hauçá (fuzzy d=1) na frente.
        self.assertIsNone(self.jtm.saved_language(304))
        self.assertEqual(out.text, t("lang_search_did_you_mean", "pt-BR"))
        self.assertEqual(
            callbacks_of(out.reply_markup),
            ["lang:set:ha", "lang:set:ms", "lang:set:id", "lang:search"],
        )
        # E o toque no candidato certo resolve.
        self.jtm.handle_callback(304, "lang:set:ha", "cbq", 11)
        self.assertEqual(self.jtm.saved_language(304), "ha")

    def test_codigo_curto_fora_do_fuzzy(self):
        # O código "hi" empatava "Thi" (d=1 pros dois lados); fora
        # do índice fuzzy, o vencedor de "Thi" é único: th.
        self.assertEqual(search_languages_fuzzy("Thi"), [("th", 1)])
        self.assertEqual(search_languages_fuzzy("Tail"), [("ta", 1)])

    def test_casos_bons_continuam(self):
        # Exatos aplicam direto; "bahasa" segue no teclado ms/id.
        for chat, query, code in (
            (305, "polski", "pl"),
            (306, "Wnglish", "en"),
            (307, "portugues", "pt-BR"),
            (308, "한국어", "ko"),
        ):
            _busca(self.jtm, chat, query)
            self.assertEqual(self.jtm.saved_language(chat), code, query)
        out = _busca(self.jtm, 309, "bahasa")
        self.assertIsNone(self.jtm.saved_language(309))
        self.assertEqual(out.text, t("lang_search_choose", "pt-BR"))
        self.assertEqual(
            callbacks_of(out.reply_markup), ["lang:set:ms", "lang:set:id"]
        )


# ---------------------------------------------------------------- BUG 2

class Bug2AlemaoDetectaTest(unittest.TestCase):
    FRASES = (
        "Guten Tag, haben Sie samstags geöffnet?",
        "Hallo, was kostet eine Entspannungsmassage?",
        "Hallo! Gibt es jede Woche neue Videos?",
        "Hallo, was kostet die VIP-Mitgliedschaft?",
    )

    def test_as_4_frases_da_bateria_detectam_de(self):
        for frase in self.FRASES:
            self.assertEqual(detect_language_confident(frase), "de", frase)
            # Com o app em português (language_code="pt"), a fala manda.
            self.assertEqual(resolve_language(frase, "pt", None), "de", frase)

    def test_composto_conta_com_outro_marcador(self):
        # "massage" dentro do composto só pontua porque "was/kostet"
        # já indicaram alemão — a frase detecta de ponta a ponta.
        self.assertEqual(
            detect_language("Hallo, was kostet eine Entspannungsmassage?"), "de"
        )

    def test_holandes_de_verdade_continua_nl(self):
        # Guarda anti-colisão: "was" entrou no de, mas o holandês
        # real (wat/hoeveel/kost/een) segue vencendo.
        for frase in (
            "Hoeveel kost een massage?",
            "Ik wil een massage boeken in Savassi",
            "Hallo! Wat is de VIP? Welke content zit er in de groep?",
        ):
            self.assertEqual(detect_language(frase), "nl", frase)
        self.assertEqual(
            detect_language_confident("Hoeveel kost een massage?"), "nl"
        )


# ---------------------------------------------------------------- BUG 3

class Bug3IndonesioNaoViraMalaioTest(unittest.TestCase):
    ID_1 = "Halo! Apakah ada video baru tiap minggu?"
    ID_2 = "Halo, berapa biaya langganan VIP?"
    MS_CLARO = "Halo! Apakah waktu operasi anda?"
    MS_APERTADO = "Hai, berapa harga urut santai?"

    def test_frases_id_detectam_id_com_margem(self):
        for frase in (self.ID_1, self.ID_2):
            self.assertEqual(detect_language_confident(frase), "id", frase)
            self.assertGreater(detect_language_margin(frase), 1, frase)

    def test_conversa_id_nao_envenena(self):
        svc = make_service("jontattomasso", ai=SwitchableAI(failing=True))
        out = svc.reply_full(401, self.ID_1, language_code="pt")
        self.assertTrue(has_selector(out.reply_markup))
        # Provisório ID (o certo) — antes era ms que ficava fixo.
        self.assertEqual(svc.saved_language(401), "id")
        svc.reply_full(401, self.ID_2, language_code="pt")
        self.assertEqual(svc.saved_language(401), "id")

    def test_margem_fina_nao_fixa_provisorio(self):
        # ms vence por 1 marcador só (harga+urut × berapa): responde
        # em ms COM seletor, mas NÃO salva — a próxima mensagem do
        # usuário ainda pode corrigir o rumo.
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True))
        out = svc.reply_full(402, self.MS_APERTADO, language_code="pt")
        self.assertTrue(has_selector(out.reply_markup))
        self.assertIsNone(svc.saved_language(402))
        self.assertEqual(detect_language_margin(self.MS_APERTADO), 1)

    def test_ms_claro_continua_fixando_provisorio(self):
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True))
        svc.reply_full(403, self.MS_CLARO, language_code="pt")
        self.assertEqual(svc.saved_language(403), "ms")
        self.assertGreater(detect_language_margin(self.MS_CLARO), 1)


# ---------------------------------------------------------------- BUG 4

class Bug4ReclamacaoEscalaTest(unittest.TestCase):
    FRASE = "quero falar com o dono, isso aqui é um absurdo"

    def test_lh_handoff_critico_com_alerta(self):
        h = route_handoff(ORGS["los_hombres"], self.FRASE)
        self.assertIsNotNone(h)
        self.assertTrue(h.critical)
        self.assertEqual(h.category, "reclamacao")

    def test_lh_resposta_encaminha_e_alerta(self):
        notes: list[str] = []
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True), notes=notes)
        out = svc.reply_full(501, self.FRASE)
        self.assertIn(WA_LH, out.text)
        self.assertEqual(len(notes), 1)
        self.assertIn("Reclamação", notes[0])

    def test_lh_variacoes(self):
        for frase in (
            "quero falar com o responsável",
            "que vergonha esse atendimento",
            "isso é uma vergonha",
            "quero reclamar do atendimento",  # já existia — regressão
        ):
            h = route_handoff(ORGS["los_hombres"], frase)
            self.assertIsNotNone(h, frase)
            self.assertTrue(h.critical, frase)
            self.assertEqual(h.category, "reclamacao", frase)

    def test_jtm_equivalente_critico_com_alerta(self):
        h = route_handoff(ORGS["jontattomasso"], self.FRASE)
        self.assertIsNotNone(h)
        self.assertTrue(h.critical)
        self.assertEqual(h.category, "reclamacao")
        notes: list[str] = []
        svc = make_service("jontattomasso", ai=SwitchableAI(failing=True), notes=notes)
        out = svc.reply_full(502, self.FRASE)
        self.assertIn("Jontattomasso_bot", out.text)
        self.assertEqual(len(notes), 1)
        self.assertIn("Reclamação", notes[0])


# ---------------------------------------------------------------- BUG 5

class Bug5ApelidoTecnicaTest(unittest.TestCase):
    def test_ventosa_e_micael_acham(self):
        catalog = get_catalog()
        for query in ("ventosa", "micael", "Ventosa — Micael", "ventosa micael"):
            tech = catalog.find_technique(query)
            self.assertIsNotNone(tech, query)
            self.assertEqual(tech.name, "Ventosa — Micael", query)

    def test_tokens_unicos_derivados_um_a_um(self):
        catalog = get_catalog()
        esperados = {
            "blind": "Blind Experience",
            "bdsm": "Tie and Teaser (BDSM)",
            "tie and teaser": "Tie and Teaser (BDSM)",
            "teaser": "Tie and Teaser (BDSM)",
            "experientia": "Summa Experientia",
            "tradicional": "Relaxante Tradicional",
            "casais": "Relaxante para Casais",
            "sensual": "Relaxante Sensual",
            "deuses": "Dos Deuses",
            "mutua": "Tantra Mútua",
            "tantrica": "Tântrica Casal",
            "maos": "Relaxante 4 Mãos",
        }
        for query, nome in esperados.items():
            tech = catalog.find_technique(query)
            self.assertIsNotNone(tech, query)
            self.assertEqual(tech.name, nome, query)

    def test_token_compartilhado_nao_vira_apelido(self):
        catalog = get_catalog()
        # "summa" está em DUAS técnicas: não pode chutar uma delas.
        # "grupo"/"massage" são genéricos demais (stoplist).
        self.assertIsNone(catalog.find_technique("grupo"))
        self.assertIsNone(catalog.find_technique("massage"))

    def test_presco_da_ventosa_retorna_250(self):
        svc = make_service("los_hombres", ai=SwitchableAI(failing=True))
        out = svc.reply_full(601, "presço da ventosa?")
        self.assertIn("Ventosa — Micael", out.text)
        self.assertIn("R$ 250", out.text)


# ---------------------------------------------------------------- BUG 6

class Bug6PrecoMultilingueJtmTest(unittest.TestCase):
    def setUp(self):
        self.jtm = make_service("jontattomasso", ai=SwitchableAI(failing=True))

    def test_frase_alema_exata_do_ao_vivo(self):
        # Produção, 22/12 11:50: detectava de mas caía no handoff
        # genérico de VIP, sem preço e com frase mista de/pt.
        out = self.jtm.reply_full(
            701, "Hallo, wie viel kostet das VIP?", language_code="pt"
        )
        self.assertIn("Die VIP-Pläne sind", out.text)  # template em alemão
        self.assertIn("$29.90", out.text)  # planos presentes
        self.assertIn("R$ 59,90", out.text)
        self.assertNotIn("Darum kümmert sich", out.text)  # sem handoff

    def test_outros_idiomas_europeus(self):
        # Abertura fixa do template faq_preco_jtm em cada idioma.
        casos = {
            "Combien coûte le VIP ?": "Les offres VIP sont",
            "Quanto costa il VIP?": "I piani VIP sono",
            "Hoeveel kost de VIP?": "De VIP-abonnementen zijn",
            "Ile kosztuje VIP?": "Plany VIP to",
        }
        for i, (frase, abertura) in enumerate(casos.items()):
            out = self.jtm.reply_full(710 + i, frase, language_code="pt")
            self.assertIn(abertura, out.text, frase)
            self.assertIn("$29.90", out.text, frase)

    def test_compra_sem_preco_continua_handoff(self):
        # Intenção de compra (sem pergunta de preço) NÃO é FAQ de
        # preço: segue pro MadBot, como sempre foi.
        out = self.jtm.reply_full(720, "quero assinar o vip")
        self.assertIn("Jontattomasso_bot", out.text)
        self.assertNotIn("Os planos do VIP são", out.text)
        out = self.jtm.reply_full(721, "Ich möchte das VIP abonnieren")
        self.assertIn("Jontattomasso_bot", out.text)
        self.assertNotIn("Die VIP-Pläne sind", out.text)


if __name__ == "__main__":
    unittest.main()
