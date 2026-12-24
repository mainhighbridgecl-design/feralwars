"""cuadro.py : lámina de poses. L = [(nombre, texto, acción, segundo, cámara, extras)] -> fotos en /tmp/gallo/po/NN.jpg (RES=900x760)"""
import sys, json, subprocess, os, glob, math, cv2, numpy as np
sys.path.insert(0, '/tmp/gallo'); import guion as Q
def fotos(L, D='/tmp/gallo/po', res='900x760', procesos=2):
    os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]; pr = []; M = []
    for p in range(procesos):
        G, solo, idx, k = [], [], [], 0
        for i in range(p, len(L), procesos):
            an, t, cam, ex = L[i]; t0 = ex.get('t0', max(0.0, t - 3.0) if an not in Q.BUC else 0.0); t0 = round(t0*30)/30; n = max(1, Q.cuadros(t0, t + 1/30)); g = dict(anim=an, t0=t0, t1=t0 + n/30, cam=cam[:6], corte=1, mezcla=0, fijo=1, **{q: v for q, v in ex.items() if q != 't0'}); g.setdefault('forma', ['calma', 'Descanso']); g.setdefault('tropa_t', t0)
            if len(cam) > 6: g['fov'] = cam[6]
            G.append(g); solo.append(k + n - 1); idx.append(i); k += n
        if not G: continue
        b = Q.base(salida=D, solo=solo); b['guion'] = G; b['prefijo'] = 'p%d' % p; json.dump(b, open('/tmp/gallo/po%d.json' % p, 'w')); M += [('%s/p%d_%04d.jpg' % (D, p, s), i) for s, i in zip(solo, idx)]; pr.append(subprocess.Popen(['/tmp/gallo/filma.sh', 'po%d' % p], env=dict(os.environ, RES=res), stdout=subprocess.PIPE, text=True))
    for p in pr: print(p.communicate()[0].strip())
    for a, i in M: os.rename(a, '%s/%02d.jpg' % (D, i))
def plancha(n, sal, co, w, h, rot, D='/tmp/gallo/po'):
    f = (n + co - 1)//co; o = np.zeros((f*h, co*w, 3), np.uint8)
    for i in range(n): im = cv2.resize(cv2.imread('%s/%02d.jpg' % (D, i)), (w, h), interpolation=cv2.INTER_AREA); cv2.putText(im, rot[i], (6, 18), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1, cv2.LINE_AA); o[i//co*h:(i//co + 1)*h, i % co*w:(i % co + 1)*w] = im
    cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 86])
if __name__ == '__main__':
    P = {'Lustrar': (1.0, 1.8, 2.6, 3.4, 4.4), 'Maiz': (1.6, 2.4, 3.0, 3.4, 4.2), 'Escarbar': (.7, 1.2, 1.9, 2.6, 3.2), 'Recluta': (.8, 1.5, 2.3, 3.1, 4.0), 'Siesta': (2.0, 3.5, 4.6, 5.0, 5.6), 'Ejercicio': (.8, 1.4, 2.2, 2.6, 3.3), 'Descansar': (.3, .7, 1.1, 1.5, 1.8), 'Victoria': (.7, 1.2, 2.0, 2.7, 3.3)}
    L = [(a, t, (.10, .04, 7.4, 0, 1.75, .1), {}) for a, T in P.items() for t in T]; fotos(L, res='480x420', procesos=1); plancha(len(L), '/tmp/gallo/po.jpg', 5, 384, 336, ['%s %.1f' % (q[0], q[1]) for q in L])
