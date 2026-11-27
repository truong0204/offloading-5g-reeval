# Third-party code: versions, licenses, and every deviation from the original

| Repo | Commit (submodule) | License | Paper |
|---|---|---|---|
| revenol/DROO | 563d6c7723463c3e6b77b470e3200268c5fad4f3 | MIT | Huang et al., TMC 2020, 10.1109/TMC.2019.2928811 |
| revenol/LyDROO | d1084ab1038a49eb8c97b4a9342c456920728eaf | MIT | Bi et al., TWC 2021, 10.1109/TWC.2021.3085319 |
| linkpark/metarl-offloading | a55094fba33627929b029db2022ce8cccce03649 | **none** (GitHub API: no license) | Wang et al., TPDS 2021, 10.1109/TPDS.2020.3014896 |
| huzheyuan740/DEAT | 55396b109f78239270795ea36063fdafd5294748 | **none** | Hu et al., TMC 2024, 10.1109/TMC.2023.3320253 |

Repos without a license: we may run them for research, but **may not redistribute** modified copies; we only reference the pinned commit.

**No source file in any submodule has been edited.** All deviations are made from H24 code and are listed here.

## Runtime shims (reproduction on original setting) — `04_code/repro/run_original.py`

| Target | What | Why |
|---|---|---|
| DROO `mainPyTorch.py`, LyDROO `LyDROO.py` | seed numpy/random/torch before running | originals are unseeded; needed for 10-seed reproduction |
| `plot_rate()` in both: `mpl.style.use('seaborn')` | ignored if the style does not exist | style removed in matplotlib ≥ 3.6 → original crashes after training |
| `plt.show()` | no-op (Agg backend) | headless run |
| cwd | runs in `05_experiments/repro/<policy>/seed<k>/`; DROO's `./data` symlinked | originals write txt/mat outputs to cwd; keep submodules clean |
| LyDROO `LyDROO.py` line 66 `n = 500` | replaced in memory by `n = 10000` before exec | paper (Sec. VI, Fig. 5) uses 10,000 frames; repo default 500 is a demo value (README itself says to increase `n`) |

Known repo-vs-paper difference (not changed): LyDROO paper text says hidden layers 120/80; repo `LyDROO.py` uses `net=[N*3, 256, 128, N]`. We keep the repo value.

## Trace-driven use (pilot T4) — `04_code/src/h24/lyenv.py`

| Original element | Change | Reason |
|---|---|---|
| `LyDROO.py` lines 46–53 `racian_mec`, lines 131–135 i.i.d. channel generation | replaced by `trace_to_h()` (Shannon inversion at the original operating point, fixed R_REF = 50 Mbps, per-WD circular offsets, SNR floor 1e-3) | the only intended change: channel process ← measured trace |
| `LyDROO.py` main loop lines 115–176 | re-implemented as `lyenv.run()` with the same order of operations (queue update, input scaling /10000, OPN decode, adaptive K with Δ=32, critic = `Algo1_NUM`, encode) | original loop is a script, not a function |
| Decision uses `h(t)` of the current frame | decision uses ĥ(t) = h(t−1); realised bits from h(t) at planned power/airtime (`realise()`) | causality on 1-s traces (rule 3); applies equally to all policies |
| Test phase | actor frozen (`learn=False`) on the test segment | measures generalisation; the original DROO script keeps learning on test frames (deviation flagged) |
| `MemoryDNN`, `Algo1_NUM` | imported unchanged | — |

## MRLCO, DEAT

Not executed in this round (see `05_experiments/reproduction.md`).

## MRLCO (phase C) — `04_code/repro/mrlco/run_mrlco.py` (Python 3.7, TF 1.15.5; runs on Kaggle/Colab)

| Target | What | Why |
|---|---|---|
| all scripts | copied to `<out>/seed<k>/` and run there | scripts write logs/checkpoints to cwd; keep submodule clean |
| `random`, numpy, TF | seeded (`tf.compat.v1.set_random_seed`) | originals unseeded |
| `meta_trainer.py` line with `n_itr=2000,` | replaced by `n_itr=N,` **only** in the timing run (`--timing N`) | cost estimate; full runs use 2000 unchanged |
| `meta_evaluator.py` checkpoint `./meta_model_offload20_25_batch_10/meta_model_2900.ckpt` | replaced in memory by `./meta_model_inner_step1/meta_model_final.ckpt` | repo-internal inconsistency: the trainer never writes the 2900 checkpoint (n_itr = 2000, other folder) and no checkpoint is shipped |
| `./meta_model_inner_step1/` | created before training | TF1 Saver requires the parent directory |

### MRLCO trace channel (prereg v1.6, S1b-M) — same runner, `--channel trace` / `--eval-plan trace`

| Target | What | Why |
|---|---|---|
| `env/mec_offloaing_envs/offloading_env.py` | loaded from its original file with 3 in-memory one-line insertions (asserted unique): after `task_graph = OffloadingTaskGraph(...)` in `generate_point_batch_for_random_graphs` -> `_h24_bind(...)`; first line of `get_scheduling_cost_step_by_step` and first line of the per-graph loop of `greedy_solution` -> `_h24_use(task_graph, self.resource_cluster)` | each DAG costed, encoded, prioritised and normalised with ITS OWN constant rate (Resources.bandwidth_up = bandwidth_dl = trace rate); costs, scheduling, encoding and reward formulas untouched |
| channel | `const` (default): no rates bound -> byte-identical behaviour to G3. Checked locally (no TF): offload_random20_12 at const and at "all DAGs 7 Mbps" give greedy 802.46 / 808.92, all-remote 1052.01, all-local 1478.06 and identical encodings | regression |
| `meta_evaluator.py` logger dir | `./meta_evaluate_ppo_log/task_offloading` -> `./h24_eval/<condition>` | one log per evaluation condition |
| `meta_evaluator.py` checkpoint | -> the phase-2 kernel's `h24_final/meta_model_final.ckpt` (copied there after training) | G3 did not keep final checkpoints |
| DL rate | bandwidth_dl = bandwidth_up = trace UL rate | original assumes a symmetric link (7/7); no DL trace of the same sessions |

Known repo-vs-paper differences (not changed): paper Table 2 lists 256 hidden units for encoder/decoder; repo uses `encoder_units=128, decoder_units=128`.
Novelty note for H24: MRLCO's own Fig. 8 already tests generalisation to UNSEEN transmission rates (train 4–22 Mbps, test 5.5/8.5/11.5 Mbps, constant, synthetic). H24's difference: measured, time-varying UL traces.

## DROO trace-driven (phase B) — `04_code/src/h24/wpmec.py`

| Original element | Change | Reason |
|---|---|---|
| `data/data_10.mat` channel samples (i.i.d., lag-1 autocorrelation ≈ 0, CV ≈ 1) | h_i(t) = mean_i(data_10) · r(t + o_i) / 50 Mbps | channel process ← measured trace; mean gains of the original kept |
| `mainPyTorch.py` loop (lines ~80–130) | re-implemented as `run_droo()` with the same order (adaptive K, OP decode, critic = `bisection`, encode best, input × 1e6) | original is a script |
| decision with the current-frame channel | causal: decide with h(t−1), score with h(t) | rule 3; genie arm keeps the original assumption |
| test phase | frozen (`learn=False`) | generalisation; original keeps learning on test frames |
| `optimization.bisection`, `memoryPyTorch.MemoryDNN` | imported unchanged | — |
| `meta_trainer.py` (two-session mode, prereg v1.2a) | session 1: `n_itr=2000,` → `n_itr=1000,` and, after `trainer.train()` returns, `_h24_save(sess)` (all TF global variables incl. Adam slots + python/numpy RNG state); session 2: `start_itr=0,` (main block only) → `start_itr=1000,` and `_h24_restore(sess)` right after `sess.run(tf.global_variables_initializer())` | 2000 iterations ≈ 16 h on Kaggle CPU > 12 h session limit; only deviation: TF op-level random streams restart in session 2 |
| `meta_evaluator.py` lines 117 and 120: `finish_time, energy_cost = env.get_all_{mec,locally}_execute_time()` | → `finish_time = env.get_all_{mec,locally}_execute_time()` (in memory) | repo bug found in the Kaggle smoke test: both functions return ONE list (`offloading_env.py` lines 551–575), so the original evaluator raises `ValueError: not enough values to unpack`; `energy_cost` is not used anywhere else; the printed baseline is `np.mean(finish_time)`, unchanged |
