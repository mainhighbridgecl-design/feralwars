"""Esqueleto de la Maine Coon jugable: el de maine_coon_huesos.py (los mismos campos para pedir una postura) con lo que ella tiene de propio.

  leona     la leona del broche abre los ojos (0 a 1)          carton    el cartón del cinto: 1 en su lugar, 0 cuando lo tiene en la mano
  pliega    las hojas de la falda se recogen, para sentarse donde sea                      trenza    la trenza va al hombro: (cuánto hacia el lado, cuánto hacia atrás), en grados

Los colmillos no se le ven con la boca cerrada; el pelo de la nuca no cuelga suelto, porque va tirante a la trenza; y la trenza cuelga de la cabeza, pero su lugar es la espalda.
"""
import math
import numpy as np
from maine_coon_hembra_copias import HU
globals().update({k: v for k, v in vars(HU).items() if not k.startswith('__')})

PROPIO = {**HU.PROPIO, 'leona': 0.0, 'carton': 1.0, 'pliega': 0.0, 'trenza': (0, 0)}
AT = dict(HU.AT)

def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); FA = [f'Faldon{i}' for i in range(7)]; EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); NU = {}
    for p_ in 'AB':
        for c in range(5): NU[f'Nuca{p_}{c}'] = uni(cruz(-Y1, R.polar(108 + 144*(c + .5)/5)))
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]; dz, dy = p['asoma']
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/9)); C = W['Cabeza']; poner('Mandibula', giro(x=bo - 4.0*(1 - min(1, max(0, bo/14)))))
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); poner('Hocico' + l, giro(-7*g - 2*max(0, s), 0, sg*(6*g + 4*max(0, s))), (sg*.008*max(0, s), .022*g + .010*max(0, s) - .005*max(0, -s), .004*g)); poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(14*s if s > 0 else 58*s))), e=1 + .24*max(0, s) - .14*max(0, -s))
            k = min(1, max(suave((bo - 3)/9), suave((g - .25)/.5))); poner('Colmillo' + l, e=(max(.05, min(1, k*1.6)), max(.02, k), max(.05, min(1, k*1.6)))); c, n, la, up, _ = e.ojos[l]; fe = v('feliz'); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-26*b))); poner('PupilaG' + l, e=max(.002, v('pupila'))); poner('Rubor' + l, e=max(.002, v('rubor')))
            x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 5*g + 4*max(0, s))))
        g = max(v('grune'), v('grune', 1)); poner('Dientes', e=max(.002, min(1, max(ab*1.6 - .3, g*1.5 - .4)))); poner('DientesB', e=max(.002, min(1, max(ab*1.6 - .3, g - .3)))); poner('Arrugas', e=max(.002, min(1, g*1.6 - .25))); sa, ba = p['lengua']; poner('Lengua0', giro(-2 + 8*ba), (0, -.008*ba, .120*sa)); poner('Lengua1', giro(46*ba), (0, 0, .030*sa))
        # ---- el pelo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): al = n[:4] == 'Gorj'; fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if al else .60)*(.10 + .90*fr) - .34*min(1, max(0, bo/40))*(1 - fr)*(1.0 if al else .5); poner(n, eje_giro(EJG[n], math.radians(40*k)), e=(1 + .18*max(0, k))*(1 - (.80 if al else .25)*suave((bo - 18)/24)*(1 - fr)**1.3))
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k)))
        for n, ej in NU.items(): k = q*(1.0 if n[4] == 'A' else .75); poner(n, eje_giro(ej, math.radians(26*k)), e=1 + .14*max(0, k))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.30) @ eje_giro(uni(cruz(-Y1, V(sg, 0, -.4))), math.radians(44*q))); poner('PatillaB' + l, cae(.35 + .35*ab) @ eje_giro(uni(cruz(-Y1, V(sg, 0, .1))), math.radians(40*q + 26*ab)))
        poner('Copete', rx(math.radians(-16*q)), e=1 + .12*q); a_, b_ = p['trenza']; poner('Trenza0', C.T @ mezcla_giro(C, W['Torso'], .78) @ rz(math.radians(a_)) @ rx(math.radians(b_)))
        # ---- hombreras, rodilleras, broche
        for l, sg in (('D', 1), ('I', -1)):
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .45*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:]); poner('Rodillera' + l, mezcla_giro(I3, o['Canilla' + l]['r'].T, .42))
        poner('Broche'); poner('BrocheOjos', e=max(.002, v('leona')))
        # ---- las hojas de la falda se levantan con el muslo que tienen debajo
        Mu = {l: W['Cadera'].T @ uni(pos['Canilla' + l] - pos['Muslo' + l]) for l in 'DI'}; pl = v('pliega')
        for n in FA:
            d = P[n] - P['Cadera']; d = uni(V(d[0], 0, d[2])); lado = abs(d[0]) > .05; m_ = Mu['D' if d[0] > 0 else 'I'] if lado else (Mu['D'] if Mu['D'][2] > Mu['I'][2] else Mu['I']); an = math.atan2(max(-.2, float(np.dot(m_, d))), max(-m_[1], -.35)); poner(n, eje_giro(cruz(Y1, d), -max(0, an - (.10 if lado else .22))*(.95 if lado else .72)*(1 - pl) - .35*pl), e=(1, max(.10, 1 - .82*pl), 1) if pl > .001 else None)
        poner('Bolsa', e=max(.002, v('carton')))
        # ---- la cola: mezcla de formas, encima barre y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; A = W['Cadera']; Ra = A; Ry_ = mezcla_giro(A, R0, .55)
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); u = (i + 1)/n9; t = ry(math.radians(ba*(.35 + .65*u) + pu*max(0, u - .55)/.45)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = Ry_ @ (eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t); Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
            if i: poner(f'ColaE{i}', e=max(.002, v('eriza')))
        # ---- la espada
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Mandoble', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamE')); k = v('espL'); B0_ = M_(a0, e.filo)
        if k > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos)
        # ---- alas de legendario
        a_, b_ = p['ala']
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(14 - 28*a_))) @ rz(sg*math.radians(-12 + 26*a_ + 26*b_))); poner('AlaP' + l, ry(math.radians(sg*(16 - 30*a_))) @ rz(sg*math.radians(-14 + 34*a_ + 30*b_)))
        for n in e.m.orden:
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

def inercia(m, e, R):
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') else punta(m, P, n); N1, N2 = [], []
    for k in range(8): N1.append((f'Gola{k}', pu(f'Gola{k}'), 6.6 + .5*((k*3) % 5)/4, .30, 18, .8, .05, .02)); N1.append((f'Gorja{k}', pu(f'Gorja{k}'), 6.0 + .5*((k*2) % 5)/4, .28, 22, .9, .05, .02))
    for c in range(5): N1.append((f'NucaA{c}', pu(f'NucaA{c}'), 8.0 + .4*((c*2) % 5)/4, .34, 7, .5, .02, .02)); N1.append((f'NucaB{c}', pu(f'NucaB{c}'), 7.6 + .4*((c*3) % 5)/4, .34, 7, .5, .02, .02))
    for l, h in (('D', 0), ('I', .3)): N1 += [('Patilla' + l, pu('Patilla' + l), 5.6 + h, .28, 24, .9, .06, .02), ('PatillaB' + l, pu('PatillaB' + l), 5.8 + h, .30, 22, .9, .06, .02), ('Oreja' + l, pu('Oreja' + l), 8.0, .32, 20, .34, .01, .02)]
    N1 += [('Copete', pu('Copete'), 5.6, .26, 14, .9, .04, .02), ('Bolsa', V(0, -.15, 0), 3.2, .30, 22, .2, .30, .05), ('Cinta', V(0, -.115, 0), 0, 1.5, 150, 1.0, 1.0, .02)]
    for i, hz in enumerate((3.9, 4.3, 4.0, 4.4, 3.8, 4.2, 4.1)): N1.append((f'Faldon{i}', V(0, -.24, 0), hz, .34, 22, .3, .20, .02))
    N2 += [('Cascabel', V(0, -.160, 0), 0, 1.6, 100, .7, 1.0, .05)]
    C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(4.7, 2.8), amortigua=.42, aire=.6, peso=.05, tope=.44, base=.55, choca=lambda W, pos: R.choques_cola(P, W, pos), suelo=[.12, .15, .17, .19, .20, .21, .21, .20, .18]),
          Cadena(e, [f'Trenza{i}' for i in range(R.N_TRENZA)], R.TRENZA[-1], hz=(3.0, 1.5), amortigua=.40, aire=.9, peso=.70, tope=.50, base=.95, choca=lambda W, pos: R.choques_trenza(P, W, pos), suelo=[.10]*R.N_TRENZA)]
    C_ += [Cadena(e, [f'Nudo{q}0', f'Nudo{q}1'], pu(f'Nudo{q}') + P[f'Nudo{q}'], hz=hz, amortigua=.28, aire=1.4, peso=.40, tope=.60, base=.60) for q, hz in (('A', (4.4, 3.1)), ('B', (4.8, 3.4)))]
    return Inercia(e, [N1, N2], C_, [Mantita(e, R)])

HU.extras, HU.inercia, HU.PROPIO = extras, inercia, PROPIO                                                              # esqueleto() es el de él y arma con esto
