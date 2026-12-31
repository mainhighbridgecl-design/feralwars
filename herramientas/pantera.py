"""Pantera Muay Thai (Selva Esmeralda, Nv 34, minijefe), hecha desde cero: Nin, el invicto.

Quién es: un peleador negro como la piedra que le da el nombre (นิล, nin). Vive para pelear. Mil peleas, ninguna perdida: de cada rival grande guarda un brazalete. Saluda antes de pegar, espera a que te pares y no le pega al
caído. No habla y no invoca nada.

Pelea con electricidad. Le corre por los tatuajes: en la pelea se enciende primero la parte del cuerpo que va a pegar. Son ocho armas: puños, codos, rodillas y canillas.

    python3 herramientas/pantera.py salida.glb

Ejes: y arriba, +z adelante, «D» = +x. Medidas en bloques: 2,25 hasta las orejas (el Maine Coon mide 1,83).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pantera_formas import *
from blando import Blando
RAIZ = os.path.dirname(AQUI); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/pantera/Pantera_muay_thai.glb'); NOMBRE = 'Pantera_muay_thai'
KCAB = 1.36                                                     # la cabeza se modela cómoda y después se agranda
def construir(luz=True, piezas_fx=False):
    """luz: hornear la sombra de los rincones en los colores (para el juego). Para la lámina no hace falta: la luz de pantera_luz.py ya la calcula."""
    import pantera_cara as K, pantera_cuerpo as B, pantera_ropa as R, pantera_fx as F
    B.LUCES.clear(); m = Blando(NOMBRE, 23); m.jit, m.jit_p = .035, .04; materiales(m); m.pieza(NOMBRE, (0, 0, 0)); K.cabeza(m); B.pz_cara(m); R.mongkhon(m); R.colgantes(m, 'Mongkhon'); c = K.HC + V(0, -.15, -.05); agranda(m, [n for n in m.orden if n != NOMBRE], c, KCAB)
    for q in list(R.MK): b, v = R.MK[q]; R.MK[q] = (c + (b - c)*KCAB, v*KCAB)
    B.cuerpo(m); R.ropa(m); piezas_fx and F.piezas(m)          # los efectos ya no son piezas: son partículas y relámpagos (muay_thai_efectos.py)
    m.madre = {n: m.piezas[n]['padre'] for n in m.orden}; m.madre['Cabeza'] = 'Cuello'          # quién cuelga de quién lo lleva el actor; en el archivo todas cuelgan de la raíz
    for n in m.orden[1:]: m.piezas[n]['padre'] = NOMBRE
    luz and hornear_luz(m); return m
def hornear_luz(m):
    """Sombra de contacto por grupos: lo que se mueve suelto no le deja mancha a lo demás."""
    luz = dict(sin_mats=SIN_LUZ, minimo=.50, gama=.85, tinte=(1.0, .93, .96), suelo=-1e9); viva = [n for n in m.orden if m.piezas[n]['escala'] > .5 and m.piezas[n]['caras'] and not n.startswith('Luz')]
    G = dict(cabeza=('Cabeza', 'Mandibula', 'Nariz', 'Ojo', 'Parpado', 'Bajo', 'Ceja', 'Oreja'), corona=('Mongkhon', 'Ramo'), tronco=('Tronco', 'Pretina', 'Faja', 'Short'), brazos=('PielBrazo', 'Brazo', 'Antebrazo', 'Codo', 'Mano', 'Dedos', 'Yemas', 'Pulgar'), piernas=('PielPierna', 'Rodilla', 'Canilla', 'Pie', 'Punta'), cola=('PielCola',), sueltos=('Pano', 'Cinta', 'Hebra', 'Guirnalda', 'Borla', 'Trofeos', 'FarolB'))
    for g, q in G.items():
        for l in ('D', 'I') if g in ('brazos', 'piernas') else ('',): mios = [n for n in viva if n.startswith(q) and (not l or n.endswith(l) or n[-2:-1] == l) and not (g == 'cabeza' and n.startswith('Mongkhon'))]; mios and m.hornear_luz(sin_piezas=[n for n in m.orden if n not in mios], dist=dict(cabeza=.20, tronco=.18, brazos=.11, piernas=.15).get(g, .08), **luz)
def guardar(m, ruta): os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); return m.escribir(ruta, sueltas=[n for n in m.orden if n.startswith('Fx')])
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; m = construir(); m.clip('Reposo', .1, lambda t: {}); print(guardar(m, a[0] if a else SALIDA), len(m.orden), 'piezas')
