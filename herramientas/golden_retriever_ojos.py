"""golden_retriever_ojos.py: opciones de ojos para el Golden Retriever. Cada una es otra forma de ojo, no solo otro color.

Todo en grados sobre un globo de radio R apoyado en la cara. hw: medio ancho; U, D: cuánto abre hacia arriba y hacia abajo; b: altura de las puntas;
tilt: la punta de afuera sube (+) o baja (-); filo: forma de las puntas (1 = almendra, 0,5 = redondo); pico: hacia dónde se corre lo más alto.
"""
import math
import numpy as np
import golden_retriever as G
from golden_retriever import *

OJOS = {
 'almendra': dict(az=25.5, el=6.0, R=.140, sale=.034, hw=31, U=21.5, D=16.5, b=0, tilt=-.05, filo=(.88, .92), pico=.10, borde=2.3, iris=23.0, pupila=11.6, en=(0, 1.5), blanco=.48, luces=((6.4, 7.8, 5.0), (-6.2, -5.8, 2.3)), ceja=26.5, colores=((.022, .008, .003), (.056, .018, .006), (.165, .054, .015))),
 'cachorro': dict(az=25.5, el=6.0, R=.140, sale=.040, hw=29, U=23.5, D=21.5, b=0, tilt=-.17, filo=(.60, .58), pico=.0, borde=1.6, iris=27.0, pupila=15.5, en=(0, 0), blanco=.5, luces=((8.0, 9.0, 6.4), (-7.5, -9.0, 3.6), (4.5, -11.0, 1.9)), ceja=30.0, colores=((.014, .005, .003), (.034, .012, .005), (.120, .040, .013))),
 'miel': dict(az=25.5, el=6.0, R=.140, sale=.032, hw=32, U=15.5, D=14.5, b=0, tilt=.17, filo=(.90, .80), pico=-.16, borde=3.0, iris=19.5, pupila=7.0, en=(-.5, .5), blanco=.40, luces=((4.6, 6.0, 3.0),), ceja=25.0, colores=((.200, .066, .008), (.560, .235, .026), (.980, .560, .095))),
 'boton': dict(az=24.5, el=7.0, R=.105, sale=.044, hw=29, U=31, D=29, b=0, tilt=0, filo=(.5, .5), pico=0, borde=0, iris=40, pupila=40, en=(0, 0), blanco=0, luces=((9.5, 12.0, 8.0), (-9.0, -11.0, 3.4)), ceja=25.5, colores=((.012, .005, .003),)*3),
 'risueno': dict(az=25.5, el=5.0, R=.140, sale=.036, hw=30, U=27, D=-13.0, b=-9.5, tilt=0, filo=(.66, .90), pico=0, borde=2.4, iris=22.0, pupila=11.5, en=(0, 6.0), blanco=.35, luces=((6.0, 11.0, 4.6), (-6.0, 6.0, 2.0)), ceja=29.5, colores=((.030, .010, .004), (.080, .027, .008), (.220, .075, .018)), cachete=1.0),
}
BOTON = {                                                                                                                # variantes del botón: siempre negros, simples y brillantes
 'b_grande': dict(az=26.0, el=9.0, R=.130, sale=.046, hw=30, U=31, D=30, luces=((8.5, 11.0, 8.6), (-9.5, -10.5, 4.2), (-12.5, -1.0, 1.9)), ceja=30.0),
 'b_chico': dict(az=28.5, el=7.5, R=.082, sale=.036, hw=30, U=31, D=30, luces=((8.5, 10.5, 9.0),), ceja=33.0),
 'b_oval': dict(az=24.5, el=9.0, R=.112, sale=.044, hw=25.5, U=36, D=34, luces=((6.0, 13.0, 6.0, 1.0, 1.55), (-7.0, -16.0, 3.0, 1.0, 1.3)), ceja=30.0, angosta=.06, funda=((14, 1.006), (24, 1.002), (38, .985), (54, .87), (72, .66))),
 'b_sol': dict(az=25.0, el=8.0, R=.116, sale=.044, hw=30, U=31, D=30, luces=((7.5, 9.5, 12.5, 'sol'), (-10.0, -8.0, 2.6)), ceja=28.0, fondo=((.026, .009, .004), (.090, .030, .008))),
 'b_calmo': dict(az=25.5, el=8.0, R=.118, sale=.044, hw=31, U=31, D=30, luces=((8.0, 3.0, 6.6), (-9.0, -11.5, 3.0)), ceja=27.5, corta=19.0),
}
for _k, _q in BOTON.items(): OJOS[_k] = dict(dict(b=0, tilt=0, filo=(.5, .5), pico=0, borde=0, iris=40, pupila=40, en=(0, 0), blanco=0, linea=1.9, colores=((.012, .005, .003),)*3), **_q)
def baja(q): return max(15.0, 62*(min(q['U'], q.get('corta', 99)) + q['D'])/58)                                                                 # cuántos grados baja el párpado para cerrarse, según cuánto abre
def contorno(q, sg):
    """up(x) y dn(x): el borde de arriba y el de abajo del ojo, con x en grados."""
    hw, pk = q['hw'], q['pico']
    def g(x, f): o = x*sg/hw; o = max(-1, min(1, o)); t = (o - pk)/(1 - pk) if o > pk else (o - pk)/(1 + pk); return max(0.0, 1 - t*t)**f
    ti = lambda x: q['b'] + x*sg*q['tilt']
    return lambda x: ti(x) + q['U']*g(x, q['filo'][0]), lambda x: ti(x) - q['D']*g(x, q['filo'][1])
def direc(n, s, u): return lambda x, y: s*math.sin(math.radians(x))*math.cos(math.radians(y)) + n*math.cos(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y))

def ojo(m, sg, nombre):
    q = OJOS[nombre]; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el']); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = direc(n, s, u); up, dn = contorno(q, sg); hw = q['hw']; medio = (up(0) + dn(0))/2; kp = GESTO.get('pupila', 17.0)/17.0; mi = GESTO.get('mirada', (0, 0))
    for k, e in zip(('Iris', 'IrisMedio', 'IrisLuz'), q['colores']): m.material(k, (.05, .025, .01), emis=e, fuerza=1.0, rug=.4)
    if q.get('fondo'): m.material('IrisMedio', (.05, .02, .01), emis=q['fondo'][0], rug=.4); m.material('IrisLuz', (.05, .02, .01), emis=q['fondo'][1], rug=.4)                    # un reflejo tibio abajo, muy oscuro
    b_ = q['blanco']; m.material('Ojo', (.30*b_, .27*b_, .22*b_), emis=(.30*b_, .235*b_, .160*b_), fuerza=1.0, rug=.4)
    def abanico(P, r, col, mat, cen=None, aros=(1, .66, .30), jit=.01):
        P = np.array(P, float); cen = P.mean(0) if cen is None else np.asarray(cen, float); m.loft([np.array([c + di(*(cen + (x - cen)*f))*r for x in P]) for f in aros], col, mat, (False, True), jit, .0)
    def borde(k=0.0, n_=26):                                                                                            # el contorno del ojo, agrandado k grados
        o = []
        for i in range(n_): a = 2*math.pi*(i + .5)/n_; x = hw*math.cos(a); y = up(x) if math.sin(a) > 0 else dn(x); y0 = (up(x) + dn(x))/2; o.append((x*(1 + k/hw), y + (k if math.sin(a) > 0 else -k)*(.35 + .65*math.sqrt(max(0, 1 - (x/hw)**2))) + 0*y0))
        return o
    def disco_(o, r_, ey=1.0, k=.98, ex=1.0, n_=24, e_=0.0):                                                             # un círculo del iris, recortado por los párpados
        P = []
        for i in range(n_): a = 2*math.pi*(i + .5)/n_; x = max(-hw*k, min(hw*k, o[0] + math.cos(a)*r_*ex)); y = o[1] + math.sin(a)*r_*ey; ym = (up(x) + dn(x))/2; P.append((x, max(ym + (dn(x) - ym)*k + e_, min(ym + (up(x) - ym)*k - e_, y))))
        return P
    m.pieza('Ojo' + l, c, 'Cabeza')
    if q['borde']: abanico(borde(q['borde']), R + .004, U2, 'Pelo', (0, medio), aros=(1, .9))
    if q['blanco']: abanico(borde(), R + .008, V(1, 1, 1), 'Ojo', (0, medio))
    m.pieza('Pupila' + l, c, 'Cabeza'); o = (-sg*abs(q['en'][0]) + mi[0]*.75, q['en'][1] + mi[1]*.75); ir, pu = q['iris'], q['pupila']*kp
    if pu < ir:
        for r_, k, col, mat, dy, ex, ey, h, kk in ((ir + 1.6, .995, U1, 'Pelo', 0, 1, 1, .0095, .985), (ir, .985, V(1, 1, 1), 'Iris', 0, 1, 1, .0112, .97), (ir*.86, .97, V(1, 1, 1), 'IrisMedio', -ir*.10, 1, .90, .0130, .955), (ir*.60, .95, V(1, 1, 1), 'IrisLuz', -ir*.34, 1.12, .62, .0148, .93)): P = disco_((o[0], o[1] + dy), r_, ey, kk, ex); abanico(P, R + h, col, mat)
        abanico(disco_(o, pu, 1, .965, n_=20), R + .0176, U2, 'Pelo', aros=(1, .6))
    else: abanico(borde(0) if not q['borde'] else disco_(o, pu, 1, .98), R + .0140, U2, 'Pelo', (0, medio), aros=(1, .8, .4)); [abanico(disco_((o[0], o[1] - dy), r_, .62, .90, 1.2), R + h, V(1, 1, 1) if q.get('fondo') else mz(U1, U0, .35), k_, aros=(1, .5)) for dy, r_, h, k_ in (((11, 13, .0160, 'Pelo'),) if not q.get('fondo') else ((13, 17, .0152, 'IrisMedio'), (17, 11.5, .0166, 'IrisLuz')))]
    for x, y, r_, *mas in q['luces']:
        cx, cy = o[0] + x, o[1] - q['en'][1] + y
        if mas and mas[0] == 'sol': P = [(cx + math.cos(a)*r_*(1 if i % 2 == 0 else .40)*(1 if i % 4 == 0 else .62 if i % 2 == 0 else 1), cy + math.sin(a)*r_*(1 if i % 2 == 0 else .40)*(1 if i % 4 == 0 else .62 if i % 2 == 0 else 1)) for i, a in enumerate(np.linspace(0, 2*math.pi, 17)[:-1])]      # el brillo, con forma de sol
        else: ex, ey = mas if mas else (1, 1); P = [(cx + r_*ex*math.cos(a), cy + r_*ey*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11 if not mas else 15)[:-1]]
        abanico(P, R + .0225, C0, 'Brillo', cen=(cx, cy), aros=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + (.0190 if not q.get('linea') else .0245); filas = []; sube = baja(q)*.10 - .6; W_ = hw + 7; li = q.get('linea', q['borde'] + 1.0); up0 = up; up = (lambda x: min(up0(x), q['corta'] - .004*x*x)) if q.get('corta') else up                  # el de arriba: sigue el borde del ojo, con una línea oscura fina
    for de, k0 in ((0, 1.006), (li, 1.010), (7, 1.004), *q.get('funda', ((14, .985), (24, .945), (38, .875), (54, .76), (72, .58)))):
        f = []
        for t in (-1, -.90, -.78, -.60, -.40, -.20, 0, .20, .40, .60, .78, .90, 1): x = t*W_*(1 - q.get('angosta', .34)*min(1, max(0, de - 5)/52)); ft = max(0, 1 - de/46); y0 = up(max(-hw, min(hw, x))) - max(0, abs(x) - hw)*.55; ya = up(0) + (x*sg*q['tilt'] - .0042*x*x)*(1); y = mz(ya, y0, ft) + sube + de; k1 = 1 - .10*max(0, (abs(t) - .72)/.28)**2; d = di(x, y) if de < 30 else uni(s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x))); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .10 else (D3 if uu < .24 else D2), jit=.04)
    m.en('Cabeza'); q1, q2 = [], []; ca = q.get('cachete', 0)                                                             # el de abajo
    for t in np.linspace(-1, 1, 13): x = t*hw*1.02; y = dn(max(-hw, min(hw, x))); q1.append((c + di(x, y - q['borde']*.35)*(R + .007), di(x, y))); q2.append(c + di(x*1.06, y - q['borde'] - 2.4 - 1.5*ca)*(R + .001 + .006*ca))
    if q['borde'] and not ca: m.trazo(q1[1:-1], .0040 + .0026*q['borde'], .010, U1, 'Piel', lambda w: .16 + .90*math.sin(math.pi*w))
    if ca:                                                                                                              # la mejilla que empuja hacia arriba cuando sonríe
        fi = []
        for de, k0 in ((-1.0, .0100), (2.6, .0120), (6, .0090), (11, .000), (17, -.014), (25, -.040)): fi.append([(c + di(x*(1 + .10*min(1, de/14)), dn(max(-hw, min(hw, x))) - de - .0016*x*x*(de/20))*(R + k0 - .016*max(0, abs(x)/hw - .72)/.36), di(x, dn(max(-hw, min(hw, x))) - de)) for x in np.linspace(-1.08, 1.08, 13)*hw])
        tela(m, fi, .006, lambda uu, v, cc, nn: U1 if uu < .12 else mz(D3, D1, .55 + .4*nn[1]), jit=.04)
    else: m.tubo(q2, [(.005 + (.0125 + .010*ca)*math.sin(math.pi*(i + .6)/13.2)) for i in range(13)], lambda uu, k, cc, nn: mz(D2, C1, .55 + .3*nn[1]), 'Pelo', n=6)

def cerrados(m, sg, nombre):
    """Contento: el ojo cerrado, a la medida de esta opción."""
    q = OJOS[nombre]; l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; di = direc(n, s, u); m.en('Cabeza'); k = q['hw']/37*(1.12 if nombre == 'boton' or nombre in BOTON else 1.0)
    for z in ('Ojo', 'Pupila', 'Parpado'): m.piezas[z + l]['caras'] = []
    tela(m, [[(c + di(x*k, y*k)*(R + .010), di(x*k, y*k)) for x in np.linspace(-45, 45, 11)] for y in np.linspace(44, -34, 8)], .005, lambda uu, v, cc, nn: mz(D2, C1, min(1, max(0, uu*1.6 - .55))), jit=.04)
    m.tubo([c + di(x*k, (y + x*sg*q['tilt']*.5)*k)*(R + .019) for x, y in ((-38, -12), (-29, -1), (-15, 8), (0, 12), (15, 8), (29, -1), (38, -12))], [r_*k for r_ in (.008, .0135, .0168, .0180, .0168, .0135, .008)], U2, 'Pelo', n=6, jit=0)
