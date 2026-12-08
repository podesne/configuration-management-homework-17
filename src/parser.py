"""Разбор учебного конфигурационного языка."""

from pathlib import Path

from lark import Lark, UnexpectedInput
from lark.exceptions import UnexpectedEOF


class ConfigError(ValueError):
    """Ошибка во входной конфигурации."""


GRAMMAR_PATH = Path(__file__).with_name("language.lark")
parser = Lark.open(
    str(GRAMMAR_PATH), parser="earley", propagate_positions=True,
    maybe_placeholders=False,
)


def parse(text):
    """Построить дерево разбора или сообщить место ошибки."""
    try:
        return parser.parse(text)
    except UnexpectedInput as error:
        if isinstance(error, UnexpectedEOF):
            lines = text.split("\n")
            line, column = len(lines), len(lines[-1]) + 1
            detail = "файл закончился раньше, чем ожидалось"
        else:
            line, column = error.line, error.column
            detail = "неожиданный символ или пропущен разделитель"
        raise ConfigError(f"{line}:{column}: {detail}") from error
