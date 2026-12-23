"""Sapo ninja: esqueleto, manos, resortes, estelas y ayudas de actuación.

Un clip es actuar(CLAVES, extra, fx): claves (segundo, dict(parámetros), forma) donde cada parámetro lleva su propio camino, así las partes del
cuerpo no se mueven todas juntas. Lo que un clip no nombra queda como en GUARDIA (su postura de siempre).

    raiz=(x, y, z)  gir=(x, y, z)            todo el cuerpo (salta, rueda); gira alrededor de «eje»
    cad=(x, y, z)   cadg / cin / pec / cab   cadera (corre, gira), cintura, pecho y cabeza (giros en grados: x adelante, y a los lados, z ladeo)
    pD, pI = pie(x, y, z, yaw, talon, ...)   el tobillo, medido desde su lugar de reposo; en='raiz' (se va con el cuerpo) o 'mundo' (plantado)
    mD, mI = mano(p, en, d, n, pose)         el centro de la palma va a p (punto del reposo del espacio «en»); d = hacia dónde apuntan los dedos, n = hacia dónde mira la palma
    up, lo, ceno, ceja, mira, pup, parp      ojos: abertura de arriba y de abajo (grados), enojo, cejas ((alto, giro) por lado), mirada, pupila (ancho, alto), pestañeo
    feliz, equis, mareo, amor, llama, falso  dibujos sobre los ojos (0 a 1)
    masc (1 puesta, 0 abajo)  boca  comis    máscara, mandíbula en grados y comisuras (-1 triste, 1 sonrisa)     lengua, cach, buche
    estrella, k0, k1, perg, oni = lugar(...) los objetos; pliega (0 abierta, 1 plegada), giro_e (vueltas en grados), furia (0 a 1)
    gri=(alto, x, y, z)  gcab  gD  gI        el grillo: salto, giros del cuerpo, cabeza, brazo del bastón y el otro; gojo = ojos abiertos; grillo = lugar o None
    vis = 1 se ve, 0 desapareció             aplasta = alto del cuerpo (1 normal)            viento = hacia atrás
"""
import math
import numpy as np
from prismas import *
from shinobi import EC, TOE, ALZA, RO, LOMO, RE, cara_, boca_el, CAB, HC, X, Y, Z, TAU
from leon_alba_clips import mezcla_giro

I3 = np.eye(3)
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

# ------------------------------------------------------------------------------ dedos
#              pulgar      índice      medio       chico
DEDOS = dict(suave=((10, 12), (18, 22), (24, 26), (30, 30)), abierta=((-10, 0), (-6, 4), (-6, 4), (-6, 4)), puno=((50, 52), (84, 90), (86, 90), (86, 90)), agarra=((44, 48), (68, 70), (70, 72), (72, 72)), garra=((0, 42), (-18, 66), (-18, 66), (-18, 66)),
             apunta=((46, 52), (-2, 2), (84, 88), (86, 90)), sello=((34, 60), (-3, 2), (-3, 2), (84, 88)), pinza=((30, 34), (50, 44), (74, 74), (80, 82)), plana=((8, 6), (0, 3), (0, 3), (0, 3)), dos=((40, 56), (4, 30), (30, 20), (84, 88)), ok=((38, 40), (58, 56), (10, 14), (4, 10)))
def dedos(n): return np.array(DEDOS[n] if isinstance(n, str) else n, float)

def mano(p, en='pecho', d=None, n=None, pose='suave', codo=None, gl=(0, 0, 0), arco=(0, 0, 0)): return dict(tipo='mano', p=p, en=en, d=d, n=n, pose=pose, codo=codo, gl=gl, arco=arco)
def pie(x=0.0, y=0.0, z=0.0, yaw=0.0, talon=0.0, ladeo=0.0, dedos=0.0, en='raiz', rod=None, arco=0.0): return dict(tipo='pie', v=np.array([x, y, z, yaw, talon, ladeo, dedos], float), en=en, rod=rod, arco=arco)
def lugar(en, p=(0, 0, 0), g=(0, 0, 0), s=1.0, eng=None, arco=0.0): return dict(tipo='lugar', en=en, p=p, g=g, s=s, eng=eng, arco=arco)
def espejo(q):
    """La misma mano o pie para el otro lado."""
    q = dict(q); m = lambda v: None if v is None else (-v[0], v[1], v[2])
    if q['tipo'] == 'mano': q['p'], q['d'], q['n'], q['codo'] = m(q['p']), m(q['d']), m(q['n']), m(q['codo'])
    else: q['v'] = q['v']*np.array([-1, 1, 1, -1, 1, -1, 1])
    return q

LADO = (('D', 1), ('I', -1))
GUARDIA = dict(raiz=(0, 0, 0), gir=(0, 0, 0), eje=(0, .42, 0), cad=(0, -.018, 0), cadg=(4, -14, 0), cin=(3, 6, 0), pec=(4, 8, 0), cab=(-6, 4, 0), cabp=(0, 0, 0), pD=pie(.035, 0, -.075, 12), pI=pie(-.030, 0, .085, -4),
               mD=mano((.265, .300, .030), 'pecho', None, None, 'garra', codo=(.8, -.1, -.8)), mI=mano((-.075, .515, .255), 'pecho', (.10, 1, .12), (1, 0, .12), 'sello', codo=(-.8, -.7, .1)),
               up=(31, 31), lo=(38, 38), ceno=(11, 11), ceja=((-5, 13), (-5, 13)), mira=(0, 0), pup=(1.0, 1.0), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, falso=0.0,
               masc=1.0, boca=0.0, comis=(0, 0), lengua=0.0, cach=(.80, .80), buche=1.0, aire=.3, estrella=None, pliega=0.0, giro_e=0.0, furia=0.0, k0=None, k1=None, perg=None, oni=None, onim=0.0,
               gri=(0, 0, 0, 0), gcab=(0, 0, 0), gD=(0, 0, 0), gI=(0, 0, 0), gojo=0.0, grillo=None, vis=1.0, aplasta=1.0, viento=0.0, estelas=())
RETRASO = dict(cin=.012, pec=.028, cab=.055, cabp=.03, gri=.05, gcab=.09)


class Cuerpo:
    """Resuelve una postura: giros y lugares en el mundo de cada pieza."""
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.pad = {n: m.piezas[n]['padre'] for n in m.orden}; s.fx = [n for n in m.orden if n.startswith('Fx') and s.pad[n] == 'Sapo']; s.fxc = [n for n in m.orden if n.startswith('Fx') and s.pad[n] != 'Sapo']; s.ant = {}; s.dob = {}
        s.bola = {l: q['F']*.085 + V(0, -.056, 0) for l, q in m.pata.items()}; s.taco = {l: -q['F']*.045 + V(0, -.056, 0) for l, q in m.pata.items()}
        for d, (a, b, c) in ((m.pata, 'HKA'), (m.brazo, 'SEW')):
            for q in d.values(): A, B, C_ = q[a], q[b], q[c]; k = uni(C_ - A); po = B - A; q['polo'] = uni(po - k*np.dot(po, k)); q['L'] = (float(np.linalg.norm(B - A)), float(np.linalg.norm(C_ - B))); q['M1'] = s._marco(B - A, q['polo']); q['M2'] = s._marco(C_ - B, q['polo'])
        s.OBJ = dict(estrella='Estrella', k0='Kunai0', k1='Kunai1', oni='Onigiri'); s.simples = [n for n in m.orden if n not in s.fx and n not in s.fxc]
        s.casa = dict(estrella=lugar('Pecho', tuple(LOMO), (0, 0, 0)), oni=lugar('Cadera', tuple(m.oni), (0, 0, 0)), perg=lugar('Cintura', tuple(s.P['Pergamino'])))
        for i in range(2): q, ba, o = m.fundaK[i]; s.casa[f'k{i}'] = lugar('MusloD', tuple(q), np.column_stack([np.cross(ba, o), ba, o]))
    @staticmethod
    def _marco(d, polo): d = uni(d); l = uni(np.cross(polo, d)); return np.column_stack([l, d, np.cross(l, d)])
    @staticmethod
    def _dos(S, T, a, b, polo, estira=1.16):
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); k = lim(D/((a + b)*.985), 1.0, estira); a, b = a*k, b*k; D = min(max(D, abs(a - b) + .012), (a + b)*.9985); x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = polo - u*np.dot(polo, u); q = uni(q) if np.linalg.norm(q) > 1e-5 else uni(np.cross(u, X)); return S + u*x + q*h, S + u*D
    def _dobla(s, k, S, T, polo, R):
        """Hacia dónde apunta el codo o la rodilla: va hacia donde se pide, pero sin darse vuelta de un cuadro a otro."""
        u = uni(T - S); q = polo - u*np.dot(polo, u); n = float(np.linalg.norm(q)); a = s.dob.get(k); q = q/n if n > 1e-5 else None
        if a is not None:
            p = R @ a; p = p - u*np.dot(p, u); m = float(np.linalg.norm(p))
            if m > 1e-3:
                p = p/m
                if q is None: q = p
                else:
                    c = float(np.dot(p, q)); g = math.acos(lim(c, -1.0, 1.0)); mx = math.radians(5 + 9*lim(n*2.2))
                    if g > mx: e = np.cross(p, q); e = u*(1.0 if np.dot(e, u) >= 0 else -1.0); q = eje_giro(e, mx) @ p
        q = q if q is not None else uni(np.cross(u, X)); s.dob[k] = R.T @ q; return q

    def espacio(s, en):
        """(giro, función punto-del-reposo -> mundo) de una pieza, 'mundo' o 'raiz'. En una mano, el punto se mide desde el centro de la palma."""
        if en == 'mundo': return I3, lambda p: np.asarray(p, float)
        if en == 'raiz': return s.Rr, lambda p: s.pr + s.Rr @ (np.asarray(p, float) - s.ej)
        n = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', manoD='ManoD', manoI='ManoI').get(en, en); q = s.P[n]
        if n in s.W: R, o = s.W[n], s.pos[n]
        elif n in s.ant: R, o = s.ant[n]
        else: R, o = s.W['Pecho'], s.pos['Pecho'] + s.W['Pecho'] @ (q - s.P['Pecho'])
        if n in ('ManoD', 'ManoI'): c = s.m.mano[n[-1]]['c']; return R, lambda p: o + R @ (c - q + np.asarray(p, float))
        return R, lambda p: o + R @ (np.asarray(p, float) - q)
    def pon(s, n, R=I3, dt=None):
        pa = s.pad[n]; Wp = s.W[pa]; s.W[n] = Wp if R is I3 else Wp @ R; d = s.P[n] - s.P[pa]; d = d if dt is None else d + np.asarray(dt, float); s.pos[n] = s.pos[pa] + Wp @ d

    def _lugar(s, L):
        """L = [(peso, lugar)...]: punto, giro y tamaño."""
        p = np.zeros(3); R = None; ac = e = 0.0; h = 0.0
        for w, l in L:
            if callable(l): q, Rl, k = l(s); Rl = mat(Rl)
            else: Re, f = s.espacio(l['en']); q = f(l['p']); Rl = (Re if l['eng'] is None else s.espacio(l['eng'])[0]) @ mat(l['g']); k = l['s']; h += l['arco']*w
            p = p + q*w; e += k*w; ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        if len(L) == 2 and h: p = p + Y*h*4*L[0][0]*L[1][0]
        return p, R, e

    def resolver(s, q, t=0.0):
        P, m = s.P, s.m; W, pos, S = s.W, s.pos, s.S = {'Sapo': I3, None: I3}, {'Sapo': np.zeros(3), None: np.zeros(3)}, {}
        s.ej = np.asarray(q['eje'], float); s.Rr = giro(*q['gir']); s.pr = np.asarray(q['raiz'], float) + s.ej; R = s.Rr; W['Cadera'] = R @ giro(*q['cadg']); pos['Cadera'] = s.pr + R @ (P['Cadera'] - s.ej + np.asarray(q['cad'], float)); a = q['aire']; vis = max(.002, q['vis']); hun = vis < .5 and q['grillo'] is not None; S['Cadera'] = np.ones(3)*(1.0 if hun else vis); pos['Cadera'] = pos['Cadera'] - Y*(30.0 if hun else 0)          # si el maestro se queda solo, el sapo se esconde bajo tierra (achicarlo lo achicaría a él también)
        s.pon('Cintura', giro(*q['cin'])); s.pon('Pecho', giro(*q['pec'])); s.pon('Torax'); S['Torax'] = np.array([1 + .030*a, 1 + .016*a, 1 + .050*a]); s.pon('Cuello'); s.pon('Cabeza', giro(*q['cab']), np.asarray(q['cabp'], float) + V(0, .004*a, 0))
        s._cara(q, t)
        for l, g in LADO: s._pierna(q['p' + l], l, g)
        for k, n in s.OBJ.items():                              # objetos que no dependen de una mano: se ponen antes, para que las manos los busquen
            L = q[k]
            if not s._en_mano(L): s._objeto(k, n, L, vis)
        for l, g in LADO: s._brazo(q['m' + l], l, g)
        for k, n in s.OBJ.items():
            if s._en_mano(q[k]): s._objeto(k, n, q[k], vis)
        # lo demás sigue a su madre
        for n in s.simples:
            if n not in W: s.pon(n)
        s._grillo(q, t, vis); s._estrella(q)
        W['OnigiriM'], pos['OnigiriM'] = W['Onigiri'], pos['Onigiri']; o_ = S['Onigiri']; S['OnigiriM'] = np.maximum(.002, o_*q['onim']); S['Onigiri'] = np.maximum(.002, o_*(1 - q['onim']))
        if q['perg'] is not None: s._objeto('perg', 'Pergamino', q['perg'], vis)
        for n in ('ManoD', 'ManoI', 'Estrella', 'Kunai0', 'Kunai1', 'Onigiri', 'Pergamino'): s.ant[n] = (W[n], pos[n])
        return s
    @staticmethod
    def _en_mano(L): return L is not None and any(l is not None and (not callable(l)) and l['en'] in ('manoD', 'manoI') for _, l in L)
    def _objeto(s, k, n, L, vis):
        p, R, e = s._lugar([(1.0, s.casa[k])] if L is None else [(w, s.casa[k] if l is None else l) for w, l in L]); s.W[n], s.pos[n] = R, p; dueño = 1.0 if L is None else sum(w for w, l in L if l is None or (not callable(l) and l['en'] not in ('mundo',))); s.S[n] = np.ones(3)*max(.002, e*(vis if dueño > .5 else 1.0))

    def _cara(s, q, t):
        W, S = s.W, s.S; mk = q['masc'] if q['boca'] < 9.5 else 0.0; pon = s.pon;          # con la boca bien abierta la máscara se baja sola
        pon('Mandibula', giro(q['boca'], 0, 0)); pon('Mascara'); pon('MascaraB'); S['Mascara'] = S['MascaraB'] = np.ones(3)*(1.0 if mk > .5 else .002); pon('MascaraBaja'); S['MascaraBaja'] = np.ones(3)*(1.0 if mk <= .5 else .002)
        le = q['lengua']; pon('Lengua', giro(34*le, 5*le*math.sin(t*9), 0), (0, -.010*le, .115*le)); S['Lengua'] = np.array([1, 1, 1 + .35*le]); b = q['buche']; pon('Buche', I3, (0, -.018*(b - 1), .010*(b - 1))); S['Buche'] = np.array([1 + .42*(b - 1), 1 + 1.15*(b - 1), 1 + .55*(b - 1)])
        for i, (l, g) in enumerate(LADO):
            c = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*c; n = CAB.normal(s.P['Comisura' + l]) if ('n' + l) not in s.__dict__ else s.__dict__['n' + l]; s.__dict__['n' + l] = n; co = q['comis'][i]; pon('Comisura' + l, eje_giro(n, g*math.radians(46*co)), (0, .007*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .35*abs(co))
            ab = q['abre']; pon('Ojo' + l, giro(-ALZA, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.62, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
            f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 15*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
            pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
            for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g)))): pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
            pon('Falso' + l); S['Falso' + l] = np.ones(3)*max(.002, q['falso'])

    def _pierna(s, L, l, g):
        W, pos, P = s.W, s.pos, s.P; d = s.m.pata[l]; T, Rf, ro, de = np.zeros(3), None, 0.0, 0.0; ac = 0.0; h = 0.0
        for w, p in L:
            x, y, z, yaw, ta, la, dd = p['v']; piv = s.bola[l] if ta >= 0 else s.taco[l]; Rp = ry(math.radians(yaw)) @ rx(math.radians(ta)) @ rz(math.radians(la)); Ry = ry(math.radians(yaw)); a = d['A'] + V(x, y, z) + Ry @ piv - Rp @ piv
            if p['en'] == 'mundo': R_, q = Rp, a
            else: Re, f = s.espacio('raiz' if p['en'] == 'raiz' else p['en']); R_, q = Re @ Rp, f(a)
            T = T + q*w; ac += w; Rf = R_ if Rf is None else mezcla_giro(Rf, R_, w/ac); ro += w*(1.0 if p['rod'] is None else p['rod']); de += w*(dd - (ta if ta > 0 else 0)); h += p['arco']*w
        if len(L) == 2 and h: T = T + Y*h*4*L[0][0]*L[1][0]
        Rc = W['Cadera']; H = pos['Cadera'] + Rc @ (d['H'] - P['Cadera']); polo = Rc @ uni(V(g*(.35 + .75*ro), .30, 1.0)) + Rf @ V(g*.10, .15, .55); polo = s._dobla('p' + l, H, T, uni(polo), Rc); K, A = s._dos(H, T, *d['L'], polo, 1.10); po = uni(K - (H + A)/2) if np.linalg.norm(K - (H + A)/2) > 1e-4 else polo
        W['Muslo' + l] = s._marco(K - H, po) @ d['M1'].T; pos['Muslo' + l] = H; W['Pierna' + l] = s._marco(A - K, po) @ d['M2'].T; pos['Pierna' + l] = K; W['Pie' + l], pos['Pie' + l] = Rf, A; F = ry(math.radians(g*20.0)); s.pon('Punta' + l, F @ rx(math.radians(de)) @ F.T)

    def _brazo(s, L, l, g):
        W, pos, P = s.W, s.pos, s.P; d = s.m.brazo[l]; h = s.m.mano[l]; B0 = base(h['f'], h['p']); T, C, F = np.zeros(3), np.zeros(3), np.zeros((4, 2)); GL = np.zeros(3); Rm, ac, wl, ar = None, 0.0, 0.0, np.zeros(3); Rp = W['Pecho']
        for w, q in L:
            Re, f = s.espacio(q['en']); T = T + f(q['p'])*w; C = C + np.asarray(q['codo'] if q['codo'] is not None else (g*.75, -.55, -.60), float)*w; F = F + dedos(q['pose'])*w; GL = GL + np.asarray(q['gl'], float)*w; ar = ar + np.asarray(q['arco'], float)*w
            if q['d'] is not None: R_ = Re @ base(q['d'], q['n']) @ B0.T; ac += w; Rm = R_ if Rm is None else mezcla_giro(Rm, R_, w/ac)
        if len(L) == 2 and ar.any(): T = T + Rp @ ar*4*L[0][0]*L[1][0]
        polo0 = Rp @ uni(C); polo = polo0; H0 = pos['Pecho'] + Rp @ (d['S'] - P['Pecho']); la, lb = d['L']; off = h['c'] - P['Mano' + l]; Rh = Rm if Rm is not None else None
        for k in range(1 if ac > .999 else 3):
            Tw = T - (Rh @ off if Rh is not None else 0); fal = float(np.linalg.norm(Tw - H0)) - (la + lb)*.93; H = H0 + uni(Tw - H0)*lim(fal*.6, 0, .045); polo = s._dobla('b' + l, H, Tw, polo0, Rp) if k == 0 else polo; E, A = s._dos(H, Tw, la, lb, polo); po = E - (H + (A - H)*la/(la + lb)); po = uni(po) if np.linalg.norm(po) > 1e-4 else polo; W1 = s._marco(E - H, po) @ d['M1'].T; W2 = s._marco(A - E, po) @ d['M2'].T; Rs = W2 @ giro(*GL); Rh = Rs if Rm is None else (Rm if ac > .999 else mezcla_giro(Rs, Rm, ac))
        W['Brazo' + l], pos['Brazo' + l], W['Antebrazo' + l], pos['Antebrazo' + l], W['Mano' + l], pos['Mano' + l] = W1, H, W2, E, Rh, A
        for a, b, ej, i, sg in h['dedos']: s.pon(a, eje_giro(ej, sg*math.radians(F[i, 0]))); s.pon(b, eje_giro(ej, sg*math.radians(F[i, 1])))

    def _estrella(s, q):
        W, pos, S = s.W, s.pos, s.S; W['Estrella'] = W['Estrella'] @ rz(math.radians(q['giro_e'])); f = lim(q['pliega'])
        for i in range(4): s.pon(f'Hoja{i}', rz(math.radians(-(90*i - 45 + 7*(i - 1.5))*f)), (0, 0, (i - 1.5)*.0135*lim(f*4))); s.pon(f'Filo{i}'); S[f'Filo{i}'] = np.ones(3)*max(.002, lim(q['furia']*1.2))
        s.pon('Broche'); S['Broche'] = np.ones(3)*max(.002, q['furia']); s.W['Pergamino'], s.pos['Pergamino'] = W['Pergamino'], pos['Pergamino']
    def _grillo(s, q, t, vis):
        S = s.S; y, *g = q['gri']; s.pon('Cojin'); s.pon('Grillo', giro(*g), (0, y, 0))
        if q['grillo'] is not None: p, R, e = s._lugar(q['grillo']); w = 1.0; s.W['Grillo'], s.pos['Grillo'] = R @ giro(*g), p + R @ V(0, y, 0); S['Grillo'] = np.ones(3)*max(.002, e)
        s.pon('GriCabeza', giro(*q['gcab'])); s.pon('GriBrazoD', giro(*q['gD'])); s.pon('GriBrazoI', giro(*q['gI'])); o = q['gojo']
        for n in s.simples:
            if n.startswith('Gri') and n not in ('Grillo', 'GriCabeza', 'GriBrazoD', 'GriBrazoI'): s.pon(n)
        for l, _ in LADO: S['GriOjo' + l] = np.ones(3)*max(.002, o); S['GriDuerme' + l] = np.ones(3)*max(.002, 1 - o)


# ------------------------------------------------------------------------------ resortes
#        pieza            hz   freno tope  aire  peso
CUELGA = [(f'Cinta{l}{i}', 1.9 - .22*i, .30, 74, 3.4 + .8*i, .30) for l in 'DI' for i in range(4)] + [(f'Faldon{i}', 3.0 if i in (0, 3) else 3.6, .32, 46, .9, .10) for i in range(6)] + [(f'Faja{l}{i}', 2.6 - .3*i, .28, 60, 1.3, .20) for l in 'AB' for i in range(2)] + \
         [(f'Bomba{i}', 2.5 + .15*i, .20, 46, .4, .10) for i in range(3)] + [('Estuche', 4.2, .30, 12, .2, 0), ('Garfio', 3.0, .24, 30, .3, .05), ('Amuleto', 2.6, .22, 60, 2.2, .10)] + [(f'Lamina{i}', 4.6 - .4*i, .30, 20, .5, 0) for i in range(3)] + \
         [('GriAntD', 4.4, .20, 40, 1.2, 0), ('GriAntI', 4.2, .20, 40, 1.2, 0), ('GriAntPD', 3.8, .18, 50, 1.6, 0), ('GriAntPI', 3.6, .18, 50, 1.6, 0), ('GriBarba', 3.8, .26, 40, 1.4, 0), ('GriBigoteD', 3.6, .24, 36, 1.4, 0), ('GriBigoteI', 3.4, .24, 36, 1.4, 0)]
class Resortes:
    """Cada pieza que cuelga lleva una punta con masa: se atrasa, se pasa de largo, siente el viento y no atraviesa el piso ni la cabeza."""
    def __init__(s, c):
        s.c = c; m = c.m; s.L = []
        for n, hz, ze, tope, aire, peso in CUELGA:
            hj = [h for h in m.orden if m.piezas[h]['padre'] == n and h[:-1] == n[:-1]]; Q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - c.P[n]; d = np.linalg.norm(Q, axis=1); v = c.P[hj[0]] - c.P[n] if hj else Q[d > np.percentile(d, 70)].mean(0); s.L.append((n, c.pad[n], v, float(np.linalg.norm(v)), (TAU*hz)**2, 2*ze*TAU*hz, math.cos(math.radians(tope)), math.sin(math.radians(tope)), aire, peso, n.startswith('Cinta')))
        s.hijos = {n: [h for h in m.orden if m.piezas[h]['padre'] == n] for n, *_ in s.L}; s.reinicia()
    def reinicia(s): s.q = {}; s.y = {}; s.c.ant = {}; s.c.dob = {}
    def paso(s, dt, viento, t):
        c = s.c; W, pos = c.W, c.pos; hc = pos['Cabeza'] + W['Cabeza'] @ (HC - c.P['Cabeza']); fwd = c.Rr @ V(0, 0, -1)
        for n, pa, v, L, k, fr, ct, st, aire, peso, cinta in s.L:
            s.c.pon(n); x = pos[n]; W0 = W[n]; d = W0 @ v; qt = x + d; e = s.q.get(n)
            if e is None or np.linalg.norm(qt - e[2]) > .5: s.q[n] = [qt.copy(), np.zeros(3), qt.copy()]; continue
            q, u, q0 = e; ut = (qt - q0)/dt; vi = fwd*viento*1.6 + Y*(.35*viento*math.sin(t*13 + L*90)) if viento else 0.0; a = (qt - q)*k + (ut - u)*fr + (vi - u)*aire - Y*9*peso; u = u + a*dt; q = q + u*dt; w = q - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); dn, wn = d/L, w/L; co = float(dn @ wn)
            if co < ct: ej = wn - dn*co; ne = math.sqrt(ej @ ej); w = (dn*ct + ej/max(ne, 1e-9)*st)*L
            q2 = x + w
            if cinta: z = q2 - hc; r = math.sqrt(z @ z); q2 = hc + z*(.262/r) if r < .262 else q2
            if q2[1] < .012: q2[1] = .012
            w = q2 - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); q2 = x + w; s.q[n] = [q2, (q2 - q)*0 + (q2 - e[0])/dt, qt]; W[n] = lleva(d, w) @ W0
        for n, *_ in s.L:
            for h in s.hijos[n]:
                if h not in s.q: c.pon(h)
        # el buche y el grillo rebotan con las sacudidas
        for n, yv, hz, ze, ga, a, b in (('Buche', pos['Cabeza'][1], 4.4, .20, .55, -.35, .55), ('Grillo', pos['Cojin'][1], 3.8, .34, .055, 0, .060)):
            e = s.y.setdefault(n, [yv, 0.0, 0.0, 0.0]); vv = (yv - e[0])/dt; ac = max(-80, min(80, (vv - e[1])/dt)); e[0], e[1] = yv, vv; om = TAU*hz; e[3] += (-om*om*e[2] - 2*ze*om*e[3] - ga*ac)*dt; e[2] += e[3]*dt
            if not a <= e[2] <= b: e[2] = lim(e[2], a, b); e[3] *= -.25
        k = 1 + s.y['Buche'][2]*.5; c.S['Buche'] = c.S['Buche']*np.array([1, k, 1])


# ------------------------------------------------------------------------------ claves
NUM = ('raiz', 'gir', 'eje', 'cad', 'cadg', 'cin', 'pec', 'cab', 'cabp', 'up', 'lo', 'ceno', 'ceja', 'mira', 'pup', 'abre', 'parp', 'feliz', 'equis', 'mareo', 'amor', 'llama', 'falso', 'masc', 'boca', 'comis', 'lengua', 'cach', 'buche', 'aire', 'pliega', 'giro_e', 'furia', 'onim', 'gri', 'gcab', 'gD', 'gI', 'gojo', 'vis', 'aplasta', 'viento')
OBJ = ('pD', 'pI', 'mD', 'mI', 'estrella', 'k0', 'k1', 'perg', 'oni', 'grillo')
def _tramo(K, t):
    """Entre qué claves está t y cuánto falta: (a, b, u)."""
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

def _ancho(k, v):
    """Los valores que se pueden dar de una sola vez para los dos lados."""
    v = np.asarray(v, float); return np.array([v, v]) if k in ('up', 'lo', 'ceno', 'parp', 'feliz', 'comis', 'cach') and v.ndim == 0 else (np.array([v, v]) if k == 'ceja' and v.ndim == 1 else v)
#            párpado de arriba, de abajo, enojo, cejas (alto, giro), pupila
_c = lambda up, lo, ceno, al, an, pw=1.0, ph=1.0, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, falso=0), **k)
CARAS = dict(serio=_c(31, 38, 11, -5, 13), alerta=_c(40, 44, 8, 2, 10, .75, 1), enojo=_c(21, 25, 21, -16, 23, .75, 1), furia=_c(23, 25, 23, -15, 26, .55, 1, llama=1), sorpresa=_c(54, 50, 0, 13, -10, 1.7, .8), susto=_c(58, 52, -4, 15, -20, .45, .45), miedo=_c(46, 44, -12, 5, -26, .55, .6), triste=_c(31, 44, -15, 3, -26, 2.0, 1), llora=_c(20, 24, -17, 0, -30, 2.0, 1),
             aburrido=_c(14, 38, 2, -8, 2, 1.4, 1), astuto=_c(19, 22, 9, -9, 14, .9, 1), antojo=_c(48, 46, -6, 9, -14, 2.5, 1.0), sereno=_c(-10, 14, 0, 2, -4), feliz=_c(24, 24, 0, 9, -8, 1.8, 1, feliz=1), dolor=_c(-13, 9, 5, -10, 24), concentra=_c(16, 18, 15, -12, 18, .6, 1), equis=_c(-10, 14, 0, 6, -14, equis=1), mareo=_c(52, 50, 0, 8, -14, mareo=1), amor=_c(50, 48, 0, 12, -10, amor=1), normal=_c(38, 42, 3, 3, 2, 1.5, 1), vacio=_c(40, 46, 0, 8, -6, .30, .32))

def parpadeo(t, cuando, d=.085):
    """Pestañeo: cierra rápido y abre algo más lento."""
    return max([0.0] + [lim(min((t - c + d)/d, (c + d*1.7 - t)/(d*1.7))*1.35) for c in cuando])
def actuar(claves, extra=None, fx=None, base_=None, retraso=True, dur=.26, pestañea=(), vive=1.0, T=None):
    """Convierte claves en pose(t). Una clave es (segundo en que llega, parámetros, forma, cuánto demora en llegar); antes de eso el parámetro se queda en lo que
    tenía. «c» pone una cara de CARAS. extra(t, q) devuelve lo que se suma ('+cab') o reemplaza ('cab'); fx(t, cuerpo) los efectos."""
    B = dict(GUARDIA); B.update(base_ or {}); C = {}
    if 'c' in B: B.update(CARAS[B.pop('c')])
    for c in claves:
        t, d = c[0], dict(c[1]); f = c[2] if len(c) > 2 and c[2] else 'f'; w = c[3] if len(c) > 3 else dur
        if 'c' in d: d = dict(CARAS[d.pop('c')], **d)
        for k, v in d.items(): C.setdefault(k, []).append((t, v if k in OBJ or k == 'estelas' else _ancho(k, v), f if k not in OBJ else ('s' if f == 'f' else f), w))
    for k, L in C.items():
        L.sort(key=lambda q: q[0]); R = []; s0 = 's' if k in OBJ else 'f'
        if L[0][0] > 0: R.append((0.0, B[k] if k in OBJ or k == 'estelas' else _ancho(k, B[k]), s0))
        for t, v, f, w in L:
            if R and w is not None and t - w > R[-1][0] + 1e-6: R.append((t - w, R[-1][1], s0))
            R.append((t, v, f))
        C[k] = R
    def pose(t):
        q = {}
        for k in NUM: q[k] = _fluido(C[k], max(0.0, t - (RETRASO.get(k, 0.0) if retraso else 0))) if k in C else _ancho(k, B[k])
        for k in OBJ:
            if k in C:
                a, b, u = _tramo(C[k], t); q[k] = [(1.0, a)] if u <= 0 or a is b else ([(1.0, b)] if u >= 1 else [(1 - u, a), (u, b)]); q[k] = None if all(v is None for _, v in q[k]) else q[k]
            else: q[k] = None if B[k] is None else [(1.0, B[k])]
        if q['grillo'] is not None: q['grillo'] = [(w, v if v is not None else CASA_GRI) for w, v in q['grillo']]
        if vive: a = TAU*t/1.7; q['aire'] = q['aire'] + .5*vive*math.sin(a); q['pec'] = q['pec'] + np.array([.8*math.sin(a - .3), 0, 0])*vive; q['cab'] = q['cab'] + np.array([-.6*math.sin(a - .6), .5*math.sin(TAU*t/2.9), 0])*vive; q['gri'] = q['gri'] + np.array([.0012*math.sin(a - 1), 0, 0, 1.2*math.sin(TAU*t/2.3)])*vive
        if pestañea: q['parp'] = np.maximum(q['parp'], parpadeo(t, pestañea))
        if extra:
            for k, v in (extra(t, q) or {}).items():
                if k[0] == '+': q[k[1:]] = q[k[1:]] + _ancho(k[1:], v)
                else: q[k] = v if k in OBJ or k == 'estelas' else _ancho(k, v)
        if 'estelas' in C: q['estelas'] = _tramo(C['estelas'], t)[0]
        q.setdefault('estelas', B['estelas']); q['fx'] = (lambda c, t=t: fx(t, c)) if fx else None; return q
    return pose
CASA_GRI = lambda c: (c.pos['Cojin'] + c.W['Cojin'] @ (c.P['Grillo'] - c.P['Cojin']), c.W['Cojin'], 1.0)


# ------------------------------------------------------------------------------ hornear
def simular(m, nombre, T, pose, fps=30, sub=3):
    """Resuelve el clip entero con sus resortes (los bucles dan varias vueltas para calzar) y devuelve cuadros {pieza: (giro, corrimiento, tamaño)}."""
    c = Cuerpo(m); r = Resortes(c); N = max(2, int(round(T*fps))); dt = T/N/sub; bucle = nombre.endswith('_loop'); H = {}
    def un(t, guarda):
        q = pose(t); c.resolver(q, t); r.paso(dt, float(q['viento']), t); g = r.y['Grillo'][2]
        if g > .0005 and q['grillo'] is None: c.pos['Grillo'] = c.pos['Grillo'] + c.W['Cojin'] @ V(0, g, 0); [c.pon(n) if n not in r.q else None for n in c.simples if n.startswith('Gri') and n not in ('Grillo', 'GriCabeza', 'GriBrazoD', 'GriBrazoI')]
        for e in q['estelas']: k = e['k']; f = lambda b: c.espacio(b[0])[1](b[1]); H.setdefault(k, []).append((un.reloj, f(e['a']), f(e['b']))); H[k] = H[k][-90:]
        un.reloj += dt; return _salida(c, q, t, H, un.reloj - dt) if guarda else None
    un.reloj = 0.0; out = []
    if bucle:
        v = max(2, int(math.ceil(2.4/T)) + 1)
        for j in range(v):
            for i in range(N*sub):
                o = un(((i + 1)/(N*sub)*T) % T, j == v - 1 and (i + 1) % sub == 0)
                if o is not None: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        for i in range(int(1.0/dt)): un(0.0, False)
        out.append(un(0.0, True))
        for i in range(N*sub):
            o = un((i + 1)/(N*sub)*T, (i + 1) % sub == 0)
            if o is not None: out.append(o)
    _sin_viajes(out, c.fx + ['Estrella', 'Kunai0', 'Kunai1'], bucle); return N/fps, out

def _salida(c, q, t, H, reloj):
    P, W, pos, S = c.P, c.W, c.pos, c.S; o = {}; k = float(q['aplasta']); ce = V(float(q['raiz'][0]), max(0.0, float(q['raiz'][1])), float(q['raiz'][2])); sq = np.array([k**-.5, k, k**-.5]) if abs(k - 1) > 1e-3 else None
    o['Sapo'] = dict(t=ce, s=sq) if sq is not None else dict(t=ce)
    for n in c.simples:
        if n == 'Sapo': continue
        pa = c.pad[n]
        if pa == 'Sapo': o[n] = dict(r=W[n], t=pos[n] - ce - P[n])
        else: o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
        if n in S: o[n]['s'] = S[n]
    for n in c.fx + c.fxc: o[n] = dict(s=.002)
    F = dict(q['fx'](c) or {}) if q['fx'] else {}
    for e in q['estelas']: F.update(_estela(e, H.get(e['k'], []), reloj))
    for n, v in F.items():
        if n in c.fxc: o[n] = dict(s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)), r=mat(v.get('g', (0, 0, 0))), t=np.asarray(v.get('d', (0, 0, 0)), float)); continue
        if n not in P: continue
        R = mat(v.get('g', (0, 0, 0))); p = np.asarray(v.get('p', P[n]), float)
        if v.get('en'): Re, f = c.espacio(v['en']); p = f(p); R = Re @ R if v.get('gira', True) else R
        s_ = np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)); q_ = p - ce
        if sq is not None: q_ = q_/sq; s_ = s_*np.array([1, 1, 1])
        o[n] = dict(t=q_ - P[n], r=R, s=s_)
    return o

def _estela(e, h, reloj):
    """Cinta de luz entre dos puntos de un arma: por donde pasó hace un instante."""
    k, dura, f = e['k'], e.get('dura', .16), e.get('f', 1.0); o = {}
    if f <= .01 or len(h) < 3: return o
    T = np.array([x[0] for x in h]); A = np.array([x[1] for x in h]); B = np.array([x[2] for x in h]); n = 12; ts = [reloj - dura*i/n for i in range(n + 1)]; I = lambda M, t: np.array([np.interp(t, T, M[:, j]) for j in range(3)])
    for i in range(n):
        if ts[i + 1] < T[0]: break
        a0, a1, b0, b1 = I(A, ts[i]), I(A, ts[i + 1]), I(B, ts[i]), I(B, ts[i + 1]); w = (1 - (i + .5)/n)**.8*f; m0, m1 = a0 + (b0 - a0)*.5*w, a1 + (b1 - a1)*.5*w; z = m1 - m0; L = float(np.linalg.norm(z))
        if L < .004 or L > .9: continue
        x = ((a0 - b0) + (a1 - b1))/2*w; zu = z/L; x = x - zu*(x @ zu); an = float(np.linalg.norm(x))
        if an < .004: continue
        xu = x/an; o[f'FxCinta{k}_{i}'] = dict(p=m0, g=np.column_stack([xu, np.cross(zu, xu), zu]), s=(an, .05, L*1.12))
    return o

def _sin_viajes(out, piezas, bucle, salto=.55):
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

def hornear(m, clips, procesos=4):
    """clips = [(nombre, duración, pose)]: los simula en paralelo y los deja en el modelo."""
    import multiprocessing as mp
    global _M; _M = m, clips
    if procesos > 1 and len(clips) > 1:
        with mp.get_context('fork').Pool(procesos) as p: R = p.map(_uno, sorted(range(len(clips)), key=lambda i: -clips[i][1]), 1)
        R = dict(R)
    else: R = dict(_uno(i) for i in range(len(clips)))
    for i, (n, T, f) in enumerate(clips): Tr, out = R[i]; k = len(out) - 1; m.clip(n, Tr, lambda t, out=out, k=k, Tr=Tr: out[min(k, int(round(t/Tr*k)))])
def _uno(i): m, C = _M; n, T, f = C[i]; return i, simular(m, n, T, f)
