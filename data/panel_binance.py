"""Country panel from Binance fiat markets (Section 4.1, Design A/C with one treated unit).

For each currency: monthly BTC trading volume in USD and the BTC-implied premium of
the dollar over the official exchange rate. Russia (RUB) is treated from 2022M3.
Estimators: synthetic control with placebo-in-space inference, and a two-way fixed
effects event study of Russia against the donor pool.
"""
import glob
import os
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
RES = os.path.join(HERE, "results")
CLEAN = os.path.join(HERE, "clean")
KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume",
         "trades", "taker_base", "taker_quote", "ignore"]
FX = {"RUB": "RU", "TRY": "TR", "BRL": "BR", "ZAR": "ZA", "EUR": "EZ", "GBP": "GB", "AUD": "AU", "BIDR": "ID"}
PAIRS = {"RUB": "BTCRUB", "TRY": "BTCTRY", "BRL": "BTCBRL", "ZAR": "BTCZAR", "EUR": "BTCEUR",
         "GBP": "BTCGBP", "AUD": "BTCAUD", "BIDR": "BTCBIDR", "NGN": "BTCNGN"}
T0, T1, TREAT = pd.Period("2020-11", "M"), pd.Period("2023-06", "M"), pd.Period("2022-03", "M")


def klines(pair):
    frames = []
    for z in sorted(glob.glob(f"{RAW}/binance/{pair}/*.zip")):
        with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as f:
            frames.append(pd.read_csv(f, header=None, names=KCOLS))
    df = pd.concat(frames)
    t = df["open_time"].astype("int64")
    t = np.where(t > 1e14, t // 1000, t)
    df["date"] = pd.to_datetime(t, unit="ms").normalize()
    return df.set_index("date")[["close", "volume"]]


DAILY_FX = {"BRL": ("DEXBZUS", False), "ZAR": ("DEXSFUS", False), "EUR": ("DEXUSEU", True),
            "GBP": ("DEXUSUK", True), "AUD": ("DEXUSAL", True)}


def official_daily(cur, idx):
    """Official rate in currency units per USD, matched day by day (carried over non-business days)."""
    if cur == "RUB":
        d = pd.read_csv(f"{CLEAN}/russia_daily.csv", index_col=0, parse_dates=True)["usdrub_cbr"]
    else:
        sid, invert = DAILY_FX[cur]
        d = pd.read_csv(f"{RAW}/fred/{sid}.csv", parse_dates=[0], index_col=0, na_values=".").iloc[:, 0]
        d = 1 / d if invert else d
    return d.reindex(pd.date_range(d.index.min(), idx.max())).ffill().reindex(idx)


def build():
    usd = klines("BTCUSDT")["close"].rename("btcusd")
    rows = []
    for cur, pair in PAIRS.items():
        k = klines(pair).join(usd, how="inner")
        k["implied"] = k["close"] / k["btcusd"]
        k["vol_usd"] = k["volume"] * k["btcusd"]
        if cur in DAILY_FX or cur == "RUB":
            k["premium"] = 100 * (k["implied"] / official_daily(cur, k.index) - 1)
        g = k.groupby(k.index.to_period("M"))
        mm = pd.DataFrame({"implied": g["implied"].mean(), "vol_usd": g["vol_usd"].sum()})
        if "premium" in k:
            mm["premium"] = g["premium"].mean()
        mm["cur"] = cur
        rows.append(mm)
    p = pd.concat(rows).reset_index(names="month")
    p.to_csv(f"{CLEAN}/binance_fiat_panel.csv", index=False)
    return p


def synth(Y, treated, pre_mask):
    """Weights on donors (non-negative, sum to one) that best match the treated unit pre-treatment."""
    donors = [c for c in Y.columns if c != treated]
    X0, x1 = Y.loc[pre_mask, donors].values, Y.loc[pre_mask, treated].values
    n = len(donors)
    obj = lambda w: np.sum((x1 - X0 @ w) ** 2)
    r = minimize(obj, np.ones(n) / n, method="SLSQP", bounds=[(0, 1)] * n,
                 constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}])
    w = pd.Series(r.x, index=donors)
    gap = Y[treated] - Y[donors] @ w
    return w, gap


def sc_inference(Y, treated, pre_mask, post_mask):
    stats = {}
    for unit in Y.columns:
        w, gap = synth(Y, unit, pre_mask)
        rmspe_pre = np.sqrt(np.mean(gap[pre_mask] ** 2))
        rmspe_post = np.sqrt(np.mean(gap[post_mask] ** 2))
        stats[unit] = (rmspe_post / rmspe_pre if rmspe_pre > 0 else np.inf, gap[post_mask].mean())
    ratio = pd.Series({u: s[0] for u, s in stats.items()})
    p = (ratio >= ratio[treated]).mean()
    return p, ratio


def run(p):
    out = {}
    pr = p[(p.month >= T0) & (p.month <= T1)]
    pre = lambda idx: idx < TREAT
    # outcome 1: log volume, normalized by each currency's pre-treatment mean
    V = pr.pivot(index="month", columns="cur", values="vol_usd").dropna(axis=1)
    V = np.log(V)
    V = V - V[V.index < TREAT].mean()
    # outcome 2: premium (currencies with official rates)
    P = pr.pivot(index="month", columns="cur", values="premium").dropna(axis=1)
    for name, Y in [("log_volume", V), ("premium", P)]:
        pre_m = Y.index < TREAT
        post_m = (Y.index >= TREAT) & (Y.index <= pd.Period("2022-12", "M"))
        w, gap = synth(Y, "RUB", pre_m)
        pval, ratio = sc_inference(Y, "RUB", pre_m, post_m)
        out[name] = dict(weights=w.round(3).to_dict(), effect_2022=float(gap[post_m].mean()),
                         effect_2023h1=float(gap[(Y.index > pd.Period("2022-12", "M"))].mean()),
                         pre_rmspe=float(np.sqrt(np.mean(gap[pre_m] ** 2))), p_value=float(pval),
                         n_units=int(Y.shape[1]))
        gap.rename("gap").to_frame().assign(rub=Y["RUB"], synthetic=Y["RUB"] - gap).to_csv(
            f"{RES}/synth_{name}.csv")
    return out


if __name__ == "__main__":
    p = build()
    print(p.groupby("cur").agg(first=("month", "min"), last=("month", "max"),
                               prem_mean=("premium", "mean")).round(2))
    res = run(p)
    import json
    json.dump(res, open(f"{RES}/synth_results.json", "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))
