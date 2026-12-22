"""Results by posterior region (Online Appendix): chains 1 and 4 (smaller crypto share)
and chains 2 and 3 (larger share), 200 draws each (every other of the 250 per chain),
with Monte Carlo standard errors from batch means within chains (allows for autocorrelation),
and the pooled median reweighted by the bridge-sampling masses of each partition."""
import numpy as np, pandas as pd
d = pd.read_csv("/home/claude/dsge/cf_draws_v11.csv")
idx = pd.read_csv("/home/claude/dsge/posterior_draws_sub_index.csv")
pdr = pd.read_csv("/home/claude/dsge/posterior_draws_sub.csv")
d["chain"] = idx["chain"].values; d["lam"] = pdr["lam"].values; d["vsh"] = pdr["vsh"].values
d["region"] = np.where(d.chain.isin([1, 4]), "L", "H")
d["early_gap"] = d.leak - d.leak_early
d["om_pct"] = 100*d.om_base; d["omx_pct"] = 100*d.omx_base; d["fin_pct"] = 100*d.fin_vol_share
def mcse_median(x, chains, B=5):
    # batch-means MCSE of the median: split each chain into B consecutive batches
    meds = []
    for c in np.unique(chains):
        xc = x[chains == c]; xc = xc[np.isfinite(xc)]
        for b in np.array_split(xc, B): meds.append(np.median(b))
    meds = np.array(meds); return np.std(meds, ddof=1)/np.sqrt(len(meds))
rows = []
for var, lab in [("om_pct", "Crypto share of import payments, avg. 2022-26 (%)"), ("omx_pct", "Crypto share of export receipts, avg. 2022-26 (%)"),
                 ("leak", "GDP loss avoided (%)"), ("leak_imp", "Import loss avoided (%)"), ("leak_early", "GDP loss avoided, enforcement in 2022 (%)"),
                 ("early_gap", "Reduction from enforcement in 2022 (pp)"), ("leak_fin", "GDP loss avoided, financial demand only (%)"),
                 ("fin_pct", "Households' share of volume, avg. 2022-26 (%)")]:
    r = {"variable": lab}
    for reg in ("L", "H"):
        s = d[d.region == reg]; x = s[var].values
        q = np.nanpercentile(x, [5, 50, 95])
        r[f"{reg}_median"] = q[1]; r[f"{reg}_p5"] = q[0]; r[f"{reg}_p95"] = q[2]; r[f"{reg}_mcse"] = mcse_median(x, s.chain.values)
    rows.append(r)
t = pd.DataFrame(rows); print(t.round(2).to_string()); t.to_csv("/home/claude/dsge/region_table.csv", index=False)
print("draws per region:", d.region.value_counts().to_dict(), "failed:", d.leak.isna().sum())
# reweighting by bridge masses
m = pd.read_csv("/home/claude/bridge2/region_masses.csv")
def wmed(x, w):
    o = np.argsort(x); x, w = x[o], w[o]; c = np.cumsum(w)/w.sum(); return x[np.searchsorted(c, 0.5)]
out = []
for _, r in m.iterrows():
    p = r.partition
    if p.startswith("lambda"):
        c = float(p.split("<")[1]); inL = d.lam < c
    elif p.startswith("chains"):
        inL = d.region == "L"
    else:
        continue
    fl = inL.mean(); w = np.where(inL, r.mass_first/fl, (1-r.mass_first)/(1-fl))
    ok = d.leak.notna()
    out.append(dict(partition=p, mass_first=r.mass_first, share_draws=fl, median_leak=wmed(d.leak[ok].values, w[ok])))
o = pd.DataFrame(out); print(o.round(3).to_string()); o.to_csv("/home/claude/dsge/reweighted_leak.csv", index=False)
print("unweighted median leak (subset):", round(d.leak.median(), 2))
