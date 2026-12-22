"""Mapache Chatarrero para el juego: escribe arte3d/monstruos/mapache/ (el modelo con esqueleto y las piezas sueltas que vuelan).

    python3 herramientas/mapache_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

Igual que ardilla_juego.py (mismo esqueleto, 31 animaciones y tres tamaños), con el modelo de mapache.py. En el juego lo mueve el mismo
juego3d/combate/ardilla_bellotera.gd ("kit": "mapache"), con sus sueltas (chapita y estrella) y su voz (juego/audio/efectos/mapache_*.ogg).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapache
import ardilla as L
from ardilla_juego import TAMANOS, suelta
from aligerar import caras_vistas

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/mapache')

if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); C = mapache.clips_del_mapache(); C.PARA_JUEGO = True
    m = L.construir(False); m.nombre = 'Mapache_chatarrero'; C.animar(m, set(a[1].split(',')) if len(a) > 1 else None, C.CLIPS_JUEGO)
    ve = caras_vistas(m, siempre=[n for n in m.orden if n.startswith('Fx')]) if len(a) < 2 else None
    print(m.escribir_juego(ruta, bajo=TAMANOS, ve=ve, ralear=(.004, .0004, .004)))
    if not a:
        for pieza, nombre in (('FxBel0', 'bellota'), ('FxEstrella0', 'estrella')): print(nombre, suelta(m, pieza, os.path.join(CARPETA, nombre + '.glb')))
