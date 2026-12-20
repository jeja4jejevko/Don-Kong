"""Проверки главного меню."""

import unittest
from unittest.mock import patch

import pygame

from game.game import Game


class TestMenu(unittest.TestCase):
    def setUp(self) -> None:
        with patch.dict("os.environ", SDL_VIDEODRIVER="dummy",
                        SDL_AUDIODRIVER="dummy"):
            self.addCleanup(pygame.quit)
            self.game = Game()

    def test_start(self) -> None:
        """До нажатия кнопки шляпы стоят на месте."""
        game = self.game
        hat = game._hats[0]
        start = hat.rect.copy()
        game.update()
        self.assertEqual(hat.rect, start)
        pygame.event.post(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=game._start.center
        ))
        game.handle_events()
        game.update()
        self.assertFalse(game.in_menu)
        self.assertNotEqual(hat.rect, start)

    def test_exit(self) -> None:
        """Кнопка выхода останавливает цикл."""
        pygame.event.post(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=self.game._exit.center
        ))
        self.game.handle_events()
        self.assertFalse(self.game.running)
