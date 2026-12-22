"""Texturas de partículas (blanco con alfa; el color lo pone cada partícula)."""
import numpy as np, math
from PIL import Image
NOMBRES = ['suave', 'llama', 'humo', 'chispa', 'gota', 'copo', 'hoja', 'estrella', 'anillo', 'burbuja',
           'trazo', 'onda', 'remolino', 'runas', 'escarcha', 'cristal', 'destello', 'chorro', 'cuadricula', 'charco',
           'gotita', 'salpica', 'fogata', 'lengua', 'salpica2']          # las nuevas van siempre al final: el resto usa el número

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

def _nube(n, semilla, escalas=(4, 8, 16, 32)):
    """Ruido en varias escalas, de 0 a 1."""
    s = sum(_ruido(n, e, semilla + k)*.55**k for k, e in enumerate(escalas)); s = (s - s.min())/(s.max() - s.min()); return s
def _paso(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)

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
    elif nombre == 'trazo':
        # estela alargada a lo largo de x (se alinea con la velocidad): núcleo fino y brillante
        a = np.exp(-(y/0.16)**2)*np.clip(1 - np.abs(x), 0, 1)**1.3*0.7 + np.exp(-(y/0.05)**2)*np.clip(1 - np.abs(x), 0, 1)**2.5
        a = np.clip(a, 0, 1)
    elif nombre == 'onda':
        # onda expansiva suave, con borde exterior marcado y algo de ruido
        ru = 0.8 + 0.2*_ruido(n, 12, 21)
        a = (np.exp(-((r - 0.78)/0.1)**2) + 0.25*np.exp(-((r - 0.6)/0.22)**2))*ru*(r < 1)
        a = np.clip(a, 0, 1)
    elif nombre == 'remolino':
        # remolino de agua visto desde arriba: brazos en espiral que se afinan hacia el centro
        th = np.arctan2(y, x)
        brazos = 0.5 + 0.5*np.sin(3*th + 10*r)
        a = brazos**3*np.clip((r - 0.08)/0.2, 0, 1)*np.clip((1 - r)/0.25, 0, 1)
        a = a*(0.7 + 0.3*_ruido(n, 10, 33)) + 0.25*np.exp(-((r - 0.9)/0.06)**2)
        a = np.clip(a, 0, 1)*(r < 1)
    elif nombre == 'runas':
        # círculo mágico: dos anillos, marcas, ocho círculos chicos y arcos interiores
        th = np.arctan2(y, x)
        a = np.exp(-((r - 0.94)/0.018)**2) + np.exp(-((r - 0.82)/0.014)**2) + 0.7*np.exp(-((r - 0.5)/0.014)**2)
        marcas = (np.abs(((th/(2*math.pi)*36) % 1) - 0.5) < 0.12)*(r > 0.84)*(r < 0.92)
        a += marcas*0.9
        for k in range(8):
            c = k*math.pi/4 + math.pi/8
            cx, cy = 0.66*math.cos(c), 0.66*math.sin(c)
            d = np.sqrt((x - cx)**2 + (y - cy)**2)
            a += np.exp(-((d - 0.07)/0.013)**2) + 0.9*np.exp(-(d/0.025)**2)
        for k in range(4):
            c = k*math.pi/2
            ux, uy = math.cos(c), math.sin(c)
            par = x*ux + y*uy; per = -x*uy + y*ux
            a += 0.8*np.exp(-(per/0.012)**2)*(par > 0.5)*(par < 0.82)
        for k in range(3):
            c0 = k*2*math.pi/3
            dth = np.angle(np.exp(1j*(th - c0)))
            a += 0.8*np.exp(-((r - 0.32)/0.012)**2)*(np.abs(dth) < 0.8)
        a += 0.35*np.exp(-(r/0.12)**2)
        a = np.clip(a, 0, 1)*(r < 1)
    elif nombre == 'escarcha':
        # escarcha que se extiende por el suelo: ramas con ramitas, más tenue en el borde
        rg = np.random.default_rng(5)
        a = np.zeros_like(r)
        for k in range(9):
            c = k*2*math.pi/9 + rg.uniform(-0.15, 0.15)
            ux, uy = math.cos(c), math.sin(c)
            par = x*ux + y*uy; per = -x*uy + y*ux
            a = np.maximum(a, np.exp(-(per/0.016)**2)*(par > 0)*(par < 0.95)*np.clip(1 - par, 0, 1)**0.5)
            for s_ in np.linspace(0.18, 0.8, 5):
                for sg in (1, -1):
                    c2 = c + sg*rg.uniform(0.5, 0.9)
                    bx, by = math.cos(c2), math.sin(c2)
                    px = x - ux*s_; py = y - uy*s_
                    p2 = px*bx + py*by; q2 = -px*by + py*bx
                    lg = 0.22*(1 - s_*0.7)
                    a = np.maximum(a, 0.8*np.exp(-(q2/0.012)**2)*(p2 > 0)*(p2 < lg))
        a = a*np.clip((1 - r)/0.3, 0, 1) + 0.18*np.exp(-(r/0.5)**2)*_ruido(n, 20, 9)
        a = np.clip(a, 0, 1)*(r < 1)
    elif nombre == 'cristal':
        # esquirla de hielo alargada en x, con una cara más clara
        d = np.abs(x)/0.95 + np.abs(y)/0.3
        a = np.clip((1 - d)*8, 0, 1)
        cara = np.where(y > 0, 1.0, 0.72)
        filo = np.exp(-(y/0.02)**2)*(np.abs(x) < 0.9)
        g = np.clip(cara + 0.3*filo, 0, 1)
        rgb = np.stack([g, g, g], -1)
    elif nombre == 'destello':
        # destello fuerte: núcleo, halo y rayos largos (más largo el horizontal)
        a = np.exp(-(r/0.08)**2) + 0.45*np.exp(-(r/0.35)**2)
        a += np.exp(-(y/0.02)**2)*np.clip(1 - np.abs(x), 0, 1)**2
        a += 0.6*np.exp(-(x/0.02)**2)*np.clip(1 - np.abs(y)*1.4, 0, 1)**2
        for th in (math.pi/4, 3*math.pi/4):
            ux, uy = math.cos(th), math.sin(th)
            par = x*ux + y*uy; per = -x*uy + y*ux
            a += 0.25*np.exp(-(per/0.015)**2)*np.clip(1 - np.abs(par)*2, 0, 1)**2
        a = np.clip(a, 0, 1)
    elif nombre == 'chorro':
        # mancha de agua que corre a lo largo de x: borde irregular, vetas y brillo arriba
        ru = _ruido(n, 7, 41)
        borde = (x/0.95)**2 + (y/0.5)**2
        a = np.clip((1 - borde)*3, 0, 1)*(0.55 + 0.45*ru)
        vetas = 0.5 + 0.5*np.sin(y*22 + ru*4)
        a = a*(0.7 + 0.3*vetas)
        brillo = np.exp(-((y - 0.22)/0.07)**2)*np.clip(1 - np.abs(x)/0.8, 0, 1)
        g = np.clip(0.82 + 0.4*brillo, 0, 1)
        rgb = np.stack([g, g, g], -1)
        a = np.clip(a + 0.3*brillo*(borde < 1), 0, 1)
    elif nombre == 'cuadricula':
        # piso de referencia para ver el movimiento: 4 x 4 baldosas con líneas finas
        u = (x + 1)/2*4; v = (y + 1)/2*4
        du = np.abs(u - np.round(u)); dv = np.abs(v - np.round(v))
        a = np.clip(1 - np.minimum(du, dv)/0.05, 0, 1)**1.5
    elif nombre == 'charco':
        # charco de agua con el borde irregular: adentro translúcido, el borde más marcado (como el del espectro)
        th = np.arctan2(y, x)
        R = 0.8 + 0.07*np.sin(5*th + 1.0) + 0.05*np.sin(9*th + 2.3) + 0.03*np.sin(14*th + 0.4)
        d = r/R
        a = np.clip((1 - d)/0.06, 0, 1)*(0.55 + 0.45*np.clip((d - 0.72)/0.28, 0, 1))
        rgb = rgb*(0.82 + 0.18*np.clip((d - 0.78)/0.22, 0, 1))[..., None]
    elif nombre == 'gotita':
        # gota redonda y brillante: sirve en cualquier dirección y se puede estirar
        a = _paso(.74, .56, r)*(.62 + .38*_paso(.25, .62, r)); luz_ = np.exp(-(((x + .20)/.15)**2 + ((y - .24)/.13)**2)); fondo = _paso(.30, .62, r)*np.clip(-(y*.8 - x*.5), 0, 1)
        g = np.clip(.66 + .50*luz_ + .45*fondo, 0, 1); rgb = np.stack([g, g, g], -1); a = np.clip(a + .5*luz_*(r < .6), 0, 1)
    elif nombre in ('salpica', 'salpica2'):
        # manotazo de agua: mancha rota con huecos, el borde claro y gotas sueltas alrededor (dos dibujos, para que no se repita)
        k_ = 0 if nombre == 'salpica' else 40; q, q2 = _nube(n, 21 + k_, (3, 6, 12, 24)), _nube(n, 93 + k_, (5, 11, 21)); xx, yy = x + .55*(q - .5), y*(1.12 if k_ else .92) + .55*(q2 - .5); d = 1 - np.sqrt(xx*xx + yy*yy)/.62 + .62*(q2 - .52); cuerpo = _paso(.0, .10, d); borde = cuerpo*_paso(.34, .06, d)
        a = cuerpo*(.46 + .26*q) + .40*borde; gs = np.zeros((n, n), np.float32); al = np.random.default_rng(8 + k_)
        for k in range(15): t = al.uniform(0, 2*math.pi); ra = al.uniform(.55, .90); c = al.uniform(.018, .055); gs = np.maximum(gs, _paso(c*1.4, c*.7, np.sqrt((x - math.cos(t)*ra)**2 + (y - math.sin(t)*ra)**2)))
        a = np.clip(np.maximum(a, gs*.9), 0, 1)*_paso(1.0, .93, r); g = np.clip(.66 + .40*borde + .34*gs + .18*(q - .5), 0, 1); rgb = np.stack([g, g, g], -1)
    elif nombre == 'fogata':
        # bocanada de fuego: redonda abajo, deshilachada arriba, sin bordes duros
        q1, q2 = _nube(n, 51, (4, 8, 16)), _nube(n, 67, (4, 9, 18)); xx, yy = x + .42*(q1 - .5), y + .42*(q2 - .5); ar = np.clip((yy + .35)/1.2, 0, 1); d = np.sqrt((xx/(.66 - .30*ar))**2 + ((yy + .12)/.80)**2)
        a = np.clip(1.08 - d, 0, 1)**1.25*(.58 + .42*_nube(n, 83, (5, 11, 22)))*_paso(1.0, .84, r); a = np.clip(a*1.15, 0, 1); c = np.clip(1 - d*1.35, 0, 1); rgb = np.stack([np.ones_like(a), .80 + .20*c, .62 + .38*c], -1)
    elif nombre == 'lengua':
        # lengua de fuego que corre a lo largo de x: cabeza a la derecha, cola deshilachada a la izquierda
        q1 = _nube(n, 31, (4, 9, 18)); u = (x + 1)/2; yy = y + .34*(q1 - .5)*(1 - u) + .07*np.sin(u*9); an = .40*np.sqrt(np.clip(1 - ((u - .72)/.28)**2, 0, 1))*(u > .72) + .40*np.clip(u/.72, 0, 1)**.85*(u <= .72); d = np.abs(yy)/np.maximum(an, 1e-3)
        a = np.clip(1.15 - d, 0, 1)**1.3*_paso(0, .35, u)*(.60 + .40*_nube(n, 37, (6, 12, 24)))*_paso(1.0, .9, r); c = np.clip(1 - d*1.5, 0, 1)*u; rgb = np.stack([np.ones_like(a), .80 + .20*c, .60 + .40*c], -1)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)

def guardar(carpeta, n=128):
    import os
    os.makedirs(carpeta, exist_ok=True)
    for nm in NOMBRES:
        t = textura(nm, n)
        Image.fromarray((np.clip(t, 0, 1)*255).astype(np.uint8), 'RGBA').save(os.path.join(carpeta, f'{nm}.png'))

def para_c(n=128):
    return np.ascontiguousarray(np.stack([textura(nm, n) for nm in NOMBRES]).astype(np.float32))

if __name__ == '__main__':
    guardar('/tmp/espectro/tex')
    ims = [Image.open(f'/tmp/espectro/tex/{nm}.png') for nm in NOMBRES]
    o = Image.new('RGBA', (128*9, 256), (40, 50, 70, 255))
    for k, i in enumerate(ims): o.alpha_composite(i, (128*(k % 9), 128*(k//9)))
    o.save('/tmp/espectro/tex/todas.png')
