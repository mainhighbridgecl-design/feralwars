"""Sonido del video del Tigre Muay Thai y de su desafío con la Pantera: la tormenta, sus ocho armas, los dos rugidos y la música.

La música es propia y sale de una sola idea: una escala de ocho notas a la que siempre le falta la octava. Ocho la sube en cada ataque, y donde tendría que llegar la última nota llega el golpe.
La octava suena una sola vez: cuando pierde y el rayo le llena la raya vacía. Ahí la escala por fin llega arriba y todo pasa de menor a mayor.
Tocan los tambores del templo, cuerdas graves, bronces, un coro sin palabras, una cuerda frotada tailandesa, gongs y una campana. En el desafío, los tambores de la Pantera contestan desde el otro lado.
El compás se estira unos centésimos para que cada golpe grande caiga justo en el pulso (rejilla).
Lo usa tigre_video.py junta. Escuchar una escena sola: python3 herramientas/tigre_sonido.py escena 25 salida.wav
Medir lo que no se puede escuchar: python3 herramientas/tigre_sonido.py mide pista.wav
"""
import math, os, subprocess, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar
from ardilla_sonido import pico, pop, madera, fuu, ras, pum as _pum, cachetada, estira, paso_
from comando_sonido import une_, porrazo, trapo, caida, tela, crac_
from zorrillo_sonido import plaf, en, R_
import pantera_sonido as PS
from pantera_sonido import corta, garg, paja, puno_s, codo_s, rodilla_s, canilla_s, pisa_s, filo, soga_s, toma_aire, nariz, sonoridad, _reloj, klong, ching
import tigre_ataques as K, tigre_clips as VI, tigre_pelea as PE, desafio_clips as DC
G = K.GOLPES; _GU = {}
def una(f):
    """Los sonidos que se repiten se hacen una sola vez."""
    def g(*a, **k):
        c = (f.__name__, a, tuple(sorted(k.items())))
        if c not in _GU: _GU[c] = np.nan_to_num(f(*a, **k))
        return _GU[c].copy()
    return g
_e = lambda n, seg: np.exp(-np.arange(n)/SR/seg)          # se apaga en ese tiempo
def pum(f0=150, f1=46, seg=.40, br=1400): return corta(_pum(f0, f1, seg, br), seg*.5)          # el golpe grave, sin el chasquido con que terminaba
def _marco(n, a=.01, b=.05): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.clip((n/SR - t)/b, 0, 1)

# ------------------------------------------------------------------------------ las notas
PASO = 7/60          # la cuarta parte del pulso: 128 por minuto, el de sus cinco golpes de la rabieta
RE = 73.416; nt = lambda s: RE*2.0**(s/12)          # medios tonos desde el re grave
CUENTA = (0, 2, 3, 5, 7, 8, 11); OCTAVA = 12          # las siete notas, y la que falta
RITMO = (1.5, .5, 1, 1, 1.5, .5, 1)          # cómo se canta despacio: siete tiempos y un silencio
AC = dict(re=(0, 3, 7), mib=(1, 5, 8), fa=(3, 7, 10), sol=(5, 8, 12), la=(7, 11, 14), sib=(8, 12, 15), do=(10, 14, 17), RE=(0, 4, 7), SOL=(5, 9, 12), LA=(7, 11, 14))

# ------------------------------------------------------------------------------ los instrumentos
@una
def tambor(k=0, v=1.0):
    """El tambor del templo, y no lo toca uno solo: varios mazos que caen casi juntos. 0 es el más grande y 3 el más chico."""
    f = (57, 82, 120, 172)[k]; n, t = T((1.5, 1.1, .8, .5)[k]); y = np.zeros(n); r = R_(70 + k); d = (.36, .27, .19, .12)[k]
    for j in range((5, 4, 3, 3)[k]):
        a = int(r.uniform(.003, .017)*SR)*(j > 0); q = f*r.uniform(.975, 1.03); x = sum(A*np.sin(2*np.pi*np.cumsum(q*m*(1 + .62*np.exp(-t/.020)*(m < 2)))/SR + j + m)*np.exp(-t/(D*d)) for m, A, D in ((1, 1.0, 1.0), (1.59, .60, .60), (2.14, .46, .46), (2.65, .34, .34), (3.16, .25, .26), (4.06, .16, .18), (5.4, .10, .12)))
        x += .62*paso_banda(ruido(n, 90 + 7*j + k), 260, (2300, 2900, 3700, 4800)[k])*np.exp(-t/.012) + .36*paso_banda(ruido(n, 50 + j), 120, 760)*np.exp(-t/.050); y[a:] += x[:n - a]*r.uniform(.6, 1)
    return pico(np.tanh(pico(y)*2.0)*_marco(n, .0008, .10))*v
@una
def aro(k=0, v=1.0): return pico(mix(madera((980, 1240, 760)[k % 3], .06), ras(.03, 4200)*.35))*v          # el palo contra el borde
@una
def gong_(s=0, seg=3.4, v=1.0):
    """Un gong grande y oscuro: el golpe es redondo y después florece."""
    f = nt(s); n, t = T(seg); x = sum(a*np.sin(2*np.pi*f*r*t*(1 + .004*np.exp(-t/.05)) + p)*np.exp(-t/(d*seg*.40))*(1 - .7*np.exp(-t/q)) for r, a, d, p, q in ((.5, .40, 1.1, 0, .01), (1, 1.0, 1.0, .3, .01), (1.006, .55, .9, 1, .02), (1.48, .34, .6, .6, .06), (2.0, .56, .62, .2, .05), (2.42, .40, .5, .9, .10), (3.02, .34, .42, .4, .14), (4.1, .26, .34, .5, .18), (5.6, .18, .26, .2, .22), (7.3, .12, .18, .8, .24)))
    return pico(mix(x, .30*corta(golpe_seco(f*1.5, f*.8, .8, .4, 1500), .4)))*v*_marco(n, .001, .5)
@una
def campana_(s=24, seg=2.6, v=1.0):
    """La campana del templo."""
    f = nt(s); n, t = T(seg); x = sum(a*np.sin(2*np.pi*f*r*t + p)*np.exp(-t/(d*seg*.42)) for r, a, d, p in ((.5, .50, 1.3, 0), (1, 1.0, 1.0, .4), (1.003, .5, .95, 1), (1.19, .40, .75, .7), (1.5, .30, .6, .2), (2, .70, .55, .5), (2.51, .28, .40, .1), (2.67, .25, .36, .9), (3.01, .30, .30, .3), (4.17, .20, .20, .6), (5.43, .14, .14, .8))); return pico(x*_marco(n, .0012, .4) + .22*pico(paso_banda(ruido(n, 31), 1800, 7000)*np.exp(-t/.006)))*v
@una
def chelo(s, seg=.10, v=1.0):
    """Cuerdas graves, arco corto y con rabia."""
    m = int(.05*SR); return pico(mix(cuerdas(nt(s), seg, .95, corto=True), .60*cuerdas(nt(s + 12), seg, .85, corto=True), .030*pico(paso_banda(ruido(m, 3), 1200, 5200)*_e(m, .012))))*v
@una
def cuerdas_(ss, seg, v=1.0, entra=.10): x = pico(sum(cuerdas(nt(s), seg, .85)[:int((seg + .40)*SR)] for s in ss)); return x*np.minimum(1, np.arange(len(x))/SR/entra)*v
@una
def tiemblan(ss, seg, v0=.15, v1=1.0, hz=12.5):
    """Las cuerdas tiritando, cada vez más fuerte: algo viene."""
    n, t = T(seg); x = sum(np.pad(cuerdas(nt(s), seg, .95), (0, n))[:n] for s in ss); x = paso_alto(x, 90)*(.35 + .65*np.abs(np.sin(np.pi*hz*t + .6*np.sin(2*np.pi*3.1*t)))**.8)*(v0 + (v1 - v0)*(t/seg)**1.7); return pico(x*_marco(n, .03, .02))*max(v0, v1)
@una
def bronce(s, seg, v=1.0, golpea=True):
    """Tres cornos y uno una octava abajo. golpea: ataca fuerte, se agacha y vuelve a crecer."""
    n, t = T(seg + .12); u = np.clip(t/seg, 0, 1); e = np.minimum(1, t/.028)*((.46 + .54*np.exp(-t/.13) + .42*u**2) if golpea else np.minimum(1, .25 + t/(seg*.55)))*np.clip((seg + .12 - t)/.12, 0, 1); x = np.zeros(n)
    for f, a, c in ((nt(s), 1.0, -6), (nt(s), 1.0, 0), (nt(s), .9, 7), (nt(s - 12), .8, 3)):
        q = f*2**(c/1200)*(1 - .035*np.exp(-t/.030))*(1 + .0035*np.clip((t - .3)/.4, 0, 1)*np.sin(2*np.pi*(5.1 + .1*c)*t)); ph = 2*np.pi*np.cumsum(q)/SR + c; br = .30 + .85*e**1.6
        for k in range(1, 26):
            if f*k > 9000: break
            w = f*k; x += a*np.sin(k*ph)*k**-.72*np.exp(-(k - 1)*.17/br)*(1 + .9*math.exp(-((w - 720)/420)**2) + .5*math.exp(-((w - 1500)/600)**2))
    return pico(np.tanh(x/np.std(x)*.55)*e)*v
@una
def voces_(ss, seg, v=1.0, vocal='o', entra=.12): x = pico(sum(coro(nt(s), seg, .9, vocal=vocal)*(1.0 if s < 24 else .7) for s in ss)); n = len(x); return x*np.minimum(1, np.arange(n)/SR/entra)*v
def arco(L, v=1.0, sem=1, aire=.05):
    """La cuerda frotada, la que canta: pasa de nota en nota resbalando. L = [(desde, hasta, medio tono)] en segundos."""
    r = R_(sem); fin = max(b for _, b, _ in L) + .14; n = int(fin*SR); t = np.arange(n)/SR; f = np.zeros(n); a = np.zeros(n); u = L[0][2] - 1.0
    for i, (t0, t1, g) in enumerate(L):
        i0, i1 = int(t0*SR), min(n, int(t1*SR)); m = i1 - i0
        if m <= 0: continue
        q = np.arange(m)/SR; f[i0:i1] = g + (u - g)*np.exp(-q/.026) + np.clip((q - .17)/.28, 0, 1)*.22*np.sin(2*np.pi*5.4*q + r.uniform(0, 6)); a[i0:i1] = (1 - .42*np.exp(-q/.030))*(1 + .20*np.sin(np.pi*np.clip(q/(t1 - t0), 0, 1))); u = g
    va = a <= 0; f[va] = np.interp(np.flatnonzero(va), np.flatnonzero(~va), f[~va]); k = np.hanning(int(.014*SR)*2 + 1); k /= k.sum(); a = np.convolve(np.pad(a, len(k)//2), k, 'valid')[:n]; ph = 2*np.pi*np.cumsum(nt(f)*(1 + .0022*np.interp(t, np.arange(0, fin + .1, .05), r.standard_normal(len(np.arange(0, fin + .1, .05))))))/SR; hz = nt(f); x = np.zeros(n)
    for h in range(1, 27): w = h*hz; x += np.sin(h*ph + h*.9)*h**-.80*(.34 + 1.5*np.exp(-((w - 520)/190)**2) + 1.25*np.exp(-((w - 1180)/330)**2) + .95*np.exp(-((w - 2650)/620)**2) + .3*np.exp(-((w - 4100)/900)**2))*(w < 12000)
    x = x/np.std(x) + aire*8*paso_banda(ruido(n, sem + 3), 900, 5600)*(1 + .8*np.sin(ph)); return pico(x*a*np.minimum(1, t/.05)*np.minimum(1, np.maximum(0, (fin - t)/.13)))*v
@una
def gota_(s, seg=.5, v=1.0): f = nt(s); n, t = T(seg); return pico(np.sin(2*np.pi*f*t)*np.exp(-t/.16) + .42*np.sin(2*np.pi*2.98*f*t)*np.exp(-t/.045) + .20*np.sin(2*np.pi*5.9*f*t)*np.exp(-t/.016) + .12*np.sin(2*np.pi*f*2*t)*np.exp(-t/.10))*v*_marco(n, .001, .05)          # la marimba, que hace de agua
@una
def bajo_(s, seg=.22, v=1.0): n, t = T(seg + .05); f = nt(s - 12); x = np.sin(2*np.pi*f*t) + .8*np.sin(4*np.pi*f*t + .3) + .55*np.sin(6*np.pi*f*t + 1) + .35*np.sin(8*np.pi*f*t) + .2*np.sin(10*np.pi*f*t); return pico(np.tanh(x*1.2)*np.exp(-t/(seg*.8))*_marco(n, .004, .05))*v
@una
def bramido(seg=1.3, ss=(-12, -5, 0), v=1.0):
    """El golpe grave de los bronces, todos juntos y casi rotos."""
    n, t = T(seg); e = np.minimum(t/.010, 1)*np.exp(-t/(seg*.44))*np.clip((seg - t)/.14, 0, 1); x = np.zeros(n)
    for j, s in enumerate(ss):
        for c in (-9, 0, 8): f = nt(s)*2**(c/1200)*(1 - .020*np.clip(t/seg, 0, 1)); ph = 2*np.pi*np.cumsum(f)/SR + j + c; x += sum(np.sin(k*ph + k*k*.2)*k**-.62*np.exp(-(k - 1)*(.030 + .16*np.clip(t/seg, 0, 1))) for k in range(1, 34) if nt(s)*k < 5200)
    return pico(paso_alto(np.tanh(x/np.std(x)*1.0), 42)*e)*v
@una
def plato(seg=2.2, v=1.0): n, t = T(seg); return pico(paso_alto(ruido(n, 12), 3400)*np.exp(-t/(seg*.26))*np.minimum(1, t/.004) + .20*metalico(3100, seg, (1, 1.34, 1.79, 2.41, 3.1), 4)[:n])*v
@una
def viene(seg=.6, v=1.0): n, t = T(seg); return pico(paso_alto(ruido(n, 15), 2600)*(t/seg)**2.6 + .5*paso_banda(ruido(n, 16), 300, 1600)*(t/seg)**2)*v          # el aire se junta antes del golpe
@una
def hueco(v=1.0): return pico(mix(madera(392, .18), madera(618, .12)*.4, golpe_seco(196, 140, .12, .25, 1300)*.35, pum(120, 70, .22, 600)*.35))*v          # donde tendría que ir la octava
@una
def golpazo(k=1):
    """La banda entera pega junta. 1 mediano, 2 grande, 3 enorme."""
    if k == 1: return pico(mix(tambor(0), tambor(1)*.65, gong_(0, 1.2)*.22, bronce(0, .30)*.40))
    if k == 2: return pico(mix(tambor(0), tambor(1)*.70, en(.012, tambor(2))*.35, bramido(1.1)*.62, gong_(0, 2.0)*.26, plato(1.4)*.10))
    return pico(np.tanh(mix(tambor(0)*1.1, en(.010, tambor(0))*.7, tambor(1)*.75, bramido(2.0, (-12, -5, 0, 7))*.85, gong_(-12, 3.4)*.42, pum(62, 24, 1.5, 300)*.55, plato(2.6)*.16)*1.15))

# ------------------------------------------------------------------------------ la banda
def rejilla(anclas, paso=PASO):
    """Los pasos entre ancla y ancla (cortes y golpes): cada ancla cae justo en un paso. El compás se estira o se encoge apenas; entre todas las cuentas posibles gana la más pareja."""
    import itertools
    D = [b - a for a, b in zip(anclas, anclas[1:])]; C = [sorted(range(max(1, int(d/paso*.80)), int(d/paso*1.22) + 2), key=lambda n: abs(math.log(d/(paso*n))))[:4] for d in D]; mejor = None
    for q in itertools.product(*C):
        L = [math.log(d/(paso*n)) for d, n in zip(D, q)]; e = sum(x*x*min(1, d) for x, d in zip(L, D))*100 + sum((a - b)**2 for a, b in zip(L, L[1:]))*60 + sum(.05*(n % 2) for n in q[:-1])
        if mejor is None or e < mejor[0]: mejor = (e, q)
    R = [anclas[0]]
    for a, d, n in zip(anclas, D, mejor[1]): R += [a + d*(k + 1)/n for k in range(n)]
    return np.array(R)
CANTO = dict(a=((0, 7, 2), (2, 8, 1), (3, 7, 1), (4, 5, 2), (6, 3, 2), (8, 5, 2), (10, 7, 1), (11, 5, 1), (12, 3, 2), (14, 2, 2)), b=((0, 3, 3), (3, 5, 1), (4, 7, 2), (6, 8, 2), (8, 7, 3), (11, 5, 1), (12, 3, 1), (13, 2, 1), (14, -1, 2)), c=((0, 0, 1), (1, 3, 1), (2, 7, 2), (4, 8, 1), (5, 7, 1), (6, 5, 2), (8, 11, 2), (10, 8, 1), (11, 7, 1), (12, 5, 1), (13, 3, 1), (14, 2, 2)), d=((0, 7, 4), (4, 8, 2), (6, 10, 2), (8, 7, 4), (12, 5, 2), (14, 3, 2)), e=((0, 3, 4), (4, 2, 2), (6, 3, 2), (8, 5, 4), (12, 8, 2), (14, 7, 2)))          # (paso, medio tono sobre el re del medio, cuántos pasos)
def banda(Z, R, tipo, ac, vol=1.0, golpes={}, canto=None, sube_=True, sin='', lado=0.0):
    """Toca desde R[0] hasta R[-1]. ac: un acorde por tramo (cambia después de cada golpe de 2 o de 3). golpes: {segundo: tamaño}. sube_: los siete pasos antes del golpe grande son la escala, y el golpe cae donde iría la octava.
    sin: t tambores, c cuerdas, b bajo, m bronces, v voces, a arco. lado: hacia dónde se carga."""
    N = len(R) - 1; fin = R[-1]; H = {int(np.argmin(np.abs(R - h))): k for h, k in golpes.items()}; H = {h: k for h, k in H.items() if h <= N}; dt = lambda s, m: R[min(N, s + m)] - R[min(N, s)]
    def g(x, s, v, la=0.0, eco=.14):
        if 0 <= s < N and v > 0: x = np.asarray(x, float); Z.poner(corta(x[:int((fin - R[s] + .22)*SR)], .10), R[s], v*vol, float(np.clip(la + lado, -1, 1)), eco)
    gr = sorted(h for h, k in H.items() if k >= 2); corre = {h - 7 + i: i for h in gr for i in range(7) if h - 7 + i > 0 and not any(j < h and h - 7 + i <= j + 1 for j in gr)} if sube_ else {}; tr = 0; p0 = 0; ini = [0] + [h for h in gr if h < N]
    for s in range(N):
        if s in H: g(golpazo(H[s]), s, (.40, .50, .66)[H[s] - 1], 0, .24)
        if s in ini and s: tr += 1; p0 = s
        if s in ini:          # empieza un tramo: los que sostienen
            q = AC[ac[tr % len(ac)]]; sig = next((h for h in ini if h > s), N); d = R[min(N, max(s + 2, sig - (7 if sube_ and sig in gr else 0)))] - R[s]
            if d > .30:
                if 'm' not in sin: g(bronce(q[0], round(d, 2)), s, .15, -.25, .3); g(bronce(q[2], round(d, 2)), s, .10, -.12, .3)
                if 'v' not in sin: g(voces_(tuple(x + 12 for x in q), round(d, 2), 1.0, 'o'), s, .13 if tipo == 'tormenta' else .09, .2, .5)
        q = AC[ac[tr % len(ac)]]; p = (s - p0) % 16; a, b, c = q
        if s in corre:          # la escala: siete pasos y el golpe
            i = corre[s]; x = CUENTA[i]; w = .55 + .45*i/6
            if 'c' not in sin: g(chelo(x + 12, round(dt(s, 1)*.95, 2)), s, .30*w, -.10, .14); g(chelo(x, round(dt(s, 1)*.95, 2)), s, .22*w, .12, .10)
            if 'm' not in sin and i % 2 == 0: g(bronce(x + 12, round(dt(s, 2)*.9, 2)), s, .12*w, -.2, .2)
            if 't' not in sin: g(tambor(2 if i % 2 else 1), s, .17*w, .15*(-1)**i, .12); g(tambor(3), s, .10*w, -.2*(-1)**i, .1)
            if tipo == 'tormenta': g(gota_(x + 24), s, .13*w, .3, .35)
            continue
        ta = 't' not in sin
        if tipo in ('pelea', 'duelo'):
            ace = p in (0, 3, 6, 8, 11, 14)
            if ta and s not in H:
                for k, d_, v in (((0, .0, .42),) if p == 0 else ((1, 0, .22),) if p in (3, 11) else ((0, 0, .24), (2, 0, .10)) if p in (6, 14) else ((0, 0, .36),) if p == 8 else ((2, 0, .15),) if p in (5, 10) else ((3, 0, .12),) if p in (7, 12, 15) else ((1, 0, .15),) if p == 13 else ()): g(tambor(k), s, v, .22*(k - 1.4)/1.6)
                g(aro(p), s, .05 if p % 4 == 2 else .028, .35, .08); g(ching(p % 8 == 0), s, .035, -.4, .3) if p % 4 == 0 else None
            if 'c' not in sin: g(chelo((a, a, a + 12, a, a, c, a, b, a + 12, a, a, c, a, b, c, b)[p], round(dt(s, 1)*.92, 2)), s, .205 if ace else .115, -.18, .10)
            if 'b' not in sin and ace: g(bajo_(a, round(dt(s, 2), 2)), s, .17)
        elif tipo == 'tormenta':          # la mitad de rápido y el doble de grande
            if ta and s not in H:
                for k, v in (((0, .46),) if p == 0 else ((1, .30), (0, .14)) if p == 8 else ((2, .13),) if p in (6, 14) else ((3, .11),) if p in (11, 15) else ()): g(tambor(k), s, v, .22*(k - 1.4)/1.6)
            if 'c' not in sin: g(chelo(a if p % 4 else a + 12, round(dt(s, 1)*.92, 2)), s, .16 if p % 4 == 0 else .085, -.2, .12); g(gota_((a, b, c, a + 12, c, b, c, b)[p % 8] + 24, .5), s, .060 + .02*(p % 4 == 0), .35, .45)
            if 'b' not in sin and p in (0, 8): g(bajo_(a, round(dt(s, 6), 2)), s, .19)
        elif tipo == 'tambores':
            if ta and s not in H:
                for k, v in (((0, .40),) if p == 0 else ((2, .15),) if p in (2, 5, 10, 13) else ((1, .24),) if p in (3, 8, 11) else ((3, .11),) if p % 2 else ()): g(tambor(k), s, v, .3*(k - 1.4)/1.6)
                g(aro(p), s, .04, .35, .08)
        elif tipo == 'galope':
            if ta: g(tambor((1, 2, 2)[s % 3]), s, (.34, .16, .22)[s % 3], (-.15, .2, .1)[s % 3]); g(tambor(0), s, .28) if s % 6 == 0 else None
            if 'c' not in sin: g(chelo(a, round(dt(s, 1)*.92, 2)), s, .20 if s % 3 == 0 else .11, -.18, .10)
        elif tipo == 'nin':          # la banda de la Pantera: sus dos tambores y los platillos
            if ta and s not in H:
                for x, v in ((('tung', .44),) if p % 8 == 0 else (('ting', .20),) if p % 4 == 2 else (('tang', .24),) if p % 8 in (3, 6) else (('pa', .26),) if p % 8 == 4 else (('ja', .16),)): g(klong(x), s, v, -.12 if x in ('ting', 'ja') else .06)
                g(ching(p % 8 == 0), s, .06, -.2, .25) if p % 4 == 0 else None
            if 'c' not in sin: g(chelo((a, a, a + 12, a, a, c, a, b)[p % 8], round(dt(s, 1)*.92, 2)), s, .12 if p % 4 else .17, .3, .10)
            if 'b' not in sin and p in (0, 6, 8, 14): g(bajo_(a, round(dt(s, 2), 2)), s, .15, .1)
    if canto and 'a' not in sin:
        for j, h in enumerate(ini):
            L = []; lim_ = next((x for x in ini if x > h), N); lim_ -= 7 if sube_ and lim_ in gr else 0; c0 = h + (2 if j else 0)
            for a_, x, m in CANTO[canto[j % len(canto)]]:
                if c0 + a_ < min(N, lim_): L.append((R[c0 + a_] - R[c0], R[min(N, lim_, c0 + a_ + m)] - R[c0], x + 24))
            if L and L[-1][1] > .35: Z.poner(arco(L, 1.0, 5 + j), R[c0], .17*vol, .12 + lado, .32)
def nota_s(k): return CUENTA[k] if k < 7 else OCTAVA

# ------------------------------------------------------------------------------ las gargantas
@una
def ruge(seg=1.1, f=64, fuerza=1.2, sem=2):
    """El rugido de Ocho: más grave que el de la Pantera, con una segunda garganta y el pecho retumbando. Cuida el cuerpo entre 150 y 430 Hz."""
    x = mix(PS.rugido(seg, f, fuerza, sem), .55*PS.rugido(seg*.94, f*1.5, fuerza*.8, sem + 7)); n = len(x); t = np.arange(n)/SR; u = t/(n/SR); cu = paso_banda(x, 150, 430); al = paso_banda(x, 700, 3200); r = R_(sem); ti = np.interp(t, np.arange(0, seg + .1, .045), r.uniform(.5, 1, len(np.arange(0, seg + .1, .045))))
    e = np.minimum(1, t/.045)*(.62 + .38*np.sin(np.pi*np.minimum(1, u*1.55))**.7)*np.clip((1 - u)/.50, 0, 1)**1.3*(.58 + .42*np.abs(np.sin(np.pi*np.cumsum(15 + 8*u)/SR)))*ti; return pico(np.tanh((x/np.std(x) + .30*cu/np.std(cu) + .55*al/np.std(al))*.52)*e)
@una
def grunido(seg=.8, f=52, k=0): n, t = T(seg); x = PS.rugido(seg, f, .6, 5 + k); return pico(paso_bajo(x, 1300)*(.55 + .45*np.sin(2*np.pi*(21 + 2*k)*t))*_marco(n, .06, .3*seg))          # el motor que se le oye adentro
@una
def bufa(seg=.40, k=0): n, t = T(seg); return pico(paso_banda(ruido(n, 21 + k), 260, 2300)*np.minimum(1, t/.02)*np.exp(-t/(seg*.38)) + .35*paso_banda(ruido(n, 25 + k), 90, 420)*np.exp(-t/(seg*.3)))          # echa el aire por la nariz
@una
def tss(k=0): n, t = T(.17); f = (104, 116, 96, 122)[k % 4]; return pico(.9*pico(paso_banda(ruido(n, 40 + k), 1500, 6800)*np.minimum(t/.005, 1)*np.exp(-t/.045)) + .55*np.pad(garg([('e', .085, f*1.15, f*.9)], 1.0, .85, .72), (0, n))[:n])          # el aire que suelta en cada golpe, entre los dientes
@una
def jadeo_(k=0): return pico(mix(toma_aire(.30)*.5, en(.36, mix(bufa(.40, k), garg([('a', .22, 88 - 4*k, 64)], 1.0, .95, .72)*.35))))
@una
def aguanta(k=0): return garg([('m', .10, 92 + 6*k, 84), ('m', .14, 84, 66)], 1.0, .75, .72)          # recibe el golpe y no se mueve
# ------------------------------------------------------------------------------ la tormenta
@una
def truenazo(k=0, seg=2.6, cerca=1.0):
    """Un trueno: el crujido que rompe el aire y la panza que rueda y rebota en los cerros. cerca=0: solo la panza, lejos."""
    n, t = T(seg); r = R_(300 + k); e, b1, b2 = np.zeros(n), np.zeros(n), np.zeros(n)
    for j in range(int(8 + 20*cerca)): i = int(abs(r.normal(0, .060))*SR)*(j > 0); d = r.uniform(.0025, .018); m = min(n - i, int(d*6*SR)); e[i:i + m] += r.uniform(.25, .9)*np.exp(-np.arange(m)/SR/d)*(1.9 if j == 0 else 1)
    for j in range(7): a = (.02 + r.uniform(.10, .20)*j)*seg*(j > 0) + (1 - cerca)*.12; d = .24 if j == 0 else r.uniform(.10, .20)*(1 + .35*j); q = np.clip(t - a, 0, None); w = (t >= a)*(1.0 if j == 0 else r.uniform(.40, .95)*math.exp(-1.9*a/seg))*np.exp(-q/d)*np.minimum(q/(.005 + .10*(1 - cerca) if j == 0 else .035 + .025*j), 1); b1 += w*math.exp(-1.4*a/seg); b2 += w          # cada rebote en los cerros llega más tarde, más flojo y más oscuro
    cr = pico(paso_banda(r.standard_normal(n), 650, 10500)*np.minimum(e, 1.9)); me = pico(paso_banda(r.standard_normal(n), 130, 1500)*b1); bo = pico(np.tanh(pico(paso_banda(r.standard_normal(n), 34, 190)*b2)*1.5)); return pico(np.tanh((cr*1.0*cerca + me*(.30 + .60*cerca) + bo*.85)*1.05)*np.clip((seg - t)/(.35*seg), 0, 1))
@una
def zumba(k=0, seg=.32):
    """La electricidad que corre: chisporrotea y salta."""
    n, t = T(seg); r = R_(340 + k); c = int(.006*SR); g = np.repeat(r.uniform(0, 1, n//c + 1)**2.6, c)[:n]; g = np.convolve(g, np.ones(60)/60, 'same'); z = np.sign(np.sin(2*np.pi*(104 + 11*k)*t + 3*np.sin(2*np.pi*57*t))); return pico(paso_banda(z + 1.4*r.standard_normal(n), 800, 9500)*g*np.minimum(t/.002, 1)*np.exp(-t/(seg*.42)))
@una
def rayazo(k=0): return pico(np.tanh(mix(zumba(k, .30)*.9, crac_()*.55, truenazo(k, 1.0, 1.0)*.80, filo(.16, 5200, 900, .25)*.4)*1.05))          # un rayo chico, el de cada raya
@una
def gotas_s(n=8, seg=.6, k=0): r = R_(40 + k); return pico(une_(*[(pop(r.uniform(520, 1500), .055), float(a), r.uniform(.2, 1)) for a in np.sort(r.uniform(0, seg, n))]))
@una
def agua_s(f=1.0, k=0):
    """El agua que revienta contra la piedra: el golpe, la sábana que sube y las gotas que caen."""
    s = .55 + .35*f; n, t = T(s); r = R_(44 + k); x = paso_banda(r.standard_normal(n), 380, 6200)*(np.exp(-t/(.050 + .05*f)) + .32*np.minimum(1, t/.09)*np.exp(-np.clip(t - .09, 0, None)/(.13*f + .04))); return pico(mix(x/np.abs(x).max(), plaf(.8)*.55, en(.02, golpe_seco(170, 70, .18, .5, 900))*.45, en(.16, gotas_s(int(9 + 9*f), s, k))*.30))
@una
def ola_s(seg=.9, k=0, revienta=True):
    """Una ola que crece, pasa y revienta."""
    n, t = T(seg); u = t/seg; r = R_(48 + k); x = pico(soplido(seg, 180, 2100, 1.3, .68, 50 + k)) + .55*pico(soplido(seg, 900, 5600, 1.0, .74, 60 + k)) + .5*pico(paso_banda(r.standard_normal(n), 60, 300)*u**1.3*(1 - u)**.3); x = pico(x)*(.8 + .2*np.sin(2*np.pi*13*t + 2*np.sin(2*np.pi*5*t))); return pico(mix(x, en(seg*.80, agua_s(1.2, k))*.7) if revienta else x)
@una
def surtidor(seg=1.1, k=0): n, t = T(seg); r = R_(52 + k); u = t/seg; w = np.interp(t, np.arange(0, seg + .05, .021), r.uniform(.4, 1, len(np.arange(0, seg + .05, .021)))); return pico((pico(paso_banda(r.standard_normal(n), 300, 3600)) + .8*pico(paso_banda(r.standard_normal(n), 50, 260)))*w*u**1.2*_marco(n, .05, .05))          # el agua que sube y se junta
@una
def pata(k=0, v=1.0): n, t = T(.16); return pico(mix(paso_(k % 2, 118), pum(94 - 6*(k % 2), 44, .16, 700)*.70, pico(paso_banda(ruido(n, 60 + k), 900, 5600)*np.exp(-t/.032))*.42, en(.03, gotas_s(3, .10, k))*.14))*v          # pisa descalzo, pesado y en el agua
@una
def galopan(seg=1.2, k=0):
    """Los tigres de agua: cuatro patas, cada vez más cerca."""
    L, a, i = [], 0.0, 0
    while a < seg - .10: L += [(agua_s(.35, k + i % 5), a + d, (.30 + .7*a/seg)*q) for d, q in ((0, .8), (.055, 1.0), (.150, .7), (.200, .9))]; L += [(pum(104, 46, .16, 700), a + .055, (.30 + .7*a/seg)*.8)]; a += .31; i += 1
    return pico(une_(*L)[:int((seg + .3)*SR)])
@una
def ruge_agua(seg=.9, f=76, k=0): x = ruge(seg, f, 1.0, 20 + k); n = len(x); t = np.arange(n)/SR; return pico(x*(.6 + .4*np.sin(2*np.pi*19*t + 2.5*np.sin(2*np.pi*3.7*t))) + .55*pico(ola_s(seg, 3 + k, False)[:n])*np.abs(pico(x)))
@una
def piedra(k=0, seg=.6): r = R_(56 + k); return pico(une_(*[(madera(r.uniform(240, 900), .07), float(a), r.uniform(.2, 1)*(1 - a/seg)) for a in np.sort(r.uniform(0, seg*.9, 16))]))          # los pedazos de losa que saltan y caen
@una
def tiron(k=0, seg=.55): return pico(mix(soga_s(seg, 11 + k), pico(estira(seg, 44 + 5*k, 96 + 14*k))*.42, en(seg*.72, mix(tela(.12), golpe_seco(190, 90, .10, .5, 1600)))*.55))          # la soga que se aprieta
@una
def llama_(k=0): return pico(mix(PS.flama()*.8, crepitar(.5, 220, .8, 3 + k)*.4))
def lluvia(total, nivel, sem=5):
    """La lluvia: el rumor, las gotas que pegan cerca en la piedra y, de vez en cuando, un trueno muy lejos. nivel: cuánto llueve en cada centésimo de segundo."""
    n = int(total*SR); t = np.arange(n)/SR; w = np.interp(t, np.arange(len(nivel))/100, nivel); r = R_(sem); y = np.zeros((2, n))
    for c in range(2):
        z = r.standard_normal(n); y[c] = (paso_banda(z, 1100, 8200)*.55 + paso_banda(z, 260, 1100)*.75 + paso_bajo(r.standard_normal(n), 170)*.55)*w**.8
    y *= .052/np.std(y); B = [pico(mix(pop(f, .05)*.6, pico(paso_banda(ruido(int(.03*SR), 70 + i), 1500, 7500)*_e(int(.03*SR), .004)))) for i, f in enumerate((620, 760, 910, 1180, 1420, 1700))]; m = int(total*46)
    for a, f, la, v in zip(r.uniform(0, total - .2, m), r.integers(0, 6, m), r.uniform(.08, .92, m), r.uniform(.15, 1, m)**2): i = int(a*SR); x = B[f]*v*.085*w[i]**.6; y[0, i:i + len(x)] += x*(1 - la); y[1, i:i + len(x)] += x*la
    return y

# ------------------------------------------------------------------------------ los golpes: cada arma suena distinto y todas tienen algo sobre los 250 Hz, para el parlante del teléfono
@una
def puno_o(f=1.0): return pico(np.tanh(mix(puno_s(f), soga_s(.10, 9)*.18, pum(120/f, 40, .28, 800)*.45, agua_s(.4, 1)*.22)*1.25))          # el puño con soga
@una
def codo_o(): return pico(np.tanh(mix(codo_s(), madera(480, .12)*.4, pum(128, 42, .30, 900)*.5, agua_s(.4, 2)*.2)*1.25))
@una
def rodilla_o(k=0): return pico(np.tanh(mix(rodilla_s(k), pum(110 - 6*k, 30, .46, 700)*.6, agua_s(.5, 3)*.22)*1.25))
@una
def canilla_o(f=1.0): return pico(np.tanh(mix(canilla_s(f), madera(290/f, .18)*.4, agua_s(.6, 4)*.28)*1.25))
@una
def cola_o(k=0): return pico(np.tanh(mix(filo(.11, 900, 6400, .92)*.55, en(.085, mix(cachetada(), golpe_seco(300 + 40*k, 80, .16, .9, 4200)*.9, pum(120, 40, .34, 900)*.8, soga_s(.14, 12)*.3, agua_s(.6, 5)*.3)))*1.3))          # la novena: chasquido de látigo y el peso de la soga
@una
def choque(k=1.0): return pico(np.tanh(mix(madera(250, .22)*.8, madera(395, .14)*.6, golpe_seco(260, 60, .22, .95, 4200)*1.0, pum(112, 28, .70, 700)*1.1, pisa_s(1.0)*.5, crac_()*.45)*1.4*k))          # frente con frente, canilla con canilla
@una
def muerde_(): return pico(np.tanh(mix(truenazo(31, 3.0, 1.0)*1.0, choque(1.1)*.9, en(.03, crac_())*.7, en(.05, agua_s(1.6, 8))*.9, pum(74, 22, 1.4, 320)*.8, en(.02, ruge(1.3, 48, 1.5, 33))*.65)*1.0))
ARMA = dict(Volado='ppP', Tres_canillas='ccC', Paso_del_tigre='r', Codo_en_picada='tK', La_novena='nN', Clinch='rR', Codos_que_suben='kK', Caida_del_rayo='Z', Dos_olas='o', Garra_de_tormenta='g', Rayas_sueltas='eeeeeee', Juramento='P', Las_ocho='c', Cola_que_corta='o', Tigres_gemelos='g', La_octava='Xpkrcnm', Muerte='X')
def arma(q, i=0):
    return dict(p=lambda: puno_o((1.12, .98)[i % 2]), P=lambda: puno_o(.84), k=codo_o, K=lambda: pico(mix(codo_o(), canilla_o(.92)*.5)), r=lambda: rodilla_o(i), R=lambda: pico(mix(rodilla_o(2), codo_o()*.3)), c=lambda: canilla_o((1.16, 1.02)[i % 2]), C=lambda: canilla_o(.88), n=lambda: cola_o(0), N=lambda: cola_o(1), t=lambda: pico(mix(pisa_s(.8), tela(.12)*.3)), Z=lambda: pico(np.tanh(mix(codo_o(), rayazo(2)*.8, pisa_s(1.1)*.7)*1.2)), o=lambda: pico(mix(agua_s(1.3, 6), canilla_o(1.0)*.6, rayazo(3)*.35)), g=lambda: pico(np.tanh(mix(agua_s(1.8, 7), pisa_s(1.2)*.9, choque()*.6)*1.2)), e=lambda: rayazo(i), X=lambda: pico(mix(puno_s(.9), codo_s()*.5, pum(130, 40, .3, 900)*.5)), m=muerde_)[q]()
def efectos(p, i, e):
    """p(sonido, segundo del clip, volumen, lado, eco). Ocho a la izquierda (z) y el muñeco a la derecha (r); el video los da vuelta si hace falta. Lo que se ve en EVENTOS suena solo; el resto va escena por escena."""
    c = e['clip']; z, r = -.22, .28; EV = e['eventos'] if 'eventos' in e else DC.EVENTOS.get(c, ()) if e.get('duo') else PE.EVENTOS.get(c, ()); a0 = e['t0'] - .05; W = ARMA.get(c, ''); j = tr = 0; f_ = 1.0 if e.get('ataque') or c == 'Muerte' else .9
    for t, q, _, _, k in EV:
        if q == 'golpe':
            w = W[min(j, len(W) - 1)] if W else 'p'; j += 1
            if t < a0: continue
            if w not in 'Xetgm': p(filo(.24, 320, 3300 + 200*j, .82), t - .21, .24 + .16*k, z, .2)
            p(arma(w, j - 1), t - (.085 if w in 'nN' else 0), min(1.0, .56 + .28*k)*(.62 if w == 'e' else 1.15 if w in 'nNt' else 1), .06, .28)
            if w not in 'Xetomg': p(tss(j), t - .035, .20 + .09*k, z, .15)
            if w != 'X': p(trapo(), t + .01, .16 + .10*k, r, .15)
            else: p(aguanta(1), t + .02, .55, z, .25)
        elif t < a0: continue
        elif q == 'cae': p(caida(), t, .46 + .30*k, r, .3); p(paja(.3, 5), t + .02, .22, r); p(agua_s(.7, 9), t + .01, .26 + .14*k, r, .3)
        elif q == 'pie': p(pata(int(t*10) % 2), t, .34 + .26*k, z, .15)
        elif q == 'piso': p(pisa_s(1.0 + .1*k), t, .30 + .28*k, 0, .35); p(piedra(int(t*7) % 4), t + .03, .10 + .09*k, .1, .3)
        elif q == 'agua': p(agua_s(.7 + .5*k, int(t*5) % 6), t, .26 + .24*k, 0, .35)
        elif q == 'trueno': tr += 1; p(truenazo(tr + 3*i, 1.6 + .7*k, 1.0), t, min(1.0, .42 + .26*k)*(.72 if c in ('Muerte', 'Siete_truenos') else 1), .1*(-1)**tr, .4); p(zumba(tr, .30 + .08*k), t, .20 + .10*k, -.1, .2)
        elif q == 'lanza': p(filo(.26, 300, 3600, .85), t - .20, .46, z); p(ola_s(.75, int(t*3) % 4, False), t - .05, .52 + .12*k, .05, .3); p(tss(1), t - .02, .28, z)
        elif q == 'crece': p(surtidor(1.05 + .25*k, int(t) % 3), t, .40 + .20*k, z*.5, .4)
        elif q == 'corre': p(galopan(1.05) if c == 'Tigres_gemelos' else une_((pata(0), 0, .8), (pata(1), .07, 1), (pata(0), .16, .8), (pata(1), .22, .9)), t, .44 + .30*k, 0, .3)
        elif q == 'ruge' and c != 'Desafio': p(ruge(.70 + .42*k, 66 - 6*k, 1.0 + .3*k, 2 + i % 5), t - .02, .34 + .24*k, z*.5, .5)
        elif q == 'agarra': p(mix(cachetada()*.7, tela(.2)*.6, golpe_seco(180, 80, .12, .6, 1500)*.6), t, .62, .05); p(soga_s(.35, 3), t + .06, .26, z)
        elif q == 'soga': p(tiron(int(t), .62), t - .36, .52 + .30*k, z, .2); p(bufa(.26, 1), t + .10, .20, z)
        elif q == 'vuelan': [p(zumba(n, .22), t + .03*n, .16 + .02*n, -.3 + .1*n, .35) for n in range(7)]; p(filo(.5, 300, 2600, .4), t, .40, 0, .4)
        elif q == 'vuelve': p(zumba(4, .34)[::-1], t - .34, .42, 0, .3); p(golpe_seco(200, 80, .16, .7, 2200), t, .55, z, .3)
        elif q == 'dice': p(toma_aire(.45), t - .10, .34, z, .3)
        elif q == 'toc' and not e.get('duo'): p(puno_s(1.2), t, .42 + .30*k, 0, .2); p(aguanta(j), t + .03, .34, z)
        elif q == 'nota' and c in ('Tres_canillas', 'La_novena'): p(mix(tela(.10), paso_(0, 150)*.4), t, .24, z)
        elif q == 'nota' and c != 'Los_dos': p(zumba(int(t*10) % 7, .16), t, .16 + .14*k, z, .3)
    # ---- quién es
    if i == 0: p(truenazo(40, 3.4, .15), .02, .62, .3, .5); p(bufa(.55), 1.10, .22, z); p(grunido(.9, 50), 2.62, .22, z, .3); p(soga_s(.35), 1.95, .10, .2)
    elif c == 'Cuenta_rayas':
        [p(zumba(n, .18), .60 + .30*n, .20, -.25 + .08*n, .35) for n in range(7)]; p(tela(.18), .62, .12, z); p(tela(.2), 3.08, .20, z); p(soga_s(.3, 2), 3.10, .16, z); [p(golpe_seco(190, 120, .10, .35, 1500), t, .55, 0, .4) for t in (3.52, 3.86)]; p(bufa(.5, 2), 4.02, .26, z, .3)
    elif c == 'Wai_khru': p(tela(.3), 1.0, .16, z); p(nariz(.7), 1.95, .14, z); p(soga_s(.3, 4), 1.16, .12, z)
    elif c == 'Aprieta_soga': p(tiron(0, .50), .60, .62, z, .2); p(tiron(1, .50), 1.12, .74, z, .2); p(filo(.16, 500, 2600, .8), 1.96, .32, z); p(mix(puno_o(.9), cachetada()*.6), 2.10, .92, 0, .35); p(agua_s(.6, 2), 2.10, .30, 0); p(bufa(.40), 2.32, .34, z)
    elif c == 'Sombra':
        for n, (t, w, v) in enumerate(((.20, 'p', .5), (.48, 'p', .58), (.90, 'k', .62), (1.40, 'r', .66), (2.10, 'C', .86))): p(filo(.22, 380, 3600 + 200*n, .80), t - .17, .50 + .06*n, z, .25); p(tss(n), t - .03, .34 + .03*n, z, .2); p(agua_s(.5 + .15*n, n), t, .30 + .07*n, .15, .35)
        p(pata(0), .20, .26, z); p(pata(1), .48, .26, z); p(pisa_s(.8), 1.62, .30, z); p(pisa_s(.9), 2.44, .46, z, .3); p(grunido(.5, 56, 1), 1.88, .30, z)
    elif c == 'Correr_loop':
        for k in range(-1, 5): [p(pata(j_, 1.0), VI.T_CO*(k + f), v, -.1 + .25*math.sin(2*k), .18) for j_, (f, v) in enumerate(((.27, .46), (.36, .58), (.77, .50), (.86, .64)))]; p(agua_s(.4, k % 5), VI.T_CO*(k + .36), .22, .2*math.sin(2*k)); p(bufa(.16, k % 3), VI.T_CO*(k + .55), .30, z)
        p(grunido(1.0, 58, 2), .10, .30, z, .3); p(filo(.8, 240, 800, .5), .15, .26, z); p(filo(.8, 800, 240, .5), 1.10, .26, r)
    elif c == 'Te_vio': [p(zumba(n, .20), .80 + .15*n, .18 + .03*n, z + .05*n, .3) for n in range(5)]; p(grunido(.9, 50), .70, .40, z, .35); p(toma_aire(.35), 1.28, .34, z); p(filo(.18, 400, 2600, .8), 1.52, .40, z); p(choque(.8), 52/30, .50, 0, .4)
    # ---- a golpes
    elif c == 'Volado': p(pata(0), .62, .34, z); p(grunido(.35, 58, 1), 1.18, .28, z)
    elif c == 'Tres_canillas': p(bufa(.3), .62, .24, z); p(grunido(.45, 58), 2.10, .32, z); p(pata(1), 1.30, .30, z)
    elif c == 'Paso_del_tigre': p(grunido(.6, 56, 1), .24, .40, z); p(ruge(.55, 72, .9, 9), 1.08, .46, z, .35); p(filo(.34, 260, 2600, .9), 1.05, .44, 0)
    elif c == 'Codo_en_picada': p(filo(.40, 300, 1500, .5), 1.16, .34, z, .3); p(viene(.36), 1.41, .30, 0); p(ruge(.45, 74, .9, 6), 1.44, .34, z, .4)
    elif c == 'La_novena': p(filo(.36, 240, 2200, .85), .98, .44, z); p(filo(.34, 300, 3200, .88), 1.44, .52, 0); p(soga_s(.3, 6), .60, .20, z); p(agua_s(.8, 3), 1.33, .34, .1)
    elif c == 'Clinch': p(grunido(.6, 54, 2), 1.02, .42, z); p(tss(3), 1.56, .34, z); p(tiron(2, .5), 2.45, .42, z); p(filo(.44, 240, 1900, .8), 2.92, .50, 0, .3); p(ruge(.50, 68, 1.0, 11), 2.86, .44, z, .35)
    elif c == 'Codos_que_suben': p(surtidor(.55, 1), .92, .44, z); p(grunido(.4, 58), .62, .34, z); p(ruge(.40, 76, .8, 13), 1.36, .34, z, .3)
    elif c == 'Caida_del_rayo': p(filo(.55, 260, 1500, .35), .66, .46, z, .3); p(zumba(5, .80), 1.10, .44, 0, .4); p(ruge(.80, 70, 1.2, 14), 1.16, .60, z, .5); p(viene(.44), 1.46, .52, 0); p(filo(.30, 3600, 500, .85), 1.62, .50, 0)
    elif c == 'Parate': p(pata(0), .34, .44, z); p(pata(1), .50, .36, z); p(bufa(.55), .86, .36, z, .3); p(grunido(.55, 50), 1.26, .34, z, .3); p(tela(.14), 1.18, .16, z); p(tela(.14), 1.98, .16, z); p(paja(.35, 4), 1.40, .26, r); p(trapo()*.5, 1.95, .22, r); p(paja(.4, 6), 2.10, .30, r)
    # ---- de tormenta
    elif c == 'Dos_olas': p(filo(.30, 280, 2600, .8), .94, .36, z); p(tela(.18), 1.18, .20, r); p(ola_s(.6, 2, False), 1.40, .34, .5, .4); p(grunido(.5, 56, 1), 1.76, .32, z)
    elif c == 'Garra_de_tormenta': p(grunido(1.0, 48), .60, .42, z, .4); p(zumba(6, .7), 1.05, .30, 0, .3); p(ola_s(.55, 1, False), 1.36, .70, 0, .4); p(ruge(.55, 60, 1.2, 15), 1.50, .52, z, .45); [p(ras(.26, 800 + 260*k), 1.86 + .03*k, .22, .15) for k in range(4)]
    elif c == 'Siete_truenos': p(ruge(.55, 60, 1.0, 16), 1.10, .44, z, .45); [p(pata(k % 2), 1.86 + .30*k, .20, r) for k in range(6)]; p(bufa(.5), 3.80, .40, z, .4)
    elif c == 'Rayas_sueltas': p(bufa(.7, 1), .95, .20, z, .4); [p(filo(.18, 500, 4200, .8), 1.40 + 8/30*k, .24, -.2 + .4*(k % 2)) for k in range(7)]; [p(pata(k % 2)*.7, 1.70 + .27*k, .20, r) for k in range(6)]; p(grunido(.7, 48), 3.50, .30, z, .3)
    elif c == 'Juramento': p(grunido(.6, 46, 1), 1.0, .34, z); p(grunido(.7, 48, 2), 2.02, .42, z); p(ruge(.7, 58, 1.2, 17), 2.92, .50, z, .4); p(filo(.30, 300, 3800, .86), 3.32, .56, 0)
    elif c == 'Las_ocho': [p(pico(mix(filo(.14, 600, 3200, .75), en(.10, golpe_seco(260 - 14*k, 90, .10, .8, 3000)))), VI_CUENTA[k] - .10, .46, z, .2) for k in range(8)]; p(ruge(.55, 58, 1.2, 18), 2.34, .56, z, .45); p(viene(.44), 2.42, .46, 0); p(piedra(2, 1.0), 2.92, .34, 0, .4); p(jadeo_(0), 3.86, .34, z)
    elif c == 'Cola_que_corta': p(filo(.44, 260, 2400, .85), .80, .52, z); p(tss(2), 1.18, .30, z); p(cola_o(1), 1.15, .74, 0, .3); p(piedra(1, .9), 1.27, .40, .1, .3); p(zumba(3, .8), 1.50, .30, .1, .3); p(grunido(.7, 50), 1.52, .30, z)
    elif c == 'Tigres_gemelos': p(ruge_agua(.85, 78, 0), 1.16, .56, -.55, .4); p(ruge_agua(.85, 88, 1), 1.24, .56, .55, .4); p(filo(.24, 400, 2600, .8), .96, .40, z); p(ola_s(.9, 2, False), 1.44, .50, 0, .3); p(ruge_agua(.5, 70, 2), 2.10, .44, .2, .4)
    elif c == 'La_octava':
        p(pata(1), .30, .40, z); p(jadeo_(1), .55, .30, z); [p(np.tanh(mix(puno_o(.9), piedra(k % 4, .3)*.3)*1.1), K.T_SIETE[k], .44 + .05*k, z*.5, .25) for k in range(7)]; [p(rayazo(k + 3), K.T_SIETE[k] + .01, .12 + .03*k, .1*(-1)**k, .3) for k in range(7)]
        p(mix(ruge(1.6, 50, 1.6, 19), en(.03, ruge(1.4, 74, 1.4, 23))*.6), 2.94, .60, 0, .6); p(grunido(1.2, 44, 2), 6.0, .44, 0, .5); p(zumba(8, 1.2), 6.30, .36, 0, .4); p(mix(ruge(.95, 40, 1.6, 24), ruge_agua(.95, 60, 4)*.6), 6.78, .74, 0, .6); p(viene(.50), 7.10, .50, 0); [p(gotas_s(16, 1.0, 10 + k), 8.1 + .35*k, .26 - .06*k, -.3 + .3*k, .4) for k in range(3)]; [p(jadeo_(k), 8.52 + .56*k, .50 - .05*k, z, .3) for k in range(2)]
        for k, t in enumerate(G['La_octava'][:5]): p(pata(k % 2), t - .30, .34, (-.4, .4)[k % 2]); p(filo(.26, 260, 1500, .5), t - .30, .30, (.4, -.4)[k % 2])
    # ---- los dos
    elif i == 26:
        for k in range(5): p(pata(k % 2), .20 + .551*k, .30 + .05*k, .45 - .03*k, .25); p(pata(k % 2 + 1)*.9, .46 + .551*k, .28 + .05*k, -.45 + .03*k, .25)
        p(grunido(1.1, 50), .5, .26, .4, .4); p(PS.grr(.9, 74), 1.2, .26, -.4, .4)
    elif c == 'Desafio':
        p(grunido(1.0, 48), .18, .40, .35, .4); p(PS.grr(.9, 72), .36, .36, -.35, .4); p(PS.runa(4), .80, .18, -.3, .5); p(toma_aire(.32), 1.12, .34, .3); p(PS.toma_aire(.30), 1.16, .30, -.3); p(filo(.16, 500, 2800, .85), 1.35, .44, 0)
        t = DC.T_FR; p(choque(1.1), t, 1.0, 0, .5); p(truenazo(41, 2.2, 1.0), t + .01, .62, 0, .5); p(ruge(1.35, 58, 1.4, 4), 1.60, .66, .42, .5); p(PS.rugido(1.30, 96, 1.2, 8), 1.66, .56, -.42, .5); p(estira(1.2, 60, 92), 1.80, .16, .2); p(soga_s(1.1, 8), 1.85, .24, 0); [p(zumba(k, .16), 1.92 + .20*k, .16, .1*(-1)**k, .3) for k in range(5)]; [p(pico(ras(.22, 700)), 2.0 + .36*k, .18, (.35, -.35)[k % 2]) for k in range(3)]
        p(bufa(.40), 3.16, .40, .3, .3); p(PS.nariz(.45), 3.26, .34, -.3, .3); p(llama_(1), 3.95, .34, -.25, .4); p(tela(.16), 4.14, .20, .3); p(golpe_seco(190, 120, .10, .35, 1500), 4.34, .56, .25, .45); p(PS.papel(.3), 5.10, .20, -.25, .3); p(tela(.24), 5.52, .18, .3); p(tela(.24), 5.60, .16, -.3)
        t = DC.T_CA; p(filo(.26, 300, 3600, .86), t - .24, .56, .3); p(filo(.26, 340, 4000, .86), t - .23, .50, -.3); p(PS.esh(1), t - .05, .34, -.3); p(tss(2), t - .04, .36, .3); p(choque(1.2), t, 1.0, 0, .55)
    elif c == 'Duelo_loop':
        D = DC.DU; O, N = .34, -.34; de = lambda x, t, v, la, wh=.36: (p(filo(.22, 340, 3600, .82), t - .19, wh, la), p(x, t, v, la*.4, .28)); de(puno_o(1.1), D['jab'], .56, O); de(puno_o(.95), D['cruz'], .66, O, .42); de(PS.canilla_s(1.0), D['baja'], .78, N, .46); p(filo(.30, 420, 4600, .7), D['codo'] - .12, .56, N, .3); de(rodilla_o(0), D['rodilla'], .84, O, .44); de(mix(puno_o(.84), choque(.9)*.7), D['punos'], 1.0, 0, .56)
        p(filo(.34, 380, 4400, .7), D['alta'] - .16, .62, N, .3); p(filo(.26, 420, 3600, .8), D['sube'] - .16, .56, O, .3); de(choque(1.1), D['canillas'], 1.0, 0, .60)
        for k, (t, la) in enumerate(((.27, O), (.57, O), (1.13, N), (1.73, N), (2.27, O), (3.13, O), (3.13, N), (3.97, N), (4.50, O), (5.13, O), (5.13, N))): p(tss(k) if la > 0 else PS.esh(k), t - .035, .34, la, .15)
        [p(pata(k % 2), t, .30, la, .15) for k, (t, la) in enumerate(((.12, O), (.80, N), (1.40, O), (1.58, N), (2.02, O), (2.62, N), (3.52, O), (3.56, N), (4.20, O), (4.72, N), (5.52, O), (5.56, N)))]; p(grunido(.5, 52), 2.66, .32, O); p(PS.grr(.5, 74), 2.78, .30, N)
    elif c == 'Los_dos': p(puno_s(1.1), .05, .66, 0, .25); p(uh_(), .10, .30, .3); p(tela(.2), .34, .26, .35); p(tela(.2), .38, .24, -.35); p(paja(.5, 7), 1.24, .24, 0); p(zumba(2, .3), 1.12, .22, .3); p(PS.runa(2), 1.14, .14, -.3, .5); p(ruge(.75, 60, 1.1, 5), 1.62, .60, .38, .45); p(PS.rugido(.70, 98, 1.0, 9), 1.66, .50, -.38, .45); p(pata(0), 1.66, .50, .35); p(pata(1), 1.67, .46, -.35); p(PS.tiembla(.8), 1.76, .16, 0)
    # ---- cómo termina
    elif c == 'Victoria': p(tela(.22), 2.12, .22, z); p(filo(.30, 300, 1500, .7), 2.18, .28, z); p(zumba(4, .7), 2.90, .34, 0, .3); p(bufa(.6), 3.34, .30, z, .3); p(tela(.2), 3.30, .18, z); p(tiron(1, .34), 4.36, .46, z, .2); p(grunido(.5, 50), 4.70, .30, z, .3)
    elif c == 'Muerte':
        p(jadeo_(1), .84, .40, z, .3); p(tiron(0, .4), 1.36, .20, z); p(grunido(.9, 46, 2), 1.40, .40, z, .3); p(pata(0), 1.95, .34, z); p(pata(1), 2.70, .36, z); p(aguanta(0), 2.82, .40, z, .3); p(jadeo_(2), 3.02, .40, z, .3); p(jadeo_(3), 3.82, .28, z, .3); p(tela(.3), 5.36, .16, z); p(nariz(.7), 5.98, .16, z); p(zumba(7, .7), 6.92, .22, 0, .4); p(bufa(.9, 2), 7.76, .22, z, .4); p(soga_s(.4, 5), 8.62, .14, z)
        p(np.tanh(mix(pum(92, 34, .6, 600), trapo()*.7, agua_s(1.0, 9)*.5)), 9.42, .62, 0, .45); p(bufa(1.2, 3), 10.0, .16, z, .4); [p(gotas_s(3, .5, 20 + k), 9.5 + .62*k, .15 - .015*k, .3*math.sin(2.3*k), .5) for k in range(6)]; p(PS.runa(4), 11.12, .16, .2, .7); p(zumba(2, .9)[::-1], 10.20, .10, .2, .5)
@una
def uh_(): return pico(paso_bajo(mix(tela(.14)*.5, paja(.16, 8)*.6, garg([('u', .10, 210, 170)], 1.0, .9, .85)*.35), 2600))          # el muñeco: tela, paja y casi nada de voz
VI_CUENTA = K.T_CUENTA

# ------------------------------------------------------------------------------ la partitura
def tocar(M, s, z, total):
    """M: la mezcla. s(escena, segundo del clip) y z(escena): en qué segundo del video pasa, y cuándo termina la escena."""
    po = lambda x, t, v, la=0.0, eco=.3: M.poner(np.asarray(x, float), t, v, la, eco)
    ha = lambda f, a, b, v, la=0.0, eco=.4, fin=.25: po(corta(f(round(b - a, 2))[:int((b - a + fin)*SR)], fin), a, v, la, eco)          # algo que dura justo desde a hasta b
    def canta(t, e, v, base=24, ritmo=(1,)*7, n=7, la=.1, eco=.45, sem=3):          # la escala en la cuerda frotada; e: cuánto dura un tiempo
        L, a = [], 0.0
        for k in range(n): L.append((a, a + ritmo[k]*e*.985, nota_s(k) + base)); a += ritmo[k]*e
        po(arco(L, 1.0, sem), t, v, la, eco); return t + a
    def ba(i, a, b, tipo, ac, v=1.0, golpes={}, **k):          # la banda entre dos segundos de una escena; b=None: hasta que termina
        t0, t1 = s(i, a), z(i) if b is None else s(i, b); H = {s(i, h): q for h, q in golpes.items()}; an = [t0, *sorted(h for h in H if t0 + .05 < h < t1 - .05), t1]; banda(M, rejilla(an), tipo, ac, v, {h: q for h, q in H.items() if t0 - .02 < h < t1 - .05}, **k)
    # --- quién es: la escala, despacio. La última nota no llega
    a = .34; e = .385; po(gong_(-12, 4.0), .02, .34, 0, .5); po(tambor(0), .02, .40, 0, .4); ha(lambda d: voces_((0, 7), d, 1.0, 'u', .5), .05, 3.0, .13, .1, .5); ha(lambda d: cuerdas_((-12, 0, 7), d, 1.0, .8), .05, 3.0, .12, -.1, .4)
    t = canta(a, e, .30, 24, RITMO); x = a
    for k in range(7): po(bronce(CUENTA[k] + 12, round(RITMO[k]*e, 2), 1.0, False), x, .045 + .016*k, -.25, .4); po(tambor(1 if k < 5 else 0), x, .08 + .035*k, 0, .3); x += RITMO[k]*e
    po(hueco(), t, .62, .1, .5); po(tambor(0), t, .30, 0, .4)
    # cada raya de oro, una campanada. En la frente, nada
    ha(lambda d: cuerdas_((-12, 0), d, 1.0, .3), s(1, .55), s(2, 3.40), .10, -.1, .4, .6)
    for k in range(7): t = s(1, .60 + .30*k); po(campana_(CUENTA[k] + 24, 1.6), t, .15 + .010*k, .25 - .08*k, .5); po(gota_(CUENTA[k] + 36, .5), t, .07, .3, .5); po(tambor(1), t, .13 + .015*k, 0, .3); po(chelo(CUENTA[k], .2), t, .13, -.2, .2)
    [po(hueco(), s(2, t), v, .1, .55) for t, v in ((3.52, .60), (3.86, .66))]
    # honra a su maestro
    t = s(3, .95); f = z(3); po(gong_(0, 3.4), t + .05, .30, -.1, .6); ha(lambda d: cuerdas_((0, 7, 15), d, 1.0, .3), t, t + 1.0, .10, -.2, .5); ha(lambda d: cuerdas_((-4, 8, 15), d, 1.0, .2), t + 1.0, f, .10, -.2, .5); ha(lambda d: voces_((12, 19), d, 1.0, 'o', .4), t, f, .08, .2, .6); [po(ching(k % 2 == 0), t + .05 + .5*k, .05, -.35, .5) for k in range(4)]
    po(arco([(0, .62, 31), (.62, .92, 32), (.92, 1.22, 31), (1.22, 1.52, 29), (1.52, 1.98, 27)], 1.0, 8), t + .05, .21, .12, .6)
    # la soga y los tambores que despiertan
    for a, v in ((.90, .34), (1.42, .44)): po(tambor(0), s(4, a), v, 0, .3); po(bronce(0, .34), s(4, a), .10, -.2, .3)
    ha(lambda d: tiemblan((0, 7, 12), d, .10, 1.0), s(4, 1.0), s(4, 2.08), .15, -.1, .3, .05); po(viene(.5), s(4, 2.10) - .5, .10, 0, .3); po(golpazo(2), s(4, 2.10), .52, 0, .35); a, b = s(4, 2.24), z(4); n = 4; [po(tambor(2), a + (b - a)*k/n, .12 + .03*k, .15*(-1)**k, .2) for k in range(n)]
    ba(5, .06, None, 'tambores', ('re',), .86, {.20: 1, .48: 1, .90: 1, 1.40: 1, 2.10: 2}, sube_=False); R = rejilla([s(5, .06), s(5, .90), s(5, 2.10), z(5)]); [po(chelo(0 if k % 4 else 12, .10), R[k], .10 + .05*(k % 4 == 0), -.2, .1) for k in range(len(R) - 1)]
    # corre: el galope sube una nota por zancada
    q = VI.T_CO; n = int(math.ceil((z(6) - s(6, 0))/q)); R = np.arange(n*6 + 1)*q/6 + s(6, 0); R = R[R <= z(6) + .001]; banda(M, R, 'galope', ('re',), .95, sin='mv'); [ha(lambda d, k=k: bronce((0, 3, 5, 7)[k % 4], d), s(6, 0) + q*k, min(z(6), s(6, 0) + q*(k + 1)), .10 + .025*k, -.2, .3, .06) for k in range(n) if s(6, 0) + q*k < z(6) - .1]
    # te vio: las rayas se encienden de abajo hacia arriba y suben la escala. La octava es el rayo
    h = 52/30; H = (.80, .95, 1.10, 1.25, 1.40, 1.52, 1.63)
    for k, t in enumerate(H): d = max(.12, round(s(7, h) - s(7, t), 2)); ha(lambda d, k=k: bronce(CUENTA[k] + (0 if k < 3 else 12) - (0 if k < 3 else 12), d), s(7, t), s(7, h), .040 + .010*k, -.3 + .1*k, .3, .04); po(chelo(CUENTA[k] + 12, .16), s(7, t), .17 + .02*k, .1, .2); po(tambor(1 if k < 4 else 2), s(7, t), .16 + .03*k, 0, .2)
    ha(lambda d: tiemblan((-12, 0), d, .10, 1.0), s(7, .55), s(7, h) - .03, .13, 0, .3, .03); po(golpazo(3), s(7, h), .74, 0, .5); ha(lambda d: voces_((12, 15, 19, 24), d, 1.0, 'a', .02), s(7, h), s(7, h) + .95, .20, .1, .6); ha(lambda d: bronce(0, d), s(7, h), s(7, h) + .9, .16, -.2, .4); ba(7, h + .62, None, 'tambores', ('re',), .80)
    # --- cuerpo a cuerpo: la escala corre y el golpe cae donde iría la octava
    ba(8, .08, None, 'pelea', ('re', 'sib'), .92, {.80: 1, 1.07: 1, 46/30: 2}, canto=('a', 'b')); ba(9, .22, None, 'pelea', ('sol', 're'), .92, {G['Tres_canillas'][0]: 1, G['Tres_canillas'][1]: 1, G['Tres_canillas'][2]: 2}, canto=('d', 'a')); ba(10, .12, None, 'pelea', ('sib', 'do'), .94, {G['Paso_del_tigre'][0]: 2}, canto=('b', 'e'))
    ba(11, .20, None, 'pelea', ('sol', 'la'), .94, {G['Codo_en_picada'][0]: 1, G['Codo_en_picada'][1]: 2}, canto=('c', 'd')); ba(12, .25, None, 'pelea', ('re', 'mib'), .96, {G['La_novena'][0]: 1, G['La_novena'][1]: 2}, canto=('a', 'e'))
    # el clinch: todo se corta. Dos corazones y dos rodillas
    c = 13; g_ = G['Clinch']; ba(c, .45, 1.00, 'pelea', ('re',), .90); po(golpazo(1), s(c, 1.0), .36, 0, .3); ha(lambda d: cuerdas_((-12, -11), d, 1.0, .05), s(c, 1.0), s(c, 2.75), .15, 0, .4); [(po(tambor(0), s(c, t), .30, 0, .3), po(tambor(1), s(c, t) + .16, .16, 0, .3)) for t in (1.24, 1.84, 2.40)]; [(po(golpazo(1), s(c, t), .42 + .06*j, 0, .3), po(bramido(.7, (0, 6)), s(c, t), .20, 0, .3)) for j, t in enumerate(g_[:2])]
    a, b = s(c, 2.55), s(c, 100/30); [(po(chelo(CUENTA[k] + 12, .11), a + (b - a)*k/7, .15 + .02*k, -.1, .15), po(chelo(CUENTA[k], .11), a + (b - a)*k/7, .13 + .02*k, .1, .1), po(tambor(2), a + (b - a)*k/7, .07 + .015*k, .1*(-1)**k, .15)) for k in range(7)]; po(golpazo(3), b, .66, 0, .4); ba(c, 100/30, None, 'tambores', ('re',), .8)
    ba(14, .30, None, 'pelea', ('sib', 're'), .96, {G['Codos_que_suben'][0]: 1, G['Codos_que_suben'][1]: 2, 68/30: 1}, canto=('e', 'a'))
    # sube a buscar el rayo: la escala vuela, la nota se queda colgada, y cae
    c = 15; a, b, h = s(c, .62), s(c, K.T_RAYO_CR), s(c, G['Caida_del_rayo'][0]); ba(c, .20, .62, 'pelea', ('sol',), .9); [(po(chelo(CUENTA[k] + 12, .10), a + (b - a)*k/7, .17, -.1, .2), po(gota_(CUENTA[k] + 24, .4), a + (b - a)*k/7, .10, .3, .4)) for k in range(7)]; ha(lambda d: tiemblan((11, 23), d, .35, 1.0, 14), b, h - .06, .19, .1, .5, .03); ha(lambda d: voces_((23, 26), d, 1.0, 'a', .1), b, h - .05, .10, .2, .6, .03); po(golpazo(3), h, .78, 0, .5); ba(c, G['Caida_del_rayo'][0] + .02, None, 'tambores', ('re',), .85)
    # al caído no le pega: la lluvia sola, dos tambores y una pregunta
    c = 16; [po(tambor(0), s(c, t), v, 0, .5) for t, v in ((.38, .30), (1.32, .34), (2.08, .40))]; [po(tambor(1), s(c, t) + .17, v, 0, .5) for t, v in ((1.32, .20), (2.08, .24))]; ha(lambda d: cuerdas_((-12, 0), d, 1.0, .5), s(c, .3), z(c), .085, -.1, .5); po(arco([(0, .30, 24), (.30, .95, 27)], 1.0, 9), s(c, 1.10), .15, .15, .6); po(arco([(0, .28, 27), (.28, .74, 31)], 1.0, 10), s(c, 1.92), .17, .15, .6)
    # --- con la tormenta
    ba(17, .30, None, 'tormenta', ('re', 'sol'), 1.0, {G['Dos_olas'][0]: 1, 74/30: 2}, canto=('d', 'e')); ba(18, .30, None, 'tormenta', ('mib', 'la'), 1.0, {G['Garra_de_tormenta'][0]: 3}, canto=('e',)); ha(lambda d: tiemblan((1, 13), d, .05, 1.0), s(18, .5), s(18, G['Garra_de_tormenta'][0]) - .1, .13, .1, .4, .03)
    # siete truenos: cada uno es una nota de la escala. El que falta no cae
    c = 19; g_ = G['Siete_truenos']; ha(lambda d: cuerdas_((-12, 0), d, 1.0, .3), s(c, .30), z(c), .12, 0, .4); [(po(campana_(CUENTA[k] + 24, .8), s(c, .44 + .10*k), .10 + .01*k, .3 - .1*k, .5), po(gota_(CUENTA[k] + 36, .4), s(c, .44 + .10*k), .07, .3, .5)) for k in range(7)]; ha(lambda d: tiemblan((0, 7), d, .10, 1.0), s(c, 1.05), s(c, g_[0]) - .03, .13, 0, .3, .03)
    for k in range(7): t = s(c, g_[k]); d = round(s(c, g_[k + 1] if k < 6 else g_[6] + .30) - t, 2); po(golpazo(2 if k in (0, 6) else 1), t, .34 + .025*k, 0, .3); ha(lambda d, k=k: bronce(CUENTA[k] + 12, d), t, t + d, .16 + .012*k, -.2, .35, .05); ha(lambda d, k=k: bronce(CUENTA[k], d), t, t + d, .15 + .012*k, .15, .3, .05); ha(lambda d, k=k: voces_((CUENTA[k] + 24, CUENTA[k] + 12), d, 1.0, 'a', .02), t, t + d, .09 + .012*k, .1, .5, .08); [po(chelo(CUENTA[k] + 12*(j % 2), .08), t + d*j/3, .13, -.1, .1) for j in range(3)]
    po(hueco(), s(c, g_[6] + .30), .74, .1, .6); po(tambor(0), s(c, g_[6] + .30), .26, 0, .5)
    # las rayas sueltas: él callado, la música en puntas de pie
    c = 20; g_ = G['Rayas_sueltas']; ha(lambda d: voces_((12, 19), d, 1.0, 'u', .5), s(c, .30), s(c, 4.45), .11, .1, .6); ha(lambda d: cuerdas_((0, 7), d, 1.0, .4), s(c, .3), s(c, 4.45), .08, -.1, .5); po(gong_(0, 3.0), s(c, .64), .24, 0, .6)
    for k in range(7): t = s(c, g_[k]); po(gota_(CUENTA[k] + 36, .6), t, .15, .25, .5); po(campana_(CUENTA[k] + 24, 1.2), t, .10, -.2, .5); po(chelo(CUENTA[k] + 12, .14), t, .22, -.1, .2); po(tambor(2 if k % 2 else 1), t, .24, 0, .2)
    po(hueco(), s(c, g_[6] + 8/30), .60, .1, .5); po(arco([(0, .55, 31), (.55, .85, 29), (.85, 1.0, 27)], 1.0, 11), s(c, 3.44), .15, .1, .6); ha(lambda d: tiemblan((0, 12), d, .08, 1.0), s(c, 3.9), s(c, 4.54), .14, 0, .3, .03); po(golpazo(1), s(c, 4.58), .52, 0, .3)
    # el juramento: cada vuelta de soga, un tono más arriba y más tambores
    c = 21; T_ = (.55, .96, 1.96, 2.72, G['Juramento'][-1]); po(tambor(0), s(c, .62), .3, 0, .3)
    for j, (a, b) in enumerate(zip(T_[1:], T_[2:])):
        t0, t1 = s(c, a), s(c, b); ro = (0, 1, 3)[j]; po(bramido(.9, (ro - 12, ro - 5, ro)), t0, .24 + .05*j, 0, .3); po(tambor(0), t0, .40, 0, .3); ha(lambda d, ro=ro, j=j: tiemblan((ro, ro + 7), d, .15 + .15*j, .6 + .2*j), t0, t1 - .02, .10 + .03*j, .1, .3, .03); R = rejilla([t0, t1]); [po(tambor(2 if k % 2 else 1), R[k], (.07 + .05*j)*(1 if k % 4 else 1.7), .15*(-1)**k, .15) for k in range(1, len(R) - 1) if j or k % 2 == 0]; [po(chelo(ro, .09), R[k], .06 + .035*j, -.2, .1) for k in range(len(R) - 1)]
    po(golpazo(3), s(c, T_[-1]), .74, 0, .45); ba(c, T_[-1] + .02, None, 'tambores', ('re',), .9)
    # las ocho armas: siete notas y un golpe seco. Después, las ocho juntas
    c = 22; ha(lambda d: cuerdas_((-12, 0), d, 1.0, .3), s(c, .1), s(c, 2.7), .11, 0, .4)
    for k in range(8):
        t = s(c, K.T_CUENTA[k]); po(tambor(1), t, .26 + .02*k, 0, .2); po(tambor(2), t, .14 + .01*k, .2*(-1)**k, .2)
        if k < 7: po(chelo(CUENTA[k] + 12, .22), t, .26, -.1, .2); po(chelo(CUENTA[k], .22), t, .20, .1, .2); po(bronce(CUENTA[k] + 12, .24), t, .11 + .008*k, -.2, .3); po(gota_(CUENTA[k] + 24, .5), t, .09, .3, .4)
        else: po(hueco(), t, .74, .1, .5)
    ha(lambda d: tiemblan((-12, 0, 11), d, .15, 1.0), s(c, 2.30), s(c, 86/30) - .10, .18, 0, .4, .02); po(golpazo(3), s(c, 86/30), .82, 0, .55); ha(lambda d: voces_((0, 12, 15, 20), d, 1.0, 'a', .02), s(c, 86/30), s(c, 3.68), .20, .1, .6, .3); ha(lambda d: bronce(-4, d), s(c, 86/30), s(c, 3.68), .17, -.2, .4); ba(c, 3.70, None, 'tambores', ('re',), .55)
    # la cola: el tajo, el silencio con la raja encendida, y el rayo que sube
    c = 23; a, b = G['Cola_que_corta']; ba(c, .20, a, 'tormenta', ('sib',), .96, canto=('b',), sin=''); po(golpazo(2), s(c, a), .56, 0, .4); ha(lambda d: tiemblan((-1, 11, 23), d, .06, 1.0, 14), s(c, a) + .22, s(c, b) - .08, .20, 0, .5, .02); [po(tambor(0), s(c, a) + (s(c, b) - s(c, a))*q, .16 + .10*q, 0, .4) for q in (.45, .70, .88)]; po(golpazo(3), s(c, b), .80, 0, .55); ha(lambda d: voces_((12, 18, 24), d, 1.0, 'a', .02), s(c, b), z(c), .17, .1, .6)
    # los gemelos: un tambor por cada lado, cada vez más juntos
    c = 24; a, b = G['Tigres_gemelos']; ba(c, .40, a, 'tormenta', ('sol',), .96, canto=('e',)); po(golpazo(1), s(c, a), .44, 0, .3); R = rejilla([s(c, a), s(c, b)]); n = len(R) - 1
    for k in range(n): q = k/n; po(tambor(1 if k % 3 == 0 else 2), R[k], .16 + .20*q, (-.8 + .8*q)*(-1)**k, .2); po(chelo(CUENTA[max(0, k - n + 7)] + 12 if k >= n - 7 else 0, .10), R[k], .13 + .16*q, 0, .1); po(gota_(CUENTA[max(0, k - n + 7)] + 24, .4), R[k], .12*(k >= n - 7), .3, .4)
    po(golpazo(3), s(c, b), .80, 0, .5); ba(c, b + .02, None, 'tambores', ('re',), .8)
    # --- la octava. Lo tumban: la música se cae con él
    c = 25; po(golpazo(1), s(c, 0), .46, 0, .4); x = bronce(0, 1.0); po(np.interp(np.cumsum(np.linspace(1, .45, len(x))), np.arange(len(x)), x), s(c, .02), .16, 0, .4); po(tambor(0), s(c, .52), .36, 0, .4)
    for k, t in enumerate(K.T_SIETE):          # en el piso se cuentan siete
        t = s(c, t); po(tambor(0), t, .22 + .035*k, 0, .3); po(tambor(1), t, .18 + .03*k, 0, .2); po(campana_(CUENTA[k] + 24, 1.4), t, .12 + .01*k, .1, .5); po(chelo(CUENTA[k] + 12, .18), t, .22 + .02*k, -.1, .2); po(chelo(CUENTA[k], .18), t, .18 + .02*k, .1, .2); po(bronce(CUENTA[k] + 12, .19), t, .08 + .018*k, -.2, .3); po(voces_((CUENTA[k] + 12, CUENTA[k] + 24), .19, 1.0, 'a', .02), t, .05 + .014*k, .2, .4)
    t = s(c, K.T_OCTAVO); po(golpazo(3), t, .92, 0, .6); po(gong_(-12, 5.0), t, .34, 0, .6); ha(lambda d: voces_((6, 12, 18, 24), d, 1.0, 'a', .02), t, s(c, 3.40), .23, .1, .6); ha(lambda d: bronce(0, d), t, s(c, 3.4), .18, -.25, .4); ha(lambda d: bronce(6, d), t, s(c, 3.4), .14, .2, .4); ha(lambda d: tiemblan((0, 6, 12), d, .5, 1.0), t + .1, s(c, 3.42), .15, 0, .4, .03)
    g_ = G['La_octava']; an = [s(c, 3.42), *[s(c, h) for h in g_[:5]], s(c, 6.02)]; R = rejilla(an); banda(M, R, 'pelea', ('re',), 1.06, {h: 2 if j in (0, 4) else 1 for j, h in enumerate(an[1:-1])}, sube_=False, sin='mv')
    for j, h in enumerate(an[1:-1]): q = AC[('re', 'fa', 'sol', 'sib', 'la')[j]]; f = (an + [s(c, 6.05)])[j + 2]; ha(lambda d, q=q: bronce(q[0] + (12 if q[0] < 0 else 0), d), h, f, .165, -.25, .3, .05); ha(lambda d, q=q: bronce(q[2], d), h, f, .125, .2, .3, .05); ha(lambda d, q=q: voces_(tuple(x + 12 for x in q), d, 1.0, 'a', .02), h, f, .105 + .013*j, .1, .5, .06)
    a, b = s(c, 6.05), s(c, 7.58)          # la tormenta se para detrás de él: la escala más lenta y más grave de todas, y el silencio justo antes de morder
    for k in range(7): t = a + (b - a)*k/7; ha(lambda d, k=k: bronce(CUENTA[k], d), t, t + (b - a)/7, .17 + .022*k, -.2, .4, .05); ha(lambda d, k=k: bramido(d + .1, (CUENTA[k] - 12, CUENTA[k])), t, t + (b - a)/7, .10 + .02*k, .1, .3, .05); po(tambor(0), t, .26 + .04*k, 0, .3); po(tambor(1), t + (b - a)/14, .14 + .03*k, 0, .2); ha(lambda d, k=k: voces_((CUENTA[k] + 12, CUENTA[k] + 24), d, 1.0, 'a', .03), t, t + (b - a)/7, .09 + .015*k, .15, .5, .05)
    ha(lambda d: tiemblan((0, 12, 24), d, .08, 1.0, 14), a, b, .17, 0, .4, .02); t = s(c, g_[5]); po(golpazo(3), t, 1.0, 0, .6); po(gong_(-12, 5.0), t, .40, 0, .7); po(bramido(2.6, (-12, -6, 0, 6)), t, .36, 0, .5); ha(lambda d: voces_((0, 12, 18), d, 1.0, 'a', .02), t, s(c, 8.7), .22, .1, .7, .5)
    ha(lambda d: cuerdas_((-12, 0), d, 1.0, .5), s(c, 8.45), z(c), .13, 0, .5); [po(tambor(0), s(c, t), v, 0, .5) for t, v in ((8.55, .30), (9.05, .22))]
    # --- cuando se ven: un tambor de cada lado, cada vez más seguido
    c = 26; a, f = s(c, 0), z(c); ha(lambda d: cuerdas_((-12, 1), d, 1.0, .6), a, f, .12, 0, .5); ha(lambda d: tiemblan((0, 1), d, .05, 1.0), a + .4, f, .12, 0, .4, .1); t, q, k = a + .02, .50, 0
    while t < f - .06: po(tambor(1) if k % 2 == 0 else klong('tung'), t, (.36 if k % 2 == 0 else .42) + .01*k, .62 if k % 2 == 0 else -.62, .3); po(tambor(0) if k % 2 == 0 else klong('tang'), t, .16 if k % 2 == 0 else .20, .5 if k % 2 == 0 else -.5, .3); t += q; q = max(.12, q*.86); k += 1
    c = 27; po(tambor(0), s(c, .80), .44, 0, .5); po(gong_(1, 2.0), s(c, .80), .22, 0, .5); ha(lambda d: tiemblan((0, 1, 12, 13), d, .05, 1.0, 14), s(c, .10), s(c, DC.T_FR) - .10, .20, 0, .4, .02); po(golpazo(3), s(c, DC.T_FR), .92, 0, .55); po(gong_(-12, 4.0), s(c, DC.T_FR), .34, 0, .6)
    a, b = s(c, 1.95), s(c, 3.10); R = rejilla([a, b]); n = len(R) - 1          # empujan: los dos tambores a la vez y las cuerdas que suben de a medio tono
    for k in range(n): po(tambor(1 if k % 3 == 0 else 2), R[k], .16 + .16*k/n, .55, .2); po(klong('tung' if k % 3 == 0 else 'ting'), R[k] + (b - a)/n/2, .18 + .16*k/n, -.55, .2)
    for k in range(4): t = a + (b - a)*k/4; ha(lambda d, k=k: tiemblan((k, k + 6, k + 12), d, .7, 1.0), t, t + (b - a)/4, .13 + .025*k, .1*(-1)**k, .3, .03); ha(lambda d, k=k: bronce(k, d), t, t + (b - a)/4, .10 + .02*k, 0, .3, .03)
    ha(lambda d: cuerdas_((0,), d, 1.0, .4), s(c, 3.3), s(c, 5.45), .07, 0, .6); po(PS.oboe([(0, .26, 4), (.26, .42, 5), (.42, .80, 7), (.80, 1.15, 4)], 1.0, .7, 4), s(c, 3.52), .17, -.35, .6); po(gong_(12, 2.4), s(c, 4.0), .10, -.3, .6)          # él: la melodía de los faroles
    po(hueco(), s(c, 4.34), .50, .3, .55); canta(s(c, 4.42), .115, .22, 24, (1, 1, 1, 1, 1, 1, 2.6), 7, .35, .6, 12)          # el otro: siete notas
    po(ching(True), s(c, 5.60), .10, -.2, .6); po(gong_(0, 2.6), s(c, 5.62), .24, 0, .6)          # se saludan
    a, b = s(c, 6.10), s(c, DC.T_CA); [(po(chelo(CUENTA[k] + 12, .09), a + (b - a)*k/7, .14 + .025*k, .25, .15), po(chelo(CUENTA[k], .09), a + (b - a)*k/7, .12 + .025*k, -.25, .15), po(tambor(2), a + (b - a)*k/7, .06 + .03*k, .4, .15), po(klong('ting'), a + (b - a)*(k + .5)/7, .06 + .03*k, -.4, .15)) for k in range(7)]; po(viene(.45), b - .45, .16, 0, .3); po(golpazo(3), b, 1.0, 0, .6); po(gong_(-12, 4.0), b, .36, 0, .6); ha(lambda d: voces_((12, 18, 24), d, 1.0, 'a', .02), b, b + .8, .20, 0, .6)
    # el duelo: cada uno con su banda. Cuando pega uno, manda la suya; en los choques, las dos juntas
    a = b + .33; f = z(c); D = DC.DU; Z_ = s(28, 0); R = rejilla([a, f, s(28, D['cruz'])]); banda(M, R, 'duelo', ('re',), .84, {}, lado=.22, sin='a'); banda(M, R, 'nin', ('re',), .74, {}, lado=-.30, sin='mvcb')
    c = 28; H = lambda *q: {s(c, D[k]): v for k, v in q}; an = [s(c, D['cruz']), s(c, D['baja']), s(c, D['rodilla']), s(c, D['punos']), s(c, D['alta']), s(c, D['sube']), s(c, D['canillas']), z(c)]; R = rejilla(an); ix = [int(np.argmin(np.abs(R - x))) for x in an]
    tr_ = lambda j, k: R[ix[j]:ix[k] + 1]; banda(M, tr_(0, 1), 'duelo', ('re',), .90, {an[0]: 1}, lado=.28); banda(M, tr_(1, 2), 'nin', ('sib',), 1.0, {an[1]: 1}, lado=-.34); banda(M, tr_(2, 3), 'duelo', ('sol',), .92, {an[2]: 1}, lado=.28); banda(M, tr_(3, 4), 'duelo', ('la',), .84, {an[3]: 2}, lado=.12); banda(M, tr_(3, 4), 'nin', ('la',), .74, lado=-.30, sin='mvcb'); banda(M, tr_(4, 5), 'nin', ('fa',), 1.0, {}, lado=-.34); banda(M, tr_(5, 6), 'duelo', ('sib', 're'), .94, {an[5]: 1, an[6]: 2}, lado=.28); banda(M, tr_(6, 7), 'duelo', ('re',), .90, {an[6]: 2}, lado=.12); banda(M, tr_(6, 7), 'nin', ('re',), .74, lado=-.30, sin='mvcb')
    po(PS.oboe([(0, .24, 7), (.24, .36, 5), (.36, .60, 4), (.60, .76, 5), (.76, 1.0, 2)], 1.0, .25, 6), an[1] + .06, .17, -.35, .3); po(PS.oboe([(0, .16, 9), (.16, .32, 7), (.32, .50, 5)], 1.0, .25, 7), an[4] + .02, .17, -.35, .3); po(arco([(0, .22, 31), (.22, .34, 32), (.34, .52, 31)], 1.0, 13), an[0] + .04, .16, .35, .3); po(arco([(0, .2, 32), (.2, .4, 31), (.4, .56, 29), (.56, .72, 35)], 1.0, 14), an[2] + .04, .17, .35, .3); po(arco([(0, .2, 31), (.2, .4, 32), (.4, .60, 35)], 1.0, 15), an[5] + .02, .17, .35, .3)
    # se metió alguien: la música se corta. Se miran. Y entonces, los dos juntos
    c = 29; ha(lambda d: tiemblan((0, 1), d, .05, 1.0), s(c, .75), s(c, DC.T_SE) - .06, .15, 0, .4, .02); [(po(tambor(0), s(c, t), v, .4, .4), po(klong('tung'), s(c, t) + .01, v, -.4, .4)) for t, v in ((.80, .30), (1.12, .34))]; po(golpazo(3), s(c, DC.T_SE), .84, 0, .45); [(po(tambor(1), s(c, DC.T_SE) + q, .34, .4, .2), po(klong('tung'), s(c, DC.T_SE) + q, .38, -.4, .2)) for q in (.35, .467, .70)]; ha(lambda d: bronce(1, d), s(c, DC.T_SE) + .02, z(c), .15, 0, .3, .05)
    # si gana, la tormenta le deja otra marca: la escala otra vez, y donde va la octava él cierra el puño
    c = 30; h = 86/30; ha(lambda d: tiemblan((-12, 0, 12), d, .10, 1.0), s(c, 2.05), s(c, h) - .05, .15, 0, .4, .03); [po(tambor(2 if k % 2 else 1), s(c, 2.35) + .117*k, .08 + .04*k, .1*(-1)**k, .2) for k in range(4)]; po(golpazo(3), s(c, h), .82, 0, .5); ha(lambda d: bronce(0, d), s(c, h), s(c, h) + .6, .15, -.2, .4); ha(lambda d: voces_((12, 15, 19), d, 1.0, 'a', .02), s(c, h), s(c, h) + .9, .18, .1, .6); a, b = s(c, 3.30), s(c, 4.58); ha(lambda d: cuerdas_((-12, 0, 7), d, 1.0, .4), a, b, .09, 0, .5)
    for k in range(7): t = a + (b - a)*k/7; po(bronce(CUENTA[k] + 12, round((b - a)/7*.96, 2), 1.0, False), t, .11 + .012*k, -.1, .5); po(tambor(1), t, .08 + .012*k, 0, .3)
    po(hueco(), b, .62, .1, .55); po(tambor(0), b, .32, 0, .4)
    # --- pierde. La escala va despacio, y cuando el rayo le llena la raya llega por fin la octava
    c = 31; e = .33; F_ = s(c, VI.T_LLENA); po(golpazo(1), s(c, 0), .5, 0, .5); x = bronce(0, 1.2); po(np.interp(np.cumsum(np.linspace(1, .35, len(x))), np.arange(len(x)), x), s(c, .02), .17, 0, .5); [po(tambor(0), s(c, t), v, 0, .5) for t, v in ((.70, .40), (1.40, .18), (2.0, .16), (2.80, .46), (3.45, .15), (4.05, .12))]
    ha(lambda d: cuerdas_((0, 7), d, 1.0, .3), s(c, 1.4), s(c, 1.78), .09, 0, .5, .1); ha(lambda d: cuerdas_((2, 8), d, 1.0, .2), s(c, 1.75), s(c, 2.10), .11, 0, .5, .1); ha(lambda d: cuerdas_((3, 11), d, 1.0, .2), s(c, 2.08), s(c, 2.78), .13, 0, .5, .03); ha(lambda d: cuerdas_((-12, -5), d, 1.0, .6), s(c, 3.0), s(c, 4.7), .09, 0, .6, .5)
    a = F_ - 7*e; L = [(e*k, e*(k + 1)*.99, CUENTA[k] + 24) for k in range(7)] + [(7*e, 7*e + 1.35, 36), (7*e + 1.35, 7*e + 1.75, 38), (7*e + 1.75, 7*e + 2.15, 40), (7*e + 2.15, 7*e + 3.10, 36)]; po(arco(L, 1.0, 16, .04), a, .30, .1, .6)          # canta de un solo arco: las siete, la octava, y sigue
    for k in range(7): t = a + e*k; po(campana_(CUENTA[k] + 24, 1.6), t, .05 + .012*k, -.2, .6); po(gota_(CUENTA[k] + 24, .7), t, .06 + .008*k, .3, .5); po(bronce(CUENTA[k] + 12, e, 1.0, False), t, .02 + .016*k, -.25, .5); po(tambor(1), t, .05 + .02*k, 0, .4)
    for ss, k0, k1 in (((-12, 0, 7), 0, 2), ((-4, 8, 15), 2, 4), ((-7, 5, 14), 4, 6), ((-5, 7, 13), 6, 7)): ha(lambda d, ss=ss: cuerdas_(ss, d, 1.0, .15), a + e*k0, a + e*k1, .10 + .012*k0, 0, .5, .15); ha(lambda d, ss=ss: voces_(tuple(x + 12 for x in ss[1:]), d, 1.0, 'u', .15), a + e*k0, a + e*k1, .05 + .012*k0, .15, .6, .15)
    for ss, x0, x1, v in (((-12, 0, 7, 16), 0, 1.35, 1.0), ((-7, 5, 12, 21), 1.35, 2.15, .88), ((-12, 0, 7, 16), 2.15, 3.35, .80)):          # re mayor, sol mayor, re mayor
        ha(lambda d, ss=ss: cuerdas_(ss, d, 1.0, .03 if not x0 else .15), F_ + x0, F_ + x1, .26*v, -.1, .6, .35); ha(lambda d, ss=ss: voces_(tuple(x + 12 for x in ss[1:]) + (36,)*(not x0), d, 1.0, 'a' if x0 < 2 else 'o', .03 if not x0 else .15), F_ + x0, F_ + x1, .24*v, .15, .7, .4); ha(lambda d, ss=ss: bronce(ss[1], d), F_ + x0, F_ + x1, .13*v, -.3, .5, .25); ha(lambda d, ss=ss: bronce(ss[3], d), F_ + x0, F_ + x1, .10*v, .3, .5, .25)
    ha(lambda d: cuerdas_((16, 28), d, 1.0, .02), F_, F_ + 1.35, .17, .2, .6, .4); ha(lambda d: cuerdas_((16, 28), d, 1.0, .1), F_ + 2.15, F_ + 3.35, .14, .2, .6, .4)          # el fa sostenido: lo que lo hace mayor
    po(campana_(36, 4.0), F_, .36, 0, .7); po(campana_(24, 4.0), F_, .26, .1, .7); po(gong_(0, 5.0), F_, .34, 0, .7); po(tambor(0), F_, .48, 0, .5); [po(gota_((24, 28, 31, 36, 40, 43)[k % 6] + 12*(k // 6), .6), F_ + .10 + .085*k, .11 - .005*k, -.4 + .07*k, .7) for k in range(12)]; po(bajo_(0, 1.5), F_, .30, 0, .3)
    f = total; a = s(c, 10.12)          # «La octava eras tú»: las cuatro últimas notas, ahora sí hasta arriba
    ha(lambda d: cuerdas_((-5, 7, 13, 16), d, 1.0, .5), a, a + 1.02, .12, -.1, .6, .3); ha(lambda d: cuerdas_((-12, 0, 7, 16), d, 1.0, .15), a + 1.02, f - .05, .17, -.1, .6, .6); ha(lambda d: voces_((12, 19, 28), d, 1.0, 'o', .3), a + 1.02, f - .05, .12, .15, .7, .6); po(arco([(0, .34, 31), (.34, .68, 33), (.68, 1.02, 35), (1.02, 2.55, 36)], 1.0, 17, .04), a, .25, .1, .6); ha(lambda d: cuerdas_((16, 28), d, 1.0, .06), a + 1.02, f - .05, .15, .2, .6, .6); [po(gota_(x, .7), a + .34*k, .10, .3, .7) for k, x in enumerate((31, 33, 35, 36))]          # y la raya vacía del piso se llena de oro; po(campana_(36, 3.0), a + 1.02, .26, 0, .7); po(gong_(0, 4.0), a + 1.02, .26, 0, .7); po(tambor(0), a + 1.02, .20, 0, .5)

# ------------------------------------------------------------------------------ la pista entera
CRAC = dict(Volado=(.44, .48, .56), Tres_canillas=(.42, .48, .60), Paso_del_tigre=.62, Codo_en_picada=(.42, .62), La_novena=(.58, .70), Clinch=(.46, .54), Codos_que_suben=(.46, .60), Caida_del_rayo=.68, Dos_olas=(0, .56), Garra_de_tormenta=.64, Siete_truenos=.34, Rayas_sueltas=.32, Juramento=.66, Las_ocho=(.26, .26, .27, .28, .29, .30, .31, .32, .70), Cola_que_corta=(.52, .66), Tigres_gemelos=(0, .68), La_octava=(.64, .66, .68, .70, .74, .85), Muerte=.5, Te_vio=.40, Sombra=.30, Desafio=(.62, .74), Duelo_loop=(.34, .40, .48, .54, .62, .66), Los_dos=.40)
@una
def chasquido(i=0): return pico(mix(golpe_seco(540 - 22*i, 200, .11, .9, 4600), madera(840 + 44*i, .06)*.5, golpe_seco(330, 150, .15, .6, 1900)*.55, pico(paso_banda(ruido(int(.10*SR), 60 + i), 900, 4200)*_e(int(.10*SR), .016))*.45))          # lo que se oye del golpe en el parlante de un teléfono
def _golpes(e):
    """Los golpes de una escena, para el chasquido, la música que se agacha y la medición."""
    c = e['clip']; D = DC.DU; g = {'Te_vio': (52/30,), 'Muerte': (0.0,), 'Sombra': (.20, .48, .90, 1.40, 2.10), 'Desafio': (DC.T_FR, DC.T_CA), 'Duelo_loop': tuple(D[k] for k in ('jab', 'cruz', 'baja', 'rodilla', 'punos', 'canillas')), 'Los_dos': (DC.T_SE,), 'Dos_olas': (G['Dos_olas'][0], 74/30)}.get(c)
    return g if g is not None else G.get(c, ()) if e.get('ataque') else ()
def _relojes():
    import tigre_video as V
    GU = V.guion(); RO = [V.Rodaje(i) for i in range(len(GU))]; d = [r.cuadros()/V.FPS for r in RO]; return GU, d, np.concatenate([[0], np.cumsum(d)]), [_reloj(r) for r in RO]
def pista(partes=False):
    GU, d, t0, F = _relojes(); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); pegan, calla, nivel = [], [], np.zeros(int(total*100) + 60)
    for i, e in enumerate(GU):
        dv = -1 if e['W'] and e['W'][2] < 0 else 1
        def p(x, t, v=.5, lado=0.0, eco=.22, i=i, dv=dv):
            a = F[i](t)
            if -.30 < a < d[i] - .03 and v > 0:
                x = np.asarray(x, float)
                if a < 0: x = x[int(-a*SR):]; a = 0.0
                S.poner(corta(x[:int((d[i] - a + (1.6 if i == len(GU) - 1 else .55))*SR)], .06), float(t0[i]) + a, v, lado*dv, eco)
        efectos(p, i, e)
        for j, h in enumerate(_golpes(e)):          # el golpe en el parlante de un teléfono; la música se agacha un instante
            c = e['clip']; q = CRAC.get(c, .3); q = q[min(j, len(q) - 1)] if isinstance(q, tuple) else q; suave = (c == 'Las_ocho' and j < 8) or c in ('Rayas_sueltas', 'Sombra')
            if q and -.05 < F[i](h) < d[i]: pegan.append((float(t0[i]) + F[i](h), .24 if suave else .52)); p(chasquido(j % 8), h, q, .10, .10)
        for k in range(int(t0[i]*100), int(t0[i + 1]*100)):          # cuánto llueve en cada toma
            tc = e['t0'] + k/100 - t0[i]; q = [w for w in e['tomas'] if w['q'][0][0] <= tc + .01] or e['tomas'][:1]; a = q[-1]['agua']; nivel[k] = (a if a is not None else .75)*(1 - (float(np.clip((tc - e['calma'][0])/(e['calma'][1] - e['calma'][0]), 0, 1)) if e.get('calma') else 0))
    nivel = np.convolve(np.pad(nivel, 30, mode='edge'), np.hanning(61)/np.hanning(61).sum(), 'valid'); s = lambda i, x=0.0: float(t0[i]) + min(d[i], max(0.0, F[i](x))); z = lambda i: float(t0[i + 1]); tocar(M, s, z, total)
    for i, h, a in ((25, K.T_OCTAVO, .15), (25, G['La_octava'][5], .13), (22, 86/30, .09), (27, DC.T_FR, .09), (27, DC.T_CA, .05), (15, G['Caida_del_rayo'][0], .05), (18, G['Garra_de_tormenta'][0], .06), (23, G['Cola_que_corta'][1], .06), (24, G['Tigres_gemelos'][1], .05), (7, 52/30, .06), (13, 100/30, .05)): h = s(i, h); calla += [(h - a, h - .012, .02, .22)]          # el silencio justo antes también pega
    calla += [(s(29, .06), s(29, .74), .0, 1.0)]; ir = respuesta_sala(1.9, .50, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = tono(out[0], TONO[0]), tono(out[1], TONO[1]); n = sfx.shape[1]; am = lluvia(total + .4, nivel)[:, :n]; am = np.pad(am, ((0, 0), (0, n - am.shape[1]))); t = np.arange(n)/SR; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*1.5); g1, g2, g3 = np.ones(n), np.ones(n), np.ones(n)
    for a, b, q1, q2 in calla: k = np.clip((t - a)/.05, 0, 1)*np.clip((b - t)/.010, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2); g3 *= 1 - k*(1 - max(q2, .5))
    for h, q in pegan: du *= 1 - q*(t >= h + .004)*np.exp(-np.clip(t - h, 0, None)/.10)
    S_, M_, A_ = sfx*NIVELES[0]*g2, mus*du*NIVELES[1]*g1, am*NIVELES[2]*(.35 + .65*du)*g3; x = S_ + M_ + A_; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.9).clip(0, 1)*np.minimum(1, t/.05)
    if partes: return S_[:, :n], M_[:, :n], A_[:, :n], x
    x = paso_alto(x, 30); k = int(.01*SR); m = n//k; L = np.sqrt((x[:, :m*k].reshape(2, m, k)**2).mean((0, 2))); L = np.convolve(np.pad(L**2, 70, mode='edge'), np.hanning(141)/np.hanning(141).sum(), 'valid')[:m]; q = np.clip((-15.5 - 10*np.log10(L + 1e-6))*.27, -4.0, 3.0); q = np.convolve(np.pad(q, 50, mode='edge'), np.hanning(101)/np.hanning(101).sum(), 'valid')[:m]          # la mano en la perilla: acerca lo muy fuerte y lo muy bajito, tan despacio que no se nota
    return dominar(x*10**(np.interp(np.arange(n), np.arange(m)*k + k/2, q)/20), -15.5, .84)
NIVELES = (.95, 1.10, 1.0)          # efectos, música y lluvia
TONO = (((30, -4), (80, -2.5), (200, -2), (400, 0), (900, 2.5), (1800, 3.5), (3500, 2.5), (8000, .5), (16000, 0)), ((30, -5), (70, -3.5), (140, -1), (280, 1), (550, 2.5), (1100, 4.5), (2000, 6), (3500, 6), (7000, 4), (16000, 2)))          # (hercios, decibeles) de los efectos y de la música: menos sótano y más de lo que sale por el parlante de un teléfono
def tono(x, P):
    """Sube y baja partes del sonido sin correrlo de su lugar."""
    f = np.array([0, *[q[0] for q in P], SR/2]); g = np.array([P[0][1], *[q[1] for q in P], P[-1][1]]); w = np.linspace(0, SR/2, 2049); h = 10**(np.interp(np.log(w + 20), np.log(f + 20), g)/20); k = np.roll(np.fft.irfft(h, 4096), 2048)*np.hanning(4096); return np.array([signal.oaconvolve(c, k)[2048:2048 + len(c)] for c in x])
def junta(salida, tasa=7.0, w=None):
    """Une las escenas (sin puntitos) con su sonido a -14 LUFS. tasa: millones de bits por segundo; dos vueltas, para darle más a lo que se mueve. Si solo cambió el sonido, el video no se vuelve a comprimir."""
    import tigre_video as V
    n = len(V.guion()); C_ = V.limpias(); assert len(C_) == n, f'faltan escenas: hay {len(C_)} de {n}'; l, mudo, so = f'{V.OUT}/lista.txt', f'{V.OUT}/mudo.mp4', f'{V.OUT}/sonido.m4a'; open(l, 'w').writelines(f"file '{c}'\n" for c in C_); w = w or f'{V.OUT}/pista.wav'; x = pista(); guardar(x, w)
    def af(g, tasa_='256k', q=()): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', f'volume={g:.3f},aresample=192000,alimiter=limit=.67:level=0:attack=5:release=80,aresample=48000,lowpass=f=16500', '-c:a', 'aac', '-b:a', tasa_, *q, so], check=True); return sonoridad(so)
    ga = 10**((-14 - sonoridad(w)[0])/20); ga *= 10**((-14 - af(ga)[0])/20)
    for prueba in (('256k',), ('252k',), ('264k',), ('256k', ('-aac_coder', 'fast')), ('288k',)):          # al compresor a veces se le escapa un chasquido en un solo pedacito: se prueba otra tasa hasta que no
        lu, pi = af(ga, *prueba)
        if pi < -1.5: break
    print('sonido', prueba, lu, 'LUFS, pico', pi)
    if not os.path.exists(mudo) or os.path.getmtime(mudo) < max(os.path.getmtime(c) for c in C_):
        vi = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-map', '0:v', '-an', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{tasa}M', '-maxrate', f'{2.2*tasa}M', '-bufsize', f'{3*tasa}M', '-pix_fmt', 'yuv420p', '-passlogfile', f'{V.OUT}/vueltas']; subprocess.run([*vi, '-pass', '1', '-f', 'null', '-'], check=True); subprocess.run([*vi, '-pass', '2', mudo], check=True)
    tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', so, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB', 'sonoridad', sonoridad(salida))
def mide(wav):
    """Cuánto sobresale cada golpe del promedio de su escena, entero y en el parlante de un teléfono (sobre 250 Hz). Menos de 1 dB no se nota."""
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); x = x.T.astype(float); x /= 32768.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x); GU, d, t0, F = _relojes(); db = lambda q, a, b: 20*math.log10(math.sqrt((q[:, max(0, int(a*sr)):int(b*sr)]**2).mean()) + 1e-9)
    for i, e in enumerate(GU):
        f = F[i]; H = [h for h in _golpes(e) if -.05 < f(h) < d[i]]; mx = lambda q, h: max(db(q, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(q, t0[i], t0[i + 1]); print(f"{i:2d} {t0[i]:6.2f} s  {e['clip']:18s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f}s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h in H) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(sys.argv[2])
    elif sys.argv[1] == 'pista': guardar(pista(), os.path.abspath(sys.argv[2])); print(sonoridad(sys.argv[2]))
    elif sys.argv[1] == 'escena': GU, d, t0, F = _relojes(); i = int(sys.argv[2]); x = pista(); guardar(x[:, int(t0[i]*SR):int(t0[i + 1]*SR)], os.path.abspath(sys.argv[3]))
