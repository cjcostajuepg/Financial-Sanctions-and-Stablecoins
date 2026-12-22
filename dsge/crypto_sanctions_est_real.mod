// =====================================================================
// Bayesian estimation (Section 6).
// Estimation on RUSSIAN DATA, 2014Q2-2026Q2 (realdata.mat, built by
// data/build_quarterly_obs.py).
// The steady state and normalizing parameters are recomputed for every
// draw by crypto_sanctions_est_steadystate.m.
// =====================================================================
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"

shocks;
    var es;  stderr 0.03;  var ee;  stderr 0.084; var el;  stderr 0.20;  var ev;  stderr 0.10;
    var ea;  stderr 0.01;  var ey;  stderr 0.02;  var ep;  stderr 0.10;  var em;  stderr 0.0025;
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr 10; var me_dls; stderr 10; var me_v; stderr 10;
    var ecc; stderr 0.05; var eh; stderr 0.10;
end;

steady;
check;

// Russian data, 2014Q2-2026Q2. The crypto share enters as the log change of the
// A7A5 settlement share (2025Q2-2026Q2), with measurement error; the oil price
// as the log change of real Brent; ruble crypto volume on Binance (2020Q1-2024Q1)
// and the capital-control index identify household (financial) crypto demand.
varobs dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs s_obs dpo_obs dlshare_obs dlvol_obs cc_obs share_obs;

estimated_params;
    // payment rails and crypto market (true values in the simulation in brackets)
    lam,   gamma_pdf, 30,    10;      // [40]
    psi1,  gamma_pdf, 0.03,  0.015;   // [0.02]
    psi2,  gamma_pdf, 0.5,   0.2;     // [0.6]
    phis,  gamma_pdf, 0.08,  0.03;    // [0.10]
    kap,   gamma_pdf, 0.04,  0.02;    // user fee, crypto rail
    ds,    beta_pdf,  0.15,  0.08;    // [0.20]
    // monetary policy
    phipi, normal_pdf, 1.7,  0.2;     // [1.5]
    phiy,  gamma_pdf,  0.15, 0.05;    // [0.125]
    // persistence
    rhos, beta_pdf, 0.8, 0.1;  rhoe, beta_pdf, 0.8, 0.1;  rhol, beta_pdf, 0.8, 0.1;
    rhov, beta_pdf, 0.8, 0.1;  rhoa, beta_pdf, 0.8, 0.1;  rhoy, beta_pdf, 0.8, 0.1;
    rhop, beta_pdf, 0.8, 0.1;                              // [all 0.9]
    // standard deviations
    stderr es,  inv_gamma_pdf, 0.05,  inf;   // [0.03]
    stderr ee,  inv_gamma_pdf, 0.2,   inf;   // logits [0.084]
    stderr el,  inv_gamma_pdf, 0.1,   inf;   // [0.20]
    stderr ev,  inv_gamma_pdf, 0.1,   inf;   // [0.10]
    stderr ea,  inv_gamma_pdf, 0.01,  inf;   // [0.01]
    stderr ey,  inv_gamma_pdf, 0.02,  inf;   // [0.02]
    stderr ep,  inv_gamma_pdf, 0.1,   inf;   // [0.10]
    stderr em,  inv_gamma_pdf, 0.005, inf;   // [0.0025]
    stderr erp, inv_gamma_pdf, 0.005, inf;   // [0.005]
    stderr me_s,     inv_gamma_pdf, 0.02, inf;  // [0.02]
    stderr me_dls,   inv_gamma_pdf, 50,   inf;  // A7A5 share, log change (%)
    // household (financial) demand for crypto and capital controls
    gam1,  gamma_pdf, 5,    2.5;
    gam2,  gamma_pdf, 0.5,  0.25;
    rhoh,  beta_pdf,  0.8,  0.1;
    rhoc,  beta_pdf,  0.8,  0.1;
    hsh,   gamma_pdf, 0.25, 0.15;
    vsh,   beta_pdf,  0.5,  0.2;
    stderr eh,   inv_gamma_pdf, 0.1,  inf;
    stderr ecc,  inv_gamma_pdf, 0.1,  inf;
    stderr me_v, inv_gamma_pdf, 30,   inf;  // Binance volume, log change (%)
end;

estimated_params_init;
    stderr es, 0.082;
    stderr ee, 1.0;
    stderr ea, 0.0258;
    stderr ep, 0.1456;
    stderr em, 0.0146;
    stderr erp, 0.103;
    stderr me_s, 0.0088;
    stderr me_dls, 105.758;
    stderr eh, 0.3943;
    stderr me_v, 64.0936;
    psi1, 0.0345;
    psi2, 0.0387;
    phis, 0.1776;
    kap, 0.0338;
    ds, 0.134;
    rhos, 0.9761;
    rhoe, 0.9805;
    rhol, 0.8727;
    rhoa, 0.6785;
    rhop, 0.9705;
    gam1, 5.8068;
    gam2, 0.3434;
    rhoc, 0.7975;
    hsh, 0.7259;
    stderr el, 0.053;
    stderr ev, 0.0461;
    stderr ey, 0.2625;
    stderr ecc, 0.1631;
    lam, 48.8649;
    phipi, 1.0399;
    phiy, 0.1066;
    rhov, 0.8463;
    rhoy, 0.8023;
    rhoh, 0.8135;
    vsh, 0.8363;
end;

@#ifndef MH
@#define MH = 0
@#endif
@#ifndef MC
@#define MC = 5
@#endif
@#ifdef MODEFILE
@#ifndef SEEDMH
@#define SEEDMH = 1
@#endif
@#ifndef NBLK
@#define NBLK = 2
@#endif
set_dynare_seed(@{SEEDMH});
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_real_final, mh_replic = @{MH}, mh_nblocks = @{NBLK},
           mh_jscale = 0.25, nograph, nodiagnostic, plot_priors = 0);
@#else
estimation(datafile = realdata, mode_compute = @{MC}, mh_replic = @{MH}, mh_nblocks = 2,
           mh_jscale = 0.3, nograph, nodiagnostic, plot_priors = 0, optim = ('TolFun', 1e-4));
@#endif

@#if MH > 0
// Historical decomposition at the posterior mean (Section 6): smoothed
// contributions of each shock to GDP, imports, the real exchange rate and the
// crypto share. Saved for figures_hd.py.
shock_decomposition(parameter_set = posterior_mean, nograph) gdp M q om p;
hd = oo_.shock_decomposition; hd_exo = M_.exo_names; hd_endo = M_.endo_names;
hd_ss = oo_.dr.ys; 
pm = oo_.posterior_mean.parameters; pm_names = fieldnames(pm); pm_vals = cellfun(@(f) pm.(f), pm_names);
save('-mat7-binary', 'hd_real.mat', 'hd', 'hd_exo', 'hd_endo', 'hd_ss', 'pm_names', 'pm_vals');
@#endif
