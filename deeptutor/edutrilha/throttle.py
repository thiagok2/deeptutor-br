"""Limite de tentativas das contas locais: 5 erros em 15 minutos.

Em memória: o Tutor roda num processo só. Reiniciar zera a contagem.
"""

from __future__ import annotations

from collections import deque
import threading
import time
from typing import Callable

LIMIT = 5
WINDOW_SECONDS = 15 * 60
_MAX_KEYS = 10_000


class Throttle:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._failures: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def _recent(self, key: str) -> deque[float] | None:
        queue = self._failures.get(key)
        if queue is None:
            return None
        while queue and self._clock() - queue[0] >= WINDOW_SECONDS:
            queue.popleft()
        if not queue:
            del self._failures[key]
            return None
        return queue

    def blocked(self, *keys: str) -> bool:
        with self._lock:
            return any(len(self._recent(key) or ()) >= LIMIT for key in keys)

    def failure(self, *keys: str) -> None:
        with self._lock:
            if len(self._failures) >= _MAX_KEYS:
                # Teto de memória contra uma enxurrada de usuários inventados.
                self._failures.pop(next(iter(self._failures)))
            for key in keys:
                self._failures.setdefault(key, deque(maxlen=LIMIT)).append(self._clock())

    def success(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)
