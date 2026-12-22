"""Islas Suspendidas de la Herida (capítulo 3 de la propuesta del mapa, dic 2026): tierra arrancada al cielo que flota
al norte del Espinazo del Titán, con el Faro Astral en la isla mayor.

Uso:  python3 herramientas/islas_suspendidas.py [--salida carpeta]      (después de generar_mundo_v2.py centro)

Escribe juego/datos/mundo/c_islas.json y su línea en indice.json. Las islas son columnas de cubos que NO empiezan en
y = 0 (flotan): arriba pasto y flores, abajo roca que se afina hacia el mar, cristales de la Herida y cascadas que caen
al vacío. Se llega caminando por el Puente del Cielo, que sale de la costa norte del Espinazo: primero una calzada de
piedra (columnas desde el mar, porque sobre el agua hay un muro invisible de 10 bloques) y después un puente de losas
que sube de a 1 bloque por celda hasta la isla mayor. Otros puentes unen las islas entre sí.
Coordenadas en celdas finas del mundo (1 celda = 1 cubo grande = 3 bloques); alturas en bloques salvo que diga cubos.
"""
import json, math, os, random, sys
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = 3
ID = "c_islas"
RECT = (282, -450, 270, 159)          # x0, z0, ancho, largo (celdas): z hasta -291, donde empieza la grilla del centro
DATOS = dict(nombre="Islas Suspendidas de la Herida", nivel="Capítulo 3 · Nv 90–100", bando="neutral")
# (x, z, radio, cubo de arriba): la isla mayor es la del Faro Astral
ISLAS = [(410, -360, 23, 15), (350, -376, 13, 14), (470, -380, 14, 16), (312, -348, 9, 13), (510, -350, 9, 14),
         (408, -418, 12, 17), (362, -424, 8, 16), (456, -424, 8, 17)]
PUENTES_ISLAS = [(0, 1), (0, 2), (1, 3), (2, 4), (0, 5), (5, 6), (5, 7)]
PASTO, PASTO_C, TIERRA, ROCA, ROCA_O = (124, 196, 96), (138, 206, 106), (128, 90, 58), (104, 96, 124), (84, 76, 104)
CRISTAL_T, CRISTAL_L = (204, 150, 255), (150, 92, 232)
AGUA, AGUA_C, PIEDRA, PIEDRA_C, MADERA = (66, 140, 210), (110, 176, 232), (150, 146, 140), (176, 172, 166), (176, 124, 72)
FLORES = [(255, 236, 110), (255, 160, 190), (250, 250, 255), (190, 160, 255)]


def ruido(x, z, s):
    return (math.sin(x * 0.37 + s) * math.cos(z * 0.41 - s * 1.3) + math.sin((x + z) * 0.19 + s * 2.1)) * 0.25 + 0.5


def alturas_tierra(carpeta, ids):
    """Altura en bloques de cada celda (x, z) de unas zonas ya generadas (cubos de 3 y losas)."""
    alto = {}
    ind = json.load(open(os.path.join(carpeta, "indice.json"), encoding="utf-8"))
    for z_ in ind["zonas"]:
        if z_["id"] not in ids:
            continue
        for p in z_.get("partes", [z_]):
            d = json.load(open(os.path.join(carpeta, p["archivo"]), encoding="utf-8"))
            c = d["cubos"]
            for i in range(0, len(c), 8):
                if c[i + 3] == 3 and (int(c[i + 7]) & 3) == 0:
                    k = (int(c[i]) // 3, int(c[i + 2]) // 3)
                    alto[k] = max(alto.get(k, 0), int(c[i + 1]) + 3)
            l = d.get("losas", [])
            for i in range(0, len(l), 9):
                k = (int(l[i]) // 3, int(l[i + 2]) // 3)
                alto[k] = max(alto.get(k, 0), int(l[i + 1]) + int(l[i + 4]))
    return alto


def main():
    carpeta = os.path.join(RAIZ, "juego", "datos", "mundo")
    if "--salida" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--salida") + 1]
    rnd = random.Random(2026)
    x0, z0, an, la = RECT
    cubos, losas, deco, luces = [], [], [], []

    def cubo(cx, cy_bloques, cz, c, cl=0, top=None):
        cod = cl
        if top is not None and tuple(top) != tuple(c):
            cod += 4 * (int(top[0]) << 16 | int(top[1]) << 8 | int(top[2]))
        cubos.extend([cx * E, int(cy_bloques), cz * E, E, int(c[0]), int(c[1]), int(c[2]), cod])

    def var(c, k=0.04):
        f = 1 + rnd.uniform(-k, k)
        return tuple(max(0, min(255, int(v * f))) for v in c)

    # ---- islas: celda -> (arriba en cubos, abajo en cubos)
    isla = {}
    for n, (ix, iz, r, top) in enumerate(ISLAS):
        for z in range(int(iz - r - 2), int(iz + r + 3)):
            for x in range(int(ix - r - 2), int(ix + r + 3)):
                d = math.hypot(x - ix, z - iz) / r + (ruido(x, z, n) - 0.5) * 0.3
                if d >= 1:
                    continue
                t = top + (1 if ruido(x * 2, z * 2, n + 7) > 0.72 and d < 0.7 else 0)
                b = int(round(top - 2 - r * 0.9 * (1 - d) ** 0.75))
                isla[(x, z)] = (t, max(1, b), n)
    # ---- puente del cielo desde la costa norte del Espinazo hasta la isla mayor
    tierra = alturas_tierra(carpeta, {"c_espinazo"})
    costa = [(x, z) for (x, z), h in tierra.items() if 400 <= x <= 420 and h > 3]
    sx, sz = min(costa, key=lambda c: (c[1], abs(c[0] - 410)))
    inicio_y = tierra[(sx, sz)]
    principal = ISLAS[0]
    destino_z = int(principal[1] + principal[2] - 3)                 # dentro del borde sur de la isla mayor
    puente = []                                                      # (x, z, alto del piso en bloques)
    y = float(inicio_y)
    meta = principal[3] * E
    pasos = sz - destino_z
    for k in range(1, pasos + 1):
        z = sz - k
        x = int(round(410 + 5 * math.sin(k / 9.0)))
        if (x, z) in isla:
            break
        y = min(meta, y + max(0.0, (meta - y) / max(1, pasos - k + 1)) + 0.15)
        puente.append((x, z, int(round(min(y, meta)))))
    # suben de a 1 bloque como mucho
    for i in range(1, len(puente)):
        x, z, h = puente[i]
        puente[i] = (x, z, min(h, puente[i - 1][2] + 1))
    # ---- puentes entre islas (al nivel de sus pisos, rampa suave)
    for (a, b) in PUENTES_ISLAS:
        ax, az, ar, at = ISLAS[a]; bx, bz, br, bt = ISLAS[b]
        L = int(math.hypot(bx - ax, bz - az))
        for k in range(L + 1):
            t = k / L
            x = int(round(ax + (bx - ax) * t)); z = int(round(az + (bz - az) * t))
            if (x, z) in isla or (x, z) in {(p[0], p[1]) for p in puente}:
                continue
            puente.append((x, z, int(round((at + (bt - at) * t) * E))))
    en_puente = {(x, z): h for (x, z, h) in puente}

    # ---- mar del rectángulo (el juego no tiene mar fuera de las zonas)
    for z in range(z0, z0 + la):
        for x in range(x0, x0 + an):
            if (x, z) in tierra and tierra[(x, z)] > 0:
                continue                                               # (no pasa: el rectángulo empieza al norte)
            h = en_puente.get((x, z))
            if h is not None and h < 18:
                # calzada de piedra desde el mar: columnas de cubos y una losa arriba
                llenos, resto = divmod(h, E)
                for yy in range(llenos):
                    cubo(x, yy * E, z, var(PIEDRA), 0, var(PIEDRA_C) if (yy == llenos - 1 and not resto) else None)
                if resto:
                    losas.extend([x * E, llenos * E, z * E, E, resto, *var(PIEDRA), 0 + 4 * (PIEDRA_C[0] << 16 | PIEDRA_C[1] << 8 | PIEDRA_C[2])])
                continue
            cubo(x, 0, z, AGUA_C if (x * 3 + z * 7) % 11 == 0 else AGUA, 1)
    # puente alto: losa de madera clara sobre pilares de cristal
    for (x, z), h in en_puente.items():
        if (x, z) in isla or h < 18:
            continue
        losas.extend([x * E, h - 1, z * E, E, 1, *MADERA, 0])
        if (x + z) % 7 == 0:
            for yy in range(3, h - 1):
                cubos.extend([x * E + 1, yy, z * E + 1, 1, *CRISTAL_L, 0])
            luces.append([x * E + 1.5, h + 0.5, z * E + 1.5, 200, 150, 255, 3.0])
    # ---- columnas de las islas
    for (x, z), (t, b, n) in isla.items():
        for cy in range(b, t):
            if cy == t - 1:
                cubo(x, cy * E, z, var(TIERRA), 0, var(PASTO if (x + z) % 5 else PASTO_C))
            elif cy >= t - 3:
                cubo(x, cy * E, z, var(TIERRA))
            else:
                cubo(x, cy * E, z, var(ROCA if (cy + x) % 3 else ROCA_O))
    # cristales, flores y cascadas
    for (x, z), (t, b, n) in isla.items():
        r = rnd.random()
        if (x, z) in en_puente:
            continue
        if r < 0.05 and not (n == 0 and math.hypot(x - ISLAS[0][0], z - ISLAS[0][1]) < 5):
            alto = rnd.choice([2, 3, 3, 4])
            for k in range(alto):
                cubos.extend([x * E + 1, t * E + k, z * E + 1, 1, *(CRISTAL_T if k == alto - 1 else CRISTAL_L), 0])
            if rnd.random() < 0.3:
                luces.append([x * E + 1.5, t * E + alto, z * E + 1.5, 190, 120, 255, 4.0])
        elif r < 0.4:
            deco.append([round(x * E + rnd.uniform(0, 1.7), 2), t * E, round(z * E + rnd.uniform(0, 1.7), 2),
                         round(1.4 / 3, 3), *rnd.choice(FLORES), 3])
        elif r < 0.55:
            deco.append([round(x * E + rnd.uniform(0, 1.5), 2), t * E, round(z * E + rnd.uniform(0, 1.5), 2),
                         round(1.6 / 3, 3), 80, 158, 66, 3])
    for n, (ix, iz, r, top) in enumerate(ISLAS):
        if r < 12:
            continue
        zc = iz
        while (ix, zc + 1) in isla:
            zc += 1
        for x in range(ix - 1, ix + 2):
            if (x, zc + 1) in isla or (x, zc + 1) in en_puente:
                continue
            t, b, _n = isla.get((x, zc), (top, top - 4, n))
            for yy in range(max(2, b * E - 24), t * E - 1):
                cubos.extend([x * E, yy, (zc + 1) * E, 1, *(AGUA_C if yy % 2 else AGUA), 3])
    # ---- el Faro Astral en la isla mayor
    fx, fz, _r, ft = ISLAS[0]
    g = ft * E
    for k in range(8):
        for dx in range(3):
            for dz in range(3):
                if k % 3 == 2 and dx == 1 and dz == 1:
                    continue
                c = (240, 238, 250) if k % 2 == 0 else (150, 100, 230)
                cubos.extend([fx * E - 1 + dx, g + k * 2, fz * E - 1 + dz, 1, *c, 0])
                cubos.extend([fx * E - 1 + dx, g + k * 2 + 1, fz * E - 1 + dz, 1, *c, 0])
    for k in range(3):
        cubos.extend([fx * E, g + 16 + k, fz * E, 1, *((230, 190, 255) if k < 2 else (255, 240, 200)), 0])
    luces.append([fx * E + 0.5, g + 19, fz * E + 0.5, 210, 160, 255, 14.0])
    for (x, y_, z) in [(fx * E, g + 1, fz * E + 2)]:
        cubos.extend([x, y_ - 1, z, 1, 40, 30, 60, 0])                # puerta
    cubos.extend(c for i, d_ in enumerate(deco) for c in d_)

    zona = dict(id=ID, **DATOS, origen={"x": x0 * E, "z": z0 * E}, ancho=an * E, largo=la * E, escala=E,
                cubos=cubos, losas=losas, luces=luces, uniones=[], aparicion={}, objetos=[])
    with open(os.path.join(carpeta, ID + ".json"), "w", encoding="utf-8") as f:
        json.dump(zona, f, ensure_ascii=False, separators=(",", ":"))
    ruta = os.path.join(carpeta, "indice.json")
    ind = json.load(open(ruta, encoding="utf-8"))
    ind["zonas"] = [z_ for z_ in ind["zonas"] if z_["id"] != ID]
    ind["zonas"].append({"id": ID, "archivo": ID + ".json", **DATOS, "origen": zona["origen"], "ancho": zona["ancho"], "largo": zona["largo"]})
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(ind, f, ensure_ascii=False, indent=1)
    print(f"islas: {len(ISLAS)}  celdas {len(isla)}  puente del cielo {sum(1 for p in puente)} celdas desde ({sx},{sz}) a {inicio_y} bloques "
          f"hasta {meta}  cubos {len(cubos) // 8}  losas {len(losas) // 9}  {os.path.getsize(os.path.join(carpeta, ID + '.json')) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
