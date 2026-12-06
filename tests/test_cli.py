"""Интеграционные тесты командной строки и примеров."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from src.main import to_yaml
from src.parser import parse_config

ROOT = Path(__file__).resolve().parents[1]


def run_cli(source, *args):
    """Запускает транслятор с переданным стандартным вводом."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src.main", *args],
        input=source, text=True, encoding="utf-8", capture_output=True,
        cwd=ROOT, check=False,
    )


class CliTests(unittest.TestCase):
    """Проверки запуска, сериализации и ошибок записи."""

    def test_examples(self):
        """Запускает CLI на трёх предметных областях."""
        expected = {
            "web": {"host": "localhost", "port": 8080,
                    "server": {"workers": 4, "timeout": 30}},
            "game": {"title": "Космическое путешествие",
                     "player": {"health": 100,
                                "spawn": {"x": -10, "y": 20}},
                     "difficulty": "normal"},
            "weather": {"station_id": 12, "interval": 60,
                        "sensors": {
                            "temperature": {"unit": "Celsius",
                                            "offset": -2},
                            "humidity": {"unit": "percent", "offset": 0},
                        }},
        }
        with tempfile.TemporaryDirectory() as folder:
            for name, data in expected.items():
                with self.subTest(name=name):
                    path = ROOT / "examples" / f"{name}.conf"
                    output = Path(folder) / f"{name}.yaml"
                    result = run_cli(path.read_text(encoding="utf-8"),
                                     "-o", str(output))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    actual = yaml.safe_load(output.read_text("utf-8"))
                    self.assertEqual(actual, data)

    def test_error_preserves_output(self):
        """Проверяет код ошибки и сохранение существующего файла."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.yaml"
            path.write_text("old", encoding="utf-8")
            result = run_cli("dict(a=)", "--output", str(path))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Синтаксическая ошибка", result.stderr)
            self.assertEqual(path.read_text("utf-8"), "old")

    def test_required_argument(self):
        """Проверяет обязательность пути выходного файла."""
        result = run_cli("1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--output", result.stderr)

    def test_write_error(self):
        """Проверяет обработку недоступного пути."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing" / "out.yaml"
            result = run_cli("1", "-o", str(path))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Ошибка", result.stderr)

    def test_yaml_types(self):
        """Проверяет сохранение строковых типов и отсутствие якорей."""
        data = parse_config(
            'd <- dict(text=@"yes", number=@"12"); '
            'dict(a=?[d], b=?[d])'
        )
        output = to_yaml(data)
        self.assertEqual(yaml.safe_load(output), data)
        self.assertNotIn("&id", output)
        self.assertNotIn("*id", output)
