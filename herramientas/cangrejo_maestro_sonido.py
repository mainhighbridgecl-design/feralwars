"""Sonidos del Cangrejo gigante, el maestro (juego/audio/efectos/maestro_*.ogg), y los que hace su alumno al verlo (cangrejo_master, _saluda, _si).

    python3 herramientas/cangrejo_maestro_sonido.py             los escribe todos
    python3 herramientas/cangrejo_maestro_sonido.py mira muere   solo esos

Los golpes y los especiales que comparten son los de su alumno, más graves (los baja el juego). Acá va lo suyo y las voces: habla() arma sílabas
con una garganta sintética, así que el alumno de verdad dice «¡máster!» y el viejo contesta «mmm». Los segundos son los de
cangrejo_maestro_clips.py con el ritmo que les da juego3d/combate/cangrejo_maestro.gd.
"""
import json, os, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from cangrejo_boxeador_sonido import *
from cangrejo_boxeador_sonido import junto, tiro, pasos, CARPETA

# ------------------------------------------------------------------------------ la garganta
#            F1   F2    F3    voz  aire  (centro y ancho del aire)
FON = dict(a=(780, 1300, 2600, 1.0, .02, 3000, 3000), e=(480, 1850, 2550, .95, .02, 3000, 3000), i=(300, 2250, 3000, .85, .02, 3000, 3000), o=(480, 880, 2500, .95, .02, 3000, 3000), u=(330, 760, 2300, .85, .02, 3000, 3000),
           m=(240, 1050, 2200, .55, .0, 3000, 3000), n=(250, 1450, 2400, .55, .0, 3000, 3000), b=(220, 900, 2200, .30, .0, 3000, 3000), r=(420, 1350, 1750, .50, .05, 3000, 3000), s=(300, 1700, 2600, .0, 1.0, 6200, 4200), t=(300, 1750, 2650, .0, .0, 4200, 4000), C=(300, 1950, 2700, .0, .9, 3400, 2600))
def habla(silabas, garganta=1.0, ronco=.25, viejo=0.0):
    """silabas: [(fonema, segundos, tono al empezar, tono al terminar)]. garganta: < 1 más grande y oscura. viejo: cuánto le tiembla. «_» es una pausa."""
    N = [max(1, int(q[1]*SR)) for q in silabas]; n = sum(N); t = np.arange(n)/SR; f0 = np.concatenate([np.linspace(q[2], q[3], k) for q, k in zip(silabas, N)]); f0 = f0*(1 + viejo*.035*np.sin(2*np.pi*5.6*t) + .006*np.sin(2*np.pi*31*t))
    q0 = [FON[q[0]] if q[0] != '_' else (300, 1300, 2500, 0, 0, 3000, 3000) for q in silabas]; suave_ = int(.030*SR); vent = np.hanning(suave_*2 + 1); vent /= vent.sum(); escalon = lambda i, w=vent: np.convolve(np.pad(np.concatenate([np.full(k, float(q[i])) for q, k in zip(q0, N)]), suave_, mode='edge'), w, 'valid')
    corto = np.zeros_like(vent); corto[suave_ - 330:suave_ + 331] = np.hanning(661); corto /= corto.sum(); V_, A_ = escalon(3, corto), escalon(4, corto); F = [escalon(i)*garganta for i in range(3)]; cen, anc = escalon(5), escalon(6)
    ph = 2*np.pi*np.cumsum(f0)/SR; src = sum(np.sin(k*ph)/k**1.05*(k*f0.max() < SR*.45) for k in range(1, 46)); rr = np.random.default_rng(7); no = rr.standard_normal(n); rasp = 1 + ronco*np.interp(np.arange(n), np.arange(0, n + 400, 200), rr.standard_normal(len(np.arange(0, n + 400, 200)))); src = src*rasp + ronco*.8*no*(.5 + .5*np.sin(ph))
    out = np.zeros(n); B = 220
    F.append(np.full(n, 3700.0*garganta))
    for j, (bw, g) in enumerate(((95, 1.0), (120, -1.15), (170, 1.0), (260, -.8))):          # los signos se alternan para que entre un formante y otro no quede un hoyo
        z = np.zeros(2)
        for a in range(0, n, B):
            f = min(F[j][a], SR*.45); r = np.exp(-np.pi*bw/SR); w = 2*np.pi*f/SR; c = [1, -2*r*np.cos(w), r*r]; y, z = signal.lfilter([(1 - r)*np.sqrt(1 - 2*r*np.cos(2*w) + r*r)], c, (src*V_)[a:a + B], zi=z); out[a:a + B] += y*g
    air = np.zeros(n)
    for lo, hi in sorted({(q[5] - q[6]/2, q[5] + q[6]/2) for q in q0 if q[4] > .1}): air += paso_banda(no, max(200, lo), min(hi, SR*.46))*A_*(np.abs(cen - (lo + hi)/2) < 900)
    a = 0; est = np.zeros(n)          # la t: silencio y un estallido cortito
    for q, k in zip(silabas, N):
        if q[0] in 't': i = a + int(k*.70); m_ = min(int(.018*SR), n - i); est[i:i + m_] += no[i:i + m_]*np.exp(-np.arange(m_)/SR/.004)
        if q[0] == 'r': w = np.arange(k)/SR; out[a:a + k] *= 1 - .75*np.maximum(0, np.sin(2*np.pi*27*w))**3
        a += k
    y = pico(out)*1.0 + pico(air + 1e-9)*.20*(np.abs(air).max() > 0) + pico(paso_banda(est, 2200, 8000) + 1e-9)*.24*(np.abs(est).max() > 0); e = np.minimum(1, np.minimum(t/.008, (t[-1] - t)/.035)); return pico(y*np.clip(e, 0, 1))
def master(k=1.0): return habla([('m', .060, 255*k, 300*k), ('a', .175, 345*k, 330*k), ('s', .095, 300, 300), ('t', .050, 280, 280), ('e', .135, 285*k, 235*k), ('r', .075, 225*k, 200*k)], 1.22, .30)
def si_master(): return habla([('s', .080, 300, 300), ('i', .130, 330, 350), ('_', .045, 300, 300), ('m', .050, 270, 290), ('a', .130, 320, 300), ('s', .075, 300, 300), ('t', .045, 280, 280), ('e', .110, 270, 230), ('r', .060, 220, 200)], 1.22, .28)
def mmm(a=118, b=88, seg=.55, c=None): return habla([('m', seg*.45, a, (a + b)/2 if c is None else c), ('m', seg*.55, (a + b)/2 if c is None else c, b)], .80, .22, 1.0)
def dice(tx, k=1.0): return habla([(f, s, a*k, b*k) for f, s, a, b in tx], .82, .26, .8)          # el viejo, en frases cortas
ASI = [('a', .15, 105, 120), ('s', .09, 110, 110), ('i', .26, 128, 88)]
BIEN = [('b', .045, 100, 104), ('i', .06, 106, 112), ('e', .13, 116, 112), ('n', .09, 108, 100), ('_', .03, 100, 100), ('e', .14, 104, 100), ('C', .09, 100, 100), ('o', .26, 96, 74)]
BUENO = [('b', .05, 104, 106), ('u', .055, 108, 112), ('e', .14, 116, 110), ('n', .10, 106, 102), ('o', .26, 98, 76)]
SERIO = [('a', .10, 118, 126), ('o', .11, 128, 134), ('r', .05, 130, 130), ('a', .09, 130, 128), ('e', .08, 126, 124), ('n', .06, 122, 122), ('s', .09, 120, 120), ('e', .17, 146, 138), ('r', .05, 130, 126), ('i', .07, 122, 116), ('o', .30, 110, 78)]
def ronca(k): n = int(.95*SR); t = np.arange(n)/SR; return pico((paso_banda(ruido(n), 220, 1500)*.8 + .5*signal.sawtooth(2*np.pi*(56 + 4*k)*t))*(.55 + .45*signal.sawtooth(2*np.pi*27*t, .4))*np.sin(np.pi*t/.95)**1.3)
def roce(seg, hz, f=2600): n = int(seg*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n), f*.5, f*1.7)*(.25 + .75*np.abs(np.sin(np.pi*hz*t)))*np.minimum(1, np.minimum(t/.05, (seg - t)/.08)))
def bum(f0=130, f1=30, seg=.9): return pico(mix(pum(f0, f1, seg, 900), golpe_seco(90, 40, .30, .9, 700)*.6))
def pesado(k=0): return pico(mix(golpe_seco(86 + 8*k, 38, .16, .9, 520), pum(84, 40, .22)*.7))          # un paso suyo
def inhala(seg=.5): n = int(seg*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n), 500, 3000)*(t/seg)**1.4*np.minimum(1, (seg - t)/.04))
def exhala(seg=.6): n = int(seg*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n), 350, 2000)*np.minimum(1, t/.05)*np.exp(-t/(seg*.38)))
def bosteza(): return habla([('a', .30, 96, 132), ('a', .42, 132, 118), ('o', .34, 116, 72)], .80, .34, 1.2)

def hechos():
    r, L = 1/(1.25*.90), 1/.90          # sus golpes comunes y sus acciones van a este paso
    s = dict(
        # ---- el alumno, cuando lo ve
        cangrejo_saluda=junto(3.1, (chillido(620, 1150, .16), .05, .26), (aire(.20, 1900), .06, .20), (lona(0), .36, .30), (lona(1), .40, .26), (guante(.7), .535, .62), (roce(.34, 3, 1500), 1.16, .10), (roce(.34, 3, 1500), 2.10, .08), (chillido(900, 1250, .12), 2.44, .13), (chillido(980, 1350, .12), 2.66, .13), *pasos(2.52, 2.78, v=.12)),
        cangrejo_master=junto(.85, (master(), 0, 1.0)), cangrejo_si=junto(.90, (si_master(), 0, .9)),
        # ---- el maestro, tranquilo
        mira=junto(4.4, (roce(.24, 4, 1700), .32, .08), (tin(1320, .5), .64, .10), (mmm(104, 92, .34), 1.92, .62), (mmm(100, 82, .36), 2.40, .52), (roce(.55, 3, 2200), 3.12, .16), (mmm(112, 78, .72, 126), 3.12, .60)),
        acaricia=junto(3.4, (roce(.75, 2.4, 2200), .80, .22), (mmm(110, 84, .66, 122), 1.00, .72), (roce(.72, 2.4, 2200), 1.98, .22), (mmm(98, 78, .70, 108), 2.15, .58)),
        lustra=junto(3.9, (exhala(.50), .62, .60), (roce(1.30, 3.4, 3000), 1.36, .34), *[(chirrido(1500 + 90*(q % 3)), 1.50 + .29*q, .10) for q in range(4)], (brillitos(('G6', 'C7', 'E7')), 2.88, .34), (mmm(104, 92, .34, 118), 3.34, .50)),
        dormita=junto(7.0, *[(ronca(k), .70 + 1.5*k, .42) for k in range(3)], *[(exhala(.42), 1.62 + 1.5*k, .14) for k in range(2)], (pop(300, .12), 4.555, .70), (chillido(260, 420, .16), 4.60, .28), (aire(.16, 1700), 4.62, .24), (habla([('e', .10, 120, 100)], .8, .6, .5), 6.33, .60), (habla([('e', .12, 112, 90)], .8, .6, .5), 6.58, .54)),
        ensena=junto(5.4, (inhala(.5), .75, .24), (fuu(1.05, 260, 900, .6), 1.50, .55), (guante(.45), 2.44, .36), (dice(ASI), 2.52, .92), (roce(.16, 6, 1700), 2.92, .16), (roce(.16, 6, 1700), 3.26, .14), (mmm(104, 90, .30), 4.52, .52), (mmm(98, 80, .32), 4.88, .44)),
        victoria=junto(3.6, (guante(.6), .46, .55), (roce(.5, 3, 1500), 1.0, .14), (exhala(.7), 1.45, .24), (mmm(108, 80, .6), 1.75, .52), (roce(.5, 3, 1500), 2.3, .12)), burla=junto(2.6, (dice([('b', .05, 118, 112), ('a', .24, 112, 78)]), .50, .70), (exhala(.40), .85, .22), (mmm(92, 78, .5), 1.40, .40)),
        sale=junto(2.8, (roce(1.75/1.15, 7, 900), .0, .60), (pum(60, 38, 1.5, 300), .0, .55), *[(ras(.12, 1300 + 260*(q % 3)), .06 + .15*q, .22) for q in range(9)], (pesado(0), 1.66, .85), (exhala(.5), 1.80, .22), (mmm(108, 90, .36), 2.02, .50)),
        # ---- el maestro, peleando
        te_vio=junto(1.95, (tin(1180, .4), .22, .10), (mmm(120, 104, .30, 132), .30, .80), (aire(.26, 1500), .66, .30), *[(roce(.10, 5, 1500), a/1.35, .20) for a in (1.42, 1.76)], (dice([('e', .10, 120, 128), ('a', .20, 126, 92)]), 1.06, .62)),
        palmazo=junto(.70, *tiro(.245*r, .9), (pesado(0), .16, .50)), gancho=junto(1.0, (roce(.18, 5, 1400), .10, .12), *tiro(.475*r, 1.3), (fuu(.34, 240, 1000, .6), .30, .55), (pesado(1), .72, .5)), uppercut=junto(1.2, (gruñido(.20, 96), .24*r, .34), *tiro(.555*r, 1.4), (fuu(.36, 260, 1200, .55), .36, .55), (pesado(0), .92, .55)),
        pulgada_carga=junto(1.62, (roce(.40, 4, 1500), .04, .14), (guante(.35), .46*L, .34), (inhala(.84), .72, .55), (sen(barrido(1.0, 180, 520, 1.6))*np.linspace(0, 1, int(1.0*SR))**1.5, .56, .20), (sen(barrido(1.0, 271, 783, 1.6))*np.linspace(0, 1, int(1.0*SR))**2, .56, .10)),          # el guante apoyado (0,56 s) y el empujón (1,60 s)
        pulgada=junto(1.5, (bum(150, 28, 1.1), 0, 1.0), (guante(1.5), 0, .75), (aire(.45, 4200), .02, .62), (paso_banda(ruido(int(.9*SR)), 220, 1700)*np.exp(-np.arange(int(.9*SR))/SR/.22), .02, .42), (habla([('a', .20, 150, 96)], .82, .5, .3), .0, .42)),
        para=junto(1.95, *[x for q, a in enumerate((.34, .72, 1.10)) for x in ((guante(.7), a/.95, .62), (golpe_seco(190 + 20*q, 92, .12, .5, 1200), a/.95, .40), (aire(.14, 1900), a/.95 - .08, .22))], (bosteza(), .60, .52)),
        serio=junto(2.9, (exhala(.45), .10, .24), (dice(BUENO), .62, .72), (roce(.30, 5, 1500), .78, .14), (inhala(.34), .98, .60), (bum(120, 27, 1.3), 1.32, 1.0), (golpe_seco(110, 40, .35, .9, 900), 1.32, .75), (paso_banda(ruido(int(1.0*SR)), 160, 1300)*np.exp(-np.arange(int(1.0*SR))/SR/.26), 1.33, .46), (dice(SERIO, 1.12), 1.42, .92)),
        paso=junto(.50, (pesado(0), .0, .60), (pesado(1), .18, .52)), herido_1=junto(.42, (habla([('u', .06, 150, 142), ('m', .16, 140, 100)], .82, .5, .3), 0, .9)), herido_2=junto(.42, (habla([('o', .20, 142, 98)], .82, .5, .3), 0, .9)), herido_3=junto(.42, (habla([('a', .07, 150, 150), ('u', .14, 146, 100)], .82, .5, .3), 0, .9)),
        muere=junto(3.4, (habla([('a', .16, 150, 120), ('u', .22, 118, 84)], .82, .5, .6), .02, .70), (pesado(0), .36, .50), (pesado(1), .58, .50), (bum(110, 34, .6), 1.12/1.25, .85), (exhala(.6), 1.05, .32), (dice(BIEN), 2.02/1.25, .95), (exhala(.8), 2.55, .28)))
    return s

FUERTE = ('pulgada', 'serio', 'cangrejo_master', 'muere')
DB = {'pulgada': -2.0, 'serio': -4.0, 'cangrejo_master': -5.0, 'cangrejo_si': -9.0, 'cangrejo_saluda': -13.0, 'mira': -9.0, 'acaricia': -12.0, 'lustra': -13.0, 'dormita': -12.0, 'ensena': -9.0, 'paso': -13.0, 'muere': -6.0, 'te_vio': -7.0, 'sale': -8.0, 'burla': -9.0, 'victoria': -9.0, 'para': -8.0}          # los demás, -8

if __name__ == '__main__':
    S = hechos(); solo = sys.argv[1:]; ir = respuesta_sala(.45, .4, 9); ind = os.path.join(CARPETA, 'indice.json'); d = json.load(open(ind, encoding='utf-8')); largo = {}
    for n, y in S.items():
        if solo and n not in solo: continue
        m = int(len(y)); y = y + signal.oaconvolve(y, ir[0])[:m]*.14; y = paso_alto(y, 36); u = np.nonzero(np.abs(y) > np.abs(y).max()*10**(-50/20))[0]; y = y[:u[-1] + 1].copy(); f = min(int(.03*SR), len(y)); y[-f:] *= np.linspace(1, 0, f)
        k = 1.7 if n in FUERTE else 1.3; y = np.tanh(y/np.abs(y).max()*k)/np.tanh(k)*.90; a = n if n.startswith('cangrejo_') else 'maestro_' + n; guardar(y, os.path.join(CARPETA, a + '.ogg'), calidad=3); largo[n] = round(len(y)/SR, 2); d['volumen_db'][a] = DB.get(n, -8.0)
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1)); print(len(largo), 'sonidos', largo)
