"""One day of the faculty (time in minutes after 07:30)."""
import os
import numpy as np
import simpy
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.week4.rng import LCG

END = 630
RATES = [(30,15), (120,3), (230,4), (330,3), (430,5), (630,1)]   # (end, students/min)
SESSIONS = [(30,120),(130,220),(230,320),(330,420),(430,520),(530,620)]
P = [[.6,.1,.1,.1,.1],[.2,.5,.1,.1,.1],[.3,.1,.4,.1,.1],[.4,.1,.1,.3,.1],[.4,.1,.15,.15,.2]]
LOC = "CLBFO"
P_CLASS, P_BUY, P_PRINT = 0.5, 0.25, 0.015      # assumed

class Faculty:
    def __init__(self, seed=2026):
        self.env = simpy.Environment(); self.g = LCG(seed)
        self.cafe = simpy.Resource(self.env, 3)
        self.printer = simpy.Resource(self.env, 1)
        self.labs = simpy.Resource(self.env, 90)
        self.n = dict.fromkeys(LOC, 0)
        self.arrived = self.left = 0
        self.waits = {"cafe": [], "print": []}
        self.busy = dict.fromkeys(["cafe", "print", "labs"], 0.0)
        self.jobs = self.rejected = self.lab_try = self.lab_lost = 0
        self.series = []

    def serve(self, res, name, service):
        t0 = self.env.now
        with res.request() as req:
            yield req
            self.waits[name].append(self.env.now - t0)
            yield self.env.timeout(service)

    def print_job(self):
        self.jobs += 1
        if self.printer.count + len(self.printer.queue) >= 10:
            self.rejected += 1; return
        yield from self.serve(self.printer, "print", self.g.expo(2.0))

    def lab_capacity(self):          # assumed: one lab reserved during each session
        return 60 if any(a <= self.env.now < b for a, b in SESSIONS) else 90

    def student(self):
        env, g = self.env, self.g
        self.arrived += 1
        stay = 0
        while stay < 60: stay = g.normal(300, 90)
        leave = env.now + stay
        classes = [s for s in SESSIONS if g.random() < P_CLASS]
        state, pc = 4, None          # enters from outdoors
        prev = None
        while env.now < leave:
            cls = next((s for s in classes if s[0] <= env.now < s[1]), None)
            if cls:
                state, dur = 0, cls[1] - env.now
            else:
                state = g.discrete(P[state])
                nxt = min((s[0] for s in classes if s[0] > env.now), default=END + 1)
                dur = min(30, nxt - env.now)
            dur = min(dur, leave - env.now)
            loc = LOC[state]; self.n[loc] += 1
            # computer: kept while the student stays in the lab
            if loc == "L" and prev != "L":     # one attempt per lab visit
                self.lab_try += 1
                if self.labs.count < self.lab_capacity():
                    pc = self.labs.request(); yield pc
                else:
                    self.lab_lost += 1
            elif loc != "L" and pc is not None:
                self.labs.release(pc); pc = None
            prev = loc
            if g.random() < P_PRINT:
                env.process(self.print_job())
            start = env.now
            if loc == "F" and g.random() < P_BUY:
                yield from self.serve(self.cafe, "cafe", g.expo(1.2))
            yield env.timeout(max(0, start + dur - env.now))
            self.n[loc] -= 1
        if pc is not None: self.labs.release(pc)
        self.left += 1

    def source(self):
        for end, lam in RATES:
            while True:
                gap = self.g.expo(1 / lam)
                if self.env.now + gap >= end:
                    yield self.env.timeout(end - self.env.now)   # memoryless restart
                    break
                yield self.env.timeout(gap)
                self.env.process(self.student())

    def monitor(self, dt=1):
        while True:
            self.series.append([self.env.now] + [self.n[k] for k in LOC]
                               + [len(self.cafe.queue)])
            for name, r in [("cafe",self.cafe),("print",self.printer),("labs",self.labs)]:
                self.busy[name] += r.count * dt
            yield self.env.timeout(dt)

    def run(self):
        self.env.process(self.source()); self.env.process(self.monitor())
        self.env.run(until=END)
        return self

def trace():
    """Verification: 5 students, 1 counter, fixed times, same serve() method."""
    f = Faculty(); counter = simpy.Resource(f.env, 1); log = []
    def one(i, a, s):
        yield f.env.timeout(a)
        yield from f.serve(counter, "cafe", s)
        log.append((i, a, f.waits["cafe"][-1], f.env.now))
    for i, (a, s) in enumerate(zip([0,1,2,6,7], [3,2,1,2,1]), 1):
        f.env.process(one(i, a, s))
    f.env.run(); return log

if __name__ == "__main__":
    print("trace", trace())
    f = Faculty().run()
    present = f.arrived - f.left
    print("arrived", f.arrived, "left", f.left, "present", present, sum(f.n.values()))
    assert present == sum(f.n.values())
    for k, w in f.waits.items():
        print(k, "served", len(w), "mean wait", np.mean(w), "max", max(w))
    print("util cafe", f.busy["cafe"]/(3*END), "print", f.busy["print"]/END, "labs", f.busy["labs"]/(90*END))
    print("jobs", f.jobs, "rejected", f.rejected, "lab", f.lab_try, f.lab_lost)
    s = np.array(f.series)
    print("peak present", s[:,1:6].sum(1).max(), "peak per loc", s[:,1:6].max(0), "peak cafe queue", s[:,6].max())
    fig, ax = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    h = 7.5 + s[:,0]/60
    for i, name in enumerate(["Classroom","Lab","Library","Cafeteria","Outdoor"]):
        ax[0].plot(h, s[:,i+1], label=name)
    ax[0].set_ylabel("Students"); ax[0].legend()
    ax[1].plot(h, s[:,6]); ax[1].set_ylabel("Cafeteria queue"); ax[1].set_xlabel("Hour")
    out = os.path.join(os.path.dirname(__file__), "../../docs/week4/occupancy.png")
    plt.tight_layout(); plt.savefig(out, dpi=150)
