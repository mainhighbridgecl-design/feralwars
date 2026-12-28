"""ver.py modelo "giro:alt:dist:x,y,z[:fov]" ... --w= --h= --o= --cols=   (modelo: de M2; con ruta entera, cualquiera)"""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(A), 'esfinge_boceto')]
import foto as F
a = [q for q in sys.argv[1:] if not q.startswith('--')]; o = {q[2:].split('=')[0]: q.split('=')[1] for q in sys.argv[1:] if q.startswith('--')}; t = F.abre(a[0] if a[0].startswith('/') else F.TMP + f'/M2/{a[0]}.npz'); I = []
for q in a[1:]: p = q.split(':'); I.append(F.foto([(F.pon(t, float(p[0])), 1)], dict(giro=0, alt=float(p[1]), dist=float(p[2]), mira=[float(x) for x in p[3].split(',')], fov=float(p[4]) if len(p) > 4 else 26), int(o.get('w', 600)), int(o.get('h', 750)), fondo=F.liso()))
F.tira(I, int(o.get('cols', 3))).save(o.get('o', 'v.jpg'), quality=92)
