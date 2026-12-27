"""CO2 in a classroom: Euler, RK4 and exact solution (time in hours)."""
import os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq

N, G, V, OUT, T = 40, 0.018, 200, 420, 1.5
S = N * G * 1e6

def f(c, Q): return S/V - Q/V*(c - OUT)
def exact(t, Q): return OUT + S/Q*(1 - math.exp(-Q*t/V))

def solve(Q, h, method):
    c, ys = OUT, [OUT]
    for _ in range(round(T/h)):
        k1 = f(c, Q)
        if method == "euler":
            c += h*k1
        else:
            k2 = f(c + h/2*k1, Q); k3 = f(c + h/2*k2, Q); k4 = f(c + h*k3, Q)
            c += h/6*(k1 + 2*k2 + 2*k3 + k4)
        ys.append(c)
    return ys

if __name__ == "__main__":
    h = 1/12
    for Q in (100, 500, 1000, 1500):
        ex = [exact(i*h, Q) for i in range(19)]
        e = solve(Q, h, "euler"); r = solve(Q, h, "rk4")
        print(Q, ex[-1], e[-1], r[-1], max(abs(a-b) for a,b in zip(e,ex)),
              max(abs(a-b) for a,b in zip(r,ex)))
        plt.plot([i*h*60 for i in range(19)], ex, label=f"Q={Q}")
    print("Qmin", brentq(lambda q: exact(T, q) - 1000, 100, 3000))
    plt.axhline(1000, color="k", ls="--"); plt.legend()
    plt.xlabel("Time (min)"); plt.ylabel("CO2 (ppm)")
    plt.savefig(os.path.join(os.path.dirname(__file__), "../../docs/week4/co2.png"), dpi=150)
