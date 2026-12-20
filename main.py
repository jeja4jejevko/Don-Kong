"""Окно игры Don Kong."""

import pygame

from game.level import Level

WIDTH = 800
HEIGHT = 600
FPS = 60


def main() -> None:
    """Запускает игровой цикл до закрытия окна."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Don Kong")
    clock = pygame.time.Clock()
    level = Level()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((20, 20, 30))
        level.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
