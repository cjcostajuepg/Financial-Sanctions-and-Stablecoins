#!/bin/bash
# Monte Carlo recovery test with the structure of the Russian sample.
cd "$(dirname "$0")"
mkdir -p mc
for seed in $(seq 1 ${1:-20}); do
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_simmc noclearall -DSEED=$seed" > mc/sim_$seed.log 2>&1
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_estmc noclearall" > mc/est_$seed.log 2>&1
  cp estmc_out.mat mc/estmc_out_$seed.mat 2>/dev/null
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_estmc_nc noclearall" > mc/estnc_$seed.log 2>&1
  cp estmc_out_nc.mat mc/estmc_out_nc_$seed.mat 2>/dev/null
  echo "done $seed $(date +%T)"
done
