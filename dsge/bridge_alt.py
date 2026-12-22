"""Bridge sampling for M3 and M4 (models with the conventional alternative rail).
step 'prep': posterior draws (second half of the long second stage) and normal proposals;
step 'est' : Meng-Wong estimate with bootstrap s.e. (kernels from kernel_eval.m)."""
import sys, numpy as np, pandas as pd, scipy.io as sio
from scipy.stats import multivariate_normal
sys.path.insert(0, "/home/claude/dsge"); from bridge_estimate_lib import bridge
B = "/home/claude/bridge3/"; N = 4000
class Gauss:
    """normal log density through the Cholesky factor (scipy's eigenvalue cutoff treats
    the small but positive variances of some parameters as zero)"""
    def __init__(self, mu, S):
        self.mu = mu; self.L = np.linalg.cholesky(S); self.c = -np.log(np.diag(self.L)).sum() - 0.5*len(mu)*np.log(2*np.pi)
    def logpdf(self, x):
        z = np.linalg.solve(self.L, (x - self.mu).T); return self.c - 0.5*(z**2).sum(0)
T = {"m3": "/home/claude/alt_m3/amh_m3b.mat", "m4": "/home/claude/alt_m4/amh_m4b.mat", "m3a": "/home/claude/alt_m3/amh_m3.mat", "m4a": "/home/claude/alt_m4/amh_m4.mat"}
if sys.argv[1] == "prep":
    import os; os.makedirs(B, exist_ok=True); rng = np.random.default_rng(2028)
    for k, f in T.items():
        d = sio.loadmat(f); X, LP = d["X"], d["LP"].ravel(); h = len(X)//2; x, lp = X[h:], LP[h:]
        idx = rng.choice(len(x), N, replace=False); mu, S = x.mean(0), np.cov(x.T)
        pd.DataFrame(x[idx]).assign(lp=lp[idx]).to_csv(B + f"{k}_post.csv", index=False)
        pd.DataFrame(rng.multivariate_normal(mu, S, N)).to_csv(B + f"{k}_prop.csv", index=False, header=False)
        np.savez(B + f"{k}_normal.npz", mu=mu, S=S); print(k, x.shape)
else:
    rng = np.random.default_rng(9); rows = []
    for k in T:
        post = pd.read_csv(B + f"{k}_post.csv"); x1, lq1 = post.drop(columns="lp").values, post.lp.values
        x2 = pd.read_csv(B + f"{k}_prop.csv", header=None).values
        lq2 = pd.read_csv(B + f"{k}_kern.csv", header=None).values.ravel().astype(float); lq2[lq2 < -1e9] = -np.inf
        nz = np.load(B + f"{k}_normal.npz"); g = Gauss(nz["mu"], nz["S"])
        lg1, lg2 = g.logpdf(x1), g.logpdf(x2); est = bridge(lq1, lg1, lq2, lg2)
        bs = [bridge(lq1[a], lg1[a], lq2[b], lg2[b], iters=300) for a, b in
              ((rng.integers(0, N, N), rng.integers(0, N, N)) for _ in range(100))]
        # modified harmonic mean (Geweke), truncated normal at p = 0.9, on the second half
        d = sio.loadmat(T[k]); X, LP = d["X"], d["LP"].ravel(); h = len(X)//2; x, lp = X[h:], LP[h:]
        from scipy.stats import chi2
        Si = np.linalg.pinv(nz["S"]); dv = x - nz["mu"]; q = np.einsum("ij,jk,ik->i", dv, Si, dv); p = 0.9; dd = x.shape[1]
        lf = g.logpdf(x) - np.log(p); lf[q > chi2.ppf(p, dd)] = -np.inf
        from scipy.special import logsumexp
        mhm = -(logsumexp(lf - lp) - np.log(len(lp)))
        rows.append(dict(model=k, bridge=est, se=np.std(bs), mhm=mhm, valid=np.mean(np.isfinite(lq2))))
    r = pd.DataFrame(rows); print(r.round(3).to_string()); r.to_csv(B + "alt_ml.csv", index=False)
    print(r.set_index("model").bridge.to_dict())
