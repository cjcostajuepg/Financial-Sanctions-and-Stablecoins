% Accuracy of the first-order approximation by regime (Online Appendix).
% The likelihood uses a linear approximation around the post-2022 steady state.
% (a) Pre-2022 regime: steady state of the nonlinear model vs. the point to which the
%     linear approximation converges under the pre-2022 exogenous values.
% (b) The 2022 transition: the same deterministic shift from the pre- to the post-2022
%     regime, solved with the nonlinear model and with its linear approximation.
ex = @(n) find(strcmp(M_.exo_names, n)); en = cellstr(M_.endo_names);
x0 = oo_.exo_steady_state; x1 = x0;
x0(ex('sexo')) = 0.2; x0(ex('enfexo')) = 0.02; x1(ex('sexo')) = 0.8; x1(ex('enfexo')) = 0.05;
y0 = evaluate_steady_state(oo_.steady_state, x0, M_, options_, true);
y1 = evaluate_steady_state(oo_.steady_state, x1, M_, options_, true);
T = 200; options_.periods = T; options_.stack_solve_algo = 0;
run_pf = @(ystart, yend, x, lin) pf_once(M_, options_, oo_, ystart, yend, x, lin, T, x1);
Lpre = run_pf(y1, y1, x0, true);     % linear model pushed to the pre-2022 regime
Npath = run_pf(y0, y1, x1, false);   % nonlinear transition
Lpath = run_pf(y0, y1, x1, true);    % linear transition
vars = {'om','omx','p','M','gdp','C','q','b','Qc'};
fid = fopen('linacc.csv', 'w'); fprintf(fid, 'var,ss_pre_nonlinear,ss_pre_linear,ss_post');
for t = [1 2 4 8 20], fprintf(fid, ',nl_t%d,lin_t%d', t, t); end; fprintf(fid, '\n');
for k = 1:numel(vars)
  i = strcmp(en, vars{k});
  fprintf(fid, '%s,%.6f,%.6f,%.6f', vars{k}, y0(i), Lpre(i, end-1), y1(i));
  for t = [1 2 4 8 20], fprintf(fid, ',%.6f,%.6f', Npath(i, t+1), Lpath(i, t+1)); end
  fprintf(fid, '\n');
end
fclose(fid); type linacc.csv

