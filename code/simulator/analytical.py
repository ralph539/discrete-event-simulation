"""Closed-form M/M/1 and M/M/c formulas."""

from __future__ import annotations

import math


def mm1(lam, mu):
    if lam >= mu:
        raise ValueError(f"M/M/1 unstable: lambda={lam} mu={mu}")
    rho = lam / mu
    L  = rho / (1 - rho)
    Lq = rho * rho / (1 - rho)
    W  = 1 / (mu - lam)
    Wq = rho / (mu - lam)
    return {"rho": rho, "L": L, "Lq": Lq, "W": W, "Wq": Wq}


def mmc(lam, mu, c):
    if lam >= c * mu:
        raise ValueError(f"M/M/c unstable: lambda={lam} c*mu={c*mu}")
    rho = lam / (c * mu)
    a   = lam / mu
    # Erlang C: P(wait > 0)
    sum_terms = sum((a ** k) / math.factorial(k) for k in range(c))
    last = (a ** c) / (math.factorial(c) * (1 - rho))
    P0   = 1.0 / (sum_terms + last)
    C    = last * P0
    Lq   = C * rho / (1 - rho)
    Wq   = Lq / lam
    W    = Wq + 1 / mu
    L    = lam * W
    return {"rho": rho, "L": L, "Lq": Lq, "W": W, "Wq": Wq, "P_wait": C}


def mm1n(lam, mu, N):
    # Single server, finite capacity N (queue + in service). Jobs arriving to
    # a full system are blocked. P_block = P_N, the prob the system is full.
    rho = lam / mu
    if abs(rho - 1.0) < 1e-12:
        P0 = 1.0 / (N + 1)
        Pn = [P0] * (N + 1)
    else:
        P0 = (1 - rho) / (1 - rho ** (N + 1))
        Pn = [P0 * rho ** n for n in range(N + 1)]
    P_block = Pn[N]
    lam_eff = lam * (1 - P_block)
    L  = sum(n * Pn[n] for n in range(N + 1))
    Lq = sum(max(n - 1, 0) * Pn[n] for n in range(N + 1))
    W  = L / lam_eff
    Wq = Lq / lam_eff
    return {"rho": rho, "L": L, "Lq": Lq, "W": W, "Wq": Wq,
            "P_block": P_block, "lam_eff": lam_eff}
