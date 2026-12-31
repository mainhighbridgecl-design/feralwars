"""El desafío: qué pasa cuando la Pantera Muay Thai (Nin) y el Tigre Muay Thai (Ocho) se ven.

Pelearon una sola vez, toda una noche. Nin no cayó. Ocho cayó siete veces y se paró las siete. Amaneció y nadie había ganado: por eso a Nin le queda un farol sin huella, y a Ocho, una raya sin llenar en la frente.

    python3 herramientas/desafio.py poses                          hornea las posturas de los dos (/tmp/desafio_nin.glb y /tmp/desafio_ocho.glb)
    python3 herramientas/desafio.py lamina [salida.jpg] [--rapido] [--solo=0,2]

La foto grande sale dos veces, una en el claro de los faroles y otra en el patio de la tormenta, con los dos adentro las dos veces; después se cose por un rayo. Así cada uno recibe la luz de su casa.
"""
import hashlib, math, os, sys, time
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
RUTA_N, RUTA_O = os.environ.get('DUELO_N', '/tmp/desafio_nin.glb'), os.environ.get('DUELO_O', '/tmp/desafio_ocho.glb'); CACHE = os.environ.get('CUADROS_D', '/tmp/desafio_cuadros'); RAPIDO = '--rapido' in sys.argv
V = lambda *a: np.array(a, float)
gy = lambda g: (lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]))(math.radians(g))
AIRE = V(4.2, .7, -.4)          # el viento, en el mundo: a los dos les pega del mismo lado
def voltea(q):
    """La misma postura con el otro lado del cuerpo."""
    nx = lambda v: None if v is None else (-v[0], v[1], v[2]); o = dict(q)
    for k in ('girar', 'cadg', 'panza', 'pecho', 'cab'): o[k] = (q[k][0], -q[k][1], -q[k][2])
    for k in ('raiz', 'cad', 'cabp', 'viento'): o[k] = nx(q[k])
    for k in ('parp', 'bajo', 'ceno', 'gruno', 'sonrie', 'cejas', 'orejas'): o[k] = (q[k][1], q[k][0])
    o['mira'] = (-q['mira'][0], q['mira'][1]); o['hombros'] = (nx(q['hombros'][1]), nx(q['hombros'][0])); o['cola'] = None if q['cola'] is None else [nx(p) for p in q['cola']]; ot = {'D': 'I', 'I': 'D'}
    def miembro(d):
        d = dict(d)
        for k in ('p', 'm', 'c', 'f', 'b', 'a', 'd', 'n', 'codo'):
            if d.get(k) is not None: d[k] = nx(d[k])
        if 'giro' in d: d['giro'] = -d['giro']
        if 'rod' in d: d['rod'] = (-d['rod'][0], d['rod'][1])
        return d
    for k in ('piernas', 'brazos'): o[k] = {ot[l]: miembro(d) for l, d in q[k].items()}
    o['luz'] = {(n[:-1] + ot[n[-1]] if n[-1] in 'DI' and n != 'todo' else n): v for n, v in q['luz'].items()}; o['fx'] = {}; return o

# ------------------------------------------------------------------------------ las posturas de cada uno. El giro es hacia dónde queda parado en la foto: hace falta para que el viento le llegue bien
def posturas_nin():
    import pantera_posturas as P
    con, codo, mano, pie, F = P.con, P.codo, P.mano, P.pie, P.F; sin_f = lambda e, o: o['FarolB'].update(s=np.ones(3)*.002)          # el farol del cinturón es el que tiene en la mano
    baja = dict(D=codo((.52, -.84, .04), (.16, -.92, .36), n=(-.75, 0, .65), puno=1.0), I=codo((-.60, -.80, -.06), (-.10, -.90, .42), n=(.75, 0, .65), puno=1.0)); fijo = {**P.DURA, 'ceno': (14, 14), 'cejas': ((-.005, 10), (-.005, 10)), 'parp': (.42, .42), 'bajo': (.72, .72)}
    return {
     'Frente': (56, con(cad=(0, -.030, .06), cadg=(5, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(9, -18, -3), cabp=(0, -.02, .10), hombros=((0, .04, 0), (0, .04, 0)), **{**fijo, 'gruno': (1.0, 1.0)}, mira=(36, 2), piernas=dict(D=pie(.080, 0, -.16, giro=20), I=pie(-.090, 0, .22, giro=-14)), brazos={**baja, 'D': mano((-.225, .870, .900), 'cuerpo', (-.30, .20, .93), (0, .98, -.2), (1, -.8, 0), .16, pulgar=-.1)}, cola=P.REPOSO['cola'], luz=dict(todo=.8), final=sin_f)),
     'Lejos': (180, con(b=P.REPOSO, cad=(0, -.030, 0), pecho=(4, 0, 0), cab=(8, 0, 0), brazos=dict(D=codo((.62, -.78, -.02), (.06, -.90, .30), n=(-.75, 0, .65), puno=1.0), I=codo((-.62, -.78, -.02), (-.06, -.90, .30), n=(.75, 0, .65), puno=1.0)), hombros=((0, .03, 0), (0, .03, 0)), luz=dict(todo=1.0))),
     'Muestra': (64, con(cad=(0, -.020, .02), cadg=(2, 0, 0), panza=(2, 0, 0), pecho=(2, -8, 0), cab=(6, -20, 0), cabp=(0, 0, .03), **fijo, mira=(28, 2), piernas=dict(D=pie(.080, 0, -.12, giro=20), I=pie(-.080, 0, .16, giro=-14)), brazos={**baja, 'D': mano((.200, 1.420, 1.130), 'cuerpo', (-.06, .16, .98), (0, .98, -.2), (1, -.8, 0), .12, pulgar=-.1)}, cola=P.REPOSO['cola'], luz=dict(todo=.5), final=sin_f)),
     'Choca': (0, con(b=P.CANILLAZO, boca=6, luz=dict(todo=1.0), corona='nin', viento=(-2, 0, -1)))}
def posturas_ocho():
    import tigre_posturas as P
    con, codo, mano, pie = P.con, P.codo, P.mano, P.pie; baja = dict(D=codo((.62, -.78, -.04), (.08, -.90, .40), n=(-.80, 0, .60), puno=1.0), I=codo((-.62, -.78, .02), (-.10, -.94, .34), n=(.80, 0, .60), puno=1.0)); fijo = {**P.SERIO, 'parp': (.45, .45)}
    F = P.F; ch = voltea(P.RAYA_ALTA); ch['luz'] = dict(todo=0, CanillaI=1, FiloI=1, RodillaI=1, MusloI=1, Cara=.8); ch['boca'] = 6; k = V(-.60, 1.60, .42)          # donde se cruzan las dos canillas, medido desde él
    ch['fx'] = lambda e: {**F.arco_en('FxArco', e.pos['Cadera'] + V(0, .06, .02), P.canilla_(e, 'I', .62, .11), (.30, -.85, -.42)), **F.golpe(0, k, .62, (0, .1, 1)), **F.truenos([(k, k + V(-.95, .72, .1), 1.2), (k, k + V(.80, .86, .1), 1.2), (k, k + V(-.10, 1.30, 0), 1.3), (k, k + V(-.85, -.62, .2)), (k, k + V(.72, -.66, .2)), (k, k + V(.10, -1.35, .1), .9)])}
    return {
     'Frente': (-56, con(cad=(0, -.030, .06), cadg=(5, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(14, 18, 3), cabp=(0, -.02, .10), hombros=((0, .05, 0), (0, .05, 0)), **P.FIERO, mira=(-36, 3), piernas=dict(D=pie(.090, 0, .22, giro=14), I=pie(-.080, 0, -.16, giro=-20)), brazos=baja, cola=[(.05, .72, -.46), (.42, .42, -.78), (.92, .42, -.86), (1.30, .74, -.70), (1.36, 1.18, -.52)], luz=dict(todo=0, BrazoD=.9, AntebrazoD=.9, CodoD=.9))),
     'Lejos': (0, con(b=P.REPOSO, cad=(0, -.030, 0), pecho=(4, 0, 0), cab=(12, 0, 0), luz=dict(todo=.6))),
     'Muestra': (-62, con(b=P.FALTA, girar=(0, 0, 0), cab=(12, 20, 4), cabp=(0, -.01, .06), **{**P.SERIO, 'parp': (.42, .42)}, mira=(-32, 8), brazos=dict(D=baja['D'], I=mano((-.400, 1.960, .560), 'cabeza', (.62, .76, -.10), (.50, -.30, -.80), (-1, -.60, .1), .92, pulgar=-.2)))),
     'Choca': (0, ch)}
def hornea():
    import pantera_posturas as PP, tigre_posturas as TP
    N, O = posturas_nin(), posturas_ocho(); pon = lambda q, g, menos=0: dict(q, viento=tuple(np.asarray(q['viento'], float) + gy(g).T @ AIRE - menos))
    PP.POSES.clear(); PP.POSES.update({n: pon(q, g) for n, (g, q) in N.items()}); print(PP.hornea(RUTA_N))
    TP.POSES.clear(); TP.POSES.update({n: pon(q, g, np.asarray(TP.VIENTO)) for n, (g, q) in O.items()}); print(TP.hornea(RUTA_O))

# ------------------------------------------------------------------------------ las fotos
_C = {}
def mods():
    if not _C:
        import pantera_lamina as PL, tigre_lamina as TL, pantera_luz as L, pantera_selva as S, tigre_templo as TM
        _C.update(PL=PL, TL=TL, L=L, S=S, TM=TM)
    return _C
def pone(ruta, pose, x, z, g, *sin_):
    """Uno de los dos, parado en (x, z) y mirando hacia g."""
    M = mods(); e = M['TL'].escena(ruta); q = M['L'].de_modelo(e, e.pose(pose, 0)); q = M['TL'].sin_material(q, *sin_) if sin_ else q; return q.corrida((x, 0, z), R=gy(g))
def punto(ruta, pose, x, z, g, nodo, mas=(0, 0, 0)): M = mods(); e = M['TL'].escena(ruta); return gy(g) @ (np.asarray(M['TL'].nodo(e, pose, nodo), float) + V(*mas)) + V(x, 0, z)
def farol_blanco(p, s=1.0):
    """El que no tiene huella."""
    return mods()['S'].farolitos([(tuple(p), s, .6, 0, None)]) if False else _farol(p, s)
def _farol(p, s):
    M = mods(); S = M['S']; from pantera_formas import Modelo, materiales
    m = Modelo('Farol', 5); m.jit, m.jit_p = 0, 0; materiales(m); S.materiales_(m); m.pieza('A', (0, 0, 0)); S.farol_cielo(m, np.asarray(p, float), s, .4, .0, 12, None); return S._cosas(m)
def casa_nin(w, h, K, cm, g, d, fov, ms, luna=(9.0, 17.0, 12.5), luces=(), faroles=1.0, expo=1.0, vineta=.0, lente=.014, enfoque=None, **luz):
    M = mods(); L, S = M['L'], M['S']; lu = (180 + g + luna[0], luna[1], luna[2]); c = S.cielo(luna=lu, faroles=faroles); lz, am = S.noche(g, lu, extra=[L.farol(p, col*f, r) for p, col, f, r in luces], **luz)
    return L.foto(w, h, K + [M['PL'].ring()], cm, fov=fov, luces=lz, amb=am, muestras=ms, enfoque=enfoque or d, lente=lente, cielo=c, desenfoque=1.6, luna=S._dir(lu[0], lu[1]), haces=.12, vineta=vineta, exposicion=expo)
def casa_ocho(w, h, K, cm, g, d, fov, ms, ojo=(-9.0, 18.0, 11.5), luces=(), expo=1.0, vineta=.0, lente=.014, enfoque=None, agua=1.0, libre=(), rayo=1.0, frente=False, **luz):
    M = mods(); L, TM = M['L'], M['TM']; oj = (180 + g + ojo[0], ojo[1], ojo[2]); c = TM.cielo(oj, rayo=rayo); lz, am = TM.tormenta(g, oj, extra=[L.farol(p, col*f, r) for p, col, f, r in luces], **luz)
    return L.foto(w, h, K + M['TL'].lugar(frente), cm, fov=fov, luces=lz, amb=am, muestras=ms, enfoque=enfoque or d, lente=lente, cielo=c, desenfoque=1.4, luna=TM._dir(oj[0], oj[1]), haces=.12, vineta=vineta, exposicion=expo, espejo_cielo=1.35, extra=TM.juntos(L.nubes(M['TL'].NIEBLA), TM.lluvia(agua, cuerpo=(d*.5, d*1.5), libre=libre)))
def costura(A, B, P, sem=3, grueso=.0052, limpio=(.34, .66)):
    """Cose dos fotos por un rayo que baja por los puntos P (en fracciones del cuadro): a la izquierda A, a la derecha B. limpio: entre qué alturas no le salen ramas, para no cruzar las caras."""
    h, w = A.shape[:2]; rn = np.random.default_rng(sem); Q = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(2, int(abs(b[1] - a[1])*22))
        for i in range(n): u = i/n; Q.append((a[0] + (b[0] - a[0])*u + (0 if i == 0 else (-1)**i*rn.uniform(.004, .015)), a[1] + (b[1] - a[1])*u))
    Q.append(P[-1]); Q = np.array(Q)*[w, h]; pol = np.concatenate([[[0, -5], [Q[0][0], -5]], Q, [[Q[-1][0], h + 5], [0, h + 5]]]); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(pol*16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = (m.astype(np.float32)/255)[..., None]; im = A.astype(np.float32)*m + B.astype(np.float32)*(1 - m)
    G = w*grueso; n_ = _bolt(h, w, Q, G, np.random.default_rng(sem + 1), limpio); a_ = _bolt(h, w, Q, G*2.3, np.random.default_rng(sem + 1), limpio); bl = lambda q, s: cv2.GaussianBlur(cv2.resize(q, (w//4, h//4), interpolation=cv2.INTER_AREA), (0, 0), max(.6, s*w/4)); up = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
    f = im + up(bl(a_, .010))*np.float32([255, 214, 150])*.62 + up(bl(a_, .035))*np.float32([255, 190, 130])*.42; f = f*(1 - a_[..., None]*.55) + a_[..., None]*np.float32([255, 214, 120])*.55; f = f*(1 - n_[..., None]) + n_[..., None]*np.float32([255, 252, 240]); return np.clip(f, 0, 255).astype(np.uint8)
def _bolt(h, w, Q, g, rn, limpio=(2, 2)):
    c = np.zeros((h, w), np.uint8); lin = lambda P, k: [cv2.line(c, tuple(int(v*16) for v in a), tuple(int(v*16) for v in b), 255, max(1, int(round(k))), cv2.LINE_AA, 4) for a, b in zip(P[:-1], P[1:])]; lin(Q, g)
    for i in range(3, len(Q) - 3, 3):
        s = rn.choice((-1, 1)); L = w*rn.uniform(.018, .060); P = [np.asarray(Q[i])]
        for _ in range(4): P.append(P[-1] + np.array([s*rn.uniform(.5, 1.0), rn.uniform(.1, .9)])*L*.33)
        if not limpio[0] < Q[i][1]/h < limpio[1]: lin(P, g*.42)
    return cv2.GaussianBlur(c, (0, 0), .7).astype(np.float32)/255

# ------------------------------------------------------------------------------ las cuatro tomas
AM = np.array([1.0, .44, .12]); FR = np.array([.32, .66, 1.0]); BL = np.array([1.0, .78, .42])
def frente(w, h, ms):
    """Frente contra frente: él con el farol sin huella en la mano; él con la raya vacía."""
    from estudio import camara
    N, O = (RUTA_N, 'Frente', -.745, 0, 56), (RUTA_O, 'Frente', .765, 0, -56); fa = punto(*N, 'ManoD', (.01, .085, .125)); K = [pone(*N), pone(*O), _farol(fa, .86)]; g, d, fov = 0, 4.35, 30; cm = camara(giro=0.0, altura=math.radians(-7), distancia=d, foco=(.0, 1.66, .1)); lu = [(tuple(fa + V(0, .22, .02)), BL, .80, .16)]
    A = casa_nin(w, h, K, cm, g, d, fov, ms, luces=lu, clave=1.30, contra=1.7, relleno=1.2, lado=16, alto=34); B = casa_ocho(w, h, K, cm, g, d, fov, ms, luces=lu, clave=.86, contra=1.25, relleno=1.1, lado=-22, alto=38, libre=[(punto(*O, 'Cabeza', (0, .2, .1)), .55)])
    return costura(A, B, [(.560, -.02), (.515, .14), (.500, .38), (.530, .60), (.548, 1.02)])
def lejos(w, h, ms):
    """Se ven de lejos y se paran."""
    from estudio import camara
    K = [pone(RUTA_N, 'Lejos', -1.02, 2.55, 172), pone(RUTA_O, 'Lejos', .62, -1.35, -8)]; d = 7.7; cm = camara(giro=math.radians(-6), altura=math.radians(-1.5), distancia=d, foco=(-.10, 1.40, -.6)); return casa_ocho(w, h, K, cm, -6, d, 30, ms, ojo=(4.0, 14.5, 9.5), vineta=.30, enfoque=8.0, clave=1.05, contra=1.25, libre=[((.62, 1.95, -1.35), .5)])
def muestra(w, h, ms):
    """Uno le muestra el farol en blanco; el otro, la frente."""
    from estudio import camara
    N, O = (RUTA_N, 'Muestra', -1.06, 0, 64), (RUTA_O, 'Muestra', 1.06, 0, -62); fa = punto(*N, 'ManoD', (.01, .085, .125)); K = [pone(*N), pone(*O), _farol(fa, .86)]; d = 6.2; cm = camara(giro=0.0, altura=math.radians(-4), distancia=d, foco=(.0, 1.46, .1)); return casa_nin(w, h, K, cm, 0, d, 27, ms, luna=(.5, 14.5, 12.0), luces=[(tuple(fa + V(0, .22, .02)), BL, 1.0, .16)], vineta=.30, clave=1.4, contra=1.7, relleno=1.4, lado=14, alto=36)
def choque(w, h, ms):
    """Y chocan las canillas."""
    from estudio import camara
    K = [pone(RUTA_N, 'Choca', -.70, 0, 0), pone(RUTA_O, 'Choca', .60, 0, 0)]; d = 6.3; cm = camara(giro=0.0, altura=math.radians(-5), distancia=d, foco=(-.02, 1.50, 0)); return casa_ocho(w, h, K, cm, 0, d, 28, ms, ojo=(0, 15.5, 11.5), vineta=.30, clave=1.05, contra=1.3, luces=[((0, 1.65, .95), BL, 1.0, .16), ((-.5, 1.2, 1.0), AM, .35, .16), ((.5, 1.2, 1.0), FR, .55, .16)], libre=[((-.95, 1.95, 0), .4), ((1.0, 1.95, 0), .4)])
TOMAS = dict(frente=frente, lejos=lejos, muestra=muestra, choque=choque)
def cuadro(q, w, h, ms):
    os.makedirs(CACHE, exist_ok=True); hs = hashlib.md5(b''.join(open(f, 'rb').read() for f in (RUTA_N, RUTA_O, *(os.path.join(AQUI, n) for n in ('desafio.py', 'pantera_luz.py', 'tigre_templo.py', 'pantera_selva.py')))) + repr((q, w, h, ms)).encode()).hexdigest()[:14]; f = os.path.join(CACHE, f'{q}_{hs}.png')
    if not os.path.exists(f): t = time.time(); cv2.imwrite(f, TOMAS[q](w, h, ms)[..., ::-1]); print(q, w, h, ms, round(time.time() - t, 1), 's', flush=True)
    return cv2.imread(f)[..., ::-1]
def lamina(salida):
    from lamina_personaje import Lamina, letra
    from PIL import Image, ImageDraw
    H = 2400; o = Lamina(2400, H, 'Nv 34 y 46', 'EL DESAFÍO', 'el que nunca cae contra el que siempre se levanta'); solo = next((set(map(int, q[7:].split(','))) for q in sys.argv if q.startswith('--solo=')), None); e = 2 if RAPIDO else 1
    for i, (q, x, y, w, h, tx, ms) in enumerate((('frente', 20, 140, 2360, 1500, None, 80), ('lejos', 20, 1740, 774, 600, 'se ven, y todo lo demás se detiene', 56), ('muestra', 813, 1740, 774, 600, 'el farol sin huella y la raya que falta', 56), ('choque', 1606, 1740, 774, 600, 'y chocan las canillas. Ninguno cede', 56))):
        if solo is None or i in solo: o.panel(x, y, w, h, Image.fromarray(cuadro(q, w//e, h//e, max(6, ms//(8 if RAPIDO else 1)))), tx, borde=0, tam=29)
    ImageDraw.Draw(o.o).text((32, 1690), 'Pelearon una sola vez, hasta que amaneció, y nadie ganó. Por eso a uno le queda un farol y al otro, una raya.', font=letra(38, 650), fill=(158, 160, 208), anchor='lm'); o.guardar(salida)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a[0] == 'poses': hornea()
    elif a[0] in TOMAS: w, h, ms = (int(v) for v in a[2:5]); cv2.imwrite(a[1], cuadro(a[0], w, h, ms)[..., ::-1], [1, 92])
    elif a[0] == 'lamina': lamina(a[1])
