"""Gravity test of Proposition 2 with pair-level sanctions from the GSDB (Section 4.1, Design B).

Data: BACI HS12 bilateral flows 2012-2024 (clean/baci_bilateral.csv, from gravity.py) and the
GSDB-R5 and GSDB-FS dyadic files (Felbermayr et al. 2020; Yotov et al. 2026). The GSDB files
are not redistributed: request them at globalsanctionsdatabase.com and place the .dta files in
raw/gsdb/.

For a flow from exporter i to importer j in year t:
  S_trade, S_fin, S_pay : i imposes trade / financial / payment-infrastructure sanctions on j
  S_rev                 : j imposes any sanction on i (control)
  C_j                   : pre-2022 crypto exposure of the importer (top 20 of the 2021 Chainalysis
                          index; Binance local-currency market in 2021)
  Post                  : stablecoin era, 2019 onward
All specifications: PPML with exporter-year, importer-year and pair fixed effects; errors
clustered by pair.
"""
import os
import zipfile

import numpy as np
import pandas as pd
import pyfixest as pf

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, CLEAN, RES = (os.path.join(HERE, d) for d in ("raw", "clean", "results"))
TOP20_2021 = ["VN", "IN", "PK", "UA", "KE", "NG", "VE", "US", "TG", "AR",
              "CO", "TH", "CN", "BR", "PH", "ZA", "GH", "RU", "TZ", "AF"]
EURO = ["AT", "BE", "CY", "DE", "EE", "ES", "FI", "FR", "GR", "IE", "IT", "LT", "LU", "LV", "MT",
        "NL", "PT", "SI", "SK"]
BINANCE_2021 = ["RU", "TR", "UA", "BR", "NG", "ZA", "GB", "AU", "ID"] + EURO


def iso3_to_iso2():
    with zipfile.ZipFile(os.path.join(RAW, "baci", "BACI_HS12_V202601.zip")) as zf:
        cc = pd.read_csv(zf.open([n for n in zf.namelist() if "country_codes" in n][0]))
    return dict(zip(cc["country_iso3"], cc["country_iso2"]))


def sanctions():
    m = iso3_to_iso2()
    r5 = pd.read_stata(os.path.join(RAW, "gsdb", "GSDB-R5_Dyadic.dta"))
    fs = pd.read_stata(os.path.join(RAW, "gsdb", "GSDB-FS_Dyadic.dta"))
    for d in (r5, fs):
        d["year"] = d["year"].dt.year
        d["exp"] = d["sanctioning_state_iso3"].map(m)
        d["imp"] = d["sanctioned_state_iso3"].map(m)
    r5 = r5.dropna(subset=["exp", "imp"])
    fs = fs.dropna(subset=["exp", "imp"])
    a = r5.groupby(["exp", "imp", "year"]).agg(S_trade=("trade", "max"), S_fin=("financial", "max")).reset_index()
    a["S_any"] = 1
    b = fs.groupby(["exp", "imp", "year"]).agg(S_pay=("fin_payment_infra", "max")).reset_index()
    s = a.merge(b, on=["exp", "imp", "year"], how="left").fillna({"S_pay": 0})
    return s


def main():
    tr = pd.read_csv(os.path.join(CLEAN, "baci_bilateral.csv"))
    tr = tr[tr["exp"] != tr["imp"]]
    s = sanctions()
    df = tr.merge(s, on=["exp", "imp", "year"], how="left")
    rev = s[["exp", "imp", "year", "S_any"]].rename(columns={"exp": "imp", "imp": "exp", "S_any": "S_rev"})
    df = df.merge(rev, on=["exp", "imp", "year"], how="left")
    for c in ["S_trade", "S_fin", "S_pay", "S_any", "S_rev"]:
        df[c] = df[c].fillna(0).astype(float)
    df["post"] = (df["year"] >= 2019).astype(float)
    df["top20"] = df["imp"].isin(TOP20_2021).astype(float)
    df["binance"] = df["imp"].isin(BINANCE_2021).astype(float)
    for a in ["S_trade", "S_fin", "S_pay"]:
        df[f"{a}_post"] = df[a] * df["post"]
        for c in ["top20", "binance"]:
            df[f"{a}_{c}"] = df[a] * df[c]
    df["it"] = df["exp"] + "_" + df["year"].astype(str)
    df["jt"] = df["imp"] + "_" + df["year"].astype(str)
    df["ij"] = df["exp"] + "_" + df["imp"]
    fe = " | it + jt + ij"
    specs = {
        "(1) Baseline": "v ~ S_trade + S_fin + S_rev",
        "(2) Payment infrastructure": "v ~ S_trade + S_fin + S_pay + S_rev",
        "(3) Stablecoin era": "v ~ S_trade + S_fin + S_trade_post + S_fin_post + S_rev",
        "(4) Exposure: top 20": "v ~ S_trade + S_fin + S_fin_top20 + S_rev",
        "(5) Exposure: Binance": "v ~ S_trade + S_fin + S_fin_binance + S_rev",
    }
    rows = []
    no_ru = df[(df["imp"] != "RU") & (df["exp"] != "RU")]
    runs = [(n, f, df) for n, f in specs.items()]
    runs += [(n + ", excl. Russia", specs[n], no_ru) for n in ["(3) Stablecoin era", "(4) Exposure: top 20",
                                                              "(5) Exposure: Binance"]]
    for name, f, data in runs:
        m = pf.fepois(f + fe, data=data, vcov={"CRV1": "ij"})
        t = m.tidy()
        for k in t.index:
            rows.append(dict(spec=name, coef=k, estimate=t.loc[k, "Estimate"], se=t.loc[k, "Std. Error"],
                             p=t.loc[k, "Pr(>|t|)"], nobs=int(m._N)))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RES, "gravity_gsdb.csv"), index=False)
    pd.set_option("display.width", 200)
    print(out.round(4).to_string())
    # descriptive counts
    pos = df[df["S_any"] > 0]
    print("sanctioned pair-years:", len(pos), "| financial:", int(df.S_fin.sum()), "| payment infra:",
          int(df.S_pay.sum()), "| payment-infra targets:", sorted(df.loc[df.S_pay > 0, "imp"].unique()))
    print("financial-sanction targets with top20 exposure:", sorted(df.loc[(df.S_fin > 0) & (df.top20 > 0), "imp"].unique()))
    print("financial-sanction targets with Binance exposure:", sorted(df.loc[(df.S_fin > 0) & (df.binance > 0), "imp"].unique()))


if __name__ == "__main__":
    main()
