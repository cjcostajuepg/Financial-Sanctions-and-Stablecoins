"""Marginal likelihoods under alternative priors by reweighting posterior draws.

Z' = Z * E_post[p'(theta)/p(theta)], where p is the baseline prior and p' changes the
priors of lambda, phi, kappa, v_h and hbar/M as in the prior-sensitivity check.
"""
import re
import numpy as np
import pandas as pd
import scipy.stats as st
from scipy.special import logsumexp


def names(model, obs=2):
    txt = open("/home/claude/dsge/est_body.inc").read()
    blk = txt[txt.index("estimated_params;"):txt.index("end;", txt.index("estimated_params;"))]
    out, keep = [], [True]
    for l in blk.splitlines():
        t = l.strip()
        if t.startswith("@#if"):
            m = re.match(r"@#if (\w+) (==|>=|<) (\d+)", t)
            if m:
                v = {"MODEL": model, "OBS": obs}[m.group(1)]
                op, k = m.group(2), int(m.group(3))
                keep.append({"==": v == k, ">=": v >= k, "<": v < k}[op])
            else:
                keep.append(not t.startswith("@#ifdef"))   # REPAR off
            continue
        if t.startswith("@#else"):
            keep[-1] = not keep[-1]
            continue
        if t.startswith("@#endif"):
            keep.pop()
            continue
        if not all(keep) or not t or t.startswith("//") or t.startswith("estimated_params"):
            continue
        m = re.match(r"(stderr\s+)?(\w+)\s*,\s*(\w+)\s*,\s*([\d.]+)\s*,\s*([\w.]+)", t)
        if m:
            out.append((m.group(2), bool(m.group(1)), m.group(3), float(m.group(4)), m.group(5)))
    sh = [o for o in out if o[1]]
    pa = [o for o in out if not o[1]]
    return sh + pa


def logpdf(kind, mean, sd, x):
    if kind == "gamma_pdf":
        k = (mean / sd) ** 2
        return st.gamma.logpdf(x, a=k, scale=sd ** 2 / mean)
    if kind == "beta_pdf":
        c = mean * (1 - mean) / sd ** 2 - 1
        return st.beta.logpdf(x, mean * c, (1 - mean) * c)
    raise ValueError(kind)


ALT = {"lam": ("gamma_pdf", 50, 20), "phis": ("gamma_pdf", 0.15, 0.075), "kap": ("gamma_pdf", 0.06, 0.03),
       "vsh": ("beta_pdf", 0.3, 0.15), "hsh": ("gamma_pdf", 0.25, 0.25)}
base = pd.read_csv("/home/claude/bridge/bridge_results.csv").set_index("target")
rows = []
for model in (0, 1, 2):
    nm = names(model)
    post = pd.read_csv(f"/home/claude/bridge/m{model}_o2_post.csv").drop(columns="lp").values
    assert post.shape[1] == len(nm), (model, post.shape, len(nm))
    lw = np.zeros(len(post))
    for j, (n, isstd, kind, m, s) in enumerate(nm):
        if n in ALT:
            k2, m2, s2 = ALT[n]
            lw += logpdf(k2, m2, s2, post[:, j]) - logpdf(kind, m, float(s), post[:, j])
    adj = logsumexp(lw) - np.log(len(lw))
    ess = np.exp(2 * logsumexp(lw) - logsumexp(2 * lw))
    rows.append(dict(model=f"M{model}", log_ml_base=base.loc[f"m{model}_o2", "log_ml"],
                     log_ml_alt=base.loc[f"m{model}_o2", "log_ml"] + adj, ess_weights=ess))
d = pd.DataFrame(rows)
d.to_csv("/home/claude/bridge/prior_reweight.csv", index=False)
print(d.round(2).to_string())
