"""Writes pm_<run>.m with the structural parameters at the mode of an estimation run."""
import sys
import numpy as np
import scipy.io as sio

KEEP = ["lam", "psi1", "psi2", "phis", "kap", "ds", "phipi", "phiy", "gam1", "gam2", "rhoh", "rhoc", "hsh", "vsh"]
for run in sys.argv[1:]:
    m = sio.loadmat(f"mode_{run}.mat")
    nm = [str(np.squeeze(x)) for x in np.squeeze(m["nm"])]
    vm = np.squeeze(m["vm"])
    with open(f"pm_{run.replace('est_', '')}.m", "w") as f:
        f.write(f"% mode of {run}\n")
        for k in KEEP:
            f.write(f"set_param_value('{k}', {vm[nm.index(k)]:.8g});\n")
    print(run, float(np.squeeze(m["ml"])))
