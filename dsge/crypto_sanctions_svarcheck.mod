// Simulates a long sample from the calibrated model to check the SVAR
// sign-restriction strategy of Section 4.2 (identification check only).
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
set_dynare_seed(7);
stoch_simul(order=1, periods=5200, irf=12, nograph, noprint) s p Qc M po ystar;

nm = cellstr(M_.endo_names);
sel = {'s','p','Qc','M'};
Ydat = zeros(5200, 4);
for i = 1:4, Ydat(:,i) = oo_.endo_simul(strcmp(nm, sel{i}), :)'; end
Edat = oo_.exo_simul;                       % true shocks, in M_.exo_names order
exo_names = cellstr(M_.exo_names);
ss = zeros(1,4); for i = 1:4, ss(i) = oo_.steady_state(strcmp(nm, sel{i})); end
irf = zeros(4, 4);                        % impact responses: vars x {es, ee, el, ev}
shk = {'es','ee','el','ev'};
for j = 1:4, for i = 1:4
  irf(i,j) = oo_.irfs.([sel{i} '_' shk{j}])(1);
end, end
csvwrite('svar_sim_data.csv', Ydat);
csvwrite('svar_sim_shocks.csv', Edat);
csvwrite('svar_true_impact.csv', irf);
csvwrite('svar_ss.csv', ss);
ext = [oo_.endo_simul(strcmp(nm,'po'),:)' oo_.endo_simul(strcmp(nm,'ystar'),:)'];
csvwrite('svar_sim_ext.csv', ext);
fid = fopen('svar_exo_names.txt','w'); fprintf(fid, '%s\n', exo_names{:}); fclose(fid);
