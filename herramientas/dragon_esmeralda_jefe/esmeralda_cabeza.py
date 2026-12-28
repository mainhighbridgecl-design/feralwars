"""Cabeza del Dragón Esmeralda. Lado D: ojo de oro, vivo. Lado I: la herida de siempre; el ojo que perdió y medio cuerno le crecieron de esmeralda."""
import math, numpy as np
from forma import *
import esmeralda as e
from esmeralda import cb, EC, CAB0, IX, LUT, LUT2, ESM, ESM2, MENTA, NOCHE, CAL, CAL2, CAL3, ORO, GEMA, ASTA, BOCA, LENGUA, PIEL
LO = lambda P: (np.asarray(P, float) - CAB0)/EC

def craneo():
    b = Bulto(); h, o, p = b.hueso, b.bola, b.par
    o((0, .07, .10), (.33, .29, .42), .1); h((0, .10, .30), (0, .005, 1.18), .255, .128, .12, esc=(1.0, .84, 1)); o((0, -.005, 1.27), (.120, .092, .13), .09); o((0, -.070, 1.365), (.060, .085, .055), .06)           # pico: el labio de arriba cae en punta
    h((0, .255, .40), (0, .115, 1.16), .050, .040, .06); o((0, .135, 1.02), (.05, .05, .12), .06)                                                    # caballete de la nariz
    p('hueso', (.075, .070, 1.31), (.110, .115, 1.10), .038, .046, k=.045)                                             # aletas de la nariz
    p('hueso', (.100, .195, .88), (.300, .345, .36), .050, .092, k=.05)                                  # ceño: arranca bajo en la nariz y sube hacia atrás
    p('hueso', (.300, .345, .36), (.385, .345, .02), .092, .052, k=.07)
    p('hueso', (.225, .00, .80), (.375, .035, .22), .055, .105, k=.09); p('bola', (.365, .00, .10), (.10, .13, .16), k=.10)     # pómulo
    p('hueso', (.185, -.085, .62), (.095, -.085, 1.27), .060, .062, k=.06); p('hueso', (.185, -.085, .62), (.30, -.05, .22), .060, .08, k=.08)          # labio
    p('bola', (.30, -.13, .02), (.12, .17, .20), k=.12)                                                   # músculo de la quijada
    p('hueso', (.16, .10, 1.02), (.215, .085, .72), .018, .05, k=.08)
    p('bola', (.325, .175, .535), (.100, .082, .125), k=.05, resta=True)                                   # cuenca
    p('bola', (.112, .092, 1.285), (.034, .020, .052), k=.025, resta=True); p('hueso', (.15, .045, 1.10), (.26, .10, .74), .014, .026, k=.05, resta=True)
    h((0, -1.13, .30), (0, -1.13, 1.7), 1.0, 1.0, .03, resta=True); return b

def quijada():
    b = Bulto(); h, o, p = b.hueso, b.bola, b.par
    p('hueso', (.275, -.215, .08), (.105, -.245, 1.10), .085, .062, k=.05); h((0, -.265, .10), (0, -.265, 1.10), .20, .10, .08, esc=(1.25, .50, 1)); o((0, -.262, 1.16), (.125, .085, .11), .06); p('bola', (.285, -.19, .06), (.075, .13, .13), k=.08)
    h((0, -.08, .20), (0, -.10, 1.10), .155, .075, .04, resta=True); return b

def cuerno(M, pts, r, n, hu, c0, c1, anillos=9, lados=8, aplana=1.0, punta=True, corte=None):
    n = n if n > 20 else max(4, round(n*fino.largo)); P0 = catmull(pts, n); u = np.linspace(0, 1, n); R = r*(1 - u)**.72*(1 + .085*np.abs(np.sin(u*anillos*math.pi))*(1 - u)); R[-1] = .004 if punta else R[-1]
    if corte: k = int(n*corte); P0, R, u = P0[:k], R[:k], u[:k]
    P, T, U, K = tubo(P0, R, lados, aplana=aplana); C = mz(c0, c1, ss(.02, .55, U*(corte or 1))[:, None])*np.where(K % 2 == 0, 1.0, .82)[:, None]*(.80 + .28*np.abs(np.sin(U*(corte or 1)*anillos*math.pi)))[:, None]; M.pon('cuerpo', P, T, np.clip(C, 0, 1), IX[hu], None); return P0, R

def ojo(M, s, g, rg):
    """Globo con iris de facetas. D: oro con pupila rasgada. I: esmeralda trapiche, seis rayos oscuros."""
    c = e.H['ojo' + s]['p']; n = uni(V(.80*g, .10, .60)); a = uni(np.cross(V(0, 1, 0), n))*g; u = uni(np.cross(n, a)*1.0); u = u if u[1] > 0 else -u; r = .108*EC; e.EJE[s] = (n, a, u)
    te = np.radians(np.concatenate([[0, 1.5, 3], np.linspace(4.5, 54, 30)[::fino.ojo], [62, 75, 95]])); nf = 96 if fino.ojo == 1 else 36; P = [c + n*r*1.0]; T, C, B = [], [], []
    for t in te[1:]:
        for k in range(nf): f = TAU*k/nf; P.append(c + r*(n*math.cos(t) + math.sin(t)*(a*math.cos(f) + u*math.sin(f))))
    def tinta(t, f):
        t = math.degrees(t); x, y = t*math.cos(f), t*math.sin(f); ri = abs(((math.degrees(f) + 30) % 60) - 30)
        if s == 'D':
            if abs(x) < 7.5*max(0, 1 - (abs(y)/37)**2): return NOCHE*.12, 0
            if t > 47: return mz(hx('2a1a06'), NOCHE*.4, lim((t - 47)/10)), 0
            f_ = .82 + .30*(math.sin(f*17) > 0) ; q = mz(hx('fff0a0'), hx('f0a41e'), lim(t/30)); q = mz(q, hx('8a4a08'), lim((t - 30)/17)); return q*f_, .55
        if t < 9: return hx('04251a'), 0
        if t > 49: return hx('04251a')*.6, 0
        if ri*math.radians(1)*t < 2.6 + t*.045: return hx('06382a'), .05
        return mz(hx('b8ffd8'), hx('12c878'), lim((t - 9)/36))*(.85 + .3*((int(math.degrees(f)//30)) % 2)), 1.6
    for i in range(len(te) - 1):
        for k in range(nf):
            k2 = (k + 1) % nf; col, br = tinta((te[i] + te[i + 1])/2, TAU*(k + .5)/nf)
            if i == 0: T.append((0, 1 + k, 1 + k2)); C.append(col); B.append(br)
            else: q = 1 + (i - 1)*nf; w = q + nf; T += [(q + k, w + k, w + k2), (q + k, w + k2, q + k2)]; C += [col, col]; B += [br, br]
    T = np.array(T); P = np.array(P); A, B_, C_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    if np.sum(np.cross(B_ - A, C_ - A)*(A - c)) < 0: T = T[:, ::-1]
    M.pon('ojos', P, T, np.array(C), IX['ojo' + s], None, np.array(B))
    # párpados: viseras que giran sobre el eje del costado; el de arriba cae hacia la nariz y le da el ceño
    for cual, e0, e1, inc in (('S', 17, 118, 21), ('I', -30, -112, 9)):
        rr = r*1.075; Rm = eje(n, math.radians(-inc*g)); a2, u2 = Rm @ a, Rm @ u; nx, ne = 13, 6; X = np.radians(np.linspace(-86, 86, nx)); E = np.radians(np.linspace(e0, e1, ne)); out, inn = [], []
        for q in E:
            for x in X: d = a2*math.sin(x) + math.cos(x)*(n*math.cos(q) + u2*math.sin(q)); w = 1 + .05*math.exp(-((math.degrees(q) - e0)/9)**2); out.append(c + d*rr*w); inn.append(c + d*r*1.01)
        P = np.array(out + inn); T, C = [], []; m = nx*ne
        for i in range(ne - 1):
            for k in range(nx - 1): A = i*nx + k; T += [(A, A + 1, A + nx + 1), (A, A + nx + 1, A + nx)]; cc = mz(ESM2 if s == 'D' else ESM2, LUT2, lim(i/2.2))*(1.05 if (i + k) % 2 else .9); C += [cc]*2
        T0 = np.array(T); A, B_, C_ = P[T0[:, 0]], P[T0[:, 1]], P[T0[:, 2]]
        if np.sum(np.cross(B_ - A, C_ - A)*(A - c)) < 0: T0 = T0[:, ::-1]
        T2, C2 = [], []
        for k in range(nx - 1): T2 += [(k, k + 1, m + k + 1), (k, m + k + 1, m + k), (k, m + k + 1, k + 1), (k, m + k, m + k + 1)]; C2 += [NOCHE*.7]*4
        M.pon('cuerpo', P, np.concatenate([T0, np.array(T2)]), np.array(C + C2), IX['parp' + cual + s], None)

e.EJE = {}
def cabeza(D, rg):
    M = D.malla; b = craneo(); P, T = b.malla(.0125); P, T = aligerar(P, T, 7600); c = P[T].mean(1); N = b.normal(c)
    ar = ss(-.2, .9, N[:, 1]); lz = c[:, 2]; col = mz(ESM2, ESM, ss(0, .45, ar)[:, None]); col = mz(col, LUT2, ss(.35, .75, ar)[:, None]); col = mz(col, LUT, ss(.75, 1.0, ar)[:, None]*.8)
    labio = (c[:, 1] < -.045) & (c[:, 2] > .2) & (N[:, 1] < .3); col[labio] = mz(ESM2, MENTA, .35); hoyo = np.linalg.norm((np.abs(c) - np.array([.108, .088, 1.285]))/np.array([.036, .026, .058]), axis=1) < 1; col[hoyo] = NOCHE*.2
    cu = np.linalg.norm((np.abs(c) - np.array([.325, .175, .535]))/np.array([.125, .105, .150]), axis=1) < 1.0; col[cu] = NOCHE*.55
    cejas = (np.linalg.norm(np.stack([np.abs(c[:, 0]) - np.interp(c[:, 2], [.36, .88], [.300, .100]), c[:, 1] - np.interp(c[:, 2], [.36, .88], [.345, .195])], 1), axis=1) < .10) & (c[:, 2] > .0) & (c[:, 2] < .84) & (N[:, 1] > .1); col[cejas] = mz(LUT, NOCHE, .35)
    pal = (N[:, 1] < -.55) & (c[:, 1] < -.11) & (c[:, 2] > .16) & (np.abs(c[:, 0]) < .23); col[pal] = BOCA*.8
    col = np.clip(col*rg.uniform(.86, 1.14, (len(col), 1)), 0, 1); M.pon('cuerpo', cb(0, 0, 0) + P*EC, T, col, IX['cabeza'], None)
    # escamas de la nuca, la frente y los cachetes; el hocico queda liso y tallado
    def rad(p): x = np.abs(p[:, 0]); r = mz(.066, .026, ss(.0, 1.05, p[:, 2])); r = np.where((p[:, 1] < -.085 + .03*(p[:, 2] < .3)) | (np.linalg.norm((np.stack([x, p[:, 1], p[:, 2]], 1) - np.array([.108, .088, 1.285]))/np.array([.05, .036, .07]), axis=1) < 1), 0, r); r = np.where(np.linalg.norm((np.stack([x, p[:, 1], p[:, 2]], 1) - np.array([.325, .175, .535]))/np.array([.120, .098, .145]), axis=1) < 1, 0, r); return r
    _, Q = repartir(P, T, rad, 5); nn = b.normal(Q); Q = b.posar(Q, 2); q = nn[:, 1] > -.45; Q, nn = Q[q], nn[q]; r = rad(Q); col2, oro = e.tono(Q*1.6, nn, rg); arr = ss(.1, .8, nn[:, 1]); raya = np.exp(-((Q[:, 1] - .19 + .10*Q[:, 2])/.05)**2)*(Q[:, 2] < .33)*(np.abs(Q[:, 0]) > .2); col2 = mz(col2, MENTA, (raya*.75)[:, None]); f = np.tile(V(0, .10, -1), (len(Q), 1)) + np.stack([np.sign(Q[:, 0])*.28, np.zeros(len(Q)), np.zeros(len(Q))], 1); n = len(Q)
    e.pon_escamas(M, cb(0, 0, 0) + Q*EC, nn, f, r*EC*rg.uniform(1.25, 1.5, n), col2, np.tile([IX['cabeza'], 0, 0, 0], (n, 1)), np.tile([1., 0, 0, 0], (n, 1)), alto=rg.uniform(.6, 1.0, n))
    # placas del caballete, de la nariz a la frente
    for z in np.linspace(1.16, .28, 9): y = b.posar(V(0, .6, z)[None], 14)[0]; L = mz(.075, .15, lim((1.16 - z)/.9)); nn = b.normal(y[None])[0]; e.pon_escamas(M, (cb(0, 0, 0) + y*EC)[None], nn[None], V(0, .1, -1)[None], np.array([L*EC*.9]), (mz(LUT, NOCHE, .2)*rg.uniform(.9, 1.2))[None], np.array([[IX['cabeza'], 0, 0, 0]]), np.array([[1., 0, 0, 0]]), alto=np.array([1.35]), ancho=np.array([.95]))
    # escamas de los labios: una fila pareja arriba y otra en la quijada
    for g in (1, -1):
        for i, z in enumerate(np.linspace(.26, 1.30, 13)):
            q = b.posar(V(np.interp(z, [.26, .62, 1.10, 1.30], [.36, .27, .17, .12])*g, -.085, z)[None], 10)[0]; nn = b.normal(q[None])[0]; e.pon_escamas(M, (cb(0, 0, 0) + q*EC)[None], uni(nn + V(0, .15, 0))[None], V(0, -.55, -.8)[None], np.array([.060*EC*mz(1.25, .72, i/12)]), (mz(ESM2, MENTA, .30)*rg.uniform(.85, 1.1))[None], np.array([[IX['cabeza'], 0, 0, 0]]), np.array([[1., 0, 0, 0]]), alto=np.array([.8]), ancho=np.array([.95]))
    # quijada
    bq = quijada(); P, T = bq.malla(.0125); P, T = aligerar(P, T, 3400); c = P[T].mean(1); N = bq.normal(c); col = mz(ESM2, ESM, ss(-.1, .5, N[:, 1])[:, None]); ab = N[:, 1] < -.35; col[ab] = mz(CAL, CAL2, .35); borde = (N[:, 1] > .1) & (np.abs(c[:, 0]) > np.interp(c[:, 2], [.1, 1.1], [.24, .075])); col[borde] = mz(ESM2, MENTA, .35); den = (N[:, 1] > .0) & ~borde & (c[:, 2] < 1.14); col[den] = BOCA
    col = np.clip(col*rg.uniform(.86, 1.12, (len(col), 1)), 0, 1); M.pon('cuerpo', cb(0, 0, 0) + P*EC, T, col, IX['mandibula'], None)
    def radq(p): r = mz(.050, .026, ss(.1, 1.1, p[:, 2])); return np.where((p[:, 1] > -.205) | (p[:, 1] < -.30) & (np.abs(p[:, 0]) < .16), 0, r)
    _, Q = repartir(P, T, radq, 8); nn = bq.normal(Q); Q = bq.posar(Q, 2); q = (np.abs(nn[:, 0]) > .25) & (nn[:, 1] < .35); Q, nn = Q[q], nn[q]; n = len(Q); e.pon_escamas(M, cb(0, 0, 0) + Q*EC, nn, np.tile(V(0, 0, -1), (n, 1)), radq(Q)*EC*1.35, mz(ESM, ESM2, rg.random((n, 1)))*rg.uniform(.8, 1.15, (n, 1)), np.tile([IX['mandibula'], 0, 0, 0], (n, 1)), np.tile([1., 0, 0, 0], (n, 1)), alto=rg.uniform(.6, 1.0, n))
    # garganta: tapa el hueco cuando abre la boca; brilla al cargar el aliento
    P, T, u, k = tubo([cb(0, -.13, -.10), cb(0, -.14, .10), cb(0, -.15, .30)], [.20*EC, .21*EC, .17*EC], 10, aplana=.75); M.pon('piel', P, T[:, ::-1], BOCA*.5, IX['cabeza'], None)
    # dientes
    def diente(p, L, r, hu, ab, ad=.0, la=0.0): d = V(la, -1 if ab else 1, ad); P, T, u, k = tubo([p - d*L*.35, p + d*L*.15, p + d*L*.62 + V(0, 0, -.05*L), p + d*L + V(0, 0, -.20*L)], [r*.9, r, r*.62, .002], 5); M.pon('cuerpo', P, T, mz(CAL2, CAL, ss(.0, .5, u)[:, None])*1.05, IX[hu], None)
    for g in (1, -1):
        for i, z in enumerate(np.linspace(.40, 1.30, 11)):
            x = np.interp(z, [.30, .62, 1.10, 1.27, 1.34], [.262, .205, .135, .105, .055]); L = (.075 + .045*(i % 2))*1.0; L = .235 if i == 8 else (.17 if i == 5 else L); diente(cb(x*g, -.125, z), L*EC, .021*EC*(1.7 if L > .15 else 1.1), 'cabeza', True, .10, .10*g)
        for i, z in enumerate(np.linspace(.42, 1.16, 9)):
            x = np.interp(z, [.1, 1.10, 1.22], [.262, .098, .05]); L = .070 + .035*(i % 2); L = .19 if i == 8 else L; diente(cb(x*g, -.20, z), L*EC, .019*EC*(1.7 if L > .15 else 1.1), 'mandibula', False, .06, .16*g)
    # lengua
    L = [cb(0, -.205, z) for z in np.linspace(.20, 1.02, 9)]; P, T, u, k = tubo(L, np.array([.075, .085, .088, .085, .078, .068, .055, .038, .006])*EC, 8, aplana=.32, fijo=True); J = np.array([IX[f'lengua{min(2, i)}'] for i in (0, 0, 0, 1, 1, 1, 2, 2, 2)]); M.pon('cuerpo', P, T, LENGUA, np.repeat(J, 8)[:, None], np.ones((len(P), 1)))
    # cuernos: el derecho entero; el izquierdo se partió y siguió en esmeralda
    for s, g in (('D', 1), ('I', -1)):
        cam = [cb(.20*g, .28, .00), cb(.30*g, .50, -.32), cb(.44*g, .66, -.80), cb(.56*g, .92, -1.24), cb(.58*g, 1.32, -1.52)]
        P0, R = cuerno(M, cam, .118*EC, 22, 'cabeza', ASTA*1.5, CAL, 11, corte=.50 if s == 'I' else None)
        if s == 'I': D.anclas['cuerno_roto'] = (P0, R, catmull(cam, 22)); 
        cuerno(M, [cb(.33*g, .20, -.02), cb(.47*g, .30, -.30), cb(.60*g, .42, -.62), cb(.66*g, .60, -.85)], .066*EC, 13, 'cabeza', ASTA*1.4, CAL, 7, 7)
        cuerno(M, [cb(.12*g, .33, .04), cb(.15*g, .46, -.16), cb(.19*g, .54, -.40), cb(.22*g, .66, -.58)], .046*EC, 11, 'cabeza', ASTA*1.4, CAL, 6, 6)
        for k, (y, z, L) in enumerate(((-.10, .02, .34), (-.19, .12, .27), (-.24, .26, .20))): cuerno(M, [cb(.34*g, y, z), cb((.34 + L*.45)*g, y - .04, z - L*.55), cb((.34 + L*.70)*g, y - .02, z - L*1.15)], .042*EC*(1 - .15*k), 9, 'cabeza' if k == 0 else 'mandibula', ASTA*1.3, CAL, 5, 6)
        # oreja: aleta con varillas; con ella se le nota el ánimo
        base = cb(.355*g, .05, -.06); hu = IX['oreja' + s]; var = [uni(V(.62*g, .55 - .36*i, -.62 - .10*i)) for i in range(5)]; lar = np.array([.62, .70, .66, .54, .38])*EC; pun = [base + V(0, -.045*i, .01*i)*EC + d*l + V(0, .05, 0) for i, (d, l) in enumerate(zip(var, lar))]; ini = [base + V(0, -.045*i, .01*i)*EC for i in range(5)]
        for a, q in zip(ini, pun): m = (a + q)/2 + V(.03*g, .02, 0); P, T, u, k = tubo([a, m, q], [.024*EC, .016*EC, .003], 5); M.pon('cuerpo', P, T, mz(LUT2, CAL2, u[:, None]*.8), hu, None)
        nu, nv = 7, 4
        for i in range(4):
            P, C, X = [], [], []
            for a in range(nu):
                for v in range(nv + 1): f = v/nv; u = a/(nu - 1); fin = 1 - .26*4*f*(1 - f); p = mz(mz(ini[i], pun[i], u*fin), mz(ini[i + 1], pun[i + 1], u*fin), f); P.append(p + V(.05*g, 0, .02)*4*f*(1 - f)*u); X.append((u, f, 1.0))
            T = []
            for a in range(nu - 1):
                for v in range(nv): q = a*(nv + 1) + v; T += [(q, q + 1, q + nv + 2), (q, q + nv + 2, q + nv + 1)]; C += [mz(ESM, GEMA, a/(nu - 1))]*2
            M.pon('vela', np.array(P), np.array(T), np.array(C), hu, None, 0, extra=np.array(X))
        ojo(M, s, g, rg)
        cuerno(M, [cb(.03*g, .15, 1.13), cb(.05*g, .20, 1.06), cb(.07*g, .265, .96)], .020*EC, 7, 'cabeza', ASTA*1.4, CAL, 3, 5)
        for k in range(5): u = k/4; p = V(mz(.125, .37, u)*g, mz(.240, .42, u**.8), mz(.84, .20, u)); e.pon_escamas(M, (cb(0, 0, 0) + p*EC)[None], uni(V(.45*g, 1, .25))[None], V(.25*g, .25, -1)[None], np.array([.125*EC*(.80 + .35*u)]), (mz(LUT, NOCHE, .25)*rg.uniform(.9, 1.3))[None], np.array([[IX['ceja' + s], 0, 0, 0]]), np.array([[1., 0, 0, 0]]), alto=np.array([1.5]), ancho=np.array([.80]))
    # barba de espinas: los años
    for i, (x, z, L) in enumerate(((0, 1.12, .34), (.06, 1.00, .27), (-.06, 1.02, .24), (.085, .84, .20), (-.085, .82, .23), (.10, .64, .16), (-.10, .62, .14))): cuerno(M, [cb(x, -.32, z), cb(x*1.3, -.32 - L*.55, z - L*.16), cb(x*1.4, -.32 - L, z - L*.55)], .034*EC*(.7 + L), 8, 'mandibula', ASTA*1.4, CAL, 4, 6)
    D.craneo = b
