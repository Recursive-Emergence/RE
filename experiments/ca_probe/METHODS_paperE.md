# Methods (draft for Paper E): a synthetic domain of reversible automata

*Draft section for Paper E, "How long patterns last and how often they're reused" (RE #16). Source: the probe on branch `ca-probe`, runs 1–6 (#17). Every number below is from that record; commits are given so each claim can be traced.*

## M.1 Purpose

Paper E proposes one yardstick across domains: how long a pattern lasts, and how often it's reused. Before applying it to real data (packages, words), we wanted one domain where the ground truth is known by construction, to calibrate the measures and their null models.

The synthetic domain was also used to test a philosophical hypothesis: *does energy emerge from information?* In its working form, energy is "the conserved quantity that information-preserving local dynamics need in order to keep any structure." This section reports the methods and the result, which is **negative for the hypothesis** and **positive for the methods**.

## M.2 Model

**Worlds.** A world is a two-dimensional torus of bits, updated by a local, reversible rule. Two families were used.

- **Block rules (Margolus neighbourhood).** Each step partitions the grid into 2×2 blocks, with the offset alternating between 0 and 1, and applies one permutation of the 16 block states to every block. Blocks within a step don't overlap, so the update is exactly parallel, and a permutation makes it exactly reversible.
- **Checkerboard rules.** The two sublattices of a checkerboard are updated in turn. A spin flips if and only if the configuration of its four neighbours lies in a set F ⊆ {0,…,15}. A flip depends only on the other sublattice, so every rule is reversible, whatever F is. F = {configurations with exactly two up neighbours} is Q2R (Vichniac 1984; Pomeau 1984), which conserves the Ising energy.

**Candidate conserved quantities.**
- the count of ones;
- sublattice-weighted counts;
- the Ising energy E1 (all nearest-neighbour bonds), and its horizontal part E2 and vertical part E3.

Exact conservation was established in two ways: a solver over each class (a null space), and a numeric check every step. The single-flip criterion turned out to be sufficient but not necessary (M.6, error 5), so final classifications used the numeric check.

**Environments.**
- **Closed:** no exchange.
- **Driven:** a source strip refilled every step, and a sink strip emptied.
- **Glauber edge:** columns 0–3, or a frame of columns 0–3 and rows 0–3, following stochastic Glauber dynamics for a chosen energy at temperature T.
- **Erasure edge:** edge cells set to 0 every step. It knows no energy; it's an entropy sink.
- **Coupled worlds:** a system region and an environment region with independently drawn rules, in one closed, reversible world.

## M.3 Measures

- **Persistence:** the fraction of an initial coarse contrast (left/right density or magnetisation) that remains after T steps.
- **Excess structure:** the variance of window counts divided by the binomial variance at the local density (1 = local equilibrium, no clumping).
- **Order:** mean |m| over 8×8 windows (about 0.1 for random spins).
- **Activity:** the fraction of cells that differ between t and t+2. Measuring it over two steps rather than one was an amendment: a one-step measure was gamed by period-2 blinking (M.6, error 3).
- **Held:** minus the edge's own energy per bond, measured far from the edge after the edge is switched off (0 = random).
- **The conservation detector, a scale test.** A conserved density can relax only by travelling, so the Fourier mode at wavenumber k relaxes in τ(k) ∝ k^(−z) with z ≈ 2. A non-conserved one relaxes at a fixed rate (z ≈ 0). z is fitted over k = 1, 2, 4, 8. The detector needs no prior guess of *what* is conserved.

**Calibration of the detector** (d5919d6), with the pass criterion fixed in code before the run:

| Class | Median z (L = 64 / 128) |
|---|---|
| count-conserving | 1.84 / 1.73 |
| conserving except one swap | 0.61 / 0.46 (crossover, lifetime 15–20 steps) |
| uniform random | 0 / 0 |

It passed.

## M.4 Protocol discipline

- **Pre-registration.** From run 4 on, each test's pass/fail rule, statistic and threshold were written into the script's docstring and committed before the run: 5b in 7ef6d33, 6 in 7674259.
- **Amendments** made after a control failed, but before any test run, are recorded in the docstring with the failure that forced them.
- **Positive controls first, with stop rules:** if the known-positive case doesn't beat the random 95th percentile, no conclusion is drawn.
- **Blind classification:** selection never saw conserved quantities; classification ran afterwards, in separate code.
- **Nulls:** label shuffles (10,000) for the diagonal tests, and random-fitness evolutions (2,000) for the selection tests.
- **A drift ledger:** every result is graded against the original question, not against later restatements (6686caf).

## M.5 Results

| Run | Question | Result | Status |
|---|---|---|---|
| 1 (fc853a9) | Does persistence need conservation? | In 50 of 50 rules with no conserved quantity, contrast is lost by step 300; 46 of 50 conserving rules persist | supported; known |
| 2 (fe146ec) | Closed vs driven | Closed: local equilibrium. Driven: a gradient only under flow; no clumping; no lock-in; retention vs upkeep Spearman −0.92 (n = 9) | supported; known |
| 3 (ebdc078) | Interaction energy (Q2R) | Closed Q2R reproduces the Ising transition; with a working cold edge, domains build and lock in below the critical energy | supported; known |
| 4, arm 1 (978dbc9) | Emergence within a world | 0 of 600 rules gain conservation at large scale; broken conservation lasts about 1/ε | not observed |
| 4, arm 2a (978dbc9) | Blind selection | Q2R selected, but the edge was defined by its own energy | **withdrawn** (confound) |
| 4, arm 2b (591fd05) | Blind selection, fair edge | Erasure edge: nothing builds. Ising edge: evolution never reaches conservation | uninformative / underpowered |
| 5 (7ef6d33) | Matched sink | Pre-set test failed: E3 is conserved column by column and can't reach the edge | failed; diagnosed |
| 5b (2334671) | Matched sink, frame edge | Each edge's own class on top; p = 0.0001 | passed; near-definitional |
| 6 (d06482f) | Undesigned coupled worlds | Control 0.617; evolved 0.18–0.20; 0 of 3 share a conserved quantity | **AGAINST** (pre-registered) |

**Answer to the hypothesis:** in these worlds, there is no evidence that energy emerges from information, either within a world or by blind selection. Where a conserved, arrangement-dependent energy is present *and* the environment exchanges it, worlds build and hold structure. That's consistent with standard statistical mechanics.

## M.6 Errors caught by the controls

1. **The seeded-blob artefact:** a seeded structure lingers as a slow conserved mode and looks like stability. Caught by uniform-start controls.
2. **Frozen rules** persist trivially. Excluded by an activity floor.
3. **Blinking rules** pass a one-step activity measure. Fixed with the two-step measure.
4. **An energy-defined bath** favours the rule conserving that energy (arm 2a). Caught on review; arm 2a withdrawn.
5. **The single-flip classification** missed a collective invariant (1 rule of 120). Replaced by numeric checks.
6. **An impenetrable zero environment:** under Q2R, a perfectly ordered region accepts no energy. Caught by run 6's positive control and stop rule.

Two process flaws were also fixed: seeds derived from Python's string hash, which isn't reproducible, and a background launch without a completion signal.

## M.7 What this domain can and cannot calibrate for Paper E

- **Can:** persistence measures, activity floors, nulls (shuffles, random-fitness evolution), and the scale test for conserved quantities, which transfers to any domain with a spatial or network layout.
- **Cannot yet:** **reuse.** RE's own notion of reuse is copying (A4), and no rule in these families copies a pattern. The lifetime-and-reuse curve therefore can't be measured here. A synthetic domain with copying would need a richer rule family, for instance reversible self-reproducing automata (Morita and Imai 1996).

## M.8 Limits

- Small grids (48–128).
- Mostly one seed per evaluation.
- Small evolutionary searches (populations of 32, 20 generations).
- Only one class of conserved quantities searched exhaustively.
- Run 6's negative concerns findability by blind search at this size. It doesn't exclude shared quantities being found with far more search.

## M.9 Reproducibility

Python 3.12.3, numpy 1.26.4. Each script runs as `python3 -I <script> <this directory>`, or without the argument for the Q2R scripts. Every heavy run was capped with `systemd-run --user --scope -p MemoryMax=3G`. Scripts and their outputs: `experiments/ca_probe/` on branch `ca-probe`, commits 3af2bd5 to d06482f.
