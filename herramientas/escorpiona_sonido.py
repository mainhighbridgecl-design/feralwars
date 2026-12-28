"""Sonido del video de la Escorpiona sobreprotectora: Doña Ponzoña (una contralto que habla por sílabas), sus siete hijos (vocecitas de ratón), las pinzas,
que suenan como castañuelas, el corcho, las pantuflas, la chancla y el veneno.

La música es propia: una canción de cuna de ocho compases. En cajita de música cuando cuida; en pizzicato cuando pasea; y cuando pelea, la misma idea pasa
a menor, con palmas y castañuelas: sus pinzas llevan el compás. Al final la cajita se va quedando sin cuerda.

Uso: python3 herramientas/escorpiona_sonido.py pista salida.wav
     python3 herramientas/escorpiona_sonido.py efecto salida.wav nombre [args]
     python3 herramientas/escorpiona_sonido.py --juego [nombres]          los del juego: juego/audio/efectos/escorpiona_*.ogg
"""
import math, os, re, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, madera, cachetada, pum, tin, tobogan, glup, brillitos
from voces import habla
from oso_sonido import junto, negra, baja, rui, taiko, golpazo, golpe, chasco, retumba, crac, tumbo, palito, cae, puf, destello, cuenco, tumba, hielo, rueda, viento
from escorpiona_ataques import GOLPES
TA = 2*math.pi; FP, FN = 228.0, 610.0          # el tono de ella y el de los niños

# ------------------------------------------------------------------------------ las voces: sílabas con su consonante, para que se entienda casi lo que dicen
def _cons(c, sem):
    """El ruidito de la consonante con que empieza una sílaba: (sonido, silencio antes)."""
    if c in ('s', 'z', 'c'): return rui(.075, 3800, 9500, sem)*negra(.075, .02, .02)*.55, 0
    if c in ('ch', 'x'): return rui(.060, 2200, 7600, sem)*negra(.060, .004, .03)*.8, .02
    if c in ('j', 'f'): return rui(.065, 1100, 5200, sem)*negra(.065, .02, .02)*.5, 0
    if c in ('p', 't', 'q', 'k'): return rui(.018, 900 if c == 'p' else 2200, 6500, sem)*negra(.018, .001, .01)*1.1, .025
    if c in ('b', 'd', 'g', 'v'): return rui(.014, 400, 2600, sem)*negra(.014, .001, .01)*.7, .012
    return None, 0
def frase(txt, seg, f0, forma='dice', talla=1.12, sem=1, aire=.12, ronco=.10):
    """txt con guiones entre sílabas: 'Ni-ños a-trás'. forma: dice, pregunta, grita, dulce o canta (el tono de cada sílaba)."""
    S = [q for q in re.split(r'[\s\-]+', re.sub(r'[¡!¿?.,«»]', '', txt.lower())) if q]; n = len(S); D = np.array([1.0]*(n - 1) + [1.55]); D = D/D.sum()*seg; y = np.zeros(int((seg + .25)*SR)); t = 0.0; r = np.random.default_rng(sem)
    curva = dict(dice=lambda u: 1.10 - .22*u, pregunta=lambda u: 1.0 + .10*u + .42*max(0, u - .6)/.4, grita=lambda u: 1.62 + .30*math.sin(math.pi*min(1, u*1.15)) - .22*u, dulce=lambda u: 1.28 + .14*math.sin(TA*u) - .20*u, canta=lambda u: 1.2)[forma]
    for i, s in enumerate(S):
        m = re.match(r'(ch|[bcdfghjklmnñpqrstvxyz]*)([aeiouáéíóúü]+|y)([a-zñ]*)', s); c, v, k = m.groups() if m else ('', 'a', ''); v = v.translate(str.maketrans('áéíóúüy', 'aeiouui')); c = '' if c == 'h' else c; ini = 'n' if c == 'ñ' else (c[-1:] if c[-1:] in 'mnlr' and c else ''); d = D[i]; u = i/max(1, n - 1); f = f0*curva(u)*(1 + .025*r.standard_normal())
        co, si = _cons('ch' if c == 'ch' else (c[:1] if not ini or len(c) > 1 else ''), sem + i) if c else (None, 0); a = t + si
        if co is not None: j = int(a*SR); y[j:j + len(co)] += co[:max(0, len(y) - j)]; a += len(co)/SR*.7
        L = max(.06, t + d - a + (.05 if i < n - 1 else 0)); V = ([(0, ini)] if ini else []) + [((.16 if ini else 0) + (.84 if ini else 1)*q/max(1, len(v)), z) for q, z in enumerate(v)]; fin = 'n' if k[-1:] in ('n', 'm') and k else ('l' if k[-1:] == 'l' else ('r' if k[-1:] == 'r' else '')); V = V + ([(.72, v[-1]), (1, fin)] if fin else [(1, v[-1])]); V[0] = (0, V[0][1])
        sube_ = {'grita': (.94, 1.04, .90), 'pregunta': (.97, 1.0, 1.10 if i == n - 1 else 1.0), 'dulce': (1.04, 1.0, .95), 'canta': (1, 1, 1)}.get(forma, (1.03, 1.0, .93)); x = habla(L, [(0, f*sube_[0]), (.35, f*sube_[1]), (1, f*sube_[2])], V, amp=((0, 0), (.10, 1), (.70, .85), (1, 0)), aire=aire, ronco=ronco*(2.4 if forma == 'grita' else 1), talla=talla, sem=sem + 7*i, vib=.018 if forma in ('dulce', 'canta') else .006, vib_hz=5.4); j = int(a*SR); y[j:j + len(x)] += x[:max(0, len(y) - j)]
        if k[-1:] in ('s', 'z'): q = rui(.075, 4000, 9500, sem + 40 + i)*negra(.075, .015, .04)*.42; j = int((t + d - .05)*SR); y[j:j + len(q)] += q[:max(0, len(y) - j)]
        t += d
    return pico(y)
class Voz(np.ndarray): pass          # para que en la pelea las voces no tapen los golpes
def ella(txt, seg, forma='dice', sem=1, f=1.0): x = frase(txt, seg, FP*f, forma, 1.12, sem); b = frase(txt, seg, FP*f*1.006, forma, 1.05, sem); return pico(x + .35*b).view(Voz)
def nene(txt, seg, forma='dice', sem=1, f=1.0): return pico(paso_bajo(frase(txt, seg, FN*f, forma, 1.66, sem, .16, .04), 6200)).view(Voz)
def nenes(txt, seg, forma='grita', sem=1, k=5): return junto(*[(.012*i*(1 + i % 2), nene(txt, seg*(1 + .03*(i % 3)), forma, sem + 11*i, (.86, 1.0, 1.12, .93, 1.22, 1.05, .8)[i]), .5) for i in range(k)]).view(Voz)
def eh(sem=1, seg=.20, f=1.5): return ella('e', seg, 'grita', sem, f/1.6)
def suspiro(seg=.7, sem=5): return pico(mix(habla(seg, [(0, FP*1.25), (.3, FP*1.15), (1, FP*.78)], [(0, 'a'), (1, 'a')], amp=((0, 0), (.15, .8), (.5, .6), (1, 0)), aire=.6, talla=1.12, sem=sem), rui(seg, 700, 3600, sem)*negra(seg, .1, .4)*.4))
def hmm(sube=1.2, seg=.35, sem=3): return pico(habla(seg, [(0, FP*.92), (.5, FP*.92*sube), (1, FP*.86*sube)], [(0, 'm'), (1, 'm')], aire=.10, talla=1.12, sem=sem, vib=.01))
def besito(): return pico(mix(pop(1100, .05), np.concatenate([np.zeros(int(.02*SR)), rui(.06, 1800, 6000, 6)*negra(.06, .01, .04)*.5])))
def muac(k=0): return junto((0, besito(), .8), (.17, besito(), 1))
def risa(k=4, sem=9): return junto(*[(.13*i, nene('ji', .11, 'dice', sem + i, 1.25 - .06*i), .8) for i in range(k)])

# ------------------------------------------------------------------------------ sus cosas
def clac(k=0, g=1.0): return pico(mix(madera(1180*g + 90*(k % 3), .07), madera(1760*g, .045)*.8, rui(.03, 1600, 8000, 20 + k)*baja(int(.03*SR), .006)*.9))          # una castañuela: las pinzas
def rrr(n_=5, paso=.045, g=1.0): return junto(*[(paso*i, clac(i, g), .5 + .5*i/n_) for i in range(n_)])
def CLAC(): return pico(mix(clac(0, .55)*1.1, pico(rui(.20, 500, 5200, 24)*baja(int(.20*SR), .045)), pum(190, 70, .30, 2200)*.9, tin(1560, .5)*.35, cachetada()*.8))
def corcho_pop(): return pico(mix(pop(340, .13)*1.1, pop(700, .07)*.6, rui(.05, 900, 6000, 25)*baja(int(.05*SR), .010)*.7))
def corcho_pone(): return pico(mix(pop(260, .08)*.6, ras(.10, 1100)*.5, np.concatenate([np.zeros(int(.07*SR)), madera(420, .06)*.8])))
def gota(k=0): return pico(mix(tobogan(700 + 120*(k % 3), 1500 + 150*(k % 3), .06, 0, 5), pop(420 + 60*(k % 4), .06)*.6))
def plaf(k=0): return pico(mix(pop(180 + 20*k, .16)*.9, rui(.22, 380, 4200, 30 + k)*baja(int(.22*SR), .05), pum(150, 60, .22, 1600)*.7, np.concatenate([np.zeros(int(.09*SR)), gota(k)*.4])))
def burbujas(seg=1.0, sem=33): r = np.random.default_rng(sem); return junto(*[(float(r.uniform(0, seg)), pop(float(r.uniform(260, 760)), .06), float(r.uniform(.15, .6))) for _ in range(int(16*seg))])
def picada(k=0): return pico(mix(fuu(.07, 1200, 5200)*.5, np.concatenate([np.zeros(int(.03*SR)), tin(2300 + 300*(k % 4), .12)*.5]), np.concatenate([np.zeros(int(.03*SR)), pop(900 + 120*(k % 3), .05)])))
def pasito(k=0): return pico(mix(pum(210 + 16*(k % 4), 120, .07, 1400)*.40, rui(.07, 500, 3000, 36 + k % 6)*baja(int(.07*SR), .018)*1.0))          # una pantufla de lana
def pasitos(seg, hz=9.0, sem=0): return junto(*[(i/hz, pasito(i + sem), .55 + .35*(i % 3 == 0)) for i in range(max(1, int(seg*hz)))])
def crias(seg=.3, hz=22): return junto(*[(i/hz, madera(2100 + 300*(i % 3), .02), .5) for i in range(max(1, int(seg*hz)))])          # patitas de los niños
def chancletazo(k=0): return pico(mix(cachetada()*1.2, rui(.10, 700, 5600, 41 + k)*baja(int(.10*SR), .018), pum(230, 100, .15, 2600)*.7))
def gira(seg, hz=9.0, f=(420, 1500), sem=43): n, t = T(seg); return pico(rui(seg, *f, sem)*(.18 + .82*np.abs(np.sin(np.pi*hz*t))**2.2)*np.minimum(t/.04, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))
def cava(seg=.6, sem=45): n, t = T(seg); return pico(rui(seg, 260, 2600, sem)*(.35 + .65*np.abs(np.sin(np.pi*13*t)))*negra(seg, .04, .10) + .6*pico(rui(seg, 70, 300, sem + 1))*negra(seg, .04, .1))
def cajita(s, d=1.1, v=.8): f = frec(nota(s)); return pico(mix(tin(f, d)*.8, marimba(f, d*.5, .7)*.5, tin(f*3.01, d*.3)*.10))*v          # cajita de música
def acorde_luz(ns, seg=1.2): return junto(*[(.03*i, campana(frec(nota(q)), seg, .7), .5) for i, q in enumerate(ns)], (0, coro(frec(nota(ns[0])), seg, .6, vocal='a')*.5, .5))
def aguja_(k=0): return pico(mix(tobogan(2600, 900, .10, 0, 5)*.4, np.concatenate([np.zeros(int(.09*SR)), mix(tin((1568, 1976)[k % 2], .4), madera(700, .07)*.7, pum(170, 80, .14, 1800)*.7)])))
def hilo(seg=.22): return pico(ras(seg, 3000)*np.linspace(.3, 1, int(seg*SR))[:len(ras(seg, 3000))])
def agujas_tejer(seg=1.4, hz=7.2): return junto(*[(i/hz, mix(madera(2300 + 420*(i % 2), .028), tin(3300 + 500*(i % 2), .05)*.3), .6 + .3*(i % 4 == 0)) for i in range(int(seg*hz))])
def rayo_(k=0): n, t = T(.42); return pico(mix(sen(barrido(.42, 1500, 380, .5))*np.exp(-t/.10)*.5, rui(.42, 900, 7000, 47 + k)*np.exp(-t/.09), acorde_luz(('A5', 'E6'), .5)[:n]*.5, pum(180, 70, .2, 2000)[:n]*.8))
def luna_sale(): return junto((0, cuenco(330, 1.6), .5), (0, tobogan(300, 900, .8, .01, 5), .25), (.25, destello(('E6', 'B6', 'E7')), .5))
def dardo(k=0): f = (880, 988, 1175, 1319, 1480, 1760)[k % 6]; return pico(mix(tobogan(f, f*1.9, .14, .01, 8)*.7, tin(f*2, .25)*.4, fuu(.10, 900, 4200)*.3))
def grillos(seg, sem=50):
    n = int(seg*SR); t = np.arange(n)/SR; x = np.zeros(n)
    for f, p, d, a in ((4150, 1.7, 0, 1), (4620, 2.3, .7, .7), (3880, 3.1, 1.3, .6)): g = ((t + d) % p < .42)*(.5 + .5*np.sign(np.sin(TA*23*t))); x += a*np.sin(TA*f*t)*paso_bajo(g.astype(float), 90)
    return pico(x + .9*pico(paso_banda(ruido(n, sem), 160, 700))*(.5 + .5*np.sin(TA*t/7.3)))


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    G = GOLPES.get(clip, [0]*12); baja_ = .62 if clip in GOLPES else .82; p = lambda x, t, v=.5, pan=0.0, rev=.20: Z.poner(np.asarray(x), t0 + t - ini, v*(baja_ if isinstance(x, Voz) else 1), pan, rev) if t >= ini else None
    if clip == 'Idle_loop': p(hmm(1.25, .5, 4), .5, .40); p(crias(.2), 1.1, .14, -.2); p(rrr(4, .06), 1.9, .20, .1); p(risa(3, 12), 2.5, .22, -.1); p(hmm(1.12, .6, 5), 3.3, .40); p(tin(2637, .6), 4.1, .10, -.2); p(clac(1), 4.5, .22, .1)
    if clip == 'Cuenta':
        [p(ella(w, .25, 'dice', 20 + i, 1.0 + .03*i), a - .04, .62) for i, (w, a) in enumerate(zip(('u-no', 'dos', 'tres', 'cua-tro', 'cin-co', 'seis'), (.55, .86, 1.17, 1.48, 1.79, 2.10)))]; [p(clac(i), a, .22, -.2) for i, a in enumerate((.55, .86, 1.17, 1.48, 1.79, 2.10))]; [p(nene('i', .10, 'dice', 30 + i, 1 + .06*i), a + .10, .18, -.3) for i, a in enumerate((.55, .86, 1.17, 1.48, 2.10))]
        p(ella('¿y sie-te?', .62, 'grita', 27, 1.12), 2.44, .95); p(retumba(.8), 2.45, .22); p(pasitos(1.2, 13), 2.55, .34); [p(fuu(.2, 300, 1500), a, .24, q) for a, q in ((2.6, .3), (3.1, -.3))]; p(ella('¿sie-te?', .42, 'pregunta', 28, 1.1), 3.22, .62); p(nene('a-quí', .34, 'grita', 40), 4.08, .66); p(ella('ay', .42, 'dulce', 29), 4.34, .46); [p(pop(600 + 80*i, .05), a, .22) for i, a in enumerate((4.05, 4.38, 4.66))]; p(risa(3, 15), 4.72, .26)
    if clip == 'Teje':
        p(agujas_tejer(1.7), .45, .46, .1); p(ella('se va a res-friar', .95, 'dulce', 31, .92), .74, .58); p(hmm(1.2, .4, 6), 1.8, .30); p(fuu(.3, 300, 1200), 2.2, .26); p(pop(500, .10), 2.60, .36); p(nene('ay', .22, 'grita', 42, .9), 2.66, .38); p(muac(), 2.86, .40); p(ella('lin-do', .36, 'dulce', 32, 1.05), 3.02, .36); p(nene('pi-ca', .32, 'grita', 43), 3.54, .66); p(tobogan(500, 1500, .30, .01, 8), 3.62, .20, -.2); p(puf(1), 4.05, .20, -.3); p(ella('oh', .30, 'dice', 33, .9), 4.08, .40)
    if clip == 'Limpia': p(pop(420, .08), .55, .30); p(nene('no no no', .5, 'grita', 44, .95), .62, .46); p(pico(mix(besito(), rui(.10, 2600, 8000, 51)*negra(.1, .02, .05))), 1.05, .44); p(ella('quie-to u-na man-chi-ta', 1.05, 'dulce', 34, .95), 1.12, .56, -.1); [p(ras(.12, 2100 + 200*(i % 2)), 1.42 + .125*i, .32, .1) for i in range(8)]; [p(nene('i', .09, 'grita', 45 + i, 1.1), 1.5 + .25*i, .16) for i in range(4)]; p(destello(), 2.62, .34, .1); p(risa(3, 18), 2.95, .30); p(muac(), 3.1, .26)
    if clip == 'Arrulla':
        [p(ella(w, d, 'canta', 60 + i, f), a, .40) for i, (w, a, d, f) in enumerate((('a', .55, .42, 1.09), ('rro', .98, .30, 1.30), ('rró', 1.30, .62, 1.09), ('mis', 2.02, .34, .97), ('sie', 2.38, .34, .865), ('te', 2.74, .62, .97)))]; [p(cajita(s, .9), a, .24, .2, .4) for s, a in (('E5', .5), ('G5', 1.0), ('E5', 1.5), ('D5', 2.0), ('C5', 2.4), ('D5', 2.75))]; p(nene('ah', .6, 'dulce', 47, .7), 3.0, .16, -.2)
    if clip == 'Duerme_loop':
        for a in (0.0, 2.0): p(pico(AS.ronquido()[:int(.9*SR)]*np.hanning(int(.9*SR))), a + .05, .30); p(habla(.8, [(0, FP*.8), (1, FP*.62)], [(0, 'm'), (1, 'u')], aire=.7, talla=1.1, sem=61), a + 1.0, .22)
        p(tobogan(500, 760, .2, 0, 5), 1.62, .16); [p(pop(900, .03), a, .20) for a in (2.30, 2.42, 3.3)]; p(tin(2093, .5), 1.55, .14)
    if clip == 'Caminar_loop': [p(pasitos(.96, 8.3, 3*i), .96*i, .60) for i in range(3)]; [p(clac(i), .24 + .48*i, .20, .1) for i in range(6)]; p(hmm(1.2, .5, 7), .6, .24); p(pico(sum(tin(f, .10)*.5 for f in (3100, 3900, 4700))), .5, .08); p(pico(sum(tin(f, .10)*.5 for f in (3300, 4100, 4500))), 1.46, .08)
    if clip == 'Correr_loop': [p(pasitos(.92, 17.4, 5*i), .92*i, .80) for i in range(2)]; [p(clac(i), .23*i, .16) for i in range(8)]; p(nenes('ie', .8, 'grita', 62, 4), .3, .30); p(viento(1.7, 400, 2200, 1.4), 0, .16)
    if clip == 'Te_vio': p(pop(620, .10), .08, .34); p(ella('ni-ños a-trás', .52, 'grita', 35, 1.05), .13, .95); p(nenes('ah', .3, 'grita', 63, 5), .22, .30, -.1); p(fuu(.2, 300, 1500), .56, .24); p(ras(.24, 900), .84, .34); p(corcho_pop(), 1.12, 1.10, .05, .3); p(gota(1), 1.24, .30); p(rrr(6, .05), 1.42, .48, .1); p(taiko(1.0), 1.55, .40); p(ella('m', .3, 'dice', 36, .8), 1.62, .40)
    if clip == 'Burla': [p(ella('no', .22, 'grita', 37 + i, .92 - .03*i), a, .72) for i, a in enumerate((.42, .84))]; p(ella('y no', .44, 'grita', 40, .96), 1.24, .85); [p(nenes('no', .15, 'grita', 64 + i, 4), a, .30, -.2) for i, a in enumerate((.60, 1.02, 1.56, 1.8))]; [p(clac(i), .4 + .242*i, .26, .2) for i in range(8)]; p(rrr(4, .05), 2.2, .34, .1)
    if clip == 'Pinzazos': [p(fuu(.14, 400, 2200), a - .12, .34) for a in G[:2]]; [p(clac(i, .8), a, .85, (.1, -.1)[i]) for i, a in enumerate(G[:2])]; [p(golpe(i), a, .55) for i, a in enumerate(G[:2])]; [p(eh(41 + i), a - .04, .44) for i, a in enumerate(G[:2])]; p(acorde_luz(('E5', 'B5'), .6), 1.0, .30); p(ella('clac', .30, 'grita', 43, 1.08), G[2] - .06, .75); p(CLAC(), G[2], 1.15, 0, .3); p(golpazo(1.1), G[2], .55); p(cae(.5, 480, 1300), G[2] + .14, .16, .3); p(tumbo(), G[2] + 1.12, .40, .4)
    if clip == 'Aguijonazos':
        for i, a in enumerate(G): p(fuu(.12, 500 + 100*i, 3200), a - .11, .44); p(golpe(i), a, .66 + .08*i); p(picada(i), a - .02, .55); p(clac(i, .9), a, .20); p(eh(44 + i, .16), a - .05, .34)
        p(gota(0), G[0] + .22, .26); p(gota(2), G[1] + .22, .26); p(plaf(1), G[2] + .01, .95); p(golpazo(1.2), G[2], .55); p(burbujas(.8), G[2] + .12, .50); p(tobogan(420, 180, .5, .06, 7), 1.80, .18, .2); p(tumbo(1), 2.36, .46, .3)
    if clip == 'Agarra_y_pican':
        p(rrr(5, .06), .14, .40); p(ella('quie-to', .30, 'grita', 47, 1.02), G[0] - .06, .80); p(clac(0, .7), G[0], .75); p(golpe(1), G[0], .60); p(palito(.9, 12), G[0] + .1, .22, .2)
        for i, a in enumerate(G[1:]): p(tobogan(500 + 60*i, 1100 + 80*i, .20, .01, 8), a - .30, .12); p(picada(i), a - .02, .70, .1); p(nene('pi' if i % 2 == 0 else 'ca', .13, 'grita', 48 + i, 1 + .07*(i % 3)), a - .02, .50, .1)
        p(risa(5, 21), 1.78, .40); p(crias(.5), 1.74, .24); p(tumbo(), 1.98, .40, .2); p(ella('bien', .30, 'dulce', 49), 2.16, .36)
    if clip == 'Chancla':
        p(ras(.12, 1600), .30, .34); p(fuu(.2, 200, 1100), .40, .26); p(ella('la chan-cla', .52, 'grita', 50, 1.16), .69, 1.0); p(gira(1.0, 11), .73, .66, .1); p(chancletazo(0), G[0], 1.05, .1, .25); p(golpazo(1.4), G[0], .40); p(palito(.4, 16), G[0] + .02, .24, .2); p(chancletazo(1), G[1], 1.10, .1, .25); p(golpe(2), G[1], .50); p(clac(1, .9), 1.72, .60); p(tumbo(1), 1.76, .44, .2); p(ras(.10, 1500), 2.0, .30); p(hmm(1.2, .3, 8), 2.08, .40)
    if clip == 'Estampida':
        [p(pasito(i), .12 + .10*i, .50) for i in range(5)]; p(ella('a un la-do', .55, 'grita', 52, 1.06), .60, .72); p(pasitos(.70, 27), .68, 1.0); p(retumba(.7), .68, .44); p(nenes('ie', .7, 'grita', 66, 5), .74, .36); p(golpazo(.9), G[0], 1.05, .1, .3); p(golpe(0), G[0], .60); p(cae(.6, 480, 1400), G[0] + .04, .16, .3); p(ras(.35, 800), 1.26, .60); p(tumbo(1), G[0] + 1.0, .42, .4); p(pasitos(.85, 9), 1.62, .34)
    if clip == 'Coletazo': p(hmm(1.3, .3, 9), .15, .40); p(tobogan(180, 420, .4, .01, 5), .18, .16); p(fuu(.45, 260, 2400, .6), .58, .95, 0, .25); p(ella('fue-ra', .36, 'grita', 54, 1.05), .60, .70); p(golpe(1), .79, .75, .2); p(golpazo(1.0), G[0], .95, 0, .3); p(cachetada(), G[0], .60); p(cae(.5, 500, 1300), G[0] + .03, .16, -.2); p(tumbo(), 1.64, .36, .4); p(tumbo(1), 1.70, .36, -.1); p(pasitos(.4, 10), 1.1, .30)
    if clip == 'Lanzame_mama':
        p(crias(.2), .28, .26); p(nene('lán-za-me ma-má', .62, 'grita', 55, 1.02), .42, .80); p(AS.estira(.42, 140, 360), .52, .30); p(ella('no', .62, 'grita', 56, 1.20), 1.00, .70); p(AS.boing(180, 620, .22), .98, .60); p(fuu(.4, 500, 3600), .99, .44, .1); p(nene('iu-ju', .5, 'grita', 57, 1.2), 1.04, .66, .1); p(golpazo(.8), G[0], 1.10, .1, .32); p(crac(.8), G[0], .40); p(tobogan(500, 1300, .5, .01, 8), G[0] + .18, .20); p(risa(4, 24), 1.86, .40); p(ella('ay ay ay', .44, 'dice', 58, 1.25), 1.78, .56); p(pop(480, .09), 2.22, .44); p(muac(), 2.36, .55); p(muac(), 2.64, .45); p(ella('mi ni-ño', .5, 'dulce', 59), 2.72, .44)
    if clip == 'Por_abajo':
        p(cava(.46), .16, .85); p(puf(2), .32, .50); p(corcho_pone(), .56, .34); p(retumba(1.0), .70, .55, .1); p(cava(.9, 52), .78, .44, .1); [p(clac(0, .5), .95 + q, .20) for q in (0, .22, .40, .54, .64)]; [p(taiko(.8, .3), a, .34 + .05*i) for i, a in enumerate((.90, 1.15, 1.35, 1.50, 1.61))]; p(palito(.6, 14), 1.06, .24, .2); p(ella('a-já', .42, 'grita', 60, 1.10), G[0] - .04, .85); p(golpazo(.75), G[0], 1.15, .1, .32); p(crac(.7), G[0], .60); p(corcho_pop(), G[0] + .02, .60); p(cae(.8, 460, 1600), G[0] + .05, .18, .3); p(tumba(1.1), G[0] + .46, .60); p(tumbo(), 2.90, .42, .4); p(pasitos(.6, 10), 2.42, .34)
    if clip == 'Lluvia_de_veneno':
        p(hmm(1.5, .36, 10), .14, .40); p(pico(mix(rui(.46, 700, 4600, 53)*negra(.46, .03, .08), tobogan(260, 900, .46, .02, 9)*.4)), .52, .66); p(ella('a-gua', .34, 'grita', 61, 1.0), .56, .40); [p(tobogan(2000 - 150*i, 600, .30, 0, 5), a - .30, .16, .1*i) for i, a in enumerate(G)]; [p(plaf(i), a, .95, (.0, .3, .2)[i], .25) for i, a in enumerate(G)]; [p(golpe(i), a, .40) for i, a in enumerate(G[:2])]; p(burbujas(1.1), 1.5, .52, .1); p(pop(500, .08), 1.02, .24, .2); p(nene('la la', .4, 'dulce', 67, 1.0), 1.86, .0); [p(tumbo(i), a, .38, .1) for i, a in enumerate((2.44, 2.72))]
    if clip == 'Cancion_de_cuna':
        [p(ella(w, d, 'canta', 70 + i, f), a, .60) for i, (w, a, d, f) in enumerate((('duér', .42, .32, 1.09), ('me', .74, .26, 1.30), ('te', 1.00, .34, 1.09), ('ya', 1.36, .80, .97)))]; [p(cajita(s, 1.0), .36 + .17*i, .34, .2*math.sin(i), .45) for i, s in enumerate(('E5', 'G5', 'C6', 'G5', 'E5', 'G5', 'D5', 'G5', 'B5', 'G5', 'C5', 'E5', 'G5', 'E5'))]; p(destello(('G6', 'E6', 'C6')), G[0], .34, .1, .5); p(cuenco(262, 1.4), G[0], .30, 0, .5); p(tumbo(), G[0] + .32, .26, .2); p(pico(AS.ronquido()[:int(.7*SR)]*np.hanning(int(.7*SR))), 1.45, .34, .2); p(pop(700, .06), 2.17, .40, .2); p(palito(.3, 14), 2.5, .20, .2)
    if clip == 'Brillo_de_luna': p(luna_sale(), .18, .48, 0, .5); p(ella('a', .5, 'canta', 74, 1.6), .5, .24, 0, .5); [p(junto(*[(.07*i, tin(1319 + 60*i, .10), .5) for i in range(5)]), a - .46, .22) for a in G]; [p(rayo_(i), a, 1.10, 0, .45) for i, a in enumerate(G)]; [p(golpazo(1.2), a, .40) for a in G]; [p(eh(75 + i, .24, 1.7), a - .04, .50) for i, a in enumerate(G)]; p(golpe(0), G[0], .60); p(cae(.5, 500, 1300), G[0] + .03, .15, .2); p(pop(520, .07), 1.42, .26, .2); p(tumbo(), 2.15, .36, .3); p(cuenco(247, 1.4), 1.9, .26, 0, .5)
    if clip == 'Ovillo': p(ras(.14, 2400), .10, .30); p(junto(*[(.055*i, fuu(.09, 400 + 40*i, 1900 + 120*i), .6) for i in range(9)]), .16, .55); p(ella('to-ma', .34, 'grita', 77, 1.08), .78, .80); p(fuu(.24, 240, 1500), .80, .46); p(tumba(1.3), .97, .60); p(rueda(1.3, .9, 54), .98, .55, .1); p(golpazo(1.0), G[0], .95, .1, .3); p(AS.boing(140, 340, .24), G[0] + .01, .40); p(nenes('ie', .5, 'grita', 68, 4), 1.24, .30); p(tumbo(1), 2.46, .40, .4)
    if clip == 'Punto_cruz':
        p(junto((0, tin(2349, .4), .7), (.05, tin(2960, .4), .7)), .28, .44); p(fuu(.2, 900, 4200), .30, .26)
        for i, a in enumerate(G): p(aguja_(i), a - .09, .80 + .1*(i == 3), (.15, -.1, .15, .1)[i], .3); p(hilo(.18), a + .05, .30); i < 3 and p(pop(460 + 50*i, .07), a + .08, .28, .1); p(cajita(('A5', 'C6', 'E6', 'A6')[i], .8), a, .34, 0, .4)
        p(golpazo(1.0), G[3], .80, .1, .3); p(ella('y nu-do', .48, 'grita', 78, .96), G[3] - .12, .66); p(palito(.5, 13), 2.0, .20, .2); p(tobogan(500, 1000, .2, .01, 8), 2.74, .18, .2)
    if clip == 'Todos_adentro':
        p(ella('to-dos a-den-tro', .58, 'grita', 80, 1.10), .10, 1.0); p(nenes('ah', .3, 'grita', 69, 5), .30, .34, -.1); p(crias(.3), .28, .26); p(acorde_luz(('C5', 'G5', 'E6'), 1.2), .50, .55, 0, .45); p(pop(300, .14), .56, .34); p(pasitos(.5, 12), .40, .18, .3); p(AS.boing(200, 560, .20), .92, .60, .2); p(tin(1760, .5), .92, .40, .2, .4); p(tumbo(), 1.26, .24, .2); p(tobogan(200, 700, .5, .01, 6), 1.16, .20); p(golpazo(.85), G[0], 1.10, 0, .35); p(rayo_(1), G[0], .60, 0, .4); p(nenes('fue-ra', .4, 'grita', 72, 6), G[0] - .02, .56); p(cae(.6, 480, 1400), G[0] + .04, .16, .3); p(tumbo(1), G[0] + 1.0, .38, .5)
    if clip == 'Siete_colas':
        p(ella('a-ho-ra ni-ños', .50, 'grita', 82, 1.04), .30, .58); p(junto(*[(.05*i, tin(1400 + 150*i, .10), .5) for i in range(6)]), .30, .24)
        for i, a in enumerate(G): p(dardo(i), a - .22, .56, -.1); p(nene('pi', .09, 'grita', 84 + i, .9 + .08*i), a - .22, .34, -.2); p(golpe(i), a, .62, .1); p(cajita(('C6', 'D6', 'E6', 'G6', 'A6', 'C7')[i], .5), a, .36, .1, .35)
        p(tobogan(900, 300, .6, .05, 6), 1.02, .20, -.4); p(pico(AS.ronquido()[:int(.5*SR)]*np.hanning(int(.5*SR))), 1.28, .22, -.3); p(ella('bra-vo', .42, 'dulce', 83, 1.1), 1.70, .52); p(tumbo(), 2.05, .42, .2); p(risa(4, 27), 2.1, .30, -.2)
    if clip == 'Hasta_tres':
        for i, (a, w) in enumerate(((.42, 'u-no'), (.96, 'dos'), (1.50, 'tres'))): p(ella(w, .34 + .08*i, 'grita', 86 + i, .92 + .10*i), a - .05, .50 + .06*i); p(campana(frec(nota(('A4', 'C5', 'E5')[i])), 1.2, .9), a, .60, 0, .5); p(taiko(.9 - .08*i, .7), a, .60); p(nenes(w, .3, 'grita', 90 + i, 4), a + .10, .22, -.2)
        p(retumba(.6), 1.98, .30); p(tobogan(1800, 300, .40, .01, 5), 1.93, .20); p(palito(.4, 16), 1.9, .16, .2); p(golpazo(.55), G[0], 1.60, 0, .45); p(rui(.45, 380, 3600, 71)*baja(int(.45*SR), .09), G[0], 1.1, 0, .4); p(CLAC(), G[0], .60); p(crac(.5), G[0], .80); p(tumba(.8), G[0] + .02, .90); p(rui(.7, 300, 3200, 56)*baja(int(.7*SR), .16), G[0], .70); p(acorde_luz(('A4', 'E5', 'A5'), 1.6), G[0] + .02, .40, 0, .5); p(nenes('bra-vo', .5, 'grita', 93, 6), G[0] + .35, .40, -.1); p(tobogan(400, 900, .3, .01, 6), 3.30, .16, .2)
    if clip == 'Rabieta':
        p(ella('y', .14, 'dice', 95, 1.2), .10, .60); p(ella('¿y sie-te?', .74, 'grita', 96, 1.24), .22, 1.10, 0, .3); p(retumba(1.0), .22, .40); p(pasitos(.8, 15), .30, .30); p(nenes('ah', .3, 'grita', 97, 4), .30, .20, -.2)
        for i, a in enumerate(G): p(ella('a', .38, 'grita', 98 + i, 1.0 + .12*i), a - .32, .66 + .10*i); p(fuu(.2, 200, 1500), a - .16, .40); p(golpazo(1.05 - .16*i), a, 1.0 + .12*i, 0, .35); p(crac(.9 - .15*i), a, .40 + .1*i); p(taiko(.85 - .07*i, .9), a, .60); p(clac(0, .6), a, .40)
        p(cae(.6, 460, 1500), G[2] + .16, .18, .4); p(nene('a-quí', .32, 'dulce', 101, 1.05), 2.78, .74, 0, .3); p(ella('oh', .24, 'dice', 102, 1.1), 3.12, .50); p(tumbo(1), 3.62, .26, .5); p(ella('ay mi a-mor', .72, 'dulce', 103, 1.0), 3.52, .66); p(muac(), 4.24, .40); p(risa(3, 30), 4.36, .30)
    if clip == 'Golpe_fuerte': p(golpazo(1.0), .02, .95, 0, .3); p(ella('ay', .34, 'grita', 104, 1.12), .06, .80); p(ras(.3, 900), .06, .40); p(nenes('ma-má', .36, 'grita', 105, 5), .30, .40, -.1); p(rrr(4, .05), .92, .36)
    if clip == 'Celebra': p(fuu(.4, 200, 1200), .40, .34); p(fuu(.36, 260, 1600), .84, .44, .1); p(puf(3), 1.13, .50, .1); p(ella('ya ya', .60, 'dulce', 106, .9), 1.46, .60); p(ella('a dor-mir', .70, 'dulce', 107, .86), 2.12, .56); [p(pico(mix(pum(150, 90, .08, 900), rui(.08, 400, 2200, 57)*baja(int(.08*SR), .02))), 1.42 + .294*i, .36, .1) for i in range(4)]; p(risa(4, 33), 1.6, .20, -.2); p(corcho_pone(), 3.22, .30); p(pasitos(.6, 7), 3.24, .30)
    if clip == 'Se_calma': p(hmm(1.1, .3, 11), .12, .36); p(corcho_pone(), .92, .62); p(ella('¿es-tán to-dos?', .66, 'pregunta', 108, .92), 1.22, .60); p(nenes('sí', .24, 'grita', 109, 6), 1.96, .34, -.1)
    if clip == 'Muerte':
        p(golpazo(1.0), .04, .85, 0, .3); p(ella('uh', .4, 'dice', 110, 1.0), .08, .60); p(pasitos(.5, 5), .42, .34); p(ella('pór-ten-se bien', .95, 'dulce', 111, .84), 1.02, .62, 0, .3); p(puf(1), 1.72, .34); p(suspiro(.9, 58), 1.95, .40, 0, .35); [p(pop(420 + 50*i, .06), 2.0 + .09*i, .16, -.1) for i in range(6)]; p(crias(.9, 18), 2.55, .24); p(pop(520, .06), 2.72, .22); p(crias(.8, 20), 3.25, .20, .2); p(fuu(.5, 200, 1000), 3.6, .26); p(puf(2), 4.18, .20); p(corcho_pone(), 4.55, .55, .2); p(nene('bue-nas no-ches ma-má', 1.15, 'dulce', 112, .92), 5.36, .66, .1, .35); p(suspiro(.8, 59), 6.7, .20, 0, .35)


# ------------------------------------------------------------------------------ la canción de cuna, y la misma idea cuando pelea
CUN = [[('E5', 0, 2), ('G5', 2, 1)], [('E5', 0, 2), ('D5', 2, 1)], [('C5', 0, 2), ('E5', 2, 1)], [('D5', 0, 3)], [('F5', 0, 2), ('A5', 2, 1)], [('G5', 0, 2), ('E5', 2, 1)], [('D5', 0, 1), ('E5', 1, 1), ('B4', 2, 1)], [('C5', 0, 3)]]
AC = [('C3', 'G3', 'E4'), ('C3', 'G3', 'E4'), ('A2', 'E3', 'C4'), ('G2', 'D3', 'B3'), ('F2', 'C3', 'A3'), ('C3', 'G3', 'E4'), ('G2', 'D3', 'B3'), ('C3', 'G3', 'E4')]
PEL = [[('A5', 0, 1.5), ('C6', 1.5, .5), ('A5', 2, 1), ('G5', 3, 1)], [('G5', 0, 1), ('F5', 1, .5), ('G5', 1.5, .5), ('D5', 2, 2)], [('F5', 0, 1.5), ('A5', 1.5, .5), ('F5', 2, 1), ('E5', 3, 1)], [('E5', 0, 1), ('F5', 1, .5), ('E5', 1.5, .5), ('G#5', 2, 2)],
       [('A5', 0, 1), ('B5', 1, .5), ('C6', 1.5, .5), ('E6', 2, 2)], [('D6', 0, 1.5), ('B5', 1.5, .5), ('G5', 2, 2)], [('C6', 0, 1), ('A5', 1, 1), ('F5', 2, 1), ('A5', 3, 1)], [('G#5', 0, 1), ('B5', 1, 1), ('E5', 2, 2)]]
BP = [('A2', (0, 3, 7)), ('G2', (0, 4, 7)), ('F2', (0, 4, 7)), ('E2', (0, 4, 7))]*2          # la cadencia andaluza
CAS = [(0, 1.0), (.75, .5), (1, .8), (1.5, .6), (2, 1.0), (2.5, .5), (2.75, .5), (3, .8), (3.5, .6), (3.75, .4)]
def tema(M, t0, t1, tipo, vol, desde=0, frena=0.0):
    """tipo: cuna (cajita de música y cuerda), paseo (pizzicato) o pelea (castañuelas, palmas, guitarra, cuerdas y metales). frena: la cajita se queda sin cuerda."""
    P = {'cuna': .46, 'paseo': .30, 'pelea': .27}[tipo]; pulsos = 4 if tipo == 'pelea' else 3; k = desde; b = t0
    while b + pulsos*P < t1 + .02:
        c = k % 8; Pk = P*(1 + frena*(k - desde)); q = lambda x, a, v, pan=0.0, rev=.25: M.poner(x, b + a*Pk, v*vol, pan, rev) if b + a*Pk < t1 - .05 else None; corta = lambda d, a: max(.08, min(d*Pk, t1 - b - a*Pk + .05))
        if tipo == 'cuna': [q(cajita(s, 1.0), a, .20, -.2, .45) for a, s in ((0, AC[c][1]), (1, AC[c][2]), (2, AC[c][1]))]; q(cuerdas(frec(nota(AC[c][0]) + 12), corta(3, 0), .45), 0, .16, .1, .4); [q(cajita(s, 1.5), a, .46, .1, .45) for s, a, d in CUN[c]]
        if tipo == 'paseo': q(pizz(frec(nota(AC[c][0])), .4, .9), 0, .44); [q(pizz(frec(nota(s)), .25, .7), a, .26, -.2) for a, s in ((1, AC[c][2]), (2, AC[c][1]))]; [q(clac(int(a)), a, .16, .3) for a in (1, 2)]; [(q(clarinete(frec(nota(s)), corta(d, a)*.8, .6), a, .30, .2, .3), q(marimba(frec(nota(s)), .3, .7), a, .26, -.1)) for s, a, d in CUN[c]]
        if tipo == 'pelea':
            [q(clac(i), a, .34*v, .35) for i, (a, v) in enumerate(CAS)]; [q(aplauso(.8), a, .22, -.3) for a in (1, 2.5, 3)]; [q(taiko((.85, 1.1)[a > 0], .45), a, .50) for a in (0, 1.5, 2)]; r_, ac = nota(BP[c][0]), BP[c][1]
            q(bajo(frec(r_), corta(1.4, 0), .9), 0, .44); q(bajo(frec(r_ + 7), corta(1, 2), .8), 2, .34)
            for a in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5): [q(punteo(frec(r_ + 24 + x), .30, .8), a + .03*j, .13 + .05*(a in (0, 1.5, 3)), -.35) for j, x in enumerate(ac)]
            [q(cuerdas(frec(r_ + 24 + x), .13, .9, corto=True), a, .16, -.2) for a, x in ((0, 0), (1, ac[1]), (1.5, ac[2]), (2, 12), (3, ac[2]))]
            for s, a, d in PEL[c]: f = frec(nota(s)); x = corta(d, a); q(cuerdas(f, x, .8), a, .30, .15, .35); q(punteo(f, x*1.2, 1.0), a, .40, -.1, .25); c >= 4 and q(metal(f/2, x, .7), a, .22, .3, .3)
        b += pulsos*Pk; k += 1

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(grillos(total + .3), 0, .055, 0, .2)
    for a, b, tipo, v, k in ((.25, s('Cuenta', 2.35), 'cuna', .62, 0), (s('Cuenta', 4.1), s('Arrulla', .2), 'cuna', .46, 4), (s('Arrulla', 3.4), s('Duerme_loop', 4.0), 'cuna', .44, 6), (s('Caminar_loop'), s('Correr_loop'), 'paseo', .66, 0), (s('Correr_loop'), s('Te_vio', .05), 'pelea', .46, 0), (s('Te_vio', 1.55), s('Pinzazos'), 'pelea', .40, 2),
                             (s('Pinzazos'), s('Cancion_de_cuna', .1), 'pelea', .56, 0), (s('Cancion_de_cuna', 2.3), s('Hasta_tres', .1), 'pelea', .52, 4), (s('Golpe_fuerte', .1), s('Golpe_fuerte', 1.8), 'pelea', .40, 0), (s('Celebra', .9), s('Se_calma', 2.3), 'cuna', .44, 0)): tema(M, a, b, tipo, v, k)
    tema(M, s('Muerte', 2.2), total - .2, 'cuna', .60, 4, .16)
    [M.poner(cuerdas(frec(nota(q)), 2.2, .5), s('Muerte', a), .16, (-.2, .2)[j], .5) for a, L in ((1.0, ('A3', 'E4')),) for j, q in enumerate(L)]
    ir = respuesta_sala(1.6, .42, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); x = sfx*.95 + mus*du*.84; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2)          # lo que quedó bajito sube hasta 7 dB
    x = x*np.minimum(1, (total - t)/.8).clip(0, 1); return dominar(paso_alto(x, 32), -17.3, .84)

def junta(salida, crf='30'):
    import escorpiona_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=0.69:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/escorpiona_*.ogg y su volumen en indice.json
class Corrido:
    """Una mezcla que adelanta o atrasa lo que le ponen: `va` lleva del segundo de la animación al del juego (None = eso no suena)."""
    def __init__(s, Z, va): s.Z, s.va = Z, va
    def poner(s, x, t, v=1.0, pan=0.0, rev=.2): t = s.va(t); t is not None and s.Z.poner(x, t, v, pan*.6, rev*.55)

CONTACTO = .341          # a cuántos segundos del aviso llega su golpe normal (0,62 x 0,55): igual que contacto_voz en escorpiona_sobreprotectora.gd
def _golpes_de_siempre(Z, n):
    p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO
    if n in ('escorpiona_pinza', 'escorpiona_zurda'): k = int(n == 'escorpiona_zurda'); p(rrr(2, .05), .02, .16); p(fuu(.15, 420, 2300), c - .14, .40); p(clac(k, .8), c, .95); p(golpe(k), c, .60); p(eh(41 + k), c - .04, .22)
    if n == 'escorpiona_picada': p(tobogan(300, 620, .18, .01, 5), .05, .14); p(fuu(.12, 560, 3400), c - .11, .46); p(picada(1), c - .02, .75); p(golpe(1), c, .70); p(gota(1), c + .20, .22); p(eh(45, .16), c - .05, .20)
    if n == 'escorpiona_tenaza': p(rrr(4, .05), .02, .22); p(fuu(.16, 300, 1900), c - .14, .44); p(clac(0, .62), c, .90); p(clac(1, .70), c + .012, .70); p(golpazo(1.3), c, .45); p(golpe(2), c, .55); p(hmm(1.2, .22, 9), .06, .24)

R_MUERTE = 1.2
# nombre -> (clip, segundos, cómo se corre, a cuánto tiene que sonar en LUFS). Los golpes grandes, como los del búho; las gracias, bajito
JUEGO = {**{'escorpiona_' + n: (c, d, None, v) for n, c, d, v in (('pinzazos', 'Pinzazos', 2.1, -22), ('aguijonazos', 'Aguijonazos', 2.5, -22), ('agarra', 'Agarra_y_pican', 2.9, -22), ('chancla', 'Chancla', 2.3, -21.5), ('estampida', 'Estampida', 2.6, -21.5), ('coletazo', 'Coletazo', 2.0, -21.5),
           ('lanzame', 'Lanzame_mama', 3.2, -21.5), ('por_abajo', 'Por_abajo', 3.3, -21.5), ('lluvia', 'Lluvia_de_veneno', 2.9, -22), ('cuna', 'Cancion_de_cuna', 3.2, -23), ('brillo', 'Brillo_de_luna', 3.0, -22), ('ovillo', 'Ovillo', 2.7, -22), ('punto_cruz', 'Punto_cruz', 2.9, -22),
           ('todos_adentro', 'Todos_adentro', 2.9, -22), ('siete_colas', 'Siete_colas', 2.7, -22), ('hasta_tres', 'Hasta_tres', 3.8, -20.5), ('rabieta', 'Rabieta', 4.7, -20.5), ('te_vio', 'Te_vio', 1.9, -23), ('burla', 'Burla', 2.6, -26), ('celebra', 'Celebra', 4.1, -26), ('se_calma', 'Se_calma', 2.4, -28),
           ('cuenta', 'Cuenta', 5.4, -31), ('teje', 'Teje', 4.9, -33), ('limpia', 'Limpia', 3.8, -33), ('arrulla', 'Arrulla', 4.0, -33), ('siesta', 'Duerme_loop', 4.0, -36))},
         'escorpiona_muere': ('Muerte', 5.2, lambda t: t/R_MUERTE if t < 6.0 else None, -23), 'escorpiona_pinza': (None, .8, None, -23.5), 'escorpiona_zurda': (None, .8, None, -23.5), 'escorpiona_picada': (None, .85, None, -23.5), 'escorpiona_tenaza': (None, .85, None, -23),
         'escorpiona_herida_1': (lambda Z: (Z.poner(ella('ay', .26, 'grita', 104, 1.10), 0, .8), Z.poner(clac(1), .02, .3)), .45, None, -25.5), 'escorpiona_herida_2': (lambda Z: (Z.poner(ella('uf', .24, 'grita', 106, 1.0), 0, .8), Z.poner(nene('ay', .16, 'grita', 42), .14, .3)), .45, None, -25.5),
         'escorpiona_herida_3': (lambda Z: (Z.poner(eh(43, .22, 1.7), 0, .8), Z.poner(rrr(3, .05), .06, .3)), .45, None, -25.5),
         'escorpiona_paso': (lambda Z: (Z.poner(pasitos(.36, 15, 3), 0, .9), Z.poner(clac(2), .20, .14)), .42, None, -36)}

def _lufs(ruta):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s*(-?[\d.]+) LUFS', o)[-1])

def para_el_juego(solo=()):
    import json
    base = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); ir = respuesta_sala(1.0, .42, 9); vol = {}
    for n, (clip, seg, va, meta) in JUEGO.items():
        if solo and n not in solo: continue
        Z = Mezcla(seg + .5, False); W = Corrido(Z, va or (lambda t: t))
        if callable(clip): clip(W)
        elif clip: efectos(W, clip, 0.0, seg)
        else: _golpes_de_siempre(W, n)
        x = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.8).mean(0); x = paso_alto(x, 38)[:int(seg*SR)]; f = min(int(.12*SR), len(x)//3); x[-f:] *= np.linspace(1, 0, f)**1.5
        if clip not in ('Teje', 'Limpia', 'Arrulla'): r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)          # lo bajito sube un poco: en el teléfono no se oiría
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(base, n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{n:26s} {len(x)/SR:5.2f} s  {l:6.1f} LUFS  {vol[n]:6.1f} dB', flush=True)
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(sys.argv[2:])
    elif sys.argv[1:2] == ['pista']: import escorpiona_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) if re.fullmatch(r'-?[\d.]+', q) else q for q in sys.argv[4:]])*.8, sys.argv[2])
