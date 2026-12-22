#!/usr/bin/env python3
"""Datos de las zonas para la web (servidor/web/datos/zonas.json): al tocar una zona en "Un mundo de bloques gigante"
se abre su ficha con los monstruos que salen ahí (retrato, estadísticas, qué sueltan) y dónde aparecen en el mapa.

Lee juego/datos/mundo/indice.json (zonas y puntos de monstruos), juego/datos/campamentos.json (campamentos),
juego/datos/monstruos.json y juego/datos/forja.json. Los puntos van en píxeles del mapa de la web (datos/mapa.json),
con la misma cuenta que el mapa del juego (juego/hud/mapa_dibujo.gd a_pixel y arte/hud/plano_mundo.json).
Retratos: herramientas/monstruos_web.gd.  Volver a correrlo cuando cambien monstruos o zonas:

    python3 herramientas/zonas_web.py
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "juego", "datos")
SALIDA = os.path.join(RAIZ, "servidor", "web", "datos", "zonas.json")
ALTO_SUELO = 15.0
RANGO = {"normal": "Normal", "minijefe": "Minijefe", "jefe": "Jefe"}
ISLA = {"gatos": "Isla de los gatos", "perros": "Isla de los perros", "neutral": "Continente central"}


def cargar(*partes):
    return json.load(open(os.path.join(DATOS, *partes), encoding="utf-8"))


def main():
    plano = json.load(open(os.path.join(RAIZ, "arte", "hud", "plano_mundo.json"), encoding="utf-8"))
    der, arr, k = plano["derecha"], plano["arriba"], float(plano["pixeles"])
    r0, u0 = float(plano["min_derecha"]), float(plano["max_arriba"])

    def a_pixel(x, z, y=ALTO_SUELO):
        d = x * der[0] + y * der[1] + z * der[2]
        u = x * arr[0] + y * arr[1] + z * arr[2]
        return [round((d - r0) * k, 1), round((u0 - u) * k, 1)]

    indice = cargar("mundo", "indice.json")
    campos = cargar("campamentos.json")
    monstruos = {m["id"]: m for m in cargar("monstruos.json")["monstruos"]}
    forja = cargar("forja.json")
    tramos = {t["tramo"]: t for t in forja["tramos"]}
    materiales = {m["id"]: m for m in forja["materiales"]}
    cartas = {c["monstruo"]: c for c in forja["cartas"]}
    montura = forja.get("botin_montura", {})
    mat_montura = {m["id"]: m for m in forja.get("materiales_montura", [])}

    def tramo_de(nivel):
        return min(max(1 + (max(1, nivel) - 1) // 10, 1), len(tramos))

    def botin(m):
        t = tramo_de(int(m["nivel"]))
        suelta = [materiales.get("mat_%d_a" % t, {}).get("nombre"), materiales.get("mat_%d_b" % t, {}).get("nombre")]
        raro = [materiales.get("mat_%d_esencia" % t, {}).get("nombre"), materiales.get("mat_%d_nucleo" % t, {}).get("nombre")]
        r = {"tramo": tramos[t]["nombre"], "color": tramos[t]["color"], "comunes": [s for s in suelta if s],
             "raros": [s for s in raro if s], "seguro": m["rango"] != "normal"}
        c = cartas.get(m["id"])
        if c:
            r["carta"] = {"nombre": c["nombre"], "texto": c.get("texto", "")}
        mm = montura.get("por_monstruo", {}).get(str(m.get("modelo", m["id"])))
        if mm and m["rango"] != "normal" and mm in mat_montura:
            r["montura"] = mat_montura[mm]["nombre"]
        return r

    # zona de cada punto (rectángulo de la zona en el mundo)
    rects = []
    for z in indice["zonas"]:
        o = z["origen"]
        rects.append((z["id"], float(o["x"]), float(o["z"]), float(o["x"]) + float(z["ancho"]), float(o["z"]) + float(z["largo"])))

    def zona_de(x, z):
        for zid, x0, z0, x1, z1 in rects:
            if x0 <= x < x1 and z0 <= z < z1:
                return zid
        return None

    puntos = {}                                     # zona -> monstruo -> [[px, py], ...]
    for p in indice.get("monstruos", []) + campos.get("monstruos", []):
        zid = zona_de(float(p["x"]), float(p["z"]))
        if zid is None or p["tipo"] not in monstruos:
            continue
        puntos.setdefault(zid, {}).setdefault(p["tipo"], []).append(a_pixel(float(p["x"]), float(p["z"])))

    salida = {"zonas": {}}
    for z in indice["zonas"]:
        if z.get("bando") == "arena":
            continue
        zid = z["id"]
        x0, z0 = float(z["origen"]["x"]), float(z["origen"]["z"])
        x1, z1 = x0 + float(z["ancho"]), z0 + float(z["largo"])
        lista = []
        for mid, m in monstruos.items():
            if zid not in m.get("zonas", [m.get("zona")]):
                continue
            lista.append({
                "id": mid, "nombre": m["nombre"], "nivel": int(m["nivel"]), "rango": RANGO.get(m["rango"], m["rango"]),
                "vida": int(m["vida"]), "ataque": int(m["ataque"]), "exp": int(m["exp"]),
                "agresivo": bool(m.get("agresivo", False)) and zid not in m.get("visita", []), "reaparece": int(m.get("reaparece", 30)),
                "velocidad": float(m.get("velocidad", 2.0)), "img": "/img/monstruos/%s.webp" % mid,
                "botin": botin(m), "puntos": puntos.get(zid, {}).get(mid, []),
            })
        lista.sort(key=lambda x: (x["rango"] != "Normal", x["nivel"]))
        salida["zonas"][z["nombre"]] = {
            "id": zid, "nombre": z["nombre"], "nivel": z.get("nivel", ""), "isla": ISLA.get(z.get("bando"), ""),
            "bando": z.get("bando"),
            "poligono": [a_pixel(x0, z0), a_pixel(x1, z0), a_pixel(x1, z1), a_pixel(x0, z1)],
            "monstruos": lista,
        }
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(z["monstruos"]) for z in salida["zonas"].values())
    print("zonas:", len(salida["zonas"]), "monstruos en zonas:", n, "->", os.path.relpath(SALIDA, RAIZ))


if __name__ == "__main__":
    main()
