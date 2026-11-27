"""H24 runner for MRLCO (linkpark/metarl-offloading @ a55094f) on its ORIGINAL setting. Python 3.7 + TF 1.15.

    python run_mrlco.py --repo /path/to/metarl-offloading --out /kaggle/working/mrlco --seed 0 [--timing 5]

The original source files are NOT modified on disk. The runner:
  1. copies the repo into <out>/seed<k>/ (the scripts write logs/checkpoints into the cwd),
  2. seeds python `random`, numpy and TensorFlow (tf.compat.v1.set_random_seed) -- originals are unseeded,
  3. runs meta_trainer.py as __main__ (n_itr = 2000 as in the repo; --timing N replaces it by N to estimate cost),
  4. runs meta_evaluator.py as __main__ with ONE in-memory substitution: the checkpoint path
     './meta_model_offload20_25_batch_10/meta_model_2900.ckpt' (never produced by meta_trainer.py, which saves
     './meta_model_inner_step1/meta_model_final.ckpt' after 2000 iterations) -> the trainer's final checkpoint.
  5. captures stdout of both scripts to <out>/seed<k>/{train,eval}.log and writes run_meta.json.
Two-session mode (prereg v1.2a; the original 2000 iterations take ~16 h > 12 h Kaggle session limit):
  --phase 1 : n_itr 2000 -> 1000; after trainer.train() returns, save ALL TF global variables (incl. Adam slots)
              with tf.compat.v1.train.Saver + pickled python/numpy RNG states to <out>/seed<k>/h24_ckpt/.
  --phase 2 --resume-dir D : start_itr 0 -> 1000 (n_itr stays 2000); right after the original variable
              initialisation, restore all variables and RNG states from D; then the evaluator as in full mode.
  Only deviation from one uninterrupted run: TF op-level random streams restart in session 2.
Trace channel (prereg v1.6, S1b-M; default --channel const leaves everything above unchanged):
  --channel trace --rates rates.json : every DAG gets its OWN constant rate (bandwidth_up = bandwidth_dl, Mbps) taken
              from one second of a measured UL trace; the 19 training DAG sets of meta_trainer.py get train blocks
              0..18 in their listed order. Implemented by loading env/mec_offloaing_envs/offloading_env.py with three
              one-line insertions (asserted unique) that set the Resources bandwidth from the DAG being costed; the
              system model (costs, scheduling, encoding, reward) is unchanged.
  --phase 2 also copies the trainer's final checkpoint to <wd>/h24_final/ so a later kernel can evaluate it.
  --eval-plan trace --model CKPT : no training; runs meta_evaluator.py (21 adaptation iterations on
              offload_random20_12, as in G3) once per condition: 'const' (7 Mbps, = G3), 'tr_b<b>' (test block b,
              scaled), 'raw_b<b>' (test block b, raw Mbps); RNGs re-seeded with --seed before each condition.
Every substitution is listed in H24/04_code/third_party/PATCHES.md.
"""
import argparse
import contextlib
import io
import json
import os
import platform
import random
import shutil
import sys
import time

TRAIN_ITR_OLD = "n_itr=2000,"
START_OLD = "                        start_itr=0,\n                        inner_batch_size=1000)"
INIT_OLD = "        sess.run(tf.global_variables_initializer())\n"
TRAIN_CALL = "        avg_ret, avg_loss, avg_latencies = trainer.train()"
CKPT_DIR = "h24_ckpt"


def _h24_save(sess):
    import pickle
    import numpy as np
    import tensorflow as tf
    os.makedirs(CKPT_DIR, exist_ok=True)
    tf.compat.v1.train.Saver(max_to_keep=1).save(sess, os.path.join(CKPT_DIR, "all_vars"))
    pickle.dump(dict(py=random.getstate(), np=np.random.get_state()), open(os.path.join(CKPT_DIR, "rng.pkl"), "wb"))
    print("H24: saved all variables + RNG state to", os.path.abspath(CKPT_DIR), flush=True)


def _h24_restore(sess):
    import pickle
    import numpy as np
    import tensorflow as tf
    tf.compat.v1.train.Saver().restore(sess, os.path.join(CKPT_DIR, "all_vars"))
    st = pickle.load(open(os.path.join(CKPT_DIR, "rng.pkl"), "rb"))
    random.setstate(st["py"])
    np.random.set_state(st["np"])
    print("H24: restored all variables + RNG state from", os.path.abspath(CKPT_DIR), flush=True)
CKPT_OLD = '"./meta_model_offload20_25_batch_10/meta_model_2900.ckpt"'
CKPT_NEW = '"./meta_model_inner_step1/meta_model_final.ckpt"'
EVAL_LOGDIR = '"./meta_evaluate_ppo_log/task_offloading"'
# repo bug: get_all_{mec,locally}_execute_time() return ONE list; the evaluator unpacks two values -> ValueError
BASE_FIX = [("    finish_time, energy_cost = env.get_all_mec_execute_time()", "    finish_time = env.get_all_mec_execute_time()"),
            ("    finish_time, energy_cost = env.get_all_locally_execute_time()", "    finish_time = env.get_all_locally_execute_time()")]


# ---------------------------------------------------------------- trace channel (prereg v1.6)
TRAIN_SETS = [1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18, 19, 21, 22, 23, 25]   # meta_trainer.py order
TEST_SET = 12
ENV_MOD = "env.mec_offloaing_envs.offloading_env"
H24_RATES = {}          # DAG-set number -> list of per-DAG rates (Mbps); empty = original constant channel
ENV_PATCH = [
    ("            task_graph = OffloadingTaskGraph(graph_file_path + str(i) + '.gv')\n",
     "            task_graph = OffloadingTaskGraph(graph_file_path + str(i) + '.gv')\n"
     "            _h24_bind(task_graph, self.resource_cluster, graph_file_path, i)\n"),
    ("    def get_scheduling_cost_step_by_step(self, plan, task_graph):\n",
     "    def get_scheduling_cost_step_by_step(self, plan, task_graph):\n"
     "        _h24_use(task_graph, self.resource_cluster)\n"),
    ("            for task_graph in task_graph_batch:\n                cloud_avaliable_time = 0.0\n                ws_avaliable_time = 0.0\n",
     "            for task_graph in task_graph_batch:\n                _h24_use(task_graph, self.resource_cluster)\n"
     "                cloud_avaliable_time = 0.0\n                ws_avaliable_time = 0.0\n"),
]


def _h24_bind(task_graph, rc, graph_file_path, i):
    import re
    m = re.search(r"offload_random20_(\d+)/random\.20\.$", graph_file_path)
    r = H24_RATES.get(int(m.group(1))) if m else None
    if H24_RATES:
        assert r is not None, "trace channel: no rates for %s" % graph_file_path
    task_graph.h24_rate = None if r is None else float(r[i])
    _h24_use(task_graph, rc)


def _h24_use(task_graph, rc):
    r = getattr(task_graph, "h24_rate", None)
    if r is not None:
        rc.bandwidth_up = r
        rc.bandwidth_dl = r


def install_channel(wd):
    """Load the env module from its original file with ENV_PATCH applied; must run before any script imports it."""
    import importlib
    import types
    importlib.import_module("env.mec_offloaing_envs")
    path = os.path.join(wd, "env", "mec_offloaing_envs", "offloading_env.py")
    code = open(path).read()
    for old, new in ENV_PATCH:
        assert code.count(old) == 1, "env source changed: %r" % old
        code = code.replace(old, new)
    mod = types.ModuleType(ENV_MOD)
    mod.__file__ = path
    mod.__dict__.update(_h24_bind=_h24_bind, _h24_use=_h24_use)
    sys.modules[ENV_MOD] = mod
    exec(compile(code, path, "exec"), mod.__dict__)
    setattr(sys.modules["env.mec_offloaing_envs"], "offloading_env", mod)


def set_rates(mapping):
    H24_RATES.clear()
    H24_RATES.update(mapping)


class Tee(io.TextIOBase):
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
            st.flush()
        return len(s)


def run_script(path, replacements, log_path, extra_globals=None):
    code = open(path).read()
    for old, new in replacements:
        assert code.count(old) == 1, "source changed: %r not found exactly once in %s" % (old, path)
        code = code.replace(old, new)
    g = {"__name__": "__main__", "__file__": path}
    g.update(extra_globals or {})
    with open(log_path, "w") as lf, contextlib.redirect_stdout(Tee(sys.__stdout__, lf)):
        exec(compile(code, path, "exec"), g)


def eval_conditions(rates):
    sc = rates["scale"]
    conds = [("const", {})]
    for b in sorted(rates["test"], key=int):
        conds.append(("tr_b" + b, {TEST_SET: [sc * r for r in rates["test"][b]]}))
    for b in sorted(rates["test"], key=int):
        conds.append(("raw_b" + b, {TEST_SET: list(rates["test"][b])}))
    return conds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--timing", type=int, default=0, help="if > 0: train only this many meta-iterations (cost estimate)")
    ap.add_argument("--skip-train", action="store_true")
    ap.add_argument("--phase", choices=["full", "1", "2"], default="full")
    ap.add_argument("--resume-dir", default=None, help="phase 2: folder containing h24_ckpt/ from phase 1")
    ap.add_argument("--split", type=int, default=1000, help="iterations done in session 1 (pre-registered: 1000)")
    ap.add_argument("--total", type=int, default=2000, help="total iterations (original: 2000; smaller only for smoke tests)")
    ap.add_argument("--channel", choices=["const", "trace"], default="const", help="training channel (v1.6)")
    ap.add_argument("--rates", default=None, help="rates.json from make_trace_inputs.py")
    ap.add_argument("--eval-plan", choices=["none", "trace"], default="none")
    ap.add_argument("--model", default=None, help="eval-plan trace: trained meta_model_final.ckpt")
    ap.add_argument("--max-conds", type=int, default=0, help="smoke only: evaluate the first N conditions")
    ap.add_argument("--tag", default="", help="suffix of the working directory")
    a = ap.parse_args()

    rates = json.load(open(a.rates)) if a.rates else None
    wd = os.path.join(a.out, "seed%d" % a.seed + ("_timing%d" % a.timing if a.timing else "")
                      + ("_" + a.tag if a.tag else "") + ("" if a.phase == "full" else "_p" + a.phase))
    if not os.path.exists(wd):
        shutil.copytree(a.repo, wd, ignore=shutil.ignore_patterns(".git"))
    os.chdir(wd)
    sys.path.insert(0, wd)

    random.seed(a.seed)
    import numpy as np
    np.random.seed(a.seed)
    import tensorflow as tf
    tf.compat.v1.set_random_seed(a.seed)

    meta = dict(seed=a.seed, timing=a.timing, python=sys.version.split()[0], tf=tf.__version__, numpy=np.__version__,
                platform=platform.platform(), cpu=platform.processor(), channel=a.channel, eval_plan=a.eval_plan,
                tag=a.tag)
    if a.channel == "trace" or a.eval_plan == "trace":
        assert rates is not None, "--rates required"
        install_channel(wd)
        meta["rates_scale"] = rates["scale"]
    if a.eval_plan == "trace":
        assert a.model and os.path.exists(a.model), "--model must point to a trained checkpoint"
        conds = eval_conditions(rates)
        if a.max_conds:
            conds = conds[:a.max_conds]
        meta["conditions"] = [c for c, _ in conds]
        t1 = time.time()
        for name, mp in conds:
            set_rates(mp)
            tf.compat.v1.reset_default_graph()
            random.seed(a.seed)
            np.random.seed(a.seed)
            tf.compat.v1.set_random_seed(a.seed)
            rep = [(CKPT_OLD, repr(os.path.abspath(a.model)).replace("'", '"')),
                   (EVAL_LOGDIR, '"./h24_eval/%s"' % name)] + BASE_FIX
            run_script(os.path.join(wd, "meta_evaluator.py"), rep, os.path.join(wd, "eval_%s.log" % name))
            print("H24 EVAL DONE", name, round(time.time() - t1), flush=True)
        meta["eval_wall_s"] = time.time() - t1
        json.dump(meta, open(os.path.join(wd, "run_meta.json"), "w"), indent=1)
        print("H24 MRLCO RUN DONE", json.dumps(meta))
        return
    if a.channel == "trace":
        set_rates({TRAIN_SETS[int(k)]: [rates["scale"] * r for r in v] for k, v in rates["train"].items()})
        assert sorted(H24_RATES) == sorted(TRAIN_SETS)
    os.makedirs("meta_model_inner_step1", exist_ok=True)   # TF1 Saver needs the parent directory to exist
    if a.phase == "2":
        src = os.path.join(a.resume_dir, CKPT_DIR)
        assert os.path.isdir(src), "phase 2 needs --resume-dir with h24_ckpt/"
        if not os.path.exists(CKPT_DIR):
            shutil.copytree(src, CKPT_DIR)
    meta["phase"] = a.phase
    t0 = time.time()
    if not a.skip_train:
        rep = [(TRAIN_ITR_OLD, "n_itr=%d," % a.timing)] if a.timing else []
        hooks = {"_h24_save": _h24_save, "_h24_restore": _h24_restore}
        if a.phase == "1":
            rep = [(TRAIN_ITR_OLD, "n_itr=%d," % a.split), (TRAIN_CALL, TRAIN_CALL + "\n        _h24_save(sess)")]
        elif a.phase == "2":
            rep = [(START_OLD, START_OLD.replace("start_itr=0,", "start_itr=%d," % a.split)),
                   (INIT_OLD, INIT_OLD + "        _h24_restore(sess)\n")]
            if a.total != 2000:
                rep.append((TRAIN_ITR_OLD, "n_itr=%d," % a.total))
        meta.update(split=a.split, total=a.total)
        run_script(os.path.join(wd, "meta_trainer.py"), rep, os.path.join(wd, "train.log"), hooks)
    meta["train_wall_s"] = time.time() - t0
    if a.phase == "2" and os.path.exists(CKPT_NEW.strip('"')):
        os.makedirs("h24_final", exist_ok=True)
        shutil.copy(CKPT_NEW.strip('"'), os.path.join("h24_final", "meta_model_final.ckpt"))
    if not a.timing and a.phase != "1" and a.channel == "const":
        tf.compat.v1.reset_default_graph()
        tf.compat.v1.set_random_seed(a.seed)
        t1 = time.time()
        run_script(os.path.join(wd, "meta_evaluator.py"), [(CKPT_OLD, CKPT_NEW)] + BASE_FIX, os.path.join(wd, "eval.log"))
        meta["eval_wall_s"] = time.time() - t1
    json.dump(meta, open(os.path.join(wd, "run_meta.json"), "w"), indent=1)
    print("H24 MRLCO RUN DONE", json.dumps(meta))


if __name__ == "__main__":
    main()
