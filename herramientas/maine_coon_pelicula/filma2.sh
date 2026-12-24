#!/bin/bash
# filma2.sh escena... : 640x720; los cuadros por segundo salen del guion (60 = se muestra a la mitad de la velocidad)
cd /home/claude/gatos-vs-perros; mkdir -p /tmp/peli/v
for N in "$@"; do
  [ -d "/tmp/peli/casa_$N" ] || cp -r /root/.local/share "/tmp/peli/casa_$N"
  F=$(python3 -c "import json;print(json.load(open('/tmp/peli/e/$N.json')).get('fps',30))")
  export XDG_DATA_HOME=/tmp/peli/casa_$N ESCENA=/tmp/peli/e/$N.json RELOJ=/dev/shm/reloj_$N FOTOS=/tmp/peli/v MUESTRAS="" CLAQUETA=1
  head -c 8 /dev/zero > "/dev/shm/reloj_$N"
  t0=$(date +%s)
  /tmp/mc3/corre.sh /tmp/peli/v_$N.log 1700 xvfb-run -a -s "-screen 0 1280x720x24" env LD_PRELOAD=/tmp/peli/reloj.so LP_NUM_THREADS=${HILOS:-1} /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path . --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 640x720 --fixed-fps $F --write-movie /tmp/peli/v/$N.avi res://_prueba/peli.tscn -- --servidor=127.0.0.1 --clave_servidor=defaultkey
  echo "$N: $(( $(date +%s) - t0 )) s, $(grep -c 'SCRIPT ERROR' /tmp/peli/v_$N.log) errores, $(ls -la /tmp/peli/v/$N.avi | awk '{print $5}') bytes"
done
