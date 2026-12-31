"""Sonido del video de la Pantera Muay Thai: los golpes con cada arma, su rugido, el muñeco de paja, los faroles, y la música de ring tailandés que se apura con cada asalto.

La música es propia, escrita con la afinación de siete pasos iguales de Tailandia: un oboe que no para de soplar, dos tambores que se contestan, los platillos y los gongs.
El público son sus mil faroles: gritan «¡oéi!» en cada golpe, como en el estadio.
Lo usa pantera_video.py junta. Escuchar una escena sola: python3 herramientas/pantera_sonido.py Canillazo salida.wav
Medir lo que no se puede escuchar: python3 herramientas/pantera_sonido.py mide pista.wav
"""
import math, os, subprocess, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar, voz
from ardilla_sonido import pico, pop, madera, tin, brillitos, fuu, ras, pum, cachetada, estira, hojas, paso_, zumbido
from comando_sonido import une_, porrazo, trapo, caida, tela, crac_, redoble, papel
from zorrillo_sonido import fuego, forma, en, N_, R_, flama, mecha
import cangrejo_maestro_sonido as CM
import pantera_ataques as K
G = K.GOLPES
def corta(x, seg=.04): x = np.array(x, float); m = min(len(x), int(seg*SR)); x[-m:] *= np.linspace(1, 0, m); return x
_GU = {}
def una(f):
    """Los sonidos que se repiten se hacen una sola vez."""
    def g(*a, **k):
        c = (f.__name__, a, tuple(sorted(k.items())))
        if c not in _GU: _GU[c] = f(*a, **k)
        return _GU[c].copy()
    return g

# ------------------------------------------------------------------------------ la música: instrumentos
SOL = 349.2
tai = lambda g, base=SOL: base*2.0**(g/7.0)          # siete pasos iguales por octava: ni mayor ni menor, tailandés
def oboe(L, v=1.0, suave=0.0, sem=1):
    """El pi java: un solo soplo largo que pasa de nota en nota resbalando, con mordentes. L = [(desde, hasta, grado)] en segundos."""
    r = R_(sem); fin = max(b for _, b, _ in L) + .10; n = int(fin*SR); t = np.arange(n)/SR; f = np.zeros(n); a = np.zeros(n); u = L[0][2]
    for i, (t0, t1, g) in enumerate(L):
        i0, i1 = int(t0*SR), min(n, int(t1*SR)); m = i1 - i0
        if m <= 0: continue
        q = np.arange(m)/SR; gr = g + (u - g)*np.exp(-q/.016)
        if t1 - t0 > .26: gr = gr + 1.0*((q > .045) & (q < .092)) + (1.0*((q > .150) & (q < .190)) if r.random() < .4 and t1 - t0 > .45 else 0)          # mordente
        vi = np.clip((q - .16)/.25, 0, 1)*.085*np.sin(2*np.pi*5.7*q + r.uniform(0, 6)); f[i0:i1] = gr + vi; a[i0:i1] = (1 - .34*np.exp(-q/.018))*np.minimum(1, (m/SR - q)/.012 if i + 1 < len(L) and L[i + 1][0] > t1 + .02 else 1); u = g
    k = np.hanning(int(.012*SR)*2 + 1); k /= k.sum(); vacio = a <= 0; f[vacio] = np.interp(np.flatnonzero(vacio), np.flatnonzero(~vacio), f[~vacio]) if (~vacio).any() else 0; f = np.convolve(np.pad(f, len(k)//2, mode='edge'), k, 'valid')[:n]; a = np.convolve(np.pad(a, len(k)//2), k, 'valid')[:n]
    hz = tai(f)*(1 + .0025*np.interp(t, np.arange(0, fin + .1, .06), r.standard_normal(len(np.arange(0, fin + .1, .06))))); ph = 2*np.pi*np.cumsum(hz)/SR; x = np.zeros(n)
    for h in range(1, 19):
        w = h*hz; x += np.sin(h*ph + h*.7)*h**-.85*(.30 + 1.9*np.exp(-((w - 1150)/420)**2) + (1.5 - suave)*np.exp(-((w - 2750)/650)**2) + .5*np.exp(-((w - 4300)/900)**2))*(w < 14000)
    x += .10*paso_banda(ruido(n, sem + 3), 900, 5200)*(1 + np.sin(ph))
    if suave: x = paso_bajo(x, 5200 - 2600*suave)
    e = np.minimum(1, t/.03)*np.minimum(1, np.maximum(0, (fin - t)/.09)); return pico(x*a*e)*v
@una
def klong(cual, v=1.0):
    """Los dos tambores: el macho (agudo) y la hembra (grave); abiertos o con la palma."""
    f, d, sl, br = dict(ting=(318, .150, .30, 4200), ja=(410, .050, .95, 5200), tang=(236, .130, .45, 3000), tung=(142, .230, .30, 1700), pa=(196, .060, .85, 3200))[cual]; n, t = T(.6); x = sum(a*np.sin(2*np.pi*np.cumsum(f*r*(1 + .30*np.exp(-t/.014)))/SR + r)*np.exp(-t/(d*q)) for r, a, q in ((1, 1.0, 1.0), (1.59, .45, .6), (2.14, .30, .45), (2.65, .18, .35), (3.6, .10, .25))); return pico(np.tanh((x + sl*paso_banda(ruido(n, 4), 700, br)*np.exp(-t/.010))*1.3))*v
@una
def ching(abierto=True, v=1.0): n, t = T(1.6 if abierto else .16); x = sum(a*np.sin(2*np.pi*f*t + f)*np.exp(-t/d) for f, a, d in ((3120, 1.0, .55), (3138, .8, .60), (5230, .6, .32), (5262, .45, .34), (7900, .35, .18), (10400, .2, .10))); return pico(x*(1 if abierto else np.exp(-t/.022)) + .3*paso_alto(ruido(n, 6), 6000)*np.exp(-t/.006))*v
@una
def gong(g=0, seg=3.2, v=1.0):
    """Gong con pezón: un golpe redondo que se queda flotando."""
    f = tai(g, 87.3*2); n, t = T(seg); x = sum(a*np.sin(2*np.pi*f*r*t*(1 + .004*np.exp(-t/.05)) + p)*np.exp(-t/(d*seg*.40)) for r, a, d, p in ((.5, .35, 1.1, 0), (1, 1.0, 1.0, .3), (1.006, .55, .9, 1), (1.48, .30, .6, .6), (2.0, .52, .62, .2), (2.42, .34, .45, .9), (3.02, .26, .34, .4), (4.1, .16, .22, .5), (5.6, .11, .16, .2), (7.3, .07, .10, .8))); return pico(x*np.minimum(t/.004, 1) + .30*golpe_seco(f*1.5, f*.8, seg, .4, 1500)[:n])*v
# frases del oboe: (grado, tiempo, largo); ocho tiempos cada una
FR = dict(A=[(4, 0, 1.5), (5, 1.5, .5), (4, 2, 1), (2, 3, 1), (1, 4, 1), (2, 5, .5), (4, 5.5, .5), (2, 6, 1.9)], B=[(5, 0, 1), (7, 1, 1.5), (5, 2.5, .5), (4, 3, 1), (2, 4, 1), (1, 5, 1), (0, 6, 1.9)], C=[(7, 0, .5), (8, .5, .5), (7, 1, 1), (5, 2, 1), (4, 3, .5), (5, 3.5, .5), (4, 4, 1), (2, 5, 1), (4, 6, 1.9)], D=[(2, 0, .5), (4, .5, .5), (5, 1, 1), (4, 2, .5), (2, 2.5, .5), (1, 3, 1), (0, 4, 1.5), (1, 5.5, .5), (0, 6, 1.9)],
          P=[(4, 0, .5), (4, .5, .5), (5, 1, .5), (7, 1.5, .5), (5, 2, .5), (4, 2.5, .5), (2, 3, .5), (4, 3.5, .5), (1, 4, .5), (2, 4.5, .5), (4, 5, .5), (2, 5.5, .5), (1, 6, 1), (2, 7, .95)], Q=[(7, 0, 1), (9, 1, .5), (8, 1.5, .5), (7, 2, .5), (5, 2.5, .5), (4, 3, 1), (5, 4, .5), (7, 4.5, .5), (5, 5, .5), (4, 5.5, .5), (2, 6, 1.95)], S=[(9, 0, .75), (9, .75, .25), (11, 1, 1), (9, 2, .5), (8, 2.5, .5), (7, 3, 1), (9, 4, .5), (7, 4.5, .5), (5, 5, .5), (7, 5.5, .5), (4, 6, 1.95)], U=[(2, 0, .5), (4, .5, .5), (2, 1, .5), (1, 1.5, .5), (2, 2, 1), (4, 3, .5), (5, 3.5, .5), (7, 4, .5), (5, 4.5, .5), (4, 5, .5), (2, 5.5, .5), (4, 6, 1.95)])
TEMA = [[(4, 0, 2), (5, 2, 1), (7, 3, 3)], [(5, 0, 1), (4, 1, 1), (2, 2, 1), (4, 3, 3)], [(2, 0, 2), (4, 2, 1), (5, 3, 2), (4, 5, 1)], [(1, 0, 2), (2, 2, 1), (0, 3, 3)], [(4, 0, 2), (5, 2, 1), (9, 3, 3)], [(8, 0, 1), (7, 1, 1), (5, 2, 1), (7, 3, 3)], [(5, 0, 1), (4, 1, 1), (2, 2, 1), (4, 3, 2), (1, 5, 1)], [(0, 0, 5.4)]]          # el tema del farol, para la victoria y el final
def musica(Z, t0, t1, tipo, vol, b0=70, b1=None, desde=0, sem=1):
    """tipo: calma (saludo), pelea, tambores (solo ellos), magia (pelea con gongs y voces graves) o tema. b0 → b1: pulsos por minuto al empezar y al terminar."""
    b1 = b1 or b0; ta = 0.0; B = []; dur = t1 - t0
    while ta < dur + 1: B.append(ta); ta += 60/(b0 + (b1 - b0)*min(1, ta/max(.1, dur)))
    B = np.array(B); at = lambda q: float(np.interp(q, np.arange(len(B)), B)); N = int(np.searchsorted(B, dur - .02))
    def g(x, q, v, lado=0.0, eco=.22):
        s = at(q)
        if s < dur - .03: x = np.asarray(x, float); Z.poner(corta(x[:int((dur - s + .25)*SR)], .20) if s + len(x)/SR > dur + .25 else x, t0 + s, v*vol, lado, eco)
    if tipo == 'tema':
        for c in range(int(N/6) + 1):
            f = TEMA[(c + desde) % 8]; q0 = 6*c; L = [(at(q0 + a), min(dur, at(q0 + a + d*.98)), k) for k, a, d in f if at(q0 + a) < dur - .08]
            if not L: break
            i0 = L[0][0]; Z.poner(oboe([(a - i0, b - i0, k) for a, b, k in L], 1.0, .9, sem + c), t0 + i0, .17*vol, -.12, .55); [Z.poner(flauta(tai(k + 7), b - a, .8), t0 + a, .20*vol, .16, .6) for a, b, k in L]; ac = ((0, 2, 4), (4, 6, 8), (2, 4, 6), (0, 2, 4), (0, 2, 4), (3, 5, 7), (1, 4, 6), (0, 2, 4))[(c + desde) % 8]
            for k in ac: Z.poner(corta(cuerdas(tai(k, SOL/2), min(dur - at(q0), at(q0 + 6) - at(q0)), .8), .3), t0 + at(q0), .115*vol, .1*(k - 3)/3, .55)
            g(gong(ac[0] - 7 if ac[0] > 2 else ac[0], 3.4), q0, .30, .2, .5); [g(ching(True, 1.0), q0 + a, .05, -.3, .5) for a in (0, 3)]; [g(corta(marimba(tai(ac[j % 3] + 7), .6), .1), q0 + a, .10, .28, .5) for j, a in enumerate((0, 1, 2, 3, 4, 5))]
        return
    calma = tipo == 'calma'; frs = ('A', 'B', 'C', 'D') if calma else ('P', 'Q', 'U', 'S')
    for q in range(N):
        c = q % 8; m = q % 4
        if calma:
            g(ching(m % 2 == 0), q, .075 if m % 2 == 0 else .06, -.32, .4); g(klong('tung'), q, .30, .1, .3) if m == 0 else None; g(klong('ting'), q + .5, .13, -.15, .3) if m in (1, 3) else None; g(klong('tang'), q, .17, -.1, .3) if m == 2 else None; g(klong('ja'), q + .75, .08, -.15, .3) if c == 7 else None; g(gong(0, 3.6), q, .24, .22, .5) if c == 0 else None
        else:
            for cual, a, v in (('tung', 0, .42), ('ting', .25, .15), ('ting', .5, .20), ('tang', .75, .19)) if m in (0, 2) else (('pa', 0, .26), ('ting', .25, .17), ('tung', .5, .32), ('ja', .75, .17)) if m == 1 else (('tang', 0, .24), ('ja', .25, .17), ('ting', .5, .24), ('tung', .75, .30)): g(klong(cual), q + a, v, -.14 if cual in ('ting', 'ja') else .12, .20)
            g(ching(m % 2 == 0), q, .070 if m % 2 == 0 else .075, -.32, .25); g(gong(0 if c == 0 else 4, 1.6), q, .20, .24, .3) if c in (0, 4) else None; [g(klong('tang'), q + .125*j, .16 + .04*j, .1, .2) for j in range(8)] if c == 7 and (q//8) % 2 == 1 else None; g(pum(74, 40, .30, 500), q, .30, 0, .1) if m % 2 == 0 else None
            if tipo == 'magia' and c == 0: [Z.poner(corta(coro(tai(k, SOL/4), max(.3, min(dur - at(q), at(q + 8) - at(q))), .8, vocal='o'), .3), t0 + at(q), .13*vol, .15*(j - 1), .5) for j, k in enumerate((0, 4, 7))]
    if tipo == 'tambores': return
    for c in range(int(N/8) + 1):
        f = FR[frs[(c + desde) % 4]]; L = [(at(8*c + a), min(dur - .01, at(8*c + a + d)), k) for k, a, d in f if at(8*c + a) < dur - .10]
        if L: i0 = L[0][0]; Z.poner(oboe([(a - i0, b - i0, k) for a, b, k in L], 1.0, .75 if calma else .25, sem + c), t0 + i0, (.19 if calma else .155)*vol, -.05, .5 if calma else .28)
def noche(total, sem=4):
    """La selva de noche: grillos, ranas, agua lejos y, de vez en cuando, un geco que dice «to-kei»."""
    n = int(total*SR); t = np.arange(n)/SR; r = R_(sem); y = np.zeros((2, n))
    for f, hz, la, v in ((4180, 21, .25, .040), (4560, 17, .75, .034), (3650, 25, .55, .024)): e = np.clip(np.sin(2*np.pi*hz*t), 0, 1)**1.5*(np.sin(2*np.pi*.27*t*(1 + la) + la*9) > -.3); e = np.convolve(e, np.ones(90)/90, 'same'); x = np.sin(2*np.pi*f*t)*e*v; y[0] += x*(1 - la); y[1] += x*la
    def pon(x, a, la): i = int(a*SR); x = x[:max(0, n - i)]; y[0, i:i + len(x)] += x*(1 - la); y[1, i:i + len(x)] += x*la
    a = .8
    while a < total - .6: f = r.uniform(150, 260); d = r.uniform(.10, .20); m = int(d*SR); q = np.arange(m)/SR; la = r.uniform(.1, .9); x = paso_banda(np.sign(np.sin(2*np.pi*f*q))*(.6 + .4*np.sin(2*np.pi*f*.5*q)), 500, 2200)*np.sin(np.pi*q/d); [pon(x/np.abs(x).max()*r.uniform(.02, .045), a + .16*j, la) for j in range(int(r.integers(1, 4)))]; a += r.uniform(.8, 2.4)
    a = 4.6
    while a < total - 2:
        la = r.uniform(.15, .85); [pon(tokei()*(.10 - .012*j), a + .62*j, la) for j in range(4)]; a += r.uniform(22, 34)
    v = paso_banda(ruido(n, 9), 220, 900); return y + v/np.abs(v).max()*(.030 + .014*np.sin(2*np.pi*.13*t))
@una
def tokei(): return pico(np.concatenate([voz(520, 640, .10, 'oo', ronco=.25), np.zeros(int(.06*SR)), voz(700, 380, .20, 'aei', ronco=.45)]))

# ------------------------------------------------------------------------------ las gargantas
@una
def rugido(seg=1.0, f=92, fuerza=1.0, sem=2):
    """El rugido: tres gargantas a la vez, la mitad de la nota por debajo, aire rasgado y el pecho entero vibrando."""
    n, t = T(seg); r = R_(sem); u = t/seg; jit = np.interp(t, np.arange(0, seg + .03, .013), r.standard_normal(len(np.arange(0, seg + .03, .013)))); f0 = f*(1 + .55*np.sin(np.pi*np.minimum(1, u*1.25))**.8 - .22*u)*(1 + .055*jit); ph = 2*np.pi*np.cumsum(f0)/SR; ab = np.sin(np.pi*np.clip(u*1.1, 0, 1))**.5; out = np.zeros(n)
    src = sum(np.sin(k*ph + k*k*.3)*k**-.55 for k in range(1, 46))*(1 + .75*np.sin(ph/2) + .45*np.sin(ph/3 + 1)) + .5*sum(np.sin(k*ph*1.503)*k**-.6 for k in range(1, 26)); no = r.standard_normal(n)*(1.6 + 1.2*np.sin(ph) + .8*np.sin(ph/2)); src = src/np.std(src) + 1.15*no/np.std(no)
    for a, b, g in ((150, 430, 1.05), (430, 900, 1.0), (900, 1600, .90), (1700, 2900, .58), (3000, 5200, .32)): B = 512; q = paso_banda(src, a, b); out += q/np.std(q)*g*(.55 + .45*ab if a > 800 else 1)
    out = np.tanh(out*(1.1 + .7*fuerza)); su = paso_banda(r.standard_normal(n), 36, 150)*(1 + .8*np.sin(ph/2)); out = out + .75*fuerza*su/np.abs(su).max() + .45*np.sin(ph/2); e = np.minimum(1, t/.035)*np.clip((seg - t)/(.38*seg), 0, 1)**.8*(.72 + .28*np.sin(2*np.pi*(17 + 6*u)*t)); return pico(np.tanh(out*e*1.2))
def garg(tx, k=1.0, ronco=.6, gar=.74, viejo=.15): return pico(CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], gar, ronco, viejo))
@una
def esh(k=0):
    """Lo que suelta en cada golpe: aire entre los dientes con algo de voz."""
    f = (128, 142, 118, 150, 134)[k % 5]; v = garg([('e', .070, f*1.15, f*1.05), ('s', .110, f, f*.8)], 1.0, .7); n = len(v); t = np.arange(n)/SR; return pico(v*.8 + .75*pico(paso_banda(ruido(n, 11 + k), 1700, 6800))*np.minimum(t/.006, 1)*np.exp(-t/.060))
@una
def grito(k=0): f = (150, 168, 140)[k % 3]; return garg([('e', .06, f*.95, f*1.2), ('a', .20, f*1.25, f*.85)], 1.0, .95, .78)
@una
def grr(seg=.7, f=66): n, t = T(seg); x = rugido(seg, f, .6, 5); return pico(paso_bajo(x, 1500)*(.6 + .4*np.sin(2*np.pi*23*t)))
@una
def mm(a=104, b=78, seg=.42): return garg([('m', seg*.45, a, (a + b)/2), ('m', seg*.55, (a + b)/2, b)], 1.0, .35)
@una
def nariz(seg=.45): n, t = T(seg); return pico(paso_banda(ruido(n, 14), 500, 3200)*np.minimum(t/.05, 1)*np.exp(-t/(seg*.34)))          # resopla
@una
def toma_aire(seg=.6): n, t = T(seg); return pico(paso_banda(ruido(n, 15), 600, 4200)*(t/seg)**1.3*np.minimum((seg - t)/.04, 1).clip(0, 1) + .25*paso_banda(ruido(n, 16), 200, 600)*(t/seg))
@una
def jeje(): return une_(*[(garg([('e', .028, 128, 120), ('e', .085, 126 - 7*i, 98 - 6*i)], 1.0, .8), .185*i, 1 - .12*i) for i in range(3)])
@una
def jadeo(k=0): return pico(mix(toma_aire(.26)*.55, en(.31, mix(nariz(.34), garg([('a', .20, 104 - 4*k, 78)], 1.0, .9)*.35))))
@una
def gente(k=0, seg=.30, sube_=0.0):
    """Los mil faroles gritando «¡oéi!»: dieciséis gargantas que no entran juntas."""
    r = R_(30 + k); y = np.zeros(int((seg + .20)*SR)); V = [voz(f*(1 + sube_)*1.02, f*(1 + sube_)*(1.18 if i % 2 else 1.08), seg, 'oei', ronco=.35 + .1*(i % 3)) for i, f in enumerate((132, 158, 186, 214, 262, 311))]
    for i in range(16): x = V[i % 6]; ve = r.uniform(.90, 1.12); x = np.interp(np.arange(0, len(x) - 1, ve), np.arange(len(x)), x); a = int(abs(r.normal(0, .030))*SR); m = min(len(x), len(y) - a); y[a:a + m] += pico(x)[:m]*r.uniform(.4, 1)
    return pico(paso_banda(y, 180, 4600))
# el muñeco 1001: tela por fuera, paja por dentro y poca voz
@una
def uy(k=0): return pico(paso_bajo([lambda: voz(560, 760, .15, 'ui'), lambda: voz(820, 470, .24, 'ai'), lambda: voz(620, 880, .12, 'oi'), lambda: voz(900, 430, .34, 'aou', vib=.03)][k % 4](), 3600))
@una
def ayyy(seg=.7, f=880): return pico(paso_bajo(np.concatenate([voz(f*.8, f, seg*.3, 'ua', vib=.02), voz(f, f*.36, seg*.7, 'aou', vib=.035)]), 3600))
@una
def paja(seg=.25, sem=3): return pico(hojas(seg, 26, .12)*.8 + .6*crepitar(seg, 420, .9, sem)[:len(hojas(seg, 26, .12))])
@una
def tiembla(seg=.8): n, t = T(seg); r = R_(8); y = np.zeros(n); [y.__setitem__(slice(i, i + len(q)), y[i:i + len(q)] + q[:n - i]) for i, q in ((int(a*SR), madera(900 + 260*(j % 3), .03)*(.5 + .5*(j % 2))) for j, a in enumerate(np.arange(.02, seg - .05, .062)))]; return pico(y)
def pasitos(a, b, cada=.17): return [(pico(mix(paso_(k % 2, 190), paja(.08)*.25)), a + cada*k) for k in range(int((b - a)/cada) + 1)]

# ------------------------------------------------------------------------------ los golpes: cada arma suena distinto, y todos tienen algo arriba de 250 Hz para el parlante del teléfono
@una
def puno_s(f=1.0): return pico(np.tanh(mix(cachetada()*.75, golpe_seco(250/f, 82, .13, .8, 3400)*.95, pum(150/f, 46, .24, 1000)*.75, madera(430/f, .07)*.35, paja(.12)*.25)*1.3))
@una
def codo_s(): return pico(np.tanh(mix(crac_()*.85, golpe_seco(330, 105, .12, .95, 5200)*.95, madera(560, .10)*.6, pum(140, 44, .28, 900)*.7, paja(.16)*.3)*1.35))
@una
def rodilla_s(k=0): return pico(np.tanh(mix(pum(128 - 8*k, 36, .36, 900)*1.05, golpe_seco(230, 64, .18, .8, 2600)*.85, cachetada()*.40, tela(.14)*.35, paja(.20)*.35)*1.35))
@una
def canilla_s(f=1.0): return pico(np.tanh(mix(golpe_seco(210/f, 50, .26, .95, 3800)*1.0, madera(330/f, .16)*.75, madera(505/f, .10)*.45, cachetada()*.65, pum(100/f, 33, .46, 750)*.95, paja(.22)*.35)*1.45))
@una
def teep_s(): return pico(np.tanh(mix(pum(112, 30, .52, 800)*1.1, golpe_seco(220, 58, .18, .8, 2600)*.85, cachetada()*.35, en(.02, fuu(.34, 1500, 260, .10))*.55, paja(.24)*.35)*1.35))
@una
def pisa_s(k=1.0): return pico(np.tanh(mix(pum(105, 27, .62, 650)*1.15, golpe_seco(190, 46, .22, .9, 2200)*.8, madera(260, .16)*.5, en(.02, une_(*[(madera(700 + 260*(i*3 % 5), .05), .035*i, .5) for i in range(6)]))*.35)*1.3*k))
@una
def arde(seg=.55): return pico(mix(flama(), pum(110, 34, .40, 700)*.6, en(.03, crepitar(max(.2, seg - .03), 380, 1.0))*.5))
@una
def estalla(): n, t = T(2.0); r = R_(5); cu = np.tanh(paso_banda(r.standard_normal(n), 45, 1500)*np.exp(-t/.24)*3.0); return pico(np.tanh((cu + np.pad(pum(98, 22, 1.2, 420), (0, n))[:n]*1.35 + np.pad(crepitar(1.4, 420, 1.0), (0, n))[:n]*np.exp(-t/.5)*.35)*1.25))
@una
def filo(seg=.30, f0=420, f1=3400, p=.70): return fuu(seg, f0, f1, p)
@una
def punta(k=0): return pico(mix(metalico(tai(7 + k, 420), .7, (1, 1.51, 2.4, 3.9), 9)*.55, fuu(.16, 700, 5200, .35)*.55, golpe_seco(240, 90, .10, .7, 3400)*.6))
@una
def runa(k=0): return pico(mix(campana(tai(7 + k), .5, .7), en(.02, tin(tai(14 + k), .5))*.35))
@una
def latido(): return une_((pum(66, 38, .20, 260), 0, 1.0), (pum(58, 34, .22, 240), .19, .75))
@una
def silba(seg=.8, f=1500): n, t = T(seg); g = barrido(seg, f, f*.42, 1.4); return pico((sen(g) + .3*sen(2.01*g))*np.minimum(t/.06, 1)*(t/seg)**.7 + .25*paso_banda(ruido(n, 6), 700, 4200)*(t/seg)**2)
@una
def soga_s(seg=.4, sem=1):
    """La soga que se aprieta: chirridos cortos y secos."""
    n, t = T(seg); r = R_(sem); y = np.zeros(n); a = 0.0
    while a < seg - .02: x = madera(r.uniform(260, 520), .035)*r.uniform(.3, 1); i = int(a*SR); y[i:i + len(x)] += x[:n - i]; a += r.uniform(.010, .030)
    return pico(paso_banda(y + .25*ruido(n, 7), 260, 3600)*np.minimum(t/.04, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))
@una
def bicho_s(seg=1.0): n, t = T(seg); f = 410*(1 + .16*np.sin(2*np.pi*2.3*t) + .06*np.sin(2*np.pi*7*t)); return pico(paso_banda(sum(sen(k*f)/k for k in range(1, 9)), 300, 4200)*(.6 + .4*np.sin(2*np.pi*29*t))*np.minimum(t/.1, 1)*np.minimum((seg - t)/.12, 1).clip(0, 1))

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, c):
    """p(sonido, segundo del clip, volumen, lado, eco). Nin a la izquierda (z) y el muñeco a la derecha (r); el video los da vuelta si hace falta."""
    g = G.get(c, ()); z, r = -.22, .28; oei = lambda t, v=.30, k=0, s=0.0: p(gente(k, .30, s), t + .03, v, 0, .45); cae = lambda t, v=.70: (p(caida(), t, v, r, .3), p(paja(.3, 5), t + .02, v*.30, r))
    if c == 'Idle_loop': p(gong(-3, 4.0), .05, .50, 0, .6); p(nariz(.7), .55, .16, z); p(grr(.9, 60), 1.75, .20, z); p(soga_s(.35), 2.85, .15, z)
    elif c == 'Cuenta_faroles': p(mm(108, 92, .30), .55, .22, z); [p(runa(k), .68 + .52*i, .13, .2 - .1*i, .6) for i, k in enumerate((0, 2, 4))]; p(mm(98, 74, .5), 1.95, .20, z); p(papel(.25), 2.55, .22, z); p(tin(1568, .5), 2.75, .07, z); p(nariz(.6), 3.30, .18, z)
    elif c == 'Medita': p(garg([('o', .5, 74, 76), ('m', .8, 76, 74)], 1, .15, .7, .3), .9, .22, z, .6); p(bicho_s(1.7), 1.05, .11, .15); p(tela(.14), 2.40, .20, .1); p(filo(.12, 800, 4200, .8), 2.50, .30, .1); p(cachetada(), 2.62, .22, .1); p(grr(.45, 64), 3.30, .13, z); p(bicho_s(.6), 4.45, .10, .2); p(tin(2093, .5), 4.40, .08, .2); p(mm(92, 78, .35), 4.70, .20, z)
    elif c == 'Se_venda': p(soga_s(.3, 1), .62, .22, z); p(soga_s(.35, 2), .96, .34, z); p(garg([('e', .16, 120, 105), ('s', .10, 100, 90)], 1, .8), 1.10, .16, z); p(soga_s(.45, 3), 1.38, .38, z); p(ras(.10, 2600), 1.98, .26, z); p(puno_s(1.2), 2.45, .24, z); p(nariz(.4), 2.52, .15, z)
    elif c == 'Sombra':
        for i, (t, a) in enumerate(((.18, .28), (.46, .32), (.82, .36), (1.16, .38), (1.62, .42), (2.42, .52))): p(filo(.20, 500, 3600, .72), t - .14, a, z); p(esh(i), t - .02, .28, z); p(tela(.10), t, .14, z)
        [p(pico(paso_(k % 2, 130)), .30 + .46*k, .16, z) for k in range(7)]; p(nariz(.5), 3.15, .18, z)
    elif c == 'Saluda': p(tela(.22), .25, .16, z); p(ching(True), .55, .20, 0, .6); p(gong(0, 3.0), .95, .34, 0, .6); p(mm(88, 80, .7), 1.05, .22, z, .5); p(ching(True), 2.05, .12, 0, .6)
    elif c == 'Te_vio':
        p(grr(.8, 58), .10, .30, z); p(latido(), .28, .30); p(latido(), .78, .32); p(soga_s(.3, 2), .84, .18, z); p(tela(.2), 1.36, .16, z); p(filo(.26, 500, 2600, .5), 1.95, .30, z); p(une_(*[(tin(1318 + 120*i, .3), .07*i, .6) for i in range(4)]), 2.05, .10, .2); p(filo(.5, 1500, 700, .5), 2.10, .12, .3); h = 2.74; p(mix(madera(420, .12), tin(1175, .9)*.5), h, .50, .45, .4); p(ching(True), h + .02, .22, .45, .6); p(puno_s(1.1), 2.96, .34, z); p(nariz(.35), 2.98, .16, z)
    elif c == 'Te_invita': [p(q, t, .24, r) for q, t in pasitos(.10, 1.0, .22)]; p(tiembla(1.6), .45, .15, r); p(uy(0), .30, .22, r); p(filo(.16, 700, 3000, .6), .30, .20, z); [p(tela(.08), t, .16, z) for t in (.86, 1.20)]; p(mm(116, 128, .22), .88, .34, z); p(uy(2), 1.45, .24, r); p(ching(False), 1.20, .14)
    elif c == 'Uno_dos':
        for i, h in enumerate(g): p(filo(.16, 700, 4200, .75), h - .13, .36, z); p(esh(i), h - .03, .40, z); p((puno_s(1.1), puno_s(.92), codo_s())[i], h, (.66, .76, 1.0)[i], .06*i, .22); oei(h, (.16, .20, .34)[i], i); p(uy((2, 0, 1)[i]), h + .05, (.12, .14, .26)[i], r)
    elif c == 'Canillazo': h = g[0]; p(soga_s(.3, 4), .30, .14, z); p(pico(paso_(0, 120)), .60, .26, z); p(filo(.30, 320, 3600, .80), h - .26, .62, z); p(grito(0), h - .06, .46, z); p(canilla_s(), h, 1.0, .05, .32); oei(h, .46, 1); p(uy(1), h + .05, .30, r); p(paja(.4), h + .04, .22, r); [p(uy(2), h + .62 + .30*i, .13, r) for i in range(2)]; [p(q, t, .15, r) for q, t in pasitos(h + .60, h + 1.1, .26)]
    elif c == 'Teep': h = g[0]; p(tela(.2), .35, .16, z); p(filo(.20, 420, 2600, .78), h - .17, .46, z); p(esh(1), h - .03, .44, z); p(teep_s(), h, 1.0, .05, .34); oei(h, .40, 2); p(ayyy(.5, 760), h + .06, .26, r); p(filo(.4, 1400, 420, .15), h + .04, .28, r); cae(h + .50, .80); p(une_(*[(paso_(k % 2, 150), .06*k, .6) for k in range(4)]), h + .54, .14, r)
    elif c == 'Rodillazo_volador':
        h = g[0]; p(nariz(.3), .28, .18, z); [p(pico(paso_(k % 2, 118)), t, .42, z) for k, t in enumerate((.55, .64, .73))]; p(grito(1), .78, .42, z); p(filo(.44, 300, 2900, .85), h - .42, .60, 0); p(rodilla_s(), h, 1.0, .1, .35); p(codo_s(), h, .35, .1); oei(h, .54, 3); p(ayyy(.8, 900), h + .06, .32, r, .4); p(pisa_s(.8), 1.40, .34, .1); p(porrazo(1.2), h + .66, .5, .5); cae(h + .66, .85); [p(pico(paso_(k % 2, 120)), t, .24, z) for k, t in enumerate((2.10, 2.54))]
    elif c == 'Codo_giratorio': h = g[0]; p(pico(paso_(1, 120)), .58, .26, z); p(filo(.40, 260, 3000, .85), h - .36, .56, 0); p(filo(.26, 420, 1500, .4), h - .34, .24, z); p(esh(3), h - .03, .44, z); p(codo_s(), h, 1.0, .06, .32); oei(h, .42, 4); p(uy(1), h + .05, .30, r); p(paja(.35, 4), h + .05, .24, r); p(une_(*[(uy(0), .30*i, .8) for i in range(2)]), h + .62, .16, r); [p(q, t, .13, r) for q, t in pasitos(h + .55, 2.05, .22)]
    elif c == 'Clinch':
        a = g[0]; p(tela(.24), .30, .20, z); p(filo(.14, 700, 2600, .7), a - .12, .32, z); p(mix(cachetada(), tela(.16))*.8, a, .50, .05); p(uy(2), a + .05, .28, r)
        for k in (1, 2, 3): p(filo(.14, 420, 2000, .8), g[k] - .12, .28, z); p(esh(k), g[k] - .03, .36, z); p(rodilla_s(k - 1), g[k], .78 + .10*k, .05, .25); oei(g[k], .26 + .11*k, k, .04*k); p(uy((0, 2, 1)[k - 1]), g[k] + .05, .16, r)
        h = g[4]; p(filo(.34, 420, 2400, .45), h - .06, .40, .1); p(garg([('a', .16, 140, 104)], 1, .9), h - .04, .28, z); p(ayyy(.5, 820), h + .02, .26, r); cae(h + .50, .85); p(nariz(.4), h + .30, .16, z)
    elif c == 'Barrida': h = g[0]; p(tela(.22), .35, .18, z); p(pico(ras(.5, 700)), .70, .22, z); p(filo(.44, 200, 1900, .85), h - .40, .62, 0); p(pico(ras(.4, 900)), h - .20, .26, 0); p(esh(4), h - .03, .40, z); p(canilla_s(1.15), h, .92, .05, .28); oei(h, .38, 5); p(uy(3), h + .04, .28, r); p(filo(.3, 1200, 500, .3), h + .05, .20, r); cae(h + .44, 1.0); p(porrazo(1.3), h + .44, .45, r)
    elif c == 'Espera': p(paja(.4), .35, .16, r); p(uy(3), .40, .18, r); p(soga_s(.35), .48, .16, z); p(nariz(.5), .80, .22, z); p(paja(.5, 6), 1.20, .18, r); p(uy(0), 1.35, .20, r); [p(q, t, .16, r) for q, t in pasitos(1.70, 2.05, .17)]; [p(pico(paso_(1, 105)), t, .24, z) for t in (.60, 1.20, 1.80, 2.40, 3.00)]; p(uy(2), 2.50, .24, r); p(ching(False), 2.52, .14); p(mm(112, 88, .3), 2.75, .28, z)
    elif c == 'Contragolpe': b, h = K.T_TRAMPA, g[0]; p(ching(True), .45, .16, 0, .6); p(garg([('m', .5, 78, 76)], 1, .1, .7), .50, .14, z, .5); p(uy(0), .72, .14, r); p(filo(.18, 700, 3000, .8), b - .14, .36, r); p(uy(2), b - .10, .22, r); p(filo(.12, 2600, 900, .3), b, .24, z); p(uy(2), b + .06, .12, r); p(filo(.14, 600, 4400, .8), h - .12, .50, z); p(grito(0), h - .04, .40, z); p(codo_s(), h, 1.0, .05, .36); p(canilla_s(1.2), h, .40, .05); oei(h, .56, 6, .08); p(ayyy(.4, 760), h + .06, .26, r); p(une_(*[(uy(0), .28*i, .7) for i in range(3)]), h + .70, .13, r)
    elif c == 'Rugido_alto':
        h, b = g; p(toma_aire(.62), .26, .50, z); [p(runa(i), .26 + .09*i, .11, z, .5) for i in range(6)]; p(rugido(.95, 96, 1.0), h - .02, .80, z + .1, .40); p(np.tanh(fuu(.55, 260, 2600, .45)*1.6), h, .48, .1); p(ayyy(.18, 900), b - .20, .18, r); p(mix(estalla()*.9, arde())[:int(1.2*SR)], b, .85, r, .35); oei(b, .44, 7); p(ayyy(.55, 820), b + .10, .24, .5); cae(b + .55, .75); p(fuego(.7), b + .10, .16, .4)
    elif c == 'Rugido_bajo':
        h, b = g; p(toma_aire(.62), .30, .50, z); [p(runa(i - 1), .30 + .09*i, .11, z, .5) for i in range(6)]; p(rugido(1.05, 74, 1.1, 3), h - .02, .80, z + .1, .40); p(np.tanh(fuu(.80, 160, 1500, .5)*1.6), h, .52, .1); p(uy(2), h + .22, .30, r); p(filo(.2, 500, 1500, .4), h + .26, .22, r); p(gente(8, .26, -.1), h + .30, .20, 0, .5); p(pico(mix(paso_(0, 150), paja(.12)*.4)), h + .72, .34, r)
        [p(arde(.4), h + (.50 + .62*i)/K.V_RB, .16 + .02*(i % 2), -.2 + .07*i) for i in range(9)]; p(fuego(1.3), h + .40, .26, .1); [p(uy((1, 0, 2)[i % 3]), h + .80 + .24*i, .22, r) for i in range(4)]; [p(q, t, .22, r) for q, t in pasitos(h + .78, 2.55, .13)]
    elif c == 'Gancho_de_luna': h = g[0]; p(soga_s(.35, 5), .25, .16, z); p(toma_aire(.4), .30, .24, z); p(filo(.18, 260, 3800, .8), h - .16, .58, z); p(grito(2), h - .05, .52, z); p(np.tanh(mix(codo_s(), canilla_s(.95))*1.2), h, 1.0, .05, .40); oei(h, .60, 9, .10); p(metalico(tai(4), 1.6, (1, 1.5, 2.01, 3.02, 4.6), 5), h + .02, .22, .1, .6); p(une_(*[(tin(tai(7 + 2*i), .7), .05*i, .7) for i in range(6)]), h + .03, .14, .2, .5); p(ayyy(.95, 960), h + .07, .34, r, .5); p(pisa_s(.8), 1.66, .32, z); p(porrazo(1.3), h + .98, .5, r); cae(h + .98, .95)
    elif c == 'Ocho_armas':
        a, b = g; p(soga_s(.3, 6), .22, .14, z); p(filo(.2, 1200, 300, .6), a - .18, .28, z)
        for h, k in ((a, 0), (b, 1)): p(pisa_s(1.1), h, 1.0, 0, .40); p(gong(-3 + 2*k, 2.6), h, .46, 0, .6); [p(punta((j*3 + 2*k) % 8), h + .012*j, .22, -.35 + .1*j, .35) for j in range(8)]; p(esh(k + 2), h - .04, .40, z)
        p(uy(2), a + .10, .24, r); p(uy(0), a + .50, .16, r); oei(b, .50, 10); p(ayyy(.7, 920), b + .05, .32, r, .4); cae(b + .70, .85)
    elif c == 'Lluvia_de_faroles':
        p(garg([('o', .5, 88, 120), ('m', .4, 118, 104)], 1, .4, .72, .3), .25, .30, z, .5); p(gente(11, .7, -.2), .45, .20, 0, .6); [p(ching(True), .50 + .10*i, .05, -.3 + .1*i, .5) for i in range(5)]
        for i, h in enumerate(g): x = .1 + .22*(-1)**i; p(silba(.72, 1250 + 70*(i*5 % 7)), h - .74, .13, x); p(arde(.5), h, .46 if i < 8 else .90, x, .25); p(golpe_seco(210, 60, .14, .8, 2600), h, .44, x); p(runa((i*2) % 9), h + .01, .10, x, .5)
        [p(q, t, .16, r) for q, t in pasitos(1.0, 3.10, .14)]; [p(uy((0, 2)[i % 2]), 1.45 + .46*i, .18, r) for i in range(4)]; oei(g[8], .44, 12); p(ayyy(.45, 860), g[8] + .05, .28, r); cae(g[8] + .42, .70); p(fuego(.6), g[8], .15, r)
    elif c == 'Cinco_maestros':
        p(gong(0, 3.2), .42, .34, z, .6); p(garg([('o', .5, 80, 84), ('m', .5, 84, 78)], 1, .2, .7, .3), .40, .26, z, .6)
        for i, h in enumerate(g): q = (0, 2, 4, 5, 7)[i]; x = (-.3, .4, .1, -.1, .35)[i]; p(filo(.34, 420, 2300, .6), .74 + .05*i - .30, .15, x); p(runa(q), .76 + .06*i, .14, x, .6); p(filo(.15, 500, 3800, .78), h - .13, .38, x); p(garg([('e', .06, 150 + 12*i, 170 + 12*i), ('a', .13, 175 + 12*i, 130)], 1, .8, .86), h - .05, .30, x, .6); p((puno_s(1.0), codo_s(), rodilla_s(1), canilla_s(1.0), teep_s())[i], h, .74 + .06*i, x*.4, .35); p(gong(q, 1.8), h, .24, x, .5); oei(h, .18 + .08*i, 13 + i, .04*i); p(uy(i), h + .05, .14, r)
        p(ayyy(.6, 900), g[4] + .06, .28, r, .4); cae(g[4] + .55, .80); p(une_(*[(tin(tai(7 + k), .7), .06*i, .7) for i, k in enumerate((7, 5, 4, 2, 0))]), g[4] + .16, .12, z, .6)
    elif c == 'Wai_khru':
        b, h = g; p(tela(.25), .20, .16, z); p(gong(0, 3.4), .52, .32, z, .6); p(garg([('o', .7, 72, 74), ('m', 1.2, 74, 72)], 1, .15, .7, .3), .60, .30, z, .6); [p(runa((0, 2, 4, 5, 7, 9, 11, 12)[i]), .90 + .14*i, .12, z, .6) for i in range(8)]; p(filo(.14, 700, 3000, .8), b - .13, .34, r); p(uy(2), b - .10, .20, r); p(gong(7, 1.6), b, .55, 0, .5); p(mix(cachetada(), madera(640, .1)), b, .34, .1); p(ayyy(.4, 700), b + .06, .24, r); [p(tela(.06), b + .5 + .08*i, .10, r) for i in range(5)]
        p(toma_aire(.35), h - .38, .30, z); p(rugido(.62, 104, .8, 6), h - .02, .80, z, .45); p(pisa_s(1.0), h, .70, 0, .4); p(gong(-3, 2.6), h, .40, 0, .6); oei(h, .42, 18); p(uy(1), h + .08, .28, r); p(pico(ras(.5, 900)), h + .05, .26, r)
    elif c == 'Ultimo_rugido':
        for i, t in enumerate(K.T_CUENTA): p(gong((-3, -2, 0, 1, 2, 4, 5, 7)[i], 1.4), t, .44 + .03*i, z*(1 - i/8), .4); p(klong('tung'), t, .55, 0, .3); p(punta(i), t + .01, .16, z, .4); p(gente(20 + i, .20, -.10 + .05*i), t, .16 + .05*i, 0, .45); p((puno_s(1.2), puno_s(1.2), codo_s(), codo_s(), rodilla_s(), rodilla_s(), pisa_s(.8), pisa_s(.8))[i], t, .18, z)
        p(uy(0), 1.30, .18, r); p(uy(2), 1.75, .22, r); [p(q, t, .24, r) for q, t in pasitos(1.92, 2.92, .11)]; p(ayyy(.45, 760), 2.35, .22, r); p(toma_aire(.36), 2.54, .75, z, .3); h = g[8]
        p(np.tanh(mix(rugido(1.55, 84, 1.4, 4), rugido(1.40, 60, 1.4, 9)*.8, en(.02, rugido(1.2, 128, 1.0, 11))*.45)*1.3), h - .01, 1.0, 0, .55); p(estalla(), h, .80, 0, .5); p(np.tanh(fuu(1.0, 180, 2400, .4)*1.7), h, .55, .1); b = h + 2.0/K.V_UR; p(estalla(), b, .60, r, .4); p(ayyy(1.0, 1040), b + .03, .42, .5, .5); p(porrazo(1.5), b + .85, .40, .6); cae(b + .85, .55); [p(jadeo(i), 4.05 + .62*i, .40, z) for i in range(3)]; p(ching(True), 4.10, .07, .3, .7)
    elif c == 'Golpe_fuerte': p(puno_s(.85), .0, 1.0, 0, .35); p(codo_s(), .0, .4, 0); p(uy(2), .0, .20, r); p(garg([('u', .12, 150, 112), ('j', .14, 100, 90)] if 'j' in CM.FON else [('u', .22, 150, 96)], 1, .9), .03, .52, z); p(pico(ras(.4, 800)), .16, .28, z); p(gente(28, .5, .1), .10, .26, 0, .6); p(uy(0), .72, .16, r); p(tela(.18), .92, .26, z); p(grr(.55, 70), 1.05, .34, z)
    elif c == 'Por_fin':
        p(puno_s(.82), 0.0, .95, .05, .35); p(garg([('u', .16, 140, 96)], 1, .9), .02, .42, z); p(tela(.14), .46, .18, z); p(latido(), .52, .50); p(latido(), .92, .60); p(jeje(), .98, .66, 0, .35); [p(runa(i), .72 + .055*i, .13, -.3 + .06*i, .5) for i in range(12)]; p(une_(*[(gong(q, 1.2), .05*i, .6) for i, q in enumerate((0, 4, 7))]), 1.30, .40, 0, .5); p(toma_aire(.24), 1.34, .40, z); p(uy(0), 1.22, .2, r)
        for i in range(8): h = g[i]; p(filo(.12, 600, 4200, .75), h - .11, .32, z); p(esh(i) if i % 3 else grito(i), h - .03, .36, z); p((puno_s(.95), puno_s(1.05), codo_s(), codo_s(), rodilla_s(0), rodilla_s(1), canilla_s(1.0), canilla_s(.95))[i], h, .72 + .035*i, .05*(-1)**i, .25); oei(h, .22 + .045*i, 29 + i, .03*i); p(uy(i), h + .04, .13, r)
        h = g[8]; p(toma_aire(.36), h - .46, .46, z); p(filo(.20, 240, 4000, .8), h - .18, .66, z); p(rugido(.70, 118, 1.1, 8), h - .06, .72, z, .45); p(np.tanh(mix(codo_s(), canilla_s(.9), teep_s())*1.4), h, 1.0, .05, .45); p(estalla(), h, .60, 0, .5); oei(h, .70, 40, .22); p(metalico(tai(7), 2.0, (1, 1.5, 2.01, 3.02, 4.6), 4), h + .02, .26, .1, .6); p(ayyy(1.1, 1080), h + .06, .38, r, .5); p(pisa_s(.9), h + .74, .34, z); p(porrazo(1.4), h + 1.02, .5, r); cae(h + 1.02, .95); [p(jadeo(i), 5.42 + .62*i, .44, z) for i in range(3)]; p(ching(True), 5.40, .07, .2, .7)
    elif c == 'Victoria': p(papel(.3), .62, .32, z); p(fuu(.34, 1900, 800, .5), 1.52, .26, z); p(mecha(.3), 1.66, .20, 0); p(flama(), 1.84, .36, 0, .4); p(tin(tai(7), 1.2), 1.86, .18, 0, .7); p(nariz(.5), 2.25, .14, z); p(filo(.7, 300, 900, .5), 2.90, .22, 0, .5); [p(runa(k), 3.00 + .22*i, .13, .1*i - .2, .7) for i, k in enumerate((0, 2, 4, 7))]; p(uy(3), .50, .16, r); p(paja(.3), 1.2, .10, r); p(gente(41, .8, .05), 3.10, .24, 0, .7)
    elif c == 'Muerte':
        p(np.tanh(mix(puno_s(.8), canilla_s(1.1)*.7)*1.3), 0.0, 1.0, .05, .5); p(uy(2), 0.0, .16, r); p(garg([('u', .14, 150, 118), ('o', .28, 112, 74)], 1, .9), .04, .54, z, .4); p(pico(ras(.35, 700)), .30, .22, z); p(gente(42, .7, -.12), .12, .30, 0, .7); [p(runa((7, 5, 4, 2, 0)[i]), .55 + .22*i, .11, z, .7) for i in range(5)]; p(pisa_s(.8), 1.42, .46, z, .4); p(pisa_s(.6), 2.28, .28, z, .4); p(nariz(.6), 1.60, .26, z); [p(latido(), t, .42 - .06*i) for i, t in enumerate((1.10, 1.95, 2.90))]; p(uy(0), 1.35, .16, r); p(gong(0, 4.0), 2.86, .36, 0, .7); p(nariz(.5), 2.98, .20, z)
        p(ching(True), 3.38, .18, 0, .7); p(mm(84, 74, .6), 3.70, .26, z, .5); p(tela(.2), 3.60, .12, r); p(papel(.35), 4.88, .34, 0); p(pico(mix(golpe_seco(170, 90, .10, .5, 1300), papel(.1)*.4)), 5.90, .60, 0, .4); p(flama(), 6.02, .34, 0, .4); p(tin(tai(7), 1.6), 6.04, .18, 0, .7); p(filo(.8, 300, 900, .5), 7.38, .22, 0, .5); [p(runa(k), 7.45 + .24*i, .12, .1*i - .25, .7) for i, k in enumerate((0, 2, 4, 7, 9, 11))]; [p(q, t, .16, -.3) for q, t in pasitos(6.75, 7.55, .16)]; p(uy(0)*.8, 7.78, .20, -.3, .4); p(nariz(.9), 8.9, .18, z, .4); p(mm(82, 90, .7), 9.92, .30, z, .5); p(tela(.2), 10.75, .12, -.3); p(tela(.25), 9.35, .14, z); p(gong(-3, 5.0), 10.30, .40, 0, .7); p(gong(0, 5.0), 11.25, .34, 0, .7)
# ------------------------------------------------------------------------------ la pista entera
def _reloj(r):
    """De segundo del clip a segundo de la escena (los golpes se detienen un instante)."""
    tv = np.arange(0, r.largo() + .5, 1/240); tc = np.maximum.accumulate(np.array([r.reloj(x) for x in tv])); return lambda t: float(np.interp(t, tc, tv)) if t >= tc[0] else float(t - tc[0])
CRAC = dict(Uno_dos=(.46, .46, .40), Canillazo=.55, Teep=.62, Rodillazo_volador=.62, Codo_giratorio=.42, Clinch=(.25, .62, .66, .62, .40), Barrida=.52, Contragolpe=.45, Gancho_de_luna=.55, Ocho_armas=.72, Cinco_maestros=(.62, .40, .58, .46, .56), Por_fin=(.66, .70, .46, .46, .72, .74, .62, .60, .55), Golpe_fuerte=.5, Rugido_alto=.45, Ultimo_rugido=(.30, .32, .34, .36, .38, .40, .44, .48, .4), Lluvia_de_faroles=(.60, .60, .60, .60, .60, .62, .64, .66, .72), Wai_khru=(.55, .50), Rugido_bajo=(.35, .55))
@una
def chasquido(i=0): return pico(mix(golpe_seco(560 - 24*i, 210, .10, .9, 4600), madera(900 + 45*i, .06)*.55, golpe_seco(320, 150, .15, .6, 1900)*.6))
@una
def runa_fuerte(i=0): return pico(mix(klong('ja'), ching(True)*.55, metalico(tai(7 + (0, 1, 2, 4, 5, 7, 8, 9)[i], 420), .5, (1, 1.51, 2.4), 9)*.5))
def pista(partes=False):
    import pantera_video as V
    GU = V.guion(); RO = [V.Rodaje(i) for i in range(len(GU))]; d = [r.cuadros()/V.FPS for r in RO]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); F = [_reloj(r) for r in RO]; pegan, calla = [], []
    for i, e in enumerate(GU):
        c = e['clip']; dv = -1 if e['W'][2] < 0 else 1
        def p(x, t, v=.5, lado=0.0, eco=.22, i=i, dv=dv):
            a = F[i](t)
            if -.06 < a < d[i] - .03 and v > 0: a = max(0.0, a); x = np.asarray(x, float)[:int((d[i] - a + (1.6 if i == len(GU) - 1 else .55))*SR)]; S.poner(corta(x, .06), float(t0[i]) + a, v, lado*dv, eco)
        efectos(p, c)
        H = G.get(c, ()) if e.get('ataque') else (0.0,) if c in ('Golpe_fuerte', 'Muerte') else ()
        for j, h in enumerate(H):          # lo único del golpe que se oye en el parlante de un teléfono; la música se agacha un instante
            q = CRAC.get(c, .3); q = q[j] if isinstance(q, tuple) else q; nota = c == 'Ultimo_rugido' and j < 8; pegan.append((float(t0[i]) + F[i](h), .30 if nota else .66)); p(runa_fuerte(j) if nota else chasquido(j % 7), h, q, .10, .10)
    J = {e['clip']: i for i, e in enumerate(GU)}; s = lambda c, x=None: float(t0[J[c]]) + (0.0 if x is None else F[J[c]](x)); z = lambda c: float(t0[J[c] + 1]); mu = lambda a, b, tipo, v, **k: musica(M, a, b, tipo, v, **k)
    mu(.35, s('Te_vio', 1.95), 'calma', 1.0, b0=72, b1=80); mu(s('Te_vio', 2.76), z('Te_invita'), 'tambores', .62, b0=108, b1=116); mu(s('Uno_dos'), s('Barrida', G['Barrida'][0]), 'pelea', .72, b0=124, b1=136); mu(s('Espera', .4), z('Espera') - .1, 'tambores', .42, b0=104)
    mu(s('Contragolpe'), s('Contragolpe', .45), 'pelea', .60, b0=136, desde=2); mu(s('Contragolpe', G['Contragolpe'][0]), z('Contragolpe'), 'pelea', .72, b0=138, desde=3); mu(s('Rugido_alto'), z('Cinco_maestros'), 'magia', .74, b0=138, b1=152); mu(s('Wai_khru', .45), s('Wai_khru', G['Wai_khru'][1] - .06), 'calma', .85, b0=84, desde=1); mu(s('Wai_khru', G['Wai_khru'][1]), z('Wai_khru'), 'magia', .74, b0=150)
    calla.append((s('Ultimo_rugido', G['Ultimo_rugido'][8] - .20), s('Ultimo_rugido', G['Ultimo_rugido'][8] - .02), .05, .55)); a = s('Golpe_fuerte'); calla.append((a + .05, z('Golpe_fuerte'), .35, 1.0)); mu(s('Por_fin', 1.50), s('Por_fin', G['Por_fin'][8] + .02), 'pelea', .84, b0=162, b1=170, desde=3); mu(s('Por_fin', G['Por_fin'][8] + 1.1), z('Por_fin'), 'tambores', .34, b0=92)
    mu(s('Victoria', 1.55), z('Victoria'), 'tema', 1.0, b0=104, desde=0); mu(s('Muerte', 6.50), total - .1, 'tema', 1.10, b0=92, b1=80, desde=2); calla.append((s('Muerte', .1), s('Muerte', 2.8), .45, 1.0))
    ir = respuesta_sala(1.7, .45, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = out; am = noche(total + .4)[:, :sfx.shape[1]]; n = sfx.shape[1]; t = np.arange(n)/SR; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.1); g1, g2 = np.ones(n), np.ones(n)
    for a, b, q1, q2 in calla: k = np.clip((t - a)/.08, 0, 1)*np.clip((b - t)/.012, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2)
    for h, q in pegan: du *= 1 - q*(t >= h)*np.exp(-np.clip(t - h, 0, None)/.13)
    x = sfx*.95*g2 + (mus*du*1.0 + am*1.1*(.4 + .6*du))*g1; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.8).clip(0, 1)*np.minimum(1, t/.15)
    if partes: return sfx[:, :n]*.95*g2[:n], (mus*du*g1)[:, :n], (am*1.1*(.4 + .6*du)*g1)[:, :n], x
    x = paso_alto(x, 32); k = int(.01*SR); m = n//k; L = np.sqrt((x[:, :m*k].reshape(2, m, k)**2).mean((0, 2))); L = np.convolve(np.pad(L**2, 60, mode='edge'), np.hanning(121)/np.hanning(121).sum(), 'valid')[:m]; q = np.clip((-15.5 - 10*np.log10(L + 1e-6))*.36, -4.5, 3.0); q = np.convolve(np.pad(q, 50, mode='edge'), np.hanning(101)/np.hanning(101).sum(), 'valid')[:m]          # la mano en la perilla: acerca lo muy fuerte y lo muy bajito, tan despacio que no se nota
    return dominar(x*10**(np.interp(np.arange(n), np.arange(m)*k + k/2, q)/20), -15.5, .84)
def sonoridad(w):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', w, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = s[s.rindex('Integrated'):]; f = lambda k: float(q[q.index(k) + len(k):].split()[0]); return f('I:'), f('Peak:')
def junta(salida, tasa=7.0, w=None):
    """Une las escenas (sin puntitos) con su sonido a -14 LUFS. tasa: millones de bits por segundo; dos vueltas, para darle más a lo que se mueve. Si solo cambió el sonido, el video no se vuelve a comprimir."""
    import pantera_video as V
    n = len(V.guion()); C_ = V.limpias(); assert len(C_) == n, f'faltan escenas: hay {len(C_)} de {n}'; l, mudo, so = f'{V.OUT}/lista.txt', f'{V.OUT}/mudo.mp4', f'{V.OUT}/sonido.m4a'; open(l, 'w').writelines(f"file '{c}'\n" for c in C_); w = w or f'{V.OUT}/pista.wav'; x = pista(); guardar(x, w)
    ga = 10**((-14 - sonoridad(w)[0])/20); af = lambda g: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', f'volume={g:.3f},aresample=192000,alimiter=limit=.67:level=0:attack=5:release=80,aresample=48000,lowpass=f=16500', '-c:a', 'aac', '-b:a', '256k', so], check=True); af(ga); af(ga*10**((-14 - sonoridad(so)[0])/20))
    if not os.path.exists(mudo) or os.path.getmtime(mudo) < max(os.path.getmtime(c) for c in C_):
        vi = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-map', '0:v', '-an', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{tasa}M', '-maxrate', f'{2.2*tasa}M', '-bufsize', f'{3*tasa}M', '-pix_fmt', 'yuv420p', '-passlogfile', f'{V.OUT}/vueltas']; subprocess.run([*vi, '-pass', '1', '-f', 'null', '-'], check=True); subprocess.run([*vi, '-pass', '2', mudo], check=True)
    tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', so, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB', 'sonoridad', sonoridad(salida))
def mide(wav):
    """Cuánto sobresale cada golpe del promedio de su escena, entero y en el parlante de un teléfono (sobre 250 Hz). Menos de 3 dB no se nota."""
    from scipy.io import wavfile
    import pantera_video as V
    sr, x = wavfile.read(wav); x = x.T.astype(float); x /= 32768.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x); GU = V.guion(); RO = [V.Rodaje(i) for i in range(len(GU))]; t0 = np.concatenate([[0], np.cumsum([r.cuadros()/V.FPS for r in RO])]); db = lambda q, a, b: 20*math.log10(math.sqrt((q[:, max(0, int(a*sr)):int(b*sr)]**2).mean()) + 1e-9)
    for i, e in enumerate(GU):
        f = _reloj(RO[i]); H = G.get(e['clip'], ()) if e.get('ataque') else (); mx = lambda q, h: max(db(q, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(q, t0[i], t0[i + 1]); print(f"{t0[i]:6.2f} s  {e['clip']:20s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f}s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h in H) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(sys.argv[2])
    elif sys.argv[1] == 'pista': guardar(pista(), os.path.abspath(sys.argv[2])); print(sonoridad(sys.argv[2]))
    else: Z = Mezcla(14, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.2: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco), sys.argv[1]); guardar(Z.seco*.8, os.path.abspath(sys.argv[2]))
