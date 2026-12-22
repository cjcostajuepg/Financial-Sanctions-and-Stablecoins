"""Block 2 (Online Appendix): RWMH on the model reparametrized by the steady-state crypto
share omt, with the original gamma prior on kap kept through the Jacobian. Prepares the
proposal covariance (pooled baseline draws, kap -> omt) and dispersed starting points."""
import glob, re, numpy as np, scipy.io as sio
IK, ILAM, IPHIS = 18, 14, 17
tau0, sbar, psi0, delt, enfbar, chi, volbar = 0.01, 0.8, 0.03, 0.5, 0.05, 0.03, 1.0
def chain(k):
    run = "est_m2_o4_sd10"; folder = f"/home/claude/chain{k}"
    fs = sorted(glob.glob(f"{folder}/{run}/metropolis/{run}_mh*_blck1.mat"), key=lambda f: int(re.search(r"_mh(\d+)_blck", f).group(1)))
    x = np.vstack([sio.loadmat(f)["x2"] for f in fs]); return x[len(x)//2:]
def to_omt(x):
    y = x.copy(); taub = tau0 + x[:, IPHIS]*sbar; tauc = x[:, IK] + psi0 + delt*enfbar + chi*volbar
    y[:, IK] = 1/(1 + np.exp(-x[:, ILAM]*(taub - tauc))); return y
C = {k: to_omt(chain(k)) for k in (1, 2, 3, 4)}
X = np.vstack(list(C.values()))
print("omt by chain:", {k: np.round(np.percentile(v[:, IK], [5, 50, 95]), 3).tolist() for k, v in C.items()})
S = np.cov(X.T); np.savetxt("/home/claude/jacmh/propcov.csv", S, delimiter=",")
rng = np.random.default_rng(5)
# overdispersed starts: pooled draws with steady-state shares near 0.35, 0.5, 0.8 and 0.92
starts = np.vstack([X[np.argmin(np.abs(X[:, IK] - t))] for t in (0.35, 0.5, 0.8, 0.92)])
np.savetxt("/home/claude/jacmh/starts.csv", starts, delimiter=",")
print(starts[:, [ILAM, IK]].round(3))
