"""pasos.py salida.jpg cols Accion 't,t,t...' giro,alto,dist,x,y,z [json extra] : la misma cámara, varios segundos de la acción (con el muñeco y el viento, si van en el extra)"""
import sys, json, subprocess, os, glob, cv2, numpy as np
sys.path.insert(0, '/tmp/lobo'); import guion as Q
sal, co, an = sys.argv[1], int(sys.argv[2]), sys.argv[3]; T = [float(q) for q in sys.argv[4].split(',')]; c = [float(q) for q in sys.argv[5].split(',')]; ex = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
D = '/tmp/lobo/pa'; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + '/*.jpg')]; t0 = ex.pop('t0', max(0, T[0] - .5)); t0 = round(t0*30)/30; F = [int(round((t - t0)*30)) for t in T]; t1 = t0 + (F[-1] + 1)/30; pr = []; W, H = (int(q) for q in os.environ.get('CHICO', '960x540').split('x'))
for p in range(2):
    if F[p::2]: b = Q.base(salida=D, solo=F[p::2]); b['guion'] = [dict(dict(anim=an, t0=t0, t1=t1, cam=c[:6], corte=1, mezcla=0, fijo=1), **ex)]; json.dump(b, open('/tmp/lobo/a%d.json' % p, 'w')); pr.append(subprocess.Popen(['/tmp/lobo/filma.sh', 'a%d' % p], env=dict(os.environ, RES='1280x720'), stdout=subprocess.PIPE, text=True))
for p in pr: print(p.communicate()[0].strip())
f = (len(T) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, (n, t) in enumerate(zip(F, T)): im = cv2.resize(cv2.imread('%s/g_%04d.jpg' % (D, n)), (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, '%.2f' % t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .65, (255, 255, 255), 2, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(len(T), 'fotos')
