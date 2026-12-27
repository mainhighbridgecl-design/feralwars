"""Zorrillo Granadero para el juego: escribe arte3d/monstruos/zorrillo_granadero/ (modelo.glb, mina.glb y charco.glb) y juego/datos/ataques_zorrillo_granadero.json.

    python3 herramientas/zorrillo_juego.py               todo (unos minutos)
    python3 herramientas/zorrillo_juego.py cosas         solo la mina y el charco
    python3 herramientas/zorrillo_juego.py tabla         solo la tabla, con los modelos que quedaron en /tmp/zorrillo_juego de la última vez

Es el mismo modelo de zorrillo.py en su versión para jugar (ZORRILLO_JUEGO): sin los avisos del piso, los charcos ni los estados del rival, que los pone el
juego cuando le consta que pegó; las palabras miran al jugador; la ráfaga barre parejo, el cinturón cae en rueda con un hueco al medio y el salto cohete
no se corre, porque lo lleva juego3d/combate/zorrillo_granadero.gd.
"""
import os, sys
os.environ['ZORRILLO_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import zorrillo_tecnicas as ZT

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
FUERA = {'Derrotado_loop', 'Bloqueo', 'Duerme_loop', 'Recargar'}          # el juego no los usa
CORTA = dict(Muerte=5.2, Trinchera=5.3, Mina=2.6)          # segundos: lo que sigue no se ve nunca
# de lejos se lo reconoce por la cara, las rayas de la cola y Margarita: esas piezas conservan más detalle
PESO = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Ojo', 1.8), ('Iris', 1.8), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.6), ('Oreja', 1.2))}
PESO.update({f'Pupila{l}': 4.5 for l in 'DI'}, **{f'Globo{l}': 2.2 for l in 'DI'}, **{f'Petalo{i}': 4.0 for i in range(9)}, Tallo0=4.0, Tallo1=4.0, Flor=2.4)
PESO.update(Letrero=3.5, Cabeza=1.6, Mandibula=1.3, Casco=1.4, Arma=1.5, Tambor=1.2, MeCuerpo=2.6, MeCabeza=1.8, Mechita=1.8)
PESO.update({n: .4 for n in ('Sacos', 'Mesa', 'Foto', 'Banca', 'Ducha', 'MascaritaO', 'MascaritaC', 'Mascara', 'MinaO', 'Reservado', 'Colonia', 'Patito', 'Plato', 'Plato2', 'MareoI', 'MareoD', 'PolCasco')})          # salen un rato
CARPETA = '/tmp/zorrillo_juego'; DESTINO = os.path.join(RAIZ, 'arte3d/monstruos/zorrillo_granadero')
CARA = os.path.join(CARPETA, 'Zorrillo_granadero.glb'); RIVAL = os.path.join(CARPETA, 'Recluta_del_zorrillo.glb')

def recorta(clips): return [(NOMBRES.get(n, n), min(T, CORTA.get(n, T)), *mas) for n, T, *mas in clips if n not in FUERA]
def poda(m):
    """Saca las piezas de efecto que ningún clip muestra: pesan y no se ven nunca."""
    vi = set()
    for _, T, pose, fps in m.clips:
        for i in range(int(round(T*fps)) + 1): vi |= {n for n, q in pose(i/fps).items() if n not in vi and n.startswith('Fx') and 's' in q and float(np.max(np.abs(q['s']))) > .02}
    fu = [n for n in m.orden if n.startswith('Fx') and n not in vi and not any(m.piezas[h]['padre'] == n for h in m.orden)]
    for n in fu: m.orden.remove(n); del m.piezas[n]
    return fu

def modelo():
    import zorrillo
    m = zorrillo.construir(True); os.makedirs(CARPETA, exist_ok=True); m.clips = recorta(m.clips); m.rival.clips = recorta(m.rival.clips); print('sin uso:', *poda(m))
    m.escribir(CARA); m.rival.escribir(RIVAL); print('enteros en', CARPETA)          # de estos lee zorrillo_tecnicas.py
    fx = [n for n in m.orden if n.startswith('Fx')]; hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    ruta = os.path.join(DESTINO, 'modelo.glb'); os.makedirs(DESTINO, exist_ok=True)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', 14000, PESO), ('PielBaja', 5000, PESO)], entera=(40000, PESO, 26), efectos=(12000, {}), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')
def cosas():
    """Lo que queda en el piso cuando él ya hizo su parte: la mina que espera y el charco de huevo."""
    from prismas import Modelo; import zorrillo as Zo, zorrillo_fx; os.makedirs(DESTINO, exist_ok=True)
    for pieza, nombre in (('FxMina', 'mina'), ('FxCharco', 'charco')):
        m = Modelo(nombre, 41); Zo.materiales(m); m.pieza('Zorrillo', (0, 0, 0)); zorrillo_fx.piezas(m); fuera = [n for n in m.orden if n not in ('Zorrillo', pieza)]
        for n in fuera: m.orden.remove(n); del m.piezas[n]
        m.piezas[pieza]['escala'] = 1.0; m.clips = []; ruta = os.path.join(DESTINO, nombre + '.glb'); print(m.escribir_juego(ruta, bajo=0), round(os.path.getsize(ruta)/1e3), 'KB')

if __name__ == '__main__':
    q = sys.argv[1:2]
    if q in ([], ['cosas']): cosas()
    if q == []: modelo()
    if q in ([], ['tabla']): ZT.escribe(CARA, RIVAL)
