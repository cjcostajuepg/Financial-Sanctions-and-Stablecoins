"""Build the Russian daily, monthly and quarterly data sets.

Outputs (clean/):
  russia_daily.csv     official USD/RUB, Binance USDT/RUB and BTC-implied rates, premia, volumes
  russia_monthly.csv   macro, premium, crypto volume, designations (2014M1 onward)
  russia_quarterly.csv observables for the DSGE estimation where available
"""
import glob
import io
import os
import re
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
CLEAN = os.path.join(HERE, "clean")
os.makedirs(CLEAN, exist_ok=True)

KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume",
         "trades", "taker_base", "taker_quote", "ignore"]


def binance(pair):
    frames = []
    for z in sorted(glob.glob(f"{RAW}/binance/{pair}/*.zip")):
        with zipfile.ZipFile(z) as zf:
            with zf.open(zf.namelist()[0]) as f:
                df = pd.read_csv(f, header=None, names=KCOLS)
        frames.append(df)
    df = pd.concat(frames)
    t = df["open_time"].astype("int64")
    t = np.where(t > 1e14, t // 1000, t)          # microseconds from 2025 on
    df["date"] = pd.to_datetime(t, unit="ms").normalize()
    return df.set_index("date")[["close", "volume", "quote_volume", "trades"]].add_prefix(pair + "_")


def cbr_daily():
    txt = open(f"{RAW}/cbr/usdrub_daily.xml", encoding="windows-1251").read()
    rows = re.findall(r'Date="(\d\d\.\d\d\.\d{4})".*?<Value>([\d,]+)</Value>', txt)
    s = pd.Series({pd.to_datetime(d, dayfirst=True): float(v.replace(",", ".")) for d, v in rows}, name="usdrub_cbr")
    return s.sort_index()


def fred(sid):
    df = pd.read_csv(f"{RAW}/fred/{sid}.csv", na_values=".", parse_dates=[0], index_col=0)
    return df.iloc[:, 0].astype(float).rename(sid)


def main():
    # ---------------- daily ----------------
    off = cbr_daily()
    d = pd.concat([binance("USDTRUB"), binance("BTCRUB"), binance("BTCUSDT")], axis=1, sort=True)
    idx = pd.date_range("2017-01-01", d.index.max())
    d = d.reindex(idx)
    # the CBR rate set on day t applies from day t; carry it over weekends and holidays
    d["usdrub_cbr"] = off.reindex(idx).ffill()
    d["prem_usdt"] = 100 * (d["USDTRUB_close"] / d["usdrub_cbr"] - 1)
    d["rub_per_usd_btc"] = d["BTCRUB_close"] / d["BTCUSDT_close"]
    d["prem_btc"] = 100 * (d["rub_per_usd_btc"] / d["usdrub_cbr"] - 1)
    d["usdtrub_vol_usd"] = d["USDTRUB_volume"]           # base = USDT
    d["btcrub_vol_usd"] = d["BTCRUB_volume"] * d["BTCUSDT_close"]
    d.index.name = "date"
    d.to_csv(f"{CLEAN}/russia_daily.csv")

    # ---------------- monthly ----------------
    m = pd.DataFrame(index=pd.period_range("2013-01", "2026-12", freq="M"))
    for sid, name in [("XTIMVA01RUM667S", "imports_usd"), ("XTEXVA01RUM667S", "exports_usd"),
                      ("CCUSMA02RUM618N", "usdrub"), ("IRSTCI01RUM156N", "rate_fred"),
                      ("POILBREUSDM", "brent")]:
        s = fred(sid)
        s.index = s.index.to_period("M")
        m[name] = s
    btc = fred("CBBTCUSD")
    m["btc_usd"] = btc.resample("ME").mean().to_period("M")
    dx = fred("DTWEXBGS")
    m["usd_index"] = dx.resample("ME").mean().to_period("M")
    infl = pd.read_html(f"{RAW}/cbr/infl.html", converters={"Date": str})[0]
    infl["month"] = pd.to_datetime("1." + infl["Date"].astype(str), format="%d.%m.%Y").dt.to_period("M")
    infl = infl.set_index("month").sort_index()
    m["key_rate"] = pd.to_numeric(infl["Key rate, % p.a."], errors="coerce")
    m["infl_yoy"] = pd.to_numeric(infl["Inflation, % YoY"], errors="coerce")
    # CPI index (2015=100): Eurostat/OECD to 2022M3, then chained with the Bank of Russia's y/y rates
    import json
    js = json.load(open(f"{RAW}/cbr/eurostat_cpi_ru.json"))["series"]["docs"][0]
    cpi = pd.Series({pd.Period(pp, "M"): float(v) for pp, v in zip(js["period"], js["value"]) if v != "NA"})
    check = cpi.get(pd.Period("2024-11", "M"))
    cpi = cpi[cpi.index <= pd.Period("2022-03", "M")]
    cpi = cpi.reindex(m.index)
    for t in m.index[m.index > pd.Period("2022-03", "M")]:
        y = m.loc[t, "infl_yoy"]
        if pd.notna(y) and pd.notna(cpi.get(t - 12)):
            cpi[t] = cpi[t - 12] * (1 + y / 100)
    m["cpi"] = cpi
    if check is not None:
        print(f"CPI check 2024M11: chained {cpi[pd.Period('2024-11','M')]:.1f} vs Eurostat {check:.1f}")
    us = fred("CPIAUCSL")
    us.index = us.index.to_period("M")
    m["cpi_us"] = us
    dm = d.copy()
    dm.index = dm.index.to_period("M")
    g = dm.groupby(level=0)
    m["prem_usdt"] = g["prem_usdt"].mean()
    m["prem_btc"] = g["prem_btc"].mean()
    m["crypto_vol_usd"] = g["usdtrub_vol_usd"].sum(min_count=1) + g["btcrub_vol_usd"].sum(min_count=1)
    des = pd.read_csv(f"{CLEAN}/designations_monthly.csv")
    des = des[des.iso2 == "ru"].copy()
    des["month"] = pd.PeriodIndex(des["month"], freq="M")
    des = des.set_index("month")
    for c in ["n_west", "n_west_ent", "n_crypto"]:
        m[c] = des[c].reindex(m.index).fillna(0)
    m.index.name = "month"
    m.to_csv(f"{CLEAN}/russia_monthly.csv")

    # ---------------- quarterly ----------------
    gdp = fred("NGDPRNSAXDCRUQ")
    gdp.index = gdp.index.to_period("Q")
    q = m.copy()
    q.index = q.index.asfreq("Q")
    agg = {c: "mean" for c in q.columns}
    for c in ["imports_usd", "exports_usd", "crypto_vol_usd", "n_west", "n_west_ent", "n_crypto"]:
        agg[c] = "sum"
    q = q.groupby(level=0).agg(agg)
    q["gdp_real_nsa"] = gdp
    q.index.name = "quarter"
    q.to_csv(f"{CLEAN}/russia_quarterly.csv")
    print("daily", d.shape, "monthly", m.shape, "quarterly", q.shape)


if __name__ == "__main__":
    main()
