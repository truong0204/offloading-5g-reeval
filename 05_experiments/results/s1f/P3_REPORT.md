# S1f P3: S1b-6 on the queue-stable trace subset (post hoc, descriptive)

DECISIONS_S2e §2 P3. Stable = gate A of S1e at N = 10, λ_i = 3 (H2 on the train half, 10 000 frames, r = mean backlog [7500, 10000) / [5000, 7500) ≤ 1.25); the label uses no test data. Same per-job JSON, Δ, bootstrap and seeds as S1b-6. **Not preregistered; no Holm; descriptive only.**

Reproduction of the committed S1b-6 table on the full set: max |Δ estimate| = 8.33e-17.

Stable traces: 13/23 (E1 8/8, E3 4/5, E4 1/10).

| set | CSI | stratum | traces | Δ_T (%) | Δ_S (%) | d = T − S (pp) | p boot |
|---|---|---|---|---|---|---|---|
| all | causal | pooled | 23 | +23.1 [+10.6; +38.3] | +16.7 [+10.3; +27.6] | +6.4 [+0.4; +14.2] | 0.0284 |
| all | causal | dynamic | 13 | +32.9 [+24.5; +40.0] | +21.8 [+16.3; +29.6] | +11.1 [+5.8; +16.9] | 0.0000 |
| all | causal | static | 10 | +10.3 [+8.5; +12.0] | +10.2 [+8.9; +11.5] | +0.2 [-1.9; +2.2] | 0.8400 |
| all | genie | pooled | 23 | +20.9 [+9.5; +33.6] | +14.7 [+9.8; +24.0] | +6.2 [-1.6; +18.5] | 0.1624 |
| all | genie | dynamic | 13 | +29.7 [+23.7; +36.8] | +17.8 [+9.4; +28.4] | +11.9 [+0.2; +20.8] | 0.0472 |
| all | genie | static | 10 | +9.4 [+8.1; +10.7] | +10.6 [+9.0; +12.3] | -1.2 [-3.2; +0.7] | 0.2368 |
| stable | causal | pooled | 13 | +31.0 [+10.0; +39.2] | +20.5 [+10.8; +28.2] | +10.5 [-0.5; +16.1] | 0.0582 |
| stable | causal | dynamic | 12 | +32.8 [+24.3; +41.1] | +21.3 [+16.4; +30.1] | +11.5 [+5.7; +17.4] | 0.0000 |
| stable | causal | static | 1 | – | – | – | – |
| stable | genie | pooled | 13 | +28.1 [+10.0; +35.3] | +18.2 [+10.4; +27.8] | +9.9 [-3.1; +18.1] | 0.1404 |
| stable | genie | dynamic | 12 | +29.6 [+23.3; +37.2] | +18.7 [+10.3; +28.9] | +10.9 [-0.5; +19.6] | 0.0596 |
| stable | genie | static | 1 | – | – | – | – |

Δ_T causal pooled is the main number of S1b-4 / S1b-6 (+23.1 % on the full set).

Unstable traces (r > 1.25):

| trace | env | r |
|---|---|---|
| S21MN_UL_S20UPM_r20085 | E3_TMoNSA_walk | 1.262 |
| TGX_UL_r1 | E4_private_static | 1.280 |
| TGX_UL_r10 | E4_private_static | 1.309 |
| TGX_UL_r3 | E4_private_static | 1.289 |
| TGX_UL_r4 | E4_private_static | 1.268 |
| TGX_UL_r5 | E4_private_static | 1.272 |
| TGX_UL_r6 | E4_private_static | 1.254 |
| TGX_UL_r7 | E4_private_static | 1.278 |
| TGX_UL_r8 | E4_private_static | 1.287 |
| TGX_UL_r9 | E4_private_static | 1.255 |
