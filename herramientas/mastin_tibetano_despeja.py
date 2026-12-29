"""Que nada se atraviese en el Mastín tibetano: el mismo buscador del Maine Coon (maine_coon_despeja.py), que ahora también mueve la puerta.

    python3 herramientas/mastin_tibetano_despeja.py [Clip,Clip]        escribe herramientas/mastin_tibetano_despeja.json, que leen las animaciones

En cada cuadro junta los puntos hundidos (la maza en el cuerpo, la puerta en el hombro o en el hocico, una mano en las tablas) y busca el movimiento más chico que los
saca. La puerta en el brazo se trata como un arma: se corre y se gira junto con la mano. Plantada en el suelo no se toca: son los brazos los que la esquivan.
"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mastin_tibetano_copias import copia
from prismas import *
from raton_ladron_huesos import M_
D = copia('maine_coon_despeja'); K = D.K; AQUI = os.path.dirname(os.path.abspath(__file__)); RUTA = D.RUTA = os.path.join(AQUI, 'mastin_tibetano_despeja.json'); D._T = None

N_C = 30; E_COR, E_GIR, M_D, M_I, P_D, P_I, H_D, H_I, D_GIR = (slice(3*i, 3*i + 3) for i in range(9))                      # lo del gato y, al final, el giro de la puerta con su mano
D.N_C = N_C
TRONCO = {n: .012 for n in ('Torso', 'Pecho', 'Peto', 'Cadera', 'Cinto')}; CABEZA = {n: .012 for n in ('Cabeza', 'HocicoD', 'HocicoI', 'Mandibula', 'Nariz', 'Copete', 'Casco')}; DURO = {**TRONCO, **CABEZA, 'Collar': -.030}
PIERNA = {n: .006 for l in 'DI' for n in K.pierna(l)}; FALDA = {n: -.025 for n in [f'Faldon{i}' for i in range(6)] + ['FaldonM', 'Llave', 'Bolsa']}; PELO = {n: -.075 for n in [f'{a}{k}' for a in ('Gola', 'Gorja') for k in range(8)] + [f'Aro{k}' for k in range(10)] + [f'Nuca{a}{k}' for a in 'AB' for k in range(5)]}; COLA = {n: -.080 for n in [f'Cola{i}' for i in range(9)] + [f'Pluma{i}' for i in range(1, 9)]}
MAZA_EN = {**DURO, **PIERNA, 'HombreraD': .004, 'HombreraI': .004, 'BrazoD': .002, 'BrazoI': .002, 'AntebrazoD': .002, 'AntebrazoI': .002, **FALDA, **PELO, **COLA, 'Puerta': .010}
PUERTA_EN = {**DURO, **PIERNA, 'HombreraD': .010, 'HombreraI': .004, 'BrazoD': .006, 'BrazoI': .004, 'AntebrazoD': -.012, 'AntebrazoI': .004, 'ManoI': .004, 'DedosI': .004, **{n: -.045 for n in FALDA}, **{n: -.110 for n in PELO}, **{n: -.110 for n in COLA}}
D.ESPADA_EN = MAZA_EN
def brazo_en(l, puerta=False): o = 'I' if l == 'D' else 'D'; return {**{n: -.012 for n in DURO if n != 'Collar'}, **{n: -.012 for n in PIERNA}, 'Hombrera' + o: -.012, 'Antebrazo' + o: -.012, 'Brazo' + o: -.012, **({'Puerta': -.006} if puerta else {})}
D.brazo_en = brazo_en; MANO = D.MANO

class Despeja(D.Despeja):
    def __init__(s, m, ch, C, G): super().__init__(m, ch, C, G); s.P['Puerta'] = D.raleo(ch.puntos('Puerta'), 620)
D.Despeja = Despeja

def aplica(p, c, e):
    """Suma a la postura las correcciones c, cada una en el marco en que está pedida su mano. La puerta va rígida con la mano que la lleva."""
    if c is None: return p
    q = p['manoI']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I']; R = D._exp(c[E_GIR]); q[3:6], q[6:9] = R @ a, R @ d; q[:3] = Q + c[E_COR] + c[M_I] - R @ RM @ e.agarre['I']; q[13:16] += c[P_I]
    q = p['manoD']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['D']['M'].T; Q = q[:3] + RM @ e.agarre['D']; R = D._exp(c[D_GIR]); q[3:6], q[6:9] = R @ a, R @ d; q[:3] = Q + c[M_D] - R @ RM @ e.agarre['D']; q[13:16] += c[P_D]; p['homb'][:3] += c[H_D]; p['homb'][3:] += c[H_I]; return p
D.aplica = aplica; en = D.en
def APAGADO(): return D.APAGADO

def junta_(L): L = [q for q in L if q]; return tuple(np.concatenate([q[k] for q in L]) for k in range(3)) if L else None
class Clip(D.Clip):
    def _que(s, p): return (not s.libre and float(p['espL'][0]) < .5, not s.libre and float(p['pta'][0]) < .5, not s.libre)          # la maza en la mano, la puerta en el brazo, y si están a la vista
    def paso(s, relaja=.6, tope=.10):
        Q_, e = s.D, s.D.e; dc = np.zeros_like(s.c); info = np.zeros(4)
        def arma(hs, Qm, extra=None):
            """El movimiento más chico (correr y girar alrededor del puño Qm) que saca todo lo hundido de hs = [(puntos, cuánto, hacia dónde), peso, si también gira]."""
            A, b = [], []
            for (P, f, n), es, gira in hs: es = np.broadcast_to(np.asarray(es, float), f.shape); A.append(np.concatenate([n*es[:, None], np.cross(P - Qm, n)*es[:, None] if gira else np.zeros_like(n)], 1)); b.append(f)
            z = np.zeros(6)
            if b: M = np.concatenate(A); v = np.concatenate(b); w = 1.0/(1 + v*8); n_ = len(v); z = np.linalg.solve((M*w[:, None]).T @ M + np.diag([.05*n_ + .5]*3 + [(.05*n_ + .5)*.16]*3), (M*w[:, None]).T @ v)
            return z
        def hace(i, p, W, X):
            maza, puerta, hay = s._que(p); RI, RD = s._marco(p, 'I', W), s._marco(p, 'D', W); G_ = {l: X['Mano' + l] + W['Mano' + l] @ e.agarre[l] for l in 'DI'}
            def por_brazo(l, h): S, M_o = X['Antebrazo' + l], X['Mano' + l]; v = M_o - S; return np.clip(((h[0] - S) @ v)/float(v @ v), .25, 1.0)
            hs = {}
            for l in 'DI':
                E = brazo_en(l, hay and (l == 'I' or not puerta)); hs[l] = (junta_([Q_.hundidos(n + l, W, X, E) for n in MANO]), Q_.hundidos('Antebrazo' + l, W, X, E))
                for q in hs[l]:
                    if q: info[1] = max(info[1], q[1].max())
            for l, lleva_, pieza, donde, cor, gir, suel, R_ in (('I', maza, 'Mandoble', MAZA_EN if hay else {k: v for k, v in MAZA_EN.items() if k != 'Puerta'}, E_COR, E_GIR, M_I, RI), ('D', puerta, 'Puerta', {**PUERTA_EN, **({'Mandoble': .004} if maza else {})}, M_D, D_GIR, M_D, RD)):
                L = []
                if hs[l][0]: L.append((hs[l][0], 1.0, False))
                if hs[l][1]: L.append((hs[l][1], por_brazo(l, hs[l][1]), False))
                if lleva_:
                    h = Q_.hundidos(pieza, W, X, donde)
                    if h: L.append((h, 1.0, True)); info[0 if l == 'I' else 3] = max(info[0 if l == 'I' else 3], h[1].max())
                    z = arma(L, G_[l]); q = p['mano' + l]; S = X['Brazo' + l]; B = e.br[l]; T_ = D._donde(q, W, X, e); u = T_ - S; Lg = float(np.linalg.norm(u)); f = Lg - .985*(B['a'] + B['b'])      # que el brazo llegue
                    if f > 0: z[:3] -= u/Lg*f; info[2] = max(info[2], f)
                    dc[i, cor] = R_.T @ z[:3]; dc[i, gir] = R_.T @ z[3:]
                elif L: M = np.concatenate([q[2]*np.broadcast_to(np.asarray(es, float), q[1].shape)[:, None] for q, es, _ in L]); v = np.concatenate([q[1] for q, *_ in L]); dc[i, suel] = R_.T @ np.linalg.solve(M.T @ M + np.eye(3)*(.05*len(v) + .5), M.T @ v)
            for l, sl, sg in (('D', P_D, 1), ('I', P_I, -1)):                                                           # los codos se abren hacia donde se sale el antebrazo
                q = hs[l][1]
                if q: k = np.clip(1 - por_brazo(l, q), 0, 1); v = (q[2]*(q[1]*k)[:, None]).sum(0)/max(1, len(q[1])); dc[i, sl] = (W['Torso'].T @ v)*V(sg, 1, 1)*14
            for l, sl in (('D', H_D), ('I', H_I)):                                                                      # las hombreras contra la cabeza, y contra la puerta plantada
                q = Q_.hundidos('Hombrera' + l, W, X, {**{n: -.022 for n in CABEZA}, **({'Puerta': -.004} if hay and l == 'D' and not puerta else {})})
                if q: M, v = q[2], q[1]; dc[i, sl] = W['Hombro' + l].T @ np.linalg.solve(M.T @ M + np.eye(3)*(.05*len(v) + .5), M.T @ v)
        s.corre(hace); s.c += dc*relaja; return info
    def total(s):
        q = [0.0]
        def hace(i, p, W, X): q[0] += s._coste(p, W, X)
        s.corre(hace); d = np.diff(s.c, axis=0)/s.dt; es = np.array([1.0]*3 + [.35]*3 + [.6]*6 + [.05]*6 + [.6]*6 + [.35]*3 + [0]*3); return q[0]/len(s.c)*60 + .0009*float(((d*es)**2).mean(0).sum())
    def _coste(s, p, W, X):
        Q_ = s.D; maza, puerta, hay = s._que(p); sq = lambda h, k: 0.0 if h is None else float((h[1]**2).sum())*k; q = 0.0
        if maza: q += sq(Q_.hundidos('Mandoble', W, X, MAZA_EN), 1.0)
        if puerta: q += sq(Q_.hundidos('Puerta', W, X, PUERTA_EN), .8)
        for l in 'DI': E = brazo_en(l, hay and (l == 'I' or not puerta)); q += sum(sq(Q_.hundidos(n + l, W, X, E), 3.0) for n in MANO) + sq(Q_.hundidos('Antebrazo' + l, W, X, E), 2.5)
        return q
    def _topes(s):
        for sl, m in ((E_COR, .42), (E_GIR, 1.1), (M_D, .40), (M_I, .35), (P_D, 2.0), (P_I, 2.0), (H_D, .13), (H_I, .13), (D_GIR, .75)): L = np.linalg.norm(s.c[:, sl], axis=1, keepdims=True); s.c[:, sl] *= np.minimum(1, m/np.maximum(L, 1e-9))
    def quieta(s, i, vueltas=50):
        q = Clip.__new__(Clip); q.D, q.n, q.libre, q.bucle, q.K, q.dt, q.T = s.D, s.n, s.libre, False, 0, None, 1.0; q.c = s.c[i:i + 1].copy(); base = s.f(s.T*i/s.K); e = s.D.e; q.pose = lambda *_: aplica({a: v.copy() for a, v in base.items()}, q.c[0], e)
        def corre(hace): p = q.pose(); o, W, pos = e.resolver(p); hace(0, p, W, pos)
        q.corre = corre
        for k in range(vueltas):
            r = q.paso(.6); q._topes()
            if r.max() < .002: break
        s.c[i] = q.c[0]; return r
    def planea(s, ts, cada=.045, malo=.010, ver=False):
        """El camino completo: en cada instante prueba sacar la maza y la puerta por varios lados y después elige la seguidilla más limpia y más pareja."""
        n = max(3, int(round(s.T/cada))); fijas = {int(round(t/s.dt)) for t in ts if -1e-6 <= t <= s.T + 1e-6}; pasos = {int(round(s.K*k/n)) for k in range(n + 1)}; fj = sorted(fijas | {0, s.K})
        for a, b in zip(fj[:-1], fj[1:]):
            if (b - a)*s.dt < .30: pasos |= set(range(a, b, 3))
        ii = sorted({0, s.K} | fijas | pasos); ii = [i for k, i in enumerate(ii) if k == 0 or i in fijas or i - ii[k - 1] >= 2 or i == s.K]; e = s.D.e; CA = []
        def prueba(i, c0, vueltas): s.c[i] = c0; s.quieta(i, vueltas); p = s.pose(i); o, W, X = e.resolver(p); return s.c[i].copy(), s._coste(p, W, X)
        for i in ii:
            fi = s.fijo0 if i == 0 else s.fijo1 if i == s.K else None
            if fi is not None: CA.append([(np.array(fi, float), 0.0)]); continue
            p = s.pose(i, np.zeros(N_C)); o, W, X = e.resolver(p); antes = s._coste(p, W, X); L = [prueba(i, np.zeros(N_C), 36)]; maza, puerta, hay = s._que(p)
            if L[0][1] > .003 or antes > .12:
                if maza and s.D.hundidos('Mandoble', W, X, MAZA_EN):
                    RI = s._marco(p, 'I', W).T
                    for d, w in (((0, 0, .22), (0, 0, 0)), ((-.24, 0, .06), (0, 0, 0)), ((0, .20, .14), (0, 0, 0)), ((-.14, 0, .16), (0, 0, .7)), ((0, 0, .20), (-.7, 0, 0))): c0 = L[0][0].copy(); c0[E_COR], c0[E_GIR] = RI @ np.array(d), RI @ np.array(w); L.append(prueba(i, c0, 18))
                if puerta and s.D.hundidos('Puerta', W, X, PUERTA_EN):
                    RD = s._marco(p, 'D', W).T
                    for d in ((.22, 0, 0), (.12, 0, .22), (0, 0, .28), (.24, 0, -.10)): c0 = L[0][0].copy(); c0[M_D] = RD @ np.array(d); c0[D_GIR] = 0; L.append(prueba(i, c0, 18))
                if not maza or not puerta:
                    for d in ((.20, 0, 0), (0, 0, .18), (0, .16, 0), (.12, 0, -.14)):
                        c0 = L[0][0].copy()
                        if not puerta: c0[M_D] = d
                        if not maza: c0[M_I] = np.array(d)*(-1, 1, 1)
                        L.append(prueba(i, c0, 16))
            CA.append(sorted(L, key=lambda q: q[1])[:6] if len(L) > 6 else L)
        es = np.ones(N_C); es[E_COR] = es[M_D] = es[M_I] = 1/.10; es[E_GIR] = es[D_GIR] = 1/.45; es[P_D] = es[P_I] = 1/1.2; es[H_D] = es[H_I] = 1/.10; ac = [np.array([q[1]*160 + .15*float(((q[0]*es)**2).sum()) for q in CA[0]])]; de = []
        for k in range(1, len(ii)):
            h = max(.02, (ii[k] - ii[k - 1])*s.dt); A = np.array([q[0] for q in CA[k - 1]])*es; f = []
            for c_, r in CA[k]: j = ac[-1] + ((A - c_*es)**2).sum(1)*(.035/h); b = int(j.argmin()); f.append((j[b] + r*160 + .15*float(((c_*es)**2).sum()), b))
            ac.append(np.array([q[0] for q in f])); de.append([q[1] for q in f])
        b = int(ac[-1].argmin()); camino = [b]
        for f in de[::-1]: b = f[b]; camino.append(b)
        from scipy.interpolate import PchipInterpolator
        for k, (i, j) in enumerate(zip(ii, camino[::-1])): s.c[i] = CA[k][j][0]
        s.c = PchipInterpolator(ii, s.c[ii], axis=0)(np.arange(s.K + 1))
    def mide(s, pares=None):
        """Lo mismo que en el gato, sin contar lo que en ese cuadro no lleva."""
        r = {}; e = s.D.e
        def hace(i, p, W, X):
            maza, puerta, hay = float(p['espL'][0]) < .5 or not s.libre, None, not s.libre
            for nom, d, n, a, b, x in K.medir(s.D.ch, W, X, pares or PARES):
                if not hay and ({a, b} & {'Mandoble', 'Puerta'}): continue
                r.setdefault(nom, []).append((round(i*s.dt, 3), round(d*78, 1), a, b, n))
        s.corre(hace); return r
D.Clip = Clip
D.SALE = {'Levanta': 'Caido', 'Se_duerme': 'Sentado', 'Despierta': 'Dormido', 'Se_para': 'Sentado', 'Aterriza': 'Aire'}; D.LLEGA = {'Cae': 'Caido', 'Se_duerme': 'Dormido', 'Despierta': 'Sentado', 'Se_sienta': 'Sentado', 'Salto': 'Aire'}

# qué se mide al final: (nombre, qué entra, dónde, cuánto se perdona en bloques)
PARES = [('maza en el cuerpo', ['Mandoble'], list(DURO)[:-1] + list(PIERNA), .004), ('maza en los brazos', ['Mandoble'], ['HombreraD', 'HombreraI', 'BrazoD', 'BrazoI', 'AntebrazoD'], .004), ('maza en la puerta', ['Mandoble'], ['Puerta'], .004), ('puerta en el cuerpo', ['Puerta'], list(DURO)[:-1] + list(PIERNA), .006), ('puerta en el hombro', ['Puerta'], ['HombreraD', 'BrazoD'], .008), ('puerta en el otro brazo', ['Puerta'], ['BrazoI', 'AntebrazoI', 'ManoI'], .008), ('brazos en el cuerpo', ['ManoD', 'ManoI', 'DedosD', 'DedosI', 'AntebrazoD', 'AntebrazoI'], list(DURO)[:-1], .018)]
D.K.PARES = PARES

if __name__ == '__main__':
    import mastin_tibetano_vivo as G, mastin_tibetano_clips as C, mastin_tibetano_pelea as PE, mastin_tibetano_gestos as GE, mastin_tibetano_despeja as YO
    K.H = .010; K.Bulto.__init__.__defaults__ = (.010,)                                                                # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 else None; t0 = time.time(); m = Modelo(G.NOMBRE, 5); G.materiales_vivos(m); G.armar(m); e = C.preparar(m, G)[0]; ch = K.Choques(m, 'superior'); M = YO.D
    viejo = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(RUTA)).items()} if solo and os.path.exists(RUTA) else None; sal, mal = M.todo(m, ch, C, G, (PE, GE), solo=solo, viejo=viejo); M.guarda(sal, RUTA); print('%.0f s' % (time.time() - t0))
