"""fila.py salida giro modelo...: varios lado a lado, para compararlos de un vistazo."""
import sys; import comun as C; F = C.F
a = sys.argv; N = a[3:]; k = len(N); S = 1.62
F.foto([(F.pon(F.abre(C.M(n)), float(a[2]), 1.0, ((i - (k - 1)/2)*S, 0, 0)), 1) for i, n in enumerate(N)], dict(giro=0, alt=5, dist=3.1*k + 2.2, mira=(0, 1.32, 0), fov=26), 470*k, 760, fondo=F.liso('5b6a8c', '39425f'), amb=C.ESTUDIO, radio=.9*k + 1.6).save(a[1], quality=92)
