"""Sonido del video del Águila valkiria: Brunilda (una contralto de ópera, solemne, por sílabas), el cacareo que se le escapa, Chisme (chillona y chismosa: cuchichea,
silba y la imita), los truenos, la lanza, el escudo, las alas, el cuerno de guerra, el pollito y el eco de los cerros.

La música: un tema propio para la cumbre (arpa, flauta y cornos), el mismo como canción de cuna y como coro para el puente; otro propio para la pelea, al galope;
y para La cabalgata y el vuelo, un arreglo propio del motivo de La cabalgata de las valkirias, de Richard Wagner (1870, de dominio público).

Uso: python3 herramientas/valkiria_sonido.py pista salida.wav
     python3 herramientas/valkiria_sonido.py efecto salida.wav nombre [args]
     python3 herramientas/valkiria_sonido.py --juego [nombre...]       los del juego: juego/audio/efectos/valkiria_*.ogg y su volumen en indice.json
"""
import math, os, re, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, madera, cachetada, pum, tin, tobogan, glup, brillitos
from voces import habla
from oso_sonido import junto, negra, baja, rui, taiko, golpazo, golpe, chasco, retumba, crac, tumbo, cae, puf, tumba, rueda, viento
from valkiria_ataques import GOLPES
TA = 2*math.pi; FB, FC = 208.0, 430.0          # el tono de ella y el de Chisme

# ------------------------------------------------------------------------------ las voces: sílabas con su consonante, para que se entienda casi lo que dicen
def _cons(c, sem):
    """El ruidito de la consonante con que empieza una sílaba: (sonido, silencio antes)."""
    if c in ('s', 'z', 'c'): return rui(.075, 3800, 9500, sem)*negra(.075, .02, .02)*.55, 0
    if c in ('ch', 'x'): return rui(.060, 2200, 7600, sem)*negra(.060, .004, .03)*.8, .02
    if c in ('j', 'f'): return rui(.065, 1100, 5200, sem)*negra(.065, .02, .02)*.5, 0
    if c in ('p', 't', 'q', 'k'): return rui(.018, 900 if c == 'p' else 2200, 6500, sem)*negra(.018, .001, .01)*1.1, .025
    if c in ('b', 'd', 'g', 'v'): return rui(.014, 400, 2600, sem)*negra(.014, .001, .01)*.7, .012
    return None, 0
def frase(txt, seg, f0, forma='dice', talla=1.12, sem=1, aire=.12, ronco=.10):
    """txt con guiones entre sílabas: 'dig-no'. forma: dice, pregunta, grita, dulce o canta (el tono de cada sílaba)."""
    S = [q for q in re.split(r'[\s\-]+', re.sub(r'[¡!¿?.,«»]', '', txt.lower())) if q]; n = len(S); D = np.array([1.0]*(n - 1) + [1.55]); D = D/D.sum()*seg; y = np.zeros(int((seg + .25)*SR)); t = 0.0; r = np.random.default_rng(sem)
    curva = dict(dice=lambda u: 1.10 - .22*u, pregunta=lambda u: 1.0 + .10*u + .42*max(0, u - .6)/.4, grita=lambda u: 1.62 + .30*math.sin(math.pi*min(1, u*1.15)) - .22*u, dulce=lambda u: 1.28 + .14*math.sin(TA*u) - .20*u, canta=lambda u: 1.2)[forma]
    for i, s in enumerate(S):
        m = re.match(r'(ch|[bcdfghjklmnñpqrstvxyz]*)([aeiouáéíóúü]+|y)([a-zñ]*)', s); c, v, k = m.groups() if m else ('', 'a', ''); v = v.translate(str.maketrans('áéíóúüy', 'aeiouui')); c = '' if c == 'h' else c; ini = 'n' if c == 'ñ' else (c[-1:] if c[-1:] in 'mnlr' and c else ''); d = D[i]; u = i/max(1, n - 1); f = f0*curva(u)*(1 + .025*r.standard_normal())
        co, si = _cons('ch' if c == 'ch' else (c[:1] if not ini or len(c) > 1 else ''), sem + i) if c else (None, 0); a = t + si
        if co is not None: j = int(a*SR); y[j:j + len(co)] += co[:max(0, len(y) - j)]; a += len(co)/SR*.7
        L = max(.06, t + d - a + (.05 if i < n - 1 else 0)); V = ([(0, ini)] if ini else []) + [((.16 if ini else 0) + (.84 if ini else 1)*q/max(1, len(v)), z) for q, z in enumerate(v)]; fin = 'n' if k[-1:] in ('n', 'm') and k else ('l' if k[-1:] == 'l' else ('r' if k[-1:] == 'r' else '')); V = V + ([(.72, v[-1]), (1, fin)] if fin else [(1, v[-1])]); V[0] = (0, V[0][1])
        sube_ = {'grita': (.94, 1.04, .90), 'pregunta': (.97, 1.0, 1.10 if i == n - 1 else 1.0), 'dulce': (1.04, 1.0, .95), 'canta': (1, 1, 1)}.get(forma, (1.03, 1.0, .93)); x = habla(L, [(0, f*sube_[0]), (.35, f*sube_[1]), (1, f*sube_[2])], V, amp=((0, 0), (.10, 1), (.70, .85), (1, 0)), aire=aire, ronco=ronco*(2.4 if forma == 'grita' else 1), talla=talla, sem=sem + 7*i, vib=.022 if forma in ('dulce', 'canta', 'grita') else .012, vib_hz=5.6); j = int(a*SR); y[j:j + len(x)] += x[:max(0, len(y) - j)]
        if k[-1:] in ('s', 'z'): q = rui(.075, 4000, 9500, sem + 40 + i)*negra(.075, .015, .04)*.42; j = int((t + d - .05)*SR); y[j:j + len(q)] += q[:max(0, len(y) - j)]
        t += d
    return pico(y)
class Voz(np.ndarray): pass          # para que en la pelea las voces no tapen los golpes
def ella(txt, seg, forma='dice', sem=1, f=1.0):
    """Brunilda: honda y de escenario, con otra voz una octava abajo para que mande."""
    x = frase(txt, seg, FB*f, forma, 1.02, sem, .10, .10); b = frase(txt, seg, FB*f*.504, forma, .94, sem + 3, .08, .20); return pico(paso_alto(x + .32*b, 150)).view(Voz)
def ardi(txt, seg, forma='dice', sem=1, f=1.0): return pico(paso_alto(frase(txt, seg, FC*f, forma, 1.46, sem, .16, .12), 260)).view(Voz)
def quejido(seg=.35, sem=5, f=1.0, a='a', b='o'): return pico(paso_alto(habla(seg, [(0, FB*1.7*f), (.3, FB*1.5*f), (1, FB*.95*f)], [(0, a), (1, b)], aire=.2, ronco=.4, talla=1.0, sem=sem), 150)).view(Voz)
def hum_(sube=1.15, seg=.42, sem=3): return pico(paso_alto(habla(seg, [(0, FB), (.5, FB*sube), (1, FB*(.85 + .3*(sube - 1)))], [(0, 'm'), (1, 'm')], aire=.10, ronco=.12, talla=1.0, sem=sem, vib=.012), 150)).view(Voz)
def canta_(L, vol=1.0):
    """Notas de ópera: [(segundo, nota, dura, vocal de entrada, vocal)], con vibrato ancho y un armónico de cantante cerca de los 3 kHz."""
    P = []
    for i, (t, n, d, a, b) in enumerate(L):
        f = frec(nota(n)); x = habla(d, [(0, f*.94), (.10, f), (.92, f*1.004), (1, f*.97)], [(0, a), (.18, b), (1, b)], amp=((0, 0), (.08, .9), (.5, 1), (.88, .8), (1, 0)), aire=.05, ronco=.02, talla=1.04, sem=60 + i, vib=.026 if d > .3 else .010, vib_hz=5.8); P.append((t, pico(x + paso_banda(x, 2500, 3600)*1.1), vol))
    return pico(junto(*P)).view(Voz)
def coc(k=0, seg=.10, f=1.0): return habla(seg, [(0, 330*f), (.35, 430*f), (1, 300*f)], [(0, 'o'), (1, 'o')], amp=((0, 0), (.10, 1), (.5, .7), (1, 0)), aire=.12, ronco=.45, talla=1.18, sem=90 + k)
def cacareo(H=(0, .17, .38), largo=.42, f=1.0):
    """Co, co... ¡coó!: golpecitos de garganta y el último se le va para arriba."""
    x = [(h, coc(i, .11, f*(1 + .03*i)), .8) for i, h in enumerate(H[:-1])]; u = habla(largo, [(0, 360*f), (.22, 640*f), (.60, 600*f), (1, 380*f)], [(0, 'o'), (.3, 'o'), (1, 'o')], amp=((0, 0), (.08, .8), (.35, 1), (1, 0)), aire=.12, ronco=.42, talla=1.18, sem=97, vib=.02, vib_hz=9); return pico(junto(*x, (H[-1], u, 1.0))).view(Voz)
def eco_(x, seg=.0): y = paso_banda(np.asarray(x), 420, 2600); return junto((0, y, .8), (.23, y, .42), (.49, y, .20), (.78, y, .10))
def cuchicheo(seg=1.4, sem=70): n = int(seg/.115); r = np.random.default_rng(sem); return pico(junto(*[(.115*i + .02*r.random(), mix(rui(.085, 1800 + 1500*r.random(), 7600, sem + i)*negra(.085, .02, .04), habla(.08, [(0, FC*(1 + .3*r.random())), (1, FC*.9)], [(0, 'iea'[i % 3]), (1, 'i')], aire=.8, sopla=.9, talla=1.46, sem=sem + i)*.25), .5 + .5*r.random()) for i in range(n)])).view(Voz)
def silbidito(seg=1.4): return pico(junto(*[(t, tobogan(a, b, d, .01, 6)*negra(d, .03, .06), .9) for t, a, b, d in ((0, 1500, 1520, .22), (.26, 1700, 1690, .20), (.50, 1900, 1880, .22), (.78, 1690, 1300, .42))]))
def risita_(k=5, sem=80): return pico(junto(*[(.105*i, habla(.08, [(0, FC*(1.7 - .06*i)), (1, FC*(1.3 - .05*i))], [(0, 'i'), (1, 'i')], aire=.35, sopla=.6, talla=1.46, sem=sem + i), .9 - .08*i) for i in range(k)])).view(Voz)
def pio(k=0, f=1.0): return pico(tobogan((2700 + 160*(k % 3))*f, (3700 + 120*(k % 2))*f, .085, .03, 30)*negra(.085, .008, .04))

# ------------------------------------------------------------------------------ sus cosas
def trueno(g=1.0, largo=1.6, k=0):
    """Primero raja y después rueda. La raja lleva casi todo sobre los 250 Hz, para que en el teléfono asuste igual."""
    raja = junto(*[(.028*i + .01*(i % 2), rui(.12, 500 + 200*(i % 3), 8200, 100 + k + i)*baja(int(.12*SR), .020), 1.0 - .13*i) for i in range(5)]); n = int(largo*SR); t = np.arange(n)/SR; r = np.random.default_rng(110 + k); bul = paso_bajo(np.abs(r.standard_normal(n)), 9); bul = bul/bul.max(); cola = pico(rui(largo, 90, 900, 111 + k))*np.exp(-t/(.42*largo))*(.35 + .65*bul); return pico(mix(raja*1.35, pum(150*g, 42*g, .5, 1500)*.9, cola*1.0, pico(rui(largo, 700, 2400, 113 + k))*np.exp(-t/(.22*largo))*bul*.45))
def rayo_(k=0, seg=.42): n, t = T(seg); z = rui(seg, 1400, 9500, 120 + k)*(.35 + .65*(np.sin(TA*(61 + 7*k)*t) > .1))*np.exp(-t/(.30*seg)); return pico(mix(z, sen(barrido(seg, 2600, 320, .5))*np.exp(-t/.09)*.45, rui(.03, 600, 9000, 121 + k)*1.3))
def zumba(seg=.8, k=0): n, t = T(seg); return pico(rui(seg, 900, 6500, 125 + k)*(.25 + .75*(np.sin(TA*47*t + 2*np.sin(TA*5*t)) > .2))*negra(seg, .06, .10))
def aletazo(g=1.0, k=0): return pico(mix(rui(.34, 170*g, 1500*g, 130 + k)*negra(.34, .07, .20), rui(.10, 1800, 6500, 131 + k)*negra(.10, .02, .06)*.22, pum(150*g, 70*g, .14, 900)*.45))
def plumas_(k=0): return pico(rui(.26, 2400, 8200, 134 + k)*(.4 + .6*np.abs(np.sin(TA*14*np.arange(int(.26*SR))/SR)))*negra(.26, .04, .14))
def acero(f=1.0, d=.5): return pico(mix(tin(1860*f, d), tin(2790*f, d*.7)*.6, tin(4310*f, d*.4)*.4, rui(.012, 2500, 9500, 137)*.9))
def escudazo(f=1.0, d=.9): return pico(mix(metalico(410*f, d, (1, 1.52, 2.31, 3.12, 4.26), 5.0), madera(260*f, .10)*.8, rui(.03, 600, 6500, 138)*baja(int(.03*SR), .010)*1.1, pum(190*f, 95*f, .16, 1600)*.6))
def lanzazo(k=0): return pico(mix(fuu(.12, 700, 5200)*.8, np.concatenate([np.zeros(int(.07*SR)), mix(golpe_seco(210, 90, .12, .8, 3600), acero(1.1 + .1*k, .25)*.45)])))
def clavada(k=0): return pico(mix(crac(1.0), acero(.8, .5)*.6, pum(170, 72, .16, 1600)*.8))
def cuerno_(n, d, v=.9):
    """El cuerno de guerra: un metal ronco que entra de abajo, con aliento."""
    f = frec(nota(n)); m, t = T(d + .10); g = f*(1 - .10*np.exp(-t/.035))*(1 + .006*np.sin(TA*5.0*t)*np.minimum(t/.3, 1)); ph = TA*np.cumsum(g)/SR; br = np.minimum(t/.07, 1)*np.clip((d + .10 - t)/.10, 0, 1); x = sum(np.sin(k*ph + .3*k)*(br**(.5 + .16*k))/k**.72 for k in range(1, 15)); return pico(paso_banda(x, 150, 3800) + rui(d + .10, 600, 3000, 140)[:m]*.05)*br*v
def campanita(n, d=1.2, v=.8): f = frec(nota(n)); return pico(mix(tin(f, d)*.8, marimba(f, d*.5, .7)*.4, tin(f*3.01, d*.3)*.10))*v
def luz_(ns=('B4', 'F#5', 'B5'), seg=1.3): return junto(*[(.035*i, campana(frec(nota(q)), seg, .8), .5) for i, q in enumerate(ns)], (0, coro(frec(nota(ns[0])), seg, .7, vocal='a')*.5, .6))
def silba(f0=3200, f1=900, seg=.4): return pico(mix(tobogan(f0, f1, seg, .008, 9)*.6, fuu(seg, 900, 5200)*.45))
def patita(k=0): return madera(1500 + 260*(k % 3), .025)
def pisada(k=0): return pico(mix(pum(165 + 14*(k % 4), 82, .09, 1700)*.7, rui(.05, 700, 4200, 146 + k % 6)*baja(int(.05*SR), .012)*.9, acero(1.5 + .1*(k % 3), .10)*.16))
def papel(seg=.25, k=0): n = int(seg*SR); return pico(rui(seg, 1600, 7800, 150 + k)*(.3 + .7*paso_bajo(np.abs(np.random.default_rng(151 + k).standard_normal(n)), 40)*8).clip(0, 1.2)*negra(seg, .02, .06))
def pluma_escribe(seg=.5): return pico(junto(*[(.085*i, ras(.06, 3000 + 400*(i % 2)), .6 + .3*(i % 2)) for i in range(int(seg/.085))]))
def nieve_(seg=1.0): return pico(rui(seg, 420, 3600, 154)*(.7 + .3*np.sin(TA*21*np.arange(int(seg*SR))/SR))*negra(seg, .08, .15))
def cascara(): return pico(mix(crac(1.7)*.9, pop(700, .05), rui(.05, 2600, 9500, 156)*baja(int(.05*SR), .012)))
def arpa(ns, paso=.045, d=1.4, v=.8): return junto(*[(paso*i, punteo(frec(nota(q)), d, v), .7) for i, q in enumerate(ns)])
def fogonazo(): return pico(mix(rui(.5, 1500, 9000, 158)*negra(.5, .01, .42), luz_(('B5', 'F#6'), .6)[:int(.5*SR)]*.6))


# ------------------------------------------------------------------------------ qué suena en cada escena (los segundos son los del clip)
def efectos(Z, clip, t0, dur, ini=0.0):
    G = GOLPES.get(clip, [0]*12); baja_ = .72 if clip in GOLPES else .92; p = lambda x, t, v=.5, pan=0.0, rev=.24: Z.poner(np.asarray(x), t0 + t - ini, v*(baja_ if isinstance(x, Voz) else 1), pan, rev) if ini <= t < ini + dur else None
    if clip == 'Idle_loop': p(acero(.9, .5), .20, .22, .1); p(plumas_(0), .75, .20); p(hum_(1.05, .5, 4), 2.30, .50); p(plumas_(1), 3.4, .20, -.1); p(cuchicheo(.6, 71), 4.2, .16, -.2); p(hum_(1.22, .42, 5), 5.0, .36)
    if clip == 'Lustra':
        p(escudazo(1.2, .5), .32, .24); [p(ras(.12, 2300 + 300*(i % 2)), .78 + .19*i, .32, .1*(-1)**i) for i in range(9)]; p(hum_(1.3, .5, 6), 1.2, .32); p(hum_(1.5, .5, 7), 1.9, .30); p(tin(3136, .8), 2.44, .34, 0, .4); p(fuu(.26, 500, 2600), 2.52, .40); p(brillitos(), 2.95, .24); p(hum_(1.5, .34, 8), 3.0, .50); p(silbidito(), 3.40, .52, -.25, .3); p(ella('¿jm?', .34, 'pregunta', 9), 3.86, .60); [p(ras(.09, 3000), 4.66 + .11*i, .34) for i in range(8)]
    if clip == 'Cuento':
        p(risita_(3, 81), .08, .30, -.2); p(cuchicheo(1.55, 72), .30, .60, -.2); p(cuchicheo(.70, 73), 2.05, .56, -.2); p(tobogan(500, 1500, .22, .01, 7), 2.16, .30); p(ella('¿ga-lli-na?', .92, 'grita', 11, 1.10), 3.08, 1.15, 0, .4); p(aletazo(1.0), 3.06, .60); p(plumas_(2), 3.12, .40); p(trueno(1.2, 1.0, 1), 3.16, .24, .3, .5); p(hum_(1.0, .5, 12), 4.40, .52); p(risita_(4, 83), 4.72, .30, -.2)
    if clip == 'Lista':
        p(papel(.20, 1), .55, .40); p(papel(.62, 2), 1.05, .55); p(tumbo(1), 1.62, .24); p(papel(.16, 3), 1.70, .30); p(hum_(1.05, .5, 13), 2.25, .56); p(hum_(1.18, .62, 14), 3.30, .72); p(acero(1.4, .2), 3.95, .10); p(hum_(.90, .5, 15), 4.10, .56); p(pluma_escribe(.50), 4.78, .74, .1); p(ras(.14, 1800), 5.24, .60, .1); p(ella('no dig-no', .72, 'dice', 16, .94), 5.42, 1.0); p(papel(.40, 4), 6.10, .50); p(risita_(4, 84), 6.2, .26, -.2)
    if clip == 'Canto':
        p(AS.aspira(.40, 300, 800), .55, .30); p(canta_([(0, 'F#4', .20, 'o', 'o'), (.24, 'B4', .20, 'o', 'o'), (.48, 'D5', .28, 'o', 'o'), (.80, 'F#5', 1.05, 'o', 'o')]), 1.00, .72, 0, .7); p(trueno(1.0, 1.5, 2), 1.80, .74, -.2, .5); p(trueno(1.2, 1.2, 3), 2.36, .40, .3, .6); p(aletazo(.9), .95, .34)
        [p(eco_(coc(i, .16, .92 + .06*i)), a, .74, .45, .8) for i, a in enumerate((3.55, 3.95))]; p(eco_(cacareo((0, .13), .55, .92)), 4.27, .84, .45, .8); p(ella('¿eh?', .30, 'pregunta', 18, 1.05), 3.68, .50); p(hum_(.9, .5, 19), 5.25, .60); p(risita_(5, 85), 5.5, .30, -.2)
    if clip == 'Duerme_loop':
        for a in (0.0, 2.2): p(pico(rui(.95, 260, 1400, 160)*negra(.95, .35, .4))*.8, a + .10, .26); p(tobogan(1000, 640, .62, .01, 5)*negra(.62, .12, .3), a + 1.20, .13)
        p(tin(2637, .5), 1.50, .08, .2); p(hum_(1.0, .5, 21), 2.95, .16)
    if clip == 'Caminar_loop': [p(pisada(i), .10 + .533*i, .74, .08*(-1)**i) for i in range(4)]; [p(mix(madera(720, .05), acero(1.0, .25)*.4), .36 + 1.066*i, .44, .1) for i in range(2)]; [p(acero(1.7 + .2*(i % 2), .12), .14 + .266*i, .10, .1*(-1)**i) for i in range(8)]
    if clip == 'Correr_loop': [p(pisada(i), .07 + .14*i, .56 + .2*(i % 2 == 0), .08*(-1)**i) for i in range(12)]; [p(acero(1.6, .10), .10 + .28*i, .14) for i in range(6)]; p(viento(1.7, 400, 2400, 1.4), 0, .20); p(ella('ja', .34, 'grita', 22, 1.1), .56, .44)
    if clip == 'Volar_loop': [p(aletazo(.80, i), .16 + .90*i, .80, .05*(-1)**i) for i in range(4)]; p(viento(3.6, 300, 2100, 1.2), 0, .34); [p(plumas_(i), .30 + .9*i, .22) for i in range(4)]
    if clip == 'Te_vio':
        p(hum_(1.1, .30, 23), .10, .50); p(tobogan(420, 1200, .2, .01, 7), .20, .20); p(ella('¿e-res dig-no?', .80, 'pregunta', 24, .92), .62, 1.0, 0, .4); p(fuu(.20, 500, 2600), 1.36, .50); p(clavada(), 1.60, .90); p(trueno(.9, 1.4, 4), 1.60, 1.0, 0, .4); p(rayo_(0), 1.60, .60); p(aletazo(.9), 1.66, .60); p(timpani(62, .9), 1.60, .50)
    if clip == 'Burla': p(acero(1.2, .3), .60, .24); p(ella('no dig-no', .68, 'grita', 25, .92), .78, 1.05, 0, .35); p(timpani(55, .8), .92, .50); p(cacareo((0, .20, .40), .34, 1.35), 1.48, .60, -.25); p(risita_(3, 86), 2.05, .30, -.25); p(ella('¿jm?', .30, 'pregunta', 26, .95), 2.22, .56); p(silbidito(), 2.40, .40, -.25, .3); p(hum_(.92, .5, 27), 3.1, .46)
    if clip == 'Tres_estocadas':
        [p(lanzazo(i), a - .08, .95) for i, a in enumerate(G[:2])]; [p(golpe(i), a, .66) for i, a in enumerate(G[:2])]; p(ella('u-no', .22, 'grita', 28, .86), G[0] - .05, .62); p(ella('dos', .22, 'grita', 29, .92), G[1] - .05, .66); p(zumba(.36, 1), 1.24, .36); p(fuu(.18, 500, 4000), G[2] - .16, .62); p(ella('tres', .34, 'grita', 30, 1.04), G[2] - .05, .84); p(golpazo(.85), G[2], 1.05, 0, .32); p(rayo_(1), G[2], .85); p(trueno(1.2, .9, 5), G[2] + .02, .55); p(cae(.5, 480, 1300), G[2] + .08, .16, .3); p(tumbo(1), G[2] + .95, .40, .4)
    if clip == 'Media_luna':
        p(acero(.8, .4), .30, .30)
        for i, a in enumerate(G): p(fuu(.34, 260, 3200, .75), a - .22, .95, .3*(-1)**(i + 1), .3); p(golpe(i), a + .02, .80, 0); p(acero(1.0 + .1*i, .5), a, .50); p(golpazo(1.1 - .2*i), a + .02, .55 + .45*i, 0, .3); p(chasco(i), a + .02, .5)
        p(ella('fue-ra', .36, 'grita', 31, .96), G[1] - .08, .80); p(cae(.5, 480, 1300), G[1] + .08, .16, .3); p(tumbo(0), G[1] + .95, .50, .4)
    if clip == 'Trineo':
        p(escudazo(.85, .7), .62, .85); p(fuu(.24, 400, 2200), .44, .40); p(pisada(1), .94, .70); p(nieve_(.80), .98, .85, 0, .2); p(escudazo(1.0, .4), 1.0, .30); p(ardi('yu-jú', .74, 'grita', 32, .92), 1.02, 1.05, -.1, .3); [p(tumba(1.6), a, .24) for a in (1.12, 1.24)]; p(golpazo(.9), G[0] - .08, 1.05, .1, .3); p(escudazo(1.15, .5), G[0] - .08, .60); p(tobogan(420, 1300, .5, .02, 8), G[0], .26, .2)
        p(nieve_(.45), 1.72, .80, .3, .2); p(ras(.30, 700), 1.74, .55, .3); p(tumbo(1), G[0] + .62, .50, .1); p(nieve_(.80), 2.12, .85, .1, .2); p(ardi('¡fue-ra a-bajo!', .70, 'grita', 33, .95), 1.98, .70, .2, .3); p(golpazo(.72), G[1] - .08, 1.15, 0, .32); p(crac(.7), G[1] - .06, .56); p(pop(260, .16), G[1] - .04, .40); p(pisada(2), 3.10, .60); p(escudazo(1.0, .4), 3.30, .34); p(pop(420, .10), 3.26, .40)
    if clip == 'Picada':
        p(aletazo(1.1, 1), .46, .90); [p(aletazo(1.0 + .06*i, i), .70 + .22*i, .56 - .12*i, 0, .4) for i in range(3)]; p(ardi('no mi-res a-ba-jo', .56, 'dice', 34, 1.0), .46, .0); p(viento(.9, 300, 1800, 1.0), .75, .24); p(tobogan(900, 600, .4, .0, 5), 1.05, .10); p(rayo_(2), 1.50, .70); p(trueno(1.3, .8, 6), 1.50, .50, .1, .5); p(silba(3600, 700, .42), G[0] - .40, .95); p(canta_([(0, 'B4', .20, 'o', 'o'), (.18, 'F#5', .30, 'o', 'o')]), G[0] - .40, .70, 0, .5)
        p(golpazo(.55), G[0], 1.45, 0, .4); p(trueno(.75, 1.7, 7), G[0], 1.20, 0, .45); p(rayo_(0), G[0], .70); p(crac(.6), G[0], .80); p(cae(.8, 460, 1600), G[0] + .15, .22, .2); p(aletazo(.9, 3), 2.98, .50); p(pop(420, .10), 3.12, .40)
    if clip == 'Digno':
        p(acero(1.0, .4), .50, .36); p(fuu(.20, 400, 3000), G[0] - .16, .70); p(golpe(0), G[0], .80); p(acero(1.2, .6), G[0] + .02, .56); p(tobogan(300, 900, .30, .01, 7), G[0] + .02, .40, .1); [p(patita(i), 1.18 + .055*i, .30, .02*i) for i in range(6)]; p(ella('¿dig-no?', .50, 'pregunta', 35, .92), 1.34, .92); p(ardi('mmm', .30, 'dice', 36), 1.62, .50, .2); p(cuchicheo(.34, 74), 1.86, .54, .1)
        p(ella('no dig-no', .66, 'grita', 37, 1.02), 2.24, 1.15, 0, .3); p(fuu(.22, 400, 2600), G[1] - .14, .80); p(golpazo(.95), G[1], 1.0, 0, .32); p(tobogan(1300, 400, .85, .05, 7), G[1] + .10, .22, .3); p(risita_(5, 87), 2.80, .40, -.1); p(tumbo(0), G[1] + 1.05, .40, .5)
    if clip == 'Golpe_de_alas':
        p(plumas_(1), .30, .40); p(AS.aspira(.34, 300, 900), .42, .36)
        for i, a in enumerate(G): p(aletazo(.72, i), a - .06, 1.15); p(viento(.75, 300, 3000, 1.6), a, .80 + .2*i, .1, .3); p(golpazo(1.25 - .3*i), a + .02, .65 + .40*i, 0, .3); p(plumas_(2 + i), a + .08, .40, .2)
        p(ella('vue-la', .40, 'grita', 38, 1.0), G[1] - .10, .80); p(tobogan(400, 1400, .9, .03, 7), G[1] + .1, .18, .4); p(cae(.5, 480, 1300), G[1] + .1, .14, .4)
    if clip == 'Latigo_de_trenzas':
        p(ella('mis tren-zas', .46, 'dice', 39, 1.0), .10, .0); p(plumas_(0), .20, .30); [p(fuu(.24, 380, 3400), .62 + .30*i, .70, .3*(-1)**i) for i in range(4)]; p(rueda(1.1, 3.2, 54), .70, .24)
        for i, a in enumerate(G): p(cachetada(), a, .95); p(chasco(i), a, .70); p(acero(1.5 + .1*i, .25), a, .46); p(golpe(i), a, .50 + .1*i)
        p(golpazo(.95), G[2], .85, 0, .3); p(cae(.4, 480, 1300), G[2] + .06, .14, -.2); p(tumbo(1), G[2] + .85, .44, -.3); p(hum_(.9, .3, 40), 2.02, .40)
    if clip == 'Lanza_que_vuelve':
        p(acero(1.0, .4), .30, .26); p(fuu(.22, 500, 4600), .84, .80); p(silba(2600, 1500, .40), .92, .60, .2); p(ella('toma', .30, 'grita', 41, .98), .86, .76); p(golpe(1), G[0], .84); p(chasco(0), G[0], .50); p(viento(.9, 700, 3000, 2.0), 1.20, .20, .5); [p(ras(.09, 2700), 1.46 + .14*i, .34) for i in range(4)]; p(ella('ya vuel-ve', .50, 'dice', 42, .92), 1.50, .90); p(junto((0, tobogan(1500, 2300, .12, .0, 5)*negra(.12, .02, .03), 1), (.13, tobogan(2300, 1700, .16, .0, 5)*negra(.16, .02, .06), 1)), 2.02, .36)
        p(silba(1200, 3000, .42), G[1] - .40, .70, .3); p(golpazo(.9), G[1], 1.05, 0, .3); p(golpe(3), G[1], .70); p(mix(cachetada(), acero(1.0, .5)*.7), 2.40, .66); p(tumbo(0), G[1] + .30, .56)
    if clip == 'Rayo_en_la_lanza':
        p(acero(.9, .7), .56, .44); p(retumba(.6), .50, .34); p(rayo_(1, .6), G[0], 1.0); p(trueno(1.0, 1.2, 8), G[0], 1.0, 0, .45); p(zumba(.78, 2), G[0] + .04, .60); p(quejido(.44, 43, 1.1, 'a', 'a'), G[0] + .10, .30); p(tobogan(300, 1800, .62, .02, 16), 1.24, .24); p(ella('to-ma', .34, 'grita', 44, 1.02), G[1] - .10, .84); p(rayo_(0, .7), G[1], 1.15); p(trueno(.7, 1.6, 9), G[1], 1.30, .1, .45); p(golpazo(.8), G[1], .90); p(zumba(.34, 3), G[1] + .05, .50, .1); p(cae(.5, 480, 1300), G[1] + .3, .16, .3); p(tumbo(1), G[1] + 1.15, .36, .4)
    if clip == 'Runas_de_trueno':
        p(junto(*[(.05*i, patita(i), .7) for i in range(5)]), .28, .40); p(fuu(.2, 500, 2800), .60, .50); [p(tumba(1.8), .92 + .09*i, .44, .2*(i - 1)) for i in range(3)]; [p(luz_((n_, m_), .8), 1.02 + .14*i, .34, .3*(i - 1), .4) for i, (n_, m_) in enumerate((('B4', 'F#5'), ('D5', 'A5'), ('F#5', 'B5')))]
        for i, a in enumerate(G): p(tobogan(500, 1900, .22, .01, 9), a - .24, .20); p(rayo_(i), a, .95, .2*(i - 1)); p(trueno(1.05 - .14*i, 1.1 + .2*i, 10 + i), a, .92 + .16*i, .2*(i - 1), .4); p(golpazo(1.0 - .12*i), a, .60 + .1*i); p(tobogan(420, 1200, .34, .02, 8), a + .05, .20)
        p(cae(.6, 480, 1500), G[2] + .1, .18); p(tumbo(1), G[2] + .60, .46, .2)
    if clip == 'El_telar':
        [p(punteo(frec(nota(n_)), 1.2, .9), .56 + .135*i, .52, .3*math.sin(i*1.3), .5) for i, n_ in enumerate(('B3', 'D4', 'F#4', 'B4', 'C#5', 'F#4', 'D5', 'B4', 'F#5'))]; [p(punteo(frec(nota(n_)), 1.0, .9), 2.10 + .115*i, .48, .3*math.sin(i*1.7), .5) for i, n_ in enumerate(('E4', 'G4', 'B4', 'E5'))]; p(zumba(1.0, 4), .70, .16)
        for i, a in enumerate(G): p(arpa(('B3', 'F#4', 'B4', 'D5', 'F#5', 'B5'), .012, 1.4, 1.0), a, .90, 0, .4); p(rayo_(i, .5), a, .66); p(golpazo(.95), a, .82, 0, .3); p(tobogan(500, 1500, .42, .03, 9), a + .04, .22); p(luz_(('B4', 'F#5'), .9), a, .34, 0, .5)
        p(tumbo(0), G[0] + .55, .34); p(tumbo(1), G[1] + .62, .44)
    if clip == 'Muro_de_escudos':
        for i, a in enumerate(G[:3]): p(escudazo(.92 + .10*i, 1.0), a, .70 + .1*i, 0, .4); p(rayo_(i, .22), a, .30); [p(escudazo(1.3 + .12*k, .5), a + .05 + .04*k, .24, .5*(-1)**k, .6) for k in range(3)]; p(taiko(.9), a, .50)
        p(luz_(('B4', 'F#5', 'B5'), 1.4), G[2] + .06, .40, 0, .5); p(ella('mu-ro', .40, 'grita', 45, .92), 1.24, .0); p(retumba(.4), 1.35, .30); p(fuu(.55, 300, 3800, .3), G[3], 1.0, 0, .3); p(escudazo(.8, 1.0), G[3], .70, 0, .4); p(golpazo(.9), G[3] + .16, 1.05, .1, .32); p(chasco(1), G[3] + .16, .60); p(ella('ja', .30, 'grita', 46, 1.05), G[3] - .06, .60); p(cae(.5, 480, 1300), G[3] + .24, .16, .3); p(tumbo(1), G[3] + 1.2, .34, .5)
    if clip == 'Ojo_de_aguila':
        p(hum_(.95, .44, 47), .20, .62); p(tin(3520, .7), .46, .34, 0, .5); p(luz_(('F#4', 'B4'), 1.7), .70, .34, 0, .5); p(tobogan(220, 330, 1.3, .06, 5), .80, .20); [p(patita(i), .98 + .157*i, .34, .25*math.sin(TA*1.2*i*.157)) for i in range(7)]; [p(tin(1760, .10), G[0] + .13*i, .44 + .06*i) for i in range(5)]; p(ella('te vi', .42, 'dice', 48, .88), G[0] + .02, 1.05, 0, .35)
        p(silba(3400, 900, .22), G[1] - .22, .60); p(rayo_(1, .6), G[1], 1.0); p(trueno(.72, 1.7, 13), G[1], 1.35, 0, .45); p(golpazo(.7), G[1], 1.0); p(clavada(), G[1], .60); p(zumba(.3, 5), G[1] + .06, .40); p(tumbo(0), G[1] + .62, .50, .1); p(puf(1), G[1] + .66, .24, .1)
    if clip == 'Huevo_de_trueno':
        p(coc(1, .14, 1.0).view(Voz), .44, .70); p(pop(560, .10), .62, 1.0); p(tumba(1.9), .84, .40); p(ella('no es mí-o', .56, 'grita', 49, 1.12), .92, 1.05); p(risita_(4, 88), 1.0, .34, -.2); [p(cascara(), a, .54 + .1*i) for i, a in enumerate((1.12, 1.30))]; p(cascara(), G[0], .95); p(rayo_(0, .3), G[0], .56); [p(pio(i), a, .62 - .0*i) for i, a in enumerate((1.68, 1.86))]
        [p(pio(i, 1.0 + .03*i), 2.04 + .165*i, .50, .1) for i in range(6)]; [p(patita(i), 2.04 + .065*i, .24, .1) for i in range(15)]; p(ardi('ma-má', .36, 'dulce', 50, 1.25), 2.62, .0); p(zumba(.9, 6), 2.12, .18); p(tobogan(600, 2400, .30, .02, 16), G[1] - .30, .30); p(golpazo(.60), G[1], 1.35, 0, .42); p(rayo_(2, .7), G[1], 1.0); p(trueno(.8, 1.7, 14), G[1], 1.30, 0, .45); p(cae(.7, 460, 1500), G[1] + .2, .18, .3); [p(plumas_(i), G[1] + .4 + .2*i, .16) for i in range(2)]; p(hum_(.9, .4, 51), G[1] + .55, .40)
    if clip == 'Lluvia_de_lanzas':
        p(luz_(('B4', 'D5', 'F#5'), 1.8), .50, .46, 0, .5); p(rueda(1.0, 2.0, 55), .46, .20)
        for i, a in enumerate(G[:6]): p(silba(3000 + 160*i, 900 + 60*i, .30), a - .30, .50, .5*math.sin(i*2.1)); p(clavada(i), a, .84, .4*math.sin(i*2.1), .3); p(golpe(i), a, .46, .4*math.sin(i*2.1)); p(campanita(('B4', 'D5', 'E5', 'F#5', 'A5', 'B5')[i], .8), a + .02, .34, .3*math.sin(i*2.1), .5)
        p(ella('y la mí-a', .42, 'grita', 52, .94), 2.54, .62); p(silba(3800, 600, .34), G[6] - .34, .90); p(golpazo(.62), G[6], 1.30, 0, .4); p(trueno(.8, 1.5, 15), G[6], 1.15, 0, .45); p(clavada(), G[6], .70); p(pop(420, .10), 3.52, .36)
    if clip == 'La_cabalgata':
        [p(cuerno_(n_, d), a, .95, 0, .6) for a, n_, d in ((.80, 'F#3', .19), (1.02, 'B3', .19), (1.24, 'D4', .19), (1.46, 'F#4', .78))]; p(trueno(1.0, 1.6, 16), 1.46, .60, -.3, .6); p(trueno(1.2, 1.4, 17), 2.10, .50, .4, .6); p(ella('her-ma-nas', .74, 'grita', 53, 1.04), 2.34, 1.15, 0, .45)
        for i, a in enumerate(G[:3]): q = (-.4, .4, 0)[i]; p(viento(.8, 300, 3000, 1.6), a - .35, .60, q); [p(aletazo(1.0 + .1*k, k), a - .24 + .12*k, .50, q) for k in range(3)]; p(canta_([(0, ('D5', 'F#5', 'A5')[i], .42, 'a', 'a')]), a - .16, .30, q, .8); p(rayo_(i), a, .66, q); p(golpazo(.95), a, .74, q, .35)
        p(golpe(1), G[2], .90); p(tumbo(0), G[2] + .70, .50); p(aletazo(.8, 1), 4.36, .84); [p(aletazo(.95, i), 4.52 + .16*i, .44) for i in range(2)]; p(silba(3800, 560, .52), G[3] - .50, 1.0); p(canta_([(0, 'F#4', .13, 'o', 'o'), (.14, 'B4', .13, 'o', 'o'), (.28, 'F#5', .40, 'o', 'o')]), G[3] - .50, .80, 0, .6)
        p(golpazo(.48), G[3], 1.60, 0, .45); p(trueno(.62, 2.2, 18), G[3], 1.55, 0, .5); p(rayo_(1, .8), G[3], 1.0); p(crac(.55), G[3], .80); p(luz_(('B4', 'F#5', 'B5'), 1.3), G[3] + .04, .50, 0, .5); p(cae(.9, 460, 1700), G[3] + .18, .22, .3); p(aletazo(.8, 2), 5.62, .50)
    if clip == 'Rabieta':
        p(eco_(frase('ga-lli-na', .70, 300, 'dulce', 1.2, 54, .3, .1)), .10, .80, .45, .8); [p(tin(2300 + 60*i, .05), .46 + .222*i, .34) for i in range(4)]; p(hum_(.95, .5, 55), .62, .64); p(AS.globo(.42, 120, 480), 1.00, .40); p(retumba(.7), 1.10, .40)
        for i, (a, tx, d) in enumerate(((G[0], 'no soy', .50), (G[1], 'u-na', .48), (G[2], 'ga-lli-na', .62))): p(ella(tx, d, 'grita', 56 + i, .98 + .10*i), a - .28, 1.15 + .1*i, 0, .4); p(golpazo(.85 - .13*i), a, 1.05 + .20*i, 0, .35); p(trueno(1.0 - .14*i, 1.2 + .3*i, 19 + i), a + .02, .74 + .24*i, .2*(-1)**i, .45); p(rayo_(i), a + .06, .56 + .1*i, .3*(-1)**i); p(tobogan(420, 1200, .34, .02, 8), a + .12, .20)
        p(tumbo(1), 3.80, .40, .3); p(cacareo((0, .17, .38), .50, 1.0), G[3], .98, 0, .4); p(escudazo(1.3, .3), 4.46, .44); p(risita_(9, 89), 4.55, .44, -.2); p(habla(.5, [(0, 300), (1, 220)], [(0, 'a'), (1, 'a')], ronco=.2, talla=1.3, sem=59).view(Voz), 4.6, .0); [p(habla(.10, [(0, 340 - 8*i), (1, 260 - 6*i)], [(0, 'a'), (1, 'a')], aire=.3, sopla=.6, ronco=.2, talla=1.3, sem=61 + i).view(Voz), 4.80 + .109*i, .40, .2) for i in range(7)]; p(ella('¿jm?', .28, 'dice', 60, .84), 5.45, .80)
    if clip == 'Golpe_fuerte': p(golpazo(1.0), .02, .95, 0, .3); p(escudazo(1.0, .4), .02, .44); p(quejido(.24, 62, 1.2, 'a', 'o'), .04, .66); p(coc(2, .17, 1.12).view(Voz), .36, 1.30, 0, .4); p(plumas_(3), .30, .34); p(escudazo(1.4, .25), .54, .44); p(hum_(1.0, .24, 63), .74, .34); p(risita_(4, 90), 1.0, .40, -.2); p(hum_(.9, .3, 64), 1.40, .46)
    if clip == 'Aturdida_loop': [p(coc(i, .11, 1.25 + .1*(i % 3)).view(Voz), .12 + .30*i, .42, .6*math.sin(i*1.05), .4) for i in range(6)]; [p(campanita(n_, .6), .05 + .5*i, .20, .4*math.sin(i*2), .4) for i, n_ in enumerate(('B5', 'A5', 'F#5', 'A5'))]; p(quejido(.7, 65, .72, 'o', 'u'), .30, .50); p(quejido(.6, 66, .66, 'u', 'o'), 1.30, .40)
    if clip == 'Celebra':
        [p(cuerno_(n_, d), a, .92, 0, .55) for a, n_, d in ((1.00, 'D4', .25), (1.30, 'D4', .25), (1.60, 'F#4', .25), (1.90, 'A4', .25), (2.20, 'D5', .84))]; p(trueno(1.0, 1.5, 22), 2.24, .72, -.2, .5); p(trueno(1.2, 1.2, 23), 2.62, .42, .3, .5); [p(caja(.7), 1.0 + .15*i, .16) for i in range(8)]
        p(pop(380, .16), 3.10, 1.15); p(coc(1, .12, 1.0).view(Voz), 3.09, .5); p(tumba(1.9), 3.42, .40); p(hum_(1.4, .34, 67), 3.55, .64); p(tobogan(900, 700, .3, .02, 5), 3.95, .14); [p(tin(2700, .05), a, .20) for a in (4.50, 4.86)]; p(plumas_(2), 4.98, .50); p(ella('na-die vio na-da', 1.02, 'dice', 68, .92), 4.98, .95); p(silbidito(), 5.2, .24, -.2, .3); p(pio(0, .9), 6.02, .36)
    if clip == 'Muerte':
        p(golpazo(1.0), .04, .90, 0, .3); p(quejido(.5, 69, 1.3, 'a', 'o'), .08, .80); p(acero(.8, .7), .30, .30); p(quejido(.5, 70, .9, 'o', 'u'), .60, .46); p(tumba(1.2), .95, .70); p(escudazo(.8, .9), 1.02, .56, -.1, .4); p(tumbo(1), 1.56, .34); p(papel(1.15, 5), 1.68, .50); p(rueda(1.1, 1.6, 57), 1.70, .16); p(ardi('¿bru-nil-da?', .62, 'pregunta', 71, .96), 2.20, .56, -.1)
        p(luz_(('B4', 'F#5', 'B5'), 2.2), 3.05, .84, 0, .6); [p(campanita(n_, 1.2), 3.05 + .09*i, .40, .2*(-1)**i, .5) for i, n_ in enumerate(('B4', 'C#5', 'D5', 'F#5', 'B5'))]; p(brillitos(), 3.15, .40, 0, .5); p(fogonazo(), 4.35, .44, -.2, .5); [p(campanita(n_, 1.4), 4.40 + .12*i, .34, -.1*i, .6) for i, n_ in enumerate(('F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5'))]; p(ardi('e-ras tú', .80, 'dulce', 72, .84), 4.45, .80, -.1, .4)
        p(ella('ah', .80, 'dulce', 73, 1.05), 5.60, .46, 0, .6); [p(aletazo(1.15 + .05*i, i), 5.76 + .34*i, .46 - .05*i, -.1*i, .6) for i in range(6)]; p(luz_(('F#5', 'B5'), 2.0), 5.70, .40, -.2, .6); p(plumas_(1), 7.9, .20); p(ardi('snif', .30, 'dice', 74, .9), 8.7, .30, -.1); p(plumas_(3), 9.3, .16, -.1)


# ------------------------------------------------------------------------------ la música
CUM = [[('B4', 0, 2), ('F#5', 2, 1)], [('E5', 0, 1.5), ('D5', 1.5, .5), ('C#5', 2, 1)], [('D5', 0, 2), ('A4', 2, 1)], [('B4', 0, 3)], [('G4', 0, 1), ('B4', 1, 1), ('D5', 2, 1)], [('F#5', 0, 2), ('E5', 2, 1)], [('D5', 0, 1), ('C#5', 1, 1), ('A4', 2, 1)], [('B4', 0, 3)]]          # el tema de la cumbre (propio)
ACU = [('B2', (0, 3, 7)), ('F#2', (0, 3, 7)), ('D2', (0, 4, 7)), ('G2', (0, 4, 7)), ('G2', (0, 4, 7)), ('D2', (0, 4, 7)), ('A2', (0, 4, 7)), ('B2', (0, 3, 7))]
g_ = lambda a, b, c: [(a, 0, .5), (b, .5, 1/6), (c, 2/3, 1/3)]          # el galope: puntillo, semicorchea, corchea
EXA = [g_('B3', 'B3', 'D4') + [('F#4', 1, 1), ('E4', 2, 1)], g_('D4', 'D4', 'E4') + [('F#4', 1, 1), ('C#4', 2, 1)], g_('G4', 'F#4', 'E4') + [('D4', 1, 1), ('B3', 2, 1)], g_('C#4', 'D4', 'E4') + [('F#4', 1, 2)], g_('F#4', 'F#4', 'G4') + [('A4', 1, 1), ('F#4', 2, 1)], g_('G4', 'G4', 'A4') + [('B4', 1, 1), ('G4', 2, 1)], g_('A4', 'G4', 'F#4') + [('E4', 1, 1), ('C#4', 2, 1)], g_('D4', 'C#4', 'A#3') + [('B3', 1, 2)]]          # el examen (propio)
AEX = [('B2', (0, 3, 7)), ('F#2', (0, 3, 7)), ('G2', (0, 4, 7)), ('F#2', (0, 4, 7)), ('D2', (0, 4, 7)), ('E2', (0, 3, 7)), ('A2', (0, 4, 7)), ('B2', (0, 3, 7))]
WAG = [g_('B3', 'F#3', 'B3') + [('D4', 1, 1), ('B3', 2, 1)], g_('D4', 'B3', 'D4') + [('F#4', 1, 1), ('D4', 2, 1)], g_('F#4', 'D4', 'F#4') + [('A4', 1, 1), ('A3', 2, 1)], g_('D4', 'A3', 'D4') + [('F#4', 1, 2)]]          # el motivo de La cabalgata de las valkirias (Wagner, 1870)
AWA = [('B2', (0, 3, 7)), ('B2', (0, 3, 7)), ('D2', (0, 4, 7)), ('D2', (0, 4, 7))]
def tema(M, t0, t1, tipo, vol, desde=0, frena=0.0):
    """tipo: cumbre (arpa, flauta y cornos), cuna (arpa sola), puente (coro y campanas), examen (al galope: timbales, cuerdas y metales) o cabalgata (el motivo de Wagner, con todo)."""
    P = dict(cumbre=.46, cuna=.52, puente=.50, examen=.46, cabalgata=.46)[tipo]; k = desde; b = t0
    while b + 3*P*.4 < t1 + .02:
        Pk = P*(1 + frena*(k - desde)); q = lambda x, a, v, pan=0.0, rev=.30: M.poner(x, b + a*Pk, v*vol, pan, rev) if b + a*Pk < t1 - .05 else None; corta = lambda d, a: max(.08, min(d*Pk, t1 - b - a*Pk + .05)); c = k % (4 if tipo == 'cabalgata' else 8); r_, ac = (lambda z: (nota(z[0]), z[1]))((AWA if tipo == 'cabalgata' else (AEX if tipo == 'examen' else ACU))[c])
        if tipo in ('cumbre', 'cuna', 'puente'):
            [q(punteo(frec(r_ + 12 + x), 1.3, .8), a, .30 if tipo != 'puente' else .22, -.25 + .1*j) for j, (a, x) in enumerate(((0, 0), (.5, ac[2]), (1, 12), (1.5, 12 + ac[1]), (2, 12 + ac[2]), (2.5, 24)))]
        if tipo == 'cumbre':
            [q(flauta(frec(nota(s)), corta(d, a)*.96, .8), a, .40, .12, .5) for s, a, d in CUM[c]]; [q(metal(frec(r_ + 12 + x), corta(2.9, 0), .45), 0, .10, .3, .5) for x in (0, 7)]; c >= 4 and [q(cuerdas(frec(nota(s) - 12), corta(d, a), .6), a, .20, -.15, .4) for s, a, d in CUM[c]]
        if tipo == 'cuna': [q(campanita(s, 1.5), a, .40, .1, .5) for s, a, d in CUM[c]]; q(cuerdas(frec(r_ + 12), corta(3, 0), .4), 0, .14, .1, .4)
        if tipo == 'puente':
            [q(coro(frec(nota(s)), corta(d, a), .8, vocal='a'), a, .36, .0, .6) for s, a, d in CUM[c]]; [q(coro(frec(r_ + 24 + x), corta(3, 0), .6, vocal='o' if False else 'a'), 0, .11, .2*(-1)**j, .6) for j, x in enumerate(ac)]; [q(campanita(s, 1.4), a, .22, .2, .6) for s, a, d in CUM[c]]; [q(cuerdas(frec(r_ + 12 + x), corta(3, 0), .6), 0, .16, -.1, .4) for x in (0, 7)]
        if tipo in ('examen', 'cabalgata'):
            W = tipo == 'cabalgata'; q(timpani(frec(r_) if frec(r_) > 70 else frec(r_ + 12), .9), 0, .44); [q(taiko((1.05, 1.3, 1.2)[j], .26), i + a, (.34 if i == 0 else .22) if j == 0 else .16) for i in range(3) for j, a in enumerate((0, .5, 2/3))]; [q(caja(.6), a, .16, .1) for a in (1, 2)]; q(bajo(frec(r_ + 12), corta(2.8, 0), .9), 0, .34)
            for i in range(3):          # las cuerdas que suben corriendo, como viento
                S_ = [0, ac[1], ac[2], 12, 12 + ac[1], 12 + ac[2]]; [q(cuerdas(frec(r_ + 36 + x), .11, .6, corto=True), i + j/6, .085 + .02*W, .35, .3) for j, x in enumerate(S_)]
            for s, a, d in (WAG if W else EXA)[c]:
                f = frec(nota(s)); x = corta(d, a)*.97; q(metal(f, x, .95), a, .40 if W else .27, .15, .35); q(metal(f/2, x, .8), a, .20 if W else .12, -.2, .3); q(cuerdas(f*2, x, .8), a, .17, -.15, .35); W and q(metal(f*2, x, .8), a, .13, .3, .4)
            if W: q(crash(.6), 0, .16 if c % 2 == 0 else .0, .2, .5); [q(coro(frec(r_ + 36 + x), corta(2.9, 0), .8, vocal='a'), 0, .11, 0, .5) for x in (0, 7)]
            elif c in (3, 7): q(coro(frec(r_ + 36), corta(2.8, 0), .7, vocal='a'), 0, .16, 0, .5)
        b += 3*Pk; k += 1

def aire(seg): n = int(seg*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n, 92), 220, 1000)*(.45 + .35*np.sin(TA*t/6.1) + .2*np.sin(TA*t/2.7)) + .30*paso_banda(ruido(n, 93), 1100, 1500)*(.5 + .5*np.sin(TA*t/7.9))**3)          # el viento de la cumbre
def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); nom = [e['clip'] for e in ESC]; s = lambda n, a=0.0: float(t0[nom.index(n)]) + a
    for i, e in enumerate(ESC): efectos(S, e['clip'], float(t0[i]), d[i], e.get('ini', 0.0))
    S.poner(aire(total + .3), 0, .085, 0, .2)
    for a, b, tipo, v, k in ((.30, s('Cuento', .1), 'cumbre', .72, 0), (s('Lista', .4), s('Lista', 5.3), 'cumbre', .50, 4), (s('Duerme_loop', .1), s('Duerme_loop', 3.55), 'cuna', .80, 0), (s('Caminar_loop'), s('Volar_loop'), 'examen', .52, 0), (s('Volar_loop'), s('Volar_loop', 3.55), 'cabalgata', .62, 0), (s('Te_vio', 1.62), s('Tres_estocadas'), 'examen', .42, 0),
                             (s('Tres_estocadas'), s('Picada', .95), 'examen', .60, 2), (s('Picada', 2.0), s('Rayo_en_la_lanza', .4), 'examen', .60, 0), (s('Rayo_en_la_lanza', 1.10), s('El_telar', .35), 'examen', .56, 4), (s('Muro_de_escudos', .5), s('Ojo_de_aguila', .15), 'examen', .56, 2), (s('Ojo_de_aguila', .75), s('Huevo_de_trueno', .5), 'examen', .42, 6), (s('Huevo_de_trueno', 2.05), s('Lluvia_de_lanzas', 3.6), 'examen', .50, 0), (s('La_cabalgata', 2.36), s('La_cabalgata', 6.35), 'cabalgata', 1.0, 0),
                             (s('Rabieta', 1.75), s('Rabieta', 3.72), 'examen', .60, 4), (s('Celebra', .15), s('Celebra', 1.0), 'examen', .34, 3)): tema(M, a, b, tipo, v, k)
    iM = nom.index('Muerte'); tema(M, float(t0[iM]) + 1.6, float(t0[iM + 1]) + .2, 'cuna', .62, 0, .04); tema(M, float(t0[iM + 2]) + .05, total - .1, 'puente', .86, 0, .02)
    for a, L in ((0.9, ('B3', 'F#4')), ): [M.poner(cuerdas(frec(nota(q)), 1.5, .5), s('Muerte', a), .16, (-.2, .2)[j], .5) for j, q in enumerate(L)]
    ir = respuesta_sala(2.1, .40, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); x = sfx*.95 + mus*du*.90; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2)          # lo que quedó bajito sube hasta 7 dB
    x = x*np.minimum(1, (total - t)/.8).clip(0, 1); return dominar(paso_alto(x, 32), -17.3, .84)

def junta(salida, crf='30'):
    import valkiria_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=0.69:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/valkiria_*.ogg y su volumen en indice.json
class Corrido:
    """Una mezcla que adelanta o atrasa lo que le ponen: `va` lleva del segundo de la animación al del juego (None = eso no suena)."""
    def __init__(s, Z, va): s.Z, s.va = Z, va
    def poner(s, x, t, v=1.0, pan=0.0, rev=.2): t = s.va(t); t is not None and s.Z.poner(x, t, v, pan*.6, rev*.55)

CONTACTO = .5225          # a cuántos segundos del aviso llega su golpe normal (0,95 x 0,55): igual que contacto_voz en aguila_valkiria.gd
def _estocada(Z): p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO; p(acero(1.0, .3), .10, .24); p(lanzazo(0), c - .10, .95); p(golpe(0), c, .86); p(ella('ja', .20, 'grita', 91, .92), c - .06, .50)
def _barrido(Z): p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO; p(acero(.8, .3), .12, .22); p(fuu(.32, 260, 3200, .75), c - .20, .95); p(golpe(1), c, .80); p(acero(1.05, .4), c, .42); p(ella('ha', .22, 'grita', 92, .88), c - .06, .46)
def _escudazo(Z): p = lambda x, t, v=.5, rev=.15: Z.poner(x, t, v, 0, rev); c = CONTACTO; p(fuu(.20, 300, 2400), c - .16, .52); p(escudazo(1.0, .8), c, .95); p(golpe(2), c, .66); p(ella('ju', .20, 'grita', 93, .95), c - .05, .44)
def _aparece(Z):
    p = lambda x, t, v=.5, rev=.3: Z.poner(x, t, v, 0, rev); [p(aletazo(.90 + .05*i, i), .10 + .30*i, .70 + .08*i) for i in range(4)]; p(silba(2600, 900, .60), .30, .34); p(aletazo(.75, 3), 1.22, .9); p(golpazo(.8), 1.36, 1.05, .35); p(trueno(.85, 1.3, 24), 1.36, .95, .45); p(rayo_(1), 1.36, .60); p(clavada(1), 1.40, .50)
    p(acero(1.0, .5), 1.85, .34); p(hum_(1.1, .34, 94), 1.95, .50)
def _al_juego(clip):
    from valkiria_juego import al_juego
    return lambda t: al_juego(clip, t)
# nombre -> (clip, segundos, cómo se corre, a cuánto tiene que sonar en LUFS). Los golpes grandes, como los del murciélago y el oso; las gracias, bajito
JUEGO = {**{'valkiria_' + n: (c, d, None, v) for n, c, d, v in (('tres', 'Tres_estocadas', 2.5, -22), ('media_luna', 'Media_luna', 2.7, -22), ('trineo', 'Trineo', 3.6, -21.5), ('picada', 'Picada', 3.6, -21), ('alas', 'Golpe_de_alas', 2.4, -22), ('trenzas', 'Latigo_de_trenzas', 2.6, -22),
           ('lanza', 'Lanza_que_vuelve', 3.0, -22), ('rayo', 'Rayo_en_la_lanza', 3.2, -21), ('runas', 'Runas_de_trueno', 3.5, -21.5), ('telar', 'El_telar', 3.7, -21.5), ('escudos', 'Muro_de_escudos', 2.9, -21.5), ('ojo', 'Ojo_de_aguila', 3.7, -21), ('huevo', 'Huevo_de_trueno', 4.0, -21.5), ('lluvia', 'Lluvia_de_lanzas', 4.0, -21),
           ('cabalgata', 'La_cabalgata', 6.4, -20.5), ('rabieta', 'Rabieta', 5.5, -20.5), ('celebra', 'Celebra', 6.3, -25), ('burla', 'Burla', 3.7, -25), ('lustra', 'Lustra', 6.2, -32), ('cuento', 'Cuento', 5.5, -32), ('lista', 'Lista', 6.8, -32), ('canto', 'Canto', 6.5, -30), ('siesta', 'Duerme_loop', 4.4, -36))},
         'valkiria_te_vio': ('Te_vio', 2.9, lambda t: t/1.15, -23), 'valkiria_digno': ('Digno', 3.4, 'Digno', -22), 'valkiria_muere': ('Muerte', 6.6, 'Muerte', -22.5), 'valkiria_aparece': (_aparece, 2.6, None, -24),
         'valkiria_estocada': (_estocada, 1.0, None, -23.5), 'valkiria_barrido': (_barrido, 1.0, None, -23.5), 'valkiria_escudazo': (_escudazo, 1.1, None, -23.5),
         'valkiria_herido_1': (lambda Z: Z.poner(quejido(.30, 95, 1.05, 'a', 'o'), 0, .8), .46, None, -25.5), 'valkiria_herido_2': (lambda Z: Z.poner(quejido(.24, 96, 1.22, 'e', 'a'), 0, .8), .40, None, -25.5), 'valkiria_herido_3': (lambda Z: Z.poner(coc(3, .15, 1.10).view(Voz), 0, .9), .34, None, -26),
         'valkiria_paso': (lambda Z: (Z.poner(pisada(0), 0, .8), Z.poner(acero(1.6, .12), .02, .18)), .26, None, -36), 'valkiria_aletazo': (lambda Z: (Z.poner(aletazo(.80, 0), 0, .9), Z.poner(aletazo(.84, 1), .90, .8)), 1.30, None, -31)}

def _lufs(ruta):
    import re
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s*(-?[\d.]+) LUFS', o)[-1])
def para_el_juego(solo=()):
    import json
    base = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); ir = respuesta_sala(1.0, .42, 9); vol = {}
    for n, (clip, seg, va, meta) in JUEGO.items():
        if solo and n not in solo: continue
        Z = Mezcla(seg + .5, False); W = Corrido(Z, _al_juego(va) if isinstance(va, str) else va or (lambda t: t))
        if callable(clip): clip(W)
        else: efectos(W, clip, 0.0, 12.0 if va else seg)
        x = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.8).mean(0); x = paso_alto(x, 38)[:int(seg*SR)]; f = min(int(.12*SR), len(x)//3); x[-f:] *= np.linspace(1, 0, f)**1.5
        if meta > -30: r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)          # lo bajito sube un poco: en el teléfono no se oiría
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(base, n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{n:24s} {len(x)/SR:5.2f} s  {l:6.1f} LUFS  {vol[n]:6.1f} dB', flush=True)
    d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol); open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(sys.argv[2:]); sys.exit()
    if sys.argv[1:2] == ['pista']: import valkiria_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) if re.fullmatch(r'-?[\d.]+', q) else q for q in sys.argv[4:]])*.8, sys.argv[2])
