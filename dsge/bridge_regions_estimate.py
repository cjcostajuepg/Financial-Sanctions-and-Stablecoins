"""Stability of the region masses: restricted bridge-sampling integrals."""
import numpy as np, pandas as pd, glob, os
from scipy.stats import multivariate_normal
from bridge_estimate_lib import bridge
B = "/home/claude/bridge2/"; ILAM = 14
rows = []; rng = np.random.default_rng(8)
for f in sorted(glob.glob(B + "*_kern.csv")):
    name = os.path.basename(f)[:-9]
    post = pd.read_csv(B + f"{name}_post.csv"); x1, lq1 = post.drop(columns="lp").values, post.lp.values
    x2 = pd.read_csv(B + f"{name}_prop.csv", header=None).values
    lq2 = pd.read_csv(f, header=None).values.ravel().astype(float)
    side, c = open(B + f"{name}_region.txt").read().split(","); c = float(c)
    if side == "below": lq2[x2[:, ILAM] >= c] = -np.inf
    if side == "above": lq2[x2[:, ILAM] < c] = -np.inf
    lq2[lq2 < -1e9] = -np.inf
    nz = np.load(B + f"{name}_normal.npz"); g = multivariate_normal(nz["mu"], nz["S"], allow_singular=True)
    lg1, lg2 = g.logpdf(x1), g.logpdf(x2)
    est = bridge(lq1, lg1, lq2, lg2)
    boots = [bridge(lq1[i1], lg1[i1], lq2[i2], lg2[i2], iters=300) for i1, i2 in
             ((rng.integers(0, len(lq1), len(lq1)), rng.integers(0, len(lq2), len(lq2))) for _ in range(50))]
    rows.append(dict(target=name, log_z=est, se=np.std(boots)))
d = pd.DataFrame(rows).set_index("target"); print(d.round(3).to_string())
out = []
def mass(a, b, label):
    za, zb = d.loc[a, "log_z"], d.loc[b, "log_z"]
    out.append(dict(partition=label, mass_first=1 / (1 + np.exp(zb - za)), log_total=np.logaddexp(za, zb)))
for c in ("40.0", "42.5", "45.0"):
    if f"thr{c}_below" in d.index and f"thr{c}_above" in d.index: mass(f"thr{c}_below", f"thr{c}_above", f"lambda < {c}")
for s in (11, 12, 13):
    if f"seed{s}_L" in d.index and f"seed{s}_H" in d.index: mass(f"seed{s}_L", f"seed{s}_H", f"chains 1+4 vs 2+3, seed {s}")
if all(f"chain{k}" in d.index for k in (1, 2, 3, 4)):
    for a, b in ((1, 2), (1, 3), (4, 2), (4, 3)): mass(f"chain{a}", f"chain{b}", f"chain {a} vs chain {b}")
o = pd.DataFrame(out); print(o.round(3).to_string()); o.to_csv(B + "region_masses.csv", index=False); d.to_csv(B + "region_logz.csv")
