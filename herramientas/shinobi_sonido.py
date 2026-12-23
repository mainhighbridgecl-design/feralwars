"""Sonido de los videos del Sapo ninja: filos, humo, croacs, el grillo maestro y una música propia de ninja (tambores grandes, cuerdas punteadas y flauta de bambú).

Usa la caja de sonidos de ardilla_sonido.py. Los segundos de cada golpe salen de T_ (shinobi_ataques.py), así que si cambia un ataque el sonido lo sigue.
Lo usa shinobi_video.py junta. Escuchar uno solo: python3 herramientas/shinobi_sonido.py Triple_corte salida.wav
"""
import json, math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from sapo_sonido import croac, llanto

# ------------------------------------------------------------------------------ sus ruidos
def une_(*q):
    """(sonido, segundo, volumen) en una sola pista."""
    y = np.zeros(int(max(t + len(x)/SR for x, t, _ in q)*SR) + 1)
    for x, t, v in q: a = int(t*SR); y[a:a + len(x)] += x*v
    return pico(y)
def filo(alto=1.0, seg=.24): return pico(mix(soplido(seg, 900*alto, 6200*alto, .7, .45)*.9, metalico(2900*alto, seg*1.5, (1, 1.48, 2.21, 3.1), 9)*.22))          # una hoja que corta el aire
def acero(f=1750, seg=.7): return pico(mix(metalico(f, seg, (1, 1.34, 1.79, 2.43, 3.17), 6)*.8, golpe_seco(420, 180, .07, .9, 6000)*.7))          # acero contra algo duro
def corte(): return pico(mix(filo(1.15, .20)*.7, cachetada()*.8, golpe_seco(210, 70, .20, .6, 2600)*.9, metalico(2300, .35, (1, 1.5, 2.3), 10)*.25))
def gira(seg, hz=9.0, f=700):
    """La estrella girando: el viento late con cada punta que pasa."""
    n, t = T(seg); a = (.25 + .75*np.abs(np.sin(np.pi*hz*t))**3); x = paso_banda(ruido(n, 7), f*.6, f*4.2) + .10*np.sin(2*np.pi*1850*t)*np.abs(np.sin(np.pi*hz*t)); return pico(x*a*np.minimum(t/.06, 1)*np.minimum((seg - t)/.10, 1).clip(0, 1))
def puf(): return pico(mix(pop(180, .10)*.9, golpe_seco(120, 55, .22, .8, 900)*.8, soplido(.55, 2600, 380, .7, .12)*.7))          # bomba de humo
def dardo_(): return pico(mix(soplido(.13, 2400, 7000, .7, .4)*.8, metalico(4200, .16, (1, 1.6), 16)*.3))
def clava(): return pico(mix(madera(880, .09)*.7, golpe_seco(300, 130, .06, .8, 5000)*.8, metalico(2600, .22, (1, 1.7, 2.6), 14)*.2))
def explota(): return pico(mix(pum(130, 30, .95, 2200)*1.0, soplido(1.25, 3600, 160, .9, .05)*.9, crepitar(1.0, 500, .9)*.35, golpe_seco(70, 28, .8, .5, 500)*.9))
def cri(n=3, f=4300):
    """El grillo: cada «cri» son pulsitos muy juntos."""
    y = []
    for k in range(n): m, t = T(.085); y += [np.sin(2*np.pi*(f + 60*k)*t)*(.5 + .5*np.sign(np.sin(2*np.pi*62*t)))*np.sin(np.pi*t/.085), np.zeros(int(.045*SR))]
    return pico(np.concatenate(y))
def reta(n=6): r = np.random.default_rng(3); return pico(np.concatenate([np.concatenate([cri(1 + int(r.integers(0, 2)), 3600 + 260*int(r.integers(0, 5))), np.zeros(int(r.uniform(.01, .07)*SR))]) for _ in range(n)]))
def grito(f=300, seg=.20): return pico(voz(f*1.1, f*.72, seg, 'aa', ronco=.65))          # ¡ja!
def gruñon(): return croac(135, .20)
def babea(): return pico(mix(glup()*.8, np.concatenate([np.zeros(int(.16*SR)), pop(150, .12)*.5])))
def mastica(n=5): return pico(np.concatenate([np.concatenate([mix(cronch()*.8, pop(190, .06)*.4), np.zeros(int(.13*SR))]) for _ in range(n)]))
def lengua_(seg=.16): return pico(mix(boing(300, 1300, seg), soplido(seg, 700, 3600, .7, .5)*.5))
def splat(): return pico(mix(cachetada()*.7, pop(240, .09)*.8, golpe_seco(150, 70, .12, .5, 900)*.6))
def sube_tono(seg, a=170, b=620): return tobogan(a, b, seg, .015, 11, 1.4)
def corazon(): return pico(mix(marimba(frec(nota('E6')), .3), np.concatenate([np.zeros(int(.09*SR)), marimba(frec(nota('A6')), .4)])))
def gong(f=98): n, t = T(2.6); return pico(sum(np.sin(2*np.pi*f*k*t*(1 + .002*np.sin(2*np.pi*3*t)) + k)*np.exp(-t/(1.5/k**.6))/k**.5 for k in (1, 1.52, 2.03, 2.71, 3.48, 4.9, 6.3))*np.minimum(t/.012, 1))
def campanita(q='A6'): return campana(frec(nota(q)), .6, .7)

def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    h = T_.get(clip, []); h = [h] if isinstance(h, (int, float)) else list(h)
    pega = lambda t, v=.8, x=0.0: (p(corte(), t, v, x), p(madera(420, .16), t + .005, v*.5, x), p(pum(150, 55, .24), t, v*.65, x))
    vuela = lambda t, v=.35: (p(tobogan(520, 1300, .42), t + .04, v*.35, .3), p(pum(120, 50, .22, 800), t + .62, v, .4), p(madera(500, .14), t + .64, v*.8, .4))
    paso = lambda t, v=.22: p(paso_(0, 150), t, v)
    salta = lambda t, v=.30: (p(boing(210, 620, .16), t, v*.8), p(fuu(.24, 500, 2400), t, v))
    cae = lambda t, v=.5: (p(paso_(0, 120), t, v), p(pum(110, 48, .20, 700), t, v*.7))
    if clip == 'Idle_loop': p(cri(3), 1.1, .07, .1, .3); p(gruñon(), 1.9, .20); p(cri(2), 2.6, .05, .1, .3)
    elif clip == 'Te_vio': p(une_((metal(frec(nota('A5')), .10, .9) if False else tin(1760, .3), 0, .5), (tin(2349, .5), .07, .6)), .22, .30, 0, .3); p(croac(330, .16), .24, .50); p(boing(240, 700, .16), .24, .30); p(filo(1.2), .60, .35, .2); p(acero(2500, .5), .87, .40, 0, .3); p(paso_(0, 130), 1.02, .45); p(brillitos(('A6', 'E7'), .05), 1.12, .16, -.3, .4); p(gong(110), .24, .16, 0, .5)
    elif clip == 'Triple_corte': paso(.30); p(filo(.95), h[0] - .10, .45, -.2); pega(h[0], .55); p(grito(330, .13), h[0] - .03, .30); p(filo(1.1), h[1] - .10, .5, .2); pega(h[1], .65); p(grito(300, .13), h[1] - .03, .32); salta(1.10); p(gira(.34, 12, 900), 1.12, .30); p(grito(250, .28), h[2] - .10, .5); pega(h[2], 1.0); p(acero(1500, .9), h[2], .35, 0, .3); vuela(h[2]); cae(2.05, .25)
    elif clip == 'Corte_fantasma': p(acero(2600, .3), .22, .22, 0, .3); p(sube_tono(.5, 140, 420), .18, .10); p(pico(paso_banda(ruido(int(.10*SR)), 3000, 9000)), .70, .5); p(filo(.8, .34), .68, .75, -.3); p(fuu(.35, 5200, 700, .15), .72, .45, .4); p(campanita('E6'), 1.0, .10, .2, .6); [(p(filo(1.0 + .15*i, .16), a - .03, .5, (-.3, .3, 0)[i]), p(corte(), a, .55 + .2*i, (-.2, .2, 0)[i])) for i, a in enumerate(h)]; pega(h[2], .8); p(acero(1650, .9), h[2], .35, 0, .3); vuela(h[2]); p(grito(230, .2), 1.86, .25); p(tin(2700, .3), 2.30, .22)
    elif clip == 'Caida_del_cielo': salta(.30, .45); p(sube_tono(.40, 300, 1200), .32, .10); p(puf(), .72, .60, .1, .3); [p(paso_bajo(pico(golpe_seco(80, 50, .12, .3, 400)), 300), .95 + .22*k, .35) for k in range(3)]; p(tobogan(2100, 420, h[0] - 1.20, .01), 1.20, .12, 0, .3); p(gira(.50, 14, 800), h[0] - .50, .45); p(grito(260, .24), h[0] - .20, .55); pega(h[0], 1.0); p(explota(), h[0], .62); p(acero(1200, 1.1), h[0], .40, 0, .4); p(crepitar(.6, 400, .8), h[0] + .05, .25); p(filo(.9), 2.62, .30); cae(3.0, .3)
    elif clip == 'Estrella_bumeran': p(filo(.8, .30), .40, .3); p(grito(290, .18), .74, .42); p(fuu(.3, 500, 4200, .3), .74, .6); p(gira(.95, 12, 760), .80, .42, .35); pega(h[0], .75, .2); p(acero(1900, .5), h[0], .3, .2, .3); p(gira(.72, 14, 860), 1.30, .42, .2); pega(h[1], 1.0); vuela(h[1]); p(cachetada(), 2.02, .55); p(acero(2300, .5), 2.02, .32, 0, .3); p(fuu(.3, 1600, 500), 2.04, .3); [p(pop(500 + 90*k, .05), 2.12 + .08*k, .15) for k in range(3)]; p(campanita('A6'), 2.62, .14, 0, .4)
    elif clip == 'Rueda_de_cuchillas': p(estira(.36, 120, 330), .20, .16); p(gira(1.30, 15, 650), .55, .55); p(crepitar(1.05, 700, 1.0), .66, .30); [(p(corte(), a, .7, .2*(i - 1)), p(acero(1700 + 260*i, .5), a, .35)) for i, a in enumerate(h)]; pega(h[1], .85); vuela(h[1], .4); p(pico(paso_banda(ruido(int(.45*SR)), 900, 3600)*np.linspace(1, .1, int(.45*SR))), 1.50, .30); cae(1.74, .45); p(tobogan(430, 520, 1.45, .16, 1.6), 1.95, .09); [p(pajaro(k % 3), 2.05 + .20*k, .10, .5*math.sin(k*2)) for k in range(6)]; p(croac(240, .30), 2.35, .22)
    elif clip == 'Torbellino': p(filo(.8, .30), .30, .35); p(gira(1.10, 9, 620), .58, .62); p(fuu(1.0, 400, 1500, .5), .60, .35); [pega(a, .62, (0, .5, -.5, 0)[i]) for i, a in enumerate(h[:3])]; [vuela(a, .28) for a in h[:3]]; p(grito(280, .20), .62, .35); p(grito(240, .24), 1.56, .45); p(acero(1300, .9), 1.70, .5, 0, .3); p(pum(110, 40, .45), 1.70, .8); p(crepitar(.3, 500, .9), 1.70, .3)
    elif clip == 'Lluvia_de_shurikens': salta(.28, .42); [p(dardo_(), .72 + .045*k, .42, (-.3, .3)[k % 2]) for k in range(8)]; p(grito(320, .22), .70, .35); [(p(clava(), a, .55, .25*(-1)**i), p(tin(2400 + 170*i, .3), a, .10)) for i, a in enumerate(h)]; [p(clava(), h[-1] + .04*k + .03, .28, .4*(-1)**k) for k in range(5)]; cae(1.12, .5); p(cachetada(), 1.75, .25); p(cachetada(), 1.90, .25); p(campanita('C7'), 2.05, .10, 0, .4)
    elif clip == 'Kunai_explosivo': p(filo(1.2, .16), .32, .3); p(dardo_(), .60, .55); p(clava(), .74, .60); n = int((h[0] - .78)*SR); p(crepitar((h[0] - .78), 2600, 1.0), .76, .30); [p(madera(1500, .04), .86 + .16*k, .18) for k in range(5)]; [paso(1.0 + .19*k, .25) for k in range(4)]; p(explota(), h[0], 1.0, 0, .3); p(gong(74), h[0], .30, 0, .4); vuela(h[0] + .3, .4); p(campanita('E6'), 2.36, .14, 0, .5)
    elif clip == 'Emboscada': p(tin(1900, .1), .18, .2); p(puf(), .44, .8, 0, .3); [p(cri(1), .62, .05)]; p(puf(), .94, .55, .4, .3); p(filo(1.1, .18), h[0] - .10, .5, .3); p(grito(260, .2), h[0] - .04, .45); pega(h[0], 1.0, .2); p(acero(1800, .6), h[0], .35, .2, .3); vuela(h[0]); p(puf(), 1.82, .5, .4, .3); p(puf(), 2.14, .65, 0, .3); p(paso_(0, 140), 2.26, .3); p(campanita('A6'), 2.55, .10, 0, .4)
    elif clip == 'Clones_de_sombra': [p(cachetada(), a, .16) for a in (.22, .40, .58)]; p(gong(130), .74, .22, 0, .5); [p(puf(), .90 + .03*k, .55, (-.6, 0, .6)[k], .3) for k in range(3)]; [(p(fuu(.22, 600, 3000), a - .16, .32, (-.5, 0, .5)[i]), p(grito(340 + 40*i, .12), a - .05, .28, (-.4, 0, .4)[i]), pega(a, .62, (-.3, 0, .3)[i]), p(puf(), a + .10, .30, (-.3, 0, .3)[i])) for i, a in enumerate(h[:3])]; p(grito(230, .26), h[3] - .12, .5); salta(h[3] - .34, .3); pega(h[3], 1.0); p(acero(1450, .9), h[3], .35, 0, .3); vuela(h[3])
    elif clip == 'Sustitucion': p(fuu(.16, 700, 2600), .02, .3, .3); p(coco(), .16, .9); p(puf(), .26, .65, 0, .3); [p(madera(520 - 40*k, .12), .46 + .16*k, .30 - .08*k) for k in range(3)]; p(croac(420, .10), .64, .18); p(puf(), .96, .45, 0, .3); p(tobogan(1900, 520, .30, .01), 1.0, .12); p(grito(260, .22), h[0] - .16, .5); pega(h[0], 1.0); p(coco(), h[0], .3); vuela(h[0]); cae(1.86, .3)
    elif clip == 'Patada_giratoria': p(fuu(.26, 500, 3000, .7), h[0] - .20, .5, -.3); p(grito(340, .12), h[0] - .05, .3); p(cachetada(), h[0], .8); p(pum(170, 65, .22), h[0], .7); p(fuu(.28, 500, 3600, .7), h[1] - .22, .6, .3); p(grito(250, .24), h[1] - .08, .5); p(cachetada(), h[1], 1.0); p(pum(150, 42, .45), h[1], 1.0); p(acero(1200, .4), h[1], .15, 0, .3); vuela(h[1]); cae(1.12, .4)
    elif clip == 'Bloqueo_estrella': p(filo(.8, .22), .14, .4); p(fuu(.26, 500, 1800), .30, .3, .4); p(acero(1950, 1.0), h[0], .9, 0, .35); p(acero(2650, .8), h[0] + .01, .4, 0, .35); p(crepitar(.18, 900, 1.0), h[0], .3); p(pum(150, 60, .2), h[0], .5); p(grito(250, .22), 1.0, .5); p(filo(.9, .26), .98, .5); pega(1.10, 1.0); p(acero(1300, .8), 1.10, .4, 0, .3); vuela(1.10)
    elif clip == 'Lenguetazo': p(babea(), .30, .3); p(lengua_(.20), h[0] - .10, .7); p(splat(), h[0], .8, .3); p(estira(.30, 330, 140), .80, .26); p(tobogan(500, 1300, .24, .0), .86, .12); p(coco(), h[1], 1.0); pega(h[1], .85); vuela(h[1]); [p(pajaro(k % 3), 1.45 + .18*k, .08, .4*math.sin(k*2)) for k in range(4)]; p(babea(), 1.95, .4); p(croac(260, .14), 2.20, .3); p(rebote(), 1.75, .25)
    elif clip == 'Niebla_venenosa': p(cachetada(), .28, .15); p(aspira(.62, 260, 520), .30, .35); p(pico(paso_bajo(ruido(int(1.15*SR), 5), 2200)*np.interp(np.arange(int(1.15*SR))/SR, [0, .08, .9, 1.15], [0, 1, .8, 0])), 1.0, .55); [p(pop(260 + 40*(k % 4), .08), 1.05 + .11*k, .22, .3*math.sin(k*3)) for k in range(10)]; [p(voz(300 - 20*k, 220, .12, 'ue', ronco=.8), a, .16, .4) for k, a in enumerate((1.50, 1.80, 2.08))]; p(tobogan(700, 260, .35, .05), 2.32, .10, .3); cae(2.70, .3); p(croac(120, .34), 2.61, .60); p(cachetada(), 2.86, .22); p(cri(2, 4700), 2.95, .10, .1, .3)
    elif clip == 'Croac_sonico': p(aspira(.60, 200, 420), .22, .40); p(estira(.42, 120, 300), .52, .18); y = np.concatenate([croac(118 - 4*(k % 2), .14) for k in range(5)]); p(mix(y, pum(90, 40, .70)*.8), h[0], 1.0, 0, .45); p(croac(82, .66), h[0], .75, 0, .4); p(soplido(.75, 900, 3000, .9, .2), h[0], .42, .3); p(gong(82), h[0], .24, 0, .5); vuela(1.50); p(voz(520, 300, .22, 'oa', ronco=.7), 2.06, .28); p(voz(500, 280, .20, 'oa', ronco=.7), 2.34, .24); p(cri(3), 2.55, .09, .1, .3)
    elif clip == 'Invocacion': p(filo(1.3, .12), .28, .15); [p(cachetada(), a, .18) for a in (.42, .60, .78)]; p(cachetada(), 1.18, .8); p(pum(110, 40, .5), 1.18, .7); p(gong(65), 1.18, .45, 0, .5); p(sube_tono(.76, 90, 260), 1.20, .16); p(crepitar(.75, 900, .9), 1.22, .20); p(tobogan(900, 160, .40, .0), 1.58, .22); p(fuu(.40, 2400, 260, .7), 1.58, .5); p(explota(), h[0], 1.0, 0, .3); p(pum(70, 26, 1.0, 500), h[0], 1.0); p(croac(58, 1.0), 2.55, .60, 0, .5); p(puf(), 3.16, .8, 0, .4); p(cachetada(), 3.72, .22); p(cachetada(), 3.86, .22); p(cri(3), 4.05, .08, .1, .3)
    elif clip == 'Victoria': [p(cachetada(), a, .15) for a in (.12, .26)]; salta(.36, .35); p(gira(.45, 7, 700), .42, .2); p(puf(), .98, .75, 0, .3); p(gong(110), .98, .30, 0, .5); p(tada(), 1.10, .42, 0, .3); p(tin(3100, .6), 1.93, .28, -.2, .4); [p(cachetada()*.6 + 0, 2.42 + .24*k, .10, .1) for k in range(6)]; [p(cri(2, 4500), 2.45 + .30*k, .09, .1, .3) for k in range(4)]; p(brillitos(('A5', 'C6', 'E6', 'A6')), 2.80, .28, 0, .4); [(p(boing(260 + 40*k, 640, .13), 2.97 + .25*k, .26), p(croac(330 + 30*(k % 2), .09), 3.0 + .25*k, .28)) for k in range(4)]
    # ---------------------------------------------------------------- los de la vida diaria
    elif clip == 'Espera_tentacion': p(glup(), .75, .35); p(pop(420), 1.20, .20); p(babea(), 1.45, .35); p(corazon(), 1.0, .14, .1, .4); p(estira(1.05, 150, 260), 2.0, .10); p(lengua_(.5), 1.98, .22); p(cri(2, 3900), 2.44, .16, .1, .2); p(fuu(.16, 900, 2600), 3.24, .3); p(coco(), 3.36, 1.0, 0, .3); p(madera(1050, .2), 3.36, .5); p(suelta(), 3.40, .25); p(croac(330, .26), 3.46, .42); p(llanto(.5), 3.92, .25); p(cri(4, 4100), 3.85, .10, .1, .3); p(silbido([('E6', 0, .16), ('G6', .20, .12), ('A6', .34, .26)]), 4.62, .14, -.2, .4); p(pop(500, .06), 5.31, .18)
    elif clip == 'Espera_croac': [paso(a, .10) for a in (.30, .42)]; p(pico(paso_banda(ruido(int(.55*SR)), 3500, 9000)*np.interp(np.arange(int(.55*SR))/SR, [0, .06, .4, .55], [0, 1, .9, 0])), .52, .16, 0, .2); p(cri(1, 4600), 1.05, .04, .3, .5); p(globo(.55, 240, 520), 1.55, .14); p(croac(104, .60), 2.20, 1.0, 0, .5); p(pum(100, 45, .4), 2.20, .55); p(boing(220, 700, .2), 2.26, .24); cae(2.48, .4); p(pico(cachetada()), 2.72, .25); [p(paso_bajo(croac(120, .10), 700), 3.0 + .42*k, .22) for k in range(2)]; p(reta(4), 3.02, .10, .1, .2)
    elif clip == 'Espera_medita': p(gong(98), .55, .34, 0, .6); p(campanita('A5'), 1.0, .16, 0, .6); p(campanita('E6'), 1.8, .10, .2, .6); [p(zumbido(.9, 210 + 14*k, .10), 1.95 + .62*k, .11 + .03*k, (.5, -.5, .3)[k], .1) for k in range(3)]; p(gruñon(), 3.62, .22); p(sube_tono(.5, 120, 260), 4.02, .10); p(lengua_(.12), 4.60, .7); p(splat(), 4.66, .5); p(glup(), 4.80, .5); p(boing(700, 260, .22), 5.14, .25); p(tobogan(900, 260, .24, .0), 5.13, .12); cae(5.36, .9); p(pum(100, 40, .4), 5.36, .7); [p(tin(2100 + 200*k, .3), 5.42 + .05*k, .10) for k in range(3)]; p(croac(200, .22), 6.28, .5); p(cri(2), 6.55, .08, .1, .3)
    elif clip == 'Espera_se_luce': p(filo(.8, .26), .30, .3); p(fuu(.3, 500, 3200), .90, .5); p(gira(1.45, 10, 700), .98, .22, 0, .3); p(brillitos(('E6', 'A6', 'C7')), 1.55, .22, 0, .4); p(tobogan(1700, 500, .42, .0), 2.10, .11); p(acero(1500, 1.0), 2.55, .8, .2, .3); p(clava(), 2.55, .8, .2); p(resorte(240, .8), 2.58, .22, .2); p(croac(400, .16), 2.62, .5); p(cri(3), 3.15, .08, .1, .3); [p(estira(.22, 130, 190 + 30*k), 3.95 + .27*k, .16) for k in range(2)]; p(pop(280, .12), 4.50, .6); p(acero(2300, .5), 4.52, .3, 0, .3); paso(4.75, .3); p(silbido([('A6', 0, .14), ('E6', .18, .14), ('A6', .36, .24)]), 5.05, .12, -.2, .4)
    elif clip == 'Espera_almuerzo': p(ras(.2, 900), .30, .15); p(pop(420), .80, .2); p(brillitos(('A6', 'C7', 'E7')), .98, .20, .1, .4); p(mix(aspira(.35, 300, 460), fuu(.35, 300, 900)*.3), 1.10, .16); p(cronch(), 1.72, .7); p(mastica(5), 1.86, .34); p(corazon(), 2.05, .22, 0, .4); p(cri(1, 4400), 3.40, .08, .1, .3); p(cri(3, 3700), 3.62, .13, .1, .3); p(cronch(), 4.12, .8); p(mastica(2), 4.22, .35); p(glup(), 4.74, .65); p(croac(210, .16), 4.98, .3)
    elif clip == 'Espera_camuflaje': p(hojas(.35, 14), .42, .32); p(suelta(), .72, .14); p(pico(paso_banda(ruido(int(.3*SR)), 3500, 9000)*np.hanning(int(.3*SR))), 1.30, .10); [p(pizz(frec(nota(q)), .16, .8), 2.52 + .17*k, .28) for k, q in enumerate(('A4', 'C5', 'A4', 'E4', 'F4', 'A4', 'E4', 'E4'))]; [paso(2.78 + .34*k, .14) for k in range(4)]; p(cri(5, 4100), 3.85, .14, .1, .2); p(tin(2349, .3), 4.32, .25, 0, .3); p(croac(430, .12), 4.36, .35); p(hojas(.5, 12), 5.06, .3); p(tobogan(900, 380, .4, .03), 5.10, .10); cae(5.62, .3)
    elif clip == 'Espera_jutsu_fallido': [p(cachetada(), a, .22) for a in (.44, .66, .88, 1.12)]; p(sube_tono(.9, 140, 420), .45, .08); p(gong(130), 1.34, .28, 0, .5); p(puf(), 1.36, .9, 0, .3); p(cri(1, 4300), 2.42, .12, 0, .4); p(cri(1, 4300), 2.95, .10, 0, .4); p(madera(1300, .05), 3.10, .12); [p(madera(1250, .05), 3.20 + .12*k, .12) for k in range(4)]; p(tin(2349, .2), 3.62, .2); p(tobogan(1500, 700, .20, .0), 3.76, .12); p(puf(), 3.80, .8, 0, .3); p(cri(3, 4900), 3.96, .18, 0, .2); p(croac(380, .14), 4.0, .45); p(boing(240, 560), 4.22, .2); p(corazon(), 4.52, .20, 0, .4)
    elif clip == 'Siesta_loop': p(paso_bajo(pico(mix(ronquido(), 0*ronquido())), 1500), .30, .42, 0, .25); p(tobogan(520, 260, 1.3, .03, 6), 2.10, .07, 0, .3); p(globo(.5, 300, 420), 1.2, .05)
    elif clip == 'Espera_regano': p(cri(2, 3500), .30, .16, .1, .2); p(boing(420, 900, .14), .62, .18); p(madera(900, .06), 1.02, .25); p(reta(15), 1.12, .22, .1, .15); p(croac(300, .16), 1.5, .16); p(voz(330, 260, .3, 'uu', vib=.1, ronco=.3), 2.40, .16); p(llanto(1.5), 3.05, .60, 0, .3); [p(pop(600 + 80*(k % 3), .05), 3.3 + .19*k, .10, .4*(-1)**k) for k in range(8)]; p(cri(1, 3900), 4.85, .10, .1, .3); [p(madera(620, .05), 5.32 + .4*k, .10) for k in range(3)]; p(cri(2, 4300), 5.45, .10, .1, .3); p(corazon(), 5.80, .28, 0, .4); p(croac(260, .24), 6.05, .22); p(croac(290, .24), 6.45, .22)
    elif clip == 'Caminar_loop':
        for k in range(4): p(pizz(frec(nota(('A4', 'E4', 'C5', 'E4')[k])), .18, .8), .02 + .62*k, .28); p(paso_(0, 190), .05 + .62*k, .13); p(pico(ras(.05, 2600)), .30 + .62*k, .05)
    elif clip == 'Correr_loop':
        p(pico(paso_banda(ruido(int(1.75*SR), 9), 500, 2600)*np.hanning(int(1.75*SR))**.5), .03, .22); [p(paso_(k % 2, 170), .02 + .23*k, .34, .12*(-1)**k) for k in range(8)]; p(filo(.9, .3), .10, .15)
    elif clip == 'Acechar_loop': [p(paso_(0, 120), .30 + .75*k, .14) for k in range(3)]; p(acero(3000, .5), .55, .12, .2, .4); p(paso_bajo(gruñon(), 900), 1.25, .25)
    elif clip == 'Voltereta': salta(.23, .45); p(gira(.42, 6, 700), .26, .30); cae(.70, .45); p(grito(340, .10), .24, .25)
    elif clip == 'Golpe_fuerte': p(cachetada(), 0, .9); p(pum(170, 45, .5), 0, .9); p(croac(420, .22), .04, .5); p(tobogan(480, 1500, .30, .0), .08, .13); p(tobogan(1500, 480, .36, .0), .40, .12); cae(.78, .6); p(pico(paso_banda(ruido(int(.45*SR)), 700, 3000)*np.linspace(1, .1, int(.45*SR))), .84, .36); p(gruñon(), 1.36, .4)
    elif clip == 'Aturdido_loop': [p(pajaro(k % 3), .06 + .20*k, .11, .6*math.sin(2*np.pi*.6*(.06 + .2*k)), .3) for k in range(9)]; p(tobogan(420, 520, 1.7, .13, 1.1), .02, .08); p(croac(230, .30), .7, .22)
    elif clip == 'Muerte': p(cachetada(), 0, .9); p(pum(170, 45, .5), 0, .8); p(croac(380, .30), .05, .45); [p(paso_(k % 2, 130), .30 + .18*k, .22) for k in range(3)]; p(voz(300, 210, .55, 'ae', vib=.12, ronco=.5), .78, .22); p(voz(340, 170, .75, 'oa', vib=.12, ronco=.5), 1.42, .24); p(llanto(.4), 1.95, .22); p(tobogan(520, 150, .34, .0), 2.28, .16); cae(2.62, 1.0); p(pum(95, 36, .6), 2.62, .9); p(acero(1200, .8), 2.66, .22, 0, .3); p(lengua_(.2), 2.74, .3); p(splat(), 3.06, .5, -.2); p(cri(2, 3500), 3.40, .09, 0, .5); p(triste()*.9, 3.15, .24, 0, .35); [p(boing(300, 420, .07), a, .10) for a in (4.0, 4.24)]; p(campanita('A5'), 4.36, .16, 0, .6)
def rebote(): return pico(resorte(190, .6))


# ------------------------------------------------------------------------------ música: escala de la, si, do, mi, fa
PASO = .40
TEMA = [[('A4', 0, .5), ('A4', .75, .25), ('C5', 1, .5), ('B4', 1.5, .5), ('A4', 2, .5), ('E5', 2.5, 1.4)], [('F5', 0, .5), ('E5', .5, .5), ('C5', 1, .5), ('B4', 1.5, .5), ('C5', 2, .9), ('A4', 3, .9)], [('A4', 0, .5), ('A4', .75, .25), ('C5', 1, .5), ('E5', 1.5, .5), ('F5', 2, .5), ('A5', 2.5, 1.4)], [('B5', 0, .5), ('A5', .5, .5), ('F5', 1, .5), ('E5', 1.5, .5), ('F5', 2, .4), ('E5', 2.5, 1.4)],
        [('C6', 0, .9), ('B5', 1, .5), ('A5', 1.5, .5), ('F5', 2, .5), ('E5', 2.5, .5), ('C5', 3, .9)], [('E5', 0, .5), ('F5', .5, .5), ('E5', 1, .5), ('C5', 1.5, .5), ('B4', 2, .9), ('C5', 3, .9)], [('A5', 0, .4), ('A5', .5, .4), ('F5', 1, .4), ('F5', 1.5, .4), ('E5', 2, .4), ('E5', 2.5, .4), ('C5', 3, .4), ('B4', 3.5, .4)], [('A4', 0, 1.4), ('E4', 1.5, .4), ('A4', 2, 1.8)]]
SUAVE_ = [[('E5', 0, 1.8), ('F5', 2, .9), ('E5', 3, .9)], [('C5', 0, 1.8), ('B4', 2, 1.8)], [('A4', 0, .9), ('B4', 1, .9), ('C5', 2, 1.8)], [('E5', 0, 3.4)], [('A5', 0, 1.4), ('F5', 1.5, .5), ('E5', 2, 1.8)], [('C5', 0, .9), ('E5', 1, .9), ('F5', 2, 1.8)], [('E5', 0, .9), ('C5', 1, .9), ('B4', 2, 1.8)], [('A4', 0, 3.6)]]
BAJOS = [33, 33, 33, 28, 29, 33, 28, 33]; ARPA = ['A4', 'E4', 'B4', 'C5', 'E5', 'C5', 'B4', 'E4']
def ninja(Z, t0, t1, tipo, vol):
    """Música propia de t0 a t1. tipo: pelea (tambores y tema completo), sigilo (de puntillas) o calma (flauta sola)."""
    k = 0; r = np.random.default_rng(11)
    while t0 + k*4*PASO < t1 - .05:
        b = t0 + k*4*PASO; c = k % 8
        def n(inst, m, a, d, v, lado=0.0, eco=.2, **q):
            if b + a*PASO < t1 - .02: Z.poner(inst(frec(m), min(d*PASO, t1 - b - a*PASO + .05), .8, **q), b + a*PASO, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.14):
            if b + a*PASO < t1 - .02: Z.poner(x, b + a*PASO, v*vol, lado, eco)
        if tipo == 'pelea':
            for a, v in ((0, 1.0), (.75, .5), (1.5, .7), (2, .9), (2.75, .5), (3.5, .7)): g(timbal(66, .9), a, .62*v, -.1, .22); g(bombo(.9), a, .30*v)
            for a in (1, 3): g(caja(.6), a, .20, .15); g(madera(1100, .06), a, .16, .3)
            for a in np.arange(0, 4, .5): g(maraca(.35 + .2*(a % 1 == 0)), float(a), .13, .35); n(punteo, BAJOS[c] + 12 + (12 if a % 1 else 0), float(a), .45, .42, -.15, .1)
            if c % 4 == 3: [g(timbal(120 - 15*q, .9), 2.5 + .25*q, .42, -.3 + .12*q) for q in range(6)]
            if c in (0, 4): g(platillo_abierto(.5), 0, .16, .3, .3); g(grito(210, .16), 0, .16, -.3, .3)
            for q, a, d in TEMA[c]: m = nota(q); n(punteo, m, a, d*1.1, .52, .2, .25); n(punteo, m - 12, a, d, .30, .1, .2); n(cuerdas, m, a, d*.8, .24, -.25, .3, corto=True)
            if k >= 8:
                for q, a, d in TEMA[c]: n(flauta, nota(q) + 12, a, d*.95, .22, -.2, .4)
        elif tipo == 'sigilo':
            for a, v in ((0, 1), (2, .8)): g(timbal(60, .7), a, .34*v, 0, .3); n(pizz, BAJOS[c] + 12, a, .6, .60, -.1, .15)
            for a in (.5, 1.5, 2.5, 3.5): g(madera(900 + 160*(a % 2 > 1), .05), a, .15, .35, .3)
            for q in range(8):
                if (q + c) % 3 != 2: n(punteo, nota(ARPA[(q + 2*c) % 8]) + (12 if c % 4 == 3 else 0), q*.5, .5, .34, .25, .3)
            if c % 2 == 1:
                for q, a, d in SUAVE_[c][:2]: n(flauta, nota(q) + 12, a, d*.9, .20, -.3, .5)
        else:
            n(punteo, BAJOS[c] + 24, 0, 2, .40, 0, .3); n(punteo, BAJOS[c] + 31, 1, 1.5, .24, .2, .3); n(punteo, nota(ARPA[c]) + 12, 2.5, 1.2, .24, .3, .4)
            for q, a, d in SUAVE_[c]: n(flauta, nota(q) + (12 if c < 4 else 0), a, d*.95, .34, -.2, .5)
        k += 1

def al_video(e):
    """Del segundo del clip al del video: en los golpes grandes la cámara lenta corre lo que viene después."""
    def f(t):
        v = t
        for a, d in sorted(e.get('lento', ()), reverse=True):
            if t > a: v = a + (t - a)/.18 if t < a + .18*d else v + .82*d
        return v
    return f
def pista(video):
    import shinobi_video as V
    G = V.guiones(V.tiempos())[video]; T_ = V.tiempos(); d = [int(round((e['dur'] + sum(.82*x for _, x in e.get('lento', ())))*V.FPS))/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        f = al_video(e)
        def p(x, t, v=.5, lado=0.0, eco=.16): 
            a = f(t)
            if a < d[i] - .03:
                q = int((d[i] - a + (.9 if i == len(G) - 1 or G[i + 1]['clip'] not in V_CALLA else .15))*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, e['clip'], T_)
    s = lambda i: float(t0[i])
    if video == 'ataques': ninja(M, 0, s(1) + .20, 'sigilo', .75); ninja(M, s(2), s(len(G) - 1), 'pelea', .52); ninja(M, s(len(G) - 1) + 1.0, total, 'sigilo', .8)
    else: ninja(M, 0, s(3), 'sigilo', .72); ninja(M, s(3), s(4), 'calma', .78); ninja(M, s(4), s(8), 'sigilo', .72); ninja(M, s(8), s(9), 'calma', .6); ninja(M, s(9), s(14), 'sigilo', .72); ninja(M, s(16) + .6, total, 'calma', .75)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.95; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.0, .86)
V_CALLA = ('Espera_croac', 'Siesta_loop')          # antes de estas escenas se corta el eco: el chiste necesita silencio

def junta(video, salida, crf=21):
    import shinobi_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import shinobi_video as V
        Z = Mezcla(6, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco), sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
