"""Проверки параметров запуска."""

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
