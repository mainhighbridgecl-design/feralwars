"""Esqueleto de los monstruos de dos patas: sale del del Ratón Ladrón (105), sin lo que era solo de él, para usarlo en cada bicho nuevo.

  posturas(BASE, ATRASO)  -> con, mas, claves   escribir posturas y unirlas (ver raton_ladron_huesos.claves)
  Bipedo.resolver(p)      pies plantados, manos donde se pide, cabeza que mira en absoluto, ojos, cejas y boca. Lo propio de cada bicho va en
                          extras(s, p, poner, o, W, pos), que se llama al final con todo el cuerpo ya resuelto.
  Inercia                 lo que no se mueve por músculo: resortes y péndulos por niveles, cadenas (plumas, colas) y paños de tela (pano.py)
  hornear                 simula el clip entero y lo deja listo para escribir; en los bucles funde la última vuelta con la anterior, así la
                          tela y las plumas calzan sin salto

Piezas que espera: Cadera, Torso, Pecho, Cuello, Cabeza, Mandibula, Nariz y, con D/I al final: Bigote, Oreja, Ojo, Pupila, Parpado, Ceja, Equis,
Feliz, Hombro, Brazo, Antebrazo, Mano, Dedos, Puntas, Pulgar, Muslo, Canilla, Pie, Garra. Las que falten se saltan.
"""
import math
import numpy as np
from prismas import *
from raton_ladron_huesos import TAU, I3, Y1, G_, seno, campana, ps, tramo, cuat_mat, mezcla_giro, lleva, lleva_n, M_, pie, mano, espejo, pendientes

CUERPO = dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, 0, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), suelta=0.0, boca=0.0, nariz=0.0, olfatea=0.0, bigoteD=(0, 0, 0), bigoteI=(0, 0, 0), orejaD=(0, 0, 0), orejaI=(0, 0, 0),
              mirada=(0, 0), parpadoD=.3, parpadoI=.3, cenoD=0.0, cenoI=0.0, cejaD=0.0, cejaI=0.0, ojo=1.0, respira=.3, pieD=pie(), pieI=pie(), manoD=mano((.4, .7, .2), (0, 1, 0), (0, 0, 1)), manoI=mano((-.4, .7, .2), (0, 1, 0), (0, 0, 1)), arma=0.0, tam=1.0,
              hombroD=(0, 0), hombroI=(0, 0), viento=0.0, vuela=0.0, equis=0.0, feliz=0.0, vuelta=0.0)

def _polar(P, sg):
    """Lugares de una mano como (vuelta alrededor del cuerpo, distancia, altura). La vuelta se cuenta por su propio lado, así de adelante a atrás pasa por el costado."""
    g = np.arctan2(P[:, 0]*sg, P[:, 2]); g = np.where(g < -2.36, g + 2*math.pi, g); return np.stack([g, np.hypot(P[:, 0], P[:, 2]), P[:, 1]], 1)
def posturas(base, atraso, alzan=('pieD', 'pieI'), arco=()):
    """con(postura, **cambios), mas(postura, **sumas) y claves([(segundo, postura)]) para un juego de números propio. arco: las manos que van de una postura
    a otra dando la vuelta al cuerpo, como un brazo de verdad; en línea recta, de adelante a atrás cruzan por el medio del pecho."""
    B = {k: np.atleast_1d(np.array(v, float)) for k, v in {**CUERPO, **base}.items()}
    def con(b=None, **k):
        p = {a: v.copy() for a, v in (B if b is None else b).items()}
        for a, v in k.items(): assert a in p, a; v = np.atleast_1d(np.array(v, float)); assert v.shape == p[a].shape, (a, v.shape, p[a].shape); p[a] = v
        return p
    def mas(p, **k):
        for a, v in k.items(): p[a] = p[a] + np.array(v, float)
        return p
    def claves(K, atraso_=None, suma=None, ritmo=1.0, **kw):
        at = dict(atraso); at.update(kw.get('atraso', None) or atraso_ or {}); ts = np.array([k[0] for k in K], float); C = {}; GI = {}; n = len(ts)
        for a in B: Y_ = np.array([k[1][a] for k in K]); C[a] = (Y_, None if n == 1 or np.abs(Y_ - Y_[0]).max() < 1e-12 else pendientes(ts, Y_))
        for a in ('manoD', 'manoI'):
            if C[a][1] is None: continue
            Q = []
            for v in C[a][0]: q = cuat(M_(v[3:6], cruz(v[6:9], v[3:6]))); Q.append(-q if Q and np.dot(q, Q[-1]) < 0 else q)
            GI[a] = (np.array(Q), pendientes(ts, np.array(Q)))
        AR = {}
        for a in arco:
            if C[a][1] is not None: Y_ = _polar(C[a][0][:, :3], 1 if a[-1] == 'D' else -1); AR[a] = (Y_, pendientes(ts, Y_))
        T0, T1 = ts[0], ts[-1]; saltos = {}
        for a in alzan:                                           # cambiar de lugar un pie es dar un paso, no arrastrarlo
            q = [k[1][a] for k in K]; L = []
            for u, v in zip(q[:-1], q[1:]): d = math.hypot(v[0] - u[0], v[2] - u[2]); L.append(min(.10, .32*d) if d > .03 and max(u[1], v[1]) < .02 and max(u[7], v[7]) < .5 else 0.0)
            saltos[a] = L
        def f(t):
            p = {}; bo = min(1, max(0, (t - T0)/.12))*min(1, max(0, (T1 - t)/.12))
            for a, (Y_, m) in C.items():
                if m is None: p[a] = Y_[0].copy(); continue
                x = min(T1, max(T0, t - at.get(a, 0.0)*ritmo*bo)); i = min(n - 2, int(np.searchsorted(ts, x, 'right')) - 1); h = ts[i + 1] - ts[i]; s = (x - ts[i])/h; s2, s3 = s*s, s*s*s
                c = lambda A, M: (2*s3 - 3*s2 + 1)*A[i] + (s3 - 2*s2 + s)*h*M[i] + (3*s2 - 2*s3)*A[i + 1] + (s3 - s2)*h*M[i + 1]
                p[a] = c(Y_, m)
                if a in AR: g, d, y = c(*AR[a]); p[a][:3] = (d*math.sin(g)*(1 if a[-1] == 'D' else -1), y, d*math.cos(g))
                if a in GI: q = c(*GI[a]); R = cuat_mat(q/np.linalg.norm(q)); p[a][3:6], p[a][6:9] = R[:, 0], R[:, 2]
                if a in alzan and saltos[a][i] > 0: p[a][1] += saltos[a][i]*math.sin(math.pi*s)
            if suma: suma(p, t)
            return p
        return f
    return con, mas, claves

def mezcla(p, q, w): return {a: p[a]*(1 - w) + q[a]*w for a in p}


# ------------------------------------------------------------------------------ esqueleto
class Bipedo:
    def __init__(s, m, raiz, ejes_mano, ejes_ojo, eje_arma=None, arma=None, centro=(0, .80, 0), planta=(0, -.135, .135), parpado=64, extras=None, rodillas=.30, lado='D', corva=False, codos=None):
        """ejes_mano, ejes_ojo: EJES_MANO y EJE_OJO del modelo; eje_arma: hacia dónde sale el arma de la mano D; centro: punto alrededor del que gira
        raiz_g; planta: del tobillo a la bola del pie; parpado: grados que baja el párpado para cerrarse; lado: la mano que lleva el arma; corva:
        patas de ave, la articulación que se ve dobla hacia atrás; codos: a cuántos radianes por segundo puede girar como mucho un codo o una rodilla
        alrededor de su línea (None: sin tope). Con tope nunca se dan vuelta de un cuadro a otro, y las rodillas doblan siempre hacia adelante de la
        pata, también estirada hacia atrás en un galope."""
        s.m, s.raiz, s.arma, s.centro, s.planta, s.par, s.extras, s.rod, s.ojos = m, raiz, arma, np.array(centro, float), np.array(planta, float), parpado, extras, rodillas, ejes_ojo; s.lado, s.corva = lado, corva; s.codos, s._mem, s._dt, s._apura = codos, {}, None, 0.0
        s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; P = s.P; s.br, s.pi, s.ma = {}, {}, {}
        for l, sg in (('D', 1), ('I', -1)):
            for dic, nn in ((s.br, ('Brazo', 'Antebrazo', 'Mano')), (s.pi, ('Muslo', 'Canilla', 'Pie'))):
                H, C, W = (P[n + l] for n in nn); u = uni(W - H); q = uni((C - H) - u*np.dot(C - H, u)); N = cruz(u, q); dic[l] = dict(a=float(np.linalg.norm(C - H)), b=float(np.linalg.norm(W - C)), A=M_(C - H, N), B=M_(W - C, N))
            d, n, t = ejes_mano[l]; a = uni(eje_arma) if l == lado and eje_arma is not None else t; s.ma[l] = dict(M=M_(a, cruz(d, a)), n=n, d=d, s=t, sg=sg, a=a)
        s.fijas = {n for n in m.orden if m.piezas[n]['escala'] > .5 or n.startswith(('Equis', 'Feliz'))}

    @staticmethod
    def dos(S, T, a, b, polo):
        """Dos huesos de S a T; devuelve codo, punta y la normal del plano."""
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); D = min(D, (a + b)*.9975); D = max(D, abs(a - b) + .03)
        x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = uni(polo - u*np.dot(polo, u)); return S + u*x + q*h, S + u*D, cruz(u, q)

    def _codo(s, k, S, T, polo, M):
        """Hacia dónde sale el codo (o la rodilla) k: busca el polo sin dar saltos. M: el giro de la pieza de la que cuelga, para que la memoria vaya con el cuerpo."""
        d = uni(T - S); q = polo - d*np.dot(polo, d); n = float(np.linalg.norm(q)); r = n/max(1e-9, float(np.linalg.norm(polo))); h = q/n if n > 1e-6 else marco(d)[1]
        if s._dt:
            if k in s._mem:
                h0 = M @ s._mem[k]; h0 = h0 - d*np.dot(h0, d)
                if np.linalg.norm(h0) > 1e-3: h0 = uni(h0); fi = math.atan2(float(np.dot(cruz(h0, h), d)), float(np.dot(h0, h))); lim = s.codos*s._dt*(min(1.0, r*2.5) + 3*s._apura); fi = max(-lim, min(lim, fi*(1 - math.exp(-34*s._dt*(1 + 6*s._apura))))); h = h0*math.cos(fi) + cruz(d, h0)*math.sin(fi)
            s._mem[k] = M.T @ h
        return h

    def resolver(s, p):
        P, pad, o = s.P, s.padre, {}; W, pos = {None: I3}, {None: np.zeros(3)}
        def poner(n, R=I3, dt=None, e=None):
            if n not in P: return
            pa = pad[n]; d = P[n] - (P[pa] if pa else 0); q = {'r': R}
            if dt is not None: dt = np.asarray(dt, float); q['t'] = dt; d = d + dt
            if e is not None: q['s'] = e
            o[n] = q; W[n] = W[pa] @ R; pos[n] = pos[pa] + W[pa] @ d
        f = lambda k: float(p[k][0]); r_ = s.raiz
        Rr = giro(*p['raiz_g']); poner(r_, Rr, p['raiz'] + s.centro - Rr @ s.centro); R0, r0 = W[r_], pos[r_]
        poner('Cadera', giro(*p['giro']), p['cadera'], f('tam')); poner('Torso', giro(*p['torso'])); b = f('respira'); poner('Pecho', e=(1 + .026*b, 1 + .012*b, 1 + .040*b))
        # ---- cabeza: mira en absoluto; el cuello pone la mitad
        Rt = W['Torso']; Rh = mezcla_giro(R0 @ giro(*p['cabeza']), Rt @ giro(*p['cabeza']), f('suelta')); Rc = mezcla_giro(Rt, Rh, .45); poner('Cuello', Rt.T @ Rc); Rh = Rh @ ry(math.radians(f('vuelta'))) if f('vuelta') else Rh; poner('Cabeza', Rc.T @ Rh)          # vuelta: la cabeza sola, sin tope (los búhos la dan casi entera)
        poner('Mandibula', giro(x=f('boca'))); ol = f('olfatea'); fa = f('vuela'); poner('Nariz', giro(x=f('nariz') - 9*ol*math.sin(TAU*fa*2)), (0, .010*ol*math.sin(TAU*fa*2), .004*ol*math.sin(TAU*fa*2 + .8)))
        for l, sg in (('D', 1), ('I', -1)):
            x, y, z = p['bigote' + l]; poner('Bigote' + l, giro(x=x, y=-sg*(y + 5*ol*math.sin(TAU*fa*2 + .6)), z=sg*(z + 4*ol*math.sin(TAU*fa*2 + 1.4)))); a, ab, gi = p['oreja' + l]; poner('Oreja' + l, giro(x=a, y=sg*gi, z=-sg*ab))
            c, n, la, up, _ = s.ojos[l]; e = np.ones(3)*f('ojo'); poner('Ojo' + l, e=e); mi = p['mirada']; poner('Pupila' + l, ry(math.radians(mi[0])) @ rx(-math.radians(mi[1])), e=e); pa_, ce = f('parpado' + l), f('ceno' + l)
            if f('feliz') > .5: pa_, ce = 1.0, -3.0
            poner('Parpado' + l, eje_giro(n, math.radians(sg*ce)) @ eje_giro(la, math.radians(s.par*pa_)), e=e); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*f('ceja' + l) + 13*max(-.6, pa_ - .25))), n*.012*max(0, f('ojo') - 1)*5)
        # ---- brazos
        ej = {'T': (W['Torso'], pos['Torso'], P['Torso']), 'C': (W['Cabeza'], pos['Cabeza'], P['Cabeza']), 'R': (R0, r0, np.zeros(3))}
        for l, sg in (('D', 1), ('I', -1)):
            q = p['mano' + l]; w = q[10:13]; T_ = np.zeros(3); R_, ac = None, 0.0
            for k, wk in zip('TCR', w):
                if wk < 1e-4: continue
                Rk, xk, pk = ej[k]; T_ += wk*(xk + Rk @ (q[:3] - pk)); ac += wk; R_ = Rk if R_ is None else mezcla_giro(R_, Rk, wk/ac)
            T_ /= ac; B, m_ = s.br[l], s.ma[l]
            n = 'Hombro' + l; h0 = pos['Torso'] + W['Torso'] @ (P['Brazo' + l] - P['Torso']); v = W['Torso'].T @ (T_ - h0); re = (B['a'] + B['b']); su, ad = p['hombro' + l]          # la clavícula acompaña a la mano
            poner(n, giro(y=-sg*np.clip(v[2]/re*16 + ad, -30, 34), z=sg*np.clip((v[1]/re + .35)*17 + su, -14, 34)), (0, max(0, v[1])*.10, 0)); S = pos[n] + W[n] @ (P['Brazo' + l] - P[n])
            polo = W['Torso'] @ (q[13:16]*V(sg, 1, 1)); polo = s._codo('B' + l, S, T_, polo, W['Torso']) if s.codos else polo; E, F, N = s.dos(S, T_, B['a'], B['b'], polo); RA = M_(E - S, N) @ B['A'].T; RB = M_(F - E, N) @ B['B'].T
            poner('Brazo' + l, W[n].T @ RA); poner('Antebrazo' + l, RA.T @ RB); a, d = R_ @ uni(q[3:6]), R_ @ uni(q[6:9]); RM = M_(a, cruz(d, a)) @ m_['M'].T; poner('Mano' + l, RB.T @ RM)
            c, pu = float(q[9]), float(q[16]); ax = -sg*m_['s']; poner('Dedos' + l, eje_giro(ax, math.radians(82*c - 6))); poner('Puntas' + l, eje_giro(ax, math.radians(92*c - 4))); poner('Pulgar' + l, eje_giro(m_['d'], math.radians(sg*(46*pu - 6))) @ eje_giro(ax, math.radians(26*pu)))
        if s.arma: poner(s.arma, eje_giro(s.ma[s.lado]['n'], math.radians(f('arma'))))
        # ---- piernas
        for l, sg in (('D', 1), ('I', -1)):
            x, y, z, ta, gi, inc, de, su = p['pie' + l]; B = s.pi[l]; K0 = P['Pie' + l]; Ry = ry(math.radians(gi)); bo = s.planta; b_ = Ry @ bo; Rf = Ry @ rx(math.radians(ta)); T_ = r0 + R0 @ (K0 + np.array([x, y, z]) + b_ - Rf @ bo); RP = R0 @ Rf @ rx(math.radians(inc))
            S = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera'])
            if su > 0: T2 = pos['Cadera'] + W['Cadera'] @ (K0 + np.array([x, y, z]) - P['Cadera']); T_ = mz(T_, T2, su); RP = mezcla_giro(RP, W['Cadera'] @ Ry @ rx(math.radians(inc)), su)
            Mp = mezcla_giro(R0, W['Cadera'], .6); polo = Mp @ np.array([sg*(s.rod + .012*gi*sg*(-1 if s.corva else 1)), .10, -1.0 if s.corva else 1.0])
            if s.codos: polo = s._codo('P' + l, S, T_, cruz(uni(T_ - S), Mp[:, 0])*(-1 if s.corva else 1) + Mp @ np.array([sg*(s.rod + .012*gi*sg*(-1 if s.corva else 1)), .0, .0]), Mp)
            E, F, N = s.dos(S, T_, B['a'], B['b'], polo); RA = M_(E - S, N) @ B['A'].T; RB = M_(F - E, N) @ B['B'].T
            poner('Muslo' + l, W['Cadera'].T @ RA); poner('Canilla' + l, RA.T @ RB); poner('Pie' + l, RB.T @ RP); poner('Garra' + l, rx(math.radians(-ta*.92 + de)))
        for l in 'DI': poner('Equis' + l, e=max(.002, f('equis'))); poner('Feliz' + l, e=max(.002, f('feliz')))
        if s.extras: s.extras(s, p, poner, o, W, pos)
        return o, W, pos

    def suelto(s, n, x, R, o, W, pos):
        """Deja la pieza n en el lugar x con el giro R del mundo, sin importar de quién cuelgue."""
        pa = s.padre[n]; W[n], pos[n] = R, np.asarray(x, float); q = o.get(n, {}); q.update(r=W[pa].T @ R, t=W[pa].T @ (pos[n] - pos[pa]) - (s.P[n] - s.P[pa])); o[n] = q


# ------------------------------------------------------------------------------ inercia
class Cadena:
    """Pluma o cola: cada tramo busca su lugar con un resorte, más flojo hacia la punta. hz: del primero al último; peso: cuánto la tira la gravedad."""
    def __init__(s, e, nombres, punta, hz=(4.2, 2.6), amortigua=.24, aire=1.6, peso=0.0, tope=.60, base=.40, choca=None, suelo=.03):
        """choca(W, pos) -> [(centro, giro, radios)]: elipsoides que no puede atravesar (una barba y la panza). suelo: a qué altura se apoya en el piso (uno
        por tramo si es gorda: con el centro a ras del suelo, media cola queda enterrada)."""
        s.e, s.n = e, nombres; P = [e.P[n] for n in nombres] + [np.asarray(punta, float)]; s.L = [float(np.linalg.norm(b - a)) for a, b in zip(P[:-1], P[1:])]; s.d0 = [uni(b - a) for a, b in zip(P[:-1], P[1:])]; k = len(nombres)
        s.hz = [mz(hz[0], hz[1], i/max(1, k - 1)) for i in range(k)]; s.ze, s.aire, s.peso, s.tope, s.base, s.choca = amortigua, aire, peso, tope, base, choca; s.suelo = list(np.broadcast_to(np.asarray(suelo, float), (k,))); s.reinicia()
    def reinicia(s): s.q = None
    def paso(s, o, W, pos, vi, n_, h, piv):
        e, K = s.e, len(s.n); A = W[e.padre[s.n[0]]]; x0 = piv(s.n[0]); Wt, X_ = [], [x0]
        for i, n in enumerate(s.n): A = A @ o.get(n, {}).get('r', I3); Wt.append(A); X_.append(X_[-1] + A @ (s.d0[i]*s.L[i]))
        if s.q is None: s.q = [x.copy() for x in X_[1:]]; s.a = [x.copy() for x in X_[1:]]; s.u = [np.zeros(3)]*K
        dt = n_*h; ch = s.choca(W, pos) if s.choca else (); ut = [np.clip((X_[i + 1] - s.a[i])/dt, -30, 30) for i in range(K)]; s.a = [x.copy() for x in X_[1:]]; G = np.array([0, -G_*s.peso, 0])
        for _ in range(n_):
            ant = x0; du = uni(Wt[0] @ s.d0[0])
            for i in range(K):
                L = s.L[i]; om = TAU*s.hz[i]; q, u = s.q[i], s.u[i]; u = u + ((X_[i + 1] - q)*om*om + (ut[i] - u)*2*s.ze*om + (vi - u)*s.aire + G)*h; q2 = q + u*h; de = uni(Wt[i] @ s.d0[i]) if i == 0 else uni(lleva(Wt[i - 1] @ s.d0[i - 1], du) @ (Wt[i] @ s.d0[i])); d = uni(q2 - ant); co = float(np.dot(d, de)); lm = s.tope if i else s.base
                if co < math.cos(lm): d = de*math.cos(lm) + uni(d - de*co)*math.sin(lm)
                q2 = ant + d*L
                for c, Rc, r_ in ch:
                    z = Rc.T @ (q2 - c)/r_; g = float(np.linalg.norm(z))
                    if g < 1: q2 = c + Rc @ (z/max(g, 1e-6)*r_); d = uni(q2 - ant); q2 = ant + d*L
                if q2[1] < s.suelo[i]: q2[1] = s.suelo[i]; d = uni(q2 - ant); q2 = ant + d*L
                s.u[i] = np.clip((q2 - q)/h, -40, 40); s.q[i] = q2; du = d; ant = q2
        ant = x0
        for i, n in enumerate(s.n): Wn = lleva(Wt[i] @ s.d0[i], s.q[i] - ant) @ Wt[i]; W[n], pos[n] = Wn, ant; q = o.setdefault(n, {}); q['r'] = W[e.padre[n]].T @ Wn; ant = s.q[i]


class Inercia:
    DT = 1/240
    def __init__(s, e, niveles, cadenas=(), panos=(), encima=()):
        """niveles: [[(pieza, vector, hz, amortigua, tope, aire, peso, radio)...]...], de la madre a la hija (hz 0 = péndulo). panos: objetos con
        paso(p, o, W, pos, dt, viento), sueltas y reinicia(). encima: funciones (p, o, W, pos) para lo que depende de todo lo demás."""
        s.e = e; s.niv = [s._grupo(x) for x in niveles if x]; s.cadenas, s.panos, s.encima = list(cadenas), list(panos), list(encima); s.sueltas = [q[0] for L in niveles for q in L] + [n for c in s.cadenas for n in c.n] + [n for q in s.panos for n in q.sueltas]; s.reinicia()
    @staticmethod
    def _grupo(L):
        n, v, hz, ze, lim, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); pe = np.array(hz, float) == 0; ze = np.array(ze, float)
        return dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=np.where(pe, ze, 2*ze*om), pe=pe, lim=np.radians(lim), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float), q=None, u=None, q0=None)
    def reinicia(s):
        s.e._mem = {}
        for g in s.niv: g['q'] = None
        for c in s.cadenas: c.reinicia()
        for q in s.panos: q.reinicia()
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
        g['u'] = np.clip((q2 - g['q'])/dt, -60, 60); g['u'][b] *= .7; g['q'] = q2; return lleva_n(d, w) @ Wt

    def paso(s, p, dt):
        e = s.e; P, pad = e.P, e.padre; e._dt = dt; o, W, pos = e.resolver(p); e._dt = None; vi = W[e.raiz] @ np.array([0, .10*abs(float(p['viento'][0])), -float(p['viento'][0])]); n_ = max(1, int(round(dt/s.DT))); h = dt/n_
        def piv(n): pa = pad[n]; return pos[pa] + W[pa] @ (P[n] - P[pa] + (np.asarray(o[n]['t'], float) if n in o and 't' in o[n] else 0))
        for g in s.niv:
            Wp = np.array([W[pad[n]] for n in g['n']]); x = np.array([piv(n) for n in g['n']]); R = np.array([o[n]['r'] if n in o else I3 for n in g['n']])
            for _ in range(n_): Wn = s._paso(g, Wp, x, R, vi, h)
            for n, q, a in zip(g['n'], Wn, x): W[n] = q; pos[n] = a; o.setdefault(n, {})['r'] = W[pad[n]].T @ q
        for c in s.cadenas: c.paso(o, W, pos, vi, n_, h, piv)
        for q in s.panos: q.paso(p, o, W, pos, dt, vi)
        for q in s.encima: q(p, o, W, pos)
        s.ultimo = (W, pos); return o, W, pos


def punta(m, P, n):
    """Hacia dónde está el bulto de una pieza, desde su pivote: sirve de vector para los resortes."""
    V_ = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(V_, axis=1); return V_[d > np.percentile(d, 70)].mean(0)

def estela(m, e, ine, nom, f, t0, t1, bordes, K, ancho, mat='Tajo', mat2='Brillo', dura=.13, monta=.62, barre=.55, cols=None, adorno=None):
    """Corre el clip, junta por dónde pasó la punta entre t0 y t1 y la borda con K puntadas con punta que se montan una sobre otra: juntas son
    una medialuna; al apagarse, cada una se afina hasta quedar en hebra. bordes(W, pos) -> (filo, adentro). Cada puntada se modela en su propio
    marco (x adentro, y grosor, z a lo largo) para poder adelgazarla sin acortarla. cols: color de la puntada y de su filo; adorno(m, i, secciones):
    para pegarle algo encima (estrellas, gotas)."""
    ine.reinicia(); dt = 1/240; pts = []
    for i in range(120): ine.paso(f(0.0), dt)
    for i in range(int(round(t1/dt)) + 1):
        o, W, pos = ine.paso(f(i*dt), dt)
        if i*dt >= t0 - 1e-6: pts.append((i*dt, *(q.copy() for q in bordes(W, pos))))
    S = np.concatenate([[0], np.cumsum([np.linalg.norm(b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])])]); S /= S[-1]; tt = np.array([q[0] for q in pts]); A = np.array([q[1] for q in pts]); B = np.array([q[2] for q in pts])
    en = lambda M, u: np.array([np.interp(u, S, M[:, k]) for k in range(3)]); pf = lambda u: max(.05, math.sin(math.pi*min(1, u**.80))**.75); L = []
    def marco(u): p, q = en(A, u), en(B, u); d = uni(en(A, min(1, u + .02)) - en(A, max(0, u - .02))); ad = uni(q - p - d*np.dot(q - p, d)); return p, d, ad, np.linalg.norm(q - p)
    for i in range(K):
        u0, u1 = max(0, (i - monta)/K), min(1, (i + 1 + monta)/K); um = (u0 + u1)/2; p, d, ad, w = marco(um); c = p + ad*w*ancho*pf(um)*.25; F = np.array([ad, cruz(d, ad), d]).T; n = f'{nom}{i}'; m.pieza(n, c, e.raiz, .002)
        for an, gr, mt, co in ((1.0, .012, mat, V(1, 1, 1) if cols is None else cols[0]), (.24, .020, mat2, V(1, 1, 1) if cols is None else cols[1])):
            sec = []
            for k in range(9):
                s = k/8; p, d, ad, w = marco(mz(u0, u1, s)); g = max(.02, math.sin(math.pi*s**.85))**.80; w = w*ancho*pf(um)*g*an; nn = cruz(d, ad); fi = p + ad*(1 - g)*w*.4
                sec.append(c + (np.array([fi - ad*.02*g, fi + ad*w*.30 - d*w*barre*.2 + nn*gr*g, fi + ad*w - d*w*barre, fi + ad*w*.30 - d*w*barre*.2 - nn*gr*g]) - c) @ F)
            m.loft(sec, co, mt, jit=0, jit_p=0)
            if adorno and an == 1.0: adorno(m, i, sec)
        L.append((n, c, F, float(np.interp((i + .5)/K, S, tt)), float(np.interp(min(1, (i + 1)/K), S, tt))))
    def fx(t):
        d = {}
        for n, c, F, tm, tf in L:
            u = (t - tm)/(tf - tm + dura)
            if 0 < u < 1: k = max(0, (t - tf - .015)/(dura - .015)); g = min(1, (t - tm)/.018 + .3); d[n] = (c, F, np.array([g*max(.02, 1 - k**1.15), g*max(.10, 1 - k**2), g**.5*(1 - .40*k**2)]))
        return d
    return fx

def _une(a, b, k, claves=('r', 't')):
    """Mezcla dos estados de una pieza."""
    q = dict(a); q['r'] = mezcla_giro(a['r'], b['r'], k)
    if 't' in a or 't' in b: q['t'] = mz(a.get('t', np.zeros(3)), b.get('t', np.zeros(3)), k)
    return q

def hornear(m, e, ine, nombre, T, f, fps=30, fx=None, escala=1.0, sigue=False, llega=None, calienta=3.2, asienta=1.2, sale=None, entra=.22):
    """Simula el clip entero y lo deja listo para escribir. fx(t, W, pos) -> {pieza: (punto, giro, escala)} en medidas del mundo, para efectos y
    objetos sueltos. sigue: arranca con todo como lo dejó el clip anterior; llega: estado de lo que cuelga al que tiene que volver al terminar (el
    primer cuadro de Idle); sale: lo mismo para el arranque, en los primeros `entra` segundos
    (menos, si lo que se mueve son las piernas debajo de una falda: mezclada con la del reposo, la atraviesan)."""
    bucle = nombre.endswith('_loop'); k = max(2, int(round(T*fps))); sub = max(1, int(round(120/fps))); dt = T/k/sub; out = []
    if not sigue: ine.reinicia()
    def fin(t, r):
        o, W, pos = r
        if llega and t > T - .34:                                 # lo que cuelga se aquieta justo donde lo espera Idle: así no pega un salto al volver
            k_ = suave((t - T + .34)/.34)
            for n in ine.sueltas: o[n] = _une(o[n], llega[n], k_)
        if sale and t < entra:
            k_ = 1 - suave(t/entra)
            for n in ine.sueltas: o[n] = _une(o[n], sale[n], k_)
        for q in ine.panos:
            if hasattr(q, 'corrige'): q.corrige(o, W, pos)            # la tela, después de mezclada, vuelve a quedar por fuera
        if fx:
            E = {}
            for n, (x, R, s_) in fx(t, W, pos).items():
                pa = e.padre[n]; k = E.get(pa, 1.0); x = np.asarray(x, float); v3 = np.ndim(s_) > 0; s1 = np.maximum(.002, np.asarray(s_, float)) if v3 else max(.002, float(s_)); W[n], pos[n], E[n] = R, x, 1.0 if v3 else s1
                o[n] = dict(r=W[pa].T @ R, t=W[pa].T @ (x - pos[pa])/k - (e.P[n] - e.P[pa]), s=np.maximum(.002, np.ones(3)*s1/k))
        for q in o.values():
            if 't' in q: q['t'] = np.asarray(q['t'], float)*escala
        return o
    if bucle:
        ant = None
        for v in range(int(math.ceil(calienta/T)) + 1):
            ant, out = out, []
            for i in range(k*sub):
                t = (i + 1)/(k*sub)*T % T; r = ine.paso(f(t), dt)
                if (i + 1) % sub == 0: out.append((t, r))
        for i, (t, (o, W, pos)) in enumerate(out):                # la vuelta que queda se funde con la anterior, que termina justo donde esta empezó
            w = suave(((i + 1)/k - .45)/.55)
            if w > 0:
                for n in ine.sueltas: o[n] = _une(o[n], ant[i][1][0][n], w)
        out = [fin(*q) for q in out]; out = [out[-1]] + out
    else:
        if not sigue:
            for i in range(int(asienta/dt)): r = ine.paso(f(0.0), dt)
        else: r = ine.paso(f(0.0), dt)
        out = [fin(0.0, r)]
        for i in range(k*sub):
            t = (i + 1)/(k*sub)*T; e._apura = suave((t - T + .30)/.22) if llega else 0.0; r = ine.paso(f(t), dt)              # al final los codos se apuran: tienen que llegar a su lugar
            if (i + 1) % sub == 0: out.append(fin(t, r))
        e._apura = 0.0
    if fx:                                                        # lo escondido espera quieto donde se va a encender: si no, entra volando desde su reposo
        for n in {n for o in out for n in o if n not in e.fijas}:
            on = [i for i, o in enumerate(out) if n in o]
            for i, o in enumerate(out):
                if n in o: continue
                j = min((q for q in on if q > i), default=on[-1]); o[n] = dict(r=out[j][n]['r'], t=out[j][n]['t'], s=np.ones(3)*.002)
    m.clip(nombre, T, lambda t: out[min(k, int(round(t/T*k)))], fps); return out
