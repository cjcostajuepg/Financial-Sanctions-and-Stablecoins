"""Bridge sampling (Meng and Wong 1996), step 1: posterior draws and proposal draws.

Targets: the M0, M1 and M2 posteriors on the common observables (MCMC runs of
mhm_run.sh), and the two regions of the baseline M2 posterior (chains 1 and 4:
smaller crypto share; chains 2 and 3: larger share). For each target, a multivariate
normal is fitted to the second half of the draws and N proposal draws are written to
/home/claude/bridge/<target>_prop.csv; the posterior draws and their log kernels go
to <target>_post.csv. The log kernels at the proposal draws are computed in Dynare
(kernel_eval.m) and combined in bridge_estimate.py.
"""
import glob
import re

import numpy as np
import pandas as pd
import scipy.io as sio

N = 4000
rng = np.random.default_rng(2026)


def chain(folder, run):
    fs = sorted(glob.glob(f"{folder}/{run}/metropolis/{run}_mh*_blck1.mat"),
                key=lambda f: int(re.search(r"_mh(\d+)_blck", f).group(1)))
    x = np.vstack([sio.loadmat(f)["x2"] for f in fs])
    lp = np.concatenate([sio.loadmat(f)["logpo2"].ravel() for f in fs])
    h = len(x) // 2
    return x[h:], lp[h:]


targets = {}
for m in ("m0", "m1", "m2"):
    run = f"est_{m}_o2_sd10"
    targets[m + "_o2"] = [chain(f"/home/claude/mhm_{run}", run)]
targets["m2_regionL"] = [chain(f"/home/claude/chain{k}", "est_m2_o4_sd10") for k in (1, 4)]
targets["m2_regionH"] = [chain(f"/home/claude/chain{k}", "est_m2_o4_sd10") for k in (2, 3)]
for name, parts in targets.items():
    x = np.vstack([p[0] for p in parts])
    lp = np.concatenate([p[1] for p in parts])
    idx = rng.choice(len(x), size=min(N, len(x)), replace=False)
    mu, S = x.mean(0), np.cov(x.T)
    prop = rng.multivariate_normal(mu, S, size=N)
    pd.DataFrame(x[idx]).assign(lp=lp[idx]).to_csv(f"/home/claude/bridge/{name}_post.csv", index=False)
    pd.DataFrame(prop).to_csv(f"/home/claude/bridge/{name}_prop.csv", index=False, header=False)
    np.savez(f"/home/claude/bridge/{name}_normal.npz", mu=mu, S=S)
    print(name, x.shape, round(lp.mean(), 1))
