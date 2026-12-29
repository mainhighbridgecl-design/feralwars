"""La ropa y las armas de la Golden Retriever hembra: Chamán (la suya), Guardián y Rastreador. Todo se pone y se saca por partes, en las cinco ranuras del juego: casco,
armadura, pantalones, zapatos y arma. Todo sale del mismo jardín:

  Chamán      Su vestido es un copihue dado vuelta y su capa una hoja de nalca. El bastón brotó de un hueso que enterró: arriba cuelga un copihue que suena como campana.
  Guardián    La armadura es de greda: maceteros en los hombros y en la cabeza, tejas en la falda. El escudo es un girasol y la lanza, el tutor de una enredadera.
  Rastreador  Sale cuando llueve, porque la tierra mojada huele más: impermeable, sombrero y botas de agua. La capa es el mapa de sus huesos y la escopeta termina en una regadera.

En las tres la sigue un abejorro que la confunde con una flor.
pal(rareza, clase) cambia los colores: normal (gastado), superior (los de siempre), epico (amatista y oro) y legendario (carmesí, marfil y oro).
"""
import math, random
import numpy as np
import golden_retriever_hembra as H
from golden_retriever_hembra import *
R0 = copia('golden_retriever_ropa', golden_retriever=G)                                                                 # de él, solo los ayudantes: huella, hoja, pluma, cuentas, falda
huella, hoja, pluma_, cuentas, torso_en, falda, PALMA, DEDOS_H = R0.huella, R0.hoja, R0.pluma_, R0.cuentas, R0.torso_en, R0.falda, R0.PALMA, R0.DEDOS_H

# ------------------------------------------------------------------------------ colores
M0, M1, M2, M3, M4 = c_('#f0cf9c', '#c79560', '#94643a', '#633f25', '#3a2415')                                           # madera clara
L0, L1, L2, L3 = c_('#d79a62', '#a56a41', '#72472b', '#412919')                                                       # cuero
K0, K1, K2, K3 = c_('#fffaf0', '#f6e6c6', '#d3b78a', '#9a7d56')                                                       # lino, hueso y pergamino
V0, V1, V2, V3, V4 = c_('#e2f29a', '#a3cf5e', '#639f49', '#38723f', '#20482d')                                           # hojas
CO0, CO1, CO2, CO3 = c_('#ffb3bd', '#f4567a', '#c62452', '#7c1337')                                                     # copihue
AM0, AM1, AM2, AM3 = c_('#fff0a0', '#ffcf42', '#e8981f', '#a35f12')                                                     # amarillo: girasol, polen, abejorro
ROJO = rgb('#c62452')                                                                                                # la tinta de las cruces
LI0, LI1 = c_('#e2ccff', '#a883e0')                                                                                  # lavanda
def pal(r='superior', clase='chaman'):
    """F: el rosado del vestido; H: las hojas; Q: la greda; E: el esmalte; I: el impermeable; P: el pañuelo y los forros; B: las botas; O: oro y bronce; A: acero."""
    g = globals(); g['RAREZA'] = r; q = lambda n, *h: g.update({n + str(i): x for i, x in enumerate(c_(*h))})
    q('F', *dict(normal=('#eed6cc', '#cfa39c', '#a87b7a', '#7d565c', '#4a323a'), superior=('#ffd9e4', '#ffa3c3', '#f2709f', '#c9467d', '#7a2350'), epico=('#ecd8ff', '#bd92f2', '#8a58cc', '#5e3498', '#341a58'), legendario=('#ffd0bf', '#f27062', '#c62f42', '#8a1c33', '#4c0f20'))[r])
    q('H', *dict(normal=('#c8c08c', '#a09a5c', '#76763f', '#575c34', '#383f25'), superior=('#e2f29a', '#a3cf5e', '#639f49', '#38723f', '#20482d'), epico=('#d8f0b8', '#86c48a', '#4a8f78', '#2c6566', '#1a3f48'), legendario=('#fffbe4', '#fbe7ae', '#ecc668', '#c8902f', '#875a1c'))[r])
    q('NV', *dict(normal=('#d8b79c', '#a87f66'), superior=('#ffc2bd', '#e8727c'), epico=('#ffe08e', '#e8a93c'), legendario=('#ff9a86', '#c62f42'))[r])      # los nervios de la hoja
    q('Q', *dict(normal=('#e6cdb6', '#bd9a80', '#967560', '#6d5344', '#42322a'), superior=('#ffc9a0', '#ee915d', '#cd6c3f', '#994a29', '#5a2a1a'), epico=('#e6cfff', '#b387ea', '#7f50c0', '#56308e', '#311a54'), legendario=('#ffc2a8', '#ee6656', '#bf2c3e', '#861b30', '#4a0f20'))[r])
    q('E', *dict(normal=('#e4dfcf', '#b3ab98', '#857d6d', '#5b5549'), superior=('#cff7ec', '#66cfbd', '#2f9d94', '#1d6b6c'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbe0', '#ffe07a', '#f0ae36', '#a4691c'))[r])
    q('I', *dict(normal=('#ded2a2', '#b6a56c', '#8c7a48', '#655633', '#3f361f'), superior=('#ffe994', '#ffcb45', '#eda322', '#b26d12', '#6b400e'), epico=('#e3c8ff', '#a97fe4', '#7a4cbc', '#532f8a', '#301a55'), legendario=('#ffc4b0', '#ec6153', '#c02f40', '#881d32', '#4c1022'))[r])
    q('P', *dict(normal=('#cfd6da', '#97a4ac', '#69767f', '#465058'), superior=('#c4ecff', '#6ec3f0', '#2f8cca', '#1c5a8c'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffdf2', '#fbeec8', '#e2bf74', '#a87c36'))[r])
    q('B', *dict(normal=('#a8b09a', '#7a846e', '#575f4e', '#383e33'), superior=('#a6e0b0', '#4fae78', '#2c7a55', '#194c37'), epico=('#8fa6f0', '#4f66c4', '#334490', '#1f2a5c'), legendario=('#ffe9b0', '#e8b850', '#b07a24', '#6c4614'))[r])
    q('O', *dict(normal=('#d2bb95', '#a88a5e', '#7a6040', '#4d3b27'), superior=('#fff2ae', '#ffd05a', '#dc982e', '#8b571a'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbd6', '#ffdf6e', '#f2ad32', '#a8681c'))[r])
    q('A', *dict(normal=('#c9ccd2', '#8f949e', '#676c78', '#474b56', '#2c2f38'), superior=('#f2fbf4', '#bcd6cc', '#86a8a0', '#567670', '#2f4744'), epico=('#f3e6ff', '#c9a4f4', '#9468cc', '#643f98', '#3a2160'), legendario=('#ffffff', '#f6ecd4', '#ddc79c', '#ae9263', '#6f5838'))[r])
    q('CO', *dict(normal=('#f2c8c6', '#d08c94', '#a35e6a', '#683a46'), superior=('#ffb3bd', '#f4567a', '#c62452', '#7c1337'), epico=('#f0d8ff', '#b980f2', '#7f40ce', '#4a2280'), legendario=('#ffffff', '#fff4de', '#f0d9a4', '#b8924e'))[r])      # el copihue: el blanco es el más raro, también en la vida real
    q('GS', *dict(normal=('#e6d49a', '#c4a860', '#94783c'), superior=('#fff0a0', '#ffcf42', '#e8981f'), epico=('#f2d6ff', '#c48af4', '#8f52d0'), legendario=('#ffe27a', '#f47a36', '#c23a26'))[r])                                                # los pétalos del girasol
    g['GEMA'] = dict(normal='Gema', superior='Gema', epico='GemaE', legendario='Sol')[r]; R0.pal(r, 'chaman')
pal()
def materiales_ropa(m): R0.materiales_ropa(m); m.material('Tinta', (.60, .60, .60), rug=.9); m.material('Ala', (.62, .66, .70), emis=(.12, .15, .18), fuerza=.7, rug=.3)
def oro(u, k, c, n): return mz(O2, O1, min(1, max(0, .55 + .6*n[1])))
sube = lambda n, a=.45, y=.45, z=.20: min(1, max(0, a + y*n[1] + z*n[2]))
greda = lambda n, a=.46: mz(Q3, Q1, sube(n, a, .45, .16))
def greda_ch(base=.46, canto=.010): return lambda u, v, p, n, d: Q0 if d < canto else greda(n, base)
esmalte = lambda u, k, c, n: mz(E2, E0, sube(n, .40, .5, .1))
ESC_T = (math.radians(1)*.25, 1.0)
fr_ = lambda g, w: abs(((g + 180) % 360) - 180) < w

# ------------------------------------------------------------------------------ flores, huesos y un abejorro
def petalo(m, c, d, n, L, w, c0, c1, dobla=0.0, forma=((0, .22), (.20, .62), (.48, .98), (.70, 1.0), (.88, .72), (1, .22)), g=.007): hoja(m, c, d, n, L, w, c0, c1, dobla=dobla, mat='Tela', nervio=False, pliegue=.16, forma=forma)
def flor(m, c, n, r, np_=5, c0=None, c1=None, cen=None, capas=1, abre=.30, giro_=0.0, k_cen=.24, w=None):
    """Una flor abierta que mira hacia n."""
    n = uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else Z); c = np.asarray(c, float); c0 = F2 if c0 is None else c0; c1 = F0 if c1 is None else c1
    for q in range(capas):
        rr = r*(1 - .30*q); ab = abre + .45*q
        for i in range(np_): a = 2*math.pi*(i + .5*q)/np_ + giro_; e = S*math.cos(a) + N*math.sin(a); petalo(m, c + n*.004*q + e*r*.06, uni(e + n*ab), n, rr, (w or 2.1/np_)*rr*1.12, mz(c0, c1, .16*q), c1, dobla=-.16)
    m.gema(c + n*r*.10, n, r*k_cen, r*.20, AM1 if cen is None else cen, 'Pelo', n=8, h2=r*.05); [m.gema(c + n*r*.19 + (S*math.cos(a) + N*math.sin(a))*r*k_cen*.62, n, r*.045, r*.05, AM2, 'Pelo', n=5) for a in np.linspace(0, 2*math.pi, 7)[:-1]]
def margarita(m, c, n, r, np_=11): flor(m, c, n, r, np_, K1, K0, AM1, 1, .16, k_cen=.34, w=.30)
def rosa(m, c, n, r, c0=None, c1=None):
    """Llena, de pétalos apretados: la grande de la corona."""
    c0 = F3 if c0 is None else c0; c1 = F1 if c1 is None else c1; n = uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else Z); c = np.asarray(c, float)
    for q, (k, rr, ab, ww) in enumerate(((8, 1.0, .20, .44), (7, .84, .55, .44), (6, .66, 1.05, .46), (5, .46, 1.9, .50), (3, .30, 3.2, .62))):
        for i in range(k): a = 2*math.pi*(i + .5*(q % 2))/k + q*.4; e = S*math.cos(a) + N*math.sin(a); petalo(m, c + n*r*.05*q + e*r*.05, uni(e + n*ab), n if ab < 1 else uni(n - e*.6), r*rr, r*ww*(.9 - .1*q), mz(c0, c1, .18*q), mz(c1, F0, .18*q), dobla=-.10 + .12*q)
def copihue(m, p, d, L=.20, w=.055, abre=1.0, gema=False, pecas=True, caliz=True, giro_=0.0, vuelo=1.0):
    """La flor de Chile, que cuelga como campana: tres pétalos por fuera y tres por dentro, con sus pecas blancas."""
    p = np.asarray(p, float); d = uni(d); S, N = marco(d, Z if abs(d[2]) < .9 else X); R = lambda t: w*float(np.interp(t, (0, .06, .22, .50, .78, .92, 1.0), (.22, .62, .88, .98, 1.02, 1.02 + .22*vuelo, 1.02 + .55*vuelo)))
    for capa in (1, 0):
        for i in range(3):
            a0 = 2*math.pi*(i + .5*capa)/3 + giro_; me = lambda t: math.radians(64)*(float(np.interp(t, (0, .15, .55, .78, .92, 1), (.92, 1.0, 1.0, .80, .46, .06)))); k = -.006 if capa else .004
            f = superficie(lambda x, t, a0=a0, me=me, k=k: p + d*L*t*(1 - .02*capa) + (S*math.cos(a0 + x*me(t)) + N*math.sin(a0 + x*me(t)))*(R(t) + k), lambda x, t: p + d*L*t); pano(m, f, np.linspace(-1, 1, 7), (0, .06, .20, .40, .60, .78, .90, 1), .0045, lambda u, v, c, n, capa=capa: mz(mz(CO3, CO1, min(1, .30 + .9*u)), CO0, max(0, u - .72)*2.2) if not capa else mz(CO3, CO2, min(1, .3 + .8*u)), 'Petalo', jit=.03)
            if pecas and not capa:
                for x, t in ((-.45, .42), (.30, .52), (-.10, .66), (.50, .74), (-.52, .70), (.05, .34)): q, n = f(x, t); m.gema(q + n*.004, n, w*.075, .0025, K0, 'Tela', n=5, jit_p=0)
    if caliz: m.loft([ovalo(p + d*L*t, S, N, w*r, w*r, n=8, fase=.5) for t, r in ((-.10, .16), (-.02, .56), (.05, .74), (.10, .70))], V3, 'Tela', jit=.05)
    if gema: m.gema(p + d*L*.80, d, w*.62, w*.80, V(1, 1, 1), GEMA, n=8); m.tubo([p + d*L*.1, p + d*L*.62], [w*.08]*2, O2, 'Metal', n=5)
    else: [m.tubo([p + d*L*.3 + (S*math.cos(a) + N*math.sin(a))*w*.2, p + d*L*1.04 + (S*math.cos(a) + N*math.sin(a))*w*.30], [w*.05, w*.09], AM1, 'Tela', n=5) for a in (0, 2.1, 4.2)]
def hueso(m, c, e, l, L=.24, r=.030, col=(None, None), mat='Piel'):
    """Un hueso de los de siempre: para enterrar."""
    e, l = uni(e), uni(l); l = uni(l - e*np.dot(l, e)); c = np.asarray(c, float); n = np.cross(e, l); a, b = (K1 if col[0] is None else col[0]), (K0 if col[1] is None else col[1]); co = lambda u, k, cc, nn: mz(a, b, sube(nn, .5, .5, .1))
    m.loft([ovalo(c + e*L*t, l, n, r*k, r*k*.92, n=10, fase=.5) for t, k in ((-.40, 1.05), (-.28, .82), (0, .74), (.28, .82), (.40, 1.05))], co, mat, jit=.03)
    for s in (1, -1): [bola(m, c + e*s*L*.42 + l*q*r*.86, (r*1.12, r*1.18, r*1.02), co, mat, n=10, eje=e, jit=.03) for q in (1, -1)]
def ramita(m, P, r0, r1, col=(None, None), hojas=0, L=.09, w=.032, az=None, lado=None):
    """Un tallo verde con sus hojas a los lados."""
    P = [np.asarray(q, float) for q in P]; cl = [(i/(len(P) - 1), q) for i, q in enumerate(P)]; a, b = (V3 if col[0] is None else col[0]), (V1 if col[1] is None else col[1]); K = max(6, len(P)*3); X_ = [curva(cl, i/K) for i in range(K + 1)]; m.tubo(X_, [mz(r0, r1, i/K) for i in range(K + 1)], lambda u, k, c, n: mz(a, b, sube(n, .35, .4, .2)), 'Tela', n=6, jit=.05); az = az or random.Random(4)
    for i in range(hojas): u = (i + .6)/hojas; p = curva(cl, u); d = uni(curva(cl, min(1, u + .04)) - curva(cl, max(0, u - .04))); s = lado if lado is not None else uni(np.cross(d, Z if abs(d[2]) < .8 else X)); s = s*(1 if i % 2 else -1); hoja(m, p, uni(s*1.0 + d*.7 + V(0, az.uniform(-.1, .2), 0)), uni(np.cross(d, s)*(1 if i % 2 else -1) + V(0, .3, .5)), L*az.uniform(.8, 1.15), w, H3, H1 if i % 3 else H0, dobla=-.15)
def abejorro(m, c, d, up=Y, k=1.0, alas=.5, pz='Abejorro', madre=None):
    """El moscardón chileno: dorado y peludo como ella. Cree que es una flor, y ella no lo ha corregido."""
    c = np.asarray(c, float); d = uni(d); up = uni(np.asarray(up, float) - d*np.dot(up, d)); s = np.cross(up, d); m.pieza(pz, c if madre else (0, 0, 0), madre); az = random.Random(7); q = lambda x, y, z: c + (s*x + up*y + d*z)*k
    bola(m, q(0, 0, -.022), (.054*k, .066*k, .050*k), AM2, n=11, eje=d); bola(m, q(0, .006, .050), (.040*k, .034*k, .038*k), AM2, n=10, eje=d)
    for j, (z, r, n, L, a, b) in enumerate(((.030, .046, 11, .046, AM2, AM0), (.006, .054, 12, .048, AM2, AM1), (-.020, .055, 12, .048, U1, U0), (-.044, .048, 11, .046, AM2, AM1), (-.066, .034, 9, .046, AM3, AM0))):
        for i in range(n): t = 2*math.pi*(i + .5*(j % 2))/n; e = s*math.cos(t) + up*math.sin(t)*.94; m.mechon(q(0, 0, z) + e*r*k*.92, uni(e*.42 - d*.95), L*k*az.uniform(.80, 1.05), .023*k, .010*k, a, b, arriba=e, dobla=-e*.016*k, quilla=.6, perfil=CORTO)
    for i in range(10): t = 2*math.pi*i/10; e = s*math.cos(t) + up*math.sin(t); m.mechon(q(0, .006, .052) + e*.034*k, uni(e*.9 - d*.45), .026*k, .012*k, .007*k, AM2, AM0, arriba=e, quilla=.6, perfil=CORTO)
    for x in (1, -1):
        n = uni(d*.8 + s*x*.6 + up*.18); m.gema(q(x*.021, .014, .078), n, .0150*k, .010*k, U2, 'Pelo', n=10); m.gema(q(x*.018, .021, .089), n, .0050*k, .004*k, V(1, 1, 1), 'Brillo', n=6); m.gema(q(x*.031, .000, .077), n, .0075*k, .004*k, H.RUBOR, 'Pelo', n=7)
        m.tubo([q(x*.014, .034, .070), q(x*.022, .062, .084), q(x*.032, .076, .104)], [.0036*k, .0030*k, .0026*k], U2, 'Pelo', n=5); m.gema(q(x*.033, .078, .107), up, .0060*k, .0060*k, U2, 'Pelo', n=6)
        for L, ab, z, w in ((.105, .55 + alas*.5, .006, .034), (.072, .18 + alas*.4, -.016, .026)): e = uni(s*x*1.0 + up*ab - d*.42); m.mechon(q(x*.020, .044, z), e, L*k, w*k, .0035*k, C0, V(1, 1, 1), arriba=uni(up - d*.6), quilla=.5, perfil=((0, .18), (.30, .70), (.66, 1.0), (.90, .72), (1, .20)), mat='Ala', jit=.02)
        for z in (.022, .002, -.018): m.tubo([q(x*.034, -.034, z), q(x*.050, -.056, z + .006), q(x*.044, -.072, z + .010)], [.0048*k, .0042*k, .0034*k], U2, 'Pelo', n=5)
    m.tubo([q(-.010, -.006, .087), q(0, -.011, .089), q(.010, -.006, .087)], [.0022*k]*3, U2, 'Pelo', n=4)
def emblema(m, f, u0, v0, r, esc=(1, 1), alza=0.0, col=None, cen=None, mat='Metal', alto=.012, np_=8):
    """El de ella: una flor de ocho pétalos con la huella al medio."""
    c1 = col or (lambda i, j, c, n: mz(O2, O0, sube(n, .45, .5, 0))); q = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in P]
    for k in range(np_): a = 2*math.pi*k/np_ + math.pi/np_; ca, sa = math.cos(a), math.sin(a); relieve(m, f, q([(ca*x - sa*y, sa*x + ca*y) for x, y in ((.44, -.10), (.62, -.24), (.84, -.22), (.99, -.08), (.99, .08), (.84, .22), (.62, .24), (.44, .10))]), [(0, 0), (.35, alto)], c1, mat, alza, esc=esc)
    ce = cen if cen is not None else O3; relieve(m, f, q([(math.cos(t)*.52, math.sin(t)*.52) for t in np.linspace(0, 2*math.pi, 19)[:-1]]), [(0, 0), (.10, alto), (.18, alto*.45)], lambda i, j, c, n: c1(i, j, c, n) if i < 1 else ce, mat, alza, esc=esc); huella(m, f, u0, v0 - .02*r/esc[1], r*.36, c1, esc, alza + alto*.45, mat, alto*.9)

# ============================================================================== CHAMÁN
def en_falda(S):
    """La superficie de una falda ya hecha: f(grados, t, k), con t de 0 en la cintura a 1 en el ruedo (y un poco más allá)."""
    A = np.array(S); F_, n, _ = A.shape
    def p(g, t, k=0.0):
        i = min(F_ - 1.001, max(0, t*(F_ - 1))); a = int(i); u = i - a + max(0, t*(F_ - 1) - i); j = (g % 360)/360*n; b = int(j) % n; v = j - int(j); q = lambda r: mz(A[r, b], A[r, (b + 1) % n], v); x = mz(q(a), q(a + 1), u); c = mz(A[a].mean(0), A[a + 1].mean(0), min(1, u)); e = uni((x - c)*V(1, 0, 1)); return x + e*k
    p.centro = lambda t: A[min(F_ - 1, max(0, int(t*(F_ - 1))))].mean(0); return p
def vestido(m, E, d):
    """Un copihue dado vuelta: seis pétalos largos por fuera, seis por dentro y la enagua crema debajo."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); f = torso_en(E); ro = lambda n, a=0.0: mz(F3, F1, sube(n, .46 + a)); cr = lambda n: mz(K2, K0, sube(n, .55))
    R0.tunica(m, E, .834, 1.318, .024, lambda y, g, n: cr(n) if fr_(g, 13 + 10*max(0, (y - 1.05)/.25)) else ro(n), amp=.006, pliegues=10); sp = superficie(lambda g, y: f(g, y, .031), lambda g, y: f(g, y, -.2))
    for y in (.900, .960, 1.020, 1.080, 1.140): [ribete(m, sp, [(sg*13, y - .022), (0, y), (-sg*13, y + .022)], .0068, F2, 'Tela', n=5, alza=.003) for sg in (1, -1)]
    for y in (.878, .938, .998, 1.058, 1.118, 1.162): [m.gema(*(lambda q: (q[0] + q[1]*.004, q[1]))(sp(sg*13.5, y)), .0088, .005, O1, 'Metal', n=7) for sg in (1, -1)]
    P = [f(g, 1.312 - .070*max(0, math.cos(math.radians(g)))**2, .034) for g in np.linspace(0, 360, 49)]; m.tubo(P, [.0165]*49, lambda u, k, c, n: cr(n), 'Tela', n=6, tapas=(False, False))      # el escote, con un vuelito
    for i in range(24): g = 360*i/24; q = f(g, 1.300 - .070*max(0, math.cos(math.radians(g)))**2, .036); o = uni((q - f(g, 1.30, -.1))*V(1, 0, 1)); petalo(m, q, uni(o*.9 - Y*.5), uni(o*.5 + Y), .062, .032, K1, K0, dobla=-.2)
    S = falda(m, E, .862, .440, .012, .205, lambda u, g, n: F1 if u > .93 else cr(n), pz='Enagua', viento=vi*V(1, 0, 1), puntas=.018, npuntas=20, amp=.030, pliegues=14); fa = en_falda(S); m.pieza('Petalos', (0, 0, 0)); az = random.Random(3)
    for capa, (g0, L, k0, w0, c0, c1, c2) in enumerate(((30, 1.00, .014, 30, CO3, CO2, F3), (0, 1.16, .034, 33, F3, F2, F0))):
        for i in range(6):
            gi = g0 + 60*i; me = lambda t: w0*float(np.interp(t, (0, .16, .40, .62, .80, .92, 1), (.96, 1.0, .97, .82, .54, .28, .03))); sq = lambda t: (max(0, t - .60)/.40)**2
            p = lambda x, t, gi=gi, me=me, k0=k0, L=L, capa=capa: fa(gi + x*me(t), t*L, k0*(.30 + .70*min(1, t*2.5)) + .034*(1 - x*x)*math.sin(math.pi*min(1, t*1.1)) + (.120 if capa else .050)*sq(t)) + Y*(.075 if capa else .020)*sq(t)**1.6 + vi*V(1, 0, 1)*t*t*.18
            s = superficie(p, lambda x, t, gi=gi: fa(gi, min(1, t), -.2)); pano(m, s, np.linspace(-1, 1, 9), (0, .10, .24, .40, .54, .66, .77, .87, .95, 1), .012, lambda u, v, c, n, c0=c0, c1=c1, c2=c2: mz(mz(c0, c1, min(1, .15 + 1.5*u)), c2, min(1, max(0, 1.05*u*u - .10 + .30*n[1] + .30*(abs(v - .5) > .40)))), 'Tela', jit=.03)
            if capa:
                ribete(m, s, [(0, t) for t in np.linspace(.06, .90, 14)], .0062, F3, 'Tela', n=5, alza=.013, r2=.0022)
                for x, t in ((-.44, .34), (.40, .30), (-.24, .46), (.46, .50), (-.58, .56), (.20, .60), (-.30, .66), (.50, .70), (-.55, .76), (.24, .80), (-.22, .85), (.62, .38), (-.70, .42)): q, n = s(x + az.uniform(-.06, .06), t + az.uniform(-.02, .02)); m.gema(q + n*.012, n, .0098*az.uniform(.8, 1.2), .0035, K0, 'Tela', n=6, jit_p=0)
    for l in 'DI': farol(m, E, l)
def bombachos(m):
    """Debajo de la enagua, para saltar y dar vueltas tranquila: crema, con un vuelito y una cinta rosada en cada pierna."""
    co = lambda u, k, c, n: mz(K2, K0, sube(n, .50)); m.en('Cadera'); m.loft([ovalo((0, y, z), X, Z, a + .016, b + .016, c + .016, n=22, p=2.2, fase=.5) for y, z, a, b, c in CADERA[1:]], co, 'Tela', jit=.05)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H_, R_ = (q*V(sg, 1, 1) for q in (INGLE, RODILLA)); d = uni(R_ - H_); L = float(np.linalg.norm(R_ - H_)); m.en('Muslo' + l); m.hueso(H_ - d*.03, H_ + d*L*.80, [(t, H.RM(t*.80) + e, H.RM(t*.80) + e, H.RM(t*.80) + e) for t, e in ((0, .016), (.20, .022), (.50, .034), (.76, .036), (.90, .014), (1.0, .010))], co, 'Tela', n=16, jit=.04)
        s, u_ = marco(d, Z); c = H_ + d*L*.74; r = H.RM(.74) + .014; m.tubo([c + (s*math.cos(a) + u_*math.sin(a))*r for a in np.linspace(0, 2*math.pi, 21)], [.0130]*21, F2, 'Tela', n=6, tapas=(False, False))
        for i in range(18): a = 2*math.pi*i/18; o = s*math.cos(a) + u_*math.sin(a); petalo(m, c + d*.012 + o*(r - .006), uni(d + o*.45), o, .056, .024, K1, K0, dobla=-.15)
def farol(m, E, l, c0=None, c1=None, puno=None):
    """Manga corta y globo."""
    sg = 1 if l == 'D' else -1; H_, C = E.pos['Brazo' + l], E.pos['Antebrazo' + l]; d = uni(C - H_); up = uni(Y - d*np.dot(Y, d)) if abs(d[1]) < .95 else uni(X*sg - d*np.dot(X*sg, d)); s = np.cross(d, up); m.pieza('Manga' + l, (0, 0, 0)); c0 = F3 if c0 is None else c0; c1 = F1 if c1 is None else c1; S = []; n = 24
    for t, r, pl, o in ((-.12, .062, 0, .012), (-.04, .108, .3, .014), (.12, .140, .8, .016), (.32, .146, 1, .010), (.50, .124, 1, .002), (.60, .094, .6, 0)): c = H_ + d*t*.285 + up*o + X*sg*.004; S.append(np.array([c + (s*math.cos(a) + up*math.sin(a))*r*(1 + .055*pl*math.cos(a*8)) for a in (2*math.pi*(k + .5)/n for k in range(n))]))
    m.loft(S, lambda u, k, c, nn: mz(c0, c1, sube(nn, .46)), 'Tela', (True, False), jit=.03); q = lambda t, r: ovalo(H_ + d*t*.285, s, up, r, r, n=18, fase=.5); m.loft([q(.575, .080), q(.59, .101), q(.68, .099), q(.70, .080)], lambda u, k, c, nn: mz(K2, K0, sube(nn, .55)) if puno is None else puno, 'Tela', jit=.03)

LOBULOS = ((0, 1.00), (34, .97), (-34, .97), (66, .96), (-66, .96), (98, .86), (-98, .86), (130, .60), (-130, .60))
def nalca(m, E, d):
    """La capa: una hoja de nalca entera. Con sol es capa; con lluvia, paraguas."""
    f = torso_en(E); vi = np.asarray(d.get('viento', V(0, 0, 0)), float); m.pieza('Capa', (0, 0, 0)); az = random.Random(6)
    def lob(t): return max(math.exp(-((t - a)/13.5)**2)*r for a, r in LOBULOS)
    def p(u, v):
        t = math.degrees(math.atan2(u, v + 1e-6)); rr = math.hypot(u, v); y = 1.322 - .500*v; g = 180 - u*100; yy = max(.88, min(1.330, y)); b = f(g, yy); n = uni((b - f(g, yy, -.05))*V(1, .15, 1)); al = .078 + .150*max(0, v)**1.2 + .045*abs(u)**2 + .034*(lob(t) - .55)*min(1, rr*1.8) + .012*math.sin(t*.55)*rr; hom = .085*math.exp(-((abs(u) - .86)/.30)**2)*math.exp(-((v - .10)/.32)**2)
        return b + n*(al + hom) + Y*(y - yy) + vi*max(0, v)**2*.8 + Y*.030*lob(t)*(rr > .5)*max(0, -v + .2)
    s = superficie(p, lambda u, v: f(180 - u*90, 1.10, -.25)); B = []
    for t in np.arange(-152, 152.1, 4.0):                                                                              # el borde: lóbulos con dientes
        r = .80 + .20*(lob(t) - .42)/.58; r *= float(np.interp(abs(t), (0, 90, 125, 152), (1.0, 1.0, .84, .52)))*(1 + (.030 if int(round((t + 152)/4)) % 2 else -.026)); B.append((r*math.sin(math.radians(t))*1.0, r*math.cos(math.radians(t))*1.0))
    B.append((0, -.10)); dist = lambda u, v: min(abs(((math.degrees(math.atan2(u, v + 1e-9)) - a + 180) % 360) - 180) for a, _ in LOBULOS)
    chapa(m, s, B, du=.085, dv=.085, grosor=.014, col=lambda u, v, c, n, dd: mz(mz(H3, H1, min(1, max(0, .16 + .42*n[1] - .26*n[2] + .016*dist(u, v)))), H0, max(0, 1 - dd/.05)*.50), dentro=H4, mat='Tela', esc=(.55, .50), jit=.05)
    for a, r in LOBULOS:                                                                                               # los nervios, rosados como los de verdad
        e = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); L_ = [(e[0]*q, e[1]*q) for q in np.linspace(.02, r*.93, 12)]; ribete(m, s, L_, .0170, lambda *z: NV1, 'Tela', n=6, alza=.002, r2=.0050)
        for j, q in enumerate((.36, .54, .70)):
            for sg in (1, -1): b = math.radians(a + sg*42); o = V(e[0]*q*r, e[1]*q*r, 0); ribete(m, s, [(o[0] + math.sin(b)*z*r, o[1] + math.cos(b)*z*r) for z in np.linspace(0, .20 - .035*j, 4)], .0078, lambda *z: NV0, 'Tela', n=5, alza=.002, r2=.0030)
    q = lambda x, y, r, h: m.loft([np.array([(lambda z: z[0] + z[1]*hh)(s(x + math.cos(t)*r*k/.55, y + math.sin(t)*r*k/.50)) for t in np.linspace(0, 2*math.pi, 11)[:-1]]) for k, hh in ((1.0, .002), (.92, h*.55), (.62, h*.90), (.20, h))], lambda *z: V(1, 1, 1)*.92, 'Rocio', (False, True), jit=.02)      # rocío: las gotas dibujan una huella
    q(0, .50, .050, .026); [q(x, y, .024, .018) for x, y in ((-.135, .40), (-.050, .315), (.050, .315), (.135, .40))]; [q(x, y, r, .012) for x, y, r in ((.42, .52, .015), (-.36, .62, .013), (.20, .78, .012), (-.60, .22, .014), (.66, .10, .011))]
    # se la amarra al cuello con un cordón y dos copihues
    m.pieza('Broche', (0, 0, 0)); a = [E.mundo('Pecho', V(x, y, z)) for x, y, z in ((.250, 1.290, .02), (.190, 1.262, .150), (.060, 1.225, .235), (0, 1.215, .250), (-.060, 1.225, .235), (-.190, 1.262, .150), (-.250, 1.290, .02))]; cuerda(m, [curva([(i/6, q_) for i, q_ in enumerate(a)], u) for u in np.linspace(0, 1, 13)], .0125, V1, V3)
    c = E.mundo('Pecho', V(0, 1.212, .266)); n = E.giro('Pecho', V(0, .1, 1)); [hoja(m, c, uni(V(x, y, .15)), n, .100, .034, H3, H0, dobla=-.2) for x, y in ((1, .35), (-1, .35), (.8, -.35), (-.8, -.35))]; [copihue(m, c + V(x, -.012, .020), uni(V(x*3.5, -1, .20)), .125, .036, pecas=True, giro_=x*9) for x in (.032, -.032)]; m.gema(c + n*.016, n, .030, .020, V(1, 1, 1), GEMA, n=9); aro(m, c + n*.010, n, .032, .0080, O1, n=16, n2=6)

def corona(m):
    """Una corona de flores de verdad: la rosa grande a su izquierda y dos copihues que le cuelgan junto a la otra oreja."""
    m.pieza('Casco', h_(0, .22, 0), 'Cabeza'); an = np.linspace(0, 2*math.pi, 41); P = []
    for a in an: q = m.pegar(['Cabeza', 'Copete'], [h_(math.sin(a)*1.0, .196 + .040*math.cos(a), math.cos(a)*1.0 - .02)], [V(-math.sin(a), 0, -math.cos(a))])[0]; P.append((q[0] + q[1]*.010) if q else P[-1])
    P = [mz(p, (P[i - 1] + P[(i + 1) % 40])/2, .6) for i, p in enumerate(P[:-1])]; P.append(P[0]); ce = lambda p: h_(0, p[1] - HC[1], -.02)
    for k, r, f0 in ((0, .0150, 0), (1, .0125, 3.1)): m.tubo([p + uni(p - ce(p))*.013*math.cos(i*1.3 + f0) + Y*.015*math.sin(i*1.3 + f0) for i, p in enumerate(P)], [r]*41, lambda u, kk, c, n, k=k: mz(V3 if k else M3, V1 if k else M1, sube(n, .45, .5, 0)), 'Cuero', n=6, tapas=(False, False), jit=.06)
    en = lambda g: P[int(round((g % 360)/360*40)) % 40]; az = random.Random(12); fu = lambda g: uni((en(g) - ce(en(g)))*V(1, 0, 1))
    for i, g in enumerate(range(-180, 180, 15)):                                                                        # hojas
        p = en(g); d = fu(g); hoja(m, p + d*.010, uni(np.cross(Y, d)*(1 if i % 2 else -1)*.75 + V(0, .55 if i % 2 else -.10, 0) + d*.55), uni(d + Y*.5), az.uniform(.085, .115), .034, H3, (H1, H0, H2)[i % 3], dobla=-.14)
    n = lambda g, y=.35: uni(fu(g) + Y*y); rosa(m, en(46) + n(46)*.040 + Y*.020, n(46, .55), .122)
    for g, t, r in ((20, 'm', .062), (76, 'm', .058), (2, 'f', .048), (-20, 'm', .056), (-42, 'f', .056), (100, 'f', .050), (124, 'm', .054), (150, 'f', .052), (178, 'm', .058), (-154, 'f', .052), (-128, 'm', .054), (-104, 'f', .050)):
        c = en(g) + n(g)*.026 + Y*.010; margarita(m, c, n(g), r) if t == 'm' else flor(m, c, n(g), r, 5, F2, F0, capas=1)
    m.gema(en(-2) + n(-2)*.036 + Y*.030, n(-2), .027, .020, V(1, 1, 1), GEMA, n=8); aro(m, en(-2) + n(-2)*.030 + Y*.030, n(-2), .029, .0070, O1, n=14, n2=6)
    g = -72; p = en(g) + n(g)*.026
    for dx, L, k in ((-.012, .070, 1.0), (.020, .150, .84)): q = p + V(dx*.4 - .012, 0, dx*1.6); e = q + V(-.030, -L, .012); m.tubo([q, mz(q, e, .5) + V(-.012, .006, 0), e], [.0060]*3, V3, 'Tela', n=5); copihue(m, e, V(-.10, -1, .04), .140*k, .038*k)
def abejorro_en_flor(m): p = m.pegar(['Casco'], [h_(.235, .75, .235)], [V(0, -1, 0)])[0]; abejorro(m, (p[0] if p else h_(.24, .36, .20)) + Y*.050, V(-.35, .05, 1), Y, 1.0, madre='Cabeza')

def palita(m, a, d, s, k=1.0):
    """La palita con la que entierra. Lleva las marcas de tanto uso."""
    c = a - Y*.05*k + d*.030*k; m.loft([ovalo(c - Y*y*k, s, d, w*k, t*k, n=10, p=2.4, fase=.5) for y, w, t in ((-.085, .012, .012), (-.075, .021, .021), (-.020, .018, .018), (.030, .021, .021), (.042, .014, .014))], lambda u, kk, cc, n: mz(CO2, CO1, sube(n)) if .15 < u < .9 else O1, 'Cuero', jit=.04); m.tubo([c - Y*.040*k, c - Y*.085*k + d*.008*k], [.0095*k]*2, A2, 'Metal', n=6)
    f = superficie(lambda x, y: c + s*x - Y*(.080*k + y) + d*(.010*k + .9*x*x/k - .25*y*y/k), lambda x, y: c - d); chapa(m, f, linea([(-.040*k, .006*k), (0, 0), (.040*k, .006*k), (.048*k, .055*k), (.040*k, .105*k), (0, .150*k, 1), (-.040*k, .105*k), (-.048*k, .055*k)], cerrada=True, n=3), du=.022*k, dv=.026*k, grosor=.007, col=lambda u, v, p, n, dd: A0 if dd < .005 else mz(mz(A3, A1, sube(n)), H.T_1, max(0, v/k - .085)*9), mat='Metal')
def semillas(m, a, d, s, k=1.0):
    """La bolsa de semillas. Una no aguantó y ya brotó."""
    c = a - Y*.085*k + d*.052*k; m.loft([ovalo(c + Y*y*k, s, d, w*k, t*k, n=14, p=2.4, fase=.5) for y, w, t in ((-.112, .040, .030), (-.100, .084, .062), (-.055, .108, .082), (-.005, .102, .078), (.045, .070, .052), (.062, .058, .044), (.088, .084, .064))], lambda u, kk, cc, n: mz(K2, K0, sube(n)), 'Tela', jit=.05); P = [c + (s*math.cos(t)*.062 + d*math.sin(t)*.047 + Y*.054)*k for t in np.linspace(0, 2*math.pi, 17)]; cuerda(m, P, .0095*k, CO1, CO2)
    f = superficie(lambda x, y: c + s*x + Y*y + d*(.083*k - 3.5*x*x/k - 3.0*(y + .03*k)**2/k), lambda x, y: c); huella(m, f, 0, -.036*k, .038*k, F2, mat='Tela', alto=.006)
    o = c + Y*.086*k; bola(m, o - Y*.004, (.070*k, .016*k, .052*k), H.T_2, 'Pelo', n=11, jit=.08); ramita(m, [o, o + Y*.050*k + s*.012*k, o + Y*.100*k - s*.004*k], .0085*k, .0060*k); t = o + Y*.098*k - s*.004*k; [hoja(m, t, uni(s*x + Y*.75 + d*.15), uni(Y*.6 - s*x*.6 + d*.5), .088*k, .034*k, V2, V0, dobla=-.25) for x in (1, -1)]
    [m.gema(o + (s*x + d*z)*k + Y*.014*k, Y, .011*k, .008*k, (AM1, M1, CO1)[i % 3], 'Piel', n=6) for i, (x, z) in enumerate(((.040, .015), (-.042, .010), (.018, .034), (-.020, -.028), (.034, -.022)))]
def cinto(m, col=(None, None), hebilla=True):
    m.pieza('Cinto', (0, .840, -.005), 'Cadera'); c0, c1 = (V1 if col[0] is None else col[0]), (V3 if col[1] is None else col[1])
    for y, k in ((.846, .058), (.818, .062)): cuerda(m, [P_C(g, y, k) for g in np.linspace(0, 360, 41)], .0190, c0, c1, n=6)
    if hebilla: a = P_C(0, .832, .080); q = superficie(lambda x, y: a + X*x + Y*y - Z*(x*x + y*y)*.5, lambda x, y: a - Z); disco(m, a, Z, .070, .015, O2, n=16, col_canto=O1); emblema(m, q, 0, 0, .066, alza=.013, alto=.008, cen=O3)
def cinto_chaman(m):
    cinto(m)
    for g, fn, k, r in ((50, semillas, 1.22, .100), (-46, palita, 1.30, .175)): d = polar(g); a = P_C(g, .842, r); fn(m, a, d, uni(np.cross(Y, d)), k); r > .15 and cuerda(m, [P_C(g, .842, .062), a + Y*.022, a - Y*.030], .0100, L1, L2)
    g = -112; d = polar(g); s = uni(np.cross(Y, d)); a = P_C(g, .760, .165); hueso(m, a, uni(Y*.92 + s*.35), s, .235, .030); cuerda(m, [P_C(g, .842, .066), a + d*.02 + Y*.05, a + d*.034], .0085, CO1, CO2)      # el hueso de hoy, que todavía no entierra
    [petalo(m, a + d*.036, uni(s*x + Y*y), d, .052, .024, CO2, CO1) for x, y in ((1, .5), (-1, .5), (.6, -.9), (-.6, -.9))]
def tobillera(m, sg):
    """Descalza: las plantas le gusta sentirlas. En los tobillos, una enredadera con florcitas."""
    l = 'D' if sg > 0 else 'I'; R_, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R_); S, N = marco(e, V(0, .1, 1)); m.en('Canilla' + l); f = lambda a, t, k: mz(R_, K, t) + (S*math.cos(a) + N*math.sin(a))*(H.RC(t) + k)
    for t0, t1, f0 in ((.42, .92, 0), (.92, .42, 1.5)): P = [f(a + f0, mz(t0, t1, i/36), .052) for i, a in enumerate(np.linspace(0, 4*math.pi, 37))]; m.tubo(P, [.0095]*37, lambda u, k, c, n: mz(V3, V1, sube(n)), 'Tela', n=6, jit=.05)
    for i in range(9): a = i*2.4; t = .46 + .05*i; p = f(a, t, .058); o = uni(p - mz(R_, K, t)); (margarita(m, p + o*.010, o, .036) if i % 3 == 0 else flor(m, p + o*.010, o, .032, 5, F2, F0) if i % 3 == 1 else hoja(m, p, uni(np.cross(e, o) - e*.3 + o*.4), o, .070, .026, H3, H0, dobla=-.2))
def pulseras(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); S, N = marco(e, V(sg, .35, -.35)); m.en('Antebrazo' + l); f = lambda a, t, k: mz(C, W, t) + (S*math.cos(a) + N*math.sin(a))*(H.RA(t) + k)
    if sg > 0:
        m.tubo([f(a, .60 + .20*i/30, .030) for i, a in enumerate(np.linspace(0, 4*math.pi, 31))], [.0085]*31, lambda u, k, c, n: mz(V3, V1, sube(n)), 'Tela', n=6, jit=.05)
        for i, a in enumerate(np.linspace(0, 2*math.pi, 6)[:-1]): p = f(a, .70, .036); o = uni(p - mz(C, W, .70)); (margarita if i % 2 else lambda *z: flor(*z, 5, F2, F0))(m, p + o*.008, o, .033)
    else:
        for t, r, cols in ((.82, .0140, (CO1, CO1, O1)), (.71, .0120, (V1, K0, V2)), (.62, .0130, (CO2, CO1))): cuentas(m, [f(a, t, .024) for a in np.linspace(0, 2*math.pi, 21)], r, cols)

def cayado(m, Q, a, d, largo=(.86, 1.10), k=1.0, suena=0.0):
    """El bastón. Abajo, el hueso que enterró; de ahí brotó la rama, que arriba se dobla y sostiene el copihue de la piedra verde. Cuando suena, lo que está bajo tierra despierta."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + d*z)*k + a*y*k; m.pieza('Baston', (0, 0, 0)); az = random.Random(5); y0, y1, r_ = -largo[0], largo[1] - .165, .150; co = lambda u, kk, c, n: mz(M3, M0, min(1, max(0, .42 + .30*n[1] + .18*(kk % 2) + .16*float(np.dot(n, d)))))
    fr = lambda y: min(1, abs(y)/.20); ce = lambda y: ((.020*math.sin(y*4.6 + .6) + .010*math.sin(y*10))*fr(y), y, .016*math.cos(y*4)*fr(y)); L = [ce(y) for y in np.linspace(y0 + .20, y1, 15)]; x1, _, z1 = L[-1]
    arc = [(x1 - r_ + r_*math.cos(p)*(1 - .10*math.sin(p)), y1 + r_*1.08*math.sin(p), z1 + .012*math.sin(p*2)) for p in np.linspace(.22, 4.05, 15)]; arc = [(x*(1 if i < 12 else 1) + (.0 if i < 11 else .020*(i - 10)), y + (.0 if i < 11 else .012*(i - 10)), z) for i, (x, y, z) in enumerate(arc)]; T = L + arc; n = len(T); m.tubo([q(*p) for p in T], [k*float(np.interp(i/(n - 1), (0, .10, .5, .72, 1), (.040, .031, .030, .027, .010))) for i in range(n)], co, 'Cuero', n=8, arriba=d, jit=.06)
    c = q(0, y0 + .150); hueso(m, c, a, s, .300*k, .040*k)                                                              # el hueso, y las raíces que lo abrazan
    for i in range(6): t = 2*math.pi*i/6 + .3; e = s*math.cos(t) + d*math.sin(t); P = [q(0, y0 + .270) + e*.024*k, q(0, y0 + .220) + e*.046*k, q(0, y0 + .165) + e*(.040 + .006*(i % 2))*k + np.cross(a, e)*.014*k, q(0, y0 + .105 - .02*(i % 3)) + e*.040*k + np.cross(a, e)*.030*k]; m.tubo(P, [.0150*k, .0120*k, .0090*k, .0030*k], co, 'Cuero', n=5, jit=.07)
    for i, y in enumerate(np.arange(-.085, .10, .030)): m.loft([ovalo(q(0, y + dy), s, d, r*k, r*k, n=9, fase=.5) for dy, r in ((-.017, .032), (-.010, .038), (.010, .038), (.017, .032))], F2 if i % 2 else F3, 'Tela', jit=.05)
    for y, sg_, L_ in ((.24, 1, .105), (.36, -1, .12), (.52, 1, .115), (.66, -1, .10), (-.30, 1, .09), (-.46, -1, .10)): p = q(*ce(y)); o = uni(s*sg_ + d*.5); hoja(m, p + o*.022*k, uni(o + a*.7), uni(a*.5 + d*.8 - o*.3), L_*k, .036*k, H3, H0 if sg_ > 0 else H1, dobla=-.18)
    for i in (17, 19, 21, 24): p = q(*T[min(n - 1, i)]); ce_ = q(x1 - r_, y1); o = uni(p - ce_); hoja(m, p + o*.020*k, uni(o*.9 + np.cross(d, o)*.8), uni(d + o*.4), .118*k, .040*k, H3, (H1, H0)[i % 2], dobla=-.2); hoja(m, p + o*.018*k, uni(o*.9 - np.cross(d, o)*.7 + d*.3), uni(d + o*.4), .095*k, .034*k, H3, (H0, H1)[i % 2], dobla=-.2)
    G_ = uni(-Y + s*.30*suena); p = q(*T[-4]); e = p + G_*.045*k; m.tubo([p, e], [.0090*k, .0080*k], V3, 'Tela', n=6); copihue(m, e, G_, .270*k, .086*k, gema=True, giro_=.5, vuelo=1.25)                    # la campana
    for i, L_, kk in ((20, .040, .62), (16, .030, .50)): p = q(*T[i]); e = p - Y*(L_ + .03)*k - s*.01*k + d*.02*k; m.tubo([p, e], [.0070*k]*2, V3, 'Tela', n=5); copihue(m, e, uni(G_ + d*.1), .175*kk*1.25*k, .052*kk*1.25*k, giro_=i)

# ============================================================================== GUARDIÁN
def peto(m):
    """Greda cocida en su propio horno, con el borde esmaltado y las guardas pintadas a mano."""
    f = superficie(lambda g, y: P_T(g, y, .040 + .018*gau(frente(g), 0, 34)*gau(y, 1.16, .15)), lambda g, y: P_T.eje(y)); m.pieza('Peto', (0, 1.080, .010), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=20, fase=.5) for y, z, a, b, c in ((1.262, .010, .240, .188, .198), (1.316, .016, .204, .172, .182), (1.350, .022, .184, .162, .174))], lambda u, k, c, n: mz(K2, K0, sube(n)), 'Tela', jit=.04)
    fr = [(0, .930), (40, .940), (76, .966, 1), (88, 1.060), (80, 1.150), (60, 1.244, 1), (30, 1.272), (0, 1.262)]
    for c0 in (0, 180):
        B = [(c0 + g, y) for g, y in linea(espejado(fr), cerrada=True, n=4)]; chapa(m, f, B, du=8, dv=.042, grosor=.026, col=greda_ch(.47), esc=ESC_T); ribete(m, f, B, .0150, esmalte, cerrada=True, alza=.004, paso=.05, esc=ESC_T)
        ribete(m, f, [(c0 + g, .992 + .015*(1 if i % 2 else -1)) for i, g in enumerate(np.linspace(-72, 72, 25))], .0062, lambda *a: K0, alza=.006, esc=ESC_T, n=5); ribete(m, f, [(c0 + g, .964) for g in np.linspace(-68, 68, 19)], .0050, lambda *a: E1, alza=.006, esc=ESC_T, n=5)
    emblema(m, f, 0, 1.126, .108, esc=ESC_T, alza=.007, alto=.013, col=lambda i, j, c, n: mz(K1, K0, sube(n)), cen=E2)
    for sg in (1, -1): [flor(m, *(lambda q: (q[0] + q[1]*.006, q[1]))(f(sg*g, y)), r, 5, E1, E0, AM1, abre=.05) for g, y, r in ((50, 1.180, .030), (62, 1.080, .026))]
    for i, (g, y) in enumerate(((-28, 1.236), (-33, 1.205), (-30, 1.176), (-37, 1.150))): pass
    ribete(m, f, [(-46, 1.250), (-41, 1.215), (-46, 1.185), (-40, 1.155), (-44, 1.128)], .0042, lambda *a: Q4, alza=.002, esc=ESC_T, n=4)                                                       # la grieta de la vez que no falló
def faja(m):
    m.en('Torso'); q = lambda y, r: np.array([P_T(g, y, r) for g in np.linspace(0, 360, 31)[:-1]]); m.loft([q(.860, .020), q(.866, .034), q(.948, .036), q(.956, .020)], lambda u, k, c, n: mz(K2, K0, sube(n)) if k % 4 else mz(CO2, CO1, sube(n)), 'Tela', jit=.05)
def teja(m, p, dn, n, w, L, c0=None, c1=None):
    """Una teja de tejado: media caña que se abre hacia abajo."""
    dn = uni(dn); n = uni(np.asarray(n, float) - dn*np.dot(n, dn)); s = np.cross(dn, n); S = []
    for t, k in ((0, .78), (.06, .84), (.50, .92), (.94, 1.0), (1.0, .97)): o = [(math.cos(a), math.sin(a)) for a in np.linspace(math.pi, 0, 8)]; S.append(np.array([p + dn*L*t + s*x*w*k + n*y*w*.62*k for x, y in o] + [p + dn*L*t + s*x*w*k*.80 + n*(y*w*.62*k*.80) for x, y in o[::-1]]))
    m.loft(S, lambda u, k, c, nn: Q4 if k >= 8 else mz(Q3 if c0 is None else c0, Q1 if c1 is None else c1, sube(nn, .30 + .26*u, .44, .16)), 'Metal', jit=.05, jit_p=.06)
def tejado(m):
    """La falda es un techo: tejas de verdad, para que el golpe resbale como la lluvia."""
    for i, (g, no) in enumerate(((27, 2), (-27, 2), (72, 2), (-72, 2), (116, 2), (-116, 2))):
        d = polar(g); m.pieza(f'Faldon{i}', P_C(g, .812, .040), 'Cadera')
        for fila, (y, L, k) in enumerate(((.690, .165, .128), (.806, .170, .070))):
            for j in range(no): x = (j - (no - 1)/2)*20.5 + (0 if fila else 0); e = polar(g + x); a = P_C(g + x, y, k); teja(m, a, uni(-Y + e*(.30 + .06*fila)), e, .058, L)
    m.pieza('FaldonM', (0, .815, .225), 'Cadera'); f = superficie(lambda x, t: V(x*(.078 + .020*t), .820 - .300*t - .030*max(0, t)**4*(1 - abs(x)), .272 + .105*t - .020*x*x + .008*math.sin(x*5 + t*3)*t), lambda x, t: V(0, .7, 0)); pano(m, f, np.linspace(-1, 1, 9), np.linspace(0, 1, 10), .012, lambda u, v, c, n: E1 if u > .91 or v < .07 or v > .93 else mz(K2, K0, sube(n)), 'Tela')
    g_ = lambda x, t: (lambda q: (q[0] + q[1]*.012, q[1]))(f(x, t)); emblema(m, g_, 0, .42, .058, (.088, .30), .001, lambda *a: F2, F3, 'Tela', .007); [ribete(m, g_, [(x, t0 + .030*(1 if j % 2 else -1)) for j, x in enumerate(np.linspace(-.80, .80, 9))], .0066, lambda *a: E2, 'Tela', alza=.001, n=5) for t0 in (.74, .13)]
def maceta(m, c, P, R_, alto, llena=None, dada=False):
    """Un macetero: P hacia dónde abre la boca. dada=True: boca abajo."""
    P = uni(P); S, N = marco(P, Z); q = lambda h, r: np.array([c + P*h*alto + (S*math.cos(a) + N*math.sin(a))*R_*r for a in np.linspace(0, 2*math.pi, 19)[:-1]]); m.loft([q(-.02, .62), q(0, .70), q(.66, .90), q(.665, 1.02), q(.98, 1.06), q(1.0, 1.0)], lambda u, k, cc, n: (Q0 if u > .95 else mz(Q2, Q1, sube(n)) if u > .60 else greda(n)), 'Metal', (True, False), jit=.04)
    m.loft([q(1.0, 1.0), q(.98, .90), q(.80, .88)], lambda *a: Q4, 'Metal', (False, False), hueco=True); f = superficie(lambda a, h: c + P*h*alto + (S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)))*R_*(.70 + .30*h/1.0), lambda a, h: c + P*h*alto); ribete(m, f, [(a, .36 + .10*(1 if i % 2 else -1)) for i, a in enumerate(np.linspace(0, 360, 29))], R_*.040, lambda *a: K0, alza=R_*.02, n=5)
    if llena: m.loft([q(.80, .90), q(.90, .55), q(.93, .05)], lambda *a: H.T_2, 'Pelo', (False, True), jit=.10)
    return q
def hombreras(m, sg):
    """En un hombro lleva un macetero boca abajo; en el otro, uno con plantas de verdad, que riega todos los días."""
    l = 'D' if sg > 0 else 'I'; H_ = HOMBRO*V(sg, 1, 1); m.pieza('Hombrera' + l, H_, 'Hombro' + l); az = random.Random(3)
    if sg < 0:
        P = uni(V(-.55, 1, 0)); S, N = marco(P, Z); c = H_ + V(-.012, -.020, 0); q = lambda h, r: np.array([c + P*h + (S*math.cos(a) + N*math.sin(a)*1.05)*r for a in np.linspace(0, 2*math.pi, 19)[:-1]]); m.loft([q(-.075, .150), q(-.070, .172), q(-.018, .170), q(-.014, .152), q(.085, .118), q(.100, .100), q(.102, .02)], lambda u, k, cc, n: mz(Q2, Q1, sube(n, .56)) if u < .38 else greda(n), 'Metal', (False, True), jit=.04); m.loft([q(-.020, .146), q(-.075, .150)], lambda *a: Q4, 'Metal', (False, False), hueco=True)
        f = superficie(lambda a, h: c + P*h + (S*math.cos(math.radians(a)) + N*math.sin(math.radians(a))*1.05)*float(np.interp(h, (-.014, .085), (.152, .118))), lambda a, h: c + P*h); ribete(m, f, [(a, .034 + .016*(1 if i % 2 else -1)) for i, a in enumerate(np.linspace(0, 360, 31))], .0066, lambda *a: K0, alza=.004, n=5); ribete(m, f, [(a, .070) for a in np.linspace(0, 360, 25)], .0060, lambda *a: E1, alza=.004, n=5); [ribete(m, lambda a, h: (lambda z: (z[0], z[1]))(superficie(lambda a, h: c + P*h + (S*math.cos(math.radians(a)) + N*math.sin(math.radians(a))*1.05)*.173, lambda a, h: c + P*h)(a, h)), [(a, -.044) for a in np.linspace(0, 360, 25)], .0065, lambda *a: E1, alza=.002, n=5)]
        return
    P = uni(V(.62, 1, .10)); c = H_ + V(.040, -.050, .010); q = maceta(m, c, P, .150, .150, True); o = c + P*.138; S, N = marco(P, Z)
    for i, (x, z, h, t) in enumerate(((-.055, .070, .120, 'm'), (.060, .060, .100, 'm'), (.010, -.020, .165, 'l'), (-.070, -.030, .150, 'l'), (.075, -.035, .140, 'l'), (.035, .095, .070, 'f'), (-.020, .100, .085, 'f'), (.100, .015, .075, 'f'), (-.030, -.085, .130, 'l'), (.045, -.090, .110, 'm'))):
        a = o + S*x + N*z; e = uni(P + S*x*3.2 + N*z*3.2); b = a + e*h; m.tubo([a, mz(a, b, .5) + P*.006, b], [.0068, .0058, .0050], V3, 'Tela', n=5)
        if t == 'm': margarita(m, b, uni(e + Z*.5 + X*.3), .044)
        elif t == 'f': flor(m, b, uni(e + Z*.5 + X*.3), .040, 5, F2, F0)
        else:
            for j in range(6): p = b + e*(.012*j - .020); [m.gema(p + (S*math.cos(j + w) + N*math.sin(j + w))*.0105, uni(e + S*math.cos(j + w)), .0088, .012, LI1 if (j + int(w)) % 2 else LI0, 'Tela', n=5) for w in (0, 2.1, 4.2)]
        hoja(m, mz(a, b, .25), uni(e*.5 + S*math.cos(i*2.) + N*math.sin(i*2.)), P, .072, .024, V3, V1, dobla=-.3)
def brazal(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: H.RA(t) + .030 + .010*(t - .5)); esc = (math.radians(1)*.10, float(np.linalg.norm(W - C)))
    m.hueso(C, W, [(t, H.RA(t) + k, H.RA(t) + k, H.RA(t) + k) for t, k in ((.14, .016), (.16, .034), (.26, .036), (.27, .024), (.80, .028), (.81, .040), (.93, .044), (.95, .026))], lambda u, k, c, n: mz(Q2, Q1, sube(n, .56)) if u < .32 or u > .72 else greda(n), 'Metal', n=15, jit=.04)
    ribete(m, f, [(g, .50 + .055*(1 if i % 2 else -1)) for i, g in enumerate(np.linspace(-180, 180, 23))], .0056, lambda *a: K0, alza=.000, esc=esc, n=5); [ribete(m, f, [(g, t) for g in np.linspace(-180, 180, 19)], .0050, lambda *a: E1, alza=k, esc=esc, n=5) for t, k in ((.36, -.002), (.66, .0), (.87, .012))]
def greba(m, sg):
    l = 'D' if sg > 0 else 'I'; R_, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); m.en('Canilla' + l); f = alrededor(R_, K, V(0, .1, 1), lambda g, t: H.RC(max(-.05, t)) + .032); esc = (math.radians(1)*.115, float(np.linalg.norm(K - R_)))
    m.hueso(R_, K, [(t, H.RC(t) + k, H.RC(t) + k, H.RC(t) + k) for t, k in ((.10, .020), (.12, .044), (.27, .042), (.28, .026), (.84, .030), (.85, .044), (.99, .048), (1.01, .030))], lambda u, k, c, n: mz(Q2, Q1, sube(n, .56)) if u < .34 or u > .70 else greda(n), 'Metal', n=16, jit=.04)
    ribete(m, f, [(g, .56 + .07*(1 if i % 2 else -1)) for i, g in enumerate(np.linspace(-180, 180, 25))], .0060, lambda *a: K0, alza=.0, esc=esc, n=5); [ribete(m, f, [(g, t) for g in np.linspace(-180, 180, 21)], .0052, lambda *a: E1, alza=k, esc=esc, n=5) for t, k in ((.37, -.002), (.75, -.002), (.92, .014), (.20, .010))]
    p, n = f(0, .19); flor(m, p + n*.020, n, .046, 6, E1, E0, AM1, abre=.10)
    m.en('Pie' + l); x = K[0]                                                                                           # una teja sobre el empeine, amarrada; los dedos quedan libres
    fp = superficie(lambda g, t: V(x + math.sin(math.radians(g))*.128*(1 + .05*t), .060 + math.cos(math.radians(g))*(.106 - .020*t), -.050 + .150*t), lambda g, t: V(x, .03, .02)); B = linea([(-88, 0, 1), (88, 0, 1), (90, .7, 1), (40, 1.0), (0, 1.12), (-40, 1.0), (-90, .7, 1)], cerrada=True, n=3); chapa(m, fp, B, du=20, dv=.25, grosor=.018, col=greda_ch(.44), esc=(math.radians(1)*.128, .150)); ribete(m, fp, linea([(90, .7, 1), (40, 1.0), (0, 1.12), (-40, 1.0), (-90, .7, 1)], n=4), .0095, esmalte, alza=.003, paso=.04, esc=(math.radians(1)*.128, .150), n=5); cuerda(m, [V(x + math.sin(a)*.132, .056 + math.cos(a)*.114, -.010) for a in np.linspace(-1.7, 1.7, 13)], .0095, K0, K2)
def yelmo(m):
    """El casco: un macetero dado vuelta. Por el hoyo de abajo salió una margarita."""
    m.pieza('Casco', h_(0, .20, 0), 'Cabeza'); inc = rx(math.radians(-11)) @ rz(math.radians(-6)); O_ = h_(0, .158, -.030); q = lambda x, y, z: O_ + inc @ V(x, y, z); an = lambda y, r, n=28: np.array([q(math.sin(a)*r, y, math.cos(a)*r*1.02) for a in (2*math.pi*(i + .5)/n for i in range(n))])
    m.loft([an(-.004, .392), an(.000, .412), (an(.082, .404)), an(.090, .386), an(.091, .364), an(.290, .284), an(.306, .266), an(.310, .060)], lambda u, k, c, n: mz(Q2, Q1, sube(n, .56)) if u < .45 else greda(n), 'Metal', (False, False), jit=.035); m.loft([an(.060, .372), an(-.004, .392)], lambda *a: Q4, 'Metal', (False, False), hueco=True); m.loft([an(.310, .060), an(.290, .050), an(.280, .01)], lambda *a: H.T_3, 'Pelo', (False, True), hueco=True)
    f = superficie(lambda g, y: q(math.sin(math.radians(g))*float(np.interp(y, (.091, .290), (.364, .284))), y, math.cos(math.radians(g))*float(np.interp(y, (.091, .290), (.364, .284)))*1.02), lambda g, y: q(0, y, 0)); b = superficie(lambda g, y: q(math.sin(math.radians(g))*(.412 - .1*y), y, math.cos(math.radians(g))*(.412 - .1*y)*1.02), lambda g, y: q(0, y, 0)); esc = (math.radians(1)*.34, 1)
    ribete(m, f, [(g, .166 + .026*(1 if i % 2 else -1)) for i, g in enumerate(np.linspace(-180, 180, 45))], .0090, lambda *a: K0, alza=.003, esc=esc, n=5); [ribete(m, f, [(g, y) for g in np.linspace(-180, 180, 37)], .0075, lambda *a: E1, alza=.003, esc=esc, n=5) for y in (.118, .214)]; ribete(m, b, [(g, .042) for g in np.linspace(-180, 180, 41)], .0095, lambda *a: E1, alza=.002, esc=esc, n=5); emblema(m, b, 0, .044, .052, esc=esc, alza=.004, alto=.010, col=lambda i, j, c, n: mz(K1, K0, sube(n)), cen=E2)
    ribete(m, f, [(44, .285), (39, .262), (45, .240), (40, .222)], .0045, lambda *a: Q4, alza=.002, esc=esc, n=4); p, n = f(43, .252); [m.caja(p + n*.008, uni(np.cross(n, inc @ Y)*math.cos(a) + (inc @ Y)*math.sin(a)), uni((inc @ Y)*math.cos(a) - np.cross(n, inc @ Y)*math.sin(a)), n, (.040, .013, .005), K1, 'Tela', b=.5) for a in (.7, -.6)]          # un parche
    a0 = q(0, .285, 0); P = [a0, q(.012, .370, .010), q(.040, .450, .022)]; m.tubo([curva([(i/2, x) for i, x in enumerate(P)], u) for u in np.linspace(0, 1, 7)], [.0135, .0125, .0115, .0110, .0105, .0100, .0095], lambda u, k, c, n: mz(V3, V1, sube(n)), 'Tela', n=7); margarita(m, P[-1], uni(V(.18, .42, 1)), .122, 13); [hoja(m, q(.006, .335 + .02*i, .006), uni(V(x, .55, .25)), uni(V(-x*.4, 1, .5)), .125, .042, V3, V0, dobla=-.3) for i, x in enumerate((1, -1))]
def reja(m, E, d):
    """En la espalda lleva la reja del jardín, con la enredadera encima: nadie pasa por atrás."""
    m.pieza('Reja', (0, 0, 0)); o = E.mundo('Pecho', V(0, 1.060, -.305)); s, u, n = E.giro('Pecho', V(-1, 0, 0)), E.giro('Pecho', uni(V(0, 1, .06))), E.giro('Pecho', uni(V(0, .06, -1))); q = lambda x, y, z=0.0: o + s*x + u*y + n*(z - .55*x*x); W_, H_ = .270, .275; az = random.Random(8); co = lambda uu, k, c, nn: mz(M2, M0, sube(nn, .45, .35, -.2))
    for a in (-1, 1):
        for i in range(-4, 5):
            c = i*.120; P = [(x, a*x + c) for x in np.linspace(-W_, W_, 60) if abs(a*x + c) <= H_ - .012]
            if len(P) > 4: L_ = [q(*P[0], .012*a), q(*P[len(P)//2], .012*a), q(*P[-1], .012*a)]; m.tubo(L_, [.0120]*3, co, 'Cuero', n=5, aplana=.7, arriba=n, jit=.05)
    m.tubo([q(x, H_ + .010 + .050*(1 - (x/W_)**2), .010) for x in np.linspace(-W_ - .01, W_ + .01, 9)], [.0200]*9, co, 'Cuero', n=6, jit=.05); m.tubo([q(x, -H_, .010) for x in np.linspace(-W_, W_, 7)], [.0180]*7, co, 'Cuero', n=6, jit=.05); [m.tubo([q(x*W_, y, .010) for y in (-H_ - .02, 0, H_ + .03)], [.0200]*3, co, 'Cuero', n=6, jit=.05) for x in (1, -1)]
    P = [(.200, -.300), (.120, -.190), (.200, -.070), (.060, .010), (.130, .130), (.0, .200), (-.120, .270), (-.215, .180)]; vi = lambda t: q(*curva([(i/7, V(a, b, 0)) for i, (a, b) in enumerate(P)], t)[:2], .036); m.tubo([vi(t) for t in np.linspace(0, 1, 30)], [mz(.0140, .0060, t) for t in np.linspace(0, 1, 30)], lambda uu, k, c, nn: mz(V3, V1, sube(nn, .45, .3, -.2)), 'Tela', n=6, jit=.05)
    P2 = [(-.200, -.290), (-.120, -.160), (-.205, -.040), (-.100, .060), (-.150, .140)]; v2 = lambda t: q(*curva([(i/4, V(a, b, 0)) for i, (a, b) in enumerate(P2)], t)[:2], .036); m.tubo([v2(t) for t in np.linspace(0, 1, 20)], [mz(.0125, .0050, t) for t in np.linspace(0, 1, 20)], lambda uu, k, c, nn: mz(V3, V1, sube(nn, .45, .3, -.2)), 'Tela', n=6, jit=.05)
    for w, K in ((vi, 17), (v2, 11)):
        for i in range(K): t = (i + .5)/K; p = w(t); a = i*2.4; e = s*math.cos(a) + u*math.sin(a)*.8; hoja(m, p + n*.010, uni(e + n*.35), uni(n + u*.3), az.uniform(.085, .115), .040, H3, (H1, H0, H2)[i % 3], dobla=-.2)
    for w, t, k in ((vi, .30, 1), (vi, .62, 1.05), (vi, .90, .9), (v2, .45, .95), (v2, .92, .9), (vi, .08, .8)): p = w(t) + n*.034; copihue(m, p, uni(-Y + n*.30 + s*.12*math.sin(t*9)), .135*k, .040*k, giro_=t*5)
    for w, t in ((vi, .46), (v2, .20), (vi, .76), (v2, .70)): margarita(m, w(t) + n*.040, uni(n + u*.4), .050)
    for sg in (1, -1): f2 = superficie(lambda g, y: P_T(g, y, .078), lambda g, y: P_T.eje(y)); m.en('Reja'); L_ = [f2(sg*g, y)[0] for g, y in ((150, 1.180), (128, 1.268), (95, 1.290), (66, 1.225), (60, 1.120), (84, 1.000), (120, .950), (150, .940))]; L_ = [E.mundo('Pecho', x) for x in L_]; m.tubo([curva([(i/7, x) for i, x in enumerate(L_)], t) for t in np.linspace(0, 1, 22)], [.0190]*22, L1, 'Cuero', n=6, aplana=.5)

def girasol(m, c, N, U=Y, k=1.0):
    """El escudo es un girasol: siempre mira hacia el sol, y las semillas del medio le dibujan una huella."""
    N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); c = np.asarray(c, float); m.pieza('Escudo', (0, 0, 0)); az = random.Random(2); P_ = lambda a: S*math.cos(a) + U*math.sin(a); r0 = .245*k
    for i in range(15): a = 2*math.pi*i/15 + .2; hoja(m, c + P_(a)*r0*.86 - N*.022, uni(P_(a) - N*.12), N, .225*k, .066*k, V3, V1, dobla=.05)                                                  # los sépalos, por atrás
    for capa, (np_, L, w, ab, c0, c1) in enumerate(((17, .250, .068, .05, GS2, GS1), (17, .215, .064, .26, mz(GS1, GS2, .4), GS0))):
        for i in range(np_): a = 2*math.pi*(i + .5*capa)/np_; e = P_(a); hoja(m, c + e*r0*.86 + N*(.004 + .016*capa), uni(e + N*ab), N, L*k*az.uniform(.93, 1.07), w*k, mz(c0, CO3, .06), c1, dobla=-.10, forma=((0, .55), (.20, .86), (.45, 1.0), (.68, .86), (.88, .46), (1, .04)), pliegue=.22)
    aro_ = lambda r, z: np.array([c + P_(a)*r*k + N*z*k for a in np.linspace(0, 2*math.pi, 33)[:-1]]); m.loft([aro_(.215, -.030), aro_(.250, -.022), aro_(.262, .010), aro_(.250, .040), aro_(.222, .048), aro_(.12, .066), aro_(.02, .072)], lambda u, kk, cc, n: mz(M4, M2, .5 + .4*n[1]) if u < .55 else M4, 'Pelo', (True, True), jit=.05)
    en = lambda x, y: any(((x - a)*math.cos(math.radians(g)) + (y - b)*math.sin(math.radians(g)))**2/ra**2 + (-(x - a)*math.sin(math.radians(g)) + (y - b)*math.cos(math.radians(g)))**2/rb**2 < 1 for a, b, ra, rb, g in ((0, -.052, .082, .060, 0), (-.105, .030, .029, .040, 24), (-.040, .088, .029, .042, 8), (.040, .088, .029, .042, -8), (.105, .030, .029, .040, -24)))
    for i in range(330):                                                                                                # semillas en espiral, como las de verdad
        r = .0128*math.sqrt(i + .5); a = i*2.39996; x, y = r*math.cos(a), r*math.sin(a)
        if r > .240: break
        z = float(np.interp(r, (0, .12, .222, .25), (.072, .066, .048, .040))); h = en(x, y); m.gema(c + (S*x + U*y + N*(z + (.008 if h else 0)))*k, uni(N + P_(a)*r*1.5), .0098*k, (.014 if h else .010)*k, mz(AM1, AM0, az.random()) if h else mz(M3, M4, az.random()) if r < .19 else mz(M2, AM3, az.random()), 'Pelo' if not h else 'Metal', n=5, jit=.05)
    for x in (-.15, -.05, .05, .15): m.caja(c + S*x*k - N*.040*k, S, U, N, (.046*k, math.sqrt(max(.01, .235**2 - x*x))*k, .012), mz(M2, M1, az.random()), b=.2, mat='Cuero', jit=.07)
    [m.caja(c + U*y*k - N*.058*k, S, U, N, (.19*k, .028*k, .010), M3, b=.3, mat='Cuero', jit=.05) for y in (.12, -.12)]; m.tubo([c - N*.040 - U*.09, c - N*.090 - U*.06, c - N*.100, c - N*.090 + U*.06, c - N*.040 + U*.09], [.018, .019, .019, .019, .018], L1, 'Cuero', n=7)
def tutor(m, Q, a, d, largo=(.84, 1.32), k=1.0):
    """La lanza: un tutor de los que enderezan plantas. La enredadera no se quiso bajar cuando partió a pelear."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + d*z)*k + a*y; m.pieza('Lanza', (0, 0, 0)); y1 = largo[1] - .40; m.tubo([q(0, y) for y in np.linspace(-largo[0], y1, 9)], [.0235*k]*9, lambda u, kk, c, n: mz(M3, M0, min(1, max(0, .42 + .30*n[1] + .22*(kk % 2)))), 'Cuero', n=8, jit=.06); m.loft([ovalo(q(0, -largo[0] + y), s, d, r*k, r*k, n=8, fase=.5) for y, r in ((-.070, .005), (-.020, .028), (.050, .034), (.060, .026))], lambda u, kk, c, n: greda(n), 'Metal', jit=.03)
    for i, y in enumerate(np.arange(-.10, .115, .030)): m.loft([ovalo(q(0, y + dy), s, d, r*k, r*k, n=9, fase=.5) for dy, r in ((-.017, .026), (-.010, .032), (.010, .032), (.017, .026))], E1 if i % 2 else E2, 'Tela', jit=.05)
    vu = lambda y: q(math.cos(y*13)*.036, y, math.sin(y*13)*.036); Y_ = np.linspace(.16, y1 - .03, 44); m.tubo([vu(y) for y in Y_], [mz(.0125, .0070, i/43) for i in range(44)], lambda u, kk, c, n: mz(V3, V1, sube(n)), 'Tela', n=6, jit=.05)
    for i, y in enumerate(np.linspace(.19, y1 - .05, 11)): p = vu(y); o = uni(p - q(0, y)); hoja(m, p, uni(o + a*.5), uni(o*.4 + a + d*.5), .090*k, .034*k, H3, (H0, H1)[i % 2], dobla=-.25)
    for y, kk in ((y1 - .13, 1.0), (.40, .85)): p = vu(y); o = uni(p - q(0, y) + d*.03); e = p + o*.040 - Y*.012; m.tubo([p, e], [.0068]*2, V3, 'Tela', n=5); copihue(m, e, uni(-Y + o*.25), .140*kk, .041*kk, giro_=y*7)
    m.loft([ovalo(q(0, y1 + y), s, d, r*k, r*k, n=12, fase=.5) for y, r in ((-.070, .030), (-.062, .044), (-.010, .056), (-.006, .066), (.030, .068), (.036, .050))], lambda u, kk, c, n: mz(Q2, Q1, sube(n, .56)) if u > .55 else greda(n), 'Metal', jit=.03)      # un macetero chico sujeta la hoja
    H_ = [(0, .024), (.040, .064), (.110, .100), (.190, .096), (.270, .064), (.345, .024), (.385, .001)]; b = y1 + .025; m.loft([np.array([q(w, b + y), q(w*.45, b + y, .018*min(1, w/.05)), q(0, b + y, .030*min(1, w/.05)), q(-w*.45, b + y, .018*min(1, w/.05)), q(-w, b + y), q(-w*.45, b + y, -.018*min(1, w/.05)), q(0, b + y, -.030*min(1, w/.05)), q(w*.45, b + y, -.018*min(1, w/.05))]) for y, w in H_], lambda u, kk, c, n: A0 if kk in (0, 3, 4, 7) else mz(A2, A1, sube(n)), 'Metal', jit=.03)
    for z in (1, -1): m.tubo([q(0, b + y, z*(.031 if y < .30 else .012)) for y in (.03, .12, .20, .30, .36)], [.0080, .0078, .0070, .0048, .0018], V2, 'Metal', n=5)
    [hoja(m, q(x*.030, y1 + .02), uni(s*x + a*.35), uni(d + a*.3), .125*k, .046*k, V3, V0, dobla=-.25) for x in (1, -1)]

# ============================================================================== RASTREADOR
def impermeable(m, E, d):
    """Largo, con capucha y botones de palo. El forro es celeste y se le ve en los puños."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); f = torso_en(E); am = lambda n, a=0.0: mz(I3, I1, sube(n, .46 + a))
    R0.tunica(m, E, .838, 1.325, .030, lambda y, g, n: am(n), amp=.008, pliegues=9); S = falda(m, E, .900, .455, .022, .255, lambda u, g, n: I0 if u > .94 else am(n), viento=vi*V(1, 0, 1), amp=.044, pliegues=8); fa = en_falda(S)
    m.pieza('Forro', (0, 0, 0)); m.loft([q - (q - q.mean(0))*V(1, 0, 1)*.055 + Y*.004 for q in S[::-1][:5]], lambda u, kk, c, nn: P2, 'Tela', (False, False), hueco=True, jit=.02); m.pieza('Tapeta', (0, 0, 0)); sp = superficie(lambda x, y: f(x*7.5 + 4, y, .046), lambda x, y: f(0, y, -.2)); pano(m, sp, np.linspace(-1, 1, 5), np.linspace(1.300, .850, 10), .010, lambda u, v, c, n: I0 if v < .10 or v > .90 else am(n, .06), 'Tela'); st = superficie(lambda x, t: fa(x*7.5 + 4, t, .012), lambda x, t: fa(4, min(1, t), -.2)); pano(m, st, np.linspace(-1, 1, 5), np.linspace(0, .99, 9), .010, lambda u, v, c, n: I0 if v < .10 or v > .90 else am(n, .06), 'Tela')
    for p, n in [sp(.1, y) for y in (1.245, 1.130, 1.010)] + [st(.1, .34)]: s = uni(np.cross(Y, n)); m.loft([ovalo(p + n*.022 + s*x, uni(np.cross(s, n)), n, r, r*.8, n=8, fase=.5) for x, r in ((-.050, .006), (-.042, .015), (0, .018), (.042, .015), (.050, .006))], lambda u, k, c, nn: mz(M2, M0, sube(nn)), 'Cuero', jit=.05); cuerda(m, [p + n*.012 - s*.075, p + n*.044, p + n*.012 + s*.075], .0075, K0, K2)
    for sg in (1, -1): g = 4 + sg*44; q = superficie(lambda x, t, g=g: fa(g + x*19, .16 + t*.54, .020), lambda x, t, g=g: fa(g, .3, -.2)); m.en('Tapeta'); pano(m, q, np.linspace(-1, 1, 6), np.linspace(0, 1, 5), .014, lambda u, v, c, n: am(n, .10), 'Tela'); q2 = superficie(lambda x, t, g=g: fa(g + x*21, .10 + t*.24, .038), lambda x, t, g=g: fa(g, .3, -.2)); pano(m, q2, np.linspace(-1, 1, 6), np.linspace(0, 1, 4), .012, lambda u, v, c, n: I0 if u > .85 else am(n, .16), 'Tela'); p, n = q2(0, .62); m.gema(p + n*.014, n, .016, .008, M1, 'Cuero', n=9)      # bolsillos con tapa
    for l in 'DI':
        R0.manga(m, E, l, .74, .122, .112, lambda u, k, n: am(n) if u < .84 else mz(P2, P0, sube(n)), cae=.014, n=18); C, W = E.pos['Antebrazo' + l], E.pos['Mano' + l]; e = uni(W - C); S_, N_ = marco(e, Z); q = lambda t, r: ovalo(mz(C, W, t), S_, N_, r, r, n=16, fase=.5); m.loft([q(.60, .106), q(.61, .120), q(.76, .124), q(.78, .108)], lambda u, k, c, n: mz(P2, P0, sube(n)), 'Tela', jit=.03)
    # la capucha, caída sobre los hombros
    m.pieza('Capucha', (0, 0, 0)); pc = lambda g, r, y, z=0.0: E.mundo('Pecho', V(math.sin(math.radians(g))*r, y, .010 + math.cos(math.radians(g))*r*.86 + z)); S = []
    for g in np.linspace(-150, 150, 21): b = frente(180 - g); k = math.exp(-((frente(g) - 180)/70)**2); c = pc(g, .232 + .040*k, 1.318 - .020*k, -.030*k); o = uni((c - E.mundo('Pecho', V(0, 1.31, .0)))*V(1, 0, 1)); r = .046 + .046*k; S.append(np.array([c + o*math.cos(a)*r*1.05 + Y*math.sin(a)*r*.80 for a in np.linspace(0, 2*math.pi, 11)[:-1]]))
    m.loft(S, lambda u, k, c, n: am(n, .06), 'Tela', jit=.04)
def panuelo(m, E, d):
    """El pañuelo celeste a lunares, con su huella. Tampoco hay Golden hembra sin pañuelo."""
    m.pieza('Panuelo', (0, 0, 0)); PP = lambda g, y, k: E.mundo('Pecho', V(math.sin(math.radians(g))*(.232 + k), y, .020 + math.cos(math.radians(g))*((.232 if math.cos(math.radians(g)) > 0 else .205) + k)))
    p = lambda x, t: PP(x*100*(1 - .93*t**.85), 1.346 - .036*math.cos(math.radians(x*100)) - .262*t + .02*x*x*(1 - t), .030 + .100*t*(1 - .35*t) + .012*math.cos(x*9)*t); f = superficie(lambda x, t: p(x, max(0.0, t)), lambda x, t: E.mundo('Pecho', V(0, 1.22, 0))); pano(m, f, np.linspace(-1, 1, 19), np.linspace(0, 1, 9), .012, lambda u, v, c, n: K0 if u > .90 or (abs(v - .5) > .455 and u > .08) else mz(P2, P0, sube(n, .42, .4, .3)), 'Tela', jit=.04)
    g = lambda x, t: (lambda q: (q[0] + q[1]*.012, q[1]))(f(x, t)); huella(m, g, 0, .44, .042, K0, (.34, .26), .001, 'Tela', .005)
    for x, t in ((-.62, .10), (-.36, .14), (.36, .14), (.62, .10), (-.48, .30), (.48, .30), (-.46, .52), (.46, .52), (0, .74), (-.12, .10), (.12, .10), (-.80, .20), (.80, .20)): q, n = g(x, t); m.gema(q, n, .0125, .004, K0, 'Tela', n=8, jit_p=0)
    P = [PP(a, 1.336 - .032*math.cos(math.radians(a)), .032) for a in np.linspace(-180, 180, 37)]; m.tubo(P, [.0270]*37, lambda u, k, c, n: mz(P2, P0, sube(n)), 'Tela', n=7, tapas=(False, False), jit=.05); b = PP(180, 1.352, .066); bola(m, b, (.036, .032, .030), P1, 'Tela', n=9)
    for sg in (1, -1): tela(m, [[(b + X*(sg*(.012 + .100*t) + x*(.018 + .034*t)*.4) + Y*(x*(.018 + .034*t) + .050*math.sin(t*2.6) - .05*t) - Z*(.030 + .03*t), uni(-Z + Y*.2)) for x in (-1, -.3, .3, 1)] for t in np.linspace(0, 1, 6)], .010, lambda u, v, c, n: P1 if u < .82 else K0, 'Tela')
def sombrero(m):
    """El de los pescadores de lluvia: ala corta adelante y larga atrás, para que el agua no le entre al cuello."""
    m.pieza('Casco', h_(0, .22, -.03), 'Cabeza'); inc = rx(math.radians(-12)) @ rz(math.radians(-5)); O_ = h_(0, .176, -.026); q = lambda x, y, z: O_ + inc @ V(x, y, z); am = lambda u, k, c, n: mz(I3, I1, sube(n, .46)); n_ = 32
    def an(y, r, cae=0.0, atras=0.0): return np.array([q(math.sin(a)*r, y - cae*(.45 + .55*(1 - math.cos(a))/2)*1.0, math.cos(a)*r - (atras*((1 - math.cos(a))/2)**2)) for a in (2*math.pi*(i + .5)/n_ for i in range(n_))])
    m.loft([an(-.012, .330), an(-.018, .420, .030, .06), an(-.020, .492, .085, .15), an(-.006, .502, .088, .155), an(.004, .492, .080, .15), an(.010, .420, .020, .06), an(.022, .330)], lambda u, k, c, n: P2 if n[1] < -.3 else (I0 if .42 < u < .62 else am(u, k, c, n)), 'Tela', (False, False), jit=.035)
    pl = lambda y, r: np.array([q(math.sin(a)*r*(1 + .018*math.cos(a*6)), y + .012*math.cos(a*6)*(y > .1), math.cos(a)*r*(1 + .018*math.cos(a*6))) for a in (2*math.pi*(i + .5)/n_ for i in range(n_))]); m.loft([pl(-.010, .352), pl(.060, .350), pl(.140, .328), pl(.215, .272), pl(.262, .180), pl(.282, .080), pl(.284, .015)], am, 'Tela', (False, True), jit=.035)
    for g in range(0, 360, 60): f = lambda y: float(np.interp(y, (.0, .060, .140, .215, .262, .282), (.356, .354, .332, .276, .184, .084))); m.tubo([q(math.sin(math.radians(g + 30))*f(y), y + .004, math.cos(math.radians(g + 30))*f(y)) for y in (.02, .08, .14, .20, .24, .27)], [.0060]*6, I0, 'Tela', n=5)
    m.tubo([q(math.sin(a)*.358, .030, math.cos(a)*.358) for a in np.linspace(0, 2*math.pi, 33)], [.0200]*33, lambda u, k, c, n: mz(P2, P0, sube(n)), 'Tela', n=6, aplana=1.6, tapas=(False, False)); bola(m, q(0, .290, 0), (.024, .016, .024), P1, 'Tela', n=9)
    c = q(.135, .034, .345); n = inc @ uni(V(.38, .10, 1)); margarita(m, c + n*.012, n, .058); hoja(m, c, uni(inc @ V(1, .35, -.3)), n, .095, .034, V3, V1, dobla=-.2); hoja(m, c, uni(inc @ V(.9, -.25, -.3)), n, .080, .030, V3, V0, dobla=-.2)
def abejorro_en_sombrero(m): p = m.pegar(['Casco'], [h_(-.14, .9, .10)], [V(0, -1, 0)])[0]; abejorro(m, p[0] + Y*.058, V(.25, .05, 1), Y, 1.0, madre='Cabeza')
def mapa(m, E, d):
    """La capa es el mapa: una cruz por cada hueso que enterró. En ninguna está."""
    f = torso_en(E); vi = np.asarray(d.get('viento', V(0, 0, 0)), float); m.pieza('Mapa', (0, 0, 0))
    def p(x, t): t_ = max(0.0, t); y = 1.262 - .560*t; g = 180 - x*(66 + 4*t); b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); return b + n*(.092 + .205*t_**1.2 + .012*math.sin(t*8 + x*2) + .010*math.cos(x*7)*t) - Y*max(0, .87 - y) + vi*t*t*.9
    s = superficie(p, lambda x, t: f(180 - x*60, 1.1, -.3)); B = [(x, 0) for x in np.linspace(-1, 1, 9)] + [(1 - .012*(i % 3), t) for i, t in enumerate(np.linspace(.08, .94, 11))] + [(x, 1.0 - .030*abs(math.sin(x*11)) - (.05 if abs(x) > .93 else 0)) for x in np.linspace(1, -1, 19)] + [(-1 + .012*(i % 3), t) for i, t in enumerate(np.linspace(.94, .08, 11))]
    chapa(m, s, B, du=.16, dv=.10, grosor=.010, col=lambda u, v, c, n, dd: mz(mz(K2, K1, sube(n, .60, .4, -.2)), K3, max(0, 1 - dd/.028)*.55), dentro=K2, mat='Tela', esc=(.34, .56), jit=.016); g = lambda x, t: (lambda q: (q[0] + q[1]*.002, q[1]))(s(x, t)); es = (.34, .56); li = lambda L, r, c, **k: ribete(m, g, L, r, lambda *a: c, 'Tinta', n=5, alza=.001, esc=es, **k)
    A_, T_ = P2, H.T_2; li([(-.92, .30), (-.66, .36), (-.44, .28), (-.20, .40), (-.02, .62), (.18, .70), (.40, .92)], .0115, P1)                                                   # el río (el de él)
    for x, t, k in ((-.52, .60, 1.0), (.30, .22, 1.15), (.66, .58, 1.0), (-.12, .84, .9), (-.72, .84, .8), (.02, .30, .8)): a, b = .042*k/es[0], .042*k/es[1]; li([(x - a, t - b), (x + a, t + b)], .0098*k, ROJO); li([(x + a, t - b), (x - a, t + b)], .0098*k, ROJO)      # las cruces
    pts = [(-.50, .58), (-.30, .52), (-.12, .36), (.04, .22), (.30, .24), (.52, .36), (.60, .50)]
    for i in range(22): x, t = curva([(j/6, V(a, b, 0)) for j, (a, b) in enumerate(pts)], (i + .5)/22)[:2]; q, n = g(x, t); i % 2 == 0 and m.gema(q, n, .0085, .003, T_, 'Tinta', n=5, jit_p=0)                                                                      # el caminito
    for x, t in ((-.82, .62), (-.76, .55), (.78, .20), (.86, .28), (.42, .72)): li([(x, t + .05), (x, t)], .0050, T_); [li([(x - w, t - y), (x, t - y - .045), (x + w, t - y)], .0060, V2) for y, w in ((.0, .085), (.035, .060))]                          # arbolitos
    x, t = .74, .84; li([(x + math.cos(a)*.12, t + math.sin(a)*.072) for a in np.linspace(0, 2*math.pi, 17)], .0048, T_); li([(x, t + .055), (x, t - .055)], .0066, ROJO); li([(x - .10, t), (x + .10, t)], .0044, T_)                                                      # la rosa de los vientos
    m.pieza('Rollo', (0, 0, 0)); a, b = s(-1.10, -.010), s(1.10, -.010); c = [s(x, -.012)[0] + s(x, -.012)[1]*.012 + Y*.018 for x in np.linspace(-1.02, 1.02, 13)]; m.tubo(c, [.030]*13, lambda u, k, cc, n: mz(K2, K0, sube(n, .5, .4, -.2)), 'Tela', n=9, jit=.03); [m.tubo([c[i], c[i] + uni(c[i] - c[j])*.045], [.017, .017], M2, 'Cuero', n=8) or bola(m, c[i] + uni(c[i] - c[j])*.055, .024, O1, 'Metal', n=9) for i, j in ((0, 1), (-1, -2))]; [aro(m, c[i], uni(c[i + 1] - c[i - 1]), .033, .0085, CO1, 'Tela', n=14, n2=5) for i in (3, 9)]
def pala(m, E, d):
    """La pala, cruzada en la espalda. Se la sabe de memoria."""
    m.pieza('Pala', (0, 0, 0)); o = E.mundo('Pecho', V(0, 1.130, -.400)); n = E.giro('Pecho', V(0, .10, -1)); a = E.giro('Pecho', uni(V(-.62, 1, .02))); a = uni(a - n*np.dot(a, n)); s = np.cross(a, n); q = lambda x, y, z=0.0: o + s*x + a*y + n*z; m.tubo([q(0, y) for y in np.linspace(-.44, .34, 7)], [.0190]*7, lambda u, k, c, nn: mz(M3, M0, sube(nn, .45, .35, -.2)), 'Cuero', n=8, jit=.05)
    m.tubo([q(0, -.44), q(-.050, -.480), q(-.062, -.540), q(-.030, -.560), q(.030, -.560), q(.062, -.540), q(.050, -.480), q(0, -.44)], [.0135]*8, CO1, 'Cuero', n=6); m.loft([ovalo(q(0, y), s, n, r, r, n=9, fase=.5) for y, r in ((.30, .024), (.31, .031), (.40, .030), (.42, .022))], lambda u, k, c, nn: mz(A3, A1, sube(nn, .45, .4, -.2)), 'Metal')
    f = superficie(lambda x, y: q(x, .40 + y, .012 - 1.6*x*x + .25*y*y), lambda x, y: q(x, .4 + y, -1)); chapa(m, f, linea([(-.090, .010, 1), (0, 0), (.090, .010, 1), (.098, .10), (.078, .19), (0, .270, 1), (-.078, .19), (-.098, .10)], cerrada=True, n=3), du=.036, dv=.038, grosor=.012, col=lambda u, v, p, nn, dd: A0 if dd < .007 else mz(mz(A3, A1, sube(nn, .46, .4, -.2)), H.T_1, max(0, v - .17)*7), mat='Metal'); huella(m, f, 0, .085, .034, A3, alto=.005)
def botas(m, sg):
    """Botas de agua, un número más grandes: caben también sus piedras preferidas."""
    l = 'D' if sg > 0 else 'I'; R_, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); m.en('Canilla' + l); co = lambda u, k, c, n: mz(B3, B1, sube(n, .42, .45, .25)); m.hueso(R_, K, [(t, r, r, r) for t, r in ((.16, .112), (.17, .144), (.32, .146), (.33, .132), (.60, .122), (.90, .118), (1.06, .118))], lambda u, k, c, n: mz(P2, P0, sube(n)) if u < .36 else co(u, k, c, n), 'Trufa', n=16, jit=.03); f = alrededor(R_, K, V(0, .1, 1), lambda g, t: .148); huella(m, f, 0, .245, .026, K0, (math.radians(1)*.148, .28), .0, 'Tela', .004)
    m.en('Pie' + l); x = K[0]; bo = lambda z, y, a, b, c: ovalo(V(x + sg*.004, y, z), X, Y, a, b, c, n=16, p=2.5, fase=.5); m.loft([ovalo(V(x, y, z), X, Z, a, b, n=14, p=2.2, fase=.5) for y, z, a, b in ((.235, -.036, .112, .114), (.150, -.030, .116, .124), (.090, -.012, .124, .140))], co, 'Trufa', jit=.03)
    m.loft([bo(-.160, .070, .080, .052, .050), bo(-.130, .080, .116, .070, .062), (bo(-.030, .092, .134, .086, .074)), bo(.080, .088, .150, .078, .070), bo(.170, .080, .158, .070, .062), bo(.235, .070, .140, .056, .052), bo(.268, .062, .088, .032, .040)], co, 'Trufa', jit=.03); so = lambda k, y: np.array([V(x + sg*.004 + math.cos(a)*.170*k*(1 if math.sin(a) > 0 else .84), y, .050 + (math.sin(a)*(.226 if math.sin(a) > 0 else .214))*k) for a in np.linspace(0, 2*math.pi, 23)[:-1]]); m.loft([so(.96, .000), so(1.0, .006), so(1.0, .036), so(.95, .044)], lambda u, k, c, n: K1 if n[1] > -.5 else K3, 'Tela', jit=.03)
    [m.tubo([V(x + sg*.004 + math.sin(a)*(.122 + .013*i), .070 + math.cos(a)*(.108 - .012*i), .030 + .048*i) for a in np.linspace(-1.2, 1.2, 9)], [.0065]*9, B0, 'Trufa', n=5) for i in range(2)]
def pantalon(m):
    co = lambda u, k, c, n: mz(P3, P2, sube(n, .35, .45, .25)); m.en('Cadera'); m.loft([ovalo((0, y, z), X, Z, a + .020, b + .020, c + .020, n=22, p=2.2, fase=.5) for y, z, a, b, c in CADERA[1:]], co, 'Tela', jit=.05)
    for sg in (1, -1): l = 'D' if sg > 0 else 'I'; H_, R_, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R_ - H_), uni(K - R_); m.en('Muslo' + l); m.hueso(H_ - d*.03, R_ + d*.03, [(t, H.RM(t) + .018, H.RM(t) + .020, H.RM(t) + .018) for t in (0, .10, .30, .50, .72, .90, 1)], co, 'Tela', n=14, jit=.05); m.en('Canilla' + l); m.hueso(R_ - e*.03, mz(R_, K, .30), [(t, H.RC(.1) + .026, H.RC(.1) + .026, H.RC(.1) + .026) for t in (0, .5, 1)], co, 'Tela', n=14, jit=.05)
def cinto_rastro(m, E):
    """Encima del impermeable: el cinto de cuero, una cartuchera y la bolsa de los huesos encontrados. Hay uno solo, y no es suyo."""
    f = torso_en(E); m.pieza('CintoR', (0, 0, 0)); q = lambda y, r: np.array([f(g, y, r) for g in np.linspace(0, 360, 33)[:-1]]); m.loft([q(.832, .040), q(.838, .056), q(.896, .056), q(.902, .040)], lambda u, kk, c, n: mz(L2, L1, sube(n)), 'Cuero', jit=.05); a = f(4, .866, .066); n = uni((a - f(4, .866, -.1))*V(1, 0, 1)); s = np.cross(Y, n); qf = superficie(lambda x, y: a + s*x + Y*y - n*(x*x + y*y)*.4, lambda x, y: a - n); disco(m, a, n, .066, .014, O2, n=16, col_canto=O1); emblema(m, qf, 0, 0, .062, alza=.012, alto=.008, cen=O3)
    g = 62; d = E.giro('Cadera', polar(g)); a = f(g, .850, .110); s = uni(np.cross(Y, d)); c = a - Y*.075 + d*.030; m.loft([ovalo(c + Y*y, s, d, w, t, n=14, p=2.6, fase=.5) for y, w, t in ((-.095, .050, .034), (-.082, .078, .052), (-.020, .088, .058), (.050, .080, .052), (.060, .060, .040))], lambda u, k, cc, nn: mz(L3, L0, sube(nn, .42, .4, .1)), 'Cuero', jit=.05); [m.caja(c + Y*.028 + d*.052, s, Y, d, (.084, .036, .010), L0, 'Cuero', b=.35), m.gema(c + Y*.004 + d*.066, d, .015, .009, O1, 'Metal', n=8)]; hueso(m, c + Y*.110 - s*.018, uni(Y + s*.45), s, .170, .023)
    g = -58; d = E.giro('Cadera', polar(g)); a = f(g, .850, .100); s = uni(np.cross(Y, d)); c = a - Y*.050 + d*.028; m.caja(c, s, Y, d, (.076, .060, .036), lambda u, k, cc, nn: mz(L3, L1, sube(nn)), 'Cuero', b=.35, jit=.05); [m.tubo([c + s*x + Y*.045, c + s*x + Y*.100], [.0150]*2, (CO1, V2, AM1)[i], 'Tela', n=8) or m.tubo([c + s*x + Y*.100, c + s*x + Y*.114], [.0158]*2, oro, 'Metal', n=8) for i, x in enumerate((-.044, 0, .044))]; m.caja(c + d*.036 - Y*.005, s, Y, d, (.080, .020, .008), L0, 'Cuero', b=.35)
def escopeta(m, Q, u, up, k=1.0):
    """La escopeta termina en una regadera, y por eso reparte los perdigones. Donde yerra, sale una flor. Q: el puño; u: hacia la boca; up: hacia la mira."""
    u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k; m.pieza('Escopeta', (0, 0, 0)); ov = lambda x, y, w, h, z=0.0, n=12, p=2.6: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); ma = lambda uu, kk, c, n: mz(M3, M0, min(1, max(0, .48 + .30*np.dot(n, up) + .30*n[1] + .08*(kk % 2)))); ch = lambda uu, kk, c, n: mz(B3, B0, min(1, max(0, .40 + .45*n[1] + .1*np.dot(n, up))))
    m.loft([ov(*a) for a in ((-.440, -.098, .030, .082), (-.430, -.097, .038, .094), (-.330, -.074, .038, .080), (-.210, -.044, .033, .054), (-.100, -.015, .031, .038), (.000, .004, .032, .036), (.090, .022, .035, .044), (.150, .030, .035, .044))], ma, 'Cuero', jit=.05); m.loft([ov(*a) for a in ((-.458, -.099, .032, .090), (-.438, -.098, .042, .100), (-.424, -.097, .042, .098))], oro, 'Metal', jit=.03)
    m.caja(q(.165, .046), u, up, s, (.080*k, .044*k, .042*k), oro, 'Metal', b=.35); [flor(m, q(.165, .046, z*.043), s*z, .036*k, 6, F2, F0, AM1, abre=.05) for z in (1, -1)]
    for z in (1, -1): m.tubo([q(x, .062, z*.027*(1 - .55*max(0, (x - .55)/.25))) for x in (.200, .400, .560, .680, .760)], [.0290*k, .0275*k, .0270*k, .0265*k, .0265*k], ch, 'Metal', n=10, tapas=(True, True), jit=.03)      # los dos caños esmaltados
    m.loft([ov(x, y, r*1.1, r, n=14, p=2) for x, y, r in ((.700, .062, .036), (.735, .063, .046), (.790, .068, .056), (.850, .075, .080), (.880, .078, .096), (.896, .079, .098), (.904, .080, .092))], lambda uu, kk, c, n: mz(B3, B0, min(1, max(0, .42 + .45*n[1]))) if uu < .72 else oro(uu, kk, c, n), 'Metal', (False, False), jit=.03)      # la roseta de regadera
    m.loft([ov(x, .080, r*1.1, r, n=14, p=2) for x, r in ((.904, .092), (.920, .072), (.930, .040), (.933, .006))], oro, 'Metal', (False, True), jit=.03); ho = [(0, 0)] + [(math.cos(a)*.034, math.sin(a)*.034) for a in np.linspace(0, 2*math.pi, 7)[:-1]] + [(math.cos(a)*.066, math.sin(a)*.062) for a in np.linspace(.2, 2*math.pi + .2, 13)[:-1]]
    for a, b in ho: r = math.hypot(a, b); m.gema(q(float(np.interp(r, (0, .040, .072, .092), (.934, .931, .921, .905))), .080 + b, a), uni(u + (s*a + up*b)*3), .0098*k, .003, U2, 'Pelo', n=7, jit=0)
    P = [q(.110, .085), q(.130, .150), q(.230, .196), q(.370, .196), q(.480, .150), q(.510, .092)]; m.tubo([curva([(i/5, x) for i, x in enumerate(P)], t) for t in np.linspace(0, 1, 15)], [.0125*k]*15, ch, 'Metal', n=7, aplana=.8, arriba=s, jit=.03); m.loft([ovalo(curva([(i/5, x) for i, x in enumerate(P)], t), s, up, .019*k, .019*k, n=8, fase=.5) for t in (.40, .44, .56, .60)], F2, 'Tela', jit=.04)      # el asa, que también sirve de mira
    m.loft([ov(*a) for a in ((.245, .020, .036, .026), (.290, .012, .043, .034), (.480, .012, .043, .032), (.560, .020, .035, .022), (.580, .024, .018, .012))], ma, 'Cuero', jit=.05); [m.loft([ov(x + dx, .052, .062, .042) for dx in (-.012, .012)], oro, 'Metal', jit=.03) for x in (.330, .620)]
    m.tubo([q(.120, -.012), q(.105, -.060), q(.060, -.080), q(.010, -.064), q(-.010, -.030)], [.0080*k]*5, oro, 'Metal', n=6); m.tubo([q(.075, -.010), q(.070, -.036), q(.080, -.052)], [.0070*k]*3, O2, 'Metal', n=5); f = superficie(lambda x, y: q(-.320 + x, -.074 + y, .0385), lambda x, y: q(-.32 + x, -.07 + y, 0)); huella(m, f, 0, 0, .038*k, F2, mat='Tela', alto=.005)
    for z in (.30, .335): m.loft([ov(-z, -.072, .042, .085) for z in (z, z + .012)], P1, 'Tela', jit=.04)
    a = q(.795, .125, .02); e = uni(up + u*.5 + s*.2); m.tubo([a - e*.02, a + e*.060], [.0065*k]*2, V3, 'Tela', n=5); margarita(m, a + e*.066, uni(s*.5 + up*.6 + u*.5), .050*k)                                            # y una margarita amarrada al cuello

def _armazon(Q, u, up, k): u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); return u, up, s, (lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k)
def corola(m, c, d, r0, r1, L, np_=6, c0=None, c1=None, abre=.55, giro_=0.0, mat='Metal'):
    """Una boca de flor: pétalos de lata que se abren hacia d desde un cuello de radio r0."""
    d = uni(d); S, N = marco(d, Y if abs(d[1]) < .9 else Z); c0 = O2 if c0 is None else c0; c1 = O0 if c1 is None else c1
    for capa in (0, 1):
        for i in range(np_):
            a = 2*math.pi*(i + .5*capa)/np_ + giro_; w = math.pi/np_*1.18; en_punta = lambda t: float(np.interp(t, (0, .45, .72, .90, 1), (1, .98, .80, .46, .06))); R = lambda t, k=capa: r0 + (r1 - r0)*(abre*t + (1 - abre)*t*t*t) - .004*k
            f = superficie(lambda x, t, a=a, w=w, R=R: c + d*L*t*(1 - .06*capa) + (S*math.cos(a + x*w*en_punta(t)) + N*math.sin(a + x*w*en_punta(t)))*R(t), lambda x, t: c + d*L*t); pano(m, f, np.linspace(-1, 1, 5), (0, .25, .5, .72, .87, .95, 1), .0055, lambda u, v, cc, n: mz(c0, c1, min(1, max(0, .15 + .75*u + .25*n[1]))), mat, jit=.03)
def rifle(m, Q, u, up, k=1.0):
    """El rifle es un rociador antiguo, de los de bronce: una llave de paso por cerrojo, un frasco con un brote por cargador y, por mira, un caleidoscopio con cara de girasol. La boca es un copihue de lata."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Rifle', (0, 0, 0)); ov = lambda x, y, w, h, z=0.0, n=12, p=2.6: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); ma = lambda uu, kk, c, n: mz(M3, M0, min(1, max(0, .48 + .30*np.dot(n, up) + .30*n[1] + .08*(kk % 2)))); ch = lambda uu, kk, c, n: mz(B3, B0, min(1, max(0, .40 + .45*n[1] + .1*np.dot(n, up))))
    m.loft([ov(*a) for a in ((-.505, -.112, .028, .074), (-.495, -.111, .037, .092), (-.395, -.088, .038, .080), (-.290, -.060, .033, .056), (-.215, -.042, .029, .039), (-.105, -.016, .030, .038), (.000, .004, .032, .036), (.110, .020, .036, .044), (.185, .026, .037, .044))], ma, 'Cuero', jit=.05); m.loft([ov(*a) for a in ((-.522, -.112, .031, .088), (-.503, -.111, .041, .100), (-.489, -.110, .040, .098))], oro, 'Metal', jit=.03)
    f = superficie(lambda x, y: q(-.385 + x, -.086 + y, .0385), lambda x, y: q(-.385 + x, -.086 + y, 0)); huella(m, f, 0, 0, .036*k, F2, mat='Tela', alto=.005); f = superficie(lambda x, y: q(-.385 - x, -.086 + y, -.0385), lambda x, y: q(-.385 - x, -.086 + y, 0)); huella(m, f, 0, 0, .036*k, F2, mat='Tela', alto=.005)
    [m.loft([ov(-x, -.066, .041, .070) for x in (x0, x0 + .012)], CO1, 'Tela', jit=.04) for x0 in (.300, .322)]
    m.caja(q(.140, .050), u, up, s, (.105*k, .040*k, .040*k), ch, 'Metal', b=.35); [m.caja(q(x, .050), u, up, s, (.010*k, .046*k, .046*k), oro, 'Metal', b=.3) for x in (.044, .236)]; [flor(m, q(.140, .050, z*.042), s*z, .034*k, 6, F2, F0, AM1, abre=.05) for z in (1, -1)]
    # el cañón: bronce en tres tramos, con sus anillos, y la caja de madera abajo
    m.tubo([q(x, .064) for x in (.230, .420, .640)], [.0300*k, .0285*k, .0280*k], ch, 'Metal', n=10, jit=.03); m.tubo([q(x, .064) for x in (.640, .840, 1.040)], [.0225*k, .0215*k, .0210*k], oro, 'Metal', n=10, jit=.03); [m.loft([ov(x + dx, .064, r*.9, r*.9, n=10, p=2) for dx, r in ((-.016, .030), (-.008, .037), (.008, .037), (.016, .030))], oro if x < 1 else ch, 'Metal', jit=.03) for x in (.430, .640, .860, 1.045)]
    m.loft([ov(*a) for a in ((.255, .024, .034, .026), (.300, .016, .041, .034), (.480, .018, .040, .032), (.585, .026, .034, .022), (.605, .030, .016, .012))], ma, 'Cuero', jit=.05)
    corola(m, q(1.050, .064), u, .022*k, .072*k, .135*k, 6, CO2, CO0); m.tubo([q(1.050, .064), q(1.120, .064)], [.020*k, .017*k], AM1, 'Tela', n=8)                       # la boca
    # el cargador: un frasco con tierra y un brote que ya casi no cabe
    P = q(.150, .010); ab = -up; vi = lambda y, r: ovalo(P + ab*y*k, u, s, r*k, r*k, n=14, fase=.5); m.loft([vi(.0, .034), vi(.018, .036), vi(.022, .030)], oro, 'Metal', jit=.03); m.loft([vi(.022, .030), vi(.040, .046), (vi(.090, .056)), vi(.135, .052), vi(.150, .040)], lambda uu, kk, c, n: mz(P1, P0, min(1, max(0, .45 + .5*n[1] + .25*(kk % 5 == 0)))), 'Cristal', (False, True), jit=.02); m.loft([vi(.150, .043), vi(.156, .050), vi(.166, .050), vi(.170, .034)], oro, 'Metal', jit=.03)
    [hoja(m, P + ab*.100*k + s*z*.052*k, uni(up*1.0 + u*x*.55), uni(s*z), .066*k, .026*k, V2, V0, dobla=.05) for z in (1, -1) for x in (1, -1)]; [m.tubo([P + ab*.128*k + s*z*.050*k, P + ab*.088*k + s*z*.057*k], [.0050*k]*2, V1, 'Tela', n=5) for z in (1, -1)]
    # la llave de paso, roja como todas
    a = q(.055, .070, .036); b = q(.055, .078, .082); m.tubo([a, b], [.0125*k, .0110*k], oro, 'Metal', n=7); aro(m, b, s, .036*k, .0085*k, CO1, 'Metal', n=16, n2=6); [m.tubo([b - (u*math.cos(t) + up*math.sin(t))*.034*k, b + (u*math.cos(t) + up*math.sin(t))*.034*k], [.0055*k]*2, CO1, 'Metal', n=5) for t in (.3, 1.87)]; m.gema(b, s, .012*k, .010*k, O1, 'Metal', n=7)
    # la mira: caleidoscopio con pétalos de girasol
    ey = .152; [m.loft([ov(x + dx, ey - .040, .012, .044) for dx in (-.014, .014)], oro, 'Metal', jit=.03) for x in (.085, .255)]; m.tubo([q(x, ey) for x in (-.030, .100, .240, .345)], [.0290*k, .0275*k, .0285*k, .0330*k], lambda uu, kk, c, n: mz(P3, P1, sube(n)), 'Metal', n=12, tapas=(False, False), jit=.03); [m.loft([ov(x + dx, ey, r, r, n=12, p=2) for dx, r in ((-.012, .031), (-.006, .037), (.006, .037), (.012, .031))], oro, 'Metal', jit=.03) for x in (-.026, .100, .240)]
    for i in range(11): a = 2*math.pi*i/11; e = up*math.cos(a) + s*math.sin(a); hoja(m, q(.342, ey) + e*.031*k, uni(e + u*.55), u, .058*k, .020*k, GS2, GS0, nervio=False, dobla=-.06, pliegue=.2, forma=((0, .55), (.35, 1.0), (.70, .80), (1, .06)))
    m.gema(q(.338, ey), u, .031*k, .010*k, P0, 'Cristal', n=12, h2=.002); m.gema(q(-.026, ey), -u, .026*k, .006*k, U2, 'Pelo', n=12, h2=.002)
    m.tubo([q(.120, -.012), q(.105, -.060), q(.060, -.080), q(.010, -.064), q(-.010, -.030)], [.0080*k]*5, oro, 'Metal', n=6); m.tubo([q(.070, -.010), q(.064, -.036), q(.074, -.052)], [.0070*k]*3, O2, 'Metal', n=5)      # el gatillo
    for sg in (1, -1): m.tubo([q(.590, .010, sg*.026), q(.330, -.020, sg*.034)], [.0085*k, .0070*k], ma, 'Cuero', n=6); hoja(m, q(.335, -.020, sg*.034), uni(-u + s*sg*.15), uni(s*sg + up*.2), .080*k, .026*k, V3, V1, dobla=-.1)      # las patitas, plegadas
    ramita(m, [q(.300, .090, .012), q(.420, .098, -.020), q(.540, .092, .022), q(.660, .090, -.008)], .0075*k, .0040*k, hojas=5, L=.062*k, w=.022*k)
def pistola(m, Q, u, up, lado=1, k=1.0):
    """Las gemelas: el tambor es una cápsula de amapola llena de semillas, el gatillo un zarcillo y la boca una campanilla. En la mira vive una chinita."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Pistola', (0, 0, 0)); ov = lambda x, y, w, h, n=12, p=2.6, z=0.0: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); ch = lambda uu, kk, c, n: mz(B3, B0, min(1, max(0, .40 + .45*n[1] + .1*np.dot(n, up)))); ma = lambda uu, kk, c, n: mz(M3, M0, min(1, max(0, .44 + .26*np.dot(n, up) + .34*n[1] + .08*(kk % 2)))); eje = uni(up*.94 - u*.34); fr = uni(np.cross(s, eje))
    m.loft([ovalo(q(0, 0) + eje*y*k + fr*b*k, s, fr, w*k, h*k, n=11, p=2.5, fase=.5) for y, b, w, h in ((-.150, -.018, .026, .036), (-.138, -.016, .037, .052), (-.088, -.004, .036, .044), (-.020, .000, .033, .037), (.050, .004, .034, .042), (.096, .016, .032, .050))], ma, 'Cuero', jit=.05); m.loft([ovalo(q(0, 0) + eje*y*k + fr*b*k, s, fr, w*k, h*k, n=11, p=2.5, fase=.5) for y, b, w, h in ((-.166, -.020, .024, .034), (-.156, -.019, .039, .055), (-.142, -.017, .039, .054))], oro, 'Metal', jit=.03)
    for z in (1, -1): f = superficie(lambda x, y, z=z: q(0, 0) + eje*(-.052 + y)*k + fr*x*k*z + s*z*.0365*k, lambda x, y, z=z: q(0, 0) + eje*(-.052 + y)*k + fr*x*k*z); huella(m, f, 0, 0, .026, F1, mat='Tela', alto=.005)
    m.caja(q(.030, .112), u, up, s, (.042*k, .040*k, .035*k), ch, 'Metal', b=.35); m.caja(q(.176, .112), u, up, s, (.026*k, .040*k, .034*k), ch, 'Metal', b=.35); m.tubo([q(.070, .158), q(.160, .158)], [.0095*k]*2, oro, 'Metal', n=6)
    R = lambda i, r: q(0, .110) + (up*math.cos(2*math.pi*i/16) + s*math.sin(2*math.pi*i/16))*r*k*(1.06 if i % 2 == 0 else .92); m.loft([np.array([R(i, r) + u*x*k for i in range(16)]) for x, r in ((.066, .026), (.076, .043), (.106, .053), (.136, .047), (.150, .030))], lambda uu, kk, c, n: mz(V3, V1, min(1, max(0, .45 + .45*n[1]))) if kk % 2 else mz(V2, V0, min(1, max(0, .5 + .45*n[1]))), 'Tela', jit=.03)      # el tambor
    [m.mechon(q(.068, .110) + (up*math.cos(a) + s*math.sin(a))*.020*k, uni((up*math.cos(a) + s*math.sin(a)) - u*.25), .034*k, .012*k, .005*k, V2, V0, arriba=-u, quilla=.5, perfil=CORTO) for a in np.linspace(0, 2*math.pi, 9)[:-1]]
    m.tubo([q(x, .122) for x in (.200, .270, .330)], [.0320*k, .0300*k, .0290*k], ch, 'Metal', n=10, jit=.03); m.tubo([q(.196, .084), q(.310, .088)], [.0140*k, .0120*k], oro, 'Metal', n=7); m.loft([ov(x, .122, r, r, n=10, p=2) for x, r in ((.296, .031), (.306, .038), (.326, .038), (.336, .031))], oro, 'Metal', jit=.03)
    c0, c1 = (F3, F0) if lado > 0 else (AM3, AM0); corola(m, q(.330, .122), u, .028*k, .066*k, .070*k, 5, c0, c1, abre=.45); m.gema(q(.338, .122), u, .024*k, .004*k, U2, 'Pelo', n=10, h2=.002)
    p = q(.316, .160); bola(m, p, (.0145*k, .0110*k, .0125*k), CO2, n=9, eje=u); bola(m, p + u*.0135*k, .0062*k, U2, n=7); [m.gema(p + up*.010*k + s*x*k + u*y*k, up, .0030*k, .0016*k, U2, 'Pelo', n=5, jit=0) for x, y in ((.006, .003), (-.006, .003), (.005, -.006), (-.005, -.006))]      # la chinita
    m.tubo([q(-.008, .136), q(-.036, .166), q(-.060, .160)], [.0110*k, .0090*k, .0050*k], oro, 'Metal', n=6); m.tubo([q(.085, .070), q(.082, .026), q(.050, .008), q(.018, .024)], [.0070*k]*4, oro, 'Metal', n=6); m.tubo([q(.046, .070), q(.052, .044), q(.040, .030), q(.032, .040)], [.0060*k, .0056*k, .0050*k, .0040*k], V2, 'Tela', n=5)
    (flor if lado > 0 else margarita)(m, q(.030, .112, .037*lado), s*lado, .032*k)
def funda(m, Q, u, sg):
    """La cartuchera es la funda de la tijera de podar: cuero, una costura de lino y su flor. Q: dónde queda el puño guardada; u: hacia dónde apunta el cañón."""
    u = uni(u); fu = uni(V(sg, 0, -.12)); fu = uni(fu - u*np.dot(fu, u)); s = np.cross(u, fu); q = lambda x, y, z=0.0: np.asarray(Q, float) + u*x + fu*y + s*z
    m.loft([ovalo(q(x, 0, z_), s, fu, a, h, n=12, p=2.6, fase=.5) for x, a, h, z_ in ((.024, .078, .050, sg*-.090), (.036, .084, .056, sg*-.090), (.130, .074, .056, sg*-.100), (.240, .066, .060, sg*-.110), (.345, .070, .066, sg*-.116), (.352, .060, .056, sg*-.116))], lambda uu, kk, cc, n: L1 if uu < .12 else mz(L3, L0, min(1, max(0, .40 + .45*n[1] + .2*np.dot(n, fu)))), 'Cuero', jit=.05)
    f = superficie(lambda x, y: q(.160 + y, .0585, sg*-.104 + x), lambda x, y: q(.16 + y, 0, sg*-.1 + x)); emblema(m, f, 0, 0, .040, alto=.007, cen=O3); [m.tubo([q(.052 + .066*i, .050 + .003*i, sg*-.104 + z*(.062 - .004*i)), q(.090 + .066*i, .052 + .003*i, sg*-.108 + z*(.060 - .004*i))], [.0046]*2, K1, 'Tela', n=4) for i in range(4) for z in (1, -1)]
    [m.tubo([q(.030, .010, sg*-.090 + z), q(-.060, -.004, sg*-.090 + z*.9), P_ + V(0, .0, z*.8)], [.0125, .0120, .0120], L1, 'Cuero', n=6, aplana=.5) for z in (.045, -.045) for P_ in (np.asarray(Q, float) + V(-sg*.075, .125, .080),)]      # las tiras que suben al cinto

# ============================================================================== en qué va cada clase
def vestir(m, t):
    """Lo rígido: sigue a cada pieza del cuerpo."""
    materiales_ropa(m); copete(m, t == 'chaman', dict(chaman=11, guardian=10, rastreador=10)[t]); S_ = (1, -1)
    if t == 'chaman':
        for s in S_: pelaje_pata(m, s); pelaje_brazo(m, s, desde=.55, codo=True); pelaje_pierna(m, s, False, True); tobillera(m, s); pulseras(m, s)
        cinto_chaman(m); corona(m); H.GESTO.get('abejorro', 1) and abejorro_en_flor(m)
    if t == 'guardian':
        for s in S_: pelaje_pata(m, s); pelaje_brazo(m, s, desde=.30, codo=False, ante=.10); pelaje_pierna(m, s, True, False); brazal(m, s); greba(m, s); hombreras(m, s)
        pelaje_cadera(m); faja(m); peto(m); cinto(m, (K0, K2)); tejado(m); yelmo(m)
    if t == 'rastreador':
        for s in S_: botas(m, s)
        for s in S_: l = 'D' if s > 0 else 'I'; H_ = HOMBRO*V(s, 1, 1); m.pieza('Hombrera' + l, H_, 'Hombro' + l); bola(m, H_ + V(-s*.004, -.008, 0), (.132, .132, .130), lambda u, k, c, n: mz(I3, I1, sube(n)), 'Tela', n=14, jit=.04)
        pantalon(m); sombrero(m); abejorro_en_sombrero(m)
def telas(m, E, t, d):
    """Lo blando y las armas: se hacen con la postura ya puesta."""
    if t == 'chaman':
        vestido(m, E, d); nalca(m, E, d)
        if d.get('arma'): Q, a, de = E.agarre('I'); a = a*(1 if a[1] > 0 else -1); cayado(m, Q, a, d.get('mira', V(.30, 0, 1)), largo=d.get('largo', (.860, 1.10)), suena=d.get('suena', 0.0))
    if t == 'guardian':
        reja(m, E, d); a = E.mundo('Escudo' if 'Escudo' in E.W else 'Pecho', V(0, 1.2, 0))
        if d.get('arma'):
            Q, a, de = E.agarre('I'); a = a*(1 if a[1] > 0 else -1) if 'lanza' not in d else a*(1 if a[2] > 0 else -1); tutor(m, Q, a, d.get('mira', V(.30, 0, 1)), largo=d.get('largo', (.86, 1.32)))
            c, N, U = d.get('escudo') or (E.agarre('D')[0] + V(.085, .020, .105), V(.52, .04, .85), Y); girasol(m, c, N, U); N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); d.get('abejorro', 1) and abejorro(m, c + U*.330 + S*.09 + N*.030, uni(N*1.0 - S*.3), uni(U + N*.1), .95)
    if t == 'rastreador':
        impermeable(m, E, d); panuelo(m, E, d); cinto_rastro(m, E); mapa(m, E, d); pala(m, E, d)
        if d.get('arma'): Q, a, de = E.agarre('I'); escopeta(m, Q, d['arma'][1], d.get('mira', V(-.45, .85, .30)))
