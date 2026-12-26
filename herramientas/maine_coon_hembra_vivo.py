"""La Maine Coon jugable, corazón de leona: el boceto de maine_coon_hembra.py hecho de piezas que se mueven. Es a ella lo que maine_coon_vivo.py es a él.

Lo que es de ella
  cara       los ojos grandes con pestañas, la boca cerrada sin colmillos a la vista y la cabeza en punta de corazón (H.forma), sobre la cara que gesticula de él
  trenza     cinco tramos que cuelgan de la nuca y chocan con la espalda; las argollas vienen con el casco
  cortina    el hombro drapeado y los dos picos del broche van con el cuerpo; lo que cuelga atrás es tela de verdad (pano.py)
  broche     la leona abre los ojos cuando ella ruge («BrocheOjos»)
  rarezas    épico: brotes de amatista. Legendario: alas de hojas de luz, media luna detrás de la cabeza y hojitas en los tobillos
  efectos    la caja que despliega y la polilla que caza

Las ranuras son las de siempre: casco, armadura, pantalones, zapatos y arma («sin_<ranura>» es lo que se ve cuando no la lleva).
Uso: python3 maine_coon_hembra_vivo.py salida.glb [--quieto] [--solo=Idle,Ataque1] [--sin=armadura] [--rareza=epico]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon_hembra_copias import H, E, PJ, V_
globals().update({k: v for k, v in vars(V_).items() if not k.startswith('__')})
globals().update({k: v for k, v in vars(H).items() if len(k) == 2 and k[0] in 'OCAGBLTKUW' and k[1].isdigit()})

MC = E; NOMBRE = H.NOMBRE; ESCALA = .78; ALTO = 2.49*ESCALA                                                             # del modelo a bloques: con los pinceles de las orejas mide 1,94. En el juego se agranda con su porte (personaje_vivo.gd)
HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO, PLANTA, HC = H.HOMBRO, H.CODO, H.MUNECA, H.INGLE, H.RODILLA, H.TOBILLO, H.PLANTA, H.HC
h_, en_cara, _h0 = H.h_, H.en_cara, H._h0


# ------------------------------------------------------------------------------ cabeza
CARA = ['Cabeza', 'Nariz', 'Mandibula', 'Dientes', 'DientesB', 'Lengua0', 'Lengua1', 'Arrugas'] + [n + l for n in ('Hocico', 'Comisura', 'Colmillo', 'Mejilla') for l in 'DI']
def cabeza_viva(m):
    """La cabeza que gesticula se arma con las medidas de él y después `H.forma` la vuelve de ella: hocico corto, mejillas que se cierran, mentón chico."""
    g = (V_.h_, E.h_); V_.h_ = E.h_ = _h0; tr = m.trazo; m.trazo = lambda P, a, h, *r: tr(P, a*(.70 if len(P) in (10, 16) else 1), h*.9, *r); V_.cabeza_viva(m); del m.trazo; V_.h_, E.h_ = g
    for n in CARA:
        q = m.piezas[n]; q['pivote'] = h_(*(q['pivote'] - HC))
        for f in q['caras']: f[0] = np.array([h_(*(p - HC)) for p in f[0]]); a = m._normal(f[0]); L = np.linalg.norm(a); f[1] = a/L if L > 1e-10 else f[1]
    for l in 'DI':                                                                                                     # los colmillos, más cortos que los de él; la raya de la boca, más fina y más corta
        for n, k in (('Colmillo' + l, V(.88, .62, .88)), ('Comisura' + l, V(.80, .80, .80))):
            q = m.piezas[n]
            for f in q['caras']: f[0] = q['pivote'] + (f[0] - q['pivote'])*k; f[1] = uni(f[1]/k)
    for l, sg in (('D', 1), ('I', -1)): EJE_COM[l] = uni(m.piezas['Comisura' + l]['pivote'] - h_(sg*.082, -.100, .285))
    m.piezas['Cuello']['caras'] = []; m.en('Cuello'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.004, .200, .155, .180), (1.430, .008, .172, .105, .166), (1.520, .030, .158, .050, .158), (1.610, .050, .160, .045, .158))], lambda u, k, c, n: C1 if n[2] > .2 else O3, jit=.05)
    m.en('Nariz'); m.gema(h_(.026, -.036, .432), uni(V(.35, .75, .7)), .0125, .0060, mz(U1, O5, .35), 'Piel', n=7)       # la peca

AIRE_P = V_.AIRE_P
def ojo_vivo(m, sg):
    """Los ojos del boceto con lo que hace falta para actuar: pupila que se afina o se agranda, párpado con pestañas, el de abajo que sonríe y los cerrados de gusto."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*31, 7); n = uni(V(sg*.38, .09, 1)); R = .160; c = p + n*.010 - n*(R - .030); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); q3 = lambda x, y, r: c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=20, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_): a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]; x, y = corte(x, y) if corte else (x, y); o.append(q3(math.radians(x), math.radians(y), r))
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    almendra = lambda k: lambda x, y: (x, max(-25*k*math.sqrt(max(0, 1 - (x/(38*k))**2))**.8 + x*sg*.24, min(y + x*sg*.15, 30*k*math.sqrt(max(0, 1 - (x/(38*k))**2))**.72 + x*sg*.27)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(42, R + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(36, R + .009, V(1, 1, 1), 'Iris', corte=almendra(1.0)); tapa(31, R + .0115, V(1, 1, 1), 'IrisMedio', (0, -3.0), ey=.88, corte=almendra(.96)); tapa(23, R + .0135, V(1, 1, 1), 'IrisLuz', (0, -7.0), ex=1.15, ey=.72, corte=almendra(.90))
    tapa(7.6, R + .0220, C0, 'Brillo', (-sg*2.5 + 10.0, 11.5), n_=9, anillos=(1, .5)); tapa(3.4, R + .0220, C0, 'Brillo', (-sg*2.5 - 8.5, -9.0), n_=7, anillos=(1, .5)); tapa(1.9, R + .0220, C0, 'Brillo', (-sg*2.5 - 5.5, 13.5), n_=6, anillos=(1, .5))
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-13.0*(1 - (abs(y)/27)**2.0), min(13.0*(1 - (abs(y)/27)**2.0), x)) - sg*2.5, y + .5); tapa(26, R + .0162, U2, 'Pelo', ex=.7, anillos=(1, .78, .56, .34, .14), corte=raya)
    m.pieza('PupilaG' + l, q3(-math.radians(sg*2.5), math.radians(.5), R + .0180), 'Pupila' + l); tapa(23.5, R + .0180, U2, 'Pelo', (-sg*2.5, .5), ex=.92, anillos=(1, .76, .52, .28, .1))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018 + AIRE_P; filas = []
    def borde(x, e, k0, k1): xx = math.radians(x); y = math.radians(e - (.0047*x*x if e < 45 else .002*x*x) + x*sg*(.06 if e < 45 else .04)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); return c + d*rr*k0*k1, d
    for e, k0 in ((34, 1.012), (38, 1.014), (45, 1.002), (56, .996), (69, .980), (84, .950), (101, .905), (115, .80), (130, .54)): filas.append([borde(x, e, k0, k1) for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70))])
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .17 else (mz(O2, K1, .30) if uu < .27 else O1 if uu < .60 else O2), jit=.04)
    for x, L, w, a in ((35, .062, .0100, .35), (44, .078, .0115, .55), (52, .070, .0105, .80)): q, d = borde(sg*x, 35, 1.014, 1 if x < 50 else .93); m.mechon(q - d*.006, uni(d*.55 + s*sg*(.35 + a*.6) + u*(.75 - a*.25)), L, w, .0075, U1, U2, arriba=d, dobla=u*.35, quilla=.7, perfil=((0, .9), (.4, .8), (.75, .45), (1, 0)), jit=0, jit_p=0)      # las pestañas bajan con él
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rb = R + .017 + AIRE_P*.8; filas = []
    for e, k0 in ((-39, 1.006), (-44, 1.004), (-56, .985), (-70, .95), (-86, .88)):
        f = []
        for x, k1 in ((-56, .84), (-42, .97), (-28, 1), (-14, 1), (0, 1), (14, 1), (28, 1), (42, .97), (56, .84)): xx = math.radians(x); y = math.radians(e + .0050*x*x + x*sg*.14); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rb*k0*k1, d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .20 else C1, jit=.05); m.en('Cabeza'); q = []               # la ojera crema y el delineado que se le va hacia la sien
    for x in np.linspace(-33, 33, 9): y = -33*math.sqrt(max(0, 1 - (x/47)**2)) + x*sg*.24; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .017, .011, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w)); m.trazo([en_cara(m, sg*a, e) for a, e in linea([(49, 14), (56, 18), (64, 23), (71, 29)], n=3)], .0150, .012, U1, 'Pelo', lambda w: 1.0 - .92*w)
    m.pieza('Feliz' + l, c, 'Cabeza', .002); di = lambda x, y: s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x)); R2_ = R + .034
    tela(m, [[(c + di(x, y)*R2_*(1 - .05*(abs(x)/44)**4), di(x, y)) for x in np.linspace(-44, 44, 11)] for y in np.linspace(40, -37, 8)], .004, lambda uu, v, cc, nn: mz(O1, C1, min(1, max(0, uu*1.5 - .35))), jit=.04)
    m.tubo([c + di(x, y + x*sg*.16)*(R2_ + .009) for x, y in ((-36, 2), (-27, -9), (-15, -16), (0, -19), (15, -16), (27, -9), (36, 2))], [.006, .011, .0145, .0155, .0145, .012, .008], U2, 'Pelo', n=6, jit=0)      # los de él son ^ ^; los de ella, de gata al sol: ‿ ‿ con pestañas
    for x, y, a in ((22, -13, .2), (31, -5, .5), (37, 3, .8)): d = di(sg*x, y + x*.16); m.mechon(c + d*(R2_ + .008), uni(s*sg*(.6 + a*.5) - u*(.75 - a*.6) + d*.25), .060, .0100, .0075, U1, U2, arriba=d, dobla=u*.3, quilla=.7, jit=0, jit_p=0)


# ------------------------------------------------------------------------------ el pelo que se mueve
mata = H.mata
def melena_viva(m):
    """La gola corta con el babero crema en ocho gajos por vuelta, las patillas, y la nuca, que corre toda hacia donde nace la trenza."""
    az = random.Random(23); GOLA.clear()
    for k in range(8): g = 45*k; d = polar(g); m.pieza(f'Gola{k}', V(d[0]*.200, 1.400, .005 + d[2]*.160), 'Torso'); GOLA[f'Gola{k}'] = (g, d); m.pieza(f'Gorja{k}', V(d[0]*.160, 1.530, .028 + d[2]*.142), 'Cuello'); GOLA[f'Gorja{k}'] = (g, d)
    def tinte(g, i, j):
        a = abs(((g + 180) % 360) - 180)
        if a < 40: return (C2, C0) if i % 3 else (C1, C0)
        if a < 66: return ((C3, C1), (O1, C1), (C2, C0))[i % 3]
        return ((O3, O1), (O2, O0), (O3, O0), (O4, O2))[(i + j) % 4]
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate((('Gola', 1.365, .004, .225, .172, .190, 17, .330, .165, .100, .052, .20), ('Gola', 1.420, .008, .195, .155, .170, 17, .345, .185, .115, .053, .36), ('Gorja', 1.490, .020, .172, .148, .160, 16, .320, .205, .140, .052, .55), ('Gorja', 1.560, .035, .166, .146, .156, 15, .270, .215, .150, .049, .72))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); q = V(d[0]*a, y, z + d[2]*(f if c > 0 else b)); fr = max(0, c); L = Ll + (La - Ll)*fr**2.6 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*fr**2)
            at = min(1.0, max(0.0, (-.05 - c)/.30)) if pz == 'Gola' else 0.0; iz = at if d[0] > -.35 else at*.4                                                             # debajo de la cortina y de la trenza va corta y pegada
            u, v = tinte(g, i, j); m.en(f'{pz}{int(round(g/45)) % 8}'); mata(m, az, q - d*(.028 + .016*at), uni(mz(uni(d*(.72 + ab_) + Y*(.10*ab_ - .32)), -Y + d*.12, .8*iz)), uni(-Y + d*(.10 + .20*ab_)*(1 - .8*iz) + V(-d[0]*.55*fr, 0, 0)), uni(d + Y*.55), L*(1 - .35*iz), w, u, v)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, h_(sg*.265, .040, -.040), 'Cabeza'); m.pieza('PatillaB' + l, h_(sg*.225, -.150, .050), 'Cabeza')
        for x, y, z, dx, dy, dz, L, a, b in ((.296, .120, -.060, 1, .20, -.70, .150, O4, O2), (.312, .060, -.045, 1, .00, -.62, .185, O3, O1), (.318, -.005, -.030, 1, -.20, -.55, .215, O3, O0), (.310, -.068, -.012, 1, -.42, -.46, .230, C3, C1), (.284, -.126, .010, .95, -.72, -.40, .225, C2, C0), (.240, -.172, .035, .75, -1.0, -.34, .205, C2, C0), (.300, .030, -.130, 1, .00, -.95, .220, O4, O2), (.300, -.060, -.120, 1, -.30, -.90, .240, O4, O1), (.268, -.145, -.100, .9, -.6, -.75, .230, O3, O1)):
            m.en(('PatillaB' if y < -.10 and z > 0 else 'Patilla') + l); d = V(sg*dx, dy, dz); mata(m, az, h_(sg*x*.92, y, z), uni(d + Y*.06), uni(d*.42 - Y*.80 - Z*.25), uni(V(sg*.6, .35, .75)), L, .041, a, b)
    for p_, y0 in (('A', .180), ('B', .000)):
        for c in range(5): d = polar(108 + 144*(c + .5)/5); m.pieza(f'Nuca{p_}{c}', _h0(d[0]*.18, y0, -.040 + d[2]*.18), 'Cabeza')
    for j, (y, r, zz, nn, w) in enumerate(((.215, .165, .95, 7, .058), (.140, .235, .95, 9, .060), (.050, .270, .92, 10, .060), (-.045, .278, .90, 10, .058), (-.125, .250, .90, 9, .054))):
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; g = 100 + 160*t; d = polar(g); p = _h0(d[0]*r, y, -.035 + d[2]*r*zz); q = RAIZ_T - p; u, v = ((O4, O2), (O3, O0), (O4, O1), (O3, O1), (O5, O3))[(i*2 + j) % 5]; m.en(f"Nuca{'A' if j < 2 else 'B'}{min(4, int(t*5))}")
            mata(m, az, p - d*.012, uni(d*.55 + uni(q)*.8), uni(uni(q) + d*.05), uni(d + Y*.4), min(.40, np.linalg.norm(q)*1.02 + .05), w, u, v, tres=j > 0, ese=.05)

RAIZ_T = H.RAIZ_T; N_TRENZA = 5
TRENZA = [RAIZ_T + V(*q) for q in ((0, 0, 0), (-.045, -.120, -.110), (-.100, -.290, -.155), (-.145, -.490, -.155), (-.165, -.690, -.150))]          # cae apenas hacia su derecha, donde no llega la cortina
LARGO_T = float(sum(np.linalg.norm(b - a) for a, b in zip(TRENZA[:-1], TRENZA[1:])))
def _en_trenza():
    L = [0]
    for a, b in zip(TRENZA[:-1], TRENZA[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    cl = list(zip(L, TRENZA)); return lambda s: curva(cl, min(L[-1], max(0, s)))
def trenza_viva(m, r=.128, puntas=.24):
    """Tres cabos gruesos que se montan uno sobre otro, repartidos en cinco tramos. El último se lleva la punta clarita."""
    cu = _en_trenza(); T_ = LARGO_T; pa = 'Cabeza'; en = lambda s: m.en(f'Trenza{min(N_TRENZA - 1, max(0, int(N_TRENZA*s/T_)))}'); rr = lambda s: r*float(np.interp(s/T_, (0, .10, .35, .75, 1), (.70, 1.0, 1.04, .86, .56))); N = -Z; M = []; K = 30
    for k in range(N_TRENZA): pa = m.pieza(f'Trenza{k}', cu(T_*k/N_TRENZA), pa)
    for k in range(K + 1): d = uni(cu(T_*k/K + .01) - cu(T_*k/K - .01)); S, N = marco(d, N); M.append((cu(T_*k/K), S, N, rr(T_*k/K)))
    for t in range(N_TRENZA): a, b = max(0, 6*t - 1), min(K, 6*t + 7); m.en(f'Trenza{t}'); m.loft([ovalo(c, S, N_, q*.62, q*.50, n=9, p=2.1, fase=.5) for c, S, N_, q in M[a:b + 1]], lambda u, k, c, n: O4, jit=.05)
    N = -Z; s = 0.0; i = 0
    while s < T_ - .02:
        q = rr(s); c = cu(s); d = uni(cu(s + .01) - cu(s - .01)); S, N = marco(d, N); sg = 1 if i % 2 else -1; a, b = ((O2, O0), (O1, C1), (O2, O0), (O1, O0), (O3, O1))[(i*2) % 5]; en(s + q*.5)
        for cara in (1, -1):
            n = N*cara; cc = [(0, c + S*sg*q*.92 + n*q*.10 - d*q*.35), (.36, c + S*sg*q*.55 + n*q*.74 + d*q*.35), (.72, c - S*sg*q*.10 + n*q*.80 + d*q*1.05), (1, c - S*sg*q*.48 + n*q*.42 + d*q*1.65)]; secs = []
            for t, w in ((0, .40), (.14, .74), (.34, .98), (.58, .96), (.80, .66), (1, .20)): x = curva(cc, t); dd = uni(curva(cc, min(1, t + .04)) - curva(cc, max(0, t - .04))); nn = uni(x - c - d*np.dot(x - c, d)); s1, n1 = marco(dd, nn); secs.append(np.array([x + s1*q*.52*w, x + s1*q*.24*w + n1*q*.30*w, x - s1*q*.24*w + n1*q*.30*w, x - s1*q*.52*w, x - n1*q*.20*w]))
            m.loft(secs, lambda u, k, cen, nr, a=a, b=b: mz(a, b, min(1, max(0, (.25 + .75*u) + (.20 if k == 1 else -.10 if k == 3 else -.02*k)))), jit=.05, jit_p=.05)
        s += q*.86; i += 1
    P = TRENZA; d = uni(P[-1] - P[-2]); S, N = marco(d, N); az = random.Random(5); q = rr(T_); m.en(f'Trenza{N_TRENZA - 1}')
    for k in range(11): a = 2.399*k; e = (S*math.cos(a) + N*math.sin(a)); guedeja(m, P[-1] + e*q*.45*(k/11)**.5 - d*.03, uni(d + e*.55), uni(d*1.0 + e*(-.06 + .06*(k % 3)) - Y*.35), e + V(0, 0, .01), puntas*az.uniform(.75, 1.15), .032, .017, (O3, O2, C2)[k % 3], (O0, C1, C0)[k % 3], ese=.3)
    for t in (.055, .50, .975): c = cu(T_*t); d = uni(cu(T_*t + .01) - cu(T_*t - .01)); q = rr(T_*t); en(T_*t); aro(m, c, d, q*1.02, .0165, G1, n=16, n2=6); aro(m, c + d*.026, d, q*.98, .0090, G2, n=16, n2=5)       # tres argollas de la cortina

COLA = [V(0, .800, -.215), V(.030, .650, -.350), V(.190, .520, -.470), V(.450, .490, -.530), V(.720, .610, -.500), V(.900, .850, -.440), V(.940, 1.120, -.400), V(1.060, 1.320, -.400)]
V_.COLA = COLA; JUNTAS = [V_.curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]; V_.JUNTAS = JUNTAS
def cola_viva(m):
    """Más larga y más fina de abajo que la de él, con la punta blanca: es lo que siguen los suyos en el pasto alto. «ColaE» es el pelo parado del susto."""
    f = curva_cola(); az = random.Random(31); K = 25; X_ = [f(i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .68, .86, 1), (.046, .062, .088, .118, .134, .104, .030))); N = Z; M = []; pa = 'Cadera'
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    blanca = lambda u: u > .74; osc = lambda u: not blanca(u) and (u*8.2) % 1 > .60; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6))
    for i in range(N_COLA):
        a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); secs = []
        for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4): j = min(K - 1, int(min(K, max(0, u*K)))); secs.append(ovalo(f(u), M[j][2], M[j][3], rr(u)*.86, rr(u)*.86, n=9, p=2.1, fase=.5))
        m.loft(secs, lambda u, k, c, n, a=a, b=b: C2 if blanca(a + (b - a)*u) else O4 if osc(a + (b - a)*u) else O2, jit=.05)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 9 if u < .2 else 12; Lm = float(np.interp(u, (0, .2, .5, .85, 1), (.095, .165, .220, .245, .22))); o = osc(u + .02); m.en(f'Cola{tr(max(0, u - .02))}')
        for k in range(n):
            t = 2*math.pi*(k + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = ((C2, C0), (C1, C0), (C3, C1))[(k + i) % 3] if blanca(u) else ((O5, O4), (O5, O3))[k % 2] if o else ((O3, O1), (O2, O0), (O2, O1), (O1, O0))[(k + i) % 4]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.55 + e*.95), uni(d*1.0 + e*.42 - Y*.12), e, Lm*az.uniform(.88, 1.12), .044*(.8 + .4*r/.134), .023, a, b, ese=.15)
    x, d, S, N_ = M[-1]; [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.1), S*a + N_*b + Z*.01, .26, .035, .020, C1, C0) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]
    for i in range(1, N_COLA):
        m.pieza(f'ColaE{i}', (JUNTAS[i] + JUNTAS[i + 1])/2, f'Cola{i}', .002)
        for h in (.25, .75):
            u = (i + h)/N_COLA; x, d, S, N_ = M[int(u*K)]; x = f(u); r = rr(u)
            for k in range(11): t = 2*math.pi*(k + h)/11; e = S*math.cos(t) + N_*math.sin(t); m.mechon(x + e*r*.7, uni(e + d*.10), .28*az.uniform(.85, 1.15), .038, .028, *((C2, C0) if blanca(u) else (O5, O3) if osc(u) else (O3, O0)), arriba=d, quilla=1.0, perfil=((0, .8), (.35, 1), (.75, .5), (1, 0)))


# ------------------------------------------------------------------------------ la cortina
FM, CM, LM = 13, 13, .860; FHM, CHM = (0, 3, 6, 9, 12), (0, 2, 4, 6, 8, 10, 12); MANTA = {}; U_M = np.linspace(0, 1, CM)
AGARRE_C = [(0, V(.338, 1.395, -.112)), (.26, V(.262, 1.414, -.178)), (.52, V(.140, 1.404, -.226)), (.76, V(.010, 1.394, -.246)), (1, V(-.122, 1.380, -.240))]
_LAR = sum(float(np.linalg.norm(curva(AGARRE_C, b) - curva(AGARRE_C, a))) for a, b in zip(U_M[:-1], U_M[1:])); VUELO = 1.85
def plano_manta(): return [[((u - .5)*_LAR*(1.02 + .62*f/(FM - 1)), -LM*f/(FM - 1)) for u in U_M] for f in range(FM)]
def agarre_manta(): return np.array([curva(AGARRE_C, u) + uni((curva(AGARRE_C, u) - V(.02, curva(AGARRE_C, u)[1], -.02))*V(1, 0, 1))*.020 for u in U_M])
def brazos_manta(W, pos):
    L = []
    for l, sg in (('D', 1), ('I', -1)):
        L.append((pos['Brazo' + l], pos['Antebrazo' + l], .155, .130))
        if 'Mano' + l in pos: x = pos['Mano' + l]; L += [(pos['Antebrazo' + l], x, .135, .110), (x, x + W['Mano' + l] @ V(sg*.070, -.120, .040), .115, .095)]
    return L
def choques_manta(P, W, pos):
    """Lo que la cortina no puede atravesar, con un par de centímetros de más porque los pliegues entran un poco."""
    from pano import elipsoide, capsula
    T, t0, K, k0 = W['Torso'], pos['Torso'], W['Cadera'], pos['Cadera']; a = lambda R, x, pv, c: x + R @ (np.asarray(c, float) - pv); b = lambda c, r: elipsoide(a(T, t0, P['Torso'], c), T, r)
    Q = [b(V(0, 1.250, .000), (.345, .26, .285)), b(V(0, 1.040, .000), (.318, .23, .272)), elipsoide(a(K, k0, P['Cadera'], V(0, .860, -.005)), K, (.345, .18, .308)), b(V(0, 1.480, .01), (.19, .12, .19))]
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], T, (.200, .190, .210) if sg > 0 else (.195, .185, .205))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .180, .140))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: Q += [capsula(pos['Cola0'], pos['Cola2'], .085, .125), capsula(pos['Cola2'], pos['Cola4'], .125, .160), capsula(pos['Cola4'], pos['Cola6'], .160, .170)]
    return Q
def choques_cola(P, W, pos):
    Q = []; g = .098
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]
        for a, b, r in ((A, B, .130), (B, C, .108), (C, C + W['Pie' + l] @ V(0, -.09, .13), .105)): u = b - a; L = float(np.linalg.norm(u)); u = u/max(L, 1e-6); S, N = marco(u); Q.append(((a + b)/2, np.stack([S, u, N], 1), np.array([r + g, L/2 + r*.75 + g, r + g])))
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.10, 0) - P['Torso']), W['Torso'], np.array([.30 + g, .36 + g, .26 + g]))); return Q
def choques_trenza(P, W, pos):
    """La espalda con la cortina puesta, la cadera, las hombreras y el brazo derecho, ya con lo gordo de la trenza sumado."""
    T, t0, K, k0 = W['Torso'], pos['Torso'], W['Cadera'], pos['Cadera']; g = .092; a = lambda R, x, pv, c: x + R @ (np.asarray(c, float) - pv)
    Q = [(a(T, t0, P['Torso'], V(0, 1.240, 0)), T, np.array([.310 + g, .30 + g, .262 + g])), (a(T, t0, P['Torso'], V(0, 1.030, 0)), T, np.array([.280 + g, .26 + g, .245 + g])), (a(K, k0, P['Cadera'], V(0, .850, -.005)), K, np.array([.310 + g, .16 + g, .285 + g]))]
    for l in 'DI': Q.append((pos['Brazo' + l], T, np.array([.165 + g, .160 + g, .175 + g])))
    return Q

class _Neutro:
    """El cuerpo en reposo, con lo que pide H.cortina: dónde queda cada pieza."""
    def __init__(s, m): s.P = {n: q['pivote'] for n, q in m.piezas.items()}; s.W = {n: np.eye(3) for n in s.P}; s.pos = {n: q for n, q in s.P.items()}
    def mundo(s, n, x): return np.asarray(x, float)
    def giro(s, n, d): return np.asarray(d, float)

def manta_viva(m):
    """La parte de la cortina que cuelga atrás: la del boceto, con sus argollas, los pompones y los zarpazos cosidos con oro, doblada entre 28 huesos."""
    from pano import Pano
    from scipy.spatial import cKDTree
    e = _Neutro(m); pos = {n: x for n, x in e.P.items() if not n.startswith('Cola')}; ch = choques_manta(e.P, e.W, pos); d = H.cortina(m, e, viento=V(.03, 0, -.34), largo=LM, segundos=3.4, choca=ch, agarre=AGARRE_C, vuelo=VUELO, con_broche=False, zarpazo=.56, fruncido=.016)
    pa = Pano(plano_manta(), gravedad=13.0, aire=3.0, doblez=.12, roce=.2, freno=1.4); ag = agarre_manta(); ab = uni(-Y - Z*.30); pa.poner([[ag[c] + ab*LM*f/(FM - 1) - Z*.02 for c in range(CM)] for f in range(FM)])
    for i in range(300): pa.paso(ag, ch, 1/60, (.03, 0, -.35))
    MANTA.update(malla=pa.malla(), marcos=pa.marcos(FHM, CHM)); q = m.piezas.pop('Cortina'); m.orden.remove('Cortina'); m.pieza('Manta', (0, 0, 0), 'Torso'); m.piezas['Manta']['caras'] = q['caras']
    for a in FHM[1:]:
        for c in CHM: m.pieza(f'Manta{a}_{c}', MANTA['marcos'][a, c][0], 'Torso')
    Q = d['malla']; nf, nc = Q.shape[:2]; G = np.array([(j/(nc - 1), i/(nf - 1)) for i in range(nf) for j in range(nc)]); arbol = cKDTree(Q.reshape(-1, 3)); HU = ['Torso'] + [f'Manta{a}_{c}' for a in FHM[1:] for c in CHM]
    def pesos(X_):
        dd, ii = arbol.query(X_, k=4); w4 = 1/np.maximum(dd, 1e-5)**2; w4 /= w4.sum(1, keepdims=True); uv = (G[ii]*w4[..., None]).sum(1); w = np.zeros((len(X_), len(HU))); fi, co = uv[:, 1]*(FM - 1), uv[:, 0]*(CM - 1); fh, chh = np.array(FHM, float), np.array(CHM, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(chh, co, 'right') - 1, 0, len(chh) - 2); a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - chh[j])/(chh[j + 1] - chh[j]), 0, 1); n = np.arange(len(X_)); K = len(CHM); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
        for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, c)), q)
        return HU, w
    m.blandas['Manta'] = pesos

COSTURA_D = [(0, V(.196, 1.352, .222)), (.28, V(.240, 1.424, .120)), (.55, V(.262, 1.452, -.010)), (.80, V(.236, 1.436, -.120)), (1, V(.176, 1.412, -.200))]        # por el lado del cuello
RUEDO_D = [(0, V(.300, 1.170, .232)), (.25, V(.440, 1.130, .190)), (.50, V(.556, 1.120, .010)), (.75, V(.470, 1.130, -.185)), (1, V(.310, 1.170, -.262))]           # y por el del brazo
def hombro_drapeado(m):
    """La cortina recogida sobre el hombro izquierdo: nace del broche, tapa la hombrera y se mueve a medias con ella."""
    c = HOMBRO + V(.026, .004, 0); r = V(.208, .186, .222); C_, F_ = 41, 15; mal = []
    for i in range(F_):
        v = i/(F_ - 1); f = []
        for j in range(C_):
            u = j/(C_ - 1); a, b = curva(COSTURA_D, u), curva(RUEDO_D, u); p = mz(a, b, v); q = (p - c)/r; k = float(np.linalg.norm(q)); p = c + q/max(k, 1e-6)*r if k < 1 else p; o = uni((p - c)*V(1, .55, 1) + V(0, .02, 0)); f.append((p + o*(.014 + .013*math.cos(u*2*math.pi*8.5)*(.45 + .55*v)), o))
        mal.append(f)
    m.pieza('Drapeado', (0, 0, 0), 'Torso'); tela(m, mal, .012, lambda u, v, cc, n: G1 if .84 < u < .92 else C1 if u >= .92 else T3 if v < .03 or v > .97 else (T1, T2)[int(v*17) % 2] if int(u*13) % 5 else mz((T1, T2)[int(v*17) % 2], T0, .45), jit=.04)
    for j in range(1, C_ - 1, 3): p, o = mal[-1][j]; q, _ = mal[-2][j]; d = uni(p - q); m.tubo([p - d*.010 - o*.008, p + d*.022 - o*.008], [.004, .004], G2, 'Pelo', n=4); bola(m, p + d*.038 - o*.008, .0215, (C0, T0, C0, G0)[(j//3) % 4], n=8, jit=.07)
    for u in (.10, .28, .46, .64, .82): a = curva(COSTURA_D, u); t = uni(curva(COSTURA_D, min(1, u + .02)) - curva(COSTURA_D, max(0, u - .02))); o = uni(a - V(0, 1.30, 0)); aro(m, a + o*.026, t, .032, .0078, G1, n=14, n2=6)
    m.tubo([curva(COSTURA_D, u) + uni(curva(COSTURA_D, u) - V(0, 1.30, 0))*.030 for u in np.linspace(0, 1, 13)], [.0100]*13, L1, 'Pelo', n=6)
    def pesos(X_): a = np.array([curva(COSTURA_D, u) for u in np.linspace(0, 1, 17)]); q = np.linalg.norm(X_[:, None] - a[None], axis=2).min(1); k = np.clip((q - .03)/.16, 0, 1); k = k*k*(3 - 2*k); return ['Torso', 'HombreraD'], np.stack([1 - k, k], 1)
    m.blandas['Drapeado'] = pesos

def picos(m):
    """Las dos puntas que quedan sueltas debajo del broche."""
    A = V(.188, 1.322, .238)
    for q_, (d0, d1, L, w) in zip('AB', ((V(.40, -.80, .50), V(.10, -1, .12), .330, .070), (V(.02, -.90, .45), V(-.06, -1, .14), .245, .056))):
        x = A.copy(); K = 9; P_ = []
        for i in range(K + 1): u = i/K; d = uni(mz(d0, d1, suave(u))); P_.append((x.copy(), d)); x = x + d*L/K
        h0 = m.pieza(f'Nudo{q_}0', A, 'Torso'); h1 = m.pieza(f'Nudo{q_}1', P_[5][0], h0); m.pieza(f'Nudo{q_}', (0, 0, 0), h0); malla = []
        for i, (q, d) in enumerate(P_): u = i/K; S = uni(cruz(Z, -d) + V(0, 0, .22*math.sin(u*5))); n_ = uni(cruz(S, d)); n_ = n_ if n_[2] > 0 else -n_; malla.append([(q + S*v*w*(.34 + .66*suave(u*1.8)) + n_*(.016*math.cos(v*7 + u*2)), n_) for v in np.linspace(-1, 1, 9)])
        tela(m, malla, .011, lambda u, v, c, n: (G1 if u < .95 else C1) if u > .88 else (T1, T2)[int(v*8) % 2], jit=.05)
        for v in (-.75, 0, .75): p, d = malla[-1][int((v + 1)*4)][0], P_[-1][1]; m.tubo([p - d*.008, p + d*.020], [.004, .004], G2, 'Pelo', n=4); bola(m, p + d*.034, .0205, (C0, T0, G0)[int(v*2) % 3], n=8, jit=.07)
        ej = uni(P_[-1][0] - A); t1 = float(np.dot(P_[5][0] - A, ej)); m.blandas[f'Nudo{q_}'] = (lambda X_, A=A, ej=ej, t1=t1, L=L, h=(h0, h1): (list(h), (lambda k: np.stack([1 - k, k], 1))(np.clip(((X_ - A) @ ej - t1 + .22*L)/(.44*L), 0, 1))))

BROCHE = (V(.186, 1.352, .250), uni(V(.46, .16, .87)), Y, .074)
def broche_vivo(m):
    c, F, U, r = BROCHE; m.pieza('Broche', c, 'Torso'); H.broche(m, c, F, U, r); m.pieza('BrocheOjos', c + F*r*.50, 'Broche', .002); U = uni(U - F*np.dot(U, F)); S = np.cross(U, F)
    for sg in (1, -1): p = c + (S*sg*.29 + U*.10 + F*.60)*r; bola(m, p, (.155*r, .110*r, .07*r), V(1, 1, 1), 'IrisLuz', n=9, eje=U, jit=0); m.gema(p + F*.055*r, F, .040*r, .03*r, U2, 'Piel', n=6, aplana=.5)      # abiertos, dorados: solo cuando ruge


# ------------------------------------------------------------------------------ lo que cambia según lo que lleve puesto
def _aparte(m, pieza, ranura, f, *a, **k):
    """Corre f en un modelo de prueba y se trae solo las caras de `pieza`, anotadas en su ranura: para tener la pata con y sin sandalia."""
    q = Modelo(NOMBRE, 5); E.materiales(q); g = dict(EJE_OJO), dict(E.EJES_MANO); f(q, *a, **k); m.en(pieza)
    for c in q.piezas[pieza]['caras']: mt = c[3] + '|' + ranura; m.mats.setdefault(mt, m.mats[c[3]]); m.piezas[pieza]['caras'].append([c[0], c[1], c[2], mt])
def pierna_viva(m, sg):
    l = 'D' if sg > 0 else 'I'; viste(m, lambda n, c: 'pantalones' if n[:-1] in ('Canilla', 'Rodillera') else 'zapatos' if n[:-1] == 'Pie' else None, H.pierna, m, sg)
    _aparte(m, 'Pie' + l, 'sin_zapatos', lambda q: (q.pieza('Canilla' + l, (0, 0, 0)), H.pie_(q, sg, l, TOBILLO*V(sg, 1, 1), random.Random(80 + sg), False)))
def pelo_solo(m):
    """Sin nada puesto: las mismas funciones del pelaje de él, con las medidas y los colores de ella, y sin cicatrices. A ella no la tocan."""
    PJ.TRONCO_L = [(.900, -.005, .214, .178, .180), (.965, .000, .222, .186, .184), (1.040, .008, .242, .204, .194), (1.130, .012, .272, .224, .208), (1.220, .012, .292, .234, .216), (1.300, .010, .288, .222, .216), (1.370, .006, .254, .186, .198), (1.430, .010, .188, .148, .158), (1.480, .014, .134, .118, .128)]
    PJ.CADERA_L = [(.680, -.010, .100, .110, .110), (.720, -.010, .210, .178, .184), (.790, -.010, .274, .212, .226), (.850, -.008, .262, .204, .212), (.890, -.006, .224, .180, .186), (.930, -.005, .170, .140, .140)]
    PJ.P_TL, PJ.P_CL = tabla(PJ.TRONCO_L), tabla(PJ.CADERA_L); PJ.TAJOS, PJ._TJ = [], [np.array([[90.0, 90.0], [91.0, 91.0]])]; PJ.TRENZA_G = 180.0
    PJ.CLARO, PJ.OSCURO, PJ.CREMA = ((O2, O1), (O2, O0), (O3, O0)), ((O5, O4), (O4, O3)), ((C2, C0), (C1, C0)); PJ.BASE_P, PJ.RAYA_P = (O3, O2), (O5, O4); PJ.melena_lomo = lambda m: None
    viste(m, 'sin_armadura', PJ.torso, m); viste(m, 'sin_armadura', PJ.brazos, m); viste(m, 'sin_pantalones', PJ.caderas, m); viste(m, 'sin_pantalones', PJ.piernas, m)


# ------------------------------------------------------------------------------ el mandoble
def _ejes_arma(): d, n, s = E.EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); return H.AGARRE(W0, d, n), uni(s), uni(d), uni(np.cross(uni(s), uni(d)))
def arma(m):
    """Con la hoja sin una mella. El juguete del pomo cuelga en dos tramos: el cordel y el cascabel con sus plumas."""
    G, a, f, n = _ejes_arma(); H.mandoble(m, G, a, f, colgante=False); m.piezas['Mandoble'].update(pivote=G, padre='ManoI'); A = G - a*.355; m.pieza('Cinta', A, 'Mandoble'); B = A - Y*.115 + marco(-Y, Z)[0]*.012; m.pieza('Cascabel', B, 'Cinta'); m.en('Cinta'); H.juguete(m, A, -Y); T_ = m.piezas['Cinta']['caras']
    m.piezas['Cascabel']['caras'] = [c for c in T_ if c[0].mean(0)[1] < B[1] + .006]; m.piezas['Cinta']['caras'] = [c for c in T_ if c[0].mean(0)[1] >= B[1] + .006]


# ------------------------------------------------------------------------------ épico y legendario
def epico(m):
    """Le brotan cristales donde a él le crecen púas: en las puntas de las hojas, alrededor del broche, en la tiara y a lo largo de la trenza."""
    az = random.Random(77)
    def hombros():
        H_ = HOMBRO*V(-1, 1, 1); m.en('HombreraI')
        for x, y, z, dx, dy, dz, L, r in ((.075, .150, .000, .55, 1, .0, .210, .032), (.035, .155, .070, .25, 1, .55, .150, .026), (.035, .155, -.070, .25, 1, -.60, .165, .026), (.140, .095, .050, 1, .55, .35, .120, .021), (.140, .095, -.055, 1, .55, -.40, .120, .021)): cristal(m, H_ + V(-x, y, z), V(-dx, dy, dz), L, r, az)
        c, F, U, r = BROCHE; S = np.cross(U, F); m.en('Broche')
        for i in range(7): t = math.radians(-60 + 50*i); d = S*math.cos(t) + U*math.sin(t); cristal(m, c + d*r*1.12 - F*r*.10, d + F*.35, (.085, .115, .085, .110, .085, .115, .085)[i], .0165, az)
        cu = _en_trenza()
        for t, g in ((.24, 160), (.42, 200), (.62, 165), (.80, 195)): p = cu(LARGO_T*t); d = polar(g); m.en(f'Trenza{min(N_TRENZA - 1, int(N_TRENZA*t))}'); cristal(m, p + d*.070, d + Y*.45, .115, .020, az)
    def cresta():
        m.en('Casco')
        for a, L in ((0, .150), (17, .118), (-17, .118), (32, .088), (-32, .088)): p, n = en_cara(m, a, 52 + abs(a)*.12); cristal(m, p + n*.018, uni(n*.45 + Y*1.0 + X*a*.012), L, .021, az)
    def pomo():
        m.en('Mandoble'); G, a, f, n = _ejes_arma(); [cristal(m, G + a*.300 + f*sg*.150, a*.95 + f*sg*.45, .150, .022, az) for sg in (1, -1)]; [cristal(m, G - a*.306 + d*.050, d - a*.3, .070, .016, az) for d in (f, -f)]
    viste(m, lambda n, c: 'casco_epico' if n.startswith('Trenza') else 'armadura_epico', hombros); viste(m, 'casco_epico', cresta); viste(m, 'arma_epico', pomo)

def _hoja_luz(m, p, d, n, L, w, az, nervio=True):
    """Una hoja de luz: blanca, afinada en las dos puntas y con la nervadura de oro."""
    d = uni(d); n = np.asarray(n, float); m.mechon(p, uni(d + V(az.uniform(-.03, .03), 0, 0)), L*az.uniform(.96, 1.04), w, .011, C0, C0, arriba=n, dobla=n*.10, quilla=.7, perfil=((0, .10), (.16, .70), (.42, 1), (.72, .66), (1, .03)), mat='Pluma', jit=.03, jit_p=.03)
    if nervio: c = lambda u: p + (d*u + n*.10*u*u)*L + uni(n)*.011; m.tubo([c(u) for u in (.10, .40, .70, .92)], [.0050, .0075, .0055, .0015], G1, 'Pluma', n=4, jit=0)
def legendario(m):
    """Él lleva un sol; ella caza de noche: una media luna detrás de la cabeza, y las alas son de hojas largas que caen como una capa."""
    az = random.Random(88)
    def alas():
        for l, sg in (('D', 1), ('I', -1)):
            A, B, C = V(sg*.120, 1.345, -.300), V(sg*.455, 1.625, -.430), V(sg*.760, 1.560, -.540); h0 = m.pieza('Ala' + l, A, 'Torso'); h1 = m.pieza('AlaP' + l, B, h0); at = V(0, .05, -1)
            m.en(h0); m.tubo([A, mz(A, B, .5) + Y*.045, B], [.034, .031, .024], oro, 'Metal', n=7, jit=.03); m.en(h1); m.tubo([B, mz(B, C, .5) + Y*.040, C], [.024, .020, .009], oro, 'Metal', n=7, jit=.03)
            for i in range(8): t = i/7; an = math.radians(mz(-97, -22, t**1.25)); m.en(h1); _hoja_luz(m, mz(B, C, t) + Y*.030*math.sin(math.pi*t) - at*.010*i, V(sg*math.cos(an), math.sin(an), -.08 - .02*i), at, mz(.86, .50, t), .052, az)
            for i in range(6): t = i/5; an = math.radians(mz(-99, -95, t)); m.en(h0); _hoja_luz(m, mz(A, B, .14 + .86*t) - at*.006*i, V(sg*math.cos(an)*.6 + sg*.10, math.sin(an), -.08), at, mz(.40, .80, t), .050, az)
            for q, (P0, P1, N, L) in enumerate(((A, B, 7, .22), (B, C, 6, .20))):
                m.en((h0, h1)[q])
                for i in range(N): t = (i + .5)/N; d = V(sg*(.18 + .50*q*t), -1 + .45*q*t, .05); _hoja_luz(m, mz(P0, P1, t) - at*.030, d, at, L, .040, az, False); _hoja_luz(m, mz(P0, P1, t) - at*.045 + Y*.01, d, at, L*.58, .032, az, False)
    def luna():
        c = _h0(0, .150, -.300); m.pieza('Halo', c, 'Cabeza'); P, R_ = [], []
        for i in range(29): t = i/28; a = math.radians(90 + 38 + (360 - 76)*t); g = math.sin(math.pi*t)**.75; r = .345 - .030*g; P.append(c + V(math.cos(a), math.sin(a), 0)*r + V(0, -.018, 0)); R_.append(.004 + .038*g)
        m.tubo(P, R_, V(1, 1, 1), 'Aureola', n=8, arriba=Z, aplana=.35, jit=0)
        for i in range(13): a = math.radians(180 + 180*i/12); d = V(math.cos(a), math.sin(a), 0); L = .150 if i % 2 == 0 else .090; m.mechon(c + d*.372 - Y*.018, d, L, .019, .008, V(1, 1, 1), V(1, 1, 1), arriba=Z, quilla=1, mat='Aureola', perfil=((0, .25), (.3, 1), (.7, .5), (1, 0)), jit=0, jit_p=0)      # rayitos, como pestañas de la luna
        e = c + V(0, .352, 0); m.loft([np.array([e + V(math.sin(math.pi*j/5)*r*k, math.cos(math.pi*j/5)*r*k, z) for j, r in ((j, .070 if j % 2 == 0 else .028) for j in range(10))]) for z, k in ((-.012, .2), (0, 1), (.012, .2))], V(1, 1, 1), 'Aureola', jit=0, jit_p=0)      # y una estrella entre las puntas
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            K = TOBILLO*V(sg, 1, 1); m.en('Pie' + l)
            for i, (an, L) in enumerate(((66, .185), (44, .165), (22, .130))): a = math.radians(an); _hoja_luz(m, K + V(sg*.086, .010 - .02*i, -.030), V(sg*.42, math.sin(a), -math.cos(a)), V(sg, .1, .2), L, .030, az)
    viste(m, 'armadura_legendario', alas); viste(m, 'casco_legendario', luna); viste(m, 'zapatos_legendario', tobillos)


# ------------------------------------------------------------------------------ efectos: su caja y la polilla
CAJA = dict(w=.40, d=.34, h=.34)
def caja_viva(m):
    """La caja del secreto, en piezas: el cuerpo (CajaG) y las cuatro solapas (CajaS0 a 3: adelante, atrás, a su izquierda, a su derecha), que se abren solas."""
    w, d, h = CAJA['w'], CAJA['d'], CAJA['h']; g = .012; W0_, W2_ = H.W0, H.W2; col = lambda u, k, cc, n: mz(W2_, W0_, min(1, max(0, .50 + .35*n[1] + .22*n[2]))); N0 = NOMBRE
    m.pieza('CajaG', (0, 0, 0), N0, .002); m.caja(V(0, g, 0), X, Z, Y, (w, d, g), W2_, b=.1); so = []
    for S, D_, a, p in ((X, Z, w, d), (X, -Z, w, d), (Z, X, d, w), (Z, -X, d, w)):
        m.loft([np.array([D_*(p + (y/h)*.018 + e) + S*(a + (y/h)*.018)*s + Y*y for s, e in ((-1, -g), (1, -g), (1, g), (-1, g))]) for y in (0, h*.5, h)], col, jit=.03); so.append((S, D_, a, D_*(p + .022) + Y*h))
    t = Z*(d + .034); m.caja(t + Y*h*.5, X, Y, Z, (.032, h*.5, .003), rgb('#f3e2b8'), b=.1, jit=.02); o, an = H.letras('FRÁGIL', 0, 0, .092, .062, .024)
    for tr in o: m.tubo([t + V(-(x - an/2)*1.05, h*.66 - y, .020) for x, y in tr], [.0090]*len(tr), H.R_, 'Pelo', n=4, aplana=.5, jit=0, arriba=Z)
    for x in (-.300, .300): [m.tubo([t + V(x + a, h*.5 + b, .010) for a, b in L], [.0085]*len(L), U1, 'Pelo', n=4, aplana=.5, jit=0, arriba=Z) for L in (((0, .085), (0, -.085)), ((-.036, -.045), (0, -.092), (.036, -.045)))]
    for i, (S, D_, a, o) in enumerate(so): m.pieza(f'CajaS{i}', o, N0, .002); m.loft([np.array([o + D_*.185*t + S*(a - .012*t)*s + Y*e for s, e in ((-1, -g*.7), (1, -g*.7), (1, g*.7), (-1, g*.7))]) for t in (0, .5, 1)], col, jit=.03)      # acostadas hacia afuera; se giran alrededor del borde
    m.pieza('CajaP', (0, 0, 0), N0, .002); H.carton(m, V(0, 0, 0), X, Y, Z, .150, .180, .012)                          # y plegada, como la lleva al cinto pero en la mano
def polilla(m):
    """Lo que caza cuando está quieta: una polilla de luz que no se deja."""
    N0 = NOMBRE; W = V(1, 1, 1); m.pieza('Polilla', (0, 0, 0), N0, .002); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=6, p=2, fase=.5) for z, r in ((-.040, .004), (-.018, .013), (.010, .015), (.030, .011), (.040, .004))], W, 'Brillo', jit=0, jit_p=0); [m.tubo([V(s*.004, .004, .036), V(s*.020, .022, .060)], [.0022, .0014], W, 'Brillo', n=4, jit=0) for s in (1, -1)]
    for l, s in (('D', 1), ('I', -1)):
        m.pieza('Polilla' + l, (0, 0, 0), N0, .002)
        for P in (((.008, .030), (.060, .066), (.105, .058), (.098, .018), (.050, -.004), (.008, .0)), ((.008, .004), (.050, -.008), (.074, -.040), (.052, -.070), (.022, -.052), (.008, -.012))): m.loft([np.array([V(s*x, y_, z) for x, z in P]) for y_ in (-.0025, .0025)], W, 'Agua', jit=0, jit_p=0)
def efectos(m):
    V_.efectos(m)
    for n in [n for n in m.orden if n.startswith(('OvilloG', 'Hebra'))]: del m.piezas[n]; m.orden.remove(n)
    caja_viva(m); polilla(m)
EFECTOS = tuple(n for n in V_.EFECTOS if n not in ('OvilloG', 'Hebra')) + ('CajaG', 'CajaS', 'CajaP', 'Polilla'); V_.EFECTOS = EFECTOS

def furia_viva():
    """La Furia del bosque: en ella se prenden la trenza, la punta de la cola, la nuca y el filo."""
    F = [q for q in V_.furia_viva() if not (q[0].startswith('Gola') or (q[0].startswith('NucaB')))]; az = random.Random(45); cu = _en_trenza()
    for i in range(N_TRENZA):
        for capa, L, w in ((0, .32, .050), (1, .22, .038), (2, .14, .026)):
            for j in range((5, 4, 3)[capa]): s = LARGO_T*(i + az.uniform(.05, .95))/N_TRENZA; d = uni(cu(s + .02) - cu(s - .02)); S, N = marco(d, -Z); t = az.uniform(0, 2*math.pi); e = S*math.cos(t) + N*math.sin(t); llama(F, f'Trenza{i}', cu(s) + e*.09, e + d*.2, Y*.8 + e*.6, e, L*az.uniform(.75, 1.2), w, capa, az.uniform(0, 1), az.uniform(-.8, .8))
    return F


# ------------------------------------------------------------------------------ armar todo
def armar(m):
    """Todo lo que se le puede poner. Lo que va sin ranura (cara, pelo, trenza, cola, manos) se ve siempre y es solo cuerpo; la cortina, el broche y los brazales
    vienen con la armadura; el cinto y el cartón, con los pantalones; el frontal, las plumas y las argollas, con el casco."""
    for d in (E.EJES, E.EJES_MANO, EJE_OJO, EJE_COM): d.clear()
    E.GESTO.clear(); viste(m, lambda n, c: 'pantalones' if n == 'Cadera' else 'armadura', H.cuerpo, m); viste(m, 'armadura', H.peto, m); cabeza_viva(m); [H.oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo_vivo, H.ceja) for s in (1, -1)]; H.rayas(m); E.pelusa(m); V_.bigotes_vivos(m); H.flequillo(m)
    for s in (1, -1): H.brazo(m, s, False); viste(m, 'armadura', H.brazal, m, s); viste(m, 'armadura', H.hombrera, m, s); pierna_viva(m, s)
    viste(m, 'pantalones', H.cinto, m); viste(m, 'pantalones', H.caja_plegada, m); melena_viva(m); pelo_solo(m); viste(m, joyas, trenza_viva, m); cola_viva(m); viste(m, 'armadura', manta_viva, m); viste(m, 'armadura', hombro_drapeado, m); viste(m, 'armadura', picos, m); viste(m, 'armadura', broche_vivo, m)
    viste(m, 'casco', H.casco, m); viste(m, 'arma', arma, m); epico(m); legendario(m); efectos(m); m.extra = dict(fuego=furia_viva())

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90):
    m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import maine_coon_hembra_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.extra['fuego'] = [(n, p*escala, uv, c, f) for n, p, uv, c, f in m.extra['fuego']]; m.escala = escala; return m

if __name__ == '__main__':
    import maine_coon_hembra_vivo as G
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/mv/Hembra.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40))); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G.desviste(m, ro).escribir(sal, piel=True, sueltas=G.efectos_de(m)))
