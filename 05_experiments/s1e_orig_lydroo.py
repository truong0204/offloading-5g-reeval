"""Run the ORIGINAL LyDROO.py main block unchanged except n (frames), N, lambda_i = load/N, and seeds; log K history."""
import sys, json, numpy as np, matplotlib
matplotlib.use("Agg")
src_path, N, n, load, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
src = open(src_path).read()
for a, b in [("    N =10 ", f"    N ={N} "), ("    n = 500 ", f"    n = {n} "),
             ("arrival_lambda = 3*np.ones((N))", f"arrival_lambda = {load}/N*np.ones((N))"),
             ("sio.savemat(", "0 and sio.savemat("), ("mpl.style.use('seaborn')", "pass")]:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
import torch; torch.manual_seed(seed); np.random.seed(seed)
g = {"__name__": "__main__", "__file__": src_path}
sys.path.insert(0, src_path.rsplit("/", 1)[0])
exec(compile(src, src_path, "exec"), g)
k = g["k_idx_his"]; Delta = 32; K = N; Ks = []
for i in range(n):                       # replay the original K rule on the recorded indices
    if i > 0 and i % Delta == 0:
        K = min(max(np.array(k[i - Delta:i - 1]) % K) + 2, N)
    Ks.append(K)
Ks = np.array(Ks); ms = np.array(k) % Ks
json.dump(dict(N=N, n=n, load=load, seed=seed, K_by_500=[float(Ks[i:i+500].mean()) for i in range(0, n, 500)],
               top1_last2000=float((ms[-2000:] == 0).mean()), K_last2000=float(Ks[-2000:].mean()),
               cost_by_10pct=[float(c.mean()) for c in np.array_split(np.array(g["mem"].cost_his), 10)],
               Q_last=float(g["Q"][-min(2000, n):].sum(1).mean())), open(out, "w"))
print("DONE", out)
