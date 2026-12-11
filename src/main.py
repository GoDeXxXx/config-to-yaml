"""Командная строка транслятора."""

import argparse
import sys
from pathlib import Path

import yaml

from compiler import translate


def main():
    """Прочитать конфигурацию и вывести YAML либо сообщение об ошибке."""
    parser = argparse.ArgumentParser(description="Учебный язык в YAML")
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="путь к конфигурации UTF-8")
    options = parser.parse_args()
    try:
        source = options.input.read_text(encoding="utf-8-sig")
        value = translate(source)
        if value is not None:
            print(yaml.safe_dump(value, allow_unicode=True), end="")
    except (OSError, ValueError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
