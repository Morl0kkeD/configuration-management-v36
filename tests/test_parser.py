"""Проверки всех конструкций языка и обработки ошибок."""

import unittest

from src.parser import ConfigError, parse_config


class ParserTests(unittest.TestCase):
    """Тесты грамматики и вычисления констант."""

    def test_numbers(self):
        """Проверяет целые числа со знаком и без знака."""
        for source, expected in [("0", 0), ("+12", 12), ("-15", -15)]:
            with self.subTest(source=source):
                self.assertEqual(parse_config(source), expected)

    def test_strings(self):
        """Проверяет строки, включая пустую строку и кириллицу."""
        for value in ["", "Привет", "* текст {{! }}", "a=b, c"]:
            with self.subTest(value=value):
                self.assertEqual(parse_config(f'@"{value}"'), value)

    def test_comments(self):
        """Проверяет оба вида комментариев внутри конфигурации."""
        source = '* начало\ndict(a=1, {{! два\n ряда }} b=2) * конец'
        self.assertEqual(parse_config(source), {"a": 1, "b": 2})

    def test_dictionary(self):
        """Проверяет пустой словарь и корректные имена ключей."""
        self.assertEqual(parse_config("dict()"), {})
        self.assertEqual(
            parse_config('dict(_a1=0, Name=@"yes", dict=2,)'),
            {"_a1": 0, "Name": "yes", "dict": 2},
        )

    def test_nested_dictionary(self):
        """Проверяет несколько уровней вложенности."""
        source = 'dict(a=dict(b=dict(c=-1)), d=@"text")'
        expected = {"a": {"b": {"c": -1}}, "d": "text"}
        self.assertEqual(parse_config(source), expected)

    def test_constants(self):
        """Проверяет константы всех допустимых типов и цепочки ссылок."""
        source = (
            'n <- 2; s <- @"hi"; d <- dict(x=?[n]); e <- ?[d]; '
            'dict(a=?[s], b=?[e], c=?[n])'
        )
        self.assertEqual(
            parse_config(source), {"a": "hi", "b": {"x": 2}, "c": 2}
        )

    def test_root_reference(self):
        """Проверяет ссылку в качестве итогового значения."""
        self.assertEqual(parse_config("dict <- 7; ?[dict]"), 7)

    def test_syntax_errors(self):
        """Проверяет некорректные конструкции и сообщение о позиции."""
        cases = [
            "", "dict(a=1", "dict(1a=2)", "dict(a:1)", "1.5",
            '@"bad', "{{! bad", "x <- 1 dict(a=1)", "?[x",
            "dict(a=1 b=2)", "dict(a=1,,)", "1 2", "x <- 1;",
            "dict(a=[1])", "dict(a=word)",
        ]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "строка"):
                    parse_config(source)

    def test_semantic_errors(self):
        """Проверяет неизвестные имена, повторы и ссылки вперёд."""
        for source in [
            "?[missing]", "a <- ?[b]; b <- 1; ?[a]",
            "x <- 1; x <- 2; ?[x]", "dict(a=1,a=2)",
        ]:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    parse_config(source)

    def test_independent_calls(self):
        """Проверяет отсутствие утечки констант между запусками."""
        self.assertEqual(parse_config("x <- 1; ?[x]"), 1)
        with self.assertRaises(ConfigError):
            parse_config("?[x]")
