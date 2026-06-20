# 2-stage HPC chain: scheduler (M/M/1) -> compute pool (M/M/4).
# Validated against Burke's theorem.

import statistics

from simulator import Exponential, QueueNode, Simulator, analytical


def run_once(seed, until, warmup):
    lam, mu_sched, mu_run, c = 0.6, 4.0, 0.5, 4

    sim = Simulator(seed=seed)
    rng = sim.rng
    sched = sim.add_node(QueueNode(
        name="Q_sched",
        arrival=Exponential(lam, rng),
        service=Exponential(mu_sched, rng),
        servers=1,
    ))
    compute = sim.add_node(QueueNode(
        name="Q_compute",
        arrival=None,
        service=Exponential(mu_run, rng),
        servers=c,
    ))
    sched.connect(compute)

    sim.run(until=until, warmup=warmup)
    return sim.report(), (lam, mu_sched, mu_run, c)


def main():
    until, warmup, R = 50_000.0, 5_000.0, 10
    print("=== HPC chained queues: scheduler -> compute(c=4) ===\n")

    rows = {"Q_sched": [], "Q_compute": []}
    params = None
    for k in range(R):
        rep, params = run_once(seed=7 * (k + 1), until=until, warmup=warmup)
        for r in rep:
            rows[r["name"]].append(r)

    lam, mu_s, mu_r, c = params
    th_s = analytical.mm1(lam, mu_s)
    th_c = analytical.mmc(lam, mu_r, c)   # Burke: arrivals to compute = lam

    def summarise(name, theory):
        rs = rows[name]
        Wq  = statistics.mean(r["mean_wait_Wq"] for r in rs)
        Lq  = statistics.mean(r["mean_queue_length_Lq"] for r in rs)
        rho = statistics.mean(r["utilization_rho"] for r in rs)
        print(f"  {name:<10}  Wq sim={Wq:7.3f} | th={theory['Wq']:7.3f}     "
              f"Lq sim={Lq:7.3f} | th={theory['Lq']:7.3f}     "
              f"rho sim={rho:6.3f} | th={theory['rho']:6.3f}")

    summarise("Q_sched", th_s)
    summarise("Q_compute", th_c)


if __name__ == "__main__":
    main()
