"""clases.py escala [nombres]: las fotos del Mastín tibetano Berserker y Chamán, en la misma cornisa. No hace falta horno: simula cada cuadro en el momento.

Cada toma es [clase, clip, segundo, giro, rareza] y la cámara. Las láminas las arma lamina.py (clases, clases_habilidades).
"""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import vivo as VI                                                                                                       # antes que nada: pone delante la carpeta que toca
from vivo import TO, K, F, V, C, G
import mastin_tibetano_clips as CL, mastin_tibetano_clases as QL, importlib, pickle
RANURAS = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); MOD = {'berserker': 'mastin_tibetano_berserker', 'chaman': 'mastin_tibetano_chaman'}

def cuadro(e, ine, cl, t, asienta=1.4):
    """La pose del clip en el segundo t, con el pelo y la tela ya asentados."""
    n, T, f, fx, fps, u = cl; ine.reinicia(); CL._FI.clear(); dt = 1/120
    if n.endswith('_loop'):
        k0 = int(max(1.0, 1.6/T)*T/dt)
        for i in range(k0): r = ine.paso(f((i*dt + t - k0*dt) % T), dt)
        r = ine.paso(f(t), dt)
    else:
        for i in range(int(asienta/dt)): r = ine.paso(f(0.0), dt)
        for i in range(1, int(round(t/dt)) + 1): r = ine.paso(f(i*dt), dt); fx and fx(i*dt, r[1], r[2])
    o, W, pos = r; [q.corrige(o, W, pos) for q in ine.panos if hasattr(q, 'corrige')]
    if fx:
        for n_, (x, R, s) in fx(t, W, pos).items(): pa = e.padre[n_]; o[n_] = dict(r=W[pa].T @ R, t=W[pa].T @ (np.asarray(x, float) - pos[pa]) - (e.P[n_] - e.P[pa]), s=np.maximum(.002, np.ones(3)*s))
    return o

class Cuerpo(VI.Cuerpo):
    def __init__(s, clase):
        sys.path.insert(0, '/tmp/mastin'); import cla                                                                   # el modelo base ya armado, de la mesa de trabajo
        s.clase = clase; s.m, _ = cla.arma(clase); s.se_ven = cla.se_ven; s.e, s.ine = CL.preparar(s.m, G); k = importlib.import_module(MOD[clase]); QL.alma(s.e, s.ine, clase, k); s.cl = {q[0].replace('_loop', ''): q for q in QL.clips(k, s.e, clase)}; s._llena()
    def _llena(s):
        m = s.m; s.piv = {n: np.asarray(m.piezas[n]['pivote'], float) for n in m.orden}; s.D = {}; s.fx = set(G.efectos_de(m)); s.peso = {}
        for n in m.orden:
            por = {}
            for p, nor, c, mt in m.piezas[n]['caras']:
                q = m.mats[mt]; e = np.array(q['emis'], float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); c = np.asarray(c)[:3]*np.array(q['base']); d = por.setdefault(G.ranura_de(mt), ([], [], [], []))
                for a in range(1, len(p) - 1): d[0].append((p[0], p[a], p[a + 1])); d[1].append(c); d[2].append(e); d[3].append(1.0 if q['met'] >= .3 else 0.0)
            s.D[n] = {r: tuple(np.array(x, float) for x in d) for r, d in por.items()}
    def lleva(s, ropa, ojos=0): return s.se_ven(s.clase, ropa if isinstance(ropa, dict) else {r: ropa for r in RANURAS})
    def pinta(s, clip, t, ropa='superior', solo=None):
        p = {n: q for n, q in cuadro(s.e, s.ine, s.cl[clip], t).items() if not n.startswith(('Polvo', 'Roca'))}; s.clips = {clip: (clip, 1, lambda _: p)}; ESC, VI.ESC = VI.ESC, 1.0; D = s.D
        if solo: s.D = {n: q for n, q in D.items() if n in solo}
        try: r = s.cuadro(clip, t, ropa)
        finally: VI.ESC = ESC; s.D = D
        W, X, S = s.mundo(p); return r, X['FarolT'] + W['FarolT'] @ (-G._ejes_arma()[1]*-.10) if s.clase == 'chaman' else V(0, -99, 0)

w2, w3, w4 = (1140, 1240), (752, 900), (558, 640); b = lambda c, t, g=0, r='superior', **k: dict(clase='berserker', clip=c, t=t, giro=g, ropa=r, **k); h = lambda *a, **k: {**b(*a, **k), 'clase': 'chaman'}
T = dict(
 b_heroe=(b('Rabia', .80, 10), C(.02, .98, 0, 8.7, 25, 0), w2), c_heroe=(h('Gran_espiritu', 1.86, 12), C(-.10, 1.20, 0, 8.9, 25, 0), w2),
 b_frente=(b('Idle', .6, 14), C(.0, .92, 0, 8.0, 25, 3), w3), b_espalda=(b('Caminar', .30, 200), C(.0, .90, 0, 7.9, 25, 8), w3), b_ataca=(b('Salto_furioso', .33, 34), C(-.02, 1.62, .0, 9.2, 25, -4), w3),
 b_hachas=(b('Hierro', .25, 6), C(-.02, 1.10, .5, 4.6, 21, 2), w4), b_aldaba=(b('Idle', .6, 16), C(.06, .72, .3, 3.7, 20, 0), w4), b_hombro=(b('Idle', .6, -34), C(.36, 1.24, .1, 3.8, 20, 6), w4), b_cuernos=(b('Idle', .6, -8), C(.02, 1.74, 0, 5.0, 20, 0), w4),
 c_frente=(h('Idle', 2.3, 10), C(-.06, 1.04, 0, 8.6, 25, 3), w3), c_espalda=(h('Caminar', .30, 200), C(.05, 1.03, 0, 8.6, 25, 8), w3), c_ataca=(h('Raices', .36, 14), C(-.02, .74, .2, 7.4, 25, 4), w3),
 c_totem=(h('Idle', .3, -6), C(-.74, 1.26, .4, 5.6, 20, 0), w4), c_nido=(h('Idle', 2.3, -12), C(-.06, 2.20, 0, 3.3, 20, 4), w4), c_manto=(h('Idle', .6, 196), C(.12, .66, -.3, 5.6, 21, 8), w4), c_tunica=(h('Gran_espiritu', 1.86, 26), C(-.02, .98, .2, 4.0, 21, 0), w4))
_CU = {}
def saca(a):
    n, e = a; z, cam, (W, H) = T[n]; cu = _CU.get(z['clase']) or _CU.setdefault(z['clase'], Cuerpo(z['clase'])); q, luz = cu.pinta(z['clip'], z['t'], z['ropa'], z.get('solo')); r = f'cla_{n}_{os.getpid()}'; [os.makedirs(F.TMP + '/' + x, exist_ok=True) for x in 'MS']
    np.savez(F.TMP + f'/M/{r}.npz', *q); np.savez(F.TMP + f'/M/{r}_luz.npz', luz=luz); im = TO.toma([dict(m=r, giro=z.get('giro', 0))], cam, round(W*e), round(H*e), l=K.luces(False, clave=-36, el=40), copos=z.get('copos', 120)); im.save(F.TMP + f'/S/k_{n}.png'); [os.remove(F.TMP + f'/M/{r}{x}.npz') for x in ('', '_luz')]; return n
if __name__ == '__main__':
    import multiprocessing; e = float(sys.argv[1]); N = sys.argv[2:] or list(T); K.fondo(False, casa=None, pies=True); N.sort(key=lambda n: T[n][0]['clase'])
    with multiprocessing.get_context('fork').Pool(2) as po: [print(n, flush=True) for n in po.imap(saca, [(n, e) for n in N], chunksize=max(1, math.ceil(len(N)/2)))]
