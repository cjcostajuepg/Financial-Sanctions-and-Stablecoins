"""Ajuste 4: bridge sampling for the measurement variants (one chain per model and variant).
prep <v>: proposals; est <v>: estimates (kernels from the variant's j2 model)."""
import sys, os, numpy as np, pandas as pd, scipy.io as sio
sys.path.insert(0, "/home/claude/dsge"); from bridge_estimate_lib import bridge, Gauss
step, v = sys.argv[1], sys.argv[2]; B = f"/home/claude/bridge4/meas_{v}/"; os.makedirs(B, exist_ok=True); N = 4000
for m in ("m3", "m4"):
    z = sio.loadmat(f"/home/claude/jac2/meas_{v}_{m}/{m}_chain2.mat"); X, LP = z["X"], z["LP"].ravel(); h = len(X)//2; x, lp = X[h:], LP[h:]
    if step == "prep":
        rng = np.random.default_rng(31); idx = rng.choice(len(x), N, replace=False); mu, S = x.mean(0), np.cov(x.T)
        pd.DataFrame(x[idx]).assign(lp=lp[idx]).to_csv(B + f"{m}_post.csv", index=False)
        pd.DataFrame(rng.multivariate_normal(mu, S, N)).to_csv(B + f"{m}_prop.csv", index=False, header=False); np.savez(B + f"{m}_normal.npz", mu=mu, S=S)
    else:
        post = pd.read_csv(B + f"{m}_post.csv"); x1, lq1 = post.drop(columns="lp").values, post.lp.values
        x2 = pd.read_csv(B + f"{m}_prop.csv", header=None).values; lq2 = pd.read_csv(B + f"{m}_kern.csv", header=None).values.ravel().astype(float); lq2[lq2 < -1e9] = -np.inf
        nz = np.load(B + f"{m}_normal.npz"); g = Gauss(nz["mu"], nz["S"]); print(v, m, round(bridge(lq1, g.logpdf(x1), lq2, g.logpdf(x2)), 2))
