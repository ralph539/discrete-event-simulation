"""Future Event List (min-heap, FIFO tie-break)."""

from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(order=True)
class Event:
    time: float
    seq: int = field(compare=True)
    kind: str = field(compare=False)
    handler: Callable[["Event"], None] = field(compare=False)
    payload: Any = field(default=None, compare=False)


class FEL:
    def __init__(self):
        self._heap = []
        self._counter = itertools.count()

    def schedule(self, time, kind, handler, payload=None):
        ev = Event(time, next(self._counter), kind, handler, payload)
        heapq.heappush(self._heap, ev)
        return ev

    def pop(self):
        return heapq.heappop(self._heap)

    def __len__(self):
        return len(self._heap)

    def __bool__(self):
        return bool(self._heap)
