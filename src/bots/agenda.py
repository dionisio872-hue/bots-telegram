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
from datetime import date, datetime, time, timedelta, timezone

try:
    from zoneinfo import ZoneInfo

    TZ = ZoneInfo("America/Sao_Paulo")
except Exception:  # noqa: BLE001 — sem tzdata, America/Sao_Paulo é UTC-3 fixo (sem horário de verão desde 2019)
    TZ = timezone(timedelta(hours=-3), name="America/Sao_Paulo")


def now_sp() -> datetime:
    """Agora em America/Sao_Paulo (o servidor do Render roda em UTC)."""
    return datetime.now(TZ)


def today_sp() -> date:
    return now_sp().date()


UNITS = ("Savassi", "Betim")

# Horário de funcionamento confirmado: seg–sex 9h–19h, sáb 9h–15h, dom fechado.
# weekday() do Python: seg=0 ... dom=6. Valor: (abre, fecha) em horas ou None.
OPENING_HOURS: dict[int, tuple[int, int] | None] = {
    0: (9, 19),
    1: (9, 19),
    2: (9, 19),
    3: (9, 19),
    4: (9, 19),
    5: (9, 15),
    6: None,
}
DEFAULT_BUFFER_MIN = 15
SLOT_STEP_MIN = 30

# Feriados nacionais — regra do Jonathan de 25/12/2026: domingo e
# feriado NÃO agenda (nenhuma frente). Fixos por (mês, dia) + móveis
# com data explícita (Carnaval, Sexta-feira Santa, Corpus Christi).
# Conferir/atualizar a lista móvel a cada ano.
_FIXED_HOLIDAYS: frozenset[tuple[int, int]] = frozenset({
    (1, 1),    # Confraternização Universal
    (4, 21),   # Tiradentes
    (5, 1),    # Dia do Trabalho
    (9, 7),    # Independência
    (10, 12),  # Nossa Senhora Aparecida
    (11, 2),   # Finados
    (11, 15),  # Proclamação da República
    (11, 20),  # Consciência Negra
    (12, 25),  # Natal
})
_MOVABLE_HOLIDAYS: frozenset[date] = frozenset({
    # 2026: Carnaval 16–17/02, Sexta-feira Santa 03/04, Corpus Christi 04/06
    date(2026, 2, 16), date(2026, 2, 17), date(2026, 4, 3), date(2026, 6, 4),
    # 2027: Carnaval 08–09/02, Sexta-feira Santa 26/03, Corpus Christi 27/05
    date(2027, 2, 8), date(2027, 2, 9), date(2027, 3, 26), date(2027, 5, 27),
})


def is_holiday(day: date) -> bool:
    """Feriado nacional (fixo ou móvel): dia sem agendamento."""
    return (day.month, day.day) in _FIXED_HOLIDAYS or day in _MOVABLE_HOLIDAYS


# Janelas bloqueadas DENTRO de um dia que abre — regra do Jonathan de
# 25/12/2026: segunda de manhã (9h–13h) é descanso, NÃO oferecer.
# weekday() -> lista de (início, fim) em horas.
BLOCKED_WINDOWS: dict[int, list[tuple[int, int]]] = {
    0: [(9, 13)],  # segunda 9h–13h fechado pra descanso
}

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
        return self.busy_note_i18n("pt-BR")

    def busy_note_i18n(self, language: str = "pt-BR") -> str:
        from .i18n import t

        if not self.events:
            return t("agenda_note_none", language)
        titles = ", ".join(e.title for e in self.events)
        return t("agenda_note_busy", language, titles=titles)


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


def format_suggestions(suggestions: list[DateSuggestion], unit: str, language: str = "pt-BR") -> str:
    """Texto curto para o bot apresentar as sugestões, sem confirmar.

    Localizado nos 30 idiomas (i18n); datas e nomes das unidades não mudam.
    """
    from .i18n import t

    lines = [t("agenda_header", language, unit=unit)]
    for s in suggestions:
        marker = "★" if s.matches_unit else "·"
        units_txt = "/".join(s.preferred_units) if s.preferred_units else t("agenda_no_units", language)
        lines.append(
            t(
                "agenda_line",
                language,
                marker=marker,
                # pt-BR: WEEKDAY_PT (strftime('%a') sai em inglês no
                # servidor); demais idiomas mantêm o %a de hoje.
                date=(
                    f"{WEEKDAY_PT[s.day.weekday()]} {s.day.strftime('%d/%m')}"
                    if language == "pt-BR"
                    else s.day.strftime("%a %d/%m")
                ),
                units=units_txt,
                note=s.busy_note_i18n(language),
            )
        )
    return "\n".join(lines)


@dataclass
class Slot:
    """Um horário livre concreto (dia + hora), já cruzado com a agenda."""

    start: datetime  # aware, America/Sao_Paulo
    end: datetime
    preferred_units: tuple[str, ...]
    matches_unit: bool


def _overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    return a_start < b_end and b_start < a_end


def generate_slots(
    events: list[CalendarEvent],
    unit: str | None = None,
    duration_min: int = 60,
    start: date | None = None,
    days_ahead: int = 14,
    limit: int = 5,
    buffer_min: int = DEFAULT_BUFFER_MIN,
    step_min: int = SLOT_STEP_MIN,
    per_day: int | None = None,
) -> list[Slot]:
    """Gera até `limit` horários livres reais na janela de 14 dias.

    - Grade: abertura→fechamento por dia (OPENING_HOURS), passos de
      `step_min`; domingo e feriado nunca entram; janelas bloqueadas
      do dia (segunda 9h–13h) são respeitadas.
    - Um slot é livre se não colide com nenhum evento da agenda comum
      (considerando `buffer_min` de respiro após cada evento).
    - Ordem: dias exclusivos da unidade pedida → compartilhados → demais
      dias (preferência da semana padrão, nunca bloqueio); dentro do
      grupo, ordem cronológica. Slots que já passaram (hoje) são pulados.
    - `per_day`: teto de slots por dia — sem ele, o limite é consumido
      pelos primeiros horários do primeiro dia do ranking e os demais
      dias nem aparecem na oferta (bug do "amanhã não existe",
      25/12/2026). Com per_day=2 a oferta espalha por vários dias.
    """
    if unit is not None and unit not in UNITS:
        raise ValueError(f"Unidade desconhecida: {unit!r} (esperado: {UNITS})")
    start = start or today_sp()
    now = now_sp()
    duration = timedelta(minutes=duration_min)
    buffer = timedelta(minutes=buffer_min)
    step = timedelta(minutes=step_min)

    def day_rank(day: date) -> int:
        if unit is None:
            return 0
        preferred = units_for_day(day)
        if preferred == (unit,):
            return 0
        if unit in preferred:
            return 1
        return 2

    days = sorted(
        (start + timedelta(days=offset) for offset in range(days_ahead)),
        key=lambda d: (day_rank(d), d),
    )
    slots: list[Slot] = []
    for day in days:
        hours = OPENING_HOURS[day.weekday()]
        if hours is None:
            continue  # domingo: sem atendimento definido
        if is_holiday(day):
            continue  # feriado: não agenda (regra de 25/12/2026)
        open_dt = datetime.combine(day, time(hours[0], 0), tzinfo=TZ)
        close_dt = datetime.combine(day, time(hours[1], 0), tzinfo=TZ)
        blocked = [
            (
                datetime.combine(day, time(h1, 0), tzinfo=TZ),
                datetime.combine(day, time(h2, 0), tzinfo=TZ),
            )
            for h1, h2 in BLOCKED_WINDOWS.get(day.weekday(), [])
        ]
        day_count = 0
        cursor = open_dt
        while cursor + duration <= close_dt:
            slot_end = cursor + duration
            if cursor > now:
                busy = any(
                    _overlaps(cursor, slot_end, e.start, e.end + buffer)
                    for e in events
                ) or any(
                    _overlaps(cursor, slot_end, b_start, b_end)
                    for b_start, b_end in blocked
                )
                if not busy:
                    preferred = units_for_day(day)
                    slots.append(
                        Slot(
                            start=cursor,
                            end=slot_end,
                            preferred_units=preferred,
                            matches_unit=(unit in preferred) if unit else True,
                        )
                    )
                    day_count += 1
                    if len(slots) >= limit:
                        return slots
                    if per_day is not None and day_count >= per_day:
                        break
            cursor += step
    return slots


WEEKDAY_PT = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")


def slot_label(start: datetime) -> str:
    """Rótulo curto de um horário: 'sáb 20/12 às 10:00' (botões e listas)."""
    return f"{WEEKDAY_PT[start.weekday()]} {start.strftime('%d/%m')} às {start.strftime('%H:%M')}"


def format_slots(slots: list[Slot]) -> str:
    """Lista numerada de horários livres para o cliente escolher.

    Dia da semana via WEEKDAY_PT (como em slot_label): strftime('%a')
    no servidor (locale C) saía em INGLÊS — "Wed 30/12" — no fluxo de
    reserva, que é pt-BR (print do Jonathan de 25/12/2026).
    """
    lines = []
    for i, s in enumerate(slots, start=1):
        lines.append(f"{i}. {slot_label(s.start)}")
    return "\n".join(lines)


# O adaptador real do Google Calendar (service account) vive em
# google_calendar.py (GoogleCalendarAdapter). Ele é INATIVO por padrão:
# só liga quando GOOGLE_SA_FILE/GOOGLE_CALENDAR_IDS estão definidos e a
# flag AGENDA_ATIVA está ligada (ver config.py e booking.py).
