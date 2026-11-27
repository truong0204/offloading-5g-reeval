# T6 phase A — results (LyDROO system model, prereg v1, commit fcc5e66)

Run: 2026-11-21 16:53–22:33, Apple M5 (10 cores, 9 workers), 1 605 jobs, 0 errors. Analysis: `05_experiments/analyze_t6.py`
exactly as pre-registered; raw tables `e1_main.csv`, `e2_main.csv`, `r2_main.csv`, `long_main.csv` (+ `_full`).

**Main set:** 23 test traces — E1 Verizon-walk 8, E3 T-Mobile NSA-walk 5, E4 private-static 10 (E2 has no
non-burned test trace; it serves only as a training source) — **10 seeds**, test segment = last 40 % of each trace
(UL data in total: 6.99 h). CI: stratified bootstrap environment → trace → seed.

## Confirmatory (pre-registered)

### Mean p95 delay per batch (s), main set, causal CSI

| Protocol | DRL (LyDROO) | H1 EWMA-DPP | H2 DPP V=20 | H3 DPP V* | H4a all-local | H4b all-offload |
|---|---|---|---|---|---|---|
| ST | 20.25 | 14.85 | 14.91 | 14.02 | 94.17 | 125.29 |
| LEO | 20.24 | 14.87 | 14.91 | 13.76 | 94.17 | 125.29 |
| DR | 19.58 | 14.87 | 14.91 | 13.76 | 94.17 | 125.29 |
| LEO, genie CSI (sensitivity) | 14.37 | 10.50 | 10.50 | 9.49 | 94.17 | 96.33 |

### E1 — ranking stability (Kendall τ_b, 6 policies)

| Comparison | n traces / envs | τ_b | 95 % CI | Ranking (ST) | Ranking (other) |
|---|---|---|---|---|---|
| ST vs LEO | 23 / 3 | **1.00** | [0.867, 1.00] | H3 < H1 < H2 < DRL < H4a < H4b | identical |
| ST vs DR | 23 / 3 | **1.00** | [0.867, 1.00] | idem | identical |

**No rank reversal.** DRL is 4th of 6 under every protocol.

### E2 — DRL vs best heuristic chosen on training data (paired relative Δp95; Holm family {ST, LEO, DR})

| Protocol | scope | n traces | Δp95 (DRL − best)/best | 95 % CI | p (bootstrap) | p Holm |
|---|---|---|---|---|---|---|
| ST | all | 23 | **+50.8 %** | [+33.3, +63.5] | < 1e-4 | < 1e-4 |
| LEO | all | 23 | **+58.4 %** | [+48.0, +73.0] | < 1e-4 | < 1e-4 |
| DR | all | 23 | **+40.8 %** | [+35.7, +49.0] | < 1e-4 | < 1e-4 |
| ST / LEO / DR | dynamic (E1, E3), 13 traces | | +41.0 / +58.2 / +44.1 % | | | (secondary) |
| ST / LEO / DR | static (E4), 10 traces | | +63.5 / +58.6 / +36.5 % | | | (secondary) |
| LEO genie | all | 23 | +68.6 % [+58.2, +77.6] | | | (sensitivity) |

p < 1e-4 means no bootstrap replicate (of 10 000) crossed 0. Best heuristic chosen on training data was H1 or H3.

### R2 — gap to the LP lower bound, (ΣQ − LB)/ΣQ, median over runs (LB is a relaxation → these are UPPER bounds on the true optimality gap)

| Protocol / CSI | DRL | H1 | H2 | H3 | H4a | H4b |
|---|---|---|---|---|---|---|
| ST causal | 0.757 | 0.629 | 0.635 | 0.570 | 0.958 | 0.968 |
| LEO causal | 0.770 | 0.629 | 0.635 | 0.544 | 0.958 | 0.968 |
| LEO genie | 0.636 | 0.478 | 0.478 | 0.396 | 0.958 | 0.955 |

0 runs exceeded the energy budget factor 1.05; **0 runs below the lower bound** (validity check).

### Robustness: full set (33 traces, 4 environments, incl. burned sessions)

Same conclusions: DRL 4th everywhere; Δp95 vs best heuristic +46.3 % (ST), +51.0 % (LEO), +39.6 % (DR), Holm p < 1e-4;
τ_b = 0.867 [0.867, 1.00] — the only discordant pair is H1 vs H3 at the top, not DRL.

## Reading (what the data support, and what they do not)

1. The pre-registered rank-reversal hypothesis (E1) is **not supported**: rankings are identical under same-trace, leave-environment-out and domain randomisation.
2. The published DRL policy (LyDROO) is **worse than tuned drift-plus-penalty heuristics in every protocol**, by 41–58 % in p95 delay (E2, Holm-significant), in both dynamic and static environments. This contradicts, on measured UL traces and for this policy family, the claim "DRL is preferable in dynamic environments" (Nieto 2025, abstract level — full text not yet read).
3. DRL's own generalisation gap is ≈ 0 (p95 20.25 s ST vs 20.24 s LEO): it does not degrade when the environment changes, but it is not good to begin with.
4. Stale CSI matters for everyone (genie lowers all p95 by ~30 %), but does **not** explain DRL's deficit (+69 % under genie).

## Exploratory (NOT pre-registered) — see `exploratory_actor_ablation.json`

Trained vs untrained (fresh initialisation) LyDROO actor, ST protocol, 3 main-set traces (r77, r20085, TGX r3) × 3 seeds = 9 runs:
mean p95 trained **17.1 s**, untrained **17.8 s** (trained better in only 4/9 runs; mean difference −0.7 s), H2 **11.4 s**.
Critic (`Algo1_NUM`) calls per frame: DRL 20.0 (trained and untrained alike), coordinate descent ≈ 30.0.
Hypothesis to test properly: on these traces the LyDROO actor adds little beyond a noisy candidate generator, and
the gap to H2/H3 is driven by search effort (critic calls) rather than learning. Needs a pre-registered,
compute-matched comparison (equal critic calls per frame) before any claim.

## Caveats

- One measurement campaign per network type; 3 test environments in the main set (G1 FAIL strict).
- Channel mapping (Shannon inversion, R_REF = 50 Mbps) is an assumption; SNRs up to ~1e22 at high measured rates.
- DRL trained 10 000 frames (paper: converges ≈ 7 500 frames on i.i.d. channels); test frozen (original keeps learning).
- p95 includes right-censored delays (batches unserved at window end).
