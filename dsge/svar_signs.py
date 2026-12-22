"""Sign-restricted SVAR (Section 4.2).

svar_sign_restrictions() is the estimator used on Russian data: a reduced-form
VAR estimated by OLS, and uniformly drawn orthogonal rotations (Rubio-Ramirez,
Waggoner and Zha, 2010) kept when the impact responses satisfy the signs of
Proposition 3.

Run as a script, it performs the identification check of the paper: it applies
the same procedure to a long sample simulated from the calibrated DSGE model and
compares the identified shocks with the true ones.
"""
import numpy as np

# Rows: variables [s, p, Qc, M]; columns: shocks [sanction, enforcement, legalization, volatility]
# +1 / -1 = sign restriction on impact, 0 = unrestricted.
SIGNS = np.array([
    [+1,  0,  0,  0],   # sanction index
    [+1, +1, -1, -1],   # crypto premium
    [+1, -1, +1, -1],   # crypto volume (importers)
    [-1, -1, +1, -1],   # imports
])
SHOCKS = ["Sanction", "Enforcement", "Legalization", "Volatility"]
VARS = ["Sanction index", "Crypto premium", "Crypto volume", "Imports"]


def var_ols(Z, p):
    T, n = Z.shape
    X = np.hstack([np.ones((T - p, 1))] + [Z[p - l:T - l] for l in range(1, p + 1)])
    Yv = Z[p:]
    B = np.linalg.lstsq(X, Yv, rcond=None)[0]
    U = Yv - X @ B
    Sigma = U.T @ U / (T - p - X.shape[1])
    return B, U, Sigma


def svar_sign_restrictions(Z, p=4, ndraws=20000, signs=SIGNS, seed=0):
    """Return accepted impact matrices (draws x n x k) and the reduced-form residuals."""
    rng = np.random.default_rng(seed)
    B, U, Sigma = var_ols(Z, p)
    P = np.linalg.cholesky(Sigma)
    n, k = signs.shape
    keep = []
    for _ in range(ndraws):
        Q, R = np.linalg.qr(rng.standard_normal((n, n)))
        Q = Q @ np.diag(np.sign(np.diag(R)))
        A = P @ Q
        ok = True
        for j in range(k):
            col = A[:, j]
            mask = signs[:, j] != 0
            if np.all(np.sign(col[mask]) == signs[mask, j]):
                continue
            if np.all(np.sign(-col[mask]) == signs[mask, j]):
                A[:, j] = -col
                continue
            ok = False
            break
        if ok:
            keep.append(A.copy())
    return np.array(keep), U, B, Sigma


# Main specification: external block [oil price, foreign demand, sanction index]
# ordered first (recursive), sign restrictions on the crypto block [p, Qc, M].
SIGNS_CRYPTO = np.array([
    [+1, -1, -1],   # crypto premium:  enforcement, legalization, volatility
    [-1, +1, -1],   # crypto volume
    [-1, +1, -1],   # imports
])
SHOCKS_B = ["Sanction", "Enforcement", "Legalization", "Volatility"]


def svar_recursive_signs(Z, n_ext, p=4, ndraws=20000, signs=SIGNS_CRYPTO, seed=0):
    """External block (first n_ext variables) identified recursively; rotations
    of the remaining block kept when impact responses satisfy the signs."""
    rng = np.random.default_rng(seed)
    B, U, Sigma = var_ols(Z, p)
    P = np.linalg.cholesky(Sigma)
    n = Z.shape[1]
    m = n - n_ext
    keep = []
    for _ in range(ndraws):
        Qm, R = np.linalg.qr(rng.standard_normal((m, m)))
        Qm = Qm @ np.diag(np.sign(np.diag(R)))
        Q = np.eye(n)
        Q[n_ext:, n_ext:] = Qm
        A = P @ Q
        ok = True
        for j in range(signs.shape[1]):
            col = A[n_ext:, n_ext + j]
            if np.all(np.sign(col) == signs[:, j]):
                continue
            if np.all(np.sign(-col) == signs[:, j]):
                A[:, n_ext + j] = -A[:, n_ext + j]
                continue
            ok = False
            break
        if ok:
            keep.append(A.copy())
    return np.array(keep), U, B, Sigma


def check(A, U, Etrue, true_imp, cols, label, p):
    med = np.median(A, axis=0)
    lo, hi = np.percentile(A, 16, axis=0), np.percentile(A, 84, axis=0)
    rows, cor = [], []
    corr = np.zeros((len(A), 4))
    for d, Ad in enumerate(A):
        eps = U @ np.linalg.inv(Ad).T
        for j in range(4):
            corr[d, j] = np.corrcoef(eps[:, cols[j]], Etrue[:, j])[0, 1]
    for j in range(4):
        for i, vi in enumerate(VAR_IDX):
            rows.append((label, SHOCKS[j], VARS[i], true_imp[i, j], med[vi, cols[j]], lo[vi, cols[j]], hi[vi, cols[j]]))
        cor.append((label, SHOCKS[j], np.median(corr[:, j]), np.percentile(corr[:, j], 16), np.percentile(corr[:, j], 84)))
    return rows, cor


if __name__ == "__main__":
    Y = np.loadtxt("svar_sim_data.csv", delimiter=",")
    E = np.loadtxt("svar_sim_shocks.csv", delimiter=",")
    X = np.loadtxt("svar_sim_ext.csv", delimiter=",")
    ss = np.loadtxt("svar_ss.csv", delimiter=",")
    true = np.loadtxt("svar_true_impact.csv", delimiter=",")
    burn, p = 200, 4
    Y, E, X = Y[burn:], E[burn:], X[burn:]
    core = np.column_stack([Y[:, 0], 100 * Y[:, 1], 100 * (Y[:, 2] / ss[2] - 1), 100 * (Y[:, 3] / ss[3] - 1)])
    scale = np.array([1, 100, 100 / ss[2], 100 / ss[3]])
    true_imp = true * scale[:, None]
    Etrue = E[p:, :4]

    # (A) signs only, 4-variable VAR
    VAR_IDX = [0, 1, 2, 3]
    A1, U1, _, _ = svar_sign_restrictions(core, p=p, ndraws=50000, seed=1)
    rA, cA = check(A1, U1, Etrue, true_imp, [0, 1, 2, 3], "A", p)
    # (B) external block recursive + signs on the crypto block, 6-variable VAR
    Z = np.column_stack([100 * X[:, 0], 100 * X[:, 1], core])
    VAR_IDX = [2, 3, 4, 5]
    A2, U2, _, _ = svar_recursive_signs(Z, n_ext=3, p=p, ndraws=50000, seed=1)
    rB, cB = check(A2, U2, Etrue, true_imp, [2, 3, 4, 5], "B", p)
    # (C) B plus narrative sign restrictions: on the dates of the largest true
    # enforcement and legalization shocks (the analogue of the event table),
    # the identified shock must have the right sign.
    def narrative(A, U, k=6):
        dates_e = np.argsort(-Etrue[:, 1])[:k]          # largest enforcement shocks
        dates_l = np.argsort(-Etrue[:, 2])[:k]          # largest legalization shocks
        keep = []
        for Ad in A:
            eps = U @ np.linalg.inv(Ad).T
            if np.all(eps[dates_e, 3] > 0) and np.all(eps[dates_l, 4] > 0):
                keep.append(Ad)
        return np.array(keep)
    A3 = narrative(A2, U2)
    rC, cC = check(A3, U2, Etrue, true_imp, [2, 3, 4, 5], "C", p)
    rB, cB = rB + rC, cB + cC
    print(f"accepted rotations: A {len(A1)}, B {len(A2)}, C {len(A3)} of 50000")
    with open("svar_check_results.csv", "w") as f:
        f.write("spec,shock,var,true,median,p16,p84\n")
        for r in rA + rB:
            f.write("%s,%s,%s,%.5f,%.5f,%.5f,%.5f\n" % r)
    with open("svar_check_corr.csv", "w") as f:
        f.write("spec,shock,median_corr,p16,p84\n")
        for r in cA + cB:
            f.write("%s,%s,%.3f,%.3f,%.3f\n" % r)
    for r in rA + rB:
        print("%s %-12s %-15s true %9.4f  median %9.4f  [%9.4f, %9.4f]" % r)
    for r in cA + cB:
        print("%s %-12s corr with true shock: median %.3f [%.3f, %.3f]" % r)
