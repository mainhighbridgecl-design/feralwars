"""Esqueleto del Husky siberiano jugable: los campos de siempre para pedir una postura (bipedo.py, maine_coon_huesos.py) y lo que él tiene de propio.

  masc      la máscara: 0 = arrugada en el cuello, 1 = puesta (solo para pelear)
  afuera    el colmillo que no le cabe en la boca cerrada (0 a 1); se esconde solo cuando la abre, gruñe o se pone la máscara
  dobla     cuánto se le dobla la punta de cada oreja (izquierda, derecha). La izquierda es la que lo delata: se le dobla cuando se está aguantando un secreto
  shu       el copo de acero en la mano izquierda: 1 = lo tiene, 0 = ya voló
  enfu      la espada en su vaina, a la espalda (0 a 1)
  tro       Don Tronco fuera de la espalda: (cuánto, su centro, hacia dónde mira, hacia dónde queda arriba, su tamaño). Se cuenta desde el suelo, entre las dos patas
  espL      el arma suelta de la mano (el báculo plantado, un hacha en el hielo o en el aire): (cuánto, lugar del mango, hacia dónde apunta, hacia dónde mira el filo)
  hacL      lo mismo para la otra hacha          rueda2, desliza2   cómo va la otra hacha en la mano izquierda
  colaF     cuánto de cada forma: de fiesta (la hoz bien cerrada sobre el lomo), baja (triste), echada (sentado), al viento (corriendo) y escoba (barriendo sus huellas)
  pupila    el brillo de los ojos: 0,62 = el de siempre, 1 = enternecido o de noche, 0,3 = del susto             falda cuánto se infla el abrigo con el salto

La cola es una hoz y no se desarma: se mece entera desde la base y la punta llega tarde. Menear, casi nunca: un ninja no menea la cola. Se le escapa.
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from husky_siberiano_copias import HU
import husky_siberiano_traduce as TR
_dirs, _curva_n = HU._dirs, HU._curva_n; Z_ = V(0, 0, 1); X_ = V(1, 0, 0)

PROPIO = {k: v for k, v in HU.PROPIO.items() if k not in ('voltea', 'asa', 'pta', 'esco', 'pis', 'ala')}
PROPIO.update(colaF=(0, 0, 0, 0, 0), masc=0.0, afuera=1.0, dobla=(0, 0), shu=1.0, enfu=0.0, tro=(0, 0, 1.0, .6, 0, 0, 1, 0, 1, 0, 1), hacL=(0, 0, 1, 0, -1, 0, 0, 0, 0, 1), rueda2=0.0, desliza2=0.0, dosm=(0, -.115, 0, 0, 1))
AT = dict(cadera=-.030, giro=-.026, torso=0.0, cabeza=.032, manoD=.024, manoI=.024, gola=.05, cola=.08, colaF=.06, sonrie=.02, grune=.02, dobla=.03, masc=0.0, shu=0.0, enfu=0.0, tro=0.0, espL=0.0, hacL=0.0)

def formas_cola(n, b=(0, 1.105, -.225)):
    """Solo importan las direcciones: con el largo de su cola, las de abajo terminan apoyadas en el suelo."""
    b = V(*b); k = b[1]/.836
    return [_curva_n(q, n) for q in (
        [b, b + V(.02, .16, -.11)*k, b + V(.07, .34, -.17)*k, b + V(.17, .48, -.17)*k, b + V(.30, .52, -.13)*k, b + V(.40, .43, -.08)*k, b + V(.42, .29, -.06)*k, b + V(.36, .18, -.07)*k],            # de fiesta: la hoz cerrada sobre el lomo
        [b, (0, .76*k, -.33), (.01, .60*k, -.42), (.02, .43*k, -.46), (.03, .28*k, -.50), (.05, .22, -.62), (.08, .20, -.80), (.13, .21, -.98)],                    # baja
        [(0, .34, -.225), (.10, .24, -.40), (.30, .20, -.50), (.56, .20, -.48), (.78, .20, -.30), (.88, .20, -.02), (.85, .20, .26), (.68, .20, .48)],     # echada: por su izquierda, hasta los pies
        [b, b + V(.02, .06, -.20), b + V(.05, .13, -.42), b + V(.10, .19, -.64), b + V(.17, .23, -.84), b + V(.26, .24, -1.02), b + V(.36, .20, -1.16), b + V(.46, .13, -1.25)],         # al viento: hacia atrás, sin perder la curva
        [b, (0, .72*k, -.36), (0, .55*k, -.50), (.0, .38*k, -.64), (.0, .28, -.80), (.0, .20, -1.00), (.0, .19, -1.20), (.0, .21, -1.40)])]                         # escoba: la punta apoyada en el suelo

FALDAS_ = [f'Faldon{i}' for i in range(4)] + [f'Tira{i}' for i in range(10)]
CUELGAN = ('ObiP', 'FrascoS', 'Cascabel', 'CoposC', 'KunaiC', 'FrascoA', 'FrascoB', 'FrascoC', 'Cuaderno', 'HuesoC', 'CuerdaC')
def ejes_vaina(R):
    """La vaina en la espalda: (boca, hacia dónde entra la hoja, hacia dónde va el filo), en el reposo."""
    a, b, c = R.VAINA; u = uni(b - a); n = uni(cruz(u, c - a)); n = n if n[2] < 0 else -n; return a, u, cruz(n, u)
def envaina(e, W, pos, x0, S0, k):
    """La espada camino a su vaina (k de 0 a 1): (lugar, giro). Entra por la boca: primero va arriba del hombro y de ahí baja."""
    a_, u_, s_ = ejes_vaina(e.R); T_ = W['Torso']; z_ = pos['Torso'] + T_ @ (a_ - u_*e.R.BOCA - e.P['Torso']); y_ = z_ - T_ @ u_*1.05
    return x0*(1 - k)**2 + y_*2*k*(1 - k) + z_*k*k, mezcla_giro(S0, M_(T_ @ u_, T_ @ s_) @ M_(e.ma['I']['a'], e.filo).T, suave(k/.58))
def acompana(e):
    """Al envainar (o al sacarla), la mano va con la espada hasta donde le da el brazo; ahí la suelta y la hoja cae sola en la vaina."""
    base = e.resolver
    def resolver(p):
        k = float(p['enfu'][0])
        if k <= .004 or k >= .97: return base(p)
        mem = dict(e._mem); o, W, pos = base({**p, 'enfu': np.zeros(1)}); x0, S0 = pos['Mandoble'], W['Mandoble']; x1, S1 = envaina(e, W, pos, x0, S0, k); w = 1 - suave((k - .40)/.55); M0 = W['ManoI']; Rh = mezcla_giro(M0, S1 @ S0.T @ M0, .72*w)
        xh = mz(pos['ManoI'], x1 - Rh @ (M0.T @ (x0 - pos['ManoI'])), w); R0, r0 = W[e.raiz], pos[e.raiz]; H = R0.T @ Rh @ e.ma['I']['M']; q = p['manoI'].copy(); q[:3] = R0.T @ (xh - r0); q[3:6] = H[:, 0]; q[6:9] = cruz(H[:, 0], H[:, 1]); q[10:13] = 0, 0, 1
        e._mem = mem; return base({**p, 'manoI': q, '_env': (x0, S0)})
    e.resolver = resolver; return e
def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9, getattr(R, 'COLA_BASE', (0, 1.105, -.225))); up_t, mi_t = (uni(q) for q in R.TRONCO_EJES); BT = M_(up_t, uni(mi_t - up_t*np.dot(mi_t, up_t))); C0 = _dirs(R.JUNTAS); FA = [*FALDAS_, *CUELGAN]; EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); LI = [uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_ for t in C0]; HO = {n: (g, uni(cruz(-Y1, d))) for n, (g, d) in R.HOJAS.items()}
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']; baja = p.get('_baja')
        if abs(dz) + abs(dy) > 1e-4 or baja is not None:                                                                                    # la cabeza se adelanta (oler, aullar, cabecear)
            d = V(0, dy, dz) + (W['Torso'].T @ baja if baja is not None else 0); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/10)); C = W['Cabeza']; g2 = max(v('grune'), v('grune', 1)); ms = min(1.0, max(0.0, v('masc'))); poner('Mandibula', giro(x=bo - 4.0*(1 - min(1, max(0, bo/12))))); fe = v('feliz'); du = v('duerme') > .5 and fe <= .5; sa, ba = p['lengua']
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); s1, tr = max(0, s), max(0, -s); poner('Hocico' + l, giro(-4*g - 2.0*s1, 0, sg*(4*g + 3.4*s1 - 2*tr)), (sg*(.008*g + .009*s1), .020*g + .011*s1 - .006*tr + .003*ab, 0), e=(1 + .030*s1, 1 - .22*g - .05*s1 - .03*ab, 1))
            poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(16*s1 - 56*tr))), e=.75 + .55*s1 + .35*tr); poner('Colmillo' + l, e=(1, max(.002, min(1, ab*.9), min(1, g*1.15)), 1)); c, n, la, up, _ = e.ojos[l]; b = v('parpB', i)*(1 - fe); gr = 1 + .7*max(0, -v('parpado' + l) - .02); poner('Ojo' + l, e=gr); poner('Pupila' + l, ry(math.radians(p['mirada'][0]*getattr(e, 'mira', .6))) @ rx(-math.radians(p['mirada'][1]*getattr(e, 'mira', .6))), e=gr)
            poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b)), e=.88 + .12*min(1, 4*b)); poner('PupilaG' + l, e=max(.05, v('pupila'))); poner('Feliz' + l, e=1.0 if fe > .5 else .002); poner('Sueno' + l, e=1.0 if du else .002); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 6*g + 4*s1)), e=max(.002, 1 - 1.4*ms)); pa_ = 1.0 if fe > .5 else v('parpado' + l); ce, u_ = -3.0 if fe > .5 else v('ceno' + l), v('ceja' + l); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*u_ + 13*max(-.6, pa_ - .25))), n*(.14*max(0, u_) + .0016*abs(ce)))
            poner('OrejaP' + l, eje_giro(R.EJE_DOBLEZ[l], math.radians(104*v('dobla', i))))
        poner('Dientes', e=max(.002, min(1, max(ab*1.2, g2*1.6 - .35)))); poner('DientesB', e=max(.002, min(1, max(ab*1.3, g2*1.5 - .3)))); poner('Arrugas', e=max(.002, min(1, g2*1.6 - .25)*(1 - ms)))
        poner('Afuera', e=max(.002, v('afuera')*(1 - suave((bo - 2.0)/4))*(1 - min(1, g2*3))*(1 - min(1, 3*ms))))
        poner('Lengua0', giro(-2*ab + 5*ba), (0, -.004*ba, .070*sa)); poner('Lengua1', giro(15*ba, 3*sa, 0), (0, 0, .030*sa), e=(1, 1, 1 + .30*max(0, sa))); poner('Lengua2', giro(58*ba, 9*sa, -5*sa), None, e=(1, 1, .50 + 1.60*max(0, sa)))
        poner('Mascara', rx(math.radians(20*(1 - ms))), (0, -.235*(1 - ms), -.120*(1 - ms)), e=max(.002, min(1, 2.2*ms))); poner('MascaraB', None or I3, (0, .030*ms, .010*ms), e=max(.002, min(1, 1.6*(1 - ms))))
        # ---- el pelo: se eriza con un número; el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .65)*(.10 + .90*fr) - .24*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .4); poner(n, eje_giro(EJG[n], math.radians(42*k)), e=(1 + .16*max(0, k))*(1 - (.40 if al else .12)*suave((bo - 20)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k))); poner('NucaP', cae(.45) @ rx(math.radians(-30*q)), e=1 + .12*max(0, q)); poner('Copete', rx(math.radians(-14*q)), e=1 + .08*max(0, q))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.40) @ rz(sg*math.radians(34*q)))
        # ---- hombreras y manto acompañan a medias al brazo; los faldones y lo que cuelga del cinto se levantan con el muslo que tienen debajo
        EL = {}
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); EL[l] = (el, az); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .50*(el + 56))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        for n, (g_, ej) in HO.items():
            g_ = (g_ + 180) % 360 - 180; an = 0.0
            for l, sg in (('D', 1), ('I', -1)): el, az = EL[l]; hacia = sg*(90 - max(-50, min(75, az))*.8); w = max(0.0, 1 - abs((g_ - hacia + 180) % 360 - 180)/88); an = max(an, w*max(0.0, .72*(el + 50)))
            poner(n, eje_giro(ej, math.radians(min(74, an) + 10*q)))
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}
        for n in FA:
            if n not in P: continue
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); lado = abs(d[0]) > .10; m_ = Mu['D' if d[0] > 0 else 'I'] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .30))*(.95 if lado else .60)*(.86 if n in CUELGAN else 1)))
        # ---- la cola: mezcla de formas; encima sube, se mece entera y la punta sacude aparte
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .50)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(5)); u = (i + 1)/n9; t = ry(math.radians(ba*min(1, .55 + .6*u) + pu*max(0, u - .45)/.55)) @ rz(math.radians(-.55*ba*min(1, 1.6*u) - .5*pu*max(0, u - .45)/.55)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else LI[i]; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
        # ---- las armas: la de la derecha, la de la izquierda, el copo, la vaina y Don Tronco
        MI, MD = e.ma['I'], e.ma['D']; a0 = MI['a']; Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)
        GR = eje_giro(MI['n'], math.radians(v('arma'))); a2 = MD['s']
        def toma(l, ej, cu=.112, menos=math.radians(43)):
            """Cómo la lleva en el puño. Si el arma apunta en la línea del antebrazo, el cabo se le metería por la muñeca: la toma un poco más atrás. Si la hoja se le viene encima del
            brazo, como al echársela al hombro, la abre lo justo para que pase por al lado."""
            fa = W['Mano' + l].T @ uni(pos['Mano' + l] - pos['Antebrazo' + l]); c = float(np.clip(np.dot(ej, fa), -1, 1)); k = menos - math.acos(-c); n = cruz(-fa, ej); d = .5*(k + math.sqrt(k*k + .012)); return (eje_giro(n/np.linalg.norm(n), d) if np.linalg.norm(n) > 1e-4 and d > .004 else I3), cu*suave((c - .45)/.40)
        TI, si = toma('I', GR @ a0); TD, sd = toma('D', a2)
        poner('Mandoble', TI @ GR @ eje_giro(a0, math.radians(v('rueda'))), TI @ GR @ a0*(v('desliza') + si), e=v('tamE')); poner('Hacha2', TD @ eje_giro(a2, math.radians(v('rueda2'))), TD @ a2*(v('desliza2') + sd), e=v('tamE'))
        def libre(n, q, B0_, k):
            ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto(n, mz(pos[n], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W[n], M_(ax, fl) @ B0_.T, k), o, W, pos)
        k = v('enfu')
        if k > .001: x0, S0 = p.get('_env') or (pos['Mandoble'], W['Mandoble']); e.suelto('Mandoble', *envaina(e, W, pos, x0, S0, k), o, W, pos)
        if v('espL') > .001: libre('Mandoble', p['espL'], M_(a0, e.filo), v('espL'))
        if v('hacL') > .001: libre('Hacha2', p['hacL'], M_(a2, MD['d']), v('hacL'))
        poner('Shuriken', e=max(.002, v('shu'))); q = p['tro']; k = float(q[0]); m_ = Mu['I']; d = V(-.35, 0, -.94); an = max(0.0, math.atan2(float(np.dot(m_, d)), max(-m_[1], .10)) - .06) if 'CuerdaT' in P else 0.0      # al cinto, se levanta con el muslo que le pega por debajo
        poner('Tronco', eje_giro(cruz(Y1, d), -an*.90*(1 - min(1, k))), e=max(.002, float(q[10]))); poner('CuerdaT', eje_giro(cruz(Y1, d), -an*.60), e=max(.002, 1 - 1.2*k))
        if k > .001: up_ = uni(R0 @ np.array(q[7:10], float)); mi = R0 @ np.array(q[4:7], float); mi = uni(mi - up_*np.dot(mi, up_)); e.suelto('Tronco', mz(pos['Tronco'], r0 + R0 @ np.array(q[1:4], float), k), mezcla_giro(W['Tronco'], M_(up_, mi) @ BT.T, k), o, W, pos)
        poner('Casco')
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

HU.extras = extras; HU.formas_cola = formas_cola
def _gira_con(p, R0, R1, c, k):
    """Al dar una vuelta entera en un cuarto de segundo, la tela va con ella y no se queda atrás enroscada: gira k veces lo que giró el cuerpo; el resto es vuelo."""
    d = R1 @ R0.T; an = math.acos(max(-1.0, min(1.0, (float(np.trace(d)) - 1)/2)))
    if an < .004: return
    ej = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]])/(2*math.sin(an)); G = eje_giro(uni(ej), an*k).astype(np.float32); c = np.asarray(c, np.float32); p.x = np.ascontiguousarray((p.x - c) @ G.T + c); p.v = np.ascontiguousarray(p.v @ G.T); p.f0 = np.ascontiguousarray((p.f0 - c) @ G.T + c); p.e0 = None
class Falda(HU.Falda):
    """El abrigo se infla y gira, pero nunca se le da vuelta. quieto: en los clips del Berserker, que no lo lleva, ni se calcula."""
    quieto = False
    def reinicia(s): s.x = None; s.Rr = None
    def cuelga(s, C, c0, lim=50):
        for _ in range(2): HU.Falda.cuelga(s, C, c0, lim)
    def paso(s, p, o, W, pos, dt, vi):
        if s.quieto: [_quieta(s.e, n, 'Cadera', o, W, pos) for n in s.sueltas]; return
        R1 = W[s.e.raiz]
        if s.x is not None and getattr(s, 'Rr', None) is not None: _gira_con(s.p.p, s.Rr, R1, pos['Cadera'], .82)
        s.Rr = R1.copy(); HU.Falda.paso(s, p, o, W, pos, dt, vi)
def _quieta(e, n, pa, o, W, pos): o[n] = dict(r=I3); W[n] = W[pa]; pos[n] = pos[pa] + W[pa] @ (e.P[n] - e.P[pa])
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
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO; G, a, f, n = R._ejes_arma(); e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=a, arma=None, centro=(0, 1.15, 0), planta=(0, bo[1], bo[2]), parpado=60*1.09, extras=extras(R), rodillas=.24, lado='I', codos=15.0)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic = 0.0; e.dura = 6.0; return TR.traductor(acompana(e), extras)

def choques_tira(R, e):
    """Lo que las puntas de la bufanda no atraviesan: el torso, los brazos, las caderas y los muslos."""
    P = e.P; cap = R._capsula_el
    def f(W, pos):
        en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); Q = [(en('Torso', (0, 1.58, .010)), W['Torso'], np.array([.475, .36, .375])), (en('Torso', (0, 1.30, .0)), W['Torso'], np.array([.330, .24, .290])), (en('Cadera', (0, 1.06, -.010)), W['Cadera'], np.array([.380, .23, .345])), cap(pos['Tronco'] - W['Tronco'] @ V(.03, .22, .01), pos['Tronco'] + W['Tronco'] @ V(.03, .22, .01), .190)]
        for l in 'DI': Q += [cap(pos['Brazo' + l], pos['Antebrazo' + l], .205), cap(pos['Antebrazo' + l], pos['Mano' + l], .180), cap(pos['Muslo' + l], pos['Canilla' + l], .255)]
        return Q
    return f
def inercia(m, e, R):
    P = e.P; N1, N2 = [], []; hay = lambda n: n in P
    for k in range(8): N1.append((f'Gola{k}', V(0, -.18, 0) + R.GOLA[f'Gola{k}'][1]*.06, 5.8 + .5*((k*3) % 5)/4, .30, 16, .6, .05, .02)); N1.append((f'Gorja{k}', V(0, -.18, 0) + R.GOLA[f'Gorja{k}'][1]*.09, 5.2 + .5*((k*2) % 5)/4, .28, 20, .7, .05, .02)); N1.append((f'Manto{k}', V(0, -.24, 0) + R.HOJAS[f'Manto{k}'][1]*.12, 4.2 + .5*((k*3) % 5)/4, .28, 20, .9, .06, .02))
    for l, sg in (('D', 1), ('I', -1)):
        N1 += [('Oreja' + l, R.PUNTA_O[l] - P['Oreja' + l], 7.5 if l == 'D' else 8.0, .30, 12, .4, .02, .02), ('Patilla' + l, V(sg*.06, -.16, -.04), 5.0, .28, 18, .7, .05, .02), ('MangaP' + l, V(0, -.20, 0), 3.0, .32, 50, 1.0, .55, .03)]; N2 += [('OrejaP' + l, R.PUNTA_O[l] - P['OrejaP' + l], 6.0 if l == 'D' else 6.4, .20, 20, .6, .03, .02), ('Correa' + l, V(-sg*.02, -.14, 0), 3.4, .24, 34, .8, .50, .02), ('Dije' + l, V(0, -.12, 0), 0, 1.6, 150, .7, 1.0, .02)]
    N1 += [('Copete', V(0, .10, -.10), 7.0, .30, 8, .5, .02, .02), ('NucaP', V(0, -.18, -.05), 4.6, .28, 18, .8, .06, .02), ('Lengua1', V(0, 0, .13), 7.0, .40, 9, .2, .02, .02), ('NudoB', V(-.04, -.08, -.04), 6.0, .34, 10, .3, .05, .02), ('Borla', V(0, -.17, 0), 0, 1.6, 150, 1.0, 1.0, .02), ('Frasco', V(0, -.33, 0), 0, 1.1, 150, .4, 1.0, .02),
           ('ObiP', V(-.01, -.20, .04), 3.0, .28, 46, .9, .50, .02), ('FrascoS', V(0, -.12, .05), 3.6, .26, 24, .15, .35, .05), ('Cascabel', V(0, -.24, .03), 2.8, .22, 38, .3, .55, .04), ('CoposC', V(0, -.12, .04), 4.2, .26, 16, .15, .30, .05), ('KunaiC', V(0, -.18, .04), 3.4, .26, 24, .15, .35, .05),
           ('FrascoA', V(0, -.16, .0), 3.6, .24, 30, .15, .45, .05), ('FrascoB', V(0, -.15, .0), 3.9, .24, 30, .15, .45, .05), ('FrascoC', V(0, -.17, .0), 3.4, .24, 30, .15, .45, .05), ('Cuaderno', V(0, -.16, .06), 3.0, .28, 22, .15, .35, .05), ('HuesoC', V(0, -.15, .08), 3.3, .26, 30, .15, .40, .05), ('CuerdaC', V(0, -.36, .03), 2.4, .24, 48, .6, .60, .02)]
    N2 += [('Lengua2', V(0, 0, .13), 5.0, .26, 26, .5, .06, .02), ('NudoC', V(0, -.13, -.04), 3.2, .22, 60, 1.4, .50, .02), ('AstroC', V(0, -.11, 0), 0, 1.3, 120, .6, 1.0, .02), ('BufT', V(0, -.08, -.02), 3.6, .22, 50, 1.4, .40, .02)]
    for i, hz in enumerate((2.9, 2.7, 3.2, 3.3)): N1.append((f'Faldon{i}', V(0, -.24, 0), hz, .28, 34, .9, .45, .02))
    for i in range(10): N1.append((f'Tira{i}', V(0, -.18, 0), 3.4 + .5*((i*3) % 5)/4, .26, 26, .25, .35, .02))
    N1, N2 = [q for q in N1 if hay(q[0])], [q for q in N2 if hay(q[0])]; ch = choques_tira(R, e); TI = R.TIRAS
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(6.2, 4.2), amortigua=.50, aire=.6, peso=.03, tope=.26, base=.36, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=R.SUELO_COLA),
          Cadena(e, [f'BufA{i}' for i in range(6)], TI['BufA'][-1], hz=(1.7, 1.2), amortigua=.30, aire=2.3, peso=.95, tope=.70, base=2.6, choca=ch, suelo=.03), Cadena(e, [f'BufB{i}' for i in range(5)], TI['BufB'][-1], hz=(1.9, 1.3), amortigua=.30, aire=2.1, peso=.95, tope=.70, base=2.6, choca=ch, suelo=.03),
          *[Cadena(e, [f'{n}{i}' for i in range(3)], TI[n][-1], hz=hz, amortigua=.28, aire=2.4, peso=.90, tope=.62, base=1.9, choca=ch, suelo=.03) for n, hz in (('CinA', (2.1, 1.5)), ('CinB', (2.4, 1.7))) if n in TI],
          Cadena(e, [f'Punta{i}' for i in range(3)], TI['Punta'][-1], hz=(5.2, 3.2), amortigua=.24, aire=.8, peso=.10, tope=.50, base=.30)]
    I_ = Inercia(e, [N1, N2], C_, [Capa(e, R), Falda(e, R)]); return I_
