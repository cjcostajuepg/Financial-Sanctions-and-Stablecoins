"""Draws for the paired counterfactuals of M4 (share coordinates): CSV with the structural
parameters, omt, omat, repar = 2, alt_on = 1 and the chain; and pm_current.m at the median.
usage: cf_alt2_prep.py <source: chains|amh> <draws per chain> <outdir>"""
import sys, numpy as np, scipy.io as sio, pandas as pd, glob
src, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
keep = ["lam","psi1","psi2","phis","omt","ds","phipi","phiy","gam1","gam2","rhoh","rhoc","hsh","vsh","omat","kapxa","phia","gamA","rhoA"]
frames = []
if src == "chains" or src.startswith("/"):
    for f in sorted(glob.glob((src if src.startswith("/") else "/home/claude/jac2") + "/m4_chain*.mat")):
        c = int(f[-5]); d = sio.loadmat(f); X = d["X"]; names = [str(x[0]) for x in d["names"].ravel()]
        X = X[len(X)//2:]; idx = np.linspace(0, len(X)-1, n).astype(int)
        df = pd.DataFrame(X[idx], columns=names)[keep]; df["chain"] = c; frames.append(df)
else:
    sys.path.insert(0, "/home/claude/dsge"); exec(open("/home/claude/dsge/jac2_prep.py").read().split("for m, f, starts")[0])
    d = sio.loadmat("/home/claude/alt_m4/amh_m4b.mat"); X = d["X"]; names = [str(x[0]) for x in d["names"].ravel()]
    X = X[len(X)//2:]; idx = np.linspace(0, len(X)-1, n).astype(int); v = {k: X[idx, i] for i, k in enumerate(names)}
    oc, oa = shares(v); df = pd.DataFrame(X[idx], columns=names); df["omt"] = oc; df["omat"] = oa; df = df[keep]; df["chain"] = 0; frames.append(df)
D = pd.concat(frames); D["repar"] = 2; D["alt_on"] = 1
cols = keep + ["repar", "alt_on", "chain"]; D[cols].to_csv(out + "/draws.csv", index=False)
med = D[keep].median()
with open(out + "/pm_current.m", "w") as f:
    f.write("% M4 posterior median, share coordinates\nset_param_value('alt_on', 1);\nset_param_value('repar', 2);\n")
    for k in keep: f.write(f"set_param_value('{k}', {med[k]:.8g});\n")
D[cols].median().to_frame().T.assign(chain=0).to_csv(out + "/median.csv", index=False)
print(D.shape)
