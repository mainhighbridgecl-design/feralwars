"""Esqueleto de la Golden Retriever hembra jugable: los campos de siempre para pedir una postura (bipedo.py, maine_coon_huesos.py) y lo que ella tiene de propio.

  punta     la puntita de la lengua que se le olvida afuera (0 a 1); se esconde sola cuando abre la boca
  interes   cuánto se le paran las puntas de las orejas (izquierda, derecha): nunca se las pudo aplastar, y cuando algo le interesa se le nota
  abeja     el abejorro: (0 = posado, 1 = volando; su lugar: x, y, z; hacia dónde mira, en grados; cuánto bate las alas de 0 a 1; su tamaño: 0 lo esconde).
            Posado, está en la rosa de la corona, en la copa del sombrero o en el girasol, según la clase; volando, su lugar se cuenta desde el suelo, entre las dos patas
  colaF     cuánto de cada forma: de fiesta (derecha para arriba), baja (triste), echada (sentada), al viento (corriendo) y de pregunta (cuando se le olvida dónde lo enterró)
  asa, pta  cómo va el girasol respecto de la mano y, si está plantado en el suelo: (cuánto, su centro, hacia dónde mira, hacia dónde queda arriba)
  espL      el bastón o el tutor plantado: (cuánto, lugar del mango, hacia dónde apunta, hacia dónde mira el gancho)
  esco      la escopeta o el rifle: 0 = empuñada, 1 = parada en la culata, donde las otras llevan el bastón        pis   las pistolas (izquierda, derecha): 1 = en su funda
  pupila    el solcito de los ojos: 0,62 = el de siempre, 1 = enternecida o de noche, 0,3 = del susto             falda cuánto se infla la enagua con el salto

La cola la lleva siempre arriba, hacia su izquierda: es una bandera, no un motor. Se mece despacio desde la base y la punta llega tarde; menea fuerte solo cuando de verdad se alegra.
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from golden_retriever_hembra_copias import HU
_dirs, _curva_n = HU._dirs, HU._curva_n; Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = {k: v for k, v in HU.PROPIO.items() if k != 'voltea'}; PROPIO.update(colaF=(0, 0, 0, 0, 0), punta=1.0, interes=(0, 0), abeja=(0, .30, 1.60, .60, 0, 0, 1), pta=(0, .82, .52, .20, 0, 0, 1, 0, 1, 0), dosm=(0, -.115, 0, 0, 1))
AT = dict(cadera=-.034, giro=-.028, torso=0.0, cabeza=.036, manoD=.026, manoI=.026, gola=.06, cola=.09, colaF=.06, sonrie=.02, grune=.02, interes=-.02)

def formas_cola(n):
    b = V(0, .768, -.225)
    return [_curva_n(q, n) for q in (
        [b, (0, .80, -.36), (.02, .92, -.48), (.05, 1.10, -.52), (.07, 1.29, -.51), (.12, 1.47, -.47), (.21, 1.61, -.40), (.33, 1.68, -.31)],            # de fiesta: el plumero derecho para arriba
        [b, (0, .73, -.34), (.01, .60, -.42), (.02, .44, -.45), (.03, .29, -.47), (.05, .19, -.54), (.09, .16, -.66), (.15, .18, -.80)],                # baja
        [(0, .28, -.225), (.07, .19, -.34), (.22, .15, -.42), (.43, .15, -.42), (.62, .15, -.28), (.72, .15, -.04), (.70, .15, .20), (.56, .15, .40)],  # echada: por su izquierda, hasta los pies
        [b, (.02, .80, -.39), (.06, .87, -.57), (.12, .96, -.75), (.19, 1.05, -.91), (.27, 1.13, -1.06), (.36, 1.18, -1.20), (.46, 1.20, -1.33)],       # al viento: hacia atrás y para arriba
        [b, (0, .80, -.40), (.00, .96, -.50), (-.01, 1.13, -.52), (.10, 1.27, -.52), (.25, 1.30, -.50), (.34, 1.19, -.48), (.27, 1.07, -.47), (.15, 1.05, -.47)])]      # de pregunta

CUELGAN = ('Bolsa', 'Palita', 'HuesoC')
SUELTAS_ = ('FundaD', 'FundaI')
def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); FA = [f'Faldon{i}' for i in range(6)] + ['FaldonM', *CUELGAN, *SUELTAS_]; EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); LI = [uni(cruz(Y1, V(t[0], 0, t[2]))) for t in C0]
    def alas_abeja(n, k, e, poner):
        """Baten rapidísimo; quieta, las deja plegadas hacia atrás y cada tanto las sacude."""
        T = max(e.dura, .2); hz = max(1, round(9.4*T))/T; w = math.sin(TAU*hz*e.tic)
        for l, sg in (('D', 1), ('I', -1)):
            if f'{n}A{l}' in e.P: poner(f'{n}A{l}', rz(sg*math.radians(mz(-14.0, 8 + 40*w, k))) @ ry(sg*math.radians(mz(34.0, 0.0, k))))
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:                                                                                    # la cabeza se adelanta (oler, mirar de cerca)
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1)); poner('Mandibula', giro(x=bo - 4.0*(1 - min(1, max(0, bo/12))))); fe = v('feliz'); du = v('duerme') > .5 and fe <= .5; sa, ba = p['lengua']
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s); poner('Hocico' + l, giro(-4*g - 2.0*s1, 0, sg*(4*g + 3.4*s1 - 2*tr)), (sg*(.008*g + .009*s1), .020*g + .011*s1 - .006*tr + .003*ab, 0), e=(1 + .030*s1, 1 - .22*g - .05*s1 - .03*ab, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(16*s1 - 56*tr))), e=.75 + .55*s1 + .35*tr); poner('Colmillo' + l, e=(1, max(.002, min(1, ab*.9), min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; b = v('parpB', i)*(1 - fe); gr = 1 + .7*max(0, -v('parpado' + l) - .02); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*getattr(e, 'mira', .6))) @ rx(-math.radians(p['mirada'][1]*getattr(e, 'mira', .6))), e=gr)
            poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b)), e=.88 + .12*min(1, 4*b)); poner('PupilaG' + l, e=max(.05, v('pupila'))); poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1))); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
            poner('OrejaP' + l, rz(sg*math.radians(46*v('interes', i))) @ rx(math.radians(-10*v('interes', i))))
        poner('Dientes', e=max(.002, min(1, max(ab*1.2, g2*1.6 - .35)))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)))
        poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba, .070*sa)); poner('Lengua1', giro(15*ba, 3*sa, 0), (0, 0, .030*sa), e=(1, 1, 1 + .30*max(0, sa))); poner('Lengua2', giro(56*ba, 9*sa, -5*sa), None, e=(1, 1, .50 + 1.45*max(0, sa)))
        poner('Puntita', giro(3*v('respira')), None, e=max(.002, v('punta')*(1 - suave((bo - 3.5)/5))*(1 - min(1, 3*max(0, sa)))*(1 - min(1, g2*3))))
        # ---- el pelo: se eriza con un número; el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .65)*(.10 + .90*fr) - .24*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .4); poner(n, eje_giro(EJG[n], math.radians(42*k)), e=(1 + .16*max(0, k))*(1 - (.40 if al else .12)*suave((bo - 20)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k))); poner('NucaP', cae(.50) @ rx(math.radians(-30*q)), e=1 + .12*max(0, q)); poner('Copete', rx(math.radians(-14*q)), e=1 + .08*max(0, q)); poner('Remolino', e=1 + .30*max(0, q)); poner('Chasquilla', cae(.22) @ rx(math.radians(-20*max(0, q))))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.45) @ rz(sg*math.radians(34*q)))
        # ---- hombreras acompañan a medias al brazo; las tejas y lo que cuelga del cinto se levantan con el muslo que tienen debajo
        for l, sg in (('D', 1), ('I', -1)): d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .50*(el + 56))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in FA:
            if n not in P: continue
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); lado = abs(d[0]) > .10; m_ = Mu['D' if d[0] > 0 else 'I'] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .30))*(.95 if lado else .60)*(.86 if n in CUELGAN else 1)))
        # ---- la cola: mezcla de formas; encima sube, se mece entera y la punta sacude aparte
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(5)); u = (i + 1)/n9; t = ry(math.radians(ba*min(1, .55 + .6*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.55*ba*min(1, 1.6*u) - .5*pu*max(0, u - .45)/.55)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else LI[i]; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        for i in range(n9): poner(f'Pluma{i}')
        # ---- las armas
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); mano_ = GR @ eje_giro(a0, math.radians(v('rueda'))); corre = GR @ a0*v('desliza'); poner('Mandoble', mano_, corre, e=v('tamE')); poner('Escopeta', mano_, corre); k = v('espL'); B0_ = M_(a0, e.filo); Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        if k > .001: q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        k = v('esco')
        if k > .001: ax = W['Mandoble'] @ a0; e.suelto('Escopeta', mz(pos['Escopeta'], pos['Mandoble'] - ax*CANO, k), mezcla_giro(W['Escopeta'], W['Mandoble'], k), o, W, pos)
        for i, l in enumerate('DI'):
            poner('Pistola' + l); k = v('pis', i); F_ = 'Funda' + l
            if k > .001 and F_ in W: x, a = R.FUNDA[l]; a1, u1 = R.ejes_pistola(l); m_ = W[F_]; B = M_(a, V(0, 0, -1)) @ M_(a1, u1).T; e.suelto('Pistola' + l, mz(pos['Pistola' + l], pos[F_] + m_ @ (x - P[F_]), k), mezcla_giro(W['Pistola' + l], m_ @ B, k), o, W, pos)
        G, S, U, N, c0 = e.puerta; w_ = np.asarray(p['asa'], float); L = float(np.linalg.norm(w_)); Re = eje_giro(w_/L, L) if L > 1e-6 else I3; poner('Escudo', Re, (Re @ N)*HU.HOLGURA*(1 - float(np.dot(Re @ N, e.ma['D']['d']))**2)); k = v('pta')
        if k > .001: q = p['pta']; N1 = uni(Rm @ uni(q[4:7])); U1_ = Rm @ np.array(q[7:10], float); U1_ = uni(U1_ - N1*np.dot(U1_, N1)); D1 = np.stack([cruz(U1_, N1), U1_, N1], 1) @ np.stack([S, U, N], 1).T; e.suelto('Escudo', mz(pos['Escudo'], rm + Rm @ np.array(q[1:4], float) + D1 @ (G - c0), k), mezcla_giro(W['Escudo'], D1, k), o, W, pos)
        # ---- las alas de legendario: de mariposa, se abren y se cierran
        a_, b_ = p['ala']
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(8 - 30*a_))) @ rz(sg*math.radians(-4 + 12*a_ + 18*b_))); poner('AlaP' + l, ry(math.radians(sg*(10 - 26*a_))) @ rz(sg*math.radians(-6 + 14*a_ + 22*b_)))
        poner('Casco')
        # ---- el abejorro va por su cuenta
        q = p['abeja']; k, bate, tam_ = float(q[0]), float(q[5]), max(.002, float(q[6]))
        for n, madre in (('Abejorro', 'Cabeza'), ('AbejaE', 'Escudo')):
            if n not in P: continue
            poner(n, e=tam_)
            if k > .001: lat = e.R.EJE_ABEJA[n]; e.suelto(n, mz(pos[n], r0 + R0 @ np.array(q[1:4], float), k), mezcla_giro(W[n], R0 @ ry(math.radians(float(q[4]))) @ lat.T, k), o, W, pos)
            alas_abeja(n, bate, e, poner)
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

CANO = .425; HU.CANO = CANO; HU.extras = extras; HU.formas_cola = formas_cola
def _gira_con(p, R0, R1, c, k):
    """Al dar una vuelta entera en un cuarto de segundo, la tela va con ella y no se queda atrás enroscada: gira k veces lo que giró el cuerpo; el resto es vuelo."""
    d = R1 @ R0.T; an = math.acos(max(-1.0, min(1.0, (float(np.trace(d)) - 1)/2)))
    if an < .004: return
    ej = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]])/(2*math.sin(an)); G = eje_giro(uni(ej), an*k).astype(np.float32); c = np.asarray(c, np.float32); p.x = np.ascontiguousarray((p.x - c) @ G.T + c); p.v = np.ascontiguousarray(p.v @ G.T); p.f0 = np.ascontiguousarray((p.f0 - c) @ G.T + c); p.e0 = None
class Falda(HU.Falda):
    """La enagua se infla y gira, pero nunca se le da vuelta: es un copihue, no un paraguas."""
    def reinicia(s): s.x = None; s.Rr = None
    def cuelga(s, C, c0, lim=52):
        for _ in range(2): HU.Falda.cuelga(s, C, c0, lim)
    def paso(s, p, o, W, pos, dt, vi):
        R1 = W[s.e.raiz]
        if s.x is not None and getattr(s, 'Rr', None) is not None: _gira_con(s.p.p, s.Rr, R1, pos['Cadera'], .82)
        s.Rr = R1.copy(); HU.Falda.paso(s, p, o, W, pos, dt, vi)
class Hoja_(HU.HU.Mantita):
    def reinicia(s): s.x = None; s.Rr = None
    def paso(s, p, o, W, pos, dt, vi):
        R1 = W[s.e.raiz]
        if s.x is not None and getattr(s, 'Rr', None) is not None: _gira_con(s.p, s.Rr, R1, pos['Torso'], .78)
        s.Rr = R1.copy(); HU.HU.Mantita.paso(s, p, o, W, pos, dt, vi)
def esqueleto(m, R): return HU.esqueleto(m, R)

def inercia(m, e, R):
    P = e.P; N1, N2 = [], []; hay = lambda n: n in P
    for k in range(8): N1.append((f'Gola{k}', V(0, -.20, 0) + R.GOLA[f'Gola{k}'][1]*.05, 5.2 + .5*((k*3) % 5)/4, .28, 18, .7, .05, .02)); N1.append((f'Gorja{k}', V(0, -.20, 0) + R.GOLA[f'Gorja{k}'][1]*.07, 4.6 + .5*((k*2) % 5)/4, .26, 22, .8, .05, .02))
    for l, sg in (('D', 1), ('I', -1)):
        N1 += [('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 4.4 if l == 'D' else 4.7, .26, 30, .8, .06, .02), ('Patilla' + l, V(sg*.02, -.18, -.02), 4.6, .28, 20, .8, .05, .02), ('MangaP' + l, V(0, -.18, 0), 3.2, .34, 46, 1.0, .55, .03), ('Dije' + l, V(0, -.14, 0), 0, 1.6, 150, .8, 1.0, .02), ('Funda' + l, V(sg*.10, -.16, 0), 5.5, .40, 6, .1, .06, .03)]; N2.append(('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 3.4 if l == 'D' else 3.7, .20, 46, 1.2, .10, .02))
    N1 += [('Copete', V(0, .10, -.10), 6.0, .30, 10, .6, .02, .02), ('Remolino', V(0, .12, 0), 5.0, .16, 34, 1.4, .02, .02), ('NucaP', V(0, -.18, -.05), 4.2, .28, 18, .9, .06, .02), ('Chasquilla', V(0, -.02, .20), 5.0, .22, 16, 1.0, .03, .02), ('Bolsa', V(0, -.18, .05), 3.0, .26, 26, .2, .35, .05), ('Palita', V(0, -.22, .02), 3.4, .24, 34, .2, .45, .04), ('HuesoC', V(0, -.18, -.02), 3.2, .26, 30, .2, .40, .04), ('Lengua1', V(0, 0, .13), 7.0, .40, 9, .2, .02, .02), ('Puntita', V(0, -.05, .09), 7.5, .26, 16, .1, .05, .02), ('FaldonM', V(0, -.26, .03), 2.8, .30, 40, 1.1, .55, .02),
           ('Campana', V(.02, -.22, 0), 0, 1.4, 150, .6, 1.0, .02), ('BrocheC', V(0, -.10, .02), 3.4, .22, 40, .6, .40, .02), ('Matas', V(.03, .20, .02), 3.6, .20, 24, 1.4, .02, .02), ('PanueloP', V(0, -.20, .06), 3.4, .28, 34, 1.2, .35, .02), ('PanueloN', V(0, -.14, -.04), 3.0, .24, 46, 1.6, .40, .02), ('Reja', V(0, -.10, -.16), 5.0, .32, 5, .2, .06, .02), ('Pala', V(0, -.30, -.04), 3.6, .30, 9, .1, .30, .03)]
    N2 += [('Lengua2', V(0, 0, .13), 5.0, .26, 26, .5, .06, .02), ('Colgante', V(0, -.16, 0), 0, 1.3, 110, .9, 1.0, .02), ('Margarita', V(0, .16, .02), 3.0, .16, 34, 1.4, .03, .02)]
    for i, hz in enumerate((3.4, 3.8, 3.5, 3.9, 3.3, 3.7)): N1.append((f'Faldon{i}', V(0, -.20, 0), hz, .32, 22, .25, .20, .02))
    N1, N2 = [q for q in N1 if hay(q[0])], [q for q in N2 if hay(q[0])]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(5.6, 3.3), amortigua=.52, aire=.7, peso=.04, tope=.36, base=.42, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA)]
    return Inercia(e, [N1, N2], C_, [Hoja_(e, R), Falda(e, R), HU.Bandera(e, R)])
