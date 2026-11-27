# MRLCO timing on Kaggle CPU (2026-11-21)

| Kernel | meta-iterations | train wall (s) | env setup (s) |
|---|---|---|---|
| h24-mrlco-timing v2 | 5 | 659.2 | 310 |
| h24-mrlco-timing25 v1 | 25 | 1229.9 | (separate session) |

Per meta-iteration = (1229.9 − 659.2) / 20 = **28.5 s**; fixed overhead ≈ 659.2 − 5 × 28.5 ≈ 516 s.
Original n_itr = 2000 → ≈ 516 + 2000 × 28.5 ≈ 57 600 s ≈ **16.0 h** training (+ ~5 min env setup + evaluator), which
**exceeds the 12 h Kaggle session limit**. Caveat: the two timings ran on different Kaggle sessions (hardware may differ).
`save_variables` (policies/meta_seq2seq_policy.py:422) stores policy variables only (joblib), not Adam slots.
Environment: Python 3.7.12, TF 1.15.5, numpy 1.18.5, mpi4py 3.1.3, openmpi 4.1.6, protobuf 3.20.3, gym 0.17.3.
