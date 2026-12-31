"""La voz y los ruiditos de los Angora clérigos, y lo que suena en sus milagros: ang_*.ogg (él y los milagros) y anga_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/angora2_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final; angora2_juego.py lo guarda en datos.json). Voz de gato blanco: limpia y con mucho aire. Su instrumento es la lámpara:
vidrios que se tocan, afinados en La mayor, y cada vez que hay una pluma de por medio suena lo mismo, bajito: seis campanitas que bajan meciéndose. El coro y varias voces parten de las del
Angora anterior (angora_sonidos.py, en cuenta-b).
"""
import json, math, os, sys
from mau_sonidos import *
from sinte import coro, pandero
from raton_ladron_sonidos import resorte
J.clear()
NOTA = lambda n: frec(nota(n))
def celesta(ns, cada=.07, v=1.0, seg=.95): return suma(*[(i*cada, campanita(NOTA(n), seg)*.24, 1 - .035*i) for i, n in enumerate(ns) if n])*v
def angeles(ns, seg, v=1.0, entra=0.0):
    """El coro: cada nota entra un poquito después de la anterior."""
    return suma(*[(i*entra, coro(NOTA(n), seg - i*entra, .7)*.24, 1) for i, n in enumerate(ns)])*v
def fuego(v=1.0, sem=3): r = np.random.default_rng(sem); return ef.mix(paso_banda(ruido(N_(.16), sem), 1200, 5400)*env(N_(.16), .03, .12)*.16, *[tin(NOTA(n)*r.uniform(.996, 1.004), 10 + 3*q, .55, sem + q, .20) for q, n in enumerate(('E6', 'A6', 'C#7'))])*v          # un tulipán de vidrio que se abre
def apagon(v=1.0, sem=3): n = N_(.30); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem + 1), 2600, 5200)*np.sin(math.pi*u)*.07, tin(NOTA('A6'), 12, .25, sem, .22), np.concatenate([np.zeros(N_(.07)), tin(NOTA('E6'), 12, .30, sem + 1, .22)]))*v          # y uno que se cierra
def aletazo(v=1.0, sem=2, seg=.34):
    """Un ala grande que empuja el aire: el golpe sordo y las plumas que se rozan."""
    n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(ef.soplido(seg, 110, 420, 1.3, .38, sem)*1.5, paso_banda(ruido(n, sem + 3), 900, 3400)*np.sin(math.pi*u**.8)**2*.16)*v
def cotorreo(seg=.6, f=1.0, v=1.0, sem=4, z=None):
    """Lo que hacen los gatos cuando miran un pájaro: ek-ek-ek-ek, con los dientes."""
    r = np.random.default_rng(sem); k = int(seg*11.5); return suma(*[(i/11.5 + r.uniform(-.006, .006), ef.mix(z.dice(.062, [(0, f*1.75), (.4, f*2.05), (1, f*1.6)], [(0, 'e'), (1, 'i')], ((0, 0), (.08, 1), (.5, .7), (1, 0)), v=.55, sem=sem + i, aire=.35), ef.golpe_seco(2100, 1500, .010, .8, 6800)*.13), .65 + .35*math.sin(math.pi*(i + .5)/k)) for i in range(k)])*v
def halcon(v=1.0, sem=4, seg=.62, f=2950):
    """El grito del halcón: una nota rasposa que baja, y la cola."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; g = f*np.interp(u, [0, .06, .30, 1], [.80, 1.06, 1.0, .72])*(1 + .012*np.sin(TAU*31*t)); ph = TAU*np.cumsum(g)/SR; x = np.sin(ph) + .55*np.sin(2*ph + .3) + .30*np.sin(3*ph + 1.1); x *= .75 + .25*np.sin(TAU*62*t + 2*np.sin(TAU*5*t))
    return (x*.16 + paso_banda(ruido(n, sem), 2200, 7000)*.10)*np.interp(u, [0, .04, .35, .8, 1], [0, 1, .85, .35, 0])*v
def sala(x, v=.22): return ef.mix(x, ef.sala(x, .9, 1.0, .5)[:len(x) + N_(.7)]*v) if hasattr(ef, 'sala') else x
def FUE(seg, *c):
    """Como PON, para lo grande: aprieta los golpes, así el coro y las campanas no quedan debajo del trueno."""
    x = PON(seg, *c); return np.tanh(2.3*x)/math.tanh(2.3*.85)*.85
PLUMA = ('E6', 'C#6', 'B5', 'A5', 'F#5', 'E5')                                                                          # las seis campanitas de la pluma

class Angel(Mau):
    def canta(s, silabas, v=1.0, sem=5, eco=.22):
        """Sílabas cantadas de verdad: [(vocal, nota, cuánto dura)]. Con la sala de una capilla."""
        t, L = 0.0, []
        for i, (l, n, d) in enumerate(silabas): f = NOTA(n)/s.f; L.append((t, s.dice(d*1.06, [(0, f*.965), (min(.3, .035/d), f), (1, f*.995)], [(0, l[0]), (.25, l[-1]), (1, l[-1])], ASR(min(.25, .03/d), .22), v=v, sem=sem + i, vib=.013, vib_hz=5.7), 1)); t += d
        return sala(suma(*L), eco)
    def murmura(s, seg, v=1.0, sem=4):
        """Reza para adentro: casi puro aire."""
        r = np.random.default_rng(sem); t, L, i = 0.0, [], 0
        while t < seg - .12: d = r.uniform(.10, .17); q = r.choice([.86, .90, .96, 1.0]); L.append((t, s.dice(d*.95, [(0, q), (1, q*.97)], [(0, r.choice(list('mnu'))), (.5, r.choice(list('aeou'))), (1, 'm')], ASR(.2, .3), v=.55, sem=sem + i, aire=.75), 1)); t += d; i += 1
        return suma(*L)*v
EL_, ELLA_ = Angel('ang_', 218, .97, .045, .22), Angel('anga_', 366, .81, .025, .26)
A3, A4 = ('A4', 'C#5', 'E5'), ('A4', 'C#5', 'E5', 'A5')

def los_dos(z):
    hembra = z is ELLA_; P = z.p; oct_ = 1 if hembra else 0; q8 = lambda *ns: tuple(n[:-1] + str(int(n[-1]) + oct_) if n else n for n in ns)
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')                                                                                             # .24 la bendición, muy serio; .80 la zarpa que saluda
    def _(): return PON(1.55, (0, z.hm(.30, .62, 4, (.92, .98, .88)), 1), (.50, z.trino(.26, 1.05, .85, 3), 1), (.72, z.miau(.42, 1.26, .95, 5, 'i'), 1), (.76, celesta(('A5', 'C#6', 'E6'), .06, .45), 1))
    @suena('risa', 'voz')                                                                                             # .18 se aguanta; .80 no aguanta más
    def _():
        pf = lambda s: ef.mix(paso_banda(ruido(N_(.085), s), 420, 3000)*env(N_(.085), .006, .06)*.55, z.dice(.07, [(0, 1.5), (1, 1.7)], [(0, 'm'), (1, 'm')], v=.7, sem=s))
        return PON(2.55, (.02, pf(3), .8), (.19, pf(4), .9), (.35, pf(5), 1), *[(.60 + .1786*i, z.ja((1.24, 1.18, 1.10, 1.26, 1.16, 1.06, 1.0)[i], (.9, 1, .95, 1, .92, .82, .7)[i], 6 + i, 'iaaiaaa'[i]), 1) for i in range(7)], (1.86, z.dice(.40, [(0, 1.42), (.3, 1.50), (1, .92)], [(0, 'a'), (1, 'u')], aire=.6, v=.5, sem=15), 1), (2.24, z.ja(.98, .4, 17, 'i', .10), 1))
    @suena('pisoton', 'golpe_')                                                                                       # .46
    def _(): return PON(.40, (0, pisoton(.62, 3), 1), (.02, tela(.16, 4, (300, 2400))*.6, 1), (.02, tin(1760, 12, .30, 3, .35), 1))
    @suena('bufa', 'voz')                                                                                             # .76: se le para todo el pelo
    def _(): return PON(.80, (0, z.bufa(.54, 1.15, 5), 1), (.03, z.miau(.46, 1.36, .62, 5, 'a', ronco=.55), 1), (.01, paso_banda(ruido(N_(.12), 6), 2400, 8000)*env(N_(.12), .002, .10)*.4, 1))
    @suena('uy', 'voz')                                                                                               # 1.54: se dio cuenta
    def _(): return PON(.35, (0, z.dice(.20, [(0, 1.10), (.5, 1.22), (1, 1.72)], [(0, 'm'), (.4, 'i'), (1, 'i')], ASR(.1, .3), v=.75, sem=5), 1))
    @suena('alisa', 'habito')                                                                                         # 1.96 se aplasta la melena; 2.34 y 2.56, el tic
    def _(): tic = ef.mix(ef.golpe_seco(1700, 1250, .012, .9, 6400)*.5, resorte(.32)); return PON(1.0, (0, tela(.32, 4, (700, 4200))*1.0, 1), (.38, tic, 1), (.60, tic, .85))
    @suena('triste', 'voz')                                                                                           # .82
    def _():
        moquea = lambda s, v: paso_banda(ruido(N_(.11), s), 1700, 6200)*env(N_(.11), .035, .05)*.32*v
        return PON(2.55, (0, z.miau(.98, 1.08, .75, 7, 'u', vib=.030, vib_hz=5.1), 1), (1.13, moquea(3, 1), 1), (1.27, moquea(4, .8), 1), (1.55, z.dice(.62, [(0, .98), (.4, .94), (1, .62)], [(0, 'i'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1), (.25, celesta(('A5', None, 'G#5', None, 'F#5', None, 'E5'), .19, .30, 1.2), 1))
    @suena('susto', 'voz')                                                                                            # .04
    def _(): return PON(.90, (0, habla(.21, [(0, z.f*1.3), (.22, z.f*2.7), (1, z.f*2.1)], [(0, 'm'), (.15, 'i'), (.5, 'i'), (1, 'a')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.12, aire=.2, talla=z.ta*1.12, sem=4, v=1.1), 1), (.06, z.bufa(.36, .7, 3), .8), (.04, celesta(('E6', 'A6', 'E6', 'C#6', 'A5'), .055, .55, .7), 1))
    @suena('ronroneo', 'habito')                                                                                      # .56
    def _(): return PON(2.75, (0, ronroneo(2.6, 1.0, 9 if hembra else 8), 1), (.42, z.trino(.26, .92, .34, 5), 1), (1.55, z.trino(.26, 1.02, .34, 7), 1))
    @suena('orgullo', 'habito')                                                                                       # .36 la pose; 1.46 abre un ojo
    def _(): return PON(2.55, (0, angeles(q8('A3', 'E4', 'A4', 'C#5') if not hembra else ('A4', 'C#5', 'E5', 'A5'), 1.7, 1.0, .09), 1), (.06, celesta(('A5', 'E6'), .10, .5, 1.3), 1), (1.09, tin(3520, 7, .75, 2, .6), 1), (1.20, z.hm(.13, .5, 5, (1.1, 1.3, 1.2)), 1), (1.70, z.hm(.30, .62, 6, (.95, 1.12, .92)), 1))
    @suena('victoria', 'voz')                                                                                         # .28: al cielo; .78 y 1.16 aletea
    def _(): return PON(1.95, (0, z.trino(.30, 1.15, .9, 4, 1.7), 1), (.10, z.canta((('ia', q8('E4')[0] if not hembra else 'E5', .16), ('a', 'A4' if not hembra else 'A5', .62)), .95, 6), 1), (.08, celesta(('A5', 'C#6', 'E6', 'A6', 'C#7'), .065, .8), 1), (.12, angeles(A4, 1.2, .7, .05), 1), *[(t, aletazo(.75, 3 + i), 1) for i, t in enumerate((.12, .50, .88))])
    @suena('baile', 'habito')                                                                                         # 0.0: ocho tiempos de .25; la melodía sube con las alas y baja con ellas
    def _():
        C = .25; me = ('A4', 'C#5', 'E5', 'F#5', 'E5', 'C#5', 'B4', 'E5'); L = [(C*i, campanita(NOTA(q8(n)[0] if hembra else n)*2, .8)*.24, 1) for i, n in enumerate(me)] + [(C*i + C/2, tin(NOTA(n), 11, .30, 3 + i, .16), .8) for i, n in enumerate(('E6', 'A6', 'C#7', 'A6', 'E6', 'A6', 'B6', 'A6'))]
        return PON(2.0, *L, (0, tarareo((('A4', 1), ('C#5', .9), ('F#5', 1), ('E5', .9)) if hembra else (('A3', 1), ('C#4', .9), ('F#4', 1), ('E4', .9)), .5, .42), 1), *[(.5*i, ef.golpe_seco(150, 70, .10, .7, 1500)*.50, .8) for i in range(4)], *[(.5*i + .25, pandero(.35, 4 + i) if False else tela(.12, 4 + i, (700, 4200))*.55, .7) for i in range(4)], *[(t, aletazo(.45, 5 + i, .30), 1) for i, t in enumerate((.30, 1.30))])
    @suena('alas', 'habito')                                                                                          # las alas se abren de golpe
    def _(): return PON(.62, (0, aletazo(1.2, 4, .46), 1), (.03, zum(.34, 420, 2600, .45, .8, .4, 4), 1), (.10, celesta(('A5', 'E6'), .06, .25, .5), 1))
    @suena('peina', 'habito')                                                                                         # .62: tres pasadas (0, .90, 1.80), el soplido (2.70) y las palmaditas (3.05)
    def _():
        pas = lambda s: ef.mix(paso_banda(ruido(N_(.46), s), 1800, 7200)*np.sin(math.pi*np.linspace(0, 1, N_(.46))**.7)*(.75 + .25*np.sin(TAU*38*np.arange(N_(.46))/SR))*.20, tela(.40, s + 2, (500, 2600))*.35)
        return PON(3.75, *[(.90*i, pas(3 + i), 1) for i in range(3)], (.10, tarareo((('A4', 1), ('C#5', 1), ('B4', 1), ('A4', 1.5)) if hembra else (('A3', 1), ('C#4', 1), ('B3', 1), ('A3', 1.5)), .52, .50), 1), *[(.90*i + .34, celesta(('E6', 'A6')[i % 2:][:1], .1, .35, .5), .8) for i in range(3)], (2.70, paso_banda(ruido(N_(.26), 4), 700, 3800)*np.sin(math.pi*np.linspace(0, 1, N_(.26))**.6)*.30, 1), (3.05, z.hm(.30, .6, 6, (1.0, 1.22, 1.05)), 1), *[(3.10 + .12*i, tela(.08, 5 + i, (400, 2600))*.6, .8) for i in range(3)])
    @suena('polilla', 'habito')                                                                                       # .16: sale de la lámpara; cada curva que da es una nota de vidrio
    def _():
        n = N_(2.25); t = np.arange(n)/SR; al = paso_banda(ruido(n, 4), 900, 3600)*np.abs(np.sin(TAU*9*t))**3*(.6 + .4*np.sin(TAU*.8*t + 1))*np.interp(t, [0, .2, 2.0, 2.25], [0, 1, .8, 0])*.13
        return PON(2.45, (0, al, 1), (0, tin(NOTA('A6'), 7, .7, 3, .4), .8), *[(q, campanita(NOTA(m), .8)*.18, v) for q, m, v in ((.20, 'E6', .8), (.58, 'A6', .9), (.98, 'C#7', .9), (1.38, 'B6', .8), (1.78, 'A6', .8), (2.18, 'E7', 1))], (1.05, z.hm(.22, .4, 5, (1.0, 1.25, 1.35)), 1))
    @suena('vuelve', 'habito')                                                                                        # la polilla se va, ofendida, a su lámpara
    def _(): n = N_(.90); t = np.arange(n)/SR; return PON(1.25, (0, paso_banda(ruido(n, 6), 900, 3800)*np.abs(np.sin(TAU*12*t))**3*np.interp(t, [0, .1, .7, .9], [0, 1, .7, 0])*.12, 1), (.08, celesta(('E7', 'C#7', 'B6', 'A6', 'E6'), .13, .45, .6), 1), (.92, tin(NOTA('A6'), 8, .5, 5, .4), 1))
    @suena('vueltas', 'habito')                                                                                       # .56: toma impulso, dos vueltas (.30 a 1.30), y el mundo que sigue girando
    def _(): return PON(3.30, (.02, tela(.30, 4, (300, 2400))*.8, 1), *[(.28 + .30*i, ef.mix(ef.soplido(.42, 160, 900, 1.2, .36, 3 + i)*1.0, tela(.36, 5 + i, (500, 3400))*.6), (.9, 1, .9, .7)[i]) for i in range(4)], (.26, celesta(('A5', 'B5', 'C#6', 'E6', 'F#6', 'A6', 'B6', 'C#7'), .12, .55, .9), 1), (1.36, z.dice(.70, [(0, 1.25), (.3, 1.05), (.6, 1.20), (1, .92)], [(0, 'u'), (.5, 'o'), (1, 'u')], ASR(.1, .3), v=.6, sem=5, vib=.05, vib_hz=5), 1), *[(2.34 + .15*i, z.ja((1.20, 1.28, 1.16, 1.08)[i], (.7, .8, .65, .5)[i], 6 + i, 'iiii'[i]), 1) for i in range(4)])
    # ---------------- cuando cree que nadie lo ve
    @suena('lame', 'habito')                                                                                          # .58
    def _(): return PON(3.10, *[(t, lamida(.8, 3 + i), 1) for i, t in enumerate((.02, .37, .72))], *[(t, tela(.18, 5 + i, (400, 2600))*.5, 1) for i, t in enumerate((1.12, 1.34, 1.56, 1.78))], (2.18, z.hm(.40, .5, 6, (.95, .9, .9)), 1), (2.68, ef.mix(glup(.6, 4, 1), ef.golpe_seco(900, 1500, .02, .4, 4200)*.25), 1), (2.84, z.hm(.16, .7, 7, (.92, 1.0, .9)), 1))
    @suena('pluma', 'habito')                                                                                         # .05: baja meciéndose
    def _(): return PON(1.95, *[(t, campanita(NOTA(n), 1.1)*.24, v) for t, n, v in zip((0, .20, .52, .74, 1.06, 1.30), PLUMA, (1, .85, .95, .8, .9, .75))], (0, paso_banda(ruido(N_(1.4), 4), 3200, 8200)*np.abs(np.sin(math.pi*np.linspace(0, 3, N_(1.4))))**2*.035, 1))
    @suena('acecha', 'habito')                                                                                        # el cotorreo
    def _(): return PON(.72, (0, cotorreo(.62, 1.0, 1.0, 4, z), 1))
    @suena('zarpa', 'habito')
    def _(): return PON(.36, (0, zum(.17, 480, 2800, .9, sem=4), 1), (.05, pluma(.24, .8, 5), 1))
    @suena('nariz', 'habito')                                                                                         # se le para en la nariz
    def _(): return PON(.62, (0, celesta(('A6',), .1, .8, .6), 1), (.10, z.dice(.32, [(0, 1.2), (.5, 1.25), (1, 1.7)], [(0, 'm'), (.7, 'm'), (1, 'i')], ASR(.15, .3), v=.75, sem=5), 1))
    @suena('achis', 'voz')                                                                                            # 4.30: aah… aaaah… (.50 después) ¡chís!
    def _():
        aa = lambda d, f0, f1, v, s: z.dice(d, [(0, f0), (1, f1)], [(0, 'a'), (1, 'a')], ((0, 0), (.5, .8), (1, 1)), v=v, sem=s, aire=.85)
        chis = ef.mix(paso_banda(ruido(N_(.22), 5), 1900, 8200)*env(N_(.22), .002, .19)*.85, z.dice(.17, [(0, 1.7), (.25, 2.3), (1, 1.1)], [(0, 'i'), (1, 'i')], ((0, 0), (.04, 1), (.4, .6), (1, 0)), v=1.0, sem=6, sopla=1.0))
        return PON(1.35, (0, aa(.17, 1.0, 1.22, .5, 3), 1), (.23, aa(.22, 1.12, 1.50, .7, 4), 1), (.50, chis, 1), (.56, celesta(('E6', 'B5', 'C#6', 'A5', 'F#5'), .06, .45, .6), 1), (.92, z.hm(.26, .5, 8, (1.05, .95, .85)), 1))
    @suena('guarda', 'habito')                                                                                        # 5.86 le cae en la palma; 6.50 se la guarda
    def _(): return PON(1.15, (0, celesta(('E6', 'A6'), .09, .8, .8), 1), (.12, z.hm(.44, .8, 5, (1.05, 1.32, 1.1)), 1), (.64, tela(.24, 5, (500, 3600))*.9, 1), (.86, z.hm(.13, .5, 6, (.95, 1.0, .92)), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(1.80, (0, z.dice(1.16, [(0, .82), (.3, 1.18), (.62, 1.30), (.85, 1.95), (1, .95)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .5), (1, 0)), aire=.6, v=.72, sem=5, vib=.012, vib_hz=8), 1), (1.36, glup(.55, 4, 2), .8))
    @suena('sacude', 'habito')                                                                                        # 2.28: se sacude entero
    def _(): n = N_(.62); t = np.arange(n)/SR; return PON(.95, (0, paso_banda(ruido(n, 4), 900, 5200)*(.30 + .70*np.abs(np.sin(math.pi*13.2*t)))*np.sin(math.pi*np.linspace(0, 1, n))**.6*.42, 1), (.05, suma(*[(i/13.2, ef.golpe_seco(330, 210, .022, .7, 2600)*.22, 1) for i in range(7)]), 1), (.66, z.hm(.20, .6, 6, (1.0, 1.1, .95)), 1))
    @suena('sienta', 'habito')                                                                                        # .36; .84 toca el suelo
    def _(): return PON(.90, (0, tela(.34, 5, (300, 2600)), 1), (.47, ef.mix(pisoton(.24, 4), tela(.18, 6, (300, 2200))*.8), 1), (.62, z.hm(.20, .45, 5, (.9, .95, .85)), 1))
    @suena('para', 'habito')
    def _(): return PON(.62, (0, tela(.28, 5, (400, 3200)), 1), (.34, pisoton(.16, 4), 1))
    @suena('duerme', 'habito')                                                                                        # cada vuelta de 4.0: dos respiraciones
    def _():
        def sopla_(a, d, f0, f1, s): n = N_(d); u = np.linspace(0, 1, n); return (paso_banda(ruido(n, s), f0, f1)*.30 + np.sin(TAU*np.cumsum(z.f*(.50 + .10*u))/SR)*np.abs(np.sin(math.pi*19*u*d))*.05)*np.sin(math.pi*u**.8)*a
        return PON(3.75, (.10, sopla_(1.0, .80, 350, 1700, 4), 1), (1.05, sopla_(.8, .75, 700, 3000, 5), 1), (2.10, sopla_(1.0, .80, 350, 1700, 6), 1), (3.02, sopla_(.75, .55, 700, 3000, 7), 1), (3.10, z.dice(.26, [(0, 1.5), (1, 1.75)], [(0, 'm'), (1, 'm')], v=.30, sem=8), 1))
    @suena('medita', 'habito')                                                                                        # como si hubiera estado despierto todo el rato
    def _(): return PON(.75, (0, z.dice(.62, [(0, .80), (.1, .75), (1, .75)], [(0, 'o'), (.45, 'm'), (1, 'm')], ASR(.12, .35), v=.8, sem=5, vib=.01, vib_hz=5), 1))
    # ---------------- la pelea
    @suena('canto1', 'esfuerzo')                                                                                      # una nota
    def _(): return PON(.50, (0, z.canta((('la', 'E5' if hembra else 'E4', .24),), .95, 4, .18), 1))
    @suena('canto2', 'voz')                                                                                           # tres: a-le-lu
    def _(): return PON(1.00, (0, z.canta((('a', 'A4', .15), ('le', 'C#5', .15), ('lu', 'E5', .34)) if hembra else (('a', 'A3', .15), ('le', 'C#4', .15), ('lu', 'E4', .34)), .85, 5, .25), 1))
    @suena('canto3', 'rugido')                                                                                        # la grande, y el coro le contesta
    def _(): return PON(2.05, (0, z.canta((('a', 'E5', .18), ('a', 'A5', .95)) if hembra else (('a', 'E4', .18), ('a', 'A4', .95)), 1.05, 6, .30), 1), (.20, angeles(A3 if not hembra else A4, 1.45, .8, .06), 1))
    @suena('murmura', 'habito')                                                                                       # reza bajito
    def _(): return PON(.95, (0, z.murmura(.85, 1.0, 4), 1))
    @suena('conjuro1', 'esfuerzo')                                                                                    # las palabras de los hechizos las dice como quien dicta
    def _(): return PON(.36, (0, z.palabra((('ni', 1.30), ('a', 1.12)), .11, .95, 4), 1))
    @suena('conjuro2', 'voz')
    def _(): return PON(.85, (0, z.palabra((('mi', 1.05), ('ra', 1.12), ('le', 1.22)), .12, .75, 5, .22), 1), (.38, z.dice(.30, [(0, 1.25), (.2, 1.72), (1, 1.15)], [(0, 'i'), (.3, 'a'), (1, 'a')], v=1.0, sem=8, sopla=.7), 1))
    @suena('conjuro3', 'rugido')
    def _(): return PON(1.75, (0, z.palabra((('no', .84), ('le', .88), ('mu', .92), ('na', .98), ('lu', 1.06), ('ne', 1.14), ('a', 1.22)), .145, .9, 5, .42), 1), (1.05, z.dice(.52, [(0, 1.25), (.14, 1.95), (.7, 1.82), (1, 1.2)], [(0, 'i'), (.25, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.7, .85), (1, 0)), v=1.1, sem=9, sopla=.6), 1))
    @suena('salta', 'esfuerzo')                                                                                       # el teletransporte y el salto atrás
    def _(): return PON(.62, (0, z.trino(.22, 1.25, 1.0, 4, 1.6), 1), (.02, zum(.34, 500, 2600, .7), 1))
    @suena('tiro1', 'esfuerzo')
    def _(): return PON(.24, (0, z.dice(.15, [(0, 1.10), (.3, 1.42), (1, 1.0)], [(0, 'i'), (1, 'a')], sopla=.7, v=.85, sem=4), 1))
    @suena('tiro2', 'esfuerzo')
    def _(): return PON(.40, (0, z.dice(.28, [(0, 1.0), (.25, 1.60), (1, .95)], [(0, 'i'), (.3, 'a'), (1, 'a')], sopla=.7, v=1.0, sem=6, ronco=.2), 1), (.01, z.bufa(.15, .28, 5), 1))
    @suena('llama', 'voz')                                                                                            # llama a los suyos
    def _(): return PON(.85, (0, z.trino(.26, 1.15, .85, 5, 1.6), 1), (.30, z.canta((('ia', 'A4', .16), ('a', 'E5', .30)) if hembra else (('ia', 'A3', .16), ('a', 'E4', .30)), 1.0, 8, .2), 1))
    @suena('mareo', 'voz')
    def _(): return PON(1.05, (0, z.dice(.84, [(0, 1.1), (.25, 1.30), (.5, 1.02), (.75, 1.20), (1, .86)], [(0, 'u'), (.3, 'i'), (.6, 'u'), (1, 'm')], ASR(.1, .3), v=.7, sem=5, aire=.3, vib=.04, vib_hz=8), 1), (.05, celesta(('A5', 'G#5', 'A5', 'G#5'), .20, .35, .5), 1))
    @suena('cae', 'golpe_')                                                                                           # .06; el arma .40, él .56
    def _(): return PON(1.20, (0, z.miau(.42, 1.30, .7, 5, 'u'), .8), (.36, palo(.7, 4), 1), (.50, pisoton(.42, 4), 1), (.52, tela(.26, 4, (300, 2600))*1.3, 1), (.66, palo(.4, 6), 1), (.70, apagon(.5, 5), 1))
    @suena('levanta', 'esfuerzo')                                                                                     # .10
    def _(): return PON(1.05, (0, z.dice(.34, [(0, .90), (.5, 1.06), (1, .74)], [(0, 'u'), (1, 'm')], v=.85, sem=5), 1), (.36, palo(.5, 4), .8), (.56, tela(.36, 4, (600, 4200))*.8, 1), (.60, celesta(('E5', 'A5'), .10, .35, .6), 1))
    # ---------------- la gracia de cada clase
    @suena('se_apaga', 'habito')                                                                                      # 1.33: se le apaga una vela, y abre un ojo
    def _(): return PON(.72, (0, apagon(1.0, 4), 1), (.28, z.dice(.26, [(0, 1.0), (.5, 1.05), (1, 1.42)], [(0, 'm'), (1, 'm')], ASR(.15, .3), v=1.0, sem=5), 1))
    @suena('suspira', 'habito')                                                                                       # 2.16
    def _(): return PON(.60, (0, z.dice(.50, [(0, 1.10), (1, .72)], [(0, 'a'), (1, 'u')], ((0, 0), (.2, .8), (1, 0)), aire=1.1, v=.55, sem=6), 1))
    @suena('le_pide', 'habito')                                                                                       # 2.74: la llamita que le presta la estrella
    def _(): return PON(.60, (0, celesta(('C#6', 'E6'), .06, .7, .7), 1), (.03, fuego(1.0, 4), 1))
    @suena('la_sopla', 'habito')                                                                                      # 3.40; llega a su lugar a los 3.92
    def _(): return PON(1.05, (0, paso_banda(ruido(N_(.26), 4), 700, 3800)*np.sin(math.pi*np.linspace(0, 1, N_(.26))**.6)*.34, 1), (.10, celesta(('A5', 'B5', 'C#6', 'E6'), .10, .45, .6), 1), (.52, fuego(1.1, 5), 1), (.53, celesta(('A6',), .1, .8, .7), 1))
    @suena('quema', 'voz')                                                                                            # 4.36: ¡ay, ay, ay!
    def _(): return PON(.70, *[(.13*i, z.dice(.10, [(0, 1.55 - .08*i), (1, 1.9 - .10*i)], [(0, 'a'), (1, 'i')], ASR(.1, .3), v=.75 - .14*i, sem=5 + i, sopla=.6), 1) for i in range(4)])
    @suena('escribe', 'habito')                                                                                       # 1.00 a 2.44: la pluma dibuja, y cada trazo es una nota
    def _():
        n = N_(1.42); t = np.arange(n)/SR; g = np.interp(t % .24, [0, .02, .17, .24], [0, 1, .7, 0]); return PON(1.85, (0, paso_banda(ruido(n, 4), 2100, 6400)*g*.26, 1), *[(.02 + .1183*i, campanita(NOTA(m), .7)*.20, .8) for i, m in enumerate(('A5', 'C#6', 'E6', 'F#6', 'E6', 'C#6', 'B5', 'D6', 'F#6', 'E6', 'C#6', 'A5'))])
    @suena('pez', 'habito')                                                                                           # 2.62 el ojo; 3.00 se va nadando; 4.62 le pasa por la nariz
    def _(): return PON(2.35, (0, celesta(('A6',), .1, .8, .7), 1), (.36, ef.mix(ef.burbujas(.35, 7, 520, 1700, 4)*.55, zum(.24, 500, 2400, .5, sem=4)), 1), *[(.72 + .26*i, ef.burbujas(.12, 3, 600 + 90*i, 1700, 6 + i)*.34, 1) for i in range(5)], (.70, celesta(('A5', 'C#6', 'E6', 'A6', 'G#6', 'E6', 'C#6'), .17, .38, .7), 1), (1.94, zum(.24, 1800, 700, .4, sem=6), 1))
    @suena('nam', 'voz')                                                                                              # 5.17: ¡ñam!
    def _(): return PON(.80, (0, z.dice(.13, [(0, 1.3), (.4, 1.75), (1, 1.2)], [(0, 'i'), (.5, 'a'), (1, 'm')], ASR(.08, .25), v=1.0, sem=5), 1), (.05, ef.golpe_seco(1100, 620, .03, .9, 5200)*.5, 1), (.08, celesta(('E6', 'C#6', 'A5'), .04, .5, .5), 1), *[(.24 + .19*i, glup(.35, 5 + i, 1), 1) for i in range(3)])
    @suena('hipo', 'voz')                                                                                             # 5.98: hipo de luz
    def _(): return PON(.60, (0, z.dice(.11, [(0, 1.3), (.5, 2.1), (1, 2.4)], [(0, 'i'), (1, 'i')], ((0, 0), (.1, 1), (.6, .7), (1, 0)), v=.9, sem=5, aire=.3), 1), (.04, celesta(('A6', 'E6'), .13, .7, .5), 1))
    @suena('silbido', 'voz')                                                                                          # .54: llama a su halcón
    def _():
        n = N_(.52); u = np.linspace(0, 1, n); f = np.interp(u, [0, .16, .34, .38, .42, .80, 1], [NOTA('A5'), NOTA('E6'), NOTA('E6'), NOTA('C#6'), NOTA('C#6'), NOTA('A6'), NOTA('A6')*1.01]); return PON(.95, (0, sala(np.sin(TAU*np.cumsum(f)/SR)*np.interp(u, [0, .04, .30, .36, .42, .88, 1], [0, 1, .85, .15, 1, .8, 0])*.42 + paso_banda(ruido(n, 4), 1500, 5600)*np.sin(math.pi*u)*.035, .30), 1))
    @suena('llega', 'habito')                                                                                         # 1.00: su halcón viene de atrás; frena a aletazos y se posa a los 2.10
    def _(): return PON(1.55, (0, sala(halcon(.65, 4), .35), 1), *[(.62 + .105*i, aletazo(.45 + .11*i, 3 + i, .20), 1) for i in range(5)], (1.10, ef.mix(ef.golpe_seco(360, 200, .05, .7, 2600)*.5, tela(.10, 6, (500, 3200))*.6), 1), (1.12, tin(3100, 14, .30, 3, .35), 1))
    @suena('mimo', 'habito')                                                                                          # 3.00: frente con frente
    def _(): return PON(1.05, (0, z.trino(.30, 1.0, .7, 5, 1.35), 1), (.34, halcon(.22, 6, .12, 2500), 1), (.50, halcon(.18, 7, .11, 2650), 1), (.20, ronroneo(.80, .55, 5), 1))
    @suena('lanza', 'habito')                                                                                         # 4.30: de vuelta al cielo
    def _(): return PON(2.05, (0, zum(.26, 300, 1500, .9, sem=4), 1), *[(.06 + .13*i, aletazo(1.0 - .15*i, 5 + i, .22), 1) for i in range(6)], (.66, sala(halcon(.42, 8, .70, 2850), .45), 1), (.62, celesta(PLUMA, .165, .55, .9), 1))
    # ---------------- lo que suena en sus milagros (juego3d/habilidades/recetas_angora.gd)
    if hembra: return
    @suena('junta', 'habito')                                                                                         # la llamita en la zarpa: .60 s
    def _(): return PON(.80, (0, zum(.55, 500, 2600, .5, .6, .8, 4), 1), (.05, celesta(('A5', 'C#6', 'E6', 'A6'), .12, .55, .6), 1), (.10, fuego(.9, 4), 1))
    @suena('reza', 'habito')                                                                                          # 1.30 s: el suelo se le enciende
    def _(): x = angeles(('A3', 'E4', 'A4'), 1.75, 1.0, .18); n = len(x); return PON(1.75, (0, x*np.linspace(.2, 1, n), 1), (.20, celesta(('E5', 'A5', 'B5', 'C#6'), .28, .4, 1.1), 1))
    @suena('cura', 'chico')                                                                                           # 0.0
    def _(): return PON(1.55, (0, celesta(('A5', 'C#6', 'E6', 'A6', 'C#7'), .065, 1.0, 1.0), 1), (0, zum(.50, 420, 2200, .55, .8, .35, 4), 1), (.05, angeles(('A4', 'E5'), .95, .8), 1), (0, fuego(.9, 5), 1), (.40, celesta(('E6', 'A6'), .16, .4, .8), 1))
    @suena('circulo', 'ataque')                                                                                       # 0.0 se abre; las velas prenden de a una cada .05
    def _(): return FUE(2.05, (0, ef.golpe_seco(220, 110, .30, .3, 1600)*.55, 1), (0, celesta(('A4', 'E5', 'A5'), .05, 1.0, 1.7), 1), (.06, zum(.60, 260, 1500, .7, .9, .4, 5), 1), *[(.14 + .05*i, fuego(.75, 4 + i), 1) for i in range(6)], (.10, angeles(A3, 1.45, .75, .07), 1), *[(.18 + .05*i, campanita(NOTA(n), .8)*.18, 1) for i, n in enumerate(('A5', 'B5', 'C#6', 'E6', 'F#6', 'A6'))])
    @suena('late', 'gracia')                                                                                          # cada segundo, a todos los de adentro
    def _(): return PON(.70, (0, ef.golpe_seco(180, 96, .14, .3, 1200)*.55, 1), (.01, celesta(('A5', 'E6'), .06, .7, .8), 1), (.02, zum(.30, 500, 1500, .35, .8, .35, 4), 1))
    @suena('sopla', 'gracia')                                                                                         # una vela que se apaga
    def _(): return PON(.34, (0, apagon(1.0, 5), 1))
    @suena('bendicion', 'ataque')                                                                                     # 0.0 las plumas salen a todos lados
    def _(): return FUE(2.20, (0, aletazo(1.1, 4, .42), 1), (.03, zum(.75, 500, 3200, .8, 1.0, .30, 5), 1), (.02, celesta(('E5', 'A5', 'B5', 'C#6', 'E6', 'F#6', 'A6', 'C#7'), .055, .9, 1.1), 1), (.12, angeles(A4, 1.65, .85, .06), 1), (.70, celesta(PLUMA, .17, .42, 1.0), 1))
    @suena('oracion', 'grande')                                                                                       # 0.0 baja la columna; los anillos llegan al suelo a los .30, .37, .44 y .51
    def _(): return FUE(2.75, (0, bum(.55, 82, 4)[:N_(1.0)]*.6, 1), (0, zum(.50, 3600, 420, .8, 1.0, .5, 4), 1), *[(.30 + .07*i, campanita(NOTA(n), 1.4)*.30, 1) for i, n in enumerate(('A4', 'E5', 'A5', 'C#6'))], (.04, angeles(('A3', 'E4') + A4, 2.1, 1.0, .05), 1), (.62, celesta(('E6', 'F#6', 'A6', 'B6', 'C#7'), .12, .45, 1.0), 1))
    @suena('renacer', 'grande')                                                                                       # 0.0 bajan las alas; .34 a .68 lo abrazan; 1.08 se abren
    def _(): return FUE(2.75, (0, aletazo(1.2, 3, .46), 1), (.02, zum(.34, 2600, 500, .5, .9, .5, 4), 1), (.36, tela(.34, 5, (300, 2200))*.9, 1), (.30, angeles(('A3', 'E4', 'A4'), .95, .8, .12), 1), *[(.46 + .15*i, campanita(NOTA(n), .8)*.24, .7 + .08*i) for i, n in enumerate(('A4', 'B4', 'C#5', 'E5'))],
        (1.06, aletazo(1.6, 6, .55), 1), (1.08, ef.golpe_seco(200, 80, .22, .5, 1800)*.7, 1), (1.08, angeles(A4 + ('C#6',), 1.45, 1.05, .03), 1), (1.10, celesta(('A5', 'C#6', 'E6', 'A6', 'C#7', 'E7'), .05, .95, 1.1), 1), (1.55, celesta(PLUMA, .15, .4, .9), 1))
    @suena('escudo', 'ataque')                                                                                        # 0.0 se infla
    def _(): n = N_(.30); u = np.linspace(0, 1, n); return FUE(1.15, (0, np.sin(TAU*np.cumsum(180 + 420*u**.7)/SR)*np.sin(math.pi*u**.8)*.42, 1), (0, zum(.30, 300, 1800, .8, .8, .6, 4), 1), (.13, ef.mix(ef.golpe_seco(520, 300, .10, .3, 2600)*.55, celesta(('A5', 'E6'), .02, 1.0, .9)), 1), (.16, angeles(('A4', 'E5'), .80, .5), 1))
    @suena('quiebra', 'golpe')                                                                                        # se quiebra la burbuja
    def _(): r = np.random.default_rng(5); return FUE(.95, (0, ef.mix(paso_banda(ruido(N_(.10), 4), 2600, 9000)*env(N_(.10), .001, .09)*.7, ef.golpe_seco(900, 420, .06, .9, 5200)*.5), 1), *[(r.uniform(.01, .42), tin(r.uniform(2300, 5200), r.uniform(14, 26), .42, 5 + i, .28), r.uniform(.4, 1)) for i in range(14)], (.03, celesta(('A6', 'E6', 'C#6'), .07, .4, .5), 1))
    @suena('purifica', 'ataque')                                                                                      # 0.0 el manotazo de agua; .20 le cae encima
    def _(): return FUE(1.65, (0, zum(.20, 700, 2600, .7, .7, .4, 3), 1), (.10, ef.mix(paso_banda(ruido(N_(.42), 4), 800, 6200)*env(N_(.42), .004, .36)*.55, ef.burbujas(.45, 16, 500, 2100, 4)*.5), 1), *[(.42 + .085*i, ef.burbujas(.08, 1, 900 + 170*(i % 5), 2300, 6 + i)*.45, .9) for i in range(8)], (.16, celesta(('E6', 'C#6', 'E6', 'A6'), .10, .7, .9), 1), (.55, zum(.55, 260, 1500, .35, .9, .5, 6), 1))
    @suena('flash', 'grande')                                                                                         # 0.0
    def _(): n = N_(1.05); t = np.arange(n)/SR; return FUE(1.35, (0, ef.mix(paso_banda(ruido(N_(.28), 4), 1200, 9500)*env(N_(.28), .001, .25)*.85, ef.golpe_seco(420, 90, .20, .7, 4200)*.8), 1), (0, celesta(('A6', 'C#7', 'E7'), .004, 1.0, .8), 1), (.05, np.sin(TAU*3520*t)*np.exp(-t*3.2)*.07 + np.sin(TAU*3533*t)*np.exp(-t*3.6)*.05, 1), (.02, angeles(('A4', 'C#5', 'E5', 'A5'), .85, .7), 1), (.02, zum(.60, 2800, 500, .7, 1.1, .2, 5), 1))
    @suena('barrera', 'ataque')                                                                                       # 0.0 el trazo; .22 se cierra, y las seis runas entran cada .04
    def _(): return FUE(1.60, (0, zum(.24, 900, 3000, .7, .7, .7, 4), 1), (0, celesta(('A5', 'B5', 'C#6', 'E6'), .05, .5, .4), 1), (.21, ef.mix(ef.golpe_seco(260, 130, .16, .6, 2400)*.8, tapa(.7, 300, 4)), 1), *[(.24 + .06*i, ef.mix(campanita(NOTA(n), .8)*.22, ef.golpe_seco(760 + 60*i, 520, .03, .7, 3600)*.24), 1) for i, n in enumerate(('A4', 'C#5', 'E5', 'F#5', 'A5', 'C#6'))], (.24, angeles(('A3', 'E4', 'A4'), 1.15, .7, .05), 1))
    @suena('santuario', 'grande')                                                                                     # 0.0 clava el cayado; de .03 a .75 se cierran las doce plumas gigantes, una tras otra
    def _(): return FUE(3.20, (0, ef.mix(palo(1.0, 3), bum(.7, 90, 4)[:N_(1.1)]*.32), 1), *[(.06 + .055*i, ef.mix(aletazo(.55, 3 + i, .26), pluma(.26, .5, 6 + i)), 1) for i in range(12)], *[(.34 + .055*i, campanita(NOTA(n), 1.1)*.17, 1) for i, n in enumerate(('A4', 'C#5', 'E5', 'A5', 'B5', 'C#6', 'E6', 'F#6', 'A6', 'C#7'))], (.18, angeles(('A3', 'E4', 'A4', 'C#5'), 1.3, .8, .10), 1), (.84, angeles(('A3', 'E4', 'A4', 'C#5', 'E5', 'A5'), 2.2, 1.0, .0), 1), (.84, campanita(NOTA('A4'), 2.0)*.42, 1))
    @suena('vuela', 'chico')                                                                                          # las plumas se abren y se van
    def _(): return FUE(1.35, *[(.09*i, aletazo(.85 - .08*i, 4 + i, .24), 1) for i in range(6)], (.05, zum(.85, 420, 2600, .5, .9, .5, 5), 1), (.10, celesta(tuple(reversed(PLUMA)), .10, .5, .8), 1))
    @suena('rayo', 'golpe')                                                                                           # 0.0
    def _(): n = N_(.42); t = np.arange(n)/SR; f = 880*np.exp(-t*2.2) + 330; x = (np.sin(TAU*np.cumsum(f)/SR) + .5*np.sin(TAU*np.cumsum(f*1.503)/SR) + .3*np.sin(TAU*np.cumsum(f*2.01)/SR))*(.75 + .25*np.sin(TAU*46*t))*np.exp(-t*6.5)*np.minimum(1, t/.004)*.42; return FUE(.95, (0, x, 1), (0, paso_banda(ruido(N_(.20), 4), 1500, 8200)*env(N_(.20), .001, .18)*.5, 1), (.04, celesta(('E6', 'A6', 'C#7'), .03, .8, .7), 1), (.02, ef.golpe_seco(240, 90, .12, .5, 2200)*.5, 1))
    @suena('martillo', 'grande')                                                                                      # 0.0 aparece; .12 empieza a caer; .40 pega: una campana de catedral
    def _():
        n = N_(2.1); t = np.arange(n)/SR; c = sum(g*np.sin(TAU*330*q*t + i)*np.exp(-t*d) for i, (q, g, d) in enumerate(((.5, .55, 1.4), (1, .9, 1.9), (1.19, .45, 2.4), (1.5, .35, 2.8), (2.0, .60, 2.6), (2.52, .22, 3.6), (3.01, .20, 4.4), (4.1, .12, 6)))); c *= np.minimum(1, t/.002)*.42
        return FUE(2.55, (0, celesta(('A5', 'E6'), .05, .5, .5), 1), (.10, zum(.30, 220, 1300, 1.1, .9, .85, 4), 1), (.40, c, 1), (.40, ef.mix(ef.golpe_seco(260, 80, .26, .9, 3200)*.62, bum(.6, 90, 5)[:N_(.9)]*.30, paso_banda(ruido(N_(.10), 7), 900, 5200)*env(N_(.10), .001, .09)*.6), 1), (1.02, celesta(PLUMA, .10, .4, .7), 1))
    @suena('chispa', 'golpe')                                                                                         # en cada cabeza, una nota más arriba
    def _(): return FUE(.70, (0, celesta(('A5', 'A6'), .012, 1.1, .7), 1), (0, ef.golpe_seco(520, 260, .06, .6, 3600)*.40, 1), (.01, paso_banda(ruido(N_(.09), 4), 2200, 8000)*env(N_(.09), .001, .08)*.35, 1))
    @suena('estrella', 'ataque')                                                                                      # 0.0 titila; .24 cae; .80 pega
    def _(): return PON(1.00, *[(.06*i, campanita(NOTA(n), .5)*.17, .7) for i, n in enumerate(('A6', 'E6', 'A6', 'E6'))], (.22, silba(.60, 2600, 520, 1.6, 4, 1.2), 1), (.22, zum(.62, 3000, 300, .9, 1.1, .85, 5), 1))
    @suena('estalla', 'grande')                                                                                       # 0.0: se parte en estrellitas que rebotan
    def _(): return FUE(2.05, (0, bum(1.0, 92, 4)[:N_(1.1)]*.42, 1), (0, ef.golpe_seco(620, 170, .12, .9, 5200)*.50, 1), (.01, celesta(('A5', 'C#6', 'E6', 'A6'), .012, 1.5, 1.3), 1), (.01, paso_banda(ruido(N_(.45), 6), 700, 5600)*np.exp(-np.arange(N_(.45))/SR*9)*.40, 1), *[(t, campanita(NOTA(n), .55)*.20, v) for t, n, v in ((.42, 'E6', 1), (.52, 'A6', .9), (.60, 'C#7', .9), (.70, 'F#6', .8), (.82, 'A6', .7), (.94, 'E7', .6), (1.05, 'C#7', .5), (1.18, 'A6', .4))], (.03, angeles(A3, .9, .6), 1))
    @suena('juicio', 'grande')                                                                                        # 0.0 se abren los tres anillos; .50 baja la luz entera
    def _():
        trompa = lambda n, d, v: suma(*[(0, (lambda k, tt: np.sin(TAU*NOTA(n)*k*tt)*np.interp(tt, [0, .05 + .012*k, d*.7, d], [0, 1, .8, 0])/k**1.15)(k, np.arange(N_(d))/SR), .22) for k in range(1, 8)])*v
        return FUE(3.40, *[(.0 + .11*i, campanita(NOTA(n), 1.5)*.32, 1) for i, n in enumerate(('A4', 'C#5', 'E5'))], (0, zum(.50, 300, 2600, .8, .9, .92, 4), 1), (.02, trompa('E4', .40, .8), 1), (.48, ef.mix(bum(1.0, 84, 4)[:N_(1.6)]*.45, ef.golpe_seco(480, 140, .16, .9, 4600)*.5, paso_banda(ruido(N_(.9), 6), 600, 5200)*np.exp(-np.arange(N_(.9))/SR*4.5)*.34), 1), (.50, trompa('A4', 1.10, .9), 1), (.50, trompa('C#5', 1.10, .6), 1), (.50, trompa('E5', 1.10, .5), 1),
            (.50, angeles(('A3', 'E4', 'A4', 'C#5', 'E5', 'A5'), 2.3, 1.15, .0), 1), (.52, celesta(('A5', 'C#6', 'E6', 'A6', 'C#7', 'E7'), .06, .8, 1.3), 1), (1.35, celesta(PLUMA, .16, .5, 1.1), 1))
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
SUENA = {'Risa': [['risa', .18]], 'Enojo': [['bufa', .20], ['pisoton', .44], ['pisoton', .70], ['pisoton', .98], ['suspira', 1.44], ['alisa', 1.74]], 'Tristeza': [['triste', .82]], 'Sorpresa': [['susto', .04], ['alas', .02]], 'Carino': [['alas', .34], ['ronroneo', .84]], 'Saludo': [['hola', .24]], 'Orgullo': [['alas', .40], ['orgullo', .50]],
    'Victoria': [['victoria', .28]], 'Baile': [['baile', 0.0]], 'Se_lame': [['lame', .58]], 'Se_peina': [['peina', .62]], 'Polilla': [['polilla', .16], ['nariz', 2.42], ['achis', 3.16], ['vuelve', 3.74]], 'Vueltas': [['vueltas', .56]], 'Se_estira': [['bostezo', .50], ['alas', .56]],
    'Se_sienta': [['sienta', .30]], 'Se_para': [['para', .10]], 'Se_duerme': [['bostezo', .10, .6]], 'Dormido': [['duerme', .02]], 'Despierta': [['susto', .06], ['alas', .04]], 'Zarpazo1': [['tiro1', .10, .35]], 'Zarpazo2': [['tiro1', .10, .35]], 'Salto': [['alas', .04, .6]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Levanta': [['levanta', .10]],
    'Ataque1': [['canto1', .22, .25]], 'Ataque2': [['canto1', .22, .25]], 'Ataque3': [['alas', .08], ['tiro2', .24, .65]],
    'Luz_curativa': [['canto2', .62]], 'Circulo_de_luz': [['canto2', .10]], 'Bendicion': [['alas', .10], ['canto2', .12]], 'Oracion': [['murmura', .40], ['canto3', 1.36], ['alas', 1.46]], 'Renacer': [['alas', .08], ['canto3', .12]], 'Escudo_de_luz': [['canto1', .14]], 'Purificar': [['canto1', .14]], 'Luz_cegadora': [['tiro2', .12]],
    'Barrera_sagrada': [['canto2', .10]], 'Santuario': [['canto3', .10], ['alas', .44]], 'Rayo_sagrado': [['tiro2', .14]], 'Martillo_de_luz': [['alas', .10], ['tiro2', .52]], 'Chispas_santas': [['canto1', .14]], 'Estrella_fugaz': [['canto2', .10], ['tiro2', .92]], 'Juicio': [['alas', .10], ['canto3', .12]]}
MILAGROS = ('junta', 'reza', 'cura', 'circulo', 'late', 'sopla', 'bendicion', 'oracion', 'renacer', 'escudo', 'quiebra', 'purifica', 'flash', 'barrera', 'santuario', 'vuela', 'rayo', 'martillo', 'chispa', 'estrella', 'estalla', 'juicio')
USA = {q[0] for L in SUENA.values() for q in L}
for k in [k for k in J if k.split('_', 1)[1] not in USA | set(MILAGROS) or (k == 'ang_vueltas') or (k in ('anga_polilla', 'anga_vuelve', 'anga_nariz', 'anga_achis'))]: J.pop(k)                    # lo que ninguno de los dos hace
assert not (USA | set(MILAGROS)) - {k.split('_', 1)[1] for k in J}, (USA | set(MILAGROS)) - {k.split('_', 1)[1] for k in J}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
