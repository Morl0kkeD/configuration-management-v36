"""Лексический анализ учебного языка."""

from sly import Lexer


class ConfigError(ValueError):
    """Ошибка конфигурации."""


class ConfigLexer(Lexer):
    """Разбивает исходный текст на лексемы."""

    tokens = {NAME, NUMBER, STRING, DICT, ASSIGN, REFERENCE}
    literals = {'(', ')', '=', ',', ';', ']'}
    ignore = ' \t\r'
    ignore_comment = r'\*[^\n]*'

    ASSIGN = r'<-'
    REFERENCE = r'\?\['
    NAME = r'[_a-zA-Z][_a-zA-Z0-9]*'
    NAME['dict'] = DICT

    @_(r'\{\{![\s\S]*?\}\}')
    def ignore_multiline(self, token):
        """Пропускает многострочный комментарий и считает строки."""
        self.lineno += token.value.count('\n')

    @_(r'\n+')
    def ignore_newline(self, token):
        """Учитывает переходы на новые строки."""
        self.lineno += len(token.value)

    @_(r'[+-]?\d+')
    def NUMBER(self, token):
        """Преобразует число в int."""
        token.value = int(token.value)
        return token

    @_(r'@"[^"\r\n]*"')
    def STRING(self, token):
        """Удаляет начало @ и кавычки строки."""
        token.value = token.value[2:-1]
        return token

    def error(self, token):
        """Сообщает о недопустимом символе."""
        raise ConfigError(
            f'Синтаксическая ошибка: строка {token.lineno}, '
            f'недопустимый символ {token.value[0]!r}'
        )
