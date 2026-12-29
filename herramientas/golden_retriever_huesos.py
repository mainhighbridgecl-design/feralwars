"""Esqueleto del Golden Retriever jugable: los mismos campos del Maine Coon para pedir una postura (maine_coon_huesos.py) y lo que él tiene de propio.

  voltea    la oreja izquierda se le vuela para atrás, como un ala (0 a 1)
  asa       cómo va girado el escudo respecto de la mano que lo lleva (lo calcula escudo(), en golden_retriever_clips.py)
  pta       el escudo deja el brazo y queda clavado en la arena: (cuánto, su centro, hacia dónde mira, hacia dónde queda arriba)
  espL      lo mismo para el bastón o la lanza: (cuánto, lugar del mango, hacia dónde apunta, hacia dónde mira la cara tallada)
  esco      la escopeta o el rifle: 1 = tomada del cañón, parada en la culata, donde los otros llevan el bastón; 0 = empuñada         pis      las pistolas (izquierda, derecha): 1 = en su funda, 0 = en la mano
  pupila    el brillo grande de los ojos: 0,62 = el de siempre, 1 = enternecido o de noche, 0,3 = del susto
  colaF     cuánto de cada forma: en alto (contento), baja (triste), echada (sentado) y al viento (corriendo); lo que falta para 1 es la de siempre
  tela      la capa: (cuánto aire la acompaña, ángulo máximo desde la espalda)               falda    cuánto se infla la falda con el salto

La cola menea de lado a lado, entera, y se lleva las caderas. La bandera de plumas cuelga: cada tramo busca que el pelo largo le quede abajo.
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from golden_retriever_copias import copia
HU = copia('maine_coon_huesos'); _dirs, _curva_n = HU._dirs, HU._curva_n
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = dict(sonrie=(0, 0), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=.62, rubor=0.0, gola=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), desliza=0.0, rueda=0.0, tamE=1.0, espL=(0, 0, 0, 1, 0, -1, 0, 0, 0, 1), tela=(.45, 80), ala=(0, 0), asoma=(0, 0), mundo=0.0, dosm=(0, -.115, 0, 0, 1), homb=(0, 0, 0, 0, 0, 0),
              asa=(0, 0, 0), pta=(0, .9, .76, .3, 0, 0, 1, 0, 1, 0), duerme=0.0, voltea=0.0, esco=1.0, pis=(1, 1), falda=0.0)
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.030, manoD=.022, manoI=.022, gola=.05, cola=.05, colaF=.04, sonrie=.02, grune=.02)

def formas_cola(n):
    b = V(0, .800, -.215)
    return [_curva_n(q, n) for q in (
        [b, (0, .84, -.38), (.02, .96, -.53), (.06, 1.14, -.63), (.12, 1.33, -.68), (.20, 1.52, -.67), (.30, 1.69, -.62), (.42, 1.83, -.55)],            # en alto: el plumero al aire
        [b, (0, .75, -.36), (0, .62, -.45), (0, .46, -.49), (.01, .31, -.51), (.03, .20, -.57), (.06, .16, -.69), (.10, .17, -.85)],                    # baja: le llega a los talones
        [(0, .28, -.215), (.05, .19, -.36), (.20, .15, -.48), (.44, .15, -.50), (.69, .15, -.36), (.84, .15, -.10), (.85, .15, .20), (.72, .15, .45)],     # echada: por su izquierda, hasta los pies
        [b, (0, .84, -.40), (.02, .92, -.60), (.05, .99, -.81), (.09, 1.04, -1.02), (.14, 1.06, -1.23), (.20, 1.05, -1.43), (.27, 1.01, -1.62)])]          # al viento

VOL = (40, 0, 60), (20, 0, 30)
HOLGURA = .080                                                                                                          # con el brazo a lo largo de la tabla, el dorso de la mano pide este espacio
CUELGAN = ('Bolsa', 'Calabaza', 'Cordones', 'Pato', 'Cuerno')
def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); FA = [f'Faldon{i}' for i in range(6)] + ['FaldonM', *CUELGAN]; EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); HO = {n: (g, uni(cruz(-Y1, d))) for n, (g, d) in R.HOJAS.items()}
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:                                                                                    # la cabeza se adelanta (ladrar, olfatear)
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1)); poner('Mandibula', giro(x=bo - 6.0*(1 - min(1, max(0, bo/12)))))      # cerrada del todo, el mentón sube entre los belfos
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s); poner('Hocico' + l, giro(-4*g - 2.5*s1, 0, sg*(4*g + 4.0*s1 - 2*tr)), (sg*(.010*g + .010*s1), .024*g + .013*s1 - .006*tr + .004*ab, 0), e=(1 + .035*s1, 1 - .24*g - .06*s1 - .03*ab, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(14*s1 - 58*tr))), e=.75 + .55*s1 + .35*tr); poner('Colmillo' + l, e=(1, max(.002, min(1, ab*.9), min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); gr = 1 + .8*max(0, -v('parpado' + l) - .02); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*getattr(e, 'mira', .6))) @ rx(-math.radians(p['mirada'][1]*getattr(e, 'mira', .6))), e=gr)
            poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b)), e=.88 + .12*min(1, 4*b)); poner('PupilaG' + l, e=max(.05, v('pupila'))); du = v('duerme') > .5 and fe <= .5; poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1))); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
        poner('Dientes', e=max(.002, min(1, max(ab*1.2, g2*1.6 - .35)))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba, .080*sa)); poner('Lengua1', giro(15*ba, 3*sa, 0), (0, 0, .034*sa), e=(1, 1, 1 + .30*max(0, sa))); poner('Lengua2', giro(60*ba, 9*sa, -5*sa), None, e=(1, 1, .50 + 1.75*max(0, sa)))                    # le cuelga hacia su izquierda
        k = v('voltea')
        if k > .001: A = o['OrejaD']['r']; o['OrejaD']['r'] = giro(*[q_*k for q_ in VOL[0]]) @ A; W['OrejaD'] = C @ o['OrejaD']['r']; poner('OrejaPD', giro(*[q_*k for q_ in VOL[1]]))
        # ---- el pelo: se eriza con un número; el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .65)*(.10 + .90*fr) - .26*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .4); poner(n, eje_giro(EJG[n], math.radians(42*k)), e=(1 + .16*max(0, k))*(1 - (.40 if al else .12)*suave((bo - 20)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k))); poner('NucaP', cae(.50) @ rx(math.radians(-30*q)), e=1 + .12*max(0, q)); poner('Copete', rx(math.radians(-14*q)), e=1 + .08*max(0, q)); poner('Remolino', e=1 + .35*max(0, q))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.45) @ rz(sg*math.radians(34*q)))
        # ---- hombreras, hojas de la esclavina y rodilleras acompañan a medias a su articulación; los faldones y lo que cuelga del cinto se levantan con el muslo que tienen debajo
        EL = {}
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); EL[l] = (el, az); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .50*(el + 52))))), p['homb'][:3] if l == 'D' else p['homb'][3:]); poner('Rodillera' + l, mezcla_giro(I3, o['Canilla' + l]['r'].T, .42))
        for n, (g_, ej) in HO.items():
            g_ = (g_ + 180) % 360 - 180; an = 0.0
            for l, sg in (('D', 1), ('I', -1)): el, az = EL[l]; hacia = sg*(90 - max(-50, min(75, az))*.8); w = max(0.0, 1 - abs((g_ - hacia + 180) % 360 - 180)/88); an = max(an, w*max(0.0, .72*(el + 50)))
            poner(n, eje_giro(ej, math.radians(min(74, an) + 10*q)))
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in FA:
            if n not in P: continue
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); lado = abs(d[0]) > .10; m_ = Mu['D' if d[0] > 0 else 'I'] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .30))*(.95 if lado else .60)*(.86 if n in CUELGAN else 1)))
        # ---- la cola: mezcla de formas; encima sube, menea entera y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*min(1, .50 + .8*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.45*ba*min(1, 1.6*u))) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        for i in range(1, n9): poner(f'Pluma{i}')
        # ---- las armas
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); mano_ = GR @ eje_giro(a0, math.radians(v('rueda'))); corre = GR @ a0*v('desliza'); poner('Mandoble', mano_, corre, e=v('tamE')); poner('Escopeta', mano_, corre); k = v('espL'); B0_ = M_(a0, e.filo); Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        if k > .001: q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        k = v('esco')
        if k > .001: ax = W['Mandoble'] @ a0; e.suelto('Escopeta', mz(pos['Escopeta'], pos['Mandoble'] - ax*CANO, k), mezcla_giro(W['Escopeta'], W['Mandoble'], k), o, W, pos)
        for i, l in enumerate('DI'):
            poner('Pistola' + l); k = v('pis', i)
            if k > .001: x, a = R.FUNDA[l]; a1, u1 = R.ejes_pistola(l); sg = 1 if l == 'D' else -1; m_ = W['Muslo' + l]; B = M_(a, V(0, 0, -1)) @ M_(a1, u1).T; e.suelto('Pistola' + l, mz(pos['Pistola' + l], pos['Muslo' + l] + m_ @ (x - P['Muslo' + l]), k), mezcla_giro(W['Pistola' + l], m_ @ B, k), o, W, pos)
        G, S, U, N, c0 = e.puerta; w_ = np.asarray(p['asa'], float); L = float(np.linalg.norm(w_)); Re = eje_giro(w_/L, L) if L > 1e-6 else I3; poner('Escudo', Re, (Re @ N)*HOLGURA*(1 - float(np.dot(Re @ N, e.ma['D']['d']))**2)); k = v('pta')
        if k > .001: q = p['pta']; N1 = uni(Rm @ uni(q[4:7])); U1_ = Rm @ np.array(q[7:10], float); U1_ = uni(U1_ - N1*np.dot(U1_, N1)); D1 = np.stack([cruz(U1_, N1), U1_, N1], 1) @ np.stack([S, U, N], 1).T; e.suelto('Escudo', mz(pos['Escudo'], rm + Rm @ np.array(q[1:4], float) + D1 @ (G - c0), k), mezcla_giro(W['Escudo'], D1, k), o, W, pos)
        # ---- las alas de legendario
        a_, b_ = p['ala']
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(10 - 24*a_))) @ rz(sg*math.radians(-8 + 20*a_ + 22*b_))); poner('AlaP' + l, ry(math.radians(sg*(14 - 28*a_))) @ rz(sg*math.radians(-14 + 24*a_ + 28*b_)))
        poner('Casco')
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


class Falda:
    """La falda de la túnica: cuelga del cinto, choca con las piernas y el suelo y se acomoda sola al correr, sentarse o caer."""
    def __init__(s, e, R): s.e, s.R = e, R; s.p = R.Vuelo(R.FALDA['malla'], gravedad=bipedo.G_*1.0); s.X0, s.M0 = R.FALDA['malla'], R.FALDA['marcos']; s.sueltas = [f'Falda{f}_{c}' for f in R.FHF[1:] for c in R.CHF]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, C, c0 = s.e.P, W['Cadera'], pos['Cadera']; ag = c0 + (s.p.ag - P['Cadera']) @ C.T; ch = s.R.choques_falda(P, W, pos)
        if s.x is None: s.p.poner(c0 + (s.X0 - P['Cadera']) @ C.T); s.x = c0.copy()
        ve = np.clip((c0 - s.x)/dt, -14, 14); s.x = c0.copy(); s.p.paso(ag, ch, dt, vi*.55 + ve*.35 + V(0, 3.2*float(p['falda'][0]), 0)); s.cuelga(C, c0)
        for (f, c), (x, R_) in s.p.marcos(s.R.FHF, s.R.CHF).items():
            if f: n = f'Falda{f}_{c}'; o[n] = dict(r=C.T @ R_ @ s.M0[f, c][1].T, t=C.T @ (x - c0) - (P[n] - P['Cadera'])); W[n], pos[n] = C @ o[n]['r'], x
    def cuelga(s, C, c0, lim=78):
        """Nunca se le da vuelta para arriba: ningún punto se aparta de la pierna más de lim grados."""
        q = s.p.p; X = q.x.reshape(s.p.F, s.p.C, 3); d = X[1:] - X[0][None]; L = np.maximum(1e-6, np.linalg.norm(d, axis=2)); ab = -C[:, 1]; c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))
        if mal.any(): k = d/L[..., None] - ab*c[..., None]; k /= np.maximum(1e-6, np.linalg.norm(k, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + k*math.sin(math.radians(lim)))*L[..., None]; X[1:][mal] += ((bien - d)*.40)[mal].astype(np.float32); q.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55

class Bandera:
    """Las plumas largas de la cola. Cada tramo gira alrededor de la cola hasta que el pelo le queda abajo y llega con retraso, como un resorte."""
    def __init__(s, e, R):
        s.e, s.n = e, list(range(1, R.N_COLA)); s.C0 = _dirs(R.JUNTAS); s.v = {i: R.PLUMA[i] for i in s.n}; s.sueltas = [f'Pluma{i}' for i in s.n]; s.th0 = {i: s._tuerce(s.C0[i], s.v[i], I3)[0] for i in s.n}; s.reinicia()
    def reinicia(s): s.q = {}
    @staticmethod
    def _tuerce(d, v, H):
        """Ángulo alrededor de d que lleva el pelo v hacia abajo. Si la cola cuelga derecho, no hay un abajo: no gira."""
        g = -Y1 + H @ V(.10, 0, -.12); a, b = v - d*np.dot(v, d), g - d*np.dot(g, d); la, lb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
        if la < .05 or lb < .05: return 0.0, 0.0
        return math.atan2(float(np.dot(cruz(a, b), d)), float(np.dot(a, b))), suave((lb - .12)/.45)
    def paso(s, p, o, W, pos, dt, vi):
        e = s.e; H = W['Cadera']; n_ = max(1, int(round(dt/Inercia.DT))); h = dt/n_
        for i in s.n:
            n = f'Pluma{i}'; Wc = W[f'Cola{i}']; d, v = Wc @ s.C0[i], Wc @ s.v[i]; th, k = s._tuerce(d, v, H); gi = (th - s.th0[i] + math.pi) % TAU - math.pi; R_ = eje_giro(uni(d), gi*k); u = R_ @ v; x = pos[f'Cola{i}'] + Wc @ (e.P[n] - e.P[f'Cola{i}']); L = .30; qt = x + u*L
            if i not in s.q: s.q[i] = [qt.copy(), np.zeros(3), qt.copy()]
            q, ve, a = s.q[i]; ut = np.clip((qt - a)/dt, -25, 25); om = TAU*3.5
            for _ in range(n_): ve = ve + ((qt - q)*om*om + (ut - ve)*2*.32*om + (vi - ve)*1.0)*h; q = q + ve*h
            w = uni(q - x); co = float(np.dot(w, u)); lim = .60
            if co < math.cos(lim): w = u*math.cos(lim) + uni(w - u*co)*math.sin(lim)
            q = x + w*L; s.q[i] = [q, ve, qt.copy()]; Wn = lleva(u, w) @ R_ @ Wc; W[n], pos[n] = Wn, x; o[n] = dict(r=Wc.T @ Wn)

CANO = .425                                                                                                             # de la empuñadura a donde la toma cuando la usa de bastón: así la culata llega justo al suelo
def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma(); e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, .85, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R), rodillas=.24, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; e.dura = 6.0; e.puerta = R._ejes_escudo(); return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); N1, N2 = [], []; hay = lambda n: n in P
    for k in range(8): N1.append((f'Gola{k}', V(0, -.22, 0) + R.GOLA[f'Gola{k}'][1]*.05, 5.6 + .5*((k*3) % 5)/4, .30, 18, .7, .05, .02)); N1.append((f'Gorja{k}', V(0, -.22, 0) + R.GOLA[f'Gorja{k}'][1]*.07, 5.0 + .5*((k*2) % 5)/4, .28, 22, .8, .05, .02)); N1.append((f'Hojas{k}', V(0, -.18, 0) + R.HOJAS[f'Hojas{k}'][1]*.16, 4.6 + .5*((k*3) % 5)/4, .26, 18, 1.1, .06, .02))
    for l, sg in (('D', 1), ('I', -1)):
        N1 += [('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 5.0 if l == 'D' else 5.3, .28, 30, .8, .06, .02), ('Patilla' + l, V(sg*.02, -.20, -.02), 4.8, .28, 20, .8, .05, .02), ('MangaP' + l, V(0, -.20, 0), 3.2, .34, 46, 1.0, .55, .03), ('Dije' + l, V(0, -.16, 0), 0, 2.0, 150, .8, 1.0, .02)]; N2.append(('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 3.8 if l == 'D' else 4.0, .22, 44, 1.2, .10, .02))
    N1 += [('Copete', V(0, .10, -.10), 6.0, .30, 10, .6, .02, .02), ('Remolino', V(0, .14, 0), 5.2, .16, 34, 1.4, .02, .02), ('NucaP', V(0, -.20, -.05), 4.4, .28, 18, .9, .06, .02), ('Bolsa', V(0, -.20, .05), 3.0, .28, 24, .2, .35, .05), ('Calabaza', V(0, -.18, .04), 3.6, .26, 26, .2, .35, .05), ('Cordones', V(0, -.20, .02), 2.8, .24, 40, .9, .55, .02), ('Lengua1', V(0, 0, .15), 7.0, .40, 9, .2, .02, .02), ('FaldonM', V(0, -.30, .03), 2.7, .30, 40, 1.1, .55, .02), ('Ola', V(0, .24, -.06), 4.2, .20, 12, 1.0, .02, .02),
           ('PanueloP', V(0, -.24, .06), 3.4, .28, 34, 1.2, .35, .02), ('PanueloN', V(0, -.16, -.04), 3.0, .24, 46, 1.6, .40, .02), ('PlumaS', V(-.10, .22, -.12), 4.0, .18, 24, 1.6, .02, .02), ('Mochila', V(0, -.10, -.14), 4.2, .30, 5, .1, .06, .02), ('Pato', V(0, -.15, .04), 2.8, .24, 30, .2, .40, .05), ('Cuerno', V(0, -.10, .03), 3.8, .30, 18, .1, .25, .05)]
    N2 += [('Lengua2', V(0, 0, .15), 5.0, .26, 26, .5, .06, .02), ('Colgante', V(0, -.18, 0), 0, 1.6, 110, .9, 1.0, .02)]
    for i, hz in enumerate((3.5, 3.9, 3.6, 4.0, 3.4, 3.8)): N1.append((f'Faldon{i}', V(0, -.22, 0), hz, .34, 22, .25, .20, .02))
    N1, N2 = [q for q in N1 if hay(q[0])], [q for q in N2 if hay(q[0])]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(4.8, 3.0), amortigua=.40, aire=.7, peso=.04, tope=.42, base=.55, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA)]
    return Inercia(e, [N1, N2], C_, [HU.Mantita(e, R), Falda(e, R), Bandera(e, R)])
