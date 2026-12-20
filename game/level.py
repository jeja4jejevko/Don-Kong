"""Геометрия и отрисовка уровня."""

import pygame


class Level:
    """Хранит платформы и лестницы одного экрана."""

    def __init__(self) -> None:
        """Создаёт уровень для окна 800 на 600 пикселей."""
        self._platforms = (
            pygame.Rect(0, 568, 800, 16),
            pygame.Rect(76, 456, 724, 16),
            pygame.Rect(0, 344, 724, 16),
            pygame.Rect(76, 232, 724, 16),
            pygame.Rect(0, 120, 724, 16),
        )
        self._ladders = (
            pygame.Rect(624, 456, 28, 112),
            pygame.Rect(184, 344, 28, 112),
            pygame.Rect(624, 232, 28, 112),
            pygame.Rect(184, 120, 28, 112),
        )

    @property
    def platforms(self) -> tuple[pygame.Rect, ...]:
        """Возвращает копии платформ снизу вверх.

        Returns:
            Прямоугольники платформ.
        """
        return tuple(platform.copy() for platform in self._platforms)

    @property
    def ladders(self) -> tuple[pygame.Rect, ...]:
        """Возвращает копии лестниц снизу вверх.

        Returns:
            Прямоугольники лестниц.
        """
        return tuple(ladder.copy() for ladder in self._ladders)

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует лестницы и платформы.

        Args:
            screen: Поверхность игрового окна.
        """
        ladder_color = (232, 180, 90)
        platform_color = (93, 162, 200)

        for ladder in self._ladders:
            left = ladder.left + 2
            right = ladder.right - 3
            pygame.draw.line(
                screen, ladder_color, (left, ladder.top),
                (left, ladder.bottom), 3,
            )
            pygame.draw.line(
                screen, ladder_color, (right, ladder.top),
                (right, ladder.bottom), 3,
            )
            for y in range(ladder.top + 8, ladder.bottom, 12):
                pygame.draw.line(
                    screen, ladder_color, (left, y), (right, y), 2,
                )

        for platform in self._platforms:
            pygame.draw.rect(screen, platform_color, platform)
