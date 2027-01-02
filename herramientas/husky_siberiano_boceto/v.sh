#!/bin/bash
# v.sh pose salida "cam1 cam2" "cam3 cam4": arma y mira de una vez
cd "$(dirname "$0")"; python3 arma.py 30 $1 2>&1 | tail -${N:-12}; python3 ver.py $1 $3 --o=/tmp/hs/$2.jpg & [ -n "$4" ] && python3 ver.py $1 $4 --o=/tmp/hs/$2c.jpg --h=620 & wait
