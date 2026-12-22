#!/bin/bash
m=$1; c=$2
cd /home/claude/jac2/run_$m
mkdir -p c$c && cd c$c && cp ../*.mod ../*.m ../*.inc ../realdata.mat . 2>/dev/null
octave --no-gui --eval "addpath /usr/lib/dynare/matlab; j2_dir='/home/claude/jac2'; j2_model='$m'; j2_chain=$c; j2_n=100000; j2_seed=$((100*${m:1}+c)); dynare j2_$m noclearall nograph" > log.txt 2>&1
echo "done $m $c $(date +%T)"
