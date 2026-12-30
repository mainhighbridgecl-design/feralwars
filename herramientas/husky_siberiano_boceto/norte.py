"""norte.py: el escenario del Husky siberiano, el claro donde sale de noche a contar sus secretos. Todo facetado, como los personajes.

  cielo()     la noche con su aurora; con corazon=(x, y, tamaño) la aurora se dobla sola en un corazón
  lejos()     la cordillera, el bosque nevado y el lago congelado
  claro()     la nieve donde está parado, los pinos, el trineo viejo con la cuerda cortada, el farol y unas huellas que de pronto se cortan
  fondo()     todo junto, ya guardado para las fotos de foto.py
  aire(n)     copos flotando
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'golden_retriever_boceto'), os.path.join(HERR, 'maine_coon_hembra_boceto')]
import orilla as O                                                                                                      # del Golden, solo sus ayudantes: mallas y ruido
from orilla import F, malla, ruido, normal, lista, junta, mez
from prismas import *
from raton_ladron import bola, disco, cuerda, aro
import husky_siberiano as H, husky_siberiano_ropa as R
F.TMP = os.path.join(os.path.dirname(F.TMP), 'husky'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c_ = lambda *h: [rgb(q) for q in h]
NIEVE = c_('#ffffff', '#e6eeff', '#b4c6f2', '#7f93d2'); PINO = c_('#5f9f9a', '#35707c', '#22485f', '#162c46'); PALO = c_('#c08a5e', '#8c5c40', '#5e3c30', '#3a2524'); HIELO = c_('#d8fbff', '#86dcf0', '#3f9ccc', '#27608f'); CERRO = c_('#dfe8ff', '#8ea2dc', '#5668ae', '#39457f')
AU = R.AU; HUELLAS = [(1.05 + .30*math.sin(i*.9)*.4 + i*.17, -.62 - i*.30) for i in range(10)]                            # vienen de atrás y de pronto se cortan: ahí se acordó de barrerlas

# ------------------------------------------------------------------------------ la aurora, pintada una vez en un mapa del cielo
AZ, EL = (-64, 64), (-12, 78); TW, TH = 2048, 1440; _T = {}
def _mapa(corazon=None, semilla=3):
    k = (corazon, semilla)
    if k in _T: return _T[k]
    az = np.random.default_rng(semilla); xs = np.linspace(*AZ, TW); ys = np.linspace(*EL, TH); I = np.zeros((TH, TW), np.float32); U = np.zeros((TH, TW), np.float32); ra = sum(np.sin(xs*f + p)*a for f, p, a in ((.55, 1.0, .30), (1.35, 2.2, .26), (2.9, .4, .22), (5.7, 3.0, .16), (11.0, 1.7, .10))); ra = np.clip(.60 + ra, .10, 1.25)
    cortinas = [(16, 5.5, .050, 1.2, 26, .62), (27, 6.5, .041, 3.6, 30, .55), (9.5, 2.6, .075, .2, 15, .50)] if corazon is None else [(8.5, 2.4, .070, 1.2, 12, .40)]
    for b, a, f, p, h, e in cortinas:
        base = b + a*np.sin(xs*f + p) + a*.45*np.sin(xs*f*2.7 + p*2); d = (ys[:, None] - base[None]); alto = h*(.65 + .5*ra); v = np.where(d < 0, np.exp(-(d/.55)**2), np.exp(-d/(alto*.52)))*(ra[None]**1.2)*e; u = np.clip(d/(alto*.62), 0, 1); q = v > I; U = np.where(q, u, U); I = np.maximum(I, v) + np.minimum(I, v)*.45
    if corazon is not None:
        I *= 1 - .88*np.exp(-((xs - corazon[0])/(corazon[2]*1.15))**6)[None]
    if corazon is not None:                                                                                              # la cinta de luz se cierra en un corazón y de ella suben los rayos
        cx, cy, s = corazon; t = np.linspace(0, 2*np.pi, 900); hx_ = 16*np.sin(t)**3/16; hy = (13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t))/16; px, py = cx + hx_*s, cy + hy*s*1.0; L = np.zeros((TH, TW), np.float32); ix = (px - AZ[0])/(AZ[1] - AZ[0])*(TW - 1); iy = (py - EL[0])/(EL[1] - EL[0])*(TH - 1); r = max(2, int(.50*TW/(AZ[1] - AZ[0])))
        for x, y in zip(ix, iy):
            x0, y0 = int(x), int(y); yy, xx = np.mgrid[-r*2:r*2 + 1, -r*2:r*2 + 1]; g = np.exp(-(yy**2 + xx**2)/(2*(r*.52)**2)); a, b, c, d = y0 - r*2, y0 + r*2 + 1, x0 - r*2, x0 + r*2 + 1
            if a >= 0 and c >= 0 and b <= TH and d <= TW: L[a:b, c:d] = np.maximum(L[a:b, c:d], g)
        S = np.zeros_like(L); acc = np.zeros(TW, np.float32); dy = (EL[1] - EL[0])/TH; caida = np.exp(-dy/(s*.36*(.45 + .75*ra))).astype(np.float32); de = np.zeros(TW, np.float32); DU = np.zeros_like(L)
        for i in range(TH): nue = L[i] > acc*caida; de = np.where(nue, 0, de + dy); acc = np.where(nue, L[i], acc*caida); S[i] = acc; DU[i] = de
        v = np.maximum(L*1.05, S*.62*ra[None]); u = np.clip((ys[:, None] - (cy - s*1.0))/(s*2.35), 0, 1)*.92 + np.clip(DU/(s*3.2), 0, .15); q = v > I*.8; U = np.where(q, u, U); I = np.maximum(I, v)
    E = np.zeros((TH, TW), np.float32)                                                                                   # estrellas
    for _ in range(900):
        x, y = az.integers(3, TW - 3), az.integers(int(TH*.14), TH - 3); b = az.random()**4; E[y, x] += .55 + 1.6*b
        if b > .45: E[y - 1:y + 2, x] += .6*b; E[y, x - 1:x + 2] += .6*b
    C = np.array(AU, np.float32); w = np.clip(U, 0, .9999)*4; i = w.astype(int); f = (w - i)[..., None]; col = C[i]*(1 - f) + C[np.minimum(i + 1, 4)]*f; col = col**1.25; _T[k] = (col*I[..., None]*1.02 + E[..., None]*np.array([.9, .95, 1.0])*np.clip(1 - I*1.6, .1, 1)[..., None]).astype(np.float32); return _T[k]
def cielo(corazon=None, fuerza=1.0, giro=0.0, baja=5.0):
    """baja: cuántos grados se acerca la aurora al suelo; así entra también en las fotos anchas."""
    baja = 0.0 if corazon else baja
    A, M, B, P = [rgb(x) for x in ('16205c', '34469c', '8a8fe0', 'f2b6d6')]; T = _mapa(corazon)*fuerza
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .02)/.20, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .08)/.60, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; h = np.exp(-(np.maximum(0, e + .02)/.055)**1.0); c = c*(1 - h*.55) + P*h*.55
        x = (np.degrees(np.arctan2(d[:, 0], -d[:, 2])) + giro - AZ[0])/(AZ[1] - AZ[0])*(TW - 1); y = (np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1))) + baja - EL[0])/(EL[1] - EL[0])*(TH - 1); x, y = np.clip(x, 0, TW - 1.01), np.clip(y, 0, TH - 1.01); i, j = x.astype(int), y.astype(int); u, v = (x - i)[:, None], (y - j)[:, None]
        g = (T[j, i]*(1 - u) + T[j, i + 1]*u)*(1 - v) + (T[j + 1, i]*(1 - u) + T[j + 1, i + 1]*u)*v; return (c*(1 - np.clip(g.max(1, keepdims=True), 0, 1)*.35) + g).astype(np.float32)
    return f

# ------------------------------------------------------------------------------ lo lejano
BRUMA = rgb('98a4e6')
def loma(P): x, z = P[:, 0], -P[:, 1]; u = np.clip((z - 15)/60, 0, 1); orilla_ = np.clip((np.hypot(x*.62 - 1.5, (z - 13.5)*1.15) - 7.2)/3.2, 0, 1); return -1.55 + orilla_*(.45 + 4.6*u**1.2 + (.8*np.sin(x*.09 + .6) + .5*np.sin(x*.21 + z*.13))*np.clip((z - 12)/26, .15, 1)) - .02*np.clip(z - 62, 0, 99)**2
def pino(m, c, h, az, mat='Pelo', bruma=0.0, n=11, pisos=6):
    """Un pino cargado: cada piso con su nieve encima y el verde azulado por abajo."""
    c = np.asarray(c, float); br = lambda q: mz(q, BRUMA*1.0, bruma); m.tubo([c - Y*.2, c + Y*h*.30], [h*.040, h*.032], br(PALO[3]), mat, n=6); g = V(az.uniform(-.03, .03), 0, az.uniform(-.03, .03))*h
    for i in range(pisos):
        u = i/(pisos - 1); y0 = h*(.12 + .70*u**.92); r = h*mz(.270, .070, u**.9)*az.uniform(.92, 1.08); al = h*mz(.30, .22, u); fa = az.uniform(0, 6.28); an = lambda k, y, on: np.array([c + g*u + Y*(y0 + y*al - (.07*h*k*(1 - .5*u) if q % 2 == 0 else 0)*on) + V(math.cos(fa + math.pi*q/n), 0, math.sin(fa + math.pi*q/n))*r*k*(1.0 if q % 2 == 0 else mz(1.0, .70, on)) for q in range(2*n)])
        def col(uu, k, cc, nn): s = nn[1] > .30 and uu > .22 and az.random() < (.74 if bruma else .60); return br(mz(NIEVE[2], NIEVE[0], min(1, max(0, .45 + .5*nn[1] - .3*nn[0])))) if s else br(mz(PINO[3], PINO[1], min(1, max(0, .35 + .4*nn[1] - .25*nn[0] + .3*nn[2]))))
        m.loft([an(.30, .04, 0), an(1.0, 0, 1), an(.74, .22, .7), an(.40, .55, .3), an(.03, 1.0, 0)], col, mat, jit=.06)
def lejos():
    L = []; az = np.random.default_rng(8); T = malla(np.arange(-50, 50.1, .62), np.arange(-74, -5.6, .62), loma, 3, .24); n = normal(T); c = T.mean(1); d = -c[:, 2:3]; hielo = (c[:, 1:2] < -1.50); t = np.clip(.42 + .55*n[:, 1:2] - .62*n[:, 0:1] + .25*n[:, 2:3] - .35 + az.uniform(-.08, .08, (len(T), 1)), 0, 1); C = mez(NIEVE[3], NIEVE[0], t); q = np.clip((d - 14)/70, 0, 1)**.8*.55; C = C*V(.80, .90, 1.10)*.30*(1 - q) + BRUMA*q*.34
    p = np.clip(.45 + .30*ruido(c[:, [0, 2]], 6, .45)[:, None] + az.uniform(-.16, .16, (len(T), 1)), 0, 1); Ch = mez(HIELO[3], HIELO[1], p)*.50; C = np.where(hielo, Ch, C); E = np.zeros_like(C); w = np.exp(-((c[:, 0:1] - 1.5 + .06*d)/5.2)**2)*hielo*(p > .40); E += w*np.array(AU[0])*.26 + w*np.array(AU[3])*.10*(p > .62); L.append(lista(T, C, E))
    def sierra(P): x, z = P[:, 0], P[:, 1]; k = np.clip(1 - np.abs(z + 104)/22, 0, 1); return -2 + k**1.1*(10 + 6*np.abs(np.sin(x*.075 + .5)) + 3.4*np.sin(x*.19 + 2) + 2.2*np.sin(x*.47)) + ruido(P, 5, .32)*1.5*k
    T = malla(np.arange(-92, 93, 2.6), np.arange(-126, -84, 2.6), sierra, 5); n = normal(T); t = np.clip(.50 - .75*n[:, 0:1] + az.uniform(-.10, .10, (len(T), 1)), 0, 1); L.append(lista(T, mez(rgb('4656a8'), rgb('d5deff'), t)*.40 + BRUMA*.07))
    m = Modelo('Lejos', 6); m.material('Lejos', (.44, .47, .54), rug=1.0); m.pieza('B', (0, 0, 0)); r = random.Random(6); k = 0
    while k < 300:
        z = -13 - r.random()**1.25*52; x = r.uniform(-1, 1)*(9 + -z*.62); y = float(loma(np.array([[x, z]]))[0])
        if y < -1.15 or (abs(x) < 4.5 and z > -22): continue
        pino(m, V(x, y - .1, z), r.uniform(1.9, 3.5)*(1 if z > -45 else .85), r, 'Lejos', min(.62, .06 + (-z - 13)/80), n=6, pisos=4); k += 1
    return junta(*L, F.de_modelo(m))

# ------------------------------------------------------------------------------ el claro
def suelo_alto(x, z):
    r = math.hypot(x*.9, z + .1); lom = .085*float(ruido(np.array([[x, z]]), 21, .95)[0])*min(1, max(0, (r - .95)/1.2)); hu = 0.0
    for i, (hx_, hz) in enumerate(HUELLAS): d = math.hypot(x - hx_ - (.13 if i % 2 else -.13), (z - hz)*.8); hu -= .055*math.exp(-(d/.105)**4)
    return lom + hu - .30*max(0, -2.9 - z)**1.5 - max(0, r - 4.6)**2*.03 + .06*max(0, abs(x) - 1.6)
def farol(m, p, k=1.0):
    p = np.asarray(p, float); f = lambda y, r: ovalo(p + Y*y*k, X, Z, r*k, r*k, n=8, p=2.2, fase=.5); hi = lambda u, kk, c, n: mz(PINO[3], CERRO[1], min(1, max(0, .35 + .5*n[1] + .2*n[2]))); m.loft([f(0, .100), f(.02, .108), f(.05, .100), f(.065, .080)], hi, 'Metal'); m.loft([f(.070, .072), f(.12, .082), f(.21, .076), f(.24, .060)], V(1, 1, 1), 'Vela'); m.loft([f(.24, .098), f(.262, .098), f(.31, .050), f(.335, .030)], hi, 'Metal')
    for i in range(4): a = math.pi*(i + .5)/2; m.tubo([p + (V(math.cos(a)*.094, .06, math.sin(a)*.094))*k, p + V(math.cos(a)*.090, .25, math.sin(a)*.090)*k], [.008*k]*2, PINO[3], 'Metal', n=4)
    m.tubo([p + V(math.cos(a)*.075, .325 + math.sin(a)*.085, 0)*k for a in np.linspace(0, math.pi, 9)], [.0075*k]*9, PINO[3], 'Metal', n=5)
def trineo(m, c, giro, az):
    """El trineo viejo, medio tapado por la nieve. La cuerda está cortada: el que tiraba ya no está."""
    c = np.asarray(c, float); a = math.radians(giro); fr, la = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); up = uni(Y + la*.10 - fr*.05); q = lambda x, y, z: c + la*x + up*y + fr*z; mad = lambda u, k, cc, n: mz(PALO[3], PALO[0], min(1, max(0, .34 + .40*n[1] + .25*n[2] + .2*n[0]))); nv = lambda u, k, cc, n: mz(NIEVE[2], NIEVE[0], min(1, max(0, .5 + .5*n[1])))
    for sx in (1, -1):
        P = [q(sx*.36, y, z) for y, z in ((.05, -1.10), (.04, -.50), (.04, .20), (.05, .72), (.13, 1.00), (.30, 1.17), (.48, 1.18), (.56, 1.06))]; cl = [(i/7, p) for i, p in enumerate(P)]; m.tubo([curva(cl, u) for u in np.linspace(0, 1, 22)], [.040]*22, mad, 'Cuero', n=6, aplana=1.25); m.tubo([curva(cl, u) - up*.042 for u in np.linspace(0, .8, 16)], [.016]*16, CERRO[0], 'Metal', n=5)
        for z in (-.80, -.20, .42): m.tubo([q(sx*.36, .06, z), q(sx*.30, .36, z)], [.030, .028], mad, 'Cuero', n=6)
        m.tubo([q(sx*.30, .36, -.80), q(sx*.31, .72, -.98), q(sx*.30, 1.04, -1.14)], [.030, .028, .026], mad, 'Cuero', n=6); m.tubo([q(sx*.31, .46, -.95), q(sx*.31, .54, -.2), q(sx*.30, .50, .66)], [.022]*3, mad, 'Cuero', n=6)
    m.tubo([q(x, 1.04 + .05*math.cos(x*4), -1.14) for x in np.linspace(-.34, .34, 7)], [.032]*7, mad, 'Cuero', n=7); [m.caja(q(x, .375, -.06), la, up, fr, (.058, .015, .86), mad, 'Cuero', b=.1) for x in (-.24, -.08, .08, .24)]; [m.caja(q(0, .345, z), la, up, fr, (.34, .02, .035), mad, 'Cuero', b=.1) for z in (-.80, -.20, .42)]
    for z in (-1.14,):
        for x in (-.20, .02, .22): m.tubo([q(x + math.sin(t)*.012, 1.05 + math.cos(t)*.042, z + math.sin(t)*.042) for t in np.linspace(0, 2*math.pi, 11)], [.012]*11, R.c_('#c12b36')[0], 'Tela', n=5)
    S = [[q(x*.29, .392 + .11*math.sin(math.pi*min(1, max(0, (z + .95)/1.55)))**.6*(1 - .75*x*x) + .012*math.sin(x*7 + z*5), z) for x in np.linspace(-1, 1, 9)] for z in np.linspace(-.95, .30, 13)]; T = [np.array(f + [f[-1] - up*.02, f[0] - up*.02]) for f in S]; m.loft(T, nv, 'Pelo', jit=.04)                                            # la nieve que se le juntó
    P = [q(0, .16, 1.16), q(.02, .05, 1.42), q(-.10, .035, 1.70), q(-.34, .035, 1.84), q(-.52, .035, 1.70), q(-.42, .035, 1.50), q(-.20, .045, 1.62), q(.02, .035, 1.98)]; cl = [(i/7, V(p[0], max(p[1], suelo_alto(p[0], p[2]) + .022), p[2])) for i, p in enumerate(P)]; cuerda(m, [curva(cl, u) for u in np.linspace(0, 1, 40)], .026, *R.c_('#ee4b42', '#a8242f'), n=6, mat='Tela'); e = curva(cl, 1.0); d = uni(e - curva(cl, .95)); [m.mechon(e, uni(d + V(az.uniform(-.6, .6), az.uniform(0, .5), az.uniform(-.4, .4))), .075, .010, .006, *R.c_('#a8242f', '#ff9c88'), mat='Tela') for _ in range(9)]; return q
def claro(pies=((.25, .10), (-.25, .10)), sin=()):
    m = Modelo('Claro', 7); [m.material(n, (.60, .60, .60), rug=.9) for n in ('Pelo', 'Tela', 'Cuero')]; m.material('Metal', (.55, .55, .58), rug=.4, met=.4); m.material('Vela', (.3, .25, .1), emis=(1.0, .62, .22), fuerza=1.25); m.material('HieloR', (.42, .50, .56), emis=(.10, .30, .42), fuerza=.9, rug=.1, met=.4); m.pieza('A', (0, 0, 0)); az = random.Random(12)
    for x, z, h in ((-3.15, -1.9, 3.7), (-4.6, -.9, 3.1), (3.55, -2.3, 4.1), (4.7, -.8, 3.2), (-2.3, -3.7, 2.7), (2.35, -4.2, 2.9), (5.6, -2.9, 4.4), (-5.9, -2.8, 4.6)):
        if 'piedras' in sin and abs(x) < 4: continue                                                                     # con varios parados, el fondo despejado
        pino(m, V(x, suelo_alto(x, z) - .05, z), h, az, n=9)
    if 'trineo' not in sin: x, z = 1.82, -1.35; trineo(m, V(x, suelo_alto(x, z) - .07, z), -38, az)
    if 'farol' not in sin: x, z = -1.10, -.42; y = suelo_alto(x, z); m.loft([np.array([V(x + math.cos(t)*r, y + h, z + math.sin(t)*r) for t in (2*math.pi*(i + .5)/11 for i in range(11))]) for r, h in ((.30, -.03), (.25, .10), (.14, .17), (.03, .18))], lambda u, k, c, n: mz(NIEVE[2], NIEVE[0], min(1, max(0, .5 + .5*n[1]))), 'Pelo', jit=.06); farol(m, V(x, y + .165, z), 1.15)
    for x, z, s in () if 'piedras' in sin else ((-2.2, 1.35, .22), (1.95, 1.25, .17), (3.1, .55, .26), (-3.5, .8, .30), (-1.75, -1.55, .20), (1.15, -2.5, .24)):                  # piedras con su gorro de nieve
        y = suelo_alto(x, z); K = [az.uniform(.85, 1.15) for _ in range(9)]; an = lambda k, h: np.array([V(x + math.cos(t)*s*k*K[i], y + h*s, z + math.sin(t)*s*k*K[i]*.85) for i, t in enumerate(2*math.pi*j/9 for j in range(9))]); m.loft([an(1.1, -.2), an(1.12, .25), an(.92, .60)], lambda u, k, c, n: mz(CERRO[3], CERRO[1], min(1, max(0, .4 - .3*n[0] + .3*n[2]))), 'Pelo', jit=.08); m.loft([an(1.02, .54), an(1.06, .68), an(.80, .92), an(.10, 1.02)], lambda u, k, c, n: mz(NIEVE[2], NIEVE[0], min(1, max(0, .5 + .5*n[1]))), 'Pelo', jit=.04)
    for x, z, h in ((-4.2, -1.6, .46), (4.1, -1.7, .40)) if 'piedras' in sin else ((-1.70, .95, .34), (-1.92, .72, .22), (2.45, .80, .30), (2.62, 1.02, .20), (.95, -1.65, .30), (-2.6, -.6, .42)):                    # carámbanos que crecieron al revés
        for i in range(4): a = az.uniform(0, 6.28); u_ = uni(V(math.cos(a)*.35, 1, math.sin(a)*.35)); p = V(x + math.cos(a)*.05, suelo_alto(x, z) - .03, z + math.sin(a)*.05); s_, t_ = marco(u_, Z); L_ = h*az.uniform(.5, 1.0); m.loft([np.array([p + u_*L_*t + (s_*math.cos(q) + t_*math.sin(q))*.045*e*h/.3 for q in np.linspace(0, 2*math.pi, 6)[:-1]]) for t, e in ((0, 1), (.6, .8), (1, .04))], lambda u, k, c, n: mz(HIELO[1], HIELO[0], u) if k % 2 else HIELO[1], 'HieloR', jit=.05)
    m.hornear_luz(dirs=26, dist=.6, suelo=-9); Q = F.de_modelo(m)
    T = malla(np.arange(-7.4, 7.5, .115), np.arange(-5.4, 6.4, .115), lambda P: np.array([suelo_alto(*q) for q in P]), 4, .26); n = normal(T); c = T.mean(1); q = np.random.default_rng(6); u = q.uniform(0, 1, (len(T), 1)); C = mez(NIEVE[2], NIEVE[0], np.clip(.62 + u*.22 - 1.5*n[:, 0:1] + 1.0*n[:, 2:3] - 2.2*(1 - n[:, 1:2]), 0, 1)); so = np.ones((len(T), 1)); br = (q.random(len(T)) > .986); E = np.zeros_like(C); E[br] = np.array([.55, .70, .85])*.55
    for x0, z0 in pies: so *= 1 - .42*np.exp(-(((c[:, 0] - x0)/.24)**2 + ((c[:, 2] - z0)/.30)**2))[:, None]
    for i, (hx_, hz) in enumerate(HUELLAS): so *= 1 - .30*np.exp(-(np.hypot(c[:, 0] - hx_ - (.13 if i % 2 else -.13), (c[:, 2] - hz)*.8)/.12)**4)[:, None]
    return junta(Q, lista(T, C*.43*so*V(.96, .99, 1.04), E))
def fondo(pies=True, sin=()):
    r = F.TMP + f"/M/claro{'' if pies else '_sp'}{''.join('_' + s for s in sin)}.npz"; l = F.TMP + '/M/lejos.npz'
    if not os.path.exists(l): np.savez(l + '.tmp.npz', *lejos()); os.replace(l + '.tmp.npz', l)
    if not os.path.exists(r): np.savez(r + '.tmp.npz', *junta(claro(((.25, .10), (-.25, .10)) if pies else (), sin), F.abre(l))); os.replace(r + '.tmp.npz', r)
    return F.abre(r)
def aire(n, semilla=3, caja_=((-3.4, 3.4), (.05, 3.8), (-3.0, 1.8)), k=1.0):
    az = random.Random(semilla); m = Modelo('Aire', 3); m.material('Copo', (.7, .7, .7), emis=(.62, .74, .95), fuerza=.80); m.pieza('A', (0, 0, 0))
    for i in range(n): p = V(*(az.uniform(a, b) for a, b in caja_)); r = az.uniform(.006, .016)*k; m.gema(p, uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), r, r*.9, V(1, 1, 1), 'Copo', n=6, jit=0, jit_p=0)
    return F.de_modelo(m)
def luces(clave=-36, el=42, k=1.0, contra=1.0):
    L = F.luz; return dict(luces=[L(clave, el, 'fff6ee', 2.05*k, True, espec=.5, deja=.12), L(208, 32, 'a2f6e2', 1.45*contra, True, espec=.5), L(150, 30, 'c79aff', 1.25*contra, solo=True), L(clave + 105, 12, 'a8c4ff', .60*k, solo=True)], cielo='b6c2ff', cielo_e=.86, suelo='cfdcff', suelo_e=.62, borde='d8f6ff', borde_e=.36, refleja='eaf6ff', refleja_e=1.0)
NIEBLA = ('8f9be2', 13.0, 80.0, .22); FAROL = (V(-1.10, .55, -.25), 'ffb45a', 1.1, 1.5, True)
if __name__ == '__main__':                                                                                              # una mirada al lugar, con él puesto
    f = sys.argv[1:]; fo = fondo(); c = [(fo, 0), (aire(170), 0)] + ([(F.pon(F.abre(F.TMP + f'/M/{f[0]}.npz'), 12), 1)] if f else [])
    F.foto(c, dict(giro=0, alt=2, dist=8.2, mira=(0, 1.3, 0), fov=30), 800, 980, luces(), ss=1, fondo=cielo(), abre=1.6, centro=(0, 1.2, 0), radio=3.4, niebla=NIEBLA, glow=.55, satura=1.08, puntos=[FAROL]).save('/tmp/hs/norte.jpg', quality=90)
    F.foto(c, dict(giro=0, alt=-1, dist=7.7, mira=(.04, 1.50, 0), fov=31.5), 700, 980, luces(contra=1.1), ss=1, fondo=cielo((0, 8.2, 7.4)), abre=1.6, centro=(0, 1.2, 0), radio=3.4, niebla=NIEBLA, glow=.55, satura=1.08, puntos=[FAROL]).save('/tmp/hs/norte2.jpg', quality=90)
