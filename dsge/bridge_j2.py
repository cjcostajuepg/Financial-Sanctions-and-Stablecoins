"""Ajuste 2: bridge sampling for M3 and M4 in the share coordinates, by chain (each chain is
one initialization) and pooled. prep: proposals; est: estimates (kernels from jac2_rwmh.m)."""
import sys, os, glob, numpy as np, pandas as pd, scipy.io as sio
sys.path.insert(0, "/home/claude/dsge"); from bridge_estimate_lib import bridge
from bridge_estimate_lib import Gauss
B = "/home/claude/bridge4/"; N = 4000; os.makedirs(B, exist_ok=True)
def chains(m, d="/home/claude/jac2"):
    out = {}
    for f in sorted(glob.glob(f"{d}/{m}_chain*.mat")):
        z = sio.loadmat(f); X, LP = z["X"], z["LP"].ravel(); h = len(X)//2; out[int(f[-5])] = (X[h:], LP[h:])
    return out
targets = {}
MODELS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["m3", "m4"]
for m in MODELS:
    C = chains(m)
    for c, v in C.items(): targets[f"{m}_c{c}"] = v
    targets[f"{m}_pool"] = (np.vstack([v[0] for v in C.values()]), np.concatenate([v[1] for v in C.values()]))
if sys.argv[1] == "prep":
    rng = np.random.default_rng(2030)
    for k, (x, lp) in targets.items():
        idx = rng.choice(len(x), N, replace=False); mu, S = x.mean(0), np.cov(x.T)
        pd.DataFrame(x[idx]).assign(lp=lp[idx]).to_csv(B + f"{k}_post.csv", index=False)
        pd.DataFrame(rng.multivariate_normal(mu, S, N)).to_csv(B + f"{k}_prop.csv", index=False, header=False)
        np.savez(B + f"{k}_normal.npz", mu=mu, S=S); print(k, x.shape)
else:
    rng = np.random.default_rng(10); rows = []
    for k in targets:
        if not os.path.exists(B + f"{k}_kern.csv"): continue
        post = pd.read_csv(B + f"{k}_post.csv"); x1, lq1 = post.drop(columns="lp").values, post.lp.values
        x2 = pd.read_csv(B + f"{k}_prop.csv", header=None).values
        lq2 = pd.read_csv(B + f"{k}_kern.csv", header=None).values.ravel().astype(float); lq2[lq2 < -1e9] = -np.inf
        nz = np.load(B + f"{k}_normal.npz"); g = Gauss(nz["mu"], nz["S"]); lg1, lg2 = g.logpdf(x1), g.logpdf(x2)
        est = bridge(lq1, lg1, lq2, lg2)
        bs = [bridge(lq1[a], lg1[a], lq2[b], lg2[b], iters=300) for a, b in ((rng.integers(0, N, N), rng.integers(0, N, N)) for _ in range(100))]
        rows.append(dict(target=k, log_ml=est, se=np.std(bs)))
    r = pd.DataFrame(rows).set_index("target"); print(r.round(2).to_string()); r.to_csv(B + f"ml_j2_{'_'.join(MODELS)}.csv")
