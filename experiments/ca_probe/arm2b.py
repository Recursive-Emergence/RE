"""Run 4, arm 2b: the full 2^16 checkerboard family, selected blind, two baths.

Family: a spin flips (one checkerboard sublattice per half-step) iff its
neighbour configuration (N, S, W, E up or down: 16 configurations) is in a set
F. All 65,536 rules are reversible. The Ising energy is conserved iff F only
contains configurations with exactly two up neighbours (6 of them): 64 rules.

CONFOUND FOUND IN ARM 2a, ADDRESSED HERE: arm 2a's cold edge was a Glauber
bath defined by the Ising energy, so it removes exactly the quantity Q2R
conserves. Here two baths are used:
  A  Ising Glauber edge at T = 1.5 (as in arm 2a; confounded, kept for comparison)
  B  ERASURE edge: edge cells set to 0 after every half-step. It knows no
     energy; it is a pure entropy sink (Landauer erasure).
AMENDMENT fixed before this run: activity = fraction of cells that differ
between t and t+2 (arm 2a's per-step measure was gamed by blinking).

Fitness (build-and-hold), blind to conservation: random start on 48x48; bath on
for 8000 steps; bath off (closed) for 2000 steps; order = mean |m| of 8x8
windows in columns 8..47. Rules with activity < 0.01 are scored 0.

Stages
  0  calibration: Q2R and 30 random rules, both baths (report only)
  1  all 64 Ising-conserving rules, both baths
  2  baseline: 200 random rules per bath
  3  evolution: 3 runs per bath; population 32, keep 8, 24 mutants (toggle 1-2
     configurations), 20 generations. Track d = number of configurations in F
     with != 2 up neighbours (d = 0 means the Ising energy is conserved).
  4  null: the same evolution with a random fitness, 2000 times (no
     simulation needed) -> distribution of the final best rule's d.
  5  classification of each run's best rule (after selection): exact energy
     conservation, and the scale test z on spin, energy, horizontal and vertical
     bond, activity fields.
Pre-set: under the null, P(final best d = 0) is computed; a real-fitness result
is significant if all 3 runs end at d = 0 and P_null(d = 0)^3 < 0.01.
"""
import numpy as np

L = 48
I, J = np.indices((L, L)); A_ = ((I + J) % 2 == 0); B_ = ~A_
EDGE = np.zeros((L, L), bool); EDGE[:, 0:4] = True
TWO = np.array([bin(c).count("1") == 2 for c in range(16)])
KS = [1, 2, 4, 8]

def config(s):
    """Neighbour configuration index (0..15) for a batch of grids (B, L, L)."""
    return (np.roll(s, 1, 1) * 8 + np.roll(s, -1, 1) * 4 + np.roll(s, 1, 2) * 2 + np.roll(s, -1, 2)).astype(np.int64)

def half(s, mask, fms, rng, bath):
    c = config(s)
    flip = mask[None] & fms[np.arange(len(fms))[:, None, None], c]
    if bath is not None:
        flip &= ~EDGE[None]
    s = s ^ flip.astype(np.uint8)
    if bath == "A":
        n = (np.roll(s, 1, 1) + np.roll(s, -1, 1) + np.roll(s, 1, 2) + np.roll(s, -1, 2)).astype(int)
        sg = 2 * s.astype(int) - 1
        dE = 2 * sg * (2 * n - 4)
        p = 1.0 / (1.0 + np.exp(np.clip(dE / 1.5, -50, 50)))
        r = np.ones(s.shape); r[:, :, 0:4] = rng.random((s.shape[0], L, 4))
        s = s ^ (mask[None] & EDGE[None] & (r < p)).astype(np.uint8)
    elif bath == "B":
        s = s.copy(); s[:, :, 0:4] = 0
    return s

def step(s, fms, rng, bath):
    return half(half(s, A_, fms, rng, bath), B_, fms, rng, bath)

def order(s):
    sg = (2 * s.astype(float) - 1)[:, :, 8:48]
    return np.abs(sg.reshape(s.shape[0], 6, 8, 5, 8).mean(axis=(2, 4))).mean(axis=(1, 2))

def fitness_batch(bits_list, bath, seed):
    """Build-and-hold fitness for many rules at once (one batched simulation)."""
    if not bits_list:
        return []
    rng = np.random.default_rng(seed)
    fms = np.array([fm_of(b) for b in bits_list])
    s = (rng.random((len(bits_list), L, L)) < 0.5).astype(np.uint8)
    t2 = step(step(s, fms, rng, None), fms, rng, None)
    active = (t2 != s).mean(axis=(1, 2)) >= 0.01
    for t in range(8000):
        s = step(s, fms, rng, bath)
    for t in range(2000):
        s = step(s, fms, rng, None)
    return list(np.where(active, order(s), 0.0))

def fitness(fm_bits, bath, seed):
    return fitness_batch([fm_bits], bath, seed)[0]

def fm_of(bits16):
    return np.array([(bits16 >> c) & 1 for c in range(16)], bool)

def d_of(bits16):
    return int(sum(((bits16 >> c) & 1) and not TWO[c] for c in range(16)))

Q2R = sum(1 << c for c in range(16) if TWO[c])
rng = np.random.default_rng(51)

print("STAGE 0  calibration")
for bath in ("A", "B"):
    f = fitness_batch([Q2R] + [int(rng.integers(0, 65536)) for _ in range(30)], bath, 1)
    q, rs = f[0], f[1:]
    print(f"  bath {bath}: Q2R {q:.3f}; 30 random rules: median {np.median(rs):.3f}, max {max(rs):.3f}", flush=True)

print("\nSTAGE 1  all 64 Ising-conserving rules")
cons = [sum(1 << c for c, b in zip([c for c in range(16) if TWO[c]], format(k, '06b')) if b == '1') for k in range(64)]
for bath in ("A", "B"):
    f = fitness_batch(cons, bath, 100)
    print(f"  bath {bath}: median {np.median(f):.3f}, max {max(f):.3f}, "
          f"rules above 0.3: {sum(x > 0.3 for x in f)} of 64", flush=True)

print("\nSTAGE 2  baseline: 200 random rules per bath")
base = {}
for bath in ("A", "B"):
    f = sum((fitness_batch([int(rng.integers(0, 65536)) for _ in range(100)], bath, 1000 + j) for j in range(2)), [])
    base[bath] = f
    print(f"  bath {bath}: median {np.median(f):.3f}, 95th pct {np.percentile(f, 95):.3f}, max {max(f):.3f}", flush=True)

def evolve(bath, run, fit):
    r = np.random.default_rng(run)
    pop = [int(r.integers(0, 65536)) for _ in range(32)]
    cache = {}
    def F(b):
        if b not in cache:
            cache[b] = fit([b])[0]
        return cache[b]
    def prefill(bs):
        new = list(dict.fromkeys(b for b in bs if b not in cache))
        for b, v in zip(new, fit(new)):
            cache[b] = v
    hist = []
    for g in range(20):
        prefill(pop)
        scored = sorted(pop, key=lambda b: -F(b))
        hist.append((g, F(scored[0]), d_of(scored[0])))
        keep = scored[:8]
        kids = []
        for _ in range(24):
            b = keep[int(r.integers(0, 8))]
            for _ in range(int(r.integers(1, 3))):
                b ^= 1 << int(r.integers(0, 16))
            kids.append(b)
        pop = keep + kids
    prefill(pop)
    best = sorted(pop, key=lambda b: -F(b))[0]
    return best, F(best), hist

print("\nSTAGE 3  evolution (3 runs per bath)")
bests = []
for bath in ("A", "B"):
    for run in range(3):
        best, fb, hist = evolve(bath, 200 + run, lambda bs: fitness_batch(bs, bath, 7))
        bests.append((bath, run, best, fb))
        traj = " ".join(f"{h[2]}" for h in hist[::4])
        print(f"  bath {bath} run {run}: best fitness {fb:.3f}, d = {d_of(best)}, "
              f"F has {bin(best).count('1')} configs; best-d every 4 generations: {traj}", flush=True)

print("\nSTAGE 4  null evolution with random fitness (2000 runs)")
dn = []
for k in range(2000):
    rr = np.random.default_rng(10_000 + k)
    vals = {}
    best, _, _ = evolve("null", 10_000 + k, lambda bs: [vals.setdefault(b, rr.random()) for b in bs])
    dn.append(d_of(best))
p0 = np.mean(np.array(dn) == 0)
print(f"  P_null(final best d = 0) = {p0:.4f};  median null d = {np.median(dn):.1f}")

print("\nSTAGE 5  classification of each run's best rule (after selection)")
def energy(s):
    sg = 2 * s.astype(int) - 1
    return (-(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))).mean() / 2
def zfit(t):
    return -np.polyfit(np.log(KS), np.log(np.maximum(np.array(t, float), 1e-9)), 1)[0]
def taus(ser, maxlag=1000):
    out = []
    for ki in range(len(KS)):
        x = np.array([v[ki] for v in ser]); x = x - x.mean(); c0 = np.mean(np.abs(x) ** 2) or 1.0
        tau = maxlag
        for lag in range(1, maxlag):
            if np.real(np.mean(x[:-lag] * np.conj(x[lag:]))) / c0 < np.exp(-1):
                tau = lag; break
        out.append(tau)
    return out
for bath, run, best, fb in bests:
    fm = np.array([fm_of(best)]); r = np.random.default_rng(3)
    s = (r.random((1, L, L)) < 0.5).astype(np.uint8); e0 = energy(s[0]); ce = True
    x = np.arange(L); W = [np.exp(-2j * np.pi * k * x / L) for k in KS]
    fields = {"spin": [], "energy": [], "hbond": [], "vbond": [], "activity": []}
    prev = s
    for t in range(6000):
        s = step(s, fm, r, None); ce &= abs(energy(s[0]) - e0) < 1e-12
        sg = 2 * s[0].astype(float) - 1
        hb = sg * np.roll(sg, -1, 1); vb = sg * np.roll(sg, -1, 0)
        for name, f in (("spin", sg), ("energy", -(hb + vb)), ("hbond", hb), ("vbond", vb),
                        ("activity", (s[0] != prev[0]).astype(float))):
            fields[name].append([f.sum(axis=0) @ w for w in W])
        prev = s
    z = {k: zfit(taus(v)) for k, v in fields.items()}
    print(f"  bath {bath} run {run}: d = {d_of(best)}, Ising energy conserved {ce}; z: " +
          ", ".join(f"{k} {v:.2f}" for k, v in z.items()), flush=True)
