"""Modelado por BLOQUES (estilo del Dragón del Trueno): cajas, cuñas y vigas ahusadas con caras planas, colores por
vértice, piezas rígidas con su punto de giro y animaciones grabadas dentro del .glb (como las del dragón).

Uso típico:
    m = Modelo("Leon_del_Alba", escala=1/24)
    m.pieza("Torax", (0, 50, 0))                  # pivote en medidas del diseño
    m.bloque((0, 48, 0), (22, 20, 60), BLANCO)
    m.pieza("Cabeza", (0, 74, 40), padre="Cuello")
    ...
    m.animacion("Idle_loop", 3.2, lambda t: {"Cabeza": ((rx, ry, rz), (dx, dy, dz), (sx, sy, sz)), ...})
    m.escribir("arte3d/.../modelo.glb")

Ejes: y arriba, +z adelante (igual que el dragón). Ángulos en grados; el giro se compone Y·X·Z.
Materiales: "Armadura" (color por vértice) y los que brillan solos (luz), con KHR_materials_emissive_strength.
OJO en Godot: el material con color por vértice necesita vertex_color_use_as_albedo = true (el importador no lo
prende solo); el juego lo hace al cargar (ver juego3d/santuarios/lotes.gd).
"""
import json, math, struct
import numpy as np


def _rot(r):
    rx, ry, rz = (math.radians(a) for a in r)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def _quat(R):
    """Matriz de giro -> cuaternión (x, y, z, w)."""
    t = R[0, 0] + R[1, 1] + R[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        return ((R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, 0.25 * s)
    if R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        return (0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s)
    if R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        return ((R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s)
    s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
    return ((R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s, (R[1, 0] - R[0, 1]) / s)


def _lin(c):
    """sRGB 0-255 -> lineal 0-1 (el COLOR_0 de glTF es lineal)."""
    return tuple(((v / 255.0) ** 2.2) for v in c)


class Modelo:
    def __init__(self, nombre, escala=1.0):
        self.nombre, self.escala = nombre, escala
        self.piezas = {}                 # nombre -> {pivote, padre, mats: {mat: [P, N, C]}}
        self.orden = []
        self.materiales = {"Armadura": {"emisivo": None}}
        self.anims = []
        self.actual = None
        self.bisel = 0.3          # ancho del bisel de los cantos, en medidas del diseño

    # ------------------------------------------------------------------ piezas y materiales
    def pieza(self, nombre, pivote=None, padre=None):
        if nombre not in self.piezas:
            self.piezas[nombre] = {"pivote": tuple(pivote or (0, 0, 0)), "padre": padre, "mats": {}}
            self.orden.append(nombre)
        self.actual = nombre
        return self

    def luz(self, nombre, color, fuerza=4.0):
        """Material que brilla solo (rayos, ojos, gemas)."""
        self.materiales[nombre] = {"emisivo": color, "fuerza": fuerza}

    def _caras(self, esquinas, col, mat, bisel=None):
        """esquinas: 8 puntos (abajo 0-3, arriba 4-7, en el mismo orden). Sólido de seis caras con los CANTOS
        BISELADOS (como el Dragón del Trueno: 6 caras + 12 biseles + 8 triángulos de esquina = 26 caras planas).
        El bisel agarra la luz en los bordes y suaviza el bloque. Si dos esquinas coinciden (punta = 0) sale una
        punta de verdad (pirámide)."""
        E = np.asarray(esquinas, dtype=float)
        cen = E.mean(axis=0)
        b = self.bisel if bisel is None else bisel
        caras = ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))
        dest = self.piezas[self.actual]["mats"].setdefault(mat, [[], [], []])

        def poligono(pts):
            pts = [np.asarray(p, float) for p in pts]
            # quitar puntos repetidos seguidos
            limpio = []
            for p in pts:
                if not limpio or np.linalg.norm(p - limpio[-1]) > 1e-6:
                    limpio.append(p)
            if len(limpio) > 1 and np.linalg.norm(limpio[0] - limpio[-1]) < 1e-6:
                limpio.pop()
            if len(limpio) < 3:
                return
            n = np.zeros(3)
            for i in range(len(limpio)):                     # normal de Newell
                a, c = limpio[i], limpio[(i + 1) % len(limpio)]
                n += np.array([(a[1] - c[1]) * (a[2] + c[2]), (a[2] - c[2]) * (a[0] + c[0]), (a[0] - c[0]) * (a[1] + c[1])])
            ln = np.linalg.norm(n)
            if ln < 1e-9:
                return
            n /= ln
            pc = np.mean(limpio, axis=0)
            if np.dot(n, pc - cen) < 0:                      # que mire hacia afuera
                limpio, n = limpio[::-1], -n
            for i in range(1, len(limpio) - 1):
                for q in (limpio[0], limpio[i], limpio[i + 1]):
                    dest[0].append(q)
                    dest[1].append(n)
                    dest[2].append(col)

        if not b or b <= 0:
            for f in caras:
                poligono([E[i] for i in f])
            return

        def unit(v):
            l = np.linalg.norm(v)
            return v / l if l > 1e-9 else np.zeros(3)

        # cuánto entra el bisel en cada cara (nunca más que una fracción del canto más corto de la cara)
        hunde = {}
        for fi, f in enumerate(caras):
            largos = [np.linalg.norm(E[f[(k + 1) % 4]] - E[f[k]]) for k in range(4)]
            largos = [x for x in largos if x > 1e-6]
            bf = 0.0 if len(largos) < 3 else min(b, 0.24 * min(largos))
            for k, c in enumerate(f):
                sig, ant = f[(k + 1) % 4], f[(k - 1) % 4]
                hunde[(fi, c)] = E[c] + bf * (unit(E[sig] - E[c]) + unit(E[ant] - E[c]))
        for fi, f in enumerate(caras):                        # caras achicadas
            poligono([hunde[(fi, c)] for c in f])
        vistos = set()
        for fi, f in enumerate(caras):                        # biseles de los cantos
            for k in range(4):
                c1, c2 = f[k], f[(k + 1) % 4]
                clave = tuple(sorted((c1, c2)))
                if clave in vistos:
                    continue
                vistos.add(clave)
                gi = next(g for g, h2 in enumerate(caras) if g != fi and c1 in h2 and c2 in h2)
                poligono([hunde[(fi, c1)], hunde[(fi, c2)], hunde[(gi, c2)], hunde[(gi, c1)]])
        for c in range(8):                                    # triángulos de las esquinas
            fs = [fi for fi, f in enumerate(caras) if c in f]
            poligono([hunde[(fi, c)] for fi in fs])

    def bloque(self, c, tam, col, rot=(0, 0, 0), ahusa=(1.0, 1.0), corre=(0.0, 0.0), base=(1.0, 1.0), mat="Armadura",
               bisel=None):
        """Caja de centro c y tamaño (ancho x, alto y, largo z). ahusa = escala de la tapa de arriba (x, z); corre =
        corrimiento de la tapa (x, z): así salen cuñas y pirámides truncadas. base = escala de la cara de abajo."""
        hx, hy, hz = tam[0] / 2, tam[1] / 2, tam[2] / 2
        loc = []
        for (sx, sz), y in ((base, -hy), (ahusa, hy)):
            dx, dz = (0, 0) if y < 0 else corre
            for px, pz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                loc.append((px * hx * sx + dx, y, pz * hz * sz + dz))
        R = _rot(rot)
        self._caras([R @ np.array(p) + np.array(c) for p in loc], col, mat, bisel)

    def placa(self, c, tam, col, rot=(0, 0, 0), borde=(10, 16, 46), ahusa=(1.0, 1.0), corre=(0.0, 0.0), mat="Armadura",
              grueso_borde=0.7, eje=2):
        """Placa de armadura con un borde oscuro detrás (como las del dragón): se separa de lo que tiene abajo y se lee
        sola. eje = cuál de los tres tamaños es el grosor (0 x, 1 y, 2 z); el borde va hacia atrás en ese eje."""
        self.bloque(c, tam, col, rot=rot, ahusa=ahusa, corre=corre, mat=mat)
        if borde is not None:
            t2 = [v + 1.1 for v in tam]
            t2[eje] = tam[eje]
            off = [0.0, 0.0, 0.0]
            off[eje] = -grueso_borde
            R = _rot(rot)
            v = R @ np.array(off)
            centro = np.array(self.piezas[self.actual]["pivote"], float)
            if np.dot(v, np.array(c, float) - centro) > 0:     # el borde va hacia adentro del cuerpo, nunca afuera
                v = -v
            c2 = np.array(c) + v
            self.bloque(tuple(c2), tuple(t2), borde, rot=rot, ahusa=ahusa, corre=corre)

    def viga(self, a, b, ancho, grosor, col, punta=1.0, arriba=(0, 1, 0), mat="Armadura", punta_g=None, bisel=None):
        """Bloque que va de a a b (huesos, hojas, garras, rayos). ancho sobre el eje 'lado', grosor sobre el otro;
        la punta se escala por 'punta' (0 = filo)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        eje = b - a
        eje = eje / (np.linalg.norm(eje) or 1)
        up = np.asarray(arriba, float)
        if abs(np.dot(up, eje)) > 0.95:
            up = np.array([0, 0, 1.0]) if abs(eje[2]) < 0.9 else np.array([1.0, 0, 0])
        lado = np.cross(eje, up); lado /= np.linalg.norm(lado)
        nor = np.cross(lado, eje)
        pg = punta if punta_g is None else punta_g
        E = []
        for p, s, sg in ((a, 1.0, 1.0), (b, punta, pg)):
            for px, pz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                E.append(p + lado * px * ancho / 2 * s + nor * pz * grosor / 2 * sg)
        self._caras(E, col, mat, bisel)

    def cuerno(self, puntos, ancho, grosor, cols, arriba=(0, 1, 0), mat="Armadura", final=0.0):
        """Cuerno, púa curva o garra: tramos ahusados por una línea de puntos que terminan en PUNTA de verdad
        (como los cuernos del dragón). cols = un color o una lista (uno por tramo)."""
        n = len(puntos) - 1
        for i in range(n):
            w0 = ancho * (1 - i / n) + ancho * final * (i / n)
            w1 = ancho * (1 - (i + 1) / n) + ancho * final * ((i + 1) / n)
            col = cols[i % len(cols)] if isinstance(cols, list) else cols
            self.viga(puntos[i], puntos[i + 1], w0, grosor * w0 / ancho, col, punta=(w1 / w0) if w0 > 1e-6 else 0.0,
                      arriba=arriba, mat=mat)

    # ------------------------------------------------------------------ animación
    def animacion(self, nombre, dur, fn, fps=30):
        """fn(t) -> {pieza: (giro (gx, gy, gz) grados, desplazamiento (dx, dy, dz) en medidas del diseño, escala)}.
        Lo que no aparece queda en reposo. Los nombres con _loop se repiten solos en Godot."""
        n = max(2, int(round(dur * fps)) + 1)
        self.anims.append((nombre, [i * dur / (n - 1) for i in range(n)], fn))

    # ------------------------------------------------------------------ glb
    def escribir(self, ruta):
        bins, vistas, accs = [], [], []
        desp = 0

        def agregar(arr, tipo, comp, objetivo=None, minmax=False):
            nonlocal desp
            datos = np.ascontiguousarray(arr).tobytes()
            rel = (-len(datos)) % 4
            v = {"buffer": 0, "byteOffset": desp, "byteLength": len(datos)}
            if objetivo:
                v["target"] = objetivo
            vistas.append(v)
            a = {"bufferView": len(vistas) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": tipo}
            if minmax:
                a["min"] = [float(x) for x in np.atleast_1d(arr.min(axis=0))]
                a["max"] = [float(x) for x in np.atleast_1d(arr.max(axis=0))]
            accs.append(a)
            bins.append(datos + b"\0" * rel)
            desp += len(datos) + rel
            return len(accs) - 1

        mats, nombres_mat = [], list(self.materiales)
        for nm in nombres_mat:
            d = self.materiales[nm]
            if d["emisivo"] is None:
                mats.append({"name": nm, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.05,
                                                                  "roughnessFactor": 0.62}})
            else:
                c = list(_lin(d["emisivo"]))
                mats.append({"name": nm, "pbrMetallicRoughness": {"baseColorFactor": c + [1], "metallicFactor": 0,
                                                                  "roughnessFactor": 0.4},
                             "emissiveFactor": c, "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": d["fuerza"]}}})
        nodos, mallas = [], []
        indice = {}
        raiz = {"name": self.nombre, "children": [], "scale": [self.escala] * 3}
        nodos.append(raiz)
        for nm in self.orden:
            pz = self.piezas[nm]
            prims = []
            for mat, (P, N, C) in pz["mats"].items():
                if not P:
                    continue
                P = (np.array(P) - np.array(pz["pivote"])).astype(np.float32)
                N = np.array(N, dtype=np.float32)
                C = np.array([_lin(c) + (1.0,) for c in C], dtype=np.float32)
                I = np.arange(len(P), dtype=np.uint32)
                prims.append({"attributes": {"POSITION": agregar(P, "VEC3", 5126, 34962, True),
                                             "NORMAL": agregar(N, "VEC3", 5126, 34962),
                                             "COLOR_0": agregar(C, "VEC4", 5126, 34962)},
                              "indices": agregar(I, "SCALAR", 5125, 34963), "material": nombres_mat.index(mat)})
            nodo = {"name": nm}
            padre = pz["padre"]
            pp = self.piezas[padre]["pivote"] if padre else (0, 0, 0)
            nodo["translation"] = [float(pz["pivote"][i] - pp[i]) for i in range(3)]
            if prims:
                mallas.append({"name": nm, "primitives": prims})
                nodo["mesh"] = len(mallas) - 1
            indice[nm] = len(nodos)
            nodos.append(nodo)
        for nm in self.orden:
            padre = self.piezas[nm]["padre"]
            p = nodos[indice[padre]] if padre else raiz
            p.setdefault("children", []).append(indice[nm])
        # animaciones
        anims = []
        for nombre, tiempos, fn in self.anims:
            T = np.array(tiempos, dtype=np.float32).reshape(-1, 1)
            a_t = agregar(T, "SCALAR", 5126, None, True)
            pistas = {}
            for t in tiempos:
                for nm, val in (fn(t) or {}).items():
                    pistas.setdefault(nm, None)
            canales, muestreos = [], []
            for nm in pistas:
                if nm not in indice:
                    raise KeyError("pieza desconocida en " + nombre + ": " + nm)
                rq, tr, sc = [], [], []
                base = nodos[indice[nm]]["translation"]
                for t in tiempos:
                    v = (fn(t) or {}).get(nm)
                    v = list(v or [])
                    defecto = [(0, 0, 0), (0, 0, 0), (1, 1, 1)]
                    g, d, s = (v + defecto[len(v):])[:3]
                    if isinstance(s, (int, float)):
                        s = (s, s, s)
                    rq.append(_quat(_rot(g)))
                    tr.append([base[i] + d[i] for i in range(3)])
                    sc.append([max(1e-4, x) for x in s])
                rq = np.array(rq, dtype=np.float32)
                for i in range(1, len(rq)):                  # mismo hemisferio: sin saltos
                    if np.dot(rq[i], rq[i - 1]) < 0:
                        rq[i] = -rq[i]
                for path, arr, tipo in (("rotation", rq, "VEC4"), ("translation", np.array(tr, np.float32), "VEC3"),
                                        ("scale", np.array(sc, np.float32), "VEC3")):
                    muestreos.append({"input": a_t, "output": agregar(arr, tipo, 5126), "interpolation": "LINEAR"})
                    canales.append({"sampler": len(muestreos) - 1, "target": {"node": indice[nm], "path": path}})
            anims.append({"name": nombre, "channels": canales, "samplers": muestreos})
        binario = b"".join(bins)
        g = {"asset": {"version": "2.0", "generator": "gatos-vs-perros bloques_3d.py"},
             "extensionsUsed": ["KHR_materials_emissive_strength"],
             "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodos, "meshes": mallas, "materials": mats,
             "animations": anims, "buffers": [{"byteLength": len(binario)}], "bufferViews": vistas, "accessors": accs}
        js = json.dumps(g, separators=(",", ":")).encode()
        js += b" " * ((-len(js)) % 4)
        with open(ruta, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binario)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
            f.write(struct.pack("<II", len(binario), 0x004E4942) + binario)
        caras = sum(len(P) for pz in self.piezas.values() for P, _, _ in pz["mats"].values()) // 3
        return caras
