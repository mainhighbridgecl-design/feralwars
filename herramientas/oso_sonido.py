"""Sonido del video del Oso forzudo: Tonelada (un bajo profundo que casi todo lo dice con «hum»), Gramo (30 gramos de voz y un pito de árbitro),
el taiko, los palos de madera que abren cada combate, la nieve, el hielo y las siete notas de la Osa Mayor.

La música es propia: la misma melodía de cinco notas va lenta en flauta y cuerda pulsada cuando descansa, y con tambores cuando pelea. En la Osa
Mayor, en la rabieta y en la muerte se calla y manda lo que se ve.

Uso: python3 herramientas/oso_sonido.py pista salida.wav
     python3 herramientas/oso_sonido.py efecto salida.wav nombre [args]
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, madera, cachetada, pum, tin, tobogan, glup, brillitos
from voces import habla
from oso_ataques import GOLPES, NOTAS_O
TA = 2*math.pi
def junto(*P):
    """[(segundo, sonido, volumen)] en una sola pista."""
    y = np.zeros(int((max(a + len(x)/SR for a, x, v in P) + .01)*SR))
    for a, x, v in P: i = int(a*SR); y[i:i + len(x)] += x*v
    return pico(y)
def negra(seg, a=.02, b=.05): n, t = T(seg); return np.minimum(t/a, 1)*np.minimum((seg - t)/b, 1).clip(0, 1)
def baja(n, c): return np.exp(-np.arange(n)/SR/c)
def rui(seg, f1, f2, sem=1): return paso_banda(ruido(int(seg*SR), sem), f1, f2)

# ------------------------------------------------------------------------------ Tonelada: un bajo de cueva. Pesa, pero es buena persona
FO = 82.0
def oso(seg, tono, vocal, sem=1, aire=.12, ronco=.30, vib=.008, amp=((0, 0), (.08, 1), (.75, .9), (1, 0)), talla=.78):
    """La voz va en dos: la de siempre y otra casi una octava abajo, para el pecho. Los formantes quedan sobre 400 Hz: en un teléfono se oye igual."""
    x = pico(habla(seg, tono, vocal, amp=amp, aire=aire, ronco=ronco, talla=talla, sem=sem, vib=vib, vib_hz=4.6)); b = pico(habla(seg, [(u, f*.502) for u, f in tono], vocal, amp=amp, aire=aire*.6, ronco=ronco*1.4, talla=talla*.96, sem=sem + 40)); n = min(len(x), len(b)); return pico(x[:n] + .42*b[:n])
def hum(sube=1.15, seg=.45, sem=3): return oso(seg, [(0, FO), (.4, FO*sube), (1, FO*(.86 + .3*(sube - 1)))], [(0, 'm'), (1, 'm')], sem)
def hep(k=0, seg=.20): return oso(seg, [(0, FO*(1.9 + .12*(k % 4))), (1, FO*(1.35 + .1*(k % 4)))], [(0, 'e' if k % 2 else 'a'), (1, 'a')], 5 + k, .25, .45, 0, ((0, 0), (.08, 1), (.5, .7), (1, 0)))
def dosukoi(sem=11, f=1.0):
    """El grito de los luchadores: «¡do-su-KÓI!»"""
    return junto((0, oso(.17, [(0, FO*1.5*f), (1, FO*1.5*f)], [(0, 'o'), (1, 'o')], sem, .15, .4), .75), (.17, oso(.15, [(0, FO*1.6*f), (1, FO*1.7*f)], [(0, 'u'), (1, 'u')], sem + 1, .2, .4), .7), (.33, oso(.62, [(0, FO*2.3*f), (.3, FO*2.5*f), (1, FO*1.4*f)], [(0, 'o'), (.45, 'o'), (.7, 'i'), (1, 'i')], sem + 2, .15, .55, .02), 1))
def bostezo(sem=16): return oso(1.15, [(0, FO*1.2), (.35, FO*2.1), (1, FO*.95)], [(0, 'a'), (.5, 'a'), (.85, 'o'), (1, 'm')], sem, .45, .12, .01, ((0, 0), (.25, .8), (.5, 1), (1, 0)))
def jojo(k=6, sem=18, f=1.0, paso=.192): return junto(*[(paso*i, oso(.17, [(0, FO*(1.75 - .07*i)*f), (1, FO*(1.3 - .05*i)*f)], [(0, 'o'), (1, 'o' if i % 2 else 'a')], sem + i, .30, .30, 0, ((0, 0), (.10, 1), (.55, .6), (1, 0))), 1 - .05*i) for i in range(k)])
def ay_(sem=26, seg=.5): return oso(seg, [(0, FO*2.6), (.25, FO*2.9), (1, FO*1.4)], [(0, 'a'), (.6, 'a'), (1, 'i')], sem, .2, .35, .02)
def oh(sem=28, seg=.42): return oso(seg, [(0, FO*2.2), (.4, FO*1.9), (1, FO*1.3)], [(0, 'o'), (1, 'o')], sem, .25, .15)
def bufa(seg=.36, sem=30): return pico(mix(rui(seg, 260, 1900, sem)*negra(seg, .03, .2), oso(seg, [(0, FO*1.1), (1, FO*.8)], [(0, 'm'), (1, 'o')], sem, .5, .8)*.5))
def esfuerzo(seg=.8, sem=32, f=1.0): return oso(seg, [(0, FO*1.3*f), (.8, FO*2.1*f), (1, FO*2.2*f)], [(0, 'm'), (.3, 'i'), (1, 'i')], sem, .15, .9, .03, ((0, .1), (.8, 1), (1, .2)))
def rugido(seg=1.0, sem=35):
    n, t = T(seg); x = oso(seg, [(0, FO*1.2), (.2, FO*2.6), (.7, FO*2.2), (1, FO*1.0)], [(0, 'o'), (.2, 'a'), (.8, 'a'), (1, 'o')], sem, .4, 1.3, .03, ((0, 0), (.12, 1), (.7, .9), (1, 0)), .74); x = x[:n]*(1 + .5*np.sin(TA*29*t[:len(x)])); return pico(pico(x) + .55*pico(rui(seg, 300, 2600, sem + 3)[:len(x)]*negra(seg, .08, .3)[:len(x)]*(1 + .6*np.sin(TA*29*t[:len(x)]))))
def ñam(k=0): return pico(mix(AS.cronch(), rui(.16, 900, 6500, 38 + k)*baja(int(.16*SR), .035)*.9, pop(240 + 20*k, .08)*.7, oso(.18, [(0, FO*1.3), (1, FO*.95)], [(0, 'm'), (1, 'a')], 39 + k)*.6))
def tiritón(seg=.42, sem=43): n, t = T(seg); x = oso(seg, [(0, FO*2.0), (1, FO*2.4)], [(0, 'u'), (1, 'u')], sem, .3, .2, .02); return pico(x[:n]*(.45 + .55*np.abs(np.sin(TA*9.5*t[:len(x)]))))
def chasquea(k=0): return junto((0, madera(330 + 30*k, .06), .8), (.035, madera(420, .05), .9), (.075, madera(300, .06), .6))          # el cuello

# ------------------------------------------------------------------------------ Gramo: chico, serio y con pito
FG = 560.0
def gra(seg, tono, vocal, sem=50, aire=.16, vib=.02, ronco=.05, amp=((0, 0), (.08, 1), (.75, .85), (1, 0))): return pico(paso_bajo(habla(seg, tono, vocal, amp=amp, aire=aire, ronco=ronco, talla=1.62, sem=sem, vib=vib, vib_hz=9), 5200))
def jep(k=0): return gra(.13, [(0, FG*(1.25 + .1*(k % 3))), (1, FG*(1.0 + .1*(k % 3)))], [(0, 'e'), (1, 'a')], 50 + k)
def ñiii(seg=.7, sem=54): return gra(seg, [(0, FG*1.0), (.8, FG*1.55), (1, FG*1.6)], [(0, 'm'), (.2, 'i'), (1, 'i')], sem, .15, .05, .35, ((0, .2), (.8, 1), (1, .1)))
def yay(sem=56): return junto((0, gra(.14, [(0, FG*1.1), (1, FG*1.5)], [(0, 'i'), (1, 'a')], sem), .8), (.13, gra(.36, [(0, FG*1.7), (.3, FG*1.85), (1, FG*1.35)], [(0, 'a'), (1, 'a')], sem + 1, .15, .04), 1))
def guiii(seg=.55, sem=58): return gra(seg, [(0, FG*1.2), (.4, FG*1.9), (1, FG*1.5)], [(0, 'u'), (.3, 'i'), (1, 'i')], sem, .2, .05)
def uno_dos(k): return gra(.22, [(0, FG*(1.15 - .12*k)), (1, FG*(1.0 - .12*k))], [(0, 'u' if k == 0 else 'o'), (1, 'o')], 60 + k, .2, .02 + .03*k)
def snif(k=0): return pico(mix(rui(.10, 1700, 6000, 64 + k)*negra(.10, .05, .02), gra(.10, [(0, FG*.95), (1, FG*1.2)], [(0, 'm'), (1, 'm')], 65 + k)*.4))
def buaa(sem=67, seg=.46): return gra(seg, [(0, FG*1.5), (.4, FG*1.35), (.7, FG*1.45), (1, FG*1.0)], [(0, 'u'), (.3, 'a'), (1, 'a')], sem, .25, .07, .1)
def pito(seg=.30, f=2350, trino=True):
    """Pito de árbitro, con la bolita adentro; 20 % más grave que uno de verdad, para que no canse."""
    n, t = T(seg); m = .5 + .5*np.sign(np.sin(TA*34*t))*np.minimum(1, t/.02) if trino else 1.0; return pico((sen(f*(1 + .018*(m if trino else 0)*np.ones(n))) + .4*sen(np.full(n, f*1.51)))*(.55 + .45*m if trino else 1)*negra(seg, .008, .03) + .22*pico(rui(seg, 1800, 6000, 70))*negra(seg, .01, .03))
def palote(k=0): return pico(mix(madera(1050 + 60*k, .07), fuu(.08, 700, 2600)*.25))          # la paleta contra su mano
def patitas(seg=.3, hz=16): return junto(*[(i/hz, madera(1900 + 260*(i % 3), .025), .6) for i in range(max(1, int(seg*hz)))])

# ------------------------------------------------------------------------------ el tambor, los palos y el piso
def taiko(k=1.0, seg=.62):
    n, t = T(seg); c = sen(barrido(seg, 118*k, 62*k, .35))*np.exp(-t/.19) + .35*sen(np.full(n, 176*k))*np.exp(-t/.07) + .55*pico(rui(seg, 240, 2600, 80))[:n]*np.exp(-t/.022); return pico(mix(c, madera(330*k, .16)*.35))
def aro_(k=0): return pico(mix(madera(840 + 90*(k % 2), .05), madera(1290, .03)*.5))          # el palo en el borde
def palos(n_=7, a=.30):
    """Los dos palos que llaman al combate: cada vez más seguidos y uno al final, solo."""
    uno = lambda d: pico(mix(madera(1480, d), madera(2230, d*.6)*.6)); T_ = [0.0] + list(np.cumsum([a*.74**i for i in range(n_ - 2)])); return junto(*[(q, uno(.10), .55 + .3*(i == 0)) for i, q in enumerate(T_)], (T_[-1] + .30, uno(.16), 1))
def tumba(k=1.0): return pico(mix(pum(104*k, 40, .55, 1700), rui(.30, 260, 2600, 82)*baja(int(.30*SR), .055)*1.25, madera(250, .14)*.45, taiko(.8*k)*.6))          # cae algo que pesa una tonelada
def paso_oso(k=0): return pico(mix(pum(92 - 5*(k % 2), 46, .24, 1100), rui(.12, 300, 1900, 84 + k)*baja(int(.12*SR), .03)*.7))
def rueda(seg, f=1.0, sem=88): n, t = T(seg); x = pico(rui(seg, 70*f, 620*f, sem))*(.55 + .45*np.sin(TA*np.cumsum(np.linspace(5, 11, n))/SR)); return pico(x + .55*pico(rui(seg, 700, 2800, sem + 1))*(.4 + .6*np.abs(np.sin(TA*np.cumsum(np.linspace(4, 9, n))/SR))))*negra(seg, .08, .12)
def retumba(seg=1.0, sem=90): n, t = T(seg); return pico(pico(rui(seg, 40, 240, sem)) + .6*pico(rui(seg, 260, 1300, sem + 1))*(.5 + .5*np.sin(TA*13*t)))*negra(seg, .12, .3)
def crac(k=1.0): return pico(mix(rui(.07, 900, 7500, 92)*baja(int(.07*SR), .012), madera(520*k, .09), np.concatenate([np.zeros(int(.05*SR)), rui(.10, 600, 5000, 93)*baja(int(.10*SR), .02)*.7])))
def golpe(k=0): return pico(mix(cachetada(), madera(520 + 40*(k % 4), .08)*.5, pum(150 - 6*(k % 4), 66, .22, 2000)*.9))
def palmada(k=0): return pico(mix(cachetada(), pum(210 - 8*(k % 3), 92, .16, 2600)*.8, fuu(.10, 500, 2600)*.3))
def chasco(k=0): return pico(rui(.14, 800, 6500, 97 + k)*baja(int(.14*SR), .026))          # lo seco del golpe: es lo que se oye en un teléfono
def golpazo(k=1.0): return pico(mix(cachetada()*1.1, tumba(k), pico(rui(.36, 340, 3800, 95)*baja(int(.36*SR), .075))*1.5, chasco()*.9, madera(560, .10)*.5, taiko(.72*k, .8)*.6))
def panza(k=0): return pico(mix(taiko(1.15 + .12*k, .45), cachetada()*.7))
def cae(seg=.5, f0=520, f1=1150): return tobogan(f0, f1, seg, .012, 9, 1.0)
def tumbo(k=0): return pico(mix(madera(270 + 40*(k % 3), .16), golpe_seco(180, 80, .16, .5, 2200)*.8, ras(.10, 900)*.4))
def palito(seg=.4, hz=11): return junto(*[(i/hz, madera(1500 + 240*(i % 2), .025), .8) for i in range(int(seg*hz))])          # el muñeco tirita

# ------------------------------------------------------------------------------ nieve, hielo, viento
def nieve(k=0, seg=.16): return pico(mix(rui(seg, 700, 5200, 100 + k)*baja(int(seg*SR), .04), pum(150, 90, .10, 900)*.5))
def puf(k=0): return pico(mix(pop(230, .10)*.5, rui(.30, 280, 3000, 104 + k)*baja(int(.30*SR), .07)))
def hielo(k=0, seg=.5): r = np.random.default_rng(110 + k); return junto((0, pico(paso_alto(ruido(int(.10*SR), 110 + k), 1800))*baja(int(.10*SR), .018), .9), *[(float(r.uniform(0, seg*.5)), tin(float(r.uniform(1500, 4300)), float(r.uniform(.08, .26))), float(r.uniform(.12, .40))) for _ in range(9)])
def pua(k=0): return pico(mix(np.concatenate([tobogan(420 + 60*k, 1500 + 160*k, .10, .003, 9)*.5, np.zeros(10)]), crac(1.2 + .1*k), tin(1700 + 210*k, .30)*.45, pum(150, 70, .18, 1800)*.7))
def viento(seg, f1=260, f2=1700, hz=.8, sem=116): n, t = T(seg); return pico(rui(seg, f1, f2, sem)[:n]*(.5 + .5*np.sin(TA*hz*t - 1))*np.interp(t/seg, [0, .15, .8, 1], [0, 1, 1, 0]) + 1e-9)
def ventisca(seg=1.2):
    n, t = T(seg); x = pico(rui(seg, 420, 3600, 118))*(.62 + .38*np.sin(TA*6.2*t)) + .55*pico(rui(seg, 2600, 9000, 119))*(.5 + .5*np.sin(TA*9.1*t + 1)); f = 640*(1 + .22*np.sin(TA*2.1*t) + .06*np.sin(TA*7*t)); return pico(x + .20*sen(f) + .10*sen(f*1.5))*np.interp(t/seg, [0, .06, .85, 1], [0, 1, .9, 0])
def tornado(seg=1.3): n, t = T(seg); hz = np.linspace(4, 9, n); g = .25 + .75*np.abs(np.sin(np.pi*np.cumsum(hz)/SR))**1.8; return pico(pico(rui(seg, 240, 2200, 121))*g + .5*pico(rui(seg, 1600, 7000, 122))*g**2 + .18*sen(barrido(seg, 210, 460, 1.0))*g)*np.interp(t/seg, [0, .10, .85, 1], [0, 1, .9, 0])
def destello(ns=('B5', 'E6', 'G6')): return brillitos(ns)
def cuenco(f=220, seg=2.0): n, t = T(seg); return pico(sum(a*sen(np.full(n, f*k*(1 + d)))*np.exp(-t/(seg*c)) for k, a, c, d in ((1, 1, .5, 0), (1, .7, .5, .004), (2.71, .5, .28, 0), (5.1, .25, .15, 0))))*np.minimum(t/.01, 1)
def coro_(ns, seg, v='o'): return junto(*[(0, coro(frec(nota(q)), seg, .8, vocal=v), .6) for q in ns])
def estrella_(s, seg=1.5): f = frec(nota(s)); return pico(mix(campana(f, seg, .9), tin(f*2, seg*.6)*.30, punteo(f, .9, .9)*.5))
def koto(s, d=.6, v=.8): return punteo(frec(nota(s)), d, v)
def rasgueo(ns, cada=.05, d=.9): return junto(*[(cada*i, koto(q, d, .9), .8) for i, q in enumerate(ns)])
def gente(seg=1.0, sem=126, v='o'):
    """El público de nieve: muchos «¡oooh!» chiquitos y blandos."""
    r = np.random.default_rng(sem); return junto(*[(float(r.uniform(0, .12)), paso_bajo(habla(seg*float(r.uniform(.8, 1)), [(0, f), (.3, f*1.18), (1, f*.88)], [(0, v), (1, v)], aire=.5, talla=1.25, sem=sem + i, vib=.02), 2600), .5) for i, f in enumerate((196, 233, 262, 311, 349, 392))])
def aplausos(seg=1.2, sem=134): r = np.random.default_rng(sem); return junto(*[(float(r.uniform(0, seg)), nieve(i % 6, .07), float(r.uniform(.2, .8))) for i in range(int(34*seg))])


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    p = lambda x, t, v=.5, pan=0.0, rev=.20: Z.poner(x, t0 + t - ini, v, pan, rev) if t >= ini else None; G = GOLPES.get(clip, [0]*12)
    if clip == 'Idle_loop':
        p(taiko(.8), 0, .60, 0, .4); p(palos(6), .30, .26, .2, .4); p(bostezo(), .86, .50); p(viento(2.4, 300, 1500, .5), .4, .14, -.3); p(fuu(.24, 160, 800), 3.12, .30); p(hum(1.3, .26, 4), 3.30, .44); p(tumba(1.1), 3.72, .62); p(jep(1), 3.70, .26, .1); p(nieve(1), 3.78, .30); p(palote(), 4.55, .20, .1); p(hum(1.1, .5, 6), 4.55, .36)
    if clip == 'Pesas':
        p(fuu(.5, 140, 700), .30, .36); p(retumba(.4), .55, .26); p(jep(), .50, .22, -.3); p(patitas(.12), .98, .16, -.4)
        for q, a in enumerate((1.02, 1.86, 2.70)): p(bufa(.30, 30 + q), a + .10, .26 if q != 1 else .10); p(tumba(1.35), a + .28, .24); p(aro_(q), a + .27, .16)
        p(bostezo(17), 1.92, .46); p(ñiii(.62, 54), 1.32, .34, -.4); p(ñiii(.85, 55), 2.42, .38, -.4); p(hum(1.5, .34, 7), 3.42, .40); p(ñiii(.44, 57), 3.62, .34, -.4); p(paso_oso(), 4.06, .70, -.1); p(pop(900, .06), 4.10, .30, -.3); p(yay(), 4.26, .56, -.4); p(destello(), 4.28, .26, -.3); p(jojo(3, 21, .9), 4.36, .26)
        p(tumbo(), 5.13, .44, -.4); p(guiii(.30, 59), 5.12, .40, -.4); p(oh(29, .30), 5.24, .44); p(fuu(.4, 140, 700), 6.0, .26); p(tumba(1.3), 6.60, .30); p(hum(1.0, .4, 9), 6.62, .24)
    if clip == 'Te':
        p(koto('E5', .5), .40, .24, .2); p(tin(1760, .3), .44, .16, .1); p(rui(.4, 1200, 5200, 140)*negra(.4, .2, .1), 1.05, .20); p(hum(1.35, .6, 8), 1.20, .46); p(junto((0, rui(.34, 900, 4200, 141)*negra(.34, .2, .05), 1)), 1.98, .30); p(glup(), 2.40, .24); p(hum(1.5, .30, 10), 2.70, .40)
        p(crac(1.5), 3.06, .85); p(hielo(3, .4), 3.07, .50); p(tin(2637, .5), 3.07, .34); p(oh(31, .22), 3.16, .40); p(madera(900, .06), 3.62, .10); p(madera(860, .06), 4.02, .10); p(patitas(.08), 3.40, .18, .1); p(ras(.2, 1400), 4.30, .24)
        for q, (a, f) in enumerate(((4.58, 660), (4.80, 784), (5.02, 740), (5.16, 660))): p(pico(sen(np.full(int(.19*SR), f*1.5)*(1 + .012*np.sin(TA*6*np.arange(int(.19*SR))/SR)))*negra(.19, .03, .06) + .12*pico(rui(.19, 1500, 4000, 142 + q))*negra(.19, .03, .06)), a, .22, 0, .3)
    if clip == 'Ritual':
        p(fuu(.3, 200, 900), .20, .20); [p(palmada(q), a, .80) for q, a in enumerate((.96, 1.36))]; [p(jep(q), a + .06, .20, .1) for q, a in enumerate((.96, 1.36))]; p(esfuerzo(.75, 33, .9), 1.90, .34); p(taiko(1.2), 1.86, .20); p(golpazo(.9), 2.88, 1.05, 0, .35); p(gente(.8), 2.94, .30, 0, .4); p(dosukoi(), 2.92, .72); p(ras(.18, 900), 3.55, .30); p(fuu(.30, 300, 2400), 3.86, .44); p(destello(('E6', 'G6', 'B6')), 4.02, .26); p(viento(.7, 1500, 6000, 1.2), 4.02, .16); p(puf(1), 4.62, .70, .1); p(guiii(.24, 60), 4.62, .30, .1); p(hum(1.6, .24, 12), 4.98, .30); p(nieve(3), 5.30, .40, .1); p(jep(2), 5.36, .34, .1); p(jojo(3, 23), 5.52, .34)
    if clip == 'Trampolin':
        p(jojo(7, 18), .22, .58); p(jojo(7, 24, 1.05), 1.72, .50); p(jojo(3, 27, .95), 3.10, .46); p(yay(61), .70, .40, .2); [p(pico(mix(AS.boing(150 + 26*q, 420 + 70*q, .26), panza(q)*.7)), a, .42, .1) for q, a in enumerate((1.30, 1.86, 2.56))]; p(tobogan(700, 1300, .5, .02, 9), 1.36, .10, .1); p(tobogan(700, 1500, .6, .02, 9), 1.92, .10, .1); p(tobogan(800, 1700, .75, .02, 9), 2.62, .12, .1); p(palote(2), 3.42, .40, .1); p(destello(), 3.46, .34, .1); [p(palmada(q), 3.66 + .21*q, .28) for q in range(3)]; p(yay(63), 3.62, .36, .1)
    if clip == 'Duerme_loop':
        for q in range(2): a = 2.2*q; p(pico(AS.ronquido()[:int(1.1*SR)]*np.hanning(int(1.1*SR))), a + .02, .50); p(oso(.95, [(0, FO*.75), (1, FO*.65)], [(0, 'm'), (1, 'm')], 36 + q, .6, .9), a + .05, .30); p(tobogan(760, 480, .85, .03, 6), a + 1.15, .13, .1, .3); p(gra(.5, [(0, FG*.9), (1, FG*1.05)], [(0, 'm'), (1, 'm')], 68 + q, .6), a + 1.25, .10, .15)
    if clip == 'Caminar_loop':
        for q in range(4): a = .02 + .70*q; p(paso_oso(q), a, .85, (-.1, .1)[q % 2]); p(tumba(1.3), a, .24); p(palote(q % 2), a + .02, .24, .1); p(aro_(q), a + .35, .18, .2)
        p(junto(*[(.70*q, hum(1.1 + .12*(q % 2), .3, 13 + q), .7) for q in range(4)]), .16, .30)
    if clip == 'Correr_loop':
        for q in range(3): a = .70*q; [p(paso_oso(j), a + d, .70*v, (-.12, .12)[j % 2]) for j, (d, v) in enumerate(((.03, 1), (.10, .7), (.36, 1), (.44, .7)))]; p(bufa(.22, 37 + q), a + .20, .40); p(jep(q), a + .40, .20, .1)
        p(retumba(2.0), 0, .30); p(yay(69), .30, .34, .1)
    if clip == 'Te_vio':
        p(pop(620, .10), .06, .34); p(oh(34, .30), .10, .56); p(pito(.16), .20, .24, .1); p(chasquea(0), .80, .70); p(chasquea(1), 1.06, .74); p(ras(.10, 1100), 1.22, .34); p(fuu(.26, 160, 700), 1.34, .40); p(golpazo(.72), 1.62, 1.15, -.1, .35); p(guiii(.26, 70), 1.66, .26, .1); p(crac(.7), 1.90, .60); p(crac(.6), 2.02, .70); p(retumba(.6), 2.0, .40); p(pico(mix(tumba(.9), crac(.8))), 2.10, .66, -.1); p(tobogan(520, 120, .95, .004, 7), 2.18, .22, 0, .5); p(pico(paso_bajo(golpazo(.6), 900)), 3.12, .60, 0, .7); p(gente(.5, 127), 3.18, .22, 0, .5)
        p(jojo(4, 40, 1.12, .17), 3.50, .52); [p(paso_oso(q), 3.50 + .19*q, .26) for q in range(3)]; p(golpazo(1.0), 4.46, .70); p(dosukoi(44)[:int(.7*SR)], 4.24, .56); p(palos(5, .16), 3.92, .20, .2, .4); p(jep(1), 4.52, .30, .1)
    if clip == 'Burla': [p(panza(q), a, 1.0) for q, a in enumerate((.42, .74))]; [p(pop(700 + 90*q, .05), a + .05, .22, .1) for q, a in enumerate((.42, .74, .90, 1.02))]; p(junto((0, hum(1.5, .24, 45), .9), (.32, hum(1.7, .28, 46), 1)), 1.24, .60); p(guiii(.3, 71), 1.12, .22, .1); p(fuu(.12, 600, 1800), 1.45, .14); p(fuu(.12, 600, 1800), 1.74, .14); p(jojo(3, 47, 1.1), 2.06, .44)
    if clip == 'Palmadas':
        [p(palmada(q), g, .76 + .04*q, (-.08, .08)[q % 2]) for q, g in enumerate(G[:6])]; [p(hep(q, .16), g - .03, .42) for q, g in enumerate(G[:6])]; [p(taiko(1.1 + .05*q, .4), g, .34) for q, g in enumerate(G[:6])]; [p(jep(q), g + .02, .14, .15) for q, g in enumerate(G[:6]) if q % 2]; p(bufa(.28, 41), 1.38, .44); p(oso(.42, [(0, FO*2.3), (.4, FO*2.8), (1, FO*1.6)], [(0, 'o'), (.6, 'a'), (1, 'a')], 48, .15, .6, .02), G[6] - .10, .74); p(golpazo(1.0), G[6], 1.15, 0, .3); p(cae(), G[6] + .06, .14, .3); p(tumbo(), G[6] + .70, .40, .5); p(hum(1.3, .4, 49), 2.20, .30)
    if clip == 'Embestida':
        p(paso_oso(0), .30, .46); p(aro_(0), .42, .34); p(paso_oso(1), .84, .54); p(aro_(1), .86, .40); p(bufa(.24, 42), .92, .46); p(pito(.20), 1.04, .34, .1); p(dosukoi(51, 1.1), 1.08, .74); [p(paso_oso(q), 1.18 + .065*q, .50) for q in range(5)]; p(fuu(.34, 200, 1800, .8), 1.14, .60); p(golpazo(.85), G[0], 1.2, 0, .3); p(golpe(2), G[0], .70); p(cae(.6, 480, 1300), G[0] + .05, .16, .3); p(ras(.5, 700), G[0] + .06, .44); p(rui(.5, 300, 2200, 143)*negra(.5, .02, .3), G[0] + .04, .40); p(tumbo(1), G[0] + .95, .38, .6); [p(paso_oso(q), 2.10 + .145*q, .20) for q in range(6)]; p(jojo(3, 52), 2.36, .36)
    if clip == 'Panzazo':
        p(hum(1.6, .26, 53), .16, .36); p(esfuerzo(.3, 54), .46, .46); p(paso_oso(0), .70, .60); p(fuu(.34, 200, 1500), .72, .50); p(oso(.62, [(0, FO*2.6), (1, FO*1.5)], [(0, 'a'), (1, 'a')], 55, .2, .3, .05), .74, .56); p(cae(.42, 1300, 420), .90, .22); p(guiii(.5, 72), .80, .26, .1); p(golpazo(.66), G[0], 1.25, 0, .35); p(panza(0), G[0], .80); p(chasco(1), G[0], .80); p(puf(3), G[0] + .02, .70); p(golpe(1), G[0], .60); p(gente(.7, 128), G[0] + .06, .30, 0, .4); p(golpazo(1.1), G[1], .60); p(crac(.7), G[0], .50); p(oh(56, .4), 1.80, .30); p(AS.boing(110, 330, .30), 2.40, .46); p(paso_oso(1), 2.86, .60); p(hum(1.2, .4, 57), 2.92, .30); p(pop(420, .14), 3.02, .44, .2)
    if clip == 'Enganagatos':
        p(cuenco(196, 1.0), .16, .26, 0, .4); p(viento(.6, 300, 1400, 1.0), .24, .16); p(palmada(0), G[0], 1.1, 0, .45); p(chasco(2), G[0], 1.2, 0, .5); p(golpazo(1.2), G[0], .60, 0, .3); p(fuu(.4, 500, 3800), G[0] + .02, .56, .2); p(tin(2093, .8), G[0], .20, 0, .4); p(palito(.6, 14), G[0] + .10, .34, .3); p(jojo(4, 58, 1.1, .176), 1.24, .60); p(gra(.40, [(0, FG*1.4), (1, FG*1.2)], [(0, 'i'), (1, 'i')], 73), 1.30, .24, .1)
    if clip == 'Llave':
        p(hum(1.5, .34, 59), .14, .46); p(aro_(0), .40, .30); p(aro_(1), .60, .30); p(palmada(1), G[0], .80); p(pico(mix(ras(.12, 900), madera(420, .1))), G[0], .50); p(esfuerzo(.95, 60, 1.05), .96, .56); [p(fuu(.26, 240 + 40*q, 1500), 1.08 + .27*q, .46, (.3, -.3)[q % 2]) for q in range(3)]; p(palito(.8, 12), 1.0, .30, .1); p(oso(.4, [(0, FO*2.4), (.4, FO*2.7), (1, FO*1.6)], [(0, 'a'), (1, 'a')], 61, .15, .6), G[1] - .06, .74); p(golpe(3), G[1], .80); p(fuu(.4, 300, 2600), G[1], .60, .3); p(cae(.7, 460, 1500), G[1] + .04, .20, .4); p(tumbo(1), G[2] + .70, .40, .6)
        p(tobogan(760, 620, .8, .05, 4), 2.36, .10); p(oso(.7, [(0, FO*1.7), (.5, FO*1.3), (1, FO*1.6)], [(0, 'u'), (1, 'o')], 62, .3, .1, .06), 2.44, .42); p(guiii(.6, 74), 2.60, .20, .1); [p(tin(2093 + 260*(q % 3), .2), 2.40 + .2*q, .10, .2*math.sin(q)) for q in range(5)]; p(hum(1.0, .3, 63), 3.40, .30)
    if clip == 'Losa':
        p(crac(.8), .44, .54); p(esfuerzo(.50, 64, .95), .52, .60); p(retumba(.5), .54, .50); [p(crac(.7 + .1*q), .62 + .10*q, .34) for q in range(3)]; p(oso(.34, [(0, FO*2.1), (1, FO*2.6)], [(0, 'a'), (1, 'a')], 65, .15, .7), .92, .66); p(crac(.5), .96, .80); p(golpe(1), G[0], .70); p(cae(.5, 480, 1200), G[0] + .02, .18, .2); p(fuu(.5, 160, 900), 1.12, .46); p(golpazo(.68), G[1], 1.2, 0, .32); p(chasco(3), G[1], .80); p(crac(.6), G[1], .70); p(puf(2), G[1] + .02, .80); p(tumbo(), 2.30, .44, .5); [p(paso_oso(q), 2.45 + .24*q, .28, .1) for q in range(3)]; p(hum(1.3, .3, 66), 2.62, .36); p(junto(*[(.05*q, nieve(q), .6) for q in range(6)]), 2.56, .40)
    if clip == 'Roca':
        p(golpazo(1.0), .50, .80); p(hielo(1), .54, .50); p(fuu(.3, 200, 900), .60, .36); p(palmada(2), .96, .54); p(pico(mix(hielo(2, .3), madera(300, .12))), .96, .44); [p(fuu(.17, 380, 1500), 1.14 + .17*q, .26, (.2, -.2)[q % 2]) for q in range(3)]; p(patitas(.4, 13), 1.16, .20, .1); p(jep(0), 1.52, .26, .1); p(dosukoi(67, 1.05), 1.44, .72); p(fuu(.34, 260, 2600), 1.90, .60, .2); p(cae(.26, 900, 360), 1.96, .20, .2)
        p(golpazo(.75), G[0], 1.15, .1, .32); p(hielo(4, .9), G[0], .80, .1, .3); p(hielo(5, .7), G[0] + .10, .44, .2, .3); p(cae(.5, 500, 1300), G[0] + .04, .14, .4); p(tumbo(1), G[0] + .75, .34, .6); p(jep(2), 2.84, .44, .1); p(tobogan(1400, 700, .24, .01, 8), 2.92, .16, .1); p(pop(1500, .04), 3.18, .44, .1); p(jojo(3, 68, 1.0, .18), 3.24, .46)
    if clip == 'Montanazo':
        p(hum(.95, .4, 69), .10, .36); p(retumba(.7), .40, .50); p(esfuerzo(.55, 70, .9), .42, .70); p(crac(.6), .96, .70); p(pico(mix(tumba(.9), rueda(.4))), .98, .60); p(fuu(.4, 140, 800), 1.04, .40); p(taiko(.8), 1.30, .40); p(taiko(.85), 1.50, .50); p(taiko(.9), 1.66, .60); p(rugido(.8, 71), 1.40, .70); p(fuu(.26, 160, 1200), 1.72, .60); p(golpazo(.55), G[0], 1.35, 0, .4); p(tumba(.7), G[0] + .03, .90); p(crac(.5), G[0], .80); p(rui(.7, 300, 3200, 144)*baja(int(.7*SR), .16), G[0], .80); p(gente(1.0, 129, 'a'), G[0] + .10, .36, 0, .5); p(retumba(1.1), G[0] + .05, .60)
        p(cae(.4, 700, 1500), 2.95, .16); p(fuu(.4, 200, 1000), 2.90, .36); p(tumba(1.2), 3.62, .60); p(pop(420, .14), 3.05, .34, .2); p(hum(1.4, .5, 72), 3.80, .46); p(palote(1), 3.9, .30, .1); p(destello(), 3.92, .26, .1)
    if clip == 'Rabieta':
        p(golpe(1), .10, .50, .1); p(guiii(.4, 75), .10, .60, .2); p(fuu(.2, 300, 1300), .22, .26, .2); p(pico(mix(pop(300, .1), nieve(2))), .46, .40); p(oso(.7, [(0, FO*1.6), (.5, FO*1.9), (1, FO*1.2)], [(0, 'u'), (.5, 'o'), (1, 'o')], 73, .35, .08, .03), .60, .56); [p(snif(q), 1.10 + .24*q, .26, .1) for q in range(2)]; p(gra(.34, [(0, FG*1.1), (1, FG*.85)], [(0, 'm'), (1, 'm')], 76, .2, .05), .84, .30, .1); p(hum(1.0, .4, 74), 1.36, .46); p(palote(0), 1.94, .30, .1)
        p(retumba(.9), 1.80, .60); p(rugido(1.25, 75), 2.0, 1.0, 0, .4)
        for q, g in enumerate(G): p(golpazo(.95 - .14*q), g, 1.05 + .10*q, 0, .35); p(hielo(6 + q, .6), g + .02, .30 + .12*q); p(taiko(.8 - .06*q, .9), g, .70); p(crac(.8 - .1*q), g, .50)
        p(rugido(.75, 77), 3.0, .62, 0, .3); p(cae(.6, 460, 1500), G[2] + .06, .18, .4); p(tumbo(1), G[2] + .9, .36, .6); p(bufa(.6, 43), 4.36, .54); p(bufa(.5, 44), 4.96, .34); p(palote(1), 5.1, .24, .1); p(jep(0), 5.16, .26, .1); p(hum(1.3, .4, 78), 5.40, .40)
    if clip == 'Pisoton':
        p(esfuerzo(.6, 79, .85), .40, .40); p(taiko(1.2), .50, .24); p(golpazo(.85), G[0] - .02, 1.05, 0, .32); [p(pua(q), g, .60 + .04*q, .08*q - .1) for q, g in enumerate(G)]; [p(hielo(10 + q, .4), g + .02, .26, .08*q) for q, g in enumerate(G)]; p(cae(.5, 480, 1200), G[1] + .1, .14, .3); p(dosukoi(80), 1.20, .60); p(tumbo(), 2.28, .36, .5); p(hielo(17, .9), 2.80, .64, .2, .3); p(crac(.9), 2.80, .44, .2); p(hum(1.2, .3, 81), 2.60, .28)
    if clip == 'Avalancha':
        p(ras(.3, 700), .30, .34); p(nieve(2, .24), .42, .40); p(yay(77), .92, .46, .1); p(palmada(0), 1.10, .40); p(rueda(1.0, 1.0), 1.12, .80, .1); p(guiii(.7, 78), 1.42, .34, .2); p(golpe(0), G[0], .86); p(taiko(1.0), G[0], .50); p(puf(1), 1.98, .70, .4); p(crac(.8), 1.98, .30, .4); p(hep(1), 1.40, .44); [p(rueda(1.05, .85, 88 + 3*q), 1.72 + .06*q, .70, (-.4, .4)[q]) for q in range(2)]; [p(golpe(q + 1), G[1] + .05*q, .86, (-.3, .3)[q]) for q in range(2)]; p(golpazo(1.0), G[1], .70); [p(puf(2 + q), 2.78 + .06*q, .70, (-.4, .5)[q]) for q in range(2)]; p(cae(.5, 500, 1300), 2.82, .14, .4); p(jep(1), 2.60, .34, .1); p(tumbo(), 3.36, .34, .6); p(jojo(3, 82), 3.10, .40)
    if clip == 'Sal':
        p(koto('A4', .5), .10, .20); p(ras(.2, 2600), .40, .44); p(fuu(.28, 400, 3000), .86, .50); p(hep(0, .24), .90, .50); p(tobogan(700, 2200, .4, .004, 7), 1.04, .12); p(destello(('B5', 'E6', 'G6', 'B6')), 1.20, .34, .1, .4); p(cuenco(330, 1.2), 1.24, .14, 0, .5)
        for q, g in enumerate(G): f = ('E6', 'D6', 'B5', 'G6', 'A5', 'E5')[q]; p(tobogan(2400 - 100*q, 900, .18, .003, 9), g - .18, .12, .15*math.sin(2*q)); p(pico(mix(estrella_(f, .7), golpe(q)*.7, hielo(20 + q, .2)*.5)), g, .62, .15*math.sin(2*q), .3)
        p(rui(.16, 2600, 9000, 145)*negra(.16, .02, .1), 2.52, .34); p(rui(.16, 2600, 9000, 146)*negra(.16, .02, .1), 2.74, .34); p(ñam(1), 2.92, .50); p(hum(1.5, .4, 83), 3.10, .46)
    if clip == 'Aplauso':
        p(retumba(.6), .36, .70); [p(puf(4 + q), .46 + .04*q, .60, (.5, -.5)[q]) for q in range(2)]; p(crac(.7), .48, .44); p(rugido(.4, 84)[:int(.4*SR)], .40, .30); p(gente(.6, 130), .62, .26, 0, .4); p(viento(.7, 200, 900, .9), 1.0, .24); p(taiko(.9), 1.20, .30); p(taiko(1.0), 1.45, .40); p(fuu(.24, 160, 1600, .8), G[0] - .20, .70); p(golpazo(.58), G[0], 1.3, 0, .42); p(palmada(0), G[0], .90, 0, .4); p(puf(6), G[0] + .02, .80); p(hielo(26, .8), G[0] + .02, .54, 0, .3); p(AS.boing(300, 140, .24), 1.92, .26); p(junto(*[(.05*q, nieve(q), .8) for q in range(7)]), 2.36, .50); p(tobogan(1300, 800, .6, .06, 4), 2.40, .08, .1); p(yay(79), 2.50, .36, .1); p(aplausos(.8), 2.45, .24, 0, .3); p(pop(500, .10), 3.06, .40, .2); p(hum(1.3, .3, 85), 2.70, .36)
    if clip == 'Ventisca':
        p(pico(mix(ras(.3, 1100), nieve(1, .3))), .14, .60); p(crac(.8), .28, .40); p(fuu(.3, 180, 800), .42, .30); p(hum(1.6, .3, 86), .62, .44); [p(ñam(q), a, .95) for q, a in enumerate((1.00, 1.24, 1.48))]; p(glup(), 1.66, .54); p(junto(*[(.09*q, campana(frec(nota(s)), .4, .6), .5) for q, s in enumerate(('E5', 'G5', 'A5', 'B5', 'E6'))]), 1.52, .32, .1, .3); p(hum(1.4, .30, 87), 1.80, .44)
        p(pop(1300, .05), 2.0, .40); p(tobogan(500, 1900, .30, .01, 20), 2.10, .24); p(tiritón(.44), 2.18, .80); p(palito(.42, 22), 2.20, .40); [p(tin(2800 + 220*q, .16), 2.22 + .07*q, .20) for q in range(6)]; p(jep(2), 2.34, .30, .1); p(oso(1.30, [(0, FO*2.0), (.2, FO*2.5), (1, FO*1.7)], [(0, 'u'), (.2, 'o'), (1, 'u')], 88, .7, .5, .02), 2.72, .60); p(ventisca(1.35), 2.70, 1.10, .15, .3); p(viento(1.3, 200, 900, 1.4), 2.72, .50); [p(pico(mix(nieve(q), golpe(q)*.6)), g, .56, .2) for q, g in enumerate(G)]; p(palito(.9, 15), 3.0, .26, .3); p(bufa(.3, 45), 4.10, .34); p(hum(1.0, .5, 89), 4.26, .44); p(tumbo(1), 4.60, .44, .5)
    if clip == 'Abanicazo':
        p(tobogan(600, 1700, .40, .02, 14), .14, .24, .1); p(jep(1), .12, .30, .1); p(destello(), .44, .30, .1); p(palmada(1), .64, .44); p(madera(480, .12), .64, .40); p(fuu(.22, 160, 1600, .8), G[0] - .14, .80); p(golpe(0), G[0], .46); p(hep(0, .24), G[0] - .08, .56); p(hum(1.3, .2, 90), 1.44, .30); p(fuu(.26, 160, 2200, .8), G[1] - .16, 1.0); p(golpazo(1.1), G[1], .70); p(oso(.4, [(0, FO*2.3), (.4, FO*2.7), (1, FO*1.7)], [(0, 'a'), (1, 'a')], 91, .15, .6), G[1] - .10, .74); p(tornado(1.45), G[1], 1.0, .2, .3); [p(golpe(q), g, .50, .2) for q, g in enumerate(G[2:])]; p(cae(.6, 480, 1500), 2.84, .16, .3); p(puf(8), 2.80, .50, .3); p(tobogan(1500, 700, .3, .02, 12), 2.66, .14, .1); p(palote(1), 2.98, .44, .1); p(tumbo(), 3.44, .34, .6); p(hum(1.2, .3, 92), 3.20, .30)
    if clip == 'Aurora':
        p(cuenco(196, 2.4), .16, .50, 0, .5); p(hum(1.0, .9, 93), .30, .36, 0, .5); p(coro_(('E3', 'B3', 'E4'), 1.3, 'o'), .60, .46, 0, .5); p(pico(sen(barrido(.9, 200, 800, .8))*negra(.9, .3, .2)), .66, .10, 0, .5); [p(estrella_(s, .8), .80 + .06*q, .24, .2*(-1)**q, .4) for q, s in enumerate(('E5', 'G5', 'A5', 'B5', 'D6', 'E6'))]; p(gente(.7, 131), 1.0, .22, 0, .5); p(coro_(('E3', 'B3', 'G4'), 1.5, 'a'), 1.5, .30, 0, .5)
        for q, g in enumerate(G[:7]): p(palmada(q), g, .80, .1*(-1)**q); p(taiko(1.0 + .06*q, .4), g, .46); p(estrella_(('E5', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6')[q], .4), g, .30, .15*(-1)**q, .35); p(hep(q, .14), g - .03, .34)
        p(oso(.45, [(0, FO*2.3), (.4, FO*2.9), (1, FO*1.7)], [(0, 'o'), (.6, 'a'), (1, 'a')], 94, .15, .6, .02), G[7] - .12, .74); p(golpazo(.75), G[7], 1.2, 0, .4); p(coro_(('E3', 'B3', 'E4', 'B4'), .9, 'a'), G[7], .50, 0, .5); p(estrella_('E6', 1.2), G[7], .40, 0, .5); p(cae(.6, 480, 1400), G[7] + .05, .14, .4); p(tumbo(1), G[7] + .85, .34, .6); p(tobogan(900, 300, .4, .004, 6), 3.35, .10, 0, .4); p(hum(1.2, .4, 95), 3.56, .40)
    if clip == 'Osa_Mayor':
        p(hum(1.2, .4, 96), .10, .36); p(cuenco(165, 2.6), .30, .46, 0, .6); p(viento(2.6, 200, 900, .4), .4, .20, 0, .4)
        for q, (a, s) in enumerate(zip(NOTAS_O, ('E5', 'G5', 'A5', 'B5', 'D6', 'E6', 'G6'))): p(estrella_(s, 2.0), a, .62, .30*math.sin(1.3*q), .6); p(koto(s, .9), a, .24, .30*math.sin(1.3*q), .5); q and p(tobogan(1500 + 130*q, 1900 + 150*q, .16, .003, 9), a - .02, .05, .2)
        p(junto(*[(0, estrella_(s, 1.2), .5) for s in ('E5', 'B5', 'E6', 'G6')]), 2.92, .44, 0, .6); p(coro_(('E2', 'B2', 'E3', 'G3'), 1.0, 'o'), 2.80, .56, 0, .6); p(gente(.8, 132), 2.96, .26, 0, .6); p(rugido(.7, 97), 3.06, .44, 0, .5); p(fuu(.30, 160, 1800, .85), G[0] - .28, .80); p(cae(.28, 1300, 300), G[0] - .28, .22)
        p(golpazo(.55), G[0], 1.35, 0, .45); p(tumba(.68), G[0] + .02, .80); p(hielo(30, 1.0), G[0], .80, 0, .4); p(crash(.6), G[0], .44, 0, .5); p(coro_(('E3', 'B3', 'E4', 'G4', 'B4'), 1.3, 'a'), G[0], .60, 0, .6); p(rui(.6, 300, 3400, 147)*baja(int(.6*SR), .15), G[0], .70); p(pop(420, .14), 4.62, .36, .2); p(yay(80), 4.50, .26, .1); p(hum(1.3, .5, 98), 4.66, .40)
    if clip == 'Golpe_fuerte': p(golpazo(1.15), 0, .70); p(golpe(0), 0, .80); p(ay_(), .06, .76); [p(paso_oso(q), a, .54) for q, a in enumerate((.16, .36))]; p(golpazo(.64), .68, 1.15, 0, .35); p(AS.boing(120, 300, .22), .76, .40); p(gente(.6, 133), .74, .30, 0, .4); p(guiii(.7, 81), .74, .36, .1); p(tumba(1.2), 1.02, .44); p(palote(2), 1.65, .46, .1); [p(nieve(q), 1.36 + .11*q, .26) for q in range(4)]; p(oso(.5, [(0, FO*1.3), (1, FO*1.6)], [(0, 'm'), (1, 'o')], 99, .3, .3), 1.36, .40); p(esfuerzo(.4, 100), 1.92, .36); p(paso_oso(1), 2.36, .50); p(hum(.95, .3, 101), 2.50, .30)
    if clip == 'Celebra':
        p(pito(.45), .14, .36, .1, .3); p(palos(5, .2), .26, .24, .2, .4); p(gente(1.0, 135, 'a'), .30, .34, 0, .4); p(junto((0, hum(.95, .22, 102), .8), (.30, hum(.9, .26, 103), .9)), .98, .56); p(guiii(.34, 82), 1.72, .30, .1); p(fuu(.4, 200, 900), 2.04, .30); p(dosukoi(104, 1.1), 2.06, .52); p(rasgueo(('E4', 'B4', 'E5', 'G5', 'B5', 'E6')), 2.44, .42, 0, .4); p(yay(83), 2.56, .44, .2); p(destello(), 2.50, .36, .1); p(gente(1.6, 136, 'a'), 2.55, .40, 0, .5); p(aplausos(1.7), 2.55, .40, 0, .4); [p(taiko(1.0, .5), 2.50 + .31*q, .40) for q in range(5)]; p(yay(85), 3.30, .40, .2); p(cuenco(196, 1.4), 4.50, .26, 0, .4); p(hum(1.0, .5, 105), 4.44, .40); p(jep(0), 4.60, .24, .1); p(palote(1), 5.56, .34, .1)
    if clip == 'Se_calma':
        [p(paso_oso(q), .16 + .24*q, .34) for q in range(2)]; p(hum(1.2, .3, 106), .30, .30); p(esfuerzo(.70, 107, .95), .98, .66); p(retumba(.7), 1.0, .50); p(ñiii(.55, 86), 1.10, .24, .1); p(pico(mix(AS.suelta(), pop(180, .16))), 1.66, .80); p(crac(.6), 1.68, .66); p(tumba(.9), 1.72, .60); p(yay(87), 1.86, .30, .1); p(fuu(.4, 140, 700), 2.70, .34); p(golpazo(1.0), 3.16, .60); p(hum(1.5, .5, 108), 3.26, .52); p(koto('E5', .8), 3.40, .26); p(koto('B4', .8), 3.62, .22)
    if clip == 'Muerte':
        p(golpazo(.95), 0, .80); p(golpe(1), 0, .60); p(oso(.9, [(0, FO*2.2), (.4, FO*1.7), (1, FO*1.1)], [(0, 'a'), (.5, 'o'), (1, 'o')], 109, .3, .25, .05), .08, .60); [p(paso_oso(q), .26 + .30*q, .36) for q in range(3)]; p(cae(.5, 620, 240), 1.20, .20); p(rechina_(.5), 1.16, .24); p(golpazo(.5), 1.72, 1.35, 0, .45); p(tumba(.62), 1.75, .90); p(crac(.5), 1.72, .60); p(retumba(1.0), 1.76, .60); p(gente(.9, 137), 1.84, .40, 0, .5); p(guiii(.45, 88), 1.74, .30, -.1); p(patitas(.40, 13), 2.40, .30, -.3)
        for q, a in enumerate((3.10, 3.42, 3.78)): p(pico(mix(palote(0), nieve(q))), a, .50, -.3); p(uno_dos(q), a + .02, .62 - .08*q, -.3)
        [p(buaa(89 + q, .40 + .06*q), a, .50, -.3, .3) for q, a in enumerate((3.98, 4.34))]; [p(snif(q), 4.72 + .16*q, .44, -.25) for q in range(2)]; p(pop(800, .05), 4.86, .30, -.1); p(ñiii(.50, 92), 5.02, .60, -.05); p(guiii(.2, 93), 5.56, .34, -.05); p(tumba(1.3), 5.56, .40); p(snif(3), 5.86, .34, -.05); p(taiko(1.0), 6.15, .30); p(ñiii(1.15, 94), 6.18, .74, 0); p(retumba(1.2), 6.24, .54); p(crac(.7), 6.56, .30); [p(taiko(.9 + .04*q, .5), 6.35 + .20*q, .26 + .06*q) for q in range(5)]
        p(gra(.7, [(0, FG*1.6), (.3, FG*2.0), (1, FG*1.7)], [(0, 'i'), (.3, 'a'), (1, 'a')], 95, .15, .05, .2), 7.30, .74, 0, .3); p(golpazo(1.2), 7.36, .50); p(rasgueo(('E3', 'B3', 'E4', 'G4', 'B4', 'E5')), 7.38, .70, 0, .5); p(gente(1.8, 138, 'a'), 7.50, .64, 0, .5); p(aplausos(2.2), 7.55, .50, 0, .4); p(destello(('E6', 'G6', 'B6', 'E6')), 7.6, .34)
        for q, (s, d) in enumerate((('E5', .30), ('G5', .30), ('A5', .60), ('B5', .30), ('A5', .30), ('G5', .45), ('E5', .45), ('D5', .30), ('E5', 1.6))): a = 8.55 + sum((.30, .30, .60, .30, .30, .45, .45, .30, 1.6)[:q]); p(flauta(frec(nota(s)), d*1.15, .7), a, .40, .1, .6); p(koto(s[:-1] + str(int(s[-1]) - 1), .9), a, .34, -.2, .5)
        p(coro_(('E3', 'B3', 'E4'), 2.6, 'o'), 9.6, .20, 0, .6); [p(ñiii(.22, 96 + q), a, .24, 0) for q, a in enumerate((9.9, 11.0, 12.0))]; p(yay(99), 12.12, .44, 0, .4)
def rechina_(seg=.5): n, t = T(seg); f = np.linspace(150, 260, n); return pico(paso_banda(signal.sawtooth(TA*np.cumsum(f)/SR)*(.4 + .6*(np.sin(TA*np.cumsum(f*.12)/SR) > 0)), 400, 2600)*negra(seg, .08, .1))


# ------------------------------------------------------------------------------ el viento de la cumbre y la música: cinco notas (mi, sol, la, si, re)
def cumbre_(seg, sem=150):
    n = int(seg*SR); t = np.arange(n)/SR; return pico(pico(paso_banda(ruido(n, sem), 180, 900))*(.35 + .65*(.5 + .5*np.sin(TA*t/6.7 + .6))*(.6 + .4*np.sin(TA*t/2.7))) + .20*pico(paso_banda(ruido(n, sem + 1), 1200, 4200))*(.5 + .5*np.sin(TA*t/4.9))**2)
MEL = [[('E5', 0, 1.5), ('G5', 1.5, .5), ('A5', 2, 2)], [('B5', 0, 1), ('A5', 1, .5), ('G5', 1.5, .5), ('E5', 2, 2)], [('D5', 0, 1), ('E5', 1, 1), ('G5', 2, 1), ('E5', 3, 1)], [('B4', 0, 3)],
       [('E5', 0, 1.5), ('G5', 1.5, .5), ('B5', 2, 2)], [('D6', 0, 1), ('B5', 1, .5), ('A5', 1.5, .5), ('B5', 2, 2)], [('A5', 0, 1), ('G5', 1, 1), ('E5', 2, 1), ('D5', 3, 1)], [('E5', 0, 3)]]
BAJ = ['E2', 'E2', 'D2', 'B1', 'E2', 'G2', 'D2', 'E2']
DON = [(0, 1.0), (.75, .5), (1.5, .8), (2, .9), (2.75, .5), (3, .6), (3.5, .8)]          # don-doko-don
def tema(M, t0, t1, tipo, vol, desde=0):
    """tipo: calma (cuerda pulsada y flauta), paseo (tambor blando y marimba) o pelea (taiko, cuerdas cortas, flauta aguda y metales)."""
    P = {'calma': .56, 'paseo': .35, 'pelea': .29}[tipo]; k = desde
    while t0 + 4*(k - desde)*P < t1 - .1:
        b = t0 + 4*(k - desde)*P; c = k % 8; r_ = nota(BAJ[c]); q = lambda x, a, v, pan=0.0, rev=.25: M.poner(x, b + a*P, v*vol, pan, rev) if b + a*P < t1 - .05 else None; corta = lambda d, a: max(.08, min(d*P, t1 - b - a*P + .05))
        if tipo == 'calma': q(koto(BAJ[c][0] + str(int(BAJ[c][1]) + 1), 1.4), 0, .42, -.2, .35); [q(koto(s, .9, .6), a, .20, .3, .35) for a, s in ((1, 'B3'), (2, 'E4'), (3, 'B3'))]; c % 4 == 3 and q(cuenco(330, 1.6), 3, .10, .3, .5)
        if tipo == 'paseo': q(taiko(.9, .5), 0, .46); q(aro_(0), 1, .20, .3); q(taiko(1.05, .4), 2, .30); q(aro_(1), 3, .20, .3); [q(marimba(frec(r_ + 24 + x), .3, .7), a, .26, -.3) for a, x in ((0, 0), (1.5, 7), (2, 12), (3, 7))]
        if tipo == 'pelea':
            [q(taiko((.82, 1.12)[a not in (0, 2)], .5), a, .62*v) for a, v in DON]; [q(aro_(int(a*2)), a, .16, .35) for a in (.5, 1, 2.5, 3.25)]; c % 4 == 3 and [q(taiko(1.25, .3), a, .40, .1) for a in (3, 3.25, 3.5, 3.75)]
            q(bajo(frec(r_ + 12), corta(1.6, 0), .9), 0, .40); q(bajo(frec(r_ + 12), corta(1.4, 2), .8), 2, .34); [q(cuerdas(frec(r_ + 24 + x), .12, .9, corto=True), i*.5, .26, -.35) for i, x in enumerate((0, 0, 7, 0, 12, 7, 0, 7))]
        for s, a, d in MEL[c]:
            f = frec(nota(s)); x = corta(d, a)
            if tipo == 'calma': (q(flauta(f, x, .7), a, .34, .15, .5) if c >= 4 or desde else q(koto(s, x*1.3, .8), a, .40, .1, .4))
            if tipo == 'paseo': q(pizz(f, .3, .8), a, .40, -.2); q(flauta(f, x*.7, .6), a, .20, .2, .35)
            if tipo == 'pelea': q(flauta(f, x, .9), a, .34, .25, .35); q(punteo(f/2, x*1.2, 1.0), a, .40, -.2, .25); q(metal(f/2, x, .7), a, .20, .3, .3) if c >= 4 else None
        k += 1

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(cumbre_(total + .3), 0, .12, 0, .2)
    for a, b, tipo, v, k in ((1.2, s('Te', 2.9), 'calma', .66, 0), (s('Te', 4.4), s('Ritual', 2.6), 'calma', .50, 4), (s('Trampolin', .2), s('Duerme_loop', 3.2), 'calma', .50, 4), (s('Caminar_loop'), s('Correr_loop'), 'paseo', .62, 0), (s('Correr_loop'), s('Te_vio', .06), 'pelea', .46, 0), (s('Burla', .2), s('Palmadas'), 'paseo', .46, 4),
                             (s('Palmadas'), s('Rabieta', .06), 'pelea', .54, 0), (s('Pisoton'), s('Aurora', .1), 'pelea', .50, 0), (s('Aurora', 1.75), s('Osa_Mayor'), 'pelea', .40, 4), (s('Celebra', .2), s('Celebra', 4.4), 'paseo', .44, 4), (s('Se_calma', 3.3), s('Se_calma', 4.2), 'calma', .4, 0)): tema(M, a, b, tipo, v, k)
    for a, L in ((2.3, ('E3', 'B3')), (3.9, ('D3', 'A3')), (5.6, ('C3', 'G3'))): [M.poner(cuerdas(frec(nota(q)), 1.7, .5), s('Muerte', a), .20, (-.2, .2)[j], .5) for j, q in enumerate(L)]
    ir = respuesta_sala(1.8, .42, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); x = sfx*.95 + mus*du*.84; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2)          # lo que quedó bajito sube hasta 7 dB
    x = x*np.minimum(1, (total - t)/.8).clip(0, 1); return dominar(paso_alto(x, 32), -16.4, .84)

def junta(salida, crf='29'):
    import oso_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=0.69:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/oso_*.ogg y su volumen en indice.json
class Corrido:
    """Una mezcla que adelanta o atrasa lo que le ponen: `va` lleva del segundo de la animación al del juego (None = eso no suena)."""
    def __init__(s, Z, va): s.Z, s.va = Z, va
    def poner(s, x, t, v=1.0, pan=0.0, rev=.2): t = s.va(t); t is not None and s.Z.poner(x, t, v, pan*.6, rev*.55)

CONTACTO = .385          # a cuántos segundos del aviso llega su golpe normal (0,70 x 0,55): igual que contacto_voz en oso_forzudo.gd
def _golpes_de_siempre(Z, n):
    p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO
    if n in ('oso_palmada', 'oso_zurda'): q = int(n == 'oso_zurda'); p(fuu(.22, 240, 1500), .08, .34); p(hep(q, .18), c - .05, .52); p(palmada(q), c, 1.0); p(golpe(q), c, .46); p(taiko(1.1 + .1*q, .4), c, .40); p(jep(q), c + .05, .14)
    if n == 'oso_empujon': p(esfuerzo(.26, 121, .95), .06, .50); p(fuu(.26, 200, 1500), .10, .36); p(palmada(2), c, 1.0); p(golpazo(1.2), c, .70); p(golpe(2), c, .60); p(jep(1), c + .10, .16)
    if n == 'oso_barrigazo': p(hum(1.6, .18, 122), .02, .40); p(fuu(.24, 200, 1300), .12, .34); p(panza(0), c, 1.0); p(golpazo(1.1), c, .60); p(AS.boing(130, 330, .24), c + .02, .50); p(jojo(2, 123, 1.05), c + .26, .34)

def _te_vio(t):
    """El mismo recorte que hace oso_juego.py con la animación (VIO): lo que se saltea no suena."""
    if .5 < t < 1.18 or 3.3 < t < 4.1: return None
    if 3.0 < t <= 3.3: return 1.84 + (t - 3.1)          # la montaña sigue cayendo muy abajo
    from oso_juego import VIO; return float(np.interp(t, [q[1] for q in VIO], [q[0] for q in VIO]))
R_MUERTE = 1.3
# nombre -> (clip, segundos, cómo se corre, a cuánto tiene que sonar en LUFS). Los golpes grandes, como los del búho; las gracias, bajito
JUEGO = {**{'oso_' + n: (c, d, None, v) for n, c, d, v in (('palmadas', 'Palmadas', 3.0, -22), ('embestida', 'Embestida', 3.1, -21.5), ('panzazo', 'Panzazo', 3.5, -21), ('enganagatos', 'Enganagatos', 2.3, -22), ('llave', 'Llave', 4.0, -22), ('losa', 'Losa', 3.4, -21.5),
           ('roca', 'Roca', 3.9, -21.5), ('montanazo', 'Montanazo', 4.4, -20.5), ('pisoton', 'Pisoton', 3.4, -21.5), ('avalancha', 'Avalancha', 3.9, -22), ('sal', 'Sal', 3.7, -22.5), ('aplauso', 'Aplauso', 3.4, -21), ('ventisca', 'Ventisca', 5.2, -23), ('abanicazo', 'Abanicazo', 3.6, -22),
           ('aurora', 'Aurora', 4.2, -22), ('osa_mayor', 'Osa_Mayor', 5.6, -20.5), ('rabieta', 'Rabieta', 6.1, -20.5), ('burla', 'Burla', 2.9, -26), ('celebra', 'Celebra', 6.0, -25), ('se_calma', 'Se_calma', 4.3, -27), ('pesas', 'Pesas', 7.3, -32), ('te', 'Te', 5.8, -33), ('ritual', 'Ritual', 6.4, -31),
           ('trampolin', 'Trampolin', 4.5, -32), ('siesta', 'Duerme_loop', 4.4, -36))},
         'oso_te_vio': ('Te_vio', 2.9, _te_vio, -23), 'oso_muere': ('Muerte', 7.0, lambda t: t/R_MUERTE if t < 8.4 else None, -23), 'oso_palmada': (None, .95, None, -23.5), 'oso_zurda': (None, .95, None, -23.5), 'oso_empujon': (None, 1.0, None, -23), 'oso_barrigazo': (None, 1.1, None, -23),
         'oso_herido_1': (lambda Z: Z.poner(ay_(), 0, .8), .5, None, -25), 'oso_herido_2': (lambda Z: Z.poner(oso(.34, [(0, FO*1.9), (.3, FO*2.3), (1, FO*1.4)], [(0, 'o'), (1, 'u')], 131, .2, .4), 0, .8), .45, None, -25), 'oso_herido_3': (lambda Z: Z.poner(bufa(.30, 132), 0, .8), .45, None, -25.5),
         'oso_paso': (lambda Z: (Z.poner(paso_oso(0), 0, .9), Z.poner(paso_oso(1), .10, .6), Z.poner(aro_(0), .06, .10)), .42, None, -36)}

def _lufs(ruta):
    import re
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s*(-?[\d.]+) LUFS', o)[-1])

def para_el_juego(solo=()):
    import json
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); ir = respuesta_sala(1.0, .42, 9); vol = {}
    for n, (clip, seg, va, meta) in JUEGO.items():
        if solo and n not in solo: continue
        Z = Mezcla(seg + .5, False); W = Corrido(Z, va or (lambda t: t))
        if callable(clip): clip(W)
        elif clip: efectos(W, clip, 0.0, seg)
        else: _golpes_de_siempre(W, n)
        x = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.8).mean(0); x = paso_alto(x, 38)[:int(seg*SR)]; f = min(int(.12*SR), len(x)//3); x[-f:] *= np.linspace(1, 0, f)**1.5
        if clip not in ('Pesas', 'Te', 'Trampolin'): r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)          # lo bajito sube un poco: en el teléfono no se oiría
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(base, n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{n:18s} {len(x)/SR:5.2f} s  {l:6.1f} LUFS  {vol[n]:6.1f} dB')
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(sys.argv[2:])
    elif sys.argv[1:2] == ['pista']: import oso_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
