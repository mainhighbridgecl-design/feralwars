"""golden_retriever_ojos.py: los ojos de botón, para elegir uno al personalizar. Los cinco los eligió wAr (28 dic 2026) y son para todos los perros.

Un ojo de botón es negro entero, brillante y sin blanco ni iris. Entre uno y otro cambian el tamaño, la forma y el brillo.
Todo en grados sobre un globo de radio R apoyado en la cara. az, el: dónde va; sale: cuánto asoma; hw: medio ancho; U, D: cuánto abre hacia arriba y hacia abajo;
luces: brillos (x, y, radio[, ancho, alto] o 'sol'); fondo: los dos tonos del reflejo de abajo; linea: grosor de la línea del párpado; ceja: altura de la ceja.
Piezas: Ojo (el globo negro, quieto), Pupila (los brillos y el reflejo: se mueven al mirar), Parpado y Ceja.
"""
import math
import numpy as np
import golden_retriever as G
from golden_retriever import *

ORDEN = ('grande', 'clasico', 'chiquito', 'ovalado', 'sol')                                                               # el primero es el que trae puesto. No reordenar: el servidor va a guardar el número
NOMBRES = dict(grande='Grande', chiquito='Chiquito', ovalado='Ovalado', sol='Brillo de sol', clasico='Botón clásico')
OJOS = dict(
 grande=dict(az=26.0, el=9.0, R=.130, sale=.046, hw=30, U=31, D=30, luces=((8.5, 11.0, 8.6), (-9.5, -10.5, 4.2), (-12.5, -1.0, 1.9)), ceja=30.0),
 chiquito=dict(az=28.5, el=7.5, R=.082, sale=.036, hw=30, U=31, D=30, luces=((8.5, 10.5, 9.0),), ceja=33.0),
 ovalado=dict(az=24.5, el=9.0, R=.112, sale=.044, hw=25.5, U=36, D=34, luces=((6.0, 13.0, 6.0, 1.0, 1.55), (-7.0, -16.0, 3.0, 1.0, 1.3)), ceja=30.0, angosta=.06, funda=((14, 1.006), (24, 1.002), (38, .985), (54, .87), (72, .66)),
              gestos=dict(preocupado=dict(parpadoD=.12, parpadoI=.12), decidido=dict(parpadoD=.47, parpadoI=.47))),
 sol=dict(az=25.0, el=8.0, R=.116, sale=.044, hw=30, U=31, D=30, luces=((7.5, 9.5, 12.5, 'sol'), (-10.0, -8.0, 2.6)), ceja=28.0, fondo=((.026, .009, .004), (.090, .030, .008))),
 clasico=dict(az=24.5, el=7.0, R=.105, sale=.044, hw=29, U=31, D=29, luces=((9.5, 12.0, 8.0), (-9.0, -11.0, 3.4)), ceja=25.5, linea=1.0, alza=.0190))
COMUN = dict(linea=1.9, alza=.0245, angosta=.16, funda=((14, 1.000), (24, .992), (38, .965), (54, .86), (72, .66)), fondo=None, gestos={})
OJOS = {k: dict(COMUN, **OJOS[k]) for k in ORDEN}
def baja(q): return max(15.0, 62*(q['U'] + q['D'])/58)                                                                   # cuántos grados baja el párpado para cerrarse, según cuánto abre
def direc(n, s, u): return lambda x, y: s*math.sin(math.radians(x))*math.cos(math.radians(y)) + n*math.cos(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y))

def ojo(m, sg, nombre):
    q = OJOS[nombre]; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el']); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = direc(n, s, u); hw = q['hw']; mi = GESTO.get('mirada', (0, 0))
    arco = lambda x: math.sqrt(max(0.0, 1 - min(1.0, abs(x)/hw)**2)); up, dn = (lambda x: q['U']*arco(x)), (lambda x: -q['D']*arco(x)); medio = (q['U'] - q['D'])/2; o = (mi[0]*.75, mi[1]*.75)
    if q['fondo']: [m.material(k, (.05, .02, .01), emis=e, rug=.4) for k, e in zip(('IrisMedio', 'IrisLuz'), q['fondo'])]
    def abanico(P, r, col, mat, cen=None, aros=(1, .5)):
        P = np.array(P, float); cen = P.mean(0) if cen is None else np.asarray(cen, float); m.loft([np.array([c + di(*(cen + (x - cen)*f))*r for x in P]) for f in aros], col, mat, (False, True), .01, .0)
    def disco(o, r_, ey, k, ex, n_=24):                                                                                  # un círculo aplastado, recortado por el borde del ojo
        P = []
        for i in range(n_): a = 2*math.pi*(i + .5)/n_; x = max(-hw*k, min(hw*k, o[0] + math.cos(a)*r_*ex)); ym = (up(x) + dn(x))/2; P.append((x, max(ym + (dn(x) - ym)*k, min(ym + (up(x) - ym)*k, o[1] + math.sin(a)*r_*ey))))
        return P
    m.pieza('Ojo' + l, c, 'Cabeza'); B = [(hw*math.cos(a), up(hw*math.cos(a)) if math.sin(a) > 0 else dn(hw*math.cos(a))) for a in (2*math.pi*(i + .5)/26 for i in range(26))]; abanico(B, R + .0140, U2, 'Pelo', (0, medio), (1, .8, .4))
    m.pieza('Pupila' + l, c, 'Cabeza')
    if q['fondo']: abanico(disco((o[0], o[1] - 13), 17, .62, .90, 1.2), R + .0152, V(1, 1, 1), 'IrisMedio'); abanico(disco((o[0], o[1] - 17), 11.5, .62, .90, 1.2), R + .0166, V(1, 1, 1), 'IrisLuz')      # un reflejo tibio abajo, muy oscuro
    else: abanico(disco((o[0], o[1] - 11), 13, .62, .90, 1.2), R + .0160, mz(U1, U0, .35), 'Pelo')
    for x, y, r_, *mas in q['luces']:
        cx, cy = o[0] + x, o[1] + y
        if mas and mas[0] == 'sol': k = lambda i: (1 if i % 2 == 0 else .40)*(.62 if i % 4 == 2 else 1); P = [(cx + math.cos(a)*r_*k(i), cy + math.sin(a)*r_*k(i)) for i, a in enumerate(np.linspace(0, 2*math.pi, 17)[:-1])]
        else: ex, ey = mas or (1, 1); P = [(cx + r_*ex*math.cos(a), cy + r_*ey*math.sin(a)) for a in np.linspace(0, 2*math.pi, 15 if mas else 11)[:-1]]
        abanico(P, R + .0225, C0, 'Brillo', (cx, cy))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + q['alza']; filas = []; sube = baja(q)*.10 - .6; W_ = hw + 7               # el de arriba: sigue el borde del ojo, con una línea oscura fina
    for de, k0 in ((0, 1.006), (q['linea'], 1.010), (7, 1.004), *q['funda']):
        f = []
        for t in (-1, -.90, -.78, -.60, -.40, -.20, 0, .20, .40, .60, .78, .90, 1): x = t*W_*(1 - q['angosta']*min(1, max(0, de - 5)/52)); y0 = up(x) - max(0, abs(x) - hw)*.55; ya = up(0) - .0042*x*x; y = mz(ya, y0, max(0, 1 - de/46)) + sube + de; k1 = 1 - .10*max(0, (abs(t) - .72)/.28)**2; d = di(x, y) if de < 30 else uni(s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x))); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .10 else (D3 if uu < .24 else D2), jit=.04)
    m.en('Cabeza'); m.tubo([c + di(x*1.06, dn(x) - 2.4)*(R + .001) for x in np.linspace(-1, 1, 13)*hw*1.02], [.005 + .0125*math.sin(math.pi*(i + .6)/13.2) for i in range(13)], lambda uu, k, cc, nn: mz(D2, C1, .55 + .3*nn[1]), 'Pelo', n=6)      # el de abajo

def cerrados(m, sg, nombre):
    """Contento: ^ ^, a la medida de cada ojo."""
    q = OJOS[nombre]; l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; di = direc(n, s, u); m.en('Cabeza'); k = q['hw']/37*1.12
    for z in ('Ojo', 'Pupila', 'Parpado'): m.piezas[z + l]['caras'] = []
    tela(m, [[(c + di(x*k, y*k)*(R + .010), di(x*k, y*k)) for x in np.linspace(-45, 45, 11)] for y in np.linspace(44, -34, 8)], .005, lambda uu, v, cc, nn: mz(D2, C1, min(1, max(0, uu*1.6 - .55))), jit=.04)
    m.tubo([c + di(x*k, y*k)*(R + .019) for x, y in ((-38, -12), (-29, -1), (-15, 8), (0, 12), (15, 8), (29, -1), (38, -12))], [r_*k for r_ in (.008, .0135, .0168, .0180, .0168, .0135, .008)], U2, 'Pelo', n=6, jit=0)
