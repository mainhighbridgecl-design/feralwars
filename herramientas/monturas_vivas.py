"""Monturas vivas: cada cuadro de cada montura en partes que se mueven solas (herramientas/monturas.py lo usa).

Un .glb por cuadro (arte3d/monturas/<id>/<cuadro>.glb) con nodos en jerarquía, cada uno con su punto de giro:

  cuerpo                 lomo, patas, silla (lo que no se mueve aparte)
    cabeza               gira en el cuello (mira a los lados, cabecea, resopla)
      oreja_a, oreja_b   giran en su base (se mueve una, la otra o las dos)
      parpados           ojos cerrados, escondidos: juego3d/jugador/montura.gd los muestra al parpadear
      narinas            (vacío) de donde sale el humo del dragón
    cola                 se mece
      cola_punta         (dragón) la mitad de atrás, con retraso: la cola ondula
    ala_a, ala_b         (dragón) en tierra: plegadas al costado, bajo las manos del jinete
      ala_a_punta        (dragón, cuadro "vuela") la mano del ala: dedos y membrana de afuera; gira en la muñeca
        punta_a          (vacío) la punta del ala: de ahí sale la estela

Todo en alta resolución (1 vóxel = 1/48 de bloque, como los minijefes): lince, lobo y jabalí con su pelaje;
el dragón sin pelo y con las alas dibujadas directo en alta resolución (dedos, membrana con festones, garras).
Las partes se mallan por separado (con caras juntas) y se tocan un poco: al girar no se ve el hueco.
"""
import importlib.util, json, math, os, struct, sys

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
F = 2                                   # alta resolución: 2 vóxeles por vóxel del diseño
CENTRO = (7.5, 5.5)                     # el de herramientas/monturas.py (centro de la silla)


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    sys.argv = sys.argv[:1]
    spec.loader.exec_module(mod)
    return mod


_hd_mod = None


def hd():
    global _hd_mod
    if _hd_mod is None:
        _hd_mod = _cargar("monstruos_hd", "monstruos_hd.py")
    return _hd_mod


# ------------------------------------------------------------------ armado

class Rig:
    """Vóxeles del diseño con la parte de cada uno, vóxeles extra ya en alta resolución, puntos de giro y párpados."""

    def __init__(self):
        self.v = {}                 # (x, y, z) del diseño -> color
        self.parte = {}             # (x, y, z) del diseño -> nombre de la parte
        self.extra = {}             # nombre -> {(X, Y, Z) alta resolución: color}
        self.padre = {"cuerpo": None}
        self.pivote = {"cuerpo": (CENTRO[0], 0.0, CENTRO[1])}   # en unidades del diseño (pueden ser fracciones)
        self.vacios = {}            # nombre -> (padre, (x, y, z))
        self.ojos = []              # (x, y, z, color del párpado, color de la pestaña): ojo 2x2 mirando a +Z
        self.peludo = False
        self.glow = set()

    def nueva(self, nombre, padre, pivote):
        self.padre[nombre] = padre
        self.pivote[nombre] = pivote

    def box(self, parte, x, y, z, w, h, d, col):
        for i in range(x, x + w):
            for j in range(y, y + h):
                for k in range(z, z + d):
                    self.v[(i, j, k)] = col
                    self.parte[(i, j, k)] = parte

    def put(self, parte, x, y, z, col):
        self.v[(x, y, z)] = col
        self.parte[(x, y, z)] = parte

    def hd_put(self, parte, X, Y, Z, col):
        self.extra.setdefault(parte, {})[(X, Y, Z)] = col

    def de(self, k):
        return self.parte.get(k, "cuerpo")


def _pv(p):
    """Punto del diseño -> metros del modelo (el mismo espacio que exportar_3d.malla con CENTRO)."""
    vox = 1.0 / 24.0
    return np.array([(p[0] - CENTRO[0]) * vox, p[1] * vox, (p[2] - CENTRO[1]) * vox], np.float32)


def mallas(r):
    """{parte: (P, N, T, C, I)} en alta resolución, cada malla relativa a su punto de giro."""
    h = hd()
    w = h.escalar(r.v, F)
    w = h.redondear(w)
    if r.peludo:
        w = h.pelaje(w)
    por_parte = {}
    for (X, Y, Z), c in w.items():
        k = (X // F, Y // F, Z // F)
        if k not in r.parte and k not in r.v:          # pelo nuevo: es de la parte del vóxel de abajo
            k = (X // F, (Y - 1) // F, Z // F)
        por_parte.setdefault(r.de(k), {})[(X, Y, Z)] = c
    for nombre, extra in r.extra.items():
        por_parte.setdefault(nombre, {}).update(extra)
    if r.ojos:                                         # párpados: una lámina delante de cada ojo
        lam = {}
        for (x, y, z, piel, pestana) in r.ojos:
            X0, Y0, Z0 = x * F, y * F, z * F
            for i in range(-1, 2 * F + 1):            # delante del ojo, un poco más ancha que él
                for j in range(-1, 2 * F + 1):
                    lam[(X0 + i, Y0 + j, Z0 + 2 * F)] = pestana if j == 0 else piel
                    borde = i in (-1, 2 * F) or j in (-1, 2 * F)
                    for k in range(Z0, Z0 + 2 * F):   # y por los costados: el ojo que sobresale no asoma
                        if borde and (X0 + i, Y0 + j, k) not in w:
                            lam[(X0 + i, Y0 + j, k)] = piel
        por_parte["parpados"] = lam
    eqx = h.eqx
    s = h.ex.VOXEL / F
    out = {}
    for nombre, vox in por_parte.items():
        if not vox:
            continue
        P, N, T, C, I = eqx.malla_junta(vox, (CENTRO[0] * F, CENTRO[1] * F), escala=s)
        C = np.array(C, np.float32)
        if len(C):
            rgb = np.round(C[:, :3] * 255).astype(int)
            if not r.peludo:
                C[:, 3] = 1.0                          # el dragón: brillan solo sus ojos y las esmeraldas
            for g in r.glow:
                m = (rgb[:, 0] == g[0]) & (rgb[:, 1] == g[1]) & (rgb[:, 2] == g[2])
                C[m, 3] = 0.5                          # el shader voxel hace brillar el alfa 0,5
        piv = nombre if nombre in r.pivote else "cuerpo"
        if nombre == "parpados":
            piv = "cabeza"
        P = np.array(P, np.float32) - _pv(r.pivote[piv])
        out[nombre] = (P, np.array(N, np.float32), np.array(T, np.float32), C, np.array(I, np.uint32))
    return out


def plano(r):
    """El modelo entero en la resolución del diseño (para íconos y la hoja): las partes en alta pasan a su celda."""
    v = dict(r.v)
    for extra in r.extra.values():
        for (X, Y, Z), c in extra.items():
            v[(X // F, Y // F, Z // F)] = c
    return v


# ------------------------------------------------------------------ .glb con jerarquía

def escribir_glb(ruta, r, partes):
    """Un nodo por parte (con malla) y por vacío, colgando de su padre en el lugar de su punto de giro."""
    orden = ["cuerpo"] + [n for n in r.padre if n != "cuerpo" and (n in partes or n == "parpados")]
    orden = [n for n in orden if n in partes or n == "cuerpo"]
    nodos, mallas_gl, vistas, accesos, bloques = [], [], [], [], []
    desplaz = 0

    def agregar(arr, tipo, comp, objetivo, minmax=False, normalizado=False):
        nonlocal desplaz
        datos = arr.tobytes()
        relleno = (-len(datos)) % 4
        vistas.append({"buffer": 0, "byteOffset": desplaz, "byteLength": len(datos), "target": objetivo})
        acc = {"bufferView": len(vistas) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": tipo}
        if normalizado:
            acc["normalized"] = True
        if minmax:
            acc["min"] = [float(v) for v in arr.min(axis=0)]
            acc["max"] = [float(v) for v in arr.max(axis=0)]
        accesos.append(acc)
        bloques.append(datos + b"\0" * relleno)
        desplaz += len(datos) + relleno
        return len(accesos) - 1

    indice = {}
    for n in orden:
        nodo = {"name": n}
        if n in partes:
            P, N, T, C, I = partes[n]
            prim = {"attributes": {"POSITION": agregar(P, "VEC3", 5126, 34962, True),
                                   "NORMAL": agregar(N, "VEC3", 5126, 34962),
                                   "TEXCOORD_0": agregar(T, "VEC2", 5126, 34962),
                                   "COLOR_0": agregar(np.round(C * 255).astype(np.uint8), "VEC4", 5121, 34962, normalizado=True)},
                    "indices": agregar(I, "SCALAR", 5125, 34963), "material": 0}
            mallas_gl.append({"name": n, "primitives": [prim]})
            nodo["mesh"] = len(mallas_gl) - 1
        padre = r.padre.get(n)
        piv = r.pivote[n] if n != "parpados" else r.pivote["cabeza"]
        base = r.pivote[padre] if padre else (CENTRO[0], 0.0, CENTRO[1])
        t = _pv(piv) - _pv(base)
        if np.any(np.abs(t) > 1e-6):
            nodo["translation"] = [float(v) for v in t]
        indice[n] = len(nodos)
        nodos.append(nodo)
    for n, (padre, p) in r.vacios.items():
        if padre not in indice:
            continue
        t = _pv(p) - _pv(r.pivote[padre])
        indice[n] = len(nodos)
        nodos.append({"name": n, "translation": [float(v) for v in t]})
    for n, i in indice.items():
        padre = r.vacios[n][0] if n in r.vacios else (r.padre.get(n) if n != "parpados" else "cabeza")
        if padre is not None and padre in indice:
            nodos[indice[padre]].setdefault("children", []).append(i)
    binario = b"".join(bloques)
    gltf = {
        "asset": {"version": "2.0", "generator": "feral wars monturas_vivas.py"},
        "scene": 0, "scenes": [{"nodes": [indice["cuerpo"]]}],
        "nodes": nodos, "meshes": mallas_gl,
        "materials": [{"name": "voxel", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
        "buffers": [{"byteLength": len(binario)}],
        "bufferViews": vistas, "accessors": accesos,
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    with open(ruta, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binario)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack("<II", len(binario), 0x004E4942))
        f.write(binario)


# ------------------------------------------------------------------ lince, lobo y jabalí (diseño de los minijefes)

# Por animal: alto donde empiezan las orejas (cuadro quieto), ojos 2x2 (x, y, z del frente), color del párpado
# y de la pestaña. Los ojos y las orejas siguen a la cabeza cuando un cuadro la sube o la baja.
SALVAJE = {
    "lince": {"oreja": 27, "ojos": [(2, 22, 27), (11, 22, 27)], "piel": (184, 124, 64), "pestana": (74, 46, 26)},
    "lobo": {"oreja": 28, "ojos": [(2, 24, 26), (11, 24, 26)], "piel": (82, 84, 98), "pestana": (48, 50, 62)},
    "jabali": {"oreja": 20, "ojos": [(2, 16, 24), (11, 16, 24)], "piel": (78, 56, 44), "pestana": (44, 32, 26)},
}


def _etiquetado(mj, base, pose):
    """Corre el diseño del minijefe anotando de qué parte (cabeza, cola, patas, cuerpo) sale cada vóxel."""
    etiquetas = {}
    original = mj.aplicar

    def aplicar(partes):
        out = {}
        for n, (v, dx, dy, dz, ang, piv) in partes.items():
            w = mj.girar_x(v, ang, *piv) if piv and ang else v
            w = mj.mover(w, dx, dy, dz)
            out.update(w)
            for k in w:
                etiquetas[k] = n
        return out

    mj.aplicar = aplicar
    try:
        v = mj.ANIMALES[base](pose)
    finally:
        mj.aplicar = original
    return v, etiquetas


def salvaje(mo, base, pose, silla_args, recorte=None):
    """Rig de lince, lobo o jabalí con su silla. `recorte(v)`: vóxeles a quitar (la cresta del jabalí)."""
    mj = mo._minijefes()
    datos = SALVAJE[base]
    r = Rig()
    r.peludo = True
    r.glow = set(mj.GLOW) | set(hd().GLOW)
    v, et = _etiquetado(mj, base, pose)
    v0, et0 = _etiquetado(mj, base, "quieto")
    cab = [k for k in v if et.get(k) == "cabeza"]
    cab0 = [k for k in v0 if et0.get(k) == "cabeza"]
    dy = int(round(np.mean([k[1] for k in cab]) - np.mean([k[1] for k in cab0])))
    for k, c in v.items():
        n = et.get(k, "cuerpo")
        if n == "cabeza" and k[1] >= datos["oreja"] + dy:
            n = "oreja_a" if k[0] < 7.5 else "oreja_b"
        elif n not in ("cabeza", "cola"):
            n = "cuerpo"
        r.put(n, *k, c)
    if recorte:
        for k in recorte(r.v):
            r.v.pop(k, None)
            r.parte.pop(k, None)
    m = mo.vx.Model()
    m.v = dict(r.v)
    asiento = mo.silla(m, *silla_args)
    for k, c in m.v.items():
        if k not in r.v or r.v[k] != c:
            r.put("cuerpo", *k, c)
    cab = [k for k, n in r.parte.items() if n == "cabeza"]
    ys = [k[1] for k in cab]
    zs = [k[2] for k in cab]
    r.nueva("cabeza", "cuerpo", (7.5, min(ys) + 3.0, min(zs) + 1.0))
    for n in ("oreja_a", "oreja_b"):
        o = [k for k, p in r.parte.items() if p == n]
        r.nueva(n, "cabeza", (float(np.mean([k[0] for k in o])) + 0.5, float(min(k[1] for k in o)),
                              float(np.mean([k[2] for k in o])) + 0.5))
    co = [k for k, p in r.parte.items() if p == "cola"]
    if co:
        r.nueva("cola", "cuerpo", (float(np.mean([k[0] for k in co])) + 0.5, float(np.mean([k[1] for k in co])) + 0.5,
                                   float(max(k[2] for k in co)) + 1.0))
    r.nueva("parpados", "cabeza", r.pivote["cabeza"])
    for (x, y, z) in datos["ojos"]:
        r.ojos.append((x, y + dy, z, datos["piel"], datos["pestana"]))
    return r, asiento


# ------------------------------------------------------------------ Dragón Esmeralda

V1, V2, VD, VL = (52, 160, 84), (40, 140, 72), (24, 92, 50), (120, 210, 120)
ORO, ORO_D, MARFIL, NEGRO = (236, 190, 70), (206, 146, 42), (246, 236, 204), (28, 22, 24)
OJO_DRAGON = (255, 236, 80)
# alas: membrana en cuatro tonos (oscura junto a los huesos, clara hacia el borde), borde dorado verdoso,
# huesos verde muy oscuro con brillo, garras de marfil y una esmeralda en cada muñeca que brilla
MEM_HUESO, MEM, MEM_CLARA, MEM_BORDE = (30, 98, 74), (44, 132, 98), (70, 168, 120), (168, 208, 112)
VENA = (36, 112, 84)
HUESO, HUESO_L = (22, 70, 44), (40, 104, 64)
ESMERALDA = (96, 255, 176)
GLOW_DRAGON = {OJO_DRAGON, ESMERALDA}

# x del costado izquierdo del lomo (-2) y del derecho (16): las alas van por fuera, espejadas en x' = 14 - x
LADO_A, LADO_B = -2, 16


def _espejo_hd(X):
    """Espejo de una columna de alta resolución del lado a al lado b (lomo de x -2 a 16, centro 7)."""
    return 2 * 14 + 1 - X


def _bezier(a, c, b, n=10):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in (i / n for i in range(n + 1))]


def _festones(puntas, centro, hondo=0.32):
    """Borde de la membrana entre puntas de dedos: curvas que se meten hacia `centro` (la muñeca)."""
    borde = []
    for a, b in zip(puntas, puntas[1:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        c = (mid[0] + (centro[0] - mid[0]) * hondo, mid[1] + (centro[1] - mid[1]) * hondo)
        borde += _bezier(a, c, b)[1:]
    return borde


class Lienzo:
    """Dibuja el ala en 2D (en vóxeles de alta resolución) con PIL: membrana, venas y huesos por capas."""

    def __init__(self, u0, v0, u1, v1):
        self.u0, self.v0 = u0, v0
        self.w, self.h = u1 - u0, v1 - v0
        self.mem = Image.new("L", (self.w, self.h), 0)
        self.hueso = Image.new("L", (self.w, self.h), 0)
        self.vena = Image.new("L", (self.w, self.h), 0)
        self.extra = {}                     # (u, v) -> color (garras, esmeralda)

    def _p(self, pts):
        return [(u - self.u0, v - self.v0) for u, v in pts]

    def membrana(self, pts):
        ImageDraw.Draw(self.mem).polygon(self._p(pts), fill=255)

    def linea(self, capa, a, b, ancho):
        d = ImageDraw.Draw(capa)
        d.line(self._p([a, b]), fill=255, width=max(1, int(round(ancho))))
        for p, r in ((a, ancho / 2), (b, ancho / 2)):
            (x, y), = self._p([p])
            d.ellipse([x - r + 0.5, y - r + 0.5, x + r - 0.5, y + r - 0.5], fill=255)

    def hueso_de(self, a, b, ancho):
        self.linea(self.hueso, a, b, ancho)

    def vena_de(self, a, b):
        self.linea(self.vena, a, b, 1)

    def punto(self, p, color, r=0):
        for du in range(-r, r + 1):
            for dv in range(-r, r + 1):
                if du * du + dv * dv <= r * r + r:
                    self.extra[(int(round(p[0] + du)), int(round(p[1] + dv)))] = color

    def celdas(self):
        """[(u, v, color, es_hueso)] de todo lo dibujado; la membrana toma tono según lo lejos que está del hueso."""
        mem = np.array(self.mem) > 127
        hue = np.array(self.hueso) > 127
        ven = np.array(self.vena) > 127
        dist = np.full(mem.shape, 99.0)
        ys, xs = np.nonzero(hue)
        if len(xs):
            for (y, x) in zip(*np.nonzero(mem)):
                dist[y, x] = np.min(np.hypot(xs - x, ys - y))
        borde = mem & ~(np.roll(mem, 1, 0) & np.roll(mem, -1, 0) & np.roll(mem, 1, 1) & np.roll(mem, -1, 1))
        out = []
        for y in range(self.h):
            for x in range(self.w):
                u, v = x + self.u0, y + self.v0
                if (u, v) in self.extra:
                    out.append((u, v, self.extra[(u, v)], True))
                elif hue[y, x]:
                    out.append((u, v, HUESO_L if (x + y) % 5 == 0 else HUESO, True))
                elif mem[y, x]:
                    if borde[y, x] and not hue[y, x]:
                        col = MEM_BORDE
                    elif ven[y, x]:
                        col = VENA
                    elif dist[y, x] < 2.5:
                        col = MEM_HUESO
                    elif dist[y, x] < 9:
                        col = MEM
                    else:
                        col = MEM_CLARA
                    out.append((u, v, col, False))
        for (u, v), c in self.extra.items():
            x, y = u - self.u0, v - self.v0
            if not (0 <= x < self.w and 0 <= y < self.h):
                out.append((u, v, c, True))
        return out


# Ala abierta (vuelo), en unidades del diseño: d = cuánto se aleja del costado, z = adelante/atrás.
# La raíz va delante de las manos del jinete (z >= 15): las manos y las armas que cuelgan a los lados
# (x -5..-3 y 17..19, alto 15..23, z 2..14) nunca quedan dentro del ala.
HOMBRO_VUELO = (0.0, 18.5)
CODO_VUELO = (10.0, 21.0)
MUNECA_VUELO = (20.0, 22.0)
DEDOS_VUELO = [(41.0, 17.0), (37.0, 3.0), (28.5, -8.0), (16.0, -10.5)]
Y_ALA = 19                          # alto de la membrana abierta (en el diseño)


def ala_abierta(r, lado):
    """Ala abierta del dragón en alta resolución, partida en la muñeca: ala_<lado> (brazo) y ala_<lado>_punta."""
    f = F
    hombro, codo, muneca = [(p[0] * f, p[1] * f) for p in (HOMBRO_VUELO, CODO_VUELO, MUNECA_VUELO)]
    dedos = [(p[0] * f, p[1] * f) for p in DEDOS_VUELO]
    raiz = [(0, 15.5 * f), (3 * f, 15.2 * f), (6 * f, 14.5 * f), (9 * f, 7 * f)]
    lz = Lienzo(-2, -15 * f, 46 * f, 27 * f)
    borde = [hombro, codo, muneca, dedos[0]] + _festones(dedos, muneca)
    borde += _bezier(dedos[-1], (12 * f, -1 * f), raiz[-1])[1:] + list(reversed(raiz[:-1]))
    lz.membrana(borde)
    for a, b in zip(dedos, dedos[1:]):                # venas hacia el medio de cada festón
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        lz.vena_de(muneca, (mid[0] + (muneca[0] - mid[0]) * 0.3, mid[1] + (muneca[1] - mid[1]) * 0.3))
    lz.vena_de(codo, ((raiz[2][0] + dedos[-1][0]) / 2, (raiz[2][1] + dedos[-1][1]) / 2))
    lz.hueso_de(hombro, codo, 4.4)
    lz.hueso_de(codo, muneca, 3.6)
    for i, p in enumerate(dedos):
        lz.hueso_de(muneca, p, 2.4 if i == 0 else 1.8)
        lz.punto((p[0] + (p[0] - muneca[0]) * 0.04, p[1] + (p[1] - muneca[1]) * 0.04), MARFIL, 1)   # garra
    lz.punto((muneca[0] + 2, muneca[1] + 4), MARFIL, 1)      # pulgar
    lz.punto((muneca[0] + 3, muneca[1] + 6), MARFIL, 0)
    lz.punto(muneca, ESMERALDA, 1)
    y0 = Y_ALA * f
    corte = MUNECA_VUELO[0] * f - 1                          # de la muñeca hacia afuera: la punta
    for (u, v, col, es_hueso) in lz.celdas():
        if u < 0:
            continue
        X = 2 * LADO_A - 1 - u                               # hacia afuera desde el costado
        if lado == "b":
            X = _espejo_hd(X)
        parte = f"ala_{lado}_punta" if u >= corte else f"ala_{lado}"
        r.hd_put(parte, X, y0, v, col)
        if es_hueso:                                         # huesos más gruesos: sobresalen arriba y abajo
            r.hd_put(parte, X, y0 + 1, v, col)
            if col == HUESO and u < corte and (u + v) % 2 == 0:
                r.hd_put(parte, X, y0 - 1, v, col)
    for dx in range(-1, 4):                                  # hombro: un nudo que tapa la unión con el lomo
        for dy in range(-2, 3):
            for dz in range(-3, 4):
                if dx * dx * 0.5 + dy * dy + dz * dz * 0.6 <= 6:
                    X = 2 * LADO_A - 1 - dx + 2
                    if lado == "b":
                        X = _espejo_hd(X)
                    r.hd_put(f"ala_{lado}", X, y0 + dy, int(hombro[1]) + dz, VD if dy < 1 else V2)
    piv_x = LADO_A - 0.25 if lado == "a" else 15 - (LADO_A - 0.25)
    r.nueva(f"ala_{lado}", "cuerpo", (piv_x, Y_ALA + 0.25, hombro[1] / f))
    mx = LADO_A - 0.5 - MUNECA_VUELO[0] if lado == "a" else 14 - LADO_A + 1.5 + MUNECA_VUELO[0]
    r.nueva(f"ala_{lado}_punta", f"ala_{lado}", (mx, Y_ALA + 0.25, MUNECA_VUELO[1]))
    tx = LADO_A - 0.5 - DEDOS_VUELO[0][0] if lado == "a" else 14 - LADO_A + 1.5 + DEDOS_VUELO[0][0]
    r.vacios[f"punta_{lado}"] = (f"ala_{lado}_punta", (tx, Y_ALA + 0.5, DEDOS_VUELO[0][1]))


# Ala plegada (en tierra), dibujada en el plano del costado (z, y): el brazo baja del hombro (adelante, z >= 15)
# al codo, el antebrazo va a lo largo del flanco por debajo de las manos del jinete (alto <= 13) y los dedos
# plegados suben atrás de él (z <= -6), con la membrana recogida colgando en pliegues bajo el antebrazo.
HOMBRO_TIERRA = (16.5, 16.5)
CODO_TIERRA = (13.0, 11.5)
MUNECA_TIERRA = (-6.0, 12.0)
DEDOS_TIERRA = [(-12.5, 27.0), (-15.0, 24.5), (-15.0, 21.0), (-11.0, 16.5)]


def ala_plegada(r, lado):
    f = F
    hombro, codo, muneca = [(p[0] * f, p[1] * f) for p in (HOMBRO_TIERRA, CODO_TIERRA, MUNECA_TIERRA)]
    dedos = [(p[0] * f, p[1] * f) for p in DEDOS_TIERRA]
    lz = Lienzo(-17 * f, 6 * f, 19 * f, 30 * f)
    # la membrana recogida: abanico entre los dedos y pliegues bajo el antebrazo
    abanico = [muneca] + [dedos[0]] + _festones(dedos, muneca, 0.22) + [(-7 * f, 13 * f)]
    lz.membrana(abanico)
    pliegues = [codo, (11 * f, 9.8 * f), (8 * f, 9.0 * f), (5 * f, 8.0 * f), (2 * f, 8.6 * f), (-1 * f, 7.8 * f),
                (-4 * f, 8.6 * f), (-7 * f, 8.2 * f), (-9 * f, 10 * f), muneca]
    lz.membrana(pliegues + [(muneca[0], muneca[1] + 1), (codo[0], codo[1] + 1)])
    for zz in (9, 5, 1, -3):                                  # rayas de los pliegues
        lz.vena_de((zz * f, 11.5 * f), ((zz - 1) * f, 8.8 * f))
    lz.hueso_de(hombro, codo, 4.0)
    lz.hueso_de(codo, muneca, 3.2)
    for i, p in enumerate(dedos):
        lz.hueso_de(muneca, p, 2.2 if i == 0 else 1.6)
        lz.punto((p[0] + (p[0] - muneca[0]) * 0.05, p[1] + (p[1] - muneca[1]) * 0.05), MARFIL, 1)
    lz.punto((muneca[0] + 3, muneca[1] + 3), MARFIL, 1)        # pulgar hacia adelante
    lz.punto(muneca, ESMERALDA, 1)
    X0 = 2 * LADO_A - 1                                       # pegada al lomo (x = -3 del diseño)
    for (u, v, col, es_hueso) in lz.celdas():
        capas = [X0, X0 - 1] if es_hueso else [X0]
        if es_hueso and col == HUESO and u > muneca[0]:
            capas.append(X0 - 2)                               # el brazo sobresale más
        for X in capas:
            if lado == "b":
                X = _espejo_hd(X)
            r.hd_put(f"ala_{lado}", X, v, u, col)
    for dx in range(0, 3):                                     # hombro
        for dy in range(-3, 3):
            for dz in range(-3, 3):
                if dx * dx + dy * dy * 0.7 + dz * dz * 0.7 <= 6:
                    X = X0 - dx
                    if lado == "b":
                        X = _espejo_hd(X)
                    r.hd_put(f"ala_{lado}", X, int(hombro[1]) + dy, int(hombro[0]) + dz, VD if dy < 0 else V2)
    piv_x = LADO_A - 1.0 if lado == "a" else 15 - (LADO_A - 1.0)
    r.nueva(f"ala_{lado}", "cuerpo", (piv_x, HOMBRO_TIERRA[1], HOMBRO_TIERRA[0]))


def dragon(mo, cuadro):
    """cuadro: quieto, camina1, camina2 (en tierra, alas plegadas) o vuela (alas abiertas, patas recogidas)."""
    r = Rig()
    r.glow = set(GLOW_DRAGON)
    vuela = cuadro == "vuela"
    paso = {"quieto": 0, "camina1": 1, "camina2": -1}.get(cuadro, 0)
    m = mo.vx.Model()
    mo.patas(m, 9, 13, -6, V2, VD, paso, ancho=5)
    if vuela:
        m.v = {k: c for k, c in m.v.items() if k[1] >= 5}          # patas recogidas
        for (x, y, z), c in list(m.v.items()):
            if y in (5, 6):
                m.v[(x, y, z)] = VD
    for k, c in m.v.items():
        r.put("cuerpo", *k, c)
    b = lambda *a: r.box(*a)
    b("cuerpo", -2, 9, -8, 19, 13, 27, V1)                     # lomo y 9..21
    b("cuerpo", 0, 8, -6, 15, 1, 23, ORO)                      # panza dorada
    for z in range(-7, 18, 3):
        b("cuerpo", -2, 9, z, 19, 1, 1, VD)                    # escamas oscuras en franjas
    import random
    rnd = random.Random(11)
    for _ in range(40):
        r.put("cuerpo", rnd.choice([-2, 16]), rnd.randint(10, 20), rnd.randint(-7, 17), V2)
    for i in range(5):                                         # cuello largo
        b("cuerpo", 1, 15 + i * 2, 16 + i * 2, 13, 7, 4, V1)
        b("cuerpo", 5, 15 + i * 2, 20 + i * 2, 5, 3, 1, ORO)
    b("cabeza", 0, 25, 24, 15, 9, 9, V1)                       # cabeza
    b("cabeza", 3, 24, 33, 9, 5, 4, V1)                        # hocico
    b("cabeza", 3, 24, 33, 9, 1, 4, ORO)
    r.put("cabeza", 4, 28, 36, NEGRO); r.put("cabeza", 10, 28, 36, NEGRO)    # narinas
    for x in (1, 12):                                          # ojos ámbar (los de herramientas/monturas.ojos)
        b("cabeza", x, 29, 33, 2, 2, 1, OJO_DRAGON)
        r.put("cabeza", x + (1 if x < 7 else 0), 29, 33, NEGRO)
        r.put("cabeza", x + (0 if x < 7 else 1), 30, 33, (248, 246, 238))
        r.ojos.append((x, 29, 33, V1, VD))
    for x in (1, 12):                                          # cuernos de marfil
        b("cabeza", x, 34, 25, 2, 3, 2, MARFIL); b("cabeza", x, 37, 24, 2, 2, 2, MARFIL); r.put("cabeza", x, 39, 23, ORO_D)
    for z in range(-7, 0, 2):
        b("cuerpo", 7, 22, z, 1, 2, 1, ORO)                    # crestas detrás de la silla
    for i in range(10):                                        # cola larga con crestas, en dos mitades
        y = max(9, 16 - i)
        n = "cola" if i < 5 else "cola_punta"
        if vuela:
            y = 16 - i // 3                                    # volando la cola va estirada atrás
        b(n, 4 + i // 4, y, -9 - i * 2, 7 - i // 2, 4, 2, V1)
        r.put(n, 7, y + 4, -9 - i * 2, ORO)
    b("cola_punta", 6, 9 if not vuela else 13, -30, 3, 3, 2, ORO)
    m = mo.vx.Model()
    m.v = dict(r.v)
    asiento = mo.silla(m, 22, (150, 20, 34), ORO)
    for k, c in m.v.items():
        if k not in r.v or r.v[k] != c:
            r.put("cuerpo", *k, c)
    r.nueva("cabeza", "cuerpo", (7.5, 27.0, 25.0))
    r.nueva("parpados", "cabeza", (7.5, 27.0, 25.0))
    r.vacios["narinas"] = ("cabeza", (7.5, 28.5, 37.2))
    r.nueva("cola", "cuerpo", (7.5, 16.5 if not vuela else 18.0, -8.0))
    yp = 13.0 if not vuela else 16.5
    r.nueva("cola_punta", "cola", (7.5, yp, -18.5))
    for lado in ("a", "b"):
        if vuela:
            ala_abierta(r, lado)
        else:
            ala_plegada(r, lado)
    return r, asiento
