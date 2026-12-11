"""Проверка внешнего интерфейса и трёх предметных областей."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    """Запустить CLI с раздельными потоками вывода."""
    return subprocess.run([sys.executable, ROOT / "src/main.py", *args],
                          capture_output=True, text=True, check=False)


class CliTests(unittest.TestCase):
    """Тесты полного пути от файла до YAML."""

    def test_examples(self):
        """Каждый пример даёт корректный YAML с ожидаемым результатом."""
        shelves = [["История", "География"], ["Искусство"]]
        cases = [("studio", 32), ("library", [shelves, 9]),
                 ("greenhouse", ["Север", 21.5, 3])]
        for name, value in cases:
            with self.subTest(example=name):
                result = run("--input", ROOT / "examples" / f"{name}.conf")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(yaml.safe_load(result.stdout), value)

    def test_declarations_only(self):
        """Объявления обрабатываются без вывода документа YAML."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "constants.conf"
            path.write_text("x = 1e0; y = |+ x 1|;", encoding="utf-8")
            result = run("-i", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")

    def test_empty_stdout_on_error(self):
        """Даже после первого объявления ошибка не создаёт частичный YAML."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.conf"
            path.write_text("a = 2e0;\nb = |/ a 0|;", encoding="utf-8")
            result = run("-i", path)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("2:5: деление на ноль", result.stderr)

    def test_missing_input(self):
        """Отсутствующий ключ и недоступный файл дают разные коды."""
        self.assertEqual(run().returncode, 2)
        self.assertEqual(run("-i", ROOT / "missing.conf").returncode, 1)
