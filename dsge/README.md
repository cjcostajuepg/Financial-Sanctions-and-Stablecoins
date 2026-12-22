# Replication code: Cryptocurrencies and economic sanctions

Tested with Dynare 6.0 on GNU Octave (Ubuntu 24.04) and Python 3.12 with numpy, pandas, matplotlib and pyfixest 0.70.

## DSGE model (Sections 5-7)

| File | What it does |
| --- | --- |
| `crypto_sanctions_core.inc` | Model core shared by all mod files: variables, calibration, equations. Macros: `PF` (perfect foresight), `EST` (measurement equations) |
| `crypto_sanctions.mod` | Stochastic version: steady state, Blanchard-Kahn check, IRFs with both rails, import rail only, and no crypto |
| `crypto_sanctions_pf.mod` | Non-linear counterfactuals with expectation errors; period 1 = 2022Q1 |
| `run_scenario.m`, `counterfactuals.m` | Scenario definitions, long-run grid (`ss_grid.csv`) and sanction-enforcement grid (`mix_grid.csv`) |
| `welfare.m` | Consumption-equivalent welfare losses (`welfare.csv`) |
| `export.m` | Writes IRFs to `irfs.csv` |
| `figures.py`, `figures_cf.py`, `figures_mix.py` | Figures of Sections 5 and 7 |

## Estimation (Section 6)

| File | What it does |
| --- | --- |
| `crypto_sanctions_est.mod` | Bayesian estimation, 8 observables, 25 parameters. `datafile = simdata` runs the parameter-recovery test; replace with the Russian data set (same variable names) for the application. Add `-DMH=5000` for MCMC |
| `crypto_sanctions_est_nocrypto.mod` | Nested no-crypto model, for the marginal-likelihood comparison |
| `crypto_sanctions_sim.mod` | Simulates the 68-quarter data set `simdata.mat` used in the recovery test |
| `*_steadystate.m` | Closed-form steady state; recomputes the normalizing parameters for each draw (Dynare requires one file per mod file name) |

## Empirical designs (Section 4)

| File | What it does |
| --- | --- |
| `panel.py` | Designs A (LP-DiD and two-stage DiD event study), B (PPML gravity) and C (premium panel). As a script, checks them on synthetic panels with known effects |
| `svar_signs.py` | Sign-restricted SVAR with an external block and narrative restrictions. As a script, runs the identification check of Table 2 |
| `crypto_sanctions_svarcheck.mod` | Simulates the 5,000-quarter sample used by the identification check |

## Run order

```
dynare crypto_sanctions noclearall
octave export.m
dynare crypto_sanctions_pf noclearall
octave welfare.m
python3 figures.py; python3 figures_cf.py; python3 figures_mix.py
dynare crypto_sanctions_sim noclearall
dynare crypto_sanctions_est noclearall -DMH=5000
dynare crypto_sanctions_est_nocrypto noclearall
dynare crypto_sanctions_svarcheck noclearall
python3 svar_signs.py
python3 panel.py
```

## Notes

- `crypto_on` and `crypto_x_on` switch the import and export crypto rails off; with both at 0 the model is the nested no-crypto economy.
- The calibration is illustrative; magnitudes depend mainly on `lam`, `kap`, `kapx` and `psi1`, which the estimation pins down.
- On Octave, estimation needs `nograph, nodiagnostic` (no graphics toolkit). Remove them on MATLAB to get the diagnostic plots.

## Estimation on Russian data (Section 6) and estimated counterfactuals (Section 7)

| File | What it does |
| --- | --- |
| `crypto_sanctions_est_real.mod` | Estimation on `realdata.mat` (7 observables, 2014Q2-2026Q2). Add `-DMH=5000` for MCMC |
| `crypto_sanctions_est_nocrypto_real.mod` | Nested no-crypto model on the same data (Bayes factor) |
| `realdata.mat` | Observables built by `data/build_quarterly_obs.py` |
| `crypto_sanctions_pf.mod -DPOSTERIOR` | Counterfactuals at the posterior means (`*_posterior.csv`) |
| `crypto_sanctions_pf.mod -DPOSTERIOR -DSHARE20` | Same, with crypto fees recalibrated to 20%/10% shares (`*_posterior_share20.csv`) |

# Data pipeline (folder `data/`)

Needs network access to: fred.stlouisfed.org, api.worldbank.org, data.opensanctions.org,
api.db.nomics.world, www.cbr.ru, data.binance.vision, apilist.tronscanapi.com, www.cepii.fr.

```
python3 get_data.py fred wb cbr binance   # FRED, World Bank, Bank of Russia, Binance RUB pairs
python3 get_binance_panel.py              # Binance BTC/fiat pairs for the country panel
python3 get_tron.py                       # daily A7A5 transfer counts (about 12 minutes)
python3 get_tron_values.py                # amounts of all A7A5 transfers (about 1 hour, resumable)
python3 build_capital_controls.py         # quarterly index of mandatory FX sales (capital controls)
# OpenSanctions: download datasets/latest/sanctions/entities.ftm.json to raw/opensanctions/
python3 build_sanctions.py                # monthly designation indices by target country
python3 build_russia.py                   # Russian daily, monthly and quarterly data
python3 build_quarterly_obs.py            # DSGE observables -> ../dsge/realdata.mat
python3 russia_models.py                  # event studies, local projections
python3 event_robust.py                   # grouped events, windows, volatile placebos, alternative premia
python3 russia_svar.py                    # SVAR on Russian monthly data
python3 panel_binance.py                  # synthetic control, Russia vs other fiat markets
python3 panel_wb.py                       # country-year imports and growth on designations
# BACI: download BACI_HS12_V202601.zip from www.cepii.fr to raw/baci/ (1.27 GB)
python3 gravity.py                        # PPML gravity with OpenSanctions designations (robustness)
# GSDB: request GSDB-R5 and GSDB-FS at globalsanctionsdatabase.com (not redistributed here)
#       and put GSDB-R5_Dyadic.dta and GSDB-FS_Dyadic.dta in raw/gsdb/
python3 gravity_gsdb.py                   # PPML gravity with pair-level GSDB sanctions (Table 2)
python3 figures_data.py                   # Figures of Section 4
```

`clean/` holds the processed data sets and `results/` the estimates. Raw files are not included
(the OpenSanctions file alone is 391 MB); the scripts re-download them.


## Version 8: financial demand, new observables and referee checks

The model now has a household (financial) demand for the settlement asset, driven by
expected depreciation and capital controls (`xh hc H` in `crypto_sanctions_core.inc`),
total crypto volume `V`, and Rotemberg costs in the resource constraint. All steady-state
files are wrappers around `ss_common.m`.

```bash
# estimation on Russian data (12 series): mode, then two independent chains
dynare crypto_sanctions_est_real noclearall -DMH=0               # posterior mode (newrat)
cp crypto_sanctions_est_real/Output/crypto_sanctions_est_real_mode.mat mode_real_final.mat
# in two copies of the folder (see paper): -DMH=80000 -DMODEFILE -DSEEDMH=11 -DNBLK=1 and -DSEEDMH=22
python3 mcmc_diagnostics.py      # R-hat, ESS, prior-posterior figure, posterior_params.m, posterior_draws.csv
python3 figures_hd.py            # historical decomposition (hd_real.mat from the chain run)
dynare crypto_sanctions_est_nocrypto_real noclearall -DMH=0      # nested model, Laplace density
# counterfactuals
dynare crypto_sanctions_pf noclearall; octave welfare.m          # calibration
dynare crypto_sanctions_pf noclearall -DPOSTERIOR                # posterior mean
dynare crypto_sanctions_pf noclearall -DDRAWS                    # 100 posterior draws -> cf_draws.csv
./run_share_grid.sh; ./run_share_grid_post.sh                    # scale of crypto settlement
python3 cf_table.py; python3 cf_table.py _posterior; python3 share_grid_table.py
# Monte Carlo recovery test with the structure of the Russian sample
./run_mc.sh 30; python3 mc_summary.py; python3 make_tables.py
```

## Version 9: model comparison, logistic enforcement, convergence

- Enforcement is a logistic function of a latent AR(1) state (`ze` in the core file).
- `hh_on` switches household demand; `est_body.inc` with `MODEL` (2 full, 1 financial only,
  0 no crypto), `OBS` (1-4 groups of observables) and `MESD` (s.d. of the external moment);
  the `est_m*_o*_sd*.mod` files set them. `run_estruns.sh` estimates the modes;
  `mhm_run.sh` runs MCMC marginal likelihoods for the model comparison.
- Posterior: `run_chains.sh` (four chains; stage 1 with the Hessian, stage 2 with the
  within-chain covariance of stage 1), `mcmc_diagnostics.py`.
- `check_identities.m` checks the household budget constraint along the counterfactuals.
- Counterfactual draws: `cf_draws.m` (two batches of 500 in parallel folders),
  `leak_summary.py`; Monte Carlo: `run_mc_range.sh` (200 replications), `mc_summary.py`.
