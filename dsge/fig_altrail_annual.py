"""Figure: annual averages from the paired M4 simulations (160 draws): output gain under
sanctions (panel A) and attenuation of sanction-induced losses (panel B)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
q = pd.read_csv("/home/claude/cfalt2/base/cfq.csv"); q["year"] = 2022 + (q.t - 1)//4
y = q.groupby(["draw", "year"])[["lev_gain", "att_log"]].mean().reset_index()
C, INK, MUTE = "#257de0", "#191919", "#666666"
plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.edgecolor": MUTE, "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE})
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for a, (v, title, ylab) in zip(ax, [("lev_gain", "A. Output gain under sanctions", "Percent"), ("att_log", "B. Attenuation of output losses", "Percentage points")]):
    s = y.groupby("year")[v].quantile([0.05, 0.5, 0.95]).unstack(); yr = s.index.values
    a.axhline(0, color=MUTE, lw=0.8)
    a.vlines(yr, s[0.05], s[0.95], color=C, lw=2)
    a.plot(yr, s[0.5], "o", color=C, ms=7, mec="white", mew=1.5, zorder=3)
    a.set_title(title, loc="left", fontsize=10, color=INK); a.set_ylabel(ylab)
    a.set_xticks(yr); a.grid(axis="y", color="#e6e6e6", lw=0.6); a.set_axisbelow(True)
    for sp in ("top", "right"): a.spines[sp].set_visible(False)
    print(v, s.round(3).to_dict("index"))
fig.tight_layout()
fig.savefig("/home/claude/newpaper/figs/fig_altrail_annual.pdf"); fig.savefig("/home/claude/dsge/fig_altrail_annual.png", dpi=150)
