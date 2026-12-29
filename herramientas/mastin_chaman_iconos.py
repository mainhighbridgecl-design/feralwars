"""Los dibujos de los botones del Chamán del Mastín tibetano: arte/hud/habilidad_ch_*.png (redondos, 144×150), pasiva_ch_*.png (hexágonos, 112×118) y las tres caras del contador
(cara_oso, cara_lechuza y cara_yak, 72×72). El marco es el de los íconos de siempre; adentro van los animales y el tótem de verdad, fotografiados.

    python3 herramientas/mastin_tibetano_pelicula/iconos_previa.py      las fotos, en /tmp/peli/ico
    python3 herramientas/mastin_chaman_iconos.py [lámina.jpg]           los íconos
El nombre de cada uno es el «dibujo» de su habilidad (mastin_chaman_datos.py)."""
import math, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUD = f'{RAIZ}/arte/hud'; ICO = '/tmp/peli/ico'
S = 4; ORO = (232, 180, 74); ORO2 = (255, 226, 140); TINTA = (24, 14, 30)
FONDO = dict(agua=((70, 150, 240), (22, 62, 150)), fuego=((236, 96, 44), (104, 16, 22)), tierra=((186, 134, 74), (86, 52, 26)), rayo=((160, 122, 236), (62, 34, 122)), alma=((86, 226, 176), (14, 82, 92)),
             mal=((190, 82, 214), (62, 14, 92)), sombra=((255, 200, 255), (176, 84, 206)), luz=((150, 236, 255), (30, 104, 158)), madera=((132, 186, 92), (40, 86, 40)), monte=((150, 206, 246), (48, 92, 158)))


def lienzo(w, h): im = Image.new('RGBA', (w*S, h*S)); return im, ImageDraw.Draw(im)
def radial(w, h, a, b, cx=.42, cy=.34):
    y, x = np.mgrid[0:h, 0:w]; t = np.clip(np.hypot((x/w - cx), (y/h - cy))/.78, 0, 1)[..., None]; c = np.array(a)*(1 - t) + np.array(b)*t
    return Image.fromarray(np.dstack([c, np.full((h, w), 255)]).astype(np.uint8), 'RGBA')
def foto(n, caja=None):
    im = Image.open(f'{ICO}/{n}.png').convert('RGBA'); im = im.crop(caja) if caja else im; return im.crop(im.getbbox())
def pon(im, q, cx, cy, alto=None, ancho=None, giro=0, espejo=False, canto=2.6, sombra=True, color=None):
    """Pega la foto con un canto oscuro alrededor: así se lee aunque el botón esté chico. Todo en medidas del ícono terminado."""
    k = (alto*S/q.height) if alto else ancho*S/q.width; q = q.resize((max(1, int(q.width*k)), max(1, int(q.height*k))), Image.LANCZOS)
    if espejo: q = q.transpose(Image.FLIP_LEFT_RIGHT)
    m = int((canto + 3)*S); g = Image.new('RGBA', (q.width + 2*m, q.height + 2*m)); g.paste(q, (m, m)); g = g.rotate(giro, Image.BICUBIC, expand=True) if giro else g
    if color: a = np.array(g); a[..., :3] = np.clip(a[..., :3]*np.array(color), 0, 255); g = Image.fromarray(a)
    a = g.getchannel('A'); r = int(canto*S)
    borde = Image.fromarray((np.asarray(a.filter(ImageFilter.GaussianBlur(r*.55))) > 26).astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(S*.35))
    x, y = int(cx*S - g.width/2), int(cy*S - g.height/2)
    if sombra: o = Image.new('RGBA', g.size, (0, 0, 0, 0)); o.putalpha(borde.point(lambda v: int(v*.35))); im.alpha_composite(o, (max(0, x), max(0, y + 3*S)), (max(0, -x), max(0, -y - 3*S)))
    o = Image.new('RGBA', g.size, (*TINTA, 0)); o.putalpha(borde); o.alpha_composite(g); im.alpha_composite(o, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def forma(w, h, f, canto=2.6, col=TINTA):
    """Un dibujo a mano con el mismo canto."""
    im, d = lienzo(w, h); f(d, lambda *P: [(x*S, y*S) for x, y in P]); a = im.getchannel('A').filter(ImageFilter.GaussianBlur(canto*S*.55)).point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.GaussianBlur(S*.35))
    o = Image.new('RGBA', im.size, (*col, 0)); o.putalpha(a); o.alpha_composite(im); return o


# ------------------------------------------------------------------ lo que va detrás, según el elemento
def ambiente(im, el, w, h):
    d = ImageDraw.Draw(im); c = Image.new('RGBA', im.size); q = ImageDraw.Draw(c)
    if el == 'agua':
        for i, (y, a) in enumerate(((h*.70, 60), (h*.80, 95), (h*.90, 135))):
            P = [(x*S, (y + 3.2*math.sin(x*.16 + i*2.0))*S) for x in range(0, w + 1, 2)]; q.polygon(P + [(w*S, h*S), (0, h*S)], fill=(190, 236, 255, a))
    if el == 'fuego':
        for x, al, an in ((.12, .46, .20), (.30, .30, .16), (.50, .22, .20), (.70, .34, .17), (.88, .48, .20)):
            for k, col in ((1.0, (255, 176, 52, 150)), (.62, (255, 236, 130, 170))):
                x0, y0, H_ = x*w, h*.98, al*h*k; q.polygon([(t[0]*S, t[1]*S) for t in ((x0 - an*w*.5*k, y0), (x0 - an*w*.42*k, y0 - H_*.45), (x0 - an*w*.06, y0 - H_), (x0 + an*w*.10, y0 - H_*.62), (x0 + an*w*.36*k, y0 - H_*.74), (x0 + an*w*.5*k, y0))], fill=col)
    if el == 'tierra':
        for P, col in ((((0, .78), (.22, .52), (.44, .80)), (112, 74, 42, 210)), (((.52, .82), (.78, .46), (1.02, .80)), (124, 84, 48, 210)), (((-.02, .78), (1.02, .74), (1.02, 1.02), (-.02, 1.02)), (92, 58, 30, 235))): q.polygon([(x*w*S, y*h*S) for x, y in P], fill=col)
    if el == 'rayo':
        for P in (((.17, .10), (.07, .36), (.19, .36), (.06, .72)), ((.88, .06), (.77, .30), (.92, .32), (.80, .66))): q.line([(x*w*S, y*h*S) for x, y in P], fill=(255, 236, 120, 210), width=int(3.2*S), joint='curve')
    if el in ('alma', 'luz', 'monte'):
        for k in range(12):
            g = math.tau*k/12 + .13; q.polygon([(w*S/2, h*S/2)] + [((w/2 + w*math.cos(g + s_)) *S, (h/2 + w*math.sin(g + s_))*S) for s_ in (-.10, .10)], fill=(255, 255, 255, 38))
    if el == 'monte': q.polygon([(x*w*S, y*h*S) for x, y in ((-.05, 1.0), (.26, .50), (.42, .70), (.66, .36), (1.05, 1.0))], fill=(236, 246, 255, 235)); q.polygon([(x*w*S, y*h*S) for x, y in ((.66, .36), (1.05, 1.0), (.70, 1.0), (.74, .66))], fill=(176, 206, 236, 235))
    if el == 'mal':
        for k in range(3):
            P = []
            for t in range(46): r = (6 + t*1.12); g = t*.145 + k*math.tau/3; P.append(((w*.5 + r*math.cos(g))*S, (h*.5 + r*math.sin(g))*S))
            q.line(P, fill=(255, 150, 250, 60), width=int(4.6*S), joint='curve')
    im.alpha_composite(c.filter(ImageFilter.GaussianBlur(S*.30)))


def redondo(el, pinta, definitiva=False):
    W, H, R, cx, cy = 144, 150, 64, 72, 70; im, d = lienzo(W, H)
    d.ellipse(((cx - R)*S, (cy - R + 8)*S, (cx + R)*S, (cy + R + 8)*S), fill=(30, 32, 44, 255)); r = R - 6
    ad = radial(W*S, H*S, *FONDO[el]); ambiente(ad, el, W, H); pinta(ad)
    br, b = lienzo(W, H); b.ellipse(((cx - 53)*S, (cy - 52)*S, (cx - 3)*S, (cy - 18)*S), fill=(255, 255, 255, 46)); ad.alpha_composite(br.filter(ImageFilter.GaussianBlur(S*.4)))
    k = Image.new('L', im.size); ImageDraw.Draw(k).ellipse(((cx - r)*S, (cy - r)*S, (cx + r)*S, (cy + r)*S), fill=255)
    d.ellipse(((cx - R)*S, (cy - R)*S, (cx + R)*S, (cy + R)*S), fill=(*ORO, 255)); im.paste(ad, (0, 0), k)
    d.ellipse(((cx - r)*S, (cy - r)*S, (cx + r)*S, (cy + r)*S), outline=(*TINTA, 150), width=int(1.6*S))
    if definitiva:                                                 # las tres caras que pide, encendidas sobre el marco
        for g in (-122, -90, -58):
            x, y = cx + (R - 3)*math.cos(math.radians(g)), cy + (R - 3)*math.sin(math.radians(g))
            for q, col in ((8.6, TINTA), (6.6, ORO2), (3.6, (255, 255, 236))): d.ellipse(((x - q)*S, (y - q)*S, (x + q)*S, (y + q)*S), fill=(*col, 255))
    return im.resize((W, H), Image.LANCZOS)
def hexagono(el, pinta):
    W, H, R, cx, cy = 112, 118, 48, 56, 56; im, d = lienzo(W, H); hx = lambda r, dy=0: [((cx + r*math.cos(math.radians(60*i - 90)))*S, (cy + dy + r*math.sin(math.radians(60*i - 90)))*S) for i in range(6)]
    d.polygon(hx(R, 7), fill=(30, 32, 44, 255)); d.polygon(hx(R), fill=(*ORO, 255)); ad = radial(W*S, H*S, *FONDO[el]); ambiente(ad, el, W, H); pinta(ad)
    k = Image.new('L', im.size); ImageDraw.Draw(k).polygon(hx(R - 7), fill=255); im.paste(ad, (0, 0), k); return im.resize((W, H), Image.LANCZOS)


# ------------------------------------------------------------------ cada uno
def signo(el, w=52, h=52):
    """El elemento, chico, para el rincón del tótem."""
    def gota(d, k): d.polygon(k((26, 5), (39, 27), (13, 27)), fill=(120, 214, 255, 255)); d.ellipse((*k((11, 17))[0], *k((41, 47))[0]), fill=(120, 214, 255, 255)); d.ellipse((*k((17, 28))[0], *k((25, 38))[0]), fill=(236, 252, 255, 255))
    def llama(d, k): d.polygon(k((26, 3), (35, 16), (40, 12), (43, 30), (38, 44), (26, 48), (14, 44), (9, 30), (15, 18), (20, 22)), fill=(255, 128, 32, 255)); d.polygon(k((26, 20), (34, 32), (31, 44), (21, 44), (18, 33)), fill=(255, 232, 112, 255))
    def roca(d, k): d.polygon(k((3, 46), (12, 24), (27, 4), (40, 20), (49, 46)), fill=(214, 206, 190, 255)); d.polygon(k((27, 4), (40, 20), (49, 46), (29, 46)), fill=(150, 138, 124, 255)); d.polygon(k((19, 15), (27, 4), (35, 14), (30, 20), (26, 15), (22, 21)), fill=(255, 255, 255, 255))
    def rayo(d, k): d.polygon(k((31, 2), (10, 29), (24, 29), (18, 50), (43, 21), (28, 21), (36, 2)), fill=(255, 232, 84, 255)); d.polygon(k((31, 2), (20, 17), (28, 21), (36, 2)), fill=(255, 250, 190, 255))
    return forma(w, h, dict(agua=gota, fuego=llama, tierra=roca, rayo=rayo)[el], 2.4)
def totem(el):
    q = foto('totem_entero', (296, 160, 604, 640))
    def f(im): pon(im, q, 66, 78, alto=128); im.alpha_composite(signo(el), (int(80*S), int(72*S)))
    return f
def solo(n, cx, cy, caja=None, **k):
    return lambda im: pon(im, foto(n, caja), cx, cy, **k)
def estampida(im):
    pon(im, foto('aguila'), 74, 38, ancho=92); pon(im, foto('ballena'), 106, 74, ancho=72, espejo=True); pon(im, foto('zorro'), 40, 94, ancho=70); pon(im, foto('yak'), 82, 95, ancho=74)
def oso(im): pon(im, foto('totem_entero', (393, 490, 507, 604)), 72, 72, alto=92)
def tronco(im):                                                      # un tronco cortado con sus anillos y un brote
    def f(d, k):
        d.rounded_rectangle((*k((30, 58))[0], *k((114, 112))[0]), 16*S, fill=(128, 78, 40, 255))
        for i, (r, c) in enumerate(((42, (206, 152, 92)), (32, (176, 120, 66)), (24, (214, 164, 104)), (15, (176, 120, 66)), (7, (222, 176, 118)))): d.ellipse(((72 - r)*S, (62 - r*.62)*S, (72 + r)*S, (62 + r*.62)*S), fill=(*c, 255))
    im.alpha_composite(forma(144, 150, f)); im.alpha_composite(forma(144, 150, lambda d, k: (d.line(k((78, 52), (84, 30)), fill=(92, 140, 54, 255), width=int(5*S)), d.ellipse((*k((84, 12))[0], *k((112, 32))[0]), fill=(140, 220, 90, 255)), d.ellipse((*k((58, 18))[0], *k((86, 36))[0]), fill=(116, 196, 74, 255)))))
def huella(c, brasa):
    def f(im):
        def g(d, k):
            d.ellipse((*k((46, 66))[0], *k((98, 112))[0]), fill=(*c, 255))
            for x, y in ((40, 56), (59, 40), (85, 40), (104, 56)): d.ellipse(((x - 11)*S, (y - 14)*S, (x + 11)*S, (y + 14)*S), fill=(*c, 255))
        im.alpha_composite(forma(144, 150, g))
        def h(d, k):
            d.ellipse((*k((56, 78))[0], *k((88, 108))[0]), fill=(*brasa, 255))
            for x, y in ((40, 58), (59, 42), (85, 42), (104, 58)): d.ellipse(((x - 5.5)*S, (y - 7)*S, (x + 5.5)*S, (y + 8)*S), fill=(*brasa, 255))
        q, d = lienzo(144, 150); h(d, lambda *P: [(x*S, y*S) for x, y in P]); im.alpha_composite(q)
    return f
def aliento(im):                                                     # el viento de la montaña
    def g(d, k):
        for y, x0, x1, r in ((50, 26, 92, 12), (72, 18, 106, 14), (94, 34, 84, 10)):
            d.line(k((x0, y), (x1, y)), fill=(255, 255, 255, 255), width=int(8*S)); d.arc(((x1 - r)*S, (y - 2*r + .2)*S, (x1 + r)*S, (y + 4)*S), -170, 95, fill=(255, 255, 255, 255), width=int(8*S)); d.ellipse(((x0 - 4)*S, (y - 4)*S, (x0 + 4)*S, (y + 4)*S), fill=(255, 255, 255, 255))
    im.alpha_composite(forma(144, 150, g, col=(28, 60, 110)))
def voz(im):                                                         # lo que dice en voz baja: una burbuja con tres puntos, cada vez más chicos
    def g(d, k):
        d.rounded_rectangle((24*S, 34*S, 120*S, 92*S), 26*S, fill=(252, 226, 255, 255)); d.polygon(k((40, 84), (66, 88), (34, 114)), fill=(252, 226, 255, 255))
    im.alpha_composite(forma(144, 150, g)); d = ImageDraw.Draw(im)
    for x, r, c in ((48, 9.5, (120, 20, 130)), (75, 7.2, (158, 44, 166)), (98, 5.0, (196, 88, 200))): d.ellipse(((x - r)*S, (63 - r)*S, (x + r)*S, (63 + r)*S), fill=(*c, 255))
def vuelve(im):
    def g(d, k):
        c = (255, 92, 116, 255); d.ellipse((*k((22, 32))[0], *k((58, 68))[0]), fill=c); d.ellipse((*k((54, 32))[0], *k((90, 68))[0]), fill=c); d.polygon(k((25, 58), (87, 58), (56, 94)), fill=c)
    im.alpha_composite(forma(112, 118, g)); im.alpha_composite(forma(112, 118, lambda d, k: d.polygon(k((56, 16), (76, 42), (64, 42), (64, 72), (48, 72), (48, 42), (36, 42)), fill=(255, 255, 255, 255)), 2.2))
def paso(im):
    def g(d, k):
        d.ellipse((*k((46, 56))[0], *k((86, 90))[0]), fill=(236, 254, 255, 255))
        for x, y in ((44, 46), (58, 33), (77, 34), (90, 48)): d.ellipse(((x - 8)*S, (y - 10.5)*S, (x + 8)*S, (y + 10.5)*S), fill=(236, 254, 255, 255))
        for y, x0 in ((56, 16), (69, 22), (82, 18)): d.line(k((x0, y), (40, y)), fill=(180, 244, 255, 255), width=int(5*S))
    im.alpha_composite(forma(112, 118, g, col=(10, 64, 110)))
def calaveras(im):
    for x, y, r in ((28, 68, 11.5), (50, 60, 15), (78, 50, 19.5)):
        def g(d, k):
            d.ellipse(((x - r)*S, (y - r)*S, (x + r)*S, (y + r*.8)*S), fill=(255, 206, 252, 255)); d.rounded_rectangle(((x - r*.55)*S, (y + r*.35)*S, (x + r*.55)*S, (y + r*1.18)*S), r*.22*S, fill=(255, 206, 252, 255))
        im.alpha_composite(forma(112, 118, g, 2.2)); d = ImageDraw.Draw(im)
        for sg in (1, -1): d.ellipse(((x + sg*r*.42 - r*.27)*S, (y - r*.40)*S, (x + sg*r*.42 + r*.27)*S, (y + r*.20)*S), fill=(72, 8, 78, 255))
        for i in (-1, 0, 1): d.line(((x + i*r*.24)*S, (y + r*.80)*S, (x + i*r*.24)*S, (y + r*1.12)*S), fill=(72, 8, 78, 255), width=int(1.4*S))
def hilo(im):                                                        # tres bichos de trapo cosidos con el mismo hilo
    P = [(36, 58), (74, 40), (108, 62), (90, 102), (48, 100)]
    im.alpha_composite(forma(144, 150, lambda d, k: d.line(k(*P, P[0]), fill=(255, 120, 240, 255), width=int(5.5*S), joint='curve')))
    for x, y in P:
        im.alpha_composite(forma(144, 150, lambda d, k: d.ellipse(((x - 13)*S, (y - 13)*S, (x + 13)*S, (y + 13)*S), fill=(255, 232, 252, 255)))); d = ImageDraw.Draw(im)
        for sg in (-1, 1): d.line((((x + sg*5) - 2.4)*S, (y - 4.4)*S, ((x + sg*5) + 2.4)*S, (y + .6)*S), fill=(96, 12, 100, 255), width=int(2.2*S)); d.line((((x + sg*5) + 2.4)*S, (y - 4.4)*S, ((x + sg*5) - 2.4)*S, (y + .6)*S), fill=(96, 12, 100, 255), width=int(2.2*S))
        d.arc(((x - 5)*S, (y + 2)*S, (x + 5)*S, (y + 10)*S), 200, 340, fill=(96, 12, 100, 255), width=int(2*S))
def gran(im): pon(im, foto('gran'), 72, 76, alto=128, canto=.1, sombra=False, color=(.95, 1.0, 1.12))


def caras():
    """Las tres caras talladas del tótem, para el contador. Van claras: el juego las apaga."""
    M, C, O, B = (196, 128, 70), (232, 182, 120), (30, 18, 26), (255, 250, 236)
    def oso_(d, k):
        for x in (18, 54): d.ellipse(((x - 9)*S, 8*S, (x + 9)*S, 26*S), fill=(*M, 255)); d.ellipse(((x - 4.5)*S, 12.5*S, (x + 4.5)*S, 21.5*S), fill=(*C, 255))
        d.rounded_rectangle((12*S, 14*S, 60*S, 62*S), 13*S, fill=(*M, 255)); d.rounded_rectangle((23*S, 38*S, 49*S, 58*S), 8*S, fill=(*C, 255)); d.ellipse((30*S, 38*S, 42*S, 47*S), fill=(*O, 255))
        for x in (24, 48): d.arc(((x - 6)*S, 24*S, (x + 6)*S, 34*S), 10, 170, fill=(*O, 255), width=int(3*S))
    def lec(d, k):
        d.polygon(k((12, 6), (27, 16), (13, 28)), fill=(*M, 255)); d.polygon(k((60, 6), (45, 16), (59, 28)), fill=(*M, 255)); d.rounded_rectangle((11*S, 13*S, 61*S, 62*S), 14*S, fill=(*M, 255))
        for x in (25, 47): d.ellipse(((x - 11.5)*S, 20*S, (x + 11.5)*S, 43*S), fill=(*B, 255)); d.ellipse(((x - 5.5)*S, 26*S, (x + 5.5)*S, 37*S), fill=(*O, 255)); d.ellipse(((x - 3.5)*S, 27.5*S, (x)*S, 31*S), fill=(*B, 255))
        d.polygon(k((36, 36), (42, 44), (36, 53), (30, 44)), fill=(255, 176, 40, 255))
    def yak(d, k):
        d.line(k((16, 27), (6, 22), (5, 10), (11, 4)), fill=(*B, 255), width=int(6*S), joint='curve'); d.line(k((56, 27), (66, 22), (67, 10), (61, 4)), fill=(*B, 255), width=int(6*S), joint='curve')
        d.rounded_rectangle((14*S, 16*S, 58*S, 62*S), 12*S, fill=(*M, 255)); d.rounded_rectangle((21*S, 42*S, 51*S, 62*S), 8*S, fill=(*C, 255)); d.polygon(k((18, 16), (54, 16), (48, 27), (42, 22), (36, 30), (30, 22), (24, 27)), fill=(120, 70, 34, 255))
        for x in (29, 43): d.ellipse(((x - 2.6)*S, 49*S, (x + 2.6)*S, 55*S), fill=(*O, 255))
        for x in (25, 47): d.ellipse(((x - 4.2)*S, 30*S, (x + 4.2)*S, 39*S), fill=(*O, 255)); d.ellipse(((x - 2.6)*S, 31*S, (x)*S, 34*S), fill=(*B, 255))
    for n, f in (('oso', oso_), ('lechuza', lec), ('yak', yak)): forma(72, 72, f, 2.4).resize((72, 72), Image.LANCZOS).save(f'{HUD}/cara_{n}.png', optimize=True)


R = dict(ch_totem_agua=('agua', totem('agua')), ch_cara_oso=('agua', oso), ch_totem_fuego=('fuego', totem('fuego')), ch_totem_tierra=('tierra', totem('tierra')), ch_madera=('madera', tronco), ch_totem_tormenta=('rayo', totem('rayo')),
         ch_gran_espiritu=('alma', gran, True), ch_zorro=('fuego', solo('zorro', 78, 74, ancho=150)), ch_huella=('fuego', huella((74, 26, 16), (255, 176, 60))), ch_yak=('tierra', solo('yak', 74, 76, ancho=124)), ch_ballena=('agua', solo('ballena', 76, 66, ancho=132, giro=-14)),
         ch_aliento=('monte', aliento), ch_aguila=('rayo', solo('aguila', 72, 68, ancho=132)), ch_estampida=('alma', estampida, True), ch_cuervo=('mal', solo('cuervo', 76, 74, alto=104, color=(1.22, 1.16, 1.30))),
         ch_pico=('mal', solo('cuervo', 84, 78, (0, 40, 150, 170), alto=108, color=(1.22, 1.16, 1.30))), ch_raton=('mal', solo('raton', 72, 78, alto=106)), ch_sombra=('sombra', solo('sombra', 70, 74, alto=112)), ch_voz=('mal', voz), ch_hilo=('mal', hilo),
         ch_lechuza=('mal', solo('lechuza', 72, 82, alto=128), True))
P = dict(ch_vuelta=('luz', vuelve), ch_paso=('luz', paso), ch_mas=('mal', calaveras))
if __name__ == '__main__':
    for n, v in R.items(): redondo(*v).save(f'{HUD}/habilidad_{n}.png', optimize=True)
    for n, v in P.items(): hexagono(*v).save(f'{HUD}/pasiva_{n}.png', optimize=True)
    caras(); print(len(R), 'redondos,', len(P), 'hexágonos y 3 caras en', HUD)
    if len(sys.argv) > 1:
        im = Image.new('RGBA', (8*156, 4*160 + 100), (52, 62, 84, 255)); L = [f'habilidad_{n}' for n in R] + [f'pasiva_{n}' for n in P] + ['cara_oso', 'cara_lechuza', 'cara_yak', 'habilidad_agua', 'habilidad_maldicion']
        for i, n in enumerate(L): q = Image.open(f'{HUD}/{n}.png').convert('RGBA'); im.alpha_composite(q, ((i % 8)*156 + 6, (i//8)*160 + 6))
        for i, n in enumerate(L[:21]): q = Image.open(f'{HUD}/{n}.png').convert('RGBA').resize((52, 54), Image.LANCZOS); im.alpha_composite(q, (i*58 + 8, 4*160 + 20))      # como se ven en un teléfono
        im.convert('RGB').save(sys.argv[1], quality=93)
