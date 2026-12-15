"""Cara a elegir (dic 2026): ojos y boca del personaje, en piezas aparte que el juego pone sobre el cuerpo.

    python3 herramientas/caras.py

Al crear el personaje se eligen los ojos (personajes_v2.OJOS) y la boca (personajes_v2.BOCAS). Para no exportar
un cuerpo por cada combinación, la cara sale de los modelos y va en piezas chicas:

  arte3d/caras/<carpeta>/ojos_<n>.glb, boca_<n>.glb                 sobre el cuerpo sin ropa (cuerpo_<cuadro>.glb)
  arte3d/caras/<carpeta>/vestida_ojos_<n>.glb, vestida_boca_<n>.glb sobre el modelo vestido (<cuadro>.glb)

(<carpeta> = <lado>_<raza> o <lado>_<raza>_hembra). La cabeza no se mueve entre cuadros, así que una pieza sirve
para todos. Este script también vuelve a escribir los cuerpos de arte3d/personajes/<carpeta>/ sin los vóxeles de
la cara que cambian entre opciones (el resto queda igual). Por eso hay que correrlo DESPUÉS de
exportar_3d.py, exportar_equipo.py y sexos.py (que escriben los cuerpos con la cara de siempre).

  arte3d/caras/con_casco.json   {carpeta: {"boca": 0}}: con el casco puesto esa parte va con la opción 0, porque el
                                casco la tapa (el ninja: la máscara del casco tapa el hocico y chocaría con otras bocas)

Revisa, y se detiene si algo no calza:
  - que ojos y boca no se toquen y que cualquier combinación arme exactamente el modelo de personajes_v2;
  - que la cara sea la misma en todos los cuadros (si un arma pasara por delante, avisa);
  - que ninguna pieza de la cara choque con el casco, la armadura o el arma de esa carpeta.
Al final dibuja referencias/caras.png (todas las opciones).
"""
import importlib.util, json, os, random, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]

spec = importlib.util.spec_from_file_location("exportar_equipo", os.path.join(AQUI, "exportar_equipo.py"))
eqx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eqx)
ex, eq, pv2 = eqx.ex, eqx.eq, eqx.pv2
vx = pv2.vx

OPCIONES = (("ojos", pv2.OJOS), ("boca", pv2.BOCAS))


def malla_sin(voxeles, quitar, centro, seed=3, escala=None):
    """exportar_3d.malla sin los vóxeles de `quitar`, con el mismo color (±4 %) que antes en el resto:
    el azar se sigue sacando en el mismo orden para todos los vóxeles."""
    escala = escala or ex.VOXEL
    rnd = random.Random(seed)
    cx, cz = centro
    quedan = {k: c for k, c in voxeles.items() if k not in quitar}
    P, N, T, C, I = [], [], [], [], []
    for (x, y, z) in sorted(voxeles, key=lambda p: (p[0] + p[1] + p[2], p[1])):
        col = voxeles[(x, y, z)]
        n = 1 + rnd.uniform(-0.04, 0.04)
        if (x, y, z) in quitar:
            continue
        rgb = [max(0.0, min(1.0, c * n / 255.0)) for c in col]
        for d, esquinas in ex.CARAS.items():
            if (x + d[0], y + d[1], z + d[2]) in quedan:
                continue
            base = len(P)
            for (exx, ey, ez), uv in zip(esquinas, ex.UVS):
                P.append(((x + exx - cx) * escala, (y + ey) * escala, (z + ez - cz) * escala))
                N.append(d)
                T.append(uv)
                C.append(rgb + [1.0])
            I += [base, base + 1, base + 2, base, base + 2, base + 3]
    return (np.array(P, np.float32), np.array(N, np.float32), np.array(T, np.float32),
            np.array(C, np.float32), np.array(I, np.uint32))


def glb(ruta, nombre, voxeles, centro):
    P, N, T, C, I = eqx.malla_junta(voxeles, centro)
    ex.escribir_glb(ruta, nombre, P, N, T, C, I)


def modelo(lado, q, paso, desnudo):
    return pv2.personaje(lado, q, paso, desnudo=desnudo).v


def zonas(lado, q, desnudo):
    """{"ojos": Z, "boca": Z}: las celdas que cambian entre opciones, y las piezas {clave: [ {celda: color} ]}."""
    ref = modelo(lado, q, 0, desnudo)
    zona, piezas = {}, {}
    for clave, lista in OPCIONES:
        Z = set()
        vs = []
        for n in range(len(lista)):
            v = modelo(lado, dict(q, **{clave: n}), 0, desnudo)
            Z |= {k for k in set(v) | set(ref) if v.get(k) != ref.get(k)}
            vs.append(v)
        zona[clave] = Z
        piezas[clave] = [{k: v[k] for k in Z if k in v} for v in vs]
    if zona["ojos"] & zona["boca"]:
        raise SystemExit(f"ojos y boca se tocan: {sorted(zona['ojos'] & zona['boca'])}")
    Z = zona["ojos"] | zona["boca"]
    base = {k: c for k, c in ref.items() if k not in Z}
    for a in range(len(pv2.OJOS)):                  # cualquier combinación arma el modelo exacto
        for b in range(len(pv2.BOCAS)):
            armado = dict(base); armado.update(piezas["ojos"][a]); armado.update(piezas["boca"][b])
            if armado != modelo(lado, dict(q, ojos=a, boca=b), 0, desnudo):
                raise SystemExit(f"{lado} ojos {a} boca {b}: las piezas no arman el modelo")
    return ref, zona, piezas


def exportar(lado, rid, p, hembra, avisos, con_casco):
    q = pv2.hembra(rid, p) if hembra else p
    carpeta = f"{lado}_{rid}" + ("_hembra" if hembra else "")
    W = 15 + p.get("ancho", 0)
    centro = (W / 2.0, 5.5)
    c_pers = os.path.join(RAIZ, "arte3d", "personajes", carpeta)
    c_cara = os.path.join(RAIZ, "arte3d", "caras", carpeta)
    os.makedirs(c_cara, exist_ok=True)
    for f_ in os.listdir(c_cara):
        os.remove(os.path.join(c_cara, f_))
    n = 0
    for desnudo in (False, True):
        ref, zona, piezas = zonas(lado, q, desnudo)
        Z = zona["ojos"] | zona["boca"]
        todas = set().union(*(set(pz) for clave in piezas for pz in piezas[clave]))
        cuadros = pv2.cuadros_3d(q) + (pv2.CUADROS_ZARPAZO if desnudo else [])
        ropa = {}
        for tag, paso in cuadros:
            v = modelo(lado, q, paso, desnudo)
            raro = [k for k in Z if v.get(k) != ref.get(k)]
            if raro:
                avisos.append(f"{carpeta} {'cuerpo' if desnudo else 'vestida'} {tag}: algo tapa la cara en {len(raro)} celdas")
            quitar = {k for k in Z if k in v and v[k] == ref.get(k)}
            choque = [k for k in todas if k in v and k not in quitar]
            if choque:
                avisos.append(f"{carpeta} {tag}: la cara choca con el cuerpo en {sorted(choque)}")
            if desnudo:
                P, N, T, C, I = eqx.malla_junta({k: c for k, c in v.items() if k not in quitar}, centro)
                ex.escribir_glb(os.path.join(c_pers, f"cuerpo_{tag}.glb"), f"{carpeta}_cuerpo_{tag}", P, N, T, C, I)
                if p["arma"] in pv2.ARMAS_DOS_MANOS and (tag, paso) in pv2.cuadros_3d(p):
                    # el cuerpo con los brazos al medio (arma a dos manos puesta, en cada forma): la misma cara
                    for suf2, empuna in eqx.variantes_dos(p):
                        v2 = pv2.personaje(lado, q, paso, desnudo=True, empuna=empuna).v
                        P, N, T, C, I = eqx.malla_junta({k: c for k, c in v2.items() if k not in quitar}, centro)
                        ex.escribir_glb(os.path.join(c_pers, f"cuerpo_{tag}{suf2}.glb"), f"{carpeta}_cuerpo_{tag}{suf2}", P, N, T, C, I)
                for slot, por_r in eq.piezas(lado, q, paso)[1].items():
                    for r, pv in por_r.items():
                        for k in pv:
                            if k in todas:
                                ropa.setdefault(slot, set()).add(k)
            else:
                if hembra:
                    P, N, T, C, I = eqx.malla_junta({k: c for k, c in v.items() if k not in quitar}, centro)
                else:                               # los machos vestidos van con exportar_3d.malla (vóxel por vóxel)
                    P, N, T, C, I = malla_sin(v, quitar, centro)
                ex.escribir_glb(os.path.join(c_pers, f"{tag}.glb"), f"{carpeta}_{tag}", P, N, T, C, I)
            n += 1
        for slot, ks in ropa.items():
            if slot != "casco":
                raise SystemExit(f"{carpeta}: la cara choca con {slot} en {sorted(ks)}")
            # el casco del ninja tapa el hocico: con el casco puesto va la opción 0 (la de siempre), que no choca
            for clave, _lista in OPCIONES:
                chocan = [i for i, pz in enumerate(piezas[clave]) if set(pz) & ks]
                if 0 in chocan:
                    raise SystemExit(f"{carpeta}: {clave} 0 choca con el casco en {sorted(ks)}")
                if chocan:
                    con_casco.setdefault(carpeta, {})[clave] = 0
                    avisos.append(f"{carpeta}: con casco, {clave} {chocan} se cambia por la 0 (el casco la tapa)")
        pre = "" if desnudo else "vestida_"
        for clave, lista in OPCIONES:
            for i, pz in enumerate(piezas[clave]):
                if pz:
                    glb(os.path.join(c_cara, f"{pre}{clave}_{i}.glb"), f"{carpeta}_{pre}{clave}_{i}", pz, centro)
                    n += 1
    return n


# ---------------------------------------------------------------- lámina
E = 10


def _frente(v, x0, x1, y0, y1):
    """La cara de frente: por columna, el vóxel más adelantado."""
    im = Image.new("RGB", ((x1 - x0) * E, (y1 - y0) * E), (30, 36, 48))
    d = ImageDraw.Draw(im)
    mejor = {}
    for (x, y, z), c in v.items():
        if x0 <= x < x1 and y0 <= y < y1 and ((x, y) not in mejor or z > mejor[(x, y)][0]):
            mejor[(x, y)] = (z, c)
    for (x, y), (z, c) in mejor.items():
        f = min(1.0, 0.72 + 0.025 * z)
        col = tuple(int(a * f) for a in c)
        px, py = (x - x0) * E, (y1 - 1 - y) * E
        d.rectangle([px, py, px + E - 1, py + E - 1], fill=col, outline=tuple(int(a * 0.85) for a in col))
    return im


def lamina():
    """referencias/caras.png: cada opción de ojos y de boca en un gato y un perro, macho y hembra."""
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    razas = {rid: (lado, p) for lado, rid, p in pv2.RAZAS}
    casos = [("maine_coon", False), ("siames", True), ("golden_retriever", False), ("rottweiler", True)]
    filas = []
    for clave, lista in OPCIONES:
        for rid, hem in casos:
            lado, p = razas[rid]
            q = pv2.hembra(rid, p) if hem else p
            x0 = (p.get("ancho", 0)) // 2
            fila = [_frente(modelo(lado, dict(q, **{clave: n}), 0, True), x0 - 2, x0 + 17, 21, 37) for n in range(len(lista))]
            filas.append((clave, lista, f"{rid.replace('_', ' ').title()} {'hembra' if hem else 'macho'}", fila))
    cw, ch = filas[0][3][0].size
    ancho = 290 + max(len(fl[1]) for fl in filas) * (cw + 12)
    alto = 2 * 44 + len(filas) * (ch + 12) + 20
    hoja = Image.new("RGB", (ancho, alto), (20, 24, 34))
    d = ImageDraw.Draw(hoja)
    y = 10
    actual = None
    for clave, lista, nombre, fila in filas:
        if clave != actual:
            actual = clave
            d.text((10, y + 18), "OJOS" if clave == "ojos" else "BOCA", font=f, fill=(255, 214, 120), anchor="lm")
            nombres = pv2.OJOS_NOMBRE if clave == "ojos" else pv2.BOCAS_NOMBRE
            for i, n in enumerate(nombres):
                d.text((290 + i * (cw + 12) + cw // 2, y + 18), f"{i + 1}. {n}", font=f, fill=(255, 214, 120), anchor="mm")
            y += 44
        d.text((10, y + ch // 2), nombre, font=f, fill=(230, 230, 230), anchor="lm")
        for i, im in enumerate(fila):
            hoja.paste(im, (290 + i * (cw + 12), y))
        y += ch + 12
    hoja.save(os.path.join(RAIZ, "referencias", "caras.png"))
    return hoja.size


def main():
    avisos = []
    con_casco = {}
    total = 0
    for lado, rid, p in pv2.RAZAS:
        for hembra in (False, True):
            total += exportar(lado, rid, p, hembra, avisos, con_casco)
        print("ok", f"{lado}_{rid}")
    with open(os.path.join(RAIZ, "arte3d", "caras", "con_casco.json"), "w", encoding="utf-8") as f_:
        json.dump(con_casco, f_, ensure_ascii=False, indent=1, sort_keys=True)
    for a in avisos:
        print("AVISO", a)
    print("lámina", lamina())
    print("total", total, "modelos")


if __name__ == "__main__":
    main()
