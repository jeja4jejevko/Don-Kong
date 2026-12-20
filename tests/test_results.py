"""Проверки истории игр во временной папке."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame

from game.game import Game
from game.hat import Hat
from game.results import Results


class TestResults(unittest.TestCase):
    def setUp(self) -> None:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "results" / "results.json"
        target = patch("game.results.RESULTS_FILE", self.path)
        target.start()
        self.addCleanup(target.stop)

    def history(self) -> list:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def test_restart_counts_each_round_once(self) -> None:
        with patch.dict("os.environ", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"):
            self.addCleanup(pygame.quit)
            game = Game("Артём", "hard")
        for score in (500, 100):
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
            game.handle_events()
            game.stats._score = score
            if score == 500:
                self.assertFalse(self.path.exists())
                game.player.rect.midbottom = game.cat.rect.midbottom
            else:
                game.stats._lives = 1
                game._hats = (Hat(*game.player.rect.midbottom),)
            game.update()
            game.update()
        session, = self.history()
        self.assertEqual(session["player"], "Артём")
        self.assertEqual(session["difficulty"], "hard")
        self.assertEqual(session["attempts"], 2)
        self.assertEqual((session["wins"], session["losses"]), (1, 1))
        self.assertEqual((session["score"], session["best_score"]), (600, 500))
        self.assertEqual((session["last_result"], session["lives_left"]), ("loss", 0))

    def test_settings_and_new_launch(self) -> None:
        results = Results()
        for name, mode in [("A", "easy"), ("B", "easy"), ("B", "hard")]:
            results.start(name, mode)
            results.finish(100, 2, True)
        previous = self.history()
        self.assertEqual(len(previous), 3)
        results = Results()
        results.start("B", "hard")
        self.assertEqual(self.history(), previous)
        results.finish(0, 0, False)
        self.assertEqual(self.history()[:-1], previous)

    def test_damaged_file_is_preserved(self) -> None:
        self.path.parent.mkdir()
        self.path.write_text("[", encoding="utf-8")
        results = Results()
        results.start("A", "normal")
        with patch("builtins.print") as warning:
            results.finish(100, 2, True)
        warning.assert_called_once()
        self.assertEqual(self.path.read_text(encoding="utf-8"), "[")

    def test_wrong_json_structure(self) -> None:
        """Словарь вместо списка нельзя затирать новой записью."""
        self.path.parent.mkdir()
        original = '{"player": "Анна"}'
        self.path.write_text(original, encoding="utf-8")
        results = Results()
        results.start("Анна", "easy")
        with patch("builtins.print") as warning:
            results.finish(100, 2, True)
        warning.assert_called_once()
        self.assertEqual(self.path.read_text(encoding="utf-8"), original)
