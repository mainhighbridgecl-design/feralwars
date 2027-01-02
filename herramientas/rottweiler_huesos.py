"""Esqueleto del Rottweiler jugable: los campos de siempre para pedir una postura (bipedo.py) y lo que él tiene de propio.

  furia     cuánto le arden las brasas del pelo (0 a 1): es la escala del hueso Furia, y con ella el juego y las fotos encienden el material «PeloF»
  llama     las lenguas de fuego de la nuca, las orejas y el hombro peludo (0 = apagadas, 1 = Furia 100); arde: por dónde van
  rojo      el filo de cada hacha al rojo (derecha, izquierda): la escala de los huesos RojoI y RojoD
  fuelle    cuánto se abre el fuelle: 1 = parado, 1,5 = furioso, 0,6 = dormido. Aparte respira con «respira»
  puerta    la puerta del horno: 0 = cerrada, 1 = abierta
  espL      el arma suelta de la mano derecha (en el suelo, en el aire, contra la pared): (cuánto, lugar del mango, hacia dónde apunta, hacia dónde mira el filo)
  hacL      lo mismo para la otra          rueda2, desliza2   cómo va la otra hacha en la mano izquierda
  colaF     cuánto de cada forma: alta, baja, echada (sentado) y al viento (corriendo)
  asoma     la cabeza que se adelanta (adelante, arriba)          pupila   el brillo de los ojos          bolsa   0 = escondida
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano
from rottweiler_copias import HU
_dirs, _curva_n = HU._dirs, HU._curva_n; Z_ = V(0, 0, 1); X_ = V(1, 0, 0)
PROPIO = {k: v for k, v in HU.PROPIO.items() if k not in ('voltea', 'asa', 'pta', 'esco', 'pis', 'ala', 'falda')}
PROPIO.update(colaF=(0, 0, 0, 0), furia=0.0, llama=0.0, arde=0.0, rojo=(0, 0), fuelle=1.0, puerta=0.0, rueda2=0.0, desliza2=0.0)
PLANTA_D, PLANTA_I = (.830, .876, .270, .10, -1, .06, .62, 0, .80), (-.830, .876, .270, -.10, -1, .06, -.62, 0, .80)      # plantadas a sus lados, de cabeza en el suelo: (lugar del mango, hacia dónde apunta, el filo)
PROPIO.update(hacL=(0, *PLANTA_D), espL=(0, *PLANTA_I))                                                                   # al soltarlas pasan por ahí, no por el medio del cuerpo
AT = dict(cadera=-.034, giro=-.030, torso=0.0, cabeza=.036, manoD=.026, manoI=.026, gola=.05, cola=.07, colaF=.06, sonrie=.02, grune=.02, espL=0.0, hacL=0.0, puerta=0.0, rojo=0.0)
def formas_cola(n):
    b = V(0, .742, -.215)
    return [_curva_n(q, n) for q in (
        [b, (.01, .80, -.36), (.03, .92, -.47), (.06, 1.07, -.55), (.09, 1.22, -.58), (.12, 1.36, -.56), (.15, 1.47, -.50), (.17, 1.55, -.42)],            # alta: el mástil
        [b, (0, .66, -.33), (.01, .54, -.39), (.02, .40, -.42), (.03, .28, -.46), (.05, .19, -.55), (.08, .16, -.67), (.12, .16, -.79)],                    # baja
        [(0, .26, -.21), (.10, .18, -.34), (.27, .16, -.42), (.47, .15, -.38), (.62, .14, -.22), (.68, .13, -.02), (.65, .12, .18), (.54, .11, .34)],     # echada: por su izquierda, hasta los pies
        [b, (.01, .78, -.36), (.02, .84, -.51), (.04, .90, -.66), (.07, .95, -.80), (.11, .98, -.94), (.16, .99, -1.07), (.22, .98, -1.19)])]              # al viento
CUELGAN = ('Tenazas', 'Carbon', 'Lena', 'Tira0', 'Tira1', 'Tira2')
def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); LI = [uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_ for t in C0]; FU = R.FU_; ej_f = uni(cruz(FU['ay'], FU['n'])); ej_p = np.array(R.PUE['y'], float); LL = dict(R.LLAMAS)
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:                                                                                    # la cabeza se adelanta (oler, embestir)
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1)); fe = v('feliz'); du = v('duerme') > .5 and fe <= .5; sa, ba = p['lengua']
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s)
            poner('Hocico' + l, giro(-4.5*g - 4.0*s1, 0, sg*(4*g + 5.5*s1 - 2*tr)), (sg*(.008*g + .014*s1), .024*g + .024*s1 - .006*tr + .002*ab, 0), e=(1 + .040*s1, 1 - .20*g - .12*s1 - .02*ab, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(26*s1 - 30*tr))), (sg*.004*s1, .012*s1 - .006*tr, 0), e=.85 + .45*s1 + .2*tr); poner('Colmillo' + l, e=(1, max(.002, min(1, ab*.9), min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; b = v('parpB', i)*(1 - fe); gr = 1 + .6*max(0, -v('parpado' + l) - .02); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*.6)) @ rx(-math.radians(p['mirada'][1]*.6)), e=gr)
            poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b)), e=.88 + .12*min(1, 4*b)); poner('PupilaG' + l, e=max(.05, v('pupila'))); poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1))); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.05)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
            poner('OrejaP' + l, eje_giro(R.EJE_DOBLEZ[l], 0))
        poner('Dientes', e=max(.002, min(1, max(ab*1.2, g2*1.6 - .35)))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)))
        for l in 'DI': poner('Afuera' + l)
        ce_ = 1 - suave(ab*2.2); poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba - .034*ce_, .060*sa - .045*ce_)); poner('Lengua1', giro(15*ba, 3*sa, 0), (0, 0, .028*sa), e=(1, 1, 1 + .26*max(0, sa))); poner('Lengua2', giro(58*ba, 9*sa, -5*sa), None, e=(1, 1, .50 + 1.40*max(0, sa)))
        # ---- el pelo: se eriza con un número
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; at = suave((abs((g_ + 180) % 360 - 180) - 60)/70); k = q*(.25 + .75*at)*(1.0 if al else .7); poner(n, eje_giro(EJG[n], math.radians(30*k)), e=1 + .22*max(0, k))          # lo que se le para es el lomo
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k))); poner('NucaP', cae(.25) @ rx(math.radians(-22*q)), e=1 + .14*max(0, q)); poner('Copete', rx(math.radians(-8*q)), e=1 + .05*max(0, q))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, rz(sg*math.radians(12*q)), e=1 + .08*max(0, q))
        # ---- la hombrera del yunque acompaña a medias al brazo; lo que cuelga del cinto se levanta con el muslo que tiene debajo
        for l, sg in (('D', 1), ('I', -1)): d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(30, .46*(el + 56))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in CUELGAN:
            if n not in P: continue
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); m_ = Mu['D' if d[0] > 0 else 'I']; an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - .06)*.92))
        # ---- la cola: mezcla de formas; encima sube, se mece entera y la punta sacude aparte
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*min(1, .55 + .6*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.55*ba*min(1, 1.6*u) - .5*pu*max(0, u - .45)/.55)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else LI[i]; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        # ---- la fragua que lleva encima: el fuelle, la puerta, las brasas, las llamas y los filos
        poner('Fuelle'); poner('FuelleT', eje_giro(ej_f, math.radians(15*(v('fuelle') - 1) + 2.4*(v('respira') - .4)))); poner('Puerta'); poner('PuertaH', eje_giro(ej_p, math.radians(126*max(0.0, v('puerta'))))); poner('Furia', e=max(.002, v('furia'))); k = v('llama'); fa = v('arde')
        for i, (n, (d, L_)) in enumerate(LL.items()):
            ph = i*2.399; w_ = math.sin(TAU*(2.3 + .5*(i % 3))*fa + ph); w2 = math.sin(TAU*(3.7 + .4*(i % 4))*fa + 1.7*ph); T_ = W[P and e.padre[n]]; hacia = T_.T @ uni(mz(T_ @ d, Y1, .55)); poner(n, eje_giro(X_, .16*w2) @ eje_giro(Z_, .16*w_) @ lleva(d, hacia), e=(max(.002, k*(1 + .10*w_)), max(.002, k*(1 + .32*w2 + .12*w_)), max(.002, k*(1 + .10*w_))))
        # ---- las armas: la de la derecha y la de la izquierda
        MI, MD = e.ma['I'], e.ma['D']; a0 = MI['a']; Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); GR = eje_giro(MI['n'], math.radians(v('arma'))); a2 = MD['s']
        def toma(l, ej, cu=.085, menos=math.radians(41)):
            """Cómo la lleva en el puño. Si el arma apunta en la línea del antebrazo, el cabo se le metería por la muñeca: la toma un poco más atrás y la abre lo justo."""
            fa_ = W['Mano' + l].T @ uni(pos['Mano' + l] - pos['Antebrazo' + l]); c = float(np.clip(np.dot(ej, fa_), -1, 1)); k_ = menos - math.acos(-c); n = cruz(-fa_, ej); d = .5*(k_ + math.sqrt(k_*k_ + .012)); return (eje_giro(n/np.linalg.norm(n), d) if np.linalg.norm(n) > 1e-4 and d > .004 else I3), cu*suave((c - .45)/.40)
        TI, si = toma('I', GR @ a0); TD, sd = toma('D', a2)
        poner('Mandoble', TI @ GR @ eje_giro(a0, math.radians(v('rueda'))), TI @ GR @ a0*(v('desliza') + si), e=v('tamE')); poner('Hacha2', TD @ eje_giro(a2, math.radians(v('rueda2'))), TD @ a2*(v('desliza2') + sd), e=v('tamE'))
        def libre(n, q, B0_, k):
            ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto(n, mz(pos[n], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W[n], M_(ax, fl) @ B0_.T, k), o, W, pos)
        if v('espL') > .001: libre('Mandoble', p['espL'], M_(a0, e.filo), v('espL'))
        if v('hacL') > .001: libre('Hacha2', p['hacL'], M_(a2, MD['d']), v('hacL'))
        for i, l in enumerate('ID'): x = v('rojo', i); poner('Rojo' + l, e=max(.002, x)); poner('Filo' + l, e=1.0 if x > .03 else .002)
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f
HU.extras = extras; HU.formas_cola = formas_cola
class Ruedo:
    """El ruedo del mandil: tela que cuelga del cinto, por delante de las piernas. tela = (cuánto aire la acompaña, ángulo máximo)."""
    def __init__(s, e, R): s.e, s.R = e, R; s.X0 = np.array(R.RUE['malla'], float); s.M0 = R.RUE['marcos']; s.p = Pano(s.X0, gravedad=bipedo.G_*1.15, aire=1.5, doblez=.26, roce=.24, freno=2.0); s.ag = s.X0[0].copy(); s.sueltas = [f'Ruedo{f}_{c}' for f in R.FHR[1:] for c in R.CHR]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Cadera'], pos['Cadera']; ag = t0 + (s.ag - P['Cadera']) @ T.T; ch = s.R.choques_ruedo(P, W, pos); ac = float(p['tela'][0]); lim = 74.0
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Cadera']) @ T.T); s.x = t0.copy()
        ve = np.clip((t0 - s.x)/dt, -14, 14); s.x = t0.copy(); s.p.paso(ag, ch, dt, vi*.6 + ve*ac)
        X = s.p.x.reshape(s.p.F, s.p.C, 3); d = X[1:] - ag[None]; L = np.linalg.norm(d, axis=2); ab = uni(-T[:, 1]*.94 + T[:, 2]*.34); c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))              # nunca se le sube a la cara ni se le mete entre las piernas
        if mal.any(): q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X[1:][mal] += ((bien - d)*.30)[mal].astype(np.float32); s.p.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55
        for (f, c), (x, R_) in s.R.marcos_ruedo(np.asarray(X, float)).items():
            if f: n = f'Ruedo{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Cadera'])); W[n], pos[n] = T @ o[n]['r'], x
def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma(); R.FU_ = R.FU if R.FU else m.extra['FU']; e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, .86, 0), planta=(0, bo[1], bo[2]), parpado=64.1, extras=extras(R), rodillas=.26, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; e.dura = 6.0; return e
def inercia(m, e, R):
    P = e.P; N1, N2 = [], []; hay = lambda n: n in P
    for k in range(8): N1.append((f'Gola{k}', V(0, -.12, 0) + R.GOLA[f'Gola{k}'][1]*.05, 7.5 + .5*((k*3) % 5)/4, .40, 8, .3, .02, .02)); N1.append((f'Gorja{k}', V(0, -.12, 0) + R.GOLA[f'Gorja{k}'][1]*.05, 7.0 + .5*((k*2) % 5)/4, .40, 9, .3, .02, .02))
    for l, sg in (('D', 1), ('I', -1)): N1 += [('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 4.6 if l == 'D' else 4.9, .24, 26, .7, .10, .02), ('Patilla' + l, V(sg*.06, -.12, -.04), 7.0, .36, 8, .4, .02, .02)]; N2 += [('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 3.8 if l == 'D' else 4.1, .20, 40, .9, .20, .02)]
    N1 += [('Copete', V(0, .10, -.10), 8.0, .40, 5, .3, .02, .02), ('NucaP', V(0, -.14, -.05), 6.0, .34, 9, .5, .03, .02), ('Lengua1', V(0, 0, .13), 7.0, .40, 9, .2, .02, .02), ('Bolsa', V(0, -.17, .03), 3.6, .24, 34, .15, .45, .05), ('Tenazas', V(0, -.30, .03), 2.8, .24, 30, .15, .50, .04), ('Carbon', V(0, -.16, .05), 3.4, .26, 22, .12, .40, .05), ('Lena', V(0, -.14, -.05), 3.8, .28, 16, .12, .40, .05)]
    N2 += [('Lengua2', V(0, 0, .13), 5.0, .26, 26, .5, .06, .02), ('Dije', V(0, -.14, 0), 0, 1.5, 150, .5, 1.0, .02)]
    for i in range(3): N1.append((f'Tira{i}', V(0, -.24, 0), 3.0 + .5*((i*3) % 5)/4, .24, 34, .35, .50, .02))
    N1, N2 = [q for q in N1 if hay(q[0])], [q for q in N2 if hay(q[0])]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(6.8, 4.2), amortigua=.46, aire=.5, peso=.04, tope=.30, base=.40, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA)]
    return Inercia(e, [N1, N2], C_, [Ruedo(e, R)])
