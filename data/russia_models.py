"""Time-series evidence for Russia (Section 4.2).

1. Daily event study of the USDT/RUB premium and ruble crypto volume on Binance
   around the 2022 sanction and enforcement events, with placebo inference.
2. Daily event study of A7A5 transfers around the 2025-2026 events.
3. Monthly local projections of Russian macro variables on designation shocks.
Outputs go to results/.
"""
import json
import os

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN = os.path.join(HERE, "clean")
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)


# ---------------------------------------------------------------------------------
# Event studies with placebo inference
# ---------------------------------------------------------------------------------
def abnormal(series, date, pre, post):
    s = series
    d = pd.Timestamp(date)
    before = s.loc[d - pd.Timedelta(days=pre):d - pd.Timedelta(days=1)]
    after = s.loc[d:d + pd.Timedelta(days=post - 1)]
    if before.count() < pre * 0.6 or after.count() < post * 0.6:
        return np.nan
    return after.mean() - before.mean()


def event_study(series, events, pre, post, exclude=45, label=""):
    s = series.dropna()
    start = s.index.min() + pd.Timedelta(days=pre)
    end = s.index.max() - pd.Timedelta(days=post)
    ev_dates = [pd.Timestamp(e[0]) for e in events]
    placebo_days = [d for d in pd.date_range(start, end)
                    if all(abs((d - e).days) > exclude for e in ev_dates)]
    placebo = np.array([abnormal(s, d, pre, post) for d in placebo_days])
    placebo = placebo[~np.isnan(placebo)]
    out = []
    for date, name, kind in events:
        a = abnormal(s, date, pre, post)
        # (1 + #exceedances) / (1 + N): never zero, resolution 1/(1 + N)
        p = (1 + np.sum(np.abs(placebo) >= abs(a))) / (1 + len(placebo)) if not np.isnan(a) else np.nan
        out.append(dict(series=label, date=date, event=name, type=kind, abnormal=a, p_value=p,
                        n_placebo=len(placebo)))
    return out


def daily_events():
    d = pd.read_csv(f"{CLEAN}/russia_daily.csv", index_col=0, parse_dates=True)
    d = d.loc["2020-01-01":"2024-01-15"]
    vol = np.log(d["usdtrub_vol_usd"].fillna(0) + d["btcrub_vol_usd"].fillna(0)).replace(-np.inf, np.nan)
    prem = d["prem_usdt"].clip(-30, 30)
    ev22 = [("2022-02-24", "Invasion; first sanction packages", "Sanction"),
            ("2022-03-02", "EU SWIFT exclusion of seven banks", "Sanction"),
            ("2022-04-05", "US designates Garantex", "Enforcement"),
            ("2022-04-08", "EU caps crypto services to Russians at EUR 10,000", "Enforcement"),
            ("2022-10-06", "EU bans all crypto wallet services to Russians", "Enforcement")]
    res = []
    res += event_study(prem, ev22, pre=21, post=7, label="Premium (pp)")
    res += event_study(vol, ev22, pre=21, post=7, label="Log ruble crypto volume")
    a = pd.read_csv(os.path.join(HERE, "raw", "tron", "a7a5_daily_transfers.csv"),
                    parse_dates=["date"]).set_index("date")["transfers"]
    la = np.log1p(a.loc["2025-03-01":])
    ev25 = [("2025-08-14", "US designates Grinex, re-designates Garantex", "Enforcement"),
            ("2025-10-23", "EU transaction ban on A7A5", "Enforcement"),
            ("2026-04-04", "Grinex takes card top-ups offline", "Enforcement"),
            ("2026-07-01", "Russian regime for crypto payments in trade", "Legalization")]
    res += event_study(la, ev25, pre=28, post=14, label="Log A7A5 transfers")
    vf = os.path.join(HERE, "raw", "tron", "a7a5_daily_values.csv")
    if os.path.exists(vf):
        v = pd.read_csv(vf, parse_dates=["date"]).set_index("date").sort_index()
        lv = np.log1p(v["value_excl_mintburn_rub"].loc["2025-03-01":])
        res += event_study(lv, ev25, pre=28, post=14, label="Log A7A5 settlement value")
    df = pd.DataFrame(res)
    df.to_csv(f"{RES}/event_study.csv", index=False)
    return df


# ---------------------------------------------------------------------------------
# Monthly local projections
# ---------------------------------------------------------------------------------
def local_projections(H=12, lags=6):
    m = pd.read_csv(f"{CLEAN}/russia_monthly.csv", index_col=0)
    m.index = pd.PeriodIndex(m.index, freq="M")
    m = m.loc["2013-01":"2026-09"].copy()
    m["des"] = np.log1p(m["n_west_ent"])
    m["l_imp"] = 100 * np.log(m["imports_usd"])
    m["l_exp"] = 100 * np.log(m["exports_usd"])
    m["l_rub"] = 100 * np.log(m["usdrub"])
    m["l_cpi"] = 100 * np.log(m["cpi"])
    m["rate"] = m["key_rate"]
    m["d_brent"] = 100 * np.log(m["brent"]).diff()
    m["d_usd"] = 100 * np.log(m["usd_index"]).diff()
    sd = m["des"].std()
    out = []
    for y in ["l_imp", "l_exp", "l_rub", "l_cpi", "rate"]:
        for h in range(H + 1):
            df = pd.DataFrame({"lhs": m[y].shift(-h) - m[y].shift(1), "des": m["des"],
                               "d_brent": m["d_brent"], "d_usd": m["d_usd"]})
            for L in range(1, lags + 1):
                df[f"dy{L}"] = m[y].diff().shift(L)
                df[f"des{L}"] = m["des"].shift(L)
                df[f"db{L}"] = m["d_brent"].shift(L)
            df = df.dropna()
            X = sm.add_constant(df.drop(columns="lhs"))
            fit = sm.OLS(df["lhs"], X).fit(cov_type="HAC", cov_kwds={"maxlags": h + 1})
            b, se = fit.params["des"] * sd, fit.bse["des"] * sd
            out.append(dict(var=y, h=h, coef=b, se=se, lo=b - 1.645 * se, hi=b + 1.645 * se, nobs=int(fit.nobs)))
    df = pd.DataFrame(out)
    df.to_csv(f"{RES}/lp_designations.csv", index=False)
    return df, sd


if __name__ == "__main__":
    ev = daily_events()
    pd.set_option("display.width", 200)
    print(ev[["series", "date", "type", "abnormal", "p_value", "n_placebo"]].round(3).to_string())
    lp, sd = local_projections()
    print(f"\nLP: one-s.d. designation shock = {sd:.2f} log points of new designated entities")
    piv = lp.pivot(index="h", columns="var", values="coef").round(2)
    sig = lp.assign(s=(lp.lo > 0) | (lp.hi < 0)).pivot(index="h", columns="var", values="s")
    print(piv.astype(str) + np.where(sig, "*", " "))
