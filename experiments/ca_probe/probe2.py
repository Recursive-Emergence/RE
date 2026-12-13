"""Control: start from a UNIFORM random grid (no seeded blob). Does structure
form on its own (excess > 1 and rising), or stay at chance (excess ~ 1)?
Also: a relaxation-time check, the blob's excess decay for two blob sizes,
to test whether persistence is diffusive (time ~ size^2), i.e. a slow mode
of the conservation law rather than self-organisation."""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import bbm_rule, critters_rule, random_conserving_rule, run

N, W = 256, 8

def windows(g):
    return g.reshape(N // W, W, N // W, W).sum(axis=(1, 3)).astype(float)

def excess(g):
    c = windows(g); rho = g.mean()
    return c.var() / (W * W * rho * (1 - rho))

rules = {"BBM": bbm_rule(), "random conserving": random_conserving_rule(7),
         "Critters": critters_rule()}

print("UNIFORM START: excess structure at t = 0, 1000, 2000, 4000, 8000")
for rho in (0.1, 0.3):
    for name, tab in rules.items():
        rng = np.random.default_rng(2)
        g = (rng.random((N, N)) < rho).astype(np.uint8)
        out, t = [excess(g)], 0
        for target in (1000, 2000, 4000, 8000):
            g = run(g, tab, target - t, t); t = target
            out.append(excess(g))
        print(f"  rho={rho} {name:18s}", " ".join(f"{x:5.2f}" for x in out))

print("\nBLOB RELAXATION (random conserving): steps until excess falls below 2")
tab = random_conserving_rule(7)
for size in (16, 32):
    rng = np.random.default_rng(3)
    g = (rng.random((N, N)) < 0.05).astype(np.uint8)
    a = (N - size) // 2
    g[a:a + size, a:a + size] = (rng.random((size, size)) < 0.6).astype(np.uint8)
    t = 0
    while excess(g) >= 2 and t < 40000:
        g = run(g, tab, 100, t); t += 100
    print(f"  blob {size}x{size}: {t} steps")
