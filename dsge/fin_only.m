% Leak from financial demand alone (crypto held by households, no commercial use),
% compared with the full model, at the current parametrization. Called from
% crypto_sanctions_pf.mod with -DFINONLY; writes fin_only<tag>.csv.
rc = M_.params(strcmp(M_.param_names, 'rhoc'));
cc_events = {}; ccl = 0;
for t = 1:numel(cc_path)
    innov = cc_path(t) - rc*ccl; if abs(innov) > 1e-10, cc_events = [cc_events; {'ccexo', t, innov}]; end; ccl = cc_path(t);
end
init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
ev = {'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'legexo', 12, 1; 'enfexo', 13, 0.10};
ig = find(strcmp(cellstr(M_.endo_names), 'gdp'));
g = @(r) mean(100*(r.path(ig, 2:21)/r.ss0(ig) - 1));
sc = struct('name', 'b', 'params', {{'crypto_on',1;'crypto_x_on',1;'hh_on',1}}, 'init', init, 'events', {ev}, 'pulses', {cc_events});
gb = g(run_scenario(M_, options_, oo_, sc));
sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',0}; gn = g(run_scenario(M_, options_, oo_, sc));
sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',1}; gf = g(run_scenario(M_, options_, oo_, sc));
fid = fopen(['fin_only' cf_tag '.csv'], 'w');
fprintf(fid, 'gdp_base,gdp_nocrypto,gdp_fin,leak_full,leak_fin\n%.6f,%.6f,%.6f,%.6f,%.6f\n', gb, gn, gf, 100*(1-gb/gn), 100*(1-gf/gn));
fclose(fid);
