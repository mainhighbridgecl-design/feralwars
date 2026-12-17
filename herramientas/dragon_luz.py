"""Dragón de LUZ a partir del Dragón del Trueno (Dragon_Trueno_Vivo.glb): el MISMO modelo, las mismas 79 piezas y las
40 animaciones, con los cambios justos para que sea de luz:

  1. Colores de la armadura (color por vértice): el azul real y el marino pasan a oro y bronce, el blanco azulado a
     blanco cálido y marfil, el celeste de las alas a oro luminoso, y las garras y los cuernos a marfil con punta de oro.
  2. Materiales que brillan: de cian, azul y violeta a luz dorada, blanca y oro rosado.
  3. Descargas: las cadenas en zigzag (rayos) se suavizan y quedan como hilos y haces de luz (mismas piezas, mismas
     animaciones; solo cambia la forma del recorrido).
  4. Los dos rayos (el emblema del pecho y la punta de la cola) se cambian por destellos de luz de cuatro puntas.
  5. El aliento pasa a rayos de luz (alientos.py, "luz"); en vuelo baja hasta el suelo.

Uso: python3 herramientas/dragon_luz.py <Dragon_Trueno_Vivo.glb> <salida.glb>
"""
import json, math, os, struct, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloques_3d import Modelo, _lin

# ---------------------------------------------------------------------------- glb: leer y volver a escribir
TIPOS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
COMP = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5122: np.int16, 5121: np.uint8, 5120: np.int8}


def cargar(ruta):
    b = open(ruta, "rb").read()
    lj = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + lj])
    ob = 20 + lj + 8
    datos = []
    for a in g["accessors"]:
        v = g["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v and "sparse" not in a
        n = TIPOS[a["type"]]
        o = ob + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        datos.append(np.frombuffer(b, COMP[a["componentType"]], a["count"] * n, o).reshape(-1, n).copy())
    return g, datos


def guardar(ruta, g, datos):
    """Rearma el buffer: una vista por accesorio (posiciones y tiempos con min/max, como pide glTF)."""
    usos = {}
    for m in g["meshes"]:
        for p in m["primitives"]:
            for i in p["attributes"].values():
                usos[i] = 34962
            if "indices" in p:
                usos[p["indices"]] = 34963
    entradas = {s["input"] for an in g.get("animations", []) for s in an["samplers"]}
    posiciones = {p["attributes"]["POSITION"] for m in g["meshes"] for p in m["primitives"]}
    vistas, partes, desp = [], [], 0
    for i, (a, arr) in enumerate(zip(g["accessors"], datos)):
        arr = np.ascontiguousarray(arr.astype(COMP[a["componentType"]]))
        crudo = arr.tobytes()
        rel = (-len(crudo)) % 4
        v = {"buffer": 0, "byteOffset": desp, "byteLength": len(crudo)}
        if i in usos:
            v["target"] = usos[i]
        vistas.append(v)
        a["bufferView"] = len(vistas) - 1
        a.pop("byteOffset", None)
        a["count"] = int(arr.shape[0])
        if i in posiciones or i in entradas:
            a["min"] = [float(x) for x in arr.min(axis=0)]
            a["max"] = [float(x) for x in arr.max(axis=0)]
        partes.append(crudo + b"\0" * rel)
        desp += len(crudo) + rel
    binario = b"".join(partes)
    g["bufferViews"] = vistas
    g["buffers"] = [{"byteLength": len(binario)}]
    js = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * ((-len(js)) % 4)
    with open(ruta, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binario)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(binario), 0x004E4942) + binario)


def nuevo_acc(g, datos, arr, tipo, comp=5126):
    g["accessors"].append({"componentType": comp, "count": int(arr.shape[0]), "type": tipo, "bufferView": 0})
    datos.append(arr)
    return len(g["accessors"]) - 1


# ---------------------------------------------------------------------------- 1. colores de la armadura
PALETA = {   # sRGB del Trueno -> sRGB de Luz
    (255, 255, 255): (255, 253, 246),
    (246, 250, 255): (255, 253, 245),
    (228, 235, 255): (255, 250, 238),   # placas blancas -> blanco cálido
    (170, 187, 223): (246, 234, 206),   # placas lavanda -> marfil
    (100, 127, 169): (226, 196, 138),
    (53, 93, 198): (248, 214, 140),
    (33, 66, 162): (240, 206, 136),     # azul real -> oro champaña
    (16, 36, 98): (222, 170, 80),       # azul marino -> oro
    (7, 20, 57): (168, 110, 36),        # lo más oscuro -> oro viejo (bordes y huecos)
    (0, 154, 202): (255, 246, 220),     # membrana de las alas: luz casi blanca
    (0, 122, 170): (255, 224, 150),
    (255, 221, 50): (255, 206, 64),     # garras y cuernos: oro
    (255, 181, 20): (240, 150, 36),     # sus puntas: oro anaranjado
}


def a_srgb(c):
    return tuple(int(round(max(0.0, min(1.0, float(x))) ** (1 / 2.2) * 255)) for x in c[:3])


def recolorear(g, datos):
    mats = [m["name"] for m in g["materials"]]
    cambiados = 0
    for m in g["meshes"]:
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"] or mats[p.get("material", 0)] != "Armadura":
                continue
            C = datos[p["attributes"]["COLOR_0"]]
            for k in range(len(C)):
                s = a_srgb(C[k])
                if s in PALETA:
                    C[k, :3] = _lin(PALETA[s])
                    cambiados += 1
    return cambiados


# ---------------------------------------------------------------------------- 2. materiales que brillan
LUCES = {   # nombre: (sRGB, fuerza)
    "Tormenta": ((255, 220, 130), 2.4),     # vetas del cuello, del pecho y el visor
    "Iris": ((255, 238, 176), 3.5),         # ojos
    "Plasma": ((255, 250, 232), 6.5),       # el centro blanco de la luz
    "Corona": ((255, 190, 70), 3.8),        # resplandor dorado
    "Iones": ((255, 160, 108), 3.0),        # oro rosado
    "Voltaje": ((255, 230, 150), 5.0),      # los hilos de luz
}


def materiales(g):
    for m in g["materials"]:
        nm = m["name"]
        if nm in LUCES:
            c, fuerza = LUCES[nm]
            lin = list(_lin(c))
            m["pbrMetallicRoughness"]["baseColorFactor"] = lin + [1]
            m["emissiveFactor"] = lin
            m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": fuerza}
        elif nm == "Cielo":                                    # franjas de las alas, cuello, pecho y cola
            lin = list(_lin((255, 222, 150)))
            m["pbrMetallicRoughness"]["baseColorFactor"] = lin + [1]
            m["emissiveFactor"] = [x * 0.32 for x in _lin((255, 200, 110))]
    g["materials"].append({"name": "Destello", "doubleSided": True,
                           "pbrMetallicRoughness": {"baseColorFactor": list(_lin((255, 246, 214))) + [1],
                                                    "metallicFactor": 0, "roughnessFactor": 0.4},
                           "emissiveFactor": list(_lin((255, 246, 214))),
                           "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": 4.0}}})
    ext = g.setdefault("extensionsUsed", [])
    if "KHR_materials_emissive_strength" not in ext:
        ext.append("KHR_materials_emissive_strength")
    return len(g["materials"]) - 1


# ---------------------------------------------------------------------------- 3. de zigzag eléctrico a hilos de luz
def _segmentos(P):
    out = []
    for k in range(len(P) // 36):
        Q = np.unique(np.round(P[k * 36:(k + 1) * 36].astype(np.float64), 7), axis=0)
        c = Q.mean(0)
        X = Q - c
        w, v = np.linalg.eigh(X.T @ X)
        ax = v[:, -1]
        t = X @ ax
        A, B = Q[t < 0].mean(0), Q[t >= 0].mean(0)
        e0, e1 = np.ptp(X @ v[:, 0]), np.ptp(X @ v[:, 1])
        out.append([A, B, e0, e1, v[:, 0], v[:, 1]])
    return out


def _caja(A, B, a0, a1, ref):
    """Caja delgada de A a B (36 vértices, sin índices, como las del dragón)."""
    d = B - A
    L = np.linalg.norm(d)
    d = d / (L or 1)
    ext = d * min(a0, a1) * 0.5                                # se pisan un poco en las uniones: sin huecos
    A, B = A - ext, B + ext
    u = ref - d * np.dot(ref, d)
    if np.linalg.norm(u) < 1e-6:
        u = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else np.cross(d, [1, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    E = []
    for p in (A, B):
        for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            E.append(p + u * su * a0 / 2 + w * sw * a1 / 2)
    E = np.array(E)
    cen = E.mean(0)
    caras = ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))
    P, N = [], []
    for f in caras:
        q = E[list(f)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= (np.linalg.norm(n) or 1)
        if np.dot(n, q.mean(0) - cen) < 0:
            q, n = q[::-1], -n
        for tri in ((0, 1, 2), (0, 2, 3)):
            for i in tri:
                P.append(q[i])
                N.append(n)
    return P, N


def suavizar(P, vueltas, fuerza=0.6):
    """Reconoce las cadenas de cajitas, suaviza su recorrido (los extremos quedan fijos) y las vuelve a armar."""
    S = _segmentos(P)
    cadenas, actual = [], []
    for s in S:
        if actual:
            pa, pb = actual[-1][0], actual[-1][1]
            L = np.linalg.norm(pb - pa)
            dmin = min(np.linalg.norm(s[0] - pb), np.linalg.norm(s[1] - pb), np.linalg.norm(s[0] - pa), np.linalg.norm(s[1] - pa))
            if dmin > 0.3 * L + 1e-4:
                cadenas.append(actual)
                actual = []
        actual.append(s)
    if actual:
        cadenas.append(actual)
    nuevoP, nuevoN = [], []
    for ch in cadenas:
        if len(ch) > 1:                                        # orientar la cadena
            a0, b0 = ch[0][0], ch[0][1]
            sig = ch[1]
            if min(np.linalg.norm(a0 - sig[0]), np.linalg.norm(a0 - sig[1])) < min(np.linalg.norm(b0 - sig[0]), np.linalg.norm(b0 - sig[1])):
                ch[0][0], ch[0][1] = b0, a0
            for k in range(1, len(ch)):
                prev_b = ch[k - 1][1]
                if np.linalg.norm(ch[k][1] - prev_b) < np.linalg.norm(ch[k][0] - prev_b):
                    ch[k][0], ch[k][1] = ch[k][1], ch[k][0]
        pts = [ch[0][0]] + [(ch[k][1] + (ch[k + 1][0] if k + 1 < len(ch) else ch[k][1])) / 2 for k in range(len(ch))]
        pts = np.array(pts)
        for _ in range(vueltas):
            q = pts.copy()
            q[1:-1] += fuerza * ((pts[:-2] + pts[2:]) / 2 - pts[1:-1])
            pts = q
        for k, s in enumerate(ch):
            p, n = _caja(pts[k], pts[k + 1], s[2], s[3], s[4])
            nuevoP += p
            nuevoN += n
    return np.array(nuevoP, np.float32), np.array(nuevoN, np.float32)


SUAVE = {   # efecto: vueltas de suavizado (más = más recto)
    "Relampago0": 30, "Relampago1": 30, "Relampago2": 30,        # el aliento: haces rectos de luz
    "Estallido0": 24, "Estallido1": 24,                          # estallido: rayos rectos
    "Vortice0": 8, "Vortice1": 8, "Vortice2": 8, "Orbita0": 8, "Orbita1": 8,
    "Chispa0": 5, "Chispa1": 5, "Chispa2": 5, "Mandibula_viva": 8, "Astas0": 10, "Astas1": 10,
    "Garras_D": 8, "Garras_I": 8, "Ala_ion_D": 10, "Ala_ion_I": 10, "Latigo": 10,
    "LabioD": 8, "LabioI": 8, "MascaraD": 8, "MascaraI": 8, "SienD": 8, "SienI": 8, "PechoD": 8, "PechoI": 8,
    "CrinD": 8, "CrinI": 8, "HombroD": 8, "HombroI": 8, "TendonDelanteraD": 8, "TendonDelanteraI": 8,
    "TendonTraseraD": 8, "TendonTraseraI": 8, "Caudal0": 8, "Caudal3": 8, "Caudal6": 8,
}


def hilos_de_luz(g, datos):
    hechos = 0
    for m in g["meshes"]:
        if m["name"] not in SUAVE:
            continue
        for p in m["primitives"]:
            P = datos[p["attributes"]["POSITION"]]
            if len(P) % 36 or "indices" in p:
                continue
            nP, nN = suavizar(P.astype(np.float64), SUAVE[m["name"]])
            datos[p["attributes"]["POSITION"]] = nP
            datos[p["attributes"]["NORMAL"]] = nN
            hechos += 1
    return hechos


# ---------------------------------------------------------------------------- 4. destellos en vez de rayos
MARFIL = (255, 250, 236)
ORO = (250, 192, 48)
ORO_C = (255, 226, 130)


def destello(m, c, eu, ev, arriba, abajo, lado, diag, grueso, bisel):
    """Destello de luz de cuatro puntas (✦) en el plano (eu, ev): puntas de marfil con el filo de oro, cuatro puntas
    chicas en diagonal, el centro de oro y el corazón que brilla."""
    c, eu, ev = np.array(c, float), np.array(eu, float), np.array(ev, float)
    en = np.cross(eu, ev)
    en /= np.linalg.norm(en)
    m.bisel = bisel
    for d, L in ((ev, arriba), (-ev, abajo), (eu, lado), (-eu, lado)):
        w = max(lado, arriba) * 0.42
        m.viga(c, c + d * L, w, grueso, ORO, punta=0.0, arriba=en)
        m.viga(c + en * grueso * 0.35, c + d * L * 0.86 + en * grueso * 0.35, w * 0.46, grueso * 0.5, MARFIL, punta=0.0, arriba=en)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c, c + d * diag, diag * 0.45, grueso * 0.8, ORO_C, punta=0.0, arriba=en)
    r = max(lado, arriba) * 0.2
    for giro in (0.0, math.pi / 4):                            # centro de ocho lados
        u2 = eu * math.cos(giro) + ev * math.sin(giro)
        v2 = np.cross(en, u2)
        E = []
        for z in (-grueso * 0.55, grueso * 0.55):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                E.append(c + u2 * su * r + v2 * sv * r + en * z)
        m._caras([E[0], E[1], E[2], E[3], E[4], E[5], E[6], E[7]], ORO, "Armadura")
    E = []
    for z in (grueso * 0.3, grueso * 0.85):
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            E.append(c + eu * su * r * 0.6 + ev * sv * r * 0.6 + en * z)
    m._caras(E, (255, 250, 236), "Destello")


def plano(Q):
    c = Q.mean(0)
    w, v = np.linalg.eigh((Q - c).T @ (Q - c))
    return c, v[:, 0]                                          # normal = la dirección de menos variación


def agregar_geometria(g, datos, malla, m, mat_idx):
    """Pasa las caras del Modelo a primitivas nuevas de la malla del dragón."""
    pz = m.piezas[m.actual]
    for mat, (P, N, C) in pz["mats"].items():
        P = np.array(P, np.float32)
        N = np.array(N, np.float32)
        Cc = np.array([_lin(c) + (1.0,) for c in C], np.float32)
        prim = {"attributes": {"POSITION": nuevo_acc(g, datos, P, "VEC3"), "NORMAL": nuevo_acc(g, datos, N, "VEC3"),
                               "COLOR_0": nuevo_acc(g, datos, Cc, "VEC4")},
                "indices": nuevo_acc(g, datos, np.arange(len(P), dtype=np.uint32).reshape(-1, 1), "SCALAR", 5125),
                "material": mat_idx[mat]}
        malla["primitives"].append(prim)


def emblemas(g, datos, idx_destello):
    mats = [m["name"] for m in g["materials"]]
    mat_idx = {"Armadura": mats.index("Armadura"), "Destello": idx_destello}
    amarillos = [_lin(k) for k in ((255, 221, 50), (255, 181, 20))]
    # --- pecho: quitar el rayo y poner un destello en el mismo lugar
    torax = next(x for x in g["meshes"] if x["name"] == "Torax")
    p = torax["primitives"][0]
    P = datos[p["attributes"]["POSITION"]].astype(np.float64)
    C = datos[p["attributes"]["COLOR_0"]]
    PAL = {k: v for k, v in PALETA.items()}
    del PAL
    # el rayo ya fue recoloreado (marfil / oro): lo buscamos por esos colores en la zona del pecho
    es = np.zeros(len(P), bool)
    for col in (PALETA[(255, 221, 50)], PALETA[(255, 181, 20)]):
        es |= np.all(np.abs(C[:, :3] - np.array(_lin(col))) < 1e-3, axis=1)
    es &= P[:, 2] > 8.0
    I = datos[p["indices"]].reshape(-1, 3)
    quedan = ~np.all(es[I], axis=1)
    Q = P[es]
    c, n = plano(Q)
    if n[2] < 0:
        n = -n
    datos[p["indices"]] = I[quedan].reshape(-1, 1)
    alto = np.ptp(Q[:, 1])
    ev = np.array([0, 1.0, 0]) - n * n[1]
    ev /= np.linalg.norm(ev)
    eu = np.cross(ev, n)
    m = Modelo("tmp")
    m.pieza("Torax", (0, 0, 0))
    destello(m, c + n * 0.15, eu, ev, arriba=alto * 0.56, abajo=alto * 0.5, lado=alto * 0.36, diag=alto * 0.2,
             grueso=0.55, bisel=0.03)
    agregar_geometria(g, datos, torax, m, mat_idx)
    # --- punta de la cola: el rayo entero se cambia por un destello grande
    cola = next(x for x in g["meshes"] if x["name"] == "Rayo_caudal")
    todos = np.concatenate([datos[q["attributes"]["POSITION"]] for q in cola["primitives"]]).astype(np.float64)
    c, n = plano(todos)
    mn, mx = todos.min(0), todos.max(0)
    cola["primitives"] = []
    ev = np.array([0, 1.0, 0]) - n * n[1]
    ev /= np.linalg.norm(ev)
    eu = np.cross(ev, n)
    base = np.array([c[0], 0.0, c[2]])
    m = Modelo("tmp")
    m.pieza("Rayo_caudal", (0, 0, 0))
    centro = base + ev * (mx[1] * 0.3)
    destello(m, centro, eu, ev, arriba=mx[1] * 0.72, abajo=abs(mn[1]) * 0.95 + mx[1] * 0.3, lado=(mx[0] - mn[0]) * 0.55,
             diag=(mx[0] - mn[0]) * 0.3, grueso=0.9, bisel=0.03)
    agregar_geometria(g, datos, cola, m, mat_idx)


def main(entrada, salida):
    g, datos = cargar(entrada)
    n = recolorear(g, datos)
    idx = materiales(g)
    h = hilos_de_luz(g, datos)
    import alientos
    alientos.aplicar(g, datos, "luz", agregar_geometria)
    emblemas(g, datos, idx)
    for nodo in g["nodes"]:
        if nodo.get("name") == "Dragon_del_Trueno":
            nodo["name"] = "Dragon_de_Luz"
    g["asset"]["generator"] = "gatos-vs-perros dragon_luz.py (desde el Dragón del Trueno)"
    guardar(salida, g, datos)
    print("ok", salida, "colores cambiados:", n, "efectos suavizados:", h, "animaciones:", len(g["animations"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
