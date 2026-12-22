"""Sonido del video de la Ardilla bellotera: efectos propios (sintetizados) para cada acción y una música traviesa que acompaña.

Lo usa ardilla_video.py junta. También sirve para sacar un efecto suelto: python3 herramientas/ardilla_sonido.py efecto salida.wav nombre
Para el juego: python3 herramientas/ardilla_sonido.py juego   (un .ogg por animación en juego/audio/efectos/ardilla_*.ogg)
"""
import json, math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, chispas, crepitar, voz
PUL = .40          # 150 pulsos por minuto: el mismo del baile
JUEGO = False      # True: sin los golpes en el muñeco ni los que recibe (esos los pone el juego cuando pasan de verdad)


# ------------------------------------------------------------------------------ voces y ruiditos de la ardilla
def env(n, a=.004, c=.05): t = np.arange(n)/SR; return np.minimum(t/a, 1)*np.exp(-t/c)
def pico(x, v=1.0): return x/(np.max(np.abs(x)) + 1e-9)*v
def chillido(f0, f1, seg, trino=0.0, curva=1.0):
    """Vocecita: agudo con armónicos, algo de aire y trino."""
    n, t = T(seg); f = barrido(seg, f0, f1, curva)*(1 + .012*np.sin(2*np.pi*31*t)); x = sen(f) + .50*sen(2*f) + .22*sen(3*f) + .10*sen(4*f); x += .12*paso_banda(ruido(n), 2500, 7000); e = np.minimum(t/.010, 1)*np.minimum((seg - t)/.030, 1)
    return pico(x*np.clip(e, 0, 1)*(1 - trino*.5 + trino*.5*np.sin(2*np.pi*24*t)))
def risita(n_=9, paso_=.192, f=1250):
    y = np.zeros(int((n_*paso_ + .3)*SR))
    for i in range(n_): x = chillido(f*(1 - .035*i)*(1.10 if i % 2 else 1), f*(.80 - .02*i), .105)*(1 - .055*i); a = int(i*paso_*SR); y[a:a + len(x)] += x
    return y
def paso_(k=0, f=165): return pico(golpe_seco(f + 14*k, f*.55, .075, .9, 1500))
def boing(f0=260, f1=560, seg=.13): n, t = T(seg); return pico(sen(barrido(seg, f0, f1, .7)*(1 + .05*np.sin(2*np.pi*22*t)))*env(n, .004, seg/2.2))
def resorte(f=150, seg=.7): n, t = T(seg); return pico(sen(f*(1 + .55*np.sin(2*np.pi*11*t)*np.exp(-t/.25)))*np.exp(-t/.20) + .4*sen(2.7*f*(1 + .4*np.sin(2*np.pi*11*t)*np.exp(-t/.2)))*np.exp(-t/.12))
def pop(f=520, seg=.075): n, t = T(seg); return pico(sen(f*(1 + 1.4*t/seg))*np.exp(-t/.018)*np.minimum(t/.0015, 1))
def glup(): return mix(pop(210, .10)*.9, np.concatenate([np.zeros(int(.085*SR)), pop(330, .09)*.7]))
def madera(f=720, seg=.12): n, t = T(seg); return pico((np.sin(2*np.pi*f*t)*np.exp(-t/.022) + .6*np.sin(2*np.pi*2.72*f*t)*np.exp(-t/.010) + .3*np.sin(2*np.pi*5.2*f*t)*np.exp(-t/.005))*np.minimum(t/.0008, 1) + .25*paso_banda(ruido(n), 2000, 7000)*np.exp(-t/.004))
def coco(): return pico(mix(madera(395, .32)*1.0, madera(560, .25)*.8, golpe_seco(190, 120, .16, .3, 1500)*.8, np.concatenate([np.zeros(int(.012*SR)), metalico(1180, .5, dec=7)*.12])))
def tin(f=2093, seg=.7): return pico(metalico(f, seg, (1, 2.0, 2.76, 5.4), 6.5))
def brillitos(notas=('E6', 'G6', 'C7', 'E7'), paso=.055):
    y = np.zeros(int((len(notas)*paso + 1.4)*SR))
    for i, q in enumerate(notas): x = campana(frec(nota(q)), .25, .7); a = int(i*paso*SR); y[a:a + len(x)] += x[:len(y) - a]
    return pico(y)
def fuu(seg=.22, f0=500, f1=2600, pico_=.45): return pico(soplido(seg, f0, f1, .8, pico_))
def ras(seg=.075, f=1900): n, t = T(seg); return pico(paso_banda(ruido(n), f*.45, f*2.2)*np.minimum(t/.004, 1)*np.exp(-t/(seg/3)))
def cronch(): n, t = T(.07); return pico(paso_banda(ruido(n), 1500, 6500)*np.exp(-t/.012) + .7*crepitar(.07, 700, 1.0)[:n] + .35*np.sin(2*np.pi*310*t)*np.exp(-t/.010))
def hojas(seg, f=9.0, v0=.4): n, t = T(seg); return pico(paso_banda(ruido(n), 2600, 9000)*(v0 + (1 - v0)*np.abs(np.sin(np.pi*f*t))**2)*np.minimum(t/.03, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))
def zumbido(seg, f=205, tambalea=0.0):
    n, t = T(seg); g = f*(1 + .06*np.sin(2*np.pi*3.1*t) + tambalea*np.sin(2*np.pi*5.3*t)); x = sum(sen(k*g)/k for k in range(1, 12)); return pico(paso_banda(x, 180, 3200)*(.65 + .35*np.sin(2*np.pi*37*t))*np.minimum(t/.08, 1)*np.minimum((seg - t)/.10, 1).clip(0, 1))
def pum(f0=150, f1=46, seg=.40, br=1400): return pico(golpe_seco(f0, f1, seg, .7, br))
def cachetada(): n, t = T(.16); return pico(paso_banda(ruido(n), 700, 5200)*np.exp(-t/.016) + .9*golpe_seco(230, 95, .16, .4, 2500)[:n])
def estira(seg, f0=120, f1=330): n, t = T(seg); f = barrido(seg, f0, f1, 1.4); s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); return pico(paso_banda(s + .4*ruido(n), 300, 2400)*(.5 + .5*(t/seg))*np.minimum((seg - t)/.02, 1).clip(0, 1))
def suelta(): n, t = T(.42); f = 205*(1 + .5*np.exp(-t/.02)); return pico(sum(np.sin(2*np.pi*np.cumsum(k*f)/SR + k)*np.exp(-t/(.10/k**.5))/k for k in range(1, 9))*np.minimum(t/.001, 1) + .5*np.concatenate([soplido(.22, 900, 3800, .8, .25), np.zeros(n)])[:n])
def globo(seg, f0=420, f1=900): r = np.random.default_rng(4); n, t = T(seg); f = barrido(seg, f0, f1, 1.2)*(1 + .10*np.interp(t, np.linspace(0, seg, 24), r.uniform(-1, 1, 24))); return pico((sen(f) + .4*sen(2*f) + .2*sen(3*f))*(.55 + .45*np.sign(np.sin(2*np.pi*19*t)))*np.minimum(t/.02, 1)*np.minimum((seg - t)/.03, 1).clip(0, 1))
def pajaro(k=0): n, t = T(.16); return pico(sen((3100 + 260*k)*(1 + .16*np.sin(2*np.pi*(26 + 3*k)*t)))*np.sin(np.pi*t/.16)**1.5)
def tobogan(f0, f1, seg, vib=.02, hz=7, curva=1.0): n, t = T(seg); f = barrido(seg, f0, f1, curva)*(1 + vib*np.sin(2*np.pi*hz*t)); return pico((sen(f) + .16*sen(2*f) + .05*paso_banda(ruido(n), 1200, 5000))*np.minimum(t/.015, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def silbido(lista):
    """[(nota, pulso, duración)] silbado, con aire."""
    y = np.zeros(int((max(a + d for _, a, d in lista) + .3)*SR))
    for q, a, d in lista: n, t = T(d); f = frec(nota(q))*(1 - .05*np.exp(-t/.025))*(1 + .010*np.sin(2*np.pi*6*t)*np.minimum(t/.12, 1)); x = (sen(f) + .06*sen(2*f) + .05*paso_banda(ruido(n), 1800, 6000))*np.minimum(t/.02, 1)*np.minimum((d - t)/.035, 1).clip(0, 1); i = int(a*SR); y[i:i + n] += x
    return pico(y)
def aspira(seg, f0=520, f1=900): return pico(mix(voz(f0, f1, seg, 'ua', ronco=.10)*1.0, paso_banda(ruido(int(seg*SR)), 700, 3600)*np.linspace(.05, .35, int(seg*SR))))
def achis(): n = int(.42*SR); t = np.arange(n)/SR; s = paso_banda(ruido(n), 2200, 9500)*np.exp(-t/.075)*np.minimum(t/.004, 1); return pico(mix(chillido(1500, 620, .16)*.8, s*1.3, golpe_seco(240, 90, .14, .5, 2500)*.7))
def ronquido(): n, t = T(1.55); f = 78*(1 + .10*np.sin(2*np.pi*1.1*t)); x = sum(sen(k*f)/k**.8 for k in range(1, 22)); return pico(paso_banda(x + .8*ruido(n), 120, 1700)*(.55 + .45*np.sin(2*np.pi*23*t))*np.sin(np.pi*np.clip(t/1.55, 0, 1))**1.2)
def gruñe(seg=.42): return pico(voz(260, 210, seg, 'eo', vib=.05, ronco=.55))
def triste():
    """«Uá, uá, uá, uaaaá» con sordina."""
    y = np.zeros(int(2.6*SR))
    for q, a, d in (('A#4', 0, .27), ('A4', .30, .27), ('G#4', .60, .27), ('G4', .90, 1.15)):
        x = metal(frec(nota(q)), d, .8).copy(); n = len(x); t = np.arange(n)/SR; w = .5 - .5*np.cos(2*np.pi*np.clip(t/min(d, .5), 0, 1)) if d < .5 else .35 + .30*np.sin(2*np.pi*4.6*t); ab = paso_bajo(x, 2600); ce = paso_bajo(x, 620); x = ce*(1 - w) + ab*w; i = int(a*SR); y[i:i + n] += x[:len(y) - i]
    return pico(y)
def tada(): return pico(mix(metal(frec(nota('G5')), .10, .7)*.8, np.concatenate([np.zeros(int(.13*SR)), mix(metal(frec(nota('C6')), .34, .8), metal(frec(nota('E5')), .34, .6)*.7)])))


# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev); g = (lambda *a: None) if JUEGO else p; r = np.random.default_rng(100 + i)
    if i == 0: p(fuu(.10, 900, 2600), 1.0, .12, -.2); p(chillido(1050, 1400, .12), 2.20, .10); p(chillido(1300, 1150, .20), 2.36, .10); p(fuu(.10, 900, 2600), 3.16, .12, .2)
    if i == 1: p(boing(220, 520), .13, .30); [p(fuu(.09, 1200, 3200), a, .20, q) for a, q in ((.36, -.4), (1.02, .4), (1.58, 0))]; p(chillido(700, 560, .28), 2.22, .16); p(chillido(620, 520, .16), 2.60, .12)
    if i == 2:
        p(fuu(.26, 500, 1800), .10, .22); p(pop(420), .44, .25); [p(cronch(), 1.0 + q/8.2, .26 + .10*(q % 2), .08*(-1)**q, .06) for q in range(8)]; [p(ras(.09, 1300), 2.02 + .12*q, .13) for q in range(3)]; [p(cronch(), 2.50 + q/8.2, .28 + .10*(q % 2), .08*(-1)**q, .06) for q in range(6)]; p(glup(), 3.58, .40); p(chillido(1250, 1500, .12), 3.86, .13); p(pop(520), 4.0, .18)
    if i == 3: p(fuu(.24, 500, 1500), .10, .18); [p(globo(.16, 520 + 60*q, 700 + 60*q), .66 + .28*q, .075) for q in range(4)]; p(chillido(1100, 1500, .30, .4), .80, .10); p(pop(700, .06), 2.27, .32); p(brillitos(), 2.33, .34, .1, .35); p(chillido(1350, 1550, .22, .3), 2.62, .12)
    if i == 4:
        [p(fuu(.09, 1200, 3200), a, .18, q) for a, q in ((.10, -.4), (.40, .4))]; p(fuu(.28, 500, 1700), .60, .20); [p(ras(.085, 1500 + 500*(q % 2)), 1.08 + q/9.2, .34, .18*(-1)**q, .08) for q in range(8)]; p(pop(260, .10), 2.36, .34); [p(ras(.14, 1100), 2.46 + .15*q, .20) for q in range(3)]; [p(pum(150, 80, .12, 900), a, .42) for a in (3.10, 3.32, 3.54)]
        p(silbido([('E6', 0, .16), ('G6', .17, .16), ('E6', .34, .16), ('C6', .52, .30), ('D6', .84, .14), ('E6', .99, .30)]), 3.98, .17, .1, .30); [p(pizz(frec(nota('E4') + (q % 2)), .1, .8), 5.22 + .055*q, .22 + .02*q) for q in range(7)]; p(fuu(.16, 600, 2600), 5.58, .34); [p(ras(.09, 1800), 5.66 + .07*q, .34) for q in range(3)]; p(pop(520, .09), 5.78, .40); p(brillitos(('C6', 'E6', 'G6')), 6.02, .20, 0, .3); p(chillido(1300, 1600, .26, .4), 6.08, .16)
    if i == 5:
        for q in range(4): p(zumbido(.36, 200 + 12*(q % 2)), .34 + .29*q, .13, (.6, -.2, -.6, .3)[q], .08)
        p(tin(2637, .4), 1.58, .10); [p(pizz(frec(nota('B5') + (q % 2)), .06, .7), 1.90 + .075*q, .07 + .006*q) for q in range(15)]; p(aspira(.30, 560, 820), 2.10, .26); p(aspira(.44, 640, 1150), 2.54, .36); p(achis(), 3.055, .95, 0, .30); p(fuu(.35, 900, 3500, .2), 3.08, .34); p(zumbido(1.10, 235, .16), 3.28, .13, .3, .1); p(tobogan(1500, 700, .5, .05, 9), 3.2, .05, .4); [p(ras(.08, 1000), 3.98 + .11*q, .12) for q in range(4)]; p(chillido(1200, 1420, .16), 4.42, .12)
    if i == 6:
        p(fuu(.24, 500, 1700), .14, .20); p(hojas(1.06, 6.8), .54, .16, -.3, .06); [p(madera(650 + 90*(q % 3), .08), .62 + .155*q, .10, -.3) for q in range(6)]; [(p(pop(430 + 70*q), a, .26, -.3), p(madera(780, .1), a + .72, .20, -.6), p(madera(850, .1), a + .98, .11, -.7)) for q, a in enumerate((.86, 1.26))]; p(brillitos(('G6', 'C7')), 1.76, .32, 0, .35); p(chillido(1050, 1650, .20), 1.80, .18)
        p(tobogan(700, 1500, .34, .0), 2.16, .12); p(tobogan(1500, 760, .28, .0), 2.50, .10); p(glup(), 2.79, .50); p(cronch(), 2.84, .22); [p(pop(300, .06), a, .24) for a in (3.08, 3.41)]; p(chillido(1200, 1380, .18), 3.12, .12)
    if i == 7: p(fuu(.14, 700, 2200), .14, .16); p(risita(10, .192), .24, .34, 0, .2)
    if i == 8: p(ronquido(), .28, .26, 0, .22); p(tobogan(620, 300, 1.35, .03, 6), 2.25, .085, 0, .3); [p(campana(frec(nota(q)), .4, .5), a, .15, .2, .5) for q, a in (('E5', .0), ('G5', .8), ('C6', 1.6), ('B5', 2.4), ('G5', 3.2))]
    if i == 9:
        for q in range(6): p(paso_(q % 2, 175), .42*q + .012, .36); p(boing(240 + 30*(q % 2), 470 + 40*(q % 2), .11), .42*q + .150, .14); p(madera(900, .06), .42*q + .03, .05, .2)
    if i == 10:
        for q in range(6): c = .46*q; [p(paso_(k, 190), c + a, .30, (-.1, .1)[k % 2]) for k, a in enumerate((.0, .035, .230, .262))]; p(fuu(.20, 500, 1500), c + .06, .16)
        p(pico(paso_banda(ruido(int(2.7*SR)), 350, 1100)), 0, .035)
    if i == 11: [p(paso_(q % 2, 150), .40*q + .01, .24, (-.15, .15)[q % 2]) for q in range(4)]; p(estira(1.5, 250, 262), .02, .035); p(chillido(520, 470, .5, .6), .5, .06)
    if i == 12:
        p(pico(mix(metal(frec(nota('A5')), .10, .9), metal(frec(nota('D#6')), .16, .9))), .075, .50, 0, .3); p(chillido(1500, 2350, .26), .09, .42, 0, .25); p(boing(220, 640, .16), .07, .30); p(tobogan(900, 1500, .30, .0), .12, .08); p(paso_(0, 150), .44, .5); p(pum(120, 60, .16), .44, .35); p(pop(420), .52, .28); p(gruñe(.42), .84, .30); p(madera(1200, .06), .95, .16); p(estira(.30, 140, 300), 1.10, .10)
    if i == 13:
        p(fuu(.20, 500, 1700), .04, .22); p(chillido(1700, 2050, .16, .5), .20, .14, .2); p(fuu(.26, 400, 1600), .27, .34); p(chillido(1900, 1300, .16), .42, .12, .2); p(fuu(.20, 700, 3400, .75), .44, .55); p(pum(170, 40, .55), .60, 1.0, .2, .25); p(cachetada(), .60, .5, .2); p(tin(1760, .6), .61, .22, .2, .3); p(crepitar(.2, 500, .8), .60, .3, .2); p(globo(.18, 900, 500), .63, .14, .4); p(fuu(.24, 500, 2000), 1.0, .28); p(resorte(160, .6), 1.14, .22, .4); p(paso_(0), 1.28, .3)
    if i == 14:
        p(fuu(.22, 500, 1700), .04, .20); p(pop(460), .24, .22); p(estira(.36, 130, 330), .33, .20); p(estira(.24, 325, 345), .70, .10); p(suelta(), .945, .80, 0, .2); p(fuu(.24, 1400, 4200, .3), .95, .34, -.3); g(cachetada(), 1.185, .55, -.5); g(madera(520, .16), 1.185, .6, -.5); g(tin(1976, .6), 1.19, .24, -.5, .3); g(globo(.16, 1000, 560), 1.22, .14, -.5); g(resorte(190, .6), 1.22, .20, -.5); [g(chillido(1250, 1650, .11), 1.26 + .13*q, .20) for q in range(2)]
    if i == 15:
        p(fuu(.22, 500, 1700), .03, .18); [(p(pop(300 + 75*q, .08), a - .01, .40), p(globo(.10, 380 + 90*q, 560 + 110*q), a + .02, .13)) for q, a in enumerate((.36, .53, .70, .87))]; p(globo(.30, 700, 1350), .99, .16); p(aspira(.30, 420, 640), 1.0, .20)
        for q in range(6): a = 1.36 + .135*q; p(pop(620 - 35*q, .07), a, .60, -.1); p(golpe_seco(260, 120, .08, .9, 3500), a, .38, -.1); p(fuu(.16, 1500, 3800, .3), a + .01, .18, .2); g(madera(560 + 60*(q % 3), .10), a + .25, .42, .5); g(golpe_seco(200, 100, .08, .5, 1800), a + .25, .28, .5)
        g(resorte(170, .7), 2.32, .16, .5); p(pico(paso_banda(ruido(int(.22*SR)), 400, 2200)*env(int(.22*SR), .01, .06)), 2.32, .34); p(chillido(560, 420, .16), 2.33, .22); p(madera(1900, .05), 2.72, .10); [p(ras(.09, 900), 2.66 + .13*q, .10) for q in range(2)]; p(chillido(1100, 1350, .16), 2.86, .14)
    if i == 16: p(estira(.24, 110, 210), .04, .12); p(fuu(.30, 400, 2600, .6), .33, .60, -.4); p(fuu(.28, 500, 3200, .4), .50, .55, .4); [(g(cachetada(), a, .55, q), g(pum(160, 70, .22), a, .42, q), g(resorte(170 + 40*(q > 0), .6), a + .04, .20, q)) for a, q in ((.470, -.6), (.570, .6))]; p(ras(.22, 900), .80, .22); p(chillido(900, 1150, .14), .98, .14)
    if i == 17:
        p(boing(240, 560), .08, .28); n = int(1.05*SR); t = np.arange(n)/SR; p(pico(paso_bajo(ruido(n), 260)*(.35 + .65*np.abs(np.sin(np.pi*5.2*t)))*np.minimum(t/.08, 1)*np.minimum((1.05 - t)/.12, 1)), .20, .34); [p(pum(120, 62, .10, 700), .36 + .192*q, .26) for q in range(5)]; p(tobogan(520, 1250, 1.0, .06, 5.2), .22, .06); p(fuu(.26, 600, 2400), 1.12, .28); p(paso_(0, 140), 1.41, .5); p(tada(), 1.44, .30, 0, .3); p(chillido(900, 700, .3, .5), 1.66, .08)
    if i == 18:
        p(fuu(.28, 450, 1600), .03, .34); [(g(golpe_seco(230, 120, .12, .5, 1200), a, .55), g(madera(700 + 90*q, .10), a, .34, (-.2, .2, 0)[q]), g(tin(1760 + 200*q, .5), a + .01, .12, 0, .3), g(chillido(900, 800, .07), a + .03, .10), g(madera(820, .08), a + .78, .12, (-.6, .5, .1)[q])) for q, a in enumerate((.62, .98, 1.34))]; p(chillido(850, 1180, .22), 1.78, .16); p(fuu(.16, 900, 3600, .7), 2.18, .50); p(cachetada(), 2.32, .18); p(chillido(1250, 1550, .20, .3), 2.46, .18)
    if i == 19:
        p(hojas(.80, 12.8), .24, .34, 0, .08); [(p(pop(440 + 60*q, .07), .38 + .095*q, .30), p(tobogan(700 + 50*q, 1900, .26), .39 + .095*q, .035)) for q in range(6)]; p(chillido(1200, 1500, .16), 1.12, .14)
        for q, a in enumerate((1.50, 1.62, 1.72, 1.84, 1.95)): s_ = math.sin(TAU_*(q/5 + .07)); g(tobogan(1700 - 90*q, 700, .30), a - .30, .045, s_*.7); g(madera(620 + 70*q, .11), a, .50, s_*.7); g(golpe_seco(200, 90, .10, .6, 1500), a, .34, s_*.7); g(madera(760 + 60*q, .08), a + .30, .16, s_*.8)
        p(tobogan(1900, 520, .42), 1.70, .07); p(coco(), 2.12, 1.0, 0, .3); p(tin(1568, .8), 2.13, .20, 0, .4); p(chillido(900, 480, .30), 2.20, .22); p(risita(3, .16, 1100), 2.80, .22)
    if i == 20:
        [p(ras(.07, 1600 + 500*(q % 2)), .20 + q/14, .36, .18*(-1)**q, .08) for q in range(7)]; p(fuu(.24, 500, 2200), .68, .34); p(pum(140, 55, .26, 900), .93, .60); p(ras(.24, 1100), .94, .40); n = int(1.7*SR); p(hojas(1.8, 11), 1.10, .085); [p(madera(1500, .03), 1.30 + .062*q, .045) for q in range(22)]; p(chillido(620, 560, .20, .7), 1.62, .08); p(chillido(640, 540, .24, .7), 2.30, .08)
    if i == 21: p(hojas(.28, 16), .02, .20); [p(pum(110, 70, .06, 800), .04 + .045*q, .10 + .035*q) for q in range(6)]; p(pop(260, .13), .30, .80, 0, .25); p(fuu(.34, 500, 2800), .31, .45); p(ras(.2, 1200), .31, .30); p(tobogan(600, 1300, .34), .34, .09); p(paso_(0, 140), .77, .5); p(pum(120, 60, .14), .77, .32); p(hojas(.40, 15), .94, .24); p(tada(), 1.34, .26, 0, .3)
    if i == 22: p(paso_(0, 150), .16, .3); p(fuu(.44, 450, 2600, .4), .19, .50); p(tobogan(480, 1500, .28, .0), .19, .13); p(tobogan(1500, 560, .26, .0), .46, .11); p(paso_(1, 140), .71, .55); p(pum(120, 58, .16), .71, .36)
    if i == 23: g(cachetada(), .0, .80, -.2, .2); g(pum(180, 70, .20), .0, .45); g(tin(1480, .5), .01, .16, -.2, .3); p(chillido(1700, 900, .20), .03, .34); p(pop(480), .05, .20, .2); p(madera(760, .1), .58, .22, .5); p(gruñe(.28), .42, .16)
    if i == 24:
        g(cachetada(), .0, .9, 0, .2); g(pum(190, 45, .5), .0, .85); g(tin(1318, .7), .01, .20, 0, .35); p(chillido(1900, 800, .34), .04, .42); p(fuu(.3, 1600, 500), .08, .28); p(pum(130, 48, .34, 900), .40, .80); p(globo(.12, 700, 420), .41, .16); [p(madera(620 + 45*int(r.integers(0, 8)), .09), a, .26*(1 - .4*a), float(r.uniform(-.7, .7))) for a in (.46, .52, .57, .63, .71, .78, .86, .95, 1.06, 1.2)]
        [p(pajaro(q % 3), .56 + .15*q, .05, .5*math.sin(q*2)) for q in range(4)]; p(pop(330, .10), 1.20, .34); p(chillido(700, 1050, .16), 1.30, .14); p(gruñe(.40), 1.52, .30); p(boing(230, 520), 2.06, .24); p(paso_(0, 150), 2.30, .45)
    if i == 25: [p(pajaro(q % 3), .06 + .20*q, .09, .6*math.sin(2*np.pi*.83*(.06 + .2*q)), .3) for q in range(12)]; p(tobogan(420, 520, 2.3, .13, 1.25), .02, .06); p(chillido(620, 480, .5, .6), .5, .09); p(chillido(560, 640, .5, .6), 1.5, .08)
    if i == 26: p(fuu(.30, 500, 2400), 1.62, .22); p(paso_(0), 1.94, .3); p(boing(260, 620, .15), 3.17, .28); p(paso_(0, 140), 3.44, .5); p(brillitos(('C6', 'E6', 'G6', 'C7')), 3.44, .34, 0, .35); p(chillido(1300, 1750, .24, .3), 3.50, .26); [p(chillido(1150 + 60*(q % 2), 1350, .09), .4*q + .20, .09) for q in range(1, 4)]
    if i == 27:
        g(cachetada(), 0, .9, 0, .2); g(pum(190, 45, .5), 0, .85); p(chillido(1900, 900, .30), .03, .40); p(tobogan(980, 430, .86, .10, 6.8), .16, .17); [p(paso_(q % 2, 160), .20 + .13*q, .22) for q in range(5)]; p(pop(420), .76, .24); p(tobogan(700, 1250, .28), .78, .07); p(fuu(.26, 1400, 500), .92, .26); p(pum(125, 42, .60, 900), 1.16, 1.0, 0, .25); p(crepitar(.25, 400, .8), 1.16, .24)
        [p(madera(600 + 45*int(r.integers(0, 9)), .09), a, .30*(1 - .22*a), float(r.uniform(-.8, .8))) for a in (1.20, 1.25, 1.31, 1.36, 1.43, 1.50, 1.58, 1.66, 1.75, 1.87, 2.0, 2.16)]; p(madera(380, .2), 1.62, .44, .5); p(madera(400, .2), 2.02, .28, .55); p(madera(410, .2), 2.26, .16, .6); p(zumbido(.95, 190), 1.40, .07, -.3); p(triste(), 1.72, .21, 0, .3); p(pop(700, .06), 2.40, .20); p(pop(900, .05), 2.62, .16)
    if i == 28: [p(hojas(.12, 9), .18 + .24*q, .05 + .0*q, .1) for q in range(12)]; p(silbido([('G5', 0, .34), ('C6', .40, .34), ('E6', .80, .34), ('D6', 1.20, .22), ('C6', 1.46, .80)]), .30, .14, .1, .45); p(chillido(1700, 1900, .08), .20, .06, .1); p(chillido(1800, 1700, .08), .34, .05, .1)
TAU_ = 2*math.pi


# ------------------------------------------------------------------------------ música
MEL = [[('E5', 0, .5), ('G5', .5, .5), ('A5', 1, .5), ('G5', 1.5, .5), ('E5', 2, .9)], [('D#5', 0, .5), ('E5', .5, .5), ('G5', 1, .9), ('C6', 2, .9)], [('A5', 0, .5), ('G5', .5, .5), ('F5', 1, .5), ('E5', 1.5, .5), ('F5', 2, .9), ('A5', 3, .9)], [('G5', 0, 1.4), ('F#5', 1.5, .4), ('G5', 2, .9)],
       [('E5', 0, .5), ('G5', .5, .5), ('A5', 1, .5), ('G5', 1.5, .5), ('C6', 2, .9), ('A5', 3, .9)], [('G5', 0, .5), ('E5', .5, .5), ('D5', 1, .5), ('E5', 1.5, .5), ('C5', 2, .9)], [('D5', 0, .5), ('F5', .5, .5), ('A5', 1, .5), ('C6', 1.5, .5), ('B5', 2, .5), ('G5', 2.5, .5), ('F5', 3, .5), ('D5', 3.5, .5)], [('C5', 0, .9), ('G5', 1, .5), ('E5', 1.5, .5), ('C5', 2, .9)]]
ACO = ['C', 'C', 'F', 'G', 'C', 'Am', 'Dm', 'C']; ACO2 = ['Am', 'Am', 'F', 'E', 'Am', 'Dm', 'E', 'Am']
MEL2 = [[('A4', 0, .5), ('C5', .5, .5), ('E5', 1, .5), ('A5', 1.5, .9), ('G#5', 2.5, .5), ('A5', 3, .9)], [('E5', 0, .5), ('D5', .5, .5), ('C5', 1, .5), ('B4', 1.5, .5), ('A4', 2, .9), ('E4', 3, .9)], [('F4', 0, .5), ('A4', .5, .5), ('C5', 1, .5), ('F5', 1.5, .9), ('E5', 2.5, .5), ('D5', 3, .9)], [('E5', 0, .5), ('D5', .5, .5), ('B4', 1, .5), ('G#4', 1.5, .5), ('E4', 2, 1.4)],
        [('A4', 0, .5), ('C5', .5, .5), ('E5', 1, .5), ('A5', 1.5, .9), ('B5', 2.5, .5), ('C6', 3, .9)], [('D6', 0, .5), ('C6', .5, .5), ('A5', 1, .5), ('F5', 1.5, .5), ('D5', 2, .9), ('F5', 3, .9)], [('E5', 0, .5), ('G#5', .5, .5), ('B5', 1, .5), ('D6', 1.5, .5), ('C6', 2, .5), ('B5', 2.5, .5), ('G#5', 3, .5), ('E5', 3.5, .5)], [('A5', 0, .9), ('E5', 1, .5), ('C5', 1.5, .5), ('A4', 2, .9)]]
def tramo(Z, t0, t1, tipo, vol):
    """Toca desde t0 hasta t1 (corta justo ahí). tipo: calma, paseo, pelea o baile."""
    compas = 0; acc, mel = (ACO2, MEL2) if tipo == 'pelea' else (ACO, MEL)
    while t0 + compas*4*PUL < t1 - .05:
        b = t0 + compas*4*PUL; ch = acc[compas % 8]; r_, iv = acorde(ch); rz_ = raiz(ch, 36); v4 = voces(ch, 55, 3)
        def n(inst, m, a, d, v, pan=0.0, rev=.2, **k):
            if b + a*PUL < t1 - .02: Z.poner(inst(frec(m), min(d*PUL, t1 - b - a*PUL + .05), .8, **k), b + a*PUL, v*vol, pan, rev)
        def g(x, a, v, pan=0.0): Z.poner(x, b + a*PUL, v*vol, pan, .10) if b + a*PUL < t1 - .02 else None
        pasos = (0, 2) if tipo == 'calma' else (0, 1, 2, 3) if tipo != 'pelea' else (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)
        for k, a in enumerate(pasos): n(pizz if tipo != 'pelea' else bajo, rz_ + (0 if k % 2 == 0 else (7 if tipo != 'pelea' else (0 if k % 4 else 12))) - (0 if tipo != 'calma' or k == 0 else 12), a, .8 if tipo != 'pelea' else .42, .62 if tipo != 'pelea' else .36, -.05, .12)
        for a in ((1, 3) if tipo == 'calma' else (.5, 1.5, 2.5, 3.5)):
            for q in v4: n(marimba if tipo != 'pelea' else pizz, q + (12 if tipo == 'pelea' else 0), a, .3, .17, .35, .2)
        if tipo != 'calma' or (compas // 4) % 2 == 0 or compas % 8 > 5:
            for q, a, d in mel[compas % 8]:
                m = nota(q); n(clarinete if tipo in ('calma', 'paseo') else (cuerdas if tipo == 'pelea' else flauta), m - (12 if tipo == 'calma' else 0), a, d*.72, .30 if tipo != 'pelea' else .58, -.25, .25, **(dict(corto=True) if tipo == 'pelea' else {}))
                if tipo in ('baile', 'pelea', 'paseo'): n(marimba, m, a, d*.6, .26, .2, .22)
        else:
            for a in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5): n(pizz, voces(ch, 67, 4)[int(a*2) % 4], a, .3, .17, .25, .25)
        if tipo != 'calma':
            for a in (.0, .5, 1, 1.5, 2, 2.5, 3, 3.5): g(maraca(.35 + .15*(a % 1 == 0)), a, .16, .3)
            for a in (0, 2): g(bombo(.8), a, .42)
            for a in (1, 3): g(caja(.7) if tipo == 'pelea' else (aplauso(.8) if tipo == 'baile' else pandero(.5)), a, .30 if tipo != 'paseo' else .2)
            if tipo == 'pelea' and compas % 4 == 3: [g(timbal(120 - 14*k, .8), 2.5 + .375*k, .40, -.2 + .15*k) for k in range(4)]
        compas += 1

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    s = lambda i, a=0.0: float(t0[i]) + a
    tramo(M, 0, s(4, 3.60), 'calma', .78); tramo(M, s(5, 0), s(5, 1.55), 'calma', .70); tramo(M, s(6, 0), s(8, 0), 'calma', .78); tramo(M, s(9, 0), s(12, .06), 'paseo', .62); tramo(M, s(13, 0), s(23, 0), 'pelea', .52); tramo(M, s(26, 0), s(26, 4.0), 'baile', .95)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z, q in ((S, 1.0), (M, 1.0)):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append((Z.seco + moj*.9)*q)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.92; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.5, .84)

def junta(salida):
    import ardilla_video as A
    f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(A.ESCENAS)))
    x = pista(A.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ para el juego
CON_SONIDO = dict(Vigila=1, Roe=2, Carino=3, Esconde=4, Mariquita=5, Despensa=6, Rie=7, Duerme=8, Te_vio=12, Bellotazo=13, Resorterazo=14, Rafaga=15, Coletazo=16, Rueda=17, Escudo=18, Lluvia=19, Se_esconde=20, Sale=21, Voltereta=22, Golpe=23, Golpe_fuerte=24, Aturdida=25, Baila=26, Muerte=27)
FUERTE = ('Bellotazo', 'Resorterazo', 'Rafaga', 'Coletazo', 'Rueda', 'Escudo', 'Lluvia', 'Sale', 'Golpe_fuerte', 'Muerte', 'Baila', 'Te_vio')
def sueltos():
    """Los que el juego pone cuando pasan: la bellota que pega o cae, el rebote en la cola y la cola que viene bajo la tierra."""
    def junto(*q):
        y = np.zeros(int(1.6*SR))
        for x, t, v in q: a = int(t*SR); n = min(len(x), len(y) - a); y[a:a + n] += x[:n]*v
        return y
    n, t = T(1.2); tierra = pico(paso_bajo(ruido(n), 240)*(.6 + .4*np.sin(2*np.pi*2.5*t)))*.55
    for k in range(9): x = ras(.085, 1300 + 420*(k % 3)); a = int(k*.1333*SR); tierra[a:a + len(x)] += x[:n - a]*.40
    f = int(.05*SR); tierra[:f] = tierra[:f]*np.linspace(0, 1, f) + tierra[-f:]*np.linspace(1, 0, f)*0; tierra[-f:] *= np.linspace(1, .35, f); tierra[:f] += 0
    return dict(pega=junto((cachetada(), 0, .55), (madera(520, .16), 0, .6), (tin(1976, .5), .005, .20), (globo(.14, 1000, 560), .035, .12)), pega_chica=junto((madera(600, .10), 0, .6), (golpe_seco(200, 100, .08, .5, 1800), 0, .4)),
                cae=junto((madera(660, .11), 0, .6), (golpe_seco(200, 90, .10, .6, 1500), 0, .4), (madera(800, .08), .26, .18)), tapa=junto((golpe_seco(230, 120, .12, .5, 1200), 0, .6), (madera(740, .10), 0, .4), (tin(1860, .4), .01, .14), (chillido(900, 800, .07), .03, .12)),
                cola=junto((cachetada(), 0, .6), (pum(160, 70, .22), 0, .5), (resorte(190, .5), .04, .14)), contenta=junto((chillido(1250, 1650, .11), 0, .4), (chillido(1250, 1650, .11), .13, .4)), tierra=tierra)

SUELTOS_DB = dict(pega=-5, pega_chica=-8, cola=-5, tapa=-6, cae=-8)          # los que van por Son.ef: su volumen en indice.json

def para_juego(carpeta):
    """Un .ogg por animación, calzado con sus movimientos (juego3d/combate/ardilla_bellotera.gd lo larga junto con el clip), y los golpes sueltos."""
    global JUEGO
    import ardilla_video as A
    JUEGO = True; hechos = {}; ir = respuesta_sala(.5, .4, 9)
    for clip, i in CON_SONIDO.items():
        e = A.ESCENAS[i]; dur = 4.2 if clip == 'Baila' else float(e['dur']); Z = Mezcla(dur + .5, False); efectos(Z, i, 0.0, dur)
        if clip == 'Baila': tramo(Z, 0, 4.0, 'baile', .80)
        y = Z.seco.sum(0)*.5 + np.sum([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)], 0)*.30; hechos[clip.lower()] = (y, .90 if clip in FUERTE else .62)
    for n, y in sueltos().items(): hechos[n] = (y, .85)
    for n, (y, v) in hechos.items():
        y = paso_alto(y, 45); u = np.nonzero(np.abs(y) > np.abs(y).max()*10**(-52/20))[0]; y = y[:u[-1] + 1]; f = min(int(.03*SR), len(y)); y = y.copy(); y[-f:] *= np.linspace(1, 0, f); y = np.tanh(y/np.abs(y).max()*1.6)/np.tanh(1.6)*v; guardar(y, os.path.join(carpeta, f'ardilla_{n}.ogg'), calidad=3); hechos[n] = round(len(y)/SR, 2)
    volumenes(os.path.join(carpeta, 'indice.json')); return hechos

def volumenes(ind):
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update({f'ardilla_{n}': v for n, v in SUELTOS_DB.items()}); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import ardilla_video as A; guardar(pista(A.ESCENAS, A.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['juego']: print(para_juego(os.path.join(os.path.dirname(AQUI), 'juego/audio/efectos')))
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
