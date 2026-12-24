#!/bin/bash
# muestra.sh escena.json "t1,t2,..." columnas salida [ancho] [lineas] : fotos de una escena, con el reloj de película
cd /home/claude/gatos-vs-perros
N=$(basename "$1" .json); D=/tmp/peli/m_$N; mkdir -p "$D"
rm -f "${D:?}"/*.jpg
[ -d "/tmp/peli/casa_$N" ] || cp -r /root/.local/share "/tmp/peli/casa_$N"
export XDG_DATA_HOME=/tmp/peli/casa_$N
head -c 8 /dev/zero > "/dev/shm/reloj_$N"
export ESCENA=$1 FOTOS=$D MUESTRAS="$2" RELOJ=/dev/shm/reloj_$N
/tmp/mc3/corre.sh /tmp/peli/$N.log 500 xvfb-run -a -s "-screen 0 1280x720x24" env LD_PRELOAD=/tmp/peli/reloj.so LP_NUM_THREADS=${HILOS:-2} /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path . --rendering-method gl_compatibility --rendering-driver opengl3 --resolution ${5:-960x540} --fixed-fps ${FPS:-30} res://herramientas/maine_coon_pelicula/peli.tscn -- --servidor=127.0.0.1 --clave_servidor=defaultkey
grep -v "ALSA\|^$\|Texture with\|~Utilities\|alsa\|audio\|V-Sync\|vsync\|OpenGL\|Godot Engine\|CalidadAuto\|ERR_CANT_OPEN\|leaked\|RID of\|at: _free\|at: cleanup\|still in use\|at: clear" /tmp/peli/$N.log | cut -c1-220 | tail -${6:-14}
python3 - "$3" "$4" "$D" <<'P'
import sys,glob,cv2,numpy as np
c=int(sys.argv[1]); f=sorted(glob.glob(sys.argv[3]+'/*.jpg')); I=[cv2.imread(x) for x in f]
if I:
    if I[0].shape[1]*c>2400:
        e=2400/(I[0].shape[1]*c); I=[cv2.resize(x,None,fx=e,fy=e,interpolation=cv2.INTER_AREA) for x in I]
    for x,p in zip(I,f):
        s=p.split('_')[-1][:-4]; cv2.putText(x,s,(8,26),0,.7,(0,0,0),4); cv2.putText(x,s,(8,26),0,.7,(255,255,255),2)
    while len(I)%c: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]), [1,88])
print(len(f),'fotos')
P
