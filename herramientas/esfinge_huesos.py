"""Esqueleto del Esfinge jugable, él y ella: lo que tiene de propio sobre bipedo.py.

  sonrie, grune, lengua, parpB, pupila, rubor     la cara, como en los Maine Coon
  tinta     cuánto se encienden los dibujos de la piel con cada magia: (fuego, hielo, rayo). Lo llevan tres huesos sin malla (BrilloF, BrilloH, BrilloR): su
            escala es el número, y el sombreador lo lee de ahí
  cubo      (cuánto se levanta de los aros, de qué porte)      gira: vueltas de más de los aros y del cubo      llama: de qué porte arde
  basL      el bastón suelta la mano y flota al lado (o queda en el suelo): (cuánto, lugar, hacia dónde apunta, hacia dónde mira el ojo)
  dosm      la izquierda agarra el bastón: (cuánto, en qué punto, hacia dónde van los dedos)
  colaF, cola, eriza, tela, asoma, homb          como en los Maine Coon
  Falda, Manto, Mangas   tela de verdad (pano.py)
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import elipsoide, capsula
import esfinge_cuerpo as C
from esfinge_cuerpo import S
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(.15, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=0.0, rubor=0.0, eriza=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), desliza=0.0, rueda=0.0, tamB=1.0, basL=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1), tela=(.45, 78), asoma=(0, 0), mundo=0.0, dosm=(0, .15, 0, 0, 1), homb=(0, 0, 0, 0, 0, 0), cubo=(0, 1), gira=0.0, llama=1.0, tinta=(0, 0, 0), sello=1.0)
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.022, manoI=.022, cola=.05, colaF=.03, sonrie=.02, grune=.02)

def _dirs(P): P = [np.asarray(q, float) for q in P]; return [uni(b - a) for a, b in zip(P[:-1], P[1:])]
def _curva_n(L, n):
    L = [np.asarray(q, float) for q in L]; cl = [(i/(len(L) - 1), q) for i, q in enumerate(L)]; X = np.array([curva(cl, u) for u in np.linspace(0, 1, 161)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); return _dirs([[np.interp(u*s[-1], s, X[:, k]) for k in range(3)] for u in np.linspace(0, 1, n + 1)])
def formas_cola(n):
    b = V(0, .812, -.140)
    return [_curva_n(q, n) for q in (
        [b, b + V(.03, -.04, -.18), b + V(.14, .10, -.36), b + V(.30, .38, -.40), b + V(.40, .70, -.32), b + V(.44, .98, -.26), b + V(.60, 1.16, -.26)],                              # alta, un signo de pregunta al costado: la capa le queda libre
        [b, b + V(.00, -.16, -.14), b + V(.02, -.42, -.26), b + V(.05, -.66, -.44), b + V(.10, -.72, -.68), b + V(.20, -.73, -.94), b + V(.36, -.72, -1.14)],                        # baja: arrastra por el piso
        [b, (.030, .420, -.320), (.220, .160, -.470), (.500, .110, -.420), (.740, .110, -.160), (.800, .110, .180), (.660, .120, .500), (.400, .140, .700)],                         # envuelta: por la izquierda hasta los pies
        [b, b + V(.05, -.08, -.20), b + V(.17, -.12, -.42), b + V(.36, -.04, -.64), b + V(.58, .10, -.82), b + V(.82, .24, -.96), b + V(1.06, .32, -1.08)])]                         # recta: vuela hacia atrás y a un lado

def extras(R):
    n9 = C.N_COLA; FO = formas_cola(n9); C0 = _dirs(C.JUNTAS); ella = S['ella']
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la muñeca que gira se lleva la mitad del antebrazo, como en un brazo de verdad: si no, la piel se retuerce toda en un punto
        e.ante = {l: W['Antebrazo' + l] for l in 'DI'}
        for l in 'DI':
            ej = uni(P['Mano' + l] - P['Antebrazo' + l]); q = cuat(o['Mano' + l]['r']); s_ = float(np.dot(q[:3], ej)); an = 2*math.atan2(s_, float(q[3])); an = (an + math.pi) % TAU - math.pi; G = eje_giro(ej, an*.55); o['Antebrazo' + l]['r'] = o['Antebrazo' + l]['r'] @ G; W['Antebrazo' + l] = W['Antebrazo' + l] @ G; o['Mano' + l]['r'] = G.T @ o['Mano' + l]['r']
        for a, b, pa in C.MEDIOS:
            for l in 'DI': poner(a + l, mezcla_giro(I3, o[b + l]['r'], .5))
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/9)); poner('Mandibula', giro(x=bo))
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); poner('Hocico' + l, giro(-7*g - 2*max(0, s), 0, sg*(5*g + 3*max(0, s))), (sg*.010*max(0, s), .026*g + .010*max(0, s) - .004*max(0, -s), .004*g)); poner('Comisura' + l, None or I3, (sg*(.016*max(0, s) + .004*g), .030*max(0, s) - .026*max(0, -s) + .010*g, -.010*max(0, s)))
            k = max((.55, .55)[i] + .12*max(0, s), min(1, max(ab, g*1.1))); poner('Colmillo' + l, e=(1, k, 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-24*b))); poner('PupilaG' + l, e=max(.002, v('pupila'))); q_ = suave((v('parpado' + l) - .90)/.06)*(1 - fe); poner('Pupila' + l, o['Pupila' + l]['r'], e=np.asarray(o['Pupila' + l]['s'], float)*(1 - .12*q_)) if q_ > .01 else None; poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 5*g + 4*max(0, s))))
        g = max(v('grune'), v('grune', 1)); di = max(.002, min(1, max(ab*1.6 - .3, g*1.5 - .4))); poner('Dientes', e=di); poner('DientesB', e=max(.002, min(1, max(ab*1.6 - .3, g - .3)))); poner('Arrugas', e=max(.002, min(1, g*1.6 - .25)))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2 + 8*ba), (0, -.008*ba, .110*sa)); poner('Lengua1', giro(46*ba), (0, 0, .030*sa))
        for i, l in enumerate('FHR'): poner('Brillo' + l, e=max(.002, float(p['tinta'][i])))
        # ---- las hombreras acompañan a medias al brazo
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.26*az)) @ rz(sg*math.radians(max(-12, min(38, .46*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:]); poner('Astro' + l, rz(-sg*.80*math.radians(max(-12, min(38, .46*(el + 48))))))
        # ---- la cola
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .55)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*(.35 + .65*u) + pu*max(0, u - .55)/.45)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t; t = Ry_ @ t; Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        er = v('eriza'); poner('Pincel', e=max(.002, 1 - er)); poner('PincelE', e=max(.002, er))
        # ---- el bastón y lo que gira en él
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Baston', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamB')); k = v('basL'); B0_ = M_(a0, e.frente)
        if k > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); q = p['basL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Baston', mz(pos['Baston'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Baston'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        vu = v('gira'); alza, po = p['cubo']; u_ = lambda rit, sim: e.vueltas(rit, sim)
        poner('Cubo', eje_giro(a0, math.radians(u_(38, 90) + 360*vu)), a0*float(alza), e=max(.002, float(po))); poner('Llama', eje_giro(a0, math.radians(-u_(30, 360) - 360*vu)), a0*float(alza)*.6, e=max(.002, v('llama')*(1 + .05*math.sin(e.vueltas(420, 360)*math.pi/180)))); poner('Chispas', eje_giro(a0, math.radians(u_(52, 360) + 720*vu)), a0*float(alza), e=max(.002, .75 + .25*v('llama')))
        for i, (rit, s_) in enumerate(((44, 1), (32, -1), (38, 1))): poner(f'Aro{i}', eje_giro(a0, math.radians(s_*(u_(rit, 180) + 360*vu))))
        # ---- lo de legendario
        ke = max(.002, v('sello')); poner('Orbita', eje_giro(a0, math.radians(-u_(46, 120) - 360*vu))); poner('Sello', rz(math.radians(u_(20, 60))), e=ke); poner('SelloB', rz(math.radians(-u_(34, 60))), e=ke); up = uni(V(0, 1, -.18)); poner('Aureola', eje_giro(up, math.radians(u_(30, 120))))
        for n in e.m.orden:
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


# ------------------------------------------------------------------------------ las telas
def _tope(X, ag, ab, lim, v=None, k=.30):
    """Que una tela no se dé vuelta sobre donde cuelga: ningún nudo se aparta más de lim grados de la dirección ab."""
    d = X[1:] - ag[None]; L = np.linalg.norm(d, axis=2); c = (d @ ab)/np.maximum(1e-6, L); mal = c < math.cos(math.radians(lim))
    if mal.any():
        q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X[1:][mal] += ((bien - d)*k)[mal].astype(np.float32)
        if v is not None: v[1:][mal] *= .55
class Tela:
    """Lo común: una tela que cuelga de un hueso y mueve una grilla de huesos."""
    def __init__(s, e, R, madre, p, X0, campo): s.e, s.R, s.madre, s.p, s.X0, s.c = e, R, madre, p, np.asarray(X0, float), campo; s.M0 = campo.marcos; s.sueltas = list(campo.H); s.x = None; s.idx = [(f, c, f'{campo.n}{f}_{c}') for f in campo.filas[1:] for c in campo.cols]
    def reinicia(s): s.x = None
    def vista(s, W, pos): return s.R.Vista(s.e.P, W, pos, s.R.cola_de(pos))
    def en_madre(s, X, W, pos): P = s.e.P[s.madre]; return pos[s.madre] + (np.asarray(X, float) - P) @ W[s.madre].T
    def arranca(s, W, pos):
        if s.x is None: s.p.poner(s.en_madre(s.X0, W, pos)); s.x = pos[s.madre].copy(); return np.zeros(3), True
        return None, False
    def lleva_aire(s, pos, dt): ve = np.clip((pos[s.madre] - s.x)/dt, -14, 14); s.x = pos[s.madre].copy(); return ve
    def escribe(s, o, W, pos):
        P, T, t0 = s.e.P, W[s.madre], pos[s.madre]; ma = s.p.marcos(s.c.filas, s.c.cols)
        for f, c, n in s.idx: x, R_ = ma[f, c]; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P[s.madre])); W[n], pos[n] = T @ o[n]['r'], np.asarray(x, float)
def palo_de(e, W, pos, u0=-1.0, u1=.80): a = W['Baston'] @ e.ma['I']['a']; a = a/max(1e-6, np.linalg.norm(a)); return pos['Baston'] + a*u0, pos['Baston'] + a*u1

class Falda(Tela):
    def __init__(s, e, R): super().__init__(e, R, 'Cadera', R.nueva_falda(), R.FALDA['X0'], R.FALDA['campo']); s.ag = R.FALDA['agarre']; s.Q = [(n, e.P[n], punta(e.m, e.P, n)) for n in ('Grimorio', 'Estuche', 'Frasco0', 'Frasco1', 'Frasco2') if n in e.m.piezas]; s.uv = {n: s.c.busca((P + v_)[None])[0] for n, P, v_ in s.Q}; s.r0 = {n: s.c.punto(s.uv[n][None])[0] for n, _, _ in s.Q}
    def paso(s, p, o, W, pos, dt, vi):
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.en_madre(s.ag, W, pos); s.p.paso(ag, s.R.choques_falda(s.vista(W, pos)), dt, vi*.8 + ve*.55); X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, uni(mz(-W['Cadera'][:, 1], V(0, -1, 0), .35)), 82, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos); s.cuelgan(o, W, pos, X)
    def cuelgan(s, o, W, pos, X):
        """El grimorio, los frascos y el estuche quedan siempre por fuera de la falda."""
        A = W['Cadera']; F, C_ = s.p.F, s.p.C
        for n, P, v_ in s.Q:
            y, x = s.uv[n]; i, j = min(F - 2, int(y)), min(C_ - 2, int(x)); a, b = y - i, x - j; q = (X[i, j]*(1 - b) + X[i, j + 1]*b)*(1 - a) + (X[i + 1, j]*(1 - b) + X[i + 1, j + 1]*b)*a; d = uni(V(P[0], 0, P[2] + .01)); L = float(np.linalg.norm(v_)); sale = float((q - s.en_madre(s.r0[n], W, pos)) @ (A @ d)); an = math.atan2(max(0.0, sale + .010), L); r = o[n]['r']; ej = uni(cruz(uni(v_), d)); u = r @ uni(v_); ya = math.atan2(float(u @ d) - float(uni(v_) @ d), 1.0); g = min(1.35, max(0.0, an - ya))
            if g > 1e-4: r = eje_giro(ej, g) @ r; o[n]['r'] = r; W[n] = A @ r

class Manto(Tela):
    def __init__(s, e, R): super().__init__(e, R, 'Torso', R.nueva_capa(), R.CAPA['X0'], R.CAPA['campo']); s.ag, s.aw = np.asarray(R.CAPA['agarre'], float), R.CAPA['agarre_w']
    def agarre(s, W, pos): P = s.e.P; r = np.zeros_like(s.ag); [r.__iadd__(s.aw[:, k:k + 1]*(pos[b] + (s.ag - P[b]) @ W[b].T)) for k, b in enumerate(('Torso', 'HombreraD', 'HombreraI'))]; return r
    def paso(s, p, o, W, pos, dt, vi):
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.agarre(W, pos); ac, lim = (float(q) for q in p['tela']); E = s.vista(W, pos); L = s.R.choques_capa(E); L.append(capsula(*palo_de(s.e, W, pos), .085, .085)); s.p.paso(ag, L, dt, vi + ve*ac); T = W['Torso']; X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, uni(-T[:, 1]*.96 - T[:, 2]*.28), lim, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)
    def corrige(s, o, W, pos):
        """Mezclada con la del reposo, la capa puede quedar cruzada por un brazo que salió rápido: se la deja siempre del lado de atrás."""
        P, T, t0 = s.e.P, W['Torso'], pos['Torso']; at = -T[:, 2]; F, C_ = len(s.c.filas) - 1, len(s.c.cols); X = np.array([t0 + T @ (np.asarray(o[n]['t'], float) + P[n] - P['Torso']) for n in s.sueltas]); em = np.zeros(len(X)); B = []
        for l in 'DI': B += [(pos['Brazo' + l], pos['Antebrazo' + l], .125, .125), (pos['Antebrazo' + l], pos['Mano' + l], .135, .110), (pos['Mano' + l], pos['Dedos' + l], .085, .075)]
        for A, B_, ra, rb in B:
            d = B_ - A; dp = d - at*(d @ at); Y_ = X - A; Y_ = Y_ - np.outer(Y_ @ at, at); t = np.clip((Y_ @ dp)/max(1e-9, dp @ dp), 0, 1); r = ra + (rb - ra)*t; l = np.linalg.norm(Y_ - t[:, None]*dp, axis=1); q = l < r
            if q.any(): falta = (A @ at + t*(d @ at) + np.sqrt(np.maximum(0, r*r - l*l)) - X @ at)*np.array([suave(max(0.0, (1 - a/b)/.30)) for a, b in zip(l, r)]); em = np.maximum(em, np.where(q, np.clip(falta, 0, .42), 0))
        if em.max() < .004: return
        q = em.reshape(F, C_).copy()
        for f in range(1, F): q[f] = np.maximum(q[f], .85*q[f - 1])
        z = np.zeros((F, 1)); q = np.maximum(q, .5*np.maximum(np.hstack([z, q[:, :-1]]), np.hstack([q[:, 1:], z])))
        for n, x, k in zip(s.sueltas, X, q.reshape(-1)): x = x + at*k; o[n] = {**o[n], 't': T.T @ (x - t0) - (P[n] - P['Torso'])}; pos[n] = x

class Manga(Tela):
    """La boca de la manga cuelga de un aro que va por el antebrazo: arriba descansa sobre el brazo y lo que sobra cuelga por debajo, para donde quede el suelo."""
    def __init__(s, e, R, l): g = R.MANGA[l]; super().__init__(e, R, 'AroManga' + l, R.nueva_manga(l), g['X0'], g['campo']); s.g, s.l, s.sueltas = g, l, ['AroManga' + l] + s.sueltas; s.d0 = uni(e.P['Mano' + l] - e.P['Antebrazo' + l]); s.lon = g['s'] + .02; q = g['c0'] - g['eje']; s.cae = uni(q) if np.linalg.norm(q) > .015 else uni(V(0, -1, 0) + s.d0*s.d0[1])
    def paso(s, p, o, W, pos, dt, vi):
        l, n, g = s.l, 'AroManga' + s.l, s.g; Wa = s.e.ante[l]; d = Wa @ s.d0; gp = V(0, -1, 0); gp = gp - d*(gp @ d); u = Wa @ s.cae; fi = math.atan2(float(cruz(u, gp) @ d), float(u @ gp)); R_ = eje_giro(d, max(-1.3, min(1.3, fi))*min(1.0, float(np.linalg.norm(gp))*1.4)) @ Wa; x = pos['Antebrazo' + l] + d*s.lon + gp*max(0.0, g['radio'] - .105); pa = 'MedioCodo' + l; o[n] = dict(r=W[pa].T @ R_, t=W[pa].T @ (x - pos[pa]) - (s.e.P[n] - s.e.P[pa])); W[n], pos[n] = R_, x
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.en_madre(g['agarre'], W, pos); s.p.paso(ag, s.R.choques_manga(s.vista(W, pos), l, palo_de(s.e, W, pos) if l == 'I' else None), dt, vi*.7 + ve*.60); X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, d, 96, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)


_CAMPO = {}
class Campo:
    """Cuánto le falta a un punto para tocar la cabeza (en su marco de reposo): una caja de cubitos con la distancia, negativa adentro. Con capucha y todo."""
    def __init__(s, T, h=.026, borde=.16):
        from scipy.ndimage import distance_transform_edt, gaussian_filter; import esfinge_choques as K
        a, b = T.reshape(-1, 3).min(0) - borde, T.reshape(-1, 3).max(0) + borde; n = np.ceil((b - a)/h).astype(int) + 1; s.o, s.h, s.n = a, h, n; G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)*h + a; d = K.adentro(G, T).reshape(tuple(n)); s.D = gaussian_filter((distance_transform_edt(~d) - distance_transform_edt(d))*h, .7); s.g = np.stack(np.gradient(s.D, h), -1)
    def mira(s, P):
        q = (np.asarray(P) - s.o)/s.h; ok = ((q >= 0) & (q <= s.n - 1.001)).all(1); D = np.full(len(q), 9.0); g = np.zeros((len(q), 3))
        if ok.any():
            z = q[ok]; i = z.astype(int); f = z - i; v, w = 0, 0
            for k in range(8): c = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); p = np.prod(np.where(c, f, 1 - f), 1); j = tuple((i + c).T); v = v + p*s.D[j]; w = w + p[:, None]*s.g[j]
            D[ok] = v; g[ok] = w/np.maximum(1e-6, np.linalg.norm(w, axis=1, keepdims=True))
        return D, g
def campo_cabeza(m, P):
    k = S['ella']
    if k not in _CAMPO:
        es = float(np.linalg.norm(m.piezas['Cabeza']['pivote'])/np.linalg.norm(P['Cabeza'])); T = np.array([(c[0][0], c[0][i], c[0][i + 1]) for c in m.piezas['PielCabeza']['caras'] for i in range(1, len(c[0]) - 1)])/es; _CAMPO[k] = Campo(T)
    return _CAMPO[k]
class Cuerpo(Bipedo):
    """Las manos y el bastón resbalan por fuera de la cabeza: cada gesto se escribe a mano y acá se corre lo justo para que nada entre en la cara."""
    AIRE, PALO = .014, .064
    def prepara(s):
        s.cam = campo_cabeza(s.m, s.P); s.pm = {}; es = float(np.linalg.norm(s.m.piezas['Cabeza']['pivote'])/np.linalg.norm(s.P['Cabeza']))
        for l in 'DI':
            for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar'): V_ = np.concatenate([c[0] for c in s.m.piezas[n + l]['caras']])/es - s.P[n + l]; V_ = np.unique(V_.round(2), axis=0); s.pm[n + l] = V_[::max(1, len(V_)//(26 if n != 'Mano' else 16))]
        s.pp = np.linspace(-.95, 1.0, 26)
    def empuje(s, p, W, pos, l):
        """Cuánto hay que correr esa mano (en el mundo)."""
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]
        if l == 'I' and float(p['basL'][0]) < .5 and 'Baston' in W: a = uni(W['Baston'] @ s.ma['I']['a']); X.append(pos['Baston'] + s.pp[:, None]*a); r.append(np.where(s.pp > .74, s.PALO + .040, s.PALO))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))                                      # muy adentro ya no se sabe para dónde salir: por el costado de ese brazo
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u
    def resolver(s, p):
        if not hasattr(s, 'cam'): s.prepara()
        me = dict(s._mem); r = Bipedo.resolver(s, p); p2 = None
        for v in range(4):
            o, W, pos = r; juntas = float(p['dosm'][0]) > .5; E = {l: s.empuje(p, W, pos, l) for l in 'DI'}
            if all(e is None or np.linalg.norm(e) < .002 for e in E.values()): break
            if juntas: q = max((e for e in E.values() if e is not None), key=np.linalg.norm); E = {'D': q, 'I': q}
            if p2 is None: p2 = {k: np.array(x, float) if k in ('manoD', 'manoI') else x for k, x in p.items()}
            for l, e in E.items():
                if e is None: continue
                q = p2['mano' + l]; w = q[10:13]; A = sum(k*G for k, G in zip(w, (W['Torso'], W['Cabeza'], W[s.raiz])))/max(1e-6, w.sum()); q[:3] += np.linalg.solve(A, e*1.02)
            s._mem = dict(me); r = Bipedo.resolver(s, p2)
        return r

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = S['PLANTA'] - m.piezas['PieD']['pivote']; G, a, f, n = R._ejes_arma()
    e = Cuerpo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.22, lado='I', codos=15.0)
    e.frente = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic, e.largo = 0.0, 6.0
    def vueltas(rit, sim): n_ = round(e.largo*rit/sim); return sim*n_*e.tic/e.largo                                       # grados girados: en cada animación da vueltas justas, así empalma
    e.vueltas = vueltas; return e

def choques_cola(P, W, pos):
    L = []; k = 1.0 if not S['ella'] else .88; L.append((pos['Cadera'] + W['Cadera'] @ (V(0, .800, .020) - P['Cadera']), W['Cadera'], V(.30*k, .19, .25*k)))
    for l in 'DI':
        for a, b, ra in (('Muslo', 'Canilla', .235), ('Canilla', 'Pie', .205)): d = pos[b + l] - pos[a + l]; h = np.linalg.norm(d); L.append(((pos[a + l] + pos[b + l])/2, M_(d, W[a + l][:, 0]), V(h/2 + ra*.8, ra*k, ra*k)))
    return L
def choques_velo(P, W, pos): T = W['Torso']; return [(pos['Torso'] + T @ (V(0, 1.240, -.015) - P['Torso']), T, V(.345, .235, .300)), (pos['Torso'] + T @ (V(0, 1.02, -.02) - P['Torso']), T, V(.265, .30, .275)), (pos['Cuello'] + W['Cuello'] @ V(0, .03, 0), W['Cuello'], V(.19, .16, .19))]
def choques_lazo(P, W, pos, l):
    L = choques_velo(P, W, pos)
    for a, b, r in (('Brazo', 'Antebrazo', .20), ('Antebrazo', 'Mano', .20)): d = pos[b + l] - pos[a + l]; h = np.linalg.norm(d); L.append(((pos[a + l] + pos[b + l])/2, M_(d, W[a + l][:, 0]), V(h/2 + r*.6, r, r)))
    return L

def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); ella = S['ella']; hay = lambda n: n in m.piezas; N1 = []
    for l, h in (('D', 0), ('I', .3)): N1 += [('Oreja' + l, pu('Oreja' + l), 7.4 + h, .30, 18, .30, .01, .02), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]
    for n, hz, ze, lim, aire, peso in (('Grimorio', 2.9, .30, 30, .3, .30), ('Estuche', 3.4, .30, 26, .2, .30), ('Frasco0', 3.0, .22, 40, .3, .5), ('Frasco1', 3.3, .22, 40, .3, .5), ('Frasco2', 3.1, .22, 40, .3, .5)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    for n in ('FarolB', 'Papeles', 'Campana0', 'Campana1', 'Campana2', 'Campana3'):
        if hay(n): N1.append((n, V(0, -float(np.linalg.norm(pu(n))), 0) if n[:4] == 'Camp' else pu(n), 0, 1.6, 115, .6 if n != 'Papeles' else 1.4, 1.0, .03))
    ch = lambda W, pos: choques_cola(P, W, pos); C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(4.7, 2.7), amortigua=.42, aire=.6, peso=.05, tope=.42, base=.55, choca=ch, suelo=[.12, .11, .10, .095, .09, .085, .08, .075, .075]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(4.0, 4.0), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.05)]
    ve = lambda W, pos: choques_velo(P, W, pos)
    if not ella: C_ += [Cadena(e, [f'Punta{i}' for i in range(5)], R.CADENAS['Punta']['punta'], hz=(4.6, 2.5), amortigua=.30, aire=.9, peso=.22, tope=.50, base=.40), Cadena(e, ['Farol'], pu('Farol') + P['Farol'], hz=(0, 0), aire=1.8, peso=1.0, base=2.6)]
    else:
        for i in range(5): n = f'Velo{i}_'; C_.append(Cadena(e, [f'{n}{j}' for j in range(4)], R.CADENAS[n]['punta'], hz=(4.2, 2.5), amortigua=.34, aire=1.1, peso=.42, tope=.45, base=.62, choca=ve))
        for l in 'DI': C_.append(Cadena(e, [f'Lazo{l}{j}' for j in range(7)], R.CADENAS['Lazo' + l]['punta'], hz=(2.6, 1.1), amortigua=.30, aire=2.6, peso=.10, tope=.60, base=.80, choca=lambda W, pos, l=l: choques_lazo(P, W, pos, l), suelo=.05))
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R), Manga(e, R, 'D'), Manga(e, R, 'I')], [encima])
