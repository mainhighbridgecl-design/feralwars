"""prueba.py pose salida.jpg escala giro alt dist mx,my,mz fov: una foto rápida en la fragua."""
import sys; from fragua import *
p, sal, e, g, al, di, mi, fv = sys.argv[1:9]; e = float(e); W, H_ = (int(q) for q in (sys.argv[9].split('x') if len(sys.argv) > 9 else (1600, 2240)))
im = foto(int(W*e), int(H_*e), [estudio(), aire(), de_pose(p, float(g))], camara(float(di), tuple(float(q) for q in mi.split(',')), float(al)), float(fv), int(sys.argv[10]) if len(sys.argv) > 10 else 20); Image.fromarray(im).save(sal, quality=92)
