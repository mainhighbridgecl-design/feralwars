"""Esqueleto del Bobtail samurái jugable, él y ella: lo del gato negro (negro_huesos.py), con una sola katana, para una o dos manos, y su vaina.

  dosm      la izquierda agarra el mango: (cuánto, en qué punto, hacia dónde van los dedos)
  gir       grados que la katana gira en la mano, de canto
  vai       1: guardada en la vaina, en la cadera izquierda. Con la derecha en el mango (bobtail_clips.EN_VAINA) sacarla o guardarla no da ningún salto
  sue       la katana suelta (cuánto, lugar, hacia dónde apunta la hoja, hacia dónde mira el filo): en el aire, sobre las rodillas o clavada
  ve        cuánto se ve
  colaF, cola, eriza, tela, asoma, homb, sonrie, grune, lengua, parpB, pupila, rubor   como en los Maine Coon; la cola es un pompón de tres huesos
"""
import math
import numpy as np
from prismas import *
import bipedo, esfinge_huesos as EH
from bipedo import *
from pano import elipsoide, capsula
import esfinge_cuerpo as C, bobtail_ropa as T, negro_dientes as DI
from esfinge_cuerpo import S
from esfinge_huesos import _dirs, _curva_n, _tope, campo_cabeza, Tela, choques_velo, choques_cola
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(.15, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=0.0, rubor=0.0, eriza=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), dosm=(0, -.150, 0, 0, 1), gir=0.0, vai=0.0, ve=1.0, sue=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1), tela=(.45, 78), asoma=(0, 0), mundo=0.0, homb=(0, 0, 0, 0, 0, 0))
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.014, manoI=.014, cola=.05, colaF=.03, sonrie=.02, grune=.02)

def formas_cola(n):
    """0: parado, 1: caído, 2: hacia un lado, 3: echado hacia atrás."""
    b = V(0, .812, -.140); q = lambda L: _curva_n([b + V(*p) for p in L], n)
    return [q(L) for L in (((0, 0, 0), (0, .04, -.06), (0, .13, -.11), (0, .23, -.12)), ((0, 0, 0), (0, -.02, -.08), (0, -.07, -.15), (0, -.15, -.20)), ((0, 0, 0), (.05, .02, -.07), (.12, .05, -.12), (.19, .10, -.14)), ((0, 0, 0), (0, .005, -.08), (0, .015, -.16), (0, .03, -.25)))]

def extras(R):
    n9 = C.N_COLA; FO = formas_cola(n9); C0 = _dirs(C.JUNTAS); ella = S['ella']
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        for l in 'DI':                                            # la muñeca que gira se lleva la mitad del antebrazo
            ej = uni(P['Mano' + l] - P['Antebrazo' + l]); q = cuat(o['Mano' + l]['r']); s_ = float(np.dot(q[:3], ej)); an = 2*math.atan2(s_, float(q[3])); an = (an + math.pi) % TAU - math.pi; G = eje_giro(ej, an*.55); o['Antebrazo' + l]['r'] = o['Antebrazo' + l]['r'] @ G; W['Antebrazo' + l] = W['Antebrazo' + l] @ G; o['Mano' + l]['r'] = G.T @ o['Mano' + l]['r']
        for a, b, pa in C.MEDIOS:
            for l in 'DI': poner(a + l, mezcla_giro(I3, o[b + l]['r'], .5))
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/9)); poner('Mandibula', giro(x=bo))
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); poner('Hocico' + l, giro(-7*g - 2*max(0, s), 0, sg*(5*g + 3*max(0, s))), (sg*.010*max(0, s), .026*g + .010*max(0, s) - .004*max(0, -s), .004*g)); poner('Comisura' + l, I3, (sg*(.016*max(0, s) + .004*g), .030*max(0, s) - .026*max(0, -s) + .010*g, -.010*max(0, s)))
            k = DI.colmillo(bo, g); poner('Colmillo' + l, e=(1, k, 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-24*b))); poner('PupilaG' + l, e=max(.002, v('pupila'))); q_ = suave((v('parpado' + l) - .90)/.06)*(1 - fe); poner('Pupila' + l, o['Pupila' + l]['r'], e=np.asarray(o['Pupila' + l]['s'], float)*(1 - .12*q_)) if q_ > .01 else None; poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 5*g + 4*max(0, s))))
        g = max(v('grune'), v('grune', 1)); poner('Dientes', e=max(.002, min(1, max(ab*1.6 - .3, g*1.5 - .4)))); poner('DientesB', e=max(.002, min(1, max(ab*1.6 - .3, g - .3)))); poner('Arrugas', e=max(.002, min(1, g*1.6 - .25)))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2 + 8*ba), (0, -.008*ba, .110*sa)); poner('Lengua1', giro(46*ba), (0, 0, .030*sa))
        # ---- las hombreras acompañan a medias al brazo
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.26*az)) @ rz(sg*math.radians(max(-12, min(38, .46*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        # ---- la cola
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .55)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*(.35 + .65*u) + pu*max(0, u - .55)/.45)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t; t = Ry_ @ t; Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        er = v('eriza'); poner('Pincel', e=max(.002, 1 - er)); poner('PincelE', e=max(.002, er))
        for i in range(n9): poner(f'PeloC{i}', e=max(.002, 1 - er)); poner(f'ColaE{i}', e=max(.002, er))
        # ---- la vaina: sentado, acostado o montado, la punta se levanta para no enterrarse
        K = e.kat; Rc = W['Cadera']; g_ = pos['Cadera'] + Rc @ (K['gv'] - P['Cadera']); d = Rc @ K['av']; La = T.LARGO() + .10; RV = I3; f_ = r0[1] if v('raiz', 1) > -.05 else -99.0
        if g_[1] + d[1]*La < f_ + .075: y = max(-.95, min(.55, (f_ + .075 - g_[1])/La)); h = V(d[0], 0, d[2]) + R0 @ V(.25, 0, -.35); RV = lleva(d, uni(uni(h*V(1, 0, 1))*math.sqrt(1 - y*y) + V(0, y, 0)))
        if e.lib is None: e.lib = lejos(K['gv'], K['av'], La, [(P[a], P[b]) for a, b in PIERNA])
        d1 = RV @ d; pi_ = [(pos[a], pos[b]) for a, b in PIERNA]; r_ = [min(x, y) for x, y in zip((.185, .160), e.lib)]; mal = lambda an: any(x < y for x, y in zip(lejos(g_, ry(-math.radians(an)) @ d1, La, pi_), r_))
        if mal(0.0):                                                                                                        # con las piernas abiertas (montado) la vaina se abre para afuera
            lo, hi = 0.0, next((an for an in range(4, 72, 4) if not mal(an)), 70.0); lo = max(0.0, hi - 4.0)
            for _ in range(6): md = (lo + hi)/2; lo, hi = (md, hi) if mal(md) else (lo, md)
            RV = ry(-math.radians(hi)) @ RV
        poner('Vaina', Rc.T @ RV @ Rc)
        # ---- la katana
        n = 'Mandoble'; poner(n, eje_giro(K['s'], math.radians(v('gir'))), e=max(.002, v('ve'))); k = v('vai'); q = p['sue']; ks = float(q[0])
        if k > .001: e.suelto(n, mz(pos[n], g_ - RV @ d*T.GUARDA, k), mezcla_giro(W[n], RV @ Rc @ K['Rv'], k), o, W, pos)
        if ks > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); a_ = uni(Rm @ uni(q[4:7])); fr = Rm @ np.array(q[7:10], float); fr = fr - a_*np.dot(fr, a_); fr = uni(fr) if np.linalg.norm(fr) > .02 else marco(a_)[0]; e.suelto(n, mz(pos[n], rm + Rm @ np.array(q[1:4], float), ks), mezcla_giro(W[n], M_(a_, fr) @ M_(K['a'], K['f']).T, ks), o, W, pos)
        b_ = math.sin(e.vueltas(30, 360)*math.pi/180) if e.largo > 1 else 0.0; u_ = lambda rit, sim: math.radians(e.vueltas(rit, sim)) if e.largo > .5 else 0.0
        poner('AlaD', rz(-u_(24, 90 if ella else 180)), e=1 + .02*b_); poner('AlaI', rz(u_(30, 360 if ella else 45)), e=1 + .03*b_); poner('Aureola', ry(math.radians(16*b_)), (0, .012*b_, 0))
        for n in e.m.orden:
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

# ------------------------------------------------------------------------------ las telas
COLGANTES = ('Bolsa', 'Soga', 'Frasco')
PIERNA = (('MusloD', 'CanillaD'), ('CanillaD', 'PieD'))
def lejos(g, d, L, seg):
    """Qué tan lejos pasa la vaina (desde un palmo después de la boca) de cada tramo de la pierna."""
    p = g + d*np.linspace(.22, 1, 14)[:, None]*L; r = []
    for a, b in seg: a, b = np.asarray(a, float), np.asarray(b, float); u = np.clip((p - a) @ (b - a)/((b - a) @ (b - a)), 0, 1); r.append(float(np.linalg.norm(p - a - u[:, None]*(b - a), axis=1).min()))
    return r
class Falda(EH.Falda):
    def vista(s, W, pos): E = EH.Falda.vista(s, W, pos); E.vaina = hojas_de(s.e, W, pos)[1] if 'Vaina' in W else None; return E
    def __init__(s, e, R): Tela.__init__(s, e, R, 'Cadera', R.nueva_falda(), R.FALDA['X0'], R.FALDA['campo']); s.ag = R.FALDA['agarre']; s.Q = [(n, e.P[n], punta(e.m, e.P, n)) for n in COLGANTES if n in e.m.piezas]; s.uv = {n: s.c.busca((P + v_)[None])[0] for n, P, v_ in s.Q}; s.r0 = {n: s.c.punto(s.uv[n][None])[0] for n, _, _ in s.Q}
    def arranca(s, W, pos):
        """Una pose que empieza con las piernas abiertas las dejaba por fuera de la falda: al empezar, las piernas van desde su reposo hasta su lugar."""
        r = Tela.arranca(s, W, pos)
        if r[0] is not None:
            P = s.e.P; W0, p0 = dict(W), dict(pos); A = W['Cadera']
            for n in P:
                if n.startswith(('Muslo', 'Canilla', 'Pie', 'Garra', 'Torso', 'Cola')): W0[n] = A; p0[n] = pos['Cadera'] + A @ (P[n] - P['Cadera'])
            a, b = (np.array(s.R.choques_falda(s.vista(*q)), float) for q in ((W0, p0), (W, pos))); ag = s.en_madre(s.ag, W, pos)
            for i in range(70): k = suave(min(1, i/50)); s.p.paso(ag, [x*(1 - k) + y*k for x, y in zip(a, b)], 1/60, np.zeros(3))
        return r
def hojas_de(e, W, pos):
    """La katana y la vaina como cápsulas, para que la capa no las atraviese."""
    K = e.kat; a = W['Mandoble'] @ K['a']; g = pos['Vaina']; return [(pos['Mandoble'] - a*.20, pos['Mandoble'] + a*T.LARGO()), (g, g + W['Vaina'] @ K['av']*(T.LARGO() + .06))]
class Manto(EH.Manto):
    def paso(s, p, o, W, pos, dt, vi):
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.agarre(W, pos); ac, lim = (float(q) for q in p['tela']); L = s.R.choques_capa(s.vista(W, pos)) + [capsula(a, b, .075, .065) for a, b in hojas_de(s.e, W, pos)]; s.p.paso(ag, L, dt, vi + ve*ac); T_ = W['Torso']; X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, uni(-T_[:, 1]*.94 - T_[:, 2]*.30 + T_[:, 0]*.14), lim, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)

GU_ = T.GUARDA
class Cuerpo(EH.Cuerpo):
    """Las manos y las hojas resbalan por fuera de la cabeza."""
    AIRE, PALO = .012, .036
    def prepara(s): EH.Cuerpo.prepara(s); s.pp = np.linspace(-.22, T.LARGO() + GU_, 18)
    def empuje(s, p, W, pos, l):
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]
        if l == 'I' and float(p['vai'][0]) < .4 and float(p['sue'][0]) < .4 and 'Mandoble' in W: X.append(pos['Mandoble'] + s.pp[:, None]*(W['Mandoble'] @ s.kat['a'])); r.append(np.full(len(s.pp), s.PALO))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = S['PLANTA'] - m.piezas['PieD']['pivote']
    e = Cuerpo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=None, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.22, lado='D', codos=15.0)
    E0 = C.Postura0(m); G, a, f, s = T.ejes_katana(); gv, av, fv = T.vaina_ejes(E0); e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.kat = dict(a=a, f=f, s=s, gv=gv, av=av, fv=fv, Rv=M_(av, fv) @ M_(a, f).T); e.lib = None
    e.frente = f; d, n, _ = R.EJES_MANO['D']; e.pellizco = d*.150 + n*.058; e.R = R; e.tic, e.largo = 0.0, 6.0
    def vueltas(rit, sim): n_ = round(e.largo*rit/sim); return sim*n_*e.tic/e.largo
    e.vueltas = vueltas; return e

def choques_pelo(P, W, pos):
    """La melena y las cintas no entran en la espalda."""
    T_ = W['Torso']; en = lambda q: pos['Torso'] + T_ @ (np.asarray(q, float) - P['Torso']); return choques_velo(P, W, pos) + [(en((0, 1.22, -.255)), T_, V(.27, .25, .150))]
def choques_rabo(P, W, pos): return choques_cola(P, W, pos)
def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); ella = S['ella']; hay = lambda n: n in m.piezas; N1 = []
    for l, h in (('D', 0), ('I', .3)): N1 += [('Oreja' + l, pu('Oreja' + l), 7.4 + h, .30, 18, .30, .01, .02), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]
    for n, hz, ze, lim, aire, peso in (('Bolsa', 2.9, .30, 30, .3, .30), ('Soga', 3.2, .26, 34, .3, .35), ('Frasco', 3.0, .22, 40, .3, .5), ('Cinta', 3.2, .20, 80, .5, .8), ('Lazo', 4.2, .26, 12, .3, .2)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(7.0, 5.0), amortigua=.24, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_rabo(P, W, pos), suelo=[.13, .17, .20]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(4.0, 4.0), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.05)]
    for n, k in R.CADENAS.items(): C_.append(Cadena(e, k['h'], k['punta'], hz=(4.4, 2.6), amortigua=.32, aire=1.1, peso=.38, tope=.45, base=.62, choca=lambda W, pos: choques_pelo(P, W, pos)))
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R)], [encima])
