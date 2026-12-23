"""Lo que hace Zarpamiel: 33 animaciones. Las 23 de vida se llaman igual que las de Bastionte y Cromante, para que el juego maneje a todas las mascotas de
la misma manera; las otras 10 son suyas: los dos arañazos del ataque básico, zarpazos, salto_zarpa (se le cuelga al enemigo), molinete, excavada, provoca, furia, siesta y miel.

Cómo actúa: camina con los hombros, como dueño de casa. No conoce el miedo: en «miedo» la que tiembla es Bufanda. Ella siempre reacciona un poco después
que él, y casi nunca está de acuerdo. Todo lo que cuelga llega tarde (el copete, el cuello de Bufanda, el jarro, la punta de la venda).

Uso: python3 herramientas/zarpamiel_clips.py [salida.glb [clip,clip]]     (por defecto juego3d/mascotas/zarpamiel/Zarpamiel.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from gestos import *
import zarpamiel as C
from zarpamiel import TAU, X, Y, Z

FPS = 30; REP = {h: np.array(p, float) for h, (p, _) in C.H.items()}; s_ = math.sin
DURA = dict(idle=4.0, vigilancia=3.2, caminar=.80, correr=.46, sprint=.38, salto=1.1, recibir_golpe=.7, ko=1.9, levantarse=1.8, aturdido=1.6, recuperar_aturdimiento=1.0, olfatear=1.6, recoger=1.1, victoria=2.4, alegria=2.0,
            enojo=2.0, miedo=2.6, tristeza=2.4, curiosidad=2.0, sorpresa=1.3, dormir=3.2, despertar=1.8, afecto=2.2, zarpazos=1.3, salto_zarpa=2.5, molinete=1.6, excavada=2.4, provoca=2.2, furia=3.8, siesta=3.6, miel=4.4,
            aranazo_1=.64, aranazo_2=.64)          # el ataque básico: un arañazo corto, una mano y después la otra
BUCLES = {'idle', 'caminar', 'correr', 'sprint', 'aturdido', 'dormir'}
BR, BL, MR, ML = 'Brazo_R', 'Brazo_L', 'Muslo_R', 'Muslo_L'

def nada(): return dict(tor=[0, 0, 0], gir=[0, 0, 0], cad=[0, 0, 0], pec=[0, 0, 0], cue=[0, 0, 0], cab=[0, 0, 0], ojo=[0, 0], bizco=0.0, par=[.92, 1.0], parL=None, ladeo=.10, ceja=[0.0, 0.0], cejaL=None, boca=0.0, len=0.0, lam=0.0, nar=0.0, ore=[0.0, 0.0], mej=0.0, inf=0.0, cop=0.0,
                        alza=0.0, lado=0.0, onda=0.0, fase=0.0, pies={}, aire={}, man=[0.0]*4, gar=0.0, rueda=0.0, raiz=None, cuelgan=0.0,
                        bu=[0, 0, 0], bca=[0, 0, 0], bpar=0.0, bbo=0.0, ble=0.0, bcap=0.0, balt=0.0, jar=None, suel=1.0)
"""tor: corre el cuerpo · gir/cad/pec/cue/cab: grados (cabecea, gira, ladea) · ojo: (a su derecha, arriba) grados · par: (arriba, abajo) 1 abierto · ladeo: párpado enojado ·
ceja: (sube, enojo) · boca: grados · len: lengua asomada, lam: se relame (de -1 a 1 cruza el hocico) · nar: olfatea · ore: orejas adelante (+) o atrás (-) · mej: cachetes llenos · inf: respira ·
cop: copete parado · alza: cuánto baja la cola (menos de 0, parada como bandera) · lado, onda: la cola · pies: corrimiento de cada pie · aire: manos en el aire (cuánto, lugar desde el hombro, giro) · man: dedos abiertos · gar: garras afuera ·
raiz: (giro, lugar) de todo el cuerpo (vueltas y volteretas) · cuelgan: patas sueltas en el aire ·
Bufanda: bu: grados del cuello, bca: de la cabeza, bpar: ojos (1 bien abiertos, -1 cerrados), bbo: boca, ble: lengua, bcap: capucha, balt: se estira hacia arriba · jar: (cuánto, lugar) del jarro cuando alguien lo toma"""
PASO = dict(Brazo=(.082, .125, .060), Muslo=(.074, .108, .055))
def pisa(k_, q):          # la zarpa gira sobre los dedos (q > 0) o sobre el talón (q < 0): cuánto se corre la muñeca
    h, d, a = PASO[k_]; return (h*(math.cos(q) - 1) + d*math.sin(q), h*math.sin(q) + d*(1 - math.cos(q))) if q > 0 else (h*(math.cos(q) - 1) - a*math.sin(q), h*math.sin(q) + a*(math.cos(q) - 1))
def trote(v, t, T, apoya, zan, alto, fases):
    for h, f in fases.items():
        z, y, p, ap = paso(t/T + f, apoya, zan, alto); dy, dz = pisa(h.split('_')[0], math.radians(p)); v['pies'][h] = (0, y + dy, z + dz, p); v['man'][(BR, BL, MR, ML).index(h)] = .3*(1 - ap)
def parado(v, a, g=58, extra=0.0):          # en dos patas: a de 0 a 1
    v['tor'] = [v['tor'][0], v['tor'][1] + (.150 + extra)*a, v['tor'][2] - .135*a]; v['gir'] = [v['gir'][0] - g*a, v['gir'][1], v['gir'][2]]; v['cue'] = [v['cue'][0] + .36*g*a, v['cue'][1], v['cue'][2]]; v['cab'] = [v['cab'][0] + .50*g*a, v['cab'][1], v['cab'][2]]
def guardia(v, a, t=0.0):          # las manos arriba, como para pelear
    for h, q in ((BR, 1), (BL, -1)): v['aire'][h] = (a, (.10, .02 + .010*s_(t*9 + q), .235), (-62, -8*q, 0))
def camino(t, *K):          # una mano que pasa por lugares: (segundo, (x, y, z), (giro))
    return tuple(curva([(k[0], np.array(k[1], float)) for k in K], t)), tuple(curva([(k[0], np.array(k[2], float)) for k in K], t))

def vida(c, t, T):
    v = nada(); w = TAU/T; g = guino; P = pul; s = s_; mi = lambda *K: list(tiron(t, *K))
    v['bu'] = [2*s(TAU*t/T), 3*s(TAU*t/T + 1), 2*s(TAU*t/T + 2)]
    if c == 'idle':          # respira hondo, se truena el cuello, mueve los dedos; Bufanda mira para otro lado
        r = .5 - .5*math.cos(2*w*t); n = P(t, 1.55, 1.85, 2.05, 2.35); n2 = P(t, 2.15, 2.40, 2.55, 2.85); v.update(inf=r, tor=[.008*s(w*t), .006*(r - .5), 0], pec=[-1.2*r, 0, 1.4*s(w*t)], cad=[0, 1.5*s(w*t + .6), 0], cab=[1.5*s(w*t + .5) + 3*n + 3*n2, k(t, (0, 0), (.6, 6), (1.4, 5), (1.9, -3), (2.5, 3), (3.3, -8), (4, 0)), 15*n - 15*n2 + 1.2*s(w*t + 2)])
        v['ojo'] = mi((0, (0, 0)), (.55, (16, 2)), (1.35, (4, 0)), (2.95, (-18, 3)), (3.70, (0, 0))); v['par'] = [.90 - g(t, 1.25) - .30*(n + n2), 1.0 - .25*(n + n2)]; v['ceja'] = [.12*s(w*t), 0]; v['nar'] = .7*P(t, .70, .75, 1.0, 1.1)*s(t*34); v['ore'] = [9*g(t, .95, .05, .02, .14), 11*g(t, 3.15, .05, .02, .14)]
        v.update(lado=10*s(w*t + 1), onda=2.5, fase=2*w*t, alza=2*s(w*t)); v['man'][0] = .55*(g(t, 2.98, .05, .02, .08) + g(t, 3.14, .05, .02, .08)); v['man'][1] = .55*(g(t, 3.06, .05, .02, .08) + g(t, 3.22, .05, .02, .08))
        v['bu'] = [3*s(w*t + .6), 7*s(w*t + 2.0), 3*s(w*t)]; v['bca'] = [3*s(w*t + 1.5), k(t, (0, 0), (.9, 4), (1.6, 22), (2.4, 24), (3.0, -14), (3.6, -10), (4, 0)), k(t, (0, 0), (1.7, -8), (2.3, -8), (2.9, 0), (4, 0))]; v['bpar'] = -1.0*g(t, 2.62, .06, .05, .10) - .20*P(t, 1.7, 1.85, 2.3, 2.5); v['ble'] = P(t, .30, .36, .52, .58)*(.7 + .3*s(t*50)) + P(t, 3.20, 3.26, 3.42, 3.48)*(.7 + .3*s(t*50))
    elif c == 'vigilancia':          # se para en dos patas a ver quién quiere pelear
        a = P(t, .10, .42, 2.60, 3.05); parado(v, a, 54); lo = k(t, (0, 0), (.55, -26), (1.15, -22), (1.55, 28), (2.2, 24), (2.6, 0), (3.2, 0)); v['cab'][1] += lo; v['pec'] = [0, .3*lo, 0]; v['ojo'] = mi((0, (0, 0)), (.40, (-16, 2)), (1.35, (18, 0)), (2.38, (0, 0))); v['par'] = [.92 - .14*a - g(t, 1.38), 1 - .25*a]; v['ladeo'] = .10 + .10*a; v['ceja'] = [-.1*a, .45*a]; v['ore'] = [16*a, 16*a]; v['cop'] = .35*a; v['inf'] = .5*a + .3*a*s(t*5); v.update(alza=-10*a, lado=6*s(t*4)*a); v['nar'] = .8*P(t, .8, .9, 1.1, 1.2)*s(t*36)
        for h, q in ((BR, 1), (BL, -1)): v['aire'][h] = (a, (.075, -.215, .185), (18, -20*q, 0)); v['man'][0 if q > 0 else 1] = .25*a
        v['bu'] = [-6*a, -.5*lo, 0]; v['bca'] = [4*a, -1.4*lo*P(t, .5, .8, 2.3, 2.6), 0]; v['bpar'] = .5*a; v['bcap'] = .45*a; v['balt'] = .4*a; v['ble'] = P(t, 1.75, 1.8, 2.0, 2.06)*(.7 + .3*s(t*50))
    elif c == 'caminar':          # con los hombros, como dueño de casa
        me = s(2*w*t - .5); trote(v, t, T, .60, .36, .062, {BR: 0, ML: .06, BL: .5, MR: .56}); v.update(tor=[.022*s(w*t + 1.2), .012*s(2*w*t + .4) - .006, .010*me], gir=[1.5*s(2*w*t), 0, 4.5*s(w*t + 1.0)], pec=[2, 9*s(w*t), -5*s(w*t + 1.0)], cad=[0, -9*s(w*t), 4*s(w*t + 1.0)], cue=[2, -5*s(w*t), 0], cab=[-3 + 3*s(2*w*t + .9), -4*s(w*t), -4*s(w*t + 1)], inf=.5 + .3*s(2*w*t), ore=[5*s(2*w*t), 5*s(2*w*t + .6)], lado=16*s(w*t + .8), alza=4 + 3*s(2*w*t), onda=4.0, fase=w*t, par=[.80, .92], ladeo=.13)
        v['bu'] = [4*s(2*w*t + 1.6), 6*s(w*t + 2.2), 5*s(w*t + 2)]; v['bca'] = [3*s(2*w*t + 2), 6*s(w*t), 0]
    elif c == 'correr':
        trote(v, t, T, .40, .46, .090, {BR: 0, ML: .05, BL: .5, MR: .55}); v.update(tor=[0, .012 + .028*s(2*w*t + .5), .02], gir=[4 + 2*s(2*w*t + 1.5), 0, 4.5*s(w*t)], pec=[0, 12*s(w*t), 0], cad=[0, -12*s(w*t), 0], cue=[-3, -6*s(w*t), 0], cab=[-3 + 3*s(2*w*t + 2.2), -5*s(w*t), 0], boca=9 + 4*s(2*w*t), len=.5, ore=[-16 + 6*s(2*w*t), -16 + 6*s(2*w*t + .7)], alza=-20 + 6*s(2*w*t + 1), lado=10*s(w*t + .9), onda=6.0, fase=2*w*t, inf=.5 + .5*s(2*w*t), par=[.86, .90], ceja=[.05, .3], cop=-.25)
        v['bu'] = [-20 + 7*s(2*w*t + 1.6), 5*s(w*t + 2.2), 4*s(w*t + 2)]; v['bca'] = [16 + 4*s(2*w*t + 2), 0, 0]; v['bpar'] = .45
    elif c == 'sprint':          # a lo bruto: galopa con la boca abierta, y a Bufanda se la lleva el viento
        trote(v, t, T, .30, .54, .12, {BR: .06, BL: 0, MR: .54, ML: .48}); f = s(w*t + .8); v.update(tor=[0, .005 + .044*s(w*t + 2.4), .02], gir=[3 + 8*s(w*t + 1.1), 0, 0], pec=[-10*f, 0, 0], cad=[13*f, 0, 0], cue=[-4 + 5*f, 0, 0], cab=[-5 - 5*s(w*t + 1.1), 0, 0], boca=17 + 5*f, len=.9, ore=[-26 + 5*f, -26 + 5*f], alza=-34 + 8*f, onda=7.0, fase=w*t, inf=.5 + .5*f, par=[.80, .80], ladeo=.20, ceja=[-.1, .7], cop=-.5, gar=.35)
        v['bu'] = [-42 + 8*s(w*t + 2), 4*s(2*w*t), 6*s(w*t + 1)]; v['bca'] = [30 + 6*s(w*t + 3), 0, 4*s(2*w*t)]; v['bpar'] = 1.0; v['bbo'] = 12 + 5*s(w*t); v['ble'] = .8
    elif c == 'salto':
        ag = P(t, .02, .20, .24, .32); ai = P(t, .27, .38, .60, .76); at = P(t, .72, .80, .84, 1.05); y = max(0, 1 - ((t - .52)/.245)**2)*.52 if .275 < t < .765 else 0; v.update(tor=[0, y - .075*ag - .070*at, -.03*ag + .02*at], gir=[k(t, (0, 0), (.20, 7), (.36, -24), (.55, -4), (.74, 16), (.84, 5), (1.1, 0)), 0, 0], cue=[-6*ai + 5*at, 0, 0], cab=[-6*ag - 4*ai + 8*at, 0, 0], boca=16*ai, len=.4*ai, ore=[18*ai - 20*at, 18*ai - 20*at], alza=-24*ai + 10*ag, inf=.7*ag, par=[.92 + .10*ai - .65*at, 1 - .3*at], ceja=[.4*ai, .2*ag], cop=.5*ai - .4*at, gar=.4*ai)
        if y > 0: a = max(0, min(1, y/.25)); [v['pies'].__setitem__(h, (0, y*.88 + .02*a, (.12 if h in (BR, BL) else -.12)*a, (24 if h in (BR, BL) else -12)*a)) for h in (BR, BL, MR, ML)]; v['man'] = [.7*a]*4
        v['bu'] = [14*ag - 26*ai + 26*at, 0, 0]; v['bca'] = [-8*ag + 14*ai - 16*at, 0, 0]; v['bpar'] = .9*ai - 1.0*at; v['bcap'] = .7*ai
    elif c == 'recibir_golpe':          # le pegan... y se da vuelta a mirar, ofendido
        a = P(t, .02, .08, .16, .46); m = P(t, .22, .34, .52, .66); v.update(tor=[0, -.012*a, -.050*a], gir=[-7*a, 5*golpe(t, .05, 24, 9), 5*golpe(t, .05, 26, 9)], cue=[-9*a, 0, 0], cab=[-9*a + 5*m, 13*golpe(t, .07, 24, 8), 11*golpe(t, .07, 24, 8) + 3*m], boca=11*a + 3*m, par=[.92 - .85*P(t, .03, .07, .12, .22) - .22*m, 1 - .5*a - .3*m], ladeo=.10 + .28*m, ceja=[-.1*a - .2*m, .3*a + 1.0*m], ore=[-22*a, 20*a], cop=.6*a + .9*m, alza=-12*a, lado=16*golpe(t, .08, 20, 5), inf=.8*m)
        v['pies'][BR] = (0, .05*P(t, .05, .12, .20, .30), -.04*a, 0); v['bu'] = [-20*a + 8*m, 14*golpe(t, .10, 22, 6), 0]; v['bca'] = [10*a, 0, 10*golpe(t, .12, 22, 6)]; v['bpar'] = 1.0*a - .2*m; v['bbo'] = 16*a
    elif c in ('ko', 'levantarse'):          # se va de espaldas, con las cuatro patas para arriba
        if c == 'ko': u = suave((t - .55)/.42)**1.3; tam = P(t, .0, .10, .30, .60); gol = golpe(t, .98, 20, 7); no = P(t, .02, .10, .26, .46)
        else: u = 1 - suave((t - .52)/.46); tam = P(t, .98, 1.10, 1.20, 1.45); gol = golpe(t, 1.0, 22, 8); no = 0
        co = P(t, .30, .45, .52, .72) if c == 'levantarse' else 0; v.update(tor=[-.02*u + .02*tam*s(t*13), -.020*tam, 0], gir=[-5*no + 4*tam*s(t*11), 0, 6*tam*s(t*13)*(1 - u)], cue=[-6*no + 26*u, 0, 0], cab=[-10*no + 20*u + 5*gol, 6*tam*s(t*9), 12*u], boca=12*no + 14*u, len=.95*u, ore=[-24*u, -24*u], alza=38*u, lado=14*u, inf=.45*u*(.5 + .5*s(t*3.2)), cop=-.3*u, onda=2*u, fase=3*t)
        ce = suave((t - .55)/.35) if c == 'ko' else 1 - suave((t - .20)/.10); v['par'] = [.92 - .94*min(1, ce), 1 - 1.0*min(1, ce)]; v['ceja'] = [.3*no + .1*u, -.7*no - .5*u]; v['ladeo'] = .10*(1 - u); v['ojo'] = [14*tam*s(t*10), 14*no]
        Rr = rx(math.radians(-9*u)) @ rz(math.radians(-172*u)); y0 = .43; v['raiz'] = (Rr, V(0, y0, 0) - Rr @ V(0, y0, 0) + V(.10*u, (-.172 + .012*abs(gol))*u + .10*math.sin(math.pi*u), 0)); v['cuelgan'] = min(1, u*1.6)
        for h, x, y, z, rx_ in ((BR, .10, -.200 + .012*s(t*3), .13, 58), (BL, .11, -.190 - .012*s(t*3 + 1), .10, 64), (MR, .11, -.215, .07, 30), (ML, .10, -.205, .10, 24)): v['aire'][h] = (min(1, u*1.6), (x, y, z), (rx_, 0, 0))
        if c == 'levantarse': e = P(t, 1.10, 1.20, 1.42, 1.70); v['cab'][1] += 15*e*s(t*32); v['cab'][2] += 9*e*s(t*32 + 1); v['ore'] = [v['ore'][0] + 16*e*s(t*34), v['ore'][1] - 16*e*s(t*34)]; v['cop'] += .7*P(t, 1.4, 1.5, 1.6, 1.78); v['ceja'][1] += .6*P(t, 1.45, 1.55, 1.65, 1.78); v['tor'][1] -= .05*P(t, .96, 1.03, 1.08, 1.2)
        v['bu'] = [30*u, 0, 34*u]; v['bca'] = [-20*u, 26*u*s(t*2.2), 0]; v['bpar'] = .9*tam + .5*u; v['balt'] = .1*u
    elif c == 'aturdido':
        v.update(tor=[.030*s(w*t), -.012, .018*math.cos(w*t)], gir=[2*math.cos(w*t), 0, 5*s(w*t)], cue=[4, 0, 3*s(w*t + .5)], cab=[5 + 3*s(w*t + 1), 8*s(w*t + .4), 12*s(w*t + .8)], boca=8 + 2*s(2*w*t), len=.9, par=[.60, .80], parL=[.80, .95], ladeo=-.12, ceja=[.15 + .1*s(w*t), -.6], ore=[-14 + 9*s(w*t), -14 - 9*s(w*t)], lado=14*s(w*t + 1), onda=4.0, fase=w*t, inf=.5 + .5*s(2*w*t)); v['ojo'] = [16*math.cos(2*w*t), 12*s(2*w*t)]; v['bizco'] = 10
        v['bu'] = [8*s(2*w*t), 24*s(w*t + 2), 18*math.cos(w*t + 2)]; v['bca'] = [6, 20*s(w*t + 3), 14*s(w*t + 2)]; v['bpar'] = -.25; v['ble'] = 1.0
    elif c == 'recuperar_aturdimiento':          # una cachetada a sí mismo, y listo
        a = 1 - suave((t - .08)/.30); m = P(t, .16, .30, .36, .52); z = golpe(t, .33, 30, 8); e = P(t, .52, .60, .74, .90); v.update(tor=[.03*a*s(8*t), -.012*a, 0], cab=[5*a, 16*z + 10*e*s(t*40), 12*a - 10*z], boca=8*a, len=.9*(1 - suave(t/.2)), par=[.92 - .30*a - .9*P(t, .30, .34, .38, .46), 1 - .2*a], ladeo=.10 - .2*a, ceja=[.15*a, -.6*a + .7*P(t, .60, .70, .84, .97)], ore=[-14*a + 16*e*s(t*40), -14*a - 16*e*s(t*40)], cop=.8*P(t, .55, .65, .80, .97)); v['ojo'] = [14*a*math.cos(9*t), 10*a*s(9*t)]; v['bizco'] = 10*a
        v['aire'][BR] = (m, (.02, .16, .24), (-88, 70, 0)); v['bu'] = [0, 22*a*s(w*t*.8 + 2) - 16*z, 0]; v['bca'] = [6*a, -12*z, 0]; v['bpar'] = -.25*a + .8*P(t, .30, .36, .5, .7); v['ble'] = 1.0*a
    elif c == 'olfatear':
        a = P(t, .08, .30, 1.10, 1.45); sn = P(t, .30, .36, 1.02, 1.10); v.update(tor=[0, -.045*a, .040*a], gir=[7*a, 0, 0], cue=[14*a, 0, 0], cab=[6*a + 2.0*sn*s(t*26), k(t, (0, 0), (.4, -12), (.8, 14), (1.1, 4), (1.6, 0)), 5*a], nar=sn*s(t*38), ore=[12*a, 12*a], par=[.92 - .22*a, 1], ceja=[.25*a, 0], inf=.6*a + .3*sn*s(t*26), lado=8*s(t*7)*a, alza=5*a); v['ojo'] = [8*s(t*5)*a, -14*a]
        v['bu'] = [16*a, 8*a*s(t*4), 0]; v['bca'] = [14*a, 0, 0]; v['ble'] = sn*(.6 + .4*s(t*44)); v['pies'][BL] = (0, .05*P(t, .55, .66, .95, 1.10), .02, 26*P(t, .55, .66, .95, 1.10))
    elif c == 'recoger':          # lo agarra de un zarpazo y se lo guarda Bufanda
        a = P(t, .06, .26, .46, .74); m = P(t, .10, .26, .34, .56); v.update(tor=[0, -.040*a, .03*a], gir=[8*a, 0, -4*m], cue=[11*a, 0, 0], cab=[8*a, 8*m, 0], par=[.92 - .8*g(t, .66), 1], ojo=[8*a, -16*a], ceja=[.3*P(t, .5, .62, .9, 1.05), 0], ore=[8*a, 8*a], gar=.6*m, boca=4*P(t, .45, .55, .75, .9))
        p, r = camino(t, (0, (.10, -.27, .02), (0, 0, 0)), (.24, (.06, -.195, .27), (6, 0, 0)), (.40, (.08, -.05, .22), (-60, -20, 0)), (.60, (.14, .05, .12), (-80, -40, 0)), (.80, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (P(t, .06, .14, .60, .84), p, r); q = P(t, .36, .48, .58, .74); v['bu'] = [30*q, -16*q, 0]; v['bca'] = [18*q, -10*q, 0]; v['bbo'] = 20*P(t, .38, .46, .50, .58)
    elif c == 'victoria':          # un gancho al aire y muestra los músculos; Bufanda aplaude con la cara de siempre
        a = P(t, .10, .36, 1.95, 2.28); f = P(t, .24, .40, .62, .80); m = P(t, .82, 1.0, 1.84, 2.02); hop = max(0, 1 - ((t - .46)/.17)**2)*.20 if .29 < t < .63 else 0; v['tor'][1] = hop - .03*P(t, .60, .67, .70, .82); parado(v, a, 62); v['pec'] = [0, 14*f - 10*m*s(t*2.6), 0]; v['cab'] = [v['cab'][0] - 10*f - 4*m, v['cab'][1] - 6*f + 12*m*s(t*2.6 + .3), 6*m*s(t*5)]; v.update(boca=15*f + 9*m, par=[.92 - .10*f - .30*m, 1 - .95*max(f, m)], ceja=[.5*f + .2*m, .25*m], ladeo=.10, ore=[14*a, 14*a], cop=1.0*a, inf=1.0*m, gar=.5*a, alza=-10*a, lado=10*s(t*10)*a)
        for h in (MR, ML): v['pies'][h] = (0, hop, 0, 0)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.22, (.12, -.16, .12), (-30, 0, 0)), (.42, (.06, .32, .10), (-95, 0, 0)), (.66, (.06, .32, .10), (-95, 0, 0)), (.98, (.215, .10, .05), (-110, 0, -70)), (1.9, (.215, .10, .05), (-110, 0, -70)), (2.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (a, p, r)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.42, (.13, -.14, .10), (-40, 0, 0)), (.98, (.215, .10, .05), (-110, 0, 70)), (1.9, (.215, .10, .05), (-110, 0, 70)), (2.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BL] = (a, p, r); fl = m*.5*(1 + s(t*13)); v['man'] = [-.6*m + .8*f, -.6*m, 0, 0]
        for h in (BR, BL): u_, p_, r_ = v['aire'][h]; v['aire'][h] = (u_, (p_[0] - .015*fl, p_[1] + .02*fl, p_[2]), r_)
        v['bu'] = [-6*a, 10*s(t*5)*a, 0]; v['bca'] = [4*a + 6*m*abs(s(t*8)), 0, 10*s(t*5)*a]; v['bpar'] = .4*f - .2*m; v['bcap'] = .5*f; v['balt'] = .3*a
    elif c == 'alegria':          # zapatea
        a = P(t, .08, .26, 1.55, 1.88); q = 15.7; z = s(t*q); v.update(tor=[.022*a*z, .022*a*abs(math.cos(t*q)), 0], gir=[0, 0, 5*a*z], pec=[0, 10*a*z, 0], cad=[0, -14*a*z, 0], cue=[-4*a, 6*a*z, 0], cab=[-5*a, 0, 12*a*z], boca=14*a + 2*a*s(t*31), len=.4*a, par=[.92 - .16*a, 1 - 1.1*a], ladeo=.10 - .1*a, ceja=[.7*a, -.1*a], ore=[a*(8 + 14*s(t*q + 1)), a*(8 - 14*s(t*q + 1))], lado=26*a*s(t*q + 1.2), onda=6*a, fase=t*q, inf=.5*a, cop=.4*a)
        f = s(t*q); v['pies'][BR] = (0, .07*a*max(0, f), 0, 22*a*max(0, f)); v['pies'][BL] = (0, .07*a*max(0, -f), 0, 22*a*max(0, -f)); v['pies'][MR] = (0, .045*a*max(0, -f), 0, 0); v['pies'][ML] = (0, .045*a*max(0, f), 0, 0); v['man'] = [.5*a*max(0, f), .5*a*max(0, -f), 0, 0]
        v['bu'] = [6*a*s(t*q*2), 16*a*s(t*q + 2.0), 14*a*s(t*q + 2.0)]; v['bca'] = [0, 10*a*s(t*q), -12*a*s(t*q + 2.0)]; v['bpar'] = .3*a; v['ble'] = a*P(t, .5, .56, .8, .86)
    elif c == 'enojo':          # se eriza entero, golpea el suelo con las dos manos y brama
        a = P(t, .06, .30, 1.60, 1.92); b = P(t, .72, .82, 1.20, 1.36); z = s(t*9.5); m1, m2 = P(t, .26, .36, .38, .46), P(t, .46, .56, .58, .66); v.update(tor=[.020*a*z*(1 - b), -.030*a + .030*b, -.045*a + .070*b], gir=[-5*a + 11*b, 0, 3*a*z*(1 - b)], cue=[-8*a + 9*b, 0, 0], cab=[6*a - 8*b + 1.6*b*s(t*50), 0, 3*a*z*(1 - b)], boca=7*a + 25*b + 1.5*b*s(t*50), len=.3*b, inf=1.0*a, par=[.92 - .20*a, 1 - .35*a], ladeo=.10 + .30*a, ceja=[-.35*a, 1.0*a], ore=[-26*a, -26*a], cop=1.0*a, gar=1.0*a, alza=-26*a, lado=10*a*s(t*24), nar=.6*a*s(t*30)*(1 - b))
        v['pies'][BR] = (0, .11*m1, .02*m1, -20*m1); v['pies'][BL] = (0, .11*m2, .02*m2, -20*m2); v['man'] = [.6*a, .6*a, 0, 0]; v['bu'] = [6*a + 10*b, 4*z*a, 0]; v['bca'] = [2*a, 0, 0]; v['bpar'] = .2*a; v['bcap'] = 1.0*a; v['bbo'] = 24*b; v['ble'] = b
    elif c == 'miedo':          # ¿miedo? Él no sabe qué es. Bufanda sí
        a = P(t, .10, .30, 2.10, 2.48); m1 = P(t, .55, .75, 1.10, 1.30); m2 = P(t, 1.35, 1.55, 2.05, 2.25); tem = s(t*62)*a; v.update(tor=[0, .004*a, 0], cab=[-2*a, 24*m1 + 12*m2, 13*m1 - 9*m2], ojo=[16*m1 + 10*m2, 10*m1 + 12*m2], ceja=[.75*m1 + .35*m2, 0], cejaL=[-.3*m1 + .8*m2, .2*m1], par=[.92 + .05*m1 - .10*m2 - g(t, 1.34), 1], ore=[12*m1, 4*m1], boca=3*m2, inf=.9*P(t, 1.5, 1.7, 1.75, 2.0), lado=6*s(t*5)*a)
        for h, q in ((BR, 1), (BL, -1)): v['aire'][h] = (P(t, 1.50, 1.66, 1.92, 2.12)*(1 if q > 0 else 0), (.19, -.10, .13), (-10, 30, -60))          # encoge un hombro
        v['bu'] = [62*a, 34*a, 10*a + 1.5*tem]; v['bca'] = [-30*a, 40*a - 60*P(t, .9, 1.0, 1.2, 1.35), 2*tem]; v['bpar'] = 1.0*a - 2.0*P(t, 1.35, 1.45, 1.8, 2.0); v['balt'] = -.8*a; v['bbo'] = 3*a*abs(s(t*40)); v['bcap'] = -.4*a
    elif c == 'tristeza':
        a = P(t, .15, .60, 1.85, 2.3); so = P(t, .80, 1.10, 1.25, 1.70); v.update(tor=[0, -.030*a + .010*so, 0], gir=[4*a, 0, 0], cue=[15*a - 4*so, 0, 0], cab=[14*a - 4*so, 6*a, 8*a], par=[.92 - .34*a - .45*g(t, 1.32, .18, .10, .26), 1 - .05*a], ladeo=.10 - .44*a, ceja=[.25*a, -1.0*a], boca=1.5*so, inf=.9*so, ore=[-26*a, -26*a], cop=-.9*a, alza=46*a, lado=8*a, nar=.6*P(t, 1.62, 1.66, 1.80, 1.86)*s(t*40)); v['ojo'] = [4*a, -16*a]
        v['bu'] = [34*a, -20*a, 12*a]; v['bca'] = [6*a, -30*a, 12*a + 3*s(t*4)*a]; v['bpar'] = -.15*a          # le apoya la cabeza en el copete
    elif c == 'curiosidad':
        a = P(t, .10, .36, 1.62, 1.92); m = suave((t - .92)/.18); v.update(tor=[0, .004*a, .030*a], cue=[-2*a, 0, 0], cab=[0, (16 - 32*m)*a, (18 - 36*m)*a], ore=[a*(18*(1 - m) - 6*m), a*(18*m - 6*(1 - m))], ceja=[.55*a, 0], ladeo=.10 - .10*a, par=[.92 + .08*a - g(t, 1.0), 1], boca=2*a, nar=.7*P(t, .45, .5, .7, .78)*s(t*36), lado=10*s(t*6)*a, alza=-8*a); v['ojo'] = [a*(8 - 16*m), 3*a]
        v['pies'][BL] = (0, .07*P(t, .30, .45, 1.4, 1.6), .02, 30*P(t, .30, .45, 1.4, 1.6)); v['bu'] = [10*a, (-10 + 20*m)*a, 0]; v['bca'] = [4*a, 0, (-14 + 28*m)*a]; v['bpar'] = .5*a; v['ble'] = a*P(t, .6, .66, .82, .88)
    elif c == 'sorpresa':
        a = P(t, .08, .17, .66, 1.10); hop = P(t, .08, .17, .28, .44); v.update(tor=[0, .055*hop, -.05*a], gir=[-8*a, 0, 0], cue=[-8*a, 0, 0], cab=[-5*a, 0, 0], boca=16*P(t, .10, .20, .56, .90), par=[.92 + .22*a - .9*g(t, .07, .04, .02, .05), 1 + .12*a], ladeo=.10 - .25*a, ceja=[1.0*a, -.25*a], ore=[20*a, 20*a], cop=1.0*a, alza=-14*a, inf=.8*a, gar=.5*a); [v['pies'].__setitem__(h, (0, .06*hop + .03*hop*(h in (BR, BL)), 0, 0)) for h in (BR, BL, MR, ML)]
        v['bu'] = [-26*a, 0, 0]; v['bca'] = [14*a, 0, 0]; v['bpar'] = 1.0*a; v['bcap'] = 1.0*a; v['bbo'] = 22*a; v['balt'] = .6*a
    elif c in ('dormir', 'despertar'):          # de guata, con las patas estiradas; Bufanda duerme arriba de su cabeza
        e = 1.0 if c == 'dormir' else 1 - suave((t - .42)/.55); r = .5 - .5*math.cos(w*t) if c == 'dormir' else 0; bo = P(t, .28, .54, .80, 1.02) if c == 'despertar' else 0; es = P(t, 1.02, 1.24, 1.42, 1.72) if c == 'despertar' else 0
        v.update(tor=[0, -.205*e + .008*r - .030*es, .02*e - .08*es], gir=[7*e + 9*es, 0, 0], cue=[27*e - 12*es, 5*e, 0], cab=[-22*e - 9*bo - 8*es, 6*e, 8*e], par=[.92*(1 - e) - .05*e, 1 - e], ladeo=.10*(1 - e), ceja=[-.10*e + .4*bo, -.35*bo], boca=4*r + 24*bo + 5*es, len=.55*bo, inf=1.0*r + .9*bo, mej=.7*r, ore=[-18*e + 18*es, -18*e + 18*es], cop=-.8*e + .6*es, alza=48*e - 14*es, lado=24*e, onda=2*es, fase=5*t, nar=.25*r*s(t*30))
        for h, dx, dz, p in ((BR, .10, .16, 0), (BL, -.10, .16, 0), (MR, .13, -.15, 0), (ML, -.13, -.15, 0)): v['pies'][h] = (dx*e, -.018*e, dz*e + (.10*es if h in (BR, BL) else 0), 0)
        if c == 'dormir' and 1.9 < t < 2.5: v['pies'][BR] = (.10, -.018 + .02*abs(s((t - 1.9)*21)), .16, 0)          # sueña que pelea
        v['bu'] = [25*e + 1.5*r, -26*e, 5*e]; v['bca'] = [24*e, -18*e, 8*e]; v['bpar'] = -1.0*e; v['balt'] = .15*e; v['bbo'] = 26*P(t, .80, .95, 1.1, 1.3)*(c == 'despertar'); v['ble'] = .5*P(t, .80, .95, 1.1, 1.3)*(c == 'despertar')
    elif c == 'afecto':          # cabezazo cariñoso
        a = P(t, .20, .48, 1.65, 2.02); v.update(tor=[.020*a*s(t*7), .008*a, .055*a], gir=[-2*a, 0, 5*a*s(t*7)], cue=[-4*a, 7*a*s(t*7 + .4), 0], cab=[8*a, 9*a*s(t*7 + .8), 15*a*s(t*7 + .8)], par=[.92 - .42*a, 1 - 1.0*a], ladeo=.10 - .22*a, ceja=[.45*a, -.4*a], boca=4*a, ore=[a*(-4 + 10*s(t*7 + 1)), a*(-4 - 10*s(t*7 + 1))], alza=-9*a, lado=20*a*s(t*14), inf=.6*P(t, .5, .9, 1.1, 1.5), len=.35*P(t, 1.05, 1.15, 1.25, 1.40), cop=-.3*a)
        v['bu'] = [14*a, 10*a*s(t*7 + 2), 0]; v['bca'] = [4*a, 0, 14*a*s(t*7 + 2)]; v['bpar'] = -.55*a; v['balt'] = .15*a
    # ------------------------------------------------------------- lo suyo
    elif c in ('aranazo_1', 'aranazo_2'):          # corto y rápido, en tres patas: carga el hombro, cruza la zarpa y ya está listo para la otra
        q, H_, O_ = (1, BR, BL) if c == 'aranazo_1' else (-1, BL, BR); a = P(t, .0, .11, .40, .60); g_ = P(t, .16, .22, .30, .42); tw = q*k(t, (0, 0), (.12, 24), (.23, -26), (.33, -20), (.48, -5), (T, 0)); v.update(tor=[-.030*q*a, k(t, (0, 0), (.12, .030), (.23, -.004), (.36, .008), (T, 0)), k(t, (0, 0), (.12, -.050), (.23, .120), (.34, .095), (.50, .020), (T, 0))], gir=[k(t, (0, 0), (.12, -11), (.23, -3), (.34, -4), (T, 0)), 0, k(t, (0, 0), (.12, 7*q), (.24, -8*q), (.42, -2*q), (T, 0))],
            pec=[3*g_, tw, 0], cad=[0, .30*tw, 0], cue=[4*g_, 0, 0], cab=[-3*a + 7*g_, -.72*tw, 5*q*g_], boca=5*a + 17*g_, par=[.92 - .10*a, 1 - .30*a], ladeo=.10 + .22*a, ceja=[-.2*a, .95*a], ore=[-16*a, -16*a], cop=.6*a, gar=1.0*P(t, .0, .08, .46, .62), inf=.5*a, alza=-10*a, lado=-.5*tw, nar=.5*g_)
        p, r = camino(t, (0, (.10, -.27, .02), (0, 0, 0)), (.12, (.24, .17, -.04), (-98, -38*q, 0)), (.18, (.17, .12, .28), (-52, 8*q, 0)), (.24, (-.13, -.10, .32), (6, 66*q, 0)), (.33, (-.10, -.19, .25), (8, 44*q, 0)), (.50, (.08, -.25, .08), (0, 0, 0)), (T, (.10, -.27, .02), (0, 0, 0))); v['aire'][H_] = (P(t, .0, .07, .46, .62), p, r); v['man'] = [.5*a*(q > 0), .5*a*(q < 0), 0, 0]
        v['bu'] = [-9*a + 20*g_, -.5*tw, 0]; v['bca'] = [5*a - 6*g_, .35*tw, 0]; v['bpar'] = .4*a; v['bcap'] = .75*a; v['bbo'] = 16*g_
    elif c == 'zarpazos':          # derecha, izquierda, y las dos en cruz
        a = P(t, .02, .16, .92, 1.22); hop = max(0, 1 - ((t - .62)/.115)**2)*.13 if .505 < t < .735 else 0; b = P(t, .70, .76, .86, 1.02); v['tor'] = [0, hop - .075*b, k(t, (0, 0), (.14, -.03), (.24, .07), (.32, .05), (.42, .10), (.58, .02), (.74, .13), (.95, .06), (1.3, 0))]; parado(v, a, 52 - 16*b)
        tw = k(t, (0, 0), (.13, 30), (.24, -30), (.30, -34), (.42, 30), (.50, 26), (.60, 0), (1.3, 0)); v['pec'] = [10*b, tw, 0]; v['cad'] = [0, .35*tw, 0]; v['cab'][1] -= .75*tw; v['cab'][0] += -8*P(t, .52, .60, .64, .72) + 6*b; v.update(boca=6*a + 16*P(t, .16, .22, .28, .36) + 14*P(t, .34, .40, .46, .54) + 22*P(t, .62, .72, .86, 1.0), par=[.92 - .10*a, 1 - .30*a], ladeo=.10 + .24*a, ceja=[-.2*a, 1.0*a], ore=[-18*a, -18*a], cop=.8*a, gar=1.0*P(t, .02, .10, .95, 1.2), inf=.6*a, alza=-14*a, lado=-.4*tw)
        for h in (MR, ML): v['pies'][h] = (0, hop, k(t, (0, 0), (.62, 0), (.74, .05), (1.0, .05), (1.25, 0))*(1 if h == MR else .4), 0)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.13, (.24, .20, -.02), (-100, -40, 0)), (.20, (.16, .10, .30), (-50, 10, 0)), (.26, (-.16, -.12, .26), (10, 70, 0)), (.36, (.02, -.14, .20), (-20, 30, 0)), (.58, (.20, .30, .06), (-120, 0, -20)), (.70, (.08, .12, .33), (-60, 20, 0)), (.77, (-.10, -.22, .24), (20, 50, 0)), (.95, (.04, -.20, .20), (0, 10, 0)), (1.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (a, p, r)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.20, (.12, -.06, .16), (-50, 0, 0)), (.31, (.24, .20, -.02), (-100, 40, 0)), (.38, (.16, .08, .30), (-50, -10, 0)), (.44, (-.16, -.14, .26), (10, -70, 0)), (.58, (.20, .30, .06), (-120, 0, 20)), (.70, (.08, .12, .33), (-60, -20, 0)), (.77, (-.10, -.22, .24), (20, -50, 0)), (.95, (.04, -.20, .20), (0, -10, 0)), (1.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BL] = (a, p, r); v['man'] = [.5*a, .5*a, 0, 0]
        v['bu'] = [-8*a + 16*b, -.4*tw, 0]; v['bca'] = [6*a, .3*tw, 0]; v['bpar'] = .4*a; v['bcap'] = .9*a; v['bbo'] = 20*P(t, .60, .72, .84, 1.0)
    elif c == 'salto_zarpa':          # toma vuelo, se le cuelga, lo muele, y se va con una voltereta
        ag = P(t, .04, .22, .28, .36); vu = P(t, .30, .40, .56, .64); cu = P(t, .58, .66, 1.40, 1.50); fl = suave((t - 1.44)/.48); ca = P(t, 1.90, 1.97, 2.03, 2.30); y = k(t, (0, 0), (.32, 0), (.48, .50), (.64, .42), (1.40, .42), (1.44, .44), (1.66, .92), (1.93, 0), (2.5, 0)) if t < 1.94 else 0.0; me = s(t*52)
        v['tor'] = [.010*s(t*25)*ag, y - .085*ag - .080*ca, -.05*ag]; v['gir'] = [k(t, (0, 0), (.24, 8), (.40, -24), (.58, -40), (.68, -62), (1.38, -62), (1.50, -40), (1.7, 0), (1.92, 10), (2.05, 4), (2.5, 0)), 0, 6*s(t*25)*ag*(t > .1)]; v['cue'] = [-6*ag + 18*vu*.3 + 24*cu, 0, 0]; v['cab'] = [-6*ag + 14*vu*.4 + 26*cu + 5*cu*me, 16*cu*s(t*26), 9*cu*s(t*26 + 1)]; v.update(boca=20*vu + cu*(12 + 9*me) + 8*ca, par=[.92 - .10*cu, 1 - .4*cu], ladeo=.10 + .28*max(ag, vu, cu), ceja=[-.2*cu, 1.0*max(ag, vu, cu)], ore=[-22*max(vu, cu), -22*max(vu, cu)], cop=.7*max(ag, vu, cu), gar=1.0*P(t, .26, .36, 1.9, 2.2), alza=-24*max(vu, cu) + 14*ag, lado=20*s(t*20)*cu, inf=.7*ag)
        if t > 1.44: Rr = rx(-TAU*fl) if t < 1.93 else np.eye(3); cen = V(0, .41 + y, -.02); v['raiz'] = (Rr, cen - Rr @ cen)
        ai = P(t, .30, .38, 1.84, 1.94); v['cuelgan'] = ai; gz = lambda f: .5 + .5*s(t*26 + f)
        v['aire'][BR] = (ai, (.13 - .10*cu*gz(0), .05*vu + cu*(.20 - .30*gz(0)) - .10*(fl > 0), .28 - .05*cu*gz(0) - .12*(fl > 0)), (-40 - 40*cu*(1 - gz(0)), 0, 0)); v['aire'][BL] = (ai, (.13 - .10*cu*gz(math.pi), .05*vu + cu*(.20 - .30*gz(math.pi)) - .10*(fl > 0), .28 - .05*cu*gz(math.pi) - .12*(fl > 0)), (-40 - 40*cu*(1 - gz(math.pi)), 0, 0))
        for h, q in ((MR, 0), (ML, math.pi)): v['aire'][h] = (ai, (.12, -.20 + .05*cu*s(t*26 + q), -.10*vu + .14*cu + .04*cu*s(t*26 + q) + .06*(fl > 0)), (30*vu - 40*cu, 0, 0))
        v['man'] = [.7*ai]*2 + [.4*ai]*2; v['bu'] = [16*ag - 34*vu - 8*cu + 26*ca, 14*s(t*26 + 2)*cu, 10*s(t*26 + 1)*cu]; v['bca'] = [-8*ag + 20*vu - 12*ca, 0, 0]; v['bpar'] = 1.0*max(vu, .7*cu, P(t, 1.45, 1.55, 1.85, 1.95)) - 1.1*ca; v['bcap'] = .9*max(vu, cu); v['bbo'] = 20*max(vu, .6*cu)
    elif c == 'molinete':          # tres vueltas con las garras afuera; él queda fresco y Bufanda no
        ag = P(t, .02, .18, .22, .30); gi = P(t, .20, .30, .98, 1.12); fr = P(t, 1.00, 1.08, 1.20, 1.48); an = 360*3*suave((t - .20)/.88)*1.0 - 30*ag; hop = .07*P(t, .22, .34, .90, 1.02); v['tor'] = [0, hop - .070*ag - .055*fr, 0]; parado(v, gi, 50, -.02); v['gir'][2] += 7*s(t*22)*gi; v['pec'] = [0, 14*gi - 20*ag, 0]; v.update(boca=18*gi, len=.4*gi, par=[.92 - .10*gi, 1 - .3*gi], ladeo=.10 + .22*gi, ceja=[0, .9*gi], ore=[-20*gi, -20*gi], cop=.6*gi, gar=1.0*P(t, .10, .22, 1.1, 1.4), alza=-30*gi, lado=-26*gi)
        Rr = ry(math.radians(-an)); v['raiz'] = (Rr, V(0, 0, 0)); v['cuelgan'] = gi
        for h, q in ((BR, 1), (BL, -1)): v['aire'][h] = (gi, (.330, .03 + .05*q*s(t*22), .06), (-20, 78*q, 0)); v['man'][0 if q > 0 else 1] = .8*gi
        for h, q in ((MR, 0), (ML, math.pi)): v['pies'][h] = (0, hop + .05*gi*max(0, s(t*22 + q)), .06*gi, 0)
        md = P(t, 1.10, 1.24, 1.42, 1.58); v['bu'] = [-20*gi + 10*md*s(t*17), 0, -52*gi + 22*md*s(t*15)]; v['bca'] = [0, 20*md*s(t*15 + 1), 30*gi + 14*md*s(t*17 + 1)]; v['bpar'] = 1.0*gi - .5*md; v['ble'] = 1.0*max(gi, md); v['bbo'] = 14*gi; v['suel'] = .4
    elif c == 'excavada':          # cava como loco, se zambulle, y sale por abajo del enemigo con un gancho
        ca = P(t, .04, .14, .42, .54); zb = P(t, .40, .52, 1.18, 1.22); up = P(t, 1.26, 1.34, 1.62, 1.86); at = P(t, 1.90, 1.98, 2.04, 2.32); f = s(t*44); y = k(t, (0, 0), (.42, 0), (.56, -1.10), (1.24, -1.10), (1.34, -.10), (1.56, .72), (1.90, 0), (2.4, 0)) if t < 1.91 else 0.0
        gx = k(t, (0, 0), (.10, 12), (.38, 16), (.50, 74), (1.20, 74)) if t < 1.22 else k(t, (1.22, -76), (1.50, -66), (1.75, -20), (1.92, 8), (2.1, 3), (2.4, 0)); v['tor'] = [0, y - .040*ca - .080*at, .10*P(t, .40, .50, .56, .60)]; v['gir'] = [gx, 0, 5*f*.4*ca]; v['cue'] = [12*ca + 16*up, 0, 0]; v['cab'] = [6*ca + 20*up - 4*at, 0, 5*f*.5*ca]; v.update(boca=6*ca + 22*up, len=.5*ca, par=[.92 - .25*ca - .8*g(t, .50, .06, .3, .3), 1 - .4*ca], ladeo=.10 + .24*max(ca, up), ceja=[0, .8*max(ca, up)], ore=[-18*max(ca, up), -18*max(ca, up)], cop=.5*ca + .6*up, gar=1.0*P(t, .02, .10, 1.95, 2.3), alza=20*ca - 30*up, lado=16*f*ca)
        ai = P(t, 1.24, 1.30, 1.80, 1.91); cz = P(t, .44, .52, 1.22, 1.24); v['cuelgan'] = max(ai, cz)
        for h, q in ((BR, 1), (BL, -1)): m = max(0, f*q); v['pies'][h] = (-.10*q*ca, .10*m*ca, (.13 - .22*(1 - m))*ca, -30*m*ca)
        for h, q in ((MR, 1), (ML, -1)): v['pies'][h] = (.05*q*ca, 0, -.05*ca, 0); v['aire'][h] = (max(ai, cz), (.11, -.22, -.12*up), (40*up, 0, 0))
        if cz > 0: v['aire'][BR] = (cz, (.12, .10, .26), (20, 0, 0)); v['aire'][BL] = (cz, (.12, .10, .26), (20, 0, 0))
        if t > 1.22: Rr = ry(math.radians(-360*suave((t - 1.36)/.50))); v['raiz'] = (Rr, V(0, 0, 0)); p, r = camino(t, (1.22, (.10, -.18, .20), (-40, 0, 0)), (1.36, (.05, .33, .16), (-95, 0, 0)), (1.66, (.07, .32, .06), (-100, 0, 0)), (1.90, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (ai, p, r); v['aire'][BL] = (ai, (.17, -.12, .10), (-20, -30, 0))
        v['bu'] = [10*ca + 40*cz - 20*up + 24*at, 6*f*ca, 0]; v['bca'] = [-10*ca - 20*cz + 12*up, 12*P(t, 2.0, 2.05, 2.25, 2.35)*s(t*40), 0]; v['bpar'] = .8*ca - 1.8*P(t, .36, .44, 1.24, 1.32) + .8*up; v['bcap'] = -.4*cz + .8*up; v['balt'] = -.5*cz; v['suel'] = 1 - .8*cz
    elif c == 'provoca':          # se golpea el pecho y lo llama con una garra: ven, ven
        a = P(t, .06, .32, 1.80, 2.14); m1, m2 = P(t, .34, .42, .44, .56), P(t, .52, .60, .62, .74); ve = P(t, .86, 1.02, 1.66, 1.84); de = s((t - .95)*15.5)*P(t, .98, 1.04, 1.58, 1.66); parado(v, a, 58); v['tor'][1] += .008*s(t*9)*a; v['pec'] = [-4*(m1 + m2), 10*m2 - 10*m1 + 14*ve, 0]; v['cab'] = [v['cab'][0] - 7*ve - 3*(m1 + m2), v['cab'][1] - 6*ve, 9*ve]; v.update(boca=10*(m1 + m2) + 8*ve, len=.0, par=[.92 - .22*a, 1 - .40*a], ladeo=.10 + .22*a, ceja=[.55*ve, .55*a], cejaL=[-.25*a, .9*a], ore=[10*a, 10*a], cop=.9*a, inf=1.0*a, gar=.8*a, alza=-14*a, lado=12*s(t*9)*a)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.30, (.20, .02, .17), (-60, 30, 0)), (.43, (-.02, -.08, .15), (-70, 88, 0)), (.60, (.18, .00, .18), (-60, 30, 0)), (1.0, (.13, .04, .31), (-70, 0, 180)), (1.65, (.13, .04, .31), (-70, 0, 180)), (2.1, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (a, p, r)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.42, (.20, .02, .17), (-60, -30, 0)), (.61, (-.02, -.08, .15), (-70, -88, 0)), (.86, (.19, -.16, .06), (-10, -50, 0)), (1.7, (.19, -.16, .06), (-10, -50, 0)), (2.1, (.10, -.27, .02), (0, 0, 0))); v['aire'][BL] = (a, p, r); v['man'] = [.3*a - 1.7*max(0, de)*ve, .3*a, 0, 0]
        v['bu'] = [-14*ve, 14*ve, 0]; v['bca'] = [8*ve, -26*ve + 14*ve*s(t*8), 0]; v['bpar'] = 1.0*P(t, .84, .94, 1.2, 1.4) - 1.2*P(t, 1.42, 1.52, 1.75, 1.95); v['bbo'] = 0          # ella: ni se te ocurra
    elif c == 'furia':          # la miel hierve: brama, diez zarpazos que no se alcanzan a ver, y el último con todo
        a = P(t, .06, .40, 3.18, 3.60); car = P(t, .20, .62, .74, .84); br = P(t, .80, .90, 1.22, 1.36); ra = P(t, 1.34, 1.42, 2.56, 2.66); ju = max(0, 1 - ((t - 2.82)/.18)**2)*.62 if 2.64 < t < 3.0 else 0; sl = P(t, 2.96, 3.01, 3.16, 3.44); tem = s(t*74); q0 = 24.2; ph = (t - 1.38)*q0; al = s(ph)*ra
        v['tor'] = [.004*tem*(car + br), -.060*car + .02*br + ju - .125*sl, -.03*car + .05*br + .07*ra + .06*sl]; parado(v, a, 56 - 26*sl); v['gir'][0] += 7*car - 6*br; v['pec'] = [-8*car + 8*br + 16*sl, 30*al, 0]; v['cad'] = [0, 10*al, 0]; v['cue'][0] += 10*car - 12*br; v['cab'] = [v['cab'][0] + 14*car - 20*br + 1.6*br*tem - 10*(ju > 0) + 8*sl, v['cab'][1] - 24*al, 3*al]
        v.update(boca=4*car + 30*br + 2*br*tem + 14*ra + 24*P(t, 2.7, 2.8, 3.0, 3.2) + 7*P(t, 3.2, 3.3, 3.5, 3.7)*(1 + s(t*18)), len=.5*br + .7*P(t, 3.2, 3.3, 3.5, 3.7), par=[.92 - .75*P(t, .30, .50, .70, .80) + .06*br - .08*ra, 1 - .3*max(car, ra)], ladeo=.10 + .34*P(t, .2, .5, 3.1, 3.5), ceja=[-.3*car + .1*br, 1.0*P(t, .2, .5, 3.1, 3.5)], ore=[-28*a, -28*a], cop=1.3*P(t, .3, .7, 3.1, 3.5), gar=1.35*P(t, .2, .6, 3.1, 3.6), inf=1.1*car + .5*P(t, 3.2, 3.3, 3.5, 3.7)*(1 + s(t*18)), alza=-28*a, lado=14*al)
        for h in (MR, ML): v['pies'][h] = (0, ju, .05*sl, 0)
        gz = lambda f: .5 + .5*s(ph + f); base = lambda x: (x, -.16, .17)
        for h, q, f in ((BR, 1, 0), (BL, -1, math.pi)):
            u_ = gz(f); pr = np.array((.25 - .40*u_, .20 - .34*u_, .06 + .26*math.sin(math.pi*u_)**.6)); rr = np.array((-100 + 110*u_, q*(-30 + 95*u_), 0)); p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.60, (.20, -.10, .10), (-60, q*40, 0)), (.90, (.31, .06, .06), (-70, q*60, 0)), (1.24, (.31, .06, .06), (-70, q*60, 0)), (1.40, (.20, .05, .12), (-80, 0, 0)), (2.62, (.18, .10, .10), (-90, 0, 0)), (2.84, (.14, .34, .02), (-140, 0, 0)), (2.99, (.10, -.05, .32), (-10, q*10, 0)), (3.16, (.10, -.12, .30), (0, q*10, 0)), (3.58, (.10, -.27, .02), (0, 0, 0))); p, r = np.array(p)*(1 - ra) + pr*ra, np.array(r)*(1 - ra) + rr*ra; v['aire'][h] = (a, tuple(p), tuple(r))
        v['man'] = [.8*a, .8*a, 0, 0]; v['bu'] = [10*car - 20*br, -18*al, 0]; v['bca'] = [-6*car + 10*br, 0, 0]; v['bpar'] = .6*car + 1.0*br + .5*ra - 1.2*P(t, 2.95, 3.0, 3.1, 3.3); v['bcap'] = 1.0*max(car, br, ra); v['bbo'] = 26*max(br, .6*ra)
    elif c == 'siesta':          # lo tumban, duerme dos segundos y se levanta como si nada. Bufanda ya se lo sabe
        ca = suave((t - .10)/.30); le = suave((t - 2.62)/.20); e = ca*(1 - le); r = .5 - .5*math.cos((t - .5)*TAU/1.05); des = P(t, 2.42, 2.46, 2.60, 2.72); sa = P(t, 2.86, 2.94, 3.16, 3.36); hop = max(0, 1 - ((t - 2.76)/.13)**2)*.16 if 2.63 < t < 2.89 else 0; go = golpe(t, .40, 22, 8); m = P(t, 1.18, 1.26, 1.30, 1.42) + P(t, 1.66, 1.74, 1.78, 1.90)
        v.update(tor=[0, -.208*e + .008*r*e + .012*abs(go) + hop, .02*e], gir=[7*e, 0, 5*P(t, .02, .10, .2, .36)], cue=[28*e, 0, 0], cab=[-19*e + 6*go - 3*m, 10*e + 14*sa*s(t*36), 10*e + 8*sa*s(t*36 + 1) + 4*m], par=[.92*(1 - e) - .05*e + 1.05*des, 1 - e*(1 - des)], ladeo=.10*(1 - e), ceja=[.8*des, .5*P(t, 3.1, 3.2, 3.4, 3.55)], boca=5*r*e + 9*P(t, 3.1, 3.2, 3.4, 3.55), len=.45*e*(1 - des), inf=1.0*r*e + .4*sa, mej=.9*r*e, ore=[-18*e + 14*sa*s(t*38), -18*e - 14*sa*s(t*38)], cop=-.8*e + 1.0*des + .7*P(t, 3.05, 3.15, 3.4, 3.55), alza=48*e, lado=20*e, nar=.3*r*e*s(t*30))
        for h, dx, dz in ((BR, .13, .18), (BL, -.13, .18), (MR, .14, -.17), (ML, -.14, -.17)): v['pies'][h] = (dx*e, -.018*e + hop, dz*e, 0)
        z = P(t, .55, .80, 2.35, 2.60); v['bu'] = [24*z + 26*m, -26*z, 6*z]; v['bca'] = [26*z + 10*m, -20*z, 12*P(t, 2.0, 2.1, 2.25, 2.4)*s(t*9)]; v['bpar'] = 1.0*P(t, .08, .16, .4, .6) + .1*z - 1.1*P(t, 2.02, 2.10, 2.22, 2.32) + .9*des; v['balt'] = .15*z; v['ble'] = P(t, .86, .92, 1.04, 1.10)
    elif c == 'miel':          # se sienta, le quita el jarro y le mete la lengua. Tres veces. Bufanda se lo quita
        a = P(t, .10, .50, 3.80, 4.25); j = P(t, .55, .95, 2.62, 2.80); l = P(t, 1.02, 1.12, 1.30, 1.40) + P(t, 1.46, 1.56, 1.74, 1.84) + P(t, 1.90, 2.00, 2.30, 2.44); q = P(t, 2.72, 2.90, 3.12, 3.35); re = P(t, 3.18, 3.28, 3.70, 3.84); parado(v, a, 46, -.075); v['tor'][2] -= .02*a
        v['cab'] = [v['cab'][0] + 10*l - 3*q, v['cab'][1] + k(t, (0, 0), (.40, 14), (.95, 4), (2.6, 2), (2.95, 26), (3.2, 20), (3.5, 0), (4.4, 0)), 7*s(t*6)*P(t, 1.0, 1.2, 2.3, 2.5) + 6*q]; v.update(boca=4*j + 9*l + 3*re, len=1.25*l, lam=re*k(t, (3.2, -.9), (3.42, .9), (3.60, -.6), (3.8, 0)), par=[.92 - .50*l - .10*q, 1 - .85*l], ladeo=.10 - .12*l - .3*q, ceja=[.6*P(t, .3, .5, .9, 1.1) + .5*l, -.3*l - .8*q], ore=[8*j + 6*s(t*12)*l - 14*q, 8*j - 6*s(t*12)*l - 14*q], mej=.8*P(t, 1.36, 1.44, 1.50, 1.56) + .8*P(t, 1.80, 1.86, 1.92, 1.98) + 1.0*P(t, 2.40, 2.5, 2.9, 3.05), inf=.5*l, cop=.3*l - .3*q, lado=22*s(t*11)*P(t, .8, 1.0, 2.4, 2.6), alza=10*a); v['ojo'] = [12*P(t, .25, .35, .8, .95) + 12*q, -14*j*(1 - q) + 4*q]
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.55, (.13, -.15, .06), (-20, 30, 0)), (.95, (.015, -.050, .295), (-40, 40, -40)), (2.62, (.015, -.050, .295), (-40, 40, -40)), (2.86, (.02, -.02, .33), (-50, 20, -20)), (3.3, (.10, -.16, .20), (-10, 0, 0)), (4.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BR] = (a, p, r)
        p, r = camino(t, (0, (.10, -.20, .16), (0, 0, 0)), (.95, (.045, -.085, .285), (-40, -40, 40)), (2.62, (.045, -.085, .285), (-40, -40, 40)), (3.0, (.08, -.18, .22), (0, -20, 0)), (4.2, (.10, -.27, .02), (0, 0, 0))); v['aire'][BL] = (a, p, r); v['man'] = [.5*j, .5*j, 0, 0]; v['jar'] = (j, 0.0)
        v['bu'] = [16*P(t, .6, .8, 2.6, 2.8) - 10*q, -6*a, 0]; v['bca'] = [24*P(t, .7, .9, 2.4, 2.6), -34*P(t, .7, .9, 2.4, 2.6) - 10*q, 8*q]; v['bpar'] = .5*P(t, .5, .6, .9, 1.0) - .25*P(t, 1.1, 1.3, 2.3, 2.5) + .1*q; v['bcap'] = .7*q; v['bbo'] = 12*P(t, 2.70, 2.76, 2.82, 2.90)
    return v


# ------------------------------------------------------------------ juntar todo
def jarro_en(W): Rh, Ph = W['Cabeza']; return Ph + Rh @ (V(0, .600, .900) - REP['Cabeza']) + V(0, .045, .075)          # dónde queda el asa del jarro cuando se lo lleva a la boca
def armar(clip):
    T = DURA[clip]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES; H = C.H; VI = [vida(clip, float(t), T) for t in ts]; ORD = list(H); LOC, OFF, ESC = [], [], []; I3 = np.eye(3)
    def en(q, j, atras):          # el valor de hace un rato (en los bucles da la vuelta)
        x = j - atras/dt; x = x % (n - 1) if bucle else max(0, x); i = int(x); f = x - i; return q[i]*(1 - f) + q[min(i + 1, n - 1)]*f
    giro_y = np.array([v['gir'][1] + v['cad'][1] for v in VI], float); alto = np.array([v['tor'][1] for v in VI], float)
    def mundo(loc, off, raiz=None):
        W = {'Raiz': raiz if raiz is not None else (I3, np.zeros(3))}
        for h in ORD[1:]: R, P = W[H[h][1]]; W[h] = (R @ loc.get(h, I3), P + R @ (REP[h] - REP[H[h][1]] + off.get(h, 0)))
        return W
    for j, t in enumerate(ts):
        v = VI[j]; loc, off, esc = {}, {}, {}; t = float(t)
        off['Cuerpo'] = np.array(v['tor'], float); loc['Cuerpo'] = giro(*v['gir']); loc['Cadera'] = giro(*v['cad']); loc['Pecho'] = giro(*v['pec']); loc['Cuello'] = giro(*v['cue']); loc['Cabeza'] = giro(*v['cab']); loc['Mandibula'] = rx(math.radians(v['boca']))
        r = v['inf']; esc['Panza'] = (1 + .080*r, 1 + .085*r, 1 + .030*r)
        l, ab = v['len'], math.radians(v['boca']); la = v['lam']; loc['Lengua'] = rx(-.30*ab - .10*l) @ ry(math.radians(18*la)); lm = min(1, abs(la)*6); off['Lengua'] = np.array((0, .010*min(1, l*2) + .012*lm, .050*l + .150*lm)); loc['Lengua_Punta'] = rx(.75*l*(1 - .6*min(1, ab/.4)) - 1.25*lm) @ ry(math.radians(22*la)); off['Lengua_Punta'] = np.array((0, 0, .030*l))
        off['Nariz'] = np.array((0, .0045*v['nar'], .002*v['nar'])); loc['Nariz'] = rx(-.10*v['nar'])
        for l_, q in (('R', 1), ('L', -1)):
            loc['Ojo_' + l_] = C.mirada(v['ojo'][0] - q*v['bizco'], v['ojo'][1]); a, b = v['parL'] if (l_ == 'L' and v['parL']) else v['par']; loc.update({h: d['r'] for h, d in C.parpados(l_, max(-.05, a) + .010*v['ojo'][1]*(a > .1), b, v['ladeo']).items()})
            al, enj = v['cejaL'] if (l_ == 'L' and v['cejaL']) else v['ceja']; al -= .20*max(0, 1 - max(0, a)); n_ = C.OJO_N*(q, 1, 1); loc['Ceja_' + l_] = eje_giro(n_, q*(.34 if enj > 0 else .50)*enj) @ eje_giro(np.cross(n_, marco(n_, Y)[1]), .14*al); off['Ceja_' + l_] = np.array((-q*.006*max(0, enj), .017*al*(1.0 if al > 0 else .7) - .010*max(0, enj), .004*enj))
            o = v['ore'][0 if q > 0 else 1]; loc['Oreja_' + l_] = rx(math.radians(-o*.9)) @ ry(math.radians(q*o*.5)) @ rz(q*math.radians(-abs(min(0, o))*.5)); m = v['mej']; esc['Mejilla_' + l_] = (1 + .16*m, 1 + .10*m, 1 + .08*m); off['Mejilla_' + l_] = np.array((q*.010*m, 0, .004*m))
        loc['Copete'] = rx(math.radians(20*v['cop'])); esc['Copete'] = (1, 1 + .16*max(0, v['cop']), 1 + .10*max(0, v['cop']))
        for i in range(C.NB):          # la cola
            q = math.radians(v['alza'])*(.55 if i == 0 else .12); ga = en(giro_y, j, .020*(i + 1)) - en(giro_y, j, .020*i); vy = (en(alto, j, .015*i) - en(alto, j, .015*i + .04))/.04; q += .13*math.tanh(-vy*.75); la_ = math.radians(v['lado'])*(.45 if i == 0 else .14) + math.radians(v['onda']*math.sin(v['fase'] - i*.6)) + math.radians(ga)*1.1; loc[f'Cola_{i + 1}'] = ry(-la_) @ rx(-q)
        # las patas (sin contar las vueltas de todo el cuerpo, que van aparte)
        W = mundo(loc, off); yaw = ry(math.radians(v['gir'][1] + .85*v['pec'][1])); yaw_c = ry(math.radians(v['gir'][1] + .6*v['cad'][1])); Rc, Pc = W['Cuerpo']
        for i, h in enumerate((BR, BL, MR, ML)):
            k_, l_ = h.split('_'); q = 1 if l_ == 'R' else -1; n1, n2, n3, n4, n5 = (f'{x}_{l_}' for x in C.TRAMO[k_]); ho = f'{C.HOM[k_]}_{l_}'; pa = H[ho][1]; Rp, Pp = W[pa]; hp = Pp + Rp @ (REP[n1] - REP[pa]); dx, dy, dz, pi = v['pies'].get(h, (0, 0, 0, 0)); F = REP[n3] + (dx, dy, dz); Rm = rx(math.radians(pi)); u = 0.0
            if h in v['aire']: u, (ax, ay, az), gm = v['aire'][h]; Ya = yaw if k_ == 'Brazo' else yaw_c; F2 = hp + Ya @ np.array((q*ax, ay, az)); jj = v['jar'][0] if v['jar'] and k_ == 'Brazo' else 0.0
            if h in v['aire'] and jj > 0: Pc_ = jarro_en(W) + V(0, -.100, -.040); F2 = F2*(1 - jj) + (Pc_ + V(q*.092, -.010, -.045))*jj; gm = tuple(np.array(gm, float)*(1 - jj) + np.array((-24, -q*58, q*12.0))*jj)
            if h in v['aire']: F = F*(1 - u) + F2*u + V(q*.05, 0, .05)*math.sin(math.pi*u)*(1 - v['cuelgan']); Rm = entre(Rm, Ya @ giro(*gm), u)
            v1, v2 = REP[n2] - REP[n1], REP[n3] - REP[n2]; rod = hp + Rp @ (v1 + V(q*.06, .02, 0)); r2 = hp + (yaw @ V(q*.22, -.12, -.12) if k_ == 'Brazo' else yaw_c @ V(q*.14, -.06, .22)); rod = rod*(1 - u) + r2*u; K_, F_ = tramos(hp, F, rod, np.linalg.norm(v1), np.linalg.norm(v2)); R1 = entre(arco(v1, K_ - hp), Rp @ arco(v1, Rp.T @ (K_ - hp)), .5 + .4*u); R2 = arco(R1 @ v2, F_ - K_) @ R1
            Rr = Rp.T @ R1; loc[ho] = entre(I3, Rr, .5); loc[n1] = loc[ho].T @ Rr; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ Rm; m = v['man'][i]; loc[n4] = rx(-math.radians(24*m + .95*max(0, pi)*(1 - u))); ga = v['gar'] if k_ == 'Brazo' else 0; loc[n5] = rx(math.radians(10*ga - 6*max(0, m))); esc[n5] = (1 + .10*ga, 1 + .10*ga, 1 + .46*ga)
        # Bufanda: el cuello
        bx, by, bz = v['bu']; al = v['balt']
        for i, f in enumerate((.42, .33, .25)): loc[f'Cobra_{i + 1}'] = giro(bx*f, by*f, bz*f); off[f'Cobra_{i + 1}'] = np.zeros(3) if i == 0 else V(0, .030*al, 0)
        ca = v['bcap']; esc['Capucha'] = (1 + (.95*ca if ca > 0 else .35*ca), 1 + .10*max(0, ca), 1); loc['Cobra_Boca'] = rx(math.radians(v['bbo'])); le = v['ble']; off['Cobra_Lengua'] = np.array((0, .004*le*s_(t*50), .016*le)); esc['Cobra_Lengua'] = (1, 1, .55 + .95*le); loc['Cobra_Lengua'] = rx(.30*le*s_(t*50))
        for l_, q in (('R', 1), ('L', -1)): nb = C.OJB_N*(q, 1, 1); e_ = np.cross(nb, marco(nb, Y)[1]); loc['Cobra_Parpado_' + l_] = eje_giro(e_, (.62 if v['bpar'] > 0 else .80)*v['bpar'])
        LOC.append(loc); OFF.append(off); ESC.append(esc)
    RA = [(v['raiz'][0], np.asarray(v['raiz'][1], float)) if v['raiz'] is not None else (I3, np.zeros(3)) for v in VI]; WW = [mundo(LOC[j], OFF[j], RA[j]) for j in range(n)]
    # lo que cuelga llega tarde
    def cuelga(h, d, lg, kk, cc, tope=.7, cuanto=1.0):
        ob = np.array([W[h][1] + uni(W[h][0] @ d)*lg for W in WW]); re = resorte(ob, dt, bucle, kk, cc)
        for j, W in enumerate(WW): R0 = W[h][0]; a = arco(R0 @ d, re[j] - W[h][1]); an = angulo(a)*cuanto; a = entre(I3, a, min(tope, an)/max(1e-6, angulo(a))) if an > 1e-6 else I3; LOC[j][h] = W[H[h][1]][0].T @ a @ R0
        for j in range(n): WW[j] = mundo(LOC[j], OFF[j], RA[j])
    cuelga('Copete', uni(V(0, 1, -.30)), .22, 620, 20, .50)
    su = [v['suel'] for v in VI]
    cuelga('Cobra_1', uni(V(.20, 1, .1)), .30, 520, 26, .30); cuelga('Cobra_2', uni(V(.05, 1, .3)), .26, 400, 21, .42); cuelga('Cobra_3', uni(V(-.05, 1, .5)), .22, 330, 18, .46)
    for j, v in enumerate(VI):          # la cabeza de Bufanda se queda derecha aunque el cuello se sacuda, como hacen las cobras
        W = WW[j]; Rp = W['Cobra_3'][0]; des = giro(v['bca'][0] + .35*v['bu'][0], v['bca'][1] + .6*v['bu'][1], v['bca'][2] + .3*v['bu'][2]); quieta = RA[j][0] @ des; pega = Rp @ des; LOC[j]['Cobra_Cabeza'] = Rp.T @ entre(pega, quieta, .72 if clip not in ('ko', 'levantarse', 'dormir', 'siesta') else .55)
    # la cola de Bufanda y el jarro, que cuelga derecho; la punta de la venda
    cuelga('Cobra_Cola_1', uni(REP['Cobra_Cola_2'] - REP['Cobra_Cola_1']), .20, 520, 24, .22); cuelga('Cobra_Cola_2', uni(REP['Cobra_Cola_3'] - REP['Cobra_Cola_2']), .18, 420, 20, .30)
    ob = np.array([W['Jarro'][1] + V(0, -.16, 0) for W in WW]); re = resorte(ob, dt, bucle, 240, 8.5)
    for j, W in enumerate(WW):
        ju, _ = VI[j]['jar'] or (0.0, 0); dw = uni(re[j] - W['Jarro'][1]); Rb, Pb = W['Pecho']; q = Rb.T @ dw; q[0] = max(q[0], -.10) if Rb[1, 1] > .3 else q[0]; dw = uni(Rb @ q); Rj = arco((0, -1, 0), dw)          # contra el costado no entra
        if ju > 0:          # lo tiene en las manos: delante del hocico
            Pj = jarro_en(W); u = suave(ju); A0, B0 = W['Cobra_Cola_1']; P1 = W['Jarro'][1]*(1 - u) + Pj*u + V(.10, .02, .06)*math.sin(math.pi*u); Rj = entre(Rj, giro(22, 0, 0), u)
            for i, (h, f) in enumerate((('Cobra_Cola_2', .36), ('Cobra_Cola_3', .70), ('Jarro', 1.0))):          # la cola se estira hasta el jarro
                Pw = B0*(1 - f)**2 + 2*f*(1 - f)*(B0*.35 + P1*.65 + V(.13, -.02, 0)*u) + P1*f*f; Pw = W[h][1]*(1 - u) + Pw*u; OFF[j][h] = np.zeros(3); W2 = mundo(LOC[j], OFF[j], RA[j]); Rpa, Ppa = W2[H[h][1]]; OFF[j][h] = Rpa.T @ (Pw - Ppa) - (REP[h] - REP[H[h][1]])
        LOC[j]['Jarro'] = W['Cobra_Cola_3'][0].T @ Rj
    WW = [mundo(LOC[j], OFF[j], RA[j]) for j in range(n)]
    ob = np.array([W['Venda'][1] + V(.02, -.16, -.03) for W in WW]); re = resorte(ob, dt, bucle, 150, 7)
    for j, W in enumerate(WW): dw = uni(re[j] - W['Venda'][1]); R0 = W['Antebrazo_R'][0]; d0 = R0 @ uni(V(.02, -1, -.40)); LOC[j]['Venda'] = R0.T @ arco(d0, uni(d0*1.35 + dw)) @ R0
    ob = np.array([W['Palo'][1] + W['Jarro'][0] @ V(0, .15, 0) for W in WW]); re = resorte(ob, dt, bucle, 420, 12)
    for j, W in enumerate(WW): R0 = W['Jarro'][0]; a = arco(R0 @ Y, re[j] - W['Palo'][1]); an = angulo(a); LOC[j]['Palo'] = R0.T @ (a if an < .22 else entre(I3, a, .22/an)) @ R0
    out = []
    for j in range(n):
        p = {h: {} for h in ORD}
        for h, R in LOC[j].items(): p[h]['r'] = R
        for h, o in OFF[j].items(): p[h]['t'] = o
        for h, e in ESC[j].items(): p[h]['s'] = e
        if VI[j]['raiz'] is not None: p['Raiz'] = dict(r=RA[j][0], t=RA[j][1])
        out.append({h: d for h, d in p.items() if d})
    if bucle: out[-1] = out[0]
    return T, out

_guardado = {}
def poses(c):
    if c not in _guardado: _guardado[c] = armar(c)
    return _guardado[c]
def animar(m, solo=None):
    for c in DURA:
        if solo and c not in solo: continue
        T, P = poses(c); m.clip(c, T, lambda t, P=P, T=T: P[min(len(P) - 1, int(round(t/T*(len(P) - 1))))], FPS)
    return m


if __name__ == '__main__':
    import time
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.RAIZ, 'juego3d/mascotas/zarpamiel/Zarpamiel.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; de = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; m = C.construir(de, de >= 1.0); animar(m, solo); otras = [('PielBaja', C.construir(.45))] if not solo else []
    print(m.escribir_suave(sal, fps=FPS, otras=otras), sal, round(time.time() - t, 1), 's')
