"""Los adornos de Ocho de cerca: los collares de los que venció (con su nombre grabado), brazaletes, tobilleras, la guirnalda de flores y el cintillo."""
from ropa_fina import *
from PIL import Image, ImageDraw, ImageFont
_L = {}
FUENTE = next((p for p in ('/usr/share/fonts/truetype/Montserrat.ttf', os.path.join(os.path.dirname(os.environ.get('MOTOR', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'juego/fuentes/Montserrat.ttf')) if os.path.exists(p)), None)
def letras(texto, alto=90):
    """Texto -> tiras (x0, x1, y0, y1) con el alto de la letra = 1, centrado."""
    if texto in _L: return _L[texto]
    f = ImageFont.truetype(FUENTE, alto) if FUENTE else ImageFont.load_default()
    try: f.set_variation_by_axes([800])
    except Exception: pass
    x0, y0, x1, y1 = f.getbbox(texto); im = Image.new('L', (x1 - x0 + 4, y1 - y0 + 4)); ImageDraw.Draw(im).text((2 - x0, 2 - y0), texto, font=f, fill=255); a = np.array(im) > 128; h, w = a.shape; R = []
    for y in range(h):
        d = np.diff(np.concatenate([[0], a[y].astype(int), [0]])); R += [((i - w/2)/h, (j - w/2)/h, .5 - (y + 1)/h, .5 - y/h) for i, j in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])]
    _L[texto] = (np.array(R), w/h); return _L[texto]
def graba(caras, c, ex, ey, n, alto, texto, col, mat='Tinta', ancho=None):
    """Escribe sobre una chapa: c centro, ex a la derecha, ey arriba, n hacia afuera."""
    R, w = letras(texto); k = alto if ancho is None else min(alto, ancho/w); P = c + n*.0006 + np.stack([ex*(a*k)[:, None] + ey*(b*k)[:, None] for a, b in ((R[:, 0], R[:, 2]), (R[:, 1], R[:, 2]), (R[:, 1], R[:, 3]), (R[:, 0], R[:, 3]))], 1); F = np.array([(0, 1, 2), (0, 2, 3)]); caras.append(Bloque(P, F[None] + (np.arange(len(R))*4)[:, None, None], np.broadcast_to(np.asarray(col, float), (len(R)*2, 3)), mat))
def esfera(c, r, col, mat, nb=16, na=26, eje=Y, liso=True):
    S, N = marco(eje); b, a = np.meshgrid(np.linspace(.02, math.pi - .02, nb), TAU*np.arange(na)/na, indexing='ij'); r = np.asarray(r, float)*np.ones(3); return rejilla(np.asarray(c, float) + S*(np.cos(a)*np.sin(b)*r[0])[..., None] + uni(eje)*(np.cos(b)*r[1])[..., None] + N*(np.sin(a)*np.sin(b)*r[2])[..., None], col, mat, liso, True)
def anillo(caras, c, eje, R, r, col, mat='Oro', n=40, k=9, ry=None, arriba=Y, onda=0, ancho=1.0):
    """Aro suave; onda: cuántos gajos tiene labrados."""
    S, N = marco(eje, arriba); a, b = np.meshgrid(TAU*np.arange(n)/n, TAU*np.arange(k)/k, indexing='ij'); ry = R if ry is None else ry; o = nr(S*(np.cos(a)*ry)[..., None] + N*(np.sin(a)*R)[..., None]); q = r*(1 + (.22*np.cos(a*onda) if onda else 0)); P = np.asarray(c, float) + S*(np.cos(a)*R)[..., None] + N*(np.sin(a)*ry)[..., None] + o*(np.cos(b)*q)[..., None] + uni(eje)*(np.sin(b)*q*ancho)[..., None]; P = np.concatenate([P, P[:1]]); caras.append(rejilla(P, col, mat, True, True))
def chapa(caras, F, f, g, col, mat='Oro', borde=None, canto=.0022):
    """Placa con el canto redondeado a partir de un contorno F [(x, y)]; f(x, y, z) -> mundo; g: grosor."""
    F = np.array(F, float); ce = F.mean(0); d = F - ce; L = np.linalg.norm(d, axis=1, keepdims=True); A = []
    for enc, z in ((1.0, -1.0), (.55, -1.0), (0, -.62), (0, .62), (.55, 1.0), (1.0, 1.0)): A.append([f(*(ce + (q - q/l*canto*enc*1.6)), z*g/2) for q, l in zip(d, L)])
    A = [[f(*ce, -g/2)]*len(F)] + A + [[f(*ce, g/2)]*len(F)]; caras.append(rejilla(np.array(A), col, mat, False, True))
    if borde is not None: P = np.array([f(*(ce + q*.86), g/2 + .0003) for q in d]); caras.append(tubos(np.concatenate([P, P[:1]])[None], .0011, np.asarray(borde)[None], mat, 6))
def collar(caras, c, la, ab, fr, r, c0, c1, que, nombre, az):
    """Un collar de verdad: correa de cuero con costura, hoyitos, hebilla, tachas, argolla, el colgante y la chapa con el nombre."""
    n = 96; A = np.linspace(0, TAU, n + 1); o = la*np.cos(A)[:, None] + ab*np.sin(A)[:, None]; an, gr = .0150, .0046; k = 12; b = TAU*np.arange(k)/k; pr = np.sign(np.cos(b))*np.abs(np.cos(b))**.45*gr; pz = np.sign(np.sin(b))*np.abs(np.sin(b))**.55*an; on = .0011*np.sin(A*3 + 1) + .0008*np.sin(A*7); P = c + o[:, None]*(r + on[:, None] + pr[None])[..., None] + fr*pz[None, :, None]; caras.append(rejilla(P, lambda q, m, i, j: mz(np.asarray(c1), np.asarray(c0), np.clip(.45 + .5*m[:, 1:2] + .25*ruido(q, 30, 2)[:, None], 0, 1))*(1 - .22*(np.abs(np.sin(b[j % k])) > .9))[:, None], 'CueroCollar', True, True))
    m = 58; a = TAU*(np.arange(m) + .5)/m; hebra = lambda a, z: c + (la*np.cos(a)[:, None] + ab*np.sin(a)[:, None])*(r + gr + .0009) + fr*z          # costura
    for z in (-an*.72, an*.72): Q = np.stack([hebra(a - .030, z) - 0, hebra(a, z) + (la*np.cos(a)[:, None] + ab*np.sin(a)[:, None])*.0007, hebra(a + .030, z)], 1); caras.append(tubos(Q, .00105, CR0[None]*az.uniform(.86, 1.0, m)[:, None], 'Tela', 5))
    for q in (2.05, 2.45, 2.85, 5.3, 5.7): d = la*math.cos(q) + ab*math.sin(q); caras.append(esfera(c + d*(r + gr + .0006), (.0050, .0034, .0050), oro_v, 'Oro', 8, 16, d))          # tachas
    q0 = 4.3; d = la*math.cos(q0) + ab*math.sin(q0); tn = -la*math.sin(q0) + ab*math.cos(q0); e = c + d*(r + gr + .0026); F = [(math.copysign(abs(math.cos(t))**.35, math.cos(t))*.0150, math.copysign(abs(math.sin(t))**.35, math.sin(t))*.0205) for t in np.linspace(0, TAU, 41)]; caras.append(tubos(np.array([e + tn*x + fr*y for x, y in F])[None], .0026, np.asarray(OR1)[None], 'Oro', 8)); caras.append(tubos(np.array([e - tn*.015 + d*.0012, e + d*.0034, e + tn*.0165 + d*.0014])[None], .0019, np.asarray(OR0)[None], 'Oro', 7))
    for q in (3.35, 3.55, 3.75, 3.95): d_ = la*math.cos(q) + ab*math.sin(q); caras.append(esfera(c + d_*(r + gr + .0001), (.0022, .0005, .0022), np.asarray(NEG), 'Tinta', 5, 12, d_))
    pa = 4.62; caras.append(rejilla(np.array([[c + (la*math.cos(q) + ab*math.sin(q))*(r + gr + .0020 if abs(z) < .95 else r + gr*.2) + fr*z*(an + .0016) for z in np.linspace(-1, 1, 9)] for q in np.linspace(pa, pa + .11, 5)]), np.asarray(c1)*.8, 'CueroCollar', True))
    f = lambda x, y, z=0.0: c + ab*(r + gr + .004) + la*x + ab*y + fr*z; anillo(caras, f(0, .0065), la, .0100, .0019, oro_v, 'Oro', arriba=ab); co = lambda *h: np.asarray(rgb(h[0]), float)
    if que == 'cascabel':
        anillo(caras, f(0, .0170), fr, .0062, .0016, oro_v, arriba=ab); caras.append(esfera(f(0, .0480), .0285, lambda q, m, i, j: oro_v(q, m)*np.where((i % 24) == 11, .55, 1.0)[:, None], 'Oro', 26, 40, ab)); anillo(caras, f(0, .0480), ab, .0288, .0026, oro_v, 'Oro', n=60, arriba=fr, onda=30)
        for t in (0, math.pi/2): u = la*math.cos(t) + fr*math.sin(t); q = np.linspace(-1.05, 1.05, 26); caras.append(tubos((f(0, .0480) + (u*np.sin(q)[:, None] + ab*np.cos(q)[:, None])*.0287)[None], .0019, NEG[None], 'Tinta', 6)); [caras.append(esfera(f(0, .0480) + (u*math.sin(x) + ab*math.cos(x))*.0286, (.0040, .0012, .0040), NEG, 'Tinta', 6, 14, u*math.sin(x) + ab*math.cos(x))) for x in (-1.05, 1.05)]
        graba(caras, f(0, .0385) + fr*.0272, la, -ab, uni(fr*.94 - ab*.34), .0078, nombre, OR3*.5, ancho=.034)
    elif que == 'hueso':
        F = []; 
        for sx, sy, a0 in ((1, 1, -.9), (-1, 1, math.pi - 2.2), (-1, -1, math.pi - .9), (1, -1, -2.2)): F += [(sx*.0270 + .0118*math.cos(t), .0415 + sy*.0098 + .0118*math.sin(t)) for t in np.linspace(*((-.75, 2.35) if (sx, sy) == (1, 1) else (.79, 3.89) if (sx, sy) == (-1, 1) else (2.39, 5.49) if (sx, sy) == (-1, -1) else (3.93, 7.03)), 15)]
        anillo(caras, f(0, .0215), fr, .0068, .0016, oro_v, arriba=ab); chapa(caras, F, f, .0080, lambda q, m, i, j: mz(co('#8c99ad'), co('#eef3fa'), np.clip(.5 + .7*m[:, 1:2] + .2*ruido(q, 50, 4)[:, None], 0, 1)), 'Plata', co('#aeb9ca')); graba(caras, f(0, .0415, .0041), la, -ab, fr, .0135, nombre, co('#2c3346'), ancho=.044)
    elif que == 'pescado':
        anillo(caras, f(0, .0165), fr, .0060, .0015, oro_v, arriba=ab); pl = lambda q, m, i=0, j=0: mz(co('#6f8ea3'), co('#e8f6ff'), np.clip(.5 + .7*m[:, 1:2], 0, 1)); y = np.linspace(0, 1, 30); an_ = .0190*np.sin(np.pi*np.clip(y*.93 + .05, 0, 1))**.75; b_ = TAU*np.arange(26)/26; P = np.array([[f(w*math.cos(t), .020 + .058*v, w*.46*math.sin(t)) for t in b_] for v, w in zip(y, an_)]); caras.append(rejilla(P, pl, 'Plata', True, True))
        for fi in range(7):          # escamas
            v = .30 + fi*.088; w = float(np.interp(v, y, an_)); ns = max(2, int(w/.0034))
            for sd in (1, -1):
                for h in range(ns): x0 = (h - (ns - 1)/2 + (.5 if fi % 2 else 0))*.0062; t = np.linspace(-1.35, 1.35, 9); X_e = x0 + .0031*np.sin(t); Y_e = .020 + .058*v + .0034*np.cos(t); W = np.interp((Y_e - .020)/.058, y, an_); ok = np.abs(X_e) < W*.93; [caras.append(tubos(np.array([f(a, b, sd*(.46*math.sqrt(max(0, c_*c_ - a*a)) + .0004)) for a, b, c_ in zip(X_e[ok], Y_e[ok], W[ok])])[None], .00055, co('#5c7a90')[None], 'Plata', 4))] if ok.sum() > 3 else None
        for sd in (1, -1): caras.append(esfera(f(.004*0 + .0075*0, .0290, sd*.0076) + la*.0052, (.0036, .0016, .0036), CR0, 'Ojo', 7, 16, fr*sd)); caras.append(esfera(f(0, .0290, sd*.0088) + la*.0052, (.0019, .0010, .0019), NEG, 'Ojo', 6, 12, fr*sd))
        for sx in (1, -1): q = np.linspace(0, 1, 7); caras.append(tubos(np.stack([np.array([f(sx*(.002 + .021*v*(.35 + .65*w)), .0765 + .0230*v*(1.05 - .35*w), .0018*math.sin(w*6)) for v in q]) for w in np.linspace(0, 1, 11)]), .0014*(1 - .4*q), co('#b9d3e2')[None]*np.ones((11, 1)), 'Plata', 5))
        graba(caras, f(0, .0520, .0089), la, -ab, fr, .0072, nombre, co('#24303c'), ancho=.026)
    else:
        F = [(16*math.sin(q)**3/17*.0310, -(13*math.cos(q) - 5*math.cos(2*q) - 2*math.cos(3*q) - math.cos(4*q))/17*.0310 + .0440) for q in np.linspace(0, TAU, 49)[:-1]]; anillo(caras, f(0, .0235), fr, .0066, .0016, oro_v, arriba=ab); chapa(caras, F, f, .0085, lambda q, m, i, j: mz(np.asarray(MA2), np.asarray(MA0), np.clip(.35 + .6*m[:, 1:2] + .15*ruido(q, 50, 4)[:, None], 0, 1)), 'Esmalte', OR1); graba(caras, f(0, .0410, .0044), la, -ab, fr, .0120, nombre, V(1, .97, .9), 'Tela', ancho=.040)
def trofeos(s):
    t = s.T['T']; caras = s.m.piezas['mundo']['caras']; vi = s.viento; az = np.random.default_rng(4); TQ = C_('#1fc4b4', '#0a6a6c'); BL = C_('#4a88f0', '#1f449a'); VL = C_('#6fd052', '#2c7434'); LI = C_('#b87af4', '#6638a8'); RO = C_('#ff6b5a', '#a02828')
    PT, NT = (np.concatenate([q[i] for q in s.telas]) for i in (0, 1)); arb = cKDTree(PT); th = TAU*np.arange(28)/28
    for g, u, (c0, c1), que, r, nom in ((41, .170, TQ, 'cascabel', .070, 'MICHI'), (74, .180, BL, 'hueso', .078, 'ROCKY'), (-41, .170, VL, 'pescado', .072, 'PELUSA'), (-104, .175, LI, 'corazon', .070, 'LUNA'), (128, .175, RO, 'cascabel', .068, 'FIRULAIS')):
        a = math.pi/2 - math.radians(g); p, n = t.punto(np.array([u]), np.array([a]), True); p, n = p[0] + n[0]*.060, n[0]; n = uni(n*V(1, .15, 1))
        for incl in np.linspace(.34, .95, 14):          # se apoya sobre la seda: se inclina hasta que ninguna parte queda metida
            ab = uni(V(0, -1, 0) + n*incl + vi*1.0); la = uni(np.cross(ab, n)); fr = np.cross(la, ab); ce = p + ab*r*.92; Q = np.concatenate([ce + (la*np.cos(th)[:, None] + ab*np.sin(th)[:, None])*(r + .004) - fr*.016, (ce + ab*(r + .048) - fr*.012)[None], (ce + ab*(r + .075) - fr*.010)[None]]); d, i = arb.query(Q); h = ((Q - PT[i])*NT[i]).sum(1); c_ = (d < .08) & ((Q - p) @ ab > r*.55)
            if (h[c_] > -.002).all(): break
        else: p = p + n*float(np.clip(-h[c_].min(), 0, .035))
        collar(caras, p + ab*r*.92, la, ab, fr, r, c0, c1, que, nom, az)
        cuerda(caras, [p - ab*.004 + (n*math.cos(q)*.020 + ab*math.sin(q)*.022) for q in np.linspace(0, TAU, 26)], .0042, (SO0, SO1, SO1), 'Soga', hilos=4)          # el cordel que lo amarra

# ------------------------------------------------------------------------------ brazaletes y tobilleras
def brazaletes(s):
    caras = s.m.piezas['mundo']['caras']; A = np.linspace(0, TAU, 90); az = np.random.default_rng(8)
    for l, sg in (('D', 1), ('I', -1)):
        t = s.T['B' + l]
        if l == 'D':          # cordón trenzado con oro
            for u in (.262, .284): P, N = t.punto(u + .004*np.sin(A), A, True); cuerda(caras, P + N*.0150, .0172, (MA1, CR0, OR1), 'Seda', 1.6, 3, 8, 0)
            for u in (.250, .296): P, N = t.punto(np.full(90, u), A, True); cuerda(caras, P + N*.0120, .0046, (OR1, OR0, OR2), 'HiloOro', 1.4, 2, 4, 0)
        else:                 # un trapo de Tinta, con sus manchas de pintura y el borde deshilachado
            U = np.linspace(.238, .302, 20); uu, aa = np.meshgrid(U, TAU*np.arange(150)/150, indexing='ij'); P, N = t.punto(uu + .006*np.sin(aa*2 + 1), aa, True); G = P + N*(.0085 + .0060*np.sin(np.linspace(0, math.pi, 20))[:, None] + .0036*np.sin(uu*330 + 1.6*np.sin(aa*2) + .8*np.sin(aa*5)))[..., None]
            manchas = [(az.uniform(0, TAU), az.uniform(.246, .296), az.uniform(.10, .30), c) for c in (OR1, MA1, OR1, MA0, OR2, NZ0, MA1)]
            def cm(c, n, i, j):
                a, u = TAU*j/150, U[np.minimum(i, 19)]; co = mz(np.asarray(AN1), np.asarray(AN0), np.clip(.62 + .5*yn_(n), 0, 1)); w = ruido(c, 26, 9)
                for a0, u0, r, k in manchas: d = np.hypot(((a - a0 + math.pi) % TAU - math.pi)/r, (u - u0)/(r*.085)); co = np.where((d < 1 + .28*w)[:, None], np.asarray(k), co)
                return co*(1 + .05*np.sin(j*2.1)*np.sin(i*2.6))[:, None]
            caras.append(rejilla(G, cm, 'Tejido', True, True))
            for i in (0, -1): k = 130; q = az.integers(0, 150, k); flecos(caras, G[i][q], nr(G[i][q] - G[(3 if i == 0 else -4)][q]) + N[i][q]*.3, .016, (AN0, AN1, CR0), az, .0009, 'Tejido')
        p, n = t.punto(np.array([.27]), np.array([math.pi*.5]), True); n = n[0]; p = p[0] + n*.032; S, B_ = marco(n); b, a = np.meshgrid(np.linspace(.03, math.pi - .03, 18), TAU*np.arange(30)/30, indexing='ij'); r = 1 + .13*np.sin(a*5 + b*3) + .07*np.sin(a*9 - b*4); col = (lambda c, m, i, j: seda_v(c, m)) if l == 'D' else (lambda c, m, i, j: np.where((ruido(c, 30, 3) > .45)[:, None], np.asarray(OR1), mz(np.asarray(AN1), np.asarray(AN0), np.clip(.6 + yn_(m), 0, 1)))); caras.append(rejilla(p + (S*(np.cos(a)*np.sin(b))[..., None]*.027 + B_*(np.sin(a)*np.sin(b))[..., None]*.023 + n*np.cos(b)[..., None]*.021)*r[..., None], col, 'Seda' if l == 'D' else 'Tejido', True, True))
        rz = random.Random(8 + sg)
        for i in range(2):
            v = uni(n*.55 + V(0, -.55, 0) + s.viento*.9 + V(rz.uniform(-.3, .3), 0, rz.uniform(-.3, .3))); la = uni(np.cross(v, n)); f = np.linspace(0, 1, 24)[:, None]; C = p + v*.205*f*(1 + .25*i) + n*(.022*np.sin(f*6 + i*2)*f) + V(0, -.02, 0)*f*f; cinta(caras, C, la, (.0175, .0225, .0205), (lambda c, m, i, j: seda_v(c, m)) if l == 'D' else (lambda c, m, i, j: np.where((ruido(c, 24, 5 + i.max()) > .62)[:, None], np.asarray(OR1), np.where((ruido(c, 21, 7) > .80)[:, None], np.asarray(MA1), mz(np.asarray(AN1), np.asarray(AN0), np.clip(.6 + yn_(m), 0, 1))))), 'Seda' if l == 'D' else 'Tejido', orilla=OR1 if l == 'D' else AN2, flecos_=44, az=az)
def tobilleras(s):
    """Tobillera elástica: canalé de seda, zigzag de oro y un cordón en cada orilla."""
    caras = s.m.piezas['mundo']['caras']; n = 192
    for l in 'DI':
        t = s.T['P' + l]; U = np.linspace(.902, .950, 14); uu, aa = np.meshgrid(U, TAU*np.arange(n)/n, indexing='ij'); P, N = t.punto(uu, aa, True); G = P + N*(.0135 + .0050*np.sin(np.linspace(0, math.pi, 14))[:, None] + .0018*np.abs(np.sin(aa*32)) + .0012*np.sin(uu*900))[..., None]; caras.append(rejilla(G, seda_v, 'Seda', True, True)); T = Tela(G); k = 32; q = np.arange(k)*n/k; az = np.random.default_rng(6)
        for h in np.linspace(-.5, .5, 3):
            for a, b in ((3.2, 9.8),): p0, n0 = T.en(np.full(k, a), q + h); p1, _ = T.en(np.full(k, b), q + n/k/2 + h); p2, _ = T.en(np.full(k, a), q + n/k + h); puntadas(caras, p0 + n0*.0022, p1 + n0*.0022, n0, .0013, .0008, (OR1, OR0, OR2), 'HiloOro', az); puntadas(caras, p1 + n0*.0022, p2 + n0*.0022, n0, .0013, .0008, (OR1, OR0, OR2), 'HiloOro', az)
        for u, r in ((.900, .0058), (.952, .0062)): A = np.linspace(0, TAU, 70); P, N = t.punto(np.full(70, u), A, True); cuerda(caras, P + N*.0150, r, (OR1, OR0, OR2), 'HiloOro', 1.4, 3, 4, 0)

# ------------------------------------------------------------------------------ flores
def petalo(caras, c, d, arriba, L, w, col0, col1, abre=.35, copa=.30, rizo=.0, mat='Flor', vetas=True, na=9, nl=10):
    """Pétalo con copa, vetas y la punta que se da vuelta."""
    d, n = uni(d), np.asarray(arriba, float); l = nr(np.cross(n, d)); n = np.cross(d, l); u = np.linspace(0, 1, nl); x = np.linspace(-1, 1, na); W = w*np.sin(np.pi*np.clip(u*.88 + .07, 0, 1))**.62; uu, xx = np.meshgrid(u, x, indexing='ij'); G = np.asarray(c, float) + d*(uu*L)[..., None] + l*(xx*W[:, None])[..., None] + n*(abre*L*uu**1.6*.6 + copa*W[:, None]*xx**2 - rizo*L*np.maximum(0, uu - .6)**2*3 + .05*w*np.sin(xx*9)*uu)[..., None]; c0, c1 = np.asarray(col0, float), np.asarray(col1, float); caras.append(rejilla(G, lambda q, m, i, j: mz(c0, c1, np.clip(i/(nl - 2), 0, 1)[:, None])*(1 - .13*vetas*(np.abs(j - (na - 2)/2) < .8))[:, None], mat, True))
def calendula(caras, c, n, r, az):
    """Unos cien petalitos rizados en siete vueltas."""
    S, N = marco(n); n = uni(n)
    for q, ab, L, col in ((17, .02, 1.0, CA2), (16, .22, .95, CA2), (15, .45, .86, CA1), (13, .70, .74, CA1), (11, 1.0, .60, CA1), (8, 1.5, .46, CA0), (5, 2.4, .34, CA0)):
        f0 = az.uniform(0, TAU)
        for i in range(q): a = f0 + TAU*i/q + az.normal(0, .06); d = uni(S*math.cos(a) + N*math.sin(a) + n*ab*1.15); k = az.uniform(.88, 1.1); petalo(caras, c + n*r*.02, d, uni(n - d*np.dot(n, d)*.9 + n*.05), r*L*k, r*.17, np.asarray(col)*.78, mz(np.asarray(col), np.asarray(CA0), .45)*az.uniform(.94, 1.06), abre=.35, copa=.55, rizo=-.25, vetas=False, na=5, nl=6)
def boton(caras, P, D, r, az):
    """Botones de jazmín: cáliz verde y tres pétalos cerrados en espiral. Todos de una vez."""
    m = len(P); D = nr(D); a_ = np.where(np.abs(D[:, 1:2]) < .9, Y, X); S = nr(np.cross(D, a_)); N = np.cross(S, D); t = np.array([0, .10, .28, .50, .72, .88, 1.0]); f = np.array([.30, .46, .52, .92, 1.0, .62, .05]); k = 9; th = TAU*np.arange(k)/k; h = 2.9*r; fa = az.uniform(0, TAU, m); V_ = np.empty((m, len(t), k, 3))
    for i, (x, g) in enumerate(zip(t, f)): a = th[None] + fa[:, None] + x*1.7; q = r*g*(1 + .20*(x > .3)*np.cos(3*th)[None]); V_[:, i] = (P + D*(x*h)[..., None] if np.ndim(x) else P + D*x*h)[:, None] + (S[:, None]*np.cos(a)[..., None] + N[:, None]*np.sin(a)[..., None])*np.broadcast_to(q, (m, k))[..., None]
    i, j, l = np.meshgrid(np.arange(m), np.arange(len(t) - 1), np.arange(k), indexing='ij'); q = lambda a, b, c: (a*len(t) + b)*k + c % k; F = np.stack([np.stack([q(i, j, l), q(i, j, l + 1), q(i, j + 1, l + 1)], -1), np.stack([q(i, j, l), q(i, j + 1, l + 1), q(i, j + 1, l)], -1)], 3).reshape(-1, 3); jj = np.repeat(j.ravel(), 2); ll = np.repeat(l.ravel(), 2); co = np.where((jj < 2)[:, None], np.asarray(rgb('#8fc266')), mz(np.asarray(rgb('#e9efd2')), np.asarray(JA0), np.clip((jj - 1.5)/2.2, 0, 1)[:, None]))*(1 - .10*(ll % 3 == 0))[:, None]; caras.append(Bloque(V_, F, co, 'Flor', True))
def orquidea(caras, c, n, r, az):
    """Orquídea magenta: tres sépalos, dos pétalos anchos con vetas y el labio."""
    S, N = marco(n, Y); n = uni(n); d = lambda a: S*math.cos(a) + N*math.sin(a)
    for a, L, w, c0, c1 in ((math.pi/2, 1.0, .34, MA2, MA0), (math.pi*1.22, 1.0, .34, MA2, MA0), (math.pi*1.78, 1.0, .34, MA2, MA0)): petalo(caras, c - n*r*.02, uni(d(a) + n*.10), n, r*L, r*w, c0, c1, .30, .30, .35, na=13, nl=16)
    for a in (.22, math.pi - .22): petalo(caras, c + n*r*.02, uni(d(a) + n*.16), n, r*.96, r*.50, MA1, V(1, .78, .90), .34, .22, .45, na=17, nl=18)
    for a, w in ((-math.pi/2, .30), (-math.pi/2 - .75, .20), (-math.pi/2 + .75, .20)): petalo(caras, c + n*r*.06, uni(d(a)*.8 + n*.75), n, r*.52, r*w, MA3, MA1, .1, .9, .8, na=11, nl=12)
    caras.append(esfera(c + n*r*.20, r*.095, OR1, 'Flor', 9, 14, n)); q = az.uniform(-1, 1, (26, 2))*r*.13; caras.append(mechones(c + n*r*.10 + S*q[:, :1] + N*q[:, 1:], n + S*q[:, :1]/r*2 + N*q[:, 1:]/r*2, np.broadcast_to(Y, (26, 3)), r*.20, r*.012, r*.012, OR2, OR0, mat='Flor'))
def guirnalda(s):
    """Phuang malai: botones de jazmín en trenza, caléndulas cada tanto y un colgante con orquídea, botones y borla."""
    t = s.T['T']; m = s.m; caras = m.piezas['mundo']['caras']; pi = math.pi; N_ = 96; az = np.random.default_rng(14); vi = s.viento; a = pi/2 + TAU*np.arange(N_)/N_; fr = .5 + .5*np.cos(a - pi/2); p, n = t.punto(.800 - .215*fr**1.7, a, True); p = p + n*(.040 + .014*fr)[:, None] + vi*(.060*fr**2)[:, None]; n = nr(n + V(0, .25, 0)); s.linea_guirnalda = list(zip(p, n)); d = nr(np.roll(p, -1, 0) - np.roll(p, 1, 0)); b = np.cross(d, n); PP, DD = [], []; cale = [i for i in range(N_) if i % 16 == 8]
    cuerda(caras, np.concatenate([p, p[:1]]), .0060, (VE1, VE0, VE1), 'Soga', hilos=3, pelusa=0)
    for k in range(6): w = np.arange(N_)*1.05 + TAU*k/6; o = n*np.cos(w)[:, None] + b*np.sin(w)[:, None]; ok = np.array([min(abs(i - q) for q in cale) > 1.4 for i in range(N_)]); PP.append((p + o*.0060 + d*.004*(k % 2))[ok]); DD.append((o + d*.42)[ok])
    boton(caras, np.concatenate(PP), np.concatenate(DD), .0094, az); [calendula(caras, p[i] + n[i]*.010, n[i], .048, az) for i in cale]
    q, nn = p[0], n[0]; dn = uni(V(0, -1, 0) + nn*.10 + vi*.9); fl = q + dn*.056 + nn*.026; l = nr(np.cross(dn, nn)); calendula(caras, fl, uni(nn + V(0, .1, 0)), .056, az)
    P = [fl + dn*(.066 + .021*k) + (l*math.cos(a) + nn*math.sin(a))*.0075 for k in range(4) for a in (TAU*q_/5 + k*.6 for q_ in range(5))]; D = [(l*math.cos(a) + nn*math.sin(a)) + dn*.55 for k in range(4) for a in (TAU*q_/5 + k*.6 for q_ in range(5))]; boton(caras, np.array(P), np.array(D), .0082, az); cuerda(caras, [fl, fl + dn*.17], .0034, (OR1, OR0, OR2), 'HiloOro', pelusa=0)
    calendula(caras, fl + dn*.158, uni(nn - dn*.25), .036, az); b0 = fl + dn*.176; anillo(caras, b0, dn, .0105, .0034, oro_v, onda=16); k = 190; a = az.uniform(0, TAU, k); r = np.sqrt(az.random(k))*.0095; o = l*np.cos(a)[:, None] + nn*np.sin(a)[:, None]; flecos(caras, b0 + o*r[:, None], dn + o*.10 + vi*.5, .105, (OR1, OR2, CA1, OR1, CR1), az, .0016, 'Seda', .15)
def cintillo(s, m):
    """Mongkhon: el aro trenzado que le tapa la frente, con argollas labradas, un medallón, una púa de Tinta de recuerdo y dos cintas."""
    import tigre_cabeza as TC
    caras = m.piezas['x']['caras']; q_ = HU/.188; P = []; sube = s.g.get('cintillo', 0.0); K_ = 80
    for i in range(K_ + 1):
        a = TAU*i/K_; y = .60 + .10*math.cos(a) + sube; o = V(math.sin(a), 0, math.cos(a)); r = TC.CARA.toca(V(0, y, -.05) + o*2.4, -o); p = r[0] if r else V(0, y, 0) + o*.8; P.append(HC + (p + o*.070 + V(0, .02, 0))*HU)
    P = suaviza(np.array(P), 3, True); cuerda(caras, P, .0168*q_, (CR0, MA1, OR1), 'Seda', 1.9, 3, 9, 0)
    for i in range(0, K_, 10):
        if i in (0,): continue
        d = uni(P[(i + 1) % K_] - P[i - 1]); [anillo(caras, P[i] + d*w, d, .0186*q_, .0024*q_, oro_v, onda=14 if w == 0 else 0, ancho=1.8 if w == 0 else 1.0) for w in (-.0062, 0, .0062)]
    f = P[0]; o = Z; anillo(caras, f + o*.012*q_, o, .0215*q_, .0036*q_, oro_v, 'Oro', n=60, onda=26); caras.append(esfera(f + o*.008*q_, V(.0205, .0085, .0205)*q_, oro_v, 'Oro', 14, 36, o)); caras.append(esfera(f + o*.0150*q_, V(.0098, .0062, .0098)*q_, lambda c, n, i, j: mz(np.asarray(MA3), np.asarray(MA0), np.clip(.4 + .8*n[:, 1:2], 0, 1)), 'Esmalte', 12, 24, o)); [caras.append(esfera(f + V(math.cos(a), math.sin(a), 0)*.0150*q_ + o*.0148*q_, .0022*q_, OR0, 'Oro', 7, 10)) for a in TAU*np.arange(12)/12]
    # una púa de Tinta, metida en la trenza al costado
    i = 9; p = P[i]; n = uni(p - HC - V(0, (p - HC)[1], 0)); d = uni(V(.30, 1, -.35)); x = np.linspace(0, 1, 26); C = p - d*.045 + n*.012 + (d*x[:, None] + n*(.10*np.sin(x*2)[:, None]))*.205; ba = np.array([(CP0, AN2)[int(v*7.99) % 2] for v in x]); caras.append(tubos(C[None], (np.interp(x, (0, .15, .7, 1), (.0022, .0052, .0040, .0003)))[None], ba[None], 'Pua', 8)); caras.append(tubos((C[8] + (np.cross(d, n)*np.cos(TAU*np.arange(40)/8)[:, None] + n*np.sin(TAU*np.arange(40)/8)[:, None])*.0060 + d*np.linspace(-.006, .006, 40)[:, None])[None], .0014, np.asarray(OR1)[None], 'HiloOro', 5))
    b = P[K_//2]; R = s.H.W['Cabeza']; q0 = s.H.lleva('Cabeza', b); at = -R[:, 2]; mc = s.m.piezas['mundo']['caras']; az = np.random.default_rng(15)
    for x in (-1, 1):          # el lazo
        c = b + V(x*.048, .012, -.030)*q_; a = np.linspace(0, TAU, 50); C = c + V(1, .15*x, 0)*(np.cos(a)*.046*q_)[:, None] + V(0, 1, .1)*(np.sin(a)*.027*q_)[:, None]; T = nr(np.gradient(C, axis=0)); la = np.broadcast_to(V(.0, .25, 1), C.shape); w = .0150*q_; g = np.linspace(-1, 1, 9); G = C[:, None] + nr(la)[:, None]*(g[None, :, None]*w) + np.cross(T, nr(la))[:, None]*(.0025*np.sin(g*5 + a[:, None]*3))[..., None]; caras.append(rejilla(G, seda_v, 'Seda', True)); [caras.append(tubos(G[:, i][None], .0017, np.asarray(OR1)[None], 'HiloOro', 5)) for i in (0, -1)]
    caras.append(esfera(b + V(0, .006, -.034)*q_, V(.0185, .0150, .0205)*q_, oro_v, 'Oro', 14, 24, Z)); anillo(caras, b + V(0, .006, -.036)*q_, Z, .0190*q_, .0030*q_, oro_v, onda=20)
    if s.cintas is not None:
        for C in s.cintas(q0, R):
            C = np.array(C, float); t = np.linspace(0, 1, len(C)); x = np.linspace(0, 1, 90); C = np.stack([curva_(t, C[:, i], x) for i in range(3)], 1); T = nr(np.gradient(C, axis=0)); la = R[:, 0]; L_ = []
            for i in range(90): la = uni(la - T[i]*(la @ T[i])); g = .55*math.sin(i*.16); L_.append(la*math.cos(g) + np.cross(T[i], la)*math.sin(g))
            cinta(mc, C, np.array(L_), .034*(1 - .15*x), seda_v, orilla=OR1, flecos_=70, az=az)
        s.nuca = q0; return
    for i, (Lg, x, fz) in enumerate(((.72, -.3, 1.0), (.58, .35, 1.25))):
        v0 = uni(at*.9 + V(0, .15, 0) + R[:, 0]*x + s.viento*.4); C = [q0 + at*.030]; v = v0; la = R[:, 0]; F = np.linspace(0, 1, 60)
        for f in F[:-1]: no = uni(np.cross(v, la)); v = uni(v0*(1 - f)**1.2 + (V(0, -.75, 0)*(1 - min(1, float(np.linalg.norm(s.viento)))) + s.viento*fz)*(f + .15) + no*.55*math.sin(f*9 + i*2)*.8); C.append(C[-1] + v*Lg/60)
        cinta(mc, np.array(C), la, .034*(1 - .25*F), seda_v, orilla=OR1, flecos_=70, az=az)
    s.nuca = q0
