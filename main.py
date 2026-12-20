"""Запуск игры Don Kong."""

import argparse

from game.game import DIFFICULTIES, MAX_NAME_LENGTH, Game


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Читает начальные настройки главного меню.

    Args:
        argv: Аргументы запуска. При None берутся из командной строки.

    Returns:
        Настройки имени игрока и сложности.
    """
    parser = argparse.ArgumentParser(description="Запуск Don Kong")
    parser.add_argument(
        "--player", default="", type=str.strip,
        help=f"Имя игрока (до {MAX_NAME_LENGTH} символов)",
    )
    parser.add_argument(
        "--difficulty", choices=list(DIFFICULTIES), default="normal",
        help="Сложность игры (по умолчанию normal)",
    )
    args = parser.parse_args(argv)
    if len(args.player) > MAX_NAME_LENGTH or not args.player.isprintable():
        parser.error(f"Укажите имя до {MAX_NAME_LENGTH} печатных символов")
    return args


if __name__ == "__main__":
    args = parse_args()
    game = Game(player=args.player, difficulty=args.difficulty)
    game.run()
