"""Counterfactual figures from pf_paths.csv and ss_grid.csv."""
import csv
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK,
})


def style(ax, title, unit):
    ax.set_title(title, loc="left")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_ylabel(unit, fontsize=8)


# ---- Figure 3: long-run cost of sanctions vs intensity ----
g = defaultdict(dict)
for r in csv.DictReader(open("ss_grid.csv")):
    g[r["economy"]][float(r["s"])] = r
s = sorted(g["Both rails"])
base = {e: float(g[e][0.2]["gdp"]) for e in g}
loss = {e: [100 * (float(g[e][x]["gdp"]) / base[e] - 1) for x in s] for e in g}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
a1.plot(s, loss["Both rails"], color=BLUE, lw=2, label="With crypto rails")
a1.plot(s, loss["No crypto"], color=ORANGE, lw=2, ls=(0, (4, 2)), label="No-crypto economy")
a1.axhline(0, color=INK2, lw=0.6)
style(a1, "Long-run value added", "% vs. s = 0.2")
a1.set_xlabel("Sanction intensity s", fontsize=8)
a1.legend(frameon=False, fontsize=8, loc="lower left")
a2.plot(s, [100 * float(g["Both rails"][x]["om"]) for x in s], color=BLUE, lw=2, label="Imports")
a2.plot(s, [100 * float(g["Both rails"][x]["omx"]) for x in s], color=AQUA, lw=2, ls=(0, (1, 1.5)), label="Exports")
style(a2, "Share of payments settled in crypto", "%")
a2.set_xlabel("Sanction intensity s", fontsize=8)
a2.legend(frameon=False, fontsize=8, loc="upper left")
for ax in (a1, a2):
    ax.axvline(0.8, color=INK2, lw=0.6, ls=":")
a2.text(0.81, a2.get_ylim()[1] * 0.92, "2022 regime", fontsize=7.5, color=INK2)
fig.tight_layout()
fig.savefig("fig_longrun.pdf", bbox_inches="tight")
fig.savefig("fig_longrun.png", dpi=110, bbox_inches="tight")

# ---- Figure 4: 2022-2026 paths under three scenarios ----
P = defaultdict(lambda: [0.0] * 61)
S0 = {}
for r in csv.DictReader(open("pf_paths.csv")):
    k = (r["scenario"], r["var"])
    P[k][int(r["t"])] = float(r["value"])
    S0[k] = float(r["ss0"])
T = 21  # 2021Q4 (initial steady state) to 2026Q4
x = list(range(T))
ticks = [1, 9, 17]
ticklab = ["2022Q1", "2024Q1", "2026Q1"]
scen = [("Baseline", BLUE, "-"), ("No crypto", ORANGE, (0, (4, 2))),
        ("Enforcement in 2022Q2", AQUA, (0, (1, 1.5)))]
panels = [("gdp", "Value added", "% vs. 2021Q4", lambda v, s0: 100 * (v / s0 - 1)),
          ("om", "Crypto share, imports", "%", lambda v, s0: 100 * v),
          ("p", "Crypto premium", "%", lambda v, s0: 100 * v)]
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9))
for ax, (v, t, u, f) in zip(axes, panels):
    for name, col, ls in scen:
        y = [f(P[(name, v)][i], S0[(name, v)]) for i in x]
        if v in ("om", "p") and name == "No crypto":
            continue
        ax.plot(x, y, color=col, lw=2, ls=ls, label=name)
    style(ax, t, u)
    ax.set_xticks(ticks)
    ax.set_xticklabels(ticklab)
    for ev in (12, 13):
        ax.axvline(ev, color=INK2, lw=0.6, ls=":")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8.5,
           bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig("fig_counterfactual_paths.pdf", bbox_inches="tight")
fig.savefig("fig_counterfactual_paths.png", dpi=110, bbox_inches="tight")
print("ok")
