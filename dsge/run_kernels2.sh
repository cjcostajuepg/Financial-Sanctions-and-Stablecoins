#!/bin/bash
# Log kernels at the proposals of the region-stability targets (bridge_regions_prep.py)
mkdir -p /home/claude/kern2; cd /home/claude/kern2
cp /home/claude/chain1/est_m2_o4_sd10.mod /home/claude/chain1/est_m2_o4_sd10_steadystate.m /home/claude/chain1/ss_common.m /home/claude/chain1/realdata.mat /home/claude/chain1/mode_start.mat /home/claude/dsge/crypto_sanctions_core.inc .
cp /home/claude/dsge/est_body.inc /home/claude/dsge/kernel_eval.m .
for f in /home/claude/bridge2/*_prop.csv; do
  t=$(basename $f _prop.csv)
  [ -f /home/claude/bridge2/${t}_kern.csv ] && continue
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; prop_in='$f'; kern_out='/home/claude/bridge2/${t}_kern.csv'; dynare est_m2_o4_sd10 noclearall nograph -DKERNEL" > kern_$t.log 2>&1
  echo "done $t $(date +%T)"
done
