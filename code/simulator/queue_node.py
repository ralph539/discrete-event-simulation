"""A queueing node parametrised by Kendall A/S/c/N/D."""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

from .events import Event


@dataclass
class Customer:
    cid: int
    arrived_at: float                  # local arrival at this node
    system_arrived_at: float = 0.0     # arrival into the whole network
    entered_service_at: float = 0.0
    departed_at: float = 0.0
    history: list = field(default_factory=list)


class QueueNode:
    def __init__(self, name, arrival, service, servers,
                 capacity=None, discipline="FIFO", rng=None):
        self.name = name
        self.arrival = arrival         # None => internal node (only receives)
        self.service = service
        self.c = servers
        self.N = capacity              # None => unlimited
        self.discipline = discipline.upper()
        self.rng = rng

        self.line = collections.deque()
        self.busy_servers = 0
        self.downstream = lambda cust, t: None   # sink by default

        # hooks the Simulator wires up
        self._schedule = None
        self._trace = None
        self._now = lambda: 0.0
        self._next_cid = lambda: 0

        # statistics
        self.completed = []
        self.blocked = 0
        self._area_q = 0.0
        self._area_busy = 0.0
        self._last_stat_time = 0.0
        self._stats_start = 0.0

    # ---- wiring -------------------------------------------------------

    def attach(self, schedule, trace, now, next_cid):
        self._schedule = schedule
        self._trace = trace
        self._now = now
        self._next_cid = next_cid

    def connect(self, downstream):
        if isinstance(downstream, QueueNode):
            self.downstream = downstream.receive
        else:
            self.downstream = downstream

    # ---- entry points -------------------------------------------------

    def kickoff(self):
        if self.arrival is not None:
            t = self._now() + self.arrival.sample()
            self._schedule(t, f"{self.name}:arrival", self._on_external_arrival, None)

    def receive(self, customer, t):
        customer.history.append(self.name)
        customer.arrived_at = t        # reset per-node clock
        self._accept(customer, t, "upstream")

    # ---- event handlers ----------------------------------------------

    def _on_external_arrival(self, event):
        t = event.time
        if self.arrival is not None:
            self._schedule(t + self.arrival.sample(),
                           f"{self.name}:arrival",
                           self._on_external_arrival, None)
        cust = Customer(cid=self._next_cid(), arrived_at=t,
                        system_arrived_at=t, history=[self.name])
        self._accept(cust, t, "external")

    def _accept(self, cust, t, source):
        self._update_areas(t)
        if self.N is not None and len(self.line) + self.busy_servers >= self.N:
            self.blocked += 1
            self._trace(t, self.name, f"BLOCKED  cid={cust.cid}")
            return
        self._trace(t, self.name,
                    f"ARRIVE   cid={cust.cid} ({source})  "
                    f"Q={len(self.line)} busy={self.busy_servers}/{self.c}")
        if self.busy_servers < self.c:
            self._start_service(cust, t)
        else:
            self.line.append(cust)

    def _start_service(self, cust, t):
        cust.entered_service_at = t
        self.busy_servers += 1
        st = self.service.sample()
        self._schedule(t + st, f"{self.name}:departure", self._on_departure, cust)
        self._trace(t, self.name,
                    f"START    cid={cust.cid} service={st:.3f}  "
                    f"busy={self.busy_servers}/{self.c}")

    def _on_departure(self, event):
        t = event.time
        cust = event.payload
        self._update_areas(t)
        cust.departed_at = t
        self.busy_servers -= 1
        self.completed.append(cust)
        self._trace(t, self.name,
                    f"DEPART   cid={cust.cid} "
                    f"wait={cust.entered_service_at - cust.arrived_at:.3f} "
                    f"sojourn={t - cust.arrived_at:.3f}")
        if self.line:
            self._start_service(self._pick_from_line(), t)
        self.downstream(cust, t)

    def _pick_from_line(self):
        if self.discipline == "FIFO":
            return self.line.popleft()
        if self.discipline == "LIFO":
            return self.line.pop()
        if self.discipline == "SIRO":
            assert self.rng is not None
            idx = self.rng.randint(0, len(self.line) - 1)
            cust = self.line[idx]
            del self.line[idx]
            return cust
        raise ValueError(f"Unknown discipline {self.discipline!r}")

    # ---- statistics ---------------------------------------------------

    def _update_areas(self, t):
        dt = t - self._last_stat_time
        if dt > 0:
            self._area_q += len(self.line) * dt
            self._area_busy += self.busy_servers * dt
        self._last_stat_time = t

    def finalize(self, t_end):
        self._update_areas(t_end)
        n = len(self.completed)
        waits = [c.entered_service_at - c.arrived_at for c in self.completed]
        sojourns = [c.departed_at - c.arrived_at for c in self.completed]
        T = max(t_end - self._stats_start, 1e-12)
        return {
            "name": self.name,
            "completed": n,
            "blocked": self.blocked,
            "mean_wait_Wq": (sum(waits) / n) if n else float("nan"),
            "mean_sojourn_W": (sum(sojourns) / n) if n else float("nan"),
            "mean_queue_length_Lq": self._area_q / T,
            "mean_busy_servers": self._area_busy / T,
            "utilization_rho": (self._area_busy / T) / self.c,
        }
