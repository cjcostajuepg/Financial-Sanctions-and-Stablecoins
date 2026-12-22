#!/bin/bash
# Model-selection Monte Carlo: $1 work dir, $2 DGP (1 or 2), seeds $3..$4; results in dsge/sel
W=$1; G=$2; mkdir -p $W /home/claude/dsge/sel
cd /home/claude/dsge
cp simsel_m$G.mod simsel_m${G}_steadystate.m simsel_body.inc simsel_post.m estsel_m1.mod estsel_m2.mod estsel_m1_steadystate.m estsel_m2_steadystate.m estsel_body.inc crypto_sanctions_core.inc ss_common.m $W/
cd $W
for seed in $(seq $3 $4); do
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare simsel_m$G noclearall -DSEED=$seed" > sim.log 2>&1
  for m in 1 2; do
    rm -f sel_estsel_m$m.mat
    octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare estsel_m$m noclearall" > est$m.log 2>&1
    [ -f sel_estsel_m$m.mat ] && cp sel_estsel_m$m.mat /home/claude/dsge/sel/dgp${G}_seed${seed}_m$m.mat
  done
  echo "done dgp$G seed $seed $(date +%T)"
done
