"""una.py salida.jpg seg[,seg...] [cols] : cuadros sueltos de la película a tamaño completo"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/lobo'); import guion as Q
sal = sys.argv[1]; co = int(sys.argv[3]) if len(sys.argv) > 3 else 2; L = []
for q in sys.argv[2].split(','):
    if ':' in q:                                                                                                       # Accion:segundo (o Accion#n:segundo si sale en varias tomas)
        a, t = q.split(':'); a, _, m = a.partition('#'); k = 0; t = float(t)
        for g in Q.G:
            n = Q.cuadros(g['t0'], g['t1'], g.get('vel', 1))
            if g['anim'] == a and g['t0'] - 1e-6 <= t <= g['t1'] + 1e-6: L.append(min(k + n - 1, k + int(round((t - g['t0'])*30/g.get('vel', 1))))); break
            k += n
    else: L.append(int(round(float(q)*30)))
D = '/tmp/lobo/un'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]; pr = []
for i in range(2):
    if L[i::2]: json.dump(Q.base(salida=D, solo=L[i::2]), open(f'/tmp/lobo/u{i}.json', 'w')); pr.append(subprocess.Popen(['/tmp/lobo/filma.sh', f'u{i}'], env=dict(os.environ, RES='1280x720'), stdout=subprocess.PIPE, text=True))
for p in pr: p.communicate()
W, H = (1280, 720) if co <= 2 else (960, 540); f = (len(L) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, n in enumerate(L): im = cv2.imread(f'{D}/g_{n:04d}.jpg'); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA) if W != 1280 else im; cv2.putText(im, '%.1f' % (n/30), (10, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(o.shape)
