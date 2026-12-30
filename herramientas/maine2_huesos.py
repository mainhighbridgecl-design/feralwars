"""Esqueleto del Maine Coon del estilo nuevo, él y ella: el del Esfinge (esfinge_huesos.py) con un mandoble, para una o dos manos.

  dosm      la izquierda agarra el mango: (cuánto, en qué punto, hacia dónde van los dedos)
  gir       grados que el mandoble gira en la mano, de canto
  sue       el mandoble suelto (cuánto, lugar, hacia dónde apunta la hoja, hacia dónde mira el filo): en el aire o clavado
  ve        cuánto se ve
  Lo demás (sonrie, grune, colaF, cola, eriza, tela, asoma, homb, pupila) es igual al del Esfinge.
"""
import math
import numpy as np
import bipedo, esfinge_huesos as EH, maine2_ropa as Q, negro_dientes as DI
from esfinge_huesos import *
from esfinge_huesos import _tope
from pano import elipsoide, capsula
import esfinge_cuerpo as C
from esfinge_cuerpo import S
PROPIO = dict(EH.PROPIO, dosm=(0, -.150, 0, 0, 1), gir=0.0, ve=1.0, sue=(0, 0, 0, 1, 0, 1, 0, 0, 0, 1)); AT = dict(EH.AT, manoD=.014, manoI=.014)
_ext = EH.extras
def extras(R):
    base = _ext(R); n9 = C.N_COLA
    def f(e, p, poner, o, W, pos):
        base(e, p, poner, o, W, pos); v = lambda k, i=0: float(p[k][i]); bo = v('boca'); R0, r0 = W[e.raiz], pos[e.raiz]
        for i, l in enumerate('DI'): poner('Colmillo' + l, e=(1, max(DI.colmillo(bo, v('grune', i)), min(1.0, max(0.0, v('sonrie', i) - .55)*2.4)), 1))                          # con la media sonrisa se le asoma el colmillo
        poner('Asoma', e=max(.002, min(1.0, 1.6 - bo/3))); er = v('eriza')
        for i in range(n9): poner(f'PeloC{i}', e=max(.002, 1 - er)); poner(f'ColaE{i}', e=max(.002, er))
        K = e.kat; n = 'Mandoble'; poner(n, eje_giro(K['s'], math.radians(v('gir'))), e=max(.002, v('ve'))); q = p['sue']; ks = float(q[0])
        if ks > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); a_ = uni(Rm @ uni(q[4:7])); fr = Rm @ np.array(q[7:10], float); fr = fr - a_*np.dot(fr, a_); fr = uni(fr) if np.linalg.norm(fr) > .02 else marco(a_)[0]; e.suelto(n, mz(pos[n], rm + Rm @ np.array(q[1:4], float), ks), mezcla_giro(W[n], M_(a_, fr) @ M_(K['a'], K['f']).T, ks), o, W, pos)
        for n in e.m.orden:
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

# ------------------------------------------------------------------------------ las telas
COLGANTES = ('Ovillo', 'Sonajero', 'Bolsa')
def hoja_de(e, W, pos):
    """El mandoble como cápsula, para que la capa no lo atraviese."""
    a = W['Mandoble'] @ e.kat['a']; return pos['Mandoble'] - a*(Q.MANGO - Q.GUARDA), pos['Mandoble'] + a*(Q.GUARDA + Q.LARGO())
class Falda(EH.Falda):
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
class Manto(EH.Manto):
    def paso(s, p, o, W, pos, dt, vi):
        s.arranca(W, pos); ve = s.lleva_aire(pos, dt); ag = s.agarre(W, pos); ac, lim = (float(q) for q in p['tela']); L = list(s.R.choques_capa(s.vista(W, pos)))
        if float(p['ve'][0]) > .5: L.append(capsula(*hoja_de(s.e, W, pos), .075, .065))
        s.p.paso(ag, L, dt, vi + ve*ac); T_ = W['Torso']; X = s.p.x.reshape(s.p.F, s.p.C, 3); _tope(X, ag, uni(-T_[:, 1]*.95 - T_[:, 2]*.30), lim, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)

class Cuerpo(EH.Cuerpo):
    """Las manos y la hoja resbalan por fuera de la cabeza."""
    AIRE, PALO = .014, .050
    def prepara(s): EH.Cuerpo.prepara(s); s.pp = np.linspace(-(Q.MANGO - Q.GUARDA), Q.LARGO() + Q.GUARDA, 20)
    def empuje(s, p, W, pos, l):
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]
        if l == 'I' and float(p['sue'][0]) < .4 and 'Mandoble' in W: X.append(pos['Mandoble'] + s.pp[:, None]*(W['Mandoble'] @ s.kat['a'])); r.append(np.full(len(s.pp), s.PALO))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q_ = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q_); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q_ + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = S['PLANTA'] - m.piezas['PieD']['pivote']
    e = Cuerpo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=None, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.22, lado='D', codos=15.0)
    G, a, f, s = Q.ejes(); e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.kat = dict(a=a, f=f, s=s); e.frente = f; e.R = R; e.tic, e.largo = 0.0, 6.0
    def vueltas(rit, sim): n_ = round(e.largo*rit/sim); return sim*n_*e.tic/e.largo
    e.vueltas = vueltas; return e

def choques_rabo(P, W, pos):
    """La cola no entra en la falda ni en las piernas, que en éste son anchas."""
    k = 1.12 if not S['ella'] else 1.0; return [(c, A, np.asarray(r, float)*k) for c, A, r in choques_cola(P, W, pos)]
def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); hay = lambda n: n in m.piezas and len(m.piezas[n]['caras']); N1, N2 = [], []
    for l, h in (('D', 0), ('I', .3)): N1 += [('Oreja' + l, pu('Oreja' + l), 7.4 + h, .30, 18, .30, .01, .02), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]
    for n, hz, ze, lim, aire, peso in (('Ovillo', 2.7, .26, 34, .3, .45), ('Sonajero', 3.1, .20, 44, .3, .6), ('Bolsa', 2.9, .30, 28, .3, .30)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    if hay('Cinta'): N1.append(('Cinta', V(0, -float(np.linalg.norm(pu('Cinta'))), 0), 0, 1.6, 178, .6, 1.0, .03))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(4.7, 2.7), amortigua=.42, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_rabo(P, W, pos), suelo=[.16, .15, .145, .14, .14, .14, .13, .12, .10]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(4.0, 4.0), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.05)]
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R)], [encima])
