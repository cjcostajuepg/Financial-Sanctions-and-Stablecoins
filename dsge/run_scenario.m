function [res, ok] = run_scenario(M_, options_, oo_, sc)
% Non-linear simulation of one scenario with expectation errors.
%   sc.params : {name, value; ...}   parameter overrides
%   sc.init   : struct of initial exogenous levels (sexo, enfexo, legexo, volexo)
%   sc.events : {exo_name, learnt_in, new_level; ...}  permanent, unanticipated changes
%   sc.pulses : {exo_name, period, value; ...}  one-period shocks, unanticipated (optional)
% Returns the realized paths of all endogenous variables (rows) for periods 0..T,
% where column 1 is the initial steady state.
T = options_.periods;
for i = 1:size(sc.params, 1)
    M_.params(strcmp(M_.param_names, sc.params{i,1})) = sc.params{i,2};
end
exo_names = M_.exo_names;
nx = M_.exo_nbr;

% Initial steady state
x0 = zeros(nx, 1);
f = fieldnames(sc.init);
for i = 1:numel(f), x0(strcmp(exo_names, f{i})) = sc.init.(f{i}); end
[ys0, M_.params, info] = evaluate_steady_state(oo_.steady_state, x0, M_, options_, true);
if info(1), error('run_scenario: initial steady state not found (%s)', sc.name); end

% Information sets: belief at info time p about levels from p onward
shocks_info = NaN(nx, T, T);
terminal_info = NaN(nx, T);
for p = 1:T
    xp = x0;
    for e = 1:size(sc.events, 1)
        if sc.events{e,2} <= p
            xp(strcmp(exo_names, sc.events{e,1})) = sc.events{e,3};
        end
    end
    shocks_info(:, p:T, p) = repmat(xp, 1, T-p+1);
    terminal_info(:, p) = xp;
end
% Temporary shocks: known only from the period in which they occur
if isfield(sc, 'pulses')
    for e = 1:size(sc.pulses, 1)
        t = sc.pulses{e,2};
        shocks_info(strcmp(exo_names, sc.pulses{e,1}), t, t) = sc.pulses{e,3};
    end
end
oo_.pfwee.shocks_info = shocks_info;
oo_.pfwee.terminal_info = terminal_info;
oo_.steady_state = ys0;
oo_.exo_steady_state = x0;
oo_.endo_simul = repmat(ys0, 1, T + 2);
oo_.exo_simul = repmat(x0', T + 2, 1);

oo_ = perfect_foresight_with_expectation_errors_solver(M_, options_, oo_);
res.name = sc.name;
res.path = oo_.endo_simul(:, 1:T+1);
res.ss0 = ys0;
ok = true;
end
