"""El sonido de la Salamandra Malabarista: un organillo de la calle y su chinchinero (bombo en la espalda y platillos), hechos con números.
Va en seis por ocho porque así malabarea ella: un lanzamiento por corchea. Las melodías son propias, compuestas para ella.

En los ataques el semáforo manda también en la música: con la amarilla entra el redoble de circo y con la roja, bombo y platillo. Cuando todo se queda
quieto (¡luz roja!), la música también.

Uso: python3 herramientas/malabarista_sonido.py muestra salida.wav [compases]      o      ataques|vida salida.wav      o      <Clip> salida.wav
"""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, corazon, campanita, alarma, redoble, rezonga
from zorrillo_sonido import alitas, fuego, flama, plaf, estrellas, bum, pisoton, tierra
from rockero_sonido import nivelar, snif, suspiro_, llorar
from punk_sonido import plop, mastica, tablazo, silbato_, ecualiza
from malabarista_clips import PA
C8 = PA          # una corchea: lo que hay entre un lanzamiento y el siguiente

# ------------------------------------------------------------------------------ instrumentos
def tubo_(f, seg, v=.8, brillo=1.0, sem=0):
    """Un tubo de organillo: dos tubitos apenas desafinados, el golpe de la válvula y el fuelle que nunca sopla parejo."""
    n, t = T(seg + .10); d = 1 + .0035*np.sin(TAU_*3.1*t + sem) + .0022*np.sin(TAU_*.9*t + 2*sem); x = 0
    for c, g in ((1.0, 1.0), (1.0042, .7), (2.003, .34*brillo)): ph = TAU_*np.cumsum(f*c*d)/SR; x = x + g*(np.sin(ph) + .30*np.sin(3*ph)*brillo + .13*np.sin(5*ph)*brillo + .10*np.sin(2*ph))
    e = np.minimum(t/.018, 1)*np.clip((seg + .06 - t)/.05, 0, 1)*(.92 + .08*np.sin(TAU_*3.1*t)); s = paso_banda(ruido(n, 3 + sem), f*1.4, min(f*4.5, 14000))*(.05 + .25*np.exp(-t/.012)); k = np.exp(-t/.006)*np.sin(TAU_*1900*t)*.10; return (x*.30 + s*.5 + k)*e*v
TAU_ = 2*np.pi
def bombo_(v=1.0): return pico(mix(golpe_seco(118, 52, .30, .75, 900), golpe_seco(240, 120, .05, .5, 2600)*.35))*v          # el bombo del chinchinero, seco y de cuero
def baqueta(v=1.0, k=0): return pico(mix(golpe_seco(210 + 12*k, 130, .09, .8, 2300), paso_banda(ruido(int(.05*SR), 5 + k), 1500, 6000)*np.exp(-np.arange(int(.05*SR))/SR/.012)*.4))*v
def chin(v=1.0, seg=.34): n, t = T(seg); x = paso_alto(ruido(n, 9), 3800)*np.exp(-t/(seg*.28)) + .55*metalico(3150, seg, (1, 1.37, 1.93, 2.61, 3.3), 10)[:n]; return pico(x)*v
def cascabel(v=1.0, k=0): return pico(une_(*[(metalico(4300 + 380*((k + i*2) % 5), .07, (1, 1.51, 2.3), 45), .011*i, 1 - .2*i) for i in range(4)]))*v
def lanza(v=1.0, k=0): return pico(mix(fuu(.16, 420 + 40*(k % 3), 1500, .30), pico(crepitar(.12, 420, 1.0))*.35))*v          # la bola encendida sale de la mano
def ataja(v=1.0, k=0): return pico(mix(golpe_seco(330 - 18*(k % 4), 170, .06, .7, 2400), madera(560 + 40*(k % 3), .05)*.4))*v
def fogata(seg, v=1.0): n, t = T(seg); x = paso_banda(ruido(n, 12), 90, 520)*(.6 + .4*np.sin(TAU_*2.1*t)*np.sin(TAU_*.63*t)) + pico(crepitar(seg, 26, 1.0))*.55; return pico(x)*np.minimum(t/.25, 1)*np.minimum((seg - t)/.25, 1).clip(0, 1)*v

# ------------------------------------------------------------------------------ la tonada de la reina del semáforo: seis corcheas por compás (. = sigue la nota, - = silencio)
MELODIA = ['G5 . D5 B4 . D5', 'G5 . A5 B5 . .', 'C6 . B5 A5 . G5', 'E5 . F#5 G5 . .', 'A5 . F#5 D5 . F#5', 'A5 . B5 C6 . .', 'B5 A5 G5 F#5 E5 D5', 'G5 . B4 G4 . -']
ACORDES = [('G2', 'G3 B3 D4', 'D3'), ('G2', 'G3 B3 D4', 'B2'), ('C3', 'G3 C4 E4', 'G2'), ('C3', 'G3 C4 E4', 'E3'), ('D3', 'F#3 A3 C4', 'A2'), ('D3', 'F#3 A3 C4', 'F#2'), ('D3', 'F#3 A3 C4', 'A2'), ('G2', 'G3 B3 D4', 'D3')]
MEL_B = ['E5 . G5 B5 . A5', 'G5 . F#5 E5 . .', 'D5 . F#5 A5 . G5', 'F#5 . E5 D5 . .', 'C5 . E5 G5 . F#5', 'E5 . D5 C5 . E5', 'D5 F#5 A5 C6 B5 A5', 'G5 . D5 G5 . -']
AC_B = [('E2', 'E3 G3 B3', 'B2'), ('E2', 'E3 G3 B3', 'G2'), ('D3', 'F#3 A3 D4', 'A2'), ('D3', 'F#3 A3 D4', 'F#2'), ('C3', 'G3 C4 E4', 'G2'), ('A2', 'A3 C4 E4', 'E2'), ('D3', 'F#3 A3 C4', 'A2'), ('G2', 'G3 B3 D4', 'D3')]
MEL_C = ['D5 D5 E5 F#5 . G5', 'A5 . G5 F#5 . E5', 'F#5 F#5 G5 A5 . C6', 'B5 . A5 G5 . .', 'G5 G5 A5 B5 . D6', 'C6 . B5 A5 . G5', 'F#5 . A5 C6 . F#5', 'G5 . B5 G5 . -']          # la cueca
AC_C = [('G2', 'G3 B3 D4', 'D3'), ('D3', 'F#3 A3 C4', 'A2'), ('D3', 'F#3 A3 C4', 'F#2'), ('G2', 'G3 B3 D4', 'B2'), ('G2', 'G3 B3 D4', 'D3'), ('C3', 'G3 C4 E4', 'G2'), ('D3', 'F#3 A3 C4', 'A2'), ('G2', 'G3 B3 D4', 'D3')]
SECC = dict(a=(MELODIA, ACORDES), b=(MEL_B, AC_B), c=(MEL_C, AC_C)); MENOR = {'B': 'Bb', 'E': 'Eb', 'F#': 'F#'}
def al_menor(q): return ' '.join(x if x in '.-' else MENOR.get(x[:-1], x[:-1]) + x[-1] for x in q.split())
@lru_cache(None)
def tubo(f, seg, v, br, sem): return tubo_(f, seg, v, br, sem)
@lru_cache(None)
def perc(n, k=0): return dict(bombo=lambda: bombo_(), baqueta=lambda: baqueta(1.0, k), chin=lambda: chin(), chincito=lambda: chin(1.0, .16))[n]()
class Puerta:
    """Cuánto suena cada parte del organillo en cada momento: m = melodía, a = acompañamiento, b = bajo, r = bombo y platillos."""
    def __init__(s): s.L = []
    def pon(s, t0, t1, m=1.0, a=1.0, b=1.0, r=1.0): s.L.append((t0, t1, dict(m=m, a=a, b=b, r=r)))
    def __call__(s, t, q):
        g = 1.0
        for a, b, d in s.L:
            if a - .02 <= t < b - .02: g *= d[q]
        return g
def organillo(M, t0, compas, v=1.0, con=('melodia', 'segunda', 'bajo', 'ritmo'), octava=1.0, sec='a', P=None, menor=False, lento=1):
    """Un compás de la tonada en M a partir de t0. P = la puerta que le sube y le baja a cada parte."""
    P = P or (lambda t, q: 1.0); C = C8*lento; ME, AC = SECC[sec]; q = ME[compas % 8]; b, ac, b2 = AC[compas % 8]; q, b, ac, b2 = [al_menor(x) if menor else x for x in (q, b, ac, b2)]; q = q.split()
    if 'melodia' in con:
        for i, x in enumerate(q):
            t = t0 + i*C; g = P(t, 'm')
            if x in '.-' or g < .02: continue
            d = 1
            while i + d < 6 and q[i + d] == '.' and P(t + d*C, 'm') > .02: d += 1
            f = frec(nota(x))*octava; M.poner(tubo(f, d*C*.92, .8, 1.0, i), t, .20*v*g, .10, .22); M.poner(tubo(f*2, d*C*.80, .5, .6, i + 7), t, .055*v*g, .25, .25)
            if d > 1 and i == 0 and compas % 2 == 0: M.poner(tubo(f*2**(2/12), .05, .6, 1, 3), t - .045, .10*v*g, .10, .2)          # apoyatura
    if 'segunda' in con:
        ns = [frec(nota(x)) for x in ac.split()]
        for i in (1, 2, 4, 5): g = P(t0 + i*C, 'a'); g > .02 and [M.poner(tubo(f*2, C*.50, .6, .7, i + k), t0 + i*C, .055*v*g, -.25 + .12*k, .2) for k, f in enumerate(ns)]
    if 'bajo' in con:
        for i, x, y in ((0, b, .20), (3, b2, .17)): g = P(t0 + i*C, 'b'); g > .02 and M.poner(tubo(frec(nota(x)), C*1.4, .9, 1.2, 1 + i), t0 + i*C, y*v*g, 0, .10)
    if 'ritmo' in con:
        G = lambda i: P(t0 + i*C, 'r')*v
        for i, g in ((0, 1.0), (3, .8)): M.poner(perc('bombo'), t0 + i*C, .34*g*G(i), 0, .12)
        cu = sec == 'c'          # la cueca va cruzada: tres golpes largos contra dos
        for i, g in (((0, .6), (1.0, .4), (2.0, .9), (3.0, .5), (4.0, .9), (5.0, .5), (5.5, .4)) if cu else ((1.0, .5), (2.0, .7), (2.5, .5), (4.0, .5), (5.0, .8), (5.5, .5))): M.poner(perc('baqueta', int(i*2) % 3), t0 + i*C, .11*g*G(i), -.15, .14)
        M.poner(perc('chin'), t0 + 3*C, .085*G(3), .3, .2); M.poner(perc('chincito'), t0 + 2*C, .040*G(2), .3, .15)
def malabares(S, t0, t1, v=1.0, tir=.13, cae=.23):
    """Los sonidos del arcoíris: cada bola sale, cae en la otra mano y pasa por abajo."""
    k = 0
    while t0 + k*PA < t1 - .1: S.poner(lanza(1, k), t0 + k*PA + tir, .085*v, .35, .10); S.poner(ataja(1, k), t0 + k*PA + cae, .16*v, -.35, .10); S.poner(ataja(1, k + 2), t0 + k*PA, .10*v, .30, .08); k += 1

# ------------------------------------------------------------------------------ más música
def redoble_(M, t0, t1, v=1.0): M.poner(redoble(max(.12, t1 - t0 - .02), .10, 1.0, 17), t0, .15*v, -.1, .16)          # el del trapecista
def golpe_(M, t, v=1.0, ac='G3 B3 D4', bajo='G2', largo=.5):
    """Bombo, platillo y todo el organillo encima: lo que suena con la luz roja."""
    M.poner(perc('bombo'), t, .60*v, 0, .2); M.poner(chin(1.0, .55), t, .26*v, .25, .3); M.poner(tubo(frec(nota(bajo)), largo, .9, 1.2, 1), t, .26*v, 0, .14); [M.poner(tubo(frec(nota(x))*o, largo*.8, .7, .9, k), t, .085*v, -.3 + .2*k, .25) for k, x in enumerate(ac.split()) for o in (1, 2)]
def tachan(M, t, v=1.0):
    """¡Ta-chán!: el quinto y el primero, con platillo que queda sonando."""
    for dt, ac, d, g in ((-.18, 'D4 F#4 A4 C5', .12, .8), (0, 'G4 B4 D5 G5', 1.05, 1.0)): [M.poner(tubo(frec(nota(x)), d, .8, 1.0, k), t + dt, .11*v*g, -.3 + .2*k, .3) for k, x in enumerate(ac.split())]
    M.poner(perc('bombo'), t - .18, .34*v, 0, .15); golpe_(M, t, 1.05*v, largo=1.0); M.poner(chin(1.0, 1.5), t, .20*v, .3, .4); M.poner(tubo(frec(nota('G5')), .9, .8, 1.0, 2), t, .12*v, .2, .3)
def cajita(M, t0, t1, sec='a', desde=0, v=1.0, lento=2, menor=False, bajo_=True):
    """La misma tonada en una cajita de música, despacio."""
    c = 0
    while t0 + c*6*C8*lento < t1 - .05:
        q = SECC[sec][0][(desde + c) % 8]; b, ac, b2 = SECC[sec][1][(desde + c) % 8]; q, ac = (al_menor(x) if menor else x for x in (q, ac)); T0 = t0 + c*6*C8*lento
        for i, x in enumerate(q.split()):
            t = T0 + i*C8*lento
            if x not in '.-' and t < t1 - .05: M.poner(campana(frec(nota(x))*2, 1.3, .7), t, .115*v, .12, .42); M.poner(campana(frec(nota(x)), 1.1, .6), t + .008, .05*v, .0, .4)
        if bajo_: [M.poner(marimba(frec(nota(x)), .9), T0 + i*C8*lento, .070*v, -.2, .35) for i, x in zip((0, 1, 2, 3, 4, 5), (ac.split() + ac.split()[::-1])) if T0 + i*C8*lento < t1 - .05]
        c += 1

# ------------------------------------------------------------------------------ voces y cosas
@lru_cache(None)
def vz(f0, f1, seg, v='ia', r=.30): return pico(voz(f0, f1, seg, v, ronco=r))
def hep(k=0): return vz(360 + 30*k, 560 + 40*k, .13, 'eo')
def risa_s(n=5, f=430, paso=.125): return une_(*[(vz(f*(1.10 - .03*i), f*.82, paso*.8, 'ea' if i % 2 else 'aa', .38), i*paso, .9 - .06*i) for i in range(n)])
def mmm(f=300, seg=.3, g=1.15): return pico(paso_bajo(voz(f, f*g, seg, 'uo', vib=.01, ronco=.22), 1900))
def uy_(f=520, seg=.30): return vz(f*1.25, f*.62, seg, 'ui', .35)
def oh__(f=340, seg=.25, g=1.45): return vz(f, f*g, seg, 'oa', .25)
def tarareo(ns, paso=C8, f=.5): return une_(*[(pico(paso_bajo(voz(frec(nota(x))*f, frec(nota(x))*f*1.01, d*paso*.9, 'aa', vib=.012, ronco=.15), 2400)), i*paso, .9) for x, i, d in ns])          # la-la-la
def hip_(k=0): return pico(mix(vz(420 + 60*k, 980 + 90*k, .085, 'ii', .4), np.concatenate([np.zeros(int(.03*SR)), pico(flama())*.55])))
def foc(n=1, f=1.0, paso=.095):          # Foquito: un zumbido chiquito que habla
    def u(k): m, t = T(.085); g = (1080 + 140*((k*3) % 4))*f*(1 + .28*t/.085); return pico(np.sign(np.sin(TAU_*np.cumsum(g)/SR))*(.55 + .45*np.sin(TAU_*92*t)) + .4*np.sin(TAU_*np.cumsum(2*g)/SR))*np.sin(np.pi*np.clip(t/.085, 0, 1))**.7
    return pico(paso_bajo(une_(*[(u(k), k*paso, 1 - .05*k) for k in range(n)]), 5200))
def foc_triste(): m, t = T(.42); g = 980*(1 - .42*t/.42)*(1 + .03*np.sin(TAU_*9*t)); return pico(paso_bajo(np.sign(np.sin(TAU_*np.cumsum(g)/SR))*(.6 + .4*np.sin(TAU_*70*t)), 3600)*np.sin(np.pi*t/.42)**.6)
def clic_(): return pico(mix(madera(1900, .03), golpe_seco(420, 260, .04, .6, 4200)*.6))          # cambia la luz
def bufa(seg=.9): n, t = T(seg); x = paso_banda(ruido(n, 31), 160, 1500)*(.55 + .45*np.sin(TAU_*23*t + 2*np.sin(TAU_*7*t))) + .55*paso_banda(ruido(n, 32), 60, 240); return pico(np.tanh(1.6*pico(x))*np.minimum(t/.05, 1)*np.clip((seg - t)/.22, 0, 1) + .35*pico(crepitar(seg, 160, 1.0))[:n])          # la llamarada
def rueda_(seg, v0=1.0, v1=1.0): n, t = T(seg); x = paso_banda(ruido(n, 24), 90, 620)*(.6 + .4*np.sin(TAU_*np.cumsum((v0 + (v1 - v0)*t/seg)*7.5)/SR)); return pico(x*np.minimum(t/.06, 1)*np.clip((seg - t)/.08, 0, 1))
def pelota_(f=1.0): return pico(mix(golpe_seco(190*f, 74*f, .16, .5, 1300), boing(150*f, 300*f, .20)*.55))          # la pelota grande bota
def boing_(k=0): return pico(mix(resorte(130 + 26*k, .62), pelota_(1 + .08*k)*.8))
def aro_v(seg=.5, f=900): n, t = T(seg); return pico((paso_banda(ruido(n, 41), f*.7, f*2.4)*.8 + .25*np.sin(TAU_*f*.5*t))*(.45 + .55*np.sin(TAU_*11*t)**2)*np.sin(np.pi*t/seg)**.6)          # algo que gira en el aire
def fuego_art(k=0): n, t = T(.75); return pico(mix(golpe_seco(200 - 14*k, 52, .24, .8, 1800), np.concatenate([np.zeros(int(.05*SR)), pico(crepitar(.62, 260, 1.0))*.6]), paso_banda(ruido(n, 50 + k), 1800, 9000)*np.exp(-t/.10)*.6))
def grillos(seg): n, t = T(seg); r = np.zeros(n); [np.add.at(r, slice(int(a*SR), min(n, int(a*SR) + int(.16*SR))), (np.sin(TAU_*f*np.arange(int(.16*SR))/SR)*(np.sin(TAU_*31*np.arange(int(.16*SR))/SR) > 0)*np.hanning(int(.16*SR)))[:max(0, min(n, int(a*SR) + int(.16*SR)) - int(a*SR))]) for f, p, o in ((4350, .62, .05), (4720, .81, .33)) for a in np.arange(o, seg - .05, p)]; return pico(r)
def lluvia_(seg): n, t = T(seg); return pico(paso_banda(ruido(n, 61), 900, 9500)*.7 + pico(crepitar(seg, 220, 1.0))*.35)*np.minimum(t/.35, 1)*np.clip((seg - t)/.5, 0, 1)
def gota_(k=0): return pico(pop(900 + 170*k, .07))
def pss(seg=.45): n, t = T(seg); return pico(paso_banda(ruido(n, 71), 3200, 12000)*np.exp(-t/(seg*.4))*np.minimum(t/.008, 1))
def clavas_(k=0): return pico(mix(madera(640 + 70*k, .10), madera(1180 + 90*k, .06)*.6, porrazo(.8)*.8))
def poste(): return pico(mix(metalico(410, .9, (1, 1.52, 2.31, 3.4, 4.9), 7), golpe_seco(160, 62, .16, .8, 2300)*.9, metalico(1750, .2, (1, 1.6), 22)*.35))
def bocina(k=0): return pico(sum(np.sign(np.sin(TAU_*f*T(.22)[1])) for f in (392 + 30*k, 494 + 30*k))*ap_(.22))
def ap_(seg): n, t = T(seg); return np.minimum(t/.01, 1)*np.clip((seg - t)/.03, 0, 1)
def silba(ns, paso=C8):          # silba la tonada, una nota por corchea (None = sigue la anterior)
    L = [];
    for i, x in enumerate(ns):
        if x: L.append([x, i*paso, paso*.92])
        elif L: L[-1][2] += paso
    return silbido(L)

def efectos(p, clip, I, D):
    """p(sonido, segundo del clip, volumen, lado, eco). Ella un poco a la izquierda, el rival a la derecha."""
    r, z, f = .24, -.12, .22
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .20, r)
    def pega(t, a=1.0, v=.75, k=0): p(porrazo(a), t, v, r); p(chilla(k, .16), t + .04, .20, r)
    def aire(t, f0=380, f1=2700, v=.40, seg=.24): p(fuu(seg, f0, f1, .6), t - seg*.75, v, z)
    def quema(t, n=4, paso=.34): p(fuego(n*paso + .4), t, .22, r); [p(uy_(560 + 40*k, .14), t + .35 + paso*k, .09, r) for k in range(n)]
    def botes(t, v=.30): p(pelota_(1.0), t, v, z)
    if clip not in ('Idle_loop', 'Camina_loop', 'Corre_loop', 'Baila_loop', 'Duerme_loop', 'Aturdido_loop'): pass
    if clip == 'Te_vio': v, a, h = I; p(alarma(), v, .22, 0, .3); p(oh__(430, .20, 1.6), v + .03, .30, z); p(clic_(), v, .3, -.3); p(mmm(330, .22, 1.2), v + .52, .22, z); p(aspira(.45, 330, 620), a + .02, .28, z); p(foc(2, 1.1), a + .15, .16, f); p(clic_(), h, .3, -.3); p(vz(420, 640, .16, 'ua'), h, .40, z, .3); p(vz(640, 700, .42, 'oa', .28), h + .17, .44, z, .35); p(foc(5, 1.15), h + .5, .18, f); p(papel(.3), h + .05, .16)
    elif clip == 'Bola_caliente': h = I[0]; p(clic_(), .44, .25, -.3); p(mmm(340, .18, 1.3), .55, .18, z); aire(h - .42, 350, 1700, .30, .2); p(lanza(1, 1), h - .36, .40, z); p(flama(), h, .46, r); pega(h, .85, .7); p(risa_s(3, 470), 1.85, .24, z)
    elif clip == 'Clavazo': p(botes and pelota_(.9), 1.02, .20, z); [(aire(t, 400 + 80*k, 2900, .46), p(clavas_(k), t, .72, r, .2), pega(t + .01, .95, .62, k)) for k, t in enumerate(I)]; p(hep(), I[0] - .16, .28, z); p(hep(2), I[1] - .16, .28, z); p(estrellas(4, .18), I[1] + .2, .062, r); p(risa_s(4, 450), 2.35, .24, z); p(pelota_(1.1), 3.55, .24, z)
    elif clip == 'Cinco_al_hilo': [(p(lanza(1, k), t - .26, .34, z), p(flama(), t, .30, r), p(porrazo(.7 + .05*k), t, .48, r), p(chilla(k % 3, .13), t + .03, .16, r), p(tubo(frec(nota(q)), .16, .8, 1.0, k), t, .20, r, .2)) for k, (t, q) in enumerate(zip(I, ('G4', 'A4', 'B4', 'C5', 'D5')))]; quema(I[-1] + .15, 4, .32); p(foc(2, .9), 2.75, .16, f); p(risa_s(4, 470), 3.05, .26, z)
    elif clip == 'Lluvia_de_bolas': [p(lanza(1, k), .30 + .22*k, .22, z) for k in range(4)]; p(hep(1), .86, .24, z); p(silba(('D5', None, 'E5', 'G5', None, 'E5', 'D5')), 1.32, .10, z, .3); [(p(tobogan(1900 - 120*k, 760, .30, .01, 5), t - .32, .08, r, .3), p(bum(.42), t, .42, r), p(flama(), t, .46, r), p(porrazo(.8), t, .40, r), p(chilla(k % 3, .14), t + .04, .13, r)) for k, t in enumerate(I)]; p(fuego(1.9), I[0], .34, r); p(risa_s(4, 440), 4.1, .24, z)
    elif clip == 'Clavas_que_vuelven': a, b = I; p(hep(), a - .5, .26, z); p(aro_v(.62, 760), a - .42, .30, .05); p(clavas_(0), a, .62, r); pega(a, .8, .55); p(aro_v(.62, 700), a + .18, .22, .4); p(mmm(300, .3, .9), a + .2, .18, z); p(clavas_(1), b, .66, r); pega(b, .9, .62, 1); p(aro_v(.4, 820), b + .06, .24, 0); p(ataja(1, 1), b + .5, .3, z); p(ataja(1, 2), b + .6, .3, z); p(risa_s(3, 460), 3.05, .24, z)
    elif clip == 'Luz_roja':
        h, q = I; [p(vz(a, b, .20, v, .3), t, .34, z, .25) for a, b, v, t in ((400, 380, 'uo', h - 1.333), (440, 420, 'oe', h - .889), (480, 470, 'ee', h - .444))]; [p(clic_(), t, .25, -.3) for t in (h - 1.333, h)]; p(silbato_(), h - .02, .24, f, .3); p(vz(560, 430, .32, 'ao', .35), h + .02, .46, z, .35); [p(chilla(1, .08), t, .10, r) for t in (h + .30, h + .48, h + .64)]; p(tubo(frec(nota('D4')), .10, .7, 1, 1), q - .16, .0, r); p(silbato_(), q - .06, .16, f); p(bufa(.62), q - .10, .80, .1); p(flama(), q, .50, r); p(bum(.7), q, .42, r); quema(q + .1, 5, .30); p(risa_s(5, 450), q + .85, .26, z)
    elif clip == 'Malabar_con_publico': h, a, b, c = I; p(vz(420, 640, .35, 'ae'), .62, .26, z); p(pelota_(.8), 1.10, .20, z); p(tela(.2), h, .34, r); p(chilla(1, .2), h + .03, .22, r); p(hep(), a - .14, .34, z); p(tobogan(420, 1500, .42, .02, 6), a, .16, r, .3); p(chilla_largo(.7), a + .08, .16, r); p(tela(.2), b, .3, r); p(hep(2), b + .16, .34, z); p(tobogan(480, 1800, .5, .02, 6), b + .30, .16, r, .3); p(tobogan(1800, 300, .55, .02, 6), c - .58, .14, r, .3); p(mmm(330, .5, 1.0), 3.4, .20, z); cae(c, 2, 1.0); p(bum(.7), c, .42, r); p(oh__(420, .20, .8), c + .30, .26, z); p(estrellas(5, .18), c + .4, .074, r); p(risa_s(3, 420), c + .8, .20, z)
    elif clip == 'Salto_por_el_aro': h = I[0]; p(aro_v(.42, 820), .52, .26, z); p(aro_v(.55, 900), .66, .26, .2); p(flama(), .92, .22, z); p(flama(), 1.20, .20, .4); p(hep(1), 1.30, .26, z); p(flama(), 1.66, .40, 0); p(plop(), 1.70, .30, 0); p(flama(), 1.76, .34, .4); aire(h, 400, 3000, .44); pega(h, 1.0, .82); p(estrellas(5, .18), h + .25, .081, r); p(vz(460, 640, .18, 'oe', .3), h + .52, .36, .3, .3); p(vz(640, 600, .22, 'ee', .3), h + .68, .32, .3, .3); p(flama(), 3.50, .30, .4); p(flama(), 3.62, .30, z); p(pelota_(1.0), 4.0, .2, z)
    elif clip == 'Aro_apretado': h = I[0]; p(aro_v(.5, 1000), .50, .24, z); p(hep(), h - .42, .26, z); p(aro_v(.42, 860), h - .38, .32, .05); p(metalico(1350, .35, (1, 1.6, 2.4), 14), h + .14, .36, r); pega(h + .14, .6, .42); p(vz(520, 760, .22, 'ea'), h + .20, .36, z, .3); p(tada(), h + .30, .12, z, .3); [p(pisoton(), t, .20, r) for t in (h + .48, h + .78, h + 1.08, h + 1.38)]; [p(chilla(k % 3, .10), h + .36 + .30*k, .10, r) for k in range(4)]; p(risa_s(4, 470), 2.2, .24, z); p(aro_v(.44, 900), 3.02, .24, 0)
    elif clip == 'Ula_ula': p(aro_v(.5, 900), .70, .22, z); p(aro_v(.5, 1000), .85, .22, z); p(mmm(330, .24, 1.3), .5, .20, z); [(p(fuu(.24, 420 + 60*k, 2600, .5), t - .10, .44, 0), p(flama(), t, .62, 0), p(hep(k), t - .02, .30, z)) for k, t in enumerate(I)]; [(pega(t, .8, .5, k), p(caida(), t + .62, .42, (-.4, 0, .4)[k])) for k, t in enumerate((2.17, 2.22, 2.26))]; [p(aro_v(.22, 980), 1.2 + .22*k, .10, z) for k in range(11)]; p(risa_s(4, 440), 3.35, .24, z)
    elif clip == 'Trago_de_fuego': h = I[0]; p(tela(.1), .5, .14, z); p(mmm(380, .2, 1.3), .72, .22, z); p(mastica(2), 1.02, .40, z); p(tobogan(500, 1900, .30, .02, 8), 1.34, .13, z); p(pss(.5), 1.40, .16, z); p(vz(520, 900, .24, 'ia', .4), 1.38, .34, z); p(aspira(.30, 330, 560), h - .32, .34, z); p(bufa(1.05), h - .04, .95, .05); p(flama(), h, .55, z); p(bum(.7), h + .14, .40, r); pega(h + .16, .9, .55); quema(h + .5, 6, .34); p(suspiro_(.3), 3.1, .26, z); [p(suspiro_(.12), 3.32 + .24*k, .20, z) for k in range(4)]; p(alitas(.9), 3.3, .14, f); p(risa_s(3, 430), 4.45, .22, z)
    elif clip == 'Pelotazo': h = I[0]; p(rueda_(.55, .5, .8), .52, .22, z); p(hep(1), 1.04, .28, z); p(rueda_(1.3, 1.0, 1.7), 1.12, .52, .05); p(vz(420, 760, .5, 'ia', .3), 1.10, .22, z); pega(h, 1.2, .95); p(plaf(.6), h + .02, .50, r); p(bum(.6), h, .40, r); p(ras(.35, 1500), 2.05, .30, .4); p(rueda_(2.2, 1.1, .7), 2.4, .26, .1); p(plop(), 3.02, .40, r); p(estira(.3, 120, 330), 2.72, .14, r); p(estrellas(4, .18), 3.3, .062, r); p(risa_s(4, 460), 3.2, .26, z)
    elif clip == 'Rebote': a, b, c = I; p(estira(.3, 110, 260), .92, .16, z); [(p(boing_(k), t, .62, (-.05, .08, r)[k], .2), p(bum(.5), t, .40, .05), p(tierra(), t, .20, .1)) for k, t in enumerate(I)]; [p(tobogan(420 + 60*k, 900 + 80*k, .30, .02, 6), t + .10, .08, 0, .3) for k, t in enumerate((1.24, a, b))]; [p(chilla(k, .12), t + .04, .13, r) for k, t in enumerate((a, b))]; pega(c, 1.1, .85); p(chilla_largo(.4), c + .05, .12, r); p(hep(2), 3.50, .24, z); p(tobogan(520, 1300, .5, .02, 6), 3.62, .10, 0, .3); p(plop(), 3.82, .30, r); p(boing_(1), 4.42, .34, z)
    elif clip == 'Foquitazo': h = I[0]; p(foc(2), .62, .20, f); p(mmm(360, .2, 1.25), .78, .20, z); p(alitas(.55), 1.12, .26, .1); p(infla_(.22), h - .20, .22, r); p(pico(mix(golpe_seco(420, 140, .20, .9, 8000), metalico(2400, 1.0, (1, 1.5, 2.2, 3.1), 4)*.5)), h, .80, .15, .5); p(tobogan(3400, 1500, .7, .01, 5), h + .02, .10, .1, .5); p(chilla(1, .25), h + .05, .22, r); p(foc_triste(), h + .62, .16, .1); p(alitas(.6), h + .5, .16, .1); p(vz(400, 560, .22, 'ea'), 2.7, .24, z); p(foc(4, 1.1), 3.12, .20, f)
    elif clip == 'Sombrero_prestado': h = I[0]; p(tela(.15), .5, .16, z); p(hep(), 1.02, .28, z); p(aro_v(.72, 520), 1.04, .36, .05); p(tobogan(260, 620, .5, .02, 6), 1.1, .10, .1, .3); p(plop(), h + .01, .85, r); p(caida(), h + .02, .50, r); p(paso_bajo(chilla(1, .3), 900), h + .2, .30, r); [p(paso_bajo(porrazo(.6), 700), h + .42 + .24*k, .26, r) for k in range(4)]; p(risa_s(9, 440, .13), h + .16, .36, z); p(clic_(), 3.0, .30, z); p(aro_v(.46, 620), 3.02, .32, .05); p(tela(.12), 3.48, .22, z)
    elif clip == 'Semaforazo': h = I[0]; p(golpe_seco(240, 120, .10, .6, 2200), .52, .30, z); p(aspira(.35, 300, 420), .7, .2, z); [p(estira(.22, 180, 260 + 30*k), 1.02 + .24*k, .08, z) for k in range(4)]; p(uy_(480, .30), 1.74, .38, z); p(tobogan(900, 240, .50, .02, 5), h - .52, .14, .1, .3); p(poste(), h, .95, r, .3); pega(h, 1.25, .90); p(bum(.7), h, .40, r); p(estrellas(6, .18), h + .3, .087, r); p(vz(500, 380, .30, 'ou', .3), h + .24, .30, z); p(metalico(520, .5, (1, 1.5, 2.4, 3.3), 10), h + .86, .34, .1); p(risa_s(3, 400), 3.3, .22, z)
    elif clip == 'Aplausos': h = I[0]; p(tela(.2), .55, .16, z); p(vz(400, 560, .5, 'aa', .22), h + .3, .18, z); [p(aplauso(.8), h + .03 + .10*k + .02*(k % 3), .10 + .06*math.sin(PI_*min(1, k/14)), r - .5*(k % 3)/3, .25) for k in range(15)]; p(vz(480, 700, .5, 'ao', .3), h + .32, .14, r, .4); p(brillitos(('G5', 'B5', 'D6', 'G6')), h, .22, z, .3); p(brillitos(('A5', 'C6', 'E6', 'A6')), h + .89, .18, z, .3); p(oh__(420, .16, 1.5), 2.92, .22, r); p(foc(3, 1.1), 2.2, .14, f); p(corazon(), 2.05, .20, z)
    elif clip == 'Gran_final':
        h = I[0]; p(vz(420, 520, .14, 'aa'), .30, .26, z); p(vz(520, 640, .5, 'aa', .25), .48, .38, z, .35); [p(lanza(1, k), 1.04 + .13*k, .28, z) for k in range(5)]; [p(aro_v(.5, 700 + 60*k), t, .24, (-1)**k*.2) for k, t in enumerate((1.55, 1.70, 1.85, 2.05, 2.2, 2.35, 2.6))]; [p(aro_v(.46, 620 + 40*k), 2.8 + .36*k, .08 + .014*k, .4*(-1)**k) for k in range(10)]; p(fuego(3.6), 2.9, .22); p(aspira(.8, 300, 560), h - .95, .36, z); p(tobogan(300, 1600, .9, .02, 9), h - 1.0, .10, 0, .3)
        p(bum(1.5), h, .95, 0, .4); p(bufa(1.4), h - .03, 1.0, 0, .3); p(flama(), h, .7, -.3); p(flama(), h + .06, .6, .3); p(chilla_largo(.9), h + .06, .20, r); cae(h + .77, 2, .7); p(fuego(2.2), h, .55); [p(fuego_art(k), h + .76 + .16*k, .22, (-1)**k*.4, .3) for k in range(3)]; p(vz(440, 500, .13, 'aa'), h + .56, .30, z); p(vz(560, 720, .55, 'aa', .25), h + .74, .46, z, .4)
        p(grillos(1.9), 7.75, .07, .3, .3); p(mmm(330, .3, .8), 8.60, .24, z); [p(aplauso(.5), 8.76 + .19*k, .13, f, .15) for k in range(5)]; p(foc(5, 1.15), 8.85, .22, f); p(oh__(400, .24, 1.35), 9.08, .26, z); p(corazon(), 9.3, .26, z)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Idle_loop': p(mmm(330, .3, 1.15), 1.3, .12, z); p(foc(2), 2.4, .10, f); p(corazon(), 3.2, .10, z)
    elif clip == 'Camina_loop': p(rueda_(2.6, .8, .8), 0, .16); [p(paso_(k, 280), .167*k, .10, z) for k in range(16)]; p(tarareo((('G4', 0, 2), ('D4', 2, 1), ('B3', 3, 2), ('D4', 5, 1), ('G4', 6, 2), ('A4', 8, 1), ('B4', 9, 3))), 0, .16, z)
    elif clip == 'Corre_loop': p(rueda_(2.6, 1.6, 1.6), 0, .32); [p(paso_(k, 300), .111*k, .13, z) for k in range(24)]; p(vz(480, 640, .4, 'ia', .3), .3, .22, z); [p(clic_(), C8*k, .10, -.2) for k in range(12)]; p(alitas(2.4), .1, .12, f); p(fogata(2.6), 0, .10)
    elif clip == 'Se_le_cae': ca, b1, b2, b3, ba, vu = I; p(vz(430, 330, .16, 'oo'), ca + .05, .26, z); [p(golpe_seco(300 - 30*k, 150, .08, .7, 2600), t, .55 - .12*k, -.3, .2) for k, t in enumerate((b1, b2, b3))]; p(oh__(420, .14, 1.4), b1 + .06, .26, z); p(silba(('G5', None, 'D5', 'B4', None, 'D5', 'G5', None, 'A5', 'B5')), 2.86, .16, z, .3); p(foc(3, .9), 2.0, .16, f); p(foc(2, .8), 3.4, .12, f); p(ras(.4, 1300), ba + .02, .16, -.3); p(fuu(.3, 420, 1900, .5), vu - .05, .30, -.2); p(tobogan(420, 1100, .5, .02, 6), vu, .08, -.1, .3); p(ataja(1, 1), vu + .89, .34, z); p(mmm(330, .3, 1.25), 5.75, .24, z)
    elif clip == 'Torre_de_bolas': [(p(golpe_seco(330 + 40*k, 200, .06, .7, 2600), t, .34, z), p(tubo(frec(nota(q)), .30, .8, 1.0, k), t, .24, .05, .3)) for k, (t, q) in enumerate(zip(I[:5], ('G4', 'B4', 'D5', 'G5', 'B5')))]; p(alitas(.35), I[5] - .34, .16, f); p(foc(4, 1.15), I[5], .22, f); [p(estira(.24, 200, 300 + 30*k), 2.55 + .30*k, .07, z) for k in range(3)]; ac = I[6]; [p(aspira(.16, 330 + 60*k, 420 + 70*k), ac - .62 + .22*k, .26 + .05*k, z) for k in range(3)]; p(achis(), ac, .95, z, .25); p(bufa(.35), ac + .02, .45, z); [p(tobogan(420 + 60*k, 1700 + 120*k, .34, .02, 7), ac + .04 + .02*k, .06, (-1)**k*.3, .3) for k in range(3)]; [p(fuego_art(k), ac + .30 + .12*k, .34, (-1)**k*.35, .4) for k in range(3)]; p(foc_triste(), ac + .5, .16, f); p(snif(), 4.85, .30, z); p(mmm(300, .2, .85), 5.05, .2, z)
    elif clip == 'Hipo_de_fuego': [(p(hip_(k), t, .52 + .08*k, z), p(bufa(.22 + .05*k), t + .03, .22 + .10*k, z)) for k, t in enumerate(I[:4])]; p(mmm(360, .18, 1.4), I[0] + .3, .18, z); p(mmm(340, .3, 1.0), I[2] + .24, .22, z); p(llorar(.6), I[3] + .28, .16, z, .3); bu, re = I[4:]; p(vz(900, 620, .30, 'uu', .5), bu, .50, .1, .3); p(foc(1, .55), bu, .30, .1); p(vz(560, 1050, .36, 'ia', .5), bu + .06, .46, z, .2); p(pelota_(1.0), bu + .36, .32, z); p(oh__(360, .30, 1.4), re + .12, .26, z); p(foc(4, 1.1), re + .3, .18, f); p(vz(420, 620, .22, 'ei', .25), re + .55, .28, z)
    elif clip == 'Foquito_se_apaga':
        ap, pa, ch, lu, be = I; [p(clic_(), ap - .5 + .11*k, .12, f) for k in range(5)]; p(tobogan(900, 180, .40, .02, 6), ap, .13, f, .3); p(pss(.3), ap, .12, f); p(oh__(420, .20, 1.3), ap + .12, .26, z); [p(foc_triste(), t, .20, -.05, .25) for t in (ap + 1.0, ap + 1.62, ap + 2.3)]; p(mmm(290, .5, .85), pa - .1, .26, z); p(mmm(300, .45, 1.1), pa + .75, .22, z); p(pss(.25), pa + 1.56, .16, z); p(flama(), pa + 1.6, .20, z); p(fogata(1.6), pa + 1.6, .08, z); p(tin(1760, .5), ch, .12, 0, .3)
        [p(clic_(), lu - .24 + .08*k, .14, 0) for k in range(4)]; p(brillitos(('G5', 'B5', 'D6', 'G6', 'B6')), lu, .36, 0, .4); p(tin(2349, .8), lu + .02, .16, 0, .4); p(foc(6, 1.2), lu + .1, .28, 0); p(alitas(1.4), lu + .3, .20, .1); p(vz(430, 640, .30, 'aa', .25), lu + .12, .32, z); p(foc(3, 1.3, .08), be - .5, .2, .1); p(pico(pop(1500, .06)), be + .11, .34, 0); p(corazon(), be + .16, .34, 0, .3); p(mmm(330, .55, 1.15), be + .3, .28, z)
    elif clip == 'Se_pinta': sa, pi_, li, gu = I; p(tela(.1), sa - .1, .16, z); [p(ras(.10, 3400), pi_ + .22*k, .12, .1) for k in range(6)]; p(tarareo((('B4', 0, 1), ('D5', 1, 1), ('G4', 2, 2), ('B4', 4, 1), ('A4', 5, 1), ('G4', 6, 2))), pi_ - .2, .15, z); p(mmm(340, .3, 1.2), li, .22, z); p(tin(2637, .7), li + .82, .30, .1, .4); p(vz(440, 660, .36, 'aa', .22), gu + .04, .30, z); p(brillitos(('D6', 'G6', 'B6')), gu, .26, 0, .4); p(foc(3, 1.1), gu + .2, .18, -.2)
    elif clip == 'Publico_de_piedras': ba, ve, es, a, b, c, be, sb = I; p(pelota_(1.1), ba - .3, .22, z); p(pisoton(), ba, .26, z); p(rueda_(.7, .9, .4), ba - .2, .16, .3); p(vz(430, 640, .45, 'aa', .22), ba + .5, .32, z, .3); p(grillos(1.35), 2.75, .085, .3, .3); p(mmm(300, .24, 1.3), es - .1, .20, z); p(mmm(270, .2, .9), es + .4, .2, z); [(p(golpe_seco(210, 90, .10, .8, 1800), t, .46, -.3), p(coco(), t + .02, .46, (.35, .25, .15)[k], .2)) for k, t in enumerate((a, b, c))]; [p(aplauso(.45), a + .05 + .16*k, .09, .3, .15) for k in range(9)]; p(oh__(420, .24, 1.5), a + .14, .28, z); p(vz(400, 560, .24, 'aa'), b + .16, .26, z); [p(pico(pop(1300, .06)), t, .30, z) for t in (be + .1, be + .78)]; p(risa_s(4, 470), be + .9, .22, z)
    elif clip == 'Pasa_el_sombrero': ba, pi_, cl, be, vu, sb = I; p(pisoton(), ba, .26, z); p(rueda_(.7, .9, .4), ba - .2, .16, .3); p(vz(410, 620, .3, 'ea', .2), 1.6, .24, z); p(mmm(330, .28, 1.35), pi_ + .05, .22, z); p(mmm(340, .28, 1.35), pi_ + .60, .20, z); p(grillos(1.1), 2.75, .055, .3, .3); p(mmm(280, .5, .75), pi_ + 1.5, .26, z); p(alitas(.5), cl - .5, .14, f); p(tin(2093, .8), cl, .46, 0, .4); p(tin(3136, .5), cl + .10, .18, 0, .4); p(foc(3, 1.15), cl - .3, .18, f); p(oh__(420, .24, 1.4), cl + .10, .28, z); p(aspira(.3, 330, 520), cl + .62, .2, z); p(pico(pop(1400, .06)), be + .02, .30, z); p(corazon(), be + .1, .28, z, .3); p(mmm(310, .6, 1.12), be + 1.05, .28, z); p(foc(4, 1.2), be + 1.2, .20, f); p(corazon(), be + 1.2, .24, f, .3); p(pelota_(1.0), sb, .26, z)
    elif clip == 'Llueve': a, b, co, pa = I; p(gota_(0), a, .55, 0, .3); p(mmm(340, .18, 1.4), a + .12, .22, z); p(pss(.55), b, .42, .1); p(gota_(2), b - .01, .34, .1); p(vz(620, 980, .36, 'ia', .45), b + .06, .40, z); p(tela(.25), co, .24, z); p(plop(), co + .12, .30, z); p(lluvia_(max(.6, pa - co + .3)), co - .15, .16); [p(gota_(k % 4), co + .3 + .23*k, .16, .5*math.sin(k*2.1), .3) for k in range(12)]; [p(foc_triste(), t, .10, f) for t in (co + .8, co + 1.9)]; p(mmm(330, .24, 1.2), pa - .5, .2, z); p(vz(440, 680, .4, 'aa', .22), pa + .16, .36, z, .3); p(foc(4, 1.15), pa + .4, .2, f); [p(lanza(1, k), pa + .06 + .04*k, .2, z) for k in range(4)]
    elif clip == 'Aburrida': se, su, gi = I; p(pelota_(.8), se, .20, z); [(p(lanza(1, k), t + .08, .12, z), p(ataja(1, k), t + .64, .20, z)) for k, t in enumerate((1.33, 2.0, 2.67))]; p(mmm(270, .5, .82), 1.5, .2, z); p(aspira(.4, 260, 330), su - .45, .22, z); p(suspiro_(.6), su - .02, .40, z); p(oh__(360, .22, 1.3), gi, .24, z); p(alitas(.7), gi + .1, .18, f); p(brillitos(('G5', 'B5', 'D6', 'G6')), gi + .32, .22, .1, .4); p(foc(3, 1.2), gi + .45, .22, f); p(risa_s(3, 460), gi + .62, .22, z)
    elif clip == 'Rabieta': e, *pt, ca = I; p(mmm(230, .4, .9), e, .30, z); p(pss(1.9), e + .05, .10, z); p(pss(.7), e + .1, .16, z); [(p(pelota_(.8 + .05*k), t, .50, z), p(vz(520 - 30*(k % 2), 360, .16, 'aa', .6), t + .01, .40, z)) for k, t in enumerate(pt)]; p(bocina(), pt[0], .10, -.3); p(foc(2, .8), pt[0] + .1, .14, f); p(mmm(330, .22, 1.2), ca, .24, z); p(risa_s(4, 420, .14), ca + .42, .24, z); p(clic_(), ca + .4, .2, -.3)
    elif clip == 'Bloqueo': a, g = I; p(pelota_(.8), .3, .2, z); p(oh__(460, .14, 1.3), .15, .24, z); p(fuu(.2, 500, 2400, .6), g - .16, .34, .2); p(boing_(2), g, .85, 0, .25); p(porrazo(.8), g, .45, .1); p(vz(400, 520, .16, 'eo'), g + .04, .26, z); p(risa_s(3, 450), g + .55, .28, z); p(pelota_(1.1), g + 1.0, .24, z)
    elif clip == 'Golpe': p(porrazo(1.0), .05, .8, r); p(vz(560, 380, .2, 'ai', .45), .08, .32, z)
    elif clip == 'Golpe_fuerte': h, s0, *b = I; to = b[:5]; q, sb = b[5], b[6]; p(porrazo(1.3), h, .95, .1); p(vz(640, 420, .42, 'aa', .45), h + .03, .38, z); p(caida(), s0, .95, z); p(bum(.6), s0, .42, z); p(rueda_(.7, 1.0, .3), .2, .20, .3); [(p(golpe_seco(420 - 24*k, 230, .07, .7, 3000), t, .52, z), p(tubo(frec(nota(n_)), .16, .8, 1.0, k), t, .22, z, .2), p(vz(520 - 20*k, 420, .08, 'uu', .4), t + .03, .16, z)) for k, (t, n_) in enumerate(zip(to, ('D5', 'C5', 'B4', 'A4', 'G4')))]; p(coco(), q, .34, z, .2); p(foc(2, 1.1), q + .1, .22, z); p(mmm(280, .4, .8), q + .25, .28, z); p(mmm(330, .35, 1.15), q + .8, .22, z); p(vz(400, 560, .2, 'ua', .3), sb - .4, .28, z); p(pelota_(1.0), sb, .3, z)
    elif clip == 'Baila_loop': [p(pisoton(), t, .16 + .06*(k % 3 == 0), z) for k, t in enumerate(np.arange(0, D - .05, C8*1.5))]; [p(aplauso(.6), C8*(3*k + 2), .10, .35, .15) for k in range(int(D/C8/3))]; p(vz(480, 760, .5, 'ii', .3), .9, .22, z, .3); p(hep(1), 2.6, .24, z); p(foc(4, 1.1), 1.8, .16, f); p(tela(.2), 1.2, .10, z); p(tela(.2), 2.5, .10, z)
    elif clip == 'Duerme_loop': [p(paso_bajo(ronquido(), 900), .35 + 2.667*k, .36, z, .2) for k in range(int(D//2.667) + 1)]; [p(clic_(), t, .10, -.3) for t in np.arange(0, D - .05, 2*C8)]; p(grillos(D), 0, .045, .3, .3); p(foc(1, .55)*.8, 1.9, .10, 0); p(mmm(270, .5, .9), 3.3, .14, z)
    elif clip == 'Victoria': *cz, po, ve = I; [(p(plop(), t, .36, z), p(tubo(frec(nota(q)), .22, .8, 1.0, k), t, .26, .05, .3)) for k, (t, q) in enumerate(zip(cz, ('G4', 'B4', 'D5', 'G5', 'B5')))]; p(hep(), cz[0] - .2, .24, z); p(tela(.15), po - .2, .2, z); p(flama(), po + .06, .60, z); p(bufa(.5), po + .05, .34, z); p(vz(440, 500, .13, 'aa'), po - .10, .30, z); p(vz(560, 720, .6, 'aa', .25), po + .08, .46, z, .4); [p(fuego_art(k), po + .25 + .42*k, .36, (-1)**k*.4, .4) for k in range(4)]; p(papel(.5), po + .12, .18); p(fogata(2.4), po + .1, .12, z); [p(aplauso(.8), po + .4 + .11*k + .02*(k % 3), .07, .6*math.sin(k*1.7), .3) for k in range(20)]; p(foc(5, 1.15), po + .8, .2, f); p(corazon(), ve + .55, .24, z)
    elif clip == 'Aturdido_loop': p(estrellas(7, .2), 0, .124, .1); p(mmm(270, .7, .7), .3, .26, z); p(aro_v(2.4, 600), 0, .10)
    elif clip == 'Muerte':
        h, ca, *bo, fq, oj = I; p(porrazo(1.2), h, .90, .1); p(vz(640, 460, .30, 'aa', .4), h + .03, .34, z); p(vz(480, 300, .62, 'aa', .22), h + .42, .36, z, .4); p(tobogan(700, 260, .35, .02, 5), ca - .34, .12, z, .3); p(caida(), ca, .95); p(bum(.6), ca, .42); p(rueda_(.9, .8, .2), ca - .1, .16, -.3); p(tela(.2), ca + .3, .16, .2); [(p(golpe_seco(300 - 20*k, 150, .08, .7, 2600), t, .44, (-.3, 0, .3, -.4, .5)[k], .2), p(golpe_seco(320 - 20*k, 170, .06, .6, 2400), t + .42, .20, (-.3, 0, .3, -.4, .5)[k], .2)) for k, t in enumerate(bo)]; p(alitas(.8), fq - .8, .16, .1); [p(foc_triste(), t, .20, .05, .3) for t in (fq + .4, fq + 1.05)]
        p(pico(pop(700, .05)), oj - .04, .30, .15); p(mmm(330, .16, 1.4), oj + .1, .18, .15); p(mmm(290, .3, .75), oj + .85, .26, .15); p(pico(pop(420, .05)), oj + 1.45, .2, .15); p(vz(420, 250, .5, 'aa', .2), oj + 1.55, .28, .15, .4)
PI_ = math.pi
def infla_(seg=.3): n, t = T(seg); g = 260 + 700*(t/seg)**1.4; return pico(np.tanh(2*np.sin(TAU_*np.cumsum(g)/SR))*(.6 + .4*np.sin(TAU_*24*t))*np.minimum(t/.02, 1)*np.clip((seg - t)/.03, 0, 1))
def libres():
    """Cuándo cada clip deja de malabarear porque necesita las manos: se le pregunta a cada pose."""
    import malabarista_ataques as A, malabarista_ataques2 as A2, malabarista_vida as V, malabarista_cuerpo as L, malabarista_clips as K
    o, ac, orig = {}, [None], L.malabares
    def espia(t, q, libre=(), *a, **k): o.setdefault(ac[0], [[float(x) for x in p_] for p_ in libre]); return orig(t, q, libre, *a, **k)
    ms = [m for m in (A, A2, V, L, K) if hasattr(m, 'malabares')]; [setattr(m, 'malabares', espia) for m in ms]
    for c in K.todos(): ac[0] = c.nombre; c.pose(0.0)
    [setattr(m, 'malabares', orig) for m in ms]; return o, {k: [float(x) for x in v] for k, v in K.estados().items()}

def musica(M, video, G, t0, d, I_):
    """La tonada corre de punta a cabo; cada escena le abre y le cierra la puerta a lo que necesita."""
    P = Puerta(); total = float(t0[-1]); n = int(round(total/CP_)); orden = 'aabacbaacbab' if video == 'ataques' else 'aabcabacbaab'; sec = [orden[(c//8) % len(orden)] for c in range(n)]
    for i, e in enumerate(G):
        a, D, c, I = float(t0[i]), d[i], e['clip'], I_.get(e['clip'], []); q = lambda x0, x1, **k: P.pon(a + x0, a + min(x1, D), **k); s0 = dict(m=0, a=0, b=0, r=0)
        if video == 'ataques':
            if c == 'Te_vio': h = I[2]; q(I[0], h, **s0); redoble_(M, a + I[1], a + h, .8); golpe_(M, a + h, 1.0)
            elif c == 'Luz_roja': h, g = I; q(h - 1.333, h, m=.0, a=.6, b=.8, r=.5); [M.poner(tubo(frec(nota(x)), .30, .8, 1.0, k), a + h - 1.333 + .444*k, .20, .1, .25) for k, x in enumerate(('D5', 'E5', 'F#5'))]; q(h, h + 1.333, **s0); golpe_(M, a + h, .9, 'D3 F#3 C4', 'D3', .16); golpe_(M, a + g, .9)
            elif c == 'Gran_final':
                h = I[0]; q(0, h, m=.95, a=.9, b=1.0, r=.6); q(h - 2.667, h, m=0, a=.55, b=1.0, r=0); [M.poner(tubo(frec(nota(x)), C8*.9, .8, 1.1, k), a + h - 2.667 + C8*k, .10 + .008*k, .1, .25) for k, x in enumerate(('D5', 'Eb5', 'E5', 'F5', 'F#5', 'G5', 'G#5', 'A5', 'A#5', 'B5', 'C6', 'C#6'))]; redoble_(M, a + h - 2.667, a + h - .10, 1.25); q(h, 99, **s0); golpe_(M, a + h, 1.3); tachan(M, a + h + .76, 1.1); cajita(M, a + 8.889, a + D - .3, 'a', 0, .9, 1, False, False)
            else:
                h = I[0]; r0 = max(0.0, h - (e['tabla_aviso'] or 1.0)); q(r0, h, m=.0 if i % 2 else .55, a=.55, b=.8, r=.35); redoble_(M, a + r0, a + h, .95); al_ = dict(Malabar_con_publico=I[-1], Lluvia_de_bolas=I[0]).get(c, h); golpe_(M, a + al_, .95)
                if c in ('Clavazo', 'Ula_ula', 'Rebote'): [golpe_(M, a + t, .7, largo=.18) for t in I[1:]]
                if c == 'Malabar_con_publico': q(h, I[-1], m=1.0, r=.6)
                if c == 'Aplausos': q(h, 2.9, m=1.0); q(2.88, 3.3, **s0)
        else:
            if c == 'Te_vio': h = I[2]; q(I[0], h, **s0); redoble_(M, a + I[1], a + h, .8); golpe_(M, a + h, 1.0)
            elif c == 'Se_le_cae': q(I[0] + .1, I[5] + .88, **s0); [M.poner(tubo(frec(nota(x)), .20, .7, .8, k), a + t, .14, 0, .2) for k, (t, x) in enumerate(((I[0] + .12, 'F#4'), (I[0] + .34, 'F4')))]; [M.poner(tubo(frec(nota(x)), .12, .8, 1.0, k), a + t, .10, 0, .2) for k, (t, x) in enumerate(((1.95, 'G3'), (2.40, 'D3')))]; [M.poner(perc('baqueta', k % 3), a + 2.889 + C8*3*k, .10, -.1, .2) for k in range(3)]
            elif c == 'Torre_de_bolas': q(I[0] - .05, I[6] + .9, **s0); redoble_(M, a + I[5], a + I[6] - .05, .9); golpe_(M, a + I[6] + .30, .8)
            elif c == 'Hipo_de_fuego': [q(t, t + C8, **s0) for t in I[:4]]; q(I[3], I[5] + .1, **s0)
            elif c == 'Foquito_se_apaga': q(I[0], 99, **s0); cajita(M, a + I[0] + .444, a + I[3] - .1, 'b', 0, .95, 1.5); tachan_(M, a + I[3]); [organillo(M, a + I[3] + .444 + CP_*k, k, .62, ('melodia', 'segunda'), 1.0, 'a') for k in range(3) if I[3] + .444 + CP_*(k + .9) < D]
            elif c == 'Publico_de_piedras': q(I[1] + .3, I[6] + .1, **s0); tachan(M, a + I[1] + .02, .8)
            elif c == 'Pasa_el_sombrero': q(I[0] + .2, I[5], **s0); cajita(M, a + 1.333, a + 3.3, 'a', 0, .7, 1); cajita(M, a + I[2] + .444, a + I[4] - .1, 'b', 4, .95, 1.5)
            elif c == 'Llueve': q(I[1], I[3] + .16, **s0); [M.poner(pizz(frec(nota(x)), .3), a + I[2] + .2 + C8*k, .16, .2*(-1)**k, .3) for k, x in enumerate(('E5', 'B4', 'G4', 'E4', 'D#4', 'E4', 'G4', 'B4', 'E5', 'D5', 'B4', 'G4', 'F#4'))]
            elif c == 'Baila_loop': P.L.append((a, a + D, dict(m=0, a=0, b=0, r=0))); [organillo(M, a + CP_*k, 4 + k, 1.12, sec='c') for k in range(int(round(D/CP_)))]
            elif c == 'Aburrida': q(I[0], I[2] + .3, **s0); [organillo(M, a + 1.333 + 2*CP_*k, k, .55, ('melodia', 'bajo'), .5, 'a', None, False, 2) for k in range(1)]
            elif c == 'Se_pinta': q(0, I[2], r=.35, m=.75); q(I[2], I[3], r=.2, m=.0); golpe_(M, a + I[3], .7)
            elif c == 'Rabieta': q(I[0], I[6] + .7, **s0); [golpe_(M, a + t, .55, ('G3 A3 C#4', 'Ab3 Bb3 D4')[k % 2], ('G2', 'Ab2')[k % 2], .14) for k, t in enumerate(I[1:6])]
            elif c == 'Golpe_fuerte': q(0, I[8], **s0); [M.poner(tubo(frec(nota(x)), .16, .7, .8, k), a + .15 + .11*k, .12, 0, .2) for k, x in enumerate(('B4', 'A4', 'F#4', 'D4'))]
            elif c == 'Duerme_loop': q(0, 99, **s0); cajita(M, a, a + D - .1, 'a', 0, .85, 1.5)
            elif c == 'Victoria': q(I[0] - .05, I[5], **s0); redoble_(M, a + I[0], a + I[5] - .2, 1.0); tachan(M, a + I[5] + .10, 1.1); q(I[5], I[5] + .6, **s0)
            elif c == 'Muerte': q(0, 99, **s0); [organillo(M, a + I[1] + .222 + CP_*1.5*k, k, .72, ('melodia', 'bajo'), .5, 'a', None, True, 1.5) for k in range(2)]; M.poner(tubo(frec(nota('G3')), 1.0, .8, .9, 2), a + D - 1.25, .16, 0, .3); [M.poner(tubo(frec(nota(x)), .9, .6, .7, k), a + D - 1.25, .07, .1*k, .3) for k, x in enumerate(('B3', 'D4'))]
    for c in range(n):
        if any(P(c*CP_ + j*C8, x) > .02 for j in range(6) for x in 'mabr'): organillo(M, c*CP_, c % 8, 1.0, sec=sec[c], P=P)
CP_ = 6*C8
def tachan_(M, t): [M.poner(campana(frec(nota(x)), 1.4, .8), t + .05*k, .14, -.2 + .1*k, .4) for k, x in enumerate(('G5', 'B5', 'D6', 'G6'))]
def pista(video):
    import malabarista_video as V, malabarista_tabla as TB
    LI, I_ = libres(); G = V.guiones()[video]; d = [e['dura'] for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        e['tabla_aviso'] = TB.DE[e['clip']]['aviso'] if e['clip'] in TB.DE else 0; D, a, c = d[i], float(t0[i]), e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.16):
            if -.05 < t < D - .03 and v > 0: t = max(0.0, t); k = int((D - t + .25)*SR); x = np.asarray(x, float)[:k].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, a + t, v, lado, eco)
        efectos(p, c, I_.get(c, []), D)
        if c in ('Baila_loop', 'Duerme_loop', 'Corre_loop', 'Aturdido_loop', 'Muerte'): continue
        L = LI.get(c, []); quieto = (I_[c][0], I_[c][-1 if c == 'Te_vio' else 0] + (0 if c == 'Te_vio' else 6*C8)) if c in ('Te_vio', 'Luz_roja') else None; ta = [(0, L[0][0])] + [(L[0][1], D)] if L else ([(0, quieto[0]), (quieto[1], D)] if quieto else [(0, D)])
        for x0, x1 in ta:          # mientras malabarea, un «tic» por corchea
            if x1 - x0 > .3: malabares(S, a + math.ceil(x0/C8 - .01)*C8, a + min(x1, D), .72)
    musica(M, video, G, t0, d, I_); return cierra_(S, M, total, -19.6, 1.0 if video == 'ataques' else 1.12)
def cierra_(S, M, total, sonoridad=-16.5, mu=1.0):
    ir = respuesta_sala(.9, .45, 9); out = []
    for Z in (S, M): out.append(Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.9)
    e = paso_bajo(np.abs(out[0]).max(0), 6); x = out[0] + mu*out[1]/(1 + np.clip(e, 0, 1)*1.1); n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = paso_alto(x*np.minimum(1, (total - t)/.5).clip(0, 1)*np.minimum(1, t/.02), 62); gr, br, ai = paso_bajo(x, 210), paso_alto(x, 1100), paso_alto(x, 5200); return dominar(nivelar(x - gr*.42 + br*.42 - ai*.62), sonoridad, .80)          # que el organillo se oiga también en un teléfono
def junta(video, salida, crf=28):
    import malabarista_video as V
    G = json.load(open(f'{V.OUT}/{video}.json'))['escenas']; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.66:level=0:attack=2:release=60', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')
def muestra(compases=6):
    total = compases*6*C8; S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for c in range(compases): organillo(M, c*6*C8, c if c < compases - 1 else 7)
    malabares(S, 0, total); S.poner(fogata(total), 0, .035, 0, 0); [S.poner(cascabel(1, k), k*3*C8 + .02, .035, .1, .1) for k in range(compases*2)]; return cierra_(S, M, total)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'muestra': guardar(muestra(int(a[2]) if len(a) > 2 else 6), a[1])
    elif a[0] in ('ataques', 'vida'): guardar(pista(a[0]), a[1])
    else:
        _, I_ = libres(); Z = Mezcla(12, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco), a[0], I_.get(a[0], []), 11.0); guardar(Z.seco, a[1])
