"""Cangrejo gigante (el maestro) para el juego: escribe arte3d/monstruos/cangrejo_gigante/modelo.glb.

    python3 herramientas/cangrejo_maestro_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

Como el de su alumno (cangrejo_juego.py): «Piel», «PielMedia», «PielBaja» y «PielEfectos», con el mismo esqueleto. Se diseña en
cangrejo_maestro.py y se anima en cangrejo_maestro_clips.py; lo mueve juego3d/combate/cangrejo_maestro.gd. Mide lo mismo que el alumno: el doble
de tamaño se lo da "escala" (monstruos.json). Lo que tira (arpón, perla, remolino, estrella) es lo de su alumno, agrandado por el juego.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cangrejo_juego as J, cangrejo_clips as K, cangrejo_maestro as L, cangrejo_maestro_clips as C

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/cangrejo_gigante')
PELOS = {'Barba': 1.3, 'Barba1': 1.2, **{f'{n}{l}': 1.4 for l in 'DI' for n in ('Bigote', 'Bigote2')}, 'Mono': 1.1}          # las canas se leen de lejos
MEDIA = {**J.MEDIA, **PELOS}; BAJA = {**J.BAJA, **PELOS, 'Elastico': 1.2}
N_MEDIA, N_BAJA = 10000, 4200
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd

if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); K.PARA_JUEGO = True; os.makedirs(os.path.dirname(ruta), exist_ok=True)
    m = L.construir(); m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith('Fx')]); C.animar(m, set(a[1].split(',')) if len(a) > 1 else None, [(NOMBRES.get(n, n), T, f) for n, T, f in C.clips()]); fx = [n for n in m.orden if n.startswith('Fx')]
    usan, vistas = [], set()          # qué clips muestran piezas de «PielEfectos» (la lista con_efectos de cangrejo_maestro.gd), y cuáles
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fx if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v
        if v: usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan); print('piezas:', sorted(vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    print(m.escribir_juego(ruta, fuera=[n for n in fx if n not in vistas], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 80)], ralear=(.004, .0004, .004)))
