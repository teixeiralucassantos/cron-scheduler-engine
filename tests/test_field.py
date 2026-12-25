import pytest

from cron_scheduler.field import InvalidCronFieldError, parse_field


def test_wildcard_returns_full_range():
    assert parse_field("*", 0, 5) == {0, 1, 2, 3, 4, 5}


def test_single_value():
    assert parse_field("5", 0, 59) == {5}


def test_list_of_values():
    assert parse_field("1,3,5", 0, 59) == {1, 3, 5}


def test_range():
    assert parse_field("1-5", 0, 59) == {1, 2, 3, 4, 5}


def test_step_with_wildcard():
    assert parse_field("*/15", 0, 59) == {0, 15, 30, 45}


def test_step_with_range():
    assert parse_field("0-10/2", 0, 59) == {0, 2, 4, 6, 8, 10}


def test_combination_of_list_and_range():
    assert parse_field("1,5-7,20", 0, 59) == {1, 5, 6, 7, 20}


def test_value_out_of_bounds_raises():
    with pytest.raises(InvalidCronFieldError):
        parse_field("99", 0, 59)


def test_invalid_range_raises():
    with pytest.raises(InvalidCronFieldError):
        parse_field("10-5", 0, 59)


def test_non_numeric_value_raises():
    with pytest.raises(InvalidCronFieldError):
        parse_field("abc", 0, 59)
