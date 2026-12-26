"""El sonido de los videos de la Hiena Carroñera: tambores de cuero, ollas, huesos, un cuerno de guerra y un coro de hienas, hechos con números. Para su
vida, la misma tropa toca una marcha de cacharros: tuba, cucharas y chirimía. Todo va a 120 pulsos por minuto y las melodías son propias, compuestas para ella.

Cada escena dura compases enteros (2 segundos) y su golpe cae al empezar uno. Antes suena el tambor de Tizón, un BOM por pulso: es el aviso.
Uso: python3 herramientas/carronera_sonido.py ataques|vida salida.wav      o      python3 herramientas/carronera_sonido.py <Clip> salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, corazon, campanita, alarma, bramido, rezonga
from zorrillo_sonido import chi, chi_susto, chi_orden, alitas, fuego, flama, plaf, estrellas, olfa, vuela_, bum, pisoton, tierra, rebota
from rockero_sonido import N_, ap, cuerda_, limpia, plato, nivelar, snif, suspiro_, llorar
from functools import lru_cache
B = .5; E_ = B/2; CP = 4*B          # un pulso, una corchea y un compás

# ------------------------------------------------------------------------------ los instrumentos
@lru_cache(None)
def cuero(f=92, seg=.62, duro=.5, sem=0):
    """Un tambor de cuero: la piel baja de tono, el cuerpo de madera contesta y la baqueta cruje."""
    n, t = T(seg); w = f*(1 + 1.1*np.exp(-t/.018)); ph = 2*np.pi*np.cumsum(w)/SR; x = np.sin(ph)*np.exp(-t/(seg*.26)) + .55*np.sin(1.593*ph)*np.exp(-t/(seg*.15)) + .38*np.sin(2.136*ph + .4)*np.exp(-t/(seg*.11)) + .26*np.sin(2.92*ph)*np.exp(-t/(seg*.07))
    x += duro*paso_banda(ruido(n, 41 + sem), 260, 2600)*np.exp(-t/.022) + .30*duro*paso_banda(ruido(n, 42 + sem), 2200, 7000)*np.exp(-t/.007); return pico(np.tanh(1.7*x)*ap(n, .001, .05))
def BOM(v=1.0): return cuero(104, .80, .75)          # el tambor de Tizón, el que avisa
def bom1(): return cuero(78, .55, .45, 1)
def bom2(): return cuero(138, .36, .55, 2)
def bom3(): return cuero(196, .26, .60, 3)
@lru_cache(None)
def cacho(k=0): f = (520, 690, 860, 1180, 1430)[k % 5]; return pico(mix(metalico(f, .34, (1, 1.48, 2.31, 3.2, 4.7), 13), madera(f*1.6, .03)*.5, paso_banda(ruido(int(.03*SR), 50 + k), 1500, 8000)*np.exp(-np.arange(int(.03*SR))/SR/.006)*.5))          # una olla, un colador, una tapa
@lru_cache(None)
def cuchara(k=0): return pico(mix(madera(1750 + 160*(k % 3), .035), metalico(3200 + 240*(k % 2), .05, (1, 1.6), 50)*.45))
@lru_cache(None)
def hueso(k=0): return pico(mix(madera(980 + 210*(k % 4), .09), madera(1960 + 420*(k % 4), .05)*.5))
@lru_cache(None)
def cuerno_(m, seg, desde=None, sucio=.35):
    """El cuerno de guerra: entra raspado, se abre y tiembla."""
    n = int((seg + .10)*SR); t = np.arange(n)/SR; f = np.full(n, frec(m)); d = min(.12, seg*.5); f *= 2**(((desde - m) if desde else -1.6)/12*np.clip(1 - t/d, 0, 1)**1.6); f *= 1 + .009*np.sin(2*np.pi*5.1*t)*np.clip((t - .20)/.3, 0, 1); ph = 2*np.pi*np.cumsum(f)/SR; br = np.clip(t/.07, 0, 1)*(.78 + .22*np.exp(-t/.25))
    x = sum(np.sin(k*ph + .3*k)*np.exp(-k*.23*(1.75 - br)) for k in range(1, 20)); x = np.tanh(1.8*pico(x)*(1 + sucio*.6*np.sin(2*np.pi*31*t)*np.exp(-t/.25))) + sucio*.22*paso_banda(ruido(n, 60), 300, 2400)*np.exp(-t/.12); return pico(paso_alto(x, 90)*ap(n, .018, .09))
@lru_cache(None)
def tuba(m, seg):
    n = int((seg + .05)*SR); t = np.arange(n)/SR; f = frec(m)*(1 + .02*np.exp(-t/.02)); ph = 2*np.pi*np.cumsum(f)/SR; br = np.clip(t/.03, 0, 1)*(.6 + .4*np.exp(-t/.12)); x = sum(np.sin(k*ph)*np.exp(-k*.42*(1.6 - br)) for k in range(1, 13)); return pico(np.tanh(1.8*pico(x))*(.55 + .45*np.exp(-t/.20))*ap(n, .010, .04))
@lru_cache(None)
def chirimia(m, seg, desde=None):
    """Una flauta de caña con lengüeta: nasal, chillona y un poco desafinada."""
    n = int((seg + .05)*SR); t = np.arange(n)/SR; f = np.full(n, frec(m)); d = min(.05, seg*.4)
    f *= 2**(((desde - m) if desde else -.6)/12*np.clip(1 - t/d, 0, 1)**1.4); f *= 1 + .011*np.sin(2*np.pi*6.0*t)*np.clip((t - .12)/.15, 0, 1); ph = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(k*ph + k*k*.2)*(np.exp(-((k*frec(m) - 1250)/900)**2) + .45*np.exp(-((k*frec(m) - 2900)/700)**2) + .10/k) for k in range(1, 22) if k*frec(m) < 9000); return pico((np.tanh(1.2*pico(x)) + .04*paso_banda(ruido(n, 61), 1500, 5000))*ap(n, .010, .04))
@lru_cache(None)
def zumba(m, seg, abre='oa'):
    """Un arpa de boca: una nota fija que cambia de vocal."""
    n = int((seg + .05)*SR); t = np.arange(n)/SR; ph = 2*np.pi*frec(m)*t; F = dict(o=450, a=950, i=2100, e=1600, u=330); a, b = F[abre[0]], F[abre[1]]; x = np.zeros(n); fo = a + (b - a)*np.clip(t/(seg*.7), 0, 1)
    for k in range(1, 40):
        if k*frec(m) < 6000: x += np.sin(k*ph)*(np.exp(-((k*frec(m) - fo)/230)**2) + .08/k)
    return pico(x*np.exp(-t/(seg*.55))*ap(n, .002, .04) + .12*paso_banda(ruido(n, 62), 1500, 5000)*np.exp(-t/.008))
@lru_cache(None)
def tropa(vs='ua', f=150, seg=.20, sem=0):
    """¡Ju! Un coro de hienas que en verdad son dos."""
    r = np.random.default_rng(70 + sem); L = []
    for k, v in ((.75, .9), (1.0, 1.0), (1.26, .8), (1.5, .55), (2.02, .30)): q = pico(voz(f*k*(1.12 + .05*r.random()), f*k*(.82 + .06*r.random()), seg*(1 + .15*r.random()), vs, ronco=.55))*v; L.append((q, .014*r.random(), 1.0))
    return pico(une_(*L))
@lru_cache(None)
def rasg(ns, seg=.12): n = int((seg + .10)*SR); x = np.zeros(n); [np.add.at(x, slice(int(.006*i*SR), n), cuerda_(frec(m), seg + .10, .50, .985, i)[:n - int(.006*i*SR)]) for i, m in enumerate(ns)]; return pico(paso_alto(np.tanh(1.3*pico(x)), 220)*ap(n, .001, .08))          # tres cuerdas de tripa sobre una lata

# ------------------------------------------------------------------------------ sus cosas
def filo(f=1.0): return pico(mix(golpe_seco(170*f, 70*f, .10, .7, 2600), metalico(760*f, .60, (1, 1.47, 2.09, 2.91, 4.33), 9)*.75, metalico(2300*f, .22, (1, 1.52, 2.4), 22)*.35, paso_banda(ruido(int(.05*SR), 80), 2400, 9500)*np.exp(-np.arange(int(.05*SR))/SR/.010)*.4))          # Herrumbre: una puerta de despensa con filo
def olla(f=1.0): return pico(mix(golpe_seco(210*f, 120*f, .09, .7, 3000), metalico(390*f, .95, (1, 1.51, 2.24, 3.15, 4.4), 6.5)*.95, metalico(1650*f, .30, (1, 1.6), 20)*.3))
def oxido(seg=.5, f=300): n, t = T(seg); fr = f*(1 + .25*np.sin(2*np.pi*1.6*t))*(1 + .04*np.sin(2*np.pi*37*t)); ph = 2*np.pi*np.cumsum(fr)/SR; return pico((np.tanh(3*np.sin(ph) + 1.4*np.sin(2.7*ph))*(.5 + .5*np.sign(np.sin(2*np.pi*19*t))) + .5*paso_banda(ruido(n, 81), 900, 5200))*np.minimum(t/.03, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def piedra(seg=.26): n, t = T(seg); return pico((paso_banda(ruido(n, 82), 2200, 8200)*(.6 + .4*np.sin(2*np.pi*(40 + 70*t/seg)*t)) + .25*np.sin(2*np.pi*(2300 + 1500*t/seg)*t))*np.sin(np.pi*np.clip(t/seg, 0, 1))**.6)
def rrr(seg=.5, f=112): n, t = T(seg); x = voz(f, f*1.15, seg, 'ao', ronco=1.0); m = min(n, len(x)); return pico(x[:m]*(.5 + .5*np.sign(np.sin(2*np.pi*24*t[:m]))) + .32*paso_banda(ruido(m, 3), 220, 1500)*np.hanning(m))
def grito(seg=.8, f=235): return pico(mix(voz(f*.85, f*1.25, seg, 'oa', vib=.02, ronco=.75), voz(f*.43, f*.62, seg, 'oa', ronco=.9)*.7, .25*paso_banda(ruido(int(seg*SR), 83), 700, 4200)*np.hanning(int(seg*SR))**.6))
def ja_(n=5, f=290, paso=.130, sube_=1.02):
    """Su risa: ronca, a tropezones, y cada tanto se le escapa un gallo."""
    r = np.random.default_rng(n*11 + int(f)); return une_(*[(pico(mix(voz(f*sube_**k*1.05, f*sube_**k*(1.9 if k % 3 == 2 else .74), paso*1.0, 'ia' if k % 3 == 2 else 'ae', ronco=.55), .30*paso_banda(ruido(int(paso*SR), k), 900, 4200)*np.hanning(int(paso*SR)))), paso*k*(1 + .05*r.random()), .65 + .35*(k % 2)) for k in range(n)])
def mm_(f=180, seg=.24, g=.86): return pico(paso_bajo(voz(f, f*g, seg, 'uo', vib=.01, ronco=.40), 1700))
def eh_(f=215, seg=.20, g=1.3): return pico(voz(f, f*g, seg, 'oa', ronco=.38))
def au_(f=300, seg=.34): return pico(voz(f*1.2, f*.60, seg, 'ai', ronco=.6))
def tos(): return une_((pico(paso_banda(voz(170, 130, .12, 'ue', ronco=1.0), 180, 2400)), 0, 1.0), (pico(paso_banda(voz(180, 125, .15, 'ue', ronco=1.0), 180, 2400)), .19, .9))
def mandon(L=(1, 1.12, .84), f=205, paso=.15): return une_(*[(pico(voz(f*k, f*k*.88, paso*.85, ('ea', 'oe', 'ao')[i % 3], ronco=.45)), paso*i, 1.0) for i, k in enumerate(L)])          # da una orden
def fiera(seg=.45, f=640): n, t = T(seg); x = voz(f*1.15, f*.72, seg, 'ao', vib=.03, ronco=.8); m = min(n, len(x)); return pico(paso_alto(x[:m]*(.6 + .4*np.sin(2*np.pi*31*t[:m])), 420))          # Tizón ruge: es muy chico
def eructo(seg=.75): n, t = T(seg); x = voz(105, 82, seg, 'oe', ronco=.9); m = min(n, len(x)); return pico(np.tanh(2.4*x[:m]*(.45 + .55*np.sign(np.sin(2*np.pi*(27 - 8*t[:m]/seg)*t[:m])))) + .3*paso_banda(ruido(m, 84), 200, 1400)*np.hanning(m))
def hierve(seg=1.2): r = np.random.default_rng(85); return une_(*[(pop(150 + 190*r.random(), .06), seg*r.random(), .3 + .5*r.random()) for _ in range(int(seg*11))])
def sorbo(): n, t = T(.42); return pico(paso_banda(ruido(n, 86), 700, 3600)*(.5 + .5*np.sin(2*np.pi*23*t))*np.sin(np.pi*t/.42)**.7 + .3*np.sin(2*np.pi*(320 + 500*t)*t)*np.sin(np.pi*t/.42))
def mordida(): return pico(mix(golpe_seco(190, 80, .09, .9, 3000), madera(1150, .05), madera(1600, .04)*.7, cronch()*.4))
def aullido(seg=1.4, f=330): n, t = T(seg); k = np.interp(t/seg, (0, .16, .7, 1), (.72, 1.18, 1.12, .70)); ph = 2*np.pi*np.cumsum(f*k*(1 + .012*np.sin(2*np.pi*5.5*t)))/SR; x = sum(np.sin(j*ph)*np.exp(-j*.55) for j in range(1, 9)) + .18*paso_banda(ruido(n, 87), 500, 2600); return pico(np.tanh(1.3*x)*np.minimum(t/.10, 1)*np.minimum((seg - t)/.35, 1).clip(0, 1))
def mil(seg=1.0): r = np.random.default_rng(88); return pico(une_(*[(aullido(seg*(.7 + .4*r.random()), 200 + 330*r.random()), .10*r.random(), .5 + .5*r.random()) for _ in range(9)]))
def espectro(seg=1.0): n, t = T(seg); return pico(paso_banda(ruido(n, 89), 260, 1500)*np.sin(np.pi*np.clip(t/seg, 0, 1))**1.4 + .4*np.sin(2*np.pi*np.cumsum(180 + 340*np.sin(np.pi*t/seg))/SR)*np.sin(np.pi*np.clip(t/seg, 0, 1))**2)
def catapulta(): return pico(mix(madera(300, .14), golpe_seco(160, 70, .11, .8, 1800), une_((boing(190, 420, .22)*.5, .02, 1.0), (oxido(.20, 420)*.3, .0, 1.0))))
def roca_(): return pico(mix(golpe_seco(120, 44, .32, 1.0, 1600), paso_banda(ruido(int(.8*SR), 90), 160, 2600)*np.exp(-np.arange(int(.8*SR))/SR/.16)*.9, une_(*[(madera(260 + 70*(k*3 % 4), .06), .10 + .075*k, .7 - .07*k) for k in range(7)])))
def viento(seg=1.4): n, t = T(seg); return pico(paso_banda(ruido(n, 91), 320, 1900)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.4, 1).clip(0, 1)*(.8 + .2*np.sin(2*np.pi*9*t)))

# ------------------------------------------------------------------------------ efectos de cada clip
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    from carronera_ataques import cuenta; import carronera_ataques2, carronera_tabla as TB
    q = T_[clip]; I = T_['_pega'].get(clip, []); r, z, ti = .22, -.12, -.22          # el rival a la derecha, ella un poco a la izquierda, Tizón arriba de su hombro
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .18, r)
    def avisa(L, v=.62): [p(BOM(), t, v*(.80 + .20*k/max(1, len(L) - 1)), ti*.4, .28) for k, t in enumerate(L)]
    def pega(t, f=1.0, v=.8, k=0): p(porrazo(f), t, v, r); p(chilla(k, .16), t + .04, .18, r)
    def aire(t, f0=300, f1=2300, v=.44, seg=.24): p(fuu(seg, f0, f1, .6), t - seg*.75, v, z)
    pa = lambda t, k=0, v=.3: p(pisoton(), t, v, z)
    if clip in TB.DE: avisa(cuenta(clip))
    if clip == 'Idle_loop': p(rrr(.4, 105), .6, .12, z); p(olfa(2), 3.35, .16, z); p(cacho(1), 1.0, .05, .1); p(fiera(.25), 6.05, .10, ti)
    elif clip == 'Te_vio':
        v, g, mi, to = I; p(olfa(3), .5, .20, z); p(alarma(), v, .20, 0, .3); p(chi_susto(), v + .05, .14, ti); p(eh_(230, .18, 1.4), v + .05, .30, z); p(fuu(.22, 300, 2200, .5), g - .2, .34, z); p(grito(1.0), g, .74, z, .42); p(metalico(1700, .5, (1, 1.5, 2.6), 9), g + .02, .16, .1, .3)
        p(grito(.8, 240), g + 1.05, .05, .5, 1.0); p(cacho(2), 4.47, .34, .4, .4); p(metalico(2100, .6, (1, 1.5, 2.4), 9), 4.52, .10, .4, .4); p(tos(), to, .42, z); p(mm_(180, .3, .8), to + .6, .24, z); p(rrr(.4, 118), 6.7, .26, z)
    elif clip == 'Tajo': h = I[0]; p(rrr(.35, 118), h - .55, .30, z); aire(h); p(filo(.9), h, .62, r, .2); p(crac_(), h, .42, r); pega(h, 1.1, .85); p(oxido(.22, 260), 2.62, .16, z); p(eh_(190, .16, 1.1), 2.6, .22, z); p(oxido(.26, 300), 2.98, .18, z); p(au_(230, .2), 3.0, .20, z)
    elif clip == 'Tres_tajos': [(aire(t, 320 + 70*k, 2300 + 250*k, .42), p(filo(.9 + .08*k), t, .50, r, .2), pega(t, .95 + .08*k, .64 + .08*k, k), p(tropa('ua', 140 + 12*k, .15, k), t, .24, z, .2)) for k, t in enumerate(I)]; p(crac_(), I[2], .45, r); cae(I[2] + .55, 1, .6)
    elif clip == 'Reves': h = I[0]; aire(h, 260, 2700, .55, .30); p(filo(.78), h, .52, r, .2); p(olla(1.5), h + .01, .24, r); pega(h, 1.05, .8); p(tierra(), h + .03, .30, r); p(tobogan(600, 300, .5, .05, 6), h + .5, .11, r); p(mm_(185, .22), 2.9, .22, z)
    elif clip == 'Cabezazo': h = I[0]; [pa(t, k, .42) for k, t in enumerate((.86, 1.18))]; p(rrr(.5, 110), h - .7, .34, z); p(olla(1.0), h, .92, r, .35); pega(h, 1.1, .72); [p(olla(1.0), h + .22*k, .30/k, r, .5) for k in (1, 2, 3)]; p(estrellas(5, .18), h + .35, .12, r); p(mm_(170, .4, .7), 2.75, .26, z)
    elif clip == 'Desentierro': h, s0 = I; p(filo(.8), 1.32, .34, z); p(tierra(), 1.33, .40, z); p(rrr(.45, 112), h - .5, .34, z); aire(h, 240, 2600, .5, .26); p(tierra(), h, .62, .1); p(ras(.4, 700), h, .30, .1); pega(h, 1.1, .85); p(tobogan(480, 1500, .55, .02, 6), h + .06, .12, r, .3); p(tobogan(1500, 420, .55, .02, 6), s0 - .58, .11, r, .3); cae(s0, 2, .95); p(bum(.4), s0, .26, r); p(estrellas(4, .18), s0 + .3, .10, r)
    elif clip == 'Aplaston': h = I[0]; pa(1.28, 0, .5); p(grito(.62, 200), h - .66, .46, z, .3); p(tobogan(380, 1000, .30, .02, 5), h - .62, .10, z, .3); p(vuela_(.30, 1100, 380), h - .32, .14, .1); p(bum(1.1, 3), h, .80); p(roca_(), h, .52, .1, .2); pega(h, 1.3, .85); p(cadena_(.5, 12), h + .02, .26); p(tierra(), h + .1, .34); p(estrellas(5, .18), h + .7, .11, r); p(ja_(4, 250), 3.5, .28, z); p(mm_(175, .3), 5.0, .20, z)
    elif clip == 'Bocado': h = I[0]; p(tela(.2), .55, .16, r); [p(paso_alto(ras(.05, 5200), 3000), .80 + .10*k, .20, r) for k in range(7)]; p(chilla(2, .12), 1.2, .14, r); p(olfa(1), 1.6, .20, z); p(mordida(), h, .85, r); p(crac_(), h + .01, .55, r); pega(h, .95, .6); [p(mordida(), h + .42 + .26*k, .24, z) for k in range(3)]; p(eh_(200, .4, .9), 3.05, .26, z); p(brillitos(('A5', 'D6', 'F6')), 2.95, .16, z, .3); p(paso_alto(ras(.12, 4200), 2200), 4.0, .10, z)
    elif clip == 'Cuchilla': h, b = I; p(rrr(.4, 116), h - .75, .30, z); [p(fuu(.18, 340 + 60*k, 1500 + 200*k, .5), h - .16 + .10*k, .36, -.1 + .14*k) for k in range(4)]; p(filo(1.05), h, .55, r, .2); pega(h, .95, .68); p(filo(.85), h + .34, .62, .5, .4); p(metalico(900, .8, (1, 1.5, 2.3), 6), h + .36, .22, .5, .4); p(eh_(210, .2, 1.3), 2.75, .28, z); [pa(3.05 + .16*k, k, .36) for k in range(6)]; p(grito(.5, 215), b - .5, .34, z); p(porrazo(1.2), b, .9, .2); p(chilla_largo(.5), b + .04, .18, .2); p(oxido(.22, 280), b + .42, .24, .3); cae(b + .72, 1, .7); p(chi(2), 5.2, .10, ti); p(mm_(190, .3, 1.1), 5.0, .22, z)
    elif clip == 'Red': h = I[0]; p(tela(.3), h - .9, .26, z); aire(h - .12, 420, 1500, .42, .34); p(tela(.35), h - .06, .46, r); p(plaf(.5), h, .42, r); [p(cacho(k), h + .02 + .05*k, .16, r) for k in range(4)]; pega(h, .7, .45); [p(estira(.28, 120, 320), h + .5 + .55*k, .16, r) for k in range(3)]; p(ja_(5, 280), 2.9, .30, z, .2)
    elif clip == 'Tambor': [(p(BOM(), t, 1.0, z*.3, .4), p(cuero(70, .95, .8, 7), t, .70, 0, .3), p(fuu(.36, 260, 1500, .3), t, .26, .1), p(tropa('ua', 135 + 9*k, .18, 3 + k), t, .26, z, .3)) for k, t in enumerate(I)]; pega(I[0] + .30, .6, .36, 0); pega(I[2] + .30, .7, .42, 1); [p(ras(.35, 800), t + .3, .18, r) for t in I]; p(chi_orden(), 4.7, .12, ti); p(ja_(4, 270), 4.9, .24, z)
    elif clip == 'Cuerno': h = I[0]; p(aspira(.75, 220, 380), h - .85, .34, z); p(cuerno_(45, 1.30, 43, .9), h, .72, .05, .45); p(cuerno_(52, 1.25, 50, .7), h + .02, .30, .2, .5); p(viento(1.45), h, .40, .2); p(ras(.8, 900), h + .15, .26, r); p(chilla_largo(.7), h + .15, .16, r); p(suspiro_(.25), 3.55, .26, z); p(cuerno_(57, .16, 60, 1.0), 3.88, .22, z); p(mm_(190, .2, .8), 4.2, .24, z)
    elif clip == 'Estandarte': h = I[0]; p(tela(.25), .9, .26, z); p(grito(.70, 225), 1.18, .62, z, .4); p(porrazo(.9), h, .60, z); p(bum(.7), h, .52, z); p(madera(260, .16), h, .50, z); p(tela(.4), h + .05, .30, z); p(cuerno_(50, .8, 47, .6), h + .02, .30, 0, .5); [p(BOM(), t, .60, ti*.4, .3) for t in (3.0, 3.5)]; [p(tropa('ua', 150, .16, k), t, .30, (-.4, .4)[k % 2], .4) for k, t in enumerate((2.5, 3.0, 3.5))]; p(cacho(0), 3.98, .5, z, .3); p(olla(.9), 3.98, .42, z, .3); p(au_(240, .3), 4.04, .28, z); p(fiera(.3), 4.9, .12, ti)
    elif clip == 'Aliento': h = I[0]; p(mandon((1, 1.1), 200), .55, .30, z); p(alitas(.5), .9, .12, ti); p(aspira(.45, 500, 820), h - .48, .24, ti); p(fiera(.55, 560), h - .02, .30, ti); p(flama(), h, .72, .1); p(fuego(2.4), h, .52, .2); p(viento(1.3), h, .20, .1); pega(h + .10, .6, .4); [p(au_(520 + 40*k, .14), h + .5 + .34*k, .10, r) for k in range(4)]; p(chi(3, 1.1), 3.45, .16, z); p(corazon(), 4.1, .34, z); p(mm_(215, .4, 1.15), 4.2, .28, z)
    elif clip == 'Estofado': h = I[0]; p(hierve(1.4), .1, .22, z); p(olfa(2), .75, .20, z); p(suspiro_(.2), 1.1, .16, z); aire(h - .10, 280, 1400, .40, .3); p(plaf(.45), h - .20, .30, z); p(plaf(.7), h, .85, r); p(hierve(3.2), h + .1, .34, r); pega(h + .04, .6, .4); [p(estira(.24, 110, 280), t, .13, r) for t in (3.1, 3.8, 4.5)]; p(tobogan(430, 250, .8, .05, 5), h + .8, .10, r); p(sorbo(), 3.4, .26, z); p(eh_(190, .3, .8), 4.2, .28, z); p(ja_(3, 250), 5.0, .20, z)
    elif clip == 'Soldado': h = I[0]; la = 1.36; p(oxido(.30, 260), .25, .20, z); p(cacho(0), .55, .30, z); p(mandon((1, .9, 1.15), 215), .72, .34, z); p(estira(.35, 90, 190), la - .42, .20, z); p(catapulta(), la, .85, z); p(vuela_(h - la, 1500, 800), la + .03, .20, 0, .3); p(cacho(0), h, .70, r, .3); p(olla(1.25), h, .62, r, .3); pega(h, .9, .6); p(estrellas(4, .18), h + .5, .10, r); [p(cacho(k), h + .75 + .13*k, .24 - .06*k, r) for k in range(3)]; p(chilla(3, .2), 3.2, .16, r); p(eh_(230, .4, 1.4), 4.3, .28, z); p(corazon(), 4.75, .24, z); p(tropa('oa', 170, .3), 5.0, .10, z, .4)
    elif clip == 'Ariete': h = I[0]; ch = 2.30 if os.environ.get('CARRONERA_JUEGO') == '1' else 2.75; p(mandon((1, 1, 1.2), 210), .15, .30, z); [p(pisoton(), .5 + .25*k, .34, z) for k in range(4)]; p(grito(1.15, 205), 1.48, .50, 0, .3); [p(pisoton(), 1.5 + .155*k, .42, .02*k) for k in range(8)]; [p(cacho(k), 1.56 + .155*k, .20, .02*k) for k in range(8)]; p(madera(230, .2), h, .60, r); pega(h, 1.3, .95); p(roca_(), ch, .95, .4, .3); p(bum(1.0, 3), ch, .56, .4); p(olla(.8), ch + .01, .40, .4, .4); p(chilla_largo(.4), h + .1, .16, r); [p(cacho(k + 1), ch + .30 + .17*k, .30 - .04*k, .4, .3) for k in range(5)]; p(estrellas(6, .18), ch + .65, .12, .4); p(mm_(180, .5, .7), ch + 1.15, .28, .2); p(chi(2, .9), ch + 1.85, .12, .2)
    elif clip == 'Mil_voces': h = I[0]; [p(espectro(.8), .30 + .30*k, .13, (-.5, .5, -.2, .2)[k], .6) for k in range(4)]; [p(tropa('ua', 125 + 8*k, .16, k), t, .26, 0, .5) for k, t in enumerate((.5, 1.0, 1.5))]; p(aspira(.4, 220, 360), h - .45, .30, z); p(mil(1.25), h, .66, 0, .75); p(grito(.7, 225), h, .40, z, .4); [p(espectro(.6), h - .35 + .06*k, .20, (-.6, .6, -.3, .3)[k], .4) for k in range(4)]; pega(h + .02, .7, .5); p(chilla_largo(.7), h + .2, .20, r); [p(paso_(k, 260), h + .3 + .11*k, .24 - .02*k, r + .06*k) for k in range(8)]; p(espectro(.7), 3.5, .16, -.4, .7); p(tropa('ua', 210, .14), 4.08, .12, -.5, .7); p(au_(330, .3), 4.13, .44, z); p(chi_susto(), 4.14, .14, ti); p(tos(), 5.0, .24, z)
    elif clip == 'Horda':
        h = I[0]; [(p(mandon((1.0 + .06*k, .9), 200), t - .46, .26, z), p(fuu(.34, 420, 1700, .4), t - .40, .30, .1*k), p(caida(), t, .42, (.05, .4, -.4)[k]), p(cacho(k), t, .40, (.05, .4, -.4)[k], .3)) for k, t in enumerate((.75, 1.25, 1.75))]; p(grito(.75, 220), 2.36, .62, z, .45)
        [(p(pisoton(), g, .40, z), p(tropa('ua', 130 + 5*k, .17, k % 4), g, .30 + .02*k, (-.35, .35)[k % 2], .4), p(cacho(k), g, .12, (.4, -.4)[k % 2])) for k, g in enumerate((3.0, 3.5, 4.0, 4.5, 5.0))]; pa(5.44, 0, .5); p(grito(.62, 250), h - .56, .56, z, .3); p(vuela_(.34, 1300, 360), h - .36, .16, .1); p(bum(1.6, 3), h, .90, 0, .35); p(roca_(), h, .62, 0, .3); p(flama(), h + .02, .80); p(fuego(1.8), h + .05, .46); p(tropa('oa', 160, .6), h + .02, .40, 0, .5); [p(cacho(k), h + .06 + .05*k, .22, .3 - .2*k) for k in range(5)]; p(chilla_largo(.7), h + .1, .20, .3); p(caida(), h + 1.05, .6, .5); p(estrellas(7, .17), h + 1.4, .12, .5)
        [p(suspiro_(.18), 6.95 + .52*k, .24, z) for k in range(3)]; p(eh_(210, .22, 1.4), 8.5, .30, z); [p(paso_(k, 170), 9.1 + .16*k, .24, z) for k in range(4)]; p(rrr(.4, 118), 9.35, .30, z); p(corazon(), 10.0, .30, -.3); p(mm_(220, .4, 1.15), 10.1, .30, z); p(cacho(2), 11.06, .46, -.2, .3); p(metalico(2100, .6, (1, 1.5, 2.4), 9), 11.08, .12, -.2, .4); p(tropa('ua', 175, .2), 11.4, .24, 0, .4); p(chi(2, 1.1), 11.5, .12, ti)
    elif clip == 'Saludo': a, b = I; p(olla(1.35), a, .34, z); p(porrazo(.6), a, .46, z); p(eh_(200, .16, 1.0), a + .02, .34, z); p(tropa('ua', 160, .18), a + .5, .12, .4, .6); p(tela(.15), 2.8, .16, z); p(cacho(3), b - .1, .26, z); p(mm_(215, .4, 1.2), b, .32, z); p(hierve(1.2), b + .1, .18, z); p(corazon(), b + .55, .22, z); p(fiera(.25, 700), 5.2, .10, ti)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Pasa_lista':
        b, c, e, tz, sa = I; p(tos(), .45, .34, z); p(papel(.10), .9, .24, z); f = lambda t, k, l: (p(mandon(((1, .84), (1, 1.1, .84), (1, 1.12, .9))[k], 205), t - .62, .36, l), p(cacho(k if k < 2 else 3) if k < 2 else madera(900, .08), t, .46, l, .25), p(ras(.07, 3000), t + .62, .24, l), p(mm_(195, .16, 1.1), t + .5, .24, l))
        f(b, 0, -.4); f(c, 1, -.1); f(e, 2, .25); p(metalico(2100, .5, (1, 1.5, 2.4), 9), c + .02, .14, -.1, .3); [p(paso_(k, 160), t + .24*k, .20, l) for t, l in ((2.6, -.3), (5.1, 0)) for k in range(4)]; p(chi(2, 1.2), 6.6, .14, .45); p(eh_(220, .2, 1.4), 7.2, .30, .2); [p(paso_(k, 160), 7.4 + .22*k, .20, .25) for k in range(3)]; p(fiera(.35, 700), tz, .20, .45); p(mm_(215, .3, 1.15), tz + .45, .28, .3); p(ras(.07, 3000), 9.2, .24, .3); p(porrazo(.5), sa, .42, .3); p(chi_orden(), sa + .18, .16, .45); p(corazon(), sa + .55, .26, .3); p(tropa('oa', 210, .3), sa + 1.0, .08, .3, .4)
    elif clip == 'Sopa':
        a, b, c, tr, er = I; p(hierve(3.4), 0, .20, .1); [p(madera(520 + 60*(k % 2), .06), .2 + .34*k, .20, .1) for k in range(4)]; p(olfa(2), .9, .22, z); [(p(plaf(.4), t - .34, .34, z), p(cacho(3), t, .30, l, .2), p(mm_(200 + 12*k, .14, 1.1), t + .06, .22, l)) for k, (t, l) in enumerate(((a, -.4), (b, .1), (c, .35)))]; p(eh_(215, .3, 1.4), 5.0, .30, z); p(hierve(2.6), 4.6, .10, .1)
        p(cacho(1), 6.1, .07, .4, .6); p(mm_(190, .4, .75), 6.6, .26, z); p(eh_(230, .16, 1.4), 7.5, .26, z); p(tela(.12), 7.9, .16, z); p(sorbo(), tr, .55, z); p(sorbo(), tr + .42, .40, z); p(plaf(.3), tr + .1, .2, z); p(eructo(.85), er, .80, z, .4); p(chi_susto(), er + .1, .14, ti); p(cacho(0), 10.95, .20, -.4); p(cacho(0), 11.25, .18, -.4); p(mm_(215, .35, 1.1), 10.9, .28, z)
    elif clip == 'Nadie_se_queda_atras':
        cr, *G, ab = I; p(crac_(), cr, .90, .2, .2); p(madera(420, .10), cr + .01, .5, .2); p(au_(380, .24), cr + .10, .38, z); p(trapo(), cr + .62, .5, .3); p(oh_largo(), cr + .95, .22, z); [p(mix(madera(1500, .05), golpe_seco(240, 120, .06, .7, 3000), metalico(2100, .14, (1, 1.6), 26)*.4), t, .62, .2, .15) for t in G[:-1]]; d = G[-1]; p(porrazo(.6), d, .62, .1); p(cacho(4), d, .30, .1); p(paso_bajo(grito(1.2, 420), 900), d + .10, .34, z); p(chi_susto(), d + .1, .12, ti); p(suspiro_(.3), d + 1.5, .26, z); p(snif(), d + 1.85, .22, z)
        p(oxido(.18, 420), 7.0, .10, .2); p(mm_(200, .25, 1.2), 7.4, .26, z); p(trapo(), ab, .26, .1); p(corazon(), ab + .2, .34, .1); p(corazon(), ab + 1.2, .26, .1); p(mm_(220, .6, 1.05), ab + .4, .30, z); [p(trapo(), ab + 1.5 + .4*k, .14, .1) for k in range(3)]; p(eh_(215, .2, 1.2), 11.1, .26, z)
    elif clip == 'Fuego_de_Tizon':
        a, b, ap = I; p(aspira(.45, 520, 860), a - .5, .22, 0); p(pop(420, .08), a, .34, 0); p(paso_alto(ras(.14, 2600), 1200), a + .02, .14); p(chi(1, .8), a + .45, .16, 0); p(mm_(200, .35, .8), a + .8, .26, z); p(mm_(230, .2, 1.3), a + 1.4, .22, z); p(aspira(.45, 520, 860), b - .52, .22, 0); [p(mix(piedra(.07), hueso(3)*.5), t, .42, .1) for t in (b - .34, b)]; p(flama(), b + .02, .60, .1); p(fuego(1.2), b + .04, .42, .1); p(fiera(.8, 560), b + .05, .24, 0); p(chi_susto(), b + 1.0, .14, 0)
        p(chi(6, 1.15, .10), b + 1.25, .22, 0); p(au_(330, .3), b + 1.22, .24, z); [p(cachetada(), b + 1.85 + .30*k, .30, z) for k in range(5)]; p(ja_(5, 290), b + 1.9, .24, z); p(alitas(.5), b + 3.75, .16, -.1); p(cacho(1), b + 4.22, .30, z); p(fiera(.6, 600), ap + .75, .30, -.05, .4); p(ja_(3, 270), ap + 1.5, .22, z)
    elif clip == 'Afila':
        *F, mi, ol = I; [p(piedra(.27), t - .06, .40, .05, .25) for t in F]; [p(metalico(2500 + 90*k, .35, (1, 1.5), 14), t + .16, .07, .05, .3) for k, t in enumerate(F)]; p(brillitos(('A6', 'D7')), mi, .20, .05, .4); p(metalico(2900, .9, (1, 1.5, 2.2), 6), mi, .16, .05, .5); p(mm_(200, .3, 1.25), mi + .35, .32, z); p(cacho(1), ol, .32, z); p(oxido(.14, 520), ol - .02, .12, z); p(eh_(210, .3, 1.15), ol + .4, .26, z); p(alitas(.3), 7.4, .16, ti); p(fiera(.3, 660), 7.65, .22, ti); p(ja_(5, 280), 8.28, .34, z); p(oxido(.18, 260), 9.6, .12, z)
    elif clip == 'Baila_loop': [(p(pisoton(), .5*k, .42, z), p(tropa('ua', 150 + 12*(k % 4), .17, k % 4), .5*k, .26, (-.4, .4)[k % 2], .3)) for k in range(8)]; [p(cacho(k), .25 + .5*k, .16, (.35, -.35)[k % 2]) for k in range(8)]
    elif clip == 'Camina_loop': [(p(pisoton(), .5*k, .40, z), p(cadena_(.3, 5, k), .5*k + .02, .14, .1), p(cacho(k), .5*k + .25, .08, .15)) for k in range(8)]
    elif clip == 'Corre_loop': [(p(pisoton(), .7*k + d, v, z), p(cacho(k + int(d*10)), .7*k + d + .05, .10, .1)) for k in range(6) for d, v in ((.02, .34), (.09, .26), (.30, .36), (.37, .28))]; [p(suspiro_(.14), .7*k + .4, .26, z) for k in range(6)]; [p(cadena_(.4, 9, k), .7*k, .12, .1) for k in range(6)]
    elif clip == 'Bloqueo': b = I[0]; p(tela(.12), .2, .18, z); p(filo(.75), b, .80, .1, .3); p(olla(.8), b, .40, .1, .4); p(eh_(200, .16, .9), b + .02, .30, z); p(mix(madera(600, .06), cacho(4)*.4), 1.75, .20, z); p(eh_(215, .22, 1.45), 2.0, .30, z); p(rrr(.4, 120), 3.0, .28, z)
    elif clip == 'Golpe_fuerte': h, s0 = I; p(porrazo(1.3), h, 1.0, .1); p(au_(300, .4), h + .03, .38, z); p(tobogan(700, 380, .5, .03, 6), .35, .10, z); p(caida(), s0, .95); p(bum(.6), s0, .40); p(olla(1.0), s0 + .02, .70, z, .4); p(filo(.8), s0 + .06, .30, .4); p(estrellas(4, .18), s0 + .25, .11); p(paso_bajo(eh_(210, .3, 1.4), 900), 1.8, .44, z, .5); p(paso_bajo(mandon((1, 1.1, 1.3), 215), 900), 2.6, .44, z, .5); p(cacho(1), 3.45, .30, z); p(pop(300, .08), 3.72, .40, z); p(eh_(230, .2, 1.4), 3.8, .28, z); p(rrr(.5, 118), 5.05, .34, z)
    elif clip == 'Golpe': p(porrazo(1.0), .05, .8, r); p(au_(290, .2), .08, .3, z)
    elif clip == 'Aturdido_loop': p(estrellas(8, .2), 0, .20, .1); p(mm_(190, .7, .7), .3, .26, z); p(olla(1.1), .02, .18, z, .5)
    elif clip == 'Duerme_loop': [p(paso_bajo(ronquido(), 900), .30 + 4*k, .56, z, .2) for k in range(2)]; [p(suspiro_(.6), 2.3 + 4*k, .14, z) for k in range(2)]; p(ja_(3, 210, .15), 3.0, .16, z); [p(chi(1, .6), 1.9 + 4*k, .07, .05) for k in range(2)]; p(mandon((1, .84), 170, .2), 6.6, .12, z)
    elif clip == 'Victoria': a, b, c, ab, au = I; [(p(pisoton(), t, .46, z), p(tropa('ua', 150 + 14*k, .2, k), t - .20, .40 + .05*k, 0, .4), p(cacho(k), t, .24, .2)) for k, t in enumerate((a, b, c))]; p(grito(.8, 240), c, .52, z, .45); p(mm_(210, .3, 1.2), 4.2, .24, z); p(filo(.8), 4.85, .26, .3); p(cacho(0), ab, .30, -.2); p(cacho(1), ab + .06, .30, .2); p(corazon(), ab + .25, .34, 0); p(mm_(215, .6, 1.1), ab + .4, .30, z); p(aullido(1.5, 330), au, .52, z, .55); p(aullido(1.2, 620), au + .20, .16, ti, .6); p(tropa('oa', 220, .5), au + .5, .14, .3, .7); p(chi(3, 1.1), 11.0, .14, ti)
    elif clip == 'Muerte':
        h, sa, ca, ta, *BU = I; p(porrazo(1.2), h, .95, .1); p(au_(290, .35), h + .03, .34, z); p(mm_(180, .5, .7), .65, .24, z); p(oxido(.2, 280), 1.3, .18, z); p(filo(.75), 1.42, .30, .1); p(suspiro_(.35), 1.75, .20, z); p(porrazo(.5), sa, .44, z); p(eh_(195, .22, 1.0), sa + .02, .32, z); p(tropa('ua', 170, .2), sa + .6, .08, -.4, .7); p(mm_(190, .4, .7), 3.4, .22, z); p(caida(), ca, 1.0); p(bum(.9), ca, .50); p(tierra(), ca, .36); p(olla(1.0), ca + .10, .34, z, .4); p(cadena_(.5, 9), ca + .05, .24, .1); p(alitas(.8), 4.3, .14, -.1); p(chi(1, .7), 5.2, .18, -.1); p(alitas(.7), 5.75, .14, -.1); p(tela(.35), ta - .1, .34, 0); p(chi(1, .6), 7.3, .16, .1); p(snif(), 8.0, .10, .1); [p(BOM(), t, .74 - .08*k, .1, .5) for k, t in enumerate(BU)]; p(chi(1, .5), 12.6, .14, .1)
def cadena_(seg=.4, k=9, sem=0): r = np.random.default_rng(131 + sem); return une_(*[(pico(mix(metalico(1700 + 1300*r.random(), .10, (1, 1.53, 2.41), 34), madera(900 + 500*r.random(), .03)*.5)), seg*(i + r.random()*.6)/k, .35 + .55*r.random()) for i in range(k)])          # argollas, llaves y dientes que cuelgan
def oh_largo(): return pico(voz(300, 210, .55, 'oa', vib=.05, ronco=.4))

# ------------------------------------------------------------------------------ canciones. Corcheas: (corchea, nota, cuánto dura, desde dónde se resbala)
RE = 38          # la tropa toca en re, con la segunda pegada: suena a amenaza
VUELTAS = dict(a=(0, 0, 1, 0), b=(0, 3, 1, 0), c=(0, -2, 1, 0), d=(5, 0, 1, 0))
GOLPES = {0: 0, 3: 0, 4: 1, 6: 0, 7: -2}          # el pie de la marcha en un compás: corchea -> salto desde la raíz
TEMA = [[(0, 'D5', 2, 'C5'), (2, 'A4', 1, None), (3, 'D5', 1, None), (4, 'D#5', 2, 'D5'), (6, 'D5', 2, None)], [(0, 'C5', 2, None), (2, 'A#4', 1, None), (3, 'A4', 1, None), (4, 'A#4', 2, None), (6, 'G4', 2, None)], [(0, 'A4', 1, None), (1, 'A#4', 1, None), (2, 'C5', 1, None), (3, 'D5', 1, None), (4, 'F5', 2, 'D#5'), (6, 'D#5', 2, None)], [(0, 'D5', 3, 'D#5'), (3, 'C#5', 1, None), (4, 'D5', 4, None)]]
AC = [(50, 53, 57), (49, 52, 57), (50, 53, 57), (50, 53, 57), (50, 55, 58), (50, 53, 57), (49, 52, 57), (50, 53, 57)]; TU = [(38, 45), (45, 40), (38, 45), (38, 33), (43, 38), (38, 45), (33, 40), (38, 38)]
MARCHA = [[(0, 'A4', 1, None), (1, 'A4', 1, None), (2, 'D5', 2, 'C5'), (4, 'F5', 1, None), (5, 'E5', 1, None), (6, 'D5', 2, None)], [(0, 'C#5', 1, None), (1, 'D5', 1, None), (2, 'E5', 2, 'D5'), (4, 'G5', 1, None), (5, 'F5', 1, None), (6, 'E5', 2, None)], [(0, 'F5', 1, None), (1, 'A5', 1, 'G5'), (2, 'A5', 1, None), (3, 'G5', 1, None), (4, 'F5', 1, None), (5, 'E5', 1, None), (6, 'D5', 2, None)], [(0, 'A4', 2, None), (2, 'C#5', 2, None), (4, 'D5', 3, 'C#5')],
          [(0, 'G5', 2, 'F5'), (2, 'A#5', 1, None), (3, 'A5', 1, None), (4, 'G5', 2, None), (6, 'D5', 2, None)], [(0, 'F5', 2, None), (2, 'A5', 1, None), (3, 'G5', 1, None), (4, 'F5', 2, None), (6, 'A4', 2, None)], [(0, 'C#5', 1, None), (1, 'E5', 1, None), (2, 'G5', 1, None), (3, 'E5', 1, None), (4, 'F5', 1, None), (5, 'E5', 1, None), (6, 'C#5', 2, None)], [(0, 'D5', 2, None), (2, 'A4', 1, None), (3, 'A4', 1, None), (4, 'D5', 3, 'C#5')]]
class Banda:
    """Toca dentro de un tramo: nada suena después de `fin`, salvo lo que se deja sonar a propósito."""
    def __init__(s, Z, t0, fin, vol): s.Z, s.t0, s.fin, s.vol = Z, t0, fin, vol
    def pon(s, x, t, v, lado=0.0, eco=.12, cola=.0):
        a = s.t0 + t
        if a >= s.fin - .02 or t < -.01: return
        n = int((s.fin - a + cola)*SR); x = np.asarray(x)
        if len(x) > n: x = x[:n].copy(); m = min(int(.03*SR), n); x[-m:] *= np.linspace(1, 0, m)
        s.Z.poner(x, a, v*s.vol, lado, eco)
    def bate(s, tipo, t0, t1, v=1.0, desde=0):          # semicorcheas: cuero grande, cuero chico, ollas, huesos
        G = dict(guerra=('x.....x.x..x..x.', '...xx.....x...xx', '....x.......x...', 'x.x.x.x.x.x.x.x.'), furia=('x..x..x.x..x..x.', '..xx.xx...xx.xxx', '....x..x....x.x.', 'xxxxxxxxxxxxxxxx'), pasos=('x...x...x...x...', '......x.......xx', '....x.......x...', '..x...x...x...x.'), cacharros=('x.......x.......', '...........x..x.', '....x.......x...', '..x.x.xx..x.x.xx'), poco=('x...............', '..........x...x.', '................', '..x...x...x...x.'))[tipo]; S_ = B/4; k = 0
        while t0 + k*S_ < t1 - .01:
            i = (desde + k) % 16; t = t0 + k*S_; ac = 1.0 if i % 4 == 0 else .72
            if G[0][i] == 'x': s.pon(bom1(), t, .56*v*ac, -.05, .14)
            if G[1][i] == 'x': s.pon(bom2() if i % 3 else bom3(), t, .34*v*ac, .25, .16)
            if G[2][i] == 'x': s.pon(cacho(k//4), t, .26*v, -.30, .22)
            if G[3][i] == 'x': s.pon(hueso(k) if tipo != 'cacharros' else cuchara(k), t, (.17 if i % 4 == 0 else .10)*v, .38, .10)
            k += 1
    def pie(s, vuelta, t0, t1, v=1.0, c0=0):
        """El pie de la marcha: cuerno grave y arpa de boca, siempre las mismas cinco notas."""
        k = 0
        while t0 + k*E_ < t1 - .01:
            t = t0 + k*E_; i = k % 8
            if i in GOLPES:
                m = RE + VUELTAS[vuelta][(c0 + k//8) % 4] + GOLPES[i]; L = {0: 2.6, 3: .9, 4: 1.7, 6: .9, 7: .9}[i]*E_; L = min(L, t1 - t); s.pon(cuerno_(m + 12, L*.92, None, .5), t, .24*v, -.22, .16); s.pon(tuba(m, L*.9), t, .34*v, 0, .05); s.pon(zumba(m + 12, L, 'oa' if i in (0, 4) else 'ae'), t, .13*v, .40, .10)
            k += 1
    def guerra(s, vuelta, t0, t1, bate='guerra', v=1.0, c0=0): s.pie(vuelta, t0, t1, v, c0); s.bate(bate, t0, t1, v)
    def golpe(s, t, st=0, seg=.9, v=1.0, gritan=False):
        s.pon(cuerno_(RE + 12 + st, seg, None, .7), t, .34*v, -.25, .25); s.pon(cuerno_(RE + 19 + st, seg, None, .5), t, .24*v, .25, .25); s.pon(tuba(RE + st, seg), t, .42*v); s.pon(bom1(), t, .74*v, 0, .2); s.pon(cuero(120, .7, .8, 9), t, .46*v, .1, .25); s.pon(cacho(0), t, .30*v, -.3, .3); s.pon(plato(1.3), t, .15*v, .3, .25)
        if gritan: s.pon(tropa('ua', 150, .20, 1), t, .30*v, -.25, .35); s.pon(tropa('ua', 168, .20, 2), t + .01, .24*v, .3, .35)
    def sube(s, t0, t1, st=0, v=.8):
        """La espera: arpa de boca y huesos; en el último pulso redobla el cuero."""
        n = int(round((t1 - t0)/E_)); [s.pon(zumba(RE + 12 + st, E_*.95, 'ue' if k % 2 else 'oa'), t0 + E_*k, .24*v*(.55 + .45*k/max(1, n - 1)), .3, .08) for k in range(n)]; [s.pon(hueso(k), t0 + E_*k, .13*v, -.3) for k in range(n)]; [s.pon(tuba(RE + st, B*.6), t0 + B*k, .26*v) for k in range(int(round((t1 - t0)/B)))]; [s.pon(bom2() if k % 2 else bom3(), t1 - B + B/6*k, (.12 + .06*k)*v, .15 - .06*k, .12) for k in range(6)]
    def nota_larga(s, m, t, seg, v=.2, lado=0.0): s.pon(cuerno_(m, seg, None, .2), t, v, lado, .4)
    def tema(s, c, t, v=1.0, oct=0, L=TEMA, inst=chirimia, lado=.12): [s.pon(inst(nota(q) + 12*oct, d*E_*.94, nota(b) + 12*oct if b else None), t + a*E_, .20*v, lado, .26) for a, q, d, b in L[c % len(L)]]
    def marcha(s, t0, t1, v=1.0, c0=0, tema=True, inst=chirimia, oct=0, bate='cacharros'):
        """La marcha de los cacharros: tuba, cuerdas de tripa sobre una lata, cucharas y chirimía."""
        c = c0; t = t0
        while t < t1 - .01:
            for i in range(4):
                x = t + i*B
                if x < t1 - .01:
                    if i % 2 == 0: s.pon(tuba(TU[c % 8][i//2], B*.72), x, .44*v, -.08, .05)
                    else: s.pon(rasg(tuple(m + 12 for m in AC[c % 8])), x, .28*v, .34, .12)
                    if i == 3 and x + E_ < t1 - .01: s.pon(rasg(tuple(m + 12 for m in AC[c % 8])), x + E_, .18*v, .34, .12)
            if tema: [s.pon(inst(nota(q) + 12*oct, d*E_*.88, nota(b) + 12*oct if b else None), t + a*E_, .19*v, -.15, .22) for a, q, d, b in MARCHA[c % 8] if t + a*E_ < t1 - .01]
            c += 1; t += CP
        if bate: s.bate(bate, t0, t1, v)
    def suave_(s, t0, t1, v=1.0, c0=0, inst='caja', lento=1.0):
        """La misma marcha, despacio y bajito: cajita, cuerdas y un cuerno lejos."""
        c = c0; t = t0; e = E_*lento
        while t < t1 - .01:
            A = AC[c % 8]; [s.pon(campana(N_(q)*2, d*e*1.4, .7) if inst == 'caja' else limpia(nota(q), d*e*1.5), t + a*e, (.19 if inst == 'caja' else .28)*v, .1, .45, .3) for a, q, d, _ in MARCHA[c % 8] if t + a*e < t1 - .02]; [s.pon(limpia(A[(0, 1, 2, 1)[j]], B*lento*1.6), t + B*lento*j, .19*v, (-.2, .2)[j % 2], .35, .25) for j in range(4) if t + B*lento*j < t1 - .02]; s.pon(cuerno_(A[0], CP*lento*.95, A[0], .05), t, .07*v, -.3, .6); c += 1; t += CP*lento
def musica(Z, video, G, t0, d):
    """Cada escena es un pedazo de la misma canción: el aviso, el golpe y la vuelta."""
    k = 0
    for i, e in enumerate(G):
        c = e['clip']; D = d[i]; ult = i == len(G) - 1; B_ = Banda(Z, t0[i], t0[i] + D + (.35 if ult else 0), .95); IM = e['_i']; p = lambda *a: B_.pon(*a)
        if video == 'ataques':
            if c == 'Idle_loop': B_.golpe(0, 0, .40, .9, True); B_.guerra('a', 0, D, v=.85); B_.tema(0, 0, .85); B_.tema(1, CP, .85)
            elif c == 'Te_vio': p(tuba(26, 1.0), 0, .3); B_.sube(0, CP - .02, 0, .7); B_.golpe(CP, 0, 1.2, 1.1, True); B_.nota_larga(38 + 12, CP, 1.5, .20, .2)
            elif c == 'Tambor': B_.sube(0, CP, 0, .5); [B_.golpe(t, (0, 1, 3)[j], .55, .85) for j, t in enumerate(IM)]; B_.guerra('a', IM[2] + B, D, 'furia', .9); B_.tema(3, 2.5*CP, .8)
            elif c == 'Cuerno': B_.sube(0, CP, 0, .7); B_.bate('furia', CP, 1.75*CP, .8); p(tuba(26, 1.2), CP, .4); [p(cuerno_(m, .16), 1.9*CP + .17*j, .14, .1, .35) for j, m in enumerate((57, 56, 55, 54))]
            elif c == 'Estandarte': B_.bate('pasos', 0, CP, .6); B_.sube(0, CP, 0, .5); B_.golpe(CP, 0, .7, 1.2, True); B_.guerra('b', CP + B, 2*CP - .02, 'furia', .95); B_.tema(0, CP, .9); p(tuba(33, .3), 2*CP + .05, .3); B_.guerra('a', 2.5*CP, D, 'pasos', .7)
            elif c == 'Mil_voces': [p(zumba(26 + (0, 0, 1, 0)[j % 4], E_), E_*j, .18, .2, .3) for j in range(7)]; B_.bate('poco', 0, CP, .7); B_.nota_larga(39, .5, 1.4, .12, -.3); B_.golpe(CP, 1, .8, 1.0, True); B_.bate('furia', CP, 1.5*CP, .8); [p(zumba(38 + (0, 1, 0, -1)[j % 4], E_), 1.75*CP + E_*j, .13, .2, .3) for j in range(3)]; B_.golpe(4.12, 6, .22, .5); B_.marcha(2.5*CP, D, .7, 7, True)
            elif c == 'Aliento': B_.sube(0, CP, 0, .75); B_.golpe(CP, 0, .4, 1.0); B_.guerra('d', CP + B, 1.75*CP, 'furia', .85); B_.suave_(2*CP, D, 1.1, 4)
            elif c == 'Horda':
                [B_.golpe(t, (0, 1, 3)[j], .3, .6) for j, t in enumerate((.75, 1.25, 1.75))]; B_.bate('pasos', CP, 1.5*CP, .7); p(cuerno_(50, .8, 47, .6), CP + .36, .26, -.2, .4); B_.pie('a', 1.5*CP, 2.5*CP + B, .8); B_.bate('guerra', 1.5*CP, 2*CP, .8); B_.bate('furia', 2*CP, 2.75*CP, 1.0); B_.tema(2, 1.5*CP, .8); [p(chirimia(nota(q), .23, None), 2.5*CP + E_*j, .20, .1, .3) for j, q in enumerate(('D5', 'D#5', 'F5', 'G5'))]
                B_.golpe(3*CP, 0, 1.6, 1.4, True); B_.nota_larga(50, 3*CP, 1.8, .20, .3); B_.nota_larga(57, 3*CP, 1.8, .16, -.3); B_.suave_(4.25*CP, 5.5*CP, 1.0, 4); B_.marcha(5.5*CP, D, .9, 7, True)
            elif c == 'Saludo': B_.sube(0, .75*CP, 0, .6); B_.golpe(.75*CP, 0, .4, .8, True); B_.marcha(CP, 2*CP, .75, 2); B_.guerra('a', 2*CP, 3*CP - B - .01, 'guerra', .8); B_.tema(3, 2*CP, .9); B_.golpe(3*CP - B, 0, .9, 1.1, True)
            else:
                n = 'abcd'[k % 4]; st = VUELTAS[n][0]; h = IM[0]; B_.sube(0, h, st, .75); B_.golpe(h, st, .40, 1.05, k % 2 == 0)
                if c == 'Tres_tajos': [B_.golpe(t, (0, 1, 3)[j], .35, .85) for j, t in enumerate(IM) if j]; B_.guerra(n, IM[-1] + B, D, v=.9)
                elif c in ('Desentierro', 'Cuchilla'): B_.guerra(n, h + B, IM[1] - .01, 'pasos', .75); B_.golpe(IM[1], 0, .4, 1.0, True); B_.guerra(n, IM[1] + B, D, v=.85)
                elif c == 'Ariete': B_.bate('furia', h + B/2, 2.75, .8); B_.golpe(2.75, 0, 1.0, 1.15, True); p(tuba(26, .8), 3.5, .3); B_.marcha(2*CP, D, .75, 4)
                elif c in ('Aplaston', 'Estofado', 'Soldado'): B_.guerra(n, h + B, 2*CP - .01, 'guerra', .9); B_.tema(k % 4, CP, .7); B_.marcha(2*CP, D, .75, k)
                else: B_.guerra(n, h + B, D, 'furia' if k % 3 == 2 else 'guerra', .9); B_.tema(k % 4, CP, .75)
                k += 1
        else:
            if c == 'Idle_loop': B_.golpe(0, 0, .40, .8, True); B_.marcha(0, D, 1.0, 0)
            elif c == 'Te_vio': p(tuba(26, .9), 0, .26); B_.sube(0, CP - .02, 0, .7); B_.golpe(CP, 0, 1.3, 1.05, True); [p(hueso(j), 1.5*CP + B*j, .10, .3, .4) for j in range(4)]; [p(tuba(m, .16), 2.5*CP + .30 + .20*j, .22, 0, .3) for j, m in enumerate((45, 44, 43))]; B_.marcha(3.25*CP, D, .75, 7)
            elif c == 'Pasa_lista': B_.marcha(0, 3.4*CP, .72, 0, True, bate='pasos'); B_.suave_(3.75*CP, 5*CP - .02, 1.05, 4); B_.golpe(5*CP, 0, .3, .5); B_.marcha(5*CP + B, D, .7, 7)
            elif c == 'Sopa': B_.marcha(0, 2.4*CP, .72, 2); B_.suave_(2.5*CP, 3.75*CP, .9, 6); p(tuba(38, .2), 3.75*CP, .26); [p(zumba(38, E_), 4.1*CP + E_*j, .12, .2, .2) for j in range(4)]; B_.marcha(5.25*CP, D, .8, 7)
            elif c == 'Nadie_se_queda_atras': B_.marcha(0, .5*CP - .02, .7, 0, False); [p(tuba(m, .3), 1.0 + .95 + .3*j, .20, 0, .3) for j, m in enumerate((38, 37))]; B_.suave_(3*CP, 4*CP - .02, .95, 6, 'cuerda'); B_.suave_(4*CP, 5.5*CP, 1.25, 4); B_.marcha(5.5*CP, D, .7, 7)
            elif c == 'Fuego_de_Tizon': B_.sube(0, .75*CP, 0, .55); [p(tuba(m, .15), 1.5 + .28 + .18*j, .24, 0, .3) for j, m in enumerate((45, 44, 43))]; B_.sube(1.25*CP, 2*CP, 0, .7); B_.golpe(2*CP, 0, .8, 1.0, True); B_.marcha(2.75*CP, 4*CP, 1.0, 0); B_.suave_(4*CP, 5*CP, 1.0, 7)
            elif c == 'Afila': [p(zumba(38 + (0, 0, 1, 0, 3, 1, 0, 0)[j % 8], E_), E_*j, .20, .3, .12) for j in range(16)]; B_.bate('poco', 0, 2*CP, .8); B_.nota_larga(57, 2.5*CP, 1.2, .12, .2); B_.marcha(3*CP, D, .8, 4)
            elif c == 'Baila_loop': B_.guerra('a', 0, D, 'furia', 1.05); B_.tema(0, 0, 1.0); B_.tema(3, CP, 1.0)
            elif c == 'Camina_loop': B_.marcha(0, D, 1.05, 4, bate='pasos')
            elif c == 'Corre_loop': B_.guerra('b', 0, D, 'furia', .95); B_.tema(2, 0, .95); B_.tema(3, CP, .95)
            elif c == 'Bloqueo': B_.golpe(B, 0, .5, .8); [p(zumba(38, E_), CP*.75 + E_*j, .13, .2, .25) for j in range(3)]; B_.marcha(1.25*CP, D, .8, 5)
            elif c == 'Golpe_fuerte': [p(tuba(m, .22), CP*.9 + .28*j, .22, 0, .3) for j, m in enumerate((38, 37, 36))]; B_.marcha(2*CP, D, .75, 6)
            elif c == 'Aturdido_loop': [p(tuba(45 + x, .18), E_*j, .22, .3*(-1)**j, .3) for j, x in enumerate((0, 1, 0, -1, 0, 1, -1, -2))]
            elif c == 'Duerme_loop': B_.suave_(0, D, .95, 0)
            elif c == 'Victoria': B_.bate('furia', 0, 2*CP, .85); B_.pie('a', 0, 2*CP, .85); B_.tema(0, 0, .9); B_.tema(3, CP, .9); B_.golpe(1.5*CP, 0, 1.0, 1.0, True); B_.suave_(2*CP + B, 3*CP - .02, 1.0, 3); B_.suave_(3*CP, 4.4*CP, 1.1, 4); B_.marcha(5.25*CP, D, .9, 7)
            elif c == 'Muerte': p(tuba(26, 1.0), .5*CP, .30); B_.suave_(1.25*CP, 2*CP - .05, .8, 0, 'cuerda'); B_.golpe(IM[2], 0, 1.0, .75); B_.suave_(3*CP, 4.6*CP, 1.0, 4, lento=1.0); B_.nota_larga(50, 6*CP, 1.6, .12, -.2)
def ecualiza(x, g):
    f = np.fft.rfftfreq(x.shape[1], 1/SR); q = np.interp(np.log10(f + 1), np.log10([1, 90, 170, 500, 1500, 3500, 7000, 12000]), [g[0], g[0], 0, g[1]*.5, g[1], g[2], g[2]*1.2, g[2]]); return np.fft.irfft(np.fft.rfft(x)*10**(q/20), x.shape[1])
def pista(video):
    import carronera_video as V
    T_ = V.tiempos(); G = [dict(e, _i=T_['_pega'].get(e['clip'], [])) for e in V.guiones(T_)[video]]; d = [V.PV.cuadros_de(e)/V.PV.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        def p(x, t, v=.5, lado=0.0, eco=.16):
            if -.05 < t < d[i] - .03 and v > 0: t = max(0.0, t); q = int((d[i] - t + .25)*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + t, v, lado, eco)
        efectos(p, e['clip'], T_)
    musica(M, video, G, t0, d); ir = respuesta_sala(1.3, .45, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*1.5); x = sfx*.95 + mus*du*(.95 if video == 'ataques' else 1.0); n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.02); x = ecualiza(x, (-6.0, 3.5, 6.5) if video == 'ataques' else (-3.0, 1.0, 4.0)); return dominar(nivelar(paso_alto(x, 35)), -17.0, .72)
def junta(video, salida, crf=26):
    import carronera_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.52:level=0:attack=2:release=60', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import carronera_video as V
        Z = Mezcla(15, False); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
