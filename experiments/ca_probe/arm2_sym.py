"""Run 4, arm 2a: the complete symmetric checkerboard family, selected blind.

Family: 32 rules, one per subset F of {0,1,2,3,4}. Each half-step flips every
spin of one checkerboard sublattice whose number of up neighbours is in F.
Every rule is reversible. Flipping a spin with n up neighbours changes the
Ising energy unless n = 2, so exactly two rules conserve that energy:
F = {} (does nothing) and F = {2} (Q2R).

Stage 1, SELECTION (no access to conserved quantities):
  activity    fraction of spins flipped per step (rules below 0.01 are inactive
              and excluded from ranking: frozen rules persist trivially)
  keep        memory of an ordered start after 2000 steps: mean over two starts
              (left up / right down with 5% noise; left 80% up / right 20% up)
              of the remaining left-right magnetisation contrast
  build-hold  random start; a cold Glauber edge (T = 1.5, columns 0-3) for
              30000 steps; then closed for 10000 steps; order = mean |m| of 8x8
              windows in the bulk at the end
Stage 2, CLASSIFICATION (separate, after ranking): exact conservation of the
  Ising energy, of the magnetisation, and the scale test (z) on three fields.
Fixed in advance: report Q2R's rank among active rules in each score; a rank
of 1 of n active rules has probability 1/n under no relation.
"""
import numpy as np

L = 64
I, J = np.indices((L, L))
A = ((I + J) % 2 == 0); B = ~A
EDGE = np.zeros((L, L), bool); EDGE[:, 0:4] = True
KS = [1, 2, 4, 8]

def fmask(F):
    m = np.zeros(5, bool)
    for n in F:
        m[n] = True
    return m

def nb(s):
    return np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1)

def half(s, mask, fm, rng=None, T=None):
    n = nb(s)
    flip = mask & fm[n]
    if T is not None:
        flip &= ~EDGE
        sg = 2 * s.astype(int) - 1
        dE = 2 * sg * (2 * n - 4)
        p = 1.0 / (1.0 + np.exp(np.clip(dE / T, -50, 50)))
        r = np.ones((L, L)); r[:, 0:4] = rng.random((L, 4))
        flip |= mask & EDGE & (r < p)
    return s ^ flip.astype(np.uint8)

def step(s, fm, rng=None, T=None):
    return half(half(s, A, fm, rng, T), B, fm, rng, T)

def energy(s):
    sg = 2 * s.astype(int) - 1
    return (-(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))).mean() / 2

def order(s, cols=slice(8, L)):
    sg = (2 * s.astype(float) - 1)[:, cols]
    h, w = sg.shape; w -= w % 8
    return np.abs(sg[:, :w].reshape(h // 8, 8, w // 8, 8).mean(axis=(1, 3))).mean()

def contrast(s):
    sg = 2 * s.astype(float) - 1
    return sg[:, : L // 2].mean() - sg[:, L // 2:].mean()

def keep_and_activity(fm, rng):
    mem, act = [], []
    for pl, pr in ((0.95, 0.05), (0.80, 0.20)):
        s = np.zeros((L, L), np.uint8)
        s[:, : L // 2] = rng.random((L, L // 2)) < pl
        s[:, L // 2:] = rng.random((L, L // 2)) < pr
        c0 = contrast(s); flips = 0
        for t in range(2000):
            s2 = step(s, fm); flips += int((s2 != s).sum()); s = s2
        mem.append(contrast(s) / c0); act.append(flips / (2000 * L * L))
    return float(np.mean(mem)), float(np.mean(act))

def build_hold(fm, rng):
    s = (rng.random((L, L)) < 0.5).astype(np.uint8)
    for t in range(30000):
        s = step(s, fm, rng, 1.5)
    built = order(s)
    for t in range(10000):
        s = step(s, fm)
    return built, order(s)

# ---------------- stage 2 tools (used only after ranking) ----------------
def zfit(t):
    return -np.polyfit(np.log(KS), np.log(np.maximum(np.array(t, float), 1e-9)), 1)[0]

def tau_series(series, maxlag=1200):
    out = []
    for ki in range(len(KS)):
        x = np.array([v[ki] for v in series]); x = x - x.mean()
        c0 = np.mean(np.abs(x) ** 2) or 1.0
        tau = maxlag
        for lag in range(1, maxlag):
            if np.real(np.mean(x[:-lag] * np.conj(x[lag:]))) / c0 < np.exp(-1):
                tau = lag; break
        out.append(tau)
    return out

def scale_test(fm, rng, steps=8000):
    s = (rng.random((L, L)) < 0.5).astype(np.uint8)
    for t in range(500):
        s = step(s, fm)
    x = np.arange(L); W = [np.exp(-2j * np.pi * k * x / L) for k in KS]
    fields = {"spin": [], "energy": [], "activity": []}
    prev = s
    for t in range(steps):
        s = step(s, fm)
        sg = 2 * s.astype(float) - 1
        e = -(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))
        for name, f in (("spin", sg), ("energy", e), ("activity", (s != prev).astype(float))):
            col = f.sum(axis=0)
            fields[name].append([col @ w for w in W])
        prev = s
    return {k: zfit(tau_series(v)) for k, v in fields.items()}

def conserved_exactly(fm, rng):
    s = (rng.random((L, L)) < 0.5).astype(np.uint8)
    e0, m0 = energy(s), s.sum(); ce = cm = True
    for t in range(300):
        s = step(s, fm)
        ce &= abs(energy(s) - e0) < 1e-12; cm &= s.sum() == m0
    return ce, cm

rng = np.random.default_rng(31)
rows = []
for code in range(32):
    F = [n for n in range(5) if code >> n & 1]
    fm = fmask(F)
    keep, act = keep_and_activity(fm, rng)
    built, held = build_hold(fm, rng)
    rows.append({"F": F, "act": act, "keep": keep, "built": built, "held": held, "fm": fm})
    print(f"F={str(F):16s} activity {act:.3f}  keep {keep:+.3f}  built {built:.3f}  held {held:.3f}", flush=True)

active = [r for r in rows if r["act"] >= 0.01]
print(f"\nactive rules: {len(active)} of 32")
for score in ("keep", "held"):
    ranked = sorted(active, key=lambda r: -r[score])
    q2r = next(i for i, r in enumerate(ranked) if r["F"] == [2]) + 1
    print(f"\nSTAGE 1 ranking by {score}: Q2R ranks {q2r} of {len(active)}. Top 5:")
    for r in ranked[:5]:
        print(f"  F={str(r['F']):16s} {score} {r[score]:+.3f}  activity {r['act']:.3f}")

print("\nSTAGE 2 classification of the top 5 by each score (computed after ranking):")
top = {id(r): r for s in ("keep", "held") for r in sorted(active, key=lambda r: -r[s])[:5]}
for r in top.values():
    ce, cm = conserved_exactly(r["fm"], rng)
    z = scale_test(r["fm"], rng)
    print(f"  F={str(r['F']):16s} Ising energy conserved: {ce}; magnetisation conserved: {cm};"
          f" z spin {z['spin']:.2f}, energy {z['energy']:.2f}, activity {z['activity']:.2f}")
