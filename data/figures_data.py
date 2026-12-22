"""Figures for Section 4: daily crypto data around events; synthetic control of the premium."""
import os

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "paper", "figures")
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK})


def mark(ax, dates, labels, has=None):
    ymax = ax.get_ylim()[1]
    has = has or ["center"] * len(dates)
    for d, lab, ha in zip(dates, labels, has):
        ax.axvline(pd.Timestamp(d), color=INK2, lw=0.6, ls=":")
        ax.text(pd.Timestamp(d), ymax, lab, fontsize=7, color=INK2, ha=ha, va="bottom")


def fig_events():
    d = pd.read_csv(os.path.join(HERE, "clean", "russia_daily.csv"), index_col=0, parse_dates=True)
    d = d.loc["2021-12-01":"2022-11-30"]
    vol = (d["usdtrub_vol_usd"].fillna(0) + d["btcrub_vol_usd"].fillna(0)) / 1e6
    a = pd.read_csv(os.path.join(HERE, "raw", "tron", "a7a5_daily_transfers.csv"), parse_dates=["date"]).set_index("date")
    a = a["transfers"].loc["2025-03-01":].rolling(7).mean()
    fig, axes = plt.subplots(3, 1, figsize=(7.2, 7.0))
    ev = ["2022-02-24", "2022-03-02", "2022-04-05", "2022-10-06"]
    lab = ["S1", "S2", "E1-E2", "E3"]
    axes[0].plot(d.index, d["prem_usdt"].rolling(3, center=True).mean(), color=BLUE, lw=1.6)
    axes[0].axhline(0, color=INK2, lw=0.6)
    axes[0].set_title("USDT/RUB premium over the official rate, 3-day average", loc="left")
    axes[0].set_ylabel("%", fontsize=8)
    axes[1].plot(vol.index, vol.rolling(3, center=True).mean(), color=BLUE, lw=1.6)
    axes[1].set_title("Ruble crypto volume on Binance (USDT/RUB + BTC/RUB), 3-day average", loc="left")
    axes[1].set_ylabel("USD million per day", fontsize=8)
    for ax in axes[:2]:
        ax.grid(axis="y", color=GRID, lw=0.6)
        mark(ax, ev, lab, ["right", "left", "center", "center"])
    axes[2].plot(a.index, a, color=BLUE, lw=1.6)
    axes[2].set_title("A7A5 transfers on Tron, 7-day average", loc="left")
    axes[2].set_ylabel("transfers per day", fontsize=8)
    axes[2].grid(axis="y", color=GRID, lw=0.6)
    mark(axes[2], ["2025-08-14", "2025-10-23", "2026-04-04", "2026-07-01"], ["E4", "E5", "E6", "L"])
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_events_daily.pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(HERE, "results", "fig_events_daily.png"), dpi=110, bbox_inches="tight")


def fig_synth():
    s = pd.read_csv(os.path.join(HERE, "results", "synth_premium.csv"))
    s["month"] = pd.PeriodIndex(s["month"], freq="M").to_timestamp()
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.plot(s["month"], s["rub"], color=BLUE, lw=2, label="Russia (RUB)")
    ax.plot(s["month"], s["synthetic"], color=ORANGE, lw=2, ls=(0, (4, 2)), label="Synthetic control")
    ax.axvline(pd.Timestamp("2022-03-01"), color=INK2, lw=0.6, ls=":")
    ax.axhline(0, color=INK2, lw=0.6)
    ax.set_title("BTC-implied premium of the dollar over the official rate", loc="left")
    ax.set_ylabel("%, monthly mean", fontsize=8)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_synth_premium.pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(HERE, "results", "fig_synth_premium.png"), dpi=110, bbox_inches="tight")


def fig_a7a5():
    """Monthly A7A5 settlement value on Tron and its ratio to Russian imports."""
    v = pd.read_csv(os.path.join(HERE, "raw", "tron", "a7a5_daily_values.csv"), parse_dates=["date"]).set_index("date").sort_index()
    mv = v["value_excl_mintburn_rub"].resample("MS").sum() / 1e9
    mv = mv.loc[:"2026-11-30"]
    m = pd.read_csv(os.path.join(HERE, "clean", "russia_monthly.csv"), index_col=0)
    m.index = pd.PeriodIndex(m.index, freq="M").to_timestamp()
    imp = (m["imports_usd"] * m["usdrub"] / 1e9).replace(0, np.nan)
    ratio = (100 * mv / imp.reindex(mv.index)).dropna()
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True)
    axes[0].bar(mv.index, mv.values, width=24, color=BLUE)
    axes[0].set_title("A7A5 transfers on Tron, excluding mints and burns", loc="left")
    axes[0].set_ylabel("RUB billion per month", fontsize=8)
    axes[1].plot(ratio.index, ratio.values, color=BLUE, lw=1.6, marker="o", ms=3)
    axes[1].set_title("Relative to Russian imports in rubles (upper bound on the settlement share)", loc="left")
    axes[1].set_ylabel("%", fontsize=8)
    for ax in axes:
        ax.grid(axis="y", color=GRID, lw=0.6)
    for d, lab in zip(["2025-08-14", "2025-10-23", "2026-04-04", "2026-07-01"], ["E4", "E5", "E6", "L"]):
        for ax in axes:
            ax.axvline(pd.Timestamp(d), color=INK2, lw=0.6, ls=":")
        axes[0].text(pd.Timestamp(d) + pd.Timedelta(days=4), 0.92 * axes[0].get_ylim()[1], lab, fontsize=7, color=INK2, ha="left", va="top")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_a7a5_value.pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(HERE, "results", "fig_a7a5_value.png"), dpi=110, bbox_inches="tight")
    print(pd.DataFrame({"value_bn": mv, "ratio_pct": ratio}).round(1).to_string())


if __name__ == "__main__":
    fig_events()
    fig_synth()
    fig_a7a5()
    print("ok")


def fig_event_paths():
    """Daily abnormal paths around the three grouped 2022 events."""
    p = pd.read_csv(os.path.join(HERE, "results", "event_paths.csv"))
    evs = p["event"].unique()
    cols = [BLUE, ORANGE, "#6b6b6b"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for ax, ser, ttl in zip(axes, ["Premium, USDT/RUB (pp)", "Log ruble crypto volume"],
                            ["Premium (pp)", "Log ruble crypto volume"]):
        for e, c in zip(evs, cols):
            d = p[(p.series == ser) & (p.event == e)]
            ax.plot(d["day"], d["value"].rolling(3, center=True, min_periods=1).mean(), color=c, lw=1.6, label=e)
        ax.axvline(0, color=INK2, lw=0.6, ls=":")
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_title(ttl, loc="left")
        ax.set_xlabel("days from event", fontsize=8)
        ax.grid(axis="y", color=GRID, lw=0.6)
    axes[0].legend(fontsize=7, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_event_paths.pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(HERE, "results", "fig_event_paths.png"), dpi=110, bbox_inches="tight")
