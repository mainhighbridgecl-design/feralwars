"""Un cuadro de pelea de cualquiera de los dos, con su elemento: el mob, el rival, las marcas del piso, las llamas o los relámpagos, las piedras que saltan y la luz de todo eso.

    P = Pelea('tigre'); im = P.foto(1280, 720, 'Codos_que_suben', 1.5, (-.6, -.3, 90), 22, -4, 6.4, (0, 1.58, .42))
Lo que se ve de cada ataque está en muay_thai_guion.py; qué pasa en cada segundo, en EVENTOS de pantera_pelea.py y tigre_pelea.py. Todo es función del segundo: cualquier cuadro se dibuja solo.
"""
import hashlib, math, os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
os.environ.setdefault('NIN', '/tmp/nin_vivo.glb'); os.environ.setdefault('OCHO', '/tmp/tigre_vivo.glb'); os.environ.setdefault('PANTERA', os.environ['NIN']); os.environ.setdefault('TIGRE', os.environ['OCHO'])
import numpy as np
import pantera_luz as L, muay_thai_fx as F, muay_thai_efectos as X, muay_thai_guion as GU
from estudio import camara, hx
from pantera_pelea import Monton, _abanico, _uni, _rot, _v, donde, lleva, mueve, PAJA, ROCA
LOSA = [np.asarray(c, float)*.62 for c in ((.26, .32, .40), (.34, .41, .50), (.18, .23, .31))]
def restos(t, ev, M, cols):
    """Lo que sigue siendo de piedra y de paja: los pedazos del piso y el relleno del muñeco."""
    t0, q, p, d, k = ev; u = t - t0; p = np.asarray(p, float); az = np.random.default_rng(abs(int(t0*997)) + len(q))
    if u < -.001 or u > 2.2: return
    if q in ('golpe', 'choca'):
        n = int(9*k); D = _abanico(az, np.asarray(d, float) + (0, .5, 0), n, .9)
        for i in range(n):
            W = az.uniform(.6, 1.1)
            if u < W: x = _v(p, D[i]*az.uniform(1.4, 3.6), u, -4.2, 2.6) + np.array([math.sin(9*u + i), 0, math.cos(8*u + 2*i)])*.03*u; x[1] = max(.012, x[1]); M.pedazo(x, (.008, .055, .006), _rot((300*u + 70*i, 210*u + 40*i, 90*i)), np.asarray(PAJA[i % 3])*.8)
    elif q in ('piso', 'cae_dragon', 'estalla') and p[1] < 1.0:
        g = 2.0 if q == 'cae_dragon' else 1.0; n = int((20 if q != 'estalla' else 9)*k*g); D = _abanico(az, (0, 1, 0), n, .85); V = az.uniform(1.8, 5.2, n)*(.7 + .3*k)*g**.5; A = az.uniform(0, 2*math.pi, n); R0 = az.uniform(.1, .55, n)*k**.5
        for i in range(n):
            b = np.array([p[0] + math.sin(A[i])*R0[i], 0, p[2] + math.cos(A[i])*R0[i]]); tv = max(.05, 2*D[i][1]*V[i]/9.0); w = min(u, tv + .10); y = D[i][1]*V[i]*u - 4.5*u*u if u < tv else max(0.0, .22*D[i][1]*V[i]*(u - tv) - 4.5*(u - tv)**2); r = az.uniform(.014, .040)*(1.6 if i < 4*g else 1)*g**.4; f = 1 - max(0.0, (u - 1.5)/.6)
            if f > .05: M.pedazo(b + np.array([D[i][0]*V[i]*w, y + r*.6 + .01, D[i][2]*V[i]*w]), (r*f, r*.70*f, r*.85*f), _rot((420*w + 70*i, 260*w, 90*i)), cols[i % 3])
JUNTA = dict(fuego=dict(techo=1.2, tapa=.88, llama=.50), rayo=dict(techo=3.0, tapa=.80, llama=1.0)); ESPEJO = dict(fuego=1.3, rayo=.9)          # cómo se juntan muchas llamas: que se vean por dentro y no se quemen a amarillo
_G = {}
def _una(k, f):
    if k not in _G: _G[k] = f()
    return _G[k]
class Pelea:
    def __init__(s, quien, ruta=None):
        s.q, s.tig = quien, quien == 'tigre'; s.cual = 'fuego' if s.tig else 'rayo'
        if s.tig:
            import tigre_ataques as A, tigre_pelea as E, tigre_clips as V, tigre_rival as RV, tigre_lamina as LA, tigre_templo as TM; s.TM = TM; s.ruta = ruta or os.environ['OCHO']
        else:
            import pantera_ataques as A, pantera_pelea as E, pantera_clips as V, pantera_rival as RV, pantera_lamina as LA, pantera_selva as S; s.S = S; s.ruta = ruta or os.environ['NIN']
        s.A, s.EV, s.V, s.LA = A, E.EVENTOS, V, LA; s.PE = E; s.e = LA.escena(s.ruta); s.RV = RV; s.sims = {}; s.guiones = {}; s.idx = {n['name']: i for i, n in enumerate(s.e.nodos)}; s.dur = {n: d for n, d, _ in [*V.CLIPS, *A.CLIPS]}; import desafio_clips as DC; s.dur.update({n: d for n, d, _ in DC.CLIPS_NIN}); s.av = getattr(A, 'AVANZA', None)
    def reta(s): return _una('g' + s.q, s.RV.Retador)
    def guion(s, clip):
        if clip not in s.guiones: s.guiones[clip] = GU.guion(s.q, clip, s.e, s.A, s.EV, s.V)
        return s.guiones[clip]
    def lugar(s, W, clip, t):
        """Dónde está él en ese segundo: su lugar más lo que camina mientras pega."""
        if s.av is None: return W
        x, z = s.av(clip, t)
        if not x and not z: return W
        M = np.eye(4); M[0, 3], M[2, 3] = x, z; return W @ M
    def mundo(s, clip, t, W): return {i: s.lugar(W, clip, t) @ m for i, m in (lambda P: P.items() if isinstance(P, dict) else enumerate(P))(s.e.pose(clip, max(0.0, t)))}
    def sim(s, clip, W, guion=None, rival=None):
        """Los efectos de ese ataque, puestos en ese lugar."""
        k = (clip, W.tobytes(), id(guion) if guion is not None else 0, id(rival))
        if k not in s.sims:
            O = X.Obra(s.cual).hace(s.guion(clip) if guion is None else guion); f = s.A.RIVAL.get(clip) if rival is None else rival
            def riv(t):
                q = f(t) if f else []; q = q[0] if isinstance(q, (list, tuple)) and q else q or None; return X.mira(np.asarray(q['lugar'], float) if q else (0, -9, 0))
            O.N['Rival'] = riv; m = F.Sim(s.e, clip, O.defs(), W, dura=s.dur.get(clip)); O.S = m; m.lugar = lambda t: s.lugar(W, clip, t); m.mundo = lambda t: s.mundo(clip, max(0.0, min(s.dur.get(clip, 99), t)), W); m.U = O.U
            for u in m.U: u.W = W
            if len(s.sims) > 6: s.sims.pop(next(iter(s.sims)))
            s.sims[k] = m
        return s.sims[k]
    def arma(s, clip, t, W, antes=None, rival=True, ojo=None, eventos=None, efectos=True, guion=None, te=None):
        """(cosas, marcas, luces, (partículas, planos, relámpagos), piezas del mob, posturas del rival). te: el segundo de los efectos, si el cuerpo está congelado."""
        te = t if te is None else te; M = s.mundo(clip, t, W); o = L.de_modelo(s.e, M, antes=None if antes is None else s.mundo(clip, antes, W)); K, RI = [o], []; f = rival if callable(rival) else s.A.RIVAL.get(clip) if rival else None
        if f: RI = f(t); RI = RI if isinstance(RI, (list, tuple)) else [RI]; RA = f(antes) if antes is not None else []; RA = RA if isinstance(RA, (list, tuple)) and len(RA) == len(RI) else [None]*len(RI); K += [mueve(s.reta().cosas(p, a), W) for p, a in zip(RI, RA)]
        Mo = Monton(); [restos(te, ev, Mo, LOSA if s.tig else ROCA) for ev in (s.EV.get(clip, ()) if eventos is None else eventos)]; q = Mo.cosas(); K += [mueve(q, W)] if q is not None else []; LU, ex = [], (None, (), None)
        if efectos:
            m = s.sim(clip, W, guion, rival if callable(rival) else None); LU = m.focos(te); ex = m.cuadro(te)
            for u in m.U: K += u.cosas(te, ojo)
        return K, s.PE._marcas(clip, t, W), LU, ex, M, RI
    # ------------------------------------------------------------------------ la foto
    def sitio(s, g, luna=None, ojo=None, tenue=.60, LU=(), clave=None, contra=None, relleno=None, abre=None, faroles=0.0, frente=False, **k):
        """El lugar de cada uno: el ring de la selva bajo la luna roja, o el patio del templo. (cosas, cielo, luces, ambiente, dirección de la luna, niebla)."""
        if s.tig: oj = ojo or (180 + g + 1.0, 17.5, 12.5); c = _una(('cielo', oj), lambda: s.TM.cielo(oj, sem=5, rayo=0.0, lejos=0.0)); lz, am = s.TM.tormenta(g, oj, extra=list(LU), clave=.72 if clave is None else clave, contra=.90 if contra is None else contra, relleno=.72 if relleno is None else relleno, **k); return s.LA.lugar(frente), c.tenue(tenue), lz, am, s.TM._dir(oj[0], oj[1]), L.nubes(s.LA.NIEBLA)
        lu = luna or (180 + g + 6, 11.5, 10.5); c = s.S.cielo(luna=lu, faroles=faroles, sem=5).tenue(tenue); lz, am = s.S.noche(g, lu, clave=.92 if clave is None else clave, contra=1.35 if contra is None else contra, relleno=1.10 if relleno is None else relleno, faroles=.5, extra=list(LU), **k); return [_una(('ring', abre), lambda: abre_ring(s.LA.ring(), abre, s.S))], c, lz, am, s.S._dir(lu[0], lu[1]), None
    def foto(s, w, h, clip, t, W, g, a, d, foco, fov=30, muestras=24, rival=True, expo=1.0, eventos=None, haces=.08, local=True, lente=0.0, marcas=True, efectos=True, guion=None, tenue=.60, brillo=1.0, vineta=.28, **sitio):
        W_ = donde(*W) if not isinstance(W, np.ndarray) else W; fo = tuple(lleva(W_, foco)) if local else foco; cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo); K, MA, LU, ex, M, RI = s.arma(clip, t, W_, rival=rival, ojo=np.asarray(cm[0], float), eventos=eventos, efectos=efectos, guion=guion)
        if 'abre' not in sitio and not s.tig: sitio['abre'] = tuple(_lados(g))
        LG, c, lz, am, di, nie = s.sitio(g, LU=LU, tenue=tenue, **sitio); return L.foto(w, h, K + LG, cm, fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=d, lente=lente, cielo=c, desenfoque=1.4, luna=di, haces=haces, exposicion=expo, espejo_cielo=ESPEJO[s.cual], vineta=vineta, mezcla=.22, saturacion=1.10, extra=F.pintor(ex[0], ex[1], ex[2], brillo=brillo, antes=nie, **JUNTA[s.cual]), marcas=MA if marcas else ())
def _lados(g):
    """Qué costados del ring quedan del lado de la cámara."""
    d = (math.sin(math.radians(g)), math.cos(math.radians(g))); return [(a, z) for a in (0, 1) for z in (1, -1) if d[a]*z > .20]
def abre_ring(q, lados, S):
    """El ring sin las cuerdas, los postes ni las plantas de los costados que taparían la pelea."""
    a2 = np.linalg.norm(np.cross(q.T[:, 1] - q.T[:, 0], q.T[:, 2] - q.T[:, 0]), axis=1); fo = (np.asarray(q.nombres)[q.M] == 'Pelo') & (a2 > 20); q = L.Cosas(q.T, np.where(fo[:, None], np.float32(.006), q.C), q.E, np.where(fo, list(q.nombres).index('Piedra'), q.M), q.nombres)          # la tierra bajo las losas rotas
    if not lados: return q
    c = q.T.mean(1); y = c[:, 1]; v = np.stack([c[:, 0], c[:, 2] - S.CZ], 1); f = np.zeros(len(c), bool)
    for a, z in lados: b = 1 - a; f |= (np.abs(v[:, a]*z - S.LADO) < .27) & (np.abs(v[:, b]) < S.LADO + .3) & (y > .05) | (v[:, a]*z > S.LADO + .27) & (y > -.05) & (y < 5)
    k = ~f; return L.Cosas(q.T[k], q.C[k], q.E[k], q.M[k], q.nombres)
if __name__ == '__main__':
    import cv2
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; P = Pelea(a[0]); t0 = time.time(); im = P.foto(960, 600, a[1], float(a[2]), eval(a[3]) if len(a) > 3 else (-1.1, -.3, 90), *(eval(a[4]) if len(a) > 4 else (24, 1, 5.8, (0, 1.3, .8))), muestras=8); cv2.imwrite(a[5] if len(a) > 5 else '/tmp/pelea.jpg', im[..., ::-1], [1, 90]); print(round(time.time() - t0, 1), 's')
