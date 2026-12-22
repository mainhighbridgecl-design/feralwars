"""Busca en un .glb las piezas que Godot 4.7 dibujaría torcidas.

Godot 4.7.2 aplica mal la escala en las piezas que animan posición, giro y escala a la vez (animation_mixer.cpp:
Basis(giro).scaled(escala), o sea en los ejes del padre; en la 4.8 ya es scaled_local, en los ejes de la pieza). Con escala
pareja no cambia nada, pero lo que está estirado y girado (rayos, haces, estelas) sale torcido. Los huesos de largo fijo no
tienen problema: al importar, Godot borra la pista de escala que no cambia.

Se arregla con dos piezas: una lleva posición y dirección y su hija, con la malla, el largo (ver arana_trueno.separar).

Uso: python3 herramientas/revisar_torcidas.py <modelo.glb> [...]
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl


def matrices(q):
    x, y, z, w = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def revisar(ruta, minimo=.02):
    """[(metros que se corre, pieza, acción, segundo, escala)] de las piezas con malla que cambian más de 'minimo'."""
    g, datos = dl.cargar(ruta)
    peor = {}
    fija = {}                                                  # piezas cuya escala no cambia nunca: Godot borra esa pista
    for an in g["animations"]:
        for c in an["channels"]:
            if c["target"]["path"] == "scale":
                fija.setdefault(c["target"]["node"], []).append(datos[an["samplers"][c["sampler"]]["output"]])
    fija = {k for k, v in fija.items() if np.ptp(np.concatenate(v), 0).max() < 1e-5}
    for an in g["animations"]:
        pistas = {(c["target"]["node"], c["target"]["path"]): an["samplers"][c["sampler"]] for c in an["channels"]}
        for i, n in enumerate(g["nodes"]):
            if "mesh" not in n or i in fija or not all((i, p) in pistas for p in ("translation", "rotation", "scale")):
                continue
            tr, R = (datos[pistas[i, "rotation"][k]].astype(float) for k in ("input", "output"))
            ts, S = (datos[pistas[i, "scale"][k]].astype(float) for k in ("input", "output"))
            t = (tr if len(tr) < len(ts) else ts)[:, 0]
            M = matrices(R[np.clip(np.searchsorted(tr[:, 0], t - 1e-4), 0, len(R) - 1)])
            s = S[np.clip(np.searchsorted(ts[:, 0], t - 1e-4), 0, len(S) - 1)]
            lados = np.abs(np.concatenate([datos[p["attributes"]["POSITION"]] for p in g["meshes"][n["mesh"]]["primitives"]])).max(0)
            d = np.linalg.norm((M * s[:, None, :] - s[:, :, None] * M) * lados, axis=(1, 2))
            k = int(d.argmax())
            if d[k] > max(minimo, peor.get(n["name"], (0,))[0]):
                peor[n["name"]] = (float(d[k]), n["name"], an["name"], float(t[k]), s[k].round(2).tolist())
    return sorted(peor.values(), reverse=True)


if __name__ == "__main__":
    for ruta in sys.argv[1:]:
        r = revisar(ruta)
        print("%-44s %s" % (os.path.basename(ruta), "bien" if not r else "%d piezas torcidas en Godot 4.7:" % len(r)))
        for d, nm, an, t, s in r[:8]:
            print("      %-14s se corre %.2f m en %s, segundo %.2f, escala %s" % (nm, d, an, t, s))
