"""Ardilla bellotera para el juego: escribe arte3d/monstruos/ardilla_bellotera/ (el modelo con esqueleto y las piezas sueltas que vuelan).

    python3 herramientas/ardilla_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae una malla con esqueleto, 31 animaciones y tres tamaños: «Piel» (de cerca), «PielMedia» y «PielBaja» (de lejos o en
celulares viejos). En el bosque puede haber quince ardillas a la vista: cada una usa la que le toca según qué tan lejos está.
La diseñan ardilla.py y ardilla_clips.py; la mueve y le pone los ataques juego3d/combate/ardilla_bellotera.gd; la pinta
juego3d/materiales/facetado.gdshader. Los disparos y las bellotas que llueven los mueve el juego: usa bellota.glb y estrella.glb.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ardilla as L, ardilla_clips as C
from aligerar import caras_vistas
from prismas import Modelo

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/ardilla_bellotera')
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', .9), ('Pupila', 1), ('Ojo', 1), ('Ceja', 1), ('Risa', .7), ('Equis', .6))}
TAMANOS = {'PielMedia': {'_': .29, 'Pluma': 1, 'CaraA': .8, 'Cabeza': .45, 'Cadera': .45, **OJOS},          # parte de los triángulos que se queda cada pieza
           'PielBaja': {'_': .085, 'Pluma': .45, 'Cabeza': .13, 'Cola5': .12, 'Cola6': .12, 'Cola7': .14, 'CaraA': .4, **{n: v*.45 for n, v in OJOS.items()}}}


def suelta(m, pieza, ruta, escala=1.0):
    """Una pieza sola, centrada en su pivote (una bellota de munición, una estrella de golpe)."""
    q = Modelo(pieza, 1); q.mats = m.mats; q.pieza('Pieza', (0, 0, 0)); o = m.piezas[pieza]['pivote']
    for p, n, c, mt in m.piezas[pieza]['caras']: q.cara((np.asarray(p) - o)*escala, n, c, mt)
    return q.escribir_juego(ruta, bajo=0)


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); C.PARA_JUEGO = True
    m = L.construir(False); C.animar(m, set(a[1].split(',')) if len(a) > 1 else None, C.CLIPS_JUEGO)
    ve = caras_vistas(m, siempre=[n for n in m.orden if n.startswith('Fx')]) if len(a) < 2 else None
    print(m.escribir_juego(ruta, bajo=TAMANOS, ve=ve, ralear=(.004, .0004, .004)))
    if not a:
        for pieza, nombre in (('FxBel0', 'bellota'), ('FxEstrella0', 'estrella')): print(nombre, suelta(m, pieza, os.path.join(CARPETA, nombre + '.glb')))
