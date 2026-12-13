"""Run 5b for RE #17: the same test with a FRAME edge (follow-up to run 5).

Run 5 FAILED its pre-set test. Diagnosis, recorded before this run: a rule
conserving vertical-bond energy E3 moves it only along its own column (each
column's E3 is separately conserved), so it can never reach an edge at fixed
columns; the vertical-edge bath could cool nothing. The mechanism proposed
post hoc: a world holds what its environment removes only if it CONSERVES that
quantity AND can CARRY it to where the environment is.
Prediction for run 5b, fixed now: with a frame edge (columns 0-3 AND rows 0-3)
every quantity can reach the sink, so each bath's top class is its own and the
permutation p < 0.01 (the same test as run 5). Changes from run 5: frame edge;
score measured in the interior block (rows and columns 16-47); classes are
assigned by NUMERIC conservation (run 5's single-flip rule missed a collective
invariant in one C0 rule); fixed seeds.

--- run 5's original description follows ---
Run 5 for RE #17: does the environment's quantity decide which worlds hold?

Arm 2b left one result standing: a conserved quantity helped a world build and
hold structure only when the environment removed that SAME quantity. Run 5
tests that directly by varying what the environment removes.

Three candidate energies on Ising spins (s = +-1):
  E1  all nearest-neighbour bonds         -sum s_i s_j  (horizontal + vertical)
  E2  horizontal bonds only               -sum s_i s_{i+x}
  E3  vertical bonds only                 -sum s_i s_{i+y}
Checkerboard rules flip a spin iff its neighbour configuration (N,S,W,E) is in
F. Exact conservation, by the flip's energy change:
  E1 conserved iff F only holds configurations with exactly two up neighbours
  E2 conserved iff F only holds configurations with W != E
  E3 conserved iff F only holds configurations with N != S
Classes (30 rules each, sampled; conservation verified numerically):
  C1 conserves E1 but not E2 or E3   C2 conserves E2 but not E1
  C3 conserves E3 but not E1         C0 random (conserves none)
Baths: a Glauber edge (columns 0-3, T = 1.5) whose energy is E1, E2 or E3.
Protocol: random start on 48x48; bath on 8000 steps; closed 2000 steps.
Score = HELD: minus the bath's own energy per bond in columns 16-47 after the
closed phase (0 = random; positive = the environment's removal stayed removed).
Rules with two-step activity < 1% are excluded.

Pre-set test: the relational reading predicts a DIAGONAL pattern, bath k giving
class Ck the highest mean HELD. Statistic D = mean of the three diagonal cells
minus mean of the off-diagonal cells (C1-C3 only). p = fraction of 10,000
shuffles of class labels (within each bath) with D at least as large.
Significant if p < 0.01 AND each bath's top class is its own class.
"""
import numpy as np

L = 48
I, J = np.indices((L, L)); A_ = ((I + J) % 2 == 0); B_ = ~A_
EDGE = np.zeros((L, L), bool); EDGE[:, 0:4] = True; EDGE[0:4, :] = True
UP = lambda c, b: (c >> b) & 1                     # bits: N=3, S=2, W=1, E=0
T2 = [c for c in range(16) if bin(c).count("1") == 2]
HW = [c for c in range(16) if UP(c, 1) != UP(c, 0)]
VN = [c for c in range(16) if UP(c, 3) != UP(c, 2)]

def config(s):
    return (np.roll(s, 1, 1) * 8 + np.roll(s, -1, 1) * 4 + np.roll(s, 1, 2) * 2 + np.roll(s, -1, 2)).astype(np.int64)

def local_field(s, which):
    sg = 2 * s.astype(int) - 1
    h = np.roll(sg, 1, 2) + np.roll(sg, -1, 2)     # W + E
    v = np.roll(sg, 1, 1) + np.roll(sg, -1, 1)     # N + S
    return {"E1": h + v, "E2": h, "E3": v}[which], sg

def half(s, mask, fms, rng, bath):
    c = config(s)
    flip = mask[None] & fms[np.arange(len(fms))[:, None, None], c]
    if bath is not None:
        flip &= ~EDGE[None]
    s = s ^ flip.astype(np.uint8)
    if bath is not None:
        hloc, sg = local_field(s, bath)
        dE = 2 * sg * hloc
        p = 1.0 / (1.0 + np.exp(np.clip(dE / 1.5, -50, 50)))
        r = np.where(EDGE[None], rng.random(s.shape), 1.0)
        s = s ^ (mask[None] & EDGE[None] & (r < p)).astype(np.uint8)
    return s

def step(s, fms, rng, bath):
    return half(half(s, A_, fms, rng, bath), B_, fms, rng, bath)

def energies(s, cols=slice(16, 48), rows=slice(16, 48)):
    sg = (2 * s.astype(int) - 1)
    h = -(sg * np.roll(sg, -1, 2))[..., rows, cols].mean(axis=(-2, -1))
    v = -(sg * np.roll(sg, -1, 1))[..., rows, cols].mean(axis=(-2, -1))
    return {"E1": (h + v) / 2, "E2": h, "E3": v}

def run_batch(bits, bath, seed):
    rng = np.random.default_rng(seed)
    fms = np.array([[(b >> c) & 1 for c in range(16)] for b in bits], bool)
    s = (rng.random((len(bits), L, L)) < 0.5).astype(np.uint8)
    t2 = step(step(s, fms, rng, None), fms, rng, None)
    active = (t2 != s).mean(axis=(1, 2)) >= 0.01
    for t in range(8000):
        s = step(s, fms, rng, bath)
    for t in range(2000):
        s = step(s, fms, rng, None)
    held = -energies(s)[bath]
    return np.where(active, held, np.nan)

def conserves(b, which):
    allowed = {"E1": T2, "E2": HW, "E3": VN}[which]
    return all(c in allowed for c in range(16) if (b >> c) & 1)

rng = np.random.default_rng(61)
def sample(cls):
    while True:
        if cls == "C1":
            sub = [c for c in T2 if rng.random() < 0.5]
            b = sum(1 << c for c in sub)
            ok = conserves(b, "E1") and not conserves(b, "E2") and not conserves(b, "E3")
        elif cls == "C2":
            b = sum(1 << c for c in HW if rng.random() < 0.5)
            ok = conserves(b, "E2") and not conserves(b, "E1")
        elif cls == "C3":
            b = sum(1 << c for c in VN if rng.random() < 0.5)
            ok = conserves(b, "E3") and not conserves(b, "E1")
        else:
            b = int(rng.integers(0, 65536))
            ok = not any(conserves(b, w) for w in ("E1", "E2", "E3"))
        if ok and b:
            return b

# CONTROL: verify conservation numerically for every sampled rule
def numeric_conserved(b):
    r = np.random.default_rng(1)
    fm = np.array([[(b >> c) & 1 for c in range(16)]], bool)
    s = (r.random((1, L, L)) < 0.5).astype(np.uint8)
    e0 = {k: float(v[0]) for k, v in energies(s, slice(0, L), slice(0, L)).items()}
    ok = {k: True for k in e0}
    for t in range(50):
        s = step(s, fm, r, None)
        e = energies(s, slice(0, L), slice(0, L))
        for k in ok:
            ok[k] &= abs(float(e[k][0]) - e0[k]) < 1e-12
    return ok
classes = {k: [] for k in ("C1", "C2", "C3", "C0")}
for k in classes:
    seen = set()
    while len(classes[k]) < 30:
        b = sample(k)
        if b in seen:
            continue
        ok = numeric_conserved(b)
        want = {"C1": "E1", "C2": "E2", "C3": "E3", "C0": None}[k]
        good = (ok[want] and sum(ok.values()) == 1) if want else not any(ok.values())
        if k == "C2" or k == "C3":
            good = ok[want] and not ok["E1"]
        if good:
            seen.add(b); classes[k].append(b)

bad = 0
for k, bs in classes.items():
    want = {"C1": "E1", "C2": "E2", "C3": "E3", "C0": None}[k]
    for b in bs:
        ok = numeric_conserved(b)
        if want and not ok[want]:
            bad += 1
        if not want and any(ok.values()):
            bad += 1
print(f"control: conservation as claimed for all sampled rules: {bad == 0} ({bad} mismatches)")

res = {}
for bath in ("E1", "E2", "E3"):
    for k, bs in classes.items():
        res[(bath, k)] = run_batch(bs, bath, 1000 * int(bath[1]) + {'C1': 1, 'C2': 2, 'C3': 3, 'C0': 0}[k])
    print(f"bath {bath} done", flush=True)

print("\nmean HELD (minus the bath's energy per bond after closing; 0 = random)")
print("           C1(E1)   C2(E2)   C3(E3)   C0(none)   active counts")
for bath in ("E1", "E2", "E3"):
    row = [np.nanmean(res[(bath, k)]) for k in ("C1", "C2", "C3", "C0")]
    cnt = [int(np.sum(~np.isnan(res[(bath, k)]))) for k in ("C1", "C2", "C3", "C0")]
    print(f"bath {bath}   " + "  ".join(f"{x:+.3f}" for x in row) + f"     {cnt}")

def D(r):
    diag = np.mean([np.nanmean(r[(b, c)]) for b, c in (("E1", "C1"), ("E2", "C2"), ("E3", "C3"))])
    off = np.mean([np.nanmean(r[(b, c)]) for b in ("E1", "E2", "E3") for c in ("C1", "C2", "C3")
                   if (b, c) not in (("E1", "C1"), ("E2", "C2"), ("E3", "C3"))])
    return diag - off
d_obs = D(res)
pr = np.random.default_rng(9); ge = 0
for t in range(10000):
    sh = {}
    for bath in ("E1", "E2", "E3"):
        pool = np.concatenate([res[(bath, c)] for c in ("C1", "C2", "C3")])
        pr.shuffle(pool)
        for i, c in enumerate(("C1", "C2", "C3")):
            sh[(bath, c)] = pool[i * 30:(i + 1) * 30]
    ge += D(sh) >= d_obs
p = (ge + 1) / 10001
tops = {bath: max(("C1", "C2", "C3", "C0"), key=lambda c: np.nanmean(res[(bath, c)])) for bath in ("E1", "E2", "E3")}
print(f"\nD = {d_obs:+.3f}; permutation p = {p:.4f}; top class per bath: {tops}")
own = all(tops[b] == {"E1": "C1", "E2": "C2", "E3": "C3"}[b] for b in tops)
print(f"PRE-SET TEST {'PASSED' if p < 0.01 and own else 'FAILED'} (p < 0.01 and each bath's top class is its own)")
