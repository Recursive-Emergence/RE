"""Invariant solver shared by run 1 and run 4 (extracted from ensemble.py)."""
import numpy as np
from margolus import bits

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

