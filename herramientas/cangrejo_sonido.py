"""Sonido del Cangrejo boxeador: guantes de cuero, saco, soplidos, campana, lona, público y la música del gimnasio. Todo sintetizado.

    python3 herramientas/cangrejo_sonido.py pista salida.wav      solo el sonido del video (cangrejo_video.py junta lo usa)
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from ardilla_sonido import *
from ardilla_sonido import env, pico
TAU_ = 2*math.pi

# ------------------------------------------------------------------------------ sus sonidos
def guante(fz=1.0):
    """Cuero contra cuero: el chasquido, el golpe sordo y el aire que se aplasta."""
    n, t = T(.32); return pico(paso_banda(ruido(n), 750, 3900)*np.exp(-t/.010)*.85 + golpe_seco(195, 60, .32, .5, 1700)[:n]*fz + paso_banda(ruido(n), 170, 720)*np.exp(-t/.045)*.65)
def cruje(seg=.55, f=17):
    """La soga del saco."""
    n, t = T(seg); f_ = f*(1 + .35*np.sin(2*np.pi*1.7*t)); x = np.maximum(0, np.sin(2*np.pi*np.cumsum(f_)/SR))**18*ruido(n); return pico(paso_banda(x, 520, 1500)*np.sin(np.pi*t/seg))
def al_saco(fz=1.0): return pico(mix(guante(fz)*1.0, pum(112, 42, .40)*.85*fz, np.concatenate([np.zeros(int(.09*SR)), cruje()*.16])))
def tss(seg=.12): n, t = T(seg); return pico(paso_banda(ruido(n), 2800, 9000)*np.minimum(t/.006, 1)*np.exp(-t/(seg/3.2)))          # el soplido del boxeador
def aire(seg=.15, hi=2600): return fuu(seg, 380, hi, .6)
def campanazo(f=932):
    n, t = T(1.5); return pico(sum(a*np.sin(2*np.pi*f*r*t + k)*np.exp(-t*d) for k, (r, a, d) in enumerate(((1, 1.0, 2.6), (2.01, .7, 3.4), (2.42, .5, 4.2), (3.03, .4, 5.5), (4.2, .28, 8), (5.43, .2, 12)))) + .5*paso_alto(ruido(n), 3000)*np.exp(-t/.004))
def lona(k=0): return pico(golpe_seco(128 + 12*k, 56, .10, .9, 750))
def chirrido(f=1700): n, t = T(.075); return pico(sen(barrido(.075, f, f*1.35)*(1 + .03*np.sin(2*np.pi*70*t)))*np.sin(np.pi*t/.075)**.7)
def publico(seg, sube_=.25, baja=.5, semilla=3, agudo=1.0):
    """Mucha gente a la vez."""
    n, t = T(seg); r = np.random.default_rng(semilla); y = np.zeros(n)
    for k in range(16): f = r.uniform(170, 430)*agudo; y += paso_banda(np.sign(np.sin(2*np.pi*np.cumsum(f*(1 + .06*np.sin(2*np.pi*r.uniform(1.5, 5)*t + k) + .05*np.sin(np.pi*t/seg)))/SR)) + .5*ruido(n), 480, 1500)*(.6 + .4*np.sin(2*np.pi*r.uniform(.4, 2.2)*t + k*1.7))
    y = y/16 + .35*paso_banda(ruido(n), 700, 3200); return pico(y*np.minimum(t/(seg*sube_), 1)*np.minimum((seg - t)/(seg*baja), 1)**1.3)
def silbato(a=2300): n, t = T(.42); return pico(sen(barrido(.42, a, a*1.5, .5)*(1 + .01*np.sin(2*np.pi*24*t)))*np.sin(np.pi*t/.42)**.6)
def gruñido(seg=.22, f=170): return pico(voz(f*1.15, f*.8, seg, 'ao', ronco=.35))

# ------------------------------------------------------------------------------ qué suena en cada escena
def suena(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.14: Z.poner(x, t0 + t, v, pan, rev)
    def recto(t, fz=.8, saco=True, pan=.25): p(tss(), t - .05, .30, -.1, .05); p(aire(.15), t - .11, .24, 0, .05); p(al_saco(fz) if saco else guante(fz), t, .52 + .40*fz, pan)
    def curvo(t, fz=1.0, pan=.2): p(tss(.15), t - .05, .34, -.1, .05); p(aire(.24, 3000), t - .19, .36, .2, .05); p(al_saco(fz), t, .62 + .36*fz, pan)
    if i == 0:
        [p(ras(.10, 1500 + 300*q), .04 + .07*q, .26) for q in range(3)]; p(pop(330, .09), .08, .22); p(pop(420, .09), .11, .20); [p(pop(520 + 60*q, .05), a, .16) for q, a in enumerate((.40, .70))]; p(cruje(.3, 24), .42, .05); p(ras(.30, 900), 1.00, .55); p(pum(150, 50, .30), 1.04, .75); p(aire(.36, 3600), 1.03, .55); p(tss(.18), 1.08, .30); p(lona(0), 1.52, .70); p(pum(110, 52, .20), 1.52, .55); p(chirrido(), 1.58, .07)
    if i == 1:
        [p(lona(q % 2), .267 + .533*q, .13, .1*(-1)**q) for q in range(6)]; p(tss(.10), 2.02, .24); p(aire(.12), 1.98, .16); p(chirrido(1500), 2.10, .05); [p(tss(.16), a, .07) for a in (.9, 2.8)]
    if i == 2:
        [p(campanazo(), a, v, 0, .35) for a, v in ((.0, .55), (.17, .48), (.34, .44))]; p(chillido(700, 1300, .20), .06, .20); p(lona(1), .36, .45); p(aire(.18), .60, .18); p(guante(1.0), .74, .85, 0, .2); p(aire(.16), .90, .18); p(guante(1.0), 1.04, 1.0, 0, .25); p(pum(120, 48, .3), 1.04, .5); p(gruñido(.30, 150), 1.20, .30)
    if i == 3: recto(.195, .62); recto(.935, .75); [p(lona(q % 2), a, .22) for q, a in enumerate((.15, .50, .89, 1.25))]; p(chirrido(), .17, .06)
    if i == 4: recto(.185, .55); recto(.465, 1.0); p(pum(96, 38, .5), .465, .55); p(lona(0), .16, .22); p(chirrido(1900), .44, .09); p(lona(1), .80, .25)
    if i == 5: p(chirrido(1500), .24, .05); curvo(.435, 1.0, .1); p(chirrido(2000), .41, .09); p(lona(0), .86, .25)
    if i == 6: p(gruñido(.18, 140), .28, .20); p(chirrido(1600), .44, .07); curvo(.545, 1.1); p(pum(150, 40, .45), .545, .5); p(lona(0), .98, .40)
    if i == 7: p(aire(.18), .06, .16); p(chirrido(1500), .20, .06); curvo(.445, 1.05, -.1); p(gruñido(.14, 190), .40, .16); p(lona(1), .90, .25)
    if i == 8:
        [p(aire(.22, 1500), a, .18, q) for a, q in ((.16, -.3), (.86, .3), (1.56, -.3), (2.20, 0))]; curvo(.665, .85, -.25); curvo(1.365, .9, .25); curvo(2.045, .95, -.25); curvo(2.415, 1.2, .25); [p(chirrido(1500 + 200*q), a, .06) for q, a in enumerate((.55, 1.26, 1.95, 2.36))]
    if i == 9:
        recto(.185, .5); recto(.435, .6); recto(.695, 1.0); [p(lona(q % 2), a, .30) for q, a in enumerate((.86, .94, 1.52, 2.16, 2.30, 2.48))]; curvo(1.075, 1.0); p(gruñido(.18, 130), 1.50, .24); p(tss(.18), 1.66, .4); p(aire(.30, 3600), 1.52, .5); p(guante(1.3), 1.725, 1.0, .15, .3); p(pum(170, 34, .75), 1.725, 1.0, .1, .3); p(madera(300, .16), 1.76, .5, .2); p(suelta(), 1.78, .30, .2); p(aire(.55, 1600), 1.80, .36, .3); p(publico(1.6, .15, .7), 1.84, .30, 0, .3); p(pum(90, 34, .5, 700), 2.66, .45, .7, .5); p(madera(240, .2), 2.72, .2, .7, .5)
    if i == 10:
        for a, q in ((.22, .2), (.60, -.2), (1.0, .1)): p(aire(.20, 2000), a, .42, q); p(gruñido(.13, 230), a, .13, q)
        [p(chirrido(1500 + 150*q), a, .06) for q, a in enumerate((.18, .56, .96))]; [p(lona(q % 2), a, .18) for q, a in enumerate((.26, .64, 1.04, 1.40))]; [p(chillido(520 + 40*(q % 2), 470, .13, .5), 1.66 + .19*q, .13) for q in range(3)]; [p(aire(.08, 1500), 1.68 + .19*q, .10, .2*(-1)**q) for q in range(3)]
    if i == 11: [(p(aire(.16, 2000), a - .12, .28, .3), p(guante(.8), a, .66, .1), p(gruñido(.12, 230), a - .04, .13, .4), p(lona(q % 2), a + .05, .22)) for q, a in enumerate((.40, .74, 1.08))]; p(chillido(500, 640, .16), 1.32, .12); p(aire(.2), 1.44, .14)
    if i == 12:
        p(fuu(.26, 900, 5200, .5), .12, .5, .3); p(tin(2300, .5), .20, .10, .3); p(chirrido(1500), .14, .06); p(tss(.18), .60, .40); p(aire(.20, 3000), .46, .42); p(guante(1.25), .65, 1.0, .2, .25); p(pum(165, 36, .65), .65, .95, .1, .3); p(voz(760, 420, .45, 'iau', vib=.05), .69, .32, .4, .3); p(publico(1.0, .15, .8, 8), .72, .22, 0, .3); p(aire(.6, 1300), .74, .26, .5); p(pum(110, 40, .4), 1.60, .55, .75, .4)
    if i == 13: [p(lona(q % 2), a, .30, .15*(-1)**q) for q, a in enumerate([k*.60 + d for k in range(3) for d in (.216, .468)])]; [p(tss(.10), .60*k + .45, .10) for k in range(3)]
    if i == 14: [p(lona(q % 2), a, .28, .25*(-1)**q) for q, a in enumerate([k*.56 + d for k in range(3) for d in (.20, .43)])]; [p(chirrido(1400 + 200*k), .56*k + .22, .05) for k in range(3)]
    if i == 15: [(p(lona(k % 2), .46*k + .258, .42, -.15), p(lona(1), .46*k + .414, .38, .15), p(madera(900 + 60*(k % 3), .04), .46*k + .30, .10, .2), p(madera(1100, .04), .46*k + .34, .08, -.2), p(madera(980, .04), .46*k + .38, .08)) for k in range(4)]; [p(aire(.18, 1400), .46*k + .05, .16) for k in range(4)]
    if i == 16: [p(lona(q % 2), .36 + .10*q, .30, .2*(-1)**q) for q in range(11)]; [p(chirrido(1500 + 120*(q % 3)), .40 + .20*q, .06) for q in range(5)]; p(chillido(480, 640, .22), 1.02, .12); p(publico(.9, .3, .6, 5), .9, .10, 0, .3)
    if i == 17:
        for k in range(6): p(fuu(.20, 700, 2800, .5), .40*k + .10, .30, .2*(-1)**k); p(madera(1300, .04), .40*k + .205, .30); p(ras(.05, 2600), .40*k + .205, .14); p(lona(k % 2), .40*k + .33, .30)
    if i == 18:
        for a, f in ((.32, .4), (.57, .4), (1.21, .9), (1.56, .9), (2.95, 1.0)): p(tss(.12 + .05*f), a - .04, .34, 0, .06); p(aire(.16 + .08*f, 2400 + 900*f), a - .12, .30 + .20*f, .1)
        [p(aire(.2, 1300), a, .14, q) for a, q in ((.70, -.3), (2.20, .3))]; [p(lona(q % 2), a, .20) for q, a in enumerate((.28, .55, 1.20, 1.55, 1.95, 2.90, 3.30))]; [p(chirrido(1500 + 200*q), a, .06) for q, a in enumerate((1.18, 1.53, 2.90))]
    if i == 19: [(p(pico(paso_banda(ruido(int(.42*SR)), 500, 2200)*np.sin(np.pi*np.arange(int(.42*SR))/(.42*SR))), .12 + 1.333*k, .16), p(pico(paso_banda(ruido(int(.40*SR)), 350, 1500)*np.sin(np.pi*np.arange(int(.40*SR))/(.40*SR))), .72 + 1.333*k, .14)) for k in range(3)]; [p(hojas(.14, 7), .10 + .333*k, .10, .4) for k in range(9)]; [p(pop(700 + 90*(k % 3), .05), .45 + .8*k, .10, -.2) for k in range(4)]
    if i == 20: p(chillido(430, 380, .20, .6), .24, .12); [p(guante(.35), a, .24) for a in (.66, .90)]; [p(aire(.10, 1300), a, .14, .2) for a in (1.52, 1.88)]; [p(voz(210 + 20*(q % 2), 180, .10, 'a', ronco=.3), 1.42 + .13*q, .20) for q in range(5)]; p(aire(.2), 2.36, .14)
    if i == 21: [p(cruje(.30, 26), a, .10) for a in (.35, .85)]; [p(aire(.07, 1500), 1.50 + .072*q, .10, .3*(-1)**q) for q in range(9)]; [p(lona(q % 2), 1.55 + .25*q, .18) for q in range(3)]; p(tss(.22), 1.30, .16); p(aire(.18), 2.40, .14)
    if i == 22: p(guante(1.3), 0, 1.0, 0, .2); p(pum(175, 40, .5), 0, .85); p(gruñido(.34, 210), .03, .34); p(publico(.9, .1, .9, 9), .05, .20, 0, .3); p(lona(0), .12, .45); p(lona(1), .33, .40); [p(aire(.06, 1700), .54 + .08*q, .14, .4*(-1)**q) for q in range(6)]; [p(pop(900 + 100*q, .04), .60 + .07*q, .08) for q in range(4)]; p(guante(1.0), 1.30, .9, 0, .2); p(gruñido(.34, 130), 1.42, .36)
    if i == 23: [p(pajaro(q % 3), .06 + .20*q, .085, .6*math.sin(TAU_*.83*(.06 + .2*q)), .3) for q in range(12)]; p(tobogan(300, 400, 2.3, .16, .83), .02, .075); [p(lona(q % 2), .28 + .60*q, .24, .2*(-1)**q) for q in range(4)]; p(voz(230, 180, .6, 'uao', vib=.09), .5, .12); p(voz(190, 240, .6, 'oau', vib=.09), 1.6, .10)
    if i == 24:
        p(guante(1.3), 0, 1.0, 0, .2); p(pum(175, 40, .5), 0, .8); p(gruñido(.30, 200), .03, .30); p(pum(120, 44, .4, 800), .62, .85); p(lona(0), .64, .5); p(publico(1.6, .2, .6, 11), .62, .16, 0, .35)
        for k in range(8): p(madera(620 if k < 7 else 830, .10), .78 + .185*k, .50 if k < 7 else .7, 0, .2); p(voz(200 + 6*k, 170, .11, 'eoaeioeo'[k], ronco=.2), .78 + .185*k, .30, .25, .3)
        p(gruñido(.42, 120), 2.20, .40); p(lona(1), 2.86, .45); p(publico(1.5, .4, .4, 12, 1.15), 2.70, .30, 0, .35); p(guante(1.0), 3.26, .95, 0, .25); p(pum(120, 46, .3), 3.26, .5)
    if i == 25: p(aire(.30, 2600), .28, .34); p(publico(3.8, .10, .45, 13, 1.12), .34, .46, 0, .4); [p(lona(0), a, .6) for a in (.82, 1.30)]; [p(pum(110, 50, .2), a, .4) for a in (.82, 1.30)]; [p(silbato(2100 + 200*q), a, .10, q*.5 - .5, .4) for q, a in enumerate((.60, 1.36, 2.5))]; p(tin(1568, .8), 1.66, .24, 0, .4); p(aire(.28, 2400), 1.72, .34); p(brillitos(('C6', 'E6', 'G6', 'C7', 'E7')), 2.05, .40, 0, .4); p(pop(620, .10), 3.50, .30); [p(chispa_(q), 2.1 + .22*q, .10, .5*(-1)**q, .4) for q in range(4)]
    if i == 26:
        p(guante(1.4), 0, 1.0, 0, .3); p(pum(185, 34, .8), 0, 1.0, 0, .3); p(gruñido(.40, 220), .03, .32); p(publico(1.4, .1, .8, 9), .06, .30, 0, .35); p(pop(500), .04, .3); [p(madera(900 + 120*(q % 2), .06), a, .34*(1 - .2*q), .5) for q, a in enumerate((.80, 1.02, 1.16, 1.25))]; p(tobogan(420, 300, .95, .13, 2.0), .22, .12); [p(lona(q % 2), a, .30) for q, a in enumerate((.36, .64, .92))]; p(tobogan(620, 190, .46, .02), 1.16, .16); p(aire(.40, 900), 1.24, .30); p(pum(105, 30, .8, 900), 1.62, 1.0, 0, .35); p(madera(210, .25), 1.62, .6); p(lona(0), 1.86, .4); [p(madera(260 - 10*q, .14), 1.95 + .55*q, .22*(1 - .25*q)) for q in range(3)]
        p(hojas(.60, 11), 2.04, .16, .4); p(pico(paso_banda(ruido(int(.10*SR)), 500, 2600)*env(int(.10*SR), .003, .03)), 2.74, .34); [p(campanazo(), a, v, 0, .4) for a, v in ((2.92, .55), (3.10, .50), (3.28, .50))]; p(publico(2.4, .3, .6, 15), 1.7, .18, 0, .4)
    if i == 27: p(triste(), .12, .26, 0, .35); [p(pajaro(q % 3), .10 + .27*q, .06, .6*math.sin(q*1.7), .3) for q in range(6)]; [p(madera(240, .12), a, .10) for a in (.5, 1.2)]
def chispa_(q): return tin(2400 + 300*q, .4)

# ------------------------------------------------------------------------------ música: el gimnasio
PU2 = 60/112
ACOR = ['Am', 'F', 'G', 'Am', 'Am', 'F', 'Dm', 'E']
FRASE = [[('E5', 0, .5), ('E5', .75, .25), ('G5', 1.5, .5), ('A5', 2, 1.2)], [('G5', 0, .5), ('F5', .75, .25), ('E5', 1.5, .5), ('C5', 2, 1.2)], [('D5', 0, .5), ('D5', .75, .25), ('E5', 1.5, .5), ('G5', 2, .6), ('B5', 3, .6)], [('A5', 0, 1.6), ('E5', 2.5, .4), ('G5', 3, .5)],
         [('A5', 0, .5), ('A5', .75, .25), ('C6', 1.5, .5), ('E6', 2, 1.2)], [('D6', 0, .5), ('C6', .75, .25), ('A5', 1.5, .5), ('F5', 2, 1.2)], [('F5', 0, .5), ('A5', .75, .25), ('D6', 1.5, .5), ('C6', 2, .6), ('A5', 3, .6)], [('B5', 0, 1.0), ('G#5', 1.5, .5), ('B5', 2, .5), ('E6', 2.5, 1.2)]]
def gimnasio(Z, t0, t1, modo, vol, desde=0):
    """modo: pelea (batería, bajo, bronces y melodía), entrena (más liviano, con marimba y palmas), tension (timbales y bajo)."""
    c = 0
    while t0 + c*4*PU2 < t1 - .05:
        b = t0 + c*4*PU2; k = (c + desde) % 8; ch = ACOR[k]; r = raiz(ch, 33); v3 = voces(ch, 57, 3)
        def n(inst, m, a, d, v, pan=0.0, rev=.18, **q):
            if b + a*PU2 < t1 - .02: Z.poner(inst(frec(m), min(d*PU2, t1 - b - a*PU2 + .05), .8, **q), b + a*PU2, v*vol, pan, rev)
        def g(x, a, v, pan=0.0, rev=.10):
            if b + a*PU2 < t1 - .02: Z.poner(x, b + a*PU2, v*vol, pan, rev)
        if modo == 'tension':
            for a in (0, 1.5, 2, 3.5): n(bajo, r, a, .4, .40)
            for a in (0, .75, 1.5, 2.25, 3): g(timbal(88 + 10*(a > 2), .7), a, .28, .1)
        else:
            pel = modo == 'pelea'
            for a, o in ((0, 0), (.75, 0), (1.5, 12), (2, 0), (2.75, 7), (3.5, 12)): n(bajo, r + o, a, .45, .44 if pel else .34, -.05)
            for a in (0, 1.75, 2.5) if pel else (0, 2.5): g(bombo(.9), a, .52 if pel else .38)
            for a in (1, 3): g(caja(.85) if pel else aplauso(.8), a, .38 if pel else .30, .05)
            for a in np.arange(0, 4, .5): g(platillo_cerrado(.45 + .2*(a % 1 == 0)), a, .16, .3)
            if pel:
                for a, d in ((.5, .3), (1.5, .5), (2.5, .3), (3.25, .4)): [n(metal, q, a, d, .115, .25 - .2*j) for j, q in enumerate(v3)]
            else:
                for a in (.5, 1.25, 2.5, 3.25): [n(marimba, q + 12, a, .3, .13, .3) for q in v3]
            if pel or c % 4 < 2:
                for q, a, d in FRASE[k]: n(metal if pel else pizz, nota(q) - (0 if pel else 0), a, d*.9, .22 if pel else .30, -.2, .25); (n(cuerdas, nota(q) - 12, a, d*.9, .20, .2, .25, corto=True) if pel else None)
            if k % 4 == 3: [g(timbal(130 - 14*q, .85), 3 + .25*q, .42, -.3 + .2*q) for q in range(4)]
            if k == 0 and c: g(crash(.6), 0, .22)
        c += 1
    return c
def fanfarria(Z, t0, vol=1.0):
    for q, a, d in (('G5', 0, .16), ('G5', .18, .16), ('C6', .36, .34), ('G5', .74, .16), ('C6', .92, .16), ('E6', 1.10, 1.1)):
        for iv, v in ((0, .34), (-5 if q != 'C6' else -8, .18), (-12, .20)): Z.poner(metal(frec(nota(q) + iv), d, .85), t0 + a, v*vol, -.1, .3)
    for a in (0, .36, .74, 1.10): Z.poner(bombo(.9), t0 + a, .5*vol, 0, .15); Z.poner(timbal(98, .9), t0 + a, .4*vol, .1, .2)
    Z.poner(crash(.8), t0 + 1.10, .34*vol, 0, .3)

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): suena(S, i, float(t0[i]), d[i])
    s = lambda i, a=0.0: float(t0[i]) + a
    gimnasio(M, s(0, 1.05), s(2, .02), 'tension', .62); gimnasio(M, s(2, 1.04), s(9, 1.72), 'pelea', .60); gimnasio(M, s(9, 2.30), s(12, .62), 'pelea', .56, 4); gimnasio(M, s(12, 1.10), s(16, 0), 'pelea', .52); gimnasio(M, s(16, 0), s(22, 0), 'entrena', .60); gimnasio(M, s(23, 0), s(24, 0), 'tension', .34); gimnasio(M, s(24, .7), s(24, 2.6), 'tension', .42); fanfarria(M, s(25, .40), .80); gimnasio(M, s(25, 1.62), s(26, 0), 'entrena', .56)
    ir = respuesta_sala(1.2, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.0); x = sfx*.92 + mus*du*.90; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -16.5, .86)

def junta(salida):
    import cangrejo_video as A
    f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(A.ESCENAS)))
    x = pista(A.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import cangrejo_video as A; guardar(pista(A.ESCENAS, A.FPS), sys.argv[2])
