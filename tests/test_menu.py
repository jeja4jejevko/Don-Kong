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

    def test_restart_after_victory(self) -> None:
        """Новая партия начинается с исходными позициями и счётом."""
        game = self.game
        game.in_menu = False
        start = game.player.rect.copy()
        hats = [hat.rect.copy() for hat in game._hats]
        game.stats._score = 100
        game.player.rect.midbottom = game.cat.rect.midbottom
        game.update()
        self.assertTrue(game.won)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle_events()
        self.assertFalse(game.won)
        self.assertFalse(game.in_menu)
        self.assertEqual(game.stats.score, 0)
        self.assertEqual(game.player.rect, start)
        self.assertEqual([hat.rect for hat in game._hats], hats)
        self.assertEqual(game._spawn_frames, 0)

    def test_menu_after_defeat(self) -> None:
        """После поражения можно вернуться в меню и начать с тремя жизнями."""
        game = self.game
        game.in_menu = False
        game.stats._lives = 0
        pygame.event.post(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=game._exit.center
        ))
        game.handle_events()
        self.assertTrue(game.in_menu)
        self.assertTrue(game.running)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle_events()
        self.assertFalse(game.in_menu)
        self.assertEqual(game.stats.lives, 3)
