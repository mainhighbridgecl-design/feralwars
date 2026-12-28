#!/bin/bash
# filma_todo.sh n : la película entera entre n procesos; si uno se cae, sigue donde iba
cd "$(dirname "$0")"; n=$1; mkdir -p cuadros
for i in $(seq 0 $((n-1))); do (for k in 1 2 3 4; do python3 filma.py cuadros 1280 720 3 $n/$i todo >> /tmp/filma$i.log 2>&1 && break; sleep 3; done) & done; wait
