"""Operational laws on a SIMULATED noon peak (not measured). Run from src/week4."""
import simpy
from rng import LCG

env, g = simpy.Environment(), LCG(2026)
counters, T = simpy.Resource(env, 3), 120
done = []                                  # (service time, time in system)

def student():
    t0, s = env.now, g.expo(1.2)
    with counters.request() as r:
        yield r
        yield env.timeout(s)
    done.append((s, env.now - t0))

def source():
    while True:
        yield env.timeout(g.expo(0.5))     # 2 students/min
        env.process(student())

env.process(source()); env.run(until=T)
C = len(done); B = sum(s for s, _ in done)
X, S, R = C/T, B/C, sum(r for _, r in done)/C
print(f"T={T} C={C} B={B:.2f} X={X:.3f} S={S:.3f} U={X*S/3:.3f} R={R:.3f} N={X*R:.3f}")
