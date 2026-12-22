% Proposal for M0/M1 when the Hessian at the mode is not usable: the submatrix
% of the inverse Hessian of the full model (same observables) for the shared parameters.
A = load(['/home/claude/dsge/' runname '/Output/' runname '_mode.mat']);
B = load('/home/claude/dsge/est_m2_o2_sd10/Output/est_m2_o2_sd10_mode.mat');
S = inv(B.hh); idx = zeros(numel(A.parameter_names),1);
for i = 1:numel(A.parameter_names), idx(i) = find(strcmp(B.parameter_names, A.parameter_names{i})); end
xparam1 = A.xparam1; parameter_names = A.parameter_names; fval = A.fval;
hh = inv(S(idx, idx));
save('-mat7-binary', [outdir '/mode_start.mat'], 'xparam1', 'hh', 'parameter_names', 'fval');
