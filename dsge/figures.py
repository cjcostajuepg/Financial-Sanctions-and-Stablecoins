"""Paper figures from the Dynare IRFs (irfs.csv)."""
import csv
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"

plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK,
})

d = defaultdict(lambda: [0.0] * 20)
ss = {}
with open("irfs.csv") as f:
    for r in csv.DictReader(f):
        k = (r["economy"], r["shock"], r["var"])
        d[k][int(r["h"])] = float(r["irf"])
        ss[k] = float(r["ss"])


def series(econ, shock, var):
    x, s = d[(econ, shock, var)], ss[(econ, shock, var)]
    if s == 0:
        return [0.0 for v in x]
    if var in ("C", "Y", "gdp", "M", "q", "Qc", "V"):
        return [100 * v / s for v in x]          # % deviation
    if var in ("Pi",):
        return [400 * v for v in x]               # annualized pp
    return [100 * v for v in x]                    # pp (rates, shares)


def style(ax, title, unit):
    ax.set_title(title, loc="left")
    ax.axhline(0, color=INK2, lw=0.6)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_xlim(0, 19)
    ax.set_xticks([0, 4, 8, 12, 16])
    ax.set_ylabel(unit, fontsize=8)


# ---- Figure 1: sanction shock, with vs without crypto ----
panels = [("gdp", "Value added", "% dev."), ("M", "Imported input", "% dev."),
          ("q", "Real exchange rate", "% dev."), ("Pi", "Inflation", "pp, annualized"),
          ("p", "Crypto premium", "pp"), ("om", "Crypto share of payments", "pp")]
fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.4))
h = list(range(20))
for ax, (v, t, u) in zip(axes.flat, panels):
    ax.plot(h, series("crypto", "es", v), color=BLUE, lw=2, label="With crypto rail")
    if v not in ("p", "om"):
        ax.plot(h, series("nocrypto", "es", v), color=ORANGE, lw=2, ls=(0, (4, 2)),
                label="No-crypto economy")
    style(ax, t, u)
for ax in axes[1]:
    ax.set_xlabel("Quarters", fontsize=8)
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=8.5,
           bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("fig_sanction_shock.pdf", bbox_inches="tight")
fig.savefig("fig_sanction_shock.png", dpi=110, bbox_inches="tight")

# ---- Figure 2: sign signatures (Proposition 3 and financial demand) ----
shocks = [("es", "Sanction"), ("ee", "Enforcement"), ("el", "Legalization"), ("ev", "Volatility"),
          ("eh", "Financial demand")]
cols = [("p", "Premium", "pp"), ("om", "Crypto share", "pp"),
        ("V", "Total crypto volume", "% dev."), ("M", "Imported input", "% dev.")]
fig, axes = plt.subplots(5, 4, figsize=(7.4, 8.6))
for i, (sk, sn) in enumerate(shocks):
    for j, (v, t, u) in enumerate(cols):
        ax = axes[i, j]
        ax.plot(h, series("crypto", sk, v), color=BLUE, lw=1.8)
        style(ax, t if i == 0 else "", u)
        ax.title.set_fontsize(8.5)
        if j == 0:
            ax.set_ylabel(f"{sn}\n{u}", fontsize=8)
        if i == 4:
            ax.set_xlabel("Quarters", fontsize=8)
fig.tight_layout()
fig.savefig("fig_signatures.pdf", bbox_inches="tight")
fig.savefig("fig_signatures.png", dpi=110, bbox_inches="tight")
print("ok")
