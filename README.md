# Discrete-Event Simulation of an HPC Batch-Queue System

A from-scratch discrete-event simulator for queueing systems, cross-verified against
analytical theory, an independent process-interaction model, a Java GPSS-block engine,
and GPSS reference models. Includes a randomness test battery and a full
design-of-experiments (DOE) study.

## Repository layout

```
code/
  simulator/              Python event-driven simulator (Kendall A/S/c/N/D)
    lcg.py                Park-Miller MINSTD random generator
    distributions.py      Exp / Det / truncated-Normal variates
    events.py             Future Event List (min-heap)
    queue_node.py         queue node, supports chaining
    simulator.py          clock + warmup + trace
    analytical.py         closed-form M/M/1 and M/M/c
    process_sim.py        independent process-interaction reference
  demo_mm1.py             M/M/1 demo, validated vs theory
  demo_chained.py         2-stage HPC chain (Burke's theorem)
  demo_blocking.py        M/M/1/N finite-buffer blocking validation
  demo_cross_verify.py    event-driven vs process-interaction vs theory
  test_lcg.py             LCG smoke test
  rng_tests.R             6-test randomness battery
  java_gpss/              standalone Java GPSS-block simulator
  gpss/                   GPSS-language reference models (.gps)
  doe/                    3-factor full factorial x 10 reps (180 runs), ANOVA + Tukey + plots
figures/                  DOE diagnostic plots
report/                   final report (PDF)
```

## Reproduce

```bash
cd code
# Python simulator + cross-verification
python3 test_lcg.py
python3 demo_mm1.py
python3 demo_chained.py
python3 demo_blocking.py
python3 demo_cross_verify.py

# Java GPSS-block engine
cd java_gpss && javac GpssMM1.java && java GpssMM1 10000 50000 && cd ..

# RNG battery (R + randtoolbox)
Rscript rng_tests.R

# Full DOE pipeline
python3 doe/run_doe.py
cd doe && Rscript analyse_doe.R && cd ..
```

## Cross-verification (M/M/1, lambda=0.8, mu=1.0)

| Source                         | Wq              | Lq    | rho   |
|--------------------------------|-----------------|-------|-------|
| Theory (closed form)           | 4.000           | 3.200 | 0.800 |
| Python event-driven sim        | 4.012 +/- 0.173 | 3.202 | 0.802 |
| Python process-interaction sim | 4.030 +/- 0.170 | 3.214 | 0.799 |
| Java GPSS-block sim            | 4.031           | 3.217 | 0.798 |

Homework 2, Statistical Modelling and Design of Experiments (SMDE), Master in Innovation and Research in Informatics, FIB UPC.
