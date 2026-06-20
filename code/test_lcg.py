# Quick smoke test for the LCG: mean, variance, chi-square uniformity.

from simulator import LCG


def chi_square_uniform(samples, k=10):
    n = len(samples)
    expected = n / k
    bins = [0] * k
    for u in samples:
        bins[min(int(u * k), k - 1)] += 1
    chi2 = sum((b - expected) ** 2 / expected for b in bins)
    return chi2, bins


def main():
    rng = LCG(seed=42)
    n = 100_000
    sample = rng.sample(n)

    mean = sum(sample) / n
    var  = sum((x - mean) ** 2 for x in sample) / n
    chi2, bins = chi_square_uniform(sample)
    crit = 16.92  # chi^2 0.95, df=9

    print(f"n = {n}")
    print(f"  mean      = {mean:.5f}   (expected 0.5)")
    print(f"  variance  = {var:.5f}   (expected {1/12:.5f})")
    print(f"  chi^2(10) = {chi2:.3f}   crit={crit} -> {'PASS' if chi2 < crit else 'FAIL'}")
    print(f"  bins: {bins}")


if __name__ == "__main__":
    main()
