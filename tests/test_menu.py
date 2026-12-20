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

    def test_difficulty_arrows(self) -> None:
        """Стрелки переключают сложность по кругу в обе стороны."""
        for key, expected in [(pygame.K_RIGHT, "hard"), (pygame.K_RIGHT, "easy"),
                              (pygame.K_LEFT, "hard")]:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
            self.game.handle_events()
            self.assertEqual(self.game.difficulty, expected)

    def test_menu_highlight(self) -> None:
        """Подсветка переходит с одной кнопки на другую."""
        game = self.game
        point = (game._start.left + 12, game._start.centery)
        with patch("pygame.mouse.get_pos", return_value=game._start.center):
            game.draw()
            highlighted = game.screen.get_at(point)
        with patch("pygame.mouse.get_pos", return_value=game._exit.center):
            game.draw()
        self.assertNotEqual(game.screen.get_at(point), highlighted)
        self.assertEqual(game.screen.get_at((point[0], game._exit.centery)), highlighted)

    def test_long_name_fits_field(self) -> None:
        """Даже широкие буквы не выходят за границы поля."""
        game = self.game
        game._name = "W" * 16
        box = game._name_box
        for font in (game._score_font, pygame.font.Font(None, 52)):
            game._score_font = font
            game.draw()
            row = game.screen.subsurface((0, box.top + 6, game.screen.get_width(),
                                          box.height - 12)).copy()
            row.set_colorkey((20, 20, 30))
            bounds = row.get_bounding_rect()
            self.assertEqual((bounds.left, bounds.right), (box.left, box.right))
            self.assertTrue(row.subsurface((box.left + 4, 0, box.width - 8,
                                            row.get_height())).get_bounding_rect())

    def test_close_window(self) -> None:
        """После первого кадра закрытие окна завершает цикл и Pygame."""
        quit_event = pygame.event.Event(pygame.QUIT)
        with patch("pygame.event.get", side_effect=[[], [quit_event]]):
            self.game.run()
        self.assertFalse(self.game.running)
        self.assertFalse(pygame.get_init())

    def test_jump_after_start(self) -> None:
        """Пробел после запуска начинает прыжок."""
        for key in (pygame.K_RETURN, pygame.K_SPACE):
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
        self.game.handle_events()
        self.assertFalse(self.game.player.on_ground)
        self.assertLess(self.game.player.velocity_y, 0)
