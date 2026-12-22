"""Ajuste 2: inputs for RWMH on M3/M4 reparametrized by steady-state shares of import payments
(omat for the alternative; omt for crypto in M4), with the gamma priors on kapa and kap kept
through the Jacobian. Proposal covariance from the adaptive runs mapped to the new coordinates;
four dispersed starting points per model."""
import numpy as np, scipy.io as sio
C = dict(tau0=0.01, sbar=0.8, cst=0.03 + 0.5*0.05 + 0.03*1.0)
OUT = "/home/claude/jac2/"
def shares(v):
    taub = C["tau0"] + v["phis"]*C["sbar"]; A = v["gamA"]*C["sbar"]/(1 - v["rhoA"])
    taua = C["tau0"] + v["kapa"] + v["phia"]*C["sbar"] - A
    Ea = np.exp(-v["lam"]*(taua - taub)); Ec = np.exp(-v["lam"]*(v["kap"] + C["cst"] - taub)) if "kap" in v else 0*Ea
    den = 1 + Ea + Ec; return Ec/den, Ea/den
def kaps(v, oc, oa):
    taub = C["tau0"] + v["phis"]*C["sbar"]; A = v["gamA"]*C["sbar"]/(1 - v["rhoA"]); ob = 1 - oc - oa
    kapa = taub - np.log(oa/ob)/v["lam"] - C["tau0"] - v["phia"]*C["sbar"] + A
    kap = taub - np.log(np.maximum(oc, 1e-12)/ob)/v["lam"] - C["cst"]
    return kap, kapa
for m, f, starts in (("m4", "/home/claude/alt_m4/amh_m4b.mat", [(0.05, 0.30), (0.10, 0.55), (0.18, 0.40), (0.07, 0.65)]),
                     ("m3", "/home/claude/alt_m3/amh_m3b.mat", [(0, 0.20), (0, 0.35), (0, 0.50), (0, 0.70)])):
    d = sio.loadmat(f); X = d["X"]; names = [str(n[0]) for n in d["names"].ravel()]; X = X[len(X)//2:]
    v = {n: X[:, i] for i, n in enumerate(names)}; oc, oa = shares(v)
    Y = X.copy(); Y[:, names.index("kapa")] = oa
    if m == "m4": Y[:, names.index("kap")] = oc
    print(m, "omat", np.percentile(oa, [5, 50, 95]).round(3), "omt", np.percentile(oc, [5, 50, 95]).round(3))
    np.savetxt(OUT + f"{m}_propcov.csv", np.cov(Y.T), delimiter=",")
    rng = np.random.default_rng(3); S = []
    for k, (tc, ta) in enumerate(starts):
        for _ in range(500):
            j = rng.integers(len(Y)); y = Y[j].copy(); w = {n: X[j, i] for i, n in enumerate(names)}
            kp, ka = kaps(w, tc, ta)
            if ka > 0.002 and (m == "m3" or kp > 0.002): break
        else: raise SystemExit(f"no admissible start {m} {tc} {ta}")
        y[names.index("kapa")] = ta
        if m == "m4": y[names.index("kap")] = tc
        S.append(y); print(" start", k+1, tc, ta, "kap", round(float(kp), 4), "kapa", round(float(ka), 4))
    np.savetxt(OUT + f"{m}_starts.csv", np.array(S), delimiter=",")
    open(OUT + f"{m}_names.txt", "w").write(",".join(n.replace("kapa", "omat") if n == "kapa" else ("omt" if n == "kap" else n) for n in names))
