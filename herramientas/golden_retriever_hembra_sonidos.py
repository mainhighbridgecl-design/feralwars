"""La voz y los ruidos de la Golden Retriever hembra jugable: juego/audio/efectos/gh_*.ogg y su volumen en indice.json.

    python3 herramientas/golden_retriever_hembra_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (PROPIO) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Voz de cachorra crecida: más aguda y con menos
arena que la de él, se ríe con la boca tapada, tararea mientras trabaja y casi no ladra. Lo demás es su huerta: tierra que se escarba, la campanita del cayado, la regadera, pétalos,
greda que suena a macetero, sobres de semillas y un abejorro que siempre anda cerca. Van bajitos, porque los oye quien juega todo el rato.
De los sonidos de él, que se cargan en una copia privada, solo se usan los que sirven para cualquiera (agua, crujidos, hojas, melodías).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from golden_retriever_hembra_copias import copia
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, flauta, campana, pizz, aplauso
E = copia('golden_retriever_sonidos'); S, habla, N_, env, tin, tela, zum, resorte, suma, glup, hoja, bum, pisoton, traga = (getattr(E, n) for n in ('S', 'habla', 'N_', 'env', 'tin', 'tela', 'zum', 'resorte', 'suma', 'glup', 'hoja', 'bum', 'pisoton', 'traga'))
cruje, agua, plaf, melodia, flauta_, hojitas, orejas = E.cruje, E.agua, E.plaf, E.melodia, E.flauta_, E.hojitas, E.orejas

TAU = 2*math.pi; TALLA = .85; PON = lambda seg, *c: S.corto(seg, *c); J = {}
def suena(n, que): return lambda f: J.__setitem__('gh_' + n, (f, que))
# ------------------------------------------------------------------ su voz
def dice(seg, f, vs, amp=((0, 0), (.08, 1), (.70, .85), (1, 0)), v=1.0, sem=1, **k): return habla(seg, f, vs, amp, v=v*1.35, sem=sem, **{**dict(ronco=.07, aire=.20, talla=TALLA), **k})
def tararea(ns, v=1.0, sem=3):
    """Canta con la boca cerrada, un poquito desafinada. ns: (segundo, nota, cuánto dura)."""
    return suma(*[(t, habla(d, [(0, frec(nota(n))*.955), (.16, frec(nota(n))*1.008), (.8, frec(nota(n))), (1, frec(nota(n))*.97)], [(0, 'm'), (.3, 'u'), (.8, 'u'), (1, 'm')], ((0, 0), (.12, 1), (.75, .8), (1, 0)), ronco=.02, aire=.16, vib=.012, vib_hz=5.6, talla=TALLA, v=1.05, sem=sem + i), 1) for i, (t, n, d) in enumerate(ns)])*v
def ji(f, v=1.0, sem=1, seg=.115, abierta=0.0):
    """La risa tapada con la pata: puro aire por la nariz y una i chiquita. abierta: cuánto se le escapa."""
    x = dice(seg, [(0, f*.98), (.3, f*1.30), (1, f*.88)], [(0, 'i'), (.5, 'e' if abierta > .5 else 'i'), (1, 'i')], v=v*(.7 + .4*abierta), sem=sem, aire=.45); x = paso_bajo(x, 1700 + 3600*abierta); return ef.mix(x, paso_banda(ruido(N_(seg), sem), 1500, 4600)*env(N_(seg), .01, seg*.6)*.22*v)
def yip(f=330, v=1.0, sem=3, seg=.13): return dice(seg, [(0, f*1.05), (.22, f*1.75), (1, f*.86)], [(0, 'i'), (.3, 'a'), (1, 'i')], ((0, 0), (.05, 1), (.45, .8), (1, 0)), v=v, sem=sem, ronco=.20, sopla=.7)      # su ladrido: agudo, cortito, de «¡oye!»
def hup(f=290, v=1.0, sem=2, seg=.12): return dice(seg, [(0, f*1.18), (.3, f*1.34), (1, f*.80)], [(0, 'u'), (.4, 'a'), (1, 'u')], ((0, 0), (.07, 1), (1, 0)), v=v, sem=sem, aire=.35)
def uu(seg=.34, f=300, sube=1.55, v=1.0, sem=4): return dice(seg, [(0, f*.95), (.4, f), (1, f*sube)], [(0, 'm'), (.35, 'u'), (1, 'u')], ((0, 0), (.14, .9), (.8, .75), (1, 0)), v=v*.9, sem=sem, aire=.24)      # ¿mm?, ¿uuh?
def queja(seg=.5, f=620, v=1.0, sem=5, baja=.72): return habla(seg, [(0, f*.9), (.2, f*1.14), (.6, f), (1, f*baja)], [(0, 'm'), (.3, 'i'), (.8, 'i'), (1, 'm')], ((0, 0), (.15, .9), (.7, .7), (1, 0)), ronco=.02, aire=.22, vib=.028, vib_hz=6.4, talla=.78, v=v*1.9, sem=sem)
def suspiro(seg=.6, v=1.0, sem=4, f=270): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 500, 3000)*np.sin(math.pi*u**.6)*.34, dice(seg*.8, [(0, f*1.1), (1, f*.72)], [(0, 'a'), (1, 'u')], v=.32, sem=sem, aire=.7))*v
def silba(ns, v=1.0, sem=3):
    """Silba entre los dientes. ns: (segundo, hercios al partir, al terminar, cuánto dura)."""
    def una(a, b, d, s): n = N_(d); u = np.linspace(0, 1, n); f = a + (b - a)*(3*u*u - 2*u*u*u) + 14*np.sin(TAU*5.5*u*d); return (np.sin(TAU*np.cumsum(f)/SR)*.32 + paso_banda(ruido(n, s), a*.8, b*1.3)*.05)*np.minimum(1, u*d/.025)*np.minimum(1, (1 - u)*d/.05)
    return suma(*[(t, una(a, b, d, sem + i), 1) for i, (t, a, b, d) in enumerate(ns)])*v
# ------------------------------------------------------------------ su huerta
def zumba(seg=.8, v=1.0, f=176, sem=4, sube=0.0, cerca=(.2, 1, .2)):
    """El abejorro: gordo, grave y contento. cerca: qué tan cerca de la oreja al partir, al medio y al final."""
    n = N_(seg); t = np.arange(n)/SR; u = np.linspace(0, 1, n); fr = f*(1 + sube*u + .045*np.sin(TAU*3.1*t + sem) + .02*np.sin(TAU*11*t)); fi = np.cumsum(fr)/SR; x = (2*(fi % 1) - 1)*.5 + np.sin(TAU*fi*2)*.4 + np.sin(TAU*fi*3.01)*.2; return paso_banda(x, 140, 1900)*(.78 + .22*np.sin(TAU*24*t))*np.interp(u, (0, .5, 1), cerca)*np.minimum(1, t/.05)*np.minimum(1, (seg - t)/.06)*.30*v
def tierra(v=1.0, sem=3, seg=.16): n = N_(seg); r = np.random.default_rng(sem); return ef.mix(paso_banda(ruido(n, sem), 260, 2300)*env(n, .012, seg*.7)*.62, suma(*[(r.uniform(.02, seg), ef.golpe_seco(r.uniform(240, 620), 140, .02, .9, 2600), r.uniform(.12, .34)) for _ in range(6)]))*v
def palmada(v=1.0, sem=3): return ef.mix(ef.golpe_seco(170, 84, .06, 1.0, 1700)*.62, tierra(.45, sem, .09))*v                         # la patita sobre la tierra
def din(f=1318.5, v=1.0, sem=2): return ef.mix(campana(f, .9)*.30, ef.metalico(f*1.003, .75, (1, 2.4, 4.1), 5)*.10, ef.golpe_seco(f*.9, f*.5, .012, .6, 7000)*.10)*v      # la campanita de copihue del cayado
def greda(v=1.0, f=520, sem=3): return ef.mix(ef.golpe_seco(f, f*.82, .10, .35, 4200)*.62, ef.metalico(f*1.9, .20, (1, 1.52, 2.31), 17)*.20, ef.golpe_seco(f*3.1, f*2.4, .03, .4, 6200)*.18)*v      # un macetero que topa con otro
def petalos(k=6, v=1.0, sem=3, seg=.5): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), tela(.05, sem + i, (1800, 6800)), r.uniform(.25, .6)) for i in range(k)])*v
def papel(v=1.0, sem=3, seg=.24): r = np.random.default_rng(sem); return ef.mix(tela(seg, sem, (1200, 7600))*.75, suma(*[(r.uniform(0, seg), ef.golpe_seco(r.uniform(2200, 4200), 1500, .008, 1.2, 8000), r.uniform(.10, .28)) for _ in range(9)]))*v
def semillitas(k=9, v=1.0, sem=3, seg=.35): r = np.random.default_rng(sem); return suma(*[(seg*(i/k)**1.3, ef.golpe_seco(r.uniform(1500, 3200), 1100, .012, .9, 7000), r.uniform(.14, .36)) for i in range(k)])*v
def lluvia_(seg, v=1.0, sem=4): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 1500, 7800)*np.sin(math.pi*u**.6)*.34, ef.burbujas(seg, int(30*seg) + 4, 900, 2900, sem)*.34)*v      # la regadera: finita
def brota(v=1.0, notas=('G5', 'B5', 'D6', 'G6')): return ef.mix(resorte(.35), suma(*[(.04 + .055*i, pizz(frec(nota(n)), .30)*.50, 1) for i, n in enumerate(notas)], (.10, petalos(5, .7, 4, .25), 1)))*v      # sale una flor
def plop(v=1.0): return ef.mix(glup(.9, 3, 1), pizz(frec(nota('E6')), .25)*.4)*v

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')                                                                                                 # 0.20: la reverencia, y la manito
def _(): return PON(1.5, (0, petalos(4, .7, 3, .3), 1), (.04, tararea([(0, 'E5', .16), (.17, 'G5', .16), (.34, 'C6', .30)], .8), 1), (.68, yip(320, .8, 4), 1), (.88, yip(350, .75, 6), 1), (1.08, uu(.26, 330, 1.3, .6, 5), 1))
@suena('risa', 'voz')                                                                                                 # 0.22: se le sale por los lados
def _(): return PON(1.95, (0, paso_banda(ruido(N_(.12), 4), 1200, 4200)*env(N_(.12), .02, .08)*.5, 1), *[(.08 + .145*i, ji(410*(1.0, 1.08, 1.02, 1.12, 1.18, 1.10, 1.02, .96, .92)[i], (.7, .8, .8, .95, 1, .95, .8, .65, .5)[i], 3 + i, .12, (0, 0, .2, .6, 1, 1, .6, .2, 0)[i]), 1) for i in range(9)], *[(.58 + .20*i, palmada(.5, 5 + i), 1) for i in range(4)], (1.50, suspiro(.36, .6, 6, 330), 1))
@suena('enojo', 'voz')                                                                                                # 0.34: pisotón, ¡hum!, y al rato espía
def _(): return PON(2.1, (0, ef.mix(pisoton(.55, 4), palmada(.7, 5)), 1), (.08, dice(.30, [(0, 300), (.3, 392), (1, 250)], [(0, 'u'), (.4, 'm'), (1, 'm')], v=1.0, sem=5, ronco=.16), 1), (.62, dice(.42, [(0, 262), (.5, 240), (1, 214)], [(0, 'm'), (1, 'm')], v=.55, sem=7, ronco=.30), 1), (1.54, uu(.28, 292, 1.5, .55, 6), 1))
@suena('triste', 'voz')                                                                                               # 0.45: y a los 1,79 sale un brote
def _(): return PON(2.5, (0, queja(.70, 560, .9, 5, .62), 1), (.82, traga(.08, .4, 3), 1), (.94, queja(.34, 520, .5, 8, .74), 1), (1.30, tin(2093, 7, .30, 3, .5), 1), (1.36, brota(.75, ('E5', 'G5', 'B5')), 1), (1.72, uu(.30, 330, 1.42, .7, 6), 1))
@suena('susto', 'voz')                                                                                                # 0.10: ¡ay! El abejorro también
def _(): return PON(1.35, (0, dice(.20, [(0, 520), (.25, 790), (1, 560)], [(0, 'a'), (.6, 'i'), (1, 'i')], ((0, 0), (.04, 1), (1, 0)), v=1.1, sem=4, sopla=.8), 1), (.05, zumba(.55, .9, 250, 5, -.45, (1, .8, .1)), 1), (.66, ef.golpe_seco(500, 260, .03, .8, 3000)*.25, 1), (.78, suspiro(.46, .8, 6, 330), 1))
@suena('carino', 'habito')                                                                                            # 0.36: saca la flor, la huele y la regala
def _(): return PON(2.5, (0, petalos(3, .8, 4, .12), 1), (.22, tin(2637, 8, .28, 3, .5), 1), (.52, paso_banda(ruido(N_(.26), 4), 1600, 5200)*np.sin(math.pi*np.linspace(0, 1, N_(.26)))*.34, 1), (.92, tararea([(0, 'G4', .22), (.24, 'B4', .22), (.48, 'E5', .44)], .75, 5), 1), (1.36, melodia(('B5', 'E6'), .11, .45), 1), (1.86, ji(420, .55, 6), 1), (2.0, ji(400, .45, 7), 1))
@suena('orgullo', 'habito')                                                                                           # 0.98: la oreja al hombro. Clin
def _(): return PON(1.7, (0, zum(.16, 500, 1500, .5, .7, .6, 3), 1), (.05, orejas(.12, 9, .5, 3), 1), (.18, din(2093, .8), 1), (.19, tin(4186, 7, .45, 3, .8), 1), (.40, dice(.34, [(0, 300), (.4, 352), (1, 286)], [(0, 'm'), (.4, 'a'), (1, 'm')], v=.7, sem=5), 1), (.62, zumba(.7, .4, 190, 6), 1))
@suena('victoria', 'voz')                                                                                             # 0.42: el puñado de pétalos, la vuelta, y para arriba
def _(): return PON(1.75, (0, zum(.44, 400, 1400, .6, .7, .7, 4), 1), (.10, tararea([(0, 'G4', .12), (.12, 'C5', .12), (.24, 'E5', .12), (.36, 'G5', .34)], 1.0, 5), 1), (.62, yip(360, 1.0, 5, .16), 1), (.48, melodia(('C5', 'E5', 'G5', 'C6', 'E6'), .075, .8, pizz), 1), (.66, petalos(14, 1.0, 6, .9), 1), (1.10, ji(430, .6, 6, .11, .6), 1), (1.24, ji(415, .5, 7, .11, .4), 1))
@suena('baile', 'habito')                                                                                             # 0.0: cueca, seis por ocho en 1,92: arpa, zapateo y palmas
def _():
    c = .16; bajo_ = [(0, 'C4'), (3, 'G3'), (6, 'F3'), (9, 'G3')]; me = [(0, 'E5'), (1, 'G5'), (2, 'C6'), (3, 'B5'), (4, 'G5'), (5, 'D5'), (6, 'A5'), (7, 'F5'), (8, 'C6'), (9, 'B5'), (10, 'G5'), (11, 'D5')]
    return PON(1.92, *[(i*c, pizz(frec(nota(n)), .55)*.60, 1) for i, n in bajo_], *[(i*c, pizz(frec(nota(n)), .30)*.34, 1) for i, n in me], *[(i*c, ef.mix(palmada(.8, 3 + i), ef.golpe_seco(420, 210, .03, .6, 3000)*.3), .9 if i % 3 == 0 else .55) for i in (0, 2, 3, 5, 6, 8, 9, 11)], *[(i*c, aplauso(.32)*.5, 1) for i in (4, 10)], (1.30, yip(380, .42, 5, .12), 1))

# ------------------------------------------------------------------ cuando nadie la mira
@suena('cava', 'habito')                                                                                              # 0.85 a 1.95: excava; 2.16 cae el hueso; 2.72 a 3.42 las palmaditas
def _(): return PON(2.75, *[(.139*i, tierra(1.0 if i % 2 else .85, 3 + i, .13), 1) for i in range(8)], (1.27, ef.mix(ef.golpe_seco(720, 480, .05, .3, 4200)*.45, tierra(.3, 9)), 1), *[(1.98 + .232*i, palmada(.9, 4 + i), 1) for i in range(3)], (.10, tararea([(0, 'C5', .20), (.24, 'D5', .20), (.48, 'E5', .20), (.72, 'G5', .30)], .35, 5), 1))
@suena('sacude', 'habito')                                                                                            # listo: se sacude las manos
def _(): return PON(.75, *[(.155*i, ef.mix(tela(.06, 3 + i, (900, 5200))*.9, ef.golpe_seco(420, 230, .02, .8, 3600)*.22), 1) for i in range(4)], (.10, uu(.22, 380, 1.12, .5, 4), 1))
@suena('duda', 'voz')                                                                                                 # ¿y dónde era?
def _(): return PON(1.35, (0, uu(.36, 300, 1.42, .9, 4), 1), (.62, uu(.44, 270, 1.62, .8, 6), 1))
@suena('aja', 'voz')                                                                                                  # ¡ahí!
def _(): return PON(.85, (0, brota(.9), 1), (.20, yip(350, .9, 5), 1), (.42, ji(430, .6, 6, .11, .4), 1), (.56, ji(410, .5, 7, .11, .2), 1))
@suena('riega', 'habito')                                                                                             # 0.62 a 2.00
def _(): return PON(1.55, (0, lluvia_(1.42, 1.0, 5), 1), (.20, tararea([(0, 'E5', .22), (.26, 'D5', .16), (.44, 'E5', .16), (.62, 'G5', .36)], .55, 4), 1))
@suena('crece', 'habito')                                                                                             # 2.10 crece, crece… 3.05 ¡plop! y le aplaude
def _(): return PON(2.05, (0, cruje(.80, .35, 5, (600, 1500)), 1), (.10, flauta_([(0, 'G4', .20), (.20, 'A4', .20), (.40, 'B4', .20), (.60, 'D5', .30)], .45), 1), (.95, plop(1.0), 1), (.99, melodia(('G5', 'D6'), .08, .6), 1), *[(1.10 + .17*i, aplauso(.45)*.45, 1) for i in range(5)], (1.20, yip(370, .55, 5), 1))
@suena('zumba', 'habito')                                                                                             # 0.30: el abejorro la ronda, y se le para en la nariz
def _(): return PON(1.75, (0, zumba(1.10, 1.1, 176, 4, .05, (.15, .7, 1)), 1), (1.10, zumba(.16, .6, 210, 6, -.5, (1, .6, 0)), 1), (1.30, tin(3520, 10, .22, 3, .4), 1), (1.36, uu(.24, 420, 1.2, .35, 5), 1))
@suena('achis', 'voz')                                                                                                # 2.06: aah… aaah… (a los 0,62) ¡chís! y el abejorro sale volando
def _(): return PON(1.95, (0, dice(.22, [(0, 330), (1, 430)], [(0, 'a'), (1, 'a')], v=.5, sem=4, aire=.7), 1), (.30, dice(.28, [(0, 360), (1, 520)], [(0, 'a'), (1, 'a')], v=.7, sem=5, aire=.7), 1), (.62, ef.mix(dice(.15, [(0, 620), (.3, 760), (1, 320)], [(0, 'i'), (1, 'i')], v=1.0, sem=6, sopla=1.3), paso_banda(ruido(N_(.22), 5), 2600, 8600)*env(N_(.22), .004, .17)*.7), 1), (.68, zumba(1.0, .9, 260, 7, -.25, (1, .5, .05)), 1), (1.50, queja(.30, 640, .5, 6, .9), 1))
@suena('deshoja', 'habito')                                                                                           # 0.72: me quiere, no me quiere…
def _(): return PON(2.95, *[(.10 + .46*i, ef.mix(ef.golpe_seco(1900, 1200, .012, .9, 7000)*.30, petalos(1, .8, 3 + i, .02)), 1) for i in range(6)], *[(.16 + .46*i, dice(.20, [(0, 330 if i % 2 == 0 else 292), (1, 372 if i % 2 == 0 else 250)], [(0, 'm'), (.4, 'i' if i % 2 == 0 else 'o'), (1, 'm')], v=.5, sem=4 + i), 1) for i in range(6)])
@suena('quiere', 'voz')                                                                                               # ¡me quiere!
def _(): return PON(1.35, (0, yip(400, 1.0, 5, .16), 1), (.20, dice(.36, [(0, 420), (.4, 560), (1, 470)], [(0, 'i'), (.5, 'i'), (1, 'a')], v=.8, sem=6), 1), (.10, melodia(('E5', 'G5', 'C6', 'E6'), .07, .7, pizz), 1), (.62, ji(440, .6, 6, .11, .6), 1), (.76, ji(425, .5, 7, .11, .4), 1), (.30, petalos(8, .8, 6, .6), 1))
@suena('bostezo', 'voz')                                                                                              # 0.76: con el sol; y a los 1,60 la cadera, crac
def _(): return PON(2.25, (0, dice(.84, [(0, 260), (.35, 372), (.7, 350), (1, 300)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.75, sem=5, aire=.55), 1), (.76, queja(.30, 900, .55, 5, .74), 1), (1.60, ef.mix(ef.golpe_seco(1300, 700, .02, 1.2, 5200)*.45, cruje(.09, .6, 5, (700, 1300))), 1), (1.70, suspiro(.42, .8, 6, 350), 1))
@suena('charco', 'golpe_')                                                                                            # 2.09: ¡PLAF! con los dos pies, y otra vez a los 0,42
def _(): return PON(1.65, (0, ef.mix(plaf(1.2, 4), agua(.40, .5, 5)), 1), (.10, yip(390, .7, 5), 1), (.42, ef.mix(plaf(1.0, 7), agua(.45, .5, 8)), 1), *[(.80 + .13*i, ji(430 - 8*i, .7 - .08*i, 4 + i, .11, .8 - .2*i), 1) for i in range(5)])
@suena('sienta', 'golpe_')                                                                                            # 0.74: se alisa la enagua y se deja caer
def _(): return PON(.80, (0, ef.mix(pisoton(.35, 3), tela(.30, 4, (700, 4200))*1.1), 1), (.20, petalos(4, .7, 5, .3), 1), (.24, suspiro(.40, .6, 5, 330), 1))
@suena('sueno', 'habito')                                                                                             # dormida: respira chiquito, y a los 2,0 tararea dormida
def _():
    a, b = N_(1.0), N_(.85); u, w = np.linspace(0, 1, a), np.linspace(0, 1, b); x = paso_banda(ruido(a, 4), 700, 2600)*np.sin(math.pi*u**.8)*.24; y = paso_banda(ruido(b, 7), 600, 2200)*np.sin(math.pi*w**.6)*.18
    return PON(3.3, (0, x, 1), (1.05, y, 1), (2.00, tararea([(0, 'E5', .22), (.26, 'G5', .30)], .22, 5), 1), (2.62, zumba(.62, .22, 150, 6), 1))
@suena('despierta', 'voz')                                                                                            # 0.16: ¿quién puso esta flor?
def _(): return PON(1.35, (0, yip(330, .7, 4), 1), (.24, uu(.34, 310, 1.5, .9, 5), 1), (.74, petalos(2, .9, 5, .06), 1), (.86, ji(420, .55, 6), 1))
@suena('mapa', 'habito')                                                                                              # el papel del mapa, que se abre o se da vuelta
def _(): return PON(.50, (0, papel(1.0, 4, .30), 1), (.24, papel(.5, 7, .14), 1))
@suena('gira', 'habito')                                                                                              # el girasol se da vuelta solo
def _(): return PON(.70, (0, cruje(.48, .6, 5, (420, 980)), 1), (.06, flauta_([(0, 'D5', .18), (.18, 'F#5', .34)], .32), 1))
@suena('reta', 'voz')                                                                                                 # y ella lo reta con el dedo
def _(): return PON(.62, *[(.13*i, dice(.10, [(0, 330 + 16*(i % 2)), (1, 270)], [(0, 'e'), (1, 'e')], v=.8, sem=4 + i, ronco=.15), 1) for i in range(4)])
@suena('sol', 'habito')                                                                                               # bueno, ya. Tomemos sol
def _(): return PON(1.35, (0, suspiro(.62, 1.0, 5, 330), 1), (.52, tararea([(0, 'G4', .26), (.28, 'E5', .44)], .55, 4), 1))

# ------------------------------------------------------------------ pelea
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.22, (0, hup(300, 1.0, 4), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.32, (0, dice(.24, [(0, 300), (.25, 470), (1, 290)], [(0, 'i'), (.3, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.5, .8), (1, 0)), v=1.1, sem=5, ronco=.20, sopla=.6), 1))
@suena('duele', 'esfuerzo')
def _(): return PON(.44, (0, dice(.17, [(0, 560), (.2, 720), (1, 460)], [(0, 'a'), (1, 'i')], ((0, 0), (.05, 1), (1, 0)), v=1.0, sem=4), 1), (.18, queja(.22, 640, .55, 6, .74), 1))
@suena('mareo', 'voz')                                                                                                # ve florcitas; al abejorro también le dan vueltas
def _(): return PON(1.15, (0, dice(.72, [(0, 300), (.25, 372), (.5, 286), (.75, 352), (1, 250)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=.6, sem=5), 1), (.10, zumba(1.0, .45, 170, 6, .0, (.2, 1, .2)), 1))
@suena('cae', 'golpe_')                                                                                               # 0.58 se sienta; 0.70 se va de lado
def _(): return PON(1.25, (0, ef.mix(palmada(.7, 4), tela(.16, 4)), 1), (.12, ef.mix(pisoton(.7, 6), tela(.30, 6, (500, 3600))*1.1), 1), (.16, petalos(8, 1.0, 5, .5), 1), (.22, din(988, .45), 1), (.34, queja(.46, 560, .7, 6, .60), 1))
@suena('levanta', 'esfuerzo')                                                                                         # 0.24: ya va, ya va
def _(): return PON(1.35, (0, dice(.26, [(0, 262), (.5, 318), (1, 240)], [(0, 'u'), (1, 'm')], v=.8, sem=5, ronco=.2), 1), (.46, tela(.12, 5, (900, 5200)), 1), (.60, tela(.10, 6, (900, 5200)), 1), (.96, din(1318, .55), 1), (.92, hup(300, .5, 6), 1))

# ------------------------------------------------------------------ chamana: tierra, agua, campanita y flores
@suena('canta', 'habito')                                                                                             # mientras carga, tararea: da la vuelta en 1,20
def _(): return PON(1.20, (0, tararea([(0, 'G4', .26), (.30, 'C5', .26), (.60, 'E5', .24), (.88, 'D5', .24)], .8, 4), 1), (.60, din(2093, .22), 1))
@suena('campanazo', 'golpe_')
def _(): return PON(.60, (0, ef.mix(din(1318, .9), palmada(.8, 4)), 1))
@suena('totem', 'rugido')                                                                                             # 0.18: lo hunde como un bulbo; tap, tap; y brota
def _(): return PON(1.80, (0, ef.mix(tierra(1.2, 4, .22), bum(.40, 74, 3)[:N_(.6)]*.6), 1), (.03, din(1174, .7), 1), (.27, palmada(.9, 5), 1), (.47, palmada(.8, 6), 1), (.10, cruje(.55, .55, 5, (260, 900)), 1), (.44, brota(1.1, ('D5', 'G5', 'B5', 'D6')), 1), (.62, din(1568, .8), 1), (.70, hojitas(5, .6, 6, .6), 1))
@suena('sopla', 'habito')                                                                                             # 0.17: infla los cachetes y sopla los pétalos
def _(): return PON(1.35, (0, paso_banda(ruido(N_(.46), 4), 500, 3000)*np.sin(math.pi*np.linspace(0, 1, N_(.46))**.55)*.44, 1), (.06, petalos(12, 1.0, 5, .5), 1), (.10, zumba(.60, .6, 190, 5, .15), 1), (.40, melodia(('G5', 'B5', 'D6', 'G6'), .08, .7, pizz), 1), (.66, tin(3136, 6, .35, 3, .7), 1))
@suena('siembra', 'habito')                                                                                           # 0.10: la mano en la bolsita, y el arco
def _(): return PON(1.10, (0, papel(.4, 4, .12), 1), (.10, zum(.20, 500, 1500, .6, .7, .5, 4), 1), (.16, semillitas(12, 1.0, 5, .40), 1), (.30, tierra(.8, 6, .16), 1), (.46, brota(.9, ('E5', 'A5', 'C#6')), 1))
@suena('campanadas', 'golpe_')                                                                                        # 0.18: tan, tan, tan
def _(): return PON(1.75, *[(.30*i, din((1174.7, 1174.7, 1568)[i], 1.0), 1) for i in range(3)], *[(.04 + .30*i, petalos(5, .8, 4 + i, .3), 1) for i in range(3)], (.64, brota(.8, ('D5', 'F#5', 'A5', 'D6')), 1))
@suena('espiritu', 'rugido')                                                                                          # 0.22: pide permiso. A los 0,55 la tierra contesta: una cachorra enorme
def _():
    x = dice(.40, [(0, 230), (.2, 390), (.5, 320), (1, 190)], [(0, 'u'), (.2, 'a'), (.7, 'a'), (1, 'u')], ((0, 0), (.05, 1), (.5, .85), (1, 0)), v=1.2, sem=7, ronco=.35, talla=1.25); eco = paso_banda(x, 260, 2200); return PON(2.75, (0, tararea([(0, 'D4', .40), (.42, 'A4', .50)], .8, 5), 1), (.34, bum(1.0, 46, 5)[:N_(1.1)]*.8, 1), (.40, tierra(1.2, 6, .5), 1), (.55, x, 1), (.86, x*.8, 1), (1.02, eco*.45, 1), (1.26, eco*.24, 1), (.62, petalos(18, 1.0, 7, 1.2), 1), (1.10, flauta_([(0, 'D5', .4), (.34, 'A5', .8)], .45), 1))
@suena('salmon', 'golpe_')                                                                                            # 0.14: el tirón, y salta el salmón
def _(): return PON(1.05, (0, plaf(1.0, 4), 1), (.02, zum(.16, 420, 1500, .7, .6, .6, 4), 1), (.12, agua(.55, .75, 5), 1), *[(.14 + .06*i, ef.mix(tela(.04, 5 + i, (700, 4200)), ef.golpe_seco(260, 160, .02, .8, 2200)*.4), .7) for i in range(5)], (.10, yip(350, .7, 5), 1))
@suena('lluvia', 'habito')                                                                                            # 0.14 a 1.05: la regadera
def _(): return PON(1.70, (0, glup(.6, 4, 2), 1), (.06, lluvia_(1.25, 1.1, 6), 1), (.20, tararea([(0, 'C5', .22), (.26, 'E5', .22), (.52, 'G5', .40)], .5, 5), 1), (.30, zumba(.95, .35, 165, 7), 1))
@suena('ola', 'golpe_')                                                                                               # 0.085: barre y empuja con las caderas
def _(): return PON(1.35, (0, tela(.14, 4, (500, 3600)), 1), (.05, agua(1.0, 1.2, 5, (220, 3900), .24), 1), (.09, hup(280, .9, 5), 1), (.14, bum(.45, 76, 5)[:N_(.5)]*.4, 1), (.50, paso_banda(ruido(N_(.75), 8), 2000, 7600)*env(N_(.75), .05, .6)*.28, 1))
@suena('manguera', 'golpe_')                                                                                          # 0.18 a 0.84: se le escapa para todos lados y se ríe
def _(): return PON(1.25, (0, agua(.80, 1.3, 6, (420, 5800), .22), 1), (0, plaf(.7, 6), 1), *[(.16 + .13*i, ji(440 + 10*i, .8, 4 + i, .11, 1.0), 1) for i in range(5)], (.80, agua(.30, .4, 8, (1000, 5600)), 1))
@suena('tormenta', 'rugido')                                                                                          # 0.12: gira y gira; a los 0,68 la suelta
def _(): return PON(2.05, (0, zum(.68, 160, 900, .9, .8, .9, 5), 1), (.05, agua(.70, .8, 5, (220, 3200), .85), 1), *[(.10 + .19*i, din(880*(1 + .12*i), .35), 1) for i in range(3)], (.50, dice(.30, [(0, 300), (1, 520)], [(0, 'i'), (1, 'a')], v=.8, sem=5), 1), (.68, ef.mix(plaf(1.3, 5), bum(.9, 60, 6)*.8), 1), (.72, agua(.95, 1.0, 8, (300, 5000), .12), 1), (.74, petalos(16, 1.0, 9, .9), 1))
@suena('raices', 'golpe_')                                                                                            # 0.12: engancha y tira; a los 0,38, ¡salió!
def _(): return PON(1.35, (0, tierra(.9, 4, .18), 1), (.06, cruje(.34, .8, 6, (160, 620)), 1), (.10, dice(.28, [(0, 270), (1, 340)], [(0, 'm'), (1, 'i')], v=.7, sem=5, ronco=.25), 1), (.38, ef.mix(bum(.5, 72, 4)[:N_(.6)]*.6, tierra(1.3, 9, .34), resorte(.5)), 1), (.40, hup(330, .8, 7), 1), (.46, cruje(.46, .7, 9, (240, 900)), 1))
@suena('roble', 'golpe_')                                                                                             # 0.20: hace el árbol, y le salen ramas
def _(): return PON(1.35, (0, cruje(.62, .85, 5, (200, 860)), 1), (.02, ef.mix(ef.golpe_seco(300, 140, .09, .7, 3000)*.7, palmada(.8, 4)), 1), (.10, hojitas(8, 1.0, 6, .6), 1), (.40, tararea([(0, 'G4', .54)], .5, 5), 1))
@suena('espinas', 'golpe_')                                                                                           # 0.08: se abraza, y a los 0,10 se abre
def _(): return PON(1.0, (0, tela(.09, 4), 1), (.10, ef.mix(zum(.10, 700, 2300, .7, .7, .3, 4), greda(.5, 700)), 1), *[(.11 + .040*i, ef.golpe_seco(1700 + 150*i, 1000, .018, .9, 6800)*.32, 1) for i in range(8)], (.12, yip(370, .8, 5), 1))
@suena('mazo', 'rugido')                                                                                              # 0.34: revolea y salta; a los 0,26 cae el hueso
def _(): return PON(1.65, (0, zum(.22, 260, 900, .8, .7, .8, 5), 1), (.02, dice(.20, [(0, 300), (1, 480)], [(0, 'i'), (1, 'a')], v=.9, sem=6), 1), (.26, ef.mix(bum(1.1, 50, 4), tierra(1.4, 6, .4), pisoton(1.0, 5), ef.golpe_seco(560, 300, .07, .4, 3600)*.5), 1), (.36, brota(.9, ('C5', 'E5', 'G5', 'C6')), 1), (.40, petalos(10, 1.0, 8, .8), 1))
@suena('jardin', 'rugido')                                                                                            # 0.18: siembra a un lado, al otro (0,28) y la palmada (0,60)
def _(): return PON(2.2, (0, semillitas(9, .9, 4, .26), 1), (.28, semillitas(9, .9, 6, .26), 1), (.60, ef.mix(aplauso(.7)*.9, bum(.6, 62, 5)[:N_(.8)]*.6), 1), *[(.64 + .085*i, ef.mix(resorte(.28), pizz(frec(nota(n)), .35)*.55, tierra(.5, 5 + i)), 1) for i, n in enumerate(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'))], (1.16, yip(360, .9, 6), 1), (.80, petalos(14, .9, 9, 1.0), 1))

# ------------------------------------------------------------------ guardiana: greda, girasol y tutor
@suena('greda', 'golpe_')
def _(): return PON(.45, (0, ef.mix(greda(1.0, 430, 3), palmada(.5, 4)), 1))
@suena('siega', 'golpe_')                                                                                             # 0.12: la vuelta entera a ras del pasto
def _(): return PON(.80, (0, zum(.34, 420, 1700, 1.0, .8, .5, 5), 1), (.06, paso_banda(ruido(N_(.40), 6), 1600, 7200)*np.sin(math.pi*np.linspace(0, 1, N_(.40)))*.40, 1), (.08, hojitas(9, .9, 6, .4), 1), (.02, hup(280, .7, 5), 1))
@suena('chifla', 'habito')                                                                                            # 0.64: silba, y el abejorro se la trae
def _(): return PON(1.25, (0, silba([(0, 1300, 2300, .16), (.17, 2300, 1700, .16)], .9), 1), (.14, zumba(.52, 1.0, 150, 5, .25, (.1, .8, 1)), 1), (.60, ef.mix(ef.golpe_seco(420, 230, .05, .6, 3200)*.6, greda(.3, 520)), 1), (.68, uu(.20, 380, 1.1, .4, 5), 1))
@suena('pom', 'golpe_')                                                                                               # 0.20: el caderazo
def _(): return PON(.80, (0, ef.mix(ef.golpe_seco(180, 74, .16, 1.0, 1800)*.95, greda(.6, 330), petalos(6, 1.0, 5, .1)), 1), (.02, semillitas(8, .7, 6, .25), 1), (.26, ji(420, .6, 6, .11, .5), 1), (.40, ji(405, .5, 7, .11, .3), 1))
@suena('planta', 'golpe_')                                                                                            # 0.19: el tallo en la tierra
def _(): return PON(.80, (0, ef.mix(tierra(1.3, 5, .24), greda(.5, 300), pisoton(.6, 5)), 1), (.10, cruje(.26, .5, 6, (300, 800)), 1), (.20, hojitas(3, .6, 5, .3), 1))
@suena('asoma', 'voz')                                                                                                # Muro, 1.02: ¿ya se fueron?
def _(): return PON(.70, (0, uu(.28, 340, 1.5, .7, 5), 1), (.38, ji(430, .55, 6), 1), (.52, ji(415, .45, 7), 1))
@suena('sombrilla', 'golpe_')                                                                                         # Cubrir, 0.08: resbala, y a los 0,22 la abre
def _(): return PON(.95, (0, tela(.22, 4, (400, 2600))*1.2, 1), (.22, ef.mix(zum(.09, 300, 1100, .9, .8, .4, 5), greda(.5, 470), petalos(5, 1.0, 5, .1)), 1), (.30, tararea([(0, 'E5', .14), (.15, 'C5', .26)], .7, 5), 1))
@suena('taran', 'voz')                                                                                                # Fortín, 0.40 y 0.60 aprieta la tierra; 0.82 ¡ta-rán!
def _(): return PON(1.45, (0, palmada(1.0, 4), 1), (.20, palmada(1.0, 5), 1), (.42, tararea([(0, 'G4', .12), (.13, 'C5', .44)], 1.1, 6), 1), (.42, melodia(('G4', 'C5', 'E5', 'G5'), .10, .7, pizz), 1), (.60, hojitas(6, .7, 6, .5), 1))
@suena('ronda', 'habito')                                                                                             # Bandera, 0.30: da la vuelta entera colgada del palo
def _(): return PON(1.45, (0, zum(.90, 300, 760, .5, .8, .5, 5), 1), (.05, tararea([(0, 'C5', .16), (.18, 'E5', .16), (.36, 'G5', .16), (.54, 'E5', .16), (.72, 'C6', .36)], .9, 5), 1), (.05, melodia(('C4', 'G4', 'E4', 'G4', 'C5'), .18, .6, pizz), 1), (.96, yip(370, .8, 6), 1), (.30, petalos(9, .8, 6, .9), 1))
@suena('chiflido', 'golpe_')                                                                                          # 0.145: con dos dedos, de los que paran micros
def _(): return PON(.95, (0, silba([(0, 1500, 3100, .13), (.135, 3100, 2900, .10), (.24, 2700, 3400, .14)], 1.6, 5), 1), (.28, zumba(.55, 1.0, 230, 6, .35, (1, .8, .1)), 1))
@suena('rueda', 'golpe_')                                                                                             # 0.06: la flor a rodar, y ella detrás
def _(): return PON(.95, *[(.085*i, ef.mix(greda(.34, 300 + 14*i, 4 + i), tierra(.35, 5 + i, .07)), 1) for i in range(7)], (.02, yip(350, .9, 5), 1), (.34, ji(440, .7, 6, .11, .8), 1), (.60, ef.mix(greda(.8, 400), palmada(.7, 6)), 1))
@suena('cadena', 'golpe_')                                                                                            # 0.11: la saca y la tira; a los 0,39 se sacude las manos. Listo
def _(): return PON(.95, (0, petalos(4, 1.0, 4, .10), 1), (.05, zum(.24, 600, 2100, .8, .7, .4, 4), 1), (.22, ef.mix(resorte(.4), petalos(5, 1.0, 6, .1)), 1), *[(.42 + .14*i, tela(.06, 5 + i, (900, 5200))*.9, 1) for i in range(3)], (.62, uu(.20, 390, 1.1, .5, 6), 1))
@suena('raya', 'golpe_')                                                                                              # Redada, 0.08: dibuja el círculo; a los 0,71 lo firma
def _(): return PON(1.15, (0, paso_banda(ruido(N_(.56), 5), 340, 2600)*np.sin(math.pi*np.linspace(0, 1, N_(.56))**.8)*.50, 1), (.62, hup(330, .8, 6), 1), (.71, ef.mix(greda(1.0, 300), pisoton(.9, 5), tierra(1.0, 7, .26)), 1), (.80, brota(.6), 1))
@suena('sentado', 'voz')                                                                                              # 0.185: ¡senta-do! y la patita que golpea
def _(): return PON(1.05, (0, dice(.13, [(0, 350), (.4, 410), (1, 330)], [(0, 'e'), (1, 'a')], v=1.2, sem=6, ronco=.25), 1), (.15, dice(.19, [(0, 420), (.3, 440), (1, 260)], [(0, 'a'), (.5, 'o'), (1, 'o')], v=1.3, sem=7, ronco=.25), 1), *[(.32 + .14*i, palmada(.8, 4 + i), 1) for i in range(4)])

# ------------------------------------------------------------------ rastreadora: sobres de semillas y regadera
@suena('recarga', 'golpe_')                                                                                           # rasga un sobre, lo echa, y un trago de agua
def _(): return PON(.55, (0, papel(.9, 4, .10), 1), (.12, semillitas(8, .9, 5, .16), 1), (.28, glup(.8, 5, 2), 1), (.38, ef.golpe_seco(620, 330, .03, 1.0, 4600)*.45, 1))
@suena('gira_rociador', 'golpe_')
def _(): return PON(.45, *[(.055*i, ef.mix(zum(.05, 800 + 120*i, 1300 + 150*i, .4, .6, .5, 3 + i), glup(.18, 4 + i, 1)), 1) for i in range(5)], (.31, ef.golpe_seco(800, 420, .03, 1.0, 4800)*.45, 1))
@suena('porrazo', 'golpe_')                                                                                           # Los dos caños, 0.36: sentada en el suelo. Se ríe sola
def _(): return PON(1.05, (0, ef.mix(pisoton(.9, 5), tela(.20, 5, (400, 2800))*1.1), 1), (.04, hup(330, .8, 5), 1), *[(.30 + .13*i, ji(430 - 6*i, .85, 4 + i, .11, 1.0 - .2*i), 1) for i in range(5)])
@suena('pica', 'voz')                                                                                                 # Aliento, 0.34: ¡uy!, eran ajíes
def _(): return PON(.85, (0, dice(.20, [(0, 420), (.5, 620), (1, 700)], [(0, 'u'), (1, 'i')], v=1.0, sem=4), 1), *[(.28 + .11*i, paso_banda(ruido(N_(.08), 5 + i), 1400, 5200)*env(N_(.08), .012, .05)*.5, 1) for i in range(4)])
@suena('ahi', 'voz')                                                                                                  # Mira, 0.50: ¡ahí!
def _(): return PON(.40, (0, yip(400, 1.0, 5), 1), (.14, tin(2637, 9, .3, 3, .5), 1))
@suena('va', 'habito')                                                                                                # Mira, 0.12: anda a ver
def _(): return PON(.55, (0, zumba(.48, 1.0, 180, 5, .35, (.9, .7, .1)), 1))
@suena('tong', 'golpe_')                                                                                              # el palazo: la culata es una pala
def _(): return PON(.60, (0, ef.mix(ef.metalico(410, .55, (1, 2.12, 3.4, 5.1), 7)*.40, ef.golpe_seco(300, 150, .07, 1.0, 4200)*.60), 1))
@suena('sopla_cano', 'habito')                                                                                        # sopla el humo, y del caño sale una flor
def _(): return PON(.85, (0, paso_banda(ruido(N_(.30), 4), 900, 5200)*np.sin(math.pi*np.linspace(0, 1, N_(.30))**.7)*.40, 1), (.30, plop(.9), 1), (.42, uu(.22, 400, 1.2, .5, 5), 1))
@suena('silbando', 'habito')                                                                                          # A la rodilla, 0.10: mirando para otro lado
def _(): return PON(.85, (0, silba([(0, 1568, 1568, .11), (.13, 1760, 1760, .11), (.26, 1976, 1976, .10), (.38, 1568, 1568, .24)], .75, 4), 1))
@suena('lalala', 'habito')                                                                                            # Lluvia de plomo, 0.12: como bajo la lluvia
def _(): return PON(1.35, (0, tararea([(0, 'G4', .17), (.20, 'E5', .17), (.40, 'D5', .17), (.60, 'C5', .17), (.80, 'E5', .17), (1.0, 'G5', .28)], .9, 4), 1))
@suena('ojos', 'voz')                                                                                                 # Vacía las dos, 0.03: con los ojos apretados
def _(): return PON(.80, (0, dice(.74, [(0, 430), (.5, 520), (1, 470)], [(0, 'i'), (1, 'i')], ((0, 0), (.05, .9), (.9, .8), (1, 0)), v=.7, sem=5, ronco=.10, vib=.03, vib_hz=9), 1))
@suena('quedo', 'voz')                                                                                                # ¿quedó algo?
def _(): return PON(.40, (0, uu(.30, 340, 1.55, .8, 5), 1))
@suena('zapateo', 'golpe_')                                                                                           # la danza: un taco por golpe, ocho cada 0,25, y la reverencia
def _(): return PON(2.45, *[(.125 + .25*i, ef.mix(ef.golpe_seco(420, 200, .05, .9, 3600)*.65, palmada(.8, 4 + i)), 1) for i in range(8)], *[(.25*i, tela(.10, 5 + i, (800, 4600))*.6, 1) for i in range(8)], (1.05, yip(380, .7, 5), 1), (2.10, tararea([(0, 'G5', .10), (.11, 'C5', .20)], .7, 6), 1))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-28.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('gh_') else 'gh_' + n for n in sys.argv[1:]] or None)
