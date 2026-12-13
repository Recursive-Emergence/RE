"""Run 3 for RE #17: a conserved INTERACTION energy (Q2R).

Q2R (Vichniac 1984; Pomeau 1984): Ising spins on a square torus, the two
checkerboard sublattices updated in turn. A spin flips iff exactly two of its
four neighbours are up, so flipping costs nothing and the Ising energy
E = -sum over bonds of s_i s_j is conserved exactly. Each half-step is its own
inverse, so the dynamics is reversible. Unlike the count-conserving rules of
runs 1-2, this energy depends on the ARRANGEMENT of the bits.

Cases:
  closed, random start       (energy ~ 0: infinite temperature)
  closed, low-energy starts  (all up with a fraction p flipped; the 2D Ising
                              critical energy is about -0.707 per bond, i.e.
                              p ~ 0.08: below it ordered, above it disordered)
  open, random start, COLD EDGE: columns 0-3 relax by majority vote (each
                              flip there can only lower the energy), so energy
                              is exported; the bulk stays Q2R and conserving.
Measures: energy per bond in the bulk; mean |magnetisation| of 16x16 windows
(order: ~0 disordered, ~1 inside domains); domain-wall density; and, for the
open case, whether order forms only where and while energy leaves.
"""
import numpy as np

N = 128
I, J = np.indices((N, N))
A = ((I + J) % 2 == 0)
B = ~A
EDGE = np.zeros((N, N), bool); EDGE[:, 0:4] = True

def nb(s):
    return (np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1))

def half(s, mask, cold=False):
    n = nb(s)
    flip = mask & (n == 2)
    if cold:
        flip &= ~EDGE
        e = mask & EDGE
        s = np.where(e & (n > 2), 1, np.where(e & (n < 2), 0, s)).astype(np.uint8)
    return s ^ flip.astype(np.uint8)

def step(s, cold=False):
    return half(half(s, A, cold), B, cold)

def back(s):
    return half(half(s, B), A)

def energy(s, cols=None):
    sg = 2 * s.astype(int) - 1
    b = -(sg * np.roll(sg, -1, 0)) - (sg * np.roll(sg, -1, 1))
    if cols is not None:
        b = b[:, cols]
    return b.mean() / 2

def order(s, cols=None):
    sg = 2 * s.astype(float) - 1
    if cols is not None:
        sg = sg[:, cols]
    h, w = sg.shape
    h, w = h - h % 16, w - w % 16
    m = sg[:h, :w].reshape(h // 16, 16, w // 16, 16).mean(axis=(1, 3))
    return np.abs(m).mean()

rng = np.random.default_rng(3)
bulk = np.arange(8, N - 4)

# CONTROL: reversibility and exact energy conservation
s0 = (rng.random((N, N)) < 0.5).astype(np.uint8)
s = s0.copy(); e0 = energy(s0); es = []
for t in range(300):
    s = step(s); es.append(energy(s))
r = s.copy()
for t in range(300):
    r = back(r)
print(f"control: reversible after 300 steps: {np.array_equal(r, s0)};"
      f" energy drift max {max(abs(x - e0) for x in es):.2e}")

print("\nCLOSED  (energy per bond, window order |m|) at t = 0 and t = 4000")
for label, p in (("random start", None), ("all up, p=0.05", 0.05),
                 ("all up, p=0.12", 0.12), ("all up, p=0.20", 0.20)):
    if p is None:
        s = (rng.random((N, N)) < 0.5).astype(np.uint8)
    else:
        s = (rng.random((N, N)) >= p).astype(np.uint8)
    a = (energy(s), order(s))
    for t in range(4000):
        s = step(s)
    print(f"  {label:16s} e {a[0]:+.3f} -> {energy(s):+.3f}   order {a[1]:.3f} -> {order(s):.3f}")

print("\nOPEN, random start, cold edge at columns 0-3 (bulk = columns 8..123)")
s = (rng.random((N, N)) < 0.5).astype(np.uint8)
near = np.arange(8, 40); far = np.arange(56, 88)
print("   t     e_bulk   order_near_edge   order_far   e_near   e_far")
for t in range(0, 20001):
    if t % 4000 == 0:
        print(f"  {t:5d}  {energy(s, bulk):+.3f}      {order(s, near):.3f}         {order(s, far):.3f}"
              f"     {energy(s, near):+.3f}  {energy(s, far):+.3f}")
    s = step(s, cold=True)

print("\nThen the edge is switched off (closed again) for 8000 steps:")
a = (energy(s, bulk), order(s, near), order(s, far))
for t in range(8000):
    s = step(s)
print(f"  e_bulk {a[0]:+.3f} -> {energy(s, bulk):+.3f};  order near {a[1]:.3f} -> {order(s, near):.3f};"
      f"  far {a[2]:.3f} -> {order(s, far):.3f}")
