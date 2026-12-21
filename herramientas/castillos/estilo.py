"""Motor de planos de ciudades con el estilo actual del mundo de Feral Wars.
Terreno continuo con bordes suaves, parches de pasto, sombras de sol, sombra de contacto,
copas redondeadas y piezas de colores planos. Nada de cubos de 1 x 1.
Unidades: 1 = 1 unidad del mundo. x, y en el plano, z hacia arriba."""
import ctypes, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_so = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'librast.so')
if not os.path.exists(_so):
    # el rasterizador en C se compila la primera vez (solo hace falta para las imágenes de vista previa)
    import subprocess
    subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', _so, os.path.join(os.path.dirname(_so), 'rast.c'), '-lm'], check=True)
_lib = ctypes.CDLL(_so)
_fp = ctypes.POINTER(ctypes.c_float)
_ip = ctypes.POINTER(ctypes.c_int)


def hexa(h):
    if isinstance(h, (tuple, list, np.ndarray)):
        return np.array(h, np.float32)
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def aclarar(h, k):
    v = hexa(h)
    return v + (1 - v) * k if k > 0 else v * (1 + k)


# ---------------------------------------------------------------- mallas base
def _caja(x0, x1, y0, y1, z0, z1, fondo=False):
    p = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], np.float32)
    caras = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if fondo:
        caras.append((0, 3, 2, 1))
    t = []
    for a, b, c, d in caras:
        t += [[p[a], p[b], p[c]], [p[a], p[c], p[d]]]
    return np.array(t, np.float32)


def _girar(tris, cx, cy, ang):
    if ang == 0:
        return tris
    ca, sa = np.cos(ang), np.sin(ang)
    x, y = tris[..., 0] - cx, tris[..., 1] - cy
    out = tris.copy()
    out[..., 0] = cx + x * ca - y * sa
    out[..., 1] = cy + x * sa + y * ca
    return out


def _icosfera(sub=1):
    t = (1 + 5 ** .5) / 2
    v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
         [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]]
    v = [np.array(p, float) / np.linalg.norm(p) for p in v]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        cache, nf = {}, []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                m = v[a] + v[b]
                v.append(m / np.linalg.norm(m))
                cache[k] = len(v) - 1
            return cache[k]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    V = np.array(v, np.float32)
    return np.array([[V[a], V[b], V[c]] for a, b, c in f], np.float32)


_ICO = {0: _icosfera(0), 1: _icosfera(1)}


class Escena:
    def __init__(self, N, seed=1, res=0.5):
        self.N, self.r = N, res
        n = self.n = int(round(N / res))
        self.rng = np.random.default_rng(seed)
        i = (np.arange(n) + .5) * res
        self.X, self.Y = np.meshgrid(i, i, indexing='ij')
        self.alt = np.zeros((n, n), np.float32)
        self.col = np.zeros((n, n, 3), np.float32)
        self.lado = np.zeros((n, n, 3), np.float32)
        self.mat = np.zeros((n, n), np.int8)  # 0 tierra/piedra, 1 agua, 2 pasto, 3 losa
        self.ocup = np.zeros((n, n), bool)
        self.piezas, self.colores, self.brillo, self.mats = [], [], [], []
        self.etiquetas = []

    # ---------------- terreno
    def disco(self, cx, cy, r, rin=0):
        d = np.hypot(self.X - cx, self.Y - cy)
        return (d <= r) & (d >= rin)

    def rect(self, x0, x1, y0, y1):
        return (self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1)

    def suelo(self, m, h, col, lado=None, mat=0):
        self.alt[m] = h
        self.col[m] = hexa(col)
        self.lado[m] = hexa(lado if lado is not None else '7b6a58')
        self.mat[m] = mat

    def pintar(self, m, col):
        self.col[m] = hexa(col)

    def z(self, x, y):
        i = int(np.clip(x / self.r, 0, self.n - 1))
        j = int(np.clip(y / self.r, 0, self.n - 1))
        return float(self.alt[i, j])

    def ocupar(self, x0, x1, y0, y1):
        r = self.r
        self.ocup[max(int(x0 / r), 0):max(int(np.ceil(x1 / r)), 0), max(int(y0 / r), 0):max(int(np.ceil(y1 / r)), 0)] = True

    # ---------------- piezas
    def _add(self, tris, col, em=0.0, mat=5, jit=0.0):
        tris = np.asarray(tris, np.float32)
        k = len(tris)
        cc = np.repeat(hexa(col)[None], k, 0)
        if jit:
            cc = cc * (1 + self.rng.uniform(-jit, jit, (k, 1))).astype(np.float32)
        self.piezas.append(tris)
        self.colores.append(np.clip(cc, 0, 1))
        self.brillo.append(np.full(k, em, np.float32))
        self.mats.append(np.full(k, mat, np.int8))

    def caja(self, x0, x1, y0, y1, z0, z1, col, em=0.0, ang=0.0, ocupa=False):
        t = _girar(_caja(x0, x1, y0, y1, z0, z1), (x0 + x1) / 2, (y0 + y1) / 2, ang)
        self._add(t, col, em)
        if ocupa:
            self.ocupar(x0, x1, y0, y1)

    def cilindro(self, cx, cy, r, z0, z1, col, n=24, r2=None, em=0.0, tapa=True):
        r2 = r if r2 is None else r2
        a = np.linspace(0, 2 * np.pi, n + 1)[:, None]
        p0 = np.hstack([cx + r * np.cos(a), cy + r * np.sin(a), np.full_like(a, z0)])
        p1 = np.hstack([cx + r2 * np.cos(a), cy + r2 * np.sin(a), np.full_like(a, z1)])
        t = []
        for k in range(n):
            t += [[p0[k], p0[k + 1], p1[k + 1]], [p0[k], p1[k + 1], p1[k]]]
            if tapa and r2 > 0.01:
                t.append([[cx, cy, z1], p1[k], p1[k + 1]])
        self._add(t, col, em)

    def cono(self, cx, cy, r, z0, h, col, n=24, em=0.0):
        self.cilindro(cx, cy, r, z0, z0 + h, col, n=n, r2=0.0, em=em, tapa=False)
        self.cilindro(cx, cy, r, z0 - 0.25, z0, col, n=n, tapa=False)

    def esfera(self, cx, cy, cz, rx, ry=None, rz=None, col='ffffff', sub=1, em=0.0, jit=0.05, mat=5):
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        t = _ICO[sub] * np.array([rx, ry, rz], np.float32) + np.array([cx, cy, cz], np.float32)
        self._add(t, col, em, mat=mat, jit=jit)

    def anillo(self, cx, cy, r0, r1, z0, z1, col, n=128, huecos=(), em=0.0, almenas=None):
        """Muro curvo entre r0 y r1. huecos: ángulos (rad) y medio ancho en unidades."""
        a = np.linspace(0, 2 * np.pi, n + 1)
        for k in range(n):
            am = (a[k] + a[k + 1]) / 2
            salta = False
            for (ah, w) in huecos:
                dd = (am - ah + np.pi) % (2 * np.pi) - np.pi
                if abs(dd) * (r0 + r1) / 2 < w:
                    salta = True
            if salta:
                continue
            q = []
            for rr in (r0, r1):
                for aa in (a[k], a[k + 1]):
                    q.append((cx + rr * np.cos(aa), cy + rr * np.sin(aa)))
            (ix0, iy0), (ix1, iy1), (ox0, oy0), (ox1, oy1) = q
            P = lambda x, y, z: [x, y, z]
            t = [[P(ix0, iy0, z1), P(ix1, iy1, z1), P(ox1, oy1, z1)], [P(ix0, iy0, z1), P(ox1, oy1, z1), P(ox0, oy0, z1)],
                 [P(ox0, oy0, z0), P(ox1, oy1, z0), P(ox1, oy1, z1)], [P(ox0, oy0, z0), P(ox1, oy1, z1), P(ox0, oy0, z1)],
                 [P(ix0, iy0, z0), P(ix1, iy1, z0), P(ix1, iy1, z1)], [P(ix0, iy0, z0), P(ix1, iy1, z1), P(ix0, iy0, z1)]]
            self._add(t, col, em)
            if almenas is not None and k % 2 == 0:
                rm = (r0 + r1) / 2
                self.caja(cx + rm * np.cos(am) - .55, cx + rm * np.cos(am) + .55, cy + rm * np.sin(am) - .55,
                          cy + rm * np.sin(am) + .55, z1, z1 + 1.0, almenas, ang=am)

    def tejado(self, x0, x1, y0, y1, z, col, hastial, h=None, vuelo=0.7):
        """Tejado a dos aguas con alero, cumbrera sobre el lado largo."""
        w, d = x1 - x0, y1 - y0
        X0, X1, Y0, Y1 = x0 - vuelo, x1 + vuelo, y0 - vuelo, y1 + vuelo
        if w >= d:
            h = h or d * 0.5
            ym = (y0 + y1) / 2
            s1 = [[[X0, Y0, z], [X1, Y0, z], [X1, ym, z + h]], [[X0, Y0, z], [X1, ym, z + h], [X0, ym, z + h]]]
            s2 = [[[X0, Y1, z], [X0, ym, z + h], [X1, ym, z + h]], [[X0, Y1, z], [X1, ym, z + h], [X1, Y1, z]]]
            g = [[[x0, y0, z], [x0, y1, z], [x0, ym, z + h]], [[x1, y0, z], [x1, ym, z + h], [x1, y1, z]]]
        else:
            h = h or w * 0.5
            xm = (x0 + x1) / 2
            s1 = [[[X0, Y0, z], [xm, Y0, z + h], [xm, Y1, z + h]], [[X0, Y0, z], [xm, Y1, z + h], [X0, Y1, z]]]
            s2 = [[[X1, Y0, z], [X1, Y1, z], [xm, Y1, z + h]], [[X1, Y0, z], [xm, Y1, z + h], [xm, Y0, z + h]]]
            g = [[[x0, y0, z], [xm, y0, z + h], [x1, y0, z]], [[x0, y1, z], [x1, y1, z], [xm, y1, z + h]]]
        self._add(s1, col)
        self._add(s2, aclarar(col, -0.04))
        self._add(g, hastial)
        # canto del alero
        self.caja(X0, X1, Y0, Y1, z - 0.3, z, aclarar(col, -0.35)) if False else None
        return z + h

    # ---------------- piezas compuestas
    def casa(self, x0, y0, w, d, h, muro, techo, borde, ventana, z0=None, chimenea=None, puerta='4a3326'):
        z0 = self.z(x0 + w / 2, y0 + d / 2) if z0 is None else z0
        x1, y1 = x0 + w, y0 + d
        self.caja(x0, x1, y0, y1, z0 - 0.5, z0 + h, muro, ocupa=True)
        self.caja(x0 - .15, x1 + .15, y0 - .15, y1 + .15, z0 - 0.5, z0 + 0.7, aclarar(borde, -0.25))
        for xx in (x0, x1):
            for yy in (y0, y1):
                self.caja(xx - .3, xx + .3, yy - .3, yy + .3, z0, z0 + h, borde)
        self.caja(x0 - .2, x1 + .2, y0 - .2, y1 + .2, z0 + h - .5, z0 + h, borde)
        # ventanas encendidas en las cuatro caras
        for zz in np.arange(z0 + 1.8, z0 + h - 1.2, 3.0):
            for xx in np.arange(x0 + 1.6, x1 - 1.0, 2.6):
                for yy in (y0 - .06, y1 + .06):
                    self.caja(xx - .45, xx + .45, yy - .05, yy + .05, zz, zz + 1.1, ventana, em=0.9)
            for yy in np.arange(y0 + 1.6, y1 - 1.0, 2.6):
                for xx in (x0 - .06, x1 + .06):
                    self.caja(xx - .05, xx + .05, yy - .45, yy + .45, zz, zz + 1.1, ventana, em=0.9)
        xm = x0 + w / 2
        self.caja(xm - .7, xm + .7, y1 - .02, y1 + .12, z0, z0 + 1.9, puerta)
        top = self.tejado(x0, x1, y0, y1, z0 + h, techo, muro, h=min(w, d) * 0.42)
        if chimenea:
            self.caja(x0 + 1, x0 + 2.2, y0 + 1, y0 + 2.2, z0 + h, top + 1.2, '5a4f4a')
            self.caja(x0 + 1, x0 + 2.2, y0 + 1, y0 + 2.2, top + 1.2, top + 1.6, chimenea, em=1.2)
        return top

    def torre(self, cx, cy, r, h, muro, techo, punta=None, z0=None, almenas=None, n=24):
        z0 = self.z(cx, cy) if z0 is None else z0
        self.cilindro(cx, cy, r, z0 - .5, z0 + h, muro, n=n)
        self.cilindro(cx, cy, r + .25, z0 + h - .6, z0 + h, aclarar(muro, -0.15), n=n)
        self.ocupar(cx - r, cx + r, cy - r, cy + r)
        for k in range(4):
            a = k * np.pi / 2 + 0.4
            zz = z0 + h * 0.55
            self.caja(cx + (r + .05) * np.cos(a) - .4, cx + (r + .05) * np.cos(a) + .4,
                      cy + (r + .05) * np.sin(a) - .4, cy + (r + .05) * np.sin(a) + .4, zz, zz + 1.3, 'ffd27a', em=0.9)
        if almenas is not None:
            self.anillo(cx, cy, r - .6, r + .3, z0 + h, z0 + h + .6, almenas, n=n, almenas=almenas)
        top = z0 + h
        if techo is not None:
            hh = r * 1.7 + 1
            self.cono(cx, cy, r + .9, z0 + h, hh, techo, n=n)
            top = z0 + h + hh
            if punta is not None:
                self.cilindro(cx, cy, .12, top - .3, top + 2.2, '5a4f4a', n=6)
                self.caja(cx + .1, cx + .2, cy - .02, cy + 1.3, top + 1.2, top + 2.1, punta)
        return top

    def arbol(self, x, y, tam=1.0, hoja=None, tronco='6b4a32', z0=None):
        verdes = ['3f8f46', '4f9c46', '2f7440', '5aa84a']
        hoja = hoja or verdes[self.rng.integers(len(verdes))]
        z0 = self.z(x, y) if z0 is None else z0
        h = 2.2 + 1.6 * tam
        self.cilindro(x, y, .32 + .12 * tam, z0, z0 + h + 1, tronco, n=7, r2=.22)
        r = 1.5 + 1.1 * tam
        self.esfera(x, y, z0 + h + r * .55, r, r, r * .8, hoja, jit=0.06, mat=6)
        for k in range(3):
            a = self.rng.uniform(0, 2 * np.pi)
            rr = r * self.rng.uniform(.55, .72)
            self.esfera(x + r * .55 * np.cos(a), y + r * .55 * np.sin(a), z0 + h + r * .4 + self.rng.uniform(0, r * .5),
                        rr, rr, rr * .85, aclarar(hoja, self.rng.uniform(-.08, .1)), jit=0.06, mat=6)
        self.esfera(x - r * .15, y - r * .15, z0 + h + r * 1.05, r * .55, r * .55, r * .45, aclarar(hoja, .18), jit=.05, mat=6)
        self.ocupar(x - 1, x + 1, y - 1, y + 1)

    def arbusto(self, x, y, k=1.0, col='4f9c46', z0=None):
        z0 = self.z(x, y) if z0 is None else z0
        self.esfera(x, y, z0 + .4 * k, 1.1 * k, 1.0 * k, .8 * k, col, sub=1, jit=.08, mat=6)

    def farol(self, x, y, luz, poste):
        z0 = self.z(x, y)
        self.cilindro(x, y, .14, z0, z0 + 3.4, poste, n=6)
        self.esfera(x, y, z0 + 3.7, .42, col=luz, sub=0, em=1.6, jit=0)

    def gente(self, m, n, colores, piel='f2e2c8'):
        libre = m & ~self.ocup
        xs, ys = np.nonzero(libre)
        if len(xs) == 0:
            return
        sel = self.rng.choice(len(xs), size=min(n, len(xs)), replace=False)
        for i in sel:
            x, y = (xs[i] + .5) * self.r, (ys[i] + .5) * self.r
            z0 = float(self.alt[xs[i], ys[i]])
            col = colores[self.rng.integers(len(colores))]
            self.cilindro(x, y, .36, z0, z0 + 1.15, col, n=6, r2=.28)
            self.esfera(x, y, z0 + 1.5, .36, col=piel, sub=0, jit=0)
            self.ocup[max(xs[i] - 1, 0):xs[i] + 2, max(ys[i] - 1, 0):ys[i] + 2] = True

    def rotulo(self, x, y, z, texto, dx=0, dy=0):
        self.etiquetas.append((x, y, z, texto, dx, dy))

    # ---------------- terreno a malla
    def _malla_suelo(self):
        n, r = self.n, self.r
        a = np.pad(self.alt, 1, mode='edge')
        # altura de cada esquina = promedio de las cuatro celdas que la tocan: bordes suaves
        esq = (a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]) / 4
        # el agua queda plana
        agua = np.pad(self.mat == 1, 1, mode='edge')
        ea = agua[:-1, :-1] & agua[1:, :-1] & agua[:-1, 1:] & agua[1:, 1:]
        esq = np.where(ea, (a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]) / 4, esq)
        gx = np.arange(n + 1) * r
        GX, GY = np.meshgrid(gx, gx, indexing='ij')
        P = np.stack([GX, GY, esq], -1).astype(np.float32)
        p00, p10, p01, p11 = P[:-1, :-1], P[1:, :-1], P[:-1, 1:], P[1:, 1:]
        t1 = np.stack([p00, p10, p11], -2).reshape(-1, 3, 3)
        t2 = np.stack([p00, p11, p01], -2).reshape(-1, 3, 3)
        tris = np.concatenate([t1, t2])
        col = np.concatenate([self.col.reshape(-1, 3)] * 2)
        lado = np.concatenate([self.lado.reshape(-1, 3)] * 2)
        mat = np.concatenate([self.mat.reshape(-1)] * 2)
        return tris, col, lado, mat


# ---------------------------------------------------------------- ruido
def _hash(ix, iy, s=0):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 2654435761) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def _ruido(x, y, s=0):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, s), _hash(ix + 1, iy, s)
    c, d = _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _desenfoque(a, rad):
    """Desenfoque de caja separable, tres pasadas (casi gaussiano)."""
    out = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            k = 2 * rad + 1
            pad = [(0, 0), (0, 0)]
            pad[ax] = (rad + 1, rad)
            p = np.pad(out, pad, mode='edge')
            cs = np.cumsum(p, axis=ax, dtype=np.float64)
            if ax == 0:
                out = ((cs[k:] - cs[:-k]) / k).astype(np.float32)
            else:
                out = ((cs[:, k:] - cs[:, :-k]) / k).astype(np.float32)
    return out


def _rast(sx, sy, sz, wp, W, H, con_pos=True):
    T = len(sx) // 3
    zb = np.full(W * H, -1e9, np.float32)
    tid = np.full(W * H, -1, np.int32)
    pos = np.zeros(W * H * 3, np.float32) if con_pos else None
    f = lambda a: np.ascontiguousarray(a, np.float32)
    sx, sy, sz, wp = f(sx), f(sy), f(sz), f(wp)
    _lib.rasterizar(ctypes.c_int(T), sx.ctypes.data_as(_fp), sy.ctypes.data_as(_fp), sz.ctypes.data_as(_fp),
                    wp.ctypes.data_as(_fp), ctypes.c_int(W), ctypes.c_int(H), zb.ctypes.data_as(_fp),
                    tid.ctypes.data_as(_ip), pos.ctypes.data_as(_fp) if con_pos else None)
    return zb.reshape(H, W), tid.reshape(H, W), (pos.reshape(H, W, 3) if con_pos else None)


LUZ = dict(cielo=[0.60, 0.70, 0.86], rebote=[0.58, 0.52, 0.42], sol=[1.08, 1.0, 0.88], k_sol=0.82, k_amb=0.52,
           aire=[.78, .86, .96])
SOL = np.array([0.42, -0.36, 0.83], np.float32)
SOL /= np.linalg.norm(SOL)


def render(esc, s=7, ss=2):
    gt, gc, gl, gm = esc._malla_suelo()
    ot = np.concatenate(esc.piezas)
    oc = np.concatenate(esc.colores)
    tris = np.concatenate([gt, ot])
    col = np.concatenate([gc, oc]).astype(np.float32)
    lado = np.concatenate([gl, oc]).astype(np.float32)
    em = np.concatenate([np.zeros(len(gt), np.float32), np.concatenate(esc.brillo)])
    mat = np.concatenate([gm, np.concatenate(esc.mats)])
    T = len(tris)
    # normales planas, giradas hacia la cámara
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    vista = np.array([1, 1, 1], np.float32) / 3 ** .5
    nrm[(nrm @ vista) < 0] *= -1

    S = s * ss
    a, b, c = 0.8660254 * S, 0.5 * S, 1.0 * S
    N = esc.N
    zmax = float(tris[..., 2].max()) + 2
    W = int(2 * N * a) + 8
    H = int(2 * N * b + zmax * c) + 8
    ox, oy = N * a + 4, zmax * c + 4
    x, y, z = tris[..., 0], tris[..., 1], tris[..., 2]
    sx = (ox + (x - y) * a).reshape(-1)
    sy = (oy + (x + y) * b - z * c).reshape(-1)
    sz = (x + y + z).reshape(-1)
    zb, tid, pos = _rast(sx, sy, sz, tris.reshape(-1), W, H)
    vis = tid >= 0
    print('triángulos', T, 'lienzo', W, H)

    # ---- mapa de sombras desde el sol
    u = np.cross(SOL, [0, 0, 1]).astype(np.float32)
    u /= np.linalg.norm(u)
    v = np.cross(u, SOL).astype(np.float32)
    sres = 0.16
    pu, pv, pd = tris @ u, tris @ v, tris @ SOL
    u0, v0 = pu.min() - 2, pv.min() - 2
    SW, SH = int((pu.max() - u0) / sres) + 4, int((pv.max() - v0) / sres) + 4
    szb, _, _ = _rast(((pu - u0) / sres).reshape(-1), ((pv - v0) / sres).reshape(-1), pd.reshape(-1),
                      tris.reshape(-1), SW, SH, con_pos=False)
    P = pos[vis]
    qu = (P @ u - u0) / sres
    qv = (P @ v - v0) / sres
    qd = P @ SOL
    luz = np.zeros(len(P), np.float32)
    off = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    for du, dv in off:
        iu = np.clip((qu + du * .9).astype(int), 0, SW - 1)
        iv = np.clip((qv + dv * .9).astype(int), 0, SH - 1)
        luz += (qd >= szb[iv, iu] - 0.22)
    luz /= len(off)

    t = tid[vis]
    n = nrm[t]
    m = mat[t]
    alb = col[t].copy()
    empinado = (n[:, 2] < 0.55) & (m <= 3)
    alb[empinado] = lado[t][empinado]
    wx, wy = P[:, 0], P[:, 1]
    # pasto: ondas suaves y parches de 3 x 3 como el shader del mundo
    g = (m == 2) & ~empinado
    if g.any():
        px, py = wx[g], wy[g]
        onda = np.sin(px * .16 + py * .21) * np.sin(-px * .32 + py * .13)
        rn = _ruido(px / 9, py / 9, 3) - .5
        celda_x, celda_y = np.floor(px / 3), np.floor(py / 3)
        hsh = _hash(celda_x, celda_y, 7)
        lx, ly = px / 3 - celda_x - .5, py / 3 - celda_y - .5
        dd = np.maximum(np.abs(lx), np.abs(ly))
        parche = (hsh < .16) * np.clip((0.42 - dd) / 0.05, 0, 1)
        k = 1 + 0.05 * onda + 0.16 * rn
        alb[g] = alb[g] * k[:, None] + np.array([0.083, 0.069, 0.006]) * (parche * 0.9)[:, None]
        flor = (_hash(np.floor(px * 1.3), np.floor(py * 1.3), 11) < 0.006)
        alb[g] = np.where(flor[:, None], np.array([1.0, .93, .72]), alb[g])
    # losas: piedras irregulares con juntas suaves
    l = (m == 3) & ~empinado
    if l.any():
        px, py = wx[l], wy[l]
        jx, jy = px / 1.5 + .5 * (np.floor(py / 1.5) % 2), py / 1.5
        hs = _hash(np.floor(jx), np.floor(jy), 5)
        fx, fy = jx - np.floor(jx), jy - np.floor(jy)
        junta = np.clip(1 - np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) / 0.06, 0, 1)
        alb[l] *= (0.95 + 0.09 * hs - 0.07 * junta)[:, None]
        alb[l] *= (1 + 0.06 * (_ruido(px / 7, py / 7, 2) - .5))[:, None]
    # tierra
    tt = (m == 0) & ~empinado
    if tt.any():
        alb[tt] *= (1 + 0.12 * (_ruido(wx[tt] / 4, wy[tt] / 4, 9) - .5))[:, None]
    # agua: reflejo del cielo y ondas
    w = m == 1
    if w.any():
        px, py = wx[w], wy[w]
        on = _ruido(px / 2.5 + py / 6, py / 2.5, 4)
        alb[w] = alb[w] * (0.92 + 0.12 * on)[:, None] + np.array([.12, .16, .18]) * np.clip((on - .7) * 4, 0, 1)[:, None]
    # copas: más claras arriba, como luz que atraviesa
    f = m == 6
    if f.any():
        alb[f] *= (1 + 0.12 * n[f, 2])[:, None]

    nd = np.clip(n @ SOL, 0, 1)
    sombra = luz * nd
    cielo = np.array(LUZ['cielo'], np.float32)
    rebote = np.array(LUZ['rebote'], np.float32)
    sol = np.array(LUZ['sol'], np.float32)
    amb = cielo[None] * (0.5 + 0.5 * n[:, 2:3]) + rebote[None] * (0.5 - 0.5 * n[:, 2:3])
    luzc = sol[None] * sombra[:, None] * LUZ['k_sol'] + amb * LUZ['k_amb']
    if w.any():
        luzc[w] = 0.55 + 0.45 * luz[w, None]
    colr = alb * luzc
    e = em[t]
    colr = np.where(e[:, None] > 0, alb * (0.9 + 0.35 * e[:, None]), colr)

    img = np.zeros((H, W, 3), np.float32)
    img[vis] = colr
    # sombra de contacto (oclusión en pantalla)
    D = np.where(vis, zb, np.nan)
    base = np.nanmin(D) if np.isfinite(np.nanmin(D)) else 0
    D = np.where(vis, zb, base).astype(np.float32)
    ao = np.ones_like(D)
    for rad, k in ((3 * ss, 0.10), (10 * ss, 0.045)):
        Db = _desenfoque(D, rad)
        ao -= np.clip(Db - D, 0, 6) * k
    ao = np.clip(ao, 0.55, 1)
    img *= ao[..., None]
    # contorno muy suave donde salta la profundidad
    dz = np.zeros_like(D)
    dz[1:, :] = np.maximum(dz[1:, :], np.abs(D[1:, :] - D[:-1, :]))
    dz[:, 1:] = np.maximum(dz[:, 1:], np.abs(D[:, 1:] - D[:, :-1]))
    borde = np.clip((dz - 1.2) / 3, 0, 1) * 0.16
    img *= (1 - borde)[..., None]
    # aire: lo de atrás se aclara un poco hacia el cielo
    lejos = np.clip((D.max() - D) / (D.max() - base + 1e-6), 0, 1)
    img = img * (1 - 0.12 * lejos[..., None]) + np.array(LUZ['aire']) * (0.12 * lejos[..., None])
    # gradación suave
    img = np.clip(img, 0, 1) ** 0.95
    rgb = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    alfa = (vis * 255).astype(np.uint8)
    full = Image.fromarray(np.dstack([rgb, alfa]), 'RGBA')
    gl = np.zeros((H, W, 3), np.float32)
    ge = np.where(e > 0, 1.0, 0.0)
    gl[vis] = colr * ge[:, None]
    glow = Image.fromarray(np.dstack([(np.clip(gl, 0, 1) * 255).astype(np.uint8), (vis & (gl.sum(-1) > 0)).astype(np.uint8) * 255]), 'RGBA')
    Wf, Hf = W // ss, H // ss
    full = full.resize((Wf, Hf), Image.LANCZOS)
    glow = glow.resize((Wf, Hf), Image.LANCZOS)
    a1, b1, c1 = 0.8660254 * s, 0.5 * s, 1.0 * s

    def Pf(x, y, z):
        return ((ox + (x - y) * a) / ss, (oy + (x + y) * b - z * c) / ss)
    return full, glow, Pf


def _nubes(W, H, rng):
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(0.05, 0.75) * H
        k = rng.uniform(.6, 1.4)
        for _ in range(7):
            rx, ry = rng.uniform(60, 140) * k, rng.uniform(35, 70) * k
            xx, yy = x + rng.uniform(-150, 150) * k, y + rng.uniform(-30, 20) * k
            d.ellipse([xx - rx, yy - ry, xx + rx, yy + ry], fill=(255, 255, 255, 85))
    return capa.filter(ImageFilter.GaussianBlur(26))


def lamina(esc, titulo, subtitulo, notas, cielo_a, cielo_b, salida, s=7, ss=2, acento=(255, 220, 140)):
    img, glow, P0 = render(esc, s, ss)
    bb = img.getbbox()
    img, glow = img.crop(bb), glow.crop(bb)
    P = lambda x, y, z: (P0(x, y, z)[0] - bb[0], P0(x, y, z)[1] - bb[1])
    W, H = img.size
    margen_sup, margen_inf = 290, 230
    lienzo = Image.new('RGBA', (W + 160, H + margen_sup + margen_inf))
    LW, LH = lienzo.size
    yy = np.linspace(0, 1, LH)[:, None, None]
    ca, cb = np.array(cielo_a, float), np.array(cielo_b, float)
    arr = (ca * (1 - yy) + cb * yy) * np.ones((1, LW, 1))
    lienzo = Image.fromarray(arr.astype(np.uint8), 'RGB').convert('RGBA')
    lienzo.alpha_composite(_nubes(LW, LH, np.random.default_rng(5)))
    ox, oy = 80, margen_sup
    sombra = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    alpha = img.split()[3].point(lambda v: 70 if v > 20 else 0)
    sombra.paste((20, 30, 50, 255), (ox + 10, oy + 26), alpha)
    lienzo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    lienzo.alpha_composite(img, (ox, oy))
    g2 = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    g2.alpha_composite(glow, (ox, oy))
    bl = g2.filter(ImageFilter.GaussianBlur(6))
    lienzo = Image.alpha_composite(lienzo, Image.blend(Image.new('RGBA', lienzo.size, (0, 0, 0, 0)), bl, 0.55))
    d = ImageDraw.Draw(lienzo)
    F = '/usr/share/fonts/truetype/dejavu/'
    ft = ImageFont.truetype(F + 'DejaVuSerif-Bold.ttf', 78)
    fs = ImageFont.truetype(F + 'DejaVuSans.ttf', 34)
    fe = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 30)
    fn = ImageFont.truetype(F + 'DejaVuSans.ttf', 30)
    oscuro = (24, 28, 44)
    d.text((LW // 2, 70), titulo, font=ft, fill=acento, anchor='mm', stroke_width=4, stroke_fill=oscuro)
    tb = d.textbbox((LW // 2, 140), subtitulo, font=fs, anchor='mm')
    d.rounded_rectangle([tb[0] - 22, tb[1] - 12, tb[2] + 22, tb[3] + 12], radius=16, fill=(24, 28, 44, 200))
    d.text((LW // 2, 140), subtitulo, font=fs, fill=(250, 248, 240), anchor='mm')
    for (x, y, z, texto, dx, dy) in esc.etiquetas:
        px, py = P(x, y, z)
        px, py = px + ox, py + oy
        tx, ty = px + dx, py - 70 + dy
        d.line([(px, py), (tx, ty + 18)], fill=(255, 255, 255, 235), width=3)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=acento + (255,), outline=oscuro, width=2)
        tb = d.textbbox((tx, ty), texto, font=fe, anchor='mb')
        d.rounded_rectangle([tb[0] - 14, tb[1] - 10, tb[2] + 14, tb[3] + 10], radius=12, fill=(24, 28, 44, 225),
                            outline=acento + (255,), width=2)
        d.text((tx, ty), texto, font=fe, fill=(255, 255, 255), anchor='mb')
    y0 = LH - margen_inf + 40
    anchos = [d.textlength(nn, font=fn) for nn in notas]
    pw = max(anchos) + 60
    panel = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([LW / 2 - pw / 2, y0 - 34, LW / 2 + pw / 2, y0 + 46 * (len(notas) - 1) + 34],
                                           radius=20, fill=(24, 28, 44, 200))
    lienzo.alpha_composite(panel)
    d = ImageDraw.Draw(lienzo)
    for i, nn in enumerate(notas):
        d.text((LW // 2, y0 + i * 46), nn, font=fn, fill=(250, 248, 240), anchor='mm')
    lienzo.convert('RGB').save(salida, optimize=True)
    return lienzo.size
