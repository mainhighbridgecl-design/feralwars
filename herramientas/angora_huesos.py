"""Esqueleto del Angora jugable: lo que tiene de propio sobre bipedo.py. Uno solo para sus tres clases, con la ropa y las armas de todas. e.clase dice de quién es la animación: 'clerigo',
'mago' y 'arquero' mueven nada más lo suyo; 'todos' (las emociones y las gracias) mueve lo de las tres a la vez, porque la misma animación la usa cualquiera.

  sonrie    cada comisura: 1 = sonrisa de oreja a oreja, -1 = puchero            grune     levanta el labio de cada lado y asoma el colmillo
  parpB     el párpado de abajo, que sube cuando sonríe con los ojos             pupila    0 = raya, 1 = redonda
  sereno    los ojos cerrados como quien reza (feliz: ^ ^)                       bocao     la boca chiquita y redonda del asombro
  gola      se eriza la melena entera (0 a 1)                                    eriza     la cola de escobillón del susto
  colaF     cuánto de cada forma: alta, baja (arrastra), envuelta (sentado) y recta (corriendo); lo que falta para 1 es la de siempre
  cola      sube, barre y sacude la punta, en grados
  dosm      la mano izquierda agarra el bastón (cuánto, en qué punto, hacia dónde van los dedos) o, con el arco, tiene la cuerda (cuánto)
  espL      el arma deja la mano y queda en un lugar: plantada, flotando (cuánto, lugar, hacia dónde apunta, hacia dónde mira)
  alas      la capa del clérigo se abre: (grados, cuánto manda sobre la tela)
  tensa     cuánto se estira la cuerda. Las palas se doblan lo justo para que la cuerda conserve su largo      fle   (cuánto se ve la flecha, 1 en la cuerda / 0 en la mano, cuánto brilla)
  pisa      el arco parado en el suelo: baja hasta apoyar la punta y le salen raíces (es de madera viva)       llama de qué porte arden las velas, la brasa o la estrella del arma
  abraza    la cola sube por la izquierda hasta el pecho, para abrazarla
  alaz      las alas de luz: (cuánto se abren, de 0 a 1; cuánto baten, en grados)
  bizco     cuántos grados mira cada ojo hacia la nariz                       apaga  la vela de adelante de la aureola, apagada (0 a 1)
  pluma     1 = el mago tiene en la mano la pluma de su sombrero
  aro       la aureola: (cabecea, ladea, sube). gorro: la punta del sombrero y la de la capucha se doblan (atrás, al lado), en grados por tramo
  Falda, Manto (las alas del Clérigo), Capa (la del Mago y la del Arquero), Mangas   tela de verdad (pano.py), con memoria: tiende a la forma en que se la dibujó
"""
import math
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano, elipsoide, capsula
from esfinge_huesos import _dirs, _curva_n, _tope, Cuerpo as _Cuerpo
from esfinge_vivo import Aro
import angora as A, angora_ojos as OJ, angora_vivo as G
from angora_porte import cintura
Z_ = V(0, 0, 1); X_ = V(1, 0, 0)
GRUESO = 1.33                                                   # cuánto más grueso quedó el cuerpo con su porte (angora_porte.py)
def lugar(n, *x): o, d, M = G.NUEVO['mapa'][n]; q = d + M @ (V(*x) - o); return cintura(q) if n in ('Cadera', 'Torso', 'Pecho') else q                              # un punto del cuerpo como se lo dibujó, en el de ahora (en reposo)
def ancho(x):
    """Los gestos se escribieron para el primer cuerpo, más angosto: cuánto se corre una mano para quedar igual de lejos del de ahora."""
    return V(.36*max(-.262, min(.262, x[0])), 0, .26*max(-.17, min(.19, x[2])))
E_ = {}                                                         # el esqueleto en uso: lo miran las animaciones de las tres clases
QUE = ['clerigo']                                               # con los números de qué clase se está leyendo angora_clips.py

PROPIO = dict(sonrie=(.15, .05), grune=(0, 0), lengua=(0, 0), parpB=(0, 0), pupila=0.0, rubor=0.0, sereno=0.0, bocao=0.0, gola=0.0, eriza=0.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0), desliza=0.0, rueda=0.0, tamE=1.0, espL=(0, 0, 0, 0, 0, 1, 0, 0, 0, 1), tela=(.45, 80), alas=(0, 0), asoma=(0, 0), mundo=0.0,
              dosm=(0, .15, 0, 0, 1), homb=(0, 0, 0, 0, 0, 0), llama=1.0, tensa=0.0, fle=(0, 1, 0), pisa=0.0, aro=(0, 0, 0), gorro=(0, 0), alaz=(0, 0), abraza=0.0, bizco=0.0, apaga=0.0, pluma=0.0)
AT = dict(cadera=-.030, giro=-.024, torso=0.0, cabeza=.034, manoD=.022, manoI=.022, gola=.05, cola=.05, colaF=.03, sonrie=.02, grune=.02, alas=.03)
ARCO_GIRO, TACO = 180.0, .046                                   # en las animaciones de todos, cuánto se gira el arco para que su espalda quede afuera, y cuánto baja para pararse en el suelo
JALA = .56                                                       # hasta dónde se estira la cuerda: más, y la punta de la flecha se sale del arco

def formas_cola(n):
    b = V(*G.COLA_R[0])
    return [_curva_n(q, n) for q in (
        [b, b + V(.03, -.03, -.18), b + V(.14, .12, -.36), b + V(.30, .42, -.42), b + V(.40, .76, -.36), b + V(.44, 1.06, -.30), b + V(.60, 1.26, -.28)],                              # alta, un signo de pregunta al costado: la capa le queda libre
        [b, b + V(.00, -.18, -.14), b + V(.02, -.46, -.26), b + V(.05, -.68, -.46), b + V(.10, -.72, -.72), b + V(.20, -.72, -.98), b + V(.36, -.71, -1.18)],                        # baja: arrastra por el piso
        [b, (.030, .440, -.320), (.220, .190, -.480), (.510, .150, -.430), (.760, .150, -.160), (.820, .150, .190), (.680, .160, .520), (.410, .180, .720)],                         # envuelta: por la izquierda hasta los pies
        [b, b + V(.05, -.06, -.20), b + V(.17, -.07, -.42), b + V(.36, .02, -.66), b + V(.58, .16, -.86), b + V(.82, .30, -1.02), b + V(1.06, .38, -1.14)],
        [b, b + V(.18, -.14, -.05), (.460, .640, -.130), (.590, .700, .100), (.490, .815, .330), (.260, .960, .480), (-.010, 1.110, .520), (-.260, 1.320, .470), (-.440, 1.580, .370)])]                         # recta: vuela hacia atrás y a un lado, sin taparle la espalda; abrazada: por la izquierda y para arriba, hasta el cachete

class Cuerda:
    """El arco que se dobla. Todo en el marco del arco: a la pala de arriba, f hacia donde sale la flecha, s el costado."""
    def __init__(s, P):
        s.G, s.a, s.f, s.s = G._ejes_arma(); s.k = k_ = G.NUEVO['arco']; s.pu = G.PUNTAS[1]*k_; p = lambda x, y, z=0.0: (s.a*x + s.f*y + s.s*z)*k_; s.N0 = p(G.ALTO_N, G.PUNTAS[1]); s.PR = p(*G.PASA); s.d0 = uni(s.PR - s.N0); s.pa = {}
        for z, l in ((1, 'A'), (-1, 'B')): p0, p1, q = (P[n] - s.G for n in (f'Pala{l}0', f'Pala{l}1', f'Cuerda{l}')); s.pa[l] = dict(z=z, p0=p0, p1=p1, q=q, L=float(np.linalg.norm(s.N0 - q)), D=s.N0 - q)
    def dobla(s, l, N):
        """(giro de la pala de adentro, de la de afuera, muesca) para que la cuerda llegue a N sin cambiar de largo."""
        k = s.pa[l]
        def en(t): A_ = eje_giro(s.s, -k['z']*t*.42); B = eje_giro(s.s, -k['z']*t*.58); return A_, B, k['p0'] + A_ @ (k['p1'] - k['p0'] + B @ (k['q'] - k['p1']))
        lo, hi = -.12, 1.25
        for _ in range(16):
            t = (lo + hi)/2
            if np.linalg.norm(en(t)[2] - N) > k['L']: lo = t
            else: hi = t
        return en((lo + hi)/2)
BULTOS = [('Cabeza', V(0, 1.775, .045), .335), ('Cabeza', V(0, 1.640, .280), .185), ('Pecho', V(0, 1.240, .0), .285*1.28), ('Torso', V(0, 1.020, .0), .250*1.28), ('Cadera', V(0, .790, .0), .285*1.28)]                # lo que la cuerda suelta no puede atravesar

def extras(R):
    n9 = R.N_COLA; FO = formas_cola(n9); C0 = _dirs(R.JUNTAS); EJG = {n: uni(cruz(-Y1, d)) for n, (g, d) in R.GOLA.items()}; GO = dict(R.GOLA); NU = {f'Nuca{p_}{c}': uni(cruz(-Y1, A.polar(108 + 144*(c + .5)/5))) for p_ in 'AB' for c in range(5)}
    def f(e, p, poner, o, W, pos):
        P = e.P; v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']                                                                                             # la cabeza se adelanta (oler, mirar de cerca)
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Torso'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # ---- la cara
        bo = v('boca'); ab = min(1, max(0, bo/9)); C = W['Cabeza']; poner('Mandibula', giro(x=bo - 4.5*(1 - min(1, max(0, bo/14))))); se = v('sereno')
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            s, g = v('sonrie', i), v('grune', i); poner('Hocico' + l, giro(-7*g - 2*max(0, s), 0, sg*(6*g + 4*max(0, s))), (sg*.009*max(0, s), .025*g + .011*max(0, s) - .005*max(0, -s), .004*g)); poner('Comisura' + l, eje_giro(R.EJE_COM[l], math.radians(sg*(14*s if s > 0 else 52*s))), e=1 + .24*max(0, s) - .14*max(0, -s))
            poner('Colmillo' + l, e=(1, max(.002, min(1, max(ab*1.3 - .25, g*1.2))), 1)); c, n, la, up, _ = e.ojos[l]; fe = max(v('feliz'), se); b = v('parpB', i)*(1 - fe); poner('ParpadoB' + l, eje_giro(la, math.radians(-OJ.SUBE_ABAJO*b)), e=OJ.saca_abajo(b, fe)); poner('PupilaG' + l, e=max(.002, v('pupila'))); poner('Rubor' + l, e=max(.002, v('rubor')))
            pa = mz(v('parpado' + l), 1.0, se); poner('Parpado' + l, eje_giro(n, math.radians(sg*mz(v('ceno' + l), -3, se))) @ eje_giro(la, math.radians(e.par*pa)), e=v('ojo')*OJ.saca_parpado(pa, fe)); q = OJ.hunde_ojo(pa, fe); poner('Ojo' + l, e=v('ojo')*q); poner('Pupila' + l, ry(math.radians(-sg*v('bizco'))) @ o['Pupila' + l]['r'], e=v('ojo')*q)          # abierto, se guarda debajo de la frente
            poner('Sereno' + l, e=max(.002, se)); x = p['bigote' + l]; poner('Bigotes' + l, giro(x[0], -sg*x[1], sg*(x[2] + 5*g + 4*max(0, s))))
        g = max(v('grune'), v('grune', 1)); poner('Dientes', e=max(.002, min(1, max(ab*1.6 - .3, g*1.5 - .4)))); poner('DientesB', e=max(.002, min(1, max(ab*1.6 - .3, g - .3)))); poner('Arrugas', e=max(.002, min(1, g*1.6 - .25))); poner('BocaO', e=max(.002, v('bocao')))
        sa, ba = p['lengua']; poner('Lengua0', giro(-2 + 8*ba), (0, -.008*ba, .115*sa)); poner('Lengua1', giro(46*ba), (0, 0, .030*sa))
        # ---- el pelo: se eriza con un número, y el de la cabeza sigue cayendo hacia abajo aunque mire al cielo
        q = v('gola') + .05*(v('respira') - .4)
        for n, (g_, d) in GO.items(): fr = suave((abs((g_ + 180) % 360 - 180) - 5)/85); k = q*(1.0 if n[:4] == 'Gorj' else .72)*(.10 + .90*fr) - .34*min(1, max(0, bo/40))*(1 - fr)*(1.0 if n[:4] == 'Gorj' else .5); poner(n, eje_giro(EJG[n], math.radians(46*k)), e=(1 + .20*max(0, k))*(1 - (.70 if n[:4] == 'Gorj' else .20)*suave((bo - 18)/24)*(1 - fr)**1.3))     # con la boca muy abierta, el pelo del mentón se hace a un lado
        up = C.T @ (R0 @ Y1); cae = lambda k: lleva(Y1, uni(mz(Y1, up, k)))
        for n, ej in NU.items(): k = q*(1.0 if n[4] == 'A' else .75); poner(n, cae(.62) @ eje_giro(ej, math.radians(50*k)), e=1 + .16*max(0, k))
        for l, sg in (('D', 1), ('I', -1)): poner('Patilla' + l, cae(.50) @ eje_giro(uni(cruz(-Y1, V(sg, 0, -.4))), math.radians(44*q))); poner('PatillaB' + l, cae(.55 + .25*ab) @ eje_giro(uni(cruz(-Y1, V(sg, 0, .1))), math.radians(40*q + 26*ab)))
        poner('Copete', rx(math.radians(-22*q)), e=1 + .15*q)
        # ---- las hombreras acompañan a medias al brazo
        for l, sg in (('D', 1), ('I', -1)):
            if 'Hombrera' + l in P: d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az)) @ rz(sg*math.radians(max(-16, min(34, .45*(el + 48))))), p['homb'][:3] if l == 'D' else p['homb'][3:])
        # ---- la cola: mezcla de formas, encima barre y sacude la punta
        w = p['colaF']; w0 = max(0.0, 1 - float(w.sum())); al, ba, pu = p['cola']; Ra = W['Cadera']; Ry_ = mezcla_giro(Ra, R0, .55)                                                     # no copia toda la inclinación de la cadera
        for i in range(n9):
            t = C0[i]*w0 + sum(FO[j][i]*w[j] for j in range(4)); h = v('abraza'); t = mz(t, FO[4][i], h) if h > .001 else t; u = (i + 1)/n9; t = ry(math.radians(ba*(.35 + .65*u) + pu*max(0, u - .55)/.45)) @ uni(t); lat = uni(cruz(Y1, V(t[0], 0, t[2]))) if abs(t[1]) < .97 else X_; t = eje_giro(lat, math.radians(-al*(1 - .3*u))) @ t; t = Ry_ @ t; Rw = lleva(Ra @ C0[i], t) @ Ra; poner(f'Cola{i}', Ra.T @ Rw); Ra = Rw
            if i: poner(f'ColaE{i}', e=max(.002, v('eriza')))
        # ---- el arma
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Mandoble', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamE')); k = v('espL'); B0_ = M_(a0, e.frente)
        if k > .001: Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0); q = p['espL']; ax = uni(Rm @ uni(q[4:7])); fl = Rm @ np.array(q[7:10], float); fl = fl - ax*np.dot(fl, ax); fl = uni(fl) if np.linalg.norm(fl) > .02 else marco(ax)[0]; e.suelto('Mandoble', mz(pos['Mandoble'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Mandoble'], M_(ax, fl) @ B0_.T, k), o, W, pos); h = e.bajo(W, pos)
        if k > .001 and h < -.012: e.suelto('Mandoble', pos['Mandoble'] - V(0, h + .012, 0), W['Mandoble'], o, W, pos)                             # tirada o al recogerla, no se hunde en el suelo
        lla = v('llama'); vv = lambda rit, sim=360: math.radians(e.vueltas(rit, sim)); x, z, y = p['aro']; poner('Aureola', giro(x, 0, z), (0, y, 0)); x, z = p['gorro']; [poner(f'{n}{i}', giro(x*k, 0, z*k)) for n, k in (('Gorro', 1.0), ('Punta', .8)) for i in range(3)]
        for i in range(6): poner(f'Vela{i}', e=np.maximum(.002, np.array([1 + .22*max(0, lla - 1), (1 + .50*max(0, lla - 1))*(1.06 + .13*math.sin(vv(700 + 90*i) + i*2.1)), 1 + .22*max(0, lla - 1)])*min(1.0, lla)*(1 - v('apaga')*(i == 0))))          # con más luz crecen para arriba, no se engordan
        poner('PlumaG', e=max(.002, 1 - v('pluma')))                                                                   # la pluma del sombrero, cuando la usa para escribir
        for i, n in enumerate(('Brasa', 'Cristal')): poner(n, I3, a0*(.007*math.sin(vv(260) + i*math.pi)), e=max(.002, (lla if lla < 1 else 1 + .32*(lla - 1))*(1 + .05*math.sin(vv(520) + i*2.0))))
        if 'Chispazo' in P: nn = max(1, round(e.largo*13)); j = int(e.tic/e.largo*nn + 1e-6) % nn; h = (j*2654435761) % 97/97.0; poner('Chispazo', eje_giro(a0, math.radians(180*(j % 2))) @ eje_giro(e.frente, math.radians(26*(h - .5))), e=max(.002, (.72 + .55*h)*(lla if lla < 1 else 1 + .40*(lla - 1)) if (j*7) % 5 else .002))
        if e.clase in ('arquero', 'todos'): to = e.clase == 'todos'; pi = k if to else v('pisa'); poner('Arco', eje_giro(a0, math.radians(ARCO_GIRO if to else 0.0)), -a0*(TACO*pi)); poner('Raices', e=max(.002, suave(pi))); arco(e, p, poner, o, W, pos, k)
        # ---- las alas de luz
        k, b = float(p['alaz'][0]), float(p['alaz'][1])
        for l, sg in (('D', 1), ('I', -1)): poner('AlaLuz' + l, ry(math.radians(sg*26*(1 - k))) @ rz(math.radians(sg*(b - 62*(1 - k)))), e=max(.002, suave(min(1, k*1.05)))); poner('AlaLuzP' + l, ry(math.radians(sg*18*(1 - k))) @ rz(math.radians(sg*(.75*b - 66*(1 - k)))))
        # ---- alas y adornos de legendario
        fl = math.sin(vv(30)) if e.largo > 1 else 0.0
        for l, sg in (('D', 1), ('I', -1)): poner('Ala' + l, ry(math.radians(sg*(6 + 5*fl))) @ rz(math.radians(sg*4*fl)))
        poner('Halo', eje_giro(uni(V(0, 1, .0)), math.radians(e.vueltas(30, 120)) if e.largo > 1 else 0.0))
        for n in e.m.orden:                                                                                             # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f

def arco(e, p, poner, o, W, pos, k):
    """La cuerda llega a los dedos de la mano D, o cede si roza el cuerpo; las palas se doblan lo justo y la flecha va de la cuerda a su apoyo."""
    v = lambda q, i=0: float(p[q][i]); K = e.arco; P = e.P; Wa, ga = W['Arco'], pos['Arco']; N = K.N0 - K.f*min(JALA, v('tensa'))*K.k; w = suave((v('dosm') - .02)/.96)*(1 - k); MD = e.ma['D']; dedo = pos['ManoD'] + W['ManoD'] @ e.pellizco
    br = Wa.T @ (pos['AntebrazoI'] - ga); mu = Wa.T @ (pos['ManoI'] - ga); hb = br - mu; ta = (K.pu - float(mu @ K.f))/min(-1e-3, float(hb @ K.f)) if abs(hb @ K.f) > .02 else 0.0
    if k < .5 and 0 < ta < 1.0:                                   # suelta, la cuerda se apoya en la muñequera en vez de cruzar el antebrazo
        x = mu + hb*ta; ls, la_ = float(x @ K.s), float(x @ K.a); fa = max(0.0, .100 - abs(ls))*max(0.0, 1 - abs(la_)/.30); N = N - K.s*math.copysign(fa*1.12, ls if abs(ls) > 1e-3 else 1.0)*(1 - suave((v('tensa') - .04)/.10))
    if w > .001: q = Wa.T @ (dedo - ga); w = w*(1 - suave((float(np.linalg.norm(q - N)) - .10)/.14)) if v('tensa') < .12 else w
    if w > .001: q = Wa.T @ (dedo - ga); at = max(-K.pu - .03, min(-K.pu + JALA*K.k + .04, float(-(q @ K.f)))); q = q + K.f*(float(-(q @ K.f)) - at); N = mz(N, q, w)
    li = (1 - w)*(1 - suave(v('tensa')/.10))
    if li > .01 and k < .999:                                     # suelta, la cuerda se apoya en la cara, el pecho o los muslos: cede en vez de atravesarlos
        for hu, c, r in BULTOS:
            if hu not in W: continue
            x = Wa.T @ (pos[hu] + W[hu] @ (lugar(hu, *c) - P[hu]) - ga)
            for l in 'AB':
                q0 = K.pa[l]['q']; d = N - q0; u = min(1.0, max(.30, float((x - q0) @ d)/float(d @ d))); y = q0 + d*u - x; h = float(np.linalg.norm(y))
                if h < r: y = y + K.f*.35*r; y = y - K.a*float(y @ K.a); N = N + uni(y)*min(.20, (r - h)/u)*li
    for l in 'AB': A_, B, q = K.dobla(l, N); poner(f'Pala{l}0', A_); poner(f'Pala{l}1', B); poner(f'Cuerda{l}', (A_ @ B).T @ lleva(K.pa[l]['D'], N - q))
    ve, en, br_ = p['fle']; x, d = N, uni(K.PR - N); en = min(1.0, max(0.0, float(en)))
    if en < .999: xm, dm = Wa.T @ (dedo - ga), Wa.T @ (W['ManoD'] @ MD['d']); x = mz(xm, x, en); d = uni(mz(dm, d, en)) if dm @ d > -.9 else (d if en > .5 else dm)
    poner('Flecha', lleva(K.d0, d), x - K.N0, e=max(.002, float(ve))); poner('FlechaL', e=max(.002, float(br_)))


# ------------------------------------------------------------------------------ las telas
class Tela:
    """Cuelga de un hueso, choca con el cuerpo y mueve una grilla de huesos. Tiene memoria: vuelve de a poco a la forma en que se la dibujó, así una falda acampanada sigue acampanada."""
    def __init__(s, e, R, nombre, madre, hace): K = R.TELAS[nombre]; s.e, s.R, s.K, s.madre, s.p, s.c = e, R, K, madre, hace(K), K['campo']; s.X0 = np.asarray(K['X0'], float); s.M0 = s.c.marcos; s.sueltas = list(s.c.H); s.x = None; s.idx = [(f, c, f'{s.c.n}{f}_{c}') for f in s.c.filas[1:] for c in s.c.cols]; s.me = K['memoria'][:, None, None]
    def reinicia(s): s.x = None
    def mundo(s, W, pos, n, x): return pos[n] + W[n] @ (np.asarray(x, float) - s.e.P[n])
    def en_madre(s, X, W, pos): P = s.e.P[s.madre]; return pos[s.madre] + (np.asarray(X, float) - P) @ W[s.madre].T
    def quieto(s, W, pos):
        """El cuerpo en reposo, llevado por el hueso del que cuelga la tela."""
        P = s.e.P; T, t0 = W[s.madre], pos[s.madre]; return {n: T for n in P}, {n: t0 + T @ (x - P[s.madre]) for n, x in P.items()}
    def simula(s, W, pos, dt, vi, choques, X0, aire, manda=0.0, me=None):
        """Un paso: X0 es la forma a la que tiende (en reposo); manda, cuánto se le impone; aire, cuánto del aire que la acompaña le llega al moverse. choques(W, pos): con qué choca."""
        M = s.en_madre(X0, W, pos); L1 = choques(W, pos)
        if s.x is None:                                                                                                 # la primera vez el cuerpo va de su reposo a la postura con la tela ya puesta: si no, una pierna adelantada quedaba del lado de afuera
            s.p.poner(M); s.x = pos[s.madre].copy(); L0 = np.array(choques(*s.quieto(W, pos))); L1_ = np.array(L1)
            for i in range(72): k = suave(min(1.0, (i + 1)/54)); s.p.paso(M[0], L0*(1 - k) + L1_*k, 1/120, (0, 0, 0)); X = s.p.x.reshape(s.p.F, s.p.C, 3); X += ((M - X)*(1 - np.exp(-(s.me if me is None else me)/120))).astype(np.float32)
        ve = np.clip((pos[s.madre] - s.x)/dt, -14, 14); s.x = pos[s.madre].copy(); s.p.paso(M[0], L1, dt, vi + ve*aire); X = s.p.x.reshape(s.p.F, s.p.C, 3); k = 1 - np.exp(-(s.me if me is None else me)*dt); k = np.maximum(k, manda); X += ((M - X)*k).astype(np.float32)
        if manda > .5: s.p.v[:] = 0
        return X, M[0]
    def escribe(s, o, W, pos):
        P, T, t0 = s.e.P, W[s.madre], pos[s.madre]; ma = s.p.marcos(s.c.filas, s.c.cols)
        for f, c, n in s.idx: x, R_ = ma[f, c]; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P[s.madre])); W[n], pos[n] = T @ o[n]['r'], np.asarray(x, float)
def _cap(L, a, b, ra, rb=None): L.append(capsula(a, b, ra, rb))
def vara(e, W, pos, L, r):
    """El arma, para las telas que la rozan: el palo entero, o las dos palas del arco."""
    a = W['Mandoble'] @ e.ma['I']['a']; a = a/max(1e-6, float(np.linalg.norm(a))); g = pos['Mandoble']
    if e.clase != 'arquero': _cap(L, g - a*.95, g + a*.80, r); return L
    f = W['Mandoble'] @ e.frente
    for sg in (1, -1): _cap(L, g + a*.14*sg, g + a*.66*sg - f*.10, r)
    return L
def bulto(P, W, pos, L, x=0.0, piernas=tuple(q*GRUESO for q in (.150, .110, .128, .108))):
    """La cadera y las piernas, para lo que cuelga de la cintura. piernas: radios de muslo y canilla, con su pelo."""
    q = lambda n, *z: pos[n] + W[n] @ (lugar(n, *z) - P[n])
    for sg, l in ((1, 'D'), (-1, 'I')): _cap(L, q('Cadera', sg*.060, .790, -.010), q('Cadera', sg*.052, .900, -.008), .170*1.30 + x, .158*1.30 + x); a, b, c, d = piernas; _cap(L, pos['Muslo' + l], pos['Canilla' + l], a + x, b + x); _cap(L, pos['Canilla' + l], pos['Pie' + l], c + x, d + x)
    return L
COLGANTES = ('Frasco0', 'Frasco1', 'Frasco2', 'Vendas', 'Frasco1A', 'SenueloA')
class Falda(Tela):
    def __init__(s, e, R): super().__init__(e, R, 'Falda', 'Cadera', lambda K: R.nueva_falda(K['plano'])); s.Q = [(n, e.P[n], e.m.puntas[n] if hasattr(e.m, 'puntas') and n in e.m.puntas else punta(e.m, e.P, n)) for n in COLGANTES if n in e.m.piezas]; s.uv = {n: s.c.busca((P + v_)[None])[0] for n, P, v_ in s.Q}; s.r0 = {n: s.c.punto(s.uv[n][None])[0] for n, _, _ in s.Q}
    def paso(s, p, o, W, pos, dt, vi):
        X, ag = s.simula(W, pos, dt, vi*.8, lambda W, pos: vara(s.e, W, pos, bulto(s.e.P, W, pos, [], .028), .064), s.X0, .55); _tope(X, ag, uni(mz(-W['Cadera'][:, 1], V(0, -1, 0), .35)), 84, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos); s.cuelgan(o, W, pos, X)
    def corrige(s, o, W, pos):
        """Mezclada con la del reposo, una pierna que se adelantó la atraviesa: cada hueso sale hacia afuera lo justo para dejarla adentro."""
        P, A_, a0 = s.e.P, W['Cadera'], pos['Cadera']; up = A_[:, 1]; X = np.array([a0 + A_ @ (np.asarray(o[n]['t'], float) + P[n] - P['Cadera']) for _, _, n in s.idx]); r = X - a0; r = r - np.outer(r @ up, up); d = r/np.maximum(1e-6, np.linalg.norm(r, axis=1))[:, None]; em = np.zeros(len(X))
        for q in bulto(P, W, pos, [], .034):
            a, b = q[:3], q[3:6]; u = b - a; L = float(np.linalg.norm(u)); u = u/max(1e-6, L); t = np.clip((X - a) @ u, 0, L); w = X - a - np.outer(t, u); R_ = q[6] + (q[7] - q[6])*t/max(1e-6, L); de = np.linalg.norm(w, axis=1) < R_
            if not de.any(): continue
            wp, dp = w - np.outer(w @ u, u), d - np.outer(d @ u, u); A2 = np.maximum(.04, (dp*dp).sum(1)); B2 = (wp*dp).sum(1); C2 = (wp*wp).sum(1) - R_*R_; em = np.maximum(em, np.where(de, np.clip((-B2 + np.sqrt(np.maximum(0, B2*B2 - A2*C2)))/A2, 0, .30), 0))
        if em.max() < .003: return
        for (_, _, n), x, k, e in zip(s.idx, X, em, d):
            if k > .001: x = x + e*k; o[n] = {**o[n], 't': A_.T @ (x - a0) - (P[n] - P['Cadera'])}; pos[n] = x
    def cuelgan(s, o, W, pos, X):
        """Los frascos, las vendas y el cuaderno quedan siempre por fuera de la falda."""
        A_ = W['Cadera']; F, C_ = s.p.F, s.p.C
        for n, P, v_ in s.Q:
            y, x = s.uv[n]; i, j = min(F - 2, int(y)), int(x) % C_; a, b = y - i, x - int(x); j2 = (j + 1) % C_; q = (X[i, j]*(1 - b) + X[i, j2]*b)*(1 - a) + (X[i + 1, j]*(1 - b) + X[i + 1, j2]*b)*a; d = uni(V(P[0], 0, P[2] + .01)); L = float(np.linalg.norm(v_)); sale = float((q - s.mundo(W, pos, 'Cadera', s.r0[n])) @ (A_ @ d)); an = math.atan2(max(0.0, sale + .010), L); r = o[n]['r']; ej = uni(cruz(uni(v_), d)); u = r @ uni(v_); ya = math.atan2(float(u @ d) - float(uni(v_) @ d), 1.0); g = min(1.35, max(0.0, an - ya))
            if g > 1e-4: r = eje_giro(ej, g) @ r; o[n]['r'] = r; W[n] = A_ @ r
class Manto(Tela):
    """La capa: la del mago y la del arquero, de tela; la del clérigo, dos alas de plumas que además se abren."""
    def __init__(s, e, R, nombre): super().__init__(e, R, nombre, 'Torso', lambda K: Pano(K['plano'], **R.CAPA_P, **({'corte': K['corte']} if K['corte'] else {}))); s.alas = s.K.get('alas', False); s.memo = {}
    def meta(s, g):
        k = round(g, 1)
        if k not in s.memo: s.memo[k] = s.R.nudos_alas(k)
        return s.memo[k]
    def choques(s, W, pos, cola=True):
        P = s.e.P; q = lambda n, *z: pos[n] + W[n] @ (lugar(n, *z) - P[n]); L = bulto(P, W, pos, [], .070)
        for sg, l in ((1, 'D'), (-1, 'I')):
            _cap(L, q('Torso', sg*.072, 1.170, .008), q('Torso', sg*.080, 1.300, .004), .215*1.28, .195*1.28); _cap(L, q('Torso', sg*.040, .950, .000), q('Torso', sg*.066, 1.130, .008), .190*1.28, .212*1.28); b = (.125 if s.e.clase == 'arquero' else .150)*GRUESO
            _cap(L, pos['Brazo' + l], pos['Antebrazo' + l], .130*GRUESO, b); _cap(L, pos['Antebrazo' + l], pos['Mano' + l], b, b*.92); _cap(L, pos['Mano' + l], pos['Dedos' + l], .085*GRUESO, .075*GRUESO)
        if cola and 'Cola0' in pos: c = [pos[f'Cola{i}'] for i in range(0, 9, 2)]; [_cap(L, a, b, ra*1.16, rb*1.16) for a, b, ra, rb in zip(c[:-1], c[1:], (.080, .135, .165, .165), (.135, .165, .165, .150))]
        return L
    def paso(s, p, o, W, pos, dt, vi):
        ac, lim = (float(q) for q in p['tela']); ab, ma = (float(q) for q in p['alas']) if s.alas else (0.0, 0.0); T = W['Torso']; X0 = s.X0 if ab < .05 else s.meta(ab)
        X, ag = s.simula(W, pos, dt, vi, s.choques, X0, ac, 1 - math.exp(-60*dt*ma) if ma > .01 else 0.0)
        if ma < .3: _tope(X, ag, uni(-T[:, 1]*.96 - T[:, 2]*.28), lim, s.p.v.reshape(s.p.F, s.p.C, 3))
        s.escribe(o, W, pos)
    def corrige(s, o, W, pos):
        """Mezclada con la del reposo, la capa puede quedar cruzada por un brazo que salió rápido: se la deja siempre del lado de atrás."""
        P, T, t0 = s.e.P, W['Torso'], pos['Torso']; at = -T[:, 2]; F, C_ = len(s.c.filas) - 1, len(s.c.cols); X = np.array([t0 + T @ (np.asarray(o[n]['t'], float) + P[n] - P['Torso']) for n in s.sueltas]); em = np.zeros(len(X)); B = []
        for l in 'DI': B += [(pos['Brazo' + l], pos['Antebrazo' + l], .115, .115), (pos['Antebrazo' + l], pos['Mano' + l], .125, .100), (pos['Mano' + l], pos['Dedos' + l], .080, .070)]
        for A_, B_, ra, rb in B:
            ra, rb = ra*GRUESO, rb*GRUESO
            d = B_ - A_; dp = d - at*(d @ at); Y_ = X - A_; Y_ = Y_ - np.outer(Y_ @ at, at); t = np.clip((Y_ @ dp)/max(1e-9, dp @ dp), 0, 1); r = ra + (rb - ra)*t; l = np.linalg.norm(Y_ - t[:, None]*dp, axis=1); q = l < r
            if q.any(): falta = (A_ @ at + t*(d @ at) + np.sqrt(np.maximum(0, r*r - l*l)) - X @ at)*np.array([suave(max(0.0, (1 - a/b)/.30)) for a, b in zip(l, r)]); em = np.maximum(em, np.where(q, np.clip(falta, 0, .42), 0))
        if em.max() < .004: return
        q = em.reshape(F, C_).copy()
        for f in range(1, F): q[f] = np.maximum(q[f], .85*q[f - 1])
        z = np.zeros((F, 1)); q = np.maximum(q, .5*np.maximum(np.hstack([z, q[:, :-1]]), np.hstack([q[:, 1:], z])))
        for n, x, k in zip(s.sueltas, X, q.reshape(-1)): x = x + at*k; o[n] = {**o[n], 't': T.T @ (x - t0) - (P[n] - P['Torso'])}; pos[n] = x
class Manga(Tela):
    """La boca de la manga cuelga de un aro que va por el antebrazo: arriba descansa sobre el brazo y lo que sobra cuelga por debajo, para donde quede el suelo."""
    def __init__(s, e, R, l): super().__init__(e, R, 'Manga' + l, 'AroManga' + l, lambda K: Aro(K['plano'], **R.MANGA_P)); s.l = l; s.sueltas = ['AroManga' + l] + s.sueltas; s.d0 = uni(e.P['Mano' + l] - e.P['Antebrazo' + l]); s.lon = s.K['s'] + .01; q = s.K['c0'] - s.K['eje']; s.cae = uni(q) if np.linalg.norm(q) > .015 else uni(V(0, -1, 0) + s.d0*s.d0[1])
    def paso(s, p, o, W, pos, dt, vi):
        l, n, g = s.l, 'AroManga' + s.l, s.K; P = s.e.P; Wa = W['Antebrazo' + l]; d = Wa @ s.d0; gp = V(0, -1, 0); gp = gp - d*(gp @ d); u = Wa @ s.cae; fi = math.atan2(float(cruz(u, gp) @ d), float(u @ gp)); R_ = eje_giro(d, max(-1.5, min(1.5, fi))*min(1.0, float(np.linalg.norm(gp))*1.4)) @ Wa; x = pos['Antebrazo' + l] + d*s.lon + gp*max(0.0, g['radio'] - .105*GRUESO); o[n] = dict(r=Wa.T @ R_, t=Wa.T @ (x - pos['Antebrazo' + l]) - (P[n] - P['Antebrazo' + l])); W[n], pos[n] = R_, x
        X, ag = s.simula(W, pos, dt, vi*.7, s.choques, s.X0, .60, me=s.me*float(.35 + .65*abs(d[1]))); _tope(X, ag, d, 98, s.p.v.reshape(s.p.F, s.p.C, 3)); s.escribe(o, W, pos)                                       # con el brazo parado conserva su forma; estirado al costado, la que manda es la caída
    def choques(s, W, pos):
        l, P = s.l, s.e.P; q = lambda k, *z: pos[k] + W[k] @ (lugar(k, *z) - P[k]); L = bulto(P, W, pos, [], .050)
        for sg in (1, -1): _cap(L, q('Torso', sg*.060, .960, .000), q('Torso', sg*.075, 1.290, .004), .175*1.28, .190*1.28)
        _cap(L, pos['Antebrazo' + l], pos['Mano' + l], .095*GRUESO, .080*GRUESO); _cap(L, pos['Mano' + l], pos['Dedos' + l], .080*GRUESO, .070*GRUESO)
        return vara(s.e, W, pos, L, .072) if l == 'I' else L


# ------------------------------------------------------------------------------ las manos resbalan por fuera de la cabeza
class Cabezota:
    """La cabeza como la sienten las manos y el arma: cráneo, hocico, mentón y, si lleva, el ala del sombrero."""
    DE = [(A.h_(0, .012, -.030), V(.350, .295, .340)), (A.h_(0, -.095, .235), V(.152, .096, .187)), (A.h_(0, -.200, .190), V(.132, .061, .182))]
    def __init__(s): k = G.NUEVO['mapa']['Cabeza'][2][0, 0]; s.E_ = [(lugar('Cabeza', *c), r*k) for c, r in s.DE]
    def mira(s, P):
        D, g = np.full(len(P), 9.0), np.zeros((len(P), 3))
        for c, r in s.E_: q = np.asarray(P) - c; k0 = np.linalg.norm(q/r, axis=1); n = q/(r*r); k1 = np.maximum(1e-9, np.linalg.norm(n, axis=1)); d = k0*(k0 - 1)/k1; m = d < D; D[m] = d[m]; g[m] = (n/k1[:, None])[m]
        return D, g
class Cuerpo(_Cuerpo):
    AIRE, PALO = .012, .056
    def prepara(s):
        s.cam = Cabezota(); s.pm = {}; es = s.m.piezas['Cabeza']['pivote'][1]/s.P['Cabeza'][1]
        for l in 'DI':
            for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar'): V_ = np.concatenate([c[0] for c in s.m.piezas[n + l]['caras']])/es - s.P[n + l]; V_ = np.unique(V_.round(2), axis=0); s.pm[n + l] = V_[::max(1, len(V_)//(26 if n != 'Mano' else 16))]
        a, f = s.ma['I']['a'], s.frente; vara = [a*u for u in np.linspace(-.90, .95, 24)]; arco_ = np.array([a*z*u + f*x for z in (1, -1) for u, x in G.PALA[2:]])*G.NUEVO['arco']
        ca = np.array(vara + [a*(.95 + .10*math.sin(t)) + f*(.13 - .14*math.cos(t)) for t in np.linspace(0, math.pi, 6)]); ba = np.array(vara + [a*(.78 - .19*math.cos(t)) + f*.19*math.sin(t) for t in np.linspace(0, TAU, 9)[:-1]])          # el gancho del cayado, el aro del bastón
        s.pp = dict(clerigo=(('Mandoble', ca, s.PALO),), mago=(('Mandoble', ba, s.PALO),), arquero=(('Arco', arco_, .040),), todos=(('Mandoble', ca, s.PALO), ('Mandoble', ba[24:], s.PALO), ('Arco', arco_, .040)))
    def resolver(s, p):
        """Las manos, corridas lo que ensanchó el cuerpo; si las dos llevan el arma, van juntas, para que no se suelte."""
        p = {k: np.array(x, float) if k in ('manoD', 'manoI', 'espL') else x for k, x in p.items()}; d = {}
        for l in 'DI': q = p['mano' + l]; w = q[10:13]; d[l] = ancho(q[:3])*float((w[0] + w[2])/max(1e-6, w.sum()))
        d['D'] = mz(d['D'], d['I'], suave(min(1.0, max(0.0, float(p['dosm'][0]))))); p['manoD'][:3] += d['D']; p['manoI'][:3] += d['I']
        if p['espL'][0] > .001 and float(p['mundo'][0]) < .5: p['espL'][1:4] += ancho(p['espL'][1:4])
        for l in 'DI': q = float(np.ravel(p['parpado' + l])[0]); p['parpado' + l] = np.array([q - .16*(1 - q)]); p['ceno' + l] = np.array([(float(np.ravel(p['ceno' + l])[0]) + 13)*.8])                 # los párpados se escribieron para los ojos de antes, que en reposo iban a medio cerrar
        return _Cuerpo.resolver(s, p)
    # el cuerpo como lo siente el arma: (hueso, centro, radios) y las cápsulas de brazos, piernas y falda
    TRONCO = (('Pecho', V(0, 1.24, -.02), V(.345, .225, .285)), ('Torso', V(0, .98, .0), V(.315, .250, .275)), ('Cadera', V(0, .800, -.02), V(.320, .160, .265)))
    def solidos(s, W, pos):
        """[(centro, giro, radios) o (a, b, ra, rb)] del cuerpo en esa pose, con la falda de quien la lleva."""
        P = s.P; E = [(pos[n] + W[n] @ (c - P[n]), W[n], r) for n, c, r in s.TRONCO]; C_ = [(pos['BrazoI'], pos['AntebrazoI'], .115, .095)]
        for l in 'DI': C_ += [(pos['Muslo' + l], pos['Canilla' + l], .185, .160), (pos['Canilla' + l], pos['Pie' + l], .150, .130), (pos['Pie' + l] + W['Pie' + l] @ V(0, -.09, .02), pos['Pie' + l] + W['Pie' + l] @ V(0, -.10, .19), .105, .095)]
        if s.clase != 'arquero': a = pos['Cadera'] + W['Cadera'] @ V(0, .06, 0); b = (pos['PieD'] + pos['PieI'])*.5; b = b*V(1, 0, 1) + V(0, max(.26, float(a[1]) - .62), 0); C_.append((a, b, .345, .435))
        return E, C_
    def bajo(s, W, pos):
        """Lo más bajo del arma de su clase."""
        if not hasattr(s, 'cam'): s.prepara()
        return min(float((pos['Mandoble'] + q @ W['Mandoble'].T)[:, 1].min()) - a*.5 for n, q, a in s.pp[s.clase])
    def despeja(s, p):
        """Si el arma que lleva en la mano entra en el cuerpo, la gira lo justo alrededor del puño (y si no alcanza, la corre) hasta que quede por fuera. Trabaja sobre la postura, antes de que la otra mano la siga."""
        libre = (1 - min(1.0, float(p['espL'][0])*4))*(1 - suave(float(p['dosm'][0])) if s.clase == 'arquero' else 1.0)
        if libre < .02: return p
        if not hasattr(s, 'cam'): s.prepara()
        me = dict(s._mem); o, W, pos = s.resolver(p); s._mem = me; g0 = pos['ManoI'] + W['ManoI'] @ s.agarre['I']; Q, ra = [], []
        for n, q, a in s.pp[s.clase]:
            x = pos[n] + q @ W[n].T; k = np.linalg.norm(x - g0, axis=1) > .19; Q.append(x[k]); ra.append(np.full(int(k.sum()), a*.80))
        Q, ra = np.concatenate(Q), np.concatenate(ra); E, C_ = s.solidos(W, pos); w, v = np.zeros(3), np.zeros(3); toca = False
        for _ in range(14):
            peor = 0.0; X = Q + np.cross(w, Q - g0) + v
            for so in E + C_:
                if len(so) == 3: c, R_, r = so; z = (X - c) @ R_; k0 = np.linalg.norm(z/r, axis=1); g_ = z/(r*r); k1 = np.maximum(1e-9, np.linalg.norm(g_, axis=1)); d = k0*(k0 - 1)/k1 - ra; i = int(d.argmin()); n_ = R_ @ (g_[i]/k1[i])
                else:
                    a, b, r0, r1 = so; u = b - a; L2 = max(1e-9, float(u @ u)); t = np.clip((X - a) @ u/L2, 0, 1); z = X - a - np.outer(t, u); l = np.linalg.norm(z, axis=1); d = l - (r0 + (r1 - r0)*t) - ra; i = int(d.argmin()); n_ = z[i]/max(1e-6, float(l[i]))
                h = -float(d[i])
                if h <= 0: continue
                peor = max(peor, h); toca = True; r_ = X[i] - g0; j = np.cross(r_, n_); la = .85*h/(4.0*float(j @ j) + .22); w += 4.0*la*j; v += .22*la*n_
            i = int(X[:, 1].argmin()); h = -.012 - float(X[i, 1]) + ra[i]*.6
            if h > 0: peor = max(peor, h); toca = True; j = np.cross(X[i] - g0, V(0, 1, 0)); la = .85*h/(4.0*float(j @ j) + .22); w += 4.0*la*j; v += .22*la*V(0, 1, 0)
            if peor < .004: break
        if not toca: return p
        an = float(np.linalg.norm(w)); w = w*min(1.0, .80/max(1e-9, an))*libre; v = v*min(1.0, .16/max(1e-9, float(np.linalg.norm(v))))*libre; D = eje_giro(uni(w), float(np.linalg.norm(w))) if np.linalg.norm(w) > 1e-6 else I3; p = {k: x.copy() for k, x in p.items()}; q = p['manoI']; RM = W['ManoI']; B0 = M_(q[3:6], cruz(uni(q[6:9]), uni(q[3:6]))); R_ = RM @ s.ma['I']['M'] @ B0.T; N0 = R_.T @ D @ R_
        q[3:6], q[6:9] = N0 @ uni(q[3:6]), N0 @ uni(q[6:9]); ho = q[10:13]; A_ = sum(k*G_ for k, G_ in zip(ho, (W['Torso'], W['Cabeza'], W[s.raiz])))/max(1e-6, ho.sum()); q[:3] += np.linalg.solve(A_, (RM - D @ RM) @ s.agarre['I'] + v); return p
    def empuje(s, p, W, pos, l):
        """Cuánto hay que correr esa mano (en el mundo) para que ni ella ni lo que lleva entren en la cara."""
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]
        if l == 'I' and float(p['espL'][0]) < .5:
            for n, q, a in s.pp[s.clase]: X.append(pos[n] + q @ W[n].T); r.append(np.full(len(q), a))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u

def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = G.NUEVO['planta']; Q, a, f, n = R._ejes_arma(); es = m.piezas['Cabeza']['pivote'][1]/1.530
    e = Cuerpo(m, R.NOMBRE, A.EJES_MANO, A.EJE_OJO, eje_arma=a, arma=None, centro=(0, .95, 0), planta=(0, bo[1], bo[2]), parpado=OJ.cierra(), extras=extras(R), rodillas=.18, lado='I', codos=15.0)
    e.frente = f; e.agarre = {'I': Q - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R; e.tic, e.largo = 0.0, 6.0; d, nn, _ = A.EJES_MANO['D']; e.pellizco = (d*.140 + nn*.052)*G.NUEVO['mano']/.8; e.arco = Cuerda(e.P); e.clase = 'todos'
    def vueltas(rit, sim): n_ = round(e.largo*rit/sim); return sim*n_*e.tic/e.largo                                       # grados girados: en cada animación da vueltas justas, así empalma
    e.vueltas = vueltas; return e

def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar: muslos, canillas, pies y caderas, ya con el gordo de la cola sumado."""
    Q = []; g = .116; fa = .06 if 'Falda8_0' in P else 0.0
    for l in 'DI':
        B, C, D = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]
        for a, b, r in ((B, C, .125*GRUESO + fa), (C, D, .110*GRUESO + fa*1.4), (D, D + W['Pie' + l] @ V(0, -.10, .15), .125)): u = b - a; L = float(np.linalg.norm(u)); u = u/max(L, 1e-6); S, N = marco(u); Q.append(((a + b)/2, np.stack([S, u, N], 1), np.array([r + g, L/2 + r*.75 + g, r + g])))
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.12, 0) - P['Torso']), W['Torso'], np.array([.39 + g, .34 + g, .32 + g]))); return Q
def inercia(m, e, R, clase='todos'):
    """Lo que se mueve solo en las animaciones de esa clase."""
    P = e.P; pu = lambda n: m.puntas[n] if hasattr(m, 'puntas') and n in m.puntas else punta(m, P, n); N1, N2 = [], []; C, M, A_ = (clase in (c, 'todos') for c in ('clerigo', 'mago', 'arquero'))
    for k in range(8): N1.append((f'Gola{k}', pu(f'Gola{k}'), 6.0 + .5*((k*3) % 5)/4, .30, 20, .9, .05, .02)); N1.append((f'Gorja{k}', pu(f'Gorja{k}'), 5.4 + .5*((k*2) % 5)/4, .28, 24, 1.0, .05, .02))
    for c in range(5): N1.append((f'NucaA{c}', pu(f'NucaA{c}'), 4.8 + .4*((c*2) % 5)/4, .26, 32, 1.1, .08, .02)); N1.append((f'NucaB{c}', pu(f'NucaB{c}'), 4.3 + .4*((c*3) % 5)/4, .26, 32, 1.1, .08, .02))
    for l, h in (('D', 0), ('I', .3)): N1 += [('Patilla' + l, pu('Patilla' + l), 5.0 + h, .28, 28, 1.0, .06, .02), ('PatillaB' + l, pu('PatillaB' + l), 5.4 + h, .30, 24, .9, .06, .02), ('Oreja' + l, pu('Oreja' + l), 8.2 + h, .34, 20, .30, .01, .02)]
    N1.append(('Copete', pu('Copete'), 6.2, .28, 22, .8, .04, .02))
    for si, L in ((True, (('Frasco0', 3.0, .24, 40, .3, .5),)), (C or M, (('Frasco1', 3.3, .24, 40, .3, .5), ('Frasco2', 3.1, .24, 40, .3, .5), ('Vendas', 2.8, .30, 34, .3, .4))), (A_, (('Frasco1A', 3.3, .24, 40, .3, .5), ('SenueloA', 2.7, .24, 44, .6, .5)))):
        if si: N1 += [(n, pu(n), hz, ze, lim, aire, peso, .03) for n, hz, ze, lim, aire, peso in L]
    if C:
        N1 += [('Aureola', V(0, .42, 0), 3.0, .20, 8, .10, .0, .02), ('PlumaB', pu('PlumaB'), 4.2, .22, 26, 1.0, .06, .02), ('Cordon', V(0, -.15, .02), 0, 1.5, 80, .8, 1.0, .02), ('Lucero', V(0, -float(np.linalg.norm(pu('Lucero'))), 0), 0, 1.5, 110, .4, 1.0, .03), ('Campana', V(0, -.13, .01), 0, 1.6, 100, .5, 1.0, .03)]
        N2 += [(f'Vela{i}', V(0, .11, 0), 3.4 + .2*(i % 3), .30, 46, 1.5, .0, .02) for i in range(6)]
    if M: N1.append(('PlumaG', pu('PlumaG'), 3.6, .22, 24, 1.2, .05, .02))
    if A_: N1 += [('PlumasC', pu('PlumasC'), 4.4, .22, 22, 1.0, .05, .02), ('Hombro', V(-.16, -.10, 0), 5.0, .30, 12, .4, .05, .02)]
    tc = [1.16*q for q in (.12, .15, .18, .20, .21, .22, .22, .21, .19)]; C_ = [Cadena(e, [f'Cola{i}' for i in range(R.N_COLA)], R.JUNTAS[-1], hz=(4.6, 2.7), amortigua=.44, aire=.6, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_cola(P, W, pos), suelo=tc)]
    if M: k = R.CADENAS['Gorro']; C_ += [Cadena(e, k['h'], k['punta'], hz=(4.2, 2.6), amortigua=.26, aire=1.2, peso=.12, tope=.55, base=.70), Cadena(e, ['Colgante'], P['Colgante'] + V(0, -.13, 0), hz=(0, 0), aire=.8, peso=1.0, base=2.4)]
    if A_: k = R.CADENAS['Punta']; C_ += [Cadena(e, k['h'], k['punta'], hz=(4.0, 2.4), amortigua=.26, aire=1.2, peso=.25, tope=.55, base=.70, choca=lambda W, pos: espalda(P, W, pos)), Cadena(e, ['Cascabel'], P['Cascabel'] + V(0, -.05, 0), hz=(0, 0), aire=.6, peso=1.0, base=2.4)]
    return Inercia(e, [N1, N2], C_, [Falda(e, R)] + ([Manto(e, R, 'Manto')] if C else []) + ([Manto(e, R, 'Capa')] if M or A_ else []) + ([Manga(e, R, l) for l in 'DI'] if C or M else []))
def espalda(P, W, pos): T = W['Torso']; return [(pos['Torso'] + T @ (V(0, 1.22, -.04) - P['Torso']), T, V(.47, .30, .43)), (pos['Torso'] + T @ (lugar('Torso', -.20, 1.34, -.30) - P['Torso']), T, V(.18, .19, .17))]
