"""Окно и игровой цикл Don Kong."""

import pygame

from game.boss import Boss
from game.cat import Cat
from game.hat import Hat
from game.level import Level
from game.player import Player
from game.results import Results
from game.stats import GameStats

WIDTH = 800
HEIGHT = 600
FPS = 60
MAX_NAME_LENGTH = 16

# Название, скорость шляп в пикселях за кадр и интервал в секундах.
DIFFICULTIES = {
    "easy": ("Лёгкая", 1, 7),
    "normal": ("Средняя", Hat.SPEED, 3),
    "hard": ("Сложная", 3, 2),
}


class Game:
    """Управляет окном, событиями и отрисовкой уровня."""

    def __init__(self, player: str = "", difficulty: str = "normal") -> None:
        """Создаёт окно, таймер и уровень.

        Args:
            player: Начальное имя в главном меню.
            difficulty: Начальный уровень сложности.
        """
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Don Kong")
        self.clock = pygame.time.Clock()
        self._title_font = pygame.font.SysFont("arial,dejavusans", 56)
        self._score_font = pygame.font.SysFont("arial,dejavusans", 32)
        self._name = player
        self._name_box = pygame.Rect(WIDTH // 2 - 246, 145, 492, 54)
        self.difficulty = difficulty
        self._options = {
            name: pygame.Rect(WIDTH // 2 - 246 + i * 168, 271, 156, 48)
            for i, name in enumerate(DIFFICULTIES)
        }
        self.level = Level()
        self.results = Results()
        self.running = True
        self.in_menu = True
        self._start = pygame.Rect(WIDTH // 2 - 140, 346, 280, 60)
        self._exit = self._start.move(0, 76)
        self._reset_round()

    @property
    def player_name(self) -> str:
        """Возвращает имя игрока или стандартное имя для пустого поля."""
        return self._name.strip() or "Игрок"

    def _reset_round(self) -> None:
        """Возвращает персонажей, шляпы и счёт в начальное состояние."""
        self.stats = GameStats()
        platforms = self.level.platforms
        self.player = Player(60, platforms[0].top)
        self._boss = Boss(92, platforms[-1].top)
        self.cat = Cat(platforms[-1].right - 60, platforms[-1].top)
        self.won = False
        self._spawn_frames = 0
        self._hats = (
            Hat(310, platforms[-1].top),
            Hat(470, platforms[-2].top),
            Hat(350, platforms[-3].top),
        )

    def handle_events(self) -> None:
        """Обрабатывает события окна."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.in_menu and event.type == pygame.TEXTINPUT:
                text = "".join(c for c in event.text if c.isprintable())
                self._name = (self._name + text).lstrip()[:MAX_NAME_LENGTH]
            elif self.in_menu or self.won or self.stats.lives == 0:
                pos = None
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                key = event.key if event.type == pygame.KEYDOWN else None
                if self.in_menu and pos:
                    for name, rect in self._options.items():
                        if rect.collidepoint(pos):
                            self.difficulty = name
                if self.in_menu and key == pygame.K_BACKSPACE:
                    self._name = self._name[:-1]
                elif self.in_menu and key in (pygame.K_LEFT, pygame.K_RIGHT):
                    names = list(DIFFICULTIES)
                    step = 1 if key == pygame.K_RIGHT else -1
                    index = (names.index(self.difficulty) + step) % len(names)
                    self.difficulty = names[index]
                elif key == pygame.K_RETURN or (pos and self._start.collidepoint(pos)):
                    if self.won or self.stats.lives == 0:
                        self._reset_round()
                    self.results.start(self.player_name, self.difficulty)
                    self.in_menu = False
                elif key == pygame.K_ESCAPE or (pos and self._exit.collidepoint(pos)):
                    if self.in_menu:
                        self.running = False
                    else:
                        self.in_menu = True
            elif (
                event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
                and self.player.on_ground
            ):
                self.stats.start_jump(self.player.rect, self._hats)
                self.player.jump()

    def update(self) -> None:
        """Определяет направление по нажатым клавишам и обновляет игрока."""
        if self.in_menu or self.won or self.stats.lives == 0:
            return

        keys = pygame.key.get_pressed()
        left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        up = keys[pygame.K_UP] or keys[pygame.K_w]
        down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        platforms = self.level.platforms
        self.player.update(
            right - left, platforms, WIDTH,
            vertical=down - up, ladders=self.level.ladders,
        )
        self._update_hats(platforms)
        self.stats.update(self.player.rect, self._hats, self.player.jump_floor)
        if self.stats.lives > 0 and self.player.rect.colliderect(self.cat.rect):
            self.won = True
        if self.won or self.stats.lives == 0:
            self.results.finish(self.stats.score, self.stats.lives, self.won)

    def _update_hats(self, platforms: tuple[pygame.Rect, ...]) -> None:
        """Перемещает шляпы, убирает дошедшие до выхода и выпускает новые."""
        _, speed, interval = DIFFICULTIES[self.difficulty]
        active = []
        for hat in self._hats:
            hat.update(WIDTH, platforms, speed)
            rect = hat.rect
            if rect.bottom != platforms[0].top or rect.right < WIDTH:
                active.append(hat)
        self._spawn_frames += 1
        if self._spawn_frames >= interval * FPS:
            active.append(Hat(146, platforms[-1].top))
            self._spawn_frames = 0
        self._hats = tuple(active)

    def draw(self) -> None:
        """Рисует текущий кадр."""
        self.screen.fill((20, 20, 30))
        if self.in_menu:
            self._draw_menu()
            pygame.display.flip()
            return
        if self.won or self.stats.lives == 0:
            self._draw_result()
            pygame.display.flip()
            return

        self.level.draw(self.screen)
        self._boss.draw(self.screen)
        self.cat.draw(self.screen)
        for hat in self._hats:
            hat.draw(self.screen)
        self.player.draw(self.screen)
        counters = self._score_font.render(
            f"Жизни: {self.stats.lives}    Очки: {self.stats.score}",
            True, (235, 235, 245),
        )
        self.screen.blit(counters, counters.get_rect(midtop=(WIDTH // 2, 12)))
        pygame.display.flip()

    def _draw_menu(self) -> None:
        """Рисует название и кнопки главного меню."""
        mint = (100, 255, 225)
        title = self._title_font.render("DON KONG", True, mint)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))
        pygame.draw.rect(self.screen, mint, self._name_box, 2, border_radius=8)
        name = self._name or "Имя игрока (необязательно)"
        color = (235, 235, 245) if self._name else (166, 174, 193)
        text = self._score_font.render(name, True, color)
        width = self._name_box.width - 24
        if text.get_width() > width:
            text = pygame.transform.smoothscale(text, (width, text.get_height()))
        self.screen.blit(text, text.get_rect(center=self._name_box.center))
        label = self._score_font.render("Сложность", True, (235, 235, 245))
        self.screen.blit(label, label.get_rect(center=(WIDTH // 2, 236)))
        for name, rect in self._options.items():
            color = mint if name == self.difficulty else (235, 235, 245)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            text = self._score_font.render(DIFFICULTIES[name][0], True, (20, 20, 30))
            self.screen.blit(text, text.get_rect(center=rect.center))
        self._draw_buttons("Начать игру", "Выход")

    def _draw_buttons(self, first: str, second: str) -> None:
        """Рисует две кнопки меню или итогового экрана."""
        mint = (100, 255, 225)
        for rect, label in ((self._start, first), (self._exit, second)):
            color = mint if rect == self._start else (235, 235, 245)
            if rect.collidepoint(pygame.mouse.get_pos()):
                color = (255, 180, 95)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            text = self._score_font.render(label, True, (20, 20, 30))
            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_result(self) -> None:
        """Рисует итог игры и набранные очки."""
        title = "Победа!" if self.won else "Поражение"
        color = (100, 255, 225) if self.won else (255, 135, 110)
        heading = self._title_font.render(title, True, color)
        score = self._score_font.render(
            f"Очки: {self.stats.score}", True, (235, 235, 245),
        )
        self.screen.blit(heading, heading.get_rect(center=(WIDTH // 2, 148)))
        self.screen.blit(score, score.get_rect(center=(WIDTH // 2, 216)))
        self._draw_buttons("Заново", "В меню")

    def run(self) -> None:
        """Запускает игровой цикл до закрытия окна."""
        try:
            while self.running:
                self.handle_events()
                if not self.running:
                    break
                self.update()
                self.draw()
                self.clock.tick(FPS)
        finally:
            pygame.quit()
