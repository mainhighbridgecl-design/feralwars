"""Íconos de las cartas de monstruo: arte/iconos/<id de la carta>.png (128 x 128, fondo transparente).

Una carta de pie con el retrato del monstruo (servidor/web/img/monstruos/<monstruo>.webp, de
herramientas/monstruos_web.gd), marco del color de su rango (normal / minijefe / jefe) y un sello arriba.
Uso: python3 herramientas/iconos_cartas.py
"""
import json
import os
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "arte", "iconos")
RETRATOS = os.path.join(RAIZ, "servidor", "web", "img", "monstruos")
COLOR_RANGO = {"normal": (196, 170, 120), "minijefe": (164, 92, 255), "jefe": (255, 176, 46)}
G = 4                       # se dibuja a 4x y se achica: bordes suaves


def carta(retrato, rango, jefe):
    t = 128 * G
    im = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 18 * G, 4 * G, 110 * G, 124 * G
    col = COLOR_RANGO.get(rango, COLOR_RANGO["normal"])
    sombra = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((x0 + 3 * G, y0 + 4 * G, x1 + 3 * G, y1 + 3 * G), 12 * G, fill=(0, 0, 0, 120))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(3 * G)))
    d.rounded_rectangle((x0, y0, x1, y1), 12 * G, fill=(236, 220, 186, 255), outline=(70, 48, 30, 255), width=3 * G)
    d.rounded_rectangle((x0 + 7 * G, y0 + 7 * G, x1 - 7 * G, y1 - 24 * G), 7 * G, fill=(44, 34, 52, 255), outline=col, width=3 * G)
    # luz detrás del retrato
    luz = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    ImageDraw.Draw(luz).ellipse((x0 + 14 * G, y0 + 18 * G, x1 - 14 * G, y1 - 36 * G), fill=col + (150,))
    luz = luz.filter(ImageFilter.GaussianBlur(9 * G))
    mascara = Image.new("L", (t, t), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((x0 + 10 * G, y0 + 10 * G, x1 - 10 * G, y1 - 27 * G), 5 * G, fill=255)
    luz.putalpha(Image.composite(luz.getchannel("A"), Image.new("L", (t, t), 0), mascara))
    im.alpha_composite(luz)
    if retrato is not None:
        r = retrato.copy()
        ancho, alto = (x1 - x0) - 22 * G, (y1 - y0) - 40 * G
        r.thumbnail((ancho, alto), Image.LANCZOS)
        capa = Image.new("RGBA", (t, t), (0, 0, 0, 0))
        capa.alpha_composite(r, ((x0 + x1 - r.width) // 2, y1 - 27 * G - r.height))
        capa.putalpha(Image.composite(capa.getchannel("A"), Image.new("L", (t, t), 0), mascara))
        im.alpha_composite(capa)
    # franja de abajo con gemas (1 normal, 2 minijefe, 3 jefe)
    n = 3 if jefe or rango == "jefe" else (2 if rango == "minijefe" else 1)
    cx, cy = (x0 + x1) // 2, y1 - 12 * G
    for i in range(n):
        gx = cx + (i - (n - 1) / 2) * 16 * G
        d.regular_polygon((gx, cy, 6 * G), 4, rotation=45, fill=col, outline=(70, 48, 30, 255))
    return im.resize((128, 128), Image.LANCZOS)


def main():
    forja = json.load(open(os.path.join(RAIZ, "juego", "datos", "forja.json"), encoding="utf-8"))
    os.makedirs(SALIDA, exist_ok=True)
    for c in forja["cartas"]:
        ruta = os.path.join(RETRATOS, c["monstruo"] + ".webp")
        retrato = Image.open(ruta).convert("RGBA") if os.path.exists(ruta) else None
        if retrato is None:
            print("sin retrato:", c["monstruo"])
        carta(retrato, c.get("rango", "normal"), c.get("jefe", False)).save(os.path.join(SALIDA, c["id"] + ".png"))
    print(len(forja["cartas"]), "cartas")


if __name__ == "__main__":
    main()
