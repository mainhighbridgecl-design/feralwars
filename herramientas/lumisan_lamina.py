"""Junta las fotos de Lumisán en una lámina.
    python3 herramientas/graba_godot.py copia
    python3 herramientas/graba_godot.py fotos pruebas/lumisan.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta
    python3 herramientas/lumisan_lamina.py /carpeta referencias/monstruos/lumisan.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'; W, M, E = 2400, 48, 24; FONDO, ROSA, CLARO, GRIS = '#1d1730', '#ffb9cf', '#f6effa', '#c3b6d3'
def letra(n, t): return ImageFont.truetype(F % n, t)

class Lamina:
    def __init__(s, carpeta): s.d = carpeta; s.im = Image.new('RGB', (W, 9000), FONDO); s.g = ImageDraw.Draw(s.im); s.y = M
    def titulo(s, t, sub=None, tam=46): s.y += 26; s.g.text((M, s.y), t, font=letra('Bold', tam), fill=ROSA); s.y += int(tam*1.42); sub and s.g.text((M, s.y), sub, font=letra('Medium', 30), fill=GRIS); s.y += 54 if sub else 8
    def recorte(s, n, w, h, foco=(.5, .5), zoom=1.0):
        """Recorta w × h alrededor de foco (en partes de la foto)."""
        q = Image.open(os.path.join(s.d, n + '.png')).convert('RGB'); a, b = q.size; k = min(a/w, b/h)/zoom; cw, ch = w*k, h*k; x = max(min(foco[0]*a - cw/2, a - cw), 0.0); y = max(min(foco[1]*b - ch/2, b - ch), 0.0); s.marco = (x, y, k); return q.resize((w, h), Image.LANCZOS, box=(x, y, min(x + cw, a), min(y + ch, b)))
    def pega(s, q, x, y, r=18):
        m = Image.new('L', (q.width*2, q.height*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, q.width*2 - 1, q.height*2 - 1), r*2, fill=255); s.im.paste(q, (x, y), m.resize(q.size, Image.LANCZOS))
    def fila(s, fotos, h, anchos=None):
        """fotos: (archivo, letrero, foco, zoom)"""
        n = len(fotos); libre = W - 2*M - E*(n - 1); anchos = anchos or [1]*n; x = M
        for i, (f, t, foco, zoom) in enumerate(fotos):
            w = round(libre*anchos[i]/sum(anchos)) if i < n - 1 else W - M - x; s.pega(s.recorte(f, w, h, foco, zoom), x, s.y)
            if t: s.cartel(t, x + 16, s.y + h - 16, 30, abajo=True)
            x += w + E
        s.y += h + E
    def cartel(s, t, x, y, tam, abajo=False):
        f = letra('Medium', tam); b = s.g.textbbox((0, 0), t, font=f); w, h = b[2] + int(tam*1.0), int(tam*1.62); y = y - h if abajo else y; c = Image.new('RGBA', (w*2, h*2), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((0, 0, w*2 - 1, h*2 - 1), h, fill=(29, 23, 48, 214)); c = c.resize((w, h), Image.LANCZOS); s.im.paste(c, (x, y), c); s.g.text((x + tam*.5, y + h/2), t, font=f, fill=CLARO, anchor='lm')
    def numero(s, n, x, y): r = 27; s.g.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=FONDO); s.g.ellipse((x - r, y - r, x + r, y + r), fill=ROSA); s.g.text((x, y + 1), str(n), font=letra('Bold', 32), fill=FONDO, anchor='mm')

def main(d, sal):
    l = Lamina(d); l.g.text((M, l.y - 14), 'Lumisán', font=letra('Bold', 118), fill=CLARO); l.g.text((M + l.g.textlength('Lumisán', font=letra('Bold', 118)) + 30, l.y + 74), 'el ajolote cantor · versión 10', font=letra('Medium', 38), fill=GRIS); l.y += 158
    l.fila([('antes', 'Antes', (.50, .46), 1.18), ('ahora', 'Ahora', (.50, .44), 1.18)], 760, [.8, 1.2])
    l.fila([('cara', 'De frente', (.52, .52), 1.0), ('lado', 'De lado', (.52, .46), 1.12), ('atras', 'De atrás', (.50, .46), 1.22), ('escala', 'Junto a su dueño', (.52, .52), 1.0)], 400)
    l.titulo('Cada par de branquias sabe un canto', 'El par que canta se abre y se enciende, y con él la gota de la frente.')
    l.fila([('branquias_0', 'El de abajo: Vida', (.50, .46), 1.10), ('branquias_1', 'El del medio: Maná', (.50, .46), 1.10), ('branquias_2', 'El de arriba: Viento', (.50, .40), 1.02), ('cola', 'La melodía, en la cola', (.36, .55), 1.22)], 400)
    l.titulo('Los tres cantos', 'Mismo lugar, misma cámara y mismo alcance que antes.')
    l.fila([(f'antes_canto_{k}', 'Antes', (.50, .58), 1.0) for k in range(3)], 340)
    l.fila([('canto_0', 'Canto de Vida: cura', (.50, .56), 1.08), ('canto_1', 'Canto de Maná: devuelve maná', (.50, .56), 1.08), ('canto_2', 'Canto del Viento: corren 20 % más', (.50, .56), 1.08)], 590)
    l.titulo('El alcance se lee solo')
    w1 = 1330; h = 800; y = l.y; l.pega(l.recorte('borde', w1, h, (.44, .52), 1.0), M, y); mx, my, k = l.marco
    for n, (px, py) in enumerate(((955, 742), (1236, 420), (985, 508), (868, 330)), 1): l.numero(n, int(M + (px - mx)/k), int(y + (py - my)/k))
    x2 = M + w1 + E; l.pega(l.recorte('arriba', W - M - x2, 420, (.50, .50), 1.03), x2, y); l.cartel('Los tres, desde arriba', x2 + 16, y + 420 - 16, 30, abajo=True); ty = y + 446
    for n, (a, b) in enumerate((('La línea gruesa es el límite exacto', '4 bloques desde Lumisán, como antes.'), ('La aguja da una sola vuelta', 'Cuando la cierra, se acabó el canto (6 s).'), ('Una marca en los pies', 'La lleva quien lo está recibiendo.'), ('Un loto se abre con cada pulso', 'Son seis. En Vida, flores; en Viento, remolinos.')), 1):
        l.numero(n, x2 + 30, ty + 40); l.g.text((x2 + 76, ty + 4), a, font=letra('Medium', 32), fill=CLARO); l.g.text((x2 + 76, ty + 46), b, font=letra('Regular', 27), fill=GRIS); ty += 90
    l.y = y + h + M; l.im.crop((0, 0, W, l.y)).save(sal, quality=91); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:3])
