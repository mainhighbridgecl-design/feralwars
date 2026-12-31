"""lamina.py carpeta: arma el póster y las tres láminas del boceto del Rottweiler con las fotos de tomas.py.

    HERR=... python3 tomas.py 1 56          (las fotos)
    python3 lamina.py /ruta/de/salida       (las láminas; «lamina.py ruta poster quien pelea tamano» hace solo algunas)

La letra es grande a propósito: Rober mira todo en el celular.
"""
import math, os, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQUI = os.path.dirname(os.path.realpath(__file__)); FU = os.path.join(AQUI, '..', '..', 'juego', 'fuentes'); S = os.path.join(tempfile.gettempdir(), 'rottweiler', 'S')
W, MA, GA = 2000, 56, 28; C3 = (W - 2*MA - 2*GA)//3; C5 = (W - 2*MA - 4*18)//5; ANCHO = W - 2*MA
ORO, BRASA, CLARO, GRIS = (246, 184, 84), (255, 122, 38), (240, 228, 212), (188, 170, 152)
def letra(n, t, peso=None):
    f = ImageFont.truetype(os.path.join(FU, n), t)
    if peso: f.set_variation_by_axes([peso])
    return f
TI = lambda t: letra('Cardo-Bold.ttf', t); IT = lambda t: letra('CrimsonText-Italic.ttf', t); TX = lambda t, p=500: letra('Montserrat.ttf', t, p)
def renglones(tx, f, an):
    """Corta en renglones y no deja una palabra sola en el último."""
    L = ['']
    for p in tx.split():
        q = (L[-1] + ' ' + p).strip()
        if f.getlength(q) <= an: L[-1] = q
        else: L.append(p)
    if len(L) > 1 and ' ' not in L[-1] and ' ' in L[-2]: a, b = L[-2].rsplit(' ', 1); f.getlength(b + ' ' + L[-1]) <= an and L.__setitem__(slice(-2, None), [a, b + ' ' + L[-1]])
    return L
def parrafo(im, x, y, tx, f, an, col=CLARO, sep=1.32, centro=False, sombra=False):
    d = ImageDraw.Draw(im)
    for r in renglones(tx, f, an):
        xx = x + (an - f.getlength(r))/2 if centro else x
        if sombra: d.text((xx + 2, y + 3), r, font=f, fill=(0, 0, 0))
        d.text((xx, y), r, font=f, fill=col); y += f.size*sep
    return y
def fondo(h):
    """Chapa negra, con el calor subiendo desde abajo."""
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32); u = yy/h; ce = np.exp(-(((xx - W/2)/(W*.62))**2)); a = np.array([17, 14, 14], np.float32) + np.stack([34*u**2*ce, 12*u**2*ce, 3*u**2*ce], -1); az = np.random.default_rng(4); r = cv(az.normal(0, 1, (h//4 + 1, W//4 + 1)).astype(np.float32), (W, h)); a += r[..., None]*1.3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def cv(a, wh): import cv2; return cv2.resize(a, wh, interpolation=cv2.INTER_CUBIC)
def huella(im, cx, cy, r, col=BRASA):
    """Su emblema: la huella con los dedos de llama."""
    k = 4; R = int(r*2.6); g = Image.new('L', (R*k, R*k), 0); d = ImageDraw.Draw(g); c = R*k/2; e = r*k
    d.polygon([(c + e*x, c + e*y) for x, y in ((0, .02), (.30, .12), (.52, .42), (.50, .68), (.26, .74), (0, .66), (-.26, .74), (-.50, .68), (-.52, .42), (-.30, .12))], fill=255)
    for x, y, g_, l in ((-.62, -.12, -26, .50), (-.24, -.42, -9, .62), (.24, -.42, 9, .62), (.62, -.12, 26, .50)):
        a = math.radians(g_); q = lambda u, v: (c + e*(x + u*math.cos(a) - v*math.sin(a)), c + e*(y + u*math.sin(a) + v*math.cos(a))); d.polygon([q(0, -l), q(.13, -l*.20), q(.15, l*.18), q(0, l*.36), q(-.15, l*.18), q(-.13, -l*.20)], fill=255)
    g = g.resize((R, R), Image.LANCZOS); im.paste(Image.new('RGB', (R, R), col), (int(cx - R/2), int(cy - R/2)), g)
def raya(im, y, con_huella=True):
    d = ImageDraw.Draw(im); m = 46 if con_huella else 0; d.line([(MA, y), (W/2 - m, y)], fill=(112, 78, 42), width=3); d.line([(W/2 + m, y), (W - MA, y)], fill=(112, 78, 42), width=3); con_huella and huella(im, W/2, y - 2, 30)
def pega(im, n, x, y, w, h=None):
    """Una foto con su marco de fierro. Devuelve hasta dónde llega."""
    x, y = int(x), int(y); f = Image.open(f'{S}/{n}.png').convert('RGB'); h = h or round(f.height*w/f.width); k = max(w/f.width, h/f.height); f = f.resize((round(f.width*k), round(f.height*k)), Image.LANCZOS); a, b = (f.width - w)//2, (f.height - h)//2; f = f.crop((a, b, a + w, b + h))
    m = Image.new('L', (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w*2 - 1, h*2 - 1], 28, fill=255); im.paste(f, (x, y), m.resize((w, h), Image.LANCZOS)); ImageDraw.Draw(im).rounded_rectangle([x, y, x + w - 1, y + h - 1], 14, outline=(92, 72, 56), width=3); return y + h
def pie(im, x, y, w, ti, tx='', centro=False, t=46, tt=34):
    f = TI(t); d = ImageDraw.Draw(im); L = renglones(ti, f, w)
    for r in L: d.text((x + (w - f.getlength(r))/2 if centro else x, y), r, font=f, fill=ORO); y += t*1.14
    return parrafo(im, x, y + 8, tx, TX(tt), w, centro=centro) if tx else y + 8
def fila(im, y, cosas, w, sep=GA, h=None, **k):
    """Fotos en fila con su título y su texto. cosas = [(foto, título, texto)]"""
    x0 = (W - (w*len(cosas) + sep*(len(cosas) - 1)))//2; b = max(pega(im, n, x0 + i*(w + sep), y, w, h) for i, (n, _, _) in enumerate(cosas)); return max(pie(im, x0 + i*(w + sep) + 4, b + 14, w - 8, ti, tx, **k) for i, (_, ti, tx) in enumerate(cosas))
def etiquetas(im, y, cosas, w=430):
    """Debajo de una foto ancha: un nombre para cada uno. cosas = [(dónde, nombre, texto)]"""
    return max(pie(im, int(np.clip(MA + ANCHO*u - w/2, MA, W - MA - w)), y + 14, w, ti, tx, centro=True) for u, ti, tx in cosas)
def titulo(im, y, ti, tx, t=84):
    d = ImageDraw.Draw(im); d.text((MA, y), ti, font=TI(t), fill=CLARO); return parrafo(im, MA, y + t*1.40, tx, TX(37), ANCHO, GRIS) + 14
def termina(im, y, ruta, tx='Boceto. La luz es de presentación: en el juego se verá más simple.'):
    f = TX(30); d = ImageDraw.Draw(im); raya(im, int(y + 44)); d.text(((W - f.getlength(tx))/2, y + 86), tx, font=f, fill=GRIS); im = im.crop((0, 0, W, int(y + 156))); im.save(ruta, quality=93, subsampling=0); print(ruta, im.size); return ruta

def espaciado(d, x, y, tx, f, sep, **k):
    for c in tx: d.text((x, y), c, font=f, **k); x += f.getlength(c) + sep
    return x - sep
def ancho_esp(tx, f, sep): return sum(f.getlength(c) + sep for c in tx) - sep
def poster(sal):
    im = Image.open(f'{S}/poster.png').convert('RGB'); w, h = im.size; a = np.asarray(im).astype(np.float32); u = np.linspace(0, 1, h)[:, None, None]; a *= 1 - .80*np.clip(1 - u/.17, 0, 1)**.8 - .72*np.clip((u - .86)/.10, 0, 1); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    tx = 'ROTTWEILER'; sep = 12; t = 100
    while ancho_esp(tx, TI(t + 2), sep) < w - 210: t += 2
    f = TI(t); x = (w - ancho_esp(tx, f, sep))/2; y = 58; m = Image.new('L', (w, h), 0); espaciado(ImageDraw.Draw(m), x, y, tx, f, sep, fill=255); bb = m.getbbox(); M = np.asarray(m).astype(np.float32)/255
    v = np.clip((np.arange(h) - bb[1])/(bb[3] - bb[1]), 0, 1)[:, None]; c = [np.array(q, np.float32) for q in ((255, 236, 170), (255, 170, 60), (226, 62, 14))]; col = np.where(v[..., None] < .5, c[0] + (c[1] - c[0])*(v[..., None]*2), c[1] + (c[2] - c[1])*(v[..., None]*2 - 1))      # el nombre, recién sacado del fuego
    a = np.asarray(im).astype(np.float32)
    for r, k in ((60, .55), (22, .50)): g = np.asarray(m.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255; a += g[..., None]*np.array([255, 92, 18], np.float32)*k
    so = np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255; a *= (1 - .55*np.roll(so, 6, 0))[..., None]; a = a*(1 - M[..., None]) + col*M[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    f = IT(104); s = 'corazón de fragua'; xx = (w - f.getlength(s))/2; d.text((xx + 3, 1983 + 4), s, font=f, fill=(0, 0, 0)); d.text((xx, 1983), s, font=f, fill=(255, 226, 178))
    f = TX(40, 600); s = 'EL BERSERKER DE LOS PERROS'; e = 9; xx = (w - ancho_esp(s, f, e))/2; espaciado(d, xx + 2, 2124 + 3, s, f, e, fill=(0, 0, 0)); espaciado(d, xx, 2124, s, f, e, fill=ORO); huella(im, xx - 58, 2150, 24); huella(im, xx + ancho_esp(s, f, e) + 58, 2150, 24)
    r = f'{sal}/Rottweiler 1 poster.jpg'; im.save(r, quality=94, subsampling=0); print(r, im.size); return r

def quien(sal):
    im = fondo(5200); d = ImageDraw.Draw(im); d.text((MA, 34), 'ROTTWEILER', font=TI(150), fill=ORO); x = MA + TI(150).getlength('ROTTWEILER') + 40; d.text((MA + 4, 208), 'corazón de fragua', font=IT(82), fill=BRASA)
    parrafo(im, x, 74, 'El berserker de los perros. Cuida el fuego de la fragua desde cachorro. Un día el fuego se quedó con él.', TX(37), W - MA - x); y = 350
    y = fila(im, y, [('quieto', 'De frente', 'Un hacha al hombro y la otra de bastón. No está posando: espera que te vayas.'), ('espalda', 'Como lo ves al jugar', 'Lleva a la espalda un fuelle con forma de corazón.'), ('lado', 'De lado', 'Cuello de toro, brazos de herrero y la cola entera.')], C3, h=710) + 48
    y = fila(im, y, [('cara', 'La cara', 'Las cejas son dos brasas. Quebró un colmillo mordiendo un yunque y se hizo otro de fierro.'), ('puerta', 'La puerta del horno', 'La lleva en el pecho. Por la huella se le ve el fuego.'), ('fuelle', 'El fuelle', 'Respira con él. Si se enoja, se abre y le sopla las brasas.')], C3) + 40
    y = fila(im, y, [('cuernos', 'Los cuernos', 'Los forjó él. Uno se le quebró y lo tapó con bronce.'), ('yunque', 'El yunque', 'Va al hombro. El cuerno le hace de púa.'), ('hacha', 'La Yunta', 'Son dos hachas. Por un lado cortan y por el otro son martillo.')], C3) + 40
    y = fila(im, y, [('cinto', 'El cinto', 'Tenazas, carbón y herraduras. Todo lo usa.'), ('lena', 'La leña', 'No es para su fragua. Es para la puerta de alguien.'), ('botas', 'Las herraduras', 'Van en la suela. Por eso retumba cuando corre.')], C3) + 40
    y = fila(im, y, [('f_calma', 'De buen humor', ''), ('f_avisa', 'Avisa una vez', ''), ('f_rie', 'Se ríe poco', ''), ('f_duele', 'Le pisaste la cola', ''), ('f_rabia', 'Rabia', '')], C5, 18, centro=True, t=40)
    return termina(im, y, f'{sal}/Rottweiler 2 quien es.jpg')
def pelea(sal):
    im = fondo(5200); y = titulo(im, 40, 'CUANDO SE ENOJA', 'Su pelo es carbón y sus manchas son brasas. Con solo mirarlo sabes cuánta Furia lleva.'); b = pega(im, 'estados', MA, y, ANCHO)
    y = etiquetas(im, b, [(.187, 'Furia 0', 'Las brasas, frías.'), (.493, 'Furia 50', 'Ya te avisó.'), (.807, 'Furia 100', 'Arde, y las hachas con él.')]) + 44
    y = fila(im, y, [('rabia', 'Rugido salvaje', 'Abre los brazos y el fuelle entero.'), ('golpea', 'Salto furioso', 'Cae con las dos hachas al rojo.'), ('torbellino', 'Ciclón', 'Gira tres segundos con las hachas abiertas.')], C3, h=690) + 56; y = int(y)
    b = pega(im, 'secreto', MA, y, ANCHO); a = np.asarray(im).astype(np.float32).copy(); u = np.clip(1 - (np.arange(W) - MA)/980, 0, 1)**.8; a[y + 3:b - 3, MA + 3:W - MA - 3] *= (1 - .66*u)[None, MA + 3:W - MA - 3, None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); yy = y + 54
    d.text((MA + 46, yy), 'SU SECRETO', font=TI(78), fill=ORO); parrafo(im, MA + 48, yy + 112, 'Las noches de helada se acuesta afuera, en la puerta del que no tiene leña. La casa se entibia, y él se va antes de que despierten. No pregunta de qué bando es.', TX(38), 860, sombra=True); y = b + 56
    y = fila(im, y, [('forja', 'Si lo dejas solo', 'Baja el yunque del hombro y se arregla el filo.'), ('solo', 'Sin nada puesto', 'Queda solo él: carbón y fuego.'), ('solo_e', 'Y por atrás', 'En el lomo le quedaron chispas de la fragua.')], C3, h=710)
    return termina(im, y, f'{sal}/Rottweiler 3 pelea y secreto.jpg')
def tamano(sal):
    im = fondo(5200); y = titulo(im, 40, 'AL LADO DE LOS OTROS', 'Propongo 2,2 bloques hasta la coronilla: más alto que el Golden y más bajo que el Mastín.'); b = pega(im, 'otros', MA, y, ANCHO)
    y = etiquetas(im, b, [(.134, 'Golden', '2,1 bloques'), (.384, 'Rottweiler', '2,2 bloques'), (.658, 'Mastín', '2,3 bloques'), (.890, 'Husky', '2,05 bloques')], 420) + 50
    y = titulo(im, int(y), 'EL DE HOY Y EL NUEVO', 'Los mismos colores, las dos hachas, la huella en el pecho y la púa en el hombro.'); b = pega(im, 'hoy', MA, y, ANCHO); y = etiquetas(im, b, [(.33, 'El que está en el juego', ''), (.657, 'El boceto', '')], 620) + 50
    y = titulo(im, int(y), 'LAS CUATRO RAREZAS', 'La misma armadura, cada vez mejor forjada.'); b = pega(im, 'rarezas', MA, y, ANCHO)
    y = etiquetas(im, b, [(.171, 'Normal', 'Cuero gastado y casi sin fuego.'), (.394, 'Superior', 'Rojo de fragua.'), (.617, 'Épico', 'El fuego se vuelve violeta.'), (.840, 'Legendario', 'Oro, obsidiana y el filo siempre al rojo.')], 440)
    return termina(im, y, f'{sal}/Rottweiler 4 tamano y rarezas.jpg')
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); [globals()[n](sys.argv[1]) for n in (sys.argv[2:] or ('poster', 'quien', 'pelea', 'tamano'))]
