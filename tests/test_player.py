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

    def test_walk_and_screen_edges(self) -> None:
        """Робот ходит в обе стороны и остаётся внутри окна."""
        player = Player(50, 200)
        platforms = (pygame.Rect(0, 200, 100, 16),)
        for _ in range(30):
            player.update(-1, platforms, 100)
        self.assertEqual(player.rect.left, 0)
        for _ in range(30):
            player.update(1, platforms, 100)
        self.assertEqual(player.rect.right, 100)
        self.assertEqual(player.rect.bottom, 200)

    def test_jump_and_land(self) -> None:
        """Повторный прыжок в воздухе не меняет скорость."""
        player = Player(50, 200)
        platforms = (pygame.Rect(0, 200, 100, 16),)
        player.jump()
        player.update(0, platforms, 100)
        self.assertLess(player.rect.bottom, 200)
        speed = player.velocity_y
        player.jump()
        self.assertEqual(player.velocity_y, speed)
        for _ in range(40):
            player.update(0, platforms, 100)
        self.assertTrue(player.on_ground)
        self.assertEqual(player.rect.bottom, 200)

    def test_fall_from_edge(self) -> None:
        """После схода с края робот падает на нижний ярус."""
        player = Player(50, 100)
        platforms = (pygame.Rect(0, 212, 200, 16), pygame.Rect(0, 100, 65, 16))
        for _ in range(10):
            player.update(1, platforms, 200)
        self.assertFalse(player.on_ground)
        self.assertGreater(player.rect.bottom, 100)
        for _ in range(30):
            player.update(0, platforms, 200)
        self.assertEqual(player.rect.bottom, 212)
        self.assertTrue(player.on_ground)


class TestClimbing(unittest.TestCase):
    """Проверки движения между двумя платформами."""

    def setUp(self) -> None:
        self.platforms = (pygame.Rect(0, 212, 200, 16), pygame.Rect(0, 100, 200, 16))
        self.ladder = pygame.Rect(86, 100, 28, 112)
        self.player = Player(96, 212)

    def move(self, vertical: int) -> None:
        self.player.update(0, self.platforms, 200, vertical, (self.ladder,))

    def test_climb_both_ways(self) -> None:
        for direction, floor in [(-1, 100), (1, 212)]:
            for _ in range(45):
                self.move(direction)
            self.assertEqual(self.player.rect.midbottom, (100, floor))
            self.assertTrue(self.player.on_ground)
            self.assertIsNone(self.player.ladder)

    def test_stop_and_reverse(self) -> None:
        self.move(-1)
        position = self.player.rect.midbottom
        self.assertLess(position[1], 212)
        self.move(0)
        self.assertEqual(self.player.rect.midbottom, position)
        self.move(1)
        self.assertEqual(self.player.rect.bottom, 212)

    def test_cannot_climb_away_from_ladder(self) -> None:
        self.player.rect.centerx = 30
        self.move(-1)
        self.assertEqual(self.player.rect.midbottom, (30, 212))
