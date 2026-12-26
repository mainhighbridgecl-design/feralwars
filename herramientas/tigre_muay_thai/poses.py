"""Las posturas de Ocho. Cada una: postura del esqueleto, cola, viento, gesto de la cara y qué rayas se encienden."""
from tigre_cuerpo import *
g_ = lambda p, a=(-.25, .55, -.80), d=(-.10, .84, .53), c=1.0, w='T', polo=(.55, -.85, .20), pu=.6: mano(p, a, d, c, w, polo, pu)
GD = g_((.165, 1.560, .250)); GI = espejo(g_((.150, 1.560, .385), d=(-.10, .80, .60), polo=(.60, -.80, .25)))
PD = g_((.330, 1.300, .430), (-.35, .50, -.79), (-.18, .84, .51), polo=(.75, -.70, .0)); PI = espejo(g_((.300, 1.310, .520), (-.35, .50, -.79), (-.14, .82, .55), polo=(.75, -.66, .0)))          # guardia de mob: los puños a los lados del hocico, que se vea la cara
FIERO = dict(abre=.66, abajo=.44, inclina=17, ceno=17, pupila=.85); RUGE = dict(abre=.80, abajo=.52, inclina=20, ceno=22, pupila=.62, boca=30, alza=-.02, sube=.25); APRIETA = dict(abre=.58, abajo=.56, inclina=20, ceno=20, pupila=.7, boca=9)
def cola_(*P): return [np.asarray(q, float) for q in P]
POSES = dict(
 guardia=dict(p=con(cadera=(0, -.060, 0), giro=(3, 26, 0), torso=(9, -6, 0), cabeza=(5, 0, 0), manoD=GD, manoI=GI, pieD=pie(.06, 0, -.19, 16, 32), pieI=pie(-.02, 0, .20, 0, -6)), g=FIERO),
 # con la rodilla de adelante arriba, marcando el ritmo
 ritmo=dict(p=con(cadera=(.045, -.010, -.02), giro=(-2, 24, 3), torso=(12, -6, -4), cabeza=(5, 2, 0), manoD=g_((.180, 1.545, .270)), manoI=espejo(g_((.150, 1.590, .400), d=(-.10, .82, .56), polo=(.72, -.66, .25))), pieD=pie(.03, 0, -.10, 12, 34), pieI=pie(-.02, .36, .24, 0, -4, 34, 0, 0)), g=FIERO, viento=(.10, .02, -.15)),
 rodilla=dict(p=con(raiz=(0, .52, 0), giro=(-16, -24, 5), torso=(16, 40, -6), cabeza=(6, 10, 0), manoD=g_((.52, 1.02, -.20), (.10, .55, .80), (.42, -.72, -.45), polo=(.6, -.1, -1)), manoI=espejo(g_((.155, 1.585, .330), polo=(.75, -.6, .2))), pieD=pie(-.013, .63, .27, 0, -4, 50, 0, 1), pieI=pie(.03, .12, -.37, 0, 6, 64, 0, 1)), g=RUGE, viento=(.12, .25, -.95), luz=('rodillaD',), cola=((-.05, 1.42, -.25), (.10, 1.24, -.52), (.42, 1.22, -.70), (.70, 1.48, -.66), (.66, 1.80, -.48), (.40, 1.98, -.42))),
 gancho=dict(p=con(raiz=(0, .34, 0), giro=(-8, -16, 6), torso=(-10, -22, 12), cabeza=(-16, 4, 0), manoD=g_((.235, 2.02, .080), (1, 0, .1), (-.05, 1, .05), polo=(.9, -.2, .5)), manoI=espejo(g_((.40, 1.13, .02), (.2, .9, .3), (-.1, -.35, .93), polo=(.7, -.2, -1))), pieD=pie(.01, .42, .16, 0, -4, 44, 0, 1), pieI=pie(.01, .02, -.12, 0, 6, 64, 0, 1)), g=RUGE, viento=(0, -.75, -.10), luz=('punoD', 'codoD'), cola=((0, 1.10, -.22), (.16, .86, -.36), (.44, .72, -.34), (.62, .92, -.20), (.56, 1.18, -.10), (.42, 1.34, -.12))),
 alta=dict(p=con(cadera=(-.02, -.115, .09), giro=(6, -40, 0), torso=(6, -30, 0), cabeza=(3, -4, 0), manoD=g_((.07, 1.40, .80), (-1, .05, 0), (-.02, .02, 1), w='R', polo=(.8, -.5, 0)), manoI=espejo(g_((.150, 1.560, .260))), pieD=pie(.07, 0, -.36, 46, 26), pieI=pie(-.03, 0, .30, 0, 4)), g=APRIETA, viento=(0, .05, -.55), luz=('punoD',)),
 rasante=dict(p=con(cadera=(-.02, -.395, .10), giro=(20, -30, 0), torso=(26, -30, -10), cabeza=(-6, -4, 0), manoD=g_((.13, .26, .78), (-.95, .10, .1), (.05, -.42, .90), .42, 'R', (1, .3, -.2), .4), manoI=espejo(g_((.165, 1.560, .250))), pieD=pie(.14, 0, -.60, 64, 26), pieI=pie(-.13, 0, .40, 0, -8)), g=APRIETA, viento=(0, .15, -.45), luz=('punoD', 'codoD')),
 zarpazo=dict(p=con(cadera=(0, -.170, .10), giro=(8, -14, 0), torso=(8, -10, 0), cabeza=(4, 0, 0), manoD=g_((.10, 1.500, .640), (-1, -.22, 0), (-.24, .86, .42), .40, 'R', (1, -.3, -.2), .3), manoI=espejo(g_((.12, 1.160, .620), (1, -.30, 0), (-.28, -.70, .60), .40, 'R', (1, -.1, -.4), .3)), pieD=pie(.16, 0, -.30, 24, 30), pieI=pie(-.13, 0, .28, 0, -12)), g=RUGE, viento=(0, .12, -.60), luz=('punoD', 'punoI')),
 patada=dict(p=con(cadera=(-.02, -.005, 0), giro=(8, -84, 30), torso=(4, 36, 4), cabeza=(0, -6, 12), manoD=g_((.50, .98, -.16), (.10, .55, .80), (.40, -.78, -.40), polo=(.6, -.1, -1)), manoI=espejo(g_((.150, 1.570, .300))), pieD=pie(-.09, 1.40, .76, 0, -84, 58), pieI=pie(.06, 0, .02, 34, 96)), g=APRIETA, viento=(.35, .05, -.25), luz=('canillaD', 'rodillaD')),
 acuerda=dict(p=con(cadera=(.05, -.030, 0), giro=(0, 12, 4), torso=(-4, 4, -8), cabeza=(-8, 6, 11), manoD=g_((.07, 1.075, .235), (0, .95, .2), (-.95, .10, -.12), .30, polo=(1, -.2, -.3)), manoI=espejo(g_((.250, 1.610, .245), (-.55, .20, .75), (-.55, .72, -.42), .55, 'C', (.9, -.7, .1), .2)), pieD=pie(.05, 0, -.05, 0, 24), pieI=pie(-.05, 0, .14, 0, -20)), g=dict(feliz=True, inclina=-4, ceno=-14, alza=.12, boca=24, sube=.35)),
 ocho=dict(p=con(cadera=(0, -.150, 0), giro=(4, 0, 0), torso=(-8, 0, 0), cabeza=(-8, 0, 0), manoD=g_((.520, 1.660, .130), (-.35, 0, -.95), (.16, .97, .14), polo=(1, -1, -.1)), manoI=espejo(g_((.520, 1.660, .130), (-.35, 0, -.95), (.16, .97, .14), polo=(1, -1, -.1))), pieD=pie(.22, 0, -.05, 0, 34), pieI=pie(-.22, 0, .05, 0, -34)), g=RUGE, viento=(0, .90, -.10), luz=('todo',), cola=((0, 1.0, -.26), (-.14, .90, -.48), (-.50, .92, -.52), (-.80, 1.20, -.42), (-.78, 1.60, -.34), (-.56, 1.84, -.34))),
)
RP = float((np.linalg.norm(K['Canilla' + 'D'] - K['MusloD']) + np.linalg.norm(K['PieD'] - K['CanillaD']))/(np.linalg.norm(K0['CanillaD'] - K0['MusloD']) + np.linalg.norm(K0['PieD'] - K0['CanillaD']))); RB = 1.08
def fuera_de_la_cara(q, borde=.105):
    """Empuja una muñeca que quedó metida en la cabeza."""
    c, r = HC + V(0, -.02, .075), V(.285, .30, .335) + borde; v = (np.asarray(q, float) - c)/r; g = float(np.linalg.norm(v)); return q if g >= 1 else c + v/max(g, 1e-6)*r
def adapta(p):
    """Una postura pensada en las medidas de antes, llevada a las de mob."""
    p = {k: np.array(v, float) for k, v in p.items()}; p['cadera'] = p['cadera']*V(1, RP, 1)
    for l in 'DI':
        q = p['pie' + l]; K0P, KP, K0M, KM = K0['Pie' + l], K['Pie' + l], K0['Muslo' + l], K['Muslo' + l]
        if q[7] > .5 or q[1] > .02: q[:3] = KM + (K0P + q[:3] - K0M)*RP - KP
        else: q[0] *= 1.10; q[2] *= .94
        q = p['mano' + l]; w = q[10:13]
        if w[1] > .5: q[:3] = HC + (q[:3] - HC0)*(HU/HU0)
        else: q[:3] = K['Brazo' + l] + (q[:3] - K0['Brazo' + l])*RB
        if w[2] < .5: q[:3] = fuera_de_la_cara(q[:3])
    return p
ORIG = {n_: d_['p'] for n_, d_ in POSES.items()}          # en las medidas de antes, para sacar variantes
for n_, d_ in POSES.items(): d_['p'] = adapta(d_['p'])
for n_ in ('guardia', 'ritmo'): POSES[n_]['p'] = con(POSES[n_]['p'], manoD=PD, manoI=PI)
for n_ in ('rodilla', 'alta', 'rasante', 'patada'): POSES[n_]['p'] = con(POSES[n_]['p'], manoI=PI)
def figura(n, **k):
    d = dict(POSES[n]); d.update(k); return Figura(d['p'], luz=d.get('luz', ()), gesto=d.get('g'), cola=d.get('cola'), viento=d.get('viento', (0, 0, 0)), sin=d.get('sin', ()))
if __name__ == '__main__':
    import cv2, sys, time
    from ver import *
    L = sys.argv[2].split(',') if len(sys.argv) > 2 else list(POSES); giros = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [-30]; J = []; t = time.time()
    for n in L:
        f = figura(n); guarda(f'/tmp/p_{n}.npz', f.listas()); c = f.H.pos['Torso']*V(1, 1, 1)
        for i, g in enumerate(giros): J.append(trabajo(f'/tmp/p_{n}.npz', f'/tmp/p_{n}_{i}.png', 400, 520, cam(g, 4, 5.4, (c[0], c[1] + .05, c[2] + .05), 27), muestras=12))
    print('armar', round(time.time() - t, 1)); dibuja(J); print('todo', round(time.time() - t, 1)); I = [cv2.imread(j['salida']) for j in J]; q = 5 if len(I) > 4 else len(I); I += [I[0]*0]*((-len(I)) % q); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + q]) for i in range(0, len(I), q)]), [1, 90])
