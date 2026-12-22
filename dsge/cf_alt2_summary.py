"""Ajustes 1-3: summaries of the paired counterfactuals of M4 by chain and pooled, with
Monte Carlo standard errors of the medians (batch means within chains) and between-chain spread."""
import sys, numpy as np, pandas as pd
f = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/cfalt2/base/cf.csv"
d = pd.read_csv(f).dropna()
V = [("omc_C", 100, "Crypto share of import payments (%)"), ("oma_C", 100, "Alternative share, with crypto rail (%)"),
     ("oma_N", 100, "Alternative share, without crypto rail (%)"), ("frac_alt", 100, "Reallocation to the alternative (%)"),
     ("frac_bank", 100, "Reallocation to the banking rail (%)"), ("frac_alt_logit", 100, "Mechanical logit fraction, omega_a/(1-omega_c) (%)"),
     ("frac_alt_val", 100, "Reallocation to the alternative, values (%)"), ("loss11", 1, "GDP loss with crypto rail (%)"),
     ("loss01", 1, "GDP loss without crypto rail (%)"), ("avoided_pp", 1, "Loss avoided (pp)"), ("att_log", 1, "Attenuation, difference-in-differences of log GDP (pp)"),
     ("lev_gain", 1, "Level gain under sanctions, 100 ln(Y11/Y01)")]
def mcse(x, ch):
    meds = [np.median(b) for c in np.unique(ch) for b in np.array_split(x[ch == c], 4)]
    return np.std(meds, ddof=1)/np.sqrt(len(meds))
rows = []
for v, s, lab in V:
    x = d[v].values*s; ch = d.chain.values
    r = dict(variable=lab, median=np.median(x), p5=np.percentile(x, 5), p95=np.percentile(x, 95), mcse=mcse(x, ch))
    for c in sorted(np.unique(ch)): r[f"chain{c}"] = np.median(x[ch == c])
    rows.append(r)
t = pd.DataFrame(rows); print(t.round(3).to_string())
print("n =", len(d), "| P(reallocation to alternative > 50%) =", round((d.frac_alt > 0.5).mean(), 3),
      "| by chain", d.groupby("chain").frac_alt.apply(lambda x: round((x > 0.5).mean(), 3)).to_dict(),
      "| max |frac_alt + frac_bank - 1| =", np.abs(d.frac_alt + d.frac_bank - 1).max())
print("P(avoided > 0) =", round((d.avoided_pp > 0).mean(), 3), "| by chain", d.groupby("chain").avoided_pp.apply(lambda x: round((x > 0).mean(), 2)).to_dict())
t.to_csv(f.replace(".csv", "_summary.csv"), index=False)
