"""La concha del Caracol ermitaño: un templo de barro que es, de verdad, una concha en espiral.

Un solo alero de tejas nace en el portal (de donde sale el caracol) y sube dando vueltas, cada vez más chico, hasta el campanario. Por delante es un
templo: portal redondo con dos hojas de puerta, ventanas de luna y un letrero que cuenta los «DÍAS SIN RUIDO». Por atrás es la casa de Ratito, que se
quedó «un ratito»: puertita, felpudo, buzón, maceta, ampolletas de bayas y un tendedero con calcetines de a uno (las babosas tienen un solo pie).

    u = vueltas desde el portal (0) hacia arriba (VU). muro(u, v) da un punto de la pared; techo(u, t) uno del alero.
"""
from caracol_formas import *

EJE = uni(V(.050, 1, -.100)); CEN = V(0, .250, -.235)          # la torre va torcida, como el viejo que la carga
EX = uni(X - EJE*np.dot(X, EJE)); EZ = np.cross(EX, EJE)
WW, SB, VU, NS = 1.66, .385, 2.32, 20                         # cuánto crece por vuelta, tamaño abajo, vueltas y tramos por vuelta
RB = .355                                                     # radio de la base
CC = (.64 + .50/WW)/(1 - 1/WW)
def esc(u): return SB*WW**(-u)
def alt(u): return CC*(SB - esc(u)) + .5*SB
def dirr(f): return EX*math.sin(f) + EZ*math.cos(f)
def fi(u): return -TAU*u
def pt(u, r, y): s = esc(u); return CEN + EJE*(alt(u) + y*s) + dirr(fi(u))*r*s
def en_eje(y): return CEN + EJE*y
def alero(u): return pt(u, 1.27, .22)
def techo(u, t, h=0.0):
    """Punto del techo: t = 0 en el alero, 1 en la cumbrera; h = cuánto sobresale (en medidas de esa vuelta)."""
    a, b = pt(u, 1.27, .25), pt(u, .57, .66); n = uni(np.cross(b - a, dirr(fi(u) + .5*math.pi))); n = n if np.dot(n, EJE) > 0 else -n; comba = -.05*esc(u)*math.sin(math.pi*t); return a*(1 - t) + b*t + n*(h*esc(u) + comba), n
def muro(u, v, h=0.0):
    """Punto de la pared: v = 0 abajo, 1 bajo el alero. En la primera vuelta la pared baja hasta la base (redonda); más arriba, hasta la cumbrera de abajo."""
    s = esc(u); d = dirr(fi(u)); yt, rt = alt(u) + .25*s, .92*s
    if u < 1.0: yb, rb, pa = 0.0, RB, .050
    else: yb, rb, pa = alt(u) - .52*s, .92*s, .10*s
    q = lambda v: CEN + EJE*(yb + (yt - yb)*v) + d*(rb + (rt - rb)*v + pa*math.sin(math.pi*min(1, max(0, v)))**.8)
    p = q(v); t = q(min(1, v + .04)) - q(max(0, v - .04)); n = uni(np.cross(t, dirr(fi(u) - .5*math.pi))); n = n if np.dot(n, d) > 0 else -n; return p + n*h, n
def lado(u): return dirr(fi(u) - .5*math.pi)          # hacia dónde sube la espiral

PORTAL = CEN + EJE*.158 + EZ*(RB + .012); RP = .166; EP = uni(EZ + EJE*.06); SP = EX; NP = np.cross(EP, SP)          # portal: centro, radio y ejes (afuera, lado, arriba)
Y_CAMP = alt(VU) + .60*esc(VU); RC_ = .104                                                                       # campanario
U_LET, U_ATRAS = .195, .5


def paredes(m):
    m.pieza('Templo', CEN, m.nombre); az = m.az; NT = int(round(VU*NS)); filas = 5
    G = [[muro((i + .0)/NS, j/filas) for j in range(filas + 1)] for i in range(NT + 1)]
    def barro(u, v, c):
        r = ruido(c, 9.0, 3); hum = lim_(1.25 - v*3.2) if u < 1 else 0; q = mz(mz(B1, B0, lim_(r*1.5 - .35)), B2, lim_(.9 - 1.5*r)*.7); q = mz(q, B3, .72*hum); return mz(q, G2, .45*hum*lim_((ruido(c, 21, 5) - .52)*6))          # humedad abajo y manchas de musgo
    for i in range(NT):
        for j in range(filas):
            u, v = (i + .5)/NS, (j + .5)/filas; p = np.array([G[i][j][0], G[i + 1][j][0], G[i + 1][j + 1][0], G[i][j + 1][0]]); n = Modelo._normal(p); f = G[i][j][1]
            if np.dot(n, f) < 0: p, n = p[::-1], -n
            m.cara(p, uni(n), np.clip(barro(u, v, p.mean(0))*(1 + az.uniform(-.045, .045)), 0, 1), 'Barro')
    # postes de madera, algo chuecos, y la solera bajo el alero
    for k in range(int(VU*5) + 1):
        u = .0 + k/5 + (.012 if k % 2 else -.010)
        if u < .06 or .43 < u < .57 or .97 < u < 1.05 or u > VU - .02: continue
        s = esc(u); w = .021*(s/SB)**.7; P = [muro(u, v, .003) for v in np.linspace(.0, 1.0, 6)]
        m.loft([biselada(p, lado(u), n, w*(1.1 - .15*(j % 2)), w*.62, .35) for j, (p, n) in enumerate(P)], lambda uu, k_, c, n_: mz(M1, M0, lim_(.35 + .5*float(n_[1]) + .3*(k_ % 2))), 'Madera', jit=.07)
    for i in range(NT):
        a, b = muro(i/NS, .985, .004), muro((i + 1)/NS, .985, .004); s = esc((i + .5)/NS); m.loft([biselada(p, EJE, n, .030*s + .004, .024*s + .003, .35) for p, n in (a, b)], mz(M1, M2, .3), 'Madera', jit=.06)
    # remiendos: ladrillos a la vista donde se cayó el barro, y grietas
    for u, v, f in ((.335, .60, 1.0), (.80, .36, 1.1), (1.22, .52, .8), (.665, .74, .8)):
        s = esc(u)*f
        for a, b, w in ((-.13, .07, .10), (.09, .07, .10), (-.02, -.04, .11), (.18, -.04, .07), (-.19, -.04, .05), (.05, -.15, .10)):
            p, n = muro(u + a*s/(TAU*.95*esc(u)), v + b*s/(alt(u) + .25*esc(u) if u < 1 else .77*esc(u)), .002); m.caja(p, lado(u), uni(np.cross(n, lado(u))), n, (w*s*.92, .046*s, .008), mz(K1, K2, az.uniform(.1, .7)), 'Barro', b=.3, jit=.06)
    for u0, v0, L, sg in ((.12, .30, .075, 1), (.40, .30, .085, -1), (.74, .70, .10, 1), (.90, .55, .09, -1), (1.45, .55, .09, 1), (1.75, .60, .08, -1), (.27, .16, .06, 1)):
        P = []; u, v = u0, v0
        for q in range(6): P.append(muro(u, v, .0015)); u += sg*L*.20*(.6 + .5*math.sin(q*2.3)); v += .055*(1 if q % 2 else -.45)
        m.trazo(P, .0042, .0024, B4, 'Barro')

    # pajitas del adobe
    for _ in range(150):
        u, v = az.uniform(.05, VU - .1), az.uniform(.08, .92)
        if .43 < u < .57 or (.96 < u < 1.04): continue
        s = esc(u); p, n = muro(u, v, .0012); a = az.uniform(0, math.pi); e = lado(u)*math.cos(a) + uni(np.cross(n, lado(u)))*math.sin(a); L = az.uniform(.012, .026)*(s/SB)**.5; m.caja(p, np.cross(n, e), n, e, (.0016, .0010, L), (B0, B3, B2)[az.randrange(3)], 'Barro', b=.2, jit=.05)

def enredadera(m):
    """Sube por el lado derecho, del cimiento al alero: hojas y florcitas blancas."""
    m.en('Templo'); az = m.az
    for camino in (((.660, .0), (.648, .18), (.672, .36), (.650, .54), (.668, .72), (.640, .90)), ((.655, .20), (.625, .34), (.612, .50), (.622, .62)), ((.664, .40), (.690, .52), (.700, .66), (.692, .80)), ((.375, .0), (.385, .16), (.368, .30), (.382, .44))):
        cl = [(i, V(u, v, 0)) for i, (u, v) in enumerate(camino)]; T_ = np.linspace(0, len(camino) - 1, 6*len(camino)); P = [muro(*curva(cl, t)[:2], .006) for t in T_]; m.tubo([p for p, _ in P], [.0062 - .0036*i/len(P) for i in range(len(P))], H3, n=5, jit=.05, mat='Pelo')
        for i, (p, n) in enumerate(P[1:]):
            if i % 2 and az.random() < .35: continue
            u = curva(cl, T_[i + 1])[0]; e = lado(u)*(1 if i % 2 else -1); N = uni(np.cross(n, lado(u))); N = N if np.dot(N, EJE) > 0 else -N; d = uni(e + N*az.uniform(-.5, .5) + n*.5); hojita(m, p, d, az.uniform(.034, .050), .0165, n, H2, H1 if i % 3 else H0, dobla=-n*.22 - N*.10)
            if i % 7 == 3: q = p + n*.012 + N*.008; [m.mechon(q, uni((lado(u)*math.cos(g) + N*math.sin(g)) + n*.5), .0135, .0055, .0020, S0, S0, arriba=n, perfil=((0, .4), (.55, 1), (1, .3))) for g in (TAU*k/5 for k in range(5))]; m.gema(q + n*.003, n, .0045, .004, R0, 'Pelo', n=6)

def tejado(m):
    """Tejas curvas en tres filas, cada una con su tono; algunas de greda (los parches), y musgo donde no da el sol."""
    m.en('Templo'); az = m.az; NC = NS*2; FI = 3; NT = int(round(VU*NC))
    for i in range(int(VU*NS)):          # tabla de abajo del techo y canecillos
        a, b = i/NS, (i + 1)/NS; p = np.array([muro(a, 1.0)[0], muro(b, 1.0)[0], pt(b, 1.255, .205), pt(a, 1.255, .205)]); n = Modelo._normal(p); p, n = (p[::-1], -n) if np.dot(n, EJE) > 0 else (p, n); m.cara(p, uni(n), M2*(.85 + .2*(i % 2)), 'Madera')
        p = np.array([techo(a, 0, -.012)[0], techo(b, 0, -.012)[0], techo(b, 1, -.012)[0], techo(a, 1, -.012)[0]]); n = Modelo._normal(p); p, n = (p[::-1], -n) if np.dot(n, EJE) < 0 else (p, n); m.cara(p, uni(n), T4, 'Teja')
        s = esc(a); q0, q1 = pt(a, .93, .175), pt(a, 1.235, .165); tabla(m, q0, q1, .020*s + .003, .026*s + .003, EJE, M1, jit=.08)
    def teja(uc, f, col, chueca=0.0):
        s = esc(uc); t0, t1 = f/FI - .035, (f + 1)/FI + .085; secs = []; ds = lado(uc)
        for t, sube_, an in ((t0, .062, 1.10), (t0 + .02, .070, 1.12), ((t0 + t1)/2, .040, 1.02), (t1, .006, .90)):
            p, n = techo(uc, t, sube_); d = p - CEN; r = float(np.linalg.norm(d - EJE*np.dot(d, EJE))); w = math.pi*r/NC*an; e = uni(ds + n*chueca); h = np.cross(e, uni(np.cross(n, e))); h = h if np.dot(h, n) > 0 else -h
            secs.append(np.array([p + e*w*math.cos(a) + n*w*.74*math.sin(a) for a in np.radians((0, 38, 90, 142, 180))] + [p - n*w*.16]))
        m.loft(secs, lambda u, k, c, nn: mz(col[0], col[1], lim_(u*1.6)) if k != 5 else T4, 'Teja', jit=.06, jit_p=.05)
    for j in range(NT):
        uc = (j + .5)/NC
        for f in range(FI):
            r = az.random(); gre = r < .055; col = (K0, K1) if gre else ((T0, T1) if r > .80 else ((T1, T2) if r > .30 else (mz(T1, T2, .5), mz(T2, T3, .55)))); teja(uc, f, col, az.uniform(-.10, .10) if r < .15 else 0.0)
        # remate redondo del alero, con su botón de oro
        p, n = techo(uc, -.030, .062); s = esc(uc); o = uni(dirr(fi(uc)) - EJE*.25); w = math.pi*1.27*s/NC; disco(m, p + o*.004, o, w*.86, .0045 + .006*s, T2, 'Teja', n=9, col_canto=T3); m.gema(p + o*(.009 + .006*s), o, w*.36, .004, O1, 'Bronce', n=6)
    P = [techo(u, 0, -.030)[0] for u in np.linspace(0, VU, int(VU*NS) + 1)]; m.tubo(P, [.0125*(.55 + .45*esc(u)/SB) for u in np.linspace(0, VU, len(P))], mz(M1, M0, .4), 'Madera', n=5, jit=.05)          # viga del alero
    # cumbrera: soga de totora que sube con la espiral
    C = [techo(u, 1.02, .030)[0] for u in np.linspace(0, VU, 60)]
    for k in range(3): cordel(m, C[k*20:k*20 + 21], .0165*(1 - .20*k), (B1, B3), 'Tela', n=5, paso=1.5)
    # musgo y hongos sobre las tejas (más por atrás y en la primera vuelta)
    for u, t, r in ((.40, .30, .046), (.46, .62, .040), (.53, .20, .050), (.60, .55, .042), (.665, .25, .036), (.30, .75, .030), (.82, .40, .034), (1.42, .35, .032), (1.55, .60, .028), (1.02, .50, .024), (.215, .22, .026), (1.86, .40, .020), (.72, .72, .030)):
        p, n = techo(u, t, .10); musgo(m, p - n*.006, n, r, 10)
    for u, t, h, r, c in ((.345, .45, .030, .021, (K1, K2)), (.365, .25, .020, .014, (K1, K2)), (.63, .72, .032, .022, (ROSA2, ROSA3)), (1.50, .20, .022, .015, (K1, K2))): p, n = techo(u, t, .06); hongo(m, p, uni(n + EJE*.8), h, r, c)
    # flecos de barba de viejo que cuelgan del alero
    m.musgos = []
    for k, (u, L) in enumerate(((.405, .15), (.60, .17), (.70, .12), (.335, .10), (1.36, .09), (1.62, .10), (.90, .11))):
        b = pt(u, 1.24, .19); nom = f'Fleco{k}'; m.pieza(nom, b, 'Templo'); m.musgos.append(nom); ds = lado(u); do = dirr(fi(u))
        for i in range(9): x = (i - 4)*.010; hebra(m, b + ds*x - EJE*.002, -Y + ds*x*3 + do*az.uniform(-.10, .14), L*(1.15 - .06*abs(i - 4))*az.uniform(.70, 1.15), az.uniform(.0060, .0082), ds, do, az.uniform(0, TAU), az.uniform(.05, .11), (0, .011, 0, -.012)[i % 4], (V3, V2, V1) if i % 3 == 1 else (V2, V1, V0), n=5)

def base(m):
    """Cimiento de piedras de río y barro que chorrea sobre el lomo."""
    m.en('Templo'); az = m.az; n = 23
    for i in range(n):
        f = TAU*i/n + .06
        if abs((f + math.pi) % TAU - math.pi) < .44: continue          # ahí está el portal
        piedra(m, CEN + dirr(f)*(RB + .006) + EJE*az.uniform(.004, .018), (.052, .036 + .012*az.random(), .036), eje=EJE)
    for i in range(18):
        f = TAU*(i + .3)/18
        if abs((f + math.pi) % TAU - math.pi) < .40: continue
        d = dirr(f); m.mechon(CEN + d*(RB - .010) - EJE*.004, uni(-EJE + d*.32), az.uniform(.055, .12), .034, .020, B3, B4, arriba=d, dobla=-d*.25, perfil=((0, 1), (.45, .82), (.8, .62), (1, .12)), mat='Barro')
    for f, r_ in ((-1.15, .050), (-.80, .036), (-2.0, .044), (.95, .046), (1.6, .040), (2.35, .050), (-2.6, .048), (.62, .030)):          # musgo y pasto entre las piedras
        d = dirr(f); p = CEN + d*(RB + .022) + EJE*.024; musgo(m, p, uni(d + EJE*.8), r_, 11); [m.mechon(p + dirr(f + .5*math.pi)*az.uniform(-.03, .03), uni(EJE + d*az.uniform(.1, .7) + dirr(f + .5*math.pi)*az.uniform(-.4, .4)), r_*az.uniform(1.4, 2.6), .0062, .0030, G3, G1, arriba=d, dobla=d*.35 - EJE*.2, perfil=((0, .8), (.4, 1), (1, 0))) for _ in range(6)]
    G = [[CEN + dirr(TAU*j/24)*r + EJE*y for j in range(24)] for r, y in ((RB + .012, .006), (RB - .02, -.020), (RB*.6, -.034))]; malla(m, G, lambda c, n_, u, v: mz(B3, B4, u), 'Barro', cv=True, ref=CEN + EJE*.3)

def ventana(m, k, u, v, r, luz, cruz=0):
    """Ventana de luna: marco de madera, vidrio de papel encendido (pieza aparte, para poder apagarla) y celosía."""
    p, n = muro(u, v, .004); S = lado(u); N = uni(np.cross(n, S)); N = N if np.dot(N, EJE) > 0 else -N; m.en('Templo'); aro(m, p + n*.004, n, r, r*.17, mz(M1, M0, .3), 'Madera', n=14, n2=5, arriba=N, jit=.07); disco(m, p + n*.001, n, r*.94, .003, M3, 'Madera', n=12, arriba=N)
    for i in range(3) if cruz == 0 else ():
        a = (i - 1)*.52*r; h = math.sqrt(max(0, r*r - a*a)); m.tubo([p + n*.011 + S*a - N*h, p + n*.011 + S*a + N*h], [r*.050]*2, M1, 'Madera', n=4, jit=.05); m.tubo([p + n*.011 + N*a - S*h, p + n*.011 + N*a + S*h], [r*.050]*2, M1, 'Madera', n=4, jit=.05)
    if cruz == 1: m.tubo(espiral(p + n*.011, S, N, r*.10, r*.92, 1.9, 26), [r*.052]*26, M1, 'Madera', n=4, jit=.03)          # celosía en espiral
    m.pieza(f'Luz{luz}_{k}', p, 'Templo'); disco(m, p + n*.0055, n, r*.93, .0028, BLANCO, 'Ventana', n=14, arriba=N, jit=0); disco(m, p + n*.0072, n, r*.56, .0022, BLANCO, 'Ventana2', n=12, arriba=N, jit=0)

def portal(m):
    """El portal redondo de donde sale: aro doble de madera, alero propio en arco y dos hojas de puerta con media espiral cada una."""
    m.en('Templo'); c, e, S, N = PORTAL, EP, SP, NP; q = lambda a, r, z=0.0: c + (S*math.sin(a) + N*math.cos(a))*r + e*z
    # tubo hacia adentro (oscuro) y muro que lo rodea
    m.loft([np.array([q(TAU*k/18, r, z) for k in range(18)]) for z, r in ((.045, RP*1.0), (-.02, RP*.99), (-.16, RP*.90))], [M2, NEGRO], 'Madera', tapas=(False, True), hueco=True, jit=.05)
    m.loft([np.array([q(TAU*k/18, r, z) for k in range(18)]) for z, r in ((-.12, RP*1.30), (.010, RP*1.27), (.038, RP*1.12), (.040, RP*1.0))], lambda u, k, cc, n: mz(B2, B1, lim_(.5 + .5*n[1])), 'Barro', tapas=(False, False), jit=.05)
    for i in range(16):          # dovelas de madera
        a0, a1 = TAU*(i + .06)/16, TAU*(i + .94)/16; am = (a0 + a1)/2; m.loft([np.array([q(a, RP*.985, z), q(a, RP*1.13, z), q(a, RP*1.13, .030), q(a, RP*.985, .030)]) for a, z in ((a0, .062), (am, .068), (a1, .062))], mz(M1, M0, .2 + .6*(i % 2)), 'Madera', jit=.06)
    for i in range(16): m.gema(q(TAU*(i + .5)/16, RP*1.055, .069), e, .0075, .004, O1, 'Bronce', n=6)
    # alero en arco
    az = m.az; A0_ = 1.92; nt = 13; R1_, R2_ = RP*1.30, RP*1.42
    for i in range(nt):
        a = -A0_ + 2*A0_*i/(nt - 1); d = S*math.sin(a) + N*math.cos(a); t = np.cross(d, e); w = A0_*R2_/(nt - 1)*1.06
        for z0, z1, h0, h1 in ((-.015, .070, .012, .018), (.050, .128, .020, .034)):
            r = az.random(); col = (K0, K1) if r < .06 else ((T0, T1) if r > .7 else (T1, T2)); secs = []
            for z, h in ((z0, h0), ((z0 + z1)/2, (h0 + h1)/2), (z1, h1), (z1 + .004, h1 - .003)): p = c + d*(R1_ + h - .10*(z - .02)**2/.01*.10) + e*z; secs.append(np.array([p + t*w*math.cos(g) + d*w*.70*math.sin(g) for g in np.radians((0, 38, 90, 142, 180))] + [p - d*w*.2]))
            m.loft(secs, lambda u, k, cc, nn: mz(col[1], col[0], lim_(u*1.4)) if k != 5 else T4, 'Teja', jit=.06)
        disco(m, c + d*(R1_ + .036 + w*.10) + e*.136, e, w*.80, .006, T2, 'Teja', n=9, col_canto=T3); m.gema(c + d*(R1_ + .036 + w*.10) + e*.143, e, w*.34, .004, O1, 'Bronce', n=6)
    m.tubo([c + (S*math.sin(a) + N*math.cos(a))*(R1_ + .006) + e*.118 for a in np.linspace(-A0_ - .05, A0_ + .05, 17)], [.013]*17, mz(M1, M0, .5), 'Madera', n=5, jit=.05)
    for s in (1, -1):          # las puntas del arco se enroscan
        b = c + (S*math.sin(s*(A0_ + .05)) + N*math.cos(A0_ + .05))*(R1_ + .006) + e*.118; o = uni(S*s); P = espiral(b + o*.022 - N*.004, -o, N*-1, .024, .004, 1.3, 14); m.tubo(P, [.011 - .0055*k/13 for k in range(14)], O1, 'Bronce', n=5)
    t = c + N*(R1_ + .066) + e*.100; m.tubo(espiral(t + N*.030, S, N, .004, .036, 1.75, 24, fase=-.4), [.0045 + .0052*k/23 for k in range(24)], O1, 'Bronce', n=6); m.tubo([t - N*.040, t + N*.0], [.014, .010], O2, 'Bronce', n=6)          # remate: su emblema
    # hojas de puerta: cada una es media luna. En reposo, abiertas hacia los lados
    m.bisagra = {}
    for l, s in (('D', 1), ('I', -1)):
        b = c + S*s*RP*1.02 + e*.074; m.pieza('Puerta' + l, b, 'Templo'); m.bisagra[l] = dict(eje=N, s=s)
        ho = lambda x, y, z: b - S*s*(RP*1.02) + S*s*x + N*y + e*z          # medidas con la hoja cerrada
        nt_ = 4; xs = np.linspace(.004, RP*.985, nt_ + 1)
        for i in range(nt_):
            x0, x1 = xs[i] + .0012, xs[i + 1] - .0012; h = lambda x: math.sqrt(max(1e-6, RP*RP*.97 - x*x)); P = [(x0, -h(x0)), (x1, -h(x1)), (x1, h(x1)), (x0, h(x0))]; q0 = np.array([ho(x, y, .000) for x, y in P]); q1 = np.array([ho(x, y, .016) for x, y in P]); m.loft([q0, q1], mz(M0, M1, .25 + .5*(i % 2)), 'Madera', jit=.06)
        for y in (.080, -.080): w = math.sqrt(RP*RP*.94 - y*y); tabla(m, ho(.006, y, .0185), ho(w, y, .0185), .010, .0035, e, O2, 'Bronce', jit=.03); [m.gema(ho(x, y, .0225), e, .0055, .003, O1, 'Bronce', n=6) for x in np.linspace(.025, w - .018, 3)]
        P = [p for p in espiral(ho(0, 0, .0195), S, N, .010, .068, 1.62, 60, fase=.35) if np.dot(p - ho(0, 0, 0), S)*s > .001]; tr = []; L_ = [[P[0]]]
        for a_, b_ in zip(P, P[1:]): L_.append([b_]) if np.linalg.norm(a_ - b_) > .012 else L_[-1].append(b_)
        [m.tubo(t_, [.0068]*len(t_), O1, 'Bronce', n=5) for t_ in L_ if len(t_) > 2]          # media espiral: al cerrar se completa
        aro(m, ho(.030, -.030, .024), S, .015, .0032, O1, n=10, n2=5, arriba=N)

def numero(m, p, S, N, n, d, col, mat='Tinta', k=1.0): escribe(m, lambda x, y: p + S*x + N*y + n*.0015, d, .078*k, .050*k, .05, .0062*k, col, mat, n=5)
W_L, H_L = .178, .094
def ref_letrero():
    """Centro, lado, arriba y afuera del letrero (medidas de reposo)."""
    u = U_LET; n = uni(dirr(fi(u)) + EJE*.05); S = -lado(u); N = uni(np.cross(n, S)); N = N if N[1] > 0 else -N; return pt(u, 1.20, .175) - N*(H_L + .052), S, N, n
def letrero(m):
    """«DÍAS SIN RUIDO», con el número en una tablita que se cambia. Nunca pasa de cero."""
    u = U_LET; n = uni(dirr(fi(u)) + EJE*.05); S = -lado(u); N = uni(np.cross(n, S)); N = N if N[1] > 0 else -N; t = pt(u, 1.20, .175); az = m.az; W_, H_ = .178, .094; c = t - N*(H_ + .052); m.pieza('Letrero', t, 'Templo'); q = lambda x, y, z=0.0: c + S*x + N*y + n*z; m.letrero = dict(c=c, S=S, N=N, n=n)
    for s in (1, -1): cordel(m, [t + S*s*W_*.72, q(s*W_*.74, H_ + .004, .002)], .0048, (B1, B3), 'Tela', n=5); m.gema(q(s*W_*.74, H_ - .014, .014), n, .0065, .003, O2, 'Bronce', n=6)
    for i, (y0, y1) in enumerate(((-H_, -.033), (-.031, .031), (.033, H_))): w0, w1 = W_*(1 + az.uniform(-.03, .02)), W_*(1 + az.uniform(-.03, .02)); m.loft([np.array([q(-w0, y0, z), q(w1, y0, z), q(w1, y1, z), q(-w0, y1, z)]) for z in (-.009, .009)], mz(B1, B2, .25 + .35*(i % 2)), 'Madera', jit=.04)
    for x in (-W_*.92, W_*.92): tabla(m, q(x, -H_*1.06, .011), q(x, H_*1.06, .011), .010, .0045, n, M1, jit=.06)
    escribe(m, lambda x, y: q(x - .052, y + .045, .0115), 'DÍAS', .038, .0215, .0285, .0033, TINTA); escribe(m, lambda x, y: q(x - .052, y - .004, .0115), 'SIN', .034, .0205, .0275, .0031, TINTA); escribe(m, lambda x, y: q(x - .052, y - .054, .0115), 'RUIDO', .034, .0200, .0255, .0031, TINTA)
    p0 = q(.100, 0, .0125); m.gema(q(.100, .066, .017), n, .006, .006, S0, 'Bronce', n=6)
    m.cifras = []
    for k in range(4):          # tablitas del número: 0 a la vista, las demás guardadas
        nom = f'Cifra{k}'; m.pieza(nom, q(.100, .064, .014), 'Letrero', 1.0 if k == 0 else .002); m.cifras.append(nom); m.loft([np.array([p0 + S*a*.043 + N*b*.058 + n*z for a, b in ((-1, -1), (1, -1), (1, .86), (.8, 1), (-.8, 1), (-1, .86))]) for z in (.0, .0075)], S0 if k < 3 else S1, 'Madera', jit=.02); numero(m, p0 + n*.0085, S, N, n, str(k), (R3, U1, U1, U1)[k] if k else U1)

def campanario(m):
    m.en('Templo'); e = EJE; c = en_eje(Y_CAMP); q = lambda y, r, a: c + e*y + dirr(a)*r; az = m.az
    m.loft([np.array([q(y, r, TAU*k/12) for k in range(12)]) for y, r in ((-.30, RC_*1.12), (-.02, RC_*.98), (.004, RC_*1.0))], lambda u, k, cc, n: mz(B2, B1, lim_(.5 + .4*n[1] + .3*ruido(cc, 14))), 'Barro', jit=.05); disco(m, c + e*.010, e, RC_*1.22, .010, M0, 'Madera', n=12, col_canto=M1)
    for i in range(12): a = TAU*(i + .5)/12; m.gema(q(.010, RC_*1.23, a), dirr(a), .008, .004, O1, 'Bronce', n=6)
    hp = .200
    for i in range(4):
        a = TAU*(i + .5)/4; P = [q(.016, RC_*.96, a), q(hp*.5, RC_*.93, a), q(hp, RC_*.96, a)]; m.tubo(P, [.0135, .0115, .0125], [M1, M0], 'Madera', n=6, jit=.06); [m.tubo([q(y - .006, RC_*.96, a), q(y + .006, RC_*.96, a)], [.0165]*2, O2, 'Bronce', n=6) for y in (.030, hp - .016)]; b = TAU*(i + 1.5)/4; m.tubo([q(.062, RC_*.95, a), q(.062, RC_*.95, b)], [.0062]*2, M1, 'Madera', n=5, jit=.05); m.tubo([q(hp - .008, RC_*.96, a), q(hp - .008, RC_*.96, b)], [.0105]*2, M1, 'Madera', n=5, jit=.05)
    # techito: tejas hacia la punta, y la concha termina en un rulo de bronce
    n8 = 12; R_ = RC_*1.86; pr = lambda t: (hp - .012 + .128*t + .040*t*t*t - .020*math.sin(math.pi*t), R_*(1 - t)**.92 + .010)
    m.loft([np.array([q(pr(t)[0] - .010, pr(t)[1]*.97, TAU*k/n8) for k in range(n8)]) for t in (0, .33, .66, 1.0)], T4, 'Teja', tapas=(True, True))
    for i in range(n8):
        a = TAU*(i + .5)/n8; o = dirr(a); la = dirr(a + .5*math.pi)
        for f in range(3):
            t0, t1 = f/3 - (.05 if f == 0 else .02), (f + 1)/3 + .06; r = az.random(); col = (K0, K1) if r < .05 else ((T0, T1) if r > .75 else (T1, T2)); secs = []
            for t, h in ((t0, .011), ((t0 + t1)/2, .008), (min(1, t1), .002)): y, rr = pr(max(0, t)); rr = rr + (.012 if t < 0 else 0); p = c + e*y + o*rr; w = math.pi*rr/n8*1.05; nn = uni(e*.85 + o*.55); secs.append(np.array([p + la*w*math.cos(g) + nn*(w*.7*math.sin(g) + h) for g in np.radians((0, 38, 90, 142, 180))] + [p - nn*w*.2]))
            m.loft(secs, lambda u, k, cc, nx: mz(col[0], col[1], lim_(u*1.6)) if k != 5 else T4, 'Teja', jit=.06)
        y, rr = pr(0); p = c + e*(y + .008) + o*(rr + .012); disco(m, p, uni(o - e*.2), math.pi*rr/n8*.82, .005, T2, 'Teja', n=8, col_canto=T3); m.gema(p + o*.007, o, .006, .003, O1, 'Bronce', n=6)
    t = c + e*(pr(1)[0] - .006); m.tubo([t, t + e*.020], [.020, .015], O2, 'Bronce', n=8); g = uni(EZ*.55 - EX*.85); P = [t + e*.018] + espiral(t + e*.068, g, e, .052, .006, 1.55, 26, fase=-math.pi*.5); m.tubo(P, [.0125] + [.0125 - .0075*k/25 for k in range(26)], O1, 'Bronce', n=6); m.gema(t + e*.068, np.cross(g, e), .011, .012, O0, 'Bronce', n=7)
    # campana y badajo
    b = c + e*(hp - .012); m.pieza('Campana', b, 'Templo'); aro(m, b - e*.010, EX, .012, .0042, O2, n=9, n2=5, arriba=e); pf = ((-.018, .016), (-.024, .030), (-.040, .040), (-.072, .046), (-.096, .056), (-.112, .068), (-.118, .069))
    m.loft([np.array([b + e*y + dirr(TAU*k/16)*r for k in range(16)]) for y, r in pf], lambda u, k, cc, n: O3 if .30 < u < .42 or u > .90 else mz(O2, O1, lim_(.25 + .6*n[1] + .3*n[2])), 'Bronce', tapas=(True, False), jit=.02); m.loft([np.array([b + e*y + dirr(TAU*k/16)*r*.90 for k in range(16)]) for y, r in pf[1:]], O3, 'Bronce', tapas=(True, False), hueco=True)
    s_ = uni(EZ - EX*.9); m.tubo(espiral(b - e*.068 + s_*.050, np.cross(e, s_), e, .003, .017, 1.6, 18), [.0026]*18, O3, 'Bronce', n=4); m.pieza('Badajo', b - e*.030, 'Campana'); m.tubo([b - e*.030, b - e*.110], [.0040, .0045], O3, 'Bronce', n=5); bola(m, b - e*.122, .017, O2, 'Bronce', n=8)
    # cuerda: baja por fuera hasta el lado derecho del portal
    a = fi(.055); r0 = c + e*.02 + dirr(a)*RC_*1.15; r1 = pt(.945, 1.33, .28); m.en('Templo'); cordel(m, [r0, mz(r0, r1, .5) + dirr(a)*.012, r1], .0055, (B1, B3), 'Tela', n=5); m.pieza('Cuerda', r1, 'Templo'); L = .34; cordel(m, [r1, r1 - Y*L*.5 + V(.004, 0, .003), r1 - Y*L], .0062, (B1, B3), 'Tela', n=5); m.punta_cuerda = r1 - Y*L
    [bola(m, r1 - Y*y, .0125, B2, 'Tela', n=7) for y in (.12, .23, L)]; [m.mechon(r1 - Y*(L + .004), uni(V(math.sin(g)*.25, -1, math.cos(g)*.25)), .060, .0085, .006, U0, U1, arriba=V(math.sin(g), .2, math.cos(g)), mat='Tela') for g in (TAU*i/8 for i in range(8))]

def casa_de_ratito(m):
    """Atrás: todo lo que fue trayendo la que se quedaba «un ratito»."""
    m.en('Templo'); az = m.az; u = U_ATRAS; d = dirr(fi(u)); la = -lado(u); e = EJE; p, n = muro(u, .235, .004); N = uni(np.cross(n, la)); N = N if np.dot(N, e) > 0 else -N; r = .078
    # puertita rosada con ojo de buey en forma de corazón
    disco(m, p + n*.004, n, r*1.18, .008, V0, 'Madera', n=16, arriba=N, col_canto=S1); disco(m, p + n*.010, n, r, .008, ROSA2, 'Madera', n=16, arriba=N, col_canto=ROSA3); [m.tubo([p + n*.0185 + la*x - N*math.sqrt(r*r*.9 - x*x), p + n*.0185 + la*x + N*math.sqrt(r*r*.9 - x*x)], [.0017]*2, ROSA3, 'Madera', n=4) for x in (-.040, -.013, .014, .041)]
    H_ = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/20 for j in range(20))]; m.pieza('Luz5_0', p + N*.022, 'Templo'); m.loft([np.array([p + N*.022 + n*z + la*x*.00155 + N*y*.00155 for x, y in H_]) for z in (.016, .0205)], BLANCO, 'Ventana2', jit=0); m.en('Templo'); m.gema(p + la*.052 + n*.022 - N*.006, n, .0090, .010, O1, 'Bronce', n=7)
    # balcón de tablas sobre dos palos, felpudo HOLA
    b = CEN + d*(RB + .080) + e*.012
    for i in range(6): x = (i - 2.5)*.054; tabla(m, b + la*x - d*.095, b + la*x + d*(.075 + .012*(i % 2)), .0255, .0075, e, mz(M0, B2, .25 + .3*(i % 3)), jit=.07)
    [tabla(m, b + la*x - e*.018 - d*.09, b + la*x - e*.018 + d*.07, .009, .010, e, M1) for x in (-.11, .11)]
    fe = b + d*.012 + e*.0125; m.caja(fe, la, e, d, (.066, .0055, .040), G2, 'Tela', b=.2, jit=.05); m.caja(fe + e*.002, la, e, d, (.058, .0050, .033), G1, 'Tela', b=.2, jit=.05); escribe(m, lambda x, y: fe + e*.0085 + la*x - d*y, 'HOLA', .034, .0185, .0255, .0028, S0, 'Tela')
    # baranda, maceta con flor, buzón
    for x in (-.155, .155): m.tubo([b + la*x + d*.060 - e*.01, b + la*x*1.02 + d*.064 + e*.115], [.0085, .0075], M1, 'Madera', n=5)
    k = b - la*.118 + d*.020 + e*.010; m.loft([ovalo(k + e*y, la, d, r_, r_, n=9, p=2) for y, r_ in ((0, .021), (.034, .030), (.036, .034), (.044, .034), (.044, .027), (.038, .026))], [K1, K0], 'Barro'); m.tubo([k + e*.038, k + e*.075 + la*.006, k + e*.112], [.0042, .0036, .0032], H2, n=5); f = k + e*.118; do = uni(d + e*.45); Sx, Nx = marco(do, e); [m.mechon(f, uni((Sx*math.cos(g) + Nx*math.sin(g)) + do*.25), .034, .0135, .004, ROSA, S0, arriba=do, perfil=((0, .4), (.5, 1), (.85, .8), (1, .3))) for g in (TAU*i/6 for i in range(6))]; m.gema(f + do*.006, do, .0110, .007, R0, 'Pelo', n=7); [hojita(m, k + e*.055, uni(la*s_ + e*.5), .034, .012, e, H2, H1, dobla=-e*.3) for s_ in (1, -1)]
    z = b + la*.112 + d*.040; m.tubo([z, z + e*.082], [.0075]*2, M1, 'Madera', n=5); m.caja(z + e*.100, la, e, d, (.022, .018, .032), AGUA2, 'Madera', b=.35); m.caja(z + e*.119, la, e, d, (.0235, .0045, .034), rgb('#4a86b8'), 'Madera', b=.4); m.caja(z + e*.104 + la*.024 - d*.012, la, e, d, (.002, .013, .0032), U0, 'Madera'); m.caja(z + e*.110 + d*.038, la, uni(e + d*.4), uni(d - e*.4), (.013, .0012, .012), S0, 'Tela')          # siempre tiene correo
    # ampolletas de bayas por el alero
    P = [pt(x, 1.29, .10) - e*.012*(1 - ((i % 4) - 1.5)**2/2.25)*1.0 for i, x in enumerate(np.linspace(.335, .675, 17))]; m.tubo(P, [.0024]*17, TINTA, 'Tela', n=4); mats = ('Ventana2', 'Baya1', 'Baya2')
    m.pieza('Ampolletas', P[8], 'Templo'); [bola(m, P[i] - e*.013, (.0095, .0115, .0095), BLANCO, mats[(i//2) % 3], n=7, eje=e, jit=0) for i in range(1, 17, 2)]
    # tendedero con cuatro calcetines, cada uno de un par distinto
    AL = .315; a, c = b + la*.215 + d*.040 + e*AL, b - la*.215 + d*.040 + e*AL; m.en('Templo')
    for q, s in ((a, 1), (c, -1)): m.tubo([q - e*(AL + .03) - la*s*.040 - d*.02, q + e*.014], [.0085, .0070], mz(M1, B3, .4), 'Madera', n=5, jit=.07); m.tubo([q - la*.026 + e*.004, q + la*.026 + e*.004], [.0048]*2, M1, 'Madera', n=4)
    ln = lambda t: a*(1 - t) + c*t - e*.026*math.sin(math.pi*t); m.tubo([ln(t) for t in np.linspace(0, 1, 9)], [.0022]*9, B1, 'Tela', n=4); m.calcetines = []
    for i, (t, c0, c1) in enumerate(((.17, U0, S0), (.39, AGUA2, R0), (.61, H1, S0), (.83, R1, U1))):
        b0 = ln(t); nom = f'Calcetin{i}'; m.pieza(nom, b0, 'Templo'); m.calcetines.append(nom); s = 1 if i % 2 else -1; P = [b0 - e*.004, b0 - e*.030, b0 - e*.052, b0 - e*.066 + la*s*.012, b0 - e*.070 + la*s*.032, b0 - e*.068 + la*s*.040]
        m.tubo(P, [.0125, .0118, .0125, .0140, .0125, .004], lambda u, k, cc, n_, c0=c0, c1=c1: c1 if u < .14 or u > .82 or .34 < u < .48 else c0, 'Tela', n=7, aplana=.55, arriba=d, jit=.04); m.caja(b0 + e*.003, la, e, d, (.0032, .010, .0045), B1, 'Madera')

def ventanas(m):
    """Por vuelta: Luz0 abajo, Luz1 al medio, Luz2 arriba. En «La hora del silencio» se apagan de a una."""
    for k, (u, v, r, z, c) in enumerate(((.325, .60, .058, 0, 0), (.725, .60, .072, 0, 1), (.885, .46, .052, 0, 0), (1.105, .50, .043, 1, 0), (1.30, .50, .042, 1, 1), (1.52, .50, .037, 1, 0), (1.74, .50, .034, 1, 0), (1.92, .50, .030, 1, 0), (2.10, .50, .027, 2, 0), (2.25, .50, .024, 2, 0))): ventana(m, k, u, v, r, z, c)

def templo(m):
    paredes(m); enredadera(m); tejado(m); base(m); ventanas(m); portal(m); campanario(m); letrero(m); casa_de_ratito(m)
