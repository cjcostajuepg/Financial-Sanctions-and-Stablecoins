// Monte Carlo recovery test (Online Appendix): estimation on simmc.mat.
// Nested model without crypto: only the parameters that enter its likelihood are estimated;
// the rest are fixed at their true (calibrated) values.
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"
crypto_on = 0;
crypto_x_on = 0;
hh_on = 0;
shocks;
    var es;  stderr 0.03;  var ee;  stderr 0.084; var el;  stderr 0.20;  var ev;  stderr 0.10;
    var ea;  stderr 0.01;  var ey;  stderr 0.02;  var ep;  stderr 0.10;  var em;  stderr 0.0025;
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr 10; var me_dls; stderr 30;
    var me_v; stderr 30; var ecc; stderr 0.10; var eh; stderr 0.10;
end;
steady;
varobs dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs s_obs dpo_obs dlshare_obs dlvol_obs cc_obs share_obs;
estimated_params;
    psi2,  gamma_pdf, 0.5,   0.2;
    phis,  gamma_pdf, 0.08,  0.03;
    stderr es, inv_gamma_pdf, 0.05, inf;
    stderr ee, inv_gamma_pdf, 0.2, inf;
end;
estimation(datafile = simmc, mode_compute = 5, mh_replic = 0, nograph, nodiagnostic, plot_priors = 0, silent_optimizer);
xp = oo_.posterior_mode.parameters; xs = oo_.posterior_mode.shocks_std;
sp = oo_.posterior_std_at_mode.parameters; ss_ = oo_.posterior_std_at_mode.shocks_std;
names = [fieldnames(xp); fieldnames(xs)];
mode_ = [cellfun(@(f) xp.(f), fieldnames(xp)); cellfun(@(f) xs.(f), fieldnames(xs))];
sd_ = [cellfun(@(f) sp.(f), fieldnames(sp)); cellfun(@(f) ss_.(f), fieldnames(ss_))];
ml = oo_.MarginalDensity.LaplaceApproximation;
save('-mat7-binary', 'estmc_out_nc.mat', 'names', 'mode_', 'sd_', 'ml');
