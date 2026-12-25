"""Sonido de los videos de la Pulga luchadora: la campana del ring, palmadas, resortes, la capa, picazón, ronchas que revientan, globos que se desinflan, la voz de
La Picazón (ronca y teatral), la de Roncha (aguda y con prisa: es quien cuenta «¡uno! ¡dos!»), una tribuna de pulguitas y música propia: guitarra de púa rápida con
metales en modo frigio para pelear, su tema de entrada con palmas, uno pícaro, una canción de cuna, y el mismo tema de entrada en cajita de música para el final.
El gato se queja con sus propios sonidos del juego. Cuando Roncha cuenta, la música se calla.

Lo usa pulga_video.py junta. Escuchar una escena sola: python3 herramientas/pulga_sonido.py Manazo salida.wav
Medir si cada golpe se oye en un teléfono: python3 herramientas/pulga_sonido.py ataques pista.wav; python3 herramientas/pulga_sonido.py mide ataques pista.wav
"""
import functools
from caracol_sonido import *
from caracol_sonido import _voc
from comando_sonido import papel
from zorrillo_sonido import tierra
from sinte import bombo, caja, platillo_cerrado, platillo_abierto, pandero, timbal, timpani, clarinete, metal, chip, coro
import pulga_ataques as K
G = K.GOLPES

# ------------------------------------------------------------------------------ La Picazón: ronca, teatral, siempre como si hubiera público
def pica(tx, k=1.0, ronco=.30, gar=1.16): return pico(CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], gar, ronco, .15))
def ja_(n=1, f=1.0, cada=.17): return une_(*[(pica([('j', .035, 300*f, 320*f), ('a', .115, 350*f*(1 - .05*i), 280*f*(1 - .05*i))], ronco=.45), i*cada, 1 - .10*i) for i in range(n)])
def tu(): return pica([('t', .05, 300, 300), ('u', .30, 380, 300)], ronco=.4)
def toma(k=1.0): return pica([('t', .045, 300, 300), ('o', .10, 330, 350), ('m', .055, 340, 350), ('a', .20, 390, 270)], k, .45)
def ole(k=1.0): return pica([('o', .13, 300, 340), ('l', .06, 350, 370), ('e', .26, 410, 300)], k, .35)
def mia(k=1.0): return pica([('m', .07, 290, 320), ('i', .13, 370, 420), ('a', .22, 400, 290)], k, .35)
def arriba(): return pica([('a', .09, 290, 310), ('r', .07, 310, 320), ('i', .12, 350, 390), ('b', .045, 380, 390), ('a', .30, 430, 330)], 1.0, .45)
def ahi_va(): return pica([('a', .10, 290, 320), ('i', .12, 340, 360), ('b', .045, 350, 360), ('a', .26, 400, 300)], 1.0, .4)
def gr(seg=.5, a=230, b=380): return pica([('m', seg*.4, a, (a + b)/2), ('e', seg*.6, (a + b)/2, b)], 1.0, .8)
def mm_(a=250, b=210, seg=.3, c=None): return pica([('m', seg*.45, a, (a + b)/2 if c is None else c), ('m', seg*.55, (a + b)/2 if c is None else c, b)], 1.0, .2)
def uf_(): return pica([('u', .10, 330, 260), ('j', .14, 230, 200)], 1.0, .6)
def ay_(k=1.0): return pica([('a', .12, 420, 460), ('i', .20, 440, 260)], k, .5)
def aah(seg=.6): return pica([('a', seg*.3, 280, 340), ('a', seg*.7, 330, 210)], 1.0, .25)
def grito(seg=.6): return pica([('a', seg*.35, 380, 560), ('a', seg*.65, 560, 430)], 1.0, .7)
def beso(k=0): n, t = T(.13); return pico(mix(sen(barrido(.13, 900 + 90*k, 2300 + 160*k, 1.8))*np.sin(np.pi*t/.13)**2*.8, en(.095, pop(980 + 60*k, .05)), paso_banda(ruido(n, 3 + k), 1500, 5200)*np.sin(np.pi*t/.13)*.10))
TEMA = [('E4', 0, .4), ('E4', .5, .2), ('E4', .75, .2), ('G#4', 1, .9), ('B4', 2, 1.4), ('C5', 3.5, .4), ('B4', 4, .9), ('A4', 5, .4), ('G#4', 5.5, .4), ('A4', 6, 1.8)]
def tararea_(notas, paso, k=1.0): return une_(*[(pica([('m', d*paso*.35, N_(q)*k*.97, N_(q)*k), ('u', d*paso*.65, N_(q)*k, N_(q)*k*.985)], 1.0, .10, 1.1), a*paso, .9) for q, a, d in notas])

# ------------------------------------------------------------------------------ Roncha: diez veces más chico y con diez veces más ganas
def ron(tx, k=1.0): return pico(CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], 1.50, .08, 0.0))
def uno(k=1.0): return ron([('u', .12, 520, 600), ('n', .07, 600, 590), ('o', .24, 600, 440)], k)
def dos(k=1.0): return ron([('d', .045, 520, 540), ('o', .19, 620, 640), ('s', .13, 600, 600)], k)
def tres(k=1.0): return ron([('t', .05, 560, 560), ('r', .06, 600, 620), ('e', .22, 700, 640), ('s', .15, 600, 600)], k)
def relevo(k=1.0): return ron([('r', .07, 460, 480), ('e', .09, 520, 540), ('l', .05, 540, 560), ('e', .16, 640, 660), ('b', .045, 600, 600), ('o', .34, 640, 440)], k)
def relevo_p(): return pica([('r', .08, 260, 270), ('e', .10, 300, 320), ('l', .06, 320, 340), ('e', .20, 420, 440), ('b', .05, 400, 400), ('o', .42, 430, 280)], 1.0, .55)
def si_(k=1.0): return ron([('s', .07, 600, 600), ('i', .18, 660, 860)], k)
def yo(n=2): return une_(*[(ron([('i', .035, 560, 600), ('o', .10, 680, 600)]), .17*i, 1.0) for i in range(n)])
def noo(seg=.4): return ron([('n', .07, 560, 580), ('o', seg*.4, 640, 600), ('o', seg*.6, 600, 400)])
def ji_(n=3, f=1.0, cada=.095): return une_(*[(ron([('j', .022, 660, 660), ('i', .055, 760*f*(1 - .05*i), 660*f*(1 - .05*i))]), i*cada, 1 - .10*i) for i in range(n)])
def yuju_(seg=.55): return ron([('i', .08, 560, 700), ('u', .12, 740, 840), ('u', max(.05, seg - .20), 900, 700)])
def aa(seg=.4, a=620, b=860): return ron([('a', seg*.4, a, b), ('a', seg*.6, b, b*.86)])
def fuerza(seg=.8): return ron([('m', seg*.4, 480, 560), ('i', seg*.6, 560, 820)])*np.linspace(.5, 1, int(seg*.4*SR) + int(seg*.6*SR))
def oh_r(): return ron([('o', .17, 560, 430)])
def lloro(seg=.5): return ron([('u', seg*.5, 560, 640), ('u', seg*.5, 640, 430)])*.9

@functools.lru_cache(None)
def tribuna(seg=1.0, sem=2):
    """Una tribuna de pulguitas: muchas vocecitas que no se ponen de acuerdo."""
    r = R_(sem); q = []
    for i in range(9): s = seg*r.uniform(.55, .95); f = r.uniform(620, 1150); q.append((pico(CM.habla([('e', s*.4, f*.9, f*1.08), ('e', s*.6, f*1.08, f*.86)], float(r.uniform(1.6, 1.95)), .05, .3)), float(r.uniform(0, seg*.22)), float(r.uniform(.45, 1))))
    return pico(une_(*q))
def cosquilla(n=5, cada=.07, sem=1): r = R_(sem); return une_(*[(pico(chillido(float(r.uniform(1700, 2500)), float(r.uniform(2300, 3300)), .05)), cada*i, float(r.uniform(.5, 1))) for i in range(n)])

# ------------------------------------------------------------------------------ el ring
def ding(v=1.0, seg=1.1): n, t = T(seg); return pico(sum(a*np.sin(2*np.pi*f*t + p)*np.exp(-t/c) for f, a, c, p in ((1046, 1.0, .34, 0), (1052, .6, .30, 1), (2093, .55, .20, .4), (2790, .45, .16, .9), (4310, .30, .09, .2), (6120, .18, .05, .7), (523, .35, .40, .1))) + .6*metalico(2600, seg, (1, 1.7, 2.6), 30)[:n]*np.exp(-t/.02))*v
def campana_ring(n=3, cada=.17): return une_(*[(ding(1.0, 1.0), cada*i, 1.0) for i in range(n)])
def palmada(f=1.0): return pico(mix(cachetada(), aplauso(.9)*.8, golpe_seco(300*f, 130, .06, .7, 4200)*.6))
def lona(f=1.0): return pico(np.tanh(mix(pum(118*f, 34, .55, 800)*1.1, golpe_seco(200*f, 60, .16, .8, 2200)*.8, en(.05, trapo())*.35, en(.09, pico(paso_banda(ruido(int(.25*SR), 6), 180, 900)*forma(int(.25*SR), .01, .08))*.4))*1.4))          # el piso del ring: retumba hueco
def boing_(f0=150, f1=520, seg=.34): n, t = T(seg); return pico((sen(barrido(seg, f0, f1, .6)*(1 + .10*np.sin(2*np.pi*19*t)*np.exp(-t/.14))) + .35*sen(2.02*barrido(seg, f0, f1, .6)))*np.minimum(t/.004, 1)*np.exp(-t/(seg*.42)))
def capa_(seg=.35, f=1.0): n, t = T(seg); fl = np.abs(np.sin(2*np.pi*(9*f*t + 6*t*t)))**.7; return pico((paso_banda(ruido(n, 7), 260, 2600)*(.35 + .65*fl))*np.minimum(t/.04, 1)*np.minimum((seg - t)/.07, 1).clip(0, 1))
def latigo(): return pico(mix(ras(.05, 5200), en(.004, golpe_seco(900, 300, .05, .9, 7000))*.9, en(.01, capa_(.16, 2))*.35))
def cuero(): return pico(mix(tela(.18)*.7, en(.07, ras(.06, 2600))*.6, en(.10, tin(1980, .4))*.5, en(.02, metalico(900, .12, (1, 1.6, 2.4), 26))*.4))
def rasca(seg=1.0, hz=12, f=2300, sem=3):
    """Uñas rápidas: la picazón se oye."""
    r = R_(sem); return une_(*[(ras(.055, f*float(r.uniform(.8, 1.3)))*(1 if k % 2 else .72), k/hz + float(r.uniform(0, .010)), float(r.uniform(.6, 1))) for k in range(max(1, int(seg*hz)))])
def comezon(seg=1.0, f=2600):
    """El brillo que pica: un enjambre de puntitos que tiemblan."""
    n, t = T(seg); r = R_(8); x = sum(np.sin(2*np.pi*np.cumsum(f*q*(1 + .05*np.sin(2*np.pi*h*t + q*9)))/SR)*(.5 + .5*np.sign(np.sin(2*np.pi*(h + 7)*t + q))) for q, h in zip(r.uniform(.8, 1.5, 5), r.uniform(11, 19, 5))); return pico(paso_alto(x, 900)*np.minimum(t/.08, 1)*np.minimum((seg - t)/.15, 1).clip(0, 1))
def polvo(seg=.6): return pico(mix(pssh(seg, .05, 1400, 6500)*.8, en(.05, comezon(seg*.8, 3200))*.35))
def crece_(seg=1.0, f0=170, f1=560): n, t = T(seg); f = barrido(seg, f0, f1, 1.3)*(1 + .04*np.sin(2*np.pi*9*t)); return pico((sen(f) + .30*sen(2*f) + .5*globo(seg, f0*2, f1*1.8)[:n])*np.minimum(t/.04, 1)*np.minimum((seg - t)/.03, 1).clip(0, 1))
def revienta(k=0, v=1.0): return pico(np.tanh(mix(pop(300 - 22*k, .11)*1.0, crac(k)*.8, plaf(1.2 - .06*k)*.9, pum(150 - 8*k, 48, .22, 1000)*.6, en(.02, comezon(.30, 2900))*.25)*1.3))*v
def infla(k=0): n, t = T(.22); return pico(mix(pico(paso_banda(ruido(n, 4), 700, 3400)*np.sin(np.pi*t/.22))*.6, crece_(.22, 190 + 60*k, 300 + 95*k)*.8))
def desinfla(seg=1.44):
    """Un globo suelto: pedorreta que sube, baja y se va apagando mientras da vueltas."""
    n, t = T(seg); r = R_(3); f = np.interp(t, np.linspace(0, seg, 14), r.uniform(260, 640, 14))*(1 - .35*t/seg)*(1 + .06*np.sin(2*np.pi*23*t)); x = np.tanh(signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*2.0); la = .55 + .45*np.sign(np.sin(2*np.pi*(46 - 18*t/seg)*t)); return pico((paso_banda(x, 320, 3200)*la + .55*paso_banda(ruido(n, 6), 1300, 6500))*np.minimum(t/.02, 1)*np.linspace(1, .45, n)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def meteoro(seg=.8): n, t = T(seg); return pico(mix(tobogan(2100, 260, seg, .015, 9, .8)*.7, pico(paso_banda(ruido(n, 9), 150, 1500)*(t/seg)**1.6)*.9))
def bomba(): return pico(np.tanh(mix(explota()*1.0, pum(150, 24, 1.3, 520)*1.2, crac(1)*.9, lona(.7)*.9, en(.06, tierra())*.6)*1.25))
def jabon(seg=1.0, sem=2): r = R_(sem); return une_(*[(pico(mix(pop(float(r.uniform(700, 1500)), .05), ras(.09, float(r.uniform(900, 1500)))*.7)), float(a), float(r.uniform(.4, 1))) for a in np.arange(0, seg - .08, .085)])
def bolsa_(): return pico(mix(papel(.32), en(.05, hojas(.26, 18, .3))*.7, en(.10, golpe_seco(240, 120, .06, .5, 1600))*.4))
def lapiz(seg=1.0): r = R_(5); return une_(*[(ras(float(r.uniform(.05, .10)), float(r.uniform(2600, 4200))), float(a), float(r.uniform(.5, 1))) for a in np.arange(0, seg - .08, .105)])
def timbre(): return pico(mix(golpe_seco(330, 150, .07, .8, 3000), madera(640, .08)*.8, en(.02, tin(1568, .3))*.25))
def pasito(k=0): return pico(mix(golpe_seco(190 + 24*k, 90, .06, .7, 2300), ras(.03, 3000)*.25, en(.02, madera(900, .03))*.2))
def patas_(seg, hz=16, f=760): return une_(*[(pop(f + 90*(i*7 % 5), .03)*(.4 + .6*((i*13 % 7)/6)), i/hz, 1.0) for i in range(int(seg*hz))])
def giro_(seg, v0=2.0, v1=4.5, f=1.0): n, t = T(seg); ph = np.cumsum(barrido(seg, v0, v1))/SR; return pico(paso_banda(ruido(n, 4), 260*f, 1900*f)*(np.maximum(0, np.sin(2*np.pi*ph))**1.6)*np.linspace(.5, 1, n)*np.minimum(t/.03, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def loros(n=6, cada=.17): return une_(*[(pajaro(i % 3)*.6, i*cada, .8) for i in range(n)])
def zeta_(k=0): n = int(.95*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n, 4) + .9*signal.sawtooth(2*np.pi*(92 + 8*k)*t), 260, 1900)*(.55 + .45*signal.square(2*np.pi*27*t, .5))*np.sin(np.pi*t/.95)**.8)

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, c):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    g = G.get(c, ()); r, z = .26, -.20; R_o = -.32; cae = lambda t, v=.75: (p(caida(), t, v, r), p(lona(1.1), t + .01, .30, r))
    grita = lambda t, v=.30, k=0: p(miau(k), t, v, r)
    if c == 'Idle_loop': p(ding(), .10, .34, 0, .4); p(capa_(.4), .42, .12, z); p(ja_(2), 1.10, .36, z); p(tin(2093, .5), 1.55, .08, z); p(ji_(2), 2.05, .15, R_o); p(capa_(.35), 2.55, .10, z); p(tribuna(.9), 2.70, .13, .3, .5)
    elif c == 'Te_vio': p(crac_(), .44, .26, .1); p(tobogan(420, 1300, .22, .02, 9), .46, .24); p(pica([('e', .12, 330, 420), ('j', .06, 380, 380)], ronco=.5), .50, .40, z); p(oh_r(), .62, .18, R_o); p(boing_(150, 640, .36), .84, .46, z); p(fuu(.5, 400, 2200, .3), .88, .28); p(capa_(.6), .95, .20); p(yuju_(.45), 1.00, .16, R_o); p(meteoro(.34), 1.28, .16); p(lona(), 1.62, .85, 0, .25); p(uf_(), 1.68, .20, z); p(tu(), 1.98, .62, z, .3); [p(ding(), 2.28 + .17*i, .30, 0, .4) for i in range(3)]; p(tribuna(.7), 2.30, .14, .3, .5)
    elif c == 'Manazo': h = g[0]; p(capa_(.3), .22, .14, z); p(gr(.34, 240, 320), .36, .24, z); p(fuu(.20, 500, 3200, .8), h - .17, .50, 0); p(toma(), h - .13, .44, z); p(np.tanh(mix(palmada(.9)*1.1, porrazo(.9)*.7)*1.2), h, .95, r); p(crac(1), h, .34, r); grita(h + .05); p(ji_(2), h + .42, .13, R_o)
    elif c == 'Patadas':
        h = g[0]; [p(pasito(k), .34 + .11*k, .24 + .04*k, z) for k in range(4)]; p(boing_(160, 560, .30), .80, .40, z); p(arriba(), .66, .46, z); p(fuu(.26, 400, 2800, .8), h - .24, .46); p(np.tanh(mix(porrazo(1.5), golpe_seco(210, 70, .16, .9, 2600)*.9, en(.03, porrazo(1.1))*.8)*1.35), h, 1.0, r, .25); grita(h + .04, .38, 1); p(tobogan(480, 1500, .5, .03, 8), h + .06, .13, r); p(aire_gato(.5), h + .22, .15, r); p(boing_(240, 130, .24), 1.72, .42, z); p(lona(1.2), 1.72, .50, z); p(uf_(), 1.76, .26, z); cae(h + .78, .80); p(ji_(3), 2.10, .14, R_o)
    elif c == 'Resortera':
        a, h, b = 1.30, g[0], 2.36; p(oh_r(), .22, .14, R_o); p(estira(.95, 90, 300), .34, .34, z); p(fuerza(.85), .42, .26, R_o); p(gr(.7, 220, 330), .52, .16, z); p(np.tanh(mix(suelta()*1.0, boing_(130, 760, .42)*.8, latigo()*.5)*1.2), a, .85, z); p(fuu(.24, 700, 4400, .5), a, .45, 0); p(ahi_va(), a - .02, .42, z); p(np.tanh(mix(porrazo(1.7), pum(150, 34, .5, 900)*.7)*1.35), h, 1.0, r, .3); grita(h + .04, .40, 2); cae(h + .80, .85); p(loros(6), h + 1.0, .11, r); p(noo(.4), h + .10, .16, R_o); p(boing_(180, 380, .2), 2.10, .20); p(lona(1.3), b, .40, z); p(ja_(2, .95), 2.55, .28, z)
    elif c == 'Plancha':
        a, h = .46, g[0]; p(gr(.26, 230, 300), .16, .18, z); p(np.tanh(mix(boing_(110, 900, .5), suelta()*.6)*1.2), a, .75, z); p(fuu(.55, 300, 3600, .2), a, .45); p(capa_(.5), a + .1, .18); p(maulla(.26, 1.15), .86, .22, r); p(mm_(300, 330, .22), .72, .0); p(maulla(.24, 1.3), 1.30, .20, r); p(tobogan(2500, 420, h - 1.28, .012, 9, .9), 1.28, .30, .1); p(grito(.62), h - .66, .26, 0); p(np.tanh(mix(lona(.9)*1.2, porrazo(1.7), pum(130, 30, .8, 700)*.9)*1.4), h, 1.0, r*.5, .35); p(miau(1), h + .05, .34, r); p(uf_(), h + .20, .20, z); p(ji_(3), h + .55, .16, R_o); p(maulla(.34, .8), h + .75, .16, r)
        p(boing_(140, 620, .34), 3.10, .42, 0); p(arriba(), 3.06, .34, z); p(giro_(.45, 4, 6), 3.16, .26); p(lona(1.25), 3.66, .45, z); p(capa_(.3), 3.62, .12, z)
    elif c == 'Avion':
        a, b = g[0], 2.42; p(pasito(1), .30, .22, z); p(pasito(3), .46, .24, z); p(mm_(260, 330, .32), .40, .30, z); [p(palmada(1.0 + .1*k), a + .035*k, .80, r) for k in range(4)]; p(porrazo(.8), a, .45, r); grita(a + .16, .26, 1); p(gr(.45, 230, 400), a + .14, .26, z); p(giro_(1.12, 1.4, 5.2), a + .20, .62); p(capa_(1.0, 1.4), a + .25, .16); p(maulla(.42, 1.0), 1.55, .22, r); p(maulla(.42, 1.25), 1.98, .24, r); p(yuju_(.8), 1.46, .20, R_o); p(ole(), b - .10, .50, z); p(np.tanh(mix(fuu(.36, 500, 4200, .3), suelta()*.7)*1.2), b, .72, 0); p(tobogan(500, 1700, .5, .03, 8), b + .02, .15, r); p(aire_gato(.5), b + .12, .20, r); p(np.tanh(mix(caida(), lona(.95))*1.4), 3.02, .95, r, .25); p(crac(2), 3.02, .40, r); grita(3.08, .28, 2); p(loros(4), 3.15, .10, r); p(tobogan(620, 420, .5, .08, 6), 2.72, .10, z)
    elif c == 'Cuenta_de_tres':
        p(boing_(150, 640, .32), .64, .44, z); p(maulla(.24, 1.25), .84, .22, r)
        for i, h in enumerate(g): p(fuu(.13, 700, 3200, .8), h - .13, .30); p(np.tanh(mix(porrazo(1.0 + .3*i), golpe_seco(240 - 30*i, 80, .13, .9, 2600))*1.3), h, .80 + .10*i, r); p((uno, dos, tres)[i](), h + .07, .74, R_o, .3); grita(h + .12, .16 + .05*i, i); p(boing_(170, 600 + 60*i, .26), h + .10, .26 if i < 2 else 0, z)
        [p(ding(), g[2] + .30 + .16*i, .42, 0, .45) for i in range(3)]; p(loros(6), g[2] + .35, .12, r); p(ja_(3, 1.05), 2.98, .34, z); p(tribuna(.8), g[2] + .40, .16, .3, .5)
    elif c == 'Capazo':
        a, b = g; p(tela(.2), .24, .22, z); p(capa_(.3), .40, .22, z); p(mm_(260, 380, .34), .44, .28, z); p(giro_(.95, 1.8, 5.6, 1.1), .78, .64); p(capa_(.95, 1.7), .78, .34); p(yuju_(1.05), .82, .24, R_o); p(np.tanh(mix(latigo(), cachetada())*1.2), a, .80, r); grita(a + .04, .24, 0); p(np.tanh(mix(latigo(), porrazo(1.1))*1.3), b, .98, r); grita(b + .04, .32, 1); p(fuu(.3, 1800, 500, .3), b + .02, .30, r); p(tobogan(460, 900, .34, .03, 8), b + .06, .10, r); p(ole(1.05), 1.98, .40, z); p(oh_r(), 2.10, .14, R_o); p(capa_(.35), 2.05, .16, z)
    elif c == 'Cinturonazo':
        h = g[0]; p(cuero(), .28, .50, z); p(mm_(250, 340, .26), .30, .24, z); p(giro_(.58, 2.6, 5.0, 1.3), .46, .56, 0); p(une_(*[(tin(1976 + 60*i, .2), q, .6) for i, q in enumerate((0, .22, .38, .49))]), .50, .13, z); p(fuu(.17, 600, 3600, .85), h - .16, .50); p(toma(1.06), h - .15, .42, z); p(np.tanh(mix(metalico(760, .7, (1, 1.52, 2.31, 3.4, 4.7), 9)*.8, cachetada()*1.0, porrazo(1.1)*.8, ding()*.35)*1.3), h, 1.0, r, .3); grita(h + .05, .32, 1); p(si_(), h + .10, .16, R_o); p(brillitos(('E6', 'G#6', 'B6')), h + .34, .15, r); p(maulla(.4, .85), h + .52, .22, r); p(cuero()*.8, 1.62, .26, z)
    elif c == 'Pica_pica':
        a, h = 1.16, g[0]; p(tela(.16), .22, .18, z); p(ras(.12, 1500), .36, .24, z); p(mm_(260, 320, .3), .40, .24, z); p(ji_(2), .62, .14, R_o); p(CM.inhala(.40), .72, .34, z); p(mix(CM.exhala(.5)*.9, polvo(.7)), a, .72, 0); p(comezon(.9), a + .16, .24, .15); p(pop(700, .06), h, .34, r); p(crac(4), h, .16, r); p(achis(), 2.02, .42, r); p(maulla(.36, 1.1), 1.72, .18, r); p(rasca(.9, 11, 1900, 4), 2.24, .36, r); p(ja_(3, 1.1, .15), 2.60, .22, z); p(achis(), 3.05, .28, r)
    elif c == 'Ronchas':
        p(rasca(.30, 16, 2600), .30, .24, z); p(ji_(2), .20, .12, R_o)
        for i, q in enumerate((.70, .82, .94, 1.06)): p(palmada(.8 + .1*i), q, .44, z); p(pum(120, 44, .2, 900), q, .34, z)
        for i, h in enumerate(g): p(crece_(h - 1.12 - .02*i, 150 + 20*i, 420 + 60*i), 1.10 + .02*i, .13, -.2 + .15*i); p(revienta(i), h, .60 + .08*i, r); p(crac(i), h, .22, r); grita(h + .05, .13 + .05*i, i) if i % 2 == 0 else None
        p(mm_(280, 380, .3), 1.30, .22, z); p(maulla(.3, 1.2), 1.55, .16, r); p(ja_(3, 1.05), 2.86, .30, z); p(rasca(.5, 10, 1700, 6), 2.95, .22, r); cae(3.02, .30)
    elif c == 'Roncha_mayor':
        a, h, q = 1.02, *g; p(rasca(.62, 15, 2500), .28, .34, z); p(comezon(.7), .34, .22, z); p(gr(.5, 240, 400), .40, .22, z); p(ahi_va(), a - .12, .36, z); p(fuu(.34, 700, 2800, .3), a, .46); p(comezon(.4, 3000), a, .26); p(np.tanh(mix(cachetada(), pop(420, .1), porrazo(.7)*.7)*1.2), h, .92, r); p(crac(3), h, .30, r); grita(h + .05, .26); p(crece_(q - h - .42, 110, 640), h + .36, .40, r); p(rasca(.8, 10, 1800, 7), h + .62, .28, r); p(maulla(.4, 1.15), 2.55, .22, r); p(ji_(4, 1.1), 2.2, .14, R_o); p(oh_r(), 3.0, .16, R_o); p(np.tanh(mix(revienta(4)*1.2, pum(150, 36, .5, 900), pop(180, .16))*1.35), q, 1.0, r, .3); p(miau(2), q + .06, .32, r); p(ja_(2), q + .42, .30, z); p(loros(4), q + .30, .10, r)
    elif c == 'Destello':
        h = g[0]; [p(ras(.10, 2300), q, .26, z) for q in (.30, .44, .58)]; p(CM.exhala(.2), .16, .24, z); p(mm_(280, 360, .3), .62, .28, z); p(tobogan(900, 3000, .34, .01, 14), h - .36, .14, z); p(np.tanh(mix(ding(), brillitos(('E6', 'B6', 'E7', 'G#7'))*.9, pssh(.6, .01, 2600, 9800)*.8, crac(0)*.6)*1.2), h, .92, 0, .4); p(tin(2637, 1.2), h + .02, .28, .1, .5); grita(h + .10, .30, 1); p(maulla(.4, 1.1), h + .62, .22, r); p(ole(), h + .34, .34, z); p(ji_(3), h + .80, .13, R_o); p(maulla(.36, .9), 2.72, .18, r); [p(q, t, .13, r) for q, t in pasos_g(2.10, 2.90, .22)]
    elif c == 'Ola_de_picazon':
        h, l = g; p(rasca(.34, 14, 2500), .16, .30, z); p(pica([('m', .42, 240, 300), ('i', .56, 300, 520)], ronco=.9), .28, .42, z); p(comezon(1.05, 2200), .22, .26, z); p(oh_r(), .60, .15, R_o); p(grito(.42), h - .30, .46, z); p(np.tanh(mix(lona(.8)*1.2, pum(140, 32, .8, 800), crac(2)*.7)*1.4), h, 1.0, z*.5, .35); p(fuu(.9, 260, 2400, .3), h + .02, .50); p(comezon(1.0, 2900), h + .05, .34, .1); p(np.tanh(mix(porrazo(.8), revienta(1)*.6)*1.1), l, .70, r); grita(l + .04, .28, 2); p(rasca(.75, 11, 1800, 5), l + .20, .30, r); p(aah(.7), 2.05, .36, z)
    elif c == 'Cuatro_esquinas':
        a, h = .34, g[0]; p(mm_(260, 360, .24), .10, .22, z); [p(mix(pop(520 + 90*i, .08), comezon(.2, 2600 + 200*i)*.4), a + .045*i, .40, -.3 + .2*i) for i in range(4)]; p(brillitos(('E6', 'G6', 'B6', 'D7')), a + .02, .16); [p(ja_(2, 1.0 + .10*i, .15), .74 + .09*i, .16, -.35 + .25*i, .4) for i in range(4)]; p(maulla(.26, 1.2), 1.18, .20, r); p(boing_(150, 760, .32), 1.64, .44); p(ahi_va(), 1.60, .34, z); p(fuu(.26, 500, 3600, .8), 1.68, .50); p(np.tanh(mix(porrazo(1.6), palmada()*.9, en(.03, palmada(.8))*.7, pum(140, 36, .5, 900)*.8)*1.4), h, 1.0, r, .3); p(crac(1), h, .45, r); grita(h + .05, .36, 0); [p(pop(420 - 40*i, .07), h + .30 + .05*i, .18, -.2 + .2*i) for i in range(4)]; p(loros(5), h + .55, .10, r); p(lona(1.25), 2.62, .36, z); p(ji_(3), 2.75, .13, R_o)
    elif c == 'Invasion':
        h = g[0]; p(silbido([('E6', .10), ('B6', .16)]) if False else tobogan(1500, 2700, .26, .01, 9), .30, .30, z); p(arriba(), .42, .40, z); p(tribuna(1.1, 3), .66, .30, -.1); p(patas_(1.15, 22), .62, .34, -.05); p(relevo(1.1), .92, .18, R_o); p(une_(*[(boing(300 + 60*(i % 4), 700 + 70*(i % 5), .10), .055*i, .7) for i in range(9)]), h - .30, .26, .1); p(np.tanh(mix(*[en(.028*i, palmada(1.1 + .08*i))*.6 for i in range(6)], porrazo(.9))*1.25), h, .92, r); grita(h + .05, .28, 1); p(cosquilla(12, .075), h + .16, .22, r); p(tribuna(.9, 5), h + .10, .24, r); p(rasca(.8, 13, 2100, 8), h + .15, .24, r); p(maulla(.5, 1.3), h + .45, .24, r); p(patas_(.9, 20, 680), 2.86, .26, 0); p(tribuna(.7, 6), 3.0, .14, -.1); p(maulla(.36, .85), 3.05, .16, r); p(ja_(2), 3.5, .28, z)
    elif c == 'Caida_del_siglo':
        h = g[-1]; p(gr(.5, 220, 340), .22, .30, z); p(estira(.42, 80, 210), .46, .24, z); p(np.tanh(mix(lona(.85), boing_(100, 1100, .6)*.9, suelta()*.6)*1.35), .98, .95, z, .3); p(fuu(.8, 260, 4200, .15), 1.0, .50); p(grito(.7), 1.02, .34, 0, .4); p(yuju_(.6), 1.12, .18, 0, .4)
        for i, q in enumerate((1.36, 2.12, 2.88)): p((tres, dos, uno)[i](), q, .62, R_o, .45); p(mix(timpani(58 + 6*i, .9), bombo(.9)*.6), q, .50 + .08*i, 0, .4)
        p(maulla(.26, 1.2), 1.72, .16, r); p(maulla(.26, 1.35), 2.46, .18, r); p(redoble(.80), h - .86, .20, 0); p(meteoro(.80), h - .82, .42, 0); p(bomba(), h, 1.0, 0, .5); p(crac(2), h, .5, 0); grita(h + .10, .34, 1); p(aire_gato(.6), h + .24, .18, r); cae(h + .86, .75); p(tierra(), h + .30, .34); [p(golpe_seco(260 - 20*i, 120, .06, .7, 2400), h + .55 + .16*i, .13, .3*(-1)**i) for i in range(5)]
        p(pica([('m', .24, 300, 360), ('m', .22, 330, 260)], ronco=.5), 4.72, .26, z); [p(capa_(.14, 2), 4.62 + .27*i, .16, z) for i in range(5)]; p(oh_r(), 4.95, .20, R_o); p(fuerza(.7), 5.30, .28, R_o); p(estira(.62, 110, 330), 5.42, .30, z); p(np.tanh(mix(pop(200, .18), pop(420, .09), suelta()*.5)*1.3), 6.08, .85, z); p(tobogan(420, 1100, .3, .02, 9), 6.10, .14, z); p(lona(1.2), 6.58, .46, z); p(uf_(), 6.62, .28, z); p(ja_(3), 6.98, .42, z); p(tribuna(.7), 6.95, .20, .2, .5)
    elif c == 'Relevo':
        a, h = .80, g[-1]; p(aah(.4), .10, .30, z); p(tela(.14), .52, .12, z); p(palmada(1.1), a, .85, z, .3); p(relevo_p(), a + .05, .70, z, .3); p(si_(1.05), 1.16, .30, R_o); p(tribuna(.8), .98, .20, .3, .5)
        for i, q in enumerate((1.42, 1.66, 1.90)): p(infla(i), q - .02, .46 + .08*i, -.1)
        p(fuerza(.42), 1.98, .22, -.1); p(rueda(.34, 4, 9), 2.24, .60, 0); p(yuju_(.4), 2.26, .24, 0); p(np.tanh(mix(porrazo(1.8), boing_(110, 420, .4)*.8, pum(140, 30, .7, 800))*1.4), h, 1.0, r, .3); p(crac(3), h, .50, r); p(miau(1), h + .05, .40, r); p(tobogan(420, 1500, .6, .03, 8), h + .06, .15, r); cae(h + .92, .80); p(rueda(.40, 7, 4), h + .02, .30, .3)
        p(pop(620, .08), 2.96, .34, .2); p(desinfla(1.44), 2.98, .60, .0); p(aa(.5), 3.05, .20, .2); p(oh_r(), 4.0, .14, 0); p(mix(pop(260, .10), golpe_seco(200, 90, .08, .6, 1500)), 4.42, .50, z); p(ay_(.95), 4.46, .22, z); p(yo(2), 4.72, .30, R_o); p(ja_(2), 5.05, .32, z); p(corazon_(0), 5.0, .16, z, .4); p(corazon_(1), 5.3, .16, z, .4); p(tribuna(.8), 5.0, .18, .3, .5)
    # ---- personalidad
    elif c == 'Caminar_loop':
        for k in range(6): p(pasito(k % 2), .30 + .60*k, .34, z); p(capa_(.28, .8), .34 + .60*k, .09, z)
        p(mm_(250, 300, .24), .92, .20, z); p(ja_(1), 2.10, .26, z); p(ji_(2), 2.75, .12, R_o)
    elif c == 'Correr_loop':
        for k in range(3): p(boing_(150, 460 + 30*k, .22), .02 + .70*k, .34, z); p(lona(1.5), .02 + .70*k, .28, z); p(capa_(.4, 1.3), .12 + .70*k, .18, z)
        p(yuju_(.5), .82, .20, R_o); p(ole(1.05), 1.30, .28, z)
    elif c == 'Posa':
        p(tela(.16), .30, .14, z); p(gr(.24, 250, 330), .32, .26, z); [p(beso(i), q, .50, (z, .1, z, .1)[i]) for i, q in enumerate((.98, 1.62, 2.18, 2.62))]; [p(corazon_(i % 2), q + .10, .12, (z, .1, z, .1)[i], .4) for i, q in enumerate((.98, 1.62, 2.18, 2.62))]; p(mm_(300, 360, .22), 1.28, .20, z); p(ron([('m', .14, 560, 640)]), 3.20, .18, R_o); p(beso(4), 3.47, .34, R_o); p(corazon_(0), 3.55, .12, R_o, .4); p(oh_r()*.9, 3.72, .14, R_o); p(tin(2637, 1.0), 4.16, .26, z, .5); p(brillitos(('E6', 'B6', 'E7')), 4.18, .13, z); p(ja_(2, 1.05), 4.36, .42, z); p(tribuna(.8, 4), 4.30, .18, .3, .5)
    elif c == 'Relevo_sola':
        p(aah(.36), .30, .22, z); p(yo(2), .52, .34, R_o); p(yo(3), .98, .38, R_o); p(fuu(.22, 500, 2400, .8), 1.50, .30, z); p(palmada(1.1), 1.72, .92, z, .3); p(crac(0), 1.72, .26, z); p(relevo_p(), 1.78, .56, z); p(noo(.42), 2.42, .34, R_o); p(ja_(2), 2.62, .30, z); p(lloro(.4), 3.0, .22, R_o)
    elif c == 'Se_rasca':
        p(mm_(280, 340, .24), .20, .24, z); p(comezon(.4), .22, .16, z); p(golpe_seco(150, 70, .10, .6, 1200), .62, .30, z); p(rasca(1.86, 12, 1700, 9), .70, .56, z); p(aah(.8), .92, .36, z); p(aah(.7), 1.80, .34, z); p(aa(.8, 560, 700)*(.6 + .4*np.sign(np.sin(2*np.pi*12*np.arange(len(aa(.8, 560, 700)))/SR))), 1.0, .16, R_o); p(boing(600, 1300, .12), 2.53, .40, z); p(tobogan(1100, 1900, .34, .02, 12), 2.56, .12); p(pop(900, .05), 2.97, .36, .1); p(cosquilla(3, .09), 3.05, .20, .1); p(corazon_(1), 3.10, .16, .1, .4); p(oh_r(), 3.14, .16, R_o); p(mm_(330, 300, .22), 3.36, .22, z); p(boing(500, 1200, .12), 3.73, .30, .1); p(pop(700, .05), 4.08, .20, z); p(ja_(1, 1.1), 4.10, .22, z)
    elif c == 'Peine':
        p(boing_(200, 420, .16), .06, .20, R_o); p(pasito(4), .42, .20, R_o); [p(ras(.16, 3300), .55 + .27*i, .30, R_o) for i in range(4)]; p(ron([('m', .26, 560, 620), ('m', .22, 620, 520)]), .72, .20, R_o); p(mm_(260, 240, .3), .60, .16, z); p(crac_(), 1.60, .30, z); p(tobogan(500, 1900, .24, .02, 12), 1.60, .22, z); p(grito(.62), 1.64, .60, z, .3); p(np.tanh(mix(boing_(120, 1000, .4), suelta()*.5)*1.2), 1.92, .70, z); p(fuu(.5, 400, 3800, .2), 1.92, .34, z); p(oh_r(), 2.22, .20, R_o); p(meteoro(.42), 2.70, .20, z); p(lona(), 3.12, .85, z, .25); p(ay_(1.1), 3.20, .22, z); p(noo(.28), 3.52, .24, R_o); p(pica([('n', .08, 300, 310), ('o', .24, 360, 250)], ronco=.5), 4.02, .46, z); p(pica([('n', .07, 290, 300), ('o', .16, 330, 260)], ronco=.4), 4.26, .32, z); p(boing_(200, 420, .16), 4.42, .18, R_o); p(ji_(2), 4.66, .13, R_o)
    elif c == 'Lava_la_mascara':
        p(tin(1760, .2), .24, .06, z); p(tin(1568, .2), .62, .06, .1); p(mm_(260, 300, .24), .52, .20, z); p(giro_(.64, 3, 5, 1.2), 1.02, .52, z); p(pop(420, .10), 1.62, .46, z); p(bolsa_(), 1.52, .50, z); p(boing_(220, 420, .16), 1.80, .16, R_o); p(jabon(3.3), 2.0, .40, z); [p(plaf(1.7), q, .15, z) for q in (2.2, 3.1, 4.3, 5.0)]; p(tararea_(TEMA, .30), 2.20, .40, z); p(ron([('u', .2, 520, 640), ('u', .2, 640, 700)]), 3.98, .20, R_o); p(ji_(2), 4.35, .16, R_o); p(bolsa_()*.6, 4.10, .18, z); p(noo(.2), 4.62, .0, R_o); p(capa_(.36, 2.2), 5.30, .36, z); [p(plaf(2.0), 5.34 + .09*i, .12, z) for i in range(4)]; p(giro_(.64, 3, 5, 1.2), 6.02, .52, z); p(bolsa_(), 6.10, .40, z); p(pop(520, .10), 6.62, .44, z); p(tin(2637, 1.0), 6.92, .26, z, .5); p(brillitos(('E6', 'B6', 'E7')), 6.94, .12, z); p(ja_(2), 7.10, .40, z)
    elif c == 'Entrena':
        p(tela(.16), .16, .12, z); p(golpe_seco(150, 70, .10, .6, 1200), .44, .34, z); p(boing(300, 600, .12), .60, .16, R_o)
        for i, q in enumerate((1.10, 1.80, 2.50, 3.20)): p(gr(.30, 230, 300 + 14*i), q - .30, .26, z); p(golpe_seco(140, 66, .09, .6, 1100), q - .34, .22, z); p((uno, dos)[i % 2](1 + .02*i), q + .02, .62, R_o)
        p(np.tanh(mix(boing_(130, 800, .38), palmada(.8)*.5)*1.2), 3.62, .60, z); p(arriba(), 3.60, .34, z); p(fuu(.4, 500, 2800, .3), 3.66, .28); p(lona(1.1), 4.42, .66, z); p(uf_(), 4.48, .22, z); p(ja_(2, 1.05), 4.78, .38, z); p(tres(.95), 5.18, .0, R_o); p(si_(), 5.05, .22, R_o)
    elif c == 'Firma':
        p(papel(.2), .22, .24, z); p(mm_(280, 340, .24), .52, .24, z); p(lapiz(1.05), 1.05, .46, z); p(tararea_(TEMA[:5], .21, 1.05), 1.02, .22, z); p(timbre(), 2.55, .62, z); p(ole(), 3.24, .42, z); p(tin(2093, .5), 3.30, .12, z); p(beso(1), 3.80, .52, z); p(corazon_(0), 3.90, .14, z, .4); p(fuu(.34, 700, 3400, .4), 4.30, .42, 0); p(papel(.18), 4.30, .22, 0); p(tribuna(.8, 7), 4.46, .26, .3, .5); p(ji_(3), 4.85, .13, R_o)
    elif c == 'Victoria':
        p(ding(), .06, .34, 0, .45); p(cuero(), .40, .36, z); p(grito(.55), .62, .42, z); p(tribuna(1.4, 8), .74, .34, .2, .5); [p(boing_(160, 480, .22), q - .20, .28, z) for q in (1.15, 1.75)]; [p(lona(1.3), q + .10, .34, z) for q in (1.15, 1.75)]; p(mia(), 1.24, .46, z); p(mia(1.08), 1.84, .46, z); p(tribuna(1.0, 9), 1.60, .24, .3, .5); p(yo(2), 2.42, .28, R_o); p(oh_r(), 2.96, .22, R_o); p(fuerza(.4), 3.04, .20, R_o); p(np.tanh(mix(metalico(620, .5, (1, 1.52, 2.31, 3.4), 11), golpe_seco(200, 70, .14, .9, 2200))*1.2), 3.46, .74, R_o); p(crac(4), 3.46, .22, R_o); p(ay_(1.05), 3.62, .26, z); p(ja_(2, 1.1), 3.86, .0, z); p(pop(420, .10), 4.30, .52, R_o); p(ji_(2), 4.48, .18, R_o); p(ja_(2), 4.52, .26, z)
    elif c == 'Golpe_fuerte': p(np.tanh(mix(porrazo(1.6), palmada()*.6)*1.3), .02, .95, .1); p(crac(0), .02, .40, .1); p(ay_(.95), .06, .46, z); p(aa(.4), .08, .22, R_o); p(fuu(.3, 1800, 500, .3), .14, .26, z); p(lona(.9), .52, .90, z, .25); p(uf_(), .58, .28, z); p(gr(.3, 230, 340), .70, .20, z); p(boing_(140, 700, .34), .92, .50, z); p(giro_(.36, 4, 6), .96, .28, z); p(lona(1.25), 1.34, .50, z); p(ja_(1), 1.44, .40, z)
    elif c == 'Aturdido_loop': p(loros(9, .18), .05, .16, z); p(pica([('u', .6, 260, 330), ('o', .8, 330, 230)], ronco=.25, k=.95), .15, .34, z); p(lloro(.4), 1.0, .14, R_o)
    elif c == 'Duerme_loop':
        [p(zeta_(k), .35 + 2.6*k, .28, z) for k in range(2)]; p(ron([('m', .3, 480, 460)]), 1.30, .08, R_o); p(uno(.84), 3.35, .34, R_o, .3); p(dos(.82), 4.05, .32, R_o, .3); p(golpe_seco(190, 90, .06, .5, 1500), 4.18, .22, z); p(mm_(250, 200, .3), 4.24, .24, z); p(zeta_(0), 5.05, .22, z); p(ron([('u', .3, 480, 400)]), 5.0, .10, R_o)
    elif c == 'Muerte':
        p(np.tanh(mix(porrazo(1.7), palmada()*.5)*1.3), .02, .95, .1); p(ay_(.9), .06, .50, z); p(aa(.5), .10, .22, R_o); [p(pasito(k), .52 + .24*k, .28, z) for k in range(3)]; p(pica([('u', .3, 280, 320), ('o', .4, 320, 200)], ronco=.4), .62, .34, z); p(np.tanh(mix(lona(.8), caida())*1.35), 1.42, .95, z, .35); p(pop(420, .08), 1.66, .30, R_o); p(oh_r(), 1.92, .24, R_o); p(lloro(.36), 2.30, .20, R_o)
        p(mix(golpe_seco(180, 80, .09, .7, 1500), lona(1.4)*.6), 3.00, .46, R_o, .35); p(uno(.94), 3.02, .66, R_o, .45); p(mix(golpe_seco(180, 80, .09, .7, 1500), lona(1.4)*.6), 3.80, .46, R_o, .35); p(dos(.92), 3.82, .66, R_o, .45); p(ron([('t', .05, 520, 520), ('r', .07, 540, 560), ('e', .34, 560, 470)], .92), 4.50, .30, R_o, .45); p(lloro(.5), 5.10, .28, R_o, .4); p(tela(.4), 6.10, .22, 0); p(capa_(.5, .6), 6.30, .16, 0); p(ron([('m', .3, 480, 420)]), 6.95, .16, 0, .4); p(tela(.2), 7.40, .12, 0); p(fuerza(.4), 7.32, .16, 0); p(timbre()*.7, 8.62, .30, 0, .4); p(une_(*[(ding(), .17*i, 1.0) for i in range(3)]), 8.66, .26, 0, .6); [p(corazon_(i % 2), q, .22, 0, .5) for i, q in enumerate((8.70, 8.95, 9.25))]; p(tribuna(1.0, 4), 8.95, .16, 0, .6); p(si_(.92), 9.02, .20, 0, .5)

# ------------------------------------------------------------------------------ música del ring
@functools.lru_cache(4096)
def surf(f, dur, vel=.8):
    """Guitarra de púa rápida: la misma nota repicada, un poco de fuerza en el parlante y el resorte del amplificador."""
    q = .0893; n = int((dur + .30)*SR); x = np.zeros(n)
    for k in range(max(1, int(round(dur/q)))): y = punteo(f, .20, vel*(1.0 if k % 2 == 0 else .74), brillo=1.3); i = int(k*q*SR); m = min(len(y), n - i); x[i:i + m] += y[:m] if m > 0 else 0
    x = np.tanh(x*2.4)*.42; y = x.copy()
    for d, g in ((.029, .40), (.043, -.32), (.067, .26), (.101, -.18)): i = int(d*SR); y[i:] += x[:-i]*g
    return y*np.minimum(1, (n - np.arange(n))/(.05*SR))
def rasgueo(notas, dur, v=.8): return une_(*[(punteo(frec(m), dur, v, brillo=1.2), .011*i, 1.0 - .06*i) for i, m in enumerate(notas)])
AC = dict(E=(4, 8, 11), Em=(4, 7, 11), F=(5, 9, 0), G=(7, 11, 2), Am=(9, 0, 4), Dm=(2, 5, 9), C=(0, 4, 7), B=(11, 3, 6), D=(2, 6, 9), Gm=(7, 10, 2)); BAJ = dict(E=40, Em=40, F=41, G=43, Am=45, Dm=38, C=36, B=47, D=38, Gm=43)
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
PROG_P = ['Em', 'Em', 'F', 'Em', 'Am', 'G', 'F', 'E']; PROG_E = ['E', 'Am', 'F', 'E', 'Am', 'E', 'F', 'E']; PROG_K = ['Em', 'Am', 'B', 'Em']; PROG_C = ['G', 'D', 'Em', 'C', 'G', 'D', 'C', 'G']
PELEA = [[('B4', 0, .9), ('B4', 1, .4), ('C5', 1.5, .4), ('B4', 2, .9), ('G4', 3, .9)], [('A4', 0, .4), ('G4', .5, .4), ('F4', 1, .9), ('E4', 2, 1.9)], [('C5', 0, .9), ('C5', 1, .4), ('D5', 1.5, .4), ('C5', 2, .9), ('A4', 3, .9)], [('B4', 0, .4), ('A4', .5, .4), ('G4', 1, .9), ('B4', 2, 1.9)],
         [('E5', 0, .9), ('E5', 1, .4), ('F5', 1.5, .4), ('E5', 2, .9), ('C5', 3, .9)], [('D5', 0, .4), ('C5', .5, .4), ('B4', 1, .9), ('D5', 2, 1.9)], [('C5', 0, .4), ('B4', .5, .4), ('A4', 1, .4), ('G4', 1.5, .4), ('F4', 2, .9), ('A4', 3, .9)], [('G#4', 0, .9), ('B4', 1, .9), ('E5', 2, 1.9)]]
ENTRADA = [[('E4', 0, .4), ('E4', .5, .2), ('E4', .75, .2), ('G#4', 1, .9), ('B4', 2, 1.4), ('C5', 3.5, .4)], [('B4', 0, .9), ('A4', 1, .4), ('G#4', 1.5, .4), ('A4', 2, 1.8)], [('F4', 0, .4), ('F4', .5, .2), ('F4', .75, .2), ('A4', 1, .9), ('C5', 2, 1.4), ('D5', 3.5, .4)], [('C5', 0, .9), ('B4', 1, .4), ('A4', 1.5, .4), ('B4', 2, 1.8)],
           [('E5', 0, .9), ('D5', 1, .4), ('C5', 1.5, .4), ('B4', 2, .9), ('A4', 3, .9)], [('B4', 0, .9), ('G#4', 1, .9), ('B4', 2, 1.8)], [('A4', 0, .9), ('C5', 1, .4), ('A4', 1.5, .4), ('F4', 2, .9), ('A4', 3, .9)], [('G#4', 0, .9), ('F4', 1, .4), ('G#4', 1.5, .4), ('E4', 2, 1.8)]]
PIC = [[('E5', 0), ('G5', .5), ('B5', 1), ('G5', 2), ('F#5', 3)], [('E5', 0), ('C5', 1), ('E5', 1.5), ('A4', 2)], [('B4', 0), ('D#5', .5), ('F#5', 1), ('A5', 2), ('G5', 3)], [('F#5', 0), ('E5', 1), ('B4', 2)]]
CUNA = [[('B4', 0, 1.8), ('D5', 2, .9)], [('A4', 0, 1.8), ('F#4', 2, .9)], [('G4', 0, .9), ('B4', 1, .9), ('E5', 2, .9)], [('D5', 0, 1.8), ('C5', 2, .9)], [('B4', 0, 1.8), ('G4', 2, .9)], [('A4', 0, .9), ('D5', 1, .9), ('F#4', 2, .9)], [('E4', 0, .9), ('G4', 1, .9), ('C5', 2, .9)], [('B4', 0, 1.3), ('A4', 1.5, .4), ('G4', 2, .9)]]
def musica(Z, t0, t1, tipo, vol, paso=None, desde=0):
    """tipo: entrada, pelea, picaro, cuna o final. t0 cae en el primer pulso; desde: en qué compás arranca."""
    P_ = paso or dict(entrada=.46, pelea=.357, picaro=.42, cuna=.52, final=.60)[tipo]; comp = 3 if tipo == 'cuna' else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = (k + desde) % 8; ac = dict(pelea=PROG_P, entrada=PROG_E, final=PROG_E, picaro=PROG_K*2, cuna=PROG_C)[tipo][c]; A = _voc(ac, 55); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.22, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo == 'pelea':
            for a, v in ((0, 1), (2, .9), (2.5, .62)): g(bombo(.95), a, .62*v, 0, .04)
            for a, v in ((1, 1), (1.5, .62), (3, 1)): g(caja(.85), a, .34*v, .08, .14)
            for a in np.arange(0, 4, .5): g(platillo_cerrado(.6), float(a), .20 if a % 1 else .28, .3, .05)
            for a in np.arange(0, 4, .5): n(bajo, B_ + (7 if a in (1.5, 3.5) else 0), float(a), .46, .46, 0, .03)
            for q, a, d in PELEA[c]: n(surf, nota(q), a, d*.98, .62, -.18, .30)
            for a in ((1.5, 3.5) if c % 2 else (1.5,)): [n(metal, m + 12, a, .34, .17, .3, .2) for m in A]
            if c >= 4: [n(metal, nota(q), a, d*.92, .26, .28, .22) for q, a, d in PELEA[c]]
            [n(punteo, m, a, .3, .13, .22, .15) for a in (.5, 1, 2.5, 3) for m in A[1:]]
            if c in (0, 4): g(crash(.5), 0, .20, .2, .3)
            if c % 4 == 3: [g(timbal(110 - 12*q, .9), 3 + .25*q, .34, -.3 + .2*q, .15) for q in range(4)]
        elif tipo == 'entrada':
            for a in (0, 2): g(bombo(.9), a, .50, 0, .05)
            for a in (1, 1.5, 3): g(aplauso(.85), a, .26, .22, .22)
            g(pandero(.6), 3.5, .16, .3, .1); g(caja(.6), 3, .14, 0, .15)
            for a, m in ((0, 0), (1, 7), (2, 0), (3, 7), (3.5, 7 if c % 2 else 0)): n(bajo, B_ + m, a, .8, .46, 0, .04)
            for a in (1, 2.5, 3): g(rasgueo(A, .5, .8), a, .15, -.25, .2)
            for q, a, d in ENTRADA[c]: n(metal, nota(q), a, d*.95, .44, .05, .28); n(metal, nota(q) + 12, a, d*.9, .12, .2, .3); n(surf, nota(q), a, d*.9, .13, -.25, .3)
            if c % 4 == 0: g(crash(.4), 0, .15, .2, .3)
        elif tipo == 'picaro':
            for a in (0, 2): n(pizz, B_ + 12, a, .5, .46, 0, .1)
            for a in (1, 3): [n(pizz, m + 12, a, .3, .19, .2, .2) for m in A]; g(madera(620, .1), a, .20, -.3, .2)
            g(madera(820, .08), 3.5, .13, -.3, .2)
            for q, a in PIC[c % 4]: n(clarinete, nota(q) - 12, a, .42, .30, -.1, .25); n(pizz, nota(q), a, .4, .30, .1, .25)
        elif tipo == 'cuna':
            [n(marimba, m + 12, a, 1.2, .20, .15, .45) for m, a in zip(A, (0, 1, 2))]; n(cuerdas, B_ + 24, 0, 3, .14, 0, .5)
            for q, a, d in CUNA[c]: n(campana, nota(q) + 12, a, d, .20, .05, .55); n(clarinete, nota(q), a, d, .15, -.2, .5)
        elif tipo == 'final':          # el mismo tema con el que entra al ring, en cajita de música
            n(cuerdas, B_ + 12, 0, 4, .20, 0, .5); [n(cuerdas, m, 0, 4, .12, .1, .5) for m in A]; n(coro, A[0] + 12, 0, 4, .08, -.1, .6)
            for a, i in ((0, 0), (1, 1), (2, 2), (3, 1)): n(marimba, A[i] + 12, a, 1.0, .12, .2, .45)
            for q, a, d in ENTRADA[c]: n(campana, nota(q) + 12, a, d, .26, .05, .55); n(marimba, nota(q) + 12, a, d, .16, -.1, .4)
        k += 1

CRAC = dict(Manazo=.40, Patadas=.75, Resortera=.70, Plancha=.80, Cuenta_de_tres=.70, Capazo=.42, Cinturonazo=.45, Ola_de_picazon=.60, Cuatro_esquinas=.60, Invasion=.40, Avion=.30, Caida_del_siglo=.90, Relevo=.75)
def pista(video):
    import pulga_video as V
    pegan = []; GU = V.guiones()[video]; d = [V.cuadros_de(e)/V.FPS for e in GU]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); calla = []
    for i, e in enumerate(GU):
        f = al_video(e); c = e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.20):
            a = f(t)
            if -.05 < a < d[i] - .03 and v > 0: a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(GU) - 1 else .45))*SR); x = np.asarray(x, float)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, c)
        for h in K.GOLPES.get(c, ()):          # el crujido del golpe, que es lo único que se oye en el parlante de un teléfono; la música se agacha un instante
            pegan.append((float(t0[i]) + f(h), .62 if c in CRAC else .30)); p(crac(int(h*100) % 7), h, CRAC[c], .12, .10) if c in CRAC else None
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(GU)]; s = lambda c, x=0.0: float(t0[j[c]]) + al_video(GU[j[c]])(x); z = lambda c: float(t0[j[c] + 1]); mu = lambda a, b, tipo, v, **k: musica(M, a, b, tipo, v, **k)
    if video == 'ataques':
        mu(.12, s('Te_vio', .44), 'entrada', .95); mu(s('Te_vio', 2.30), s('Plancha', .46), 'pelea', .62); mu(s('Plancha', .62), s('Plancha', 1.62), 'picaro', .72, paso=.25); mu(s('Plancha', 3.10), s('Cuenta_de_tres', .64), 'pelea', .62, desde=4); mu(s('Cuenta_de_tres', 2.62), s('Pica_pica', 1.16), 'pelea', .62); mu(s('Pica_pica', 1.86), z('Pica_pica'), 'picaro', .72, paso=.27)
        mu(s('Ronchas', .05), s('Roncha_mayor', 1.42), 'pelea', .62, desde=4); mu(s('Roncha_mayor', 1.80), s('Roncha_mayor', 3.38), 'picaro', .72, paso=.26); mu(s('Destello', .02), s('Ola_de_picazon', .06), 'pelea', .62); mu(s('Ola_de_picazon', 1.30), s('Invasion', 1.95), 'pelea', .62, desde=4); mu(s('Invasion', 1.96), s('Invasion', 2.86), 'picaro', .75, paso=.225); mu(s('Invasion', 2.88), s('Caida_del_siglo', .96), 'pelea', .60)
        mu(s('Caida_del_siglo', 4.52), s('Caida_del_siglo', 6.04), 'picaro', .60, paso=.38); mu(s('Caida_del_siglo', 6.60), z('Caida_del_siglo'), 'entrada', .72); mu(s('Relevo', .02), s('Relevo', .78), 'picaro', .60, paso=.19); mu(s('Relevo', .98), s('Relevo', 2.96), 'pelea', .66, desde=4); mu(s('Relevo', 4.44), total, 'entrada', .95, desde=6)
    else:
        mu(.12, z('Caminar_loop'), 'entrada', .95); mu(s('Correr_loop'), z('Correr_loop'), 'pelea', .60); mu(s('Posa', .05), z('Posa'), 'entrada', .80, desde=4); mu(s('Relevo_sola', .1), s('Relevo_sola', 1.70), 'picaro', .78, paso=.40); mu(s('Relevo_sola', 2.50), z('Relevo_sola'), 'picaro', .60, paso=.46); mu(s('Se_rasca', .15), z('Se_rasca'), 'picaro', .80); mu(s('Peine', .05), s('Peine', 1.58), 'picaro', .72, paso=.38); mu(s('Peine', 3.5), z('Peine'), 'picaro', .60)
        mu(s('Lava_la_mascara', .1), s('Lava_la_mascara', 1.02), 'picaro', .62, paso=.23); mu(s('Lava_la_mascara', 1.9), s('Lava_la_mascara', 6.0), 'picaro', .46); mu(s('Lava_la_mascara', 6.92), s('Entrena', .4), 'entrada', .80); mu(s('Entrena', .40), s('Entrena', 3.60), 'pelea', .56, paso=.35); mu(s('Entrena', 4.44), z('Entrena'), 'entrada', .72, desde=3); mu(s('Firma', .05), z('Firma'), 'entrada', .66, desde=0, paso=.42); mu(s('Victoria', .55), s('Victoria', 3.44), 'entrada', 1.0, desde=0, paso=.40); mu(s('Victoria', 3.75), z('Victoria'), 'picaro', .60)
        mu(s('Golpe_fuerte', .95), z('Golpe_fuerte'), 'pelea', .55); mu(s('Aturdido_loop'), z('Aturdido_loop'), 'picaro', .60, paso=.45); mu(s('Duerme_loop'), z('Duerme_loop'), 'cuna', .90); mu(s('Muerte', 5.3), total, 'final', 1.0, paso=.56)
        calla.append((s('Muerte', 1.9), s('Muerte', 5.2), .30, 1.0))
    ir = respuesta_sala(1.4, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = out; am = ambiente(total + .4)[:, :sfx.shape[1]]; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); n = sfx.shape[1]; g1, g2 = np.ones(n), np.ones(n); t = np.arange(n)/SR
    for a, b, q1, q2 in calla: k = np.clip((t - a)/.10, 0, 1)*np.clip((b - t)/.25, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2)
    for h, q in pegan: k = (t >= h)*np.exp(-np.clip(t - h, 0, None)/.13); du *= 1 - q*k
    x = sfx*.95*g2 + (mus*du*.95 + am*1.0*(.4 + .6*du))*g1; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.25); return dominar(paso_alto(x, 32), -16.5, .82)
def junta(video, salida, crf=28):          # 28: se ve bien y pesa poco para mandarlo al teléfono
    import pulga_video as V
    GU = V.guiones()[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(GU))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=.79:level=0:attack=2:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')
def mide(video, wav):
    """Lo que no se puede escuchar, se mide: cuánto sobresale cada golpe del promedio de su escena, con todo y en el parlante de un teléfono (sobre 250 Hz). Menos de 3 dB no se nota."""
    from scipy.io import wavfile
    import pulga_video as V
    sr, x = wavfile.read(wav); x = x.T.astype(float); x /= 32768.0 if np.abs(x).max() > 4 else 1.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x)
    GU = V.guiones()[video]; t0 = np.concatenate([[0], np.cumsum([V.cuadros_de(e)/V.FPS for e in GU])]); db = lambda z, a, b: 20*math.log10(math.sqrt((z[:, int(a*sr):int(b*sr)]**2).mean()) + 1e-9)
    for i, e in enumerate(GU):
        f = al_video(e); G = K.GOLPES.get(e['clip'], ()); mx = lambda z, h: max(db(z, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(z, t0[i], t0[i + 1])
        print(f"{t0[i]:6.2f} s  {e['clip']:22s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f} s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h in G) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(*sys.argv[2:4])
    elif sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), os.path.abspath(sys.argv[2]))
    else: Z = Mezcla(12, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco) if v > 0 else None, sys.argv[1]); guardar(Z.seco*.8, os.path.abspath(sys.argv[2]))
