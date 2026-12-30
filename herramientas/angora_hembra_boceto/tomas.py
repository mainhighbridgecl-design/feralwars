"""tomas.py escala [nombres]: las fotos de la lámina de la Angora. Cada una: (modelos, cámara, tamaño, espejo de atrás). Con escala menor que 1 deja además una tira en /tmp/angora_hembra_boceto/tira.jpg."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import comun as CM; F = CM.F
import poses as P, caja as K, cuarto
from prismas import V
S = lambda n: os.path.join(CM.TMP, 'S', n + '.png'); M = lambda n: os.path.join(CM.TMP, 'M', n + '.npz'); os.makedirs(os.path.join(CM.TMP, 'S'), exist_ok=True)
A = os.path.join(CM.HERR, '..', 'arte3d', ''); ESC = CM.G.ESCALA; TONO = 1.0
def hoy(cl):
    """La de vóxeles, la que está hoy en el juego."""
    if not os.path.exists(M('hoy' + cl)): L = [F.de_glb(A + (f'clases/gato_angora__{cl[1:]}_hembra' if cl else 'personajes/gato_angora_hembra') + '/quieto.glb')] + [F.de_glb(A + f'caras/gato_angora_hembra/{n}.glb') for n in ('vestida_ojos_0', 'vestida_boca_0')]; q = [np.concatenate([x[i] for x in L]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(M('hoy' + cl), *q)
    return F.abre(M('hoy' + cl))
def otro(n):
    """El Maine Coon (mastin_tibetano_boceto/arma.py) y el Angora de él, ya en medidas del juego."""
    return F.abre(M(n) if os.path.exists(M(n)) else f'/tmp/mastin_boceto/M/{n}.npz')
def tris(n): return hoy(n[3:]) if n[:3] == 'hoy' else otro(n) if n[:3] in ('gat', 'el_') and n != 'gatita' else P.modelo(n)
C = lambda x, y, dist, fov=26, alt=2, z=0.0: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov)
q = lambda n, g=0, x=0.0, z=0.0, e=1.0, t=TONO, **k: dict(n=n, giro=g, x=(x, 0, z), esc=e, tono=t, **k)
w3, w4, w5, ANCHA = (768, 960), (558, 558), (441, 520), (2304, 860); fe, la, bo = 0, 1, -1
T = dict(
 solo=([q('solo', 6)], C(.05, 1.16, 7.6), w3, fe), solo_e=([q('solo_e', 186)], C(-.20, 1.16, 7.6, 26, 5), w3, fe), solo_r=([q('solo', 2)], C(-.02, 1.86, 4.2, 24, 0), w3, fe),
 cleriga=([q('cleriga', 6)], C(.05, 1.27, 8.0), w3, fe), maga=([q('maga', 2)], C(.0, 1.36, 8.5), w3, la), arquera=([q('arquera', 6)], C(-.10, 1.32, 8.2), w3, bo),
 cleriga_e=([q('cleriga_e', 184)], C(-.16, 1.27, 8.0, 26, 6), w3, fe), maga_e=([q('maga_e', 184)], C(-.16, 1.36, 8.5, 26, 6), w3, la), arquera_e=([q('arquera_e', 184)], C(-.16, 1.32, 8.2, 26, 6), w3, bo),
 renace=([q('renace')], C(.0, 1.56, 9.8), w3, fe), cisnes=([q('cisnes')], C(.0, 1.66, 10.2), w3, la), zampona=([q('zampona', 4)], C(-.74, 1.50, 10.4), w3, bo),
 d_tiara=([q('cleriga', 4)], C(-.02, 2.06, 4.4, 17, 4), w4, fe), d_carrusel=([q('cleriga', 10)], C(-.70, 1.86, 4.2, 17, 2), w4, fe), d_llave=([q('cleriga_e', 184)], C(.0, 1.00, 4.4, 18, 8), w4, fe), d_corpino=([q('cleriga', -4)], C(-.02, 1.08, 4.4, 17, 4), w4, fe),
 d_sombrero=([q('maga', -6)], C(.02, 2.34, 4.6, 17, 4), w4, la), d_clave=([q('maga', 6)], C(-.96, 2.12, 4.8, 17, 2), w4, la), d_tutu=([q('maga', 0)], C(.02, .82, 4.6, 19, 24), w4, la), d_alas=([q('maga_e', 184)], C(.58, 1.08, 4.6, 18, 6), w4, la),
 d_ruisenor=([q('arquera', 30)], C(.02, 2.18, 3.9, 16, 6), w4, bo), d_arpa=([q('arquera', 4)], C(-.52, 1.10, 6.2, 19, 2), w4, bo), d_zampona=([q('arquera_e', 180)], C(.06, 1.08, 4.0, 17, 8), w4, bo), d_zapatillas=([q('cleriga_e', 26)], C(-.02, .16, 3.6, 17, 10), w4, fe),
 secreto=([q('secreto', -4, 1.10, .10)], C(-.40, 1.02, 7.8, 19, 4), ANCHA, fe),
 c_serena=([q('c_serena', 4)], C(.0, 1.88, 3.9, 22, 0), w5, fe), c_contenta=([q('c_contenta', -4)], C(.0, 1.88, 3.9, 22, 0), w5, fe), c_escucha=([q('c_escucha', 4)], C(-.04, 1.88, 3.9, 22, 0), w5, fe), c_suena=([q('c_suena')], C(.0, 1.88, 3.9, 22, 0), w5, fe), c_enojo=([q('c_enojo', 6)], C(.0, 1.88, 3.9, 22, 0), w5, fe),
 hoy=([q('hoy', 14, -4.10, e=ESC*1.172, t=.80), q('cleriga', 4, -2.62, e=ESC), q('hoy_mago', 14, -1.02, e=ESC*1.172, t=.80), q('maga', 2, .52, e=ESC), q('hoy_arquero', 14, 2.28, e=ESC*1.172, t=.80), q('arquera', 6, 3.92, e=ESC)], C(.0, 1.10, 11.6, 16.6), ANCHA, fe),
 pelaje=([q('gato_solo', 14, -4.05, t=1), q('el_solo', 6, -2.42), q('solo', 0, -.98, e=ESC), q('gato_solo', 194, .92, t=1), q('el_solo', 186, 2.62), q('solo_e', 184, 4.10, e=ESC)], C(-.02, 1.16, 11.6, 18.0, 3), ANCHA, fe),
 pareja=([q('gato_vestido', 12, -4.30, t=1), q('el_clerigo', 8, -2.72), q('cleriga', 0, -1.42, e=ESC), q('el_mago', 6, .10), q('maga', -2, 1.40, e=ESC), q('el_arquero', 4, 2.94), q('arquera', 0, 4.24, e=ESC)], C(-.06, 1.20, 11.8, 18.6), ANCHA, fe))
def saca(n, e):
    if n == 'historia': cuarto.toma(e).save(S(n)); return
    mo, cam, (W, H), es = T[n]; ancha = W > 2000; grupo = n in ('hoy', 'pelaje', 'pareja'); c = [dict(t=tris(z['n']), **{k: v for k, v in z.items() if k != 'n'}) for z in mo]; ex = [] if grupo else [f for z in mo for f in ([(F.pon(x, z['giro'], z['esc'], z['x'])) for x in P.extra(z['n'])] if z['n'] in P.EXTRA else [])]
    pu = [] if grupo else [(V(*(np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ p + np.array(z['x']))), *r) for z in mo for a in (math.radians(z['giro']),) for p, *r in P.PUNTOS.get(z['n'], ())]
    im = K.toma(c, cam, round(W*e), round(H*e), espejo=es, l=K.luces(k=1.06, contra=1.05), base=not grupo, radio=5.6 if grupo else 3.2, pared=.42 if n[:2] in ('d_', 'c_') or n == 'solo_r' else .50, mundo_=.62 if n[:2] in ('d_', 'c_') or n == 'solo_r' else .78, abre=5.2 if n[:2] in ('d_', 'c_') or n == 'solo_r' else 3.4, extra=ex, puntos=pu); im.save(S(n))
if __name__ == '__main__':
    import subprocess, time; e = float(sys.argv[1]); N = sys.argv[2:] or [*T, 'historia']
    if len(N) > 8: [subprocess.run([sys.executable, os.path.abspath(__file__), sys.argv[1], *N[i:i + 8]], check=True) for i in range(0, len(N), 8)]          # de a ocho: con todas las posturas en la memoria no alcanza
    else:
        for n in N: t = time.time(); saca(n, e); print(n, round(time.time() - t, 1), flush=True)
    if e < 1:
        from PIL import Image
        x = y = h = 0; o = Image.new('RGB', (1600, 9000))
        for n in N:
            i = Image.open(S(n)).convert('RGB')
            if x + i.width > 1600: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1600, y + h)).save(CM.TMP + '/tira.jpg', quality=90)
