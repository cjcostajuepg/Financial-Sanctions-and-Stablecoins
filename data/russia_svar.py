"""SVAR on Russian monthly data, 2020M1-2024M1 (Section 4.2).

External block (recursive): Brent growth, new designations of Russian entities.
Crypto block: premium (pp), log ruble crypto volume, import growth.
Sign restrictions on impact for the enforcement shock (premium +, volume -, imports -)
and the volatility shock (premium -, volume -, imports -), plus a narrative
restriction: the enforcement shock is positive in 2022M4 and 2022M10.
The sanction shock's responses are unrestricted, which tests Proposition 3.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "dsge"))
from svar_signs import var_ols  # noqa: E402

RES = os.path.join(HERE, "results")
SIGNS = np.array([[+1, -1],    # premium: enforcement, volatility
                  [-1, -1],    # crypto volume
                  [-1, -1]])   # imports


def main(ndraws=100000, p=1, seed=3):
    m = pd.read_csv(os.path.join(HERE, "clean", "russia_monthly.csv"), index_col=0)
    m.index = pd.PeriodIndex(m.index, freq="M")
    m = m.loc["2020-01":"2024-01"]
    Z = pd.DataFrame({
        "d_brent": 100 * np.log(m["brent"]).diff(),
        "des": np.log1p(m["n_west_ent"]),
        "prem": m["prem_btc"],
        "lvol": np.log(m["crypto_vol_usd"]),
        "d_imp": 100 * np.log(m["imports_usd"]).diff(),
    }).dropna()
    B, U, Sigma = var_ols(Z.values, p)
    P = np.linalg.cholesky(Sigma)
    rng = np.random.default_rng(seed)
    dates = Z.index[p:]
    i_apr, i_oct = list(dates).index(pd.Period("2022-04", "M")), list(dates).index(pd.Period("2022-10", "M"))
    keep_sign, keep_narr = [], []
    for _ in range(ndraws):
        Qm, R = np.linalg.qr(rng.standard_normal((3, 3)))
        Qm = Qm @ np.diag(np.sign(np.diag(R)))
        Q = np.eye(5)
        Q[2:, 2:] = Qm
        A = P @ Q
        ok = True
        for j in range(2):
            col = A[2:, 2 + j]
            if np.all(np.sign(col) == SIGNS[:, j]):
                continue
            if np.all(np.sign(-col) == SIGNS[:, j]):
                A[:, 2 + j] = -A[:, 2 + j]
                continue
            ok = False
            break
        if not ok:
            continue
        keep_sign.append(A.copy())
        eps = U @ np.linalg.inv(A).T
        if eps[i_apr, 2] > 0 and eps[i_oct, 2] > 0:
            keep_narr.append(A.copy())
    A0 = keep_sign[0]
    sanction = A0[:, 1]      # recursive: identical across rotations
    rows = [dict(shock="Sanction (recursive)", var=v, median=sanction[i], p16=sanction[i], p84=sanction[i])
            for i, v in enumerate(Z.columns)]
    for lab, keep in [("Enforcement (signs)", keep_sign), ("Enforcement (signs + narrative)", keep_narr)]:
        arr = np.array(keep)[:, :, 2]
        for i, v in enumerate(Z.columns):
            rows.append(dict(shock=lab, var=v, median=np.median(arr[:, i]),
                             p16=np.percentile(arr[:, i], 16), p84=np.percentile(arr[:, i], 84)))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RES, "svar_russia_impact.csv"), index=False)
    # sanction shock: impulse responses over 6 months
    n = Z.shape[1]
    Acomp = B[1:].T
    irf = [sanction]
    state = np.zeros(n * p); state[:n] = sanction
    for h in range(1, 7):
        nxt = Acomp @ state
        state = np.concatenate([nxt, state[:-n]]) if p > 1 else nxt
        irf.append(nxt)
    irf = pd.DataFrame(irf, columns=Z.columns)
    irf.to_csv(os.path.join(RES, "svar_russia_sanction_irf.csv"), index_label="h")
    # residual bootstrap for the recursively identified sanction shock (impact responses)
    Zv = Z.values
    T = len(Zv)
    X = np.hstack([np.ones((T - p, 1))] + [Zv[p - l:T - l] for l in range(1, p + 1)])
    boots = []
    for r in range(2000):
        idx = rng.integers(0, len(U), len(U))
        Ys = np.zeros_like(Zv); Ys[:p] = Zv[:p]
        for t in range(p, T):
            x = np.concatenate([[1.0]] + [Ys[t - l] for l in range(1, p + 1)])
            Ys[t] = x @ B + U[idx[t - p]]
        _, _, Ss = var_ols(Ys, p)
        boots.append(np.linalg.cholesky(Ss)[:, 1])
    boots = np.array(boots)
    for i, v in enumerate(Z.columns):
        rows[i]["p16"], rows[i]["p84"] = np.percentile(boots[:, i], 16), np.percentile(boots[:, i], 84)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RES, "svar_russia_impact.csv"), index=False)
    print(f"T = {len(dates)}, accepted: signs {len(keep_sign)}, signs+narrative {len(keep_narr)} of {ndraws}")
    print(out.round(3).to_string())
    print(irf.round(3).to_string())


if __name__ == "__main__":
    main()
