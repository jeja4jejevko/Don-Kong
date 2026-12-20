"""Отрисовка босса."""

import pygame


class Boss:
    """Робот с двумя глазами и широкими руками."""

    def __init__(self, x: int, floor_y: int) -> None:
        """Размещает босса на платформе.

        Args:
            x: Горизонтальная координата центра босса.
            floor_y: Верхняя граница платформы.
        """
        self._rect = pygame.Rect(0, 0, 72, 60)
        self._rect.midbottom = (x, floor_y)

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует босса простыми фигурами.

        Args:
            screen: Поверхность игрового окна.
        """
        x, y = self._rect.topleft
        armor = (146, 95, 190)
        metal = (207, 183, 226)
        visor = (37, 26, 54)
        eyes = (255, 215, 83)

        pygame.draw.rect(screen, armor, (x + 14, y, 44, 30))
        pygame.draw.rect(screen, visor, (x + 19, y + 7, 34, 14))
        for offset in (28, 44):
            pygame.draw.circle(screen, eyes, (x + offset, y + 14), 3)

        pygame.draw.rect(screen, armor, (x + 14, y + 31, 44, 20))
        for offset in (0, 58):
            pygame.draw.rect(screen, metal, (x + offset, y + 31, 14, 17))
        for offset in (14, 42):
            pygame.draw.rect(screen, metal, (x + offset, y + 51, 16, 9))
