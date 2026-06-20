"""Simulator: clock, FEL, warmup reset, trace."""

from __future__ import annotations

from .events import FEL
from .lcg import LCG


class Simulator:
    def __init__(self, seed=42, trace=False, trace_limit=200):
        self.rng = LCG(seed=seed)
        self.fel = FEL()
        self.clock = 0.0
        self.nodes = []
        self._cid_counter = 0
        self._trace_lines = []
        self._trace_enabled = trace
        self._trace_limit = trace_limit

    def add_node(self, node):
        node.rng = node.rng or self.rng
        node.attach(
            schedule=self.fel.schedule,
            trace=self._trace,
            now=lambda: self.clock,
            next_cid=self._next_cid,
        )
        self.nodes.append(node)
        return node

    def _next_cid(self):
        self._cid_counter += 1
        return self._cid_counter

    def _trace(self, t, where, msg):
        if self._trace_enabled and len(self._trace_lines) < self._trace_limit:
            self._trace_lines.append(f"t={t:9.3f}  [{where}]  {msg}")

    def run(self, until, warmup=0.0):
        for node in self.nodes:
            node.kickoff()
        warmup_done = warmup <= 0
        while self.fel and self.clock <= until:
            ev = self.fel.pop()
            if ev.time > until:
                break
            self.clock = ev.time
            if not warmup_done and self.clock >= warmup:
                # GPSS RESET analogue: wipe accumulated stats at warmup end
                for n in self.nodes:
                    n.completed.clear()
                    n.blocked = 0
                    n._area_q = 0.0
                    n._area_busy = 0.0
                    n._last_stat_time = self.clock
                    n._stats_start = self.clock
                self._trace(self.clock, "SIM", "--- warmup ended ---")
                warmup_done = True
            ev.handler(ev)

    def report(self):
        return [n.finalize(self.clock) for n in self.nodes]

    def trace(self):
        return "\n".join(self._trace_lines)
