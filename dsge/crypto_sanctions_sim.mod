// Simulates 68 quarters of the eight observables from the calibrated model
// (same length as 2010Q1-2026Q4). Used ONLY for the parameter-recovery test.
@#define PF = 0
@#define EST = 1
@#include "crypto_sanctions_core.inc"

shocks;
    var es;  stderr 0.03;  var ee;  stderr 0.084; var el;  stderr 0.20;  var ev;  stderr 0.10;
    var ea;  stderr 0.01;  var ey;  stderr 0.02;  var ep;  stderr 0.10;  var em;  stderr 0.0025;
    var erp; stderr 0.005; var me_s; stderr 0.02; var me_share; stderr 1.0; var me_dls; stderr 10; var me_v; stderr 10;
    var ecc; stderr 0.05; var eh; stderr 0.10;
end;

steady;
check;
set_dynare_seed(20261214);
stoch_simul(order=1, periods=268, drop=200, irf=0, nograph, noprint)
    dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs share_obs s_obs;

obsn = {'dgdp_obs','dM_obs','dq_obs','infl_obs','rate_obs','prem_obs','share_obs','s_obs'};
for i = 1:numel(obsn)
    eval([obsn{i} ' = oo_.endo_simul(strcmp(cellstr(M_.endo_names), obsn{i}), end-67:end)'';']);
end
save('simdata.mat', obsn{:});
