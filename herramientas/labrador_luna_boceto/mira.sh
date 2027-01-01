#!/bin/bash
# mira.sh salida "pose cam" "pose cam"…: arma todas en paralelo y las pone en una tira
cd "$(dirname "$0")"; o=$1; shift; python3 arma.py 24 $(for a in "$@"; do echo ${a%% *}; done | sort -u) 2>&1 | grep -v '^ *[~^]*$' | tail -${N:-10}; i=0; L=(); for a in "$@"; do i=$((i+1)); python3 ver.py ${a%% *} "${a#* }" --o=/tmp/lab/_$i.jpg --w=${W:-560} --h=${H:-640} & L+=(/tmp/lab/_$i.jpg); done; wait
python3 -c "
import sys; from PIL import Image; sys.path.insert(0,'.'); from arma import F; F.tira([Image.open(x) for x in sys.argv[2:]], int('${C:-3}')).save(sys.argv[1], quality=90)" /tmp/lab/$o.jpg "${L[@]}"
