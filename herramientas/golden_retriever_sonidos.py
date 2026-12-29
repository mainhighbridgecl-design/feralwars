"""La voz y los ruidos del Golden Retriever jugable: juego/audio/efectos/gr_*.ogg y su volumen en indice.json.

    python3 herramientas/golden_retriever_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (PROPIO) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Voz de perro joven y bueno: ladra abierto, se
ríe jadeando, y todo lo que le pasa por dentro se le escapa en un gemidito. Lo demás es madera de árbol vivo, agua de río, hojas, y la tabla de surf del Guardián, que suena
hueca. Van bajitos, porque los oye quien juega todo el rato.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, flauta
from raton_ladron_sonidos import N_, env, tin, tela, zum, resorte
from buho_hechicero_sonidos import suma, glup, hoja, estallido as bum
from lobo_feroz_sonidos import grune, pisoton, aulla, sopla, suspira, mm, traga
from voces import habla
import sonidos_juego as S

TAU = 2*math.pi; TALLA = .98; PON = lambda seg, *c: S.corto(seg, *c); J = {}
def suena(n, que): return lambda f: J.__setitem__('gr_' + n, (f, que))
_mm = mm
def mm(seg, f, v=1.0, sem=7): return _mm(seg, f, v*.34, sem)                                                            # al lado de lo demás, sale mucho más fuerte
def dice(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=.22, aire=.14, talla=TALLA), **k}; return habla(seg, f, vs, amp, v=v*1.2, sem=sem, **k)
def guau(f=158, v=1.0, sem=3, seg=.20):
    """Ladra con la boca abierta: contento, redondo, sin nada de amenaza."""
    x = dice(seg, [(0, f*1.10), (.16, f*1.95), (.45, f*1.55), (1, f*.80)], [(0, 'u'), (.14, 'a'), (.60, 'a'), (1, 'u')], ((0, 0), (.04, 1), (.40, .85), (1, 0)), v=1.05, sem=sem, ronco=.62, sopla=.9)
    return ef.mix(x, ef.golpe_seco(260, 110, .07, .7, 2600)*.30)*v
def bof(v=1.0, f=140, sem=2): return dice(.13, [(0, f*1.15), (.3, f*1.45), (1, f*.85)], [(0, 'u'), (.4, 'o'), (1, 'u')], ((0, 0), (.07, 1), (1, 0)), v=v, sem=sem, sopla=.8, ronco=.4)      # el ladrido chico, con los cachetes
def gemido(seg=.6, f=640, v=1.0, sem=5, baja=.76): return habla(seg, [(0, f*.88), (.22, f*1.20), (.6, f*1.04), (1, f*baja)], [(0, 'm'), (.3, 'i'), (.8, 'i'), (1, 'm')], ((0, 0), (.15, .9), (.7, .7), (1, 0)), ronco=.04, aire=.20, vib=.022, vib_hz=7, talla=.84, v=v*1.9, sem=sem)
def pregunta(v=1.0, f=230, sem=4): return dice(.30, [(0, f*.92), (.45, f), (1, f*1.62)], [(0, 'm'), (.4, 'u'), (1, 'i')], ((0, 0), (.12, .9), (.8, .7), (1, 0)), v=v*.8, sem=sem, ronco=.08, aire=.2)      # ¿mm?
def jadeo(n=5, cada=.17, v=1.0, sem=3):
    def una(i): k = N_(cada*.82); u = np.linspace(0, 1, k); return paso_banda(ruido(k, sem + i), *((1200, 4600) if i % 2 else (700, 2900)))*np.sin(math.pi*u**.75)*.40
    return suma(*[(i*cada, una(i), 1 if i % 2 else .78) for i in range(n)])*v
def ja(f, v=1.0, sem=1, seg=.13): return ef.mix(dice(seg, [(0, f*1.02), (.3, f*1.36), (1, f*.82)], [(0, 'a'), (1, 'a')], sopla=1.1, v=v, sem=sem, ronco=.30), jadeo(1, seg*1.1, .8*v, sem))
def orejas(seg, hz=9.0, v=1.0, sem=2):
    """Las orejas le aplauden la cabeza."""
    n = int(seg*hz); return suma(*[(i/hz, ef.mix(tela(.08, sem + i, (600, 3800))*1.1, ef.golpe_seco(280 + 40*(i % 2), 160, .030, .8, 2400)*.42), math.sin(math.pi*(i + .7)/(n + .4))**.6) for i in range(n)])*v
def cola(seg, hz=5.0, v=1.0, sem=3): n = int(seg*hz); return suma(*[(i/hz, ef.mix(tela(.10, sem + i, (400, 2600))*.8, ef.golpe_seco(150, 78, .05, .5, 1100)*.35), .8 + .2*(i % 2)) for i in range(n)])*v      # barre el suelo, tum, tum
def toc(v=1.0, f=330, sem=2): return ef.mix(ef.golpe_seco(f, f*.42, .085, .7, 3400)*.75, ef.golpe_seco(f*2.7, f*1.9, .045, .4, 5200)*.28, pisoton(.40, sem))*v          # el bastón contra el suelo: madera viva
def cruje(seg=.5, v=1.0, sem=4, f=(190, 520)):
    """Un tronco que se tuerce: clics que se apuran."""
    r = np.random.default_rng(sem); t = 0.0; L = []
    while t < seg: u = t/seg; q = f[0] + (f[1] - f[0])*u; L.append((t, ef.golpe_seco(q*r.uniform(.8, 1.3), q*.6, .016, .9, 3600), r.uniform(.25, .7))); t += r.uniform(.010, .040)*(1.3 - .6*math.sin(math.pi*u))
    return suma(*L)*v
def agua(seg=.6, v=1.0, sem=4, f=(350, 4200), sube=.35):
    """Agua que se mueve: el soplo grueso y, encima, burbujas."""
    n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), *f)*np.sin(math.pi*u**sube_(sube))*.55, ef.burbujas(seg, int(26*seg) + 3, 320, 1500, sem)*.45)*v
def sube_(k): return math.log(.5)/math.log(max(.05, min(.95, k)))                                                       # dónde queda el máximo, de 0 a 1
def plaf(v=1.0, sem=3): return ef.mix(ef.golpe_seco(210, 70, .10, 1.2, 3600)*.55, paso_banda(ruido(N_(.34), sem), 700, 6200)*env(N_(.34), .003, .30)*.55, ef.burbujas(.30, 9, 420, 1700, sem)*.45)*v
def tabla(v=1.0, f=196, sem=3): return ef.mix(ef.golpe_seco(f, f*.52, .16, .8, 2600)*.85, ef.golpe_seco(f*2.02, f*1.5, .11, .3, 2400)*.35, marimba(f*1.02, .30)*.30, tela(.05, sem)*.6)*v        # la tabla de surf: hueca, como un cajón
def melodia(ns, cada, v=1.0, inst=marimba, largo=2.4): return suma(*[(i*cada, inst(frec(nota(n)), cada*largo)*.42, 1) for i, n in enumerate(ns) if n])*v
def flauta_(ns, v=1.0): return suma(*[(t, flauta(frec(nota(n)), d)*.40, 1) for t, n, d in ns])*v
def hojitas(k=5, v=1.0, sem=3, seg=.5): r = np.random.default_rng(sem); return suma(*[(r.uniform(0, seg), hoja(.9, sem + i), r.uniform(.5, 1)) for i in range(k)])*v
def pajaro(v=1.0, sem=5, k=3): return suma(*[(i*.085, habla(.07, [(0, 2300 + 260*i), (.5, 3100 + 200*i), (1, 2500)], [(0, 'i'), (1, 'i')], ronco=0, aire=.05, talla=.5, v=.5, sem=sem + i), 1) for i in range(k)])*v*18
def huele(v=1.0, sem=2, k=3): return suma(*[(i*.115, paso_banda(ruido(N_(.07), sem + i), 1500, 5200)*env(N_(.07), .012, .045)*.45, 1 - .1*i) for i in range(k)])*v
def silbo(seg=.31, v=1.0, sem=3):
    """El silbato del salvavidas, con su bolita."""
    n = N_(seg); t = np.arange(n)/SR; m = .62 + .38*np.sin(TAU*34*t); x = (np.sin(TAU*np.cumsum(2780 + 60*np.sin(TAU*34*t))/SR) + .55*np.sin(TAU*np.cumsum(3170 + 70*np.sin(TAU*34*t + .6))/SR))*m*.22 + paso_banda(ruido(n, sem), 2200, 6200)*.09; return x*np.minimum(1, t/.012)*np.minimum(1, (seg - t)/.03)*v

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')                                                                                                 # 0.23: ¡hola, hola, hola!
def _(): return PON(1.25, (0, guau(162, .9, 3), 1), (.24, guau(176, 1.0, 6), 1), (.50, jadeo(4, .16, .6), 1), (.10, cola(1.0, 5.6, .45), 1))
@suena('risa', 'voz')                                                                                                 # 0.22: se ríe con la guata
def _(): return PON(2.0, *[(.03 + .165*i, ja(172*(1.12, 1.05, 1.0, 1.10, 1.02, .95, 1.04, .92)[i], (.85, 1, .95, 1, .9, .85, .8, .7)[i], 3 + i), 1) for i in range(8)], (1.40, gemido(.26, 760, .45, 5, .9), 1), (1.62, jadeo(2, .16, .7, 6), 1))
@suena('grune', 'voz')                                                                                                # 0.24: gruñe de mentira; se oye a sí mismo y pide perdón
def _(): return PON(2.1, (0, grune(.62, .8, 78, 4, 26), 1), (.66, bof(.5, 170, 4), 1), (.98, pregunta(.7, 240, 5), 1), (1.42, gemido(.52, 620, .8, 6, .70), 1))
@suena('triste', 'voz')                                                                                               # 0.42
def _(): return PON(2.6, (0, gemido(.90, 560, 1.0, 5, .60), 1), (.98, traga(.10, .5, 3), 1), (1.20, gemido(.42, 520, .55, 8, .72), 1), (1.72, suspira(.62, .75, 128, 6), 1))
@suena('susto', 'voz')                                                                                                # 0.05: ¡kai!, y después se ríe de sí mismo
def _(): return PON(1.55, (0, gemido(.17, 1020, 1.4, 4, .86), 1), (.05, guau(210, .7, 5, .13), 1), (.22, orejas(.26, 11, .5, 3), 1), *[(.78 + .15*i, ja(176 - 8*i, .6 - .08*i, 5 + i), 1) for i in range(3)], (1.26, jadeo(2, .13, .5, 5), 1))
@suena('carino', 'habito')                                                                                            # 0.66: el abrazo, y la cola que le mueve todo
def _(): return PON(2.35, (0, mm(.74, (128, 168, 120), .85, 5), 1), (.88, gemido(.32, 700, .55, 6, .92), 1), (1.12, mm(.60, (122, 150, 112), .75, 8), 1), (0, cola(2.2, 5.6, .55, 4), 1))
@suena('orgullo', 'habito')                                                                                           # 0.44: el palo se acuerda de cuando era árbol
def _(): return PON(2.35, (0, zum(.22, 300, 900, .5, .7, .6, 3), 1), (.04, bof(.6, 150, 3), 1), (.18, cruje(.42, .45, 5), 1), (.50, melodia(('C5', 'E5', 'G5', 'C6', 'E6'), .10, .85), 1), (.58, hojitas(6, .6, 4, .5), 1), (1.18, pajaro(.8, 5, 3), 1), (1.52, pajaro(.6, 8, 2), 1))
@suena('victoria', 'voz')                                                                                             # 0.30: sube de nivel
def _(): return PON(1.9, (0, guau(170, 1.0, 3), 1), (.20, guau(190, 1.05, 6), 1), (.42, aulla(.72, .75, 262, 7), 1), (.95, pisoton(.5, 4), 1), (1.12, guau(182, .8, 8), 1), (1.34, jadeo(3, .16, .7, 5), 1), (.02, melodia(('G4', 'C5', 'E5', 'G5'), .09, .5), 1))
@suena('baile', 'habito')                                                                                             # 0.0: cuatro tiempos de .48
def _(): return PON(1.92, *[(i*.48, ef.mix(pisoton(.32, 3 + i), tela(.05, 4 + i)*.5), 1) for i in range(4)], *[(t, marimba(frec(nota(n)), .34)*.36, 1) for t, n in ((0, 'C4'), (.24, 'E4'), (.36, 'G4'), (.48, 'A4'), (.72, 'G4'), (.96, 'E4'), (1.20, 'G4'), (1.32, 'A4'), (1.44, 'C5'), (1.68, 'G4'))], (.96, bof(.35, 160, 4), 1), (1.68, bof(.3, 180, 5), 1))

# ------------------------------------------------------------------ cuando nadie lo apura
@suena('sacude', 'habito')                                                                                            # 0.32: del hocico a la punta de la cola
def _(): return PON(2.35, (0, orejas(1.34, 9.4, 1.0, 3), 1), (.05, paso_banda(ruido(N_(1.2), 4), 1600, 6500)*np.sin(math.pi*np.linspace(0, 1, N_(1.2)))*.22, 1), *[(.12 + .11*i, ef.burbujas(.07, 2, 700, 1900, 4 + i)*.30, 1) for i in range(9)], (1.50, bof(.5, 150, 5), 1), (1.70, jadeo(3, .16, .5, 6), 1))
@suena('busca', 'habito')                                                                                             # la mano que revuelve la bolsa
def _(): return PON(.62, *[(.09*i, tela(.11, 3 + i, (500, 3400))*.9, .8) for i in range(5)], (.14, ef.metalico(2100, .10, (1, 1.6), 24)*.10, 1), (.33, ef.golpe_seco(900, 500, .02, .7, 4200)*.25, 1), (.40, ef.metalico(2600, .10, (1, 1.4), 26)*.08, 1))
@suena('tuyo', 'voz')                                                                                                 # ¿es tuyo?
def _(): return PON(.40, (0, pregunta(1.0, 232, 4), 1))
@suena('nada', 'voz')                                                                                                 # nadie: suspira cortito
def _(): return PON(.55, (0, suspira(.46, .8, 132, 5), 1))
@suena('risita', 'voz')                                                                                               # el botón le queda igual a sus ojos
def _(): return PON(.60, *[(.12*i, ja(188 - 7*i, .75 - .08*i, 4 + i, .10), 1) for i in range(4)])
@suena('ruega', 'voz')                                                                                                # ¿me lo tiras?
def _(): return PON(.90, (0, gemido(.34, 720, .85, 5, 1.05), 1), (.44, gemido(.30, 800, .8, 8, .9), 1), (0, cola(.85, 5.6, .5, 5), 1))
@suena('ladra', 'voz')                                                                                                # ¡a jugar!
def _(): return PON(.50, (0, guau(172, 1.0, 4), 1), (.20, guau(188, 1.05, 7), 1))
@suena('brinco', 'golpe_')
def _(): return PON(.40, (0, zum(.12, 300, 800, .45, .7, .5, 3), 1), (.17, ef.mix(pisoton(.45, 3), tela(.10, 5)*.7), 1))
@suena('mariposa', 'habito')                                                                                          # 1.20: se le para en la nariz
def _(): return PON(.95, (0, tin(3520, 9, .45, 2, .5), 1), (.07, tin(4186, 10, .38, 3, .5), 1), *[(.16 + .10*i, tela(.03, 4 + i, (2600, 7000))*.45, 1) for i in range(6)])
@suena('achis', 'voz')                                                                                                # 2.92: aaah… aaah… (0,52 después) ¡chís!
def _(): return PON(1.45, (0, dice(.22, [(0, 190), (1, 262)], [(0, 'a'), (1, 'a')], v=.55, sem=4, aire=.6), 1), (.26, dice(.24, [(0, 214), (1, 310)], [(0, 'a'), (1, 'a')], v=.7, sem=5, aire=.6), 1), (.52, ef.mix(dice(.16, [(0, 330), (.3, 420), (1, 170)], [(0, 'i'), (1, 'i')], v=1.1, sem=6, sopla=1.4), paso_banda(ruido(N_(.26), 5), 2200, 7800)*env(N_(.26), .004, .20)*.75), 1), (.66, orejas(.24, 12, .5, 4), 1), (1.02, pregunta(.6, 250, 6), 1))
@suena('bostezo', 'voz')                                                                                              # termina en gemidito, como todo perro
def _(): return PON(1.7, (0, dice(.86, [(0, 150), (.35, 212), (.7, 200), (1, 176)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.8, sem=5, aire=.5, ronco=.2), 1), (.72, gemido(.36, 880, .8, 5, .72), 1), (1.20, glup(.45, 3, 2), 1), (1.34, tela(.12, 5), 1))
@suena('sienta', 'golpe_')                                                                                            # 0.72: se deja caer
def _(): return PON(.60, (0, ef.mix(pisoton(.6, 3), tela(.20, 4, (300, 2600))*1.0), 1), (.16, bof(.4, 140, 4), 1), (.26, cola(.32, 6, .5), 1))
@suena('sueno', 'habito')                                                                                             # dormido: respira, y a los 2.0 sueña que persigue algo
def _():
    a, b = N_(1.05), N_(.85); u, w = np.linspace(0, 1, a), np.linspace(0, 1, b); x = paso_banda(ruido(a, 4), 300, 1500)*np.sin(math.pi*u**.8)*.30 + np.sin(TAU*np.cumsum(104 + 12*u)/SR)*np.abs(np.sin(math.pi*17*u))*np.sin(math.pi*u)*.10; y = paso_banda(ruido(b, 7), 500, 2400)*np.sin(math.pi*w**.6)*.22
    return PON(3.3, (0, x, 1), (1.10, y, 1), (1.98, bof(.30, 190, 4), 1), (2.22, bof(.26, 205, 5), 1), (2.40, bof(.22, 200, 6), 1), (2.05, cola(.8, 6, .35, 5), 1), (2.75, gemido(.24, 760, .25, 6, .9), 1))
@suena('despierta', 'voz')                                                                                            # ¿ya es hora?
def _(): return PON(.95, (0, pregunta(.9, 220, 4), 1), (.42, bof(.7, 170, 5), 1), (.58, jadeo(2, .15, .6, 5), 1))
@suena('pato', 'habito')                                                                                              # el pato de madera nada por el aire, y él le hace el ruido del agua
def _(): return PON(1.70, *[(.02 + .40*i, dice(.32, [(0, 176 + 14*(i % 2)), (.5, 214), (1, 170)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.42, sem=4 + i, aire=.35, ronco=.05), 1) for i in range(4)], *[(.16 + .38*i, ef.burbujas(.12, 3, 500, 1300, 6 + i)*.28, 1) for i in range(4)])
@suena('cuac', 'voz')                                                                                                 # la bocina del pato
def _():
    n = N_(.17); t = np.arange(n)/SR; f = 420*(1 + .22*np.exp(-t*24)); x = np.sign(np.sin(TAU*np.cumsum(f)/SR))*.4 + np.sin(TAU*np.cumsum(f*2.02)/SR)*.3; return PON(.30, (0, paso_banda(x, 520, 2800)*np.minimum(1, t/.008)*np.exp(-t*9)*.55, 1))
@suena('beso', 'habito')
def _(): return PON(.55, (0, ef.mix(paso_banda(ruido(N_(.05), 3), 2200, 6800)*env(N_(.05), .003, .03)*.6, habla(.09, [(0, 520), (1, 980)], [(0, 'u'), (1, 'i')], ronco=0, aire=.1, talla=.7, v=.4, sem=3)), 1), (.14, mm(.34, (140, 172, 128), .7, 5), 1))

# ------------------------------------------------------------------ pelea
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.24, (0, bof(1.0, 168, 4), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.34, (0, guau(158, 1.0, 5, .24), 1))
@suena('duele', 'esfuerzo')
def _(): return PON(.48, (0, gemido(.16, 1050, 1.2, 4, .82), 1), (.17, gemido(.24, 760, .7, 6, .72), 1))
@suena('mareo', 'voz')
def _(): return PON(.95, (0, dice(.72, [(0, 176), (.25, 214), (.5, 168), (.75, 206), (1, 150)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=.6, sem=5, ronco=.1), 1))
@suena('cae', 'golpe_')                                                                                               # 0.50 sentado, 0.78 de espaldas
def _(): return PON(1.15, (0, ef.mix(pisoton(.7, 4), tela(.14, 4)), 1), (.02, bof(.7, 150, 5), 1), (.27, ef.mix(pisoton(.95, 6), tela(.22, 6, (300, 2400))*1.1), 1), (.34, toc(.6, 300, 4), 1), (.44, gemido(.42, 600, .7, 6, .62), 1))
@suena('levanta', 'esfuerzo')                                                                                         # 0.24
def _(): return PON(1.15, (0, dice(.34, [(0, 140), (.5, 172), (1, 126)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=.4), 1), (.46, toc(.5, 320, 3), 1), (.62, orejas(.40, 10, .8, 4), 1))

# ------------------------------------------------------------------ chamán: madera, agua y hojas
@suena('toc', 'golpe_')
def _(): return PON(.40, (0, toc(1.0, 330, 3), 1), (.03, hojitas(2, .5, 4, .1), 1))
@suena('totem', 'rugido')                                                                                             # 0.18: ¡toc! y la tierra contesta
def _(): return PON(1.75, (0, ef.mix(toc(1.2, 290, 3), bum(.55, 62, 3)[:N_(.7)]*.7), 1), (.12, cruje(.46, .75, 5, (150, 420)), 1), (.30, flauta_([(0, 'D4', .30), (.26, 'A4', .30), (.52, 'G4', .62)], .75), 1), (.62, pisoton(.8, 6), 1), (.34, hojitas(6, .6, 6, .7), 1))
@suena('toque', 'habito')                                                                                             # 0.17: la patita
def _(): return PON(1.35, (0, mm(.42, (150, 196, 168), .75, 5), 1), (.02, melodia(('E5', 'G5', 'B5', 'E6'), .075, .75), 1), (.10, agua(.55, .30, 5, (900, 5200)), 1), (.42, tin(2637, 6, .5, 3, .7), 1))
@suena('semilla', 'habito')                                                                                           # 0.06: le dice algo; 0.33 vuela
def _(): return PON(1.05, (0, mm(.12, (190, 214, 200), .6, 5), 1), (.24, zum(.24, 420, 1500, .7, .7, .4, 4), 1), (.30, resorte(.7), 1), (.52, hojitas(3, .6, 5, .3), 1))
@suena('circulo', 'golpe_')                                                                                           # 0.09 la vuelta; 0.76 el golpecito
def _(): return PON(1.55, (0, paso_banda(ruido(N_(.62), 4), 500, 3600)*np.sin(math.pi*np.linspace(0, 1, N_(.62)))*.42, 1), *[(.08 + .15*i, tin(1568*2**((0, 3, 7, 12)[i]/12), 9, .42, 3 + i, .5), 1) for i in range(4)], (.67, toc(.9, 340, 4), 1), (.70, melodia(('D5', 'A5', 'D6'), .06, .7), 1))
@suena('aullido', 'rugido')                                                                                           # 0.20: aúlla con todo el corazón. A los 0,75 contesta alguien, allá arriba
def _():
    alto = aulla(1.35, 1.0, 330, 9); eco = paso_banda(alto, 420, 2600); return PON(2.9, (0, aulla(1.28, 1.05, 220, 7), 1), (.75, eco*.55, 1), (.98, eco*.26, 1), (1.25, eco*.13, 1), (.60, flauta_([(0, 'A4', .7), (.55, 'D5', .8)], .35), 1))
@suena('pez', 'golpe_')                                                                                               # 0.10: lanza la caña
def _(): return PON(.95, (0, zum(.14, 1600, 480, .8, .6, .4, 4), 1), (.08, plaf(1.0, 4), 1), (.16, agua(.55, .7, 5), 1), (.13, bof(.8, 176, 4), 1))
@suena('lluvia', 'habito')                                                                                            # 0.12 a 0.76 revuelve el cielo
def _(): return PON(1.55, (0, ef.soplido(.66, 260, 1100, .9, .6, 4)*.9, 1), *[(.55 + .055*i, ef.burbujas(.06, 1, 800 + 160*(i % 4), 1700, 5 + i)*.42, 1) for i in range(14)], (.80, pregunta(.35, 210, 6), 1))
@suena('ola', 'golpe_')                                                                                               # 0.06: la junta y la empuja
def _(): return PON(1.35, (0, agua(1.0, 1.25, 5, (180, 3600), .22), 1), (.10, bum(.5, 70, 5)[:N_(.6)]*.45, 1), (.09, guau(150, .8, 5, .22), 1), (.55, paso_banda(ruido(N_(.7), 8), 1800, 7000)*env(N_(.7), .05, .55)*.28, 1))
@suena('torrente', 'golpe_')                                                                                          # 0.18 a 0.82
def _(): return PON(1.15, (0, agua(.80, 1.35, 6, (300, 5200), .25), 1), (0, plaf(.8, 6), 1), (.04, grune(.55, .45, 92, 5, 24), 1), (.80, agua(.28, .4, 8, (900, 5200)), 1))
@suena('tormenta', 'rugido')                                                                                          # 0.14: levanta el agua entera; 0.80 la suelta
def _(): return PON(2.0, (0, agua(.70, 1.0, 5, (160, 2600), .85), 1), (.05, zum(.62, 120, 620, .9, .8, .9, 5), 1), (.34, dice(.32, [(0, 150), (1, 236)], [(0, 'u'), (1, 'a')], v=.8, sem=5, ronco=.4), 1), (.66, ef.mix(plaf(1.3, 5), bum(1.0, 58, 6)*.8), 1), (.70, agua(.95, 1.1, 8, (240, 4600), .12), 1))
@suena('raices', 'golpe_')                                                                                            # 0.12 la garra en la tierra; 0.50 tira
def _(): return PON(1.35, (0, ef.mix(pisoton(.7, 4), tela(.12, 5, (300, 2000))*1.2), 1), (.06, cruje(.42, .8, 6, (110, 360)), 1), (.36, grune(.26, .6, 96, 5, 26), 1), (.38, ef.mix(bum(.6, 66, 4)[:N_(.7)]*.6, cruje(.55, 1.0, 9, (170, 560))), 1))
@suena('roble', 'golpe_')                                                                                             # 0.20: sale hecho un roble
def _(): return PON(1.35, (0, cruje(.62, 1.0, 5, (130, 620)), 1), (.05, ef.mix(toc(1.0, 210, 5), pisoton(.7, 4)), 1), (.30, toc(.6, 250, 6), 1), (.44, toc(.5, 290, 7), 1), (.55, hojitas(6, .7, 6, .4), 1))
@suena('espinas', 'golpe_')                                                                                           # 0.18: gira la llave
def _(): return PON(.95, (0, toc(.8, 300, 4), 1), (.05, cruje(.30, .9, 7, (260, 760)), 1), *[(.16 + .045*i, ef.golpe_seco(1500 + 130*i, 900, .02, .9, 6200)*.30, 1) for i in range(7)])
@suena('tronco', 'rugido')                                                                                            # 0.32 sube; 0.60 cae con todo
def _(): return PON(1.55, (0, cruje(.26, 1.0, 6, (120, 300)), 1), (.05, guau(140, .9, 6, .26), 1), (.28, ef.mix(bum(1.2, 48, 4), toc(1.2, 160, 6), pisoton(1.1, 5)), 1), (.33, cruje(.5, .8, 9, (320, 160)), 1), (.36, hojitas(9, .9, 8, .6), 1))
@suena('bosque', 'rugido')                                                                                            # 0.36 a 0.79: sube entero
def _(): return PON(2.1, (0, cruje(.50, .9, 5, (120, 480)), 1), (.05, zum(.44, 140, 760, .8, .8, .85, 5), 1), *[(.10 + .095*i, ef.mix(toc(.6 + .08*i, 220 + 34*i, 3 + i), pisoton(.4, 5 + i)), 1) for i in range(5)], (.44, bum(.7, 58, 5)[:N_(.9)]*.7, 1), (.48, melodia(('D4', 'F#4', 'A4', 'D5', 'F#5'), .085, .8), 1), (.50, hojitas(12, .9, 9, 1.0), 1), (1.05, pajaro(.8, 6, 3), 1))

# ------------------------------------------------------------------ guardián: la tabla de surf, la lanza y el silbato
@suena('tabla', 'golpe_')
def _(): return PON(.55, (0, tabla(1.0, 190, 3), 1), (.01, pisoton(.5, 4), 1))
@suena('planta', 'golpe_')                                                                                            # la tabla en la arena
def _(): return PON(.75, (0, ef.mix(tabla(1.0, 164, 4), paso_banda(ruido(N_(.3), 5), 700, 3600)*env(N_(.3), .004, .25)*.45), 1), (.04, pisoton(.7, 5), 1))
@suena('silbato', 'golpe_')                                                                                           # 0.15 a 0.46
def _(): return PON(.62, (0, silbo(.31, 1.0, 3), 1), (.33, silbo(.12, .8, 5), 1))
@suena('vengan', 'voz')                                                                                               # aquí se está bien
def _(): return PON(.75, (0, bof(.8, 160, 4), 1), (.17, bof(.9, 182, 5), 1), (.36, jadeo(2, .15, .5, 5), 1))
@suena('voy', 'voz')                                                                                                  # ¡voy!
def _(): return PON(.55, (0, guau(166, 1.1, 4, .22), 1), (.24, orejas(.24, 11, .4, 4), 1))
@suena('alto', 'voz')                                                                                                 # Redada: ladra a los cuatro lados
def _(): return PON(1.05, *[(.10*i + .0, guau(150 + 9*(i % 2), 1.0, 3 + i, .17), 1) for i in (0, 2, 4)], (.72, ef.mix(toc(1.0, 260, 5), pisoton(.9, 5)), 1))
@suena('quieto', 'voz')                                                                                               # la mirada de papá
def _(): return PON(.85, (0, dice(.30, [(0, 122), (.3, 150), (1, 104)], [(0, 'u'), (.35, 'o'), (1, 'u')], v=1.1, sem=6, ronco=.7, sopla=.7), 1), (.32, grune(.42, .45, 70, 6, 22), 1))
@suena('lazo', 'golpe_')                                                                                              # Esposas: 0.11 gira, 0.20 lo suelta
def _(): return PON(.80, (0, zum(.12, 500, 1300, .8, .7, .5, 3), 1), (.10, zum(.24, 1500, 420, .9, .7, .3, 4), 1), (.16, tela(.16, 5, (600, 4200))*1.0, 1), (.42, ef.metalico(1900, .14, (1, 1.5, 2.4), 18)*.16, 1))
@suena('chasquea', 'golpe_')                                                                                          # chasquea los dedos y la lanza vuelve
def _(): return PON(.75, (0, ef.golpe_seco(1700, 900, .018, 1.2, 7000)*.55, 1), (.06, zum(.20, 700, 2400, .6, .7, .7, 4), 1), (.24, tin(2093, 7, .55, 3, .6), 1), (.25, toc(.4, 360, 4), 1))

# ------------------------------------------------------------------ rastreador
@suena('bombea', 'golpe_')                                                                                            # la escopeta: chac, chac
def _(): c = lambda f, s: ef.mix(ef.golpe_seco(f, f*.5, .035, 1.2, 5200)*.55, ef.metalico(f*2.4, .10, (1, 1.7, 2.6), 22)*.16); return PON(.42, (0, c(520, 3), 1), (.125, c(680, 4), 1))
@suena('gira_pistolas', 'golpe_')
def _(): return PON(.40, *[(.055*i, ef.mix(zum(.05, 900 + 140*i, 1500 + 160*i, .45, .6, .5, 3 + i), ef.metalico(2400 + 120*i, .05, (1, 1.6), 34)*.07), 1) for i in range(5)], (.30, ef.golpe_seco(900, 460, .03, 1.0, 5200)*.45, 1))
@suena('sopla', 'habito')                                                                                             # el humo del cañón
def _(): return PON(.45, (0, paso_banda(ruido(N_(.34), 4), 900, 5200)*np.sin(math.pi*np.linspace(0, 1, N_(.34))**.7)*.42, 1))
@suena('uy', 'voz')                                                                                                   # Aliento de dragón: se asusta de lo que hizo, y le encanta
def _(): return PON(.70, (0, gemido(.16, 900, .9, 4, 1.2), 1), *[(.24 + .12*i, ja(184 - 6*i, .75, 5 + i, .10), 1) for i in range(3)])
@suena('huele', 'habito')                                                                                             # la nariz primero
def _(): return PON(.55, (0, huele(1.0, 3, 4), 1))
@suena('ahi', 'voz')                                                                                                  # ¡ahí!
def _(): return PON(.30, (0, bof(1.0, 190, 5), 1))
@suena('busco', 'voz')                                                                                                # ¿voy a buscarla?
def _(): return PON(.75, (0, pregunta(1.0, 250, 6), 1), (.34, jadeo(3, .13, .7, 5), 1))
@suena('dientes', 'voz')                                                                                              # vacía los dos cargadores con los dientes apretados
def _(): return PON(.80, (0, grune(.72, .7, 104, 5, 30), 1))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-28.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('gr_') else 'gr_' + n for n in sys.argv[1:]] or None)
