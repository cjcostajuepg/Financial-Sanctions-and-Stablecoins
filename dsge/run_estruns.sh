#!/bin/bash
# Mode estimations for the model comparison, progressive observables and external-moment precision
cd "$(dirname "$0")"
cat estruns/list.txt | xargs -P 2 -I{} sh -c 'octave --no-gui --eval "addpath /usr/lib/dynare/matlab; dynare {} noclearall nograph" > estruns/{}.log 2>&1; echo "done {} $(date +%T)"'
