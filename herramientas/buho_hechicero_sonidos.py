"""Sonidos del Búho Hechicero (108): uno por animación, sintetizados y puestos en los segundos exactos de cada gesto.

Cuatro sellos: el ulular grave y con aire de un búho viejo («hu, huuu»), el papel, la cera de las velas y una campanada honda que baja un
escalón con cada vela que se apaga: cuando llega abajo, revienta el eclipse. Al volar casi no suena, como los búhos de verdad.

Uso: python3 herramientas/buho_hechicero_sonidos.py <carpeta de salida> [Clip ...]
     python3 herramientas/buho_hechicero_sonidos.py --juego          los que usa el juego: juego/audio/efectos/buho_*.ogg y su volumen en indice.json

En el juego cada ataque se prepara más lento de lo que pega (PLAN en juego3d/combate/buho_hechicero.gd): acá se corren los sonidos igual.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, coro, platillo_inverso, crash, frec, nota
from raton_ladron_sonidos import N_, env, tin, tela, zum, caida, chillido, cruje, Pista, escribir
from erizo_espadachin_sonidos import habla
import buho_hechicero_clips as bc
import buho_hechicero_aire as ba

TAU = 2*math.pi
TALLA = 1.02                                                       # pecho grande: vocales más graves que las del erizo
def retarda(x, s): return np.pad(x, (N_(s), 0))
def suma(*L):
    """[(segundo, sonido, volumen)] en una sola señal."""
    n = max(N_(t) + len(x) for t, x, v in L); y = np.zeros(n)
    for t, x, v in L: j = N_(t); y[j:j + len(x)] += x*v
    return y


# ------------------------------------------------------------------ la voz
def hu(seg=.30, f=305, v=1.0, sem=1, sube=1.0, aire=1.0):
    """Un ulular: casi un silbido grave, redondo, con el aire del pico alrededor."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; g = np.exp(np.interp(u, [0, .16, .55, 1], [math.log(f*.90), math.log(f*1.02), math.log(f*sube), math.log(f*.93*sube)]))*(1 + .006*np.sin(TAU*5.2*t)*np.clip(t/.2, 0, 1)); ph = TAU*np.cumsum(g)/SR
    x = np.sin(ph) + .24*np.sin(2*ph + .5) + .09*np.sin(3*ph + 1.1) + .03*np.sin(4*ph); w = np.clip(t/.045, 0, 1)**1.4*np.clip((seg - t)/min(.12, seg*.45), 0, 1)**1.2; a = paso_banda(ruido(n, sem), f*.8, f*4.2)*.20*aire; return (np.tanh(x*.9)*.62 + a)*w*v
def ulula(v=1.0, f=300, sem=1): return suma((0, hu(.17, f*1.02, 1, sem), .75), (.235, hu(.10, f*.99, 1, sem + 1), .65), (.375, hu(.52, f*1.0, 1, sem + 2, 1.015), 1.0))*v
def ja_(k=5, f=285, cada=.2174, v=1.0, sem=4):
    """La risa: hu, hu, hu, cada vez más bajito."""
    return suma(*[(i*cada, hu(cada*.66, f*(1.10 - .035*i), 1, sem + i, .94, 1.5), 1 - .11*i) for i in range(k)])*v
def mm(seg=.6, f=(118, 132, 108), v=1.0, sem=7, ronco=.22): return habla(seg, [(0, f[0]), (.45, f[1]), (1, f[2])], [(0, 'm'), (1, 'm')], [(0, 0), (.12, 1), (.8, .8), (1, 0)], ronco=ronco, v=1.9*v, sem=sem, talla=TALLA)
def dice(seg, f, vs, amp=((0, 0), (.06, 1), (.75, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.24, aire=.08, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.15, sem=sem, **k)
def aja(v=1.0, f=140, sem=2): return suma((0, dice(.11, [(0, f), (1, f*1.04)], [(0, 'a'), (1, 'a')], v=.75, sem=sem), 1), (.135, dice(.36, [(0, f*1.12), (.3, f*1.36), (1, f*.98)], [(0, 'a'), (1, 'a')], sopla=.8, vib=.012, sem=sem + 1), 1))*v
def oh(v=1.0, f=150, sem=5, seg=.34): return dice(seg, [(0, f), (.3, f*1.34), (1, f*1.05)], [(0, 'o'), (1, 'o')], v=v, sem=sem)
def uh(v=1.0, f=175, sem=6, seg=.24): return dice(seg, [(0, f*1.2), (.2, f*1.3), (1, f*.72)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=v, sem=sem, sopla=.5, ronco=.4)
def ejem(v=1.0): return suma((0, dice(.13, [(0, 128), (1, 112)], [(0, 'e'), (1, 'e')], ronco=.6, sopla=.7, sem=11), 1), (.21, dice(.24, [(0, 140), (1, 108)], [(0, 'e'), (.4, 'e'), (.6, 'm'), (1, 'm')], ronco=.45, sem=12), 1))*v
def murmura(seg, v=1.0, sem=3, f=122):
    """Lee entre dientes: sílabas que no llegan a palabra."""
    r = np.random.default_rng(sem); L, t = [], 0.0
    while t < seg - .12: d = r.uniform(.09, .17); a, b = r.choice(list('aeou'), 2); L.append((t, dice(d, [(0, f*r.uniform(.92, 1.14)), (1, f*r.uniform(.86, 1.06))], [(0, 'm'), (.3, a), (.8, b), (1, 'n')], sem=int(r.integers(1, 99)), ronco=.3), r.uniform(.6, 1))); t += d + r.uniform(.0, .05)
    return suma(*L)*v
def suspiro(seg=.7, v=1.0, f=120, sem=9): return dice(seg, [(0, f*1.12), (1, f*.74)], [(0, 'a'), (1, 'u')], [(0, 0), (.15, .8), (.6, .35), (1, 0)], v=v, sem=sem, aire=.9)
def chisme(v=1.0, f=1500, sem=2): return suma((0, chillido([(0, f), (.4, f*1.5), (1, f*1.35)], .07, sem=sem), 1), (.09, chillido([(0, f*1.2), (.4, f*1.75), (1, f*1.5)], .09, sem=sem + 1), 1))*v       # el librito


# ------------------------------------------------------------------ materiales
def hoja(v=1.0, sem=1, seg=.26):
    """Una página que se da vuelta: el roce que crece y el chasquido al caer."""
    r = np.random.default_rng(sem); n = N_(seg); u = np.linspace(0, 1, n); g = np.interp(np.arange(n)/SR, np.arange(0, seg + .02, .012), r.uniform(.25, 1, len(np.arange(0, seg + .02, .012)))); x = paso_banda(ruido(n, sem), 1500, 6800)*g*np.sin(math.pi*u**.8)**1.3*.42; k = N_(.035); c = paso_banda(ruido(k, sem + 5), 900, 5200)*np.exp(-np.arange(k)/(SR*.007))*.40; return suma((0, x, 1), (seg*.78, c, 1))*v
def tapa(v=1.0, f=215, sem=1): return ef.mix(ef.golpe_seco(f, f*.45, .11, 1.1, 3400)*.72, paso_banda(ruido(N_(.16), sem), 250, 1500)*env(N_(.16), .003, .14)*.40, paso_banda(ruido(N_(.03), sem + 2), 1800, 7000)*env(N_(.03), .001, .025)*.35)*v
def plumas(seg, v=1.0, sem=1, f=(190, 900)): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(ef.soplido(seg, f[0], f[1], 1.2, .42, sem)*1.35, paso_banda(ruido(n, sem + 3), 1100, 3600)*np.sin(math.pi*u)**2*.10)*v
def tunica(seg, v=1.0, sem=1): return tela(seg, sem, (240, 2000))*1.25*v
def toca(v=1.0, sem=1): return ef.mix(ef.golpe_seco(410 + 30*(sem % 3), 190, .07, .6, 3000)*.50, tin(3300 + 170*(sem % 4), 24, .35, sem, .22)*.5)*v                                      # el plumín contra el piso
def garra(v=1.0, sem=1): r = np.random.default_rng(sem); return suma((0, ef.golpe_seco(r.uniform(185, 215), 88, .075, .5, 1600)*.36, 1), *[(r.uniform(.004, .028), ef.golpe_seco(r.uniform(1500, 2100), 900, .014, 1.0, 7000)*.10, 1) for _ in range(3)])*v
def perla(notas=('E5', 'B5', 'E6'), v=1.0, cada=.055, dur=.9): return suma(*[(i*cada, campanita(frec(nota(m)), dur)*.26, 1 - .08*i) for i, m in enumerate(notas)])*v
def zumbido(seg, f=164.8, v=1.0, sem=1):
    """La perla encendida: quintas que laten despacio."""
    n = N_(seg); t = np.arange(n)/SR; x = sum(g*np.sin(TAU*f*q*t + j*1.7)*(1 + .35*np.sin(TAU*w*t + j)) for j, (q, g, w) in enumerate(((1, .5, 3.1), (1.003, .4, 2.3), (1.5, .35, 4.0), (2.004, .22, 5.1), (3.0, .10, 6.3)))); return x*np.sin(math.pi*np.linspace(0, 1, n))**.8*.20*v
def prende(v=1.0, sem=1): n = N_(.34); t = np.arange(n)/SR; return ef.mix(paso_banda(ruido(n, sem), 260, 2300)*np.minimum(t/.03, 1)*np.exp(-t*10)*.85, ef.crepitar(.30, 60, .30, sem)*np.exp(-np.arange(N_(.30) if len(ef.crepitar(.30, 60, .30, sem)) == N_(.30) else len(ef.crepitar(.30, 60, .30, sem)))/SR*6), ef.golpe_seco(130, 70, .10, .3, 900)*.35)*v
def apaga(v=1.0, sem=1): n = N_(.42); t = np.arange(n)/SR; return ef.mix(paso_banda(ruido(n, sem), 1400, 5200)*np.minimum(t/.008, 1)*np.exp(-t*11)*.45, paso_banda(ruido(n, sem + 1), 300, 1100)*np.exp(-t*16)*.45)*v
def campanazo(m, v=1.0, seg=2.2):
    """Campana honda: la que cuenta las velas."""
    f = frec(nota(m)); n = N_(seg); t = np.arange(n)/SR; x = sum(g*np.sin(TAU*f*q*t + j)*np.exp(-t*d) for j, (q, g, d) in enumerate(((.5, .55, 1.0), (1, 1, 1.4), (1.19, .55, 1.9), (1.5, .35, 2.4), (2.0, .55, 2.6), (2.74, .28, 4.0), (3.76, .16, 6.0)))); return (x*np.minimum(t/.004, 1)*.22 + ef.mix(ef.golpe_seco(f*1.6, f*.8, .08, .5, 2600)*.18, np.zeros(n))[:n])*v
def glup(v=1.0, sem=1, k=3): return ef.burbujas(.22, k, 260, 620, sem)*.60*v
def tinta(v=1.0, sem=1): return ef.mix(ef.burbujas(.30, 9, 380, 1300, sem)*.45, paso_banda(ruido(N_(.16), sem), 500, 3200)*env(N_(.16), .002, .13)*.40, ef.golpe_seco(240, 90, .10, .6, 2000)*.40)*v
def raspa(seg, v=1.0, sem=1, f=(2100, 6200)):
    """El plumín raspando el aire."""
    n = N_(seg); u = np.linspace(0, 1, n); r = np.random.default_rng(sem); g = np.interp(np.arange(n)/SR, np.arange(0, seg + .02, .007), r.uniform(.3, 1, len(np.arange(0, seg + .02, .007)))); return paso_banda(ruido(n, sem), *f)*g*np.sin(math.pi*u)**.6*.24*v
def murci(seg=.8, v=1.0, sem=1):
    """Un murciélago: aleteo de cuero y chilliditos."""
    r = np.random.default_rng(sem); L = [(k/8.5, paso_banda(ruido(N_(.07), sem*7 + k), 300, 1700)*env(N_(.07), .010, .05)*.42, .6 + .4*r.random()) for k in range(int(seg*8.5))]; L += [(r.uniform(.02, seg*.8), chillido([(0, r.uniform(4200, 5200)), (.5, r.uniform(5600, 6900)), (1, r.uniform(4300, 5400))], r.uniform(.03, .055), sem=sem*3 + k), .32) for k in range(3)]; return suma(*L)*v
def media_luna(seg=.60, v=1.0, sem=1, f=(5200, 1500)): n = N_(seg); t = np.arange(n)/SR; g = np.linspace(1900, 1250, n); return ef.mix(zum(seg, f[0], f[1], .85, .5, .22, sem), np.sin(TAU*np.cumsum(g)/SR)*(.5 + .5*np.sin(TAU*26*t))*np.exp(-t*4.5)*.11)*v            # la luna girando
def cristal(v=1.0, sem=1, base='B6'): return ef.mix(suma(*[(i*.018, campanita(frec(nota(base) + d), .5)*.22, 1 - .12*i) for i, d in enumerate((0, 5, 8, 12, 17))]), ef.golpe_seco(520, 170, .07, 1.0, 5200)*.35)*v
def grunido(seg=.4, v=1.0, f=74, sem=3): return habla(seg, [(0, f), (.5, f*1.22), (1, f*.86)], [(0, 'o'), (.5, 'a'), (1, 'o')], ronco=.95, aire=.22, v=1.25*v, sem=sem, talla=.86)
def mordisco(v=1.0, sem=1): return ef.mix(tapa(1.0, 250, sem), suma(*[(i*.006, ef.golpe_seco(1500 + 160*i, 800, .020, 1.2, 8000)*.24, 1 - .1*i) for i in range(6)]))*v
def estallido(v=1.0, f=95, sem=1): return ef.mix(ef.golpe_seco(f, 30, .55, .9, 2400)*1.05, paso_bajo(ruido(N_(.7), sem), 700)*np.exp(-np.arange(N_(.7))/SR*6)*.85, crash(.8)[:N_(1.2)]*.55)*v
def estrellitas(k=7, v=1.0, sem=1, cada=.075, tonos=(0, 4, 7, 11, 14, 16, 19, 23), base='E6', baja=False):
    r = np.random.default_rng(sem); T_ = [tonos[(len(tonos) - 1 - i if baja else i) % len(tonos)] for i in range(k)]; return suma(*[(i*cada*r.uniform(.8, 1.2), campanita(frec(nota(base) + T_[i]), .55)*.17, r.uniform(.6, 1)) for i in range(k)])*v
def acorde_coro(notas, seg, v=1.0): return ef.mix(*[coro(frec(nota(m)), seg, .7) for m in notas])*.30*v
def aire_gira(seg, v=1.0, vueltas=3, sem=1, f=(380, 2600)): n = N_(seg); t = np.arange(n)/SR; u = t/seg; return ef.soplido(seg, f[0], f[1], .9, .62, sem)*(.55 + .45*np.sin(TAU*vueltas*u**1.5))*1.2*v
SALA = lambda x, m=.22, s=.9: ef.sala(x, s, m, .5)


# ------------------------------------------------------------------ cada animación
def s_idle(P): P.pon(.34, hoja(.46, 3, .30)).pon(1.62, tunica(.30, .22, 4)).pon(2.10, mm(.50, (112, 122, 104), .13, 5)).pon(3.52, plumas(.26, .20, 6)).pon(4.45, toca(.18, 2)).pon(4.98, tunica(.28, .20, 8)); [P.pon(t, tapa(.10, 620, i)) for i, t in enumerate((1.1, 2.9, 5.2))]
def s_guardia(P): P.pon(.0, zumbido(1.0, 164.8, .55, 1)).pon(1.0, zumbido(1.0, 164.8, .55, 2)).pon(.42, plumas(.34, .26, 3)).pon(1.40, plumas(.34, .22, 4)); [P.pon(.33*i, tapa(.12, 560 + 30*(i % 2), i)) for i in range(6)]
def s_vigilar(P):
    for i, (t, d, a, b) in enumerate(((.55, .30, 620, 820), (1.30, .32, 800, 980), (2.62, .50, 960, 640), (3.12, .38, 640, 940), (4.58, .62, 920, 560))): P.pon(t, cruje(d, a, b, .62, i)).pon(t, plumas(d + .06, .34, i))
    P.pon(1.84, ulula(.42, 300, 3)).pon(3.72, SALA(hu(.42, 330, .40, 6, 1.06), .3)).pon(5.55, mm(.42, (124, 116, 104), .22, 8))
def s_leer(P):
    P.pon(.18, tunica(.35, .4, 3)).pon(.58, tapa(.30, 300, 2)).pon(1.46, hoja(.95, 4, .52)).pon(2.36, oh(.42, 150, 5)).pon(2.38, perla(('B5', 'E6'), .55)).pon(3.14, murmura(.92, .34, 6)).pon(3.32, hoja(.90, 7, .44)).pon(4.22, tapa(1.0, 190, 3)).pon(4.24, tela(.30, 9, (900, 3800)), .35).pon(4.50, mm(.34, (112, 134, 126), .34, 9))
def s_dormitar(P):
    P.pon(.62, suspiro(.55, .34, 118, 2)).pon(1.02, uh(.16, 130, 3, .16))
    for i in range(2): t = 1.88 + 1.02*i; n = N_(.46); u = np.linspace(0, 1, n); P.pon(t, paso_banda(ruido(n, 20 + i), 160, 900)*(.55 + .45*np.sign(np.sin(TAU*27*np.arange(n)/SR)))*np.sin(math.pi*u)**1.2*.62).pon(t + .50, hu(.42, 470 + 40*i, .15, 30 + i, 1.12, 2.0))             # ronca y silba
    [P.pon(t, tapa(.22, 640, i)) for i, t in enumerate((2.78, 2.96, 3.14, 3.32))]; P.pon(3.10, chisme(.30, 1500, 4)).pon(3.55, tapa(.55, 430, 5)).pon(3.95, tin(2300, 30, .55, 6, .15)).pon(3.96, ef.golpe_seco(900, 300, .03, 1.2, 7000)*.35).pon(3.98, tapa(.65, 430, 6))
    P.pon(4.05, uh(.95, 205, 7, .28)).pon(4.07, plumas(.30, .85, 8)).pon(4.12, tunica(.25, .7, 9)).pon(4.42, plumas(.18, .4, 10)).pon(4.62, plumas(.22, .45, 11)).pon(4.68, hu(.24, 350, .32, 12, 1.10)).pon(5.20, ejem(.52)).pon(5.86, mm(.38, (118, 112, 100), .28, 13))
def s_escribir(P):
    P.pon(.12, zum(.34, 500, 2100, .55)).pon(.40, tunica(.30, .35, 3)); L = bc.E_['e'].R.RUNA; n = len(L); f0, f1 = bc.T_TRAZO; esc = (0, 3, 7, 10, 12, 15, 12, 15, 19, 22, 24)
    for i in range(n): t = f0 + (f1 - f0)*i/n; P.pon(t, raspa((f1 - f0)/n*.94, 1.15, 10 + i)).pon(t + .02, campanita(frec(nota('E5') + esc[i % len(esc)]), .8)*.17)
    P.pon(3.02, mm(.52, (120, 138, 150), .36, 4)).pon(3.60, zum(.16, 1500, 4800, .6)).pon(3.76, tin(3000, 16, .7, 5, .4)).pon(3.86, tinta(.75, 6)).pon(3.86, perla(('E6', 'G6', 'B6'), .7, .03)).pon(3.90, murci(.98, 1.0, 7)).pon(4.20, aja(.42, 138, 8))
def s_vela(P):
    P.pon(.30, ef.crepitar(.20, 90, .45, 3)).pon(.48, apaga(.95, 4)).pon(.52, campanazo('E4', .16, 1.2)).pon(.98, oh(.36, 128, 5, .40)).pon(1.52, tunica(.28, .4, 6)).pon(1.62, mm(.34, (112, 108, 102), .30, 7)).pon(2.085, ef.golpe_seco(1300, 700, .022, 1.5, 9000)*.62)
    P.pon(2.11, prende(1.15, 8)).pon(2.12, perla(('G5', 'B5', 'E6'), .6, .03)).pon(2.16, uh(.70, 195, 9, .22)).pon(2.18, plumas(.22, .6, 10)).pon(2.98, mm(.62, (118, 140, 112), .40, 11))
def s_acicalar(P):
    P.pon(.18, plumas(.42, .8, 3)).pon(.30, tunica(.24, .3, 4))
    for i in range(10): t = .62 + i/6.5; P.pon(t, ef.golpe_seco(1500 + 120*(i % 3), 850, .013, 1.0, 7000)*.24).pon(t + .02, tela(.07, 20 + i, (1800, 6400)), .55)
    P.pon(2.10, tin(3900, 34, .25, 5, .12)).pon(2.30, oh(.32, 150, 6, .26)).pon(2.46, plumas(.40, .55, 7)).pon(3.05, suspiro(.70, .42, 124, 8))
def s_caminar(P):
    T = bc.T_CAM; [P.pon(T*i/2, garra(.95, 3 + i)).pon((T*i/2 + .10) % T, tunica(.34, .48, 5 + i)) for i in range(2)]; P.pon(T*.70, toca(.95, 4)).pon(T*.70 + .004, tin(5100, 30, .16, 7, .14)).pon(T*.28, zumbido(.5, 164.8, .20, 3)); P.pon(.30, tin(4300, 34, .12, 8, .12))
def s_correr(P): T = bc.T_COR; [P.pon(T*i/2, garra(1.25, 6 + i)).pon((T*i/2 + .05) % T, tunica(.20, .85, 8 + i)).pon((T*i/2 + .12) % T, tin(4300 + 500*i, 30, .20, i, .12)) for i in range(2)]; P.pon(.02, hu(.13, 330, .26, 9, .95, 2.4))
def s_volar(P): T = bc.T_VUE; P.pon(.10, plumas(.62, .62, 3, (120, 520))).pon(.74, plumas(.44, .34, 4, (320, 170))).pon(.36, tunica(.40, .28, 5)); [P.pon(t, campanita(frec(nota('E7') + d), .4)*.055) for t, d in ((.05, 0), (.38, 7), (.71, 3), (1.05, 10))]
def s_sorpresa(P):
    P.pon(.05, uh(.90, 215, 3, .26)).pon(.10, ef.golpe_seco(600, 260, .05, .8, 4200)*.35).pon(.06, perla(('E6', 'B6'), .6, .04)).pon(.30, plumas(.26, .6, 4)).pon(.36, dice(.26, [(0, 96), (1, 128)], [(0, 'o'), (1, 'o')], ronco=.7, sem=5), .55)
    P.pon(.68, plumas(.42, 1.5, 6)).pon(.70, estallido(.42, 110, 7)).pon(.74, SALA(hu(.66, 330, 1.05, 8, 1.05, 1.6), .32)).pon(.75, dice(.60, [(0, 165), (.2, 190), (1, 150)], [(0, 'u'), (1, 'u')], ronco=.5, sem=9), .45).pon(.74, estrellitas(8, .85, 10)).pon(1.50, zumbido(.5, 164.8, .6, 2)).pon(1.46, plumas(.34, .5, 11))
def s_plumazo(P): G = bc.G_PLU; P.pon(.05, tunica(.18, .6, 3)).pon(.10, zum(.20, 600, 1700, .55)).pon(G - .12, zum(.22, 900, 5200, 1.25, .8, .5, 4)).pon(G - .05, hu(.18, 380, .85, 5, .85, 2.0)).pon(G - .02, raspa(.14, 2.0, 6, (1500, 7000))).pon(G, tinta(1.15, 7)).pon(G + .005, ef.golpe_seco(300, 95, .12, 1.1, 4800)*.60).pon(G + .02, tin(3300, 18, .45, 8, .35)); [P.pon(G + .22 + .06*i, glup(.35, 9 + i, 1)) for i in range(4)]; P.pon(1.02, toca(.35, 3))
def s_aletazo(P): G = bc.G_ALE; P.pon(.06, plumas(.26, .8, 3)).pon(G - .13, plumas(.34, 2.1, 4, (240, 1500))).pon(G - .06, hu(.20, 350, .75, 5, .84, 2.0)).pon(G, ef.golpe_seco(210, 70, .17, 1.1, 2600)*.85).pon(G + .02, zum(.42, 1300, 3600, .75, .7, .3, 6)); [P.pon(G + .03 + .03*i, zum(.16, 5200 - 300*i, 2400, .28, .35, .3, 7 + i)) for i in range(5)]; P.pon(.98, plumas(.28, .45, 12))
def s_luna(P): G = bc.G_LUN; P.pon(.08, tunica(.20, .5, 3)).pon(.12, estrellitas(6, 1.0, 4, .045)).pon(.14, zumbido(.42, 329.6, 1.0, 2)).pon(G - .10, zum(.18, 800, 4200, 1.1)).pon(G - .05, hu(.22, 400, .80, 5, .86, 2.0)).pon(G - .01, cristal(.85, 6, 'E6')).pon(G, media_luna(.66, 1.15, 7)).pon(1.18, toca(.3, 4))
def s_tres(P):
    P.pon(.10, plumas(.40, 1.2, 3)).pon(.26, hu(.30, 300, .45, 4)); [P.pon(.18 + .13*i, SALA(campanita(frec(nota(m)), 1.0)*.42, .2)) for i, m in enumerate(('E5', 'B5', 'E6'))]; P.pon(.36, zumbido(.60, 329.6, .75, 3))
    for i, g in enumerate(bc.G_TRE): P.pon(g - .07, zum(.15, 900, 4600, .95, sem=5 + i)).pon(g - .03, hu(.14, 370 + 26*i, .62, 6 + i, .86, 2.0)).pon(g, media_luna(.60, 1.0, 8 + i)).pon(g, cristal(.55, 9 + i, ('E6', 'G6', 'B6')[i]))
def s_murci(P): G = bc.G_MUR; P.pon(.10, tunica(.22, .5, 3)).pon(.24, glup(.9, 4, 3)).pon(.40, glup(.7, 5, 2)).pon(G - .12, zum(.24, 700, 4600, 1.15)).pon(G - .05, hu(.22, 360, .80, 6, 1.12, 2.0)).pon(G - .02, tinta(1.1, 7)); [P.pon(.70 + .06*i, murci(.92, .85, 11 + i)) for i in range(5)]; P.pon(1.05, mm(.36, (118, 108, 98), .30, 8))
def s_mordisco(P): a, b = bc.G_MOR; P.pon(.08, grunido(.34, .85, 72, 3)).pon(.14, tapa(.35, 330, 2)).pon(a - .12, zum(.14, 500, 2200, .9)).pon(a - .08, grunido(.16, 1.0, 96, 4)).pon(a, mordisco(1.15, 5)).pon(a + .10, zum(.12, 1300, 500, .5)).pon(b - .10, grunido(.18, 1.15, 104, 6)).pon(b, mordisco(1.5, 7)).pon(b + .01, ef.golpe_seco(190, 60, .16, .9, 2600)*.65); [P.pon(b + .05 + .07*i, hoja(.45, 9 + i, .20)) for i in range(5)]; P.pon(b + .30, glup(.6, 8, 2)).pon(b + .36, grunido(.24, .45, 66, 9))
def s_paginas(P):
    G = bc.G_PAG; P.pon(.10, tunica(.20, .5, 3)).pon(.36, tapa(.75, 260, 4)).pon(G - .06, hu(.24, 350, .62, 5, 1.06, 2.0)).pon(G - .02, zum(1.12, 1400, 3200, .55, 1.0, .4, 6)).pon(G, zumbido(1.0, 329.6, .55, 4))
    for i in range(14): P.pon(G + .075*i, ef.mix(hoja(.62, 20 + i, .15), zum(.15, 3600, 6200, .55, .4, .3, i + 3))).pon(G + .075*i, campanita(frec(nota('E6') + (0, 3, 7, 10)[i % 4]), .25)*.07)
    P.pon(1.66, hoja(.8, 40, .30)).pon(1.78, tapa(.45, 280, 7))
def s_picada(P):
    G = bc.G_PIC; P.pon(.08, tunica(.20, .6, 3)).pon(.34, plumas(.30, 1.9, 4)).pon(.36, ef.golpe_seco(160, 62, .14, .8, 1800)*.6).pon(.60, plumas(.30, 1.4, 5)).pon(.92, SALA(hu(.42, 390, 1.0, 6, 1.08, 1.8), .34)).pon(1.10, perla(('B6',), .8)).pon(1.02, tunica(.35, .45, 7))
    n = N_(.30); P.pon(1.24, ef.mix(zum(.30, 3600, 900, 1.2, .5, .72, 8), np.sin(TAU*np.cumsum(np.linspace(980, 420, n))/SR)*np.linspace(0, 1, n)**2*.10)).pon(G, estallido(.95, 100, 9)).pon(G, garra(1.8, 10)).pon(G + .01, ef.golpe_seco(1400, 500, .04, 1.4, 8000)*.35).pon(G + .02, tunica(.30, .9, 11)).pon(2.02, plumas(.30, .6, 12)).pon(2.34, garra(.6, 13))
def s_eclipse(P):
    G = bc.G_ECL; P.pon(.30, toca(1.2, 3)).pon(.34, ef.golpe_seco(120, 52, .26, .6, 1300)*.65).pon(.40, dice(.62, [(0, 104), (.5, 118), (1, 98)], [(0, 'o'), (.4, 'u'), (.7, 'a'), (1, 'm')], ronco=.55, sem=4), .55).pon(.68, SALA(perla(('E4', 'B4', 'E5', 'G5'), .9, .06, 1.4), .3)).pon(.86, plumas(.50, 1.1, 5)).pon(1.26, hu(.40, 262, .40, 6))
    n = N_(G - .90); t = np.arange(n)/SR; u = t/(G - .90); dr = sum(g*np.sin(TAU*np.cumsum(f*(1 + .06*u**3))/SR + j)*(1 + .4*np.sin(TAU*(1.5 + 5*u*u)*t + j)) for j, (f, g) in enumerate(((55, .8), (82.4, .5), (110.3, .35), (164.8, .16)))); P.pon(.90, dr*u**1.6*.22)                                      # el zumbido que crece debajo
    for i, (tv, m) in enumerate(zip(bc.VELAS_T, ('E4', 'D4', 'C4', 'B3', 'A3'))): P.pon(tv - .03, apaga(1.05, 7 + i)).pon(tv, campanazo(m, .74 + .10*i, 1.9))
    P.pon(2.90, platillo_inverso(.86, 1.0)*1.1).pon(3.30, zum(.46, 500, 5200, 1.1, 1.0, .85, 8)).pon(3.32, dice(.40, [(0, 120), (1, 176)], [(0, 'u'), (1, 'a')], [(0, 0), (.9, 1), (1, .2)], aire=.6, ronco=.5, sem=9), .55)
    P.pon(G, estallido(1.55, 86, 10)).pon(G + .01, SALA(acorde_coro(('A3', 'E4', 'A4', 'C5', 'E5'), 1.15, 1.0), .35, 1.4)).pon(G, SALA(hu(.70, 440, .62, 11, .80, 2.0), .35)).pon(G + .02, zum(.95, 300, 2600, 1.2, 1.1, .25, 12)).pon(G + .10, prende(1.3, 13)).pon(G + .12, estrellitas(10, .8, 14, .06, baja=True)).pon(4.62, suspiro(.50, .50, 118, 15)).pon(4.88, prende(.45, 16)).pon(4.72, tunica(.35, .5, 17))
def s_parada(P): G = bc.G_PAR; P.pon(.03, zum(.10, 700, 2600, .8)).pon(.08, perla(('E6', 'B6'), .7, .015)).pon(G, tapa(1.4, 240, 3)).pon(G, ef.mix(ef.metalico(587, .9, (1, 1.5, 2.01, 2.98, 4.1), 5.0)*.50, ef.golpe_seco(320, 110, .13, 1.1, 5200)*.60)).pon(G + .03, uh(.40, 150, 4, .18)).pon(.52, mm(.30, (120, 132, 118), .34, 5)).pon(.70, tapa(.35, 300, 6))
def s_desaparecer(P): P.pon(.03, plumas(.26, .9, 3)).pon(.10, tunica(.22, .7, 4)).pon(.22, aire_gira(.72, 1.35, 3, 5)).pon(.26, estrellitas(9, .8, 6, .062)).pon(.88, ef.mix(ef.golpe_seco(420, 90, .12, .9, 3000)*.70, paso_bajo(ruido(N_(.4), 7), 1100)*np.exp(-np.arange(N_(.4))/SR*9)*.60)).pon(.90, perla(('B6', 'E7'), .55, .04, .5))
def s_aparecer(P):
    P.pon(.02, perla(('E6', 'B6'), .7, .05)).pon(.04, estrellitas(8, .85, 3, .06, baja=True)).pon(.22, ef.mix(ef.golpe_seco(360, 80, .14, .9, 2600)*.65, paso_bajo(ruido(N_(.45), 4), 1100)*np.exp(-np.arange(N_(.45))/SR*8)*.60)).pon(.28, aire_gira(.66, 1.2, 3, 5, (2600, 420))).pon(.90, garra(1.3, 6)).pon(.92, tunica(.26, .9, 7))
    P.pon(1.00, plumas(.44, 1.8, 8)).pon(1.03, estallido(.58, 105, 9)).pon(1.10, SALA(ulula(.78, 305, 10), .30)).pon(1.06, estrellitas(6, .6, 11)).pon(1.56, plumas(.34, .5, 12)).pon(1.94, toca(.7, 13))
def s_furia(P):
    G = bc.G_FUR; P.pon(.06, plumas(.30, .9, 3)).pon(.16, tunica(.26, .6, 4)).pon(.28, dice(.80, [(0, 84), (.6, 112), (1, 150)], [(0, 'n'), (.6, 'u'), (1, 'o')], [(0, 0), (.3, .5), (.95, 1), (1, .5)], ronco=.95, sem=5), 1.0); n = N_(.80); t = np.arange(n)/SR; P.pon(.30, sum(np.sin(TAU*f*t)*g for f, g in ((55, .7), (82.4, .4)))*(t/.8)**1.6*(1 + .5*np.sin(TAU*13*t))*.26)
    P.pon(G - .02, estallido(1.30, 92, 6)).pon(G, plumas(.42, 2.0, 7)).pon(G, SALA(ef.mix(hu(.86, 470, 1.0, 8, .92, 2.2), dice(.84, [(0, 300), (.15, 380), (.7, 350), (1, 240)], [(0, 'i'), (.2, 'a'), (1, 'a')], ronco=.8, sem=9, vib=.03)*.75), .28)); [P.pon(G + .02 + .05*i, prende(.75, 10 + i)) for i in range(5)]; P.pon(G + .1, ef.crepitar(1.0, 110, .42, 11)); [P.pon(1.22 + .26*i, zum(.24, 700, 2300, .60, sem=12 + i)) for i in range(4)]; P.pon(1.22, estrellitas(7, .6, 13)).pon(2.30, tunica(.30, .5, 14)).pon(2.42, mm(.32, (104, 98, 90), .45, 15, .6))
def dano(P, v, t0, sem): P.pon(t0 - .015, ef.mix(ef.golpe_seco(250, 80, .15, 1.3, 4000)*.80, paso_banda(ruido(N_(.05), sem), 1200, 6500)*np.exp(-np.arange(N_(.05))/500)*.42), v).pon(t0, plumas(.18, .8*v, sem)).pon(t0 + .01, tin(2600, 22, .25*v, sem, .2))
def s_impacto(P): dano(P, .95, .02, 3); P.pon(.03, uh(1.0, 190, 4, .22)).pon(.18, tapa(.25, 520, 5)).pon(.36, tunica(.18, .4, 6))
def s_fuerte(P):
    dano(P, 1.25, .02, 5); P.pon(.03, dice(.36, [(0, 230), (.2, 270), (1, 150)], [(0, 'u'), (.25, 'a'), (1, 'o')], ronco=.5, sem=6), 1.0).pon(.06, plumas(.36, 1.4, 7)).pon(.45, caida(1.5, 92)).pon(.46, tunica(.30, 1.0, 8)).pon(.47, tin(3400, 16, .7, 9, .4)).pon(.50, tapa(.35, 420, 10))
    P.pon(.72, dice(.55, [(0, 118), (.4, 140), (1, 102)], [(0, 'o'), (.6, 'u'), (1, 'u')], vib=.05, vib_hz=5, sem=11), .55).pon(1.24, plumas(.22, .5, 12)).pon(1.46, ef.golpe_seco(760, 330, .04, .8, 5000)*.35).pon(1.50, hu(.24, 360, .42, 13, 1.14)).pon(1.86, tunica(.30, .8, 14)).pon(2.02, dice(.32, [(0, 98), (1, 128)], [(0, 'n'), (.5, 'a'), (1, 'm')], ronco=.8, sem=15), .62).pon(2.10, garra(1.1, 16)).pon(2.36, plumas(.24, .6, 17))
def s_aturdido(P):
    P.pon(.05, dice(1.0, [(0, 118), (.3, 142), (.6, 104), (1, 126)], [(0, 'u'), (.5, 'o'), (1, 'u')], [(0, 0), (.2, 1), (.8, .8), (1, 0)], vib=.05, vib_hz=4, sem=5), .50).pon(1.28, hu(.34, 330, .22, 6, .84)).pon(1.70, hu(.40, 290, .22, 7, 1.12)); [P.pon(.6*i/2, campanita(frec(nota('B6') + (0, 3, 7, 10)[i % 4]), .4)*.13) for i in range(8)]; P.pon(.62, tapa(.30, 480, 8)).pon(1.82, tapa(.30, 520, 9))
def s_victoria(P):
    P.pon(.30, tunica(.24, .4, 3)).pon(.46, murmura(.26, .34, 4)).pon(.835, tapa(1.45, 180, 5)).pon(.85, tela(.30, 6, (900, 3800)), .4).pon(1.16, ja_(5, 300, 1/2.3/2, .95, 7)).pon(1.17, dice(.9, [(0, 128), (1, 104)], [(0, 'o'), (1, 'o')], [(i/10, 1.0 if i % 2 else .1) for i in range(11)], ronco=.35, sem=8), .32).pon(2.34, tunica(.24, .6, 9))
    P.pon(2.60, plumas(.44, 1.7, 10)).pon(2.65, estallido(.55, 110, 11)).pon(2.67, SALA(ef.mix(*[campanita(frec(nota(m)), 1.5)*.24 for m in ('E5', 'G#5', 'B5', 'E6')], acorde_coro(('E4', 'B4', 'E5', 'G#5'), 1.1, .7)), .3)).pon(2.72, SALA(ulula(.72, 330, 12), .3)); [P.pon(t, SALA(cristal(.55, 13 + i, m), .2)) for i, (t, m) in enumerate(((2.95, 'E6'), (3.12, 'B6'), (3.28, 'G#6')))]; P.pon(3.62, plumas(.36, .8, 16)).pon(3.86, tunica(.32, .7, 17)).pon(3.98, mm(.62, (132, 118, 100), .50, 18)).pon(4.30, chisme(.34, 1500, 19)).pon(4.70, toca(.45, 20))
def s_muerte(P):
    dano(P, 1.3, .02, 7); P.pon(.03, dice(.36, [(0, 240), (.2, 290), (1, 170)], [(0, 'a'), (1, 'o')], ronco=.55, sem=8), 1.0)
    for i, (tv, m) in enumerate(zip(bc.VELAS_M, ('E5', 'D5', 'C5', 'B4', 'A4'))): P.pon(tv - .03, apaga(.95, 9 + i)).pon(tv, SALA(campanazo(m, .46, 1.7), .25))
    P.pon(.74, dice(.30, [(0, 140), (1, 160)], [(0, 'o'), (1, 'o')], sem=14), .50).pon(1.22, dice(.32, [(0, 150), (1, 118)], [(0, 'o'), (1, 'u')], sem=15), .50).pon(1.78, suspiro(.48, .62, 116, 16)).pon(2.10, tunica(.32, .9, 17)).pon(2.16, plumas(.34, 1.3, 18)).pon(2.47, caida(1.7, 84)).pon(2.48, ef.golpe_seco(95, 38, .34, .6, 1100)*.70).pon(2.50, plumas(.40, 1.0, 19)).pon(2.52, tapa(.70, 230, 20)).pon(2.60, tapa(.55, 280, 21))
    for i, (t, v) in enumerate(((2.54, 1.0), (2.66, .55), (2.74, .30), (2.80, .18))): P.pon(t, toca(v*1.2, 22 + i))
    for i, m in enumerate(('E6', 'B5', 'G5', 'A5', 'E5', 'G5', 'D5', 'E5')): P.pon(2.86 + .20*i, SALA(campanita(frec(nota(m)), .9)*.20, .3))               # las estrellas se le van
    P.pon(3.52, chisme(.22, 1250, 26)).pon(3.80, tapa(.22, 520, 27)).pon(4.06, suspiro(.80, .42, 104, 28))
def s_derrotado(P): P.pon(.30, SALA(campanita(frec(nota('E6')), .8)*.12, .3)).pon(1.55, SALA(campanita(frec(nota('B5')), .8)*.10, .3)).pon(2.60, SALA(campanita(frec(nota('G5')), .8)*.09, .3)).pon(.9, suspiro(.9, .20, 98, 5)).pon(2.2, chisme(.05, 1200, 6))

# ------------------------------------------------------------------ en el aire
def viento(seg, v=1.0, sem=1, f=(420, 1500), forma=((0, 0), (.3, .7), (.6, 1), (1, 0))):
    """El aire que corta la pluma: crece y se va."""
    n = N_(seg); u = np.linspace(0, 1, n); return ef.soplido(seg, f[0], f[1], 1.0, .45, sem)[:n]*np.interp(u, [q[0] for q in forma], [q[1] for q in forma])*1.5*v
def silba(seg, f0, f1, v=1.0, sem=1, curva_=1.4):
    """Algo que cae silbando: la nota baja (o sube) mientras se acerca."""
    n = N_(seg); u = np.linspace(0, 1, n); g = f0*(f1/f0)**(u**curva_); ph = TAU*np.cumsum(g)/SR; return ((np.sin(ph) + .30*np.sin(2*ph + .4))*(.75 + .25*np.sin(TAU*31*np.arange(n)/SR))*.13 + paso_banda(ruido(n, sem), 1500, 5200)*.10)*np.clip(u/.12, 0, 1)*np.clip((1 - u)/.05, 0, 1)*(.35 + .65*u)*v
def vibra(v=1.0, f=236, hz=11, seg=.75):
    """La pluma clavada, temblando."""
    n = N_(seg); t = np.arange(n)/SR; k = np.exp(-t*4.5); g = f*(1 + .050*np.sin(TAU*hz*t)*k); ph = TAU*np.cumsum(g)/SR; return (np.sin(ph) + .5*np.sin(2.76*ph) + .22*np.sin(5.4*ph))*(.45 + .55*np.abs(np.cos(TAU*hz*t)))*k*np.minimum(t/.003, 1)*.20*v
def clava(v=1.0, sem=1, f=900): return ef.mix(ef.golpe_seco(f, f*.36, .045, 1.2, 7200)*.42, ef.golpe_seco(190, 80, .08, .4, 1500)*.30, tin(2500 + 260*(sem % 5), 26, .32, sem, .18)*.6)*v                                                                     # un cuchillo de pluma que entra en el piso
def tabla(v=1.0, sem=1): return ef.mix(ef.golpe_seco(330, 170, .07, .5, 2600)*.50, perla(('E5', 'B5'), .55, .03, .6), garra(.8, sem))*v                                    # las patas sobre la pluma
def timbal(m, v=1.0, seg=.9): f = frec(nota(m)); n = N_(seg); t = np.arange(n)/SR; return (np.sin(TAU*np.cumsum(f*(1 + .10*np.exp(-t*26)))/SR) + .45*np.sin(TAU*f*1.504*t) + .25*np.sin(TAU*f*1.99*t))*np.exp(-t*5)*np.minimum(t/.003, 1)*.62*v

def s_flotar(P):
    T = ba.T_FLO; P.pon(.0, zumbido(1.2, 164.8, .50, 1)).pon(1.2, zumbido(1.2, 164.8, .50, 2)).pon(.10, viento(1.3, .30, 3, (260, 620))).pon(1.30, viento(1.2, .26, 4, (300, 560))).pon(.55, tunica(.34, .26, 5)).pon(1.70, tunica(.30, .22, 6)); [P.pon(T*(i + .3)/7 % T, campanita(frec(nota('E7') + (0, 7, 3, 10, 5, 12, 7)[i]), .45)*.050) for i in range(7)]
def s_despegar(P):
    P.pon(.04, tunica(.22, .6, 3)).pon(.12, mm(.26, (112, 124, 140), .40, 4)).pon(.32, zum(.16, 700, 2600, .9)).pon(.45, toca(1.0, 5)).pon(.46, ef.golpe_seco(240, 100, .10, .7, 2400)*.45).pon(.47, perla(('E5', 'B5', 'E6'), .8, .035)).pon(.54, plumas(.26, 1.8, 6)).pon(.55, garra(1.2, 7))
    P.pon(.86, tabla(1.25, 8)).pon(.90, estallido(.40, 120, 9)).pon(.94, viento(.62, 1.5, 10, (340, 2600), ((0, 0), (.45, 1), (1, 0)))).pon(.96, SALA(hu(.52, 300, .95, 11, 1.32, 1.6), .28)).pon(.96, estrellitas(9, .75, 12, .045)).pon(1.36, tunica(.26, .6, 13))
def s_rasante(P):
    a, b = ba.G_RAS; P.pon(.05, viento(.42, .9, 3, (300, 1300))).pon(.10, tunica(.26, .7, 4)).pon(.22, hu(.22, 330, .55, 5, 1.2))
    for i, g in enumerate((a, b)):
        P.pon(g - .46, viento(.92, 2.1, 6 + i, (420, 4200), ((0, 0), (.30, .5), (.50, 1), (.62, .55), (1, 0)))).pon(g - .40, raspa(.86, 1.15, 8 + i, (1800, 6800))).pon(g - .30, silba(.30, 520, 1150, .75, 9 + i, 1.0)).pon(g - .06, hu(.24, (370, 420)[i], .85, 10 + i, .84, 2.0)).pon(g, estallido(.80, 104, 12 + i)).pon(g, tinta(.85, 13 + i)).pon(g + .005, ef.golpe_seco(280, 90, .13, 1.1, 4600)*.62).pon(g + .05, silba(.34, 1050, 480, .55, 14 + i, .8)); [P.pon(g + .16 + .07*k, glup(.32, 15 + k + 4*i, 1)) for k in range(3)]
    P.pon(1.44, tunica(.30, .9, 20)).pon(1.50, toca(.9, 21)).pon(1.52, tin(3100, 20, .5, 22, .35)).pon(1.54, viento(.40, 1.0, 23, (700, 2200))).pon(2.62, viento(.52, 1.0, 24, (300, 1900))).pon(2.66, plumas(.30, 1.0, 25)).pon(2.72, SALA(ja_(3, 320, .15, .60, 26), .22)).pon(3.10, tunica(.28, .6, 27)).pon(3.16, estrellitas(6, .5, 28, .05, baja=True))
def s_lanza(P):
    G = ba.G_LAN; P.pon(.06, tunica(.20, .6, 3)).pon(.30, tabla(.6, 4)).pon(.34, plumas(.24, 1.6, 5)); [P.pon(.34 + (k + .55)/2.15, plumas(.26, (1.1, 1.0, .9, .8)[k], 6 + k)) for k in range(4)]; P.pon(.44, zum(.24, 600, 2100, .8)).pon(.62, perla(('E5', 'G5', 'B5'), .8, .05)).pon(.66, zumbido(.30, 329.6, .9, 7))
    P.pon(G - .14, hu(.26, 400, .95, 8, .80, 2.0)).pon(G - .13, zum(.14, 900, 6200, 1.4, .8, .8, 9)).pon(G, estallido(1.20, 92, 10)).pon(G, tinta(1.1, 11)).pon(G + .004, clava(1.3, 12, 1100)).pon(G + .02, vibra(1.25)).pon(G + .04, crash(.7)[:N_(.9)]*.30); [P.pon(G + .24 + .08*k, glup(.40, 13 + k, 2)) for k in range(4)]; P.pon(G + .36, ef.golpe_seco(150, 58, .22, .7, 1500)*.55).pon(G + .36, perla(('B5', 'E6'), .55, .04))
    P.pon(1.58, silba(.13, 1100, 1750, 1.5, 18, 1.0)).pon(1.72, silba(.12, 1500, 1050, 1.4, 19, 1.0)).pon(1.70, tapa(.55, 300, 20)).pon(1.74, aire_gira(.38, 1.2, 4, 21)).pon(2.12, tabla(1.2, 22)).pon(2.14, tunica(.24, .7, 23)).pon(2.30, mm(.26, (118, 132, 120), .34, 24))
def s_lluvia_plumas(P):
    P.pon(.06, plumas(.30, .9, 3)).pon(.14, tunica(.20, .5, 4)).pon(.30, dice(.16, [(0, 104), (1, 124)], [(0, 'm'), (1, 'u')], sem=5), .45).pon(.46, plumas(.26, 1.5, 6)).pon(.42, estrellitas(6, .7, 7, .035))
    for k, g in enumerate(ba.G_LLP):
        P.pon(g - .13, plumas(.32, 2.0, 8 + k, (260, 1700))).pon(g - .05, hu(.17, 360 + 34*k, .78, 9 + k, .86, 2.0)).pon(g - .02, ef.golpe_seco(230, 82, .13, .9, 2600)*.60)
        for j in range(5): t = g - .045 + .014*j; P.pon(t, zum(.19, 2400 + 260*j, 6400, .42, .35, .75, 20 + 5*k + j)).pon(t + ba.VUELA_P, clava(.95 - .05*j, 20 + 5*k + j, 820 + 95*((j*3) % 5))).pon(t + ba.VUELA_P + .01, campanita(frec(nota('E6') + (0, 7, 3, 10, 14)[j] + (0, 3, 5)[k]), .30)*.085)
    P.pon(1.86, plumas(.30, .6, 40)).pon(2.30, tunica(.24, .5, 41)).pon(2.44, estrellitas(6, .4, 42, .03, baja=True))
def s_rayo(P):
    a, b = ba.G_RAY; n = N_(a - .34 + .04); u = np.linspace(0, 1, n); t = np.arange(n)/SR; co = acorde_coro(('E4', 'B4', 'E5'), a - .30, .85)[:n]; P.pon(.06, tunica(.24, .6, 3)).pon(.16, plumas(.32, 1.1, 4)).pon(.36, estrellitas(12, 1.0, 5, .055)).pon(.34, co*u[:len(co)]**1.4).pon(.34, sum(g*np.sin(TAU*np.cumsum(f*(1 + .5*u**2))/SR + j) for j, (f, g) in enumerate(((82.4, .7), (123.5, .5), (164.8, .3))))*u**1.8*.20)
    P.pon(a - .16, silba(.16, 700, 2600, 1.2, 6, 1.0)).pon(a - .06, SALA(hu(1.10, 430, .72, 7, 1.10, 2.0), .3)); m = N_(b - a + .10); t = np.arange(m)/SR; w = np.clip(t/.02, 0, 1)*np.clip((b - a + .10 - t)/.14, 0, 1); f = 164.8*(1 + .12*t/(b - a)); ph = TAU*np.cumsum(f)/SR
    haz = (sum(np.sin(q*ph + q)*g for q, g in ((1, .55), (1.005, .45), (2, .40), (3.01, .26), (4, .18), (6.02, .10)))*(.72 + .28*np.sin(TAU*17*t))*.30 + paso_banda(ruido(m, 8), 900, 6400)*(.65 + .35*np.sin(TAU*23*t))*.26 + paso_bajo(ruido(m, 9), 240)*.95)*w; P.pon(a, haz).pon(a, estallido(1.15, 96, 10)).pon(a, cristal(.9, 11, 'E6')).pon(a, ef.crepitar(b - a, 130, .34, 12)); [P.pon(a + (b - a)*(i + .35)/8, ef.mix(prende(.62, 13 + i), campanita(frec(nota('E6') + (0, 3, 7, 10, 12, 10, 7, 14)[i]), .4)*.12)) for i in range(8)]
    P.pon(b, zum(.36, 3600, 500, .9, .7, .1, 22)).pon(b + .10, SALA(campanita(frec(nota('B6')), 1.0)*.26, .3)).pon(b + .06, tunica(.26, .6, 23)).pon(3.10, ef.soplido(.30, 900, 2400, .8, .4, 24)*1.1).pon(3.38, mm(.34, (128, 140, 112), .46, 25))
def s_bombazo(P):
    a, b, c = ba.G_BOM; P.pon(.08, tunica(.20, .5, 3)).pon(.16, aja(.42, 132, 4)).pon(.44, chisme(.40, 1300, 5)).pon(.46, silba(.40, 180, 520, 1.6, 6, .8)).pon(.46, grunido(.50, .48, 60, 7)).pon(.50, cruje(.34, 620, 1150, 2.2, 8)).pon(.92, grunido(.26, .75, 82, 9)).pon(1.02, glup(.8, 10, 3))
    P.pon(a - .16, silba(.16, 1500, 420, 1.7, 11, 1.0)).pon(a - .14, zum(.15, 500, 2600, 1.0)).pon(a, estallido(1.60, 84, 12)).pon(a, timbal('E2', 1.1, .8)).pon(a, mordisco(1.9, 13)).pon(a, ef.golpe_seco(120, 44, .30, .8, 1700)*.75).pon(a + .03, dice(.20, [(0, 176), (.3, 210), (1, 140)], [(0, 'u'), (1, 'i')], ronco=.4, sem=14), .50); [P.pon(a + .08 + .07*k, hoja(.50, 15 + k, .20)) for k in range(4)]
    for g, v in ((b, 1.25), (c, 1.05)): P.pon(g - .09, grunido(.14, .8, 96, 20)).pon(g, mordisco(v, 21)).pon(g + .01, ef.golpe_seco(180, 62, .12, .8, 2200)*.45)
    P.pon(1.84, glup(1.2, 22, 4)).pon(1.90, ef.golpe_seco(140, 70, .12, .3, 700)*.35).pon(2.02, habla(.46, [(0, 74), (.3, 92), (1, 58)], [(0, 'o'), (.35, 'a'), (1, 'o')], [(0, 0), (.08, 1), (.7, .85), (1, 0)], ronco=1.0, aire=.25, v=1.05, sem=23, talla=.80)); [P.pon(2.08 + k/4.6, plumas(.16, .75, 24 + k)) for k in range(3)]
    P.pon(2.30, dice(.30, [(0, 150), (.4, 168), (1, 112)], [(0, 'u'), (.5, 'a'), (1, 'e')], ronco=.55, sem=27), .55).pon(2.52, silba(.26, 520, 260, .8, 28, 1.0)).pon(2.78, chisme(.34, 1450, 29)).pon(2.84, tapa(.35, 420, 30))
def s_lluvia_estrellas(P):
    G = ba.G_EST; P.pon(.08, plumas(.36, .9, 3)).pon(.20, suspiro(.44, .55, 138, 4)).pon(.60, viento(.36, 1.0, 5, (300, 2400))).pon(.92, plumas(.40, 1.8, 6)).pon(.94, estallido(.42, 108, 7)).pon(.94, SALA(acorde_coro(('E4', 'B4', 'E5', 'G5'), 1.25, .52), .35, 1.2)).pon(.96, SALA(ulula(.66, 330, 8), .32)).pon(.98, SALA(campanazo('E4', .40, 2.4), .3)).pon(.95, estrellitas(14, .8, 9, .062)); n = N_(3.3); t = np.arange(n)/SR; P.pon(1.10, sum(g*np.sin(TAU*f*t + j)*(1 + .35*np.sin(TAU*w*t + j)) for j, (f, g, w) in enumerate(((82.4, .6, 1.3), (123.5, .4, 1.9), (164.8, .25, 2.7))))*np.sin(math.pi*t/3.3)**.7*.065)
    for i in range(6): P.pon(1.10 + .15*i, campanita(frec(nota('B5') + (0, 1, 3, 5, 8, 10)[i]), .5)*.13).pon(1.10 + .15*i, ef.golpe_seco(300, 200, .04, .2, 1500)*.18)
    # cada estrella que cae toca su nota: seis pasos y el acorde grande
    for i, (g, bajo, al) in enumerate(zip(G[:6], ('E2', 'B2', 'G2', 'D3', 'B2', 'F#3'), (('E5', 'B5'), ('G5', 'D6'), ('B5', 'E6'), ('D6', 'A6'), ('E6', 'B6'), ('F#6', 'B6')))): P.pon(g - ba.CAE, silba(ba.CAE, 2700 + 120*i, 820 + 60*i, .55, 10 + i, 1.3)).pon(g - .05, zum(.12, 700, 3600, .55, sem=16 + i)).pon(g, estallido(.90, 112, 22 + i)).pon(g, timbal(bajo, 1.20)).pon(g, SALA(suma(*[(0, campanita(frec(nota(m)), .9)*.36, 1) for m in al]), .25)).pon(g + .01, cristal(.42, 28 + i, al[0]))
    g = G[6]; P.pon(3.96, platillo_inverso(.56, 1.0)*.70).pon(4.10, hu(.36, 300, .75, 40, 1.40, 1.8)).pon(g - .62, silba(.62, 3200, 420, 1.1, 41, 1.6)).pon(g - .12, zum(.14, 500, 5200, 1.2)); P.pon(g, estallido(1.75, 80, 42)).pon(g, timbal('E2', 1.5, 1.2)).pon(g, SALA(acorde_coro(('E3', 'B3', 'E4', 'G#4', 'B4', 'E5'), 1.05, 1.05), .4, 1.4)).pon(g, SALA(suma(*[(.012*k, campanita(frec(nota(m)), 1.3)*.28, 1) for k, m in enumerate(('E5', 'G#5', 'B5', 'E6', 'G#6'))]), .35, 1.2)).pon(g + .02, crash(1.2)[:N_(1.1)]*.55).pon(g + .12, estrellitas(12, .7, 43, .05, baja=True)).pon(5.02, tunica(.30, .5, 44)).pon(5.08, mm(.40, (136, 122, 104), .42, 45))
def s_impacto_aire(P): dano(P, 1.05, .02, 3); P.pon(.03, uh(1.0, 200, 4, .24)).pon(.06, plumas(.28, 1.0, 5)).pon(.10, viento(.30, .7, 6)).pon(.26, dice(.44, [(0, 150), (.25, 190), (.5, 140), (.75, 180), (1, 132)], [(0, 'u'), (.25, 'o'), (.5, 'u'), (.75, 'o'), (1, 'u')], sem=7), .50); [P.pon(.22 + .16*k, tabla(.42 - .08*k, 8 + k)) for k in range(3)]; P.pon(.62, tunica(.20, .5, 12))
def s_derribado(P):
    dano(P, 1.3, .02, 5); P.pon(.04, dice(.50, [(0, 250), (.15, 300), (1, 150)], [(0, 'a'), (.3, 'a'), (1, 'u')], ronco=.55, sem=6, vib=.04, vib_hz=9), 1.0).pon(.10, aire_gira(.46, 1.5, 3, 7)).pon(.14, plumas(.40, 1.3, 8)).pon(.575, caida(1.8, 84)).pon(.58, ef.golpe_seco(90, 36, .34, .7, 1200)*.75).pon(.59, tunica(.30, 1.0, 9)).pon(.60, plumas(.34, 1.0, 10)).pon(.64, tapa(.45, 420, 11)).pon(.66, tin(3400, 16, .6, 12, .4)).pon(.68, uh(.55, 150, 13, .20))
    P.pon(.74, silba(.36, 2300, 760, 1.0, 14, 1.4)).pon(1.11, ef.mix(ef.golpe_seco(760, 420, .06, .9, 5200)*.85, ef.golpe_seco(210, 96, .09, .4, 1500)*.5, tin(2900, 14, .8, 15, .45))).pon(1.13, uh(.80, 225, 16, .18)).pon(1.20, tabla(.4, 17)); [P.pon(1.26 + .15*i, campanita(frec(nota('B6') + (0, 3, 7, 10)[i % 4]), .4)*(.15 - .012*i)) for i in range(8)]; P.pon(1.30, dice(.80, [(0, 118), (.3, 146), (.6, 104), (1, 120)], [(0, 'u'), (.5, 'o'), (1, 'u')], [(0, 0), (.2, 1), (.8, .7), (1, 0)], vib=.05, vib_hz=4, sem=18), .48).pon(1.76, toca(.9, 19))
    P.pon(2.42, dice(.30, [(0, 98), (1, 132)], [(0, 'n'), (.5, 'a'), (1, 'm')], ronco=.8, sem=20), .62).pon(2.50, toca(.7, 21)).pon(2.56, tunica(.34, .9, 22)).pon(2.84, garra(1.2, 23)).pon(2.96, plumas(.26, .8, 24)).pon(3.06, mm(.30, (110, 98, 90), .50, 25, .7)).pon(3.14, zumbido(.34, 164.8, .6, 26))
def s_aterrizar(P): P.pon(.08, tunica(.20, .5, 3)).pon(.28, tabla(.55, 4)).pon(.32, plumas(.28, 1.6, 5)).pon(.46, viento(.56, .8, 6, (900, 320), ((0, 0), (.2, 1), (1, 0)))).pon(.52, aire_gira(.34, .7, 2, 7)).pon(.80, tapa(.35, 360, 8)).pon(.82, perla(('B5', 'E5'), .7, .05)).pon(1.03, garra(1.6, 9)).pon(1.04, ef.golpe_seco(170, 70, .10, .6, 1700)*.50).pon(1.05, tunica(.26, .9, 10)).pon(1.08, toca(1.0, 11)).pon(1.22, hu(.22, 300, .40, 12, .90)).pon(1.30, plumas(.24, .5, 13))

SON = dict(Idle=s_idle, Guardia=s_guardia, Vigilar=s_vigilar, Leer=s_leer, Dormitar=s_dormitar, Escribir=s_escribir, Encender_vela=s_vela, Acicalarse=s_acicalar, Caminar=s_caminar, Correr=s_correr, Volar=s_volar, Sorpresa=s_sorpresa, Plumazo=s_plumazo, Aletazo=s_aletazo, Luna=s_luna, Tres_lunas=s_tres,
           Murcielagos=s_murci, Mordisco=s_mordisco, Paginas=s_paginas, Picada=s_picada, Eclipse=s_eclipse, Parada=s_parada, Desaparecer=s_desaparecer, Aparecer=s_aparecer, Enfurecerse=s_furia, Impacto=s_impacto, Impacto_fuerte=s_fuerte, Aturdido=s_aturdido, Victoria=s_victoria, Muerte=s_muerte, Derrotado=s_derrotado,
           Flotar=s_flotar, Despegar=s_despegar, Rasante=s_rasante, Lanza_pluma=s_lanza, Lluvia_de_plumas=s_lluvia_plumas, Rayo_de_luna=s_rayo, Bombazo=s_bombazo, Lluvia_de_estrellas=s_lluvia_estrellas, Impacto_aire=s_impacto_aire, Derribado=s_derribado, Aterrizar=s_aterrizar)
DUR = dict(Idle=bc.T_IDLE, Guardia=bc.T_GUA, Vigilar=bc.T_VIG, Leer=bc.T_LEE, Dormitar=bc.T_DOR, Escribir=bc.T_ESC, Encender_vela=bc.T_VEL, Acicalarse=bc.T_ACI, Caminar=bc.T_CAM, Correr=bc.T_COR, Volar=bc.T_VUE, Sorpresa=bc.T_SOR, Plumazo=bc.T_PLU, Aletazo=bc.T_ALE, Luna=bc.T_LUN, Tres_lunas=bc.T_TRE,
           Murcielagos=bc.T_MUR, Mordisco=bc.T_MOR, Paginas=bc.T_PAG, Picada=bc.T_PIC, Eclipse=bc.T_ECL, Parada=bc.T_PAR, Desaparecer=bc.T_DES, Aparecer=bc.T_APA, Enfurecerse=bc.T_FUR, Impacto=bc.T_IMP, Impacto_fuerte=bc.T_FUE, Aturdido=bc.T_ATU, Victoria=bc.T_VIC, Muerte=bc.T_MUE, Derrotado=bc.T_DER,
           Flotar=ba.T_FLO, Despegar=ba.T_DSP, Rasante=ba.T_RAS, Lanza_pluma=ba.T_LAN, Lluvia_de_plumas=ba.T_LLP, Rayo_de_luna=ba.T_RAY, Bombazo=ba.T_BOM, Lluvia_de_estrellas=ba.T_EST, Impacto_aire=ba.T_IAI, Derribado=ba.T_DRB, Aterrizar=ba.T_ATE)
BUCLES = ('Idle', 'Guardia', 'Vigilar', 'Caminar', 'Correr', 'Volar', 'Aturdido', 'Derrotado', 'Flotar')
BAJOS = dict(Idle=.24, Guardia=.20, Vigilar=.34, Caminar=.42, Correr=.50, Volar=.30, Aturdido=.36, Derrotado=.12, Flotar=.26)         # tope de los bucles: acompañan, no molestan
# Sonoridad pareja: las gracias por debajo de los golpes (medido con ebur128; en dB)
GANA = dict(Tres_lunas=-3, Aparecer=-3, Sorpresa=-1.5, Paginas=-2.5, Luna=-.5, Escribir=-4, Aletazo=.5, Enfurecerse=2, Murcielagos=.5, Plumazo=2.5, Mordisco=2.5, Victoria=-1, Picada=3, Dormitar=-1.5, Eclipse=4, Impacto_fuerte=3, Parada=4, Muerte=2, Leer=2, Encender_vela=2, Idle=2.5, Guardia=3.5, Caminar=4,
            Lanza_pluma=7, Bombazo=7, Lluvia_de_estrellas=4.5, Rasante=5, Rayo_de_luna=2.5, Lluvia_de_plumas=1.5, Derribado=2.5, Despegar=-1.5, Flotar=2)

def hacer(n, reloj=lambda t: t):
    if 'e' not in bc.E_: import types, buho_hechicero as BH; bc.E_['e'] = types.SimpleNamespace(R=BH)                           # para la runa basta con el dibujo
    b = n in BUCLES; P = Pista(DUR[n], b, reloj); SON[n](P); x = P.x; pico = np.abs(x).max(); tope = BAJOS.get(n, .88); x = x*(tope/pico) if b or pico > tope else x*min(tope/pico, 1.6)
    if not b: k = N_(.05); x[-k:] *= np.linspace(1, 0, k)**1.5
    g = GANA.get(n, 0); x = x*10**(g/20); return .88*np.tanh(x/.88) if g > 0 and not b else x


# ------------------------------------------------------------------ los del juego
# ataque: (desde y hasta qué segundo va más lento, a qué velocidad). Igual que PLAN en juego3d/combate/buho_hechicero.gd
PLAN = dict(Luna=(0, .44, .60), Tres_lunas=(.20, .80, .62), Murcielagos=(0, .50, .75), Mordisco=(.04, .34, .36), Paginas=(0, .50, .75),
            Rasante=(.08, .46, .55), Lanza_pluma=(.28, .90, .72), Lluvia_de_plumas=(.18, .60, .70), Bombazo=(.40, 1.12, .85))
CONTACTO, DESPUES = .44, 1.15                                      # su golpe normal: cuándo llega el daño (dura_aviso x .55) y a qué velocidad termina
def golpe_en(c): return lambda t: t*CONTACTO/c if t <= c else CONTACTO + (t - c)/DESPUES
def preparado(n):
    d, h, v = PLAN[n]; w = lambda t: t + max(0, min(t, h) - d)*(1/v - 1)
    return lambda t: w(h) - (h - t) if h - .20 < t < h else w(t)            # lo que arranca justo antes del tirón va pegado a él
def a(r): return lambda t: t/r
def corto(seg, *capas):
    P = Pista(seg, False)
    for t, x, v in capas: P.pon(t, x, v)
    x = P.x*min(.85/np.abs(P.x).max(), 1.6); k = N_(.04); x[-k:] *= np.linspace(1, 0, k)**1.5; return x
def duele(sem, f): return lambda: corto(.42, (.0, ef.golpe_seco(240, 80, .12, 1.2, 3600), .45), (.01, uh(1.0, f, sem, .23), 1.0), (.03, plumas(.24, 1.0, sem + 1), .7), (.12, tapa(.3, 480 + 20*sem, sem), .6))
JUEGO = {                                                          # nombre: (cómo se hace, volumen en dB)
    'buho_plumazo': (lambda: hacer('Plumazo', golpe_en(bc.G_PLU)), -5), 'buho_aletazo': (lambda: hacer('Aletazo', golpe_en(bc.G_ALE)), -5),
    **{'buho_' + k: (lambda n=n: hacer(n, preparado(n)), db) for k, n, db in (('luna', 'Luna', -5), ('tres_lunas', 'Tres_lunas', -4), ('murcielagos', 'Murcielagos', -5), ('mordisco', 'Mordisco', -4), ('paginas', 'Paginas', -5),
        ('rasante', 'Rasante', -3), ('lanza', 'Lanza_pluma', -3), ('plumas', 'Lluvia_de_plumas', -3), ('bombazo', 'Bombazo', -2))},
    **{'buho_' + k: (lambda n=n: hacer(n), db) for k, n, db in (('picada', 'Picada', -4), ('eclipse', 'Eclipse', -2), ('esfuma', 'Desaparecer', -6), ('aparece', 'Aparecer', -7), ('furia', 'Enfurecerse', -2), ('victoria', 'Victoria', -4),
        ('despega', 'Despegar', -5), ('rayo', 'Rayo_de_luna', -4), ('estrellas', 'Lluvia_de_estrellas', -2), ('aterriza', 'Aterrizar', -6), ('derribado', 'Derribado', -3),
        ('leer', 'Leer', -14), ('escribir', 'Escribir', -14), ('dormita', 'Dormitar', -15), ('vela', 'Encender_vela', -13), ('acicala', 'Acicalarse', -15))},
    'buho_sorpresa': (lambda: hacer('Sorpresa', a(1.2)), -8), 'buho_muere': (lambda: hacer('Muerte', a(1.12)), -1), 'buho_se_queja': (lambda: hacer('Impacto_aire', a(1.25)), -9),
    'buho_herido_1': (duele(4, 190), -9), 'buho_herido_2': (duele(5, 172), -9), 'buho_herido_3': (duele(6, 208), -9),
    'buho_paso': (lambda: corto(.40, (0, garra(1.2, 6), .9), (.04, tunica(.20, .8, 8), .8), (.19, garra(1.2, 7), .9), (.23, tunica(.18, .7, 9), .7)), -19)}
def para_el_juego():
    import json
    from sinte import guardar
    base = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (f, db) in JUEGO.items(): x = f(); guardar(x, os.path.join(base, n + '.ogg')); d['volumen_db'][n] = db; print('%-18s %.2f s  pico %.2f  rms %.3f  %d dB' % (n, len(x)/SR, np.abs(x).max(), float(np.sqrt((x**2).mean())), db))
    with open(ind, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    if sys.argv[1] == '--juego': para_el_juego(); sys.exit()
    sal = sys.argv[1]; os.makedirs(sal, exist_ok=True)
    for n in sys.argv[2:] or SON: x = hacer(n); escribir(x, os.path.join(sal, n + '.wav')); print('%-18s %.2f s  pico %.2f  rms %.3f' % (n, len(x)/SR, np.abs(x).max(), float(np.sqrt((x**2).mean()))))
