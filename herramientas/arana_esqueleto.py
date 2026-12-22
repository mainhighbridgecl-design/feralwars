"""Esqueleto de la araña: convierte "adónde va el cuerpo y dónde pisa cada pata" en las pistas de las 24 piezas de patas y del
cuerpo. Lo usa arana_movimiento.py, donde está la actuación de las 25 acciones.

Por qué: en la Voltiaraña V2 las patas iban pegadas al cuerpo (en el salto subían las ocho congeladas, como una estatua) y
los tramos se ESTIRABAN como goma en vez de doblarse. Acá:

  - los huesos tienen largo fijo; la pata llega al pie doblando rodilla y tobillo JUNTOS (como la araña de verdad, que los
    estira con presión) y siempre queda armada: el final de un tramo es el comienzo del otro;
  - el pie que pisa está CLAVADO al piso (el cuerpo se mueve encima); solo se mueve si da un paso o si va por el aire;
  - lo que va por el aire se define respecto del cuerpo y despega y aterriza con la velocidad que corresponde, sin tirones;
  - el abdomen cuelga de la cintura (el pedicelo) y es un resorte con peso: se atrasa, se pasa y se acomoda solo; la cabeza
    igual pero más firme;
  - el cuerpo se puede apoyar en el piso con su forma real (para caer, rodar y quedar de espaldas).

Ejes: la araña mira a +Z, +Y arriba. Giros en grados: (cabeceo, rumbo, ladeo) = (X, Y, Z); cabeceo > 0 baja la nariz,
rumbo > 0 gira hacia +X (el lado D), ladeo > 0 levanta el lado D. Patas pares = lado D (+X), de adelante hacia atrás 0, 2, 4, 6.
"""
import math
import numpy as np

FPS = 60
ALTO = 0.16                                                    # altura del tórax parada
CINTURA = np.array([0.0, 0.035, -0.105])                       # el pedicelo, en medidas del tórax
AFUERA = 0.25                                                  # cuánto tira la rodilla hacia afuera


# ---------------------------------------------------------------------------- curvas
def curva(t, claves):
    """Curva suave por claves (t, valor) o (t, valor, velocidad). Sin velocidad: la elige sola sin pasarse (PCHIP) y
    en las puntas y en los máximos queda quieta. Con velocidad 0 frena ahí. valor puede ser un vector."""
    T = np.array([k[0] for k in claves], float)
    V = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in claves])
    n = len(T)
    if n == 1:
        r = np.repeat(V, len(t), 0)
        return r[:, 0] if r.shape[1] == 1 else r
    h = np.diff(T)
    assert (h > 0).all(), claves
    D = np.diff(V, axis=0) / h[:, None]
    M = np.zeros_like(V)
    for i in range(1, n - 1):
        a, b = D[i - 1], D[i]
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = a * b > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            m = (w1 + w2) / (w1 / a + w2 / b)
        M[i] = np.where(ok, m, 0.0)
    for i, k in enumerate(claves):
        if len(k) > 2 and k[2] is not None:
            M[i] = k[2]
    j = np.clip(np.searchsorted(T, t, side="right") - 1, 0, n - 2)
    u = np.clip((t - T[j]) / h[j], 0, 1)[:, None]
    hh = h[j][:, None]
    r = (V[j] * (1 + 2 * u) * (1 - u) ** 2 + M[j] * hh * u * (1 - u) ** 2 + V[j + 1] * u * u * (3 - 2 * u)
         + M[j + 1] * hh * u * u * (u - 1))
    return r[:, 0] if r.shape[1] == 1 else r


def _spline(T, P, m0, m1, t):
    """Spline cúbica con aceleración continua por los puntos P en los tiempos T y velocidades m0 y m1 en las puntas."""
    n = len(T)
    h = np.diff(T)
    A = np.zeros((n, n))
    B = np.zeros((n, P.shape[1]))
    A[0, 0] = A[-1, -1] = 1
    B[0], B[-1] = m0, m1
    for i in range(1, n - 1):
        A[i, i - 1], A[i, i], A[i, i + 1] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        B[i] = 3 * (h[i] * (P[i] - P[i - 1]) / h[i - 1] + h[i - 1] * (P[i + 1] - P[i]) / h[i])
    M = np.linalg.solve(A, B)
    j = np.clip(np.searchsorted(T, t, side="right") - 1, 0, n - 2)
    u = np.clip((t - T[j]) / h[j], 0, 1)[:, None]
    hh = h[j][:, None]
    return (P[j] * (1 + 2 * u) * (1 - u) ** 2 + M[j] * hh * u * (1 - u) ** 2 + P[j + 1] * u * u * (3 - 2 * u)
            + M[j + 1] * hh * u * u * (u - 1))


def paso_suave(u):
    u = np.clip(u, 0, 1)
    return u * u * u * (10 - 15 * u + 6 * u * u)


# ---------------------------------------------------------------------------- giros
def _rx(a):
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    return np.stack([o, z, z, z, c, -s, z, s, c], -1).reshape(a.shape + (3, 3))


def _ry(a):
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    return np.stack([c, z, s, z, o, z, -s, z, c], -1).reshape(a.shape + (3, 3))


def _rz(a):
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    return np.stack([c, -s, z, s, c, z, z, z, o], -1).reshape(a.shape + (3, 3))


def matriz(g):
    """(cabeceo, rumbo, ladeo) en grados -> matrices."""
    g = np.radians(np.asarray(g, float))
    return _ry(g[..., 1]) @ _rx(g[..., 0]) @ _rz(g[..., 2])


def cuaternio(R):
    """Matrices (n, 3, 3) -> cuaterniones (x, y, z, w) sin cambios de signo de un cuadro al otro."""
    m = R
    tr = m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]
    c = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2],
                  1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + tr], 1)
    k = c.argmax(1)
    q = np.zeros((len(m), 4))
    s = np.sqrt(np.maximum(c[np.arange(len(m)), k], 1e-12)) * 2
    a, b, d = m[:, 2, 1] - m[:, 1, 2], m[:, 0, 2] - m[:, 2, 0], m[:, 1, 0] - m[:, 0, 1]
    e, f, g = m[:, 0, 1] + m[:, 1, 0], m[:, 0, 2] + m[:, 2, 0], m[:, 1, 2] + m[:, 2, 1]
    tabla = {0: (s / 4, e / s, f / s, a / s), 1: (e / s, s / 4, g / s, b / s), 2: (f / s, g / s, s / 4, d / s),
             3: (a / s, b / s, d / s, s / 4)}
    for kk, fila in tabla.items():
        sel = k == kk
        q[sel] = np.stack(fila, 1)[sel]
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    return q


def _de_cuaternio(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _n(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _dot(a, b):
    return (a * b).sum(-1, keepdims=True)


# ---------------------------------------------------------------------------- medidas de la araña
class Medidas:
    """Lo que hace falta del .glb: caderas, largos y pose de las patas en reposo, y la forma del cuerpo."""

    def __init__(self, g, datos):
        N = g["nodes"]
        self.ix = ix = {n["name"]: i for i, n in enumerate(N)}
        idle = next(a for a in g["animations"] if a["name"] == "Idle_loop")

        def de(nm, camino):
            for c in idle["channels"]:
                if c["target"]["node"] == ix[nm] and c["target"]["path"] == camino:
                    return np.asarray(datos[idle["samplers"][c["sampler"]]["output"]][0], float)

        self.cadera, self.largo, self.esc, self.casa0 = [], [], [], []
        P, R = [], []
        for i in range(8):
            p = [de("Pata%d_%d" % (i, k), "translation") for k in range(3)]
            r = [_de_cuaternio(de("Pata%d_%d" % (i, k), "rotation")) for k in range(3)]
            e = [de("Pata%d_%d" % (i, k), "scale") for k in range(3)]
            pie = p[2] + r[2] @ np.array([0, 0.2 * e[2][1], 0])
            pie[1] = 0.0
            P.append(p + [pie])
            R.append(r)
            self.esc.append(e)
            self.cadera.append(p[0] - np.array([0, ALTO, 0]))
            self.largo.append([np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1]), np.linalg.norm(pie - p[2])])
            self.casa0.append(pie)
        self.cadera, self.largo, self.casa0 = map(np.array, (self.cadera, self.largo, self.casa0))
        self.doblez, self.rumbo, self.tuerce, self.rollo = [], [], [], []
        Y = np.array([0, 1.0, 0])
        for i in range(8):
            p = np.array(P[i])
            d = [_n(p[k + 1] - p[k]) for k in range(3)]
            b1, b2 = (math.acos(np.clip(d[k] @ d[k + 1], -1, 1)) for k in (0, 1))
            self.doblez.append((b1, b2))
            az = _n((p[3] - p[0]) * [1, 0, 1])
            self.rumbo.append(az)
            tn = np.cross(Y, az)
            e = _n(p[3] - p[0])
            q = _n((p[1] - p[0]) - e * ((p[1] - p[0]) @ e))    # hacia dónde sobresale la rodilla
            base = Y + AFUERA * az
            base = base - e * (base @ e)
            self.tuerce.append(float((q @ tn) / max(q @ _n(base), 0.2) * np.linalg.norm(base)))
        self.doblez, self.rumbo = np.array(self.doblez), np.array(self.rumbo)
        for i in range(8):                                     # el giro de cada tramo sobre sí mismo, como en el original
            pts, ejes = self.pata(i, self.cadera[i][None] + [0, ALTO, 0], self.casa0[i][None], np.eye(3)[None],
                                  np.ones(1), np.full(1, AFUERA))
            fila = []
            for k in range(3):
                x0, y0, z0 = ejes[k][0].T
                x = R[i][k][:, 0]
                fila.append(math.atan2(x @ z0, x @ x0))
            self.rollo.append(fila)
        # forma del cuerpo para apoyarlo en el piso
        self.forma = {}
        for nm in ("Torax", "Abdomen", "Cabeza", "QueliceroD", "QueliceroI"):
            V = np.concatenate([datos[p["attributes"]["POSITION"]] for p in g["meshes"][N[ix[nm]]["mesh"]]["primitives"]])
            V = np.unique(V.round(3), axis=0).astype(float)
            dirs = _n(np.random.default_rng(3).normal(size=(500, 3)))
            self.forma[nm] = V[np.unique((V @ dirs.T).argmax(0))]
        self.t0 = {nm: np.array(N[ix[nm]].get("translation", [0, 0, 0]), float) for nm in self.forma}
        self.esc_cab = np.array(N[ix["Cabeza"]].get("scale", [1, 1, 1]), float)

    def alcance(self, i):
        return self.largo[i].sum()

    def pata(self, i, H, F, Rc, kap, afuera, mundo=0.3):
        """Pone la pata i: cadera H, pie F, giro del cuerpo Rc. Devuelve los 4 puntos y la matriz de cada tramo."""
        L0, L1, L2 = self.largo[i]
        b1, b2 = self.doblez[i]
        d = F - H
        D = np.linalg.norm(d, axis=1)
        self.estira = D / self.alcance(i)
        D = np.clip(D, 0.05, self.alcance(i) * 0.998)
        e = _n(d)
        mundo = np.broadcast_to(mundo, D.shape)[:, None]       # cuánto "arriba" es el del mundo y cuánto el del cuerpo
        U = _n(mundo * np.array([0, 1.0, 0]) + (1 - mundo) * Rc[:, :, 1])
        az = Rc @ self.rumbo[i]
        polo = U + afuera[:, None] * az + (self.tuerce[i] if self.rollo is not None else 0.0) * np.cross(U, az)
        q = _n(polo - e * _dot(polo, e))

        def cadena(s):
            t1 = -s * b1
            t2 = t1 - np.minimum(s * b2 * kap, 2.5)
            return (L0 + L1 * np.cos(t1) + L2 * np.cos(t2), L1 * np.sin(t1) + L2 * np.sin(t2), t1, t2)

        lo, hi = np.zeros_like(D), np.full_like(D, 2.9 / b1)
        for _ in range(42):                                    # cuánto dobla para que el largo dé justo
            m = (lo + hi) / 2
            x, y, *_ = cadena(m)
            corta = np.hypot(x, y) < D
            hi, lo = np.where(corta, m, hi), np.where(corta, lo, m)
        x, y, t1, t2 = cadena((lo + hi) / 2)
        fi = np.arctan2(y, x)
        dirs = [np.cos(a)[:, None] * e + np.sin(a)[:, None] * q for a in (-fi, t1 - fi, t2 - fi)]
        pts = [H]
        for k, L in enumerate((L0, L1, L2)):
            pts.append(pts[-1] + dirs[k] * L)
        nor = np.cross(e, q)
        ejes = []
        for k in range(3):
            y_ = dirs[k]
            x_ = np.cross(y_, nor)
            z_ = nor
            if self.rollo is not None and len(self.rollo) == 8:
                a = self.rollo[i][k]
                x_, z_ = math.cos(a) * x_ + math.sin(a) * z_, None
                z_ = np.cross(x_, y_)
            ejes.append(np.stack([x_, y_, z_], -1))
        return pts, ejes


# ---------------------------------------------------------------------------- una acción
class Accion:
    def __init__(self, med, nombre, dur, lazo, casa):
        self.med, self.nombre, self.dur, self.lazo = med, nombre, dur, lazo
        self.n = int(round(dur * FPS)) + 1
        self.t = np.linspace(0, dur, self.n)
        n = self.n
        self.casa = np.asarray(casa, float)
        self.x, self.y, self.z = np.zeros(n), np.full(n, ALTO), np.zeros(n)
        self.cabeceo, self.rumbo, self.ladeo = np.zeros(n), np.zeros(n), np.zeros(n)
        self.abd = np.zeros((n, 3))                            # lo que la araña hace con el abdomen (aparte de la inercia)
        self.cab = np.zeros((n, 3))                            # adónde mira
        self.colmillos = np.zeros(n)                           # abiertos (> 0) o cerrados (< 0), en grados
        self.muerde = np.zeros((n, 2))                         # cabeceo suelto de cada colmillo (D, I)
        self.aire = np.zeros(n)                                # respiración, -1..1
        self.kap = np.ones((8, n))                             # tobillo: > 1 recogido, < 1 estirado
        self.afuera = np.full((8, n), AFUERA)
        self.plan = [[] for _ in range(8)]
        self.fijos = None                                      # las marchas ponen los pies directo
        self.apoyo = np.zeros(n)                               # 0 = manda y; 1 = el cuerpo descansa en el piso
        self.salta = np.zeros(n)                               # separación del piso cuando manda el apoyo
        self.inercia = 1.0
        self.mundo = np.full(n, 0.3)                           # 0 cuando rueda: las rodillas doblan según el cuerpo
        self.golpes = []                                       # (tiempo, tipo, pata) para los efectos
        self.avance = np.zeros(3)                              # velocidad con que el juego la mueve en las marchas (m/s)

    # --- ayudas para escribir la actuación
    def c(self, *claves):
        return curva(self.t, claves)

    def onda(self, k, fase=0.0):
        """Seno que entra k veces justas en la acción (k entero en los ciclos). fase en vueltas."""
        return np.sin(math.tau * (k * self.t / self.dur + fase))

    def ventana(self, a, b, sube=0.08, baja=0.12):
        return paso_suave((self.t - a) / sube) * (1 - paso_suave((self.t - (b - baja)) / baja))

    def temblor(self, hz, a, b, fase=0.0, **k):
        return np.sin(math.tau * (hz * (self.t - a) + fase)) * self.ventana(a, b, **k)

    def paso(self, i, t0, t1, destino, alto=0.05, afuera=0.012):
        """Un paso: levanta el pie de donde esté, lo lleva por arriba y lo clava en destino (x, z)."""
        d = np.array([destino[0], 0.0, destino[-1]], float)
        self.plan[i].append(("paso", t0, t1, d, alto, afuera))

    def vuelo(self, i, t0, t1, claves, destino=None, cae=0.25):
        """El pie va por el aire entre t0 y t1. claves = [(t, (x, y, z))] respecto del tórax. destino = dónde pisa (x, z);
        None = se queda en la última clave. cae = velocidad con que llega al piso."""
        d = None if destino is None else np.array([destino[0], 0.0, destino[-1]], float)
        self.plan[i].append(("vuelo", t0, t1, [(a, np.asarray(p, float)) for a, p in claves], d, cae))

    def marcha(self, zancadas, avance, apoyado, fases, altos, abre=1.0, centro=(0, 0), varia=0.0, curl=0.8):
        """Ciclo de marcha en el sitio. avance = metros (x, z) por zancada; apoyado = parte del ciclo con el pie en el piso;
        fases = momento del ciclo en que cada pata PISA. El pie que pisa retrocede parejo (el juego mueve a la araña)."""
        S = np.array([avance[0], 0.0, avance[1]], float)
        T = self.dur / zancadas
        self.avance = S / T
        self.fijos = np.zeros((8, self.n, 3))
        rng = np.random.default_rng(11)
        for i in range(8):
            c = self.casa[i] * [abre, 1, abre] + [centro[0], 0, centro[1]]
            f = self.t / T - fases[i]
            vuelta = np.floor(f + 1e-9).astype(int)
            f = np.clip(f - vuelta, 0, 1)
            lado = 1 if i % 2 == 0 else -1
            u = np.clip((f - apoyado) / (1 - apoyado), 0, 1)
            A, B = c - S * apoyado / 2, c + S * apoyado / 2
            m = -S * (1 - apoyado)
            en = f < apoyado
            uu = u[:, None]
            aire = (A * (1 + 2 * uu) * (1 - uu) ** 2 + m * uu * (1 - uu) ** 2 + B * uu ** 2 * (3 - 2 * uu)
                    + m * uu ** 2 * (uu - 1))
            piso = c + S * apoyado * (0.5 - (f / apoyado)[:, None])
            var = 1 + varia * rng.uniform(-1, 1, zancadas)[vuelta % zancadas]
            sube = altos[i] * var * np.sin(math.pi * u ** 0.75) ** 1.15
            aire[:, 1] += sube
            aire[:, 0] += lado * 0.22 * sube
            self.fijos[i] = np.where(en[:, None], piso, aire)
            # el tobillo se recoge al despegar y se estira para pisar
            self.kap[i] *= 1 + curl * np.where(en, 0, np.sin(math.pi * np.clip(u / 0.62, 0, 1)) - 0.55 * np.sin(
                math.pi * np.clip((u - 0.5) / 0.5, 0, 1)))

    # --- resolver
    def _resorte(self, hz, zeta, quiere, fuerza, limite):
        """x'' = -w²(x - quiere) - 2zw x' + fuerza; en los ciclos da varias vueltas hasta que cierra."""
        w = math.tau * hz
        sub = 6
        dt = 1 / (FPS * sub)
        n = self.n - 1
        vueltas = 5 if self.lazo else 1
        x, v = float(quiere[0]), 0.0
        out = np.zeros(self.n)
        out[0] = x
        for r in range(vueltas):
            for i in range(n):
                for s in range(sub):
                    k = s / sub
                    q = quiere[i] * (1 - k) + quiere[i + 1] * k
                    f = fuerza[i] * (1 - k) + fuerza[i + 1] * k
                    v += (-w * w * (x - q) - 2 * zeta * w * v + f) * dt
                    x += v * dt
                out[i + 1] = x
            if self.lazo:
                out[0] = out[-1]
        if not self.lazo:                                      # termina justo en la pose pedida
            fin = paso_suave((self.t - (self.dur - 0.25)) / 0.25)
            out = out * (1 - fin) + quiere * fin
        return limite * np.tanh(out / limite)

    def _segunda(self, v):
        """Segunda derivada suave (dando la vuelta en los ciclos)."""
        if self.lazo:
            base = v[:-1]
            m = 6
            ext = base[np.arange(-m, len(base) + m + 1) % len(base)]
        else:
            m = 6
            ext = np.concatenate([np.repeat(v[:1], m, 0), v, np.repeat(v[-1:], m, 0)])
        k = np.array([0.06, 0.24, 0.4, 0.24, 0.06])
        s = np.stack([np.convolve(ext[:, c], k, "same") for c in range(ext.shape[1])], 1)
        a = np.gradient(np.gradient(s, 1 / FPS, axis=0), 1 / FPS, axis=0)
        return a[m:m + self.n]

    def _cuerpo(self, R, Ta, Ra, Rcab):
        """Punto más bajo del cuerpo respecto del centro del tórax, por cuadro."""
        m = self.med
        bajo = (R[:, 1] @ m.forma["Torax"].T).min(1)
        V = Ta[:, None] + np.einsum("nij,kj->nki", Ra, m.forma["Abdomen"])
        bajo = np.minimum(bajo, np.einsum("nj,nkj->nk", R[:, 1], V).min(1))
        V = m.t0["Cabeza"] + np.einsum("nij,kj->nki", Rcab, m.forma["Cabeza"] * m.esc_cab)
        return np.minimum(bajo, np.einsum("nj,nkj->nk", R[:, 1], V).min(1))

    def resolver(self):
        med, n = self.med, self.n
        giro = np.stack([self.cabeceo, self.rumbo, self.ladeo], 1)
        pos = np.stack([self.x, self.y, self.z], 1)
        R = matriz(giro)
        # --- abdomen y cabeza: lo que quieren hacer + inercia
        ac = np.einsum("nji,nj->ni", R, self._segunda(pos))    # aceleración vista desde el cuerpo
        al = self._segunda(giro)
        G = 57.3 / 0.029 * 0.42 * self.inercia
        cae = np.zeros(n)
        f = np.stack([-G * (0.13 * ac[:, 1] + 0.11 * ac[:, 2]) - 0.5 * self.inercia * al[:, 0],
                      G * 0.13 * ac[:, 0] - 0.6 * self.inercia * al[:, 1],
                      G * 0.08 * ac[:, 0] - 0.4 * self.inercia * al[:, 2]], 1)
        abd = np.stack([self._resorte(hz, z, self.abd[:, k], f[:, k], lim)
                        for k, (hz, z, lim) in enumerate(((3.0, 0.42, 26), (2.6, 0.4, 24), (3.4, 0.45, 16)))], 1)
        cab = np.stack([self._resorte(hz, 0.55, self.cab[:, k], -0.35 * self.inercia * al[:, k], lim)
                        for k, (hz, lim) in enumerate(((6.5, 30), (6.0, 34), (6.0, 26)))], 1)
        Ra, Rcab = matriz(abd), matriz(cab)
        Ta = CINTURA + np.einsum("nij,j->ni", Ra, med.t0["Abdomen"] - CINTURA)
        if self.apoyo.any():                                   # el cuerpo descansa (o rueda) sobre el piso
            y = -self._cuerpo(R, Ta, Ra, Rcab) + self.salta
            pos[:, 1] = pos[:, 1] * (1 - self.apoyo) + y * self.apoyo
        forma = self._cuerpo(R, Ta, Ra, Rcab)
        libre = pos[:, 1] + forma                              # la panza nunca atraviesa el piso: tope blando
        tope = 0.003 + 0.010 * np.logaddexp(0, (libre - 0.003) / 0.010)
        pos[:, 1] += np.where(self.apoyo > 0.99, 0.0, tope - libre)
        self.pos, self.R, self.Ra, self.Rcab, self.Ta = pos, R, Ra, Rcab, Ta
        self.bajo = pos[:, 1] + forma
        kap = self.kap.copy()
        self._arma_patas()
        bajo = np.min([p[0][k][:, 1] for p in self.patas for k in (1, 2)], 0)
        falta = np.maximum(0.022 - bajo, 0)
        if falta.max() > 0.002:                                # una rodilla tocaría el piso: la pata empuja y sube el cuerpo
            m = 5
            f = np.pad(falta, m, mode="edge")
            f = np.max([f[k:k + n] for k in range(2 * m + 1)], 0)
            k = np.hanning(2 * m + 3)[1:-1]
            pos[:, 1] += np.convolve(np.pad(f, m, mode="edge"), k / k.sum(), "valid")
            self.kap = kap
            self._arma_patas()
        return self

    def _arma_patas(self):
        self.pie = self._pies()
        self.patas = []
        self.estira = np.zeros((8, self.n))
        for i in range(8):
            H = self.pos + np.einsum("nij,j->ni", self.R, self.med.cadera[i])
            self.patas.append(self.med.pata(i, H, self.pie[i], self.R, self.kap[i], self.afuera[i], self.mundo))
            self.estira[i] = self.med.estira

    def _a_local(self, p, k):
        return self.R[k].T @ (p - self.pos[k])

    def _pies(self):
        if self.fijos is not None:
            return self.fijos
        out = np.zeros((8, self.n, 3))
        t = self.t
        cuadro = lambda s: int(np.clip(round(s * FPS), 0, self.n - 1))
        for i in range(8):
            P = self.casa[i].copy()
            out[i] = P
            for ev in sorted(self.plan[i], key=lambda e: e[1]):
                t0, t1 = ev[1], ev[2]
                k0, k1 = cuadro(t0), cuadro(t1)
                sel = np.arange(k0, k1 + 1)
                if ev[0] == "paso":
                    _, _, _, B, alto, abre = ev
                    u = (sel - k0) / max(1, k1 - k0)
                    s = paso_suave(u)[:, None]
                    p = P * (1 - s) + B * s
                    sube = alto * np.sin(math.pi * u ** 0.8)
                    p[:, 1] += sube
                    p[:, 0] += np.sign(P[0]) * abre * np.sin(math.pi * u)
                    self.kap[i, sel] *= 1 + 0.7 * np.sin(math.pi * np.clip(u / 0.6, 0, 1)) * min(1, alto / 0.04)
                    out[i, sel] = p
                    P = B.copy()
                else:
                    _, _, _, claves, B, cae = ev
                    T = [k0 / FPS] + [a for a, _ in claves]
                    if t0 <= 0 and claves and claves[0][0] <= 0:   # empieza ya en el aire
                        T = [a for a, _ in claves]
                        X = [p for _, p in claves]
                        m0 = np.zeros(3)
                    else:
                        X = [self._a_local(P, k0)] + [p for _, p in claves]
                        kk = min(k0 + 1, self.n - 1)
                        m0 = (self._a_local(P, kk) - self._a_local(P, max(k0 - 1, 0))) / max(1, kk - max(k0 - 1, 0)) * FPS
                    if B is None:
                        m1 = np.zeros(3)
                        fin = T[-1]
                    else:
                        T.append(k1 / FPS)
                        X.append(self._a_local(B, k1))
                        ka, kb = max(k1 - 1, 0), min(k1 + 1, self.n - 1)
                        m1 = (self._a_local(B, kb) - self._a_local(B, ka)) / (kb - ka) * FPS + self.R[k1].T @ np.array(
                            [0, -cae, 0])
                        fin = k1 / FPS
                    ts = np.arange(k0, (k1 if B is not None else self.n - 1) + 1)
                    loc = _spline(np.array(T), np.array(X), m0, m1, np.minimum(t[ts], fin))
                    w = self.pos[ts] + np.einsum("nij,nj->ni", self.R[ts], loc)
                    w[:, 1] = np.maximum(w[:, 1], 0.0)
                    out[i, ts] = w
                    if B is not None:
                        P = B.copy()
                out[i, (k1 if ev[0] == "paso" or ev[4] is not None else self.n - 1) + 1:] = P
        return out

    # --- revisión
    def informe(self):
        med = self.med
        malo = []
        est = self.estira.max(1)
        if est.max() > 0.985:
            malo.append("estirada pata %d %.2f en t=%.2f" % (est.argmax(), est.max(), self.t[self.estira[est.argmax()].argmax()]))
        rod = min(float(p[0][k][:, 1].min()) for p in self.patas for k in (1, 2))
        if rod < 0.005:
            malo.append("rodilla bajo el piso %.3f" % rod)
        if self.bajo.min() < -0.004:
            malo.append("cuerpo bajo el piso %.3f en t=%.2f" % (self.bajo.min(), self.t[self.bajo.argmin()]))
        gm = 0
        for i, (pts, ejes) in enumerate(self.patas):
            for k in range(3):
                y = ejes[k][:, :, 1]
                a = np.degrees(np.arccos(np.clip((y[1:] * y[:-1]).sum(1), -1, 1)))
                if a.max() > gm:
                    gm, q = a.max(), (i, k, self.t[a.argmax()])
        if gm > 34:
            malo.append("giro brusco %.0f° por cuadro pata %d tramo %d t=%.2f" % ((gm,) + q))
        if self.lazo:
            s = max(np.abs(self.pie[:, 0] - self.pie[:, -1]).max(), np.abs(self.pos[0] - self.pos[-1]).max())
            if s > 1e-3:
                malo.append("el ciclo no cierra %.3f" % s)
        return "%-18s %.2fs  estira %.2f  rodilla min %.3f  panza min %.3f  giro max %2.0f°/cuadro %s" % (
            self.nombre, self.dur, est.max(), rod, self.bajo.min(), gm, "  <<< " + "; ".join(malo) if malo else "")
