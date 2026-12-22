#!/bin/bash
v=$1
python3 /home/claude/dsge/bridge_meas.py prep $v
for m in m3 m4; do
  cd /home/claude/jac2/meas_${v}_$m
  octave --no-gui --eval "addpath /usr/lib/dynare/matlab; j2_dir='/home/claude/jac2/meas_${v}_$m'; j2_model='$m'; j2_prop_in='/home/claude/bridge4/meas_$v/${m}_prop.csv'; j2_kern_out='/home/claude/bridge4/meas_$v/${m}_kern.csv'; dynare j2_$m noclearall nograph" > kern.log 2>&1
done
python3 /home/claude/dsge/bridge_meas.py est $v
