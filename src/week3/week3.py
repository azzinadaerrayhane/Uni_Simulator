"""Week 3: analytical models. Run: python3 week3.py"""
import numpy as np
from math import factorial

def mmc(lam, mu, c):
    a = lam/mu; rho = a/c
    if rho >= 1: return None
    p0 = 1/(sum(a**n/factorial(n) for n in range(c)) + a**c/(factorial(c)*(1-rho)))
    pw = a**c/(factorial(c)*(1-rho))*p0
    lq = pw*rho/(1-rho); wq = lq/lam
    return dict(rho=rho, p0=p0, pw=pw, lq=lq, wq=wq, w=wq+1/mu, L=lq+a)

def mm1k(lam, mu, K):
    r = lam/mu
    p = np.array([r**n for n in range(K+1)]); p /= p.sum()
    le = lam*(1-p[K]); L = (np.arange(K+1)*p).sum()
    return dict(p=p, pK=p[K], X=le, L=L, W=L/le, U=1-p[0])

def erlang_b(a, c):
    B = 1.0
    for n in range(1, c+1): B = a*B/(n+a*B)
    return B

# Petri net: O, D, S, A, W, F, B
P = "O D S A W F B".split()
def net(N):
    T = {"t1 announce": ({"O":1,"A":1}, {"D":1}),
         "t2 start":    ({"D":1,"F":N}, {"S":1,"F":N}),
         "t3 end":      ({"S":1}, {"O":1,"A":1}),
         "t4 sit":      ({"O":1,"F":1}, {"O":1,"B":1}),
         "t5 leave":    ({"B":1}, {"F":1}),
         "t6 tech out": ({"A":1}, {"W":1}),
         "t7 tech back":({"W":1}, {"A":1}),
         "t8 asked out":({"D":1,"B":1}, {"D":1,"F":1})}
    m0 = (1,0,0,1,0,N,0)
    return T, m0

def reach(N):
    T, m0 = net(N); seen=[m0]; edges=[]
    for m in seen:
        d = dict(zip(P,m))
        for t,(pre,post) in T.items():
            if all(d[p]>=v for p,v in pre.items()):
                n = tuple(d[p]-pre.get(p,0)+post.get(p,0) for p in P)
                if n not in seen: seen.append(n)
                edges.append((seen.index(m), t, seen.index(n)))
    return seen, edges

# Rates per minute (assumed, except session lengths)
R = dict(alpha=1/90, sigma=1.0, delta=1/90, arr=0.5/3, nat=1/45,
         beta=1/120, gamma=1/15, ask=1/5)

def spn(N=30):
    S, E = reach(N); n=len(S); Q=np.zeros((n,n))
    for i,t,j in E:
        d = dict(zip(P,S[i]))
        rate = {"t1 announce":R["alpha"], "t2 start":R["sigma"], "t3 end":R["delta"],
                "t4 sit":R["arr"], "t5 leave":R["nat"]*d["B"], "t6 tech out":R["beta"],
                "t7 tech back":R["gamma"], "t8 asked out":R["ask"]*d["B"]}[t]
        Q[i,j]+=rate; Q[i,i]-=rate
    A = np.vstack([Q.T, np.ones(n)]); b=np.zeros(n+1); b[-1]=1
    pi = np.linalg.lstsq(A,b,rcond=None)[0]
    agg = {k: sum(pi[i] for i,m in enumerate(S) if m[P.index(k)]==1) for k in "ODS"}
    return n, agg, sum(pi[i]*m[6] for i,m in enumerate(S))

if __name__ == "__main__":
    for c in range(1,7): print("MMc", c, mmc(2,1/1.2,c))
    print("printer", mm1k(0.4,0.5,10))
    for K in range(1,21):
        if mm1k(0.4,0.5,K)["pK"]<0.01: print("Kmin",K,mm1k(0.4,0.5,K)); break
    for K in (K-1,): print(mm1k(0.4,0.5,K)["pK"])
    for c in (30,60,90): print("ErlB",c,erlang_b(22.5,c))
    S,E = reach(2)
    for i,m in enumerate(S): print("M%d"%i,m,[(t.split()[0],j) for a,t,j in E if a==i])
    print(spn(30))
