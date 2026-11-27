# S1g: why K does not shrink (prereg v1.10)

A0 reproduces S1f K3' 'code' (K mean + top-1 at 30k): max |dev| = 0 over 10 runs.

## Arms (N, 30 000 frames; last 2 000 frames; mean over seeds)

| arm | N | seeds | K [min, max] | K @10k | top-1 | ΣQ | Σ rate | Σ w·rate | regret p50 | regret p95 | frac regret = 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | 10 | 5 | 9.81 [9.57, 9.95] | 9.96 | 45.2 % | 359.6 | 30.1 | 37.6 | 2.052 % | 50.100 % | 44.9 % |
| A0 | 30 | 5 | 28.81 [28.56, 28.92] | 28.98 | 3.7 % | 34.0 | 30 | 37.5 | 3.513 % | 13.977 % | 3.4 % |
| A1 | 10 | 5 | 9.68 [9.48, 9.94] | 9.86 | 46.9 % | 351.4 | 30.1 | 37.6 | 1.315 % | 48.925 % | 46.6 % |
| A1 | 30 | 5 | 28.61 [28.40, 28.89] | 28.88 | 3.6 % | 34.1 | 30 | 37.5 | 3.268 % | 13.735 % | 3.4 % |
| A2 | 10 | 5 | 2.20 [2.00, 3.00] | 6.09 | 58.9 % | 403.4 | 30.1 | 37.6 | 0.000 % | 44.693 % | 55.2 % |
| A2 | 30 | 5 | 17.21 [14.03, 21.00] | 20.40 | 6.6 % | 35.0 | 30 | 37.5 | 2.037 % | 11.988 % | 6.3 % |
| A3 | 30 | 5 | 17.11 [15.78, 19.00] | 20.29 | 6.0 % | 35.0 | 30 | 37.5 | 2.176 % | 11.835 % | 5.8 % |

Regret = (best of the 2K candidates − candidate 0) / |best|, objective of (P2), per frame; candidate 0 = the actor's own rounded output. Descriptive (G-c).

## Preregistered readings

- **G-a:** A1, N = 30: seeds with top-1 ≥ 20 % or K < 15: 0/5 → not triggered
- **G-b:** A2, N = 30: seeds K < 5: 0/5 → condition 'K < 5 in ≥ 4/5' not met; ΣQ A2/A0 = 1.027

## K1 with the 'paper' actor (i.i.d. channel; Δ = (DRL − H2)/H2 on p95, CI stratified bootstrap window → seed)

| CSI | DRL | n seeds | Δ (this actor) | CI 95 % | Δ S1b-1 (released actor) | CI 95 % | change (pp) |
|---|---|---|---|---|---|---|---|
| genie | DRL_frozen | 10 | +8.0 % | [+6.2; +9.7] | +20.0 % | [+16.3; +23.9] | -12.0 |
| genie | DRL_learn | 10 | +6.9 % | [+5.3; +8.6] | +19.0 % | [+15.6; +22.5] | -12.0 |
| causal | DRL_frozen | 10 | +19.9 % | [+16.8; +23.1] | +26.2 % | [+22.2; +30.4] | -6.4 |
| causal | DRL_learn | 10 | +18.9 % | [+16.0; +21.8] | +26.5 % | [+22.4; +30.7] | -7.6 |

K1 pipeline check (released actor, seed 0, genie) vs S1b-1: 46 DRL rows, max |Δp95| = 0 s.

## Frame time, sequential, one process (no other job running)

| arm | N | seed | K last 2 000 | ms/frame mean | ms/frame p50 | same K as parallel run |
|---|---|---|---|---|---|---|
| A0 | 10 | 0 | 9.81 | 9.9 | 10.2 | True |
| A0 | 30 | 0 | 28.56 | 36.3 | 36.2 | True |
| A1 | 10 | 0 | 9.48 | 9.4 | 9.8 | True |
| A1 | 30 | 0 | 28.59 | 36.0 | 35.9 | True |
| A2 | 10 | 0 | 2.00 | 1.9 | 1.9 | True |
| A2 | 30 | 0 | 16.00 | 18.6 | 18.5 | True |
| A3 | 30 | 0 | 15.78 | 18.4 | 18.3 | True |

