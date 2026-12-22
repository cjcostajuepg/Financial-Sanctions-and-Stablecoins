% Block 2 (Online Appendix): random-walk Metropolis on the model reparametrized by the
% steady-state crypto share omt (est_body with REPAR), keeping the original gamma prior
% on the user fee kap through the Jacobian of kap = kap(omt, lam, phis):
%   log p(theta_omt) = Dynare kernel - log beta_prior(omt) + log gamma_prior(kap) + log|dkap/domt|.
% Workspace: jac_dir (inputs/outputs), jac_chain (1..4), jac_n (draws), jac_c (scale).
[dataset_, dataset_info] = makedataset(options_);
options_ = select_qz_criterium_value(options_);
bounds = prior_bounds(bayestopt_, options_.prior_trunc);
names = bayestopt_.name; io = find(strcmp(names, 'omt')); il = find(strcmp(names, 'lam')); ip = find(strcmp(names, 'phis'));
P = @(n) M_.params(strcmp(M_.param_names, n));
cst = P('psi0') + P('delt')*P('enfbar') + P('chi')*P('volbar'); tau0 = P('tau0'); sbar = P('sbar');
kshape = 4; kscale = 0.01;   % gamma prior of kap: mean 0.04, sd 0.02
S = csvread([jac_dir '/propcov.csv']); st = csvread([jac_dir '/starts.csv']);
L = chol(S + 1e-12*eye(size(S,1)))'; d = size(S, 1); sc = jac_c*2.38/sqrt(d);
randn('state', 100 + jac_chain); rand('state', 200 + jac_chain);
th = st(jac_chain, :)'; lp = jac_target(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_, io, il, ip, cst, tau0, sbar, kshape, kscale);
X = zeros(jac_n, d); LP = zeros(jac_n, 1); acc = 0; t0 = tic;
for i = 1:jac_n
  pr = th + sc*L*randn(d, 1);
  lq = jac_target(pr, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_, io, il, ip, cst, tau0, sbar, kshape, kscale);
  if log(rand) < lq - lp, th = pr; lp = lq; acc = acc + 1; end
  X(i, :) = th'; LP(i) = lp;
  if mod(i, 10000) == 0, printf('chain %d: %d draws, acceptance %.3f, %.0f s\n', jac_chain, i, acc/i, toc(t0)); fflush(stdout); end
end
save('-mat7-binary', sprintf('%s/jac_chain%d.mat', jac_dir, jac_chain), 'X', 'LP', 'acc', 'names');
