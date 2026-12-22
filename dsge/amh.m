% Adaptive random-walk Metropolis for models whose Hessian at the mode is not positive
% definite (M3, M4): stage 1 with a diagonal proposal, stage 2 with the covariance of the
% second half of stage 1. Target: Dynare posterior kernel (dsge_likelihood).
% Workspace: amh_n1, amh_n2, amh_out, amh_seed.
[dataset_, dataset_info] = makedataset(options_);
options_ = select_qz_criterium_value(options_);
bounds = prior_bounds(bayestopt_, options_.prior_trunc);
kern = @(th) -dsge_likelihood(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
randn('state', amh_seed); rand('state', amh_seed + 1);
if exist('amh_start_csv', 'var')
  fid = fopen(amh_start_csv); C = textscan(fid, '%s %f', 'Delimiter', ','); fclose(fid);
  th = zeros(numel(bayestopt_.name), 1);
  for k = 1:numel(bayestopt_.name), th(k) = C{2}(strcmp(C{1}, bayestopt_.name{k})); end
else
  load([amh_mode_file '.mat'], 'xparam1'); th = xparam1(:);
end
d = numel(th); lp = kern(th);
if exist('amh_prev', 'var')
  Pv = load(amh_prev); X1 = Pv.X; th = X1(end, :)'; lp = kern(th); amh_n1 = size(X1, 1);
  printf('restart from %s, %d draws\n', amh_prev, amh_n1);
else
sd = bayestopt_.p2(:); sd(~isfinite(sd)) = abs(th(~isfinite(sd)))*0.5;   % prior s.d. (inverse gamma: infinite)
L = diag(0.02*sd); X1 = zeros(amh_n1, d); acc = 0; t0 = tic;
for i = 1:amh_n1
  pr = th + L*randn(d, 1);
  try, lq = kern(pr); catch, lq = -Inf; end
  if ~isfinite(lq), lq = -Inf; end
  if log(rand) < lq - lp, th = pr; lp = lq; acc = acc + 1; end
  X1(i, :) = th';
  if mod(i, 500) == 0   % adapt the diagonal scale to an acceptance near 0.3
    a = acc/i; L = L*exp(0.5*(a - 0.3));
  end
end
printf('stage 1: acceptance %.3f, %.0f s\n', acc/amh_n1, toc(t0));
end
S = cov(X1(floor(amh_n1/2)+1:end, :)); Lc = chol(S + 1e-10*diag(diag(S)) + 1e-14*eye(d))';
sc = 2.38/sqrt(d); X = zeros(amh_n2, d); LP = zeros(amh_n2, 1); acc = 0; t0 = tic;
for i = 1:amh_n2
  pr = th + sc*Lc*randn(d, 1);
  try, lq = kern(pr); catch, lq = -Inf; end
  if ~isfinite(lq), lq = -Inf; end
  if log(rand) < lq - lp, th = pr; lp = lq; acc = acc + 1; end
  X(i, :) = th'; LP(i) = lp;
  if i <= 10000 && mod(i, 1000) == 0, sc = sc*exp(acc/i - 0.25); end
  if mod(i, 20000) == 0, printf('stage 2: %d draws, acceptance %.3f\n', i, acc/i); fflush(stdout); end
end
names = bayestopt_.name;
save('-mat7-binary', amh_out, 'X', 'LP', 'acc', 'names', 'X1');
