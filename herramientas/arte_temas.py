"""Genera el arte de los dos temas del menú del personaje (arte/hud/tema/).

Pergamino (predeterminado): marco de madera, hoja de pergamino, tarjetas claras, cinta roja.
Oscuro: cinta cian, casillas de cristal con barra de rareza, íconos de pestaña.
Se dibuja con HTML/CSS en Chrome (playwright) y se guarda con fondo transparente.

    python3 herramientas/arte_temas.py
"""
import os
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "arte", "hud", "tema")

ICONOS = {
    "stats": '<circle cx="6" cy="9" r="2.4"/><circle cx="10" cy="5" r="2.4"/><circle cx="14" cy="5" r="2.4"/><circle cx="18" cy="9" r="2.4"/><path d="M12 10c-4 0-6 5-6 7 0 3 3 3 6 2 3 1 6 1 6-2 0-2-2-7-6-7z"/>',
    "habilidades": '<path d="M12 2l3 7 7 .6-5.3 4.6L18.4 22 12 18l-6.4 4 1.7-7.8L2 9.6 9 9z"/>',
    "equipo": '<path d="M6 3l3 2h6l3-2 4 4-3 3v11H5V10L2 7zm6 4l-2 3v8h4v-8z"/>',
    "forja": '<path d="M2 6h14c0 3 3 4 6 4v2c-3 0-5 1-6 3v2h3v3H5v-3h3v-2C6 13 4 10 2 9z"/>',
    "monturas": '<path d="M3 14c2-6 7-8 12-8l3-3 2 1-1 3c2 1 3 3 3 5h-3l-2 2v6h-2v-5H9v5H7v-5l-2 1z"/>',
    "mascotas": '<path fill-rule="evenodd" d="M3.800 3.700C5.900 2.500 8.200 4.200 9.300 6.300c1.800-.5 3.600-.5 5.400 0 1.100-2.100 3.400-3.800 5.500-2.600 1.700 2 1.200 5.300-.3 7.500.6 5.700-3.100 9.800-7.900 9.800s-8.500-4.100-7.900-9.800C2.600 9 2.100 5.700 3.800 3.700zM8.500 11a1.700 1.700 0 100 3.400 1.700 1.700 0 000-3.400zm7 0a1.700 1.700 0 100 3.400 1.700 1.700 0 000-3.400zM12 15.300l-1.800 1.200L12 18.200l1.800-1.700z"/>',
    "mercado": '<path d="M9 2h6l-1 3c4 2 7 6 7 10 0 4-4 7-9 7s-9-3-9-7c0-4 3-8 7-10z"/>',
    "batalla": '<path d="M4 2v20h2v-8h12l-3-5 3-5H6V2z"/>',
    "opciones": '<path d="M10 2h4l1 3 3 1 3-1 2 3-2 3v2l2 3-2 3-3-1-3 1-1 3h-4l-1-3-3-1-3 1-2-3 2-3v-2L1 8l2-3 3 1 3-1zm2 6a4 4 0 100 8 4 4 0 000-8z"/>',
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:transparent}
.p{position:absolute;left:0;top:0}
"""

RAREZA_PERG = {"normal": "#8b8170", "superior": "#2f72b8", "epico": "#8a3fb8", "legendario": "#e0a020"}
RAREZA_OSC = {"normal": "#9aa6bd", "superior": "#4fb4ff", "epico": "#c77dff", "legendario": "#ffc94a"}


def piezas() -> dict:
    p = {}
    # --- madera (9-patch 320x320, margen 44): tablones con clavos en las esquinas
    clavos = "".join(
        f'<div style="position:absolute;{x};{y};width:22px;height:22px;border-radius:50%;'
        'background:radial-gradient(circle at 35% 30%,#efe8d6,#8b8170 50%,#3a3326);box-shadow:0 2px 3px #000"></div>'
        for x in ("left:12px", "right:12px") for y in ("top:12px", "bottom:12px"))
    p["madera"] = ((320, 320), f'''<div class="p" style="width:320px;height:320px;border-radius:14px;
        background:repeating-linear-gradient(90deg,#6b3f1d 0 3px,#7a4823 3px 11px,#5e3618 11px 13px,#734421 13px 26px);
        box-shadow:inset 0 0 0 5px #2b1608,inset 0 0 34px rgba(0,0,0,.7)">{clavos}</div>''')
    # --- pergamino (9-patch 400x400, margen 70)
    p["pergamino"] = ((400, 400), '''<div class="p" style="width:400px;height:400px;border-radius:8px;
        background:#ecd6a4;box-shadow:inset 0 0 0 2px rgba(122,72,35,.45),inset 0 0 0 10px transparent,
        inset 0 0 0 11px rgba(122,72,35,.28),inset 0 0 60px rgba(120,70,20,.6)"></div>''')
    # --- tarjeta clara (estilo de cajas y botones), normal y activa (9-patch 120x120, margen 22)
    for nombre, borde, extra in (("tarjeta", "#a07a48", ""), ("tarjeta_activa", "#7a1418", ",0 0 0 3px #e0a020 inset")):
        p[nombre] = ((120, 120), f'''<div class="p" style="left:4px;top:4px;width:112px;height:112px;border-radius:10px;
            background:linear-gradient(160deg,#fbf0d4,#ead2a0);
            box-shadow:inset 0 0 0 3px {borde}{extra},inset 0 0 14px rgba(120,70,20,.35)"></div>''')
    # --- pestaña de madera (normal) y de pergamino (activa) (9-patch 200x80, margen 24)
    p["pestana"] = ((200, 80), '''<div class="p" style="left:3px;top:3px;width:194px;height:74px;border-radius:8px;
        background:linear-gradient(180deg,#8a5a2e,#5c3717);box-shadow:inset 0 0 0 2px #2b1608,inset 0 3px 0 rgba(255,220,160,.25)"></div>''')
    p["pestana_activa"] = ((200, 80), '''<div class="p" style="left:3px;top:3px;width:194px;height:74px;border-radius:8px;
        background:radial-gradient(ellipse at 40% 30%,#f6e7c1,#d9bc80);box-shadow:inset 0 0 0 3px #7a4823,inset 0 0 0 5px #e0a020"></div>''')
    # --- cintas del título (9-patch horizontal 300x84, margen 50)
    for nombre, fondo in (("cinta_roja", "linear-gradient(180deg,#c32e34,#7a1418)"), ("cinta_cian", "linear-gradient(90deg,#00b4e6,#7dfcff 50%,#00b4e6)")):
        p[nombre] = ((300, 84), f'''<div class="p" style="width:300px;height:84px;background:{fondo};
            clip-path:polygon(0 0,100% 0,92% 50%,100% 100%,0 100%,8% 50%)"></div>''')
    # --- casillas de objeto por rareza
    for r, c in RAREZA_PERG.items():
        p["casilla_perg_" + r] = ((128, 128), f'''<div class="p" style="left:4px;top:4px;width:120px;height:120px;border-radius:10px;
            background:linear-gradient(160deg,#fbf0d4,#e2c894);box-shadow:inset 0 0 0 5px {c},inset 0 0 16px rgba(120,70,20,.35)"></div>''')
    for r, c in RAREZA_OSC.items():
        p["casilla_osc_" + r] = ((128, 128), f'''<div class="p" style="left:4px;top:4px;width:120px;height:120px;border-radius:20px;
            background:radial-gradient(circle at 50% 40%,rgba(255,255,255,.12),rgba(255,255,255,.03) 70%),#0d1430;
            box-shadow:inset 0 0 0 2px rgba(255,255,255,.14)">
            <div style="position:absolute;left:22px;right:22px;bottom:4px;height:5px;border-radius:4px;background:{c};box-shadow:0 0 12px {c}"></div>
            <div style="position:absolute;right:12px;top:12px;width:11px;height:11px;transform:rotate(45deg);background:{c};box-shadow:0 0 8px {c}"></div></div>''')
    # --- íconos blancos de las pestañas (se tiñen en el juego)
    for n, d in ICONOS.items():
        p["icono_" + n] = ((96, 96), f'<svg class="p" width="96" height="96" viewBox="0 0 24 24" fill="#fff">{d}</svg>')
    return p


def main() -> None:
    os.makedirs(SALIDA, exist_ok=True)
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pag = nav.new_page()
        for nombre, ((w, h), html) in piezas().items():
            pag.set_viewport_size({"width": w, "height": h})
            pag.set_content(f"<html><head><style>{CSS}</style></head><body>{html}</body></html>")
            pag.screenshot(path=os.path.join(SALIDA, nombre + ".png"), omit_background=True)
        nav.close()
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
