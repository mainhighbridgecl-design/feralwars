"""Esqueleto del Maine Coon jugable: lo que tiene de propio sobre bipedo.py. La cara, la melena, la cola y la mantita son la mitad de su carácter.

  sonrie    cada comisura: 1 = sonrisa de oreja a oreja, -1 = puchero            grune     levanta el labio de cada lado y asoma el colmillo
  parpB     el párpado de abajo, que sube cuando sonríe con los ojos             pupila    0 = raya, 1 = redonda
  gola      se eriza la melena entera (0 a 1)                                    eriza     la cola de escobillón del susto
  colaF     cuánto de cada forma: alta (contento), baja (triste), envuelta (sentado) y recta (corriendo); lo que falta para 1 es la de siempre
  cola      sube, barre y sacude la punta, en grados
  dosm      la mano izquierda agarra el mango: (cuánto, en qué punto, hacia dónde van los dedos)
  homb      cuánto se corre cada hombrera para no meterse en la cara (maine_coon_despeja.py)
  espL      la espada deja la mano y queda en un lugar del suelo (clavada, apoyada): (cuánto, lugar, hacia dónde apunta, hacia dónde mira el filo)
  Mantita   tela de verdad (pano.py)
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(.15, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=0.0, rubor=0.0, gola=0.0, eriza=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), desliza=0.0, rueda=0.0, tamE=1.0, espL=(0, 0, 0, 1, 0, -1, 0, 0, 0, 1), tela=(.45, 80), ala=(0, 0), asoma=(0, 0), mundo=0.0, dosm=(0, -.115, 0, 0, 1), homb=(0, 0, 0, 0, 0, 0))
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.022, manoI=.022, gola=.05, cola=.05, colaF=.03, sonrie=.02, grune=.02)

def _dirs(P): P = [np.asarray(q, float) for q in P]; return [uni(b - a) for a, b in zip(P[:-1], P[1:])]
def _curva_n(L, n):
    """Direcciones de n tramos parejos a lo largo de una curva dada por puntos."""
    L = [np.asarray(q, float) for q in L]; cl = [(i/(len(L) - 1), q) for i, q in enumerate(L)]; X = np.array([curva(cl, u) for u in np.linspace(0, 1, 161)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); return _dirs([[np.interp(u*s[-1], s, X[:, k]) for k in range(3)] for u in np.linspace(0, 1, n + 1)])
def formas_cola(n):
    b = V(0, .800, -.215)
    return [_curva_n(q, n) for q in (
        [b, b + V(.02, .02, -.18), b + V(.08, .20, -.32), b + V(.14, .48, -.34), b + V(.16, .78, -.26), b + V(.20, 1.06, -.20), b + V(.34, 1.26, -.20)],                             # alta, con la punta doblada
        [b, b + V(.00, -.16, -.14), b + V(.02, -.42, -.24), b + V(.05, -.62, -.42), b + V(.10, -.67, -.68), b + V(.20, -.67, -.94), b + V(.36, -.66, -1.14)],                        # baja: arrastra por el piso
        [b, (.030, .420, -.300), (.200, .200, -.450), (.480, .150, -.400), (.730, .150, -.160), (.800, .150, .180), (.660, .160, .500), (.400, .180, .700)],                         # envuelta: por la izquierda hasta los pies
        [b, b + V(.05, -.04, -.20), b + V(.17, -.03, -.42), b + V(.36, .06, -.64), b + V(.58, .20, -.82), b + V(.82, .34, -.96), b + V(1.06, .42, -1.08)])]                          # recta: vuela hacia atrás y a un lado, sin taparle la espalda

def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); FA = [f'Faldon{i}' for i in range(6)] + ['Tabardo']; EJG = {n: eje for n, (g, d) in R.GOLA.items() for eje in (uni(cruz(-Y1, d)),)}; GO = dict(R.GOLA)
    NU = {}
    for p_ in 'AB':
        for c in range(5): d = R.polar(108 + 144*(c + .5)/5); NU[f'Nuca{p_}{c}'] = uni(cruz(-Y1, d))
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']                                                                                             # la cabeza se adelanta (rugir, mirar de cerca)
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/9)); C = W['Cabeza']; poner('Mandibula', giro(x=bo - 4.5*(1 - min(1, max(0, bo/14)))))                 # cerrada del todo, el mentón entra entre las bigoteras
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); poner('Hocico' + l, giro(-7*g - 2*max(0, s), 0, sg*(6*g + 4*max(0, s))), (sg*.010*max(0, s), .026*g + .012*max(0, s) - .005*max(0, -s), .004*g)); poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(12*s if s > 0 else 58*s))), e=1 + .24*max(0, s) - .14*max(0, -s)); k = max((.60, .44)[i], min(1, max(ab, g*1.1)))
            poner('Colmillo' + l, e=(1, k, 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b))); poner('PupilaG' + l, e=max(.002, v('pupila'))); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 5*g + 4*max(0, s))))
        g = max(v('grune'), v('grune', 1)); poner('Dientes', e=max(.002, min(1, max(ab*1.6 - .3, g*1.5 - .4)))); poner('DientesB', e=max(.002, min(1, max(ab*1.6 - .3, g - .3)))); poner('Arrugas', e=max(.002, min(1, g*1.6 - .25)))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2 + 8*ba), (0, -.008*ba, .120*sa)); poner('Lengua1', giro(46*ba), (0, 0, .030*sa))
        # ---- el pelo: se eriza con un número, y el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if n[:4] == 'Gorj' else .72)*(.10 + .90*fr) - .34*min(1, max(0, bo/40))*(1 - fr)*(1.0 if n[:4] == 'Gorj' else .5); poner(n, eje_giro(EJG[n], math.radians(46*k)), e=(1 + .20*max(0, k))*(1 - (.80 if n[:4] == 'Gorj' else .25)*suave((bo - 18)/24)*(1 - fr)**1.3))     # con la boca muy abierta, el pelo del mentón se hace a un lado
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k)))
        for n, ej in NU.items(): k = q*(1.0 if n[4] == 'A' else .75); poner(n, cae(.62) @ eje_giro(ej, math.radians(50*k)), e=1 + .16*max(0, k))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.50) @ eje_giro(uni(cruz(-Y1, V(sg, 0, -.4))), math.radians(44*q))); poner('PatillaB' + l, cae(.55 + .25*ab) @ eje_giro(uni(cruz(-Y1, V(sg, 0, .1))), math.radians(40*q + 26*ab)))
        poner('Copete', rx(math.radians(-22*q)), e=1 + .15*q)
        # ---- las trenzas cuelgan: aunque agache la cabeza, la gire o se incline, buscan el suelo y el medio de la espalda
        T_ = W['Torso']; T_ = lleva(T_ @ Y1, uni(mz(T_ @ Y1, R0 @ Y1, .75))) @ T_
        for n in ('TrenzaE0', 'TrenzaD0', 'TrenzaI0'):
            if n in P: A = W[e.padre[n]]; poner(n, A.T @ mezcla_giro(A, T_, .80 if n == 'TrenzaE0' else 1.0))
        # ---- las hombreras acompañan a medias al brazo; la rodillera, a la rodilla
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .45*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:]); poner('Rodillera' + l, mezcla_giro(I3, o['Canilla' + l]['r'].T, .42))
        # ---- los faldones se levantan con el muslo que tienen debajo
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in FA:
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); l = 'D' if d[0] > 0 else 'I'; lado = abs(d[0]) > .05; m_ = Mu[l] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .30))*(.95 if lado else .62)))
        # ---- la cola: mezcla de formas, encima barre y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A
        Ry_ = mezcla_giro(A, R0, .55)                                                                                   # no copia toda la inclinación de la cadera
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*(.35 + .65*u) + pu*max(0, u - .55)/.45)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t; t = Ry_ @ t; Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
            if i: poner(f'ColaE{i}', e=max(.002, v('eriza')))
        # ---- la espada
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Mandoble', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamE')); k = v('espL'); B0_ = M_(a0, e.filo)
        if k > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        # ---- alas de legendario
        a_, b_ = p['ala']
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(16 - 30*a_))) @ rz(sg*math.radians(-10 + 24*a_ + 26*b_))); poner('AlaP' + l, ry(math.radians(sg*(20 - 34*a_))) @ rz(sg*math.radians(-22 + 26*a_ + 30*b_)))
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


class Mantita:
    """Cuelga de los hombros y choca con la espalda, los brazos, las piernas y la cola. tela = (cuánto aire la acompaña, ángulo máximo desde la espalda)."""
    def __init__(s, e, R): s.e, s.R = e, R; s.p = Pano(R.plano_manta(), gravedad=bipedo.G_*1.05, aire=2.8, doblez=.12, roce=.16); s.ag = R.agarre_manta(); s.X0, s.M0 = R.MANTA['malla'], R.MANTA['marcos']; s.sueltas = [f'Manta{f}_{c}' for f in R.FHM[1:] for c in R.CHM]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Torso'], pos['Torso']; ag = t0 + (s.ag - P['Torso']) @ T.T; ch = s.R.choques_manta(P, W, pos); ac, lim = (float(q) for q in p['tela'])
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Torso']) @ T.T); s.x = t0.copy()
        ve = np.clip((t0 - s.x)/dt, -14, 14); s.x = t0.copy(); s.p.paso(ag, ch, dt, vi + ve*ac)
        X = s.p.x.reshape(s.p.F, s.p.C, 3); d = X[1:] - ag[None]; L = np.linalg.norm(d, axis=2); ab = uni(-T[:, 1]*.96 - T[:, 2]*.28); c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))              # nunca se le da vuelta sobre la cabeza
        if mal.any(): q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X[1:][mal] += ((bien - d)*.30)[mal].astype(np.float32); s.p.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55
        for (f, c), (x, R_) in s.p.marcos(s.R.FHM, s.R.CHM).items():
            if f: n = f'Manta{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Torso'])); W[n], pos[n] = T @ o[n]['r'], x

    def corrige(s, o, W, pos):
        """Al empezar y al terminar un clip la mantita viene mezclada con la del reposo, y un brazo que salió rápido hacia atrás ya la cruzó: se la deja siempre del lado de atrás del brazo."""
        P, T, t0 = s.e.P, W['Torso'], pos['Torso']; at = -T[:, 2]; F, C = len(s.R.FHM) - 1, len(s.R.CHM); X = np.array([t0 + T @ (np.asarray(o[n]['t'], float) + P[n] - P['Torso']) for n in s.sueltas]); em = np.zeros(len(X))
        for A, B, ra, rb in s.R.brazos_manta(W, pos):
            d = B - A; dp = d - at*(d @ at); Y_ = X - A; Y_ = Y_ - np.outer(Y_ @ at, at); t = np.clip((Y_ @ dp)/max(1e-9, dp @ dp), 0, 1); r = ra + (rb - ra)*t; l = np.linalg.norm(Y_ - t[:, None]*dp, axis=1); q = l < r
            if q.any(): falta = (A @ at + t*(d @ at) + np.sqrt(np.maximum(0, r*r - l*l)) - X @ at)*np.array([suave(max(0.0, (1 - a/b)/.30)) for a, b in zip(l, r)]); em = np.maximum(em, np.where(q, np.clip(falta, 0, .42), 0))
        if em.max() < .004: return
        q = em.reshape(F, C).copy()
        for f in range(1, F): q[f] = np.maximum(q[f], .85*q[f - 1])                                                      # lo que cuelga más abajo se va con ella
        z = np.zeros((F, 1)); q = np.maximum(q, .5*np.maximum(np.hstack([z, q[:, :-1]]), np.hstack([q[:, 1:], z])))
        for n, x, k in zip(s.sueltas, X, q.reshape(-1)): x = x + at*k; o[n] = {**o[n], 't': T.T @ (x - t0) - (P[n] - P['Torso'])}; pos[n] = x


def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma()
    e = Bipedo(m, R.MC.NOMBRE, R.MC.EJES_MANO, R.MC.EJE_OJO, eje_arma=a, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.24, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') else punta(m, P, n); N1, N2 = [], []
    for k in range(8): N1.append((f'Gola{k}', pu(f'Gola{k}'), 6.4 + .5*((k*3) % 5)/4, .30, 20, .8, .05, .02)); N1.append((f'Gorja{k}', pu(f'Gorja{k}'), 5.8 + .5*((k*2) % 5)/4, .28, 24, .9, .05, .02))
    for c in range(5): N1.append((f'NucaA{c}', pu(f'NucaA{c}'), 4.6 + .4*((c*2) % 5)/4, .26, 34, 1.1, .08, .02)); N1.append((f'NucaB{c}', pu(f'NucaB{c}'), 4.1 + .4*((c*3) % 5)/4, .26, 34, 1.1, .08, .02))
    for l, h in (('D', 0), ('I', .3)): N1 += [('Patilla' + l, pu('Patilla' + l), 5.0 + h, .28, 28, 1.0, .06, .02), ('PatillaB' + l, pu('PatillaB' + l), 5.4 + h, .30, 24, .9, .06, .02), ('Oreja' + l, pu('Oreja' + l), 8.6, .34, 20, .30, .01, .02)]
    N1 += [('Copete', pu('Copete'), 6.6, .28, 22, .8, .04, .02), ('Ovillo', pu('Ovillo'), 0, 1.9, 70, .4, 1.0, .06), ('Bolsa', V(0, -.10, 0), 3.4, .30, 26, .2, .30, .05), ('Tabardo', V(0, -.30, .02), 3.0, .30, 40, 1.2, .55, .02), ('Cinta', V(0, -.105, .006), 0, 1.5, 150, 1.0, 1.0, .02)]
    for i, hz in enumerate((3.9, 4.3, 4.0, 4.4, 3.8, 4.2)): N1.append((f'Faldon{i}', V(0, -.24, 0), hz, .34, 24, .3, .20, .02))
    N2 += [('Sardina', pu('Sardina'), 4.6, .22, 30, .3, .1, .02), ('Cascabel', V(0, -.050, 0), 0, 1.7, 100, .3, 1.0, .05)]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(4.7, 2.9), amortigua=.44, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=[.12, .16, .19, .21, .22, .23, .23, .22, .20]), Cadena(e, ['Trenza0', 'Trenza1', 'Trenza2'], R.TRENZA[-1] + V(0, -.05, 0), hz=(4.6, 3.0), amortigua=.30, aire=.8, peso=.45, tope=.60, base=.55),
          *[Cadena(e, [f'Trenza{l}{i}' for i in range(4)], R.TRENZA_L[-1]*V(sg, 1, 1) + V(0, -.12, 0), hz=(4.4, 2.8), amortigua=.42, aire=.6, peso=.60, tope=.55, base=.50, choca=lambda W, pos: R.choques_trenza(P, W, pos, False)) for l, sg in (('D', 1), ('I', -1))],
          Cadena(e, [f'TrenzaE{i}' for i in range(5)], R.TRENZA_E[-1] + V(0, -.16, 0), hz=(4.0, 2.3), amortigua=.34, aire=.7, peso=.55, tope=.80, base=.55, choca=lambda W, pos: R.choques_trenza(P, W, pos, True), suelo=.07),
          Cadena(e, ['NudoA0', 'NudoA1'], pu('NudoA') + P['NudoA'], hz=(4.4, 3.1), amortigua=.28, aire=1.4, peso=.40, tope=.60, base=.60), Cadena(e, ['NudoB0', 'NudoB1'], pu('NudoB') + P['NudoB'], hz=(4.8, 3.4), amortigua=.28, aire=1.4, peso=.40, tope=.60, base=.60)]
    return Inercia(e, [N1, N2], C_, [Mantita(e, R)])
