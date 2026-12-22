"""posterior_diagnostics_jac.csv: posterior statistics from the four reparametrized chains
with the Jacobian-corrected prior (the baseline posterior from v11). kap is computed from omt."""
import numpy as np, pandas as pd, scipy.io as sio
from mcmc_diagnostics import hpd
from jac_summary import rhat_ess
old = pd.read_csv("posterior_diagnostics.csv").set_index("param")
C = [sio.loadmat(f"/home/claude/jacmh/jac_chain{c}.mat") for c in (1, 2, 3, 4)]
names = [str(n[0]) for n in C[0]["names"].ravel()]
X = [c["X"][len(c["X"])//2:] for c in C]
def kap(x):
    o = x[:, names.index("omt")]; l = x[:, names.index("lam")]; ph = x[:, names.index("phis")]
    return 0.01 + ph*0.8 + np.log((1-o)/o)/l - (0.03 + 0.5*0.05 + 0.03*1.0)
rows = []
for p in old.index:
    xs = [kap(x) if p == "kap" else x[:, names.index(p)] for x in X]
    al = np.concatenate(xs); lo, hi = hpd(al); rh, ess = rhat_ess(xs)
    r = old.loc[p]; rows.append(dict(param=p, prior=r.prior, prior_mean=r.prior_mean, prior_sd=r.prior_sd, post_mean=al.mean(), hpd_lo=lo, hpd_hi=hi, rhat=rh, ess=ess))
xs = [x[:, names.index("omt")] for x in X]; al = np.concatenate(xs); lo, hi = hpd(al); rh, ess = rhat_ess(xs)
rows.append(dict(param="omt", prior="implied", prior_mean=np.nan, prior_sd=np.nan, post_mean=al.mean(), hpd_lo=lo, hpd_hi=hi, rhat=rh, ess=ess))
d = pd.DataFrame(rows); d.to_csv("posterior_diagnostics_jac.csv", index=False)
print(d[d.param.isin(["lam", "phis", "kap", "omt", "vsh", "psi1"])].round(3).to_string()); print("max rhat", d.rhat.max().round(3), "min ess", d.ess.min().round(0))
