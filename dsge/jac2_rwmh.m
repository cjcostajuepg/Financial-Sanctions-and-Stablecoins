% Ajuste 2: random-walk Metropolis for M3/M4 in the share coordinates (jac2_target.m).
% Workspace: j2_dir, j2_model ('m3'/'m4'), j2_chain, j2_n, j2_seed; mode 'kernel' evaluates
% the target at the rows of j2_prop_in (for bridge sampling) and writes j2_kern_out.
[dataset_, dataset_info] = makedataset(options_);
options_ = select_qz_criterium_value(options_);
bounds = prior_bounds(bayestopt_, options_.prior_trunc);
names = bayestopt_.name; f = @(n) max([0; find(strcmp(names, n))]);
ix = struct('omat', f('omat'), 'omt', f('omt'), 'lam', f('lam'), 'phis', f('phis'), 'phia', f('phia'), 'gamA', f('gamA'), 'rhoA', f('rhoA'));
P = @(n) M_.params(strcmp(M_.param_names, n));
cs = struct('tau0', P('tau0'), 'sbar', P('sbar'), 'cst', P('psi0') + P('delt')*P('enfbar') + P('chi')*P('volbar'), 'k', 4, 'th', 0.01);
T = @(th) jac2_target(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_, ix, cs);
if exist('j2_prop_in', 'var')
  Z = csvread(j2_prop_in); K = zeros(size(Z, 1), 1);
  for i = 1:size(Z, 1), K(i) = T(Z(i, :)'); end
  K(~isfinite(K)) = -1e10; csvwrite(j2_kern_out, K); return
end
nm = strsplit(fileread([j2_dir '/' j2_model '_names.txt']), ',');
assert(isequal(strtrim(nm(:)), names(:)), 'parameter order differs from the prepared inputs');
S = csvread([j2_dir '/' j2_model '_propcov.csv']); st = csvread([j2_dir '/' j2_model '_starts.csv']);
d = size(S, 1); L = chol(S + 1e-12*eye(d))'; sc = 2.38/sqrt(d)*0.5;
randn('state', j2_seed); rand('state', j2_seed + 7);
th = st(j2_chain, :)'; lp = T(th); printf('start log target %.2f\n', lp);
X = zeros(j2_n, d); LP = zeros(j2_n, 1); acc = 0; t0 = tic; nad = round(0.1*j2_n);
for i = 1:j2_n
  pr = th + sc*L*randn(d, 1); lq = T(pr);
  if log(rand) < lq - lp, th = pr; lp = lq; acc = acc + 1; end
  X(i, :) = th'; LP(i) = lp;
  if i <= nad && mod(i, 500) == 0, sc = sc*exp(acc/i - 0.25); end
  if mod(i, 10000) == 0, printf('%s chain %d: %d draws, acceptance %.3f, %.0f s\n', j2_model, j2_chain, i, acc/i, toc(t0)); fflush(stdout); end
end
save('-mat7-binary', sprintf('%s/%s_chain%d.mat', j2_dir, j2_model, j2_chain), 'X', 'LP', 'acc', 'names', 'sc');
