"""Historical decomposition at the posterior mean (Section 6), from hd_real.mat."""
import numpy as np
import pandas as pd
import scipy.io as sio
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK})
# categorical palette, fixed order
GROUPS = [("Sanctions", ["es"], "#257de0"),
          ("Enforcement, legal, volatility", ["ee", "el", "ev"], "#f47230"),
          ("Capital controls, financial demand", ["ecc", "eh"], "#00b894"),
          ("Oil price", ["ep"], "#f2a600"),
          ("Foreign demand, risk premium", ["ey", "erp"], "#ee7fac"),
          ("Domestic (TFP, monetary)", ["ea", "em"], "#008a17")]


def cellnames(x):
    return [str(np.squeeze(v)) for v in np.squeeze(x)]


def main():
    m = sio.loadmat("hd_real.mat")
    hd = m["hd"]                                  # endo x (exo + 2) x T
    exo, endo = cellnames(m["hd_exo"]), cellnames(m["hd_endo"])
    ss = np.squeeze(m["hd_ss"])
    T = hd.shape[2]
    q = pd.period_range("2014Q2", periods=T, freq="Q").to_timestamp()
    rows = []
    fig, axes = plt.subplots(4, 1, figsize=(7.2, 10.5), sharex=True)
    for ax, var, scale, ttl, unit in [
            (axes[0], "gdp", "pct", "Value added", "% of steady state"),
            (axes[1], "M", "pct", "Imported input", "% of steady state"),
            (axes[2], "p", "pp", "Crypto premium", "pp"),
            (axes[3], "V", "pct", "Total crypto volume", "% of steady state")]:
        i = endo.index(var)
        f = (100 / ss[i]) if scale == "pct" else 100
        pos = np.zeros(T)
        neg = np.zeros(T)
        for name, shocks, col in GROUPS:
            c = sum(hd[i, exo.index(s), :] for s in shocks if s in exo) * f
            ax.bar(q, np.where(c > 0, c, 0), bottom=pos, width=70, color=col, label=name)
            ax.bar(q, np.where(c < 0, c, 0), bottom=neg, width=70, color=col)
            pos += np.where(c > 0, c, 0)
            neg += np.where(c < 0, c, 0)
            for t in range(T):
                rows.append(dict(var=var, quarter=str(q[t].to_period("Q")), group=name, contribution=c[t]))
        other = (hd[i, -2, :] + sum(hd[i, exo.index(s), :] for s in exo if s.startswith("me_"))) * f
        ax.bar(q, np.where(other > 0, other, 0), bottom=pos, width=70, color="#c8c8c8", label="Initial conditions")
        ax.bar(q, np.where(other < 0, other, 0), bottom=neg, width=70, color="#c8c8c8")
        total = hd[i, -1, :] * f
        for t in range(T):
            rows.append(dict(var=var, quarter=str(q[t].to_period("Q")), group="Initial values", contribution=other[t]))
            rows.append(dict(var=var, quarter=str(q[t].to_period("Q")), group="Total (smoothed)", contribution=total[t]))
        ax.plot(q, total, color=INK, lw=1.4, label="Smoothed total")
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_title(ttl, loc="left")
        ax.set_ylabel(unit, fontsize=8)
        ax.grid(axis="y", color=GRID, lw=0.6)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig("fig_hd.pdf", bbox_inches="tight")
    fig.savefig("fig_hd.png", dpi=110, bbox_inches="tight")
    pd.DataFrame(rows).to_csv("hd_real.csv", index=False)
    print("ok")


if __name__ == "__main__":
    main()
