"""Sonidos del Ratón Ladrón (105): uno por animación, sintetizados y puestos en los segundos exactos de cada gesto.

El sello es el cascabel de gato que lleva de cinturón: suena bajito en cada paso (por eso lo descubren). Los bucles dan la vuelta sin
corte: lo que sobra al final sigue sonando al principio.

Uso: python3 herramientas/raton_ladron_sonidos.py <carpeta de salida> [Clip ...]
     python3 herramientas/raton_ladron_sonidos.py --juego          los que usa el juego: juego/audio/efectos/raton_*.ogg y su volumen en indice.json

En el juego los golpes van más rápido que en la animación suelta (el daño llega a los 0,2475 s del aviso, ver CONTACTO en monstruo3d.gd): acá se
corren los sonidos igual que juego3d/combate/raton_ladron.gd corre la animación.
"""
import math, os, sys, wave
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, marimba, pizz, frec, nota
import raton_ladron_clips as rc
from raton_ladron_huesos import V

TAU = 2*math.pi
def N_(s): return int(round(s*SR))
def env(n, at=.004, rel=.02):
    t = np.arange(n)/SR; return np.clip(t/at, 0, 1)*np.clip((n/SR - t)/rel, 0, 1)


# ------------------------------------------------------------------ voces y materiales
GRAVE = .80                                                       # las vocecitas, un poco más graves de como están escritas: agudas cansan al rato de farmear
def chillido(c, seg, vib=0.0, vib_hz=26, aire=.10, ronco=0.0, sem=1):
    """Vocecita de ratón. c: [(fracción, Hz)]; vib: temblor."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; r = np.random.default_rng(sem); f = GRAVE*np.exp(np.interp(u, [q[0] for q in c], [math.log(q[1]) for q in c])); k = max(3, n//40) | 1; f = np.convolve(np.pad(f, k//2, 'edge'), np.ones(k)/k, 'valid')[:n]
    f = f*(1 + vib*np.sin(TAU*vib_hz*t) + .006*np.interp(t, np.arange(0, seg + .02, .01), r.standard_normal(len(np.arange(0, seg + .02, .01))))); ph = TAU*np.cumsum(f)/SR
    x = np.sin(ph) + .34*np.sin(2*ph + .4) + .11*np.sin(3*ph) + .04*np.sin(4*ph); x = np.tanh(x*(1 + 1.5*ronco)); x += aire*paso_banda(ruido(n, sem), 3000, 9500)*1.5; return x*env(n, .007, min(.05, seg*.4))*(1 - .35*u)*.5
def risita(k, f0=2650, f1=2050, cada=.112, sem=3):
    """ji ji ji"""
    n = N_(k*cada + .15); x = np.zeros(n); r = np.random.default_rng(sem)
    for i in range(k):
        f = f0*(f1/f0)**(i/max(1, k - 1))*r.uniform(.97, 1.03); s = chillido([(0, f*.80), (.25, f*1.12), (1, f*.82)], cada*.70, aire=.22, sem=sem + i); h = paso_banda(ruido(N_(.025), sem + 40 + i), 2500, 8000)*.25*env(N_(.025), .003, .015); j = N_(i*cada); x[j:j + len(h)] += h; j += N_(.014); x[j:j + len(s)] += s*(1 - .30*i/k)
    return x
def cascabel(v=1.0, sem=1, golpes=4):
    r = np.random.default_rng(sem); n = N_(.42); x = np.zeros(n)
    for i in range(golpes):
        j = N_(r.uniform(0, .055)*i**.8); m = n - j; t = np.arange(m)/SR; a = r.uniform(.45, 1)*(1 - .12*i)
        for f, g, d in ((3080, .8, 13), (4210, 1, 17), (5480, .75, 21), (6890, .5, 26), (8630, .3, 33)): x[j:] += a*g*np.sin(TAU*f*r.uniform(.995, 1.005)*t + r.uniform(0, 6))*np.exp(-t*d*r.uniform(.9, 1.2))
        x[j:j + 90] += a*.6*np.random.default_rng(sem + i).standard_normal(90)*np.exp(-np.arange(90)/20)
    return x*.16*v
def tin(f=2950, dec=10, v=1.0, sem=1, seg=.6):
    """Moneda o metal chico."""
    r = np.random.default_rng(sem); n = N_(seg); t = np.arange(n)/SR; x = sum(g*np.sin(TAU*f*q*r.uniform(.997, 1.003)*t + r.uniform(0, 6))*np.exp(-t*dec*k) for q, g, k in ((1, 1, 1), (1.62, .7, 1.4), (2.27, .55, 2.0), (3.11, .35, 2.9), (4.4, .2, 4))); x[:60] += .7*r.standard_normal(60)*np.exp(-np.arange(60)/14); return x*.22*v
def monedas(k, seg, v=1.0, sem=5, f=(2500, 4100), dec=(9, 18)):
    r = np.random.default_rng(sem); x = np.zeros(N_(seg + .7))
    for i in range(k): s = tin(r.uniform(*f), r.uniform(*dec), r.uniform(.35, 1), sem + i); j = N_(seg*r.uniform(0, 1)); x[j:j + len(s)] += s
    return x*v
def rueda(t0=.0, k=16, f=3300, v=1.0, ini=.135, fin=.026, sem=9):
    """Moneda que se queda bailando en el piso cada vez más rápido."""
    x = np.zeros(N_(k*ini + .5)); j = 0.0
    for i in range(k): u = i/(k - 1); s = tin(f*(1 + .015*(i % 2)), 24, (1 - .75*u), sem + i, .14); a = N_(j); x[a:a + len(s)] += s; j += ini*(fin/ini)**u
    return x*v
def patita(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.golpe_seco(r.uniform(230, 300), r.uniform(120, 150), .075, .75, 3800)*.20*v
def caida(v=1.0, f=110): return ef.mix(ef.golpe_seco(f*1.5, f*.55, .24, .9, 1700)*.55, tela(.18, 3)*.5)*v
def tela(seg, sem=1, f=(700, 4200)): n = N_(seg); r = np.random.default_rng(sem); a = np.interp(np.arange(n)/SR, np.arange(0, seg + .03, .015), r.uniform(.2, 1, len(np.arange(0, seg + .03, .015)))); return paso_banda(ruido(n, sem), *f)*a*np.sin(math.pi*np.linspace(0, 1, n))**.7*.32
def saco(v=1.0, sem=1): return ef.mix(paso_bajo(monedas(4, .09, .5, sem, (1700, 3000), (16, 28)), 5200), tela(.12, sem)*.8, ef.golpe_seco(170, 95, .09, .5, 1200)*.16)*v
def zum(seg, f0, f1, v=1.0, ancho=.7, pico=.45, sem=1): return ef.soplido(seg, f0, f1, ancho, pico, sem)*.85*v
def filo(v=1.0, sem=2): return ef.mix(zum(.15, 1500, 5200, 1, .6, .4, sem), np.pad(tin(4200, 26, .35, sem, .2), (N_(.05), 0)))*v
def oler(v=1.0, sem=1): n = N_(.075); return paso_banda(ruido(n, sem), 2100, 6400)*env(n, .012, .045)*.42*v
def cruje(seg, f0=1150, f1=1500, v=1.0, sem=4):
    """Bisagra del farol."""
    n = N_(seg); t = np.arange(n)/SR; f = np.linspace(f0, f1, n)*(1 + .02*np.sin(TAU*9*t)); x = np.sin(TAU*np.cumsum(f)/SR)*(.5 + .5*signal.sawtooth(TAU*np.cumsum(np.linspace(46, 70, n))/SR)); return paso_banda(x, 900, 5200)*np.sin(math.pi*np.linspace(0, 1, n))*.10*v
def bicho(seg, v=1.0): n = N_(seg); t = np.arange(n)/SR; return paso_banda(signal.sawtooth(TAU*(182 + 6*np.sin(TAU*1.3*t))*t), 160, 1500)*(.6 + .4*np.sin(TAU*5.3*t))*.018*v
def resorte(v=1.0): n = N_(.42); t = np.arange(n)/SR; return np.sin(TAU*np.cumsum(330*(1 + .35*np.exp(-t*7)*np.sin(TAU*23*t)))/SR)*np.exp(-t*9)*.32*v
def clac(v=1.0): return ef.mix(ef.golpe_seco(620, 190, .09, 1.6, 7000)*.75, paso_alto(ruido(N_(.012), 8), 2500)*np.exp(-np.arange(N_(.012))/90)*.9, np.pad(ef.metalico(1480, .22, dec=16)*.30, (N_(.003), 0)), np.pad(resorte(.9), (N_(.012), 0)))*v
def puf(v=1.0, seg=.75):
    n = N_(seg); t = np.arange(n)/SR; x = paso_bajo(ruido(n, 31), 900)*np.exp(-t*7)*1.5 + paso_banda(ruido(n, 32), 900, 4200)*np.minimum(t/.03, 1)*np.exp(-t*6.5)*.55 + ef.mix(ef.golpe_seco(150, 48, .30, .5, 900), np.zeros(n))[:n]*.75; return x*.8*v
def beso(f, seg=.12, v=1.0): return chillido([(0, f*.85), (.3, f), (1, f*.96)], seg, vib=.012, vib_hz=18, aire=.05, sem=int(f))*v


class Pista:
    def __init__(s, seg, bucle, reloj=lambda t: t): s.reloj = reloj; s.n = N_(reloj(seg)); s.b = bucle; s.x = np.zeros(s.n if bucle else s.n + N_(.02))
    def pon(s, t, x, v=1.0):
        j = N_(s.reloj(t))
        if s.b: np.add.at(s.x, (j + np.arange(len(x))) % s.n, x*v)
        else: k = min(len(x), len(s.x) - j); s.x[j:j + max(0, k)] += x[:max(0, k)]*v
        return s


# ------------------------------------------------------------------ cada animación
def pasos(P, T, apoyo_, v, sem, bolsa=.5, camp=.55):
    for i in range(2): t = (T*i/2)%T; P.pon(t, patita(1, sem + i), v); P.pon((t + .015) % T, cascabel(camp, sem + i, 3)); P.pon((t + T*.22) % T, saco(bolsa, sem + i))

def s_idle(P):
    P.pon(.66, cascabel(.30, 1, 2)).pon(1.72, cascabel(.34, 2, 3)).pon(1.80, saco(.28, 2)).pon(2.35, cruje(.30, v=.8)).pon(3.45, zum(.24, 900, 2600, .30)).pon(3.67, zum(.24, 1100, 3000, .34)).pon(3.93, patita(.35, 4))
    for i in range(7): P.pon(3.95 + i*.125, oler(.40, i))
    P.pon(4.30, chillido([(0, 2400), (.4, 2900), (1, 2500)], .06, sem=5), .16).pon(0, bicho(5.0, .8))
def s_vigilar(P):
    P.pon(.30, cruje(.45, 1000, 1500)).pon(.42, chillido([(0, 2000), (.5, 2700), (1, 2300)], .09), .26).pon(1.80, zum(.55, 500, 1300, .30)).pon(1.95, cruje(.50, 1400, 1050)).pon(2.30, cascabel(.4, 3, 3)).pon(2.62, chillido([(0, 2500), (.4, 3100), (1, 2900)], .07, sem=4), .24).pon(2.74, chillido([(0, 2700), (.4, 3300), (1, 3000)], .06, sem=5), .20).pon(3.72, zum(.5, 1200, 500, .28)).pon(4.0, cascabel(.35, 5, 3)).pon(0, bicho(4.4, 1.4))
    for t in (.95, 1.08, 1.21, 2.95, 3.08, 3.21): P.pon(t, oler(.42, int(t*50)))
def s_caminar(P): pasos(P, .56, .5, .95, 3, .45, .50)
def s_correr(P): pasos(P, .34, .3, 1.1, 6, .75, .60); P.pon(.05, chillido([(0, 2100), (.5, 2500), (1, 2000)], .05, sem=8), .16); P.pon(.0, zum(.17, 500, 1100, .22)).pon(.17, zum(.17, 520, 1150, .22))
def s_acechar(P):
    for i in range(2): t = .85*i; P.pon(t + .02, patita(.55, 3 + i)).pon(t + .05, cascabel(.17, 9 + i, 2)).pon(t + .45, tela(.30, 5 + i), .35)
    P.pon(.30, oler(.35, 1)).pon(.42, oler(.35, 2)).pon(0, bicho(1.7, .7))
def s_sorpresa(P):
    P.pon(.05, tela(.10, 2)).pon(.16, chillido([(0, 1500), (.25, 3900), (.7, 3500), (1, 2600)], .34, vib=.03, sem=2), 1.0).pon(.17, zum(.16, 700, 2400, .5)); P.pon(.205, pizz(frec(nota('E5')), .25)*.55).pon(.27, campanita(frec(nota('B6')), .6)*.42).pon(.22, cascabel(1.0, 2, 5)).pon(.25, saco(.8, 3)).pon(.42, patita(1.2, 1)).pon(.425, cascabel(.9, 5, 5)).pon(.43, saco(.9, 6))
    for i in range(7): P.pon(.50 + .062*i, cascabel(.20, 20 + i, 2))
    P.pon(.98, chillido([(0, 2300), (.5, 1900), (1, 2100)], .11, sem=9), .35)
def s_olfatear(P):
    for i in range(16): P.pon(.36 + i*.0962, oler(.55 + .45*(i % 3 == 0), i))
    P.pon(2.02, chillido([(0, 1900), (.35, 3200), (1, 3500)], .16, vib=.02, sem=3), .62).pon(2.05, cascabel(.6, 3, 4)).pon(2.10, campanita(frec(nota('E7')), .4)*.16)
def s_frotar(P):
    P.pon(.17, filo(.45, 3)).pon(.24, patita(.6, 2)).pon(.25, tin(3600, 22, .5, 4, .2))
    for i in range(15): P.pon(.60 + i*.119, tela(.10, 10 + i, (1500, 6500)), .62 + .25*(i % 2))
    P.pon(1.46, risita(6, 2300, 1750, .147, 5), .70).pon(1.0, chillido([(0, 1700), (.5, 1500), (1, 1850)], .30, vib=.03, vib_hz=9, sem=7), .30).pon(2.63, filo(.65, 5)).pon(2.70, cascabel(.4, 5, 3))
def s_moneda(P):
    P.pon(.34, tin(3100, 14, .35, 1)).pon(.555, tin(3500, 5.0, 1.0, 2, .95))
    for i in range(17): P.pon(.60 + i*.047, tin(5200, 40, .18 + .05*math.sin(i), 30 + i, .05))
    P.pon(.60, chillido([(0, 2000), (.5, 2600), (1, 3000)], .20, sem=4), .32).pon(1.42, ef.mix(patita(1.3, 5), tin(2500, 30, .5, 6, .15))); P.pon(2.02, tin(3300, 20, .75, 7, .2)).pon(2.14, tin(3380, 22, .6, 8, .2)).pon(2.26, tin(3300, 20, .7, 9, .2)).pon(2.52, chillido([(0, 2200), (.3, 3300), (.55, 2900), (1, 3600)], .24, vib=.02, sem=6), .75).pon(2.55, cascabel(.5, 6, 3)).pon(2.90, zum(.16, 800, 2200, .4)).pon(3.10, monedas(6, .10, .85, 8)).pon(3.11, saco(1.0, 4)).pon(3.22, risita(2, 2500, 2300, .12, 9), .45)
def s_limpiar(P):
    P.pon(.17, filo(.4, 3)).pon(.25, tin(3600, 22, .45, 4, .2))
    for i in range(20): P.pon(.56 + i*.1075, tela(.085, 30 + i, (2200, 8200)), .60 if i % 2 else .42)
    for i, t in enumerate((.80, 1.38, 1.95, 2.38)): P.pon(t, chillido([(0, 2200 + 150*i), (.5, 2700), (1, 2350)], .10, sem=i + 2), .24)
    P.pon(2.72, cascabel(.45, 3, 3)).pon(2.86, filo(.6, 6))
def s_risa(P): P.pon(.26, tela(.10, 2), .6).pon(.32, risita(7, 2650, 2250, .115, 3), .62).pon(1.10, risita(5, 3150, 2500, .125, 8), .95).pon(1.10, cascabel(.5, 2, 4)).pon(1.42, saco(.4, 3)).pon(1.72, chillido([(0, 2100), (.4, 1800), (1, 1500)], .18, aire=.3, sem=4), .30)
def s_punalada(P): P.pon(.04, tela(.16, 3), .7).pon(.10, chillido([(0, 1500), (1, 1900)], .12, ronco=.3, sem=2), .35).pon(.265, zum(.12, 1200, 5600, 1.1)).pon(.27, chillido([(0, 2400), (.3, 3500), (1, 2700)], .15, ronco=.4, sem=5), .80).pon(.335, ef.mix(ef.golpe_seco(300, 110, .13, 1.2, 5200)*.55, tin(2300, 18, .9, 3, .3), filo(.6, 4))).pon(.34, patita(1.3, 3)).pon(.345, cascabel(.8, 4, 5)).pon(.35, saco(.8, 5)).pon(.70, patita(.7, 6)).pon(.71, cascabel(.35, 7, 3))
def s_tajo(P): P.pon(.02, tela(.14, 3), .6).pon(.255, zum(.14, 900, 4800, 1.05, sem=3)).pon(.262, filo(.8, 3)).pon(.255, chillido([(0, 2200), (.3, 3200), (1, 2500)], .12, ronco=.35, sem=4), .65).pon(.312, ef.golpe_seco(340, 130, .10, 1.1, 5600)*.42).pon(.33, cascabel(.7, 3, 4)).pon(.34, saco(.7, 3)).pon(.535, zum(.17, 5000, 1100, 1.1, sem=5)).pon(.54, filo(.9, 6)).pon(.54, chillido([(0, 2600), (.35, 3700), (1, 2900)], .15, ronco=.4, sem=6), .80).pon(.605, ef.mix(ef.golpe_seco(360, 120, .12, 1.2, 6000)*.50, tin(2600, 20, .7, 5, .25))).pon(.64, cascabel(.8, 8, 5)).pon(.65, saco(.8, 8)).pon(.95, patita(.8, 4))
def s_giro(P):
    P.pon(.03, tela(.22, 3), .9).pon(.10, chillido([(0, 1400), (1, 1950)], .18, ronco=.3, sem=2), .40)
    for i, t in enumerate((.33, .50, .67)): P.pon(t, zum(.21, 420, 1500, 1.1 - .12*i, .9, .5, i)).pon(t + .06, saco(1.2, 3 + i)).pon(t + .02, cascabel(.85, 5 + i, 5))
    P.pon(.36, chillido([(0, 2100), (.2, 3300), (.4, 2700), (.6, 3300), (.8, 2700), (1, 3200)], .46, vib=.02, sem=6), .70).pon(.51, ef.golpe_seco(210, 70, .20, 1.0, 2600)*.62)
    for i in range(3): P.pon(.94 + .15*i, chillido([(0, 1900 - 90*i), (.5, 1500 - 90*i), (1, 1850 - 90*i)], .14, vib=.05, vib_hz=12, sem=20 + i), .30)
    for i in range(5): P.pon(.95 + i*.083, campanita(frec(nota('E7') + (0, 2, 4, 2, 0)[i]), .2)*.13)
    P.pon(.93, patita(1, 3)).pon(1.12, patita(.8, 4)).pon(1.13, cascabel(.4, 9, 3)).pon(1.36, patita(.6, 6))
def s_trampa(P):
    P.pon(.12, tela(.14, 4)).pon(.23, ef.golpe_seco(500, 260, .06, .8, 4000)*.25).pon(.25, resorte(.18)).pon(.50, zum(.20, 700, 2400, .8)).pon(.53, chillido([(0, 2300), (.4, 3000), (1, 2600)], .10, sem=3), .45).pon(.855, ef.golpe_seco(520, 210, .08, 1.0, 4200)*.50).pon(.905, ef.golpe_seco(500, 230, .06, .8, 4000)*.28).pon(rc.G_TRA, clac(1.15)).pon(1.09, ef.golpe_seco(480, 230, .06, .8, 4200)*.30).pon(1.17, ef.golpe_seco(480, 240, .05, .7, 4200)*.16).pon(1.06, risita(4, 2900, 2400, .105, 4), .75).pon(1.10, cascabel(.5, 4, 4))
def s_robar(P):
    P.pon(.04, tela(.16, 3), .7).pon(.12, chillido([(0, 1600), (1, 2000)], .10, sem=2), .28).pon(.29, zum(.15, 800, 3600, 1.1)).pon(.33, patita(1.2, 2)).pon(.345, cascabel(.7, 3, 4)).pon(rc.G_ROB, ef.mix(ef.golpe_seco(420, 180, .07, 1.2, 5200)*.42, monedas(9, .16, 1.0, 4))).pon(.41, chillido([(0, 2500), (.3, 3500), (1, 3000)], .12, sem=5), .55).pon(.62, zum(.18, 2400, 900, .5)).pon(.74, monedas(4, .10, .5, 14)).pon(.80, zum(.12, 1200, 2500, .4)).pon(.945, monedas(10, .14, 1.0, 24)).pon(.95, saco(1.1, 6)).pon(1.00, risita(4, 2850, 2300, .10, 6), .85).pon(1.02, cascabel(.5, 7, 4))
def s_bomba(P): P.pon(.05, tela(.12, 4), .7).pon(.10, paso_alto(ruido(N_(.32), 5), 3500)*np.linspace(.3, 1, N_(.32))*.10).pon(.13, risita(2, 2500, 2700, .11, 5), .55).pon(.35, zum(.11, 1500, 4200, .8)).pon(rc.G_BOM, puf(1.2, .69)).pon(rc.G_BOM + .02, monedas(3, .05, .3, 7)).pon(rc.G_BOM + .04, cascabel(.7, 5, 5)).pon(.86, cascabel(.16, 8, 3))
def s_aparecer(P): P.pon(0, puf(.75, .6)).pon(.30, zum(.16, 700, 2800, .7)).pon(.33, chillido([(0, 1800), (.25, 3500), (.6, 3000), (1, 3800)], .26, vib=.03, sem=4), .90).pon(.36, cascabel(.9, 4, 5)).pon(.38, saco(.8, 4)).pon(.62, ef.mix(patita(1.6, 3), caida(.30))).pon(.63, cascabel(.8, 7, 5)).pon(.64, saco(.9, 7)).pon(.80, risita(2, 2500, 2300, .11, 9), .50)
def s_voltereta(P): P.pon(.04, tela(.12, 4), .7).pon(.18, chillido([(0, 1700), (.3, 3100), (1, 3500)], .16, sem=3), .80).pon(.20, patita(1.2, 2)).pon(.22, zum(.36, 500, 2100, 1.0, .9, .5)).pon(.27, cascabel(.6, 4, 5)).pon(.40, monedas(5, .18, .6, 5)).pon(.46, cascabel(.5, 6, 4)).pon(.655, ef.mix(patita(1.7, 5), caida(.34))).pon(.66, cascabel(.9, 8, 5)).pon(.67, saco(1.0, 8))
def rebotes(L, y0=None):
    """Segundos en que cada pieza suelta toca el piso (la misma caída de la animación)."""
    R = []
    for nom, v, _ in L:
        n = 0; v.st = None
        if v.x0 is None: v.x0 = V(*y0)
        for i in range(720):
            t = v.t0 + i/240; v(t)
            if v.st['n'] > n: n = v.st['n']; R.append((nom, t, n))
            if n >= 3: break
    return R
def golpe_(P, v, t0, sem):
    P.pon(t0 - .04, ef.mix(ef.golpe_seco(260, 85, .15, 1.3, 4200)*.75, paso_banda(ruido(N_(.05), sem), 1200, 6500)*np.exp(-np.arange(N_(.05))/500)*.45), v).pon(t0, cascabel(.8*v, sem, 5)).pon(t0 + .01, saco(.9*v, sem))
def s_impacto(P):
    golpe_(P, .9, .05, 3); P.pon(.05, chillido([(0, 3000), (.2, 3700), (1, 2100)], .19, vib=.03, ronco=.3, sem=4), .95)
    for nom, t, n in rebotes(rc.FxGolpe(2, .05, .40, 12).L):
        if t < .40: P.pon(t, tin(2700 + 300*n, 14, .5/n, int(t*999)))
    P.pon(.30, patita(.7, 4))
def s_fuerte(P):
    golpe_(P, 1.15, .06, 5); P.pon(.07, chillido([(0, 2700), (.12, 3900), (.6, 3000), (1, 1700)], .32, vib=.05, ronco=.45, sem=6), 1.0).pon(.31, caida(1.0, 120)).pon(.315, monedas(6, .10, .6, 6)).pon(.32, cascabel(.9, 8, 5))
    for nom, t, n in rebotes(rc.FxGolpe(5, .07, 1.0, 14).L):
        if t < .98: P.pon(t, tin(2600 + 260*n + 90*int(nom[-1]), 13, .55/n, int(t*999)))
    for i in range(8): P.pon(.50 + .045*i, tela(.05, 40 + i, (300, 1500)), .55)
    P.pon(.62, chillido([(0, 1900), (.5, 1600), (1, 2000)], .20, vib=.06, vib_hz=14, sem=9), .32).pon(1.0, patita(.8, 5)).pon(1.02, cascabel(.4, 9, 3))
def s_aturdido(P):
    for i in range(6): P.pon(i*.30, beso((3300, 3700, 3450)[i % 3], .075), .22).pon(i*.30 + .10, beso((3900, 3500, 4100)[i % 3], .055), .17)
    for i in range(2): P.pon(.9*i + .1, chillido([(0, 1750), (.5, 1400), (1, 1700)], .45, vib=.05, vib_hz=6, aire=.2, sem=5 + i), .22).pon(.9*i + .45, cascabel(.28, 11 + i, 3)).pon(.9*i + .5, saco(.25, 3 + i))
def s_victoria(P):
    P.pon(.30, chillido([(0, 1900), (.3, 3300), (1, 3700)], .22, vib=.03, sem=3), .75).pon(.20, zum(.18, 600, 2200, .6)).pon(.52, patita(1.4, 3)).pon(.52, cascabel(1.0, 3, 5)).pon(.53, saco(.9, 3))
    for i, (m, t) in enumerate((('C7', .74), ('E7', .86), ('G7', .98), ('E7', 1.10), ('C7', 1.22), ('G7', 1.34), ('E7', 1.46))): P.pon(t, beso(frec(nota(m)), .10), .52); P.pon(t, pizz(frec(nota(m) - 24), .14)*.24)
    for i in range(4): P.pon(.74 + .24*i, patita(1.0, 6 + i)).pon(.745 + .24*i, cascabel(.7, 6 + i, 4)).pon(.76 + .24*i, saco(.6, 6 + i))
    P.pon(1.80, filo(1.0, 5)).pon(1.84, chillido([(0, 2300), (.3, 3500), (.5, 3100), (.7, 3600), (1, 3900)], .42, vib=.03, sem=9), .85)
    for i, m in enumerate(('C6', 'E6', 'G6', 'C7')): P.pon(1.84 + .07*i, campanita(frec(nota(m)), .8)*.34)
    for nom, t, n in rebotes(rc.FxVictoria().L):
        if t < 3.1: P.pon(t, tin(2700 + 220*n + 80*int(nom[-1]), 12, .55/n, int(t*999)))
def s_muerte(P):
    golpe_(P, 1.25, .05, 7); P.pon(.06, chillido([(0, 2600), (.08, 4000), (.45, 3300), (1, 1300)], .78, vib=.05, vib_hz=19, ronco=.3, sem=8), 1.0).pon(.16, monedas(12, .20, .9, 9)).pon(.22, zum(.40, 500, 1600, .6)).pon(.90, caida(1.15, 105)).pon(1.02, cascabel(1.0, 9, 5)).pon(1.10, caida(.45, 130))
    f = rc.FxMuerte.__new__(rc.FxMuerte); L = rc.monedas_de(0, 9, .15, (-.30, 1.45, -.50), 33, 2.2, 5.6, 9.0)
    for nom, t, n in rebotes(L): P.pon(t, tin(2500 + 200*n + 95*int(nom[-1]), 11, .65/n, int(t*999)))
    G = [(k, rc.Vuela(.16, V(*q[0]), V(*q[1]), q[2], .40, x=V(-.33, 1.35, -.60)), 9) for k, q in rc.BOTIN_V.items()]
    MAT = dict(Pescado=lambda v: ef.golpe_seco(240, 110, .11, 1.8, 2600)*.40*v, Hueso=lambda v: ef.golpe_seco(900, 620, .06, .5, 5000)*.42*v, Ovillo=lambda v: ef.golpe_seco(150, 80, .10, .4, 900)*.35*v, Queso=lambda v: ef.golpe_seco(260, 150, .08, .5, 1500)*.35*v, Copa=lambda v: ef.metalico(1080, .55, dec=7)*.34*v)
    for nom, t, n in rebotes(G): P.pon(t, MAT[nom](1/n))
    P.pon(1.32, tin(3100, 16, .6, 40)).pon(1.36, rueda(k=17, f=3150, v=.55))
    for i in range(4): P.pon(1.36 + i*.154, chillido([(0, 2100 - 130*i), (.4, 2500 - 160*i), (1, 1900 - 130*i)], .07, sem=30 + i), .30 - .04*i).pon(1.36 + i*.154, tela(.07, 50 + i, (500, 2500)), .5)
    P.pon(2.22, chillido([(0, 1700), (.3, 1850), (1, 950)], .34, vib=.02, aire=.35, sem=44), .30).pon(1.2, bicho(1.75, 1.0))
def s_derrotado(P): P.pon(0, bicho(2.4, 1.0)).pon(1.44, tela(.10, 5, (500, 2500)), .5).pon(1.47, cascabel(.10, 5, 2)).pon(.45, chillido([(0, 1150), (.5, 1300), (1, 1000)], .34, aire=.6, vib=.03, vib_hz=8, sem=6), .09)

SON = dict(Idle=s_idle, Vigilar=s_vigilar, Caminar=s_caminar, Correr=s_correr, Acechar=s_acechar, Sorpresa=s_sorpresa, Olfatear=s_olfatear, Frotar_manos=s_frotar, Contar_moneda=s_moneda, Limpiar_bigotes=s_limpiar, Risa=s_risa, Punalada=s_punalada, Tajo_doble=s_tajo, Giro_de_saco=s_giro, Trampa=s_trampa, Robar=s_robar,
           Bomba_de_humo=s_bomba, Aparecer=s_aparecer, Voltereta=s_voltereta, Impacto=s_impacto, Impacto_fuerte=s_fuerte, Aturdido=s_aturdido, Victoria=s_victoria, Muerte=s_muerte, Derrotado=s_derrotado)
DUR = dict(Idle=rc.T_IDLE, Vigilar=rc.T_VIG, Caminar=rc.T_CAM, Correr=rc.T_COR, Acechar=rc.T_ACE, Sorpresa=rc.T_SOR, Olfatear=rc.T_OLF, Frotar_manos=rc.T_FRO, Contar_moneda=rc.T_CON, Limpiar_bigotes=rc.T_LIM, Risa=rc.T_RIS, Punalada=rc.T_PUN, Tajo_doble=rc.T_TAJ, Giro_de_saco=rc.T_GIR, Trampa=rc.T_TRA, Robar=rc.T_ROB,
           Bomba_de_humo=rc.T_BOM, Aparecer=rc.T_APA, Voltereta=rc.T_VOL, Impacto=rc.T_IMP, Impacto_fuerte=rc.T_FUE, Aturdido=rc.T_ATU, Victoria=rc.T_VIC, Muerte=rc.T_MUE, Derrotado=rc.T_DER)
BUCLES = ('Idle', 'Vigilar', 'Caminar', 'Correr', 'Acechar', 'Aturdido', 'Derrotado')
BAJOS = dict(Idle=.42, Vigilar=.45, Caminar=.42, Correr=.55, Acechar=.32, Aturdido=.42, Derrotado=.14)          # tope de los bucles: acompañan, no molestan

def hacer(n, reloj=lambda t: t):
    b = n in BUCLES; P = Pista(DUR[n], b, reloj); SON[n](P); x = P.x; pico = np.abs(x).max(); tope = BAJOS.get(n, .88); x = x*(tope/pico) if b or pico > tope else x*min(tope/pico, 1.6)
    if not b: k = N_(.05); x[-k:] *= np.linspace(1, 0, k)**1.5
    return x
def escribir(x, ruta):
    with wave.open(ruta, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1)*32767).astype('<i2').tobytes())


# ------------------------------------------------------------------ los del juego
CONTACTO = .2475; DESPUES = 1.15                                  # segundo en que llega el daño y velocidad con que termina el gesto
def golpe_en(c): return lambda t: t*CONTACTO/c if t <= c else CONTACTO + (t - c)/DESPUES
def a(r): return lambda t: t/r
def corto(seg, *capas):
    P = Pista(seg, False)
    for t, x, v in capas: P.pon(t, x, v)
    x = P.x*min(.85/np.abs(P.x).max(), 1.6); k = N_(.04); x[-k:] *= np.linspace(1, 0, k)**1.5; return x
JUEGO = {                                                          # nombre: (cómo se hace, volumen en dB)
    'raton_punalada': (lambda: hacer('Punalada', golpe_en(.34)), -8), 'raton_tajo': (lambda: hacer('Tajo_doble', golpe_en(.31)), -8),
    'raton_robar': (lambda: hacer('Robar', golpe_en(.40)), -8), 'raton_giro': (lambda: hacer('Giro_de_saco', golpe_en(.52)), -8),
    'raton_trampa': (lambda: hacer('Trampa'), -7), 'raton_bomba': (lambda: hacer('Bomba_de_humo'), -6), 'raton_aparece': (lambda: hacer('Aparecer', a(1.15)), -9),
    'raton_alerta': (lambda: hacer('Sorpresa', a(1.5)), -8), 'raton_muere': (lambda: hacer('Muerte', a(1.15)), -6), 'raton_victoria': (lambda: hacer('Victoria'), -8),
    'raton_risa': (lambda: hacer('Risa', a(1.15)), -11), 'raton_olfatea': (lambda: hacer('Olfatear'), -15), 'raton_manos': (lambda: hacer('Frotar_manos'), -15),
    'raton_moneda': (lambda: hacer('Contar_moneda'), -13), 'raton_bigotes': (lambda: hacer('Limpiar_bigotes'), -16), 'raton_voltereta': (lambda: hacer('Voltereta'), -11),
    'raton_golpazo': (lambda: hacer('Impacto_fuerte'), -9),
    'raton_herido_1': (lambda: corto(.26, (0, chillido([(0, 3000), (.2, 3700), (1, 2100)], .19, vib=.03, ronco=.3, sem=4), .95), (.01, cascabel(.5, 3, 3), .6)), -11),
    'raton_herido_2': (lambda: corto(.24, (0, chillido([(0, 2700), (.15, 3400), (.5, 2900), (1, 1900)], .17, vib=.04, ronco=.4, sem=14), .95), (.02, saco(.6, 4), .7)), -11),
    'raton_herido_3': (lambda: corto(.28, (0, chillido([(0, 3300), (.3, 2600), (.55, 3500), (1, 2300)], .21, vib=.03, ronco=.25, sem=24), .95), (.015, cascabel(.5, 9, 3), .5)), -11),
    'raton_paso': (lambda: corto(.34, (0, cascabel(.8, 3, 3), .9), (0, patita(1, 3), .5), (.17, cascabel(.7, 4, 3), .8), (.17, patita(1, 4), .5)), -20)}
def para_el_juego():
    import json
    from sinte import guardar
    base = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (f, db) in JUEGO.items(): x = f(); guardar(x, os.path.join(base, n + '.ogg')); d['volumen_db'][n] = db; print('%-18s %.2f s  pico %.2f  %d dB' % (n, len(x)/SR, np.abs(x).max(), db))
    with open(ind, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    if sys.argv[1] == '--juego': para_el_juego(); sys.exit()
    sal = sys.argv[1]; os.makedirs(sal, exist_ok=True)
    for n in sys.argv[2:] or SON: x = hacer(n); escribir(x, os.path.join(sal, n + '.wav')); print('%-16s %.2f s  pico %.2f  rms %.3f' % (n, len(x)/SR, np.abs(x).max(), float(np.sqrt((x**2).mean()))))
