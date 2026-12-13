"""Run 4, step 0: calibrate the scale test on rules whose answer is known.

A conserved density can only relax by travelling, so its Fourier mode at
wavenumber k relaxes in a time tau(k) ~ k^-2 (z = 2). A non-conserved one
relaxes at a fixed rate (z = 0). Measured here for the density of ones and,
for the Wolfram reading, for ACTIVITY (cells that changed over the last pair of
steps). Known answers the test must reproduce:
  count-conserving rules   -> density z ~ 2 (conserved)
  near-count (one swap)    -> density: slow at small scale, flat beyond a crossover
  uniform random rules     -> density z ~ 0 (not conserved)
Pass criterion fixed in advance: median z >= 1.5 for count rules, <= 0.5 for
uniform rules; near-count rules between, or saturating at the smallest k.
"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import popcount, run

KS = [1, 2, 4, 8]
rng = np.random.default_rng(21)

def count_rule():
    while True:
        p = list(range(16))
        for k in range(5):
            cls = [s for s in range(16) if popcount(s) == k]
            for a, b in zip(cls, rng.permutation(cls)):
                p[a] = int(b)
        if sum(p[i] == i for i in range(16)) <= 6:
            return p

def near_count_rule():
    p = count_rule()
    while True:
        a, b = rng.choice(16, 2, replace=False)
        if popcount(a) != popcount(b):
            p[a], p[b] = p[b], p[a]
            return p

def uniform_rule():
    return [int(x) for x in rng.permutation(16)]

def modes(f, L):
    """Fourier amplitudes of a field along x and along y, for each k."""
    cx = f.sum(axis=0).astype(float); cy = f.sum(axis=1).astype(float)
    x = np.arange(L)
    out = []
    for k in KS:
        w = np.exp(-2j * np.pi * k * x / L)
        out.append((cx @ w, cy @ w))
    return out

def taus(series, maxlag):
    """Relaxation time per k: first lag where the normalised autocorrelation < 1/e."""
    res = []
    for ki in range(len(KS)):
        a = np.array([s[ki][0] for s in series]); b = np.array([s[ki][1] for s in series])
        tau = None
        for x in (a, b):
            x = x - x.mean()
            c0 = np.mean(np.abs(x) ** 2)
            for lag in range(1, maxlag):
                c = np.real(np.mean(x[:-lag] * np.conj(x[lag:]))) / c0
                if c < np.exp(-1):
                    tau = lag if tau is None else (tau + lag) / 2
                    break
            else:
                tau = maxlag if tau is None else (tau + maxlag) / 2
        res.append(2 * tau)                                   # samples are every 2 steps
    return res

def zfit(t):
    t = np.maximum(np.array(t, float), 1e-9)
    return -np.polyfit(np.log(KS), np.log(t), 1)[0]

def measure(p, L, steps=12000, burn=1000):
    g = (rng.random((L, L)) < 0.3).astype(np.uint8)
    g = run(g, p, burn)
    dens, act = [], []
    prev = g
    for t in range(burn, burn + steps, 2):
        g = run(g, p, 2, t)
        dens.append(modes(g, L)); act.append(modes((g != prev).astype(np.uint8), L))
        prev = g
    return taus(dens, 1500), taus(act, 1500)

classes = {"count": count_rule, "near-count": near_count_rule, "uniform": uniform_rule}
print("tau(k) in steps for k = 1, 2, 4, 8;  z = -slope of log tau vs log k")
summary = {}
for L in (64, 128):
    for name, make in classes.items():
        zs, za = [], []
        for r in range(4):
            p = make()
            td, ta = measure(p, L)
            zs.append(zfit(td)); za.append(zfit(ta))
            print(f"  L={L:3d} {name:10s} rule{r}: density tau {[int(x) for x in td]} z={zs[-1]:.2f}"
                  f" | activity tau {[int(x) for x in ta]} z={za[-1]:.2f}")
        summary[(L, name)] = (np.median(zs), np.median(za))
print("\nmedian z (density | activity)")
for (L, name), (zd, za) in summary.items():
    print(f"  L={L:3d} {name:10s} {zd:5.2f} | {za:5.2f}")
ok = all(summary[(L, 'count')][0] >= 1.5 and summary[(L, 'uniform')][0] <= 0.5 for L in (64, 128))
print(f"\nCALIBRATION {'PASSED' if ok else 'FAILED'} (count z >= 1.5 and uniform z <= 0.5 at both sizes)")
