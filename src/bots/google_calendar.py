"""Adaptador Google Calendar via Service Account (Fase C — INATIVO por padrão).

Desenho (Parte 4 do plano de aprimoramento):
- Autenticação por Service Account: JWT RS256 assinado com a chave do
  arquivo JSON (biblioteca `cryptography`) trocado por access token em
  oauth2.googleapis.com — sem OAuth de usuário, ideal para servidor.
- A credencial NUNCA vai para o código/repo: o JSON é Secret File no
  Render e o caminho chega por GOOGLE_SA_FILE. Os calendários (os 5 da
  conta dionisio872, compartilhados com o e-mail da service account)
  chegam por GOOGLE_CALENDAR_IDS (IDs separados por vírgula).
- Leitura com cache curto (60s); escrita cria o evento SOLICITAÇÃO.
- Fallback gracioso: sem GOOGLE_SA_FILE, sem os IDs ou sem a biblioteca
  `cryptography`, from_env() devolve None e a agenda segue como hoje
  (sugestão por semana padrão, sem leitura real e sem reserva).
"""
from __future__ import annotations

import base64
import json
import logging
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

from .agenda import TZ, CalendarEvent

log = logging.getLogger(__name__)

TOKEN_URL = "https://oauth2.googleapis.com/token"
API_BASE = "https://www.googleapis.com/calendar/v3"
SCOPE = "https://www.googleapis.com/auth/calendar"
HttpFn = Callable[[str, dict | None, dict], dict]  # (url, data_form, headers) -> json


class CalendarUnavailable(Exception):
    """Agenda real indisponível (credencial, rede ou biblioteca ausente)."""


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _default_http(url: str, data: dict | None, headers: dict) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if body else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (endpoints fixos do Google)
        return json.loads(resp.read().decode("utf-8"))


def _cryptography_signer(private_key_pem: str) -> Callable[[bytes], bytes]:
    """Assinatura RS256 via biblioteca cryptography (import tardio)."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding

    key = serialization.load_pem_private_key(private_key_pem.encode("utf-8"), password=None)

    def sign(message: bytes) -> bytes:
        return key.sign(message, padding.PKCS1v15(), hashes.SHA256())

    return sign


class ServiceAccountAuth:
    """Troca o JWT da service account por access token (com cache)."""

    def __init__(self, sa_data: dict, signer: Callable[[bytes], bytes] | None = None, http: HttpFn | None = None):
        self._email = sa_data.get("client_email", "")
        self._signer = signer or _cryptography_signer(sa_data.get("private_key", ""))
        self._http = http or _default_http
        self._token = ""
        self._expires_at = 0.0

    def build_jwt(self, now: int | None = None) -> str:
        now = int(now if now is not None else time.time())
        header = {"alg": "RS256", "typ": "JWT"}
        claims = {
            "iss": self._email,
            "scope": SCOPE,
            "aud": TOKEN_URL,
            "iat": now,
            "exp": now + 3600,
        }
        signing_input = (
            _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
            + "."
            + _b64url(json.dumps(claims, separators=(",", ":")).encode("utf-8"))
        )
        signature = self._signer(signing_input.encode("ascii"))
        return f"{signing_input}.{_b64url(signature)}"

    def access_token(self) -> str:
        if self._token and time.time() < self._expires_at - 60:
            return self._token
        try:
            data = self._http(
                TOKEN_URL,
                {"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": self.build_jwt()},
                {"Content-Type": "application/x-www-form-urlencoded"},
            )
        except Exception as exc:  # noqa: BLE001
            raise CalendarUnavailable(f"Falha ao obter token do Google: {exc}") from exc
        self._token = data.get("access_token", "")
        if not self._token:
            raise CalendarUnavailable("Google não devolveu access_token para a service account.")
        self._expires_at = time.time() + int(data.get("expires_in", 3600))
        return self._token


def _parse_dt(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TZ)
    return dt.astimezone(TZ)


def event_from_google(item: dict) -> CalendarEvent | None:
    """Converte um evento da API para CalendarEvent (None se cancelado)."""
    if item.get("status") == "cancelled":
        return None
    start_raw = (item.get("start") or {})
    end_raw = (item.get("end") or {})
    try:
        if "dateTime" in start_raw:
            start = _parse_dt(start_raw["dateTime"])
            end = _parse_dt(end_raw.get("dateTime", start_raw["dateTime"]))
        elif "date" in start_raw:  # evento de dia inteiro bloqueia o dia
            day = datetime.fromisoformat(start_raw["date"]).replace(tzinfo=TZ)
            start = day
            end = day + timedelta(days=1)
        else:
            return None
    except ValueError:
        return None
    return CalendarEvent(
        title=item.get("summary", "(sem título)"),
        start=start,
        end=end,
        location=item.get("location", ""),
    )


class GoogleCalendarAdapter:
    """Lê os calendários compartilhados e cria o evento SOLICITAÇÃO."""

    def __init__(self, auth: ServiceAccountAuth, calendar_ids: list[str], http: HttpFn | None = None):
        self._auth = auth
        self._calendar_ids = [c.strip() for c in calendar_ids if c.strip()]
        self._http = http or _default_http
        self._cache: tuple[float, datetime, datetime, list[CalendarEvent]] | None = None

    @classmethod
    def from_env(cls, sa_file: str = "", calendar_ids: str = "") -> "GoogleCalendarAdapter | None":
        """Monta o adaptador a partir da configuração; None = agenda real desligada."""
        if not sa_file or not calendar_ids:
            return None
        path = Path(sa_file)
        if not path.exists():
            log.warning("GOOGLE_SA_FILE definido mas o arquivo não existe: %s", sa_file)
            return None
        try:
            sa_data = json.loads(path.read_text(encoding="utf-8"))
            auth = ServiceAccountAuth(sa_data)
        except Exception:  # noqa: BLE001 — sem cryptography/JSON válido, segue sem agenda real
            log.exception("Falha ao preparar a service account; agenda real desligada")
            return None
        ids = [c for c in calendar_ids.split(",") if c.strip()]
        if not ids:
            return None
        log.info("Google Calendar ativo para %d calendário(s)", len(ids))
        return cls(auth, ids)

    # ---------- leitura ----------

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        if self._cache:
            cached_at, c_start, c_end, events = self._cache
            if c_start == start and c_end == end and time.time() - cached_at < 60:
                return events
        token = self._auth.access_token()
        events: list[CalendarEvent] = []
        failures = 0
        for cal_id in self._calendar_ids:
            params = urllib.parse.urlencode(
                {
                    "timeMin": start.astimezone(TZ).isoformat(),
                    "timeMax": end.astimezone(TZ).isoformat(),
                    "singleEvents": "true",
                    "orderBy": "startTime",
                    "maxResults": "250",
                }
            )
            url = f"{API_BASE}/calendars/{urllib.parse.quote(cal_id, safe='')}/events?{params}"
            try:
                data = self._http(url, None, {"Authorization": f"Bearer {token}"})
            except Exception as exc:  # noqa: BLE001 — um calendário fora não derruba os demais
                failures += 1
                log.warning(
                    "Falha ao ler o calendário %s (%s); seguindo com os demais",
                    cal_id, exc,
                )
                continue
            for item in data.get("items", []):
                event = event_from_google(item)
                if event is not None:
                    events.append(event)
        if self._calendar_ids and failures == len(self._calendar_ids):
            raise CalendarUnavailable(
                f"Todos os {failures} calendário(s) falharam na leitura."
            )
        events.sort(key=lambda e: e.start)
        self._cache = (time.time(), start, end, events)
        return events

    # ---------- escrita ----------

    def create_event(
        self,
        *,
        title: str,
        start: datetime,
        end: datetime,
        location: str = "",
        description: str = "",
        calendar_id: str = "",
    ) -> dict:
        token = self._auth.access_token()
        cal_id = calendar_id or self._calendar_ids[0]
        payload = {
            "summary": title,
            "location": location,
            "description": description,
            "start": {"dateTime": start.astimezone(TZ).isoformat(), "timeZone": "America/Sao_Paulo"},
            "end": {"dateTime": end.astimezone(TZ).isoformat(), "timeZone": "America/Sao_Paulo"},
        }
        url = f"{API_BASE}/calendars/{urllib.parse.quote(cal_id, safe='')}/events"
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (endpoint fixo do Google)
            created = json.loads(resp.read().decode("utf-8"))
        self._cache = None  # a agenda mudou: invalida a leitura cacheada
        return created

    def get_event(self, event_id: str, calendar_id: str = "") -> dict:
        """Leitura de volta (método 1 da estratégia de 5 métodos,
        25/12/2026): relê o evento recém-criado pelo id. Sem esta
        confirmação, a criação NÃO conta como entregue — quem chama
        registra o canal calendário como falho no alerta."""
        if not event_id:
            raise CalendarUnavailable("Leitura de volta sem event_id.")
        token = self._auth.access_token()
        cal_id = calendar_id or self._calendar_ids[0]
        url = (
            f"{API_BASE}/calendars/{urllib.parse.quote(cal_id, safe='')}"
            f"/events/{urllib.parse.quote(event_id, safe='')}"
        )
        data = self._http(url, None, {"Authorization": f"Bearer {token}"})
        if not data or data.get("status") == "cancelled":
            raise CalendarUnavailable(f"Evento {event_id} não confirmado na leitura de volta.")
        return data
