#!/bin/bash
# MCMC marginal likelihood (modified harmonic mean) for a mode run: $1 = run name
R=$1; D=/home/claude/mhm_$R
rm -rf $D; mkdir -p $D
cp $R.mod ${R}_steadystate.m est_body.inc crypto_sanctions_core.inc ss_common.m realdata.mat $D/
cd $D
octave --no-gui --eval "runname='$R'; outdir=pwd; run('/home/claude/dsge/mhm_fix.m')" > fix.log 2>&1
octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare $R noclearall nograph -DMH=40000 -DMODEFILE -DSEEDMH=7 -DJSCALE=${JS:-0.25} -DINITSCALE=1" > mhm.log 2>&1
grep -i "modified harmonic\|Log data density" mhm.log | tail -2
