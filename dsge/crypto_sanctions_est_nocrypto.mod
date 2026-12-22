// =====================================================================
// Bayesian estimation of the nested NO-CRYPTO model (Section 6), for the
// marginal-likelihood comparison.
// With datafile = simdata this is the PARAMETER-RECOVERY TEST on data
// simulated from the calibrated model. For the paper, replace simdata by
// the Russian data set with the same eight observables (see code/README.md).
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
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr 1.0; var me_dls; stderr 10; var me_v; stderr 10;
    var ecc; stderr 0.05; var eh; stderr 0.10;
end;

steady;
check;

varobs dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs share_obs s_obs;

estimated_params;
    // payment rails and crypto market (true values in the simulation in brackets)
    psi2,  gamma_pdf, 0.5,   0.2;     // [0.6]
    phis,  gamma_pdf, 0.08,  0.03;    // [0.10]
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
    stderr me_share, inv_gamma_pdf, 1,    inf;  // [1]
end;

@#ifndef MH
@#define MH = 0
@#endif
estimation(datafile = simdata, mode_compute = 4, mh_replic = @{MH}, mh_nblocks = 2,
           mh_jscale = 0.3, nograph, nodiagnostic, plot_priors = 0);
