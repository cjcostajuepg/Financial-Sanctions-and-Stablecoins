% Extracts the simulated observables and applies the Russian missing-data pattern
obsn = {'dgdp_obs','dM_obs','dq_obs','infl_obs','rate_obs','prem_obs','s_obs','dpo_obs', ...
        'dlshare_obs','dlvol_obs','cc_obs','share_obs'};
for i = 1:numel(obsn)
    eval([obsn{i} ' = oo_.endo_simul(strcmp(cellstr(M_.endo_names), obsn{i}), end-48:end)'';']);
end
% missing-data pattern of the Russian sample (2014Q2 = 1, 2026Q2 = 49)
idx = (1:49)';
prem_obs(idx < 23 | idx > 40) = NaN;      % premium 2019Q4-2024Q1
dlvol_obs(idx < 24 | idx > 40) = NaN;     % Binance volume 2020Q1-2024Q1
dlshare_obs(idx < 45) = NaN;              % A7A5 share 2025Q2-2026Q2
share_obs(idx ~= 47) = NaN;               % external moment, 2025Q4
save('-mat7-binary', 'simmc.mat', obsn{:});
