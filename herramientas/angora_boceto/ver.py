"""ver.py modelo "giro:alt:dist:x,y,z[:fov]" ... --w= --h= --o= --cols= --f1= --f2=   fotos rápidas de estudio, para corregir. modelo: el que haya guardado arma.py."""
import sys; import comun as C; F = C.F
a = [q for q in sys.argv[1:] if not q.startswith('--')]; o = {q[2:].split('=')[0]: q.split('=')[1] for q in sys.argv[1:] if q.startswith('--')}; t = F.abre(C.M(a[0])); I = []
for q in a[1:]: p = q.split(':'); I.append(F.foto([(F.pon(t, float(p[0])), 1)], dict(giro=0, alt=float(p[1]), dist=float(p[2]), mira=[float(x) for x in p[3].split(',')], fov=float(p[4]) if len(p) > 4 else 26), int(o.get('w', 600)), int(o.get('h', 750)), fondo=F.liso(o.get('f1', '5b6a8c'), o.get('f2', '39425f')), amb=C.ESTUDIO))
F.tira(I, int(o.get('cols', 3))).save(o.get('o', 'v.jpg'), quality=92)
