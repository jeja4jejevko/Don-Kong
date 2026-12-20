Документация Don Kong
=====================

Don Kong — учебный платформер на Python и Pygame. Игрок управляет роботом
и поднимается по платформам к коту, уклоняясь от шляп босса.

Запуск и игровой цикл
---------------------

Модуль запуска передаёт настройки в :class:`game.game.Game`. Этот класс
обрабатывает события, обновляет состояние партии и рисует кадры.
Меню и итоговые экраны используют то же окно Pygame.

.. automodule:: main
   :members:

.. automodule:: game.game
   :members:

Уровень и персонажи
-------------------

:class:`game.level.Level` предоставляет прямоугольники платформ и лестниц.
Игровой цикл передаёт их роботу и шляпам для расчёта движения.

.. automodule:: game.level
   :members:

.. automodule:: game.player
   :members:

.. automodule:: game.boss
   :members:

.. automodule:: game.hat
   :members:

.. automodule:: game.cat
   :members:

Очки и история партий
---------------------

:class:`game.stats.GameStats` хранит жизни и очки текущей партии.
:class:`game.results.Results` объединяет завершённые партии с одинаковыми
настройками в запись и сохраняет историю в ``results/results.json``.

.. automodule:: game.stats
   :members:

.. automodule:: game.results
   :members:
