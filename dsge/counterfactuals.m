% Counterfactual experiments (called from crypto_sanctions_pf.mod)
if ~exist('cf_tag','var'), cf_tag = ''; end
% Period 1 = 2022Q1. Pre-2022 steady state: s = 0.2, enforcement 0.02.
init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
base_events = {'sexo', 1, 0.8;      % 2022Q1: sanction packages, SWIFT exclusion
               'enfexo', 2, 0.05;   % 2022Q2: Garantex designated by OFAC
               'legexo', 12, 1;     % 2024Q4: legal regime for crypto settlement
               'enfexo', 13, 0.10}; % 2025Q1: Garantex takedown, A7A5 designations
% Capital controls (mandatory sale of export FX earnings): quarterly index of
% data/clean/capital_controls_quarterly.csv, 2022Q1-2026Q4 (80% sale = 1).
% Controls are seen as temporary: each quarter's change is an unanticipated
% innovation to cc_t = rhoc*cc_(t-1) + ccexo_t, so that cc follows the data and
% agents expect it to decay.
cc_path = [0.3556 0.6951 0.0 0.0 0.0 0.0 0.0 0.7533 0.9 0.8753 0.4842 0.45 0.45 0.3313 0.2152 0.0 0.0 0.0 0.0 0.0];
rc = M_.params(strcmp(M_.param_names, 'rhoc'));
cc_events = {}; ccl = 0;
for t = 1:numel(cc_path)
    innov = cc_path(t) - rc*ccl;
    if abs(innov) > 1e-10, cc_events = [cc_events; {'ccexo', t, innov}]; end
    ccl = cc_path(t);
end
on  = {'crypto_on', 1; 'crypto_x_on', 1};

sc = {};
sc{end+1} = struct('name', 'Baseline',             'params', {on}, 'init', init, 'events', {base_events}, 'pulses', {cc_events});
sc{end+1} = struct('name', 'No crypto',            'params', {{'crypto_on', 0; 'crypto_x_on', 0; 'hh_on', 0}}, 'init', init, 'events', {base_events}, 'pulses', {cc_events});
sc{end+1} = struct('name', 'Import rail only',     'params', {{'crypto_on', 1; 'crypto_x_on', 0}}, 'init', init, 'events', {base_events}, 'pulses', {cc_events});
sc{end+1} = struct('name', 'Enforcement in 2022Q2','params', {on}, 'init', init, ...
                   'events', {{'sexo', 1, 0.8; 'legexo', 12, 1; 'enfexo', 2, 0.10}}, 'pulses', {cc_events});
sc{end+1} = struct('name', 'No legalization',      'params', {on}, 'init', init, ...
                   'events', {{'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'enfexo', 13, 0.10}}, 'pulses', {cc_events});
% Own ruble stablecoin (A7A5-type) available from 2022: cannot be frozen by a foreign
% issuer (lower loss given enforcement), but thinner liquidity and higher fees.
Pv = @(n) M_.params(strcmp(M_.param_names, n));
sc{end+1} = struct('name', 'Own stablecoin', 'params', {{'crypto_on',1; 'crypto_x_on',1; 'delt',0.5*Pv('delt'); ...
                   'kap',Pv('kap')+0.01; 'psi1',2*Pv('psi1')}}, ...
                   'init', init, 'events', {base_events}, 'pulses', {cc_events});
initv = init; initv.volexo = 4;
sc{end+1} = struct('name', 'Volatile asset (BTC-like)', 'params', {on}, 'init', initv, 'events', {base_events}, 'pulses', {cc_events});

% Financial demand switched off: household holdings stay constant (no hedging or
% capital-control motive), so all crypto flows are commercial.
sc{end+1} = struct('name', 'No financial demand', 'params', {{'crypto_on',1; 'crypto_x_on',1; 'gam1',0; 'gam2',0}}, ...
                   'init', init, 'events', {base_events}, 'pulses', {cc_events});
sc{end+1} = struct('name', 'No capital controls', 'params', {on}, 'init', init, ...
                   'events', {base_events}, 'pulses', {cell(0,3)});

names = cellstr(M_.endo_names);
ix = @(v) find(strcmp(names, v));
H = 20;                                   % 2022Q1-2026Q4
out = {};
fid = fopen(['pf_paths' cf_tag '.csv'], 'w');
fprintf(fid, 'scenario,var,t,value,ss0\n');
vars = {'gdp','C','M','q','Pi','p','om','omx','b','s','enf','leg','H','hc','V','cc'};
for k = 1:numel(sc)
    r = run_scenario(M_, options_, oo_, sc{k});
    out{k} = r;
    for v = 1:numel(vars)
        j = ix(vars{v});
        for t = 0:60
            fprintf(fid, '%s,%s,%d,%.10g,%.10g\n', r.name, vars{v}, t, r.path(j, t+1), r.ss0(j));
        end
    end
    g = 100*(r.path(ix('gdp'), 2:H+1)/r.ss0(ix('gdp')) - 1);
    c = 100*(r.path(ix('C'),   2:H+1)/r.ss0(ix('C'))   - 1);
    gl = 100*(r.path(ix('gdp'), end)/r.ss0(ix('gdp')) - 1);
    printf('%-26s avg GDP 2022-26 %7.3f%%  avg C %7.3f%%  long-run GDP %7.3f%%  om(2023Q4) %.3f\n', ...
           r.name, mean(g), mean(c), gl, r.path(ix('om'), 9));
end
fclose(fid);

% ---- Long-run cost of sanctions as a function of their intensity ----
sgrid = 0.2:0.1:1.6;
fid = fopen(['ss_grid' cf_tag '.csv'], 'w');
fprintf(fid, 'economy,s,gdp,om,omx,p\n');
econ = {'Both rails', {'crypto_on',1;'crypto_x_on',1}; 'No crypto', {'crypto_on',0;'crypto_x_on',0;'hh_on',0}};
for e = 1:2
    Mtmp = M_;
    for i = 1:2, Mtmp.params(strcmp(Mtmp.param_names, econ{e,2}{i,1})) = econ{e,2}{i,2}; end
    ys = oo_.steady_state;
    for sv = sgrid
        x = zeros(M_.exo_nbr,1);
        x(strcmp(M_.exo_names,'sexo')) = sv; x(strcmp(M_.exo_names,'enfexo')) = 0.05;
        x(strcmp(M_.exo_names,'volexo')) = 1;
        [ys, ~, info] = evaluate_steady_state(ys, x, Mtmp, options_, true);
        if info(1), printf('ss failed at s=%.2f (%s)\n', sv, econ{e,1}); continue; end
        fprintf(fid, '%s,%.3f,%.10g,%.10g,%.10g,%.10g\n', econ{e,1}, sv, ys(ix('gdp')), ys(ix('om')), ys(ix('omx')), ys(ix('p')));
    end
end
fclose(fid);
% ---- Sanction-enforcement mix: long-run GDP over a grid of (s, enforcement) ----
pgrid = 0.02:0.02:0.20;
fid = fopen(['mix_grid' cf_tag '.csv'], 'w');
fprintf(fid, 's,enf,gdp,om\n');
ys = oo_.steady_state;
for sv = sgrid
    for pv = pgrid
        x = zeros(M_.exo_nbr,1);
        x(strcmp(M_.exo_names,'sexo')) = sv; x(strcmp(M_.exo_names,'enfexo')) = pv;
        x(strcmp(M_.exo_names,'volexo')) = 1;
        [ys1, ~, info] = evaluate_steady_state(ys, x, M_, options_, true);
        if info(1), printf('mix ss failed s=%.2f enf=%.2f\n', sv, pv); continue; end
        fprintf(fid, '%.3f,%.3f,%.10g,%.10g\n', sv, pv, ys1(ix('gdp')), ys1(ix('om')));
    end
    ys = oo_.steady_state;
end
fclose(fid);

params_out.bet  = M_.params(strcmp(M_.param_names,'bet'));
params_out.sig  = M_.params(strcmp(M_.param_names,'sig'));
params_out.phin = M_.params(strcmp(M_.param_names,'phin'));
params_out.chin = M_.params(strcmp(M_.param_names,'chin'));
save(['pf_results' cf_tag '.mat'], 'out', 'names', 'params_out');
