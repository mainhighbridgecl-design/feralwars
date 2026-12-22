"""La Voltiaraña del usuario (eléctrica) con la animación del esqueleto nuevo y sus rayos enganchados a ese movimiento.

El modelo, los colores, los materiales, la runa y las líneas de las patas son los suyos, sin tocar: cambian solo las pistas.
Los rayos usan sus mismas mallas (Arco0-13, Chispa0-13) y su mismo estilo: giran sobre sí mismos y parpadean.

  Arco0/1    de un colmillo al otro, siempre
  Arco2-9    un chisporroteo en cada pie que pisa; al apoyar la pata, una descarga contra el piso
  Arco10-13  según la acción: de los colmillos a las patas de adelante y una estrella de rayos donde pica (mordida); del piso a
             las patas traseras al despegar y rayos que corren por el suelo al caer (salto); el arco que dejó la garra, marcado
             en el aire (zarpazo); entre las patas levantadas (amenaza y victoria); entre las patas encogidas cuando revive
  Chispa0-13 saltan de las púas del lomo y de los golpes
  Corona     las descargas del lomo, iguales a las originales

Dos cosas de Godot que obligan a armarlos así:
  - Importa las animaciones a 30 claves por segundo: todo lo de acá se diseña en esas mismas claves, y un rayo apagado espera
    quieto en su lugar (si no, entre clave y clave se lo ve cruzar la escena). Además borra las claves que cree que sobran: un
    destello de una sola clave entre dos valores iguales desaparece, por eso el valor de apagado va cambiando.
  - Godot 4.7.2 aplica mal la escala en las piezas que animan posición, giro y escala a la vez (Basis(giro).scaled(escala) en
    animation_mixer.cpp; en la 4.8 ya es scaled_local): lo que está estirado sale torcido. Por eso cada rayo son dos piezas:
    ArcoN lleva posición y dirección, y su hija ArcoN_rayo (la malla) el largo y el giro propio. Se ve igual en las dos versiones.

Uso: python3 herramientas/arana_trueno.py <Voltiarana.glb> <salida.glb>
     python3 herramientas/arana_trueno.py <carpeta Voltiarana V2> <salida.glb> <Voltiarana_V3.zip> [video.mp4]
"""
import math, os, shutil, sys, tempfile, zipfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import arana_elementos as ae
import arana_movimiento as mv
from arana_esqueleto import cuaternio, matriz, paso_suave
from arana_efectos import _pisadas, _pulso, _punto, FUERZA, TAMANO

LARGO = 0.12                                                   # largo de la malla de un rayo (hacia +Y)


def _n(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _hacia(rumbo, sube):
    """Dirección a partir de un rumbo (grados, 0 = +Z) y cuánto sube (grados)."""
    a, b = np.radians(rumbo), np.radians(sube)
    return np.stack(np.broadcast_arrays(np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)), -1)


def colmillo(A, k):
    """Punta del colmillo k (0 = D, 1 = I) cuadro a cuadro."""
    s = 1 if k == 0 else -1
    o = A.colmillos
    Rq = matriz(np.stack([-.17 * o + A.muerde[:, k], s * o, s * .33 * o], 1))
    p = np.array([s * .069, -.032, .09]) + np.einsum("nij,j->ni", Rq, np.array([s * -.034, -.0798, .115]))
    p = A.med.t0["Cabeza"] + np.einsum("nij,nj->ni", A.Rcab, p * A.med.esc_cab)
    return A.pos + np.einsum("nij,nj->ni", A.R, p)


def pua(A, c):
    """Un punto del lomo (en medidas del abdomen) cuadro a cuadro."""
    p = A.Ta + np.einsum("nij,j->ni", A.Ra, np.asarray(c, float))
    return A.pos + np.einsum("nij,nj->ni", A.R, p)


class Rayos:
    def __init__(self, g, datos, an, A, rng):
        self.g, self.datos, self.an, self.A, self.rng = g, datos, an, A, rng
        self.t = A.t[::2]                                      # las 30 claves por segundo de Godot
        self.m = len(self.t)
        self.nodo = {n["name"]: i for i, n in enumerate(g["nodes"])}
        self.canal = {(c["target"]["node"], c["target"]["path"]): c for c in an["channels"]}
        self.ent = dl.nuevo_acc(g, datos, self.t.astype(np.float32).reshape(-1, 1), "SCALAR")
        self.D, self.H, self.G = np.zeros((4, self.m, 3)), np.zeros((4, self.m, 3)), np.zeros((4, self.m))

    def quitar(self, nm, camino):
        c = self.canal.pop((self.nodo[nm], camino), None)
        if c is not None:
            self.an["channels"].remove(c)

    def poner(self, nm, camino, v, modo="LINEAR"):
        v = np.asarray(v, np.float32)
        assert len(v) == self.m, (nm, camino, len(v))
        out = dl.nuevo_acc(self.g, self.datos, v, "VEC4" if camino == "rotation" else "VEC3")
        self.an["samplers"].append({"input": self.ent, "output": out, "interpolation": modo})
        c = self.canal.get((self.nodo[nm], camino))
        if c is None:
            c = {"target": {"node": self.nodo[nm], "path": camino}}
            self.an["channels"].append(c)
            self.canal[(self.nodo[nm], camino)] = c
        c["sampler"] = len(self.an["samplers"]) - 1

    def salta(self, cada=1, forma=()):
        """Ruido 0..1 que cambia de golpe cada tantas claves (y cierra en los ciclos)."""
        r = self.rng.random((self.m // cada + 2,) + tuple(forma)).repeat(cada, 0)[:self.m]
        if self.A.lazo:
            r[-1] = r[0]
        return r

    def chispeo(self, prende=.85):
        """Parpadeo eléctrico: prendido o apagado, con distinta fuerza cada vez."""
        r = self.salta(1, (2,))
        return np.where(r[:, 0] < prende, .75 + .5 * r[:, 1], 0.0)

    def rayo(self, nm, desde, hasta, grosor, modo="LINEAR", espera=False):
        """Tiende el rayo nm entre dos puntos. grosor 0 = apagado. Los largos van más gruesos para que no parezcan hilos."""
        m = self.m
        if self.A.lazo:                                        # la última clave de un ciclo es la primera
            desde, hasta, grosor = (np.concatenate([v[:-1], v[:1]]) for v in (desde, hasta, grosor))
        L = np.linalg.norm(hasta - desde, axis=1)
        on = (grosor > .012) & (L > .006) & ~((L > .16) & (grosor < .42))   # un rayo largo se corta, no se adelgaza como un hilo
        if espera and on.any():                                # apagado: quieto donde se prendió la vez más cercana
            k = np.nonzero(on)[0]
            k = k[np.abs(np.arange(m)[:, None] - k).argmin(1)]
            desde, hasta = desde[k], hasta[k]
            L = np.linalg.norm(hasta - desde, axis=1)
        y = np.where(L[:, None] > 1e-5, (hasta - desde) / np.maximum(L, 1e-5)[:, None], [0, 1.0, 0])
        x = np.zeros((m, 3))                                   # el marco acompaña a la dirección sin girar de más
        x[0] = _n(np.cross([0, 1.0, 0] if abs(y[0][1]) < .9 else [1.0, 0, 0], y[0]))
        for k in range(1, m):
            v = x[k - 1] - y[k] * (x[k - 1] @ y[k])
            x[k] = _n(v) if np.linalg.norm(v) > .05 else _n(np.cross(y[k], [.3, .5, .8]))
        z = np.cross(x, y)
        if self.A.lazo:                                        # en los ciclos termina con el mismo marco con que empezó
            a = -np.arctan2(x[-1] @ z[0], x[-1] @ x[0]) * np.arange(m)[:, None] / (m - 1)
            x, z = np.cos(a) * x + np.sin(a) * z, np.cos(a) * z - np.sin(a) * x
        self.poner(nm, "translation", desde, modo)
        self.poner(nm, "rotation", cuaternio(np.stack([x, y, z], -1)), modo)
        self.quitar(nm, "scale")
        gira = self.rng.uniform(38, 82, m - 1)                 # giro propio del rayo, desparejo
        ang = np.concatenate([[0], np.cumsum(gira)])
        if self.A.lazo:
            ang *= 360 * max(1, round(ang[-1] / 360)) / ang[-1]
        ang = np.radians(ang) / 2
        self.poner(nm + "_rayo", "rotation", np.stack([0 * ang, np.sin(ang), 0 * ang, np.cos(ang)], 1), modo)
        g = grosor * np.clip(.75 + .25 * L / LARGO, .75, 2.1)
        apagado = .001 * (1 + np.arange(m) % 3)                # nunca dos iguales seguidos: Godot borraría el destello entre medio
        self.poner(nm + "_rayo", "scale", np.where(on[:, None], np.stack([g, L / LARGO, g], 1), apagado[:, None]), modo)

    def tramo(self, j, a, b, desde, hasta, grosor):
        """Uso de uno de los cuatro rayos grandes entre los segundos a y b."""
        q = (self.t >= a - 1e-6) & (self.t <= b + 1e-6)
        self.D[j][q] = np.broadcast_to(desde, (self.m, 3))[q]
        self.H[j][q] = np.broadcast_to(hasta, (self.m, 3))[q]
        self.G[j][q] = np.broadcast_to(grosor, (self.m,))[q]

    def arco(self, par, a, b, p, q, grosor):
        """Un arco largo entre dos puntos: dos rayos unidos en un codo que salta de lugar (uno solo se ve como una varilla)."""
        r = self.salta(1, (3,))
        largo = np.linalg.norm(q - p, axis=1)[:, None]
        codo = p + (q - p) * (.38 + .24 * self.salta(2)[:, None]) + ((2 * r - 1) * [.10, .07, .10] + [0, .13, 0]) * largo
        self.tramo(2 * par, a, b, codo, p, grosor)
        self.tramo(2 * par + 1, a, b, codo, q, grosor)


def rayos(g, datos, hechas):
    ix = {n["name"]: i for i, n in enumerate(g["nodes"])}
    lomo = [np.array(g["nodes"][ix["Corona%02d" % i]]["translation"], float) for i in range(9)]
    for na, an in enumerate(g["animations"]):
        A = hechas[an["name"].replace("_loop", "")]
        R = Rayos(g, datos, an, A, np.random.default_rng(100 + na))
        t, m, tramo = R.t, R.m, R.tramo
        vida = (1 - paso_suave((t - .42) / .85) if A.nombre == "Muerte" else np.zeros(m) if A.nombre == "Derrotada"
                else paso_suave((t - 1.02) / .35) if A.nombre == "Revivir" else np.ones(m))
        golpe = np.zeros(m)
        for te, tipo, _ in A.golpes:
            golpe = np.maximum(golpe, FUERZA[tipo] * (_pulso(t, te, .25, .20, .45) if tipo == "aura" else _pulso(t, te, .12, .06, .40)))
        f = [colmillo(A, 0)[::2], colmillo(A, 1)[::2]]
        pie = [A.patas[i][0][3][::2] for i in range(8)]
        # --- entre los colmillos
        k = max(1, round(7 * A.dur))
        for j in range(2):
            late = .78 + .13 * np.sin(math.tau * (k * t / A.dur + .37 * j))
            if A.nombre == "Muerte":                           # se va cortando
                late = np.where(t > .42, late * (R.chispeo(.55) > 0), late)
            R.rayo("Arco%d" % j, f[j], f[1 - j], late * (1 + .8 * golpe) * vida)
        # --- en los pies: chisporroteo y descarga al pisar
        for i in range(8):
            c, e = _pisadas(A, i)
            c, e = c[::2], e[::2] * (R.chispeo(.9) > 0)
            giro = math.tau * max(1, round(.9 * A.dur)) * t / A.dur * (1 if i % 2 else -1) + i * 2.4
            radio = .045 + .085 * e
            hasta = pie[i] + np.stack([np.cos(giro) * radio, .018 + .02 * e, np.sin(giro) * radio], 1)
            pulso = np.maximum(0, np.sin(math.tau * (max(1, round(1.5 * A.dur)) * t / A.dur + i * .381))) ** 8
            R.rayo("Arco%d" % (i + 2), pie[i], hasta, (c * (.05 + .36 * pulso) + 1.1 * e) * vida)
        # --- los cuatro rayos grandes
        fijo = set()                                           # los que saltan de un lugar a otro sin deslizarse
        for te, tipo, pata in A.golpes:
            ke = int(round(te * 60))
            rumbo = math.degrees(math.atan2(A.R[ke][0, 2], A.R[ke][2, 2]))
            baja = lambda queda, dura: 1 - paso_suave((t - te - queda) / dura)
            firme = lambda prende: np.where(np.abs(t - te - .03) < .045, 1.15, R.chispeo(prende))   # justo al golpear no parpadea
            if tipo == "mordida":
                P = A.boca[ke] * [1, 0, 1] + [0, .03, 0]
                for j, s in ((0, 1), (1, -1)):                 # de los colmillos a las patas de adelante...
                    sube = paso_suave((t - (te - .19)) / .15)
                    tramo(j, te - .19, te - .03, f[j], pie[j], (.35 + .75 * sube) * R.chispeo(.9))
                    r = R.salta(2, (2,))                       # ...y donde pica, una estrella de rayos
                    lejos = .25 + .10 * paso_suave((t - te) / .10) + .05 * r[:, 1]
                    tramo(j, te - .015, te + .32, P, P + _hacia(rumbo + s * (56 + 28 * r[:, 0]), 48 - 18 * r[:, 1]) * lejos[:, None],
                          1.45 * baja(.12, .22) * firme(.92))
                    r = R.salta(1, (2,))
                    lejos = .20 + .22 * r[:, 0]
                    tramo(2 + j, te - .015, te + .30, P * [1, .4, 1],
                          P * [1, 0, 1] + _hacia(rumbo + s * (12 + 50 * r[:, 1]), 0) * lejos[:, None] + [0, .012, 0],
                          1.5 * baja(.12, .20) * firme(.9))
                    fijo.add(2 + j)
            elif tipo == "despegue":                           # el piso no la quiere soltar
                for j, i in enumerate((4, 5, 6, 7)):
                    y = A.patas[i][0][3][:, 1]
                    ks = np.nonzero((y > .004) & (np.arange(A.n) > ke - 4))[0][0] // 2
                    base = pie[i][ks] * [1, 0, 1] + [0, .004, 0]
                    lejos = np.linalg.norm(pie[i] - base, axis=1)
                    tramo(j, t[ks], t[ks] + .24, base, pie[i], np.where(lejos < .36, 1.7 - 2.2 * lejos, 0) * R.chispeo(.92))
            elif tipo == "caida":
                if A.nombre == "Salto_cazador":                # en el aire, de los colmillos a las patas de adelante
                    for j in range(2):
                        tramo(j, .86, te - .08, f[j], pie[j], .85 * R.chispeo(.65))
                centro = A.pos[ke] * [1, 0, 1]
                pica = _punto(A, te, tipo, pata) * [1, 0, 1]
                for j in range(2):                             # antes de tocar, el rayo llega primero al suelo
                    r = R.salta(1, (2,))
                    tramo(2 + j, te - .15, te - .04, f[j], pica + _hacia(rumbo + (1 - 2 * j) * 60 * r[:, 0], 0) * (.05 + .14 * r[:, 1:]) + [0, .008, 0],
                          1.3 * firme(.95))
                va = 1 - (1 - np.clip((t - te) / .26, 0, 1)) ** 2
                for j, ab in enumerate((40, -40, 138, -138)):  # la onda corre por el piso, alejándose del cuerpo
                    r = R.salta(1, (2,))
                    d = _hacia(rumbo + ab + 14 * (2 * r[:, 0] - 1), 0)
                    tramo(j, te - .015, te + .38, centro + d * (.10 + .36 * va)[:, None] + [0, .014, 0],
                          centro + d * (.42 + .36 * va + .08 * r[:, 1])[:, None] + [0, .014, 0], 1.9 * baja(.16, .22) * firme(.92))
            elif tipo == "zarpa":                              # el arco que dibujó la garra queda marcado en el aire
                p = pie[pata]
                k1 = int(round(te * 30))
                for j in range(3):
                    k = k1 - 3 + j
                    brillo = np.array([0, 2.0, 1.8, 1.4, .95, .45, 0])[np.clip(np.arange(m) - k, 0, 6)]
                    tramo(j, t[k + 1], t[min(k + 6, m - 1)], p[k], p[k + 1], brillo * (.85 + .3 * R.salta()))
                r = R.salta(1, (2,))
                tramo(3, te - .015, te + .26, p[k1] * [1, 0, 1] + [0, .012, 0],
                      p[k1] * [1, 0, 1] + _hacia(rumbo + 80 * (2 * r[:, 0] - 1), 14 * r[:, 1]) * (.14 + .20 * r[:, 1:]) + [0, .012, 0],
                      1.5 * baja(.09, .17) * firme(.9))
                fijo.add(3)
        if A.nombre in ("Amenaza", "Victoria"):                # arcos entre las patas levantadas y desde el lomo
            for a, b in {"Amenaza": ((.50, 1.36),), "Victoria": ((.36, .70), (1.24, 1.82))}[A.nombre]:
                compas = np.floor((t - a) / (4 / 30) + 1e-6)
                brio = paso_suave((t - a) / .06) * (1 - paso_suave((t - b + .10) / .10))
                sobre = pua(A, lomo[0] + [0, .03, 0])[::2]
                pierna = np.where((compas // 2 % 2 == 0)[:, None], pie[0], pie[1])
                R.arco(0, a, b, pie[0], pie[1], 1.25 * brio * (compas % 3 < 2) * R.chispeo(.93))
                R.arco(1, a, b, sobre, pierna, 1.05 * brio * (compas % 2 == 1) * R.chispeo(.9))
        if A.nombre == "Muerte":                               # las últimas descargas: se le escapa la corriente
            for a, b, j, q in ((.43, .53, 2, 0), (.57, .67, 3, 1), (.86, .94, 2, 1)):
                r = R.salta(1, (2,))
                P = f[q][int(a * 30)] * [1, 0, 1] + [0, .008, 0]
                tramo(j, a, b, f[q], P + _hacia(140 * r[:, 0] - 70, 0) * (.06 + .16 * r[:, 1:]), 1.05)
            for a, b, p, q in ((1.63, 1.74, 0, 2), (1.89, 1.97, 5, 2), (2.16, 2.24, 3, 4)):
                R.arco(0, a, b, pie[p], pie[q], .95)
        if A.nombre == "Revivir":                              # vuelve a pasar la corriente entre las patas encogidas
            for a, b, par, p, q in ((.13, .20, 0, 2, 5), (.26, .34, 1, 0, 3), (.36, .44, 0, 4, 1), (.46, .54, 1, 6, 3), (.53, .64, 0, 1, 2),
                                    (.63, .74, 1, 7, 4), (.73, .84, 0, 0, 1), (.83, .94, 1, 5, 6), (.93, 1.07, 0, 2, 3)):
                R.arco(par, a, b, pie[p], pie[q], 1.25 * (.8 + .4 * R.salta()))
        for j in range(4):
            R.rayo("Arco%d" % (10 + j), R.D[j], R.H[j], R.G[j], "STEP" if j in fijo else "LINEAR", espera=True)
        chispas(R, lomo, vida)


def chispas(R, lomo, vida):
    """Saltan de las púas del lomo todo el tiempo; la mitad, de los golpes cuando los hay."""
    A, t, n, rng = R.A, R.t, R.m, R.rng
    fijos = [ev for ev in A.golpes if ev[1] in TAMANO]
    for i in range(14):
        nm = "Chispa%d" % i
        a, w, h, v = rng.uniform(0, math.tau), rng.uniform(.3, 1.0), rng.uniform(.6, 1.0), rng.uniform(.8, 1.2)
        if fijos and i % 2:
            te, tipo, pata = fijos[(i // 2) % len(fijos)]
            vel = np.array([math.cos(a) * 1.5 * w, 1.0 + 1.3 * h, math.sin(a) * 1.5 * w])
            p0, nace, dura, grav = np.tile(_punto(A, te, tipo, pata), (n, 1)), te - .01 + .008 * (i % 5), .34 + .22 * v * h, 7.0
            tau = np.clip(t - nace, 0, dura)
            u = tau / dura
            s = 1.35 * TAMANO[tipo] ** .5 * np.where((t > nace) & (t < nace + dura), (1 - u) ** .5, 0)
        else:
            c = max(1, round(1.5 * A.dur))
            f = (c * t / A.dur + i / 14) % 1.0
            per = A.dur / c
            nace = np.round((t - f * per) * 60).astype(int) % (A.n - 1)
            sale = pua(A, lomo[[0, 2, 4, 5, 1, 6, 3][i // 2]] + [0, .035, 0])
            p0 = sale[nace]
            dura, grav = .75 * per, 1.6
            tau = np.minimum(f * per, dura)
            u = tau / dura
            vel = np.array([math.cos(a) * .16 * w, .34 + .16 * h, math.sin(a) * .16 * w]) - A.avance
            s = np.where(f < .75, .62 * np.sin(math.pi * np.clip(u, 0, 1)) ** .4, 0) * vida
            j = np.nonzero(np.diff(f) < -.5)[0]
            s[j] = s[j + 1] = 0
            if A.lazo:
                s[0] = s[-1] = min(s[0], s[-1])
        q = tau[:, None]
        p = p0 + vel * q - np.array([0, .5 * grav, 0]) * q ** 2
        p[:, 1] = np.maximum(p[:, 1], .008)
        y = _n(vel - np.array([0, grav, 0]) * q)               # la chispa es alargada: apunta hacia donde va
        x = _n(np.cross(y, [.3, .1, .95]))
        R.poner(nm, "translation", p)
        R.poner(nm, "rotation", cuaternio(np.stack([x, y, np.cross(x, y)], -1)))
        R.poner(nm, "scale", np.maximum(np.stack([s, s, s], 1) * 1.15, .001))


def separar(g):
    """ArcoN queda como soporte (posición y dirección) y la malla pasa a su hija ArcoN_rayo (largo y giro propio)."""
    for n in [n for n in g["nodes"] if n["name"].startswith("Arco") and "mesh" in n]:
        g["nodes"].append({"name": n["name"] + "_rayo", "mesh": n.pop("mesh"), "scale": [.001] * 3})
        n.pop("scale", None)
        n["children"] = n.get("children", []) + [len(g["nodes"]) - 1]


def convertir(entrada, salida):
    g, datos = dl.cargar(entrada)
    hechas = mv.aplicar(g, datos)
    separar(g)
    rayos(g, datos, hechas)
    g["asset"]["generator"] = "gatos-vs-perros arana_trueno.py"
    datos = ae.limpiar(g, datos)
    dl.guardar(salida, g, datos)
    return salida


def paquete(original, glb, salida, video=None):
    """El mismo proyecto de la V2 (mismos sonidos, luces y escenas) con el modelo nuevo, el visor con piso y el LEEME al día."""
    import arana_paquete as ap
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, "Voltiarana")
    shutil.copytree(original, dest)
    shutil.copy(glb, os.path.join(dest, "Voltiarana.glb"))
    open(os.path.join(dest, "sonido.gd"), "w", encoding="utf-8").write(ap.con_colores(original))
    mov = ap.movimiento(original)
    gd = open(os.path.join(original, "visor.gd"), encoding="utf-8").read()
    avance = {k: a for k, (_, a) in mov.items() if a is not None and abs(a).max() > 0}
    gd = ap.visor(gd, "normal", avance)
    saltos = " if i in [11,12,17]: distancia = 2.45\n"
    assert gd.count(saltos) == 1
    gd = gd.replace(saltos, saltos + " if i in [3,21]: distancia = 2.1\n")   # las patas levantadas con su arco
    open(os.path.join(dest, "visor.gd"), "w", encoding="utf-8").write(gd)
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    i, j = texto.index("Voltiarana_V2.mp4 presenta"), texto.index("Descomprime el paquete")
    texto = texto[:i].replace("V2", "V3") + (
        "Es la V2 con el mismo modelo, los mismos colores y los mismos 25 sonidos, y la animación rehecha con un esqueleto: los "
        "huesos de las patas tienen largo fijo y doblan en la rodilla y en el tobillo, el pie que pisa no resbala, las patas "
        "caminan en dos grupos y por turnos, el abdomen cuelga de la cintura y tiene peso, y el salto va por etapas (se agacha, "
        "despega de adelante hacia atrás, encoge las patas y cae). Al morir queda de espaldas con las patas encogidas.\n\n"
        "Los rayos siguen a ese movimiento: de un colmillo al otro; una descarga en cada pie al pisar; una estrella de rayos donde "
        "muerde; el arco que dibuja la garra en los zarpazos; del piso a las patas al despegar y por el suelo al caer; entre las "
        "patas levantadas en la amenaza y la victoria; y entre las patas encogidas al revivir. Las descargas del lomo son las "
        "mismas de la V2.\n\n"
        "Cada rayo grande son dos piezas (Arco0 a Arco13 y su hija Arco0_rayo a Arco13_rayo) porque Godot 4.7 tuerce las piezas "
        "que animan posición, giro y escala a la vez. Así se dibuja igual en Godot 4.7 y en 4.8.\n\n" + (
            "Voltiarana_V3.mp4 compara el antes y el ahora y presenta las 25 animaciones con sus sonidos. El brillo y las sombras "
            "pueden variar en el visor.\n\n" if video else "")) + texto[j:]
    texto = ap.actualizar(texto[:texto.index("Lomo.mp4")].rstrip() + "\n", mov)
    open(os.path.join(dest, "LEEME.txt"), "w", encoding="utf-8").write(texto)
    if video:
        shutil.copy(video, os.path.join(tmp, "Voltiarana_V3.mp4"))
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, archivos in os.walk(tmp):
            for a in sorted(archivos):
                if a.endswith((".import", ".uid")) or ".godot" in base:
                    continue
                z.write(os.path.join(base, a), os.path.relpath(os.path.join(base, a), tmp))
    shutil.rmtree(tmp)
    return salida


if __name__ == "__main__":
    entrada, salida = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3:
        convertir(os.path.join(entrada, "Voltiarana.glb"), salida)
        r = paquete(entrada, salida, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
    else:
        convertir(entrada, salida)
    print("ok", salida, os.path.getsize(salida) // 1024, "KB")
