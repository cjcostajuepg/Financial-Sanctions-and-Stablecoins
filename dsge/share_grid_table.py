"""Table: sensitivity of the counterfactuals to the scale of crypto settlement."""
import pandas as pd

GRID = [("1", "0.5"), ("5", "2.5"), ("10", "5"), ("20", "10"), ("30", "15"), ("50", "25"),
        ("20", "0.5"), ("20", "25"), ("1", "10"), ("50", "10")]
rows = []
for m, x in GRID:
    tag = f"_m{m}_x{x}"
    p = pd.read_csv(f"pf_paths{tag}.csv")
    w = pd.read_csv(f"welfare{tag}.csv").set_index("scenario")["ce_loss"]
    p = p[(p.t >= 1) & (p.t <= 20)]

    def avg(sc, v, pct=True):
        d = p[(p.scenario == sc) & (p["var"] == v)]
        return (100 * (d.value / d.ss0 - 1)).mean() if pct else 100 * d.value.mean()
    r = dict(m=m, x=x)
    for v in ["gdp", "C", "M"]:
        b, n = avg("Baseline", v), avg("No crypto", v)
        r[v + "_b"], r[v + "_n"], r[v + "_gain"] = b, n, b - n
    r["om"] = avg("Baseline", "om", pct=False)
    r["omx"] = avg("Baseline", "omx", pct=False)
    r["leak"] = 100 * (1 - r["gdp_b"] / r["gdp_n"])
    r["leak_M"] = 100 * (1 - r["M_b"] / r["M_n"])
    r["W_b"], r["W_n"] = w["Baseline"], w["No crypto"]
    rows.append(r)
d = pd.DataFrame(rows)
d.to_csv("share_grid.csv", index=False)
print(d.round(3).to_string())
lines = []
for _, r in d.iterrows():
    lines.append(f"{r.m} & {r.x} & {r.om:.1f} & {r.omx:.1f} & ${r.gdp_b:.2f}$ & {r.gdp_gain:.2f} & {r.C_gain:.2f} & "
                 f"{r.M_gain:.2f} & {r.W_n - r.W_b:.3f} & {r.leak:.1f} \\\\")
open("tab_share_grid.tex", "w").write("\n".join(lines) + "\n")
