"""Los dibujos de la piel de Cromante. Uso: python3 herramientas/cromante_piel.py [carpeta]
  dibujos.png  R: lenguas de fuego que suben de la panza al lomo · G: escarcha (estrellas de hielo y helechos) · B: rayas en zigzag, como tigre de tormenta · A: escamas
  celdas.png   R: un número al azar por celda · G: qué tan al centro de su celda está el punto · B: otro azar   (así cambia de color un camaleón: celda por celda)
Las dos se repiten sin que se note la unión. Un cuadro entero = un bloque del mundo."""
import math, os, sys
import numpy as np, cv2, cairocffi as ca
N, S = 1024, 2
def lienzo(): im = ca.ImageSurface(ca.FORMAT_A8, N*S, N*S); c = ca.Context(im); c.scale(N*S, N*S); return im, c
def saca(im): a = np.frombuffer(bytes(im.get_data()), np.uint8).reshape(im.get_height(), im.get_stride())[:, :N*S]; return cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255
def repite(c, f):          # dibuja lo mismo corrido, para que lo que se sale por un lado entre por el otro
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): c.save(); c.translate(dx, dy); f(c); c.restore()
def voronoi(nx, ny, az, revuelto=.42):
    """Celdas en panal desordenado. Devuelve distancia a la más cercana, a la segunda, y cuál es."""
    P = np.array([((i + (.5 if j % 2 else 0) + .5 + az.uniform(-revuelto, revuelto)*.8)/nx % 1, (j + .5 + az.uniform(-revuelto, revuelto)*.8)/ny % 1) for j in range(ny) for i in range(nx)]); Q = np.concatenate([P + (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:N, 0:N]; d, k = cKDTree(Q).query(np.stack([(x.ravel() + .5)/N, (y.ravel() + .5)/N], 1), k=2, workers=2); return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), (k[:, 0] % len(P)).reshape(N, N)

def fuego(az):
    """Lenguas que nacen anchas abajo, se tuercen y terminan en punta. En la textura, abajo es v = 0 (se da vuelta al final)."""
    capas = []
    for esc, gris in ((1.0, .50), (.62, .80), (.30, 1.0)):
        im, c = lienzo(); r = np.random.RandomState(3)
        for fila, (y0, n, alto) in enumerate(((.16, 6, .50), (.66, 6, .44), (.90, 7, .22), (.42, 7, .20))):
            for i in range(n):
                x = (i + (.5 if fila % 2 else 0) + r.uniform(-.16, .16))/n; h = alto*r.uniform(.70, 1.12); w = .060*r.uniform(.75, 1.15)*(1 if fila < 2 else .55); s = r.choice((-1, 1)); cu = .055*s*r.uniform(.6, 1.2)
                def f(c, x=x, y=y0, h=h, w=w, cu=cu, e=esc):
                    b = y + h*(1 - e)*.10; h2 = h*(.30 + .70*e); w2 = w*e; c.move_to(x - w2, b)
                    c.curve_to(x - w2*1.35, b + h2*.28, x + cu*.2 - w2*.35, b + h2*.42, x + cu - w2*.38, b + h2*.62); c.curve_to(x + cu*1.5 - w2*.22, b + h2*.78, x + cu*.8, b + h2*.90, x + cu*.35, b + h2)
                    c.curve_to(x + cu*1.4 + w2*.25, b + h2*.86, x + cu*2.0 + w2*.35, b + h2*.72, x + cu*1.5 + w2*.45, b + h2*.56); c.curve_to(x + cu*.6 + w2*.75, b + h2*.36, x + w2*1.35, b + h2*.26, x + w2, b)
                    c.curve_to(x + w2*.7, b - h2*.10, x - w2*.7, b - h2*.10, x - w2, b); c.fill()
                repite(c, f)
        capas.append(cv2.GaussianBlur(saca(im), (0, 0), 1.2)*gris)
    return np.maximum.reduce(capas)

def escarcha(az):
    im, c = lienzo(); r = np.random.RandomState(11); c.set_line_cap(ca.LINE_CAP_ROUND)
    def rama(c, x, y, a, L, w, n):
        x2, y2 = x + math.cos(a)*L, y + math.sin(a)*L; c.set_line_width(w); c.move_to(x, y); c.line_to(x2, y2); c.stroke()
        if n:
            for k in range(1, 5):
                u = k/5; l = L*.46*(1 - u*.72)
                for s in (1, -1): rama(c, x + (x2 - x)*u, y + (y2 - y)*u, a + s*math.pi/3, l, w*.72, n - 1 if k < 3 else 0)
    P = []
    while len(P) < 30:          # estrellas grandes primero, sin que se pisen
        R = (.115, .080, .055, .036)[min(3, len(P)//5)]*r.uniform(.85, 1.1); x, y = r.uniform(0, 1, 2)
        if all(math.hypot((x - a + .5) % 1 - .5, (y - b + .5) % 1 - .5) > (R + q)*.80 for a, b, q in P) or r.uniform() < .002: P.append((x, y, R))
    for x, y, R in P:
        g = r.uniform(0, math.pi/3); repite(c, lambda c: [rama(c, x, y, g + k*math.pi/3, R, .0062*(R/.1)**.5, 2 if R > .07 else 1) for k in range(6)])
        repite(c, lambda c: (c.set_line_width(.0045*(R/.1)**.5), [c.line_to(x + math.cos(g + k*math.pi/3)*R*.30, y + math.sin(g + k*math.pi/3)*R*.30) for k in range(7)], c.stroke()))
    a = saca(im); return np.clip(np.maximum(cv2.GaussianBlur(a, (0, 0), .7)*1.05, cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), 9)[N:2*N, N:2*N]*.62), 0, 1)

def rayas(az):
    capas = []
    for esc, gris in ((1.0, .55), (.40, 1.0)):
        im, c = lienzo(); r = np.random.RandomState(21)
        for fila, (y0, n, alto, an) in enumerate(((.10, 5, .62, .034), (.62, 5, .50, .028), (.36, 5, .26, .016))):
            for i in range(n):
                x = (i + (.5 if fila % 2 else 0) + (.25 if fila == 2 else 0) + r.uniform(-.10, .10))/n; m = 6 if fila < 2 else 4; h = alto*r.uniform(.8, 1.1); izq, der = [], []; s = r.choice((-1, 1)); px = 0
                for k in range(m + 1):
                    u = k/m; px += s*(1 if k % 2 else -1)*r.uniform(.030, .052)*(1 if k else 0); w = an*esc*(math.sin(math.pi*(.06 + .88*u))**.8 + .02)*r.uniform(.8, 1.2); izq.append((x + px - w, y0 + h*u)); der.append((x + px + w, y0 + h*u + .012*s))
                pts = izq + der[::-1]; repite(c, lambda c: ([c.line_to(*p) for p in pts], c.close_path(), c.fill()))
        capas.append(cv2.GaussianBlur(saca(im), (0, 0), .8)*gris)
    return np.maximum.reduce(capas)

def main(sal):
    az = np.random.RandomState(5); d1, d2, _ = voronoi(62, 72, az, .34); b = (d2 - d1)*N/14.0; esc = np.clip(b/.62, 0, 1)**.6*(1 - .35*np.clip(d1*N/11, 0, 1)**2)          # escamitas redondas con surco
    D = np.stack([escarcha(az), escarcha(az), fuego(az), esc.astype(np.float32)], 2); D[..., 0] = rayas(az)          # OpenCV: azul, verde, rojo, alfa
    os.makedirs(sal, exist_ok=True); cv2.imwrite(sal + '/dibujos.png', (np.clip(D, 0, 1)[::-1]*255 + .5).astype(np.uint8))          # v = 0 abajo
    d1, d2, k = voronoi(26, 30, np.random.RandomState(9), .46); r = np.random.RandomState(2); A, B = r.permutation(k.max() + 1)/k.max(), r.permutation(k.max() + 1)/k.max(); c = np.stack([B[k], np.clip((d2 - d1)*30*1.5, 0, 1), A[k]], 2); cv2.imwrite(sal + '/celdas.png', (np.clip(c, 0, 1)[::-1]*255 + .5).astype(np.uint8)[::2, ::2] if False else (np.clip(c, 0, 1)[::-1]*255 + .5).astype(np.uint8))
    print({f: os.path.getsize(sal + '/' + f)//1024 for f in ('dibujos.png', 'celdas.png')}, 'KB')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego3d/mascotas/cromante'))
