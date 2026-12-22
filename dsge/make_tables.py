"""LaTeX tables for the estimation (main text and Online Appendix)."""
import pandas as pd

DESC = {
    "lam": (r"$\lambda$", "Inverse dispersion of invoice costs"),
    "psi1": (r"$\psi_1$", "Liquidity supply slope"),
    "psi2": (r"$\psi_2$", "Enforcement in liquidity supply"),
    "phis": (r"$\phi$", "Sanction loading, banking rail"),
    "kap": (r"$\kappa$", "User fee, crypto rail"),
    "ds": (r"$d_s$", "Oil discount per unit of $s$"),
    "phipi": (r"$\phi_\pi$", "Taylor rule, inflation"),
    "phiy": (r"$\phi_y$", "Taylor rule, output"),
    "rhos": (r"$\rho_s$", "Persistence, sanctions"),
    "rhoe": (r"$\rho_\pi$", "Persistence, enforcement"),
    "rhol": (r"$\rho_\ell$", "Persistence, legal environment"),
    "rhov": (r"$\rho_{\sigma^2}$", "Persistence, variance index"),
    "rhoa": (r"$\rho_a$", "Persistence, TFP"),
    "rhoy": (r"$\rho_{y^*}$", "Persistence, foreign demand"),
    "rhop": (r"$\rho_{po}$", "Persistence, oil price"),
    "gam1": (r"$\gamma_1$", "Household demand: expected depreciation"),
    "gam2": (r"$\gamma_2$", "Household demand: capital controls"),
    "rhoh": (r"$\rho_h$", "Household demand: partial adjustment"),
    "rhoc": (r"$\rho_{cc}$", "Persistence, capital controls"),
    "hsh": (r"$\bar h/\bar M$", "Household holdings, quarters of imports"),
    "vsh": (r"$v_h$", "Households' share of crypto volume"),
    "es": (r"$\sigma_s$", "s.d., sanctions"),
    "ee": (r"$\sigma_\pi$", "s.d., enforcement"),
    "el": (r"$\sigma_\ell$", "s.d., legal environment"),
    "ev": (r"$\sigma_{\sigma^2}$", "s.d., variance index"),
    "ea": (r"$\sigma_a$", "s.d., TFP"),
    "ey": (r"$\sigma_{y^*}$", "s.d., foreign demand"),
    "ep": (r"$\sigma_{po}$", "s.d., oil price"),
    "em": (r"$\sigma_m$", "s.d., monetary policy"),
    "erp": (r"$\sigma_{rp}$", "s.d., risk premium"),
    "eh": (r"$\sigma_h$", "s.d., household demand"),
    "ecc": (r"$\sigma_{cc}$", "s.d., capital controls"),
    "me_s": (r"$\sigma_{u^s}$", "Meas. error, sanction index"),
    "me_dls": (r"$\sigma_{u^{\Delta\omega}}$", r"Meas. error, A7A5 share (log change, \%)"),
    "me_v": (r"$\sigma_{u^V}$", r"Meas. error, volume (log change, \%)"),
}
PR = {"gamma_pdf": "G", "beta_pdf": "B", "normal_pdf": "N", "inv_gamma_pdf": "IG"}
ORDER = ["lam", "psi1", "psi2", "phis", "kap", "ds", "phipi", "phiy", "gam1", "gam2", "rhoh", "hsh", "vsh",
         "rhos", "rhoe", "rhol", "rhov", "rhoa", "rhoy", "rhop", "rhoc",
         "es", "ee", "el", "ev", "ea", "ey", "ep", "em", "erp", "eh", "ecc", "me_s", "me_dls", "me_v"]


def f(x):
    a = abs(x)
    if a >= 100:
        return f"{x:.0f}"
    if a >= 10:
        return f"{x:.1f}"
    if a >= 1:
        return f"{x:.2f}"
    if a >= 0.1:
        return f"{x:.3f}"
    return f"{x:.4f}"


def full_table():
    d = pd.read_csv("posterior_diagnostics_jac.csv").set_index("param")
    out = []
    for p in ORDER:
        r = d.loc[p]
        sd = "$\\infty$" if r.prior_sd == float("inf") else f(r.prior_sd)
        out.append(f"{DESC[p][0]} & {DESC[p][1]} & {PR[r.prior]}, {f(r.prior_mean)}, {sd} & "
                   f"{f(r.post_mean)} & [{f(r.hpd_lo)}, {f(r.hpd_hi)}] & {r.rhat:.3f} & {r.ess:,.0f} \\\\")
    open("tab_posterior_full.tex", "w").write("\n".join(out) + "\n")


def main_table():
    d = pd.read_csv("posterior_diagnostics_jac.csv").set_index("param")
    out = []
    for p in ["lam", "psi1", "psi2", "phis", "kap", "ds", "gam1", "gam2", "hsh", "vsh", "phipi", "rhos", "rhoe", "es", "ee", "eh"]:
        r = d.loc[p]
        out.append(f"{DESC[p][0]} & {DESC[p][1]} & {f(r.prior_mean)} & {f(r.post_mean)} & [{f(r.hpd_lo)}, {f(r.hpd_hi)}] \\\\")
    open("tab_posterior_main.tex", "w").write("\n".join(out) + "\n")


def mc_table():
    d = pd.read_csv("mc_summary.csv").set_index("par")
    out = []
    for p, r in d.iterrows():
        out.append(f"{DESC[p][0]} & {DESC[p][1]} & {f(r.true)} & {f(r.prior_mean)} & {f(r.mean_mode)} & "
                   f"{f(r.bias)} & {f(r.rmse)} & {r.coverage90:.2f} \\\\")
    open("tab_mc.tex", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    mc_table()
    try:
        full_table()
        main_table()
    except FileNotFoundError:
        pass
    print("ok")
