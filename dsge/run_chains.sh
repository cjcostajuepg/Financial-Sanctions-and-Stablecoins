#!/bin/bash
# Runs MCMC chains k in $3.. (two at a time): MH draws $1, mode/proposal file $2
MH=$1; MF=$2; shift 2
for k in "$@"; do
  (cd /home/claude/chain$k && octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare est_m2_o4_sd10 noclearall nograph -DMH=$MH -DMODEFILE -DSEEDMH=$((100+k)) -DJSCALE=$JS -DINITSCALE=$IS" > mh_$MF.log 2>&1; echo "chain $k done $(date +%T)") &
  if (( k % 2 == 0 )); then wait; fi
done
wait
