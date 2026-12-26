"""Bisonte Blindado para el juego: escribe arte3d/monstruos/bisonte_blindado/modelo.glb (una malla con esqueleto y sus clips) y
juego/datos/ataques_bisonte_blindado.json.

    python3 herramientas/bisonte_juego.py               las dos cosas (unos 6 minutos; con meshoptimizer instalado)
    python3 herramientas/bisonte_juego.py tabla         solo la tabla, con los modelos que quedaron en /tmp/bisonte_juego de la última vez

Es el mismo modelo de bisonte.py en su versión para jugar (BISONTE_JUEGO): sin los avisos del piso, ni los estados del que recibe, ni lo que marca un
golpe que alcanzó: eso lo pone el juego. En las carreras (CORRE) el clip corre en su lugar, y lo que avanzaba va aparte, en `ruta`: así
juego3d/combate/bisonte_blindado.gd lo mueve de verdad por el terreno, más corto o más largo según dónde esté el jugador, y se estrella si hay un muro.
"""
import json, os, sys
os.environ['BISONTE_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import bisonte_tecnicas as BT

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
FUERA = {'Saludo', 'Derrotado_loop', 'Bloqueo', 'Duerme_loop', 'Retirada_loop'}          # del video de personalidad: el juego no los usa
CORTA = dict(Muerte=6.6)          # segundos: después ya desapareció
CORRE = ('Embestida', 'Topadora', 'Trineo', 'Planchazo', 'Estampida', 'Se_estrella')
# de lejos se lo reconoce por los cuernos, la cara, el escudo y Bolita: esas piezas conservan más detalle; dedos, lana y utilería se aligeran
PESO = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.6), ('Oreja', 1.2), ('Cuerno', 1.5), ('BoOjo', 1.6), ('Brazo', .8), ('Antebrazo', .8), ('Funda', .5), ('BoBrazo', .7))}
PESO.update(Cabeza=1.3, Mandibula=1.2, Nariz=1.2, Escudo=1.2, BoCuerpo=.9, BoCabeza=1.2, BoCasco=.8, Casco=.8, Visor=.7, **{f'Dedo{l}{i}{t}': .6 for l in 'DI' for i in range(3) for t in 'ab'})
UTILERIA = ('Ovillo', 'OvilloA', 'Palillo0', 'Palillo1', 'Tejido0', 'Tejido1', 'Tejido2', 'BufandaB', 'Mate', 'FlorP', 'Poste0', 'Poste1', 'Mata', 'Tronco', 'PesaB')
PESO.update({n: .45 for n in UTILERIA})
CARPETA = '/tmp/bisonte_juego'
CARA = os.path.join(CARPETA, 'Bisonte_blindado.glb'); RIVAL = os.path.join(CARPETA, 'Recluta_del_bisonte.glb'); RUTAS = os.path.join(CARPETA, 'rutas.json')

def quieto(f):
    """El mismo clip sin lo que avanza."""
    def g(t):
        o = dict(f(t)); q = dict(o.get('Bisonte', {}))
        if 't' in q: x = np.asarray(q['t'], float); q['t'] = np.array([0.0, x[1], 0.0])
        o['Bisonte'] = q; return o
    return g
def ruta(f, T):
    """[segundo, cuánto lleva avanzado hacia adelante], con las claves que hacen falta."""
    n = int(round(T*60)); P = [(i/60, f(i/60).get('Bisonte', {})) for i in range(n + 1)]; z = [0.0]
    for (_, a), (_, b) in zip(P, P[1:]):
        z.append(z[-1] + float(np.asarray(b.get('t', np.zeros(3)), float)[2] - np.asarray(a.get('t', np.zeros(3)), float)[2]))
    K = [0, n]
    def parte(a, b):
        if b - a < 2: return
        e = [abs(z[i] - (z[a] + (z[b] - z[a])*(i - a)/(b - a))) for i in range(a + 1, b)]; k = int(np.argmax(e))
        if e[k] > .012: K.append(a + 1 + k); parte(a, a + 1 + k); parte(a + 1 + k, b)
    parte(0, n); return [[round(i/60, 3), round(float(z[i]), 3)] for i in sorted(set(K))]

def recorta(clips, partes, rutas=None):
    """Cada ataque desde su aviso: lo de antes es un compás de guardia, para que en el video caiga a ritmo."""
    S = []
    for n, T, f, *mas in clips:
        if n in FUERA: continue
        p = partes.get(n, 0.0); T = min(T, CORTA.get(n, T)); h = (lambda t, f=f, p=p: f(t + p)) if p else f; T = round(T - p, 4)
        if rutas is not None and n in CORRE: rutas[n] = ruta(h, T); h = quieto(h)
        S.append((NOMBRES.get(n, n), T, h, *mas))
    return S

def poda(m):
    from punk import poda as q; return q(m)

def modelo(ruta_):
    import bisonte
    m = bisonte.construir(True); partes = BT.partes(); os.makedirs(CARPETA, exist_ok=True); R = {}; m.clips = recorta(m.clips, partes, R); m.rival.clips = recorta(m.rival.clips, partes); json.dump(R, open(RUTAS, 'w')); print('sin uso:', poda(m), '| rutas', {k: (len(v), v[-1]) for k, v in R.items()})
    m.escribir(CARA); m.rival.escribir(RIVAL); print('enteros en', CARPETA)          # de estos lee bisonte_tecnicas.py dónde va el cuerpo del jugador
    fx = [n for n in m.orden if n.startswith('Fx')]; hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    os.makedirs(os.path.dirname(os.path.abspath(ruta_)), exist_ok=True)
    print(m.escribir_juego(ruta_, sueltas=fx, niveles=[('PielMedia', 14000, PESO), ('PielBaja', 5000, dict(PESO, **{n: .2 for n in UTILERIA}))], entera=(40000, PESO, 26), efectos=(16000, dict(FxCrater=1.5)), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta_)/1e6, 1), 'MB')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] != ['tabla']: modelo(a[0] if a else os.path.join(RAIZ, 'arte3d/monstruos/bisonte_blindado/modelo.glb'))
    BT.escribe(CARA, RIVAL, RUTAS)
