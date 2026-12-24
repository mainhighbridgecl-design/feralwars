"""De la vista previa al juego: lo que comparten los <id>_juego.py de los monstruos con esqueleto hechos con prismas.py (Lobo feroz, Gallo espartano,
Erizo espadachín y los que vengan).

    python3 herramientas/al_juego.py hornear lobo_feroz /tmp/lobo.pkl      modela, anima y guarda todo ya horneado (tarda minutos)
    m = al_juego.cargar('/tmp/lobo.pkl', 'lobo_feroz')                     lo trae en segundos: así se prueban las mallas livianas sin volver a animar

Después cada <id>_juego.py saca lo que el juego no usa, junta las piezas que nunca se mueven, elige cuánto cuidar cada una y llama a escribir().
"""
import importlib, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prismas
from aligerar import caras_vistas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Horneado:
    """Una animación ya calculada: cuadro -> {pieza: giro, lugar, escala}."""
    def __init__(s, z, dur): s.z, s.dur = z, dur
    def __call__(s, t): k = len(s.z) - 1; return s.z[min(k, max(0, int(round(t/s.dur*k))))]


def hornear(modulo, ruta=None):
    t0 = time.time(); m = importlib.import_module(modulo).construir()
    for i, (n, T, pose, fps) in enumerate(m.clips): k = max(1, int(round(T*fps))); m.clips[i] = (n, T, Horneado([pose(T*j/k) for j in range(k + 1)], T), fps)
    if ruta: import cloudpickle; cloudpickle.dump(dict(piezas=m.piezas, orden=m.orden, mats=m.mats, blandas=m.blandas, clips=m.clips, escala=m.escala, nombre=m.nombre, extra=getattr(m, 'extra', None)), open(ruta, 'wb'))                                        # cloudpickle, porque las telas guardan funciones
    print(modulo, len(m.orden), 'piezas', len(m.clips), 'animaciones', '%.0f s' % (time.time() - t0), flush=True); return m


def cargar(ruta, modulo):
    """El modelo horneado, si está guardado; si no, lo hace."""
    if not ruta or not os.path.exists(ruta): return hornear(modulo, ruta)
    import cloudpickle; d = cloudpickle.load(open(ruta, 'rb')); m = prismas.Modelo(d['nombre'], 5)
    for k in ('piezas', 'orden', 'mats', 'blandas', 'clips', 'escala'): setattr(m, k, d[k])
    m.extra = d.get('extra'); return m


def saca_clips(m, fuera):
    m.clips = [c for c in m.clips if c[0].replace('_loop', '') not in fuera]


def usados(m, fx, paso=30):
    """Qué efectos salen en cada animación: {efecto: {animaciones}}."""
    usa = {n: set() for n in fx}
    for nombre, dur, pose, _ in m.clips:
        for t in np.linspace(0, dur, max(2, int(dur*paso) + 1)):
            p = pose(float(t))
            for n in fx:
                if n in p and np.abs(np.asarray(p[n].get('s', m.piezas[n]['escala']), float)).max() > .03: usa[n].add(nombre.replace('_loop', ''))
    return usa


def fundir(m, menos=(), tol=(.0025, .0008, .004)):
    """Las piezas que en ninguna animación se mueven respecto de su madre pasan a ser parte de ella: menos huesos y menos pistas. Devuelve cuáles."""
    mueve = set(menos)
    for _, dur, pose, fps in m.clips:
        for t in np.linspace(0, dur, max(2, int(dur*min(fps, 30)) + 1)):
            p = pose(float(t))
            for n, q in p.items():
                if n in mueve or n not in m.piezas: continue
                if ('r' in q and np.abs(np.asarray(q['r'], float) - np.eye(3)).max() > tol[0]) or ('t' in q and np.abs(np.asarray(q['t'], float)).max() > tol[1]) or ('s' in q and np.abs(np.asarray(q['s'], float) - m.piezas[n]['escala']).max() > tol[2]): mueve.add(n)
    van = [n for n in m.orden if n not in mueve and m.piezas[n]['padre'] and m.piezas[n]['escala'] == 1.0 and n not in m.blandas]
    for n in van:
        q = m.piezas[n]; m.piezas[q['padre']]['caras'] += q['caras']
        for h in m.piezas.values():
            if h['padre'] == n: h['padre'] = q['padre']
        del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; return van


def fino(m, fx, sueltas=()):
    """Para escribir_juego(ralear=): cuánto se puede apartar cada pieza al borrar claves de animación (giro, lugar, escala). Fino lo que lleva otras
    encima; más suelto las puntas, lo que ondea (sueltas: comienzos de nombre) y los efectos."""
    madres = {q['padre'] for q in m.piezas.values()}; sueltas = tuple(sueltas)
    def f(n):
        if n in fx: return .020, .005, .020
        if sueltas and n.startswith(sueltas): return .015, .0020, .015
        return (.0045, .0006, .006) if n in madres else (.010, .0014, .012)
    return f


def triangulos(m, nombres): return sum(len(f[0]) - 2 for n in nombres for f in m.piezas[n]['caras'])


if __name__ == '__main__':
    if sys.argv[1] == 'hornear': hornear(sys.argv[2], sys.argv[3])
