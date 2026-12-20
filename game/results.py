"""Статистика завершённых партий за один запуск игры."""

import json
from datetime import datetime
from pathlib import Path

RESULTS_FILE = Path(__file__).resolve().parent.parent / "results" / "results.json"


class Results:
    """Объединяет подряд сыгранные партии с одинаковыми настройками."""

    def __init__(self) -> None:
        self._start = datetime.now()
        self._session = {}
        self._index = None

    def start(self, player: str, difficulty: str) -> None:
        """Начинает новую запись при смене имени или сложности.

        Args:
            player: Имя игрока.
            difficulty: Выбранный уровень сложности.
        """
        if self._session:
            if (player, difficulty) == (self._session["player"], self._session["difficulty"]):
                return
            self._start = datetime.now()
        self._index = None
        self._session = {
            "player": player,
            "date": self._start.isoformat(sep=" ", timespec="seconds"),
            "difficulty": difficulty,
            "score": 0,
            "attempts": 0,
            "wins": 0,
            "losses": 0,
            "best_score": 0,
        }

    def finish(self, score: int, lives: int, won: bool) -> None:
        """Учитывает завершённую партию и обновляет историю на диске.

        Args:
            score: Очки за партию.
            lives: Число оставшихся жизней.
            won: Признак победы.
        """
        session = self._session
        session["attempts"] += 1
        session["wins" if won else "losses"] += 1
        session["score"] += score
        session["best_score"] = max(session["best_score"], score)
        session["last_result"] = "win" if won else "loss"
        session["lives_left"] = lives

        try:
            self._save(RESULTS_FILE)
        except (OSError, ValueError) as error:
            print(f"Не удалось сохранить результат: {error}")

    def _save(self, path: Path) -> None:
        """Заменяет исходный файл только после успешной записи нового."""
        path.parent.mkdir(parents=True, exist_ok=True)
        history = []
        if path.exists():
            history = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(history, list):
                raise ValueError("Ожидался список результатов")

        index = self._index
        if index is None or index >= len(history):
            index = len(history)
            history.append(self._session)
        else:
            history[index] = self._session

        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(history, ensure_ascii=False, indent=4), encoding="utf-8")
        temp.replace(path)
        self._index = index
