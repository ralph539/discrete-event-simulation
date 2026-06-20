# 3-factor full factorial DOE on (lambda, mu, c), 10 reps per cell, response = Wq.

import csv
import itertools
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from simulator import Exponential, QueueNode, Simulator

LAMBDAS = [0.4, 0.6, 0.8]
MUS     = [1.0, 1.5]
CS      = [1, 2, 4]
REPLICATIONS = 10
HORIZON = 20_000.0
WARMUP  =  2_000.0


def run_one(lam, mu, c, seed):
    sim = Simulator(seed=seed)
    sim.add_node(QueueNode(
        name="Q",
        arrival=Exponential(lam, sim.rng),
        service=Exponential(mu, sim.rng),
        servers=c,
    ))
    sim.run(until=HORIZON, warmup=WARMUP)
    return sim.report()[0]


def main(out_csv):
    rows = []
    t0 = time.time()
    runs = 0
    total = len(LAMBDAS) * len(MUS) * len(CS) * REPLICATIONS

    for lam, mu, c in itertools.product(LAMBDAS, MUS, CS):
        if lam >= c * mu:                # Kendall stability
            print(f"  skip lam={lam} mu={mu} c={c}: unstable")
            continue
        for rep in range(REPLICATIONS):
            runs += 1
            seed = 1000 * (rep + 1) + int(lam * 100) + int(mu * 100) * 17 + c
            m = run_one(lam, mu, c, seed)
            rows.append({
                "lambda": lam, "mu": mu, "c": c,
                "rep": rep + 1, "seed": seed,
                "Wq":  m["mean_wait_Wq"],
                "W":   m["mean_sojourn_W"],
                "Lq":  m["mean_queue_length_Lq"],
                "rho": m["utilization_rho"],
                "completed": m["completed"],
            })
            if runs % 20 == 0:
                print(f"  {runs}/{total} runs ({time.time() - t0:.1f}s)")

    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nWrote {len(rows)} rows to {out_csv} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main(os.path.join(HERE, "doe_results.csv"))
