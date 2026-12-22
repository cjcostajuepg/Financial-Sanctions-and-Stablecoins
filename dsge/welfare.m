% Consumption-equivalent welfare losses for each counterfactual (run after crypto_sanctions_pf)
if ~exist('cf_tag','var'), cf_tag = ''; end
load(['pf_results' cf_tag '.mat'])
b = params_out.bet; sg = params_out.sig; ph = params_out.phin; ch = params_out.chin;
u = @(C,N) C.^(1-sg)/(1-sg) - ch*N.^(1+ph)/(1+ph);
iC = find(strcmp(names,'C')); iN = find(strcmp(names,'N'));
fid = fopen(['welfare' cf_tag '.csv'],'w'); fprintf(fid,'scenario,ce_loss\n');
for k = 1:numel(out)
  P = out{k}.path; C0 = out{k}.ss0(iC); N0 = out{k}.ss0(iN);
  T = size(P,2)-1;                      % periods 1..T
  disc = b.^(0:T-1);
  W = sum(disc .* u(P(iC,2:end), P(iN,2:end))) + b^T/(1-b) * u(P(iC,end), P(iN,end));
  % (1+lam) scaling of initial-steady-state consumption forever
  f = @(lam) u((1+lam)*C0, N0)/(1-b) - W;
  lam = fzero(f, [-0.5 0.5]);
  printf('%-28s CE welfare loss %7.3f%%\n', out{k}.name, -100*lam);
  fprintf(fid,'%s,%.6f\n', out{k}.name, -100*lam);
end
fclose(fid);
