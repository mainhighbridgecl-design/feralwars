#!/bin/bash
# visor.sh Accion:t[,:t2,Accion2:t...] | combate : prueba el visor del paquete (carpeta en paquete_dir.txt) y deja las fotos en /tmp/lobo/vi
d=$(head -1 /tmp/lobo/paquete_dir.txt); mkdir -p /tmp/lobo/vi; LP_NUM_THREADS=${HILOS:-1} timeout 580 xvfb-run -a -s "-screen 0 1600x900x24" /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path "$d" --rendering-method gl_compatibility --resolution 1280x720 --fixed-fps 30 -s /tmp/lobo/prueba_visor.gd -- /tmp/lobo/vi "$1" 2>&1 | grep -E "SCRIPT|ERROR|COMBATE|LISTO|at:|Parse" | grep -v "status < 0\|audio_driver\|audio_server"
