"""Cinco minijefes nuevos entre el Lobo alfa (Nv 33) y el Búho del Rey (Nv 60), vivos como las monturas.

Uso:  python3 herramientas/minijefes_nuevos.py            (modelos + lámina)
      python3 herramientas/minijefes_nuevos.py --lamina   (solo la lámina)

  Águila de las Cumbres  Nv 38  montaña    picado
  Hiena Carroñera        Nv 43  fortaleza  risa
  Armadillo Acorazado    Nv 48  fortaleza  rodar
  Cangrejo Ermitaño      Nv 53  pasos      caparazón
  Pantera de la Selva    Nv 57  selva      acecho

Cada cuadro (quieto, camina1, camina2, carga, golpe, especial) es un .glb con partes en jerarquía, cada una con su
punto de giro, como herramientas/monturas_vivas.py:

  cuerpo > cabeza > oreja_a, oreja_b, parpados        (orejas = penachos del águila, antenas del cangrejo)
  cuerpo > cola > cola_punta                          (cola_punta solo donde la cola es larga)
  cuerpo > ala_a, ala_b                               (águila)

juego3d/combate/vida_animal.gd las mueve en el juego: respira, parpadea, mueve orejas y cola, mira a los lados y
cada tanto hace su ruido (juego/audio/efectos/animal_<id>.ogg). Lo mismo para el Lince, el Lobo y el Jabalí, que
este script vuelve a exportar en partes (sin la silla de la montura).

  arte3d/monstruos/<id>/modelo.glb, camina1.glb, camina2.glb, carga.glb, golpe.glb, especial.glb
  arte3d/monstruos_bajo/<id>/modelo.glb      versión ligera de un cuadro (CalidadAuto 3)
  referencias/minijefes/minijefes_nuevos.png todos los cuadros, con el Maine Coon de escala

Diseño en vóxeles de 1/24 de bloque, frente hacia +Z, suelo en y = 0; se exporta al doble de resolución
(1/48, como los otros minijefes) con pelaje en los peludos. Los colores de ojos, lava y gemas brillan.
"""
import importlib.util, math, os, random, sys

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SOLO_LAMINA = "--lamina" in sys.argv[1:]
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mv = _cargar("monturas_vivas", "monturas_vivas.py")
mj = _cargar("minijefes_monturas", "minijefes_monturas.py")
vx = mj.vx

CUADROS = mj.CUADROS
NEGRO, BLANCO, ROSA = (28, 22, 24), (248, 246, 238), (220, 130, 140)
MARFIL, BOCA, LENGUA, CICATRIZ = (246, 236, 204), (120, 30, 40), (214, 92, 110), (232, 176, 168)
OJO_AGUILA, OJO_HIENA, OJO_ARMADILLO = (255, 190, 40), (255, 214, 60), (255, 120, 50)
OJO_CANGREJO, OJO_PANTERA = (120, 240, 255), (150, 255, 90)
LAVA, LAVA2 = (255, 150, 40), (255, 220, 120)
GLOW = {OJO_AGUILA, OJO_HIENA, OJO_ARMADILLO, OJO_CANGREJO, OJO_PANTERA, LAVA, LAVA2}

# id, nombre, función, zona, nivel, velocidad, escala en el juego, especial
NUEVOS = [
    ("aguila_cumbres", "Águila valkiria", "aguila", "montana", 20, 3.4, 1.7, "picado"),
    ("hiena_carronera", "Hiena Carroñera", "hiena", "fort", 19, 3.0, 1.6, "risa"),
    ("armadillo_acorazado", "Armadillo Acorazado", "armadillo", "fort", 20, 2.4, 1.75, "rodar"),
    ("cangrejo_ermitano", "Cangrejo Ermitaño Colosal", "cangrejo", "c_paso_oeste", 26, 2.0, 1.8, "caparazon"),
    ("pantera_selva", "Pantera de la Selva", "pantera", "c_selva", 34, 3.4, 1.6, "acecho"),
]


# ------------------------------------------------------------------ partes que se giran con su punto de giro

def _rot(eje, ang):
    c, s = math.cos(ang), math.sin(ang)
    if eje == "x":
        return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])           # ang > 0 levanta el frente (como girar_x)
    if eje == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Parte:
    """Vóxeles de una parte, su padre, su punto de giro y puntos que viajan con ella (ojos)."""

    def __init__(self, nombre, padre, pivote):
        self.n, self.padre = nombre, padre
        self.piv = np.array(pivote, float)
        self.v = {}
        self.puntos = {}            # nombre -> np.array (ojos: esquina 2x2 que mira a +Z)

    def box(self, x, y, z, w, h, d, c):
        for i in range(int(x), int(x + w)):
            for j in range(int(y), int(y + h)):
                for k in range(int(z), int(z + d)):
                    self.v[(i, j, k)] = c

    def put(self, x, y, z, c):
        self.v[(int(round(x)), int(round(y)), int(round(z)))] = c

    def bola(self, cx, cy, cz, rx, ry, rz, fn, solo=None):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
                for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                    d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 + ((z + 0.5 - cz) / rz) ** 2
                    if d <= 1 and (solo is None or solo(x, y, z)):
                        self.v[(x, y, z)] = fn(x, y, z) if callable(fn) else fn

    def tubo(self, pts, radios, fn):
        for (a, b), (ra, rb) in zip(zip(pts, pts[1:]), zip(radios, radios[1:])):
            largo = math.dist(a, b)
            n = max(1, int(largo * 2))
            for i in range(n + 1):
                t = i / n
                p = [a[j] + (b[j] - a[j]) * t for j in range(3)]
                r = ra + (rb - ra) * t
                self.bola(p[0], p[1], p[2], r, r, r, fn)


def girar(partes, eje, ang, centro):
    """Gira (muestreo inverso, sin agujeros) un grupo de partes y sus puntos alrededor de `centro`."""
    if abs(ang) < 1e-6:
        return
    R = _rot(eje, ang)
    Ri = R.T
    c = np.array(centro, float)
    for p in partes:
        if p.v:
            ks = np.array(list(p.v.keys()), float) + 0.5
            esq = (ks - c) @ R.T + c
            lo = np.floor(esq.min(0)).astype(int) - 1
            hi = np.ceil(esq.max(0)).astype(int) + 1
            out = {}
            for x in range(lo[0], hi[0] + 1):
                for y in range(lo[1], hi[1] + 1):
                    for z in range(lo[2], hi[2] + 1):
                        s = Ri @ (np.array([x + 0.5, y + 0.5, z + 0.5]) - c) + c
                        col = p.v.get((int(math.floor(s[0])), int(math.floor(s[1])), int(math.floor(s[2]))))
                        if col is not None:
                            out[(x, y, z)] = col
            p.v = out
        p.piv = R @ (p.piv - c) + c
        for k in p.puntos:
            p.puntos[k] = R @ (p.puntos[k] - c) + c


def mover(partes, dx=0, dy=0, dz=0):
    d = np.array([dx, dy, dz], float)
    for p in partes:
        p.v = {(x + dx, y + dy, z + dz): c for (x, y, z), c in p.v.items()}
        p.piv = p.piv + d
        for k in p.puntos:
            p.puntos[k] = p.puntos[k] + d


def de(partes, *nombres):
    return [p for p in partes if p.n in nombres]


def rig(partes, peludo, piel, pestana, glow=GLOW):
    """Las partes -> Rig de monturas_vivas (párpados delante de los ojos)."""
    r = mv.Rig()
    r.peludo = peludo
    r.glow = set(glow) | set(mv.hd().GLOW)
    for p in partes:
        if p.n != "cuerpo":
            r.nueva(p.n, p.padre, tuple(float(c) for c in p.piv))
        for (x, y, z), c in p.v.items():
            r.put(p.n, x, y, z, c)
    cab = next((p for p in partes if p.n == "cabeza"), None)
    if cab is not None:
        r.nueva("parpados", "cabeza", tuple(float(c) for c in cab.piv))
        for k, q in cab.puntos.items():
            if k.startswith("ojo"):
                r.ojos.append((int(round(q[0])), int(round(q[1])), int(round(q[2])), piel, pestana))
    return r


def ojo(p, nombre, x, y, z, iris, hacia_dentro):
    """Ojo fiero de 2x2 que brilla, pupila rasgada hacia el centro; queda anotado para el párpado."""
    p.box(x, y, z, 2, 2, 1, iris)
    p.put(x + (1 if hacia_dentro > 0 else 0), y, z, NEGRO)
    p.puntos[nombre] = np.array([x, y, z], float)


def _ruido(seed):
    rnd = random.Random(seed)
    return rnd


# ================================================================== Águila de las Cumbres (Nv 38, montaña)

def aguila(pose="quieto"):
    PL, PL2, PL3 = (96, 64, 42), (70, 46, 30), (122, 84, 52)          # plumaje pardo en tres tonos
    ORO, ORO2 = (214, 162, 74), (176, 124, 52)                        # nuca dorada
    PICO, PICO2, PUNTA = (250, 204, 70), (224, 170, 50), (54, 46, 40)
    BLANCOP, GRIS = (234, 228, 214), (150, 140, 128)
    rnd = _ruido(41)

    cu = Parte("cuerpo", None, (7.5, 0, 0))
    plumas = lambda x, y, z: PL2 if (y + (x * 7 + z * 3) % 4) % 5 == 0 else (PL3 if (x + z) % 7 == 0 else PL)
    cu.bola(7.5, 17, 0, 7.5, 9.5, 8.5, plumas)                        # torso en huevo
    cu.bola(7.5, 16, 5.5, 5.5, 7, 3.2, lambda x, y, z: BLANCOP if (y + x) % 3 == 0 else (196, 170, 130))   # pecho moteado
    for z in range(-6, 7, 2):                                          # muslos emplumados ("pantalones")
        pass
    for lx in (3, 9):
        cu.bola(lx + 1.5, 8.5, 2, 2.8, 3.2, 3.0, plumas)
    cu.bola(7.5, 25, 1.5, 5.5, 3.5, 5.0, lambda x, y, z: ORO2 if (x + y) % 3 else ORO)   # cuello dorado
    # patas: tarsos amarillos escamados, dedos con garras negras
    patas = []
    for i, lx in enumerate((4, 9)):
        pa = Parte("pata_" + "ab"[i], "cuerpo", (lx + 1, 7, 2))
        pa.box(lx, 2, 1, 3, 5, 3, PICO2)
        for y in range(2, 7, 2):
            pa.box(lx, y, 3, 3, 1, 1, PICO)
        for dx in (0, 1, 2):                                           # tres dedos adelante, uno atrás
            pa.box(lx + dx, 0, 2, 1, 2, 4, PICO2)
            pa.put(lx + dx, 0, 6, NEGRO); pa.put(lx + dx, 1, 6, NEGRO)
        pa.box(lx + 1, 0, -1, 1, 1, 2, PICO2); pa.put(lx + 1, 0, -2, NEGRO)
        patas.append(pa)

    ca = Parte("cabeza", "cuerpo", (7.5, 27, 2))
    ca.bola(7.5, 31, 4.5, 5.2, 4.8, 5.6, lambda x, y, z: ORO if (y + z) % 4 else ORO2)
    ca.bola(7.5, 33.5, 3, 4.2, 1.6, 4.5, PL2)                          # gorro oscuro sobre los ojos (ceño)
    # pico ganchudo: cera amarilla, pico, gancho oscuro
    ca.box(5, 29, 9, 6, 3, 2, PICO)                                    # cera
    ca.box(5.5, 27, 10, 5, 4, 3, PICO2)
    ca.box(6, 27, 13, 4, 3, 2, PICO2)
    ca.box(6, 25, 14, 4, 3, 2, PUNTA)                                  # el gancho baja
    ca.put(7, 24, 15, PUNTA); ca.put(8, 24, 15, PUNTA)
    ca.put(6, 30, 11, NEGRO); ca.put(9, 30, 11, NEGRO)                 # narinas
    abierta = pose in ("golpe", "especial", "carga")
    if abierta:
        ca.box(6, 26, 10, 4, 1, 4, BOCA); ca.box(6.5, 26, 11, 3, 1, 2, LENGUA)
        ca.box(6, 24, 10, 4, 2, 4, PICO2)                              # mandíbula de abajo, abierta
    ojo(ca, "ojo_a", 3, 31, 8, OJO_AGUILA, 1)
    ojo(ca, "ojo_b", 10, 31, 8, OJO_AGUILA, -1)
    for x in (2, 3, 4):                                               # cejas salientes, ceño de rapaz
        ca.put(x, 33, 8, PL2); ca.put(15 - x, 33, 8, PL2)
    ca.put(5, 33, 8, PL2); ca.put(10, 33, 8, PL2)
    # penachos de la nuca (hacen de orejas: se erizan)
    orejas = []
    for i, x in enumerate((4.5, 10.5)):
        o = Parte("oreja_" + "ab"[i], "cabeza", (x, 34, 1))
        for k in range(4):                                           # plumas de la nuca, echadas hacia atrás
            o.box(x - 1, 34 + k * 0.5, 0 - k * 1.6, 2, 1, 2, ORO if k < 2 else ORO2)
        o.put(x - 0.5, 35, -6, PL2)
        orejas.append(o)

    def ala_plegada(lado):
        a = Parte("ala_" + lado, "cuerpo", (0.5 if lado == "a" else 14.5, 22, 3))
        x0 = -1 if lado == "a" else 15
        for z in range(-12, 7):
            alto = 14 - max(0, -z - 2) * 0.55 if z < 0 else 14 - max(0, z - 3) * 1.2
            y0 = 9 + max(0, -z - 6) * 0.7
            for y in range(int(y0), int(y0 + alto)):
                t = (y - y0) / max(1, alto)
                if z < -4:
                    c = PL2 if (z + y) % 3 else (40, 30, 24)           # primarias oscuras atrás
                elif t > 0.65:
                    c = ORO2 if (z % 3 == 0 and t > 0.8) else PL3      # cobertoras con borde dorado
                else:
                    c = PL if (y + z) % 4 else PL2
                a.put(x0, y, z, c)
                a.put(x0 + (1 if lado == "a" else -1), y, z, c)
                if z < -4 and (y + z) % 2 == 0:
                    a.put(x0 + (-1 if lado == "a" else 1), y, z, c)
        return a

    def ala_abierta(lado, alzada=0.6):
        """Ala extendida: brazo (cobertoras) y una mano con 6 primarias abiertas como dedos."""
        a = Parte("ala_" + lado, "cuerpo", (0.5 if lado == "a" else 14.5, 22, 3))
        s = -1 if lado == "a" else 1
        bx = 0 if lado == "a" else 15
        for u in range(0, 30):                                          # u: distancia desde el hombro
            cuerda = 13 - u * 0.12 if u < 18 else 10 - (u - 18) * 0.5
            y = 22 + u * alzada * 0.5
            for v in range(int(-cuerda * 0.75), int(cuerda * 0.25) + 1):
                z = 3 + v - u * 0.15
                if u >= 18:                                             # la mano: primarias separadas como dedos
                    if (v + 40) % 3 == 0:
                        continue
                    c = (36, 26, 20) if u > 25 else PL2
                elif v > cuerda * 0.05:
                    c = ORO2 if (u % 4 == 0) else PL3                  # borde de ataque claro
                elif v < -cuerda * 0.5:
                    c = PL2 if (u + v) % 3 else BLANCOP if u % 5 == 0 else PL2   # secundarias con punta clara
                else:
                    c = PL if (u + v) % 4 else PL2
                a.put(bx + s * u, y, z, c)
                a.put(bx + s * u, y + 1, z, c)
        return a

    co = Parte("cola", "cuerpo", (7.5, 11, -7))
    for i in range(9):                                                 # abanico de timoneras con bandas grises
        ang = math.radians(-36 + i * 9)
        for k in range(10):
            x = 7.5 + math.sin(ang) * k * 0.7
            z = -7 - k * 1.05
            c = GRIS if k in (4, 5, 8) else (PL2 if k < 9 else (40, 30, 24))
            co.put(x, 10 - k * 0.15, z, c)
            co.put(x, 11 - k * 0.15, z, c)

    partes = [cu, ca, co] + orejas + patas
    if pose in ("golpe", "especial", "carga"):
        alza = {"carga": 0.1, "golpe": 1.1, "especial": 0.3}[pose]
        alas = [ala_abierta("a", alza), ala_abierta("b", alza)]
        if pose == "carga":                                             # alas medio abiertas hacia abajo (amenaza)
            girar(alas[:1], "z", 0.5, alas[0].piv); girar(alas[1:], "z", -0.5, alas[1].piv)
    else:
        alas = [ala_plegada("a"), ala_plegada("b")]
    partes += alas
    if pose == "camina1":
        mover([patas[0]], 0, 1, 2); mover([ca] + orejas, 0, 0, 1)
    elif pose == "camina2":
        mover([patas[1]], 0, 1, 2); mover([ca] + orejas, 0, -1, 0)
    elif pose == "carga":                                               # se agacha, cabeza baja y adelante
        mover([cu, ca, co] + orejas + alas, 0, -2, 0)
        girar([ca] + orejas, "x", -0.25, ca.piv)
        girar([co], "x", 0.35, co.piv)
    elif pose == "golpe":                                               # alas en alto, garras al frente
        girar(patas, "x", 1.0, (7.5, 8, 2))
        mover(patas, 0, 3, 3)
        girar([ca] + orejas, "x", -0.2, ca.piv)
        mover(partes, 0, 3, 0)
    elif pose == "especial":                                            # el picado: en el aire, de cabeza
        girar(patas, "x", 1.3, (7.5, 8, 2))
        mover(patas, 0, 4, 4)
        girar(partes, "x", -0.6, (7.5, 18, 0))
        mover(partes, 0, 8, 0)
    return partes


# ================================================================== Hiena Carroñera (Nv 43, fortaleza)

def hiena(pose="quieto"):
    PEL, PEL2, CLA = (182, 154, 106), (154, 126, 84), (212, 192, 150)
    MAN, MAN2, HOC = (62, 48, 36), (44, 34, 26), (40, 32, 30)
    HUESO = (232, 222, 196)
    rnd = _ruido(43)
    manchas = {(rnd.randint(-2, 17), rnd.randint(9, 22), rnd.randint(-8, 14)) for _ in range(140)}

    def pelo(x, y, z):
        if (x, y, z) in manchas or (x, y - 1, z) in manchas:
            return MAN
        return PEL if (x + y + z) % 5 else PEL2

    cu = Parte("cuerpo", None, (7.5, 0, 0))
    # lomo en pendiente: los hombros altos y la grupa baja (la silueta de la hiena)
    for z in range(-8, 15):
        t = (z + 8) / 22.0
        alto = 9 + t * 6
        cu.box(-1, 9, z, 17, int(alto), 1, None)
    cu.v = {k: pelo(*k) for k in cu.v}
    cu.box(0, 8, -6, 15, 1, 20, CLA)                                    # panza
    for z in range(-6, 15):                                             # crin oscura erizada por el lomo
        t = (z + 8) / 22.0
        top = int(9 + t * 6 + 9)
        h = 2 + (1 if z % 2 else 0) + (2 if pose in ("carga", "especial") else 0)
        for y in range(top, top + h):
            cu.put(7, y, z, MAN2 if y > top else MAN)
            if z % 2 == 0:
                cu.put(8, y - 1, z, MAN)
    for i in range(5):                                                  # cicatriz y sarna
        cu.put(16, 15 - i, 4 + i * 2, CICATRIZ)
    for _ in range(14):
        cu.put(rnd.choice([-1, 15]), rnd.randint(11, 18), rnd.randint(-6, 12), (196, 150, 120))
    cu.box(0, 15, 14, 15, 10, 4, PEL)                                   # cuello grueso
    # collar de huesos atado al cuello
    for k in range(18):
        a = math.tau * k / 18
        x, y = 7.5 + math.cos(a) * 8.2, 20 + math.sin(a) * 5.5
        cu.put(x, y, 16, (96, 70, 50))
        if k % 3 == 0:
            cu.box(x - 0.5, y - 2, 17, 1, 3, 1, HUESO); cu.put(x, y - 3, 17, HUESO); cu.put(x + 1, y - 3, 17, HUESO)

    ca = Parte("cabeza", "cuerpo", (7.5, 20, 17))
    ca.bola(7.5, 22, 21, 7.8, 6.8, 6, lambda x, y, z: MAN if (x * 3 + y + z) % 9 == 0 else PEL)
    ca.box(4.5, 17, 24, 6, 6, 5, PEL2)                                  # hocico
    ca.box(5, 18, 28, 5, 5, 2, HOC)                                     # morro negro
    ca.box(6, 22, 29, 3, 1, 1, NEGRO)                                   # nariz
    abierta = pose in ("golpe", "especial")
    if abierta:                                                         # la risa: boca enorme abierta
        ca.box(4, 13, 23, 7, 3, 6, PEL2)                                # mandíbula baja
        ca.box(5, 16, 24, 5, 3, 5, BOCA); ca.box(6, 16, 25, 3, 1, 3, LENGUA)
        for x in (4, 5, 9, 10):
            ca.put(x, 18, 29, BLANCO); ca.put(x, 16, 29, BLANCO)
        ca.box(4, 18, 29, 7, 1, 1, HOC)
        for y in range(10, 14, 2):                                      # baba
            ca.put(5, y, 28, (200, 230, 210)); ca.put(10, y + 1, 27, (200, 230, 210))
    else:
        ca.box(4, 17, 28, 7, 1, 1, HOC)
        ca.put(5, 16, 28, BLANCO); ca.put(9, 16, 28, BLANCO)            # colmillos
        ca.put(6, 15, 27, (200, 230, 210))                              # una gota de baba
    ojo(ca, "ojo_a", 3, 24, 25, OJO_HIENA, 1)
    ojo(ca, "ojo_b", 10, 24, 25, OJO_HIENA, -1)
    for x, d in ((3, 1), (10, -1)):
        ca.put(x, 26 if d > 0 else 27, 25, MAN2); ca.put(x + 1, 27 if d > 0 else 26, 25, MAN2)
    orejas = []
    for i, x in enumerate((1.5, 11.5)):                                  # orejas grandes y redondas
        o = Parte("oreja_" + "ab"[i], "cabeza", (x + 1.5, 27, 20))
        o.bola(x + 1.5, 29.5, 20, 2.2, 3, 1.2, lambda X, Y, Z: MAN2 if Y > 31 else PEL2)
        o.put(x + 1.5, 29, 21, ROSA); o.put(x + 1.5, 28, 21, ROSA)
        orejas.append(o)
    orejas[1].v.pop((13, 31, 20), None); orejas[1].v.pop((13, 32, 20), None)   # oreja derecha rasgada

    co = Parte("cola", "cuerpo", (7.5, 17, -8))
    co.box(7, 15, -10, 2, 3, 2, PEL2); co.box(6, 12, -11, 4, 4, 2, MAN2); co.box(7, 11, -11, 2, 1, 1, MAN2)
    # patas: delanteras largas, traseras cortas (la grupa baja)
    pt = mj.patas_pose(10, 11, -6, PEL, MAN2, 5, pose, garra=(70, 60, 54))
    patas = []
    for n, (v, dz, dy, _a, _p) in pt.items():
        pa = Parte("pata_" + n, "cuerpo", (7.5, 10, 0))
        pa.v = {(x, y + dy, z + dz): c for (x, y, z), c in v.items()}
        if n.startswith("t"):
            pa.v = mj._acortar(pa.v, 1)
        else:                                                           # las de adelante, largas: hombros altos
            lx = -1 if n == "di" else 12
            pa.v = {(x, y + dy, z + dz): c for (x, y, z), c in mj.pata(lx, 11, 13, 5, PEL, MAN2, (70, 60, 54), True).items()}
            pa.v.update({(x, y, z): MAN for (x, y, z) in list(pa.v) if 4 < y < 8 and (x + y) % 3 == 0})
        patas.append(pa)
    partes = [cu, ca, co] + orejas + patas
    girar([cu, ca, co] + orejas, "x", 0.13, (7.5, 9, -8))               # el lomo cae hacia la grupa
    mover([cu, ca, co] + orejas, 0, 1, 0)
    if pose == "camina1":
        girar([co], "y", 0.3, co.piv); mover([ca] + orejas, 0, -1, 0)
    elif pose == "camina2":
        girar([co], "y", -0.3, co.piv)
    elif pose == "carga":                                               # agazapada, cabeza gacha, cola entre las patas
        mover([cu, ca, co] + orejas, 0, -2, 0)
        girar([ca] + orejas, "x", -0.35, ca.piv)
        girar([co], "x", -0.6, co.piv)
        for p in patas:
            p.v = mj._acortar(p.v, 2)
    elif pose == "golpe":                                               # mordisco: se lanza con la boca abierta
        girar([ca] + orejas, "x", -0.15, ca.piv)
        mover([ca] + orejas, 0, -1, 3)
        girar(partes, "x", -0.12, (7.5, 10, 5))
    elif pose == "especial":                                            # se ríe: sentada, cabeza al cielo
        girar([ca] + orejas, "x", 0.75, ca.piv)
        girar([cu, ca, co] + orejas, "x", 0.32, (7.5, 9, -8))
        mover([cu, ca, co] + orejas, 0, -5, 1)
        for p in patas:
            if p.n.startswith("pata_t"):
                p.v = mj._acortar(p.v, 5)
    return partes


# ================================================================== Armadillo Acorazado (Nv 48, fortaleza)

def armadillo(pose="quieto"):
    PLACA, PLACA2, PLACA3 = (78, 68, 64), (102, 90, 82), (56, 48, 46)
    PIEL, PIEL2 = (176, 140, 128), (146, 112, 102)
    GARRA = (40, 34, 32)
    rnd = _ruido(47)

    def caparazon(cx, cy, cz, rx, ry, rz):
        def col(x, y, z):
            banda = (z - int(cz) + 40) % 4
            if banda == 0:
                return LAVA if (x * 5 + y * 3) % 7 == 0 else LAVA2 if (x + y) % 11 == 0 else PLACA3
            cel = ((x + 40) // 2 + (y + 40) // 2) % 2
            return PLACA2 if cel else PLACA
        return col

    cu = Parte("cuerpo", None, (7.5, 0, 0))
    bola_mode = pose == "especial"
    if bola_mode:                                                       # hecho bola: una esfera de placas que rueda
        cu.bola(7.5, 12, 2, 12, 12, 12, caparazon(7.5, 12, 2, 12, 12, 12))
        for k in range(10):                                             # grietas de lava en espiral
            a = k * 0.62
            cu.put(7.5 + math.cos(a) * 12, 12 + math.sin(a) * 12, 2 + (k - 5) * 1.6, LAVA)
        ca = Parte("cabeza", "cuerpo", (7.5, 12, 12))
        ca.box(6, 9, 13, 4, 4, 2, PLACA2)                               # la cabeza escondida, solo el escudo
        ojo(ca, "ojo_a", 6, 11, 14, OJO_ARMADILLO, 1)
        ca.v[(7, 11, 14)] = OJO_ARMADILLO; ca.v[(7, 12, 14)] = OJO_ARMADILLO
        co = Parte("cola", "cuerpo", (7.5, 4, -9))
        co.box(7, 2, -10, 2, 3, 2, PLACA3)
        orejas = []
        partes = [cu, ca, co]
        return partes
    # caparazón en domo con bandas móviles y grietas de lava entre ellas
    cu.bola(7.5, 11, 1, 10, 10, 13.5, caparazon(7.5, 11, 1, 10, 10, 13.5), solo=lambda x, y, z: y >= 6)
    cu.bola(7.5, 7, 1, 8.5, 2, 12, PIEL2)                               # panza blanda
    for z in range(-11, 14, 4):                                         # borde de las bandas que sobresale
        for x in range(-2, 18):
            for y in range(6, 9):
                if (x - 7.5) ** 2 / 100 + (z - 1) ** 2 / 182 < 1.1 and (x < 0 or x > 15):
                    cu.put(x, y, z, PLACA3)
    for _ in range(26):                                                 # remaches de roca sobre las placas
        x, y, z = rnd.randint(0, 15), rnd.randint(14, 20), rnd.randint(-10, 12)
        if (x, y, z) in cu.v:
            cu.put(x, y + 1, z, PLACA2)
    # escudo de la nuca (sobre el cuello) y escudo de la grupa
    cu.bola(7.5, 13, 13, 6, 5, 2.5, caparazon(7.5, 13, 13, 6, 5, 2.5))
    ca = Parte("cabeza", "cuerpo", (7.5, 10, 14))
    ca.box(4, 7, 14, 8, 7, 6, PIEL)                                     # cráneo
    ca.bola(7.5, 13.5, 17, 4.5, 1.6, 3.5, caparazon(7.5, 13.5, 17, 4.5, 1.6, 3.5))   # placa de la frente
    ca.box(5.5, 6, 20, 5, 4, 6, PIEL)                                   # hocico largo y fino
    ca.box(6, 6, 26, 4, 3, 1, PIEL2)
    ca.put(6, 8, 27, NEGRO); ca.put(9, 8, 27, NEGRO)                    # narinas
    if pose in ("golpe", "carga"):
        ca.box(6, 5, 21, 4, 1, 5, BOCA); ca.put(7, 5, 25, LENGUA); ca.put(8, 5, 26, LENGUA)
    ojo(ca, "ojo_a", 3, 11, 20, OJO_ARMADILLO, 1)
    ojo(ca, "ojo_b", 11, 11, 20, OJO_ARMADILLO, -1)
    orejas = []
    for i, x in enumerate((4.5, 10.5)):                                 # orejas largas de conejo, de cuero
        o = Parte("oreja_" + "ab"[i], "cabeza", (x, 14, 16))
        o.box(x - 1, 14, 15, 2, 7, 2, PIEL2); o.box(x - 0.5, 15, 17, 1, 5, 1, ROSA)
        o.put(x - 1 + i, 21, 15, PIEL2)
        orejas.append(o)
    co = Parte("cola", "cuerpo", (7.5, 9, -12))
    for i in range(8):                                                  # cola de anillos que se afina
        r = 2.6 - i * 0.28
        co.bola(7.5, 9 - i * 0.6, -13 - i * 1.8, r, r, 1.1, PLACA if i % 2 else PLACA3)
    co.put(7.5, 4, -27, LAVA)                                           # la punta: una brasa
    patas = []
    for n, lx, z0 in (("di", 0, 8), ("dd", 11, 8), ("ti", 0, -9), ("td", 11, -9)):
        pa = Parte("pata_" + n, "cuerpo", (lx + 2, 6, z0 + 2))
        pa.box(lx, 0, z0, 5, 7, 5, PIEL2)
        pa.box(lx, 4, z0, 5, 3, 5, PLACA3)
        for x in range(lx, lx + 5, 2):                                  # garras de excavar, enormes
            pa.box(x, 0, z0 + 5, 1, 1, 3 if n[0] == "d" else 2, GARRA)
        patas.append(pa)
    partes = [cu, ca, co] + orejas + patas
    if pose == "camina1":
        mover(de(partes, "pata_di", "pata_td"), 0, 1, 2); girar([co], "y", 0.2, co.piv)
    elif pose == "camina2":
        mover(de(partes, "pata_dd", "pata_ti"), 0, 1, 2); girar([co], "y", -0.2, co.piv)
    elif pose == "carga":                                               # empieza a enrollarse: cabeza adentro
        girar([ca] + orejas, "x", -0.7, ca.piv)
        mover([ca] + orejas, 0, -1, -3)
        girar([co], "x", 0.8, co.piv)
        mover([cu, ca, co] + orejas, 0, -2, 0)
    elif pose == "golpe":                                               # se para en dos patas y zarpea
        girar([cu, ca, co] + orejas + de(partes, "pata_di", "pata_dd"), "x", 0.75, (7.5, 4, -6))
        mover(de(partes, "pata_di", "pata_dd"), 0, 3, 2)
    return partes


# ================================================================== Cangrejo Ermitaño Colosal (Nv 53, pasos)

def cangrejo(pose="quieto"):
    CAN, CAN2, CAN3 = (222, 92, 52), (184, 62, 40), (246, 140, 90)
    PUNTA = (58, 40, 40)
    CONCHA, CONCHA2, CONCHA3 = (232, 212, 178), (176, 132, 90), (206, 180, 140)
    ALGA, ALGA2, CORAL, CORAL2, PERCEBE = (70, 140, 80), (50, 110, 64), (250, 120, 150), (255, 170, 120), (238, 238, 228)
    MADERA = (110, 78, 50)
    rnd = _ruido(53)
    cu = Parte("cuerpo", None, (7.5, 0, 0))

    # la caracola: una espiral cónica que sube hacia atrás
    escondido = pose == "especial"
    cx, cy, cz = 7.5, 14, -4
    for i in range(52):
        t = i / 51
        ang = t * math.tau * 2.4
        r = 10.5 * (1 - t) + 1.5
        p = (cx + math.cos(ang) * (1 - t) * 3, cy + t * 15 + math.sin(ang) * 1.5, cz - t * 9 + math.sin(ang) * (1 - t) * 3)

        def concha(x, y, z, t=t):
            if abs(math.sin((y + z * 0.7) * 1.1)) < 0.18:
                return CONCHA2                                         # rayas de la espiral
            return CONCHA if (x + y) % 5 else CONCHA3
        cu.bola(p[0], p[1], p[2], r, r * 0.9, r, concha)
    cu.bola(7.5, 11, 3, 8.5, 7.5, 3.5, (60, 40, 40))                    # la boca de la caracola (oscura)
    cu.bola(7.5, 11, 4.5, 9.5, 8.5, 1.5, CONCHA3, solo=lambda x, y, z: (x - 7.5) ** 2 / 72 + (y - 11) ** 2 / 56 > 0.7)
    # lo que se le pegó: algas que cuelgan, corales, percebes y una tabla de un barco
    for _ in range(40):
        x, y, z = rnd.uniform(-2, 17), rnd.uniform(10, 28), rnd.uniform(-14, 2)
        k = (int(x), int(y), int(z))
        if k in cu.v:
            r0 = rnd.random()
            if r0 < 0.35:
                for d in range(rnd.randint(2, 5)):
                    cu.put(x, y - d, z, ALGA if d % 2 else ALGA2)
            elif r0 < 0.6:
                cu.put(x, y + 1, z, CORAL); cu.put(x, y + 2, z, CORAL2); cu.put(x + 1, y + 2, z, CORAL)
            else:
                cu.put(x, y + 1, z, PERCEBE)
    cu.box(13, 20, -12, 2, 9, 1, MADERA); cu.box(13, 23, -13, 2, 1, 3, (150, 150, 150))   # tablón con un clavo
    for k in range(6):                                                  # cadena oxidada de un ancla
        cu.put(1 - k * 0.2, 22 - k * 1.5, -6 + k * 0.3, (140, 90, 60))

    ca = Parte("cabeza", "cuerpo", (7.5, 11, 6))
    patas = []
    if not escondido:
        ca.bola(7.5, 10, 8, 7, 4, 4.5, lambda x, y, z: CAN if (x + z) % 4 else CAN2)   # cefalotórax
        ca.box(5, 8, 12, 6, 2, 1, CAN3)                                 # boca con piezas que se mueven
        for x in (6, 8):
            ca.put(x, 7, 13, CAN2); ca.put(x + 1, 6, 13, CAN2)
        for i, x in enumerate((5, 9)):                                   # ojos en pedúnculos
            ca.box(x, 13, 9, 2, 5, 2, CAN2)
            ca.box(x, 18, 9, 2, 2, 2, (30, 30, 36))
            ojo(ca, "ojo_" + "ab"[i], x, 18, 11, OJO_CANGREJO, 1 if i == 0 else -1)
    orejas = []
    if not escondido:
        for i, x in enumerate((6, 9)):                                   # antenas largas (las "orejas")
            o = Parte("oreja_" + "ab"[i], "cabeza", (x, 13, 12))
            o.tubo([(x, 13, 12), (x + (-4 if i == 0 else 4), 19, 17), (x + (-7 if i == 0 else 7), 22, 23)], [0.5, 0.5, 0.5], CAN3)
            orejas.append(o)
    # tenazas: la derecha gigante (la que golpea), la izquierda chica
    tenazas = []
    for i, (lado, tam) in enumerate((("a", 0.65), ("b", 1.0))):
        s = -1 if lado == "a" else 1
        bx = 2 if lado == "a" else 13
        t_ = Parte("ala_" + lado, "cuerpo", (bx, 9, 9))                  # se animan como "alas": se abren y cierran
        t_.tubo([(bx, 9, 9), (bx + s * 4 * tam, 8, 13), (bx + s * 3 * tam, 9, 17)], [2 * tam, 2.2 * tam, 2.4 * tam],
                lambda x, y, z: CAN if (x + y) % 3 else CAN2)
        px, pz = bx + s * 3 * tam, 17 + 6 * tam
        t_.bola(px, 9 + tam, pz, 3.5 * tam + 0.8, 3 * tam + 0.8, 5 * tam + 0.6, lambda x, y, z: CAN if (y + z) % 4 else CAN3)
        t_.box(px - 2 * tam, 6, pz + 3 * tam, 4 * tam + 1, 2, 4 * tam, CAN2)   # dedo de abajo
        for z in range(int(pz + 3 * tam), int(pz + 7 * tam) + 1):
            t_.put(px, 9 + tam * 2.5, z, CAN3)
            t_.put(px - s, 9 + tam * 2.5, z, PUNTA if z > pz + 5 * tam else CAN3)
        if lado == "b":
            for k in range(4):                                          # verrugas y percebes en la tenaza grande
                t_.put(px + rnd.uniform(-3, 3), 12 + rnd.uniform(-1, 2), pz + rnd.uniform(-3, 3), PERCEBE)
        tenazas.append(t_)
    # seis patas articuladas (tres por lado) con punta oscura
    for i in range(3):
        for s, bx in ((-1, 1), (1, 14)):
            pa = Parte(f"pata_{i}{'ab'[s > 0]}", "cuerpo", (bx, 8, 6 - i * 4))
            z0 = 6 - i * 4
            pa.tubo([(bx, 8, z0), (bx + s * 6, 11, z0 + 1), (bx + s * 9, 2, z0 + 2), (bx + s * 10, 0, z0 + 2)],
                    [1.3, 1.1, 0.9, 0.6], lambda x, y, z: PUNTA if y < 2 else (CAN if (x + y) % 3 else CAN2))
            patas.append(pa)
    co = Parte("cola", "cuerpo", (7.5, 22, -12))                         # algas largas que cuelgan de atrás y se mecen
    for k, x in enumerate((3, 7, 11)):
        co.tubo([(x, 24, -12 - k), (x + 1, 18, -15 - k), (x, 12, -16 - k)], [0.6, 0.6, 0.5], ALGA if k % 2 else ALGA2)
    partes = [cu, ca, co] + orejas + tenazas + patas
    if pose == "camina1":
        for p in patas:
            if p.n[-2] in "02" and p.n[-1] == "a" or p.n[-2] == "1" and p.n[-1] == "b":
                mover([p], 0, 1, 1)
    elif pose == "camina2":
        for p in patas:
            if p.n[-2] in "02" and p.n[-1] == "b" or p.n[-2] == "1" and p.n[-1] == "a":
                mover([p], 0, 1, 1)
    elif pose == "carga":                                                # alza la tenaza grande
        girar([tenazas[1]], "x", 0.9, tenazas[1].piv)
        mover([tenazas[1]], 0, 2, -1)
        girar([tenazas[0]], "x", 0.3, tenazas[0].piv)
    elif pose == "golpe":                                                # tenazazo de arriba abajo
        girar([tenazas[1]], "x", -0.25, tenazas[1].piv)
        mover([tenazas[1]], 0, -1, 3)
        mover([cu, ca, co] + orejas, 0, -1, 1)
    elif pose == "especial":                                             # metido en la caracola: la tenaza tapa la boca
        for p in patas:
            p.v = {k: c for k, c in p.v.items() if k[2] < 5}
        mover(patas, 0, 0, -3)
        partes = [p for p in partes if p.n != "ala_a"]
        tenazas[1].v = {k: c for k, c in tenazas[1].v.items()}
        mover([tenazas[1]], -5, 1, -8)
        girar([tenazas[1]], "y", 0.4, tenazas[1].piv)
    return partes


# ================================================================== Pantera de la Selva (Nv 57, selva)

def pantera(pose="quieto"):
    NEG, NEG2, ROSETA = (28, 26, 34), (38, 36, 46), (48, 46, 60)
    HOC, BIGOTE = (46, 42, 52), (230, 230, 236)
    rnd = _ruido(57)
    rosetas = set()
    for _ in range(46):                                                 # rosetas que solo se ven con luz
        x, y, z = rnd.randint(-2, 17), rnd.randint(9, 20), rnd.randint(-8, 16)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if (dx, dy) != (0, 0):
                rosetas.add((x + dx, y + dy, z))

    def pelo(x, y, z):
        if (x, y, z) in rosetas:
            return ROSETA
        return NEG if (x + y * 2 + z) % 6 else NEG2

    cu = Parte("cuerpo", None, (7.5, 0, 0))
    cu.box(-2, 9, -8, 19, 11, 26, None)
    cu.v = {k: pelo(*k) for k in cu.v}
    cu.bola(7.5, 17, 13, 9.5, 6.5, 6, pelo)                             # hombros musculosos
    cu.bola(7.5, 15, -5, 9, 6, 6, pelo)                                 # ancas
    cu.box(0, 8, -6, 15, 1, 22, NEG2)
    cu.box(0, 14, 16, 15, 9, 5, NEG)                                    # cuello
    for i in range(5):                                                  # tres zarpazos viejos en el costado
        cu.put(17, 16 - i, 2 + i, CICATRIZ); cu.put(17, 16 - i, 5 + i, CICATRIZ)
    ca = Parte("cabeza", "cuerpo", (7.5, 19, 19))
    ca.bola(7.5, 21, 23, 7.2, 5.8, 5, lambda x, y, z: NEG if (x + y) % 5 else NEG2)
    ca.box(4, 16, 26, 7, 5, 5, NEG2)                                    # hocico
    ca.box(6, 19, 30, 3, 2, 1, HOC); ca.put(7, 20, 31, (70, 60, 72))    # nariz
    abierta = pose in ("golpe", "carga")
    if abierta:                                                         # rugido: colmillos largos
        ca.box(4, 13, 25, 7, 3, 5, NEG2)
        ca.box(5, 16, 26, 5, 2, 4, BOCA); ca.box(6, 16, 27, 3, 1, 2, LENGUA)
        for x in (5, 9):
            for y in (15, 16, 17):
                ca.put(x, y, 30, BLANCO)
            ca.put(x, 14, 29, BLANCO)
    else:
        ca.box(5, 16, 30, 5, 1, 1, NEGRO)
        ca.put(5, 15, 30, BLANCO); ca.put(9, 15, 30, BLANCO)
    for s, x in ((-1, 4), (1, 10)):                                     # bigotes blancos largos
        for k in range(3):
            ca.tubo([(x, 18 - k, 30), (x + s * 7, 18 - k * 1.5 + 1, 29)], [0.3, 0.3], BIGOTE)
    ojo(ca, "ojo_a", 2, 22, 27, OJO_PANTERA, 1)
    ojo(ca, "ojo_b", 11, 22, 27, OJO_PANTERA, -1)
    for x, d in ((2, 1), (11, -1)):
        ca.put(x, 24 if d > 0 else 25, 27, NEG2); ca.put(x + 1, 25 if d > 0 else 24, 27, NEG2)
    orejas = []
    for i, x in enumerate((2, 11)):                                     # orejas redondas
        o = Parte("oreja_" + "ab"[i], "cabeza", (x + 1, 26, 21))
        o.bola(x + 1, 27.5, 21, 2, 2.3, 1.2, NEG)
        o.put(x + 1, 27, 22, (90, 60, 80))
        orejas.append(o)
    co = Parte("cola", "cuerpo", (7.5, 17, -8))
    cp = Parte("cola_punta", "cola", (7.5, 9, -18))
    co.tubo([(7.5, 17, -8), (7.5, 13, -13), (7.5, 9, -18)], [1.9, 1.7, 1.5], pelo)
    cp.tubo([(7.5, 9, -18), (7.5, 9, -24), (7.5, 13, -28), (8, 17, -28)], [1.5, 1.4, 1.3, 1.2], lambda x, y, z: NEG2)
    pt = mj.patas_pose(9, 13, -5, NEG, NEG2, 5, pose, garra=(200, 200, 210))
    patas = []
    for n, (v, dz, dy, _a, _p) in pt.items():
        pa = Parte("pata_" + n, "cuerpo", (7.5, 9, 0))
        pa.v = {(x, y + dy, z + dz): c for (x, y, z), c in v.items()}
        patas.append(pa)
    partes = [cu, ca, co, cp] + orejas + patas
    if pose == "camina1":
        girar([co, cp], "y", 0.25, co.piv); mover([ca] + orejas, 0, -1, 0)
    elif pose == "camina2":
        girar([co, cp], "y", -0.25, co.piv)
    elif pose == "carga":                                               # se agazapa, lista para saltar
        mover([cu, ca, co, cp] + orejas, 0, -4, 0)
        girar([ca] + orejas, "x", -0.25, ca.piv)
        for p in patas:
            p.v = mj._acortar(p.v, 4 if p.n[5] == "d" else 3)
        girar([co, cp], "x", 0.5, co.piv)
    elif pose == "golpe":                                               # salta con las garras al frente
        girar(de(partes, "pata_di", "pata_dd"), "x", 1.0, (7.5, 9, 15))
        mover(de(partes, "pata_di", "pata_dd"), 0, 2, 2)
        girar([cu, ca, co, cp] + orejas + de(partes, "pata_di", "pata_dd"), "x", 0.35, (7.5, 9, -5))
    elif pose == "especial":                                            # el acecho: pegada al suelo, solo brillan los ojos
        mover([cu, ca, co, cp] + orejas, 0, -6, 0)
        for p in patas:
            p.v = mj._acortar(p.v, 6)
        girar([co, cp], "x", -0.3, co.piv)
    return partes


ANIMALES = {"aguila": (aguila, True, (96, 64, 42), (70, 46, 30)),
            "hiena": (hiena, True, (182, 154, 106), (62, 48, 36)),
            "armadillo": (armadillo, False, (176, 140, 128), (146, 112, 102)),
            "cangrejo": (cangrejo, False, (184, 62, 40), (58, 40, 40)),
            "pantera": (pantera, True, (28, 26, 34), (38, 36, 46))}


def partes_de(base, pose):
    fn = ANIMALES[base][0]
    ps = fn(pose)
    for p in ps:                                       # las patas y lo que no tiene padre propio van al cuerpo
        if p.n.startswith("pata_"):
            p.padre = None
    cuerpo = next(p for p in ps if p.n == "cuerpo")
    for p in [q for q in ps if q.n.startswith("pata_")]:
        cuerpo.v.update(p.v)
    ps = [p for p in ps if not p.n.startswith("pata_")]
    for p in ps:
        p.v = {k: c for k, c in p.v.items() if c is not None}
    return ps


def plano(base, pose):
    v = {}
    for p in partes_de(base, pose):
        v.update(p.v)
    m = vx.Model()
    m.v = v
    return m


# ------------------------------------------------------------------ Lince, Lobo y Jabalí en partes (sin silla)

def salvaje_rig(base, pose):
    """El diseño de herramientas/minijefes_monturas.py partido en cuerpo, cabeza, orejas, cola y párpados."""
    datos = mv.SALVAJE[base]
    v, et = mv._etiquetado(mj, base, pose)
    v0, et0 = mv._etiquetado(mj, base, "quieto")
    cab = [k for k in v if et.get(k) == "cabeza"]
    cab0 = [k for k in v0 if et0.get(k) == "cabeza"]
    dy = int(round(np.mean([k[1] for k in cab]) - np.mean([k[1] for k in cab0])))
    r = mv.Rig()
    r.peludo = True
    r.glow = set(mj.GLOW) | set(mv.hd().GLOW)
    for k, c in v.items():
        n = et.get(k, "cuerpo")
        if n == "cabeza" and k[1] >= datos["oreja"] + dy:
            n = "oreja_a" if k[0] < 7.5 else "oreja_b"
        elif n not in ("cabeza", "cola"):
            n = "cuerpo"
        r.put(n, *k, c)
    cab = [k for k, n in r.parte.items() if n == "cabeza"]
    r.nueva("cabeza", "cuerpo", (7.5, min(k[1] for k in cab) + 3.0, min(k[2] for k in cab) + 1.0))
    for n in ("oreja_a", "oreja_b"):
        o = [k for k, p in r.parte.items() if p == n]
        if o:
            r.nueva(n, "cabeza", (float(np.mean([k[0] for k in o])) + 0.5, float(min(k[1] for k in o)),
                                  float(np.mean([k[2] for k in o])) + 0.5))
    co = [k for k, p in r.parte.items() if p == "cola"]
    if co:
        r.nueva("cola", "cuerpo", (float(np.mean([k[0] for k in co])) + 0.5, float(np.mean([k[1] for k in co])) + 0.5,
                                   float(max(k[2] for k in co)) + 1.0))
    r.nueva("parpados", "cabeza", r.pivote["cabeza"])
    for (x, y, z) in datos["ojos"]:
        r.ojos.append((x, y + dy, z, datos["piel"], datos["pestana"]))
    return r


# ------------------------------------------------------------------ salida

def _centro(v):
    xs = [k[0] for k in v]; zs = [k[2] for k in v]
    return ((min(xs) + max(xs) + 1) / 2.0, (min(zs) + max(zs) + 1) / 2.0)


def exportar_rig(mid, rigs):
    """rigs: {pose: Rig}. Escribe los .glb en partes (centro y suelo del cuadro quieto) y el ligero."""
    v0 = mv.plano(rigs["quieto"])
    centro = _centro(v0)
    y0 = min(k[1] for k in v0)
    mv.CENTRO = centro
    carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
    os.makedirs(carpeta, exist_ok=True)
    for pose, r in rigs.items():
        if y0:
            r.v = {(x, y - y0, z): c for (x, y, z), c in r.v.items()}
            r.parte = {(x, y - y0, z): p for (x, y, z), p in r.parte.items()}
            r.pivote = {n: (p[0], p[1] - y0, p[2]) for n, p in r.pivote.items()}
            r.ojos = [(x, y - y0, z, a, b) for (x, y, z, a, b) in r.ojos]
        r.pivote["cuerpo"] = (centro[0], 0.0, centro[1])
        partes = mv.mallas(r)
        nombre = "modelo" if pose == "quieto" else pose
        mv.escribir_glb(os.path.join(carpeta, nombre + ".glb"), r, partes)
        print("ok", mid, pose, "partes", len(partes), "tri", sum(len(p[4]) for p in partes.values()) // 3)
    hd = mv.hd()
    v = {(x, y - y0, z): c for (x, y, z), c in v0.items()}
    P, N, T, C, I = mj._construir(hd, v, centro, mid, 1)
    bajo = os.path.join(RAIZ, "arte3d", "monstruos_bajo", mid)
    os.makedirs(bajo, exist_ok=True)
    hd.ex.escribir_glb(os.path.join(bajo, "modelo.glb"), mid, P, N, T, C, I)


def exportar():
    hd = mv.hd()
    hd.GLOW |= GLOW | mj.GLOW
    for mid, nombre, base, *_ in NUEVOS:
        if mid in ("hiena_carronera", "aguila_cumbres"):        # ya son otras: carronera_juego.py y valkiria_juego.py
            continue
        fn, peludo, piel, pestana = ANIMALES[base]
        rigs = {pose: rig(partes_de(base, pose), peludo, piel, pestana) for pose in CUADROS}
        exportar_rig(mid, rigs)
    for mid, nombre, base, *_ in mj.MINIJEFES:                  # el lince y el jabalí, ahora en partes (el lobo ya es otro: lobo_feroz_juego.py)
        if mid in mj.FACETADOS:
            continue
        rigs = {pose: salvaje_rig(base, pose) for pose in CUADROS}
        exportar_rig(mid, rigs)


def medidas(base, escala):
    v = plano(base, "quieto").v
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    vox = 1.0 / 24.0
    return ((max(ys) - min(ys) + 1) * vox * escala,
            max(max(xs) - min(xs) + 1, max(zs) - min(zs) + 1) * vox / 2.0 * escala)


def lamina():
    pv2 = mj.mo.pv2
    gato = next(r for r in pv2.RAZAS if r[1] == "maine_coon")
    escala_ref = vx.render(pv2.personaje(gato[0], gato[2], 0), 3)
    filas = []
    for mid, nombre, base, zona, nivel, vel, escala, esp in NUEVOS:
        imgs = [(pose, vx.render(plano(base, pose), 3)) for pose in CUADROS]
        imgs.append(("Maine Coon", escala_ref))
        filas.append((f"{nombre}  ·  Nv {nivel}  ·  especial: {esp}", imgs))
    pad, cab = 30, 46
    ancho = max(sum(i.width for _t, i in f) + pad * (len(f) + 1) for _n, f in filas)
    alto = sum(max(i.height for _t, i in f) + pad * 2 + cab + 24 for _n, f in filas) + pad
    hoja = Image.new("RGBA", (ancho, alto), (238, 230, 214, 255))
    d = ImageDraw.Draw(hoja)
    y = pad
    for nombre, f in filas:
        d.text((pad, y), nombre, fill=(60, 40, 30))
        y += cab
        h = max(i.height for _t, i in f)
        x = pad
        for t, i in f:
            hoja.alpha_composite(i, (x, y + h - i.height))
            d.text((x + 4, y + h + 6), t, fill=(90, 70, 60))
            x += i.width + pad
        y += h + pad + 24
    ruta = os.path.join(RAIZ, "referencias", "minijefes", "minijefes_nuevos.png")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    hoja.convert("RGB").save(ruta)
    print("lámina ->", ruta)


if __name__ == "__main__":
    if not SOLO_LAMINA:
        exportar()
    lamina()
