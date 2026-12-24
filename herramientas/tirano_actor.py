"""Motor de actuación del Cocodrilo tirano: el de la ardilla (actor.py) con lo que necesita un rey con cola, capa, cetro y dos pajes.

Lo que cambia respecto de actor.py:
    cuello=(x, y, z)  papada            el cuello gira aparte; papada infla el buche (0 = normal, 1 = rugido)
    dedos={'D': (dedos, índice, pulgar), 'I': ...}      0 = abierta, 1 = cerrada, por separado (puño, señalar, pulgar abajo)
    cetro=lugar(...) o mezcla de lugares                el remo manda y las manos lo siguen con toma(h): agarran el palo a h bloques del centro
    corona=None | lugar(...)  coronag=(x, y, z)  coronap=(x, y, z)   en la cabeza (con lo torcida que esté) o suelta; coronas = tamaño
    cola=dict(sube, lado, enrolla, tuerce, onda, fase, forma, peso)  colaf   como la ardilla, pero gruesa y pesada: golpea el piso
    pajes={'A': paje(...), 'B': paje(...)}              los sapos: llevan la cola (siguen a la coyuntura que les toca) o van donde diga lugar
    caracola=None | lugar(...)                          la corneta del heraldo (colgada en su espalda o en la boca)
Los resortes mueven capa (tres filas de hojas encadenadas), medalla, llave, anzuelo y jaula. Todo lo demás es igual que en actor.py.
"""
import math
import numpy as np
from prismas import *
import actor
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, hornear, mezcla_giro, lleva)

BASE = dict(actor.BASE); BASE.update(cuello=(0, 0, 0), papada=0.0, dedos=dict(D=(.95, .95, .8), I=(.35, .25, .25)), cetro=None, corona=None, coronag=(0, 0, 0), coronap=(0, 0, 0), coronas=1.0, cola=dict(), pajes=dict(A=dict(), B=dict()), caracola=None, jaula_vacia=0.0, eje=(0, .6, 0))
for k in ('bellota', 'honda', 'tiro', 'cach', 'esponja', 'gorro', 'gorrog', 'gorros', 'casco', 'gusano', 'bandera', 'bicho', 'carita', 'orejas'): BASE.pop(k, None)
BASE['ritmo'] = dict(lengua=9.0, mareo=7.5, bichos=TAU/2.4)
PAJE0 = dict(lugar=None, w=1.0, alza=1.0, brazos=None, mira=(0, 0), ladea=0.0, salta=0.0, aplasta=1.0, boca=0.0, cierra=0.0, paso=None, giro=0.0, inclina=0.0, corre=(0, 0, 0), zancada=26.0, temblor=0.0)
CARGA = dict(A=6.55, B=4.0)          # qué coyuntura de la cola sostiene cada sapo
def paje(**k):
    for a in k: assert a in PAJE0, a
    return k
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE or a == 'final', a
    p.update(k); return p
def toma(h=0.0, yaw=0.0, codo=(1, -.55, -.75), gl=(0, 0, 0), dado=False):
    """Mano que agarra el remo a h bloques del centro de la empuñadura; yaw = desde dónde llega; dado: la mano al revés (pulgar abajo)."""
    return dict(toma=h, yaw=yaw, codo=codo, gl=gl, dado=dado, en=None, p=None, g=None)


class Tirano(actor.Actor):
    def __init__(s, m, angulo=None, alto=1.10):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang = angulo or dict(m.angulo); s.alto = alto; P = s.P
        s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.bola = {l: m.pies[l]['bola'] for l in 'DI'}; s.taco = {l: m.pies[l]['taco'] for l in 'DI'}; s.palma = {l: m.mano[l]['c'].copy() for l in 'DI'}
        s.nc = 8; s.vcola = [P[f'Cola{i + 1}'] - P[f'Cola{i}'] for i in range(s.nc - 1)]; s.vcola.append(m.punta_cola - P[f'Cola{s.nc - 1}'])
        s.sitio_caracola = lugar('PajeA', tuple(P['Caracola']))
        s.brazo_sapo = {}          # dirección y largo de reposo de cada bracito
        for L in 'AB':
            k = m.sapo[L]['k']
            for l, g in (('D', 1), ('I', -1)): s.brazo_sapo[L + l] = (uni(V(g*.35, -1, .25)), .185*k)

    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S = {None: np.eye(3), 'Coco': np.eye(3)}, {None: np.zeros(3), 'Coco': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cuello', giro(*p['cuello'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); s._pon('Collar', np.eye(3)); S['Panza'] = np.array([1 + .022*b, 1 + .008*b, 1 + .034*b]); S['Torso'] = np.array([1 + .024*b, 1 + .012*b, 1 + .036*b]); S['Collar'] = np.array([1 + .020*b, 1 + .03*b, 1 + .024*b])
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=5*math.sin(t*p['ritmo']['lengua'])*min(1, p['boca']/20) - 10*p['lengua'])); S['Lengua'] = np.array([1, 1, 1 + .35*p['lengua']])
        q = p['papada']; s._pon('Papada', giro(x=.97*p['boca'])); S['Papada'] = np.array([1 + .16*q + .02*b, 1 + .26*q + .02*b, 1 + .26*q + .03*b])
        s._ojos(p, t); s._piernas(p)
        # ---- cetro y manos: el remo manda salvo que vaya puesto en una mano
        L = _lista(p['cetro']) if p['cetro'] is not None else [(1.0, lugar('mundo', tuple(P['Cetro'])))]; s.L = L; en_mano = any(l['en'] in ('D', 'I') for _, l in L)
        q, Rq, e = s._lugar(L); W['Cetro'], pos['Cetro'] = Rq, q; S['Cetro'] = np.ones(3)*max(.002, e)
        for l in 'DI': s._brazo(p, l); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        if en_mano: q, Rq, e = s._lugar(L); W['Cetro'], pos['Cetro'] = Rq, q
        s.ant['Cetro'] = (W['Cetro'], pos['Cetro'])
        for l, g in (('D', 1), ('I', -1)):
            a, i, u = p['dedos'][l]; s._pon('Dedos' + l, giro(y=-g*(4 + 74*a))); s._pon('Punta' + l, giro(y=-g*(2 + 82*a))); s._pon('Indice' + l, giro(y=-g*(2 + 76*i))); s._pon('Yema' + l, giro(y=-g*(2 + 82*i))); s._pon('Pulgar' + l, giro(z=g*(-6 + 62*u), x=30*u))
        S['Bichos'] = np.ones(3)*max(.002, 1 - p['jaula_vacia'])
        # ---- corona
        if p['corona'] is None: g0 = s.m.corona['g']; s._pon('Corona', giro(*(a + b_ for a, b_ in zip(g0, p['coronag']))), p['coronap']); S['Corona'] = np.ones(3)*p['coronas']
        else: q, Rq, e = s._lugar(p['corona']); W['Corona'], pos['Corona'] = Rq, q; S['Corona'] = np.ones(3)*e*p['coronas']
        for i, l in enumerate('DI'):
            g_ = 1 if l == 'D' else -1; q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g_*math.radians(an)), q['alt']*dy)
        for n in ('Medalla', 'Anzuelo', 'Llave', 'Jaula') + tuple(n for n in s.m.orden if n.startswith('Capa')): s._pon(n, np.eye(3))
        return s

    def _brazo(s, p, l):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = _lista(p['manos'][l]); T, c = np.zeros(3), np.zeros(3); G = []
        for w, q in Q:
            c = c + np.asarray(q['codo'], float)*w
            if 'toma' in q:          # la mano abraza el palo: su eje y sigue al remo
                Ro, o = W['Cetro'], pos['Cetro']; Rh = Ro @ giro(y=q['yaw']) @ (giro(z=180) if q['dado'] else np.eye(3)) @ giro(*q['gl']); of = s.palma[l] - P['Mano' + l] + V(-g*.026, 0, 0); T = T + (o + Ro @ (Y_*q['toma']) - Rh @ of)*w; G.append((w, Rh, True))
            else: T = T + s._en(q['en'])[1](q['p'])*w; G.append((w, None if q['g'] is None else s._en(q['en'])[0] @ mat(q['g']) @ giro(*q['gl']), False)); G[-1] += (q['gl'],)
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float))
        v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2); fal = np.linalg.norm(T - Hr) - (la + lb)*.94
        H = Hr + uni(T - Hr)*lim(fal*.6, 0, .10); E, F = s._dos(H, T, la, lb, W['Pecho'] @ np.array([g*c[0], c[1], c[2]])); lat = W['Pecho'] @ X_
        W['Brazo' + l] = s._marco(E - H, lat) @ s._marco(v1, X_).T; pos['Brazo' + l] = H; Rb = s._marco(F - E, lat) @ s._marco(v2, X_).T; W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for q in G: Ri = q[1] if q[1] is not None else Rb @ giro(*q[3]); ac += q[0]; R = Ri if R is None else mezcla_giro(R, Ri, q[0]/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F

    # ---- los sapos (después de la cola, porque la siguen)
    def _pajes(s, p, t):
        P, W, pos, S = s.P, s.W, s.pos, s.S; Rc, c = W['Cuerpo'], pos['Cuerpo']
        for L in 'AB':
            q = dict(PAJE0); q.update(p['pajes'].get(L, {})); n = 'Paje' + L; j = CARGA[L]; i = int(j); f = j - i
            a, b = pos[f'Cola{i}'], (pos[f'Cola{i + 1}'] if i < s.nc - 1 else s.punta); x = a*(1 - f) + b*f; x = c + Rc @ (s.sq*(Rc.T @ (x - c))); d = b - a; r = s.m.grueso_cola[i]*(1 - f) + s.m.grueso_cola[i + 1]*f; s.carga = getattr(s, 'carga', {}); s.carga[L] = x
            yaw = math.degrees(math.atan2(d[0], d[2])) + 180; yaw = (yaw + 180) % 360 - 180
            tr = q['temblor']*math.sin(t*TAU*13); o, R = V(x[0], 0, x[2]) + np.asarray(q['corre'], float), giro(y=yaw*.8 + q['giro'])
            if q['lugar'] is not None: xl, Rl, e = s._lugar(q['lugar']); w = q['w']; o = o*(1 - w) + xl*w; R = mezcla_giro(R, Rl @ giro(y=q['giro']), w)
            else: e = 1.0
            k0 = s.m.sapo[L]['k']; falta = (x[1] - r*.95 - .03) - (float(P[n + 'BrazoD'][1] - P[n][1]) + .185*k0*1.75); cuelga = max(0.0, falta)*suave(q['alza'])*(1 - (q['w'] if q['lugar'] is not None else 0))
            W[n] = R @ giro(x=q['inclina'], z=q['ladea'] + 3*tr); pos[n] = o + V(0, q['salta'] + cuelga, 0); k = q['aplasta']; s.colgado = getattr(s, 'colgado', {}); s.colgado[L] = cuelga; S[n] = np.array([k**-.5, k, k**-.5])*e
            s._pon(n + 'Cab', giro(x=-q['mira'][1], y=q['mira'][0], z=-.6*q['ladea'])); s._pon(n + 'Boca', giro(x=q['boca'])); s._pon(n + 'Cierra', np.eye(3)); S[n + 'Cierra'] = np.ones(3)*max(.002, q['cierra'])
            for m_, (l, g) in enumerate((('D', 1), ('I', -1))):
                d0, L0 = s.brazo_sapo[L + l]; h = pos[n] + W[n] @ (S[n]*(P[n + 'Brazo' + l] - P[n])); al = q['alza']; ob = x + W[n] @ V(g*s.m.bandeja[L]*.93, 0, 0) - Y_*(r*.95 + .03); v = ob - h; k = lim(np.linalg.norm(v)/L0, .7, 2.3)
                dr = W[n] @ (d0 if q['brazos'] is None else uni(np.asarray(q['brazos'][m_], float))); kr = 1.0 if q['brazos'] is None else float(np.linalg.norm(q['brazos'][m_])); D0 = W[n] @ d0; Rr, Ra = lleva(D0, dr) @ W[n], lleva(D0, uni(v)) @ W[n]
                W[n + 'Brazo' + l] = mezcla_giro(Rr, Ra, al); pos[n + 'Brazo' + l] = pos[n] + W[n] @ (P[n + 'Brazo' + l] - P[n]); S[n + 'Brazo' + l] = np.array([1, kr*(1 - al) + k*al, 1])
                pc = t*TAU*2.2 if q['paso'] is None and cuelga > .03 else q['paso']; fa = 0.0 if pc is None else math.sin(pc + (0 if l == 'D' else math.pi)); s._pon(n + 'Pata' + l, giro(x=-q['zancada']*fa), (0, .035*max(0, fa if pc is not None else 0), 0))
            al = suave(q['alza']); u = uni(b - a); Rt = giro(y=yaw*.9) @ giro(x=math.degrees(math.asin(lim(u[1], -1, 1)))); es = pos[n] + W[n] @ (S[n]*V(0, .20*s.m.sapo[L]['k'], -(.17 if L == 'B' else .25)*s.m.sapo[L]['k']))          # la hoja: bajo la cola o a la espalda
            W['Hoja' + L] = mezcla_giro(W[n] @ giro(x=-82), Rt, al); pos['Hoja' + L] = es*(1 - al) + (x - Y_*(r*.92 + .012))*al; S['Hoja' + L] = np.ones(3)*(.52 + .48*al)
        if p['caracola'] is None: s._pon('Caracola', np.eye(3))
        else: q, Rq, e = s._lugar(p['caracola']); W['Caracola'], pos['Caracola'] = Rq, q; S['Caracola'] = np.ones(3)*e


class Resortes(actor.Resortes):
    """Lo que cuelga, por capas: la fila de arriba de la capa mueve a la de abajo. La cola es una cadena pesada que choca con el piso."""
    def __init__(s, a, capas, cola=(3.4, .60)):
        s.a = a; m, P = a.m, a.P; s.gs = []; s.hz, s.ze = cola
        for lista in capas:
            L = []
            for n, hz, ze, tope, aire, peso, r in lista: q = np.concatenate([f_[0] for f_ in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso, r))
            n, v, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float)
            s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)))
        s.reinicia()
    def reinicia(s):
        s.a.ant = {}; s.cq = None; s.r1 = {}
        for g in s.gs: g['q'] = None

    def _cola(s, p, t, dt, ny, vi):
        e = s.a; W, pos, S = e.W, e.pos, e.S; c_ = dict(p['cola']); c_['sube'] = c_.get('sube', 0) - .85*p['cadg'][0]*lim(p['colaf']); X, Rs = e._cola(dict(p, cola=c_), t); n = e.nc; f_ = max(.02, p['colaf']); h = dt/ny; G = np.array([0, -9.0, 0]); gr = e.m.grueso_cola
        if s.cq is None: s.cq = [x.copy() for x in X[1:]]; s.c0 = [x.copy() for x in X[1:]]; s.cu = [np.zeros(3)]*n
        ut = [(X[i + 1] - s.c0[i])/dt for i in range(n)]; s.c0 = [x.copy() for x in X[1:]]
        for _ in range(ny):
            ant = X[0]; du = uni(Rs[0] @ e.vcola[0])
            for i in range(n):
                k = i/(n - 1); om = TAU*(s.hz*(1 - .30*k)); q, u = s.cq[i], s.cu[i]; L = float(np.linalg.norm(e.vcola[i])); r = gr[i + 1]*.92
                u = u + ((X[i + 1] - q)*om*om*f_ + (ut[i] - u)*2*s.ze*om*math.sqrt(f_) + (vi - u)*(.3 + 2.0*(1 - f_)) + G*(1 - f_)*1.6)*h; q2 = q + u*h; d = uni(q2 - ant); co = float(np.dot(d, du)); lm = .62
                if co < math.cos(lm): ej = uni(d - du*co); d = du*math.cos(lm) + ej*math.sin(lm)
                q2 = ant + d*L
                if q2[1] < r: y = max(-L*.98, min(L*.98, r - ant[1])); ho = np.array([d[0], 0, d[2]]); hn = np.linalg.norm(ho); q2 = ant + np.array([0, y, 0]) + (ho/hn if hn > 1e-6 else np.array([0, 0, -1.0]))*math.sqrt(L*L - y*y); s.cu[i] = (q2 - q)/h*np.array([.6, 0, .6])
                else: s.cu[i] = (q2 - q)/h
                s.cq[i] = q2; du = uni(q2 - ant); ant = q2
        ant = X[0]
        for i in range(n): nm = f'Cola{i}'; W[nm] = lleva(Rs[i] @ e.vcola[i], s.cq[i] - ant) @ Rs[i]; pos[nm] = ant; ant = s.cq[i]
        e.punta = ant.copy()
        for i in range(n): e.ant[f'Cola{i}'] = (W[f'Cola{i}'], pos[f'Cola{i}'])

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        s._cola(p, t, dt, ny, vi); e._pajes(p, t)
        if p['corona'] is not None: q, Rq, k = e._lugar(p['corona']); W['Corona'], pos['Corona'] = Rq, q; S['Corona'] = np.ones(3)*k*p['coronas']
        y = s._uno('panza', float(pos['Cadera'][1]), 3.0, .22, .34, -.055, .055, dt, ny); S['Panza'] = S['Panza']*np.array([1 - y*1.6, 1 + y*1.7, 1 - y*1.6]); pos['Panza'] = pos['Panza'] + np.array([0, y*.6, 0])
        y = s._uno('papada', float(pos['Cabeza'][1]), 3.6, .20, .32, -.045, .045, dt, ny); pos['Papada'] = pos['Papada'] + np.array([0, y, 0]); S['Papada'] = S['Papada']*np.array([1 - y, 1 + y*2, 1 - y])
        if p['corona'] is None: y = s._uno('corona', float(pos['Cabeza'][1]), 4.2, .34, .10, 0, .07, dt, ny); pos['Corona'] = pos['Corona'] + W['Cabeza'] @ np.array([0, y, 0])
        for g in s.gs:
            for k in g['n']: pa = pad[k]; pos[k] = pos[pa] + W[pa] @ (P[k] - P[pa]); W[k] = W[pa]
            base = {k: W[k].copy() for k in g['n']}; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ base[k] for k in g['n']])
            for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi, h)
            for k, q in zip(g['n'], Wn): W[k] = q
        g_ = giro(y=math.degrees(t*p['ritmo']['bichos']), z=10*math.sin(t*p['ritmo']['bichos']*2)); e._pon('Bichos', g_, (0, .012*math.sin(t*p['ritmo']['bichos']*3), 0))
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; Rc, c = W['Cuerpo'], pos['Cuerpo']; o = {}
        en_c = sum(w for w, l in e.L if l['en'] != 'mundo')/max(1e-6, sum(w for w, l in e.L)); dq = c + Rc @ (e.sq*(Rc.T @ (pos['Cetro'] - c))) - pos['Cetro']          # el remo se aplasta con el cuerpo que lo lleva
        for n in ('Cetro', 'Jaula', 'Bichos'): pos[n] = pos[n] + dq*en_c
        for n in e.m.orden:
            if n in e.fx or n == 'Coco' or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items():
            q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o
