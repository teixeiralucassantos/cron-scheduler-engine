"""Expressao cron de 5 campos (minuto hora dia-do-mes mes dia-da-semana),
com verificacao de correspondencia a um datetime e busca da proxima
execucao a partir de um instante."""
from __future__ import annotations

from datetime import datetime, timedelta

from .field import InvalidCronFieldError, parse_field

_MAX_MINUTES_TO_SEARCH = 366 * 24 * 60  # nao procura alem de ~1 ano a frente


class CronExpression:
    def __init__(self, expression: str):
        parts = expression.split()
        if len(parts) != 5:
            raise InvalidCronFieldError(
                f"expressao cron deve ter 5 campos (minuto hora dia mes dia-semana), recebeu {len(parts)}"
            )
        minute_expr, hour_expr, day_expr, month_expr, weekday_expr = parts
        self.minutes = parse_field(minute_expr, 0, 59)
        self.hours = parse_field(hour_expr, 0, 23)
        self.days = parse_field(day_expr, 1, 31)
        self.months = parse_field(month_expr, 1, 12)
        self.weekdays = parse_field(weekday_expr, 0, 6)  # 0 = segunda-feira (convencao do datetime.weekday())
        self._day_is_wildcard = day_expr == "*"
        self._weekday_is_wildcard = weekday_expr == "*"

    def matches(self, moment: datetime) -> bool:
        if moment.minute not in self.minutes:
            return False
        if moment.hour not in self.hours:
            return False
        if moment.month not in self.months:
            return False

        day_matches = moment.day in self.days
        weekday_matches = moment.weekday() in self.weekdays

        if self._day_is_wildcard and self._weekday_is_wildcard:
            return True
        if self._day_is_wildcard:
            return weekday_matches
        if self._weekday_is_wildcard:
            return day_matches
        # quando ambos sao restritos (nenhum e '*'), cron tradicional usa OU, nao E.
        return day_matches or weekday_matches

    def next_run_after(self, moment: datetime) -> datetime:
        candidate = (moment + timedelta(minutes=1)).replace(second=0, microsecond=0)
        for _ in range(_MAX_MINUTES_TO_SEARCH):
            if self.matches(candidate):
                return candidate
            candidate += timedelta(minutes=1)
        raise RuntimeError("nenhuma execucao encontrada dentro do horizonte de busca")
