"""Sonidos del Gallo Espartano: uno por animación, sintetizados y puestos en los segundos exactos de cada gesto.

Cuatro sellos: el bronce (el escudo es un gong y el casco una olla que se cierra), el regatón de la lanza contra el suelo («¡toc!»), el «¡Au!» del
general que los pollitos contestan a destiempo, y un cacareo que se le escapa cuando se le olvida que es un héroe. En el Canto del Alba cada
punta de la cresta prende con su nota, siempre más arriba: cuando la escala termina, canta y sale el sol.

Uso: python3 herramientas/gallo_espartano_sonidos.py <carpeta de salida> [Clip ...]
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, coro, platillo_inverso, crash, frec, nota, metal, timpani, marimba
from raton_ladron_sonidos import N_, env, tin, tela, zum, caida, chillido, cruje, rueda, Pista, escribir
from erizo_espadachin_sonidos import acero, choque, desenvaina, boing
from buho_hechicero_sonidos import suma, plumas, prende, apaga, estallido as bum, acorde_coro, aire_gira, estrellitas, retarda
from voces import habla
import gallo_espartano_clips as gc

TAU = 2*math.pi; TALLA = .94                                        # pecho de general
E_ = gc.E_

# ------------------------------------------------------------------ la voz del general
def dice(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.42, aire=.08, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.15, sem=sem, **k)
def coc(v=1.0, f=235, sem=1, seg=.085):
    """Un cacareo cortito: el chasquido de la garganta y una «o» que se cae."""
    k = N_(.012); return suma((0, paso_banda(ruido(k, sem), 700, 3600)*np.exp(-np.arange(k)/110)*.55, 1), (.004, dice(seg, [(0, f*1.25), (.25, f*1.55), (1, f*.86)], [(0, 'o'), (.5, 'o'), (1, 'u')], [(0, 0), (.08, 1), (.45, .7), (1, 0)], sem=sem, ronco=.55, talla=1.08), 1))*v
def cocoroco(k=4, v=1.0, f=225, cada=.135, sem=2, fin=True):
    """«Co, co, co… cooó»."""
    L = [(i*cada, coc(1, f*(1 + .03*(i % 2)), sem + i), .62 + .08*i) for i in range(k)]
    if fin: L.append((k*cada + .02, dice(.30, [(0, f*1.2), (.25, f*1.95), (.7, f*1.8), (1, f*1.25)], [(0, 'o'), (.4, 'a'), (1, 'o')], sem=sem + 9, ronco=.6, talla=1.06), 1.0))
    return suma(*L)*v
def au(v=1.0, f=152, seg=.36, sem=3, sopla=1.0): return dice(seg, [(0, f*1.02), (.18, f*1.42), (.6, f*1.28), (1, f*.92)], [(0, 'a'), (.42, 'a'), (.75, 'u'), (1, 'u')], sopla=sopla, v=v, sem=sem, ronco=.62)
def ja(v=1.0, f=165, seg=.17, sem=4, letra='a'): return dice(seg, [(0, f*1.05), (.25, f*1.35), (1, f*.80)], [(0, letra), (1, letra)], sopla=.9, v=v, sem=sem, ronco=.6)
def uf(v=1.0, f=150, sem=6, seg=.24): return dice(seg, [(0, f*1.35), (.2, f*1.45), (1, f*.72)], [(0, 'u'), (.35, 'o'), (1, 'u')], sopla=.6, v=v, sem=sem, ronco=.7)
def mm(seg=.5, f=(112, 128, 104), v=1.0, sem=7): return habla(seg, [(0, f[0]), (.45, f[1]), (1, f[2])], [(0, 'm'), (1, 'm')], [(0, 0), (.12, 1), (.8, .8), (1, 0)], ronco=.26, v=1.9*v, sem=sem, talla=TALLA)
def ejem(v=1.0): return suma((0, dice(.12, [(0, 124), (1, 108)], [(0, 'e'), (1, 'e')], ronco=.8, sopla=.7, sem=11), 1), (.20, dice(.24, [(0, 136), (1, 104)], [(0, 'e'), (.4, 'e'), (.6, 'm'), (1, 'm')], ronco=.6, sem=12), 1))*v
def resopla(v=1.0, seg=.62, f=118, sem=9): return dice(seg, [(0, f*1.15), (1, f*.72)], [(0, 'a'), (1, 'u')], [(0, 0), (.12, .9), (.55, .35), (1, 0)], v=v, sem=sem, aire=1.0, ronco=.5)
def silabas(L, v=1.0, sem=20, **k): return suma(*[(t, dice(d, [(0, f), (.3, f*1.16), (1, f*.90)], vs, sem=sem + 3*i, sopla=.35, **k), g) for i, (t, d, f, vs, g) in enumerate(L)])*v
def kikiriki(v=1.0, f=330, largo=1.15, sem=30):
    """El canto: dos golpes, un escalón y la nota larga que sube, tiembla y se quiebra. Dos voces: la del gallo y una octava abajo, la del general."""
    def una(k, ta, ro): g = f*k; return suma((0, dice(.13, [(0, g*.95), (1, g*1.08)], [(0, 'i'), (1, 'i')], sem=sem, sopla=.9, talla=ta, ronco=ro), .85), (.155, dice(.13, [(0, g*1.02), (1, g*1.16)], [(0, 'i'), (1, 'i')], sem=sem + 1, sopla=.7, talla=ta, ronco=ro), .9), (.315, dice(.20, [(0, g*1.10), (.5, g*1.34), (1, g*1.30)], [(0, 'r'), (.2, 'i'), (1, 'i')], sem=sem + 2, talla=ta, ronco=ro), .95),
                       (.53, dice(largo, [(0, g*1.42), (.10, g*1.86), (.62, g*1.90), (.86, g*1.55), (1, g*1.02)], [(0, 'i'), (.7, 'i'), (.9, 'e'), (1, 'o')], ((0, 0), (.03, 1), (.80, .95), (1, 0)), sem=sem + 3, vib=.018, vib_hz=8.5, talla=ta, ronco=ro), 1.05))
    return ef.mix(una(1.0, 1.05, .55)*.80, una(.5, .92, .70)*.62)*v
# la tropa
def pio(v=1.0, f=2500, sem=1): r = np.random.default_rng(sem); g = f*r.uniform(.9, 1.15); return chillido([(0, g*.95), (.35, g*1.45), (1, g*1.12)], .075, aire=.05, sem=sem)*v
def aus(v=1.0, sem=3, n=5):
    """Los cinco pollitos contestan «¡au!», cada uno cuando puede."""
    r = np.random.default_rng(sem); return suma(*[(r.uniform(.0, .11) + .012*i, habla(.17, [(0, 560 + 62*i), (.25, 790 + 80*i), (1, 540 + 60*i)], [(0, 'a'), (.45, 'a'), (1, 'u')], [(0, 0), (.08, 1), (.6, .8), (1, 0)], sopla=.5, sem=sem + i, talla=1.95), r.uniform(.28, .42)) for i in range(n)])*v
def pios(k=4, seg=.5, v=1.0, sem=2, f=2500): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), pio(1, f*r.uniform(.85, 1.25), sem*7 + i), r.uniform(.5, 1)) for i in range(k)])*v

# ------------------------------------------------------------------ materiales
def gong(v=1.0, f=172, seg=1.5, dec=3.2, sem=1):
    """El escudo: bronce grande, con golpe de madera atrás y la mordida arriba."""
    return ef.mix(ef.metalico(f, seg, (1, 1.49, 2.13, 2.92, 3.81, 5.3), dec)*.42, ef.golpe_seco(f*1.4, f*.55, .13, 1.2, 3600)*.70, ef.metalico(f*7.4, .30, (1, 1.7, 2.6), 14)*.10, paso_banda(ruido(N_(.05), sem), 900, 5200)*np.exp(-np.arange(N_(.05))/420)*.34)*v
def clanc(v=1.0, f=430, sem=2): return ef.mix(ef.metalico(f, .85, (1, 2.32, 3.86, 5.1, 7.3), 6.5)*.40, ef.golpe_seco(f*1.6, f*.6, .07, 1.5, 7000)*.62, paso_alto(ruido(N_(.015), sem), 2600)*np.exp(-np.arange(N_(.015))/110)*.5)*v                                       # el casco
def chapa(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.metalico(r.uniform(900, 1500), .22, (1, 1.8, 2.9), 16)*.17, ef.metalico(r.uniform(2100, 3100), .14, (1, 1.6), 24)*.09, paso_banda(ruido(N_(.04), sem), 1500, 6000)*np.exp(-np.arange(N_(.04))/300)*.10)*v
def toc(v=1.0, f=150, sem=1): return ef.mix(ef.golpe_seco(f*2.1, f*.78, .13, .75, 2300)*.85, ef.golpe_seco(f*5.6, f*3.1, .045, .8, 5200)*.34, tin(2350, 18, .30, sem, .3)*.6, paso_bajo(ruido(N_(.12), sem), 420)*np.exp(-np.arange(N_(.12))/1500)*.35)*v                                # el regatón en la tierra
def paso_(v=1.0, sem=1, duro=1.0): r = np.random.default_rng(sem); return suma((0, ef.golpe_seco(r.uniform(150, 180), 70, .10, .6, 1900)*.46*duro, 1), (.012, chapa(.9, sem), 1), *[(r.uniform(.006, .034), ef.golpe_seco(r.uniform(1300, 1900), 800, .014, 1.0, 6500)*.10, 1) for _ in range(3)])*v
def pisoton(v=1.0, sem=1): return ef.mix(ef.golpe_seco(150, 42, .30, 1.0, 2100)*1.0, paso_bajo(ruido(N_(.34), sem), 900)*np.exp(-np.arange(N_(.34))/SR*13)*.55, chapa(1.2, sem))*v
def capa(seg, v=1.0, sem=1): return tela(seg, sem, (240, 2100))*1.2*v
def capon(v=1.0, sem=1): return ef.mix(paso_banda(ruido(N_(.10), sem), 260, 2600)*env(N_(.10), .004, .08)*.55, ef.golpe_seco(210, 100, .06, .8, 2600)*.25)*v                                      # la capa que restalla
def tierra(seg=.22, v=1.0, sem=1): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 420, 3400)*np.sin(math.pi*u**.6)**1.4*(.6 + .4*np.sign(np.sin(TAU*46*u*seg)))*.42*v
def cascara(v=1.0, sem=1, k=7): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, .09)*i/k, ef.golpe_seco(r.uniform(1100, 3000), r.uniform(700, 1200), .020, 1.6, 8500)*.34, r.uniform(.5, 1)) for i in range(k)])*v
def tapita(v=1.0, sem=1): return ef.mix(ef.golpe_seco(1700 + 130*(sem % 3), 950, .022, .9, 7000)*.30, tin(4100, 40, .2, sem, .1)*.5)*v
def molinete(seg, v=1.0, sem=1, vueltas=2): return ef.mix(*[retarda(zum(seg/vueltas*.95, 520, 2300, 1, .8, .5, sem + i), seg*i/vueltas) for i in range(vueltas)])*v
def cuerno(notas=('D3', 'A3', 'D4'), seg=1.2, v=1.0): return ef.mix(*[metal(frec(nota(m)), seg, .8) for m in notas])*.34*v
def tambor(v=1.0, f=62): return timpani(f, .9)*.95*v
def ronda(seg, v=1.0, f=(340, 1500), hz=13): n = N_(seg); t = np.arange(n)/SR; return ef.soplido(seg, f[0], f[1], .9, .5, 3)*(.45 + .55*np.sin(TAU*hz*t)**2)*1.3*v                                     # el escudo girando como un disco
def llama(seg, v=1.0, sem=1): n = N_(seg); t = np.arange(n)/SR; c = ef.crepitar(seg, 34, .30, sem); y = paso_banda(ruido(n, sem), 120, 900)*(.6 + .4*np.sin(TAU*5.3*t + sem))*.30; k = min(n, len(c)); y[:k] += c[:k]*.8; return y*np.minimum(1, t/.08)*np.minimum(1, (seg - t)/.12)*v
def rayo(seg, v=1.0):
    """La luz del sol concentrada: un acorde que zumba y sube, con fuego en la punta."""
    n = N_(seg); t = np.arange(n)/SR; u = t/seg; x = sum(g*np.sin(TAU*np.cumsum(f*(1 + .06*u))/SR + j)*(1 + .4*np.sin(TAU*(17 + 3*j)*t)) for j, (f, g) in enumerate(((146.8, .6), (220, .5), (293.7, .42), (440, .30), (587.3, .2), (880, .12)))); return ef.mix(np.tanh(x*1.2)*.40, paso_banda(ruido(n, 4), 700, 5200)*.24*(.6 + .4*np.sin(TAU*21*t)), llama(seg, 1.1, 5))*np.minimum(1, t/.06)*np.minimum(1, (seg - t)/.14)*v
SALA = lambda x, m=.22, s=.9: ef.sala(x, s, m, .5)
CAJA = lambda ns, cada, v=1.0: suma(*[(i*cada, campanita(frec(nota(n)), 1.1)*.20, 1) for i, n in enumerate(ns) if n])*v            # cajita de música


# ------------------------------------------------------------------ cada animación (los segundos salen de los mismos números que la mueven)
def s_idle(P): P.pon(.70, capa(.30, .18, 4)).pon(1.55, tapita(.35, 1)).pon(1.75, pio(.10, 2700, 3)).pon(2.95, mm(.42, (108, 118, 100), .12, 5)).pon(3.06, tapita(.35, 2)).pon(3.62, chapa(.20, 6)).pon(4.80, toc(.34, 150, 2)).pon(5.16, toc(.40, 146, 3)).pon(5.70, capa(.28, .16, 8))
def s_guardia(P): P.pon(.18, chapa(.16, 2)).pon(.62, capa(.26, .18, 3)).pon(1.18, chapa(.14, 4)).pon(1.50, resopla(.10, .40)).pon(1.62, capa(.22, .14, 5))
def s_caminar(P): [P.pon(.62*i + .01, paso_(.62, 3 + i)).pon((.62*i + .30) % 1.24, chapa(.26, 8 + i)).pon(.62*i + .12, capa(.22, .16, i + 2)) for i in range(2)]; P.pon(1.17, toc(.42, 150, 4))
def s_correr(P): [P.pon(.36*i + .01, paso_(.95, 6 + i, 1.2)).pon((.36*i + .16) % .72, chapa(.55, 12 + i)).pon((.36*i + .20) % .72, capon(.55, 5 + i)) for i in range(2)]
def s_avanzar(P): [P.pon(.55*i + .01, pisoton(.55, 4 + i)).pon(.55*i + .03, gong(.10, 210, .5, 7)).pon((.55*i + .30) % 1.10, chapa(.30, 9 + i)) for i in range(2)]; P.pon(.02, ja(.20, 128, .12, 8, 'u'))
def s_revista(P): P.pon(.25, capa(.34, .22, 2)).pon(.90, chapa(.22, 3)).pon(1.45, capa(.36, .20, 5)).pon(1.60, pios(2, .3, .12, 3)).pon(2.45, capa(.32, .22, 6)).pon(3.05, mm(.34, (112, 150, 160), .30, 8)).pon(3.72, zum(.20, 500, 1100, .22)).pon(4.055, toc(.95, 142, 3)).pon(4.07, silabas([(0, .16, 176, [(0, 'e'), (1, 'e')], 1)], .62)).pon(4.24, pios(6, .30, .30, 5)).pon(4.50, aus(.26, 6)).pon(5.00, mm(.40, (118, 132, 104), .24, 4))
def s_lustrar(P):
    P.pon(.30, gong(.10, 240, .7, 6)).pon(.98, resopla(.55, .40, 150, 3)); r = np.random.default_rng(4)
    for i in range(6): P.pon(1.80 + .16*i, chillido([(0, 1500 + 90*(i % 2)), (1, 2050 - 140*(i % 2))], .11, aire=.5, sem=i), .17).pon(1.80 + .16*i, tela(.12, 30 + i, (1600, 6000)), .40)
    P.pon(2.80, suma(*[(i*.05, campanita(frec(nota(n)), .8)*.22, 1) for i, n in enumerate(('A5', 'D6', 'F#6', 'A6'))]), .75).pon(3.34, plumas(.24, .40, 5)).pon(3.62, plumas(.22, .34, 6)).pon(4.18, dice(.42, [(0, 118), (.3, 165), (1, 142)], [(0, 'm'), (.3, 'a'), (1, 'a')], v=.42, sem=9)).pon(4.28, tin(5200, 14, .5, 3, .4)).pon(4.85, gong(.08, 240, .6, 7))
def s_dibujo(P): P.pon(.30, capa(.26, .20, 2)).pon(.95, capa(.28, .20, 3)).pon(1.62, capa(.30, .22, 4)).pon(1.95, gong(.08, 236, .7, 6)).pon(2.45, CAJA(('D5', 'F#5', 'A5', 'G5', 'F#5', 'D5', 'E5', None, 'D5'), .30, .62)).pon(3.40, mm(.70, (104, 122, 98), .30, 6)).pon(4.36, resopla(.30, .50, 128, 7)).pon(4.96, tin(3600, 12, .55, 4, .5)).pon(5.24, coc(1.0, 330, 4, .11)).pon(5.27, chapa(.7, 5)).pon(5.36, capa(.20, .4, 6)).pon(5.80, ejem(.50)).pon(6.30, mm(.30, (110, 118, 96), .20, 9))
def s_maiz(P): P.pon(.40, coc(.40, 215, 2)).pon(.62, coc(.34, 240, 3)).pon(1.30, capa(.20, .24, 3)).pon(1.75, capa(.20, .24, 4)).pon(2.10, chapa(.4, 4)); [P.pon(g, ef.mix(ef.golpe_seco(900, 420, .035, .9, 5200)*.50, tierra(.07, .5, i + 2))).pon(g + .10, ef.golpe_seco(1900, 1100, .02, 1.4, 8000)*.24) for i, g in enumerate((2.42, 2.68, 2.94))]; P.pon(3.05, cocoroco(2, .34, 220, .12, 5, False)).pon(3.28, coc(.80, 320, 7, .11)).pon(3.72, capa(.16, .24, 5)).pon(3.92, capa(.16, .24, 6)).pon(4.42, ejem(.52))
def s_escarbar(P): [P.pon(.62 + .42*i, zum(.12, 420, 900, .24)).pon(.74 + .42*i, tierra(.20, 1.0, i + 1)).pon(.745 + .42*i, ef.golpe_seco(320, 150, .06, .9, 2600)*.30) for i in range(3)]; P.pon(2.05, chapa(.3, 4)).pon(2.35, cocoroco(3, .46, 212, .15, 6, False)).pon(2.95, tin(4300, 12, .5, 3, .4)).pon(3.10, coc(.42, 250, 9, .12))
def s_recluta(P): P.pon(.36, tapita(1.0, 1)).pon(.52, pio(.42, 2900, 2)).pon(.80, pio(.34, 3200, 5)).pon(1.10, mm(.26, (118, 140, 150), .28, 4)).pon(1.48, tapita(1.2, 2)).pon(1.50, pio(.16, 2300, 7)).pon(1.88, tapita(1.0, 3)).pon(2.02, pio(.44, 3100, 8)).pon(2.22, resopla(.24, .34, 126, 5)).pon(2.68, tapita(1.3, 4)).pon(3.18, tapita(.5, 5)).pon(3.22, pio(.14, 2200, 9)).pon(3.48, tapita(.5, 6)).pon(3.52, pio(.12, 2100, 10)).pon(3.72, mm(.66, (104, 116, 92), .32, 6)).pon(4.35, chapa(.25, 7))
def s_siesta(P):
    P.pon(.40, resopla(.24, .5, 112, 2));
    for i in range(2): t = 1.75 + 1.45*i; P.pon(t, dice(.62, [(0, 74), (1, 88)], [(0, 'o'), (1, 'a')], [(0, 0), (.3, .8), (.85, 1), (1, 0)], ronco=1.2, aire=.7, v=.42, sem=5 + i)).pon(t + .74, chillido([(0, 900), (.5, 1150), (1, 820)], .46, aire=.4, sem=8 + i), .085)
    P.pon(4.62, cruje(.22, 420, 640, .5)).pon(4.90, cocoroco(3, .95, 300, .085, 4)).pon(4.93, chapa(1.1, 3)).pon(4.96, clanc(.30, 520)).pon(5.02, plumas(.26, .5, 4)).pon(5.60, capa(.18, .24, 5)).pon(5.86, capa(.18, .24, 6)).pon(6.18, ejem(.55))
def s_ejercicio(P): P.pon(.45, molinete(.50, .70, 2)).pon(1.10, capa(.20, .4, 4)).pon(1.24, zum(.13, 900, 5200, 1.0, sem=3)).pon(1.28, ja(.80, 165, .17, 4)).pon(1.31, paso_(.8, 5)).pon(1.32, acero(.24, 2500, 3, .6, 8)).pon(2.12, zum(.30, 380, 2300, 1.05, .9, .5, 4)).pon(2.20, ja(.55, 150, .20, 6)).pon(3.06, zum(.20, 500, 1200, .4)).pon(3.34, toc(1.15, 138, 4)).pon(3.35, pisoton(.35, 6)).pon(3.36, au(.95, 150)).pon(3.62, aus(.55, 5)).pon(4.35, resopla(.20, .5))

def s_alerta(P): P.pon(.08, coc(.75, 300, 3, .10)).pon(.10, tin(1900, 9, .5, 4, .5)).pon(.12, plumas(.18, .4, 2)).pon(.44, zum(.20, 420, 900, .4)).pon(gc_('G_ALE')[0], toc(1.25, 132, 3)).pon(.67, pisoton(.45, 5)).pon(.79, chapa(1.0, 6)).pon(gc_('G_ALE')[1], clanc(1.15, 420)).pon(1.02, molinete(.34, .75, 4, 1)).pon(1.20, gong(.20, 190, .8, 5)).pon(1.39, au(1.05, 156)).pon(1.62, aus(.60, 4))
def s_descansar(P): P.pon(.30, capa(.26, .24, 3)).pon(.62, resopla(.62, .70, 120, 4)).pon(1.06, molinete(.26, .32, 5, 1)).pon(1.34, chapa(.9, 7)).pon(1.42, clanc(.36, 520)).pon(1.56, toc(.40, 150, 5))
def punta(P, t, v=1.0, sem=3, f=165): P.pon(t - .10, zum(.13, 900, 5600, 1.05*v, sem=sem)).pon(t - .06, ja(.90*v, f, .17, sem)).pon(t - .02, paso_(.9*v, sem + 2, 1.2)).pon(t - .004, ef.mix(acero(.55, 2350 + 90*sem, sem, .7, 8), ef.golpe_seco(360, 105, .11, 1.3, 4600)*.80, paso_banda(ruido(N_(.05), sem), 900, 5600)*np.exp(-np.arange(N_(.05))/520)*.55)*v)
def s_estocada(P): P.pon(.04, capa(.18, .45, 3)).pon(.20, chapa(.5, 4)); punta(P, gc_('G_EST'), 1.0, 3); P.pon(.70, chapa(.45, 6)).pon(.84, paso_(.5, 7))
def s_barrido(P): g = gc_('G_BAR'); P.pon(.05, molinete(.30, .45, 3, 1)).pon(.30, capa(.18, .5, 4)).pon(g - .20, zum(.34, 260, 2500, 1.35, .9, .55, 4)).pon(g - .06, ja(1.0, 150, .22, 5)).pon(g, ef.mix(ef.golpe_seco(260, 70, .18, 1.2, 3800)*.95, acero(.40, 1900, 5, .8, 7))).pon(g + .05, tierra(.24, .55, 4)).pon(1.10, molinete(.34, .40, 6, 1)).pon(1.42, chapa(.4, 7))
def s_escudazo(P): g = gc_('G_ESC'); P.pon(.05, capa(.18, .5, 3)).pon(g - .14, zum(.18, 240, 1200, .95, .9, .6)).pon(g - .07, ja(.95, 145, .20, 6, 'u')).pon(g - .02, pisoton(.6, 4)).pon(g, gong(1.15, 158, 1.4, 3.4)).pon(.80, chapa(.4, 5))
def s_doble(P): a, b = gc_('G_DOB'); P.pon(.04, capa(.16, .45, 3)); punta(P, a, .80, 3, 160); P.pon(.62, chapa(.5, 5)); punta(P, b, 1.05, 5, 180); P.pon(b + .01, pisoton(.6, 6)).pon(1.36, chapa(.45, 8))
def gc_(n): import gallo_espartano_pelea as K; return getattr(K, n)

def s_patada(P):
    g = gc_('G_PAT'); P.pon(.10, clanc(.35, 560)).pon(.25, toc(.75, 140, 4)).pon(.30, silabas([(0, .11, 150, [(0, 'e'), (1, 'e')], .9), (.11, .10, 142, [(0, 'e'), (1, 'e')], .7), (.215, .13, 172, [(0, 'e'), (1, 'e')], 1.0), (.375, .10, 196, [(0, 'm'), (.25, 'i'), (1, 'i')], 1.05), (.47, .09, 186, [(0, 'o'), (1, 'o')], .95), (.55, .30, 224, [(0, 'r'), (.18, 'a'), (.8, 'a'), (1, 'l')], 1.35)], 1.15, 40))
    P.pon(.93, clanc(.55, 430)).pon(g - .14, zum(.18, 260, 1800, 1.2, .9, .6, 4)).pon(g - .03, ja(1.1, 170, .26, 7)).pon(g, ef.mix(bum(1.0, 88, 3)[:N_(1.0)], gong(.55, 140, 1.4, 3.0), ef.golpe_seco(210, 48, .28, 1.2, 3000)*.8)).pon(1.49, pisoton(1.0, 5)).pon(1.50, tierra(.25, .6, 3)).pon(2.0, chapa(.5, 6))
def s_espolonazo(P):
    G = gc_('G_ESP'); P.pon(.10, capa(.20, .5, 3)).pon(.44, cocoroco(1, .5, 240, .1, 3, False)).pon(.50, pisoton(.8, 4))
    for i, t in enumerate((.50, .72, .94, 1.12, 1.30, 1.50, 1.70)): P.pon(t, plumas(.24, 1.1 - .06*i, 4 + i, (150, 760)))
    P.pon(.62, dice(.42, [(0, 250), (.3, 420), (1, 340)], [(0, 'e'), (.4, 'a'), (1, 'a')], v=.85, sem=8, ronco=.9, sopla=.6, talla=1.05))
    for i, g in enumerate(G): P.pon(g - .10, zum(.14, 1200, 6800, .95 + .15*i, sem=5 + i)).pon(g - .004, ef.mix(acero(.60 + .2*(i == 2), 2650 + 300*i, 4 + i, .7, 8), ef.golpe_seco(420, 130, .10, 1.4, 5600)*(.65 + .3*(i == 2)))).pon(g - .03, ja(.55 + .3*(i == 2), 190 + 26*i, .14, 9 + i, 'e'))
    P.pon(1.89, pisoton(1.15, 7)).pon(1.90, chapa(1.2, 8)).pon(2.30, molinete(.26, .35, 9, 1))
def s_falange(P):
    G = gc_('G_FAL'); P.pon(.18, zum(.16, 400, 1100, .4)).pon(.30, silabas([(0, .10, 150, [(0, 'a'), (1, 'a')], .9), (.12, .34, 214, [(0, 'm'), (.12, 'i'), (1, 'i')], 1.25)], 1.05, 50)).pon(.34, cuerno(('D3', 'A3', 'D4'), .9, .55))
    for i in range(6): P.pon(.56 + .07*i, ef.mix(gong(.13, 330 + 40*i, .7, 5), campanita(frec(nota(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6')[i])), .8)*.14))
    for i, g in enumerate(G): P.pon(g - .10, zum(.14, 700, 4600, 1.0, sem=6 + i)).pon(g - .05, au(.85 + .1*i, 146 + 8*i, .30, 5 + i)).pon(g - .03, acorde_coro(('D3', 'A3', 'D4'), .42, .85)).pon(g, ef.mix(gong(.75, 150, 1.0, 4), pisoton(.9, 5 + i), acero(.4, 2300, 4 + i, .6, 8))).pon(g + .05, aus(.42, 7 + i))
    P.pon(3.0, estrellitas(6, .5, 4, .05, baja=True)).pon(3.30, chapa(.4, 7))
def s_lluvia(P):
    G = gc_('G_LLU'); P.pon(.10, zum(.20, 400, 1000, .4)).pon(.76, silabas([(0, .15, 176, [(0, 'u'), (.35, 'u'), (.6, 'e'), (1, 'e')], 1.1), (.15, .32, 214, [(0, 'e'), (.3, 'e'), (.45, 'o'), (1, 'o')], 1.2)], 1.15, 60)).pon(.95, aus(.55, 8)); P.pon(1.02, ef.mix(*[retarda(zum(.22, 700 + 90*i, 2600, .35, sem=i), .045*i) for i in range(5)])).pon(1.40, gong(.22, 200, .8, 5)).pon(1.50, uf(.22, 130, 4, .2))
    for i, g in enumerate(G): f = (1500, 1900, 2600, 2100)[i % 4]; P.pon(g - .30, chillido([(0, f*1.25), (1, f*.72)], .28, aire=.35, sem=i), .15).pon(g, ef.mix(ef.golpe_seco((520, 640, 900, 760)[i % 4], (250, 300, 420, 380)[i % 4], .09, .9, 4600)*.72, ef.golpe_seco(170, 70, .10, .8, 1800)*.55, (tin(2900, 9, .5, i, .45)*.8 if i % 4 == 2 else tierra(.08, .5, i))))
    P.pon(2.74, coc(.42, 230, 6)).pon(2.96, pios(5, .4, .28, 7))
def s_jabalina(P):
    G = gc_('G_JAB'); S, C, V, A = (gc_(n) for n in ('SUELTA', 'CLAVA', 'VUELVE', 'ATAJA')); D = gc_('ESPADA'); P.pon(.14, capa(.24, .5, 3)).pon(.40, mm(.26, (112, 130, 150), .42, 4)).pon(S - .06, zum(.24, 600, 5200, 1.35, sem=4)).pon(S - .05, ja(1.15, 172, .26, 5)).pon(G[0], ef.mix(acero(.5, 2100, 4, .8, 7), ef.golpe_seco(330, 90, .12, 1.3, 4600)*.8)).pon(C, ef.mix(toc(1.0, 170, 5), boing(.42)))
    P.pon(1.28, chapa(.4, 5)).pon(D[0] + .03, desenvaina(1.0, 3)).pon(G[1] - .13, zum(.18, 900, 5800, 1.15, sem=6)).pon(G[1] - .05, ja(1.0, 184, .22, 7)).pon(G[1], ef.mix(acero(.80, 2700, 6, .9, 6.5), ef.golpe_seco(380, 110, .11, 1.3, 5200)*.7)).pon(D[1] - .10, zum(.12, 3800, 1400, .4)).pon(D[1], tapita(1.6, 3)).pon(V - .02, aus(.45, 9)).pon(V + .02, molinete(A - V - .02, .85, 7, 2)).pon(A, ef.mix(ef.golpe_seco(420, 200, .07, 1.0, 3800)*.80, chapa(.8, 8))).pon(A + .06, mm(.24, (116, 140, 150), .26, 6))
def s_volador(P):
    L, R, A = (gc_(n) for n in ('LANZA_E', 'REBOTA', 'AGARRA')); G = gc_('G_VOL'); P.pon(.10, capa(.24, .5, 3)).pon(.44, aire_gira(.36, .9, 1, 4)).pon(.60, pisoton(.5, 4)).pon(L - .06, ja(1.05, 165, .26, 5)).pon(L - .02, zum(.20, 500, 3400, 1.1, sem=5)).pon(L, ronda(A - L, .85)).pon(L, gong(.20, 260, 1.1, 3.5))
    for i, g in enumerate(G): P.pon(g, ef.mix(gong(.85, 250 - 40*i, 1.2, 4), acero(.45, 3000, 4 + i, .7, 7)))
    P.pon(R, zum(.24, 1800, 700, .4)).pon(A + .02, gong(.75, 176, 1.3, 3.8)).pon(A + .04, pisoton(.5, 7)).pon(2.10, mm(.24, (118, 140, 132), .28, 5))
def s_testudo(P):
    g = gc_('G_TES'); P.pon(.30, capa(.20, .4, 3)).pon(.42, pisoton(.8, 4)).pon(.44, gong(.42, 150, 1.0, 4.5)).pon(.55, acorde_coro(('D4', 'A4', 'D5'), 1.9, .55)).pon(.58, estrellitas(8, .55, 3, .05))
    for i, t in enumerate((1.05, 1.42, 1.66, 2.02)): P.pon(t, ef.mix(campanita(frec(nota(('A5', 'D6', 'F#6', 'A6')[i])), .7)*.34, gong(.22, 300 + 30*i, .5, 7)))
    n = N_(.56); t = np.arange(n)/SR; P.pon(g - .56, paso_bajo(ruido(n, 5), 260)*np.linspace(.1, 1, n)**2*.95).pon(g - .55, platillo_inverso(.55, .5)*.55).pon(g - .30, dice(.32, [(0, 90), (1, 150)], [(0, 'n'), (.6, 'o'), (1, 'a')], [(0, 0), (.9, 1), (1, .8)], v=.55, sem=4, ronco=.9))
    P.pon(g, ef.mix(bum(1.25, 80, 4), gong(.9, 128, 2.0, 2.6), cuerno(('D3', 'A3', 'D4', 'F#4'), 1.0, .55))).pon(g + .01, au(1.25, 164, .62, 7)).pon(g + .22, aus(.45, 11)).pon(3.45, chapa(.4, 7))
ESCALA_C = ('D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'F#5')
def s_canto(P):
    K = gc_('PRENDE'); g = gc_('G_CAN'); B = gc_('BARRE_T'); P.pon(.12, clanc(.45, 540)).pon(.40, toc(.6, 140, 3)).pon(.70, resopla(.30, .5, 118, 3))
    for i, t in enumerate(K): f = frec(nota(ESCALA_C[i])); P.pon(t, ef.mix(prende(.55 + .05*i, 3 + i), ef.metalico(f, 1.4, (1, 2.0, 3.01, 4.2), 3.0)*(.20 + .012*i), metal(f/2, .30, .7)*(.12 + .02*i))).pon(t + .02, coc(.14 + .03*i, 210 + 9*i, 5 + i))
    P.pon(K[0], llama(5.35 - K[0], .55, 3)); P.pon(3.10, resopla(.0)).pon(3.16, dice(.52, [(0, 92), (1, 176)], [(0, 'o'), (1, 'a')], [(0, 0), (.6, .6), (.95, 1), (1, 0)], v=.42, sem=9, aire=1.6)).pon(g - .55, platillo_inverso(.55, .6)*.7)
    P.pon(g, kikiriki(1.10, 318, 1.10)).pon(g + .02, ef.mix(cuerno(('D3', 'A3', 'D4', 'F#4'), 1.6, .62), acorde_coro(('D4', 'F#4', 'A4', 'D5'), 2.4, .60), tambor(.9, 73), crash(.7)[:N_(1.8)]*.45, bum(.55, 82, 6)))
    P.pon(B[0], rayo(B[1] - B[0] + .10, .85)).pon(4.60, tambor(.55, 73)).pon(5.06, tambor(.55, 98)); [P.pon(B[0] + .30*i, tierra(.18, .7, 4 + i)) for i in range(4)]
    P.pon(5.42, apaga(.95, 4)).pon(5.60, resopla(.55, .55, 116, 8))
def s_furia(P):
    G = gc_('G_FUR');
    for i, g in enumerate(G[:3]): P.pon(g - .08, zum(.10, 700, 2300, .4, sem=i)).pon(g, ef.mix(gong(.70 + .16*i, 178 - 10*i, .9, 4.6), ef.golpe_seco(900, 380, .05, 1.2, 5200)*.4)).pon(g + .02, ja(.40 + .12*i, 140 + 10*i, .13, 4 + i, 'u'))
    g = G[3]; P.pon(g - .22, dice(.22, [(0, 96), (1, 150)], [(0, 'n'), (1, 'o')], [(0, 0), (.9, 1), (1, .8)], v=.5, sem=5, ronco=.9)).pon(g, ef.mix(bum(.95, 86, 5), prende(1.2, 6), cuerno(('D3', 'G#3', 'D4'), .9, .5))).pon(g, dice(.95, [(0, 190), (.12, 300), (.6, 282), (1, 170)], [(0, 'a'), (.7, 'a'), (1, 'o')], ((0, 0), (.04, 1), (.75, .9), (1, 0)), v=1.25, sem=8, ronco=1.2, vib=.02, vib_hz=23)).pon(g + .02, llama(1.25, .9, 4)).pon(2.42, apaga(.5, 5))

def s_impacto(P): P.pon(.015, ef.mix(gong(.95, 186, .9, 4.6), acero(.3, 2500, 3, .5, 9))).pon(.04, uf(.80, 150, 4, .20)).pon(.16, chapa(.7, 5)).pon(.36, paso_(.5, 6))
def s_fuerte(P):
    P.pon(.015, ef.mix(bum(.75, 92, 3)[:N_(.9)], gong(.7, 150, 1.2, 3.6))).pon(.04, cocoroco(1, 1.0, 300, .09, 5)).pon(.10, zum(.30, 900, 380, .5)).pon(.49, ef.mix(pisoton(1.2, 4), clanc(.5, 360), chapa(1.3, 6)))
    n = N_(1.62); t = np.arange(n)/SR; u = t/1.62; w = 14*(1 - u)**1.2 + .8; P.pon(.14, (paso_banda(ruido(n, 7), 900, 3600)*.10 + np.sin(TAU*np.cumsum(620 + 24*np.sin(TAU*np.cumsum(w)/SR))/SR)*.10 + np.sin(TAU*np.cumsum(1435 + 60*np.sin(TAU*np.cumsum(w)/SR))/SR)*.05)*(.35 + .65*np.abs(np.sin(math.pi*np.cumsum(w)/SR)))*(1 - .55*u))                  # el casco girando como un trompo
    P.pon(.78, pios(5, .85, .24, 4, 2900)).pon(1.79, ef.mix(ef.golpe_seco(640, 300, .06, 1.2, 5200)*.75, clanc(.35, 470))).pon(1.98, uf(.35, 140, 6, .30)).pon(2.12, capa(.22, .4, 4)).pon(2.30, paso_(.6, 7)).pon(2.62, ejem(.40))
def s_aturdido(P): P.pon(.05, dice(.95, [(0, 118), (.35, 158), (.7, 110), (1, 132)], [(0, 'u'), (.5, 'o'), (1, 'u')], [(0, 0), (.2, 1), (.8, .8), (1, 0)], vib=.05, vib_hz=3.4, v=.42, sem=4)).pon(1.35, dice(.70, [(0, 128), (.4, 104), (1, 122)], [(0, 'o'), (1, 'u')], [(0, 0), (.25, .9), (1, 0)], vib=.05, v=.30, sem=6)); [P.pon((.30*i + .10) % 2.4, pio(.14 + .04*(i % 2), 2600 + 170*(i % 3), 3 + i)) for i in range(8)]; P.pon(.60, chapa(.2, 4)).pon(1.75, chapa(.2, 5))
def s_victoria(P):
    for i in range(3): t = .66 + .42*i; P.pon(t - .10, zum(.14, 500, 1500, .35, sem=i)).pon(t, au(.80 + .08*i, 150 + 10*i, .28, 4 + i)).pon(t + .09, aus(.62, 3 + i)).pon(t + .01, tambor(.45, 73)).pon(.88 + .42*i, toc(.40, 150, 5 + i))
    P.pon(2.18, plumas(.34, .7, 4, (160, 800))).pon(2.56, kikiriki(.80, 330, .55, 70)).pon(2.58, cuerno(('D4', 'F#4', 'A4'), 1.0, .42)).pon(3.20, pios(8, .7, .34, 6)).pon(3.86, resopla(.26, .5)).pon(4.12, mm(.36, (118, 146, 120), .30, 7))
def s_muerte(P):
    P.pon(.015, ef.mix(bum(.7, 90, 3)[:N_(.9)], gong(.8, 142, 1.4, 3.0))).pon(.05, uf(1.0, 160, 4, .36)).pon(.62, chapa(.7, 4)).pon(.79, toc(.75, 138, 5)).pon(1.02, resopla(.45, .55, 112, 6)).pon(1.35, pisoton(.8, 6)).pon(1.36, chapa(.8, 7)).pon(1.80, gong(.80, 164, 1.6, 2.8)).pon(1.92, rueda(0, 13, 820, .42, .12, .03, 5))
    P.pon(2.10, ef.golpe_seco(190, 80, .12, .8, 1500)*.55).pon(2.35, au(.42, 118, .55, 8, .4)).pon(2.62, metal(frec(nota('A3')), .9, .55)*.16).pon(3.05, resopla(.55, .60, 108, 9)).pon(3.30, metal(frec(nota('D4')), 1.7, .6)*.18).pon(3.44, ef.mix(pisoton(1.2, 8), clanc(.55, 340), chapa(1.3, 9), capa(.35, .6, 4))).pon(3.62, ef.mix(ef.golpe_seco(540, 260, .08, .9, 3800)*.62, retarda(ef.golpe_seco(500, 240, .06, .8, 3400)*.34, .14), retarda(ef.golpe_seco(480, 230, .05, .8, 3200)*.18, .23)))
    P.pon(4.18, plumas(.30, .4, 6)).pon(4.30, metal(frec(nota('F#4')), 1.2, .55)*.13).pon(4.62, resopla(.26, .5, 100, 11)).pon(5.075, clanc(.80, 400)).pon(5.09, chapa(.5, 9))
def s_derrotado(P): P.pon(.30, resopla(.16, .9, 96, 4)).pon(1.10, pio(.12, 2000, 5)).pon(2.05, chillido([(0, 2300), (.3, 2600), (1, 1500)], .24, aire=.1, sem=6), .16).pon(2.70, pio(.10, 1900, 7))
def s_aparecer(P):
    g = gc_('G_APA'); P.pon(0, pisoton(.7, 3)).pon(.03, zum(.18, 300, 900, .5))
    for i, t in enumerate((.42, .78, 1.10)): P.pon(t + .02, ef.mix(ef.golpe_seco(420 - 30*i, 170, .10, .9, 3000)*(.55 + .2*i), cascara(.45 + .25*i, 3 + i, 5 + 2*i))).pon(t + .10, coc(.24 + .1*i, 190, 4 + i))
    P.pon(g - .30, platillo_inverso(.30, .4)*.5).pon(g, ef.mix(bum(1.0, 96, 5), cascara(1.4, 8, 14), cuerno(('D3', 'A3', 'D4', 'F#4'), 1.1, .5))).pon(1.60, kikiriki(.78, 335, .42, 80)).pon(1.62, plumas(.34, .9, 5, (160, 800))).pon(1.86, pisoton(1.0, 7)).pon(1.88, chapa(1.2, 8)); [P.pon(t, cascara(.35, 10 + i, 3)) for i, t in enumerate((2.02, 2.14, 2.30))]; P.pon(2.50, chapa(.8, 9)).pon(2.52, plumas(.24, .5, 6)).pon(2.62, cascara(.7, 14, 6)).pon(2.95, mm(.22, (120, 140, 118), .22, 5))


SONIDOS = dict(Idle=s_idle, Guardia=s_guardia, Caminar=s_caminar, Correr=s_correr, Avanzar=s_avanzar, Revista=s_revista, Lustrar=s_lustrar, Dibujo=s_dibujo, Maiz=s_maiz, Escarbar=s_escarbar, Recluta=s_recluta, Siesta=s_siesta, Ejercicio=s_ejercicio, Alerta=s_alerta, Descansar=s_descansar, Estocada=s_estocada, Barrido=s_barrido, Escudazo=s_escudazo, Doble=s_doble,
               Patada=s_patada, Espolonazo=s_espolonazo, Falange=s_falange, Lluvia=s_lluvia, Jabalina=s_jabalina, Escudo_volador=s_volador, Testudo=s_testudo, Canto=s_canto, Furia=s_furia, Impacto=s_impacto, Impacto_fuerte=s_fuerte, Aturdido=s_aturdido, Victoria=s_victoria, Muerte=s_muerte, Derrotado=s_derrotado, Aparecer=s_aparecer)
BUCLES = ('Idle', 'Guardia', 'Caminar', 'Correr', 'Avanzar', 'Aturdido', 'Derrotado')
SECO = ('Idle', 'Guardia', 'Caminar', 'Correr', 'Avanzar', 'Derrotado')
GANA = dict(Idle=1.35, Guardia=2.6, Caminar=1.55, Escarbar=1.5, Lustrar=1.25, Maiz=1.15, Furia=.86, Patada=.90, Falange=.92, Revista=1.15, Recluta=1.15)                                                # que ninguna quede perdida ni tape a las otras
COLA = dict(Canto=.9, Testudo=.7, Patada=.4, Falange=.4, Furia=.4, Victoria=.5, Muerte=.8, Aparecer=.4)                                # segundos que sigue sonando después de la animación

def duraciones():
    """Los segundos de cada animación, sin armar el modelo."""
    import re, gallo_espartano_pelea as K
    t = open(os.path.join(AQUI, 'gallo_espartano_clips.py'), encoding='utf8').read(); return {n.replace('_loop', ''): float(eval(T, {**vars(K), **vars(gc), 'K': K})) for n, T in re.findall(r"\('(\w+)', ((?:K\.)?T_\w+), ", t)}
def hacer(n, D, reloj=lambda t: t):
    P = Pista(D[n] + COLA.get(n, 0), n in BUCLES, reloj); SONIDOS[n](P); P.x *= GANA.get(n, 1); x = P.x if n in SECO else SALA(P.x, .20 if n not in ('Canto', 'Testudo', 'Falange', 'Muerte') else .30)[:len(P.x)]
    if n not in BUCLES: k = N_(.10); x = x.copy(); x[-k:] *= np.linspace(1, 0, k)**1.5
    return np.tanh(x*1.05)*.92 if np.abs(x).max() > .80 else x

# ------------------------------------------------------------------ los del juego
def para_el_juego(solo=None):
    """juego/audio/efectos/gallo_*.ogg. Los relojes son los de plan y dura_aviso en juego3d/combate/gallo_espartano.gd."""
    from sonidos_juego import golpe_en, preparado, a, corto, guarda
    import gallo_espartano_pelea as K
    D = duraciones(); h = lambda n, r=lambda t: t: (lambda: hacer(n, D, r)); G = .506
    duele = lambda sem, f: (lambda: corto(.42, (0, ef.golpe_seco(230, 80, .10, 1.1, 3400), .45), (.005, gong(.30, 205 + 9*sem, .4, 7, sem), .7), (.02, uf(1.0, f, sem, .22), 1.0), (.10, chapa(.5, sem), .7)))
    guarda({'gallo_estocada': (h('Estocada', golpe_en(K.G_EST, G)), 'golpe'), 'gallo_barrido': (h('Barrido', golpe_en(K.G_BAR, G)), 'golpe'),
            'gallo_escudazo': (h('Escudazo', preparado(0, .32, .34)), 'ataque'), 'gallo_doble': (h('Doble', preparado(0, .28, .42)), 'ataque'), 'gallo_patada': (h('Patada', preparado(.72, 1.02, .44)), 'ataque'),
            'gallo_espolonazo': (h('Espolonazo', preparado(.34, .62, .50)), 'ataque'), 'gallo_falange': (h('Falange', preparado(.58, 1.04, .62)), 'ataque'), 'gallo_lluvia': (h('Lluvia'), 'ataque'),
            'gallo_jabalina': (h('Jabalina', preparado(.10, .66, .60)), 'ataque'), 'gallo_volador': (h('Escudo_volador', preparado(0, .50, .55)), 'ataque'), 'gallo_testudo': (h('Testudo'), 'ataque'),
            'gallo_canto': (h('Canto'), 'grande'), 'gallo_furia': (h('Furia'), 'grande'),
            'gallo_alerta': (h('Alerta', a(1.2)), 'sorpresa'), 'gallo_aparece': (h('Aparecer', a(1.15)), 'entrada'), 'gallo_victoria': (h('Victoria'), 'gana'), 'gallo_descansa': (h('Descansar'), 'burla'), 'gallo_muere': (h('Muerte', a(1.10)), 'muere'),
            **{'gallo_' + k: (h(n), 'gracia') for k, n in (('revista', 'Revista'), ('lustra', 'Lustrar'), ('escarba', 'Escarbar'), ('maiz', 'Maiz'), ('recluta', 'Recluta'), ('ejercicio', 'Ejercicio'), ('dibujo', 'Dibujo'), ('siesta', 'Siesta'))},
            'gallo_herido_1': (duele(4, 150), 'herido'), 'gallo_herido_2': (duele(5, 136), 'herido'), 'gallo_herido_3': (duele(6, 164), 'herido'),
            'gallo_tapa': (lambda: corto(.55, (0, gong(.9, 196, .8, 5.0, 3), .9), (0, acero(.4, 2500, 3, .5, 9), .7), (0, ef.golpe_seco(240, 90, .08, 1.0, 3400), .6)), 'tropa'),
            'gallo_paso': (lambda: corto(.62, (0, paso_(1.0, 6, 1.2), .9), (.16, chapa(.7, 12), .8), (.36, paso_(1.0, 7, 1.2), .9), (.52, chapa(.7, 13), .7)), 'paso')}, solo)

if __name__ == '__main__':
    if sys.argv[1] == '--juego': para_el_juego(sys.argv[2:]); sys.exit()
    sal = sys.argv[1]; os.makedirs(sal, exist_ok=True); D = duraciones()
    for n in (sys.argv[2:] or SONIDOS): x = hacer(n, D); escribir(x, os.path.join(sal, n + '.wav')); print(f'{n:16s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}')
