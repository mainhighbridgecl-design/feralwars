"""El cuerpo de Nin: un peso pesado. Espalda de toro, pecho ancho, brazos gruesos, muslos de pateador, manos y patas grandes y una cola que es casi tan larga como él.

La piel se dobla de verdad en hombros, codos, caderas y rodillas (huesos ayudantes a mitad de giro: Hombro, Codo, Nalga y Rodilla), así una patada alta no se rompe.
Las rosetas de pantera van en la piel, apenas más claras que el pelo, y encima los tatuajes de oro. Los que se encienden son otras piezas, una por parte del cuerpo (LuzBrazoD,
LuzRodillaI...): prende la que va a pegar.
"""
import math
import numpy as np
from pantera_formas import *
from pantera_cara import HC, LADOS, MANCHAS_CARA
from blando import marco3

# ------------------------------------------------------------------------------ coyunturas en reposo (lado D; el otro es el espejo)
CA, PZ, PE, CU = V(0, .910, -.005), V(0, 1.040, .005), V(0, 1.225, -.005), V(0, 1.545, -.030)          # cadera, panza, pecho, cuello
HOM, COD, MUN = V(.395, 1.450, -.030), V(.580, 1.140, -.070), V(.700, .840, .040)                    # hombro, codo, muñeca
CAD, ROD, TOB, BOL = V(.152, .865, -.005), V(.205, .490, .035), V(.226, .140, -.045), V(.252, .052, .128)          # cadera, rodilla, tobillo, bola del pie
EM = 3.30; EP = 1.95                                                       # tamaño de las manos y de los pies
ZP = {}                                                         # ejes de las manos en reposo, para el actor
RT = .27                                                        # radio medio del tronco, para llevar metros a grados

def _junta(P, J, u1, u2, h):
    """Peso de antes y después de una coyuntura: 0 antes, 1 después, según de qué lado del plano medio está el punto."""
    n = uni(uni(u1) + uni(u2)); a = np.clip(((P - J) @ n)/h*.5 + .5, 0, 1); return a*a*(3 - 2*a)

# ------------------------------------------------------------------------------ tronco
TOR = Masa(elip(V(0, 1.300, -.020), (.312, .235, .205)), (cono(V(-.330, 1.450, -.035), V(.330, 1.450, -.035), .118, .118), .09),
           *[(cono(V(s*.075, 1.610, -.050), V(s*.345, 1.500, -.040), .115, .095), .06) for _, s in LADOS],          # trapecio de toro
           *[(elip(V(s*.255, 1.255, -.060), (.112, .190, .125), rz(-s*.18)), .080) for _, s in LADOS],          # dorsales
           (cono(V(0, 1.180, .000), V(0, .960, .002), .198, .206), .09), (elip(V(0, .900, -.010), (.252, .135, .180)), .08), *[(elip(V(s*.115, .850, -.095), (.135, .130, .120)), .05) for _, s in LADOS],
           *[(elip(V(s*.150, 1.350, .118), (.164, .114, .084), rz(-s*.24)), .014) for _, s in LADOS],          # pectorales
           (cono(V(0, 1.190, .148), V(0, .960, .152), .058, .060), .060), *[(elip(V(s*.165, 1.075, .036), (.064, .165, .104), rz(s*.12)), .045) for _, s in LADOS],          # abdominales y oblicuos
           *[(elip(V(s*.085, 1.265, -.166), (.080, .205, .056), rz(s*.08)), .030) for _, s in LADOS], *[(elip(V(s*.190, 1.385, -.150), (.118, .100, .064), rz(-s*.30)), .026) for _, s in LADOS],          # la espalda
           (cono(V(0, 1.500, -.040), V(0, 1.690, -.020), .156, .140), .08))
def en_tronco(a, y, h=0.0):
    """Punto del tronco: a = grados alrededor (0 al frente, 90 hacia su izquierda del que mira, D = +x), y = altura."""
    t = math.radians(a); return TOR.rayo(V(0, y, -.010), V(math.sin(t), 0, math.cos(t)), .62, h)
def _frente(c):
    """El pelo del pecho y la panza, apenas más claro, con el borde quebrado."""
    x, y, z = abs(float(c[0])), float(c[1]), float(c[2]); w = float(np.interp(y, (.86, 1.00, 1.18, 1.32, 1.46), (.085, .125, .150, .225, .100))) + .030*(ruido(np.asarray(c, float), 14.0, 2) - .5); return lim_((w - x)/.022)*lim_((z - .06)/.03)
def _surco(c):
    """Cuánto es pliegue entre músculos (0 a 1): esternón, bajo los pectorales, los cuadros del abdomen y la columna."""
    x, y, z = abs(float(c[0])), float(c[1]), float(c[2])
    if z < .02: return .8*lim_(1.4 - x/.018)*lim_((y - .98)/.05) if z < -.06 else 0.0
    s = lim_(1.35 - x/.0125)*lim_((y - .92)/.03)*lim_((1.44 - y)/.03); s = max(s, .9*lim_((.128 - x)/.014)*lim_((1.243 - y)/.02)*lim_((y - .93)/.03)); return max(s, .9*lim_(1.35 - abs(y - (1.256 - 1.1*max(0, .13 - x)**1.7))/.014)*lim_((.29 - x)/.03))
def color_tronco(c, n, u=0, v=0): b = pelo(c, n); b = mz(b, mz(CN3, CN2, lim_(.10 + .5*float(n[1]))), .34*_frente(c)); return mz(b, NE4, .70*lim_(_surco(c)))
def peso_tronco(P):
    P = np.asarray(P, float); y = P[:, 1]; s = lambda a, b: (lambda q: q*q*(3 - 2*q))(np.clip((y - a)/(b - a), 0, 1)); a, b, c = s(.930, 1.040), s(1.110, 1.235), s(1.520, 1.640)
    return ['Cadera', 'Panza', 'Pecho', 'Cuello'], np.stack([1 - a, a*(1 - b), b*(1 - c), c], 1)
ABD = ((1.205, .0415, .128, 1.0, .20), (1.116, .0435, .122, 1.05, .13), (1.026, .0435, .114, 1.0, .06), (.940, .038, .100, .9, .0))          # cada fila: altura, medio alto, hasta dónde llega, cuánto sale y cuánto cae hacia el medio
def abdominales(m):
    """Los cuadros del abdomen: bloques de canto partido casi pegados, más anchos arriba, encima de la piel. Una malla fina aquí se veía como píxeles."""
    O = ((-.86, -1), (.20, -1.04), (.78, -.92), (1, -.42), (1.02, .30), (.80, .84), (.10, 1.02), (-.86, .98), (-1, .60), (-1, -.62)); az = m.az
    for s in (1, -1):
        for i, (y0, hy, xf, al, ca) in enumerate(ABD):
            x0 = .0045; ce, w = (x0 + xf)/2, (xf - x0)/2; g = az.uniform(-.03, .03); f = lambda u, v, k, h: (lambda x, y: en_tronco(math.degrees(math.atan2(s*x, .206)), y, h))(ce + w*u*k*(1 + .07*v*(i < 2)), y0 + hy*v*k + ca*(ce + w*u*k - ce) + g*w*u)
            niv = [[f(u, v, k, h*al) for u, v in O] for k, h in ((1.04, -.008), (1.0, .0020), (.93, .0120), (.70, .0205))]; niv = [q if s > 0 else q[::-1] for q in niv]; t = az.uniform(.93, 1.07)
            m.loft(niv, lambda u, k, c, n, t=t: mz(NE4, mz(mz(NE1, CN3, .35), mz(CN3, CN2, .10), lim_(.10 + 1.0*float(n[1]) + .20*float(n[2])))*.80, (.10, .62, 1.0, 1.0)[min(3, int(u*3.99))])*t, 'Pelo', (False, True), jit=.05, jit_p=0)
def torso(m):
    m.pieza('Cadera', CA, m.nombre); m.pieza('Panza', PZ, 'Cadera'); m.pieza('Pecho', PE, 'Panza'); m.pieza('Cuello', CU, 'Pecho'); m.pieza('Tronco', PE, 'Pecho'); m.blandas['Tronco'] = peso_tronco
    A_ = [-3, 3, 10, 17, 25, 33, 41, 50, 60, 71, 82, 93, 104, 115, 126, 137, 148, 158, 168, 177]; A_ = A_ + [360 - a for a in A_[1:][::-1][:-1]] ; A_ = sorted(set(q % 360 for q in A_)); Y_ = list(np.linspace(.800, .930, 5)) + [.960, .990, 1.020, 1.050, 1.080, 1.110, 1.140, 1.170, 1.198, 1.222, 1.243, 1.259, 1.276, 1.302, 1.332, 1.364, 1.396, 1.428, 1.460, 1.492, 1.524, 1.556, 1.588, 1.620, 1.654, 1.690, 1.728]; rn = np.random.default_rng(5)
    P = np.zeros((len(Y_), len(A_), 3))
    for i, y in enumerate(Y_):
        for j, a in enumerate(A_): k = 0.0 if (a < 40 or a > 320) and 1.225 < y < 1.27 else 1.0; P[i, j] = en_tronco(a + k*rn.uniform(-3.0, 3.0), y + k*rn.uniform(-.0085, .0085)*(0 < i < len(Y_) - 1))
    malla(m, P, color_tronco, 'Pelo', cv=True, ref=lambda c: c - V(0, c[1], -.010), jit=.035)
    abdominales(m)
    for fila in range(3):          # el pecho de lobo viejo: tres vueltas de mechones que bajan de la melena
        for i in range(7 - fila):
            x = (i - (6 - fila)/2)*(.066 - .004*fila); y = 1.560 - .050*fila - 1.1*x*x; p = en_tronco(math.degrees(math.atan2(x, .20)), y, -.010); n = TOR.normal(p); c = (i*2 + fila) % 3; penacho(m, p, uni(V(x*1.5, -1, .10) + n*.34), (.120, .112, .104)[fila]*(1 - 1.2*abs(x)), .0330, .0150, (CN3, NE3, NE2)[c], (CN1, CN2, NE0)[c], n, dobla=-n*.26)

    az = m.az          # la melena le cae por la nuca y los hombros, y termina en punta sobre la espalda
    for fila, (y, am, L, w) in enumerate(((1.715, 96, .175, .047), (1.660, 92, .190, .047), (1.600, 74, .185, .046), (1.545, 40, .165, .042), (1.495, 13, .140, .038))):
        n_ = max(2, int(round(2*am/14.5)) + 1)
        for i in range(n_): a = 180 + (i/(n_ - 1)*2 - 1)*am + az.uniform(-2, 2); p = en_tronco(a, y + az.uniform(-.008, .008), -.014); n = TOR.normal(p); t = uni(np.cross(np.cross(n, V(0, -1, 0)), n)); penacho(m, p, uni(t + n*(.40 - .05*fila)), L*az.uniform(.86, 1.14), w*az.uniform(.90, 1.08), .0190, NE5 if i % 2 else NE4, (NE2, NE1, NE3, NE1, CN3)[(i*2 + fila) % 5], n, dobla=-n*.22)

# ------------------------------------------------------------------------------ brazos
def _masa_brazo(s):
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); d, f = uni(C - H), uni(W - C); ad = uni(Z - d*d[2]); af = uni(Z - f*f[2]); la, lf = np.linalg.norm(C - H), np.linalg.norm(W - C); R = np.column_stack([np.cross(d, ad), d, ad]); Rf = np.column_stack([np.cross(f, af), f, af]); o = X*s
    return Masa(cono(H, C, .108, .084), (elip(H + d*.045 + o*.030, (.152, .174, .154), R), .030), (elip(H + d*la*.62 + ad*.060 + o*.004, (.086, .120, .082), R), .014), (elip(H + d*la*.56 - ad*.058 + o*.010, (.095, .146, .082), R), .018),
                (cono(C, W, .094, .076), .030), (elip(C + f*lf*.28 + o*.034 + af*.014, (.100, .140, .098), Rf), .022), (elip(C + f*lf*.32 - o*.026 - af*.016, (.080, .138, .080), Rf), .026), (elip(C - af*.012, (.078, .078, .078)), .020))
MBR = {l: _masa_brazo(s) for l, s in LADOS}
def eje_brazo(s, n=22): return camino([espejo(HOM, s) - uni(espejo(COD, s) - espejo(HOM, s))*.040, espejo(HOM, s), mz(espejo(HOM, s), espejo(COD, s), .5), espejo(COD, s), mz(espejo(COD, s), espejo(MUN, s), .5), espejo(MUN, s)], n)
def peso_brazo(l, s):
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); d, f = uni(C - H), uni(W - C)
    def q(P):
        P = np.asarray(P, float); b = _junta(P, C, d, f, .080); a = np.clip(((P - H) @ d - .005)/.140, 0, 1); a = a*a*(3 - 2*a); h = 4*b*(1 - b)*.62; return ['Hombro' + l, 'Brazo' + l, 'Codo' + l, 'Antebrazo' + l], np.stack([(1 - a), a*(1 - b)*(1 - h), a*h, a*b*(1 - h)], 1)
    return q
def en_brazo(l, s, t, g, h=0.0):
    """Punto del brazo: t = 0 a 1 en el brazo y 1 a 2 en el antebrazo; g = grados alrededor (0 = afuera, 90 = adelante, 180 = adentro, 270 = atrás)."""
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); a, b, q = (H, C, t) if t <= 1 else (C, W, t - 1); d = uni(b - a); L = uni(X*s - d*np.dot(X*s, d)); N = np.cross(L, d)*s; N = N if N[2] > 0 else -N; w = math.radians(g); return MBR[l].rayo(a + (b - a)*q, L*math.cos(w) + N*math.sin(w), .40, h)
def _parche(F, l, s, t0, g0, largo, r0):
    """f(x, y, alto) alrededor de un punto de un brazo o una pierna: x = alrededor, y = hacia arriba, en metros."""
    return lambda x, y, h=0.0: F(l, s, t0 - y/largo, g0 + math.degrees(x/r0), h)
def _revuelve(P, k, sem, filas=(1, -1)):
    """Corre los puntos de una malla pareja sobre la misma piel: las caras dejan de verse como cuadrícula."""
    rn = np.random.default_rng(sem); Q = P.copy(); A, B_ = P.shape[:2]
    for i in range(filas[0], A + filas[1]):
        for j in range(B_): a, b = rn.uniform(-k, k, 2); Q[i, j] = P[i, j] + (P[i, (j + 1) % B_] - P[i, (j - 1) % B_])*.5*a + (P[min(A - 1, i + 1), j] - P[max(0, i - 1), j])*.5*b
    return Q
def brazo(m, l, s):
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); d, f = uni(C - H), uni(W - C)
    m.pieza('Hombro' + l, H, 'Pecho'); m.pieza('Brazo' + l, H, 'Hombro' + l); m.ejes['Brazo' + l] = marco3(d, Z); m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.ejes['Antebrazo' + l] = marco3(f, Z); m.pieza('Codo' + l, C, 'Brazo' + l)
    m.pieza('PielBrazo' + l, H, 'Hombro' + l); m.blandas['PielBrazo' + l] = peso_brazo(l, s); P = _revuelve(np.concatenate([domo(MBR[l], H + d*.012, d, X, 22, (170, 154, 138, 122, 106), .40), manga(MBR[l], eje_brazo(s, 32)[4:], X, 22, .40)]), .22, 11 + (s > 0)); malla(m, P, lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=lambda c: c - (H + d*lim_((c - H) @ d, 0, np.linalg.norm(C - H)) if (c - C) @ uni(d + f) < 0 else C + f*lim_((c - C) @ f, 0, 1)), jit=.035)
    o = uni(-af_(f)); m.act = 'Codo' + l; bola(m, C + o*.034, (.060, .064, .052), PELO, 'Pelo', n=11, eje=uni(d + f), jit=.04)
    for i in range(5): t = (i - 2)*1.0; q = uni(o*1.0 + np.cross(o, d)*t*.20 + d*.42); penacho(m, C + o*.052 + np.cross(o, d)*t*.017 - d*.006*abs(t), q, .086 - .010*abs(t), .0240, .0130, NE4, NE1 if i % 2 else NE2, np.cross(q, np.cross(o, d)))
    m.act = 'PielBrazo' + l
    for t, g, r, k in ROS_BRAZO: roseta(m, _parche(en_brazo, l, s, t, g, .36, .100), r, k + (s > 0)*50)
    mano(m, l, s, W, f)
def af_(f): return uni(Z - f*f[2])
ROS_BRAZO = [(.10, -52, .044, 1), (.44, 34, .034, 2), (.40, -40, .040, 3), (.70, -8, .036, 4), (.84, -70, .030, 5), (1.13, 14, .030, 6), (1.20, -52, .028, 7)]

def mano(m, l, s, W, f):
    """Cuatro dedos cuadrados y pulgar, con la garra apenas asomada. Cerrada es un puño; abierta sirve para saludar o agarrar."""
    fd = f; n0 = uni(V(-s, 0, 0) - fd*np.dot(V(-s, 0, 0), fd)); wd = np.cross(fd, n0); sg = 1 if np.dot(wd, Z) > 0 else -1; ZP['mano' + l] = dict(d=fd, n=n0, w=wd, sg=sg); e = EM; P = lambda a, b, c: W + (fd*a + n0*b + wd*c)*e
    m.pieza('Mano' + l, W, 'Antebrazo' + l); m.loft([ovalo(P(a, b, 0), wd, n0, r*e, h*e, n=18, p=3.0) for a, b, r, h in ((-.012, 0, .0225, .0205), (.003, 0, .0280, .0230), (.018, .001, .0335, .0245), (.034, .001, .0350, .0245), (.047, 0, .0342, .0225), (.055, 0, .0320, .0190), (.059, 0, .027, .015))], PELO, 'Pelo', jit=.03)
    m.gema(P(.030, .0225, 0), n0, .0200*e, .0075*e, piel_rosa(None, V(0, .6, 0)), 'Nariz', n=10, h2=.004, arriba=fd, aplana=.80); [m.gema(P(.050, .0205, j*.0170), n0, .0085*e, .0050*e, piel_rosa(None, V(0, .7, 0)), 'Nariz', n=8, h2=.003) for j in (-1.5, -.5, .5, 1.5)]          # almohadillas
    fl = math.radians(14); m.pieza('Dedos' + l, P(.051, 0, 0), 'Mano' + l); q0 = uni(fd*math.cos(fl) + n0*math.sin(fl)); yb = P(.049, 0, 0) + q0*.0315*e; J = (-1.5, -.5, .5, 1.5); LA = {j: (.92, 1.0, .98, .86)[i] for i, j in enumerate(J if sg < 0 else J[::-1])}; SEP = .0174
    for j in J: a = P(.047, -.001, j*SEP); b = a + uni(q0 + wd*j*.030)*.035*e*LA[j]; dedo(m, [a - q0*.008*e, a - q0*.002*e, a + q0*.006*e, mz(a, b, .6), b - q0*.003*e, b], [.0070*e, .0084*e, .0086*e, .0084*e, .0082*e, .0070*e], ancho=wd, alto=1.30)
    m.pieza('Yemas' + l, yb, 'Dedos' + l); g2 = math.radians(26); q1 = uni(fd*math.cos(g2) + n0*math.sin(g2))
    for j in J:
        a = P(.047, -.001, j*SEP) + uni(q0 + wd*j*.030)*.0345*e*LA[j]; t = uni(q1 + wd*j*.03); dedo(m, [a - t*.007*e, a - t*.002*e, a + t*.010*e, a + t*.020*e, a + t*.026*e, a + t*.030*e], [.0070*e, .0083*e, .0085*e, .0080*e, .0066*e, .0038*e], ancho=wd, alto=1.26)
        m.gema(a + t*.014*e + n0*.0098*e, n0, .0070*e, .0032*e, piel_rosa(None, V(0, .7, 0)), 'Nariz', n=7, h2=.002, arriba=t); m.mechon(a + t*.022*e - n0*.0030*e, uni(t + n0*.10), .0190*e, .0050*e, .0046*e, MF1, MF0, arriba=-n0, dobla=n0*.50, mat='Marfil', perfil=((0, .9), (.4, .85), (1, 0)), jit=.02)
    pb = P(.012, .004, .0265*sg); m.pieza('Pulgar' + l, pb, 'Mano' + l); pd = uni(fd*.62 + wd*sg*.72 + n0*.28); p2 = pb + pd*.023*e; pe = uni(pd + fd*.45); p3 = p2 + pe*.024*e; an = uni(np.cross(pd, n0)); dedo(m, [pb - pd*.012*e, pb + pd*.002*e, pb + pd*.012*e, p2, p3 - pe*.010*e, p3 - pe*.003*e, p3], [.0110*e, .0128*e, .0122*e, .0112*e, .0102*e, .0080*e, .0042*e], ancho=an, alto=1.05, n=10); m.mechon(p3 - pe*.007*e, uni(pe + n0*.05), .0180*e, .0050*e, .0046*e, MF1, MF0, arriba=-n0, dobla=fd*.35, mat='Marfil', perfil=((0, .9), (.4, .85), (1, 0)), jit=.02)

# ------------------------------------------------------------------------------ piernas
def _masa_pierna(s):
    """Muslo de pateador, rodilla marcada y una canilla con mucha pantorrilla: de ahí salen los golpes."""
    H, K, A = (espejo(p, s) for p in (CAD, ROD, TOB)); d, f = uni(K - H), uni(A - K); ad, af = uni(Z - d*d[2]), uni(Z - f*f[2]); lm, lc = np.linalg.norm(K - H), np.linalg.norm(A - K); R = np.column_stack([np.cross(d, ad), d, ad]); Rf = np.column_stack([np.cross(f, af), f, af]); o = X*s
    return Masa(cono(H - d*.02, K, .172, .112), (elip(H + d*lm*.44 + ad*.070, (.112, .200, .092), R), .030), (elip(H + d*lm*.48 + o*.074, (.086, .190, .106), R), .030), (elip(H + d*lm*.50 - ad*.070, (.106, .185, .092), R), .035), (elip(H + V(0, .01, -.075), (.128, .128, .110)), .05),
                (elip(H + d*lm*.84 - o*.054 + ad*.054, (.054, .066, .054), R), .014), (elip(H + d*lm*.80 + o*.054 + ad*.054, (.050, .074, .050), R), .014), (elip(K + ad*.026, (.096, .096, .088)), .020), (cono(K, A, .100, .076), .030), (elip(K + f*lc*.30 - af*.074 + o*.036, (.106, .150, .100), Rf), .020), (elip(K + f*lc*.28 - af*.066 - o*.054, (.090, .142, .096), Rf), .018), (cono(K + af*.050 + f*.05, A + af*.024, .064, .054), .014))
MPI = {l: _masa_pierna(s) for l, s in LADOS}
def eje_pierna(s, n=30): H, K, A = (espejo(p, s) for p in (CAD, ROD, TOB)); return camino([H + V(0, .050, 0), H, mz(H, K, .5), K, mz(K, A, .5), A + V(0, -.024, 0)], n)
def peso_pierna(l, s):
    H, K, A = (espejo(p, s) for p in (CAD, ROD, TOB)); d, f = uni(K - H), uni(A - K)
    def q(P):
        P = np.asarray(P, float); b = _junta(P, K, d, f, .105); a = np.clip(((P - H) @ d + .040)/.190, 0, 1); a = a*a*(3 - 2*a); h = 4*b*(1 - b)*.60; return ['Nalga' + l, 'Muslo' + l, 'Rodilla' + l, 'Canilla' + l], np.stack([(1 - a), a*(1 - b)*(1 - h), a*h, a*b*(1 - h)], 1)
    return q
def en_pierna(l, s, t, g, h=0.0):
    """t = 0 a 1 en el muslo y 1 a 2 en la canilla; g = grados (0 = afuera, 90 = adelante, 180 = adentro, 270 = atrás)."""
    H, K, A = (espejo(p, s) for p in (CAD, ROD, TOB)); a, b, q = (H, K, t) if t <= 1 else (K, A, t - 1); d = uni(b - a); L = uni(X*s - d*np.dot(X*s, d)); N = uni(Z - d*d[2]); w = math.radians(g); return MPI[l].rayo(a + (b - a)*q, L*math.cos(w) + N*math.sin(w), .46, h)
def _hunde(l, s, P):
    """Bajo el short la piel va apenas más adentro: así no asoma cuando abre las piernas."""
    H, K = (espejo(p, s) for p in (CAD, ROD)); d = uni(K - H); lm = np.linalg.norm(K - H); Q = P.copy()
    for i in np.ndindex(P.shape[:2]):
        u = float((P[i] - H) @ d)/lm; k = .030*(1 - suave((u - .20)/.30))
        if k > 1e-4: Q[i] = P[i] - MPI[l].normal(P[i])*k
    return Q
ROS_PIERNA = [(.60, 6, .048, 11), (.66, 62, .044, 12), (.70, -46, .046, 13), (.86, 24, .038, 14), (.88, -64, .038, 15), (1.22, 4, .040, 19), (1.30, -64, .040, 20), (1.46, 26, .032, 21), (1.52, -40, .032, 22), (1.24, -128, .036, 23)]
def pierna(m, l, s):
    H, K, A, B = (espejo(p, s) for p in (CAD, ROD, TOB, BOL)); d, f = uni(K - H), uni(A - K); af = uni(Z - f*f[2])
    m.pieza('Nalga' + l, H, 'Cadera'); m.pieza('Muslo' + l, H, 'Cadera'); m.ejes['Muslo' + l] = marco3(d, X); m.pieza('Canilla' + l, K, 'Muslo' + l); m.ejes['Canilla' + l] = marco3(f, X); m.pieza('Rodilla' + l, K, 'Muslo' + l)
    m.pieza('PielPierna' + l, H, 'Cadera'); m.blandas['PielPierna' + l] = peso_pierna(l, s); P = _hunde(l, s, _revuelve(np.concatenate([domo(MPI[l], H, d, X, 24, (168, 146, 124, 104), .46), manga(MPI[l], eje_pierna(s, 38)[5:], X, 24, .46)]), .22, 21 + (s > 0)))
    malla(m, P, lambda c, n, u, v: pelo(c, n), 'Pelo', cv=True, ref=lambda c: c - (H + d*max(-.06, min(np.linalg.norm(K - H), (c - H) @ d)) if (c - K) @ uni(d + f) < 0 else K + f*max(0, (c - K) @ f)), jit=.035)
    for t, g, r, k in ROS_PIERNA: roseta(m, _parche(en_pierna, l, s, t, g, .37, .125 if t < 1 else .095), r, k + (s > 0)*50)
    for i in range(6): t = 1.14 + .095*i; [penacho(m, en_pierna(l, s, t, 270 + g, -.008), uni(-af*.46 + f*1.0 + X*g*.004), .092 - .004*i, .0270, .0130, NE4, NE1 if (i + (g > 0)) % 3 == 0 else NE2, -af) for g in ((-15, 15) if i % 2 else (0,))]          # el fleco de atrás de la canilla
    # rodilla: el hueso que pega
    kp = uni(Z*.96 + V(s*.06, .04, 0)); m.act = 'Rodilla' + l; c = K + kp*.066; ey = uni(Y - kp*np.dot(Y, kp)); ex = np.cross(ey, kp); m.loft([ovalo(c + kp*z, ex, ey, .078*r, .084*r, .092*r, n=12, p=2.3) for z, r in ((-.030, 1.0), (.004, .95), (.022, .72), (.032, .34))], lambda u, k, q, n: mz(pelo(q, n), NE1, .30*lim_(u*1.5 - .3)), 'Pelo', (False, True), jit=.04)
    pie_(m, l, s, A, B)
def pie_(m, l, s, A, B):
    """Pata ancha de pantera: cuatro dedos redondos, garras y almohadillas en la planta (se ven cuando te patea)."""
    fz = uni(V(s*.12, 0, 1)); ld = uni(np.cross(Y, fz)); zb = float(np.dot(B - A, fz))/EP; m.pieza('Pie' + l, A, 'Canilla' + l); q = lambda z, a, b, y, b2=None, n=20: ovalo(V(A[0], y, A[2]) + fz*z, ld, Y, a, b, b if b2 is None else b2, n=n, p=2.4); yt = float(A[1])/EP
    m.loft([q(z, a, b, y) for z, a, b, y in ((-.050, .018, .016, .034), (-.044, .030, .028, .036), (-.028, .038, .040, .046), (-.004, .041, .050, .056), (.022, .043, .046, .053), (.052, .051, .037, .044), (zb - .006, .061, .032, .037), (zb + .006, .064, .030, .034))], lambda u, k, c, n: mz(pelo(c, n), NE5, .5*lim_(-float(n[1])*2)), 'Pelo', jit=.035)
    m.loft([ovalo(V(A[0], yt + y, A[2]) + fz*z, ld, fz, a, b, n=18, p=2.2) for y, z, a, b in ((-.042, .004, .040, .046), (-.018, .002, .0385, .042), (.004, .000, .0385, .040), (.020, .000, .0385, .040))], PELO, 'Pelo', (False, False), jit=.035)
    for i, (j, z, L_) in enumerate(((0, -.050, .062), (-1.0, -.050, .056), (1.0, -.050, .056), (-.55, -.034, .050), (.55, -.036, .050))): z = zb + z; yy = float(np.interp(z, (.022, .052, zb), (.097, .080, .067))) - .004*abs(j)**2; penacho(m, V(A[0], yy, A[2]) + fz*z + ld*j*.027, uni(fz - Y*(.44 if i > 2 else .36) + ld*j*.12), L_, .0150, .0050, NE4, (NE2, NE3, NE2)[i % 3], uni(Y + fz*.35), dobla=V(0, -.20, 0))          # el empeine, con pelo
    m.gema(V(A[0], .006, A[2]) + fz*(zb - .018), -Y, .043, .011, piel_rosa(None, V(0, .5, 0)), 'Nariz', n=12, h2=.010, arriba=fz, aplana=.72); m.gema(V(A[0], .010, A[2]) - fz*.026, -Y, .024, .010, piel_rosa(None, V(0, .5, 0)), 'Nariz', n=10, h2=.010)
    m.pieza('Punta' + l, B, 'Pie' + l); AB_ = (-1.5, -.5, .5, 1.5); bp = V(A[0], 0, A[2]) + fz*zb
    for j in AB_:
        r = (.0245, .0275, .0275, .0245)[AB_.index(j)]; b = bp + V(0, r + .001, 0) + ld*j*.0330 + fz*(.004 - .008*abs(j)); dd = uni(fz + ld*j*.085); dedo(m, [b - dd*.034 + Y*.008, b - dd*.010 + Y*.007, b + dd*.012 + Y*.005, b + dd*.030 + Y*.002, b + dd*.044 - Y*.002, b + dd*.052 - Y*.005], [r*.78, r*.95, r*.98, r*.92, r*.70, r*.36], n=12, p=2.5, ancho=ld, alto=1.05)
        m.mechon(b + dd*.040 + Y*.002, uni(dd + Y*.10), .040, .0102, .0092, MF1, MF0, arriba=Y, dobla=V(0, -.55, 0), mat='Marfil', perfil=((0, .9), (.4, .85), (1, 0)), jit=.02); m.gema(b + dd*.018 - Y*(r - .003), -Y, .0150, .0062, piel_rosa(None, V(0, .6, 0)), 'Nariz', n=9, h2=.008)
    pv = {n: m.piezas[n + l]['pivote'].copy() for n in ('Pie', 'Punta')}; agranda(m, ['Pie' + l, 'Punta' + l], V(A[0], 0, A[2]), EP)
    for n in pv: m.piezas[n + l]['pivote'] = pv[n]

# ------------------------------------------------------------------------------ cola
NK, LK = 13, .116; CR_ = V(0, .930, -.165); DK = uni(V(0, -.06, -1)); PK = [CR_ + DK*LK*i for i in range(NK + 1)]
RK = lambda t: float(np.interp(t, (0, .06, .20, .45, .70, .84, .93, 1.0), (.086, .080, .070, .063, .062, .070, .062, .020)))
def peso_cola(P):
    P = np.asarray(P, float); s = np.clip((P - CR_) @ DK/LK, -.4, NK - 1e-6); i = np.clip(np.floor(s + .5).astype(int), 0, NK - 1); f = s + .5 - i; f = np.clip((f - .5)/.70 + .5, 0, 1); f = f*f*(3 - 2*f)          # i = coyuntura más cercana: se funde de un tramo al siguiente alrededor de ella
    W = np.zeros((len(P), NK)); a = np.clip(i - 1, 0, NK - 1); W[np.arange(len(P)), a] += 1 - f; W[np.arange(len(P)), i] += f; return [f'Cola{k}' for k in range(NK)], W
def en_cola(t, g, h=0.0): w = math.radians(g); u = np.cross(DK, X); return CR_ + DK*LK*NK*t + (X*math.cos(w) - u*math.sin(w))*(RK(t) + h)
def cola(m):
    for i in range(NK): m.pieza(f'Cola{i}', PK[i], 'Cadera' if i == 0 else f'Cola{i - 1}'); m.ejes[f'Cola{i}'] = marco3(DK, X)
    m.pieza('PielCola', CR_, 'Cadera'); m.blandas['PielCola'] = peso_cola; T = [-.03] + list(np.linspace(.0, .985, 46)) + [1.0]
    malla(m, _revuelve(np.array([[en_cola(t, 360*(k + .5*(i % 2))/14) for k in range(14)] for i, t in enumerate(T)]), .12, 31), lambda c, n, q, v: pelo(c, n), 'Pelo', cv=True, ref=lambda c: c - (CR_ + DK*((c - CR_) @ DK)), jit=.045)
    for i in range(22):          # la punta, peluda
        t = .74 + .0115*i; g = 137.5*i; p = en_cola(t, g, -.010); o = uni(p - (CR_ + DK*LK*NK*t)); penacho(m, p, uni(DK + o*.46), .150 - .0020*i, .0360, .0170, NE4, CN2 if i % 5 == 0 else NE1 if i % 2 else NE2, o, dobla=-o*.20)
    for i in range(12):          # rosetas aplastadas, de a dos por vuelta
        t = .06 + .056*i; g = 90*(i % 2) + 24
        for k in (0, 180): f = lambda x, y, h=0.0, t=t, g=g + k: en_cola(t - y/(LK*NK), g + math.degrees(x/RK(t)), h); roseta(m, f, .0310, 60 + i + k//9, n=4, aplana=.85, punto=False)

# ------------------------------------------------------------------------------ rosetas del tronco y las que se encienden
ROS_TRONCO = [(s*a, y, r, k) for k, (a, y, r) in enumerate(((158, 1.480, .046), (128, 1.470, .044), (100, 1.330, .042), (124, 1.345, .044), (146, 1.300, .040), (86, 1.250, .036), (108, 1.225, .040), (132, 1.205, .038), (156, 1.160, .034), (96, 1.130, .034), (120, 1.110, .034), (74, 1.150, .028), (142, 1.070, .032), (84, 1.050, .028), (108, 1.020, .028))) for s in (1, -1)]
def _parche_tronco(a, y0): return lambda x, y, h=0.0: en_tronco(a + math.degrees(x/RT), y0 + y, h)
def manchas_tronco(m):
    m.act = 'Tronco'
    for i, (a, y, r, k) in enumerate(ROS_TRONCO): roseta(m, _parche_tronco(a, y), r, 100 + i, n=6 if r > .036 else 5)

# ------------------------------------------------------------------------------ tatuajes: oro sobre el pelo negro. Dibujos propios, de geometría (nada de signos sagrados)
_rombo = lambda x, y, a, b: [(x - a, y), (x, y - b), (x + a, y), (x, y + b)]
_lanza = lambda x, y, w, h: [(x - w*.62, y), (x + w*.62, y), (x + w, y + h*.36), (x, y + h), (x - w, y + h*.36)]
def _gira(P, g, x=0.0, y=0.0): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return [(x + a*c - b*s, y + a*s + b*c) for a, b in P]
def _arco2(r0, r1, a0, a1, n=5): A = np.radians(np.linspace(a0, a1, n)); return [(r1*math.cos(a), r1*math.sin(a)) for a in A] + [(r0*math.cos(a), r0*math.sin(a)) for a in A[::-1]]
def _trazo(P, W):
    """Una pincelada: recorrido y medio ancho en cada punto, partida en tramos para que siga la piel. Devuelve varios contornos."""
    P = [np.array(p, float) for p in P]; n = len(P); L = []
    for i in range(n): d = P[min(i + 1, n - 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d) + 1e-9; o = np.array([-d[1], d[0]]); L.append((P[i] - o*W[i], P[i] + o*W[i]))
    return [[tuple(L[i][0]), tuple(L[i + 1][0]), tuple(L[i + 1][1]), tuple(L[i][1])] for i in range(n - 1)]
def _hoja(P, w, n=7):
    """Una hoja de sable: nace fina, engorda y termina en punta. P = tres puntos de una curva."""
    a, b, c = (np.array(q, float) for q in P); T = np.linspace(0, 1, n); return _trazo([a*(1 - t)**2 + b*2*t*(1 - t) + c*t*t for t in T], [w*(.22 + .78*math.sin(math.pi*min(1, .12 + .88*t))**.8)*(1 - .25*t) if 0 < t < 1 else w*(.25 if t == 0 else .02) for t in T])
def _estrella8(r):
    """Ocho puntas, una por arma: dos puños, dos codos, dos rodillas y dos canillas."""
    P = [_gira(_lanza(0, r*.30, r*.115, r*(.70 if k % 2 == 0 else .52)), 45*k) for k in range(8)] + [_arco2(r*.80, r*.89, 45*k + 11, 45*k + 34) for k in range(8)] + [_rombo(0, 0, r*.17, r*.17)]
    for k in range(4): P += [_arco2(r*1.04, r*1.11, 90*k + 6 + 26*i, 90*k + 32 + 26*i, 4) for i in range(3)]
    return P + [_gira(_rombo(0, r*1.22, r*.060, r*.075), 45 + 90*k) for k in range(4)]
def _lineas5():
    """Cinco columnas de marcas: una por cada maestro que tuvo."""
    P = []
    for k in range(5):
        x = (k - 2)*.054
        for i in range(4): P.append([(x - .0036, .080 - .041*i), (x + .0036, .080 - .041*i), (x + .0036, .042 - .041*i), (x - .0036, .042 - .041*i)])
        for j in range(6): y = .064 - .0270*j; q = (k*3 + j*2) % 4; P += [_rombo(x + .015, y, .0078, .0098)] if q == 0 else [[(x + .0055, y + .006), (x + .023, y + .0015), (x + .0055, y - .005)]] if q == 1 else [[(x + .0070, y + .0085), (x + .0130, y + .0085), (x + .0130, y - .0085), (x + .0070, y - .0085)], _rombo(x + .0205, y, .0046, .0056)] if q == 2 else [_gira(_lanza(0, -.004, .0062, .020), -90, x + .006, y)]
        P.append(_lanza(x, .088, .0108, .044))
    return P
def _banda(n, w, h, dos=True):
    """Una vuelta de colmillos alrededor de un brazo o una pierna. El ancho total es n·w."""
    P = []
    for k in range(n): x = (k - (n - 1)/2)*w; P.append([(x - w*.40, 0), (x + w*.40, 0), (x, -h)]); P.append([(x - w*.50, h*.16), (x + w*.50, h*.16), (x + w*.50, h*.34), (x - w*.50, h*.34)]); dos and P.append([(x - w*.24, h*.52), (x, h*.92), (x + w*.24, h*.52)])
    return P
def _zarpas(k, s, n=3):
    """Rayas de tigre: tres tajos curvos, más largo el del medio."""
    P = []
    for i in range(n): x0 = (i - (n - 1)/2)*k*.36; L = k*(1.0 if i == 1 else .78); P += _hoja([(x0, -L*.5), (x0 + s*.02*L, 0), (x0 + s*.26*L, L*.5)], k*.075)
    return P
def tatuajes():
    """[(luz, hueso, piel, f, contornos)]"""
    T = [('Pecho', 'Pecho', 'Tronco', _parche_tronco(180, 1.352), _lineas5()), ('Panza', 'Panza', 'Tronco', _parche_tronco(180, 1.140), _estrella8(.108))]
    # el pecho: tres sables por lado, del esternón al hombro, y al medio su sello
    P = [q for s in (1, -1) for y0, y1, x1, w in ((1.420, 1.500, .285, .0150), (1.368, 1.405, .300, .0165), (1.316, 1.318, .270, .0140)) for q in _hoja([(s*.040, y0 - 1.36), (s*(x1*.55), y0 - 1.36 - .012), (s*x1, y1 - 1.36)], w)]
    T.append(('Pecho', 'Pecho', 'Tronco', _parche_tronco(0, 1.360), P))
    for l, s in LADOS:
        T.append(('Brazo' + l, 'Brazo' + l, 'PielBrazo' + l, _parche(en_brazo, l, s, .10, 34, .36, .150), _estrella8(.070)))
        T.append(('Brazo' + l, 'Brazo' + l, 'PielBrazo' + l, _parche(en_brazo, l, s, .82, 0, .36, .098), _banda(12, .0513, .038)))
        T.append(('Muslo' + l, 'Muslo' + l, 'PielPierna' + l, _parche(en_pierna, l, s, .88, 0, .37, .128), _banda(14, .0574, .046)))
        T.append(('Canilla' + l, 'Canilla' + l, 'PielPierna' + l, _parche(en_pierna, l, s, 1.40, -12, .37, .110), _zarpas(.150, 1 if s > 0 else -1)))
        T.append(('Filo' + l, 'Canilla' + l, 'PielPierna' + l, _parche(en_pierna, l, s, 1.24, 90, .37, .090), [[(x, y - .054*i) for x, y in luna(.0320 - .0022*i, 0, .008)] for i in range(5)]))
    return T
def tatua(m, luz=False):
    for n, h, piel, f, D in tatuajes():
        m.act = 'Luz' + n if luz else piel
        for P in D: tinta(m, f, P, luz, centro=np.mean(np.array(P), 0) - ((0, .006) if n[:4] == 'Filo' else (0, 0)))
def _marca(m, f, P, r):
    """Una cicatriz sobre la piel: cordón claro que se afina en las puntas. f(x, y, alto) y P en metros."""
    n = len(P); m.tubo([f(x, y, .0010) for x, y in P], [r*(.25 + .75*math.sin(math.pi*(i + .3)/(n - .4))) for i in range(n)], liso(CI0, CI1), 'Piel', n=5, jit=.03)
def cicatrices(m):
    """Lo que le dejaron las mil peleas: un tajo cosido en la panza, un zarpazo en el brazo, otro en el costado y las canillas marcadas."""
    m.act = 'Tronco'; f0 = _parche_tronco(-20, 1.090); f = lambda x, y, h=0.0: f0(x, y, h + .0205); T = np.linspace(0, 1, 9); q = lambda t: (-.056 + .112*t, .046 - .090*t + .012*math.sin(5*t)); _marca(m, f, [q(t) for t in T], .0080)
    for t in (.14, .30, .46, .62, .78, .92): x, y = q(t); _marca(m, f, [(x - .0130, y - .0160), (x, y), (x + .0130, y + .0160)], .0042)          # las puntadas
    m.act = 'PielBrazoI'; f = _parche(en_brazo, 'I', -1, .46, 74, .36, .110); [_marca(m, f, [(-.030 + .030*k + .016*t, .044 - .084*t) for t in T], .0060) for k in range(3)]
    for l, s, t0, g0 in (('D', 1, 1.46, 50), ('I', -1, 1.32, 132)): m.act = 'PielPierna' + l; f = _parche(en_pierna, l, s, t0, g0, .37, .096); _marca(m, f, [(-.044 + .088*t, .018*math.sin(3*t) - .028*t) for t in T], .0068); _marca(m, f, [(-.026 + .066*t, -.044 - .022*t) for t in T], .0054)
LUCES = []
def luces(m):
    """Los mismos tatuajes, encendidos: cada parte es una pieza escondida que copia a su hueso. En el juego se prende primero la que va a pegar."""
    def pz(n, hueso): m.pieza('Luz' + n, m.piezas[hueso]['pivote'], hueso, .002); LUCES.append(('Luz' + n, hueso))
    pz('Pecho', 'Pecho'); pz('Panza', 'Panza')
    for l, s in LADOS:
        for n, h in (('Brazo', 'Brazo'), ('Muslo', 'Muslo'), ('Canilla', 'Canilla'), ('Filo', 'Canilla')): pz(n + l, h + l)
        # las ocho armas: rodilla, codo, canilla (una tira de lunas) y puño (los nudos de la cuerda, en pantera_ropa.py)
        K = espejo(ROD, s); kp = uni(Z*.96 + V(s*.06, .04, 0)); c = K + kp*.066; ey = uni(Y - kp*np.dot(Y, kp)); ex = np.cross(ey, kp); g = lambda x, y, h=0.0, c=c, ex=ex, ey=ey, kp=kp: c + ex*x + ey*y + kp*(.0325 - 5.0*(x*x + y*y) + h)
        ES = [_gira(_lanza(0, .016, .0100, .036 if k % 2 == 0 else .025), 45*k) for k in range(8)] + [_rombo(0, 0, .0110, .0110)]; m.act = 'Rodilla' + l; [tinta(m, g, P) for P in ES]; pz('Rodilla' + l, 'Rodilla' + l); [tinta(m, g, P, True) for P in ES]
        C = espejo(COD, s); f = uni(espejo(MUN, s) - C); o = -af_(f); dd = uni(C - espejo(HOM, s)); ey = uni(dd - o*np.dot(dd, o)); ex = np.cross(ey, o); g = lambda x, y, h=0.0, c=C, ex=ex, ey=ey, o=o: c + ex*x + ey*y + o*(.0885 - 8*(x*x + y*y) + h)
        EC_ = [_gira(_lanza(0, .013, .0090, .030), 60*k) for k in range(6)] + [_rombo(0, 0, .0090, .0090)]; m.act = 'Codo' + l; [tinta(m, g, P) for P in EC_]; pz('Codo' + l, 'Codo' + l); [tinta(m, g, P, True) for P in EC_]
    for i in range(0, 9, 2):
        F_ = lambda x, y, h=0.0, t=(i + .5)/NK: en_cola(t - y/(LK*NK), 90 + math.degrees(x/RK(t)), h); BA = [_rombo((k - 3.5)*TAU*RK((i + .5)/NK)/8, 0, .013, .024) for k in range(8)]; m.act = f'Cola{i}'; [tinta(m, F_, P) for P in BA]; pz(f'Cola{i}', f'Cola{i}'); [tinta(m, F_, P, True) for P in BA]
    tatua(m); tatua(m, True)
def pz_cara(m):
    """Las pintas encendidas de la cara: se modelan con la cabeza, antes de agrandarla."""
    import pantera_cara as K_
    m.pieza('LuzCara', m.piezas['Cabeza']['pivote'], 'Cabeza', .002); LUCES.append(('LuzCara', 'Cabeza')); K_.marcas(m, True)

def cuerpo(m):
    torso(m); manchas_tronco(m); cola(m)
    for l, s in LADOS: brazo(m, l, s); pierna(m, l, s)
    cicatrices(m); luces(m)
