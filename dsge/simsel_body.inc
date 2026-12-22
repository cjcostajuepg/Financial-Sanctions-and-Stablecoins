// Monte Carlo for the model comparison (Online Appendix): data from M1 (financial
// demand only) or M2 (full model), 49 quarters, common observables and the
// missing-data pattern of the Russian sample. Set by simsel_m*.mod: MODEL, SEED.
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
set_dynare_seed(@{SEED});
stoch_simul(order=1, periods=249, drop=200, irf=0, nograph, noprint)
    dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs s_obs dpo_obs cc_obs dlvol_obs;
simsel_post;
