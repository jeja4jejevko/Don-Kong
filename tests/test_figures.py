"""Проверки отрисовки босса и шляп."""

import unittest

import pygame

from game.boss import Boss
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
