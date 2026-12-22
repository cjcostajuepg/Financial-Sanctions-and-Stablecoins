#!/bin/bash
cd "$(dirname "$0")"
for pair in "1 0.5" "5 2.5" "10 5" "20 10" "30 15" "50 25"; do
  set -- $pair
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_pf noclearall -DPOSTERIOR -DSHM=$1 -DSHX=$2; cf_tag = ['_posterior_m$1_x$2']; welfare" > logs_gridpost_m$1_x$2.log 2>&1
  echo "done $1 $2"
done
