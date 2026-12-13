"""Margolus-neighbourhood block cellular automata: a first probe for RE #17.

Each step partitions a torus grid into 2x2 blocks (offset alternating 0/1) and
applies a fixed permutation of the 16 block states to every block at once.
Blocks in one phase are disjoint, so the update is exactly parallel: no frozen
copy is even needed. A permutation table makes the rule reversible.
"""
import numpy as np

# block state index from cells (tl, tr, bl, br) as bits 3..0
def idx(tl, tr, bl, br):
    return (tl << 3) | (tr << 2) | (bl << 1) | br

def bits(s):
    return ((s >> 3) & 1, (s >> 2) & 1, (s >> 1) & 1, s & 1)

def popcount(s):
    return sum(bits(s))

def bbm_rule():
    """Billiard ball model: a lone ball crosses to the opposite corner; a head-on
    diagonal pair leaves on the other diagonal; everything else is unchanged."""
    p = list(range(16))
    for s in range(16):
        tl, tr, bl, br = bits(s)
        if popcount(s) == 1:
            p[s] = idx(br, bl, tr, tl)          # rotate 180 degrees
        elif s == idx(1, 0, 0, 1):
            p[s] = idx(0, 1, 1, 0)
        elif s == idx(0, 1, 1, 0):
            p[s] = idx(1, 0, 0, 1)
    return p

def critters_rule():
    """Critters (Margolus): blocks with exactly two ones are unchanged; otherwise
    complement; then a block that now has three ones is rotated 180 degrees."""
    p = list(range(16))
    for s in range(16):
        if popcount(s) == 2:
            p[s] = s
            continue
        c = s ^ 0b1111
        if popcount(c) == 3:
            tl, tr, bl, br = bits(c)
            c = idx(br, bl, tr, tl)
        p[s] = c
    return p

def random_conserving_rule(seed):
    """A generic count-conserving reversible rule: a random permutation inside
    each popcount class."""
    rng = np.random.default_rng(seed)
    p = list(range(16))
    for k in range(5):
        cls = [s for s in range(16) if popcount(s) == k]
        perm = rng.permutation(cls)
        for a, b in zip(cls, perm):
            p[a] = int(b)
    return p

def random_rule(seed):
    """Reversible but NOT count-conserving: a random permutation of all 16."""
    rng = np.random.default_rng(seed)
    return [int(x) for x in rng.permutation(16)]

def inverse(p):
    q = [0] * 16
    for a, b in enumerate(p):
        q[b] = a
    return q

def step(g, table, phase):
    """Apply the block permutation to every block of the given phase, at once."""
    if phase:
        g = np.roll(np.roll(g, -1, 0), -1, 1)
    tl = g[0::2, 0::2]; tr = g[0::2, 1::2]; bl = g[1::2, 0::2]; br = g[1::2, 1::2]
    s = (tl << 3) | (tr << 2) | (bl << 1) | br
    t = np.asarray(table, dtype=np.uint8)[s]
    out = np.empty_like(g)
    out[0::2, 0::2] = (t >> 3) & 1; out[0::2, 1::2] = (t >> 2) & 1
    out[1::2, 0::2] = (t >> 1) & 1; out[1::2, 1::2] = t & 1
    if phase:
        out = np.roll(np.roll(out, 1, 0), 1, 1)
    return out

def run(g, table, n, t0=0):
    for t in range(t0, t0 + n):
        g = step(g, table, t % 2)
    return g

def run_back(g, table, n, t0=0):
    """Undo n steps that started at step t0: inverse table, phases reversed."""
    inv = inverse(table)
    for t in reversed(range(t0, t0 + n)):
        g = step(g, inv, t % 2)
    return g
