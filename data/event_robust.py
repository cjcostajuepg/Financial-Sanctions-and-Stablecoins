"""Robustness of the 2022 daily event study (Section 5; referee comments).

1. Grouped events: the invasion and SWIFT exclusion (24 Feb, 2 Mar) form one
   sanction episode; the Garantex designation and the EU cap (5 and 8 Apr) one
   enforcement episode; the EU wallet ban (6 Oct) stays alone.
2. Post-event windows of 1, 3, 5, 7 and 14 days against a 21-day pre-window.
3. Placebo p-values (1 + #{|placebo| >= |effect|}) / (1 + N), so never zero, for
   all placebo days and for placebo days in the top quartile of pre-window
   volatility only.
4. Alternative premia: official rate of the next day (the Bank of Russia sets the
   rate for day t+1 on day t, after the Moscow session, closer in time to the
   Binance close at 24:00 UTC); bitcoin-implied premium; weekdays only.
5. Daily abnormal paths from -21 to +21 days for the figure.
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")

EVENTS = [("2022-02-24", "Sanctions (24 Feb + 2 Mar)", "Sanction"),
          ("2022-04-05", "Enforcement (5 + 8 Apr)", "Enforcement"),
          ("2022-10-06", "EU wallet ban (6 Oct)", "Enforcement")]
PRE = 21


def abnormal(s, d, post, pre=PRE):
    before = s.loc[d - pd.Timedelta(days=pre):d - pd.Timedelta(days=1)]
    after = s.loc[d:d + pd.Timedelta(days=post - 1)]
    if before.count() < pre * 0.5 or after.count() < max(1, post * 0.5):
        return np.nan
    return after.mean() - before.mean()


def placebo_set(s, post, high_vol=False, exclude=45):
    start, end = s.index.min() + pd.Timedelta(days=PRE), s.index.max() - pd.Timedelta(days=post)
    ev = [pd.Timestamp(e[0]) for e in EVENTS] + [pd.Timestamp("2022-03-02"), pd.Timestamp("2022-04-08")]
    days = [d for d in pd.date_range(start, end) if all(abs((d - e).days) > exclude for e in ev)]
    vals, vols = [], []
    for d in days:
        a = abnormal(s, d, post)
        if np.isnan(a):
            continue
        vals.append(a)
        vols.append(s.loc[d - pd.Timedelta(days=PRE):d - pd.Timedelta(days=1)].diff().std())
    vals, vols = np.array(vals), np.array(vols)
    if high_vol:
        vals = vals[vols >= np.nanquantile(vols, 0.75)]
    return vals


def pval(a, plac):
    return (1 + np.sum(np.abs(plac) >= abs(a))) / (1 + len(plac))


def main():
    d = pd.read_csv(os.path.join(HERE, "clean", "russia_daily.csv"), index_col=0, parse_dates=True)
    d = d.loc["2020-01-01":"2024-01-15"]
    off_next = d["usdrub_cbr"].shift(-1)
    series = {
        "Premium, USDT/RUB (pp)": d["prem_usdt"].clip(-30, 30),
        "Premium, next-day official rate (pp)": (100 * (d["USDTRUB_close"] / off_next - 1)).clip(-30, 30),
        "Premium, bitcoin-implied (pp)": d["prem_btc"].clip(-30, 30),
        "Premium, weekdays only (pp)": d["prem_usdt"].clip(-30, 30)[d.index.dayofweek < 5],
        "Log ruble crypto volume": np.log(d["usdtrub_vol_usd"].fillna(0) + d["btcrub_vol_usd"].fillna(0)).replace(-np.inf, np.nan),
    }
    rows = []
    for name, s in series.items():
        s = s.dropna()
        for post in [1, 3, 5, 7, 14]:
            pl_all, pl_hv = placebo_set(s, post), placebo_set(s, post, high_vol=True)
            for date, ev, kind in EVENTS:
                a = abnormal(s, pd.Timestamp(date), post)
                rows.append(dict(series=name, event=ev, type=kind, window=post, effect=a,
                                 p_all=pval(a, pl_all), p_highvol=pval(a, pl_hv),
                                 n_all=len(pl_all), n_highvol=len(pl_hv)))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RES, "event_robust.csv"), index=False)
    # dynamic paths
    paths = []
    for name in ["Premium, USDT/RUB (pp)", "Log ruble crypto volume"]:
        s = series[name].dropna()
        for date, ev, kind in EVENTS:
            t0 = pd.Timestamp(date)
            base = s.loc[t0 - pd.Timedelta(days=PRE):t0 - pd.Timedelta(days=1)].mean()
            for k in range(-PRE, 22):
                t = t0 + pd.Timedelta(days=k)
                paths.append(dict(series=name, event=ev, day=k, value=s.get(t, np.nan) - base))
    pd.DataFrame(paths).to_csv(os.path.join(RES, "event_paths.csv"), index=False)
    pd.set_option("display.width", 200)
    print(out.round(3).to_string())


if __name__ == "__main__":
    main()
