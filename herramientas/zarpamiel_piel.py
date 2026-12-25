"""El pelo de Zarpamiel y las escamas de Bufanda. Uso: python3 herramientas/zarpamiel_piel.py [carpeta]
  pelo.png  R: hebras (raíz oscura, punta clara) · G: un número al azar por hebra (bordes desparejos, miel que sube hebra por hebra) · B: mechones anchos · A: escamas
El pelo corre hacia la derecha (de la nariz a la cola). Se repite sin que se note la unión. Un cuadro entero = medio bloque del mundo."""
import math, os, sys
import numpy as np, cv2, cairocffi as ca
N, S = 1024, 2

def campo(x, y): return .16*math.sin(2*math.pi*(y*2 + .3*math.sin(2*math.pi*x))) + .10*math.sin(2*math.pi*(x*1 + y*3) + 1.3) + .06*math.sin(2*math.pi*(x*3 - y*2) + 4)          # hacia dónde se tuerce

def hebras(n, largo, ancho, semilla, claro):
    im = ca.ImageSurface(ca.FORMAT_RGB24, N*S, N*S); c = ca.Context(im); c.scale(N*S, N*S); c.set_source_rgb(.20, .5, 0); c.paint(); r = np.random.RandomState(semilla)
    for i in range(n):
        x, y, L, w = r.uniform(), r.uniform(), r.uniform(*largo), r.uniform(*ancho)/N; b = r.uniform(*claro); g = r.uniform(); P = []; px, py, a0 = x, y, r.uniform(-.10, .10); K = 7
        for k in range(K + 1): P.append((px, py)); a = a0 + campo(px % 1, py % 1) + .10*math.sin(k + i); px += math.cos(a)*L/K; py += math.sin(a)*L/K
        A = [(p[0], p[1] - w*f) for p, f in zip(P, (.35, .8, 1, 1, .9, .7, .42, 0))]; B = [(p[0], p[1] + w*f) for p, f in zip(P, (.35, .8, 1, 1, .9, .7, .42, 0))][::-1]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if min(p[0] for p in P) + dx > 1 or max(p[0] for p in P) + dx < 0 or min(p[1] for p in P) + dy > 1.01 or max(p[1] for p in P) + dy < -.01: continue
                q = ca.LinearGradient(P[0][0] + dx, P[0][1] + dy, P[-1][0] + dx, P[-1][1] + dy); q.add_color_stop_rgb(0, b*.28, g, 0); q.add_color_stop_rgb(.45, b*.66, g, 0); q.add_color_stop_rgb(1, min(1, b*1.12), g, 0); c.set_source(q)
                for j, p in enumerate(A + B): (c.line_to if j else c.move_to)(p[0] + dx, p[1] + dy)
                c.close_path(); c.fill()
    a = np.frombuffer(bytes(im.get_data()), np.uint8).reshape(N*S, N*S, 4); a = cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255; return a[..., 2], a[..., 1]

def escamas(nx=30, ny=46):
    """Rombos redondeados en filas corridas, como tejas."""
    from scipy.spatial import cKDTree
    P = np.array([((i + (.5 if j % 2 else 0))/nx, j/ny) for j in range(ny) for i in range(nx)]); k = np.array((1.0, nx/ny*1.62)); Q = np.concatenate([P + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])*k
    y, x = np.mgrid[0:N, 0:N]; d, _ = cKDTree(Q).query(np.stack([(x.ravel() + .5)/N, (y.ravel() + .5)/N], 1)*k, k=2, workers=2); b = (d[:, 1] - d[:, 0])*nx; return (np.clip(b/.42, 0, 1)**.6*(1 - .30*np.clip(d[:, 0]*nx/.6, 0, 1)**2)).reshape(N, N).astype(np.float32)

def main(sal):
    os.makedirs(sal, exist_ok=True); r, g = hebras(21000, (.10, .24), (1.5, 3.3), 3, (.45, 1.0)); m, _ = hebras(900, (.26, .50), (9, 17), 8, (.35, 1.0)); m = cv2.GaussianBlur(np.tile(m, (3, 3)), (0, 0), 3)[N:2*N, N:2*N]
    D = np.stack([m, g, r, escamas()], 2); cv2.imwrite(sal + '/pelo.png', (np.clip(D, 0, 1)*255 + .5).astype(np.uint8)); print(os.path.getsize(sal + '/pelo.png')//1024, 'KB')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego3d/mascotas/zarpamiel'))
