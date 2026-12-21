"""Castillo real de los gatos: La Gran Esfinge, versión gótica (hermana del Gran Guardián de los perros).
Una gata colosal de mármol echada como una esfinge, con la cabeza en alto, sobre un podio amurallado.
Lleva una catedral gótica en el lomo, orejas-torre, tiara con la media luna de la Reina Aurelia,
manto violeta bordado con lunas, alas de salones a los costados y muchas torres. Mira al sur (+y)."""
import numpy as np
from estilo import aclarar
from fortaleza import (torre, brasero, estandarte_largo, lobo_sentado, muro_almenado, seg,
                       PIE, PIE2, PIE3, ORO, ORO2, VENT, HIERRO, ROJO, TECHO, TECHO2, AGUA, PASTO)

PEL, PEL_OSC, PEL_CL = 'e2dde9', 'b6aec6', 'f8f5fc'     # mármol lunar de la gata
GP, GP2, GP3 = 'aeaabd', '8e8aa0', '6e6a82'               # piedra de la arquitectura
PIZ = '27305e'                                              # pizarra azul noche de los techos
VIT = ['8fc0ff', 'b46cff', '5ff0d8', 'dfe6ff', 'ffcf6a']   # vidrieras de luna
CARMESI, PLATA = '4a1f6e', 'dde2f0'                         # violeta real y plata
ROSA, OJO = 'd9a6b8', '7dffc8'
PIE, PIE2, PIE3 = 'd6d2df', 'b5b0c2', '8e8a9c'             # mármol frío de las murallas
VENT = 'cfe0ff'                                             # luz de luna en las ventanas


def brasero_lunar(E, x, y, z, k=1.0):
    """Pebetero de plata con fuego azul de luna."""
    E.cilindro(x, y, .3 * k, z, z + 2 * k, '5a5870', n=8)
    E.cilindro(x, y, .9 * k, z + 2 * k, z + 2.6 * k, PLATA, n=10, r2=1.15 * k)
    E.esfera(x, y, z + 3 * k, .8 * k, .8 * k, 1.1 * k, '6aa8ff', sub=0, em=1.9, jit=0)
    E.esfera(x, y, z + 3.5 * k, .42 * k, .42 * k, .75 * k, 'd8f0ff', sub=0, em=2.1, jit=0)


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
    E.cilindro(x, y, .1, top - .3, top + 1.6, PLATA, n=6)
    media_luna(E, x, y, top + 2.3, .75, .22, PLATA, em=.5)
    E.ocupar(x - r, x + r, y - r, y + r)
    return top


def media_luna(E, x, y, z, r, grosor, col, em=0.0, eje='y'):
    """Media luna de pie (cuernos hacia arriba), de cara al eje dado."""
    n = 11
    for k in range(n):
        a = -np.pi * .5 + (k / (n - 1) - .5) * np.pi * 1.5
        t = grosor * (1 - abs(2 * k / (n - 1) - 1) * .75)
        px, pz = r * np.cos(a), r * np.sin(a)
        if eje == 'y':
            E.esfera(x + px, y, z + pz + r, t, t * .7, t, col, sub=0, em=em, jit=0)
        else:
            E.esfera(x, y + px, z + pz + r, t * .7, t, t, col, sub=0, em=em, jit=0)


def gato_sentado(E, x, y, z, k, col='c9c4d4', ojos='7dffc8'):
    """Gata de mármol sentada, mirando al sur (+y). k=1 mide unas 6 de alto."""
    osc = aclarar(col, -.15)
    E.caja(x - 1.6 * k, x + 1.6 * k, y - 2.0 * k, y + 1.8 * k, z, z + .7 * k, GP3)           # pedestal
    E.caja(x - 1.7 * k, x + 1.7 * k, y - 2.1 * k, y + 1.9 * k, z + .7 * k, z + .9 * k, PLATA)
    z += .9 * k
    E.esfera(x, y - .5 * k, z + 1.1 * k, 1.35 * k, 1.4 * k, 1.2 * k, col, sub=1, jit=0)         # ancas
    E.esfera(x, y + .1 * k, z + 2.4 * k, .9 * k, .85 * k, 1.7 * k, col, sub=1, jit=0)           # pecho
    E.esfera(x, y + .45 * k, z + 2.5 * k, .7 * k, .55 * k, 1.2 * k, aclarar(col, .14), sub=1, jit=0)
    for o in (-1, 1):
        E.cilindro(x + o * .42 * k, y + .7 * k, .26 * k, z, z + 2.2 * k, col, n=8)            # patas
        E.esfera(x + o * .42 * k, y + .95 * k, z + .18 * k, .34 * k, .45 * k, .22 * k, aclarar(col, .1), sub=0, jit=0)
    for i in range(9):                                                                         # cola enroscada
        f = i / 8
        a = np.pi * (1.4 - 1.2 * f)
        E.esfera(x + 1.5 * k * np.cos(a), y - .3 * k + 1.5 * k * np.sin(a) * .8, z + .25 * k,
                 (.32 - .06 * f) * k, col=col, sub=0, jit=0)
    hz = z + 4.0 * k
    E.esfera(x, y + .25 * k, hz, .85 * k, .75 * k, .72 * k, col, sub=1, jit=0)                 # cabeza redonda
    E.esfera(x, y + .85 * k, hz - .25 * k, .42 * k, .3 * k, .3 * k, aclarar(col, .14), sub=0, jit=0)
    E.esfera(x, y + 1.1 * k, hz - .12 * k, .1 * k, .06 * k, .08 * k, ROSA, sub=0, jit=0)
    for o in (-1, 1):
        E.cono(x + o * .5 * k, y + .1 * k, .38 * k, hz + .4 * k, .95 * k, col, n=4)              # orejas
        E.esfera(x + o * .33 * k, y + .88 * k, hz + .15 * k, .16 * k, .07 * k, .1 * k, ojos, sub=0, em=2, jit=0)
    E.cilindro(x, y + .1 * k, .8 * k, z + 3.15 * k, z + 3.4 * k, CARMESI, n=14)                # collar violeta
    media_luna(E, x, y + .95 * k, z + 2.55 * k, .22 * k, .08 * k, PLATA, em=.6)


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


def gato_suelo(E, cx, cy, z0):
    X, Y = E.X, E.Y
    E.ocupar(cx - 52, cx + 52, cy - 72, cy + 92)
    # podio escalonado
    for i, (w, d, h) in enumerate(((44, 6, 1.2), (41, 3, 2.4), (38, 0, 3.6))):
        m = (np.abs(X - cx) < w) & (Y > cy - 66 - d) & (Y < cy + 64 + d)
        E.suelo(m, z0 + h, 'dcd8e6' if i == 2 else 'c2bdd0', PIE3, mat=3)
    # estanque largo delante, con jardín
    est = (np.abs(X - cx) < 6) & (Y > cy + 74) & (Y < cy + 90)
    E.suelo(est, z0 + .3, AGUA, PIE3, mat=1)
    for o in (-1, 1):
        jar = (np.abs(X - (cx + o * 13)) < 5.5) & (Y > cy + 74) & (Y < cy + 92)
        E.suelo(jar, z0 + .5, PASTO, PIE3, mat=2)
    cam = ((np.abs(X - (cx + 9)) < 1.6) | (np.abs(X - (cx - 9)) < 1.6)) & (Y > cy + 70) & (Y < cy + 96)
    E.suelo(cam, z0 + .5, 'e2dcef', PIE3, mat=3)
    esc = (np.abs(X - cx) < 9) & (Y > cy + 64) & (Y < cy + 70)
    E.suelo(esc, z0 + 1.8, 'e2dcef', PIE3, mat=3)


def gato_castillo(E, cx, cy, z0, rotulos=True):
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
        gato_sentado(E, cx + o * 15, cy + 72, z0, 2.8)
        brasero_lunar(E, cx + o * 5.5, cy + 66, z0 + 1.8, 1.0)
        for yy in (cy + 78, cy + 85, cy + 92):
            brasero_lunar(E, cx + o * 9, yy, z0 + .5, .8)

    # ---------------- la gata: cuerpo (todo escalado 1,35 alrededor del pecho)
    bx, by = cx, cy - 4
    E0 = E
    E = Escalado(E0, bx, by, zp, 1.35)
    E.esfera(bx, by - 3, zp + 10, 12.5, 26, 10.5, PEL, sub=1, jit=0)           # cuerpo echado, como un pan
    E.esfera(bx, by - 4, zp + 14.5, 9.5, 22, 6.5, PEL_OSC, sub=1, jit=0)       # manto más oscuro del lomo
    E.esfera(bx, by + 15, zp + 12, 11, 8.5, 12, PEL, sub=1, jit=0)            # pecho
    E.esfera(bx, by + 19, zp + 11.5, 8.4, 6, 10.5, PEL_CL, sub=1, jit=0)      # pechera clara y sedosa
    for k in range(14):                                                       # mechones finos de la pechera
        a = rng.uniform(-1.1, 1.1)
        z = rng.uniform(zp + 6, zp + 20)
        E.esfera(bx + 7.6 * np.sin(a), by + 23.2 + rng.uniform(-.5, .5) - abs(np.sin(a)) * 2.6, z, 1.2, 1.0, 2.4,
                 [PEL_CL, 'f6f3fa', 'e2dcea'][rng.integers(3)], sub=1, jit=0)
    # ancas redondas y patas traseras recogidas
    for o in (-1, 1):
        E.esfera(bx + o * 8.0, by - 21, zp + 9, 8, 10.5, 9.2, PEL, sub=1, jit=0)
        tubo(E, (bx + o * 12.6, by - 25, zp + 3.0), (bx + o * 13.2, by - 9, zp + 2.2), 3.0, 2.5, PEL)
        E.esfera(bx + o * 13.2, by - 6.8, zp + 1.6, 2.9, 3.6, 1.8, PEL_CL, sub=1, jit=0)
    # patas delanteras recogidas al frente, finas y elegantes
    for o in (-1, 1):
        tubo(E, (bx + o * 8, by + 16, zp + 11), (bx + o * 8.4, by + 22, zp + 3.4), 4.2, 3.4, PEL)       # brazo
        tubo(E, (bx + o * 8.4, by + 22, zp + 3.2), (bx + o * 8.0, by + 40, zp + 2.6), 3.4, 2.9, PEL)    # antebrazo
        E.esfera(bx + o * 8.0, by + 42.4, zp + 2.1, 3.5, 3.9, 2.2, PEL_CL, sub=1, jit=0)                # mano
        for t in (-2.1, -.7, .7, 2.1):
            E.esfera(bx + o * 8.0 + t, by + 45.3, zp + 1.6, 1.05, 1.3, 1.15, PEL_CL, sub=1, jit=0)      # dedos
            E.esfera(bx + o * 8.0 + t, by + 46.1, zp + 1.1, .55, .45, .4, ROSA, sub=0, jit=0)            # almohadillas
        E.cilindro(bx + o * 8.0, by + 34, 3.2, zp + .2, zp + 1.3, PLATA, n=20, tapa=False)             # brazalete
        E.cilindro(bx + o * 8.0, by + 34, 3.35, zp + 1.3, zp + 1.6, CARMESI, n=20, tapa=False)
    # cola larga que rodea el costado derecho y se enrosca junto a las manos
    pts = []
    for k in range(34):
        f = k / 33
        if f < .3:
            g = f / .3
            a = np.pi * (1.5 + .5 * g)
            p = (bx + 13 * np.cos(a) * (.4 + .6 * g) + 2, by - 30 + 12 * g, zp + 6 - 3 * g)
        elif f < .8:
            g = (f - .3) / .5
            p = (bx + 15.5 + .8 * np.sin(g * np.pi), by - 18 + 50 * g, zp + 3 - .6 * g)
        else:
            g = (f - .8) / .2
            a = g * np.pi * 1.2
            p = (bx + 15.5 - 3.2 * np.sin(a), by + 32 + 4 * np.sin(a * .5), zp + 2.4 + 3.6 * (1 - np.cos(a)) * .5)
        pts.append(p)
    for k, p in enumerate(pts):
        r = 3.3 - 1.4 * k / 33
        E.esfera(p[0], p[1], p[2], r, r, r, PEL if k < 26 else PEL_OSC, sub=1, jit=0)

    # ---------------- cuello, collar y cabeza en alto
    tubo(E, (bx, by + 13, zp + 18), (bx, by + 20, zp + 30), 8.6, 7.0, PEL)
    E.esfera(bx, by + 20, zp + 26, 7.4, 5.4, 6.4, PEL_CL, sub=1, jit=0)            # garganta clara
    E.cilindro(bx, by + 19, 9.0, zp + 23.4, zp + 24.8, CARMESI, n=40)              # collar de terciopelo
    E.cilindro(bx, by + 19, 9.2, zp + 23.8, zp + 24.4, PLATA, n=40, tapa=False)
    for k in range(16):
        a = k * np.pi / 8
        E.esfera(bx + 9.25 * np.cos(a), by + 19 + 9.25 * np.sin(a), zp + 24.1, .42, col=VIT[k % len(VIT)], sub=0, em=1.4, jit=0)
    media_luna(E, bx, by + 28.4, zp + 17.6, 2.2, .55, PLATA, em=.7)                  # medalla de luna
    hx, hy, hz = bx, by + 22, zp + 36
    E.esfera(hx, hy, hz, 9.4, 8.6, 8.2, PEL, sub=1, jit=0)                        # cráneo redondo
    E.esfera(hx, hy - 1.6, hz + 3.6, 7.2, 6.0, 4.4, PEL_OSC, sub=1, jit=0)           # frente oscura
    for k in range(3):                                                             # rayas de la frente
        E.esfera(hx + (k - 1) * 1.8, hy + 3.2, hz + 5.0 - abs(k - 1) * .6, .45, 1.6, .4, '8a839c', sub=0, jit=0)
    for o in (-1, 1):
        E.esfera(hx + o * 5.8, hy + 3.4, hz - 2.6, 5.4, 4.8, 4.6, PEL_CL, sub=1, jit=0)   # mejillas anchas
        for k in range(3):                                                         # pelo de las mejillas
            E.esfera(hx + o * (9.4 + .4 * k), hy + 2 - k * 1.4, hz - 3.4 - k * .8, 1.3, 1.4, 2.0, PEL_CL, sub=1, jit=0)
    for o in (-1, 1):                                                              # hocico corto: dos almohadillas
        E.esfera(hx + o * 1.9, hy + 8.0, hz - 3.2, 2.4, 2.0, 1.9, PEL_CL, sub=1, jit=0)
    E.esfera(hx, hy + 7.4, hz - 5.3, 2.0, 1.8, 1.4, PEL_CL, sub=1, jit=0)             # barbilla
    E.esfera(hx, hy + 9.2, hz - 1.5, 1.15, .7, .85, ROSA, sub=1, jit=0)               # naricita
    E.esfera(hx, hy + 6.8, hz + .2, 1.2, 2.6, 1.0, PEL, sub=1, jit=0)                 # caña de la nariz
    for o in (-1, 1):
        E.esfera(hx + o * 3.8, hy + 6.7, hz + 1.3, 2.7, 1.1, 1.7, '262236', sub=1, jit=0)        # cuenca
        E.esfera(hx + o * 3.9, hy + 7.2, hz + 1.3, 2.3, .8, 1.45, OJO, sub=1, em=2.2, jit=0)   # ojo almendrado
        E.caja(hx + o * 3.9 - .2, hx + o * 3.9 + .2, hy + 7.85, hy + 8.05, hz + .1, hz + 2.5, '101018')   # pupila
        E.esfera(hx + o * 3.4, hy + 6.2, hz + 3.0, 2.6, 1.2, .7, PEL_OSC, sub=1, jit=0)            # párpado
        for w, (dz, dx) in enumerate(((.4, 0), (-.5, .6), (-1.3, 1.1))):                     # bigotes de plata
            for t in range(26):
                f = t / 25
                E.esfera(hx + o * (3.6 + 11 * f + dx), hy + 8.4 - 1.8 * f, hz - 3 + dz + (dz - .2) * f * 1.6,
                         .2, .2, .2, PLATA, sub=0, em=.5, jit=0)
    # orejas grandes en punta: dos torres
    for o in (-1, 1):
        for i in range(20):
            f = i / 19
            x, y, z = hx + o * (5.0 + 2.2 * f), hy - 1.8 - .4 * f, hz + 5 + 13 * f
            E.esfera(x, y, z, 5.4 * (1 - f) + .3, 2.6 * (1 - f) + .35, 1.5, PEL if f < .85 else PEL_OSC, sub=1, jit=0)
            if f < .82:
                E.esfera(x - o * .2, y + 1.9 * (1 - f) + .2, z, 3.6 * (1 - f) + .2, .8, 1.3, ROSA, sub=1, jit=0)
        for zz in (hz + 8, hz + 11.5):                                             # ventanas en la oreja
            f = (zz - hz - 5) / 13
            lanceta(E, hx + o * (5.0 + 2.2 * f), hy - 1.8 + 2.4 * (1 - f) + .3, zz, 1.6, .55, col=VIT[1], em=1.5)
        E.cilindro(hx + o * 7.2, hy - 2.2, .12, hz + 18, hz + 21.5, PLATA, n=6)
        E.caja(hx + o * 7.2 + .1, hx + o * 7.2 + .24, hy - 2.2, hy - .1, hz + 19.8, hz + 21.2, CARMESI)
        for k in range(5):                                                         # mechón en la punta
            E.cono(hx + o * 7.2 + (k - 2) * .25, hy - 2.2, .2, hz + 17.5, 1.6 + (2 - abs(k - 2)) * .4, PEL_OSC, n=4)
    # tiara de la Reina Aurelia con la media luna
    E.cilindro(hx, hy - 1, 5.6, hz + 6.0, hz + 6.9, PLATA, n=32, tapa=False)
    for k in range(12):
        a = k * np.pi / 6
        E.cono(hx + 5.5 * np.cos(a), hy - 1 + 5.5 * np.sin(a), .45, hz + 6.9, 1.4 + .9 * (k % 2), PLATA, n=4)
        E.esfera(hx + 5.6 * np.cos(a), hy - 1 + 5.6 * np.sin(a), hz + 6.45, .35, col=VIT[k % 3], sub=0, em=1.3, jit=0)
    media_luna(E, hx, hy + 3.6, hz + 7.2, 2.4, .6, 'f2f5ff', em=1.0)

    # ---------------- manta real a los costados
    for o in (-1, 1):
        xm = bx + o * 12.6
        E.esfera(xm, by - 3, zp + 12.5, .9, 20, 7.6, PLATA, sub=1, jit=0)
        E.esfera(xm + o * .25, by - 3, zp + 12.8, .8, 19, 6.8, CARMESI, sub=1, jit=0)
        media_luna(E, xm + o * .55, by - 3, zp + 9.2, 3.2, .7, PLATA, em=.8, eje='x')     # luna bordada
        for k in range(10):                                                     # estrellas bordadas
            a = k * np.pi / 5
            E.esfera(xm + o * .6, by - 3 + 6 * np.cos(a), zp + 12.5 + 6 * np.sin(a), .2, .5, .5, 'f2f5ff', sub=0, em=.8, jit=0)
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
    media_luna(E, fx, fy, zn + 50, 1.4, .4, 'f2f5ff', em=1.0)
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
    E.caja(bx - 3.6, bx + 3.6, dy + .4, dy + .8, zp + 8, zp + 8.7, PLATA)
    E.cono(bx, dy - .1, 4.2, zp + 10.5, 7, GP2, n=4)
    E.cilindro(bx, dy - .1, .12, zp + 17.3, zp + 19, PLATA, n=6)
    for o in (-1, 1):
        E.esfera(bx + o * 4.6, dy + 1, zp + 6, .6, col='cfe8ff', sub=0, em=2, jit=0)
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
        E.rotulo(hx, hy + 4, hz + 12, 'Tiara de la media luna', dx=-250, dy=-80)
        E.rotulo(hx + 9.7, hy - 3, hz + 25, 'Orejas-torre', dx=-120, dy=-170)
        E.rotulo(mx, my, zp + 88, 'Catedral de la Reina Aurelia en el lomo', dx=330, dy=30)
        E.rotulo(bx + 15.1, by - 14.3, zp + 31, 'Arbotantes', dx=300, dy=40)
        E.rotulo(bx, by + 32, zp + 26, 'Rosetón de vidrieras', dx=-330, dy=10)
        E.rotulo(bx, dy, zp + 8, 'Puerta del trono en el pecho', dx=-330, dy=40)
        E.rotulo(cx - 15, cy + 72, z0 + 16, 'Gatas de guardia', dx=-60, dy=190)
        E.rotulo(cx + 7.5, cy + 64, z0 + 36, 'Barbacana gótica', dx=200, dy=230)
        E.rotulo(cx, cy - 64, zp + 52, 'Torre del homenaje', dx=300, dy=110)
        E.rotulo(cx + 28, cy + 28, zp + 18, 'Alas del castillo', dx=360, dy=240)
    return hz + 32
