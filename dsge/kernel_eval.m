% Log posterior kernel at the proposal draws of a bridge-sampling target.
% Workspace variables: prop_in (CSV of parameter vectors), kern_out (output CSV).
% dsge_likelihood returns minus the log posterior kernel (likelihood times prior).
P = csvread(prop_in);
[dataset_, dataset_info] = makedataset(options_);
options_ = select_qz_criterium_value(options_);
bounds = prior_bounds(bayestopt_, options_.prior_trunc);
lk = zeros(size(P, 1), 1); t0 = tic;
for i = 1:size(P, 1)
    try
        lk(i) = -dsge_likelihood(P(i, :)', dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, ...
                                 oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
    catch
        lk(i) = -Inf;
    end
    if i == 200, printf('200 draws in %.1f s\n', toc(t0)); end
end
lk(~isfinite(lk)) = -1e10;
csvwrite(kern_out, lk);
