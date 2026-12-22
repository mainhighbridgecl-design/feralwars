#!/usr/bin/env python3
"""Marcas del mapa del HUD: bases de cada bando y entradas de mazmorras.

Lee juego/datos/mundo/indice.json ("aparicion") y los objetos "mazmorra" de las zonas, y escribe
arte/hud/marcas_mapa.json (pequeño: así el juego no abre los ~27 MB de las zonas para dibujar el mapa).
Volver a correrlo cuando cambien las bases o las mazmorras:

    python3 herramientas/marcas_mapa.py
    python3 herramientas/marcas_mapa.py --mar   # además: el fondo azul oscuro de las fotos del mapa pasa al color
                                                # del agua (después de herramientas/foto_mapa.gd)
"""
import glob
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUNDO = os.path.join(RAIZ, "juego", "datos", "mundo")
SALIDA = os.path.join(RAIZ, "arte", "hud", "marcas_mapa.json")

NOMBRE_BASE = {"gatos": "Base de los gatos", "perros": "Base de los perros"}


def main():
    indice = json.load(open(os.path.join(MUNDO, "indice.json"), encoding="utf-8"))
    marcas = []
    for bando, p in sorted(indice.get("aparicion", {}).items()):
        marcas.append({"tipo": "base", "bando": bando, "nombre": NOMBRE_BASE.get(bando, "Base"),
                       "x": p["x"], "y": p.get("y", 15), "z": p["z"]})
    vistos = set()
    for archivo in sorted(glob.glob(os.path.join(MUNDO, "*.json"))):
        if os.path.basename(archivo) == "indice.json":
            continue
        try:
            d = json.load(open(archivo, encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if not isinstance(d, dict):
            continue
        for o in d.get("objetos", []):
            if o.get("tipo") != "mazmorra":
                continue
            clave = (o.get("nombre"), o.get("x"), o.get("z"))
            if clave in vistos:
                continue
            vistos.add(clave)
            marcas.append({"tipo": "mazmorra", "nombre": o.get("nombre", "Mazmorra"), "nivel": o.get("nivel", ""),
                           "x": o["x"], "y": o.get("y", 15), "z": o["z"]})
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump({"marcas": marcas}, f, ensure_ascii=False, indent=1)
    print("marcas:", len(marcas), "->", os.path.relpath(SALIDA, RAIZ))


def recolorear_mar():
    from PIL import Image
    import numpy as np
    fondos = [np.array([36, 91, 173]), np.array([48, 89, 160])]   # como sale el fondo de foto_mapa.gd
    agua = np.array([63, 137, 146])                                 # MAR_MAPA de foto_mapa.gd
    for p in sorted(glob.glob(os.path.join(RAIZ, "arte", "hud", "plano", "*.webp"))):
        a = np.asarray(Image.open(p).convert("RGB")).copy()
        b = a.astype(int)
        m = np.zeros(a.shape[:2], bool)
        for fondo in fondos:
            m |= np.abs(b - fondo).sum(axis=2) < 12
        # el mar de dentro de las zonas sale azul marino con luz de mediodía: al mismo tono, con su oleaje
        r, g, bl = b[..., 0], b[..., 1], b[..., 2]
        mar = ~m & (r < 45) & (g >= 45) & (g < 100) & (bl > g + 25) & (bl < 150)
        if m.any() or mar.any():
            a[m] = agua
            a[mar] = np.clip(agua + (b[mar] - [24, 72, 127]) * 0.8, 0, 255)
            Image.fromarray(a).save(p, "WEBP", quality=88)


if __name__ == "__main__":
    main()
    if "--mar" in sys.argv:
        recolorear_mar()
