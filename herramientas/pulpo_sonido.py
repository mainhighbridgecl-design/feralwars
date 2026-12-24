"""Sonido del video del Pulpo vanidoso: su voz de divo (canta, suspira, se ríe en arpegio), la tijera y la vocecita del camarón, el pez que
rocía, las ventosas al caminar, el abanico de varillas, el vidrio del espejo y las perlas.

De fondo, un teatro sobre el mar: olas bajo las tablas y madera que cruje. La música es un minué de clavecín cuando se admira y un tango
con castañuelas cuando pelea; los dos salen del mismo tema.

Uso: python3 herramientas/pulpo_sonido.py pista salida.wav
     python3 herramientas/pulpo_sonido.py efecto salida.wav nombre [args]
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
from pulpo_ataques import GOLPES
TA = 2*math.pi
def junto(*P):
    """[(segundo, sonido, volumen)] en una sola pista."""
    y = np.zeros(int((max(a + len(x)/SR for a, x, v in P) + .01)*SR))
    for a, x, v in P: i = int(a*SR); y[i:i + len(x)] += x*v
    return pico(y)
def negra(seg, a=.02, b=.05): n, t = T(seg); return np.minimum(t/a, 1)*np.minimum((seg - t)/b, 1).clip(0, 1)
def baja(n, c): return np.exp(-np.arange(n)/SR/c)
def rui(seg, f1, f2, sem=1): return paso_banda(ruido(int(seg*SR), sem), f1, f2)

# ------------------------------------------------------------------------------ la voz: un divo de ópera
FV = 185.0          # fa sostenido 3
def divo(seg, tono, vocal, sem=1, aire=.10, ronco=.10, vib=.015, amp=((0, 0), (.07, 1), (.75, .9), (1, 0)), talla=.95):
    x = pico(habla(seg, tono, vocal, amp=amp, aire=aire, ronco=ronco, talla=talla, sem=sem, vib=vib, vib_hz=5.6)); b = pico(habla(seg, [(u, f*1.008) for u, f in tono], vocal, amp=amp, aire=aire*1.6, ronco=ronco, talla=talla*1.04, sem=sem + 40, vib=vib*1.2, vib_hz=5.2)); n = min(len(x), len(b)); return pico(x[:n] + .45*b[:n])
def canta(seg, n, vocal='a', sem=2, desde=None, fin=None):
    """Una nota de ópera: entra desde abajo, el vibrato se abre, y si quiere termina cayendo."""
    f = frec(nota(n)); return divo(seg, [(0, (desde or .89)*f), (.10, f), (.86, f), (1, f*(fin or .97))], [(0, vocal), (1, vocal)], sem, .05, .04, .034, ((0, 0), (.12, .85), (.6, 1), (.9, .8), (1, 0)), 1.0)
def mm(sube=1.25, seg=.42, sem=3): return divo(seg, [(0, FV), (.35, FV*sube), (1, FV*(.92 + .3*(sube - 1)))], [(0, 'm'), (1, 'm')], sem)
def mmhm(sem=4): return junto((0, mm(1.0, .20, sem), .8), (.22, mm(1.35, .34, sem + 1), 1))
def susto(sem=6):
    """¡Haaa!: aire para adentro."""
    n, t = T(.42); x = rui(.42, 900, 4200, sem)*np.interp(t/.42, [0, .7, 1], [.1, 1, 0]); return pico(mix(pico(x)*.8, divo(.42, [(0, FV*1.6), (1, FV*2.5)], [(0, 'a'), (1, 'a')], sem, .8, .05, 0, ((0, 0), (.7, .8), (1, 0)))*.7))
def ay(f=1.0, seg=.36, sem=8): return divo(seg, [(0, FV*2.3*f), (.22, FV*2.6*f), (1, FV*1.4*f)], [(0, 'a'), (.45, 'a'), (1, 'i')], sem, .12, .25, .02)
def nono(sem=10): return junto(*[(.21*i, divo(.17, [(0, FV*(1.6 - .16*i)), (1, FV*(1.35 - .16*i))], [(0, 'n'), (.3, 'o'), (1, 'o')], sem + i), 1 - .1*i) for i in range(3)])
def risa(sem=14, f=1.0):
    """Se ríe en arpegio y remata arriba."""
    N = [('D4', .16), ('F#4', .16), ('A4', .16), ('D5', .50)]; y = []; a = 0
    for i, (q, d) in enumerate(N): g = frec(nota(q))*f; y.append((a, divo(d, [(0, g*1.05), (1, g*.92)], [(0, 'o'), (1, 'o' if i < 3 else 'a')], sem + i, .22, .06, .03 if i == 3 else 0, ((0, 0), (.12, 1), (.6, .7), (1, 0)), 1.0), .8 + .06*i)); a += d*.92 + .02
    return junto(*y)
def suspiro(sem=19): return divo(.70, [(0, FV*1.9), (.3, FV*1.7), (1, FV*.95)], [(0, 'a'), (.6, 'a'), (1, 'm')], sem, .45, .05, .01, ((0, 0), (.15, 1), (.5, .6), (1, 0)))
def rabia(seg=.55, sem=21): return divo(seg, [(0, FV*.8), (.8, FV*1.9), (1, FV*2.1)], [(0, 'm'), (.4, 'e'), (1, 'a')], sem, .15, .8, .03, ((0, .1), (.8, 1), (1, .2)))
def muac(k=1.0):
    n, t = T(.12); x = rui(.12, 1400*k, 6200, 23)*np.exp(-np.abs(t - .055)/.012) + .8*sen(barrido(.12, 620*k, 1900*k, 1.4))*np.exp(-np.abs(t - .05)/.020); return pico(mix(pico(x), np.concatenate([np.zeros(int(.055*SR)), pop(820*k, .07)*.7])))
def tu(k=0): f = FV*(1.7, 1.9, 2.15)[k]; return junto((0, rui(.03, 2500, 7000, 24)*baja(int(.03*SR), .008), .35), (.012, divo(.34, [(0, f*1.12), (.4, f), (1, f*.86)], [(0, 'u'), (1, 'u')], 25 + k, .12, .05, .02), 1))
def chis():
    """¡A-CHÍS!"""
    n, t = T(.36); x = rui(.36, 1800, 9000, 30)*np.interp(t, [0, .015, .09, .36], [0, 1, .5, 0]); return pico(mix(pico(x)*.9, divo(.30, [(0, FV*3.0), (.2, FV*2.6), (1, FV*1.2)], [(0, 'i'), (.6, 'i'), (1, 'u')], 31, .5, .5, 0), pum(150, 60, .25, 1500)*.6))
def aah(k): return divo((.34, .50)[k], [(0, FV*(1.2 + .3*k)), (1, FV*(1.9 + .6*k))], [(0, 'a'), (1, 'a')], 33 + k, .7, .05, 0, ((0, 0), (.75, .9), (1, .1)))

# ------------------------------------------------------------------------------ la compañía
def cam(seg=.14, f=820, v='i', sem=40, sube=1.2): return pico(habla(seg, [(0, f), (.4, f*sube), (1, f*.95)], [(0, v), (1, v)], ronco=.1, talla=1.55, sem=sem, amp=((0, 0), (.12, 1), (.7, .8), (1, 0))))
def tris(k=0):          # la tijera del camarón
    n, t = T(.07); a = rui(.07, 3000, 11000, 42 + k)*np.exp(-t/.012); return pico(mix(pico(a), tin(4300 + 260*(k % 3), .06)*.5, np.concatenate([np.zeros(int(.026*SR)), madera(3100, .03)*.6])))
def psst(seg=.24, sem=44):          # el pez: chillidito y rocío
    n, t = T(seg); return pico(mix(rui(seg, 3200, 12000, sem)*np.interp(t/seg, [0, .08, .5, 1], [0, 1, .5, 0]), sen(barrido(.09, 900, 1500, .7))*negra(.09, .01, .03)*.35))
def pomf(k=1.0): return pico(mix(pum(150*k, 70, .16, 900), rui(.18, 200, 1600, 46)*baja(int(.18*SR), .035)*1.2))          # la peluca al caer
def varillas(n_=12, seg=.16, cierra=False):
    """El abanico: trrrrac."""
    u = np.linspace(0, 1, n_)**(1.4 if cierra else .75); return junto(*[(float(a)*seg, madera((1500 + 90*i) if not cierra else (2500 - 90*i), .03), .55 + .4*(i == n_ - 1)) for i, a in enumerate(u)], (seg*.9, fuu(.14, 500, 2600), .5))
def aire_ab(k=0): return fuu(.30, 260 + 40*(k % 2), 1100)
def ventosa(k=0, f=1.0): return pico(mix(pop((330 + 45*(k % 3))*f, .06), np.concatenate([np.zeros(int(.03*SR)), pop((620 + 60*(k % 2))*f, .04)*.7]), golpe_seco(170, 90, .07, .3, 1500)*.35))
def perla(k=0): return pico(mix(tin(2600 + 210*(k % 5), .10)*.7, madera(1900 + 120*(k % 4), .04)))
def vidrio(f=1760, seg=.9): return pico(mix(tin(f, seg), tin(f*1.5, seg*.6)*.4))
def destello(): return brillitos(('A6', 'D7', 'F#7'))
def quiebra(seg=1.0, k=1.0, sem=50):
    """Vidrio que revienta: golpe, chispazo de agudos y pedacitos que tintinean."""
    r = np.random.default_rng(sem); n, t = T(.20); a = pico(paso_alto(ruido(n, sem), 2200)*np.exp(-t/.030)); P = [(0, a, 1.0), (0, pum(170, 70, .16, 2600), .5)]
    for i in range(int(22*k)): P.append((float(r.uniform(0, seg*.75)**1.2), tin(float(r.uniform(1900, 6200)), float(r.uniform(.08, .30))), float(r.uniform(.10, .38))))
    return junto(*P)
def triza(): return junto((0, quiebra(.35, .4, 51), .7), (.0, madera(2900, .05), .8), (.09, madera(3500, .04), .45), (.15, madera(3100, .04), .35))
def latigo(k=0): return pico(mix(fuu(.20, 500, 3200, .8), np.concatenate([np.zeros(int(.15*SR)), rui(.05, 1500, 8000, 52 + k)*baja(int(.05*SR), .010)*1.4])))
def salpica(f=1.0, sem=60, seg=.45):
    n, t = T(seg); x = paso_banda(ruido(n, sem), 260*f, 2600*f)*np.exp(-t/.06) + .6*sen(barrido(seg, 420*f, 110*f, .5))*np.exp(-t/.05); r = np.random.default_rng(sem); y = pico(x)
    for k in range(5): q = pop(float(r.uniform(320, 760)*f), .05)*r.uniform(.15, .35); i = int(r.uniform(.05, seg - .08)*SR); y[i:i + len(q)] += q[:max(0, n - i)]
    return pico(y)
def tumbo(k=0): return pico(mix(madera(300 + 40*(k % 3), .16), golpe_seco(190, 80, .16, .5, 2200)*.8, ras(.10, 900)*.4))          # el muñeco contra las tablas
def tablas(k=1.0): return pico(mix(pum(120*k, 46, .45, 1700), madera(240, .20)*.8, madera(410, .12)*.5, rui(.22, 300, 2400, 62)*baja(int(.22*SR), .045)*1.2))
def golpe(k=0): return pico(mix(cachetada(), madera(620 + 45*(k % 4), .08)*.55, pum(165 - 6*(k % 4), 70, .20, 2000)*.8))
def golpazo(k=1.0): return pico(mix(cachetada()*1.0, tablas(k), rui(.30, 350, 3600, 63)*baja(int(.30*SR), .055)*1.3, pum(95*k, 36, .6, 1300)*.8))
def canon(k=0): return pico(mix(pum(230 - 20*(k % 3), 70, .24, 2600), rui(.16, 500, 4200, 64 + k)*baja(int(.16*SR), .030)*1.3, tin(1900, .05)*.15))
def zumba(seg, hz=8.0, f1=300, f2=1900, sem=66):          # algo que da vueltas en el aire
    n, t = T(seg); return pico(rui(seg, f1, f2, sem)[:n]*(.15 + .85*np.abs(np.sin(np.pi*hz*t))**2.2)*np.interp(t/seg, [0, .08, .9, 1], [0, 1, 1, 0]))
def cae(seg=.5, f0=1500, f1=420): return tobogan(f0, f1, seg, .012, 9, 1.0)
def tanan(notas=('D5', 'F#5', 'A5', 'D6'), seg=1.1): return junto(*[(.0, metal(frec(nota(q)), seg, .7), .5) for q in notas], (0, timpani(73.4, .8), .6))
def arpa(notas, cada=.045, seg=.9): return junto(*[(i*cada, punteo(frec(nota(q)), seg, .7), .6) for i, q in enumerate(notas)])
def tinta(seg=1.3):
    """La firma que revienta: tentáculos de tinta que salen del piso."""
    n, t = T(seg); x = paso_banda(ruido(n, 68), 90, 900)*np.interp(t/seg, [0, .06, .5, 1], [0, 1, .5, 0]) + .9*sen(barrido(seg, 58, 130, .6))*np.interp(t/seg, [0, .06, .5, 1], [0, 1, .4, 0]); return junto((0, pico(x), .8), (0, golpazo(.95), .9), (.02, salpica(.8, 69, .6), .9), *[(.10 + .06*i, salpica(1.0 + .1*i, 70 + i, .30), .34) for i in range(5)])
def hipno(seg):
    """Un serrucho que canta: sube y baja, y arriba campanitas que dan vueltas."""
    n, t = T(seg); f = 392*2**((3.2*np.sin(TA*.8*t) + .35*np.sin(TA*6*t))/12); y = pico(sen(f)*.8 + .3*sen(f*2) + .22*sen(f*.5))*negra(seg, .25, .35); r = junto(*[(i*.14, campana(frec(nota(('A5', 'C#6', 'E6', 'G6', 'Bb6')[i % 5])), .5, .4), .35) for i in range(int(seg/.14))])[:n]; y[:len(r)] += r*.45; return pico(y)
def platea(seg, hz=26, sem=74, gritos=True):
    """La platea que solo él oye: aplausos y un par de ¡bravo!"""
    r = np.random.default_rng(sem); n = int(seg*SR); y = np.zeros(n)
    for k in range(int(seg*hz)): q = rui(.05, float(r.uniform(800, 1500)), float(r.uniform(2600, 5200)), int(r.integers(9999)))*baja(int(.05*SR), .009); i = int(r.uniform(0, max(.05, seg - .06))*SR); y[i:i + len(q)] += pico(q)[:n - i]*r.uniform(.25, 1)
    y = pico(y)*np.interp(np.arange(n)/n, [0, .12, .75, 1], [0, 1, .9, 0])
    if gritos:
        for a, f in ((.18, 1.25), (.52, .9)): q = pico(habla(.42, [(0, 170*f), (.3, 230*f), (1, 150*f)], [(0, 'a'), (.5, 'a'), (1, 'o')], ronco=.3, talla=.95, sem=int(80*f), aire=.25)); i = int(a*n); m = min(len(q), n - i); y[i:i + m] += q[:m]*.35
    return pico(y)
def pasitos(seg, hz=9.0): return junto(*[(i/hz, madera(1900 + 260*(i % 2), .025), .8) for i in range(int(seg*hz))])
def abucheo(): return pico(habla(.55, [(0, 210), (1, 120)], [(0, 'u'), (1, 'u')], ronco=.2, sem=88, aire=.2))
def muelle(seg, sem=90):
    """El mar bajo las tablas: olas lentas, agua que lame los palos y madera que cruje."""
    n = int(seg*SR); t = np.arange(n)/SR; r = np.random.default_rng(sem); y = .5*pico(paso_banda(ruido(n, sem), 120, 900))*(.25 + .75*(.5 + .5*np.sin(TA*t/5.6))**2) + .16*pico(paso_banda(ruido(n, sem + 1), 1500, 5000))*(.5 + .5*np.sin(TA*t/5.6 - .8))**3
    for k in range(int(seg/2.4)): q = pop(float(r.uniform(260, 620)), .09)*r.uniform(.05, .14); i = int(r.uniform(0, seg - .5)*SR); y[i:i + len(q)] += q
    for k in range(int(seg/5)): m, u = T(.5); q = pico(sen(barrido(.5, float(r.uniform(150, 210)), float(r.uniform(210, 290)), 1.0) + 6*np.sin(TA*23*u))*negra(.5, .1, .2))*r.uniform(.03, .07); i = int(r.uniform(0, seg - .8)*SR); y[i:i + len(q)] += q
    return pico(y)


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    p = lambda x, t, v=.5, pan=0.0, rev=.18: Z.poner(x, t0 + t - ini, v, pan, rev) if t >= ini else None; G = GOLPES.get(clip, [0]*12)
    ab = lambda a, b, cada=.60, v=.12: [p(aire_ab(q), a + cada*q, v, -.25) for q in range(int((b - a)/cada))]
    if clip == 'Idle_loop':
        [p(tris(q), 1.62 + .167*q, .22, .05) for q in range(6)]; ab(1.5, 5.2, .417, .13); p(mm(1.2, .55), 2.35, .34); p(vidrio(1976, .7), 3.30, .16, .3, .35); p(mm(1.45, .28, 9), 3.90, .36); p(cam(.12, 900, 'i'), 4.35, .10); p(suspiro(), 4.72, .22)
    if clip == 'Retoque':
        p(mm(.9, .30, 11), .10, .24); p(susto(), .42, .62); p(vidrio(2093, .5), .55, .22, .3); p(divo(.34, [(0, FV*1.9), (1, FV*2.3)], [(0, 'u'), (1, 'i')], 12, .2), .92, .30); p(cam(.16, 780, 'e', 41), 1.38, .22)
        [p(rui(.10, 500, 3000, 100 + q)*baja(int(.10*SR), .025), 1.62 + .147*q, .26, .05) for q in range(7)]; p(psst(), 2.95, .40, -.2); p(psst(.26, 45), 3.30, .40, -.2); p(mmhm(), 3.62, .44); p(muac(), 4.02, .42); p(destello(), 4.12, .34, .15, .4)
    if clip == 'Colores':
        p(arpa(('D4', 'F4', 'G#4', 'B4', 'D5')), .35, .34); p(nono(), .84, .56); p(arpa(('B5', 'G5', 'E5', 'C5')), 1.60, .30); p(susto(7), 1.98, .56); p(ay(.8, .30, 13), 2.36, .28); p(arpa(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'), .055), 2.80, .44, 0, .3)
        p(tanan(('D5', 'F#5', 'A5'), 1.0), 3.20, .30, 0, .35); p(canta(.95, 'A4', 'a', 15), 3.24, .54, 0, .32); p(brillitos(('A6', 'F#6', 'D7')), 3.60, .24, .1, .4); p(muac(), 4.10, .44); p(risa(16)*.9, 4.30, .34)
    if clip == 'Estornudo':
        [p(psst(.22, 44 + q), a, .34, -.2) for q, a in enumerate((.35, .60, .85))]; p(rui(.16, 900, 3500, 105)*negra(.16, .03, .05), 1.02, .20); p(aah(0), 1.10, .40); p(aah(1), 1.46, .56); p(chis(), 1.93, 1.0, 0, .3); p(cae(.34, 700, 1300), 1.99, .14, .1); p(pomf(), 2.42, .60, .2); [p(perla(q), 2.46 + .07*q, .16, .2) for q in range(4)]
        p(tin(1175, .5), 2.42, .22, 0, .3); [p(tin(f, .10), a, .05) for a, f in ((2.75, 2900), (2.83, 2900), (3.02, 2900), (3.10, 2900))]; p(mm(.85, .16, 17), 2.92, .30); p(latigo(), 3.36, .44, .1); p(pomf(1.2), 3.72, .56); p(cam(.12, 980, 'i', 47), 3.80, .20); [p(aire_ab(q), 3.95 + .23*q, .20, -.2) for q in range(5)]; p(divo(.62, [(0, FV*1.2), (.3, FV*1.5), (.6, FV*1.2), (1, FV*1.35)], [(0, 'm'), (1, 'm')], 18), 4.12, .40); p(vidrio(2093, .5), 4.55, .16, .1, .4)
    if clip == 'Caminar_loop':
        for q in range(4): p(ventosa(q), .60*q + .06, .46, (-.12, .12)[q % 2]); p(ventosa(q + 1, 1.25), .60*q + .30, .22, (.2, -.2)[q % 2]); p(madera(980, .05), .60*q + .07, .20)
        ab(0, 2.4, .60, .12); p(junto(*[(a, mm(1.0, d, 20 + q)[:int(d*SR)], 1) for q, (a, d) in enumerate(((0, .30), (.34, .16), (.54, .42)))]), .45, .24)
    if clip == 'Correr_loop': [p(ventosa(q, 1.15), .1833*q + .03, .46 - .12*(q % 2), (-.15, .15)[q % 2]) for q in range(9)]; [p(perla(q), .1833*q + .08, .08) for q in range(9)]; p(junto(*[(.18*q, ay(.75 + .05*(q % 2), .14, 22 + q), .7) for q in range(6)]), .30, .28)
    if clip == 'Duerme_loop':
        n, t = T(1.0); p(rui(1.0, 300, 1500, 107)*np.sin(np.pi*t[:int(SR*1.0)]/1.0), .10, .16); p(divo(.9, [(0, FV*.9), (1, FV*.8)], [(0, 'm'), (1, 'm')], 24, .5, .5, .02), .18, .20); p(tobogan(700, 460, .95, .03, 6), 1.28, .16, .1, .3); p(cam(.30, 620, 'm', 48, 1.05), 1.6, .07)
    if clip == 'Te_vio':
        ab(0, .4, .4, .10); p(mm(1.0, .22, 26), .08, .20); p(vidrio(2349, .8), .44, .40, .3, .4); p(divo(.26, [(0, FV*1.1), (1, FV*1.8)], [(0, 'm'), (1, 'm')], 27), .78, .44); p(fuu(.4, 200, 800), 1.10, .20); p(divo(.40, [(0, FV*1.5), (.4, FV*1.25), (1, FV*.95)], [(0, 'a'), (.4, 'a'), (1, 'a')], 28, .2), 1.44, .40); p(varillas(12, .13), 1.98, .62, -.2); p(tablas(1.2), 2.12, .46); p(tanan(('D4', 'F4', 'A4'), .5), 2.12, .30)
    if clip == 'Abanico':
        p(varillas(9, .10, True), .10, .34, -.2); [p(latigo(q), g - .17, .46, (-.3, .3)[q]) for q, g in enumerate(G[:2])]; [p(golpe(q + 1), g, .84 + .12*q) for q, g in enumerate(G[:2])]; [p(rui(.07, 2500, 9000, 110 + q)*baja(int(.07*SR), .018), g, .34) for q, g in enumerate(G)]; p(divo(.16, [(0, FV*1.5), (1, FV*1.3)], [(0, 'a'), (1, 'a')], 29), G[0] - .05, .30); p(divo(.16, [(0, FV*1.7), (1, FV*1.4)], [(0, 'a'), (1, 'a')], 30), G[1] - .05, .32)
        p(varillas(10, .12), 1.18, .46); [p(fuu(.24, 1400 + 150*q, 5200), 1.31 + .012*q, .22, -.5 + .25*q) for q in range(5)]; p(tin(3100, .4), 1.32, .22); p(golpe(3), G[2], .95); p(pum(130, 48, .4, 1700), G[2], .5); [p(madera(1500 + 180*q, .05), G[2] + .015*q, .26, -.3 + .15*q) for q in range(5)]; p(tumbo(), 1.86, .34, .3); p(mm(1.3, .36, 32), 1.92, .34)
    if clip == 'Cachetadas':
        [p(fuu(.22, 400, 1500), .24 + .03*q, .18, -.3 + .2*q) for q in range(4)]; p(divo(.18, [(0, FV*1.3), (1, FV*1.8)], [(0, 'o'), (1, 'a')], 33), .18, .34)
        for q, g in enumerate(G[:8]): p(fuu(.10, 600, 2600), g - .09, .22, (.3, -.3)[q % 2]); p(golpe(q), g, .62 + .03*q, (.15, -.15)[q % 2]); p(marimba(frec(nota(('D5', 'E5', 'F#5', 'G5', 'A5', 'B5', 'C#6', 'D6')[q])), .25, .8), g, .30)
        p(divo(.20, [(0, FV*1.2), (1, FV*2.0)], [(0, 'a'), (1, 'a')], 34, .5), 2.04, .34); p(latigo(3), G[8] - .17, .60); p(golpazo(1.05), G[8], 1.0, 0, .24); p(cae(.5, 520, 1200), G[8] + .06, .16, .4); p(tumbo(1), 2.92, .40, .5); [p(x, 2.60 + .035*q, v, pa) for q, (x, v, pa) in enumerate(((vidrio(1976, .5), .30, .2), (varillas(8, .08), .34, -.2), (madera(1300, .06), .34, .2), (psst(.10), .16, -.2)))]; p(risa(35), 2.74, .38)
    if clip == 'Pirueta':
        p(canta(.36, 'D4', 'o', 36), .14, .30); p(AS.estira(.30, 90, 170), .24, .16); p(zumba(1.30, 5.2, 260, 1700), .56, .95, 0, .2); p(junto(*[(.12*q, punteo(frec(nota(('D5', 'F#5', 'A5', 'D6', 'A5', 'F#5')[q % 6])), .3, .6), .6) for q in range(10)]), .60, .26)
        for q, g in enumerate(G): p(golpe(q), g, .88, (.4, -.4, 0)[q]); p(pum(130, 52, .3, 1700), g, .46); p(tumbo(q), g + .62, .30, (.6, -.6, 0)[q])
        p(tablas(1.1), 1.94, .50); p(tanan(), 1.96, .42, 0, .3); p(canta(.62, 'D5', 'a', 37), 2.02, .40, 0, .3); p(zumba(.60, 3.2, 400, 1500, 67), 1.92, .24); [p(perla(q), 1.98 + .09*q, .14, .3*math.sin(q)) for q in range(6)]; p(cam(.40, 760, 'u', 49, .8), 2.05, .16); p(platea(.9, 18, 75, False), 2.4, .16, .3, .4)
    if clip == 'Andanada':
        p(mm(.8, .22, 38), .12, .22); p(fuu(.3, 200, 800), .20, .24); p(junto((0, cam(.10, 860, 'a', 50), .8), (.12, cam(.10, 900, 'u', 51), .8), (.24, cam(.22, 1050, 'e', 52, 1.25), 1)), .46, .42)
        for j in range(3):
            for i in range(3): p(canon(j + i), .98 + .20*j + .03*i, .62 if i == 0 else .40, -.2 + .2*i); p(fuu(.22, 900, 2800), 1.0 + .20*j + .03*i, .14)
            for i in range(3): p(golpe(i + j) if i == 0 else perla(3*j + i), G[j] + .02*i, .95 if i == 0 else .34, -.15 + .15*i); [p(perla(j + i + q), G[j] + .22 + .11*q + .04*i, .16 - .03*q, -.3 + .3*i) for q in range(3)]
        p(tumbo(), 2.06, .36); p(rui(.30, 500, 2500, 112)*negra(.30, .06, .12), 2.42, .30); p(divo(.26, [(0, FV*1.2), (1, FV*1.0)], [(0, 'u'), (1, 'u')], 39, .8), 2.42, .22); p(cam(.12, 1000, 'i', 53), 2.72, .16)
    if clip == 'Cambio_look':
        p(nono(), .04, .34); p(latigo(4), .32, .40); p(ventosa(1, .8), G[0], .56); p(fuu(.26, 300, 1500), .54, .36)
        for q in range(14): p(tumbo(q) if q % 3 else golpe(q), .88 + .115*q, .26 + .08*(q % 3 == 0), .3*math.sin(q*2.1))
        [p(tris(q), .92 + .10*q, .30, .2*math.sin(q)) for q in range(15)]; [p(golpe(q), g, .50) for q, g in enumerate(G[1:])]; [p(psst(.22, 44 + q), g, .40, -.2) for q, g in enumerate(G[1::2])]; [p(ras(.12, 1500), 1.0 + .3*q, .24, .2) for q in range(5)]; p(junto(*[(a, mm(1.1, .18, 54 + q), 1) for q, a in enumerate((0, .24, .40, .74, .98))]), 1.05, .32)
        p(pico(mix(pop(300, .14), rui(.30, 400, 3000, 113)*baja(int(.30*SR), .06))), 2.60, .80); p(arpa(('D5', 'F#5', 'A5', 'D6'), .05), 2.74, .50, 0, .35); p(destello(), 2.90, .36, .2, .4); p(cam(.34, 520, 'a', 55, 1.5), 3.46, .30, .2); p(tumbo(), 3.80, .66, .2); p(pum(130, 55, .25, 1500), 3.80, .40); p(junto(*[(.227*q, cachetada(), .5) for q in range(3)]), 3.80, .26); p(mmhm(56), 3.92, .48)
    if clip == 'Falda':
        p(AS.estira(.26, 90, 60), .20, .18); p(AS.boing(170, 520, .22), .46, .50); p(canta(.62, 'A4', 'a', 57, .7), .50, .44, 0, .3); p(pico(mix(fuu(.24, 160, 900, .7), pum(110, 70, .2, 900)*.8)), .74, .70); p(cae(.42, 1300, 300), .88, .30)
        p(golpazo(.8), G[0], 1.0, 0, .32); p(tablas(.7), G[0], .80); [p(perla(q), G[0] + .08 + .08*q, .14) for q in range(4)]
        for q, g in enumerate(G[1:4]): p(pico(paso_bajo(golpe(q), 1500)), g, .95, (.15, -.15, 0)[q]); p(cam(.16, 420 + 40*q, 'a', 58 + q), g + .03, .22); p(tumbo(q), g, .40)
        p(mm(1.0, .5, 61), 1.42, .30); p(pico(habla(.34, [(0, 95), (.4, 120), (1, 70)], [(0, 'o'), (1, 'e')], ronco=1.0, talla=.85, sem=62)), 2.40, .44); p(pico(mix(pop(260, .12), rui(.10, 1200, 5000, 114)*baja(int(.1*SR), .02))), G[4], .85); p(cae(.40, 500, 1100), G[4] + .03, .20, .3); p(tumbo(2), 3.16, .50, .4); p(AS.boing(200, 460, .16), 3.02, .30); p(tablas(1.2), 3.46, .44); p(mmhm(63), 3.42, .42)
    if clip == 'Peinazo':
        [p(ras(.16, 1700), .04 + .12*q, .20, .2) for q in range(1)]; p(muac(1.1), .20, .40, .2); p(latigo(5), .50, .50); p(divo(.20, [(0, FV*1.4), (1, FV*2.0)], [(0, 'e'), (1, 'a')], 64), .56, .40); p(zumba(1.08, 9.0, 500, 2800, 68), .62, .62); p(junto(*[(.111*q, madera(1700 + 50*q, .03), .5) for q in range(10)]), .62, .24)
        for q, g in enumerate(G): p(golpe(q + 1), g, .86 + .08*q); p(madera(1250, .08), g, .40); p(pum(140, 56, .26, 1800), g, .36)
        p(madera(980, .10), 1.70, .52, .2); p(ventosa(2), 1.70, .34, .2); p(tumbo(), 1.86, .30, .2); [p(ras(.18, 1700), 1.95 + .25*q, .20, .2) for q in range(3)]; p(junto(*[(a, mm(s, d, 65 + q), 1) for q, (a, d, s) in enumerate(((0, .20, 1.0), (.22, .20, 1.15), (.44, .36, 1.3)))]), 2.0, .36)
    if clip == 'Espejazo':
        p(divo(.40, [(0, FV*1.0), (1, FV*1.4)], [(0, 'm'), (1, 'm')], 68), .08, .28); p(fuu(.24, 250, 1300, .8), .60, .60); p(golpazo(1.0), G[0], 1.0, 0, .24); p(vidrio(1318, 1.5), G[0], .60, .1, .35); p(vidrio(988, 1.2), G[0], .40, 0, .35); p(tumbo(), 1.44, .38, .2)
        p(susto(69), 1.08, .74); p(tin(1175, .4), 1.10, .20, 0, .3); p(divo(.34, [(0, FV*2.0), (.5, FV*2.4), (1, FV*1.9)], [(0, 'o'), (1, 'o')], 70, .3), 1.45, .34); p(rui(.24, 700, 2600, 115)*negra(.24, .05, .1), 1.90, .34)
        [p(tobogan(1500 + 300*(q % 2), 2000 - 500*(q % 2), .13, .03, 9), 2.10 + .156*q, .16, .2) for q in range(4)]; p(vidrio(2349, .9), 2.72, .44, .2, .4); p(suspiro(71), 2.70, .32); p(muac(), 3.02, .54); p(mm(1.3, .30, 72), 3.20, .30)
    if clip == 'Berrinche':
        p(cae(.34, 900, 380), .42, .26, .2); p(pomf(), .78, .72, .3); [p(perla(q), .84 + .10*q, .22, .3) for q in range(4)]; p(junto((0, tin(2900, .08), .5), (.09, tin(2900, .08), .5)), 1.0, .06); p(ventosa(0, 1.4), .99, .30); p(ventosa(1, 1.5), 1.14, .26); p(rabia(.62, 73), 1.22, .70)
        for q, g in enumerate(G[:5]): p(golpazo(1.2 - .03*q), g, .72, (.3, -.3)[q % 2]); p(ay(1.1 + .05*q, .16, 74 + q), g - .02, .36)
        p(divo(.34, [(0, FV*1.6), (1, FV*3.0)], [(0, 'a'), (1, 'a')], 79, .2, .5), 2.64, .52); p(golpazo(.7), G[5], 1.0, 0, .34); p(tablas(.7), G[5], .80); p(zumba(.55, 11, 300, 2200, 70), G[5] + .04, .40); p(tumbo(), 3.46, .30, .3)
        p(latigo(6), 3.12, .36); p(pomf(1.3), 3.50, .80); p(cam(.16, 980, 'i', 80), 3.56, .24); p(rui(.34, 500, 2400, 116)*negra(.34, .05, .14), 3.76, .36); p(suspiro(81), 3.76, .40); p(mmhm(82), 4.22, .36)
    if clip == 'Devuelve':
        p(junto(*[(a, mm(s, .16, 83 + q), 1) for q, (a, s) in enumerate(((0, 1.0), (.20, 1.2), (.40, 1.1)))]), .06, .26); p(zumba(.56, 14, 500, 2600, 71), .44, .50, .2); p(tobogan(420, 760, .55, .03, 11), .44, .20, .2)
        p(glup(), 1.0, .85, 0, .25); p(vidrio(1568, .8), 1.02, .50, .1, .4); p(burb(), 1.10, .30, .1); p(divo(.36, [(0, FV*1.3), (.5, FV*1.0), (1, FV*.85)], [(0, 'e'), (1, 'u')], 86), 1.22, .42); p(muac(), 1.55, .52); p(divo(.18, [(0, FV*1.6), (1, FV*2.1)], [(0, 'a'), (1, 'a')], 87), 1.84, .36)
        for q in range(3): p(campana(frec(nota(('A5', 'C#6', 'E6')[q])), .5, .7), 1.93 + .13*q, .46, (-.3, .3, 0)[q]); p(fuu(.26, 700, 3400), 1.93 + .13*q, .34, (-.3, .3, 0)[q]); p(golpe(q), G[q], .62 + .16*q); p(tin(1760 + 330*q, .3), G[q], .22)
        p(golpazo(1.1), G[2], .72); p(tumbo(1), 3.02, .40, .2); p(risa(88), 2.62, .44)
    if clip == 'Salon':
        p(divo(.26, [(0, FV*1.0), (1, FV*1.5)], [(0, 'm'), (1, 'a')], 89), .10, .30); p(tablas(1.0), .50, .66); [p(vidrio(frec(nota(q)), .7), .58 + .055*i, .34, -.5 + .2*i, .35) for i, q in enumerate(('D5', 'F5', 'A5', 'D6', 'F6', 'A6'))]; [p(madera(420, .10), .60 + .055*i, .24, -.5 + .2*i) for i in range(6)]
        p(destello(), 1.12, .34); p(rui(.20, 2000, 8000, 117)*negra(.20, .10, .06), 1.12, .24)
        for q, g in enumerate(G[:7]): p(campana(frec(nota(('D5', 'E5', 'F5', 'G5', 'A5', 'Bb5', 'C#6')[q])), .6, .8), g - .03, .44, .6*math.sin(q*1.9), .35); p(rui(.08, 1800, 9000, 118 + q)*baja(int(.08*SR), .02), g - .03, .34, .6*math.sin(q*1.9)); p(golpe(q), g, .30)
        p(mm(1.4, .36, 90), 2.12, .30); p(madera(1900, .06), 2.60, .60); p(quiebra(1.2, 1.4), G[7], 1.0, 0, .35); p(golpazo(.95), G[7], .85); [p(quiebra(.8, .7, 53 + q), G[7] + .03*q, .40, -.6 + .4*q) for q in range(4)]; p(junto((0, campana(frec(nota('D6')), 1.2, .8), .6), (0, campana(frec(nota('F6')), 1.2, .8), .5)), G[7], .36, 0, .4); p(tumbo(), 3.30, .44, .2); p(risa(91, 1.06), 3.05, .44)
    if clip == 'Beso':
        p(ras(.18, 1100), .14, .18); p(mm(1.2, .20, 92), .30, .24)
        for q, a in enumerate((.73, .97, 1.22)): p(rui(.13, 700, 2600, 125 + q)*negra(.13, .08, .03), a - .17, .26); p(muac(1.1 - .12*q), a, .74 + .1*q); p(tobogan(900 - 90*q, 1300 - 90*q, .28, .02, 8), a + .03, .14); p(salpica(1.15 - .15*q, 128 + q, .40), G[q], .62 + .14*q); p(golpe(q), G[q], .50 + .16*q)
        p(pum(120, 46, .4, 1700), G[2], .46); p(muac(.7), G[2] + .02, .40, 0, .3); p(vidrio(2093, .5), 2.20, .28, .1, .4); p(tumbo(), 2.28, .34, .2); p(divo(.60, [(0, FV*1.5), (.3, FV*1.9), (1, FV*1.1)], [(0, 'a'), (.6, 'a'), (1, 'a')], 93, .35, .05, .03), 1.98, .36)
    if clip == 'Hipnosis':
        p(divo(.50, [(0, FV*1.0), (.5, FV*1.25), (1, FV*.95)], [(0, 'm'), (.3, 'i'), (.6, 'a'), (1, 'e')], 94, .3), .06, .44); p(hipno(2.55), .42, .32, 0, .35); p(junto((0, canta(1.05, 'A3', 'u', 95), 1), (1.05, canta(1.05, 'C4', 'u', 96), 1)), .62, .30, 0, .35)
        [p(madera(560 + 60*(q % 2), .06), 1.0 + .27*q, .28, .25 - .04*q) for q in range(7)]; p(latigo(7), G[0] - .17, .64); p(golpazo(1.05), G[0], 1.25, 0, .24); p(golpe(1), G[0], .8); p(vidrio(1175, .7), G[0], .24); p(cae(.42, 520, 1150), G[0] + .05, .18, .3); p(tumbo(1), 3.78, .46, .4); p(risa(97, .94), 3.42, .44)
    if clip == 'Perfume':
        p(mm(1.1, .26, 98), .10, .26)
        for q in range(4): p(sen(barrido(.10, 700 + 60*q, 1250 + 60*q, .7))*negra(.10, .01, .03), .56 + .22*q - .09, .24, -.2); p(psst(.30, 130 + q), .56 + .22*q, .62, -.1)
        p(pico(habla(1.0, [(0, 210), (.5, 150), (1, 185)], [(0, 'u'), (.5, 'o'), (1, 'u')], ronco=.3, talla=.82, sem=99, aire=.6, vib=.05, vib_hz=6)), 1.30, .42, .1, .40); p(divo(.24, [(0, FV*1.5), (1, FV*1.2)], [(0, 'i'), (1, 'u')], 100), 1.66, .32)
        for q, g in enumerate(G): p(fuu(.16, 300, 1300), g - .14, .34); p(pico(mix(golpe(q), rui(.24, 400, 2200, 134 + q)*baja(int(.24*SR), .05)*1.2)), g, .66 + .08*q); p(muac(.6), g, .36); p(pum(130, 55, .26, 1600), g, .34)
        [p(cam(.10, 420, 'o', 101 + q), 3.05 + .16*q, .22, .2) for q in range(3)]; p(tumbo(), 3.28, .40, .2); p(rui(.4, 900, 4000, 138)*negra(.4, .1, .25), 3.05, .20); p(varillas(8, .10), 3.36, .24); p(mmhm(104), 3.62, .36)
    if clip == 'Autografo':
        p(latigo(8), .28, .30); p(vidrio(2637, .5), .40, .24, 0, .35); p(divo(.24, [(0, FV*1.3), (1, FV*1.7)], [(0, 'm'), (1, 'a')], 105), .46, .28)
        for q, (a, d) in enumerate(((.70, .16), (.90, .14), (1.08, .16), (1.30, .30), (1.68, .36))): p(pico(rui(d, 1500, 6500, 140 + q)*negra(d, .02, .04)*(.6 + .4*np.sin(TA*24*np.arange(int(d*SR))/SR))), a, .40, -.3 + .15*q)
        [p(pizz(frec(nota(n_)), .3, .8), .70 + .165*q, .40, -.2 + .05*q) for q, n_ in enumerate(('D5', 'E5', 'F5', 'A5', 'G5', 'F5', 'E5', 'D5'))]; p(tin(2093, .5), 2.06, .26, .2, .3); p(muac(), 2.42, .64)
        p(tinta(), G[0], 1.0, 0, .30); p(cae(.5, 480, 1000), G[0] + .10, .16, .3); p(tumbo(1), 3.62, .44, .3); p(risa(106, .97), 3.42, .40)
    if clip == 'Reflejos':
        p(divo(.62, [(0, FV*1.1), (.4, FV*1.35), (.8, FV*1.6), (1, FV*1.9)], [(0, 'i'), (.25, 'e'), (.5, 'a'), (.75, 'i'), (1, 'o')], 107, .15), .06, .50); [p(junto((0, vidrio(1568*1.19**q, .6), .8), (0, fuu(.26, 600, 2800), .7), (.40, ventosa(q), .6)), .70 + .20*q, .42, (-.5, .5, 0)[q], .35) for q in range(3)]
        for q in range(3): p(tu(q), G[q] - .14, .66, (-.5, .5, 0)[q], .35); p(golpe(q), G[q], .74, (-.3, .3, 0)[q])
        p(junto(*[(0, tu(q), .7) for q in range(3)]), G[3] - .16, .70, 0, .35); p(golpazo(1.0), G[3], 1.0, 0, .24); p(cae(.44, 520, 1150), G[3] + .05, .16); p(junto(*[(.19*q, cachetada(), .5 + .1*(q % 2)) for q in range(4)]), 3.30, .26); [p(vidrio(2093*1.12**q, .5), 3.40 + .10*q, .28, (-.4, .4, 0)[q], .4) for q in range(3)]; p(tumbo(2), 3.70, .40, .2); p(mmhm(110), 3.86, .42)
    if clip == 'Ovacion':
        p(madera(1300, .07), .12, .60, 0, .3); p(rui(.3, 200, 900, 146)*negra(.3, .02, .2), .14, .16); p(junto((0, canta(.44, 'A4', 'a', 111), .9), (.42, canta(.98, 'D5', 'a', 112, .75, .98), 1)), .36, .64, 0, .42); p(junto(*[(0, cuerdas(frec(nota(q)), 1.2, .6), .5) for q in ('D3', 'A3', 'F#4')]), .60, .28); p(platea(2.0, 26, 76), 1.40, .28, 0, .4)
        for q, g in enumerate(G): p(cae(.30, 1500 + 60*q, 700), g - .29, .11, .4*math.sin(q*2)); p(golpe(q), g, .52 + .04*q, .3*math.sin(q*2)); p(madera(1100 + 70*q, .06), g, .28, .3*math.sin(q*2)); p(pizz(frec(nota(('D5', 'A4', 'F#5', 'D5', 'A5', 'F#5', 'B5', 'D6')[q])), .3, .8), g, .30)
        p(tumbo(), 2.44, .30, -.2); p(tumbo(1), 2.86, .30, .3); p(pum(120, 48, .3, 1500), G[7], .4); p(platea(1.5, 34, 77), 2.95, .34, 0, .4); p(divo(.40, [(0, FV*1.2), (1, FV*1.0)], [(0, 'e'), (.5, 'a'), (1, 'i')], 113, .3), 3.34, .30); p(fuu(.2, 600, 2200), 3.88, .20); p(vidrio(2349, .7), 4.05, .40, .1, .4); p(mm(1.35, .40, 114), 4.12, .36); p(madera(1100, .07), 4.28, .40)
    if clip == 'Golpe_fuerte':
        p(golpazo(1.1), 0, .95, 0, .2); p(ay(1.1, .42, 115), .04, .70); p(pomf(1.2), .26, .50); [p(pico(paso_bajo(mm(1.0 + .15*(q % 2), .16, 116 + q), 700)), .52 + .19*q, .36) for q in range(3)]; [p(ventosa(q, 1.3), .66 + .13*q, .22) for q in range(3)]; p(AS.estira(.30, 160, 300), 1.10, .22); p(pomf(1.4), 1.50, .30); p(rui(.28, 600, 2600, 147)*negra(.28, .05, .1), 1.60, .34); p(rabia(.28, 119), 1.68, .40)
    if clip == 'Celebra':
        p(arpa(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'), .05), .18, .50, 0, .3); p(tanan(), .50, .50, 0, .35); p(junto((0, canta(.9, 'F#4', 'a', 120), .9), (.0, canta(.9, 'A4', 'a', 121), .7)), .52, .56, 0, .36); p(platea(3.9, 34, 78), .55, .36, 0, .4); p(varillas(12, .14), .34, .36); [p(cae(.24, 1700, 900), .55 + .30*q, .08, .5*math.sin(q*2.2)) for q in range(6)]
        p(fuu(.3, 200, 800), 1.80, .22); p(divo(.36, [(0, FV*1.3), (1, FV*1.0)], [(0, 'e'), (.4, 'a'), (1, 'i')], 122, .3), 2.30, .36); p(muac(), 3.27, .66); p(muac(1.1), 3.84, .66); p(risa(123, 1.06), 4.06, .40)
    if clip == 'Muerte':
        p(golpe(0), 0, .85, 0, .2); p(ay(1.0, .30, 124), .03, .60); p(divo(.95, [(0, FV*1.5), (.35, FV*2.4), (1, FV*.9)], [(0, 'o'), (.3, 'a'), (1, 'a')], 125, .15, .05, .04), .30, .62, 0, .34); p(tablas(.9), 1.10, .85, 0, .3); p(pomf(), 1.14, .40); [p(perla(q), 1.18 + .09*q, .14) for q in range(3)]; p(platea(.7, 16, 79, False), 1.45, .14, .3, .4)
        p(divo(.22, [(0, FV*1.0), (1, FV*1.6)], [(0, 'm'), (1, 'm')], 126), 2.10, .36); p(junto((0, canta(.26, 'D4', 'o', 127), .8), (.24, canta(.24, 'F4', 'o', 128), .9), (.46, canta(.62, 'A4', 'a', 129, .9, .8), 1)), 2.34, .62, 0, .38); p(cae(.40, 700, 250), 3.16, .14); p(tablas(.85), 3.55, .90, 0, .3); p(pomf(), 3.60, .40); p(abucheo(), 3.82, .10, .4, .4)
        p(mm(1.3, .30, 130), 4.40, .34); p(vidrio(1976, .9), 4.90, .30, .2, .4); p(suspiro(131), 4.98, .36); p(muac(), 5.52, .60, 0, .3); p(arpa(('A5', 'F5', 'D5', 'Bb4', 'A4', 'F4', 'D4'), .17, 1.2), 5.0, .32, 0, .4); p(divo(.60, [(0, FV*1.5), (.3, FV*1.35), (1, FV*.72)], [(0, 'a'), (.5, 'a'), (1, 'm')], 132, .5, .05, .03), 6.12, .56, 0, .36)
        p(golpazo(.8), 6.75, .85, 0, .34); p(varillas(9, .12, True), 6.86, .24, -.3); p(triza(), 7.00, .80, .3, .35); p(pomf(), 7.05, .60, -.4); p(tin(1175, .5), 6.88, .14); p(pasitos(.60), 7.14, .30, -.2); p(cam(.20, 700, 'o', 133, .8), 7.50, .20); p(varillas(9, .16), 7.75, .26); p(pomf(1.6), 8.14, .22); p(junto((0, cam(.09, 760, 'i', 134), .8), (.12, cam(.24, 980, 'u', 135, 1.05), 1)), 8.32, .34, 0, .35); p(madera(2300, .04), 8.52, .30)
def burb(): return junto(*[(.05*i, pop(420 + 90*(i % 4), .06), .7 - .07*i) for i in range(7)])


# ------------------------------------------------------------------------------ la música: el mismo tema en minué (re mayor) y en tango (re menor)
MEL = [[('F#5', 0, .9), ('E5', 1, .4), ('F#5', 1.5, .4), ('A5', 2, 1.4)], [('G5', 0, .9), ('F#5', 1, .4), ('G5', 1.5, .4), ('B5', 2, 1.4)], [('A5', 0, .5), ('G5', .5, .5), ('F#5', 1, .5), ('E5', 1.5, .5), ('D5', 2, .9), ('F#5', 3, .9)], [('E5', 0, .9), ('C#5', 1, .9), ('A4', 2, 1.4)],
       [('F#5', 0, .9), ('E5', 1, .4), ('F#5', 1.5, .4), ('D6', 2, 1.4)], [('B5', 0, .9), ('A5', 1, .4), ('G5', 1.5, .4), ('F#5', 2, .9), ('E5', 3, .9)], [('D5', 0, .5), ('E5', .5, .5), ('F#5', 1, .5), ('G5', 1.5, .5), ('A5', 2, .9), ('C#5', 3, .9)], [('D5', 0, 1.4), ('A4', 2, .4), ('D5', 2.5, 1.2)]]
ACO = ['D', 'G', 'D', 'A', 'D', 'G', 'A', 'D']
MEL2 = [[('F5', 0, 1.3), ('E5', 1.5, .4), ('F5', 2, .9), ('A5', 3, .9)], [('G5', 0, .5), ('F5', .5, .5), ('E5', 1, .5), ('D5', 1.5, .9), ('A4', 2.5, 1.3)], [('Bb4', 0, 1.3), ('A4', 1.5, .4), ('Bb4', 2, .9), ('D5', 3, .9)], [('C#5', 0, .5), ('D5', .5, .5), ('E5', 1, .5), ('G5', 1.5, .9), ('E5', 2.5, .5), ('C#5', 3, .9)],
        [('F5', 0, 1.3), ('E5', 1.5, .4), ('F5', 2, .9), ('D6', 3, .9)], [('Bb5', 0, .5), ('A5', .5, .5), ('G5', 1, .5), ('F5', 1.5, .9), ('D5', 2.5, 1.3)], [('E5', 0, .5), ('F5', .5, .5), ('G5', 1, .5), ('Bb5', 1.5, .9), ('A5', 2.5, .5), ('C#5', 3, .9)], [('D5', 0, .9), ('A4', 1, .4), ('C#5', 1.5, .4), ('D5', 2, 1.6)]]
ACO2 = ['Dm', 'Dm', 'Gm', 'A', 'Dm', 'Gm', 'A', 'Dm']
def castanuela(k=0): return junto(*[(a, madera(2100 + 180*((k + i) % 2), .035), v) for i, (a, v) in enumerate(((0, 1),) if k % 4 != 3 else ((0, .6), (.05, .6), (.10, 1)))])
def teatro(M, t0, t1, tipo, vol):
    """Lo que la hace suya: clavecín que adorna en lo tranquilo; bajo de habanera, castañuelas y bandoneón en la pelea."""
    P = AS.PUL; k = 0
    while t0 + 4*k*P < t1 - .1:
        b = t0 + 4*k*P; q = lambda x, a, v, pan=0.0, rev=.24: M.poner(x, b + a*P, v*vol, pan, rev) if b + a*P < t1 - .05 else None; ch = (ACO2 if tipo == 'pelea' else ACO)[k % 8]; v4 = voces(ch, 60, 4); r_ = raiz(ch, 36)
        if tipo in ('calma', 'paseo'): [q(punteo(frec(v4[(0, 2, 1, 3, 0, 2, 1, 3)[i]] + 12), .4, .6), .5*i, .20 if tipo == 'paseo' else .15, .2) for i in range(8)]
        if tipo == 'pelea':
            for a in (0, 1.5, 2, 3): q(timpani(frec(r_ + (12 if r_ < 40 else 0)), .8), a, .34 if a else .46)
            for i, a in enumerate((0, 1.5, 2, 3)): q(castanuela(i), a, .20, .35)
            for a, d in ((1, .4), (2.5, .4), (3.5, .35)): [q(acordeon(frec(m), d*P, .7), a, .13, -.3) for m in v4[:3]]
        if tipo == 'baile': [q(metal(frec(m), P*.6, .7), a, .16, .25) for m in v4[:3] for a in (0, 1.5, 2)]; [q(punteo(frec(v4[i % 4] + 12), .35, .6), .5*i, .16, .25) for i in range(8)]
        k += 1
def cajita(M, t0, vol=.5):
    """El tema en una caja de música, cada vez más lenta."""
    a = 0.0
    for i, (q, d) in enumerate((('F#5', 1), ('E5', .5), ('F#5', .5), ('A5', 1.6), ('F#5', .5), ('D5', 2))): M.poner(campana(frec(nota(q) + 12), 1.2, .6), t0 + a, vol*(1 - .08*i), 0, .4); a += d*.34*(1 + .10*i)

def pista(ESC, FPS):
    AS.MEL, AS.ACO, AS.MEL2, AS.ACO2, AS.PUL = MEL, ACO, MEL2, ACO2, .45
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(muelle(total + .3), 0, .15, 0, .2)
    for a, b, tipo, v in ((0, s('Estornudo'), 'calma', .74), (s('Estornudo'), s('Estornudo', 1.9), 'calma', .55), (s('Caminar_loop'), s('Duerme_loop'), 'paseo', .66), (s('Duerme_loop'), s('Te_vio', .4), 'calma', .45), (s('Abanico'), s('Berrinche', .4), 'pelea', .56), (s('Berrinche', 1.75), s('Berrinche', 3.0), 'pelea', .60), (s('Devuelve'), s('Celebra'), 'pelea', .54), (s('Celebra'), s('Muerte'), 'baile', .66)): AS.tramo(M, a, b, tipo, v); teatro(M, a, b, tipo, v)
    for i, (a, L) in enumerate(((.35, ('D3', 'F4', 'A4')), (2.3, ('G3', 'Bb4', 'D5')), (3.55, ('A2', 'E4', 'C#5')), (4.8, ('D3', 'F4', 'A4')))): [M.poner(cuerdas(frec(nota(q)), 1.5, .7), s('Muerte', a), .26, (-.2, 0, .2)[j], .35) for j, q in enumerate(L)]
    cajita(M, s('Muerte', 7.4), .42)
    ir = respuesta_sala(1.7, .45, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.5); x = sfx*.95 + mus*du*.82; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 32), -16.5, .86)

def junta(salida, crf='28'):
    import pulpo_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import pulpo_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
