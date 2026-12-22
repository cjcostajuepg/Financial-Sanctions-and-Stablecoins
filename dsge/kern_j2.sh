#!/bin/bash
# kernels at bridge proposals, share coordinates; $1 = m3|m4, then target names
m=$1; shift; d=/home/claude/jac2/kern_$m; mkdir -p $d; cd $d
cp /home/claude/jac2/run_$m/{crypto_sanctions_core.inc,ss_common.m,est_body.inc,jac2_rwmh.m,jac2_target.m,realdata.mat,j2_$m.mod,j2_${m}_steadystate.m} .
for t in "$@"; do
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; j2_dir='/home/claude/jac2'; j2_model='$m'; j2_prop_in='/home/claude/bridge4/${t}_prop.csv'; j2_kern_out='/home/claude/bridge4/${t}_kern.csv'; dynare j2_$m noclearall nograph" > k_$t.log 2>&1
  echo "kern $t $(date +%T)"
done
