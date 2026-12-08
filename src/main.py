"""Команда для перевода конфигурации в YAML."""

import argparse
from pathlib import Path
import sys

import yaml

from .evaluator import evaluate
from .parser import ConfigError, parse


def convert(input_path, output_path):
    """Прочитать файл, вычислить значения и записать YAML."""
    if input_path.resolve() == output_path.resolve():
        raise ConfigError("входной и выходной файлы должны различаться")
    text = input_path.read_text(encoding="utf-8")
    value = evaluate(parse(text))
    result = yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
    output_path.write_text(result, encoding="utf-8")


def main(arguments=None):
    """Прочитать параметры и вернуть код завершения."""
    options = argparse.ArgumentParser(description="Перевод конфигурации в YAML")
    options.add_argument(
        "--input", type=Path, required=True, help="входной файл"
    )
    options.add_argument(
        "--output", type=Path, required=True, help="файл YAML"
    )
    paths = options.parse_args(arguments)
    try:
        convert(paths.input, paths.output)
    except (OSError, ValueError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
