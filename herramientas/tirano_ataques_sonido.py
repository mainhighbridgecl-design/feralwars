"""Sonido del video de los ataques del Cocodrilo tirano. Usa la voz, la corte y la marcha de tirano_sonido.py y suma lo de los ataques
nuevos: el golpe de golf, el trampolín, la corona gigante que suena a campana, las luciérnagas que tocan una escala, la burbuja, la ola.

Uso: python3 herramientas/tirano_ataques_sonido.py pista salida.wav     |     efecto salida.wav nombre [args]
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from tirano_sonido import *
import tirano_sonido as TS
from tirano_ataques import GOLPES, LLU_T
TA = 2*math.pi

# ------------------------------------------------------------------------------ cosas nuevas
def cae(seg=.6, f0=1500, f1=330): return tobogan(f0, f1, seg, .012, 9, 1.0)          # silbido de lo que viene cayendo
def tumbo(k=0): return pico(mix(madera(300 + 40*(k % 3), .16), golpe_seco(190, 80, .16, .5, 2200)*.8, ras(.10, 900)*.4))          # el muñeco contra el piso
def golf(): return pico(mix(madera(980, .06)*.9, cachetada()*.8, golpe_seco(260, 110, .14, .5, 3200)*.7, pop(640, .06)*.5))
def trampolin(): return pico(mix(AS.resorte(120, .8)*.9, AS.boing(150, 760, .34)*.9, pum(90, 60, .2)*.5))
def tierra_rota(seg=.9): return pico(mix(derrumbe(), crepitar(min(seg, .5), 90, 1.0)*.5, paso_banda(ruido(int(.35*SR), 101), 300, 2600)*np.exp(-np.arange(int(.35*SR))/SR/.07)*1.8))
def remolino(seg=1.25, hz=2.6):
    """El giro de la muerte: viento y barro que pasan una vez por vuelta."""
    n, t = T(seg); e = np.interp(t/seg, [0, .15, .8, 1], [0, 1, 1, 0]); v = (.35 + .65*np.abs(np.sin(np.pi*hz*t))**1.5); return pico((paso_banda(ruido(n, 102), 260, 1900)*v + paso_banda(ruido(n, 103), 90, 420)*.8*v[::-1])*e)
def filo(k=0, seg=.22): n, t = T(seg); return pico(paso_banda(ruido(n, 200 + k), 380, 3600)*np.exp(-t/.045) + madera(740 - 60*k, seg)*.8)          # la parte del golpe que se oye en el teléfono
def gong(f=196, seg=2.2):
    """La corona del tamaño de una casa cuando toca el piso: campana de lata, con golpe."""
    return pico(mix(metalico(f, seg, (1, 1.51, 2.09, 2.76, 3.9, 5.2), 2.6)*.9, metalico(f*2.02, seg*.6, (1, 1.4, 2.3), 4.0)*.5, pum(110, 36, .8, 1800)*1.0, chapas(1)*.4))
def apreta(): return pico(mix(metalico(233, .8, (1, 1.51, 2.09, 2.76), 5.0)*.8, pum(120, 44, .4, 1600), splat(.3, .9, 104)*.5))
def haz(seg=.9): return pico(junto(*[(.03*i, campana(frec(nota(q)), seg, .7), .6) for i, q in enumerate(('G4', 'D5', 'G5', 'Bb5', 'D6'))]))
ESCALA = ('G5', 'A5', 'Bb5', 'C6', 'D6', 'Eb6', 'F#6', 'G6', 'A6', 'Bb6')
def bicho(i): return pico(mix(campana(frec(nota(ESCALA[i])), .5, .5), pop(900 + 60*i, .05)*.5, fuu(.08, 900, 3800)*.35))
def bichos_salen(): return pico(junto(*[(.040*i, campana(frec(nota(ESCALA[(i*3) % 10])), .4, .4), .5) for i in range(10)], (0, zumbido_(1.1), .35)))
def zumbido_(seg=1.0): n, t = T(seg); f = 230*(1 + .06*np.sin(TA*7*t)); return pico(np.sign(np.sin(TA*np.cumsum(f)/SR))*negra(seg, .1, .3)*.4 + sen(f*2)*negra(seg, .1, .3))
def burbuja_crece(seg=.88): return AS.globo(seg, 170, 420)
def burbuja_flota(seg=1.2): n, t = T(seg); return pico(sen(300*(1 + .22*np.sin(TA*2.4*t) + .25*t/seg))*negra(seg, .1, .25))
def revienta(): return pico(mix(pop(520, .10), paso_alto(ruido(int(.10*SR), 105), 1400)*np.exp(-np.arange(int(.10*SR))/SR/.016)*1.3, junto(*[(.05 + .045*i, pop(700 + 130*(i % 4), .05), .4 - .04*i) for i in range(7)])))
def ola(seg=1.75):
    """La ola de barro: crece desde abajo, ruge y se cae."""
    n, t = T(seg); e = np.interp(t/seg, [0, .35, .86, 1], [0, .8, 1, .2]); x = paso_banda(ruido(n, 106), 70, 600)*1.4 + paso_banda(ruido(n, 107), 400, 2400)*.55*(.6 + .4*np.sin(TA*6*t)); return pico(x*e + sen(barrido(seg, 42, 74, 1.0))*.5*e)
def rema(): return pico(mix(ras(.34, 700), splat(.45, 1.0, 108), fuu(.36, 180, 800, .5)*.7))
def sapo_cae(i): return junto((0, cae(.32, 1300 - 60*i, 420), .35), (.36, splat(.40, 1.05 + .05*(i % 3), 110 + i), 1.0), (.36, pum(140, 60, .2, 1500), .55), (.52, croac(150 + 28*i, .18, 120 + i, 1.4), .55))

# ------------------------------------------------------------------------------ qué suena en cada ataque (los segundos salen de GOLPES)
def efectos(Z, clip, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev); G = GOLPES.get(clip, [0]*12)
    if clip == 'Te_vio': TS.efectos(Z, 9, t0, dur)
    if clip == 'Remazo':
        p(grunido(.24, 72, 130), .06, .36); p(rey(.46, [(0, GR), (1, GR*1.9)], [(0, 'o'), (1, 'a')], .6, 53, .2), .24, .44); p(fuu(.24, 250, 900), .28, .40); p(pisoton(0, .8), .29, .40); p(tajo_aire(.30), .56, .75)
        p(remo(), G[0], .95); p(tierra_rota(), G[0], .95, 0, .26); p(cachetada(), G[0], .40); p(tumbo(), G[0] + .02, .40); p(chapas(), .84, .16); p(jaula(), .80, .18); p(AS.resorte(170, .6), 1.46, .26, .3); p(grunido(.4, 66, 34), 1.20, .26)
    if clip == 'Mordida':
        for i, (g, v) in enumerate(zip(G, (.70, .85, 1.0))): p(fuu(.12, 400, 1800), g - .11, .30 + .08*i); p(clac_mandibula(1.05 - .12*i), g, v, 0, .2); p(filo(i), g, .60 + .20*i); p(pum(150 - 14*i, 50, .30, 1500), g, .40 + .22*i); p(rey(.13, [(0, GR*(1.2 + .2*i)), (1, GR*1.6)], [(0, 'a'), (1, 'a')], .7, 54 + i, .3), max(.02, g - .20), .28 + .06*i)
        p(AS.cronch(), G[2] + .01, .55); p(grunido(.50, 74, 35), .98, .55); [p(junto((0, ras(.08, 900), 1), (0, AS.hojas(.10), .5)), .99 + .113*q, .28, (-.3, .3)[q % 2]) for q in range(4)]; p(jo(GR*1.6, .2, 61), 1.46, .40); p(fuu(.5, 300, 1200), 1.50, .34, .3); p(tumbo(1), 2.0, .40, .4)
    if clip == 'Coletazo':
        p(AS.estira(.36, 70, 130), .06, .16); p(tajo_aire(.62), .52, .95, -.3); p(tajo_aire(.50), .70, .70, .3); p(aaa(420, .62, 74), .52, .34, .3); p(iii(660, .62, 75), .54, .28, -.3)
        for g, pa in zip(G, (.4, -.4)): p(cachetada(), g, .80, pa); p(pum(150, 55, .35, 1500), g, .70, pa); p(splat(.4, 1.1, 131), g, .40, pa); p(cae(.42, 500, 900), g + .05, .10, pa); p(tumbo(), g + .62, .42, pa*1.4)
        [p(splat(.2, 1.4, 132 + q), 1.10 + .09*q, .16, (-.5, .5)[q % 2]) for q in range(4)]; [p(AS.pajaro(q), 1.40 + .15*q, .06, .3) for q in range(3)]; p(hm(GR*.9, .4, 15), 1.45, .28)
    if clip == 'Tunda':
        p(grunido(.3, 70, 133), .04, .36)
        for i, g in enumerate(G[:2]): p(tajo_aire(.26), g - .16, .60, (.3, -.3)[i]); p(remo(), g, .80, (-.2, .2)[i]); p(cachetada(), g, .65, (-.2, .2)[i]); p(pum(140, 55, .25, 1500), g, .50); p(jo(GR*(1.3 + .15*i), .16, 134 + i), g - .04, .40); p(AS.resorte(190 + 30*i, .35), g + .05, .18)
        p(tajo_aire(.60), 1.16, .85, -.4); p(aaa(400, .55, 136), 1.16, .28, .3); p(iii(640, .55, 137), 1.18, .24, -.3); p(rey(.42, [(0, GR*1.2), (1, GR*2.1)], [(0, 'a'), (1, 'a')], .7, 138, .2), 1.24, .46)
        p(remo(), G[2], 1.0); p(filo(3), G[2], 1.0); p(pum(125, 38, .6, 1800), G[2], .80, 0, .24); p(cachetada(), G[2], .70); p(cae(.55, 480, 1100), G[2] + .06, .14, .3); p(tumbo(2), 2.40, .46, .5); p(tumbo(1), 2.66, .22, .5); p(hm(GR*1.1, .4, 139), 2.46, .28)
    if clip == 'Sapazo':
        p(madera(1900, .05), .06, .45); p(gulp(), .12, .30, -.2); p(paticas(.42), .14, .24, -.2); p(rey(.55, [(0, GR*1.0), (.5, GR*1.3), (1, GR*1.1)], [(0, 'm'), (1, 'm')], .3, 140), .78, .34); [p(pop(300 + 40*q, .05), a, .20, -.2) for q, a in enumerate((.86, 1.0, 1.14))]; p(tin(2960, .5), .98, .16, 0, .3); p(iii(480, .30, 141), 1.42, .16, -.2)
        p(AS.estira(.30, 80, 150), 1.38, .14); p(tajo_aire(.26), 1.74, .80); p(golf(), G[0], 1.0, -.1, .22); p(pum(130, 50, .3, 1800), G[0], .60); p(aaa(520, .30, 142), G[0] + .03, .55, .1); p(AS.boing(260, 720, .2), G[1], .40, .3); p(remo(), G[1], .60, .3); p(cachetada(), G[1], .55, .3); p(aaa(380, .42, 143), 2.20, .30, .2)
        p(tumbo(), 2.40, .44, .4); p(splat(.35, 1.2, 144), 2.66, .34, -.1); p(gulp(), 2.72, .26, -.1); [p(AS.pajaro(q), 2.80 + .15*q, .08, -.1, .3) for q in range(4)]; p(AS.silbido([('D6', 0, .14), ('G6', .16, .30)]), 2.30, .20, 0, .25); p(risa(3, .22, GR*1.4, 145), 2.62, .40); p(paticas(.55, 7), 3.06, .22, -.3)
    if clip == 'Giro_muerte':
        p(baston(), .20, .50, .2); p(rugido(.42, GR*1.2, 146), .16, .50); p(chapas(1), .40, .24); p(clac_mandibula(.75), G[0], 1.0, 0, .24); p(filo(4), G[0], 1.0); p(filo(5), G[1], .45); p(pum(125, 44, .45, 1800), G[0], .85); p(AS.cronch(), G[0], .50); p(splat(.4, .9, 147), G[0] + .03, .40)
        p(remolino(1.30), .82, 1.0, 0, .2); [p(splat(.22, 1.2, 148 + q), .98 + .19*q, .32, (-.4, .4)[q % 2]) for q in range(6)]; [p(tumbo(q), 1.02 + .32*q, .26) for q in range(3)]; p(grunido(1.1, 78, 154), .86, .50); p(chapas(2), 1.52, .44, -.4); p(gulp(), 1.60, .18, -.4)
        p(jo(GR*1.5, .22, 155), G[1] - .03, .46); p(fuu(.45, 300, 1300), G[1], .40, .2); p(tumbo(), 2.67, .44, .4); p(pisoton(0), 2.82, .55); p(fuu(.2, 500, 1500), 2.84, .16, -.2); p(chapas(), 3.22, .42); p(hm(GR*1.2, .45, 156), 3.36, .30)
    if clip == 'Panzazo':
        p(gulp(), .10, .26, -.2); p(paticas(.40, 7), .06, .22, -.2); p(jo(GR*1.4, .16, 157), .50, .36); p(puf(), .84, .36); p(splat(.3, 1.1, 158), .84, .30); p(AS.estira(.22, 90, 60), .86, .22); p(trampolin(), 1.07, .95, 0, .24); p(aaa(520, .25, 159), 1.10, .24, -.1)
        p(rey(.80, [(0, GR*1.3), (.4, GR*2.4), (1, GR*2.0)], [(0, 'u'), (.3, 'i'), (1, 'i')], .35, 160, .15), 1.18, .50); p(cae(.58, 1500, 260), 1.50, .34); p(iii(600, .36, 161), 1.72, .20, -.4)
        p(tierra_rota(), G[0], 1.0, 0, .32); p(filo(10), G[0], .7); p(splat(.7, .7, 162), G[0], .80); p(cachetada(), G[0], .60); p(pum(95, 30, 1.0, 1200), G[0], .95); p(chapas(1), G[0] + .10, .22); [p(tumbo(q), 2.42 + .13*q, .16, (-.4, .4)[q % 2]) for q in range(4)]; p(hm(GR*1.2, .55, 163), 2.44, .42); p(pisoton(1), 3.44, .50); p(AS.boing(240, 620, .16), 3.42, .30, .2)
    if clip == 'Ira':
        TS.efectos(Z, 14, t0, dur); p(tierra_rota(.6), 1.06, .55); p(fuu(.8, 200, 900), 1.70, .34); p(ras(.6, 700), 1.85, .24, .3); p(tumbo(), 2.62, .40, .4)
    if clip == 'Fauces':
        p(rugido(.62, GR*.95, 25), .16, .46); p(corneta(mal=.9), .32, .32, -.35, .28); p(burbujeo(.5, 6), .60, .16, .2); p(baston(), 1.115, .75, .2); p(pum(105, 36, .6, 1500), 1.115, .85, .1, .22); p(burbujeo(.95, 16, 87), 1.15, .46, .1); p(sube_barro(.42), 1.56, .90, .1); p(tierra_rota(.6), 1.74, .60, .1); p(rugido(.40, GR*.7, 164), 1.76, .42, .1)
        p(fauces(), G[0] - .01, 1.0, .1, .25); p(filo(6), G[0], 1.1, .1); p(filo(7), G[1], .85, .1); p(filo(8), G[2], .70, .1); p(clac_mandibula(.6), G[0], .80, .1); p(derrumbe(), G[1] - .01, .75, .1, .25); p(fauces(1.15), G[1], .55, .1, .2); p(fauces(1.25), G[2] - .01, .45, .1, .2); p(burbujeo(.65, 12, 89), 2.95, .30, .1); p(gulp(), 3.10, .36, .1); p(risa(4, .1923*2, GR*1.45, 7), 2.86, .58, 0, .24)
    if clip == 'Luciernagas':
        p(madera(1500, .05), .53, .40, .1); p(jaula(), .55, .60, .1); p(bichos_salen(), .62, .55, 0, .40); p(hm(GR*1.3, .5, 165), .78, .26); p(haz(.9), 1.24, .26, 0, .45); p(fuu(.2, 300, 1200), 1.66, .34)
        for i, g in enumerate(G): p(fuu(.24, 700, 3200), g - .26, .12, (-.4, .4)[i % 2]); p(bicho(i), g, .50 + .02*i, .2, .30); p(pum(210 + 8*i, 110, .10, 2400), g, .26, .2)
        p(junto(*[(0, campana(frec(nota(q)), 1.1, .7), .5) for q in ('G5', 'Bb5', 'D6', 'G6')]), 3.115, .50, .2, .4); p(pum(130, 46, .5, 2000), 3.115, .85, .2, .24); p(cachetada(), 3.115, .40, .2); p(tumbo(), 3.67, .40, .4); p(AS.silbido([('G6', 0, .12), ('D6', .14, .22)]), 3.24, .24, 0, .25); p(brillitos(('G7', 'D7', 'Bb6', 'G6', 'D6'), .05), 3.50, .26, .1, .35); p(jaula(), 3.94, .40, .1)
    if clip == 'Burbuja':
        p(rey(.62, [(0, GR*1.1), (1, GR*2.0)], [(0, 'a'), (1, 'a')], .15, 166, .8, ((0, 0), (.5, .7), (1, .2))), .08, .32); p(soplido(.60, 500, 2200, .8, .8), .08, .34); p(gulp(), .68, .24); p(burbuja_crece(.90), .76, .46, .1, .25); p(pop(210, .16), 1.72, .50, .1); p(burbuja_flota(.55), 1.74, .26, .1, .35)
        p(AS.glup(), G[0], .65, .2, .25); p(splat(.3, 1.6, 167), G[0], .24, .2); p(burbuja_flota(1.0), 2.34, .24, .2, .40); p(hm(GR*1.5, .6, 168), 2.40, .28); p(AS.estira(.22, 200, 380), 3.10, .14); p(revienta(), G[1], .95, .2, .35); p(cachetada(), G[1], .30, .2); p(cae(.32, 1100, 300), G[1] + .02, .22, .2); p(tumbo(), G[2], .60, .2); p(pum(120, 50, .3, 1600), G[2], .55, .2); p(tumbo(1), G[2] + .26, .26, .2); p(risa(4, .2083, GR*1.5, 169), 3.70, .60, 0, .24); p(croac(230, .16, 170), 3.95, .14, -.4)
    if clip == 'Marea':
        p(fuu(.3, 200, 800), .12, .30); p(baston(), .46, .40, -.2)
        for a, v in ((.50, .70), (1.38, .95)): p(rema(), a, v, -.2); p(rey(.34, [(0, GR*1.1), (1, GR*1.7)], [(0, 'o'), (1, 'a')], .6, 171, .2), a - .02, .44); p(burbujeo(.5, 14, 172), a + .05, .30, -.2); p(aaa(300, .18, 173), a + .10, .14, .4)
        p(ola(1.80), 1.46, 1.0, .1, .25); p(rugido(.7, GR*.75, 174), 1.80, .34, .1); p(pum(110, 38, .6, 1800), G[0], .85, .1, .2); p(splat(.6, .8, 175), G[0], .80, .1); p(cachetada(), G[0], .45, .1); [p(tumbo(q), 2.45 + .22*q, .18, .2) for q in range(3)]; p(derrumbe(), 3.08, .60, .4); p(splat(.8, .9, 176), 3.06, .85, .4); p(tumbo(), 3.36, .40, .5); p(hm(GR*1.1, .5, 177), 3.10, .34)
    if clip == 'Lluvia_sapos':
        p(corneta(), .20, .30, -.35, .28); p(rugido(.78, GR*1.05, 178), .46, .62, 0, .34); [p(cae(.5, 1700, 900), 1.05 + .24*i, .05, (-.3, .3)[i % 2]) for i in range(6)]
        for i, g in enumerate(LLU_T): p(sapo_cae(i), g - .36, .78, (-.3, .2, 0, .4, -.4, .1)[i], .2)
        [p(splat(.25, 1.3, 180 + q), 2.62 + .24*q, .14, .2) for q in range(4)]; g = G[-1]; p(cae(.36, 1400, 500), g - .37, .26); p(splat(.35, 1.2, 185), g, .60); p(chapas(1), g + .01, .50); p(croac(210, .22, 186, 1.5), 3.44, .42); p(hm(GR*.9, .35, 187), 3.70, .30); p(puf(), 3.60, .10, -.4); p(grunido(.34, 70, 188), 4.02, .46); [p(chapas(q), 4.10 + .05*q, .22) for q in range(5)]; p(aaa(430, .30, 189), 4.18, .22, -.3)
    if clip == 'Corona_pesada':
        p(hm(GR*1.1, .3, 190), .06, .24); p(chapas(), .42, .40); p(fuu(.3, 300, 1500), .80, .50); p(jo(GR*1.7, .22, 191), .80, .46); p(tin(2350, .9), .90, .20, 0, .4); p(corneta(), .96, .42, -.35, .28); p(haz(1.0), 1.36, .34, .2, .45); p(cae(.44, 1300, 180), 1.62, .44, .2)
        p(gong(), G[0], 1.0, .1, .34); p(filo(9), G[0], .7, .1); p(tierra_rota(), G[0], .85, .1, .24); p(cachetada(), G[0], .50, .1)
        for i, g in enumerate(G[1:]): p(apreta(), g, .85, .1, .24); p(rey(.18, [(0, GR*1.3), (1, GR*1.0)], [(0, 'o'), (1, 'm')], .6, 192 + i), g - .05, .40)
        p(madera(1900, .05), 3.12, .34); p(fuu(.6, 250, 1300), 3.22, .44); [p(chapas(q), 3.30 + .10*q, .20) for q in range(5)]; p(AS.resorte(210, .6), 3.30, .24, .3); p(chapas(2), 3.95, .44, 0, .3); p(hm(GR*1.3, .5, 194), 4.02, .34)
    if clip == 'Celebra':
        q = lambda x, t, *a: p(x, t - 1.55, *a); q(fuu(.12, 500, 1800), 1.90, .30); q(pum(120, 45, .5, 1500), 2.02, .80, 0, .25); q(tin(1568, .8), 2.03, .20, -.2, .35); q(risa(5, .5263, GR*1.45, 8), 2.82, .78, 0, .24); q(aplauso_sapo(2.5), 2.55, .28, .3); q(croac(230, .18), 3.0, .16, .4); q(croac(160, .18), 3.9, .16, .3)

def pista(ESC, FPS):
    AS.MEL, AS.ACO, AS.MEL2, AS.ACO2, AS.PUL = MEL, ACO, MEL2, ACO2, .43
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i])
    S.poner(pantano(total + .3), 0, .13, 0, .3); s = lambda i: float(t0[i]); n = len(ESC); ira = [e['clip'] for e in ESC].index('Ira')
    for a, b, tipo, v in ((0, s(1), 'paseo', .50), (s(1), s(ira), 'pelea', .56), (s(ira + 1), s(n - 1), 'pelea', .60), (s(n - 1), total, 'baile', .62)): AS.tramo(M, a, b, tipo, v); corte_real(M, a, b, tipo, v)
    ir = respuesta_sala(1.5, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.6); x = sfx*.95 + mus*du*.80; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 32), -16.5, .86)

def junta(salida, crf='26'):
    import tirano_ataques_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import tirano_ataques_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
