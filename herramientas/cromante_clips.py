"""Lo que hace Cromante: 34 animaciones. Las 23 de vida se llaman igual que las de Bastionte, para que el juego maneje a las mascotas de la misma manera;
las otras 11 son suyas (los dos escupos del ataque básico, sus hechizos, el camuflaje, el estornudo y el antojo de comerse a Chispa).

Cómo actúa: cada ojo mira por su lado, y solo se ponen de acuerdo cuando va a pegar. Se balancea al caminar, como una hoja. Todo lo que cuelga llega tarde
(las orejas, la punta del sombrero, la estrella, el libro, los frascos, la cola). Chispa tiene su propia vida.

Uso: python3 herramientas/cromante_clips.py [salida.glb [clip,clip]]     (por defecto juego3d/mascotas/cromante/Cromante.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from gestos import *
import cromante as C
from cromante import TAU, X, Y, Z

FPS = 30; REP = {h: np.array(p, float) for h, (p, _) in C.H.items()}; s_ = math.sin
DURA = dict(idle=4.0, vigilancia=3.2, caminar=.90, correr=.44, sprint=.36, salto=1.1, recibir_golpe=.7, ko=1.9, levantarse=1.9, aturdido=1.6, recuperar_aturdimiento=1.0, olfatear=1.5, recoger=1.1, victoria=2.2, alegria=2.2,
            enojo=2.0, miedo=2.2, tristeza=2.4, curiosidad=2.2, sorpresa=1.3, dormir=3.2, despertar=1.8, afecto=2.2, lenguetazo=1.0, brasa=1.5, copo=2.6, centella=1.5, prisma=3.4, camuflaje=1.4, reaparecer=1.1, estornudo=2.0, antojo=4.0,
            escupo_1=.72, escupo_2=.72)          # el ataque básico: un escupo de pintura, ladeando la cabeza una vez para cada lado
BUCLES = {'idle', 'caminar', 'correr', 'sprint', 'aturdido', 'dormir'}
MIRA = (14.0, -2.0)          # hacia dónde miran los ojos cuando no miran nada: un poco al frente

def nada(): return dict(tor=[0, 0, 0], gir=[0, 0, 0], cad=[0, 0, 0], pec=[0, 0, 0], cue=[0, 0, 0], cab=[0, 0, 0], ojR=[0, 0], ojL=[0, 0], par=[1.0, 1.0], parL=None, ladeo=0.0, ceja=[0.0, 0.0], boca=0.0, len=0.0, tiro=0.0, comba=0.0, gar=0.0, inf=0.0,
                        lob=[0.0, 0.0], cre=0.0, som=[0, 0, 0], salta=0.0, ala=0.0, alza=0.0, lado=0.0, riza=1.0, onda=0.0, fase=0.0, punta=0.0, pies={}, aire={}, man=[0.0]*4, gira=0.0, pri=[0, 0, 0], rueda=0.0)
"""tor: corre el cuerpo · gir/cad/pec/cue/cab: grados (cabecea, gira, ladea) de cuerpo, cadera, pecho, cuello, cabeza · ojR, ojL: (adelante, arriba) de cada ojo ·
par: (arriba, abajo) 1 abierto · ladeo: párpado enojado · ceja: (sube, enojo) · boca: grados · len: lengua asomada · tiro: lengua lanzada (0 a 1 = 2,6 bloques) ·
gar: garganta inflada · inf: panza llena · lob: orejas abiertas · cre: cresta parada · som: grados del sombrero, salta: cuánto se despega, ala: grados ·
alza, lado, riza, onda, punta: la cola (grados arriba, al costado, cuánto se enrolla, ondeo, punta) · pies: corrimiento de cada pie · aire: manos en el aire ·
man: dedos abiertos (BR, BL, MR, ML) · gira: vueltas del prisma"""
BR, BL, MR, ML = 'Brazo_R', 'Brazo_L', 'Muslo_R', 'Muslo_L'
def trote(v, t, T, apoya, zan, alto, fases):
    for h, f in fases.items():
        z, y, p, ap = paso(t/T + f, apoya, zan, alto); q = math.radians(p); v['pies'][h] = (0, y + (.150*math.sin(q) if q > 0 else -.115*math.sin(q)), z + .105*(1 - math.cos(q))*(q > 0), p); v['man'][(BR, BL, MR, ML).index(h)] = -.35*(1 - ap)

def vida(c, t, T):
    v = nada(); w = TAU/T; g = guino; P = pul; s = s_; mira = lambda *K: list(tiron(t, *K)); dos = lambda a: (v.__setitem__('ojR', list(a)), v.__setitem__('ojL', list(a)))
    v['gira'] = t/T
    if c == 'idle':
        r = .5 - .5*math.cos(2*w*t); v.update(inf=r, gar=.10*r, tor=[.010*s(w*t), .005*(r - .5), .010*s(w*t + 1)], pec=[0, 0, -1.2*s(w*t)], cad=[0, 1.5*s(w*t + .6), 1.0*s(w*t)], cab=[2.0*s(w*t + .5), k(t, (0, 0), (1.0, 3), (1.7, 9), (2.7, -8), (3.6, -1), (4, 0)), 2.2*s(w*t + 2)])
        v['ojR'] = mira((0, (0, 0)), (.35, (30, 16)), (1.05, (-26, -5)), (1.75, (-8, 18)), (2.35, (22, 0)), (3.05, (0, -14)), (3.80, (0, 0))); v['ojL'] = mira((0, (0, 0)), (.62, (-28, 10)), (1.40, (18, -10)), (2.05, (30, 3)), (2.85, (-22, 12)), (3.55, (0, 0)))
        v['par'] = [1 - g(t, 1.32), 1.0]; v['parL'] = [1 - g(t, 2.62), 1.0]; v['len'] = .55*g(t, .74, .07, .06, .12); v['lob'] = [14*g(t, .52, .08, .05, .2) + 4*s(w*t), 16*g(t, 2.12, .08, .05, .2) - 4*s(w*t)]; v['ceja'] = [.25*P(t, .30, .45, .90, 1.05), 0]
        v.update(riza=1 + .045*s(w*t), lado=3.5*s(w*t + 1), onda=2.0, fase=w*t, punta=16*g(t, 1.92, .12, .05, .25)); v['man'][0] = .35*(g(t, 3.02, .05, .02, .07) + g(t, 3.20, .05, .02, .07) + g(t, 3.38, .05, .02, .07))
    elif c == 'vigilancia':
        a = P(t, .10, .42, 2.75, 3.15); v.update(tor=[0, .030*a, -.010*a], pec=[-7*a, 0, 0], cue=[-6*a, 0, 0], cab=[2*a, k(t, (0, 0), (.5, -16), (1.3, -12), (1.7, 18), (2.4, 14), (2.7, 0), (3.2, 0)), 0], lob=[26*a, 26*a], ceja=[.5*a, .25*a], inf=.4*a, ala=5*a, riza=1 + .06*a, alza=6*a, onda=1.5, fase=5*t)
        v['ojR'] = mira((0, (0, 0)), (.30, (-34, 4)), (.85, (30, 14)), (1.35, (-10, -6)), (1.80, (-38, 8)), (2.38, (26, 0)), (2.95, (0, 0))); v['ojL'] = mira((0, (0, 0)), (.42, (28, 10)), (.98, (-36, 2)), (1.52, (24, 16)), (2.05, (-20, -4)), (2.38, (26, 0)), (2.95, (0, 0))); v['par'] = [1 + .10*a - g(t, 2.62), 1.0]
        for i in range(3): v['pies'][BR] = (0, .055*P(t, .55, .75, 1.35, 1.55), .03*P(t, .55, .75, 1.35, 1.55), 30*P(t, .55, .75, 1.35, 1.55))          # una mano en el aire, atenta
    elif c == 'caminar':
        me = s(2*w*t - .5); trote(v, t, T, .62, .39, .055, {BR: 0, ML: .04, BL: .5, MR: .54}); v.update(tor=[.016*s(w*t + 1.2), .010*s(2*w*t + .4), .030*me], gir=[1.5*s(2*w*t), 0, 3.0*s(w*t + 1.0)], pec=[0, 7*s(w*t), -2*s(w*t)], cad=[0, -7*s(w*t), 2*s(w*t)], cue=[0, -4*s(w*t), 0], cab=[-3 + 4.5*s(2*w*t + .9), -3*s(w*t), -2.5*s(w*t + 1)], inf=.5 + .3*s(2*w*t), lob=[8*s(2*w*t), 8*s(2*w*t + .6)], lado=9*s(w*t + .8), riza=1 + .05*s(2*w*t), onda=3.0, fase=w*t)
        v['ojR'] = [14*s(w*t), 5*s(2*w*t)]; v['ojL'] = [-14*s(w*t), 5*s(2*w*t + 1)]
    elif c == 'correr':
        trote(v, t, T, .42, .46, .085, {BR: 0, ML: .03, BL: .5, MR: .53}); v.update(tor=[0, .018 + .026*s(2*w*t + .5), .02], gir=[5 + 2*s(2*w*t + 1.5), 0, 3.5*s(w*t)], pec=[0, 10*s(w*t), 0], cad=[0, -10*s(w*t), 0], cue=[-5, -5*s(w*t), 0], cab=[-6 + 3*s(2*w*t + 2.2), -4*s(w*t), 0], boca=9 + 3*s(2*w*t), len=.95, lob=[-22 + 8*s(2*w*t), -22 + 8*s(2*w*t + .7)], alza=-14, riza=.72 + .04*s(2*w*t), lado=8*s(w*t + .9), onda=5.0, fase=2*w*t, inf=.5 + .5*s(2*w*t), salta=.012*(1 + s(2*w*t + .2)), som=[-5 + 3*s(2*w*t + 2), 0, 0], ceja=[.35, 0]); dos((22 + 4*s(2*w*t), 0))
    elif c == 'sprint':
        trote(v, t, T, .32, .52, .11, {BR: .06, BL: 0, MR: .52, ML: .46}); f = s(w*t + .8); v.update(tor=[0, .010 + .040*s(w*t + 2.4), .02], gir=[4 + 7*s(w*t + 1.1), 0, 0], pec=[-9*f, 0, 0], cad=[11*f, 0, 0], cue=[-6 + 5*f, 0, 0], cab=[-7 - 5*s(w*t + 1.1), 0, 0], boca=13 + 4*f, len=1.0, lob=[-34 + 6*f, -34 + 6*f], alza=-26, riza=.40 + .05*f, onda=7.0, fase=w*t, inf=.5 + .5*f, salta=.020*(1 + s(w*t)), som=[-10 + 4*f, 0, 0], ala=7, par=[.86, .80], ladeo=.10, ceja=[.05, .4]); dos((30, 2))
    elif c == 'salto':
        ag = P(t, .02, .20, .24, .32); ai = P(t, .27, .38, .60, .76); at = P(t, .72, .80, .84, 1.05); y = max(0, 1 - ((t - .52)/.245)**2)*.50 if .275 < t < .765 else 0; v.update(tor=[0, y - .085*ag - .080*at, -.03*ag + .02*at], gir=[k(t, (0, 0), (.20, 6), (.36, -20), (.55, -4), (.74, 14), (.84, 5), (1.1, 0)), 0, 0], cue=[-6*ai + 5*at, 0, 0], cab=[-8*ag - 4*ai + 8*at, 0, 0], boca=16*ai, len=.5*ai, lob=[40*ai - 20*at, 40*ai - 20*at], riza=1 - .45*ai + .12*at, alza=-16*ai + 8*ag, inf=.7*ag, salta=.055*P(t, .40, .60, .70, .80), som=[8*ai, 0, 0], ala=14*P(t, .50, .66, .74, .84), par=[1 + .15*ai - .75*at, 1 - .3*at], ceja=[.6*ai, 0]); dos((20*ai + 10*ag, 8*ag - 14*ai))
        if y > 0: a = max(0, min(1, y/.25)); [v['pies'].__setitem__(h, (0, y*.86 + .02*a, (.10 if h in (BR, BL) else -.10)*a, (28 if h in (BR, BL) else -10)*a)) for h in (BR, BL, MR, ML)]; v['man'] = [.8*a]*4
    elif c == 'recibir_golpe':
        a = P(t, .02, .09, .20, .55); v.update(tor=[0, -.015*a, -.075*a], gir=[-9*a, 4*golpe(t, .06, 24, 8), 5*golpe(t, .06, 26, 8)], cue=[-10*a, 0, 0], cab=[-10*a, 10*golpe(t, .08, 24, 7), 9*golpe(t, .08, 24, 7)], boca=15*a, len=.6*a, par=[1 - .85*P(t, .03, .08, .16, .30), 1 - .6*a], ladeo=-.25*a, ceja=[.2*a, -.9*a], lob=[-30*a, 34*a], salta=.05*P(t, .05, .14, .18, .30), som=[-14*a, 6*golpe(t, .1, 22, 6), 10*golpe(t, .1, 22, 6)], riza=1 + .14*a, lado=16*golpe(t, .08, 20, 5), cre=.7*a); v['ojR'] = [-20*a, 14*a]; v['ojL'] = [24*a, -12*a]
        v['pies'][BR] = (0, .05*P(t, .05, .12, .20, .30), -.05*a, 0); v['pies'][BL] = (0, 0, 0, 0)
    elif c in ('ko', 'levantarse'):
        if c == 'ko': u = suave((t - .62)/.40)**1.4; tam = P(t, .0, .10, .30, .62); fl = suave((t - .10)/.45); d = u; gol = golpe(t, 1.02, 20, 7)
        else: u = 1 - suave((t - .45)/.55); tam = P(t, .95, 1.10, 1.25, 1.6); fl = 1 - suave((t - .35)/.60); d = u; gol = 0
        v.update(tor=[.10*d + .02*tam*s(t*13), -.205*d - .05*fl*(1 - d) + .012*abs(gol), -.02*d], gir=[-4*tam*s(t*11), 0, -74*d + 6*tam*s(t*13) + 5*gol], cue=[6*fl, -8*d, 10*d], cab=[10*fl - 6*d + 5*gol, 5*tam*s(t*9), 16*d], boca=8*fl + 7*d, len=.9*d, lob=[-34*fl, -30*fl], alza=-34*d, riza=1 - .52*d, onda=2*d, fase=t*3, lado=-20*d, som=[16*d, 0, 22*d + 4*gol], salta=.02*d, cre=-.6*d, inf=.35*d*(.5 + .5*s(t*3.2)))
        ce = suave((t - .55)/.35) if c == 'ko' else 1 - suave((t - .22)/.20) + .9*g(t, .62) + .9*g(t, 1.28); v['par'] = [1 - 1.02*min(1, ce), 1 - 1.02*min(1, ce)*.9]; v['ceja'] = [.1*fl, -.9*fl]; v['ojR'] = [-14*tam*s(t*10), 20*fl]; v['ojL'] = [14*tam*s(t*10 + 2), 24*fl]
        for h, dx, dy, dz, p in ((BR, -.46, .012, .10, 24), (BL, -.02, .12, .02, 44), (MR, -.50, .016, -.04, 26), (ML, -.05, .12, .07, 50)): v['pies'][h] = (dx*d, dy*d + .10*math.sin(math.pi*d), dz*d, p*d)
        v['rueda'] = -74*d          # queda echado de costado, con las cuatro patas para el mismo lado
        v['man'] = [.5*d]*4
        if c == 'levantarse': e = P(t, 1.08, 1.20, 1.45, 1.75); v['lob'] = [-34*fl + 14*e*s(t*34), -30*fl - 14*e*s(t*34)]; v['cab'][1] += 12*e*s(t*30); v['cab'][2] += 9*e*s(t*30 + 1); v['salta'] = max(v['salta'], .03*e); v['riza'] += .05*e*s(t*22); v['ceja'][0] += .5*P(t, 1.45, 1.6, 1.7, 1.88)
    elif c == 'aturdido':
        v.update(tor=[.032*s(w*t), -.020, .018*math.cos(w*t)], gir=[2*math.cos(w*t), 0, 5*s(w*t)], cue=[4, 0, 3*s(w*t + .5)], cab=[6 + 3*s(w*t + 1), 7*s(w*t + .4), 11*s(w*t + .8)], boca=9 + 2*s(2*w*t), len=.95, par=[.62, .72], ladeo=-.22, ceja=[.15 + .1*s(w*t), -.6], lob=[-26 + 9*s(w*t), -26 - 9*s(w*t)], riza=.86 + .06*s(w*t), lado=14*s(w*t + 1), onda=4.0, fase=w*t, som=[4, 0, 10 + 5*s(w*t + 1)], inf=.5 + .5*s(2*w*t)); v['ojR'] = [30*math.cos(2*w*t), 26*s(2*w*t)]; v['ojL'] = [30*math.cos(-2*w*t + 1), 26*s(-2*w*t + 1)]          # cada ojo da vueltas para su lado
    elif c == 'recuperar_aturdimiento':
        a = 1 - suave((t - .08)/.35); e = P(t, .22, .34, .56, .78); v.update(tor=[.03*a*s(8*t), -.02*a, 0], cab=[6*a, 22*e*s(t*36), 14*e*s(t*36 + 1)], cue=[4*a, 5*e*s(t*36), 0], boca=9*a, len=.95*(1 - suave(t/.2)), par=[1 - .38*a - .9*g(t, .80), 1 - .28*a], ladeo=-.22*a, ceja=[.15*a + .4*P(t, .60, .72, .82, .98), -.6*a], lob=[-26*a + 26*e*s(t*36 + 2), -26*a - 26*e*s(t*36 + 2)], riza=1 - .14*a + .05*e*s(t*30), som=[4*a, 12*e*s(t*36), 10*a], salta=.022*e); v['ojR'] = [28*a*math.cos(9*t), 24*a*s(9*t)]; v['ojL'] = [28*a*math.cos(-9*t + 1), 24*a*s(-9*t + 1)]
    elif c == 'olfatear':          # un camaleón huele con la lengua: la saca, prueba el aire, y lo piensa
        a = P(t, .10, .32, 1.05, 1.38); l = P(t, .30, .36, .44, .52) + P(t, .62, .68, .78, .86); m = P(t, .92, 1.0, 1.16, 1.28); v.update(tor=[0, -.030*a, .045*a], gir=[5*a, 0, 0], cue=[9*a, 0, 0], cab=[4*a, 7*s(t*7)*a, 6*a], boca=5*l + 3*m*abs(s(t*22)), len=1.35*l, lob=[16*a, 16*a], ceja=[.3*a + .3*m, 0], par=[1 - .12*a - g(t, 1.10), 1], riza=1 - .05*a, punta=14*l, inf=.4*a); v['ojR'] = [26*a, -18*a + 34*m]; v['ojL'] = [26*a - 40*m, -18*a + 30*m]
    elif c == 'recoger':          # lo agarra con la lengua
        a = P(t, .06, .26, .50, .78); l = P(t, .30, .37, .40, .52); v.update(tor=[0, -.045*a, .03*a], gir=[9*a, 0, 0], cue=[11*a, 0, 0], cab=[7*a, 0, 0], boca=17*P(t, .24, .33, .48, .56) + 5*P(t, .60, .68, .74, .86), len=1.0*P(t, .26, .30, .5, .54), tiro=.040*l, gar=.45*P(t, .66, .74, .80, .95), par=[1 - .8*g(t, .72, .08, .05, .12), 1 - .5*P(t, .6, .7, .85, 1.0)], lob=[10*a, 10*a], ceja=[.35*P(t, .6, .72, .9, 1.05), 0], riza=1 + .05*a); dos((30*a, -26*a))
    elif c in ('victoria', 'alegria'):
        if c == 'victoria':          # se para en dos patas, saluda con el sombrero y hace una reverencia
            a = P(t, .10, .42, 1.18, 1.46); b = P(t, 1.36, 1.56, 1.78, 2.10); v.update(tor=[0, .125*a - .055*b, -.115*a + .02*b], gir=[-50*a + 11*b, 0, 3*s(t*9)*a], cue=[20*a + 9*b, 0, 0], cab=[15*a + 10*b, 6*s(t*8)*a, 5*s(t*8 + 1)*a], boca=13*a, len=.25*a, par=[1 - .10*a - .7*b, 1 - 1.10*max(a, b)], ceja=[.6*max(a, b), 0], lob=[34*a, 34*a], salta=.115*P(t, .34, .52, 1.02, 1.22) , som=[-6*a, 0, 16*P(t, .40, .55, 1.0, 1.2)*s(t*10)], alza=26*a, riza=1 + .08*s(t*12)*a - .10*b, lado=8*s(t*12)*a, inf=.5*a, cre=.6*a); dos((22*a, -6*a))
            v['aire'][BR] = (a, (.17 + .05*s(t*20), .56, .13), (-75, 0, -20 - 16*s(t*20))); v['aire'][BL] = (a, (.06, .20 + .02*s(t*18 + 1), .27), (-30, 0, 20)); v['man'] = [.9*a, .9*a, .2*a, .2*a]
        else:          # el bailecito: cola y cabeza para lados contrarios, y una vuelta de Chispa
            a = P(t, .08, .28, 1.70, 2.05); q = 15.7; z = s(t*q); v.update(tor=[.030*a*z, .018*a*abs(math.cos(t*q)), 0], gir=[0, 0, 5*a*z], pec=[0, 11*a*z, 0], cad=[0, -13*a*z, 0], cue=[-4*a, 6*a*z, 0], cab=[-5*a, 0, 11*a*z], boca=12*a + 2*a*s(t*31), len=.45*a, par=[1 - .08*a, 1 - 1.16*a], ceja=[.75*a, -.1*a], lob=[a*(18 + 22*s(t*q + 1)), a*(18 - 22*s(t*q + 1))], riza=1 + .10*a*s(t*q + .6), lado=18*a*s(t*q + 1.2), onda=5*a, fase=t*q, salta=.022*a*abs(z), som=[0, 0, -8*a*z], inf=.5*a); dos((16*a, 6*a))
            f = s(t*q); v['pies'][BR] = (0, .055*a*max(0, f), 0, 24*a*max(0, f)); v['pies'][BL] = (0, .055*a*max(0, -f), 0, 24*a*max(0, -f)); v['man'] = [.6*a*max(0, f), .6*a*max(0, -f), 0, 0]
    elif c == 'enojo':          # se infla, se balancea y muestra los colores: así pelean los camaleones
        a = P(t, .08, .34, 1.62, 1.92); b = P(t, .74, .84, 1.12, 1.30); z = s(t*9.5); v.update(tor=[.030*a*z*(1 - b), .022*a, -.03*a + .055*b], gir=[-4*a + 9*b, 0, 4*a*z*(1 - b)], cue=[-9*a + 8*b, 0, 0], cab=[8*a - 6*b + 1.5*b*s(t*46), 0, 3*a*z], boca=4*a + 21*b, len=.2*b, gar=.95*a, inf=1.0*a, par=[1 - .42*a, 1 - .32*a], ladeo=.42*a, ceja=[-.35*a, 1.0*a], lob=[44*a + 5*b*s(t*50), 44*a + 5*b*s(t*50 + 1)], cre=1.0*a, riza=1 + .10*a, alza=8*a, lado=8*a*s(t*9.5 + 1), onda=2*a, fase=t*9.5, salta=.025*b, ala=-9*a); dos((30*a, -5*a))
        if .30 < t < .74: v['pies'][BR] = (0, .045*abs(s((t - .30)*14.3)), 0, 0)          # golpea el suelo con la mano
    elif c == 'miedo':          # se queda tieso, se achata, y mira con un ojo mientras se tapa con el sombrero
        a = P(t, .04, .20, 1.75, 2.10); tem = a*s(t*60); v.update(tor=[.0045*tem, -.105*a, -.045*a], gir=[3*a, 0, 0], cue=[10*a, 0, 0], cab=[13*a, 1.2*tem, 0], boca=2.5*a + 1.2*a*abs(s(t*46)), par=[1 + .20*a - .9*g(t, 1.02, .05, .02, .08), 1 + .10*a], ladeo=-.24*a, ceja=[.55*a, -1.0*a], lob=[-38*a, -38*a], cre=-.8*a, riza=1 + .22*a, alza=-20*a, lado=22*a, som=[15*a, 1.5*tem, 0], ala=-15*a, inf=.3*a*(.5 + .5*s(t*15))); v['ojR'] = list(np.array(tiron(t, (0, (0, 0)), (.18, (26, 22)), (.70, (-30, 10)), (1.25, (28, 16)), (1.85, (0, 0))))); v['ojL'] = list(np.array(tiron(t, (0, (0, 0)), (.18, (26, 22)), (.95, (-30, 6)), (1.45, (28, 18)), (1.85, (0, 0)))))
        for h, q in ((BR, 1), (BL, -1)): v['pies'][h] = (-q*.045*a, 0, .02*a, 0)
    elif c == 'tristeza':
        a = P(t, .15, .65, 1.85, 2.3); so = P(t, .80, 1.10, 1.25, 1.70); v.update(tor=[0, -.045*a + .012*so, 0], gir=[4*a, 0, 0], cue=[14*a - 4*so, 0, 0], cab=[14*a - 4*so, 0, 7*a], par=[1 - .40*a - .5*g(t, 1.32, .18, .10, .26), 1 - .08*a], ladeo=-.36*a, ceja=[.25*a, -1.0*a], boca=1.5*so, gar=.35*so, inf=.9*so, lob=[-40*a, -40*a], cre=-1.0*a, riza=1 - .24*a, alza=-22*a, som=[10*a, 0, 0], ala=-14*a); dos((16*a, -20*a)); v['ojR'][0] -= 26*P(t, 1.45, 1.55, 1.85, 1.95)
    elif c == 'curiosidad':          # ladea la cabeza y mira lo mismo con un ojo primero y con el otro después
        a = P(t, .10, .40, 1.80, 2.12); m = suave((t - 1.02)/.22); v.update(tor=[0, .008*a, .030*a], cue=[-3*a, 0, 0], cab=[-2*a, (24 - 48*m)*a, (19 - 38*m)*a], lob=[a*(34*(1 - m) - 10*m), a*(34*m - 10*(1 - m))], ceja=[.45*a, 0], par=[1 + .12*a - g(t, 1.10), 1], boca=2*a, riza=1 + .07*a*s(t*5), punta=12*a*s(t*5 + 1), ala=5*a); v['ojR'] = [a*(-20*(1 - m) + 30*m), 4*a]; v['ojL'] = [a*(30*(1 - m) - 20*m), 4*a]
        v['pies'][BL] = (0, .06*P(t, .30, .45, 1.6, 1.8), .02, 34*P(t, .30, .45, 1.6, 1.8))
    elif c == 'sorpresa':
        a = P(t, .08, .17, .70, 1.12); v.update(tor=[0, .042*P(t, .08, .17, .30, .50) + .012*a, -.05*a], gir=[-7*a, 0, 0], cue=[-9*a, 0, 0], cab=[-5*a, 0, 0], boca=20*P(t, .10, .20, .62, .95), len=.3*a, par=[1 + .30*a - .9*g(t, .07, .04, .02, .05), 1 + .18*a], ceja=[1.0*a, -.2*a], lob=[56*a, 56*a], cre=1.0*a, riza=1 - .22*P(t, .08, .18, .35, .8), alza=10*a, salta=.105*P(t, .10, .24, .32, .56), som=[0, 0, 7*golpe(t, .52, 24, 7)], ala=18*P(t, .18, .28, .40, .60), inf=.8*a); v['ojR'] = [28*a, 10*a]; v['ojL'] = [28*a, 10*a]
        for h in (BR, BL): v['pies'][h] = (0, .06*P(t, .08, .16, .26, .40), -.02*a, 0)
    elif c in ('dormir', 'despertar'):
        e = 1.0 if c == 'dormir' else 1 - suave((t - .42)/.60); r = .5 - .5*math.cos(w*t) if c == 'dormir' else 0; bo = P(t, .30, .56, .80, 1.05) if c == 'despertar' else 0; es = P(t, 1.02, 1.26, 1.42, 1.72) if c == 'despertar' else 0
        v.update(tor=[0, -.196*e + .006*r - .03*es, .02*e - .07*es], gir=[2*e + 9*es, 0, 0], cue=[34*e - 12*es, 6*e, 0], cab=[-6*e - 9*bo - 10*es, 5*e, 7*e], par=[(1 - e) - .7*g(t, 1.0)*(c != 'dormir'), (1 - e)] if c == 'despertar' else [-.02, -.02], ceja=[-.10*e + .5*bo, -.3*bo], boca=2*r + 23*bo + 6*es, len=.10*e + .75*bo, gar=.16*r + .2*bo, inf=1.0*r + .9*bo, lob=[-36*e + 26*es, -36*e + 26*es], cre=-1.0*e + .6*es, riza=1 + .10*e + .015*r - .30*es, alza=-34*e + 12*es, lado=30*e, som=[17*e, 0, 6*e], ala=-10*e, onda=2*es, fase=5*t)
        for h, dx, dz in ((BR, .075, .055), (BL, -.075, .055), (MR, .065, .045), (ML, -.065, .045)): v['pies'][h] = (dx*e, 0, dz*e + (.09*es if h in (BR, BL) else 0), 0)
        if c == 'dormir': dos((10, -16))
    elif c == 'afecto':          # se frota, se pone colorado y enrosca la cola
        a = P(t, .20, .50, 1.65, 2.05); v.update(tor=[.022*a*s(t*7), .012*a, .055*a], gir=[-3*a, 0, 5*a*s(t*7)], cue=[-5*a, 7*a*s(t*7 + .4), 0], cab=[-6*a, 9*a*s(t*7 + .8), 15*a*s(t*7 + .8)], par=[1 - .42*a, 1 - 1.02*a], ceja=[.5*a, -.3*a], boca=4*a, lob=[a*(6 + 16*s(t*7 + 1)), a*(6 - 16*s(t*7 + 1))], riza=1 + .14*a, alza=9*a, lado=12*a*s(t*7 + 1.5), punta=10*a*s(t*14), inf=.6*P(t, .5, .9, 1.1, 1.5), len=.35*P(t, 1.05, 1.15, 1.25, 1.40)); dos((24*a, 9*a))
    elif c == 'lenguetazo':          # los dos ojos se ponen de acuerdo, y ¡zas!
        a = P(t, .04, .22, .50, .80); z = P(t, .315, .375, .425, .56); q = P(t, .60, .68, .74, .88); v.update(tor=[0, -.022*a, k(t, (0, 0), (.24, -.075), (.34, .055), (.44, .045), (.62, -.045), (.80, 0), (1, 0))], gir=[k(t, (0, 0), (.24, -5), (.35, 4), (.6, -4), (.85, 0), (1, 0)), 0, 0], cue=[k(t, (0, 0), (.24, -11), (.34, 7), (.46, 5), (.60, -8), (.85, 0), (1, 0)), 0, 0], cab=[k(t, (0, 0), (.24, 6), (.34, -7), (.46, -5), (.60, 5), (.72, 9), (.88, 0), (1, 0)), 0, 0], boca=k(t, (0, 0), (.16, 2), (.29, 21), (.44, 23), (.56, 17), (.63, 1), (.70, 3), (.78, 0), (1, 0)), len=P(t, .22, .30, .56, .60), tiro=z, comba=.10*s(t*70)*P(t, .42, .44, .50, .56), gar=.75*q, par=[1 - .22*a - .9*P(t, .60, .66, .74, .84), 1 - .20*a - .6*q], ladeo=.20*a, ceja=[-.15*a + .4*P(t, .74, .82, .90, 1.0), .6*a], lob=[20*a, 20*a], riza=1 + .10*a - .24*P(t, .33, .40, .46, .7), cre=.4*a, som=[k(t, (0, 0), (.36, 5), (.60, -9), (.8, 0), (1, 0)), 0, 0], salta=.02*P(t, .55, .62, .66, .76)); dos((36*a, -4*a))
    elif c in ('escupo_1', 'escupo_2'):          # ¡ptui!: se le infla un cachete, escupe y se queda mirando dónde cayó
        q = 1 if c == 'escupo_1' else -1; a = P(t, .0, .16, .19, .27); f = P(t, .20, .25, .31, .46); h = P(t, .44, .54, .58, .70); v.update(tor=[-.012*q*a, .022*a - .020*f, k(t, (0, 0), (.18, -.055), (.26, .060), (.40, .012), (T, 0))], gir=[k(t, (0, 0), (.18, -7), (.26, 6), (.42, -2), (T, 0)), 0, -3*q*a + 3*q*f], pec=[-3*a, 3*q*a, 0], cue=[k(t, (0, 0), (.18, -10), (.26, 13), (.40, 2), (T, 0)), -5*q*a + 4*q*f, 0], cab=[k(t, (0, 0), (.18, -12), (.26, 5), (.42, -5), (T, 0)), -11*q*a + 6*q*f, 14*q*a - 11*q*f - 7*q*h],
            boca=17*f + 2*h, len=.55*P(t, .24, .28, .34, .44) + .45*h, gar=1.05*a, inf=.5*a, par=[1 + .10*a - .80*P(t, .21, .25, .29, .38), 1 - .55*f], ladeo=.12*a + .16*f, ceja=[.3*a + .5*h, .45*a + .4*f - .3*h], lob=[26*a - 34*f + 8*h, 26*a - 34*f + 8*h], cre=.6*f, riza=1 + .09*a - .15*f, alza=9*a - 5*f, lado=8*q*a - 8*q*f, onda=1.5*a, fase=t*20, som=[-7*a + 11*f, 0, -6*q*a + 9*q*f], salta=.030*P(t, .23, .29, .34, .46), ala=9*f); dos((30*P(t, .03, .14, .40, .62), -5*a + 4*f))
    elif c == 'brasa':          # fuego: se le infla la garganta como un fuelle y lo escupe
        a = P(t, .30, .74, .80, .90); f = P(t, .86, .905, 1.00, 1.16); h = P(t, 1.20, 1.25, 1.27, 1.36); v.update(tor=[0, .050*a - .035*f, k(t, (0, 0), (.80, -.075), (.90, .075), (1.05, .035), (1.3, 0), (1.5, 0))], gir=[k(t, (0, 0), (.80, -12), (.90, 8), (1.10, 1), (1.5, 0)), 0, 0], pec=[-5*a, 0, 0], cue=[k(t, (0, 0), (.78, -14), (.90, 13), (1.05, 5), (1.3, 0), (1.5, 0)) - 6*h, 0, 0], cab=[k(t, (0, 0), (.30, 5), (.78, -15), (.90, -9), (1.05, -3), (1.3, 0), (1.5, 0)) - 7*h, 0, 0], boca=28*f + 11*h, gar=1.35*a + .15*P(t, .1, .3, .4, .5), inf=1.2*a, par=[1 + .12*a - .55*f - .8*g(t, 1.42, .06, .02, .06), 1 - .35*f], ladeo=.24*f + .12*a, ceja=[.35*a - .2*f + .4*h, .5*a + .4*f - .5*h], lob=[30*a - 26*f, 30*a - 26*f], cre=.9*P(t, .3, .7, .95, 1.2), riza=1 + .12*a - .18*f, alza=12*a, onda=2*a, fase=t*24, som=[-6*a + 13*f, 0, 0], salta=.045*P(t, .88, .95, 1.0, 1.12) + .02*h, ala=12*f); dos((30*P(t, .5, .7, 1.05, 1.25), 0)); v['ojR'][1] += 16*P(t, .10, .22, .40, .5); v['ojL'][0] -= 24*P(t, .10, .22, .40, .5)
    elif c == 'copo':          # hielo: la cola toma vuelo como quien lanza un disco, lo sigue con los ojos y lo espera con la mano estirada
        a = P(t, .20, .62, .70, .82); f = P(t, .74, .84, .98, 1.25); z = P(t, 1.42, 1.64, 2.32, 2.54); y = P(t, 1.92, 2.05, 2.34, 2.52); gi = k(t, (0, 0), (.62, -26), (.70, -27), (.86, 34), (1.02, 24), (1.35, 4), (1.6, 0), (2.6, 0)); v.update(tor=[0, -.030*a + .015*f - .012*golpe(t, 1.80, 20, 7), .02*f - .03*a], gir=[-4*z, gi*.42, k(t, (0, 0), (.65, 5), (.86, -7), (1.2, 0), (2.6, 0)) - 3*z], pec=[0, gi*.45, 0], cad=[0, gi*.70, 0], cue=[-3*z, -gi*.45, 0], cab=[-3*f - 2*z + 7*y, -gi*.75 + 6*z, 7*z], boca=8*f + 9*z - 4*y, len=.3*z, par=[1 - .10*a + .08*z - .3*y, 1 - .12*a - .9*y], ladeo=.18*a, ceja=[.5*z + .1*f, .5*a - .2*z], lob=[24*a + 14*f + 30*z, 24*a + 14*f + 30*z], cre=.4*a, alza=16*a + 34*f, lado=k(t, (0, 0), (.62, 62), (.70, 66), (.84, -58), (1.0, -50), (1.35, -8), (1.6, 0), (2.6, 0)), riza=1 + .10*a - .52*P(t, .74, .84, .92, 1.25) + .06*z*s(t*9), onda=2, fase=t*8, som=[0, 0, -.25*gi], salta=.015*f + .02*y, inf=.5*a); dos((30*P(t, .5, .75, 2.30, 2.50), 5*z))
        v['aire'][BR] = (z, (.27, .41, .23), (-62, 12, 0)); v['man'][0] = 1.0*z
    elif c == 'centella':          # rayo: se le para la cresta, la cola pasa por encima de la cabeza como un escorpión, y suelta
        a = P(t, .18, .62, .74, .80); f = P(t, .755, .80, .90, 1.15); tem = P(t, .30, .60, .76, .80)*s(t*88); h = P(t, .95, 1.05, 1.2, 1.42); v.update(tor=[.0035*tem, -.060*a - .02*f, -.02*a + .045*f], gir=[6*a + 4*f, 0, .5*tem], pec=[4*a, 0, 0], cad=[-8*a - 4*f, 0, 0], cue=[-8*a - 2*f, 0, 0], cab=[-5*a + 6*f + 1.0*tem, 0, 13*golpe(t, .92, 32, 6)], boca=5*a + 13*f, par=[1 + .16*a - .85*P(t, .77, .80, .84, .95), 1 - .4*f], ladeo=.24*a, ceja=[.45*a, .55*a], lob=[52*a + 4*tem, 52*a - 4*tem], cre=1.0*P(t, .18, .5, 1.0, 1.35), alza=k(t, (0, 0), (.62, 62), (.74, 66), (.80, 88), (1.0, 70), (1.4, 0), (1.5, 0)), riza=k(t, (0, 1), (.62, .42), (.74, .38), (.80, .26), (1.0, .45), (1.4, 1), (1.5, 1)), punta=10*f, onda=1.2*a, fase=t*60, salta=.030*a + .05*f, som=[2*tem, 0, 2*tem], ala=14*a, inf=.6*a); dos((32*P(t, .45, .7, 1.0, 1.2), 2)); v['ojR'][0] -= 20*h*s(t*16); v['ojL'][0] += 20*h*s(t*16)
    elif c == 'prisma':          # los tres juntos: se para en dos patas y levanta el báculo
        a = P(t, .10, .62, 2.70, 3.10); b = P(t, 1.24, 1.32, 2.62, 2.78); car = P(t, .40, 1.05, 1.22, 1.30); tem = (b + .5*car)*s(t*74); fi = P(t, 2.82, 3.0, 3.14, 3.36); v.update(tor=[.003*tem, .130*a - .030*fi, -.115*a - .035*b + .02*car], gir=[-52*a + 5*b - 4*car + 5*fi, 0, 0], pec=[-6*car + 4*b, 0, 0], cue=[20*a - 2*car + 3*b, 0, 0], cab=[19*a - 3*car + 5*b + .7*tem, 0, 8*golpe(t, 2.92, 18, 4)], boca=9*car + 21*b + 9*fi, len=.6*fi, par=[1 + .10*car - .42*b - .5*fi, 1 - .38*b - .6*fi], ladeo=.26*b, ceja=[.5*car - .1*b + .3*fi, .75*b + .3*car - .6*fi], lob=[a*30 + 26*b + 4*tem, a*30 + 26*b - 4*tem], cre=1.0*a, alza=54*a + 5*b, riza=1 - .30*a - .04*b, punta=-8*a, onda=1.2*b, fase=t*50, salta=.060*car + .115*b + .010*tem*b, som=[-8*b + 3*fi, 0, 1.4*tem], ala=18*b + 8*car, inf=.9*car + .4*b); dos((26*a, -8*a)); v['gira'] = t/T + 1.5*suave((t - .4)/1.0) + 5*max(0, min(1, (t - 1.2)/1.5))
        ab = 1.0*car + 1.0*b; v['aire'][BR] = (a, (.15 - .06*car + .07*b, .30 + .05*car + .012*tem, .20 + .03*car + .10*b), (-60, 25 + 20*car, -25)); v['aire'][BL] = (a, (.15 - .06*car + .07*b, .30 + .05*car - .012*tem, .20 + .03*car + .10*b), (-60, -25 - 20*car, 25)); v['man'] = [1.0*a, 1.0*a, .3*a, .3*a]
    elif c == 'camuflaje':          # un ojo para cada lado, dice chao con la mano, y desaparece
        a = P(t, .05, .25, 1.4, 1.9); d = P(t, .36, .50, .86, 1.02); v.update(tor=[0, -.060*a, -.02*a], cue=[5*a, 0, 0], cab=[3*a, 8*P(t, .1, .2, .3, .4) - 8*P(t, .25, .35, .42, .5), 5*d], par=[1 - .15*a - .9*g(t, .52, .06, .04, .10), 1 - .5*a], ceja=[.3*a, .2*a], lob=[-10*a, -10*a], cre=-.5*a, riza=1 + .16*a, alza=-10*a, som=[6*a, 0, 0], ala=-7*a, boca=2.5*d); v['ojR'] = mira((0, (0, 0)), (.10, (-36, 6)), (.36, (30, 4)), (.72, (-18, 14)), (1.05, (24, -6))); v['ojL'] = mira((0, (0, 0)), (.18, (-36, 0)), (.36, (30, 4)), (.88, (30, 12)), (1.12, (-26, 4)))
        v['aire'][BR] = (d, (.16 + .035*s(t*30), .34, .24), (-72, 12, -10 - 20*s(t*30))); v['man'][0] = .9*d
    elif c == 'reaparecer':          # ¡tará!
        a = P(t, .05, .24, .72, 1.04); v.update(tor=[0, .125*a - .03*P(t, .0, .05, .08, .14), -.110*a], gir=[-48*a, 0, 0], cue=[19*a, 0, 0], cab=[16*a, 0, 7*a*s(t*9)], boca=17*a, len=.2*a, par=[1 + .10*a, 1 - .75*a], ceja=[.9*a, 0], lob=[54*a, 54*a], cre=.9*a, alza=36*a, riza=1 - .10*a, salta=.10*P(t, .12, .28, .40, .58), ala=14*a, som=[0, 0, 7*golpe(t, .52, 22, 6)]); dos((24*a, -4*a)); v['aire'][BR] = (a, (.25, .43, .20), (-70, 40, -45)); v['aire'][BL] = (a, (.25, .43, .20), (-70, -40, 45)); v['man'] = [1.0*a, 1.0*a, 0, 0]
    elif c == 'estornudo':          # ah... ah... ¡chís!, y se queda del color que le tocó
        i1, i2, i3 = P(t, .18, .32, .36, .46), P(t, .46, .62, .66, .74), P(t, .74, .92, .97, 1.02); i = .4*i1 + .7*i2 + 1.0*i3; f = P(t, 1.0, 1.045, 1.12, 1.36); ve = P(t, 1.38, 1.52, 1.82, 1.98); v.update(tor=[0, .035*i - .06*f, -.05*i + .07*f], gir=[-6*i + 11*f, 0, 0], cue=[-13*i + 17*f, 0, 0], cab=[-15*i + 16*f - 3*ve, 0, 9*ve], boca=12*i + 22*f, len=.30*f, gar=.5*i, inf=1.2*i, par=[1 - .30*i - 1.0*P(t, .97, 1.02, 1.12, 1.24), 1 - .35*i - .95*P(t, .97, 1.02, 1.12, 1.24) - .5*ve], ladeo=-.22*i - .1*ve, ceja=[.6*i + .4*ve, -.7*i - .5*ve], lob=[18*i - 44*f + 6*ve, 18*i - 44*f + 6*ve], cre=.5*i + .6*f, riza=1 + .10*i - .42*f, alza=10*i, salta=.13*P(t, 1.03, 1.12, 1.16, 1.30), som=[16*f, 0, 9*golpe(t, 1.30, 22, 6)], ala=18*f); dos((k(t, (0, 0), (.15, 40), (.95, 46), (1.05, 40), (1.35, 10), (2, 0)), k(t, (0, 0), (.15, -8), (1.0, -10), (1.3, 0), (2, 0)))); v['ojR'][0] -= 34*ve; v['ojL'][0] -= 34*ve
    elif c == 'antojo':          # Chispa pasa volando. La mira. Se relame. No debe. Casi. Y ella se da cuenta.
        a = P(t, .25, .60, 3.55, 3.95); ac = P(t, .95, 1.70, 1.92, 2.04); ab = P(t, 1.35, 1.80, 1.93, 2.02); u = P(t, 2.06, 2.16, 2.62, 2.78); ve = P(t, 2.05, 2.20, 3.45, 3.80); po = golpe(t, 2.80, 26, 7); v.update(tor=[0, -.030*ac + .01*u, .075*ac - .03*u], gir=[3*ac, 0, 0], cue=[-7*a - 3*ac + 4*ve, 0, 0], cab=[-6*a + 5*ve + 7*po, k(t, (0, 0), (.5, 8), (2.0, 10), (2.2, -20), (2.75, -22), (3.0, -6), (3.6, 0), (4, 0)), 7*a*(1 - ve) - 5*ve + 6*po], boca=26*ab + 2.5*P(t, .70, .78, 1.12, 1.2) + 3*P(t, 2.25, 2.3, 2.6, 2.7), len=.9*P(t, .72, .82, .92, 1.02)*1.0 + .9*P(t, 1.02, 1.10, 1.16, 1.26) + .75*ab, gar=.30*P(t, 1.2, 1.3, 1.36, 1.5), par=[1 + .10*ab - .30*ve - .9*P(t, 2.79, 2.82, 2.92, 3.05), 1 - .75*P(t, 2.95, 3.15, 3.5, 3.8) - .4*P(t, 2.79, 2.82, 2.92, 3.05)], ladeo=-.18*ve, ceja=[.55*a + .3*ab - .2*ve, -.35*ve], lob=[24*ab - 24*ve, 24*ab - 24*ve], riza=1 + .10*a*s(t*4), punta=16*ab*s(t*30), som=[0, 0, 7*po], salta=.03*P(t, 2.80, 2.86, 2.90, 3.0))
        se = np.array((34, 20))*a*(1 - ve) + np.array((-30, 26))*u + np.array((6, 4))*P(t, 2.9, 3.05, 3.4, 3.7); v['ojR'] = list(se + (3*s(t*3), 3*s(t*4))); v['ojL'] = list(se*(1, 1) - (3*s(t*3), 0))
        v['pies'][BR] = (0, .05*P(t, .98, 1.10, 1.22, 1.36), .05*ac, 0); v['pies'][BL] = (0, .05*P(t, 1.36, 1.48, 1.58, 1.70), .05*P(t, 1.36, 1.6, 1.92, 2.04), 0)
    return v


# ------------------------------------------------------------------ Chispa
CH0 = REP['Chispa']
def chispa(c, t, T, W):
    """Dónde anda (en el mundo), cómo va inclinada, hacia dónde mira la cabeza, y cuánta luz. -> P, R, cabeza (grados), escala"""
    s = s_; w = TAU/T; P = pul; ca = W['Cabeza'][1]; Rc = W['Cabeza'][0]; so = W['Sombrero']; pr = W['Prisma'][1]; flota = lambda f=1.0, a=.022: V(a*s(TAU*f*t/T*1 + .5), a*1.1*s(TAU*2*f*t/T), a*s(TAU*f*t/T + 2)); h = [0, 0, 0]; e = 1.0; R = giro(8, 0, 0)
    base = CH0 + (ca - REP['Cabeza'])*.55
    if c == 'idle':
        a = w*t; p = base + V(.055*s(a) - .02, .030*s(2*a + .6), .075*math.cos(a) - .05); R = giro(8, math.degrees(math.atan2(math.cos(a), -s(a)*1.35))*.35, 9*s(a)); h = [6*s(2*a), 26*s(a*2 + 1), 0]
    elif c == 'vigilancia': z = P(t, .25, .55, 2.5, 2.9); p = base + V(.0, .10*z, .05*z) + flota(3, .012); R = giro(4, k(t, (0, 0), (.6, -50), (1.4, 40), (2.4, -20), (3.0, 0), (3.2, 0)), 0)
    elif c == 'caminar': p = base + V(.012*s(w*t), .018*s(2*w*t), -.03 + .02*s(w*t + 1)); R = giro(12, 0, 6*s(w*t))
    elif c in ('correr', 'sprint'): q = 1.0 if c == 'sprint' else .6; p = base + V(-.05*q, .02 + .02*s(w*t), -.13*q + .02*s(w*t + 1)); R = giro(26*q + 6, 0, 8*s(w*t)); h = [-12*q, 0, 0]
    elif c == 'salto': y = W['Cuerpo'][1][1] - REP['Cuerpo'][1]; p = CH0 + V(0, .75*max(0, y) + .02, 0); R = giro(-10*P(t, .3, .4, .5, .6), 0, 0)
    elif c == 'recibir_golpe': a = P(t, .05, .16, .25, .60); p = base + V(.10*a, .12*a, .02*a); R = giro(-20*a, 0, 26*a); h = [0, -40*a, 0]
    elif c in ('ko', 'levantarse'):          # le da una vuelta, se le posa en la nariz y le presta su luz
        na = ca + Rc @ V(0, .195, .43); d = suave((t - .95)/.45) if c == 'ko' else 1 - suave((t - .72)/.40); vu = P(t, .15, .35, .95, 1.35) if c == 'ko' else P(t, .72, .90, 1.3, 1.7); a = t*7.0; ai = V(.05, .95, .32) + V(.24*s(a), .05*s(2*a), .24*math.cos(a)); q = suave((t - .10)/.35) if c == 'ko' else 1 - suave((t - 1.25)/.45); p = (base*(1 - q) + ai*q)*(1 - d) + (na + V(0, .012*abs(s(t*3)), 0))*d; R = entre(giro(8, math.degrees(a + math.pi/2) % 360 if vu > .5 else 0, -16*vu), giro(24, 180, 0), d); h = [18*d, 14*s(t*4)*d, 12*d*s(t*2)]
    elif c in ('aturdido', 'recuperar_aturdimiento'): a = 2*w*t if c == 'aturdido' else 7.8*t; q = 1 if c == 'aturdido' else 1 - suave((t - .15)/.5); o = so[1] + V(0, .22, -.02) + V(.24*s(a), .03*s(2*a), .24*math.cos(a)); p = o*q + base*(1 - q); R = entre(giro(8, 0, 0), ry(a + math.pi/2) @ rz(-.4), q); h = [0, 0, 20*s(a)*q]
    elif c == 'olfatear': a = P(t, .2, .4, 1.0, 1.35); p = base + V(-.06*a, -.05*a, .10*a) + flota(2, .010); R = giro(18*a + 6, -20*a, 0)
    elif c == 'recoger': a = P(t, .1, .3, .6, .9); p = base + V(.03*a, .05*a, -.04*a) + flota(2, .010); R = giro(20*a, -20*a, 0)
    elif c == 'victoria': a = suave((t - .25)/1.1); q = P(t, .25, .45, 1.2, 1.5); o = TAU*2*a; p = base + V(-.30*q + .34*s(o)*q, .24*q + .05*s(o*2)*q, -.10*q + .34*(math.cos(o) - .3)*q); R = giro(8, math.degrees(o + math.pi/2)*q, -22*q)
    elif c == 'alegria': q = P(t, .12, .35, 1.65, 2.0); o = TAU*2*suave((t - .15)/1.7); C0 = so[1] + V(0, .16, -.02); p = base*(1 - q) + (C0 + V(.36*s(o), .10*s(o*3), .36*math.cos(o)))*q; R = entre(giro(8, 0, 0), ry(o + math.pi/2) @ rz(-.5), q)
    elif c == 'enojo': q = P(t, .10, .30, 1.6, 1.9); p = base + V(-.04*q, .02 + .03*q, .10*q) + V(.008*s(t*34), .008*s(t*41), 0)*q; R = giro(20*q, -12*q, 0); h = [-14*q, 0, 0]
    elif c == 'miedo': q = suave((t - .10)/.22)*(1 - suave((t - 1.72)/.30)); o = so[1] + so[0] @ V(.02, .30, -.17); p = base*(1 - q) + (o + V(.003*s(t*66), 0, 0))*q; R = entre(giro(8, 0, 0), giro(10, 0, 0), q); h = [10*q, 30*s(t*5)*q, 0]; e = 1 - .15*q          # se esconde detrás del sombrero
    elif c == 'tristeza': q = P(t, .30, .75, 1.7, 2.2); o = ca + Rc @ V(.33, .13, .30); p = base*(1 - q) + o*q + flota(1, .010); R = giro(10, -46*q, 0); h = [8*q, 0, 16*q]
    elif c == 'curiosidad': m = suave((t - 1.0)/.3); q = P(t, .15, .4, 1.7, 2.1); p = base + V(-.10*q - .42*m*q, .02*q, .16*q) + flota(2, .012); R = giro(8, (-70 + 140*m)*q, 0)
    elif c == 'sorpresa': q = P(t, .08, .18, .5, 1.0); p = base + V(.08*q, .16*q, .03*q); R = giro(-24*q, 0, 14*q)
    elif c == 'dormir': r = .5 - .5*math.cos(w*t); p = so[1] + so[0] @ V(-.185, .040, .125) + V(0, .003*r, 0); R = so[0] @ giro(4, 38, 0); h = [26, 16, 10]
    elif c == 'despertar': q = suave((t - .95)/.45); a_ = so[1] + so[0] @ V(-.185, .040, .125); p = a_*(1 - q) + base*q + V(0, .10*s(math.pi*q), .04*s(math.pi*q)); R = entre(so[0] @ giro(4, 38, 0), giro(8, 0, 0), q); h = [26*(1 - q) - 20*P(t, .85, .95, 1.0, 1.1), 16*(1 - q), 0]
    elif c == 'afecto': q = P(t, .25, .55, 1.6, 2.0); o = ca + Rc @ V(.31, .02, .36); p = base*(1 - q) + o*q + V(0, .008*s(t*14), 0)*q; R = entre(giro(8, 0, 0), giro(6, -110, 0), q); h = [0, 0, 16*s(t*7)*q]
    elif c in ('escupo_1', 'escupo_2'): q = P(t, .18, .26, .34, .62); l_ = 1 if c == 'escupo_1' else -1; p = base + V(.05*q, .05*q, -.05*q); R = giro(-14*q, -20*q, 12*q*l_); h = [0, 24*q, 0]          # Chispa se corre para que no la salpique
    elif c == 'lenguetazo': q = P(t, .20, .32, .50, .85); p = base + V(.06*q, .10*q, -.06*q); R = giro(-12*q, -30*q, 10*q); h = [0, 30*q, 0]
    elif c in ('brasa', 'copo', 'centella'):          # va al prisma, le presta la luz, y vuelve
        q = P(t, .02, .20, .42, .78); o = pr + V(.17, .02, .02); p = base*(1 - q) + o*q + V(0, .05*s(math.pi*min(1, t/.2)), 0)*(t < .2) + flota(3, .010); R = entre(giro(8, 0, 0), giro(0, -96, 0), q); h = [-6*q, 0, 0]
        if c == 'centella': z = P(t, .74, .80, .95, 1.25); p = p + V(.06, .08, 0)*z; R = R @ giro(-20*z, 0, 24*z)
        if c == 'brasa': z = P(t, .88, .96, 1.05, 1.35); p = p + V(.03, .07, -.10)*z; R = R @ giro(-26*z, 0, 0)
    elif c == 'prisma': q = P(t, .15, .55, 2.75, 3.25); o = pr + V(0, .0, -.27); a = t*9*min(1, max(0, (t - .5)/.6)); z = P(t, .5, .9, 1.1, 1.24); p = base*(1 - q) + (o + V(.12*s(a), .08*math.cos(a), 0)*z)*q; R = entre(giro(8, 0, 0), giro(-6, 0, 0), q); e = 1 + .25*P(t, 1.1, 1.3, 2.6, 2.8)
    elif c == 'camuflaje': q = suave((t - .78)/.30); o = so[1] + so[0] @ V(0, .13, -.02); p = base*(1 - q) + o*q + V(0, .12*s(math.pi*q), 0); R = giro(8 + 20*q, 0, 0); h = [0, -40*P(t, .55, .65, .75, .85), 0]; e = 1 - .85*suave((t - .98)/.12)          # se mete al sombrero para no delatarlo
    elif c == 'reaparecer': q = 1 - suave((t - .16)/.30); o = so[1] + so[0] @ V(0, .13, -.02); p = base*(1 - q) + o*q + V(0, .28*s(math.pi*(1 - q)), 0); R = giro(-14*P(t, .2, .3, .5, .7), 720*(1 - q)*(t < .5) % 360, 0); e = 1 - .85*(1 - suave((t - .12)/.12))
    elif c == 'estornudo': q = P(t, 1.02, 1.12, 1.25, 1.75); y = P(t, .3, .6, .9, 1.0); p = base + V(-.05*y + .30*q, .12*q, .05*y + .30*q) + flota(2, .008); R = giro(8, -40*y, 0) @ giro(0, 0, (720*suave((t - 1.02)/.5)) % 360 if 1.02 < t < 1.52 else 0); h = [0, -20*y, 0]
    elif c == 'antojo':          # pasa por delante, se queda flotando frente a su nariz, se da vuelta... y le da un cabezazo
        f0 = REP['Cabeza'] + V(.13, .17, .82); q = suave((t - .10)/.55)*(1 - suave((t - 3.35)/.55)); z = P(t, 2.58, 2.80, 2.82, 3.0); na = ca + Rc @ V(.03, .15, .64); p = CH0*(1 - q) + (f0 + V(.05*s(t*3.1), .022*s(t*4.7), .02*s(t*2.3)))*q; p = p*(1 - z) + na*z; m = suave((t - 1.92)/.10); R = entre(giro(8, 0, 0), entre(giro(6, 60, 0), giro(4 + 16*z, 188, 0), m), q); h = [0, 0, 14*P(t, 2.1, 2.2, 2.5, 2.6)]
    else: p = base
    return p, R, h, e


# ------------------------------------------------------------------ juntar todo
def armar(clip):
    T = DURA[clip]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES; H = C.H; VI = [vida(clip, float(t), T) for t in ts]; ORD = list(H); LOC, OFF, ESC = [], [], []
    def en(q, j, atras):          # el valor de hace un rato (en los bucles da la vuelta)
        x = j - atras/dt; x = x % (n - 1) if bucle else max(0, x); i = int(x); f = x - i; return q[i]*(1 - f) + q[min(i + 1, n - 1)]*f
    giro_y = np.array([v['gir'][1] + v['cad'][1] for v in VI], float); alto = np.array([v['tor'][1] for v in VI], float)
    def mundo(loc, off):
        W = {'Raiz': (np.eye(3), np.zeros(3))}
        for h in ORD[1:]: R, P = W[H[h][1]]; W[h] = (R @ loc.get(h, np.eye(3)), P + R @ (REP[h] - REP[H[h][1]] + off.get(h, 0)))
        return W
    for j, t in enumerate(ts):
        v = VI[j]; loc, off, esc = {}, {}, {}; t = float(t)
        off['Cuerpo'] = np.array(v['tor'], float); loc['Cuerpo'] = giro(*v['gir']); loc['Cadera'] = giro(*v['cad']); loc['Pecho'] = giro(*v['pec']); loc['Cuello'] = giro(*v['cue']); loc['Cabeza'] = giro(*v['cab']); loc['Mandibula'] = rx(math.radians(v['boca']))
        r = v['inf']; esc['Panza'] = (1 + .085*r, 1 + .075*r, 1 + .030*r); g_ = v['gar']; esc['Garganta'] = (1 + .30*g_, 1 + .52*g_, 1 + .26*g_); off['Garganta'] = np.array((0, -.022*g_, .008*g_))
        # la lengua: asomada, sale derecha por encima del labio y se vence; lanzada, se estira en línea recta
        l, z = v['len'], v['tiro']; ab = math.radians(v['boca']); zq = min(1, z*8); Rj = rx(.74*ab); v0 = REP['Lengua'] - REP['Mandibula']; baja = Rj @ v0 - v0; loc['Lengua'] = rx(.74*ab*(1 - zq))          # descansa sobre la mandíbula y baja con ella
        for i, (h, z0) in enumerate(C.LEN):
            u = i/4; fu = u**1.15; L = 2.60*z; off[h] = baja*(1 - zq) + (0, .008*l*(1 - zq) - .050*min(1, ab/.35)*zq, 0) if i == 0 else np.array((0, -.055*l*fu*fu*(1 - min(1, z*8)) + v['comba']*math.sin(math.pi*u)*(z > .01), .165*l*fu*(1 - min(1, z*8)) + (.10 + L)*fu*(z > .001)))
            if 0 < i < 4: q = 1/math.sqrt(1 + 1.3*z); esc[h] = (q, q, 1)
            if i == 4: q = 1 + .45*min(1, z*3); esc[h] = (q, q, q); loc[h] = rx(.55*l*(1 - min(1, z*8)))
        # la cola
        ds = C.LC/C.NB
        for i in range(C.NB):
            q = math.radians(v['alza']) if i == 0 else 0; q += (v['riza'] - 1)/C.CR[int((i + .5)*720/C.NB)]*ds
            if i >= 8: q += math.radians(v['punta'])*(i - 7)/4
            ga = en(giro_y, j, .020*(i + 1)) - en(giro_y, j, .020*i); vy = (en(alto, j, .015*i) - en(alto, j, .015*i + .04))/.04; q += .10*math.tanh(-vy*.75)*(.5 + .5*math.sin(i*.3)); la = math.radians(v['lado'])*(.34 if i == 0 else .06) + math.radians(v['onda']*math.sin(v['fase'] - i*.55)) + math.radians(ga)*1.1; loc[f'Cola_{i + 1}'] = ry(-la) @ rx(q)
        gi = TAU*v['gira']; loc['Prisma'] = ry(gi); loc['Aro'] = ry(-2*gi) if bucle else ry(-2*gi); off['Prisma'] = np.array(v['pri'], float) + (0, .006*s_(TAU*2*t/T), 0)
        # la cara
        for l_, q in (('R', 1), ('L', -1)):
            o = v['oj' + l_]; loc.update({h: d['r'] for h, d in C.torreta(l_, MIRA[0] + o[0], MIRA[1] + o[1]).items()}); a, b = v['parL'] if (l_ == 'L' and v['parL']) else v['par']; loc.update({h: d['r'] for h, d in C.parpados(l_, max(-.03, a), b, v['ladeo']).items()})
            al, enj = v['ceja']; al -= .16*max(0, 1 - max(0, a)); n_ = C.OJO_N*(q, 1, 1); loc['Ceja_' + l_] = eje_giro(n_, q*(.40 if enj < 0 else .34)*enj) @ eje_giro(np.cross(n_, marco(n_, Y)[1]), .085*al); off['Ceja_' + l_] = np.array((0, .009*al*(1.0 if al > 0 else .6) + .006*max(0, enj), .004*enj))
            lo = v['lob'][0 if q > 0 else 1]; loc['Lobulo_' + l_] = ry(-q*math.radians(lo)*.95) @ rz(q*math.radians(lo)*.30); loc['Ala_' + l_] = rz(q*math.radians(v['ala']))
        for i in range(4): cr = v['cre']; esc[f'Cresta_{i + 1}'] = (1, 1 + .62*cr, 1); loc[f'Cresta_{i + 1}'] = rx(math.radians(9*cr))
        loc['Sombrero'] = giro(*v['som']); off['Sombrero'] = C.SOM_N*v['salta']
        # las patas
        W = mundo(loc, off)
        for i, h in enumerate((BR, BL, MR, ML)):
            k_, l_ = h.split('_'); q = 1 if l_ == 'R' else -1; n1, n2, n3, n4, n5 = (f'{x}_{l_}' for x in C.TRAMO[k_]); ho = f'{C.HOM[k_]}_{l_}'; pa = H[ho][1]; Rp, Pp = W[pa]; hp = Pp + Rp @ (REP[n1] - REP[pa]); dx, dy, dz, pi = v['pies'].get(h, (0, 0, 0, 0)); F = REP[n3] + (dx, dy, dz); Rm = rz(math.radians(v['rueda'])) @ rx(math.radians(pi)); u = 0.0
            if h in v['aire']: u, (ax, ay, az), gm = v['aire'][h]; F2 = hp + Rp @ rx(math.radians(-v['gir'][0]*.55)) @ np.array((q*ax, ay - .30, az)); F = F*(1 - u) + F2*u + V(q*.05, 0, .06)*math.sin(math.pi*u); Rm = entre(Rm, giro(*gm), u)
            v1, v2 = REP[n2] - REP[n1], REP[n3] - REP[n2]; rod = hp + Rp @ (v1 + V(q*.10, .02, 0)) if u < .01 else hp + Rp @ (v1*(1 - u) + V(q*.20, -.12, -.10)*u + V(q*.10, 0, 0)); ec = abs(v['rueda'])/74; rod = rod*(1 - ec) + (hp + Rp @ v1 + V(0, .16 if q > 0 else .05, -.14 if k_ == 'Brazo' else .18))*ec; K_, F_ = tramos(hp, F, rod, np.linalg.norm(v1), np.linalg.norm(v2)); R1 = entre(arco(v1, K_ - hp), Rp @ arco(v1, Rp.T @ (K_ - hp)), .5 + .4*u); R2 = arco(R1 @ v2, F_ - K_) @ R1
            Rr = Rp.T @ R1; loc[ho] = entre(np.eye(3), Rr, .5); loc[n1] = loc[ho].T @ Rr; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ Rm; m = v['man'][i]; loc[n4] = rx(-math.radians(26*m)); loc[n5] = rx(math.radians(30*m))
        LOC.append(loc); OFF.append(off); ESC.append(esc)
    WW = [mundo(LOC[j], OFF[j]) for j in range(n)]
    # lo que cuelga llega tarde
    def cuelga(h, d, lg, kk, cc, tope=.7, peso=0.0, solo=None):
        ob = np.array([W[h][1] + uni(W[h][0] @ d + V(0, -peso, 0))*lg for W in WW]); re = resorte(ob, dt, bucle, kk, cc)
        for j, W in enumerate(WW):
            R0 = W[h][0]; a = arco(R0 @ d, re[j] - W[h][1]); an = angulo(a); a = a if an < tope else entre(np.eye(3), a, tope/an)
            if solo is not None: x = a @ (R0 @ d); y = R0.T @ x; y = y*(1, 1, 1); y[0] = solo*max(solo*y[0], solo*d[0] - .02); a = arco(R0 @ d, R0 @ uni(y))          # contra el cuerpo no entra
            LOC[j][h] = W[H[h][1]][0].T @ a @ R0
    for l_, q in (('R', 1), ('L', -1)): cuelga('Lobulo_' + l_ + '_Punta', uni(V(q*.90, .20, -.36)), .22, 420, 19, .6)
    cuelga('Sombrero_2', uni(C.SOM[4] - C.SOM[2]), .20, 460, 21, .40)
    for j in range(n): WW[j] = mundo(LOC[j], OFF[j])
    cuelga('Sombrero_3', uni(C.SOM[6] - C.SOM[4]), .19, 380, 17, .55)
    for j in range(n): WW[j] = mundo(LOC[j], OFF[j])
    ob = np.array([W['Estrella'][1] + V(0, -.24, 0) for W in WW]); re = resorte(ob, dt, bucle, 230, 11)
    for j, W in enumerate(WW): a = arco((0, -1, 0), re[j] - W['Estrella'][1]); an = angulo(a); LOC[j]['Estrella'] = W['Sombrero_3'][0].T @ (a if an < .75 else entre(np.eye(3), a, .75/an))
    for h, q, lg in (('Libro', 1, .11), ('Frascos', -1, .11)):
        ob = np.array([W[h][1] + V(q*.012, -lg, 0) for W in WW]); re = resorte(ob, dt, bucle, 210, 6.5)
        for j, W in enumerate(WW):
            Rb = W['Cuerpo'][0]; dw = uni(re[j] - W[h][1]); al = W[h][1][1]
            if al + dw[1]*.165 < .03: y_ = max(-1, (.03 - al)/.165); ho_ = Rb @ V(0, 0, 1) + .8*V(q, 0, 0)*Rb[0, 0]; ho_[1] = 0; ho_ = uni(ho_); dw = ho_*math.sqrt(max(0, 1 - y_*y_)) + V(0, y_, 0)          # contra el piso se acuesta
            d = Rb.T @ dw; d[0] = q*max(q*d[0], .02) if al > .25 else d[0]; d = uni(d); a = arco(V(q*.108, -1, 0), d); an = angulo(a); LOC[j][h] = a if an < .8 or al < .25 else entre(np.eye(3), a, .8/an)
    WW = [mundo(LOC[j], OFF[j]) for j in range(n)]; out = []
    for j, t in enumerate(ts):
        t = float(t); p = {h: {} for h in ORD}; W = WW[j]
        for h, R in LOC[j].items(): p[h]['r'] = R
        for h, o in OFF[j].items(): p[h]['t'] = o
        for h, e in ESC[j].items(): p[h]['s'] = e
        P, R, h_, e = chispa(clip, t, T, W); p['Chispa'] = dict(r=R, t=P - CH0, s=(e, e, e)); p['Chispa_Cabeza'] = dict(r=giro(*h_)); qui = clip == 'dormir'; al = 4 if qui else 46*s_(TAU*round(12*T)*t/T); ce = 0
        if clip in ('ko', 'levantarse'): po = suave((t - 1.25)/.15) if clip == 'ko' else 1 - suave((t - .70)/.08); al = al*(1 - po) + 6*s_(t*9)*po
        if clip == 'despertar': po = 1 - suave((t - .88)/.08); al = al*(1 - po) + 4*po
        for l_, q in (('R', 1), ('L', -1)): p['Chispa_Ala_' + l_] = dict(r=rz(q*math.radians(al + 6)) @ ry(q*math.radians(38 if qui else 0)))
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
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.RAIZ, 'juego3d/mascotas/cromante/Cromante.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; m = C.construir(); animar(m, solo); otras = [('PielBaja', C.construir(.45))] if not solo else []
    print(m.escribir_suave(sal, fps=FPS, otras=otras), sal, round(time.time() - t, 1), 's')
