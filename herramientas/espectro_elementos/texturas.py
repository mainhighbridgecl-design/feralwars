import sys
"""Texturas de partículas (blanco con alfa; el color lo pone cada partícula)."""
import numpy as np, math
from PIL import Image
NOMBRES = ['suave', 'llama', 'humo', 'chispa', 'gota', 'copo', 'hoja', 'estrella', 'anillo', 'burbuja']

def _malla(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (x + 0.5)/n*2 - 1; y = 1 - (y + 0.5)/n*2      # y hacia arriba
    return x, y

def _ruido(n, esc, semilla):
    r = np.random.default_rng(semilla)
    g = r.random((esc + 1, esc + 1)).astype(np.float32)
    from PIL import Image as I
    im = I.fromarray((g*255).astype(np.uint8)).resize((n, n), I.BICUBIC)
    return np.asarray(im, np.float32)/255

def textura(nombre, n=128):
    x, y = _malla(n); r = np.sqrt(x*x + y*y)
    rgb = np.ones((n, n, 3), np.float32); a = np.zeros((n, n), np.float32)
    if nombre == 'suave':
        a = np.exp(-(r/0.42)**2*1.0)*(r < 1)
    elif nombre == 'llama':
        # lengua de fuego: ancha abajo, punta arriba, con un núcleo más claro
        t = (y + 1)/2                                    # 0 abajo, 1 arriba
        ancho = 0.88*np.clip(1 - t, 0, 1)**0.65*np.clip(t*2.6 + 0.35, 0, 1)
        ond = 0.08*np.sin(t*7.0)*t
        d = np.abs(x - ond)/np.maximum(ancho, 1e-3)
        a = np.clip(1.25 - d, 0, 1)**1.6*np.clip((1 - t)*1.4, 0, 1)
        a *= 0.75 + 0.25*_ruido(n, 9, 3)
        nucleo = np.clip(1 - d*1.6, 0, 1)*np.clip(1 - t*1.5, 0, 1)
        rgb = np.stack([np.ones_like(a), 0.8 + 0.2*nucleo, 0.6 + 0.4*nucleo], -1)
    elif nombre == 'humo':
        a = np.exp(-(r/0.55)**2*1.2)*(0.45 + 0.55*_ruido(n, 6, 7))*(r < 1)
    elif nombre == 'chispa':
        a = np.clip(np.exp(-(r/0.16)**2) + 0.35*np.exp(-(r/0.45)**2), 0, 1)
        a += 0.4*np.exp(-(np.abs(x)/0.04)**2)*np.exp(-(np.abs(y)/0.7)**2) + 0.4*np.exp(-(np.abs(y)/0.04)**2)*np.exp(-(np.abs(x)/0.7)**2)
        a = np.clip(a, 0, 1)
    elif nombre == 'gota':
        # gota: redonda abajo, punta arriba, con brillo
        yy = y + 0.25
        rad = np.where(yy < 0, 0.55, 0.55*np.clip(1 - yy/0.95, 0, 1)**1.2)
        d = np.abs(x)/np.maximum(rad, 1e-3)
        borde = np.sqrt(x*x + np.minimum(yy, 0)**2)
        dentro = np.where(yy < 0, borde < 0.55, d < 1)
        a = dentro*0.85
        a = np.clip(a, 0, 1)
        brillo = np.exp(-(((x + 0.18)/0.12)**2 + ((y + 0.35)/0.12)**2))
        rgb = np.stack([0.75 + 0.25*brillo]*3, -1)
        a = np.clip(a*(0.55 + 0.45*np.clip(0.55 - borde, 0, 1)/0.55) + brillo*0.6, 0, 1)*dentro
    elif nombre == 'copo':
        a = np.zeros_like(r)
        ang = np.arctan2(y, x)
        for k in range(6):
            th = k*math.pi/3
            ux, uy = math.cos(th), math.sin(th)
            par = x*ux + y*uy; per = -x*uy + y*ux
            brazo = (par > 0)*(par < 0.85)*np.exp(-(per/0.045)**2)
            a = np.maximum(a, brazo)
            for s in (0.45, 0.65):
                for sg in (1, -1):
                    bx, by = math.cos(th + sg*0.8), math.sin(th + sg*0.8)
                    px = x - ux*s; py = y - uy*s
                    p2 = px*bx + py*by; q2 = -px*by + py*bx
                    a = np.maximum(a, (p2 > 0)*(p2 < 0.22)*np.exp(-(q2/0.035)**2))
        a = np.clip(a + 0.5*np.exp(-(r/0.12)**2), 0, 1)
    elif nombre == 'hoja':
        # hoja ovalada con punta y nervio central (gris claro: se tiñe de verde)
        u = y; v = x
        semi = 0.42*np.sqrt(np.clip(1 - (u/0.9)**2, 0, 1))*(1 - 0.25*np.clip(u, 0, 1))
        d = np.abs(v)/np.maximum(semi, 1e-3)
        a = np.clip((1 - d)*6, 0, 1)*(np.abs(u) < 0.9)
        nervio = np.exp(-(v/0.025)**2)*(np.abs(u) < 0.85)
        sombra = 0.75 + 0.25*(v > 0)
        g = np.clip(sombra - 0.35*nervio, 0, 1)
        rgb = np.stack([g, g, g], -1)
        tallo = (u < -0.85)*(u > -1.0)*np.exp(-(v/0.03)**2)
        a = np.maximum(a, tallo)
    elif nombre == 'estrella':
        a = np.exp(-(r/0.1)**2)
        for th in (0, math.pi/2):
            ux, uy = math.cos(th), math.sin(th)
            par = x*ux + y*uy; per = -x*uy + y*ux
            a += np.exp(-(per/0.035)**2)*np.clip(1 - np.abs(par), 0, 1)**2
        for th in (math.pi/4, 3*math.pi/4):
            ux, uy = math.cos(th), math.sin(th)
            par = x*ux + y*uy; per = -x*uy + y*ux
            a += 0.4*np.exp(-(per/0.025)**2)*np.clip(1 - np.abs(par)*1.6, 0, 1)**2
        a = np.clip(a, 0, 1)
    elif nombre == 'anillo':
        a = np.exp(-((r - 0.72)/0.09)**2)*(r < 1)
    elif nombre == 'burbuja':
        a = np.clip(np.exp(-((r - 0.82)/0.08)**2) + 0.12*(r < 0.85), 0, 1)
        a += 0.7*np.exp(-(((x + 0.32)/0.13)**2 + ((y - 0.35)/0.1)**2))
        a = np.clip(a, 0, 1)*(r < 1)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)

def guardar(carpeta, n=128):
    import os
    os.makedirs(carpeta, exist_ok=True)
    for nm in NOMBRES:
        t = textura(nm, n)
        Image.fromarray((np.clip(t, 0, 1)*255).astype(np.uint8), 'RGBA').save(os.path.join(carpeta, f'{nm}.png'))

def para_c(n=64):
    return np.ascontiguousarray(np.stack([textura(nm, n) for nm in NOMBRES]).astype(np.float32))

if __name__ == '__main__':
    carpeta = sys.argv[1] if len(sys.argv) > 1 else '/tmp/espectro/tex'
    guardar(carpeta)
    ims = [Image.open(f'{carpeta}/{nm}.png') for nm in NOMBRES]
    o = Image.new('RGBA', (128*len(ims), 128), (40, 50, 70, 255))
    for k, i in enumerate(ims): o.alpha_composite(i, (128*k, 0))
    o.save(f'{carpeta}/todas.png')
