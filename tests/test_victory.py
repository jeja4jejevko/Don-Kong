"""Проверки условия победы."""

import unittest
from unittest.mock import patch

import pygame

from game.game import Game
from game.hat import Hat


class TestVictory(unittest.TestCase):
    def setUp(self) -> None:
        with patch.dict("os.environ", SDL_VIDEODRIVER="dummy",
                        SDL_AUDIODRIVER="dummy"):
            self.addCleanup(pygame.quit)
            with patch("game.game.Results"):
                self.game = Game()
            self.game.in_menu = False

    def test_cat_on_top_platform(self) -> None:
        game = self.game
        top = game.level.platforms[-1]
        self.assertEqual(game.cat.rect.bottom, top.top)
        self.assertLessEqual(game.cat.rect.right, top.right)
        game.update()
        self.assertFalse(game.won)

    def test_contact_stops_gameplay(self) -> None:
        game = self.game
        game.player.rect.right = game.cat.rect.left
        game.player.rect.bottom = game.cat.rect.bottom
        game.update()
        self.assertFalse(game.won)
        game.player.rect.x += 1
        game.update()
        self.assertTrue(game.won)

        positions = [hat.rect.copy() for hat in game._hats]
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        game.handle_events()
        game.update()
        self.assertTrue(game.player.on_ground)
        self.assertEqual([hat.rect for hat in game._hats], positions)

    def test_last_hit_prevents_victory(self) -> None:
        game = self.game
        game.stats._lives = 1
        game.player.rect.midbottom = game.cat.rect.midbottom
        game._hats = (Hat(*game.cat.rect.midbottom),)
        game.update()
        self.assertEqual(game.stats.lives, 0)
        self.assertFalse(game.won)

    def test_result_draws_title_and_score(self) -> None:
        """Проверяет заголовок и итоговый счёт для обоих исходов."""
        game = self.game
        game.stats._score = 100
        score = game._score_font.render("Очки: 100", True, (235, 235, 245))
        for won, lives, title, rgb in (
            (True, 3, "Победа!", (100, 255, 225)),
            (False, 0, "Поражение", (255, 135, 110)),
        ):
            game.won, game.stats._lives = won, lives
            game.draw()
            self._assert_label(game._title_font.render(title, True, rgb), 148)
            self._assert_label(score, 216)

    def _assert_label(self, label: pygame.Surface, y: int) -> None:
        rect = label.get_rect(center=(self.game.screen.get_width() // 2, y))
        x, y = pygame.mask.from_surface(label, 254).outline()[0]
        self.assertEqual(self.game.screen.get_at((rect.x + x, rect.y + y)),
                         label.get_at((x, y)))

    def test_game_draws_level_and_current_counters(self) -> None:
        game = self.game
        game.stats._lives, game.stats._score = 2, 100
        game.draw()
        self.assertEqual(game.screen.get_at((400, 575))[:3], (93, 162, 200))
        text = "Жизни: 2    Очки: 100"
        label = game._score_font.render(text, True, (235, 235, 245))
        self._assert_label(label, 12 + label.get_height() // 2)

    def test_cat_drawing(self) -> None:
        """Рисунок кота совпадает с границами цели."""
        cat = self.game.cat
        screen = pygame.Surface(self.game.screen.get_size(), pygame.SRCALPHA)
        cat.draw(screen)
        self.assertEqual(screen.get_bounding_rect(), cat.rect)
