"""Sonido del video del Cocodrilo tirano: su vozarrón, la corte de sapos, la corneta desafinada del heraldo, el barro y una marcha real.

De fondo, el pantano de noche: grillos, gotas y un coro de ranas lejos. La música es una marcha pomposa en sol menor (clarinete grave,
timbales) que en la pelea se vuelve cuerdas y tambores.

Uso: python3 herramientas/tirano_sonido.py pista salida.wav          la pista entera del video
     python3 herramientas/tirano_sonido.py efecto salida.wav nombre [args]
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, madera, cachetada, pum, tin, tobogan, ronquido, glup, brillitos
from voces import habla
JUEGO = False
TAU_ = 2*math.pi
def junto(*P):
    """[(segundo, sonido, volumen)] en una sola pista."""
    y = np.zeros(int((max(a + len(x)/SR for a, x, v in P) + .01)*SR))
    for a, x, v in P: i = int(a*SR); y[i:i + len(x)] += x*v
    return pico(y)
def negra(seg, a=.02, b=.05): n, t = T(seg); return np.minimum(t/a, 1)*np.minimum((seg - t)/b, 1).clip(0, 1)


# ------------------------------------------------------------------------------ la voz del rey: grave, ancha y con carraspera
GR = 82.0
def rey(seg, tono, vocal, ronco=.55, sem=1, aire=.06, amp=((0, 0), (.08, 1), (.75, .9), (1, 0)), talla=.80, sub=.45):
    """Voz de cocodrilo: habla en un cuerpo grande, con una voz una octava abajo y un ronroneo de garganta."""
    x = pico(habla(seg, tono, vocal, amp=amp, aire=aire, ronco=ronco, talla=talla, sem=sem, vib=.012, vib_hz=5)); b = pico(habla(seg, [(u, f*.5) for u, f in tono], vocal, amp=amp, aire=.02, ronco=.8, talla=talla*.92, sem=sem + 50))
    n = min(len(x), len(b)); t = np.arange(n)/SR; return pico((x[:n] + sub*b[:n])*(1 + .20*np.sin(TAU_*27*t)))
def hm(f=GR, seg=.42, sem=2): return rey(seg, [(0, f*.95), (.4, f*1.1), (1, f*.85)], [(0, 'm'), (1, 'm')], .35, sem)
def mmja(sem=3): return rey(.62, [(0, GR), (.35, GR*1.25), (1, GR*.80)], [(0, 'm'), (.30, 'm'), (.42, 'a'), (1, 'a')], .45, sem)
def jo(f=GR*1.35, seg=.24, sem=5): return pico(mix(rey(seg, [(0, f*1.12), (.3, f), (1, f*.78)], [(0, 'o'), (1, 'o')], .45, sem, amp=((0, 0), (.10, 1), (.55, .7), (1, 0))), soplido(.09, 300, 900, .7, .3)*.35))
def risa(n=5, paso_=.263, f=GR*1.45, sem=6): return junto(*[(i*paso_, jo(f*(1.0 - .045*i + .06*(i % 2)), .25, sem + i), 1 - .06*i) for i in range(n)])
def rugido(seg=1.05, f=GR*.95, sem=20):
    """Rugido: voz rota por abajo, garganta que tiembla y un chorro de aire arriba."""
    n, t = T(seg); a = rey(seg, [(0, f*1.0), (.12, f*1.9), (.45, f*1.6), (1, f*.75)], [(0, 'o'), (.15, 'a'), (.7, 'a'), (1, 'o')], 1.0, sem, .20, ((0, 0), (.08, 1), (.70, .9), (1, 0)), .78, .9)[:n]
    r = paso_banda(ruido(n, sem), 140, 1500)*(.55 + .45*np.abs(np.sin(np.pi*31*t + 2*np.sin(9*t)))); h = paso_banda(ruido(n, sem + 1), 1500, 5200)*.35; e = np.interp(t/seg, [0, .10, .65, 1], [0, 1, .85, 0]); s = sen(barrido(seg, 74, 40, 1.0))*.7
    return pico(np.tanh(1.8*(pico(a)*.9 + (pico(r)*.8 + h + s)*e)))
def grunido(seg=.6, f=62, sem=30):
    n, t = T(seg); x = paso_bajo(ruido(n, sem), 420)*(.4 + .6*np.abs(np.sin(np.pi*f*.5*t)))**1.5; return pico(mix(rey(seg, [(0, f), (.5, f*1.2), (1, f*.9)], [(0, 'm'), (.4, 'e'), (1, 'm')], 1.0, sem), pico(x)*.5))
def tu(): return rey(.52, [(0, GR*1.5), (.25, GR*2.05), (1, GR*1.15)], [(0, 'u'), (1, 'u')], .65, 41, .10, ((0, 0), (.05, 1), (.6, .85), (1, 0)))
def trono(): return junto((0, rey(.24, [(0, GR*1.4), (1, GR*1.6)], [(0, 'o'), (1, 'o')], .5, 43), 1), (.23, rey(.42, [(0, GR*1.5), (.2, GR*1.35), (1, GR*.9)], [(0, 'n'), (.2, 'o'), (1, 'o')], .5, 44), .95))
def bostezo(): return rey(1.35, [(0, GR*1.1), (.30, GR*2.1), (.65, GR*1.6), (1, GR*.8)], [(0, 'a'), (.5, 'a'), (.8, 'o'), (1, 'm')], .30, 45, .35)
def ay(sem=47): return rey(.34, [(0, GR*2.4), (.25, GR*2.1), (1, GR*1.2)], [(0, 'a'), (.5, 'a'), (1, 'o')], .7, sem, .12)
def ronca():
    """Un ronquido de rey: entra aserruchando y sale con un silbido."""
    n, t = T(1.35); f = 58*(1 + .12*np.sin(TAU_*.9*t)); x = sum(sen(k*f)/k**.8 for k in range(1, 22)); a = pico(paso_banda(x + .9*ruido(n, 48), 90, 1300)*(.5 + .5*np.sin(TAU_*21*t))*np.sin(np.pi*np.clip(t/1.35, 0, 1))**1.2); return junto((0, a, 1), (1.45, tobogan(420, 230, .95, .03, 6), .22))
def bufa(seg=.45): return pico(mix(soplido(seg, 260, 1700, .8, .25), paso_bajo(ruido(int(seg*SR), 49), 300)*np.exp(-np.arange(int(seg*SR))/SR/.10)*.8))
def clac_mandibula(k=1.0): return pico(mix(golpe_seco(210*k, 70, .16, .5, 3200), madera(520*k, .10)*.9, madera(1250*k, .05)*.6, tin(2300, .10)*.10))


# ------------------------------------------------------------------------------ la corte
def croac(f=190, seg=.26, sem=60, sube=1.35):
    """Croac: la garganta que abre y cierra 30 veces por segundo, la vocal que pasa de o a a."""
    x = habla(seg, [(0, f), (.55, f*sube), (1, f*1.05)], [(0, 'o'), (.35, 'a'), (1, 'a')], ronco=.7, talla=1.25, sem=sem, amp=((0, 0), (.08, 1), (.8, .9), (1, 0))); n = len(x); t = np.arange(n)/SR; return pico(x*(.25 + .75*np.abs(np.sin(np.pi*34*t))**.8))
def gulp(): return pico(mix(glup()*.9, croac(130, .10, 61)*.25))
def aaa(f=420, seg=.55, sem=62): return pico(habla(seg, [(0, f), (.3, f*1.25), (1, f*1.05)], [(0, 'a'), (1, 'a')], ronco=.35, talla=1.35, sem=sem, vib=.05, vib_hz=9))          # el gordo grita
def iii(f=620, seg=.5, sem=63): return pico(habla(seg, [(0, f), (.3, f*1.3), (1, f*1.1)], [(0, 'a'), (.4, 'i'), (1, 'i')], ronco=.25, talla=1.45, sem=sem, vib=.05, vib_hz=11))          # el heraldo grita
def puf(): return pico(habla(.30, [(0, 240), (1, 150)], [(0, 'u'), (1, 'u')], aire=.6, talla=1.3, sem=64, amp=((0, 0), (.1, .8), (1, 0))))
def paticas(seg, hz=6.0, f=520):
    r = np.random.default_rng(65); k = int(seg*hz*2); return junto(*[(i/(hz*2), pico(mix(pop(f*r.uniform(.8, 1.2), .05), ras(.04, 900)*.5)), .8 + .2*(i % 2)) for i in range(max(1, k))])
def aplauso_sapo(seg, hz=3.8):
    r = np.random.default_rng(66)
    def palmada(): n, t = T(.07); return pico(paso_banda(ruido(n, int(r.integers(1000))), 700, 4200)*np.exp(-t/.010))
    return junto(*[(i/hz, palmada(), r.uniform(.8, 1)) for i in range(int(seg*hz))])
def corneta(notas=(('G4', 0, .13), ('G4', .16, .13), ('G4', .32, .13), ('D5', .48, .20), ('Bb4', .70, .12), ('D5', .84, .46)), mal=-.7, soplo=.16):
    """Fanfarria en concha de caracol: tono de cuerno con mucho aire, cada nota entra desde abajo y la última se le quiebra (mal, en semitonos)."""
    y = np.zeros(int((max(a + d for _, a, d in notas) + .35)*SR))
    for k, (q, a, d) in enumerate(notas):
        n, t = T(d); f = frec(nota(q) + (mal if k == len(notas) - 1 else .18*(-1)**k))*(1 - .10*np.exp(-t/.030)); f = f*(1 + (.03*np.sin(TAU_*7*t)*np.clip((t - .15)/.1, 0, 1) if k == len(notas) - 1 else 0)); ph = TAU_*np.cumsum(f)/SR
        x = np.sin(ph) + .62*np.sin(2*ph) + .40*np.sin(3*ph) + .20*np.sin(4*ph) + .10*np.sin(5*ph); x = np.tanh(1.4*x) + soplo*paso_banda(ruido(n, 70 + k), 500, 3500)
        if k == len(notas) - 1: g = int(.55*n); x[g:] = x[g:]*.7 + .5*np.sin(1.98*ph[g:])          # se le va un gallo
        i = int(a*SR); y[i:i + n] += x*negra(d, .018, .045)
    return pico(paso_banda(y, 160, 4200))


# ------------------------------------------------------------------------------ cosas
def pisoton(k=0, f=1.0): return pico(mix(pum(96*f + 6*(k % 2), 42, .26, 700), ras(.09, 520)*.35))
def baston(): return pico(mix(madera(430, .12), golpe_seco(170, 80, .12, .4, 1800)*.7))
def remo(): return pico(mix(madera(330, .20), madera(610, .12)*.6, golpe_seco(200, 70, .2, .6, 2400)*.8))
def jaula(): return pico(mix(tin(1900, .25)*.6, madera(1500, .05)*.5))
def chapas(k=0): return pico(mix(tin(3100 + 180*(k % 3), .22), tin(4300, .12)*.5))
def splat(seg=.5, f=1.0, sem=80):
    """Barro: un golpe blando, chapoteo que baja y burbujitas."""
    n, t = T(seg); x = paso_banda(ruido(n, sem), 180*f, 1500*f)*np.exp(-t/.07); b = sen(barrido(seg, 330*f, 90*f, .5))*np.exp(-t/.05)*.7; r = np.random.default_rng(sem); y = pico(x + b)
    for k in range(5): q = pop(r.uniform(180, 420)*f, .06)*r.uniform(.12, .30); i = int(r.uniform(.06, seg - .08)*SR); y[i:i + len(q)] += q[:max(0, n - i)]
    return pico(y)
def burbujeo(seg, hz=11, sem=81):
    r = np.random.default_rng(sem); P = [(a, pop(r.uniform(150, 420), r.uniform(.05, .10)), r.uniform(.35, 1)) for a in np.sort(r.uniform(0, seg - .1, int(seg*hz)))]; n, t = T(seg); return pico(mix(junto(*P), paso_bajo(ruido(n, sem), 240)*negra(seg, .1, .2)*.8))
def sube_barro(seg=.45): n, t = T(seg); return pico(paso_banda(ruido(n, 82), 90, 900)*np.interp(t/seg, [0, .7, 1], [.2, 1, 0]) + sen(barrido(seg, 48, 110, 1.4))*.8*negra(seg, .05, .08))
def fauces(k=1.0): return pico(mix(pum(105*k, 40, .60, 1600)*.8, clac_mandibula(.80)*1.0, splat(.55, 1.0, 83)*1.1, AS.cronch()*.7, pico(crepitar(.4, 70, 1.0))*.35, paso_banda(ruido(int(.30*SR), 95), 250, 1800)*np.exp(-np.arange(int(.30*SR))/SR/.06)*2.0))
def tajo_aire(seg=.55): return pico(mix(fuu(seg, 260, 1700, .55), fuu(seg*.9, 130, 700, .5)*.8))
def derrumbe(): return pico(mix(pum(90, 34, 1.0, 1400)*.85, paso_banda(ruido(int(.5*SR), 96), 200, 1500)*np.exp(-np.arange(int(.5*SR))/SR/.09)*2.2, splat(.8, .8, 84)*.9, paso_bajo(ruido(int(1.3*SR), 85), 150)*np.exp(-np.arange(int(1.3*SR))/SR/.38)*1.0, junto(*[(.05 + .07*i, chapas(i), .5 - .05*i) for i in range(6)])*.16))
def corona_rueda(): return junto(*[(a, mix(chapas(k), madera(1700, .04)*.4), v) for k, (a, v) in enumerate(((0, 1), (.28, .7), (.40, .5), (.50, .42), (.59, .36), (.67, .32), (.74, .28), (.80, .25), (.86, .22), (.95, .4)))])
def luciernagas(seg=1.6): return pico(junto(*[(.12*i, campana(frec(nota(q)), .5, .5), .6) for i, q in enumerate(('G6', 'D7', 'Bb6', 'G7', 'D7', 'A6', 'G7', 'Bb7'))]))

def pantano(seg, sem=90):
    """El pantano de noche: grillos, ranas lejos y gotas."""
    n = int(seg*SR); t = np.arange(n)/SR; r = np.random.default_rng(sem); y = .10*pico(paso_banda(ruido(n, sem), 180, 700))*(.6 + .4*np.sin(TAU_*t/7.3))
    for f, hz, ph in ((4150, 2.1, 0), (3720, 1.55, 1.2)): y += .045*np.sin(TAU_*f*t)*(np.sin(TAU_*hz*t + ph) > .35)*(.5 + .5*np.sin(TAU_*38*t))*(.55 + .45*np.sin(TAU_*t/11 + ph))
    for k in range(int(seg*1.1)): x = croac(r.uniform(95, 260), r.uniform(.16, .30), 91 + k % 9, r.uniform(1.0, 1.4))*r.uniform(.03, .11); i = int(r.uniform(0, seg - .5)*SR); y[i:i + len(x)] += x[:max(0, n - i)]
    for k in range(int(seg/2.2)): x = pop(r.uniform(650, 1250), .06)*r.uniform(.05, .12); i = int(r.uniform(0, seg - .5)*SR); y[i:i + len(x)] += x
    return pico(y)


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los de tirano_clips.py)
def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev); g = (lambda *a: None) if JUEGO else p
    if i == 0:
        p(hm(), .35, .26); [p(pop(200 + 30*(q % 2), .05), a + .4*q*.5, .09, -.1) for a in (1.65, 3.35) for q in range(5)]; p(hm(GR*1.1, .6, 7), 2.75, .24); p(puf(), 3.05, .14, .4); p(croac(230, .14), 1.0, .08, .4); p(grunido(.8), 4.55, .16)
    if i == 1:
        p(chapas(), .44, .30, .1); p(chapas(1), .60, .16, .1); p(hm(GR*1.3, .30, 9), .66, .24); p(fuu(.2, 400, 1500), .85, .10); p(chapas(2), 1.50, .34, .1); p(madera(1400, .05), 1.52, .16); p(mmja(), 1.95, .42)
        p(brillitos(('G6', 'D7', 'G7')), 2.55, .34, .1, .35); p(tin(3520, .8), 2.56, .20, .1, .4); p(chapas(), 3.50, .36, .1); p(chapas(3), 3.60, .18); p(ajem_(), 3.95, .34)
    if i == 2:
        p(madera(1900, .05), .55, .55, -.2); p(pop(900, .04), .55, .30, -.2); p(trono(), .62, .62); p(paticas(.62), .74, .24, -.3); p(croac(150, .2), .70, .22, -.4); p(splat(.4, 1.1), 1.95, .42); p(pum(90, 45, .35), 1.95, .60); p(aaa(260, .30, 67), 1.97, .30); p(gulp(), 2.35, .18)
        p(bostezo(), 3.02, .52, 0, .22); p(croac(170, .16, 68), 4.55, .14); p(pop(240, .14), 5.22, .50); p(AS.boing(170, 420, .2), 5.24, .24); p(paticas(.80), 5.64, .22, -.3); p(puf(), 6.45, .16, .3)
    if i == 3:
        p(puf(), .32, .20, .3); p(aaa(300, .26, 69), .62, .22, .3); p(pum(80, 36, .6, 700), .92, .95, .3); p(splat(.35, .8), .93, .30, .3); [p(chapas(q), .95 + .09*q, .10) for q in range(3)]; p(gulp(), 1.15, .30, .4)
        p(AS.silbido([('D6', 0, .16), ('G6', .18, .14), ('F6', .34, .14), ('D6', .50, .30)]), 1.62, .16, .5, .25); p(grunido(1.0, 58), 2.05, .52); p(gulp(), 2.52, .26, .4); p(paticas(.40, 7), 2.85, .24, .4); p(junto((0, puf(), 1), (.10, croac(210, .14), .5)), 3.12, .26, .4); p(fuu(.3, 200, 700), 3.2, .20, .3); p(bufa(.55), 4.35, .50)
    if i == 4:
        p(rey(.55, [(0, GR), (.6, GR*1.5), (1, GR*1.4)], [(0, 'a'), (1, 'a')], .3, 51, .3), .42, .30); p(paticas(.95), .30, .22, -.3); p(AS.boing(220, 520, .16), 1.30, .28); p(pop(300, .07), 1.62, .26)
        [p(ras(.09, 1900 + 300*(q % 2)), 1.86 + .119*q, .22, .1*(-1)**q, .06) for q in range(12)]; p(tin(2794, .6), 2.45, .22, .2, .3); p(tin(3136, .6), 3.30, .22, -.2, .3); p(grunido(1.1, 70, 31), 3.45, .40); p(croac(260, .16), 3.80, .30); p(aaa(380, .70, 70), 3.98, .40); p(AS.boing(260, 640, .16), 4.66, .30)
        p(clac_mandibula(.9), 4.95, 1.0, 0, .25); p(pum(120, 50, .3), 4.95, .55); p(splat(.25, 1.2), 5.02, .22, .2); p(ras(.18, 700), 5.20, .16); p(hm(GR*1.2, .5, 12), 5.45, .30); p(paticas(1.15, 6), 5.50, .20)
    if i == 5: p(ronca(), .15, .55, 0, .22); p(ronca(), 2.75, .55, 0, .22); [p(croac(f, .30, 71 + q, .8), a, .08, .5) for q, (f, a) in enumerate(((120, 1.6), (170, 2.3), (120, 4.2), (170, 4.8)))]
    if i == 6:
        for q in range(6): p(pisoton(q), .617*q + .02, .42, (-.12, .12)[q % 2])
        [p(baston(), 1.233*q + .03, .34, .15) for q in range(3)]; [p(jaula(), 1.233*q + .06, .08, .15) for q in range(3)]; p(paticas(3.5, 3.2, 480), .05, .10, -.3); p(hm(GR, .5, 14), 1.5, .20)
    if i == 7:
        for q in range(8): p(pisoton(q, .9), .32*q + .01, .62, (-.12, .12)[q % 2]); p(splat(.22, 1.1, 86 + q), .32*q + .03, .14)
        p(rugido(1.0, GR*.8, 23), .30, .42); p(rugido(.8, GR*.75, 24), 1.60, .34); p(aaa(400, .9, 72), .5, .16, -.4); p(iii(600, .9, 73), .9, .13, -.5); p(junto(*[(.16*q, jaula(), .8) for q in range(15)]), .05, .07)
    if i == 8: [p(pisoton(q), .5*q + .02, .30, (-.15, .15)[q % 2]) for q in range(4)]; p(grunido(1.4, 60, 32), .25, .40)
    if i == 9:
        p(tin(2400, .4), .08, .20); p(rey(.24, [(0, GR*1.6), (1, GR*2.3)], [(0, 'o'), (1, 'o')], .4, 52), .12, .44); p(corneta(), .36, .38, -.35, .28); p(fuu(.2, 300, 1100), .62, .22); p(baston(), .985, .70, .2); p(pum(120, 50, .3), .985, .55, .2); p(tu(), 1.00, .80, 0, .28); p(jaula(), 1.02, .14); p(grunido(.6, 64, 33), 1.75, .32); p(remo(), 2.06, .20)
    if i == 10:
        p(rey(.50, [(0, GR), (1, GR*1.8)], [(0, 'o'), (1, 'a')], .6, 53, .2), .08, .36); p(tajo_aire(.30), .56, .60); g(remo(), .755, .95); g(pum(110, 36, .7), .755, 1.0, 0, .22); g(splat(.6, .8), .77, .55); g(cachetada(), .755, .35); p(jaula(), .80, .20); g(AS.resorte(170, .6), 1.28, .18, .3); p(grunido(.4, 66, 34), 1.15, .24)
    if i == 11:
        p(rey(.42, [(0, GR*1.1), (1, GR*1.9)], [(0, 'a'), (1, 'a')], .7, 54, .3), .10, .42); p(fuu(.16, 400, 1800), .42, .36); g(clac_mandibula(.8), .555, 1.0, 0, .22); g(pum(130, 48, .35), .555, .70); g(grunido(.55, 74, 35), .60, .46); [g(junto((0, ras(.08, 900), 1), (0, AS.hojas(.10), .5)), .64 + .119*q, .24, (-.3, .3)[q % 2]) for q in range(4)]; g(AS.resorte(180, .6), 1.08, .20, .3)
    if i == 12:
        p(AS.estira(.36, 70, 130), .06, .16); p(tajo_aire(.62), .54, .90, -.3); p(tajo_aire(.50), .70, .60, .3); p(aaa(420, .62, 74), .52, .34, .3); p(iii(660, .62, 75), .54, .28, -.3); g(cachetada(), .76, .75, .4); g(pum(150, 60, .3), .76, .60, .4); g(cachetada(), .88, .75, -.4); g(pum(140, 55, .3), .88, .60, -.4)
        g(AS.resorte(170, .6), .80, .16, .4); g(AS.resorte(150, .6), .96, .16, -.4); p(ras(.25, 500), 1.10, .22); [p(AS.pajaro(q), 1.35 + .15*q, .06, .3) for q in range(4)]; p(hm(GR*.9, .4, 15), 1.40, .30)
    if i == 13:
        p(rugido(.62, GR*.95, 25), .16, .44); p(corneta(mal=.9), .32, .30, -.35, .28); g(burbujeo(.5, 6), .60, .16, .2); p(baston(), 1.115, .75, .2); g(pum(105, 36, .6), 1.115, .85, .1, .22); g(burbujeo(.95, 16, 87), 1.15, .46, .1); g(sube_barro(.42), 1.62, .80, .1); g(splat(.5, .8, 88), 1.74, .50, .1); g(AS.boing(300, 520, .14), 1.80, .16, .2)
        g(fauces(), 2.13, 1.0, .1, .25); g(fauces(1.15), 2.45, .55, .1, .2); g(fauces(1.25), 2.71, .48, .1, .2); g(burbujeo(.65, 12, 89), 2.95, .30, .1); g(gulp(), 3.10, .34, .1); p(risa(4, .1923*2, GR*1.45, 7), 2.86, .58, 0, .24)
    if i == 14:
        for q, a in enumerate((.42, .74, 1.06)): p(pisoton(q, .85), a, .80, (.15, -.15)[q % 2]); p(grunido(.24, 70 + 8*q, 36 + q), a - .12, .42); p(chapas(q), a + .02, .14)
        p(bufa(.40), .56, .40); p(bufa(.36), 1.18, .36); p(fuu(.4, 200, 900), 1.12, .22); p(rugido(1.15, GR, 26), 1.52, .66, 0, .30); g(pum(90, 34, .8), 1.66, .50); p(chapas(2), 1.38, .22); p(paticas(.26, 8), 1.28, .18); p(iii(560, .4, 76), 1.62, .16, -.4)
    if i == 15: g(cachetada(), 0, .60, -.1); g(pum(150, 60, .22), 0, .50); p(ay(), .03, .55); p(chapas(), .06, .20)
    if i == 16:
        g(cachetada(), 0, .85, 0, .2); g(pum(150, 40, .5), 0, .90); p(ay(48), .04, .70); p(pisoton(0), .26, .50); p(pisoton(1), .42, .44); p(chapas(1), .33, .46, 0, .3); p(madera(900, .07), .34, .26); p(hm(GR*1.4, .35, 16), .60, .30); p(chapas(3), 1.38, .30); p(bufa(.4), 1.35, .44); p(grunido(.5, 60, 39), 1.48, .36)
    if i == 17: [p(AS.pajaro(q % 3), .05 + .2*q, .08, .6*math.sin(TAU_*.5*(.05 + .2*q)), .3) for q in range(11)]; p(tobogan(150, 210, 2.2, .13, 1.0), .02, .09); p(rey(1.2, [(0, GR*1.2), (.5, GR*1.5), (1, GR*1.1)], [(0, 'o'), (.5, 'u'), (1, 'o')], .3, 55, .1), .5, .26); p(paticas(2.2, 6), .1, .14, .3); p(aaa(300, .3, 77), 1.4, .10, .4)
    if i == 18:
        p(fuu(.2, 300, 1100), .22, .16); p(hm(GR*1.2, .7, 17), .95, .34); [Z.poner(timpani(98, .5), t0 + 1.02 + .10*q, .10 + .035*q, 0, .25) for q in range(9)]; p(fuu(.12, 500, 1800), 1.90, .30); p(pum(120, 45, .5), 2.02, .80, 0, .25); p(tin(1568, .8), 2.03, .20, -.2, .35); p(risa(5, .5263, GR*1.45, 8), 2.82, .74, 0, .24); p(aplauso_sapo(2.5), 2.55, .26, .3); p(croac(230, .18), 3.0, .16, .4); p(croac(160, .18), 3.9, .16, .3); p(hm(GR, .4, 18), 5.1, .20)
    if i == 19:
        p(rugido(.80, GR*1.25, 27), .10, .60); [p(chapas(q), .12 + .14*q, .10) for q in range(5)]; p(iii(520, .4, 78), .82, .20, -.4); p(aaa(330, .4, 79), .84, .20, .4); p(remo(), 1.05, .46, .3); p(jaula(), 1.10, .30, .3); g(derrumbe(), 1.42, 1.0, 0, .3); g(pum(110, 40, .4), 1.64, .40); p(corona_rueda(), 1.72, .40, -.3, .25); p(luciernagas(), 1.35, .16, .3, .45)
        p(gulp(), 2.10, .22, -.4); p(paticas(.55), 2.30, .20, -.3); p(chapas(1), 3.06, .22, -.2); p(AS.boing(260, 620, .18), 3.18, .28, -.1); p(chapas(2), 3.92, .36, 0, .3); p(croac(270, .22, 92, 1.6), 4.08, .34); p(corneta((('G4', 0, .11), ('G4', .13, .11), ('D5', .26, .50)), .25, .10), 4.20, .34, 0, .3); p(aplauso_sapo(.9, 4.4), 4.2, .20, .4); p(croac(170, .2, 93), 4.72, .24, .4)
    if i == 20: p(corneta((('D5', 0, .22), ('Bb4', .25, .22), ('G4', .50, .22), ('D5', .75, .60)), .2, .10), .15, .24, 0, .3); [p(croac(*q, 94 + k, 1.5), a, .20, pa) for k, (q, a, pa) in enumerate((((270, .2), .5, 0), ((165, .2), 1.0, .4), ((280, .2), 1.5, 0), ((165, .2), 2.0, .4), ((290, .22), 2.5, 0)))]; p(aplauso_sapo(3.2, 4.0), .1, .18, .4); p(luciernagas(), 1.0, .08, .3, .45)
def ajem_(): return junto((0, rey(.20, [(0, GR*1.3), (1, GR*1.1)], [(0, 'a'), (1, 'e')], .6, 56), 1), (.26, rey(.34, [(0, GR*1.1), (1, GR*.85)], [(0, 'e'), (1, 'm')], .5, 57), .9))


# ------------------------------------------------------------------------------ la marcha del tirano: pomposa, en sol menor
MEL = [[('D5', 0, .9), ('G4', 1, .7), ('A4', 1.75, .25), ('Bb4', 2, .9), ('G4', 3, .9)], [('D5', 0, .7), ('D5', .75, .25), ('Eb5', 1, .9), ('D5', 2, 1.4)], [('C5', 0, .9), ('A4', 1, .7), ('Bb4', 1.75, .25), ('C5', 2, .9), ('A4', 3, .9)], [('Bb4', 0, .7), ('A4', .75, .25), ('G4', 1, .9), ('D4', 2, 1.4)],
       [('Eb5', 0, .9), ('G4', 1, .7), ('Bb4', 1.75, .25), ('Eb5', 2, .9), ('D5', 3, .9)], [('C5', 0, .7), ('D5', .75, .25), ('Eb5', 1, .9), ('G5', 2, 1.4)], [('F#5', 0, .9), ('D5', 1, .7), ('C5', 1.75, .25), ('A4', 2, .9), ('C5', 3, .9)], [('Bb4', 0, .7), ('A4', .75, .25), ('G4', 1, .9), ('G4', 2, 1.4)]]
ACO = ['Gm', 'Gm', 'D', 'Gm', 'Eb', 'Cm', 'D', 'Gm']
MEL2 = [[('G4', 0, .5), ('G4', .5, .5), ('Bb4', 1, .5), ('D5', 1.5, .9), ('C#5', 2.5, .5), ('D5', 3, .9)], [('G5', 0, .7), ('F5', .75, .25), ('Eb5', 1, .5), ('D5', 1.5, .5), ('Bb4', 2, .9), ('G4', 3, .9)], [('Eb5', 0, .5), ('Eb5', .5, .5), ('G5', 1, .5), ('Bb5', 1.5, .9), ('A5', 2.5, .5), ('G5', 3, .9)], [('F#5', 0, .7), ('G5', .75, .25), ('A5', 1, .5), ('F#5', 1.5, .5), ('D5', 2, 1.4)],
        [('G4', 0, .5), ('Bb4', .5, .5), ('D5', 1, .5), ('G5', 1.5, .9), ('F5', 2.5, .5), ('D5', 3, .9)], [('Eb5', 0, .5), ('C5', .5, .5), ('G5', 1, .9), ('Eb5', 2, .5), ('D5', 2.5, .5), ('C5', 3, .9)], [('D5', 0, .5), ('F#5', .5, .5), ('A5', 1, .5), ('C6', 1.5, .9), ('Bb5', 2.5, .5), ('A5', 3, .9)], [('G5', 0, .7), ('D5', .75, .25), ('Bb4', 1, .9), ('G4', 2, 1.4)]]
ACO2 = ['Gm', 'Gm', 'Eb', 'D', 'Gm', 'Cm', 'D', 'Gm']
def corte_real(M, t0, t1, tipo, vol):
    """Lo que la hace marcha: timbales en los tiempos fuertes, un redoble cada cuatro compases y metales que contestan."""
    P = AS.PUL; k = 0
    while t0 + 4*k*P < t1 - .1:
        b = t0 + 4*k*P; q = lambda x, a, v, pan=0.0: M.poner(x, b + a*P, v*vol, pan, .22) if b + a*P < t1 - .05 else None; r_ = raiz((ACO2 if tipo == 'pelea' else ACO)[k % 8], 36)
        for a in ((0, 2) if tipo != 'pelea' else (0, 1.5, 2, 3.5)): q(timpani(frec(r_ + (12 if r_ < 40 else 0)), .8), a, .50 if tipo != 'calma' else .30)
        if k % 4 == 3: [q(timpani(98, .6), 3 + .125*j, .16 + .05*j) for j in range(8)]
        if tipo != 'calma' and k % 2 == 1: [q(metal(frec(m), P*.55, .7), a, .20, .25) for m in voces((ACO2 if tipo == 'pelea' else ACO)[k % 8], 55, 3) for a in (2, 2.75, 3)]
        k += 1

def pista(ESC, FPS):
    AS.MEL, AS.ACO, AS.MEL2, AS.ACO2, AS.PUL = MEL, ACO, MEL2, ACO2, .43
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    S.poner(pantano(total + .3), 0, .15, 0, .3); s = lambda i, a=0.0: float(t0[i]) + a
    for a, b, tipo, v in ((0, s(5), 'calma', .74), (s(5), s(6), 'calma', .45), (s(6), s(9), 'paseo', .62), (s(9), s(17), 'pelea', .52), (s(18), s(19), 'baile', .66), (s(20), total, 'baile', .55)):
        AS.tramo(M, a, b, tipo, v)
        if (a, b) != (s(5), s(6)): corte_real(M, a, b, tipo, v)
    ir = respuesta_sala(1.5, .5, 9); out = []
    for Z, q in ((S, 1.0), (M, 1.0)):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append((Z.seco + moj*.9)*q)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.4); x = sfx*.95 + mus*du*.82; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 32), -16.5, .86)

def junta(salida):
    import tirano_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import tirano_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
