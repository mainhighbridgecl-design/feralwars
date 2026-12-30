"""cuarto.py escala: su historia. De noche, sobre la cómoda, una gatita blanca mira por primera vez la caja de música abierta."""
import math, os, random, sys
import numpy as np
import comun as CM, caja as K, poses as PO; F = CM.F
from prismas import *
from raton_ladron import bola, aro
import angora_hembra_ropa as RO
from shapely.geometry import Polygon, box
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); hx = K.hx; OR = K.OR
dor = lambda u, k, c, n: OR*(.62 + .48*n[1] + .22*n[2])
def cajita(o=V(0, 0, 0), k=1.0, g=0.0):
    """La caja, chica y abierta: laca azul de noche con filos de oro, la tapa con su espejo y el raso por dentro. Al costado, la llave."""
    m = Modelo('Cajita', 5); G = CM.G; G.materiales_vivos(m); m.pieza('C', (0, 0, 0)); a = math.radians(g); ex, ez = V(math.cos(a), 0, -math.sin(a)), V(math.sin(a), 0, math.cos(a)); q = lambda x, y, z: np.asarray(o, float) + (ex*x + Y*y + ez*z)*k; laca = lambda u, j, c, n: mz(rgb('#1c2a78'), rgb('#5a86f0'), min(1, max(0, .35 + .5*n[1] + .2*float(n @ ez)))); W, H, D = .66, .20, .44
    for y0, y1, w, d, col, mt in ((0, .030, W + .03, D + .03, dor, 'Metal'), (.030, .370, W, D, laca, 'Piel'), (.370, .405, W + .02, D + .02, dor, 'Metal')): m.caja(q(0, (y0 + y1)/2, 0), ex, ez, Y, (w*k, d*k, (y1 - y0)/2*k), col, mt, .12)
    for sg in (1, -1):
        for sz in (1, -1): bola(m, q(sg*(W - .04), -.015, sz*(D - .04)), .060*k, dor, 'Metal', n=9)
    for x in np.linspace(-.48, .48, 5):                                                                               # la cara de adelante: rombos y flores de oro
        c = q(x, .200, D + .004); m.gema(c, ez, .058*k, .016*k, S_[1] if abs(x) > .1 else S_[2], 'Piel', n=4); [m.gema(c + (ex*math.cos(t) + Y*math.sin(t))*.095*k, ez, .017*k, .010*k, OR*1.1, 'Metal', n=6) for t in np.linspace(0, 2*math.pi, 9)[:-1]]
    m.caja(q(0, .398, 0), ex, ez, Y, ((W - .05)*k, (D - .05)*k, .012*k), lambda u, j, c, n: mz(rgb('#a83f70'), rgb('#ff9cc0'), .5 + .5*n[1]), 'Tela', .1)
    L_ = lambda x, y, z: q(x, .405 + y*math.cos(.26) + z*math.sin(.26), -D - y*math.sin(.26) + z*math.cos(.26))                                                        # la tapa: abierta y un poco echada atrás
    eL, uL, nL = ex, uni(L_(0, 1, 0) - L_(0, 0, 0)), uni(L_(0, 0, 1) - L_(0, 0, 0)); m.caja(L_(0, .46, -.05), eL, uL, nL, ((W + .02)*k, .46*k, .050*k), laca, 'Piel', .10); m.caja(L_(0, .46, .012), eL, uL, nL, ((W + .035)*k, .475*k, .018*k), dor, 'Metal', .10); m.caja(L_(0, .46, .030), eL, uL, nL, ((W - .035)*k, .415*k, .012*k), lambda u, j, c, n: mz(rgb('#8c2f5e'), rgb('#e87aa8'), .5 + .5*float(n @ nL)), 'Tela', .1)
    for i in range(5):
        for j in range(3): m.gema(L_(-.50 + .25*i, .17 + .29*j, .040), nL, .110*k, .030*k, mz(rgb('#c25a86'), rgb('#ff9cc0'), .3 + .4*((i + j) % 2)), 'Tela', n=4)
    m.loft([ovalo(L_(0, .47, z), eL, uL, .270*k*f, .355*k*f, n=30, p=2) for z, f in ((.045, 1.10), (.085, 1.10), (.092, 1.0))], dor, 'Metal', jit=.01); m.loft([ovalo(L_(0, .47, z), eL, uL, .270*k*f, .355*k*f, n=30, p=2) for z, f in ((.080, 1.0), (.0935, .985))], lambda u, j, c, n: mz(rgb('#3f6ac8'), rgb('#bfe2ff'), min(1, max(0, .5 + 1.3*float((c - L_(0, .47, 0)) @ (uL - eL*.6))/k))), 'Piel', jit=.0)
    m.loft([ovalo(q(0, y, .02), ex, ez, r*k, r*k, n=24, p=2) for y, r in ((.40, .200), (.432, .200), (.440, .185))], dor, 'Metal', jit=.01); m.loft([ovalo(q(0, y, .02), ex, ez, r*k, r*k, n=24, p=2) for y, r in ((.436, .175), (.446, .170))], lambda u, j, c, n: rgb('#fff1f4'), 'Piel', jit=.02)
    RO.llave(m, q(W + .06, .20, .02), ex, uni(Y + ez*.35), .74*k); m.hornear_luz(sin_mats=('Brillo',), dirs=36, dist=.4, suelo=0.0); return F.de_modelo(m), q(0, .446, .02)
S_ = RO.S
def pieza():
    """La cómoda de madera, el papel de la pared con sus estrellitas y la ventana con luna."""
    r = os.path.join(CM.TMP, 'M', 'cuarto.npz')
    if os.path.exists(r) and os.path.getmtime(r) > os.path.getmtime(__file__): return F.abre(r)
    p = K.Papel(); az = random.Random(4); ZP = -2.6
    for i in range(44):                                                                                                # el papel a rayas
        x = -6.6 + .30*i
        for j in range(18): y = -.2 + .30*j; c = mz(rgb('#2a2f78'), rgb('#343c90'), i % 2)*az.uniform(.94, 1.06); a, b, d, e = (x, y, ZP), (x + .30, y, ZP), (x + .30, y + .30, ZP), (x, y + .30, ZP); p.pon((a, b, d), c); p.pon((a, d, e), c*az.uniform(.97, 1.03))
        if i % 2:
            for j in range(9): y = .1 + .62*j + (.31 if (i//2) % 2 else 0); [p.pon(t, rgb('#e8b85a')*.75) for g in K._partes(K.estrella_(x + .15, y, .055, 5, .45)) for t in K.caras_2d(g, ZP + .01)]
    vx, vy, vw, vh = 2.66, 1.86, .92, 1.06; no = [(0, rgb('#6a7ae8')), (.5, rgb('#2f3fb0')), (1, rgb('#161e6a'))]                                                       # la ventana
    p.grilla(vx - vw, vx + vw, vy - vh, vy + vh, ZP + .02, 14, 18, lambda x, y: K.grada(no, (y - vy + vh)/(2*vh))*az.uniform(.94, 1.06)*.62); p.forma(K.disco_(vx + .22, vy + .20, .46, 40), ZP + .03, rgb('#8fa0ff'), .55); p.forma(K.disco_(vx + .22, vy + .20, .36, 40), ZP + .04, rgb('#fff6da'), 1.05); [p.forma(K.estrella_(vx + az.uniform(-.85, .85), vy + az.uniform(-.9, 1.05), az.uniform(.02, .05), 4, .35), ZP + .035, rgb('#fff3c4'), 1.0) for _ in range(16)]
    m = Modelo('Pieza', 6); m.material('Pelo', (.60,)*3, rug=.9); m.material('Metal', (.60,)*3, met=.4, rug=.4); m.material('Piel', (.62,)*3, rug=.5); m.material('Tela', (.60,)*3, rug=.8); m.pieza('P', (0, 0, 0)); ma = lambda u, k, c, n: mz(rgb('#4a2440'), rgb('#a4607a'), min(1, max(0, .25 + .5*n[1] + .25*n[2])))
    for x, y, w, h in ((vx - vw - .05, vy, .07, vh + .12), (vx + vw + .05, vy, .07, vh + .12), (vx, vy - vh - .05, vw + .12, .07), (vx, vy + vh + .05, vw + .12, .07), (vx, vy, .035, vh), (vx, vy + .1, vw, .035)): m.caja(V(x, y, ZP + .08), X, Y, Z, (w, h, .06), ma, 'Piel', .15)
    for sg in (1, -1): m.loft([np.array([V(vx + sg*(vw + .02 + .62*u - (.22*(1 - v)**2 if u < .4 else 0)), vy - vh - .28 + (2*vh + .60)*v, ZP + .22 + .055*math.sin(u*22)) for u in np.linspace(0, 1, 19)] + [V(vx + sg*(vw + .02 + .62*u), vy - vh - .28 + (2*vh + .60)*v, ZP + .12) for u in np.linspace(1, 0, 6)]) for v in np.linspace(0, 1, 8)], lambda u, k, c, n: mz(rgb('#7a2a5a'), rgb('#e07aa4'), min(1, max(0, .45 + .5*n[2] - .35*abs(n[0])))), 'Tela', jit=.02)
    for i in range(22): x = -6.6 + .60*i + .3; m.caja(V(x, -.05, .6), X, Y, Z, (.297, .05, 3.2), lambda u, k, c, n, t=az.uniform(.80, 1.12): mz(rgb('#7a4034'), rgb('#c9825a'), .5 + .5*n[1])*t, 'Piel', .10)          # las tablas de la cómoda
    m.loft([ovalo(V(.80, y, .30), X, Z, a, b, n=36, p=2) for y, a, b in ((.0, 1.86, 1.08), (.018, 1.86, 1.08), (.022, 1.78, 1.02))], lambda u, k, c, n: rgb('#ffe9f0')*(.80 + .2*n[1]), 'Tela', jit=.02); [bola(m, V(.80 + math.cos(t)*1.86, .012, .30 + math.sin(t)*1.08), .046, rgb('#fff6fa'), 'Tela', n=7) for t in np.linspace(0, 2*math.pi, 73)[:-1]]                          # el pañito tejido
    m.hornear_luz(dirs=30, dist=.6, suelo=None if False else -.2); q = K.junta(p.triangulos(), F.de_modelo(m)); np.savez(r, *q); return F.abre(r)
def toma(e=1.0, W=2304, H=860):
    C_, b = cajita(V(.62, .02, -.10), 1.0, 20); g = PO.modelo('gatita'); mu = PO.munequita(b, 2.35, (.62, 0, .80)); no = K.notas([(.70, 1.42, .10, .20, 8, '#ffe28a'), (.98, 1.66, .05, .24, -10, '#ff9cc4', 2), (.42, 1.72, 0, .22, 12, '#a8d8ff'), (1.24, 1.98, 0, .20, 10, '#ffe28a')])
    c = [(pieza(), 0), (C_, 0), (mu, 0), (F.pon(g, -42, .72, (1.66, .025, .14), 1.12), 1), (no, 0), (K.chispas(60, ((-.4, 2.6), (.3, 2.4), (-1.2, 1.0)), ('#ffe9b0', '#ffc8dc'), (.006, .016)), 0)]
    L = F.luz; am = dict(luces=[L(-46, 40, 'ffe0bc', 1.30, True, espec=.4, deja=.14), L(150, 38, 'b8c8ff', 1.45, True, espec=.4), L(-120, 24, 'ffc08a', .9, solo=True), L(40, 16, 'c8d0ff', .75, solo=True)], cielo='8f9cf0', cielo_e=.52, suelo='b07a7a', suelo_e=.34, borde='ffffff', borde_e=.22, refleja='e6e0ff', refleja_e=1.0)
    return F.foto(c, dict(giro=0, alt=9, dist=7.4, mira=(.10, 1.00, 0), fov=19.5), round(W*e), round(H*e), am, ss=2, fondo=lambda d: np.tile(np.asarray(rgb('#171a4a'), np.float32), (len(d), 1)), abre=2.6, centro=(.8, .8, 0), radio=2.8, glow=.70, satura=1.12, contraste=1.06, puntos=[(b + V(0, .30, .25), 'ffd08a', 2.6, 2.2, False), (b + V(.55, .45, .35), 'ffc070', 1.5, 1.3, True)])
if __name__ == '__main__': im = toma(float(sys.argv[1])); im.save(sys.argv[2] if len(sys.argv) > 2 else os.path.join(CM.TMP, 'S', 'historia.png'))
