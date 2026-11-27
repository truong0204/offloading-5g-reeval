# Phase A2: compute-matched comparison (prereg v1.4)

Traces = 23, seeds = 10, ST protocol, V = 20, causal CSI.

## Mean p95 (s) by policy and critic budget B (calls/frame)

| policy | 2 | 4 | 10 | 20 | 30 |
|---|---|---|---|---|---|
| CD-budget | 92.77 | 90.21 | 51.63 | 15.22 | nan |
| DRL-trained | 33.39 | 29.13 | 23.57 | 20.22 | nan |
| DRL-untrained | 47.87 | 43.18 | 31.93 | 21.01 | nan |
| H2-full | nan | nan | nan | nan | 14.91 |
| Random | 35.81 | 31.37 | 26.27 | 22.99 | nan |

## Paired tests (Δ = relative p95 difference; Holm over the 8 tests)

| test | n_traces | n_seeds | delta_mean | ci_lo | ci_hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|
| actor_B2 | 23 | 10 | -0.3102 | -0.5231 | -0.2116 | 0 | 0 |
| search_B2 | 23 | 10 | -0.6688 | -0.8356 | -0.4845 | 0 | 0 |
| actor_B4 | 23 | 10 | -0.332 | -0.5374 | -0.2388 | 0 | 0 |
| search_B4 | 23 | 10 | -0.7019 | -0.862 | -0.5287 | 0 | 0 |
| actor_B10 | 23 | 10 | -0.2587 | -0.4164 | -0.1843 | 0 | 0 |
| search_B10 | 23 | 10 | -0.5624 | -0.7912 | -0.3537 | 0 | 0 |
| search_B20 | 23 | 10 | 0.316 | 0.2463 | 0.4171 | 0 | 0 |
| actor_B20 | 23 | 10 | -0.0466 | -0.0941 | -0.0171 | 0.0006 | 0.0006 |

## Same tests without the 3 traces of the exploratory ablation (pre-registered sensitivity)

| test | n_traces | n_seeds | delta_mean | ci_lo | ci_hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|
| actor_B2 | 20 | 10 | -0.308 | -0.5206 | -0.2145 | 0 | 0 |
| search_B2 | 20 | 10 | -0.6624 | -0.8517 | -0.4586 | 0 | 0 |
| actor_B4 | 20 | 10 | -0.3288 | -0.533 | -0.2385 | 0 | 0 |
| search_B4 | 20 | 10 | -0.6947 | -0.8764 | -0.5008 | 0 | 0 |
| actor_B10 | 20 | 10 | -0.2513 | -0.4003 | -0.1857 | 0 | 0 |
| search_B10 | 20 | 10 | -0.5495 | -0.8144 | -0.3101 | 0 | 0 |
| search_B20 | 20 | 10 | 0.2985 | 0.2462 | 0.3766 | 0 | 0 |
| actor_B20 | 20 | 10 | -0.0466 | -0.0909 | -0.0165 | 0.0008 | 0.0008 |

## Reading (pre-registered interpretation rule, prereg v1.4)

- **Primary endpoints (B = 20, the budget LyDROO uses in phase A).** actor_B20 = −4.7 % [−9.4, −1.7] (Holm p = 0.0006):
  training improves p95 over the identical untrained initialisation, so by the pre-registered rule the exploratory
  hypothesis "the trained actor is no better than its initialisation" is **rejected**; the effect is small.
  search_B20 = +31.6 % [+24.6, +41.7] (Holm p < 1e-4): at equal critic budget, trained LyDROO has a higher p95 than
  coordinate descent truncated at 20 calls (20.22 s vs 15.22 s; full H2 at ≈ 30 calls: 14.91 s).
- **Secondary budgets (B ≤ 10).** The actor matters a lot (−26 % to −33 % vs untrained), and trained DRL beats
  truncated CD by 56–70 %, because CD with very few calls has not yet left its starting mode. The learned actor
  is therefore a useful candidate generator when search is very cheap; once ~20 critic calls per frame are
  affordable, structured search dominates.
- **Descriptive only (not tested):** trained DRL is also below best-of-B random search at every budget
  (33.4/29.1/23.6/20.2 s vs 35.8/31.4/26.3/23.0 s).
- **Pre-registered sensitivity:** without the 3 traces used in the exploratory ablation (20 traces), every test keeps
  its sign and Holm significance (actor_B20 −4.7 % [−9.1, −1.7]; search_B20 +29.9 % [+24.6, +37.7]).
- Caveats as in phase A: ST protocol only (DRL's most favourable case), V = 20, causal CSI, frozen actor at test.
