"""Run 1 for RE #17: does persistence appear only in rules that conserve something?

Working hypothesis (author, 2026-12-12, still being developed): energy is the
conserved quantity that information-preserving local dynamics need in order to
keep any structure.

Design
  * Rules: reversible Margolus block rules (permutations of the 16 block states),
    drawn from four pools. The pool is NOT used in the analysis; each rule's
    conserved quantities are found by a solver, and persistence is measured
    blind to them.
      - uniform: any permutation of the 16 states
      - count:   random permutation within each count-of-ones class
      - diagonal: random permutation within each (tl+br, tr+bl) class
      - near-count: a count-conserving rule with ONE transposition that breaks
        conservation (a minimal perturbation, the hardest negative)
  * Conserved quantities searched (a restricted class): Q = sum over cells of
    a[sublattice(cell)] * cell, with 4 sublattice weights. Every 2x2 block holds
    one cell of each sublattice in both phases, so Q is conserved iff the block
    rule preserves a.x for both phase labellings. Solved as a null space.
    "None found" means none in THIS class.
  * Structure: start with the left half dense (0.40) and the right half sparse
    (0.10), like a hot and a cold body in contact. Persistence = how much of the
    initial left-right density contrast remains after T steps (1 = all, 0 = none).
  * Energy role: in the equilibrium of a lattice gas the conserved density sets
    the statistics of every small window (binomial at that density). Check
    whether the long-run global density remembers the initial one (0.25), or
    forgets it and drifts to 1/2.
Controls: reversibility of every rule is re-checked by running back.
"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import bits, popcount, run, run_back

N = 128
rng = np.random.default_rng(11)

# position -> sublattice, for the two Margolus phases (tl, tr, bl, br)
PH0 = [0, 1, 2, 3]          # (0,0) (0,1) (1,0) (1,1)
PH1 = [3, 2, 1, 0]          # offset by (1,1): tl sits on (1,1), etc.

def invariants(p):
    """Basis of sublattice weights a in R^4 with a.x conserved in both phases."""
    rows = []
    for s in range(16):
        d = np.array(bits(s), float) - np.array(bits(p[s]), float)
        for lab in (PH0, PH1):
            r = np.zeros(4)
            for pos in range(4):
                r[lab[pos]] += d[pos]
            rows.append(r)
    A = np.array(rows)
    _, sv, vt = np.linalg.svd(A)
    null = vt[np.sum(sv > 1e-9):]
    return null                         # each row is one conserved weighting

def perm_within(classes):
    p = list(range(16))
    for cls in classes.values():
        for a, b in zip(cls, rng.permutation(cls)):
            p[a] = int(b)
    return p

def pool(kind):
    if kind == "uniform":
        return [int(x) for x in rng.permutation(16)]
    if kind == "count":
        cl = {}
        for s in range(16):
            cl.setdefault(popcount(s), []).append(s)
        return perm_within(cl)
    if kind == "diagonal":
        cl = {}
        for s in range(16):
            tl, tr, bl, br = bits(s)
            cl.setdefault((tl + br, tr + bl), []).append(s)
        return perm_within(cl)
    if kind == "near-count":
        p = pool("count")
        while True:                      # swap the images of two states of different counts
            a, b = rng.choice(16, 2, replace=False)
            if popcount(a) != popcount(b):
                p[a], p[b] = p[b], p[a]
                return p

def start():
    g = np.zeros((N, N), np.uint8)
    g[:, : N // 2] = rng.random((N, N // 2)) < 0.40
    g[:, N // 2:] = rng.random((N, N // 2)) < 0.10
    return g

def contrast(g):
    return g[:, : N // 2].mean() - g[:, N // 2:].mean()

rows = []
for kind in ("uniform", "count", "diagonal", "near-count"):
    for k in range(25):
        p = pool(kind)
        inv = invariants(p)
        g0 = start(); c0 = contrast(g0)
        g = run(g0, p, 50)
        c50 = contrast(g) / c0
        g = run(g, p, 250, 50)
        assert np.array_equal(run_back(g, p, 300), g0), "not reversible"
        c300 = contrast(g) / c0
        g = run(g, p, 1700, 300)
        c2000 = contrast(g) / c0
        fixed = sum(1 for i in range(16) if p[i] == i)
        rows.append((kind, len(inv), c300, c2000, g.mean(), c50, fixed))

print("pool        n  invariants(min..max)  contrast@300  contrast@2000  density@2000 (start 0.25)")
for kind in ("uniform", "count", "diagonal", "near-count"):
    r = [x for x in rows if x[0] == kind]
    ni = [x[1] for x in r]
    print(f"{kind:10s} {len(r):3d}   {min(ni)}..{max(ni)}"
          f"          {np.median([x[2] for x in r]):6.3f}        {np.median([x[3] for x in r]):6.3f}"
          f"        {np.median([x[4] for x in r]):.3f}")

print("\nBy SOLVER result, blind to pool:")
for has in (False, True):
    r = [x for x in rows if (x[1] > 0) == has]
    if not r:
        continue
    c = np.array([x[3] for x in r])
    print(f"  conserved quantity {'found' if has else 'none '}: {len(r):3d} rules; "
          f"contrast@2000 median {np.median(c):.3f}, max {c.max():.3f}, min {c.min():.3f}")
none_max = max(x[3] for x in rows if x[1] == 0)
some_min = min(x[3] for x in rows if x[1] > 0)
print(f"\nSeparation: max contrast with none = {none_max:.3f}; min with some = {some_min:.3f}"
      f"  -> {'clean split' if none_max < some_min else 'OVERLAP'}")

print("\nEarly separation (blind to pool):")
for T, col in (("50", 5), ("300", 2)):
    a = [abs(x[col]) for x in rows if x[1] == 0]
    b = [abs(x[col]) for x in rows if x[1] > 0]
    print(f"  |contrast|@{T}: none max {max(a):.3f}; found min {min(b):.3f}; "
          f"found below none-max: {sum(1 for v in b if v <= max(a))}/{len(b)}")
print("\nFound-rules that keep >0.9 of the contrast at 2000 (near-frozen?):")
for x in rows:
    if x[1] > 0 and x[3] > 0.9:
        print(f"  pool={x[0]} invariants={x[1]} fixed block states={x[6]}/16 contrast@2000={x[3]:.3f}")
