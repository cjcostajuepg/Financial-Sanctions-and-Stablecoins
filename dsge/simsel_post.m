obsn = {'dgdp_obs','dM_obs','dq_obs','infl_obs','rate_obs','prem_obs','s_obs','dpo_obs','cc_obs','dlvol_obs'};
for i = 1:numel(obsn)
    eval([obsn{i} ' = oo_.endo_simul(strcmp(cellstr(M_.endo_names), obsn{i}), end-48:end)'';']);
end
idx = (1:49)';
prem_obs(idx < 23 | idx > 40) = NaN;
dlvol_obs(idx < 24 | idx > 40) = NaN;
save('-mat7-binary', 'simsel.mat', obsn{:});
