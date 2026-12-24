"""Esqueleto del Lobo Feroz: lo que tiene de propio sobre bipedo.py.

  capucha   1 = puesta, 0 = echada hacia atrás (se da vuelta sobre la nuca y queda el bulto en la espalda)
  melena    la gola de pelo que se eriza con un solo número
  labio     levanta el labio de cada lado y se ven las encías
  panza     se infla cuando toma aire para soplar
  hacha     en la mano derecha (I); la otra mano la busca donde esté el mango
  casas     los hombros se inclinan para que el brazo no los atraviese
  ov        Merienda: asomada a la ventana, escondida adentro o caminando por el mundo
  Capa      tela de verdad (pano.py) con el tajo para la cola
"""
import math, random
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(capucha=1.0, melena=0.0, labio=(0, 0), lengua=(0, 0), panza=0.0, orejaE=1.0, desliza=0.0, rueda=0.0, tamH=1.0, hacL=(0, 0, 1, 1, 0, 1, 0, 0, 0, 1), hacB=0.0, cola=(0, 0, 0), tela=(.45, 80), asoma=(0, 0), mundo=0.0, veleta=0.0, post=(1, 1),
              ov=1.0, ovT=(0, 0, 0), ovC=(0, 0, 0), ovO=(0, 0), ovG=0.0, ovH=0.0, ovF=(0, 0), ovW=0.0, ovE=1.0, ovL=(0, 0, 0, 0, 0, 0, 0), lentesK=0.0, gorroK=0.0, careK=0.0, casaE=1.0, puerta=(0, 0, 1, 0))
AT = dict(cadera=-.035, giro=-.028, torso=0.0, cabeza=.040, manoD=.030, manoI=.030, melena=.05, cola=.04, arma=0.0, labio=.02)
AN_F = np.radians(np.arange(0, 96, 3.0)); L_F = np.array([.12, .20, .28])

def extras(R):
    CA_ = R.trofeos.CASA; OM = R.oveja.OV['M']; FA = R.trofeos.FALDAS; MEL = {f'Melena{j}_{i}': (g, uni(cruz(v, n))) for (j, i), (g, v, n) in R.MELENA.items()}; boca0 = R.hk(0, -.165, .470)
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']                                       # la cabeza se adelanta de golpe
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            k = v('labio', i); poner('Labio' + l, giro(-3*k, 0, sg*7*k), (sg*.006*k, .030*k, .004*k)); q = v('orejaE')
            if abs(q - 1) > 1e-3: o['Oreja' + l]['s'] = q
        sa, ba = p['lengua']; poner('Lengua0', rx(math.radians(10*ba)), (0, -.012*ba, .150*sa)); poner('Lengua1', rx(math.radians(52*ba)), (0, 0, .020*sa))
        # la capucha
        c = min(1, max(0, v('capucha'))); a = -math.radians(112*(1 - c)); s1 = 1.0 if c > .42 else max(.002, (c - .10)/.32); poner('Capucha', rx(a), e=s1); poner('CapuchaC', rx(a*.4), e=s1); poner('CapuchaBaja', rx(math.radians(-24*c)), e=max(.002, 1 - c/.5) if c < .5 else .002); poner('Nuca', e=max(.002, min(1, (.75 - c)/.5))); poner('PuntaCap'); poner('PuntaCap2')
        b = v('melena')
        for n, (g, ej) in MEL.items(): at = (1 - math.cos(math.radians(g)))/2; ta = suave((at - .22)/.30)*suave((c - .30)/.5); poner(n, eje_giro(ej, math.radians((10 + 52*b)*(1 - ta) - 10*ta)), e=mz(1, .42, ta)*(1 + .30*b*(1 - ta)))
        q = v('panza') + .10*(v('respira') - .3); poner('Panza', e=(1 + .15*q, 1 + .12*q, 1 + .30*q)); poner('Mono'); poner('Esclavina')
        # las casas de los hombros: se inclinan cuando el brazo sube
        for l, sg, n in (('D', 1, 'PajaD'), ('I', -1, 'CasaI')):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); k = min(1, max(0, (el + 8)/70)); poner(n, rz(sg*math.radians(24*k)), (-sg*.045*k, .055*k, 0), e=v('casaE') if n == 'CasaI' else None)
        poner('Letrero'); poner('VeletaP'); poner('Veleta', ry(math.radians(v('veleta')))); A = W['AntebrazoD']; d0 = uni(R.MUNECA - R.CODO); k = v('puerta', 3); an = 0.0
        if abs(k) > .001: d = A @ d0; n0 = A @ R.trofeos.PUERTA['n']; n0 = n0 - d*np.dot(n0, d); n1 = R0 @ np.array(p['puerta'][:3], float); n1 = n1 - d*np.dot(n1, d); an = math.atan2(float(np.dot(cruz(n0, n1), d)), float(np.dot(n0, n1)))*k          # los palos giran en el antebrazo para mostrar la puerta
        poner('PalosD', eje_giro(d0, an)); poner('Puerta'); poner('Aldaba'); poner('Munequera')
        for i, n in enumerate(('PostigoA', 'PostigoB')): _, _, sg, ab = CA_[n]; q = 1 - v('post', i); poner(n, eje_giro(CA_['V'], CA_['giro'][n]*q))
        # Merienda
        aO = v('ov'); poner('Ov', I3, OM @ (np.array(p['ovT'], float)*(1) + V(0, -.012*(1 - aO), -.165*(1 - aO))), e=v('ovE')); k = v('ovL'); Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        if k > .001: q = p['ovL']; e.suelto('Ov', mz(pos['Ov'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Ov'], Rm @ giro(q[5], q[4], q[6]) @ OM.T, k), o, W, pos)
        L_ = lambda M: OM @ M @ OM.T; poner('OvCuerpo', L_(giro(0, 0, 3*v('ovW')))); poner('OvCabeza', L_(giro(*p['ovC'])), OM @ V(0, .004*abs(v('ovW')), -.050*min(1, k)))
        fa, am = p['ovF']
        for i, f0 in enumerate((0, .5, .5, 0)): poner(f'OvPata{i}', L_(rx(math.radians(am*math.sin(TAU*(fa + f0))))))
        poner('OvCola', L_(giro(0, 26*v('ovW'), 0))); q = v('ovG')
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))): poner('OvOjo' + l, e=1.0 if q < .5 else .92); poner('OvParpado' + l, e=max(.002, 1.0 if q > .5 else 0)); poner('OvOreja' + l, L_(rz(math.radians(sg*v('ovO', i)))))
        poner('OvBoca', e=max(.002, v('ovH'))); poner('OvArete')
        # cola: alza, barre y se enrosca
        al, ba, en = p['cola']
        for i in range(6): poner(f'Cola{i}', giro(-al - en*.3, ba, 0) if i == 0 else giro(-en, ba*.35, 0))
        # faldones de lana: cada uno se abre lo justo para no atravesar los muslos
        poner('Cinto'); poner('Argolla'); poner('Disfraz'); H = W['Cadera'].T; Mu = [(H @ (pos['Muslo' + l] - pos['Cadera']), H @ (pos['Canilla' + l] - pos['Cadera'])) for l in 'DI']
        for n, (g, d) in FA.items():
            x0 = P[n] - P['Cadera']; an = AN_F; c_, s_ = np.cos(an), np.sin(an); v0 = uni(-Y1 + d*.10); ej = cruz(Y1, d); dn = cruz(ej, v0); D = v0*c_[:, None] - dn*s_[:, None]; X = x0 + D[:, None]*L_F[None, :, None]; mal = np.zeros(len(an), bool)
            for A, B_ in Mu: ab_ = B_ - A; tt = np.clip(((X - A) @ ab_)/np.dot(ab_, ab_), 0, 1); mal |= (np.linalg.norm(X - A - tt[..., None]*ab_, axis=2) < np.interp(tt, (0, .3, .6, 1), (.165, .190, .165, .130))).any(1)
            k = int(np.argmax(~mal)) if (~mal).any() else len(an) - 1; poner(n, eje_giro(ej, -an[k]))
        # el hacha
        MI = e.ma['I']; a0 = MI['a']; fi = R.EJES['Hacha'][1]; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Hacha', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamH')); B0_ = M_(a0, fi)
        k = v('hacB')
        if k > .001: C = W['Cabeza']; ax = uni(C @ V(-1, .06, .10)); fl = C @ V(.0, -.55, .85); fl = uni(fl - ax*np.dot(fl, ax)); e.suelto('Hacha', mz(pos['Hacha'], pos['Cabeza'] + C @ (boca0 - P['Cabeza']) - ax*.22, k), mezcla_giro(W['Hacha'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        k = v('hacL')
        if k > .001: q = p['hacL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Hacha', mz(pos['Hacha'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Hacha'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        # lo que se pone y se saca
        for a_, b_, q in (('LentesC', 'LentesP', v('lentesK')), ('GorroC', 'GorroP', v('gorroK')), ('Careta', 'CaretaP', v('careK'))): poner(a_, e=max(.002, 1 - 2.2*q)); poner(b_, e=max(.002, min(1, 2.2*q - 1.1)))
        poner('CadenaL', e=max(.002, 1 - 2.2*v('lentesK'))); q = v('careK'); [poner(n, e=max(.002, min(1, 2.2*q - 1.1))) for n in ('VellonP', 'VellonC')]
        for n in ('FaldaA', 'FaldaB', 'FaldaC', 'FaldaD', 'FaldaE', 'Manga0', 'Manga1', 'Manga2', 'Manga3'):
            if q > .3: o.setdefault(n, {'r': I3})['s'] = max(.002, 1 - 2.2*q)
        for n in e.m.orden:                                       # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


class Capa:
    """La capa cuelga de los hombros y choca con el cuerpo, las patas y la cola. tela = (cuánto aire la acompaña, ángulo máximo desde la espalda)."""
    def __init__(s, e, R): S = R.ropa_; s.e, s.S = e, S; s.p = Pano(S.plano_capa(), gravedad=bipedo.G_*1.10, aire=2.6, doblez=.10, roce=.14, corte=S.CORTE); s.ag = S.agarre_capa(); s.X0, s.M0 = S.CAPA['malla'], S.CAPA['marcos']; s.sueltas = [f'Capa{f}_{c}' for f in S.FHC for c in S.CHC]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Pecho'], pos['Pecho']; ag = t0 + (s.ag - P['Pecho']) @ T.T; ch = s.S.choques_capa(P, W, pos); ac, lim = (float(q) for q in p['tela'])
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Pecho']) @ T.T); s.x = t0.copy()
        ve = np.clip((t0 - s.x)/dt, -14, 14); s.x = t0.copy(); s.p.paso(ag, ch, dt, vi + ve*ac)
        X_ = s.p.x.reshape(s.p.F, s.p.C, 3); d = X_[1:] - ag[None]; L = np.linalg.norm(d, axis=2); ab = uni(-T[:, 1]*.97 - T[:, 2]*.24); c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))          # nunca se da vuelta por encima de la cabeza
        if mal.any(): q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X_[1:][mal] += ((bien - d)*.30)[mal].astype(np.float32); s.p.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55
        for (f, c), (x, R_) in s.p.marcos(s.S.FHC, s.S.CHC).items(): n = f'Capa{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Pecho'])); W[n], pos[n] = T @ o[n]['r'], x


def esqueleto(m, R):
    import importlib; R.ropa_ = importlib.import_module('lobo_feroz_ropa'); R.trofeos = importlib.import_module('lobo_feroz_trofeos'); R.oveja = importlib.import_module('lobo_feroz_oveja'); bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.CORVEJON; C = R.trofeos.CASA; C['giro'] = {}
    for n in ('PostigoA', 'PostigoB'): e, nn, sg, ab = C[n]; z = -C['U']*sg; C['giro'][n] = math.atan2(float(np.dot(np.cross(e, z), C['V'])), float(np.dot(e, z)))                                # cuánto gira para cerrarse
    e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=R.EJES['Hacha'][0], arma=None, centro=(0, 1.15, 0), planta=(0, bo[1], bo[2]), parpado=62, extras=extras(R), rodillas=.26, lado='I', codos=15.0)
    e.agarre = {'I': R.EJES['Hacha'][3] - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); N1, N2 = [], []
    for (j, i) in R.MELENA: n = f'Melena{j}_{i}'; N1.append((n, pu(n), 6.0 + .6*((i*7 + j*3) % 5)/4, .28, 26, .9, .06, .02))
    for l in 'DI': N1.append(('Mono' + l, pu('Mono' + l), 5.6 if l == 'D' else 5.1, .26, 26, 1.0, .10, .03)); N1.append(('Oreja' + l, pu('Oreja' + l), 8.4, .34, 24, .35, .02, .02))
    for n, hz in (('FaldaA', 3.9), ('FaldaB', 4.4), ('FaldaC', 4.1), ('FaldaD', 4.3), ('FaldaE', 4.0)): N1.append((n, pu(n), hz, .34, 36, .5, .12, .04))
    for i, hz in enumerate((3.1, 3.5, 3.3, 3.7)): N1.append((f'Manga{i}', pu(f'Manga{i}'), hz, .22, 50, .5, .5, .05))
    for i in range(2): N1.append((f'Trapo{i}', pu(f'Trapo{i}'), 0, 1.8, 120, 2.2, 1.0, .02)); N1.append((f'Tirita{i}', pu(f'Tirita{i}'), 0, 1.7, 120, 2.2, 1.0, .02))
    N1 += [('Argolla', V(0, -.08, .02), 0, 2.0, 46, .1, 1.0, .03), ('Aldaba', pu('Aldaba'), 0, 2.2, 60, .1, 1.0, .02), ('Letrero', V(0, -.10, 0), 0, 1.4, 60, .5, 1.0, .03), ('Careta', pu('Careta'), 2.6, .20, 34, .3, .6, .06), ('Canasta', pu('Canasta'), 2.4, .22, 30, .2, .6, .08), ('Harina', pu('Harina'), 3.4, .24, 26, .2, .5, .05), ('GorroC', pu('GorroC'), 3.0, .24, 40, .6, .6, .04), ('LentesC', V(0, -.24, .02), 3.4, .22, 24, .2, .5, .04), ('VeletaP', pu('VeletaP'), 9.0, .18, 12, .3, .02, .02), ('OvCola', pu('OvCola'), 5.0, .24, 30, .6, .1, .02)]
    N2 += [('Cencerro', V(0, -.10, 0), 0, 1.6, 90, .3, 1.0, .03), ('OvArete', V(0, -.02, 0), 0, 1.6, 90, .3, 1.0, .01)]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(6)], R.PUNTA_COLA, hz=(2.7, 1.7), amortigua=.34, aire=.8, peso=.10, tope=.46, base=.55), Cadena(e, ['PuntaCap', 'PuntaCap2'], R.hk(.042, .060, -.762), hz=(3.9, 2.5), amortigua=.26, aire=1.0, peso=.22, tope=.70, base=.42)]
    for i in range(2): C_.append(Cadena(e, [f'Cinta{i}a', f'Cinta{i}b'], pu(f'Cinta{i}b') + P[f'Cinta{i}b'], hz=(3.2, 2.3), amortigua=.24, aire=1.5, peso=.45, tope=.75, base=.70))
    return Inercia(e, [N1, N2], C_, [Capa(e, R)])
