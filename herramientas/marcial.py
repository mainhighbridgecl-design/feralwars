"""Motor de pelea cuerpo a cuerpo: uno o varios personajes de dos piernas que se resuelven a la vez, así una mano puede agarrar de verdad la
muñeca del otro, una cadera cargarlo y un cuerpo caer con peso.

Un clip es Clip(nombre, segundos, poses): una pose por cuerpo, cada una hecha con actuar(CLAVES, extra, fx). Claves = (segundo en que llega,
dict(parámetros), forma, cuánto demora en llegar). Lo que no se nombra queda como en la guardia del personaje.

    raiz=(x, y, z)  gir=(x, y, z)   todo el cuerpo; gira alrededor de «eje» (la cadera). Se mide en su propio piso: +z es hacia donde mira al empezar
    cad  cadg  cin  pec             cadera (corre, gira), cintura y pecho. Grados: x adelante, y a los lados, z ladeo
    tw                              torsión: nace en la cadera, sigue la cintura y llega al pecho, cada una a su tiempo (positivo = adelanta el lado I)
    cab  flojo                      la cabeza se mide contra el cuerpo entero, no contra el pecho: sigue mirando al rival aunque el tronco gire. flojo = 1: cuelga
    pD, pI = pie(x, z, yaw, talon)  pie apoyado en el piso          pata(p, d, s)   pie en el aire: dónde, hacia dónde apunta y adónde mira la suela
             rodilla(p, pd)         rodillazo: la rodilla va a p
    mD, mI = mano(p, en, d, n, pose) la palma va a p; d = hacia dónde van los dedos, n = adónde mira la palma       codo(p, fd)  codazo: el codo va a p
    en = 'piso', 'raiz', 'mundo', una pieza propia ('Pecho') o una del otro ('o:Cabeza', 'o:ManoD')
    cae                             1 = el punto más bajo del cuerpo toca justo el piso (acostado, rodando); bota = cuánto rebota del piso
    aplasta, viento, vis            alto del cuerpo, viento hacia atrás, 0 = desapareció
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from leon_alba_clips import mezcla_giro

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi; I3 = np.eye(3); LADO = (('D', 1), ('I', -1))
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))
def sube(t, a, b): return suave((t - a)/(b - a)) if b > a else float(t >= a)
def pulso(t, a, b, c, d): return sube(t, a, b)*(1 - sube(t, c, d))
def campana(t, c, a): return math.cos(math.pi*.5*(t - c)/a)**2 if abs(t - c) < a else 0.0
FORMA = dict(s=lambda u: u*u*(3 - 2*u), l=lambda u: u, a=lambda u: u**2.6, A=lambda u: u**4, d=lambda u: 1 - (1 - u)**2.8, D=lambda u: 1 - (1 - u)**5, r=lambda u: 1 + 2.7*(u - 1)**3 + 1.7*(u - 1)**2, R=lambda u: 1 - math.exp(-5.5*u)*math.cos(11*u)*(1 - u**6), p=lambda u: 1.0 if u > 0 else 0.0)
def ks(t, *K):
    """Claves (t, valor[, forma]): s suave, l pareja, a acelera, A acelera más, d frena, D frena más, r se pasa y vuelve, R rebota, p de golpe."""
    if t <= K[0][0]: return np.asarray(K[0][1], float)*1.0
    for a, b in zip(K, K[1:]):
        if t < b[0]: u = FORMA[b[2] if len(b) > 2 else 's']((t - a[0])/(b[0] - a[0])); return np.asarray(a[1], float)*(1 - u) + np.asarray(b[1], float)*u
    return np.asarray(K[-1][1], float)*1.0
def k1(t, *K): return float(ks(t, *K))
def base(f, p): f = uni(f); p = np.asarray(p, float); p = uni(p - f*np.dot(f, p)); return np.column_stack([f, p, np.cross(f, p)])
def lleva(a, b):
    a, b = uni(a), uni(b); c = float(np.dot(a, b))
    if c < -.99999: return eje_giro(np.cross(a, X) if abs(a[0]) < .9 else np.cross(a, Y), math.pi)
    v = np.cross(a, b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return I3 + K + K @ K/(1 + c)
def mat(g): return g if isinstance(g, np.ndarray) and g.shape == (3, 3) else giro(*g)

# ------------------------------------------------------------------------------ manos y pies
#              pulgar      índice      medio       chico
DEDOS = dict(suave=((10, 12), (18, 22), (24, 26), (30, 30)), abierta=((-10, 0), (-6, 4), (-6, 4), (-6, 4)), puno=((50, 52), (84, 92), (86, 92), (86, 92)), agarra=((40, 44), (62, 62), (64, 64), (66, 64)), garra=((0, 42), (-14, 60), (-14, 60), (-14, 60)),
             apunta=((46, 52), (-2, 2), (84, 88), (86, 90)), plana=((14, 10), (0, 3), (0, 3), (0, 3)), dos=((40, 56), (-4, 2), (-4, 2), (84, 88)), pinza=((30, 34), (50, 44), (74, 74), (80, 82)), ok=((38, 40), (58, 56), (10, 14), (4, 10)), pulgar=((-26, -6), (84, 90), (86, 90), (86, 90)), floja=((14, 20), (30, 34), (34, 38), (40, 40)))
def dedos(n): return np.array(DEDOS[n] if isinstance(n, str) else n, float)
def mano(p, en='raiz', d=None, n=None, pose='suave', codo=None, gl=(0, 0, 0), arco=(0, 0, 0)): return dict(tipo='mano', p=p, en=en, d=d, n=n, pose=pose, codo=codo, gl=gl, arco=arco)
def codo(p, fd, en='raiz', pose='puno', gl=(0, 0, 0)): return dict(tipo='codo', p=p, en=en, fd=fd, pose=pose, gl=gl, d=None, n=None, codo=None, arco=(0, 0, 0))
def pie(x=0.0, z=0.0, yaw=0.0, talon=0.0, y=0.0, ladeo=0.0, dedos=0.0, en='piso', rod=None, arco=0.0): return dict(tipo='pie', v=(x, y, z), g=(yaw, talon, ladeo), dedos=dedos, en=en, rod=rod, arco=arco)
def pata(p, d=(0, 0, 1), s=(0, -1, 0), en='raiz', rod=(0, .3, 1), planta=False, dedos=0.0, arco=0.0): return dict(tipo='pata', p=p, d=d, s=s, en=en, rod=rod, planta=planta, dedos=dedos, arco=arco)
def rodilla(p, pd=(0, -1, -.35), en='raiz', d=None, dedos=0.0): return dict(tipo='rodilla', p=p, pd=pd, en=en, d=d, dedos=dedos, arco=0.0, rod=None)
def lugar(en, p=(0, 0, 0), g=(0, 0, 0), s=1.0, eng=None, arco=0.0): return dict(tipo='lugar', en=en, p=p, g=g, s=s, eng=eng, arco=arco)
def espejo(q):
    """La misma mano o pie para el otro lado."""
    q = dict(q); m = lambda v: None if v is None else (-v[0], v[1], v[2])
    for k in ('p', 'd', 'n', 'codo', 'fd', 'rod', 'v', 'pd', 's'):
        if k in q and q[k] is not None and not np.isscalar(q[k]): q[k] = m(q[k])
    if q['tipo'] == 'pie': q['g'] = (-q['g'][0], q['g'][1], -q['g'][2])
    return q
def ref(l, q): return q if l == 'D' else espejo(q)

BASE = dict(raiz=(0, 0, 0), gir=(0, 0, 0), eje=(0, .55, 0), cad=(0, 0, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(0, 0, 0), tw=0.0, cab=(0, 0, 0), flojo=0.0, cae=0.0, bota=0.0, vis=1.0, aplasta=1.0, viento=0.0, aire=.3, estelas=())
RETRASO = dict(cin=.012, pec=.026, cab=.040)


class Cuerpo:
    """Resuelve la postura de un personaje: giros y lugares en el mundo de cada pieza."""
    def __init__(s, m, G=(0, 0, 0)):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.pad = {n: m.piezas[n]['padre'] for n in m.orden}; s.raiz = m.raiz; s.fx = [n for n in m.orden if n.startswith('Fx') and s.pad[n] == s.raiz]; s.fxc = [n for n in m.orden if n.startswith('Fx') and s.pad[n] != s.raiz]; s.ant = {}; s.dob = {}; s.otro = None
        s.Gr = ry(math.radians(G[2])); s.Gp = V(G[0], 0, G[1])
        for d, (a, b, c) in ((m.pata, 'HKA'), (m.brazo, 'SEW')):
            for q in d.values(): A, B, C_ = q[a], q[b], q[c]; k = uni(C_ - A); po = B - A; q['polo'] = uni(po - k*np.dot(po, k)); q['L'] = (float(np.linalg.norm(B - A)), float(np.linalg.norm(C_ - B))); q['M1'] = s._marco(B - A, q['polo']); q['M2'] = s._marco(C_ - B, q['polo'])
        s.simples = [n for n in m.orden if n not in s.fx and n not in s.fxc]; s.objs = m.objetos; s.casa = m.casa
        # puntos de apoyo para acostarse: los extremos de las piezas gordas
        D = [uni(V(x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]; s.apoyo = []
        for n in m.apoya:
            Q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - s.P[n]; s.apoyo.append((n, Q[sorted({int(np.argmax(Q @ d)) for d in D})]))
    @staticmethod
    def _marco(d, polo): d = uni(d); l = uni(np.cross(polo, d)); return np.column_stack([l, d, np.cross(l, d)])
    @staticmethod
    def _dos(S, T, a, b, polo, estira=1.05):
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); k = lim(D/((a + b)*.985), 1.0, estira); a, b = a*k, b*k; D = min(max(D, abs(a - b) + .02), (a + b)*.9985); x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = polo - u*np.dot(polo, u); q = uni(q) if np.linalg.norm(q) > 1e-5 else uni(np.cross(u, X)); return S + u*x + q*h, S + u*D
    def _dobla(s, k, S, T, polo, R, rapido=1.0):
        """Hacia dónde apunta el codo o la rodilla: va hacia donde se pide, pero sin darse vuelta de un cuadro a otro."""
        u = uni(T - S); q = polo - u*np.dot(polo, u); n = float(np.linalg.norm(q)); a = s.dob.get(k); q = q/n if n > 1e-5 else None
        if a is not None:
            p = R @ a; p = p - u*np.dot(p, u); m = float(np.linalg.norm(p))
            if m > 1e-3:
                p = p/m
                if q is None: q = p
                else:
                    c = float(np.dot(p, q)); g = math.acos(lim(c, -1.0, 1.0)); mx = math.radians(6 + 12*lim(n*2.2))*rapido
                    if g > mx: e = np.cross(p, q); e = u*(1.0 if np.dot(e, u) >= 0 else -1.0); q = eje_giro(e, mx) @ p
        q = q if q is not None else uni(np.cross(u, X)); s.nue[k] = R.T @ q; return q

    def espacio(s, en):
        """(giro, función punto-del-reposo -> mundo). En una mano, el punto se mide desde el centro de la palma."""
        if en == 'mundo': return I3, lambda p: np.asarray(p, float)
        if en == 'piso': return s.Gr, lambda p: s.Gp + s.Gr @ np.asarray(p, float)
        if en == 'raiz': return s.Rr, lambda p: s.pr + s.Rr @ (np.asarray(p, float) - s.ej)
        if en.startswith('o:'): return s.otro.espacio(en[2:])
        q = s.P[en]
        if en in s.W: R, o = s.W[en], s.pos[en]
        elif en in s.ant: R, o = s.ant[en]
        else: R, o = s.W['Pecho'], s.pos['Pecho'] + s.W['Pecho'] @ (q - s.P['Pecho'])
        if en in ('ManoD', 'ManoI'): c = s.m.mano[en[-1]]['c']; return R, lambda p: o + R @ (c - q + np.asarray(p, float))
        return R, lambda p: o + R @ (np.asarray(p, float) - q)
    def punto(s, en, p): return s.espacio(en)[1](p)
    def pon(s, n, R=I3, dt=None):
        pa = s.pad[n]; Wp = s.W[pa]; s.W[n] = Wp if R is I3 else Wp @ R; d = s.P[n] - s.P[pa]; d = d if dt is None else d + np.asarray(dt, float); s.pos[n] = s.pos[pa] + Wp @ d
    def lugar(s, L):
        """L = [(peso, lugar)...]: punto, giro y tamaño."""
        p = np.zeros(3); R = None; ac = e = 0.0; h = 0.0; qs = []
        for w, l in L:
            if callable(l): q, Rl, k = l(s); Rl = mat(Rl)
            else: Re, f = s.espacio(l['en']); q = f(l['p']); Rl = (Re if l['eng'] is None else s.espacio(l['eng'])[0]) @ mat(l['g']); k = l['s']; h += l['arco']*w
            p = p + q*w; e += k*w; ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac); qs.append(q)
        if len(L) == 2 and h: p = p + Y*h*4*L[0][0]*L[1][0]*lim(float(np.linalg.norm(qs[1] - qs[0]))/.12)          # quieto no salta
        return p, R, e

    # ---------------------------------------------------------------- por partes, para que dos cuerpos puedan mirarse
    def tronco(s, q, t, dy=0.0):
        P = s.P; W, pos, S = s.W, s.pos, s.S = {s.raiz: I3, None: I3}, {s.raiz: np.zeros(3), None: np.zeros(3)}, {}; s.nue = {}; s.q = q; s.q_t = t
        s.ej = np.asarray(q['eje'], float); s.Rr = s.Gr @ giro(*q['gir']); s.pr = s.Gp + s.Gr @ (np.asarray(q['raiz'], float) + s.ej) + Y*dy; R = s.Rr; tw = q['tw']; cg = np.asarray(q['cadg'], float) + V(0, tw[0]*.42, 0); s.vis = max(.002, q['vis'])
        W['Cadera'] = R @ giro(*cg); pos['Cadera'] = s.pr + R @ (P['Cadera'] - s.ej + np.asarray(q['cad'], float)); S['Cadera'] = np.ones(3)*s.vis; a = q['aire']
        s.pon('Cintura', giro(*(np.asarray(q['cin'], float) + V(0, tw[1]*.26, 0)))); s.pon('Pecho', giro(*(np.asarray(q['pec'], float) + V(0, tw[2]*.32, 0)))); s.pon('Torax'); S['Torax'] = np.array([1 + .022*a, 1 + .010*a, 1 + .040*a])
        Rc = W['Pecho']; f = lim(q['flojo']); Rl = R @ giro(*q['cab']) if f < .999 else None; Rf = Rc @ giro(*q['cab']) if f > .001 else None; Rh = Rl if Rf is None else (Rf if Rl is None else mezcla_giro(Rl, Rf, f)); W['Cuello'] = mezcla_giro(Rc, Rh, .5); pos['Cuello'] = pos['Pecho'] + Rc @ (P['Cuello'] - P['Pecho']); W['Cabeza'] = Rh; pos['Cabeza'] = pos['Cuello'] + W['Cuello'] @ (P['Cabeza'] - P['Cuello'] + V(0, .003*a, 0))
        s.m.cara(s, q, t)
    def piernas(s, q):
        for l, g in LADO: s._pierna(q['p' + l], l, g)
    def cosas(s, q, manos):
        for k, n in s.objs.items():
            if s._en_mano(q[k]) == manos: s._objeto(k, n, q[k])
    def brazos(s, q):
        for l, g in LADO: s._brazo(q['m' + l], l, g)
    def cierra(s, q, t):
        for n in s.simples:
            if n not in s.W: s.pon(n)
        if s.m.extra: s.m.extra(s, q, t)
        for n in ('ManoD', 'ManoI', *s.objs.values()): s.ant[n] = (s.W[n], s.pos[n])
        s.dob.update(s.nue)
    def bajo(s):
        """Lo más bajo del cuerpo, para acostarlo sobre el piso."""
        return min(float((s.pos[n][1] + Q @ s.W[n][1]).min()) for n, Q in s.apoyo if n in s.W)

    @staticmethod
    def _en_mano(L): return L is not None and any(l is not None and (not callable(l)) and 'Mano' in l['en'] for _, l in L)
    def _objeto(s, k, n, L):
        ca = s.casa[k]; p, R, e = s.lugar([(1.0, ca)] if L is None else [(w, ca if l is None else l) for w, l in L]); s.W[n], s.pos[n] = R, p; propio = 1.0 if L is None else sum(w for w, l in L if l is None or (not callable(l) and l['en'] not in ('mundo', 'piso'))); s.S[n] = np.ones(3)*max(.002, e*(s.vis if propio > .5 else 1.0))

    def _pierna(s, L, l, g):
        W, pos, P = s.W, s.pos, s.P; d = s.m.pata[l]; ay = s.m.tobillo; T, Rf, de, ac, h = np.zeros(3), None, 0.0, 0.0, 0.0; Rc = W['Cadera']; H = pos['Cadera'] + Rc @ (d['H'] - P['Cadera']); PO = np.zeros(3); qs = []; lu, ll = d['L']; R0 = ry(math.radians(-g*s.m.gpie))
        for w, p in L:
            Re, f = s.espacio(p['en'])
            if p['tipo'] == 'pie':
                yaw, ta, la = p['g']; Ry = ry(math.radians(yaw)); Rp = Ry @ rx(math.radians(ta)) @ rz(math.radians(la)); piv = V(0, -ay, s.m.bola if ta >= 0 else -s.m.taco); a = V(*p['v']) + V(0, ay, 0) + Ry @ piv - Rp @ piv; R_, q = Re @ Rp @ R0, f(a); po = Re @ np.asarray(p['rod'], float) if p['rod'] is not None else Rc @ uni(V(g*.32, .15, 1.0))*.7 + Re @ Ry @ V(g*.10, .10, .9)
            elif p['tipo'] == 'pata':
                q = f(p['p']); fo = uni(Re @ np.asarray(p['d'], float)); dn = Re @ np.asarray(p['s'], float); dn = uni(dn - fo*np.dot(dn, fo)); up = -dn; R1 = np.column_stack([np.cross(up, fo), up, fo]); R_ = R1 @ R0; q = q - (R1 @ V(0, -ay, s.m.bola) if p['planta'] else 0); po = Re @ np.asarray(p['rod'], float); ta = 0
            else:                                               # rodillazo
                Kp = H + uni(f(p['p']) - H)*lu; sd = uni(Re @ np.asarray(p['pd'], float)); q = Kp + sd*ll; po = Kp - (H + q)/2; fo = uni(Re @ np.asarray(p['d'], float)) if p['d'] is not None else uni(sd*.75 + uni(np.cross(np.cross(sd, Kp - H), sd))*-.55 if np.linalg.norm(np.cross(sd, Kp - H)) > 1e-3 else sd); dn = uni(sd - fo*np.dot(sd, fo)) if abs(np.dot(sd, fo)) < .97 else uni(-(Kp - H) - fo*np.dot(-(Kp - H), fo)); up = -dn; R_ = np.column_stack([np.cross(up, fo), up, fo]) @ R0; ta = 0
            T = T + q*w; ac += w; qs.append((q, R_)); Rf = R_ if Rf is None else mezcla_giro(Rf, R_, w/ac); PO = PO + uni(po)*w; de += w*(p['dedos'] - (ta if ta > 0 else 0)); h += p['arco']*w
        if len(L) == 2 and h: T = T + Y*h*4*L[0][0]*L[1][0]*lim((float(np.linalg.norm(qs[1][0] - qs[0][0])) + .06*float(np.linalg.norm(qs[1][1][:, 2] - qs[0][1][:, 2])))/.09)          # si no cambia de lugar, no levanta el pie
        polo = s._dobla('p' + l, H, T, uni(PO), Rc, 1.6); K, A = s._dos(H, T, lu, ll, polo, 1.04); po = K - (H + (A - H)*lu/(lu + ll)); po = uni(po) if np.linalg.norm(po) > 1e-4 else polo
        W['Muslo' + l] = s._marco(K - H, po) @ d['M1'].T; pos['Muslo' + l] = H; W['Pierna' + l] = s._marco(A - K, po) @ d['M2'].T; pos['Pierna' + l] = K; W['Pie' + l], pos['Pie' + l] = Rf, A; F = ry(math.radians(g*s.m.gpie)); s.pon('Punta' + l, F @ rx(math.radians(de)) @ F.T)

    def _brazo(s, L, l, g):
        W, pos, P = s.W, s.pos, s.P; d = s.m.brazo[l]; h = s.m.mano[l]; B0 = base(h['f'], h['p']); T, C, F = np.zeros(3), np.zeros(3), np.zeros((4, 2)); GL = np.zeros(3); Rm, ac, ar = None, 0.0, np.zeros(3); Rp = W['Pecho']; H0 = pos['Pecho'] + Rp @ (d['S'] - P['Pecho']); la, lb = d['L']; off = h['c'] - P['Mano' + l]; F0_ = h['f']
        for w, q in L:
            Re, f = s.espacio(q['en']); F = F + dedos(q['pose'])*w; GL = GL + np.asarray(q['gl'], float)*w; ar = ar + np.asarray(q['arco'], float)*w
            if q['tipo'] == 'codo':
                Ep = H0 + uni(f(q['p']) - H0)*la; fd = uni(Re @ np.asarray(q['fd'], float)); Wr = Ep + fd*lb; T = T + (Wr + fd*float(off @ F0_))*w; C = C + uni(Ep - (H0 + Wr)/2)*w; continue
            T = T + f(q['p'])*w; C = C + Rp @ uni(np.asarray(q['codo'] if q['codo'] is not None else (g*.70, -.75, -.35), float))*w
            if q['d'] is not None: R_ = Re @ base(q['d'], q['n']) @ B0.T; ac += w; Rm = R_ if Rm is None else mezcla_giro(Rm, R_, w/ac)
        if len(L) == 2 and ar.any(): T = T + Rp @ ar*4*L[0][0]*L[1][0]
        polo0 = uni(C) if np.linalg.norm(C) > 1e-6 else Rp @ V(0, -1, 0); Rh = Rm
        for k in range(1 if ac > .999 else 3):
            Tw = T - (Rh @ off if Rh is not None else uni(T - H0)*float(off @ F0_)); fal = float(np.linalg.norm(Tw - H0)) - (la + lb)*.94; H = H0 + uni(Tw - H0)*lim(fal*.7, 0, .055); polo = s._dobla('b' + l, H, Tw, polo0, Rp, 1.8) if k == 0 else polo; E, A = s._dos(H, Tw, la, lb, polo); po = E - (H + (A - H)*la/(la + lb)); po = uni(po) if np.linalg.norm(po) > 1e-4 else polo; W1 = s._marco(E - H, po) @ d['M1'].T; W2 = s._marco(A - E, po) @ d['M2'].T; Rs = W2 @ giro(*GL); Rh = Rs if Rm is None else (Rm if ac > .999 else mezcla_giro(Rs, Rm, ac))
        W['Brazo' + l], pos['Brazo' + l], W['Antebrazo' + l], pos['Antebrazo' + l], W['Mano' + l], pos['Mano' + l] = W1, H, W2, E, Rh, A
        for a, b, ej, i, sg in h['dedos']: s.pon(a, eje_giro(ej, sg*math.radians(F[i, 0]))); s.pon(b, eje_giro(ej, sg*math.radians(F[i, 1])))


def resolver(C, Q, t):
    """Todos los cuerpos a la vez: troncos, piernas, cosas sueltas y al final los brazos (dos pasadas, para que las manos encuentren al otro donde está)."""
    for c, q in zip(C, Q): c.tronco(q, t)
    for v in (0, 1):
        for c, q in zip(C, Q): c.piernas(q)
        for c, q in zip(C, Q): c.cosas(q, False); c.brazos(q); c.cosas(q, True)
        if v == 0:
            dy = [(q['bota'] - c.bajo())*lim(q['cae']) if q['cae'] > .01 else 0.0 for c, q in zip(C, Q)]
            if not any(dy) and len(C) == 1: break
            for c, q, d in zip(C, Q, dy):
                if d:
                    W0, p0 = c.W, c.pos; c.tronco(q, t, d)          # el cuerpo baja entero: los brazos quedan donde estaban, un poco más abajo, para que el otro los encuentre
                    for n in W0:
                        if n not in c.W: c.W[n], c.pos[n] = W0[n], p0[n] + Y*d
    for c, q in zip(C, Q): c.cierra(q, t)


# ------------------------------------------------------------------------------ resortes
class Resortes:
    """Lo que cuelga lleva una punta con masa: se atrasa, se pasa de largo, siente el viento y no atraviesa el piso. m.cuelga = [(pieza, hz, freno, tope, aire, peso)]"""
    def __init__(s, c):
        s.c = c; m = c.m; s.L = []
        for n, hz, ze, tope, aire, peso in m.cuelga:
            hj = [h for h in m.orden if m.piezas[h]['padre'] == n and h[:-1] == n[:-1]]; Q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - c.P[n]; d = np.linalg.norm(Q, axis=1); v = c.P[hj[0]] - c.P[n] if hj else Q[d > np.percentile(d, 70)].mean(0); s.L.append((n, v, float(np.linalg.norm(v)), (TAU*hz)**2, 2*ze*TAU*hz, math.cos(math.radians(tope)), math.sin(math.radians(tope)), aire, peso))
        s.hijos = {n: [h for h in m.orden if m.piezas[h]['padre'] == n] for n, *_ in s.L}; s.q = {}; s.y = {}
    def paso(s, dt, viento, t):
        c = s.c; W, pos = c.W, c.pos; fwd = c.Rr @ V(0, 0, -1)
        for n, v, L, k, fr, ct, st, aire, peso in s.L:
            R0 = c.gira.get(n, I3) if hasattr(c, 'gira') else I3; c.pon(n, R0); x = pos[n]; W0 = W[n]; d = W0 @ v; qt = x + d; e = s.q.get(n)
            if e is None or np.linalg.norm(qt - e[2]) > .5: s.q[n] = [qt.copy(), np.zeros(3), qt.copy()]; continue
            q, u, q0 = e; ut = (qt - q0)/dt; vi = fwd*viento*1.6 + Y*(.35*viento*math.sin(t*13 + L*90)) if viento else 0.0; a = (qt - q)*k + (ut - u)*fr + (vi - u)*aire - Y*9*peso; u = u + a*dt; q = q + u*dt; w = q - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); dn, wn = d/L, w/L; co = float(dn @ wn)
            if co < ct: ej = wn - dn*co; ne = math.sqrt(ej @ ej); w = (dn*ct + ej/max(ne, 1e-9)*st)*L
            q2 = x + w
            if q2[1] < .010: q2[1] = .010; w = q2 - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); q2 = x + w
            s.q[n] = [q2, (q2 - e[0])/dt, qt]; W[n] = lleva(d, w) @ W0
        for n, *_ in s.L:
            for h in s.hijos[n]:
                if h not in s.q: c.pon(h)
        for n, pa, hz, ze, ga, a, b in c.m.rebota:              # lo que salta con las sacudidas (el pollito en su bolsillo)
            yv = float(pos[pa][1]); e = s.y.setdefault(n, [yv, 0.0, 0.0, 0.0]); vv = (yv - e[0])/dt; ac = max(-70, min(70, (vv - e[1])/dt)); e[0], e[1] = yv, vv; om = TAU*hz; e[3] += (-om*om*e[2] - 2*ze*om*e[3] - ga*ac)*dt; e[2] += e[3]*dt
            if not a <= e[2] <= b: e[2] = lim(e[2], a, b); e[3] *= -.25


# ------------------------------------------------------------------------------ claves
OBJ = ('pD', 'pI', 'mD', 'mI')
def _tramo(K, t):
    if t <= K[0][0]: return K[0][1], K[0][1], 0.0
    for a, b in zip(K, K[1:]):
        if t < b[0]: return a[1], b[1], FORMA[b[2]]((t - a[0])/(b[0] - a[0]))
    return K[-1][1], K[-1][1], 0.0
def _fluido(K, t):
    """Curva que pasa por las claves sin frenarse en cada una (tangentes sin pasarse); las claves con forma propia mandan en su tramo."""
    n = len(K)
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    i = next(j for j in range(n - 1) if t < K[j + 1][0]); a, b = K[i], K[i + 1]; h = b[0] - a[0]; u = (t - a[0])/h
    if b[2] != 'f': return a[1] + (b[1] - a[1])*FORMA[b[2]](u)
    def tg(j):
        if j == 0 or j == n - 1 or K[j][2] != 'f' or K[j + 1][2] != 'f': return np.zeros_like(K[j][1])
        d0, d1 = (K[j][1] - K[j - 1][1])/(K[j][0] - K[j - 1][0]), (K[j + 1][1] - K[j][1])/(K[j + 1][0] - K[j][0]); return np.where(d0*d1 > 0, 2*d0*d1/(d0 + d1 + np.where(d0 + d1 == 0, 1e-9, 0)), 0.0)
    m0, m1 = tg(i)*h, tg(i + 1)*h; return a[1]*(2*u**3 - 3*u*u + 1) + m0*(u**3 - 2*u*u + u) + b[1]*(3*u*u - 2*u**3) + m1*(u**3 - u*u)
PARES = ('up', 'lo', 'ceno', 'parp', 'feliz', 'comis', 'cach')
def _ancho(k, v):
    v = np.asarray(v, float); return np.array([v, v]) if k in PARES and v.ndim == 0 else (np.array([v, v]) if k in ('ceja', 'ore') and v.ndim == 1 else v)
def parpadeo(t, cuando, d=.085): return max([0.0] + [lim(min((t - c + d)/d, (c + d*1.7 - t)/(d*1.7))*1.35) for c in cuando])
def golpeado(t, golpes):
    """La sacudida de un golpe: llega de una vez y se va apagando. golpes = [(segundo, {parámetro: cuánto}, duración)]"""
    o = {}
    for g in golpes:
        a, d = g[0], g[1]; tp = g[2] if len(g) > 2 else .07
        if t > a: u = (t - a)/tp; f = u*math.exp(1 - u) if u < 12 else 0.0; [o.__setitem__('+' + k, o.get('+' + k, 0) + np.asarray(v, float)*f) for k, v in d.items()]
    return o

def actuar(per, claves, extra=None, fx=None, base_=None, dur=.26, pestañea=(), vive=1.0, golpes=()):
    """Convierte claves en pose(t). per = el módulo del personaje: GUARDIA (postura de siempre), CARAS y objetos.
    extra(t, q) devuelve lo que se suma ('+cab') o reemplaza ('cab'); fx(t, cuerpos) los efectos; golpes, las sacudidas que recibe."""
    B = dict(BASE); B.update(per.GUARDIA); B.update(base_ or {}); C = {}; objs = OBJ + tuple(per.OBJETOS); CA = per.CARAS
    if 'c' in B: B.update(CA[B.pop('c')])
    NUM = [k for k in B if k not in objs and k != 'estelas']
    for c in claves:
        t, d = c[0], dict(c[1]); f = c[2] if len(c) > 2 and c[2] else 'f'; w = c[3] if len(c) > 3 else dur
        if 'c' in d: d = dict(CA[d.pop('c')], **d)
        for k, v in d.items():
            assert k in B, k
            C.setdefault(k, []).append((t, v if k in objs or k == 'estelas' else _ancho(k, v), f if k not in objs else ('s' if f == 'f' else f), w))
    for k, L in C.items():
        L.sort(key=lambda q: q[0]); R = []; s0 = 's' if k in objs else 'f'
        if L[0][0] > 0: R.append((0.0, B[k] if k in objs or k == 'estelas' else _ancho(k, B[k]), s0))
        for t, v, f, w in L:
            if R and w is not None and t - w > R[-1][0] + 1e-6: R.append((t - w, R[-1][1], s0))
            if R and t <= R[-1][0] + 1e-6: t = R[-1][0] + 1e-4 if len(R) > 1 or t > 0 else t
            R.append((t, v, f))
        C[k] = R
    ev = lambda k, t: _fluido(C[k], max(0.0, t)) if k in C else _ancho(k, B[k])
    def pose(t):
        q = {}
        for k in NUM: q[k] = ev(k, t - RETRASO.get(k, 0.0))
        q['tw'] = np.array([float(ev('tw', t - r)) for r in (0, .014, .030)])
        for k in objs:
            if k in C: a, b, u = _tramo(C[k], t); q[k] = [(1.0, a)] if u <= 0 or a is b else ([(1.0, b)] if u >= 1 else [(1 - u, a), (u, b)]); q[k] = None if all(v is None for _, v in q[k]) else q[k]
            else: q[k] = None if B[k] is None else [(1.0, B[k])]
        if vive: a = TAU*t/1.8; q['aire'] = q['aire'] + .5*vive*math.sin(a); q['pec'] = q['pec'] + np.array([.9*math.sin(a - .3), 0, 0])*vive; q['cab'] = q['cab'] + np.array([-.7*math.sin(a - .6), .6*math.sin(TAU*t/2.9), 0])*vive
        if pestañea: q['parp'] = np.maximum(q['parp'], parpadeo(t, pestañea))
        for D in ((golpeado(t, golpes) if golpes else {}), (extra(t, q) if extra else None) or {}):
            for k, v in D.items():
                if k[0] == '+': q[k[1:]] = q[k[1:]] + (np.ones(3)*float(v) if k == '+tw' else _ancho(k[1:], v))
                elif k == 'tw': q['tw'] = np.ones(3)*float(v)
                else: q[k] = v if k in objs or k == 'estelas' else _ancho(k, v)
        q['estelas'] = q.get('estelas') if 'estelas' in q else (_tramo(C['estelas'], t)[0] if 'estelas' in C else ()); q['fx'] = (lambda C_, t=t: fx(t, C_)) if fx else None; return q
    return pose


# ------------------------------------------------------------------------------ hornear
class Clip:
    """nombre, segundos, pose del protagonista y [(pose, (x, z, giro))...] de los rivales."""
    def __init__(s, nombre, T, pose, rivales=()): s.nombre, s.T, s.pose, s.rivales = nombre, T, pose, list(rivales)

def simular(m, mr, clip, fps=30, sub=3):
    """Resuelve el clip entero con sus resortes (los bucles dan varias vueltas para calzar): una lista de cuadros por cuerpo."""
    C = [Cuerpo(m)] + [Cuerpo(mr, G) for _, G in clip.rivales]; PP = [clip.pose] + [p for p, _ in clip.rivales]
    for c in C[1:]: c.otro = C[0]
    C[0].otro = C[1] if len(C) > 1 else None
    if len(C) > 1: C[0].otros = C[1:]
    R = [Resortes(c) for c in C]; T = clip.T; N = max(2, int(round(T*fps))); dt = T/N/sub; bucle = clip.nombre.endswith('_loop'); H = {}; reloj = [0.0]; out = [[] for _ in C]
    def un(t, guarda):
        Q = [p(t) for p in PP]; resolver(C, Q, t)
        for c, r, q in zip(C, R, Q):
            r.paso(dt, float(q['viento']), t); c.salto = {n: e[2] for n, e in r.y.items()}
            if getattr(c.m, 'final', None): c.m.final(c, q, t)          # lo que va montado en algo que cuelga (los aros en la cola)
        for e in Q[0]['estelas']: k = e['k']; f = lambda b: C[b[2] if len(b) > 2 else 0].espacio(b[0])[1](b[1]); H.setdefault(k, []).append((reloj[0], f(e['a']), f(e['b']))); H[k] = H[k][-90:]
        reloj[0] += dt
        if guarda: [o.append(_salida(c, q, t, H if c is C[0] else {}, reloj[0] - dt, C)) for o, c, q in zip(out, C, Q)]
    if bucle:
        v = max(2, int(math.ceil(2.4/T)) + 1)
        for j in range(v):
            for i in range(N*sub): un(((i + 1)/(N*sub)*T) % T, j == v - 1 and (i + 1) % sub == 0)
        out = [[o[-1]] + o[:-1] + [o[-1]] for o in out]
    else:
        for i in range(int(.8/dt)): un(0.0, False)
        un(0.0, True)
        for i in range(N*sub): un((i + 1)/(N*sub)*T, (i + 1) % sub == 0)
    for o, c in zip(out, C): _sin_viajes(o, c.fx + [n for n in c.objs.values()], bucle)
    return N/fps, out

def _salida(c, q, t, H, reloj, C):
    P, W, pos, S = c.P, c.W, c.pos, c.S; o = {}; k = float(q['aplasta']); r = c.Gp + c.Gr @ np.asarray(q['raiz'], float); ce = V(r[0], max(0.0, float(q['raiz'][1])), r[2]); an = min(k**-.5, getattr(c.m, 'ancho_max', 9.0)); sq = np.array([an, k, an]) if abs(k - 1) > 1e-3 else None
    for n, (pa, up) in c.m.salta.items():                       # lo que rebota
        y = c.salto.get(n, 0.0)
        if abs(y) > 1e-5 and q.get(c.m.dueno.get(n)) is None: d = c.W[pa] @ up*y; [pos.__setitem__(h, pos[h] + d) for h in c.m.familia[n]]
    o[c.raiz] = dict(t=ce, s=sq) if sq is not None else dict(t=ce)
    for n in c.simples:
        if n == c.raiz: continue
        pa = c.pad[n]
        if pa == c.raiz: o[n] = dict(r=W[n], t=pos[n] - ce - P[n])
        else: o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
        if n in S: o[n]['s'] = S[n]
    for n in c.fx + c.fxc: o[n] = dict(s=.002)
    F = dict(q['fx'](C) or {}) if q['fx'] else {}
    if H:
        for e in q['estelas']: F.update(_estela(e, H.get(e['k'], []), reloj))
    for n, v in F.items():
        if n in c.fxc: o[n] = dict(s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)), r=mat(v.get('g', (0, 0, 0))), t=np.asarray(v.get('d', (0, 0, 0)), float)); continue
        if n not in P: continue
        R = mat(v.get('g', (0, 0, 0))); p = np.asarray(v.get('p', P[n]), float)
        if v.get('en'): Re, f = c.espacio(v['en']); p = f(p); R = Re @ R if v.get('gira', True) else R
        q_ = p - ce; q_ = q_/sq if sq is not None else q_; o[n] = dict(t=q_ - P[n], r=R, s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
    return o

def _estela(e, h, reloj):
    """Cinta de luz entre dos puntos: por donde pasó el puño o la bota hace un instante."""
    k, dura, f = e['k'], e.get('dura', .16), e.get('f', 1.0); o = {}
    if f <= .01 or len(h) < 3: return o
    T = np.array([x[0] for x in h]); A = np.array([x[1] for x in h]); B = np.array([x[2] for x in h]); n = 12; ts = [reloj - dura*i/n for i in range(n + 1)]; I = lambda M, t: np.array([np.interp(t, T, M[:, j]) for j in range(3)])
    for i in range(n):
        if ts[i + 1] < T[0]: break
        a0, a1, b0, b1 = I(A, ts[i]), I(A, ts[i + 1]), I(B, ts[i]), I(B, ts[i + 1]); w = (1 - (i + .5)/n)**.8*f; ca, cb = (a0 + b0)/2, (a1 + b1)/2; z = cb - ca; L = float(np.linalg.norm(z))
        if L < .004 or L > .9: continue
        x = ((a0 - b0) + (a1 - b1))/2*w; zu = z/L; x = x - zu*(x @ zu); an = float(np.linalg.norm(x))
        if an < .004: continue
        xu = x/an; o[f'FxCinta{k}_{i}'] = dict(p=ca, g=np.column_stack([xu, np.cross(zu, xu), zu]), s=(an, .05, L*1.12))
    return o

def _sin_viajes(out, piezas, bucle):
    """Lo que está escondido espera donde va a aparecer; así no cruza la pantalla entre un cuadro y otro."""
    N = len(out) - (1 if bucle else 0); ve = lambda o: float(np.max(o.get('s', 1.0))) > .004
    for n in piezas:
        F = [dict(out[i][n]) for i in range(N)]; vis = [ve(o) for o in F]
        if not any(vis) or all(vis): continue
        G = [dict(o) for o in F]
        for i in range(N):
            if vis[i]: continue
            c = None
            for q in range(1, N):
                j, k = i + q, i - q
                if (bucle or j < N) and vis[j % N]: c = j % N; break
                if (bucle or k >= 0) and vis[k % N]: c = k % N; break
            if c is not None: G[i]['t'], G[i]['r'] = F[c].get('t', np.zeros(3)), F[c].get('r', I3)
        for i in range(N): out[i][n] = G[i]
    if bucle: out[-1] = out[0]

def hornear(m, mr, clips, procesos=4):
    """Los simula en paralelo y los deja en los dos modelos (los rivales extra van como Clip__2, Clip__3)."""
    import multiprocessing as mp
    global _M; _M = m, mr, clips
    if procesos > 1 and len(clips) > 1:
        with mp.get_context('fork').Pool(procesos) as p: R = dict(p.imap_unordered(_uno, sorted(range(len(clips)), key=lambda i: -clips[i].T*(1 + len(clips[i].rivales)))))
    else: R = dict(_uno(i) for i in range(len(clips)))
    for i, c in enumerate(clips):
        Tr, out = R[i]
        for j, o in enumerate(out): k = len(o) - 1; f = lambda t, o=o, k=k, Tr=Tr: o[min(k, int(round(t/Tr*k)))]; (m if j == 0 else mr).clip(c.nombre + (f'__{j}' if j > 1 else ''), Tr, f)
def _uno(i): m, mr, C = _M; return i, simular(m, mr, C[i])
