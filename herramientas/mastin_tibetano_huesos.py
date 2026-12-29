"""Esqueleto del Mastín tibetano jugable: los mismos campos del Maine Coon para pedir una postura (maine_coon_huesos.py) y lo que él tiene de propio.

  asa       cómo va girada la puerta respecto de la mano que la lleva (la calcula escudo(), en mastin_tibetano_clips.py)
  pta       la puerta deja el brazo y queda plantada: (cuánto, su centro, hacia dónde mira, hacia dónde queda arriba)
  far       el farol deja su gancho: (cuánto, de qué punto cuelga)                      toca      la argolla de la aldaba, en grados
  espL      lo mismo para la maza: (cuánto, lugar del mango, hacia dónde apunta la cabeza, hacia dónde mira una cara)
  pupila    0,62 = la de siempre, 1 = de noche o enternecido, 0,3 = del susto           bandera   cuánto flamea la banderita
  colaF     cuánto de cada forma: en alto (contento), baja (triste, dormido de pie), echada (sentado) y al viento (corriendo); lo que falta para 1 es la vuelta de siempre

La cola menea de lado a lado, entera, como los perros. El penacho cuelga: cada tramo busca que el pelo largo le quede abajo.
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano
from mastin_tibetano_copias import copia
HU = copia('maine_coon_huesos'); _dirs, _curva_n = HU._dirs, HU._curva_n
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(0, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=.62, rubor=0.0, gola=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), desliza=0.0, rueda=0.0, tamE=1.0, espL=(0, 0, 0, 1, 0, -1, 0, 0, 0, 1), tela=(.45, 80), ala=(0, 0), asoma=(0, 0), mundo=0.0, dosm=(0, -.115, 0, 0, 1), homb=(0, 0, 0, 0, 0, 0),
              asa=(0, 0, 0), pta=(0, .9, .76, .3, 0, 0, 1, 0, 1, 0), far=(0, 0, 1, .5), toca=0.0, bandera=1.0, duerme=0.0)
AT = dict(cadera=-.034, giro=-.028, torso=0.0, cabeza=.040, manoD=.024, manoI=.024, gola=.05, cola=.05, colaF=.04, sonrie=.02, grune=.02)                    # pesa más que el gato: la cadera sale antes y la cabeza llega después

def formas_cola(n):
    return [_curva_n(q, n) for q in (
        [(0, .85, -.235), (0, .90, -.42), (0, 1.03, -.58), (-.01, 1.20, -.66), (-.06, 1.38, -.66), (-.17, 1.50, -.61), (-.31, 1.49, -.57), (-.42, 1.38, -.56)],       # en alto
        [(0, .85, -.235), (0, .80, -.39), (0, .67, -.48), (0, .50, -.52), (-.01, .34, -.53), (-.03, .21, -.58), (-.06, .16, -.70), (-.10, .17, -.86)],            # baja: le llega a los talones
        [(0, .30, -.235), (-.05, .20, -.39), (-.21, .15, -.52), (-.46, .15, -.52), (-.72, .15, -.34), (-.86, .15, -.05), (-.84, .15, .26), (-.68, .15, .50)],      # echada: por su derecha, hasta los pies
        [(0, .85, -.235), (0, .90, -.43), (-.01, .97, -.64), (-.03, 1.03, -.86), (-.06, 1.06, -1.08), (-.10, 1.05, -1.30), (-.15, 1.00, -1.50), (-.20, .93, -1.68)])]      # al viento

def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); FA = [f'Faldon{i}' for i in range(6)] + ['FaldonM']; EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); NU = {n: uni(cruz(-Y1, d)) for n, d in R.NUCA.items()}; AR = {}
    for n, r in R.ARO.items(): q = cruz(uni(V(r[0]*.7, -.9, -.35)), r); AR[n] = (uni(q), min(1.0, float(np.linalg.norm(q))*1.3)) if np.linalg.norm(q) > .12 else (X_, 0.0)
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:                                                                                    # la cabeza se adelanta (ladrar, olfatear)
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1))
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s); poner('Hocico' + l, giro(-5*g - 2*s1, 0, sg*(5*g + 3.5*s1 - 2*tr)), (sg*(.012*g + .008*s1), .024*g + .012*s1 - .006*tr + .006*ab, 0), e=(1 + .03*s1, 1 - .28*g - .07*s1 - .04*ab, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(-sg*(10*s1 - 62*tr))), e=.60 + .75*s1 + .45*tr); poner('Colmillo' + l, e=(1, max(.42, .42 + .16*ab, min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); gr = 1 + .8*max(0, -v('parpado' + l) - .02); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*getattr(e, 'mira', .6))) @ rx(-math.radians(p['mirada'][1]*getattr(e, 'mira', .6))), e=gr); poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b))); poner('PupilaG' + l, e=max(.05, v('pupila'))); du = v('duerme') > .5 and fe <= .5; poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1))); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
        poner('Dientes', e=max(.002, min(1, g2*1.6 - .35))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba, .085*sa)); poner('Lengua1', giro(16*ba), (0, 0, .030*sa), e=(1, 1, 1 + .25*max(0, sa))); poner('Lengua2', giro(62*ba), None, e=(1, 1, .50 + 1.35*max(0, sa)))
        # ---- el pelo: se eriza con un número; el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .65)*(.10 + .90*fr) - .30*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .4); poner(n, eje_giro(EJG[n], math.radians(42*k)), e=(1 + .16*max(0, k))*(1 - (.55 if al else .15)*suave((bo - 18)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k)))
        for n, ej in NU.items(): k = q*(1.0 if n[4] == 'A' else .75); poner(n, cae(.60) @ eje_giro(ej, math.radians(46*k)), e=1 + .14*max(0, k))
        for n, (ej, w) in AR.items(): poner(n, cae(.42) @ eje_giro(ej, math.radians(38*q*w)), e=1 + .14*max(0, q))
        poner('Copete', rx(math.radians(-14*q)), e=1 + .10*max(0, q))
        # ---- las hombreras acompañan a medias al brazo; la rodillera, a la rodilla; los faldones se levantan con el muslo que tienen debajo
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(30, .45*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:]); poner('Rodillera' + l, mezcla_giro(I3, o['Canilla' + l]['r'].T, .42))
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in FA:
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); lado = abs(d[0]) > .05; m_ = Mu['D' if d[0] > 0 else 'I'] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .30))*(.95 if lado else .60)))
        # ---- la cola: mezcla de formas; encima sube, menea entera y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*min(1, .55 + .8*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.45*ba*min(1, 1.6*u))) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        for i in range(1, n9): poner(f'Pluma{i}')
        # ---- la maza y la puerta
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Mandoble', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamE')); k = v('espL'); B0_ = M_(a0, e.filo); Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        if k > .001: q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        G, S, U, N, c0 = e.puerta; w_ = np.asarray(p['asa'], float); L = float(np.linalg.norm(w_)); poner('Puerta', eje_giro(w_/L, L) if L > 1e-6 else I3); k = v('pta')
        if k > .001: q = p['pta']; N1 = uni(Rm @ uni(q[4:7])); U1_ = Rm @ np.array(q[7:10], float); U1_ = uni(U1_ - N1*np.dot(U1_, N1)); D1 = np.stack([cruz(U1_, N1), U1_, N1], 1) @ np.stack([S, U, N], 1).T; e.suelto('Puerta', mz(pos['Puerta'], rm + Rm @ np.array(q[1:4], float) + D1 @ (G - c0), k), mezcla_giro(W['Puerta'], D1, k), o, W, pos)
        a = W['Puerta'].T @ (W['ManoD'] @ e.ma['D']['a']); poner('Asa', eje_giro(N, math.atan2(-float(a @ U), -float(a @ S))*(1 - suave(k*1.4)))); poner('Argolla', eje_giro(S, math.radians(-v('toca')))); poner('Farol', lleva(U, uni(W['Puerta'].T @ (R0 @ Y1))))
        # ---- la banderita flamea; las guirnaldas de legendario
        T = max(.2, e.dura); n = max(1, round(1.25*T)); fa = TAU*n*e.tic/T; am = 9*v('bandera') + 5*min(2.5, abs(v('viento')))
        poner('Casco')
        for k in range(3): poner(f'Bandera{k}', eje_giro(e.asta, math.radians(am*(.7 + .5*k)*math.sin(fa - 1.25*k))))
        a_, b_ = p['ala']
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(8 - 22*a_))) @ rz(sg*math.radians(-6 + 18*a_ + 20*b_))); poner('AlaP' + l, ry(math.radians(sg*(10 - 26*a_))) @ rz(sg*math.radians(-8 + 24*a_ + 26*b_)))
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


class Frazada(HU.Mantita):
    """La mantita del Maine Coon con el tajo de atrás. El botón que lo cierra va cosido a la espalda de la armadura: de ahí para abajo son dos faldones sueltos, uno a cada lado de
    la cola. Sin ese punto fijo, al correr la cola levantaba la frazada entera y se la arrugaba en el cuello."""
    def __init__(s, e, R):
        super().__init__(e, R); s.p = Pano(R.plano_manta(), gravedad=bipedo.G_*1.05, aire=2.8, doblez=.16, roce=.16, corte=(R.CO_M, R.R0_M)); s.boton = [(R.R0_M, R.CO_M - 1), (R.R0_M, R.CO_M)]; s.b0 = np.mean([s.X0[q] for q in s.boton], 0) - e.P['Torso']; s.tira = [s.X0[q] - e.P['Torso'] - s.b0 for q in s.boton]
        paso = s.p.paso; s.p.paso = lambda ag, ch, dt, vi: paso(ag, ch, dt, vi, extra=s.en)
    def paso(s, p, o, W, pos, dt, vi): T, t0 = W['Torso'], pos['Torso']; s.en = {q: t0 + T @ (s.b0 + d*.35) for q, d in zip(s.boton, s.tira)}; super().paso(p, o, W, pos, dt, vi); s.cuelga(T, o, W, pos)
    def cuelga(s, T, o, W, pos, lim=66):
        """Los faldones nunca se dan vuelta para arriba: desde la fila del botón, ningún punto se aparta de la espalda más de lim grados."""
        q = s.p; X = q.x.reshape(q.F, q.C, 3); r0 = s.boton[0][0]; d = X[r0 + 1:] - X[r0][None]; L = np.maximum(1e-6, np.linalg.norm(d, axis=2)); ab = uni(-T[:, 1]*.94 - T[:, 2]*.34); c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))
        if mal.any(): e = d/L[..., None] - ab*c[..., None]; e /= np.maximum(1e-6, np.linalg.norm(e, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + e*math.sin(math.radians(lim)))*L[..., None]; X[r0 + 1:][mal] += ((bien - d)*.55)[mal].astype(np.float32); q.v.reshape(q.F, q.C, 3)[r0 + 1:][mal] *= .5

class Penacho:
    """El pelo largo de la cola. Cada tramo gira alrededor de la cola hasta que el pelo le queda abajo, se dobla un poco hacia el suelo y llega con retraso, como un resorte."""
    def __init__(s, e, R):
        s.e, s.n = e, list(range(1, R.N_COLA)); s.C0 = _dirs(R.JUNTAS); s.v = {i: R.PLUMA[i] for i in s.n}; s.sueltas = [f'Pluma{i}' for i in s.n]; s.th0 = {i: s._tuerce(s.C0[i], s.v[i], I3)[0] for i in s.n}; s.reinicia()
    def reinicia(s): s.q = {}
    @staticmethod
    def _tuerce(d, v, H):
        """Ángulo alrededor de d que lleva el pelo v hacia abajo (y un poco hacia su derecha, para donde está peinado). Si la cola cuelga derecho, no hay un abajo: no gira."""
        g = -Y1 + H @ V(-.55, 0, -.10); a, b = v - d*np.dot(v, d), g - d*np.dot(g, d); la, lb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
        if la < .05 or lb < .05: return 0.0, 0.0
        return math.atan2(float(np.dot(cruz(a, b), d)), float(np.dot(a, b))), suave((lb - .12)/.45)
    def paso(s, p, o, W, pos, dt, vi):
        e = s.e; H = W['Cadera']; n_ = max(1, int(round(dt/Inercia.DT))); h = dt/n_
        for i in s.n:
            n = f'Pluma{i}'; Wc = W[f'Cola{i}']; d, v = Wc @ s.C0[i], Wc @ s.v[i]; th, k = s._tuerce(d, v, H); gi = (th - s.th0[i] + math.pi) % TAU - math.pi; R_ = eje_giro(uni(d), gi*k); u = R_ @ v; x = pos[f'Cola{i}'] + Wc @ (e.P[n] - e.P[f'Cola{i}']); L = .34; qt = x + u*L
            if i not in s.q: s.q[i] = [qt.copy(), np.zeros(3), qt.copy()]
            q, ve, a = s.q[i]; ut = np.clip((qt - a)/dt, -25, 25); om = TAU*3.3
            for _ in range(n_): ve = ve + ((qt - q)*om*om + (ut - ve)*2*.34*om + (vi - ve)*.9)*h; q = q + ve*h
            w = uni(q - x); co = float(np.dot(w, u)); lim = .60
            if co < math.cos(lim): w = u*math.cos(lim) + uni(w - u*co)*math.sin(lim)
            q = x + w*L; s.q[i] = [q, ve, qt.copy()]; Wn = lleva(u, w) @ R_ @ Wc; W[n], pos[n] = Wn, x; o[n] = dict(r=Wc.T @ Wn)

def farol_suelto(e):
    """El farol fuera de su gancho: cuelga derecho de donde lo tiene."""
    G, S, U, N, c0 = e.puerta
    def f(p, o, W, pos):
        u, n = W['Farol'] @ -U, W['Puerta'] @ N; c = float(u @ n) - .03                                                # colgado, se balancea hacia afuera y hacia los lados, pero no cruza las tablas
        if c > 0: W['Farol'] = lleva(u, uni(u - n*c)) @ W['Farol']; o['Farol'] = {**o.get('Farol', {}), 'r': W['Puerta'].T @ W['Farol']}
        k = float(p['far'][0])
        if k > .001: Rm, rm = W[e.raiz], pos[e.raiz]; e.suelto('Farol', mz(pos['Farol'], rm + Rm @ np.asarray(p['far'][1:4], float), k), mezcla_giro(W['Farol'], Rm @ lleva(U, Y1), k), o, W, pos)
    return f

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma(); e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, .92, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.24, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; e.dura = 6.0; e.puerta = R._ejes_puerta(); e.asta = uni(V(.20, 1, -.12)); return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); N1, N2 = [], []
    for k in range(8): N1.append((f'Gola{k}', pu(f'Gola{k}'), 5.6 + .5*((k*3) % 5)/4, .30, 18, .7, .05, .02)); N1.append((f'Gorja{k}', pu(f'Gorja{k}'), 5.0 + .5*((k*2) % 5)/4, .28, 22, .8, .05, .02))
    for k in range(10): N1.append((f'Aro{k}', pu(f'Aro{k}'), 4.6 + .5*((k*3) % 7)/6, .28, 26, .9, .06, .02))
    for c in range(5): N1.append((f'NucaA{c}', pu(f'NucaA{c}'), 4.0 + .4*((c*2) % 5)/4, .26, 32, 1.0, .08, .02)); N1.append((f'NucaB{c}', pu(f'NucaB{c}'), 3.7 + .4*((c*3) % 5)/4, .26, 32, 1.0, .08, .02))
    for k in range(3): N1.append((f'Lomo{k}', pu(f'Lomo{k}'), 4.4 + .3*k, .30, 20, .8, .05, .02))
    for l in 'DI': N1.append(('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 5.2 if l == 'D' else 5.5, .30, 30, .8, .06, .02)); N2.append(('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 3.9 if l == 'D' else 4.1, .24, 42, 1.2, .10, .02))
    N1 += [('Copete', pu('Copete'), 5.6, .28, 16, .8, .04, .02), ('Llave', V(0, -.22, .03), 0, 1.6, 60, .3, 1.0, .05), ('Bolsa', V(0, -.12, .02), 3.0, .30, 22, .2, .30, .05), ('FaldonM', V(0, -.30, .03), 2.7, .30, 40, 1.1, .55, .02), ('Argolla', -e.puerta[2]*.09, 5.0, .12, 24, .1, .2, .02), ('Farol', -e.puerta[2]*.24, 0, 1.3, 170, .25, 1.0, .02), ('Borla', V(0, -.12, .02), 0, 2.0, 150, .9, 1.0, .02), ('Lengua1', V(0, 0, .15), 7.0, .40, 9, .2, .02, .02)]
    N2.append(('Lengua2', V(0, 0, .15), 5.0, .26, 26, .5, .06, .02))
    for i, hz in enumerate((3.5, 3.9, 3.6, 4.0, 3.4, 3.8)): N1.append((f'Faldon{i}', V(0, -.26, 0), hz, .34, 22, .25, .20, .02))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(4.4, 2.7), amortigua=.42, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA),
          Cadena(e, [f'Bandera{k}' for k in range(3)], R.BANDERA[-1], hz=(3.4, 2.4), amortigua=.22, aire=2.4, peso=.16, tope=.70, base=1.0)]
    return Inercia(e, [N1, N2], C_, [Frazada(e, R), Penacho(e, R)], [farol_suelto(e)])
