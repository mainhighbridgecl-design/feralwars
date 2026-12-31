"""La voz y los ruiditos de los Labrador brujos, y lo que suena en sus maleficios: lab_*.ogg (él y los maleficios) y laba_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/labrador_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final; labrador_juego.py lo guarda en datos.json). Son perros: ladran, gruñen, gimen, jadean y aúllan, y cuando hacen de brujos
la voz se les pone honda y las palabras raras. Su instrumento son los huesos: un xilófono en Mi menor con el Fa de los cuentos de miedo. Los espíritus cantan con la boca cerrada y el viento aúlla.
Las voces de perro parten de las del Golden y del Lobo feroz; al Golden se le parece en lo bueno, y es más grave.
"""
import json, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, coro, timpani
from raton_ladron_sonidos import N_, env, tin, tela, zum, resorte
from buho_hechicero_sonidos import suma, glup, tapa, estallido as bum
from lobo_feroz_sonidos import grune as _grune, pisoton, traga
from voces import habla
import sonidos_juego as S
TAU = 2*math.pi; PON = lambda seg, *c: S.corto(seg, *c); J = {}; NOTA = lambda n: frec(nota(n))
def FUE(seg, *c): x = PON(seg, *c); return np.tanh(2.3*x)/math.tanh(2.3*.85)*.85                                       # para lo grande: aprieta los golpes, así lo que canta no queda debajo del trueno

# ------------------------------------------------------------------ el instrumento: huesos, viento y ánimas
def hueso(n, v=1.0, seg=.30): f = NOTA(n) if isinstance(n, str) else n; return ef.mix(marimba(f, seg)*.30, ef.golpe_seco(f*2.02, f*1.55, .020, .9, 6400)*.22, ef.golpe_seco(f*3.9, f*3.1, .010, .6, 8000)*.12)*v
def huesos(ns, cada=.08, v=1.0, seg=.30): return suma(*[(i*cada, hueso(n, 1 - .03*i, seg), 1) for i, n in enumerate(ns) if n])*v
def matraca(seg=.5, hz=22, v=1.0, sem=3, f=(620, 1500)):
    """Un collar de huesitos que se sacude."""
    r = np.random.default_rng(sem); k = max(1, int(seg*hz)); L = []
    for i in range(k): q = r.uniform(*f); L.append((i/hz + r.uniform(0, .4/hz), ef.mix(ef.golpe_seco(q, q*.62, .018, .9, 6200)*.30, ef.golpe_seco(q*2.7, q*2.2, .008, .6, 8000)*.13), r.uniform(.35, 1)*math.sin(math.pi*(i + .6)/(k + .2))**.5))
    return suma(*L)*v
def ulula(seg=.8, f0=260, f1=520, v=1.0, sem=4, pico=.45):
    """El viento que aúlla por un agujero. Si f1 < f0, se va para abajo."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; f = f0 + (f1 - f0)*np.sin(math.pi*u**(math.log(.5)/math.log(pico)))**1.2 if f1 > f0 else f0*(f1/f0)**u; ph = TAU*np.cumsum(f*(1 + .012*np.sin(TAU*5.1*t)))/SR; s = np.sin(math.pi*u**.85)**1.1
    return (np.sin(ph)*.17 + np.sin(2.01*ph)*.05 + paso_banda(ruido(n, sem), min(f0, f1)*.8, max(f0, f1)*2.2)*.36)*s*v
def animas(ns, seg, v=1.0, entra=0.0): return suma(*[(i*entra, paso_bajo(coro(NOTA(n), seg - i*entra, .7), 1300)*.34, 1) for i, n in enumerate(ns)])*v          # con la boca casi cerrada
def fatuo(v=1.0, sem=3): r = np.random.default_rng(sem); return ef.mix(paso_banda(ruido(N_(.22), sem), 700, 3600)*env(N_(.22), .02, .18)*.24, *[tin(NOTA(n)*r.uniform(.994, 1.006), 9, .5, sem + q, .15) for q, n in enumerate(('B5', 'E6'))])*v          # un fueguito que prende
def hondo(f=52, seg=.7, v=1.0): n = N_(seg); t = np.arange(n)/SR; return np.sin(TAU*np.cumsum(f*(1 + 1.6*np.exp(-t*16)))/SR)*np.exp(-t*4.2/seg*.8)*np.minimum(1, t/.004)*.62*v          # el golpe que se siente en la guata
def alreves(x): return x[::-1]
def piedra(v=1.0, sem=3, f=240): return ef.mix(ef.golpe_seco(f, f*.45, .10, 1.2, 2600)*.62, paso_banda(ruido(N_(.22), sem), 260, 1700)*env(N_(.22), .002, .19)*.42, ef.golpe_seco(f*3.3, f*2.4, .022, 1.0, 5200)*.25)*v
def cruje(seg=.4, v=1.0, sem=4, f=(180, 620)):
    r = np.random.default_rng(sem); t, L = 0.0, []
    while t < seg: q = f[0] + (f[1] - f[0])*t/seg; L.append((t, ef.golpe_seco(q*r.uniform(.8, 1.3), q*.55, .018, 1.0, 3400), r.uniform(.3, .8))); t += r.uniform(.012, .042)
    return suma(*L)*v
def bah(x, v=.20): return ef.mix(x, ef.sala(x, .9, 1.0, .6)[:len(x) + N_(.7)]*v)                                        # el eco del claro

# ------------------------------------------------------------------ la voz
class Perro:
    def __init__(s, p, f, ta, ro): s.p, s.f, s.ta, s.ro = p, f, ta, ro
    def dice(s, seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): k = {**dict(ronco=s.ro, aire=.14, talla=s.ta), **k}; return habla(seg, [(t, s.f*q) for t, q in f], vs, amp, v=v*1.2, sem=sem, **k)
    def guau(s, q=1.0, v=1.0, sem=3, seg=.20):
        x = s.dice(seg, [(0, 1.05*q), (.16, 1.92*q), (.45, 1.50*q), (1, .78*q)], [(0, 'u'), (.14, 'a'), (.60, 'a'), (1, 'u')], ((0, 0), (.04, 1), (.40, .85), (1, 0)), v=1.05, sem=sem, ronco=s.ro + .45, sopla=.9); return ef.mix(x, ef.golpe_seco(250, 105, .07, .7, 2600)*.30)*v
    def bof(s, q=1.0, v=1.0, sem=2): return s.dice(.13, [(0, 1.10*q), (.3, 1.42*q), (1, .82*q)], [(0, 'u'), (.4, 'o'), (1, 'u')], ((0, 0), (.07, 1), (1, 0)), v=v, sem=sem, sopla=.8, ronco=s.ro + .2)
    def gime(s, seg=.6, q=1.0, v=1.0, sem=5, baja=.76): f = 4.1*q; return s.dice(seg, [(0, f*.88), (.22, f*1.20), (.6, f*1.04), (1, f*baja)], [(0, 'm'), (.3, 'i'), (.8, 'i'), (1, 'm')], ((0, 0), (.15, .9), (.7, .7), (1, 0)), ronco=.04, aire=.20, vib=.022, vib_hz=7, v=v*1.5, sem=sem, talla=s.ta*.88)
    def mm(s, seg=.30, v=1.0, sem=4, q=(1.0, 1.06, .92)): return s.dice(seg, [(0, q[0]), (.45, q[1]), (1, q[2])], [(0, 'm'), (1, 'm')], ((0, 0), (.12, 1), (.8, .8), (1, 0)), v=v*1.3, sem=sem, ronco=s.ro*.6, aire=.10)
    def que(s, v=1.0, sem=4, q=1.0): return s.dice(.30, [(0, 1.4*q), (.45, 1.52*q), (1, 2.5*q)], [(0, 'm'), (.4, 'u'), (1, 'i')], ((0, 0), (.12, .9), (.8, .7), (1, 0)), v=v*.8, sem=sem, ronco=.08, aire=.2)
    def jadea(s, n=5, cada=.17, v=1.0, sem=3):
        k_ = 1.0 if s.f < 180 else 1.25
        def una(i): k = N_(cada*.82); u = np.linspace(0, 1, k); a, b = (1200, 4600) if i % 2 else (700, 2900); return paso_banda(ruido(k, sem + i), a*k_, b*k_)*np.sin(math.pi*u**.75)*.40
        return suma(*[(i*cada, una(i), 1 if i % 2 else .78) for i in range(n)])*v
    def ja(s, q=1.0, v=1.0, sem=1, seg=.17, l='a'): return s.dice(seg, [(0, 1.02*q), (.3, 1.36*q), (1, .80*q)], [(0, l), (1, l)], sopla=1.0, v=v, sem=sem, ronco=s.ro + .25)
    def grune(s, seg=.6, v=1.0, sem=3, hz=27): return _grune(seg, v, s.f*.52, sem, hz)
    def aulla(s, seg=1.4, v=1.0, sem=8, q=1.55, tope=1.95, eco=.30):
        """Sube, se queda arriba temblando, y se cae con la boca cerrándose."""
        a = lambda k, se, va, ta: s.dice(seg, [(0, q*k*.92), (.10, q*k*1.28), (.24, q*k*tope), (.68, q*k*tope*.985), (.86, q*k*1.5), (1, q*k)], [(0, 'u'), (.16, 'o'), (.34, 'o'), (.62, 'o'), (.85, 'u'), (1, 'u')], ((0, 0), (.08, .65), (.25, 1), (.72, .9), (1, 0)), ronco=.12, aire=.16, vib=.012, vib_hz=5.2, v=va, sem=se, talla=ta); return bah(ef.mix(a(1.0, sem, 1.1, s.ta), a(1.005, sem + 3, .45, s.ta*1.04)), eco)*v
    def suspira(s, seg=.6, v=1.0, sem=9): return s.dice(seg, [(0, 1.15), (1, .70)], [(0, 'a'), (1, 'u')], ((0, 0), (.12, .9), (.55, .35), (1, 0)), v=v, sem=sem, aire=1.0, ronco=.3)
    def palabra(s, silabas, cada=.13, v=1.0, sem=5, eco=.35, hondo_=.5):
        """Una palabra de brujo: la dicen dos, él y su sombra una octava más abajo."""
        L = []
        for i, (l, q) in enumerate(silabas):
            for k, va, se in ((1.0, 1.0, 0), (.5, hondo_, 40)): L.append((i*cada + (.012 if se else 0), s.dice(cada*1.15, [(0, q*k*.95), (.3, q*k*1.06), (1, q*k*.90)], [(0, l[0] if l[0] in 'aeioumnlr' else 'm'), (.3, l[-1]), (1, l[-1])], ((0, 0), (.10, 1), (.7, .8), (1, 0)), v=va, sem=sem + 3*i + se, ronco=s.ro + .25, sopla=.35), 1))
        return bah(suma(*L), eco)*v
    def huele(s, k=3, v=1.0, sem=2, cada=.115): return suma(*[(i*cada, paso_banda(ruido(N_(.07), sem + i), 1500, 5200)*env(N_(.07), .012, .045)*.45, 1 - .08*i) for i in range(k)])*v
def orejas(seg, hz=9.0, v=1.0, sem=2): n = int(seg*hz); return suma(*[(i/hz, ef.mix(tela(.08, sem + i, (600, 3800))*1.1, ef.golpe_seco(280 + 40*(i % 2), 160, .030, .8, 2400)*.42), math.sin(math.pi*(i + .7)/(n + .4))**.6) for i in range(n)])*v          # le aplauden la cabeza
def cola(seg, hz=5.0, v=1.0, sem=3): n = int(seg*hz); return suma(*[(i/hz, ef.mix(tela(.10, sem + i, (400, 2600))*.8, ef.golpe_seco(150, 78, .05, .5, 1100)*.40), .8 + .2*(i % 2)) for i in range(n)])*v
def baston(v=1.0, sem=2): return ef.mix(ef.golpe_seco(230, 105, .10, .7, 3000)*.75, ef.golpe_seco(720, 480, .04, .5, 4600)*.26, pisoton(.34, sem), matraca(.22, 26, .55, sem + 2))*v          # la contera, y los huesitos que cuelgan
EL_, ELLA_ = Perro('lab_', 138, .93, .26), Perro('laba_', 212, 1.06, .16)

def los_dos(z):
    hembra = z is ELLA_; P = z.p; o8 = lambda *ns: tuple(n[:-1] + str(int(n[-1]) + (1 if hembra else 0)) if n else n for n in ns)
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')                                                                                             # .22 muy serio; .60 la cola manda
    def _(): return PON(1.35, (0, z.mm(.26, .7, 4, (.95, 1.0, .86)), 1), (.36, z.guau(1.0, 1.0, 3), 1), (.60, z.guau(1.12, 1.0, 6), 1), (.84, z.jadea(3, .16, .55), 1), (.34, cola(.95, 5.6, .5), 1), (.38, huesos(o8('E4', 'G4', 'B4'), .07, .6), 1))
    @suena('risa', 'voz')                                                                                             # .16 ja; .54 ja, ja; .94 ¡JA, JA, JA!; 1.46 se le escapa el ladrido; 1.90 disimula
    def _(): return PON(2.05, (0, z.ja(.90, .75, 3, .20, 'e'), 1), (.17, z.ja(.88, .6, 4, .18, 'e'), 1), *[(.38 + .155*i, z.ja(1.12 - .02*i, .9, 5 + i), 1) for i in range(2)], *[(.76 + .165*i, bah(z.ja((1.42, 1.36, 1.28)[i], 1.15, 8 + i, .21), .3), 1) for i in range(3)], (.76, ulula(.62, 300, 640, .5, 5), 1), (1.29, z.guau(1.45, .95, 7, .15), 1), (1.62, z.mm(.28, .5, 6, (1.2, 1.35, 1.0)), 1), (.02, huesos(o8('E3', None, 'F3', None, 'G3', None, 'B3', 'C4', 'E4'), .10, .7), 1))
    @suena('gruñe', 'voz')                                                                                            # .20 a 1.04
    def _(): return PON(.86, (0, z.grune(.84, 1.0, 4, 27)*np.linspace(.55, 1, N_(.84)), 1))
    @suena('ladra', 'voz')                                                                                            # 1.04 y 1.35
    def _(): return PON(.62, (0, z.guau(1.02, 1.05, 4, .22), 1), (.31, z.guau(1.10, 1.2, 7, .24), 1), (.02, baston(.4, 3), 1), (.33, baston(.6, 5), 1))
    @suena('resopla', 'habito')                                                                                       # 1.88
    def _(): return PON(.40, (0, paso_banda(ruido(N_(.24), 5), 500, 3600)*env(N_(.24), .02, .20)*.5, 1), (.10, z.mm(.24, .45, 7, (.85, .82, .70)), 1))
    @suena('triste', 'voz')                                                                                           # .42 el gemidito; 1.36 el aullido chiquito; 2.42 se sorbe la nariz
    def _(): return PON(3.05, (0, z.gime(.62, .92, .9, 5, .62), 1), (.94, z.aulla(1.05, .72, 8, 1.75, 1.50, .4), 1), (.10, huesos(o8('B4', None, 'A4', None, 'G4', None, 'F4', None, 'E4'), .23, .55), 1), (2.02, z.huele(2, .8, 4, .14), 1), (2.40, z.suspira(.55, .55, 6), 1))
    @suena('susto', 'voz')                                                                                            # .03
    def _(): return PON(.85, (0, z.gime(.16, 1.6, 1.3, 4, .86), 1), (.05, z.guau(1.5, .85, 5, .13), 1), (.04, matraca(.42, 30, .9, 4), 1), (.03, huesos(('E6', 'F6', 'E6'), .05, .45), 1), (.46, z.jadea(3, .13, .5, 5), 1))
    @suena('cachorro', 'habito')                                                                                      # .30 sale de la luna; da una vuelta; 1.10 se le acurruca
    def _():
        c = lambda t, q, v: (t, habla(.10, [(0, 520*q), (.3, 840*q), (1, 560*q)], [(0, 'u'), (.4, 'a'), (1, 'u')], ((0, 0), (.08, 1), (1, 0)), ronco=.1, aire=.4, talla=1.45, v=v*1.6, sem=int(t*50) + 3), 1)
        return PON(2.95, (0, ulula(.70, 620, 1250, .5, 4), 1), (.05, animas(('B4', 'E5'), .85, .5, .10), 1), c(.22, 1.0, .5), c(.42, 1.12, .55), c(.60, 1.05, .45), (.86, z.mm(.42, .6, 5, (1.15, 1.30, 1.0)), 1), (1.40, z.mm(.70, .5, 8, (1.05, 1.18, .90)), 1), (1.10, cola(1.6, 5.4, .55), 1), c(2.20, .8, .35))
    @suena('orgullo', 'habito')                                                                                       # .26 la pose; 1.60 la luna se enciende
    def _(): return PON(2.25, (0, animas(('E3', 'B3', 'E4', 'G4') if not hembra else ('E4', 'B4', 'E5', 'G5'), 1.75, 1.0, .10), 1), (.02, zum(.34, 260, 1500, .5, .8, .4, 4), 1), (1.32, tin(NOTA('E7'), 6, .75, 2, .55), 1), (1.30, huesos(o8('E4', 'B4', 'E5'), .06, .7), 1), (1.55, z.mm(.36, .7, 6, (.92, 1.08, .88)), 1))
    @suena('victoria', 'voz')                                                                                         # .20 aúlla; .88 el brinco; 1.08 cae y menea
    def _(): return PON(1.95, (0, z.aulla(.80, 1.0, 7, 1.55, 1.9, .3), 1), (.70, z.guau(1.2, 1.0, 4), 1), (.92, z.guau(1.35, 1.05, 6), 1), (.90, baston(.7, 4), 1), (1.16, z.jadea(4, .16, .6, 5), 1), (.02, huesos(o8('E4', 'G4', 'A4', 'B4', 'D5', 'E5'), .085, .8), 1), (.68, huesos(o8('B4', 'E5', 'G5'), .055, .8), 1), (.95, cola(.95, 5.6, .55), 1))
    @suena('baile', 'habito')                                                                                         # 0.0: ocho tiempos de .25
    def _():
        me = o8('E4', 'G4', 'B4', 'G4', 'A4', 'C5', 'B4', 'F4') if not hembra else o8('E4', 'B4', 'G4', 'B4', 'C5', 'A4', 'F4', 'B4'); return PON(2.0, *[(.25*i, hueso(n, 1.0), 1) for i, n in enumerate(me)], *[(.25*i + .125, hueso(n, .5), 1) for i, n in enumerate(o8('E5', None, 'E5', 'F5', 'E5', None, 'E5', 'D5')) if n], *[(.5*i, ef.golpe_seco(150, 68, .10, .6, 1500)*.55, 1) for i in range(4)], *[(.5*i + .25, matraca(.16, 26, .8, 4 + i), 1) for i in range(4)],
            *[(t, z.bof(q, .55, 3 + i), 1) for i, (t, q) in enumerate(((.75, 1.1), (1.75, 1.25)))], (0, cola(1.95, 4, .55), 1))
    @suena('capa', 'habito')                                                                                          # la capa (o las alas) que se abre de golpe
    def _(): return PON(.50, (0, tela(.30, 4, (260, 2400))*1.3, 1), (.02, zum(.32, 220, 1500, .6, .8, .4, 4), 1), (.12, matraca(.22, 24, .5, 5), 1))
    # ---------------- cuando cree que nadie lo ve
    @suena('rasca', 'habito')                                                                                         # .40 a 2.30: cada vez más rico, y la pata golpea sola desde .90
    def _():
        L = [(i*.105, tela(.08, 3 + i, (1100, 6200))*(.8 + .02*i), 1) for i in range(18)]; return PON(2.0, *L, *[(.52 + .125*i, ef.mix(ef.golpe_seco(170, 80, .06, .6, 1600)*.6, matraca(.06, 30, .3, i)), min(1, .4 + .08*i)) for i in range(11)], (.42, z.mm(.50, .6, 5, (1.0, 1.25, 1.1)), 1), (1.02, z.mm(.72, .7, 8, (1.15, 1.5, 1.2)), 1))
    @suena('pulga', 'habito')                                                                                         # 2.62 la mira; 2.98 la sopla
    def _(): return PON(1.05, (0, z.que(.8, 4), 1), *[(.02 + .09*i, tin(3400 + 260*(i % 3), 22, .12, 3 + i, .35), .6) for i in range(4)], (.38, paso_banda(ruido(N_(.18), 4), 700, 4200)*env(N_(.18), .03, .13)*.6, 1), (.46, resorte(.45), 1), (.62, silba_(.34, 2400, 900, .35), 1))
    @suena('sacude', 'habito')                                                                                        # .30 a 1.90
    def _(): return PON(2.35, (0, orejas(1.50, 9.4, 1.0, 3), 1), (.08, matraca(1.45, 26, .9, 5), 1), (.05, paso_banda(ruido(N_(1.4), 4), 1200, 5200)*np.sin(math.pi*np.linspace(0, 1, N_(1.4)))*.20, 1), (1.62, z.bof(1.0, .6, 5), 1), (1.76, z.dice(.42, [(0, 1.2), (.4, 1.4), (.7, 1.15), (1, .9)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.45, sem=6, vib=.04, vib_hz=7), 1))
    @suena('olfatea', 'habito')
    def _(): return PON(.68, (0, z.huele(5, 1.0, 3, .125), 1))
    @suena('escarba', 'habito')                                                                                       # 1.16 a 2.30: las dos manos, a toda velocidad
    def _(): return PON(1.30, *[(.083*i, ef.mix(paso_banda(ruido(N_(.09), 4 + i), 400, 3000)*env(N_(.09), .008, .075)*.62, ef.golpe_seco(210, 110, .03, .9, 1800)*.3), .8 + .2*(i % 2)) for i in range(14)], (.30, z.grune(.30, .4, 4, 30), 1), (.82, z.grune(.32, .5, 6, 33), 1))
    @suena('trofeo', 'voz')                                                                                           # 2.44: ¡un hueso!
    def _(): return PON(.95, (0, z.guau(1.35, 1.0, 5, .17), 1), (.06, huesos(o8('E4', 'G4', 'B4', 'E5'), .06, 1.0), 1), (.30, z.guau(1.45, .9, 7, .15), 1), (.10, cola(.8, 6, .6), 1))
    @suena('guarda', 'habito')                                                                                        # 4.20 se lo mete en la capa
    def _(): return PON(.62, (0, tela(.24, 4, (400, 3000)), 1), (.18, matraca(.14, 26, .8, 3), 1), (.30, z.mm(.24, .6, 5, (1.1, 1.3, 1.0)), 1))
    @suena('polilla', 'habito')                                                                                       # .30: la ronda, y a los 2.05 se le posa
    def _():
        n = N_(2.0); t = np.arange(n)/SR; al = paso_banda(ruido(n, 4), 900, 3400)*np.abs(np.sin(TAU*8*t))**3*(.6 + .4*np.sin(TAU*.8*t + 1))*np.interp(t, [0, .2, 1.7, 2.0], [0, 1, .8, 0])*.14; return PON(3.05, (0, al, 1), *[(q, ef.mix(tin(NOTA(m), 7, .6, 3 + i, .35), hueso(m, .25)), 1) for i, (q, m) in enumerate(((.05, 'B5'), (.45, 'E6'), (.85, 'G6'), (1.25, 'F6'), (1.75, 'E6')))], (1.80, z.que(.55, 5, .95), 1), *[(2.30 + .46*i, tela(.16, 5 + i, (700, 4200))*.7, 1) for i in range(2)], (2.36, z.mm(.30, .5, 6, (1.2, 1.4, 1.15)), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(1.75, (0, z.dice(.95, [(0, .95), (.35, 1.45), (.7, 1.35), (1, 1.15)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.72, sem=5, aire=.55, ronco=.15), 1), (.74, z.gime(.34, 1.35, .75, 5, .72), 1), (1.22, glup(.45, 3, 2), 1), (1.38, z.suspira(.34, .4, 6), 1))
    @suena('sienta', 'habito')                                                                                        # .62 toca el suelo
    def _(): return PON(.75, (0, ef.mix(pisoton(.55, 3), tela(.20, 4, (300, 2600))*1.0), 1), (.03, matraca(.24, 26, .6, 4), 1), (.18, z.bof(.8, .45, 4), 1), (.34, cola(.38, 6, .5), 1))
    @suena('para', 'habito')
    def _(): return PON(.50, (0, tela(.26, 5, (400, 3200)), 1), (.26, baston(.45, 4), 1))
    @suena('duerme', 'habito')                                                                                        # cada vuelta de 4.0: dos respiraciones y un ladrido en sueños
    def _():
        def so(a, d, f0, f1, s): n = N_(d); u = np.linspace(0, 1, n); return (paso_banda(ruido(n, s), f0, f1)*.30 + np.sin(TAU*np.cumsum(z.f*(.55 + .08*u))/SR)*np.abs(np.sin(math.pi*17*u*d))*.07)*np.sin(math.pi*u**.8)*a
        return PON(3.75, (.08, so(1.0, .85, 320, 1500, 4), 1), (1.05, so(.8, .75, 600, 2600, 5), 1), (2.10, so(1.0, .80, 320, 1500, 6), 1), (2.62, z.bof(1.55, .42, 6), 1), (2.84, z.bof(1.65, .32, 8), 1), (3.02, so(.75, .60, 600, 2600, 7), 1))
    @suena('despierta', 'voz')                                                                                        # .10: ¡guau! por si acaso
    def _(): return PON(.62, (0, z.guau(1.2, 1.1, 4, .20), 1), (.24, orejas(.24, 11, .4, 4), 1), (.36, z.que(.5, 5, .9), 1))
    # ---------------- la pelea
    @suena('esfuerzo1', 'esfuerzo')
    def _(): return PON(.20, (0, z.bof(1.10, 1.0, 4), 1))
    @suena('esfuerzo2', 'esfuerzo')
    def _(): return PON(.26, (0, z.guau(.92, 1.0, 5, .20), 1))
    @suena('muerde', 'esfuerzo')                                                                                      # .24 junta; .32 ¡ñac!
    def _(): return PON(.46, (0, z.grune(.14, .7, 4, 34), 1), (.09, z.guau(1.05, 1.0, 6, .20), 1), (.10, ef.mix(ef.golpe_seco(1500, 760, .022, 1.1, 6800)*.55, hueso('E5', .6)), 1))
    @suena('barre', 'esfuerzo')                                                                                       # el báculo que pasa
    def _(): return PON(.36, (0, zum(.20, 300, 1500, .9, .8, .55, 3), 1), (.04, matraca(.24, 28, .8, 5), 1))
    @suena('conjuro1', 'esfuerzo')
    def _(): return PON(.55, (0, z.palabra((('no', 1.02), ('ru', 1.18)), .13, .95, 4, .2), 1))
    @suena('conjuro2', 'voz')
    def _(): return PON(.95, (0, z.palabra((('mo', .90), ('ra', 1.0), ('nu', 1.24)), .15, .95, 5, .3), 1))
    @suena('conjuro3', 'rugido')                                                                                      # el canto largo: ocho sílabas que suben
    def _(): return PON(1.55, (0, z.palabra((('mu', .80), ('ne', .82), ('lo', .90), ('ra', .92), ('mu', 1.0), ('no', 1.02), ('ra', 1.20)), .165, .95, 5, .45), 1))
    @suena('suelta', 'rugido')                                                                                        # el grito con que lo suelta
    def _(): return PON(.85, (0, z.dice(.52, [(0, 1.15), (.12, 1.95), (.6, 1.75), (1, .95)], [(0, 'o'), (.15, 'a'), (.7, 'a'), (1, 'u')], ((0, 0), (.05, 1), (.65, .85), (1, 0)), v=1.1, sem=9, sopla=.6, ronco=z.ro + .5), 1), (.02, z.guau(1.0, .5, 5, .24), 1))
    @suena('trama', 'habito')                                                                                         # una risita entre dientes
    def _(): return PON(.55, *[(.115*i, z.dice(.09, [(0, 1.25 - .06*i), (1, 1.05 - .06*i)], [(0, 'e'), (1, 'e')], v=.7, sem=5 + i, sopla=.7), 1) for i in range(4)])
    @suena('pica', 'habito')                                                                                          # se rasca apurado
    def _(): return PON(.24, *[(.045*i, tela(.05, 3 + i, (1400, 6800)), 1) for i in range(4)])
    @suena('corcho', 'habito')                                                                                        # .46: ¡pop!; .60 lo escupe; .66 a .90 lo revuelve
    def _(): return PON(.62, (0, ef.golpe_seco(340, 900, .05, .3, 3600)*.9, 1), (.13, z.bof(1.5, .45, 5), 1), (.20, ef.burbujas(.32, 9, 420, 1500, 4)*.6, 1))
    @suena('silbido', 'voz')                                                                                          # .12: dos dedos a la boca
    def _():
        n = N_(.36); u = np.linspace(0, 1, n); f = np.interp(u, [0, .18, .34, .40, .46, 1], [1150, 2050, 2050, 1500, 1750, 2650]); return PON(.72, (0, bah(np.sin(TAU*np.cumsum(f)/SR)*np.interp(u, [0, .05, .32, .40, .48, .88, 1], [0, 1, .85, .1, 1, .8, 0])*.42 + paso_banda(ruido(n, 4), 1500, 5600)*np.sin(math.pi*u)*.04, .30), 1), *[(.44 + .10*i, ef.mix(tapa(.35, 260, 4 + i), tela(.05, 5 + i)*.6), 1) for i in range(2)])
    @suena('aulla', 'rugido')                                                                                         # .20: el hocico al cielo
    def _(): return PON(1.55, (0, z.aulla(1.10, 1.1, 8, 1.55, 2.0, .45), 1))
    @suena('llama', 'voz')                                                                                            # bajito, y los otros le contestan
    def _():
        lejos = lambda q, s: paso_bajo(z.aulla(.80, .5, s, q, 1.7, .9), 1500); return PON(1.65, (0, z.aulla(.62, .8, 8, 1.4, 1.6, .3), 1), (.46, lejos(2.1, 12), .55), (.64, lejos(1.75, 15), .5), (.80, lejos(2.35, 18), .4))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, 1.1), (.25, 1.38), (.5, 1.08), (.75, 1.30), (1, .94)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=.6, sem=5, ronco=.1, vib=.03, vib_hz=7), 1), (.05, huesos(o8('E5', 'F5', 'E5', 'F5'), .19, .5), 1))
    @suena('cae', 'golpe_')                                                                                           # .06; el báculo .40, él .56
    def _(): return PON(1.25, (0, z.gime(.30, 1.2, .9, 5, .62), 1), (.36, baston(.9, 4), 1), (.50, ef.mix(pisoton(.80, 6), tela(.24, 6, (300, 2400))*1.1), 1), (.56, matraca(.55, 22, 1.0, 7), 1), (.60, z.bof(.75, .7, 5), 1))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(1.05, (0, z.dice(.34, [(0, .95), (.5, 1.15), (1, .82)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=z.ro + .15), 1), (.40, baston(.5, 3), 1), (.60, orejas(.36, 10, .8, 4), 1))
    # ---------------- lo que suena en sus maleficios (juego3d/habilidades/conjuros_labrador.gd)
    if hembra: return
    @suena('junta', 'habito')                                                                                         # .55 s: la sombra que se junta
    def _(): return PON(.72, (0, alreves(ef.mix(hondo(70, .55, .6), paso_banda(ruido(N_(.55), 4), 260, 1500)*np.exp(-np.arange(N_(.55))/SR*5)*.5)), 1), (.05, ulula(.55, 180, 420, .6, 5, .75), 1), (.10, huesos(('E4', 'F4', 'G4', 'B4'), .11, .5), 1))
    @suena('orbe', 'ataque')                                                                                          # 0.0 sale
    def _(): return FUE(.95, (0, zum(.42, 900, 170, 1.0, .9, .25, 4), 1), (0, hondo(66, .45, .8), 1), (.02, ulula(.70, 300, 150, .7, 5, .2), 1), (.03, matraca(.30, 26, .6, 6), 1))
    @suena('revienta', 'golpe')                                                                                       # 0.0
    def _(): return FUE(1.05, (0, ef.golpe_seco(300, 70, .20, 1.0, 3400)*.8, 1), (0, hondo(50, .6, 1.0), 1), (.01, paso_banda(ruido(N_(.35), 6), 400, 4200)*np.exp(-np.arange(N_(.35))/SR*11)*.55, 1), (.05, huesos(('B4', 'F4', 'E4', 'B3'), .055, .9), 1), (.10, ulula(.60, 500, 180, .5, 7, .2), 1))
    @suena('grunido', 'habito')                                                                                       # .5: algo se despierta abajo
    def _(): return PON(.75, (0, _grune(.70, 1.0, 46, 4, 21), 1), (.05, cruje(.55, .7, 5, (120, 320)), 1))
    @suena('garras', 'ataque')                                                                                        # 0.0; cada zarpa sale .06 después de la anterior
    def _(): return FUE(1.45, *[(.065*i, ef.mix(piedra(.9 - .05*i, 3 + i, 200 + 22*i), zum(.16, 260, 1300, .7, .7, .5, 5 + i)), 1) for i in range(6)], (0, hondo(48, .8, 1.0), 1), (.08, _grune(.60, .9, 58, 5, 25), 1), (.36, *[ef.mix(ef.golpe_seco(1300, 620, .03, 1.2, 6000)*.5, ef.golpe_seco(1700, 900, .02, .9, 7000)*.3)], 1), (.10, animas(('E3', 'F3', 'B3'), 1.0, .6), 1))
    @suena('rayo', 'grande')                                                                                          # 0.0 a .45
    def _():
        n = N_(.62); t = np.arange(n)/SR; r = np.random.default_rng(4); f = 165*(1 + .03*np.sin(TAU*37*t)); ph = TAU*np.cumsum(f)/SR; x = sum(np.sin(k*ph + k)/k for k in range(1, 9)); x = np.tanh(x*1.6)*np.interp(t, [0, .02, .40, .62], [0, 1, .85, 0])*.34
        return FUE(1.25, (0, x, 1), (0, hondo(55, .7, .9), 1), (0, paso_banda(ruido(n, 5), 900, 7000)*np.interp(t, [0, .01, .38, .60], [0, 1, .6, 0])*.45, 1), *[(r.uniform(.02, .48), ef.golpe_seco(r.uniform(1800, 3600), 700, .018, 1.4, 8000)*.45, 1) for _ in range(9)], (.02, _aulla_lobo(.75, .6), 1))
    @suena('vacio_carga', 'habito')                                                                                   # .9 s: el redondel que se dibuja
    def _(): return PON(1.05, (0, paso_banda(ruido(N_(.92), 4), 500, 2600)*np.linspace(.3, 1, N_(.92))*(.7 + .3*np.sin(TAU*7*np.arange(N_(.92))/SR))*.34, 1), (0, ulula(1.0, 120, 260, 1.0, 5, .8), 1), (.05, huesos(('E3', 'F3', 'G3', 'A3', 'B3', 'C4', 'D4', 'E4'), .11, .7), 1))
    @suena('vacio', 'grande')                                                                                         # 0.0 se abre y chupa
    def _():
        n = N_(1.9); t = np.arange(n)/SR; ch = paso_banda(ruido(n, 4), 140, 1300)*(.55 + .45*np.sin(TAU*np.cumsum(2.2 + 2.6*t)/SR))*np.interp(t, [0, .25, 1.4, 1.9], [0, 1, .7, 0])*.6; return FUE(2.3, (0, ef.mix(hondo(42, 1.1, 1.1), piedra(.9, 4, 150)), 1), (.05, ch, 1), (.05, ulula(1.5, 420, 90, .9, 6, .25), 1), (.10, animas(('E3', 'F3', 'A#3'), 1.8, .8), 1))
    @suena('eclipse_carga', 'habito')                                                                                 # 1.35 s: sube la luna
    def _(): x = animas(('E3', 'B3', 'E4', 'F4'), 1.45, 1.0, .22); return PON(1.55, (0, x*np.linspace(.15, 1, len(x)), 1), (0, ulula(1.35, 160, 620, .8, 5, .85), 1), (.10, huesos(('E4', None, 'B4', None, 'E5', None, 'F5'), .17, .7), 1))
    @suena('eclipse', 'grande')                                                                                       # 0.0: la luna tapa todo
    def _(): return FUE(3.3, (0, timpani(52, 1.0)[:N_(1.6)]*.8, 1), (0, hondo(38, 1.5, 1.1), 1), (0, animas(('E3', 'B3', 'F4', 'G4', 'B4'), 2.9, 1.1), 1), (.05, ulula(2.2, 520, 130, .8, 6, .2), 1), (.42, ef.mix(piedra(.8, 5, 170), hondo(46, .8, .8)), 1), (.55, huesos(('E5', 'B4', 'F4', 'E4', 'B3', 'E3'), .16, .8), 1), (1.10, _aulla_lobo(1.3, .55), 1))
    @suena('pulgas', 'ataque')                                                                                        # 0.0 saltan; .30 pican
    def _():
        r = np.random.default_rng(7); return PON(1.35, *[(.02 + .035*i + r.uniform(0, .02), resorte(r.uniform(.28, .5)), r.uniform(.4, .8)) for i in range(6)], *[(r.uniform(.05, 1.15), tin(r.uniform(2600, 5200), 26, .10, i, .30), r.uniform(.3, .8)) for i in range(26)], (.05, (lambda n: paso_banda(ruido(n, 5), 1800, 5200)*(.5 + .5*np.sign(np.sin(TAU*34*np.arange(n)/SR)))*np.sin(math.pi*np.linspace(0, 1, n))*.20)(N_(1.2)), 1))
    @suena('mirada_carga', 'habito')                                                                                  # .85 s: los ojos se le cierran
    def _(): return PON(1.0, (0, alreves(ef.mix(tin(NOTA('E6'), 3.2, .85, 3, .5), tin(NOTA('F6'), 3.6, .85, 4, .4))), 1), (0, animas(('E4', 'F4'), .9, .5), 1), *[(.18*i, hueso('E4', .35 + .1*i), 1) for i in range(5)])
    @suena('mirada', 'ataque')                                                                                        # 0.0 a .35
    def _(): n = N_(.55); t = np.arange(n)/SR; f = 660 + 120*np.exp(-t*20); ph = TAU*np.cumsum(f)/SR; return FUE(.95, (0, (np.sin(ph) + .6*np.sin(1.06*ph) + .35*np.sin(2.01*ph))*(.7 + .3*np.sin(TAU*29*t))*np.interp(t, [0, .01, .34, .55], [0, 1, .8, 0])*.30, 1), (0, ef.golpe_seco(520, 210, .12, .5, 3800)*.5, 1), (.02, animas(('E4', 'B4', 'F5'), .8, .6), 1))
    @suena('piedra', 'golpe')                                                                                         # 0.0: se cubre; .10, .16, .22 los picos
    def _(): return FUE(1.0, (0, cruje(.26, 1.2, 4, (240, 900)), 1), *[(.08 + .07*i, piedra(.95 - .12*i, 5 + i, 230 - 30*i), 1) for i in range(4)], (.10, hondo(60, .5, .7), 1))
    @suena('ojo', 'ataque')                                                                                           # 0.0 se abre el ojo
    def _(): return FUE(1.75, (0, ef.mix(glup(1.0, 4, 4), tela(.14, 5, (200, 1400))*1.2), 1), (.06, hondo(58, .7, .8), 1), (.05, ulula(1.3, 240, 700, .9, 5, .3), 1), (.10, animas(('E4', 'F4', 'B4', 'C5'), 1.5, .8, .05), 1), (.12, huesos(('E5', 'F5', 'E5', 'F5', 'B4'), .10, .7), 1))
    @suena('burbujas', 'habito')                                                                                      # .9 s: el frasco hierve
    def _(): return PON(.95, (0, ef.burbujas(.90, 26, 380, 1700, 4)*.8, 1), (0, paso_banda(ruido(N_(.85), 5), 1400, 5200)*np.linspace(.2, 1, N_(.85))*.10, 1))
    @suena('frasco', 'golpe')                                                                                         # 0.0: se quiebra
    def _(): r = np.random.default_rng(5); return FUE(.85, (0, ef.mix(paso_banda(ruido(N_(.09), 4), 2400, 9000)*env(N_(.09), .001, .08)*.8, ef.golpe_seco(800, 380, .06, .9, 5200)*.6), 1), *[(r.uniform(.01, .34), tin(r.uniform(2300, 5200), r.uniform(14, 26), .40, 5 + i, .28), r.uniform(.4, 1)) for i in range(12)], (.04, ef.burbujas(.45, 14, 300, 1200, 6)*.6, 1))
    @suena('plaga', 'ataque')                                                                                         # .05: la nube se infla y hierve
    def _(): return FUE(2.35, (0, ef.soplido(.80, 120, 620, 1.2, .3, 4)*1.3, 1), (.05, ef.burbujas(2.0, 34, 160, 760, 5)*.75, 1), (.10, _tos(), 1), (.10, animas(('E3', 'F3', 'A3'), 1.9, .7, .1), 1), (.25, huesos(('B4', 'A4', 'F4', 'E4', 'F4', 'E4'), .17, .55), 1))
    @suena('ancestral_carga', 'habito')                                                                               # 1.35 s: las runas se prenden de a una
    def _(): return PON(1.55, *[(.20*i, ef.mix(hueso(n, .9), fatuo(.7, 3 + i)), 1) for i, n in enumerate(('E4', 'F4', 'A4', 'B4', 'C5', 'E5'))], (0, animas(('E3', 'B3'), 1.45, .9, .3), 1), (0, _grune(1.30, .35, 44, 6, 18), 1))
    @suena('ancestral', 'grande')                                                                                     # 0.0 las clava; .12 sale la calavera; .55 grita
    def _(): return FUE(3.0, (0, ef.mix(piedra(1.1, 4, 160), hondo(40, 1.3, 1.1), bum(.6, 78, 4)[:N_(1.0)]*.35), 1), (.10, animas(('E3', 'B3', 'E4', 'F4', 'A#4'), 2.5, 1.0), 1), (.42, _alma(1.15, 1.0), 1), (.45, ulula(1.7, 700, 200, .8, 6, .15), 1), (.12, huesos(('E4', 'F4', 'B4', 'E5', 'F5', 'B5'), .07, .8), 1), (1.25, matraca(.80, 22, 1.0, 7, (420, 1100)), 1))
    @suena('hueso', 'chico')                                                                                          # 0.0: sale dando vueltas
    def _(): return PON(.62, *[(.075*i, ef.mix(zum(.07, 700 + 60*i, 1300, .6, .6, .5, 3 + i), hueso(('E5', 'B4')[i % 2], .35 - .03*i)), 1) for i in range(7)], (0, ulula(.50, 640, 900, .4, 4), 1))
    @suena('hueso_da', 'golpe')                                                                                       # 0.0; en cada cabeza sube una nota
    def _(): return FUE(.72, (0, ef.mix(hueso('E4', 1.5), hueso('B4', .9), ef.golpe_seco(420, 180, .08, .9, 4200)*.6), 1), (.02, zum(.18, 1500, 480, .5, .7, .2, 4), 1), (.10, habla(.12, [(0, 470), (.3, 780), (1, 420)], [(0, 'u'), (.3, 'a'), (1, 'u')], ((0, 0), (.06, 1), (1, 0)), ronco=.4, aire=.4, talla=1.2, v=.8, sem=5), 1))
    @suena('sello', 'grande')                                                                                         # 0.0 la contera; .03 a .30 salen las piedras
    def _(): return FUE(1.75, (0, ef.mix(baston(1.1, 3), hondo(46, .9, 1.1), bum(.5, 84, 4)[:N_(.8)]*.3), 1), *[(.04 + .04*i, piedra(.8 - .03*i, 4 + i, 250 - 12*i), 1) for i in range(7)], (.05, animas(('E3', 'B3', 'E4'), 1.3, .7), 1), (.10, huesos(('E4', 'G4', 'B4', 'E5'), .06, .7), 1))
    @suena('guardian', 'ataque')                                                                                      # 0.0: viene el lobo y lo rodea
    def _(): return FUE(1.95, (0, ulula(.95, 300, 900, 1.0, 4, .35), 1), (.05, _aulla_lobo(1.05, .8), 1), (.10, animas(('E4', 'G4', 'B4', 'E5'), 1.7, .9, .06), 1), (.12, huesos(('E5', 'G5', 'B5', 'E6'), .08, .6), 1), (.02, hondo(70, .4, .5), 1))
    @suena('aullido', 'grande')                                                                                       # 0.0: contesta el lobo grande, y el aire se mueve
    def _(): return FUE(2.35, (0, hondo(44, 1.1, 1.0), 1), (0, _aulla_lobo(1.75, 1.15, 118), 1), (.10, _aulla_lobo(1.35, .55, 177), 1), *[(.02 + .30*i, zum(.42, 200, 1300, .8, .9, .35, 4 + i), .9 - .2*i) for i in range(3)], (0, animas(('E3', 'B3', 'E4'), 1.9, .6), 1))
    @suena('manada_carga', 'habito')                                                                                  # 1.35 s: el suelo se abre; pasos que se acercan
    def _(): return PON(1.55, (0, ulula(1.4, 220, 760, .9, 4, .8), 1), *[(.18 + .085*i + .02*(i % 3), ef.golpe_seco(140 + 12*(i % 4), 70, .05, .7, 1500)*(.18 + .035*i), 1) for i in range(15)], (0, animas(('E4', 'B4'), 1.4, .6, .3), 1), (.85, _aulla_lobo(.62, .45, 210), 1))
    @suena('manada', 'grande')                                                                                        # 0.0: saltan los cuatro
    def _(): return FUE(2.7, (0, hondo(46, .9, 1.0), 1), (0, zum(.50, 240, 1900, 1.0, .9, .45, 4), 1), *[(.02 + .16*i, _ladra_lobo((96, 118, 84, 108)[i], 1.0, 4 + 2*i), 1) for i in range(4)], *[(.35 + .078*i, ef.golpe_seco(150 + 14*(i % 4), 72, .05, .7, 1600)*.48, 1 - .025*i) for i in range(24)], (.10, _aulla_lobo(1.6, .7, 142), 1), (.05, animas(('E3', 'B3', 'E4', 'G4'), 2.2, .7), 1), (.62, _ladra_lobo(102, .8, 14), 1))
def silba_(seg, f0, f1, v=1.0): n = N_(seg); u = np.linspace(0, 1, n); return np.sin(TAU*np.cumsum(f0*(f1/f0)**u)/SR)*np.sin(math.pi*u)**.6*.35*v
def _aulla_lobo(seg=1.2, v=1.0, f=132):
    """Un lobo que ya no está: el aullido, con más aire que voz."""
    a = lambda k, s, va: habla(seg, [(0, f*k*1.4), (.14, f*k*2.0), (.28, f*k*2.55), (.70, f*k*2.5), (1, f*k*1.5)], [(0, 'u'), (.2, 'o'), (.6, 'o'), (1, 'u')], ((0, 0), (.12, .7), (.3, 1), (.7, .85), (1, 0)), ronco=.10, aire=.55, vib=.014, vib_hz=5.0, v=va, sem=s, talla=.90); return bah(ef.mix(a(1.0, 4, 1.0), a(1.006, 7, .6), a(.5, 9, .5)), .5)*v
def _ladra_lobo(f=100, v=1.0, sem=4): return ef.mix(habla(.20, [(0, f*1.2), (.2, f*2.1), (1, f*.8)], [(0, 'u'), (.15, 'a'), (.6, 'a'), (1, 'u')], ((0, 0), (.04, 1), (.4, .8), (1, 0)), ronco=.9, aire=.5, talla=.86, v=1.2, sem=sem, sopla=.8), ef.golpe_seco(230, 90, .07, .8, 2400)*.35)*v
def _tos(): return suma(*[(.62 + .24*i, habla(.11, [(0, 210), (1, 160)], [(0, 'o'), (1, 'o')], ((0, 0), (.08, 1), (1, 0)), ronco=.9, aire=.7, talla=1.0, v=.45, sem=4 + i, sopla=1.0), 1) for i in range(3)])
def _alma(seg=1.1, v=1.0): return bah(ef.mix(habla(seg, [(0, 210), (.15, 420), (.6, 380), (1, 150)], [(0, 'o'), (.2, 'a'), (.7, 'a'), (1, 'o')], ((0, 0), (.06, 1), (.7, .8), (1, 0)), ronco=.5, aire=.8, vib=.03, vib_hz=6.5, talla=.80, v=.9, sem=5), habla(seg, [(0, 105), (.15, 212), (.6, 190), (1, 72)], [(0, 'o'), (.2, 'a'), (1, 'o')], ((0, 0), (.06, 1), (.7, .8), (1, 0)), ronco=1.1, aire=.5, talla=.74, v=.8, sem=9)), .5)*v          # lo que grita la calavera
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]
SUENA = {'Saludo': [['hola', .22]], 'Risa': [['risa', .16], ['capa', .86]], 'Enojo': [['gruñe', .20], ['ladra', 1.03], ['resopla', 1.88]], 'Tristeza': [['triste', .42]], 'Sorpresa': [['susto', .03]], 'Carino': [['cachorro', .30]], 'Orgullo': [['capa', .24], ['orgullo', .30]], 'Victoria': [['victoria', .20], ['capa', .60]], 'Baile': [['baile', 0.0]],
    'Se_rasca': [['rasca', .40], ['pulga', 2.62]], 'Se_sacude': [['sacude', .30]], 'Escarba': [['olfatea', .50], ['escarba', 1.16], ['trofeo', 2.44], ['olfatea', 3.50], ['guarda', 4.20]], 'Polilla': [['polilla', .30]], 'Se_estira': [['bostezo', .98]], 'Se_sienta': [['sienta', .58]], 'Se_para': [['para', .14]], 'Se_duerme': [['bostezo', .20, .6]], 'Dormido': [['duerme', .02]], 'Despierta': [['despierta', .10]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Levanta': [['levanta', .10]], 'Zarpazo1': [['esfuerzo1', .22, .35]], 'Zarpazo2': [['esfuerzo1', .22, .35]],
    'Ataque1': [['barre', .18], ['esfuerzo1', .24, .30]], 'Ataque2': [['barre', .18], ['esfuerzo2', .24, .30]], 'Ataque3': [['muerde', .22, .8]],
    'Orbe_sombrio': [['trama', .06, .5], ['esfuerzo2', .52]], 'Garras_del_abismo': [['escarba_aire', .12], ['conjuro1', .50]], 'Rayo_oscuro': [['gruñe', .05, .7], ['suelta', .58]], 'Vacio': [['conjuro2', .30], ['suelta', .96]], 'Eclipse': [['conjuro2', .30], ['suelta', 1.46], ['capa', .22]], 'Maldicion_de_pulgas': [['pica', .04], ['trama', .24]], 'Mirada_de_piedra': [['gruñe', .10, .6], ['conjuro1', .92]], 'Mal_de_ojo': [['trama', .10], ['conjuro1', .54]],
    'Plaga': [['corcho', .44], ['esfuerzo2', .92], ['trama', 1.12, .6]], 'Maldicion_ancestral': [['conjuro3', .26], ['suelta', 1.46]], 'Hueso_fantasma': [['esfuerzo2', .14]], 'Sello_de_piedra': [['suelta', .14]], 'Espiritu_guardian': [['silbido', .10]], 'Aullido_fantasma': [['aulla', .18]], 'Manada_espectral': [['llama', .16], ['suelta', 1.46], ['capa', .84]]}
SUENA['Garras_del_abismo'][0][0] = 'pica'
SUENA = {c: [[a.replace('ñ', 'n'), *r] for a, *r in L] for c, L in SUENA.items()}; J_ = {k.replace('ñ', 'n'): v for k, v in J.items()}; J.clear(); J.update(J_)
MALEFICIOS = ('junta', 'orbe', 'revienta', 'grunido', 'garras', 'rayo', 'vacio_carga', 'vacio', 'eclipse_carga', 'eclipse', 'pulgas', 'mirada_carga', 'mirada', 'piedra', 'ojo', 'burbujas', 'frasco', 'plaga', 'ancestral_carga', 'ancestral', 'hueso', 'hueso_da', 'sello', 'guardian', 'aullido', 'manada_carga', 'manada')
SOLO_EL, SOLO_ELLA = ('escarba', 'trofeo', 'guarda', 'olfatea'), ('polilla',)
for k in [k for k in J if (k.startswith('laba_') and k[5:] in SOLO_EL) or (k.startswith('lab_') and k[4:] in SOLO_ELLA)]: J.pop(k)
USA = {q[0] for L in SUENA.values() for q in L}; assert not (USA | set(MALEFICIOS)) ^ {k.split('_', 1)[1] for k in J}, (USA | set(MALEFICIOS)) ^ {k.split('_', 1)[1] for k in J}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-24.0); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
