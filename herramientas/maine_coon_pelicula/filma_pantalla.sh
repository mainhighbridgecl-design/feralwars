#!/bin/bash
# filma_pantalla.sh escena : lo mismo que filma.sh, para la pantalla de personalizar
cd /home/claude/gatos-vs-perros; N=$1; mkdir -p /tmp/peli/v
export XDG_DATA_HOME=/tmp/peli/casa_${CASA:-0} ESCENA=/tmp/peli/e/$N.json FOTOS=/tmp/peli/v MUESTRAS="" CLAQUETA=1; t0=$(date +%s)
/tmp/mc3/corre.sh /tmp/peli/v_$N.log 2400 xvfb-run -a -s "-screen 0 1280x720x24" env LP_NUM_THREADS=${HILOS:-1} /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path . --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 1280x720 --fixed-fps 30 --write-movie /tmp/peli/v/$N.avi res://herramientas/maine_coon_pelicula/pantalla.tscn -- --servidor=127.0.0.1 --clave_servidor=defaultkey
echo "$N: $(( $(date +%s) - t0 )) s, $(grep -c 'SCRIPT ERROR' /tmp/peli/v_$N.log) errores, $(ls -la /tmp/peli/v/$N.avi | awk '{print $5}') bytes"
