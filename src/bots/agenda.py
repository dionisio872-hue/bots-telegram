"""Módulo de agenda da Los Hombres.

Regra definida pelo Jonathan (17/12/2026):
- Um calendário COMUM a todas as organizações (sem calendário por unidade).
- A semana padrão define onde ele está por dia da semana:
  seg Savassi · ter Savassi/Betim · qua Betim · qui Savassi/Betim ·
  sex Savassi · sáb Savassi (domingo: sem atendimento definido).
- A unidade entra como PREFERÊNCIA ao sugerir datas — nunca como bloqueio
  e NUNCA como confirmação: este módulo só SUGERE; quem confirma é o
  estúdio/agendador.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

UNITS = ("Savassi", "Betim")

# weekday() do Python: seg=0 ... dom=6
WEEKLY_UNITS: dict[int, tuple[str, ...]] = {
    0: ("Savassi",),            # segunda
    1: ("Savassi", "Betim"),    # terça
    2: ("Betim",),              # quarta
    3: ("Savassi", "Betim"),    # quinta
    4: ("Savassi",),            # sexta
    5: ("Savassi",),            # sábado
    6: (),                      # domingo — sem atendimento definido
}


@dataclass
class CalendarEvent:
    """Evento mínimo do calendário comum (o que o adaptador precisa entregar)."""

    title: str
    start: datetime
    end: datetime
    location: str = ""


@dataclass
class DateSuggestion:
    day: date
    preferred_units: tuple[str, ...]  # unidades da semana padrão nesse dia
    matches_unit: bool                # a unidade pedida é preferencial nesse dia
    events: list[CalendarEvent] = field(default_factory=list)

    @property
    def busy_note(self) -> str:
        if not self.events:
            return "sem compromissos registrados na agenda comum"
        titles = ", ".join(e.title for e in self.events)
        return f"agenda já tem: {titles}"


def units_for_day(day: date) -> tuple[str, ...]:
    return WEEKLY_UNITS[day.weekday()]


def suggest_dates(
    events: list[CalendarEvent],
    unit: str,
    start: date | None = None,
    days_ahead: int = 14,
    limit: int = 5,
) -> list[DateSuggestion]:
    """Sugere datas para a unidade pedida, preferindo os dias da semana padrão.

    - Dias em que a unidade é EXCLUSIVA vêm primeiro (ex.: quarta = só Betim),
      depois os dias compartilhados (ter/qui = Savassi/Betim), em ordem
      cronológica dentro de cada grupo.
    - Dias de outra unidade vêm depois, marcados (matches_unit=False) —
      preferência, não bloqueio.
    - Domingos (sem unidade definida) ficam por último.
    - Eventos do calendário comum são anexados como contexto, sem bloquear.
    """
    if unit not in UNITS:
        raise ValueError(f"Unidade desconhecida: {unit!r} (esperado: {UNITS})")
    start = start or date.today()
    suggestions: list[DateSuggestion] = []
    for offset in range(days_ahead):
        day = start + timedelta(days=offset)
        day_events = [e for e in events if e.start.date() == day]
        preferred = units_for_day(day)
        suggestions.append(
            DateSuggestion(
                day=day,
                preferred_units=preferred,
                matches_unit=unit in preferred,
                events=day_events,
            )
        )

    def rank(s: DateSuggestion) -> tuple[int, date]:
        if s.preferred_units == (unit,):
            return (0, s.day)  # dia exclusivo da unidade (ex.: quarta = Betim)
        if s.matches_unit:
            return (1, s.day)  # dia compartilhado (ter/qui)
        if s.preferred_units:
            return (2, s.day)  # dia de outra unidade — preferência, não bloqueio
        return (3, s.day)  # domingo, sem atendimento definido

    suggestions.sort(key=rank)
    return suggestions[:limit]


def format_suggestions(suggestions: list[DateSuggestion], unit: str) -> str:
    """Texto curto (pt-BR) para o bot apresentar as sugestões, sem confirmar."""
    lines = [f"Para {unit}, as datas que combinam melhor com a agenda são (sugestão, a confirmação é do estúdio):"]
    for s in suggestions:
        marker = "★" if s.matches_unit else "·"
        units_txt = "/".join(s.preferred_units) if s.preferred_units else "sem atendimento definido"
        lines.append(f"{marker} {s.day.strftime('%a %d/%m')} — dia de {units_txt} ({s.busy_note})")
    return "\n".join(lines)


class GoogleCalendarAdapter:
    """Stub do adaptador real do Google Calendar (NÃO implementado na v1).

    Para produção:
    1. Autorizar o serviço na conta Google da agenda comum (dionisio872)
       via OAuth/service account, com a credencial guardada fora do código.
    2. Implementar fetch_events() lendo os eventos de TODOS os calendários
       visíveis da conta (a agenda é comum às organizações) e convertendo
       para CalendarEvent.
    3. A escrita (criar evento de reserva) NÃO entra neste adaptador na v1:
       o bot sugere e encaminha; a confirmação continua no agendador/estúdio.
    """

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        raise NotImplementedError(
            "Adaptador Google Calendar ainda é um stub — ver docstring da classe."
        )
