"""El Maine Coon con sus otras dos clases, Samurái y Monje: arte3d/vivos/gato_maine_coon[_hembra]/clases.glb.

    python3 herramientas/maine_coon_clases.py            macho y hembra (pocos segundos)
    python3 herramientas/maine_coon_clases.py --retrato=/tmp/grande.png arte3d/vivos/gato_maine_coon/retrato_samurai.png
        achica y bordea el dibujo que saca RETRATO=/tmp/grande.png CLASE=samurai <godot> ... res://pruebas/maine_coon[_hembra].tscn

Su modelo lleva esqueleto, así que no sale de herramientas/clases_modelos.py como las demás razas. Acá se hacen solo las piezas que cambian, sobre los mismos
huesos de modelo.glb y medidas de su cuerpo; el resto (cuerpo, pantalones, zapatos) es el suyo y lo pinta juego3d/materiales/personaje.gdshader (traje):
    arma_samurai       la katana, con lo que ya le colgaba del mandoble (el cascabel de él, las plumas de ella)
    casco_samurai      los cuernos dorados, que se suman a su diadema
    arma_monje         vendas y puños de acero en las dos manos
    armadura_monje     la túnica con su faja y el collar de cuentas; el pelo de los antebrazos es el suyo
Cada pieza viene tres veces, de cerca a lejos (_0, _1, _2), igual que en modelo.glb. juego3d/jugador/personaje_vivo.gd sabe cuáles van con cada clase.

En UV.x va de qué es cada cara (1 lo principal, 2 oro, 3 tela oscura, 5 hoja, 6 filo; en octavos; 0 = su propio color) y en UV.y qué tan clara: el color lo pone el
juego según la clase y la rareza.
"""
import json, math, os, random, struct, sys, time
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
PRINCIPAL, ORO, OSCURA, HOJA, FILO = 1, 2, 3, 5, 6
CREMA, HUESO, MADERA, MADERA2, ROJO = (.74, .68, .56), (.62, .55, .43), (.42, .20, .09), (.27, .12, .06), (.60, .07, .06)
V = lambda *a: np.array(a, float)
uni = lambda v: np.asarray(v, float)/max(1e-9, np.linalg.norm(v))


def leer(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize*k
        if st == t.itemsize*k: return np.frombuffer(b, t, a['count']*k, o).reshape(-1, k)
        return np.stack([np.frombuffer(b, t, k, o + st*i) for i in range(a['count'])])
    return j, acc


class Cuerpo:
    """modelo.glb: sus huesos en reposo y sus mallas."""
    def __init__(s, carpeta):
        s.j, acc = leer(os.path.join(carpeta, 'modelo.glb')); sk = s.j['skins'][0]; N = s.j['nodes']; s.nombres = [N[q]['name'] for q in sk['joints']]; s.ix = {n: i for i, n in enumerate(s.nombres)}
        s.ibm = acc(sk['inverseBindMatrices']); M = s.ibm.reshape(-1, 4, 4).transpose(0, 2, 1); s.pos = {n: np.linalg.inv(M[i])[:3, 3] for i, n in enumerate(s.nombres)}
        s.mallas = {m['name']: {**{k: acc(v) for k, v in m['primitives'][0]['attributes'].items()}, 'I': acc(m['primitives'][0]['indices']).reshape(-1, 3)} for m in s.j['meshes']}
        s.datos = json.load(open(os.path.join(carpeta, 'datos.json')))


class Malla:
    """Caras planas, cada una con su color, su material y su hueso."""
    def __init__(s, c, semilla=7): s.c = c; s.P, s.N, s.C, s.J, s.U, s.U2, s.I = [], [], [], [], [], [], []; s.az = random.Random(semilla); s.n = 0

    def cara(s, p, hueso, rol=0, k=1.2, color=None, afuera=None, brilla=False, jit=.05):
        """p: de 3 a 6 puntos. hueso: uno para todos, o uno por punto. k: qué tan clara (1 = el tono medio, 2.1 = el claro). afuera: hacia dónde tiene que mirar."""
        p = [np.asarray(x, float) for x in p]; h = [hueso]*len(p) if isinstance(hueso, str) else list(hueso); n = np.zeros(3)
        for i in range(len(p)): n += np.cross(p[i], p[(i + 1) % len(p)])
        if np.linalg.norm(n) < 1e-10: return
        n = uni(n)
        if afuera is not None and n @ afuera < 0: p, h, n = p[::-1], h[::-1], -n
        k = max(0.12, k*(1 + s.az.uniform(-jit, jit))); col = np.clip(np.asarray(color if color is not None else (.5, .5, .5))*(k if rol == 0 else 1.0), 0, 1); al = .42 if brilla else (.8 if rol in (ORO, HOJA) else 1.0); b = s.n
        for x, q in zip(p, h): s.P.append(x); s.N.append(n); s.C.append((*col, al)); s.J.append(s.c.ix[q]); s.U.append((rol/8, min(1.0, k/2.6) if rol else 0)); s.U2.append((0, 0))
        for a in range(1, len(p) - 1): s.I.append((b, b + a, b + a + 1))
        s.n += len(p)

    def loft(s, anillos, huesos, rol=0, k=1.2, color=None, tapas=(True, True), dentro=False, **o):
        """Une anillos de igual cantidad de puntos. k, rol y color pueden ser funciones de (anillo, lado). dentro: se ve por dentro (el forro de una manga)."""
        A = [np.asarray(a, float) for a in anillos]; h = [huesos]*len(A) if isinstance(huesos, str) else huesos; m = len(A[0]); f = lambda v, i, q: v(i, q) if callable(v) else v
        for i in range(len(A) - 1):
            ce = (A[i].mean(0) + A[i + 1].mean(0))/2
            for q in range(m):
                w = (q + 1) % m; ca = [A[i][q], A[i][w], A[i + 1][w], A[i + 1][q]]; s.cara(ca, [h[i], h[i], h[i + 1], h[i + 1]], f(rol, i, q), f(k, i, q), f(color, i, q), afuera=(sum(ca)/4 - ce)*(-1 if dentro else 1), **o)
        for si, i, v in ((tapas[0], 0, 1), (tapas[1], len(A) - 1, len(A) - 2)):
            if si and np.ptp(A[i], axis=0).max() > 1e-4:
                c = A[i].mean(0)
                for q in range(m): s.cara([c, A[i][q], A[i][(q + 1) % m]], h[i], f(rol, min(i, len(A) - 2), q), f(k, min(i, len(A) - 2), q)*.9, f(color, min(i, len(A) - 2), q), afuera=c - A[v].mean(0), **o)

    def bola(s, c, r, hueso, n=7, m=4, eje=None, **o):
        a = uni(eje if eje is not None else V(0, 1, 0)); u, v = marco(a); r = np.ones(3)*r if np.isscalar(r) else np.asarray(r, float)
        A = [np.array([c + a*r[1]*math.cos(t) + (u*r[0]*math.cos(w) + v*r[2]*math.sin(w))*math.sin(t) for w in np.arange(n)*2*math.pi/n]) for t in np.linspace(.02, math.pi - .02, m + 1)]; s.loft(A, hueso, tapas=(False, False), **o)

    def tira(s, linea, ancho, normal, hueso, grosor=.006, **o):
        """Una cinta sobre una línea de puntos; ancho y normal, uno por punto."""
        L = [np.asarray(x, float) for x in linea]; A = []
        for i, p in enumerate(L):
            d = uni(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]); n = uni(normal[i]); l = uni(np.cross(d, n))*ancho[i]/2; A.append(np.array([p - l, p - l*.8 + n*grosor, p + l*.8 + n*grosor, p + l]))
        h = [hueso]*len(A) if isinstance(hueso, str) else hueso
        for i in range(len(A) - 1):
            for q in range(3): s.cara([A[i][q], A[i][q + 1], A[i + 1][q + 1], A[i + 1][q]], [h[i], h[i], h[i + 1], h[i + 1]], afuera=normal[i], **o)

    def copiar(s, malla, si):
        """Caras de modelo.glb cuyos tres vértices son de los huesos que dice `si`, tal como están."""
        d = s.c.mallas.get(malla)
        if d is None: return
        van = np.array([si(n) for n in s.c.nombres]); J = d['JOINTS_0'][:, 0]; I = d['I'][van[J[d['I']]].all(1)]; q, inv = np.unique(I, return_inverse=True); b = s.n; cero = np.zeros((len(d['POSITION']), 2)); u, u2 = d.get('TEXCOORD_0', cero), d.get('TEXCOORD_1', cero)
        s.P += list(d['POSITION'][q]); s.N += list(d['NORMAL'][q]); s.C += list(d['COLOR_0'][q]/255.0); s.J += list(J[q]); s.U += list(u[q]); s.U2 += list(u2[q]); s.I += [tuple(int(x) + b for x in t) for t in inv.reshape(-1, 3)]; s.n += len(q)


def marco(a): a = uni(a); u = uni(np.cross(a, V(0, 0, 1) if abs(a[2]) < .8 else V(0, 1, 0))); return u, np.cross(a, u)
def ovalo(c, u, v, ru, rv, n=8, fase=0.0, p=2.0):
    t = np.arange(n)*2*math.pi/n + fase; e = 2/p; return np.array([c + u*ru*math.copysign(abs(math.cos(x))**e, math.cos(x)) + v*rv*math.copysign(abs(math.sin(x))**e, math.sin(x)) for x in t])


# ------------------------------------------------------------------------------ Samurái
def katana(m, nivel):
    """La empuña donde empuñaba el mandoble y llega hasta donde llegaba la punta, para que cada golpe siga pegando y dejando su estela donde corresponde."""
    H = m.c.datos['hoja']; G = m.c.pos['Mandoble']; a = uni(H['eje']); f = uni(H['filo']); n = np.cross(a, f); punta = float(H['punta']); h = 'Mandoble'; u0 = .205; L = punta - u0
    q = lambda u, x=0.0, z=0.0: G + a*u + f*x + n*z
    # empuñadura: cordón oscuro cruzado y, por los rombos que deja, la piel de raya clara
    us = np.linspace(-.250, .150, (13, 8, 4)[nivel]); lados = (8, 6, 5)[nivel]
    m.loft([ovalo(q(u), f, n, .034 + .003*math.cos((u - .15)*7), .025, lados, .4) for u in us], h, rol=lambda i, k: 0 if (i + k) % 4 == 0 and nivel < 2 else OSCURA, k=lambda i, k: 1.0 if (i + k) % 4 == 0 and nivel < 2 else (1.75 if (i + k) % 2 else 1.25), color=CREMA)
    m.loft([ovalo(q(u), f, n, r, r*.74, lados, .4) for u, r in ((-.278, .024), (-.268, .038), (-.236, .040), (-.226, .036))], h, rol=ORO, k=1.5); m.loft([ovalo(q(u), f, n, r, r*.74, lados, .4) for u, r in ((.142, .037), (.158, .040), (.170, .038))], h, rol=ORO, k=1.6)
    # guarda redonda de cuatro lóbulos, con el canto dorado
    k_ = (16, 12, 8)[nivel]; lob = lambda r: np.array([r*(1 + .10*math.cos(4*t)) for t in np.arange(k_)*2*math.pi/k_]); disco = lambda u, r: np.array([q(u, x*math.cos(t), x*math.sin(t)*.94) for x, t in zip(lob(r), np.arange(k_)*2*math.pi/k_)])
    m.loft([disco(.166, .078), disco(.170, .096), disco(.186, .096), disco(.190, .078)], h, rol=lambda i, k: ORO if i == 1 else OSCURA, k=lambda i, k: 1.9 if i == 1 else 1.5)
    if nivel == 0:
        for s, u in ((1, .191), (-1, .165)):
            for t in np.arange(4)*math.pi/2 + math.pi/4: m.bola(q(u, .058*math.cos(t), .055*math.sin(t)), (.012, .005, .012), h, 6, 2, eje=a, rol=ORO, k=1.8)
    m.loft([np.array([q(u, x*w, z*g) for x, z in ((1, 0), (.55, 1), (-.75, 1), (-1, 0), (-.75, -1), (.55, -1))]) for u, w, g in ((.186, .046, .017), (.232, .045, .016), (.236, .040, .013))], h, rol=ORO, k=1.8)
    # la hoja: angosta, de un solo filo, curvada hacia el lomo, con la línea del temple ondulada
    ts = np.concatenate([np.linspace(0, .86, (17, 9, 5)[nivel]), (.91, .955, .985, 1.0) if nivel < 2 else (.93, 1.0)]); curva = lambda t: -.105*t*t + .020*t; ancho = lambda t: (.088 - .018*t)*(1 if t < .90 else max(.02, 1 - ((t - .90)/.10)**1.6)); gr = lambda t: (.0135 - .004*t)*(1 if t < .90 else max(.10, 1 - (t - .90)/.11))
    def secc(t):
        w, g = ancho(t), gr(t); lomo = curva(t) - .044 + .009*t + (0 if t < .90 else -.004*(t - .90)/.10); on = .30 + .055*math.sin(t*41) if t < .92 else .30                       # el lomo sigue parejo y es el filo el que sube a buscarlo en la punta
        u = u0 + .025 + (L - .025)*t; P = [(1.0, 0), (1 - on, .62), (.34, 1.0), (.0, .60), (.0, -.60), (.34, -1.0), (1 - on, -.62)]; return np.array([q(u, lomo + w*x, g*z) for x, z in P])
    m.loft([secc(t) for t in ts], h, rol=lambda i, k: FILO if k in (0, 6) else HOJA, k=lambda i, k: (2.0 if i % 2 else 1.8) if k in (0, 6) else {1: 1.95, 2: 1.25, 3: .85, 4: 1.0, 5: 1.55}[k], tapas=(False, False), jit=.03)
    m.copiar('arma_%d' % nivel, lambda x: x in COLGANTES)


def cuernos(m, nivel):
    """Los dos cuernos dorados del casco de samurái: nacen de la gema de la diadema y suben por delante de las orejas."""
    P = m.c.mallas['casco_0']['POSITION']; s = (abs(P[:, 0]) < .05) & (P[:, 2] > .1); base = P[s][P[s][:, 2].argmax()].astype(float); base[0] = 0; h = 'Cabeza'; n_ = (9, 6, 4)[nivel]
    for l in (1, -1):
        cl = np.array([(.012, .015, .012), (.045, .060, .026), (.088, .130, .030), (.122, .215, .020), (.138, .305, .000), (.132, .385, -.022), (.108, .445, -.040)]); x = np.linspace(0, len(cl) - 1, n_); L = [base + V(l, 1, 1)*V(*(np.interp(t, range(len(cl)), cl[:, q]) for q in range(3))) for t in x]; w = np.interp(x/x[-1], (0, .25, .55, .85, 1), (.018, .028, .026, .015, .002)); A = []
        for i, p in enumerate(L): d = uni(L[min(i + 1, n_ - 1)] - L[max(0, i - 1)]); z = uni(V(0, .25, 1) - d*(V(0, .25, 1) @ d)); lado = np.cross(d, z); A.append(np.array([p + lado*w[i], p + z*w[i]*.42, p - lado*w[i], p - z*w[i]*.42]))
        m.loft(A, h, rol=ORO, k=lambda i, k: (2.05, 1.7, 1.15, 1.3)[k] if l > 0 else (1.7, 2.05, 1.3, 1.15)[k])
    if nivel < 2: m.bola(base + V(0, .020, .012), (.030, .030, .016), h, 8, 3, color=ROJO, k=1.25); m.loft([ovalo(base + V(0, .020, z), V(1, 0, 0), V(0, 1, 0), r, r, 10) for z, r in ((-.010, .040), (.004, .044), (.014, .036))], h, rol=ORO, k=1.7, tapas=(False, False))


# ------------------------------------------------------------------------------ Monje
def tunica(m, nivel, ella):
    """Túnica cruzada con su faja, las mangas hasta el codo, el collar de cuentas de madera y la huella en la espalda."""
    c = m.c; KW, KF, KB = (.84, .90, .95) if ella else (1, 1, 1)
    T = np.array([(.565, .238, .222, .226), (.61, .230, .212, .212), (.66, .218, .200, .198), (.72, .206 - .012*ella, .188, .186), (.78, .236, .208, .194), (.85, .276, .242, .204), (.92, .298, .262, .206), (.99, .303, .260, .208), (1.05, .288, .238, .202), (1.10, .250, .200, .190), (1.145, .180, .150, .165), (1.18, .125, .112, .130)])
    T[:, 1] *= KW; T[:, 2] *= KF; T[:, 3] *= KB
    if ella: T[5:8, 1] *= .97; T[2:4, 1] *= .93
    R = lambda y: [float(np.interp(y, T[:, 0], T[:, i])) for i in (1, 2, 3)]
    def S(y, t, mas=0.0):
        w, f, b = R(y); d = f if math.cos(t) > 0 else b; e = 2/2.35; pl = .020*math.sin(t*9 + 1.3)*math.exp(-((y - .72)/.055)**2) + (.016*math.sin(t*8 + .4) if y < .67 else 0) if mas == 0 else 0
        return V((w*(1 + pl) + mas)*math.copysign(abs(math.sin(t))**e, math.sin(t)), y, (d*(1 + pl) + mas)*math.copysign(abs(math.cos(t))**e, math.cos(t)))
    hu = lambda y: 'Cadera' if y < .64 else 'Torso' if y < .815 else 'Pecho'
    ys = [(.565, .61, .66, .72, .78, .85, .92, .99, 1.05, 1.10, 1.145, 1.18), (.565, .64, .72, .80, .90, 1.0, 1.08, 1.15), (.565, .70, .82, .98, 1.12)][nivel]; n = (26, 16, 10)[nivel]; an = np.arange(n)*2*math.pi/n + math.pi/n
    luz = lambda i, q: (1.40 - .32*math.exp(-((ys[i] - .70)/.07)**2) + (.16 if (q + i) % 3 == 0 else 0) - (.20 if ys[i] < .62 else 0))*(1.0 if math.cos(an[q]) > -.2 else .92)
    m.loft([np.array([S(y, t) for t in an]) for y in ys], [hu(y) for y in ys], rol=PRINCIPAL, k=luz, tapas=(False, True), jit=.06)
    if nivel < 2: m.loft([np.array([S(y, t)*V(1, 1, 1)*V(e, 1, e) for t in an]) for y, e in ((.567, .985), (.64, .90))], 'Cadera', rol=PRINCIPAL, k=.45, tapas=(False, False), dentro=True)          # por dentro del ruedo no se ve hueco
    # las dos solapas crema, cruzadas hacia la faja
    frente = lambda x, y, mas: V(x, y, (lambda w, f: f*(max(0, 1 - (abs(x)/w)**2.35))**(1/2.35) + mas)(*R(y)[:2])); pasos = (9, 6, 4)[nivel]
    for x0, x1, y1, mas in ((-.175*KW, .045, .765, .006), (.175*KW, -.075, .745, .013)):
        L = [frente(x0 + (x1 - x0)*t**1.15, 1.115 + (y1 - 1.115)*t, mas) for t in np.linspace(0, 1, pasos)]; m.tira(L, [.050]*pasos, [uni(V(p[0]*1.6, .12, p[2])) for p in L], [hu(p[1]) for p in L], .010, color=CREMA, k=1.0)
    # la faja: tres vueltas, un nudo y dos puntas que cuelgan con la pierna
    for i, y in enumerate((.688, .714, .740) if nivel == 0 else (.700, .732)):
        al = .015 if nivel == 0 else .020; m.loft([np.array([S(y + d, t, .012 + e) for t in an]) for d, e in ((-al, .001), (-al*.5, .011), (al*.5, .012), (al, .002))], 'Torso', rol=OSCURA, k=lambda a_, q, i=i: (1.15, 1.75, 1.35)[a_] - .12*(i % 2), tapas=(False, False))
    nudo = frente(.085*KW, .712, .036); m.bola(nudo, (.036, .030, .024), 'Torso', (8, 6, 5)[nivel], 3, rol=OSCURA, k=1.65)
    for dx, la, h in ((-.026, .215, 'Tabardo'), (.034, .175, 'Faldon0')):
        if h not in c.ix: h = 'Cadera'
        L = [nudo + V(dx*t*1.3 + .010*math.sin(t*5), -la*t, .016*math.sin(t*3.0) + .012) for t in np.linspace(0, 1, (6, 4, 3)[nivel])]; m.tira(L, [.030 + .016*t for t in np.linspace(0, 1, len(L))], [V(.15, 0, 1)]*len(L), h, .008, rol=OSCURA, k=1.45); m.tira([L[-1] + V(0, .004, .003), L[-1] + V(0, -.020, .003)], [.047, .049], [V(.15, 0, 1)]*2, h, .009, rol=ORO, k=1.7)
    # mangas
    for l, sg in (('D', 1), ('I', -1)):
        A, B = c.pos['Brazo' + l], c.pos['Antebrazo' + l]; e = uni(B - A); La = np.linalg.norm(B - A); u, v = marco(e); ns = (14, 10, 7)[nivel]; g = .93 if ella else 1.0; per = ((-.42, .090), (-.20, .138), (.05, .162), (.32, .163), (.60, .150), (.84, .142), (1.05, .148), (1.07, .140))
        if nivel == 2: per = ((-.42, .090), (.0, .160), (.55, .150), (1.05, .148), (1.07, .140))
        m.loft([ovalo(A + e*La*t, u, v, r*g*(1 + .0), r*g, ns, .2) for t, r in per], ['Pecho'] + ['Brazo' + l]*(len(per) - 1), rol=PRINCIPAL, k=lambda i, q: 1.55 - .10*i + (.18 if (i + q) % 3 == 0 else 0), tapas=(False, False), jit=.06)
        m.loft([ovalo(A + e*La*t, u, v, r*g, r*g, ns, .2) for t, r in ((1.07, .140), (.86, .118), (.66, .060))], 'Brazo' + l, rol=PRINCIPAL, k=lambda i, q: .62 - .25*i, tapas=(False, False), dentro=True)
        if nivel < 2: m.loft([ovalo(A + e*La*t, u, v, r*g, r*g, ns, .2) for t, r in ((.985, .146), (1.0, .156), (1.052, .158), (1.075, .143))], 'Brazo' + l, rol=ORO, k=lambda i, q: (1.3, 1.85, 1.2)[i], tapas=(False, False))
    # la huella en un círculo, en la espalda
    if nivel < 2:
        atras = lambda x, y, mas: V(x, y, -(lambda w, b: b*(max(0, 1 - (abs(x)/w)**2.35))**(1/2.35) + mas)(R(y)[0], R(y)[2])); cy = .905; ho = 'Pecho'; k_ = (18, 12)[nivel]
        for i in range(k_):
            t0, t1 = i*2*math.pi/k_, (i + 1)*2*math.pi/k_; p = lambda t, r, mas: atras(r*math.sin(t), cy + r*math.cos(t), mas); m.cara([p(t0, .076, .013), p(t1, .076, .013), p(t1, .092, .013), p(t0, .092, .013)], ho, color=CREMA, k=1.05, afuera=V(0, 0, -1)); m.cara([p(t0, .092, .013), p(t1, .092, .013), p(t1, .094, .0), p(t0, .094, .0)], ho, color=CREMA, k=.7)
        for x, y, rx, ry in ((0, -.022, .034, .027), (-.040, .012, .0135, .018), (-.015, .034, .0145, .020), (.015, .034, .0145, .020), (.040, .012, .0135, .018)):
            o = [atras(x + rx*math.sin(t), cy + y + ry*math.cos(t), .012) for t in np.arange(8)*math.pi/4 + .4]; ce = atras(x, cy + y, .020)
            for i in range(8): m.cara([ce, o[i], o[(i + 1) % 8]], ho, color=CREMA, k=1.1, afuera=V(0, 0, -1))
    # el collar: cuentas grandes que descansan en los hombros y caen por encima de la gola
    kx, kz = (.80, .93) if ella else (1, 1); Q = np.array([(0, 1.150, -.232), (.150, 1.160, -.195), (.262, 1.150, -.050), (.262, 1.080, .130), (.190, .965, .272), (.090, .875, .335), (0, .845, .352)])*V(kx, 1, kz); Q = np.concatenate([Q, (Q*V(-1, 1, 1))[-2:0:-1]]); N_ = (30, 20, 12)[nivel]; fino = []
    for i in range(len(Q)):                                                                                                                                                   # curva cerrada que pasa por los puntos
        p0, p1, p2, p3 = (Q[(i + d) % len(Q)] for d in (-1, 0, 1, 2)); fino += [.5*((2*p1) + (p2 - p0)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (3*p1 - p0 - 3*p2 + p3)*t**3) for t in np.arange(8)/8]
    fino = np.array(fino + fino[:1]); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fino, axis=0), axis=1))]); r = s_[-1]/N_/2*.97; medio = s_[np.argmin(fino[:, 1])]
    for i in range(N_): t = (medio + i*s_[-1]/N_) % s_[-1]; p = V(*(np.interp(t, s_, fino[:, q]) for q in range(3))); g = i == 0; m.bola(p, r*(1.35 if g else 1.0), 'Pecho', (7, 6, 5)[nivel], (4, 3, 2)[nivel], **(dict(rol=ORO, k=1.6) if g else dict(color=MADERA if i % 3 else MADERA2, k=1.25)))
    b = fino[np.argmin(fino[:, 1])] + V(0, -r*1.2, .004)
    if nivel < 2: m.loft([ovalo(b + V(0, -y, 0), V(1, 0, 0), V(0, 0, 1), w, w, 6) for y, w in ((0, .008), (.012, .017), (.024, .012), (.090, .024))], 'Pecho', rol=lambda i, q: ORO if i == 0 else 0, k=lambda i, q: 1.6 if i == 0 else (1.2 if q % 2 else .85), color=ROJO)
    m.copiar('sin_armadura_%d' % nivel, lambda x: x in ('AntebrazoD', 'AntebrazoI'))


def punos(m, nivel, ella):
    """Vendas en los antebrazos y un puño de acero con remaches de oro en cada mano; los dedos y las garras quedan libres."""
    c = m.c; g = .93 if ella else 1.0
    for l, sg in (('D', 1), ('I', -1)):
        A, B = c.pos['Antebrazo' + l], c.pos['Mano' + l]; e = uni(B - A); La = np.linalg.norm(B - A); u, v = marco(e); ns = (12, 9, 6)[nivel]; h = 'Antebrazo' + l; ts = np.linspace(.40, 1.04, (12, 6, 3)[nivel]); r = lambda t: float(np.interp(t, (.4, .52, .66, .82, 1.04), (.118, .126, .121, .110, .092)))*(.985 if ella else 1.0)
        m.loft([ovalo(A + e*La*t + (u*.004 if i % 2 else -u*.004), u, v, r(t)*(1.02 if i % 2 else .985), r(t)*(1.0 if i % 2 else 1.02), ns, .13*i) for i, t in enumerate(ts)], h, color=CREMA, k=lambda i, q: (.98 if i % 2 else .80) - (.10 if (q + i) % 5 == 0 else 0), jit=.05)
        m.loft([ovalo(A + e*La*t, u, v, w*g, w*g, ns, .13) for t, w in ((.37, .118), (.385, .132), (.445, .136), (.46, .124))], h, rol=ORO, k=lambda i, q: (1.3, 1.85, 1.2)[i], tapas=(False, False))
        # la mano: d hacia los dedos, b el dorso, w el ancho
        W0, d = c.pos['Mano' + l], uni(c.pos['Dedos' + l] - c.pos['Mano' + l]); pa = V(*c.datos['palma'][l]); b = -uni(pa - d*(pa @ d)); w = np.cross(d, b); hm = 'Mano' + l; P = c.mallas['cuerpo_0']; Pm = P['POSITION'][P['JOINTS_0'][:, 0] == c.ix[hm]] - W0; am = (Pm @ w); bm = Pm @ b; ce = W0 + w*(am.max() + am.min())/2 + b*(bm.max() + bm.min())/2; hw, hb = np.ptp(am)/2*1.03, np.ptp(bm)/2*1.03; ld = float(np.percentile(Pm @ d, 88)); nm = (12, 8, 6)[nivel]
        m.loft([ovalo(ce + d*ld*t, w, b, hw*k_, hb*k_, nm, math.pi/nm, 2.8) for t, k_ in ((-.10, .93), (.0, 1.05), (.62, 1.10), (.70, 1.02))], hm, rol=lambda i, q: HOJA, k=lambda i, q: (1.05, 1.45 + (.35 if q % 3 == 0 else 0), 1.0)[i], tapas=(False, False))
        m.loft([ovalo(ce + d*ld*t, w, b, hw*k_, hb*k_, nm, math.pi/nm, 2.8) for t, k_ in ((-.16, .98), (-.12, 1.13), (.03, 1.14), (.07, 1.05))], hm, rol=OSCURA, k=lambda i, q: (1.2, 1.7, 1.2)[i], tapas=(False, False))
        caja = lambda t0, t1, x0, x1, z0, z1: [np.array([ce + d*ld*t + w*hw*x*s + b*hb*z for x, z, s in ((x0, z0, 1), (x1, z0, 1), (x1, z1, .84), (x0, z1, .84))]) for t in (t0, t1)]
        A_ = caja(.10, .84, -.86, .86, .95, 1.36); A_[0] = A_[0] + d*.0; m.loft([A_[0], A_[0]*.8 + A_[1]*.2 + b*.004, A_[1]*.8 + A_[0]*.2 + b*.004, A_[1]], hm, rol=HOJA, k=lambda i, q: (1.2, 1.35, 2.05, 1.6)[q])
        if nivel < 2:
            for x in (-.62, -.21, .21, .62): m.bola(ce + d*ld*.80 + w*hw*x + b*hb*1.36, (.0145*g, .0190*g, .0145*g), hm, 6, 3, eje=uni(b + d*.8), rol=ORO, k=1.75)
            m.bola(ce + d*ld*.34 + b*hb*1.40, (.024*g, .012*g, .024*g), hm, 8, 2, eje=b, rol=ORO, k=1.7)


COLGANTES = ()
def escribir(c, mallas, sal):
    """glb con el mismo esqueleto de modelo.glb y solo estas mallas."""
    j = c.j; N = j['nodes']; hu = [i for i, x in enumerate(N) if 'mesh' not in x]; nuevo = {v: i for i, v in enumerate(hu)}; nodos = []
    for i in hu: x = dict(N[i]); h = [nuevo[q] for q in x.get('children', []) if q in nuevo]; x.pop('children', None); nodos.append({**x, **({'children': h} if h else {})})
    bl, vistas, accs = bytearray(), [], []
    def pon(a, tipo, ct, destino=None, norm=False, lim=False):
        a = np.ascontiguousarray(a); bl.extend(b'\0'*(-len(bl) % 4)); vistas.append({'buffer': 0, 'byteOffset': len(bl), 'byteLength': a.nbytes, **({'target': destino} if destino else {})}); bl.extend(a.tobytes()); accs.append({'bufferView': len(vistas) - 1, 'componentType': ct, 'count': len(a) if a.ndim > 1 else a.size, 'type': tipo, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if lim else {})}); return len(accs) - 1
    ibm = pon(c.ibm.astype(np.float32), 'MAT4', 5126); mm = []; tri = {}
    for nom, m in mallas:
        k = m.n; J = np.zeros((k, 4), np.uint8); J[:, 0] = m.J; W = np.zeros((k, 4), np.uint8); W[:, 0] = 255; tri[nom] = len(m.I)
        at = {'POSITION': pon(np.array(m.P, np.float32), 'VEC3', 5126, 34962, lim=True), 'NORMAL': pon(np.array(m.N, np.float32), 'VEC3', 5126, 34962), 'COLOR_0': pon(np.round(np.array(m.C)*255).astype(np.uint8), 'VEC4', 5121, 34962, norm=True), 'JOINTS_0': pon(J, 'VEC4', 5121, 34962), 'WEIGHTS_0': pon(W, 'VEC4', 5121, 34962, norm=True), 'TEXCOORD_0': pon(np.array(m.U, np.float32), 'VEC2', 5126, 34962), 'TEXCOORD_1': pon(np.array(m.U2, np.float32), 'VEC2', 5126, 34962)}
        mm.append({'name': nom, 'primitives': [{'attributes': at, 'indices': pon(np.array(m.I, np.uint32).reshape(-1), 'SCALAR', 5125, 34963), 'material': 0}]}); nodos.append({'name': nom, 'mesh': len(mm) - 1, 'skin': 0})
    raices = [nuevo[q] for q in j['scenes'][0]['nodes'] if q in nuevo]; sk = j['skins'][0]; bl.extend(b'\0'*(-len(bl) % 4))
    g = {'asset': {'version': '2.0', 'generator': 'feralwars'}, 'scene': 0, 'scenes': [{'nodes': raices + list(range(len(hu), len(nodos)))}], 'nodes': nodos, 'skins': [{'joints': [nuevo[q] for q in sk['joints']], 'inverseBindMatrices': ibm, **({'skeleton': nuevo[sk['skeleton']]} if 'skeleton' in sk else {})}], 'materials': j['materials'][:1], 'meshes': mm, 'accessors': accs, 'bufferViews': vistas, 'buffers': [{'byteLength': len(bl)}]}
    t = json.dumps(g, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); open(sal, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(t) + len(bl)) + struct.pack('<II', len(t), 0x4e4f534a) + t + struct.pack('<II', len(bl), 0x004e4942) + bytes(bl)); return tri


def retrato(ruta, sale, W=226, H=383, M=6):
    """Lo mismo que maine_coon_retrato.py, sin OpenCV: el tamaño y el borde oscuro de los retratos de las demás razas."""
    from PIL import Image, ImageFilter
    a = Image.open(ruta).convert('RGBA'); a = a.crop(a.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()); e = min((W - 2*M)/a.width, (H - 2*M)/a.height)*2; q = np.asarray(a, np.float32)/255; q = np.concatenate([q[..., :3]*q[..., 3:], q[..., 3:]], 2)
    chico = lambda x, w, h: np.stack([np.asarray(Image.fromarray(x[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)], 2).clip(0, 1); p = chico(q, round(a.width*e), round(a.height*e)); L = np.zeros((H*2, W*2, 4), np.float32); y, x = H*2 - M*2 - p.shape[0], (W*2 - p.shape[1])//2; L[y:y + p.shape[0], x:x + p.shape[1]] = p
    borde = np.asarray(Image.fromarray((L[..., 3]*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(.9)), np.float32)/255; f = L[..., 3]; ab = np.maximum(borde, f); o = chico(np.dstack([L[..., :3] + np.array([30, 28, 38], np.float32)/255*(ab - f)[..., None], ab]).astype(np.float32), W, H)
    o[..., :3] = np.where(o[..., 3:] > .004, o[..., :3]/np.maximum(o[..., 3:], .004), 0); Image.fromarray((o.clip(0, 1)*255).round().astype(np.uint8), 'RGBA').save(sale)


def main():
    global COLGANTES
    r = next((a[10:] for a in sys.argv if a.startswith('--retrato=')), None)
    if r: return retrato(r, sys.argv[-1])
    for nom, ella in (('gato_maine_coon', False), ('gato_maine_coon_hembra', True)):
        t0 = time.time(); car = os.path.join(RAIZ, 'arte3d', 'vivos', nom); c = Cuerpo(car); d = c.mallas['arma_0']; COLGANTES = {c.nombres[q] for q in np.unique(d['JOINTS_0'][:, 0])} - {'Mandoble'}; L = []
        for nivel in range(3):
            for que, f in (('arma_samurai', lambda m: katana(m, nivel)), ('casco_samurai', lambda m: cuernos(m, nivel)), ('arma_monje', lambda m: punos(m, nivel, ella)), ('armadura_monje', lambda m: tunica(m, nivel, ella))): m = Malla(c); f(m); L.append((f'{que}_{nivel}', m))
        sal = os.path.join(car, 'clases.glb'); tri = escribir(c, L, sal); print(nom, sorted(COLGANTES), tri, os.path.getsize(sal)//1024, 'KB', '%.1f s' % (time.time() - t0))

if __name__ == '__main__': main()
