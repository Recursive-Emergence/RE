"""Run 2 for RE #17: closed versus driven grids.

Bulk dynamics: a reversible, count-conserving Margolus rule (near-frozen rules
excluded: at most 6 of 16 block states fixed). Drive: on the torus, a SOURCE
strip (columns 0-3) is refilled at density 0.5 after every step and a SINK
strip (columns 64-67) is emptied. Ones flow from source to sink through two
bulk segments. Reversibility and conservation are broken only at the strips:
that is the open system's exchange with its environment.

Measured in the bulk (strips excluded), over the last 1000 of 3000 driven steps:
  current      ones absorbed by the sink per step (the upkeep the structure costs)
  gradient     mean density near the source minus near the sink
  excess       variance of 4x4 window counts around the time-averaged column
               profile, over the binomial variance at the local density
               (1 = local equilibrium with no clumping beyond the gradient)
  persistence  correlation of those deviations 50 steps apart
After the drive is cut: fraction of the gradient left 1000 steps later
(A5 and Theorem 1 say a locked-in structure stays; #17 idea 5 says it needs upkeep).
The closed control runs the same rule from the same start with no strips.
"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import bbm_rule, popcount, run

N, W = 128, 4
SRC = slice(0, 4)
SNK = slice(64, 68)
BULK = np.r_[4:64, 68:128]

def rules(rng):
    out = [("BBM", bbm_rule())]
    while len(out) < 13:
        p = list(range(16))
        for k in range(5):
            cls = [s for s in range(16) if popcount(s) == k]
            for a, b in zip(cls, rng.permutation(cls)):
                p[a] = int(b)
        if sum(p[i] == i for i in range(16)) <= 6:
            out.append((f"cons{len(out)}", p))
    return out

def drive(g, rng):
    g[:, SRC] = rng.random((N, 4)) < 0.5
    absorbed = int(g[:, SNK].sum())
    g[:, SNK] = 0
    return absorbed

def window_stats(snaps):
    """Excess and persistence of 4x4-window deviations around the column profile."""
    S = np.array(snaps, float)                      # (T, N, N)
    prof = S.mean(axis=(0, 1))                      # time- and row-averaged column density
    cols = [c for c in range(0, N, W) if c >= 4 and not (60 <= c < 68)]
    dev, var = [], []
    for c in cols:
        p = prof[c:c + W].mean()
        cnt = S[:, :, c:c + W].reshape(S.shape[0], N // W, W, W).sum(axis=(2, 3))
        dev.append(cnt - W * W * p)
        var.append(W * W * p * (1 - p))
    dev = np.stack(dev, axis=2)                     # (T, rows, cols)
    excess = (dev ** 2).mean() / np.mean(var)
    a, b = dev[:-1].ravel(), dev[1:].ravel()
    return excess, np.corrcoef(a, b)[0, 1], prof

def gradient(prof):
    return prof[4:12].mean() - prof[56:64].mean()

def one(p, seed):
    rng = np.random.default_rng(seed)
    g0 = (rng.random((N, N)) < 0.25).astype(np.uint8)
    res = {}
    # closed control
    g = g0.copy(); snaps = []
    for t in range(3000):
        g = run(g, p, 1, t)
        if t >= 2000 and t % 50 == 0:
            snaps.append(g.copy())
    res["closed_excess"], res["closed_pers"], prof = window_stats(snaps)
    res["closed_grad"] = gradient(prof)
    # driven
    g = g0.copy(); snaps = []; cur = []
    for t in range(3000):
        g = run(g, p, 1, t)
        a = drive(g, rng)
        if t >= 2000:
            cur.append(a)
            if t % 50 == 0:
                snaps.append(g.copy())
    res["current"] = np.mean(cur)
    res["drv_excess"], res["drv_pers"], prof = window_stats(snaps)
    res["drv_grad"] = gradient(prof)
    # cut the drive
    for t in range(3000, 4000):
        g = run(g, p, 1, t)
    prof_after = g.astype(float).mean(axis=0)
    res["grad_left"] = gradient(prof_after) / res["drv_grad"] if res["drv_grad"] > 0 else np.nan
    return res

rng = np.random.default_rng(5)
R = rules(rng)
keys = ["closed_grad", "closed_excess", "drv_grad", "current", "drv_excess", "drv_pers", "grad_left"]
print("rule     " + "  ".join(f"{k:>13s}" for k in keys))
allr = []
for name, p in R:
    rs = [one(p, s) for s in (1, 2, 3)]
    m = {k: np.mean([r[k] for r in rs]) for k in keys}
    allr.append(m)
    print(f"{name:8s} " + "  ".join(f"{m[k]:13.3f}" for k in keys))
print("median   " + "  ".join(f"{np.median([m[k] for m in allr]):13.3f}" for k in keys))
