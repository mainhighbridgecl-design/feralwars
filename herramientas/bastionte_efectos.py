"""Dibujos y formas de los efectos de Bastionte: texturas chicas y un .glb con sus piedras (las mismas losas de su lomo, almenas, cascotes, la estrella).

    python3 herramientas/bastionte_efectos.py          (todo en juego3d/mascotas/bastionte/efectos)

Las formas llevan lo mismo que su piel: COLOR.a 0.7 = piedra, 0.8 = oro; UV.y = cuánto se enciende el oro.
"""
import json, math, os, struct, sys
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import V, uni, mz, rgb, marco, ovalo, color8
from piel_suave import Suave
import bastionte as B

SAL = os.path.join(B.RAIZ, 'juego3d/mascotas/bastionte/efectos'); TAU = 2*math.pi

# ------------------------------------------------------------------ texturas
def lienzo(n, f, m=None):
    """Dibuja en blanco con cairo (de -1 a 1, y hacia arriba) y devuelve la cobertura de 0 a 1."""
    m = m or n; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, m, n); c = cairo.Context(s); c.translate(m/2, n/2); c.scale(m/2, -n/2); c.set_source_rgba(1, 1, 1, 1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); f(c); s.flush()
    return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(n, m, 4)[..., 3].astype(np.float32)/255
def borra(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
def b8(a): return (np.clip(a, 0, 1)*255 + .5).astype(np.uint8)
def guarda(nom, *ca): Image.fromarray(np.dstack([b8(a) for a in ca])).save(os.path.join(SAL, nom + '.png')); print(nom, ca[0].shape)
def nube(n, kx, ky, sem):
    """Ruido suave que se repite sin costura, de 0 a 1."""
    az = np.random.RandomState(sem); fr = np.fft.rfft2(az.normal(0, 1, (n, n))); fy, fx = np.fft.fftfreq(n)[:, None]*n, np.fft.rfftfreq(n)[None]*n; f = np.hypot(fx/kx, fy/ky); q = np.fft.irfft2(fr*np.exp(-f**2)/(1 + f), (n, n)); q = np.argsort(np.argsort(q.ravel())).reshape(n, n)/(n*n - 1.0); return q

def grietas(n=512):
    """El suelo partido en placas, como un plato roto que después se pega con oro. Nada de rayos: son juntas que cierran, no ramas.
    R = la junta de oro, G = la abertura oscura, B = el azar de cada placa, A = cuándo le toca (0 el centro, 1 el borde)."""
    az = np.random.RandomState(21); P = [(0.02, -.03)]
    for r, k in ((.20, 6), (.43, 9), (.68, 13), (.93, 17), (1.20, 22), (1.50, 26)):
        g0 = az.uniform(0, TAU)
        for i in range(k): a = g0 + TAU*(i + az.uniform(-.30, .30))/k; q = r*az.uniform(.90, 1.10); P.append((q*math.cos(a), q*math.sin(a)))
    P = np.array(P)*.93; rc = np.linalg.norm(P, axis=1); y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; y = -y; r = np.hypot(x, y); wx, wy = x + .030*(nube(n, 6, 6, 1) - .5), y + .030*(nube(n, 6, 6, 2) - .5); D = np.hypot(wx[None] - P[:, 0, None, None], wy[None] - P[:, 1, None, None]); O = np.argsort(D, 0)[:3]; d = np.take_along_axis(D, O, 0); entra = rc < .775*(1 + .12*(np.arange(len(P)) % 3 - 1)); borde = np.full((n, n), 9.0)
    for k in (1, 2): a, b = O[0], O[k]; e = (d[k]**2 - d[0]**2)/(2*np.maximum(1e-6, np.linalg.norm(P[a] - P[b], axis=-1))); borde = np.where((entra[a] | entra[b]) & (e < borde), e, borde)
    gr = (.0062 + .0050*nube(n, 10, 10, 9))*np.clip(1.15 - .55*r, 0, 1); oro = np.clip((gr - borde)/.0040 + .5, 0, 1); osc = np.clip((gr*2.7 - borde)/.010 + .5, 0, 1); id_ = az.uniform(0, 1, len(P))[O[0]]*np.where(entra[O[0]], 1, 0); q = np.clip(.72*r + .28*rc[O[0]] , 0, 1); fin = np.clip((1 - r)/.05, 0, 1); guarda('grietas', oro*fin, osc*fin, np.where(entra[O[0]], .15 + .85*id_, 0), q)

def polvo(n=128, k=4):
    """Cuatro nubecitas de polvo: R = la luz que les pega de arriba, A = cuánto tapan."""
    F, A = [], []
    for j in range(k):
        az = np.random.RandomState(30 + j); y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; y = -y; al = np.zeros((n, n)); al2 = np.zeros((n, n)); h = np.zeros((n, n))
        for _ in range(13):
            r = az.uniform(.26, .44); a = az.uniform(0, TAU); d = az.uniform(0, .66)*(1 - r*.6); cx, cy = d*math.cos(a), d*math.sin(a)*.86 - .05; q = 1 - ((x - cx)**2 + (y - cy)**2)/(r*r); e = np.sqrt(np.maximum(0, q))*r; m = (q > 0) & (e + r*.4 > h); h = np.where(m, e + r*.4, h); al2 = np.where(m, .60 + .40*(y - cy)/r*.9 + .10*(1 - np.sqrt(np.maximum(0, 1 - np.clip(q, 0, 1)))), al2); al = np.maximum(al, np.clip(q*3.0, 0, 1))
        al = borra(al, 6.5)**1.15*np.clip((1 - np.hypot(x, y))/.20, 0, 1); lu = .22 + .80*borra(np.where(al2 > 0, al2, .60), 4.5); F.append(lu); A.append(al*(.86 + .14*nube(n, 9, 9, 50 + j)))
    lu = np.hstack(F); guarda('polvo', lu, lu, lu, np.hstack(A))

def brillos(n=128):
    """Ocho dibujitos en 4 x 2: suave, destello, chispa larga, corazón / zeta, gota, pétalo, banderín."""
    y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; y = -y; r = np.hypot(x, y); fin = np.clip((1 - r)/.16, 0, 1)
    def halo(a, w=8, f=.50): return np.clip(np.maximum(a, borra(a, w)*f), 0, 1), np.clip(.50 + .5*a, 0, 1)
    suave = np.clip(np.exp(-(r/.40)**2) - .002, 0, 1)*fin; ra = np.exp(-(np.abs(x)/.032 + (np.abs(y)/.60)**2)) + np.exp(-(np.abs(y)/.032 + (np.abs(x)/.60)**2)); d1, d2 = (x + y)/2**.5, (x - y)/2**.5; ra += .35*(np.exp(-(np.abs(d1)/.030 + (np.abs(d2)/.30)**2)) + np.exp(-(np.abs(d2)/.030 + (np.abs(d1)/.30)**2)))
    des = np.clip(ra + np.exp(-(r/.13)**2) + .26*np.exp(-(r/.34)**2), 0, 1)*fin; tr = np.exp(-(x/.15)**2)*np.clip(1 - np.abs(y)**1.6, 0, 1)**1.3
    def corazon(c): c.move_to(0, -.70); c.curve_to(-.95, -.02, -.70, .72, -.30, .66); c.curve_to(-.10, .64, 0, .46, 0, .34); c.curve_to(0, .46, .10, .64, .30, .66); c.curve_to(.70, .72, .95, -.02, 0, -.70); c.fill()
    def zeta(c): c.set_line_width(.20); c.move_to(-.42, .50); c.line_to(.42, .50); c.line_to(-.42, -.50); c.line_to(.42, -.50); c.stroke()
    def gota(c): c.move_to(0, .82); c.curve_to(.15, .36, .50, .08, .50, -.28); c.arc_negative(0, -.28, .50, 0, -math.pi); c.curve_to(-.50, .08, -.15, .36, 0, .82); c.fill()
    def petalo(c): c.move_to(0, -.80); c.curve_to(.38, -.52, .70, .20, .30, .66); c.curve_to(.16, .82, .06, .72, 0, .58); c.curve_to(-.06, .72, -.16, .82, -.30, .66); c.curve_to(-.70, .20, -.38, -.52, 0, -.80); c.fill()
    def banderin(c): c.move_to(-.50, .52); c.line_to(.62, .10); c.line_to(-.50, -.42); c.close_path(); c.fill()
    H = [halo(lienzo(n, f)) for f in (corazon, zeta, gota, petalo, banderin)]; un = np.ones_like(r); brg = np.exp(-(((x + .16)/.12)**2 + ((y + .16)/.22)**2)); H[2] = (np.clip(H[2][0]*.85 + brg*.4, 0, 1), np.clip(.55 + .3*(1 - borra(lienzo(n, gota), 7)) + brg, 0, 1))
    AL = np.vstack([np.hstack([suave, des, tr, H[0][0]]), np.hstack([h[0] for h in H[1:]])]); LU = np.vstack([np.hstack([un, un, un, H[0][1]]), np.hstack([h[1] for h in H[1:]])]); guarda('brillos', LU, LU, LU, AL)

def ruido(n=256): guarda('ruido', nube(n, 7, 7, 3), nube(n, 26, 4, 5), nube(n, 18, 18, 8))


# ------------------------------------------------------------------ formas
def plano(m, n, y=0.0):
    """Una mesa donde apoyar losas sueltas."""
    m.pieza(n, (0, 0, 0)); m.cara(np.array([(-9, y, -9), (-9, y, 9), (9, y, 9), (9, y, -9)], float), V(0, 1, 0), V(1, 1, 1), 'Piedra')

def formas():
    m = Suave('formas', 5); m.jit, m.jit_p = .014, .012; m.material('Piedra', (.52,)*3, alfa=.7); m.material('Oro', (.60,)*3, met=.6, alfa=.8); m.material('Mate', (.54,)*3, alfa=.6); m.material('Piel', (.56,)*3); n_ = lambda k, mi=3: k
    plano(m, 'Mesa'); quedan = []
    def nueva(n): m.pieza(n, (0, 0, 0)); quedan.append(n); return n
    # las losas del escudo: la cara de afuera es la de su lomo; la de adentro (la que ve el jugador, que está detrás) es más plana, también con su marco
    for j, (nom, pl, gr) in enumerate((('Losa_1', 0, 2), ('Losa_2', 0, 1), ('Losa_3', 0, 2), ('Losa_Torre', .50, 0))):
        nueva(nom); m.pieza(nom + '_a', (0, 0, 0)); m.pieza(nom + '_b', (0, 0, 0)); alt = {}
        for lado, sem, al in (('_a', 400 + j, 1.25), ('_b', 420 + j, .75)): alt[lado] = B.losa(m, nom + lado, V(0, 0, 0), V(0, 1, 0), (1, 0, 0), .20, ['Mesa'], sem, n_, 1.0, alto=al, fase=30, grietas=gr if lado == '_a' else 1, muesca=False, largo_=.5, plana=pl)[0]
        if pl:
            for lado, e in (('_a', 1.30), ('_b', 1.30)):
                m.en(nom + lado)
                with m.con(suav=.2, canta=.9, largo=.5, col=lambda P, N: B._m(np.repeat(B.C['O1'][None], len(P), 0), B.C['O0'], np.asarray(N)[:, 1])):
                    for x0, x1, y0, y1 in ((-.034, -.0125, -.048, .012), (.0125, .034, -.048, .012), (-.0130, .0130, -.012, .012), (-.043, .043, .012, .026), (-.043, -.021, .026, .046), (-.010, .010, .026, .046), (.021, .043, .026, .046)): m.caja(V((x0 + x1)/2*e, alt[lado] - .003, -(y0 + y1)/2*e), V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), ((x1 - x0)/2*e, (y1 - y0)/2*e, .0105), B.C['O1'], 'Oro', b=.22, jit=0)
        # se juntan en una pieza parada: el frente mira a +Z, arriba es +Y
        A = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); Bk = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0]], float); q = m.piezas[nom]; q['ctx'] = []; q['c0'] = []
        for lado, R in (('_a', A), ('_b', Bk)):
            o = m.piezas[nom + lado]
            for f, x, c0 in zip(o['caras'], o['ctx'], o['c0']): q['caras'].append([f[0] @ R.T, f[1] @ R.T, f[2], f[3]]); q['ctx'].append({**x, 'grupo': (x['grupo'] or '') + lado if x['grupo'] else None, 'col': (lambda P, N, g=x['col'], R=R: g(P @ R, N @ R)) if x['col'] else None}); q['c0'].append(c0)
            o['caras'] = []; o['ctx'] = []; o['c0'] = []
    # almena: lo que brota del suelo delante de él. Bloques trabados, con su franja de oro
    nueva('Almena'); az = np.random.RandomState(8); C = B.C
    def bloque(x0, x1, y0, y1, z, sal=.0):
        cx, cy = (x0 + x1)/2, (y0 + y1)/2; hx, hy = (x1 - x0)/2 - .006, (y1 - y0)/2 - .006; e = az.uniform(-.010, .010)
        for s in (1, -1):
            zf = z + e + sal; bi = .022; G = [np.array([(cx + a*(hx - k), cy + b*(hy - k), s*zz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for zz, k in ((0, 0), (zf - bi, 0), (zf, bi))]
            m.loft(G, B.piedra(az), 'Piedra', (False, True), jit=.03)
    for f, (y0, y1) in enumerate(((-.30, -.02), (-.02, .20), (.20, .40))):
        co = (-.27, -.05, .27) if f % 2 else (-.27, .08, .27)
        for a, b in zip(co, co[1:]): bloque(a, b, y0, y1, .110)
    for a, b in ((-.27, -.12), (-.075, .075), (.12, .27)): bloque(a, b, .455, .60, .112)
    with m.con(canta=.9, largo=.5, suav=.2, col=lambda P, N: B._m(np.repeat(C['O2'][None], len(P), 0), C['O0'], np.abs(np.asarray(N)[:, 1])*.7 + .3)): m.caja(V(0, .428, 0), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), (.285, .026, .128), C['O1'], 'Oro', b=.35, jit=0)
    # cascotes y placas del suelo
    for j in range(3):
        nueva(f'Roca_{j + 1}'); az = np.random.RandomState(60 + j); P = az.normal(0, 1, (13, 3)); P = P/np.linalg.norm(P, axis=1)[:, None]*az.uniform(.78, 1.05, (13, 1))*.5*(1, .78, .9); from_h = casco(P)
        pi = B.piedra(az)
        for t in from_h: q = P[list(t)]; nn = uni(np.cross(q[1] - q[0], q[2] - q[0])); m.cara(q, nn, np.clip(pi(0, 0, q.mean(0), nn), 0, 1), 'Piedra')
    for j in range(2):          # un pedazo de piso que se levanta: borde quebrado, chato
        nueva(f'Placa_{j + 1}'); az = np.random.RandomState(80 + j); k = 7; ra = [az.uniform(.34, .54) for _ in range(k)]; an = [TAU*(i + az.uniform(-.24, .24))/k for i in range(k)]; G = [np.array([(math.cos(a)*r*f, y, math.sin(a)*r*f) for a, r in zip(an, ra)]) for y, f in ((-.16, .55), (-.05, .98), (.020, 1.0), (.048, .90))]; m.loft(G, B.piedra(az), 'Piedra', jit=.05)
    # la estrella del mareo: tallada, con la luz adentro
    nueva('Estrella'); P = [(math.cos(TAU*k/10 + math.pi/2)*(.5 if k % 2 == 0 else .235), math.sin(TAU*k/10 + math.pi/2)*(.5 if k % 2 == 0 else .235)) for k in range(10)]
    for s in (1, -1):
        for k in range(10): a, b = P[k], P[(k + 1) % 10]; q = np.array([(0, 0, .17*s), (a[0], a[1], .035*s), (b[0], b[1], .035*s)]); nn = uni(np.cross(q[1] - q[0], q[2] - q[0])); q = q if nn[2]*s > 0 else q[::-1]; nn = nn if nn[2]*s > 0 else -nn; m.cara(q, nn, mz(C['O1'], C['O0'], .15 + .7*(k % 2)), 'Oro')
    for k in range(10): a, b = P[k], P[(k + 1) % 10]; q = np.array([(a[0], a[1], .035), (a[0], a[1], -.035), (b[0], b[1], -.035), (b[0], b[1], .035)]); nn = uni(np.cross(q[1] - q[0], q[3] - q[0])); m.cara(q if np.dot(nn, (*a, 0)) > 0 else q[::-1], nn if np.dot(nn, (*a, 0)) > 0 else -nn, C['O2'], 'Oro')
    # sombra propia de cada una, sin que se tapen entre ellas
    escribe(m, quedan, os.path.join(SAL, 'formas.glb'))

def casco(P):
    """Cáscara convexa de unos pocos puntos: los tríos que dejan a todos los demás de un lado."""
    n = len(P); T = []; cen = P.mean(0)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                nn = np.cross(P[j] - P[i], P[k] - P[i]); l = np.linalg.norm(nn)
                if l < 1e-9: continue
                nn = nn/l; d = (P - P[i]) @ nn
                if d.max() < 1e-7: T.append((i, j, k))
                elif d.min() > -1e-7: T.append((i, k, j))
    return T

def escribe(m, nombres, ruta):
    """Un nodo con su malla por forma, sin esqueleto: POSITION, NORMAL, COLOR_0, TEXCOORD_0."""
    buf = bytearray(); bv, ac, me, no = [], [], [], []
    def dato(a, tipo, comp, ob, mm=False, norm=False):
        while len(buf) % 4: buf.append(0)
        a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=ob)); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        ac.append(d); return len(ac) - 1
    tot = {}
    for n in nombres:
        otros = {k: m.piezas[k]['caras'] for k in m.piezas if k != n}
        for k in otros: m.piezas[k]['caras'] = []
        m.hornear_luz(dist=.16, minimo=.55, gama=.95, tinte=(.96, .90, 1.0), suelo=-9.0)
        for k, f in otros.items(): m.piezas[k]['caras'] = f
        p, nr, c, _, _, u, _, ind = m._armar([n], {n: 0}); tot[n] = len(ind)
        at = dict(POSITION=dato(p.astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(nr.astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(c, 'VEC4', 5121, 34962, norm=True), TEXCOORD_0=dato(u.astype(np.float32), 'VEC2', 5126, 34962)); no.append(dict(name=n, mesh=len(me))); me.append(dict(name=n, primitives=[dict(attributes=at, indices=dato(ind.reshape(-1), 'SCALAR', 5125, 34963))]))
    while len(buf) % 4: buf.append(0)
    js = json.dumps(dict(asset=dict(version='2.0', generator='bastionte_efectos.py'), scene=0, scenes=[dict(nodes=list(range(len(no))))], nodes=no, meshes=me, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))]), separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    print('formas', tot, (28 + len(js) + len(buf))//1024, 'KB')


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); que = sys.argv[1:] or ['grietas', 'polvo', 'brillos', 'ruido', 'formas']
    for q in que: globals()[q]()
