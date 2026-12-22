// Estimation of M1 or M2 on simsel.mat (posterior mode, Laplace density).
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"
@#if MODEL < 2
crypto_on = 0;
crypto_x_on = 0;
@#endif
shocks;
    var es;  stderr 0.03;  var ee;  stderr 0.084; var el;  stderr 0.20;  var ev;  stderr 0.10;
    var ea;  stderr 0.01;  var ey;  stderr 0.02;  var ep;  stderr 0.10;  var em;  stderr 0.0025;
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr 10; var me_dls; stderr 30;
    var me_v; stderr 30; var ecc; stderr 0.10; var eh; stderr 0.10;
end;
steady;
varobs dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs s_obs dpo_obs cc_obs dlvol_obs;
estimated_params;
@#if MODEL == 2
    lam,   gamma_pdf, 30,    10;
    kap,   gamma_pdf, 0.04,  0.02;
    vsh,   beta_pdf,  0.5,   0.2;
@#endif
    psi1,  gamma_pdf, 0.03,  0.015;
    psi2,  gamma_pdf, 0.5,   0.2;
    phis,  gamma_pdf, 0.08,  0.03;
    gam1,  gamma_pdf, 5,     2.5;
    gam2,  gamma_pdf, 0.5,   0.25;
    stderr es, inv_gamma_pdf, 0.05, inf;
    stderr ee, inv_gamma_pdf, 0.2,  inf;
    stderr eh, inv_gamma_pdf, 0.1,  inf;
    stderr me_v, inv_gamma_pdf, 30, inf;
end;
estimation(datafile = simsel, mode_compute = 5, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0, silent_optimizer);
ml = oo_.MarginalDensity.LaplaceApproximation;
save('-mat7-binary', ['sel_' M_.fname '.mat'], 'ml');
