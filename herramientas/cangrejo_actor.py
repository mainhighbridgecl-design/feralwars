"""Actuación del Cangrejo boxeador: cuerpo, ocho patas que se plantan solas, dos brazos que buscan un punto y todo lo que lleva encima.

Una postura es un diccionario; lo que no se nombra queda en guardia:

    raiz=(x, y, z)  girar=(x, y, z)  eje        todo el cuerpo: se corre y gira alrededor de "eje" (por defecto, el centro)
    brazos = {'D': golpe(p, a, f), 'I': ...}    p: muñeca; a: hacia dónde apunta el guante; f: hacia dónde mira su cara. en='cuerpo' o 'mundo'
    pies   = {'D0': pie(...), ...}              corrimiento desde su lugar: x, y, z, talón y giro. Las no nombradas quedan plantadas
    guantes = {'D': (alto, ancho), ...}         se aplastan y se estiran; corona = cuánto abre los tentáculos; peina = hacia dónde se van
    cam = dict(...)                             el entrenador: gira=(x, y, z), cab=(x, y, z), brazoD, brazoI
    y todo lo de cangrejo.gesto(): mira, parp, ceno, bajo, feliz, abre, pup, equis, mareo, cejas, tallos, boca, lengua, caras
"""
import math
import numpy as np
from prismas import *
from leon_alba_clips import lleva
import cangrejo as C

X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
LADOS = (('D', 1), ('I', -1)); PATAS = [f'{l}{i}' for l in 'DI' for i in range(4)]
def pie(x=0.0, y=0.0, z=0.0, talon=0.0, giro_=0.0, en='mundo'): return dict(x=x, y=y, z=z, talon=talon, giro=giro_, en=en)
def golpe(p, a=(0, 1, .3), f=(0, 0, 1), en='mundo', codo=(1, -.55, -.35)): return dict(p=p, a=a, f=f, en=en, codo=codo)
GESTO = ('mira', 'parp', 'ceno', 'bajo', 'feliz', 'abre', 'pup', 'equis', 'mareo', 'cejas', 'tallos', 'boca', 'lengua', 'caras', 'ojog')
def con(b, **k): p = dict(b); p.update(k); return p


class Actor:
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.fx = [n for n in m.orden if n.startswith('Fx')]

    @staticmethod
    def _marco(d, lat): d = uni(d); l = uni(lat - d*np.dot(lat, d)); return np.column_stack([l, d, np.cross(l, d)])
    @staticmethod
    def _eje(a, f): a = uni(a); f = np.asarray(f, float); f = uni(f - a*np.dot(f, a)); return np.column_stack([np.cross(a, f), a, f])
    @staticmethod
    def _dos(S, T, a, b, polo, estira=1.15):
        """Coyuntura del medio para llegar de S a T con dos huesos; si no alcanza, se estiran un poco."""
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); k = min(estira, max(1.0, D/((a + b)*.985))); a, b = a*k, b*k; D = max(min(D, (a + b)*.9985), abs(a - b) + .012)
        x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = uni(polo - u*np.dot(polo, u)); return S + u*x + q*h, S + u*D

    def _pon(s, n, R=None, dt=(0, 0, 0)):
        pa = s.padre[n]; R = np.eye(3) if R is None else R; s.W[n] = s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa] + np.asarray(dt, float))

    def resolver(s, p):
        """Devuelve {pieza: transformación respecto de su madre}."""
        P, m = s.P, s.m; s.W, s.pos = {None: np.eye(3), 'Cangrejo': np.eye(3)}, {None: np.zeros(3), 'Cangrejo': np.zeros(3)}; W, pos = s.W, s.pos; o = {}
        g = C.gesto(m, **{k: p[k] for k in GESTO if k in p})
        R = giro(*p.get('girar', (0, 0, 0))); ej = np.asarray(C.CU if p.get('eje') is None else p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p.get('raiz', (0, 0, 0)), float) + ej + R @ (P['Cuerpo'] - ej); en = lambda q, e: np.asarray(q, float) if e == 'mundo' else pos['Cuerpo'] + R @ (np.asarray(q, float) - P['Cuerpo'])
        # ---- patas
        for n in PATAS:
            f = m.pie[n]; q = p.get('pies', {}).get(n) or pie(); H = pos['Cuerpo'] + R @ (f['cad'] - P['Cuerpo']); Rb = ry(math.radians(q['giro'])) @ eje_giro(np.cross(Y_, f['r']), math.radians(q['talon'])); bola = f['pie'] + f['r']*(.060 if q['talon'] >= 0 else -.045)
            T = bola + Rb @ (f['tob'] - bola) + V(q['x'], q['y'], q['z']); T, Rb = (T, Rb) if q['en'] == 'mundo' else (en(T, 'cuerpo'), R @ Rb)
            v1, v2 = f['rod'] - f['cad'], f['tob'] - f['rod']; fu = V(f['r'][0]*.4 + (1 if n[0] == 'D' else -1)*.8, 0, f['r'][2]*.4); E, F_ = s._dos(H, T, np.linalg.norm(v1), np.linalg.norm(v2), Y_*1.0 + fu*.62 + R @ (Y_*.4))
            l0, l1 = np.cross(v1, v2), np.cross(E - H, F_ - E); l1 = l1 if np.linalg.norm(l1) > 1e-6 else R @ l0
            W['Muslo' + n] = s._marco(E - H, l1) @ s._marco(v1, l0).T; pos['Muslo' + n] = H; W['Canilla' + n] = s._marco(F_ - E, l1) @ s._marco(v2, l0).T; pos['Canilla' + n] = E; W['Bota' + n] = Rb; pos['Bota' + n] = F_
        # ---- brazos
        for l, g_ in LADOS:
            hom, cod, mun, a0, f0 = C.BRAZO[l]; q = p.get('brazos', {}).get(l) or golpe(mun, a0, f0, 'cuerpo'); T = en(q['p'], q['en']); H = pos['Cuerpo'] + R @ (hom - P['Cuerpo']); v1, v2 = cod - hom, mun - cod
            falta = np.linalg.norm(T - H) - (np.linalg.norm(v1) + np.linalg.norm(v2)); H = H + uni(T - H)*min(.05, max(0, falta*.5)); c = np.asarray(q['codo'], float); E, F_ = s._dos(H, T, np.linalg.norm(v1), np.linalg.norm(v2), R @ np.array([g_*c[0], c[1], c[2]]))
            l0, l1 = np.cross(v1, v2), np.cross(E - H, F_ - E); W['Brazo' + l] = s._marco(E - H, l1) @ s._marco(v1, l0).T; pos['Brazo' + l] = H; W['Antebrazo' + l] = s._marco(F_ - E, l1) @ s._marco(v2, l0).T; pos['Antebrazo' + l] = E
            Rq = R if q['en'] == 'cuerpo' else np.eye(3); W['Pinza' + l] = Rq @ s._eje(q['a'], q['f']) @ s._eje(a0, f0).T; pos['Pinza' + l] = F_
            al, an = p.get('guantes', {}).get(l, (1.0, 1.0)); A = s._eje(a0, f0); g['Guante' + l] = dict(s=np.array([an, al, an])); d = np.asarray(p.get('peina', {}).get(l, (0, 0, 0)), float); d = W['Pinza' + l].T @ d
            for i in range(4): g[f'Tent{l}{i}'] = dict(r=lleva(uni(a0), uni(uni(a0) + d)))
            g['Corona' + l] = dict(s=p.get('corona', {}).get(l, 1.0), r=lleva(uni(a0), uni(uni(a0) + d*.5)))
        # ---- entrenador
        c = p.get('cam', {}); g['Camaron'] = dict(r=giro(*c.get('gira', (0, 0, 0))), t=c.get('sube', (0, 0, 0))); g['CamCabeza'] = dict(r=giro(*c.get('cab', (0, 0, 0))))
        for l in 'DI':
            if 'brazo' + l in c: g['CamBrazo' + l] = dict(r=giro(*c['brazo' + l]))
            if 'mano' + l in c: g['CamMano' + l] = dict(r=giro(*c['mano' + l]))
            if 'ant' + l in c: g['Antena' + l] = dict(r=giro(*c['ant' + l]))
        for n, v in p.get('piezas', {}).items(): g[n] = v
        if 'mundo' in c:          # el entrenador fuera de su picoroco: (lugar, giro) en el mundo
            Rp = R; q0 = pos['Cuerpo'] + R @ (P['Picoroco'] - P['Cuerpo']); g['Camaron'] = dict(r=Rp.T @ giro(*c['mundo'][1]), t=Rp.T @ (np.asarray(c['mundo'][0], float) - q0) - (P['Camaron'] - P['Picoroco']))
        for n in W:
            if n is None or n == 'Cangrejo': continue
            pa = s.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
        for n, v in g.items(): o[n] = {**o.get(n, {}), **v}
        for n in s.fx: o.setdefault(n, dict(s=.002))
        F = p.get('fx', {}); F = F(s) if callable(F) else F
        for n, v in F.items(): o[n] = dict(t=np.asarray(v.get('p', (0, -1, 0)), float) - P[n], r=v['g'] if isinstance(v.get('g'), np.ndarray) else giro(*v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        return o
