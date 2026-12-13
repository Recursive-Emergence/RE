"""Run 3b for RE #17: Q2R with a working cold bath.

Run 3's cold edge (zero-temperature majority vote) froze within a few steps and
stopped removing energy, so the bulk never cooled. A bath must keep exchanging:
here the edge columns 0-3 follow Glauber dynamics at a low temperature T (each
spin flips with probability 1/(1+exp(dE/T))), using random numbers at the edge
only. The bulk stays Q2R: reversible and exactly energy-conserving.

Question: from a random (infinite-temperature) start, does the bulk cool by
exporting energy through the edge, and do domains then build themselves, first
near the edge? Then: switch the bath off. Does the order stay (a ratchet) or go?
"""
import numpy as np

N = 64
I, J = np.indices((N, N))
A = ((I + J) % 2 == 0); B = ~A
EDGE = np.zeros((N, N), bool); EDGE[:, 0:4] = True
near = np.arange(6, 22); far = np.arange(30, 46); bulk = np.arange(6, N - 2)

def nb(s):
    return np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1)

def half(s, mask, rng, T):
    n = nb(s)
    flip = mask & (n == 2) & ~EDGE                     # Q2R in the bulk
    if T is not None:
        e = mask & EDGE
        sg = 2 * s.astype(int) - 1
        dE = 2 * sg * (2 * n - 4)                      # energy change if this spin flips
        p = 1.0 / (1.0 + np.exp(np.clip(dE / T, -50, 50)))
        flip |= e & (rng.random((N, N)) < p)
    else:
        flip = mask & (n == 2)                         # closed: Q2R everywhere
    return s ^ flip.astype(np.uint8)

def step(s, rng, T):
    return half(half(s, A, rng, T), B, rng, T)

def energy(s, cols):
    sg = 2 * s.astype(int) - 1
    b = -(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))
    return b[:, cols].mean() / 2

def order(s, cols):
    sg = (2 * s.astype(float) - 1)[:, cols]
    h, w = sg.shape
    m = sg.reshape(h // 8, 8, w // 8, 8).mean(axis=(1, 3))
    return np.abs(m).mean()

for T in (1.0, 1.5):
    rng = np.random.default_rng(4)
    s = (rng.random((N, N)) < 0.5).astype(np.uint8)
    print(f"\nBATH T = {T}  (2D Ising critical T ~ 2.27; critical energy ~ -0.707/bond)")
    print("     t    e_bulk  e_near   e_far   order_near  order_far")
    for t in range(0, 60001):
        if t % 10000 == 0:
            print(f"  {t:5d}  {energy(s, bulk):+.3f}  {energy(s, near):+.3f}  {energy(s, far):+.3f}"
                  f"     {order(s, near):.3f}      {order(s, far):.3f}")
        s = step(s, rng, T)
    a = (energy(s, bulk), order(s, near), order(s, far))
    for t in range(20000):
        s = step(s, rng, None)
    print(f"  bath OFF, 20000 steps later: e_bulk {a[0]:+.3f} -> {energy(s, bulk):+.3f};"
          f" order near {a[1]:.3f} -> {order(s, near):.3f}; far {a[2]:.3f} -> {order(s, far):.3f}")

# reference: the same random start, never cooled
rng = np.random.default_rng(4)
s = (rng.random((N, N)) < 0.5).astype(np.uint8)
for t in range(60000):
    s = step(s, rng, None)
print(f"\nCLOSED reference, same start, 60000 steps: e_bulk {energy(s, bulk):+.3f};"
      f" order near {order(s, near):.3f}; far {order(s, far):.3f}")
