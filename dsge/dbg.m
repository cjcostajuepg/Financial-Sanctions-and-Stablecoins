addpath('/usr/lib/dynare/matlab');
load('crypto_sanctions_est_nocrypto/Output/crypto_sanctions_est_nocrypto_results.mat');
[ys, params, check] = crypto_sanctions_est_nocrypto_steadystate(oo_.steady_state, oo_.exo_steady_state, M_, options_);
printf('check %d\n', check);
r = crypto_sanctions_est_nocrypto.sparse.static_resid(ys, oo_.exo_steady_state, params);
[~, i] = sort(abs(r), 'descend'); for k=1:5, printf('eq %d resid %.3e\n', i(k), r(i(k))); end
