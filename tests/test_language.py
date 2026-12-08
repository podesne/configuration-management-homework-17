"""Проверки грамматики и вычислений."""

import unittest

from src.evaluator import evaluate
from src.parser import ConfigError, parse


def value(text):
    """Получить итоговое значение из текста."""
    return evaluate(parse(text))


class LanguageTests(unittest.TestCase):
    """Проверить конструкции языка и сообщения об ошибках."""

    def test_integers_and_comments(self):
        """Прочитать числа со знаком и пропустить комментарии."""
        text = "' комментарий\n[0; +0; -0; -12; +34] ' конец файла"
        self.assertEqual(value(text), [0, 0, 0, -12, 34])

    def test_nested_collections(self):
        """Прочитать вложенные массивы и словари."""
        text = "{room1 -> [{limit2 -> [0; -8;].}; {}; []].}"
        self.assertEqual(value(text), {"room1": [{"limit2": [0, -8]}, {}, []]})

    def test_constants_and_arithmetic(self):
        """Вычислить константы и вложенные арифметические операции."""
        text = "var base = -2; var port = |+ base 12|; [|- |* port 3| 4|]"
        self.assertEqual(value(text), [26])

    def test_concat_and_sort(self):
        """Проверить объединение, сортировку и порядок исходного массива."""
        text = "var a = [3; -2; 3]; [|sort |concat a [1]||; |a|; |sort []|]"
        self.assertEqual(value(text), [[-2, 1, 3, 3], [3, -2, 3], []])

    def test_concat_nested_arrays(self):
        """Сохранить вложенные значения при объединении массивов."""
        self.assertEqual(value("|concat [[1]] [{x -> 2.}]|"), [[1], {"x": 2}])

    def test_names_and_root_values(self):
        """Различать имена и разрешить одиночное число или словарь."""
        self.assertEqual(value("var sort1 = 7; var sort = 8; |sort1|"), 7)
        self.assertEqual(value("var sort = {}; |sort|"), {})
        self.assertEqual(value("{yes -> 1. Yes -> 2.}"), {"yes": 1, "Yes": 2})

    def test_syntax_errors(self):
        """Обнаружить неправильные числа, имена и разделители."""
        invalid = (
            "", "01", "-01", "1.5", "[1 2]", "{x -> 2}", "{x = 2.}",
            "{wrong_name -> 2.}", "var a = 1", "varA = 1; {}",
            "|+ 1|", "|+ 01|", "|sort [2] [1]|", "|concat []|",
            "|unknown 1|", "[1", "{} []",
        )
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, r"^\d+:\d+:"):
                    value(text)

    def test_unknown_and_repeated_names(self):
        """Обнаружить неизвестные константы и повторные имена."""
        cases = {
            "var a = |b|; var b = 1; |a|": "константа «b» не объявлена",
            "var a = 1; var a = 2; 3": "константа «a» уже объявлена",
            "{a -> 1. a -> 2.}": "ключ «a» уже задан",
        }
        for text, message in cases.items():
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, message):
                    value(text)

    def test_wrong_operand_types(self):
        """Сообщить, если операция получила значение другого типа."""
        cases = (
            ("|+ [] 1|", "два целых числа"),
            ("|concat [] {}|", "два массива"),
            ("|sort 2|", "массив целых чисел"),
            ("|sort [1; []]|", "массив целых чисел"),
        )
        for text, message in cases:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, message):
                    value(text)

    def test_error_position(self):
        """Указать строку и столбец для ошибок в середине файла и в конце."""
        for text, position in (("{\n  x -> @.\n}", "2:8"), ("[1;\n", "2:1")):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "^" + position):
                    value(text)
