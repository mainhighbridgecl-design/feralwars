"""tomas.py escala muestras [nombres]: las fotos de las láminas del Rottweiler, con luz de rayos. python3 tomas.py lista dice cuáles hay.

Los otros perros (para comparar tamaños) se arman con sus propios archivos de boceto; el de hoy sale de arte3d/personajes/perro_rottweiler.
"""
import math, os, sys, time, importlib, pickle
from puerta import *
import fragua as FR, puerta as PU
ROTT, GOLD, MAST, HUSK = 2.2/2.0, 2.1/2.162, 2.3/2.235, 2.05/2.198                                                        # el tamaño propuesto: 2,2 bloques hasta la coronilla
w3, w4, w5, ANCHA = (768, 980), (680, 730), (441, 500), (2304, 900)
def mira(q, g): a = math.radians(g); return (q[0]*math.cos(a) + q[2]*math.sin(a), q[1], -q[0]*math.sin(a) + q[2]*math.cos(a))      # un punto de su cuerpo, después de girarlo
def T1(pose, g, alt, dist, m, fov, wh, **k): return dict(cosas=[(pose, g, (0, 0, 0), 1.0)], cam=(dist, mira(m, g), alt), fov=fov, wh=wh, **k)
LAM = dict(fuego=.70, frente=2.0, luna=1.05); CER = dict(fuego=.80, frente=1.75, luna=1.25)                                 # CER: los detalles, con la pared de fondo en vez del horno
T = dict(
 quieto=T1('quieto', 8, 2, 7.5, (-.02, 1.20, 0), 27, w3), espalda=T1('quieto', 194, 9, 7.5, (0, 1.16, 0), 27, w3), lado=T1('desarmado', -76, 3, 7.5, (0, 1.20, .05), 27, w3),
 cara=T1('desarmado', 12, 0, 3.5, (0, 1.70, .1), 22, w4, gira=46), puerta=T1('desarmado', 10, 2, 2.6, (-.05, 1.13, .30), 20, w4, gira=-44), fuelle=T1('desarmado', 188, 8, 3.6, (0, 1.20, -.25), 22, w4, gira=44), yunque=T1('desarmado', -34, 13, 3.0, (.56, 1.46, .02), 20, w4, gira=-52),
 cuernos=T1('desarmado', 6, 5, 4.25, (.02, 2.12, 0), 22, w4, gira=-46), hacha=dict(cosas=[('yunta', 0, (0, 0, 0), 1.0)], cam=(4.0, (0, .66, 0), 6), fov=23, wh=w4, gira=44), cinto=T1('desarmado', -34, 6, 2.9, (.10, .74, .20), 21, w4, gira=48), lena=T1('desarmado', 152, 8, 2.7, (-.22, .82, -.22), 21, w4, gira=-46), botas=T1('golpea', 160, -6, 3.15, (-.06, .47, -.2), 22, w4, gira=44),
 f_calma=T1('calma', 8, 0, 3.9, (0, 1.74, 0), 22, w5), f_avisa=T1('avisa', 8, 0, 3.9, (0, 1.74, 0), 22, w5), f_rie=T1('rie', 8, 0, 3.9, (0, 1.76, 0), 22, w5), f_duele=T1('duele', 8, 0, 3.9, (0, 1.74, 0), 22, w5), f_rabia=T1('rabia', 6, 0, 3.9, (0, 1.72, 0), 22, w5),
 estados=dict(cosas=[('quieto', 14, (-3.02, 0, 0), 1.0), ('tibio', 0, (-.02, 0, .15), 1.0), ('furia', -8, (3.06, 0, 0), 1.0)], cam=(10.6, (.05, 1.36, 0), 2), fov=20.5, wh=ANCHA, apaga=1),
 rabia=T1('furia', 0, -2, 8.1, (0, 1.36, 0), 31, w3, lz=dict(fuego=.9, frente=1.0, luna=1.2)), golpea=T1('golpea', -40, -5, 7.8, (.02, 1.62, .05), 32, w3, lz=dict(fuego=.9, frente=1.4, luna=1.3)), torbellino=T1('torbellino', -14, 18, 9.2, (0, 1.10, 0), 31, w3, lz=dict(fuego=.8, frente=1.3, luna=1.2)),
 forja=T1('forja', 20, 5, 7.0, (.08, 1.10, .3), 28, w3), solo=T1('solo', 12, 3, 7.0, (0, 1.04, 0), 26, w3), solo_e=T1('solo', 198, 8, 7.0, (0, 1.02, 0), 26, w3),
 otros=dict(cosas=[('golden_retriever:quieto', 14, (-3.42, 0, -.1), GOLD), ('quieto', 6, (-1.02, 0, .1), ROTT), ('mastin_tibetano:quieto', -4, (1.62, 0, -.1), MAST), ('husky_siberiano:quieto', -14, (3.86, 0, -.1), HUSK)], cam=(10.4, (.10, 1.36, 0), 2), fov=20.5, wh=ANCHA),
 hoy=dict(cosas=[('hoy', 16, (-1.35, 0, 0), 1.0), ('quieto', -4, (1.25, 0, 0), 1.0)], cam=(8.6, (0, 1.20, 0), 2), fov=20.5, wh=ANCHA),
 rarezas=dict(cosas=[('be_normal', 10, (-3.72, 0, 0), 1.0), ('quieto', 5, (-1.24, 0, .1), 1.0), ('be_epico', -3, (1.24, 0, .1), 1.0), ('be_legendario', -9, (3.72, 0, 0), 1.0)], cam=(12.0, (-.06, 1.40, 0), 3), fov=20.5, wh=ANCHA))
def carga(p, g, x, k):
    if p == 'hoy':
        sys.path.insert(0, os.path.join(HERR, 'maine_coon_hembra_boceto')); import foto as F
        P = [F.de_glb(TMP + f'/hoy/{n}.glb') for n in ('quieto', 'vestida_ojos_0', 'vestida_boca_0')]; t, c, e = (np.concatenate([q[i] for q in P]) for i in range(3)); k = k*2.0/float(t[:, :, 1].max()); a = math.radians(g); return L.de_colores((t, c**2.2*.95, e), 'Base').corrida(x, np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), k)
    if p == 'yunta': m = Modelo('Yunta', 5); materiales(m); R.pal('superior'); [R.hacha(m, V(-sg*.20, .40, .10*(sg > 0)), uni(V(sg*.40, .92, -.10)), uni(V(sg*.92, -.40, .05)), 1.22, 'H' + 'ID'[sg > 0], 1.0 if sg > 0 else 0.0, int(sg > 0)) for sg in (-1, 1)]; return L.de_mundo(m)
    if ':' in p:
        mo, po = p.split(':'); r = TMP + f'/M/{mo}_{po}.pkl'
        if not os.path.exists(r): c = L.de_mundo(importlib.import_module(mo).construir(po, 0)); pickle.dump((c.T, c.C, c.E, c.M, c.nombres), open(r, 'wb'))
        c = L.Cosas(*pickle.load(open(r, 'rb'))); a = math.radians(g); return c.corrida(x, np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), k)
    return de_pose(p, g, x, k)
def apaga(c): k = (c.T[:, :, 0].min(1) > 2.4) & (c.T[:, :, 2].max(1) < -3.6) & (c.E.sum(1) > .5); c.E[k] = 0; c.C[k] = .02          # las ventanas del pueblo, cuando quedan justo detrás de alguien
def toma(n, e=1.0, ms=48):
    t0 = time.time()
    if n == 'secreto': im = FR.foto(int(2304*e), int(900*e), [PU.estudio(), PU.copos(), de_pose('duerme', 0, (PU.PX, .0, .02))], camara(8.0, (-.15, 1.26, 0), 3), 21.4, ms, lz=PU.luces_noche(), amb=PU.ambiente_noche(), extra=PU.vapor())
    elif n == 'poster': im = FR.foto(int(1600*e), int(2240*e), [FR.estudio(), aire(200), de_pose('heroe', 6)], camara(6.9, (-.02, 1.50, 0), -4), 34, ms, lz=luces(1.0, 1.15, 1.2, 1.2), extra=L.nubes([(V(-1.9, .5, -1.2), .9, '3a2a26', .35), (V(1.8, .6, -1.0), .9, '3a2a26', .35), (V(-1.3, .25, .9), .6, '4a322a', .22), (V(1.4, .25, .8), .6, '4a322a', .22)]))
    else:
        q = T[n]; d, m, alt = q['cam']; gi = q.get('gira', 0); a = math.radians(gi); RG = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); ES = FR.estudio(); 'apaga' in q and apaga(ES); im = FR.foto(int(q['wh'][0]*e), int(q['wh'][1]*e), [ES.corrida(R=RG), aire(110, 6, z=(-2.0, -.55)) if d < 5 else aire(110, 6)] + [carga(*c) for c in q['cosas']], camara(d, m, alt), q['fov'], ms, lz=luces(gira=gi, **{**(CER if gi else LAM), **q.get('lz', {})}), amb=ambiente(1.7), lente=.018 if d < 5 else 0, enfoque=d - .25)
    r = TMP + f'/S/{n}.png'; Image.fromarray(im).save(r); print(n, im.shape[1], 'x', im.shape[0], round(time.time() - t0, 1), 's', flush=True); return r
if __name__ == '__main__':
    if sys.argv[1] == 'lista': print(*T, 'secreto', 'poster')
    else: [toma(n, float(sys.argv[1]), int(sys.argv[2])) for n in (sys.argv[3:] or [*T, 'secreto', 'poster'])]
