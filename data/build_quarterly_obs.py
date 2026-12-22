"""Quarterly observables for the DSGE estimation (Russia, 2014Q2-2026Q2).

The oil price (real Brent) and the log change of the A7A5 settlement share are
the eighth and ninth observables.

Transformations match the measurement equations of crypto_sanctions_est_real.mod.
Growth rates and inflation are demeaned; the policy rate, premium and sanction
index are demeaned around the model's steady-state values.
"""
import os

import numpy as np
import pandas as pd
import scipy.io as sio

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN = os.path.join(HERE, "clean")
BETA, PSI0, SBAR = 0.99, 0.03, 0.8


def a7a5_share(q):
    """Quarterly A7A5 transfer value over ruble imports (NaN where not covered)."""
    f = os.path.join(HERE, "raw", "tron", "a7a5_daily_values.csv")
    v = pd.read_csv(f, parse_dates=["date"]).set_index("date")["value_excl_mintburn_rub"]
    vq = v.resample("QE").sum()
    vq.index = vq.index.to_period("Q")
    imp_rub = q["imports_usd"] * q["usdrub"]
    out = (vq / imp_rub).reindex(q.index)
    out[out <= 0] = np.nan
    return out


def main():
    q = pd.read_csv(f"{CLEAN}/russia_quarterly.csv", index_col=0)
    q.index = pd.PeriodIndex(q.index, freq="Q")
    # FRED's real GDP is rebased in 2014Q1 (a 19% level jump), so the sample starts
    # with the first clean difference, 2014Q2. Seasonal adjustment by robust STL.
    q = q.loc["2014Q1":"2026Q2"].copy()
    from statsmodels.tsa.seasonal import STL
    lg = np.log(q["gdp_real_nsa"])
    lg.index = lg.index.to_timestamp()
    sa = lg - STL(lg, period=4, robust=True).fit().seasonal
    g_sa = pd.Series(100 * sa.diff().values, index=q.index)
    obs = pd.DataFrame(index=q.index)
    obs["dgdp_obs"] = g_sa
    real_imp = q["imports_usd"] / q["cpi_us"]
    obs["dM_obs"] = 100 * np.log(real_imp).diff()
    rer = q["usdrub"] * q["cpi_us"] / q["cpi"]
    obs["dq_obs"] = 100 * np.log(rer).diff()
    obs["infl_obs"] = 100 * np.log(q["cpi"]).diff()
    obs["rate_obs"] = q["key_rate"] / 4
    obs["prem_obs"] = q["prem_btc"]
    # sanction index: log stock of designated Russian entities, scaled so that
    # 2021Q4 = 0.2 and 2022Q4 = 0.8 (the calibration's pre- and post-2022 regimes)
    stock = np.log1p(q["n_west_ent"].cumsum())
    a, b = stock[pd.Period("2021Q4", "Q")], stock[pd.Period("2022Q4", "Q")]
    obs["s_obs"] = 0.2 + 0.6 * (stock - a) / (b - a)
    # oil price: real Brent (FRED monthly average deflated by US CPI), log change.
    # Urals prices are not available from an open source, so the observable is the
    # Brent benchmark; the Urals discount enters through the sanction loading ds.
    obs["dpo_obs"] = 100 * np.log(q["brent"] / q["cpi_us"]).diff()
    # crypto share: A7A5 settlement value (excluding mints and burns) relative to
    # imports in rubles. A payment may hop through several wallets, so the level
    # overstates the share; the model uses only its log change, which is free of a
    # constant hop multiple. Available from 2025Q2 (first full-quarter change).
    share = a7a5_share(q)
    obs["dlshare_obs"] = 100 * np.log(share).diff()
    obs.loc[:"2025Q1", "dlshare_obs"] = np.nan
    # ruble crypto trading volume on Binance (USDT/RUB + BTC/RUB), average daily
    # volume in dollars per quarter, log change; 2020Q1-2024Q1 (Binance left in Jan 2024)
    d = pd.read_csv(f"{CLEAN}/russia_daily.csv", index_col=0, parse_dates=True)
    vol = (d["usdtrub_vol_usd"].fillna(0) + d["btcrub_vol_usd"].fillna(0)).loc["2019-12-01":"2024-01-31"]
    vol = vol[vol > 0].resample("QE").mean()
    vol.index = vol.index.to_period("Q")
    obs["dlvol_obs"] = (100 * np.log(vol).diff()).reindex(obs.index)
    # capital-control index (mandatory sale of export earnings), data/build_capital_controls.py
    cc = pd.read_csv(f"{CLEAN}/capital_controls_quarterly.csv", index_col=0)["cc"]
    cc.index = pd.PeriodIndex(cc.index, freq="Q")
    obs["cc_obs"] = cc.reindex(obs.index)
    # external level moment: the A7 network is reported to handle about 15% of Russia's
    # cross-border payments (intellinews2026a7). It includes conventional instruments,
    # so it is entered once (2025Q4) with a large measurement error (s.d. 10 pp).
    obs["share_obs"] = np.nan
    obs.loc["2025Q4", "share_obs"] = 15.0
    obs = obs.loc["2014Q2":]
    raw = obs.copy()
    for c in ["dgdp_obs", "dM_obs", "dq_obs", "infl_obs", "dpo_obs", "dlvol_obs"]:
        obs[c] = obs[c] - obs[c].mean()
    obs["rate_obs"] = obs["rate_obs"] - obs["rate_obs"].mean() + 100 * (1 / BETA - 1)
    obs["prem_obs"] = obs["prem_obs"] - obs["prem_obs"].mean() + 100 * PSI0
    obs["s_obs"] = obs["s_obs"] - obs["s_obs"].mean() + SBAR
    raw.to_csv(f"{CLEAN}/dsge_observables_raw.csv")
    obs.to_csv(f"{CLEAN}/dsge_observables.csv")
    sio.savemat(os.path.join(HERE, "..", "dsge", "realdata.mat"),
                {c: obs[c].values.reshape(-1, 1) for c in obs.columns})
    print(raw.describe().round(2).T[["count", "mean", "std", "min", "max"]])


if __name__ == "__main__":
    main()
