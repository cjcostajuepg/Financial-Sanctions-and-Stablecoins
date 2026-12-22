// =====================================================================
// Bayesian estimation of the nested NO-CRYPTO model (Section 6), for the
// marginal-likelihood comparison.
// Estimation on RUSSIAN DATA, 2014Q2-2026Q2 (realdata.mat, built by
// data/build_quarterly_obs.py).
// The steady state and normalizing parameters are recomputed for every
// draw by crypto_sanctions_est_steadystate.m.
// =====================================================================
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"

// Nested no-crypto economy
crypto_on = 0;
crypto_x_on = 0;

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
    lam, 37; psi1, 0.033; psi2, 0.49; phis, 0.18; ds, 0.12; kap, 0.04; phipi, 1.18; phiy, 0.154;
    rhos, 0.97; rhoe, 0.86; rhol, 0.80; rhov, 0.79; rhoa, 0.83; rhoy, 0.95; rhop, 0.8;
    gam1, 5; gam2, 0.5; rhoh, 0.8; rhoc, 0.8; hsh, 0.25; vsh, 0.5;
    stderr es, 0.084; stderr ee, 0.5; stderr el, 0.10; stderr ev, 0.12; stderr ea, 0.02;
    stderr ey, 0.41; stderr ep, 0.15; stderr em, 0.016; stderr erp, 0.13; stderr me_s, 0.015;
    stderr me_dls, 150; stderr eh, 0.3; stderr ecc, 0.15; stderr me_v, 70;
end;

@#ifndef MH
@#define MH = 0
@#endif
@#ifndef MC
@#define MC = 5
@#endif
estimation(datafile = realdata, mode_compute = @{MC}, mh_replic = @{MH}, mh_nblocks = 2,
           mh_jscale = 0.3, nograph, nodiagnostic, plot_priors = 0);
