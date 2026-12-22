"""Writes the estimation subsection of Section 6 from the posterior results."""
import numpy as np
import pandas as pd

d = pd.read_csv("posterior_diagnostics.csv").set_index("param")
cf = pd.read_csv("cf_draws.csv").dropna()
hd = pd.read_csv("hd_real.csv")
meta = eval(open("estimation_meta.txt").read())


def g(p, k="post_mean"):
    return d.loc[p, k]


def iv(p, dig=2):
    return f"[{d.loc[p, 'hpd_lo']:.{dig}f}, {d.loc[p, 'hpd_hi']:.{dig}f}]"


lk = cf["leak"]
lo, hi = np.percentile(lk, [5, 95])
le = cf["leak_early"]
om = 100 * cf["om_base"]

# historical decomposition: contributions to value added in 2022-2026
h = hd[(hd["var"] == "gdp") & (hd.quarter >= "2022Q1")]
avg = h.groupby("group").contribution.mean()

T = {}
T["phis"] = f"{g('phis'):.3f}"
T["phis_iv"] = iv("phis", 3)
T["lam"] = f"{g('lam'):.1f}"
T["lam_iv"] = iv("lam", 1)
T["vsh"] = f"{g('vsh'):.2f}"
T["vsh_iv"] = iv("vsh")
T["hsh"] = f"{g('hsh'):.2f}"
T["hsh_iv"] = iv("hsh")
T["gam1"] = f"{g('gam1'):.1f}"
T["gam2"] = f"{g('gam2'):.2f}"
T["psi2"] = f"{g('psi2'):.2f}"
T["psi2_iv"] = iv("psi2")
T["ee"] = f"{g('ee'):.3f}"
T["rhoe"] = f"{g('rhoe'):.3f}"
T["rhat_max"] = f"{d.rhat.max():.2f}"
T["rhat_arg"] = d.rhat.idxmax()
T["n_rhat_ok"] = int((d.rhat < 1.1).sum())
T["n_par"] = len(d)
T["ess_min"] = f"{d.ess.min():,.0f}"
T["ess_med"] = f"{d.ess.median():,.0f}"
T["leak_med"] = f"{lk.median():.1f}"
T["leak_lo"] = f"{lo:.1f}"
T["leak_hi"] = f"{hi:.1f}"
T["leak_e_med"] = f"{le.median():.1f}"
T["om_med"] = f"{om.median():.0f}"
T["om_lo"], T["om_hi"] = [f"{x:.0f}" for x in np.percentile(om, [5, 95])]
T["ndraws"] = len(cf)
T.update(meta)
for k, v in avg.items():
    T["hd_" + k.split()[0].strip(",").lower()] = f"{v:.2f}"
open("estimation_numbers.txt", "w").write(repr(T))
print(T)
