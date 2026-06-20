"""Random variate generators (Kendall M / D / G)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .lcg import LCG


@dataclass
class Exponential:
    """M: interarrival or service ~ Exp(rate). Mean = 1/rate."""
    rate: float
    rng: LCG
    kendall: str = "M"

    def sample(self):
        u = self.rng.random() or 1e-12
        return -math.log(u) / self.rate


@dataclass
class Deterministic:
    """D: constant value."""
    value: float
    rng: LCG
    kendall: str = "D"

    def sample(self):
        return self.value


@dataclass
class NormalTruncated:
    """G: Normal(mu, sigma) truncated at 0 (Box-Muller)."""
    mu: float
    sigma: float
    rng: LCG
    kendall: str = "G"

    def sample(self):
        while True:
            u1 = self.rng.random() or 1e-12
            u2 = self.rng.random()
            z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
            x = self.mu + self.sigma * z
            if x > 0:
                return x


def make_distribution(code, rng, **params):
    code = code.upper()
    if code == "M":
        return Exponential(rate=params["rate"], rng=rng)
    if code == "D":
        return Deterministic(value=params["value"], rng=rng)
    if code == "G":
        return NormalTruncated(mu=params["mu"], sigma=params["sigma"], rng=rng)
    raise ValueError(f"Unknown Kendall code: {code!r}")
