"""camaras.py salida.jpg cols Accion t 'giro,alto,dist,x,y,z[,fov]' ... [-- '{"alto":...}'] : la misma pose con varias cámaras"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/gallo'); import guion as Q
A = sys.argv[1:]; ex = {}
if '--' in A: ex = json.loads(A[A.index('--') + 1]); A = A[:A.index('--')]
sal, co, an, t = A[0], int(A[1]), A[2], float(A[3]); C = [[float(z) for z in q.split(',')] for q in A[4:]]; D = '/tmp/gallo/ca'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]
b = Q.base(salida=D); b['guion'] = [dict(dict(anim=an, t0=t, t1=t + 1/30, cam=c[:6], corte=1, forma=['calma', 'Descanso'], mezcla=0), **({'fov': c[6]} if len(c) > 6 else {}), **ex) for c in C]
json.dump(b, open('/tmp/gallo/c0.json', 'w')); print(subprocess.run(['/tmp/gallo/filma.sh', 'c0'], env=dict(os.environ, RES='1280x720'), capture_output=True, text=True).stdout.strip())
F = sorted(glob.glob(D + '/*.jpg')); W, H = 960, 540; f = (len(F) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, q in enumerate(F): im = cv2.resize(cv2.imread(q), (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, A[4 + j], (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(len(F))
