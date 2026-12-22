#!/bin/bash
# Evaluates the log kernels at the bridge proposals for each target
run_one () {  # dir run target
  cd $1; cp /home/claude/dsge/est_body.inc /home/claude/dsge/kernel_eval.m .
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; prop_in='/home/claude/bridge/$3_prop.csv'; kern_out='/home/claude/bridge/$3_kern.csv'; dynare $2 noclearall nograph -DKERNEL" > kern_$3.log 2>&1
  echo "done $3 $(date +%T)"
}
run_one /home/claude/mhm_est_m0_o2_sd10 est_m0_o2_sd10 m0_o2
run_one /home/claude/mhm_est_m1_o2_sd10 est_m1_o2_sd10 m1_o2
run_one /home/claude/mhm_est_m2_o2_sd10 est_m2_o2_sd10 m2_o2
run_one /home/claude/chain1 est_m2_o4_sd10 m2_regionL
run_one /home/claude/chain1 est_m2_o4_sd10 m2_regionH
