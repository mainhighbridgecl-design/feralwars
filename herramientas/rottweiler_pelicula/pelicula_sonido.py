"""El sonido de la película del Rottweiler: fierro contra fierro, el fuelle que respira, su garganta y la música de la fragua.

La música es propia. El yunque lleva el ritmo (tac, tac, TAC), los cornos la melodía y los tambores el paso; en la danza todo va a su pulso, y de noche queda una canción de cuna.
    python3 pelicula_sonido.py pista salida.wav [pelea|vida]        python3 pelicula_sonido.py uno Rabia salida.wav
"""
import math, os, subprocess, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.realpath(__file__)); HERR = os.environ.get('HERR', os.path.dirname(AQUI)); [sys.path.insert(0, q) for q in (os.path.join(HERR, 'audio'), HERR, AQUI)]
import pantera_sonido as PS
from pantera_sonido import *
from sinte import *
import pelicula as V
corta = PS.corta

# ------------------------------------------------------------------------------ fierro, fuego y cuero
@una
def yunque(k=0, seg=1.3, v=1.0):
    """El yunque: agudo, limpio y largo. k sube la nota."""
    f = 905*2**(k/12); return pico(mix(metalico(f, seg, (1, 1.503, 2.41, 3.02, 4.17, 5.63, 7.1), 3.0)*.9, golpe_seco(520, 210, .05, .9, 6500)*.8, metalico(f*3.98, .16, (1, 1.31, 1.77), 16)*.55, pum(170, 70, .12, 900)*.5))*v
@una
def hachazo_s(k=0):
    """El hacha en el saco: el fierro, la madera que se parte y la paja."""
    return pico(np.tanh(mix(pum(132 - 8*(k % 3), 38, .34, 1000)*1.05, golpe_seco(290, 88, .14, .95, 4600)*.9, crac_()*.75, madera(410 + 60*(k % 3), .10)*.5, paja(.22)*.45, metalico(760 + 70*(k % 4), .55, (1, 1.51, 2.4, 3.9), 7)*.42)*1.35))
@una
def tajo_s(k=0): return pico(mix(fuu(.26, 260, 2600 + 300*(k % 3), .72), en(.05, flama())*.55, en(.09, crepitar(.22, 500, 1.0))*.35))
@una
def piso_s(): return pico(np.tanh(mix(PS.pisa_s(1.0)*1.1, pum(74, 24, .8, 420)*.9, en(.05, une_(*[(madera(420 + 190*(i*3 % 5), .06), .045*i, .45) for i in range(7)]))*.4)*1.2))
@una
def pie_s(k=0): return pico(mix(pum(98 - 6*(k % 2), 40, .16, 700), golpe_seco(210, 80, .07, .8, 2100)*.6, en(.008, metalico(1650, .16, (1, 1.7, 2.9), 18))*(.22 if k % 2 else .05)))          # la bota izquierda lleva herradura
@una
def fuelle_s(seg=.9, entra=True):
    n, t = T(seg); u = t/seg; e = np.sin(np.pi*u)**.8*(u if entra else 1 - u*.7); a = paso_banda(ruido(n, 21 + int(entra)), 170 if not entra else 330, 1150 if not entra else 2100); c = paso_banda(np.sign(np.sin(2*np.pi*np.cumsum(38 + 26*np.sin(np.pi*u) + 7*np.sin(2*np.pi*5*t))/SR)), 260, 900); return pico(a/np.abs(a).max()*e + .10*c*e*np.sin(np.pi*u))
@una
def soplo(seg=.35): n, t = T(seg); return pico(paso_banda(ruido(n, 33), 700, 5200)*np.minimum(t/.05, 1)*np.clip((seg - t)/.10, 0, 1))
@una
def bisagra(abre=True): return pico(mix(metalico(430 if abre else 360, .30, (1, 1.9, 2.7, 4.4), 9)*.5, estira(.14, 210 if abre else 330, 420 if abre else 190)*.35, en(.12, golpe_seco(330, 150, .06, .9, 4200))*(.4 if abre else 1.0), en(.12, metalico(690, .4, (1, 1.5, 2.6), 8))*(.2 if abre else .6)))
@una
def brasas_s(seg=1.0, k=1.0): return pico(mix(fuego(seg)*.5, crepitar(seg, 90*k, 1.0)*.9))
@una
def al_rojo(seg=.4): n, t = T(seg); u = t/seg; return pico(paso_banda(ruido(n, 41), 1800, 8500)*u**1.6*np.clip((seg - t)/.03, 0, 1) + .35*sen(barrido(seg, 380, 1500, 1.6))*u**2*np.clip((seg - t)/.03, 0, 1))
@una
def gira_hacha(seg=.73): n, t = T(seg); g = np.abs(np.sin(np.pi*8.2*t))**3; return pico(paso_banda(ruido(n, 44), 300, 2400)*g + .30*np.sin(2*np.pi*420*t + 3*np.sin(2*np.pi*8.2*t))*g*.5)
@una
def rebota(k=0): return pico(mix(tin(2300 + 330*k, .5)*.8, silba(.35, 2300 + 300*k)*.35, golpe_seco(700, 300, .04, .9, 7000)*.7))
@una
def raspa(): n, t = T(.24); return pico(paso_banda(ruido(n, 51), 500, 3800)*np.sin(np.pi*t/.24)*(1 + .6*np.sign(np.sin(2*np.pi*46*t))) + .4*paso_banda(ruido(n, 52), 3800, 9000)*np.sin(np.pi*t/.24)**2)
@una
def olla_s(k=0): return pico(une_((metalico(610 + 80*k, .5, (1, 2.1, 3.3, 4.9), 6), 0, 1.0), (metalico(640 + 80*k, .35, (1, 2.1, 3.3, 4.9), 9), .19, .5), (metalico(655 + 80*k, .22, (1, 2.1, 3.3), 13), .31, .28)))
# ------------------------------------------------------------------------------ su garganta
@una
def ladra(k=0, seg=.24):
    """Un ladrido de perro grande: uno solo, seco, con todo el pecho."""
    f = (118, 108, 128)[k % 3]; a = rugido(seg, f, 1.0, 7 + k); v = PS.garg([('o', .05, f*1.5, f*1.7), ('a', .14, f*1.7, f*.8)], 1.0, .95, .80); n, t = T(seg); g = pum(f*1.1, f*.45, seg, 900); return pico(np.tanh(mix(a*1.0, v*.75, g*.55)*1.3)*1.0)
@una
def fuerza_s(k=0): f = (104, 96, 112)[k % 3]; return PS.garg([('m', .05, f, f*1.1), ('a', .13, f*1.15, f*.75)], 1.0, .9, .85)
@una
def ruge(seg=1.0, f=78): return pico(mix(rugido(seg, f, 1.25, 11), PS.grr(seg, f*.72)*.5, pum(62, 30, .5, 300)*.5))
@una
def grune_s(seg=.9, f=54): n, t = T(seg); x = rugido(seg, f, .55, 13); return pico(paso_bajo(x, 1700)*(.55 + .45*np.sin(2*np.pi*27*t))*np.minimum(1, t/.10))
@una
def jo(n=5, paso=.2174): return une_(*[(mix(PS.garg([('o', .11, 118 - 4*i, 84 - 3*i)], 1.0, .75), fuelle_s(.12, False)*.25), paso*i, 1 - .10*i) for i in range(n)])
@una
def jm(k=0): return PS.garg([('m', .09, 98 + 5*k, 84)], 1.0, .5)
@una
def suspira(): return pico(mix(fuelle_s(.95, False)*.9, en(.05, PS.garg([('m', .30, 92, 78), ('m', .30, 78, 60)], 1.0, .35))*.5))
@una
def resopla(): return pico(mix(PS.nariz(.42), PS.grr(.22, 52)*.35))

# ------------------------------------------------------------------------------ qué suena en cada animación
def efectos(p, c, e):
    """p(sonido, segundo de la escena, volumen, costado, eco). Los golpes que marca el guion suenan solos."""
    for i, g in enumerate(e['gol']):
        t, q, f = g[:3]; lu = g[3] if len(g) > 3 else None
        if q == 'fierro':
            if e['mu']: p(hachazo_s(i), t, min(1.0, .52 + .22*f), .1); p(yunque(-5 + 2*i, .9), t, .16 + .05*f, .1)
            else: p(yunque((i*2 if c == 'Frenesi' else (0, 4, 7)[i % 3]) + (2 if lu == 'choque' else 0)), t, min(1.0, .70 + .25*f), .1); p(golpe_seco(340, 120, .09, .9, 5200), t, .34, .1)
            p(crepitar(.30, 420, 1.0), t + .02, .10*f, .2)
        if q == 'paja': p(hachazo_s(2), t, .7); p(crac_(), t + .01, .5)
        if q == 'piso': p(piso_s(), t, min(1.0, .50 + .28*f), 0, .3)
    L = {
        'Idle_loop': [(fuelle_s(1.2, True), 2.95, .16), (resopla(), 2.70, .34), (pico(mix(golpe_seco(300, 120, .09, .8, 2600), metalico(870, .3, (1, 1.5, 2.4), 9)*.35)), 3.42, .34), (pico(mix(golpe_seco(300, 120, .09, .8, 2600), metalico(870, .3, (1, 1.5, 2.4), 9)*.35)), 3.80, .42), (fuelle_s(1.4, False), 4.3, .14)],
        'Caminar_loop': [(pie_s(i), t, .55) for i, t in enumerate((.06, .54, 1.02, 1.50))] + [(yunque(-9, .3), t + .01, .05) for t in (.54, 1.50)] + [(fuelle_s(.8, True), .10, .14), (fuelle_s(.8, False), 1.0, .14)],
        'Enojo': [(yunque(-4, .9), .46, .40), (yunque(-2, .9), .90, .52), (yunque(1, 1.2), 1.36, .60), (pie_s(0), .46, .5), (pie_s(0), .90, .6), (fuelle_s(.40, True), .98, .30), (ruge(.95, 80), 1.48, .92), (flama(), 1.50, .45), (resopla(), 2.24, .35)],
        'Correr_loop': [(pie_s(i), .10 + .29*i, .72) for i in range(7)] + [(grune_s(1.7, 58), .05, .42), (fuelle_s(.28, True), .20, .20), (fuelle_s(.28, False), .50, .20), (fuelle_s(.28, True), .80, .20), (fuelle_s(.28, False), 1.10, .20), (tela(.3), .3, .12), (tela(.3), .9, .12)],
        'Ataque1': [(tajo_s(i), t, .42) for i, t in enumerate((.06, .40, .86, 1.20, 1.66, 2.00))] + [(fuerza_s(0), .10, .45), (fuerza_s(1), .90, .40), (ladra(0), 2.02, .75)],
        'Doble_hachazo': [(tajo_s(0), .11, .5), (tajo_s(1), .31, .6), (fuerza_s(0), .14, .5), (ladra(1), .34, .75)],
        'Torbellino': [(gira_hacha(.70), .10, .60), (tajo_s(0), .10, .5), (tajo_s(1), .36, .5), (tajo_s(2), .58, .5), (grune_s(.75, 66), .10, .55), (olla_s(0), .95, .22)],
        'De_lado': [(tajo_s(2), .10, .75), (fuerza_s(2), .15, .60), (crac_(), .185, .55), (crac_(), .22, .6), (olla_s(1), .80, .25)],
        'Voladora': [(fuerza_s(1), .15, .60), (tajo_s(0), .13, .5), (gira_hacha(.74), .20, .55), (cachetada(), .934, .50), (yunque(-7, .5), .934, .30), (olla_s(0), 1.10, .22)],
        'Ejecutar': [(fuelle_s(.36, True), .0, .45), (al_rojo(.30), .13, .42), (tajo_s(1), .37, .8), (ladra(1, .34), .41, .95), (yunque(-12, 1.6), .45, .60), (crac_(), .46, .8), (crac_(), .52, .4)],
        'Rabia': [(fuelle_s(.46, True), .0, .55), (al_rojo(.42), .05, .28), (ruge(1.05, 74), .48, 1.0), (flama(), .50, .8), (brasas_s(1.0), .50, .35)],
        'Salto_furioso': [(fuerza_s(0), .06, .5), (tela(.25), .10, .3), (tajo_s(0), .12, .4), (tajo_s(2), .34, .7), (ladra(0, .30), .37, .9), (yunque(-10, 1.4), .45, .55), (crac_(), .46, .8), (olla_s(1), 1.08, .28)],
        'Cabezazo': [(fuerza_s(1), .13, .7), (tela(.15), .12, .25), (madera(300, .3), .20, .7), (silba(.75, 1500), .26, .30), (une_((PS.crac_(), 0, 1), (olla_s(0), .10, .6)), .98, .40)],
        'Pisoton': [(tela(.2), .05, .3), (fuerza_s(2), .14, .6), (une_(*[(madera(330 + 70*i, .16), .03*i, .9) for i in range(5)]), .665, .60), (olla_s(0), .92, .28), (olla_s(2), 1.02, .24)],
        'Frenesi': [(grune_s(.9, 60), .05, .24), (al_rojo(.8), .20, .14), (ruge(.42, 88), 1.04, .85), (flama(), 1.08, .5)],
        'Grunido': [(grune_s(1.02, 50), .10, 1.0), (PS.tiembla(.85), .20, .34), (resopla(), .52, .3)],
        'Segundo_aire': [(bisagra(True), .12, .38), (brasas_s(1.0), .22, .30), (madera(900, .06), .52, .30), (en(.0, mix(flama()*.6, crepitar(.4, 500, 1.0)*.7)), .90, .60), (fuelle_s(.24, True), 1.20, .5), (ruge(.52, 82), 1.42, .95), (flama(), 1.44, .6)],
        'Reto': [(tajo_s(0), .10, .20), (grune_s(.90, 56), .70, .75), (fuelle_s(.5, False), .80, .2)],
        'Hierro': [(cachetada(), .18, .25), (yunque(-8, .5), .18, .40), (grune_s(.9, 48), .20, .35)] + [(fuu(.20, 2600, 700, .85), t - .20, .32) for t in (.42, .67, .89)] + [(rebota(i), t + .01, .42) for i, t in enumerate((.42, .67, .89))],
        'Imparable': [(raspa(), .15, .55), (raspa(), .40, .62), (resopla(), .27, .45), (resopla(), .52, .50), (ruge(.78, 76), .78, 1.0), (flama(), .80, .6)],
        'Victoria': [(yunque(-9, .8), .30, .40), (ruge(1.10, 80), .50, .95), (flama(), .52, .5), (resopla(), 1.98, .4)],
        'Risa': [(jm(0), .20, .40), (jm(1), .39, .42), (jm(2), .58, .46), (jo(5), .80, .85), (brasas_s(.6), .80, .20), (PS.garg([('m', .07, 92, 80)], 1.0, .7), 1.88, .4), (resopla(), 2.10, .25)],
        'Afila': [(tajo_s(0), t - .10, .10) for t in (.86, 1.28, 1.70)] + [(soplo(.34), 2.80, .42), (yunque(12, 1.0), 3.12, .14), (jm(0), 3.25, .28)],
        'Baile_loop': [(pie_s(i), .5*i, .80) for i in range(8)] + [(piso_s(), .5*i, .22) for i in range(8)] + [(ladra(0, .30), 1.48, .80), (ladra(0, .30), 3.48, .85), (fuerza_s(0), .98, .45), (fuerza_s(1), 2.98, .45)],
        'Sorpresa': [(bisagra(True), .07, .45), (flama(), .09, .65), (PS.toma_aire(.22), .06, .55), (pie_s(0), .28, .45), (pie_s(1), .31, .4), (bisagra(False), .69, .6), (jm(2), 1.10, .35), (jm(0), 1.26, .30)],
        'Tristeza': [(bisagra(True), .26, .26), (crepitar(1.6, 14, 1.0), .5, .30), (soplo(.36), 1.22, .36), (brasas_s(.5), 1.26, .16), (suspira(), 1.88, .60), (bisagra(False), 2.38, .30)],
        'Carino': [(bisagra(True), .26, .30), (brasas_s(2.3, .7), .45, .30), (jm(1), 1.10, .34), (jm(0), 1.32, .30), (fuelle_s(.9, False), 1.5, .14)],
        'Se_sienta': [(pie_s(0), .30, .35), (tela(.3), .42, .22), (pum(88, 34, .4, 600), .74, .70), (yunque(-9, .4), .75, .16), (resopla(), .86, .35), (bisagra(True), 1.02, .30), (brasas_s(2.3, .7), 1.15, .30), (ras(.20, 1500), 1.62, .16), (ras(.20, 1350), 1.86, .16), (ras(.20, 1500), 2.12, .16), (fuelle_s(1.2, False), 2.2, .16)],
        'Secreto': [(tela(.2), .20, .10), (bisagra(True), 1.52, .26), (brasas_s(1.0, .7), 1.70, .22), (PS.toma_aire(.2), 1.90, .16), (tela(.3), 2.80, .16), (pico(mix(golpe_seco(420, 230, .05, .7, 3200), crepitar(.3, 200, 1.0)*.4)), 3.26, .30), (brasas_s(1.9, .8), 3.30, .24), (bisagra(False), 4.36, .26), (jm(0), 4.78, .20)],
        'Dormido_loop': [(fuelle_s(1.10, True), .15, .30), (mix(fuelle_s(1.25, False), PS.garg([('m', 1.0, 58, 46)], 1.0, .8)*.35), 1.25, .34), (fuelle_s(1.10, True), 2.65, .28), (mix(fuelle_s(1.25, False), PS.garg([('m', 1.0, 56, 44)], 1.0, .8)*.35), 3.75, .30), (brasas_s(4.4, .5), .2, .20)]}
    for q in L.get(c, ()): p(*q)

# ------------------------------------------------------------------------------ la música de la fragua
F_ = lambda n: frec(nota(n))
def toca(M, inst, L, t0, b, v, pan=0.0, eco=.3, tope=1e9, **k):
    """L = [(tiempo, nota, largo[, fuerza])] en pulsos."""
    for q in L:
        t = t0 + q[0]*b
        if t < tope - .05: M.poner(corta(inst(F_(q[1]), min(q[2]*b, tope - t + .2), (q[3] if len(q) > 3 else .8), **k), .03), t, v*(q[3] if len(q) > 3 else .8)/.8, pan, eco)
MEL = [(0, 'D3', 1.5), (1.5, 'F3', .5), (2, 'G3', 1), (3, 'A3', 1), (4, 'A#3', 1.5), (5.5, 'A3', .5), (6, 'G3', 2), (8, 'F3', 1.5), (9.5, 'G3', .5), (10, 'A3', 1), (11, 'D4', 1), (12, 'C4', 1), (13, 'A#3', 1), (14, 'A3', 2), (16, 'D4', 1.5), (17.5, 'C4', .5), (18, 'A#3', 1), (19, 'A3', 1), (20, 'G3', 1), (21, 'A#3', 1), (22, 'A3', 1), (23, 'G3', 1), (24, 'F3', 1), (25, 'D#3', 1), (26, 'F3', 1), (27, 'G3', 1), (28, 'A3', 2), (30, 'D3', 2)]
OST = ['D2', 'D2', 'D2', 'F2', 'D2', 'D2', 'G2', 'F2']; RAI = ['D', 'D', 'A#', 'A', 'D', 'G', 'F', 'A']
def pelea(M, t0, t1, v=1.0, b=.5, desde=0, melodia=True, coro_=True):
    """Tac, tac, TAC: el yunque en el segundo y el cuarto pulso; tambores en 3, 3 y 2."""
    n = int(math.ceil((t1 - t0)/b)); r = R_(12)
    for i in range(n):
        t = t0 + i*b; k = i + desde
        if t > t1 - .04: break
        for j in (0, .5): q = OST[int((k*2 + j*2) % 8)]; t + j*b < t1 - .05 and M.poner(corta(cuerdas(F_(q), b*.48, .85, corto=True), .02), t + j*b, v*(.34 if j == 0 else .25), -.25, .22); t + j*b < t1 - .05 and M.poner(corta(bajo(F_(q)/2 if q[0] != 'D' else F_('D1'), b*.45, .8), .02), t + j*b, v*.24, 0, .06)
        if k % 4 == 0: M.poner(timpani(F_('D2'), .95), t, v*.62, .15, .35); M.poner(bombo(.95), t, v*.60, 0, .2)
        for j in ((1.5,) if k % 4 == 0 else (0,) if k % 4 == 3 else ()): t + j*b < t1 - .05 and M.poner(mix(timbal(82, .9), pum(92, 40, .30, 600)*.6), t + j*b, v*.48, -.2, .3)
        if k % 4 == 1: M.poner(yunque(0, .7), t, v*.15, .35, .4)
        if k % 4 == 3: M.poner(yunque(0, .7), t, v*.15, .35, .4); t + .5*b < t1 - .05 and M.poner(yunque(5, 1.0), t + .5*b, v*.17, .35, .45)
        if k % 2 == 1: M.poner(caja(.5), t, v*.10, .1, .25)
        if k % 16 == 0: M.poner(crash(.55), t, v*.22, -.3, .4)
    for rep in range(int((n + desde)//32) + 1):
        L = [(q[0] + 32*rep - desde, *q[1:]) for q in MEL if t0 - .01 <= t0 + (q[0] + 32*rep - desde)*b < t1]
        if melodia: toca(M, metal, L, t0, b, v*.34, .18, .38, tope=t1); toca(M, metal, [(q[0], q[1][:-1] + str(int(q[1][-1]) - 1), q[2]) for q in L], t0, b, v*.22, -.18, .3, tope=t1)
        if coro_:
            for i, ra in enumerate(RAI):
                x = 4*i + 32*rep - desde
                if 0 <= x*b < t1 - t0 - .3: [M.poner(corta(coro(F_(ra + '3')*q, min(4*b, t1 - t0 - x*b), .7, vocal='o'), .12), t0 + x*b, v*.10, p_, .5) for q, p_ in ((1, -.3), (1.4983, .3))]
def danza(M, t0, t1, v=1.0, b=.5):
    """Solo pies, fierro y pecho: los herreros no necesitan más. Cada cuatro, el grito."""
    n = int(round((t1 - t0)/b))
    for i in range(n):
        t = t0 + i*b; M.poner(mix(pum(84, 32, .5, 600), timbal(74, .9)*.7), t, v*.80, (-.2, .2)[i % 2], .32); M.poner(bombo(.9), t, v*.4, 0, .2)
        if i % 4 == 0: [M.poner(corta(coro(F_(q), 1.6*b, .9, vocal='o'), .08), t, v*.20, p_, .45) for q, p_ in (('D3', -.3), ('A2', .3), ('D2', 0))]
        if i % 4 == 2: [M.poner(corta(coro(F_(q), 1.2*b, .9, vocal='o'), .08), t, v*.20, p_, .45) for q, p_ in (('F3', -.3), ('C3', .3), ('F2', 0))]
        [M.poner(caja(.6), t + j*b, v*.14, .1, .2) for j in ((.5, .75) if i % 2 else (.5,))]; toca(M, metal, [(0, ('D2', 'D2', 'F2', 'G2')[i % 4], .8)], t, b, v*.36, 0, .3)
def juega(M, t0, t1, v=1.0, b=.42, desde=0):
    """Paso pesado y simpático: contrabajo, clarinete y un yunque chico."""
    ME = [(0, 'D4', .5), (.5, 'F4', .5), (1, 'A4', 1), (2.5, 'G4', .5), (3, 'F4', .5), (3.5, 'E4', .5), (4, 'D4', .5), (4.5, 'E4', .5), (5, 'F4', 1), (6.5, 'E4', .5), (7, 'C#4', 1), (8, 'D4', .5), (8.5, 'F4', .5), (9, 'A4', 1), (10.5, 'A#4', .5), (11, 'A4', .5), (11.5, 'G4', .5), (12, 'F4', .5), (12.5, 'E4', .5), (13, 'C#4', .5), (13.5, 'E4', .5), (14, 'D4', 1.6)]; BA = ['D2', 'A2', 'D2', 'A2', 'G2', 'A#2', 'A2', 'E2', 'D2', 'A2', 'D2', 'A2', 'G2', 'A2', 'D2', 'A1']; n = int(math.ceil((t1 - t0)/b))
    for i in range(n): t = t0 + i*b; t < t1 - .06 and (M.poner(corta(pizz(F_(BA[(i + desde) % 16]), b*.9, .9), .02), t, v*.55, -.15, .2), M.poner(corta(pizz(F_(('F3', 'A3')[i % 2]), b*.4, .6), .02), t + b*.5, v*.20, .25, .25), i % 2 and M.poner(yunque(7, .35), t, v*.05, .3, .3))
    toca(M, clarinete, [(q[0] - desde, q[1][:-1] + str(int(q[1][-1]) - 1), q[2]) for q in ME if q[0] >= desde and t0 + (q[0] - desde)*b < t1 - .05], t0, b, v*.42, .12, .35, tope=t1)
def pena(M, t0, t1, v=1.0): toca(M, cuerdas, [(0, 'D3', 3), (3, 'A#2', 3), (0, 'A3', 3), (3, 'G3', 3)], t0, .55, v*.20, -.2, .5, tope=t1); toca(M, clarinete, [(.5, 'A4', 1.4), (2, 'G4', .8), (3, 'F4', 1), (4, 'D4', 2)], t0, .55, v*.26, .2, .5, tope=t1)
CUN = [(0, 'A4', 1.5), (1.5, 'D5', .5), (2, 'F5', 1), (3, 'E5', 1.5), (4.5, 'D5', .5), (5, 'C5', 1), (6, 'A#4', 1.5), (7.5, 'D5', .5), (8, 'C5', 1), (9, 'A4', 2.6), (12, 'G4', 1.5), (13.5, 'A#4', .5), (14, 'D5', 1), (15, 'C5', 1.5), (16.5, 'A4', .5), (17, 'F4', 1), (18, 'G4', 1.5), (19.5, 'F4', .5), (20, 'E4', 1), (21, 'F4', 3)]
def cuna(M, t0, t1, v=1.0, b=.50, desde=0):
    """La canción de cuna: la toca un yunque chiquito, con cuerdas debajo."""
    toca(M, campana, [(q[0] - desde, q[1], q[2]) for q in CUN if q[0] >= desde], t0, b, v*.34, .12, .55, tope=t1 + 1); AC = [('D3', 'A3', 'F3'), ('F3', 'C4', 'A3'), ('A#2', 'F3', 'D3'), ('F2', 'C3', 'A3'), ('G2', 'D3', 'A#3'), ('F2', 'C3', 'A3'), ('C3', 'G3', 'E3'), ('F2', 'C3', 'A3')]
    for i, A_ in enumerate(AC):
        x = 3*i - desde
        if x*b < t1 - t0 - .2 and x > -3: [M.poner(corta(cuerdas(F_(q), min(3.4*b, t1 - t0 - max(0, x)*b + .6), .55), .25), t0 + max(0, x)*b, v*.13, p_, .5) for q, p_ in zip(A_, (-.3, .3, 0))]

# ------------------------------------------------------------------------------ armar la pista
def _reloj(r):
    """De segundo de la animación a segundo del video (los golpes congelados alargan)."""
    n = int(r.largo()*400) + 2; tv = np.arange(n)/400; x = np.array([r.reloj(t) for t in tv]); return lambda t: float(np.interp(t, x, tv)) if t >= x[0] else float(t - x[0])
def aire(total, noche=()):
    n = int(total*SR); y = np.zeros((2, n)); t = np.arange(n)/SR
    for c in range(2): f = paso_banda(ruido(n, 60 + c), 60, 420); f /= np.abs(f).max(); g = paso_banda(ruido(n, 70 + c), 400, 1700); g /= np.abs(g).max(); y[c] = f*(.075 + .02*np.sin(2*np.pi*.31*t + c)) + g*.018 + crepitar(total, 9, 1.0, 5 + c)[:n]*.10
    v = np.stack([paso_banda(ruido(n, 80 + c), 180, 760) for c in range(2)]); v /= np.abs(v).max(); m = np.zeros(n)
    for a, b in noche: m = np.maximum(m, np.clip((t - a)/.25, 0, 1)*np.clip((b - t)/.3, 0, 1))
    return y*(1 - .82*m) + v*(.085 + .035*np.sin(2*np.pi*.17*t))*m
def pista(parte=None):
    GU = V.guion(); ii = [i for i, e in enumerate(GU) if parte is None or e['parte'] == parte]; RO = {i: V.Rodaje(i) for i in ii}; d = [RO[i].cuadros()/V.FPS for i in ii]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); F = {i: _reloj(RO[i]) for i in ii}; pegan, calla = [], []; z = {i: (float(t0[k]), float(t0[k + 1])) for k, i in enumerate(ii)}
    for i in ii:
        e = GU[i]; c = e['clip'][0][0]; a0, a1 = z[i]
        def p(x, t, v=.5, lado=0.0, eco=.22):
            a = F[i](t)
            if a < a1 - a0 - .03 and v > 0: x = np.asarray(x, float); x = x[int(-a*SR):] if a < 0 else x; a = max(0.0, a); x = x[:int((a1 - a0 - a + (1.6 if i == ii[-1] else .45))*SR)]; len(x) > 60 and S.poner(corta(x, .06), a0 + a, v, lado, eco)
        efectos(p, c, e); pegan += [(a0 + F[i](g[0]), min(.72, .30 + .24*g[2])) for g in e['gol']]
    s = lambda i, t: z[i][0] + F[i](t)
    if 0 in z:
        M.poner(corta(metal(F_('D2'), 3.0, .8), .5), z[0][0] + .25, .20, 0, .5); M.poner(corta(cuerdas(F_('D2'), 3.2, .7), .5), z[0][0] + .15, .22, 0, .5); [M.poner(timpani(F_('D2'), .9), z[0][0] + x, .45, 0, .4) for x in (.25, 2.25)]
        for k in range(8): t = z[1][0] + .06 + .48*k; t < z[2][0] + .3 and (M.poner(mix(pum(84, 32, .5, 600), timbal(74, .9)*.7), t, .50, 0, .3), k % 2 and M.poner(yunque(0, .6), t, .10, .3, .4))
        toca(M, metal, [(0, 'D2', 1.6), (2, 'F2', 1.6)], z[1][0] + .06, .48, .26, 0, .4); pelea(M, z[3][0], z[4][1], .80, melodia=False, coro_=False); pelea(M, z[5][0], z[9][0] + F[9](.36), .86, desde=0); pelea(M, s(9, .46), z[10][0] + F[10](.02), .7, desde=3, melodia=False)
        pelea(M, s(10, .50), z[14][0], .90, desde=16); pelea(M, z[14][0], s(14, 1.04), .55, desde=0, melodia=False); pelea(M, s(16, 1.44), z[17][0] + .05, .7, desde=0, melodia=False); [M.poner(mix(pum(84, 32, .5, 600), timbal(74, .9)*.7), z[15][0] + .5*k, .40, 0, .3) for k in range(6)]; pelea(M, s(17, .54), s(19, .02), .72, desde=8); pelea(M, s(19, .80), s(20, .28), .92, desde=16)
        [M.poner(corta(metal(F_(q), 1.9, .95), .5), s(20, .50), .24, x, .5) for q, x in (('D3', -.3), ('A3', .3), ('D4', 0), ('F#4', .1))]; [M.poner(corta(coro(F_(q), 1.9, .9, vocal='a'), .5), s(20, .50), .14, x, .55) for q, x in (('D4', -.3), ('A4', .3), ('F#4', 0))]; M.poner(timpani(F_('D2'), 1.0), s(20, .50), .7, 0, .4); M.poner(crash(.8), s(20, .50), .32, 0, .4)
        calla.append((s(9, .30), s(9, .45), .12, 1.0)); calla.append((s(10, .30), s(10, .49), .12, 1.0))
    if 21 in z:
        juega(M, z[21][0] + .0, s(21, .72), .55); juega(M, s(21, 1.9), z[22][1] - .05, .60, desde=0); danza(M, z[23][0], z[23][1] - .02, .66); juega(M, s(24, .80), z[24][1], .5, desde=8); pena(M, z[25][0] + .25, z[25][1], 1.0); cuna(M, z[26][0] + .30, z[27][1], .8, desde=0); cuna(M, z[28][0] + .25, z[29][1], 1.05, desde=0)
    ir = respuesta_sala(1.7, .45, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = out; am = aire(total + .4, [(z[28][0], z[29][1] + 1)] if 28 in z else ())[:, :sfx.shape[1]]; n = min(sfx.shape[1], am.shape[1]); sfx, mus, am = sfx[:, :n], mus[:, :n], am[:, :n]; t = np.arange(n)/SR; en_ = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(en_, 0, 1)*1.9); g1 = np.ones(n)
    for a, b, q1, _ in calla: k = np.clip((t - a)/.06, 0, 1)*np.clip((b - t)/.012, 0, 1); g1 *= 1 - k*(1 - q1)
    for h, q in pegan: du *= 1 - q*(t >= h)*np.exp(-np.clip(t - h, 0, None)/.13)
    x = sfx*.95 + (mus*du + am*1.0*(.4 + .6*du))*g1; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.12)
    x = paso_alto(x, 32); k = int(.01*SR); m = n//k; L_ = np.sqrt((x[:, :m*k].reshape(2, m, k)**2).mean((0, 2))); L_ = np.convolve(np.pad(L_**2, 60, mode='edge'), np.hanning(121)/np.hanning(121).sum(), 'valid')[:m]; q = np.clip((-15.5 - 10*np.log10(L_ + 1e-6))*.36, -4.5, 3.0); q = np.convolve(np.pad(q, 50, mode='edge'), np.hanning(101)/np.hanning(101).sum(), 'valid')[:m]; return dominar(x*10**(np.interp(np.arange(n), np.arange(m)*k + k/2, q)/20), -15.5, .84)
def limpia(f):
    """Los puntitos que deja la luz en los bordes que se mueven: primero los sueltos; después los de a dos o tres, donde alrededor todo es parejo."""
    from pantera_video import sin_motas; import cv2
    g = sin_motas(f); m = cv2.medianBlur(g, 5); d = cv2.absdiff(g, m).max(2); e = cv2.morphologyEx(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)); q = cv2.GaussianBlur(((d > 22) & (e < 26)).astype(np.float32), (3, 3), 0)[..., None]; return (g*(1 - q) + m*q).astype(np.uint8)
def limpias(ii):
    """Las escenas filmadas, sin los puntitos que deja la luz en los bordes."""
    L_ = []; import cv2
    for i in ii:
        e, c = f'{V.OUT}/e_{i:02d}.mp4', f'{V.OUT}/c_{i:02d}.mp4'; assert os.path.exists(e), f'falta la escena {i}'; L_.append(c)
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(e): continue
        v = cv2.VideoCapture(e); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{V.W}x{V.H}', '-r', str(V.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-pix_fmt', 'yuv420p', c + '.tmp.mp4'], stdin=subprocess.PIPE)
        while True:
            ok, f = v.read()
            if not ok: break
            p.stdin.write(limpia(f).tobytes())
        p.stdin.close(); p.wait(); os.replace(c + '.tmp.mp4', c)
    return L_
def junta(salida, parte=None, tasa=6.5):
    GU = V.guion(); ii = [i for i, e in enumerate(GU) if parte is None or e['parte'] == parte]; C_ = limpias(ii); b = f'{V.OUT}/{parte or "todo"}'; open(b + '.txt', 'w').writelines(f"file '{c}'\n" for c in C_); w = b + '.wav'; x = pista(parte); guardar(x, w); so = b + '.m4a'
    ga = 10**((-14 - PS.sonoridad(w)[0])/20); af = lambda g: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', f'volume={g:.3f},aresample=192000,alimiter=limit=.67:level=0:attack=5:release=80,aresample=48000,lowpass=f=16500', '-c:a', 'aac', '-b:a', '256k', so], check=True); af(ga); af(ga*10**((-14 - PS.sonoridad(so)[0])/20)); mudo = b + '_mudo.mp4'
    vi = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', b + '.txt', '-map', '0:v', '-an', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{tasa}M', '-maxrate', f'{2.2*tasa}M', '-bufsize', f'{3*tasa}M', '-pix_fmt', 'yuv420p', '-passlogfile', b + '_v']; subprocess.run([*vi, '-pass', '1', '-f', 'null', '-'], check=True); subprocess.run([*vi, '-pass', '2', mudo], check=True)
    tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', so, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB', 'sonoridad', PS.sonoridad(salida))
if __name__ == '__main__':
    if sys.argv[1] == 'pista': guardar(pista(sys.argv[3] if len(sys.argv) > 3 else None), os.path.abspath(sys.argv[2])); print(PS.sonoridad(sys.argv[2]))
    else:
        GU = V.guion(); e = next(q for q in GU if q['clip'][0][0].startswith(sys.argv[2])); Z = Mezcla(8, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.2: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco), e['clip'][0][0], e); guardar(Z.seco*.8, os.path.abspath(sys.argv[3]))
