"""Escribe los guiones de la película del Mastín tibetano en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd (el mismo que filmó al Maine Coon). Ver LEEME.md."""
import json, os
os.makedirs('/tmp/peli/e', exist_ok=True)
YO = dict(raza='perro_mastin_tibetano', ropa='S')
NIEVE = dict(lugar=[1250, -616], hora=.33, nubes=.30)                                                                  # la meseta nevada del Espinazo del Titán
PRADO = dict(lugar=[2146, 156], hora=.33, nubes=.30); SOL = 112                                                       # al pie de los Picos del Aullido: pasto, para que se vea la nieve. El sol pega bien con la cámara a esos grados
def g(nombre, **k): json.dump({**YO, **dict(nombre=nombre), **k}, open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[t + .03, 'cine', *b, d]] if b else [])
def sesion(nombre, L, bichos, vida=30, **k):
    """Una habilidad detrás de otra, cada una mirando hacia donde la cámara queda con el sol a la espalda. L: (habilidad, cuánto dura, (cámara de, cámara a) contando desde hacia dónde mira él, [(bicho, a qué distancia, a cuántos grados)])."""
    cosas = [[0, 'bicho', b[0], b[1], *b[2:4], {'vida': vida}] for b in bichos]; t = .25; T = {}
    for hab, dur, ca, pone in L:
        cosas += [[t, 'calma'], [t, 'lleva', 0, 0], [t + .001, 'mira', SOL - (ca[0][0] + ca[1][0])/2]] + [[t + .002 + .001*i, 'trae', p[0], p[1], p[2]] for i, p in enumerate(pone)] + [ [t + .02, 'cineR', *ca[0], 0], [t + .05, 'cineR', *ca[1], dur*.9], [t + .18, 'hab', hab]]; T[hab] = round(t + .18, 2); t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return T
atras = lambda g1, g2, d=5.6, a=17, f=46, y=1.05: ([180 + g1, a, d, y, f], [180 + g2, a - 3, d - .5, y, f])
frente = lambda g1, g2, d=5.0, a=8, f=44, y=1.15: ([g1, a, d, y, f], [g2, a, d - .5, y, f])
lado = lambda g1, g2, d=5.6, a=11, f=44, y=1.10: ([g1, a, d, y, f], [g2, a - 2, d - .5, y, f])
PUERTA = [('golpe_de_escudo', 1.50, lado(62, 48, 5.2), [('a', 1.75, 0), ('b', 3.6, 60)]), ('provocar', 2.10, atras(-38, -20, 6.6, 20), [('a', 3.0, 14), ('b', 3.4, -30)]), ('empujon', 1.50, lado(74, 58, 6.0, 14), [('a', 2.1, 12), ('b', 2.4, -22)]),
          ('coraza_de_montana', 2.30, frente(-34, -14, 5.4), [('a', 2.2, 24), ('b', 5.6, -60)]), ('bastion', 3.40, atras(44, 14, 7.0, 20, 48, 1.2), [('a', 3.6, 16), ('b', 3.9, -22)])]
MAZA = [('mazazo', 1.50, lado(58, 44, 5.2), [('a', 1.8, 0), ('b', 4.4, 70)]), ('temblor', 1.80, atras(-42, -24, 6.8, 24), [('a', 2.2, 10), ('b', 2.5, -50)]), ('golpe_sismico', 1.70, lado(98, 82, 7.0, 14, 48), [('a', 2.4, 0), ('b', 4.6, 3)]),
        ('terremoto', 2.20, lado(-52, -34, 7.2, 20, 48), [('a', 2.4, 20), ('b', 3.0, -46)]), ('avalancha', 1.70, lado(118, 84, 7.6, 12, 48), [('a', 6.0, 0), ('b', 7.0, 8)])]
AIRE = [('pelaje_de_nieve', 2.60, frente(24, 2, 5.0), [('a', 5.6, 130), ('b', 6.0, -130)]), ('aullido_helado', 2.10, lado(66, 50, 6.0, 9), [('a', 3.0, 12), ('b', 3.3, -18)]), ('bola_de_nieve', 1.60, lado(80, 70, 7.0, 10, 48), [('a', 5.4, 0), ('b', 6.0, 14)]),
        ('alud', 2.60, atras(-30, -16, 8.2, 18, 50, 1.5), [('a', 4.6, 6), ('b', 5.2, -14)]), ('guardian_del_himalaya', 5.6, ([30, 3, 10.2, 2.45, 48], [8, 2, 9.4, 2.35, 48]), [('a', 4.2, 100), ('b', 4.4, -100)])]
if __name__ == '__main__':
    for n, L, k in (('puerta', PUERTA, dict(semilla=4)), ('maza', MAZA, dict(semilla=5)), ('aire', AIRE, dict(semilla=6))): print(n, sesion(n, L, [('a', 'oso_nieves', 3, 1), ('b', 'cabra_montes', 4, 2)], **{**PRADO, **k}))
