"""Run 4, arm 1: rules that conserve nothing exactly.

Part A, SCREEN: 600 random reversible block rules with no exact linear
  conserved quantity (run 1's solver). Each is run briefly on a 64x64 grid and
  the relaxation time of the density's largest-scale mode is measured. A rule
  with no conservation relaxes within a few steps at every scale; any rule
  whose k = 1 mode takes longer than 8 steps is re-measured at four scales
  (z fit) on 64 and 128. The 'emergent' signature, fixed in advance: z >= 1.5
  at large scales in a rule with no exact linear conserved quantity. Any hit is
  then checked for a conserved quantity of wider support (block-pair counts).
Part B, PERTURBED Q2R: Q2R plus, with probability eps per site per half-step,
  an extra flip of a spin with exactly one or three up neighbours (which
  changes the Ising energy). eps from 1e-1 down to 1e-4. Lifetime of the
  energy's k = 1 mode versus eps. Expectation stated in advance: lifetime grows
  like 1/eps until it reaches the conserved value set by the grid size;
  exponentially long lifetimes (the prethermal kind) are NOT expected here,
  because nothing in this rule plays the role of a fast drive.
"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from margolus import run
from ensemble_tools import invariants

rng = np.random.default_rng(41)
KS = [1, 2, 4, 8]

def tau_k(series, maxlag):
    x = np.array(series); x = x - x.mean()
    c0 = np.mean(np.abs(x) ** 2) or 1.0
    for lag in range(1, maxlag):
        if np.real(np.mean(x[:-lag] * np.conj(x[lag:]))) / c0 < np.exp(-1):
            return lag
    return maxlag

def density_taus(p, L, steps, ks):
    g = (rng.random((L, L)) < 0.3).astype(np.uint8)
    g = run(g, p, 200)
    x = np.arange(L); W = {k: np.exp(-2j * np.pi * k * x / L) for k in ks}
    ser = {k: [] for k in ks}
    for t in range(200, 200 + steps, 2):
        g = run(g, p, 2, t)
        c = g.sum(axis=0).astype(float)
        for k in ks:
            ser[k].append(c @ W[k])
    return [2 * tau_k(ser[k], len(ser[k]) // 3) for k in ks]

print("PART A: screen of rules with no exact linear conserved quantity")
screened, flagged = 0, []
while screened < 600:
    p = [int(v) for v in rng.permutation(16)]
    if len(invariants(p)):
        continue
    screened += 1
    t1 = density_taus(p, 64, 400, [1])[0]
    if t1 > 8:
        flagged.append(p)
print(f"  screened {screened}; flagged (k=1 relaxation > 8 steps): {len(flagged)}")
for p in flagged:
    z = []
    for L in (64, 128):
        t = density_taus(p, L, 6000, KS)
        z.append(-np.polyfit(np.log(KS), np.log(np.maximum(t, 1)), 1)[0])
    print(f"  flagged rule {p}: z (L=64, 128) = {z[0]:.2f}, {z[1]:.2f}")

print("\nPART B: perturbed Q2R, energy lifetime versus eps (L = 64)")
L = 64
I, J = np.indices((L, L)); A = ((I + J) % 2 == 0); B = ~A
def nb(s):
    return np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1)
def half(s, mask, eps):
    n = nb(s)
    flip = mask & (n == 2)
    if eps:
        flip |= mask & ((n == 1) | (n == 3)) & (rng.random((L, L)) < eps)
    return s ^ flip.astype(np.uint8)
x = np.arange(L); W1 = np.exp(-2j * np.pi * x / L)
for eps in (1e-1, 1e-2, 1e-3, 1e-4, 0.0):
    s = (rng.random((L, L)) < 0.5).astype(np.uint8)
    ser = []
    for t in range(16000):
        s = half(half(s, A, eps), B, eps)
        sg = 2 * s.astype(float) - 1
        e = -(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))
        ser.append(e.sum(axis=0) @ W1)
    print(f"  eps {eps:7.0e}: energy k=1 relaxation time {tau_k(ser, 5000)} steps", flush=True)
