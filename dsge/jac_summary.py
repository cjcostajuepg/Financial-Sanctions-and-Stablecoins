"""Convergence of the reparametrized RWMH with the Jacobian-corrected prior (Block 2)."""
import numpy as np, scipy.io as sio, pandas as pd
C = [sio.loadmat(f"/home/claude/jacmh/jac_chain{c}.mat") for c in (1, 2, 3, 4)]
names = [str(n[0]) for n in C[0]["names"].ravel()]
X = [c["X"][len(c["X"])//2:] for c in C]
def rhat_ess(xs):
    m = np.array([x.mean() for x in xs]); v = np.array([x.var(ddof=1) for x in xs]); n = len(xs[0])
    W = v.mean(); B = n*m.var(ddof=1); var = (n-1)/n*W + B/n; rh = np.sqrt(var/W)
    # ESS from initial positive autocorrelations, pooled
    ess = 0
    for x in xs:
        x = x - x.mean(); f = np.fft.rfft(x, 2*len(x)); ac = np.fft.irfft(f*np.conj(f))[:len(x)]; ac /= ac[0]
        s = 0
        for k in range(1, len(ac)-1, 2):
            if ac[k] + ac[k+1] < 0: break
            s += ac[k] + ac[k+1]
        ess += len(x)/(1 + 2*s)
    return rh, ess
rows = []
for j, nm in enumerate(names):
    rh, ess = rhat_ess([x[:, j] for x in X])
    rows.append(dict(param=nm, rhat=rh, ess=ess, median=np.median(np.concatenate([x[:, j] for x in X]))))
d = pd.DataFrame(rows); d.to_csv("/home/claude/dsge/jac_convergence.csv", index=False)
print("acceptance:", [round(float(np.ravel(c["acc"])[0])/len(c["X"]), 3) for c in C])
print("R-hat > 1.1:", (d.rhat > 1.1).sum(), "of", len(d), "; max", d.rhat.max().round(3), d.param[d.rhat.idxmax()])
print(d[d.param.isin(["lam", "omt", "phis", "vsh", "psi1"])].round(3).to_string())
io = names.index("omt")
for i, x in enumerate(X): print("chain", i+1, "omt 5/50/95:", np.percentile(x[:, io], [5, 50, 95]).round(3))
al = np.concatenate([x[:, io] for x in X]); print("pooled omt:", np.percentile(al, [5, 50, 95]).round(3), "share > 0.7:", (al > 0.7).mean().round(3))
