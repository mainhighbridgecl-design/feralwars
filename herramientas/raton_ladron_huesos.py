"""Esqueleto e inercia del Ratón Ladrón (105): convierte posturas en giros por pieza.

Una postura es un dict plano de números y vectores (ver BASE). Los clips la dan en función del tiempo, casi siempre con claves()
(poses dibujadas en ciertos segundos, unidas con curvas suaves y con cada parte del cuerpo un poco atrasada respecto de la otra).

  Esqueleto.resolver  pies plantados y manos puestas donde se pide (cinemática inversa con huesos de largo fijo); la cabeza mira en
                      absoluto (no se la lleva el cuerpo) y las cejas, los párpados y las pupilas hacen los gestos.
  Inercia             lo que no se mueve por músculo: saco, botín, orejas, cintas, cola, y péndulos de verdad para el farol, el
                      cascabel y el aro.

Marcos de una mano, pesos (T torso, C cabeza, R suelo): el punto p está en medidas de la pose de reposo, así que da lo mismo cuál se
use cuando está quieto; cambia a quién sigue la mano.
"""
import math
import numpy as np
from prismas import *

TAU = 2*math.pi; I3 = np.eye(3); Y1 = np.array([0, 1.0, 0])
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))
def campana(t, c, a): return max(0.0, 1 - abs(t - c)/a)**1.5 if abs(t - c) < a else 0.0
def ps(t, a, b): return suave((t - a)/(b - a)) if b > a else float(t >= a)
def tramo(t, a, b, sube=.12, baja=.12): return ps(t, a, a + sube)*(1 - ps(t, b - baja, b))

def cuat_mat(q):
    x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
def mezcla_giro(A, B, f):
    if f <= 0: return A
    if f >= 1: return B
    a, b = cuat(A), cuat(B); d = float(np.dot(a, b))
    if d < 0: b, d = -b, -d
    if d > .9995: q = a + (b - a)*f; return cuat_mat(q/np.linalg.norm(q))
    th = math.acos(d); return cuat_mat((math.sin((1 - f)*th)*a + math.sin(f*th)*b)/math.sin(th))
def lleva(a, b):
    """Giro más corto que lleva la dirección a hasta b."""
    a0, a1, a2 = np.asarray(a, float).tolist(); b0, b1, b2 = np.asarray(b, float).tolist(); m = max(1e-12, math.sqrt((a0*a0 + a1*a1 + a2*a2)*(b0*b0 + b1*b1 + b2*b2))); c = (a0*b0 + a1*b1 + a2*b2)/m
    if c < -.9999: return eje_giro(marco(np.array((a0, a1, a2)))[0], math.pi)
    x, y, z = (a1*b2 - a2*b1)/m, (a2*b0 - a0*b2)/m, (a0*b1 - a1*b0)/m; k = 1/(1 + c); return np.array(((c + k*x*x, k*x*y - z, k*x*z + y), (k*x*y + z, c + k*y*y, k*y*z - x), (k*x*z - y, k*y*z + x, c + k*z*z)))
def lleva_n(A, B):
    """Lo mismo para muchas direcciones a la vez: (n, 3) y (n, 3) -> (n, 3, 3)."""
    m = np.maximum(1e-12, np.sqrt((A*A).sum(1)*(B*B).sum(1))); c = (A*B).sum(1)/m; x, y, z = (np.cross(A, B)/m[:, None]).T; mal = c < -.9999; k = 1/(1 + np.where(mal, 0, c)); R = np.empty((len(A), 3, 3))
    R[:, 0, 0], R[:, 0, 1], R[:, 0, 2] = c + k*x*x, k*x*y - z, k*x*z + y; R[:, 1, 0], R[:, 1, 1], R[:, 1, 2] = k*x*y + z, c + k*y*y, k*y*z - x; R[:, 2, 0], R[:, 2, 1], R[:, 2, 2] = k*x*z - y, k*y*z + x, c + k*z*z
    for i in np.nonzero(mal)[0]: R[i] = lleva(A[i], B[i])
    return R
def M_(d, n):
    d0, d1, d2 = np.asarray(d, float).tolist(); m = math.sqrt(d0*d0 + d1*d1 + d2*d2); m = m if m > 1e-9 else 1.0; d0, d1, d2 = d0/m, d1/m, d2/m; n0, n1, n2 = np.asarray(n, float).tolist(); q = n0*d0 + n1*d1 + n2*d2; n0, n1, n2 = n0 - d0*q, n1 - d1*q, n2 - d2*q; m = math.sqrt(n0*n0 + n1*n1 + n2*n2); m = m if m > 1e-9 else 1.0; n0, n1, n2 = n0/m, n1/m, n2/m
    return np.array(((d0, n0, d1*n2 - d2*n1), (d1, n1, d2*n0 - d0*n2), (d2, n2, d0*n1 - d1*n0)))


# ------------------------------------------------------------------------------ posturas
def pie(x=0.0, y=0.0, z=0.0, talon=0.0, giro_=0.0, inclina=0.0, dedos=0.0, suelto=0.0):
    """x, y, z: cuánto se corre el pie; talon: grados que levanta el talón con los dedos en el suelo; inclina: giro libre en el aire
    (positivo = punta abajo); suelto: 1 = no busca el suelo, sigue a la cadera."""
    return (x, y, z, talon, giro_, inclina, dedos, suelto)
def mano(p, a, d, cierra=.35, w='T', polo=(.55, -.60, -.50), pulgar=None):
    """p: dónde va la muñeca; a: hacia dónde apunta el pulgar (la hoja, en la mano de la daga); d: hacia dónde van los dedos."""
    W = {'T': (1, 0, 0), 'C': (0, 1, 0), 'R': (0, 0, 1)}[w] if isinstance(w, str) else w; return (*p, *a, *d, cierra, *W, *polo, cierra if pulgar is None else pulgar)
def espejo(m):
    m = list(m)
    for i in (0, 3, 6): m[i] = -m[i]
    return tuple(m)

GUARDIA = mano((.440, .745, .270), (.08, .84, .56), (-.42, -.42, .78), 1.0, polo=(.75, -.55, -.45))
GARRITA = mano((-.300, .845, .310), (.62, .42, .40), (.28, -.72, .62), .42)
BASE = dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, -.045, -.010), giro=(5, 0, 0), torso=(13, 0, 0), cabeza=(3, 0, 0), suelta=0.0, boca=0.0, nariz=0.0, olfatea=0.0, bigotes=0.0, orejaD=(0, 0, 0), orejaI=(0, 0, 0),
            mirada=(0, 0), parpadoD=.27, parpadoI=.27, cenoD=0.0, cenoI=0.0, cejaD=0.0, cejaI=0.0, ojo=1.0, respira=.3, pieD=pie(.015, 0, .070, 0, 14), pieI=pie(-.020, 0, -.055, 0, -18), manoD=GUARDIA, manoI=GARRITA, daga=0.0, funda=0.0, tam=1.0,
            hombroD=(0, 0), hombroI=(0, 0), cola=(0, 0, 5.0, 0.0), forma=(1, 0, 0, 0, 0), cola_fuerza=1.0, saco=(0, 0, 0), saco_e=1.0, saco_v=0.0, viento=0.0, luz=1.0, vuela=0.0, equis=0.0, feliz=0.0)
BASE = {k: np.atleast_1d(np.array(v, float)) for k, v in BASE.items()}

def con(b=None, **k):
    p = {a: v.copy() for a, v in (BASE if b is None else b).items()}
    for a, v in k.items():
        assert a in p, a; v = np.atleast_1d(np.array(v, float)); v = np.pad(v, (0, len(p[a]) - len(v))) if a == 'forma' else v; assert v.shape == p[a].shape, (a, v.shape, p[a].shape); p[a] = v
    return p
def mas(p, **k):
    """Suma en el lugar (respirar, temblar, mirar) sobre una postura."""
    for a, v in k.items(): p[a] = p[a] + np.array(v, float)
    return p

ATRASO = dict(cadera=-.030, giro=-.025, torso=0.0, cabeza=.030, manoD=.022, manoI=.034, hombroD=.0, hombroI=.0, cola=.05, orejaD=.03, orejaI=.045, parpadoD=.0, parpadoI=.0)
ALZAN = ('pieD', 'pieI')
def pendientes(ts, Y_):
    """Pendientes de una curva que no se pasa de largo (PCHIP), con entrada y salida suaves."""
    n = len(ts); h = np.diff(ts)[:, None]; dl = np.diff(Y_, axis=0)/h; m = np.zeros_like(Y_)
    for i in range(1, n - 1): s = dl[i - 1]*dl[i] > 0; w1, w2 = 2*h[i] + h[i - 1], h[i] + 2*h[i - 1]; m[i] = np.where(s, (w1 + w2)/(w1/np.where(s, dl[i - 1], 1) + w2/np.where(s, dl[i], 1)), 0)
    return m

def claves(K, atraso=None, suma=None, ritmo=1.0):
    """Une poses [(segundo, pose)] con curvas que no se pasan de largo, cada parte con su atraso. Las manos se interpolan como giros
    (no como direcciones sueltas), así dar vuelta la daga no pega un salto a mitad de camino."""
    at = dict(ATRASO)
    if atraso: at.update(atraso)
    ts = np.array([k[0] for k in K], float); C = {}; GI = {}; n = len(ts)
    for a in BASE:
        Y_ = np.array([k[1][a] for k in K]); C[a] = (Y_, None if n == 1 or np.abs(Y_ - Y_[0]).max() < 1e-12 else pendientes(ts, Y_))
    for a in ('manoD', 'manoI'):
        if C[a][1] is None: continue
        Q = []
        for v in C[a][0]:
            q = cuat(M_(v[3:6], cruz(v[6:9], v[3:6])))
            Q.append(-q if Q and np.dot(q, Q[-1]) < 0 else q)
        GI[a] = (np.array(Q), pendientes(ts, np.array(Q)))
    T0, T1 = ts[0], ts[-1]; saltos = {}
    for a in ALZAN:                                               # cambiar de lugar un pie es dar un paso, no arrastrarlo
        q = [k[1][a] for k in K]; L = []
        for u, v in zip(q[:-1], q[1:]): d = math.hypot(v[0] - u[0], v[2] - u[2]); L.append(min(.11, .34*d) if d > .03 and max(u[1], v[1]) < .02 and max(u[7], v[7]) < .5 else 0.0)
        saltos[a] = L
    def f(t):
        p = {}; bo = min(1, max(0, (t - T0)/.12))*min(1, max(0, (T1 - t)/.12))
        for a, (Y_, m) in C.items():
            if m is None: p[a] = Y_[0].copy(); continue
            x = min(T1, max(T0, t - at.get(a, 0.0)*ritmo*bo)); i = min(n - 2, int(np.searchsorted(ts, x, 'right')) - 1); h = ts[i + 1] - ts[i]; s = (x - ts[i])/h; s2, s3 = s*s, s*s*s
            c = lambda A, M: (2*s3 - 3*s2 + 1)*A[i] + (s3 - 2*s2 + s)*h*M[i] + (3*s2 - 2*s3)*A[i + 1] + (s3 - s2)*h*M[i + 1]
            p[a] = c(Y_, m)
            if a in GI: q = c(*GI[a]); R = cuat_mat(q/np.linalg.norm(q)); p[a][3:6], p[a][6:9] = R[:, 0], R[:, 2]
            if a in ALZAN and saltos[a][i] > 0: p[a][1] += saltos[a][i]*math.sin(math.pi*s)
        if suma: suma(p, t)
        return p
    return f


# ------------------------------------------------------------------------------ esqueleto
class Esqueleto:
    def __init__(s, m, R):
        """R: el módulo raton_ladron (ejes de las manos y de los ojos, línea de la cola)."""
        s.m, s.R = m, R; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; P = s.P; s.br, s.pi, s.ma = {}, {}, {}
        for l, sg in (('D', 1), ('I', -1)):
            for dic, nn in ((s.br, ('Brazo', 'Antebrazo', 'Mano')), (s.pi, ('Muslo', 'Canilla', 'Pie'))):
                H, C, W = (P[n + l] for n in nn); u = uni(W - H); q = uni((C - H) - u*np.dot(C - H, u)); N = cruz(u, q); dic[l] = dict(a=float(np.linalg.norm(C - H)), b=float(np.linalg.norm(W - C)), A=M_(C - H, N), B=M_(W - C, N))
            d, n, t = R.EJES_MANO[l]; a = uni(t*.86 + d*.52) if l == 'D' else t; s.ma[l] = dict(M=M_(a, cruz(d, a)), n=n, d=d, s=t, sg=sg)
        s.L = [float(np.linalg.norm(b - a)) for a, b in zip(R.COLA[:-1], R.COLA[1:])]; s.dir0 = np.array([uni(b - a) for a, b in zip(R.COLA[:-1], R.COLA[1:])])
        s.fijas = {n for n in m.orden if m.piezas[n]['escala'] > .5 or n.startswith(('Equis', 'Feliz'))}; s.fun = None; s.formas = np.array([s.dir0] + [s._forma(f) for f in R.FORMAS_COLA])

    def guardar_funda(s, p):
        """Dónde queda la daga guardada: justo donde la deja la mano en la postura p."""
        o, W, pos = s.resolver(p); s.fun = (W['Cadera'].T @ W['Daga'], W['Cadera'].T @ (pos['Daga'] - pos['Cadera']))

    def _forma(s, pts):
        """Direcciones de cada tramo de la cola siguiendo otra línea, con los mismos largos."""
        P = [np.asarray(p, float) for p in pts]; L = [0]
        for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
        k = sum(s.L)/L[-1]; cl = [(l*k, p*k) for l, p in zip(L, P)]; ac = np.concatenate([[0], np.cumsum(s.L)]); q = [curva(cl, a) for a in ac]; return np.array([uni(b - a) for a, b in zip(q[:-1], q[1:])])

    @staticmethod
    def _dos(S, T, a, b, polo):
        """Dos huesos de S a T; devuelve codo, punta y la normal del plano."""
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); D = min(D, (a + b)*.9975); D = max(D, abs(a - b) + .03)
        x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = uni(polo - u*np.dot(polo, u)); return S + u*x + q*h, S + u*D, cruz(u, q)

    def resolver(s, p):
        P, pad, o = s.P, s.padre, {}; W, pos = {None: I3}, {None: np.zeros(3)}
        def poner(n, R=I3, dt=None, e=None):
            pa = pad[n]; d = P[n] - (P[pa] if pa else 0); q = {'r': R}
            if dt is not None: dt = np.asarray(dt, float); q['t'] = dt; d = d + dt
            if e is not None: q['s'] = e
            o[n] = q; W[n] = W[pa] @ R; pos[n] = pos[pa] + W[pa] @ d
        f = lambda k: float(p[k][0])
        Rr = giro(*p['raiz_g']); ce = np.array([0, .80, 0]); poner('Raton_Ladron', Rr, p['raiz'] + ce - Rr @ ce);          # gira alrededor de la panza, no de los pies
        R0, r0 = W['Raton_Ladron'], pos['Raton_Ladron']
        poner('Cadera', giro(*p['giro']), p['cadera'], f('tam')); poner('Torso', giro(*p['torso'])); b = f('respira'); poner('Pecho', e=(1 + .030*b, 1 + .012*b, 1 + .042*b))
        # ---- cabeza: mira en absoluto; el cuello pone la mitad
        Rt = W['Torso']; Rh = mezcla_giro(R0 @ giro(*p['cabeza']), Rt @ giro(*p['cabeza']), f('suelta')); Rc = mezcla_giro(Rt, Rh, .45); poner('Cuello', Rt.T @ Rc); poner('Cabeza', Rc.T @ Rh)
        poner('Mandibula', giro(x=f('boca'))); ol = f('olfatea'); fa = f('vuela'); poner('Nariz', giro(x=f('nariz') - 9*ol*math.sin(TAU*fa*2)), (0, .010*ol*math.sin(TAU*fa*2), .004*ol*math.sin(TAU*fa*2 + .8)))
        for l, sg in (('D', 1), ('I', -1)):
            poner('Bigote' + l, giro(y=-sg*(f('bigotes') + 7*ol*math.sin(TAU*fa*2 + .6)), z=sg*3*ol*math.sin(TAU*fa*2 + 1.4))); a, ab, gi = p['oreja' + l]; poner('Oreja' + l, giro(x=a, y=sg*gi, z=-sg*ab))
            c, n, la, up, _ = s.R.EJE_OJO[l]; e = np.ones(3)*f('ojo'); poner('Ojo' + l, e=e); mi = p['mirada']; poner('Pupila' + l, ry(math.radians(mi[0])) @ rx(-math.radians(mi[1])), e=e)
            if f('feliz') > .5: p = {**p, 'parpado' + l: np.array([1.0]), 'ceno' + l: np.array([-3.0])}
            poner('Parpado' + l, eje_giro(n, math.radians(sg*f('ceno' + l))) @ eje_giro(la, math.radians(64*f('parpado' + l))), e=e); poner('Ceja' + l, eje_giro(n, math.radians(sg*f('ceno' + l)*.9)), up*f('ceja' + l) - up*.022*f('parpado' + l) + n*.012*max(0, f('ojo') - 1)*5)
        poner('Aro'); poner('Nudo')
        for l in 'DI':
            for i in range(3): poner(f'Cinta{l}{i}')
        # ---- brazos
        ej = {'T': (W['Torso'], pos['Torso'], P['Torso']), 'C': (W['Cabeza'], pos['Cabeza'], P['Cabeza']), 'R': (R0, r0, np.zeros(3))}
        for l, sg in (('D', 1), ('I', -1)):
            q = p['mano' + l]; w = q[10:13]; T_ = np.zeros(3); R_, ac = None, 0.0
            for k, wk in zip('TCR', w):
                if wk < 1e-4: continue
                Rk, xk, pk = ej[k]; T_ += wk*(xk + Rk @ (q[:3] + s.R.ALZA*Y1 - pk)); ac += wk; R_ = Rk if R_ is None else mezcla_giro(R_, Rk, wk/ac)
            T_ /= ac; B, m_ = s.br[l], s.ma[l]
            # la clavícula acompaña a la mano
            n = 'Hombro' + l; h0 = pos['Torso'] + W['Torso'] @ (P['Brazo' + l] - P['Torso']); v = W['Torso'].T @ (T_ - h0); re = (B['a'] + B['b']); su, ad = p['hombro' + l]
            poner(n, giro(y=-sg*np.clip(v[2]/re*16 + ad, -30, 34), z=sg*np.clip((v[1]/re + .35)*17 + su, -14, 34)), (0, max(0, v[1])*.10, 0)); S = pos[n] + W[n] @ (P['Brazo' + l] - P[n])
            polo = W['Torso'] @ (q[13:16]*V(sg, 1, 1)); E, F, N = s._dos(S, T_, B['a'], B['b'], polo); RA = M_(E - S, N) @ B['A'].T; RB = M_(F - E, N) @ B['B'].T
            poner('Brazo' + l, W[n].T @ RA); poner('Antebrazo' + l, RA.T @ RB); a, d = R_ @ uni(q[3:6]), R_ @ uni(q[6:9]); RM = M_(a, cruz(d, a)) @ m_['M'].T; poner('Mano' + l, RB.T @ RM)
            c, pu = float(q[9]), float(q[16]); ax = -sg*m_['s']; poner('Dedos' + l, eje_giro(ax, math.radians(82*c - 6))); poner('Puntas' + l, eje_giro(ax, math.radians(92*c - 4))); poner('Pulgar' + l, eje_giro(m_['d'], math.radians(sg*(46*pu - 6))) @ eje_giro(ax, math.radians(26*pu)))
        poner('Daga', eje_giro(s.ma['D']['n'], math.radians(f('daga'))))
        if f('funda') > 0 and s.fun:                              # guardada en el cinturón: ya no la lleva la mano sino la cadera
            k = f('funda'); R1, x1 = W['Cadera'] @ s.fun[0], pos['Cadera'] + W['Cadera'] @ s.fun[1]; W['Daga'] = mezcla_giro(W['Daga'], R1, k); pos['Daga'] = mz(pos['Daga'], x1, k)
            o['Daga'] = dict(r=W['ManoD'].T @ W['Daga'], t=W['ManoD'].T @ (pos['Daga'] - pos['ManoD']) - (P['Daga'] - P['ManoD']))
        # ---- piernas
        for l, sg in (('D', 1), ('I', -1)):
            x, y, z, ta, gi, inc, de, su = p['pie' + l]; B = s.pi[l]; K0 = P['Pie' + l]; Ry = ry(math.radians(gi)); bo = np.array([0, -.100, .132]); b_ = Ry @ bo; Rf = Ry @ rx(math.radians(ta)); T_ = r0 + R0 @ (K0 + np.array([x, y, z]) + b_ - Rf @ bo); RP = R0 @ Rf @ rx(math.radians(inc))
            S = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera'])
            if su > 0: T2 = pos['Cadera'] + W['Cadera'] @ (K0 + np.array([x, y, z]) - P['Cadera']); T_ = mz(T_, T2, su); RP = mezcla_giro(RP, W['Cadera'] @ Ry @ rx(math.radians(inc)), su)
            polo = mezcla_giro(R0, W['Cadera'], .6) @ np.array([sg*(.30 + .012*gi*sg), .10, 1.0]); E, F, N = s._dos(S, T_, B['a'], B['b'], polo); RA = M_(E - S, N) @ B['A'].T; RB = M_(F - E, N) @ B['B'].T
            poner('Muslo' + l, W['Cadera'].T @ RA); poner('Canilla' + l, RA.T @ RB); poner('Pie' + l, RB.T @ RP); poner('Garra' + l, rx(math.radians(-ta*.92 + de)))
        # ---- cola: forma pedida, onda que corre hacia la punta
        w = p['forma']/max(1e-6, p['forma'].sum()); D = np.einsum('k,kij->ij', w, s.formas); up, la, on, fa = p['cola']; Rc = W['Cadera']; ant = Rc
        for i in range(13):
            k = i/12; d = uni(D[i]); Ri = ry(math.radians(la*(.3 + 1.0*k) + on*(.35 + .9*k)*math.sin(TAU*(fa - k*.72)))) @ eje_giro(uni(cruz(d, V(0, 1, 0)) + 1e-9), math.radians(up*(.3 + .8*k) + on*.45*math.sin(TAU*(fa*1 - k*.55 + .2)))) @ lleva(s.dir0[i], d)
            Wn = Rc @ Ri; poner(f'Cola{i}', ant.T @ Wn); ant = Wn
        poner('Farol'); poner('Luciernaga', e=max(.05, f('luz')))
        for l, sg in (('D', 1), ('I', -1)): poner('AlaLuz' + l, giro(y=-sg*42*math.sin(TAU*fa*4)*min(1, f('luz')), z=sg*10*math.sin(TAU*fa*4 + .7)))
        # ---- saco
        e = f('saco_e'); poner('Saco', giro(*p['saco'])); poner('SacoFondo', e=(1 + (1 - e)*.6, e, 1 + (1 - e)*.6)); poner('SacoBoca', dt=(0, (e - 1)*.10, 0))
        for n in ('Trampa', *s.R.BOTIN): poner(n)
        poner('Cascabel')
        if 'EquisD' in P:
            for l in 'DI': poner('Equis' + l, e=max(.002, f('equis'))); poner('Feliz' + l, e=max(.002, f('feliz')))
        return o, W, pos


# ------------------------------------------------------------------------------ inercia
G_ = 24.5                                                          # gravedad en medidas del modelo (0,4 de escala)
class Inercia:
    DT = 1/240
    def __init__(s, e):
        s.e = e; P, m = e.P, e.m
        def punta(n):
            V_ = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(V_, axis=1); return V_[d > np.percentile(d, 70)].mean(0)
        #      pieza, vector, hz, amortigua, tope, aire, peso, radio   (hz 0 = péndulo)
        N1_ = [('Saco', V(-.12, -.42, -.42), 2.3, .30, 17, .5, .10, .30), ('OrejaD', punta('OrejaD'), 5.6, .26, 34, 2.4, .10, .02), ('OrejaI', punta('OrejaI'), 5.1, .26, 34, 2.4, .10, .02), ('Nudo', V(0, -.02, -.12), 7.0, .4, 14, 1.0, .1, .02),
               ('BigoteD', V(.42, 0, .06), 8.0, .22, 20, 1.5, .10, .01), ('BigoteI', V(-.42, 0, .06), 8.4, .22, 20, 1.5, .10, .01), ('Cascabel', V(0, -.10, .02), 0, 2.2, 38, .4, 1.0, .10)]
        N2_ = [('SacoFondo', V(-.02, -.30, -.30), 3.2, .22, 13, .3, .15, .30), ('SacoBoca', V(-.08, .30, 0), 4.6, .30, 12, .3, .05, .02), ('Trampa', punta('Trampa'), 3.4, .24, 9, .4, .2, .05), ('Aro', V(.03, -.09, .01), 0, 2.4, 70, .4, 1.0, .03),
               ('CintaD0', punta('CintaD0'), 2.6, .30, 62, 5.5, .30, .03), ('CintaI0', punta('CintaI0'), 2.4, .30, 62, 5.5, .34, .03)]
        N3_ = [(n, punta(n), hz, .16, 13, .3, .05, .03) for n, hz in zip(e.R.BOTIN, (4.6, 5.6, 6.4, 5.2, 5.0))] + [('CintaD1', punta('CintaD1'), 2.3, .26, 50, 7.0, .42, .03), ('CintaI1', punta('CintaI1'), 2.2, .26, 50, 7.0, .46, .03)]
        N4_ = [('CintaD2', punta('CintaD2'), 2.2, .24, 50, 8.0, .5, .03), ('CintaI2', punta('CintaI2'), 2.1, .24, 50, 8.0, .5, .03)]
        s.sueltas = [q[0] for L in (N1_, N2_, N3_, N4_) for q in L] + ['Farol'] + [f'Cola{i}' for i in range(13)]; s.niv = [s._grupo(x) for x in (N1_, N2_, N3_, N4_)]; s.fa = s._grupo([('Farol', V(0, -.23, 0), 0, 1.6, 179, .8, 1.0, .19)]); s.reinicia()

    @staticmethod
    def _grupo(L):
        n, v, hz, ze, lim, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); pe = np.array(hz, float) == 0; ze = np.array(ze, float)
        return dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=np.where(pe, ze, 2*ze*om), pe=pe, lim=np.radians(lim), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float), q=None, u=None, q0=None)
    def reinicia(s):
        for g in (*s.niv, s.fa): g['q'] = None
        s.cq = None; s.libres = {}

    def _paso(s, g, Wp, x, R, viento, dt):
        Wt = np.einsum('nij,njk->nik', Wp, R); d = np.einsum('nij,nj->ni', Wt, g['v']); qt = x + d
        if g['q'] is None: g['q'], g['u'], g['q0'] = qt.copy(), np.zeros_like(qt), qt.copy()
        ut = np.clip((qt - g['q0'])/dt, -40, 40); g['q0'] = qt.copy(); G = np.array([0, -G_, 0]); pe = g['pe'][:, None]; peso = np.where(pe, G, (G - np.einsum('nij,j->ni', Wt, G)))*g['peso'][:, None]
        a = (qt - g['q'])*g['k'][:, None] + (np.where(pe, 0, ut) - g['u'])*g['c'][:, None] + (viento - g['u'])*g['aire'][:, None] + peso
        u = g['u'] + a*dt; q = g['q'] + u*dt; w = q - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]
        dn = d/g['L'][:, None]; wn = w/g['L'][:, None]; co = np.clip((dn*wn).sum(1), -1, 1); ma = np.arccos(co) > g['lim']
        if ma.any():
            ej = wn - dn*co[:, None]; ej /= np.maximum(1e-9, np.linalg.norm(ej, axis=1, keepdims=True)); wl = dn*np.cos(g['lim'])[:, None] + ej*np.sin(g['lim'])[:, None]; w[ma] = (wl*g['L'][:, None])[ma]
        q2 = x + w; b = q2[:, 1] < g['r']
        if b.any(): q2[b, 1] = g['r'][b]; w = q2 - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]; q2 = x + w
        g['u'] = np.clip((q2 - g['q'])/dt, -60, 60); g['u'][b] *= .7; g['q'] = q2; return [lleva(d[i], w[i]) @ Wt[i] for i in range(len(w))]

    def paso(s, p, dt):
        e = s.e; P, pad = e.P, e.padre; o, W, pos = e.resolver(p); vi = W['Raton_Ladron'] @ np.array([0, .10*abs(float(p['viento'][0])), -float(p['viento'][0])]); n_ = max(1, int(round(dt/s.DT))); h = dt/n_
        def piv(n): pa = pad[n]; return pos[pa] + W[pa] @ (P[n] - P[pa] + (np.asarray(o[n]['t'], float) if 't' in o[n] else 0))
        def corre(g):
            Wp = np.array([W[pad[n]] for n in g['n']]); x = np.array([piv(n) for n in g['n']]); R = np.array([o[n]['r'] for n in g['n']])
            for _ in range(n_): Wn = s._paso(g, Wp, x, R, vi, h)
            for n, q, a in zip(g['n'], Wn, x): W[n] = q; pos[n] = a; o[n]['r'] = W[pad[n]].T @ q
        for g in s.niv: corre(g)
        # ---- cola: cada coyuntura busca su lugar, más floja hacia la punta; el largo se conserva y no baja del piso
        fz = float(p['cola_fuerza'][0]); G = np.array([0, -G_, 0]); x0 = piv('Cola0'); Wt, X_, A = [], [x0], W['Cadera']
        for i in range(13): A = A @ o[f'Cola{i}']['r']; Wt.append(A); X_.append(X_[-1] + A @ (e.dir0[i]*e.L[i]))
        if s.cq is None: s.cq = [x.copy() for x in X_[1:]]; s.c0 = [x.copy() for x in X_[1:]]; s.cu = [np.zeros(3)]*13
        ut = [np.clip((X_[i + 1] - s.c0[i])/dt, -30, 30) for i in range(13)]; s.c0 = [x.copy() for x in X_[1:]]
        for _ in range(n_):
            ant = x0; du = uni(Wt[0] @ e.dir0[0])
            for i in range(13):
                L = e.L[i]; om = TAU*(6.4 - .30*i); q, u = s.cq[i], s.cu[i]; u = u + ((X_[i + 1] - q)*om*om*fz + (ut[i] - u)*2*.42*om*math.sqrt(fz) + (vi - u)*(.8 + 3.0*(1 - fz)) + G*(1 - fz)*1.0)*h; q2 = q + u*h
                d = uni(q2 - ant); co = float(np.dot(d, du)); lm = .62 if i else .95
                if co < math.cos(lm): d = du*math.cos(lm) + uni(d - du*co)*math.sin(lm)
                q2 = ant + d*L; r = .060 - .003*i
                if q2[1] < r:
                    y = max(-L*.98, min(L*.98, r - ant[1])); ho = np.array([d[0], 0, d[2]]); hn = np.linalg.norm(ho); q2 = ant + np.array([0, y, 0]) + (ho/hn if hn > 1e-6 else np.array([0, 0, -1.0]))*math.sqrt(L*L - y*y); s.cu[i] = (q2 - q)/h*np.array([.7, 0, .7])
                else: s.cu[i] = (q2 - q)/h
                s.cu[i] = np.clip(s.cu[i], -40, 40); s.cq[i] = q2; du = uni(q2 - ant); ant = q2
        ant = x0
        for i in range(13): n = f'Cola{i}'; Wn = lleva(Wt[i] @ e.dir0[i], s.cq[i] - ant) @ Wt[i]; W[n], pos[n] = Wn, ant; o[n]['r'] = W[pad[n]].T @ Wn; ant = s.cq[i]
        corre(s.fa)
        for n in ('Luciernaga', 'AlaLuzD', 'AlaLuzI'): W[n] = W[pad[n]] @ o[n]['r']; pos[n] = piv(n)
        s.ultimo = (W, pos)
        return o, W, pos


def hornear(m, e, ine, nombre, T, f, fps=30, fx=None, escala=1.0, sigue=False, llega=None):
    """Simula el clip entero (los bucles, varias vueltas para que calcen) y lo deja listo para escribir. fx(t, W, pos) -> {pieza: (punto, giro, escala)}
    en medidas del mundo, para efectos y objetos sueltos."""
    bucle = nombre.endswith('_loop'); k = max(2, int(round(T*fps))); sub = max(1, int(round(120/fps))); dt = T/k/sub; out = []
    if not sigue: ine.reinicia()                                   # sigue: arranca con todo como lo dejó el clip anterior (Muerte -> Derrotado)
    def fin(t, r):
        o, W, pos = r
        if llega and t > T - .34:                                  # lo que cuelga se aquieta justo donde lo espera Idle: así no pega un salto al volver
            k_ = suave((t - T + .34)/.34)
            for n in ine.sueltas: o[n]['r'] = mezcla_giro(o[n]['r'], llega[n]['r'], k_)
        if fx:
            E = {}
            for n, (x, R, s_) in fx(t, W, pos).items():
                pa = e.padre[n]; k = E.get(pa, 1.0); x = np.asarray(x, float); s_ = max(.002, float(s_)); W[n], pos[n], E[n] = R, x, s_
                o[n] = dict(r=W[pa].T @ R, t=W[pa].T @ (x - pos[pa])/k - (e.P[n] - e.P[pa]), s=np.ones(3)*max(.002, s_/k))
        for q in o.values():
            if 't' in q: q['t'] = np.asarray(q['t'], float)*escala
        return o
    if bucle:
        for v in range(int(math.ceil(3.2/T)) + 1):
            out = []
            for i in range(k*sub):
                t = (i + 1)/(k*sub)*T % T; r = ine.paso(f(t), dt)
                if (i + 1) % sub == 0: out.append((t, r))
        out = [fin(*q) for q in out]; out = [out[-1]] + out
    else:
        for i in range(int(1.2/dt)): r = ine.paso(f(0.0), dt)
        out = [fin(0.0, r)]
        for i in range(k*sub):
            t = (i + 1)/(k*sub)*T; r = ine.paso(f(t), dt)
            if (i + 1) % sub == 0: out.append(fin(t, r))
    if fx:                                                        # lo escondido espera quieto donde se va a encender: si no, entra volando desde su reposo
        for n in {n for o in out for n in o if n not in e.fijas}:
            on = [i for i, o in enumerate(out) if n in o]
            for i, o in enumerate(out):
                if n in o: continue
                j = min((q for q in on if q > i), default=on[-1]); o[n] = dict(r=out[j][n]['r'], t=out[j][n]['t'], s=np.ones(3)*.002)
    m.clip(nombre, T, lambda t: out[min(k, int(round(t/T*k)))], fps); return out
