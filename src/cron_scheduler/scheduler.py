"""Scheduler: mantem uma lista de jobs (nome + expressao cron + acao) e,
a cada tick, executa os jobs cuja expressao combina com o minuto atual
-- sem executar o mesmo job duas vezes dentro do mesmo minuto, mesmo
que tick() seja chamado mais de uma vez nesse minuto."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from .expression import CronExpression


@dataclass
class Job:
    name: str
    cron: CronExpression
    action: Callable[[], None]


class Scheduler:
    def __init__(self):
        self._jobs: list[Job] = []
        self._last_run_minute: dict[str, datetime] = {}

    def add_job(self, name: str, cron_expression: str, action: Callable[[], None]) -> Job:
        job = Job(name, CronExpression(cron_expression), action)
        self._jobs.append(job)
        return job

    def tick(self, now: datetime) -> list[str]:
        current_minute = now.replace(second=0, microsecond=0)
        executed: list[str] = []
        for job in self._jobs:
            if self._last_run_minute.get(job.name) == current_minute:
                continue  # ja executado neste minuto
            if job.cron.matches(current_minute):
                job.action()
                self._last_run_minute[job.name] = current_minute
                executed.append(job.name)
        return executed
