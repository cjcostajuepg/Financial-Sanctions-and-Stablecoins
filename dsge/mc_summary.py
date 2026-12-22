"""Summary of the Monte Carlo recovery test with the Russian sample structure."""
import glob
import re

import numpy as np
import pandas as pd
import scipy.io as sio

TRUE = dict(lam=40, psi1=0.02, psi2=0.6, phis=0.10, kap=0.04, gam1=5, gam2=0.5, vsh=0.5,
            es=0.03, ee=0.084, eh=0.10)
PRIOR_MEAN = dict(lam=30, psi1=0.03, psi2=0.5, phis=0.08, kap=0.04, gam1=5, gam2=0.5, vsh=0.5,
                  es=0.05, ee=0.2, eh=0.1)
rows, sel = [], []
for f in sorted(glob.glob("mc9/estmc_out_[0-9]*.mat")):
    seed = int(re.findall(r"_(\d+)\.mat", f)[0])
    fnc = f"mc9/estmc_out_nc_{seed}.mat"
    try:
        a = sio.loadmat(f)
        b = sio.loadmat(fnc)
    except Exception:
        continue
    names = [str(np.squeeze(n)) for n in np.squeeze(a["names"])]
    mode, sd = np.squeeze(a["mode_"]), np.squeeze(a["sd_"])
    for n, m, s in zip(names, mode, sd):
        rows.append(dict(seed=seed, par=n, mode=m, sd=s))
    sel.append(dict(seed=seed, ml_c=float(np.squeeze(a["ml"])), ml_nc=float(np.squeeze(b["ml"]))))
d = pd.DataFrame(rows)
s = pd.DataFrame(sel)
s["logBF"] = s.ml_c - s.ml_nc
out = []
for p, g in d.groupby("par"):
    t = TRUE[p]
    ok = np.isfinite(g["sd"]) & (g["sd"] > 0)
    cov = np.mean((np.abs(g["mode"][ok] - t) <= 1.645 * g["sd"][ok]))
    out.append(dict(par=p, true=t, prior_mean=PRIOR_MEAN[p], mean_mode=g["mode"].mean(),
                    bias=g["mode"].mean() - t, rmse=np.sqrt(((g["mode"] - t) ** 2).mean()),
                    coverage90=cov, n=len(g)))
o = pd.DataFrame(out).set_index("par").loc[list(TRUE)]
o.to_csv("mc_summary.csv")
s.to_csv("mc_selection.csv", index=False)
print(o.round(4).to_string())
print("replications:", len(s), " share selecting crypto model:", (s.logBF > 0).mean().round(3),
      " median log BF:", s.logBF.median().round(2))
