"""Motor de actuación para personajes de dos patas hechos con prismas.py (el primero: la Ardilla bellotera).

Un clip es una función pose(t) que devuelve un diccionario con lo que hace el cuerpo; lo que no se nombra queda como en BASE:

    raiz=(x, y, z)  girar=(x, y, z)  eje=(0, .42, 0)   todo el cuerpo: se corre y gira alrededor de "eje" (saltos, volteretas, caídas)
    aplasta = 1.0                                       alto del cuerpo: < 1 se aplasta, > 1 se estira (conserva el volumen)
    cad, cadg / pecho / cab, cabp                       cadera (corre, gira) · pecho (gira) · cabeza (gira, corre)
    pies  = {'D': pie(...), 'I': ...}                   se plantan donde uno dice; talon levanta el talón (negativo: la punta)
    manos = {'D': mano(...), 'I': ...}                  la muñeca va al punto p, medido en la pose de reposo del espacio "en"
    bellota, honda                                      lugar(...) o [(peso, lugar), (peso, lugar)] para pasar de uno a otro
    mira=(x, y)  parp=(D, I)  ceno  bajo  feliz  pup  equis  mareo   ojos: hacia dónde mira, párpados, enojo, sonrisa, pupila, X, espiral
    cejas=((alto, enojo), (alto, enojo))  boca  lengua  cach=(D, I)  orejas=((atras, abre), ...)
    cola=dict(sube, lado, enrolla, tuerce, onda, fase)  esponja  colaf   la cola; esponja la eriza; colaf = fuerza (0 floja, 1 firme)
    gusano, bandera, bicho, carita, gorro, fx           acompañantes, carita de la bellota, casco y efectos sueltos

Grados para los giros (x positivo = hacia adelante/abajo, y = hacia la izquierda del que mira, z = ladeo). Medidas en bloques.
Los resortes (cola, orejas, hojas, pluma, bolso, cartel, panza, cachetes, casco) se simulan encima, así nada se mueve como robot.
"""
import math
import numpy as np
from prismas import *
from leon_alba_clips import mezcla_giro, lleva

TAU = 2*math.pi; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))
def campana(t, c, a): return math.cos(math.pi*.5*(t - c)/a)**2 if abs(t - c) < a else 0.0
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))
def sube(t, a, b): return suave((t - a)/(b - a)) if b > a else float(t >= a)
def pulso(t, a, b, c, d): return sube(t, a, b)*(1 - sube(t, c, d))          # entra entre a y b, sale entre c y d

FORMA = dict(s=lambda u: u*u*(3 - 2*u), l=lambda u: u, a=lambda u: u**2.4, d=lambda u: 1 - (1 - u)**2.6, r=lambda u: 1 + 2.7*(u - 1)**3 + 1.7*(u - 1)**2, R=lambda u: 1 - math.exp(-5.5*u)*math.cos(11*u)*(1 - u**6), p=lambda u: 0.0)
def ks(t, *K):
    """Claves con carácter: (t, valor[, forma]); la forma es la del tramo que llega a esa clave: s suave, l pareja, a acelera,
    d frena, r se pasa y vuelve, R rebota varias veces, p salta de golpe."""
    if t <= K[0][0]: return np.asarray(K[0][1], float)*1.0
    for a, b in zip(K, K[1:]):
        if t < b[0]: u = FORMA[b[2] if len(b) > 2 else 's']((t - a[0])/(b[0] - a[0])); return np.asarray(a[1], float)*(1 - u) + np.asarray(b[1], float)*u
    return np.asarray(K[-1][1], float)*1.0

def pie(x=0.0, y=0.0, z=0.0, talon=0.0, giro_=0.0, ladeo=0.0, en='mundo'): return dict(x=x, y=y, z=z, talon=talon, giro=giro_, ladeo=ladeo, en=en)
def mano(p, en='pecho', g=None, gl=(0, 0, 0), codo=(1, -.55, -.75)): return dict(p=p, en=en, g=g, gl=gl, codo=codo)
def lugar(en, p=(0, 0, 0), g=(0, 0, 0), s=1.0): return dict(en=en, p=p, g=g, s=s)
def palma(s, dedos, cara):
    """Giro de una mano: hacia dónde apuntan los dedos y hacia dónde mira la palma. s = 1 (D) o -1 (I)."""
    f = uni(dedos); p = np.asarray(cara, float); p = uni(p - f*np.dot(f, p)); A = np.column_stack([f, p, np.cross(f, p)]); B = np.column_stack([Z_, -s*X_, np.cross(Z_, -s*X_)]); return A @ B.T
def _lista(L):
    L = [(1.0, L)] if isinstance(L, dict) else [q for q in L if q[0] > 1e-4]; t = sum(q[0] for q in L); return [(w/t, q) for w, q in L]
def cadena(t, A, *pasos):
    """Pasa de un lugar (o una mano) a otro: cadena(t, A, (desde, hasta, B), (desde, hasta, C)...)."""
    for a, b, B in reversed(pasos):
        if t >= b: return B if isinstance(B, dict) else B
        if t > a:
            i = [q[2] is B for q in pasos].index(True); ant = pasos[i - 1][2] if i else A; w = suave((t - a)/(b - a)); return [(q[0]*(1 - w), q[1]) for q in _lista(ant)] + [(q[0]*w, q[1]) for q in _lista(B)]
    return A
def mat(g): return g if isinstance(g, np.ndarray) and g.shape == (3, 3) else giro(*g)

CONV = 13.0          # los ojos apuntan hacia los lados: esto los hace mirar al frente
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .42, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)),
            pies=dict(D=pie(), I=pie()), manos=None, bellota=None, honda=None, tiro=None, mira=(0, 0), parp=(0, 0), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0,
            cejas=((0, 0), (0, 0)), boca=0.0, lengua=0.0, cach=(1, 1), orejas=((0, 0), (0, 0)), cola=dict(), esponja=1.0, colaf=1.0, gorro=(0, 0, 0, 0), gorrog=(0, 0, 0), gorros=1.0, casco=None, gusano=0.0, bandera=0.0, bicho=None,
            carita='A', fx={}, viento=0.0, ritmo=dict(gusano=6.0, bandera=11.0, lengua=9.0, mareo=7.5))          # ritmo: vueltas por segundo en radianes (en los bucles, que calcen)
COLA0 = dict(sube=0.0, lado=0.0, ladea=0.0, enrolla=0.0, tuerce=0.0, onda=5.0, fase=0.0, punta=0.0, forma=None, peso=1.0, en='Cadera')

def con(b=None, **k): p = dict(BASE if b is None else b); p.update(k); return p


class Actor:
    """Resuelve la postura completa. Todo se calcula en el mundo (W = giro, pos = lugar del pivote) y al final se pasa a cada madre."""
    def __init__(s, m, angulo=dict(arriba=33.0, abajo=-52.0), alto=1.12):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = angulo, alto; P = s.P
        s.nc = len([n for n in m.orden if n.startswith('Cola') and n[4:].isdigit()]); s.fx = [n for n in m.orden if n.startswith('Fx')]
        s.vcola = [P[f'Cola{i + 1}'] - P[f'Cola{i}'] for i in range(s.nc - 1)]; s.vcola.append(m.punta_cola - P[f'Cola{s.nc - 1}'])
        s.bola = {l: V(g*.112, 0, .095) for l, g in (('D', 1), ('I', -1))}; s.taco = {l: V(g*.104, 0, -.070) for l, g in (('D', 1), ('I', -1))}
        P['cola'] = P[f'Cola{s.nc - 1}'].copy(); s.ant = {}
        s.palma = {l: P['Mano' + l] + V(-g*.003, 0, .029) for l, g in (('D', 1), ('I', -1))}          # centro de la palma en reposo

    @staticmethod
    def _marco(d, lat): d = uni(d); l = uni(lat - d*np.dot(lat, d)); return np.column_stack([l, d, np.cross(l, d)])

    @staticmethod
    def _dos(S, T, a, b, polo, estira=1.22):
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); k = lim(D/((a + b)*.985), 1.0, estira); a, b = a*k, b*k; D = min(D, (a + b)*.9985); D = max(D, abs(a - b) + .012)
        x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = uni(polo - u*np.dot(polo, u)); return S + u*x + q*h, S + u*D

    # ---- espacios
    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'bellota': return s.bR, lambda p: s.bp + s.bR @ np.asarray(p, float)
        n = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', D='ManoD', I='ManoI', gorro='Gorro').get(en, en); q = P[n]
        if n in W: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho']))
        if en in 'DI': c = s.palma[en]; return R, lambda p: o + R @ (c - q + np.asarray(p, float))          # medido desde el centro de la palma
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    def _lugar(s, L):
        """Mezcla de uno o varios lugares: devuelve (punto, giro, escala)."""
        L = _lista(L); tot = 1.0; p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L:
            Rw, f = s._en(l['en']); w = w/tot; p = p + f(l['p'])*w; e += l['s']*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e

    def _pon(s, n, R, dt=(0, 0, 0)):
        pa = s.padre[n]; s.W[n] = s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa] + np.asarray(dt, float))

    # ---- postura
    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S = {None: np.eye(3), 'Ardilla': np.eye(3)}, {None: np.zeros(3), 'Ardilla': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); S['Panza'] = np.array([1 + .022*b, 1 + .010*b, 1 + .034*b]); S['Torso'] = np.array([1 + .026*b, 1 + .014*b, 1 + .040*b])
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=8*math.sin(t*p['ritmo']['lengua']))); S['Lengua'] = np.ones(3)*max(.002, p['lengua'])
        for i, l in enumerate('DI'): s._pon('Cachete' + l, np.eye(3)); c = p['cach'][i]; S['Cachete' + l] = np.array([c, 1 + (c - 1)*.8, c])
        s._ojos(p, t); s._piernas(p)
        # ---- bellota y brazos: si la bellota no depende de las manos se ubica antes y las manos la buscan
        # las manos la buscan a ella y a veces ella depende de las manos o de la cola: para eso vale el lugar del instante anterior
        s.B = B = _lista(p['bellota']); s.bp, s.bR, s.bs = s._lugar(B)
        for l in 'DI': s._brazo(p, l); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        if any(l['en'] in ('D', 'I') for _, l in B): s.bp, s.bR, s.bs = s._lugar(B)
        s._honda(p)
        # ---- casco y lo que lleva puesto
        h = s.m.casco; dx = p['gorro']; s._pon('Gorro', giro(*p['gorrog']), h['e']*(dx[3]) + np.array(dx[:3], float))
        S['Gorro'] = np.ones(3)*p['gorros']
        if p['casco'] is not None: q, Rq, e = s._lugar(p['casco']); W['Gorro'], pos['Gorro'] = Rq, q
        for n in ('Pluma', 'Bufanda', 'HojaA', 'HojaB', 'Bandolera', 'Nuez', 'TapaNuez') + tuple(n for n in s.m.orden if n.startswith('Falda')): s._pon(n, np.eye(3))
        for i, l in enumerate('DI'):
            g_ = 1 if l == 'D' else -1; a, o = p['orejas'][i]; s._pon('Oreja' + l, giro(x=-a, z=-g_*o)); q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g_*math.radians(an)), q['alt']*dy)
        g = p['gusano']; s._pon('Gusano', giro(z=14*math.sin(t*p['ritmo']['gusano']), y=16*math.sin(t*p['ritmo']['gusano'] + 1.1))); S['Gusano'] = np.array([1, 1, 1])*max(.002, g); s._pon('Banderita', np.eye(3)); W['Banderita'] = rz(math.radians(24*math.sin(t*p['ritmo']['bandera']))) @ lleva(W['Gusano'] @ s.m.asta, Y_) @ W['Gusano']; S['Banderita'] = np.ones(3)*max(.002, p['bandera'])
        for c in 'ABC': S['Cara' + c] = np.ones(3)*(1.0 if p['carita'] == c else .002)
        return s

    def _ojos(s, p, t):
        W, S = s.W, s.S; mx, my = p['mira']
        for i, l in enumerate('DI'):
            q = s.m.ojo[l]; g = q['s']; G = lambda a: eje_giro(q['S'], -math.radians(a)); a = p['abre']; s._pon('Ojo' + l, np.eye(3)); S['Ojo' + l] = np.array([a, s.alto*a, a]); mm = p['mira'] if np.ndim(p['mira'][0]) == 0 else p['mira'][i]
            s._pon('Globo' + l, giro(y=lim(mm[0] - g*CONV, -46, 46)) @ G(lim(mm[1], -26, 26))); s._pon('Pupila' + l, np.eye(3)); S['Pupila' + l] = np.ones(3)*p['pup']; f = p['feliz'][i]
            up = s.ang['arriba'] + (-40 - s.ang['arriba'])*p['parp'][i]; lo = s.ang['abajo'] + (26 - s.ang['abajo'])*p['bajo'][i]*.55; up = up*(1 - f) - 74*f; lo = min(lo, up - 1)
            s._pon('Parpado' + l, eje_giro(q['e'], g*math.radians(p['ceno'][i]*(1 - f))) @ G(up)); s._pon('Bajo' + l, G(max(lo, -76*f - (42*p['parp'][i] + 60*(1 - p['parp'][i]))*(1 - f)))); s._pon('Risa' + l, np.eye(3)); S['Risa' + l] = np.ones(3)*max(.002, lim(f*2.5 - 1.5))
            s._pon('Equis' + l, np.eye(3)); S['Equis' + l] = np.ones(3)*max(.002, p['equis']); s._pon('Mareo' + l, eje_giro(q['e'], g*t*p['ritmo']['mareo'])); S['Mareo' + l] = np.ones(3)*max(.002, p['mareo'])

    def _piernas(s, p):
        P, W, pos = s.P, s.W, s.pos
        for l, g in (('D', 1), ('I', -1)):
            q = p['pies'][l]; ta = q['talon']; piv = s.bola[l] if ta >= 0 else s.taco[l]; Rp = giro(ta, q['giro'], q['ladeo']); a = piv + np.array([q['x'], q['y'], q['z']]) + Rp @ (P['Pie' + l] - piv)
            if q['en'] == 'mundo': Rf, T = Rp, a
            else: Rw, f = s._en(q['en']); Rf, T = Rw @ Rp, f(a)
            H = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera']); v1, v2 = P['Pantorrilla' + l] - P['Muslo' + l], P['Pie' + l] - P['Pantorrilla' + l]; lat = W['Cadera'] @ X_
            E, F = s._dos(H, T, np.linalg.norm(v1), np.linalg.norm(v2), Rf @ np.array([0, .25, .6]) + W['Cadera'] @ np.array([g*.22, .1, .9]), 1.12)
            W['Muslo' + l] = s._marco(E - H, lat) @ s._marco(v1, X_).T; pos['Muslo' + l] = H; W['Pantorrilla' + l] = s._marco(F - E, lat) @ s._marco(v2, X_).T; pos['Pantorrilla' + l] = E; W['Pie' + l] = Rf; pos['Pie' + l] = F

    def _brazo(s, p, l):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = _lista(p['manos'][l]); T, c = np.zeros(3), np.zeros(3)
        for w, q in Q: T = T + s._en(q['en'])[1](q['p'])*w; c = c + np.asarray(q['codo'], float)*w
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float))
        v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2); fal = np.linalg.norm(T - Hr) - (la + lb)*.94
        H = Hr + uni(T - Hr)*lim(fal*.6, 0, .040)          # el hombro acompaña cuando la mano va lejos
        E, F = s._dos(H, T, la, lb, W['Pecho'] @ np.array([g*c[0], c[1], c[2]])); lat = W['Pecho'] @ X_
        W['Brazo' + l] = s._marco(E - H, lat) @ s._marco(v1, X_).T; pos['Brazo' + l] = H; Rb = s._marco(F - E, lat) @ s._marco(v2, X_).T; W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for w, q in Q: Ri = (Rb if q['g'] is None else s._en(q['en'])[0] @ mat(q['g'])) @ giro(*q['gl']); ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F

    def _honda(s, p):
        W, pos, P, h = s.W, s.pos, s.P, s.m.honda
        if p['honda'] is None: s._pon('Resortera', np.eye(3))
        else: q, R, e = s._lugar(p['honda']); W['Resortera'], pos['Resortera'] = R, q
        R, o = W['Resortera'], pos['Resortera']; g = h['g']; floja = o + R @ V(0, .092, -.050); T = p['tiro']
        if T is None: b, Rb = floja, R @ giro(x=-50)
        else:
            w, l = T; q, Rq, e = s._lugar(l); b = floja*(1 - w) + q*w; d = o + R @ V(0, .182, 0) - b; Rb = np.column_stack([R @ X_, np.cross(uni(d), uni(R @ X_)), uni(d)]) if w > .3 and np.linalg.norm(d) > .02 else R @ giro(x=-50*(1 - w))
        W['Badana'], pos['Badana'] = Rb, b
        for i in range(2):
            a = o + R @ (h['puntas'][i] - g); c = b + Rb @ V((.026 if i == 0 else -.026), 0, 0); d = c - a; L = float(np.linalg.norm(d)); W[f'Liga{i}'] = lleva(R @ -Z_, d) @ R; pos[f'Liga{i}'] = a; q = max(.35, min(1.25, (h['largo']/L)**.6)); s.S[f'Liga{i}'] = np.array([q, q, L/h['largo']])

    def _cola(s, p, t):
        """Giros que pide el clip para cada tramo (todavía sin inercia): devuelve los puntos de la cadena y su giro."""
        c = dict(COLA0); c.update(p['cola']); n = s.nc; A = s.W['Cadera'] @ giro(x=c['sube'], y=c['lado'], z=c['ladea']); x = s.pos['Cadera'] + s.W['Cadera'] @ (s.P['Cola0'] - s.P['Cadera']); pts, Rs = [x], []
        for i in range(n):
            k = i/(n - 1); en = c['enrolla']; en = en(k) if callable(en) else en; tu = c['tuerce']; tu = tu(k) if callable(tu) else tu; on = c['onda']*(.35 + k)
            if i: A = A @ giro(x=en + on*.30*math.sin(TAU*(2*c['fase'] - k*.7)) + (c['punta'] if i >= n - 2 else 0), y=tu + on*math.sin(TAU*(c['fase'] - k*.62)))
            B = A
            if c['forma'] is not None and c['peso'] > 0:          # forma exacta: (rumbo, altura) en grados de cada tramo; rumbo 0 = atrás, + = hacia la izquierda (I)
                yw, el = c['forma'](k); v = s.vcola[i]; el0 = math.degrees(math.atan2(v[1], -v[2])); w_ = on*math.sin(TAU*(c['fase'] - k*.62)); F_ = (s.W[c['en']] if c['en'] else np.eye(3)) @ giro(y=yw + w_) @ giro(x=el - el0); B = mezcla_giro(A, F_, c['peso'])
            Rs.append(B); x = x + B @ s.vcola[i]; pts.append(x)
        return pts, Rs


class Resortes:
    """Lo que cuelga: cada pieza es una punta de masa atada a su giro; se atrasa, se pasa de largo, cae con su peso y no baja del piso."""
    DT = 1/240
    def __init__(s, a, lista, cola=(5.2, .50)):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso, r in lista:
            q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso, r))
        n, v, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float)
        s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)); s.hz, s.ze = cola; s.reinicia()
    def reinicia(s): s.a.ant = {}; s.g['q'] = None; s.cq = None; s.r1 = {}

    def _paso(s, g, Wp, x, R, viento, dt):
        Wt = np.einsum('nij,njk->nik', Wp, R); d = np.einsum('nij,nj->ni', Wt, g['v']); qt = x + d
        if g['q'] is None: g['q'], g['u'], g['q0'] = qt.copy(), np.zeros_like(qt), qt.copy()
        ut = (qt - g['q0'])/dt; g['q0'] = qt.copy(); G = np.array([0, -9.0, 0]); pe = (G - np.einsum('nij,j->ni', Wt, G))*g['peso'][:, None]
        a = (qt - g['q'])*g['k'][:, None] + (ut - g['u'])*g['c'][:, None] + (viento - g['u'])*g['aire'][:, None] + pe
        u = g['u'] + a*dt; q = g['q'] + u*dt; w = q - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]
        dn, wn = d/g['L'][:, None], w/g['L'][:, None]; co = np.clip((dn*wn).sum(1), -1, 1); an = np.arccos(co); ma = an > g['lim']
        if ma.any(): ej = wn - dn*co[:, None]; ej /= np.maximum(1e-9, np.linalg.norm(ej, axis=1, keepdims=True)); w[ma] = ((dn*np.cos(g['lim'])[:, None] + ej*np.sin(g['lim'])[:, None])*g['L'][:, None])[ma]
        q2 = x + w; b = q2[:, 1] < g['r']
        if b.any(): q2[b, 1] = g['r'][b]; w = q2 - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]; q2 = x + w
        g['u'] = (q2 - g['q'])/dt; g['u'][b] *= .7; g['q'] = q2; return [lleva(d[i], w[i]) @ Wt[i] for i in range(len(w))]

    def _uno(s, n, y, hz, ze, gana, a, b, dt, ny):
        """Resorte de una sola dirección (panza, cachetes, casco): se mueve con la aceleración vertical del cuerpo."""
        q = s.r1.setdefault(n, dict(y0=y, v0=0.0, x=0.0, u=0.0)); v = (y - q['y0'])/dt; ac = float(np.clip((v - q['v0'])/dt, -90, 90)); q['y0'], q['v0'] = y, v; om = TAU*hz
        for _ in range(ny): h = dt/ny; q['u'] += (-om*om*q['x'] - 2*ze*om*q['u'] - gana*ac)*h; x = q['x'] + q['u']*h; q['u'] *= 1.0 if a < x < b else -.2; q['x'] = lim(x, a, b)
        return q['x']

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny; fz = 1.0
        # ---- cola: cada coyuntura busca su lugar, más floja hacia la punta; el largo se conserva
        X, Rs = e._cola(p, t); n = e.nc; f_ = max(.02, p['colaf']); esp = p['esponja']; G = np.array([0, -9.0, 0])
        if s.cq is None: s.cq = [x.copy() for x in X[1:]]; s.c0 = [x.copy() for x in X[1:]]; s.cu = [np.zeros(3)]*n
        ut = [(X[i + 1] - s.c0[i])/dt for i in range(n)]; s.c0 = [x.copy() for x in X[1:]]
        cc = pos['Cabeza'] + W['Cabeza'] @ (e.m.cabeza_c - P['Cabeza']); rc = p.get('choque', .30)          # la cola no atraviesa la cabeza
        for _ in range(ny):
            ant = X[0]; du = uni(Rs[0] @ e.vcola[0])
            for i in range(n):
                k = i/(n - 1); om = TAU*(s.hz*(1 - .42*k)); q, u = s.cq[i], s.cu[i]; L = float(np.linalg.norm(e.vcola[i])); r = .135*esp*(1 - .35*abs(k - .5)*2)*p['cola'].get('suelo', 1.0)
                u = u + ((X[i + 1] - q)*om*om*f_ + (ut[i] - u)*2*s.ze*om*math.sqrt(f_) + (vi - u)*(.8 + 3*(1 - f_)) + G*(1 - f_)*1.4)*h; q2 = q + u*h; d = uni(q2 - ant); co = float(np.dot(d, du)); lm = .95
                if co < math.cos(lm): ej = uni(d - du*co); d = du*math.cos(lm) + ej*math.sin(lm)
                q2 = ant + d*L; w = q2 - cc; dw = float(np.linalg.norm(w))
                if dw < rc: q2 = cc + w/max(dw, 1e-6)*rc; q2 = ant + uni(q2 - ant)*L
                if q2[1] < r: y = max(-L*.98, min(L*.98, r - ant[1])); ho = np.array([d[0], 0, d[2]]); hn = np.linalg.norm(ho); q2 = ant + np.array([0, y, 0]) + (ho/hn if hn > 1e-6 else np.array([0, 0, -1.0]))*math.sqrt(L*L - y*y); s.cu[i] = (q2 - q)/h*np.array([.8, 0, .8])
                else: s.cu[i] = (q2 - q)/h
                s.cq[i] = q2; du = uni(q2 - ant); ant = q2
        ant = X[0]
        for i in range(n): nm = f'Cola{i}'; W[nm] = lleva(Rs[i] @ e.vcola[i], s.cq[i] - ant) @ Rs[i]; pos[nm] = ant; S[nm] = np.ones(3)*(1 + (esp - 1)*(.55 + .45*math.sin(math.pi*min(1, (i + 1)/n)))); ant = s.cq[i]
        e._pon('Cartel', np.eye(3)); S['Cartel'] = 1/S['Cola4']
        # ---- la bellota que sostiene con la cola se ubica recién ahora
        W['cola'], pos['cola'] = W[f'Cola{n - 1}'], pos[f'Cola{n - 1}']; e.ant['cola'] = (W['cola'], pos['cola'])
        if any(l['en'] == 'cola' for _, l in e.B): e.bp, e.bR, e.bs = e._lugar(e.B)
        W['Bellota'], pos['Bellota'] = e.bR, e.bp; S['Bellota'] = np.ones(3)*max(.002, e.bs)
        for c in 'ABC': e._pon('Cara' + c, np.eye(3))
        # ---- casco: salta un poco cuando el cuerpo frena de golpe; panza y cachetes rebotan
        if p['casco'] is None: y = s._uno('casco', float(pos['Gorro'][1]), 5.0, .38, .10, 0, .05, dt, ny); pos['Gorro'] = pos['Gorro'] + W['Gorro'] @ e.m.casco['e']*y
        y = s._uno('panza', float(pos['Cadera'][1]), 4.2, .28, .32, -.030, .030, dt, ny); S['Panza'] = S['Panza']*np.array([1 - y*3.2, 1 + y*3.4, 1 - y*3.2]); pos['Panza'] = pos['Panza'] + np.array([0, y*.5, 0])
        y = s._uno('cach', float(pos['Cabeza'][1]), 5.4, .24, .34, -.022, .022, dt, ny)
        for l in 'DI': pos['Cachete' + l] = pos['Cachete' + l] + W['Cabeza'] @ np.array([0, y, 0]); S['Cachete' + l] = S['Cachete' + l]*np.array([1 - y*3, 1 + y*3, 1 - y*3])
        # ---- hojas, orejas, pluma, bolso, cartel
        g = s.g; e._pon('Pluma', np.eye(3)); base = {k: W[k].copy() for k in g['n']}; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ base[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        e._pon('TapaNuez', W[pad['TapaNuez']].T @ W['TapaNuez'] if 'TapaNuez' in g['n'] else np.eye(3))
        # ---- mariquita: en el casco, o donde diga el clip
        bi = p['bicho']; ala = 0.0
        if bi is None or 'p' not in bi:
            e._pon('Mariquita', eje_giro(e.m.bicho['n'], math.radians((bi or {}).get('giro', 0))), (bi or {}).get('dt', (0, 0, 0)))
        else: w = bi.get('w', 1.0); e._pon('Mariquita', np.eye(3)); q, Rq = pos['Mariquita'].copy(), W['Mariquita'].copy(); L_ = e._lugar(bi['p'] if isinstance(bi['p'], (dict, list)) else lugar('mundo', bi['p'], bi.get('g', (0, 0, 0)))); pos['Mariquita'] = q*(1 - w) + L_[0]*w; W['Mariquita'] = mezcla_giro(Rq, L_[1], w); ala = bi.get('ala', 0.0)
        nb, fb = e.m.bicho['n'], e.m.bicho['f']
        for l, g_ in (('D', 1), ('I', -1)): vib = ala*(1 + .30*math.sin(t*150)); e._pon('Elitro' + l, eje_giro(nb, g_*math.radians(-52*vib)) @ eje_giro(fb, g_*math.radians(-34*vib)))
        return s._salida(p, t)

    def _salida(s, p, t):
        """Pasa todo del mundo a cada madre, con el aplaste del cuerpo para lo que va suelto pero lo toca."""
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; Rc, c = W['Cuerpo'], pos['Cuerpo']; o = {}
        if p['bellota'] is not None:
            B = e.B; en_cuerpo = sum(w for w, l in B if l['en'] != 'mundo')/max(1e-6, sum(w for w, l in B)); q = pos['Bellota']; q2 = c + Rc @ (e.sq*(Rc.T @ (q - c))); pos['Bellota'] = q*(1 - en_cuerpo) + q2*en_cuerpo
        for n in e.m.orden:
            if n in e.fx or n == 'Ardilla' or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items():
            q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o


def _sin_viajes(out, piezas, bucle, salto=.45):
    """Los efectos aparecen y se van en su sitio: mientras están escondidos esperan donde van a salir (si no, el motor los hace viajar
    desde su escondite entre un cuadro y otro). Si uno se reutiliza en otro lugar, se esconde en el cambio."""
    N = len(out) - (1 if bucle else 0); ve = lambda o: float(np.max(o.get('s', 1.0))) > .004
    for n in piezas:
        F = [dict(out[i][n]) for i in range(N)]; vis = [ve(o) for o in F]
        if not any(vis): continue
        for i in range(N - (0 if bucle else 1)):
            j = (i + 1) % N
            if vis[i] and vis[j] and np.linalg.norm(np.asarray(F[i]['t']) - F[j]['t']) > salto: F[i]['s'] = .002; F[j]['s'] = .002
        V_ = [ve(o) for o in F]; G = [dict(o) for o in F]
        for i in range(N):
            if 't' in F[i] and vis[i]: continue
            a = b = None
            for q in range(1, N):
                j, k = i + q, i - q
                if a is None and (bucle or j < N) and vis[j % N]: a = (q, j % N)
                if b is None and (bucle or k >= 0) and vis[k % N]: b = (q, k % N)
                if a or b: break
            c = a or b
            if c: G[i]['t'], G[i]['r'] = F[c[1]]['t'], F[c[1]]['r']
        for i in range(N): out[i][n] = G[i]
    if bucle: out[-1] = out[0]

def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Simula el clip entero (los bucles, varias vueltas para que calcen) y lo deja listo para escribir."""
    k = max(2, int(round(T*fps))); dt = T/k/sub; res.reinicia(); out = []
    if nombre.endswith('_loop'):
        for v in range(max(2, int(math.ceil(2.2/T)) + 1)):
            out = []
            for i in range(k*sub):
                u = ((i + 1)/(k*sub)*T) % T; o = res.paso(f(u), u, dt)
                if (i + 1) % sub == 0: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        for i in range(int(.8/dt)): o = res.paso(f(0.0), 0.0, dt)
        out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
    _sin_viajes(out, res.a.fx, bucle=nombre.endswith('_loop')); Tr = k/fps          # la duración calza justo con los cuadros
    m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)


# ------------------------------------------------------------------------------ efectos facetados
def polvo(t, t0, c, n0, cuantos, abre=.32, tam=1.0, dura=.55, alto=.10, semi=0, dire=None):
    """Bolitas de polvo que salen en ronda y se achican. n0: primera pieza FxPolvo que usa."""
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(cuantos):
        a = TAU*((i + .5)/cuantos + .13*semi) + .4*math.sin(i*7.1 + semi); d = V(math.sin(a), 0, math.cos(a)) if dire is None else uni(np.asarray(dire, float) + V(math.sin(a), .2, math.cos(a))*.55); q = 1 - (1 - u)**2.4; e = math.sin(math.pi*min(1, .12 + .88*u**.62))*(1 - u**3)*tam*(.75 + .5*((i*37) % 10)/10)
        out[f'FxPolvo{n0 + i}'] = dict(p=np.asarray(c, float) + d*abre*(.35 + .65*q)*(.8 + .4*((i*53) % 10)/10) + V(0, .035*tam + alto*q*(.6 + .8*((i*29) % 10)/10), 0), g=(u*90 + i*50, i*70, u*60), s=max(.002, e))
    return out

def estrella(t, t0, c, n, tam=1.0, dura=.26, g=(0, 0, 0), vuelta=70):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    e = (1 - (1 - min(1, u/.32))**3)*(1 - suave((u - .45)/.55)); return {f'FxEstrella{n}': dict(p=c, g=mat(g) @ rz(math.radians(vuelta*u)), s=max(.002, e*tam))}

def vuela(t, t0, p0, v0, g=9.0, rebota=.42, piso=.05, giro_=(500, 200, 0), roce=.55, hasta=None, apaga=None):
    """Objeto que vuela, rebota en el piso y se queda quieto. Devuelve (posición, giro) o None antes de t0."""
    if t < t0: return None
    x, v = np.asarray(p0, float).copy(), np.asarray(v0, float).copy(); T = t - t0; h = 1/240; a = 0.0; w = 1.0; k = 0.0
    while k < T:
        v[1] -= g*h; x = x + v*h; a += h*w; k += h
        if x[1] < piso:
            x[1] = piso
            if v[1] < -.35: v = np.array([v[0]*roce, -v[1]*rebota, v[2]*roce]); w *= .6
            else: v = np.array([v[0]*(1 - 3.5*h), 0.0, v[2]*(1 - 3.5*h)]); w = min(w, math.hypot(v[0], v[2])*1.6)
    return x, giro(giro_[0]*a, giro_[1]*a, giro_[2]*a)

def cae(t, t0, p0, v0, final=(0, 0, 0), piso=.05, tarda=.9, **k):
    """Como vuela(), pero al ir frenando se acomoda en el giro "final". Devuelve (posición, giro)."""
    x, R = vuela(max(t, t0 + 1e-4), t0, p0, v0, piso=piso, **k); return x, mezcla_giro(R, mat(final), sube(t, t0 + tarda*.45, t0 + tarda))
