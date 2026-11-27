"""Generate PRIVATE Kaggle kernels (CPU, internet on) that reproduce MRLCO on its original setting (prereg v1.2)
and run it on measured UL traces (prereg v1.6, kernels h24-mrlco-v16-*; rates embedded from the git-ignored
05_experiments/results/mrlco/trace_inputs/rates.json, which only these private kernels receive).

    uv run python 04_code/repro/mrlco/make_kaggle_kernels.py            # writes 04_code/repro/mrlco/kaggle/<name>/
    uvx --from kaggle==1.7.4.5 kaggle kernels push -p 04_code/repro/mrlco/kaggle/h24-mrlco-timing

The Kaggle username is read from ~/.kaggle/kaggle.json (never written into the repo beyond kernel-metadata.json,
which is git-ignored). Each kernel: Python 3.7 env (Miniforge) + TF 1.15.5, clone of linkpark/metarl-offloading at
the pinned commit, embedded copy of run_mrlco.py, one run (timing or one seed), logs zipped to /kaggle/working.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "a55094fba33627929b029db2022ce8cccce03649"
RUNS = {"h24-mrlco-timing": ["--seed", "0", "--timing", "5"], "h24-mrlco-timing25": ["--seed", "0", "--timing", "25"],
        "h24-mrlco-smoke-p1": ["--seed", "0", "--phase", "1", "--split", "2", "--total", "4"],
        "h24-mrlco-smoke-p2": ["--seed", "0", "--phase", "2", "--split", "2", "--total", "4"]}
for _k in (0, 1, 2):
    RUNS[f"h24-mrlco-seed{_k}-p1"] = ["--seed", str(_k), "--phase", "1"]
    RUNS[f"h24-mrlco-seed{_k}-p2"] = ["--seed", str(_k), "--phase", "2"]
PREV = {k: k.replace("-p2", "-p1") for k in RUNS if k.endswith("-p2")}     # phase 2 reads phase 1's output

# prereg v1.6 (S1b-M): MRLCO on measured UL traces. RATES[name] = which rates file is embedded ("real" | "dry").
RATES = {}
SEEDS_V16 = list(range(10))
for _k in SEEDS_V16:
    for _ch in ("const", "trace"):
        _b = f"h24-mrlco-v16-{_ch}-s{_k}"
        _t = ["--seed", str(_k), "--channel", _ch, "--tag", _ch]
        RUNS[_b + "-p1"] = _t + ["--phase", "1"]
        RUNS[_b + "-p2"] = _t + ["--phase", "2"]
        PREV[_b + "-p2"] = _b + "-p1"
        RUNS[_b + "-eval"] = ["--seed", str(_k), "--eval-plan", "trace", "--tag", _ch + "_eval"]
        PREV[_b + "-eval"] = _b + "-p2"
        if _ch == "trace":                     # training kernels never receive test blocks
            RATES[_b + "-p1"] = RATES[_b + "-p2"] = "train"
        RATES[_b + "-eval"] = "real"
# smoke (4 iterations, dry rates whose 'test' blocks are TRAIN blocks 0-1; outputs never analysed)
_s = "h24-mrlco-v16-smoke"
RUNS[_s + "-p1"] = ["--seed", "0", "--channel", "trace", "--tag", "trace", "--phase", "1", "--split", "2", "--total", "4"]
RUNS[_s + "-p2"] = ["--seed", "0", "--channel", "trace", "--tag", "trace", "--phase", "2", "--split", "2", "--total", "4"]
RUNS[_s + "-eval"] = ["--seed", "0", "--eval-plan", "trace", "--tag", "eval", "--max-conds", "3"]
PREV[_s + "-p2"], PREV[_s + "-eval"] = _s + "-p1", _s + "-p2"
for _n in (_s + "-p1", _s + "-p2", _s + "-eval"):
    RATES[_n] = "dry"
TRACE_INPUTS = HERE.parents[2] / "05_experiments" / "results" / "mrlco" / "trace_inputs"


def rates_text(kind: str) -> str:
    r = json.loads((TRACE_INPUTS / "rates.json").read_text())
    if kind == "dry":                          # never ship test blocks to a smoke run
        r["test"] = {"0": r["train"]["0"], "1": r["train"]["1"]}
    elif kind == "train":
        r["test"] = {}
    else:
        assert kind == "real", kind
    return json.dumps(r, separators=(",", ":"))


SETUP = r"""import subprocess, sys, os, time
W = '/kaggle/working'
def sh(cmd):
    print('$', cmd, flush=True)
    r = subprocess.run(['bash', '-o', 'pipefail', '-c', cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(r.stdout[-4000:], flush=True)
    if r.returncode != 0:
        raise SystemExit('FAILED: ' + cmd)
t0 = time.time()
sh('wget -q https://github.com/conda-forge/miniforge/releases/download/24.3.0-0/Miniforge3-24.3.0-0-Linux-x86_64.sh -O /tmp/mf.sh')
sh('bash /tmp/mf.sh -b -p /tmp/mf')
sh('/tmp/mf/bin/conda create -y -q -p /tmp/py37 -c conda-forge python=3.7')
sh('/tmp/mf/bin/conda install -y -q -p /tmp/py37 -c conda-forge mpi4py openmpi')   # solver picks a py3.7 build; versions recorded below
sh('/tmp/py37/bin/pip install -q tensorflow==1.15.5 numpy==1.18.5 protobuf==3.20.3 scipy==1.4.1 gym==0.17.3 '
   'joblib==1.1.1 pyprind==2.11.3 graphviz==0.20.1 pydotplus==2.0.2')
sh('/tmp/py37/bin/python -c "import tensorflow as tf, numpy, mpi4py; print(tf.__version__, numpy.__version__)"')
sh(f'git clone -q https://github.com/linkpark/metarl-offloading.git /tmp/metarl-offloading && cd /tmp/metarl-offloading && git checkout -q {COMMIT} && git log --oneline -1')
sh(f'/tmp/mf/bin/conda list -p /tmp/py37 > {W}/env_conda_list.txt; /tmp/py37/bin/pip freeze > {W}/env_pip_freeze.txt; grep -iE "^(python|mpi4py|openmpi|tensorflow|numpy) " {W}/env_conda_list.txt')
print('setup seconds', round(time.time() - t0), flush=True)
"""


def notebook(args: list[str], prev: str | None = None, rates: str | None = None) -> dict:
    runner = (HERE / "run_mrlco.py").read_text()
    resume = ""
    if prev and "--eval-plan" in args:   # evaluation kernel: the trained model of the phase-2 kernel
        resume = ("import glob\nR = sorted(glob.glob('/kaggle/input/**/h24_final/meta_model_final.ckpt', recursive=True)); print('model candidates', R)\n"
                  "assert len(R) == 1, 'need exactly one trained model'\nRES = ' --model ' + R[0]\n")
    elif prev:   # locate phase-1 checkpoint wherever Kaggle mounts the source kernel's output
        resume = ("import glob\nR = sorted(glob.glob('/kaggle/input/**/h24_ckpt', recursive=True)); print('resume candidates', R)\n"
                  "assert R, 'phase-1 checkpoint not mounted'\nRES = ' --resume-dir ' + R[0][:-len('/h24_ckpt')]\n")
    if rates:
        args = args + ["--rates", "/kaggle/working/rates.json"]
    cells = [
        "# H24 MRLCO reproduction (prereg v1.2). Generated by make_kaggle_kernels.py",
        SETUP.replace("{COMMIT}", COMMIT),
        "open('/kaggle/working/run_mrlco.py','w').write(" + repr(runner) + ")"
        + ("\nopen('/kaggle/working/rates.json','w').write(" + repr(rates_text(rates)) + ")" if rates else ""),
        resume + "sh('cd /kaggle/working && /tmp/py37/bin/python run_mrlco.py --repo /tmp/metarl-offloading --out /tmp/mrlco "
        + " ".join(args) + "'" + (" + RES + '" if prev else " + '") + " 2>&1 | tail -40')",
        "sh(r'cd /tmp && find mrlco \\( -name \"*.log\" -o -name \"*.csv\" -o -name \"run_meta.json\" -o -name \"progress*\" \\) "
        "| zip -q -@ /kaggle/working/mrlco_results.zip && ls -la /kaggle/working/mrlco_results.zip')",
        "import glob, shutil\nfor d in glob.glob('/tmp/mrlco/*_p1/h24_ckpt'):\n    shutil.copytree(d, '/kaggle/working/p1/h24_ckpt', dirs_exist_ok=True)\n"
        "for d in glob.glob('/tmp/mrlco/*_p2/h24_final'):\n    shutil.copytree(d, '/kaggle/working/p2/h24_final', dirs_exist_ok=True)\n"
        "print(sorted(glob.glob('/kaggle/working/p*/h24_*/*')))",
    ]
    return {"cells": [{"cell_type": "markdown", "metadata": {}, "source": cells[0]}] +
                     [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells[1:]],
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def main() -> None:
    user = json.loads((Path.home() / ".kaggle" / "kaggle.json").read_text())["username"]
    for name, args in RUNS.items():
        d = HERE / "kaggle" / name
        d.mkdir(parents=True, exist_ok=True)
        prev = PREV.get(name)
        (d / "notebook.ipynb").write_text(json.dumps(notebook(args, prev, RATES.get(name)), indent=1))
        (d / "kernel-metadata.json").write_text(json.dumps(dict(
            id=f"{user}/{name}", title=name, code_file="notebook.ipynb", language="python", kernel_type="notebook",
            is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=True,
            dataset_sources=[], competition_sources=[], kernel_sources=[f"{user}/{prev}"] if prev else [],
            model_sources=[]), indent=1))
        print("wrote", d)


if __name__ == "__main__":
    main()
