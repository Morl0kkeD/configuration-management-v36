"""Синтаксический анализ и вычисление констант."""

from copy import deepcopy

from sly import Parser

from src.lexer import ConfigError, ConfigLexer


class ConfigParser(Parser):
    """Проверяет грамматику и создаёт данные Python."""

    tokens = ConfigLexer.tokens

    def __init__(self):
        """Создаёт таблицу констант для одного документа."""
        self.constants = {}
        self.last_line = 1

    @_('declarations value')
    def document(self, p):
        """Возвращает итоговое значение документа."""
        return p.value

    @_('declarations declaration', '')
    def declarations(self, p):
        """Разрешает любое количество объявлений констант."""

    @_('name ASSIGN value ";"')
    def declaration(self, p):
        """Запоминает константу в таблице."""
        if p.name in self.constants:
            raise ConfigError(f'Константа уже объявлена: {p.name}')
        self.constants[p.name] = p.value

    @_('NAME')
    def name(self, p):
        """Возвращает обычное имя."""
        return p.NAME

    @_('DICT')
    def name(self, p):
        """Разрешает имя dict вне конструкции словаря."""
        return p.DICT

    @_('NUMBER')
    def value(self, p):
        """Возвращает числовое значение."""
        return p.NUMBER

    @_('STRING')
    def value(self, p):
        """Возвращает строковое значение."""
        return p.STRING

    @_('dictionary')
    def value(self, p):
        """Возвращает вложенный словарь."""
        return p.dictionary

    @_('REFERENCE name "]"')
    def value(self, p):
        """Подставляет значение ранее объявленной константы."""
        if p.name not in self.constants:
            raise ConfigError(f'Неизвестная константа: {p.name}')
        return deepcopy(self.constants[p.name])

    @_('DICT "(" ")"')
    def dictionary(self, p):
        """Создаёт пустой словарь."""
        return {}

    @_('DICT "(" pairs ")"', 'DICT "(" pairs "," ")"')
    def dictionary(self, p):
        """Возвращает заполненный словарь."""
        return p.pairs

    @_('name "=" value')
    def pair(self, p):
        """Возвращает пару ключ и значение."""
        return p.name, p.value

    @_('pair')
    def pairs(self, p):
        """Создаёт словарь с первой парой."""
        name, value = p.pair
        return {name: value}

    @_('pairs "," pair')
    def pairs(self, p):
        """Добавляет пару и проверяет повтор ключа."""
        name, value = p.pair
        result = p.pairs
        if name in result:
            raise ConfigError(f'Повторяющийся ключ: {name}')
        result[name] = value
        return result

    def error(self, token):
        """Сообщает о нарушении грамматики."""
        if token is None:
            raise ConfigError(
                f'Синтаксическая ошибка: строка {self.last_line}, '
                'неожиданный конец ввода'
            )
        raise ConfigError(
            f'Синтаксическая ошибка: строка {token.lineno}, '
            f'неожиданное значение {token.value!r}'
        )


def parse_config(source):
    """Разбирает текст и возвращает число, строку или словарь."""
    lexer = ConfigLexer()
    parser = ConfigParser()
    parser.last_line = source.count('\n') + 1
    return parser.parse(lexer.tokenize(source))
