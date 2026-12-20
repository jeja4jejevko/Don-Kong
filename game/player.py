"""Игровой персонаж."""

import pygame


class Player:
    """Робот с оранжевым корпусом и светящимися глазами."""

    SPEED = 4
    CLIMB_SPEED = 3
    JUMP_SPEED = 10
    GRAVITY = 1

    def __init__(self, x: int, floor_y: int) -> None:
        """Ставит робота на платформу с верхней границей floor_y."""
        self.rect = pygame.Rect(0, 0, 28, 40)
        self.rect.midbottom = (x, floor_y)
        self.velocity_y = 0
        self.on_ground = True
        self.ladder: pygame.Rect | None = None
        self._jump_floor: int | None = None

    @property
    def jump_floor(self) -> int | None:
        """Возвращает высоту платформы, с которой начался прыжок."""
        return self._jump_floor

    def jump(self) -> None:
        """Начинает прыжок, только если робот стоит на платформе."""
        if self.on_ground:
            self._jump_floor = self.rect.bottom
            self.velocity_y = -self.JUMP_SPEED
            self.on_ground = False

    def _climb(self, vertical: int, ladders: tuple[pygame.Rect, ...]) -> bool:
        """Возвращает True, если в этом кадре робот занят подъёмом или спуском."""
        if self.ladder is None and vertical and self.on_ground:
            for ladder in ladders:
                start = ladder.bottom if vertical < 0 else ladder.top
                if (self.rect.bottom == start
                        and ladder.left <= self.rect.centerx < ladder.right):
                    self.ladder = ladder
                    self.rect.centerx = ladder.centerx
                    self.on_ground = False
                    break

        if self.ladder is None:
            return False

        self.rect.bottom += vertical * self.CLIMB_SPEED
        if self.rect.bottom <= self.ladder.top:
            self.rect.bottom = self.ladder.top
        elif self.rect.bottom >= self.ladder.bottom:
            self.rect.bottom = self.ladder.bottom
        else:
            return True

        self.ladder = None
        self.on_ground = True
        return True

    def update(
        self,
        direction: int,
        platforms: tuple[pygame.Rect, ...],
        width: int,
        vertical: int = 0,
        ladders: tuple[pygame.Rect, ...] = (),
    ) -> None:
        """Обновляет положение за кадр. Вверх соответствует -1, вниз 1."""
        if self._climb(vertical, ladders):
            self._jump_floor = None
            return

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
                self._jump_floor = None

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
