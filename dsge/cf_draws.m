% Posterior uncertainty of the leakage rate (Section 6). Called from
% crypto_sanctions_pf.mod with -DDRAWS: for each posterior draw in
% posterior_draws.csv, sets the structural parameters, recomputes the
% normalizing parameters and simulates the baseline and the no-crypto economy.
if ~exist('draws_in', 'var'), draws_in = 'posterior_draws.csv'; end
if ~exist('draws_out', 'var'), draws_out = 'cf_draws.csv'; end
D = csvread(draws_in, 1, 0);
fid = fopen(draws_in); hdr = strsplit(strtrim(fgetl(fid)), ','); fclose(fid);
P0 = M_.params;
if ~exist('draws_periods', 'var'), draws_periods = 80; end
options_.periods = draws_periods;   % 80 quarters suffice for 2022-2026 averages
init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
base_events = {'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'legexo', 12, 1; 'enfexo', 13, 0.10};
early_events = {'sexo', 1, 0.8; 'legexo', 12, 1; 'enfexo', 2, 0.10};
names = cellstr(M_.endo_names); ig = find(strcmp(names, 'gdp')); iom = find(strcmp(names, 'om')); iM = find(strcmp(names, 'M')); iV = find(strcmp(names, 'V')); ihc = find(strcmp(names, 'hc')); iomx = find(strcmp(names, 'omx'));
out = fopen(draws_out, 'w');
fprintf(out, 'draw,gdp_base,gdp_nocrypto,gdp_early,leak,leak_early,om_base,gdp_fin,leak_fin,imp_base,imp_nocrypto,leak_imp,omx_base,fin_vol_share\n');
for d = 1:size(D, 1)
    M_.params = P0;
    for k = 1:numel(hdr)
        M_.params(strcmp(M_.param_names, hdr{k})) = D(d, k);
    end
    [~, M_.params] = ss_common(oo_.steady_state, oo_.exo_steady_state, M_, options_);
    rc = M_.params(strcmp(M_.param_names, 'rhoc'));
    cc_events = {}; ccl = 0;
    for t = 1:numel(cc_path)
        innov = cc_path(t) - rc*ccl;
        if abs(innov) > 1e-10, cc_events = [cc_events; {'ccexo', t, innov}]; end
        ccl = cc_path(t);
    end
    try
        sc = struct('name', 'b', 'params', {{'crypto_on',1;'crypto_x_on',1}}, 'init', init, 'events', {base_events}, 'pulses', {cc_events});
        rb = run_scenario(M_, options_, oo_, sc);
        sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',0}; rn = run_scenario(M_, options_, oo_, sc);
        sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',1}; rf = run_scenario(M_, options_, oo_, sc);
        if true   % early enforcement for every fourth draw
            sc.params = {'crypto_on',1;'crypto_x_on',1}; sc.events = early_events; re = run_scenario(M_, options_, oo_, sc);
        end
        g = @(r) mean(100*(r.path(ig, 2:21)/r.ss0(ig) - 1));
        gb = g(rb); gn = g(rn); gf = g(rf); gi = @(r) mean(100*(r.path(iM, 2:21)/r.ss0(iM) - 1)); ib = gi(rb); in_ = gi(rn);
        thv = M_.params(strcmp(M_.param_names, 'thv')); fvs = mean(thv*rb.path(ihc, 2:21)./rb.path(iV, 2:21)); if true, ge = g(re); else, ge = NaN; end
        fprintf(out, '%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n', d, gb, gn, ge, 100*(1-gb/gn), 100*(1-ge/gn), mean(rb.path(iom, 2:21)), gf, 100*(1-gf/gn), ib, in_, 100*(1-ib/in_), mean(rb.path(iomx, 2:21)), fvs);
    catch err
        fprintf(out, '%d,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN\n', d);
    end
end
fclose(out);
