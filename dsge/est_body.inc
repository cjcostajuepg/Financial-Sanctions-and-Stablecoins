// =====================================================================
// Bayesian estimation on Russian data, 2014Q2-2026Q2 (Section 6).
// Included by the est_*.mod files, which set:
//   MODEL = 2 full model, 1 financial demand only (no commercial use), 0 no crypto
//   OBS   = 1 macro + sanctions + premium + oil + capital controls
//           2 + Binance volume;  3 + A7A5 share changes;  4 + external level moment
//   MESD  = s.d. of the error on the external level moment (pp)
// =====================================================================
@#ifndef ALT
@#define ALT = 0
@#endif
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"
@#if MODEL < 2
crypto_on = 0;
crypto_x_on = 0;
@#endif
@#if MODEL < 1
hh_on = 0;
@#endif
@#ifdef REPAR
repar = 1;
@#endif
@#if ALT == 1
alt_on = 1;
@#endif
@#ifdef REPAR2
repar = 2;
@#endif
@#ifdef MEAS
// measurement sensitivity: intercept and slope of the observed log-odds
a0m = @{A0M}; a1m = @{A1M}; a0x = @{A0X}; a1x = @{A1X};
@#endif

shocks;
    var es;  stderr 0.03;  var ee;  stderr 0.084; var el;  stderr 0.20;  var ev;  stderr 0.10;
    var ea;  stderr 0.01;  var ey;  stderr 0.02;  var ep;  stderr 0.10;  var em;  stderr 0.0025;
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr @{MESD}; var me_dls; stderr 10; var me_v; stderr 10;
    var ecc; stderr 0.05; var eh; stderr 0.10;
end;

steady;
check;

varobs dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs s_obs dpo_obs cc_obs
@#if ALT == 1
    alt_obs altx_obs
@#endif
@#if OBS >= 2
    dlvol_obs
@#endif
@#if OBS >= 3
    dlshare_obs
@#endif
@#if OBS >= 4
    share_obs
@#endif
;

estimated_params;
@#if MODEL == 2 || ALT == 1
    lam,   gamma_pdf, 30,    10;
@#endif
@#if ALT == 1
    // conventional alternative rail (M3, M4)
@#ifdef REPAR2
    omat,  uniform_pdf, , , 0.001, 0.999;
@#else
    kapa,  gamma_pdf, 0.04,  0.02;
@#endif
    phia,  gamma_pdf, 0.02,  0.01;
    kapxa, normal_pdf, 0,    0.02;
    gamA,  gamma_pdf, 0.003, 0.0015;
    rhoA,  beta_pdf,  0.85,  0.05;
    stderr eA,     inv_gamma_pdf, 0.002, inf;
    stderr me_alt,  inv_gamma_pdf, 10, inf;
    stderr me_altx, inv_gamma_pdf, 10, inf;
@#endif
@#if MODEL >= 1
    psi1,  gamma_pdf, 0.03,  0.015;
@#endif
    psi2,  gamma_pdf, 0.5,   0.2;
    phis,  gamma_pdf, 0.08,  0.03;
@#if MODEL == 2
@#ifdef REPAR2
    omt,   uniform_pdf, , , 0.001, 0.999;   // corrected to the prior of kap in jac2_target.m
@#else
@#ifdef REPAR
    omt,   beta_pdf,  0.5,   0.25;    // steady-state crypto share of import payments
@#else
    kap,   gamma_pdf, 0.04,  0.02;
@#endif
@#endif
@#endif
    ds,    beta_pdf,  0.15,  0.08;
    phipi, normal_pdf, 1.7,  0.2;
    phiy,  gamma_pdf,  0.15, 0.05;
    rhos, beta_pdf, 0.8, 0.1;
    rhoe, beta_pdf, 0.8, 0.1;
    rhol, beta_pdf, 0.8, 0.1;
@#if MODEL == 2
    rhov, beta_pdf, 0.8, 0.1;
@#endif
    rhoa, beta_pdf, 0.8, 0.1;
    rhoy, beta_pdf, 0.8, 0.1;
    rhop, beta_pdf, 0.8, 0.1;
    stderr es,  inv_gamma_pdf, 0.05,  inf;
    stderr ee,  inv_gamma_pdf, 0.2,   inf;   // logits
    stderr el,  inv_gamma_pdf, 0.1,   inf;
@#if MODEL == 2
    stderr ev,  inv_gamma_pdf, 0.1,   inf;
@#endif
    stderr ea,  inv_gamma_pdf, 0.01,  inf;
    stderr ey,  inv_gamma_pdf, 0.02,  inf;
    stderr ep,  inv_gamma_pdf, 0.1,   inf;
    stderr em,  inv_gamma_pdf, 0.005, inf;
    stderr erp, inv_gamma_pdf, 0.005, inf;
    stderr me_s,     inv_gamma_pdf, 0.02, inf;
@#if OBS >= 3
    stderr me_dls,   inv_gamma_pdf, 50,   inf;
@#endif
@#if MODEL >= 1
    gam1,  gamma_pdf, 5,    2.5;
@#endif
@#if MODEL >= 1
    gam2,  gamma_pdf, 0.5,  0.25;
@#endif
@#if MODEL >= 1
    rhoh,  beta_pdf,  0.8,  0.1;
@#endif
    rhoc,  beta_pdf,  0.8,  0.1;
@#if MODEL >= 1
    hsh,   gamma_pdf, 0.25, 0.15;
@#endif
@#if MODEL == 2
    vsh,   beta_pdf,  0.5,  0.2;
@#endif
@#if MODEL >= 1
    stderr eh,   inv_gamma_pdf, 0.1,  inf;
@#endif
    stderr ecc,  inv_gamma_pdf, 0.1,  inf;
@#if OBS >= 2
    stderr me_v, inv_gamma_pdf, 30,   inf;
@#endif
end;

estimated_params_init;
@#if ALT == 1
@#if MODEL < 2
    lam, 31.062;
@#endif
    kapxa, 0; phia, 0.02;
@#ifdef REPAR2
    omat, 0.35;
@#else
    kapa, 0.0377;
@#endif
    gamA, 0.0033; rhoA, 0.85;
    stderr eA, 0.002; stderr me_alt, 10; stderr me_altx, 10;
@#endif
    stderr es, 0.0880563;
    stderr ee, 1;
    stderr el, 0.111385;
@#if MODEL == 2
    stderr ev, 0.0877044;
@#endif
    stderr ea, 0.0304546;
    stderr ey, 0.303279;
    stderr ep, 0.148797;
    stderr em, 0.0145805;
    stderr erp, 0.118214;
    stderr me_s, 0.012859;
@#if OBS >= 3
    stderr me_dls, 143.526;
@#endif
@#if MODEL >= 1
    stderr eh, 0.323112;
@#endif
    stderr ecc, 0.16828;
@#if OBS >= 2
    stderr me_v, 74.0249;
@#endif
@#if MODEL == 2
    lam, 31.062;
@#endif
@#if MODEL >= 1
    psi1, 0.0582677;
@#endif
    psi2, 0.17005;
    phis, 0.117517;
@#if MODEL == 2
@#ifdef REPAR2
    omt, 0.13;
@#else
@#ifdef REPAR
    omt, 0.55;
@#else
    kap, 0.0318527;
@#endif
@#endif
@#endif
    ds, 0.144953;
    phipi, 1.01612;
    phiy, 0.129917;
    rhos, 0.954171;
    rhoe, 0.986533;
    rhol, 0.824642;
@#if MODEL == 2
    rhov, 0.799701;
@#endif
    rhoa, 0.624915;
    rhoy, 0.814403;
    rhop, 0.896878;
@#if MODEL >= 1
    gam1, 4.83993;
@#endif
@#if MODEL >= 1
    gam2, 0.407276;
@#endif
@#if MODEL >= 1
    rhoh, 0.841371;
@#endif
    rhoc, 0.789295;
@#if MODEL >= 1
    hsh, 0.516048;
@#endif
@#if MODEL == 2
    vsh, 0.827604;
@#endif
end;

@#ifndef MH
@#define MH = 0
@#endif
@#ifdef SMOOTH
// smoothed adaptation shocks at a given parameter vector (mode_start.mat)
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_start, mh_replic = 0, smoother, nograph, nodiagnostic, plot_priors = 0) A oma;
eA_smooth = oo_.SmoothedShocks.eA; A_smooth = oo_.SmoothedVariables.A;
save('-mat7-binary', 'smoothed_eA.mat', 'eA_smooth', 'A_smooth');
@#else
@#ifdef JAC2
// Ajuste 2: share coordinates with the Jacobian-corrected prior (jac2_rwmh.m)
estimation(datafile = realdata, mode_compute = 0, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
jac2_rwmh;
@#else
@#ifdef AMH
// adaptive RWMH from the posterior mode (amh.m)
@#ifdef AMHMODE
estimation(datafile = realdata, mode_compute = 0, mode_file = @{AMHMODE}, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
@#else
estimation(datafile = realdata, mode_compute = 0, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
@#endif
amh;
@#else
@#ifdef JACMH
// Block 2: RWMH with the Jacobian-corrected prior (jac_rwmh.m)
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_start, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
jac_rwmh;
@#else
@#ifdef KERNEL
// log posterior kernel at given parameter vectors (bridge sampling)
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_start, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
kernel_eval;
@#else
@#ifdef SMC
// Sequential Monte Carlo (Herbst and Schorfheide 2014): tempered posterior and log marginal density
estimation(datafile = realdata, mode_compute = 0, posterior_sampling_method = 'hssmc',
           posterior_sampler_options = ('particles', @{NP}, 'steps', @{NS}, 'lambda', 2),
           nograph, nodiagnostic, plot_priors = 0);
smc_mdd = oo_.MarginalDensity.hssmc;
save('-mat7-binary', ['smc_' M_.fname '.mat'], 'smc_mdd');
@#else
@#ifdef HDMODE
// historical decomposition at the posterior mode (Section 6): value added, imports,
// the premium, total crypto volume and the crypto share
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_start, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0);
shock_decomposition(parameter_set = posterior_mode, nograph) gdp M p V om;
hd = oo_.shock_decomposition; hd_exo = M_.exo_names; hd_endo = M_.endo_names; hd_ss = oo_.dr.ys;
save('-mat7-binary', 'hd_real.mat', 'hd', 'hd_exo', 'hd_endo', 'hd_ss');
@#else
@#ifdef MODEFILE
set_dynare_seed(@{SEEDMH});
estimation(datafile = realdata, mode_compute = 0, mode_file = mode_start, mh_replic = @{MH}, mh_nblocks = 1,
           mh_jscale = @{JSCALE}, mh_init_scale_factor = @{INITSCALE}, nograph, nodiagnostic, plot_priors = 0);
@#else
@#ifndef MC
@#define MC = 5
@#endif
estimation(datafile = realdata, mode_compute = @{MC}, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0
@#if MC == 5
           , optim = ('TolFun', 1e-4)
@#endif
@#if MC == 6
           , optim = ('nclimb-mh', 20000, 'ncov-mh', 20000, 'nscale-mh', 10000, 'NumberOfMh', 2)
@#endif
           );
xm = oo_.posterior_mode; nm = [fieldnames(xm.parameters); fieldnames(xm.shocks_std)];
vm = [cellfun(@(f) xm.parameters.(f), fieldnames(xm.parameters)); cellfun(@(f) xm.shocks_std.(f), fieldnames(xm.shocks_std))];
ml = oo_.MarginalDensity.LaplaceApproximation;
save('-mat7-binary', ['mode_' M_.fname '.mat'], 'nm', 'vm', 'ml');
@#endif
@#endif
@#endif
@#endif
@#endif
@#endif
@#endif
@#endif
