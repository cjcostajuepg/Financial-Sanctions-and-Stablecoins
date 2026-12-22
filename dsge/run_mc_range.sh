#!/bin/bash
# Monte Carlo recovery test, replications $2..$3, in work directory $1 (results in dsge/mc9)
W=$1; mkdir -p $W /home/claude/dsge/mc9
cd /home/claude/dsge
cp crypto_sanctions_simmc.mod crypto_sanctions_simmc_steadystate.m crypto_sanctions_estmc.mod crypto_sanctions_estmc_steadystate.m \
   crypto_sanctions_estmc_nc.mod crypto_sanctions_estmc_nc_steadystate.m simmc_post.m crypto_sanctions_core.inc ss_common.m $W/
cd $W
for seed in $(seq $2 $3); do
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_simmc noclearall -DSEED=$seed" > sim.log 2>&1
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_estmc noclearall" > est.log 2>&1 && cp estmc_out.mat /home/claude/dsge/mc9/estmc_out_$seed.mat
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_estmc_nc noclearall" > estnc.log 2>&1 && cp estmc_out_nc.mat /home/claude/dsge/mc9/estmc_out_nc_$seed.mat
  rm -f estmc_out.mat estmc_out_nc.mat
  echo "done $seed $(date +%T)"
done
