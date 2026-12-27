"""LCG, variate generators and randomness tests."""
import math, random
import numpy as np
from scipy import stats

class LCG:
    M, A = 2**31 - 1, 16807
    def __init__(self, seed=12345):
        if not 0 < seed < self.M: raise ValueError("seed must be in 1..M-1")
        self.x = seed
    def random(self):                      # U in (0,1)
        self.x = self.A * self.x % self.M
        return self.x / self.M
    def expo(self, mean):                  # inverse transform
        return -mean * math.log(self.random())
    def normal(self, mu, sd):              # Box-Muller
        u1, u2 = self.random(), self.random()
        return mu + sd * math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    def discrete(self, probs):             # inverse transform on the CDF
        u, c = self.random(), 0.0
        for i, p in enumerate(probs):
            c += p
            if u <= c: return i
        return len(probs) - 1

def period(a, m, seed=1):
    x, k = a * seed % m, 1
    while x != seed:
        x, k = a * x % m, k + 1
    return k

def tests(u, k=20):
    u = np.asarray(u); n = len(u)
    chi = stats.chisquare(np.histogram(u, bins=k, range=(0, 1))[0])
    ks = stats.kstest(u, "uniform")
    up = np.diff(u) > 0
    runs = 1 + np.sum(up[1:] != up[:-1])
    z = (runs - (2*n - 1)/3) / math.sqrt((16*n - 29)/90)
    return dict(chi2=chi.statistic, p_chi=chi.pvalue, D=ks.statistic, p_ks=ks.pvalue,
                runs=int(runs), z=z, p_runs=2*stats.norm.sf(abs(z)))

if __name__ == "__main__":
    print("period (a=3, m=31):", period(3, 31), " (a=5, m=31):", period(5, 31))
    g = LCG(); random.seed(12345)
    print("LCG   ", tests([g.random() for _ in range(10000)]))
    print("Python", tests([random.random() for _ in range(10000)]))
    for name, x in [("expo", [g.expo(2) for _ in range(10000)]),
                    ("normal", [g.normal(300, 90) for _ in range(10000)])]:
        print(name, np.mean(x), np.std(x, ddof=1))
    d = [g.discrete([.6,.1,.1,.1,.1]) for _ in range(10000)]
    print("discrete", np.bincount(d)/len(d))

    import os
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = LCG(777)
    fig, ax = plt.subplots(1, 3, figsize=(10, 3))
    x = np.linspace(0, 16, 200)
    ax[0].hist([g.expo(2) for _ in range(10000)], 50, density=True)
    ax[0].plot(x, stats.expon.pdf(x, scale=2)); ax[0].set_title("Exponential")
    x = np.linspace(0, 600, 200)
    ax[1].hist([g.normal(300, 90) for _ in range(10000)], 50, density=True)
    ax[1].plot(x, stats.norm.pdf(x, 300, 90)); ax[1].set_title("Normal")
    p = [.6, .1, .1, .1, .1]
    d = [g.discrete(p) for _ in range(10000)]
    ax[2].bar(range(5), np.bincount(d, minlength=5)/len(d))
    ax[2].plot(range(5), p, "ko"); ax[2].set_title("Discrete")
    plt.tight_layout()
    plt.savefig(os.path.join(os.path.dirname(__file__), "../../docs/week4/variates.png"), dpi=150)
