#!/bin/bash
# Model comparison M0/M1/M2: mode_compute = 6 (Monte Carlo based), Laplace density
cd "$(dirname "$0")"
cat estruns/list6.txt | xargs -P 2 -I{} sh -c 'mkdir -p cmp_{}; cp {}.mod {}_steadystate.m est_body.inc crypto_sanctions_core.inc ss_common.m realdata.mat cmp_{}/; cd cmp_{}; octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare {} noclearall nograph -DMC=6" > ../estruns/{}_mc6.log 2>&1; echo "done {} $(date +%T)"'
