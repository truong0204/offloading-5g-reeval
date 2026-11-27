"""Run an ORIGINAL third-party script on its ORIGINAL setting, unmodified on disk, with a fixed seed.

    uv run python 04_code/repro/run_original.py droo   --seed 0
    uv run python 04_code/repro/run_original.py lydroo --seed 0 [--frames 10000]

What the runner does (all listed in 04_code/third_party/PATCHES.md):
  * seeds numpy / random / torch (originals do not seed),
  * makes matplotlib non-interactive (plt.show -> no-op) and ignores mpl.style.use('seaborn'),
    which was removed from matplotlib >= 3.6 and would crash the original plotting code,
  * runs inside 05_experiments/repro/<policy>/seed<k>/ so that output files never land in the submodule,
  * LyDROO only: optional source-level substitution of the frame count `n = 500` (repo default) by the
    value stated in the paper (10,000 frames, Sec. VI / Fig. 5). Nothing else in the source is changed.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import random
import runpy
import sys
import time
from pathlib import Path

import numpy as np

H24 = Path(__file__).resolve().parents[2]
TP = H24 / "04_code" / "third_party"


def shim_matplotlib() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.show = lambda *a, **k: None
    _orig = matplotlib.style.use

    def _use(style, *a, **k):
        try:
            return _orig(style, *a, **k)
        except OSError:
            return None
    matplotlib.style.use = _use


def seed_all(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    import torch
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("policy", choices=["droo", "lydroo"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--frames", type=int, default=None, help="LyDROO only: override repo default n=500")
    a = ap.parse_args()

    src_dir = TP / {"droo": "DROO", "lydroo": "LyDROO"}[a.policy]
    script = {"droo": "mainPyTorch.py", "lydroo": "LyDROO.py"}[a.policy]
    run_dir = H24 / "05_experiments" / "repro" / a.policy / f"seed{a.seed}"
    run_dir.mkdir(parents=True, exist_ok=True)
    if a.policy == "droo":                                     # original reads ./data/data_10.mat
        link = run_dir / "data"
        if link.is_symlink() and not link.exists():             # stale link (e.g. repo moved)
            link.unlink()
        if not link.exists():
            os.symlink(os.path.relpath(src_dir / "data", run_dir), link)   # relative: survives moving H24
    os.chdir(run_dir)
    sys.path.insert(0, str(src_dir))
    shim_matplotlib()
    seed_all(a.seed)

    t0 = time.time()
    if a.policy == "lydroo" and a.frames:
        code = (src_dir / script).read_text()
        old = "    n = 500                     # number of time frames"
        assert code.count(old) == 1, "LyDROO source changed; update PATCHES.md"
        code = code.replace(old, f"    n = {a.frames}                     # number of time frames  [H24 runner override]")
        g = {"__name__": "__main__", "__file__": str(src_dir / script)}
        exec(compile(code, str(src_dir / script), "exec"), g)
    else:
        runpy.run_path(str(src_dir / script), run_name="__main__")
    import torch
    meta = dict(policy=a.policy, seed=a.seed, frames=a.frames, wall_s=time.time() - t0,
                python=sys.version.split()[0], numpy=np.__version__, torch=torch.__version__,
                machine=platform.machine(), processor=platform.processor(), platform=platform.platform())
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
