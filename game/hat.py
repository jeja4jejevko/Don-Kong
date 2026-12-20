"""Движение и отрисовка шляп."""

import pygame


class Hat:
    """Шляпа с широкой полосой и полями."""

    SPEED = 2
    FALL_SPEED = 4

    def __init__(self, x: int, floor_y: int) -> None:
        """Размещает шляпу на платформе.

        Args:
            x: Горизонтальная координата центра шляпы.
            floor_y: Верхняя граница платформы.
        """
        self._rect = pygame.Rect(0, 0, 36, 20)
        self._rect.midbottom = (x, floor_y)
        self._direction = 1

    @property
    def rect(self) -> pygame.Rect:
        """Возвращает копию границ шляпы для проверки столкновений."""
        return self._rect.copy()

    def update(
        self, width: int, platforms: tuple[pygame.Rect, ...] = (),
        speed: int = SPEED,
    ) -> None:
        """Сдвигает шляпу, разворачивает у стены и проверяет опору.

        Args:
            width: Ширина игрового окна в пикселях.
            platforms: Платформы уровня, расположенные снизу вверх.
            speed: Горизонтальная скорость в пикселях за кадр.
        """
        self._rect.x += speed * self._direction
        if self._rect.right >= width:
            self._rect.right = width
            self._direction = -1
        elif self._rect.left <= 0:
            self._rect.left = 0
            self._direction = 1

        if platforms:
            bottom = self._rect.bottom
            self._rect.bottom += self.FALL_SPEED
            for platform in reversed(platforms):
                if (bottom <= platform.top <= self._rect.bottom
                        and platform.left <= self._rect.centerx
                        < platform.right):
                    self._rect.bottom = platform.top
                    break

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует тулью, ленту и поля шляпы.

        Args:
            screen: Поверхность игрового окна.
        """
        x, y = self._rect.topleft
        felt = (204, 76, 80)
        ribbon = (255, 215, 83)

        pygame.draw.rect(screen, felt, (x + 8, y, 20, 15), 0, 4)
        pygame.draw.rect(screen, ribbon, (x + 8, y + 10, 20, 5))
        pygame.draw.rect(screen, felt, (x, y + 15, 36, 5), 0, 2)
