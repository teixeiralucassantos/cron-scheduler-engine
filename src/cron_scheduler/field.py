"""Parser de um unico campo de expressao cron, suportando os quatro
formatos padrao: '*' (qualquer valor), lista ('1,3,5'), intervalo
('1-5') e passo ('*/15' ou '1-10/2')."""
from __future__ import annotations


class InvalidCronFieldError(ValueError):
    pass


def parse_field(expression: str, min_value: int, max_value: int) -> set[int]:
    values: set[int] = set()
    for part in expression.split(","):
        values |= _parse_part(part.strip(), min_value, max_value)
    return values


def _parse_part(part: str, min_value: int, max_value: int) -> set[int]:
    if "/" in part:
        range_part, step_str = part.split("/", 1)
        try:
            step = int(step_str)
        except ValueError as error:
            raise InvalidCronFieldError(f"passo invalido: '{step_str}'") from error
        if step <= 0:
            raise InvalidCronFieldError(f"passo deve ser positivo: '{step_str}'")
        start, end = _parse_range_bounds(range_part, min_value, max_value)
        return set(range(start, end + 1, step))

    if part == "*":
        return set(range(min_value, max_value + 1))

    if "-" in part:
        start, end = _parse_range_bounds(part, min_value, max_value)
        return set(range(start, end + 1))

    value = _parse_single_value(part, min_value, max_value)
    return {value}


def _parse_range_bounds(part: str, min_value: int, max_value: int) -> tuple[int, int]:
    if part == "*":
        return min_value, max_value
    if "-" not in part:
        value = _parse_single_value(part, min_value, max_value)
        return value, max_value
    start_str, end_str = part.split("-", 1)
    start = _parse_single_value(start_str, min_value, max_value)
    end = _parse_single_value(end_str, min_value, max_value)
    if start > end:
        raise InvalidCronFieldError(f"intervalo invalido: '{part}' (inicio maior que fim)")
    return start, end


def _parse_single_value(value_str: str, min_value: int, max_value: int) -> int:
    try:
        value = int(value_str)
    except ValueError as error:
        raise InvalidCronFieldError(f"valor invalido: '{value_str}'") from error
    if not (min_value <= value <= max_value):
        raise InvalidCronFieldError(f"valor {value} fora do intervalo [{min_value}, {max_value}]")
    return value
