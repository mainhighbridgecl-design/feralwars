"""par.py modelo salida [giro]: el Angora al lado del Maine Coon del juego, a escala de verdad (2,0 bloques contra 2,3)."""
import sys; import comun as C; F = C.F
a = sys.argv; g = float(a[3]) if len(a) > 3 else 0; mc = F.abre('/tmp/mastin_boceto/M/' + (a[4] if len(a) > 4 else 'gato_solo') + '.npz')
F.foto([(F.pon(F.abre(C.M(a[1])), g + 8, C.ESC, (.78, 0, 0)), 1), (F.pon(mc, g - 8, 1.0, (-.78, 0, 0)), 1)], dict(giro=0, alt=5, dist=8.4, mira=(0, 1.16, 0), fov=22), 1200, 900, fondo=F.liso('5b6a8c', '39425f'), amb=C.ESTUDIO).save(a[2], quality=92)
