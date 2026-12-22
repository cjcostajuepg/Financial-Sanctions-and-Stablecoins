"""Stability of the region masses (Online Appendix): bridge-sampling targets for
(i) regions defined by a threshold on lambda, applied to the pooled draws of the four
chains, (ii) each chain alone, and (iii) the chain-defined regions with new proposal
seeds. Writes <target>_post.csv, _prop.csv, _normal.npz and _region.txt to /home/claude/bridge2."""
import glob, re, numpy as np, pandas as pd, scipy.io as sio
B = "/home/claude/bridge2/"; N = 4000; ILAM = 14

def chain(k):
    run = "est_m2_o4_sd10"; folder = f"/home/claude/chain{k}"
    fs = sorted(glob.glob(f"{folder}/{run}/metropolis/{run}_mh*_blck1.mat"),
                key=lambda f: int(re.search(r"_mh(\d+)_blck", f).group(1)))
    x = np.vstack([sio.loadmat(f)["x2"] for f in fs]); lp = np.concatenate([sio.loadmat(f)["logpo2"].ravel() for f in fs])
    h = len(x) // 2; return x[h:], lp[h:]

C = {k: chain(k) for k in (1, 2, 3, 4)}
X = np.vstack([C[k][0] for k in C]); LP = np.concatenate([C[k][1] for k in C])
print("lambda quantiles", np.percentile(X[:, ILAM], [5, 25, 50, 75, 95]).round(1))
targets = {}
for c in (40.0, 42.5, 45.0):
    m = X[:, ILAM] < c
    targets[f"thr{c}_below"] = (X[m], LP[m], ("below", c))
    targets[f"thr{c}_above"] = (X[~m], LP[~m], ("above", c))
for k in C:
    targets[f"chain{k}"] = (C[k][0], C[k][1], ("none", 0))
for seed in (11, 12, 13):
    for nm, ks in (("L", (1, 4)), ("H", (2, 3))):
        targets[f"seed{seed}_{nm}"] = (np.vstack([C[k][0] for k in ks]), np.concatenate([C[k][1] for k in ks]), ("none", 0), seed)
for name, t in targets.items():
    x, lp, reg = t[0], t[1], t[2]; rng = np.random.default_rng(t[3] if len(t) > 3 else 2027)
    idx = rng.choice(len(x), size=min(N, len(x)), replace=False)
    mu, S = x.mean(0), np.cov(x.T); prop = rng.multivariate_normal(mu, S, size=N)
    pd.DataFrame(x[idx]).assign(lp=lp[idx]).to_csv(B + f"{name}_post.csv", index=False)
    pd.DataFrame(prop).to_csv(B + f"{name}_prop.csv", index=False, header=False)
    np.savez(B + f"{name}_normal.npz", mu=mu, S=S, n=len(x))
    open(B + f"{name}_region.txt", "w").write(f"{reg[0]},{reg[1]}")
    print(name, x.shape, f"{len(x)/len(X):.3f}")
