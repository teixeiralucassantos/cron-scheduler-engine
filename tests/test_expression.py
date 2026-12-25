from datetime import datetime

from cron_scheduler.expression import CronExpression


def test_wildcard_expression_matches_every_minute():
    cron = CronExpression("* * * * *")
    assert cron.matches(datetime(2024, 1, 1, 13, 27)) is True


def test_every_day_at_specific_time():
    cron = CronExpression("0 9 * * *")
    assert cron.matches(datetime(2024, 1, 1, 9, 0)) is True
    assert cron.matches(datetime(2024, 1, 1, 9, 1)) is False
    assert cron.matches(datetime(2024, 1, 1, 10, 0)) is False


def test_specific_weekday_only():
    # convencao: 0 = segunda-feira (datetime.weekday()). 2024-01-01 e uma segunda-feira.
    cron = CronExpression("0 9 * * 0")
    assert cron.matches(datetime(2024, 1, 1, 9, 0)) is True   # segunda
    assert cron.matches(datetime(2024, 1, 2, 9, 0)) is False  # terca


def test_day_and_weekday_both_restricted_use_or_semantics():
    # dia 1 OU segunda-feira (comportamento tradicional do cron, nao E).
    cron = CronExpression("0 9 1 * 0")
    assert cron.matches(datetime(2024, 1, 1, 9, 0)) is True   # dia 1 (e tambem segunda)
    assert cron.matches(datetime(2024, 1, 8, 9, 0)) is True   # segunda-feira, mas nao dia 1
    assert cron.matches(datetime(2024, 1, 2, 9, 0)) is False  # nem dia 1 nem segunda


def test_step_expression_every_15_minutes():
    cron = CronExpression("*/15 * * * *")
    assert cron.matches(datetime(2024, 1, 1, 10, 0)) is True
    assert cron.matches(datetime(2024, 1, 1, 10, 15)) is True
    assert cron.matches(datetime(2024, 1, 1, 10, 7)) is False


def test_next_run_after_finds_the_next_matching_minute():
    cron = CronExpression("0 9 * * *")
    proximo = cron.next_run_after(datetime(2024, 1, 1, 8, 30))
    assert proximo == datetime(2024, 1, 1, 9, 0)


def test_next_run_after_skips_to_the_following_day_when_time_already_passed():
    cron = CronExpression("0 9 * * *")
    proximo = cron.next_run_after(datetime(2024, 1, 1, 10, 0))
    assert proximo == datetime(2024, 1, 2, 9, 0)


def test_invalid_expression_with_wrong_number_of_fields_raises():
    import pytest
    from cron_scheduler.field import InvalidCronFieldError

    with pytest.raises(InvalidCronFieldError):
        CronExpression("0 9 * *")
