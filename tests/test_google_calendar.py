"""Testes do adaptador Google Calendar (Fase C) — sem rede, sem cryptography.

O JWT é assinado por um signer falso injetado; o HTTP é falso. Sem as
variáveis de ambiente, o adaptador simplesmente não existe (None) e o
serviço segue com a agenda desligada.
"""
from __future__ import annotations

import base64
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "src"))

from bots.agenda import TZ  # noqa: E402
from bots.google_calendar import GoogleCalendarAdapter, ServiceAccountAuth, event_from_google  # noqa: E402

SA_DATA = {
    "client_email": "bots@projeto-teste.iam.gserviceaccount.com",
    "private_key": "-----BEGIN PRIVATE KEY-----\nfalso\n-----END PRIVATE KEY-----\n",
    "token_uri": "https://oauth2.googleapis.com/token",
}


def _decode(segment: str) -> dict:
    segment += "=" * (-len(segment) % 4)
    return json.loads(base64.urlsafe_b64decode(segment))


class JwtTest(unittest.TestCase):
    def setUp(self):
        self.http_calls: list = []

        def fake_http(url, data, headers):
            self.http_calls.append((url, data))
            return {"access_token": "token-falso", "expires_in": 3600}

        self.auth = ServiceAccountAuth(SA_DATA, signer=lambda msg: b"assinatura", http=fake_http)

    def test_jwt_claims(self):
        jwt = self.auth.build_jwt(now=1_700_000_000)
        header, payload, _sig = jwt.split(".")
        self.assertEqual(_decode(header)["alg"], "RS256")
        claims = _decode(payload)
        self.assertEqual(claims["iss"], SA_DATA["client_email"])
        self.assertIn("calendar", claims["scope"])
        self.assertEqual(claims["exp"] - claims["iat"], 3600)

    def test_access_token_com_cache(self):
        self.assertEqual(self.auth.access_token(), "token-falso")
        self.assertEqual(self.auth.access_token(), "token-falso")
        self.assertEqual(len(self.http_calls), 1)


class EventFromGoogleTest(unittest.TestCase):
    def test_evento_com_hora(self):
        ev = event_from_google(
            {
                "summary": "Massagem",
                "start": {"dateTime": "2026-12-21T10:00:00-03:00"},
                "end": {"dateTime": "2026-12-21T11:00:00-03:00"},
                "location": "Savassi",
            }
        )
        self.assertIsNotNone(ev)
        self.assertEqual(ev.start.hour, 10)
        self.assertEqual(ev.start.tzinfo, TZ)
        self.assertEqual(ev.location, "Savassi")

    def test_evento_cancelado_ignorado(self):
        self.assertIsNone(event_from_google({"status": "cancelled", "start": {"date": "2026-12-21"}}))

    def test_evento_dia_inteiro_bloqueia_o_dia(self):
        ev = event_from_google({"summary": "Folga", "start": {"date": "2026-12-21"}, "end": {"date": "2026-12-22"}})
        self.assertIsNotNone(ev)
        self.assertEqual(ev.end - ev.start, timedelta(days=1))


class AdapterTest(unittest.TestCase):
    def test_from_env_sem_config_eh_none(self):
        self.assertIsNone(GoogleCalendarAdapter.from_env("", ""))
        self.assertIsNone(GoogleCalendarAdapter.from_env("/arquivo/que/nao/existe.json", "cal1"))
        self.assertIsNone(GoogleCalendarAdapter.from_env("", "cal1"))

    def test_fetch_junta_calendarios_ordenado(self):
        auth = ServiceAccountAuth(
            SA_DATA, signer=lambda msg: b"s", http=lambda u, d, h: {"access_token": "t", "expires_in": 3600}
        )

        def fake_http(url, data, headers):
            if "calA" in url:
                return {"items": [{"summary": "B", "start": {"dateTime": "2026-12-21T14:00:00-03:00"}, "end": {"dateTime": "2026-12-21T15:00:00-03:00"}}]}
            return {"items": [{"summary": "A", "start": {"dateTime": "2026-12-21T09:00:00-03:00"}, "end": {"dateTime": "2026-12-21T10:00:00-03:00"}}]}

        adapter = GoogleCalendarAdapter(auth, ["calA", "calB"], http=fake_http)
        start = datetime(2026, 12, 21, 0, 0, tzinfo=TZ)
        events = adapter.fetch_events(start, start + timedelta(days=1))
        self.assertEqual([e.title for e in events], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
