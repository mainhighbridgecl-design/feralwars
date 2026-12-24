"""Minijefes basados en las monturas: Lince salvaje, Lobo alfa y Jabalí bravo.

Uso:  python3 herramientas/minijefes_monturas.py           (modelos + lámina)
      python3 herramientas/minijefes_monturas.py --lamina  (solo la lámina de muestra)

Son los mismos animales de herramientas/monturas.py, pero salvajes: sin silla, más fieros (cicatrices, colmillos,
garras, ojos que brillan) y con cuadros de animación de verdad (no solo saltitos del pivote):

  arte3d/monstruos/<id>/modelo.glb     quieto (el que usan la web, la vista previa y todo lo demás)
  arte3d/monstruos/<id>/camina1.glb    trote, patas cruzadas a un lado
  arte3d/monstruos/<id>/camina2.glb    trote, al otro lado
  arte3d/monstruos/<id>/carga.glb      se prepara para golpear (agazapado, cabeza baja)
  arte3d/monstruos/<id>/golpe.glb      el golpe (zarpazo, mordisco, cornada)
  arte3d/monstruos/<id>/especial.glb   su ataque especial (salto del lince, aullido del lobo, embestida del jabalí)
  arte3d/monstruos_bajo/<id>/modelo.glb  versión ligera, un solo cuadro (CalidadAuto 3 no anima)
  referencias/minijefes/minijefes_monturas.png  todos los cuadros, la montura al lado y el Maine Coon de escala

Mismo formato que los otros monstruos HD (herramientas/monstruos_hd.py): doble resolución (1 vóxel = 1/48 de bloque),
caras juntas, pelaje sutil y colores que brillan con alfa 0,5. Todos los cuadros comparten el centro y el suelo del
cuadro quieto, así al cambiar de cuadro el modelo no salta. juego3d/combate/monstruo3d.gd los carga si el monstruo
tiene "cuadros": true en juego/datos/monstruos.json (lo pone herramientas/exportar_monstruos.py).
"""
import importlib.util, math, os, random, sys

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


mo = _cargar("monturas", "monturas.py")
vx = mo.vx

CUADROS = ["quieto", "camina1", "camina2", "carga", "golpe", "especial"]
NEGRO, BLANCO, ROSA = (28, 22, 24), (248, 246, 238), (220, 130, 140)
MARFIL = (246, 236, 204)
BOCA = (120, 30, 40)
LENGUA = (214, 92, 110)
CICATRIZ = (232, 176, 168)
# ojos que brillan (alfa 0,5 en el .glb: el shader voxel les pone emisión)
OJO_LINCE = (196, 255, 86)
OJO_LOBO = (255, 150, 40)
OJO_JABALI = (255, 70, 46)
GLOW = {OJO_LINCE, OJO_LOBO, OJO_JABALI}

# id, nombre, función, zona (isla de los gatos; también vive en la equivalente de los perros), nivel, velocidad,
# escala con la que se ve en el juego (el modelo es del tamaño de la montura; el minijefe es más grande)
MINIJEFES = [
    ("lince_salvaje", "Lince salvaje", "lince", "bosque", 12, 3.2, 1.55),
    ("jabali_bravo", "Jabalí bravo", "jabali", "pantano", 18, 2.6, 1.7),
    ("lobo_alfa", "Lobo feroz", "lobo", "montana", 19, 3.0, 1.6),
]
FACETADOS = {"lobo_alfa"}        # ya tienen modelo y animaciones propias (lobo_feroz_juego.py): de acá salen sus datos, pero no se vuelven a escribir de cajas


# ------------------------------------------------------------------ piezas y poses

class Pieza:
    """Grupo de vóxeles que se mueve junto (cabeza, cola, cada pata...)."""

    def __init__(self):
        self.m = vx.Model()

    def box(self, *a):
        self.m.box(*a)

    def put(self, *a):
        self.m.put(*a)


def girar_x(v, ang, py, pz):
    """Gira los vóxeles `v` alrededor del eje X que pasa por (py, pz). ang > 0 levanta el frente (+Z).
    Muestreo inverso: cada vóxel destino toma el color del origen más cercano, así no quedan agujeros."""
    if not v or abs(ang) < 1e-6:
        return dict(v)
    c, s = math.cos(ang), math.sin(ang)
    ys = [k[1] for k in v]; zs = [k[2] for k in v]
    esquinas = [(y, z) for y in (min(ys), max(ys) + 1) for z in (min(zs), max(zs) + 1)]
    ny = [py + (z - pz) * s + (y - py) * c for y, z in esquinas]
    nz = [pz + (z - pz) * c - (y - py) * s for y, z in esquinas]
    xs = sorted({k[0] for k in v})
    out = {}
    for y2 in range(int(math.floor(min(ny))) - 1, int(math.ceil(max(ny))) + 1):
        for z2 in range(int(math.floor(min(nz))) - 1, int(math.ceil(max(nz))) + 1):
            dy, dz = y2 + 0.5 - py, z2 + 0.5 - pz
            y = py + dy * c - dz * s
            z = pz + dy * s + dz * c
            yi, zi = int(math.floor(y)), int(math.floor(z))
            for x in xs:
                col = v.get((x, yi, zi))
                if col is not None:
                    out[(x, y2, z2)] = col
    return out


def mover(v, dx=0, dy=0, dz=0):
    return {(x + dx, y + dy, z + dz): c for (x, y, z), c in v.items()}


def juntar(*grupos):
    out = {}
    for g in grupos:
        out.update(g)
    return out


def pata(lx, z0, alto, ancho, pelo, pie, garra=None, delantera=True):
    """Una pata de `alto` vóxeles desde y = 0, con pie y (si se da) garras blancas al frente."""
    p = Pieza()
    p.box(lx, 0, z0, ancho, alto + 1, 4, pelo)
    p.box(lx, 0, z0, ancho, 2, 5, pie)
    if garra and delantera:
        for x in range(lx, lx + ancho, 2):
            p.put(x, 0, z0 + 5, garra)
    return p.m.v


def patas_pose(alto, delante, detras, pelo, pie, ancho, pose, garra=None, hombro=None, cadera=None):
    """Cuatro patas según la pose. Devuelve {nombre: vóxeles}. hombro/cadera: alto donde se unen al cuerpo (para doblar)."""
    izq, der = -1, 16 - ancho + 1
    base = {"di": (izq, delante, True), "dd": (der, delante, True), "ti": (izq, detras, False), "td": (der, detras, False)}
    out = {}
    for n, (lx, z0, dl) in base.items():
        v = pata(lx, z0, alto, ancho, pelo, pie, garra, dl)
        dz = dy = 0
        ang, piv = 0.0, None
        if pose in ("camina1", "camina2"):
            sentido = 1 if n in ("di", "td") else -1
            if pose == "camina2":
                sentido = -sentido
            dz = 2 * sentido
            dy = 1 if dz > 0 else 0
        out[n] = (v, dz, dy, ang, piv)
    return out


def aplicar(partes):
    """partes: {nombre: (vóxeles, dx, dy, dz, giro, (py, pz))} -> un solo dict de vóxeles."""
    out = {}
    for _n, (v, dx, dy, dz, ang, piv) in partes.items():
        w = girar_x(v, ang, *piv) if piv and ang else v
        out.update(mover(w, dx, dy, dz))
    return out


def girar_todo(partes, ang, py, pz, solo=None):
    """Gira (acumulando) un conjunto de partes alrededor del mismo eje: el cuerpo entero al encabritarse, etc."""
    for n in list(partes):
        if solo is not None and n not in solo:
            continue
        v, dx, dy, dz, a0, piv = partes[n]
        w = girar_x(v, a0, *piv) if piv and a0 else v
        w = mover(w, dx, dy, dz)
        partes[n] = (girar_x(w, ang, py, pz), 0, 0, 0, 0.0, None)


def ojo_fiero(m, x, y, z, iris, hacia_dentro):
    """Ojo de 2x2 que brilla, con ceja oscura inclinada hacia el centro (cara enojada)."""
    m.box(x, y, z, 2, 2, 1, iris)
    m.put(x + (1 if hacia_dentro > 0 else 0), y, z, NEGRO)     # pupila rasgada abajo, hacia el centro


# ------------------------------------------------------------------ Lince salvaje

def lince(pose="quieto"):
    PEL, PEL2, CLA, OSC = (184, 124, 64), (74, 46, 26), (242, 228, 204), (140, 92, 48)
    rnd = random.Random(17)
    # cuerpo
    cu = Pieza(); b = cu.box
    b(-2, 9, -7, 19, 12, 25, PEL)
    b(-1, 8, -6, 17, 1, 23, CLA)
    for _ in range(70):                               # manchas negras más marcadas que en la montura
        x, y, z = rnd.choice([(-2, rnd.randint(10, 19), rnd.randint(-6, 16)), (16, rnd.randint(10, 19), rnd.randint(-6, 16)),
                              (rnd.randint(-1, 15), 20, rnd.randint(-6, 16))])
        cu.put(x, y, z, PEL2)
        if rnd.random() < 0.4:
            cu.put(x, y + 1 if y < 20 else y, z + 1, PEL2)
    for i in range(4):                                # tres zarpazos viejos en el costado izquierdo
        cu.put(-2, 16 - i, 4 + i, CICATRIZ); cu.put(-2, 16 - i, 7 + i, CICATRIZ); cu.put(-2, 17 - i, 10 + i, CICATRIZ)
    b(1, 21, -4, 13, 1, 18, OSC)                      # raya oscura del lomo
    b(0, 13, 15, 15, 9, 6, PEL)                       # cuello (con el cuerpo)
    b(1, 13, 20, 13, 5, 2, CLA)                       # pecho claro
    # cabeza (pivote en el cuello)
    ca = Pieza(); b = ca.box
    b(0, 16, 19, 15, 11, 8, PEL)
    for x in (-3, 15):                                # barbas de las mejillas, grandes y en punta
        b(x, 14, 19, 3, 9, 6, CLA); b(x + (0 if x < 0 else 2), 12, 20, 1, 2, 4, CLA)
        ca.put(x + (0 if x < 0 else 2), 15, 24, PEL2); ca.put(x + (0 if x < 0 else 2), 17, 23, PEL2)
    b(3, 16, 27, 9, 5, 3, CLA)                        # hocico
    b(6, 20, 29, 3, 1, 1, ROSA)                       # nariz
    abierta = pose in ("golpe", "especial")
    if abierta:                                       # boca abierta: mandíbula baja, colmillos arriba y abajo
        b(4, 14, 26, 7, 2, 4, CLA)
        b(5, 16, 28, 5, 2, 2, BOCA); b(6, 16, 28, 3, 1, 1, LENGUA)
        for x in (5, 9):
            ca.put(x, 17, 29, BLANCO); ca.put(x, 16, 30, BLANCO); ca.put(x, 15, 29, BLANCO)
    else:
        b(5, 16, 29, 5, 1, 1, NEGRO)
        ca.put(5, 15, 29, BLANCO); ca.put(9, 15, 29, BLANCO)   # colmillos que asoman
    ojo_fiero(ca.m, 2, 22, 27, OJO_LINCE, 1); ojo_fiero(ca.m, 11, 22, 27, OJO_LINCE, -1)
    ca.put(2, 24, 27, PEL2); ca.put(3, 24, 27, PEL2); ca.put(3, 25, 27, PEL2)       # cejas
    ca.put(12, 24, 27, PEL2); ca.put(11, 24, 27, PEL2); ca.put(11, 25, 27, PEL2)
    for y in range(20, 27):                           # cicatriz que cruza el ojo izquierdo
        ca.put(2 + (y - 20) // 3, y, 27, CICATRIZ)
    for x in (1, 11):                                 # orejas altas con mechones largos
        b(x, 27, 21, 3, 4, 3, PEL); b(x + 1, 27, 22, 1, 3, 1, ROSA)
        b(x + 1, 31, 22, 1, 5, 1, NEGRO); ca.put(x + (0 if x < 7 else 2), 35, 22, NEGRO)
    ca.put(13, 30, 21, PEL2); ca.put(13, 29, 21, PEL2)  # oreja derecha mordida (un hueco oscuro)
    # cola corta con anillo negro
    co = Pieza()
    co.box(5, 17, -10, 5, 4, 3, PEL); co.box(5, 17, -11, 5, 4, 1, NEGRO); co.box(5, 18, -9, 5, 2, 1, PEL2)
    pt = patas_pose(9, 13, -5, PEL, CLA, 5, pose, garra=BLANCO)
    partes = {k: (v, 0, dy, dz, 0.0, None) for k, (v, dz, dy, _a, _p) in pt.items()}
    partes["cuerpo"] = (cu.m.v, 0, 0, 0, 0.0, None)
    partes["cabeza"] = (ca.m.v, 0, 0, 0, 0.0, None)
    partes["cola"] = (co.m.v, 0, 0, 0, 0.0, None)
    if pose == "camina1":
        partes["cola"] = (co.m.v, 0, 1, 0, 0.0, None)
    elif pose == "camina2":
        partes["cabeza"] = (ca.m.v, 0, -1, 0, 0.0, None)
    elif pose == "carga":                             # agazapado: cuerpo bajo, cabeza gacha, cola arriba
        partes["cuerpo"] = (cu.m.v, 0, -4, 0, 0.0, None)
        partes["cola"] = (co.m.v, 0, -2, 0, 0.7, (19, -8))
        partes["cabeza"] = (ca.m.v, 0, -6, 0, -0.22, (18, 18))
        girar_todo(partes, 0.1, 9, -7, solo=("cuerpo", "cabeza"))   # el trasero un poco más alto: listo para saltar
        for n in ("di", "dd"):                        # patas delanteras adelantadas y abiertas
            partes[n] = (_acortar(pt[n][0], 4), 0, 0, 3, 0.0, None)
        for n in ("ti", "td"):
            partes[n] = (_acortar(pt[n][0], 3), 0, 0, -1, 0.0, None)
    elif pose == "golpe":                             # se encabrita y tira el zarpazo con las dos manos
        partes["cabeza"] = (ca.m.v, 0, 0, 0, 0.12, (18, 18))
        girar_todo(partes, 0.42, 9, -4, solo=("cuerpo", "cabeza", "cola", "di", "dd"))
        for n in ("di", "dd"):                        # las manos van al frente, garras afuera
            v, *_ = partes[n]
            partes[n] = (girar_x(v, 0.9, 18, 14), 0, -2, 3, 0.0, None)
        for n in ("ti", "td"):
            partes[n] = (pt[n][0], 0, 0, 1, 0.0, None)
    elif pose == "especial":                          # el salto: estirado en el aire
        partes["cabeza"] = (ca.m.v, 0, 0, 1, 0.1, (18, 18))
        for n in ("cuerpo", "cola", "cabeza"):
            v, dx, dy, dz, a, p = partes[n]
            partes[n] = (v, dx, dy + 5, dz, a, p)
        for n in ("di", "dd"):
            partes[n] = (girar_x(pt[n][0], 1.15, 9, 15), 0, 7, 2, 0.0, None)
        for n in ("ti", "td"):
            partes[n] = (girar_x(pt[n][0], -1.0, 9, -3), 0, 5, -3, 0.0, None)
        girar_todo(partes, 0.12, 14, 5)
    return aplicar(partes)


def _acortar(v, n):
    """Pata más corta (doblada): quita `n` filas del medio, deja el pie en el suelo."""
    out = {}
    for (x, y, z), c in v.items():
        if y < 2:
            out[(x, y, z)] = c
        elif y >= 2 + n:
            out[(x, y - n, z)] = c
    return out


# ------------------------------------------------------------------ Lobo alfa

def lobo(pose="quieto"):
    PEL, PEL2, CLA, MEL, PLATA = (82, 84, 98), (48, 50, 62), (196, 198, 208), (60, 62, 76), (222, 226, 236)
    rnd = random.Random(23)
    cu = Pieza(); b = cu.box
    b(-2, 10, -7, 19, 12, 25, PEL)
    b(-1, 9, -6, 17, 1, 23, CLA)
    for _ in range(50):
        cu.put(rnd.choice([-2, 16]), rnd.randint(11, 21), rnd.randint(-6, 16), PEL2)
    b(-3, 17, 9, 21, 8, 9, MEL)                       # melena del cuello, más grande y desgreñada
    for z in range(9, 18, 2):
        cu.put(-4, 19 + z % 3, z, MEL); cu.put(18, 19 + (z + 1) % 3, z, MEL)
        cu.put(7, 25, z, MEL); cu.put(8, 26, z + 1, MEL)
    b(6, 22, -4, 3, 1, 14, PLATA)                     # raya plateada del alfa por el lomo
    b(6, 25, 10, 3, 1, 8, PLATA)
    b(0, 14, 15, 15, 10, 6, PEL)
    b(1, 13, 19, 13, 6, 2, CLA)                       # pecho claro
    erizado = pose in ("carga", "especial")
    if erizado:                                       # el pelo del lomo se eriza
        for z in range(-6, 9, 2):
            cu.put(7, 22, z, MEL); cu.put(7, 23, z, MEL); cu.put(8, 22, z + 1, MEL)
    ca = Pieza(); b = ca.box
    b(0, 18, 19, 15, 10, 7, PEL)
    b(-1, 19, 20, 2, 6, 5, MEL); b(14, 19, 20, 2, 6, 5, MEL)      # mejillas peludas
    b(3, 18, 26, 9, 5, 6, PEL)                        # hocico largo
    abierta = pose in ("golpe", "especial")
    if abierta:
        b(3, 15, 26, 9, 3, 6, CLA)                    # mandíbula baja
        b(4, 18, 27, 7, 1, 5, BOCA); b(5, 18, 27, 5, 1, 3, LENGUA)
        for x in (3, 4, 10, 11):
            ca.put(x, 19, 31, BLANCO); ca.put(x, 18, 31, BLANCO) if x in (3, 11) else None
        ca.put(3, 17, 31, BLANCO); ca.put(11, 17, 31, BLANCO)
        b(3, 19, 26, 9, 1, 6, PEL)
    else:
        b(3, 18, 26, 9, 2, 6, CLA)
        ca.put(4, 17, 31, BLANCO); ca.put(10, 17, 31, BLANCO)       # colmillos que asoman
    b(6, 22, 31, 3, 2, 1, NEGRO)                      # nariz
    ojo_fiero(ca.m, 2, 24, 26, OJO_LOBO, 1); ojo_fiero(ca.m, 11, 24, 26, OJO_LOBO, -1)
    for x, lado in ((2, 1), (11, -1)):                # cejas enojadas
        ca.put(x, 26 if lado > 0 else 27, 26, PEL2); ca.put(x + 1, 27 if lado > 0 else 26, 26, PEL2)
    for y in range(22, 28):                           # cicatriz sobre el ojo derecho
        ca.put(12 + (y - 22) // 4, y, 26, CICATRIZ)
    for x in (1, 11):                                 # orejas puntiagudas, la izquierda con muesca
        b(x, 28, 21, 3, 3, 3, PEL); b(x + 1, 31, 22, 1, 3, 1, PEL); b(x + 1, 28, 23, 1, 2, 1, ROSA)
    ca.m.v.pop((1, 30, 21), None); ca.m.v.pop((1, 30, 22), None)
    co = Pieza()
    for i in range(7):                                # cola espesa
        co.box(5, 18 - i, -8 - i * 2, 5, 4, 2, PEL if i < 5 else PLATA)
    pt = patas_pose(10, 13, -5, PEL, PEL2, 5, pose, garra=CLA)
    partes = {k: (v, 0, dy, dz, 0.0, None) for k, (v, dz, dy, _a, _p) in pt.items()}
    partes["cuerpo"] = (cu.m.v, 0, 0, 0, 0.0, None)
    partes["cabeza"] = (ca.m.v, 0, 0, 0, 0.0, None)
    partes["cola"] = (co.m.v, 0, 0, 0, 0.0, None)
    if pose == "camina1":
        partes["cola"] = (co.m.v, 0, 1, 0, 0.15, (18, -7))
    elif pose == "camina2":
        partes["cola"] = (co.m.v, 0, 0, 0, -0.1, (18, -7))
        partes["cabeza"] = (ca.m.v, 0, -1, 0, 0.0, None)
    elif pose == "carga":                             # gruñe: cabeza gacha, lomo bajo, cola tiesa
        partes["cabeza"] = (ca.m.v, 0, -3, 0, -0.3, (20, 18))
        partes["cuerpo"] = (cu.m.v, 0, -2, 0, 0.0, None)
        partes["cola"] = (co.m.v, 0, -2, 0, 0.45, (18, -7))
        for n in ("di", "dd", "ti", "td"):
            partes[n] = (_acortar(pt[n][0], 2), 0, 0, 1 if n[0] == "d" else -1, 0.0, None)
    elif pose == "golpe":                             # mordisco: se lanza adelante con la boca abierta
        partes["cabeza"] = (ca.m.v, 0, -1, 3, -0.12, (20, 18))
        girar_todo(partes, -0.14, 10, 5)
        partes["di"] = (pt["di"][0], 0, 0, 3, 0.0, None); partes["dd"] = (pt["dd"][0], 0, 1, 4, 0.0, None)
        partes["ti"] = (pt["ti"][0], 0, 0, -2, 0.0, None); partes["td"] = (pt["td"][0], 0, 0, -3, 0.0, None)
    elif pose == "especial":                          # el aullido: sentado, hocico al cielo
        partes["cabeza"] = (ca.m.v, 0, 1, -2, 0.85, (21, 19))
        girar_todo(partes, 0.45, 10, -6, solo=("cuerpo", "cabeza"))
        for n in ("cuerpo", "cabeza"):                # baja el trasero hasta el suelo
            v, *_ = partes[n]
            partes[n] = (v, 0, -6, 2, 0.0, None)
        partes["cola"] = (_cola_suelo(co.m.v), 0, 0, 0, 0.0, None)
        for n, lx in (("di", -1), ("dd", 12)):        # patas delanteras rectas y más largas (sostienen el pecho)
            partes[n] = (pata(lx, 9, 13, 5, PEL, PEL2, CLA, True), 0, 0, 0, 0.0, None)
        for n, lx in (("ti", -3), ("td", 14)):        # patas de atrás dobladas: muslo grande y pie adelante
            m = Pieza()
            m.box(lx, 1, -6, 5, 9, 9, PEL); m.box(lx, 2, -6, 5, 7, 1, PEL2)
            m.box(lx + 1, 0, 2, 4, 2, 5, PEL2)
            for x in range(lx + 1, lx + 5, 2):
                m.put(x, 0, 7, CLA)
            partes[n] = (m.m.v, 0, 0, 0, 0.0, None)
    return _apoyar_patas(aplicar(partes))


# ------------------------------------------------------------------ Jabalí bravo

def jabali(pose="quieto"):
    PEL, PEL2, CLA, BARRO, CERDA = (78, 56, 44), (44, 32, 26), (120, 92, 72), (132, 104, 74), (32, 24, 20)
    rnd = random.Random(31)
    cu = Pieza(); b = cu.box
    b(-2, 7, -7, 19, 13, 24, PEL)
    b(-3, 9, -4, 21, 9, 18, PEL)
    b(-1, 6, -5, 17, 1, 21, PEL2)
    for _ in range(22):                               # barro seco pegado en los costados
        x = rnd.choice([-3, 17]); y = rnd.randint(8, 13); z = rnd.randint(-4, 12)
        cu.box(x, y, z, 1, rnd.randint(1, 2), rnd.randint(1, 3), BARRO)
    erizado = pose in ("carga", "especial")
    for z in range(-7, 17):                           # cresta de cerdas alta (más alta al enojarse)
        h = 3 + (1 if z % 2 == 0 else 0) + (2 if erizado else 0) - (2 if z < -3 else 0)
        for y in range(20, 20 + max(1, h)):
            cu.put(7, y, z, CERDA)
            if z % 2 == 0:
                cu.put(8, y - 1, z, CERDA)
    for i in range(5):                                # cicatriz en el costado derecho
        cu.put(17, 15 - i, 2 + i * 2, CICATRIZ); cu.put(17, 15 - i, 3 + i * 2, CICATRIZ)
    ca = Pieza(); b = ca.box
    b(0, 9, 16, 15, 11, 8, PEL)
    b(-1, 11, 17, 17, 7, 5, PEL)                      # carrillos
    b(3, 9, 24, 9, 6, 4, CLA)                         # jeta
    b(4, 11, 28, 7, 4, 1, (200, 140, 130))
    ca.put(5, 12, 28, NEGRO); ca.put(9, 12, 28, NEGRO)
    for x in (1, 13):                                 # colmillos enormes que se curvan hacia arriba
        b(x, 10, 25, 1, 2, 3, MARFIL)
        for i, (dy, dz) in enumerate([(2, 27), (3, 28), (4, 28), (5, 28), (6, 27)]):
            ca.put(x, 10 + dy, dz, MARFIL)
            if i < 2:
                ca.put(x + (1 if x < 7 else -1), 10 + dy, dz, MARFIL)
    ojo_fiero(ca.m, 2, 16, 24, OJO_JABALI, 1); ojo_fiero(ca.m, 11, 16, 24, OJO_JABALI, -1)
    for x, d in ((2, 1), (11, -1)):
        ca.put(x, 18 if d > 0 else 19, 24, PEL2); ca.put(x + 1, 19 if d > 0 else 18, 24, PEL2)
    for x in (0, 12):
        b(x, 20, 18, 3, 3, 2, PEL2)                   # orejas
    ca.put(0, 22, 18, PEL)                            # oreja izquierda rota
    co = Pieza()
    co.box(7, 14, -9, 1, 4, 2, PEL2); co.box(7, 13, -10, 2, 1, 1, NEGRO)
    pt = patas_pose(7, 12, -5, PEL2, NEGRO, 5, pose)
    partes = {k: (v, 0, dy, dz, 0.0, None) for k, (v, dz, dy, _a, _p) in pt.items()}
    partes["cuerpo"] = (cu.m.v, 0, 0, 0, 0.0, None)
    partes["cabeza"] = (ca.m.v, 0, 0, 0, 0.0, None)
    partes["cola"] = (co.m.v, 0, 0, 0, 0.0, None)
    if pose == "camina1":
        partes["cabeza"] = (ca.m.v, 0, 1, 0, 0.0, None)
    elif pose == "camina2":
        partes["cola"] = (co.m.v, 0, 1, 0, 0.0, None)
    elif pose == "carga":                             # escarba el suelo: cabeza baja, una mano levantada atrás
        partes["cabeza"] = (ca.m.v, 0, -2, 1, -0.22, (14, 16))
        partes["di"] = (pt["di"][0], 0, 3, -3, 0.0, None)
        partes["cola"] = (co.m.v, 0, 2, 0, 0.0, None)
        partes["cuerpo"] = (cu.m.v, 0, -1, 0, 0.0, None)
    elif pose == "golpe":                             # cornada hacia arriba con los colmillos
        partes["cabeza"] = (ca.m.v, 0, 1, 1, 0.5, (13, 16))
        girar_todo(partes, 0.12, 7, -5, solo=("cuerpo", "cabeza", "di", "dd"))
    elif pose == "especial":                          # embestida: galope, cabeza baja y adelante
        partes["cabeza"] = (ca.m.v, 0, -2, 2, -0.32, (14, 16))
        partes["di"] = (girar_x(pt["di"][0], 0.7, 7, 14), 0, 2, 2, 0.0, None)
        partes["dd"] = (girar_x(pt["dd"][0], 0.5, 7, 14), 0, 2, 1, 0.0, None)
        partes["ti"] = (girar_x(pt["ti"][0], -0.6, 7, -3), 0, 1, -2, 0.0, None)
        partes["td"] = (girar_x(pt["td"][0], -0.8, 7, -3), 0, 1, -3, 0.0, None)
        partes["cola"] = (co.m.v, 0, 2, 0, 0.0, None)
        girar_todo(partes, -0.1, 8, 5)
    return _apoyar_patas(aplicar(partes))


def _apoyar_patas(v):
    return v


def _cola_suelo(v):
    """La cola del lobo sentado: tendida en el suelo hacia atrás."""
    out = {}
    for (x, y, z), c in v.items():
        out[(x, max(0, y - 12) + (y - min(k[1] for k in v)) // 3, z - 2)] = c
    return out


ANIMALES = {"lince": lince, "lobo": lobo, "jabali": jabali}


def cuadro(base, pose):
    m = vx.Model()
    m.v = ANIMALES[base](pose)
    return m


# ------------------------------------------------------------------ salida

def _hd():
    return _cargar("monstruos_hd", "monstruos_hd.py")


def exportar():
    hd = _hd()
    ex = hd.ex
    hd.GLOW |= GLOW
    for mid, nombre, base, *_ in MINIJEFES:
        if mid in FACETADOS:
            continue
        quieto = cuadro(base, "quieto").v
        _v, centro = hd.normalizar(quieto)
        y0 = min(k[1] for k in quieto)
        hd.PELUDOS.add(mid)
        carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
        os.makedirs(carpeta, exist_ok=True)
        for pose in CUADROS:
            v = {(x, y - y0, z): c for (x, y, z), c in cuadro(base, pose).v.items()}
            P, N, T, C, I = _construir(hd, v, centro, mid, hd.F)
            nombre_arch = "modelo" if pose == "quieto" else pose
            ex.escribir_glb(os.path.join(carpeta, nombre_arch + ".glb"), f"{mid}_{pose}", P, N, T, C, I)
            print("ok", mid, pose, "tri", len(I) // 3)
        v = {(x, y - y0, z): c for (x, y, z), c in quieto.items()}
        P, N, T, C, I = _construir(hd, v, centro, mid, 1)
        bajo = os.path.join(RAIZ, "arte3d", "monstruos_bajo", mid)
        os.makedirs(bajo, exist_ok=True)
        ex.escribir_glb(os.path.join(bajo, "modelo.glb"), mid, P, N, T, C, I)


def _construir(hd, v, centro, mid, f):
    """Como monstruos_hd.construir pero con el centro fijo (el del cuadro quieto) para que no salte entre cuadros."""
    w = hd.escalar(v, f) if f > 1 else dict(v)
    w = hd.redondear(w)
    if f > 1:
        w = hd.pelaje(w)
    P, N, T, C, I = hd.eqx.malla_junta(w, (centro[0] * f, centro[1] * f), escala=hd.ex.VOXEL / f)
    C = hd.marcar_glow(C)
    return P, N, T, C, I


def medidas(base, escala):
    """(alto, radio) en bloques, como los calcula exportar_monstruos.py, ya multiplicados por la escala."""
    v = cuadro(base, "quieto").v
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    vox = 1.0 / 24.0
    alto = (max(ys) - min(ys) + 1) * vox
    radio = max(max(xs) - min(xs) + 1, max(zs) - min(zs) + 1) * vox / 2.0
    return alto * escala, radio * escala


def lamina():
    """Una fila por minijefe: la montura de hoy, los seis cuadros y el Maine Coon de escala."""
    pv2 = mo.pv2
    gato = next(r for r in pv2.RAZAS if r[1] == "maine_coon")
    escala_ref = pv2.personaje(gato[0], gato[2], 0)
    filas = []
    for mid, nombre, base, zona, nivel, vel, escala in MINIJEFES:
        montura = dict(mo.MONTURAS)[base](0)[0]
        imgs = [("Montura (hoy)", vx.render(montura, 3))]
        for pose in CUADROS:
            imgs.append((pose, vx.render(cuadro(base, pose), 3)))
        imgs.append(("Maine Coon", vx.render(escala_ref, 3)))
        filas.append((f"{nombre}  ·  Nv {nivel}  ·  {zona}", imgs))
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
    ruta = os.path.join(RAIZ, "referencias", "minijefes", "minijefes_monturas.png")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    hoja.convert("RGB").save(ruta)
    print("lámina ->", ruta)


if __name__ == "__main__":
    if not SOLO_LAMINA:
        exportar()
    lamina()
