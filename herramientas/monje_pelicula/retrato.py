"""retrato.py salida_el salida_ella: el dibujo para elegir personaje, 226x383 con borde oscuro, como los de las demás razas."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/home/user/gatos-vs-perros/herramientas']
from estudio import *; from maine_coon_retrato import hacer
POSE = ('Guardia', .20)
def foto(q):
    """Dos fotos con fondos distintos: de la diferencia sale la transparencia."""
    a = actor(q); T = a.tris(a.pose(*POSE), 'superior', (0, 0, 0), 14); l = ES.luces(k=.95, contra=1.0, cie=.72, bajo=.45); r = []
    for c in (0.0, 1.0): r.append(toma([(T, 1)], dict(giro=0, alt=4, dist=9.0, mira=(0, 1.06, 0), fov=17), 900, 1000, l, velos=[], ss=2, fondo=lambda d, c=c: np.full(d.shape, c, np.float32), puntos=[], centro=(0, 1, 0), radio=2.0, niebla=None, glow=0.0, satura=1.08, contraste=1.05).astype(np.float32))
    al = np.clip(1 - (r[1] - r[0]).mean(-1)/max(1, float((r[1] - r[0]).max())), 0, 1); al[al < .06] = 0; co = np.where(al[..., None] > .02, r[0]/np.maximum(al[..., None], .02), 0).clip(0, 255); return np.dstack([co[..., ::-1], al*255]).astype(np.uint8)
if __name__ == '__main__':
    for q, s in zip(('el', 'ella'), sys.argv[1:3]): f = foto(q); xs = np.where(f[..., 3].max(0) > 8)[0]; co = {'el': (.0, .0), 'ella': (.0, .0)}[q]; w = xs[-1] - xs[0]; f = f[:, int(xs[0] + co[0]*w):int(xs[-1] - co[1]*w)]; g = f'/tmp/evj/retrato_m_{q}.png'; cv2.imwrite(g, f); hacer(g, s); print(s, cv2.imread(s, -1).shape)
