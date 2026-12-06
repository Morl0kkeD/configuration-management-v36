"""Чтение стандартного ввода и запись результата в YAML."""

import argparse
import sys
from pathlib import Path

import yaml

from src.parser import ConfigError, parse_config


def to_yaml(data):
    """Преобразует данные Python в текст YAML."""
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)


def main():
    """Запускает транслятор с указанным путём выходного файла."""
    parser = argparse.ArgumentParser(description='Конфигурация в YAML')
    parser.add_argument('-o', '--output', required=True, type=Path,
                        help='Путь к выходному файлу')
    args = parser.parse_args()

    try:
        source = sys.stdin.read()
        data = parse_config(source)
        args.output.write_text(to_yaml(data), encoding='utf-8')
    except (ConfigError, OSError, UnicodeError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
