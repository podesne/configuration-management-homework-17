"""Проверки команды и файлов."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest

import yaml

from src.main import main


class CliTests(unittest.TestCase):
    """Проверить запуск с параметрами и обработку ошибок."""

    def prepare_paths(self):
        """Подготовить временные пути для каждого теста."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.input = Path(folder.name) / "in.cfg"
        self.output = Path(folder.name) / "out.yaml"

    def run_command(self):
        """Запустить команду и получить код завершения и сообщение."""
        stderr = StringIO()
        with redirect_stderr(stderr):
            code = main(["--input", str(self.input), "--output",
                         str(self.output)])
        return code, stderr.getvalue()

    def test_write_yaml(self):
        """Записать YAML, который читается обратно без потери типов."""
        self.prepare_paths()
        self.input.write_text("{on -> [+2; -1].}", encoding="utf-8")
        self.assertEqual(self.run_command(), (0, ""))
        result = yaml.safe_load(self.output.read_text(encoding="utf-8"))
        self.assertEqual(result, {"on": [2, -1]})

    def test_parse_failure_keeps_output(self):
        """Сохранить предыдущий результат при ошибке во входном файле."""
        self.prepare_paths()
        self.input.write_text("[1 2]", encoding="utf-8")
        self.output.write_text("previous\n", encoding="utf-8")
        code, message = self.run_command()
        self.assertEqual(code, 1)
        self.assertIn("1:4:", message)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "previous\n")

    def test_missing_input(self):
        """Сообщить об отсутствующем входном файле."""
        self.prepare_paths()
        code, message = self.run_command()
        self.assertEqual(code, 1)
        self.assertIn("in.cfg", message)
        self.assertFalse(self.output.exists())

    def test_bad_output_path(self):
        """Сообщить, если выходной файл нельзя создать."""
        self.prepare_paths()
        self.input.write_text("1", encoding="utf-8")
        self.output = self.output.parent / "missing" / "out.yaml"
        code, message = self.run_command()
        self.assertEqual(code, 1)
        self.assertIn("out.yaml", message)

    def test_same_input_and_output(self):
        """Сохранить исходник, если оба пути ведут к одному файлу."""
        self.prepare_paths()
        self.input.write_text("1", encoding="utf-8")
        self.output = self.input
        code, message = self.run_command()
        self.assertEqual(code, 1)
        self.assertIn("должны различаться", message)
        self.assertEqual(self.input.read_text(encoding="utf-8"), "1")
