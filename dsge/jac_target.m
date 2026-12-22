function lp = jac_target(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_, io, il, ip, cst, tau0, sbar, kshape, kscale)
  lp = -Inf; o = th(io);
  if o <= 0 || o >= 1, return; end
  kap = tau0 + th(ip)*sbar + log((1-o)/o)/th(il) - cst;
  if kap <= 0, return; end
  try
    k = -dsge_likelihood(th, dataset_, dataset_info, options_, M_, estim_params_, bayestopt_, bounds, oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
  catch
    return;
  end
  if ~isfinite(k), return; end
  lp = k - 0.5*log(o*(1-o)) + (kshape-1)*log(kap) - kap/kscale - log(th(il)*o*(1-o));
end
