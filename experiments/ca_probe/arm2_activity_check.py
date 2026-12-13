"""Post-hoc check (labelled as such): is the 'keep' winners' activity real change,
or blinking? Activity per step counts a period-2 oscillation as change. Here
activity is re-measured as the fraction of cells that differ between t and
t+2 and between t and t+8, from the same two ordered starts as arm2_sym.py."""
import numpy as np

L = 64
I, J = np.indices((L, L)); A = ((I + J) % 2 == 0); B = ~A

def nb(s):
    return np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1)

def step(s, fm):
    for mask in (A, B):
        s = s ^ (mask & fm[nb(s)]).astype(np.uint8)
    return s

rng = np.random.default_rng(7)
for F in ([0, 1, 2, 3, 4], [0], [4], [3], [1], [2]):
    fm = np.zeros(5, bool); fm[F] = True
    out = []
    for pl, pr in ((0.95, 0.05), (0.80, 0.20)):
        s = np.zeros((L, L), np.uint8)
        s[:, : L // 2] = rng.random((L, L // 2)) < pl
        s[:, L // 2:] = rng.random((L, L // 2)) < pr
        for t in range(1000):
            s = step(s, fm)
        hist = [s]
        for t in range(8):
            hist.append(step(hist[-1], fm))
        a1 = (hist[1] != hist[0]).mean(); a2 = (hist[2] != hist[0]).mean(); a8 = (hist[8] != hist[0]).mean()
        out.append((a1, a2, a8))
    m = np.mean(out, axis=0)
    print(f"F={str(F):16s} changed over 1 step {m[0]:.3f} | over 2 steps {m[1]:.3f} | over 8 steps {m[2]:.3f}")
