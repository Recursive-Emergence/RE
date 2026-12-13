# Block-automaton probe (RE #17)

A first probe of the author's proposal, from the voice conversation of 2026-12-12: build a small universe of local, reversible rules and look for an early signal that energy-like quantities and stable, reused structure can emerge from information alone.

## The model

- A torus grid of bits. Each step splits the grid into 2×2 blocks, with the offset alternating between 0 and 1 (the Margolus neighbourhood), and applies one fixed permutation of the 16 block states to every block.
- **Exactly parallel:** blocks within a step don't overlap, so update order can't matter.
- **Reversible:** the rule is a permutation, so running the inverse with the phases reversed recovers the past exactly.

Four rules are compared:

| Rule | Reversible | Count of ones conserved |
|---|---|---|
| Billiard ball model (Margolus) | yes | yes |
| Random permutation within each count class | yes | yes |
| Critters (Margolus) | yes | no (it complements every step; a related quantity is conserved across steps) |
| Random permutation of all 16 states | yes | no |

## Run

```
python3 -I probe.py  <this directory>   # seeded dense blob in a dilute gas, 4000 steps
python3 -I probe2.py <this directory>   # uniform random start, 8000 steps; blob relaxation
```

## Results (2026-12-12; 256×256 grid, 8×8 windows)

**Controls pass.** All four rules recover the initial grid exactly after 500 steps forward and 500 back. The two conserving rules keep the count of ones exact at every step.

**Measures:**
- *Excess structure*: variance of window counts divided by the binomial variance at the same density. 1 means chance level.
- *Persistence*: correlation of window counts 64 steps apart.

| Rule | Seeded blob: excess at t=4000 | Seeded blob: persistence | Uniform start: excess at t=8000 (ρ=0.1 / 0.3) |
|---|---|---|---|
| Billiard ball | 8.93 | 0.92 | 1.05 / 0.98 |
| Random conserving | 2.48 | 0.70 | 0.97 / 0.94 |
| Critters | 3.18 | 0.89 | 0.93 / 1.00 |
| Random non-conserving | 0.98 | −0.003 | — |

## What this shows

1. **Without a conserved quantity, nothing persists.** The reversible rule that conserves nothing forgets the seeded blob within a few hundred steps: coarse-grained entropy reaches 0.99 and persistence is about 0. Reversibility, meaning information is conserved globally, isn't enough for local structure to last. A conserved local quantity is.
2. **In a closed system, structure doesn't form; it only decays.** From a uniform start, no conserving rule builds clumps at this scale (excess stays near 1 for 8,000 steps). This is what equilibrium statistical mechanics predicts for a closed system, and it agrees with #17's idea 5: organised structure needs a flow through it.
3. **Seeded structure lingers because a conserved density relaxes slowly**, not because it organises itself. A 64×64 blob still shows 9× excess after 4,000 steps; 16×16 and 32×32 blobs fall below 2× within 100 and 300 steps. That's a slow mode of the conservation law, an artefact of the initial condition, and it would be easy to mistake for "stability".

## Limits

- The window-variance measure doesn't see small moving objects, such as Critters' gliders.
- The relaxation times are coarse (100-step resolution, one seed) and aren't a scaling measurement.
- Calling the count of ones "energy" is a label that was put in, not something that emerged. See #17 for how to test for an energy *role*.
