"""Probe: controls first (reversibility, conservation), then three measures.

  1. thermalisation: coarse-grained entropy of a dense blob spreading in a dilute gas
  2. excess structure: variance of 8x8 window counts over the binomial variance
     at the same density (1 = no clumping beyond chance)
  3. persistence: correlation of window counts between t and t + 64
"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import (bbm_rule, critters_rule, random_conserving_rule,
                      random_rule, run, run_back)

N, W = 256, 8
rng = np.random.default_rng(1)

def initial(rng):
    g = (rng.random((N, N)) < 0.05).astype(np.uint8)
    g[96:160, 96:160] = (rng.random((64, 64)) < 0.6).astype(np.uint8)  # dense blob
    return g

def windows(g):
    return g.reshape(N // W, W, N // W, W).sum(axis=(1, 3)).astype(float)

def cg_entropy(g):
    p = windows(g) / (W * W)
    with np.errstate(divide="ignore", invalid="ignore"):
        h = -(p * np.log2(p) + (1 - p) * np.log2(1 - p))
    return np.nan_to_num(h).mean()          # 1.0 = every window at density 1/2

def excess(g):
    c = windows(g); rho = g.mean()
    return c.var() / (W * W * rho * (1 - rho))

rules = {
    "BBM (conserving, physical)": bbm_rule(),
    "random conserving": random_conserving_rule(7),
    "Critters (reversible, gliders)": critters_rule(),
    "random non-conserving": random_rule(7),
}

g0 = initial(rng)
print(f"grid {N}x{N}, initial ones {int(g0.sum())}, initial cg-entropy {cg_entropy(g0):.3f}")
for name, tab in rules.items():
    # CONTROL 1: exact reversibility after 500 steps
    g = run(g0, tab, 500)
    back = run_back(g, tab, 500)
    rev_ok = np.array_equal(back, g0)
    # CONTROL 2: conservation of the count of ones (checked every step)
    counts = []
    g = g0.copy()
    ent, exc = [], []
    snaps = {}
    for t in range(4000):
        g = run(g, tab, 1, t)
        counts.append(int(g.sum()))
        if t % 400 == 399:
            ent.append(cg_entropy(g)); exc.append(excess(g))
        if t in (3000, 3064):
            snaps[t] = windows(g).ravel()
    cons = "exact" if len(set(counts)) == 1 and counts[0] == int(g0.sum()) else \
        f"varies {min(counts)}..{max(counts)}"
    a, b = snaps[3000], snaps[3064]
    pers = np.corrcoef(a, b)[0, 1]
    print(f"\n{name}\n  reversible after 500 steps: {rev_ok};  count of ones: {cons}")
    print("  cg-entropy every 400 steps:", " ".join(f"{x:.3f}" for x in ent))
    print("  excess structure (1 = chance):", " ".join(f"{x:.2f}" for x in exc))
    print(f"  persistence corr(t=3000, t=3064): {pers:.3f}")
