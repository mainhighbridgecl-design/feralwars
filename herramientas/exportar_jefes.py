"""Jefes elementales: del diseño vóxel (herramientas/jefes_elementales.py) al juego.

python3 herramientas/exportar_jefes.py            (todos)
python3 herramientas/exportar_jefes.py nerelia    (solo los que se nombren)

Por cada jefe deja:
  arte3d/jefes_elementales/<id>/<parte>.glb   una malla por parte (cuerpo, cabeza, ala_i, ala_d, cola, sello...)
y en juego/datos/jefes_elementales.json sus datos: nombre, elemento, habilidades, medidas, y para cada parte cómo se
anima (tipo, pivote, eje, amplitud, frecuencia...), las luces que salen de sus partes encendidas y los puntos
desde donde brotan sus partículas. Lo arma en el juego juego3d/jefes/jefe_elemental.gd.

- Las partes las marca el diseño con parte(m, "nombre") (ver jefes_elementales.py). "polvo" no se exporta:
  en el juego son partículas de verdad.
- Resolución: el diseño se reduce a la mitad (cada 2x2x2 vóxeles = 1), así el vóxel del jefe es del tamaño del
  de los personajes y la malla pesa 4 veces menos. Los vóxeles encendidos (ojos, lava, runas) se conservan.
- Escala: 1 vóxel = 1/14 de bloque (los jefes miden de 3 a 6 bloques: 2 a 3 veces un gato).
"""
import importlib.util, json, math, os, sys
from collections import Counter

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PEDIDOS = [a.lower() for a in sys.argv[1:]]
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ex = _cargar("exportar_3d", "exportar_3d.py")
je = _cargar("jefes_elementales", "jefes_elementales.py")
jm = _cargar("jefes_mapa", "jefes_mapa.py")         # jefes del mapa: mismo formato, van al mismo JSON con "tipo": "mapa"

VOX = 1.0 / 14.0
SIN_EXPORTAR = {"polvo"}
NO_ESTRUCTURA = {"parpado_sup", "parpado_inf", "polvo", "suelo", "sello", "humo", "aliento", "llamas", "arcos", "haz", "rayos", "ventisca",
                 "almas", "fuegos", "flotantes", "nubes", "baba", "orbita", "sol"}

# tipo de animación por nombre de parte (prefijo). El juego los mueve en el shader (jefe_elemental.gdshader).
#   0 quieto · 1 aleteo · 2 onda · 3 giro · 4 flota · 5 cabeceo · 6 llama · 7 pulso · 8 balanceo (brazos)
#   9 parpadeo (párpados: casi siempre abiertos, se cierran rápido cada tanto)
ANIM = [
    ("parpado_sup", 9, dict(amp=0.62, frec=0.19)),
    ("parpado_inf", 9, dict(amp=-0.62, frec=0.19)),
    ("ojo", 5, dict(amp=0.12, frec=0.21)),
    ("ala_", 1, dict(amp=0.32, frec=0.45)),
    ("brazo_", 8, dict(amp=0.16, frec=0.35)),
    ("cabeza", 5, dict(amp=0.07, frec=0.32)),
    ("cuello_", 2, dict(amp=0.10, frec=0.28)),
    ("cuello", 2, dict(amp=0.06, frec=0.25)),
    ("torso", 2, dict(amp=0.05, frec=0.22)),
    ("cola", 2, dict(amp=0.16, frec=0.35)),
    ("colas", 2, dict(amp=0.12, frec=0.3)),
    ("tentaculos", 2, dict(amp=0.12, frec=0.3)),
    ("volantes", 2, dict(amp=0.10, frec=0.5)),
    ("brazos", 2, dict(amp=0.12, frec=0.25)),
    ("lianas", 2, dict(amp=0.14, frec=0.3)),
    ("aleta", 2, dict(amp=0.10, frec=0.8)),
    ("melena", 2, dict(amp=0.12, frec=0.6)),
    ("mechones", 2, dict(amp=0.10, frec=0.4)),
    ("tunica", 2, dict(amp=0.06, frec=0.35)),
    ("trompa", 2, dict(amp=0.12, frec=0.3)),
    ("baba", 2, dict(amp=0.10, frec=0.6)),
    ("anillo_0", 3, dict(vel=0.55)),                 # Ofaniel: cada anillo a su ritmo y el del medio al revés
    ("anillo_1", 3, dict(vel=-0.95)),
    ("anillo_2", 3, dict(vel=0.32)),
    ("anillo", 3, dict(vel=0.6)),
    ("orbita", 3, dict(vel=0.35)),
    ("sol", 3, dict(vel=0.25)),
    ("ventisca", 3, dict(vel=0.9)),
    ("almas", 3, dict(vel=0.5)),
    ("fuegos", 3, dict(vel=0.4)),
    ("rayos", 3, dict(vel=0.3)),
    ("sello", 3, dict(vel=0.12)),
    ("nubes", 4, dict(amp=0.08, frec=0.25)),
    ("flotantes", 4, dict(amp=0.25, frec=0.3)),
    ("humo", 4, dict(amp=0.10, frec=0.2)),
    ("aliento", 6, dict(amp=0.06, frec=1.0)),
    ("llamas", 6, dict(amp=0.06, frec=1.2)),
    ("columna", 6, dict(amp=0.05, frec=1.6)),
    ("arcos", 6, dict(amp=0.05, frec=2.0)),
    ("haz", 6, dict(amp=0.03, frec=0.8)),
    ("campana", 7, dict(amp=0.06, frec=0.45)),
]
EJE_VERTICAL = {"ventisca", "almas", "fuegos", "sello", "orbita"}


def anim_de(parte):
    for pref, tipo, p in ANIM:
        if parte == pref or (pref.endswith("_") and parte.startswith(pref)) or parte.startswith(pref):
            return tipo, dict(p)
    return 0, {}


def brillante(c):
    mx, mn = max(c), min(c)
    sat = (mx - mn) / max(mx, 1)
    return (mx > 225 and sat > 0.4) or (mx > 248 and mn > 200 and sat > 0.03)


def reducir(v, partes):
    celdas = {}
    for k, c in v.items():
        pt = partes.get(k, "cuerpo")
        if pt in SIN_EXPORTAR:
            continue
        celdas.setdefault((k[0] // 2, k[1] // 2, k[2] // 2), []).append((c, pt))
    out, out_p = {}, {}
    for k, lst in celdas.items():
        br = [c for c, _ in lst if brillante(c)]
        if len(lst) >= 2 or br:
            cs = br if (br and (len(br) * 2 >= len(lst) or len(lst) < 3)) else [c for c, _ in lst]
            out[k] = Counter(cs).most_common(1)[0][0]
            out_p[k] = Counter(p for _, p in lst).most_common(1)[0][0]
    return out, out_p


def _norm(v):
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-6 else v


def slug(nombre):
    base = nombre.split(",")[0].lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
        base = base.replace(a, b)
    return "".join(ch for ch in base if ch.isalnum())


def kmedias(P, k, it=12):
    rnd = np.random.default_rng(3)
    C = P[rnd.choice(len(P), size=min(k, len(P)), replace=False)]
    for _ in range(it):
        d = ((P[:, None, :] - C[None, :, :]) ** 2).sum(-1)
        a = d.argmin(1)
        C = np.array([P[a == j].mean(0) if (a == j).any() else C[j] for j in range(len(C))])
    return C, a


def exportar(clave, nombre_el, luz, nombre, fn, habilidades):
    jid = slug(nombre)
    m = fn()
    v, partes = reducir(m.v, m.v.partes)
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    y0 = min(ys)
    sello = [k for k in v if partes[k] == "sello"]
    base = sello if sello else list(v)
    cx = (min(k[0] for k in base) + max(k[0] for k in base) + 1) / 2.0
    cz = (min(k[2] for k in base) + max(k[2] for k in base) + 1) / 2.0
    v = {(x, y - y0, z): c for (x, y, z), c in v.items()}
    partes = {(x, y - y0, z): p for (x, y, z), p in partes.items()}

    def metros(x, y, z):
        return [round((x + 0.5 - cx) * VOX, 4), round((y + 0.5) * VOX, 4), round((z + 0.5 - cz) * VOX, 4)]

    carpeta = os.path.join(RAIZ, "arte3d", "jefes_elementales", jid)
    os.makedirs(carpeta, exist_ok=True)
    for f in os.listdir(carpeta):
        if f.endswith(".glb"):
            os.remove(os.path.join(carpeta, f))
    por_parte = {}
    for k, p in partes.items():
        por_parte.setdefault(p, []).append(k)
    info_partes = {}
    caras_total = 0
    base_est = {"cuerpo", "torso", "campana", "cabeza", "cuello"}
    estructura = set(k for k, p in partes.items() if p in base_est)
    for p, ks in sorted(por_parte.items()):
        sub = {k: v[k] for k in ks}
        # las caras que tocan otra parte se dibujan igual (si la parte se mueve no queda un agujero)
        P, N, T, C, I = ex.malla(sub, (cx, cz), escala=VOX)
        ex.escribir_glb(os.path.join(carpeta, p + ".glb"), p, P, N, T, C, I)
        caras_total += len(I) // 6
        A = np.array([metros(*k) for k in ks], np.float32)
        tipo, prm = anim_de(p)
        centro = A.mean(0)
        # pivote: donde la parte se une al resto (vecinos de otra parte estructural)
        mio = set(ks)
        contacto = [k for k in ks for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
                    if (k[0] + d[0], k[1] + d[1], k[2] + d[2]) in estructura and (k[0] + d[0], k[1] + d[1], k[2] + d[2]) not in mio]
        if tipo in (3, 7) or not contacto:
            piv = (A.min(0) + A.max(0)) / 2.0
        else:
            piv = np.array([metros(*k) for k in contacto], np.float32).mean(0)
        if tipo == 3:
            if any(p.startswith(e) for e in EJE_VERTICAL):
                eje = np.array([0, 1, 0], np.float32)
                piv = np.array([0.0, piv[1], 0.0], np.float32) if p != "orbita" else np.array([piv[0], piv[1], piv[2]], np.float32)
            else:
                cov = np.cov((A - A.mean(0)).T)
                w, vec = np.linalg.eigh(cov)
                eje = _norm(vec[:, 0])
                piv = A.mean(0)
        if p.startswith("parpado") and "ojo" in por_parte:
            O = np.array([metros(*k) for k in por_parte["ojo"]], np.float32)
            piv = (O.min(0) + O.max(0)) / 2.0
        if p == "ojo":
            piv = (A.min(0) + A.max(0)) / 2.0
        hacia = _norm(centro - piv)
        if float(np.linalg.norm(centro - piv)) < 1e-3:
            hacia = np.array([0, 1, 0], np.float32)
        largo = float(np.max(np.linalg.norm(A - piv, axis=1))) if len(A) else 1.0
        arriba = np.array([0, 1, 0], np.float32)
        if tipo in (1, 5, 8):
            hh = _norm(np.array([hacia[0], 0, hacia[2]], np.float32))
            if np.linalg.norm(hh) < 1e-3:
                hh = np.array([0, 0, 1], np.float32)
            eje = _norm(np.cross(hh, arriba))
        elif tipo in (2, 6):
            e = np.cross(hacia, arriba)
            eje = _norm(e) if np.linalg.norm(e) > 0.2 else np.array([1, 0, 0], np.float32)
        elif tipo == 9:                                               # parpadeo: gira sobre el eje lateral del jefe
            g = math.radians(getattr(m, "giro", 0.0))
            eje = np.array([math.cos(g), 0.0, math.sin(g)], np.float32)
        elif tipo not in (3,):
            eje = arriba
        fase = (sum(ord(ch) * (i + 1) for i, ch in enumerate(p)) % 628) / 100.0
        if p.endswith("_d") and tipo == 8:
            fase = math.pi                                            # brazos alternados
        if tipo == 1:
            fase = 0.0                                                # las dos alas a la vez
        if p.startswith("cuello_"):
            fase = int(p.split("_")[1]) * 0.9
        if tipo == 9:
            fase = 0.0                                                # los dos párpados a la vez
        info_partes[p] = {
            "archivo": p + ".glb", "tipo": tipo,
            "pivote": [round(float(c), 4) for c in piv], "eje": [round(float(c), 4) for c in eje],
            "hacia": [round(float(c), 4) for c in hacia], "largo": round(max(largo, 0.05), 4),
            "amp": prm.get("amp", 0.0), "frec": prm.get("frec", 0.0), "vel": prm.get("vel", 0.0),
            "fase": round(fase, 3),
        }
    # luces: grupos de vóxeles encendidos
    brill = [(k, c) for k, c in v.items() if brillante(c) and partes[k] not in ("sello",)]
    luces, puntos = [], []
    if brill:
        P = np.array([metros(*k) for k, _ in brill], np.float32)
        Cc = np.array([c for _, c in brill], np.float32) / 255.0
        cen, asig = kmedias(P, 3)
        for j in range(len(cen)):
            sel = asig == j
            if sel.sum() < 4:
                continue
            col = Cc[sel].mean(0)
            col = col / max(col.max(), 1e-3)
            luces.append({"pos": [round(float(c), 3) for c in cen[j]], "color": [round(float(c), 3) for c in col],
                          "peso": round(float(sel.sum()) / len(P), 3)})
        rnd = np.random.default_rng(5)
        idx = rnd.choice(len(P), size=min(256, len(P)), replace=False)
        puntos = [[round(float(c), 3) for c in P[i]] for i in idx]
    alto = (max(k[1] for k in v) + 1) * VOX
    radio = max(max(xs) - min(xs) + 1, max(zs) - min(zs) + 1) * VOX / 2.0
    n, t = (nombre.split(",", 1) + [""])[:2]
    print("ok", jid, "partes", len(info_partes), "caras", caras_total, "alto", round(alto, 2))
    return {
        "id": jid, "nombre": n.strip(), "titulo": t.strip(), "elemento": clave, "nombre_elemento": nombre_el,
        "color": [round(c / 255.0, 3) for c in luz], "habilidades": habilidades,
        "alto": round(alto, 3), "radio": round(radio, 3), "frente_yaw": round(-math.radians(getattr(m, "giro", 0.0)), 4),
        "partes": info_partes, "luces": luces, "puntos_brillo": puntos,
    }


def main():
    ruta = os.path.join(RAIZ, "juego", "datos", "jefes_elementales.json")
    previos = {}
    if PEDIDOS and os.path.exists(ruta):
        previos = {d["id"]: d for d in json.load(open(ruta, encoding="utf-8"))["jefes"]}
    lista = []
    for clave, nombre_el, luz, oscuro, jefes in je.ELEMENTOS:
        for nombre, fn, hab in jefes:
            jid = slug(nombre)
            if PEDIDOS and jid not in PEDIDOS:
                if jid in previos:
                    lista.append(previos[jid])
                continue
            lista.append(exportar(clave, nombre_el, luz, nombre, fn, hab))
    nombres_el = {c: n for c, n, *_ in je.ELEMENTOS}
    for jid, nombre, zona, clave, fn, hab, luz, _osc in jm.JEFES:
        if PEDIDOS and jid not in PEDIDOS:
            if jid in previos:
                lista.append(previos[jid])
            continue
        d = exportar(clave, nombres_el.get(clave, clave), luz, nombre, fn, hab)
        d.update({"tipo": "mapa", "zona": zona})
        lista.append(d)
    datos = {"_nota": "Generado por herramientas/exportar_jefes.py. Jefes elementales y del mapa (tipo mapa): todavía sin lugar en el mundo.",
             "jefes": lista}
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print("ok", ruta)


if __name__ == "__main__":
    main()
