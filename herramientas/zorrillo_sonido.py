"""Sonido de los videos del Zorrillo Granadero: el «tunk» de Margarita, el estallido de cada granada con lo suyo (gas, cebolla, huevo, fuego), su voz bajita,
Mechita chillando y una música propia: una marcha de banda de pueblo con tuba y clarinete, que se vuelve pelea, vals o nana según lo que pase.

Los segundos salen del modelo (tiempos.json, que arma zorrillo_video.py tiempos). Lo usa zorrillo_video.py junta.
Escuchar una escena sola: python3 herramientas/zorrillo_sonido.py Bomba_de_tufo salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, redoble, corazon, campanita, alarma, corneta, llora_, cancion, pio
from piloto_sonido import al_video, del_video
N_ = lambda q: frec(nota(q))
en = lambda t, x: np.concatenate([np.zeros(int(t*SR)), x])          # x, pero t segundos después
R_ = lambda s=1: np.random.default_rng(s)
def forma(n, a, c): t = np.arange(n)/SR; return np.minimum(t/a, 1)*np.exp(-t/c)

# ------------------------------------------------------------------------------ su voz: bajita, de nariz, tímida
def mm(f=250, seg=.22, g=.86): return pico(paso_bajo(voz(f, f*g, seg, 'uo', vib=.01, ronco=.12), 1900))
def ah(f=330, seg=.20, g=.78): return pico(voz(f, f*g, seg, 'aa', ronco=.18))
def oh(f=300, seg=.24, g=1.3): return pico(voz(f, f*g, seg, 'oa', ronco=.12))
def ay(f=520, seg=.32): return pico(voz(f*1.1, f*.62, seg, 'ai', ronco=.35))
def ya(f=300, seg=.28): return pico(mix(voz(f*.9, f*1.25, seg, 'ia', ronco=.55), voz(f*.45, f*.6, seg, 'oa', ronco=.5)*.4))          # el grito para lanzar
def suspira(seg=.7): return pico(mix(paso_bajo(soplido(seg, 1100, 380, .5, .25), 1700)*.8, voz(290, 190, seg*.8, 'au', ronco=.1)*.35))
def olfa(n=2, cada=.15):
    """Se huele: sniff, sniff."""
    x = [paso_banda(ruido(int(.11*SR), 4 + k), 1400, 6200)*np.linspace(.15, 1, int(.11*SR))**1.4*np.minimum((np.arange(int(.11*SR))[::-1])/SR/.012, 1) for k in range(n)]; return pico(np.concatenate([np.concatenate([q, np.zeros(int((cada - .11)*SR))]) for q in x]))
def tararea(notas, paso):
    """Canta sin letra, con la nariz: (nota, tiempo, largo)."""
    return une_(*[(pico(paso_bajo(voz(N_(q), N_(q)*.985, d*paso + .05, 'uo', vib=.022, ronco=.05), 2200)), a*paso, .9) for q, a, d in notas])
def chi(n=1, f=1.0, cada=.085):
    """Mechita, la chinche: chillidos cortitos."""
    y = np.zeros(int((n*cada + .09)*SR))
    for k in range(n): x = chillido(2500*f*(1 + .10*(k % 2)), 3300*f, .055, .04); a = int(k*cada*SR); y[a:a + len(x)] += x[:len(y) - a]
    return pico(y)
def chi_susto(): return pico(chillido(3600, 1900, .26, .10))
def chi_orden(): return pico(np.concatenate([chi(1, .85), np.zeros(int(.05*SR)), chi(3, 1.15, .07)]))
def alitas(seg=.35): return paso_alto(zumbido(seg, 330, .2), 500)

# ------------------------------------------------------------------------------ Margarita, el lanzagranadas
def clac(f=1500, v=1.0): return pico(mix(madera(f, .05), ras(.03, 4600)*.5, metalico(f*1.7, .12, (1, 1.5, 2.7), 22)*.3))*v
def tambor(n=6, cada=.035, frena=1.25):
    """El tambor girando: trac trac trac, cada vez más lento."""
    y, a = [], 0.0
    for k in range(n): y.append((clac(1250 + 60*(k % 3)), a, .5 + .5*k/n)); a += cada*frena**k
    return une_(*y)
def tunk(f=1.0):
    """Tira una granada: tubo hueco, aire y el golpe en el hombro."""
    n, t = T(.42); tubo = (np.sin(2*np.pi*(168*f)*t*(1 - .10*np.minimum(t/.2, 1))) + .55*np.sin(2*np.pi*(415*f)*t) + .25*np.sin(2*np.pi*(790*f)*t))*np.exp(-t/.060)*np.minimum(t/.001, 1)
    return pico(mix(tubo, pum(120, 44, .30, 900)*.9, paso_banda(ruido(int(.24*SR), 3), 500, 4600)*forma(int(.24*SR), .002, .045)*.9, en(.035, clac(1100))*.18))
def vuela_(seg, f0=1500, f1=720): n, t = T(seg); g = barrido(seg, f0, f1, .9)*(1 + .02*np.sin(2*np.pi*23*t)); return pico((sen(g) + .30*paso_banda(ruido(n, 6), 900, 3600))*np.minimum(t/.04, 1)*np.minimum((seg - t)/.03, 1).clip(0, 1))
def rebota(k=0): return pico(mix(metalico(760 + 90*k, .14, (1, 1.6, 2.4), 18)*.6, golpe_seco(210, 110, .07, .6, 1800)))
def bum(s=1.0, semilla=5):
    """Estallido: chasquido, golpe grave, cuerpo de aire y tierra que cae."""
    d = .55 + .55*s; n, t = T(d); r = R_(semilla); cu = np.tanh(paso_banda(r.standard_normal(n), 55, 1500)*np.exp(-t/(.11 + .09*s))*2.6); gr = pum(105/s**.3, 30, .45 + .2*s, 500)*1.25; ch = paso_banda(r.standard_normal(n), 1600, 8000)*np.exp(-t/.018)*.8; ti = en(.10, crepitar(d - .1, 90, .9))*.20
    return pico(np.tanh(mix(cu, gr, ch, ti)*1.35))
def pssh(seg=1.0, a=.02, f0=1500, f1=7000): n, t = T(seg); return pico(paso_banda(ruido(n, 8), f0, f1)*np.minimum(t/a, 1)*np.exp(-np.maximum(t - a - .1, 0)/(seg*.34))*(1 + .15*np.sin(2*np.pi*17*t)))
def gas(seg=2.0):
    """La nube: silba bajito y burbujea."""
    n, t = T(seg); r = R_(3); y = pssh(seg, .05, 600, 3400)*.5
    for _ in range(int(seg*7)):
        a = r.uniform(.05, seg - .12); x = pop(r.uniform(150, 330), .09)*r.uniform(.15, .45); i = int(a*SR); y[i:i + len(x)] += x[:n - i]
    return pico(y*np.minimum((seg - t)/.3, 1).clip(0, 1))
def plaf(f=1.0): return pico(mix(golpe_seco(260*f, 80, .14, .8, 2600), en(.012, paso_banda(ruido(int(.24*SR), 9), 500, 3800)*forma(int(.24*SR), .004, .050))*1.0, en(.05, pop(260*f, .10))*.7, en(.12, pop(190*f, .10))*.5))          # algo mojado
def cebolla(): return pico(mix(crac_()*.8, plaf(1.3)*.7, en(.02, pssh(.9, .02, 2400, 9000))*.7))
def fuego(seg=1.6): n, t = T(seg); return pico(np.tanh(paso_banda(ruido(n, 12), 130, 1900)*(1 + .5*np.sin(2*np.pi*9*t + 2*np.sin(2*np.pi*2.3*t)))*1.8)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.5, 1).clip(0, 1) + crepitar(seg, 60, .9)[:n]*.35*np.minimum((seg - t)/.4, 1).clip(0, 1))
def flama(): return pico(mix(fuu(.5, 220, 1900, .25), pum(80, 40, .35, 400)*.7))
def mecha(seg=.5): n, t = T(seg); return pico(paso_banda(ruido(n, 7), 3200, 9500)*(.6 + .4*np.sin(2*np.pi*39*t))*np.minimum(t/.03, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1) + crepitar(seg, 130, .9)[:n]*.5)
def bip(f=1760, seg=.06): n, t = T(seg); return pico(np.sign(np.sin(2*np.pi*f*t))*np.minimum(t/.003, 1)*np.minimum((seg - t)/.015, 1).clip(0, 1))*.7
def pata_(k=0): return pico(mix(paso_(k, 175), golpe_seco(105, 58, .08, .5, 800)*.5, pico(paso_banda(ruido(int(.05*SR), 3 + k), 700, 3000))*.16))
def pisoton(): return pico(mix(pum(130, 44, .28, 900), golpe_seco(210, 80, .10, .8, 1800)*.7))
def pala(): return pico(mix(ras(.16, 1500), golpe_seco(240, 130, .06, .7, 3200)*.5, en(.03, metalico(1500, .2, (1, 1.7, 2.9), 14))*.18))
def tierra(): return pico(mix(paso_banda(ruido(int(.3*SR), 5), 250, 2200)*forma(int(.3*SR), .02, .08), en(.03, crepitar(.25, 120, .9))*.4))
def saco(): return pico(mix(trapo(), en(.07, trapo())*.8, en(.15, trapo())*.7, ras(.3, 900)*.3))
def pst(): return pico(paso_banda(ruido(int(.13*SR), 6), 3000, 9800)*forma(int(.13*SR), .006, .045))
def lluvia(seg): n, t = T(seg); r = R_(8); x = paso_banda(r.standard_normal(n), 1300, 8200)*.55; g = crepitar(seg, 300, .9)[:n]*.35; return pico((x + g)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.12, 1).clip(0, 1))
def patito(f=1.0): return pico(np.concatenate([chillido(1250*f, 1650*f, .09), np.zeros(int(.02*SR)), chillido(1500*f, 1050*f, .12)]))
def pollito(n=1, f=1.0, cada=.13): return pio(n, 1.12*f, cada)
def mosca(seg): n, t = T(seg); f = 215*(1 + .10*np.sin(2*np.pi*1.7*t) + .05*np.sin(2*np.pi*5.3*t)); ph = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(k*ph)/k for k in range(1, 12))*(.55 + .45*np.sin(2*np.pi*.9*t + 1)); return pico(paso_banda(x, 300, 3800)*np.minimum(t/.1, 1)*np.minimum((seg - t)/.15, 1).clip(0, 1))
def gira_(seg, v0=2.6, v1=6.5):
    """Las boleadoras dando vueltas en el aire."""
    n, t = T(seg); f = barrido(seg, v0, v1); return pico(paso_banda(ruido(n, 4), 260, 1700)*(np.maximum(0, np.sin(2*np.pi*np.cumsum(f)/SR))**2)*np.linspace(.4, 1, n)*np.minimum((seg - t)/.04, 1).clip(0, 1))
def ronca(): return paso_bajo(ronquido(), 900)
def eleva(seg=1.0): return tobogan(420, 1500, seg, .03, 6)
def estrellas(n=6, cada=.16): return une_(*[(pajaro(k % 3)*.6, k*cada, .8) for k in range(n)])
def petalo_(k): return pico(mix(campana(N_(('C7', 'A6', 'F6', 'D6', 'C6', 'A5', 'F5', 'D5')[k]), .7, .6), pst()*.10))

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    q = T_[clip]; I = T_['_pega'].get(clip, []); D = q['dura']; r, z = .22, -.10          # el rival a la derecha, él un poco a la izquierda
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .22, r)
    def tira(t, h, v=.85, f=1.0): p(tunk(f), t, v, z); p(vuela_(max(.08, h - t - .02), 1500*f, 760*f), t + .02, .10, .05, .2)
    def lanza(t, h, v=.45): p(ya(), t - .06, .34, z); p(fuu(.20, 500, 3000, .6), t - .08, v, z); p(vuela_(max(.1, h - t - .02), 1200, 700), t + .03, .08, .05, .2)
    if clip == 'Idle_loop': p(mm(250, .26), .95, .22); p(chi(2), 1.08, .10, .15); p(olfa(), 2.96, .26); p(chi(1, 1.2), 3.12, .10, .15); p(tela(.18), 3.95, .10); p(chi(1, .9), 4.28, .10, .15); p(clac(1300), 4.45, .16)
    elif clip == 'Te_vio': p(olfa(1), I[0] - .22, .3); p(alarma(), I[0], .34, 0, .3); p(chi_susto(), I[0] + .03, .20, .2); p(oh(330, .2, 1.4), I[0] + .05, .30); p(tela(.14), 1.02, .3); p(fuu(.12, 700, 2600), 1.38, .3); p(tambor(9, .030, 1.16), I[1], .62); p(clac(900), 2.02, .55); p(mm(230, .2, .8), 2.24, .3); p(chi_orden(), 2.3, .12, .2)
    elif clip == 'Granadazo':
        a, ha, b, hb = I; tira(a, ha); p(bum(.7), ha, .62, .3); p(mm(260, .12, 1.3), ha + .25, .16); p(tambor(3), a + .35, .34, z); tira(b, hb, f=1.05); p(bum(.95, 7), hb, .95, r); p(chilla_largo(.5), hb + .05, .22, r); cae(hb + .62, 1, .7); p(ah(360, .10, 1.2), hb + .5, .26); p(ah(400, .12, 1.2), hb + .64, .26); p(chi(3), hb + .6, .12, -.2)
    elif clip == 'Bomba_de_tufo':
        a, h = I[:2]; p(tambor(4), a - .55, .4, z); tira(a, h, f=.92); p(plaf(.8), h, .55, r); p(pssh(1.5, .03, 900, 5200), h, .60, r); p(gas(max(.5, D - h - .5)), h + .3, .26, r); [p(ah(230 + 20*(k % 2), .12, .7), h + .75 + .42*k, .22, r) for k in range(4)]; p(chilla(2, .2), h + .3, .2, r); p(olfa(1), h + 1.0, .16, z); p(mm(240, .2, 1.2), h + 1.2, .22, z)
    elif clip == 'Chispazo':
        f, a, h = I[0], I[0], I[1]; h2 = I[1]; p(gas(1.7), 0, .26, r); p(clac(1700), .36, .5, z); p(mecha(1.1), .42, .30, z); p(ah(340, .16, 1.25), 1.05, .24, z); tira(a, h2); p(bum(1.7, 3), h2, 1.25, .1, .35); p(pum(60, 24, .9, 300), h2, .9); p(flama(), h2 + .02, .5); p(chilla_largo(.8), h2 + .08, .24, r); cae(I[2], 2, .85); p(crepitar(.9, 90, .8), h2 + .5, .2, r); p(oh(300, .3, 1.5), h2 + .55, .26, z); p(chi_susto(), h2 + .1, .14, -.2)
    elif clip == 'Bomba_de_cebolla':
        s, a, h = I; p(clac(1500), s, .4, z); p(aspira(.2, 420, 600), .9, .2, z); lanza(a, h); p(cebolla(), h, .85, r); p(pssh(1.2, .03, 1800, 8000), h + .05, .36, r); [p(llora_(.55), h + .45 + .9*k, .26, r) for k in range(2)]; [p(aspira(.12, 700, 1100), h + 1.0 + .9*k, .16, r) for k in range(2)]; p(mm(260, .2, .8), h + .9, .24, z)
    elif clip == 'Huevo_podrido':
        s, a, h = I; p(tambor(2), s, .3, z); p(olfa(1), .65, .2, z); p(ah(280, .16, .7), .85, .24, z); lanza(a, h); p(crac_(), h, .6, r); p(plaf(.75), h + .01, .95, r); p(gas(1.6), h + .3, .18, r); [p(plaf(1.5)*.6, h + .75 + .55*k, .24, r) for k in range(4)]; [p(aspira(.14, 300, 380), h + .8 + .55*k, .12, r) for k in range(3)]; p(mm(240, .2, 1.2), h + 1.1, .22, z)
    elif clip == 'Aji_picante':
        a, h, q3 = I; p(tambor(4), .22, .4, z); p(ah(300, .12, 1.2), .55, .22, z); tira(a, h, f=1.1); p(bum(.8, 9), h, .62, .1); p(flama(), h, .85, .1); p(fuego(D - h - .3), h + .08, .60, .1); p(chilla_largo(.6), q3, .30, r); p(flama(), q3 - .02, .34, r); [p(chilla(k, .09), q3 + .5 + .16*k, .15, r) for k in range(5)]; p(pata_(), q3 + .5, .3, r); p(oh(280, .2, 1.3), h + .4, .2, z)
    elif clip == 'Rafaga_del_tambor':
        s6 = I[:6]; hs = [g[0] for g in q['golpes'] if g[3] > 1.6 and g[4] > .4]; p(tambor(5, .03, 1.1), .28, .5, z)
        [p(tunk(1.0 + .05*k), t, .74, z) for k, t in enumerate(s6)]; [p(bum(.62, 20 + k), t, .58, r) for k, t in enumerate(hs[:-1])]; p(bum(1.0, 4), hs[-1], .85, r); p(ya(330, .9), s6[0] - .05, .22, z); p(chilla_largo(.5), hs[-1] + .04, .2, r); cae(hs[-1] + .55, 0, .7)
        p(clac(1000), I[7], .85, z); p(clac(1000), I[8], .85, z); p(oh(280, .14, 1.4), I[8] + .10, .26, z); p(alarma()*.7, 2.55, .22, 0, .3); p(pssh(1.6, .05, 900, 3600), 2.3, .10, z); p(chi_susto(), 2.6, .14, -.2); [p(clac(1500 + 60*k), 3.1 + .30*k, .30, z) for k in range(4)]; p(tambor(6), 4.5, .42, z); p(suspira(.4), 4.9, .2, z)
    elif clip == 'Mortero':
        a, b, c, ha, hb, hc, s0 = I; p(pisoton(), .40, .32, z); [(p(tunk(.78), t, .95, z), p(chi(1, 1.2), t - .15, .10, -.2)) for t in (a, b, c)]; [p(vuela_(.42, 2100, 760), t - .45, .20, .2, .3) for t in (ha, hb, hc)]; p(bum(.85, 1), ha, .72, .3); p(bum(.85, 2), hb, .72, .1); p(bum(1.4, 6), hc, 1.1, r, .3); p(chilla(1, .1), 1.75, .16, r); p(chilla(2, .1), 2.45, .16, r); p(chilla_largo(.5), hc + .05, .24, r); cae(s0, 0, .8); p(estrellas(6), s0 + .4, .16, r); [p(ah(340 + 30*(k % 2), .09, 1.2), hc + .38 + .17*k, .24, z) for k in range(4)]
    elif clip == 'Mina':
        a, h, cl, up, dn, s0 = I; p(tela(.1), .24, .2, z); p(fuu(.2, 400, 1800, .6), a - .06, .3, z); p(rebota(1), h, .6, .1); p(clac(1600), h + .05, .4, .1); p(tararea([('F5', 0, .8), ('A5', 1, .8), ('C6', 2, .8), ('A5', 3, .8), ('D6', 4, 1.4)], .22), 1.36, .24, z, .3); [p(bip(1760), h + .30*k, .10, .1) for k in range(1, 5)]; [p(bip(1960), 2.3 + .10*k, .12, .1) for k in range(4)]; [p(pata_(k), t, .26, .3 - .05*k) for k, t in enumerate((1.6, 2.0, 2.4, 2.70))]
        p(clac(1000), cl, .9, .1); p(chilla(0, .10), cl + .06, .16, r); p(bum(1.0, 8), up, .85, .1); p(boing(240, 980, .30), up, .5, .1); p(eleva(.9), up + .05, .16, .1, .3); p(chilla_largo(.9), up + .1, .22, .1); p(tobogan(1500, 420, max(.2, s0 - dn), .0), dn - .02, .16, .1, .2); cae(s0, 1, .95); p(plaf(.6)*.4, s0, .3, .1); p(ay(420, .2), s0 + .03, .20, z); p(ah(380, .1, 1.2), s0 + .4, .24, z); p(ah(420, .12, 1.2), s0 + .55, .24, z)
    elif clip == 'Patada_a_la_granada':
        dr, a, h = I; p(clac(1500), .22, .3, z); p(rebota(0), dr, .6, z); p(rebota(1), dr + .12, .3, z); p(fuu(.2, 500, 3200, .7), a - .12, .5, z); p(ya(330, .22), a - .05, .4, z); p(porrazo(.7), a, .8, z); p(rebota(2), a, .4, z); p(ras(h - a, 1500), a + .02, .3, .1); p(bum(1.0, 4), h, .92, r); p(chilla(1, .2), h + .04, .24, r); p(ras(.4, 1100), h + .12, .5, r); p(ah(400, .12, 1.25), h + .5, .28, z); p(chi(3, 1.1), h + .5, .12, -.2); p(mm(240, .3, 1.15), 3.0, .24, z)
    elif clip == 'Boleadoras':
        a, h, bo, s0 = I; p(tela(.1), .3, .2, z); p(gira_(a - .42), .42, .62, z); p(ya(), a - .05, .42, z); p(fuu(.22, 600, 2600, .5), a - .02, .42, z); p(gira_(h - a, 8, 8), a, .4, .1); p(cachetada(), h, .55, r); p(rebota(1), h, .4, r); [p(fuu(.06, 900, 2600), h + .06 + .08*k, .30, r) for k in range(4)]; p(chilla(1, .16), h + .05, .24, r); [(p(boing(240, 420, .10), h + .40 + .30*k, .22, r), p(pata_(k), h + .56 + .30*k, .36, r)) for k in range(3)]; p(mecha(bo - h - .1), h + .1, .26, r); p(chilla(2, .1), bo - .28, .18, r); p(bum(1.05, 2), bo, .95, r); p(chilla_largo(.4), bo + .03, .2, r); cae(s0, 0, .8); p(estrellas(5), s0 + .4, .15, r); p(mm(250, .22, .8), h + .4, .26, z); p(ah(400, .1, 1.2), bo + .5, .24, z)
    elif clip == 'El_calcetin':
        s0, a, h = I; p(tela(.12), s0 - .08, .3, z); p(mosca(a - .55), .55, .16, z); p(tobogan(900, 700, .3, .03), .52, .10, z); p(aspira(.2, 300, 420), .74, .3, z); p(ah(260, .2, .7), .98, .22, z); p(fuu(.22, 500, 2400, .6), a - .1, .45, z); p(ya(320, .22), a - .04, .32, z); p(plaf(1.1), h, .75, r); p(cachetada(), h, .4, r); p(chilla(2, .2), h + .06, .24, r); p(mosca(2.4), h + .3, .13, r); p(tobogan(620, 300, 1.0, .06, 5), h + .6, .10, r, .2); [p(fuu(.24, 300, 900, .5), 3.0 + .66*k, .24, r) for k in range(3)]; [p(ah(340 + 40*(k % 2), .09, 1.15), 2.7 + .17*k, .26, z) for k in range(8)]
    elif clip == 'Culatazo':
        a = I[0]; p(tela(.12), .30, .26, z); p(ya(280, .3), a - .10, .5, z); p(fuu(.2, 400, 3400, .7), a - .15, .6, z); p(porrazo(1.1), a, 1.1, .1); p(coco(), a, .8, .1); p(tambor(3), a + .05, .3, z); p(pum(80, 34, .4, 400), a, .5); p(estrellas(9, .17), a + .22, .22, .2, .3); p(chilla(1, .25), a + .05, .22, .15); [p(pata_(k), t, .3, .2) for k, t in enumerate((a + .46, a + .9, a + 1.35))]; p(tobogan(520, 640, 1.4, .10, 2), a + .3, .07, .2); p(mm(240, .3, 1.15), 2.0, .26, z)
    elif clip == 'Coletazo':
        b, a = I; p(chilla(0, .12), .2, .16, r); p(chilla(1, .12), .35, .14, -.4); p(mm(260, .14, 1.3), .2, .24); p(tela(.3), .55, .4); p(ya(300, .34), .98, .44); p(fuu(.55, 220, 2600, .55), .86, .85); p(fuu(.3, 500, 1700, .3), 1.24, .4, -.2); p(porrazo(.8), b, .75, -.4); p(porrazo(.9), a, .9, r); p(chilla(2, .2), b + .04, .22, -.4); p(chilla(0, .2), a + .04, .24, r); p(ras(.4, 1100), a + .12, .4, r); p(tela(.2), 1.62, .3); [p(tela(.07), 2.15 + .16*k, .16) for k in range(4)]; p(mm(240, .3, 1.15), 2.0, .26)
    elif clip == 'Salto_cohete':
        a, s0 = I; p(oh(300, .14, 1.4), .30, .26, .1); [p(pata_(k), t, .3, .3) for k, t in enumerate((.4, .8))]; p(tela(.1), .62, .3); p(tunk(.8), a, .9); p(bum(1.35, 7), a, 1.05, 0, .3); p(tobogan(260, 1700, .5, .0), a + .03, .22, -.1, .2); p(pssh(.7, .02, 500, 4200), a, .42); p(oh(320, .34, 1.8), a + .1, .32, -.1); p(fuu(.4, 300, 1600), a + .35, .34, -.2); p(pisoton(), s0, .8, -.3); p(ay(420, .16), s0 + .02, .22, -.3); p(chilla(1, .2), a + .06, .24, .3); [p(ah(300 + 20*(k % 2), .10, .7), a + .8 + .3*k, .16, .3) for k in range(3)]; p(chi_susto(), a + .06, .14, -.1); p(ah(400, .1, 1.2), s0 + .8, .26, -.3); p(ah(430, .12, 1.2), s0 + .95, .26, -.3)
    elif clip == 'Trinchera':
        d1, d2, d3, sa, to, a, h, su = I; [(p(pala(), t, .75, z), p(tierra(), t + .13, .5, z), p(ah(260 + 15*k, .10, .8), t - .04, .2, z)) for k, t in enumerate((d1, d2, d3))]; p(saco(), sa, .9); p(pisoton(), sa + .02, .5); p(clac(1300), sa + .3, .34, z); p(fuu(.24, 900, 2800, .5), to - .26, .4, .2); p(metalico(900, .8, (1, 1.52, 2.4, 3.1), 6), to, .34, 0, .3); p(trapo(), to, .8); p(chi_susto(), to + .02, .14, -.2); p(mm(300, .14, .7), to + .05, .22, z); p(tobogan(700, 300, .3, 0), to + .3, .1, .2)
        tira(a, h); p(bum(.95, 5), h, .9, r); p(chilla(2, .2), h + .04, .24, r); [p(ah(360 + 30*(k % 2), .09, 1.2), h + .25 + .16*k, .22, z) for k in range(3)]; [p(pata_(k), 4.10 + .30*k, .22, .3 - .15*k) for k in range(5)]; p(mm(240, .24, 1.15), 4.72, .22, z); p(alarma(), su + .02, .34, 0, .3); p(chi_susto(), su, .2, .1); p(ay(500, .3), su + .06, .34)
    elif clip == 'Cola_en_alto':
        p1, p2, p3, hs, so, h, ca = I; p(clac(900), .2, .3, z); [(p(pisoton(), t, .85, .1*(-1)**k), p(mm(210, .10, .8), t, .16, z)) for k, t in enumerate((p1, p2, p3))]; p(redoble(1.1, .1, .8), 1.5, .20); p(fuu(.5, 260, 1200, .5), hs - .36, .4); p(tobogan(280, 760, so - hs, .02), hs, .12, 0, .2); p(chilla(1, .3), hs + .3, .16, .3); p(olfa(1), hs + .5, .2)
        p(pssh(1.3, .03, 1200, 8200), so, 1.0, 0, .25); p(pssh(1.1, .03, 400, 2200), so, .7); p(gas(2.4), so + .5, .34, .1); p(chilla_largo(.7), h + .02, .28, .2); [p(chilla(k, .09), h + .5 + .13*k, .16, .2) for k in range(4)]; p(pisoton(), ca, .9, -.1); p(trapo(), ca, .5, -.1); p(suspira(.5), ca + .25, .26, -.1); p(campanita('C7'), 5.15, .16, 0, .5); p(ah(420, .10, 1.2), 5.4, .26); p(ay(460, .3), 5.8, .16); p(corazon(), 6.1, .16, 0, .5); p(suspira(.6), 6.5, .26)
    elif clip == 'Todo_el_cinturon':
        a, *H = I; sl = H.pop(); p(aspira(.6, 300, 700), .28, .34, z); p(redoble(.95, .1, 1), .12, .22); p(tela(.2), .5, .4, z); p(ya(330, .5), a - .10, .62, z); p(fuu(.4, 300, 3200, .6), a - .1, .75, z); [p(clac(1500 + 90*k), a + .02 + .025*k, .22, z) for k in range(6)]; [p(vuela_(max(.2, t - a - .3), 1900 - 160*k, 700), a + .3, .07, .3*(-1)**k, .3) for k, t in enumerate(H)]
        p(bum(1.0, 1), H[0], .80, -.3); p(plaf(.8), H[1], .5, .3); p(pssh(1.2, .03, 900, 5000), H[1], .42, .3); p(bum(.8, 2), H[1], .6, .3); p(cebolla(), H[2], .7, -.3); p(bum(.8, 3), H[2], .6, -.3); p(plaf(.7), H[3], .9, 0); p(bum(.7, 4), H[3], .55); p(flama(), H[4], .8, .3); p(bum(.9, 5), H[4], .7, .3); p(fuego(1.9), H[4] + .05, .34, .3); p(bum(1.7, 6), H[5], 1.2, .1, .4); p(pum(58, 24, .9, 300), H[5], .9); [p(chilla(k, .12), t + .04, .15, .3*(-1)**k) for k, t in enumerate(H)]; p(chilla_largo(.7), H[5] + .05, .22); p(gas(1.6), 3.2, .2)
        p(trapo(), sl, .7, r); p(plaf(1.2), sl, .5, r); p(chilla_largo(.4), sl + .05, .18, r); cae(sl + .5, 1, .5); [p(tela(.05), t, .22) for t in (4.9, 5.15, 5.4)]; p(oh(260, .3, .7), 5.5, .28); p(suspira(.6), 6.0, .3); p(chi(1, .8), 6.4, .14, .1); p(clac(900), 6.6, .26)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Saludo': p(pata_(0), .22, .4); p(pata_(1), .25, .5); p(clac(1100), .26, .3); p(tela(.14), I[0] - .06, .3); p(campanita('C7'), I[0] + .02, .18, 0, .4); p(chi(1, 1.2), I[0] + .06, .14, .1); p(mm(240, .3, 1.12), 1.05, .3); p(oh(330, .26, 1.3), 2.10, .3); [p(tela(.05), 2.25 + .13*k, .12) for k in range(4)]; p(chi(3, 1.1), 2.2, .12, .1)
    elif clip == 'Se_bana':
        h0, h1, f2, h2 = I; p(lluvia(6.6), 0, .17); [p(ras(.12, 2600), .24 + .24*i, .22, -.1) for i in range(8)]; p(tararea([('F5', 0, .9), ('A5', 1, .9), ('C6', 2, 1.4), ('A5', 3.5, .45), ('A#5', 4, .9), ('A5', 5, .9), ('G5', 6, 1.4), ('F5', 7.5, 1.4)], .26), .28, .24, 0, .3); [p(ras(.09, 3200), 2.50 + .18*i, .24) for i in range(4)]; p(patito(), 1.6, .16, -.35)
        p(olfa(2), h1 + .06, .5); p(ah(300, .26, .6), h1 + .54, .42); p(tobogan(500, 260, .4, .04), h1 + .56, .16); [p(ras(.07, 3000 + 200*(i % 3)), f2 + .10*i, .32, .1*(-1)**i) for i in range(14)]; p(ah(280, .3, .9), f2 + .3, .16); [p(pop(400 + 90*(k % 4), .06), f2 + .15 + .21*k, .16, .3*(-1)**k) for k in range(7)]
        p(olfa(2), h2 + .04, .46); p(suspira(.5), h2 + .42, .40); p(patito(1.1), 7.0, .30, -.35); p(corazon(), 7.05, .26, -.2, .4); p(chi(2), 7.2, .12, .1)
    elif clip == 'Colonia': a, b, d, w, me = I; p(tela(.1), .24, .18); p(clac(2200)*.6, .34, .2); p(mm(250, .24, 1.2), .55, .28); [p(pst(), t, .62, l) for t, l in ((a, .2), (b, -.2), (d, 0), (d + .16, 0), (d + .32, 0))]; p(ah(300, .3, .85), 2.5, .22); p(olfa(1), 2.62, .3); p(tobogan(880, 300, .55, .03), w, .24, -.15, .2); p(papel(.1), w + .4, .16, -.15); p(chi_susto(), me, .2, .1); p(tobogan(1500, 500, .22, 0), me, .14, .1); p(plaf(1.6)*.5, me + .18, .26, .1); p(oh(330, .2, 1.4), me + .32, .32); [p(tela(.04), t, .1) for t in (4.15, 4.4)]; p(mm(280, .16, .8), 4.65, .28); p(mm(260, .16, .8), 5.0, .22)
    elif clip == 'Puesto_guardado':
        ca, lle, ab = I; p(tela(.08), .45, .16); p(papel(.08), ca, .2); p(clac(700), ca + .01, .34); p(mm(260, .24, 1.2), ca + .5, .28); p(mm(240, .14, 1.15), 2.4, .16, .2); p(mm(240, .14, 1.15), 3.1, .16, -.2); p(suspira(.9), 4.7, .46); p(tobogan(620, 360, .8, .03), 4.6, .07, 0, .3); [(p(pata_(k), lle - .55 + .18*k, .14, .7 - .2*k), p(pollito(1, 1.2), lle - .50 + .18*k, .14, .7 - .2*k)) for k in range(3)]; p(boing(300, 760, .16), lle - .27 + .27, .26, .15); p(clac(900), lle + .27, .3, .15); p(oh(330, .24, 1.5), lle + .42, .36); p(pollito(3, 1.0), lle + .45, .24, .15)
        p(campanita('F6'), ab, .22, 0, .5); p(corazon(), ab + .4, .34, 0, .5); p(aspira(.24, 400, 620), ab + .8, .26); p(llora_(1.0), ab + 1.1, .34, 0, .3); p(pollito(2, 1.1), 9.25, .24, .15); p(mm(280, .3, 1.15), 9.6, .30); p(corazon(), 9.9, .22, 0, .5); p(chi(3), 8.0, .10, -.1); p(olfa(1), 10.3, .16)
    elif clip == 'La_foto': a, g = I; p(papel(.14), .42, .36); p(mm(250, .22, 1.1), a + .1, .22); p(suspira(.7), 2.5, .40); p(papel(.12), g + .1, .28); p(mm(300, .14, 1.1), g + .46, .28); [p(papel(.04), g + .60 + .16*k, .16) for k in range(5)]; p(aspira(.18, 420, 560), g + 1.3, .24); p(suspira(.4), g + 1.55, .26); p(alitas(.34), 5.30, .20, .1); p(chi(2, 1.1), 5.62, .20, -.1); p(oh(330, .16, 1.3), 5.88, .28); p(papel(.12), 6.16, .24); p(corazon(), 6.2, .32, 0, .5); p(mm(270, .4, 1.1), 6.3, .32); p(chi(3, 1.0), 6.7, .12, -.1)
    elif clip == 'Limpia_a_Margarita': a, b = I; [p(ras(.14, 2300 + 200*(i % 2)), .60 + .20*i, .30) for i in range(5)]; p(paso_bajo(soplido(.3, 1500, 500, .7, .2), 2400), a, .60); [p(ras(.10, 3000 + 300*(i % 2)), 2.05 + .15*i, .34) for i in range(8)]; p(campana(N_('C7'), 1.0, .8), 3.45, .34, .1, .5); p(oh(330, .3, 1.35), 3.5, .28); p(pico(mix(aspira(.10, 900, 1300), en(.09, pop(620, .06)))), b, .60); p(corazon(), b + .14, .34, 0, .5); p(mm(280, .5, .95), b + .4, .34); p(chi(2), 4.8, .12, .1)
    elif clip == 'Malabares':
        mal, cae_, f_ = I; p(mm(250, .2, 1.2), .2, .24); [(p(fuu(.12, 500, 1500), .5 + .25*k, .20, .2*(-1)**k), p(pop(300 + 40*(k % 3), .05), .62 + .25*k, .22, .2*(-1)**k)) for k in range(int((mal - .6)/.25))]; p(chi(3, 1.1), 1.4, .10, .1); p(tobogan(1100, 420, .30, 0), mal + .02, .20, .1); p(oh(360, .14, 1.4), mal, .30); p(crac_(), cae_ + .22, .5, .1); p(plaf(.8), cae_ + .23, .95, .1); p(ay(420, .16), cae_ + .26, .22); p(gas(1.0), 3.7, .20, .1); p(ah(290, .26, .6), f_, .36); p(aspira(.16, 300, 400), 4.24, .2); p(mm(290, .2, .8), 4.55, .30); p(chi(3, .8, .11), 4.3, .16, .1)
    elif clip == 'El_calcetin_formado': a, b, d = I; p(mosca(1.0), .1, .18, .1); p(aspira(.2, 300, 400), .3, .24); p(ah(260, .2, .7), .62, .22); p(trapo(), a, .6, .15); [p(tela(.08), a + .10 + .16*k, .22, .15) for k in range(3)]; p(boing(200, 320, .2), a + .1, .24, .15); p(oh(320, .2, 1.4), a + .36, .32); p(mosca(D - a - .3), a + .2, .07, .2); p(pata_(1), b, .5); p(clac(1100), b + .02, .3); p(tela(.12), b + .02, .28); p(chi(1, 1.2), b + .06, .16, .1); p(tobogan(300, 520, .20, .02), d, .24, .15); p(tela(.1), d + .02, .3, .15); p(tobogan(520, 300, .18, .02), d + .45, .20, .15); p(oh(340, .26, 1.5), d + .32, .34); p(ah(400, .10, 1.2), d + 1.02, .28); p(ah(440, .12, 1.2), d + 1.16, .28); p(chi(3), d + 1.15, .14, .1)
    elif clip == 'Estornudo':
        a, b = I; p(olfa(1), .36, .26); p(aspira(.24, 460, 640), .64, .36); p(aspira(.40, 460, 860), 1.16, .46); p(achis(), a, 1.0, 0, .25); p(pssh(.7, .02, 500, 3400), a + .01, .55, -.1); p(tobogan(420, 170, .36, .10, 17), a + .02, .16, -.1); p(chi_susto(), a + .06, .24, .1); p(gas(1.0), a + .4, .16, -.1); p(mm(320, .10, 1.2), a + .82, .22); p(mm(300, .10, 1.2), a + 1.0, .20); p(mm(240, .30, .85), b + .06, .34); [p(chi(1, 1.0 + .05*k), b + .35 + .15*k, .20, .1) for k in range(7)]; p(mm(290, .2, .75), 4.62, .28)
    elif clip == 'Caminar_loop': [p(pata_(k % 2), .02 + .4165*k, .36, .1*(-1)**k) for k in range(5)]; [p(clac(1500)*.5, .10 + .833*k, .12) for k in range(3)]; p(tararea([('F5', 0, .8), ('A5', 1, .8), ('C6', 2, .8), ('A5', 3, .8)], .4165), .02, .15, 0, .2)
    elif clip == 'Correr_loop': [p(pata_(k % 2), .01 + .25*k, .46, .1*(-1)**k) for k in range(7)]; [p(ah(330, .08, .8), .12 + .5*k, .20) for k in range(3)]; p(fuu(1.4, 260, 900, .5), 0, .14)
    elif clip == 'Retirada_loop': [p(pata_(k % 2), .02 + .3835*k, .42, .1*(-1)**k) for k in range(5)]; p(mm(270, .12, 1.2), .3, .2); p(clac(1300), .75, .2)
    elif clip == 'Cuerpo_a_tierra': a, s0, r_ = I; p(chi_susto(), .16, .18, .1); p(alarma(), a, .36, 0, .3); p(ay(560, .5), a + .03, .46); p(tobogan(900, 300, .4, 0), a + .22, .18); p(caida(), s0, .95); p(clac(800), s0 + .02, .5); p(tela(.24), s0 + .12, .24); p(pajaro(1), 1.7, .10, .5, .4); p(pajaro(0), 1.95, .08, .5, .4); p(mm(300, .14, 1.35), 2.24, .30); p(mm(260, .12, 1.2), 2.6, .20); p(tela(.2), r_ + .1, .3); p(ah(280, .16, .8), r_ + .2, .22); [p(tela(.07), r_ + .95 + .14*k, .26) for k in range(4)]; p(mm(260, .2, .85), r_ + 1.0, .26); p(clac(1100), 4.45, .3)
    elif clip == 'Golpe_fuerte': h, s0 = I; p(porrazo(1.1), h, 1.0); p(ay(520, .4), h + .03, .5); p(chi_susto(), h + .05, .16, .1); p(fuu(.4, 700, 1900), h + .1, .3); p(caida(), s0, .95); p(clac(700), s0 + .04, .4, .2); p(estrellas(5), s0 + .32, .20, 0, .3); p(mm(300, .3, .8), s0 + .4, .22); p(mm(210, .22, 1.2), 1.36, .34); p(tela(.2), 1.6, .3); p(pata_(), 2.14, .4); p(clac(1000), 2.4, .4)
    elif clip == 'Aturdido_loop': p(estrellas(9, .20), .04, .24, 0, .3); p(tobogan(420, 520, 1.7, .13, 1.1), .02, .10); p(mm(270, .5, .8), .5, .26); p(chi(1, .7), 1.2, .12, .1)
    elif clip == 'Duerme_loop': [p(ronca(), a, .17) for a in (.2, 2.4)]; [p(chi(1, .6)*.7, a, .06, .1) for a in (1.7, 3.9)]; p(mm(260, .3, .9), 1.95, .16)
    elif clip == 'Victoria': a, b, me = I; p(tunk(.9), a, .8); p(vuela_(.32, 900, 2200), a + .02, .14); p(bum(.7, 3), a + .34, .55, 0, .4); p(brillitos(('F6', 'A6', 'C7', 'F7')), a + .38, .40, 0, .5); p(ah(400, .16, 1.3), a + .5, .32); p(ah(440, .16, 1.3), a + .74, .32); p(chi(4, 1.1), 1.3, .14, .1); p(tela(.24), b, .3); p(suspira(.4), b + .55, .28); p(alitas(.3), me, .16, .1); p(corazon(), me + .34, .36, 0, .5); p(oh(330, .24, 1.3), me + .20, .30); p(llora_(.8), me + .75, .30, 0, .3); p(mm(290, .4, 1.1), me + 1.4, .30); p(chi(3, 1.0), me + 1.0, .14, .1)
    elif clip == 'Muerte':
        h, ro, c1, c2 = I; p(porrazo(1.0), h, .9); p(ay(480, .4), h + .03, .46); [p(pata_(k), t, .3) for k, t in enumerate((.36, .68))]; p(ah(290, .24, .7), .62, .24); p(pisoton(), ro, .55); p(suspira(.5), ro + .2, .34); [p(petalo_(k), t, .30, -.15 + .05*k, .5) for k, t in enumerate((1.55, 1.72, 1.88, 2.02, 2.16, 2.30, 2.44, 2.58))]; p(aspira(.24, 380, 300), 2.8, .24); p(mm(270, .30, .8), 3.05, .28); p(fuu(.3, 700, 300), c1 - .3, .28); p(caida(), c1, 1.0); p(pum(82, 34, .5, 500), c1, .6); p(clac(700), c1 + .04, .34); p(alitas(.3), c1 - .36, .14, .2); p(chi(1, .8), c1 + .5, .20, .2); p(chi(2, .75, .14), 4.4, .18, .2); p(tela(.3), c2, .34); p(paso_bajo(trapo(), 900), c2 + .06, .7); p(chi(1, 1.2), 5.42, .20, .2); [p(pop(900, .05), 5.9 + .33*k, .10, .1, .3) for k in range(3)]

# ------------------------------------------------------------------------------ música: fa mayor, banda de pueblo. Tuba, clarinete, caja y platillo
AC = {'F': (5, 9, 0), 'Bb': (10, 2, 5), 'C': (0, 4, 7), 'Dm': (2, 5, 9), 'Gm': (7, 10, 2), 'Am': (9, 0, 4), 'A': (9, 1, 4), 'Eb': (3, 7, 10)}
BAJ = {'F': 29, 'Bb': 34, 'C': 36, 'Dm': 38, 'Gm': 31, 'Am': 33, 'A': 33, 'Eb': 27}
PROG, PROG_P, PROG_V = ['F', 'Bb', 'F', 'C', 'F', 'Dm', 'Gm', 'F'], ['Dm', 'Dm', 'Gm', 'A', 'Dm', 'Bb', 'A', 'Dm'], ['F', 'Am', 'Bb', 'C', 'F', 'Dm', 'Gm', 'C']
TEMA = [[('C5', 0, .9), ('A4', 1, .45), ('C5', 1.5, .45), ('F5', 2, 1.4), ('E5', 3.5, .4)], [('D5', 0, .9), ('F5', 1, .45), ('D5', 1.5, .45), ('A#4', 2, 1.8)], [('A4', 0, .45), ('A#4', .5, .45), ('C5', 1, .9), ('A4', 2, .9), ('F4', 3, .9)], [('G4', 0, 1.4), ('A4', 1.5, .45), ('G4', 2, 1.4), ('C5', 3.5, .4)],
        [('C5', 0, .9), ('A4', 1, .45), ('C5', 1.5, .45), ('F5', 2, .9), ('G5', 3, .9)], [('A5', 0, 1.4), ('F5', 1.5, .45), ('D5', 2, 1.8)], [('A#4', 0, .45), ('D5', .5, .45), ('G5', 1, .9), ('F5', 2, .45), ('E5', 2.5, .45), ('G5', 3, .9)], [('F5', 0, 1.8), ('C5', 2, .45), ('F5', 2.5, 1.2)]]
TEMA_P = [[('D5', 0, .45), ('D5', .75, .25), ('F5', 1, .9), ('E5', 2, .45), ('D5', 2.5, .45), ('A4', 3, .9)], [('D5', 0, .45), ('D5', .75, .25), ('F5', 1, .9), ('A5', 2, 1.8)], [('A#5', 0, .9), ('A5', 1, .45), ('G5', 1.5, .45), ('F5', 2, .9), ('D5', 3, .9)], [('E5', 0, 1.4), ('C#5', 1.5, .45), ('A4', 2, 1.8)],
          [('D5', 0, .45), ('F5', .5, .45), ('A5', 1, .9), ('D6', 2, 1.8)], [('A#5', 0, .9), ('F5', 1, .9), ('D5', 2, .9), ('F5', 3, .9)], [('E5', 0, .45), ('G5', .5, .45), ('A5', 1, .45), ('C#6', 1.5, .45), ('A5', 2, 1.8)], [('D6', 0, 1.8), ('A5', 2, .45), ('D5', 2.5, 1.2)]]
VALS = [[('C5', 0, 1.8), ('F5', 2, .9)], [('E5', 0, 1.8), ('C5', 2, .9)], [('D5', 0, .9), ('F5', 1, .9), ('A#5', 2, .9)], [('A5', 0, 1.8), ('G5', 2, .9)], [('A5', 0, 1.8), ('F5', 2, .9)], [('D5', 0, 1.8), ('F5', 2, .9)], [('G5', 0, .9), ('F5', 1, .9), ('D5', 2, .9)], [('E5', 0, 1.4), ('C5', 1.5, 1.2)]]
PICARO = [[('F4', 0), ('G#4', .75), ('A4', 1), ('C5', 2), ('A4', 3)], [('A#4', 0), ('D5', 1), ('C5', 2), ('B4', 3)], [('C5', 0), ('A4', .75), ('F4', 1), ('D4', 2), ('E4', 3)], [('G4', 0), ('E4', 1), ('C4', 2)]]
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
def musica(Z, t0, t1, tipo, vol):
    """tipo: marcha, pelea, vals, picaro, triste, nana o fiesta."""
    P_ = dict(marcha=.44, pelea=.36, vals=.40, picaro=.42, triste=.62, nana=.52, fiesta=.36)[tipo]; comp = 3 if tipo in ('vals', 'nana', 'triste') else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = k % 8; ac = (PROG_P if tipo == 'pelea' else PROG_V if comp == 3 else PROG)[c]; A = _voc(ac, 53); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.2, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo in ('marcha', 'fiesta'):
            for a, m in ((0, B_ + 12), (2, B_ + 7 if B_ > 31 else B_ + 19)): n(metal, m, a, .55, .40, -.2, .08); n(bajo, m, a, .5, .45, 0, .05); g(bombo(.7), a, .32)          # la tuba: um, pa
            for a in (1, 3): [n(acordeon, m, a, .30, .15, .25, .12) for m in A]; g(platillo_cerrado(.8), a, .16, .3)
            for a, v in ((0, .8), (1, .6), (1.5, .3), (1.75, .3), (2, .8), (3, .6), (3.25, .3), (3.5, .35), (3.75, .4)): g(caja(.6), a, .18*v, .12, .15)
            for q, a, d in TEMA[c]: n(clarinete, nota(q), a, d*.88, .40, -.12, .22); (n(flauta, nota(q) + 12, a, d*.8, .17, .25, .3) if k >= 4 or tipo == 'fiesta' else None); (n(metal, nota(q), a, d*.9, .26, .1, .3) if tipo == 'fiesta' else None)
            if c in (0, 4) and tipo == 'fiesta': g(crash(.6), 0, .24, .2, .3)
        elif tipo == 'pelea':
            for a in (0, 1.5, 2, 3.5): g(bombo(.9), a, .46)
            for a in (1, 3): g(caja(.9), a, .42, .1, .2)
            for a in (.5, 1.75, 2.5, 3.25, 3.5, 3.75): g(caja(.5), a, .15, .1, .15)
            for a in np.arange(0, 4, .5): n(bajo, B_ + 12*(a % 1 > 0), float(a), .42, .50, 0, .04); n(cuerdas, A[int(a*2) % 3], float(a), .3, .20, .3, .15, corto=True); g(platillo_cerrado(.6), float(a) + .25, .13, .3)
            n(metal, B_ + 12, 0, .8, .28, -.25, .15); n(metal, B_ + 12, 1.5, .4, .22, -.25, .15)
            for a in (1, 3): [n(acordeon, m, a, .24, .12, .25, .12) for m in A]
            if c in (0, 4): g(crash(.6), 0, .24, .2, .3)
            if c % 4 == 3: [g(timbal(140 - 14*q, .9), 3 + .25*q, .38, -.3 + .2*q) for q in range(4)]
            for q, a, d in TEMA_P[c]: n(metal, nota(q), a, d*.95, .38, -.12, .28); n(clarinete, nota(q) + (12 if k >= 8 else 0), a, d*.9, .28, .15, .2)
        elif tipo == 'vals':
            n(bajo, B_ + 12, 0, .9, .44, 0, .06); [n(acordeon, m, a, .5, .13, .2, .2) for a in (1, 2) for m in A]; [n(pizz, m + 12, a, .4, .12, -.2, .2) for a in (1, 2) for m in A[:2]]
            for q, a, d in VALS[c]: n(marimba, nota(q) + 12, a, d, .24, .1, .35); n(clarinete, nota(q), a, d*.95, .30, -.12, .3)
        elif tipo == 'picaro':
            for a in (0, 2): n(bajo, B_ + 12, a, .45, .46, 0, .05); g(bombo(.5), a, .16)
            for a in (1, 3): [n(pizz, m, a, .3, .20, .2, .15) for m in A]; g(madera(980, .05), a, .13, -.3, .2)
            for q, a in PICARO[c % 4]: n(clarinete, nota(q), a, .40, .34, -.1, .2); n(pizz, nota(q) + 12, a, .3, .26, .1, .2)
        elif tipo == 'nana':
            [n(marimba, m + 12, a, 1.2, .20, .15, .4) for m, a in zip(A, (0, 1, 2))]; n(cuerdas, B_ + 24, 0, 3, .16, 0, .5)
            for q, a, d in VALS[c]: n(campana, nota(q) + 12, a, d, .16, .05, .5); n(flauta, nota(q), a, d, .14, -.2, .5)
        elif tipo == 'triste':
            for m in A: n(cuerdas, m, 0, 3, .22, .1, .5)
            n(cuerdas, B_ + 24, 0, 3, .22, -.2, .4); n(punteo, A[0] + 12, 0, 1.6, .15, .2, .4); n(punteo, A[1] + 12, 1, 1.6, .15, .2, .4)
            for q, a, d in VALS[c]: n(clarinete, nota(q), a, d*1.05, .30, -.1, .5)
        k += 1

V_CALLA = ('Duerme_loop', 'La_foto')          # antes de estas escenas se corta el eco
def pista(video):
    import zorrillo_video as V
    T_ = V.tiempos(); G = V.guiones(T_)[video]; d = [V.cuadros_de(e)/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        f = al_video(e); c = e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.16):
            a = f(t)
            if -.05 < a < d[i] - .03 and v > 0:
                a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(G) - 1 or G[i + 1]['clip'] not in V_CALLA else .12))*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, c, T_)
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(G)]; s = lambda c, x=0.0: float(t0[j[c]]) + al_video(G[j[c]])(x); z = lambda c: float(t0[j[c] + 1]); mu = lambda a, b, tipo, v: musica(M, a, b, tipo, v)
    if video == 'ataques':
        mu(0, s('Te_vio', .46), 'marcha', .80); mu(s('Te_vio', 1.5), s('Chispazo', 1.5), 'pelea', .46); mu(s('Chispazo', 3.1), s('Mina', .1), 'pelea', .44); mu(s('Mina', 1.05), s('Mina', 2.68), 'picaro', .62); mu(s('Mina', 4.4), s('El_calcetin', .1), 'pelea', .44); mu(s('El_calcetin', .5), z('El_calcetin'), 'picaro', .72)
        mu(s('Culatazo'), s('Trinchera', 5.28), 'pelea', .44); mu(s('Cola_en_alto', 5.1), z('Cola_en_alto'), 'nana', .8); mu(s('Todo_el_cinturon', 1.0), s('Todo_el_cinturon', 5.0), 'pelea', .50); mu(s('Todo_el_cinturon', 5.4), z('Todo_el_cinturon') - .3, 'triste', .7); mu(s('Saludo'), total, 'fiesta', .62)
    else:
        mu(0, z('Idle_loop'), 'marcha', .80); mu(s('Se_bana', 0), s('Se_bana', 3.25), 'vals', .62); mu(s('Se_bana', 6.95), z('Se_bana'), 'vals', .7); mu(s('Colonia', .2), s('Colonia', 2.9), 'picaro', .72); mu(s('Puesto_guardado', .1), s('Puesto_guardado', 3.6), 'vals', .60); mu(s('Puesto_guardado', 3.75), s('Puesto_guardado', 6.1), 'triste', .95); mu(s('Puesto_guardado', 7.70), z('Puesto_guardado'), 'vals', .95)
        mu(s('La_foto', .3), s('La_foto', 5.5), 'triste', .85); mu(s('La_foto', 6.15), z('La_foto'), 'nana', 1.0); mu(s('Limpia_a_Margarita', .2), s('Limpia_a_Margarita', 3.4), 'picaro', .66); mu(s('Limpia_a_Margarita', 4.1), z('Limpia_a_Margarita'), 'vals', .8); mu(s('Malabares', .4), s('Malabares', 2.84), 'fiesta', .60); mu(s('El_calcetin_formado', .05), s('El_calcetin_formado', 2.7), 'picaro', .74); mu(s('El_calcetin_formado', 4.4), z('El_calcetin_formado'), 'marcha', .7); mu(s('Estornudo', 2.9), z('Estornudo'), 'picaro', .66)
        mu(s('Caminar_loop'), z('Retirada_loop'), 'marcha', .60); mu(s('Cuerpo_a_tierra', 3.0), z('Cuerpo_a_tierra'), 'picaro', .6); mu(s('Aturdido_loop'), z('Aturdido_loop'), 'picaro', .5); mu(s('Duerme_loop'), z('Duerme_loop'), 'nana', .95); mu(s('Victoria', 1.28), s('Victoria', 4.2), 'fiesta', .62); mu(s('Victoria', 4.4), z('Victoria'), 'vals', .85); mu(s('Muerte', 1.05), s('Muerte', 3.2), 'triste', .85); mu(s('Muerte', 5.3), total, 'nana', 1.0)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.95; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.0, .72)

def junta(video, salida, crf=25):
    import zorrillo_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.60:level=0:attack=2:release=60', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import zorrillo_video as V
        Z = Mezcla(12, False); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
