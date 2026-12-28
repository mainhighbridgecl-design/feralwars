"""Sonido de la película del Dragón Esmeralda: su voz (grave, con otra una octava abajo), el rugido, el corazón, el cristal que crece y se quiebra, el aliento de luz
(coro y vidrio, nada de chispazos), los pasos que hacen temblar el piso y el huevo que contesta. La música es propia: un motivo de seis notas, una por cada rayo de la
esmeralda (re, la, si bemol, la, fa, mi). Suena solemne cuando abre las alas, lento en la pena, al galope en la pelea, y en mayor es la canción de cuna del huevo.
python3 esmeralda_sonido.py pista salida.wav   |   python3 esmeralda_sonido.py efecto salida.wav nombre [args]"""
import sys, os, re, math, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
for d in (os.environ.get('GVP', os.path.dirname(os.path.abspath(__file__)) + '/../..') + '/herramientas', AQ + '/../herramientas', AQ):
    if os.path.isdir(d + '/audio'): sys.path[:0] = [d, d + '/audio']; break
from sinte import *; from voces import habla; from scipy import signal
TA = 2*math.pi; FB = 82.0
N = lambda s: int(max(1, round(s*SR))); tt = lambda s: np.arange(N(s))/SR
def pico(x, v=1.0): x = np.asarray(x, float); return x/max(1e-9, np.abs(x).max())*v
def env(s, a, r, c=1.0): t = tt(s); return np.minimum(1, t/max(a, 1e-3))*np.clip((s - t)/max(r, 1e-3), 0, 1)**c
def cae(s, k): return np.exp(-tt(s)/k)
def rui(s, f1, f2, sem=0): return pico(paso_banda(np.random.default_rng(sem).standard_normal(N(s)), f1, min(f2, 16000)))
def junto(*P):
    n = max((N(t) if t > 0 else 0) + len(x) for t, x, *_ in P); y = np.zeros(n)
    for t, x, *v in P: i = N(t) if t > 0 else 0; y[i:i + len(x)] += np.asarray(x)*(v[0] if v else 1)
    return y
def mix(*P): return junto(*[(0, *(p if isinstance(p, tuple) else (p, 1))) for p in P])
def sen(f0, f1, s, k=1.0): t = np.linspace(0, 1, N(s))**k; f = f0*(f1/f0)**t; return np.sin(TA*np.cumsum(f)/SR)
def dist(x, g): return np.tanh(np.asarray(x)*g)/math.tanh(g)
def barre(x, f0, f1, ancho=.7, tr=24):
    """Ruido que pasa: filtro que se mueve de f0 a f1."""
    n = len(x); y = np.zeros(n); w = n//tr + 1; ven = np.hanning(2*w)
    for i in range(-1, tr + 1):
        a, b = i*w, (i + 2)*w; f = f0*(f1/f0)**min(1, max(0, (i + 1)/tr)); q = x[max(0, a):min(n, b)]
        if len(q) < 32: continue
        z = paso_banda(np.concatenate([np.zeros(64), q]), f*(1 - ancho/2), min(16000, f*(1 + ancho)))[64:]; o = max(0, -a); y[max(0, a):min(n, b)] += z*ven[o:o + len(q)]
    return pico(y)

# ------------------------------------------------------------------ su garganta
def garganta(s, tono, voc, amp, ronco=.8, talla=.70, sem=1, aire=.25, tiembla=30, sub=.6):
    """La voz del dragón: habla grave, otra una octava abajo, y un ronquido que tiembla. Tiene cuerpo entre 300 y 2500 Hz para que se oiga en un teléfono."""
    a = habla(s, tono, voc, amp=amp, aire=aire, ronco=ronco, talla=talla, sem=sem); a = np.pad(a, (0, max(0, N(s) - len(a))))[:N(s)]; b = habla(s, [(u, f*.502) for u, f in tono], voc, amp=amp, aire=aire*.5, ronco=ronco, talla=talla*.94, sem=sem + 7); t = tt(s)[:len(a)]; r = np.random.default_rng(sem + 3)
    tr = 1 + .45*np.sin(TA*tiembla*t + 2.2*np.sin(TA*3.1*t) + np.interp(t, np.arange(0, s + .1, .03), r.normal(0, .9, len(np.arange(0, s + .1, .03))))); e = np.interp(np.linspace(0, 1, len(a)), [q[0] for q in amp], [q[1] for q in amp]); g = rui(s, 260, 2600, sem + 5)[:len(a)]*e*tr
    return pico(dist(pico(mix(a, (b, sub), (g*np.abs(a).max(), .55)))*tr**.6, 1.9))
def rugido(s=2.0, g=1.0, sem=1):
    """Entra de golpe, se abre en «aaa», se quiebra y cae en un ronquido."""
    A = garganta(s, [(0, 92*g), (.07, 168*g), (.35, 150*g), (.7, 112*g), (1, 62*g)], [(0, 'o'), (.10, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.04, 1), (.55, .95), (.8, .6), (1, 0)), 1.0, .66, sem, .5, 34, .8)
    B = garganta(s, [(0, 200*g), (.10, 330*g), (.4, 280*g), (1, 130*g)], [(0, 'a'), (.5, 'e'), (1, 'a')], ((0, 0), (.06, .8), (.45, .7), (.75, .2), (1, 0)), .9, .80, sem + 20, .6, 47, .4)
    gr = pico(rui(s, 500, 5200, sem + 9)*(.5 + .5*np.abs(np.sin(TA*29*tt(s))))*env(s, .03, s*.6)); lo = sen(74*g, 38*g, s)*env(s, .03, s*.5)
    return pico(dist(mix((A, 1), (B, .42), (gr, .34), (lo, .5)), 1.5))
def grunido(s=.9, g=1.0, sem=3): return garganta(s, [(0, 58*g), (.4, 70*g), (1, 50*g)], [(0, 'o'), (.5, 'u'), (1, 'o')], ((0, 0), (.18, .8), (.6, 1), (1, 0)), .9, .70, sem, .35, 23, .9)
def aspira(s=.7, sem=4): return pico(barre(np.random.default_rng(sem).standard_normal(N(s)), 380, 1900, .9)*env(s, s*.7, .06))
def resopla(s=.6, sem=5): return pico(mix(barre(np.random.default_rng(sem).standard_normal(N(s)), 1500, 420, 1.0)*env(s, .04, s*.8), (grunido(s, .9, sem), .35)))
def dice(txt, s, forma='dice', sem=11, f=1.0):
    """Frase por sílabas ('la-dro-nes'), con su consonante, para que casi se le entienda."""
    S = [q for q in re.split(r'[\s\-]+', re.sub(r'[¡!¿?.,«»…]', '', txt.lower())) if q]; n = len(S); D = np.array([1.0]*(n - 1) + [1.5]); D = D/D.sum()*s; P = []; t = 0; cu = dict(dice=lambda u: 1.12 - .26*u, grita=lambda u: 1.75 - .30*u, triste=lambda u: 1.02 - .20*u)[forma]
    for i, q in enumerate(S):
        m = re.match(r'(ch|[bcdfghjklmnñpqrstvxyz]*)([aeiouáéíóúü]+|y)([a-zñ]*)', q); c, v, k = m.groups() if m else ('', 'a', ''); v = v.translate(str.maketrans('áéíóúüy', 'aeiouui')); d = D[i]; f0 = FB*f*cu(i/max(1, n - 1)); a = t
        if c[:1] in 'szcxfj' and c: P.append((t, rui(.085, 2400, 8200, sem + i)*env(.085, .02, .03), .20)); a += .055
        elif c[:1] in 'ptkqbdgv' and c: P.append((t, rui(.022, 700, 4800, sem + i)*cae(.022, .007), .42)); a += .02
        nas = ([(0, 'n' if c[-1:] in ('n', 'ñ') else 'm')] if c[-1:] in ('m', 'n', 'ñ') else []); V_ = nas + [((.16 if nas else 0) + (.84 if nas else 1)*j/max(1, len(v)), z) for j, z in enumerate(v)] + [(1, 'n' if k[-1:] in ('n', 'm') and k else v[-1])]; L = max(.09, t + d - a + (.07 if i < n - 1 else .10))
        P.append((a, garganta(L, [(0, f0*1.03), (.4, f0), (1, f0*.90)], V_, ((0, 0), (.10, 1), (.72, .85), (1, 0)), .75 if forma == 'grita' else .42, .74, sem + i*3, .22, 27, .7), 1.0 if forma != 'triste' else .85))
        if k[-1:] in ('s', 'z') and k: P.append((t + d - .06, rui(.12, 3000, 8600, sem + 40 + i)*env(.12, .02, .07), .17))
        t += d
    return pico(junto(*P))
# ------------------------------------------------------------------ su cuerpo y la montaña
def pum(f=60, s=.6, g=1.0): return pico(mix((sen(f*2.6, f, s, .35)*cae(s, s*.30), 1), (rui(s, 180, 1500, 7)*cae(s, .07), .8*g), (rui(.03, 1200, 7000, 8)*cae(.03, .008), .5*g)))
def roca(s=.9, k=0):
    r = np.random.default_rng(200 + k); return pico(junto(*[(float(r.uniform(0, 1)**1.8*s*.8), rui(.06, 350 + 900*r.random(), 2200 + 3600*r.random(), 210 + k*31 + i)*cae(.06, .012 + .014*r.random()), float(r.uniform(.25, 1))) for i in range(int(22*s))]))
def golpazo(g=1.0, k=0): return pico(mix((pum(46, 1.2, g), 1), (pum(96, .5, g), .7), (roca(1.1, k), .42), (rui(1.1, 90, 520, 220 + k)*cae(1.1, .30), .55)))
def paso(k=0): return pico(mix((pum(62 + 6*(k % 3), .42), 1), (roca(.25, k), .22), (rui(.16, 260, 1700, 230 + k)*cae(.16, .035), .5)))
def ala(g=1.0, k=0): s = .62; return pico(mix((barre(np.random.default_rng(240 + k).standard_normal(N(s)), 160*g, 900*g, 1.1)*env(s, .16, .38), 1), (sen(120*g, 48*g, .4)*env(.4, .10, .25), .55), (rui(s, 1500, 5200, 250 + k)*env(s, .22, .3)*(.5 + .5*np.abs(np.sin(TA*17*tt(s)))), .16)))
def fuu(s=.4, f0=500, f1=3200, sem=6): return pico(barre(np.random.default_rng(sem).standard_normal(N(s)), f0, f1, .8)*env(s, s*.45, s*.4))
def corazon(g=1.0): return pico(junto((0, pum(52*g, .26, .35), 1), (.19, pum(44*g, .30, .30), .72)))
def derrumba(s=1.6, k=0): return pico(mix((rui(s, 60, 420, 260 + k)*env(s, .05, s*.8), 1), (roca(s, k + 3), .5)))
# ------------------------------------------------------------------ esmeralda: vidrio y campanas
def vidrio(f, s=.8, v=1.0): t = tt(s); return sum(a*np.sin(TA*f*k*t + k)*np.exp(-t/(s*d)) for k, a, d in ((1, 1, .34), (2.74, .55, .20), (5.21, .30, .12), (8.6, .14, .07)))*v*np.minimum(1, t/.002)
PENTA = [587.3, 698.5, 880, 932.3, 1174.7, 1396.9, 1760, 1864.7, 2349.3, 2793.8, 3520]
def crece(s=.6, k=0, n=14):
    """Cristal que sale del piso: crujido que sube y se vuelve campana."""
    r = np.random.default_rng(300 + k); return pico(junto((0, barre(r.standard_normal(N(s)), 500, 5200, .7)*env(s, s*.6, s*.3), .30), (0, roca(s*.8, 300 + k), .5), *[(s*(i/n)**.8, vidrio(PENTA[min(10, int(i/n*8) + r.integers(3))], .5 + .5*r.random()), .16 + .18*i/n) for i in range(n)]))
def quiebra(s=1.1, k=0, n=26): r = np.random.default_rng(320 + k); return pico(junto((0, rui(.05, 1500, 11000, 321 + k)*cae(.05, .012), 1), (0, pum(120, .3), .5), *[(float(r.random()**2*s*.6), vidrio(float(r.uniform(1500, 6200)), .18 + .4*r.random()), float(r.uniform(.10, .34))) for _ in range(n)]))
def tintin(k=0, s=1.2, v=1.0): r = np.random.default_rng(340 + k); return pico(junto(*[(i*.045, vidrio(PENTA[(k + i*2) % 11]*(2 if i % 3 == 0 else 1), s), .5*.86**i) for i in range(6)]))*v
def rayo(s=1.4, k=0, base=146.8):
    """El aliento: un acorde de vidrio y coro con aire adentro; suave por los bordes, sin chasquidos."""
    t = tt(s); x = sum(np.sin(TA*base*m*t*(1 + d) + 2.0*np.sin(TA*base*m*t*.5) + p)/q for m, q, d, p in ((1, 1, 0, 0), (1.004, 1, 0, 1), (2, 1.6, .001, 2), (3, 2.2, 0, 3), (4.01, 2.8, 0, 1), (6, 4, 0, 2))); br = sum(np.sin(TA*f*t + 3*np.sin(TA*5.3*t + i))*.10 for i, f in enumerate((1174.7, 1760, 2349.3, 3520)))
    return pico(dist(mix((x, .5), (br, 1.0), (rui(s, 700, 6500, 350 + k)*(.75 + .25*np.sin(TA*11*t)), .8), (rui(s, 90, 420, 351 + k), .6)), 1.1)*env(s, .06, .22))
def carga(s=1.0, k=0):
    t = tt(s); u = t/s; return pico(mix((np.sin(TA*np.cumsum(110*2**(2.2*u))/SR)*u**1.5, .5), (barre(np.random.default_rng(360 + k).standard_normal(N(s)), 400, 5200, .6)*u**2, .6), (sum(np.sin(TA*np.cumsum(f*(1 + .5*u))/SR)*u**2 for f in (880, 1174.7, 1760)), .25))*np.clip((s - t)/.04, 0, 1))
def huevo(f=1.0, v=1.0): return pico(junto((0, vidrio(1174.7*f, 1.3), .8), (0, vidrio(1760*f, 1.0), .35), (0, sen(150, 90, .2)*cae(.2, .06), .6), (.0, coro(587.3*f, .9, .6, vocal='o')*env(.9, .05, .7)[:len(coro(587.3*f, .9, .6, vocal='o'))] if False else np.zeros(8), .2)))*v
def tac(k=0): return pico(mix((rui(.05, 900, 7000, 370 + k)*cae(.05, .010), 1), (vidrio(2300 + 330*k, .25), .5), (pum(170, .10), .4)))
def aviso(): return pico(mix((np.sin(TA*330*tt(.22))*cae(.22, .07), 1), (np.sin(TA*311*tt(.22))*cae(.22, .07), .7), (rui(.22, 900, 2600, 375)*cae(.22, .05), .25)))
# ------------------------------------------------------------------ el gato
def patitas(k=0): return pico(mix((rui(.05, 500, 3600, 380 + k % 7)*cae(.05, .014), 1), (sen(210, 120, .05)*cae(.05, .02), .5)))
def acero(f=1.0, s=.6): return pico(mix((vidrio(1860*f, s), .6), (vidrio(2830*f, s*.8), .5), (rui(.02, 2500, 11000, 390)*cae(.02, .006), .9)))
def topon(k=0): return pico(mix((pum(130, .22), 1), (rui(.12, 600, 5200, 395 + k)*cae(.12, .03), .8)))
def viento(s, sem=9): t = tt(s); r = np.random.default_rng(sem); g = np.arange(0, s + 2, 1.4); return pico(paso_banda(r.standard_normal(N(s)), 240, 1300)*(.55 + .45*np.interp(t, g, r.random(len(g)))))

# ------------------------------------------------------------------ cuándo suena cada cosa (segundos de la toma)
def efectos(S, T, FINES):
    def p(n, x, t, v=.5, pan=0.0, rev=.22):
        a, b = FINES[n]
        if a - .02 <= t < b: S.poner(np.asarray(x), T[n] + t - a, v, pan, rev)
    corre = lambda n, t0, t1, v=.16, paso_=.115: [p(n, patitas(i), t0 + i*paso_, v, -.1, .1) for i in range(int((t1 - t0)/paso_))]
    n = 'a1_dormido'; [p(n, huevo(.5, 1)*.5, .3 + 1.7*i, .26, -.05, .5) for i in range(3)]; p(n, pico(rui(1.9, 120, 900, 401)*env(1.9, .8, .9))*.8, .2, .34, .15, .3); p(n, resopla(1.3, 402), 2.35, .30, .15, .3); p(n, pico(rui(1.6, 120, 900, 403)*env(1.6, .8, .7)), 3.7, .32, .15, .3); corre(n, .1, 3.6, .30, .30)
    n = 'a2_ojo_verde'; p(n, tintin(2, 1.6), .15, .30, 0, .6); [p(n, corazon(), .35 + 1.15*i, .55) for i in range(2)]
    n = 'a3_ojo_oro'; p(n, grunido(1.3, .9, 410), .50, .42, 0, .3); p(n, acero(.6, 1.2), .80, .16, 0, .6); p(n, corazon(1.1), 1.0, .6); p(n, resopla(.6, 411), 1.65, .45)
    n = 'a4_levanta'; p(n, derrumba(2.2, 1), .5, .42); p(n, grunido(1.4, 1.0, 412), .75, .55, 0, .35); p(n, paso(0), 1.35, .75); p(n, paso(1), 2.05, .75); p(n, paso(2), 2.72, .95); p(n, ala(.8, 1), 1.9, .5); p(n, dice('o-tra vez', .62, 'dice', 11, .92), 2.72, .85, .1, .35); p(n, dice('la-dro-nes', .88, 'dice', 14, .90), 3.52, .95, .1, .35)
    n = 'a5_titulo'; p(n, ala(.7, 2), .95, 1.0, 0, .4); p(n, golpazo(1, 4), 1.34, .55, 0, .4); p(n, fuu(.7, 300, 2600, 413), 1.05, .5)
    n = 'a6_rugido'; p(n, aspira(.75, 414), .20, .55); p(n, dice('va-yan-se', .78, 'grita', 24, 1.12), .96, 1.5, .05, .4); p(n, rugido(.8, 1.0, 5), .94, .55, .05, .4); p(n, rugido(1.6, 1.0, 1), 1.66, 1.35, .05, .5); p(n, derrumba(1.8, 2), 1.05, .5); p(n, acero(.9, .4), 1.1, .14, -.3)
    n = 'b4_desconfia'; [p(n, aspira(.22, 420 + i), .95 + .32*i, .62, .1) for i in range(5)]; p(n, grunido(.8, 1.0, 421), .15, .35); p(n, resopla(.7, 422), 2.68, .95, .1, .3); p(n, patitas(1), 2.8, .4); p(n, patitas(2), 2.95, .4)
    n = 'b2_orgullo'; [p(n, tintin(i*2, 1.0), .88 + .55*i, .24, -.2 + .1*i, .6) for i in range(3)]; p(n, resopla(.9, 424), .2, .34); p(n, grunido(.8, .9, 425), 2.4, .4)
    n = 'b1_ternura'; p(n, pico(rui(1.7, 300, 2100, 426)*env(1.7, .35, 1.1)), .95, .42, .1, .3); p(n, grunido(.9, .85, 427), 2.7, .20); p(n, huevo(1.0), 4.15, .80, -.1, .7); p(n, huevo(1.334), 4.42, .66, -.1, .7); p(n, dice('mm', .5, 'triste', 428, 1.05), 4.95, .40); [p(n, corazon(.9), .3 + 1.5*i, .28) for i in range(3)]
    n = 'b3_pena'; p(n, pico(rui(1.8, 160, 1100, 430)*env(1.8, .5, 1.2)), 1.6, .40, 0, .5); p(n, garganta(1.7, [(0, 92), (.3, 100), (1, 62)], [(0, 'u'), (1, 'o')], ((0, 0), (.3, .8), (1, 0)), .35, .8, 431, .3, 18, .6), 2.1, .42, 0, .6); p(n, tintin(4, 1.8), 1.7, .22, -.1, .7)
    n = 'b5_desprecio'; p(n, resopla(1.0, 433), 1.22, 1.0, .1, .3); p(n, grunido(.7, 1.05, 434), .2, .3); p(n, acero(1.3, .3), 1.45, .22, -.2)
    for i, n in enumerate(('01_zarpazo', '02_dentellada', '03_coletazo', '04_derrumbe', '05_aletazo', '06_embestida', '07_picada', '08_bajo_la_garra', '09_aliento', '10_raices', '11_lluvia', '12_prisma', '13_muralla', '14_estrella', '15_reflejo', '16_corazon')): p(n, aviso(), {'07_picada': 1.0, '11_lluvia': .95, '12_prisma': .55, '15_reflejo': .6, '16_corazon': .6}.get(n, .24), .30, 0, .3)
    n = '01_zarpazo'; p(n, grunido(.8, 1.1, 440), .25, .55); p(n, fuu(.34, 350, 2600, 441), 1.06, 1.0); p(n, golpazo(.8, 5), 1.26, .85); p(n, topon(0), 1.28, .9); p(n, topon(1), 1.80, .45, -.4)
    n = '02_dentellada'; p(n, grunido(.8, 1.2, 442), .25, .6); p(n, fuu(.25, 500, 2400, 443), 1.0, .8); p(n, pico(mix((tac(3), 1), (pum(150, .2), .9), (rui(.09, 700, 5200, 444)*cae(.09, .02), 1))), 1.20, 1.25); p(n, grunido(.6, .9, 445), 1.3, .6); p(n, patitas(3), 1.47, .5, -.3)
    n = '03_coletazo'; p(n, fuu(.9, 180, 1500, 446), 1.0, 1.2, .1); [p(n, roca(.3, 40 + i), 1.06 + .1*i, .28, .4 - .1*i) for i in range(7)]; p(n, golpazo(.6, 6), 1.42, .5, -.1); p(n, patitas(4), 1.88, .5, -.2)
    n = '04_derrumbe'; p(n, rugido(1.0, 1.15, 450), .45, .70); p(n, golpazo(1.1, 7), 1.45, 1.5, 0, .4); p(n, crece(.5, 1), 1.47, .55); p(n, derrumba(1.3, 3), 1.5, .6); p(n, topon(2), 2.02, .5, -.4); p(n, quiebra(.6, 1), 2.6, .22)
    n = '05_aletazo'; p(n, ala(.75, 3), .55, .6); p(n, ala(.6, 4), 1.08, 1.4, 0, .3); p(n, pico(viento(1.4, 451)*env(1.4, .08, 1.2)), 1.25, .95); p(n, golpazo(.5, 8), 1.27, .4); p(n, acero(1.0, .3), 1.3, .2, .3)
    n = '06_embestida'; [p(n, pico(mix((roca(.25, 60 + i), 1), (rui(.2, 300, 1900, 452 + i)*env(.2, .05, .12), 1))), k, .55) for i, k in enumerate((.32, .68))]; p(n, resopla(.5, 454), .75, .7); [p(n, paso(i), 1.12 + i*.13, .95, .3 - .08*i) for i in range(8)]; p(n, rugido(.9, 1.1, 455), 1.12, .75); p(n, derrumba(.8, 4), 2.02, .6); corre(n, .55, 1.35, .22)
    n = '07_picada'; p(n, ala(.6, 5), .48, 1.1); p(n, golpazo(.6, 9), .62, .6); [p(n, ala(.8, 6 + i), 1.05 + .52*i, .55, .1) for i in range(3)]; p(n, pico(sen(1500, 260, .55)*env(.55, .3, .05)*.4 + fuu(.55, 2600, 500, 456)[:N(.55)]), 2.42, .85); p(n, rugido(.6, 1.3, 457), 2.38, .5); p(n, golpazo(1.1, 10), 2.95, 1.55, 0, .4); p(n, crece(.5, 2), 2.97, .5); p(n, derrumba(1.0, 5), 3.0, .55); corre(n, 2.0, 2.85, .22)
    n = '08_bajo_la_garra'; p(n, grunido(.9, 1.0, 458), .3, .5); p(n, fuu(.3, 300, 1500, 459), .98, .7); p(n, golpazo(.9, 11), 1.25, 1.15); p(n, topon(3), 1.27, .7); p(n, grunido(1.1, .85, 460), 1.45, .85, .1); [p(n, vidrio(1400 + 180*(i % 3), .25)*.7, 1.5 + .16*i, .10, .1*(-1)**i) for i in range(6)]; p(n, resopla(.6, 461), 2.3, .7); p(n, fuu(.25, 700, 2400, 462), 2.62, .3)
    n = 'f1_huevo'; p(n, topon(4), .62, .8, -.2); p(n, acero(.8, .6), .64, .35, -.2); [p(n, huevo(.75), .30 + .55*i, .55, .1, .6) for i in range(4)]; [p(n, corazon(1.25), .30 + .55*i, .6) for i in range(4)]
    n = 'f2_furia'; [p(n, corazon(1.0 + .1*i), .3 + .52*i - .04*i*i, .7 + .1*i) for i in range(4)]; p(n, grunido(1.5, 1.0, 470), .4, .55); p(n, aspira(.7, 471), 1.3, .8); p(n, carga(.9, 1), 1.18, .5); p(n, golpazo(1.2, 12), 2.1, 1.4, 0, .5); p(n, dice('a e-lla no', 1.0, 'grita', 21, 1.10), 2.12, 1.6, 0, .4); p(n, rugido(.8, .92, 6), 2.08, .55, 0, .5); p(n, rugido(1.9, .92, 9), 2.98, 1.35, 0, .6); p(n, crece(.7, 3, 18), 2.14, .6, 0, .5); p(n, derrumba(2.2, 6), 2.2, .6)
    n = '09_aliento'; p(n, aspira(.8, 472), .42, .6); p(n, carga(.95, 2), .42, .55); p(n, rayo(1.55, 1), 1.32, 1.15, .2, .35); [p(n, crece(.32, 10 + i, 7), 1.45 + .15*i, .34, .5 - .11*i) for i in range(9)]; p(n, tintin(1, 1.2), 2.9, .2, 0, .6); corre(n, 1.0, 2.75, .20)
    n = '10_raices'; p(n, grunido(.8, .95, 474), .25, .6); p(n, golpazo(.9, 13), 1.12, 1.05); [p(n, crece(.5, 20 + i, 14), 1.13 + .2*i, .85 - .1*i, (-.2, .1, -.5)[i]) for i in range(3)]; p(n, golpazo(.5, 14), 1.35, .45); p(n, golpazo(.5, 15), 1.55, .45); p(n, quiebra(.7, 2), 2.62, .3)
    n = '11_lluvia'; p(n, pico(mix((quiebra(.5, 3), 1), (fuu(.6, 600, 5200, 476), .8))), .66, .75); p(n, rugido(.8, 1.2, 477), .55, .35); [(p(n, pico(sen(3400, 900, .26)*env(.26, .18, .03)), q - .26, .16, (-.4, 0, .4)[i % 3]), p(n, mix((quiebra(.5, 30 + i, 9), .8), (pum(95, .3), 1)), q, .62, (-.4, 0, .4)[i % 3])) for i, q in enumerate([1.75 + .105*i for i in range(10)])]
    n = '12_prisma'; p(n, crece(.45, 4, 16), .40, .75); p(n, carga(.7, 3), .84, .5); p(n, rayo(1.3, 2), 1.55, .95, 0, .35); [p(n, rayo(1.2, 3 + i, b), 1.62, .40, (-.6, 0, .6)[i], .4) for i, b in enumerate((174.6, 220.0, 293.7))]; p(n, quiebra(1.2, 5, 36), 2.92, 1.0, 0, .4); p(n, golpazo(.7, 16), 2.92, .5)
    n = '13_muralla'; p(n, grunido(.8, .95, 479), .3, .55); p(n, golpazo(.9, 17), 1.25, 1.0); [p(n, pico(mix((paso(i), 1), (roca(.25, 80 + i), .6), (crece(.2, 40 + i, 4), .35))), 1.30 + .095*i, .80, -.4 + .09*i) for i in range(10)]; p(n, derrumba(1.2, 7), 1.35, .65); corre(n, .4, 1.1, .2)
    n = '14_estrella'; p(n, carga(.95, 4), .35, .55); p(n, golpazo(.9, 18), 1.30, .95); p(n, rayo(2.5, 7, 110.0), 1.28, .72, 0, .45); [p(n, tintin(i, 1.0), 1.45 + .36*i, .16, .5*(-1)**i, .6) for i in range(6)]; corre(n, 1.35, 3.65, .18)
    n = '15_reflejo'; p(n, tintin(3, 1.6), .30, .42, .3, .7); p(n, pico(rugido(.9, 1.1, 480)), .8, .35); p(n, fuu(.34, 350, 2600, 481), 1.62, .95); p(n, golpazo(.8, 19), 1.82, .85); p(n, fuu(.34, 900, 5200, 482), 2.52, .8, .4); p(n, pico(mix((golpazo(.7, 20), .8), (quiebra(.7, 6), 1))), 2.72, .95, .4, .4); p(n, quiebra(.9, 7, 20), 3.05, .35, .4, .5)
    n = '16_corazon'; p(n, crece(.5, 6, 16), .15, .7, -.3); [p(n, corazon(1 + .05*i), q, .7 + .07*i) for i, q in enumerate((.70, 1.45, 2.10, 2.62, 3.05, 3.38, 3.64, 3.84))]; p(n, carga(3.3, 5), .68, .75); p(n, grunido(2.6, .95, 484), 1.1, .5); p(n, golpazo(1.2, 21), 4.0, 1.7, 0, .6); p(n, rugido(1.7, .85, 13), 4.0, 1.0, 0, .6); p(n, quiebra(1.5, 8, 40), 4.12, .85, -.2, .5); p(n, derrumba(1.9, 8), 4.1, .7); p(n, pico(rui(1.8, 300, 4200, 485)*cae(1.8, .5)), 4.0, .8, 0, .5); corre(n, 1.0, 2.7, .16)
    n = 'm1_cae'; p(n, topon(5), .19, 1.1); p(n, acero(.8, 1.0), .19, .55); p(n, quiebra(.9, 9, 24), .2, .7); p(n, garganta(1.5, [(0, 150), (.15, 170), (1, 58)], [(0, 'a'), (1, 'o')], ((0, 0), (.06, 1), (1, 0)), .8, .72, 490, .4, 24, .8), .24, .95, 0, .5); [p(n, corazon(.95 - .06*i), 1.2 + .95*i, .65 - .1*i) for i in range(3)]; p(n, resopla(1.0, 491), 1.7, .45); p(n, golpazo(.6, 22), 3.4, .6)
    n = 'm2_piedra'; p(n, pico(rui(1.6, 160, 1000, 492)*env(1.6, .4, 1.1)), .3, .36, .1, .4); p(n, dice('mil a-ños', .80, 'triste', 31, .88), 1.42, .85, .1, .45); p(n, dice('cui-dán-do-te', 1.15, 'triste', 35, .84), 2.55, .85, .1, .45); p(n, dice('a-ho-ra te to-ca a ti', 1.75, 'triste', 41, .80), 4.55, .80, .1, .55)
    [p(n, corazon(.85 - .05*i), q, .5 - .09*i) for i, q in enumerate((.6, 1.9, 3.4, 5.1, 6.8))]; [p(n, crece(.7, 50 + i, 9), 4.35 + .42*i, .26, .3 - .09*i, .6) for i in range(7)]; [p(n, huevo(.5), .6 + 1.6*i, .24, -.1, .6) for i in range(5)]; p(n, tintin(0, 2.2), 7.2, .30, 0, .8); corre(n, .1, 1.9, .24, .30)
    n = 'm3_nace'; [p(n, huevo(.5, 1), q, .28, 0, .6) for q in (.2, 1.0)]; [p(n, tac(i), 1.46 + .06*i, .55 - .05*i, .05*(-1)**i, .4) for i in range(4)]; [p(n, tac(5 + i), 2.56 + .055*i, .75 - .05*i, .05*(-1)**i, .4) for i in range(5)]; p(n, quiebra(.8, 11, 22), 3.28, .85, 0, .5); p(n, huevo(2.0), 4.08, .5, 0, .7); p(n, pico(habla(.34, [(0, 420), (.4, 560), (1, 470)], [(0, 'i'), (1, 'u')], aire=.2, ronco=.3, talla=1.35, sem=495)), 4.52, .42, 0, .6)

# ------------------------------------------------------------------ música
MOT = ['D4', 'A4', 'Bb4', 'A4', 'F4', 'E4', 'D4']; CUNA = ['D5', 'A5', 'B5', 'A5', 'F#5', 'E5', 'D5']
def musica(M, T, FINES, total):
    s = lambda n, t=0.0: T[n] + t - FINES[n][0]; q = lambda x, t, v=.3, pan=0.0, rev=.35: M.poner(np.asarray(x), t, v, pan, rev) if 0 <= t < total else None; f = lambda n: frec(nota(n))
    def cama(t0, d, ns, v=.12, voc='o', arcos=True): [(q(cuerdas(f(n), d, .6), t0, v, -.35 + .7*i/max(1, len(ns) - 1), .5) if arcos else None, q(coro(f(n), d, .6, vocal=voc), t0, v*.85, .35 - .7*i/max(1, len(ns) - 1), .7) if voc else None) for i, n in enumerate(ns)]
    def linea(t0, ns, ds, ins, v=.3, pan=0.0, oct=0, rev=.4, leg=1.15):
        t = t0
        for n, d in zip(ns, ds): x = f(n)*2.0**oct; q(ins(x, d*leg, .8), t, v, pan, rev); t += d
        return t
    # el huevo que late, la cumbre
    a = s('a1_dormido'); cama(a + .2, 5.4, ('D2', 'A2', 'D3'), .13, 'u'); linea(a + 1.0, CUNA[:4], (.75, .75, .75, 1.6), campana, .15, -.2, 0, .7); cama(s('a2_ojo_verde'), 2.7, ('Bb2', 'F3', 'D4'), .11, 'a'); q(campana(f('D6'), 2.0, .7), s('a2_ojo_verde', .2), .12, 0, .8)
    a = s('a3_ojo_oro'); cama(a, 2.5, ('A1', 'E2', 'Bb2'), .15, None); [q(timpani(f('D2'), .30 + .05*i), a + .8 + .2*i, .16) for i in range(8)]
    a, b = s('a4_levanta'), s('a5_titulo', 1.32); cama(a, 2.6, ('D2', 'A2', 'F3'), .15, 'o'); cama(a + 2.5, b - a - 2.5, ('C2', 'G2', 'E3', 'Bb3'), .16, 'o'); k = int((b - a - 2.2)/.09); [q(timpani(f('A1') if i < k*.7 else f('D2'), .25 + .7*i/k), a + 2.2 + .09*i, .10 + .22*(i/k)**1.5) for i in range(k)]; q(platillo_inverso(1.4, .6), b - 1.4, .35)
    q(timpani(f('D2'), 1.0), b, .75); q(bombo(1.0), b, .6); q(crash(.8), b, .30); cama(b, 1.75, ('D2', 'A2', 'D3', 'F3', 'A3', 'D4'), .17, 'a'); cama(b + 1.7, .95, ('Bb1', 'F2', 'D3', 'F3', 'Bb3', 'D4'), .17, 'a'); cama(b + 2.6, 1.5, ('A1', 'E2', 'C#3', 'E3', 'A3', 'C#4'), .17, 'a')
    linea(b + .05, MOT, (.42, .82, .26, .42, .42, .42, 1.1), metal, .42, .1); linea(b + .05, MOT, (.42, .82, .26, .42, .42, .42, 1.1), metal, .30, -.2, -1)
    a = s('a6_rugido'); cama(a, .9, ('D2', 'A2', 'Eb3'), .16, None); [q(timpani(f('D2'), .5 + .06*i), a + .1 + .11*i, .22) for i in range(8)]; cama(a + 2.3, 1.1, ('D2', 'A2'), .12, 'o')
    # lo que siente
    a = s('b4_desconfia', .1); [q(pizz(f(n), .5, .8), a + .46*i, .40, -.1) for i, n in enumerate(('D2', 'A2', 'Eb3', 'D3', 'Bb2', 'A2', 'C#3', 'D2'))]; linea(a + .9, ('A3', 'Bb3', 'A3'), (.7, .5, 1.3), clarinete, .24, .2)
    a = s('b2_orgullo'); cama(a, 1.8, ('D2', 'A2', 'F3', 'A3'), .13, 'o'); cama(a + 1.75, 1.8, ('Bb1', 'F2', 'D3', 'Bb3'), .13, 'a'); linea(a + .25, MOT[:5], (.55, .9, .35, .6, 1.2), metal, .34, .15, -1); q(timpani(f('D2'), .7), a, .35)
    a = s('b1_ternura'); cama(a, 2.9, ('D3', 'F#3', 'A3'), .085, 'u'); cama(a + 2.85, 2.9, ('G2', 'D3', 'B3'), .085, 'u'); linea(a + .3, CUNA, (.5, .85, .3, .55, .5, .5, 1.4), campana, .22, -.1, 0, .8); [q(punteo(f(n), 1.6, .6), a + .28*i, .16, .3, .6) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3', 'G3', 'D4', 'G4', 'B4', 'D5', 'B4', 'G4', 'D4', 'A3', 'D4', 'F#4'))]
    a = s('b3_pena'); cama(a, 2.3, ('D2', 'A2', 'F3'), .13, 'o'); cama(a + 2.2, 1.3, ('G2', 'D3', 'Bb3'), .13, 'o'); cama(a + 3.4, 1.3, ('A2', 'E3', 'C#4'), .13, 'o'); linea(a + .3, MOT, (.8, 1.1, .4, .7, .5, .5, .6), cuerdas, .30, .1, -1, .6)
    a = s('b5_desprecio'); [q(pizz(f(n), .5, .8), a + .40*i, .36) for i, n in enumerate(('D2', 'F2', 'A2', 'D2', 'Bb1', 'A1', 'D2'))]; q(metal(f('D2'), 1.2, .6), a + 1.2, .30)
    # la pelea
    def pelea(t0, t1, bpm, AC, fuerte, cori, kmot=0):
        B = 60/bpm; bar = 4*B; n = int(math.ceil((t1 - t0)/bar - 1e-6))
        for b in range(n):
            a = t0 + b*bar; ra, ac = AC[b % len(AC)]; queda = lambda t: t < t1 - .02
            for i, d in enumerate((0, 0, 7, 0, 12, 0, 8 if ac[1] != 'M' else 9, 7)): (q(cuerdas(f(ra)*2**(d/12), B*.62, .9, corto=True), a + i*B/2, .30*(1.2 if i % 4 == 0 else .9), -.25, .2) if queda(a + i*B/2) else None)
            for i, (b_, v) in enumerate(((0, 1), (.75, .5), (1.5, .75), (2, .9), (2.75, .5), (3, .6), (3.5, .7))): (q(timbal(78 if i % 3 == 0 else 104, v), a + b_*B, .46*v*fuerte, (-.3, .3)[i % 2], .3) if queda(a + b_*B) else None)
            (q(bombo(1), a, .42*fuerte), q(timpani(f(ra) if f(ra) > 55 else f(ra)*2, .8), a, .28*fuerte))
            if b % 4 == 0: q(crash(.6), a, .16)
            L = min(bar, t1 - a)
            if L > .4: ns = ac[2]; [q(cuerdas(f(x), L, .55), a, .085, .4 - .25*i, .5) for i, x in enumerate(ns)]; ([q(coro(f(x), L, .75, vocal='a' if b % 2 else 'o'), a, .125, -.4 + .27*i, .7) for i, x in enumerate(ns)] if cori else None)
            if (b + kmot) % 4 in (0, 1) and L > bar*.9:
                m = MOT[:4] if (b + kmot) % 4 == 0 else MOT[4:] + ['D4']; ds = (B, 1.5*B, .5*B, B) if (b + kmot) % 4 == 0 else (B, B, 2*B, 0); [linea(a, [x for x, d in zip(m, ds) if d], [d for d in ds if d], metal, .30*fuerte, .2, o, .35, .95) for o in ((0, -1) if fuerte > 1 else (0,))]
            for i in range(8): (q(platillo_cerrado(.35 + .2*(i % 2 == 0)), a + i*B/2, .10, .3, .1) if queda(a + i*B/2) else None)
    Dm, Bb, C_, Gm, A_, Eb = ('D2', ('D', 'm', ('A3', 'D4', 'F4'))), ('Bb1', ('Bb', 'M', ('Bb3', 'D4', 'F4'))), ('C2', ('C', 'M', ('G3', 'C4', 'E4'))), ('G1', ('G', 'm', ('Bb3', 'D4', 'G4'))), ('A1', ('A', 'M', ('A3', 'C#4', 'E4'))), ('Eb2', ('Eb', 'M', ('Bb3', 'Eb4', 'G4')))
    pelea(T['01_zarpazo'], s('f1_huevo', .60), 132, [Dm, Dm, Bb, C_, Dm, Dm, Gm, A_], 1.0, False)
    a = s('f2_furia'); cama(a, 1.9, ('D2', 'Eb2', 'A2'), .10, 'u'); q(platillo_inverso(1.6, .7), a + .3, .45); b = s('f2_furia', 2.1); q(bombo(1), b, .7); q(crash(.9), b, .32); cama(b, 2.6, ('D2', 'A2', 'D3', 'F3', 'A3', 'Eb4'), .15, 'a')
    pelea(s('f2_furia', 4.6), s('16_corazon', .55), 144, [Dm, Eb, Dm, C_, Bb, Eb, A_, A_], 1.25, True, 0)
    a, b = s('16_corazon', .55), s('16_corazon', 3.97); L = b - a; [q(cuerdas(f(n), L/4*1.05, .8), a + L/4*i, .17, -.3 + .3*j, .4) for i, ac in enumerate((('D2', 'A3', 'D4'), ('Eb2', 'Bb3', 'Eb4'), ('F2', 'C4', 'F4'), ('G2', 'D4', 'G4'))) for j, n in enumerate(ac)]; [q(coro(f(n), L/4*1.05, .9, vocal='a'), a + L/4*i, .19, 0, .7) for i, n in enumerate(('D4', 'Eb4', 'F4', 'G4'))]
    t, i = a, 0
    while t < b - .05: u = (t - a)/L; q(timbal(80 + 40*u, .5 + .5*u), t, .30 + .40*u, .3*(-1)**i, .3); q(cuerdas(f('D2')*(1 + (i % 2)), .14, .9, corto=True), t, .22, -.2, .2); t += .24 - .14*u; i += 1
    q(platillo_inverso(1.8, .9), b - 1.8, .55)
    # el final
    a = s('m1_cae', .9); linea(a, MOT[:4], (.8, 1.0, .4, .8), cuerdas, .30, .1, -1, .7); cama(a, 2.9, ('D2', 'A2'), .10, 'u')
    a = s('m2_piedra'); [cama(a + t, d + .1, ac, .125, v) for t, d, ac, v in ((0, 2.0, ('Bb1', 'F2', 'D3', 'Bb3'), 'o'), (2.0, 2.0, ('F2', 'C3', 'A3'), 'o'), (4.0, 2.1, ('G1', 'D3', 'Bb3', 'D4'), 'a'), (6.1, 2.2, ('A1', 'E3', 'A3', 'D4'), 'a'))]; linea(a + .2, MOT, (1.0, 1.3, .5, 1.1, 1.0, 1.0, 1.9), cuerdas, .32, -.1, 0, .7); linea(a + 4.2, CUNA[:4], (.9, 1.1, .5, 1.3), campana, .13, .2, 0, .9)
    a = s('m3_nace'); cama(a + .1, 3.0, ('D3', 'A3'), .07, 'u'); b = s('m3_nace', 4.30); q(platillo_inverso(1.0, .4), b - 1.0, .22); cama(b, 1.9, ('D2', 'A2', 'D3', 'F#3', 'A3', 'D4'), .15, 'a'); linea(s('m3_nace', 3.75), ('A5', 'B5', 'D6'), (.28, .27, 1.4), campana, .30, 0, 0, .9); [q(punteo(f(n), 2.0, .8), b + .05*i, .22, .2, .7) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'))]; q(timpani(f('D2'), .6), b, .30)

def pista(ruta, solo=None):
    import json; Z = json.load(open(os.environ.get('TIEMPOS', '/tmp/tiempos.json'))); T, F, total = Z['T'], {k: tuple(v) for k, v in Z['F'].items()}, Z['total']; S, M = Mezcla(total + .5, False), Mezcla(total + .5, False); efectos(S, T, F); S.poner(viento(total + .2, 9), 0, .07, 0, .2); musica(M, T, F, total); ir = respuesta_sala(2.4, .42, 9); out = []
    for Q in (S, M): moj = np.array([signal.oaconvolve(Q.envio[c], ir[c])[:Q.n] for c in range(2)]); out.append(Q.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 5); du = 1/(1 + np.clip(e, 0, 1.2)*2.2); x = sfx*.95*(solo != 'musica') + mus*du*1.0*(solo != 'efectos'); n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR
    r = np.sqrt(paso_bajo((x**2).mean(0), .8).clip(1e-9)); m = np.sqrt((x**2).mean()); x = x*np.clip((m*.75/np.maximum(r, m*.10))**.45, 1.0, 2.2); x = x*np.minimum(1, (total - t)/.5).clip(0, 1); guardar(dominar(paso_alto(x, 30), -16.0, .84), ruta); print('pista', round(total, 2))
if __name__ == '__main__':
    if sys.argv[1] == 'pista': pista(sys.argv[2], *sys.argv[3:4])
    else: guardar(np.stack([globals()[sys.argv[3]](*[float(q) if re.fullmatch(r'-?[\d.]+', q) else q for q in sys.argv[4:]])]*2)*.8, sys.argv[2])
