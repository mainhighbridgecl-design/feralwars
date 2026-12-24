"""Sonido del video del Murciélago dramático: su voz de conde (suspira, se queja y se ríe por la nariz), el violín de Crescendo, la capa, la
espada, el ataúd, la lámpara y el órgano, que toca de verdad el comienzo de la Tocata en re menor de Bach (de dominio público).

De fondo, la noche en la torre: viento, brasas y algún lobo a lo lejos. La música es propia: un vals en re menor, despacio cuando presume y a
galope cuando pelea; es la misma melodía. En la Tocata y en la muerte la música se calla y toca lo que se ve.

Uso: python3 herramientas/murcielago_sonido.py pista salida.wav
     python3 herramientas/murcielago_sonido.py efecto salida.wav nombre [args]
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
from murcielago_ataques import GOLPES, NOTAS_T
TA = 2*math.pi
def junto(*P):
    """[(segundo, sonido, volumen)] en una sola pista."""
    y = np.zeros(int((max(a + len(x)/SR for a, x, v in P) + .01)*SR))
    for a, x, v in P: i = int(a*SR); y[i:i + len(x)] += x*v
    return pico(y)
def negra(seg, a=.02, b=.05): n, t = T(seg); return np.minimum(t/a, 1)*np.minimum((seg - t)/b, 1).clip(0, 1)
def baja(n, c): return np.exp(-np.arange(n)/SR/c)
def rui(seg, f1, f2, sem=1): return paso_banda(ruido(int(seg*SR), sem), f1, f2)

# ------------------------------------------------------------------------------ la voz: un conde de seiscientos años (según él)
FV = 150.0          # re 3, terciopelo
def conde(seg, tono, vocal, sem=1, aire=.14, ronco=.08, vib=.012, amp=((0, 0), (.07, 1), (.75, .9), (1, 0)), talla=.92):
    x = pico(habla(seg, tono, vocal, amp=amp, aire=aire, ronco=ronco, talla=talla, sem=sem, vib=vib, vib_hz=5.2)); b = pico(habla(seg, [(u, f*1.006) for u, f in tono], vocal, amp=amp, aire=aire*1.5, ronco=ronco, talla=talla*1.05, sem=sem + 40, vib=vib*1.2, vib_hz=4.8)); n = min(len(x), len(b)); return pico(x[:n] + .4*b[:n])
def hm(sube=1.2, seg=.40, sem=3): return conde(seg, [(0, FV), (.4, FV*sube), (1, FV*(.9 + .3*(sube - 1)))], [(0, 'm'), (1, 'm')], sem)
def ay(f=1.0, seg=.55, sem=5): return conde(seg, [(0, FV*2.1*f), (.25, FV*2.45*f), (.7, FV*1.7*f), (1, FV*1.25*f)], [(0, 'a'), (.55, 'a'), (.85, 'i'), (1, 'i')], sem, .16, .12, .035)
def demi(sem=7):
    """«¡Ay... de mííí!»"""
    return junto((0, ay(1.0, .42, sem), .9), (.44, conde(.14, [(0, FV*1.5), (1, FV*1.5)], [(0, 'e'), (1, 'e')], sem + 1), .7), (.60, conde(.75, [(0, FV*1.9), (.3, FV*2.3), (1, FV*1.2)], [(0, 'm'), (.12, 'i'), (1, 'i')], sem + 2, .2, .08, .05), 1))
def suspiro(sem=9, seg=.75): return conde(seg, [(0, FV*2.0), (.3, FV*1.7), (1, FV*.9)], [(0, 'a'), (.6, 'a'), (1, 'm')], sem, .5, .05, .015, ((0, 0), (.15, 1), (.5, .6), (1, 0)))
def susto(sem=11): n, t = T(.36); x = rui(.36, 900, 4200, sem)*np.interp(t/.36, [0, .7, 1], [.1, 1, 0]); return pico(mix(pico(x)*.7, conde(.36, [(0, FV*1.7), (1, FV*2.7)], [(0, 'a'), (1, 'a')], sem, .8, .05, 0, ((0, 0), (.7, .8), (1, 0)))*.8))
def risa(sem=14, f=1.0, k=5):
    """«Jo, jo, jo»: baja la escalera y remata por la nariz."""
    return junto(*[(.155*i, conde(.17, [(0, FV*(2.0 - .17*i)*f), (1, FV*(1.55 - .14*i)*f)], [(0, 'o'), (1, 'a' if i % 2 else 'o')], sem + i, .30, .12, 0, ((0, 0), (.10, 1), (.55, .6), (1, 0))), 1 - .08*i) for i in range(k)])
def carcajada(sem=20): return junto(*[(.14*i, conde(.16, [(0, FV*(1.7 + .14*i)), (1, FV*(1.4 + .12*i))], [(0, 'u' if i < 2 else 'a'), (1, 'a')], sem + i, .25, .25, 0, ((0, 0), (.10, 1), (.6, .7), (1, 0))), .8 + .05*i) for i in range(4)], (.58, conde(.80, [(0, FV*2.5), (.2, FV*2.7), (1, FV*1.4)], [(0, 'a'), (1, 'a')], sem + 9, .2, .30, .06), 1))
def rabia(seg=.6, sem=30): return conde(seg, [(0, FV*.8), (.8, FV*2.1), (1, FV*2.3)], [(0, 'm'), (.4, 'e'), (1, 'a')], sem, .15, .8, .03, ((0, .1), (.8, 1), (1, .2)))
def que(sem=33): return conde(.34, [(0, FV*1.2), (1, FV*2.6)], [(0, 'e'), (1, 'e')], sem, .2, .2, 0)
def ole(sem=35): return junto((0, conde(.16, [(0, FV*1.6), (1, FV*1.9)], [(0, 'o'), (1, 'o')], sem), .8), (.15, conde(.62, [(0, FV*2.2), (.2, FV*2.4), (1, FV*1.8)], [(0, 'l'), (.12, 'e'), (1, 'e')], sem + 1, .15, .15, .03), 1))
def salud(sem=38): return junto((0, conde(.18, [(0, FV*1.4), (1, FV*1.5)], [(0, 'a'), (1, 'a')], sem, .4), .8), (.18, conde(.50, [(0, FV*1.8), (.3, FV*2.0), (1, FV*1.3)], [(0, 'l'), (.15, 'u'), (1, 'u')], sem + 1, .15, .08, .02), 1))
def puaj(sem=41): return junto((0, conde(.30, [(0, FV*1.3), (1, FV*.8)], [(0, 'u'), (.4, 'a'), (1, 'e')], sem, .4, .9, 0), 1), (.26, rui(.24, 700, 3400, sem)*negra(.24, .02, .16), .55))
def ñam(k=0): return pico(mix(pop(300 + 30*k, .07), AS.cronch()*.8, conde(.13, [(0, FV*1.2), (1, FV*.9)], [(0, 'm'), (1, 'a')], 44 + k)*.6))
def tada(sem=46): return conde(.6, [(0, FV*1.9), (.2, FV*2.3), (1, FV*1.9)], [(0, 'a'), (1, 'a')], sem, .15, .1, .03)
def shh(seg=.22, f=2400, sem=48): return pico(rui(seg, f*.6, f*2.4, sem)*negra(seg, .04, .1))

# ------------------------------------------------------------------------------ Crescendo, su araña violinista
def violin(n, d=.4, v=.9, corto=False): return pico(cuerdas(frec(nota(n)), d, v, corto=corto))
def frase(notas, cada=.13, d=.16, fin=.6): return junto(*[(cada*i, violin(q, fin if i == len(notas) - 1 else d, .8, i < len(notas) - 1), .8) for i, q in enumerate(notas)])
def triste(k=0): return frase((('A5', 'G5', 'F5', 'E5', 'D5'), ('D5', 'C#5', 'D5', 'A4'))[k], .19, .2, .7)
def stacc(*ns, d=.30): return junto(*[(0, violin(q, d, .9), .6) for q in ns], (0, timpani(73.4, .7), .4))          # el acordazo de película
def cartel(): return pico(mix(pop(520, .08), madera(1500, .06)*.8, tin(2600, .08)*.2))
def patitas(seg=.3, hz=22): return junto(*[(i/hz, madera(2500 + 300*(i % 3), .02), .6) for i in range(max(1, int(seg*hz)))])
def desafina(): n, t = T(.5); f = barrido(.5, 640, 470, .8)*(1 + .02*np.sin(TA*7*t)); return pico(paso_banda(signal.sawtooth(TA*np.cumsum(f)/SR), 400, 4200)*negra(.5, .02, .2))

# ------------------------------------------------------------------------------ cosas
def capa(seg=.30, k=0): n, t = T(seg); return pico(rui(seg, 180 + 30*k, 1700, 50 + k)*np.sin(np.pi*np.minimum(t/seg, 1))**1.5*(1 + .5*np.sin(TA*(17 + 3*k)*t)))
def aletazo(k=0): return pico(mix(pum(120, 62, .16, 900)*.7, fuu(.24, 200 + 30*(k % 2), 1000)))
def vaina(): return pico(mix(junto((0, tobogan(1500, 3600, .22, .004, 9), .30), (0, rui(.24, 2600, 9000, 53)*negra(.24, .05, .08), .8)), np.concatenate([np.zeros(int(.17*SR)), tin(3150, .8)*.7])))
def acero(k=0): return pico(mix(tin(2500 + 260*(k % 4), .35), metalico(1720 + 90*k, .30, dec=9)*.5, rui(.05, 3000, 10000, 54 + k)*baja(int(.05*SR), .010)))
def latigo(k=0): return pico(mix(fuu(.18, 600, 3600, .8), np.concatenate([np.zeros(int(.13*SR)), rui(.05, 1500, 8000, 58 + k)*baja(int(.05*SR), .010)*1.2])))
def tumbo(k=0): return pico(mix(madera(280 + 40*(k % 3), .16), golpe_seco(180, 80, .16, .5, 2200)*.8, ras(.10, 900)*.4))
def piedra(k=1.0): return pico(mix(pum(110*k, 44, .45, 1700), rui(.24, 260, 2400, 62)*baja(int(.24*SR), .05)*1.3, madera(330, .12)*.4))
def golpe(k=0): return pico(mix(cachetada(), madera(600 + 45*(k % 4), .08)*.55, pum(160 - 6*(k % 4), 70, .20, 2000)*.8))
def golpazo(k=1.0): return pico(mix(cachetada(), piedra(k), rui(.32, 350, 3800, 63)*baja(int(.32*SR), .06)*1.3, pum(92*k, 36, .6, 1300)*.8))
def destello(): return brillitos(('A6', 'D7', 'F7'))
def cae(seg=.45, f0=520, f1=1150): return tobogan(f0, f1, seg, .012, 9, 1.0)
def puf(k=0): return pico(mix(pop(260, .10)*.7, rui(.26, 300, 2600, 66 + k)*baja(int(.26*SR), .06)))
def pasitos(seg, hz=9.0): return junto(*[(i/hz, madera(1700 + 240*(i % 2), .025), .8) for i in range(int(seg*hz))])
def taconcito(k=0): return pico(mix(madera(980 + 80*(k % 2), .05), golpe_seco(200, 110, .06, .4, 1800)*.6))
def zumba(seg, hz=8.0, f1=300, f2=1900, sem=68): n, t = T(seg); return pico(rui(seg, f1, f2, sem)[:n]*(.15 + .85*np.abs(np.sin(np.pi*hz*t))**2.2)*np.interp(t/seg, [0, .08, .9, 1], [0, 1, 1, 0]))
def rechina(seg=.6, f=210, sem=70): n, t = T(seg); r = np.random.default_rng(sem); f_ = f*(1 + .5*np.interp(t, np.linspace(0, seg, 9), np.sort(r.uniform(0, 1, 9)))); s = signal.sawtooth(TA*np.cumsum(f_)/SR)*(.4 + .6*(np.sin(TA*np.cumsum(f_*.13)/SR) > 0)); return pico(paso_banda(s, 500, 3200)*negra(seg, .06, .15))
def bisagra(): return pico(mix(rechina(.45, 190), np.concatenate([np.zeros(int(.36*SR)), madera(210, .2)*.8])))
def portazo(): return pico(mix(madera(190, .25), madera(330, .16)*.7, pum(130, 52, .35, 1800), rui(.10, 400, 3000, 71)*baja(int(.10*SR), .02)))
def tictac(n_=4): return junto(*[(.25*i, tin(3300 if i % 2 else 2700, .05), .7) for i in range(n_)])
def chirrido_murci(k=0): f = 3400 + 420*(k % 4); return pico(sen(barrido(.07, f, f*1.35, .7))*negra(.07, .006, .03) + .35*sen(barrido(.07, f*.5, f*.7, .7))*negra(.07, .006, .03))
def revoloteo(seg, sem=73):
    """Una bandada: aletitas y chillidos."""
    r = np.random.default_rng(sem); n = int(seg*SR); y = np.zeros(n)
    for k in range(int(seg*34)): q = fuu(.05, float(r.uniform(500, 900)), float(r.uniform(1600, 3000)))*r.uniform(.3, 1); i = int(r.uniform(0, seg - .06)*SR); y[i:i + len(q)] += q[:n - i]
    for k in range(int(seg*8)): q = chirrido_murci(k)*r.uniform(.12, .32); i = int(r.uniform(0, seg - .08)*SR); y[i:i + len(q)] += q[:n - i]
    return pico(y)*np.interp(np.arange(n)/n, [0, .08, .85, 1], [0, 1, .9, 0])
def sombra_(seg=.8): n, t = T(seg); x = paso_banda(ruido(n, 75), 70, 700)*np.interp(t/seg, [0, .5, 1], [.1, 1, .1]); return pico(pico(x) + .7*sen(barrido(seg, 52, 96, .7))*negra(seg, .2, .2))
def bestia(sem=77): return pico(habla(.75, [(0, 78), (.3, 104), (1, 62)], [(0, 'o'), (.4, 'a'), (1, 'o')], ronco=1.2, talla=.70, sem=sem, aire=.4))
def garras(k=0): return pico(junto(*[(.018*i, rui(.16, 1400 + 260*i, 8200, 80 + 5*k + i)*baja(int(.16*SR), .035), .8) for i in range(4)], (0, latigo(k), .8)))
def liquido(seg=.4, f=1.0, sem=85):
    n, t = T(seg); x = paso_banda(ruido(n, sem), 260*f, 2600*f)*np.exp(-t/.08); r = np.random.default_rng(sem); y = pico(x)*.7
    for k in range(int(seg*18)): q = pop(float(r.uniform(320, 800)*f), .05)*r.uniform(.2, .5); i = int(r.uniform(0, max(.01, seg - .08))*SR); y[i:i + len(q)] += q[:max(0, n - i)]
    return pico(y)
def ola(seg=1.7):
    n, t = T(seg); u = t/seg; return pico(paso_banda(ruido(n, 88), 90, 1300)*np.interp(u, [0, .35, .45, 1], [.05, .8, 1, 0]) + .8*paso_banda(ruido(n, 89), 1500, 8000)*np.interp(u, [0, .34, .42, .7, 1], [0, .15, 1, .3, 0]) + .5*sen(barrido(seg, 48, 88, .5))*np.interp(u, [0, .4, 1], [.2, 1, 0]))
def vidrio(f=1760, seg=.9): return pico(mix(tin(f, seg), tin(f*1.5, seg*.6)*.4))
def cristales(seg=.9, k=1.0, sem=92):
    r = np.random.default_rng(sem); n, t = T(.20); P = [(0, pico(paso_alto(ruido(n, sem), 2200)*np.exp(-t/.030)), .9)]
    for i in range(int(26*k)): P.append((float(r.uniform(0, seg*.75)**1.2), tin(float(r.uniform(1900, 6200)), float(r.uniform(.08, .30))), float(r.uniform(.10, .38))))
    return junto(*P)
def cadena(seg=.35): return junto(*[(i*.03, metalico(1500 + 330*(i % 4), .08, dec=22), .5) for i in range(int(seg/.03))])
def soga(): return pico(mix(rui(.10, 900, 6000, 94)*baja(int(.10*SR), .02), AS.suelta()*.5))
def aullido(sem=96, f=1.0): return pico(habla(2.3, [(0, 210*f), (.18, 390*f), (.62, 370*f), (1, 230*f)], [(0, 'o'), (.2, 'u'), (1, 'u')], amp=((0, 0), (.15, .8), (.6, 1), (1, 0)), aire=.10, vib=.012, vib_hz=5, talla=1.0, sem=sem))
def coro_(ns, seg, v='a'): return junto(*[(0, coro(frec(nota(q)), seg, .8, vocal=v), .6) for q in ns])
def burla(): return junto(*[(.14*i, violin(q, .16, .8, True), .8) for i, q in enumerate(('E5', 'D#5', 'D5'))], (.42, violin('C#5', .5, .8), .9))

# ------------------------------------------------------------------------------ el órgano
def tubo_(f, seg, v=1.0):
    """Un registro lleno: principal, octavas, quinta y mixtura, con el soplido del tubo al hablar."""
    cola = .32; n = int((seg + cola)*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for k, a in ((.5, .55), (1, 1.0), (2, .72), (3, .42), (4, .46), (6, .24), (8, .26), (12, .10), (16, .07)):
        if f*k < 9500: y += a*np.sin(TA*f*k*(1 + .0007*math.sin(k*7.0))*t + k*k*.9)*(1 + .012*np.sin(TA*5.1*t + k))
    s = paso_banda(ruido(n, int(f)), f*1.6, min(9000, f*7))*np.exp(-t/.045)*.6; e = np.minimum(t/.012, 1)*np.where(t < seg, 1.0, np.exp(-(t - seg)/.085)); return (y*.34 + s)*e*v
def organo(L): return junto(*[(a, tubo_(frec(nota(q)), d), v) for a, q, d, v in L])
def tocata():
    """La de siempre: las tres frases, el acorde disminuido que se va armando sobre el pedal y la resolución. Cada tecla suena cuando él la toca."""
    N = NOTAS_T; q1 = ('A5', 'G5', 'A5', 'G5', 'F5', 'E5', 'D5', 'C#5', 'D5'); q2 = ('A4', 'G4', 'A4', 'G4', 'F4', 'E4', 'D4', 'C#4', 'D4'); L = []; bajar = lambda s: s[:-1] + str(int(s[-1]) - 1)
    for i, s in enumerate(q1 + q2): d = (N[i + 1] - N[i]) if i not in (2, 8, 11, 17) else {2: .30, 8: .34, 11: .16, 17: .18}[i]; L += [(N[i], s, d, .62), (N[i], bajar(s), d, .50)]
    for i, s in enumerate(('D2', 'C#3', 'E3', 'G3', 'Bb3', 'C#4', 'E4')): a = N[18 + i]; L += [(a, s, 4.17 - a, .55)]
    L += [(N[-1], s, 1.05, v) for s, v in (('D2', .9), ('D3', .7), ('A3', .55), ('D4', .6), ('F#4', .6), ('A4', .5), ('D5', .55), ('F#5', .45))]; return organo([(a - N[0], s, d, v) for a, s, d, v in L])
def acorde_(ns, seg, v=.6): return organo([(0, q, seg, v) for q in ns])


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    p = lambda x, t, v=.5, pan=0.0, rev=.22: Z.poner(x, t0 + t - ini, v, pan, rev) if t >= ini else None; G = GOLPES.get(clip, [0]*12)
    P16 = lambda t, v=.30: p(cartel(), t, v, -.25)
    if clip == 'Idle_loop':
        p(capa(.5), .5, .16); p(vidrio(2349, .5), 1.0, .14, -.1); p(rui(.30, 1200, 5200, 101)*negra(.3, .1, .1), 1.58, .20); p(glup(), 1.94, .26); p(hm(1.3, .55), 2.30, .46); p(capa(.35, 1), 2.94, .34, .1); p(frase(('A5', 'F5', 'D5', 'E5'), .26, .24, .4), 3.42, .34, -.3); p(hm(1.5, .3, 6), 3.72, .34)
    if clip == 'Luciernaga':
        [p(tobogan(2100 + 200*(q % 2), 2500, .10, .03, 30), .30 + .55*q, .06, .4) for q in range(4)]; p(hm(1.4, .3, 8), .30, .30); p(susto(), .60, .70); p(stacc('D5', 'G#5', 'B5'), .62, .40, -.2); p(capa(.24, 2), 1.02, .40); p(ay(1.35, .80, 12), 1.12, .80); p(rui(.9, 2500, 8000, 102)*negra(.9, .1, .4), 1.30, .20); p(demi(13)[:int(1.0*SR)], 2.02, .54)
        p(fuu(.4, 700, 240), 2.20, .26); p(violin('A6', .16, .8, True), 2.62, .20, -.2); p(AS.estira(.22, 150, 260), 2.66, .16); p(tin(3520, .3), 3.10, .16, .1); P16(3.16); p(hm(1.2, .18, 15), 3.62, .26); p(hm(.8, .34, 16), 4.20, .30); [p(tobogan(2300, 2700, .09, .03, 30), 4.5 + .22*q, .06, -.1 - .15*q) for q in range(4)]; p(capa(.3, 1), 4.50, .26); p(hm(1.1, .30, 17), 5.0, .32)
    if clip == 'Sangre':
        p(rui(.28, 1200, 5200, 103)*negra(.28, .1, .1), .42, .22); p(glup(), .78, .28); p(pop(900, .06), 1.10, .30); p(hm(1.0, .22, 18), 1.24, .26); p(que(19), 1.60, .56); p(stacc('D4', 'G#4', 'D5'), 1.68, .44, -.2); p(conde(.85, [(0, FV*1.6), (.4, FV*2.0), (1, FV*1.1)], [(0, 'a'), (.5, 'e'), (1, 'a')], 20, .3, .2, .06), 1.92, .52); p(fuu(.4, 700, 240), 2.46, .28); p(violin('A6', .16, .8, True), 2.90, .20, -.2)
        p(tobogan(1300, 700, .40, .01, 8), 3.05, .10, -.2); p(patitas(.2), 3.45, .20, -.1); p(pop(1200, .04), 3.56, .26); p(pop(1300, .04), 3.68, .22); P16(3.88, .40); p(desafina(), 3.98, .16, -.2); p(hm(.75, .40, 22), 4.42, .34); p(capa(.3, 1), 4.55, .26); p(hm(1.3, .3, 23), 5.0, .26)
    if clip == 'Capa':
        p(capa(.3, 2), .16, .26); p(capa(.75, 0), .66, .72); p(fuu(.55, 250, 1900), .76, .40); p(destello(), 1.05, .34, .2, .4); p(ras(.18, 1500), 1.52, .50); p(susto(24), 1.60, .52); [p(taconcito(q), a, .50) for q, a in enumerate((1.99, 2.25, 2.49))]; p(junto(*[(.26*q, ay(1.0 + .08*q, .16, 25 + q), .7) for q in range(3)]), 1.92, .36); p(vidrio(2349, .4), 2.10, .12); p(hm(1.4, .5, 28), 2.72, .50); p(violin('D6', .5), 2.72, .20, -.2); P16(2.92); p(tin(2637, .4), 3.0, .16)
    if clip == 'Duerme_loop':
        n, t = T(1.3); p(rui(1.3, 250, 1300, 104)*np.sin(np.pi*t[:int(SR*1.3)]/1.3), .10, .20); p(conde(1.1, [(0, FV*.8), (1, FV*.7)], [(0, 'm'), (1, 'm')], 29, .5, .7, .02), .15, .24); p(tobogan(820, 520, 1.1, .03, 6), 1.45, .13, .1, .3); [p(cuerdas(110, .55, .5)*negra(len(cuerdas(110, .55, .5))/SR, .2, .4)[:len(cuerdas(110, .55, .5))], .5 + 1.2*q, .10, .4) for q in range(2)]; p(rechina(.7, 150), 1.9, .06)
    if clip == 'Caminar_loop':
        for q in range(4): p(pizz(frec(nota(('D5', 'F5', 'E5', 'C#5')[q])), .3, .8), .60*q + .06, .50, -.2); p(taconcito(q), .60*q + .07, .26); p(capa(.34, q % 3), .60*q + .10, .14)
        p(shh(.26), 1.40, .20)
    if clip == 'Correr_loop': [p(taconcito(q), .283*q + .03, .46, (-.12, .12)[q % 2]) for q in range(6)]; [p(vidrio(2349 + 120*(q % 2), .16), .283*q + .10, .10) for q in range(6)]; p(capa(1.7, 1), 0, .36); p(junto(*[(.283*q, conde(.15, [(0, FV*1.5), (1, FV*1.3)], [(0, 'o'), (1, 'o')], 30 + q, .4), .7) for q in range(5)]), .20, .22)
    if clip == 'Volar_loop': [p(aletazo(q), .60*q + .10, .70) for q in range(3)]; p(rui(2.0, 200, 1200, 105)*negra(2.0, .2, .3), 0, .26); p(frase(('D5', 'F5', 'A5', 'D6', 'C#6', 'A5'), .20, .20, .5), .4, .26, -.3)
    if clip == 'Te_vio':
        p(rui(.18, 1200, 5200, 106)*negra(.18, .05, .05), .06, .20); p(pico(mix(rui(.26, 700, 6000, 107)*baja(int(.26*SR), .07), conde(.24, [(0, FV*2.4), (1, FV*1.6)], [(0, 'u'), (1, 'a')], 36, .8)*.8)), .28, .85); p(stacc('D5', 'G#5'), .29, .34, -.2); [p(pop(500 + 120*q, .05), .62 + .06*q, .20) for q in range(4)]; p(junto((0, conde(.14, [(0, FV*1.1), (1, FV*1.0)], [(0, 'e'), (1, 'm')], 37, .4), .7), (.17, conde(.14, [(0, FV*1.2), (1, FV*1.0)], [(0, 'e'), (1, 'm')], 38, .4), .7)), .64, .30)
        p(glup(), 1.0, .40); p(AS.cronch(), 1.12, .40); p(vidrio(2093, .3), 1.42, .18); p(vaina(), 1.60, .72, .1, .3); p(capa(.35, 0), 1.72, .46); p(stacc('D4', 'A4', 'F5', 'D6', d=.6), 1.86, .66, -.1, .4); p(destello(), 1.90, .24, .2, .4); p(conde(.40, [(0, FV*1.6), (.3, FV*1.9), (1, FV*1.4)], [(0, 'a'), (1, 'a')], 39, .2, .2, .02), 1.92, .46)
    if clip == 'Estocada':
        [p(latigo(q), g - .15, .50) for q, g in enumerate(G)]; [p(conde(.15, [(0, FV*(1.6 + .2*q)), (1, FV*(1.3 + .2*q))], [(0, 'a'), (1, 'a')], 40 + q), g - .06, .42) for q, g in enumerate(G[:2])]; [p(acero(q), g, .54) for q, g in enumerate(G)]; [p(golpe(q), g, .72 + .1*q) for q, g in enumerate(G[:2])]; p(conde(.40, [(0, FV*1.7), (.4, FV*2.4), (1, FV*1.5)], [(0, 'a'), (.5, 'a'), (1, 'a')], 43, .15, .2, .04), G[2] - .28, .56); p(golpazo(1.1), G[2], 1.0); p(tin(3150, .8), G[2], .30, 0, .35); p(cae(), G[2] + .05, .14); p(tumbo(), G[2] + .60, .36, .3); p(suspiro(44, .5), 1.96, .36)
    if clip == 'Capotazo':
        p(capa(.25, 1), .12, .40); [p(capa(.17, q % 3), .36 + .156*q, .34) for q in range(4)]; p(junto((0, conde(.13, [(0, FV*1.7), (1, FV*2.0)], [(0, 'e'), (1, 'e')], 45), .8), (.26, conde(.16, [(0, FV*1.8), (1, FV*2.2)], [(0, 'e'), (1, 'e')], 46), 1)), .40, .46); [p(ras(.12, 800), .34 + .27*q, .30, .3) for q in range(2)]; p(pasitos(.60, 14), .86, .52, .2); p(pum(100, 60, .5, 700), .9, .20)
        p(capa(.45, 0), 1.06, .76); p(fuu(.34, 300, 2400), 1.10, .40); p(ole(), 1.12, .80); [p(madera(2100 + 180*(q % 2), .035), 1.12 + .05*q, .30) for q in range(4)]; p(latigo(2), G[1] - .15, .50); p(golpe(2), G[1], .95, -.2); p(acero(1), G[1], .46, -.2); p(ay(1.9, .28, 47)*.8, G[1] + .05, .26, -.4); p(cae(.6, 480, 1300), G[1] + .04, .18, -.4); p(tumbo(1), 2.46, .44, -.5)
        p(taconcito(0), 2.40, .46); p(taconcito(1), 2.52, .46); P16(2.54); p(destello(), 2.56, .36, .2, .4); p(junto(*[(0, metal(frec(nota(q)), .55, .7), .5) for q in ('D5', 'F5', 'A5')]), 2.52, .34, 0, .3); p(hm(1.4, .5, 48), 2.86, .42)
    if clip == 'Taladro':
        p(tobogan(700, 1500, .34, .01, 8), .20, .16); p(aletazo(), .26, .44); p(capa(.4, 1), .34, .36); [p(rechina(.35, 130, 71 + q), .74 + .40*q, .10) for q in range(2)]; p(hm(1.4, .45, 49), .92, .44); p(soga(), 1.40, .50); n, t = T(.75); p(pico(zumba(.75, 17, 400, 3400, 76)*.8 + .5*sen(barrido(.75, 180, 620, 1.2))*negra(.75, .1, .1)), 1.42, .66)
        [p(golpe(q), g, .72) for q, g in enumerate(G)]; [p(ras(.14, 1300), g, .46) for g in G]; p(piedra(1.2), G[0], .66); p(piedra(.9), G[3], .90); p(rui(.5, 300, 2200, 108)*negra(.5, .02, .2), G[0], .40); p(pop(220, .14), G[3] + .06, .60); p(fuu(.4, 300, 1500), 2.24, .30); p(taconcito(), 2.71, .60); p(piedra(1.4), 2.71, .30); P16(2.97); p(hm(.9, .4, 51), 3.10, .36); p(junto(*[(.18*q, cachetada(), .5) for q in range(2)]), 2.9, .10)
    if clip == 'Abrazo':
        p(capa(.45, 0), .06, .60); p(aletazo(), .22, .50); p(triste(1), .34, .30, -.3); p(conde(.42, [(0, FV*1.1), (1, FV*1.7)], [(0, 'o'), (1, 'a')], 52, .3, .3, .03), .28, .46); p(capa(.3, 2), .66, .70); p(pico(paso_bajo(golpe(0), 1800)), G[0], .80); [p(ñam(q), g, .85) for q, g in enumerate(G[1:])]; [p(pico(paso_bajo(golpe(q), 2200)), g, .46) for q, g in enumerate(G[1:])]; p(rui(.25, 300, 1800, 109)*negra(.25, .05, .1), 1.3, .16)
        p(capa(.35, 1), 1.98, .56); p(puaj(), 2.16, .80); p(zumba(.8, 6, 300, 1400, 78), 2.02, .24, .2); p(puaj(43), 2.62, .56); P16(2.74); p(desafina(), 2.82, .14, -.2); p(tumbo(), 3.02, .50, .2); p(shh(.3, 1900), 3.0, .16)
    if clip == 'Ataudazo':
        p(puf(), .24, .50); p(portazo(), .30, .44); p(rabia(.52, 53), .40, .60); p(rechina(.35, 120, 74), .46, .20); p(fuu(.24, 160, 900, .8), .88, .60); p(golpazo(.75), G[0], 1.15, 0, .3); p(rui(.34, 380, 3600, 64)*baja(int(.34*SR), .07), G[0], .75); p(portazo(), G[0], .85); p(cadena(.3), G[0] + .02, .26); p(piedra(.7), G[0], .70); p(junto((0, madera(190, .2), .8), (.14, madera(240, .16), .5)), G[0] + .18, .34)
        p(suspiro(54, .5), 1.44, .30); p(portazo(), 1.80, .26); p(hm(1.1, .5, 55), 1.86, .34); p(tin(2093, .2), 2.22, .26); p(tictac(4), 2.02, .30, -.05); [p(campana(frec(nota('D4')), 1.0, .8), 2.30 + .34*q, .22, .3, .5) for q in range(3)]; P16(2.37); p(taconcito(), 3.42, .46); p(puf(1), 3.52, .50); p(AS.boing(170, 520, .22), 3.64, .44); p(vaina(), 3.62, .30)
    if clip == 'Caja_espadas':
        p(puf(), .22, .50); p(tada(56)[:int(.4*SR)], .24, .40); p(bisagra(), .30, .36); p(portazo(), G[0], .85); p(golpe(0), G[0], .44); p(pico(paso_bajo(ay(1.7, .3, 57), 900)), .86, .22, .2)
        for q, g in enumerate(G[1:4]): p(latigo(q), g - .15, .44); p(acero(q), g, .60); p(pico(mix(madera(420 + 60*q, .12), golpe(q)*.7)), g, .72); p(conde(.15, [(0, FV*(1.5 + .2*q)), (1, FV*(1.4 + .2*q))], [(0, 'u' if q == 0 else 'o'), (1, 'o')], 58 + q), g - .02, .42)
        p(frase(('A5', 'Bb5', 'A5', 'G#5', 'A5'), .12, .12, .2), 2.03, .30, -.3); p(zumba(.62, 3.5, 200, 1100, 79), 2.0, .44); p(rechina(.5, 140, 75), 2.06, .14); p(junto(*[(.03*q, caja(.6), .5 + .03*q) for q in range(16)]), 2.34, .24); p(portazo(), G[4], .50); p(golpe(3), G[4], .80); p(tada(61), G[4], .60); p(junto(*[(0, metal(frec(nota(q)), .8, .7), .5) for q in ('D5', 'F#5', 'A5', 'D6')]), G[4], .44, 0, .35); p(destello(), G[4] + .08, .36, 0, .4); p(revoloteo(.9), G[4], .44); [p(acero(q), 3.32 + .10*q, .26, -.2 + .2*q) for q in range(3)]
        P16(3.22); p(cae(.38, 1500, 500), 3.36, .22, .3); p(golpazo(1.0), 3.74, .62, .3); p(tumbo(), 3.98, .30, .3); p(puf(2), 4.10, .40); p(hm(1.4, .35, 62), 3.86, .34)
    if clip == 'Finge':
        p(demi(63), .12, .66); p(frase(('A5', 'F5', 'E5', 'D5'), .32, .30, .5), .54, .32, -.3); p(fuu(.35, 700, 240), .62, .24); p(violin('A6', .16, .8, True), .92, .20, -.2); [p(tumbo(q), a, .26, .3) for q, a in enumerate((1.02, 1.18, 1.42, 1.72))]; p(tin(2349, .3), 1.72, .16); p(hm(1.2, .16, 64), 1.66, .20)
        p(vaina(), 1.94, .60); p(latigo(1), 2.0, .70); p(conde(.34, [(0, FV*2.2), (.4, FV*2.7), (1, FV*1.9)], [(0, 'a'), (1, 'a')], 65, .2, .35, 0), 2.0, .62); p(golpazo(1.05), G[0], 1.1); p(acero(2), G[0], .60); p(cae(.6, 480, 1300), G[0] + .04, .18, .3); p(tin(3150, .8), 2.24, .30, .1, .4); p(carcajada(), 2.42, .72); P16(2.80); p(tumbo(1), 3.06, .36, .5)
    if clip == 'Rasante':
        p(hm(1.0, .18, 66), .08, .24); p(aletazo(), .34, .70); p(piedra(1.3), .36, .30); p(fuu(.62, 260, 2800, .6), .50, .74); [p(golpe(q), g, .92, (-.2, .2, 0)[q]) for q, g in enumerate(G)]; [p(pum(140, 56, .26, 1800), g, .40) for g in G]; [p(cae(.4, 520 + 80*q, 1200), g + .04, .10, (-.4, .4, .1)[q]) for q, g in enumerate(G)]; [p(tumbo(q), g + .62, .34, (-.5, .5, .1)[q]) for q, g in enumerate(G)]
        [p(aletazo(q), 1.20 + .26*q, .46) for q in range(3)]; p(zumba(.42, 3.2, 300, 1500, 82), 1.72, .40); p(taconcito(), 2.17, .60); p(piedra(1.2), 2.17, .40); p(tada(67)[:int(.45*SR)], 2.24, .42); p(destello(), 2.36, .28); P16(2.42); p(violin('D6', .3), 2.44, .20, -.2)
    if clip == 'Un_tres':
        p(demi(68), .10, .60); p(fuu(.3, 700, 240), .36, .22); P16(1.0, .40); p(desafina(), 1.08, .18, -.2); p(que(69), 1.42, .54); p(stacc('D4', 'G#4', 'B4'), 1.62, .50, -.1); p(conde(.40, [(0, FV*1.8), (.4, FV*2.4), (1, FV*2.1)], [(0, 'e'), (.5, 'e'), (1, 'e')], 70, .15, .3, .02), 1.80, .60); n, t = T(.62); p(junto(*[(.03*q, madera(1500 + 30*q, .02), .4 + .02*q) for q in range(20)]), 2.0, .26); p(rabia(.62, 71), 1.98, .86); p(pum(60, 110, .6, 500), 2.0, .40)
        for q, g in enumerate(G): p(golpazo(.95 - .10*q), g, 1.15, 0, .3); p(aletazo(q), g - .03, .60); p(conde(.24, [(0, FV*(2.2 + .2*q)), (1, FV*(1.9 + .2*q))], [(0, 'a'), (1, 'a')], 72 + q, .2, .7, 0), g - .03, .54)
        p(revoloteo(1.1, 84), G[0], .46); p(pop(700, .07), 3.52, .30, -.2); P16(3.56, .40); p(violin('D6', .4), 3.60, .24, -.2); p(junto((0, hm(1.0, .18, 75), .7), (.22, hm(1.4, .46, 76), 1)), 3.80, .52); p(cae(.5, 520, 1200), G[2] + .05, .12, .4)
    if clip == 'Bandada':
        p(capa(.5, 0), .14, .66); p(fuu(.4, 260, 1800), .18, .36); p(puf(), .46, .50); p(revoloteo(2.3), .48, .72); p(carcajada(77)[:int(.9*SR)], .55, .22, 0, .6)
        [p(ñam(q), g, .60, (.3, -.3)[q % 2]) for q, g in enumerate(G)]; [p(golpe(q), g, .62) for q, g in enumerate(G)]; p(zumba(1.1, 5, 250, 1500, 85), 1.0, .30); p(cae(.44), G[4] + .04, .16); p(tumbo(), G[4] + .6, .40, .3); p(puf(1), 2.62, .56); p(capa(.4, 1), 2.66, .60); p(hm(1.3, .30, 80), 2.98, .40); [p(chirrido_murci(q), 3.06 + .12*q, .16, .5 - .15*q) for q in range(3)]; p(pop(620, .08), 3.42, .50); p(cachetada(), 3.42, .34); p(ay(1.2, .20, 81), 3.45, .40)
    if clip == 'Sombra':
        p(hm(1.0, .26, 82), .12, .30); p(shh(.14, 3000), .34, .20); p(tin(1760, .15), .42, .20); p(sombra_(.85), .40, .80); p(pico(mix(bestia(), sombra_(.7)*.6)), 1.02, .95, .1, .4); p(piedra(.9), 1.10, .46)
        for q, g in enumerate(G): p(garras(q), g - .13, .80, .1); p(golpe(q), g, .85 + .1*q, .15); p(bestia(78 + q)[:int(.4*SR)], g - .10, .40, .1)
        p(golpazo(.95), G[2], .62); [p(ras(.10, 3000), 1.66 + .22*q, .12, -.2) for q in range(4)]; p(fuu(.10, 1200, 3200), 2.30, .14, -.2); p(cae(), G[2] + .05, .14, .3); p(tumbo(1), G[2] + .66, .36, .5); P16(3.42); p(hm(1.35, .4, 83), 3.46, .44); p(sombra_(.5), 3.95, .44); p(rui(.3, 300, 1500, 111)*negra(.3, .05, .15), 4.05, .16)
    if clip == 'Brindis':
        p(vidrio(1976, .9), .54, .46, -.1, .4); p(salud(), .50, .70); p(fuu(.2, 500, 2400), .96, .40); p(liquido(.35), 1.03, .60); p(aletazo(1), 1.14, .50); p(chirrido_murci(0), 1.18, .22); [p(aletazo(q), 1.40 + .21*q, .34, .2) for q in range(4)]; [p(ñam(q + 1), g, .90, .1) for q, g in enumerate(G)]; [p(golpe(q), g, .64) for q, g in enumerate(G)]
        p(liquido(.6, 1.1, 86), 2.12, .46); [p(pop(700 + 90*q, .06), 2.20 + .10*q, .28, .2 - .06*q) for q in range(7)]; p(junto(*[(.09*q, campana(frec(nota(s)), .4, .6), .5) for q, s in enumerate(('D5', 'F5', 'A5', 'D6', 'F6'))]), 2.25, .30); p(rui(.28, 1200, 5200, 112)*negra(.28, .1, .1), 2.96, .26); p(glup(), 3.18, .50); P16(3.12); p(tumbo(), 3.05, .44, .2); p(suspiro(84, .6), 3.34, .48); p(destello(), 3.32, .24)
    if clip == 'Serenata':
        p(patitas(.25), .10, .16, -.2); p(tin(2800, .1), .36, .20, -.2); p(junto(*[(.17*q, madera(1900, .05), .8) for q in range(3)]), .42, .34)
        M = (('D5', .12), ('F5', .12), ('A5', .20), ('G#5', .12), ('A5', .18), ('Bb5', .14), ('A5', .14), ('G5', .20), ('E5', .16), ('C#5', .16), ('E5', .16), ('A4', .20)); a = .84
        for q, d in M: p(violin(q, d*1.05, .95), a, .56, -.25, .35); a += d
        [p(violin(q, .22, 1.0), g - .02, .60, 0, .35) for q, g in zip(('D6', 'C#6', 'D6', 'E6', 'F6'), G)]; [p(golpe(q), g, .66) for q, g in enumerate(G[:5])]; [p(marimba(frec(nota(q)), .25, .8), g, .34) for q, g in zip(('D5', 'C#5', 'D5', 'E5', 'F5'), G)]; p(AS.estira(.4, 220, 420), 1.02, .22, .2); p(stacc('D4', 'A4', 'F5', 'D6', 'A6', d=.75), G[5] - .02, .86, 0, .45); p(golpazo(1.0), G[5], .95); p(zumba(.9, 9, 300, 1900, 87), G[5] + .04, .40, .2)
        p(destello(), 3.10, .24); p(junto(*[(.19*q, cachetada(), .45) for q in range(3)]), 3.14, .16); p(hm(1.3, .4, 85), 3.24, .42); p(tumbo(), G[5] + 1.32, .46, .3)
    if clip == 'Lampara':
        p(tobogan(900, 500, .20, .01, 8), .28, .14); p(rechina(.35, 150, 88), .36, .16); p(hm(1.3, .24, 86), .52, .34); p(latigo(1), .80, .52); p(soga(), .98, .80); p(hm(.85, .34, 87), 1.20, .30); p(violin('C#6', .5, .5), 1.14, .16, -.2); p(cae(.34, 1700, 480), 1.42, .30); p(cadena(.35), 1.44, .40)
        p(golpazo(.75), G[0], 1.15, 0, .34); p(cristales(1.2, 1.3), G[0], .95, .1, .35); p(cadena(.5), G[0] + .03, .50); p(metalico(330, 1.2, dec=3), G[0], .40, 0, .35); [p(pico(mix(golpe(q), cristales(.4, .5, 93 + q)*.8)), g, .62, .2) for q, g in enumerate(G[1:])]; p(junto((0, hm(1.1, .16, 88), .8), (.2, hm(1.5, .4, 89), 1)), 1.98, .46); P16(2.74); [p(tin(3100 + 200*(q % 3), .3), 2.4 + .27*q, .07, .3) for q in range(4)]; p(puf(3), 3.56, .50); p(tada(90)[:int(.4*SR)], 2.30, .20)
    if clip == 'Lagrimas':
        p(demi(91), .06, .78); p(taconcito(), .66, .40); p(frase(('A5', 'F5', 'E5', 'D5'), .34, .32, .6), .84, .36, -.3)
        p(junto(*[(.33*q, conde(.34, [(0, FV*(2.4 - .1*(q % 2))), (.5, FV*2.0), (1, FV*2.3)], [(0, 'u'), (.4, 'a'), (1, 'u')], 92 + q, .3, .15, .06), .9) for q in range(4)]), .92, .60); [p(liquido(.22, 1.5, 120 + q), .95 + .13*q, .18, .2*math.sin(q*2)) for q in range(8)]; p(ola(), 1.55, 1.15, .1, .3); p(piedra(.8), G[0], .60); p(golpe(1), G[0], .80); p(liquido(.8, .8, 130), G[0] + .02, .60); [p(pop(300 + 50*(q % 4), .09), 2.6 + .15*q, .20, .4) for q in range(7)]
        p(pico(mix(conde(.34, [(0, FV*1.2), (1, FV*.9)], [(0, 'm'), (1, 'n')], 97, .6, .9)*.8, rui(.34, 400, 2200, 131)*negra(.34, .04, .1))), 3.08, .60); P16(3.32); p(suspiro(98, .6), 3.50, .40); p(hm(1.0, .3, 99), 4.10, .30)
    if clip == 'Luna_roja':
        p(hm(1.0, .24, 100), .10, .28); p(piedra(.7), .44, .60); p(pico(sombra_(1.6)), .40, .80); p(coro_(('D3', 'A3', 'D4'), 1.7, 'o'), .50, .50, 0, .45); p(coro_(('D3', 'Bb3', 'F4', 'D5'), 2.0, 'a'), 1.55, .56, 0, .45); p(aletazo(), .74, .60); p(revoloteo(2.6, 89), .9, .30); p(aullido(), 1.0, .22, .5, .6); p(tubo_(73.4, 2.6)*.5, .6, .26, 0, .4)
        n, t = T(1.6); p(pico(sen(barrido(1.6, 330, 990, 1.0)*(1 + .01*np.sin(TA*8*t))))*negra(1.6, .2, .2), 1.30, .13, .1, .4); [p(golpe(q), g, .60, .1) for q, g in enumerate(G[:5])]; [p(campana(frec(nota(q)), .6, .8), g, .36, 0, .4) for q, g in zip(('D5', 'E5', 'F5', 'G5', 'A5'), G)]; p(cae(.24, 1500, 300), 3.03, .24); p(golpazo(.72), G[5], 1.2, 0, .36); p(piedra(.6), G[5], .70); p(crash(.6), G[5], .40, 0, .35)
        p(carcajada(101), 3.40, .56, 0, .35); P16(3.82); p(puf(4), 3.98, .34); p(vaina(), 4.40, .24)
    if clip == 'Tocata':
        p(pico(mix(AS.pop(900, .04), madera(2300, .03))), .30, .60); p(piedra(.7), .42, .95); p(rui(.6, 90, 900, 132)*negra(.6, .05, .2), .40, .70); [p(tubo_(frec(nota(q)), .12)*.6, .55 + .05*i, .16, -.3) for i, q in enumerate(('D3', 'A3', 'D4', 'A4'))]; p(junto(*[(.06*q, madera(1500 + 100*q, .04), .7) for q in range(4)]), .94, .24)
        p(tocata(), NOTAS_T[0], 1.55, 0, .55)
        for q, g in enumerate(G[:7]): p(piedra(1.1), g, .50, .2); p(golpe(q), g, .62, .2); p(fuu(.3, 500, 3600), g, .30, .2)
        p(golpazo(.7), G[7], 1.15, 0, .3); p(piedra(.6), G[7], .80); p(fuu(1.0, 300, 3200), G[7], .44, .1); p(cae(1.1, 420, 1500), G[7] + .1, .14, .2); P16(5.44); p(piedra(.8), 5.55, .60); p(rui(.5, 90, 900, 133)*negra(.5, .05, .2), 5.45, .50); p(tumbo(), 5.56, .50, .4); p(junto((0, hm(1.1, .20, 102), .8), (.24, hm(1.5, .55, 103), 1)), 5.72, .56); p(vaina(), 6.14, .24)
    if clip == 'Golpe_fuerte':
        p(golpazo(1.1), 0, .90); p(ay(1.3, .60, 104), .04, .78); p(capa(.5, 0), .12, .56); p(violin('A6', .16, .8, True), .98, .20, -.2); p(demi(105)[:int(.8*SR)], .58, .40); P16(1.24, .40); p(desafina(), 1.32, .16, -.2); p(que(106), 1.66, .40); p(vaina(), 1.92, .34)
    if clip == 'Celebra':
        p(capa(.4, 1), .16, .46); p(hm(1.3, .6, 107), .34, .40); p(capa(.4, 0), 1.34, .56); p(junto(*[(0, metal(frec(nota(q)), .8, .7), .5) for q in ('D5', 'F#5', 'A5', 'D6')]), 1.58, .46, 0, .35); p(tada(108), 1.62, .60); p(destello(), 1.64, .30, .2, .4); p(hm(1.5, .3, 109), 2.40, .30); P16(2.54, .46); p(violin('D6', .3), 2.58, .22, -.2); p(que(110), 2.76, .50); p(stacc('D4', 'G#4', 'B4'), 3.05, .46, -.1)
        p(rabia(.95, 111), 3.06, .74); [p(taconcito(q), 3.17 + q/6.8, .56, (-.1, .1)[q % 2]) for q in range(6)]; p(patitas(.2), 3.4, .10, -.3); p(suspiro(112, .5), 4.14, .36)
    if clip == 'Muerte':
        p(golpe(0), 0, .85); p(golpazo(1.1), 0, .60); p(conde(.30, [(0, FV*1.7), (1, FV*1.3)], [(0, 'a'), (1, 'a')], 113, .3, .2, 0), .04, .54); p(hm(.9, .4, 114), .60, .34); p(acero(0), 1.18, .50, .3); p(acero(2), 1.36, .24, .3); p(conde(.75, [(0, FV*1.6), (.3, FV*1.9), (.7, FV*1.6), (1, FV*1.1)], [(0, 'a'), (.6, 'a'), (1, 'i')], 115, .4, .05, .05, ((0, 0), (.2, .8), (.6, .7), (1, 0))), 1.26, .52)
        p(tumbo(), 2.28, .46); p(piedra(1.3), 2.95, .56); p(capa(.4, 1), 2.55, .46); p(tumbo(1), 2.98, .44); p(vidrio(1568, .7), 3.36, .22, -.1, .4); p(tobogan(1100, 650, .55, .008, 7), 3.40, .08, .1); p(patitas(.2), 3.95, .16, .1); p(cartel(), 4.08, .34, .1); p(patitas(.2), 4.88, .14, .1); p(pop(900, .04), 5.15, .26); p(pop(860, .04), 5.50, .24); p(violin('D5', .25, .5), 5.62, .10, .1); p(patitas(.2), 5.72, .14, .1)
        a = 6.10          # le toca su vals, despacito
        for q, d in (('A4', .20), ('D5', .20), ('F5', .24), ('E5', .30), ('D5', .12), ('C#5', .26), ('D5', .55)): p(violin(q, d*1.1, .6), a, .52, .1, .55); a += d*.98
        p(ras(.35, 700), 7.45, .20, .1); p(hm(1.4, .2, 116)*.6, 7.60, .0001); p(cartel(), 8.05, .44, .1); p(junto(*[(.11*i, campana(frec(nota(q)), 1.6, .7), .6) for i, q in enumerate(('D5', 'F#5', 'A5', 'D6'))]), 8.14, .50, 0, .5); p(violin('F#5', 1.6, .6), 8.20, .28, .1, .5); p(violin('A5', 1.6, .6), 8.30, .24, .1, .5); p(conde(.20, [(0, FV*1.2), (1, FV*1.6)], [(0, 'm'), (1, 'm')], 117), 8.66, .32); p(hm(1.25, .60, 118), 9.02, .46); p(suspiro(119, 1.0), 9.46, .40, 0, .4); p(aullido(97, .9), 9.1, .12, .5, .7)


# ------------------------------------------------------------------------------ la noche y la música: un vals propio en re menor
def noche(seg, sem=140):
    n = int(seg*SR); t = np.arange(n)/SR; r = np.random.default_rng(sem); y = .7*pico(paso_banda(ruido(n, sem), 140, 760))*(.35 + .65*(.5 + .5*np.sin(TA*t/7.3 + .6))*(.6 + .4*np.sin(TA*t/2.9))) + .12*pico(paso_banda(ruido(n, sem + 1), 900, 2600))*(.5 + .5*np.sin(TA*t/5.1))**2
    for k in range(int(seg*3)): q = rui(.02, 1500, 7000, 200 + k)*baja(int(.02*SR), .004)*r.uniform(.05, .22); i = int(r.uniform(0, seg - .1)*SR); y[i:i + len(q)] += q          # las brasas
    return pico(y)
MEL = [[('A4', 0, 1), ('D5', 1, 1), ('F5', 2, 1)], [('E5', 0, 1.5), ('D5', 1.5, .5), ('C#5', 2, 1)], [('D5', 0, 1), ('F5', 1, 1), ('A5', 2, 1)], [('G5', 0, 2), ('E5', 2, 1)], [('Bb5', 0, 1.5), ('A5', 1.5, .5), ('G5', 2, 1)], [('A5', 0, 1.5), ('G5', 1.5, .5), ('F5', 2, 1)], [('E5', 0, 1), ('C#5', 1, 1), ('E5', 2, 1)], [('D5', 0, 2.6)],
       [('F5', 0, 1), ('A5', 1, 1), ('C6', 2, 1)], [('Bb5', 0, 1.5), ('A5', 1.5, .5), ('G5', 2, 1)], [('E5', 0, 1), ('G5', 1, 1), ('Bb5', 2, 1)], [('A5', 0, 2), ('F5', 2, 1)], [('D5', 0, .5), ('E5', .5, .5), ('F5', 1, .5), ('G5', 1.5, .5), ('A5', 2, 1)], [('G#5', 0, 1.5), ('A5', 1.5, .5), ('F5', 2, 1)], [('E5', 0, .5), ('F5', .5, .5), ('E5', 1, 1), ('C#5', 2, 1)], [('D5', 0, 2.6)]]
ACO = ['Dm', 'A7', 'Dm', 'A7', 'Gm', 'Dm', 'A7', 'Dm', 'F', 'Gm', 'A7', 'Dm', 'Dm', 'A7', 'A7', 'Dm']
def vals(M, t0, t1, tipo, vol, desde=0):
    """tipo: calma (clavecín y violín, despacio), paseo (en puntas de pie) o pelea (a galope, con timbales)."""
    P = {'calma': .40, 'paseo': .30, 'pelea': .215}[tipo]; k = desde
    while t0 + 3*(k - desde)*P < t1 - .1:
        b = t0 + 3*(k - desde)*P; c = k % 16; ch = ACO[c]; v4 = voces(ch, 57, 3); r_ = raiz(ch, 36)
        q = lambda x, a, v, pan=0.0, rev=.25: M.poner(x, b + a*P, v*vol, pan, rev) if b + a*P < t1 - .05 else None
        corta = lambda d, a: max(.08, min(d*P, t1 - b - a*P + .05))
        q(pizz(frec(r_), .8, .9), 0, .55); [q((pizz if tipo != 'pelea' else (lambda f, d, v: cuerdas(f, .11, v, corto=True)))(frec(m), .3, .8), a, .20, .3) for m in v4 for a in (1, 2)]
        if tipo == 'pelea':
            q(timpani(frec(r_ + (12 if r_ < 40 else 0)), .8), 0, .42); [q(caja(.5), a, .13, .2) for a in (1, 2)]; [q(cuerdas(frec(voces(ch, 45, 3)[i % 3]), .10, .8, corto=True), i*.5, .26, -.35) for i in range(6)]; c % 4 == 3 and [q(timpani(frec(r_ + 12), .7), a, .30) for a in (1, 1.5, 2, 2.5)]
            [q(acordeon(frec(m), 2.6*P, .5), 0, .08, .4) for m in v4]
        for s, a, d in MEL[c]:
            f = frec(nota(s)); x = corta(d, a)
            if tipo == 'calma': q(punteo(f, x, .7), a, .26, .2); q(cuerdas(f, x, .7), a, .30, -.3, .35) if c >= 8 else q(clarinete(f/2, x, .6), a, .26, -.25, .3)
            if tipo == 'paseo': q(pizz(f, .3, .8), a, .40, -.2); q(marimba(f, .3, .6), a, .18, .2)
            if tipo == 'pelea': q(cuerdas(f, x, .9, corto=d < .8), a, .46, -.25, .3); q(metal(f/2, x, .7), a, .24, .25, .3); c >= 8 and q(cuerdas(f*2, x, .6, corto=True), a, .16, .4, .3)
        k += 1

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(noche(total + .3), 0, .13, 0, .2); [S.poner(aullido(98 + k, f), a, .10, pan, .7) for k, (a, f, pan) in enumerate(((s('Duerme_loop', .4), .92, .6), (s('Lampara', .2), 1.05, -.6)))]
    for a, b, tipo, v, k in ((0, s('Luciernaga', .58), 'calma', .74, 0), (s('Luciernaga', 3.2), s('Sangre', 1.6), 'calma', .56, 8), (s('Sangre', 3.9), s('Capa', 1.5), 'calma', .60, 0), (s('Capa', 2.7), s('Duerme_loop', 3.0), 'calma', .48, 4), (s('Caminar_loop'), s('Correr_loop'), 'paseo', .60, 0), (s('Correr_loop'), s('Te_vio', .28), 'pelea', .40, 0),
                             (s('Estocada'), s('Un_tres', .2), 'pelea', .52, 0), (s('Un_tres', 3.6), s('Lagrimas', .1), 'pelea', .50, 0), (s('Lagrimas', 1.6), s('Luna_roja', .4), 'pelea', .44, 8), (s('Celebra', .2), s('Celebra', 2.5), 'calma', .66, 0), (s('Celebra', 3.1), s('Celebra', 4.5), 'pelea', .44, 8)): vals(M, a, b, tipo, v, k)
    for i, (a, L) in enumerate(((.4, ('D3', 'F3', 'A3')), (1.9, ('Bb2', 'D3', 'G3')), (3.2, ('A2', 'E3', 'C#4')))): [M.poner(cuerdas(frec(nota(q)), 1.6, .5), s('Muerte', a), .20, (-.2, 0, .2)[j], .4) for j, q in enumerate(L)]
    ir = respuesta_sala(1.9, .42, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.5); x = sfx*.95 + mus*du*.82; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    w = int(.4*SR); r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2)          # lo que quedó bajito sube hasta 7 dB
    x = x*np.minimum(1, (total - t)/.8).clip(0, 1); return dominar(paso_alto(x, 32), -16.9, .88)

def junta(salida, crf='27'):
    import murcielago_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/murcielago_*.ogg y su volumen en indice.json
class Corrido:
    """Una mezcla que adelanta o atrasa lo que le ponen: `va` lleva del segundo de la animación al del juego (None = eso no suena)."""
    def __init__(s, Z, va): s.Z, s.va = Z, va
    def poner(s, x, t, v=1.0, pan=0.0, rev=.2): t = s.va(t); t is not None and s.Z.poner(x, t, v, pan*.6, rev*.55)

CONTACTO = .33          # a cuántos segundos del aviso llega su golpe normal (0,60 x 0,55): igual que contacto_voz en murcielago_dramatico.gd
def _golpes_de_siempre(Z, n):
    p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO; uh = lambda k: conde(.15, [(0, FV*(1.5 + .2*k)), (1, FV*(1.3 + .2*k))], [(0, 'a' if k % 2 else 'e'), (1, 'a')], 150 + k)
    if n == 'murcielago_tajo': p(capa(.22, 1), .04, .26); p(latigo(0), c - .15, .54); p(acero(0), c, .50); p(golpe(0), c, .90); p(uh(0), c - .05, .34)
    if n == 'murcielago_reves': p(capa(.26, 2), .02, .34); p(latigo(2), c - .15, .54); p(acero(2), c, .50); p(golpe(1), c, .90); p(uh(1), c - .05, .34)
    if n == 'murcielago_puntazo': p(taconcito(), c - .06, .34); p(latigo(1), c - .15, .48); p(acero(3), c, .56); p(golpe(2), c, .84); p(uh(2), c - .06, .38)
    if n == 'murcielago_capazo': p(capa(.34, 0), .02, .70); p(fuu(.24, 260, 1800), .08, .30); p(cachetada(), c, .90); p(golpe(3), c, .60); p(hm(1.2, .16, 153), c + .10, .22)
def _burla(Z):
    p = lambda x, t, v=.5, rev=.2: Z.poner(x, t, v, 0, rev); p(capa(.30, 1), .06, .46); p(hm(1.4, .22, 154), .40, .30); p(capa(.40, 0), .92, .66); p(stacc('D4', 'A4', 'F5'), 1.10, .40, .35); p(carcajada(155), 1.12, .84); p(burla(), 1.50, .26); p(capa(.3, 2), 2.10, .30)
R_MUERTE = 1.2
def _al_juego(clip):
    from murcielago_juego import al_juego
    return lambda t: al_juego(clip, t)
def _muerte(t):
    q = _al_juego('Muerte')(t)/R_MUERTE; return q if q < 6.0 else None
# nombre -> (clip, segundos, cómo se corre, a cuánto tiene que sonar en LUFS). Los golpes grandes, como los del búho y el oso; las gracias, bajito
JUEGO = {**{'murcielago_' + n: (c, d, None, v) for n, c, d, v in (('estocadas', 'Estocada', 2.4, -22), ('ole', 'Capotazo', 3.3, -22), ('taladro', 'Taladro', 3.4, -21.5), ('ataudazo', 'Ataudazo', 3.9, -21), ('finge', 'Finge', 3.3, -21.5), ('rasante', 'Rasante', 2.8, -21.5),
           ('bandada', 'Bandada', 3.7, -22), ('sombra', 'Sombra', 4.0, -21.5), ('brindis', 'Brindis', 3.9, -22.5), ('serenata', 'Serenata', 3.5, -22), ('lampara', 'Lampara', 3.2, -21), ('lagrimas', 'Lagrimas', 3.8, -21.5), ('tocata', 'Tocata', 6.2, -20.5), ('rabieta', 'Un_tres', 4.3, -20.5),
           ('celebra', 'Celebra', 4.5, -25), ('te_vio', 'Te_vio', 2.5, -23), ('luciernaga', 'Luciernaga', 5.5, -32), ('sangre', 'Sangre', 5.3, -32), ('capa', 'Capa', 3.6, -32), ('siesta', 'Duerme_loop', 4.4, -36))},
         'murcielago_abrazo': ('Abrazo', 3.0, 'Abrazo', -22), 'murcielago_caja': ('Caja_espadas', 3.3, 'Caja_espadas', -21.5), 'murcielago_luna': ('Luna_roja', 3.6, 'Luna_roja', -20.5), 'murcielago_muere': ('Muerte', 6.4, _muerte, -23), 'murcielago_burla': (_burla, 2.6, None, -25),
         'murcielago_tajo': (None, .85, None, -23.5), 'murcielago_reves': (None, .85, None, -23.5), 'murcielago_puntazo': (None, .85, None, -23.5), 'murcielago_capazo': (None, .90, None, -23.5),
         'murcielago_herido_1': (lambda Z: Z.poner(ay(1.0, .42, 160), 0, .8), .50, None, -25.5), 'murcielago_herido_2': (lambda Z: Z.poner(ay(1.18, .30, 161), 0, .8), .42, None, -25.5), 'murcielago_herido_3': (lambda Z: Z.poner(que(162), 0, .8), .42, None, -26),
         'murcielago_paso': (lambda Z: (Z.poner(taconcito(0), 0, .8), Z.poner(capa(.20, 1), .02, .30)), .28, None, -36), 'murcielago_aletazo': (lambda Z: (Z.poner(aletazo(0), 0, .9), Z.poner(aletazo(1), .30, .55)), .62, None, -33)}

def _lufs(ruta):
    import re
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s*(-?[\d.]+) LUFS', o)[-1])

def para_el_juego(solo=()):
    import json
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); ir = respuesta_sala(1.0, .42, 9); vol = {}
    for n, (clip, seg, va, meta) in JUEGO.items():
        if solo and n not in solo: continue
        Z = Mezcla(seg + .5, False); W = Corrido(Z, _al_juego(va) if isinstance(va, str) else va or (lambda t: t))
        if callable(clip): clip(W)
        elif clip: efectos(W, clip, 0.0, seg)
        else: _golpes_de_siempre(W, n)
        x = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.8).mean(0); x = paso_alto(x, 38)[:int(seg*SR)]; f = min(int(.12*SR), len(x)//3); x[-f:] *= np.linspace(1, 0, f)**1.5
        if meta > -30: r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)          # lo bajito sube un poco: en el teléfono no se oiría
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(base, n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{n:24s} {len(x)/SR:5.2f} s  {l:6.1f} LUFS  {vol[n]:6.1f} dB')
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(sys.argv[2:])
    elif sys.argv[1:2] == ['pista']: import murcielago_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
