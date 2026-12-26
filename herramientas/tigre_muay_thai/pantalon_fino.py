"""El pantalón de seda de Ocho: pliegues, brocado, llamas bordadas puntada por puntada, ruedo de lamé con flecos, cinturilla fruncida y la faja a cuadros."""
from ropa_fina import *
def pantalon(s):
    H, m = s.H, s.m; pi = math.pi; t = s.T['T']; caras = m.piezas['mundo']['caras']; az = np.random.default_rng(33); vi = s.viento
    # ---- arriba: la cadera, con los frunces que nacen de la cinturilla
    n = 200; A = np.linspace(0, TAU, n + 1)[:-1]; U = np.linspace(.02, .165, 18); uu, aa = np.meshgrid(U, A, indexing='ij'); P, N = t.punto(uu, aa, True); e = np.interp(uu, (.02, .05, .09, .13, .165), (.025, .029, .028, .025, .019)); fr = np.clip((uu - .075)/.09, 0, 1); G = P + N*(e + .0058*np.sin(aa*9 + 2) + .0036*np.sin(aa*17 + 5*uu) + .0034*fr*np.sin(aa*46 + 3*np.sin(aa*5)) + .0016*np.sin(aa*31 + uu*60))[..., None]; caras.append(rejilla(G, seda_v, 'Seda', True, True)); T0 = Tela(G); s.telas = [(T0.G[::2, ::4].reshape(-1, 3), T0.N[::2, ::4].reshape(-1, 3))]
    f = 15; j = np.repeat(np.array([3., 7., 11.]), f); q = np.tile(np.arange(f)*n/f, 3) + np.repeat(np.array([0, .5, 0]), f)*n/f; p, k = T0.en(j, q); florcita(caras, p, k, np.broadcast_to(V(0, 1, 0), p.shape), .0150, az)
    # ---- cinturilla: elástico fruncido entre dos cordones de oro
    n2 = 288; A2 = np.linspace(0, TAU, n2 + 1)[:-1]; U2 = np.linspace(.138, .250, 12); uu, aa = np.meshgrid(U2, A2, indexing='ij'); P, N = t.punto(uu, aa, True); e = np.interp(uu, (.138, .142, .246, .250), (.014, .031, .031, .014)); pl = np.where(np.abs((aa - pi/2 + pi) % TAU - pi) < .30, .25, 1.0); G2 = P + N*(e + .0022*pl*np.abs(np.sin(aa*48)))[..., None]; caras.append(rejilla(G2, lambda c, q_, i, j: mz(np.asarray(CR2), np.asarray(CR0), np.clip(.55 + .5*yn_(q_) + .25*(np.abs(np.sin(A2[j % n2]*48))[:, None] - .5), 0, 1)), 'Tela', True, True)); T2 = Tela(G2)
    for u in (.145, .243): P, N = t.punto(np.full(120, u), np.linspace(0, TAU, 120), True); cuerda(caras, P + N*.0335, .0074, (OR1, OR0, OR2), 'HiloOro', 1.5, 3, 4, 0)
    for u in (.160, .229): P, N = t.punto(np.full(300, u), np.linspace(0, TAU, 300), True); q = P + N*.0338; caras.append(tubos(np.stack([q[::3][:-1], q[::3][:-1]*.5 + q[1::3][:99]*.5 + N[1::3][:99]*.0008, q[1::3][:99]], 1), .0011, np.asarray(MA1)[None], 'Seda', 4))          # pespunte
    ocho(s, caras, lambda x, y: t.punto(.193 + y*1.30, pi/2 - x*8.2, True), .0325)
    # ---- las dos piernas
    for k, (l, sg) in enumerate((('D', 1), ('I', -1))):
        tp = s.T['P' + l]; nn = 208; mm = 46; B = np.linspace(0, TAU, nn + 1)[:-1]; F = np.linspace(0, 1, mm); ff, bb = np.meshgrid(F, B, indexing='ij'); la = .475 - .185*np.exp(-(((bb + pi) % TAU - pi)/.40)**2); u = .03 + (la - .03)*ff; P, N = tp.punto(u, bb, True); C, ex, ey = tp._en(u); R_ = np.cos(bb)[..., None]*ex + np.sin(bb)[..., None]*ey
        an = np.sin(bb*5 + 1.3*k) + .5*np.sin(bb*8 + 2.1); fin_ = .34*np.sin(bb*14 + 2.0*np.sin(bb*3 + k) + ff*1.6) + .20*np.sin(bb*23 + 1.1 + ff*3); ab = .007 + .014*np.minimum(1, ff/.22)**.6 + .030*ff**1.5; arr = .0022*np.sin(ff*17 + 2*np.sin(bb*4 + k))*np.exp(-((ff - .30)/.22)**2); G = P + R_*(ab + (an + fin_)*ff**1.3*.020 + arr)[..., None] + vi*(.105*ff*ff*(1 + .35*an))[..., None]
        caras.append(rejilla(G, seda_v, 'Seda', True, True)); caras.append(rejilla(G - R_*.0045, np.asarray(MA3)*.9, 'Seda', True, True, True)); T_ = Tela(G, afuera=C); s.telas.append((T_.G[::2, ::4].reshape(-1, 3), T_.N[::2, ::4].reshape(-1, 3)))
        # ruedo: banda de lamé entre dos cordones, rombos y flecos
        j1 = (mm - 1)*.875; J = np.linspace(j1, mm - 1.001, 7); jj, qq = np.meshgrid(J, np.arange(nn, dtype=float), indexing='ij'); p, q = T_.en(jj, qq); caras.append(rejilla(p + q*(.0022*np.sin(np.linspace(.15, 1, 7)*pi*.9)[:, None, None] + .0006), oro_v, 'Lame', True, True))
        for j_, r in ((j1, .0040), (mm - 1.001, .0058)): p, q = T_.en(np.full(nn + 1, j_), np.arange(nn + 1, dtype=float)); cuerda(caras, p + q*.0022, r, (OR1, OR0, OR2), 'HiloOro', 1.4, 2, 4, 0)
        nr_ = 34; qr = np.arange(nr_)*nn/nr_; jm = (j1 + mm - 1)/2
        for h in np.linspace(-.92, .92, 9): z = 1 - abs(h); a, na = T_.en(np.full(nr_, jm - z*1.65), qr + h*2.1); b, _ = T_.en(np.full(nr_, jm + z*1.65), qr + h*2.1); puntadas(caras, a + na*.0030, b + na*.0030, na, .0013, .0012, (MA1, MA0, MA2), 'Seda', az)
        p, q = T_.en(np.full(nr_, jm), qr + nn/nr_/2); [m.gema(a + b*.0026, b, .0036, .0030, OR0, 'Oro', n=8) for a, b in zip(p, q)]
        nf = 640; qf = az.uniform(0, nn, nf); p, q = T_.en(np.full(nf, mm - 1.001), qf); g, _ = T_.en(np.full(nf, mm - 4.0), qf); flecos(caras, p, nr(p - g)*.8 + q*.12 + V(0, -.45, 0) + vi*.7, .036, (OR1, OR0, OR2, OR1, MA1), az, .00125)
        # llamas de oro que suben desde el ruedo
        paso = nn/30.0; esc = (mm - 1)/8.0
        for i in range(0, 30, 5):
            for dx, alto_, w in ((0, 4.1, .0150), (1.75, 2.7, .0118), (3.4, 1.9, .0092)):
                def donde(v, i=i, dx=dx, alto_=alto_): j = (7.0 - alto_*v)*esc; q = (i + dx + 1.15*np.sin(v*3.0)*(.9 if dx == 0 else .55) - .35*v)*paso; p, no = T_.en(j, q); return p + no*.0010, no
                bordado(caras, donde, lambda v, w=w: w*((1 - v)**.62*(1 - .40*math.sin(min(1, v*1.5)*pi)) + .015), az=az, cols=(OR1, OR0, OR2))
                if dx == 0:          # el rulo que acompaña a la llama grande
                    for sd in (1, -1):
                        def rulo(v, i=i, sd=sd): a = v*4.6; r = 1.55*(1 - v*.80); j = (7.0 - 1.15)*esc - (np.sin(a)*r*.80 + 1.0*v)*1.9; q = (i + dx)*paso + sd*(3.6 + (1 - np.cos(a))*r*1.25); p, no = T_.en(j, q); return p + no*.0008, no
                        bordado(caras, rulo, lambda v: .0042*(1 - v*.55), az=az, paso=.0019, cordon=.0012, n=44)
        # brocado: florcitas en la misma seda, arriba de las llamas
        L = [(j, (q + (.5 if a % 2 else 0))*nn/11) for a, j in enumerate(np.array([.10, .24, .38, .52])*(mm - 1)) for q in range(11)]; p, q = T_.en(np.array([x[0] for x in L]), np.array([x[1] for x in L])); pr, _ = T_.en(np.array([x[0] for x in L]) - .6, np.array([x[1] for x in L])); florcita(caras, p + q*.0006, q, nr(pr - p), .0135, az)
    faja(s, caras)
def ocho(s, caras, donde, e):
    """El ๘ (ocho) bordado en oro, con un punto de sombra magenta por debajo."""
    L = np.array([(-.62, -.10), (-.42, .16), (-.12, .10), (-.10, -.22), (-.40, -.38), (-.70, -.12), (-.66, .40), (-.30, .72), (.10, .60), (.34, .22), (.44, -.30), (.62, -.55), (.86, -.30), (.98, .30), (1.10, .86)]); t = np.linspace(0, 1, len(L))
    def d(v, sube=.0330, k=1.0): a, b = (curva_(t, L[:, i], v) for i in (0, 1)); p, n = donde((a - .2)*e*1.25*k, b*e*1.15*k); return p + n*sube, n
    bordado(caras, lambda v: d(v, .0325, 1.0), lambda v: .0105 + .0022*math.sin(v*math.pi), cols=(MA2, MA1, MA3), mat='Seda', cordon=0, alto=.0008, n=110); bordado(caras, d, lambda v: .0076 + .0022*math.sin(v*math.pi), n=110, alto=.0040, cordon=.0015)
def faja(s, caras):
    """Paño a cuadros amarrado a un costado, con sus pliegues, el nudo y las dos puntas con flecos."""
    t = s.T['T']; pi = math.pi; az = np.random.default_rng(3); vi = s.viento; n = 220; A = np.linspace(0, TAU, n)
    for q, (u, r, f) in enumerate(((.2475, .0168, 0), (.2620, .0160, 1.7))):
        P, N = t.punto(np.full(n, u) + .0045*np.sin(A*2 + f), A, True); P = P + N*.0235; T_, S, B = marcos(P); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); th = TAU*np.arange(30)/30; tw = A[:, None]*2.2 + f; ra = r*(1 + .16*np.sin(th[None]*4 + tw*2) + .09*np.sin(th[None]*7 - tw*3)); G = P[:, None] + (S[:, None]*np.cos(th)[None, :, None] + B[:, None]*np.sin(th)[None, :, None])*ra[..., None]; caras.append(rejilla(G, lambda c, n_, i, j: cuadros(arc[np.minimum(i, n - 1)] + .002*j, (j + 5*(tw[np.minimum(i, n - 1), 0]))*.0052, .0125), 'Tejido', True, True))
    p, q = t.punto(np.array([.255]), np.array([pi*.93]), True); q = q[0]; p = p[0] + q*.045; S, B = marco(q)
    b, a = np.meshgrid(np.linspace(.03, pi - .03, 22), TAU*np.arange(34)/34, indexing='ij'); r = 1 + .12*np.sin(a*5 + b*3) + .07*np.sin(a*9 - b*5); G = p + ((S*(np.cos(a)*np.sin(b))[..., None]*.040 + B*(np.sin(a)*np.sin(b))[..., None]*.034 + q*np.cos(b)[..., None]*.030)*r[..., None]); caras.append(rejilla(G, lambda c, n_, i, j: cuadros(i*.0050, j*.0068, .0125), 'Tejido', True, True))
    th = np.linspace(0, TAU, 60); P = p + (S*.10 + q*.0)[None]*0 + (B*np.cos(th)[:, None]*.036 + q*np.sin(th)[:, None]*.034); caras.append(rejilla(P[:, None] + (S*np.linspace(-1, 1, 8)[:, None])[None]*.0135 + nr(P - p)[:, None]*(.004*np.sin(np.linspace(0, pi, 8)))[None, :, None], lambda c, n_, i, j: cuadros(i*.0040, j*.0040, .0125), 'Tejido', True))
    for i, (Lg, an, fz) in enumerate(((.40, .076, .9), (.31, .066, 1.25))):
        v = uni(V(-.25 - .15*i, -1, .10 - .25*i) + vi*1.1*fz); la = uni(np.cross(v, q)); no = np.cross(la, v); fu = np.linalg.norm(vi) > .3; f = np.linspace(0, 1, 60); x = np.linspace(-1, 1, 34); ff, xx = np.meshgrid(f, x, indexing='ij'); a_ = an*(.36 + .74*np.minimum(1, ff*1.25)); pl = (.0125*np.sin(xx*3 + ff*6)*ff + .0075*np.sin(xx*8 + 1 + i)*(1 - .55*ff) + .003*np.sin(xx*17 + ff*9)*(1 - ff)); G = p + v*(Lg*ff)[..., None] + no*(.028*np.sin(ff*5 + i)*ff + pl)[..., None] + q*(.02*ff)[..., None] + V(0, -.05, 0)*(ff*ff*fu)[..., None] + la*(xx*a_)[..., None]
        co = lambda c, n_, i_, j_: cuadros(i_*Lg/60, j_*2*an/34, .0125)
        for sd in (1, -1): caras.append(rejilla(G + no*sd*.0010, co, 'Tejido', True, vuelta=sd < 0))
        k = 150; x = az.uniform(-1, 1, k); r0 = np.stack([np.interp(x, np.linspace(-1, 1, 34), G[-1][:, w]) for w in range(3)], 1); flecos(caras, r0, np.broadcast_to(v, (k, 3)), .046, (CR0, CR1, AN1, AN0), az, .0013, 'Tejido')
        for x in np.linspace(-.92, .92, 9): c = np.array([np.interp(x, np.linspace(-1, 1, 34), G[-1][:, w]) for w in range(3)]); caras.append(tubos((c + v*.013 + (la*np.cos(th)[:, None] + no*np.sin(th)[:, None])*.0052)[None], .0024, np.asarray(CR1)[None], 'Tejido', 5))
