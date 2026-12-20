"""Проверки геометрии и отрисовки уровня."""

import unittest

import pygame

from game.level import Level


class TestLevel(unittest.TestCase):
    """Проверяет уровень без открытия игрового окна."""

    def setUp(self) -> None:
        """Создаёт отдельный уровень для каждой проверки."""
        self.level = Level()

    def test_platforms_fit_on_screen(self) -> None:
        """Проверяет границы платформ."""
        screen = pygame.Rect(0, 0, 800, 600)
        for platform in self.level.platforms:
            with self.subTest(platform=platform):
                self.assertTrue(screen.contains(platform))

    def test_upper_platforms_leave_alternating_gaps(self) -> None:
        """Проверяет проход у края каждой верхней платформы."""
        for index, platform in enumerate(self.level.platforms[1:]):
            with self.subTest(index=index):
                gap = platform.left if index % 2 == 0 else (
                    800 - platform.right
                )
                self.assertGreaterEqual(gap, 40)

    def test_ladders_reach_both_platforms(self) -> None:
        """Проверяет, что лестницы соединяют соседние ярусы."""
        platforms = self.level.platforms
        self.assertEqual(len(self.level.ladders), len(platforms) - 1)
        for index, ladder in enumerate(self.level.ladders):
            lower = platforms[index]
            upper = platforms[index + 1]
            with self.subTest(ladder=ladder):
                self.assertEqual(ladder.top, upper.top)
                self.assertEqual(ladder.bottom, lower.top)
                self.assertGreaterEqual(
                    ladder.left, max(lower.left, upper.left)
                )
                self.assertLessEqual(
                    ladder.right, min(lower.right, upper.right)
                )

    def test_platform_copy_does_not_change_level(self) -> None:
        """Проверяет, что внешнее изменение не сдвигает платформу."""
        platform = self.level.platforms[0]
        original_x = platform.x
        platform.x += 10
        self.assertEqual(self.level.platforms[0].x, original_x)

    def test_draw_changes_platform_pixel(self) -> None:
        """Проверяет, что платформа видна на поверхности."""
        screen = pygame.Surface((800, 600))
        point = self.level.platforms[0].center
        background = screen.get_at(point)
        self.level.draw(screen)
        self.assertNotEqual(screen.get_at(point), background)
