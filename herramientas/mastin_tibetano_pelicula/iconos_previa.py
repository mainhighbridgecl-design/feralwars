"""Los dibujos de los botones para el video del Chamán nuevo (monta_previa.py), sin fondo, en /tmp/peli/ico: los animales y el tótem con sus tres caras."""
import os, sys
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), '/tmp/mastin']
import vista_rapida as VR, chaman_animales as CA
from choques import Choques
SAL = '/tmp/peli/ico'; os.makedirs(SAL, exist_ok=True)
def arma(m, caras=None):
    ch = Choques.__new__(Choques); ch.m = m; NN = list(m.orden); ch.caras = caras or {n: m.piezas[n]['caras'] for n in NN}; ch.B, ch.Q, ch.te = {}, {}, {}; ch.pv = {n: np.asarray(m.piezas[n]['pivote'], float) for n in NN}; ch.pa = {n: m.piezas[n]['padre'] for n in NN}; ch.vis = [n for n in NN if ch.caras.get(n)]; return ch, VR.triangulos(ch)
def foto(ch, D, pose, g, el, dist, cy, al, tam=420):
    """Dos veces, sobre negro y sobre blanco: de la diferencia sale lo transparente."""
    a, b = (VR.pinta(ch, D, *ch.mundo(pose), g, el, tam=tam, dist=dist, centro=cy, alto=al, fondo=(f, f, f)).astype(np.float32) for f in (0.0, 1.0)); alfa = 1 - np.clip((b - a).mean(2)/np.maximum(1, (b - a).max()), 0, 1); c = np.where(alfa[..., None] > .02, a/np.maximum(alfa[..., None], .02), 0); return np.dstack([np.clip(c, 0, 255), alfa*255]).astype(np.uint8)
def recorta(im, aire=.04):
    y, x = np.where(im[..., 3] > 40); y0, y1, x0, x1 = y.min(), y.max(), x.min(), x.max(); L = int(max(y1 - y0, x1 - x0)*(1 + 2*aire)); cy, cx = (y0 + y1)//2, (x0 + x1)//2; o = np.zeros((L, L, 4), np.uint8); sy, sx = max(0, cy - L//2), max(0, cx - L//2); q = im[sy:sy + L, sx:sx + L]; oy, ox = max(0, L//2 - cy), max(0, L//2 - cx); o[oy:oy + q.shape[0], ox:ox + q.shape[1]] = q[:L - oy, :L - ox]; return cv2.resize(o, (240, 240), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    for n, clip, t, g, el, dist, cy, al in (('aguila', 'Vuela_loop', .12, 28, 24, 11, 0, 4.4), ('yak', 'Corre_loop', .47, 32, 10, 8, 1.0, 3.6), ('zorro', 'Corre_loop', .12, 62, 12, 8, .7, 3.4), ('ballena', 'Salta', .35, 72, 8, 12, 0, 6.4)):
        m = CA.ANIMALES[n](); ch, D = arma(m); cv2.imwrite(f'{SAL}/{n}.png', recorta(foto(ch, D, next(c for c in m.clips if c[0] == clip)[2](t), g, el, dist, cy, al)))
    import json, cla, mastin_tibetano_vivo as G
    from prismas import Modelo, uni
    m, Q = cla.arma('chaman'); h = json.load(open(os.path.join(AQUI, '..', '..', 'arte3d/vivos/perro_mastin_tibetano/clase_chaman.json')))['hojas'][0]; e = uni(np.array(h['eje'], float)); f = np.array(h['filo'], float); f = uni(f - e*np.dot(f, e)); B = np.array([np.cross(e, f), e, f]); O = np.asarray(m.piezas['Mandoble']['pivote'], float)
    q = Modelo('t', 1); q.mats = m.mats; q.pieza('T', (0, 0, 0)); q.piezas['T']['caras'] = [[(p - O) @ B.T, B @ n, c, mt] for k in m.orden for p, n, c, mt in m.piezas[k]['caras'] if G.ranura_de(mt) == 'arma_chaman']       # parado y de frente
    P = np.concatenate([x[0] for x in q.piezas['T']['caras']]); print('tótem', P.min(0).round(2), P.max(0).round(2)); ch, D = arma(q); im = foto(ch, D, {}, 0, 3, 9, .55, 1.75, 900); cv2.imwrite(f'{SAL}/totem_entero.png', im); cv2.imwrite(f'{SAL}/totem.png', recorta(im))
