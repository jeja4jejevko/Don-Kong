"""Проверки положения и отрисовки персонажа."""

import unittest

import pygame

from game.player import Player


class TestPlayer(unittest.TestCase):
    def test_feet_on_platform(self) -> None:
        """Нижняя граница персонажа совпадает с верхом платформы."""
        player = Player(100, 200)
        self.assertEqual(player.rect.midbottom, (100, 200))

    def test_draw_at_current_position(self) -> None:
        """Рисунок следует за прямоугольником персонажа."""
        screen = pygame.Surface((300, 300), pygame.SRCALPHA)
        player = Player(100, 200)
        player.rect.move_ip(50, -30)
        player.draw(screen)
        self.assertEqual(screen.get_bounding_rect(), player.rect)
