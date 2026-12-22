% Ajustes 1, 3 and 4: paired counterfactuals within M4, draw by draw.
% Four scenarios per draw: Y11 (commercial crypto, sanctions), Y01 (no commercial crypto,
% sanctions), Y10 and Y00 (the same without the 2022-2026 sanction events). Household demand
% for crypto, the alternative rail, the capital-control pulses and (optionally) the smoothed
% adaptation shocks are the same in all four. Workspace: draws_in, draws_out, q_out,
% optional A_shocks (vector of Aexo values for periods 1..n).
D = csvread(draws_in, 1, 0);
fid = fopen(draws_in); hdr = strsplit(strtrim(fgetl(fid)), ','); fclose(fid);
P0 = M_.params; options_.periods = 80; TQ = 2:21;   % 2022Q1-2026Q4 = periods 1..20
init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
ev = {'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'legexo', 12, 1; 'enfexo', 13, 0.10};
nm = cellstr(M_.endo_names); id = @(n) find(strcmp(nm, n));
ig = id('gdp'); iM = id('M'); iom = id('om'); ioa = id('oma'); itc = id('tauc'); ita = id('taua'); itb = id('taub');
out = fopen(draws_out, 'w'); qo = fopen(q_out, 'w');
fprintf(out, 'draw,chain,loss11,loss01,avoided_pp,leak,att_log,lev_gain,omc_C,oma_C,omb_C,oma_N,omb_N,frac_alt,frac_bank,frac_alt_logit,frac_alt_val,frac_bank_val,imp_C,imp_N\n');
fprintf(qo, 'draw,chain,t,att_log,lev_gain,omc_C,oma_C,oma_N,frac_alt,frac_alt_logit\n');
ich = find(strcmp(hdr, 'chain'));
for d = 1:size(D, 1)
    M_.params = P0;
    for k = 1:numel(hdr), if k ~= ich, M_.params(strcmp(M_.param_names, hdr{k})) = D(d, k); end, end
    ch = 0; if ~isempty(ich), ch = D(d, ich); end
    [~, M_.params] = ss_common(oo_.steady_state, oo_.exo_steady_state, M_, options_);
    rc = M_.params(strcmp(M_.param_names, 'rhoc')); pul = {}; ccl = 0;
    for t = 1:numel(cc_path)
        innov = cc_path(t) - rc*ccl; if abs(innov) > 1e-10, pul = [pul; {'ccexo', t, innov}]; end; ccl = cc_path(t);
    end
    if exist('A_shocks', 'var'), for t = 1:numel(A_shocks), pul = [pul; {'Aexo', t, A_shocks(t)}]; end, end
    try
        C1 = {'crypto_on',1;'crypto_x_on',1;'hh_on',1}; C0 = {'crypto_on',0;'crypto_x_on',0;'hh_on',1};
        sc = struct('name', 's', 'params', {C1}, 'init', init, 'events', {ev}, 'pulses', {pul});
        r11 = run_scenario(M_, options_, oo_, sc); sc.params = C0; r01 = run_scenario(M_, options_, oo_, sc);
        sc.events = {'sexo', 1, 0.2}; sc.params = C1; r10 = run_scenario(M_, options_, oo_, sc); sc.params = C0; r00 = run_scenario(M_, options_, oo_, sc);
        lY = @(r) 100*log(r.path(ig, TQ));
        att = (lY(r11) - lY(r10)) - (lY(r01) - lY(r00)); lev = lY(r11) - lY(r01);
        loss = @(r) -mean(100*(r.path(ig, TQ)/r.ss0(ig) - 1));
        l11 = loss(r11); l01 = loss(r01);
        sh = @(r, i) r.path(i, TQ);
        oc = sh(r11, iom); oaC = sh(r11, ioa); oaN = sh(r01, ioa); obC = 1 - oc - oaC; obN = 1 - oaN - sh(r01, iom);
        mC = r11.path(iM, TQ); mN = r01.path(iM, TQ);
        fa = (mean(oaN) - mean(oaC))/mean(oc); fb = (mean(obN) - mean(obC))/mean(oc);
        fl = mean(oaC)/(1 - mean(oc));
        fav = (mean(oaN.*mN) - mean(oaC.*mC))/mean(oc.*mC); fbv = (mean(obN.*mN) - mean(obC.*mC))/mean(oc.*mC);
        fprintf(out, '%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n', d, ch, l11, l01, l01 - l11, 100*(1 - l11/l01), ...
            mean(att), mean(lev), mean(oc), mean(oaC), mean(obC), mean(oaN), mean(obN), fa, fb, fl, fav, fbv, mean(100*(mC/r11.ss0(iM)-1)), mean(100*(mN/r01.ss0(iM)-1)));
        for t = 1:numel(TQ)
            fprintf(qo, '%d,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n', d, ch, t, att(t), lev(t), oc(t), oaC(t), oaN(t), (oaN(t)-oaC(t))/oc(t), oaC(t)/(1-oc(t)));
        end
    catch err
        fprintf(out, '%d,%d%s\n', d, ch, repmat(',NaN', 1, 18)); disp(err.message);
    end
    fflush(out); fflush(qo);
end
fclose(out); fclose(qo);
