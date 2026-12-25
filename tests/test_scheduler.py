from datetime import datetime

from cron_scheduler.scheduler import Scheduler


def test_job_runs_when_its_cron_matches_the_tick_time():
    log = []
    scheduler = Scheduler()
    scheduler.add_job("relatorio-diario", "0 9 * * *", lambda: log.append("executado"))

    executed = scheduler.tick(datetime(2024, 1, 1, 9, 0))
    assert executed == ["relatorio-diario"]
    assert log == ["executado"]


def test_job_does_not_run_when_cron_does_not_match():
    scheduler = Scheduler()
    scheduler.add_job("relatorio-diario", "0 9 * * *", lambda: None)
    executed = scheduler.tick(datetime(2024, 1, 1, 14, 0))
    assert executed == []


def test_job_does_not_run_twice_in_the_same_minute_even_with_multiple_ticks():
    count = {"n": 0}
    scheduler = Scheduler()
    scheduler.add_job("job", "0 9 * * *", lambda: count.__setitem__("n", count["n"] + 1))

    scheduler.tick(datetime(2024, 1, 1, 9, 0, 10))
    scheduler.tick(datetime(2024, 1, 1, 9, 0, 45))  # mesmo minuto, segundos diferentes
    assert count["n"] == 1


def test_job_runs_again_in_the_next_matching_minute():
    count = {"n": 0}
    scheduler = Scheduler()
    scheduler.add_job("job-frequente", "*/15 * * * *", lambda: count.__setitem__("n", count["n"] + 1))

    scheduler.tick(datetime(2024, 1, 1, 10, 0))
    scheduler.tick(datetime(2024, 1, 1, 10, 15))
    assert count["n"] == 2


def test_multiple_jobs_tick_independently():
    log = []
    scheduler = Scheduler()
    scheduler.add_job("a", "0 9 * * *", lambda: log.append("a"))
    scheduler.add_job("b", "0 10 * * *", lambda: log.append("b"))

    executed_as_9 = scheduler.tick(datetime(2024, 1, 1, 9, 0))
    executed_as_10 = scheduler.tick(datetime(2024, 1, 1, 10, 0))

    assert executed_as_9 == ["a"]
    assert executed_as_10 == ["b"]
    assert log == ["a", "b"]
