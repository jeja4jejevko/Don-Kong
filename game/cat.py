"""Кот на верхней платформе."""

import pygame


class Cat:
    """Сидящий кот, до которого нужно добраться."""

    def __init__(self, x: int, floor_y: int) -> None:
        """Ставит кота на платформу."""
        self.rect = pygame.Rect(0, 0, 36, 34)
        self.rect.midbottom = (x, floor_y)

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует кота с поднятым хвостом и бирюзовым ошейником."""
        x, y = self.rect.topleft
        fur = (250, 241, 220)
        pink = (255, 143, 156)
        dark = (32, 35, 54)

        # Хвост и туловище
        pygame.draw.lines(screen, fur, False, [
            (x + 22, y + 31), (x + 33, y + 31),
            (x + 33, y + 19), (x + 30, y + 19),
        ], 5)
        pygame.draw.ellipse(screen, fur, (x + 4, y + 15, 23, 19))
        pygame.draw.rect(screen, (57, 214, 196), (x + 6, y + 18, 17, 4))
        pygame.draw.circle(screen, (255, 188, 54), (x + 12, y + 22), 2)

        # Уши и мордочка
        for ear, side in ((x, 1), (x + 25, -1)):
            pygame.draw.polygon(screen, fur, [
                (ear, y), (ear, y + 11), (ear + side * 11, y + 8),
            ])
        pygame.draw.rect(screen, fur, (x, y + 6, 26, 14), border_radius=6)
        for eye in (x + 6, x + 17):
            pygame.draw.rect(screen, dark, (eye, y + 10, 3, 5))
        pygame.draw.rect(screen, pink, (x + 11, y + 15, 4, 2))
