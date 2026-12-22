"""Convergence of the M3/M4 chains in share coordinates: split R-hat and ESS for every
parameter, the shares by chain, and implied fees."""
import sys, numpy as np, pandas as pd, scipy.io as sio
sys.path.insert(0, "/home/claude/dsge"); from jac_summary import rhat_ess
m = sys.argv[1]; d = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/jac2"
C = [sio.loadmat(f"{d}/{m}_chain{c}.mat") for c in (1, 2, 3, 4)]
names = [str(n[0]) for n in C[0]["names"].ravel()]; X = [c["X"][len(c["X"])//2:] for c in C]
rows = []
for j, nm in enumerate(names):
    rh, ess = rhat_ess([x[:, j] for x in X]); rows.append(dict(param=nm, rhat=rh, ess=ess, median=np.median(np.concatenate([x[:, j] for x in X]))))
r = pd.DataFrame(rows); r.to_csv(f"/home/claude/dsge/j2_conv_{m}.csv", index=False)
print(m, "acceptance", [round(float(np.ravel(c["acc"])[0])/len(c["X"]), 3) for c in C])
print("R-hat > 1.1:", (r.rhat > 1.1).sum(), "of", len(r), "max", r.rhat.max().round(3), r.param[r.rhat.idxmax()], "| ESS min", r.ess.min().round(0), r.param[r.ess.idxmin()])
for nm in ("omt", "omat", "lam", "rhoA", "gamA"):
    if nm in names:
        j = names.index(nm); print(nm, r.loc[j, ["rhat", "ess"]].round(3).tolist(), [np.percentile(x[:, j], [5, 50, 95]).round(3).tolist() for x in X])
print("mean log kernel by chain", [round(float(c["LP"].ravel()[len(c["LP"].ravel())//2:].mean()), 1) for c in C])
