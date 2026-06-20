# Finite-buffer M/M/1/N: validates blocking probability against theory.

import statistics

from simulator import Exponential, QueueNode, Simulator, analytical


def run_once(lam, mu, N, until, warmup, seed):
    sim = Simulator(seed=seed)
    node = sim.add_node(QueueNode(
        name="Q",
        arrival=Exponential(lam, sim.rng),
        service=Exponential(mu, sim.rng),
        servers=1,
        capacity=N,
    ))
    sim.run(until=until, warmup=warmup)
    rep = sim.report()[0]
    # P_block = blocked / (blocked + accepted)
    accepted = rep["completed"]
    blocked  = rep["blocked"]
    rep["P_block"] = blocked / (blocked + accepted) if (blocked + accepted) else 0.0
    return rep


def main():
    lam, mu, N = 0.9, 1.0, 5
    until, warmup, R = 50_000.0, 5_000.0, 10
    th = analytical.mm1n(lam, mu, N)

    Lq, Pb = [], []
    for k in range(R):
        rep = run_once(lam, mu, N, until, warmup, seed=13 * (k + 1))
        Lq.append(rep["mean_queue_length_Lq"])
        Pb.append(rep["P_block"])

    def ci(xs):
        m = statistics.mean(xs)
        h = 1.96 * statistics.stdev(xs) / len(xs) ** 0.5
        return m, h

    print(f"=== M/M/1/{N} (lam={lam}, mu={mu}), {R} replications ===\n")
    print(f"{'metric':<12}{'theory':>10}{'sim mean':>12}{'95% h.w.':>12}")
    for label, key, xs in [("Lq", "Lq", Lq), ("P_block", "P_block", Pb)]:
        m, h = ci(xs)
        ok = "OK" if abs(m - th[key]) < max(h, 0.01) else "X"
        print(f"{label:<12}{th[key]:>10.4f}{m:>12.4f}{h:>12.4f}   {ok}")


if __name__ == "__main__":
    main()
