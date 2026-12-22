function Y = pf_once(M_, options_, oo_, ystart, yend, x, lin, T, xss)
  % yend, xss: steady state and exogenous values at the linearization / terminal point
  options_.linear_approximation = lin;
  oo_.steady_state = yend; oo_.exo_steady_state = xss(:);
  oo_.endo_simul = [ystart repmat(yend, 1, T+1)];
  oo_.exo_simul = repmat(x(:)', T+2, 1);
  oo_ = perfect_foresight_solver(M_, options_, oo_);
  Y = oo_.endo_simul;
end
