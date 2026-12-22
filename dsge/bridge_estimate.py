"""Bridge sampling step 2: iterative Meng-Wong estimator of log integrals of the kernel."""
import numpy as np
import pandas as pd
from scipy.stats import multivariate_normal
from scipy.special import logsumexp

B = "/home/claude/bridge/"


def bridge(lq1, lg1, lq2, lg2, iters=1000):
    n1, n2 = len(lq1), len(lq2)
    s1, s2 = n1 / (n1 + n2), n2 / (n1 + n2)
    l1, l2 = lq1 - lg1, lq2 - lg2
    c = np.median(l1)
    l1, l2 = l1 - c, l2 - c
    logr = 0.0
    for _ in range(iters):
        num = logsumexp(l2 - np.logaddexp(np.log(s1) + l2, np.log(s2) + logr)) - np.log(n2)
        den = logsumexp(-np.logaddexp(np.log(s1) + l1, np.log(s2) + logr)) - np.log(n1)
        new = num - den
        if abs(new - logr) < 1e-10:
            logr = new
            break
        logr = new
    return logr + c


rows = []
rng = np.random.default_rng(7)
for name in ["m0_o2", "m1_o2", "m2_o2", "m2_regionL", "m2_regionH"]:
    post = pd.read_csv(B + f"{name}_post.csv")
    x1, lq1 = post.drop(columns="lp").values, post.lp.values
    x2 = pd.read_csv(B + f"{name}_prop.csv", header=None).values
    lq2 = pd.read_csv(B + f"{name}_kern.csv", header=None).values.ravel()
    nz = np.load(B + f"{name}_normal.npz")
    g = multivariate_normal(nz["mu"], nz["S"], allow_singular=True)
    lg1, lg2 = g.logpdf(x1), g.logpdf(x2)
    est = bridge(lq1, lg1, lq2, lg2)
    boots = []
    for _ in range(100):
        i1 = rng.integers(0, len(lq1), len(lq1))
        i2 = rng.integers(0, len(lq2), len(lq2))
        boots.append(bridge(lq1[i1], lg1[i1], lq2[i2], lg2[i2], iters=300))
    rows.append(dict(target=name, log_ml=est, se=np.std(boots), share_prop_valid=np.mean(lq2 > -1e9)))
d = pd.DataFrame(rows)
d.to_csv(B + "bridge_results.csv", index=False)
print(d.round(3).to_string())
L, H = d.set_index("target").loc[["m2_regionL", "m2_regionH"], "log_ml"]
print("region L posterior mass:", round(1 / (1 + np.exp(H - L)), 3))
