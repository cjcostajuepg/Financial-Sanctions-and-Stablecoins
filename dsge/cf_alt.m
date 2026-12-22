% Counterfactual within M4 (model with the conventional alternative rail): the 2022-2026
% sanctions with and without commercial crypto settlement, keeping household demand for
% crypto and the alternative rail. Called from crypto_sanctions_pf.mod with -DCFALT.
% Workspace: draws_in (CSV with parameter names in the header, including alt_on), draws_out.
D = csvread(draws_in, 1, 0);
fid = fopen(draws_in); hdr = strsplit(strtrim(fgetl(fid)), ','); fclose(fid);
P0 = M_.params; options_.periods = 80;
init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
ev = {'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'legexo', 12, 1; 'enfexo', 13, 0.10};
names = cellstr(M_.endo_names); ig = find(strcmp(names, 'gdp')); iM = find(strcmp(names, 'M'));
iom = find(strcmp(names, 'om')); ioma = find(strcmp(names, 'oma'));
out = fopen(draws_out, 'w');
fprintf(out, 'draw,gdp_base,gdp_nocomm,gdp_nocrypto,leak_comm,leak_all,gap_comm_pp,imp_base,imp_nocomm,om_base,oma_base,oma_nocomm,gdp_imponly,leak_imponly\n');
for d = 1:size(D, 1)
    M_.params = P0;
    for k = 1:numel(hdr), M_.params(strcmp(M_.param_names, hdr{k})) = D(d, k); end
    [~, M_.params] = ss_common(oo_.steady_state, oo_.exo_steady_state, M_, options_);
    rc = M_.params(strcmp(M_.param_names, 'rhoc')); cc_events = {}; ccl = 0;
    for t = 1:numel(cc_path)
        innov = cc_path(t) - rc*ccl; if abs(innov) > 1e-10, cc_events = [cc_events; {'ccexo', t, innov}]; end; ccl = cc_path(t);
    end
    try
        g = @(r) mean(100*(r.path(ig, 2:21)/r.ss0(ig) - 1));
        sc = struct('name', 'b', 'params', {{'crypto_on',1;'crypto_x_on',1;'hh_on',1}}, 'init', init, 'events', {ev}, 'pulses', {cc_events});
        rb = run_scenario(M_, options_, oo_, sc);
        sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',1}; rc_ = run_scenario(M_, options_, oo_, sc);
        sc.params = {'crypto_on',0;'crypto_x_on',0;'hh_on',0}; rn = run_scenario(M_, options_, oo_, sc);
        if exist('cfalt_imponly', 'var'), sc.params = {'crypto_on',1;'crypto_x_on',0;'hh_on',1}; ri = run_scenario(M_, options_, oo_, sc); gi = g(ri); printf('LEVELS gdp ss0 base %.6f nocomm %.6f nocrypto %.6f | end base %.6f nocomm %.6f nocrypto %.6f | avg base %.6f nocomm %.6f\n', rb.ss0(ig), rc_.ss0(ig), rn.ss0(ig), rb.path(ig,end), rc_.path(ig,end), rn.path(ig,end), mean(rb.path(ig,2:21)), mean(rc_.path(ig,2:21))); else, gi = NaN; end
        gm = @(r) mean(100*(r.path(iM, 2:21)/r.ss0(iM) - 1));
        gb = g(rb); gc = g(rc_); gn = g(rn);
        fprintf(out, '%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n', d, gb, gc, gn, 100*(1-gb/gc), 100*(1-gb/gn), gb-gc, gm(rb), gm(rc_), ...
                mean(rb.path(iom, 2:21)), mean(rb.path(ioma, 2:21)), mean(rc_.path(ioma, 2:21)), gi, 100*(1-gi/gc));
    catch err
        fprintf(out, '%d,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN,NaN\n', d); disp(err.message);
    end
    fflush(out);
end
fclose(out);
