#!/bin/bash
# filma.sh <json sin extensión> ... : uno detrás de otro, con reintento
cd /tmp/lobo; for c in "$@"; do for k in 1 2 3; do
 timeout ${LIM:-7000} xvfb-run -a -s "-screen 0 1600x900x24" /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path /tmp/lobo --rendering-method gl_compatibility --resolution ${RES:-1280x720} -s pelicula.gd -- /tmp/lobo/$c.json > /tmp/lobo/log_$c.txt 2>&1 && break; done
 echo "$c $(grep -o 'cuadros.*' /tmp/lobo/log_$c.txt) intento $k $(date +%H:%M:%S)"; done
