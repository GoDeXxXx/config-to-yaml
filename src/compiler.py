"""Вычисление константных выражений и подготовка значений для YAML."""

import json
import math
import operator

from parser import parse

ARITHMETIC = {"+": operator.add, "-": operator.sub,
              "*": operator.mul, "/": operator.truediv}
PAIR = 2
SINGLE = 1


def numeric(value):
    """Проверить числовой тип операнда."""
    if not isinstance(value, (int, float)):
        raise ValueError("ожидалось число")
    return value


def finite(value):
    """Отклонить переполнение вещественного числа."""
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("переполнение числа")
    return value


def maximum(args):
    """Найти максимум среди операндов или элементов одного массива."""
    if len(args) == SINGLE and isinstance(args[0], list):
        args = args[0]
    if not args:
        raise ValueError("max ожидает хотя бы одно число")
    return max(map(numeric, args))


def calculate(operation, args):
    """Применить префиксную операцию к вычисленным аргументам."""
    if operation == "len":
        if len(args) != SINGLE or not isinstance(args[0], (list, str)):
            raise ValueError("len ожидает одну строку или массив")
        return len(args[0])
    if operation == "max":
        return maximum(args)
    if len(args) != PAIR:
        raise ValueError(f"{operation} ожидает два числа")
    left, right = map(numeric, args)
    if operation == "/" and not right:
        raise ValueError("деление на ноль")
    return finite(ARITHMETIC[operation](left, right))


def scalar(node, constants):
    """Получить число, строку или значение ранее объявленного имени."""
    token = node.children[0]
    if node.data == "number":
        raw = str(token)
        return finite(float(raw)) if "e" in raw.lower() else int(raw)
    if node.data == "string":
        return json.loads(token[1:])
    name = str(token)
    if name not in constants:
        raise ValueError(f"неизвестная константа {name}")
    return constants[name]


def evaluate(node, constants):
    """Вычислить узел с учётом уже объявленных констант."""
    parts = node.children
    if node.data == "array":
        return [evaluate(item, constants) for item in parts]
    if node.data == "expression":
        args = [evaluate(item, constants) for item in parts[1:]]
    try:
        if node.data == "expression":
            return calculate(str(parts[0]), args)
        return scalar(node, constants)
    except (ValueError, OverflowError) as error:
        raise ValueError(f"{node.meta.line}:{node.meta.column}: {error}")


def translate(source):
    """Вернуть итоговое значение или словарь объявленных констант."""
    constants = {}
    for node in parse(source).children:
        if node.data != "declaration":
            return evaluate(node, constants)
        token, value = node.children
        name = str(token)
        if name in constants:
            position = f"{token.line}:{token.column}"
            raise ValueError(f"{position}: повтор имени {name}")
        constants[name] = evaluate(value, constants)
    return constants
