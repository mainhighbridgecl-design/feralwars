"""Esqueleto del Mau egipcio jugable, él y ella: lo que tiene de propio sobre bipedo.py y esfinge_huesos.py.

  sonrie, grune, lengua, parpB, pupila, rubor     la cara, como en los Maine Coon
  tensa     cuánto se estira la cuerda (medidas del modelo, 0 a .48). Las palas se doblan lo justo para que la cuerda conserve su largo
  dosm      1: la mano derecha tiene la cuerda; la flecha y la cuerda van a donde quedó de verdad esa mano
  fle       (cuánto se ve la flecha, 1 en la cuerda / 0 en la mano)
  arcL      el arco suelto (cuánto, lugar, hacia dónde apunta la pala de arriba, hacia dónde saldría la flecha): clavado al lado, en el piso o girando en el aire
  colaF, cola, eriza, tela, asoma, homb           como en los Maine Coon
  Falda, Manto   tela de verdad (pano.py)
"""
import math
import numpy as np
from prismas import *
import bipedo, esfinge_huesos as EH
from bipedo import *
from pano import elipsoide, capsula
import esfinge_cuerpo as C, mau_ropa as T
from esfinge_cuerpo import S
from esfinge_huesos import _dirs, _curva_n, _tope, campo_cabeza, Tela, choques_velo, choques_cola
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(.15, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=0.0, rubor=0.0, eriza=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), tensa=0.0, dosm=0.0, fle=(0, 1), tamA=1.0, arcL=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1), tela=(.45, 78), asoma=(0, 0), mundo=0.0, homb=(0, 0, 0, 0, 0, 0))
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.014, manoI=.014, cola=.05, colaF=.03, sonrie=.02, grune=.02)
JALA = .48                                                       # hasta dónde se estira: más, y la punta de la flecha se sale del arco

def formas_cola(n):
    b = V(0, .812, -.140); e = V(-1, 1, 1); q = lambda L: [np.asarray(p, float)*e for p in L]
    return [_curva_n(q(L), n) for L in (
        [b, b + V(.03, -.04, -.18), b + V(.14, .10, -.36), b + V(.30, .38, -.40), b + V(.40, .70, -.32), b + V(.44, .98, -.26), b + V(.60, 1.16, -.26)],
        [b, b + V(.00, -.16, -.14), b + V(.02, -.42, -.26), b + V(.05, -.66, -.44), b + V(.10, -.72, -.68), b + V(.20, -.73, -.94), b + V(.36, -.72, -1.14)],
        [b, (.030, .420, -.320), (.220, .160, -.470), (.500, .110, -.420), (.740, .110, -.160), (.800, .110, .180), (.660, .120, .500), (.400, .140, .700)],
        [b, b + V(.05, -.08, -.20), b + V(.17, -.12, -.42), b + V(.36, -.04, -.64), b + V(.58, .10, -.82), b + V(.82, .24, -.96), b + V(1.06, .32, -1.08)])]

BULTOS = [('Cabeza', V(0, 1.780, .040), .325), ('Cabeza', V(0, 1.630, .300), .190), ('Pecho', V(0, 1.220, .0), .300), ('Torso', V(0, 1.000, .0), .265), ('Cadera', V(0, .770, .0), .275)]                # lo que la cuerda suelta no puede atravesar
class Cuerda:
    """El arco que se dobla. Todo en el marco del arco: a la pala de arriba, f hacia donde sale la flecha, s el costado."""
    def __init__(s, P):
        s.G, s.a, s.f, s.s = T.ejes_arco(); s.P = P; p = lambda x, y, z=0.0: s.a*x + s.f*y + s.s*z; s.N0 = p(T.ALTO_N, -T.TENSION); s.PR = p(*T.PASA); s.d0 = uni(s.PR - s.N0); s.pa = {}
        for z, l in ((1, 'A'), (-1, 'B')): p0, p1, q = (P[n] - s.G for n in (f'Pala{l}0', f'Pala{l}1', f'Cuerda{l}')); s.pa[l] = dict(z=z, p0=p0, p1=p1, q=q, L=float(np.linalg.norm(s.N0 - q)), D=s.N0 - q)
    def dobla(s, l, N):
        """(giro de la pala de adentro, de la de afuera, muesca) para que la cuerda llegue a N sin cambiar de largo."""
        k = s.pa[l]
        def en(t): A = eje_giro(s.s, -k['z']*t*.42); B = eje_giro(s.s, -k['z']*t*.58); return A, B, k['p0'] + A @ (k['p1'] - k['p0'] + B @ (k['q'] - k['p1']))
        lo, hi = -.12, 1.05
        for _ in range(16):
            t = (lo + hi)/2
            if np.linalg.norm(en(t)[2] - N) > k['L']: lo = t
            else: hi = t
        return en((lo + hi)/2)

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
            k = max(.55 + .12*max(0, s), min(1, max(ab, g*1.1))); poner('Colmillo' + l, e=(1, k, 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-24*b))); poner('PupilaG' + l, e=max(.002, v('pupila'))); q_ = suave((v('parpado' + l) - .90)/.06)*(1 - fe); poner('Pupila' + l, o['Pupila' + l]['r'], e=np.asarray(o['Pupila' + l]['s'], float)*(1 - .12*q_)) if q_ > .01 else None; poner('Rubor' + l, e=max(.002, v('rubor')))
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
        # ---- el arco
        MD = e.ma['D']; K = e.arco; poner('Arco', eje_giro(MD['n'], math.radians(v('arma'))), e=v('tamA')); k = v('arcL')
        if k > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); q = p['arcL']; ax = uni(Rm @ uni(q[4:7])); fr = Rm @ np.array(q[7:10], float); fr = fr - ax*np.dot(fr, ax); fr = uni(fr) if np.linalg.norm(fr) > .02 else marco(ax)[0]; e.suelto('Arco', mz(pos['Arco'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Arco'], M_(ax, fr) @ M_(K.a, K.f).T, k), o, W, pos)
        Wa, ga = W['Arco'], pos['Arco']; N = K.N0 - K.f*min(JALA, v('tensa')); w = suave((v('dosm') - .02)/.96)*(1 - k); MI = e.ma['I']; dedo = pos['ManoI'] + W['ManoI'] @ e.pellizco
        br = Wa.T @ (pos['AntebrazoD'] - ga); mu = Wa.T @ (pos['ManoD'] - ga); hb = br - mu; ta = (-T.TENSION - float(mu @ K.f))/min(-1e-3, float(hb @ K.f)) if abs(hb @ K.f) > .02 else 0.0
        if k < .5 and 0 < ta < 1.0:                               # suelta, la cuerda se apoya en el brazal en vez de cruzar el antebrazo
            x = mu + hb*ta; ls, la_ = float(x @ K.s), float(x @ K.a); fa = max(0.0, .112 - abs(ls))*max(0.0, 1 - abs(la_)/.30); N = N - K.s*math.copysign(fa*1.12, ls if abs(ls) > 1e-3 else 1.0)*(1 - suave((v('tensa') - .04)/.10))
        if w > .001: q = Wa.T @ (dedo - ga); w = w*(1 - suave((float(np.linalg.norm(q - N)) - .10)/.14)) if v('tensa') < .12 else w
        if w > .001: q = Wa.T @ (dedo - ga); at = max(T.TENSION - .03, min(T.TENSION + JALA + .04, float(-(q @ K.f)))); q = q + K.f*(float(-(q @ K.f)) - at); N = mz(N, q, w)
        li = (1 - w)*(1 - suave(v('tensa')/.10))
        if li > .01 and k < .999:                                 # suelta, la cuerda se apoya en la cara, el pecho o los muslos: cede en vez de atravesarlos
            for hu, c, r in BULTOS:
                if hu not in W: continue
                x = Wa.T @ (pos[hu] + W[hu] @ (c - P[hu]) - ga); r = r*(.93 if ella and hu != 'Cabeza' else 1)
                for l in 'AB':
                    q0 = K.pa[l]['p0'] + (K.pa[l]['q'] - K.pa[l]['p0']); d = N - q0; u = min(1.0, max(.30, float((x - q0) @ d)/float(d @ d))); y = q0 + d*u - x; h = float(np.linalg.norm(y))
                    if h < r: y = y + K.f*.35*r; y = y - K.a*float(y @ K.a); N = N + uni(y)*min(.20, (r - h)/u)*li
        for l in 'AB': A, B, q = K.dobla(l, N); poner(f'Pala{l}0', A); poner(f'Pala{l}1', B); poner(f'Cuerda{l}', (A @ B).T @ lleva(K.pa[l]['D'], N - q))
        ve, en = p['fle']; x, d = N, uni(K.PR - N); en = min(1.0, max(0.0, float(en)))
        if en < .999: xm, dm = Wa.T @ (dedo - ga), Wa.T @ (W['ManoI'] @ MI['d']); x = mz(xm, x, en); d = uni(mz(dm, d, en)) if dm @ d > -.9 else (d if en > .5 else dm)
        poner('Flecha', lleva(K.d0, d), x - K.N0, e=max(.002, float(ve)))
        fl = math.sin(e.vueltas(30, 360)*math.pi/180) if e.largo > 1 else 0.0
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(6 + 5*fl))) @ rz(math.radians(sg*4*fl)))
        up = uni(V(0, .2, 1)); poner('Aureola', eje_giro(Z_, math.radians(e.vueltas(30, 120)) if e.largo > 1 else 0.0))
        for n in e.m.orden:
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

# ------------------------------------------------------------------------------ las telas
COLGANTES = ('Bolsa', 'Soga', 'Frasco')
class Falda(EH.Falda):
    def __init__(s, e, R): Tela.__init__(s, e, R, 'Cadera', R.nueva_falda(), R.FALDA['X0'], R.FALDA['campo']); s.ag = R.FALDA['agarre']; s.Q = [(n, e.P[n], punta(e.m, e.P, n)) for n in COLGANTES if n in e.m.piezas]; s.uv = {n: s.c.busca((P + v_)[None])[0] for n, P, v_ in s.Q}; s.r0 = {n: s.c.punto(s.uv[n][None])[0] for n, _, _ in s.Q}
def palas_de(e, W, pos):
    """El arco como dos capsulas: de la empuñadura a cada punta."""
    q = lambda l: pos[f'Cuerda{l}']; return [(pos['Arco'], q('A')), (pos['Arco'], q('B'))]
class Manto(EH.Manto):
    def paso(s, p, o, W, pos, dt, vi):
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.agarre(W, pos); ac, lim = (float(q) for q in p['tela']); L = s.R.choques_capa(s.vista(W, pos)) + [capsula(a, b, .075, .075) for a, b in palas_de(s.e, W, pos)]; s.p.paso(ag, L, dt, vi + ve*ac); T_ = W['Torso']; X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, uni(-T_[:, 1]*.94 - T_[:, 2]*.30 + T_[:, 0]*.14), lim, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)

class Cuerpo(EH.Cuerpo):
    """Las manos y las palas resbalan por fuera de la cabeza."""
    AIRE, PALO = .012, .046
    def prepara(s): EH.Cuerpo.prepara(s); s.pp = [T.PALA[i][1] for i in range(2, len(T.PALA))]
    def empuje(s, p, W, pos, l):
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]
        if l == 'D' and float(p['arcL'][0]) < .5 and 'Arco' in W: K = s.arco; Q = np.array([K.a*z*x + K.f*y for z in (1, -1) for x, y in s.pp]); X.append(pos['Arco'] + Q @ W['Arco'].T); r.append(np.full(len(Q), s.PALO))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = S['PLANTA'] - m.piezas['PieD']['pivote']; G, a, f, s = T.ejes_arco()
    e = Cuerpo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.22, lado='D', codos=15.0)
    e.frente = f; e.agarre = {'D': G - e.P['ManoD']}; e.agarre['I'] = e.agarre['D']*V(-1, 1, 1); d, n, _ = R.EJES_MANO['I']; e.pellizco = d*.150 + n*.058; e.arco = Cuerda(e.P); e.R = R; e.tic, e.largo = 0.0, 6.0
    def vueltas(rit, sim): n_ = round(e.largo*rit/sim); return sim*n_*e.tic/e.largo
    e.vueltas = vueltas; return e

def choques_pelo(P, W, pos):
    """Lo que cuelga de la cabeza no entra en la espalda ni en el carcaj."""
    T_ = W['Torso']; en = lambda q: pos['Torso'] + T_ @ (np.asarray(q, float) - P['Torso']); return choques_velo(P, W, pos) + [(en((-.225, 1.36, -.375)), T_, V(.145, .21, .130)), (en((-.170, 1.17, -.365)), T_, V(.130, .22, .120))]
def choques_rabo(P, W, pos): T_ = W['Torso']; return choques_cola(P, W, pos) + [(pos['Torso'] + T_ @ (V(-.13, 1.02, -.36) - P['Torso']), T_, V(.16, .22, .15))]
def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); ella = S['ella']; hay = lambda n: n in m.piezas; N1 = []
    for l, h in (('D', 0), ('I', .3)): N1 += [('Oreja' + l, pu('Oreja' + l), 7.4 + h, .30, 18, .30, .01, .02), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]
    for n, hz, ze, lim, aire, peso in (('Bolsa', 2.9, .30, 30, .3, .30), ('Soga', 3.2, .26, 34, .3, .35), ('Frasco', 3.0, .22, 40, .3, .5)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(4.7, 2.7), amortigua=.42, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_rabo(P, W, pos), suelo=[.12, .14, .15, .155, .16, .16, .155, .145, .13]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(4.0, 4.0), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.05)]
    for n, k in R.CADENAS.items(): C_.append(Cadena(e, k['h'], k['punta'], hz=(4.4, 2.6), amortigua=.32, aire=1.1, peso=.38, tope=.45, base=.62, choca=lambda W, pos: choques_pelo(P, W, pos)))
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R)], [encima])
