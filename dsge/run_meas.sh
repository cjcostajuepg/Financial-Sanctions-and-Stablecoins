#!/bin/bash
v=$1; m=$2; d=/home/claude/jac2/meas_${v}_$m
cd $d
octave --no-gui --eval "addpath /usr/lib/dynare/matlab; j2_dir='$d'; j2_model='$m'; j2_chain=2; j2_n=60000; j2_seed=$((500+${m:1})); dynare j2_$m noclearall nograph" > log.txt 2>&1
echo "done $v $m $(date +%T)"
