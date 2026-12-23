"""Dibuja las texturas de los efectos que pide el juego (arte/efectos/*.png), para luces_suaves.gd.

    python3 herramientas/efectos_juego.py            escribe todas
    python3 herramientas/efectos_juego.py gotita     solo esa
    python3 herramientas/efectos_juego.py --lamina   además arma /tmp/efectos.jpg para mirarlas sobre arena y de noche

Las de luz (fogata, burbuja) son blancas: el color lo pone la rampa. Las de agua traen el color puesto, porque el agua se lee por el
contraste entre el cuerpo celeste y el borde de espuma, y eso una rampa de un solo color no lo puede hacer: sobre la arena clara, el agua
teñida entera de azul parecía gelatina."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ/'herramientas'/'espectro_elementos'))
import texturas as TX                                                        # noqa: E402

DEST = RAIZ/'arte'/'efectos'
HONDO, CLARO, ESPUMA = np.array([.13, .52, .96]), np.array([.42, .82, 1.]), np.array([.97, 1., 1.])


def paso(a, b, x):
    t = np.clip((x - a)/(b - a), 0, 1)
    return t*t*(3 - 2*t)


def malla(n):
    """x hacia la derecha, y hacia arriba, de -1 a 1"""
    v = (np.arange(n) + .5)/n*2 - 1
    x, y = np.meshgrid(v, -v)
    return x, y


def junta(color, alfa):
    return np.dstack([np.clip(color, 0, 1), np.clip(alfa, 0, 1)])


def agua(luz):
    """luz 0..1: de lo hondo a la espuma"""
    luz = np.clip(luz, 0, 1)[..., None]
    c = HONDO*(1 - paso(0, .5, luz)) + CLARO*paso(0, .5, luz)
    return c*(1 - paso(.5, 1, luz)) + ESPUMA*paso(.5, 1, luz)


def gotita(n):
    x, y = malla(n)
    r = np.hypot(x, y)/.80
    cuerpo = paso(1., .90, r)
    luz = .18 + .42*paso(.35, .98, r)*paso(-.6, .8, -y - .2*x) + .30*paso(.70, .98, r)
    brillo = np.exp(-(((x + .26)/.17)**2 + ((y - .30)/.12)**2))
    return junta(agua(luz + 1.1*brillo), cuerpo*(.80 + .20*np.clip(luz + brillo, 0, 1)))


def chorro(n):
    """Un manotazo de agua que va hacia arriba: cabeza redonda y cola que se afina. El juego lo estira ESTIRA veces hacia donde vuela
    («larga»), así que acá va aplastado: si la cabeza fuera redonda en el dibujo, estirada quedaría en punta y parecería una hoja."""
    ESTIRA = 2.5
    x, y = malla(n)
    q = TX._nube(n, 57, (3, 6, 12))
    v = (.90 - y)/1.80                                                       # 0 en la cabeza, 1 en la punta de la cola
    r = .40                                                                  # medio ancho de la cabeza
    cab = r/ESTIRA/1.80                                                      # largo del casquete, en v
    casco = np.sqrt(np.clip(1 - (1 - np.clip(v/cab, 0, 1))**2, 0, 1))
    ancho = r*casco*(1 - paso(cab, 1.05, v))**1.25*(1 + .30*(q - .5)*paso(.1, .5, v)) + .0005
    eje = .10*np.sin(v*4. + .4)*v
    d = np.abs(x - eje)/ancho
    cuerpo = paso(1.10, .80, d)*(v > 0)*(v < 1)
    borde = paso(.45, 1., d)*.55*(1 - .6*v)
    veta = np.exp(-((x - eje + .14)/(.075*(1.1 - v)))**2)*paso(.02, .10, v)*paso(.55, .20, v)
    return junta(agua(.24 + borde + .85*veta + .25*v), cuerpo*(.70 + .30*np.clip(borde + veta, 0, 1))*paso(1., .45, v))


def salpica(n, cual):
    t = TX.textura(cual, n)
    luz = t[..., :3].mean(-1)
    k = paso(.55, 1., luz)                                                   # borde de espuma fino: ancho y parejo parecía hielo
    return junta(agua(.20 + .80*k), paso(.02, .55, t[..., 3])*(.50 + .50*k))


def mancha(n):
    """Piso mojado o quemado: borde irregular y suave"""
    x, y = malla(n)
    a = np.arctan2(y, x)
    orilla = .76 + .05*np.sin(3*a + 1.) + .035*np.sin(5*a + 2.2) + .025*np.sin(8*a) + .10*(TX._nube(n, 12, (5, 10, 20)) - .5)
    r = np.hypot(x, y)
    return junta(np.ones((n, n, 3)), paso(orilla + .10, orilla - .12, r)*(.86 + .28*(TX._nube(n, 33, (4, 9, 18)) - .5)))


HACE = {
    'gotita': gotita, 'chorro': chorro, 'mancha': mancha,
    'salpica': lambda n: salpica(n, 'salpica'), 'salpica2': lambda n: salpica(n, 'salpica2'),
    'fogata': lambda n: TX.textura('fogata', n), 'burbuja': lambda n: TX.textura('burbuja', n),
}


def globos():
    """Los globos de historieta (juego3d/combate/globo_texto.gd): uno redondo para hablar y uno con puntas para gritar. La punta de abajo es de
    quien habla; el texto lo pone el juego, centrado en el óvalo."""
    from PIL import ImageDraw
    k, W, H = 4, 512, 320
    for nombre, grito in (('globo_charla', False), ('globo_grito', True)):
        im = Image.new('RGBA', (W*k, H*k), (255, 255, 255, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(5); n = 17; cx, cy = W/2, H*.40
        largo = [1 + (.0 if i % 2 else r.uniform(.17, .27)) for i in range(2*n)]
        for borde, col in ((13, (30, 26, 44, 255)), (0, (255, 255, 255, 255))):
            a, b = (W*.385, H*.285) if grito else (W*.455, H*.350)
            if grito:
                P = [((cx + np.cos(np.pi*i/n)*(a*largo[i] + borde*(1.35 if i % 2 == 0 else .9)))*k, (cy + np.sin(np.pi*i/n)*(b*largo[i] + borde*(1.35 if i % 2 == 0 else .9)))*k) for i in range(2*n)]; d.polygon(P, fill=col)
            else: d.ellipse(((cx - a - borde)*k, (cy - b - borde)*k, (cx + a + borde)*k, (cy + b + borde)*k), fill=col)
            e = borde; d.polygon([((cx - 34 - e*1.1)*k, (cy + b*.55)*k), ((cx + 26 + e*1.1)*k, (cy + b*.55)*k), ((cx - 2)*k, (H - 18 + e*1.35)*k)], fill=col)
        im.resize((W, H), Image.LANCZOS).save(DEST/f'{nombre}.png')
    print('globos en', DEST)


def main():
    if '--globos' in sys.argv:
        return globos()
    quiere = [a for a in sys.argv[1:] if not a.startswith('--')] or list(HACE)
    for k in quiere:
        im = Image.fromarray((HACE[k](128)*255 + .5).astype(np.uint8), 'RGBA')
        im.save(DEST/f'{k}.png')
    print(len(quiere), 'texturas en', DEST)
    if '--lamina' in sys.argv:
        filas = []
        for fondo in ((226, 205, 178), (34, 40, 66)):
            fila = Image.new('RGB', (256*len(quiere), 256), fondo)
            for i, k in enumerate(quiere):
                im = Image.open(DEST/f'{k}.png').resize((256, 256), Image.LANCZOS)
                fila.paste(im, (256*i, 0), im)
            filas.append(np.array(fila))
        Image.fromarray(np.vstack(filas)).save('/tmp/efectos.jpg', quality=92)


if __name__ == '__main__':
    main()
