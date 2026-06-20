"""Process-interaction (GPSS-style) reference simulator.

Independent re-implementation of the same M/M/c model used for
cross-verification: customers are coroutines yielding seize/wait/release.
"""

from __future__ import annotations

import heapq
import itertools
import math

from .lcg import LCG


class Engine:
    def __init__(self, seed=42):
        self.now = 0.0
        self._heap = []
        self._seq = itertools.count()
        self.rng = LCG(seed=seed)

    def schedule(self, delay, gen, value=None):
        heapq.heappush(self._heap, (self.now + delay, next(self._seq), gen, value))

    def run(self, until):
        while self._heap and self._heap[0][0] <= until:
            t, _, gen, value = heapq.heappop(self._heap)
            self.now = t
            try:
                req = gen.send(value)
            except StopIteration:
                continue
            self._handle(gen, req)

    def _handle(self, gen, req):
        kind, payload = req
        if kind == "wait":
            self.schedule(payload, gen)
        elif kind == "seize":
            payload.request(gen)
        elif kind == "release":
            payload.release()
            self.schedule(0, gen)
        else:
            raise ValueError(f"unknown request {kind!r}")


class Resource:
    """c-server pool with FIFO queue."""

    def __init__(self, engine, capacity, name="server"):
        self.engine = engine
        self.capacity = capacity
        self.name = name
        self.busy = 0
        self.queue = []
        self.waits = []
        self._arrive_t = {}
        self._area_q = 0.0
        self._area_busy = 0.0
        self._last_t = 0.0
        self._stats_start = 0.0

    def _update_areas(self, t):
        dt = t - self._last_t
        if dt > 0:
            self._area_q    += len(self.queue) * dt
            self._area_busy += self.busy * dt
        self._last_t = t

    def request(self, gen):
        t = self.engine.now
        self._update_areas(t)
        self._arrive_t[id(gen)] = t
        if self.busy < self.capacity:
            self.busy += 1
            self.engine.schedule(0, gen)
            self.waits.append(0.0)
        else:
            self.queue.append(gen)

    def release(self):
        t = self.engine.now
        self._update_areas(t)
        self.busy -= 1
        if self.queue:
            self.busy += 1
            nxt = self.queue.pop(0)
            self.waits.append(t - self._arrive_t[id(nxt)])
            self.engine.schedule(0, nxt)

    def reset_stats(self):
        self.waits.clear()
        self._area_q = 0.0
        self._area_busy = 0.0
        self._stats_start = self.engine.now
        self._last_t = self.engine.now

    def finalise(self):
        self._update_areas(self.engine.now)
        T = max(self.engine.now - self._stats_start, 1e-12)
        n = len(self.waits)
        return {
            "completed": n,
            "mean_wait_Wq": (sum(self.waits) / n) if n else float("nan"),
            "mean_queue_length_Lq": self._area_q / T,
            "utilization_rho": (self._area_busy / T) / self.capacity,
        }


# GPSS-block coroutine yields
def wait(t):     return ("wait", t)         # ADVANCE t
def seize(r):    return ("seize", r)        # QUEUE + SEIZE
def release(r):  return ("release", r)      # RELEASE


def run_mmc_process(lam, mu, c, until, warmup, seed):
    eng = Engine(seed=seed)
    server = Resource(eng, capacity=c)

    def customer():
        yield seize(server)
        u = eng.rng.random() or 1e-12
        yield wait(-math.log(u) / mu)
        yield release(server)

    def arrivals():
        while True:
            u = eng.rng.random() or 1e-12
            yield wait(-math.log(u) / lam)
            eng.schedule(0, customer())

    eng.schedule(0, arrivals())
    eng.run(until=warmup)
    server.reset_stats()
    eng.run(until=until)
    return server.finalise()
