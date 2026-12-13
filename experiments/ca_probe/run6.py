"""Run 6 for RE #17: coupled worlds that are NOT designed to match.

ORIGINAL QUESTION (fixed): does energy emerge from information?
Sub-claim tested here (claim c, the only open route): selecting for lasting
structure picks out a conserved quantity, here one SHARED by a system and its
environment although neither rule was built to share it.

World: one closed, reversible 64x64 torus. Columns 0-11 are the SYSTEM, columns
12-63 the ENVIRONMENT. Each region has its own checkerboard rule (a set F of the
16 neighbour configurations that trigger a flip), drawn independently. A flip
depends only on the other sublattice, so the whole world is reversible. There
is no bath and no designed energy.
Start: system random (high entropy); environment almost cold: zeros with 3% ones
(low energy for every bond energy alike, so it privileges none of them).
AMENDMENT before any selection run: the first protocol started the environment
at exactly all zeros. Its positive control FAILED (Q2R|Q2R order 0.066, below
random): a perfectly ordered region is impenetrable under Q2R, since a border
spin has at most one up neighbour and a flip needs exactly two, so no energy
could enter (environment energy stayed at -1.000 for 40,000 steps). A sink
needs fluctuations. With 3% ones, Q2R|Q2R cools the system to -0.66 per bond
and orders it (0.5-0.64) by step 6000.
Fitness, blind: mean |m| of 8x8 windows in system columns 2-9 at step 8000,
set to 0 if fewer than 1% of system cells change over two steps (frozen).
Selection: genome = (F_sys, F_env), 32 bits; population 32, keep 8, 24 mutants
(toggle 1-2 bits), 20 generations, 3 independent runs.

Controls, run first:
  positive  Q2R | Q2R. Ising energy is shared; the environment is 52/64 of the
            world and starts near -0.88 per bond, so the shared energy settles
            low enough for the system to order (checked: 0.5-0.64 at step 6000).
  negative  100 random pairs (baseline distribution).
  STOP RULE: if Q2R|Q2R does not beat the random 95th percentile, the protocol
  cannot detect the effect and no conclusion is drawn.

Classification of each run's winner (separate code, after selection):
  shared    the composite world conserves one of E1 (all bonds), E2
            (horizontal), E3 (vertical) or M (count of ones), checked
            numerically, AND the scale test (z) shows that field travelling
  template  more than 90% of system cells equal the environment's value 0
            (the system copied the environment's state inward)
  trap      neither: structure held with no shared conserved quantity
Null: 2000 evolutions with random fitness give P_null(shared) for the final
winner (shared judged by the single-flip criterion on both rules, which is
sufficient, so this null rate is an upper-bound-free estimate of chance sharing).

PRE-REGISTERED VERDICT
  SUPPORT  if at least 2 of 3 runs end on a 'shared' winner and the binomial
           probability of that under P_null is < 0.01.
  AGAINST  if at most 1 run ends 'shared', or the winners are templates or traps.
"""
import numpy as np

L = 64
SYS = np.zeros((L, L), bool); SYS[:, 0:12] = True
I, J = np.indices((L, L)); A_ = ((I + J) % 2 == 0); B_ = ~A_
UP = lambda c, b: (c >> b) & 1
T2 = [c for c in range(16) if bin(c).count("1") == 2]
HW = [c for c in range(16) if UP(c, 1) != UP(c, 0)]
VN = [c for c in range(16) if UP(c, 3) != UP(c, 2)]
KS = [1, 2, 4, 8]

def config(s):
    return (np.roll(s, 1, 1) * 8 + np.roll(s, -1, 1) * 4 + np.roll(s, 1, 2) * 2 + np.roll(s, -1, 2)).astype(np.int64)

def half(s, mask, fs, fe):
    c = config(s); idx = np.arange(len(fs))[:, None, None]
    flip = np.where(SYS[None], fs[idx, c], fe[idx, c]) & mask[None]
    return s ^ flip.astype(np.uint8)

def step(s, fs, fe):
    return half(half(s, A_, fs, fe), B_, fs, fe)

def bits(b):
    return np.array([(b >> c) & 1 for c in range(16)], bool)

def order_sys(s):
    sg = (2 * s.astype(float) - 1)[:, :, 2:10]
    return np.abs(sg.reshape(s.shape[0], 8, 8, 1, 8).mean(axis=(2, 4))).mean(axis=(1, 2))

def fitness(pairs, seed=5):
    if not pairs:
        return []
    rng = np.random.default_rng(seed)
    fs = np.array([bits(a) for a, _ in pairs]); fe = np.array([bits(b) for _, b in pairs])
    s = (rng.random((len(pairs), L, L)) < 0.03).astype(np.uint8)
    s[:, :, 0:12] = rng.random((len(pairs), L, 12)) < 0.5
    for t in range(8000):
        s = step(s, fs, fe)
    s2 = step(step(s, fs, fe), fs, fe)
    active = (s2 != s)[:, :, 0:12].mean(axis=(1, 2)) >= 0.01
    return list(np.where(active, order_sys(s), 0.0))

def conserves(b, which):
    if which == "M":
        return b == 0
    allowed = {"E1": T2, "E2": HW, "E3": VN}[which]
    return all(c in allowed for c in range(16) if (b >> c) & 1)

def shared_genome(pair):
    return any(conserves(pair[0], q) and conserves(pair[1], q) for q in ("E1", "E2", "E3"))

Q2R = sum(1 << c for c in T2)
rng = np.random.default_rng(71)

print("CONTROLS")
pos = fitness([(Q2R, Q2R)])[0]
neg = []
for j in range(4):
    neg += fitness([(int(rng.integers(0, 65536)), int(rng.integers(0, 65536))) for _ in range(25)], seed=100 + j)
p95 = float(np.percentile(neg, 95))
print(f"  positive Q2R|Q2R: {pos:.3f};  100 random pairs: median {np.median(neg):.3f}, 95th pct {p95:.3f}, max {max(neg):.3f}")
if pos <= p95:
    print("  STOP RULE: the positive control does not beat the random 95th percentile; no conclusion.")
    raise SystemExit

def evolve(run, fit):
    r = np.random.default_rng(run)
    pop = [(int(r.integers(0, 65536)), int(r.integers(0, 65536))) for _ in range(32)]
    cache = {}
    def prefill(ps):
        new = list(dict.fromkeys(p for p in ps if p not in cache))
        for p, v in zip(new, fit(new)):
            cache[p] = v
    hist = []
    for g in range(20):
        prefill(pop)
        scored = sorted(pop, key=lambda p: -cache[p])
        hist.append((round(cache[scored[0]], 3), shared_genome(scored[0])))
        keep = scored[:8]; kids = []
        for _ in range(24):
            a, b = keep[int(r.integers(0, 8))]
            for _ in range(int(r.integers(1, 3))):
                k = int(r.integers(0, 32))
                if k < 16:
                    a ^= 1 << k
                else:
                    b ^= 1 << (k - 16)
            kids.append((a, b))
        pop = keep + kids
    prefill(pop)
    best = sorted(pop, key=lambda p: -cache[p])[0]
    return best, cache[best], hist

print("\nEVOLUTION (3 runs)")
winners = []
for run in range(3):
    best, fb, hist = evolve(300 + run, fitness)
    winners.append(best)
    print(f"  run {run}: best fitness {fb:.3f}; genome-shared {shared_genome(best)}; "
          f"best fitness every 5 generations: {[h[0] for h in hist[::5]]}", flush=True)

print("\nNULL (2000 evolutions, random fitness)")
ns = []
for k in range(2000):
    rr = np.random.default_rng(20_000 + k); vals = {}
    best, _, _ = evolve(20_000 + k, lambda ps: [vals.setdefault(p, rr.random()) for p in ps])
    ns.append(shared_genome(best))
p_null = float(np.mean(ns))
print(f"  P_null(shared) = {p_null:.4f}")

print("\nCLASSIFICATION of each winner (after selection)")
def energies(s):
    sg = 2 * s.astype(int) - 1
    h = -(sg * np.roll(sg, -1, 1)).mean(); v = -(sg * np.roll(sg, -1, 0)).mean()
    return {"E1": (h + v) / 2, "E2": h, "E3": v, "M": float(s.mean())}
def tau(x, maxlag=1000):
    x = np.array(x); x = x - x.mean(); c0 = np.mean(np.abs(x) ** 2) or 1.0
    for lag in range(1, maxlag):
        if np.real(np.mean(x[:-lag] * np.conj(x[lag:]))) / c0 < np.exp(-1):
            return lag
    return maxlag
n_shared = 0
for run, (a, b) in enumerate(winners):
    fs = np.array([bits(a)]); fe = np.array([bits(b)]); r = np.random.default_rng(3)
    s = (r.random((1, L, L)) < 0.03).astype(np.uint8); s[:, :, 0:12] = r.random((1, L, 12)) < 0.5
    e0 = energies(s[0]); cons = {q: True for q in e0}
    for t in range(200):
        s = step(s, fs, fe); e = energies(s[0])
        for q in cons:
            cons[q] &= abs(e[q] - e0[q]) < 1e-12
    for t in range(7800):
        s = step(s, fs, fe)
    template = float((s[0][:, 0:12] == 0).mean())   # environment is mostly 0
    # scale test on the conserved fields, from a random start (equilibrium transport)
    s = (r.random((1, L, L)) < 0.5).astype(np.uint8); x = np.arange(L)
    ser = {q: {k: [] for k in KS} for q in ("E1", "E2", "E3", "M")}
    for t in range(4000):
        s = step(s, fs, fe); sg = 2 * s[0].astype(float) - 1
        hb = -(sg * np.roll(sg, -1, 1)); vb = -(sg * np.roll(sg, -1, 0))
        for q, f in (("E1", hb + vb), ("E2", hb), ("E3", vb), ("M", s[0].astype(float))):
            col = f.sum(axis=0)
            for k in KS:
                ser[q][k].append(col @ np.exp(-2j * np.pi * k * x / L))
    z = {q: -np.polyfit(np.log(KS), np.log([max(tau(ser[q][k]), 1) for k in KS]), 1)[0] for q in ser}
    shared_q = [q for q in cons if cons[q] and z[q] >= 1.5]
    if shared_q:
        cat = "shared"; n_shared += 1
    elif template > 0.9:
        cat = "template"
    else:
        cat = "trap"
    print(f"  run {run}: F_sys={[c for c in range(16) if a >> c & 1]} F_env={[c for c in range(16) if b >> c & 1]}")
    print(f"     conserved numerically: {[q for q in cons if cons[q]]}; z: " +
          ", ".join(f"{q} {v:.2f}" for q, v in z.items()) +
          f"; system cells equal to env value 0: {template:.2f}  -> {cat.upper()}")

from math import comb
p_bin = sum(comb(3, k) * p_null ** k * (1 - p_null) ** (3 - k) for k in range(2, 4))
print(f"\nshared winners: {n_shared} of 3; binomial P(>=2 shared | P_null) = {p_bin:.4f}")
verdict = "SUPPORT" if n_shared >= 2 and p_bin < 0.01 else "AGAINST"
print(f"PRE-REGISTERED VERDICT: {verdict}")
