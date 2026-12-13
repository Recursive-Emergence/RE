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

---

## Run 1: does persistence need a conserved quantity? (`ensemble.py`)

The author's working hypothesis (2026-12-12; still being developed, not settled): *energy is the conserved quantity that information-preserving local dynamics need in order to keep any structure.*

**Design:**
- 100 reversible block rules from four pools (25 each): any permutation of the 16 states; random count-conserving; random conserving two diagonal counts; and count-conserving with one swap that breaks conservation.
- A solver finds each rule's conserved quantities within a restricted class: sublattice-weighted counts. The analysis groups rules by the solver's result, not by pool.
- The start has the left half dense (0.40) and the right half sparse (0.10), like two bodies at different temperatures in contact.
- *Persistence* is the fraction of the initial left–right contrast remaining.
- Every rule was re-checked for exact reversibility.

**Results (128×128 grid):**

| Solver result | Rules | Contrast kept at step 300 | Density at step 2000 (start 0.25) |
|---|---|---|---|
| no conserved quantity | 50 | max 0.068 | 0.50: the start is forgotten |
| conserved quantity found | 50 | 46 of 50 above 0.068 | 0.250: kept |

- **Necessary, in this class:** no rule without a conserved quantity kept the contrast (at most 0.07 at step 300, at most 0.05 at step 2000).
- **Not sufficient:** 4 conserving rules mixed their conserved density within 300 steps, and most conserving rules had evened out by step 2000. A conserved density equalises; it just does so slowly. That's the analogue of two bodies reaching the same temperature.
- **Graded:** the near-count rules (conserving except for one swapped state) held contrast for a while (up to 0.89 at step 50) and lost it by step 300.
- **Trivial persistence:** five rules that leave 10–13 of the 16 block states unchanged kept over 90% of the contrast after 2000 steps, by barely moving. To exclude from any claim about structure.
- **What equilibrium remembers:** with a conserved quantity, the long-run state remembers that quantity and nothing else. Without one, it remembers nothing.

**Limits:**
- Only one class of conserved quantities was searched (linear, sublattice-weighted); "none found" means none in this class.
- One seed per rule.
- No test yet of Boltzmann-like window statistics.

## RE's definitions, translated to the grid

The column **status** says whether a translation is clean, whether it needs something **new** (an extension), or whether the grid **conflicts** with RE's text (a possible change).

| RE (established text) | On the grid | Status |
|---|---|---|
| Ψₜ, the memory state (A1) | the full grid configuration | clean |
| A1's inputs ΔEₜ and Rₜ | a closed grid has no energy input; the rule alone moves Ψ | **conflict:** in a closed grid, energy is a conserved quantity of the rule, not an input. Fits the working hypothesis, and would change A1 |
| Φ = Π(Ψ), many-to-one (A2) | a coarse-graining (window counts, left/right density) | clean; Π is a choice, as RE already says |
| Information (Definition 11): distinctions present in both Ψₜ and Ψₜ₊₁; Ch 1: "a distinction that, by persisting, constrains what can happen next" | persistence of coarse features (the contrast measure) | **doesn't fit cleanly.** A reversible rule preserves all information in the sense of *distinguishability*, yet most distinctions don't survive *as themselves*. The grid separates two things RE treats as one; RE's wording suggests the second |
| Reusability R = (U/C)·(1/H) (Definition 2); Ch 1: "persistence … is measured by R(Φ)" | H, internal entropy: the log of the number of microstates compatible with the pattern, i.e. the fibre Π⁻¹(Φ) in its region | **H: clean.** The grid gives H the definition #11 asked for |
| | U, utility: the grid has no goals | **doesn't fit.** Nearest RE reading: how much the pattern constrains what happens next (Ch 1), i.e. information Φₜ carries about Φₜ₊τ. A choice, to be agreed |
| | C, cost of creation and maintenance | **partial.** Creation: the amount of conserved quantity bound in the pattern (working hypothesis). Maintenance: zero in a closed grid; needs a driven system |
| Duplication (A4): R > ρ_c gives copies that inherit Ψ | a pattern that copies itself | **not observed** in these rules. RE's own reuse is *copying*, so plain recurrence of a motif isn't RE's notion. Reversible self-reproduction exists in the literature (Morita and Imai 1996), so it can be sought |
| Irreversibility index K = E_break/E_form = exp(ΔS/k_B) (Definition 5); Theorem 1: emergence gives K > 1, a ratchet | microdynamics exactly reversible; coarse ordered patterns dissolve and never form from a uniform start (probe 1) | **conflict.** In a closed reversible system the coarse ratchet runs the other way. Theorem 1 can hold only in an open system that exports entropy (#17, idea 5), which bears on #2's flag on Theorem 1's sign |
| Matter (Definition 7): dΦ/dΨ → 0 and R ≫ 1 | near-frozen rules keep all structure by barely moving | **clean** for dΦ/dΨ → 0; R ≫ 1 not measurable yet |
| Time (Definition 10): t ∝ Σ ΔΨ, over steps where Ψ changes | frozen regions don't advance; time runs where the configuration changes | clean |

**New (extensions, not in RE's text):**
- the working hypothesis about energy;
- the finding that conservation is necessary but not sufficient for persistence, in the tested class;
- "approximate conservation buys proportional persistence";
- locality, with exactly parallel block updates.

**Possible changes to RE's text, for the author:**
- Theorem 1 holds only for open systems.
- Definition 11 must choose between distinguishability and persisting distinctions.
- A1's energy input becomes a conserved quantity of the dynamics.

---

## Run 2: closed versus driven (`driven.py`)

**Design:**
- 13 reversible count-conserving rules: the billiard ball model plus 12 random ones. Near-frozen rules are excluded (at most 6 of 16 block states fixed). Each rule ran from 3 random starts on a 128×128 torus.
- **Driven:** a source strip is refilled at density 0.5 every step, and a sink strip on the far side is emptied. The bulk stays reversible and conserving; the strips are the open system's exchange with its environment.
- **Closed control:** the same rule and start, with no strips.
- Measured over the last 1,000 of 3,000 steps, then 1,000 steps after the drive is cut.

| Rule | Current (upkeep, ones/step) | Driven gradient | Driven excess | Gradient left 1,000 steps after cut |
|---|---|---|---|---|
| cons7 | 0.09 | 0.36 | 0.98 | 0.72 |
| cons5 | 0.34 | 0.29 | 0.99 | 0.41 |
| cons2 | 0.48 | 0.35 | 0.99 | 0.41 |
| cons8 | 0.68 | 0.32 | 0.99 | 0.29 |
| BBM | 2.92 | 0.28 | **1.10** | 0.08 |
| cons10 | 3.68 | 0.37 | 0.97 | 0.01 |
| cons12 | 13.3 | 0.32 | 0.92 | −0.07 |
| cons6 | 17.3 | 0.41 | 0.79 | −0.03 |
| cons3 | 18.5 | 0.22 | 0.84 | −0.03 |
| cons1, cons4, cons9, cons11 | 18–51 | ≤ 0.08 | 0.56–0.79 | (gradient too small to measure) |

**Closed controls, every rule:** gradient about 0 (−0.003 to 0.006), excess 0.99–1.01.

**What this shows:**
1. **Closed grids sit in local equilibrium.** Small windows have the binomial statistics set by the conserved density alone (excess about 1). The conserved quantity is what fixes the local statistics, which is part of the energy *role* the working hypothesis asks about.
2. **The drive creates one structure: a steady density gradient.** It exists only while the conserved quantity flows. That's a minimal dissipative structure. In the slow rules, small windows stay in local equilibrium *inside* the gradient (excess about 1), so a local "temperature" is defined everywhere along it.
3. **No clumping beyond the gradient** in the random rules: excess is at most 1, and the fast rules fall below 1, so the flow makes them *more* regular. The one exception is the billiard ball model, at 10% excess with the highest deviation persistence (0.20). That's a small signal, worth a follow-up, and possibly an artefact of its particles streaming in straight lines.
4. **No ratchet.** Cut the drive and the gradient decays. How much remains depends on how slowly the rule moves the conserved quantity, and it's strongly anti-correlated with the upkeep current: Spearman ρ = −0.92 over the 9 rules with a measurable gradient. Structures that are cheap to maintain survive longest when the supply stops. That agrees with Definition 2's C in the denominator, but it's Fick's law, so it isn't independent evidence for RE.

**Against RE's text:**
- **A5 and Theorem 1:** no structure locked in. Persistence after the drive stopped was pure relaxation. #17's idea 5, that structure needs upkeep, holds; A5's "persists until catastrophically disrupted" doesn't, in these grids. The run 1 conflict is now confirmed from the driven side as well.
- **A4 and reuse:** still nothing copies. Count-conserving rules are ideal gases. With no attraction between ones, nothing can clump.

**New idea from this run, an extension for the author to weigh:** a conserved *count* is enough to **keep** structure (run 1), but not to **build** it. Building, for instance phase separation into domains, needs a conserved quantity that depends on the *arrangement* of the bits, an interaction energy. The Q2R reversible automaton conserves an Ising energy of that kind and forms domains with no noise at all (Vichniac 1984; Pomeau 1984). So the working hypothesis may need two parts: *conservation keeps; interaction builds.*

---

## Run 3: a conserved interaction energy (`q2r.py`, `q2r_open.py`)

**The model.** Q2R (Vichniac 1984; Pomeau 1984): Ising spins on a square torus, with the two checkerboard sublattices updated in turn. A spin flips only when exactly two of its four neighbours are up, so the Ising energy, which depends on the *arrangement* of the bits, is conserved exactly. Each half-step is its own inverse.

**Controls:** reversible after 300 steps; energy drift exactly 0.

**Closed grids (`q2r.py`, 128×128, 4,000 steps).** This reproduces the known microcanonical Ising transition, with critical energy about −0.707 per bond:

| Start | Energy per bond (conserved) | Order, start → end |
|---|---|---|
| random | −0.005 | 0.05 → 0.05 |
| all up, 5% flipped | −0.802 (below critical) | 0.90 → 0.88 |
| all up, 12% flipped | −0.571 (above critical) | 0.76 → 0.31 |
| all up, 20% flipped | −0.348 | 0.59 → 0.13 |

The conserved interaction energy plays the role of a temperature: order survives only below the critical energy.

**A failed bath, kept in the record.** A zero-temperature majority-vote edge froze within a few steps and stopped removing energy, so the bulk never cooled (energy about 0 over 20,000 steps). A frozen edge isn't a cold bath.

**A working bath (`q2r_open.py`, 64×64).** Columns 0–3 follow Glauber dynamics at temperature T, with random numbers at the edge only. The bulk stays Q2R. Start is random, at infinite temperature.

| Step | T = 1.0: energy (bulk) | T = 1.0: order near / far | T = 1.5: energy (bulk) | T = 1.5: order near / far |
|---|---|---|---|---|
| 0 | −0.018 | 0.12 / 0.09 | −0.018 | 0.12 / 0.09 |
| 10,000 | −0.480 | 0.30 / 0.34 | −0.586 | **0.57 / 0.37** |
| 30,000 | −0.600 | 0.55 / 0.48 | −0.713 | 0.66 / 0.64 |
| 60,000 | −0.675 | 0.61 / 0.70 | −0.765 | 0.85 / 0.87 |
| bath off, +20,000 | −0.680 | 0.75 / 0.48 (mixed) | −0.765 | **0.83 / 0.77 (kept)** |

**Closed reference,** same start, 60,000 steps: energy −0.015, order 0.12 / 0.07.

**What this shows:**
1. **Interaction plus export builds structure.** Domains form only when energy leaves through the edge. The never-cooled reference stays disordered. With T = 1.5, order appears first near the edge, where energy leaves.
2. **Once enough energy has gone, the structure locks in.** Below the critical energy, the closed system keeps its order with no upkeep (T = 1.5: −0.765, order 0.83/0.77 after the bath was switched off). The conserved energy can't come back, so the order is stable for free. The T = 1.0 run stopped just above the critical energy (−0.680) and its order was mixed after the bath was switched off.
3. **Theorem 1 holds here, under conditions.** Forming domains *released* energy; breaking them needs energy *added* back to cross the critical energy. That's Theorem 1's "harder to break than to form", and it needs (a) an interaction energy, (b) an open phase in which energy is exported, and (c) closure afterwards.
4. **Two kinds of stability are now both on record** (#17, idea 2):
   - *paid* (run 2's gradient, which exists only under flow);
   - *free* (run 3's domains after cooling, which persist while the system is closed).
5. A side observation: the colder bath (T = 1.0) cooled the bulk *less* than T = 1.5. A very cold edge itself slows down and conducts energy out poorly.

**Limits:**
- One seed per bath temperature.
- 64×64 grid.
- The T = 1.0 run ended near the critical energy, so its lock-in is unclear.
- Domains don't copy themselves, so RE's reuse (A4) is still not observed.

## Summary of the three runs, against the working hypothesis

| Ingredient | What it does | Run |
|---|---|---|
| no conserved quantity | nothing persists | 1 |
| conserved count | keeps structure for a while, builds none; under flow, a gradient that needs upkeep | 1, 2 |
| conserved interaction energy plus export | **builds** structure (domains) | 3 |
| … then closure, below the critical energy | structure **locks in**, free of upkeep | 3 |

**Working hypothesis, refined (an extension, for the author):** conservation keeps; interaction builds, provided energy is exported; and what's built locks in once the system is closed below its critical energy.

---

## Run 4, step 0: calibrating the scale test (`calib.py`)

Run 4 asks whether energy can **emerge**, rather than being built in (design and reasoning on #17). Every arm relies on one detector. A conserved density can relax only by travelling, so its Fourier mode at wavenumber k relaxes in a time τ ∝ k^(−z) with **z ≈ 2**. A non-conserved one relaxes at a fixed rate (**z ≈ 0**). The pass criterion was fixed in the code before running: median z ≥ 1.5 for count-conserving rules and ≤ 0.5 for uniform random ones, at both grid sizes.

| Class (4 rules each) | Median z, density (L = 64 / 128) | τ at k = 1, L = 128 (steps) | Median z, activity |
|---|---|---|---|
| count-conserving | 1.84 / 1.73 | 289–584 | 0.43 / 0.39 |
| near-count (one swap) | 0.61 / 0.46 | 4–21, flattening at small k | 0 |
| uniform random | 0 / 0 | 2 (the sampling floor) | 0 |

**Calibration passed.** The detector labels conserved, quasi-conserved and non-conserved densities correctly without being told which is which. The near-count rules show the expected crossover: slow at short scales, then flat, with a lifetime of about 15–20 steps.

**The Wolfram reading, a first look.** Wolfram's project identifies energy with the flux of update events (causal edges) through a surface of simultaneity. On these grids, *activity* (cells that change) is transported like a conserved quantity in only **1 of the 4** count-conserving rules (z = 1.34 / 1.49), and in none of the others. So activity is not, in general, a conserved quantity in block automata; it travels like one only where it tracks the conserved density. That's consistent with Wolfram's framework *requiring* causal invariance, which these automata lack, so it tests the activity reading only, not his framework.

---

## Run 4, arm 1: rules that conserve nothing exactly (`arm1.py`)

**Part A, the screen.** 600 random reversible block rules with no exact linear conserved quantity. **None** had a large-scale density mode that took longer than 8 steps to relax, so none showed conservation appearing at a coarse scale. *Caveat:* the screen measured density only, so a slow mode in some other field could have been missed.

**Part B, Q2R broken at rate ε** (extra energy-changing flips of spins with one or three up neighbours):

| ε | Relaxation time of the energy's k = 1 mode, 64×64 (steps) |
|---|---|
| 10⁻¹ | 5 |
| 10⁻² | 38 |
| 10⁻³ | 198 |
| 10⁻⁴ | 232 |
| 0 (exact) | 240, the grid-size limit |

The lifetime grows roughly as 1/ε until the grid size caps it. That was the expectation stated before the run. The exponentially long lifetimes of driven (prethermal) systems don't appear, as expected for a rule with no fast drive.

## Run 4, arm 2a: the complete 32-rule checkerboard family, selected blind (`arm2_sym.py`)

The family has one rule per set F of neighbour counts that trigger a flip; all are reversible. The rules were ranked by score first, and classified afterwards by separate code.

**Build and hold** (cold edge for 30,000 steps, then closed for 10,000; order = mean |m| of 8×8 windows):
- **Q2R (F = {2}) ranks 1st of 31 active rules**, with held order **0.757**.
- The next best is 0.123, and every other rule sits at about 0.1, the chance level.
- **Classification:** Q2R conserves the Ising energy exactly. The scale test, without being told, gives z = **2.18** for the energy field and 0 for spin and activity, so it identifies the energy as what's conserved and transported. None of the other top-ranked rules conserves anything (z = 0 on all fields).
- *Statistics:* with 31 rules, a rank-1 result has chance probability 1/31 ≈ 0.03, so the rank test alone can't reach the pre-set p < 0.01, however large the margin. The 2¹⁶ family (arm 2b) is needed for that.

**Keep** (memory of an ordered start after 2,000 steps, among rules active at ≥ 1% flips per step):
- Q2R ranks **12th of 31**. Its starts sat above the critical energy, so its order decays, as run 3 showed.
- **Top 5:** F = {0,1,2,3,4} (keep 1.00), {0} (0.85), {4} (0.85), {3} (0.61), {1} (0.58). **None conserves anything except the first**, and the scale test gives z = 0 on every field.
- **Post-hoc check** (`arm2_activity_check.py`; labelled post-hoc because the activity measure was found to be gameable):
  - F = {0,1,2,3,4} flips every spin each step and differs by **0** over two steps. It's pure blinking, and its Ising energy is "conserved" only trivially. An artefact.
  - F = {0}, {4}, {3}, {1} really do change: **12–20%** of cells differ over 2 and 8 steps. They keep the coarse pattern **without conserving anything**: confined, kinetically trapped dynamics. They build nothing (held about 0.1).

## What run 4 shows, claim by claim (#17's reasoning)

- **(a) A hidden exact conserved quantity:** none found outside the designed cases.
- **(b) Energy emerging within a world:** **not observed.** No rule gained conservation at large scale (0 of 600). Approximate conservation lives about 1/ε, with no exponentially long effective energy.
- **(c) Selection of the stable picks out energy:** **depends on what "stable" means.**
  - Select for **building and holding** structure from noise, and selection lands, alone and by a wide margin, on the one rule with a conserved, arrangement-dependent energy.
  - Select only for **keeping** a given pattern, and it lands on **kinetic traps**, which persist without conserving anything and build nothing.
  - This matches #17 idea 2's table: kinetic traps keep; conservation builds.
- **Wolfram's activity reading:** activity was not a slow mode in any rule of this family, Q2R included.

**The working hypothesis, sharpened (an extension):** a conserved quantity isn't the only way to persist; confinement also works. But in these grids it's the only way found to *build* structure from noise and then hold it. Energy is singled out by building, not by keeping.

**Limits:**
- Single seeds.
- A 64×64 grid.
- Keep was measured at 2,000 steps; trapped rules may decay later.
- The 32-rule family is too small for the pre-set significance level.
- The screen in arm 1 looked at density only.

---

## Run 4, arm 2b: the full 2¹⁶ family, two baths (`arm2b.py`)

**Confound found in arm 2a.** Arm 2a's cold edge was a Glauber bath defined by the Ising energy, so it removes exactly the quantity Q2R conserves. Q2R winning there was partly built in.

**The fix:** two baths.
- **A:** the Ising bath, kept for comparison.
- **B:** an **erasure edge**, which sets edge cells to 0 every half-step. It knows no energy; it's a pure entropy sink.

**Also amended before the run:** activity is measured over two steps.

**Protocol:** 48×48 grid; build-and-hold is 8,000 steps with the bath on, then 2,000 closed; order = mean |m| of 8×8 windows away from the edge. There are 64 Ising-conserving rules among the 65,536.

| | Bath A (Ising) | Bath B (erasure) |
|---|---|---|
| Q2R | **0.656** | 0.111 |
| 30 random rules (median / max) | 0.102 / 0.123 | 0.095 / 0.124 |
| all 64 conserving rules (median / max / count above 0.3) | 0.118 / 0.703 / 6 | 0.097 / 0.121 / 0 |
| 200 random rules (median / 95th pct / max) | 0.098 / 0.128 / 0.274 | 0.099 / 0.124 / 0.142 |
| blind evolution, best fitness (3 runs) | 0.575, 0.147, 0.143 | 0.133, 0.142, 0.133 |
| blind evolution, final d (0 = conserves the energy) | 4, 5, 6 | 8, 5, 4 |

- **Null evolution** (random fitness, 2,000 runs): P(final d = 0) = 0.0015, median d = 5.
- **Classification of the evolved winners:** none conserves the Ising energy. The scale test finds no conserved field in any of them; the bath-A winner shows frozen small-scale structure (a negative z on spin).

**What this shows:**
1. **Under an energy-agnostic sink, conserving the energy gives no advantage, and nothing builds.** Q2R and all 64 conserving rules score at chance under erasure.
2. **Under the Ising sink, Q2R is the best rule found** when tested directly (0.656 against a random maximum of 0.274). But only 6 of the 64 conserving rules build at all: conservation is necessary there, not sufficient.
3. **Blind evolution didn't rediscover the energy.** No run ended on a conserving rule, so the significance test set in advance **fails**. The one evolved rule with high fitness under bath A (0.575) conserves nothing; it appears to freeze in the order the bath creates, a kinetic trap that holds.
4. **So run 4's arm 2a conclusion is withdrawn as stated.** "Selecting for building picks out energy" held only because the bath was defined by that energy. What survives is narrower: a conserved quantity helps a world build lasting structure **when its environment removes that same quantity**. An environment that removes only information (erasure) built nothing in this family.

**Reading (an interpretation, kept separate from the results):** energy mattered here only as the quantity a world *shares* with its environment. That fits thermodynamics, where energy is defined by what can be exchanged as work and heat, and it fits the relational view the author is drawn to: energy as a relation between a system and what it's coupled to, not a property of the system alone.

**Limits:**
- A 48×48 grid and 8,000 steps.
- Evolution was small (population 32, 20 generations), so it may simply be underpowered on a rugged landscape.
- The evolved winners' rule sets weren't printed (a script flaw), so the bath-A trap rule can't be inspected without rerunning.
- One seed per evaluation.

---

## Run 5: does the environment's quantity decide which worlds hold? (`run5.py`)

**Three candidate energies on Ising spins:**
- **E1:** all nearest-neighbour bonds.
- **E2:** horizontal bonds only.
- **E3:** vertical bonds only.

**Four classes of checkerboard rules, 30 each:** C1 conserves E1 only, C2 conserves E2, C3 conserves E3, and C0 conserves none.

**Three Glauber edges,** columns 0–3 at T = 1.5, each removing one energy. **Score (HELD):** minus the edge's own energy per bond, far from the edge, after 8,000 steps with the edge on and 2,000 closed.

**Pre-set test:** each edge's top class is its own class, and a label-shuffle p < 0.01.

| Edge \ class | C1 (E1) | C2 (E2) | C3 (E3) | C0 (none) |
|---|---|---|---|---|
| E1 | +0.175 | **+0.190** | +0.006 | −0.002 |
| E2 | +0.239 | **+0.395** | +0.022 | −0.004 |
| E3 | +0.009 | +0.004 | +0.003 | +0.002 |

Diagonal statistic D = +0.113, permutation p = 0.0001, but the top classes are C2, C2 and C1. **The pre-set test FAILED.**

**Control flaw:** classifying rules by a single-flip criterion mislabelled 1 of 120. A C0 rule, F = {0,1,2,3,6,12,13,14,15}, conserves E3 collectively. The single-flip test is sufficient for conservation, not necessary. **Reproducibility flaw:** the batch seeds used Python's string hash, which changes between runs.

**Diagnosis, recorded before the follow-up:**
- A rule conserving E3 moves vertical-bond energy only *along its own column*: flipping a spin whose N and S neighbours differ swaps which of its two vertical bonds agrees. So each column's E3 is separately conserved and can never reach an edge at fixed columns. The E3 edge could cool nothing.
- E2 travels along rows straight to the edge, which is why E2/C2 is the strongest cell.
- Classes that conserve a quantity *overlapping* the edge's (C1 under the E2 edge, C2 under the E1 edge) hold part of it. C0 holds nothing anywhere, as in run 1.

**Mechanism proposed post hoc:** a world holds what its environment removes only if it **conserves** that quantity **and can carry it** to where the environment is.

**Follow-up (run 5b), prediction fixed before running:** with a *frame* edge (columns 0–3 and rows 0–3), every quantity can reach the sink, so each edge's top class should be its own, with p < 0.01. Rotating the edge instead would add nothing, since by symmetry it only swaps E2 and E3.

## Run 5b: frame edge, the pre-registered follow-up (`run5b.py`)

**Setup:** the same classes and score as run 5, with these changes:
- a **frame** edge (columns 0–3 and rows 0–3), so every quantity can reach the sink;
- the score measured in the interior block (rows and columns 16–47);
- classes assigned by **numeric** conservation;
- fixed seeds.

The prediction was committed before the run (7ef6d33).

**Control:** conservation as claimed for every sampled rule (0 mismatches).

| Edge \ class | C1 (E1) | C2 (E2) | C3 (E3) | C0 (none) |
|---|---|---|---|---|
| E1 | **+0.250** | +0.196 | +0.209 | +0.005 |
| E2 | +0.143 | **+0.394** | +0.006 | +0.013 |
| E3 | +0.142 | +0.011 | **+0.394** | −0.010 |

Diagonal statistic D = +0.228, permutation p = 0.0001, and each edge's top class is its own. **The pre-set test PASSED.**

**What this shows:**
1. **A world holds what its environment removes only if it conserves that quantity.** Under every edge, the class conserving the edge's quantity holds the most, and the class conserving nothing holds about 0.
2. **It must also be able to carry that quantity to the sink.** Run 5 failed exactly where transport was impossible (E3 is conserved column by column). Give it a path, with the frame, and E3/C3 matches E2/C2 (0.394 each, as symmetry requires).
3. **Partial overlap gives partial holding.** E1 is the average of E2 and E3. Under the E1 edge, rules conserving only E2 or only E3 hold 0.196 and 0.209, close to half of their matched value of 0.394. Rules conserving E1 hold about 0.14 under the E2 or E3 edges. Rules conserving a quantity *orthogonal* to the edge's (C2 under E3, C3 under E2) hold about 0. *This quantitative pattern, held amount ≈ the overlap between what the world conserves and what the environment removes, was noticed after the run, not predicted.*

**Status of the mechanism:** proposed after run 5 failed, then tested in run 5b with the prediction fixed in advance, and passed. **One pre-registered test passed; not yet replicated** (one seed per batch, a 48×48 grid).

**Reading (interpretation, kept separate):** energy, in these toy worlds, isn't a property of the world alone. What a world can hold is set by the overlap between the quantity it conserves and the quantity its environment exchanges with it, plus a path between them. That's the relational view: energy as a relation between a system and what it's coupled to.

---

## Hypothesis ledger (drift check, 2026-12-13)

**Original question, fixed:** *does energy emerge from information?* Each result is graded against this question, not against later restatements. Full evaluation on #17.

| Claim | Status |
|---|---|
| No conservation, no lasting structure | supported; known physics |
| Building needs an interaction energy and export to a matched sink; what's built locks in after closure | supported; known physics |
| Energy emerges within a fixed-rule world | not observed; nearly excluded in principle |
| Selection for stability picks out energy | **open** (arm 2a confounded and withdrawn; arm 2b-B uninformative, since nothing built; arm 2b-A underpowered) |
| Held = overlap of conserved and exchanged quantity (run 5b) | supported, but near-definitional |
| "Energy is relational" | interpretation, not a hypothesis |

**Rule from here:** before any run, write down the result that would count against the hypothesis. A claim with no such result is labelled an interpretation and isn't run as a test.

---

## Run 6: coupled worlds not designed to match (`run6.py`, pre-registered in 7674259)

**Setup:**
- One closed, reversible 64×64 world with no bath: a 12-column **system** and a 52-column **environment**, each with an independently drawn checkerboard rule.
- **Start:** the system random; the environment almost cold (3% ones).
- **Blind selection** of rule pairs for system order at step 8,000.
- **Verdict rule fixed in advance:** SUPPORT only if at least 2 of 3 evolved winners share a conserved quantity (numeric check plus scale test), with binomial p < 0.01 under the null.

**Amendment made before any selection run:** an environment of exactly all zeros is impenetrable under Q2R. A border spin has at most one up neighbour and a flip needs two, so no energy can enter (environment energy stayed at −1.000 for 40,000 steps), and the positive control failed (0.066). A sink needs fluctuations.

| | Result |
|---|---|
| Positive control, Q2R \| Q2R (shared Ising energy) | **0.617** |
| 100 random pairs (median / 95th pct / max) | 0.098 / 0.141 / 0.203 |
| Evolved winners, 3 runs | 0.203, 0.180, 0.180 |
| Winners sharing a conserved quantity | **0 of 3** (none conserves anything; z = 0 on E1, E2, E3 and M) |
| Null, 2,000 random-fitness evolutions: P(shared) | 0.0000 |

**PRE-REGISTERED VERDICT: AGAINST.**

**What this shows:**
- A shared conserved quantity, where present, works far better (0.617 against at most 0.20).
- Blind selection over coupled worlds doesn't reach it at this search size (about 1,500 evaluations per run). The evolved winners do no better than the best random pair.
- *A likely reason, an interpretation:* sharing a conserved quantity is all-or-nothing across both rules. A pair that's nearly matched gets no partial credit when the other side doesn't conserve, so there's no gradient for selection to climb.

**Limit:** the search is small. A much larger search could still find shared pairs. That would be a different claim ("findable with enough search"), not the one tested here.

---

## Closing summary of the probe (runs 1–6)

**The original question, fixed:** *does energy emerge from information?* **In these toy worlds: no evidence that it does.**
- **Within a world:** not observed (run 4, arm 1), and nearly excluded in principle, since a rule fixes what it conserves.
- **By blind selection:** not found, neither with designed baths once the confound was removed (run 4, arm 2b) nor between coupled worlds not designed to match (run 6, pre-registered verdict AGAINST).

**What is supported, and already known in physics:**
- no conservation, no lasting structure;
- building needs an interaction energy and export to a matched sink;
- what's built locks in after closure;
- what a world holds tracks the overlap between what it conserves and what its environment exchanges.

**Lasting outputs:**
- a calibrated conservation detector;
- a set of controls that caught six of our own errors: the seeded-blob artefact, frozen and blinking rules, the energy-defined bath, the single-flip misclassification, unreproducible seeds, and the impenetrable zero environment;
- four inputs for RE's text, on Theorem 1, A5, Definition 11 and A1 (#17).
