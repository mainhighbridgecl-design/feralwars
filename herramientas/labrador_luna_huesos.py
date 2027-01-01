"""Esqueleto del Labrador jugable: los campos de siempre para pedir una postura (bipedo.py, maine_coon_huesos.py) y lo que él tiene de propio.

  relame    la lengua que se le escapa por la comisura y le limpia el bigote: (izquierda, derecha), de 0 a 1
  alza      las orejas se le levantan solas: olió comida (izquierda, derecha; de 0 a 1)
  infla     los cachetes llenos: tiene algo en la boca (0 a 1)
  espL      el báculo suelto de la mano, plantado o en el suelo: (cuánto, lugar del mango, hacia dónde apunta, hacia dónde mira la luna)
  esco      el trabuco: 1 = tomado de los cañones, parado en la culata, donde los otros llevan el báculo; 0 = empuñado
  pupila    el brillo grande de los ojos: 0,62 = el de siempre, 1 = vio comida o es de noche, 0,3 = del susto
  colaF     cuánto de cada forma: en alto (contento), baja (triste), echada (sentado) y al viento (corriendo); lo que falta para 1 es la de siempre
  tela      la capa: (cuánto aire la acompaña, ángulo máximo desde la espalda)               falda    cuánto se infla la toga con el salto

La cola es un garrote: gruesa, pesada y siempre contenta. Cuando la menea, le mueve las caderas y bota floreros.
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from labrador_luna_copias import HU
import labrador_luna_traduce as TR
_dirs, _curva_n = HU._dirs, HU._curva_n; Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = {**HU.PROPIO, 'tela': (.60, 46), 'relame': (0, 0), 'alza': (0, 0), 'infla': 0.0}                                                    # los del Golden que él no usa (escudo, pistolas) se quedan: así sus posturas se pueden escribir igual
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.022, manoI=.022, gola=.05, cola=.07, colaF=.05, sonrie=.02, grune=.02, alza=-.03, relame=0.0, espL=0.0, esco=0.0)

def formas_cola(n, b=(0, 1.040, -.250)):
    """Solo importan las direcciones."""
    b = V(*b); k = b[1]/.836
    return [_curva_n(q, n) for q in (
        [b, b + V(.01, .05, -.15)*k, b + V(.03, .16, -.28)*k, b + V(.07, .31, -.37)*k, b + V(.12, .48, -.41)*k, b + V(.17, .65, -.42)*k, b + V(.21, .81, -.41)*k],           # en alto: derecha, como un mástil
        [b, (0, .72*k, -.36), (0, .56*k, -.43), (.01, .40*k, -.46), (.02, .27*k, -.48), (.04, .19, -.56), (.07, .17, -.70), (.11, .17, -.86)],                     # baja: entre las patas
        [(0, .32, -.225), (.10, .22, -.42), (.30, .18, -.54), (.58, .17, -.50), (.80, .16, -.30), (.90, .15, -.02), (.88, .14, .26)],                              # echada: por su izquierda, hasta los pies
        [b, b + V(.02, .03, -.20), b + V(.05, .09, -.42), b + V(.08, .16, -.64), b + V(.12, .22, -.85), b + V(.17, .26, -1.05), b + V(.22, .27, -1.24)])]           # al viento

CUELGAN = ('Libro', 'Ollita', 'Calabacin', 'Saquito', 'SaquitoR', 'Farol')
def extras(R):
    vj = getattr(R, 'viejo', False); n9 = R.N_COLA; FO = formas_cola(n9, getattr(R, 'COLA_BASE', (0, 1.040, -.250))); C0 = _dirs(R.JUNTAS); EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); CANO = .425 if vj else R.CANO
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']; baja = p.get('_baja')
        if abs(dz) + abs(dy) > 1e-4 or baja is not None:                                                                # la cabeza se adelanta (olfatear, morder, aullar)
            d = V(0, dy, dz) + (W['Torso'].T @ baja if baja is not None else 0); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1)); inf = v('infla'); poner('Mandibula', giro(x=bo - 3.5*(1 - min(1, max(0, bo/12)))), (0, -.004*inf, 0)); fe = v('feliz'); du = v('duerme') > .5 and fe <= .5; sa, ba = p['lengua']
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s); poner('Hocico' + l, giro(-4*g - 2.2*s1, 0, sg*(4*g + 3.8*s1 - 2*tr)), (sg*(.010*g + .010*s1 + .012*inf), .024*g + .013*s1 - .006*tr + .004*ab, .004*inf), e=(1 + .035*s1 + .16*inf, 1 - .24*g - .06*s1 - .03*ab + .10*inf, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(16*s1 - 56*tr))), e=.75 + .55*s1 + .35*tr); poner('Colmillo' + l, e=(1, max(.002, min(1, ab*.9), min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; b = v('parpB', i)*(1 - fe); gr = 1 + .8*max(0, -v('parpado' + l) - .02); mi = getattr(e, 'mira', .6); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*mi)) @ rx(-math.radians(p['mirada'][1]*mi)), e=gr)
            poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b)), e=.88 + .12*min(1, 4*b)); poner('PupilaG' + l, e=max(.05, v('pupila'))); poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1))); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
            k = v('alza', i); poner('OrejaP' + l, giro(-14*k, 0, -sg*18*k))
            if 'Oreja' + l in o: ab_ = min(1.0, max(0.0, -v('oreja' + l, 1)/45)); o['Oreja' + l]['r'] = giro(-6*k, sg*(62*k + 30*ab_), sg*20*k) @ o['Oreja' + l]['r']; W['Oreja' + l] = C @ o['Oreja' + l]['r']                 # se levantan de la raíz y la punta se les dobla
            r = min(1.0, max(0.0, v('relame', i))); poner('Relame' + l, giro(-26*(1 - r), sg*(10 - 10*r), sg*(-26*(1 - r))), (-sg*.030*(1 - r), -.020*(1 - r), -.050*(1 - r)), e=max(.002, r**.7))
        poner('Dientes', e=max(.002, min(1, max(ab*1.2, g2*1.6 - .35)))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)))
        poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba, .080*sa)); poner('Lengua1', giro(15*ba, 3*sa, 0), (0, 0, .034*sa), e=(1, 1, 1 + .30*max(0, sa))); poner('Lengua2', giro(60*ba, 9*sa, -5*sa), None, e=(1, 1, .50 + 1.75*max(0, sa)))                    # le cuelga hacia su izquierda
        # ---- el pelo: se eriza con un número; el de la nuca sigue cayendo hacia abajo aunque mire al cielo
        q = min(.16, v('gola') + .05*(v('respira') - .4))
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .65)*(.10 + .90*fr) - .26*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .4); poner(n, eje_giro(EJG[n], math.radians(36*k)), e=(1 + .14*max(0, k))*(1 - (.36 if al else .12)*suave((bo - 20)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k))); poner('NucaP', cae(.22) @ rx(math.radians(-22*q)), e=1 + .08*max(0, q)); poner('Copete', rx(math.radians(-8*q)), e=1 + .05*max(0, q))
        # ---- el hombro acompaña a medias al brazo; lo que cuelga del cinto se levanta con el muslo que tiene debajo
        for l, sg in (('D', 1), ('I', -1)): d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .50*(el + 56))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in CUELGAN:
            if n in P: d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); m_ = Mu['D' if d[0] > 0 else 'I']; an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - .08)*.90))
        # ---- la cola: mezcla de formas; encima sube, menea entera y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba_, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba_*min(1, .50 + .8*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.45*ba_*min(1, 1.6*u))) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        # ---- las armas
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); mano_ = GR @ eje_giro(a0, math.radians(v('rueda'))); corre = GR @ a0*v('desliza'); poner('Mandoble', mano_, corre, e=v('tamE')); poner('Escopeta', mano_, corre); k = v('espL'); B0_ = M_(a0, e.filo); Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        if k > .001: q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        k = v('esco')
        if k > .001: ax = W['Mandoble'] @ a0; e.suelto('Escopeta', mz(pos['Escopeta'], pos['Mandoble'] - ax*CANO, k), mezcla_giro(W['Escopeta'], W['Mandoble'], k), o, W, pos)
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):                                                             # las bizcocheras: en su funda o en la mano
            if 'Pistola' + l not in P or 'Muslo' + l not in W: continue
            poner('Pistola' + l); k = v('pis', i)
            if k > .001: x, a = R.FUNDA[l]; a1, u1 = R.ejes_pistola(l); m_ = W['Muslo' + l]; B = M_(a, V(0, 0, -1)) @ M_(a1, u1).T; e.suelto('Pistola' + l, mz(pos['Pistola' + l], pos['Muslo' + l] + m_ @ (x - P['Muslo' + l]), k), mezcla_giro(W['Pistola' + l], m_ @ B, k), o, W, pos)
        # ---- la luna llena de legendario: flota detrás de él, sube y baja con el aire, y las migas dan la vuelta (vueltas enteras, para que cada animación calce con la siguiente)
        if 'LunaH' in P: T_ = max(.1, getattr(e, 'dura', 6.0)); tt = getattr(e, 'tic', 0.0)/T_; n_ = round(T_/5.0); fl = .018*math.sin(TAU*tt*max(1, n_))*min(1, n_); poner('LunaH', rz(.05*math.sin(TAU*tt*max(1, n_))*min(1, n_)), (0, fl, 0)); poner('MigasH', rz(-TAU*tt*n_), (0, fl, 0))
        poner('Casco')
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

def _gira_con(p, R0, R1, c, k):
    """Al dar una vuelta entera en un cuarto de segundo, la tela va con ella y no se queda atrás enroscada: gira k veces lo que giró el cuerpo; el resto es vuelo."""
    d = R1 @ R0.T; an = math.acos(max(-1.0, min(1.0, (float(np.trace(d)) - 1)/2)))
    if an < .004: return
    ej = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]])/(2*math.sin(an)); G = eje_giro(uni(ej), an*k).astype(np.float32); c = np.asarray(c, np.float32); p.x = np.ascontiguousarray((p.x - c) @ G.T + c); p.v = np.ascontiguousarray(p.v @ G.T); p.f0 = np.ascontiguousarray((p.f0 - c) @ G.T + c); p.e0 = None
def _quieta(e, n, pa, o, W, pos): o[n] = dict(r=I3); W[n] = W[pa]; pos[n] = pos[pa] + W[pa] @ (e.P[n] - e.P[pa])
class Falda(HU.Falda):
    """La toga se infla y gira, pero nunca se le da vuelta. quieto: en los clips del Rastreador, que no la lleva, ni se calcula."""
    quieto = False
    def reinicia(s): s.x = None; s.Rr = None
    def cuelga(s, C, c0, lim=56):
        for _ in range(2): HU.Falda.cuelga(s, C, c0, lim)
    def paso(s, p, o, W, pos, dt, vi):
        if s.quieto: [_quieta(s.e, n, 'Cadera', o, W, pos) for n in s.sueltas]; return
        R1 = W[s.e.raiz]
        if s.x is not None and getattr(s, 'Rr', None) is not None: _gira_con(s.p.p, s.Rr, R1, pos['Cadera'], .82)
        s.Rr = R1.copy(); HU.Falda.paso(s, p, o, W, pos, dt, vi)
class Capa(HU.HU.Mantita):
    quieto = False
    def reinicia(s): s.x = None; s.Rr = None
    def paso(s, p, o, W, pos, dt, vi):
        if s.quieto: [_quieta(s.e, n, 'Torso', o, W, pos) for n in s.sueltas]; return
        R1 = W[s.e.raiz]
        if s.x is not None and getattr(s, 'Rr', None) is not None: _gira_con(s.p, s.Rr, R1, pos['Torso'], .78)
        s.Rr = R1.copy(); HU.HU.Mantita.paso(s, p, o, W, pos, dt, vi)
    def corrige(s, o, W, pos):
        if not s.quieto: HU.HU.Mantita.corrige(s, o, W, pos)

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma(); e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, 1.10, 0), planta=(0, bo[1], bo[2]), parpado=60*1.10, extras=extras(R), rodillas=.24, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; e.dura = 6.0; return TR.traductor(e, extras)

def inercia(m, e, R):
    P = e.P; N1, N2 = [], []; hay = lambda n: n in P
    for k in range(8): N1.append((f'Gola{k}', V(0, -.20, 0) + R.GOLA[f'Gola{k}'][1]*.05, 6.2 + .5*((k*3) % 5)/4, .32, 12, .5, .04, .02)); N1.append((f'Gorja{k}', V(0, -.20, 0) + R.GOLA[f'Gorja{k}'][1]*.07, 5.8 + .5*((k*2) % 5)/4, .30, 14, .5, .04, .02))
    for l, sg in (('D', 1), ('I', -1)): N1 += [('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 5.2 if l == 'D' else 5.5, .30, 26, .7, .05, .02), ('Dije' + l, V(0, -.16, 0), 0, 1.6, 150, .7, 1.0, .02), ('DijeC' + l, V(0, -.16, 0), 0, 1.6, 150, .7, 1.0, .02)]; N2.append(('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 4.0 if l == 'D' else 4.3, .24, 34, 1.0, .08, .02))
    N1 += [('Copete', V(0, .10, -.10), 8.0, .34, 4, .3, .02, .02), ('NucaP', V(0, -.20, -.05), 5.2, .30, 9, .5, .04, .02), ('Lengua1', V(0, 0, .15), 7.0, .40, 9, .2, .02, .02), ('Libro', V(0, -.20, .06), 3.2, .30, 20, .15, .35, .05), ('Ollita', V(0, -.22, .08), 3.0, .26, 26, .15, .40, .05), ('Calabacin', V(0, -.22, .06), 3.3, .26, 26, .15, .40, .05), ('Saquito', V(0, -.18, .06), 3.5, .28, 22, .15, .35, .05), ('SaquitoR', V(0, -.18, .06), 3.5, .28, 22, .15, .35, .05), ('Farol', V(0, -.24, .12), 2.8, .24, 30, .2, .45, .05),
           ('PanueloP', V(0, -.24, .06), 3.4, .28, 34, 1.2, .35, .02), ('PanueloN', V(0, -.18, -.04), 3.0, .24, 46, 1.6, .40, .02), ('Plumas', V(0, .30, -.05), 5.0, .22, 9, .9, .02, .02), ('Tambor', V(0, -.24, -.12), 4.4, .32, 4, .1, .06, .02), ('Hueso', V(0, -.26, -.12), 4.0, .32, 4, .1, .06, .02)]
    N2 += [('Lengua2', V(0, 0, .15), 5.0, .26, 26, .5, .06, .02), ('HuesoC', V(0, -.12, 0), 0, 1.3, 120, .6, 1.0, .02)]
    N1, N2 = [q for q in N1 if hay(q[0])], [q for q in N2 if hay(q[0])]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(5.4, 3.6), amortigua=.44, aire=.5, peso=.03, tope=.36, base=.46, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA),
          Cadena(e, [f'Punta{i}' for i in range(3)], R.TIRAS['PuntaJ'][-1], hz=(7.5, 4.2), amortigua=.30, aire=.45, peso=.06, tope=.24, base=.55)]
    return Inercia(e, [N1, N2], C_, [Capa(e, R), Falda(e, R)])
