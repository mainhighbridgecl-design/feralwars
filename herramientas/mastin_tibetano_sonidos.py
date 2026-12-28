"""La voz y los ruidos del Mastín tibetano jugable: juego/audio/efectos/mt_*.ogg y su volumen en indice.json.

    python3 herramientas/mastin_tibetano_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (PROPIO) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Voz de perro enorme: un trueno corto
que sale del fondo del pecho, y de repente, cuando se emociona, un gemidito de cachorro. Lo demás es madera, hierro del farol, piedra y nieve. Van bajitos, porque
los oye quien juega todo el rato.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba
from raton_ladron_sonidos import N_, env, tin, tela, zum
from buho_hechicero_sonidos import suma, glup, estallido as bum, estrellitas
from lobo_feroz_sonidos import grune, rugido, pisoton, aulla, puerta, aldaba, uf, nieve, sopla, piedra, ladrillos, suspira, mm, ronca, traga
from maine_coon_sonidos import silbido
from voces import habla
import sonidos_juego as S

TAU = 2*math.pi; TALLA = 1.06; PON = lambda seg, *c: S.corto(seg, *c); J = {}
def suena(n, que): return lambda f: J.__setitem__('mt_' + n, (f, que))
def dice(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.60, aire=.10, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.25, sem=sem, **k)
def guau(f=92, v=1.0, sem=3, seg=.27):
    """El ladrido: un golpe de aire y la boca que se abre y se cierra."""
    x = dice(seg, [(0, f*1.15), (.14, f*1.75), (.45, f*1.42), (1, f*.72)], [(0, 'u'), (.16, 'a'), (.55, 'o'), (1, 'u')], ((0, 0), (.03, 1), (.35, .85), (1, 0)), v=1.1, sem=sem, ronco=1.1, sopla=1.2)
    return ef.mix(x, rugido(seg*.9, .55, f*1.2, sem + 4, 'a', .55)[:len(x)], ef.golpe_seco(150, 52, .13, .8, 1500)*.55)*v
def guf(v=1.0, f=84, sem=2): return dice(.17, [(0, f*1.2), (.25, f*1.5), (1, f*.8)], [(0, 'u'), (.4, 'o'), (1, 'u')], ((0, 0), (.06, 1), (1, 0)), v=v, sem=sem, sopla=.9, ronco=.8)                  # el ladrido con la boca cerrada
def gemido(seg=.7, f=520, v=1.0, sem=5, baja=.72): return habla(seg, [(0, f*.9), (.22, f*1.22), (.6, f*1.05), (1, f*baja)], [(0, 'm'), (.3, 'i'), (.8, 'i'), (1, 'm')], ((0, 0), (.15, .9), (.7, .7), (1, 0)), ronco=.05, aire=.22, vib=.022, vib_hz=7, talla=.95, v=.62*v, sem=sem)
def jadeo(n=5, cada=.21, v=1.0, sem=3):
    def una(i): k = N_(cada*.8); u = np.linspace(0, 1, k); return paso_banda(ruido(k, sem + i), *((900, 3400) if i % 2 else (500, 2200)))*np.sin(math.pi*u**.75)*.42
    return suma(*[(i*cada, una(i), 1 if i % 2 else .8) for i in range(n)])*v
def golpe_puerta(v=1.0, f=170, sem=2): return ef.mix(puerta(1.0, f, sem), ef.golpe_seco(96, 40, .20, .9, 1300)*.8, aldaba(.26, sem))*v
def farol(v=1.0, sem=3, k=3): r = np.random.default_rng(sem); return suma(*[(i*r.uniform(.07, .13), ef.mix(ef.metalico(r.uniform(880, 1180), .22, (1, 2.3, 3.7), 16)*.16, tin(r.uniform(2300, 2900), 20, .20, sem + i, .3)*.5), .72**i) for i in range(k)])*v
def viento(seg, v=1.0, sem=4): return sopla(seg, v, sem, (220, 1300), .35, .9)
def orejas(seg, hz=8.2, v=1.0, sem=2):
    """Se sacude: las orejas le pegan en la cabeza."""
    n = int(seg*hz); return suma(*[(i/hz, ef.mix(tela(.09, sem + i, (420, 3000))*1.1, ef.golpe_seco(210 + 30*(i % 2), 120, .035, .7, 1900)*.45), math.sin(math.pi*(i + .7)/(n + .4))**.6) for i in range(n)])*v
def ja(f, v=1.0, sem=1, seg=.17): return dice(seg, [(0, f*1.02), (.3, f*1.36), (1, f*.80)], [(0, 'o'), (1, 'o')], sopla=1.0, v=v, sem=sem, ronco=.9)
def tierra(v=1.0, sem=3): return ef.mix(pisoton(1.0, sem), bum(.55, 58, sem)[:N_(.7)]*.55, ladrillos(6, .32, .42, sem))*v

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')                                                                                                 # 0.27
def _(): return PON(1.2, (0, guf(1.0, 88, 3), 1), (.24, guau(96, .62, 5, .22), 1), (.55, jadeo(3, .2, .5), 1))
@suena('risa', 'voz')                                                                                                 # 0.22: siete «jo» desde el fondo de una cueva, y la mano en la puerta
def _(): return PON(1.95, *[(.03 + .2174*i, ja(92*(1.12, 1.06, 1.0, 1.10, 1.02, .95, .90)[i], (.85, 1, .95, 1, .9, .8, .7)[i], 3 + i), 1) for i in range(7)], *[(t, golpe_puerta(.42, 190, 4 + i), 1) for i, t in enumerate((.43, .65, .87))], (1.60, suspira(.7, .36, 92, 6), 1))
@suena('gruñe'.replace('ñ', 'n'), 'voz')                                                                              # 0.10
def _(): return PON(.95, (0, grune(.9, 1.0, 46, 4, 21), 1))
@suena('maza', 'golpe_')                                                                                              # 0.50 y 0.94: la cabeza de la maza contra el suelo
def _(): return PON(.55, (0, ef.mix(pisoton(.9, 3), piedra(.7, 4), ef.metalico(330, .3, (1, 1.7, 2.6), 9)*.16), 1), (.03, farol(.7, 5, 3), .8))
@suena('ladra', 'voz')                                                                                                # 1.28: dos ladridos que mueven la puerta
def _(): return PON(1.0, (0, guau(98, 1.0, 4, .28), 1), (.32, guau(104, 1.1, 7, .30), 1), (.04, farol(.5, 4, 5), .7))
@suena('triste', 'voz')                                                                                               # 0.85
def _(): return PON(2.5, (0, gemido(1.05, 430, 1.0, 5, .62), 1), (1.10, traga(.10, .5, 3), 1), (1.22, traga(.12, .6, 4), 1), (1.55, suspira(.55, .75, 82, 6), 1), (0, viento(2.4, .22, 5), 1))
@suena('susto', 'voz')                                                                                                # 0.03
def _(): return PON(.9, (0, gemido(.20, 760, 1.3, 4, .9), 1), (.05, guau(118, .75, 5, .20), 1), (.10, orejas(.30, 9, .6, 3), 1), (.16, farol(.9, 6, 5), 1))
@suena('carino', 'habito')                                                                                            # 0.90: se lo comería a abrazos
def _(): return PON(2.3, (0, mm(.72, (78, 104, 74), .85, 5), 1), (.86, gemido(.34, 560, .55, 6, .9), 1), (1.10, mm(.56, (74, 92, 66), .75, 8), 1), *[(.14*i, tela(.10, 3 + i, (300, 2200))*.55, 1) for i in range(14)])
@suena('cumbre', 'habito')                                                                                            # 0.35: el viento de allá arriba, y él que respira hondo
def _(): return PON(2.5, (0, viento(2.4, .85, 6), 1), (.03, ef.mix(piedra(.4, 3), ef.metalico(340, .22, (1, 1.7), 12)*.10), 1), (.75, traga(.55, .5, 4, (240, 1700)), 1), (1.28, mm(.42, (84, 98, 72), .7, 5), 1), (1.27, tin(3520, 7, .7, 2, .6), .8), (1.31, tin(5270, 9, .5, 3, .4), .8))
@suena('victoria', 'voz')                                                                                             # 0.28
def _(): return PON(2.0, (0, guau(100, 1.0, 3, .24), 1), (.32, tierra(.7, 4), 1), (.40, aulla(1.15, .85, 150, 7), 1), (1.50, jadeo(2, .2, .5, 5), 1))
@suena('baile', 'habito')                                                                                             # 0.0: cuatro tiempos de pisotón y tarareo
def _():
    b = [(i*.5, ef.mix(pisoton(.40, 3 + i), farol(.35, 3 + i, 1)), 1) for i in range(4)]; m = [(t, mm(d, (frec(nota(n))*.98, frec(nota(n)), frec(nota(n))*.97), .62, 5), 1) for t, n, d in ((0, 'E2', .22), (.25, 'G2', .22), (.5, 'A2', .42), (1.0, 'G2', .22), (1.25, 'E2', .22), (1.5, 'D2', .40))]; return PON(2.0, *b, *m, *[(.25 + .5*i, ef.golpe_seco(420, 230, .03, .7, 2600)*.30, 1) for i in range(4)])

# ------------------------------------------------------------------ cuando nadie lo apura
@suena('sacude', 'habito')                                                                                            # 0.70
def _(): return PON(2.4, (0, orejas(1.32, 8.4, 1.0, 3), 1), (.05, nieve(.9, .6, 4, (900, 5200)), 1), (.1, farol(.4, 3, 6), 1), (1.55, guf(.55, 84, 5), 1), (1.78, suspira(.5, .5, 84, 6), 1))
@suena('hueso', 'habito')                                                                                             # 1.62: lo roe con toda la cara
def _():
    r = np.random.default_rng(4); return PON(1.95, *[(.02 + .235*i, ef.mix(ef.golpe_seco(r.uniform(620, 860), 360, .030, .9, 4200)*.42, ef.golpe_seco(r.uniform(1500, 2100), 900, .014, 1.0, 6500)*.22, tela(.10, 3 + i, (500, 2600))*.5), r.uniform(.7, 1)) for i in range(8)], *[(.28 + .52*i, mm(.26, (80, 92, 74), .42, 5 + i), 1) for i in range(3)])
@suena('silba', 'habito')                                                                                             # 4.14: yo no fui
def _(): return PON(.80, (0, silbido(('G4', 'A4', 'G4', 'E4'), .17, 1.0), 1))
@suena('puerta', 'golpe_')                                                                                            # la puerta que se planta
def _(): return PON(.6, (0, golpe_puerta(.9, 160, 3), 1), (.04, farol(.9, 4, 4), 1))
@suena('eh', 'voz')                                                                                                   # el «¿eh?» de cuando asoma los ojos
def _(): return PON(.45, (0, dice(.26, [(0, 96), (.5, 104), (1, 158)], [(0, 'm'), (.3, 'e'), (1, 'm')], v=.9, sem=4, ronco=.4), 1))
@suena('rasca', 'habito')                                                                                             # 0.46: la pata que le marca el ritmo sola
def _(): return PON(2.0, *[(.115*i, ef.mix(tela(.07, 3 + i, (900, 5200))*.9, ef.golpe_seco(150, 80, .03, .6, 1200)*.35), .9) for i in range(14)], (.25, mm(1.1, (76, 98, 70), .7, 6), 1), (1.55, gemido(.28, 520, .4, 4, .8), 1))
@suena('bostezo', 'voz')                                                                                              # 0.80: un bostezo de caverna que termina en gemidito
def _(): return PON(2.1, (0, dice(1.10, [(0, 78), (.35, 112), (.7, 104), (1, 90)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.85, sem=5, aire=.55, ronco=.5), 1), (.92, gemido(.34, 640, .8, 5, .7), 1), (1.46, glup(.5, 3, 2), 1), (1.72, mm(.24, (80, 88, 70), .5, 4), 1))
@suena('ronca', 'habito')                                                                                             # una vez por respiración, dormido con el farol
def _():
    a, b = N_(1.25), N_(1.0); u, w = np.linspace(0, 1, a), np.linspace(0, 1, b); t = np.arange(a)/SR; pul = np.abs(np.sin(math.pi*21*t))**2.2; x = (paso_banda(ruido(a, 4), 90, 620)*1.6 + np.sin(TAU*np.cumsum(62 + 14*u)/SR)*.6)*pul*np.sin(math.pi*u**.8)*.55; y = paso_banda(ruido(b, 5), 320, 1500)*np.sin(math.pi*w**.45)*(1 - w)*.42
    return PON(2.5, (0, x, 1), (1.32, y, 1), (1.30, guf(.18, 70, 4), 1))

# ------------------------------------------------------------------ habilidades y pelea
@suena('toc', 'golpe_')                                                                                               # Provocar, 0.12: ¡TOC, TOC, TOC!, y los ladridos
def _(): return PON(1.35, *[(.18*i, ef.mix(golpe_puerta(1.0 + .1*i, 150 + 6*i, 3 + i), pisoton(.45, 4 + i)), 1) for i in range(3)], (.56, guau(100, 1.0, 4, .28), 1), (.88, guau(92, 1.05, 6, .32), 1))
@suena('aullido', 'rugido')                                                                                           # Aullido helado, 0.12
def _(): return PON(1.6, (0, aulla(1.18, 1.05, 138, 6), 1), (.05, aulla(1.10, .35, 208, 9), 1), (.05, viento(1.4, .8, 5), 1), *[(.2 + .16*i, tin(3400 + 620*(i % 3), 22, .2, 4 + i, .3)*.5, .8) for i in range(6)])
@suena('montana', 'rugido')                                                                                           # Guardián del Himalaya, 0.11: la clava, y aúlla la montaña entera
def _():
    h = aulla(1.35, 1.0, 116, 7); eco = suma((0, h, 1), (.19, paso_bajo(h, 1700)*.45, 1), (.40, paso_bajo(h, 1000)*.25, 1)); return PON(2.6, (0, ef.mix(golpe_puerta(1.0, 140, 3), tierra(.9, 5)), 1), (.10, bum(1.3, 46, 5)*.8, 1), (.13, ladrillos(16, .9, .6, 6), 1), (.42, eco, 1), (.42, rugido(1.2, .45, 66, 8, 'o', .8), 1))
@suena('bastion', 'golpe_')                                                                                           # 0.17: la planta y crece la cordillera
def _(): return PON(1.5, (0, ef.mix(golpe_puerta(1.15, 136, 3), tierra(1.0, 4)), 1), *[(.05 + .055*i, piedra(.75 - .06*i, 3 + i), 1) for i in range(7)], (.05, ladrillos(12, .6, .6, 7), 1), (.18, farol(.7, 3, 4), 1), (.10, guf(.8, 78, 4), 1))
@suena('coraza', 'golpe_')                                                                                            # 0.14
def _(): return PON(1.2, (0, tierra(.95, 4), 1), *[(.05 + .05*i, piedra(.6, 5 + i), 1) for i in range(5)], (.02, grune(.7, .7, 50, 5, 22), 1), (.42, ef.mix(piedra(.5, 11), piedra(.4, 12)), 1))
@suena('nieve', 'habito')                                                                                             # Pelaje de nieve, 0.06
def _(): return PON(1.5, (0, orejas(.85, 8.4, 1.0, 5), 1), (.10, nieve(1.0, 1.0, 6, (700, 5600)), 1), *[(.25 + .13*i, tin(3000 + 700*(i % 4), 20, .24, 3 + i, .3)*.55, 1) for i in range(7)], (.95, guf(.6, 88, 5), 1))
@suena('avalancha', 'rugido')                                                                                         # 0.02: corre y se le viene la montaña detrás
def _():
    n = N_(1.0); u = np.linspace(0, 1, n); r = paso_banda(ruido(n, 5), 60, 900)*np.sin(math.pi*u**.6)*1.1; return PON(1.4, (0, rugido(.62, .9, 84, 5, 'a', .8), 1), (0, r, 1), (.38, ef.mix(golpe_puerta(1.0, 140, 5), bum(.8, 54, 4)), 1), (.40, nieve(.8, 1.0, 5, (500, 4200)), 1), (.42, ladrillos(9, .5, .5, 4), 1))
@suena('alud', 'esfuerzo')                                                                                            # 0.10: llama a la nieve
def _(): return PON(.75, (0, dice(.46, [(0, 88), (.4, 132), (1, 150)], [(0, 'u'), (.4, 'o'), (1, 'a')], v=.9, sem=5, ronco=.9), 1), (.10, zum(.5, 180, 420, .45, .7, .5, 4), 1))
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.30, (0, uf(.9, 88, 4, .22), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.46, (0, rugido(.36, .9, 92, 5, 'a', .6), 1), (0, guf(.5, 96, 6), 1))
@suena('duele', 'esfuerzo')
def _(): return PON(.34, (0, ef.mix(guf(.9, 104, 5), gemido(.18, 600, .35, 4, .8)), 1))
@suena('cae', 'golpe_')                                                                                               # 0.62: la tierra tiembla, y la puerta después
def _(): return PON(1.5, (0, ef.mix(tierra(1.1, 5), pisoton(.9, 7)), 1), (.04, suspira(.9, .5, 76, 5), 1), (.20, golpe_puerta(.8, 150, 6), 1), (.34, golpe_puerta(.35, 180, 7), 1), (.24, farol(1.0, 5, 6), 1))
@suena('levanta', 'esfuerzo')                                                                                         # 0.10
def _(): return PON(1.35, (0, dice(.46, [(0, 80), (.5, 98), (1, 70)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=.8), 1), (.60, golpe_puerta(.55, 165, 4), 1), (.66, orejas(.42, 8.4, .7, 4), 1))

# ------------------------------------------------------------------ paladín: la puerta, el farol, la cuerda y el canto. Estos los pone juego3d/habilidades/recetas_paladin.gd, también para el Rottweiler y el Pastor alemán
def acorde(seg, notas, v=1.0, ataque=.10, cae=1.4, sem=3, brillo=.35, vib=.004):
    """Luz que suena: un acorde de armónio con campanas adentro. Cada nota son dos voces apenas desafinadas."""
    n = N_(seg); t = np.arange(n)/SR; r = np.random.default_rng(sem); x = np.zeros(n)
    for k, q in enumerate(notas):
        f = frec(nota(q))
        for de in (-.0022, .0026):
            w = TAU*f*(1 + de)*t + vib*f/5.2*np.sin(TAU*5.2*t + r.uniform(0, 6)); x += sum(np.sin(w*h + r.uniform(0, 6))*g*np.exp(-t*cae*(h - 1)*.35) for h, g in ((1, 1.0), (2, .42), (3, .24), (4, .13), (5, brillo*.25), (6, brillo*.18)))/(1 + .25*k)
    return x*np.minimum(1, t/ataque)*np.exp(-np.maximum(0, t - ataque)*cae)*np.minimum(1, (seg - t)/.08)*.11*v
def bronce(f=196, seg=1.4, v=1.0, sem=2): return ef.mix(ef.metalico(f, seg, (1, 2.0, 2.41, 3.02, 4.17, 5.43), 2.6)*.42, ef.metalico(f*1.006, seg, (1, 2.0, 3.0), 2.2)*.25, ef.golpe_seco(f*3, f*1.6, .035, .7, 5200)*.45)*v          # la aldaba, el gong
def lumbre(seg=.6, v=1.0, sem=4, sube=True): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 260, 2600)*(np.sin(math.pi*u**(.6 if sube else 1.4)))*(.7 + .3*np.sin(TAU*13*u*seg + 1.2*np.sin(TAU*5*u)))*.5*v
def motas(k=7, v=1.0, sem=3, seg=.8): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), tin(r.choice([2349, 2637, 2960, 3520, 3951]), 16, .30, sem + i, .4), r.uniform(.4, 1)) for i in range(k)])*v
def aspas(seg, hz, v=1.0, sem=5, f=(240, 1900)):
    """Algo grande que da vueltas: el aire se corta dos veces por vuelta."""
    n = N_(seg); t = np.arange(n)/SR; fa = TAU*hz*t; e = np.abs(np.sin(fa))**2.2; return paso_banda(ruido(n, sem), *f)*(.18 + .82*e)*.62*v
@suena('vuela', 'golpe_')                                                                                             # Puerta voladora: va, gira y vuelve; .99 en total
def _():
    n = N_(1.0); t = np.arange(n)/SR; lejos = np.interp(t, [0, .45, .51, .99], [1, .34, .34, 1.0]); return PON(1.05, (0, aspas(1.0, 3.66, 1.25, 5)*lejos, 1), (0, ef.metalico(410, 1.0, (1, 1.62, 2.3), 1.2)[:n]*.10*lejos*(.5 + .5*np.abs(np.sin(TAU*3.66*t))), 1), (0, zum(.16, 300, 900, .8, .7, .3, 3), 1))
@suena('tranca', 'golpe_')                                                                                            # .02 se corre la madera; .215 ¡CLAC!
def _(): return PON(1.0, (.02, tela(.19, 4, (240, 1500))*1.6, 1), (.03, ef.metalico(620, .16, (1, 1.7), 16)*.10, 1), (.205, ef.mix(golpe_puerta(1.2, 128, 5), ef.metalico(300, .42, (1, 1.52, 2.61, 4.0), 8)*.42, ef.golpe_seco(1900, 1100, .022, 1.0, 7000)*.5), 1), (.24, farol(.7, 5, 3), 1), (.49, golpe_puerta(.45, 150, 7), 1), (.215, acorde(.70, ('D3', 'A3', 'D4'), .55, .03, 4.0), 1))
@suena('aldaba', 'golpe_')                                                                                            # .02 la argolla se levanta; .26 ¡TOC! y queda sonando
def _(): return PON(2.0, (.03, ef.metalico(980, .18, (1, 1.5), 14)*.10, 1), (.10, tela(.10, 3, (900, 4000))*.6, 1), (.255, ef.mix(golpe_puerta(1.0, 140, 3), bronce(174, 1.7, 1.25, 4)), 1), (.345, bronce(174, 1.0, .35, 5), 1), (.27, acorde(1.3, ('G3', 'D4', 'G4', 'B4'), .7, .06, 2.2, 5), 1), (.30, motas(6, .5, 4, .7), 1))
@suena('devuelve', 'golpe_')                                                                                          # el golpe rebota en la cara de oro
def _(): return PON(.75, (0, bronce(330, .7, 1.0, 6), 1), (0, zum(.20, 700, 2200, .7, .6, .2, 4), 1), (.02, ef.golpe_seco(220, 110, .09, .8, 2600)*.6, 1))
@suena('bloquea', 'golpe_')                                                                                           # la tranca aguanta
def _(): return PON(.45, (0, ef.mix(golpe_puerta(1.0, 165, 6), ef.metalico(360, .26, (1, 1.52, 2.6), 12)*.36), 1))
@suena('cinco', 'golpe_')                                                                                             # 0 · .26 · .52 · .78 · 1.04, cada uno un poco más arriba; el último hunde el piso
def _(): return PON(2.0, *[(.26*i, ef.mix(golpe_puerta(.80 + .06*i, 134 + 13*i, 3 + i), ef.golpe_seco(92, 48, .13, .8, 1500)*.6), 1) for i in range(4)], *[(.26*i + .13, zum(.12, 260, 760, .45, .7, .6, 3 + i), 1) for i in range(4)], (1.04, ef.mix(golpe_puerta(1.25, 112, 9), tierra(1.15, 6), bum(.8, 48, 4)), 1), (1.06, bronce(146, .8, .30, 7), 1), (1.08, ladrillos(9, .5, .5, 6), 1))
@suena('cruz', 'golpe_')                                                                                              # Mazazo en cruz: 0 y .22
def _(): return PON(1.25, (0, ef.mix(pisoton(.8, 3), ef.metalico(294, .5, (1, 2.0, 3.01, 4.2), 6)*.36), 1), (.12, zum(.11, 380, 1300, .55, .7, .6, 4), 1), (.22, ef.mix(pisoton(.75, 5), ef.metalico(440, .7, (1, 2.0, 3.01, 4.2), 5)*.40), 1), (.23, acorde(.9, ('D4', 'A4', 'D5', 'F#5'), .75, .02, 3.2), 1), (.25, motas(6, .5, 6, .5), 1))
@suena('farol', 'habito')                                                                                             # .14 lo descuelga; .30 se abre la luz
def _(): return PON(2.1, (.12, farol(1.0, 6, 5), 1), (.26, lumbre(.5, .45, 4), 1), (.28, acorde(1.7, ('G3', 'D4', 'G4', 'B4', 'D5'), 1.25, .22, 1.5, 4, .5), 1), (.42, motas(9, .55, 5, .9), 1), (1.18, farol(.7, 8, 4), 1))
@suena('abriga', 'voz')                                                                                               # y un «mmm» tibio, de abuelo
def _(): return PON(1.0, (0, mm(.86, (88, 108, 82), 1.0, 6), 1))
@suena('pisoton', 'rugido')                                                                                           # Pisotón de luz, en el golpe
def _(): return PON(1.6, (0, ef.mix(tierra(1.2, 6), bum(.9, 52, 5)), 1), (.02, acorde(1.1, ('D3', 'A3', 'D4', 'A4'), .9, .02, 2.8, 6), 1), (.03, lumbre(.5, .7, 6, False), 1), (.06, motas(7, .45, 7, .5), 1), (.05, ladrillos(8, .5, .45, 5), 1))
@suena('gran_cruz', 'rugido')                                                                                         # .21 planta la puerta; late a los .55, .90, 1.25 y 1.60
def _():
    pulso = lambda i: ef.mix(bum(.55 + .08*i, 50, 3 + i)[:N_(.8)], acorde(.95 + .25*(i == 3), (('D3', 'A3', 'D4', 'F#4'), ('D3', 'A3', 'E4', 'A4'), ('D3', 'B3', 'D4', 'G4'), ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'))[i], 1.15 + .15*i, .03, 2.3 - .5*(i == 3), 4 + i, .5), lumbre(.35, .5, 5 + i, False))
    return PON(3.0, (.205, ef.mix(golpe_puerta(1.0, 138, 3), farol(.7, 4, 4)), 1), (.28, zum(.30, 160, 900, .55, .8, .9, 5), 1), *[(.55 + .35*i, pulso(i), 1) for i in range(4)], (1.65, motas(9, .5, 6, .9), 1))
@suena('jadea', 'voz')                                                                                                # le costó: tres bocanadas
def _(): return PON(.85, (0, jadeo(4, .19, 1.0, 5), 1), (.02, dice(.30, [(0, 92), (1, 70)], [(0, 'a'), (1, 'u')], v=.45, sem=6, aire=.9, ronco=.6), 1))
@suena('llama', 'rugido')                                                                                             # Cae la cumbre: la maza al cielo y el aire que se junta; cae a los .90
def _():
    n = N_(.95); u = np.linspace(0, 1, n); t = u*.95; dr = sum(np.sin(TAU*np.cumsum(f*(1 + .5*u**2))/SR) for f in (73.4, 110.4, 147.2))*.16*u**1.4; return PON(1.0, (0, dr*np.minimum(1, (.95 - t)/.03), 1), (0, viento(.95, .9, 6)*np.interp(np.arange(N_(.95))/SR, [0, .8, .95], [.2, 1.4, .8]), 1), *[(.08 + .075*i, tin(1760*2**(i/6), 20, .22, 3 + i, .3), .5 + .05*i) for i in range(10)], (.46, zum(.44, 2400, 240, .95, .8, .9, 7), 1))
@suena('cae_cumbre', 'rugido')                                                                                        # y la montaña
def _(): return PON(3.0, (0, ef.mix(bum(1.5, 40, 5), tierra(1.4, 7), golpe_puerta(.5, 90, 4)), 1), (.03, bum(1.0, 34, 8), 1), *[(.04 + .05*i, piedra(.9 - .07*i, 4 + i), 1) for i in range(8)], (.05, ladrillos(22, 1.1, .7, 8), 1), (.06, nieve(1.1, .9, 7, (500, 3600)), 1), (.02, bronce(110, 2.2, .75, 6), 1), (.03, acorde(2.2, ('D2', 'A2', 'D3', 'A3', 'D4'), 1.1, .03, 1.5, 8, .4), 1))
@suena('cordada', 'golpe_')                                                                                           # .12 gira la cuerda; .72 la suelta; 1.09 el puño en el pecho
def _():
    n = N_(.56); t = np.arange(n)/SR; g = aspas(.56, 1.75, 1.0, 6, (420, 3000))*np.minimum(1, t/.12); return PON(1.7, (.12, g, 1), (.70, zum(.26, 1500, 420, 1.0, .7, .25, 5), 1), (.74, tela(.16, 6, (600, 4200))*1.2, 1), (.98, tela(.08, 8, (300, 1800))*1.6, 1), (1.085, ef.mix(pisoton(.7, 4), ef.metalico(250, .22, (1, 1.5, 2.6), 14)*.30), 1), (1.10, acorde(.60, ('G3', 'D4', 'G4'), .8, .02, 4.0, 5), 1))
@suena('refugio', 'golpe_')                                                                                           # .185 la planta; después se abren las otras
def _(): return PON(1.7, (.18, ef.mix(golpe_puerta(1.15, 132, 3), tierra(.8, 4)), 1), *[(.30 + .10*i, golpe_puerta(.55 - .08*i, 180 + 26*i, 5 + i), 1) for i in range(3)], (.22, acorde(1.4, ('D3', 'A3', 'D4', 'F#4'), .85, .10, 1.9, 6), 1), (.26, farol(.6, 3, 4), 1))
@suena('sacrificio', 'golpe_')                                                                                        # .235 y .465, el corazón; .74 se enciende
def _():
    tum = lambda v, f: ef.mix(ef.golpe_seco(f, 38, .22, .5, 700)*1.1, ef.golpe_seco(f*1.9, f, .05, .8, 1800)*.45, ef.metalico(230, .12, (1, 1.5), 22)*.16)*v
    return PON(1.7, (.235, tum(1.0, 92), 1), (.465, tum(1.15, 78), 1), (.72, lumbre(.75, 1.2, 7, False), 1), (.74, bum(.7, 56, 6)[:N_(.9)], 1), (.76, acorde(.9, ('D3', 'F3', 'A3', 'D4'), .7, .03, 2.8, 7), 1))
@suena('latido', 'golpe_')                                                                                            # cada golpe del Sacrificio
def _(): return PON(.45, (0, ef.golpe_seco(96, 40, .20, .5, 800)*1.0, 1), (.01, lumbre(.28, .8, 5, False), 1), (0, ef.golpe_seco(420, 200, .04, .8, 3000)*.4, 1))
@suena('furia', 'rugido')                                                                                             # Sacrificio, .70
def _(): return PON(1.3, (.03, rugido(.98, 1.05, 84, 6, 'a', .6), 1), (.03, dice(.90, [(0, 80), (.2, 128), (.7, 118), (1, 62)], [(0, 'o'), (.2, 'a'), (1, 'o')], v=.8, sem=8, ronco=1.2), 1), (.10, orejas(.45, 9, .5, 5), 1))
@suena('canto', 'rugido')                                                                                             # Canto de la montaña: cuatro estrofas desde los .60, cada 1.5
def _():
    """La voz de abajo de la garganta (una octava bajo la otra) y, encima, el silbido que sale solo de los armónicos. La maza marca el compás contra el suelo."""
    ME = ((('D2', 'D2', 'E2', 'D2'), ('A4', 'D5', 'E5', 'D5')), (('D2', 'F2', 'E2', 'D2'), ('D5', 'F5', 'E5', 'A4')), (('G2', 'F2', 'D2', 'E2'), ('G5', 'F5', 'D5', 'E5')), (('A2', 'G2', 'E2', 'D2'), ('A5', 'F5', 'E5', 'D5')))
    L = []; TI = (0, .30, .62, .92); D_ = 1.46
    for i, (g, s_) in enumerate(ME):
        t0 = .60 + 1.5*i; F = [frec(nota(q)) for q in g]; to = [(0, F[0]*.93), (.05, F[0])] + [x for k in (1, 2, 3) for x in ((TI[k]/D_ - .03, F[k - 1]), (TI[k]/D_ + .03, F[k]))] + [(.95, F[3]), (1, F[3]*.92)]; vo = [(0, 'u'), (.08, 'o'), (.34, 'a'), (.60, 'o'), (.85, 'u'), (1, 'm')]; am = ((0, 0), (.05, 1), (.5, .95), (.86, .8), (1, .15 if i < 3 else 0))
        L += [(t0, habla(D_, to, vo, am, ronco=1.05, aire=.10, vib=.010, vib_hz=5.4, v=1.5, sem=5 + i, talla=1.02), 1), (t0, habla(D_, [(a, b*2) for a, b in to], vo, am, ronco=.45, aire=.08, vib=.012, vib_hz=5.4, v=.70, sem=9 + i, talla=1.02), 1)]
        n = N_(D_); t = np.arange(n)/SR; fs = np.exp(np.interp(t, [x for k in range(4) for x in ((TI[k], TI[k + 1] - .06) if k < 3 else (TI[3], D_))], [math.log(frec(nota(q))) for q in s_ for _ in (0, 1)])); w = np.sin(TAU*np.cumsum(fs*(1 + .010*np.sin(TAU*5.6*t)))/SR)*np.interp(t, [0, .12, .5, 1.25, D_], [0, .5, 1, .8, 0])*.10
        L += [(t0, w, 1), (t0, ef.mix(pisoton(.75, 3 + i), ef.metalico(196, .45, (1, 2.0, 3.0), 7)*.22, piedra(.35, 4 + i)), 1), (t0 + .02, acorde(1.45, (('D3', 'A3'), ('D3', 'A3'), ('G2', 'D3'), ('D3', 'A3', 'D4'))[i], .55, .12, 1.0, 3 + i, .3), 1)]
    return PON(6.75, *L)

# ------------------------------------------------------------------ Berserker: dos hachas hechas con una puerta
from buho_hechicero_sonidos import hoja as hoja_, plumas as plumas_
def fierro(v=1.0, f=520, sem=3, seg=.55): r = np.random.default_rng(sem); return ef.mix(ef.metalico(f*r.uniform(.98, 1.02), seg, (1, 1.47, 2.09, 2.76, 4.1, 5.4), 7)*.34, ef.metalico(f*2.63, seg*.5, (1, 1.8), 15)*.12, ef.golpe_seco(2600, 1500, .016, 1.0, 8000)*.34)*v                # dos hojas gruesas que chocan
def cruje(seg=.6, v=1.0, sem=4, hz=(26, 60), f=(300, 1100)):
    """Madera que cede: chasquidos cada vez más juntos."""
    r = np.random.default_rng(sem); t = 0; L = []
    while t < seg: u = t/seg; L.append((t, ef.mix(ef.golpe_seco(r.uniform(*f), r.uniform(180, 300), .022, .9, 3600)*.55, paso_banda(ruido(N_(.03), int(r.integers(1, 99))), 700, 3200)*env(N_(.03), .001, .026)*.5), r.uniform(.35, 1)*math.sin(math.pi*(.12 + .8*u)))); t += 1/np.interp(u, [0, 1], hz)*r.uniform(.6, 1.5)
    return suma(*L)*v
def salpicon(v=1.0, sem=4, seg=.9): n = N_(seg); t = np.arange(n)/SR; return ef.mix(paso_banda(ruido(n, sem), 380, 5200)*np.minimum(t/.012, 1)*np.exp(-t*6.5)*.85, paso_bajo(ruido(n, sem + 1), 520)*np.minimum(t/.02, 1)*np.exp(-t*9)*1.1, ef.burbujas(seg*.8, 16, 320, 1500, sem)*.40, retrasa(paso_alto(ruido(n, sem + 2), 3200)*np.exp(-t*5)*.20, .10))*v
def retrasa(x, s): return np.pad(x, (N_(s), 0))
def corre_agua(seg, v=1.0, sem=5, f=(260, 2600)): n = N_(seg); t = np.arange(n)/SR; m = .72 + .28*np.sin(TAU*7.3*t + 1.7*np.sin(TAU*2.9*t)); return ef.mix(paso_banda(ruido(n, sem), *f)*m*.62, paso_banda(ruido(n, sem + 3), 1800, 6200)*.16*m, ef.burbujas(seg, int(26*seg), 420, 1700, sem)*.30)*np.minimum(1, np.minimum(t/.05, (seg - t)/.14))*v
@suena('raspa', 'golpe_')                                                                                             # el filo (o el pie del tótem) que va rayando el suelo
def _(): n = N_(.66); t = np.arange(n)/SR; e = np.sin(math.pi*np.clip(t/.66, 0, 1)**.7); return PON(.75, (0, ef.mix(paso_banda(ruido(n, 5), 1500, 5200)*e*(.6 + .4*np.sin(TAU*41*t))*.42, paso_banda(ruido(n, 7), 180, 900)*e*.40, ef.metalico(1240, .6, (1, 1.33, 1.9), 5)[:n]*e[:len(ef.metalico(1240, .6, (1, 1.33, 1.9), 5)[:n])]*.05), 1), *[(.06 + .09*i, piedra(.18, 3 + i), 1) for i in range(6)])
@suena('pecho', 'golpe_')                                                                                             # un puñetazo en su propio pecho: bombo con pelo
def _(): return PON(.36, (0, ef.mix(ef.golpe_seco(104, 44, .16, .7, 1100)*1.0, tela(.07, 4, (200, 1500))*.8, ef.metalico(320, .12, (1, 1.6), 24)*.12), 1))
@suena('hachas', 'golpe_')                                                                                            # ¡CLANG! una contra otra
def _(): return PON(.95, (0, ef.mix(fierro(1.0, 540, 3, .8), fierro(.6, 712, 5, .6)), 1), (.01, ef.golpe_seco(190, 90, .07, .8, 2200)*.45, 1), *[(.03 + .035*i, tin(3400 + 310*i, 22, .22, 4 + i, .3), .5 - .07*i) for i in range(5)])
@suena('tajo', 'golpe_')                                                                                              # el hachazo que entra: aire, fierro y madera
def _(): return PON(.62, (0, ef.mix(ef.golpe_seco(150, 52, .15, 1.0, 2600)*.95, fierro(.55, 430, 6, .4), cruje(.12, .8, 5, (60, 90))), 1), (0, zum(.10, 2400, 500, .8, .7, .2, 4), 1), (.05, suma(*[(i*.03, ef.golpe_seco(900 - 90*i, 420, .02, .8, 4200)*.22, 1 - .15*i) for i in range(4)]), 1))
@suena('gira', 'golpe_')                                                                                              # el hacha (o él) dando vueltas: el aire cortado once veces por segundo; .72 en total
def _(): n = N_(.78); t = np.arange(n)/SR; e = np.minimum(1, t/.05)*np.minimum(1, (.78 - t)/.10); return PON(.80, (0, aspas(.78, 5.4, 1.35, 7, (300, 2600))*e, 1), (0, ef.metalico(470, .8, (1, 1.62, 2.3), 1.4)[:n]*.09*(.4 + .6*np.abs(np.sin(TAU*5.4*t[:len(ef.metalico(470, .8, (1, 1.62, 2.3), 1.4)[:n])]))), 1))
@suena('yunque', 'golpe_')                                                                                            # una plancha que se remacha en su sitio
def _(): return PON(.60, (0, ef.mix(ef.metalico(1130, .55, (1, 2.01, 2.76, 5.4), 7)*.34, ef.metalico(392, .30, (1, 1.52, 2.61), 12)*.30, ef.golpe_seco(240, 120, .05, .8, 3400)*.6), 1))
# ------------------------------------------------------------------ Chamán: un tótem que suena a madera hueca, semillas y agua
@suena('totem', 'golpe_')                                                                                             # el pie del tótem contra la tierra: hueco, con sus cascabeles de semillas y el farol
def _(): return PON(.95, (0, ef.mix(ef.golpe_seco(232, 118, .10, .8, 2600)*.85, ef.golpe_seco(92, 46, .15, .7, 900)*.75, marimba(174.6, .5)*.35 if callable(marimba) else ef.metalico(174, .4, (1, 3.9), 9)*.2), 1), *[(.02 + .028*i, tela(.05, 5 + i, (2600, 7800))*.55, 1 - .10*i) for i in range(8)], (.05, farol(.6, 4, 3), 1))
@suena('pajaro', 'habito')                                                                                            # el pajarito del nido: pío, pío-pío
def _():
    def pio(f, seg=.075, v=1.0): n = N_(seg); u = np.linspace(0, 1, n); return np.sin(TAU*np.cumsum(f*(1 + .42*np.sin(math.pi*u**.7) + .10*u))/SR)*np.sin(math.pi*u)**.8*.42*v
    return PON(.46, (0, pio(3300), 1), (.12, pio(3700, .055), .9), (.19, pio(4000, .085), 1), (.30, pio(3500, .05), .5))
@suena('cruje', 'golpe_')                                                                                             # la corteza que crece y la rama que se dobla
def _(): return PON(.95, (0, cruje(.80, 1.0, 4), 1), (.10, cruje(.55, .6, 9, (14, 40), (160, 520)), 1), (.30, hoja_(.8, 4, .40), 1), (.52, hoja_(.6, 6, .34), 1))
@suena('brota', 'golpe_')                                                                                             # algo que nace: la tierra que se abre, hojas, y tres notas que suben
def _(): return PON(1.35, (0, ef.mix(tela(.16, 4, (240, 2400))*1.1, ef.golpe_seco(160, 90, .07, .8, 1400)*.4), 1), *[(.02 + .055*i, ef.golpe_seco(520 + 110*i, 900 + 130*i, .035, .3, 5200)*.24, 1) for i in range(6)], (.05, hoja_(1.0, 3, .42), 1), (.22, hoja_(.8, 8, .40), 1), (.06, acorde(1.1, ('G4', 'B4', 'D5'), .85, .10, 2.4, 5), 1), (.20, motas(7, .45, 6, .7), 1))
@suena('espiritu', 'rugido')                                                                                          # Gran espíritu: .36 a 1.40, el aullido de algo muy grande y muy lejos
def _(): return PON(2.75, (.30, ef.sala(ef.mix(aulla(1.35, .80, 104, 6), aulla(1.35, .45, 156, 9)), 1.3, .40), 1), (.18, acorde(2.3, ('G2', 'D3', 'G3', 'B3', 'D4'), 1.0, .35, 1.0, 6, .5), 1), (.20, viento(1.9, .7, 6), 1), (.55, motas(12, .9, 5, 1.3), 1), (.22, bum(1.1, 44, 4)*.7, 1))
@suena('raices', 'rugido')                                                                                            # la tierra que revienta y la madera que sale
def _(): return PON(1.35, (0, ef.mix(tierra(1.0, 5), bum(.7, 56, 4)*.7), 1), (.01, cruje(.50, 1.5, 6, (60, 30), (220, 900)), 1), (.05, hoja_(1.0, 5, .5), 1), (.20, hoja_(.8, 7, .5), 1), (.04, ladrillos(9, .5, .40, 6), 1))
@suena('agua', 'rugido')                                                                                              # la ola que revienta
def _(): return PON(1.35, (0, salpicon(1.0, 4, 1.05), 1), (.03, bum(.6, 62, 5)*.55, 1), (.28, salpicon(.35, 9, .7), 1), (.40, ef.burbujas(.7, 9, 380, 1500, 6)*.30, 1))
@suena('rio', 'golpe_')                                                                                               # el agua que sale corriendo del tótem
def _(): return PON(.95, (0, corre_agua(.88, 1.15, 5), 1), (0, zum(.14, 380, 1500, .6, .7, .4, 4), 1))
@suena('lluvia', 'habito')                                                                                            # una llovizna de primavera; 4.5
def _():
    seg = 4.6; n = N_(seg); t = np.arange(n)/SR; r = np.random.default_rng(5); e = np.minimum(1, np.minimum(t/.5, (seg - t)/.7)); x = ef.mix(paso_banda(ruido(n, 4), 2400, 8200)*e*.30, paso_banda(ruido(n, 6), 600, 1900)*e*.16)
    return PON(seg + .1, (0, x, 1), *[(float(r.uniform(.2, seg - .5)), ef.golpe_seco(r.uniform(900, 1700), r.uniform(1800, 2900), .022, .1, 6200)*.13, r.uniform(.3, 1)) for _ in range(95)], *[(.6 + .62*i, tin(float(r.choice([1568, 1976, 2349, 2637])), 9, .7, 4 + i, .5), .22) for i in range(6)])

if __name__ == '__main__': S.FUERTE.update(voz=-27.5, habito=-34.0, golpe_=-27.5, esfuerzo=-31.0, rugido=-23.0); S.guarda(J, [n if n.startswith('mt_') else 'mt_' + n for n in sys.argv[1:]] or None)
