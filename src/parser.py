"""Разбор конфигурации по грамматике варианта 15."""

from pathlib import Path

from lark import Lark, UnexpectedInput

GRAMMAR = Path(__file__).with_name("language.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", propagate_positions=True,
                   maybe_placeholders=False)


def parse(source):
    """Построить дерево или сообщить позицию синтаксической ошибки."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        position = f"{error.line}:{error.column}"
        raise ValueError(f"{position}: синтаксическая ошибка") from error
