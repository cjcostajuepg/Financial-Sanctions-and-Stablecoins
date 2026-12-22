"""Country-year panel: imports and GDP growth on new Western designations (2000-2025).

Gives the baseline sanction-trade elasticity used to inform the prior of the
banking-rail loading. Country and year fixed effects, errors clustered by country.
"""
import json
import os

import numpy as np
import pandas as pd
import pyfixest as pf

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, CLEAN, RES = (os.path.join(HERE, d) for d in ("raw", "clean", "results"))


def wb(ind):
    js = json.load(open(f"{RAW}/wb/{ind}.json"))[1]
    return pd.DataFrame([(r["country"]["id"].lower(), int(r["date"]), r["value"]) for r in js],
                        columns=["iso2", "year", ind]).dropna()


def main():
    countries = json.load(open(f"{RAW}/wb/countries.json"))[1]
    real = {c["iso2Code"].lower() for c in countries if c["region"]["value"] != "Aggregates"}
    df = wb("NE.IMP.GNFS.KD").merge(wb("NY.GDP.MKTP.KD.ZG"), how="outer", on=["iso2", "year"])
    df = df.merge(wb("IT.NET.USER.ZS"), how="left", on=["iso2", "year"])
    df = df[df.iso2.isin(real)]
    des = pd.read_csv(f"{CLEAN}/designations_monthly.csv")
    des["year"] = des["month"].str[:4].astype(int)
    dy = des.groupby(["iso2", "year"])["n_west_ent"].sum().reset_index()
    df = df.merge(dy, how="left", on=["iso2", "year"]).fillna({"n_west_ent": 0})
    df = df[(df.year >= 2000) & (df.year <= 2025)]
    df["l_imp"] = 100 * np.log(df["NE.IMP.GNFS.KD"])
    df["des"] = np.log1p(df["n_west_ent"])
    df["des_l1"] = df.groupby("iso2")["des"].shift(1)
    df.to_csv(f"{CLEAN}/country_year_panel.csv", index=False)
    m1 = pf.feols("l_imp ~ des + des_l1 | iso2 + year", data=df, vcov={"CRV1": "iso2"})
    m2 = pf.feols("NY.GDP.MKTP.KD.ZG ~ des + des_l1 | iso2 + year", data=df.rename(columns={}), vcov={"CRV1": "iso2"})
    out = {"imports": m1.tidy().round(3).to_dict(), "gdp_growth": m2.tidy().round(3).to_dict(),
           "n_obs": int(m1._N), "n_countries": int(df.dropna(subset=["l_imp"]).iso2.nunique())}
    json.dump(out, open(f"{RES}/panel_wb.json", "w"), indent=1, default=str)
    print(m1.tidy().round(3)); print(m2.tidy().round(3)); print(out["n_obs"], out["n_countries"])


if __name__ == "__main__":
    main()
