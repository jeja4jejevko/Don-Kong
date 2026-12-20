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

    def test_victory_draws_result(self) -> None:
        """Проверяет переключение на итоговый экран по флагу победы."""
        self.game.won = True
        with patch.object(self.game, "_draw_result") as draw_result:
            self.game.draw()
        draw_result.assert_called_once_with()

    def test_defeat_draws_result(self) -> None:
        """Проверяет переключение на итоговый экран при нуле жизней."""
        self.game.stats._lives = 0
        with patch.object(self.game, "_draw_result") as draw_result:
            self.game.draw()
        draw_result.assert_called_once_with()

    def test_cat_drawing(self) -> None:
        """Рисунок кота совпадает с границами цели."""
        cat = self.game.cat
        screen = pygame.Surface(self.game.screen.get_size(), pygame.SRCALPHA)
        cat.draw(screen)
        self.assertEqual(screen.get_bounding_rect(), cat.rect)
