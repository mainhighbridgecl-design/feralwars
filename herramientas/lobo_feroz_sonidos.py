"""Sonidos del Lobo Feroz: uno por animación, sintetizados y puestos en los segundos exactos de cada gesto.

Cinco sellos: la voz de caballero que se le quiebra en gruñido, la puerta («toc, toc, toc»), el cencerrito que le tintinea en la oreja, el soplido
(que cada vez es más grande) y Merienda, que contesta «bee» desde su ventana. En «¡Soplaré!» se le entiende lo que dice (las sílabas salen de K.DICE, las
mismas que mueven la boca) y el tercer soplido ruge.

Uso: python3 herramientas/lobo_feroz_sonidos.py <carpeta de salida> [Clip ...]
     python3 herramientas/lobo_feroz_sonidos.py --juego [nombre ...]      los que usa el juego: juego/audio/efectos/lobo_*.ogg y su volumen
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, coro, platillo_inverso, crash, frec, nota, metal, timpani, marimba
from raton_ladron_sonidos import N_, env, tin, tela, zum, chillido, cruje, oler, beso, Pista, escribir
from erizo_espadachin_sonidos import acero, boing
from buho_hechicero_sonidos import suma, retarda, hoja, tapa, glup, prende, apaga, estallido as bum, acorde_coro, aire_gira, estrellitas, mordisco
from voces import habla
import lobo_feroz_clips as lc, lobo_feroz_pelea as K

TAU = 2*math.pi; TALLA = .86                                        # hocico largo y pecho ancho: voz de sótano

# ------------------------------------------------------------------ la voz
def dice(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.55, aire=.10, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.25, sem=sem, **k)
def ese(seg=.10, v=1.0, sem=1): n = N_(seg); return paso_banda(ruido(n, sem), 3200, 8200)*np.sin(math.pi*np.linspace(0, 1, n)**.7)*.20*v
def silabas(L, v=1.0, sem=20, **k): return suma(*[(t, dice(d, [(0, f), (.3, f*1.16), (1, f*.88)], vs, sem=sem + 3*i, sopla=.30, **k), g) for i, (t, d, f, vs, g) in enumerate(L)])*v
def mm(seg=.5, f=(92, 104, 84), v=1.0, sem=7): return habla(seg, [(0, f[0]), (.45, f[1]), (1, f[2])], [(0, 'm'), (1, 'm')], [(0, 0), (.12, 1), (.8, .8), (1, 0)], ronco=.35, v=2.0*v, sem=sem, talla=TALLA)
def ejem(v=1.0): return suma((0, dice(.13, [(0, 104), (1, 90)], [(0, 'e'), (1, 'e')], ronco=.9, sopla=.8, sem=11), 1), (.20, dice(.26, [(0, 116), (1, 86)], [(0, 'e'), (.4, 'e'), (.6, 'm'), (1, 'm')], ronco=.7, sem=12), 1))*v
def suspira(v=1.0, seg=.62, f=98, sem=9): return dice(seg, [(0, f*1.15), (1, f*.70)], [(0, 'a'), (1, 'u')], [(0, 0), (.12, .9), (.55, .35), (1, 0)], v=v, sem=sem, aire=1.0, ronco=.5)
def grune(seg=.6, v=1.0, f=54, sem=3, hz=26):
    """El gruñido: la garganta que tiembla. Lo de arriba es para que se oiga también en un teléfono."""
    n = N_(seg); t = np.arange(n)/SR; r = np.random.default_rng(sem); g = np.arange(0, seg + .05, .04); q = np.interp(t, g, r.uniform(.55, 1, len(g))); am = (.35 + .65*np.abs(np.sin(math.pi*np.cumsum(hz*(1 + .10*np.interp(t, g, r.standard_normal(len(g)))))/SR))**1.6)*q
    x = habla(seg, [(0, f), (.5, f*1.18), (1, f*.92)], [(0, 'o'), (.5, 'r'), (1, 'o')], [(0, 0), (.12, 1), (.8, .9), (1, 0)], ronco=1.3, aire=.45, v=1.5, sem=sem, talla=.92); return (x*am + paso_banda(ruido(n, sem + 5), 420, 2300)*am*.16*np.sin(math.pi*np.linspace(0, 1, n))**.6)*v
def rugido(seg=1.0, v=1.0, f=112, sem=5, letra='a', cae=.62):
    n = N_(seg); t = np.arange(n)/SR; am = .62 + .38*np.abs(np.sin(math.pi*31*t + 1.5*np.sin(TAU*5*t))); x = habla(seg, [(0, f*.9), (.12, f*1.55), (.55, f*1.42), (1, f*cae)], [(0, 'o'), (.12, letra), (.7, letra), (1, 'o')], ((0, 0), (.04, 1), (.68, .92), (1, 0)), ronco=1.35, aire=.55, v=1.45, sem=sem, talla=.92, vib=.02, vib_hz=17)
    y = habla(seg, [(0, f*.46), (.12, f*.78), (.55, f*.71), (1, f*.32)], [(0, 'o'), (.2, letra), (1, 'o')], ((0, 0), (.04, 1), (.7, .9), (1, 0)), ronco=1.2, aire=.2, v=1.0, sem=sem + 1, talla=.80); return (x*am + y*.75*am + paso_banda(ruido(n, sem + 7), 700, 4200)*am*.17*np.interp(t/seg, [0, .05, .7, 1], [0, 1, .8, 0]))*v
def ja(v=1.0, f=104, seg=.20, sem=4, letra='a'): return dice(seg, [(0, f*1.05), (.25, f*1.45), (1, f*.78)], [(0, letra), (1, letra)], sopla=1.0, v=v, sem=sem, ronco=1.0)
def uf(v=1.0, f=104, sem=6, seg=.28): return dice(seg, [(0, f*1.4), (.2, f*1.5), (1, f*.68)], [(0, 'u'), (.35, 'o'), (1, 'u')], sopla=.7, v=v, sem=sem, ronco=.9)
def aulla(seg=1.8, v=1.0, f=196, sem=8, tope=1.98):
    """El aullido: sube, se queda arriba temblando y se cae con la boca cerrándose. Dos voces apenas separadas, como si contestara el cerro."""
    def una(g, s, va): return habla(seg, [(0, g*.92), (.10, g*1.30), (.24, g*tope), (.70, g*tope*.985), (.86, g*1.55), (1, g*1.02)], [(0, 'u'), (.16, 'o'), (.34, 'a'), (.62, 'o'), (.85, 'u'), (1, 'u')], ((0, 0), (.08, .65), (.25, 1), (.72, .9), (1, 0)), ronco=.22, aire=.16, vib=.012, vib_hz=5.2, v=va, sem=s, talla=.98)
    return ef.mix(una(f, sem, 1.15), una(f*1.004, sem + 3, .55), una(f*.5, sem + 5, .55))*v
def falsete(seg, f, vs, v=1.0, sem=3): return habla(seg, f, vs, ((0, 0), (.08, 1), (.75, .85), (1, 0)), ronco=.06, aire=.30, vib=.02, vib_hz=6.5, v=1.1*v, sem=sem, talla=1.02)                      # la vocecita de abuelita
def ronca(v=1.0, sem=1):
    a = habla(.62, [(0, 58), (.6, 70), (1, 62)], [(0, 'o'), (1, 'a')], [(0, 0), (.3, .8), (.85, 1), (1, 0)], ronco=1.5, aire=.9, v=1.0, sem=sem, talla=.92); n = N_(.46); t = np.arange(n)/SR; b = paso_banda(ruido(n, sem + 2), 500, 2600)*np.minimum(1, t/.05)*np.exp(-t*5)*.42*(.6 + .4*np.abs(np.sin(TAU*36*t))); return suma((0, a, 1), (.70, b, 1))*v
# Merienda
def bee(v=1.0, f=560, seg=.42, sem=2, sube=1.0):
    n = N_(seg); t = np.arange(n)/SR; x = habla(seg, [(0, f*.94), (.2, f*1.10*sube), (1, f*.90*sube)], [(0, 'm'), (.10, 'e'), (1, 'e')], ((0, 0), (.08, 1), (.7, .8), (1, 0)), ronco=.35, aire=.10, vib=.030, vib_hz=11, v=.75, sem=sem, talla=1.78); return x*(.55 + .45*np.sin(TAU*11*t)**2)*v
def pezuna(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(r.uniform(1050, 1350), 620, .020, .7, 5200)*.26, ef.golpe_seco(420, 220, .03, .5, 2400)*.16)*v

# ------------------------------------------------------------------ materiales
def cencerro(v=1.0, sem=1): r = np.random.default_rng(sem); f = r.uniform(2350, 2500); return suma(*[(i*r.uniform(.045, .075), ef.mix(tin(f, 13, .5, sem + i, .45), tin(f*1.51, 18, .24, sem + i + 3, .30)), .8**i) for i in range(3)])*.62*v                       # el cencerrito de la oreja
def puerta(v=1.0, f=300, sem=1): return ef.mix(ef.golpe_seco(f, f*.56, .085, .7, 3000)*.95, ef.golpe_seco(f*3.1, f*2.2, .035, .8, 5600)*.40, ef.metalico(f*1.9, .16, (1, 1.62), 26)*.10, paso_banda(ruido(N_(.06), sem), 300, 1800)*np.exp(-np.arange(N_(.06))/500)*.30)*v                          # nudillos en la madera
def aldaba(v=1.0, sem=1): return ef.mix(tin(1650, 13, .5, sem, .35), ef.golpe_seco(520, 260, .05, .8, 3600)*.35)*v
def hoja_h(v=1.0, f=330, sem=1): return ef.mix(ef.metalico(f, .9, (1, 1.71, 2.63, 3.9, 5.7), 6)*.34, ef.metalico(f*6.1, .28, (1, 1.45, 2.1), 13)*.12, ef.golpe_seco(f*.7, f*.28, .10, 1.3, 4600)*.60)*v                                       # la hoja de sierra: grande, honda, con dientes
def corte(seg, v=1.0, f0=240, f1=2300, sem=1): return ef.mix(zum(seg, f0, f1, 1.35, .95, .56, sem), zum(seg, f0*4, f1*2.2, .40, .5, .60, sem + 3))*v
def paso_n(v=1.0, sem=1, duro=1.0):
    """Pata en la nieve: el golpe sordo y la nieve que cruje."""
    r = np.random.default_rng(sem); n = N_(.13); g = np.repeat(r.uniform(0, 1, n//60 + 1)**2.2, 60)[:n]; return ef.mix(ef.golpe_seco(118, 52, .11, .5, 1200)*.55*duro, paso_banda(ruido(n, sem), 1300, 5200)*g*env(n, .006, .10)*.55, suma((.05, paso_banda(ruido(N_(.07), sem + 9), 1800, 6000)*env(N_(.07), .01, .05)*.16, 1)))*v
def pisoton(v=1.0, sem=1): return ef.mix(ef.golpe_seco(128, 36, .34, 1.0, 1900)*1.05, paso_bajo(ruido(N_(.36), sem), 900)*np.exp(-np.arange(N_(.36))/SR*12)*.55, paso_n(1.1, sem))*v
def capa(seg, v=1.0, sem=1): return tela(seg, sem, (240, 2100))*1.2*v
def nieve(seg=.4, v=1.0, sem=1, f=(700, 4200)): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), *f)*np.minimum(1, u*22)*(1 - u)**1.7*.42*v                       # nieve que salta
def sopla(seg, v=1.0, sem=1, f=(260, 1500), silba=.5, grave=1.0):
    """El soplido: una masa de aire, el ronquido de abajo y un silbido finito que se corre."""
    n = N_(seg); t = np.arange(n)/SR; u = t/seg; e = np.minimum(1, t/.06)*np.minimum(1, (seg - t)/.18); r = np.random.default_rng(sem); g = np.arange(0, seg + .08, .06); q = np.interp(t, g, r.uniform(.72, 1.0, len(g))); si = np.sin(TAU*np.cumsum(np.interp(u, [0, .3, .7, 1], [900, 1500, 1350, 800])*(1 + .025*np.sin(TAU*6*t)))/SR)
    return (paso_banda(ruido(n, sem), f[0], f[1])*.95*q + paso_banda(ruido(n, sem + 2), f[1], f[1]*4.5)*.26*q**2 + paso_bajo(ruido(n, sem + 4), 210)*1.25*grave*q + si*paso_bajo(np.abs(ruido(n, sem + 6)), 30)*.10*silba)*e*v
def traga(seg, v=1.0, sem=1, f=(300, 2400)): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), f[0], f[0]*3)*(1 - u)**.5*u**.7, paso_banda(ruido(n, sem + 1), f[1]*.6, f[1]*2)*u**1.6)*np.minimum(1, (1 - u)*14)*.85*v                       # se traga el aire
def hachazo(v=1.0, sem=1): return ef.mix(ef.golpe_seco(230, 78, .16, 1.2, 3600)*1.0, ef.golpe_seco(1250, 520, .05, 1.4, 7600)*.55, hoja_h(.30, 380, sem), paso_banda(ruido(N_(.09), sem), 900, 5200)*np.exp(-np.arange(N_(.09))/700)*.50)*v                       # hoja contra tronco
def astillas(v=1.0, sem=1, k=8): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, .20), ef.golpe_seco(r.uniform(900, 2300), r.uniform(500, 900), .022, 1.2, 7000)*.26, r.uniform(.4, 1)) for _ in range(k)])*v
def piedra(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(r.uniform(165, 205), 66, .13, .9, 2200)*.85, ef.golpe_seco(r.uniform(1300, 1750), 760, .030, 1.1, 6500)*.50, ef.golpe_seco(r.uniform(520, 640), 300, .060, .9, 3600)*.55, nieve(.16, .55, sem))*v
def chocan(k=3, v=1.0, sem=1, seg=.22): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), ef.golpe_seco(r.uniform(560, 900), r.uniform(330, 460), .030, .8, 3600)*.40, r.uniform(.5, 1)) for _ in range(k)])*v                     # las piedras adentro de la panza
def clac(v=1.0, f=560, sem=1): return ef.mix(ef.golpe_seco(f, f*.33, .10, 1.6, 7000)*.85, ef.metalico(f*2.6, .30, (1, 1.8, 2.7), 13)*.14, paso_alto(ruido(N_(.014), sem), 2500)*np.exp(-np.arange(N_(.014))/100)*.9)*v
def ladrillos(k=8, seg=.5, v=1.0, sem=1): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg)*(i/k)**.6, ef.mix(ef.golpe_seco(r.uniform(420, 700), r.uniform(190, 300), .055, 1.0, 4200)*.50, ef.golpe_seco(r.uniform(1500, 2300), 900, .022, 1.2, 7000)*.20), r.uniform(.45, 1)) for i in range(k)])*v
def palos(k=7, seg=.45, v=1.0, sem=1): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), marimba(r.uniform(330, 760), .22)*.42, r.uniform(.4, 1)) for i in range(k)])*v
def pajas(seg=.5, v=1.0, sem=1): n = N_(seg); u = np.linspace(0, 1, n); r = np.random.default_rng(sem); g = np.repeat(r.uniform(0, 1, n//90 + 1)**1.6, 90)[:n]; return paso_banda(ruido(n, sem), 2600, 9000)*g*np.minimum(1, u*16)*(1 - u)**1.3*.42*v
def oinc(v=1.0, sem=1): r = np.random.default_rng(sem); f = r.uniform(420, 520); return suma(*[(i*.085, habla(.075, [(0, f*(1 + .1*i)), (.4, f*(1.45 + .1*i)), (1, f*1.05)], [(0, 'i'), (1, 'i')], ((0, 0), (.1, 1), (.6, .8), (1, 0)), ronco=.8, aire=.35, v=.6, sem=sem + i, talla=1.75), .7 + .1*i) for i in range(3)])*v                       # la risita de los chanchos
def cuerno(notas=('D2', 'A2', 'D3'), seg=1.2, v=1.0): return ef.mix(*[metal(frec(nota(m)), seg, .8) for m in notas])*.34*v
def tambor(v=1.0, f=55): return timpani(f, .9)*.95*v
def cajita(ns, cada, v=1.0): return suma(*[(i*cada, campanita(frec(nota(n)), 1.3)*.22, 1) for i, n in enumerate(ns) if n])*v                        # la cajita de música del cuento
CUENTO = ('D5', 'A5', 'F5', 'D5', 'E5', 'G5', 'C#5', None, 'D5')                                                                                         # tonada propia: la misma que abre la música de la película
SALA = lambda x, m=.22, s=.9: ef.sala(x, s, m, .5)

# ------------------------------------------------------------------ cada animación (los segundos salen de los mismos números que la mueven)
def s_idle(P): P.pon(.45, capa(.30, .18, 4)).pon(.92, mm(.40, (90, 104, 84), .11, 5)).pon(1.36, cencerro(.16, 2)).pon(2.42, bee(.07, 560, .26, 3)).pon(2.72, glup(.30, 4, 2)).pon(2.86, mm(.46, (96, 122, 92), .18, 6)).pon(4.24, oler(.45, 2)).pon(4.44, oler(.45, 3)).pon(4.66, oler(.40, 4)).pon(5.05, cencerro(.12, 5)).pon(5.60, suspira(.12, .6))
def s_guardia(P): P.pon(.05, grune(.95, .26, 52, 3)).pon(.55, capa(.26, .18, 3)).pon(1.20, grune(.80, .22, 56, 6)).pon(1.52, cencerro(.12, 4))
def s_caminar(P): [P.pon(.68*i + .01, paso_n(.72, 3 + i)).pon(.68*i + .14, capa(.24, .16, i + 2)).pon((.68*i + .34) % 1.36, cencerro(.15, 6 + i)) for i in range(2)]; P.pon(.04, ef.mix(ef.golpe_seco(300, 150, .05, .8, 3000)*.22, nieve(.10, .20, 4)))
def s_correr(P): [P.pon(t, paso_n(.9 - .12*(i % 2), 6 + i, 1.2)) for i, t in enumerate((.005, .070, .335, .405))]; P.pon(.02, suspira(.30, .20, 118, 4)).pon(.31, suspira(.22, .18, 104, 5)).pon(.10, capa(.24, .55, 6)).pon(.24, cencerro(.22, 7)).pon(.45, tin(3100, 22, .16, 3, .2)).pon(.46, bee(.07, 640, .13, 6, 1.1))
def s_avanzar(P): [P.pon(.58*i + .01, paso_n(.62, 4 + i, 1.2)).pon((.58*i + .22) % 1.16, nieve(.26, .14, 7 + i, (500, 2600))) for i in range(2)]; P.pon(.02, grune(1.05, .26, 52, 8))
def s_toc(P):
    G = lc.G_TOC; P.pon(.12, hoja_h(.05, 420, 3)).pon(.30, capa(.30, .20, 3)).pon(.60, ef.golpe_seco(300, 160, .05, .6, 2600)*.18); [P.pon(g, ef.mix(puerta(.92, 296 - 8*i, 3 + i), aldaba(.16, 4 + i))) for i, g in enumerate(G)]; P.pon(1.07, bee(.07, 620, .16, 4, 1.2)).pon(1.85, capa(.24, .16, 5)).pon(2.12, oler(.25, 5)).pon(2.34, mm(.22, (112, 128, 140), .14, 6))
    P.pon(2.76, falsete(.56, [(0, 232), (.25, 300), (.55, 276), (1, 352)], [(0, 'o'), (.2, 'i'), (.40, 'i'), (.5, 'o'), (1, 'o')], .52, 4)); [P.pon(t, oler(.0)) for t in ()]; P.pon(3.44, traga(.46, .50, 4)).pon(4.03, sopla(.36, .60, 5, (420, 1900), .9, .5)).pon(4.10, aire_gira(.72, .50, 3, 5)).pon(4.14, aldaba(.42, 7)).pon(4.32, aldaba(.28, 8)).pon(4.55, mm(.28, (104, 132, 124), .22, 7)).pon(5.06, suspira(.26, .46, 100, 8)).pon(5.52, hoja_h(.05, 420, 4))
def s_despues(P):
    P.pon(.30, glup(.42, 3, 3)).pon(.62, mm(.52, (92, 118, 100), .26, 4)).pon(1.60, bee(.30, 560, .34, 3)).pon(1.92, capa(.20, .14, 4)).pon(2.62, glup(.5, 5, 3)).pon(3.00, grune(.50, .22, 58, 5)).pon(3.34, dice(.62, [(0, 78), (1, 118)], [(0, 'o'), (1, 'a')], [(0, 0), (.5, .7), (.95, 1), (1, 0)], v=.34, aire=.9, sem=6)).pon(3.72, bee(.26, 640, .22, 5, 1.15))
    P.pon(3.84, beso(2150, .10, .55)).pon(3.86, suma(*[(i*.06, campanita(frec(nota(n)), .8)*.18, 1) for i, n in enumerate(('A5', 'D6', 'F#6'))]), .8).pon(4.12, uf(.26, 150, 7, .16)).pon(4.70, capa(.22, .20, 5)).pon(5.20, capa(.26, .20, 6)).pon(5.44, cencerro(.18, 6)).pon(5.90, suspira(.60, .72, 96, 8)).pon(6.62, bee(.34, 600, .36, 7)).pon(7.36, ef.golpe_seco(520, 300, .04, .6, 3000)*.24).pon(7.60, ef.golpe_seco(520, 300, .04, .6, 3000)*.24).pon(7.72, mm(.34, (96, 112, 86), .22, 9)).pon(8.05, bee(.16, 540, .30, 8))
def s_cuento(P):
    P.pon(.42, capa(.24, .18, 3)).pon(.86, tin(3900, 22, .24, 3, .2)).pon(1.02, tapa(.30, 260, 4)).pon(1.20, hoja(.40, 4)).pon(1.36, cajita(CUENTO[:7], .27, .50))
    for i, (t, d, f) in enumerate(((1.42, .13, 98), (1.60, .11, 104), (1.76, .18, 92), (2.02, .12, 100), (2.18, .11, 108), (2.33, .17, 94))): P.pon(t, dice(d, [(0, f), (.4, f*1.12), (1, f*.9)], [(0, 'aeoiua'[i]), (.6, 'oaeuio'[i]), (1, 'm')], v=.20, sem=30 + i))
    P.pon(2.54, suma(*[(i*.13, ja(.9 - .1*i, 108 - 4*i, .11, 4 + i, 'e'), 1) for i in range(4)]), .34).pon(3.16, hoja(.55, 6)).pon(3.55, cajita(('D5', 'F5', 'E5'), .22, .42)).pon(4.12, mm(.36, (100, 148, 172), .36, 6)).pon(4.60, grune(.52, .52, 56, 7)).pon(5.07, ef.mix(cruje(.16, 1500, 3800, .9, 4), paso_banda(ruido(N_(.18), 5), 1800, 8000)*env(N_(.18), .01, .15)*.42)).pon(5.38, hoja(.42, 7, .20)).pon(5.52, hoja(.34, 8, .16)).pon(5.90, clac(.34, 640, 3))
    [P.pon(6.05 + .24*i, ef.mix(mordisco(.26, 4 + i), hoja(.20, 9 + i, .12))) for i in range(3)]; P.pon(6.80, glup(.62, 6, 3)).pon(7.00, mm(.30, (100, 126, 104), .30, 8)).pon(7.02, tin(5200, 14, .35, 3, .4)).pon(7.20, tapa(.34, 240, 6)).pon(7.62, cencerro(.12, 5))
def s_siesta(P):
    P.pon(.42, capa(.26, .22, 3)).pon(.95, capa(.18, .22, 4)).pon(1.12, dice(.62, [(0, 92), (.3, 134), (1, 78)], [(0, 'a'), (.6, 'a'), (1, 'm')], [(0, 0), (.25, 1), (.7, .8), (1, 0)], v=.42, sem=5, aire=.5)).pon(1.86, hoja_h(.05, 420, 4))
    for i in range(3): t = 2.35 + 1.2*i; P.pon(t, ronca(.44 + .08*i, 4 + i)).pon(t + .60, sopla(.50, .24 + .05*i, 6 + i, (420, 1700), .9, .4)).pon(t + .66, chillido([(0, 760), (.5, 980), (1, 700)], .42, aire=.4, sem=8 + i), .07).pon(t + .62, aire_gira(.62, .12, 2, 6 + i))
    P.pon(3.60, ef.mix(ef.golpe_seco(900, 480, .04, .9, 5000)*.30, retarda(ef.golpe_seco(860, 460, .04, .9, 5000)*.26, .05))).pon(5.90, zum(.20, 300, 700, .4)).pon(6.02, nieve(.24, .5, 5)).pon(6.10, ef.mix(ef.golpe_seco(240, 90, .10, .9, 2600)*.5, cencerro(.6, 6))).pon(6.22, uf(.80, 170, 7, .26)).pon(6.24, tin(1900, 9, .4, 4, .5)).pon(6.72, capa(.18, .22, 6)).pon(7.00, capa(.18, .22, 7)).pon(7.34, ejem(.46)).pon(7.62, capa(.22, .20, 8))
def s_harina(P):
    P.pon(.40, capa(.20, .16, 3)).pon(.72, nieve(.22, .30, 4, (900, 5200))).pon(1.04, nieve(.18, .26, 5, (900, 5200))); [P.pon(t, ef.mix(ef.golpe_seco(520, 260, .05, .8, 3800)*.55, nieve(.24, .34, 6 + i, (1500, 7000)))) for i, t in enumerate((1.42, 1.67))]; P.pon(2.16, falsete(.46, [(0, 170), (.4, 250), (1, 214)], [(0, 'm'), (.3, 'u'), (1, 'u')], .30, 5))
    for i, (t, s, f) in enumerate(((2.95, .20, 130), (3.24, .22, 150), (3.44, .30, 172))): P.pon(t, dice(s, [(0, f), (1, f*1.35)], [(0, 'a'), (1, 'a')], [(0, 0), (.4, .9), (1, .5)], v=.34 + .08*i, aire=1.6, sem=9 + i))
    P.pon(3.755, ef.mix(rugido(.34, .72, 150, 6, 'a', .5), ese(.16, 2.2, 5), sopla(.42, .95, 7, (500, 2600), .6, .8), bum(.42, 110, 4)[:N_(.7)])).pon(3.77, aire_gira(1.25, .55, 5, 6)).pon(3.80, ef.mix(ef.golpe_seco(900, 480, .04, .9, 5000)*.34)).pon(4.34, mm(.24, (98, 108, 90), .26, 8)).pon(4.40, oler(.8, 6)).pon(4.66, bee(.16, 600, .24, 7))
def s_rascar(P):
    P.pon(.30, corte(.24, .22, 300, 900, 4)).pon(.88, tela(.10, 5, (900, 4200)), .5)
    for i in range(12): P.pon(1.02 + .161*i, tela(.11, 20 + i, (1300, 5200)), .52 if i % 2 else .40)
    for i in range(10): P.pon(1.42 + .161*i, paso_n(.42, 9 + i, .7))
    P.pon(1.30, dice(1.45, [(0, 96), (.25, 138), (.6, 128), (1, 112)], [(0, 'a'), (.5, 'a'), (1, 'o')], [(0, 0), (.15, .8), (.85, .9), (1, 0)], v=.30, sem=6, vib=.03, vib_hz=6.2, aire=.4)).pon(3.05, uf(.30, 150, 7, .16)).pon(3.72, corte(.20, .20, 300, 800, 5)).pon(4.16, ejem(.62)).pon(4.68, grune(.24, .30, 58, 8))
def s_olfatear(P): [P.pon(t, oler(.95 - .1*(i % 2), 3 + i)) for i, t in enumerate((.46, .68, .90, 1.12, 1.34, 1.58))]; P.pon(1.95, capa(.28, .24, 3)).pon(2.10, paso_n(.4, 5)); [P.pon(t, ef.mix(oler(1.1, 12 + i), nieve(.08, .16, 9 + i))) for i, t in enumerate((2.24, 2.40, 2.56, 2.74, 2.90, 3.06))]; P.pon(3.24, mm(.22, (110, 176, 190), .46, 7)).pon(3.26, tin(1900, 9, .35, 4, .5)).pon(3.70, bee(.16, 600, .22, 6)).pon(4.02, ese(.46, .85, 5)).pon(4.86, hoja_h(.05, 420, 6))
def s_palillo(P):
    P.pon(.40, corte(.24, .24, 280, 800, 3)); [P.pon(t, chillido([(0, 1250 + 80*i), (.5, 1700 + 90*i), (1, 1300)], .10, aire=.35, sem=5 + i), .16).pon(t + .02, ef.golpe_seco(1500, 900, .02, .8, 6000)*.16) for i, t in enumerate((.85, 1.15, 1.45, 1.75))]; P.pon(1.05, mm(.40, (92, 100, 88), .20, 4)).pon(2.05, cruje(.10, 500, 900, .8, 5)).pon(2.13, ef.mix(boing(.30), clac(.36, 700, 4))).pon(2.20, uf(.34, 124, 6, .22)).pon(2.74, ef.mix(ladrillos(2, .02, 1.0, 4), nieve(.16, .4, 5))).pon(2.96, ladrillos(1, .01, .5, 6)).pon(3.02, mm(.40, (104, 132, 118), .26, 7)).pon(3.78, tin(5200, 12, .5, 3, .5)).pon(3.84, mm(.34, (96, 116, 104), .24, 9))

def s_alerta(P): g = K.G_ALE; P.pon(.08, mm(.18, (100, 168, 176), .50, 3)).pon(.10, cencerro(.55, 4)).pon(.46, ef.golpe_seco(900, 480, .04, .9, 5000)*.26).pon(.52, tin(5000, 13, .35, 4, .4)).pon(.54, grune(.50, .60, 54, 4)).pon(.72, corte(.26, .80, 240, 1500, 5)).pon(.98, corte(.24, .75, 260, 1300, 6)).pon(g, ef.mix(pisoton(1.0, 5), nieve(.36, .7, 6))).pon(g + .01, rugido(.62, .95, 104, 7)).pon(g + .02, hoja_h(.18, 330, 6))
def s_descansar(P): P.pon(.28, capa(.26, .24, 3)).pon(.60, suspira(.75, .60, 100, 4)).pon(.94, ef.mix(ef.golpe_seco(260, 110, .08, .8, 2600)*.45, hoja_h(.13, 360, 4), nieve(.14, .4, 5))).pon(1.10, tela(.12, 6), .5).pon(1.24, tela(.10, 7), .5).pon(1.38, tela(.12, 8), .5).pon(1.42, mm(.28, (96, 118, 104), .30, 6)).pon(1.52, cencerro(.18, 7))
def s_hachazo(P):
    g = K.G_HAC; P.pon(.06, corte(.24, .35, 260, 700, 3)).pon(.30, traga(.24, .45, 4)).pon(g - .16, corte(.22, 1.35, 230, 2500, 5)).pon(g - .07, ja(1.0, 112, .26, 6)).pon(g, ef.mix(bum(.72, 86, 4)[:N_(.9)], hoja_h(.80, 300, 5), ef.golpe_seco(330, 90, .14, 1.4, 5200)*.70)).pon(g + .02, nieve(.50, 1.0, 6)).pon(.88, mm(.20, (84, 104, 118), .50, 7)).pon(.90, cruje(.12, 260, 420, .7, 5)).pon(1.02, cruje(.12, 320, 560, .7, 6)).pon(1.13, ef.mix(ef.golpe_seco(420, 160, .06, 1.2, 4600)*.55, hoja_h(.30, 420, 7), nieve(.30, .6, 7))).pon(1.16, uf(.42, 110, 8, .24)).pon(1.44, corte(.18, .30, 260, 600, 8))
def s_barrido(P): g = K.G_BAR; P.pon(.05, capa(.24, .5, 3)).pon(.22, nieve(.26, .28, 4, (500, 2600))).pon(g - .20, corte(.40, 1.55, 200, 2600, 5)).pon(g - .06, ja(1.05, 106, .28, 6)).pon(g, ef.mix(ef.golpe_seco(250, 70, .18, 1.2, 3800)*.95, hoja_h(.55, 340, 6))).pon(g + .04, nieve(.46, .85, 5)).pon(1.02, corte(.26, .42, 260, 800, 7)).pon(1.36, grune(.18, .30, 56, 8))
def s_zarpazos(P):
    a, b, c = K.G_ZAR; r = lambda v, s: ef.mix(corte(.16, .95, 700, 5200, s), *[retarda(paso_banda(ruido(N_(.07), s + i), 2200, 8200)*env(N_(.07), .004, .06)*.34, .05 + .018*i) for i in range(3)])*v; P.pon(.06, capa(.18, .45, 3)).pon(a - .09, r(1.0, 4)).pon(a - .05, ja(.80, 116, .18, 5)).pon(a, ef.golpe_seco(420, 130, .10, 1.4, 5200)*.66).pon(b - .09, r(1.05, 6)).pon(b - .05, ja(.85, 124, .18, 7)).pon(b, ef.golpe_seco(450, 140, .10, 1.4, 5200)*.70).pon(c - .10, zum(.14, 220, 900, .8)).pon(c - .06, ja(1.0, 100, .24, 8, 'o')).pon(c, ef.mix(puerta(1.5, 210, 4), aldaba(.65, 5), bum(.42, 100, 6)[:N_(.7)], astillas(.8, 5))).pon(1.30, capa(.18, .3, 6))
def s_comerte(P):
    g = K.G_COM; P.pon(.30, ef.mix(boing(.46), cruje(.14, 300, 620, .4, 3))).pon(.38, mm(.34, (96, 128, 112), .34, 4)).pon(.80, ef.mix(retarda(boing(.42), .01), cruje(.12, 420, 820, .4, 4))).pon(.92, mm(.26, (100, 136, 150), .32, 5)).pon(1.20, traga(.62, .75, 5)).pon(1.24, grune(.62, .75, 50, 6)).pon(1.52, platillo_inverso(.34, .5)*.55).pon(g - .10, rugido(.26, 1.0, 124, 7)).pon(g, ef.mix(clac(1.3, 420, 4), clac(.7, 250, 5), bum(.85, 78, 5)[:N_(1.0)], hoja_h(.35, 520, 4))).pon(g + .03, nieve(.36, .5, 6)); [P.pon(t, mordisco(.55, 5 + i)) for i, t in enumerate((2.26, 2.46, 2.66))]; P.pon(2.78, glup(.7, 7, 3)).pon(2.88, mm(.20, (100, 122, 104), .30, 8))
def escarcha(seg, v=1.0, sem=1, k=22): r = np.random.default_rng(sem); return suma(*[(seg*(i/k)**.62*r.uniform(.94, 1.06), ef.mix(tin(r.uniform(3300, 7600), r.uniform(20, 46), .16, sem + i, .30)*.50, ef.golpe_seco(r.uniform(2600, 5200), 1500, .010, .9, 9000)*.16), r.uniform(.35, 1)*(.4 + .6*i/k)) for i in range(k)])*v                       # el filo que se va congelando
def brota(i, v=1.0, sem=1): r = np.random.default_rng(sem); f = 430*2**(i/9); return ef.mix(ef.golpe_seco(f, f*.40, .055, 1.2, 6000)*.62, paso_banda(ruido(N_(.12), sem), 1500, 8800)*env(N_(.12), .002, .10)*.42, tin(r.uniform(2300, 3100)*2**(i/16), 15, .30, sem, .35)*.42, ef.golpe_seco(120, 48, .09, .8, 900)*(.35 + .05*i))*v                       # un colmillo que sale del suelo
def quiebra(seg=.9, v=1.0, sem=1, k=34): r = np.random.default_rng(sem); return ef.mix(paso_alto(ruido(N_(.20), sem), 2400)*env(N_(.20), .001, .18)*.55, paso_banda(ruido(N_(.32), sem + 1), 600, 3200)*env(N_(.32), .002, .28)*.45, suma(*[(seg*r.uniform(0, 1)**1.7, ef.mix(tin(r.uniform(2100, 6800), r.uniform(14, 34), .26, sem + i, .45)*.50, ef.golpe_seco(r.uniform(1300, 3400), 800, .014, .9, 8000)*.22), r.uniform(.3, 1)) for i in range(k)]))*v          # todo el hielo a la vez, y los pedazos que caen
def s_colmillos(P):
    g, C, q = K.G_COL, K.CORRE_H, K.SACA; P.pon(.06, capa(.22, .4, 3)).pon(.28, traga(.17, .55, 4)).pon(.46, sopla(.48, .78, 5, (420, 2600), .5, .35)).pon(.46, dice(.44, [(0, 92), (1, 80)], [(0, 'a'), (1, 'a')], ((0, 0), (.2, 1), (.7, .8), (1, 0)), aire=2.6, ronco=.9, v=.34, sem=5)).pon(.52, escarcha(.46, 1.15, 6)).pon(.95, ef.mix(tin(2100, 7, .9, 5, .5)*.75, hoja_h(.16, 520, 5))).pon(1.02, corte(.26, .55, 220, 800, 6)).pon(1.20, traga(.18, .45, 7)).pon(g - .17, ef.mix(corte(.18, 1.6, 300, 2700, 7), ja(1.0, 112, .26, 6)))
    P.pon(g, ef.mix(hachazo(1.05, 6), bum(1.0, 66, 7), ef.golpe_seco(1900, 700, .05, 1.4, 9000)*.5)).pon(g + .02, nieve(.4, .8, 8)); [P.pon(t, brota(i, .80 + .05*i, 11 + i)) for i, t in enumerate(C)]; P.pon(g + .05, zum(.42, 180, 950, .9, .9, .6, 9)).pon(g + .12, rugido(.52, .85, 112, 9)).pon(C[-1] + .06, ef.mix(clac(1.15, 760, 6), clac(.8, 330, 7), bum(.55, 90, 8)[:N_(.8)], escarcha(.26, .9, 9, 12)))
    P.pon(2.14, cruje(.22, 520, 900, .30, 5)).pon(2.30, escarcha(.34, .32, 12, 8)).pon(2.40, mm(.24, (98, 128, 116), .34, 7)).pon(q - .10, hoja_h(.40, 420, 8)).pon(q - .06, corte(.20, .7, 400, 2200, 9)).pon(q + .04, ef.mix(quiebra(.85, 1.55, 10), bum(1.0, 84, 11), ef.golpe_seco(900, 260, .07, 1.3, 7000)*.6)).pon(q + .05, nieve(.7, .9, 12)).pon(3.02, mm(.20, (112, 100, 92), .36, 8)).pon(3.34, corte(.20, .30, 260, 700, 9))
def s_piedras(P):
    P.pon(.30, ef.mix(ef.golpe_seco(150, 70, .09, .6, 1600)*.5, chocan(3, .9, 3))).pon(.42, chocan(5, 1.0, 4)).pon(.54, chocan(4, .9, 5)).pon(.66, chocan(5, 1.0, 6)).pon(.62, ef.burbujas(.36, 7, 120, 420, 4)*.55).pon(.80, traga(.24, .45, 5)).pon(.78, mm(.24, (88, 110, 134), .40, 6))
    for i, g in enumerate(K.G_PIE): P.pon(g - .015, ef.mix(ef.golpe_seco(300 + 30*i, 120, .10, .8, 2600)*.65, dice(.15, [(0, 132 + 8*i), (1, 92)], [(0, 'o'), (1, 'u')], v=.70, sopla=1.2, sem=5 + i, ronco=1.0))).pon(g + .04, chillido([(0, 1300), (1, 620)], K.V_PIE - .10, aire=.5, sem=i), .07).pon(g + K.V_PIE, ef.mix(piedra(1.05 + .12*(i == 3), 5 + i), bum(.18, 120, i)[:N_(.4)])).pon(g + K.V_PIE + .17, piedra(.30, 11 + i))
    P.pon(2.17, dice(.34, [(0, 92), (.4, 116), (1, 74)], [(0, 'o'), (.6, 'a'), (1, 'o')], v=.62, ronco=1.4, sem=9)).pon(2.42, ef.golpe_seco(420, 240, .04, .5, 2600)*.25).pon(2.52, falsete(.42, [(0, 190), (.3, 176), (.7, 236), (1, 196)], [(0, 'e'), (.35, 'o'), (.5, 'i'), (1, 'o')], .34, 6))
def s_oveja(P):
    b, s, g = K.BALA, K.SALTA, K.G_OVE; P.pon(.16, ef.mix(ef.golpe_seco(260, 110, .08, .8, 2600)*.40, nieve(.12, .3, 4))).pon(K.VISTE - .04, ef.mix(zum(.20, 500, 1700, .6), paso_banda(ruido(N_(.30), 4), 500, 3000)*env(N_(.30), .01, .26)*.40)).pon(.56, ef.mix(paso_n(.7, 5), retarda(paso_n(.6, 6), .06)))
    n = N_(.46); t = np.arange(n)/SR; x = habla(.46, [(0, 168), (.25, 206), (1, 160)], [(0, 'm'), (.12, 'e'), (1, 'e')], ((0, 0), (.08, 1), (.7, .8), (1, 0)), ronco=.75, aire=.12, vib=.05, vib_hz=8, v=1.35, sem=6, talla=1.02); P.pon(b, x*(.5 + .5*np.sin(TAU*8*t)**2)).pon(1.36, bee(.22, 480, .30, 7, .9)); [P.pon(t_, paso_n(.40, 7 + i, .8)) for i, t_ in enumerate((1.24, 1.42, 1.60, 1.74))]; P.pon(1.30, cencerro(.18, 5)).pon(1.76, grune(.40, .60, 54, 7)).pon(1.84, tin(5000, 12, .3, 5, .4)).pon(1.86, nieve(.22, .22, 8))
    P.pon(s - .02, ef.mix(pisoton(.8, 6), nieve(.30, .5, 7))).pon(s, rugido(.46, .95, 116, 8)).pon(K.SUELTA_, ef.mix(capa(.26, .7, 7), paso_banda(ruido(N_(.22), 6), 500, 3000)*env(N_(.22), .01, .18)*.40)).pon(g - .16, zum(.20, 900, 300, 1.0)).pon(g, ef.mix(bum(1.0, 80, 6), ef.golpe_seco(300, 80, .20, 1.3, 4200)*.8, clac(1.0, 520, 6), nieve(.30, .9, 7))).pon(g + .02, nieve(.60, 1.1, 8)).pon(2.80, zum(.22, 300, 800, .4)).pon(3.13, paso_n(1.1, 9, 1.3)).pon(3.70, corte(.22, .30, 260, 700, 9))
def s_aullido(P):
    g = K.G_AUL; P.pon(.30, ef.mix(ef.golpe_seco(260, 110, .09, .8, 2600)*.55, nieve(.16, .4, 4))).pon(.40, traga(.52, .55, 5, (260, 1800))).pon(g - .10, capa(.22, .35, 5)).pon(g, aulla(1.86, 1.10, 190, 6)).pon(g + .05, acorde_coro(('D4', 'A4', 'D5'), 2.1, .42)).pon(g - .04, ef.mix(*[campanita(frec(nota(n)), 2.2)*.16 for n in ('D6', 'A6')])).pon(1.20, bee(.16, 740, 1.0, 6, 1.12))
    for i, t in enumerate(K.CORRE): P.pon(t + .10, aulla(.72, .20 + .02*(i % 2), 250 + 26*i, 20 + i, 1.7)); [P.pon(t + .30 + .145*j, paso_n(.42 + .05*(i % 3), 7*i + j, 1.0)) for j in range(6)]; P.pon(t + .52, sopla(.42, .40, 9 + i, (500, 2300), .3, .6)); P.pon(t + .74, ef.mix(clac(.42, 520 + 40*i, 5 + i), ja(.35, 120 + 9*i, .16, 9 + i)))
    P.pon(3.10, cencerro(.30, 6)).pon(3.44, corte(.22, .34, 260, 700, 7)).pon(3.52, grune(.40, .55, 54, 9))
def s_furia(P):
    g = K.G_FUR; P.pon(.08, grune(.56, .80, 48, 4)).pon(.30, traga(.30, .4, 4)).pon(.56, ef.mix(tela(.20, 5, (900, 6000))*1.6, paso_banda(ruido(N_(.12), 5), 1400, 6500)*env(N_(.12), .004, .10)*.35)).pon(.60, cencerro(.8, 5)).pon(g, ef.mix(bum(1.0, 80, 5), prende(1.0, 6), cuerno(('D2', 'G#2', 'D3'), 1.0, .5))).pon(g, rugido(1.22, 1.35, 116, 8)).pon(g + .02, sopla(1.25, .55, 7, (300, 1700), .4, 1.0)).pon(1.30, pisoton(.6, 6)).pon(2.06, grune(.42, .60, 52, 9)).pon(2.34, capa(.24, .4, 7)).pon(2.36, apaga(.32, 5)).pon(2.44, cencerro(.25, 8))
SILABA = {'o': [(0, 'o'), (1, 'o')], 'la': [(0, 'l'), (.22, 'a'), (1, 'a')], 're': [(0, 'r'), (.18, 'e'), (1, 'e')], 'i': [(0, 'i'), (1, 'i')], 'bo': [(0, 'u'), (.22, 'o'), (1, 'o')], 'lar': [(0, 'l'), (.18, 'a'), (.74, 'a'), (1, 'r')], 'te': [(0, 'e'), (1, 'e')], 'a': [(0, 'a'), (1, 'a')]}
TONO = (((104, 1.0), (112, 1.05), (140, 1.3)), ((112, .9), (114, 1.0), (124, 1.05), (156, 1.3)), ((118, .9), (128, 1.05), (152, 1.2), (130, .95), (140, 1.05), (188, 1.35)))
def s_soplare(P):
    (a0, a1), (b0, b1), (c0, c1) = K.SOPLOS; g = K.G_SOP; F, B = K.FFF, K.LOBITO; P.pon(.24, ef.mix(ef.golpe_seco(260, 110, .09, .8, 2600)*.45, nieve(.12, .3, 4)))
    for j, ((t0, L), T) in enumerate(zip(K.DICE, TONO)):                       # la frase, sílaba por sílaba
        t = t0
        for i, ((n, d, _), (f, v)) in enumerate(zip(L, T)):
            if n == 'o': P.pon(t - .06, ese(.09, 1.1, 50 + j))
            if n in ('la', 'te'): P.pon(t - .012, ef.golpe_seco(1500, 700, .012, .8, 6000)*.22)                    # la p y la t
            P.pon(t, dice(d, [(0, f*1.02), (.3, f*1.16), (1, f*.88)], SILABA[n], sem=50 + 10*j + i, sopla=.30, ronco=.85)*v*(.78, .88, 1.05)[j]); t += d
    P.pon(.84, traga(.30, .75, 5)); [P.pon(t, ef.mix(ef.golpe_seco(210 + 30*i, 90, .07, .8, 2200)*.30, tin(640 + 90*i, 12, .3, 4 + i, .3)*.16)) for i, t in enumerate((.50, 1.98, 3.72))]                     # el suelo avisa
    P.pon(a0, sopla(a1 - a0 + .08, 1.75, 5, (300, 1600), .8, .7)).pon(a0, bum(.24, 118, 4)[:N_(.5)]).pon(a0 + .10, nieve(.42, .70, 6)); P.pon(2.32, traga(.50, .95, 6)).pon(b0, sopla(b1 - b0 + .10, 1.80, 6, (260, 1700), .9, 1.0)).pon(b0, bum(.48, 96, 5)[:N_(.7)]).pon(b0 + .10, nieve(.60, .7, 7))
    P.pon(4.28, traga(1.00, 1.55, 7, (220, 2600))).pon(4.33, platillo_inverso(.95, .7)*.75); n = N_(1.0); t = np.arange(n)/SR; P.pon(4.30, paso_bajo(ruido(n, 9), 180)*np.linspace(.05, 1, n)**2*1.0).pon(5.04, ef.golpe_seco(900, 480, .04, .9, 5000)*.34)
    P.pon(c0, sopla(c1 - c0 + .25, 1.45, 8, (220, 1900), 1.0, 1.4)).pon(c0 + .02, rugido(.95, 1.35, 96, 9, 'o')).pon(c0 + .02, cuerno(('D2', 'A2', 'D3', 'F3'), 1.3, .62)).pon(c0, bum(.8, 72, 6)[:N_(1.2)]).pon(c0 + .30, nieve(.9, .9, 8)).pon(g - .03, ef.mix(clac(1.3, 330, 5), clac(.9, 210, 6))).pon(g, bum(1.15, 62, 8)).pon(g + .02, nieve(.95, 1.3, 9)).pon(g + .02, quiebra(.5, .45, 12, 12))
    P.pon(6.58, suspira(.5, .24, 104, 6)); [P.pon(6.86 + .19*i, suspira(.42 - .04*i, .15, 124 - 4*i, 12 + i)) for i in range(5)]; P.pon(F, habla(.26, [(0, 620), (1, 560)], [(0, 'u'), (1, 'u')], ((0, 0), (.2, 1), (1, 0)), aire=3.0, v=.22, talla=1.6)).pon(F, paso_banda(ruido(N_(.30), 4), 2400, 7000)*np.sin(math.pi*np.linspace(0, 1, N_(.30))**.6)*.34)
    P.pon(F - .16, bee(.16, 660, .14, 6, 1.1)).pon(F + .10, aulla(.66, .26, 560, 9, 1.5)).pon(F + .06, sopla(.72, .30, 9, (900, 4200), 1.2, .1)); [P.pon(F + .10 + .125*i, pezuna(.75, 5 + i)) for i in range(6)]; P.pon(B, ef.mix(campanita(frec(nota('D7')), .8)*.30, ef.golpe_seco(820, 420, .035, .7, 4600)*.30)).pon(B + .06, mm(.18, (120, 196, 210), .40, 8)).pon(B + .30, bee(.22, 700, .28, 5, 1.2)).pon(9.52, mm(.26, (110, 92, 84), .36, 9)).pon(10.0, corte(.18, .34, 260, 700, 10))

def dano(P, v, sem=3): P.pon(.012, ef.mix(ef.golpe_seco(250, 78, .16, 1.3, 4000)*.90, paso_banda(ruido(N_(.06), sem), 1000, 6000)*np.exp(-np.arange(N_(.06))/520)*.55, pajas(.22, .6, sem))*v)
def s_impacto(P): dano(P, 1.0, 3); P.pon(.03, uf(.95, 124, 4, .24)).pon(.05, cencerro(.35, 5)).pon(.34, grune(.22, .35, 56, 6))
def s_fuerte(P): P.pon(.012, bum(.70, 92, 3)[:N_(.9)]); dano(P, 1.1, 4); P.pon(.03, rugido(.44, .85, 128, 5, 'a', .5)).pon(.05, cencerro(.6, 5)).pon(.26, ef.mix(pisoton(.8, 5), nieve(.34, .7, 6))).pon(.50, paso_n(.9, 7, 1.2)); [P.pon(t, capa(.13, .55, 6 + i)).pon(t + .04, cencerro(.30, 7 + i)) for i, t in enumerate((.70, .84, .97))]; P.pon(1.10, mm(.18, (100, 86, 80), .30, 7)).pon(1.24, grune(.44, .75, 54, 8)).pon(1.68, ef.mix(paso_n(1.1, 9, 1.3), nieve(.24, .4, 9)))
def s_aturdido(P): P.pon(.05, dice(.95, [(0, 86), (.35, 118), (.7, 80), (1, 98)], [(0, 'u'), (.5, 'o'), (1, 'u')], [(0, 0), (.2, 1), (.8, .8), (1, 0)], vib=.05, vib_hz=3.4, v=.40, sem=4)).pon(1.32, dice(.75, [(0, 94), (.4, 76), (1, 92)], [(0, 'o'), (1, 'u')], [(0, 0), (.25, .9), (1, 0)], vib=.05, v=.32, sem=6)); [P.pon((.40*i + .12) % 2.4, oinc(.34 + .06*(i % 2), 3 + i)) for i in range(6)]; P.pon(.70, cencerro(.14, 4)).pon(1.90, cencerro(.14, 5))
def s_victoria(P): P.pon(.20, traga(.52, .50, 4, (260, 1800))).pon(.80, aulla(1.36, .95, 196, 7)).pon(1.08, bee(.42, 700, 1.36, 5, 1.15)).pon(2.26, mm(.24, (120, 168, 176), .34, 6)).pon(2.60, bee(.24, 640, .22, 7, 1.1)).pon(2.98, mm(.40, (98, 128, 112), .26, 8)).pon(3.10, suma(*[(i*.07, campanita(frec(nota(n)), .8)*.18, 1) for i, n in enumerate(('A5', 'D6', 'F#6'))])).pon(3.72, ejem(.80)).pon(4.36, mm(.36, (96, 122, 104), .32, 9)).pon(4.44, tin(5200, 13, .4, 4, .4))
def s_muerte(P):
    R = K.REVIENTA; dano(P, 1.1, 3); P.pon(.012, bum(.6, 92, 3)[:N_(.9)]).pon(.03, rugido(.42, .8, 122, 5, 'a', .5)).pon(.66, chocan(5, .9, 4)).pon(.72, uf(.6, 96, 6, .32)).pon(.80, ef.burbujas(.30, 6, 120, 380, 4)*.45).pon(R - .12, cruje(.14, 420, 1500, .9, 5)); [P.pon(R - .02 + .045*i, ef.golpe_seco(2100 + 260*i, 1300, .018, .8, 8000)*.30) for i in range(3)]; P.pon(R + .02, boing(.30))
    for i in range(5): t = R + .05 + .085*i + .46; P.pon(t, piedra(1.0, 6 + i)).pon(t + .20, piedra(.35, 12 + i)); P.pon(t + .30, chocan(1, .4, 9 + i, .02))
    P.pon(1.80, suspira(.62, .62, 104, 7)).pon(2.34, ef.mix(paso_n(.7, 8), capa(.24, .3, 5))).pon(2.46, dice(.50, [(0, 104), (.4, 132), (1, 88)], [(0, 'o'), (.5, 'a'), (1, 'u')], v=.50, sem=8, vib=.05, vib_hz=3)).pon(2.72, zum(.34, 500, 200, .8)).pon(K.CAE, ef.mix(bum(.9, 66, 7), pisoton(.9, 8), capa(.4, .8, 6), puerta(1.1, 230, 6), ladrillos(5, .20, .8, 7), palos(5, .25, .6, 8))).pon(K.CAE + .02, nieve(.80, 1.1, 8)).pon(3.20, ef.mix(hoja_h(.55, 300, 7), ef.golpe_seco(420, 180, .07, .9, 3600)*.45)).pon(3.34, hoja_h(.18, 330, 8)).pon(3.40, suspira(.30, .5, 90, 9))
    P.pon(3.42, bee(.30, 560, .30, 5)); [P.pon(3.72 + .118*i, pezuna(.55, 5 + i)) for i in range(5)]; P.pon(4.42, ef.mix(retarda(tela(.10, 7), .0)*.8, suma(*[(i*.05, campanita(frec(nota(n)), .9)*.18, 1) for i, n in enumerate(('D6', 'F#6'))]))).pon(4.60, zum(.20, 500, 1100, .22)).pon(4.95, pezuna(.6, 12)).pon(5.24, bee(.26, 520, .44, 8, .92)).pon(5.36, cajita(('F#5', 'E5', 'D5'), .24, .62)).pon(5.60, suspira(.16, .5, 84, 10))
def s_derrotado(P): P.pon(.30, suspira(.18, 1.1, 82, 4)).pon(.62, habla(.70, [(0, 300), (.5, 340), (1, 290)], [(0, 'o'), (1, 'u')], [(0, 0), (.4, .6), (1, 0)], aire=1.6, ronco=.6, v=.10, talla=1.6, sem=5)).pon(2.20, habla(.70, [(0, 300), (.5, 340), (1, 290)], [(0, 'o'), (1, 'u')], [(0, 0), (.4, .6), (1, 0)], aire=1.6, ronco=.6, v=.09, talla=1.6, sem=6))
def s_aparecer(P):
    g, a, s = K.G_APA, K.ABRE, K.SALTO; P.pon(0, zum(.22, 1300, 260, .9)).pon(.195, ef.mix(bum(.70, 88, 4)[:N_(.8)], tapa(1.1, 170, 4), nieve(.36, .8, 5))).pon(a - .02, cruje(.26, 300, 620, .7, 5)).pon(a + .30, tapa(.65, 190, 6)); [P.pon(t, hoja(.70, 4 + i, .30)) for i, t in enumerate((.72, .84, .95))]; P.pon(.90, ef.mix(estrellitas(7, .9, 4, .05), acorde_coro(('D4', 'F4', 'A4'), 1.0, .4))); [P.pon(.99 + .06*i, ef.mix(ef.golpe_seco(700 + 90*i, 340, .04, .9, 4600)*.34, hoja(.22, 9 + i, .12))) for i in range(4)]
    P.pon(1.10, cajita(CUENTO[:5], .17, .60)).pon(1.24, cruje(.16, 260, 420, .5, 6)).pon(1.40, mm(.24, (100, 128, 120), .34, 5)).pon(1.62, capa(.14, .3, 5)).pon(1.76, capa(.14, .3, 6)).pon(1.84, grune(.24, .55, 56, 7)).pon(s, ef.mix(zum(.26, 260, 1500, 1.0), hoja(.6, 14, .30))).pon(s + .10, rugido(.42, 1.10, 118, 8)).pon(g, ef.mix(bum(.95, 80, 6), pisoton(1.0, 7), hoja_h(.20, 330, 6))).pon(g + .02, nieve(.55, 1.0, 8)).pon(2.62, hoja(.5, 15, .24)).pon(2.90, tapa(1.0, 165, 8)).pon(3.10, zum(.20, 900, 300, .5)); [P.pon(t, ef.mix(capa(.10, .5, 8 + i), cencerro(.35, 6 + i))) for i, t in enumerate((2.84, 2.94, 3.04, 3.14))]; P.pon(3.56, tela(.12, 7), .5).pon(3.72, tela(.12, 8), .5).pon(3.82, mm(.30, (96, 120, 104), .34, 9)).pon(4.04, bee(.14, 580, .24, 9))


SONIDOS = dict(Idle=s_idle, Guardia=s_guardia, Caminar=s_caminar, Correr=s_correr, Avanzar=s_avanzar, Toc_toc=s_toc, Para_despues=s_despues, Cuento=s_cuento, Siesta=s_siesta, Harina=s_harina, Rascarse=s_rascar, Olfatear=s_olfatear, Palillo=s_palillo, Alerta=s_alerta, Descansar=s_descansar, Hachazo=s_hachazo, Barrido=s_barrido, Zarpazos=s_zarpazos, Comerte=s_comerte,
               Colmillos=s_colmillos, Piedras=s_piedras, Oveja=s_oveja, Aullido=s_aullido, Furia=s_furia, Soplare=s_soplare, Impacto=s_impacto, Impacto_fuerte=s_fuerte, Aturdido=s_aturdido, Victoria=s_victoria, Muerte=s_muerte, Derrotado=s_derrotado, Aparecer=s_aparecer)
BUCLES = ('Idle', 'Guardia', 'Caminar', 'Correr', 'Avanzar', 'Aturdido', 'Derrotado')
SECO = ('Idle', 'Guardia', 'Caminar', 'Correr', 'Avanzar', 'Derrotado')
GANA = dict(Idle=1.5, Guardia=1.7, Caminar=1.45, Avanzar=1.35, Derrotado=1.6, Aturdido=1.1, Correr=.80, Alerta=.72, Hachazo=.72, Barrido=.66, Zarpazos=.68, Comerte=.90, Colmillos=.70, Piedras=.78, Oveja=.76, Aullido=.66, Furia=.46, Soplare=.66, Impacto=.78, Impacto_fuerte=.78, Victoria=.74, Muerte=.92, Aparecer=.86, Harina=.86, Siesta=.92)                                                                                                                                            # que ninguna quede perdida ni tape a las otras
COLA = dict(Soplare=.8, Aullido=1.2, Furia=.5, Colmillos=.5, Oveja=.3, Comerte=.4, Victoria=.6, Muerte=1.0, Aparecer=.4)                                      # segundos que sigue sonando después de la animación
SALON = dict(Aullido=(.42, 2.2), Victoria=(.34, 1.8), Soplare=(.30, 1.4), Muerte=(.28, 1.2), Furia=(.28, 1.2), Colmillos=(.28, 1.2))                             # el eco del cerro

def duraciones():
    """Los segundos de cada animación, sin armar el modelo."""
    import re; D = {}
    for a in ('lobo_feroz_clips.py', 'lobo_feroz_pelea.py'):
        for n, T in re.findall(r"\('(\w+)', (T_\w+), ", open(os.path.join(AQUI, a), encoding='utf8').read()): D[n.replace('_loop', '')] = float(getattr(K, T, None) or getattr(lc, T))
    return D
def hacer(n, D, reloj=lambda t: t):
    P = Pista(D[n] + COLA.get(n, 0), n in BUCLES, reloj); SONIDOS[n](P); P.x *= GANA.get(n, 1); x = P.x if n in SECO else SALA(P.x, *SALON.get(n, (.20, .9)))[:len(P.x)]
    if n not in BUCLES: k = N_(.10); x = x.copy(); x[-k:] *= np.linspace(1, 0, k)**1.5
    return np.tanh(x*1.05)*.92 if np.abs(x).max() > .80 else x

def rival(que, s=1):
    """Lo que suena del leñador de paja y no de las animaciones del lobo: cuando recibe, lo arrastran, vuela, se clava de cabeza y se cae."""
    if que == 'Golpe_paja': return ef.mix(ef.golpe_seco(150 + 14*(s % 3), 58, .16, 1.0, 1700)*.55, paso_banda(ruido(N_(.24), s), 1300, 6200)*env(N_(.24), .004, .20)*.30, ef.golpe_seco(330, 180, .05, .8, 2600)*.25)
    if que == 'Arrastra': n = N_(.75); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, s), 260, 1500)*np.minimum(1, u*14)*(1 - u)**.8*.62, paso_bajo(ruido(n, s + 1), 150)*np.minimum(1, u*14)*(1 - u)*1.1, cruje(.40, 210, 330, .30, s), pajas(.6, .5, s))
    if que == 'Vuela': n = N_(1.05); t = np.arange(n)/SR; u = t/1.05; f = np.interp(u, [0, .42, 1], [520, 1150, 300]); return ef.mix(np.sin(TAU*np.cumsum(f*(1 + .012*np.sin(TAU*7*t)))/SR)*np.sin(math.pi*u**.8)*.17, zum(1.0, 240, 1100, .55, .9, .5, s), suma(*[(.10 + .34*i, zum(.22, 300, 1300, .55, .9, .5, s + i), 1) for i in range(3)]))       # «fiuuu»
    if que == 'Clavado': return ef.mix(ef.golpe_seco(210, 64, .16, 1.1, 2200)*1.0, nieve(.60, 1.3, s), retarda(ef.golpe_seco(520, 300, .05, .8, 3400)*.45, .02), retarda(boing(.75), .05), pajas(.4, .8, s))
    if que == 'Cae_tieso': return ef.mix(ef.golpe_seco(480, 200, .10, 1.0, 4200)*.75, ef.golpe_seco(170, 64, .16, .9, 1800)*.8, nieve(.45, 1.0, s), pajas(.5, 1.0, s), retarda(ef.golpe_seco(560, 260, .05, .8, 4200)*.30, .24))
RIVAL = ('Golpe_paja', 'Arrastra', 'Vuela', 'Clavado', 'Cae_tieso')

# ------------------------------------------------------------------ los del juego
def para_el_juego(solo=None):
    """juego/audio/efectos/lobo_*.ogg. Los relojes son los de plan y dura_aviso en juego3d/combate/lobo_feroz.gd."""
    from sonidos_juego import golpe_en, preparado, a, corto, guarda
    D = duraciones(); h = lambda n, r=lambda t: t: (lambda: hacer(n, D, r)); G = .5775
    duele = lambda sem, f: (lambda: corto(.46, (0, ef.golpe_seco(210, 70, .12, 1.2, 3400), .50), (.01, uf(1.0, f, sem, .26), 1.0), (.03, capa(.24, .8, sem), .6), (.10, cencerro(.45, sem), .7)))
    guarda({'lobo_hachazo': (h('Hachazo', golpe_en(K.G_HAC, G)), 'golpe'), 'lobo_barrido': (h('Barrido', golpe_en(K.G_BAR, G)), 'golpe'),
            'lobo_zarpazos': (h('Zarpazos', preparado(0, .30, .45)), 'ataque'), 'lobo_comerte': (h('Comerte', preparado(1.20, 1.74, .58)), 'ataque'), 'lobo_colmillos': (h('Colmillos', preparado(.95, 1.38, .75)), 'ataque'),
            'lobo_piedras': (h('Piedras'), 'ataque'), 'lobo_oveja': (h('Oveja', preparado(1.70, 2.12, .55)), 'ataque'), 'lobo_manada': (h('Aullido'), 'ataque'), 'lobo_furia': (h('Furia'), 'grande'), 'lobo_soplare': (h('Soplare'), 'grande'),
            'lobo_alerta': (h('Alerta', a(1.2)), 'sorpresa'), 'lobo_aparece': (h('Aparecer', a(1.2)), 'entrada'), 'lobo_victoria': (h('Victoria'), 'gana'), 'lobo_descansa': (h('Descansar'), 'burla'), 'lobo_muere': (h('Muerte', a(1.12)), 'muere'),
            **{'lobo_' + k: (h(n), 'gracia') for k, n in (('olfatea', 'Olfatear'), ('toc', 'Toc_toc'), ('despues', 'Para_despues'), ('rasca', 'Rascarse'), ('harina', 'Harina'), ('palillo', 'Palillo'), ('cuento', 'Cuento'), ('siesta', 'Siesta'))},
            'lobo_herido_1': (duele(4, 112), 'herido'), 'lobo_herido_2': (duele(5, 100), 'herido'), 'lobo_herido_3': (duele(6, 124), 'herido'),
            'lobo_paso': (lambda: corto(.62, (0, paso_n(1.0, 6, 1.2), .9), (.075, paso_n(.9, 7, 1.2), .8), (.34, paso_n(1.0, 8, 1.2), .9), (.42, paso_n(.9, 9, 1.2), .8), (.24, cencerro(.30, 5), .6)), 'paso')}, solo)

if __name__ == '__main__':
    if sys.argv[1] == '--juego': para_el_juego(sys.argv[2:]); sys.exit()
    sal = sys.argv[1]; os.makedirs(sal, exist_ok=True); D = duraciones()
    for n in (sys.argv[2:] or [*SONIDOS, *RIVAL]): x = np.tanh(rival(n)*.8) if n in RIVAL else hacer(n, D); escribir(x, os.path.join(sal, n + '.wav')); print(f'{n:16s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}')
