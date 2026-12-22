"""Panel estimators for Section 4.1.

Design A (Proposition 1): staggered event study of crypto activity around the
onset of sanction episodes, with local-projection DiD (Dube, Girardi, Jorda and
Taylor, 2023) and Gardner's two-stage DiD as robustness.

Design B (Proposition 2): gravity with PPML and three-way fixed effects, where
sanctions interact with the target's pre-determined crypto exposure.

Design C (Proposition 3): panel regression of the P2P crypto premium.

Run as a script, it checks the code on synthetic panels with known effects.
Inputs on real data: see the column names in the docstrings.
"""
import numpy as np
import pandas as pd
import pyfixest as pf


def design_a_event_study(df, pre=6, post=12):
    """df columns: country, t (integer period), crypto (outcome), g (first treated
    period, 0 if never treated). Returns LP-DiD and two-stage DiD event-time estimates."""
    lp = pf.lpdid(df, yname="crypto", idname="country", tname="t", gname="g",
                  vcov={"CRV1": "country"}, pre_window=pre, post_window=post, att=False)
    d = df.copy()
    d["treat"] = ((d["g"] > 0) & (d["t"] >= d["g"])).astype(int)
    d["rel"] = np.where(d["g"] > 0, (d["t"] - d["g"]).clip(-pre, post), -1000)
    d2 = pf.did2s(d, yname="crypto", first_stage="~ 0 | country + t",
                  second_stage="~ i(rel, ref=-1.0)", treatment="treat", cluster="country")
    return lp, d2


def design_b_gravity(df):
    """df columns: exporter, importer, year, trade, sanction (0/1 for the pair-year),
    cexp (target's pre-determined crypto exposure, standardized)."""
    d = df.copy()
    d["it"] = d["exporter"].astype(str) + "_" + d["year"].astype(str)
    d["jt"] = d["importer"].astype(str) + "_" + d["year"].astype(str)
    d["ij"] = d["exporter"].astype(str) + "_" + d["importer"].astype(str)
    d["sanction_x_cexp"] = d["sanction"] * d["cexp"]
    return pf.fepois("trade ~ sanction + sanction_x_cexp | it + jt + ij", data=d, vcov={"CRV1": "ij"})


def design_c_premium(df):
    """df columns: country, t, premium (pp), fin_sanction (intensity), capcontrols, parallel_gap."""
    return pf.feols("premium ~ fin_sanction + capcontrols + parallel_gap | country + t", data=df,
                    vcov={"CRV1": "country"})


# ----------------------------------------------------------------------------------
# Checks on synthetic data with known effects
# ----------------------------------------------------------------------------------
def synthetic_event_panel(n=150, T=120, n_treat=40, seed=0):
    rng = np.random.default_rng(seed)
    g = np.zeros(n, dtype=int)
    g[:n_treat] = rng.integers(30, 100, n_treat)
    rows = []
    a_i = rng.normal(0, 1, n)
    l_t = np.cumsum(rng.normal(0, 0.05, T))
    for i in range(n):
        for t in range(T):
            e = t - g[i] if g[i] > 0 else -999
            effect = 0.1 * min(e + 1, 10) if (g[i] > 0 and e >= 0) else 0.0   # ramps to 1.0
            rows.append((i, t, g[i], a_i[i] + l_t[t] + effect + rng.normal(0, 0.3)))
    return pd.DataFrame(rows, columns=["country", "t", "g", "crypto"])


def synthetic_gravity(n=40, years=20, seed=0, b1=-0.5, b2=0.3):
    rng = np.random.default_rng(seed)
    cexp = rng.normal(0, 1, n)
    targets = rng.choice(n, 6, replace=False)
    start = {k: rng.integers(5, 15) for k in targets}
    rows = []
    for i in range(n):            # exporter
        for j in range(n):        # importer (target)
            if i == j:
                continue
            pair = rng.normal(0, 1)
            for y in range(years):
                sanc = int(j in start and y >= start[j] and i < n // 3)
                mu = np.exp(2 + pair + 0.02 * y + b1 * sanc + b2 * sanc * cexp[j])
                rows.append((i, j, y, rng.poisson(mu), sanc, cexp[j]))
    return pd.DataFrame(rows, columns=["exporter", "importer", "year", "trade", "sanction", "cexp"])


if __name__ == "__main__":
    df = synthetic_event_panel()
    lp, d2 = design_a_event_study(df)
    print("Design A, LP-DiD (true effect ramps 0.1 per period to 1.0):")
    print(lp.tidy()[["Estimate", "Std. Error"]].round(3).to_string())
    print("\nDesign A, two-stage DiD:")
    print(d2.tidy()[["Estimate", "Std. Error"]].round(3).to_string())
    g = synthetic_gravity()
    fit = design_b_gravity(g)
    print("\nDesign B, PPML gravity (true: sanction -0.5, sanction x exposure +0.3):")
    print(fit.tidy()[["Estimate", "Std. Error"]].round(3).to_string())
