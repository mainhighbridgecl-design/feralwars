"""vuelta.py salida.mp4 [cuadros]: el boceto dando una vuelta completa en la nieve, para mirarlo por todos lados. Con [cuadros] dibuja solo esos, para probar."""
import os, subprocess, sys; os.environ['OMP_NUM_THREADS'] = '1'
from tomas import *
from PIL import Image
W, H, FPS, SEG = 960, 1200, 30, 7.6; N = int(FPS*SEG)
def nieve(t, n=300):
    """Los copos caen y se los lleva el viento; al salir por un lado entran por el otro."""
    az = np.random.default_rng(3); a, b = np.array([-3.6, .05, -3.2]), np.array([3.6, 4.4, 2.0]); p = a + (np.array(az.random((n, 3))) * (b - a) + np.array([-.75, -.62, -.18])*t*az.uniform(.8, 1.25, (n, 1))) % (b - a); r = az.uniform(.006, .015, n); v = np.array([-.75, -.62, -.18])/1.0; v /= np.linalg.norm(v); s = np.cross(v, [0, 0, 1.0]); s /= np.linalg.norm(s); u = np.cross(s, v); T = []
    for q, k in zip(p, r):
        for i in range(4): x0, x1 = (s, u, -s, -u)[i], (s, u, -s, -u)[(i + 1) % 4]; T += [(q + v*k*1.9, q + x0*k, q + x1*k), (q - v*k*1.9, q + x1*k, q + x0*k)]
    T = np.array(T, np.float32); return T, np.full((len(T), 3), .30, np.float32), np.full((len(T), 3), .70, np.float32), np.zeros(len(T), np.float32)
_m = {}
def cuadro(i):
    if not _m: _m['f'] = K.fondo(False, casa=None, pies=True); _m['h'] = F.abre(F.TMP + '/M/quieto.npz'); _m['l'] = np.load(F.TMP + '/M/quieto_luz.npz')['luz']; _m['c'] = K.cielo(False); _m['L'] = K.luces(False, clave=-36, el=40)
    u = i/N; g = 14 + 360*(u - .035*math.sin(4*math.pi*u)); o = gira(_m['l'], g); im = F.foto([(_m['f'], 0), (nieve(i/FPS), 0), (F.pon(_m['h'], g), 1)], dict(giro=0, alt=5, dist=8.2, mira=(0, 1.30, 0), fov=25), W, H, _m['L'], ss=2, fondo=_m['c'], abre=2.0, centro=(0, 1.2, 0), radio=3.2, S=2200, niebla=('bfdcf5', 9.0, 40.0, .50), glow=.55, satura=1.08, contraste=1.06, puntos=[(o, 'ffa54a', 1.5, .95, True)]); return np.asarray(im).tobytes()
if __name__ == '__main__':
    if len(sys.argv) > 2:
        import time; t = time.time(); F.tira([Image.frombytes('RGB', (W, H), cuadro(int(i))) for i in sys.argv[2].split(',')], 4).save(sys.argv[1], quality=90); print(round(time.time() - t, 1)); sys.exit()
    t = sys.argv[1] + '.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', t], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(2) as ex: [p.stdin.write(b) for b in ex.map(cuadro, range(N), chunksize=4)]
    p.stdin.close(); assert p.wait() == 0; os.replace(t, sys.argv[1]); print('listo')
