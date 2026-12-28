"""vivo.py horno.pkl escala [nombres]: fotos del modelo de verdad, ya animado, en la misma cornisa del boceto. horno.pkl: lo que deja al_juego.py hornear mastin_tibetano_vivo.

Cada toma es [clip, segundo, giro, ropa] y la cámara. ropa: la rareza de todo, None = sin nada puesto, o {ranura: rareza}. ojos: cuál de los cinco pares (0 a 4).
"""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import tomas as TO; K = TO.K; F = K.F; V = K.V                    # tomas primero: cumbre pone delante la carpeta de la gata, que tiene otro tomas.py
sys.path.insert(0, F.HERR)
import al_juego as A, mastin_tibetano_vivo as G, mastin_tibetano_ojos as OJ, mastin_tibetano_juego as J
from scipy.spatial.transform import Rotation as RO
C = TO.C; ESC = 1/.78

class Cuerpo:
    """El modelo horneado, listo para ponerlo en cualquier cuadro con cualquier ropa."""
    def __init__(s, ruta):
        s.m = m = A.cargar(ruta, 'mastin_tibetano_vivo'); s.ejes = J.ejes(m)['ojos']; s.piv = {n: np.asarray(m.piezas[n]['pivote'], float) for n in m.orden}; s.clips = {c[0].replace('_loop', ''): c for c in m.clips}; s.D = {}; s.fx = set(G.efectos_de(m)); s.peso = {}
        for n in m.orden:
            por = {}
            for p, nor, c, mt in m.piezas[n]['caras']:
                q = m.mats[mt]; e = np.array(q['emis'], float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); c = np.asarray(c)[:3]*np.array(q['base']); d = por.setdefault(G.ranura_de(mt), ([], [], [], []))
                for a in range(1, len(p) - 1): d[0].append((p[0], p[a], p[a + 1])); d[1].append(c); d[2].append(e); d[3].append(1.0 if q['met'] >= .3 else 0.0)
            s.D[n] = {r: tuple(np.array(x, float) for x in d) for r, d in por.items()}
    def lleva(s, ropa, ojos=0):
        ropa = {} if ropa is None else {r: ropa for r in G.RANURAS} if isinstance(ropa, str) else ropa; R = {'', f'var_ojos_{ojos}'}
        for r in G.RANURAS: R.add(r if r in ropa else 'sin_' + r); R.add(f'{r}_{ropa.get(r)}')
        return R
    def mundo(s, p):
        W, X = {}, {}; S = {}
        for n in s.m.orden:
            z = p.get(n, {}); q = s.m.piezas[n]; R = np.asarray(z.get('r', np.eye(3)), float); t = np.asarray(z.get('t', np.zeros(3)), float); e = np.ones(3)*np.asarray(z.get('s', q['escala']), float); pa = q['padre']
            if pa: X[n] = X[pa] + W[pa] @ (S[pa]*(s.piv[n] - s.piv[pa] + t)) if n in s.fx else X[pa] + W[pa] @ (s.piv[n] - s.piv[pa] + t); W[n] = W[pa] @ R
            else: X[n] = s.piv[n] + t; W[n] = R
            S[n] = e
        return W, X, S
    def con_ojos(s, p, k):
        """La pose, para el par k: los párpados bajan a su medida y el brillo se corre menos. Lo mismo hace personaje_vivo.gd en el juego (_acortar)."""
        n = OJ.ORDEN[k]; p = dict(p)
        def parte(z, f): q = RO.from_matrix(z['r']).as_quat(); return {**z, 'r': f(q).as_matrix()}
        for l, (_, _, la, *_) in s.ejes.items():
            def corta(q, la=np.asarray(la)): a = 2*math.atan2(q[:3] @ la, q[3]); a = (a + math.pi) % (2*math.pi) - math.pi; return RO.from_quat(q)*RO.from_rotvec(la*a*(OJ.baja(n) - 1))
            for z in ('Parpado' + l, 'ParpadoB' + l):
                if 'r' in p.get(z, {}): p[z] = parte(p[z], corta)
            if 'r' in p.get('Pupila' + l, {}): p['Pupila' + l] = parte(p['Pupila' + l], lambda q: RO.from_rotvec(RO.from_quat(q).as_rotvec()*OJ.mira(n)))
        return p
    def cuadro(s, clip, t, ropa='superior', ojos=0):
        """(triángulos, color, luz, metal) en las medidas del boceto."""
        p = s.clips[clip][2](float(t)); W, X, S = s.mundo(s.con_ojos(p, ojos) if ojos else p); L = s.lleva(ropa, ojos); T, Q = [], [[], [], []]
        for n, por in s.D.items():
            if S[n].max() < .05: continue
            for r, d in por.items():
                if r not in L or not len(d[0]): continue
                P = d[0].reshape(-1, 3)
                if n in s.m.blandas:
                    if (n, r) not in s.peso: B, w = s.m.blandas[n](P/s.m.escala); s.peso[n, r] = (list(B), np.asarray(w, float))
                    B, w = s.peso[n, r]; o = np.zeros((len(P), 3))
                    for k, b in enumerate(B): o += w[:, k:k + 1]*((P - s.piv[b]) @ W[b].T + X[b])
                    P = o/np.maximum(1e-9, w.sum(1, keepdims=True))
                else: P = ((P - s.piv[n])*S[n]) @ W[n].T + X[n]
                T.append(P.reshape(-1, 3, 3)*ESC); [Q[i].append(d[i + 1]) for i in range(3)]
        return tuple(np.concatenate(x).astype(np.float32) for x in (T, *Q))
    def farol(s, clip, t): W, X, S = s.mundo(s.clips[clip][2](float(t))); return (X['Farol'] + W['Farol'] @ (np.array([0, -.10, 0])*.78))*ESC

w3, w4, w5 = (752, 900), (558, 640), (441, 580); q = lambda c, t, g=0, r='superior', **k: dict(clip=c, t=t, giro=g, ropa=r, **k)
T = dict(
 quieto=(q('Idle', 1.0, 10), C(.24, 1.05, 0, 7.7, 25, 3), w3), corre=(q('Correr', .16, 38), C(.06, 1.08, 0, 7.6, 25, 1), w3), espalda=(q('Caminar', .3, 196), C(-.04, 1.03, 0, 7.5, 25, 8), w3), guardia=(q('Guardia', .4, -30), C(.12, 1.16, 0, 7.0, 25, 2), w3),
 portazo=(q('Portazo', .20, 26), C(.16, .94, .2, 7.7, 24, 0), w4), mazazo=(q('Ataque3', .255, -34), C(.06, 1.20, 0, 7.9, 24, 0), w4), provocar=(q('Provocar', .92, 0), C(.20, .99, .2, 7.7, 24, 1), w4), himalaya=(q('Himalaya', .80, 14), C(.24, 1.21, 0, 7.9, 24, -1), w4),
 risa=(q('Risa', 1.45, 8), C(.26, 1.13, 0, 7.8, 24, 2), w5), triste=(q('Tristeza', 1.9, -6), C(.28, 1.15, 0, 7.8, 24, 2), w5), sacude=(q('Se_sacude', 1.10, 4), C(.26, 1.09, 0, 7.8, 24, 2), w5), hueso=(q('Hueso', 2.6, -12), C(.24, 1.09, 0, 7.8, 24, 2), w5), mirilla=(q('Mirilla', 3.12, -20), C(.04, 1.04, .3, 7.5, 24, 2), w5),
 orgullo=(q('Orgullo', 1.9, 14), C(.14, 1.08, 0, 7.8, 25, 0), w3), dormido=(q('Dormido', 1.0, -14), C(.16, .76, .2, 7.0, 25, 8), w3), desnudo=(q('Libre', 1.0, 12, None), C(.0, .93, 0, 7.1, 25, 3), w3),
 # los ojos de botón, de cerca y con cada emoción
 o_cara=(q('Idle', 1.0, 6), C(.04, 1.78, 0, 4.7, 17.5, 1), (1140, 1000)), o_medio=(q('Idle', 1.0, -24), C(.10, 1.30, 0, 6.3, 25, 2), (1140, 1000)),
 **{f'o_{k}': (q('Idle', 1.0, 4, None, ojos=k), C(.02, 1.735, 0, 4.7, 13.5, 1), (441, 500)) for k in range(5)}, **{f'oe_{k}': (q('Enojo', 1.36, 4, None, ojos=k), C(.0, 1.66, .1, 4.7, 14, 1), (441, 420)) for k in range(5)},
 o_risa=(q('Risa', 1.45, 4), C(.03, 1.72, 0, 4.9, 17.5, 1), (752, 640)), o_enojo=(q('Enojo', 1.36, 6), C(.0, 1.66, .1, 5.1, 18, 1), (752, 640)), o_susto=(q('Sorpresa', .30, 4), C(.02, 1.94, 0, 4.9, 18, 0), (752, 640)),
 o_triste=(q('Tristeza', 1.6, 0), C(.06, 1.54, .1, 4.9, 17.5, 2), (752, 640)), o_carino=(q('Carino', 1.7, 0), C(.0, 1.60, .1, 5.0, 18, 1), (752, 640)), o_dormido=(q('Dormido', 1.0, -4), C(.02, .98, .2, 4.7, 18, 6), (752, 640)))
def toma(cu, z, cam, W, H, **k):
    r = 'viva_%s_%.3f_%s_%d' % (z['clip'], z['t'], abs(hash(str(z['ropa']))), os.getpid()); os.makedirs(F.TMP + '/M', exist_ok=True); np.savez(F.TMP + f'/M/{r}.npz', *cu.cuadro(z['clip'], z['t'], z['ropa'], z.get('ojos', 0)))
    lu = cu.farol(z['clip'], z['t']) if 'arma' in cu.lleva(z['ropa']) else V(0, -99, 0); np.savez(F.TMP + f'/M/{r}_luz.npz', luz=lu); im = TO.toma([dict(m=r, giro=z.get('giro', 0))], cam, W, H, l=K.luces(False, clave=-36, el=40), copos=160, **k); os.remove(F.TMP + f'/M/{r}.npz'); os.remove(F.TMP + f'/M/{r}_luz.npz'); return im
_CU = None
def saca(a):
    n, e = a; z, cam, (W, H) = T[n]; os.makedirs(F.TMP + '/S', exist_ok=True); toma(_CU, z, cam, round(W*e), round(H*e)).save(F.TMP + f'/S/v_{n}.png'); return n
if __name__ == '__main__':
    import multiprocessing; _CU = Cuerpo(sys.argv[1]); e = float(sys.argv[2]); N = sys.argv[3:] or list(T); K.fondo(False, casa=None, pies=True)
    with multiprocessing.get_context('fork').Pool(2) as po: [print(n, flush=True) for n in po.imap(saca, [(n, e) for n in N])]
