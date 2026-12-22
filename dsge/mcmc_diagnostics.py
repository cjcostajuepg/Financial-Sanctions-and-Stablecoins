"""Convergence diagnostics and prior-posterior plots for the estimation on Russian data.

Reads the Metropolis-Hastings draws saved by Dynare in
crypto_sanctions_est_real/metropolis/, drops the first half of each chain, and reports
for each parameter the posterior mean, 90% HPD interval, the potential scale reduction
factor (split R-hat, Gelman et al. 2013) and the effective sample size.
"""
import glob
import re

import numpy as np
import pandas as pd
import scipy.io as sio
import scipy.stats as st
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, INK2, GRID, BLUE, ORANGE = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 8.5, "axes.titleweight": "bold"})
DIRS = [f"../chain{k}/" for k in (1, 2, 3, 4)]
RUN = "est_m2_o4_sd10"


SYM = {"lam": r"$\lambda$", "psi1": r"$\psi_1$", "psi2": r"$\psi_2$", "phis": r"$\phi$", "kap": r"$\kappa$",
       "ds": r"$d_s$", "phipi": r"$\phi_\pi$", "phiy": r"$\phi_y$", "rhos": r"$\rho_s$", "rhoe": r"$\rho_\pi$",
       "rhol": r"$\rho_\ell$", "rhov": r"$\rho_{\sigma^2}$", "rhoa": r"$\rho_a$", "rhoy": r"$\rho_{y^*}$",
       "rhop": r"$\rho_{po}$", "gam1": r"$\gamma_1$", "gam2": r"$\gamma_2$", "rhoh": r"$\rho_h$",
       "rhoc": r"$\rho_{cc}$", "hsh": r"$\bar h/\bar M$", "vsh": r"$v_h$"}


def load_chains():
    """One chain per directory (two independent runs with different seeds)."""
    out = []
    for root in DIRS:
        files = glob.glob(root + f"{RUN}/metropolis/{RUN}_mh*_blck1.mat")
        files = sorted(files, key=lambda f: int(re.search(r"_mh(\d+)_blck", f).group(1)))
        if files:
            out.append(np.vstack([sio.loadmat(f)["x2"] for f in files]))
    return out


def names_from_log():
    """Parameter names in Dynare's order (estimated_params block of the .mod file)."""
    txt = "\n".join(l for l in open("est_body.inc").read().splitlines() if not l.strip().startswith("@#"))
    blk = txt[txt.index("estimated_params;"):txt.index("end;", txt.index("estimated_params;"))]
    names, priors = [], []
    for line in blk.splitlines():
        line = line.split("//")[0].strip()
        if not line or line.startswith("estimated_params"):
            continue
        for part in [p.strip() for p in line.split(";") if p.strip()]:
            tok = [t.strip() for t in part.split(",")]
            nm = tok[0].replace("stderr ", "")
            names.append((nm, tok[0].startswith("stderr")))
            priors.append((tok[1], float(tok[2]), float(tok[3]) if tok[3] != "inf" else np.inf))
    # Dynare orders: shocks' stderr first, then parameters
    sh = [(n, p) for (n, s), p in zip(names, priors) if s]
    pa = [(n, p) for (n, s), p in zip(names, priors) if not s]
    return [n for n, _ in sh] + [n for n, _ in pa], dict(sh + pa)


def hpd(x, a=0.90):
    x = np.sort(x)
    n = len(x)
    k = int(np.floor(a * n))
    w = x[k:] - x[:n - k]
    i = np.argmin(w)
    return x[i], x[i + k]


def ess(x):
    """Effective sample size from the autocorrelations (initial positive sequence)."""
    n = len(x)
    x = x - x.mean()
    f = np.fft.fft(x, 2 * n)
    ac = np.real(np.fft.ifft(f * np.conj(f)))[:n] / (np.arange(n, 0, -1) * x.var())
    s = 0.0
    for t in range(1, n - 1, 2):
        p = ac[t] + ac[t + 1]
        if p < 0:
            break
        s += p
    return n / (1 + 2 * s)


def prior_pdf(kind, mean, sd, x):
    if kind == "gamma_pdf":
        k = (mean / sd) ** 2
        return st.gamma.pdf(x, a=k, scale=sd ** 2 / mean)
    if kind == "beta_pdf":
        c = mean * (1 - mean) / sd ** 2 - 1
        return st.beta.pdf(x, mean * c, (1 - mean) * c)
    if kind == "normal_pdf":
        return st.norm.pdf(x, mean, sd)
    return None


def main():
    chains = load_chains()
    names, priors = names_from_log()
    kept = [c[len(c) // 2:] for c in chains]
    rows = []
    for j, n in enumerate(names):
        cs = [c[:, j] for c in kept]
        halves = []
        for c in cs:
            h = len(c) // 2
            halves += [c[:h], c[h:2 * h]]
        L = min(len(h) for h in halves)
        H = np.array([h[:L] for h in halves])
        W = H.var(axis=1, ddof=1).mean()
        B = L * H.mean(axis=1).var(ddof=1)
        rhat = np.sqrt(((L - 1) / L * W + B / L) / W)
        allx = np.concatenate(cs)
        lo, hi = hpd(allx)
        rows.append(dict(param=n, prior=priors[n][0], prior_mean=priors[n][1], prior_sd=priors[n][2],
                         post_mean=allx.mean(), hpd_lo=lo, hpd_hi=hi, rhat=rhat,
                         ess=sum(ess(c) for c in cs)))
    df = pd.DataFrame(rows)
    df.to_csv("posterior_diagnostics.csv", index=False)
    pd.set_option("display.width", 160)
    print(df.round(4).to_string())
    print("draws per chain:", [len(c) for c in chains], "kept:", [len(c) for c in kept])
    # posterior means and random draws of the structural parameters for the counterfactuals
    keep = ["lam", "psi1", "psi2", "phis", "kap", "ds", "phipi", "phiy",
            "gam1", "gam2", "rhoh", "rhoc", "hsh", "vsh"]
    allk = np.vstack(kept)
    with open("posterior_params.m", "w") as f:
        f.write("% Posterior means (written by mcmc_diagnostics.py)\n")
        for n in keep:
            f.write(f"set_param_value('{n}', {allk[:, names.index(n)].mean():.6g});\n")
    rng = np.random.default_rng(20261214)
    idx = rng.choice(len(allk), size=1000, replace=False)
    pd.DataFrame(allk[idx][:, [names.index(n) for n in keep]], columns=keep).to_csv(
        "posterior_draws.csv", index=False)
    # prior-posterior figure for the structural parameters
    show = [n for n in names if priors[n][0] in ("gamma_pdf", "beta_pdf", "normal_pdf")]
    ncol = 5
    nrow = int(np.ceil(len(show) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(7.4, 1.45 * nrow))
    for ax, n in zip(axes.flat, show):
        j = names.index(n)
        x = np.concatenate([c[:, j] for c in kept])
        ax.hist(x, bins=40, density=True, color=BLUE, alpha=0.85, label="Posterior")
        lo, hi = np.percentile(x, [0.5, 99.5])
        k, m, s = priors[n]
        g = np.linspace(min(lo, m - 2.5 * s), max(hi, m + 2.5 * s), 300)
        g = g[g > 0] if k != "normal_pdf" else g
        if k == "beta_pdf":
            g = g[g < 1]
        ax.plot(g, prior_pdf(k, m, s, g), color=ORANGE, lw=1.3, label="Prior")
        ax.set_title(SYM.get(n, n), loc="left")
        ax.set_yticks([])
    for ax in list(axes.flat)[len(show):]:
        ax.axis("off")
    h, l = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig("fig_prior_posterior.pdf", bbox_inches="tight")
    fig.savefig("fig_prior_posterior.png", dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
