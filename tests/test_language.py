"""Проверка синтаксиса и вычислений для варианта 15."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from compiler import translate


class LanguageTests(unittest.TestCase):
    """Проверки допустимых конструкций и диагностики."""

    def test_scientific(self):
        """Знаки, точка, регистр и знак экспоненты."""
        self.assertEqual(translate("[+12.e-1; -2E+3; 0e0]"),
                         [1.2, -2000, 0])

    def test_string(self):
        """Маркеры языка внутри строки остаются текстом."""
        self.assertEqual(translate('@"=cut; [имя] |+"'), "=cut; [имя] |+")

    def test_comments(self):
        """Комментарий может стоять между элементами массива."""
        self.assertEqual(translate("[1e0;\n=begin\n?\nx\n=cut\n[]]"),
                         [1, []])

    def test_nested(self):
        """Вычисление выражения внутри массива и массива внутри функции."""
        actual = translate('a_2 = 3e0; [|+ a_2 1|; [|len [@"x"; []]|]]')
        self.assertEqual(actual, [4, [2]])

    def test_operations(self):
        """Проверить все операции и порядок операндов."""
        cases = {"|+ 5 2|": 7, "|- 5 2|": 3, "|* 5 2|": 10,
                 "|/ 5 2|": 2.5, '|len @"ёж"|': 2, "|max -2 4 0|": 4,
                 "|max [2e0; 3e0]|": 3, "|* |+ 1 2| |- 9 4||": 15}
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(translate(source), expected)

    def test_declarations(self):
        """Объявления задают константы только на время трансляции."""
        source = "x = 1e0; y = |+ x 1|;"
        self.assertIsNone(translate(source))
        self.assertEqual(translate(source + " |* y 3|"), 6)

    def test_invalid(self):
        """Синтаксические и смысловые ошибки имеют координаты."""
        cases = ['{"x": 1e0}', "x: 1e0", "a = 3;", "A = 1e0;", "x = 1e0",
                 "1.2e", "[1e0, 2e0]",
                 '@"строка', "=begin\ntext", "x = 1e0; x = 2e0;",
                 "|+ x 1|", "|/ 1 0|", "|- 2|", "|len 1|", "|max []|",
                 '|* @"x" 2|', "|? 1 2|", "1e9999", "|max 1 2"]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, r"\d+:\d+:"):
                    translate(source)
