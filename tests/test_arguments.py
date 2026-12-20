"""Проверки параметров запуска."""

import runpy
import unittest
from unittest.mock import patch

from main import parse_args


class TestArguments(unittest.TestCase):
    def test_defaults(self) -> None:
        args = parse_args([])
        self.assertEqual((args.player, args.difficulty), ("", "normal"))

    def test_settings(self) -> None:
        args = parse_args(["--player", "Анна Fox", "--difficulty", "hard"])
        self.assertEqual((args.player, args.difficulty), ("Анна Fox", "hard"))

    def test_invalid_arguments(self) -> None:
        for option in (["--difficulty", "expert"], ["--player", "A" * 17]):
            with self.subTest(option=option), patch("sys.stderr"):
                with self.assertRaises(SystemExit) as error:
                    parse_args(option)
                self.assertEqual(error.exception.code, 2)

    def test_launch(self) -> None:
        """Точка входа передаёт настройки игре и запускает цикл."""
        argv = ["main.py", "--player", "Анна", "--difficulty", "hard"]
        with patch("sys.argv", argv), patch("game.game.Game") as game:
            runpy.run_module("main", run_name="__main__")
        game.assert_called_once_with(player="Анна", difficulty="hard")
        game.return_value.run.assert_called_once_with()
