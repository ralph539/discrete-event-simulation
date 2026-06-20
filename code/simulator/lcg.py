"""Linear Congruential Generator."""

from __future__ import annotations

PRESETS = {
    "minstd":    (48271, 0, 2**31 - 1),          # Park-Miller MINSTD
    "glibc":     (1103515245, 12345, 2**31),     # glibc / ANSI C
    "numerical": (1664525, 1013904223, 2**32),   # Numerical Recipes
}


class LCG:
    def __init__(self, seed=42, preset="minstd", a=None, c=None, m=None):
        a0, c0, m0 = PRESETS[preset]
        self.a = a if a is not None else a0
        self.c = c if c is not None else c0
        self.m = m if m is not None else m0
        self.state = seed % self.m
        if self.state == 0 and self.c == 0:
            self.state = 1   # avoid the zero fixed point for MINSTD

    def random(self):
        self.state = (self.a * self.state + self.c) % self.m
        return self.state / self.m

    def randint(self, lo, hi):
        return lo + int(self.random() * (hi - lo + 1))

    def sample(self, n):
        return [self.random() for _ in range(n)]
