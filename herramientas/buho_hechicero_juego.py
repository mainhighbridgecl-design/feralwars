"""Búho hechicero (108) para el juego: escribe arte3d/monstruos/buho/modelo.glb (esqueleto, sus animaciones y cuatro mallas).

    python3 herramientas/buho_hechicero_juego.py [salida.glb]              tarda unos ocho minutos: hornea las 42 animaciones

El modelo se diseña en buho_hechicero.py, se anima en buho_hechicero_clips.py y buho_hechicero_aire.py, y sus sonidos salen de
buho_hechicero_sonidos.py --juego. Lo mueve y le pone los ataques juego3d/combate/buho_hechicero.gd; lo pinta juego3d/materiales/facetado.gdshader.

El búho de cajas de antes sigue en arte3d/monstruos/buho_antiguo/: lo usan el Búho del Rey y el Búho nival.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import buho_hechicero as B
from aligerar import caras_vistas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIN_CLIPS = ('Derrotado', 'Parada')                                     # el juego no las usa: el caído se borra y no para golpes (sería darle más vida)
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara, los libros y las alas
CARA = {'Cabeza': 1.3, 'Pico': 1.6, 'Mandibula': 1.5, 'Perla': 1.2, **{f'{p}{q}': 2.0 for p in ('Ojo', 'Pupila', 'Nina', 'Lustre') for q in 'DI'}, 'ParpadoD': 1.6, 'ParpadoI': 1.6, **{f'Cejon{q}{i}': 1.3 for q in 'DI' for i in range(4)}}
ALAS = {f'{p}{q}{i}{k}': 1.15 for p in ('Pri', 'Sec', 'Ter') for q in 'DI' for i in range(9) for k in ('', 'a', 'b')}
MEDIA = {**CARA, **ALAS, 'Baston': 1.2, 'Tintero': .8, 'Reloj': .8, 'Pergaminos': .8}
NO_BAJA = ('Tintero', 'Reloj', 'Pergaminos', 'Colgante', 'LustreD', 'LustreI', 'EquisD', 'EquisI', 'ParLibro', 'PulgarD', 'PulgarI', 'PuntasD', 'PuntasI')
BAJA = {**CARA, **ALAS, 'Cabeza': 1.1, 'MusloD': .7, 'MusloI': .7, 'CanillaD': .7, 'CanillaI': .7, 'Cadera': .7, 'Cuello': .7, **{n: 0 for n in NO_BAJA}}
N_MEDIA, N_BAJA, N_EFECTOS = 14000, 5200, 15000


def preparar(m):
    """Saca lo que el juego no usa: animaciones, piezas que no aparecen en ninguna y las caras que no se ven nunca."""
    m.clips = [c for c in m.clips if c[0].replace('_loop', '') not in SIN_CLIPS]; fx = B.efectos_de(m); usa = {n: set() for n in fx}
    for nombre, dur, pose, _ in m.clips:
        for t in np.linspace(0, dur, max(2, int(dur*30) + 1)):
            p = pose(float(t))
            for n in fx:
                if n in p and np.abs(np.asarray(p[n].get('s', m.piezas[n]['escala']), float)).max() > .03: usa[n].add(nombre.replace('_loop', ''))
    van = [n for n in fx if usa[n]]; print('efectos que no salen nunca:', [n for n in fx if not usa[n]]); print('sin efectos:', sorted({c[0].replace('_loop', '') for c in m.clips} - set().union(*usa.values())))
    blandas = [n for n in m.orden if n in m.blandas]; return [n for n in fx if not usa[n]], van, caras_vistas(m, fuera=fx + blandas, cada=.45, n_lados=22)


def escribir(m, ruta, no_van, fx, ve):
    # las estelas van cosidas punto con punto y las chispas ya son mínimas: eso no se aligera
    peso = {n: 6.0 if n.startswith('Estela') else 3.0 if n.startswith(('Estre', 'Filo', 'Luna', 'Destello', 'Vuelta')) else .55 if n.startswith(('Humo', 'Polvo', 'Humito')) else .8 if n.startswith(('Marca', 'Circulo')) else 1.0 for n in fx}
    madres = {q['padre'] for q in m.piezas.values()}
    def fino(n):
        """Cuánto se puede apartar cada pieza al borrar claves (giro, lugar, escala): fino lo que lleva otras encima, menos las puntas, y suelto lo que titila."""
        if n.startswith(('Llama', 'Fria', 'Estre', 'Plumon')): return .06, .010, .06
        if n in fx: return .020, .005, .020
        if n.startswith(('Pri', 'Sec', 'Ter', 'Fal')): return .015, .0020, .015
        return (.0045, .0006, .006) if n in madres else (.010, .0014, .012)
    return m.escribir_juego(ruta, fuera=no_van, sueltas=fx, niveles=[('PielMedia', N_MEDIA, MEDIA, 40), ('PielBaja', N_BAJA, BAJA, 80)], efectos=(N_EFECTOS, peso, 40), ralear=fino, ve=ve)


if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/monstruos/buho/modelo.glb')
    m = B.construir(); print(escribir(m, ruta, *preparar(m)))
