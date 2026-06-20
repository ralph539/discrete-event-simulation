# Cross-verification of M/M/1: event-driven sim vs process-interaction sim vs theory.

import statistics

from simulator import Exponential, QueueNode, Simulator, analytical
from simulator.process_sim import run_mmc_process


def event_driven_mm1(lam, mu, until, warmup, seed):
    sim = Simulator(seed=seed)
    sim.add_node(QueueNode(
        name="Q",
        arrival=Exponential(lam, sim.rng),
        service=Exponential(mu, sim.rng),
        servers=1,
    ))
    sim.run(until=until, warmup=warmup)
    return sim.report()[0]


def main():
    lam, mu = 0.8, 1.0
    until, warmup, R = 50_000.0, 5_000.0, 10
    th = analytical.mm1(lam, mu)

    rows = {"event": [], "process": []}
    for k in range(R):
        rows["event"].append(event_driven_mm1(lam, mu, until, warmup, 11 * (k + 1)))
        rows["process"].append(run_mmc_process(lam, mu, c=1, until=until,
                                               warmup=warmup, seed=17 * (k + 1)))

    def summarise(rs):
        Wq  = statistics.mean(r["mean_wait_Wq"] for r in rs)
        sd  = statistics.stdev(r["mean_wait_Wq"] for r in rs)
        Lq  = statistics.mean(r["mean_queue_length_Lq"] for r in rs)
        rho = statistics.mean(r["utilization_rho"] for r in rs)
        return Wq, 1.96 * sd / R ** 0.5, Lq, rho

    Wa, ha, La, ra = summarise(rows["event"])
    Wb, hb, Lb, rb = summarise(rows["process"])

    print(f"=== Cross-verification M/M/1 (lambda={lam}, mu={mu}, R={R} reps) ===\n")
    print(f"{'source':<28}{'Wq':>10}{'95% h.w.':>12}{'Lq':>10}{'rho':>10}")
    print(f"{'theory':<28}{th['Wq']:>10.4f}{'-':>12}{th['Lq']:>10.4f}{th['rho']:>10.4f}")
    print(f"{'event-scheduling sim':<28}{Wa:>10.4f}{ha:>12.4f}{La:>10.4f}{ra:>10.4f}")
    print(f"{'process-interaction sim':<28}{Wb:>10.4f}{hb:>12.4f}{Lb:>10.4f}{rb:>10.4f}")

    ok = (abs(Wa - th["Wq"]) < max(ha, 0.05)
          and abs(Wb - th["Wq"]) < max(hb, 0.05)
          and abs(Wa - Wb) < ha + hb)
    print("\nAll three agree within 95% CI." if ok else "\nDISAGREEMENT.")


if __name__ == "__main__":
    main()
