"""Проверки отрисовки босса и шляп."""

import unittest
from unittest.mock import patch

import pygame

from game.boss import Boss
from game.game import FPS, Game, WIDTH
from game.hat import Hat


class TestFigures(unittest.TestCase):
    """Проверяет отрисовку фигур без игрового окна."""

    def setUp(self) -> None:
        """Создаёт отдельную прозрачную поверхность для каждого теста."""
        self.screen = pygame.Surface((200, 150), pygame.SRCALPHA)

    def test_boss_stands_on_platform(self) -> None:
        """Проверяет габариты отрисованного босса."""
        Boss(90, 100).draw(self.screen)
        self.assertEqual(
            self.screen.get_bounding_rect().midbottom, (90, 100)
        )

    def test_hat_stands_on_platform(self) -> None:
        """Проверяет, что поля шляпы прилегают к платформе."""
        Hat(120, 80).draw(self.screen)
        self.assertEqual(
            self.screen.get_bounding_rect().midbottom, (120, 80)
        )

    def test_hat_has_wider_brim(self) -> None:
        """Проверяет, что поля шире тульи."""
        Hat(120, 80).draw(self.screen)
        crown = self.screen.subsurface((0, 60, 200, 15))
        brim = self.screen.subsurface((0, 75, 200, 5))
        self.assertGreater(
            brim.get_bounding_rect().width, crown.get_bounding_rect().width
        )

    def test_hat_moves_right_at_start(self) -> None:
        """Проверяет движение вправо на прежней высоте."""
        hat = Hat(90, 100)
        hat.update(self.screen.get_width())
        hat.draw(self.screen)
        self.assertEqual(self.screen.get_bounding_rect().midbottom, (92, 100))

    def test_hat_stops_at_right_wall(self) -> None:
        """Проверяет, что поля шляпы не выходят за правый край."""
        hat = Hat(181, 100)
        hat.update(200)
        screen = pygame.Surface((220, 150), pygame.SRCALPHA)
        hat.draw(screen)
        self.assertEqual(screen.get_bounding_rect().right, 200)

    def test_hat_turns_left_at_right_wall(self) -> None:
        """Проверяет движение влево после касания правого края."""
        hat = Hat(180, 100)
        hat.update(200)
        hat.update(200)
        hat.draw(self.screen)
        self.assertEqual(self.screen.get_bounding_rect().right, 198)

    def test_hat_turns_right_at_left_wall(self) -> None:
        """Проверяет движение вправо после касания левого края."""
        hat = Hat(181, 100)
        for _ in range(84):
            hat.update(200)
        hat.draw(self.screen)
        self.assertEqual(self.screen.get_bounding_rect().left, 2)

    def test_hat_falls_and_continues_on_lower_floor(self) -> None:
        """Проверяет падение после потери опоры и движение внизу."""
        platforms = (pygame.Rect(0, 100, 200, 8),
                     pygame.Rect(0, 80, 120, 8))
        hat = Hat(118, 80)
        hat.update(200, platforms)
        self.assertEqual(hat.rect.midbottom, (120, 84))
        for _ in range(5):
            hat.update(200, platforms)
        self.assertEqual(hat.rect.midbottom, (130, 100))

    def test_hat_lifecycle(self) -> None:
        """Проверяет исчезновение у выхода и выпуск новой шляпы."""
        with patch.dict("os.environ", SDL_VIDEODRIVER="dummy",
                        SDL_AUDIODRIVER="dummy"):
            self.addCleanup(pygame.quit)
            game = Game()
            platforms = game.level.platforms
            game._hats = (Hat(WIDTH - 19, platforms[0].top),)
            for _ in range(3 * FPS - 1):
                game._update_hats(platforms)
            self.assertEqual(game._hats, ())
            game._update_hats(platforms)
            self.assertEqual(
                game._hats[0].rect.midbottom, (146, platforms[-1].top)
            )
