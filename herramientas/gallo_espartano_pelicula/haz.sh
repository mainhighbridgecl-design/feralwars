#!/bin/bash
# haz.sh Clip,Clip [salida.glb] : manda la orden al taller y espera
while [ ! -p /tmp/gallo/orden ]; do sleep 1; done
S=${2:-/tmp/gallo/M/gallo.glb}; rm -f $S.fin; echo "$S $1" > /tmp/gallo/orden
for i in $(seq 1 ${ESPERA:-580}); do [ -f $S.fin ] && break; sleep 1; done; tail -${LINEAS:-12} $S.txt; [ -f $S.fin ] || echo "SIGUE CORRIENDO"
