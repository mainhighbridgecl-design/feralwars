"""Castillo real de los perros: El Gran Guardián, versión gótica.
Un perro colosal de piedra echado como una esfinge, con la cabeza en alto, sobre un podio.
Las orejas y el lomo llevan torres, el pecho guarda la puerta del trono y una manta roja
con el sol del Alba le cae por los costados. Mira al sur (+y).
Solo cajas, cilindros, conos y esferas: se puede armar en Godot."""
import numpy as np
from estilo import aclarar
from fortaleza import (torre, brasero, estandarte_largo, lobo_sentado, muro_almenado, seg,
                       PIE, PIE2, PIE3, ORO, ORO2, VENT, HIERRO, ROJO, TECHO, TECHO2, AGUA, PASTO)

PEL, PEL_OSC, PEL_CL = '8f8c88', '64615e', 'c4bdb2'     # piedra gótica del perro
GP, GP2, GP3 = '8a8d96', '6e717b', '55585f'               # piedra de la arquitectura
PIZ = '4a5266'                                              # pizarra de los techos
VIT = ['ffb860', 'e0504a', '5f8cff', 'ffcf6a', 'b46cff']   # vidrieras
CARMESI, PLATA = '6e1418', 'c9ccd2'


def lanceta(E, x, y, z, h, w, eje='y', col=None, em=1.4):
    """Ventana ojival: alta, angosta y con punta."""
    col = col or VIT[0]
    if eje == 'y':
        E.caja(x - w / 2, x + w / 2, y - .07, y + .07, z, z + h, col, em=em)
    else:
        E.caja(x - .07, x + .07, y - w / 2, y + w / 2, z, z + h, col, em=em)
    E.cono(x, y, w * .62, z + h, w * 1.1, col, n=4, em=em)


def aguja_gotica(E, x, y, z0, r, h, alto_aguja, techo=None, vit=0):
    """Torre octogonal con contrafuertes, lancetas, pináculos y aguja de pizarra."""
    techo = techo or PIZ
    E.cilindro(x, y, r + .7, z0 - 1, z0 + 2, GP3, n=8, r2=r)
    E.cilindro(x, y, r, z0 + 2, z0 + h, GP, n=8)
    for k in range(8):                                       # contrafuertes en las aristas
        a = k * np.pi / 4
        E.caja(x + (r + .15) * np.cos(a) - .35, x + (r + .15) * np.cos(a) + .35, y + (r + .15) * np.sin(a) - .35,
               y + (r + .15) * np.sin(a) + .35, z0, z0 + h - 1.2, GP2)
    for k in range(4):                                       # lancetas
        a = k * np.pi / 2 + np.pi / 8 + np.pi / 4
        for zz in np.arange(z0 + 4, z0 + h - 4, 6):
            xx, yy = x + r * np.cos(a), y + r * np.sin(a)
            E.caja(xx - .3, xx + .3, yy - .3, yy + .3, zz, zz + 3, VIT[(k + vit + int(zz)) % len(VIT)], em=1.4)
            E.cono(xx, yy, .42, zz + 3, .8, VIT[(k + vit + int(zz)) % len(VIT)], n=4, em=1.4)
    E.cilindro(x, y, r + .5, z0 + h, z0 + h + .8, GP2, n=8)
    for k in range(8):                                       # pináculos alrededor de la aguja
        a = k * np.pi / 4
        px, py = x + (r + .2) * np.cos(a), y + (r + .2) * np.sin(a)
        E.cilindro(px, py, .35, z0 + h + .8, z0 + h + 2.6, GP, n=6)
        E.cono(px, py, .45, z0 + h + 2.6, 2.4, GP2, n=6)
    E.cono(x, y, r * .95, z0 + h + .8, alto_aguja, techo, n=8)
    for k in range(int(alto_aguja / 3)):                     # crochets en la aguja
        f = (k + .5) / (alto_aguja / 3)
        rr = r * .95 * (1 - f)
        for a in (0, np.pi / 2, np.pi, 3 * np.pi / 2):
            E.esfera(x + rr * np.cos(a), y + rr * np.sin(a), z0 + h + .8 + alto_aguja * f, .25, col=GP2, sub=0, jit=0)
    top = z0 + h + .8 + alto_aguja
    E.cilindro(x, y, .1, top - .3, top + 2, PLATA, n=6)
    E.esfera(x, y, top + 2.2, .3, col=ORO, sub=0, em=.6, jit=0)
    E.ocupar(x - r, x + r, y - r, y + r)
    return top


def arbotante(E, x_pila, y, z_pila, x_muro, z_muro, alto_pila):
    """Arbotante: pilar con pináculo en el costado y arco inclinado hasta el muro de la nave."""
    E.caja(x_pila - .7, x_pila + .7, y - .7, y + .7, z_pila, z_pila + alto_pila, GP2)
    E.cono(x_pila, y, .95, z_pila + alto_pila, 2.8, GP, n=4)
    n = 9
    for k in range(n):
        f = k / (n - 1)
        x = x_pila + (x_muro - x_pila) * f
        z = z_pila + alto_pila - 1.6 + (z_muro - (z_pila + alto_pila - 1.6)) * f + 1.4 * np.sin(np.pi * f)
        E.caja(x - .45, x + .45, y - .35, y + .35, z - .45, z + .45, GP)
        if k % 2 == 0:
            E.caja(x - .3, x + .3, y - .3, y + .3, z - 1.6 * (1 - abs(2 * f - 1)), z - .45, GP3)
NARIZ = '1d1d22'


def tubo(E, p0, p1, r0, r1, col, n=None, aplano=1.0, sub=1):
    """Cadena de esferas de p0 a p1: un miembro liso."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    n = n or max(3, int(L / (min(r0, r1) * .55)) + 1)
    for k in range(n):
        f = k / (n - 1)
        p = p0 + (p1 - p0) * f
        r = r0 + (r1 - r0) * f
        E.esfera(p[0], p[1], p[2], r, r, r * aplano, col, sub=sub, jit=0)


class Escalado:
    """Envuelve una Escena y escala todo lo que se dibuja alrededor de un punto."""
    def __init__(self, E, ox, oy, oz, k):
        self.E, self.o, self.k = E, np.array([ox, oy, oz], float), k
        self.rng = E.rng

    def _p(self, x, y, z):
        o, k = self.o, self.k
        return o[0] + (x - o[0]) * k, o[1] + (y - o[1]) * k, o[2] + (z - o[2]) * k

    def esfera(self, cx, cy, cz, rx, ry=None, rz=None, col='ffffff', sub=1, em=0.0, jit=0.05, mat=5):
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        x, y, z = self._p(cx, cy, cz)
        self.E.esfera(x, y, z, rx * self.k, ry * self.k, rz * self.k, col, sub=sub, em=em, jit=jit, mat=mat)

    def cilindro(self, cx, cy, r, z0, z1, col, n=24, r2=None, em=0.0, tapa=True):
        x, y, a = self._p(cx, cy, z0)
        _, _, b = self._p(cx, cy, z1)
        self.E.cilindro(x, y, r * self.k, a, b, col, n=n, r2=None if r2 is None else r2 * self.k, em=em, tapa=tapa)

    def cono(self, cx, cy, r, z0, h, col, n=24, em=0.0):
        x, y, a = self._p(cx, cy, z0)
        self.E.cono(x, y, r * self.k, a, h * self.k, col, n=n, em=em)

    def caja(self, x0, x1, y0, y1, z0, z1, col, em=0.0, ang=0.0, ocupa=False):
        a = self._p(x0, y0, z0)
        b = self._p(x1, y1, z1)
        self.E.caja(a[0], b[0], a[1], b[1], a[2], b[2], col, em=em, ang=ang, ocupa=ocupa)

    def anillo(self, cx, cy, r0, r1, z0, z1, col, n=128, huecos=(), em=0.0, almenas=None):
        x, y, a = self._p(cx, cy, z0)
        _, _, b = self._p(cx, cy, z1)
        self.E.anillo(x, y, r0 * self.k, r1 * self.k, a, b, col, n=n, huecos=[(h, w * self.k) for h, w in huecos],
                      em=em, almenas=almenas)

    def tejado(self, x0, x1, y0, y1, z, col, hastial, h=None, vuelo=0.7):
        a = self._p(x0, y0, z)
        b = self._p(x1, y1, z)
        return self.E.tejado(a[0], b[0], a[1], b[1], a[2], col, hastial, h=None if h is None else h * self.k,
                             vuelo=vuelo * self.k)

    def _add(self, tris, col, em=0.0, mat=5, jit=0.0):
        t = np.array(tris, np.float32)
        t = self.o + (t - self.o) * self.k
        self.E._add(t, col, em, mat=mat, jit=jit)

    def ocupar(self, x0, x1, y0, y1):
        a = self._p(x0, y0, 0)
        b = self._p(x1, y1, 0)
        self.E.ocupar(a[0], b[0], a[1], b[1])

    def z(self, x, y):
        return self.E.z(*self._p(x, y, 0)[:2])


def gotico_suelo(E, cx, cy, z0):
    X, Y = E.X, E.Y
    E.ocupar(cx - 52, cx + 52, cy - 72, cy + 92)
    # podio escalonado
    for i, (w, d, h) in enumerate(((44, 6, 1.2), (41, 3, 2.4), (38, 0, 3.6))):
        m = (np.abs(X - cx) < w) & (Y > cy - 66 - d) & (Y < cy + 64 + d)
        E.suelo(m, z0 + h, 'cfc6b6' if i == 2 else 'b9b0a1', PIE3, mat=3)
    # estanque largo delante, con jardín
    est = (np.abs(X - cx) < 6) & (Y > cy + 74) & (Y < cy + 90)
    E.suelo(est, z0 + .3, AGUA, PIE3, mat=1)
    for o in (-1, 1):
        jar = (np.abs(X - (cx + o * 13)) < 5.5) & (Y > cy + 74) & (Y < cy + 92)
        E.suelo(jar, z0 + .5, PASTO, PIE3, mat=2)
    cam = ((np.abs(X - (cx + 9)) < 1.6) | (np.abs(X - (cx - 9)) < 1.6)) & (Y > cy + 70) & (Y < cy + 96)
    E.suelo(cam, z0 + .5, 'd6ccb9', PIE3, mat=3)
    esc = (np.abs(X - cx) < 9) & (Y > cy + 64) & (Y < cy + 70)
    E.suelo(esc, z0 + 1.8, 'd6ccb9', PIE3, mat=3)


def gotico_castillo(E, cx, cy, z0, rotulos=True):
    rng = np.random.default_rng(7)
    zp = z0 + 3.6
    # ---------------- murallas bajas del podio y torres en las esquinas
    for o in (-1, 1):
        muro_almenado(E, [(cx + o * 37, cy + 62), (cx + o * 37, cy - 64), (cx, cy - 64)], zp - .4, 4.5, 1.6, PIE,
                      cerrado=False)
        muro_almenado(E, [(cx + o * 37, cy + 62), (cx + o * 12, cy + 62)], zp - .4, 4.5, 1.6, PIE, cerrado=False)
    for (x, y) in ((cx - 37, cy - 64), (cx + 37, cy - 64), (cx - 37, cy + 62), (cx + 37, cy + 62),
                   (cx - 37, cy - 1), (cx + 37, cy - 1), (cx - 12, cy + 62), (cx + 12, cy + 62)):
        aguja_gotica(E, x, y, zp, 3.2, 14, 13, vit=int(x + y))
    for o in (-1, 1):
        for yy in (cy - 42, cy - 22, cy + 20, cy + 40):
            aguja_gotica(E, cx + o * 37, yy, zp, 2.5, 11, 9, vit=int(yy))
        aguja_gotica(E, cx + o * 7.5, cy + 64, z0, 3.8, 21, 16, vit=o + 1)          # barbacana
        aguja_gotica(E, cx + o * 24, cy - 64, zp, 3, 13, 11, vit=o + 4)
    E.caja(cx - 4, cx + 4, cy + 62.4, cy + 65.6, z0, z0 + 15, GP)
    E.caja(cx - 4.3, cx + 4.3, cy + 62.1, cy + 65.9, z0 + 14.4, z0 + 15.2, GP2)
    for t in np.arange(-3.8, 3.6, 1.4):
        E.caja(cx + t, cx + t + .8, cy + 64.9, cy + 65.9, z0 + 15.2, z0 + 16.4, GP)
    E.caja(cx - 2.6, cx + 2.6, cy + 65.6, cy + 65.75, z0 + 1.8, z0 + 9, '120c0e')
    E.cono(cx, cy + 65.7, 2.7, z0 + 9, 2.8, '120c0e', n=4)
    for t in range(5):
        E.caja(cx - 2.4 + t * 1.15, cx - 2.2 + t * 1.15, cy + 65.75, cy + 65.95, z0 + 2, z0 + 8.8, HIERRO)
    E.cono(cx, cy + 65.2, 4.4, z0 + 16.4, 6, GP2, n=4)
    for o in (-1, 1):
        muro_almenado(E, [(cx + o * 12, cy + 62), (cx + o * 9, cy + 64)], zp - .4, 6, 1.6, GP, GP3, cerrado=False)
    homenaje = aguja_gotica(E, cx, cy - 64, zp, 4.8, 30, 20, vit=2)
    # ---------------- alas del castillo a los dos lados del perro: salones góticos con torres
    for o in (-1, 1):
        xa, xb = sorted((cx + o * 23, cx + o * 33))
        xm = (xa + xb) / 2
        for (ya, yb) in ((cy - 52, cy - 14), (cy + 8, cy + 48)):
            E.caja(xa, xb, ya, yb, zp, zp + 11, GP)
            E.caja(xa - .3, xb + .3, ya - .3, yb + .3, zp, zp + 1.2, GP3)
            E.caja(xa - .2, xb + .2, ya - .2, yb + .2, zp + 10.4, zp + 11.2, GP2)
            E.tejado(xa, xb, ya, yb, zp + 11.2, PIZ, GP2, h=7)
            for yy in np.arange(ya + 2.5, yb - 1.5, 4):
                for xx in (xa, xb):
                    lanceta(E, xx + (-.1 if xx == xa else .1), yy, zp + 3.5, 4.2, 1.1, eje='x', col=VIT[int(yy) % 5])
                    E.caja(xx - .5, xx + .5, yy + 1.6, yy + 2.4, zp, zp + 9.5, GP2)
                    E.cono(xx, yy + 2, .55, zp + 9.5, 2.2, GP2, n=4)
                # buhardillas en el tejado
                E.caja(xm - .9, xm + .9, yy - .9, yy + .9, zp + 12, zp + 15.5, GP)
                E.cono(xm, yy, 1.3, zp + 15.5, 3.5, PIZ, n=4)
            for yy in (ya, yb):
                lanceta(E, xm, yy + (-.1 if yy == ya else .1), zp + 4, 5, 2.2, col=VIT[3])
                E.cono(xm, yy, 5.4, zp + 11.2, 0.01, GP, n=4)
            for (xx, yy) in ((xa, ya), (xb, ya), (xa, yb), (xb, yb)):
                E.cilindro(xx, yy, .7, zp + 9, zp + 13, GP, n=6)
                E.cono(xx, yy, .8, zp + 13, 3.2, GP2, n=6)
        # torres de las alas: una grande en medio y una en cada punta
        aguja_gotica(E, xm, cy - 3, zp, 4, 22, 17, vit=o + 3)
        aguja_gotica(E, xm, cy - 56, zp, 3, 17, 13, vit=o + 6)
        aguja_gotica(E, xm, cy + 52, zp, 3, 17, 13, vit=o + 8)
        # torres que sobresalen del muro de los flancos
        for yy in (cy - 53, cy - 32, cy - 11, cy + 9, cy + 30, cy + 51):
            aguja_gotica(E, cx + o * 40.5, yy, z0 + 1.2, 2.4, 13, 10, vit=int(yy) + o)
    for o in (-1, 1):
        for yy in np.arange(cy - 56, cy + 58, 8):
            E.cono(cx + o * 37, yy, .6, zp + 5.2, 3, GP2, n=4)
        lobo_sentado(E, cx + o * 15, cy + 72, z0, 2.6)
        brasero(E, cx + o * 5.5, cy + 66, z0 + 1.8, 1.0)
        for yy in (cy + 78, cy + 85, cy + 92):
            brasero(E, cx + o * 9, yy, z0 + .5, .8)

    # ---------------- el perro: cuerpo (todo escalado 1,35 alrededor del pecho)
    bx, by = cx, cy - 4
    E0 = E
    E = Escalado(E0, bx, by, zp, 1.35)
    E.esfera(bx, by + 4, zp + 11, 12.5, 17, 11.5, PEL, sub=1, jit=0)          # tórax
    E.esfera(bx, by - 14, zp + 9.5, 10.5, 14, 9.5, PEL, sub=1, jit=0)         # lomo bajo
    E.esfera(bx, by - 4, zp + 15, 9.5, 22, 7, PEL_OSC, sub=1, jit=0)          # manto oscuro del lomo
    E.esfera(bx, by + 17, zp + 13.5, 12, 9, 13.5, PEL, sub=1, jit=0)          # pecho
    E.esfera(bx, by + 21, zp + 12, 9, 6, 11, PEL_CL, sub=1, jit=0)            # pechera clara
    for k in range(18):                                                       # mechones de la pechera
        a = rng.uniform(-1.2, 1.2)
        z = rng.uniform(zp + 6, zp + 21)
        E.esfera(bx + 8.4 * np.sin(a), by + 24.5 + rng.uniform(-.6, .6) - abs(np.sin(a)) * 3, z, 1.6, 1.4, 2.8,
                 [PEL_CL, 'e8e0d2', 'cfc6b6'][rng.integers(3)], sub=1, jit=0)
    # ancas y patas traseras plegadas
    for o in (-1, 1):
        E.esfera(bx + o * 8.5, by - 22, zp + 9.5, 7.4, 11, 9.5, PEL, sub=1, jit=0)
        tubo(E, (bx + o * 15, by - 26, zp + 3.5), (bx + o * 15.5, by - 6, zp + 2.6), 3.6, 3.0, PEL_OSC)
        E.esfera(bx + o * 15.5, by - 3.6, zp + 1.8, 3.4, 4.2, 2.1, PEL_CL, sub=1, jit=0)
        for t in (-1.6, 0, 1.6):
            E.esfera(bx + o * 15.5 + t, by - .6, zp + 1.3, 1.2, 1.4, 1.2, PEL_CL, sub=1, jit=0)
    # patas delanteras estiradas como una esfinge
    for o in (-1, 1):
        tubo(E, (bx + o * 9.5, by + 18, zp + 13), (bx + o * 10.5, by + 23, zp + 4), 5.4, 4.4, PEL)    # brazo
        tubo(E, (bx + o * 10.5, by + 23, zp + 3.8), (bx + o * 10.5, by + 42, zp + 3), 4.4, 3.4, PEL)  # antebrazo
        E.esfera(bx + o * 10.5, by + 45, zp + 2.2, 4.2, 4.6, 2.6, PEL_CL, sub=1, jit=0)                # mano
        for t in (-2.6, -.9, .9, 2.6):
            E.esfera(bx + o * 10.5 + t, by + 48.6, zp + 1.7, 1.35, 1.8, 1.5, PEL_CL, sub=1, jit=0)     # dedos
            E.esfera(bx + o * 10.5 + t, by + 50.2, zp + 1.0, .5, .9, .55, NARIZ, sub=0, jit=0)         # garras
        E.cilindro(bx + o * 10.5, by + 37, 3.9, zp + .2, zp + 1.4, ORO, n=20, tapa=False)              # brazalete
        E.cilindro(bx + o * 10.5, by + 37, 4.1, zp + 1.4, zp + 1.7, ROJO, n=20, tapa=False)
    # cola enroscada alrededor de la grupa
    pts = []
    for k in range(16):
        f = k / 15
        a = np.pi * (1.5 - 1.15 * f)
        r = 17 + 3 * f
        pts.append((bx + r * np.cos(a) * .9, by - 28 + r * np.sin(a) * .55 - 4, zp + 6 - 4.2 * f))
    for k, p in enumerate(pts):
        r = 3.6 - 1.6 * k / 15
        E.esfera(p[0], p[1], p[2], r, r, r, PEL if k < 12 else PEL_CL, sub=1, jit=0)

    # ---------------- cuello, collar y cabeza en alto
    tubo(E, (bx, by + 15, zp + 20), (bx, by + 25, zp + 37), 9.4, 7.4, PEL)
    E.esfera(bx, by + 22, zp + 29, 8.2, 6, 7, PEL_CL, sub=1, jit=0)               # garganta clara
    E.cilindro(bx, by + 21, 10.2, zp + 26, zp + 28, HIERRO, n=40)                 # collar
    E.cilindro(bx, by + 21, 10.4, zp + 26.6, zp + 27.4, ORO, n=40, tapa=False)
    for k in range(20):
        a = k * np.pi / 10
        E.cono(bx + 10.3 * np.cos(a), by + 21 + 10.3 * np.sin(a), .55, zp + 28, 1.8, 'd8dade', n=5)
    hx, hy, hz = bx, by + 28, zp + 44
    E.esfera(hx, hy, hz, 9.6, 9.2, 8.6, PEL, sub=1, jit=0)                       # cráneo
    E.esfera(hx, hy - 2, hz + 4.2, 7.4, 6.4, 4.4, PEL_OSC, sub=1, jit=0)            # frente oscura
    for o in (-1, 1):
        E.esfera(hx + o * 6.2, hy + 3.4, hz - 2.6, 5.2, 5.4, 5.4, PEL_CL, sub=1, jit=0) # mejillas
        for k in range(4):
            E.esfera(hx + o * (8.6 + .3 * k), hy + 1 - k * 1.5, hz - 4 - k, 1.5, 1.6, 2.6, PEL_CL, sub=1, jit=0)
    tubo(E, (hx, hy + 6, hz - 1.4), (hx, hy + 13, hz - 2.4), 5.4, 4.0, PEL_CL)        # hocico
    tubo(E, (hx, hy + 5.5, hz + 2.4), (hx, hy + 12, hz + .4), 3.0, 2.2, PEL)       # caña de la nariz
    E.esfera(hx, hy + 16.4, hz - 1.2, 2.6, 2.0, 2.0, NARIZ, sub=1, jit=0)            # trufa
    tubo(E, (hx, hy + 6, hz - 5.6), (hx, hy + 12.5, hz - 5.8), 3.8, 2.8, PEL_CL)     # mandíbula
    for o in (-1, 1):
        tubo(E, (hx + o * 4.4, hy + 7, hz - 4.6), (hx + o * 2.8, hy + 14.6, hz - 4.6), .55, .45, NARIZ, sub=0)   # labio
        E.esfera(hx + o * 4.2, hy + 7.2, hz + 1.8, 1.6, 1.0, 1.2, '2a2a30', sub=1, jit=0)                       # cuenca
        E.esfera(hx + o * 4.4, hy + 7.7, hz + 1.8, 1.1, .7, .8, 'ffb02a', sub=1, em=2.2, jit=0)               # ojo
        E.esfera(hx + o * 3.9, hy + 6.6, hz + 3.5, 2.4, 1.3, .9, PEL_OSC, sub=1, jit=0)                         # ceja
        E.cono(hx + o * 2.2, hy + 14.2, .5, hz - 5.0, 1.8, 'f6efdc', n=6)                                    # colmillos
    # orejas erguidas: dos torres finas
    for o in (-1, 1):
        for i in range(18):
            f = i / 17
            x, y, z = hx + o * (5.2 + 2.6 * f), hy - 3 - .6 * f, hz + 5.5 + 14 * f
            E.esfera(x, y, z, 4.6 * (1 - f) + .35, 3.0 * (1 - f) + .35, 1.6, PEL if f < .82 else PEL_OSC, sub=1, jit=0)
            if f < .8:
                E.esfera(x - o * .2, y + 2.1 * (1 - f) + .2, z, 2.9 * (1 - f) + .2, .9, 1.3, 'c2a49e', sub=1, jit=0)
        for zz in (hz + 9, hz + 13):
            f = (zz - hz - 5) / 15
            E.caja(hx + o * (4.6 + 2.6 * f) - .4, hx + o * (4.6 + 2.6 * f) + .4, hy - 3 + 2.6 * (1 - f) - .1,
                   hy - 3 + 2.6 * (1 - f) + .25, zz, zz + 1.4, VENT, em=1.3)
        E.cilindro(hx + o * 7.2, hy - 3.6, .12, hz + 19.6, hz + 23, HIERRO, n=6)
        E.caja(hx + o * 7.2 + .1, hx + o * 7.2 + .24, hy - 3.6, hy - 1.4, hz + 21.4, hz + 22.8, ROJO)
    # corona del Alfa
    E.cilindro(hx, hy - 1.5, 6.2, hz + 6.2, hz + 7.6, ORO, n=32, tapa=False)
    for k in range(10):
        a = k * np.pi / 5
        E.cono(hx + 6.1 * np.cos(a), hy - 1.5 + 6.1 * np.sin(a), .75, hz + 7.6, 2.6, ORO, n=6)
        E.esfera(hx + 6.1 * np.cos(a), hy - 1.5 + 6.1 * np.sin(a), hz + 10.3, .45, col='e0504a', sub=0, em=1.2, jit=0)

    # ---------------- manta real a los costados
    for o in (-1, 1):
        xm = bx + o * 12.6
        E.esfera(xm, by - 3, zp + 12.5, .9, 20, 7.6, PLATA, sub=1, jit=0)
        E.esfera(xm + o * .25, by - 3, zp + 12.8, .8, 19, 6.8, CARMESI, sub=1, jit=0)
        E.esfera(xm + o * .55, by - 3, zp + 12.5, .3, 4.2, 4.2, ORO, sub=1, em=.9, jit=0)     # sol bordado
        for k in range(10):
            a = k * np.pi / 5
            E.esfera(xm + o * .6, by - 3 + 5.6 * np.cos(a), zp + 12.5 + 5.6 * np.sin(a), .2, .7, .7, ORO2, sub=0, em=.6, jit=0)
        for yy in np.arange(by - 19, by + 14, 4):                               # flecos dorados
            E.esfera(xm - o * .4, yy, zp + 5.2, .35, .5, .9, PLATA, sub=0, jit=0)
        for yy in (by - 15, by - 9, by + 3, by + 9):                            # ventanas bajo la manta
            E.caja(bx + o * 12.1 - .1, bx + o * 12.1 + .1, yy - .5, yy + .5, zp + 2.4, zp + 4.6, VENT, em=1.3)

    # ---------------- el lomo: una catedral gótica con arbotantes y aguja
    n0, n1, zn = by - 20, by + 8, zp + 19.5
    E.caja(bx - 5, bx + 5, n0, n1, zn, zn + 11, GP, ocupa=True)                   # nave
    E.caja(bx - 5.3, bx + 5.3, n0, n1, zn + 10.6, zn + 11.3, GP2)
    for yy in np.arange(n0 + 2, n1 - 1, 3.2):
        for o in (-1, 1):
            lanceta(E, bx + o * 5.05, yy, zn + 3, 5.5, .9, eje='x', col=VIT[int(yy) % len(VIT)])
            E.caja(bx + o * 5 - .4, bx + o * 5 + .4, yy + 1.6 - .4, yy + 1.6 + .4, zn, zn + 11.5, GP2)
            E.cono(bx + o * 5, yy + 1.6, .55, zn + 11.5, 2.2, GP, n=4)
    E.tejado(bx - 5, bx + 5, n0, n1, zn + 11.3, PIZ, GP, h=10, vuelo=.5)
    for yy in np.arange(n0 + 3, n1 - 2, 6.4):                                       # arbotantes
        for o in (-1, 1):
            arbotante(E, bx + o * 11.2, yy, zp + 13.5, bx + o * 5.4, zn + 9.4, 9)
    # fachada de la catedral hacia la cabeza, con rosetón
    E.caja(bx - 5.6, bx + 5.6, n1, n1 + 1, zn, zn + 13, GP)
    E.cono(bx, n1 + .5, 5.8, zn + 13, 7, GP, n=4)
    E.esfera(bx, n1 + 1.05, zn + 8, 3.1, .3, 3.1, GP3, sub=1, jit=0)
    for k in range(12):
        a = k * np.pi / 6
        E.esfera(bx + 2 * np.cos(a), n1 + 1.25, zn + 8 + 2 * np.sin(a), .65, .2, .65, VIT[k % len(VIT)], sub=0, em=1.5, jit=0)
    E.esfera(bx, n1 + 1.3, zn + 8, .8, .2, .8, 'ffe39a', sub=0, em=1.8, jit=0)
    lanceta(E, bx, n1 + 1.05, zn + 1, 4, 2.2, col=VIT[3])
    # dos torres gemelas al fondo (sobre la grupa) y la aguja del crucero
    for o in (-1, 1):
        aguja_gotica(E, bx + o * 4.6, n0 - 1.5, zn - 2, 3.0, 22, 16, vit=o + 2)
    fx, fy = bx, by - 6
    E.cilindro(fx, fy, 3.4, zn + 19, zn + 27, GP, n=8)
    for k in range(8):
        a = k * np.pi / 4 + np.pi / 8
        lanceta(E, fx + 3.45 * np.cos(a), fy + 3.45 * np.sin(a), zn + 21.5, 3.6, .7, eje='y', col=VIT[k % len(VIT)])
    for k in range(8):
        a = k * np.pi / 4
        E.cono(fx + 3.6 * np.cos(a), fy + 3.6 * np.sin(a), .6, zn + 27, 3.4, GP2, n=6)
    E.cono(fx, fy, 3.2, zn + 27, 20, PIZ, n=8)
    E.cilindro(fx, fy, .14, zn + 47, zn + 50, PLATA, n=6)
    E.esfera(fx, fy, zn + 50.3, .55, col=ORO, sub=0, em=1.2, jit=0)
    mx, my = fx, fy
    # torres de los hombros y de las ancas, unidas por murallas almenadas a lo largo del lomo
    for o in (-1, 1):
        aguja_gotica(E, bx + o * 8.6, by + 10, zp + 15, 2.6, 15, 11, vit=o + 5)
        aguja_gotica(E, bx + o * 9.2, by - 25, zp + 13, 2.8, 15, 12, vit=o + 7)
        muro_almenado(E, [(bx + o * 8.6, by + 7.4), (bx + o * 9.6, by - 8), (bx + o * 9.2, by - 22.2)], zp + 14.5, 5.5,
                      1.3, GP, GP3, cerrado=False)
        aguja_gotica(E, bx + o * 10.4, by - 8, zp + 13.5, 1.9, 11, 8, vit=o + 9)
    # garitas colgadas en las esquinas de la nave
    for o in (-1, 1):
        for yy in (n0 + .5, n1 - .5):
            E.cilindro(bx + o * 5.6, yy, 1.2, zn + 8.5, zn + 13.5, GP, n=8)
            E.cono(bx + o * 5.6, yy, 1.25, zn + 7, -1.6, GP2, n=8)
            E.cono(bx + o * 5.6, yy, 1.5, zn + 13.5, 4.5, PIZ, n=8)
            E.caja(bx + o * 5.6 - .25, bx + o * 5.6 + .25, yy - .6, yy + .6, zn + 10, zn + 11.6, VIT[0], em=1.4)
    # torre sobre la punta de la cola
    aguja_gotica(E, pts[-1][0], pts[-1][1], pts[-1][2] - 1, 2.2, 10, 9, vit=3)
    for o in (-1, 1):                                                                # estandartes carmesí
        E.caja(bx + o * 5.05 - .05 * o, bx + o * 5.2, n1 - 6, n1 - 3.6, zn + 1.5, zn + 10, CARMESI)

    # ---------------- la puerta del trono, en el pecho
    dy = by + 25.2
    E.caja(bx - 4, bx + 4, dy - .6, dy + .4, zp - .2, zp + 10.5, PIE)
    E.caja(bx - 3, bx + 3, dy + .4, dy + .55, zp, zp + 8, '160f11')
    for t in range(5):
        E.caja(bx - 2.8 + t * 1.3, bx - 2.6 + t * 1.3, dy + .55, dy + .75, zp + .3, zp + 7.8, HIERRO)
    E.caja(bx - 3.6, bx + 3.6, dy + .4, dy + .8, zp + 8, zp + 8.7, ORO)
    E.cono(bx, dy - .1, 4.2, zp + 10.5, 7, GP2, n=4)
    E.cilindro(bx, dy - .1, .12, zp + 17.3, zp + 19, PLATA, n=6)
    for o in (-1, 1):
        E.esfera(bx + o * 4.6, dy + 1, zp + 6, .6, col='ffd27a', sub=0, em=2, jit=0)
    E.esfera(bx, by + 23.6, zp + 19.5, 5.2, 1.0, 5.2, GP2, sub=1, jit=0)          # rosetón en el pecho
    for k in range(16):
        a = k * np.pi / 8
        for rr, t in ((2.2, .55), (3.8, .7)):
            E.esfera(bx + rr * np.cos(a), by + 24.5, zp + 19.5 + rr * np.sin(a), t, .25, t, VIT[(k + int(rr)) % len(VIT)],
                     sub=0, em=1.6, jit=0)
    E.esfera(bx, by + 24.6, zp + 19.5, 1.1, .25, 1.1, 'ffe39a', sub=0, em=1.9, jit=0)
    for o in (-1, 1):
        E.caja(bx + o * 6.5 - 1.1, bx + o * 6.5 + 1.1, by + 24.2, by + 24.4, zp + 13, zp + 25.5, CARMESI)
    E = E0
    K = 1.35
    hx, hy, hz = bx, by + (hy - by) * K, zp + (hz - zp) * K
    mx, my = bx, by + (my - by) * K
    dy = by + (dy - by) * K
    # ---------------- árboles en el podio
    for (x, y) in ((cx - 31, cy + 52), (cx + 31, cy + 52), (cx - 31, cy + 38), (cx + 31, cy + 38),
                   (cx - 31, cy - 56), (cx + 31, cy - 56), (cx - 32, cy - 42), (cx + 32, cy - 42)):
        E.arbol(x, y, .55, hoja=['3f7f3e', '4a8a40'][int(x) % 2], z0=zp)
    if rotulos:
        E.rotulo(hx, hy - 2, hz + 14, 'Corona del Gran Alfa', dx=-250, dy=-80)
        E.rotulo(hx + 9.7, hy - 4.9, hz + 29, 'Orejas-torre', dx=220, dy=-20)
        E.rotulo(mx, my, zp + 88, 'Catedral del Alfa Brann en el lomo', dx=330, dy=30)
        E.rotulo(bx + 15.1, by - 14.3, zp + 31, 'Arbotantes', dx=300, dy=40)
        E.rotulo(bx, by + 32, zp + 26, 'Rosetón de vidrieras', dx=-330, dy=-30)
        E.rotulo(bx, dy, zp + 8, 'Puerta del trono en el pecho', dx=-330, dy=40)
        E.rotulo(cx - 15, cy + 72, z0 + 16, 'Lobos de guardia', dx=-60, dy=190)
        E.rotulo(cx + 7.5, cy + 64, z0 + 36, 'Barbacana gótica', dx=200, dy=230)
        E.rotulo(cx, cy - 64, zp + 52, 'Torre del homenaje', dx=300, dy=110)
        E.rotulo(cx + 28, cy + 28, zp + 18, 'Alas del castillo', dx=360, dy=240)
    return hz + 32
