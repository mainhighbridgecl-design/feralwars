"""Motor de actuación del Pulpo vanidoso: ocho brazos de doce tramos que se piden como a un dibujante, no hueso por hueso.

    brazos={'D0': br(p, d, g=8, ...), ...}     D0 D1 D2 D3 (del frente hacia atrás por +x) · I0 I1 I2 I3 (por -x)
        p = dónde queda la coyuntura g (en el espacio "en") · d = con qué dirección llega · lo que sobra se enrosca (rizo, eje)
        el largo no cambia: si el brazo queda holgado hace una curva más amplia; si no alcanza, se estira hasta un 30 %
    toma('Espejo', h, yaw, ...)                el brazo llega al mango y le da vueltas alrededor; el objeto acompaña al brazo de verdad
    espejo, abanico, peine, perfume = lugar()  dónde está cada cosa (el objeto manda y el brazo lo busca)
    abre_ab (0 cerrado, 1 abierto)  pez (1 normal, .6 apretado, 1.4 inflado)
    base=(x, y, z) baseg=(x, y, z)  cuello  cab  cabp  aplasta (la cabeza de gelatina)
    boca (grados)  beso (0..1)  lengua  bigote (alto, abre)  cejas  parp  ceno  feliz  mira  pup  equis  mareo  pepinos
    peluca=None | lugar(...)  pelucag  pelucap          en la cabeza o suelta (y él, pelado)
    tono=dict(R=.., G=.., P=..)                         cuánto cubre cada piel: 0 nada, 1 todo; avanza de la cabeza a las puntas
    camaron=dict(mira, ladea, salta, giro, inclina, brazos=((x, z), (x, z)), corta, lugar)
Resortes: los brazos se atrasan y ondean solos; peluca, velero, bucles, tirabuzones, pluma, bigote, camafeo, moño y antenas también.
"""
import math
import numpy as np
from prismas import *
import actor
from actor import (seno, campana, lim, sube, pulso, ks, lugar, cadena, mat, TAU, X_, Y_, Z_, _lista, hornear, mezcla_giro, lleva)
from pulpo import NS, LARGO, GROSOR, NOM, ANG, radial, raiz_brazo, marco_brazo, R_BR, Y_BR
CUM = np.concatenate([[0], np.cumsum(LARGO)]); IX = {n: k for k, n in enumerate(NOM)}
RAD = {n: radial(k) for n, k in IX.items()}

BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .7, 0), base=(0, 0, 0), baseg=(0, 0, 0), cuello=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), aplasta=1.0, respira=.3, brazos={}, espejo=None, abanico=None, peine=None, perfume=None, abre_ab=1.0, pez=1.0, destello=0.0, grietas=0.0,
            mira=(0, 0), parp=(.12, .12), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, pepinos=0.0, cejas=((0, 0), (0, 0)), boca=0.0, beso=0.0, lengua=1.0, bigote=(0, 0), peluca=None, pelucag=(0, 0, 0), pelucap=(0, 0, 0), barcog=(0, 0, 0), pluma=1.0, tono={}, camaron={}, viento=0.0, ritmo=dict(mareo=7.5), fx={}, final=None)
CAM0 = dict(mira=(0, 0), ladea=0.0, salta=0.0, giro=0.0, inclina=0.0, brazos=((0, 0), (0, 0)), corta=0.0, lugar=None, w=1.0, tam=1.0)
BR0 = dict(p=(0, 0, 0), d=(0, 0, 1), g=8.0, en='suelo', sal=(1, -.30, 0), rizo=30.0, eje=None, onda=.02, hz=.35, fase=0.0, fija=.35, toma=None, h=0.0, yaw=0.0, giro=1.0, r=.034, tuerce=0.0)
OBJ = ('Espejo', 'Abanico', 'Peine', 'Perfume')
def br(p, d=(0, 0, 1), g=8.0, **k):
    q = dict(BR0); q.update(p=p, d=d, g=g)
    for a in k: assert a in BR0, a
    q.update(k); return q
def toma(obj, h=0.0, yaw=0.0, **k):
    """Brazo que abraza el mango de un objeto a la altura h; yaw = por qué lado llega (0 = +z del objeto); giro = sentido de la vuelta."""
    q = dict(BR0); q.update(toma=obj, h=h, yaw=yaw, g=8.0, fija=.55, sal=(1, .15, 0), onda=.012); q.update(k); return q
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    if 'brazos' in k and b is not None: k = dict(k, brazos={**b['brazos'], **k['brazos']})
    p.update(k); return p


def _suma_mango(a, w, cosa, o, ho, u, RH, gi):
    """Dos maneras de agarrar la MISMA cosa que se están mezclando siguen siendo un agarre entero (si no, el brazo se suelta a medias)."""
    if a is None or a[1] != cosa: return (w, cosa, o, ho, u, RH, gi) if a is None or w >= a[0] else a
    v = a[0] + w; q = w/v; return (v, cosa, a[2]*(1 - q) + o*q, uni(a[3]*(1 - q) + ho*q), uni(a[4]*(1 - q) + u*q), a[5]*(1 - q) + RH*q, a[6])

class Pulpo:
    _ojos = actor.Actor._ojos; T = None
    def __init__(s, m, alto=1.10):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(m.angulo), alto
        s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; s.tonos = m.tonos
        s.R0 = np.array([np.column_stack([marco_brazo(k)[2], marco_brazo(k)[0], marco_brazo(k)[1]]) for k in range(8)]); s.B0 = np.array([raiz_brazo(k) for k in range(8)]); s.rad = np.array([radial(k) for k in range(8)]); s.lado = np.array([np.cross(Y_, r) for r in s.rad])
        s.sitio = {}          # a qué distancia de la coronilla está cada piel (la ola del cambio de color)
        for n in m.tonos:
            q = n[6:]; s.sitio[n] = (.42 + .58*int(q.split('_')[1])/NS) if q.startswith('Br') else (.36 if q == 'Faldon' else .10)

    # ---- espacios
    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'suelo': return s.Rs, lambda p: s.os + s.Rs @ np.asarray(p, float)          # el piso bajo él: lo sigue en x, z y rumbo
        n = dict(cuerpo='Cuerpo', base='Base', cuello='Cuello', cabeza='Cabeza', barco='Barco', peluca='Peluca').get(en, en); q = P[n]
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Cabeza'], pos['Cabeza'] + W['Cabeza'] @ (q - P['Cabeza']))
        e = s.SA.get(n, 1.0) if n == 'Cabeza' else 1.0; return R, lambda p: o + R @ (e*(np.asarray(p, float) - q))
    def _lugar(s, L):
        L = _lista(L); p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L: Rw, f = s._en(l['en']); p = p + f(l['p'])*w; e += l['s']*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e
    def _pon(s, n, R, dt=(0, 0, 0)):
        pa = s.padre[n]; s.W[n] = s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.SA.get(pa, 1.0)*(s.P[n] - s.P[pa] + np.asarray(dt, float))); s.SA[n] = s.SA.get(pa, 1.0)

    # ---- postura
    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S, s.SA = {None: np.eye(3), 'Pulpo': np.eye(3)}, {None: np.zeros(3), 'Pulpo': np.zeros(3)}, {}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej
        f = R @ Z_; yaw = math.atan2(f[0], f[2]) if math.hypot(f[0], f[2]) > .2 else 0.0; s.Rs = ry(yaw); o = pos['Cuerpo'] + R @ V(0, .62, 0); s.os = V(o[0], 0, o[2]); b = p['respira']; k = p['aplasta']
        s._pon('Base', giro(*p['baseg']), p['base']); s._pon('Faldon', np.eye(3)); S['Faldon'] = np.array([1 + .02*b, 1, 1 + .02*b]); s._pon('Mono', np.eye(3)); s._pon('Cuello', giro(*p['cuello'])); s._pon('Gorguera', np.eye(3)); S['Gorguera'] = np.array([1 + .016*b, 1 + .03*b, 1 + .016*b])
        s._pon('Cabeza', giro(*p['cab']), p['cabp']); s.sq = np.array([k**-.5, k, k**-.5])*np.array([1 + .012*b, 1 + .010*b, 1 + .014*b]); S['Cabeza'] = s.sq; s.SA['Cabeza'] = s.sq
        s._ojos(p, t)
        for i, l in enumerate('DI'):
            g_ = 1 if l == 'D' else -1; q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g_*math.radians(an)), q['alt']*dy); s._pon('Pepino' + l, np.eye(3)); S['Pepino' + l] = np.ones(3)*max(.002, p['pepinos']); s._pon('Bigote' + l, giro(z=g_*p['bigote'][0], y=-g_*p['bigote'][1]))
        a, u = p['boca'], p['beso']; v = max(.002, 1 - 1.6*u) if u > .02 else 1.0; s._pon('LabioB', giro(x=.95*a)); s._pon('LabioA', giro(x=-.28*a)); S['LabioA'] = S['LabioB'] = np.ones(3)*v
        s._pon('Fondo', np.eye(3), (0, -.0011*a, 0)); S['Fondo'] = np.array([.82 + .18*min(1, a/40), .06 + .94*lim(a/52), 1.0])*v; s._pon('Lengua', np.eye(3)); S['Lengua'] = np.ones(3)*max(.002, p['lengua']*lim(a/12)); s._pon('Trompa', np.eye(3)); S['Trompa'] = np.ones(3)*max(.002, lim((u - .15)/.6)*(1 + .12*lim((u - 1)*4))); s._pon('Pelada', np.eye(3))
        return s

    def _peluca(s, p):
        """Peluca, velero y camarón: después de los resortes de la cabeza."""
        W, pos, S = s.W, s.pos, s.S
        if p['peluca'] is None: s.puesta = True; W['Peluca'] = W['Cabeza'] @ giro(*p['pelucag']); pos['Peluca'] = pos['Cabeza'] + W['Cabeza'] @ (s.sq*(s.P['Peluca'] - s.P['Cabeza'] + np.asarray(p['pelucap'], float))); S['Peluca'] = np.ones(3)
        else: s.puesta = False; q, R, e = s._lugar(p['peluca']); W['Peluca'], pos['Peluca'] = R, q; S['Peluca'] = np.ones(3)*e
    def _camaron(s, p, t):
        W, pos, S = s.W, s.pos, s.S; q = dict(CAM0); q.update(p['camaron']); s._pon('Camaron', giro(q['inclina'], q['giro'], q['ladea']), (0, q['salta'], 0))
        if q['lugar'] is not None: x, R, e = s._lugar(q['lugar']); w = q['w']; pos['Camaron'] = pos['Camaron']*(1 - w) + x*w; W['Camaron'] = mezcla_giro(W['Camaron'], R @ giro(q['inclina'], q['giro'], q['ladea']), w); q['tam'] = q['tam']*(1 - w) + e*w
        S['Camaron'] = np.ones(3)*q['tam']; s.SA['Camaron'] = q['tam']; s._pon('CamaronCab', giro(-q['mira'][1], q['mira'][0], -.5*q['ladea']))
        for i, (l, g) in enumerate((('D', 1), ('I', -1))):
            a, b = q['brazos'][i]; s._pon('CamBrazo' + l, giro(x=-a, z=g*b)); s._pon('Tijera' + l, np.eye(3)); c = q['corta'] if np.ndim(q['corta']) == 0 else q['corta'][i]; ab = 5 + 24*c
            for nm, u in (('A', 1), ('B', -1)): s._pon(f'Hoja{l}{nm}', eje_giro(s.m.tijera[l]['eje'], -u*math.radians(ab - 7)))

    # ---- los brazos, todos juntos
    def brazos(s, p, t):
        """Dónde quiere estar cada coyuntura (8, NS + 1, 3), cuánto se estira cada brazo y cuánto manda el clip sobre el resorte."""
        Rc, c = s.W['Base'], s.pos['Base']; B = np.array([c + Rc @ (s.B0[k] - s.P['Base']) for k in range(8)]); P_, D0, D1, G, RZ, EJ, ON, FI, KH = (np.zeros((8, 3)), np.zeros((8, 3)), np.zeros((8, 3)), np.zeros(8), np.zeros(8), np.zeros((8, 3)), np.zeros(8), np.zeros(8), [None]*8); FA = np.zeros((8, 2)); TU = np.zeros(8); s.agarre = {}
        for nom, k in IX.items():
            L = p['brazos'][nom]; L = [(1.0, L)] if isinstance(L, dict) else [q for q in L if q[0] > 1e-4]; tot = sum(w for w, _ in L)
            for w, q in L:
                w = w/tot
                if q['toma']:
                    o = q['toma']; Ro, po = s.W[o], s.pos[o]; ra = float(np.interp(q['g'], range(NS + 1), GROSOR)); u = Ro @ V(math.sin(math.radians(q['yaw'])), 0, math.cos(math.radians(q['yaw']))); ax = Ro @ Y_; RH = q['r'] + ra*.85; pp = po + ax*q['h'] + u*RH; dd = np.cross(ax, u)*q['giro']; KH[k] = _suma_mango(KH[k], w, o, po + ax*q['h'], ax, u, RH, q['giro']); s.agarre.setdefault(o, []).append((w, k, q['g'])); ej = ax*q['giro']
                else: Re, f = s._en(q['en']); pp = f(q['p']); dd = Re @ uni(np.asarray(q['d'], float)); ej = Re @ (np.asarray(q['eje'], float) if q['eje'] is not None else np.cross(np.asarray(q['d'], float), Y_))
                so = q['sal']; P_[k] += pp*w; D1[k] += dd*w; D0[k] += (Rc @ uni(s.rad[k]*so[0] + Y_*so[1] + s.lado[k]*so[2]))*w; G[k] += np.interp(q['g'], range(NS + 1), CUM)*w; RZ[k] += q['rizo']*w; EJ[k] += ej*w; ON[k] += q['onda']*w; FI[k] += q['fija']*w; FA[k] += np.array([q['hz'], q['fase'] + .13*k])*w; TU[k] += q['tuerce']*w
        if s.T: FA[:, 0] = np.round(FA[:, 0]*s.T)/s.T          # la onda da vueltas enteras en cada clip: así empalma con el siguiente
        nor = lambda A: A/np.maximum(1e-6, np.linalg.norm(A, axis=-1, keepdims=True)); D0, D1 = nor(D0), nor(D1); dist = np.linalg.norm(P_ - B, axis=1)
        U = np.linspace(0, 1, 19)[None, :, None]; h00, h10, h01, h11 = 2*U**3 - 3*U**2 + 1, U**3 - 2*U**2 + U, -2*U**3 + 3*U**2, U**3 - U**2; fijo = h00*B[:, None] + h01*P_[:, None]; tan = h10*D0[:, None] + h11*D1[:, None]
        def curvas(mm): C = fijo + tan*mm[:, None, None]; e = np.linalg.norm(np.diff(C, axis=1), axis=2); return C, e, e.sum(1)
        lo, hi = dist*.35 + .02, dist*.35 + 5.0
        for _ in range(11): mm = (lo + hi)/2; _, _, q = curvas(mm); corta = q < G; lo = np.where(corta, mm, lo); hi = np.where(corta, hi, mm)
        C, e, larg = curvas(lo); K = np.clip(larg/G, 1.0, 1.30); X = np.zeros((8, NS + 1, 3)); A = np.concatenate([np.zeros((8, 1)), np.cumsum(e, 1)], 1)
        for k in range(8):
            sj = CUM*K[k]; en = sj <= A[k, -1] + 1e-6
            for a in range(3): X[k, en, a] = np.interp(sj[en], A[k], C[k, :, a])
            j0 = int(en.sum()); x = P_[k].copy(); d = D1[k].copy(); ax = uni(EJ[k]) if np.linalg.norm(EJ[k]) > 1e-3 else X_; ant = A[k, -1]; tot = 0.0
            for j in range(j0, NS + 1):
                L = sj[j] - ant; ant = sj[j]; tot += L; w_ = 0.0
                if KH[k] is not None:          # da vueltas al mango
                    w_, _, o, ho, u, RH, gi = KH[k]; r_ = max(.040, RH - .10*tot); fi = tot/r_*gi; xh = o + ho*(.020 + .16*tot) + (u*math.cos(fi) + np.cross(ho, u)*math.sin(fi))*r_
                an = math.radians(RZ[k]*(.55 + .16*(j - j0)))*(1 + .22*math.sin(TAU*(FA[k, 0]*t + FA[k, 1]) - .5*j)); d = eje_giro(ax, an) @ d; x = x + d*L; X[k, j] = x if w_ == 0 else (xh if w_ > .999 else x*(1 - w_) + xh*w_)
        s_ = CUM[None, :]; env = np.sin(np.pi*np.clip(s_/np.maximum(.3, G)[:, None], 0, 1))**1.3; ph = TAU*(FA[:, :1]*t + FA[:, 1:2] - s_*.55); la = nor(np.cross(D0, Y_) + 1e-4); X = X + (la[:, None]*(np.sin(ph)*env)[:, :, None] + Y_[None, None]*(np.cos(ph*1.0 + 1.1)*env*.55)[:, :, None])*ON[:, None, None]
        X[:, :, 1] = np.maximum(X[:, :, 1], GROSOR[None]*.88); X[:, 0] = B; s.X, s.K, s.FI, s.TU, s.lat = X, K, FI, TU, np.array([Rc @ (s.R0[k][:, 0]) for k in range(8)]); return X

    def armar(s, Q):
        """De puntos a piezas: marco que se transporta sin torcerse (las ventosas quedan siempre del lado de adentro)."""
        d = np.diff(Q, axis=1); d /= np.maximum(1e-9, np.linalg.norm(d, axis=2, keepdims=True)); s.Q = Q
        for k, nom in enumerate(NOM):
            l = s.lat[k]; l = uni(l - d[k, 0]*np.dot(l, d[k, 0]))
            for i in range(NS):
                if i: v = np.cross(d[k, i - 1], d[k, i]); c = float(np.dot(d[k, i - 1], d[k, i])); l = l*c + np.cross(v, l) + v*np.dot(v, l)/(1 + max(-.98, c)); l = uni(l - d[k, i]*np.dot(l, d[k, i]))
                b = np.cross(l, d[k, i]); R = np.column_stack([l, d[k, i], b])
                if s.TU[k]: R = R @ ry(math.radians(s.TU[k]*(i + 1)/NS))
                n = f'Br{nom}_{i}'; s.W[n] = R @ s.R0[k].T; s.pos[n] = Q[k, i]; s.S[n] = s.K[k]; s.SA[n] = s.K[k]
    def punta(s, nom, g=NS):
        k = IX[nom]; i = min(NS - 1, int(g)); f = g - i; return s.Q[k, i]*(1 - f) + s.Q[k, i + 1]*f


class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso; _uno = actor.Resortes._uno
    #            pieza        Hz  freno tope aire peso
    COLGANTES = [[('BigoteD', 5.0, .22, 16, .3, 0), ('BigoteI', 5.3, .22, 16, .3, 0), ('Camafeo', 2.8, .18, 34, .3, 1.5), ('ColaD', 2.2, .22, 46, 1.4, 1.1), ('ColaI', 2.35, .22, 46, 1.4, 1.1), ('PezGlobo', 2.4, .16, 60, .3, 1.8)],
                 [('Barco', 2.7, .20, 13, .3, 0), ('BucleD0', 4.2, .22, 20, .3, .5), ('BucleI0', 4.4, .22, 20, .3, .5), ('BucleD1', 3.7, .22, 26, .3, .6), ('BucleI1', 3.9, .22, 26, .3, .6), ('BucleD2', 3.3, .22, 32, .3, .7), ('BucleI2', 3.5, .22, 32, .3, .7), ('Rizo0', 2.1, .20, 55, .9, 1.2), ('Rizo1', 2.0, .20, 55, .9, 1.2), ('Rizo2', 2.05, .20, 55, .9, 1.2), ('Rizo3', 2.2, .20, 55, .9, 1.2), ('Pluma', 2.6, .16, 26, 1.6, .2)],
                 [('Bandera', 3.0, .16, 70, 3.0, .3), ('Antenas', 4.6, .16, 34, .8, .1)]]
    def __init__(s, a, brazo=(6.2, .42)):
        s.a = a; m, P = a.m, a.P; s.hz, s.ze = brazo; s.gs = []
        for lista in s.COLGANTES:
            L = []
            for n, hz, ze, tope, aire, peso in lista: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso))
            n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), .02)))
        om = TAU*2.9; s.gp = dict(n=('Peluca',), v=np.array([[0, .55, 0.]]), L=np.array([.55]), k=np.array([om**2]), c=np.array([2*.26*om]), lim=np.radians([9.0]), aire=np.array([.2]), peso=np.array([0.]), r=np.array([-9.])); s.reinicia()
        i = np.arange(NS); s.om = TAU*s.hz*(1 - .45*i/(NS - 1)); s.suma = None
    def reinicia(s):
        s.a.ant = {}; s.q = None; s.r1 = {}; s.meta = None; s.gp['q'] = None; s.libre = None
        for g in s.gs: g['q'] = None

    def _brazos(s, p, t, dt, ny, vi):
        """Cada coyuntura persigue su lugar, más floja hacia la punta; el largo se conserva y no baja del piso."""
        e = s.a; X = e.brazos(p, t); L = LARGO[None]*e.K[:, None]; h = dt/ny
        if s.q is None: s.q = X[:, 1:].copy(); s.x0 = X[:, 1:].copy(); s.u = np.zeros_like(s.q)
        ut = (X[:, 1:] - s.x0)/dt; s.x0 = X[:, 1:].copy(); om = s.om[None, :, None]; aire = (np.arange(NS)/NS)[None, :, None]*.5
        for _ in range(ny):
            u = s.u + ((X[:, 1:] - s.q)*om*om + (ut - s.u)*2*s.ze*om + (vi - s.u)*aire)*h; q = s.q + u*h; ant = X[:, 0]
            for i in range(NS):
                d = q[:, i] - ant; d /= np.maximum(1e-9, np.linalg.norm(d, axis=1, keepdims=True)); y = ant[:, 1] + d[:, 1]*L[:, i]; r = GROSOR[i + 1]*.86; baja = y < r
                if baja.any(): dy = np.clip((r - ant[:, 1])/L[:, i], -.98, .98); ho = d*V(1, 0, 1); ho /= np.maximum(1e-9, np.linalg.norm(ho, axis=1, keepdims=True)); d = np.where(baja[:, None], ho*np.sqrt(1 - dy*dy)[:, None] + Y_[None]*dy[:, None], d)
                ant = ant + d*L[:, i:i + 1]; q[:, i] = ant
            s.u = (q - s.q)/h; s.q = q
        w = e.FI[:, None, None]; Q = np.concatenate([X[:, :1], s.q*(1 - w) + X[:, 1:]*w], 1); Q = Q if s.meta is None else Q*(1 - s.meta[0]) + s.meta[1]*s.meta[0]; d = np.diff(Q, axis=1); d /= np.maximum(1e-9, np.linalg.norm(d, axis=2, keepdims=True)); Q = X[:, :1] + np.concatenate([np.zeros((8, 1, 3)), np.cumsum(d*L[:, :, None], 1)], 1); Q[:, 1:, 1] = np.maximum(Q[:, 1:, 1], GROSOR[None, 1:]*.80); e.armar(Q)
        for o, A in e.agarre.items():          # el objeto se atrasa con el brazo que lo lleva
            tot = sum(w for w, _, _ in A); de = sum((e.punta(NOM[k], g) - (X[k, int(g)]*(1 - g % 1) + X[k, min(NS, int(g) + 1)]*(g % 1)))*w for w, k, g in A)/max(tot, 1.0); e.pos[o] = e.pos[o] + de

    def _grupo(s, g, W0, x, vi, ny, h):
        I = np.tile(np.eye(3), (len(g['n']), 1, 1))
        for _ in range(ny): Wn = s._paso(g, W0, x, I, vi, h)
        return Wn

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); W, pos, S, P = e.W, e.pos, e.S, e.P; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        # gelatina: la cabeza se aplasta y se estira con los frenazos
        y = s._uno('cabeza', float(pos['Base'][1]), 3.3, .20, .40, -.075, .085, dt, ny); e.sq = e.sq*np.array([1 - .9*y, 1 + 1.5*y, 1 - .9*y]); S['Cabeza'] = e.sq; e.SA['Cabeza'] = e.sq
        for n in e.m.orden:          # lo que cuelga de la cabeza acompaña el aplaste
            if e.padre[n] == 'Cabeza' and n in pos: pos[n] = pos['Cabeza'] + W['Cabeza'] @ (e.sq*(P[n] - P['Cabeza'])) + (pos[n] - pos['Cabeza'] - W['Cabeza'] @ (S['Cabeza']*(P[n] - P['Cabeza'])))*0 if not n.startswith('Ceja') and n != 'Fondo' else pos[n]
        # ---- peluca con peso, y encima el velero con su tripulante
        e._peluca(p); suelta = not e.puesta
        if s.libre is not None and s.libre != suelta: s.gp['q'] = None
        s.libre = suelta
        if e.puesta: y = s._uno('peluca', float(pos['Cabeza'][1]), 4.0, .30, .14, 0, .06, dt, ny); W['Peluca'] = s._grupo(s.gp, W['Peluca'][None], pos['Peluca'][None], vi, ny, h)[0]; pos['Peluca'] = pos['Peluca'] + W['Cabeza'] @ V(0, y, 0)
        e.SA['Peluca'] = float(S['Peluca'][0])
        # ---- cosas que lleva: primero su lugar pedido, después el brazo las corre
        for o in OBJ:
            if p[o.lower()] is not None: q, R, k = e._lugar(p[o.lower()]); W[o], pos[o], S[o] = R, q, np.ones(3)*max(.002, k); e.SA[o] = max(.002, k)
            else: W[o], pos[o], S[o] = np.eye(3), P[o].copy(), np.ones(3)*.002; e.SA[o] = .002
        s._brazos(p, t, dt, ny, vi)
        for n in ('Vidrio', 'Destello', 'Grietas'): e._pon(n, np.eye(3))
        S['Destello'] = np.ones(3)*max(.002, p['destello']); S['Grietas'] = np.ones(3)*max(.002, p['grietas'])
        for i, a in enumerate(e.m.nav): e._pon(f'Nav{i}', rz(-a*p['abre_ab']))
        # ---- resortes por capas
        for j, g in enumerate(s.gs):
            if j == 1: e._pon('Barco', giro(*p['barcog']))
            if j == 2: e._camaron(p, t)
            for n in g['n']:
                if n != 'Barco' and not n.startswith('Bigote'): e._pon(n, np.eye(3))
            Wn = s._grupo(g, np.array([W[n] for n in g['n']]), np.array([pos[n] for n in g['n']]), vi, ny, h)
            for n, q in zip(g['n'], Wn): W[n] = q
        S['PezGlobo'] = np.ones(3)*p['pez']; S['Pluma'] = np.ones(3)*max(.002, p['pluma'])
        for n in ('Mono', 'Peluca', 'Cabeza', 'Barco', 'Espejo', 'Abanico', 'Peine', 'Perfume', 'Camaron') + tuple(f'Br{b}_{i}' for b in NOM for i in (5, NS - 1)): e.ant[n] = (W[n], pos[n])
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; T = p['tono']
        for n in e.m.orden:
            if n in e.fx or n == 'Pulpo' or n not in W: continue
            pa = e.padre[n]; k = e.SA.get(pa, 1.0); br_ = n.startswith('Br') and n[2] in 'DI'; o[n] = dict(r=W[pa].T @ W[n], t=(W[pa].T @ (pos[n] - pos[pa]))/k - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n] if not br_ else (S[n] if n.endswith('_0') else 1.0)
        for n in e.tonos:
            w = T.get(n[4], 0.0); x = lim((w*1.32 - e.sitio[n])/.32) if w < .999 else 1.0; o[n] = dict(s=.002 if x <= 0 else .935 + .065*x)
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o

def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Como el de actor.py, pero una acción arranca con los resortes tal como los deja el bucle de reposo del que sale (f.previo)."""
    k = max(2, int(round(T*fps))); dt = T/k/sub; res.reinicia(); out = []; e = res.a; bucle = nombre.endswith('_loop')
    if bucle:
        e.T = T
        for v in range(max(2, int(math.ceil(2.2/T)) + 1)):
            out = []
            for i in range(k*sub):
                u = ((i + 1)/(k*sub)*T) % T; o = res.paso(f(u), u, dt)
                if (i + 1) % sub == 0: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        def reposo(base, TB):          # deja los resortes como quedan en el segundo 0 de un bucle de reposo
            res.reinicia(); vu = 1 if TB > 4 else 2; kb = int(round(TB*fps))*sub*vu; e.T = TB; [res.paso(base(0.0), 0.0, TB*vu/kb) for _ in range(60)]
            for i in range(kb): u = ((i + 1)/kb*TB*vu) % TB; o = res.paso(base(u), u, TB*vu/kb)
            return o, e.Q.copy()
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF, QF = reposo(*fin) if fin and fin != pre else (None, None)
        if pre: o, q = reposo(*pre); oF, QF = (o, q) if fin == pre else (oF, QF)
        else: e.T = T; o = [res.paso(f(0.0), 0.0, dt) for i in range(int(.8/dt))][-1]
        e.T = T; out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T; res.meta = (lim((u - T + .22)/.22)**2*(3 - 2*lim((u - T + .22)/.22)), QF) if QF is not None and u > T - .22 else None; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        if oF is not None:          # lo que cuelga llega a donde lo espera el reposo
            for j in range(6):
                for g in res.gs:
                    for n in g['n']: out[-1 - j][n] = dict(out[-1 - j][n], r=mezcla_giro(out[-1 - j][n]['r'], oF[n]['r'], 1 - j/6))
    actor._sin_viajes(out, res.a.fx, bucle=bucle); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
