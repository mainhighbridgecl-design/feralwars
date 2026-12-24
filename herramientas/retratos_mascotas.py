"""La cara de cada mascota para su botón y su pantalla: arte/hud/mascotas/<id>.png (256 x 256, fondo transparente).
    python3 herramientas/retratos_mascotas.py [lamina.jpg]     lamina: todas sobre el fondo del botón, para mirarlas
La saca del modelo de verdad en Godot (pruebas/retratos_mascotas.tscn). De la mitad para abajo se recorta en redondo; arriba, las astas, el cuerno
y las branquias asoman un poco del círculo."""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); SALE = os.path.join(RAIZ, 'arte/hud/mascotas'); N = 256


def recorta(im):
    h = im.size[0]; y, x = np.mgrid[0:h, 0:h]; u, v = (x + .5)/h*2 - 1, (y + .5)/h*2 - 1; r = np.hypot(u, v)
    suave = lambda a: np.clip(a*h/6, 0, 1)
    abajo = suave(.985 - r); arriba = np.minimum(suave(1.0 - np.abs(u)), suave(1.0 - np.abs(v)))*suave(1.16 - r)
    m = np.where(v > -.05, abajo, np.maximum(abajo, arriba*np.clip((-v - .05)/.3, 0, 1)))
    a = np.array(im); a[..., 3] = (a[..., 3]*m).astype(np.uint8); a = a.astype(np.float32); a[..., :3] *= a[..., 3:]/255      # con el alfa ya aplicado, para que el borde no salga negro
    b = np.array([np.array(Image.fromarray(a[..., k], 'F').resize((N, N), Image.LANCZOS)) for k in range(4)]).transpose(1, 2, 0)
    b[..., :3] = np.where(b[..., 3:] > .5, b[..., :3]*255/np.maximum(b[..., 3:], .5), 0); return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    os.makedirs(SALE, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        print(subprocess.run([sys.executable, os.path.join(AQUI, 'graba_godot.py'), 'fotos', 'pruebas/retratos_mascotas.tscn', '320x180', 'SALIDA=' + t], capture_output=True, text=True).stdout[-400:])
        L = sorted(f for f in os.listdir(t) if f.endswith('.png'))
        for f in L: recorta(Image.open(os.path.join(t, f)).convert('RGBA')).save(os.path.join(SALE, f))
    if len(sys.argv) > 1:
        W = Image.new('RGB', (300*len(L), 420), (120, 110, 96)); d = ImageDraw.Draw(W)
        for i, f in enumerate(L):
            im = Image.open(os.path.join(SALE, f)); d.ellipse((300*i + 22, 22, 300*i + 278, 278), fill=(52, 47, 64)); W.paste(im, (300*i + 22, 22), im)
            ch = im.resize((70, 70), Image.LANCZOS); d.ellipse((300*i + 115, 320, 300*i + 185, 390), fill=(52, 47, 64)); W.paste(ch, (300*i + 115, 320), ch)
        W.save(sys.argv[1], quality=93)
