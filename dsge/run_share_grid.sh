#!/bin/bash
# Sensitivity of the counterfactuals to the scale of crypto settlement (calibration).
cd "$(dirname "$0")"
for pair in "1 0.5" "5 2.5" "10 5" "20 10" "30 15" "50 25" "20 0.5" "20 25" "1 10" "50 10"; do
  set -- $pair
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare crypto_sanctions_pf noclearall -DSHM=$1 -DSHX=$2; cf_tag = ['_m$1_x$2']; welfare" > logs_grid_m$1_x$2.log 2>&1
  echo "done $1 $2"
done
