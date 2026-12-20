"""Учёт жизней и очков игрока."""

import pygame

from game.hat import Hat


class GameStats:
    """Хранит результат текущей игры и учитывает встречи со шляпами."""

    def __init__(self) -> None:
        """Начинает игру с тремя жизнями и нулём очков."""
        self._lives = 3
        self._score = 0
        self._touching = False
        self._approaches: dict[Hat, int] = {}
        self._above: set[Hat] = set()
        self._resolved: set[Hat] = set()

    @property
    def lives(self) -> int:
        """Возвращает число оставшихся жизней."""
        return self._lives

    @property
    def score(self) -> int:
        """Возвращает набранные очки."""
        return self._score

    @staticmethod
    def _side(player: pygame.Rect, hat: pygame.Rect) -> int:
        """Возвращает сторону шляпы, на которой целиком находится игрок.

        Args:
            player: Границы игрока.
            hat: Границы шляпы.

        Returns:
            Число -1 слева, 1 справа или 0 при перекрытии по горизонтали.
        """
        if player.right <= hat.left:
            return -1
        if player.left >= hat.right:
            return 1
        return 0

    def start_jump(
        self, player: pygame.Rect, hats: tuple[Hat, ...],
    ) -> None:
        """Запоминает положение игрока относительно шляп при отталкивании.

        Args:
            player: Границы игрока до начала движения.
            hats: Шляпы на уровне.
        """
        for hat in hats:
            bounds = hat.rect
            side = self._side(player, bounds)
            if side and bounds.bottom == player.bottom:
                self._approaches[hat] = side

    def update(
        self,
        player: pygame.Rect,
        hats: tuple[Hat, ...],
        jump_floor: int | None,
    ) -> None:
        """Обновляет жизни и очки после движения игрока и шляп.

        Args:
            player: Текущие границы игрока.
            hats: Шляпы на уровне.
            jump_floor: Высота платформы отталкивания или None вне прыжка.
        """
        if self._lives == 0:
            return

        if jump_floor is None:
            self._approaches.clear()
            self._above.clear()
            self._resolved.clear()

        touching = False
        for hat in hats:
            bounds = hat.rect
            if player.colliderect(bounds):
                touching = True
                if jump_floor is not None:
                    self._resolved.add(hat)
            elif jump_floor == bounds.bottom and hat not in self._resolved:
                self._check_pass(player, hat, bounds)

        if touching and not self._touching:
            self._lives -= 1
        self._touching = touching

    def _check_pass(
        self, player: pygame.Rect, hat: Hat, bounds: pygame.Rect,
    ) -> None:
        """Начисляет очки за полный переход на другую сторону шляпы.

        Args:
            player: Границы игрока.
            hat: Шляпа, которую перепрыгивает игрок.
            bounds: Текущие границы шляпы.
        """
        side = self._side(player, bounds)
        if side == 0:
            if player.bottom <= bounds.top and hat in self._approaches:
                self._above.add(hat)
            return

        if hat in self._above and side != self._approaches[hat]:
            self._score += 100
            self._resolved.add(hat)
        self._approaches[hat] = side
        self._above.discard(hat)
