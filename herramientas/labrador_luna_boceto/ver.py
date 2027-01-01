"""ver.py modelo "giro:alt:dist:x,y,z[:fov]" ... --w= --h= --o= --cols= --ss=: fotos rápidas sobre fondo liso. modelo puede ser a+b: a la izquierda y b a la derecha."""
import sys; from arma import F
a = [q for q in sys.argv[1:] if not q.startswith('--')]; o = {q[2:].split('=')[0]: q.split('=')[1] for q in sys.argv[1:] if q.startswith('--')}; t = F.abre(F.TMP + f'/M/{a[0]}.npz'); I = []
for q in a[1:]: p = q.split(':'); I.append(F.foto([(F.pon(t, float(p[0])), 1)], dict(giro=0, alt=float(p[1]), dist=float(p[2]), mira=[float(x) for x in p[3].split(',')], fov=float(p[4]) if len(p) > 4 else 26), int(o.get('w', 560)), int(o.get('h', 700)), fondo=F.liso(), ss=int(o.get('ss', 2))))
F.tira(I, int(o.get('cols', 3))).save(o.get('o', 'v.jpg'), quality=92)
