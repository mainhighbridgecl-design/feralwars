"""trozo.py salida.jpg cols Accion[,Accion] paso [desde hasta] : solo las tomas de esas acciones (para un glb con pocos clips: GALLO=...), una foto cada `paso` segundos"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/gallo'); import guion as Q
sal, co, an, pa = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','), float(sys.argv[4]); G = [g for g in Q.G if g['anim'] in an]; Q.G[:] = G; TOT = sum(Q.cuadros(g['t0'], g['t1'], g.get('vel', 1)) for g in G); a = float(sys.argv[5]) if len(sys.argv) > 5 else 0; b = float(sys.argv[6]) if len(sys.argv) > 6 else 1e9; L = [n for n in range(0, TOT) if n % int(round(pa*30)) == 0 and a*30 <= n < b*30]
D = '/tmp/gallo/tz'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]; pr = []
for i in range(2):
    if L[i::2]: json.dump(Q.base(salida=D, solo=L[i::2]), open(f'/tmp/gallo/z{i}.json', 'w')); pr.append(subprocess.Popen(['/tmp/gallo/filma.sh', f'z{i}'], env=dict(os.environ, RES='1280x720'), stdout=subprocess.PIPE, text=True))
for p in pr: print(p.communicate()[0].strip())
W, H = 960, 540; f = (len(L) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, n in enumerate(L): im = cv2.resize(cv2.imread(f'{D}/g_{n:04d}.jpg'), (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, '%.2f' % (n/30), (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(len(L), TOT/30)
