"""La voz y los ruiditos del Maine Coon jugable: juego/audio/efectos/mc_*.ogg y su volumen en indice.json.

    python3 herramientas/maine_coon_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (SUENA) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Voz de gato grande, tibia y grave,
que se le escapa en maullido cuando se emociona. Como los oye quien juega, todo el rato, van bajitos: los esfuerzos casi ni se notan y las gracias son cosquillas.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, frec, nota, marimba
from raton_ladron_sonidos import N_, env, tin, tela, zum, cascabel, Pista
from buho_hechicero_sonidos import suma, retarda, glup, estallido as bum, estrellitas, prende
from lobo_feroz_sonidos import grune, rugido, pisoton
from voces import habla
import sonidos_juego as S

TAU = 2*math.pi; TALLA = 1.00
def dice(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.30, aire=.10, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.2, sem=sem, **k)
def miau(seg, f, v=1.0, sem=2, fin='u', **k):
    """El maullido: boca cerrada, se abre de golpe y se va cerrando."""
    k = {**dict(ronco=.14, aire=.10, talla=1.20, vib=.010, vib_hz=6), **k}; return habla(seg, [(0, f*.86), (.22, f*1.28), (.5, f*1.18), (1, f*.74)], [(0, 'm'), (.10, 'i'), (.34, 'a'), (.66, 'a'), (1, fin)], ((0, 0), (.06, .7), (.25, 1), (.7, .75), (1, 0)), v=v*1.1, sem=sem, **k)
def prr(seg, f=168, v=1.0, sem=3, hz=27):
    """El «prrrt» de cuando saluda."""
    n = N_(seg); t = np.arange(n)/SR; x = habla(seg, [(0, f), (1, f*1.45)], [(0, 'm'), (.5, 'r'), (1, 'i')], ((0, 0), (.1, 1), (.8, .9), (1, 0)), ronco=.2, aire=.12, talla=1.15, sem=sem); return x*(.25 + .75*np.abs(np.sin(math.pi*hz*t)))*v
def ronroneo(seg, v=1.0, sem=4):
    """Va y viene con la respiración: más grave al soltar el aire."""
    n = N_(seg); t = np.arange(n)/SR; r = np.random.default_rng(sem); fase = (t*1.05) % 1; hz = np.where(fase < .48, 27.0, 23.5); ph = np.cumsum(hz)/SR; p = (ph % 1); pul = np.exp(-p*7)*(1 - np.exp(-p*60)); aire = np.sin(math.pi*np.clip(np.where(fase < .48, fase/.48, (fase - .50)/.50), 0, 1))**.55
    b = paso_banda(ruido(n, sem), 90, 520)*1.7 + paso_banda(ruido(n, sem + 1), 520, 1900)*.75; tono = np.sin(TAU*np.cumsum(np.where(fase < .48, 112, 96))/SR)*.55 + np.sin(TAU*np.cumsum(np.where(fase < .48, 224, 192))/SR)*.35; return (b + tono)*pul*aire*np.interp(t, [0, .25, seg - .4, seg], [0, 1, 1, 0])*.75*v
def ja(f, v=1.0, sem=1, letra='a', seg=.135): return dice(seg, [(0, f*1.02), (.3, f*1.30), (1, f*.84)], [(0, letra), (1, letra)], sopla=1.0, v=v, sem=sem, ronco=.55)
def bufido(seg=.4, v=1.0, sem=2): n = N_(seg); u = np.linspace(0, 1, n); return (paso_banda(ruido(n, sem), 1800, 7600)*.8 + paso_banda(ruido(n, sem + 1), 700, 1800)*.4)*np.minimum(1, u*16)*(1 - u)**1.2*.55*v
def lamida(v=1.0, sem=1):
    n = N_(.20); u = np.linspace(0, 1, n); r = np.random.default_rng(sem); rasp = np.repeat(r.uniform(.3, 1, n//130 + 1), 130)[:n]; return suma((0, paso_banda(ruido(n, sem), 900, 5200)*np.sin(math.pi*u**.7)**1.3*rasp*.55, 1), (.135, glup(.55, sem, 1), 1))*v
def peinada(seg, v=1.0, sem=1): return suma(*[(seg*i/9, ef.golpe_seco(1500 + 160*(i % 4), 800, .016, 1.0, 6800)*.16, .6 + .4*math.sin(math.pi*i/9)) for i in range(10)], (0, tela(seg, sem, (900, 5200))*.8, 1))*v
def silbido(ns, cada, v=1.0):
    def una(f, seg): n = N_(seg); t = np.arange(n)/SR; return (np.sin(TAU*np.cumsum(f*(1 + .010*np.sin(TAU*6*t) - .06*np.exp(-t*30)))/SR)*.26 + paso_banda(ruido(n, int(f)), f*.8, f*1.25)*.10)*np.minimum(1, t/.02)*np.minimum(1, (seg - t)/.05)
    return suma(*[(i*cada, una(frec(nota(m)), cada*.95), 1) for i, m in enumerate(ns)])*v
def tarareo(ns, cada, v=1.0): return suma(*[(i*cada, habla(cada*d*.95, [(0, frec(nota(m))*.97), (.2, frec(nota(m))), (1, frec(nota(m))*.99)], [(0, 'm'), (.25, 'o' if i % 2 else 'a'), (1, 'm')], ((0, 0), (.1, 1), (.7, .7), (1, 0)), ronco=.12, aire=.06, talla=1.05, sem=5 + i, v=1.2), 1) for i, (m, d) in enumerate(ns) if m])*v
def leon(seg, v=1.0, sem=5, f=104): return ef.mix(rugido(seg, 1.05, f, sem), rugido(seg*.96, .55, f*1.5, sem + 3, 'a', .7), bum(.45, 74, sem)[:N_(.8)]*.5)*v

J = {}
def suena(n, que): return lambda f: J.__setitem__('mc_' + n, (f, que))
PON = lambda seg, *c: S.corto(seg, *c)

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')
def _(): return PON(1.05, (0, prr(.26, 176, .8), 1), (.22, miau(.46, 262, 1.0, 3, 'o'), 1), (.55, cascabel(.5, 3, 3), .6))
@suena('risa', 'voz')
def _(): return PON(2.35, *[(.02 + .1786*i, ja(172*(1.10, 1.06, 1.0, 1.12, 1.05, .98, 1.02, .94, .88)[i], (.8, 1, .9, 1, .95, .85, .9, .8, .7)[i], 3 + i, 'aaaeaaeaa'[i]), 1) for i in range(9)], (1.74, dice(.44, [(0, 210), (.3, 226), (1, 128)], [(0, 'a'), (1, 'u')], aire=.5, v=.55, sem=15), 1), (.10, cascabel(.35, 5, 5), .4), (.9, cascabel(.35, 6, 5), .4))
@suena('grunido', 'voz')
def _(): return PON(.80, (0, grune(.72, 1.0, 62, 4, 24), 1))
@suena('enojo', 'voz')
def _(): return PON(.80, (0, rugido(.56, .8, 128, 6, 'a', .7), 1), (.02, miau(.50, 240, .5, 5, 'a', ronco=.6), 1))
@suena('pisoton', 'golpe_')
def _(): return PON(.34, (0, pisoton(.8, 3), 1), (.02, cascabel(.6, 4, 2), .6))
@suena('triste', 'voz')
def _(): return PON(2.35, (0, miau(1.02, 236, .85, 7, 'u', vib=.028, vib_hz=5.4), 1), (1.10, ruido(N_(.10), 3)*0 + paso_banda(ruido(N_(.10), 3), 1600, 6000)*env(N_(.10), .03, .05)*.35, 1), (1.22, paso_banda(ruido(N_(.09), 4), 1600, 6000)*env(N_(.09), .03, .05)*.28, 1), (1.52, dice(.72, [(0, 178), (1, 104)], [(0, 'a'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.6, sem=9), 1))
@suena('susto', 'voz')
def _(): return PON(.85, (0, habla(.24, [(0, 260), (.25, 560), (1, 420)], [(0, 'm'), (.15, 'i'), (.4, 'a'), (1, 'u')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.35, aire=.15, talla=1.25, sem=4, v=1.2), 1), (.05, bufido(.42, .8, 3), .8), (.02, cascabel(.9, 7, 5), .7))
@suena('ronroneo', 'habito')
def _(): return PON(2.6, (0, ronroneo(2.5), 1), (1.32, prr(.24, 190, .45, 6), 1))
@suena('mhm', 'voz')
def _(): return PON(.62, (0, dice(.18, [(0, 122), (1, 112)], [(0, 'm'), (1, 'm')], v=1.6, sem=4), 1), (.24, dice(.32, [(0, 130), (.4, 166), (1, 124)], [(0, 'm'), (1, 'm')], v=1.7, sem=5), 1))
@suena('destello', 'habito')
def _(): return PON(.9, (0, tin(3520, 7, .8, 2, .7), 1), (.045, tin(5270, 9, .55, 3, .5), 1), (.02, estrellitas(4, .5, 3, .05), .5))
@suena('victoria', 'voz')
def _(): return PON(1.75, (0, rugido(.22, .5, 150, 3), .7), (.08, dice(.62, [(0, 176), (.18, 276), (.7, 262), (1, 190)], [(0, 'i'), (.2, 'a'), (.8, 'a'), (1, 'u')], v=1.0, sem=6, ronco=.5, sopla=.6), 1), (.80, ja(210, .7, 5), 1), (.98, ja(196, .6, 6), 1), (.08, cascabel(.8, 5, 7), .6), (.46, cascabel(.6, 6, 5), .6))
@suena('baile', 'habito')
def _():
    C = .25; ns = (('D3', 1), ('F3', 1), ('G3', 1), ('F3', 1), ('A3', 1.6), (None, 1), ('G3', 1), ('F3', 1)); return PON(2.0, (0, tarareo(ns, C, .8), 1), *[(C*(2*i + 1), ef.mix(paso_banda(ruido(N_(.05), 8 + i), 1200, 5200)*env(N_(.05), .001, .045)*.5, ef.golpe_seco(1500, 900, .02, 1, 6000)*.2), .7) for i in range(4)], *[(2*C*i, ef.golpe_seco(150, 64, .09, .6, 1500)*.55, .8) for i in range(4)], *[(C*i, marimba(frec(nota(m)), .22)*.20, .8) for i, m in enumerate(('D4', 'A4', 'D5', 'A4', 'F4', 'A4', 'D5', 'C5'))])

# ------------------------------------------------------------------ cuando cree que nadie lo ve
@suena('lame', 'habito')
def _(): return PON(2.35, *[(t, lamida(1.0, 3 + i), 1) for i, t in enumerate((.02, .37, .72))], *[(t, tela(.20, 5 + i, (600, 3600))*.55, 1) for i, t in enumerate((1.16, 1.42, 1.66, 1.88))], (2.05, dice(.22, [(0, 118), (1, 104)], [(0, 'm'), (1, 'm')], v=.9, sem=6), 1))
@suena('ovillo', 'habito')
def _(): return PON(2.95, *[(.04 + .56*i, ef.mix(ef.golpe_seco(330 + 40*(i % 2), 190, .045, .5, 2200)*.45, tela(.07, 3 + i, (500, 2600))*.8), 1) for i in range(5)], *[(.20 + .56*i, prr(.17, 200 + 24*(i % 3), .28, 4 + i, 30), 1) for i in (0, 2, 3)], (2.44, dice(.22, [(0, 150), (.4, 232), (1, 220)], [(0, 'm'), (1, 'm')], v=1.0, sem=9), 1))
@suena('silba', 'habito')
def _(): return PON(.80, (0, silbido(('A5', 'C6', 'A5', 'E5'), .16, 1.0), 1))
@suena('peina', 'habito')
def _(): return PON(2.25, (.0, peinada(.28, 1, 3), 1), (.55, peinada(.28, 1, 4), 1), (1.12, peinada(.30, 1, 5), 1), (1.80, dice(.30, [(0, 126), (.4, 158), (1, 122)], [(0, 'm'), (1, 'm')], v=1.0, sem=7), 1))
@suena('bostezo', 'voz')
def _(): return PON(2.25, (0, dice(1.18, [(0, 128), (.3, 196), (.62, 214), (.85, 300), (1, 150)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .6), (1, 0)), aire=.55, v=.8, sem=5, vib=.012, vib_hz=8), 1), (1.64, glup(.7, 4, 2), .8), (1.90, glup(.6, 5, 2), .8), (1.42, dice(.40, [(0, 124), (1, 96)], [(0, 'a'), (1, 'm')], aire=.6, v=.4, sem=8), 1))

# ------------------------------------------------------------------ la pelea
@suena('rugido', 'rugido')
def _(): return PON(1.75, (0, leon(1.00, 1.0, 5), 1), (.13, leon(1.45, .55, 9, 82), .8))
@suena('grito', 'rugido')
def _(): return PON(1.15, (0, dice(.86, [(0, 150), (.10, 236), (.6, 224), (1, 150)], [(0, 'a'), (.8, 'a'), (1, 'o')], ((0, 0), (.04, 1), (.72, .9), (1, 0)), v=1.1, sem=4, ronco=.9, sopla=.8), 1), (.02, rugido(.80, .6, 118, 7), 1), (.04, tin(2100, 6, .3, 4, .7), .5))
@suena('furia', 'rugido')
def _(): return PON(2.1, (0, grune(.34, 1.0, 58, 6, 30), .9), (.30, ef.mix(bum(1.0, 66, 5), prende(1.5, 4)), 1), (.32, leon(1.05, 1.1, 8, 98), 1), (.42, zum(.7, 300, 2600, .8, .9, .3, 5), .8))
@suena('aliento', 'voz')
def _():
    n = N_(.50); u = np.linspace(0, 1, n); return PON(1.65, (0, paso_banda(ruido(n, 4), 700, 3600)*np.sin(math.pi*u**1.5)*.40, 1), (.52, dice(.66, [(0, 186), (.2, 204), (1, 118)], [(0, 'a'), (1, 'u')], ((0, 0), (.1, .9), (.55, .4), (1, 0)), aire=.8, v=.75, sem=6), 1), (.42, estrellitas(8, .7, 4, .07, base='D5'), .6))
@suena('pecho', 'golpe_')
def _(): return PON(.90, *[(t, ef.mix(ef.golpe_seco(170, 70, .11, .9, 2200)*.9, ef.metalico(620, .20, (1, 1.8, 2.7), 14)*.16, paso_banda(ruido(N_(.04), 5), 900, 4200)*env(N_(.04), .001, .03)*.4), 1) for t in (.02, .215)], (.03, dice(.13, [(0, 150), (1, 118)], [(0, 'u'), (1, 'u')], v=.6, sem=4, ronco=.7), 1), (.225, dice(.15, [(0, 158), (1, 118)], [(0, 'u'), (1, 'u')], v=.7, sem=5, ronco=.7), 1), (.48, pisoton(.9, 4), .9))
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.26, (0, dice(.20, [(0, 172), (.2, 214), (1, 140)], [(0, 'a'), (1, 'a')], sopla=1.0, v=.9, sem=4, ronco=.6), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.42, (0, dice(.34, [(0, 150), (.25, 236), (1, 132)], [(0, 'e'), (.3, 'a'), (1, 'a')], sopla=.9, v=1.0, sem=6, ronco=1.0), 1), (.01, rugido(.30, .35, 140, 5), 1))
@suena('levanta', 'esfuerzo')
def _(): return PON(.95, (0, dice(.36, [(0, 132), (.5, 158), (1, 110)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=.6), 1), (.52, tela(.26, 4, (500, 3600))*.9, 1), (.58, cascabel(.6, 4, 4), .7))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('mc_') else 'mc_' + n for n in sys.argv[1:]] or None)
