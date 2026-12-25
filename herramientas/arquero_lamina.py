"""Junta las fotos de los tres diseños del arquero en una lámina, para que se elija uno.
    python3 herramientas/arquero_lamina.py /carpeta referencias/monstruos/arquero_tres_disenos.jpg
En la carpeta: grupo.png (los tres con el gato) y a1 a2 b1 b2 c1 c2 (dos de cerca por cada uno)."""
import sys
from PIL import Image, ImageDraw
from lumisan_lamina import letra

W, M, G, FONDO, CLARO, GRIS, ORO = 2400, 48, 24, '#12201a', '#f6fff4', '#b4cdbd', '#ffcf5e'
TRES = (('a', 'Ciervo centauro', ('Galopa y dispara al mismo tiempo.', 'Lo sigue un picaflor.')), ('b', 'Gran ciervo y garza', ('El ciervo embiste con las astas y la garza', 'dispara desde el nido, con sus polluelos.')), ('c', 'Garza arquera', ('Dispara sus propias plumas. Su polluelo', 'viaja en el carcaj.')))


def numero(g, x, y, n, r=40): g.ellipse((x - r, y - r, x + r, y + r), fill=ORO, outline=FONDO, width=5); g.text((x, y), str(n), font=letra('Bold', int(r*1.25)), fill=FONDO, anchor='mm')
def lamina(d, sal, pies=((400, 985), (1165, 985), (1975, 985))):
    foto = lambda n, t: Image.open(f'{d}/{n}.png').convert('RGB').resize(t, Image.LANCZOS); gr = Image.open(f'{d}/grupo.png').convert('RGB'); hg = int(W*gr.height/gr.width); c = (W - 2*M - 2*G)//3; H = hg + 230 + 2*c + G + M; im = Image.new('RGB', (W, H), FONDO); im.paste(gr.resize((W, hg), Image.LANCZOS), (0, 0)); g = ImageDraw.Draw(im)
    for n, (x, y) in enumerate(pies): numero(g, x, y, n + 1)
    for i, (k, nom, txt) in enumerate(TRES):
        x, y = M + i*(c + G), hg + 34; numero(g, x + 38, y + 34, i + 1, 34); g.text((x + 92, y + 34), nom, font=letra('Bold', 50), fill=CLARO, anchor='lm')
        for j, t in enumerate(txt): g.text((x, y + 86 + 40*j), t, font=letra('Medium', 32), fill=GRIS)
        for j in (1, 2): im.paste(foto(f'{k}{j}', (c, c)), (x, hg + 210 + (j - 1)*(c + G)))
    im.save(sal, quality=91); return im.size


if __name__ == '__main__': print(lamina(*sys.argv[1:3]))
