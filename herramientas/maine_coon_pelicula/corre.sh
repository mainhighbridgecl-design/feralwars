#!/bin/bash
# corre.sh log segundos_max cmd... : corre y corta apenas aparece un error de script que lo deja colgado
L=$1; M=$2; shift 2
"$@" > $L 2>&1 &
P=$!; n=0
while kill -0 $P 2>/dev/null; do
  sleep 1; n=$((n+1))
  if [ $n -ge $M ] || grep -q "Parse Error\|Failed to load script\|Compile Error" $L; then sleep 1; pkill -TERM -P $P 2>/dev/null; kill $P 2>/dev/null; echo "CORTADO a los $n s"; break; fi
done
wait $P 2>/dev/null
