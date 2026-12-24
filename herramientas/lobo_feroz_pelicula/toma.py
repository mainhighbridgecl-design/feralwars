"""toma.py salida.jpg cols Accion t,t,t : cuadros sueltos tal como salen en la película (solo las tomas de esa acción: sirve con un glb de pocos clips, LOBO=...)"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/lobo'); import guion as Q
sal, co, an = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','); T = [float(q) for q in sys.argv[4].split(',')]; G = [g for g in Q.G if g['anim'] in an]; Q.G[:] = G; L = []
for t in T:
    k = 0
    for g in G:
        n = Q.cuadros(g['t0'], g['t1'])
        if g['t0'] - 1e-6 <= t < g['t1'] - 1e-6: L.append(k + min(n - 1, int(round((t - g['t0'])*30)))); break
        k += n
D = '/tmp/lobo/to'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]; pr = []; U = sorted(set(L))
for i in range(2):
    if U[i::2]: json.dump(Q.base(salida=D, solo=U[i::2]), open(f'/tmp/lobo/t{i}.json', 'w')); pr.append(subprocess.Popen(['/tmp/lobo/filma.sh', f't{i}'], env=dict(os.environ, RES='1280x720'), stdout=subprocess.PIPE, text=True))
for p in pr: print(p.communicate()[0].strip())
W, H = (int(q) for q in os.environ.get('CHICO', '1280x720').split('x')); f = (len(L) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, (n, t) in enumerate(zip(L, T)): im = cv2.resize(cv2.imread(f'{D}/g_{n:04d}.jpg'), (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, '%.2f' % t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 2, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(len(L))
