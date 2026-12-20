"""Проверки жизней и очков игрока."""

import unittest

import pygame

from game.hat import Hat
from game.stats import GameStats


class TestGameStats(unittest.TestCase):
    """Проверяет результат столкновений и прыжков."""

    def setUp(self) -> None:
        """Создаёт новый счёт и шляпу на платформе."""
        self.stats = GameStats()
        self.hats = (Hat(100, 120),)
        self.player = pygame.Rect(28, 80, 28, 40)

    def test_initial_lives(self) -> None:
        """Проверяет запас жизней в начале игры."""
        self.assertEqual(self.stats.lives, 3)

    def test_initial_score(self) -> None:
        """Проверяет счёт в начале игры."""
        self.assertEqual(self.stats.score, 0)

    def test_continuous_contact_costs_one_life(self) -> None:
        """Проверяет, что кадры одного контакта не снимают новые жизни."""
        self.player.centerx = 100
        for _ in range(5):
            self.stats.update(self.player, self.hats, None)
        self.assertEqual(self.stats.lives, 2)

    def test_lives_do_not_drop_below_zero(self) -> None:
        """Проверяет, что раздельные контакты исчерпывают запас жизней."""
        for _ in range(4):
            self.player.centerx = 100
            self.stats.update(self.player, self.hats, None)
            self.player.centerx = 42
            self.stats.update(self.player, self.hats, None)
        self.assertEqual(self.stats.lives, 0)

    def test_jump_over_hat_earns_points_once(self) -> None:
        """Проверяет завершённый прыжок и отсутствие повторного начисления."""
        self.stats.start_jump(self.player, self.hats)
        for x in (100, 136, 100, 42):
            self.player.midbottom = (x, 95)
            self.stats.update(self.player, self.hats, 120)
        self.assertEqual(self.stats.score, 100)

    def test_return_to_same_side_earns_no_points(self) -> None:
        """Проверяет прыжок, завершившийся с исходной стороны."""
        self.stats.start_jump(self.player, self.hats)
        for x in (100, 42):
            self.player.midbottom = (x, 95)
            self.stats.update(self.player, self.hats, 120)
        self.assertEqual(self.stats.score, 0)

    def test_crossing_without_jump_earns_no_points(self) -> None:
        """Проверяет, что пролёт над шляпой вне прыжка не даёт очков."""
        for x in (42, 100, 136):
            self.player.midbottom = (x, 95)
            self.stats.update(self.player, self.hats, None)
        self.assertEqual(self.stats.score, 0)

    def test_jump_on_higher_floor_earns_no_points(self) -> None:
        """Проверяет шляпу на другом ярусе."""
        self.player.bottom = 70
        self.stats.start_jump(self.player, self.hats)
        for x in (42, 100, 136):
            self.player.midbottom = (x, 50)
            self.stats.update(self.player, self.hats, 70)
        self.assertEqual(self.stats.score, 0)

    def test_collision_during_jump_prevents_points(self) -> None:
        """Проверяет прыжок, в котором игрок задел шляпу."""
        self.stats.start_jump(self.player, self.hats)
        for position in ((90, 110), (100, 95), (136, 95)):
            self.player.midbottom = position
            self.stats.update(self.player, self.hats, 120)
        self.assertEqual(self.stats.score, 0)
