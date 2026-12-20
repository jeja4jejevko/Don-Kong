"""Проверки главного меню."""

import unittest
from unittest.mock import patch

import pygame

from game.game import FPS, Game


class TestMenu(unittest.TestCase):
    def setUp(self) -> None:
        with patch.dict("os.environ", SDL_VIDEODRIVER="dummy",
                        SDL_AUDIODRIVER="dummy"):
            self.addCleanup(pygame.quit)
            with patch("game.game.Results"):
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

    def test_difficulty(self) -> None:
        """Выбор влияет на начальные и новые шляпы даже после перезапуска."""
        game = self.game
        self.assertEqual(game.difficulty, "normal")
        for name, speed, seconds in (("easy", 1, 7), ("normal", 2, 3), ("hard", 3, 2)):
            with self.subTest(name=name):
                pygame.event.post(pygame.event.Event(
                    pygame.MOUSEBUTTONDOWN, button=1, pos=game._options[name].center
                ))
                game.handle_events()
                game._reset_round()
                self.assertEqual(game.difficulty, name)
                platforms = game.level.platforms
                start = game._hats[0].rect.x
                game._update_hats(platforms)
                self.assertEqual(game._hats[0].rect.x, start + speed)
                for _ in range(seconds * FPS - 2):
                    game._update_hats(platforms)
                self.assertEqual(len(game._hats), 3)
                game._update_hats(platforms)
                self.assertEqual(len(game._hats), 4)
                new_hat = game._hats[-1]
                x = new_hat.rect.x
                game._update_hats(platforms)
                self.assertEqual(new_hat.rect.x, x + speed)

    def test_player_name(self) -> None:
        """Имя редактируется в меню и сохраняется при перезапуске."""
        game = self.game
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text=" Артём FoxX"))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text="wasd"))
        game.handle_events()
        self.assertEqual(game.player_name, "Артём Fox")
        game.won = True
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle_events()
        self.assertEqual(game.player_name, "Артём Fox")

    def test_empty_and_long_name(self) -> None:
        """Пустое имя заменяется стандартным, длинное ограничено."""
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text="   "))
        self.game.handle_events()
        self.assertEqual(self.game.player_name, "Игрок")
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text="W" * 20))
        self.game.handle_events()
        self.assertEqual(self.game.player_name, "W" * 16)
