"""La voz y los ruiditos de los Esfinge jugables: es_*.ogg (él) y eh_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/esfinge_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final). Voz de gato flaco y orejón: más nasal y más aguda que la del Maine Coon, con un «prrr» que se le
escapa cuando piensa. Lo que los distingue de todos: el cubo, que gira con un zumbido de cristal, y las palabras de los hechizos, que son sílabas inventadas.
"""
import json, math, os, sys
import maine_coon_sonidos as EL
from maine_coon_sonidos import *
from buho_hechicero_sonidos import tapa, perla, silba
import lobo_feroz_sonidos

J = EL.J; J.clear(); PON = lambda seg, *c: S.corto(seg, *c); ASR = lambda a, r: ((0, 0), (a, 1), (1 - r, .85), (1, 0))
class Voz:
    """f: el tono de siempre; ta: de qué porte es la garganta."""
    def __init__(s, pre, f, ta, ronco, aire): s.p, s.f, s.ta, s.ro, s.ai = pre, f, ta, ronco, aire
    def dice(s, seg, f, vs, *a, **k): return EL.dice(seg, [(u, q*s.f) for u, q in f], vs, *a, **{**dict(ronco=s.ro, aire=s.ai, talla=s.ta), **k})
    def miau(s, seg, f, v=1.0, sem=2, fin='u', **k): return EL.miau(seg, f*s.f, v, sem, fin, **{**dict(ronco=s.ro*.6, aire=s.ai, talla=s.ta*1.14), **k})
    def hm(s, seg, v=1.0, sem=4, c=(1, 1.22, .92)): return s.dice(seg, [(0, c[0]), (.4, c[1]), (1, c[2])], [(0, 'm'), (1, 'm')], v=1.5*v, sem=sem)
    def prr(s, seg=.24, f=.95, v=1.0, sem=3): return EL.prr(seg, f*s.f, v, sem, 30)
    def ja(s, f, v, sem, l='a', seg=.125): return EL.ja(f*s.f, v, sem, l, seg)
    def bufa(s, seg, v=1.0, sem=3): return bufido(seg, v, sem)
    def palabra(s, silabas, cada=.13, v=1.0, sem=5, eco=0.0):
        """Las palabras de un hechizo: [(vocal o par de vocales, tono)]. Con eco suena a cueva."""
        x = suma(*[(i*cada, s.dice(cada*1.18, [(0, q*.94), (.3, q), (1, q*.95)], [(0, l[0]), (.35, l[1 % len(l)]), (1, l[-1])], ASR(.12, .35), v=v, sem=sem + i), 1) for i, (l, q) in enumerate(silabas)]); return suma((0, x, 1), (0, retarda(x, .07), eco), (0, retarda(x, .15), eco*.55)) if eco else x
def aros(seg, f0=520, f1=900, v=1.0, sem=3):
    """Los tres aros y el cubo que giran: un zumbido de copa de cristal que sube con la velocidad, con un tic en cada vuelta."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; f = f0*(f1/f0)**u; ph = np.cumsum(f)/SR; tr = 7 + 13*u; b = .5 + .5*np.sin(TAU*np.cumsum(tr)/SR); x = (np.sin(TAU*ph)*.55 + np.sin(TAU*ph*2.01)*.28*b + np.sin(TAU*ph*3.02)*.16*(1 - b) + np.sin(TAU*ph*4.98)*.07*b)*(.45 + .55*b); x += paso_banda(ruido(n, sem), 1800, 5200)*.10*b; return x*np.sin(math.pi*np.clip(u, 0, 1))**.55*.30*v
def cubo(v=1.0, sem=1): return ef.mix(tin(1980 + 90*(sem % 3), 9, .5, sem, .45), tin(2970, 12, .28, sem + 1, .35), ef.golpe_seco(420, 260, .03, .5, 2600)*.25)*v
def conte(v=1.0, sem=2):
    """La contera del bastón contra la piedra."""
    return ef.mix(ef.golpe_seco(280, 120, .07, .9, 2400)*.75, ef.golpe_seco(920, 610, .045, .8, 4200)*.55, tin(1240, 16, .45, sem, .22), paso_banda(ruido(N_(.05), sem), 700, 3200)*env(N_(.05), .001, .04)*.85)*v
def pagina(v=1.0, sem=1): n = N_(.26); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 1500, 6800)*np.sin(math.pi*u**.6)**1.5*(.7 + .3*np.sin(TAU*22*np.arange(n)/SR))*.55*v
def puf(v=1.0, sem=3): return ef.mix(paso_banda(ruido(N_(.30), sem), 260, 2600)*env(N_(.30), .003, .24)*.9, ef.golpe_seco(210, 90, .08, .7, 1800)*.7, tin(2640, 10, .4, sem, .4))*v
def tirita(seg, v, z, sem=4): n = N_(seg); t = np.arange(n)/SR; return z.dice(seg, [(0, 1.05), (1, .92)], [(0, 'u'), (1, 'u')], ASR(.1, .3), v=1.0, sem=sem, aire=.4)*(.35 + .65*np.abs(np.sin(math.pi*13*t)))*v

EL_, ELLA_ = Voz('es_', 212, .96, .24, .12), Voz('eh_', 338, .84, .08, .15)
def los_dos(z):
    hembra = z is ELLA_; P = z.p
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')
    def _(): return PON(1.05, (0, z.prr(.22, .95, .8, 3), 1), (.23, z.miau(.42, 1.20, .9, 4, 'i' if hembra else 'o'), 1), (.05, cubo(.6, 3), .5))
    @suena('risa', 'voz')
    def _():
        if hembra: return PON(1.75, *[(.02 + .1786*i, z.hm(.10, .60, 3 + i, (1.05, 1.22, .9)), 1) for i in range(3)], *[(.02 + .1786*i, z.ja((1.05, 1.12, 1.08, 1.0, .95, .9)[i - 3], (1, .95, .9, .8, .65, .5)[i - 3], 3 + i, 'iaeiai'[i - 3]), 1) for i in range(3, 9)], (.1, aros(1.3, 700, 760, .35), .5))
        return PON(2.1, *[(.02 + .1786*i, z.ja((1.12, 1.08, 1.0, 1.14, 1.06, .98, 1.04, .95, .88)[i], (.8, 1, .9, 1, .95, .85, .9, .75, .6)[i], 3 + i, 'eaeaaeaea'[i]), 1) for i in range(9)], (1.72, z.dice(.34, [(0, 1.25), (.3, 1.32), (1, .74)], [(0, 'a'), (1, 'u')], aire=.5, v=.5, sem=15), 1), (.1, aros(1.4, 560, 640, .35), .5))
    @suena('grunido', 'voz')
    def _(): return PON(.70, (0, ef.mix(grune(.60, .75, 84 if not hembra else 116, 4, 27), z.hm(.50, .8, 6, (.8, .95, .72))), 1))
    @suena('bastonazo', 'golpe_')
    def _(): return PON(.40, (0, conte(1.1, 3), 1), (.01, cubo(.7, 4), .6), (.01, pisoton(.22, 3), .7))
    @suena('enojo', 'voz')
    def _(): return PON(.75, (0, z.bufa(.40, 1.0, 5), 1), (.02, z.miau(.48, 1.30, .6, 5, 'a', ronco=.7), 1))
    @suena('triste', 'voz')
    def _(): return PON(2.30, (0, z.miau(.86, 1.06, .75, 7, 'u', vib=.028, vib_hz=5.2), 1), (1.02, paso_banda(ruido(N_(.10), 3), 1700, 6200)*env(N_(.10), .03, .05)*.32, 1), (1.42, z.dice(.66, [(0, .88), (1, .54)], [(0, 'a'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1), (.30, aros(1.7, 520, 330, .30), .6))
    @suena('susto', 'voz')
    def _(): return PON(.85, (0, habla(.22, [(0, z.f*1.3), (.25, z.f*2.5), (1, z.f*1.9)], [(0, 'm'), (.15, 'i'), (.4, 'a'), (1, 'i')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.25, aire=.15, talla=z.ta*1.15, sem=4, v=1.1), 1), (.06, z.bufa(.38, .75, 3), .8), (.03, aros(.55, 900, 1500, .5), .6))
    @suena('ronroneo', 'habito')
    def _(): return PON(2.6, (0, ronroneo(2.5, 1.0, 6 if hembra else 4), 1), (1.30, z.prr(.22, 1.0, .42, 6), 1), (.4, tin(2640, 6, .25, 3, .8), .5))
    @suena('orgullo', 'voz')
    def _(): return PON(.62, (0, z.hm(.17, .9, 4, (1, 1.02, .95)), 1), (.23, z.hm(.33, 1.0, 5, (1.02, 1.30, .98)), 1))
    @suena('destello', 'habito')
    def _(): return PON(1.05, (0, aros(.85, 620, 1240, .8, 5), 1), (.10, tin(3520, 7, .7, 2, .7), 1), (.15, perla(('E6', 'G6', 'B6') if hembra else ('D6', 'F6', 'A6'), .45, .06), .7))
    @suena('victoria', 'voz')
    def _(): return PON(1.8, (0, aros(.50, 420, 1500, 1.0, 5), .9), (.10, z.dice(.60, [(0, 1.0), (.18, 1.62), (.7, 1.52), (1, 1.1)], [(0, 'i'), (.2, 'a'), (.8, 'a'), (1, 'u')], v=1.0, sem=6, sopla=.5), 1), *[(.42 + .10*i, ef.mix(estrellitas(3, .5, 4 + i, .05, base=b), bum(.16, 180, 5 + i)*.4), .8) for i, b in enumerate(('D5', 'F5', 'A5'))], (.92, z.ja(1.15, .6, 7), 1), (1.10, z.ja(1.05, .5, 8, 'e'), 1))
    @suena('baile', 'habito')
    def _():
        C = .25; ns = (('A4', 1), ('B4', 1), ('C5', 1), ('E5', 1.6), (None, 1), ('C5', 1), ('B4', 1), ('A4', 1)) if hembra else (('E3', 1), ('F3', 1), ('A3', 1), ('F3', 1), ('E3', 1.6), (None, 1), ('C3', 1), ('E3', 1)); me = ('E5', 'F5', 'A5', 'F5', 'E5', 'C5', 'B4', 'C5')
        return PON(2.0, (0, tarareo(ns, C, .65), 1), *[(2*C*i, ef.golpe_seco(158, 66, .10, .7, 1500)*.55, .8) for i in range(4)], *[(C*(2*i + 1), ef.mix(paso_banda(ruido(N_(.05), 8 + i), 1800, 6400)*env(N_(.05), .001, .045)*.42, ef.golpe_seco(620, 480, .03, .6, 3200)*.25), .7) for i in range(4)], *[(C*(2*i + 1.5), ef.golpe_seco(520, 420, .025, .5, 3000)*.22, .7) for i in range(4)], *[(C*i, marimba(frec(nota(m)), .22)*.20, .8) for i, m in enumerate(me)])
    # ---------------- cuando cree que nadie lo ve
    @suena('lame', 'habito')
    def _(): return PON(2.75, *[(t, lamida(.8, 3 + i), 1) for i, t in enumerate((.02, .37, .72))], *[(t, tela(.18, 5 + i, (300, 1700))*.45, 1) for i, t in enumerate((1.20, 1.44, 1.68, 1.90))], (2.14, tirita(.42, .9, z), 1))
    @suena('libro', 'habito')
    def _(): return PON(4.35, (0, ef.mix(aros(.55, 700, 1050, .6), tin(2350, 6, .5, 4, .8)), 1), (.20, tapa(.45, 300, 4), .8), *[(t, pagina(.8, 5 + i), 1) for i, t in enumerate((.76, 1.66, 2.30))], *[(t, z.palabra(L, .115, .32, 6 + i), 1) for i, (t, L) in enumerate(((1.02, (('mu', .9), ('na', .95), ('m', .9))), (1.32, (('ne', 1.0), ('mu', .86))), (1.98, (('mi', 1.0), ('ne', .9), ('m', .85)))))], (2.44, tin(3120, 9, .5, 5, .5), 1), (2.94, puf(1.0, 4), 1), (3.08, z.dice(.16, [(0, 1.5), (1, 1.9)], [(0, 'i'), (1, 'i')], v=.6, sem=9), 1), (3.10, z.bufa(.16, .5, 8), 1), (3.46, tapa(.8, 260, 6), 1), (3.72, z.dice(.12, [(0, 1.0), (1, .9)], [(0, 'e'), (1, 'm')], v=.6, sem=11, sopla=.6), 1), (3.92, z.hm(.22, .6, 12, (1, 1.12, .85)), 1))
    if hembra:
        @suena('loto', 'habito')
        def _(): return PON(2.95, (0, perla(('E5',), .4, .1), .5), *[(.22 + .06*i, tin(1568*2**(q/12), 7, .34, 4 + i, .55), 1) for i, q in enumerate((0, 2, 4, 7, 9, 12, 14))], *[(t, paso_banda(ruido(N_(.12), 4 + i), 1400, 4800)*env(N_(.12), .05, .05)*.34, 1) for i, t in enumerate((1.16, 1.38))], (1.44, z.hm(.30, .6, 6, (1, 1.18, 1.0)), 1), (1.84, paso_banda(ruido(N_(.42), 7), 900, 4200)*env(N_(.42), .06, .28)*.55, 1), *[(1.95 + .075*i, tin(2350 + 210*((i*5) % 7), 12, .22, 5 + i, .35), 1) for i in range(9)])
    else:
        @suena('chispita', 'habito')
        def _():
            n = N_(1.55); t = np.arange(n)/SR; zz = np.sin(TAU*np.cumsum(620 + 170*np.sin(TAU*2.3*t) + 60*np.sin(TAU*31*t))/SR)*.16*np.interp(t, [0, .1, 1.4, 1.55], [0, 1, 1, 0]); return PON(2.75, (0, tin(3300, 14, .5, 3, .3), 1), (.02, zz, 1), (.10, z.prr(.18, 1.1, .5, 4), 1), *[(q, zum(.13, 900, 2400, .8, sem=3 + i), 1) for i, q in enumerate((.54, .88))], (1.14, z.dice(.20, [(0, .9), (1, 1.1)], [(0, 'm'), (1, 'm')], v=.7, sem=8), 1), (1.53, ef.mix(ef.golpe_seco(900, 500, .03, .8, 5200)*.7, paso_banda(ruido(N_(.06), 4), 900, 5200)*env(N_(.06), .001, .05)*.5), 1), (1.92, z.hm(.20, .8, 9, (.95, 1.3, 1.25)), 1), (2.02, tin(3300, 12, .5, 6, .4), 1), (2.12, z.prr(.26, 1.15, .7, 7), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(2.0, (0, z.dice(1.12, [(0, .72), (.3, 1.08), (.62, 1.18), (.85, 1.70), (1, .82)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .55), (1, 0)), aire=.55, v=.75, sem=5, vib=.012, vib_hz=8), 1), (1.46, glup(.6, 4, 2), .8), (1.24, z.dice(.42, [(0, .7), (1, .52)], [(0, 'a'), (1, 'm')], aire=.6, v=.35, sem=8), 1))
    @suena('flota', 'habito')
    def _(): return PON(1.1, (0, aros(.95, 330, 620, .8, 4), 1), (.10, tin(1760, 5, .4, 4, .8), .8), (.15, zum(.45, 260, 900, .4), .6))
    @suena('baja', 'habito')
    def _(): return PON(.9, (0, aros(.60, 620, 330, .7, 4), 1), (.52, tela(.20, 5, (300, 2400)), 1), (.60, pisoton(.25, 4), .7))
    @suena('planta', 'golpe_')
    def _(): return PON(.55, (0, conte(1.0, 3), 1), (.04, aros(.42, 480, 760, .6), .8))
    @suena('toma', 'habito')
    def _(): return PON(.35, (0, zum(.14, 700, 1900, .6), 1), (.10, ef.golpe_seco(480, 300, .035, .6, 3000)*.45, 1), (.11, cubo(.5, 5), .6))
    # ---------------- la pelea
    @suena('conjuro1', 'esfuerzo')
    def _(): return PON(.34, (0, z.palabra((('ia', 1.25), ('a', 1.05)), .11, .95, 4), 1))
    @suena('conjuro2', 'voz')
    def _(): return PON(.80, (0, z.palabra((('nu', .95), ('la', 1.02), ('mi', 1.12)), .125, .75, 5, .25), 1), (.40, z.dice(.26, [(0, 1.15), (.2, 1.55), (1, 1.05)], [(0, 'i'), (.3, 'a'), (1, 'a')], v=1.0, sem=8, sopla=.8), 1), (.02, aros(.45, 520, 980, .7), .6))
    @suena('conjuro3', 'rugido')
    def _(): return PON(1.75, (0, z.palabra((('mo', .74), ('ra', .78), ('ne', .82), ('mu', .78), ('ra', .88), ('li', .96), ('na', 1.02)), .145, .9, 5, .45), 1), (1.06, z.dice(.50, [(0, 1.15), (.14, 1.72), (.7, 1.62), (1, 1.1)], [(0, 'i'), (.25, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.7, .85), (1, 0)), v=1.15, sem=9, sopla=.7, ronco=z.ro + .25), 1), (0, aros(1.12, 360, 1300, 1.0, 6), .7), (1.08, retarda(z.dice(.42, [(0, .60), (.2, .84), (1, .55)], [(0, 'a'), (1, 'a')], v=.6, sem=12), .03), .7))
    @suena('teletransporte', 'esfuerzo')
    def _(): return PON(.85, (0, zum(.20, 400, 3600, .9, sem=4), 1), (.12, puf(.6, 5), .8), (.14, estrellitas(6, .6, 5, .03, base='A5'), .7), (.36, zum(.16, 3400, 600, .8, sem=6), 1), (.44, z.prr(.18, 1.2, .5, 8), 1))
    @suena('esfuerzo1', 'esfuerzo')
    def _(): return PON(.24, (0, z.dice(.17, [(0, 1.0), (.2, 1.28), (1, .84)], [(0, 'e'), (1, 'a')], sopla=1.0, v=.85, sem=4), 1))
    @suena('esfuerzo2', 'esfuerzo')
    def _(): return PON(.40, (0, z.dice(.30, [(0, .95), (.25, 1.48), (1, .84)], [(0, 'i'), (.3, 'a'), (1, 'a')], sopla=.8, v=1.0, sem=6, ronco=z.ro + .3), 1), (.01, z.bufa(.18, .35, 5), 1))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, 1.0), (.25, 1.16), (.5, .94), (.75, 1.08), (1, .80)], [(0, 'u'), (.3, 'o'), (.6, 'u'), (1, 'm')], ASR(.1, .3), v=.7, sem=5, aire=.3), 1), (.1, tin(2100, 6, .3, 4, .7), .5))
    @suena('cae', 'golpe_')
    def _(): return PON(1.10, (0, z.miau(.40, 1.20, .7, 5, 'u'), .8), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), (.62, conte(1.0, 5), 1), (.80, conte(.5, 6), 1), (.66, aros(.40, 700, 260, .7), .8))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(.95, (0, z.dice(.34, [(0, .78), (.5, .92), (1, .64)], [(0, 'u'), (1, 'm')], v=.85, sem=5), 1), (.46, tela(.26, 4, (500, 3600))*.9, 1), (.60, zum(.14, 700, 1900, .6), 1), (.70, cubo(.7, 4), .7))
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['grunido', .08], ['bastonazo', .50], ['bastonazo', .94], ['enojo', 1.24]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['ronroneo', .42]], 'Saludo': [['hola', .28]],
    'Orgullo': [['orgullo', 1.42], ['destello', 1.62]], 'Se_lame': [['lame', .60]], 'Estudia': [['libro', .42]], 'Chispita': [['chispita', .40]], 'Loto': [['loto', .50]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]],
    'Se_sienta': [['flota', .22]], 'Se_para': [['baja', .05]], 'Victoria': [['victoria', .34]], 'Baile': [['baile', 0.0]], 'Planta': [['planta', .24]], 'Recoge': [['toma', .16]],
    'Ataque1': [['conjuro1', .20, .25]], 'Ataque2': [['conjuro1', .20, .25]], 'Ataque3': [['esfuerzo2', .24, .65]], 'Zarpazo1': [['esfuerzo1', .08, .35]], 'Zarpazo2': [['esfuerzo1', .08, .35]],
    'Bola_de_fuego': [['conjuro2', .10]], 'Muro_de_llamas': [['conjuro2', .10]], 'Dardo_de_fuego': [['conjuro1', .02]], 'Columna_de_fuego': [['conjuro2', .52]], 'Meteoro': [['conjuro3', .30]],
    'Lanza_de_hielo': [['conjuro2', .10]], 'Nova_helada': [['esfuerzo2', .12]], 'Fragmentos_de_hielo': [['conjuro1', .04]], 'Prision_de_hielo': [['conjuro2', .52]], 'Ventisca': [['conjuro3', .30]],
    'Chispa': [['conjuro1', .02]], 'Teletransporte': [['teletransporte', .06]], 'Descarga': [['conjuro2', .10]], 'Campo_estatico': [['conjuro2', .52]], 'Tormenta_electrica': [['conjuro3', .30]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['levanta', .10]]}

if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
