// =====================================================================
// Cryptocurrencies and economic sanctions - non-linear counterfactuals
// Perfect foresight with expectation errors: agents learn each policy
// change only when it happens. Period 1 = 2022Q1. (Section 7)
// Run: dynare crypto_sanctions_pf
// =====================================================================
@#define PF = 1
@#include "crypto_sanctions_core.inc"

initval;
    C = Css; N = Nss; w = wss; Y = Yss; M = Mss; mc = mcss; Pi = 1; R = 1/bet;
    q = qss; X = Xss; b = bbar; Psi = 1; EXR = EXRss;
    taub = taubss; tauc = taucss; om = omss; taubar = taubarss;
    taubx = taubxss; taucx = taucxss; omx = omxss; taubarx = taubarxss;
    p = psi0; Qc = Qcbar; Qx = Qxbar;
    gdp = Css;
    s = sbar; enf = enfbar; ze = log(enfbar/(1-enfbar)); leg = legbar; vol = volbar;
    a = 0; ystar = 0; po = 0;
    dep = 1; cc = ccbar; xh = 0; hc = hh_on*hbar; H = 0; V = Qcbar + Qxbar + thv*hh_on*hbar;
    A = gamA*sbar/(1-rhoA); taua = tau0 + kapa + phia*sbar - gamA*sbar/(1-rhoA); taubxa = taua + kapxa;
    oma = alt_on*exp(-lam*(taua-taubss))/(1 + exp(-lam*(taucss-taubss)) + alt_on*exp(-lam*(taua-taubss)));
    omxa = alt_on*exp(-lam*(taubxa-taubxss))/(1 + exp(-lam*(taucxss-taubxss)) + alt_on*exp(-lam*(taubxa-taubxss)));
    sexo = sbar; enfexo = enfbar; legexo = legbar; volexo = volbar; ccexo = 0;
end;
steady;

// Information sets are built scenario by scenario in run_scenario.m
options_.periods = 120;

// Regime changes are absorbed with a half-life of one quarter
set_param_value('rhos', 0.5);
set_param_value('rhoe', 0.5);
set_param_value('rhol', 0.5);
set_param_value('rhoc', 0.8);

options_.noprint = true;
if ~exist('cf_tag','var'), cf_tag = ''; end

@#ifdef POSTERIOR
// Posterior means from the estimation on Russian data (Section 6), written by
// mcmc_diagnostics.py; the normalizing parameters are recomputed as in the estimation.
// Persistences of the policy states keep the half-life of one quarter used here.
@#ifdef PARAMFILE
// parameters in pm_current.m; tag in the workspace variable pm_tag
pm_current;
cf_tag = ['_' pm_tag];
@#else
posterior_params;
cf_tag = '_posterior';
@#endif
[~, M_.params] = ss_common(oo_.steady_state, oo_.exo_steady_state, M_, options_);
steady;
@#endif
@#ifdef SHM
// Sensitivity to the scale of crypto settlement (referee comment): crypto fees
// recalibrated so that SHM% of import payments and SHX% of export receipts are
// settled in crypto in the post-2022 regime (s = 0.8, enforcement 0.05), at the
// current parametrization (calibration, or posterior if POSTERIOR is defined).
gp_ = @(n) M_.params(strcmp(M_.param_names, n));
om_ = @{SHM}/100; omx_ = @{SHX}/100;
lam_ = gp_('lam'); taub_ = gp_('tau0') + gp_('phis')*0.8; taubx_ = gp_('tau0') + gp_('phisx')*0.8;
rest_ = gp_('delt')*0.05 + gp_('chi')*gp_('volbar');
kap_  = taub_ + log((1-om_)/om_)/lam_ - (gp_('psi0') + rest_);
kapx_ = taubx_ + log((1-omx_)/omx_)/lam_ - (-gp_('psi0') + rest_) - kap_;
set_param_value('kap', kap_); set_param_value('kapx', kapx_);
cf_tag = [cf_tag '_m@{SHM}_x@{SHX}'];
[~, M_.params] = crypto_sanctions_est_steadystate(oo_.steady_state, oo_.exo_steady_state, M_, options_);
steady;
@#endif

@#ifdef LINACC
linacc_run;
@#else
@#ifdef CFALT2
cc_path = [0.3556 0.6951 0.0 0.0 0.0 0.0 0.0 0.7533 0.9 0.8753 0.4842 0.45 0.45 0.3313 0.2152 0.0 0.0 0.0 0.0 0.0];
cf_alt2;
@#else
@#ifdef CFALT
cc_path = [0.3556 0.6951 0.0 0.0 0.0 0.0 0.0 0.7533 0.9 0.8753 0.4842 0.45 0.45 0.3313 0.2152 0.0 0.0 0.0 0.0 0.0];
cf_alt;
@#else
@#ifdef FINONLY
cc_path = [0.3556 0.6951 0.0 0.0 0.0 0.0 0.0 0.7533 0.9 0.8753 0.4842 0.45 0.45 0.3313 0.2152 0.0 0.0 0.0 0.0 0.0];
fin_only;
@#else
@#ifdef DRAWS
cc_path = [0.3556 0.6951 0.0 0.0 0.0 0.0 0.0 0.7533 0.9 0.8753 0.4842 0.45 0.45 0.3313 0.2152 0.0 0.0 0.0 0.0 0.0];
cf_draws;
@#else
counterfactuals;
@#endif
@#endif
@#endif
@#endif
@#endif
