"""El pelo del Mau egipcio: mechones sueltos y en punta, de la misma familia que los del Maine Coon, un poco más cortos y con sus manchas.

Rober vio el pelo corto de verdad (miles de mechoncitos pegados) y dijo que no se parecía al Maine Coon: al lado parecía tener escamas. La forma del mechón es la guedeja de
maine_coon.py, las vueltas van trabadas como en maine_coon_pelaje.py y el dibujo (manchas, barras, pechera clara) es el de mau_cuerpo.manchas.

  mechones(m, F, E)   todo el cuerpo. Cada mechón se mueve entero con la piel de su raíz (rígido, como en los Maine Coon): si no, al doblar el codo se estiraban como chicle
  cola(m, ...)        el plumero, en mau_cuerpo.cola
  despeja(m)          al final, con la ropa ya puesta: el mechón que toca una prenda pasa a «sin_<prenda>» y en su lugar queda pelo corto, «con_<prenda>», que se ve solo con ella puesta
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
from prismas import *
import esfinge as G, esfinge_cuerpo as C
S = G.S; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
PERFIL = ((0, .55), (.15, .90), (.36, 1.0), (.60, .82), (.82, .46), (1, 0)); K_ = 24
REG, TODOS = [], []                                                          # un dict por mechón: pieza, caras (desde, hasta), raíz, puntos

def matas(m, pieza, P, N, D, L, w, tipo, az, col, ranura=None, abre=.62, cae=.20, g=.50, ese=.16, hunde=.018, desv=.12, mat='Pelaje', giro=None):
    """Muchos mechones a la vez. P raíz, N afuera, D hacia dónde corre el pelo; abre: cuánto se levantan al nacer; cae: cuánto quedan separados en la punta."""
    n = len(P)
    if not n: return
    va = lambda q: np.broadcast_to(np.asarray(q, float), n); L, w, abre, cae = va(L)*np.array([az.uniform(.90, 1.10) for _ in range(n)]), va(w)*np.array([az.uniform(.93, 1.07) for _ in range(n)]), va(abre), va(cae); u_ = lambda q: q/np.maximum(1e-9, np.linalg.norm(q, axis=-1, keepdims=True))
    D = u_(D - N*(D*N).sum(1)[:, None]); T = np.cross(N, D); D = u_(D + T*np.array([az.uniform(-desv, desv) for _ in range(n)])[:, None]); d0, d1 = u_(D*.55 + N*abre[:, None]), u_(D + N*cae[:, None]); lado = u_(np.cross(d0, d1)); q = np.cross(lado, u_(d0 + d1)); x = P - N*hunde; Ps, Ds = [x], [d0]
    for i in range(K_): u = (i + .5)/K_; k = suave(min(1, u*1.15)); d = u_(d0*(1 - k) + d1*k - q*ese*math.sin(math.pi*u)*(u - .45)*2.2); x = x + d*(L/K_)[:, None]; Ps.append(x); Ds.append(d)
    secs = []
    for u, f in PERFIL:
        i = u*K_; a = min(K_ - 1, int(i)); c = Ps[a]*(1 - i + a) + Ps[a + 1]*(i - a); d = Ds[min(K_, a + 1)]; s = u_(np.cross(N, d)); nn = np.cross(d, s); h = w*g*f; secs.append(np.stack([c + s*(w*f)[:, None], c + nn*h[:, None], c - s*(w*f)[:, None], c - nn*(h*.5)[:, None]], 1))
    Q = np.stack(secs, 1); m.en(pieza); F_ = m.piezas[pieza]['caras']; us = [q[0] for q in PERFIL]
    for i in range(n):
        r = '' if ranura is None else ranura[i]; mt = mat if not r else f'{mat}|{r}'; m.mats.setdefault(mt, m.mats[mat]); c0, c1 = col(int(tipo[i]), az); j = 1 + az.uniform(-.05, .05); n0 = len(F_)
        for a in range(5):
            c = mz(c0, c1, suave((us[a] + us[a + 1])/2*1.05))*j
            for k in range(4):
                b = (k + 1) % 4; p = np.array([Q[i, a, k], Q[i, a, b], Q[i, a + 1, b], Q[i, a + 1, k]]) if a < 4 else np.array([Q[i, a, k], Q[i, a, b], Q[i, 5, 0]]); no = m._normal(p); l = np.linalg.norm(no)
                if l < 1e-12: continue
                no = no/l
                if no @ (p.mean(0) - Q[i, a:a + 2].reshape(-1, 3).mean(0)) < 0: p, no = p[::-1], -no
                m.cara(p, no, np.clip(c*(1 + az.uniform(-.03, .03)), 0, 1), mt)
        TODOS.append(dict(pz=pieza, n0=n0, Q=Q[i], tipo=int(tipo[i]))); REG.append(dict(pz=pieza, n0=n0, n1=len(F_), raiz=P[i] + D[i]*L[i]*.25, P=P[i], V=Q[i].reshape(-1, 3), r=r))

def pega(m, pieza, cara=False):
    """El peso de cada mechón es el de su raíz."""
    R = [q for q in REG if q['pz'] == pieza]
    if not R: return
    ar = cKDTree(np.concatenate([q['V'] for q in R])); de = np.repeat(np.arange(len(R)), [len(q['V']) for q in R]); B, W = C.cuatro(*C.pesos_cuerpo(np.array([q['raiz'] for q in R]), np.zeros(len(R)) if cara else None)); m.blandas[pieza] = lambda X_, ar=ar, de=de, B=B, W=W: (B, W[de[ar.query(X_)[1]]])

def tonos():
    t = C.tono; K0, K1, K2, K3, Q0, Q1, Q2, Q3 = (t(q) for q in ('K0', 'K1', 'K2', 'K3', 'Q0', 'Q1', 'Q2', 'Q3')); T = {0: ((mz(K3, K2, .25), K1), (mz(K3, K2, .55), mz(K1, K0, .45)), (K3, mz(K2, K1, .55)), (mz(K3, K2, .4), mz(K1, K0, .2))), 1: ((Q3, Q1), (Q3, mz(Q2, Q1, .5)), (Q2, mz(Q1, Q0, .5))), 2: ((mz(K2, K1, .4), K0), (mz(K2, K1, .7), K0), (mz(K3, K2, .8), mz(K1, K0, .6)))}
    return lambda k, az: T[k][az.randrange(len(T[k]))]

def mechones(m, F, E):
    import mau_cuerpo as B
    REG.clear(); M = S['manto']; az = random.Random(12); col = tonos(); el = not S['ella']; k = 1.0 if el else .90; tt = ('tronco', 'cuello'); m.pieza('Pelaje', (0, 0, 0), G.NOMBRE); m.pieza('PeloCabeza', (0, 0, 0), G.NOMBRE); f = np.array(S['cabeza']); u_ = B.uniN
    def pone(P, N, D, g, L, w, si=None, tipo=None, pieza='Pelaje', **kw):
        """si: los que no van. tipo None: lo dice el dibujo, mirado a media altura del mechón, que es lo que se ve."""
        gg = np.array([g]*len(P)); D = u_(D, N); L = np.broadcast_to(np.asarray(L, float), len(P)); t = np.where(M.en_mancha(P + D*L[:, None]*.50) < .98, 1, np.where(B.claro(P + D*L[:, None]*.25, N, gg), 2, 0)) if tipo is None else np.broadcast_to(tipo, len(P)); v = np.ones(len(P), bool) if si is None else ~si; r = C._ropa_encima(P, gg); kw = {a: (np.broadcast_to(np.asarray(b, float), len(P))[v] if a in ('abre', 'cae') else b) for a, b in kw.items()}
        matas(m, pieza, P[v], N[v], D[v], L[v], np.broadcast_to(np.asarray(w, float), len(P))[v], t[v], az, col, list(r[v]), **kw)
    vuelta = lambda n, j: 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.10, .10) for _ in range(n)]))/n
    # ---- el tronco, de abajo hacia arriba no: de arriba abajo, cada vuelta tapa la raíz de la que sigue
    for j, y in enumerate(np.arange(1.345, .760, -.0655)):
        w = .0500*k; P0, _ = B.en_tronco(F, y, np.arange(0, 360, 30)); r = float(np.linalg.norm(P0[:, [0, 2]], axis=1).mean()); n = max(9, int(round(2*math.pi*r/(w*1.72)))); a = vuelta(n, j); P, N = B.en_tronco(F, np.full(n, y), a); fr = np.cos(np.radians(a)); at = np.clip(-fr, 0, 1); ba = y < .86
        si = np.min([F.base(P, solo=(q + l,)) for q in ('brazo', 'pierna') for l in 'DI'], 0) < -.012; D = np.tile(-Y, (n, 1)); tp = np.where(M.en_mancha(P - Y*.075) < .98, 1, np.where(B.claro(P - Y*.04, N, np.array(['tronco']*n)), 2, 0)); q_ = int(np.argmax(-fr)); tp[q_] = 1 if y > .85 else tp[q_]; pone(P, N, D, 'tronco', (.172 + .026*at)*k*(1 - .34*(ba and 1)*(fr > .2)), w, si, tp, abre=np.where(fr > .5, .58, .78)*(1 - .4*ba*(fr > .2)), cae=np.where(fr > .5, .10, .28))
    for j, (y, n, a, L) in enumerate(((1.125, 3, 14, .165), (1.190, 4, 22, .180), (1.255, 5, 30, .185), (1.320, 6, 38, .180))):                                                                       # los largos de la pechera, que se juntan en punta: con todos iguales parecía un pescado
        g = np.linspace(-a, a, n); P, N = B.en_tronco(F, np.full(n, y), g); D = np.tile(-Y, (n, 1)) + np.stack([-np.sin(np.radians(g))*.75, 0*g, 0*g], 1); pone(P + N*.012, N, D, 'tronco', L*1.08*k, .044*k, tipo=2, abre=.72, cae=.06)
    # ---- brazos y piernas: vueltas como las de la cola del Maine Coon; en el antebrazo y la canilla, una sí y una no son barra
    for l, sg in (('D', 1), ('I', -1)):
        for (g, a, b), (ts, L, w, ab, ca) in zip(B.MIEMBROS(l), (((-.30, -.06, .16, .37, .58, .79, .96), .148, .0440, .80, .32), ((.12, .31, .50, .68, .85), .122, .0385, .72, .27), ((-.10, .06, .22, .38, .54, .70, .86), .164, .0490, .82, .34), ((.09, .25, .41, .57, .73, .88, 1.0), .124, .0400, .72, .28))):
            A, B_ = E.pos[a], E.pos[b]; L_ = float(np.linalg.norm(B_ - A)); d = uni(B_ - A)
            for j, t in enumerate(ts):
                P0, _ = B.en_hueso(F, A, B_, np.full(12, t), np.arange(0, 360, 30), g); r = float(np.linalg.norm(P0 - (A + (B_ - A)*t), axis=1).mean()); n = max(7, int(round(2*math.pi*r/(w*k*1.70)))); q = vuelta(n, j); P, N = B.en_hueso(F, A, B_, np.full(n, t), q, g); si = F.base(P, solo=tt) < -.010; si |= np.linalg.norm(P - A, axis=1) > 1.45*L_
                if a[0] in 'MB' and a[0] != 'B' or a[:3] == 'Mus': si |= F.base(P, solo=('piernaI' if l == 'D' else 'piernaD',)) < .010
                dentro = N[:, 0]*sg < -.55; at = np.clip(-N[:, 2], 0, 1); tipo = None
                if a[:3] in ('Ant', 'Can'): fin = t > (.80 if a[0] == 'A' else .68); tipo = np.where(fin, 2, np.where((j % 2 == 0) & ~dentro, 1, np.where(dentro, 2, 0)))
                pone(P, N, np.tile(d, (n, 1)) - Y*.10, g, L*k*(1 + .22*at)*np.where(dentro, .72, 1), w*k, si, tipo, abre=np.where(dentro, .34, ab), cae=np.where(dentro, .04, ca))
    # ---- el cuello: una gola corta, que es lo que más le cambia la silueta
    for j, (y, L, ab, ca) in enumerate(((1.565, .190, .95, .42), (1.505, .205, .95, .44), (1.445, .200, .85, .38), (1.392, .175, .75, .28))):
        w = .0470*k; P0, _ = B.en_tronco(F, y, np.arange(0, 360, 30)); r = float(np.linalg.norm(P0[:, [0, 2]], axis=1).mean()); n = max(12, int(round(2*math.pi*r/(w*1.55)))); a = vuelta(n, j); P, N = B.en_tronco(F, np.full(n, y), a); N = u_(N*V(1, .35, 1), np.zeros_like(N) + 1e-9); fr = np.cos(np.radians(a)); si = np.min([F.base(P, solo=('brazo' + l,)) for l in 'DI'], 0) < -.012; t = np.where(fr > .35, 2, np.where(M.en_mancha(P - Y*.07) < 1.15, 1, 0)); pone(P, N, np.tile(-Y, (n, 1)), 'tronco', L*k, w, si, t, abre=ab, cae=ca)
    # ---- la cabeza: nace en la frente y los pómulos y corre hacia la nuca. La cara queda pintada, como siempre
    O = S['HC'] + V(0, -.005, -.010); ph = .058
    for j, th in enumerate(np.arange(40, 172, ph/.33*57.3)):
        w = .0415*(1.06 if el else 1.0); n = max(5, int(round(2*math.pi*math.sin(math.radians(th))*.33/(w*1.62)))); fi = np.radians(vuelta(n, j)); a = math.radians(th); D0 = np.stack([np.cos(fi)*math.sin(a), np.sin(fi)*math.sin(a), np.full(n, math.cos(a))], 1); P = B.rayo_de(F, np.tile(O, (n, 1)), D0*f/np.linalg.norm(D0*f, axis=1, keepdims=True), ('cabeza',), .62); N = F.grad(P, 2e-3, lambda q: F.base(q, solo=('cabeza',))); q = (P - S['HC'])/f
        nu = suave((-q[:, 2] - .02)/.20) if False else np.clip((-q[:, 2] - .02)/.20, 0, 1); D = -Z*(1 - .75*nu)[:, None] - Y*(.10 + 1.25*nu)[:, None] + X*(np.sign(q[:, 0])*.30*np.clip(np.abs(q[:, 0])/.2, 0, 1)*nu)[:, None]; si = (F.base(P, solo=('cuello', 'tronco')) < -.010) | ((q[:, 2] > .115) & (q[:, 1] < .165)) | ((q[:, 1] < -.10) & (q[:, 2] > -.02)) | ((q[:, 2] > .02) & (np.abs(q[:, 0]) < .21) & (q[:, 1] < .15) & (q[:, 1] > -.12))
        for s_ in (1, -1): c = (P - C.h_(s_*.188, .180, -.030))/f; si |= (np.abs(c[:, 0]*.9 + c[:, 1]*.4*s_) < .120) & (np.abs(c[:, 2]) < .060) & (c[:, 1] > -.07)
        at = np.clip((.10 - q[:, 2])/.28, 0, 1); pone(P, N, D, 'cabeza', .078 + .162*at, w*(.74 + .38*at), si, pieza='PeloCabeza', abre=.36 + .69*at, cae=.06 + .36*at, desv=.20)
    patas(m, F, E, az, col); mejillas(m, F, E, az, col); pega(m, 'Pelaje'); pega(m, 'PeloCabeza', True); pega(m, 'Mejillas', True)

def patas(m, F, E, az, col):
    """Los flecos del talón y el pelo del empeine, que le tapa el nacimiento de los dedos. Van con el pie."""
    k = 1.0 if not S['ella'] else .90
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('PeloPie' + l, (0, 0, 0), G.NOMBRE); m.blandas['PeloPie' + l] = lambda X_, l=l: (['Pie' + l], np.ones((len(X_), 1))); K = S['TOBILLO']*V(sg, 1, 1); r_ = 'sin_zapatos' if not S['ella'] else ''
        a = np.radians(np.arange(95, 266, 24.0)); N = np.stack([np.sin(a), 0*a, np.cos(a)], 1); P = K + V(0, -.020, -.012) + N*V(.078, 0, .080)*k; matas(m, 'PeloPie' + l, P, N, np.tile(-Y, (len(a), 1)), .105*k, .036*k, np.full(len(a), 2), az, col, [r_]*len(a), abre=.55, cae=.20)
        for j, (z, y) in enumerate(((.005, .118), (.055, .098))): b = np.radians(np.linspace(-62, 62, 5 if j else 4)); N = np.stack([np.sin(b), np.cos(b), 0*b], 1); P = V(K[0] + sg*.004, y - .045, z) + N*V(.082, .050, 0)*k; matas(m, 'PeloPie' + l, P, N, np.tile(Z - Y*.25, (len(b), 1)), .092*k, .034*k, np.full(len(b), 2), az, col, [r_]*len(b), abre=.45, cae=.06)

def mejillas(m, F, E, az, col):
    """La mejilla en punta, que siempre va; las patillas y el jopo son formas para elegir."""
    m.pieza('Mejillas', (0, 0, 0), G.NOMBRE); f = np.array(S['cabeza']); k = 1.0 if not S['ella'] else .90
    for sg in (1, -1):
        P, N, D, L, T, R = [], [], [], [], [], []
        for j, (y, z, l) in enumerate(((.045, -.030, .150), (.005, .005, .170), (-.035, -.030, .190), (-.070, .015, .205), (-.105, -.015, .205), (-.135, .030, .195), (-.150, -.020, .175))):
            p = F.rayo((S['HC'] + V(0, y, z)*f)[None], uni(V(sg, -.12, .10))[None], .5, lambda q: F.base(q, solo=('cabeza', 'quijada')))[0]; n = F.grad(p[None], 2e-3, F.base)[0]
            for r, dy, dz, lk in (('', 0, 0, 1), ('var_patillas', .010, -.020, 1.60)): P.append(p + V(0, dy, dz)); N.append(n); D.append(uni(V(sg*.25, -.60 - .05*j, -.62))); L.append(l*1.15*lk*k); T.append(1 if j % 3 == 1 and not r else 2 if y < -.08 else 0); R.append(r)
        ab = np.array([1.0 if not r else 1.25 for r in R]); matas(m, 'Mejillas', np.array(P), np.array(N), np.array(D), np.array(L), .047*k, T, az, col, R, abre=ab, cae=ab*.40, g=.42)

# ------------------------------------------------------------------------------ la ropa manda
def despeja(m, margen=.022, orilla=.075):
    import mau_cuerpo as B
    ropa = {}
    for n in m.orden:
        for c in m.piezas[n]['caras']:
            r = c[3].split('|')[1] if '|' in c[3] else ''
            if r in ('armadura', 'pantalones', 'zapatos', 'casco') and m.piezas[n]['escala'] > .5: ropa.setdefault(r, []).append(c[0])
    A = {}
    for r, L in ropa.items():
        P = []
        for c in L:
            for a in range(1, len(c) - 1):
                t = c[[0, a, a + 1]]; k = max(1, int(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1]))/.014)); P += [t[0] + (t[1] - t[0])*i/k + (t[2] - t[0])*j/k for i in range(k + 1) for j in range(k + 1 - i)]
        A[r] = cKDTree(np.array(P))
    mv = []
    for q in REG:
        if q['r']: continue
        v = q['V'][4:]; d = {r: float(a.query(v)[0].min()) for r, a in A.items()}; r = min(d, key=d.get) if d else ''
        if d and d[r] < margen:
            q['r'] = 'sin_' + r; mt = 'Pelaje|sin_' + r; m.mats.setdefault(mt, m.mats['Pelaje']); mv.append((q['P'], r))
            for c in m.piezas[q['pz']]['caras'][q['n0']:q['n1']]: c[3] = mt
    if not mv: return
    ar = cKDTree(np.array([p for p, _ in mv])); rs = [r for _, r in mv]; ya = cKDTree(np.array([q['P'] for q in REG if not q['r']])); B.pelaje(m, S['_R'], C.Postura0(m)); L = m.piezas['Corto']['caras']; S_ = []
    for i in range(0, len(L), 6):
        c = L[i:i + 6]
        if not all('|' not in z[3] for z in c): continue
        p = c[0][0].mean(0); d, j = ar.query(p)
        if d < orilla and ya.query(p)[0] > .030:
            mt = 'Pelaje|con_' + rs[j]; m.mats.setdefault(mt, m.mats['Pelaje'])
            for z in c: z[3] = mt; S_.append(z)
    m.piezas['Corto']['caras'] = S_; print('pelo: %d mechones, %d ceden a la ropa, %d caras de pelo corto' % (len(REG), len(mv), len(S_)))
