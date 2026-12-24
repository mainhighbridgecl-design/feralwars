"""Sonido de los videos del Bisonte Blindado: el escudo que suena a campana tapada, su voz grave de bonachón, el bramido, los pasos que pesan, Bolita dando
órdenes con su silbato y una música propia: marcha lenta de bronces y acordeón, que se vuelve pelea, vals de tejer o nana según lo que pase.

Los segundos salen del modelo (tiempos.json, que arma bisonte_video.py tiempos). Lo usa bisonte_video.py junta.
Escuchar una escena sola: python3 herramientas/bisonte_sonido.py Embestida salida.wav
"""
import os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, redoble, corazon, campanita, alarma, llora_
from piloto_sonido import al_video
from zorrillo_sonido import mosca, tierra, plaf, estrellas, petalo_, forma, en, eleva, tunk, chi_susto as chi_zorrillo, ay as ay_zorrillo, suspira as sus_
R_ = lambda s=1: np.random.default_rng(s)

# ------------------------------------------------------------------------------ su voz: grave, lenta, de pecho; por dentro es un algodón
def grave_(x, fc=1500): return pico(paso_bajo(x, fc))
def mm(f=92, seg=.30, g=.88): return grave_(mix(voz(f, f*g, seg, 'uo', vib=.01, ronco=.35), voz(f*.5, f*.5*g, seg, 'uu', ronco=.3)*.5), 1300)
def ah(f=118, seg=.24, g=.78): return grave_(mix(voz(f, f*g, seg, 'aa', ronco=.45), voz(f*.5, f*.4, seg, 'oa', ronco=.4)*.4), 2100)
def oh(f=112, seg=.28, g=1.28): return grave_(voz(f, f*g, seg, 'oa', ronco=.3), 1900)
def ay(f=165, seg=.42): return grave_(mix(voz(f*1.15, f*.60, seg, 'ai', ronco=.6), voz(f*.55, f*.33, seg, 'oa', ronco=.5)*.5), 2400)
def ja(n=3, f=108, cada=.17): return une_(*[(grave_(voz(f*1.2*(1 - .04*k), f*.8, .13, 'oa', ronco=.5), 1800), k*cada, 1 - .12*k) for k in range(n)])
def esfuerza(f=100, seg=.6): return grave_(voz(f*.8, f*1.35, seg, 'uu', vib=.05, ronco=.75), 1700)
def tararea(notas, paso, f8=.5): return une_(*[(pico(paso_bajo(voz(frec(nota(q))*f8, frec(nota(q))*f8*.985, d*paso + .05, 'uo', vib=.022, ronco=.12), 1500)), a*paso, .9) for q, a, d in notas])
def muu(seg=1.2, f=96):
    """El bramido: arranca de abajo, se abre y raspa."""
    n, t = T(seg); fi = np.interp(t/seg, (0, .18, .7, 1), (f*.62, f*1.16, f, f*.66)); ph = 2*np.pi*np.cumsum(fi*(1 + .018*np.sin(2*np.pi*6.2*t)))/SR; s = sum(np.sin(k*ph + .7*k)/k**.72 for k in range(1, 26)); s = s*(1 + .55*np.sin(ph*.5)); r = paso_banda(R_(4).standard_normal(n), 180, 2600)*.55
    a = paso_banda(s, 90, 520)*1.2 + paso_banda(s, 620, 1250)*np.interp(t/seg, (0, .25, .8, 1), (.1, 1.1, .8, .2)) + r*np.interp(t/seg, (0, .2, .8, 1), (.1, .7, .5, .1)); return pico(np.tanh(a/np.std(a)*.62)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.18, 1).clip(0, 1))
def bufa(seg=.34, v=1.0): n, t = T(seg); x = paso_banda(R_(7).standard_normal(n), 220, 2400)*np.minimum(t/.012, 1)*np.exp(-t/(seg*.36))*(1 + .35*np.sin(2*np.pi*31*t)); return pico(mix(x, mm(74, min(.2, seg), .8)*.25))*v
def jadea(n=6, cada=.42): return une_(*[(bufa(.24), k*cada, 1 - .05*k) for k in range(n)], *[(aspira(.16, 150, 210)*.5, k*cada + .21, .7) for k in range(n)])
def ronca(): return paso_bajo(np.concatenate([ronquido(), np.zeros(int(.2*SR)), pico(soplido(.8, 700, 260, .5, .3))*.35]), 620)

# ------------------------------------------------------------------------------ Bolita, comandante: silbato, chillidos y órdenes
def pito(seg=.22, f=2350): n, t = T(seg); return pico((np.sin(2*np.pi*f*t + 2.4*np.sin(2*np.pi*38*t)) + .25*paso_banda(R_(2).standard_normal(n), 1800, 5200))*np.minimum(t/.008, 1)*np.minimum((seg - t)/.03, 1).clip(0, 1))
def orden(n=3, f=1.0, cada=.11): return une_(*[(chillido(1250*f*(1 + .10*((k*2) % 3)), 1500*f, .075, .05), k*cada, .9) for k in range(n)])
def manda(): return une_((pito(.12), 0, 1), (pito(.26), .16, 1))
def uy(): return pico(chillido(2100, 1050, .22, .08))
def iii(seg=.5): return pico(chillido(1300, 2300, seg, .10))
def rueda(seg=.4, f=26): n, t = T(seg); return pico(paso_banda(R_(5).standard_normal(n), 500, 2900)*(np.maximum(0, np.sin(2*np.pi*f*t))**3)*np.minimum(t/.02, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))

# ------------------------------------------------------------------------------ acero, peso y lana
def tonk(f=1.0, v=1.0): return pico(mix(metalico(212*f, .55, (1, 1.61, 2.43, 3.17, 4.4), 9), golpe_seco(250*f, 82, .13, .8, 3000)*.95, metalico(640*f, .16, (1, 1.7), 20)*.35, pum(120, 46, .22, 700)*.5))*v
def clac(f=1500): return pico(mix(madera(f, .05), ras(.03, 4600)*.5, metalico(f*1.4, .14, (1, 1.5, 2.7), 20)*.35))
def visor(): return pico(mix(ras(.12, 2400)*.6, en(.10, clac(980)), en(.105, metalico(420, .25, (1, 1.7, 2.6), 14))*.35))
def pata_(k=0, s=1.0): return pico(mix(paso_(k, 120), pum(96 + 6*(k % 2), 42, .16, 600)*.9*s, pico(paso_banda(ruido(int(.06*SR), 3 + k), 500, 2600))*.18, metalico(900 + 60*(k % 3), .06, (1, 1.6), 40)*.08))
def pisoton(s=1.0): return pico(mix(pum(112, 32, .42 + .2*s, 700)*1.1, golpe_seco(170, 58, .15, .8, 1500)*.8, en(.05, crepitar(.35, 130, .9))*.22))
def derrumbe(s=1.0, k=5): d = .7 + .5*s; n, t = T(d); r = R_(k); return pico(np.tanh(mix(pum(92, 27, .6 + .25*s, 460)*1.35, paso_banda(r.standard_normal(n), 60, 1300)*np.exp(-t/(.12 + .10*s))*1.6, en(.08, crepitar(d - .1, 110, .9))*.32, en(.02, golpe_seco(190, 60, .2, .8, 1700))*.6)*1.3))
def desliza(seg=1.0): n, t = T(seg); return pico((paso_banda(R_(6).standard_normal(n), 240, 1900)*(.75 + .25*np.sin(2*np.pi*13*t)) + .35*paso_banda(R_(8).standard_normal(n), 2600, 6000))*np.minimum(t/.06, 1)*np.minimum((seg - t)/.3, 1).clip(0, 1))
def galope(seg, cada=.15): return une_(*[(pata_(k, 1.2), k*cada, .85 + .15*(k % 2)) for k in range(int(seg/cada))])
def lana(seg=.2): return paso_bajo(tela(seg), 2600)
def tic(k=0): return pico(mix(madera(2350 + 130*(k % 3), .035), madera(3100, .02)*.4))
def tensa(seg=.3): return pico(mix(estira(seg, 95, 210)*.6, tela(seg)*.5))
def magia(seg=.6): n, t = T(seg); return pico(mix(campana(frec(nota('G5')), seg, .6), campana(frec(nota('D6')), seg, .5)*.6, paso_banda(R_(3).standard_normal(n), 1800, 5200)*np.exp(-t/.12)*.10))
def tronco_(): return pico(mix(golpe_seco(190, 70, .20, .7, 1500), madera(240, .16)*.9, pum(100, 40, .32, 600)*.8))
def sorbe(seg=.7): n, t = T(seg); return pico(paso_banda(R_(9).standard_normal(n), 900, 3800)*np.linspace(.25, 1, n)*(.6 + .4*np.sin(2*np.pi*27*t))*np.minimum((seg - t)/.03, 1).clip(0, 1) + .4*sen(barrido(seg, 480, 900, 1.2))*np.linspace(0, .5, n))

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    q = T_[clip]; I = T_['_pega'].get(clip, []); D = q['dura']; r, z = -.22, .10          # el rival a la izquierda, él un poco a la derecha
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .20, r)
    if clip == 'Idle_loop': p(bufa(.4), 1.3, .24, z); p(mm(88, .3), 2.05, .20, z); p(orden(2), 2.9, .10, .15); p(bufa(.4), 4.1, .22, z); p(tela(.18), 3.6, .09)
    elif clip == 'Te_vio': a, v, m = I; p(alarma(), a, .36, 0, .3); p(uy(), a + .03, .20, .2); p(oh(120, .24, 1.45), a + .06, .42); p(manda(), a + .55, .26, .15); p(lana(.2), 1.2, .3); p(lana(.16), 1.45, .24); p(visor(), v + .06, .80); p(tonk(.9)*.8, m + .10, .55); p(bufa(.4), 2.62, .55); p(orden(3, 1.1), 2.9, .14, .15)
    elif clip == 'Escudazo': h, = I; p(ah(110, .2, 1.2), h - .16, .34, z); p(fuu(.24, 220, 1500, .7), h - .18, .55, z); p(tonk(1.0), h, 1.05, 0, .25); p(porrazo(.9), h, .6, r); p(chilla(1, .2), h + .04, .22, r); p(ras(.4, 1000), h + .06, .40, r); p(pata_(1), h + .02, .5, z); p(bufa(.36), 1.5, .40, z); p(orden(2, 1.1), 1.75, .12, .15)
    elif clip == 'Cabezazo': h, = I; p(bufa(.3), .42, .45, z); p(aspira(.2, 140, 190), .5, .24, z); p(fuu(.2, 300, 1800, .8), h - .16, .55, z); p(coco(), h, .95, 0); p(porrazo(1.1), h, .95, r); p(pum(80, 34, .4, 400), h, .6); p(estrellas(7, .16), h + .15, .20, r, .3); p(chilla(2, .2), h + .05, .20, r); p(uy(), h + .02, .12, .2); p(bufa(.4), 1.8, .40, z); p(mm(90, .3, .86), 2.2, .24, z)
    elif clip == 'Embestida':
        e1, e2, h = I; p(visor(), .10, .75, z); p(ras(.28, 700), e1 - .04, .6, z); p(tierra(), e1 + .03, .5, z); p(ras(.28, 760), e2 - .04, .65, z); p(tierra(), e2 + .03, .5, z); p(bufa(.24), e1 + .1, .5, z); p(bufa(.26), e2 + .1, .6, z); p(manda(), .98, .30, .15); p(galope(h - 1.36, .13), 1.36, .85, .1); p(iii(.5), 1.45, .16, .1); p(fuu(h - 1.4, 160, 1300, .9), 1.42, .55); p(ah(112, .5, 1.3), h - .46, .40)
        p(derrumbe(1.0), h, 1.05, 0, .25); p(tonk(.85), h, .95); p(coco(), h, .5); p(chilla_largo(.6), h + .05, .24, r); cae(h + .62, 0, .8); p(estrellas(8, .2), 3.05, .16, r, .3); p(ras(.4, 900), h + .15, .4); p(bufa(.45), 3.3, .5, z); p(ja(2), 3.7, .30, z); p(orden(3, 1.2), 3.8, .14, .1)
    elif clip == 'Cornada_al_cielo':
        h, c2 = I; p(bufa(.26), .5, .4, z); p(ras(.2, 800), .7, .35, z); p(fuu(.3, 240, 2400, .6), h - .20, .7, z); p(ah(112, .26, 1.5), h - .10, .42, z); p(porrazo(1.0), h, .95, r); p(boing(220, 900, .30), h, .42, r); p(eleva(1.1), h + .08, .15, 0, .3); p(chilla_largo(.9), h + .1, .22, r); p(lana(.2), 1.55, .22); p(oh(110, .2, 1.3), 1.6, .24, z); p(tobogan(1500, 420, .42, .0), c2 - .44, .16, 0, .2)
        p(tonk(.8), c2, 1.0, 0, .25); p(porrazo(.8), c2, .6); p(chilla(0, .2), c2 + .03, .20, r); p(ras(.4, 1200), 2.95, .36, r); cae(3.35, 1, .7); p(bufa(.4), 3.2, .3, z); p(orden(2, 1.1), 3.7, .14, .1)
    elif clip == 'Topadora': p(tensa(.4), .5, .3, z); p(ah(108, .3, 1.25), I[0] - .3, .34, z); [(p(tonk(.95 + .06*k), t, .62 + .08*k, -.05), p(porrazo(.6), t, .4, r)) for k, t in enumerate(I)]; p(galope(1.15, .145), .98, .75, .05); p(desliza(1.1), 1.02, .48, r); p(esfuerza(98, .8), 1.05, .36, z); p(chilla(1, .16), I[0] + .05, .16, r); p(chilla(2, .16), I[2] + .05, .16, r); p(porrazo(1.1), I[3] + .2, .9, r); p(chilla_largo(.4), 2.18, .2, r); cae(2.72, 0, .75); p(bufa(.4), 2.7, .45, z); p(ja(2), 3.05, .26, z)
    elif clip == 'Barrido': a, b, c = I; p(tensa(.4), .45, .34, z); p(ah(110, .3, 1.3), .86, .40); p(fuu(.65, 150, 1500, .5), .92, .95); [(p(tonk(1.0 + .08*k), t, .75, l), p(porrazo(.9), t, .75, l), p(chilla(k, .2), t + .04, .20, l)) for k, (t, l) in enumerate(((a, r), (b, .3), (c, -.35)))]; [p(caida(), t + .55, .5, l) for t, l in ((a, r), (b, .3), (c, -.35))]; p(iii(.5), .98, .14); p(pata_(), 1.6, .5); p(estrellas(4), 1.9, .10, .2); p(orden(1, .7, .2), 2.1, .14, .1); p(bufa(.4), 2.4, .40, z)
    elif clip == 'Pisoton': h, = I; p(bufa(.3), .6, .45, z); p(aspira(.3, 130, 200), .75, .26, z); p(tela(.12), .7, .2); p(redoble(.5, .1, .8), h - .55, .20); p(pisoton(1.2), h, 1.15, 0, .3); p(derrumbe(1.1), h, 1.0, 0, .3); p(uy(), h + .02, .16, .1); [p(clac(1500 + 90*k)*.6, h + .10 + .05*k, .16) for k in range(5)]; p(chilla(0, .2), h + .06, .18, r); p(chilla(2, .2), h + .10, .16, .3); p(caida(), h + .5, .6, r); p(caida(), h + .56, .5, .3); p(bufa(.4), 2.2, .42, z); p(orden(3, 1.1), 2.5, .14, .1)
    elif clip == 'Rompesuelo': h, g = I; p(tensa(.4), .5, .34, z); p(esfuerza(96, .5), .6, .38, z); p(fuu(.22, 260, 1300, .8), h - .18, .6); p(tonk(.75), h, .95); p(derrumbe(.9, 3), h, 1.0, 0, .25); [p(crac_(), h + .055*k, .36 - .03*k, -.05*k) for k in range(6)]; p(derrumbe(.7, 8), g, .7, r); p(chilla_largo(.4), g + .03, .22, r); p(plaf(.6), g + .45, .4, r); [p(esfuerza(100 + 8*k, .34), 2.2 + .42*k, .30, z) for k in range(2)]; [p(ras(.2, 700), 2.25 + .42*k, .3, z) for k in range(2)]; p(tierra(), 3.1, .5, z); p(ah(120, .3, .7), 3.2, .32, z); [p(chilla(k, .12), 2.4 + .5*k, .11, r) for k in range(3)]
    elif clip == 'Planchazo':
        h, = I; p(visor(), .28, .7, z); p(ja(2, 100), .45, .26, z); p(manda(), .62, .26, .1); p(pisoton(.8), .98, .7, .1); p(ah(112, .5, 1.5), .98, .42); p(iii(.45), 1.02, .20); p(tobogan(520, 1100, .24, 0), 1.0, .10); p(tobogan(1300, 340, .28, 0), 1.24, .18, 0, .2); p(derrumbe(1.9, 2), h, 1.3, 0, .4); p(pum(58, 23, 1.0, 280), h, 1.0); p(tonk(.62), h, .8); p(chilla(1, .3), h - .03, .24, r); [p(clac(1300 + 90*k)*.6, h + .12 + .06*k, .14) for k in range(6)]
        p(oh(120, .3, 1.35), 2.05, .30); p(ja(3), 2.3, .34); [p(tela(.08), 2.74 + .15*k, .24, .1*(-1)**k) for k in range(8)]; p(esfuerza(105, .5), 2.85, .32); p(uy(), 3.35, .14, .1); p(esfuerza(110, .5), 3.7, .32); p(ay(140, .24), 3.42, .20); p(pata_(0), 4.15, .5); p(pata_(1), 4.5, .55); p(boing(180, 520, .22), 4.55, .34); p(estrellas(4), 4.6, .14); p(mm(96, .26, 1.15), 4.85, .30, z)
    elif clip == 'Lazo_de_lana':
        s, c, f = I; [p(fuu(.20, 380, 1300, .5), .30 + .21*k, .30 + .06*k, z) for k in range(4)]; p(ah(112, .24, 1.35), s - .08, .36, z); p(fuu(.3, 500, 2400, .5), s - .05, .5); p(cachetada(), c, .6, r); p(tensa(.24), c, .6); p(chilla(0, .2), c + .04, .22, r); p(ja(2), c + .12, .24, z); p(esfuerza(104, .4), c + .24, .32, z); p(desliza(f - c - .3), c + .26, .5, r); p(chilla_largo(.6), c + .3, .16, r)
        p(tonk(1.0), f, 1.0, 0, .25); p(porrazo(.9), f, .6, r); p(lana(.3), f + .1, .3); [p(chilla(k, .10), f + .4 + .3*k, .12, r) for k in range(4)]; p(bufa(.4), 3.4, .34, z); p(mm(92, .3, 1.15), 3.1, .3, z); p(orden(3, 1.1), 3.7, .13, .1)
    elif clip == 'Abrazo_blindado': g, a, b, c = I; p(oh(118, .4, 1.3), .42, .38, z); p(corazon(), .55, .20, .1, .4); p(trapo(), g, .7); p(tensa(.3), g, .5); p(chilla(1, .25), g + .05, .22, r); [(p(tensa(.2), t - .10, .42), p(porrazo(.6), t, .60), p(mm(96 + 6*k, .22, 1.2), t, .34, z), p(chilla(k, .14), t + .03, .20, r)) for k, t in enumerate((a, b, c))]; p(oh(130, .2, 1.4), 3.05, .36, z); p(uy(), 3.0, .16, .1); p(trapo(), 3.2, .5, r); p(mm(100, .2, .85), 3.5, .34, z); p(ah(120, .3, .72), 3.75, .32, z); p(estrellas(8, .2), 3.35, .16, r, .3); p(mm(96, .3, 1.12), 4.6, .28, z)
    elif clip == 'Bola_Bolita':
        s, h, v = I; p(manda(), .12, .34, .15); p(pop(420, .08), .40, .4, z); p(rueda(.4), .45, .22, z); p(bufa(.24), .6, .34, z); p(ah(112, .26, 1.3), s - .10, .40, z); p(fuu(.24, 300, 2000, .7), s - .10, .6, z); p(rueda(h - s, 34), s, .60); p(iii(.36), s + .02, .20); p(porrazo(.7), h, .85, r); p(coco(), h, .5, r); p(boing(300, 820, .2), h, .34, r); p(chilla(2, .22), h + .04, .22, r); p(tobogan(700, 1300, .3, 0), h + .06, .12); p(tobogan(1300, 620, .3, 0), v - .3, .12)
        p(pop(320, .10), v, .5, z); p(orden(4, 1.2), v + .3, .20, .15); p(ja(3), v + .5, .30, z); [p(chilla(k, .10), v + .6 + .24*k, .12, r) for k in range(4)]; p(manda(), 3.5, .18, .15)
    elif clip == 'Resoplido': a, b = I; p(bufa(.24), .5, .35, z); p(aspira(.55, 120, 230), .55, .46, z); p(tela(.3), .8, .2); n = int(1.0*SR); p(pico(paso_banda(R_(3).standard_normal(n), 160, 2600)*np.minimum(np.arange(n)/SR/.02, 1)*np.exp(-np.maximum(np.arange(n)/SR - .35, 0)/.16)), a, 1.1, 0, .25); p(bufa(.8), a, .9, z); p(muu(.5, 82), a, .28, z); p(chilla(1, .24), a + .15, .20, r); p(ras(.4, 900), a + .2, .3, r); [p(chilla(k, .12), b + .4 + .42*k, .13, r) for k in range(4)]; p(ja(2), b + .6, .26, z); p(orden(2, 1.1), 2.9, .13, .1)
    elif clip == 'Bramido': a, b = I; p(aspira(.8, 110, 230), a - .92, .50, z); p(redoble(.9, .1, .9), a - .95, .20); p(muu(b - a + .1, 98), a, 1.25, 0, .4); p(muu(b - a, 49), a, .5); p(pum(70, 28, .8, 300), a, .6); [p(fuu(.3, 160, 600, .4), a + .17*k, .26) for k in range(6)]; p(iii(1.0), a + .05, .12); p(chilla_largo(.8), a + .12, .16, r); p(chilla_largo(.7), a + .2, .14, .3); p(alarma()*.7, b + .12, .24, r, .3); p(tobogan(620, 360, .5, .04), b + .2, .14, .2); [p(chilla(k, .12), b + .5 + .3*k, .14, r) for k in range(4)]; p(bufa(.4), b + .5, .44, z)
    elif clip == 'Trineo':
        s, h = I; p(visor(), .28, .6, z); p(oh(120, .2, 1.4), .40, .34, z); p(manda(), .30, .22, .1); p(galope(s - .52, .13), .52, .75, .1); p(ah(118, .3, 1.5), s - .06, .44); p(tonk(.7), s + .24, .9); p(desliza(1.55), s + .24, .75); p(iii(1.3), s + .1, .22); p(ja(5, 116, .16), s + .42, .36); p(porrazo(1.1), h, 1.0, r); p(boing(230, 880, .28), h, .4, r); p(tonk(1.1), h, .6); p(chilla_largo(.6), h + .04, .22, r); cae(h + .66, 1, .75); p(ras(.5, 700), 2.5, .4); p(ja(3), 3.15, .34); p(pata_(0), 3.7, .5); p(pata_(1), 4.0, .55); p(orden(4, 1.2), 4.1, .18, .1); p(mm(98, .26, 1.2), 4.3, .3, z)
    elif clip == 'Muro':
        g, a, b = I; p(orden(3, 1.0), .15, .20, .1); p(tensa(.3), .55, .3, z); p(chi_zorrillo(), .55, .16, .35); p(ay_zorrillo(560, .4), .62, .22, .35); p(caida(), 1.35, .5, .35); p(tonk(.7), g, 1.1, 0, .25); p(pisoton(.8), g, .85); p(magia(1.6), g + .04, .42, 0, .5); p(ah(108, .3, 1.2), g - .1, .36, z)
        p(porrazo(.8), a, .6, r); p(tonk(1.12), a, .9, 0, .25); p(chilla(1, .24), a + .05, .22, r); [p(chilla(k, .08), a + .16 + .14*k, .12, r) for k in range(3)]; p(porrazo(.9), b, .6, r); p(tonk(1.0), b, 1.0, 0, .3); p(chilla_largo(.5), b + .05, .22, r); p(mm(92, .3, 1.2), 3.25, .36, z); p(sus_(.5), 3.45, .22, .35); p(corazon(), 3.5, .22, .3, .4); p(orden(2, 1.2), 3.7, .14, .1); p(bufa(.3), 4.5, .3, z)
    elif clip == 'Devuelve_el_golpe': a, h = I; p(tensa(.3), .3, .3, z); p(magia(1.0), .42, .30, 0, .4); p(tobogan(300, 900, .8, .02), .45, .12, 0, .3); p(porrazo(.7), a, .6, r); p(tonk(1.3), a, .8); p(tobogan(420, 1400, h - a, 0), a, .26); p(ah(116, .24, 1.3), h - .08, .42, z); p(fuu(.2, 220, 1700, .8), h - .12, .6); p(tonk(.8), h, 1.15, 0, .35); p(derrumbe(.8, 4), h, .8); p(chilla_largo(.6), h + .04, .24, r); cae(h + .66, 2, .75); p(estrellas(7, .2), 2.6, .16, r, .3); p(ja(3), 2.3, .34, z); p(bufa(.3), 2.65, .3, z); p(orden(3, 1.2), 3.0, .15, .1)
    elif clip == 'Estampida':
        a, b, c, f = I; p(visor(), .14, .8, z); p(manda(), .3, .34, .1); p(muu(.7, 104), .55, .6, 0, .3); [(p(ras(.26, 700), t, .5, z), p(tierra(), t + .05, .4, z)) for t in (.62, 1.0)]
        for k, (t0, t, l) in enumerate(((1.36, a, -.1), (2.98, b, .15), (4.58, c, -.1))): p(galope(t - t0 + .45, .125), t0, .9, l); p(fuu(t - t0 + .3, 150, 1400, .75), t0, .6, l); p(iii(.5), t0 + .1, .14, l); p(tonk(.9 - .1*k), t, .9, 0, .25); p(derrumbe(.8 + .3*k, 3 + k), t, .95 + .1*k, 0, .3); p(chilla_largo(.5), t + .04, .22, r); p(caida(), t + .62, .55, r)
        p(coco(), b, .5); p(ras(.6, 800), 5.5, .5); p(estrellas(5, .16), f, .20, 0, .3); p(oh(120, .3, .7), f + .05, .34); p(jadea(7, .40), 6.45, .56); p(pata_(0), 6.7, .4); p(caida(), 7.05, .5); p(uy(), 7.1, .12, .1); p(orden(3, .9), 7.9, .16, .1); p(ah(110, .3, .7), 8.6, .28)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Saludo': a, b = I; p(tonk(.75), a, .7); p(pata_(0), a + .02, .4); p(tela(.14), b - .08, .3); p(tonk(1.7)*.6, b + .02, .42, .1); p(mm(96, .34, 1.15), 1.15, .40); p(orden(4, 1.1), 1.6, .20, .15); p(manda(), 2.35, .22, .15)
    elif clip == 'Teje': a, b, m = I; [p(tic(k), .30 + .145*k, .20 + .05*(k % 2), .05*(-1)**k) for k in range(int((a - .4)/.145))]; [p(tic(k), a + .5 + .145*k, .20 + .05*(k % 2), .05*(-1)**k) for k in range(int((b - a - .6)/.145))]; p(tararea([('B4', 0, .9), ('D5', 1, .9), ('G5', 2, 1.8), ('E5', 4, .9), ('D5', 5, .9), ('B4', 6, 1.8)], .42), .4, .22, 0, .3); [(p(pop(500, .06), t, .36), p(oh(120, .16, .8), t + .06, .26)) for t in (a, b)]; p(lana(.4), m - .5, .34); p(mm(100, .4, 1.2), m, .40); p(corazon(), m + .5, .26, 0, .5); p(orden(2, .8), 5.4, .16, .15); p(ah(112, .26, .75), 5.9, .28); p(lana(.2), 6.4, .24)
    elif clip == 'Bufanda_para_Bolita': a, b, c = I; p(orden(3, .8, .06), .25, .16, .1); p(mm(96, .3, 1.2), .75, .32); p(lana(.2), a - .2, .2); p(pop(420, .07), a, .30, .1); p(mm(90, .24, 1.15), 2.1, .26); p(lana(.5), b - .45, .5, .1); p(pop(620, .06), b + .02, .4, .1); p(uy(), b + .1, .14, .1); p(orden(3, 1.2), 3.6, .18, .1); p(corazon(), c + .2, .32, 0, .5); p(mm(104, .5, 1.12), c + .3, .42); p(lana(.3), c + .1, .24); p(iii(.3)*.7, c + .8, .14, .1)
    elif clip == 'Se_esconde': a, b = I; p(alarma()*.6, .22, .24, 0, .3); p(manda(), .26, .36, .15); p(hojas(.5, 12, .3), a - .2, .8); p(tonk(.8)*.7, a, .3); p(mm(100, .14, .85), a + .35, .22); [p(hojas(.18, 16, .3), 1.35 + .5*k, .26) for k in range(3)]; p(oh(120, .3, 1.4), 2.0, .34); p(orden(4, 1.0), 2.55, .22, .15); p(hojas(.4, 12, .3), b - .1, .5); p(ah(112, .3, .74), b + .35, .34); p(pop(480, .06), 4.2, .2); p(mm(94, .3, 1.15), 4.6, .28); p(orden(2, 1.3), 5.2, .18, .15)
    elif clip == 'Casi_la_pisa': a, b, c = I; p(pata_(0), .28, .5); p(alarma(), a, .36, 0, .3); p(oh(135, .22, 1.5), a + .02, .42); p(uy(), a + .04, .20, .1); [p(tobogan(420 + 40*(k % 2), 380, .22, .06), 1.1 + .4*k, .07) for k in range(3)]; p(esfuerza(108, .4), 1.4, .22); p(pata_(1, .6), b - .1, .3); p(sus_(.5), b + .1, .3); p(lana(.3), 3.6, .3); p(pop(620, .06), c, .32); p(corazon(), c + .35, .34, 0, .5); p(mm(104, .5, 1.12), c + .4, .40); p(petalo_(0), c + .1, .26, .1, .5); p(orden(2, 1.1), 5.6, .16, .1)
    elif clip == 'Espejo': a, b, c = I; p(tonk(1.4)*.6, .5, .26); p(bufa(.5), a, .5); p(ras(.10, 3000), a + .45, .30); p(ras(.10, 3200), a + .62, .30); p(mm(96, .3, 1.2), b - .2, .32); p(lana(.2), b, .3); p(lana(.2), b + .3, .3); p(brillitos(('G5', 'B5', 'D6', 'G6')), c, .30, -.1, .5); p(ja(2, 112), c + .1, .30); p(corazon(), c + .2, .26, 0, .5); p(orden(4, 1.2, .08), 5.4, .20, .15); p(oh(125, .22, 1.35), 5.7, .34); p(mm(100, .24, .85), 6.2, .30)
    elif clip == 'Revolcon': a, b, c = I; p(orden(2, 1.0), .15, .16, .1); p(oh(116, .3, 1.3), a - .5, .34); p(caida(), a + .15, 1.0); p(pisoton(.8), a + .15, .8); [p(hojas(.32, 9, .3), b + .36*k, .42, .15*(-1)**k) for k in range(7)]; [p(tonk(1.3)*.6, b + .1 + .72*k, .14, .1) for k in range(4)]; p(ja(4, 112, .18), b + .3, .40); p(ja(4, 118, .18), b + 1.5, .40); p(orden(5, 1.1), 2.8, .18, .25); p(pata_(0), c + .2, .5); p(pata_(1), c + .5, .5); p(tela(.4), 5.0, .5); p(bufa(.4), 5.4, .5); p(mm(96, .3, .9), 5.75, .30)
    elif clip == 'Toma_mate': a, b, c = I; p(mm(92, .3, 1.15), .35, .30); p(sorbe(.8), a, .5); p(glup(), a + .85, .36); p(ah(108, .7, .7), b - .7, .42); p(bufa(.8), b, .28); p(orden(2, 1.1), 4.2, .16, .15); p(oh(118, .2, 1.3), 4.4, .28); p(sorbe(.4), c + .1, .28, .15); p(alarma()*.7, c + .55, .28, .1, .3); p(uy(), c + .6, .24, .15); p(orden(7, 1.35, .06), c + .9, .24, .15); p(ja(4), 6.0, .38)
    elif clip == 'Se_rasca': a, q_, d = I; p(oh(118, .4, 1.4), .5, .34); [p(pico(mix(ras(.16, 620), madera(170, .10)*.6)), a + .24*k, .52, .1) for k in range(int((q_ - a)/.24))]; p(mm(88, .7, 1.1), a + .3, .40); p(mm(94, .8, 1.15), a + 1.5, .42); p(uy(), 2.6, .12, .1); p(crac_(), q_, 1.0, .1); p(oh(132, .2, 1.5), q_ + .08, .42); p(tronco_(), d, .9, .1); p(tronco_()*.6, d + .22, .5, .1); p(mm(100, .24, .8), 5.0, .34); p(tararea([('D5', 0, .9), ('G5', 1, .9), ('E5', 2, .9), ('D5', 3, .9)], .30), d + 1.7, .24, 0, .3); p(orden(3, .8), 5.4, .18, .15)
    elif clip == 'Levanta_tronco': a, b, c, d = I; p(ah(108, .2, 1.2), .4, .28); p(esfuerza(92, .8), a, .5); p(madera(210, .12), a, .5); p(esfuerza(100, .8), b, .5); p(esfuerza(108, .7), c, .5); [p(manda(), t + .5, .22, .15) for t in (a, b)]; p(orden(4, 1.2), 3.9, .22, .15); p(aspira(.3, 420, 560), 4.4, .24, .1); p(tronco_(), d, 1.0); p(pisoton(.6), d, .6); p(ay(190, .7), d + .10, .70, 0, .3); p(uy(), d + .12, .16, .1); [p(pata_(k), d + .55 + .3*k, .5) for k in range(4)]; [p(ay(170, .16), d + .55 + .6*k, .26) for k in range(2)]; p(llora_(.6), 6.2, .22)
    elif clip == 'La_mosca': a, b = I; p(mosca(a - .1), 0, .20, .1); p(mm(96, .24, 1.2), .8, .26); p(fuu(.16, 400, 1800), a - .14, .4); p(cachetada(), a, .95); p(coco()*.6, a, .4); p(ay(150, .3), a + .04, .42); p(mosca(b - a - .3), a + .25, .16, -.1); p(mm(80, .4, .85), 3.6, .34); p(fuu(.3, 200, 1300, .8), b - .24, .6); p(tonk(.9), b, 1.15, 0, .4); p(coco(), b, .7); p(uy(), b + .05, .18, .1); p(estrellas(8, .2), b + .35, .20, 0, .3); p(oh(110, .5, .7), b + .5, .36); p(mosca(1.4), b + .5, .12, .2); p(caida()*.5, b + .5, .2)
    elif clip == 'La_foto_del_peloton': a, b, l, ab = I; p(tonk(.9)*.5, .05, .30); p(pop(500, .07), a - .3, .22, .1); p(tic(1), a, .4, .1); p(orden(3, 1.0), a + .2, .20, .1); p(mm(98, .3, 1.2), a + .5, .28); [p(tic(k), b - .26 + .09*k, .24, .05) for k in range(3)]; p(orden(4, 1.2), b + .2, .22, .05); p(mm(104, .4, 1.15), b + .5, .36); p(sus_(.7), 2.9, .32); p(aspira(.24, 180, 260), l - .2, .28); p(paso_bajo(llora_(1.1), 1500), l + .1, .40, 0, .3); p(uy(), 3.4, .10, .1); p(orden(1, .8), ab - .5, .14, .1); p(corazon(), ab + .3, .38, 0, .5); p(mm(104, .8, 1.1), ab + .5, .44); p(iii(.3)*.6, ab + .9, .12, .1)
    elif clip == 'Caminar_loop': [p(pata_(k), .04 + .52*k, .62, .1*(-1)**k) for k in range(5)]; [p(clac(900)*.5, .16 + 1.04*k, .10) for k in range(2)]; p(orden(2, 1.0), .7, .11, .1); p(bufa(.3), 1.55, .22)
    elif clip == 'Correr_loop': [p(pata_(k, 1.4), .02 + .30*k, .80, .1*(-1)**k) for k in range(7)]; [p(bufa(.22), .16 + .6*k, .34) for k in range(3)]; p(iii(.6), .3, .14, .1); p(fuu(1.7, 160, 800, .5), 0, .2)
    elif clip == 'Retirada_loop': [p(pata_(k), .03 + .46*k, .6, .1*(-1)**k) for k in range(5)]
    elif clip == 'Se_estrella': h, = I; p(visor(), .14, .6); p(ras(.24, 700), .34, .4); p(manda(), .18, .24, .1); p(galope(h - .6, .12), .58, .9); p(iii(.6), .75, .20); p(fuu(h - .6, 160, 1500, .9), .6, .6); p(derrumbe(1.0), h, 1.05, 0, .35); p(tonk(.8), h, 1.0); p(coco(), h, .7); p(madera(150, .4), h + .02, .6); p(ay(140, .4), h + .06, .42); p(caida(), 2.36, .85); p(estrellas(10, .22), h + .6, .22, 0, .3); p(oh(108, .5, .75), 2.7, .32); p(uy(), 1.9, .14, .1); p(orden(3, .8), 3.5, .18, .1); p(pata_(0), 4.6, .45); p(pata_(1), 4.9, .45); p(mm(98, .3, .85), 5.3, .32)
    elif clip == 'Golpe_fuerte': h, s0 = I; p(porrazo(1.2), h, 1.0); p(ay(150, .4), h + .03, .5); p(uy(), h + .05, .16, .1); p(caida(), s0, 1.0); p(pisoton(.8), s0, .7); p(estrellas(5), s0 + .32, .18, 0, .3); p(orden(4, 1.2), 1.4, .22, .1); p(bufa(.4), 1.7, .55); p(pata_(0), 2.0, .5); p(tonk(.8), 2.45, .5); p(mm(88, .3, 1.2), 2.5, .3)
    elif clip == 'Aturdido_loop': p(estrellas(9, .22), .04, .24, 0, .3); p(tobogan(300, 380, 1.9, .13, 1.1), .02, .10); p(oh(100, .7, .8), .5, .30); p(orden(1, .6), 1.3, .12, .1)
    elif clip == 'Duerme_loop': p(ronca(), .3, .42); p(ronca()[:int(1.7*SR)], 3.0, .38); p(uy()*.5, 2.5, .05, .1)
    elif clip == 'Victoria': a, b, s_ = I; p(aspira(.5, 120, 220), a - .55, .4); p(muu(1.2, 104), a, 1.0, 0, .4); p(pum(80, 30, .6, 340), a, .5); p(tonk(.7), b, .8); p(orden(6, 1.2), a + .4, .18, .1); p(corazon(), s_ + .2, .28, 0, .5); p(tararea([('G4', 0, .9), ('B4', 1, .9), ('D5', 2, .9), ('B4', 3, .9), ('E5', 4, .9), ('D5', 5, .9), ('B4', 6, .9), ('G4', 7, .9)], .30), s_ + .25, .30, 0, .3); [p(pata_(k, .6), s_ + .25 + .30*k, .30, .1*(-1)**k) for k in range(8)]; p(oh(130, .2, 1.4), 6.6, .36); p(mm(100, .2, .85), 6.8, .3)
    elif clip == 'Muerte':
        h, sa, ca, e_ = I; p(porrazo(1.1), h, .95); p(ay(150, .4), h + .03, .5); p(uy(), h + .05, .16, .1); [p(pata_(k), t, .45) for k, t in enumerate((.40, .78))]; p(tonk(.7), .96, .8); p(jadea(3, .44), 1.2, .44); p(ah(108, .3, .7), 1.9, .30); p(orden(2, .8), 2.1, .16, .1); p(mm(104, .4, 1.15), 2.5, .38); p(lana(.2), sa, .2); p(uy(), 3.0, .10, .1); p(tic(1), 3.44, .4, .15); p(corazon(), 3.65, .32, .1, .5); p(mm(100, .5, 1.08), 3.7, .38); p(sus_(.5), ca - .2, .34); p(tobogan(420, 180, .55, .02), ca + .05, .14, 0, .3)
        p(derrumbe(1.6, 2), e_, 1.2, 0, .4); p(pum(58, 23, 1.0, 280), e_, .9); p(caida(), e_, .7); p(uy(), e_ + .06, .22, .15); p(tonk(.8), 5.98, .9, -.15, .4); p(tonk(1.0)*.6, 6.12, .4, -.15, .4); p(orden(1, .7), 6.35, .16, .15); p(tela(.2), 6.62, .28, .15); [p(tela(.10), 6.88 + .24*k, .14, .15) for k in range(5)]; p(paso_bajo(llora_(.7), 3000)*.6, 7.1, .12, .15)
    elif clip == 'Bloqueo': p(tonk(1.1), I[0], .9)

# ------------------------------------------------------------------------------ música: sol mayor, bronces graves, acordeón y cuerdas pellizcadas; la melodía es propia
AC = {'G': (7, 11, 2), 'C': (0, 4, 7), 'D': (2, 6, 9), 'Em': (4, 7, 11), 'Am': (9, 0, 4), 'B': (11, 3, 6), 'Bm': (11, 2, 6)}
BAJ = {'G': 31, 'C': 36, 'D': 38, 'Em': 28, 'Am': 33, 'B': 35, 'Bm': 35}
PROG, PROG_P, PROG_V = ['G', 'D', 'Em', 'C', 'G', 'C', 'D', 'G'], ['Em', 'G', 'C', 'B', 'Em', 'Bm', 'Am', 'B'], ['G', 'Em', 'C', 'D', 'G', 'Em', 'Am', 'D']
TEMA = [[('G4', 0, .9), ('B4', 1, .45), ('D5', 1.5, .45), ('G5', 2, 1.8)], [('F#5', 0, .9), ('E5', 1, .45), ('D5', 1.5, .45), ('A4', 2, 1.8)], [('E5', 0, .9), ('D5', 1, .45), ('B4', 1.5, .45), ('G4', 2, 1.8)], [('C5', 0, .9), ('D5', 1, .45), ('E5', 1.5, .45), ('G5', 2, 1.4), ('E5', 3.5, .4)],
        [('D5', 0, .9), ('G5', 1, .9), ('B5', 2, 1.3), ('A5', 3.5, .4)], [('G5', 0, .9), ('E5', 1, .9), ('C5', 2, 1.8)], [('D5', 0, .45), ('E5', .5, .45), ('F#5', 1, .9), ('A5', 2, .9), ('F#5', 3, .9)], [('G5', 0, 2.6)]]
TEMA_P = [[('E4', 0, .9), ('E4', 1, .45), ('G4', 1.5, .45), ('B4', 2, .9), ('A4', 3, .9)], [('G4', 0, .9), ('F#4', 1, .45), ('D4', 1.5, .45), ('B3', 2, 1.8)], [('C5', 0, .9), ('B4', 1, .45), ('A4', 1.5, .45), ('G4', 2, .9), ('E4', 3, .9)], [('F#4', 0, 1.8), ('D#5', 2, 1.6)],
          [('E5', 0, .9), ('B4', 1, .45), ('E5', 1.5, .45), ('G5', 2, 1.8)], [('F#5', 0, .9), ('D5', 1, .45), ('B4', 1.5, .45), ('F#4', 2, 1.8)], [('A4', 0, .45), ('C5', .5, .45), ('E5', 1, .9), ('A5', 2, .9), ('G5', 3, .9)], [('F#5', 0, .9), ('D#5', 1, .9), ('B4', 2, 1.8)]]
VALS = [[('D5', 0, 1.8), ('B4', 2, .9)], [('G5', 0, 1.8), ('E5', 2, .9)], [('E5', 0, .9), ('G5', 1, .9), ('C6', 2, .9)], [('A5', 0, 2.6)], [('B5', 0, 1.8), ('G5', 2, .9)], [('E5', 0, 1.8), ('G5', 2, .9)], [('C5', 0, .9), ('E5', 1, .9), ('A5', 2, .9)], [('F#5', 0, 2.4)]]
PICARO = [[('G3', 0), ('B3', .75), ('D4', 1), ('G4', 2), ('D4', 3)], [('E4', 0), ('G4', 1), ('F#4', 2), ('E4', 3)], [('C4', 0), ('E4', .75), ('G4', 1), ('E4', 2), ('C4', 3)], [('D4', 0), ('F#4', 1), ('A4', 2)]]
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
def musica(Z, t0, t1, tipo, vol):
    """tipo: marcha, pelea, vals, picaro, triste, nana o fiesta."""
    P_ = dict(marcha=.50, pelea=.41, vals=.44, picaro=.46, triste=.66, nana=.56, fiesta=.38)[tipo]; comp = 3 if tipo in ('vals', 'nana', 'triste') else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = k % 8; ac = (PROG_P if tipo == 'pelea' else PROG_V if comp == 3 else PROG)[c]; A = _voc(ac, 52); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.2, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo in ('marcha', 'fiesta'):
            for a, m in ((0, B_), (2, B_ + 7)): n(metal, m + (12 if m < 36 else 0), a, .8, .46, -.15, .10); n(bajo, m, a, .7, .5, 0, .05); g(bombo(.9), a, .40)
            for a in (1, 3): [n(acordeon, m, a, .42, .16, .25, .12) for m in A]; g(pandero(.5), a, .14, .3)
            for a, v in ((0, .7), (1.5, .3), (2, .7), (3, .5), (3.5, .4)): g(caja(.6), a, .15*v, .12, .15)
            for q, a, d in TEMA[c]: n(metal, nota(q) - 12, a, d*.92, .38, -.12, .25); n(clarinete, nota(q), a, d*.9, .24, .12, .22); (n(flauta, nota(q) + 12, a, d*.8, .16, .25, .3) if k >= 4 or tipo == 'fiesta' else None)
            if c in (0, 4) and tipo == 'fiesta': g(crash(.6), 0, .22, .2, .3)
        elif tipo == 'pelea':
            for a in (0, .75, 2, 2.75): g(timbal(82, .9), a, .46 if a in (0, 2) else .26, -.1)
            for a in (0, 2): g(bombo(1.0), a, .55)
            for a in (1, 3): g(caja(.9), a, .40, .1, .2)
            for a in np.arange(0, 4, .5): n(bajo, B_ + (12 if B_ < 30 else 0), float(a), .42, .50, 0, .04); n(cuerdas, A[int(a*2) % 3], float(a), .3, .20, .3, .15, corto=True); g(platillo_cerrado(.6), float(a) + .25, .11, .3)
            n(metal, B_ + 12, 0, 1.2, .34, -.25, .15); n(metal, B_ + 19, 2, 1.0, .24, -.25, .15); [n(cuerdas, m, 0, 3.8, .08, .2, .3) for m in A]
            if c in (0, 4): g(crash(.6), 0, .22, .2, .3)
            if c % 4 == 3: [g(timbal(118 - 12*q, .9), 3 + .25*q, .38, -.3 + .2*q) for q in range(4)]
            for q, a, d in TEMA_P[c]: n(metal, nota(q), a, d*.95, .42, -.12, .28); n(cuerdas, nota(q) + (12 if k >= 8 else 0), a, d*.9, .20, .15, .2)
        elif tipo == 'vals':
            n(bajo, B_ + 12, 0, .9, .44, 0, .06); [n(acordeon, m, a, .5, .13, .2, .2) for a in (1, 2) for m in A]; [n(pizz, m + 12, a, .4, .13, -.2, .2) for a in (1, 2) for m in A[:2]]
            for q, a, d in VALS[c]: n(marimba, nota(q) + 12, a, d, .22, .1, .35); n(clarinete, nota(q) - 12, a, d*.95, .30, -.12, .3)
        elif tipo == 'picaro':
            for a in (0, 2): n(bajo, B_ + 12, a, .45, .46, 0, .05); g(bombo(.6), a, .20)
            for a in (1, 3): [n(pizz, m, a, .3, .20, .2, .15) for m in A]; g(madera(760, .05), a, .13, -.3, .2)
            for q, a in PICARO[c % 4]: n(metal, nota(q), a, .40, .30, -.1, .2); n(pizz, nota(q) + 24, a, .3, .24, .1, .2)
        elif tipo == 'nana':
            [n(marimba, m + 12, a, 1.2, .20, .15, .4) for m, a in zip(A, (0, 1, 2))]; n(cuerdas, B_ + 24, 0, 3, .16, 0, .5)
            for q, a, d in VALS[c]: n(campana, nota(q) + 12, a, d, .14, .05, .5); n(flauta, nota(q), a, d, .15, -.2, .5)
        elif tipo == 'triste':
            for m in A: n(cuerdas, m, 0, 3, .22, .1, .5)
            n(cuerdas, B_ + 24, 0, 3, .22, -.2, .4); n(punteo, A[0] + 12, 0, 1.6, .15, .2, .4); n(punteo, A[1] + 12, 1, 1.6, .15, .2, .4)
            for q, a, d in VALS[c]: n(clarinete, nota(q) - 12, a, d*1.05, .32, -.1, .5)
        k += 1

V_CALLA = ('Duerme_loop', 'La_foto_del_peloton')          # antes de estas escenas se corta el eco
def pista(video):
    import bisonte_video as V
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
        mu(0, s('Te_vio', .46), 'marcha', .80); mu(s('Te_vio', 1.9), s('Planchazo', 1.5), 'pelea', .46); mu(s('Planchazo', 2.2), s('Planchazo', 4.9), 'picaro', .74); mu(s('Lazo_de_lana', 0), s('Abrazo_blindado', .30), 'pelea', .42); mu(s('Abrazo_blindado', .45), z('Abrazo_blindado'), 'vals', .82); mu(s('Bola_Bolita'), s('Bramido', .5), 'pelea', .42)
        mu(s('Bramido', 2.9), s('Muro', 3.0), 'pelea', .44); mu(s('Muro', 3.1), z('Muro'), 'vals', .8); mu(s('Devuelve_el_golpe'), s('Estampida', 5.24), 'pelea', .46); mu(s('Estampida', 6.6), z('Estampida'), 'picaro', .7); mu(s('Saludo'), total, 'fiesta', .62)
    else:
        mu(0, z('Idle_loop'), 'marcha', .80); mu(s('Teje', .1), z('Teje'), 'vals', .66); mu(s('Bufanda_para_Bolita', .1), z('Bufanda_para_Bolita'), 'nana', 1.0); mu(s('Se_esconde', .7), z('Se_esconde'), 'picaro', .72); mu(s('Casi_la_pisa', 0), s('Casi_la_pisa', .78), 'marcha', .6); mu(s('Casi_la_pisa', 2.5), z('Casi_la_pisa'), 'vals', .8)
        mu(s('Espejo', .2), z('Espejo'), 'picaro', .66); mu(s('Se_rasca', .3), s('Se_rasca', 3.62), 'vals', .62); mu(s('Se_rasca', 5.2), z('Se_rasca'), 'picaro', .6); mu(s('La_foto_del_peloton', .2), s('La_foto_del_peloton', 5.0), 'triste', .9); mu(s('La_foto_del_peloton', 5.4), z('La_foto_del_peloton'), 'nana', 1.05); mu(s('Toma_mate', .1), s('Toma_mate', 5.25), 'vals', .62); mu(s('Levanta_tronco', .2), s('Levanta_tronco', 4.98), 'marcha', .60); mu(s('La_mosca', 3.2), s('La_mosca', 4.55), 'pelea', .36)
        mu(s('Caminar_loop'), z('Correr_loop'), 'marcha', .60); mu(s('Se_estrella', .1), s('Se_estrella', 1.40), 'pelea', .42); mu(s('Se_estrella', 2.6), z('Se_estrella'), 'picaro', .6); mu(s('Aturdido_loop'), z('Aturdido_loop'), 'picaro', .5); mu(s('Revolcon', 1.4), z('Revolcon'), 'fiesta', .5); mu(s('Duerme_loop'), z('Duerme_loop'), 'nana', .95); mu(s('Victoria', 2.2), z('Victoria'), 'fiesta', .62); mu(s('Muerte', 1.05), s('Muerte', 4.8), 'triste', .85); mu(s('Muerte', 6.4), total, 'nana', 1.0)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.95; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 32), -17.0, .72)

def junta(video, salida, crf=25):
    import bisonte_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.60:level=0:attack=2:release=60', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import bisonte_video as V
        Z = Mezcla(12, False); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
