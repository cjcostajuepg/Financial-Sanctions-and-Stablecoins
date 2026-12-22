"""Figure 5: sanction-enforcement mix (long-run GDP over a grid of s and enforcement)."""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, AQUA = "#257de0", "#00b894"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
plt.rcParams["contour.negative_linestyle"] = "solid"
plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK,
})

g = {}
for r in csv.DictReader(open("mix_grid.csv")):
    g[(round(float(r["s"]), 2), round(float(r["enf"]), 2))] = float(r["gdp"])
S = sorted({k[0] for k in g})
E = sorted({k[1] for k in g})
base = g[(0.2, 0.02)]
Z = np.array([[100 * (g[(s, e)] / base - 1) for s in S] for e in E])

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
cs = a1.contour(S, [100 * e for e in E], Z, levels=[-9, -7, -5, -3, -1],
                colors=BLUE, linewidths=1.6, linestyles="solid")
a1.clabel(cs, fmt=lambda v: f"{v:.0f}%", fontsize=7.5, inline=True)
a1.set_title("Iso-loss curves, long-run value added", loc="left")
a1.set_xlabel("Sanction intensity s", fontsize=8)
a1.set_ylabel("Enforcement probability (%)", fontsize=8)
a1.grid(color=GRID, lw=0.6)


def dl_de(s, e):
    return (100 * (g[(s, round(e + 0.02, 2))] - g[(s, round(e - 0.02, 2))]) / base) / 4


Sm = [s for s in S if 0.2 < s < 1.6]
for e, col, ls, lab in [(0.04, BLUE, "-", "Enforcement 4%"), (0.10, AQUA, (0, (1, 1.5)), "Enforcement 10%")]:
    a2.plot(Sm, [-dl_de(s, e) for s in Sm], color=col, lw=2, ls=ls, label=lab)
a2.set_title("Marginal loss from enforcement", loc="left")
a2.set_xlabel("Sanction intensity s", fontsize=8)
a2.set_ylabel("pp of GDP per +1 pp enforcement", fontsize=8)
a2.grid(axis="y", color=GRID, lw=0.6)
a2.legend(frameon=False, fontsize=8, loc="upper left")
for ax in (a1, a2):
    ax.axvline(0.8, color=INK2, lw=0.6, ls=":")
fig.tight_layout()
fig.savefig("fig_mix.pdf", bbox_inches="tight")
fig.savefig("fig_mix.png", dpi=110, bbox_inches="tight")
print("ok")
