# Single M/M/1 queue vs closed-form theory.

import statistics

from simulator import Exponential, QueueNode, Simulator, analytical


def run_once(lam, mu, until, warmup, seed, trace=False):
    sim = Simulator(seed=seed, trace=trace, trace_limit=40)
    rng = sim.rng
    sim.add_node(QueueNode(
        name="Q1",
        arrival=Exponential(rate=lam, rng=rng),
        service=Exponential(rate=mu, rng=rng),
        servers=1,
    ))
    sim.run(until=until, warmup=warmup)
    rep = sim.report()[0]
    if trace:
        print(sim.trace())
        print("-" * 60)
    return rep


def main():
    lam, mu = 0.8, 1.0
    until, warmup = 50_000.0, 5_000.0
    reps = 10

    print("=== TRACE (short run) ===")
    run_once(lam, mu, until=200, warmup=0, seed=11, trace=True)

    print(f"=== {reps} replications (lam={lam}, mu={mu}) ===")
    wq, lq, rho = [], [], []
    for k in range(reps):
        rep = run_once(lam, mu, until=until, warmup=warmup, seed=11 * (k + 1))
        wq.append(rep["mean_wait_Wq"])
        lq.append(rep["mean_queue_length_Lq"])
        rho.append(rep["utilization_rho"])

    th = analytical.mm1(lam, mu)

    def ci(xs):
        m = statistics.mean(xs)
        h = 1.96 * statistics.stdev(xs) / len(xs) ** 0.5
        return m, h

    print()
    print(f"{'metric':<10}{'theory':>12}{'sim mean':>14}{'95% h.w.':>14}")
    for label, key, samples in [("Wq", "Wq", wq), ("Lq", "Lq", lq), ("rho", "rho", rho)]:
        m, h = ci(samples)
        ok = "OK" if abs(m - th[key]) < max(h, 0.05) else "X "
        print(f"{label:<10}{th[key]:>12.4f}{m:>14.4f}{h:>14.4f}   {ok}")


if __name__ == "__main__":
    main()
