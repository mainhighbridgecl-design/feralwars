"""Los sonidos de Ocho en el juego: juego/audio/efectos/tigre_muay_thai_<ataque o gesto>.ogg        python3 ocho_sonido.py [nombre ...]   (después de ocho_tecnicas.py)

Sellos: la voz ronca de tigre viejo, el «ching» de los platillitos del ring y la tinta, que suena a pincelazo mojado. El ruido del golpe no va acá: lo pone
el juego solo si alcanzó (…_pega y …_golpazo)."""
import json, math, os, sys
RAIZ = os.environ.get('JUEGO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path[:0] = [f'{RAIZ}/herramientas', f'{RAIZ}/herramientas/audio']
import numpy as np
from lobo_feroz_sonidos import *          # noqa: la voz (dice, rugido, grune, ja, uf), telas, silbidos y golpes
from sinte import guardar
from ataques_monstruos import Reloj
import ocho_tecnicas as OT
SAL = f'{RAIZ}/juego/audio/efectos'; QUIEN = 'tigre_muay_thai'; F0 = 92
def en(L, dura): 
    y = np.zeros(int((dura + .05)*SR))
    for t, x, g in L: i = int(max(0, t)*SR); x = np.asarray(x, float)*g; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    return y
rnd = lambda s: np.random.default_rng(s)
def palmada(v=1.0, sem=3): n = N_(.12); t = np.arange(n)/SR; return paso_banda(ruido(n, sem), 650, 5200)*np.exp(-t*42)*np.minimum(1, t/.0015)*v          # la carne: lo que se oye en un teléfono
def ching(v=1.0, chap=False, sem=1): f = 3050 if not chap else 2700; return ef.mix(tin(f, 5 if not chap else 26, .8 if not chap else .12, sem, .40), tin(f*1.503, 7 if not chap else 34, .55 if not chap else .10, sem + 2, .28))*.55*v          # los platillitos del ring
def tambor(f=150, v=1.0): return ef.mix(ef.golpe_seco(f, f*.62, .16, .9, 2600)*.85, ef.golpe_seco(f*3.4, f*2.6, .03, .6, 5200)*.30)*v
def pincel(seg=.35, v=1.0, sem=1, f=(500, 3600)):
    """Pincelazo mojado: aire que barre, las cerdas que raspan y una gota al final."""
    n = N_(seg); t = np.arange(n)/SR; u = t/seg; r = rnd(sem); g = np.repeat(r.uniform(.25, 1, n//180 + 1), 180)[:n]; e = np.minimum(1, u*9)*(1 - u)**1.3
    return suma((0, zum(seg, f[0]*.7, f[1]*.8, 1.2, .8, .5, sem)*.9 + paso_banda(ruido(n, sem + 1), *f)*g*e*.55, 1), (seg*.72, glup(.5), .55))*v
def tinta_sube(seg=.8, v=1.0, sem=4): n = N_(seg); u = np.linspace(0, 1, n); x = paso_banda(ruido(n, sem), 300, 2600)*(.15 + .85*u**2)*(.6 + .4*np.sin(TAU*np.cumsum(7 + 16*u)/SR)); y = np.sin(TAU*np.cumsum(150 + 330*u**2)/SR)*u**1.5*.30; return (x*.45 + y)*np.minimum(1, (1 - u)*14)*v          # la tinta que se junta
def oe(v=1.0, f=F0*1.7, seg=.30, sem=5): return dice(seg, [(0, f*.9), (.3, f*1.35), (1, f*.95)], [(0, 'o'), (.45, 'e'), (1, 'i')], v=v, sem=sem, ronco=.8, sopla=.4)
def pa(v=1.0, sem=1): return paso_n(.7*v, sem) + 0
def flauta_t(ns, paso=.16, v=1.0):
    """El oboe del ring: nasal, con adorno en cada nota."""
    L = []
    for i, (m, d) in enumerate(ns): seg = paso*d; n = N_(seg + .05); t = np.arange(n)/SR; f = frec(m)*(1 + .055*np.exp(-t*34))*(1 + .012*np.sin(TAU*6.2*t)); ph = TAU*np.cumsum(f)/SR; x = sum(np.sin(k*ph)*a for k, a in ((1, .5), (2, .8), (3, .9), (4, .55), (5, .42), (6, .22), (8, .12))); L.append((paso*sum(q for _, q in ns[:i]), x*np.minimum(1, t/.012)*np.minimum(1, np.maximum(0, (seg - t)/.05)), .16))
    return suma(*L)*v
risa_o = lambda n=5, v=1.0, f=F0*1.25, p=.165: suma(*[(i*p, ja(1.0 - .06*i, f*(1.10 - .035*i), .17, 4 + i), 1) for i in range(n)])*v
# ------------------------------------------------------------------ qué suena en cada ataque: (segundo del clip, sonido, volumen)
def ataques():
    return dict(
        punos=[(.10, grune(.40, .5, 60, 3), .7), (.55, corte(.16, .8, 300, 2400, 1), .8), (.58, uf(.8, F0*1.3, 6, .14), .8), (.89, corte(.17, .9, 260, 2200, 2), .8), (.92, uf(.85, F0*1.4, 7, .14), .8), (1.27, corte(.22, 1.0, 200, 2000, 3), .9), (1.30, oe(.95, seg=.24), .85)],
        rodilla=[(.05, ching(.7), .6), (.12, grune(.75, .8, 56, 4), .9), (.25, tinta_sube(.62, .7), .7), (.84, pisoton(.6, 3), .6), (.86, corte(.42, 1.1, 180, 1900, 5), 1), (.90, oe(1.1, F0*1.9, .36, 8), 1), (.92, pincel(.34, .9, 6), .8), (1.58, pisoton(.9, 5), .8)],
        gancho=[(.05, ching(.7), .6), (.18, grune(.80, .8, 52, 6), .9), (.35, tinta_sube(.72, .8, 5), .8), (1.05, rugido(.72, .9, F0*1.05, 9), .95), (1.06, corte(.55, 1.2, 150, 2600, 7), .9), (1.10, pincel(.30, 1.0, 8), .8), (1.24, pincel(.30, .9, 9, (700, 4200)), .7), (1.40, pincel(.28, .7, 10, (900, 5000)), .6), (1.82, pisoton(1.0, 6), .9)],
        alta=[(.05, ching(.7), .6), (.20, grune(.66, .7, 58, 8), .8), (.28, tinta_sube(.70, 1.1, 6), 1), (.98, oe(1.2, F0*1.75, .42, 10), 1), (1.0, pincel(.42, 1.2, 11, (420, 3000)), 1), (1.02, corte(.40, 1.0, 340, 3000, 9), .8), (1.26, bum(.5, .45, 3), .45)],
        rasante=[(.05, ching(.7), .6), (.22, dice(.62, [(0, F0), (.6, F0*1.5), (1, F0*1.6)], [(0, 'o'), (1, 'a')], v=.8, sem=12, ronco=1.1), .8), (.35, tinta_sube(.62, .8, 7), .8), (1.0, uf(1.1, F0*1.5, 13, .24), 1), (1.10, pisoton(.8, 8), .8), *[(1.10 + .07*i, pincel(.26, 1.0 - .08*i, 14 + i, (380 + 90*i, 2800 + 300*i)), .85) for i in range(4)]],
        zarpazo=[(.05, ching(.8), .6), (.40, rugido(.82, 1.0, F0, 15), .9), (1.14, corte(.34, 1.3, 160, 2000, 11), 1), (1.18, pincel(.38, 1.2, 18, (380, 3000)), 1), (1.24, pincel(.40, 1.1, 19, (520, 3600)), .9), (1.20, uf(1.2, F0*1.25, 16, .30), 1), (1.27, bum(.55, .5, 4), .55)],
        canillas=[(.05, ching(.7), .6), (.20, grune(.60, .7, 58, 17), .8), (.90, corte(.18, .9, 260, 2200, 12), .9), (.92, uf(.9, F0*1.25, 18, .15), .8), (1.26, corte(.19, 1.0, 230, 2300, 13), .9), (1.28, uf(1.0, F0*1.4, 19, .15), .85), (1.70, corte(.28, 1.3, 170, 2400, 14), 1), (1.73, oe(1.2, F0*1.9, .34, 20), 1), (1.75, pincel(.30, .9, 21), .7)],
        acuerda=[(.35, mm(.40, (F0, F0*1.2, F0*1.1), .8), .7), (.95, risa_o(6, 1.0), .95), (1.0, tinta_sube(1.35, .9, 8), .8), *[(1.0 + .16*i, ching(.55, i % 2 == 1, i), .5) for i in range(8)], (2.42, rugido(.80, 1.2, F0*1.05, 21), 1), (2.48, bum(.7, .7, 5), .7), (2.50, prende(.5), .6)],
        ocho=[(.05, ching(.9), .7), (.30, grune(.70, .9, 48, 22), .9), *[(.80 + .17*i, tambor(120 + 12*(i % 3), .55 + .06*i), .8) for i in range(8)], (.95, rugido(1.15, 1.1, F0*.95, 23), .95), (.85, tinta_sube(1.45, 1.2, 9), 1), (2.18, uf(1.1, F0*1.4, 24, .22), .9), (2.22, corte(.36, 1.2, 180, 1500, 15), .9), (2.52, rugido(.50, 1.1, F0*1.15, 25), .9), (2.57, bum(.95, 1.0, 6), 1), (2.57, pisoton(1.4, 9), 1), *[(2.58 + .03*i, pincel(.40, .8, 26 + i, (300 + 60*i, 2600 + 200*i)), .6) for i in range(5)], *[(3.18 + .56*i, suspira(.9, .46, F0*1.1, 30 + i), .75) for i in range(3)]])
def otros():
    MEL = [(69, 1.5), (72, .5), (74, 1), (76, 1), (74, .5), (72, .5), (69, 2), (67, 1), (69, 1), (72, 1), (69, 3)]
    return dict(
        pega=(.5, -11, [(0, ef.mix(ef.golpe_seco(190, 74, .10, .9, 3400), ef.golpe_seco(900, 420, .03, .7, 6000)*.5), .7), (0, palmada(1.1), 1)]), golpazo=(.8, -7, [(0, ef.mix(ef.golpe_seco(150, 44, .22, 1.0, 3000), ef.golpe_seco(760, 300, .04, .8, 6000)*.6), .75), (0, palmada(1.5, 5), 1), (.01, pincel(.22, .6, 40), .6), (.0, bum(.4, .35, 7), .5)]),
        herido1=(.5, -9, [(0, dice(.30, [(0, F0*1.9), (1, F0*1.05)], [(0, 'a'), (1, 'u')], v=1.0, sem=41, ronco=1.0), 1)]), herido2=(.5, -9, [(0, dice(.24, [(0, F0*1.6), (1, F0*1.1)], [(0, 'e'), (1, 'o')], v=1.0, sem=42, ronco=1.1), 1)]), alerta=(1.0, -8, [(0, grune(.8, 1.1, 54, 43), 1)]),
        te_vio=(2.1, -8, [(.0, uf(.5, F0*1.5, 44, .18), .6), (.14, ching(.9), .7), (.42, grune(.34, .8, 56, 45), .8), (.76, rugido(.90, 1.2, F0*1.05, 46), 1), (1.72, tambor(140, .8), .8), (1.74, ef.golpe_seco(240, 110, .08, .8, 3000), .5)]),
        victoria=(3.3, -8, [(.30, grune(.26, .7, 56, 47), .7), (.54, rugido(.95, 1.2, F0*1.1, 48), 1), (1.74, tambor(130, .9), .9), (2.02, tambor(130, .9), .9), (2.30, risa_o(3, .7, F0*1.4, .17), .8), (2.36, ching(.8), .6)]),
        muere=(5.4, -7, [(.05, dice(.60, [(0, F0*2.0), (.4, F0*1.5), (1, F0*.8)], [(0, 'a'), (.6, 'o'), (1, 'u')], v=1.1, sem=49, ronco=1.1), 1), (1.16, pisoton(.8, 10), .8), (1.35, suspira(.8, .5, F0*1.1, 50), .8), (2.10, pincel(.24, .6, 51), .7), (2.26, ching(1.0), .9), (2.30, mm(.55, (F0*1.1, F0*1.35, F0*1.2), .9), .8), *[(2.95 + .30*i, ching(.45, i % 2 == 1, 3), .4) for i in range(3)], (3.72, dice(.42, [(0, F0*1.2), (.5, F0*1.6), (1, F0*1.1)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.7, sem=52), .7), (4.08, pisoton(1.3, 11), 1), (4.35, suspira(1.0, .8, F0, 53), .8)]),
        gesto_sombra=(2.9, -13, [(.46, corte(.14, .7, 300, 2400, 16), .8), (.48, uf(.6, F0*1.3, 54, .12), .7), (.74, corte(.15, .8, 260, 2300, 17), .8), (.76, uf(.65, F0*1.35, 55, .12), .7), (1.24, corte(.20, .9, 200, 2000, 18), .8), (1.27, oe(.8, seg=.22), .8), (.95, pa(.6, 2), .5), (1.78, pa(.7, 3), .5)]),
        gesto_cosquillas=(3.1, -12, [(.50, dice(.16, [(0, F0*1.8), (1, F0*2.4)], [(0, 'u'), (1, 'i')], v=.9, sem=56), .8), (.66, risa_o(6, 1.0, F0*1.75, .17), 1), (2.06, dice(.16, [(0, F0*1.5), (1, F0*1.3)], [(0, 'm'), (1, 'm')], v=1.0, sem=57), .7), (2.62, ejem(.8), .8)]),
        gesto_saludo=(3.8, -14, [(.30, flauta_t(MEL, .22), 1), *[(.30 + .44*i, tambor(125 if i % 2 else 165, .5), .6) for i in range(7)], *[(.30 + .44*i, ching(.4, i % 2 == 1, 4), .45) for i in range(8)]]),
        gesto_falta_una=(3.3, -13, [*[(.62 + .39*i, mm(.20, (F0*(1.1 + .08*i), F0*(1.2 + .08*i), F0*(1.1 + .08*i)), .8, 60 + i), .7) for i in range(3)], (1.92, dice(.42, [(0, F0*1.1), (.5, F0*1.7), (1, F0*1.9)], [(0, 'e'), (.6, 'e'), (1, 'e')], v=.8, sem=63, ronco=.6), .8), (2.70, grune(.42, .9, 56, 64), .8)]))
def aprieta(x, meta):
    """Sube lo bajo sin pasar de 0,86: los rugidos quedaban tapados por los golpes. meta: el nivel al que se lleva lo que suena (rms, sin contar los silencios)."""
    x = x/max(np.abs(x).max(), 1e-6); k = 1.0
    for _ in range(14):
        y = np.tanh(x*k); y = y/max(np.abs(y).max(), 1e-6)*.86; h = y[np.abs(y) > .02]; r = float(np.sqrt((h**2).mean())) if len(h) else 0
        if r >= meta or k > 9: break
        k *= 1.22
    return y
if __name__ == '__main__':
    J = json.load(open(f'{RAIZ}/juego/datos/ataques_tigre_muay_thai.json', encoding='utf-8'))[QUIEN]; S = {}
    for n, L in ataques().items(): a = J['ataques'][n]; rel = Reloj([tuple(r) for r in a['ritmos']]); S[n] = (en([(rel.real(t), x, g) for t, x, g in L], rel.real(a['corta']) + .55), -8)
    for n, (d, db, L) in otros().items(): S[n] = (en(L, d), db)
    ind = f'{SAL}/indice.json'; d = json.load(open(ind, encoding='utf-8')); q = sys.argv[1:]
    for n, (x, db) in S.items():
        if q and n not in q: continue
        k = int(.30*SR); x[-k:] *= np.linspace(1, 0, k)**1.4; x = aprieta(x, .17 if n not in ('pega', 'golpazo') else .085); rms = float(np.sqrt((x**2).mean())); al = paso_alto(x, 250); guardar(x, f'{SAL}/{QUIEN}_{n}.ogg'); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{n:18s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {rms:.3f}  sobre 250 Hz {float((al**2).sum()/(x**2).sum())*100:3.0f}%  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
