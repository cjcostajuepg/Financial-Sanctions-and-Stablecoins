"""Gravity test of Proposition 2 with BACI (HS12, 2012-2024) and OpenSanctions.

D_jt  = log(1 + entities of country j newly designated by Western senders in year t)
C_j   = pre-2022 crypto exposure of j:
        top20 : 1 if j is in Chainalysis' 2021 Global Crypto Adoption Index top 20
        binance: 1 if j had a local-currency bitcoin market on Binance in 2021
W_i   = 1 if exporter i is a Western sanctioning country

(1) Target side:  X_ijt = exp(b1 D_jt + b2 D_jt*C_j + mu_it + eta_ij)  -- PPML
(2) Sender side:  X_ijt = exp(b1 W_i*D_jt + b2 W_i*D_jt*C_j + mu_it + nu_jt + eta_ij)
Proposition 2 predicts b1 < 0 and b2 > 0: sanctions reduce imports less where crypto is accessible.
"""
import glob
import os
import zipfile

import numpy as np
import pandas as pd
import pyfixest as pf

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, CLEAN, RES = (os.path.join(HERE, d) for d in ("raw", "clean", "results"))
ZIP = os.path.join(RAW, "baci", "BACI_HS12_V202601.zip")

TOP20_2021 = ["VN", "IN", "PK", "UA", "KE", "NG", "VE", "US", "TG", "AR",
              "CO", "TH", "CN", "BR", "PH", "ZA", "GH", "RU", "TZ", "AF"]
EURO = ["AT", "BE", "CY", "DE", "EE", "ES", "FI", "FR", "GR", "IE", "IT", "LT", "LU", "LV", "MT",
        "NL", "PT", "SI", "SK"]
BINANCE_2021 = ["RU", "TR", "UA", "BR", "NG", "ZA", "GB", "AU", "ID"] + EURO
WEST = ["US", "GB", "CA", "AU", "CH", "JP", "NZ", "NO"] + EURO + ["BG", "HR", "CZ", "DK", "HU", "PL", "RO", "SE"]


def aggregate():
    """Bilateral totals by year from the product-level BACI files (values in thousand USD)."""
    out = os.path.join(CLEAN, "baci_bilateral.csv")
    if os.path.exists(out):
        return pd.read_csv(out)
    frames = []
    with zipfile.ZipFile(ZIP) as zf:
        names = zf.namelist()
        codes = [n for n in names if "country_codes" in n][0]
        cc = pd.read_csv(zf.open(codes))
        for n in sorted(n for n in names if "_Y" in n and n.endswith(".csv")):
            agg = None
            for chunk in pd.read_csv(zf.open(n), usecols=["t", "i", "j", "v"], chunksize=2_000_000):
                g = chunk.groupby(["t", "i", "j"], as_index=False)["v"].sum()
                agg = g if agg is None else pd.concat([agg, g]).groupby(["t", "i", "j"], as_index=False)["v"].sum()
            frames.append(agg)
            print("aggregated", n, len(agg))
    df = pd.concat(frames)
    col = [c for c in cc.columns if "2digit" in c or "iso2" in c.lower()][0]
    m = dict(zip(cc["country_code"], cc[col].astype(str).str.upper()))
    df["exp"] = df["i"].map(m)
    df["imp"] = df["j"].map(m)
    df = df.dropna(subset=["exp", "imp"]).rename(columns={"t": "year"})
    df[["year", "exp", "imp", "v"]].to_csv(out, index=False)
    return df[["year", "exp", "imp", "v"]]


def main():
    tr = aggregate()
    des = pd.read_csv(os.path.join(CLEAN, "designations_monthly.csv"))
    des["year"] = des["month"].str[:4].astype(int)
    des["iso2"] = des["iso2"].str.upper()
    dy = des.groupby(["iso2", "year"])["n_west_ent"].sum().rename("n_des").reset_index()
    df = tr.merge(dy.rename(columns={"iso2": "imp"}), on=["imp", "year"], how="left").fillna({"n_des": 0})
    df["D"] = np.log1p(df["n_des"])
    df["W"] = df["exp"].isin(WEST).astype(float)
    df["top20"] = df["imp"].isin(TOP20_2021).astype(float)
    df["binance"] = df["imp"].isin(BINANCE_2021).astype(float)
    df["it"] = df["exp"] + "_" + df["year"].astype(str)
    df["jt"] = df["imp"] + "_" + df["year"].astype(str)
    df["ij"] = df["exp"] + "_" + df["imp"]
    df = df[df["exp"] != df["imp"]]
    res = []
    samples = {"all": [], "excl_west_cn": WEST + ["CN"], "excl_west_cn_ru": WEST + ["CN", "RU"]}
    full = df
    for sample, drop in samples.items():
        df = full[~full["imp"].isin(drop)].copy()
        for C in ["top20", "binance"]:
            df["DxC"] = df["D"] * df[C]
            df["WD"] = df["W"] * df["D"]
            df["WDxC"] = df["WD"] * df[C]
            m1 = pf.fepois("v ~ D + DxC | it + ij", data=df, vcov={"CRV1": "imp"})
            m2 = pf.fepois("v ~ WD + WDxC | it + jt + ij", data=df, vcov={"CRV1": "imp"})
            for lab, m in [("target side", m1), ("sender side", m2)]:
                t = m.tidy()
                for k in t.index:
                    res.append(dict(sample=sample, exposure=C, spec=lab, coef=k, estimate=t.loc[k, "Estimate"],
                                    se=t.loc[k, "Std. Error"], p=t.loc[k, "Pr(>|t|)"], nobs=int(m._N)))
    df = full
    out = pd.DataFrame(res)
    out.to_csv(os.path.join(RES, "gravity.csv"), index=False)
    print(out.round(4).to_string())
    print("years", df.year.min(), df.year.max(), "pairs", df.ij.nunique())


if __name__ == "__main__":
    main()
