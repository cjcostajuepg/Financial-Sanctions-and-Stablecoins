function lp = jac2_target(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_, ix, cs)
% Posterior kernel of M3/M4 in the share coordinates (omat; omt in M4), with the gamma
% priors on kapa and kap evaluated at the implied fees and the Jacobian of the map:
% M4: |d(kap,kapa)/d(omt,omat)| = 1/(lam^2 omt omat omb); M3: |dkapa/domat| = 1/(lam omat (1-omat)).
  lp = -Inf;
  oa = th(ix.omat); if ix.omt > 0, oc = th(ix.omt); else, oc = 0; end
  ob = 1 - oc - oa;
  if oa <= 0 || ob <= 0 || oc < 0, return; end
  lam = th(ix.lam); taub = cs.tau0 + th(ix.phis)*cs.sbar; A = th(ix.gamA)*cs.sbar/(1 - th(ix.rhoA));
  kapa = taub - log(oa/ob)/lam - cs.tau0 - th(ix.phia)*cs.sbar + A;
  if kapa <= 0, return; end
  c0 = -gammaln(cs.k) - cs.k*log(cs.th);   % normalizing constant of the gamma prior
  lpr = c0 + (cs.k - 1)*log(kapa) - kapa/cs.th;
  if ix.omt > 0
    if oc <= 0, return; end
    kap = taub - log(oc/ob)/lam - cs.cst;
    if kap <= 0, return; end
    lpr = lpr + c0 + (cs.k - 1)*log(kap) - kap/cs.th - 2*log(lam) - log(oc) - log(oa) - log(ob);
  else
    lpr = lpr - log(lam) - log(oa) - log(1 - oa);
  end
  try
    k = -dsge_likelihood(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
  catch
    return;
  end
  if ~isfinite(k), return; end
  lp = k + lpr;
end
