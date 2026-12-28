"""Sonido del video del Escorpión pistolero: Siete Tiros (un barítono ronco que habla poco, por sílabas), Rulo (un matojo que cree que es perro: ladra,
gime y aúlla), los tiros con su eco de cañón, las espuelas, el tambor del revólver, el lazo, la dinamita y el sol.

La música es propia: un silbido y una guitarra para la calle vacía; de noche, la misma idea hecha milonga en la armónica; y cuando pelea, al galope, con
bombo, metales y coro. El reloj y el final tocan la canción de cuna de Doña Ponzoña: es de ella el retrato.

Uso: python3 herramientas/pistolero_sonido.py pista salida.wav
     python3 herramientas/pistolero_sonido.py efecto salida.wav nombre [args]
     python3 herramientas/pistolero_sonido.py --juego [nombres]          los del juego: juego/audio/efectos/pistolero_*.ogg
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
from pistolero_ataques import GOLPES
TA = 2*math.pi; FP, FR = 122.0, 330.0          # el tono de él y el de Rulo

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
def el(txt, seg, forma='dice', sem=1, f=1.0):
    """Él: grave y ronco, con otra voz una octava abajo. Se corta bajo 180 Hz para que en el teléfono se le entienda."""
    x = frase(txt, seg, FP*f, forma, .90, sem, .16, .30); b = frase(txt, seg, FP*f*1.008, forma, .84, sem + 3, .10, .40); return pico(paso_alto(x + .45*b, 150)).view(Voz)
def quejido(seg=.35, sem=5, f=1.0, a='u', b='o'): return pico(paso_alto(habla(seg, [(0, FP*1.7*f), (.3, FP*1.5*f), (1, FP*.9*f)], [(0, a), (1, b)], aire=.25, ronco=.7, talla=.90, sem=sem), 150)).view(Voz)
def hum_(sube=1.15, seg=.42, sem=3): return pico(paso_alto(habla(seg, [(0, FP), (.5, FP*sube), (1, FP*(.85 + .3*(sube - 1)))], [(0, 'm'), (1, 'm')], aire=.12, ronco=.35, talla=.90, sem=sem), 140)).view(Voz)
def risa_(k=5, sem=9, f=1.0): return junto(*[(.139*i, habla(.12, [(0, FP*(1.9 - .10*i)*f), (1, FP*(1.35 - .06*i)*f)], [(0, 'a'), (1, 'a')], aire=.4, sopla=.8, ronco=.5, talla=.92, sem=sem + i), .85 - .06*i) for i in range(k)]).view(Voz)
def guau(k=0, f=1.0, seg=.19): x = habla(seg, [(0, FR*1.05*f), (.25, FR*1.65*f), (1, FR*.85*f)], [(0, 'u'), (.28, 'a'), (.8, 'a'), (1, 'u')], amp=((0, 0), (.08, 1), (.5, .8), (1, 0)), aire=.22, ronco=.55, talla=1.12, sem=20 + k); return pico(mix(x, rui(seg, 900, 4200, 21 + k)*baja(int(seg*SR), .03)*.35)).view(Voz)
def gemido(seg=.5, sem=30, f=1.0): return pico(habla(seg, [(0, FR*1.7*f), (.3, FR*2.2*f), (1, FR*1.5*f)], [(0, 'i'), (1, 'i')], amp=((0, 0), (.2, .7), (.7, .6), (1, 0)), aire=.12, vib=.03, vib_hz=7, talla=1.2, sem=sem)).view(Voz)
def aullido(seg=.95, sem=33): return pico(habla(seg, [(0, FR*.95), (.22, FR*1.68), (.75, FR*1.70), (1, FR*1.25)], [(0, 'a'), (.18, 'u'), (1, 'u')], amp=((0, 0), (.12, 1), (.8, .9), (1, 0)), aire=.10, vib=.018, vib_hz=5.6, talla=1.15, sem=sem)).view(Voz)
def jadeo(n_=5): return junto(*[(.13*i, rui(.09, 900, 4200, 36 + i)*negra(.09, .02, .05), .7) for i in range(n_)])
def besito(): return pico(mix(pop(900, .06), np.concatenate([np.zeros(int(.02*SR)), rui(.07, 1600, 6000, 6)*negra(.07, .01, .04)*.5])))

# ------------------------------------------------------------------------------ sus cosas
def _tiro(k, g):
    seco = rui(.16, 700, 9000, 40 + k)*baja(int(.16*SR), .014); cuerpo = rui(.34, 260, 2600, 50 + k)*baja(int(.34*SR), .055); return pico(mix(seco*1.5, cuerpo*1.3, pum(230*g, 62*g, .26, 3200)*.95, madera(620*g, .06)*.4))
def tiro(k=0, g=1.0, eco=1.0):
    """Estampido y su eco en las paredes del cañón."""
    x = _tiro(k % 5, g); e = paso_banda(x, 260, 2400); return junto((0, x, 1.0), (.19, e, .26*eco), (.41, e, .15*eco), (.68, e, .08*eco))
def silba_bala(k=0): return pico(mix(tobogan(3400 - 200*(k % 4), 1300 + 90*(k % 3), .16, .01, 9)*.5, fuu(.12, 1200, 6000)*.5))
def rebote(k=0): return pico(tobogan(2700 + 220*(k % 4), 900 + 80*(k % 3), .34, .05, 22)*np.linspace(1, .1, int(.34*SR)))
def polvo_(k=0): return pico(mix(rui(.14, 500, 4200, 60 + k)*baja(int(.14*SR), .030), pum(170, 80, .10, 1200)*.5))
def clic(k=0): return pico(mix(madera(2300 + 200*(k % 2), .022), tin(3900, .05)*.35, rui(.012, 2500, 9000, 63 + k)*1.0))
def amartilla(): return junto((0, clic(0), .7), (.055, clic(1), 1.0))
def tambor(n_=8, paso=.035): return junto(*[(paso*i*(1 + .05*i), clic(i), .4 + .5*i/n_) for i in range(n_)])
def espuela(k=0, v=1.0): return pico(junto(*[(.016*i, tin(f*(1 + .03*(k % 3)), .20), .5) for i, f in enumerate((3150, 4180, 5230, 3820))]))*v
def pisada(k=0): return pico(mix(pum(170 + 14*(k % 4), 84, .09, 1700)*.7, rui(.06, 500, 3400, 66 + k % 6)*baja(int(.06*SR), .014)*.8, espuela(k)[:int(.12*SR)]*.38))
def galope(seg, hz=13.3): return junto(*[(i/hz, pisada(i), .6 + .4*(i % 4 == 0)) for i in range(max(1, int(seg*hz)))])
def giro_arma(seg=.8, hz=9.0): n, t = T(seg); return pico(rui(seg, 900, 5200, 70)*(.10 + .90*np.abs(np.sin(np.pi*hz*t))**3)*negra(seg, .05, .08) + .0*t)
def vaina(k=0): return junto((0, tin(4300 + 250*(k % 3), .12), .8), (.07, tin(3900 + 250*(k % 3), .10), .45), (.12, tin(4500, .08), .25))
def soga(seg, hz=2.2): n, t = T(seg); return pico(rui(seg, 340, 1500, 72)*(.14 + .86*np.abs(np.sin(np.pi*hz*t))**2.4)*negra(seg, .06, .08))
def mecha(seg=1.0): return pico(rui(seg, 2600, 9500, 74)*(.6 + .4*rui(seg, 4, 30, 75)/.3).clip(.2, 1.3)*negra(seg, .03, .04))
def explota(g=1.0): return pico(mix(golpazo(.52*g)*1.1, pico(rui(.95, 200, 3000, 76)*baja(int(.95*SR), .20))*1.2, pum(120*g, 34, .75, 900)*1.0, np.concatenate([np.zeros(int(.30*SR)), pico(rui(.9, 160, 1200, 77)*baja(int(.9*SR), .25))*.40])))
def moneda(k=0): return pico(mix(tin(2637, .8), tin(3520, .6)*.6, tin(5274, .35)*.3))
def fiu(seg=.5): return pico(AS.silbido([(0, 1300), (seg*.35, 2100), (seg*.55, 1700), (seg, 2700)])) if False else pico(mix(tobogan(1250, 2500, seg*.45, .004, 6)*negra(seg*.45, .02, .03), np.concatenate([np.zeros(int(seg*.5*SR)), tobogan(1700, 2900, seg*.5, .006, 6)*negra(seg*.5, .02, .06)])))
def soplo(seg=.42): return pico(rui(seg, 700, 4200, 78)*negra(seg, .05, .15))
def tac(k=0): return pico(mix(madera(1250 if k % 2 == 0 else 980, .06), tin(2600, .10)*.25, clic(k)*.5))
def sol_(ns=('A4', 'E5', 'A5'), seg=1.2): return junto(*[(.03*i, campana(frec(nota(q)), seg, .8), .5) for i, q in enumerate(ns)], (0, coro(frec(nota(ns[0])), seg, .7, vocal='a')*.5, .6))
def rayo_(): n, t = T(.8); return pico(mix(golpazo(.7)[:n], sen(barrido(.8, 1900, 210, .4))*np.exp(-t/.20)*.45, rui(.8, 500, 7000, 80)*np.exp(-t/.14)*.9, tiro(1, .7)[:n]*.8))
def espejo_(): return pico(mix(junto(*[(.05*i, tin(1760*2**(q/12), .5), .4) for i, q in enumerate((0, 5, 7, 12, 14))]), rui(.7, 2000, 7000, 82)*negra(.7, .2, .3)*.2))
def cactus_(k=0): return pico(mix(pop(150 + 30*k, .16), crac(.9 - .1*k)*.7, rui(.20, 400, 3600, 84 + k)*baja(int(.20*SR), .045), pum(180, 80, .16, 1800)*.7))
def torbellino(seg=1.8): n, t = T(seg); return pico(rui(seg, 240, 2600, 86)*(.45 + .55*np.sin(TA*np.cumsum(np.linspace(2.0, 5.0, n))/SR)**2)*negra(seg, .3, .35) + .5*pico(rui(seg, 700, 1500, 87)*np.sin(TA*3.1*t))*negra(seg, .3, .3))
def llamarada(seg=.95): n, t = T(seg); return pico(mix(rui(seg, 240, 3400, 88)*(.7 + .3*np.sin(TA*17*t))*negra(seg, .03, .18), pico(rui(seg, 60, 260, 89))*negra(seg, .03, .2)*.7, rui(seg, 3000, 9000, 90)*negra(seg, .05, .3)*.25))
def para_tiempo(): return pico(mix(tobogan(1500, 160, .42, .0, 5, .6)*.7, np.concatenate([np.zeros(int(.02*SR)), tac(0)]), tin(1319, 1.2)*.5))
def grillos(seg, sem=50):
    n = int(seg*SR); t = np.arange(n)/SR; x = np.zeros(n)
    for f, p, d, a in ((4150, 1.7, 0, 1), (4620, 2.3, .7, .7), (3880, 3.1, 1.3, .6)): g = ((t + d) % p < .42)*(.5 + .5*np.sign(np.sin(TA*23*t))); x += a*np.sin(TA*f*t)*paso_bajo(g.astype(float), 90)
    return pico(x)
def aire(seg): n = int(seg*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n, 92), 220, 1100)*(.45 + .35*np.sin(TA*t/6.1) + .2*np.sin(TA*t/2.7)) + .35*paso_banda(ruido(n, 93), 1300, 1700)*(.5 + .5*np.sin(TA*t/7.9))**3)          # el viento de la calle vacía


def cajita(s, d=1.1, v=.8): f = frec(nota(s)); return pico(mix(tin(f, d)*.8, marimba(f, d*.5, .7)*.5, tin(f*3.01, d*.3)*.10))*v          # cajita de música

# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    G = GOLPES.get(clip, [0]*12); baja_ = .70 if clip in GOLPES else .90; p = lambda x, t, v=.5, pan=0.0, rev=.22: Z.poner(np.asarray(x), t0 + t - ini, v*(baja_ if isinstance(x, Voz) else 1), pan, rev) if t >= ini else None
    if clip == 'Idle_loop': p(espuela(0), .25, .34, -.1); p(pisada(1), .30, .40, -.1); p(espuela(1), 1.10, .26, .1); p(hum_(1.05, .5, 4), 2.45, .50); p(tambor(5), 3.3, .20, .2); p(jadeo(4), 4.15, .16, -.1); p(hum_(1.25, .4, 5), 5.0, .34)
    if clip == 'Malabares':
        p(giro_arma(1.20, 5.2), .28, .52, .1); p(fuu(.28, 500, 2600), 1.50, .40); p(tobogan(500, 1400, .5, .01, 7), 1.56, .16); p(tumbo(0), 2.12, .60, .2); p(tin(2100, .4), 2.12, .46, .2); p(tin(2500, .3), 2.28, .28, .2); p(tin(2800, .2), 2.38, .16, .2); p(el('e-jem', .46, 'dice', 11), 2.42, .74); p(fiu(.30)*.6, 2.98, .20)
        p(rueda(.42, 1.4), 2.82, .30, .2); p(guau(0), 3.46, .62, .2); p(guau(1, 1.1), 3.74, .54, .2); p(jadeo(5), 4.0, .30, .2); p(madera(700, .06), 4.62, .30); p(el('buen pe-rro', .72, 'dulce', 12), 4.80, .66); p(gemido(.3, 31, 1.2), 5.1, .22, .1)
    if clip == 'Cartel':
        p(guau(2), .10, .50); p(rueda(.45, 1.4), .48, .30, .2); p(ras(.22, 1700), 1.02, .40, .2); p(hum_(1.4, .4, 6), 1.30, .46); p(el('¿un pe-so?', .70, 'grita', 13, 1.04), 1.72, 1.0); p(gemido(.4, 32), 2.30, .34, .2); p(amartilla(), 2.46, .50)
        for i, a in enumerate((2.70, 3.20, 3.70)): p(tiro(i), a, .86, .05, .35); p(crac(1.2), a + .03, .40, .2); p(gemido(.18, 34 + i, 1.2), a + .10, .20, .2); p(vaina(i), a + .30, .16, .1)
        p(soplo(.40), 4.36, .30); p(brillitos(), 4.45, .22, .2); p(el('a-sí es-tá me-jor', 1.0, 'dice', 14, .96), 5.22, .72)
    if clip == 'Retrato':
        p(espuela(2), .12, .20); p(ras(.10, 1500), .66, .34); p(clic(0), 1.06, .40, -.1); p(tin(2093, .5), 1.10, .26, -.1); [p(cajita(s_, 1.1), 1.35 + .50*i, .44, -.1, .45) for i, s_ in enumerate(('E5', 'G5', 'E5', 'D5', 'C5'))]; p(el('mi vie-ja', .78, 'dulce', 15, .92), 1.80, .62); p(besito(), 3.15, .60, -.1)
        p(clic(1), 4.06, .60, -.1); p(madera(500, .06), 4.08, .34); p(espuela(1), 4.12, .22); p(fiu(.36)*.6, 4.22, .16); p(el('¿qué mi-ra?', .62, 'grita', 16, .88), 4.62, .76)
    if clip == 'Armonica': p(aullido(.95, 33), 1.85, .56, -.1, .4); p(aullido(1.05, 35), 3.24, .56, -.1, .4); p(ras(.10, 1400), .30, .26); p(jadeo(3), 4.6, .16, -.1)
    if clip == 'Duerme_loop':
        for a in (0.0, 2.0): p(pico(AS.ronquido()[:int(1.0*SR)]*np.hanning(int(1.0*SR))), a + .05, .46); p(rui(.7, 500, 2400, 95)*negra(.7, .2, .4), a + 1.05, .10)
        p(tambor(4), 2.62, .20, .2); p(tin(2637, .5), 3.0, .12, .2)
    if clip == 'Caminar_loop': [p(pisada(i), .16*i, .46 + .22*(i % 4 == 0), .1*math.sin(i)) for i in range(16)]; [p(espuela(i), .32*i, .26, .1*(-1)**i) for i in range(8)]
    if clip == 'Correr_loop': p(galope(1.8), 0, .80); p(viento(1.8, 400, 2200, 1.4), 0, .16); p(guau(3), .30, .40); p(guau(4, 1.1), .95, .40); p(el('ja', .3, 'grita', 17), .62, .40)
    if clip == 'Te_vio': p(clic(0), .24, .30); p(espuela(0), .10, .30); p(hum_(1.0, .4, 7), .34, .50); p(fuu(.34, 240, 1500), .84, .60); p(giro_arma(.42, 9), 1.22, .46, .1); p(amartilla(), 1.76, .74, .1); p(pisada(0), 1.80, .60); p(taiko(1.0), 1.80, .44); p(el('de-sen-fun-de', .82, 'dice', 18, .84), 1.92, .86, 0, .3)
    if clip == 'Burla': p(soplo(.46), .42, .50); p(el('¿e-so es to-do?', .92, 'pregunta', 19, .92), 1.46, .90); p(guau(1, 1.1), 2.45, .30); p(espuela(1), 2.80, .22)
    if clip == 'Tiro_rapido':
        p(giro_arma(.3, 9), .30, .26); [p(tiro(i, .96 + .03*(i % 3)), a, .92, .06*(-1)**i, .32) for i, a in enumerate(G[:6])]; [p(silba_bala(i), a + .05, .26, .3*(-1)**i) for i, a in enumerate(G[:6])]; [p(polvo_(i), a + .10, .24, .3) for i, a in enumerate(G[:6])]; [p(vaina(i), a + .34, .10, .1) for i, a in enumerate(G[:6:2])]; p(clic(0), 1.50, .90); p(clic(1), 1.66, .90); p(hum_(1.35, .34, 8), 1.66, .56); p(tin(3136, .4), 1.74, .24)
        p(tiro(3, .80), G[6], 1.25, 0, .4); p(golpazo(1.0), G[6] + .03, .60, .1); p(cae(.5, 480, 1300), G[6] + .10, .16, .3); p(tumbo(1), G[6] + .98, .42, .4)
    if clip == 'Culatazo':
        [p(fuu(.14, 400, 2200), a - .13, .40) for a in G]; [p(pisada(i), .14 + .09*i, .44) for i in range(4)]; p(golpe(0), G[0], .90); p(tin(1500, .3), G[0], .40); p(madera(420, .10), G[0], .60); p(el('to-ma', .26, 'grita', 20, 1.0), G[0] - .06, .56); p(golpe(1), G[1], 1.0); p(chasco(1), G[1], .60); p(el('ja', .22, 'grita', 21, 1.05), G[1] - .05, .54)
        p(golpazo(.95), G[2], 1.05, 0, .3); [p(espuela(i), G[2] + .02*i, .60) for i in range(3)]; p(el('fue-ra', .34, 'grita', 22, 1.12), G[2] - .06, .66); p(cae(.5, 480, 1300), G[2] + .06, .16, .3); p(tumbo(0), 2.03, .60); p(polvo_(1), 2.03, .40)
    if clip == 'El_lazo':
        p(ras(.14, 900), .30, .34); p(soga(.95), .36, .80, -.1); p(el('yi-ja', .60, 'grita', 23, 1.18), .48, .84); p(fuu(.24, 500, 2600), 1.17, .60); p(ras(.16, 1300), G[0], .70, .1); p(golpe(2), G[0], .40); p(AS.estira(.28, 140, 320), G[0] + .10, .34); p(golpe(0), G[1], .70); p(ras(.30, 700), G[1], .50); p(golpazo(1.4), G[1], .40); p(el('quie-ti-to', .66, 'dice', 24, .88), 1.95, .72); [p(tin(1760*2**(q/12), .3), 2.05 + .16*i, .12, .2) for i, q in enumerate((0, 4, 7, 4, 0))]; p(guau(0), 2.42, .30); p(ras(.22, 1000), 2.80, .34, .1); p(pop(420, .08), 2.84, .34, .1)
    if clip == 'Baila':
        p(el('bai-la', .56, 'grita', 25, 1.06), .28, 1.0); [p(tiro(i, 1.0 + .04*(i % 2)), a, .92, 0, .32) for i, a in enumerate(G)]; [p(rebote(i), a + .06, .34, .3*(-1)**i) for i, a in enumerate(G)]; [p(polvo_(i), a + .07, .40, .2) for i, a in enumerate(G)]; [p(AS.boing(240 + 40*i, 560 + 60*i, .14), a - .06, .30, .2) for i, a in enumerate(G)]; [p(guau(i, 1.05), a + .15, .24, -.2) for i, a in enumerate(G[1::2])]; p(risa_(5), 2.44, .56)
    if clip == 'Rodeo':
        p(fiu(.42), .12, .80, 0, .35); p(guau(2), .34, .44); p(AS.globo(.30, 180, 620), .70, .50); p(pop(170, .22), .98, .80); p(guau(4, .60, .30), 1.06, .60); p(fuu(.3, 300, 1500), 1.04, .34); p(AS.boing(150, 330, .22), 1.36, .50); p(el('yi-ja', .72, 'grita', 26, 1.20), 1.40, .90, 0, .35); p(rueda(1.72, .75), 1.38, .85, 0, .2); p(galope(1.6, 9), 1.40, .30); p(retumba(1.7), 1.38, .40)
        for i, a in enumerate(G): p(golpazo(.75), a, 1.10, .1, .32); p(crac(.7), a, .60); p(golpe(i), a, .50)
        p(ras(.24, 700), 2.12, .50); p(pop(300, .12), 3.44, .50); p(guau(0), 3.76, .34); p(AS.boing(200, 480, .14), 3.62, .30, .1); p(tumbo(), 3.08, .30)
    if clip == 'La_moneda':
        p(ras(.06, 2400), .20, .26); p(moneda(), .52, .74, -.1, .35); [p(tin(3300 + 120*i, .06), .62 + .055*i, .12*(1 - i/13)) for i in range(12)]; p(amartilla(), .92, .50); p(tiro(0, 1.05), G[0] - .10, 1.0, 0, .35); p(moneda(1), G[0] - .09, .90, 0, .45); [p(silba_bala(i), G[0] - .06, .40, .4*(i - 1)) for i in range(3)]; p(golpe(1), G[0], .80); p(golpazo(1.2), G[0], .50); [p(polvo_(i), G[0] + .03*i, .46, .3*(i - 1)) for i in range(3)]; p(tumbo(1), 1.70, .44, .2); p(moneda(), 2.20, .40, -.1); p(cachetada(), 2.20, .30); p(besito(), 2.50, .62); p(hum_(1.3, .4, 9), 2.60, .40)
    if clip == 'Voltereta':
        p(el('jop', .26, 'grita', 27, 1.05), .48, .56); p(AS.boing(150, 380, .20), .50, .44); p(fuu(.95, 300, 2400, .5), .54, .66); [p(espuela(i), .60 + .20*i, .24) for i in range(4)]; [p(tiro(i, 1.04), a, .90, 0, .32) for i, a in enumerate(G[:3])]; [p(rebote(i), a + .07, .26, .2) for i, a in enumerate(G[:3])]; p(tobogan(900, 260, .38, .01, 6), 1.12, .22); p(golpazo(.62), G[3], 1.30, 0, .35); p(crac(.6), G[3], .70); p(tumba(.9), G[3] + .01, .70); [p(pisada(i), G[3] + .02*i, .30) for i in range(6)]; p(fuu(.3, 300, 1600), 1.98, .36); p(pisada(1), 2.41, .50); p(pisada(2), 2.44, .40)
    if clip == 'Dinamita':
        p(ras(.12, 1500), .22, .30); p(mecha(.90), .34, .30, -.1); p(fuu(.22, 400, 2200), .84, .46); p(tumbo(0), 1.26, .40, .2); p(guau(0), .98, .60); p(guau(1, 1.1), 1.20, .56, .1); p(rueda(.40, 1.4), 1.22, .34, .2); p(mecha(1.4), 1.26, .28, .1); p(jadeo(5), 1.74, .40, .1); p(el('no ru-lo no', .74, 'grita', 28, 1.24), 1.88, 1.05); p(quejido(.24, 41, 1.3, 'a', 'a'), 1.84, .50); p(fuu(.16, 500, 3000), 2.48, .60); p(golpe(3), 2.62, .80); p(tin(1700, .4), 2.62, .50); p(tobogan(420, 1300, .46, .02, 9), 2.64, .30, .2); p(gemido(.3, 37), 2.74, .34); p(explota(), G[0], 1.55, .05, .45); p(cae(.8, 460, 1600), G[0] + .30, .18, .3); [p(polvo_(i), G[0] + .5 + .13*i, .22, .3*math.sin(i)) for i in range(5)]; p(gemido(.45, 38, .9), 3.70, .34, -.1); p(tumbo(1), 4.26, .36, .4)
    if clip == 'Duelo':
        p(sol_(('A4', 'E5'), 1.0), .16, .50, 0, .5); p(espuela(0), .30, .24)
        for i, a in enumerate((.60, 1.0, 1.40, 1.80, 2.20)): p(tac(i), a, .74 + .06*i, .1*(-1)**i, .4); p(taiko(.8, .4), a, .20 + .05*i)
        p(rueda(2.2, 1.6), .80, .16, .4); p(campana(frec(nota('A4')), 1.6, 1.0), 2.52, .80, 0, .5); p(fuu(.10, 900, 4200), 2.60, .50); p(amartilla(), 2.60, .50); p(rayo_(), G[0], 1.45, 0, .45); p(golpazo(.7), G[0], .80); p(el('las do-ce', .80, 'dice', 29, .84), 3.04, .84); p(soplo(.3), 3.86, .26); p(tumbo(1), G[0] + .90, .30, .5)
    if clip == 'Espejismos':
        p(espejo_(), .26, .70, 0, .5); p(torbellino(.9), .28, .20); p(sol_(('E5', 'B5'), 1.4), .50, .26, 0, .5); [p(junto(*[(.05*k, tin(1480 + 80*k + 120*i, .10), .5) for k in range(3)]), .32 + .07*i, .20, q) for i, q in enumerate((.6, -.6, .3, -.3))]
        for i, (a, q) in enumerate(zip(G[:4], (.6, -.6, .35, -.35))): p(tiro(i, 1.22), a, .78, q, .5); p(silba_bala(i), a + .03, .30, q); p(golpe(i), a + .07, .50); p(espejo_(), a + .22, .22, q)
        p(amartilla(), 2.36, .60); p(tiro(4, .86), G[4], 1.25, 0, .4); p(golpazo(.9), G[4] + .04, .80); p(cae(.5, 480, 1300), G[4] + .10, .16, .3)
    if clip == 'Manos_arriba':
        p(el('ma-nos a-rri-ba', .80, 'grita', 30, 1.08), .16, 1.05); p(pisada(0), .84, .90); p(tumba(1.2), .84, .60); p(espuela(1), .84, .50)
        for i, a in enumerate(G): p(cactus_(i), a, .70 + .16*i, (0, .1, 0)[i], .28); p(retumba(.4), a - .20, .22)
        p(golpazo(1.0), G[2], .66); p(tobogan(400, 1300, .55, .01, 8), G[2] + .02, .30, .1); p(pop(520, .07), G[2] + .62, .44, .1); p(tobogan(1300, 1900, .20, .06, 18), G[2] + .64, .36, .1); p(gemido(.3, 39, 1.3), 2.40, .30, -.1); p(el('us-ted no ru-lo', .70, 'dice', 31, .92), 2.44, .72); p(tumba(1.4), 2.98, .40, .1)
    if clip == 'Espuelas_de_sol':
        [p(pisada(i), a, .80) for i, a in enumerate((.60, .80, 1.68))]; [p(espuela(i), a, .80, .2*(-1)**i) for i, a in enumerate((.60, .80, 1.68))]; [p(sol_((n_, 'E6'), .8), a, .30, .3*(-1)**i, .4) for i, (a, n_) in enumerate(((.60, 'A5'), (.80, 'B5'), (1.70, 'C6')))]; p(rueda(1.1, 2.2, 54), .62, .40, .2); p(rueda(.7, 2.0, 55), 1.70, .50, .1); p(junto(*[(.05*i, tin(2400 + 90*(i % 5), .07), .5) for i in range(20)]), .66, .16)
        p(golpazo(1.0), G[0], .90, 0, .3); p(espuela(2), G[0], .60); p(golpazo(.85), G[1], 1.10, 0, .32); p(sol_(('A5', 'E6', 'A6'), .8), G[1], .40, 0, .4); p(cae(.5, 480, 1300), G[1] + .06, .16, .3)
    if clip == 'Remolino': p(fuu(.5, 260, 1600), .30, .40); p(giro_arma(1.15, 4.2), .42, .30); [p(pisada(i), .36 + .11*i, .34) for i in range(12)]; p(torbellino(2.6), .75, 1.05, .05, .3); p(retumba(1.2), 1.6, .34); p(el('va-ya', .40, 'grita', 32, 1.0), 1.54, .60); p(golpazo(1.2), G[0], .70); p(tobogan(300, 900, 1.0, .09, 3.0), G[0] + .02, .26, .1); p(tumbo(0), 3.48, .60, .3); p(tumbo(1), 3.68, .30, .3)
    if clip == 'Aliento_de_aji':
        p(ras(.08, 1700), .24, .26); p(AS.cronch(), .56, .90); p(AS.cronch(), .68, .50); p(glup(), .80, .50); p(el('pi-ca', .46, 'grita', 33, 1.34), .80, .74); p(tobogan(500, 2300, .62, .02, 14), .92, .28); [p(soplo(.16), 1.0 + .16*i, .22, .3*(-1)**i) for i in range(4)]; p(AS.aspira(.30, 300, 700), 1.18, .40)
        p(llamarada(1.0), G[0] - .06, 1.35, .05, .3); p(quejido(.80, 42, 1.4, 'a', 'a'), G[0] - .06, .44); [p(golpe(i), a, .40, .1) for i, a in enumerate(G)]; p(soplo(.36), 2.48, .30); p(el('a-gua', .52, 'dice', 34, 1.10), 2.70, .74); p(tumbo(0), 3.06, .44, .3)
    if clip == 'Se_para_el_reloj':
        p(ras(.08, 1500), .16, .24); [p(tac(i), .10 + .16*i, .30) for i in range(3)]; p(para_tiempo(), .55, .95, 0, .5); p(cuerdas(frec(nota('E6')), 2.0, .4), .66, .10, 0, .5)
        for i, a in enumerate((.96, 1.16, 1.36, 1.56, 1.76, 1.96)): p(paso_bajo(tiro(i, .7, 0.0), 1500), a, .62, .05, .5); p(tin(1319*2**((0, 3, 5, 7, 10, 12)[i]/12), .7), a + .12, .34, .4*math.sin(i*1.1), .5)
        p(el('ho-ra', .40, 'dice', 35, .84), 2.24, .84); p(clic(0), 2.68, 1.0); p(junto(*[(.012*i, silba_bala(i), .5) for i in range(6)]), G[0], .60); p(golpazo(.74), G[0] + .07, 1.25, 0, .35); p(crac(.8), G[0] + .07, .60); p(cae(.5, 480, 1300), G[0] + .12, .16, .3); p(tumbo(1), G[0] + 1.07, .40, .3)
    if clip == 'Septimo_tiro':
        for i, a in enumerate(G[:6]): p(tiro(i, 1.0), a, .84, .05, .32); p(el(('u-no', 'dos', 'tres', 'cua-tro', 'cin-co', 'seis')[i], .24, 'dice', 36 + i, .94 + .03*i), a + .05, .54); p(campana(frec(nota(('A3', 'B3', 'C4', 'D4', 'E4', 'F4')[i])), 1.0, .8), a + .07, .36, .2, .45)
        p(clic(0), 2.40, 1.0); p(el('¿seis?', .36, 'pregunta', 43, .92), 2.56, .80); p(retumba(.6), 2.95, .44); p(tobogan(200, 900, .38, .01, 6), 3.02, .22); p(el('sie-te', .42, 'grita', 44, 1.10), 3.04, .96); p(tiro(2, .66), G[6], 1.2, 0, .5); p(explota(.86), G[6] + .06, 1.55, 0, .45); p(sol_(('A3', 'E4', 'A4'), 1.6), G[6] + .06, .60, 0, .5); p(cae(.9, 460, 1700), G[6] + .10, .18, .2); p(soplo(.5), 3.95, .24); p(tumbo(1), 4.78, .34, .4)
    if clip == 'Rabieta':
        p(tin(1800, .3), .03, .50); p(ras(.10, 1500), .14, .36); p(quejido(.24, 45, 1.2), .16, .44); p(el('mi som-bre-ro', .74, 'grita', 46, 1.22), .38, 1.15, 0, .3); p(el('¿quién fue?', .56, 'grita', 47, 1.30), 1.12, 1.05, 0, .3); p(gemido(.24, 40, 1.2), 1.02, .36, -.1); p(guau(0), 1.30, .40, -.1)
        for i, a in enumerate(G[:9]): p(tiro(i, .98), a, .86 + .02*i, .06*(-1)**i, .32); p(polvo_(i), a + .08, .34, .3*math.sin(i*2)); i % 3 == 1 and p(rebote(i), a + .07, .22, .3)
        [p(guau(i, 1.0 + .05*(i % 2)), 2.05 + .29*i, .30, -.2) for i in range(6)]; p(clic(0), 3.80, 1.0); p(clic(1), 3.96, 1.0); p(quejido(.34, 48, 1.1, 'm', 'a'), 4.0, .50); p(tiro(3, .74), G[9], 1.3, 0, .45); p(golpazo(.7), G[9] + .07, 1.15, 0, .35); p(cae(.6, 460, 1500), G[9] + .12, .18, .3); p(gemido(.4, 49, 1.1), 4.92, .34, -.1); p(el('ya ya sí pe-rri-to', 1.0, 'dulce', 50, .90), 5.06, .70); p(jadeo(5), 5.2, .24, -.1)
    if clip == 'Golpe_fuerte': p(golpazo(1.0), .02, .95, 0, .3); p(quejido(.36, 51, 1.3, 'a', 'o'), .06, .84); p(fuu(.5, 400, 2000), .08, .34); p(tobogan(500, 1500, .42, .01, 7), .10, .16); p(ras(.3, 900), .08, .36); p(gemido(.24, 52, 1.2), .30, .34); p(pop(330, .10), .98, .50); p(hum_(.9, .3, 53), 1.08, .46)
    if clip == 'Celebra':
        p(giro_arma(1.30, 5.4), .24, .50, .1); p(fuu(.3, 500, 2600), 1.62, .44); p(giro_arma(1.0, 3.0), 1.70, .40, .1); p(tobogan(500, 1500, 1.0, .004, 5), 1.68, .14); p(cachetada(), 2.75, .40); p(clic(0), 2.76, .60); p(giro_arma(.5, 6), 2.78, .30, .1); p(AS.tada(), 3.08, .62, 0, .35); p(el('ta dá', .46, 'grita', 54, 1.12), 3.10, .84); p(grillos(1.3), 3.62, .34, 0, .3); p(el('¿na-die?', .62, 'pregunta', 55, .88), 4.42, .72); p(espuela(2), 5.1, .20)
    if clip == 'Se_calma': p(giro_arma(.75, 6), .16, .46, .1); p(clic(1), .94, .60); p(tin(2637, .4), .96, .20); p(hum_(1.1, .4, 56), 1.10, .46); p(guau(0, 1.1), 1.60, .28)
    if clip == 'Muerte':
        p(golpazo(1.0), .04, .90, 0, .3); p(quejido(.5, 57, 1.4, 'a', 'o'), .08, .90); p(tumbo(0), .46, .44, .2); p(tin(2100, .4), .46, .34, .2); [p(pisada(i), .40 + .16*i, .34) for i in range(4)]; p(quejido(.6, 58, .95, 'o', 'u'), .95, .60); p(tumba(1.4), 1.35, .66); p(polvo_(1), 1.36, .34)
        p(el('dí-gan-le a mi vie-ja', 1.05, 'dulce', 59, .92), 2.10, .84); p(quejido(.5, 60, .9, 'o', 'u'), 3.10, .60); p(tumba(1.4), 3.45, .66); p(polvo_(2), 3.46, .34); p(el('que pu-se la ro-pa a la-var', .86, 'dulce', 61, .96), 4.32, .84); p(quejido(.5, 62, 1.1, 'a', 'u'), 5.02, .70); p(golpazo(.95), 5.48, .76, 0, .35); p(retumba(.7), 5.48, .40); p(fuu(.5, 300, 1400), 5.46, .30); p(puf(1), 6.04, .30, -.3)
        p(gemido(.40, 63), 5.98, .50, -.1); p(guau(0, .95), 6.22, .44, -.1); p(gemido(.55, 64, .9), 6.60, .46, -.2); p(ras(.30, 1100), 7.10, .24, -.1); p(puf(2), 7.82, .28); p(gemido(.5, 65, .85), 8.0, .30, -.1); p(amartilla(), 8.26, .60, 0, .4); p(retumba(.35), 8.18, .24); p(pop(520, .12), 8.55, 1.0, 0, .4); p(brillitos(), 8.60, .46, 0, .45); p(gemido(.3, 66, 1.35), 8.95, .34, -.1); p(guau(1, 1.15), 9.35, .34, -.1); p(besito(), 9.9, .34)


# ------------------------------------------------------------------------------ la música
CUN = [[('E5', 0, 2), ('G5', 2, 1)], [('E5', 0, 2), ('D5', 2, 1)], [('C5', 0, 2), ('E5', 2, 1)], [('D5', 0, 3)], [('F5', 0, 2), ('A5', 2, 1)], [('G5', 0, 2), ('E5', 2, 1)], [('D5', 0, 1), ('E5', 1, 1), ('B4', 2, 1)], [('C5', 0, 3)]]
AC = [('C3', 'G3', 'E4'), ('C3', 'G3', 'E4'), ('A2', 'E3', 'C4'), ('G2', 'D3', 'B3'), ('F2', 'C3', 'A3'), ('C3', 'G3', 'E4'), ('G2', 'D3', 'B3'), ('C3', 'G3', 'E4')]
SIL = [[('A4', 0, 1.5), ('C5', 1.5, .5), ('E5', 2, 2)], [('D5', 0, 1), ('F5', 1, 1), ('A4', 2, 2)], [('G4', 0, 1.5), ('A4', 1.5, .5), ('C5', 2, 1), ('D5', 3, 1)], [('E5', 0, 3.4)], [('A5', 0, 1.5), ('G5', 1.5, .5), ('E5', 2, 2)], [('F5', 0, 1), ('E5', 1, 1), ('D5', 2, 2)], [('C5', 0, 1), ('D5', 1, .5), ('C5', 1.5, .5), ('B4', 2, 1), ('G#4', 3, 1)], [('A4', 0, 3.4)]]          # el silbido
AR = [('A2', (0, 3, 7)), ('D2', (0, 3, 7)), ('C2', (0, 4, 7)), ('E2', (0, 4, 7)), ('F2', (0, 4, 7)), ('D2', (0, 3, 7)), ('E2', (0, 4, 7)), ('A2', (0, 3, 7))]
def silbo(f, d, v=.8): n, t = T(d + .06); g = f*2*(1 + .010*np.sin(TA*5.4*t)*np.minimum(t/.25, 1))*(1 - .05*np.exp(-t/.03)); return (np.sin(TA*np.cumsum(g)/SR)*.9 + .06*np.sin(2*TA*np.cumsum(g)/SR) + paso_banda(ruido(n, 97), f*1.7, f*2.6)*.10)*np.minimum(t/.035, 1)*np.minimum((d + .06 - t)/.07, 1).clip(0, 1)*v*.8
def armonica(f, d, v=.8):
    """Lengüetas: dos dientes de sierra apenas corridos, con el temblor de la mano que tapa y destapa."""
    n, t = T(d + .05); x = sum(np.sin(TA*k*f*t*(1 + q) + k)/k**.85*(1.25 if k % 2 else .7) for k in range(1, 13) for q in (0, .0022)); m = 1 + .22*np.sin(TA*5.2*t)*np.minimum(t/.3, 1); y = paso_banda(x*m, 280, 4200); return pico(y)*np.minimum(t/.03, 1)*np.minimum((d + .05 - t)/.06, 1).clip(0, 1)*v
def tema(M, t0, t1, tipo, vol, desde=0, frena=0.0):
    """tipo: calle (silbido y guitarra), milonga (armónica y guitarra 3-3-2), pelea (al galope: bombo, rasgueos, metales, silbido y coro) o cuna (la de ella)."""
    P = {'calle': .43, 'milonga': .39, 'pelea': .262, 'cuna': .46}[tipo]; pulsos = 3 if tipo == 'cuna' else 4; k = desde; b = t0
    while b + pulsos*P*.5 < t1 + .02:
        c = k % 8; Pk = P*(1 + frena*(k - desde)); q = lambda x, a, v, pan=0.0, rev=.28: M.poner(x, b + a*Pk, v*vol, pan, rev) if b + a*Pk < t1 - .05 else None; corta = lambda d, a: max(.08, min(d*Pk, t1 - b - a*Pk + .05)); r_, ac = nota(AR[c][0]), AR[c][1]
        if tipo == 'cuna': [q(cajita(s, 1.0), a, .20, -.2, .45) for a, s in ((0, AC[c][1]), (1, AC[c][2]), (2, AC[c][1]))]; q(cuerdas(frec(nota(AC[c][0]) + 12), corta(3, 0), .45), 0, .16, .1, .4); [q(cajita(s, 1.5), a, .46, .1, .45) for s, a, d in CUN[c]]
        if tipo == 'calle':
            q(punteo(frec(r_ + 12), 1.2, .9), 0, .40, -.2); [q(punteo(frec(r_ + 24 + x), .8, .7), a, .22, -.3) for a, x in ((.5, ac[1]), (1, ac[2]), (1.5, 12), (2, ac[2]), (2.5, ac[1]), (3, ac[2]), (3.5, 0))]; q(bajo(frec(r_ + 12), corta(1.8, 0), .7), 0, .24); [q(silbo(frec(nota(s)), corta(d, a)*.94), a, .34, .15, .55) for s, a, d in SIL[c]]
            if c == 3: q(campana(frec(nota('E4')), 2.0, .7), 0, .22, .3, .6)
        if tipo == 'milonga':
            [q(punteo(frec(r_ + 12 + x), .7, .9), a, .40, -.25) for a, x in ((0, 0), (1.5, ac[2]), (3, 12))]; [q(punteo(frec(r_ + 24 + x), .4, .7), a, .20, -.3) for a in (.5, 1, 2, 2.5, 3.5) for x in ac]; q(bajo(frec(r_ + 12), corta(1.3, 0), .7), 0, .26); [q(armonica(frec(nota(s)), corta(d, a)*.96), a, .40, .1, .4) for s, a, d in SIL[c]]; [q(armonica(frec(nota(s) - (3 if nota(s) % 12 in (0, 7, 4) else 4)), corta(d, a)*.96), a, .13, .15, .4) for s, a, d in SIL[c]]
        if tipo == 'pelea':
            [q(taiko((1.05, 1.25, 1.25)[int(round((a % 1)*4)) % 3], .30), a, .40 if a % 1 == 0 else .24) for a in (0, .5, .75, 1, 1.5, 1.75, 2, 2.5, 2.75, 3, 3.5, 3.75)]; [q(caja(.7), a, .20, .1) for a in (1, 3)]; [q(espuela(i), a, .10, .4) for i, a in enumerate((.5, 1.5, 2.5, 3.5))]
            q(bajo(frec(r_ + 12), corta(1.4, 0), .9), 0, .42); q(bajo(frec(r_ + 19), corta(1, 2), .8), 2, .34)
            for a in (0, .5, .75, 1, 1.5, 1.75, 2, 2.5, 2.75, 3, 3.5, 3.75): [q(punteo(frec(r_ + 24 + x), .22, .8), a + .025*j, .115 + .05*(a % 1 == 0), -.35) for j, x in enumerate(ac)]
            for s, a, d in SIL[c]: f = frec(nota(s)); x = corta(d, a); q(silbo(f, x*.92), a, .24, .1, .4); q(cuerdas(f, x, .8), a, .24, .15, .35); c >= 4 and q(metal(f/2, x, .8), a, .26, .3, .3)
            if c in (3, 7): q(coro(frec(r_ + 36), corta(3.6, 0), .7, vocal='a'), 0, .22, 0, .5); q(campana(frec(r_ + 36), 1.6, .8), 0, .18, .3, .5)
        b += pulsos*Pk; k += 1

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(aire(total + .3), 0, .070, 0, .2); S.poner(grillos(s('Caminar_loop') - s('Armonica')), s('Armonica'), .10, 0, .3); S.poner(junto(*[(.21*i + .05*(i % 3), madera(1800 + 500*(i % 4), .02), .3 + .3*(i % 5 == 0)) for i in range(int((s('Caminar_loop') - s('Armonica'))/.21))]), s('Armonica'), .08, .3, .2)          # viento, y de noche los grillos y la fogata
    for a, b, tipo, v, k in ((.35, s('Cartel', 1.6), 'calle', .74, 0), (s('Cartel', 4.2), s('Retrato', 1.0), 'calle', .60, 6), (s('Armonica', .72), s('Armonica', 4.5), 'milonga', 1.0, 0), (s('Duerme_loop', .1), s('Duerme_loop', 3.9), 'calle', .34, 2), (s('Caminar_loop'), s('Correr_loop'), 'milonga', .66, 4), (s('Correr_loop'), s('Te_vio', .05), 'pelea', .54, 4), (s('Te_vio', 1.80), s('Tiro_rapido'), 'pelea', .44, 0),
                             (s('Tiro_rapido'), s('Duelo', .1), 'pelea', .60, 2), (s('Espejismos', .4), s('Se_para_el_reloj', .54), 'pelea', .56, 0), (s('Se_para_el_reloj', 2.72), s('Septimo_tiro', .1), 'pelea', .50, 4), (s('Rabieta', 1.75), s('Rabieta', 4.4), 'pelea', .60, 4), (s('Golpe_fuerte', .1), s('Golpe_fuerte', 2.0), 'pelea', .40, 0), (s('Celebra', .2), s('Celebra', 3.05), 'milonga', .50, 0), (s('Se_calma', .3), s('Muerte', .02), 'calle', .50, 6)): tema(M, a, b, tipo, v, k)
    tema(M, s('Muerte', 6.35), total - .2, 'cuna', .62, 0, .05)
    for a, L in ((1.0, ('A3', 'E4')), (2.1, ('F3', 'C4')), (4.3, ('D3', 'A3'))): [M.poner(cuerdas(frec(nota(q)), 1.7, .5), s('Muerte', a), .17, (-.2, .2)[j], .5) for j, q in enumerate(L)]
    M.poner(silbo(frec(nota('E5')), 1.1), s('Muerte', 8.62), .0); ir = respuesta_sala(1.8, .40, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); x = sfx*.95 + mus*du*.90; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2)          # lo que quedó bajito sube hasta 7 dB
    x = x*np.minimum(1, (total - t)/.8).clip(0, 1); return dominar(paso_alto(x, 32), -17.3, .84)

def junta(salida, crf='30'):
    import pistolero_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=0.69:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/pistolero_*.ogg y su volumen en indice.json
class Corrido:
    """Una mezcla que adelanta o atrasa lo que le ponen: `va` lleva del segundo de la animación al del juego (None = eso no suena)."""
    def __init__(s, Z, va): s.Z, s.va = Z, va
    def poner(s, x, t, v=1.0, pan=0.0, rev=.2): t = s.va(t); t is not None and s.Z.poner(x, t, v, pan*.6, rev*.55)

CONTACTO = .341          # a cuántos segundos del aviso llega su golpe normal (0,62 x 0,55): igual que contacto_voz en escorpion_pistolero.gd
def _golpes_de_siempre(Z, n):
    p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO
    if n == 'pistolero_disparo': p(clic(1), c - .10, .50); p(tiro(1, 1.0, .5), c, .95, .3); p(golpe(1), c + .04, .40); p(vaina(0), c + .24, .10)
    if n == 'pistolero_culata': p(fuu(.15, 420, 2300), c - .14, .44); p(golpe(0), c, .85); p(madera(420, .10), c, .70); p(tin(1500, .3), c, .34); p(el('to-ma', .22, 'grita', 71, 1.0), c - .06, .26)
    if n == 'pistolero_tenazazo': p(fuu(.16, 300, 1900), c - .14, .44); p(madera(700, .08), c, .90); p(chasco(1), c, .55); p(golpe(2), c, .70); p(quejido(.18, 72, 1.1, 'e', 'e'), c - .05, .20)
    if n == 'pistolero_espolazo': p(pisada(0), .05, .24); p(fuu(.16, 420, 2600), c - .14, .44); p(golpe(3), c, .75); [p(espuela(i), c + .03*i, .60) for i in range(2)]; p(pisada(1), c + .34, .30)

def _va(clip):
    def f(t):
        from pistolero_juego import en_juego
        return en_juego(clip, t)
    return f
# nombre -> (clip, segundos, cómo se corre, a cuánto tiene que sonar en LUFS). Los golpes grandes, como los de la Escorpiona; las gracias, bajito
JUEGO = {**{'pistolero_' + n: (c, d, None, v) for n, c, d, v in (('tiro_rapido', 'Tiro_rapido', 2.9, -22), ('culatazo', 'Culatazo', 2.5, -22), ('baila', 'Baila', 3.1, -22), ('rodeo', 'Rodeo', 4.3, -21.5), ('moneda', 'La_moneda', 2.6, -22),
           ('voltereta', 'Voltereta', 2.7, -21.5), ('dinamita', 'Dinamita', 4.2, -21), ('duelo', 'Duelo', 3.9, -21), ('espejismos', 'Espejismos', 3.3, -22), ('manos_arriba', 'Manos_arriba', 3.2, -21.5), ('espuelas', 'Espuelas_de_sol', 3.0, -22),
           ('remolino', 'Remolino', 3.5, -22), ('aji', 'Aliento_de_aji', 3.4, -21.5), ('reloj', 'Se_para_el_reloj', 3.6, -22), ('septimo', 'Septimo_tiro', 4.5, -20.5), ('rabieta', 'Rabieta', 5.9, -20.5), ('te_vio', 'Te_vio', 2.6, -23), ('burla', 'Burla', 3.0, -26), ('celebra', 'Celebra', 5.3, -26), ('se_calma', 'Se_calma', 1.8, -28),
           ('malabares', 'Malabares', 5.9, -31), ('cartel', 'Cartel', 6.1, -32), ('retrato', 'Retrato', 5.5, -33), ('armonica', 'Armonica', 5.2, -30), ('siesta', 'Duerme_loop', 4.0, -36))},
         'pistolero_muere': ('Muerte', 6.4, _va('Muerte'), -23), 'pistolero_lazo': ('El_lazo', 3.2, _va('El_lazo'), -22), 'pistolero_disparo': (None, .80, None, -23.5), 'pistolero_culata': (None, .75, None, -23.5), 'pistolero_tenazazo': (None, .75, None, -23.5), 'pistolero_espolazo': (None, .85, None, -23.5),
         'pistolero_herido_1': (lambda Z: (Z.poner(quejido(.28, 73, 1.35, 'a', 'o'), 0, .9), Z.poner(espuela(0), .03, .24)), .45, None, -25.5), 'pistolero_herido_2': (lambda Z: (Z.poner(quejido(.24, 74, 1.15, 'u', 'o'), 0, .9), Z.poner(gemido(.18, 75, 1.2), .14, .24)), .45, None, -25.5),
         'pistolero_herido_3': (lambda Z: (Z.poner(quejido(.20, 76, 1.5, 'e', 'i'), 0, .9), Z.poner(clic(1), .06, .3)), .45, None, -25.5),
         'pistolero_paso': (lambda Z: (Z.poner(pisada(0), 0, .8), Z.poner(pisada(2), .13, .6), Z.poner(espuela(1), .02, .34)), .42, None, -35)}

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
        if clip not in ('Malabares', 'Cartel', 'Retrato', 'Armonica'): r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)          # lo bajito sube un poco: en el teléfono no se oiría
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(base, n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{n:26s} {len(x)/SR:5.2f} s  {l:6.1f} LUFS  {vol[n]:6.1f} dB', flush=True)
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(sys.argv[2:])
    elif sys.argv[1:2] == ['pista']: import pistolero_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) if re.fullmatch(r'-?[\d.]+', q) else q for q in sys.argv[4:]])*.8, sys.argv[2])
