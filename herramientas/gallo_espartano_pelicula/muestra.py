"""muestra.py CADA [desde_seg hasta_seg] : fotos chicas de 1 cada CADA cuadros, en planchas /tmp/gallo/mu_N.jpg con el segundo y la acción"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/gallo'); import guion as Q
C = int(sys.argv[1]); a = float(sys.argv[2]) if len(sys.argv) > 2 else 0; b = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9; D = '/tmp/gallo/mu'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]
L = [n for n in range(0, Q.TOTAL, C) if a*30 <= n < b*30]; pr = []
for i in range(2): json.dump(Q.base(salida=D, solo=L[i::2]), open(f'/tmp/gallo/m{i}.json', 'w')); pr.append(subprocess.Popen(['/tmp/gallo/filma.sh', f'm{i}'], env=dict(os.environ, RES=os.environ.get('RES', '640x360')), stdout=subprocess.PIPE, text=True))
for p in pr: print(p.communicate()[0].strip())
ini = []; k = 0
for g in Q.G: n = Q.cuadros(g['t0'], g['t1'], g.get('vel', 1)); ini.append((k, n, g)); k += n
W, H, CO, FI = 480, 270, 4, 5
for h in range(0, len(L), CO*FI):
    o = np.zeros((FI*H, CO*W, 3), np.uint8)
    for j, n in enumerate(L[h:h + CO*FI]):
        f = f'{D}/g_{n:04d}.jpg'
        if not os.path.exists(f): continue
        im = cv2.resize(cv2.imread(f), (W, H), interpolation=cv2.INTER_AREA); s, _, g = next(q for q in ini[::-1] if q[0] <= n); cv2.putText(im, '%.1fs %s %.2f' % (n/30, g['anim'], g['t0'] + (n - s)/30), (5, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1, cv2.LINE_AA); o[j//CO*H:(j//CO + 1)*H, j % CO*W:(j % CO + 1)*W] = im
    cv2.imwrite(f'/tmp/gallo/mu_{h//(CO*FI)}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(len(L), 'fotos')
