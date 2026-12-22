"""Stage 2 of the MCMC: proposal covariance from the stage-1 chains.

Writes mode_stage2.mat with the same mode (xparam1) and hh = inverse of the
covariance of the pooled stage-1 draws (second half of each chain), which Dynare
uses as the proposal covariance (scaled by mh_jscale^2).
"""
import glob
import re
import numpy as np
import scipy.io as sio

RUN = "est_m2_o4_sd10"
draws = []
for k in (1, 2, 3, 4):
    fs = sorted(glob.glob(f"/home/claude/chain{k}/{RUN}/metropolis/{RUN}_mh*_blck1.mat"),
                key=lambda f: int(re.search(r"_mh(\d+)_blck", f).group(1)))
    x = np.vstack([sio.loadmat(f)["x2"] for f in fs])
    draws.append(x[len(x) // 2:])
X = np.vstack(draws)
C = np.cov(X.T)
m = sio.loadmat("/home/claude/chain1/mode_start.mat")
out = {"xparam1": m["xparam1"], "hh": np.linalg.inv(C), "parameter_names": m["parameter_names"], "fval": m["fval"]}
for k in (1, 2, 3, 4):
    sio.savemat(f"/home/claude/chain{k}/mode_stage2.mat", out)
print("draws pooled:", X.shape, " min eig of C:", np.linalg.eigvalsh(C).min())
print("ratio of proposal sd (stage2 / Hessian):",
      np.round(np.sqrt(np.diag(C)) / np.sqrt(np.diag(np.linalg.inv(m["hh"]))), 2))
