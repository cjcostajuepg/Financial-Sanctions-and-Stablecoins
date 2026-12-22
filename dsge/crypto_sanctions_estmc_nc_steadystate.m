function [ys, params, check] = crypto_sanctions_estmc_nc_steadystate(ys, exo, M_, options_)
% Steady state and normalizing parameters: see ss_common.m
[ys, params, check] = ss_common(ys, exo, M_, options_);
end
