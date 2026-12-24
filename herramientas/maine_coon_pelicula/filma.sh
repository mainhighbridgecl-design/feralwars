#!/bin/bash
# filma.sh escena [escena...] : graba cada una en /tmp/peli/v/<escena>.avi, con sonido
cd /home/claude/gatos-vs-perros; mkdir -p /tmp/peli/v
for N in "$@"; do
  [ -d "/tmp/peli/casa_$N" ] || cp -r /root/.local/share "/tmp/peli/casa_$N"
  export XDG_DATA_HOME=/tmp/peli/casa_$N ESCENA=/tmp/peli/e/$N.json RELOJ=/dev/shm/reloj_$N FOTOS=/tmp/peli/v MUESTRAS="" CLAQUETA=1
  head -c 8 /dev/zero > "/dev/shm/reloj_$N"
  t0=$(date +%s)
  /tmp/mc3/corre.sh /tmp/peli/v_$N.log 1700 xvfb-run -a -s "-screen 0 1280x720x24" env LD_PRELOAD=/tmp/peli/reloj.so LP_NUM_THREADS=${HILOS:-1} /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path . --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 1280x720 --fixed-fps 30 --write-movie /tmp/peli/v/$N.avi res://herramientas/maine_coon_pelicula/peli.tscn -- --servidor=127.0.0.1 --clave_servidor=defaultkey
  echo "$N: $(( $(date +%s) - t0 )) s, $(grep -c 'SCRIPT ERROR' /tmp/peli/v_$N.log) errores, $(ls -la /tmp/peli/v/$N.avi | awk '{print $5}') bytes"
done
