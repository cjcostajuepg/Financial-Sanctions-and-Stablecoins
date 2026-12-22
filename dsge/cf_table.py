"""Counterfactual table rows from pf_paths{tag}.csv and welfare{tag}.csv."""
import sys
import pandas as pd

tag = sys.argv[1] if len(sys.argv) > 1 else ""
p = pd.read_csv(f"pf_paths{tag}.csv")
w = pd.read_csv(f"welfare{tag}.csv").set_index("scenario")["ce_loss"]
LAB = {"Baseline": "Baseline", "No crypto": "No crypto", "Import rail only": "Import rail only",
       "Enforcement in 2022Q2": "Enforcement in 2022Q2", "No legalization": "No legalization",
       "Own stablecoin": "Own stablecoin", "Volatile asset (BTC-like)": "Volatile settlement asset",
       "No financial demand": "No financial demand", "No capital controls": "No capital controls"}


def avg(sc, v, pct=True, t0=1, t1=20):
    d = p[(p.scenario == sc) & (p["var"] == v) & (p.t >= t0) & (p.t <= t1)]
    return (100 * (d.value / d.ss0 - 1)).mean() if pct else 100 * d.value.mean()


def lr(sc):
    d = p[(p.scenario == sc) & (p["var"] == "gdp") & (p.t == 60)]
    return float(100 * (d.value / d.ss0 - 1).iloc[0])


gn = avg("No crypto", "gdp")
rows, out = [], []
for sc, lab in LAB.items():
    g, c, m, om = avg(sc, "gdp"), avg(sc, "C"), avg(sc, "M"), avg(sc, "om", pct=False)
    L = 100 * (1 - g / gn)
    rows.append(dict(scenario=sc, gdp=g, C=c, M=m, om=om, leak=L, lr=lr(sc), W=w[sc]))
    out.append(f"{lab} & ${g:.2f}$ & ${c:.2f}$ & ${m:.1f}$ & {om:.1f} & {L:.1f} & ${lr(sc):.2f}$ & ${-w[sc]:.2f}$ \\\\")
d = pd.DataFrame(rows)
print(d.round(3).to_string())
open(f"tab_cf{tag}.tex", "w").write("\n".join(out) + "\n")
