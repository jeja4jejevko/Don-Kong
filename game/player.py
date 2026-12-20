"""Игровой персонаж."""

import pygame


class Player:
    """Робот с оранжевым корпусом и светящимися глазами."""

    SPEED = 4
    JUMP_SPEED = 10
    GRAVITY = 1

    def __init__(self, x: int, floor_y: int) -> None:
        """Ставит робота на платформу с верхней границей floor_y."""
        self.rect = pygame.Rect(0, 0, 28, 40)
        self.rect.midbottom = (x, floor_y)
        self.velocity_y = 0
        self.on_ground = True

    def jump(self) -> None:
        """Начинает прыжок, только если робот стоит на платформе."""
        if self.on_ground:
            self.velocity_y = -self.JUMP_SPEED
            self.on_ground = False

    def update(
        self, direction: int, platforms: tuple[pygame.Rect, ...], width: int
    ) -> None:
        """Перемещает робота на один кадр. Направление задаётся от -1 до 1."""
        self.rect.x += direction * self.SPEED
        self.rect.x = max(0, min(self.rect.x, width - self.rect.width))

        previous_bottom = self.rect.bottom
        self.velocity_y += self.GRAVITY
        self.rect.y += self.velocity_y
        self.on_ground = False

        # При падении ищем верхнюю границу, которую пересекли ноги.
        for platform in platforms:
            if self.rect.right <= platform.left or self.rect.left >= platform.right:
                continue
            if previous_bottom <= platform.top <= self.rect.bottom:
                self.rect.bottom = platform.top
                self.velocity_y = 0
                self.on_ground = True

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует робота относительно левого верхнего угла его прямоугольника."""
        x, y = self.rect.topleft
        orange = (255, 135, 56)
        metal = (203, 218, 234)
        light = (100, 255, 225)

        # Голова с антенной и глазами
        pygame.draw.line(screen, metal, (x + 14, y + 2), (x + 14, y + 6), 2)
        pygame.draw.circle(screen, light, (x + 14, y + 2), 2)
        pygame.draw.rect(screen, orange, (x + 2, y + 6, 24, 15), 0, 4)
        pygame.draw.rect(screen, (30, 40, 60), (x + 5, y + 9, 19, 9), 0, 3)
        for offset in (11, 19):
            pygame.draw.rect(screen, light, (x + offset, y + 11, 3, 5))

        # Корпус, руки и ноги
        pygame.draw.rect(screen, orange, (x + 6, y + 22, 16, 13))
        pygame.draw.rect(screen, light, (x + 11, y + 25, 6, 3))
        for offset in (0, 23):
            pygame.draw.rect(screen, metal, (x + offset, y + 23, 5, 10))
        for offset in (4, 16):
            pygame.draw.rect(screen, metal, (x + offset, y + 35, 8, 5))
