"""El dibujo del Maine Coon para la pantalla de elegir personaje, con el mismo tamaño y borde oscuro que los de las demás razas.
  RETRATO=/tmp/grande.png <godot> ... res://pruebas/maine_coon.tscn ; python3 herramientas/maine_coon_retrato.py /tmp/grande.png"""
import os, sys
import cv2, numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, M = 226, 383, 6


def hacer(ruta, sale):
    a = cv2.imread(ruta, -1)
    al = a[..., 3]
    ys, xs = np.where(al > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = a.shape[:2]
    e = min((W - 2 * M) / w, (H - 2 * M) / h)
    p = a.astype(np.float32)
    p[..., :3] *= p[..., 3:] / 255.0                        # con el color multiplicado por la transparencia, el borde no se ensucia
    p = cv2.resize(p, (round(w * e) * 2, round(h * e) * 2), interpolation=cv2.INTER_AREA)
    L = np.zeros((H * 2, W * 2, 4), np.float32)
    y, x = (H * 2 - M * 2 - p.shape[0]), (W * 2 - p.shape[1]) // 2
    L[y:y + p.shape[0], x:x + p.shape[1]] = p
    borde = cv2.dilate(L[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    borde = cv2.GaussianBlur(borde, (3, 3), 0)
    tinta = np.array([38, 28, 30], np.float32)
    f = L[..., 3:] / 255.0
    ab = np.maximum(borde[..., None] / 255.0, f)
    color = L[..., :3] + tinta * (ab - f)
    o = np.concatenate([color, ab * 255.0], 2)
    o = cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA)
    o[..., :3] = np.where(o[..., 3:] > 1, o[..., :3] * 255.0 / np.maximum(o[..., 3:], 1), 0)
    cv2.imwrite(sale, np.clip(o, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    hacer(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'arte3d/vivos/gato_maine_coon/retrato.png'))
