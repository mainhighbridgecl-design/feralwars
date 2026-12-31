"""El cuerpo de Ocho: una bestia. Pecho de barril, trapecios que le tapan el cuello, brazos de tronco, manos y patas enormes y una cola larga que termina en pincel.

Hecho con el cuerpo de la Pantera (pantera_cuerpo.py): la misma piel que se dobla en hombros, codos, caderas y rodillas, los mismos bloques de músculo y las mismas manos con dedos.
Lo suyo son las rayas: grandes, negras, con punta, puestas encima de la piel para que el borde salga limpio a cualquier distancia. Cada una es un rival al que venció; siete de ellos lo tumbaron antes, y esas van soldadas con oro.
Las mismas rayas, en oro, son otras piezas (LuzBrazoD, LuzCanillaI...): se encienden en la parte que va a pegar, un instante antes. Ese es el aviso que se lee en él.
"""
import math
import numpy as np
from tigre_formas import *
from tigre_cara import HC, LADOS
from blando import marco3

# ------------------------------------------------------------------------------ coyunturas en reposo (lado D; el otro es el espejo)
CA, PZ, PE, CU = V(0, .900, -.005), V(0, 1.035, .005), V(0, 1.225, -.005), V(0, 1.550, -.030)          # cadera, panza, pecho, cuello
HOM, COD, MUN = V(.452, 1.458, -.035), V(.655, 1.148, -.070), V(.782, .842, .045)                    # hombro, codo, muñeca
CAD, ROD, TOB, BOL = V(.172, .858, -.005), V(.234, .486, .040), V(.258, .146, -.045), V(.288, .055, .138)          # cadera, rodilla, tobillo, bola del pie
EM = 3.42; EP = 2.10                                                       # tamaño de las manos y de los pies
ZP = {}                                                         # ejes de las manos en reposo, para el actor
RT = .30                                                        # radio medio del tronco, para llevar metros a grados

def _junta(P, J, u1, u2, h):
    """Peso de antes y después de una coyuntura: 0 antes, 1 después, según de qué lado del plano medio está el punto."""
    n = uni(uni(u1) + uni(u2)); a = np.clip(((P - J) @ n)/h*.5 + .5, 0, 1); return a*a*(3 - 2*a)

# ------------------------------------------------------------------------------ tronco
TOR = Masa(elip(V(0, 1.300, -.020), (.345, .245, .228)), (cono(V(-.365, 1.458, -.040), V(.365, 1.458, -.040), .134, .134), .09),
           *[(cono(V(s*.085, 1.636, -.060), V(s*.400, 1.520, -.050), .142, .118), .06) for _, s in LADOS],          # trapecio de toro
           *[(elip(V(s*.292, 1.262, -.066), (.130, .206, .142), rz(-s*.24)), .080) for _, s in LADOS],          # dorsales
           (cono(V(0, 1.180, .000), V(0, .950, .002), .208, .206), .09), (elip(V(0, .892, -.010), (.262, .138, .186)), .08), *[(elip(V(s*.122, .842, -.100), (.144, .136, .126)), .05) for _, s in LADOS],
           *[(elip(V(s*.170, 1.356, .136), (.190, .122, .096), rz(-s*.24)), .013) for _, s in LADOS],          # pectorales
           (cono(V(0, 1.190, .168), V(0, .955, .172), .064, .066), .060), *[(elip(V(s*.176, 1.070, .040), (.068, .168, .110), rz(s*.12)), .045) for _, s in LADOS],          # abdominales y oblicuos
           *[(elip(V(s*.092, 1.265, -.188), (.088, .212, .060), rz(s*.08)), .030) for _, s in LADOS], *[(elip(V(s*.212, 1.388, -.168), (.132, .108, .070), rz(-s*.30)), .026) for _, s in LADOS],          # la espalda
           (cono(V(0, 1.500, -.040), V(0, 1.740, .010), .184, .168), .08))
def en_tronco(a, y, h=0.0):
    """Punto del tronco: a = grados alrededor (0 al frente, 90 hacia su izquierda del que mira, D = +x), y = altura."""
    t = math.radians(a); return TOR.rayo(V(0, y, -.010), V(math.sin(t), 0, math.cos(t)), .62, h)
def _frente(c):
    """El pelo del pecho y la panza, apenas más claro, con el borde quebrado."""
    x, y, z = abs(float(c[0])), float(c[1]), float(c[2]); w = float(np.interp(y, (.86, 1.00, 1.18, 1.32, 1.46), (.092, .120, .132, .116, .070))) + .034*(ruido(np.asarray(c, float), 14.0, 2) - .5); return lim_((w - x)/.026)*lim_((z - .06)/.03)
def _surco(c):
    """Cuánto es pliegue entre músculos (0 a 1): esternón, bajo los pectorales, los cuadros del abdomen y la columna."""
    x, y, z = abs(float(c[0])), float(c[1]), float(c[2])
    if z < .02: return .8*lim_(1.4 - x/.018)*lim_((y - .98)/.05) if z < -.06 else 0.0
    s = lim_(1.35 - x/.0125)*lim_((y - .92)/.03)*lim_((1.44 - y)/.03); s = max(s, .9*lim_((.128 - x)/.014)*lim_((1.243 - y)/.02)*lim_((y - .93)/.03)); return max(s, .9*lim_(1.35 - abs(y - (1.256 - 1.1*max(0, .13 - x)**1.7))/.014)*lim_((.29 - x)/.03))
def color_tronco(c, n, u=0, v=0): f = _frente(c); b = mz(pelo(c, n), mz(crema(c, n)*.86, pelo(c, n), .62), f); return mz(b, mz(NA4, mz(BL3, NA4, .45), f), .78*lim_(_surco(c)))
def peso_tronco(P):
    P = np.asarray(P, float); y = P[:, 1]; s = lambda a, b: (lambda q: q*q*(3 - 2*q))(np.clip((y - a)/(b - a), 0, 1)); a, b, c = s(.930, 1.040), s(1.110, 1.235), s(1.520, 1.640)
    return ['Cadera', 'Panza', 'Pecho', 'Cuello'], np.stack([1 - a, a*(1 - b), b*(1 - c), c], 1)
ABD = ((1.205, .0415, .142, 1.0, .20), (1.116, .0435, .136, 1.05, .13), (1.026, .0435, .127, 1.0, .06), (.940, .038, .112, .9, .0))          # cada fila: altura, medio alto, hasta dónde llega, cuánto sale y cuánto cae hacia el medio
def abdominales(m):
    """Los cuadros del abdomen: bloques de canto partido casi pegados, más anchos arriba, encima de la piel. Una malla fina aquí se veía como píxeles."""
    O = ((-.86, -1), (.20, -1.04), (.78, -.92), (1, -.42), (1.02, .30), (.80, .84), (.10, 1.02), (-.86, .98), (-1, .60), (-1, -.62)); az = m.az
    for s in (1, -1):
        for i, (y0, hy, xf, al, ca) in enumerate(ABD):
            x0 = .0045; ce, w = (x0 + xf)/2, (xf - x0)/2; g = az.uniform(-.03, .03); f = lambda u, v, k, h: (lambda x, y: en_tronco(math.degrees(math.atan2(s*x, .228)), y, h))(ce + w*u*k*(1 + .07*v*(i < 2)), y0 + hy*v*k + ca*(ce + w*u*k - ce) + g*w*u)
            niv = [[f(u, v, k, h*al) for u, v in O] for k, h in ((1.04, -.008), (1.0, .0020), (.93, .0120), (.70, .0205))]; niv = [q if s > 0 else q[::-1] for q in niv]; t = az.uniform(.93, 1.07)
            m.loft(niv, lambda u, k, c, n, t=t: mz(mz(BL3, NA4, .70), mz(mz(mz(BL3, NA3, .55), mz(BL2, NA1, .50), lim_(.30 + 1.0*float(n[1]) + .26*float(n[2]))), pelo(c, n), .80*lim_((abs(float(c[0])) - .092 + .030*(ruido(np.asarray(c, float), 22.0, 6) - .5))/.022)), (.30, .80, 1.0, 1.0)[min(3, int(u*3.99))])*t, 'Pelo', (False, True), jit=.05, jit_p=0)
def torso(m):
    m.pieza('Cadera', CA, m.nombre); m.pieza('Panza', PZ, 'Cadera'); m.pieza('Pecho', PE, 'Panza'); m.pieza('Cuello', CU, 'Pecho'); m.pieza('Tronco', PE, 'Pecho'); m.blandas['Tronco'] = peso_tronco
    A_ = [-3, 3, 10, 17, 25, 33, 41, 50, 60, 71, 82, 93, 104, 115, 126, 137, 148, 158, 168, 177]; A_ = A_ + [360 - a for a in A_[1:][::-1][:-1]] ; A_ = sorted(set(q % 360 for q in A_)); Y_ = list(np.linspace(.800, .930, 5)) + [.960, .990, 1.020, 1.050, 1.080, 1.110, 1.140, 1.170, 1.198, 1.222, 1.243, 1.259, 1.276, 1.302, 1.332, 1.364, 1.396, 1.428, 1.460, 1.492, 1.524, 1.556, 1.588, 1.620, 1.654, 1.690, 1.728]; rn = np.random.default_rng(5)
    P = np.zeros((len(Y_), len(A_), 3))
    for i, y in enumerate(Y_):
        for j, a in enumerate(A_): k = 0.0 if (a < 40 or a > 320) and 1.225 < y < 1.27 else 1.0; P[i, j] = en_tronco(a + k*rn.uniform(-3.0, 3.0), y + k*rn.uniform(-.0085, .0085)*(0 < i < len(Y_) - 1))
    malla(m, P, color_tronco, 'Pelo', cv=True, ref=lambda c: c - V(0, c[1], -.010), jit=.035)
    abdominales(m)
    az = m.az
    for fila in range(3):          # la pechera: poca, para que se vean los pectorales
        for i in range(8 - fila):
            x = (i - (7 - fila)/2)*(.066 - .003*fila); y = 1.600 - .040*fila - .95*x*x; p = en_tronco(math.degrees(math.atan2(x, .22)), y, -.010); n = TOR.normal(p); k = abs(i - (7 - fila)/2)/((8 - fila)/2); r_, t_ = ((BL3, BL1), (NG3, NG1), (BL3, BL2))[(i + fila) % 3] if k < .50 else ((NA4, NA2), (NG3, NG1))[i % 2]
            penacho(m, p, uni(V(x*1.5, -1, .10) + n*.36), (.104, .092, .078)[fila]*(1 - .9*abs(x)), .0290, .0150, r_, t_, n, dobla=-n*.26)
    for fila, (y, am, L, w) in enumerate(((1.735, 98, .180, .050), (1.680, 94, .200, .051), (1.620, 78, .195, .050), (1.562, 46, .172, .046), (1.505, 16, .150, .042))):          # la melena corta le cae por la nuca y los hombros, y termina en punta sobre la espalda
        n_ = max(2, int(round(2*am/14.5)) + 1)
        for i in range(n_): a = 180 + (i/(n_ - 1)*2 - 1)*am + az.uniform(-2, 2); p = en_tronco(a, y + az.uniform(-.008, .008), -.014); n = TOR.normal(p); t = uni(np.cross(np.cross(n, V(0, -1, 0)), n)); q = (i*2 + fila*3) % 7; r_, t_ = ((NA4, NA1), (NA3, NA0), (NG3, NG1), (NA4, NA1), (NA3, BL1), (NG3, NG1), (NA4, NA0))[q]; penacho(m, p, uni(t + n*(.40 - .05*fila)), L*az.uniform(.86, 1.14), w*az.uniform(.90, 1.08), .0205, r_, t_, n, dobla=-n*.22)

# ------------------------------------------------------------------------------ brazos
def _masa_brazo(s):
    H, C, W = (espejo(p, s) for p in (HOM, COD, MUN)); d, f = uni(C - H), uni(W - C); ad = uni(Z - d*d[2]); af = uni(Z - f*f[2]); la, lf = np.linalg.norm(C - H), np.linalg.norm(W - C); R = np.column_stack([np.cross(d, ad), d, ad]); Rf = np.column_stack([np.cross(f, af), f, af]); o = X*s
    return Masa(cono(H, C, .122, .096), (elip(H + d*.045 + o*.032, (.170, .190, .172), R), .030), (elip(H + d*la*.62 + ad*.066 + o*.004, (.098, .128, .094), R), .014), (elip(H + d*la*.56 - ad*.064 + o*.010, (.108, .154, .092), R), .018),
                (cono(C, W, .108, .088), .030), (elip(C + f*lf*.28 + o*.038 + af*.016, (.116, .148, .112), Rf), .022), (elip(C + f*lf*.32 - o*.030 - af*.018, (.092, .146, .092), Rf), .026), (elip(C - af*.012, (.088, .088, .088)), .020))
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
    m.pieza('PielBrazo' + l, H, 'Hombro' + l); m.blandas['PielBrazo' + l] = peso_brazo(l, s); P = _revuelve(np.concatenate([domo(MBR[l], H + d*.012, d, X, 22, (170, 154, 138, 122, 106), .40), manga(MBR[l], eje_brazo(s, 32)[4:], X, 22, .40)]), .22, 11 + (s > 0)); malla(m, P, lambda c, n, u, v: _adentro(c, n, H, C, W, s), 'Pelo', cv=True, ref=lambda c: c - (H + d*lim_((c - H) @ d, 0, np.linalg.norm(C - H)) if (c - C) @ uni(d + f) < 0 else C + f*lim_((c - C) @ f, 0, 1)), jit=.035)
    o = uni(-af_(f)); m.act = 'Codo' + l; bola(m, C + o*.040, (.068, .072, .058), PELO, 'Pelo', n=11, eje=uni(d + f), jit=.04)
    for i in range(5): t = (i - 2)*1.0; q = uni(o*1.0 + np.cross(o, d)*t*.20 + d*.42); penacho(m, C + o*.052 + np.cross(o, d)*t*.017 - d*.006*abs(t), q, .086 - .010*abs(t), .0240, .0130, NE4, NE1 if i % 2 else NE2, np.cross(q, np.cross(o, d)))
    mano(m, l, s, W, f)
def _adentro(c, n, H, C, W, s, k=1.0):
    """Por dentro del brazo y de la pierna el pelo es crema, con el borde quebrado."""
    c = np.asarray(c, float); a, b = (H, C) if (c - C) @ uni(uni(C - H) + uni(W - C)) < 0 else (C, W); d = uni(b - a); r = c - (a + d*float((c - a) @ d)); r = uni(r); e = float(r @ uni(X*(-s) - d*float(d @ X)*(-s))); return mz(pelo(c, n), mz(crema(c, n)*.90, pelo(c, n), .35), k*lim_((e - .66 + .24*(ruido(c, 15.0, 4) - .5))/.12))
def af_(f): return uni(Z - f*f[2])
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
    return Masa(cono(H - d*.02, K, .192, .126), (elip(H + d*lm*.44 + ad*.078, (.126, .208, .102), R), .030), (elip(H + d*lm*.48 + o*.084, (.096, .198, .118), R), .030), (elip(H + d*lm*.50 - ad*.078, (.118, .192, .102), R), .035), (elip(H + V(0, .01, -.080), (.140, .134, .118)), .05),
                (elip(H + d*lm*.84 - o*.060 + ad*.060, (.060, .070, .060), R), .014), (elip(H + d*lm*.80 + o*.060 + ad*.060, (.056, .078, .056), R), .014), (elip(K + ad*.030, (.108, .106, .098)), .020), (cono(K, A, .124, .096), .030), (elip(K + f*lc*.30 - af*.086 + o*.048, (.130, .164, .120), Rf), .020), (elip(K + f*lc*.28 - af*.078 - o*.066, (.112, .156, .116), Rf), .018), (cono(K + af*.060 + f*.05, A + af*.030, .080, .068), .014))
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
def pierna(m, l, s):
    H, K, A, B = (espejo(p, s) for p in (CAD, ROD, TOB, BOL)); d, f = uni(K - H), uni(A - K); af = uni(Z - f*f[2])
    m.pieza('Nalga' + l, H, 'Cadera'); m.pieza('Muslo' + l, H, 'Cadera'); m.ejes['Muslo' + l] = marco3(d, X); m.pieza('Canilla' + l, K, 'Muslo' + l); m.ejes['Canilla' + l] = marco3(f, X); m.pieza('Rodilla' + l, K, 'Muslo' + l)
    m.pieza('PielPierna' + l, H, 'Cadera'); m.blandas['PielPierna' + l] = peso_pierna(l, s); P = _hunde(l, s, _revuelve(np.concatenate([domo(MPI[l], H, d, X, 24, (168, 146, 124, 104), .46), manga(MPI[l], eje_pierna(s, 38)[5:], X, 24, .46)]), .22, 21 + (s > 0)))
    malla(m, P, lambda c, n, u, v: _adentro(c, n, H, K, A, s), 'Pelo', cv=True, ref=lambda c: c - (H + d*max(-.06, min(np.linalg.norm(K - H), (c - H) @ d)) if (c - K) @ uni(d + f) < 0 else K + f*max(0, (c - K) @ f)), jit=.035)
    for i in range(6): t = 1.14 + .095*i; [penacho(m, en_pierna(l, s, t, 270 + g, -.008), uni(-af*.26 + f*1.0 + X*g*.004), .092 - .004*i, .0270, .0130, NA4, NG1 if (i + (g > 0)) % 3 == 0 else NA1, -af) for g in ((-15, 15) if i % 2 else (0,))]          # el fleco de atrás de la canilla
    # rodilla: el hueso que pega
    kp = uni(Z*.96 + V(s*.06, .04, 0)); m.act = 'Rodilla' + l; c = K + kp*.076; ey = uni(Y - kp*np.dot(Y, kp)); ex = np.cross(ey, kp); m.loft([ovalo(c + kp*z, ex, ey, .088*r, .094*r, .102*r, n=12, p=2.3) for z, r in ((-.030, 1.0), (.004, .95), (.022, .72), (.032, .34))], lambda u, k, q, n: mz(pelo(q, n), NE1, .30*lim_(u*1.5 - .3)), 'Pelo', (False, True), jit=.04)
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
        r = (.0245, .0275, .0275, .0245)[AB_.index(j)]; b = bp + V(0, r + .001, 0) + ld*j*.0330 + fz*(.004 - .008*abs(j)); dd = uni(fz + ld*j*.085); dedo(m, [b - dd*.034 + Y*.008, b - dd*.010 + Y*.007, b + dd*.012 + Y*.005, b + dd*.030 + Y*.002, b + dd*.044 - Y*.002, b + dd*.052 - Y*.005], [r*.78, r*.95, r*.98, r*.92, r*.70, r*.36], lambda u, k, c, n: mz(pelo(c, n), raya(c, n), .72*lim_(u*2.2 - .3)), n=12, p=2.5, ancho=ld, alto=1.05)
        m.mechon(b + dd*.040 + Y*.002, uni(dd + Y*.10), .040, .0102, .0092, MF1, MF0, arriba=Y, dobla=V(0, -.55, 0), mat='Marfil', perfil=((0, .9), (.4, .85), (1, 0)), jit=.02); m.gema(b + dd*.018 - Y*(r - .003), -Y, .0150, .0062, piel_rosa(None, V(0, .6, 0)), 'Nariz', n=9, h2=.008)
    pv = {n: m.piezas[n + l]['pivote'].copy() for n in ('Pie', 'Punta')}; agranda(m, ['Pie' + l, 'Punta' + l], V(A[0], 0, A[2]), EP)
    for n in pv: m.piezas[n + l]['pivote'] = pv[n]

# ------------------------------------------------------------------------------ cola
NK, LK = 13, .122; CR_ = V(0, .925, -.180); DK = uni(V(0, -.06, -1)); PK = [CR_ + DK*LK*i for i in range(NK + 1)]
RK = lambda t: float(np.interp(t, (0, .06, .20, .45, .70, .84, .93, 1.0), (.098, .090, .078, .068, .062, .056, .050, .044)))
def peso_cola(P):
    P = np.asarray(P, float); s = np.clip((P - CR_) @ DK/LK, -.4, NK - 1e-6); i = np.clip(np.floor(s + .5).astype(int), 0, NK - 1); f = s + .5 - i; f = np.clip((f - .5)/.70 + .5, 0, 1); f = f*f*(3 - 2*f)          # i = coyuntura más cercana: se funde de un tramo al siguiente alrededor de ella
    W = np.zeros((len(P), NK)); a = np.clip(i - 1, 0, NK - 1); W[np.arange(len(P)), a] += 1 - f; W[np.arange(len(P)), i] += f; return [f'Cola{k}' for k in range(NK)], W
def en_cola(t, g, h=0.0): w = math.radians(g); u = np.cross(DK, X); return CR_ + DK*LK*NK*t + (X*math.cos(w) - u*math.sin(w))*(RK(t) + h)
def cola(m):
    for i in range(NK): m.pieza(f'Cola{i}', PK[i], 'Cadera' if i == 0 else f'Cola{i - 1}'); m.ejes[f'Cola{i}'] = marco3(DK, X)
    m.pieza('PielCola', CR_, 'Cadera'); m.blandas['PielCola'] = peso_cola; T = [-.03] + list(np.linspace(.0, .985, 46)) + [1.0]
    malla(m, _revuelve(np.array([[en_cola(t, 360*(k + .5*(i % 2))/14) for k in range(14)] for i, t in enumerate(T)]), .12, 31), lambda c, n, q, v: pelo(c, n), 'Pelo', cv=True, ref=lambda c: c - (CR_ + DK*((c - CR_) @ DK)), jit=.045)
    m.act = 'PielCola'          # los anillos: quebrados, cada vez más juntos hacia la punta
    for i, (t, w) in enumerate(((.075, .026), (.165, .030), (.255, .029), (.345, .031), (.430, .028), (.510, .030), (.585, .027), (.655, .028), (.720, .026), (.785, .027), (.850, .026))):
        rn = np.random.default_rng(300 + i); n = 9; g0 = rn.uniform(0, 360); G_ = [g0 + 360*k/n for k in range(n + 1)]; aL = [t + (w*rn.uniform(.55, 1.0) + (.010 if k % 2 else -.006))/(LK*NK) for k in range(n)]; aB = [t - (w*rn.uniform(.55, 1.0) + (.010 if k % 3 == 0 else -.004))/(LK*NK) for k in range(n)]; aL.append(aL[0]); aB.append(aB[0])
        for k in range(n):
            q = [en_cola(tt, g, .0042) for tt, g in ((aL[k], G_[k]), (aL[k + 1], G_[k + 1]), (aB[k + 1], G_[k + 1]), (aB[k], G_[k]))]; c = sum(q)/4; r = c - (CR_ + DK*((c - CR_) @ DK)); n_ = np.cross(q[1] - q[0], q[2] - q[0]); n_ = n_/np.linalg.norm(n_); q, n_ = (q, n_) if n_ @ r > 0 else (q[::-1], -n_); col = raya(c, n_)*m.az.uniform(.96, 1.05)
            m.cara([q[0], q[1], q[2]], n_, col, 'Raya'); m.cara([q[0], q[2], q[3]], n_, col, 'Raya')
    pincel(m)
PUNTA_COLA = CR_ + DK*LK*NK; L_PIN = .40
def pincel(m):
    """La punta de la cola va vendada igual que los puños: es la novena arma. Soga hasta la punta, un nudo grueso y un mechón negro que se asoma."""
    c0 = PUNTA_COLA - DK*.050; m.pieza('Pincel', PUNTA_COLA, f'Cola{NK - 1}'); m.ejes['Pincel'] = marco3(DK, X); ey = Y; ex = X; az = m.az; RS_ = lambda z: float(np.interp(z, (-.02, .04, .12, .19, .235, .26), (.056, .068, .083, .086, .070, .050)))
    m.loft([ovalo(c0 + DK*z, ex, ey, RS_(z)*.86, RS_(z)*.86, n=12, p=2.0) for z in (-.02, .04, .12, .19, .235, .26)], lambda u, k, c, n: raya(c, n), 'Pelo', (True, True), jit=.04)
    P = [c0 + DK*(z + .010*math.sin(2*g)) + (ex*math.cos(g) + ey*math.sin(g))*(RS_(z) + .008) for z, g in zip(np.linspace(-.012, .238, 150), np.linspace(0, TAU*8.6, 150))]; soga(m, P, .0165, (CU0, CU1, CU2), paso=5.6, n=8)
    for a0 in (.6, 3.9): soga(m, [c0 + DK*(.020 + .205*u) + (ex*math.cos(a0 + 2.4*u) + ey*math.sin(a0 + 2.4*u))*(RS_(.020 + .205*u) + .026) for u in np.linspace(0, 1, 12)], .0145, (CU0, CU2, CU1), paso=5.6, n=8)          # dos vueltas cruzadas, como en los nudillos
    b = c0 + DK*.235
    for fila, (u0, L, w, n, r) in enumerate(((.00, .150, .030, 9, .050), (.02, .200, .026, 7, .030), (.03, .250, .024, 4, .012))):
        for k in range(n): a = TAU*(k + .5*(fila % 2))/n + az.uniform(-.12, .12); q = X*math.cos(a) + Y*math.sin(a); penacho(m, b + DK*u0 + q*r*.8, uni(DK + q*(.62 - .20*fila)), L*az.uniform(.80, 1.15), w, .012, NG3, NG1 if (k + fila) % 3 else NA3, q, dobla=-q*.30)

# ------------------------------------------------------------------------------ las rayas: cada una, un rival. Pinceladas de verdad: entran gordas y salen en dos o tres hebras secas
def _parche_tronco(a, y0): return lambda x, y, h=0.0: en_tronco(a + math.degrees(x/RT), y0 + y, h)
class Raya(list): oro = ()
DE_ORO = {(300, .0230), (350, .0230), (210, .0200), (260, .0200), (410, .0205), (460, .0205), (450, .0175)}          # siete rivales lo tumbaron antes de perder: esas rayas van soldadas con oro (hombros, pecho, muslos y una canilla). La octava es la que falta en la frente
def _brocha(P, w, sem=0, n=11):
    """Una raya con sus ramas; si es de las siete hondas, lleva una vena de oro por el medio."""
    C = Raya(raya_tigre(P, w, sem=sem, ramas=2)); C.oro = raya_tigre(P, w, sem=sem, ramas=0, vena=.30) if (sem, w) in DE_ORO else (); return C
def rayas():
    """[(luz, hueso, piel, f, pedazos)]: dónde va cada raya del cuerpo. luz: con qué parte se enciende."""
    R = []; q = lambda a, y: (math.radians(a)*RT, y)
    for l, s in LADOS:
        k = 0 if s > 0 else 50; T = _parche_tronco(0, 0.0); f = lambda x, y, h=0.0, s=s: en_tronco(math.degrees(s*x/RT), y, h)
        # la espalda y los costados: salen de la columna y rodean
        for i, (P, w) in enumerate((([(171, 1.470), (146, 1.455), (112, 1.492)], .0230), ([(173, 1.402), (140, 1.375), (100, 1.418)], .0265), ([(174, 1.334), (136, 1.298), (92, 1.340)], .0270), ([(173, 1.262), (140, 1.226), (108, 1.250)], .0245), ([(174, 1.196), (134, 1.156), (84, 1.186)], .0250),
                                    ([(173, 1.128), (142, 1.094), (112, 1.112)], .0220), ([(174, 1.066), (134, 1.030), (88, 1.052)], .0220), ([(172, 1.004), (140, .976), (110, .984)], .0190))): R.append(('Pecho' if i < 4 else 'Panza', 'Pecho' if i < 4 else 'Panza', 'Tronco', f, _brocha([q(*p) for p in P], w, 10*i + k)))
        for i, (P, w) in enumerate((([(96, 1.262), (74, 1.236), (47, 1.246)], .0190), ([(98, 1.120), (76, 1.096), (50, 1.108)], .0190), ([(96, .990), (76, .974), (52, .984)], .0160))): R.append(('Panza', 'Panza', 'Tronco', f, _brocha([q(*p) for p in P], w, 100 + 10*i + k)))          # las que cierran por el costado
        for i, (P, w) in enumerate((([(76, 1.468), (56, 1.438), (31, 1.452)], .0200), ([(78, 1.402), (58, 1.374), (34, 1.386)], .0200), ([(74, 1.334), (56, 1.312), (37, 1.322)], .0170))): R.append(('Pecho', 'Pecho', 'Tronco', f, _brocha([q(*p) for p in P], w, 200 + 10*i + k, 9)))          # el pecho
        # brazos: anillos abiertos por dentro
        for i, (t, g0, g1, w, r, ca) in enumerate(((.10, -78, 74, .0230, .165, .030), (.29, -92, 60, .0235, .150, .026), (.47, -70, 88, .0200, .120, .018), (.655, -96, 62, .0185, .108, .014), (.83, -74, 80, .0165, .100, .010), (1.13, -92, 74, .0170, .112, .012), (1.27, -70, 90, .0150, .112, .010))):
            g = _parche(en_brazo, l, s, t, 0, .36, r); m_ = 1 if i % 2 else -1; R.append(('Brazo' + l, 'Brazo' + l if t < 1 else 'Antebrazo' + l, 'PielBrazo' + l, g, _brocha([(math.radians(a)*r*m_, y) for a, y in ((g0 if m_ > 0 else -g1, .012), ((g0 + g1)/2*m_, -ca), (g1 if m_ > 0 else -g0, .014))], w, 300 + 10*i + k)))
        # piernas: muslo y canilla
        for i, (t, g0, g1, w, r, ca) in enumerate(((.56, -100, 86, .0225, .150, .020), (.72, -84, 104, .0205, .142, .018), (.875, -104, 80, .0195, .130, .014), (1.14, -98, 84, .0190, .125, .014), (1.285, -84, 66, .0195, .122, .014), (1.425, -102, 82, .0175, .112, .012), (1.555, -82, 62, .0160, .100, .010), (1.68, -96, 74, .0135, .092, .008))):
            g = _parche(en_pierna, l, s, t, 0, .37, r); m_ = 1 if i % 2 else -1; R.append(('Muslo' + l if t < 1 else 'Canilla' + l, ('Muslo' if t < 1 else 'Canilla') + l, 'PielPierna' + l, g, _brocha([(math.radians(a)*r*m_, y) for a, y in ((g0 if m_ > 0 else -g1, .010), ((g0 + g1)/2*m_, -ca), (g1 if m_ > 0 else -g0, .012))], w, 400 + 10*i + k)))
        # el filo de la canilla: tres pinceladas cortas adelante
        R.append(('Filo' + l, 'Canilla' + l, 'PielPierna' + l, _parche(en_pierna, l, s, 1.20, 90, .37, .095), [p for j in range(4) for p in raya_tigre([(-.030 + .003*j, .018 - .066*j), (.002, -.004 - .066*j), (.034 - .003*j, .014 - .066*j)], .0105 - .0010*j, 7, .5, sem=500 + j + k)]))
    return R
def pinta_rayas(m, luz=False):
    for n, h, piel, f, D in rayas():
        m.act = 'Luz' + n if luz else piel
        if luz and h[:-1] == 'Antebrazo': m.act = 'LuzAntebrazo' + h[-1]
        for P in D:
            if luz: tinta(m, f, P, True)
            else: mancha(m, f, P, raya, 'Raya', .0042)
        if not luz: [mancha(m, f, P, lambda c, n: mz(OR2, OR0, lim_(.5 + .6*float(n[1]))), 'OroMojado', .0066) for P in getattr(D, 'oro', ())]
def chapa(m, c, eje, arriba, r, comba):
    """f(x, y, alto) sobre un hueso redondo (rodilla o codo)."""
    ey = uni(arriba - eje*np.dot(arriba, eje)); ex = np.cross(ey, eje); return lambda x, y, h=0.0: c + ex*x + ey*y + eje*(r - comba*(x*x + y*y) + h)
LUCES = []
def luces(m):
    """Las mismas rayas en tinta fresca: cada parte es una pieza escondida que copia a su hueso. En el juego se prende primero la que va a pegar."""
    def pz(n, hueso): m.pieza('Luz' + n, m.piezas[hueso]['pivote'], hueso, .002); LUCES.append(('Luz' + n, hueso))
    pz('Pecho', 'Pecho'); pz('Panza', 'Panza')
    for l, s in LADOS:
        for n, h in (('Brazo', 'Brazo'), ('Antebrazo', 'Antebrazo'), ('Muslo', 'Muslo'), ('Canilla', 'Canilla'), ('Filo', 'Canilla')): pz(n + l, h + l)
        # rodilla y codo: tres galones, uno dentro de otro
        K = espejo(ROD, s); kp = uni(Z*.96 + V(s*.06, .04, 0)); g = chapa(m, K + kp*.076, kp, Y, .0350, 4.4); ES = [p for i, (y, w, a) in enumerate(((.050, .058, .0125), (.012, .052, .0115), (-.026, .040, .0095))) for p in trazo([(-w, y + .020), (-w*.5, y + .002), (0, y - .012), (w*.5, y + .002), (w, y + .020)], [a*.10, a*.80, a, a*.80, a*.10])]
        m.act = 'Rodilla' + l; [mancha(m, g, P, raya, 'Raya', .0042) for P in ES]; pz('Rodilla' + l, 'Rodilla' + l); [tinta(m, g, P, True) for P in ES]
        C = espejo(COD, s); f = uni(espejo(MUN, s) - C); o = -af_(f); dd = uni(C - espejo(HOM, s)); g = chapa(m, C, o, dd, .1010, 7.0); EC_ = [p for y, w, a in ((.026, .038, .0100), (-.006, .034, .0090)) for p in trazo([(-w, y - .014), (-w*.5, y), (0, y + .010), (w*.5, y), (w, y - .014)], [a*.10, a*.80, a, a*.80, a*.10])]
        m.act = 'Codo' + l; [mancha(m, g, P, raya, 'Raya', .0042) for P in EC_]; pz('Codo' + l, 'Codo' + l); [tinta(m, g, P, True) for P in EC_]
    for i in range(0, 11, 2):
        t = (i + .5)/NK; F_ = lambda x, y, h=0.0, t=t: en_cola(t - y/(LK*NK), 90 + math.degrees(x/RK(t)), h); BA = [[((k - 3.5)*TAU*RK(t)/8 + a, b) for a, b in ((-.018, .022), (.004, .030), (.018, -.016), (-.004, -.030))] for k in range(8)]; pz(f'Cola{i}', f'Cola{i}'); [tinta(m, F_, P, True) for P in BA]
    pinta_rayas(m); pinta_rayas(m, True)
def pz_cara(m):
    """Las rayas encendidas de la cara: se modelan con la cabeza, antes de agrandarla."""
    import tigre_cara as K_
    m.pieza('LuzCara', m.piezas['Cabeza']['pivote'], 'Cabeza', .002); LUCES.append(('LuzCara', 'Cabeza')); K_.marcas(m, True)

def cuerpo(m):
    torso(m); cola(m)
    for l, s in LADOS: brazo(m, l, s); pierna(m, l, s)
    luces(m)
