"""El cuerpo de Ocho ya vestido y en su postura: piel pintada, manos con sogas, pies, cola, pantalón de seda, guirnalda, cintillo y brazaletes.

Figura(p, ...) resuelve la postura y deja las caras puestas en el mundo (f.mundo) y las piezas rígidas (f.rig: hueso -> Modelo)."""
from tigre_cabeza import *
from tigre_formas import _f
from fino import _patron
import patas_finas, pantalon_fino, adornos_finos
def tine(B, P, N, trazos, az, a_hu=None):
    """Pinta las rayas sobre el pelo ya puesto: cada pedacito de mechón toma tinta según DÓNDE está, no según dónde nace. El borde queda de pincel: neto, con algún pelo que se salvó."""
    if not trazos: return [B]
    n = len(P); k = len(B.F)//n; c = B.V.astype(float)[B.F].mean(1); i = np.repeat(np.arange(n), k); q = c - N[i]*((c - P[i])*N[i]).sum(1, keepdims=True); e = 1.0
    if a_hu is not None: q, e = a_hu(q)
    salva = az.normal(0, .0011, n)[i]/e + az.normal(0, .0005, len(q))/e; adentro = np.zeros(len(q), bool); luz = np.zeros(len(q), bool)
    for tr, lu in trazos:
        cerca = np.nonzero(np.linalg.norm(q - tr.c, axis=1) < tr.r)[0]
        if len(cerca): si = cerca[tr.g(q[cerca]) + salva[cerca] > 0]; adentro[si] = True; luz[si] = lu
    seg = np.tile(_patron((B.V.shape[0]//n - 1)//3)[1], n); f = (seg/max(1, seg.max()))[:, None]; to = az.uniform(0, 1, n)[i][:, None]; ti = mz(np.asarray(TI2), mz(np.asarray(TI1), np.asarray(TI0), .35 + .65*to), .25 + .75*f); sal = [Bloque(B.V, B.F[~adentro], B.C[~adentro], B.mat)]; a = adentro & ~luz
    if a.any(): sal.append(Bloque(B.V, B.F[a], ti[a], 'Tinta'))
    if luz.any(): sal.append(Bloque(B.V, B.F[luz], np.broadcast_to(np.asarray(OR1), (int(luz.sum()), 3)), 'TintaLuz'))
    return sal
PASO = .0102                                                                                 # distancia entre raíces del pelo corto
Q_ = 1.38                                                                                    # la ropa y los adornos crecen con el cuerpo de mob

def figura_tris(P, U, A):
    """Anillos -> triángulos (n, 3, 5): x, y, z, u, ángulo."""
    n = len(A); A2 = np.append(A, A[0] + TAU); T = []; Q = np.concatenate([P, np.broadcast_to(np.array(U)[:, None, None], (len(U), n, 1)), np.broadcast_to(np.array(A)[None, :, None], (len(U), n, 1))], 2); Q = np.concatenate([Q, np.concatenate([P[:, :1], np.array(U)[:, None, None], np.full((len(U), 1, 1), A2[-1])], 2)], 1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]; T = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 5), np.stack([a, c, d], 2).reshape(-1, 3, 5)]); return T
def orienta(T, tubo):
    """Las normales hacia afuera del tubo."""
    c = T[..., :3].mean(1); C, _, _ = tubo._en(T[..., 3].mean(1)); N = np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]); m = (N*(c - C)).sum(1) < 0; T[m] = T[m][:, ::-1]; return T

class Figura:
    def __init__(s, p, luz=(), gesto=None, cola=None, viento=(0, 0, 0), sin=(), semilla=5, dedos=None, rayas=True, cintas=None):
        """luz: qué partes tiene encendidas ('punoD', 'codoI', 'rodillaD', 'canillaI', 'cara', 'torso', 'cola' o 'todo'). viento: hacia dónde vuela lo suelto. cola: puntos en el mundo."""
        s.cintas = cintas; s.p, s.luz, s.g, s.viento, s.sin = p, luz, dict(gesto or {}), np.asarray(viento, float), sin; s.H = resuelve(p); s.M = musculos(s.H); s.T = partes(s.H, s.M); s.m = ModeloFino('ocho', semilla); materiales(s.m); s.m.pieza('mundo', (0, 0, 0)); s.rig = {}; s.az = random.Random(semilla); s.pts_cola = cola
        s.piel(); s.manos(); s.pies()
        if 'cola' not in sin: s.cola()
        if 'ropa' not in sin: s.pantalon(); s.brazaletes(); s.sogas(); s.tobilleras()
        s.manos_grandes()
        if 'ropa' not in sin and 'trofeos' not in sin: s.trofeos()
        if 'guirnalda' not in sin: s.guirnalda()
        if 'cabeza' not in sin: s.cabeza_()
        s.pechera()
    # ---------------------------------------------------------- ayudas
    def pieza(s, hueso, nombre=None):
        """Modelo para algo rígido que cuelga de un hueso (se modela en reposo)."""
        n = nombre or hueso
        if n not in s.rig: m = ModeloFino(n, len(s.rig) + 11); materiales(m); m.pieza('x', (0, 0, 0)); s.rig[n] = (hueso, m)
        return s.rig[n][1]
    def encendida(s, q): return 'todo' in s.luz or q in s.luz
    def pon(s, T, col, mat, jit=.035):
        for t in T:
            p = t[:, :3]; n = np.cross(p[1] - p[0], p[2] - p[0]); a = np.linalg.norm(n)
            if a < 1e-11: continue
            n = n/a; s.m.cara(p, n, np.clip(np.asarray(col(t, n) if callable(col) else col)*(1 + s.az.uniform(-jit, jit)), 0, 1), mat)
    def listas(s):
        """Todo lo que hay que dibujar, para a_blender.guarda."""
        L = [(s.m.piezas['mundo']['caras'], I3, 0, 0, 1)]
        for h, m in s.rig.values(): x0 = s.H.P[h]; L.append((m.piezas['x']['caras'], s.H.W[h], x0, s.H.pos[h], 1))
        return L
    # ---------------------------------------------------------- piel con rayas
    def parte_(s, k, U, n, crema_, rayas):
        """Pinta un tubo: crema_(u, a) > 0 donde va claro; rayas: [(grupo, [(u, a)...], ancho, perfil)]."""
        t = s.T[k]; A = TAU*(np.arange(n) + .5)/n; uu, aa = np.meshgrid(U, A, indexing='ij'); P = t.punto(uu, aa); T = orienta(figura_tris(P, U, A), t); az = random.Random(hash(k) % 97); base = {i: 1 + az.uniform(-.04, .04) for i in range(400)}
        tr = []
        for g, Q, w, pf in rayas: Q = np.array(Q, float); x = np.linspace(0, 1, 15); q = np.stack([curva_(np.linspace(0, 1, len(Q)), Q[:, i], x) for i in (0, 1)], 1); tr.append(TP.Trazo(t.punto(q[:, 0], q[:, 1]), [w*(1.42 if k[0] != 'P' else 1.02)*pf(v) for v in x], g))
        T0 = T; luces = [s.encendida(q.nombre) for q in tr]
        if tr:
            T, R = TP.pinta(T, tr, .013)
            for lu, r in zip(luces, R): s.pon(r, lambda t_, n_: OR1 if lu else TI2, 'TintaLuz' if lu else 'Tinta', .02)
        G = crema_(T[..., 3], (T[..., 4] + TAU) % TAU); a, b = TP.corta(T, G); s.pon(a, lambda t_, n_: crema(n_)*.74, 'Pelo'); s.pon(b, lambda t_, n_: pelo(n_)*.70, 'Pelo'); s.pelaje(k, T0, crema_, list(zip(tr, luces)))
        if k[0] == 'B': s.hombro(P)
    def hombro(s, P):
        """Cierra el nacimiento del brazo con una cúpula peluda: con el brazo abajo se veía el tubo abierto."""
        from cara_fina import rejilla
        c = P[0].mean(0); e = uni(c - P[3].mean(0)); R = float(np.linalg.norm(P[0] - c, axis=1).mean()); t = np.linspace(0, math.pi/2 - .03, 9); G = np.array([c + (P[0] - c)*math.cos(x) + e*R*.62*math.sin(x) for x in t]); B = rejilla(G, NA2*.70, 'Pelo', False, True); caras = s.m.piezas['mundo']['caras']; caras.append(B); T = B.V.astype(float)[B.F]; az = np.random.default_rng(41); X, _ = siembra(T, PASO, az); N = nr(X - (c - e*R*.35)); s.mata(caras, X, N, (X - c) - e*R*.9, np.full(len(X), .046), False, az)
    def pelaje(s, k, T, crema_, trazos):
        """El pelo corto de una parte: nace en la piel y sigue el cuerpo; más largo en el lomo, el codo y atrás de la canilla. Las rayas se pintan encima del pelo, como hizo Tinta."""
        t = s.T[k]; az = np.random.default_rng(sum(map(ord, k)) + 3); largo_t = float(np.linalg.norm(np.diff(t.C, axis=0), axis=1).sum()); q0, pi = k[0], math.pi; dA = lambda a, c: np.abs((a - c + pi) % TAU - pi); X, _ = siembra(T, PASO, az); u, a = X[:, 3], X[:, 4]
        if q0 == 'T': ok = u > .245; tope = (u - .245)*largo_t
        elif q0 == 'B': ok = (u < .715) & ~((u > .257) & (u < .289)); tope = np.where(u < .257, .266 - u, .728 - u)*largo_t
        else: ru = .475 - .185*np.exp(-(((a + pi) % TAU - pi)/.40)**2); ok = (u > ru - .13) & (u < .893); tope = np.where(u < ru, .030, (.900 - u)*largo_t)
        u, a, tope = u[ok], a[ok], tope[ok]; P, N = t.punto(u, a, True); C0, ex, ey = t._en(np.clip(u - .01, 0, 1)); C1, _, _ = t._en(np.clip(u + .01, 0, 1)); eje = nr(C1 - C0); C_, ex, ey = t._en(u); vu = -ex*np.sin(a)[:, None] + ey*np.cos(a)[:, None]; s1 = np.sin(a); c1 = np.cos(a)
        if q0 == 'T': d = -eje + vu*(-.22*np.sign(np.cos(a))*np.abs(c1)*(s1 > 0) + .15*np.sign(c1)*(s1 < 0))[:, None]; L = np.interp(u, (.24, .40, .60, .80, 1), (.036, .038, .042, .058, .085))*np.where(s1 < -.3, 1.22, 1.0)*np.where((dA(a, pi/2) < .5) & (u > .60), 1.20, 1.0)
        elif q0 == 'B': d = eje + vu*(.42*c1)[:, None]; L = np.interp(u, (0, .25, .45, .60, .73), (.046, .038, .040, .040, .036)) + .050*np.exp(-(dA(a, pi/2)/.55)**2)*np.exp(-((u - .56)/.10)**2); L = np.where(s1 < -.4, L*.8, L)
        else: d = eje + vu*(-.34*c1)[:, None]; L = np.interp(u, (.2, .5, .7, .9), (.042, .038, .034, .032)) + .050*np.exp(-(dA(a, -pi/2)/.60)**2)*np.exp(-((u - .74)/.13)**2)
        hondo = np.clip(s.M.f(P + N*.034, t.g)/.034, 0, 1); s.mata(s.m.piezas['mundo']['caras'], P, N, d, np.minimum(L, np.maximum(.012, tope)), crema_(u, (a + TAU) % TAU) > 0, az, trazos=trazos, hondo=hondo)
    def mata(s, donde, P, N, d, L, claro, az, grueso=1.0, cols=None, trazos=(), a_hu=None, mat='Pelo', hondo=None):
        """Tres capas: pelusa corta abajo, el pelo parejo y, más ralos, pelos finos y largos que se escapan: son los que hacen el borde suave. claro: cuáles son crema. trazos: [(Trazo, encendido)] que se pintan por encima."""
        n = len(P)
        if not n: return
        d = gira(tangente(d, N), N, az.normal(0, .20, n) + .24*ruido(P, 3.1, 1)); ma = ruido(P, 4.2, 5) + az.normal(0, .55, n); y = N[:, 1:2]; claro = np.broadcast_to(claro, (n,))[:, None]
        if cols is not None: c0, c1 = cols
        else:
            b = mz(CR2, CR1, np.clip(.62 + .4*y + .30*ma[:, None], 0, 1)); e = mz(mz(NA3, NA1, np.clip(.60 + .42*y + .22*ma[:, None], 0, 1)), NA0, np.clip(.16*ma[:, None] + .25*np.clip(y*1.5 - .4, 0, 1), 0, .5))
            c0 = np.where(claro, b*.66, e*.62); c1 = np.where(claro, mz(b, CR0, np.clip(.45 + .25*ma[:, None], 0, 1)), mz(e, NA0, np.clip(.22 + .22*ma[:, None], 0, .7)))
        if hondo is not None: q = (.52 + .48*hondo**1.3)[:, None]; c0, c1 = c0*q, c1*(.45 + .55*q)          # los surcos entre músculos, más oscuros: que se lean aunque los tape el pelo
        gr = np.broadcast_to(np.asarray(grueso, float), (n,)); L = L*np.clip(1 + az.normal(0, .17, n), .6, 1.5); w = .0045*gr*np.clip(1 + az.normal(0, .24, n), .5, 1.7); al = az.uniform(.18, .44, n)[:, None]; g = -N*al*.72 + V(0, -.05, 0)
        capas = [(np.arange(n), mechones(P - N*.0016, d + N*al, N, L, w, w*1.05, c0, c1, g=g, mat=mat))]; j = np.nonzero(az.random(n) < .34)[0]; m = len(j)
        if m: al = az.uniform(.30, .66, m)[:, None]; capas.append((j, mechones(P[j] - N[j]*.003, gira(d[j], N[j], az.normal(0, .27, m)) + N[j]*al, N[j], L[j]*az.uniform(1.10, 1.45, m), .0021*gr[j], .0020*gr[j], c0[j]*1.15, np.minimum(1, c1[j]*1.12), g=-N[j]*al*.55 + V(0, -.12, 0), U=(0, .5), perfil=(1, .85), mat=mat)))
        for j, B in capas: donde.extend(tine(B, P[j], N[j], trazos, az, a_hu))
    def piel(s):
        pi = math.pi; dA = lambda a, c: np.abs((a - c + pi) % TAU - pi); zz = lambda u, f=46, h=.085: h*np.abs((u*f) % 1 - .5)*2          # borde en zigzag, como pelo
        # tronco: ex = +x, ey = adelante (pi/2); rayas de a pares que bajan del lomo a los flancos
        R = [];
        if True:
            for sg in (1, -1):
                A = lambda g: (pi/2 - sg*math.radians(g)) % TAU          # g: grados desde el frente (0) hacia el costado (90) y la espalda (180)
                def ang(L): # sin saltos de vuelta entera
                    q = np.unwrap([A(g) for _, g in L]); return [(u, a) for (u, _), a in zip(L, q)]
                R += [('torso', ang(L), w, pf) for L, w, pf in (
                    ([(.795, 172), (.765, 130), (.735, 92), (.715, 66)], .021, ANCHA), ([(.715, 168), (.680, 126), (.655, 92), (.640, 58)], .023, ANCHA), ([(.640, 170), (.600, 128), (.565, 94), (.548, 60)], .024, ANCHA), ([(.560, 172), (.515, 130), (.480, 98), (.462, 66)], .022, ANCHA), ([(.480, 170), (.430, 126), (.395, 96), (.380, 62)], .021, ANCHA), ([(.400, 172), (.350, 130), (.318, 98), (.300, 66)], .020, ANCHA), ([(.320, 172), (.275, 134), (.245, 100)], .019, ANCHA),
                    ([(.690, 46), (.672, 34), (.668, 20)], .012, CUNA), ([(.500, 48), (.492, 34), (.494, 24)], .010, CUNA), ([(.415, 48), (.408, 36), (.412, 26)], .010, CUNA))]
        s.parte_('T', np.linspace(.03, .985, 84), 64, lambda u, a: np.interp(u, (0, .20, .45, .62, .75, 1), (.60, .62, .64, .82, .86, 1.10)) + zz(u) - dA(a, pi/2), R)
        for l in 'DI':
            # brazo: a = pi/2 afuera y atrás; claro por dentro
            R = []; q = lambda u, a0, a1, inc=.02: [(u + inc, pi/2 + a0), (u + inc*.2, pi/2 + a0*.35), (u - inc*.5, pi/2 + a1*.45), (u - inc, pi/2 + a1)]
            for u, g, w in ((.115, 'hombro', .021), (.205, 'hombro', .021), (.330, 'codo', .020), (.415, 'codo', .019), (.500, 'codo', .018), (.590, 'codo', .017), (.680, 'puno', .016)): R.append((g + l, q(u, *((-2.25, 2.15) if g == 'hombro' else (-1.75, 1.55))), w, CUNA))
            s.parte_('B' + l, np.linspace(0, 1, 66), 36, lambda u, a: .50 + zz(u, 26, .16) - dA(a, 3*pi/2) - .9*np.maximum(0, .22 - u)*4, R)
            # pierna: a = 0 afuera, pi/2 adelante; claro por dentro (pi)
            R = []; q = lambda u, a0, a1, inc=.018: [(u + inc, a0), (u, a0*.4), (u - inc*.3, a1*.45), (u + inc*.3, a1)]
            for u, g, w in ((.235, 'muslo', .028), (.330, 'muslo', .027), (.425, 'rodilla', .025), (.515, 'rodilla', .023), (.620, 'canilla', .023), (.715, 'canilla', .023), (.805, 'canilla', .020), (.885, 'canilla', .016)): R.append((g + l, q(u, 1.95, -1.75) if l == 'D' else [(uu, aa) for uu, aa in q(u, 1.95, -1.75)], w, CUNA))
            s.parte_('P' + l, np.linspace(.02, 1, 78), 40, lambda u, a: .62 + zz(u, 30, .16) - dA(a, pi), R)
    # ---------------------------------------------------------- manos: puño con sogas o mano abierta
    def manos(s): patas_finas.manos(s)
    def sogas(s):
        """Kard chuek: la soga que protege los nudillos y le amarra las garras. Vueltas en el antebrazo, la muñeca y la palma."""
        for l, sg in (('D', 1), ('I', -1)):
            t = s.T['B' + l]; az = random.Random(31 + sg); A = np.linspace(0, TAU, 25)
            for i, u in enumerate(np.linspace(.735, .985, 9)):
                inc = .006*(1 if i % 3 else -1.6); P, N = t.punto(u + inc*np.sin(A + i*.8), A, True); soga(s.m, list(P + N*.0105), .0148, cols=(SO0, SO1, SO1) if i % 4 else (SO1, SO2, SO1), n=5)
            for i, (u0, a0) in enumerate(((.735, 1.0), (.75, 2.6))):                     # puntas sueltas
                p, n = t.punto(np.array([u0]), np.array([a0]), True); q = p[0] + n[0]*.018; v = s.viento*.5 + V(0, -.6, 0) + n[0]*.45; P = [q + uni(v)*.150*x*(1 + .3*i) + V(math.sin(x*4 + i)*.010, -.02*x*x, 0) for x in np.linspace(0, 1, 7)]; soga(s.m, P, .0110); patas_finas.nudo(s.m.piezas['mundo']['caras'], P[-1] - uni(P[-1] - P[-2])*.006, uni(P[-1] - P[-2]), .0150, .0085, (SO0, SO1, SO1)); patas_finas.deshilacha(s.m.piezas['mundo']['caras'], P[-1], P[-1] - P[-2], .0125, .060, (SO0, SO1, SO2), n=60)
            d, n, tt = EJES_MANO[l]; W_ = K0['Mano' + l]; m = s.pieza('Mano' + l)
            for x, a, b in ((.018, .040, .043), (.034, .040, .047), (.050, .040, .052), (.066, .040, .055), (.081, .039, .055)): soga(m, [W_ + d*(x + .006*math.sin(q + x*60)) + (n*math.cos(q)*a + tt*math.sin(q)*b)*1.02 for q in np.linspace(0, TAU, 19)], .0092)
            for sl in (1, -1): soga(m, [W_ + d*(.012 + .080*w) - n*(.036 + .008*math.sin(w*pi_)) + tt*sl*(-.040 + .080*w) for w in np.linspace(0, 1, 9)], .0088, cols=(SO0, SO1, SO2))          # cruz en el dorso
            md = s.pieza('Dedos' + l); D0 = K0['Dedos' + l]
            for x, a, b in ((-.004, .027, .060), (.013, .026, .061), (.030, .0255, .060)): soga(md, [D0 + d*(x + .003*math.sin(q*2 + x*90)) + n*math.cos(q)*a + tt*math.sin(q)*b for q in np.linspace(0, TAU, 21)], .0092, cols=(SO0, SO0, SO1))
            for i, c in enumerate((.040, .0135, -.0135, -.039)): patas_finas.nudo(md.piezas['x']['caras'], D0 + tt*c - n*.0325 + d*.010, -n, .0112, .0044, (SO0, SO1, SO0))          # un nudo por nudillo, como caracol
    def manos_grandes(s):
        for h, m in s.rig.values():
            if h[:-1] in ('Mano', 'Dedos', 'Puntas', 'Pulgar'):
                a, b = K0['Mano' + h[-1]], K['Mano' + h[-1]]
                cada(m.piezas['x']['caras'], lambda q: b + (q - a)*GM)
    # ---------------------------------------------------------- pies de tigre
    def pies(s): patas_finas.pies(s)
    def tobilleras(s): adornos_finos.tobilleras(s)
    # ---------------------------------------------------------- cola: la punta es un pincel mojado
    def cola(s): patas_finas.cola(s)
    # ---------------------------------------------------------- pantalón de seda
    def pantalon(s): pantalon_fino.pantalon(s)
    # ---------------------------------------------------------- brazaletes, guirnalda y cintillo
    def brazaletes(s): adornos_finos.brazaletes(s)
    def trofeos(s): adornos_finos.trofeos(s)
    def guirnalda(s): adornos_finos.guirnalda(s)
    def pechera(s):
        t = s.T['T']; az = random.Random(19); pi = math.pi
        for j, (u, L, n_, ab, c0, c1) in enumerate(((.800, .100, 6, .95, CR1, CR0), (.765, .105, 7, 1.0, CR2, CR1), (.850, .105, 7, 1.25, CR1, CR0), (.900, .100, 7, 1.5, CR1, CR0))):
            for i in range(n_): a = pi/2 + ab*(2*(i + .25*(j % 2))/(n_ - 1) - 1); p, n = t.punto(np.array([u]), np.array([a]), True); R = s.H.W['Torso']; s.m.mechon(p[0] - n[0]*.014, uni(R @ V(0, -1, .25) + n[0]*.35), L*1.42*az.uniform(.85, 1.15), .050, .022, c0, c1, arriba=n[0], dobla=(0, -.10, 0), quilla=.45, perfil=MECHA)
        for j, (u, L, n_, ab) in enumerate(((.865, .125, 7, 1.5), (.815, .120, 7, 1.35))):
            for i in range(n_): a = -pi/2 + ab*(2*(i + .25*(j % 2))/(n_ - 1) - 1); p, n = t.punto(np.array([u]), np.array([a]), True); R = s.H.W['Torso']; c0, c1 = ((NA3, NA1), (NA2, NA0), (TI1, TI0))[(i*2 + j) % 3]; s.m.mechon(p[0] - n[0]*.017, uni(R @ V(0, -1, -.15) + n[0]*.32), L*1.42*az.uniform(.85, 1.15), .062, .025, c0, c1, arriba=n[0], dobla=(0, -.12, 0), quilla=.45, perfil=MECHA)
    def cabeza_(s):
        m = ModeloFino('cabeza', 3); materiales(m); lu = s.encendida('cara'); cabeza(m, s.g); boca = s.g.get('boca', 0.0); H = s.H
        if lu:
            for f in m.piezas['Cabeza_']['caras']:
                if isinstance(f, Bloque):
                    if f.mat == 'Tinta': f.mat = 'TintaLuz'; f.C = np.broadcast_to(np.asarray(OR1, np.float32), f.C.shape)
                elif f[3] == 'Tinta': f[3] = 'TintaLuz'; f[2] = OR1
        if s.encendida('chueca') and not lu:          # solo la de la risa
            C_ = m.piezas['Cabeza_']['caras']
            for f in [x for x in C_ if isinstance(x, Bloque) and x.mat == 'Tinta']: q = (f.V[f.F].mean(1) - HC)/HU; j = (q[:, 0] < -.45) & (-.42 < q[:, 1]) & (q[:, 1] < -.02) & (q[:, 2] > -.15); C_.append(Bloque(f.V, f.F[j], np.broadcast_to(OR1, (int(j.sum()), 3)), 'TintaLuz')); f.F, f.C = f.F[~j], f.C[~j]
            for f in solo_caras(C_):
                q = (f[0].mean(0) - HC)/HU
                if f[3] == 'Tinta' and q[0] < -.45 and -.42 < q[1] < -.02 and q[2] > -.15: f[3] = 'TintaLuz'; f[2] = OR1
        c = s.pieza('Cabeza'); c.piezas['x']['caras'] = m.piezas['Cabeza_']['caras']; q = s.pieza('Mandibula', 'Mand'); q.piezas['x']['caras'] = m.piezas['Mandibula_']['caras']; H.pone('Mandibula', K['Mandibula'], H.W['Cabeza'] @ giro(x=boca), H.lleva('Cabeza', K['Mandibula']))
        if 'cintillo' not in s.sin: s.cintillo(c)
    def cintillo(s, m): adornos_finos.cintillo(s, m)
pi_ = math.pi
class Bulto_(Bulto):
    """Bulto en medidas del modelo (sin la escala de la cabeza), para manos, pies y la compañera."""
    def huevo(s, c, r, R=I3, resta=False): (s.R if resta else s.A).append((0, np.asarray(c, float), np.asarray(R, float), np.asarray(r, float)*np.ones(3), 0, 0))
    def cono(s, a, ra, b, rb): s.A.append((1, np.asarray(a, float), np.asarray(b, float), None, ra, rb))
    def a(s, m, caras, col, mat='Pelo', paso=None, jit=.04, corte=None):
        L = [(q[1] - q[3].max(), q[1] + q[3].max()) if q[0] == 0 else (np.minimum(q[1], q[2]) - max(q[4], q[5]), np.maximum(q[1], q[2]) + max(q[4], q[5])) for q in s.A]; lo = np.min([q[0] for q in L], 0) - .02; hi = np.max([q[1] for q in L], 0) + .02; T = s.malla((lo, hi), paso=paso or float((hi - lo).max())/34, caras=caras, espejo=False); az = random.Random(6)
        for reg, c2, m2 in (corte or ()):
            x, T = TP.corta(T, reg(T.reshape(-1, 3)).reshape(-1, 3)); s._pone(m, x, c2, m2, az, jit)
        s._pone(m, T, col, mat, az, jit)
    @staticmethod
    def _pone(m, T, col, mat, az, jit):
        for t in T:
            n = np.cross(t[1] - t[0], t[2] - t[0]); a = np.linalg.norm(n)
            if a > 1e-12: n = n/a; m.cara(t, n, np.clip(np.asarray(col(t.mean(0), n) if callable(col) else col)*(1 + az.uniform(-jit, jit)), 0, 1), mat)
