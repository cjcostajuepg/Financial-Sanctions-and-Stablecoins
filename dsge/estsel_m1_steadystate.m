function [ys, params, check] = estsel_m1_steadystate(ys, exo, M_, options_)
[ys, params, check] = ss_common(ys, exo, M_, options_);
end
