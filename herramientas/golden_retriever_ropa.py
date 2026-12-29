"""La ropa y las armas del Golden Retriever: Chamán (la suya), Guardián y Rastreador. Todo se pone y se saca por partes, en las cinco ranuras del juego: casco, armadura,
pantalones, zapatos y arma. Nada lo lleva porque sí:

  Chamán      El bastón es el primer palo que le tiraron. Lo cuidó tanto que le salieron hojas, y sus ramitas le hacen de corona. Al cinto, la bolsa de las cosas perdidas:
              a cada una le anda buscando el dueño, y una es el ovillo de un gato.
  Guardián    Salvavidas del río: hombreras de concha, casco con una ola, flotadores en la lanza y una toalla de capa, porque siempre sale mojado.
  Rastreador  Sombrero con una pluma, pañuelo rojo y un pato de madera al que sacó del agua creyendo que se ahogaba. Las balas que dispara, las va a buscar.

pal(rareza) cambia los colores: normal (gastado), superior (los de siempre), epico (amatista) y legendario (marfil y sol).
"""
import math, random
import numpy as np
from golden_retriever import *
import golden_retriever as G

# ------------------------------------------------------------------------------ colores
M0, M1, M2, M3, M4 = c_('#dfb07a', '#ad7845', '#80532c', '#57361d', '#342012')                                           # madera y corteza
L0, L1, L2, L3 = c_('#cf9058', '#9c623a', '#6c4126', '#3d2517')                                                       # cuero
K0, K1, K2 = c_('#fff8e6', '#f0dcb4', '#c9a878')                                                                      # lino y cuerda
R0, R1, R2, R3 = c_('#ff8f78', '#e5483a', '#b82b30', '#761924')                                                       # rojo: cuentas, pañuelo, ovillo
W0, W1, W2, W3 = c_('#eafaff', '#9fdcf2', '#4fabd6', '#2a6fa8')                                                       # agua
def pal(r='superior', clase='chaman'):
    """Los colores de cada rareza. E: la tela de la clase; T: el ribete; A: acero; O: oro; B: el azul del guardián."""
    g = globals(); g['RAREZA'] = r; q = lambda n, *h: g.update({n + str(i): x for i, x in enumerate(c_(*h))})
    q('E', *dict(normal=('#b4b48c', '#87905f', '#646f48', '#475236', '#2d3525'), superior=('#c3e892', '#7dbb56', '#4b9447', '#2f6d3c', '#1c452b'), epico=('#e3c4ff', '#ad7fe6', '#7b4ebd', '#543089', '#311a57'), legendario=('#ffb9a6', '#ec5f50', '#c23440', '#8c2033', '#541424'))[r])
    q('H', *(dict(normal=('#c8c08c', '#a29a5e', '#75743f', '#565a33', '#373d24'), legendario=('#fffdf2', '#fbeec8', '#ecd08c', '#c89a48', '#8e642c')).get(r) or tuple('#%02x%02x%02x' % tuple(int(round(255*(x*12.92 if x <= .0031308 else 1.055*x**(1/2.4) - .055))) for x in g['E' + str(i)]) for i in range(5))))      # las hojas: del color de la tela, menos en la legendaria, que son de oro y marfil
    q('P', *(('#fffdf2', '#f3e2b8', '#d2ab62') if r == 'legendario' else ('#f0655a', '#d63a3a', '#9c2430')))                     # el pañuelo
    q('T', *dict(normal=('#cdb086', '#9c7b50', '#6b5133'), superior=('#ffb75c', '#ee8b2c', '#a9531d'), epico=('#ffe08e', '#e8a93c', '#9c6420'), legendario=('#fff3a8', '#ffc640', '#c67f1c'))[r])
    q('O', *dict(normal=('#d2bb95', '#a88a5e', '#7a6040', '#4d3b27'), superior=('#fff2ae', '#ffd05a', '#dc982e', '#8b571a'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbd6', '#ffdf6e', '#f2ad32', '#a8681c'))[r])
    q('A', *dict(normal=('#c9ccd2', '#8f949e', '#676c78', '#474b56', '#2c2f38'), superior=('#eaf3fd', '#b2c2d8', '#7f92b0', '#546684', '#313d55'), epico=('#f3e6ff', '#c9a4f4', '#9468cc', '#643f98', '#3a2160'), legendario=('#ffffff', '#f6ecd4', '#ddc79c', '#ae9263', '#6f5838'))[r])
    q('B', *dict(normal=('#b9c0c9', '#818b99', '#5d6878', '#434c5b', '#2a313d'), superior=('#cfe9ff', '#76b6f0', '#3c7fd2', '#265aa6', '#17366a'), epico=('#ecd6ff', '#b98af0', '#8450c8', '#5a3095', '#341a5c'), legendario=('#ffe9b0', '#f07a5e', '#c23440', '#8c2033', '#541424'))[r])      # la coraza legendaria va carmesí: de marfil se perdía contra el pelo
    if clase == 'rastreador' and r == 'superior': q('E', '#a9c47c', '#6f9450', '#47703c', '#2f5131', '#1d3424')                    # verde musgo, para no confundirlo con el chamán
    g['GEMA'] = dict(normal='Gema', superior='Gema', epico='GemaE', legendario='Sol')[r]
pal()
def materiales_ropa(m):
    m.material('GemaE', (.14, .05, .18), emis=(.62, .22, 1.0), fuerza=1.05, rug=.2); m.material('Vela', (.12, .08, .03), emis=(1.0, .52, .12), fuerza=1.2, rug=.5)
LUCES_ROPA = ('GemaE', 'Vela')
def oro(u, k, c, n): return mz(O2, O1, min(1, max(0, .55 + .6*n[1])))
def dorado(u, v, p, n, d): return O0 if d < .006 else mz(O2, O1, min(1, max(0, .55 + .5*n[1])))
def azul(base=.46, canto=.011): return lambda u, v, p, n, d: B0 if d < canto else mz(B4, B1, min(1, max(0, base + .50*n[1] + .14*n[2])))
def acero(base=.46, canto=.010): return lambda u, v, p, n, d: A0 if d < canto else mz(A3, A0, min(1, max(0, base + .50*n[1] + .14*n[2])))
ESC_T = (math.radians(1)*.31, 1.0)

# ------------------------------------------------------------------------------ dibujos y cositas
DEDOS_H = ((-.72, .30, .20, .27, 24), (-.26, .72, .20, .29, 8), (.26, .72, .20, .29, -8), (.72, .30, .20, .27, -24))
PALMA = [(0, -.62), (.28, -.70), (.56, -.60), (.64, -.36), (.48, -.10), (.24, .14), (0, .22), (-.24, .14), (-.48, -.10), (-.64, -.36), (-.56, -.60), (-.28, -.70)]
def huella(m, f, u0, v0, r, col, esc=(1, 1), alza=0.0, mat='Metal', alto=.012):
    """La pata de los perros, en relieve."""
    q = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in P]; pf = [(0, 0), (.16, alto*.8), (.42, alto)]; relieve(m, f, q(PALMA), pf, col, mat, alza, esc=esc)
    for x, y, a, b, g in DEDOS_H: g = math.radians(g); relieve(m, f, q([(x + a*math.cos(t)*math.cos(g) - b*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, 11)[:-1]]), pf, col, mat, alza, esc=esc)
def sol(m, f, u0, v0, r, esc=(1, 1), alza=0.0, mat='Metal', rayos=12, col=None, cen=None, alto=.010):
    """Su emblema: un sol con la huella al medio."""
    col = col or (lambda i, j, c, n: mz(O2, O0, min(1, max(0, .45 + .5*n[1])))); q = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in P]
    for k in range(rayos): a = 2*math.pi*k/rayos; L = 1.0 if k % 2 == 0 else .84; w = .115; P = [(math.cos(a + w*1.5)*.60, math.sin(a + w*1.5)*.60), (math.cos(a + w)*.70, math.sin(a + w)*.70), (math.cos(a)*L, math.sin(a)*L), (math.cos(a - w)*.70, math.sin(a - w)*.70), (math.cos(a - w*1.5)*.60, math.sin(a - w*1.5)*.60)]; relieve(m, f, q(P), [(0, 0), (.45, alto*.8)], col, mat, alza, esc=esc)
    relieve(m, f, q([(math.cos(t)*.56, math.sin(t)*.56) for t in np.linspace(0, 2*math.pi, 21)[:-1]]), [(0, 0), (.07, alto), (.16, alto), (.20, alto*.35), (.24, alto*.35)], lambda i, j, c, n: col(i, j, c, n) if i < 2 else (cen if cen is not None else O3), mat, alza, esc=esc); huella(m, f, u0, v0 - .02*r/esc[1], r*.40, col, esc, alza + alto*.35, mat, alto*.9)
def hoja(m, p, d, n, L, w, c0, c1, dobla=0.0, mat='Tela', nervio=True, pliegue=.35, forma=((0, .10), (.12, .52), (.30, .95), (.48, 1.0), (.68, .78), (.86, .38), (1, .02))):
    """Una hoja: dos paños que se quiebran en el nervio."""
    d = uni(d); n = uni(np.asarray(n, float)); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); ce = lambda u: p + d*L*u + n*dobla*L*u*u; g = .007; S = []
    for u, f in forma: c = ce(u); e = w*f; S.append(np.array([c - s*e - n*pliegue*e, c + n*g, c + s*e - n*pliegue*e, c - n*g*.8]))
    m.loft(S, lambda u, k, c, nn: mz(c0, c1, min(1, max(0, .20 + .65*u + (.12 if k in (0,) else -.08)))), mat, (True, False), jit=.05, jit_p=.05)
    if nervio: m.tubo([ce(u) + n*(g + .001) for u in (.02, .35, .65, .92)], [.0052, .0046, .0036, .0016], mz(c1, K0, .55), mat, n=4, jit=0)
def pluma_(m, p, d, n, L, w, c0, c1, c2=None):
    d = uni(d); n = uni(np.asarray(n, float) - d*np.dot(n, d)); s = np.cross(n, d); S = []
    for u, f in ((0, .10), (.10, .50), (.28, .92), (.52, 1.0), (.74, .84), (.90, .46), (1, .04)): c = p + d*L*u - n*.18*L*u*u; S.append(np.array([c - s*w*f, c + n*.008, c + s*w*f, c - n*.006]))
    m.loft(S, lambda u, k, c, nn: (c2 if c2 is not None and u > .70 else mz(c0, c1, u)), 'Tela', (True, False), jit=.05); m.tubo([p + d*L*u - n*.18*L*u*u + n*.009 for u in (-.10, .3, .6, .92)], [.0062, .0056, .0040, .0016], K1, 'Tela', n=4, jit=0)
def cuentas(m, P, r, cols, mat='Piel', paso=1.9):
    """Una sarta de cuentas a lo largo de una línea."""
    P = [np.asarray(q, float) for q in P]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); n = max(2, int(L[-1]/(r*paso)))
    for i in range(n): p = curva(cl, L[-1]*(i + .5)/n); d = uni(curva(cl, min(L[-1], L[-1]*(i + .6)/n)) - curva(cl, L[-1]*(i + .4)/n)); bola(m, p, (r, r*.88, r), cols[i % len(cols)], mat, n=8, eje=d, jit=.04)

# ------------------------------------------------------------------------------ telas en su lugar
def torso_en(E):
    """La superficie del cuerpo ya posado: f(grados, y, k) -> punto. k: cuánto se separa."""
    def f(g, y, k=0.0):
        x = G.P_C(g, y, k) if y < .86 else G.P_T(g, y, k) if y > .92 else mz(G.P_C(g, y, k), G.P_T(g, y, k), (y - .86)/.06); w = suave((y - .80)/.20); return mz(E.mundo('Cadera', x), E.mundo('Torso', x), w)
    return f
def tunica(m, E, y0, y1, k, col, pz='Tunica', pliegues=9, n=44, filas=9, amp=.008):
    """El cuerpo de la túnica: del cuello a la cintura."""
    f = torso_en(E); m.pieza(pz, (0, 0, 0)); S = []
    for i in range(filas): y = y0 + (y1 - y0)*i/(filas - 1); S.append(np.array([f(g, y, k + amp*math.cos(math.radians(g*pliegues) + y*7)*min(1, (y1 - y)/.12)) for g in np.linspace(0, 360, n + 1)[:-1]]))
    m.loft(S, lambda u, kk, c, nn: col(y0 + (y1 - y0)*u, 360*(kk + .5)/n, nn), 'Tela', (False, False), jit=.035)
def falda(m, E, y0, y1, k0, vuelo, col, pz='Falda', n=52, filas=10, pliegues=11, amp=.020, viento=V(0, 0, 0), puntas=0.0, npuntas=9, abre=None):
    """La falda, que cae de la cadera y se acomoda sobre las piernas como estén."""
    f = torso_en(E); m.pieza(pz, (0, 0, 0)); an = np.linspace(0, 360, n + 1)[:-1]; pts, rad = [], []
    for l in 'DI':
        a, b, c = E.pos['Muslo' + l], E.pos['Canilla' + l], E.pos['Pie' + l]
        for t in np.linspace(0, 1, 9): pts += [mz(a, b, t), mz(b, c, t)]; rad += [G.RM(t) + .080, G.RC(t) + .100]
    pts, rad = np.array(pts), np.array(rad); arr = np.array([f(g, y0, k0) for g in an]); c0 = arr.mean(0); R0 = np.linalg.norm(arr - c0, axis=1); Dg = [uni((p - c0)*V(1, 0, 1)) for p in arr]; alto = [c0[1] - (y0 - y1)*i/(filas - 1) for i in range(filas)]; rs = np.zeros((filas, n)); ce = []
    pie = (E.pos['PieD'] + E.pos['PieI'])/2
    for i, y in enumerate(alto):
        u = i/(filas - 1); c = mz(c0, V((pie[0] + c0[0])/2, 0, (pie[2] + c0[2])/2), u*.8); c[1] = y; ce.append(c); cerca = np.abs(pts[:, 1] - y) < .10
        for j, d in enumerate(Dg):
            r = R0[j] + vuelo*u; q = pts[cerca]; rr = rad[cerca]
            if len(q): lat = (q - c); al = lat @ d; pe = np.linalg.norm(lat - np.outer(al, d) - np.outer(lat[:, 1], Y), axis=1); w = np.sqrt(np.maximum(0, rr**2 - np.minimum(pe, rr)**2)); r = max(r, float(np.max(np.where(pe < rr, al + w, 0))))
            rs[i, j] = r
    for i in range(1, filas): rs[i] = np.maximum(rs[i], rs[i - 1]*.985)
    for _ in range(3): rs = np.maximum(rs, (np.roll(rs, 1, 1) + np.roll(rs, -1, 1))/2)
    rs = .5*rs + .25*(np.roll(rs, 1, 1) + np.roll(rs, -1, 1)); S = []
    for i in range(filas):
        u = i/(filas - 1); fila = []
        for j, g in enumerate(an):
            r = rs[i, j] + amp*u*(.55 + .45*math.sin(g*.05 + 1))*math.cos(math.radians(g*pliegues) + .8*math.sin(math.radians(g*2))); p = ce[i] + Dg[j]*r + np.asarray(viento, float)*u*u*.35
            if i == filas - 1 and puntas: p = p - Y*puntas*(.5 + .5*math.cos(math.radians(g*npuntas)))
            fila.append(p)
        S.append(np.array(fila))
    m.loft(S, lambda u, kk, c, nn: col(u, 360*(kk + .5)/n, nn), 'Tela', (False, False), jit=.035); m.loft([q*1 - (q - q.mean(0))*V(1, 0, 1)*.035 for q in S[::-1][:4]], lambda u, kk, c, nn: E4, 'Tela', (False, False), hueco=True, jit=.02); return S
def manga(m, E, l, hasta, r0, r1, col, cae=.05, n=20, filas=9, desde=-.10):
    """La manga, del hombro hasta donde llegue por el antebrazo (0 a 1), abierta en la punta."""
    sg = 1 if l == 'D' else -1; H, C, W = E.pos['Brazo' + l], E.pos['Antebrazo' + l], E.pos['Mano' + l]; H0 = H + uni(H - C)*.05 - X*sg*.04; F = mz(C, W, hasta); cl = [(0, H0), (.50, C), (1, F)]; cl = [(0, H0), (.25, mz(H0, C, .5)), (.52, C), (.78, mz(C, F, .55)), (1, F)]; m.pieza('Manga' + l, (0, 0, 0)); S = []; N = None
    for i in range(filas):
        u = i/(filas - 1); c = curva(cl, u); d = uni(curva(cl, min(1, u + .06)) - curva(cl, max(0, u - .06))); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .12 else uni(-Z - d*np.dot(-Z, d)); s = np.cross(ab, d); r = mz(r0, r1, suave(u)); S.append(np.array([c + (s*math.cos(a)*r + ab*math.sin(a)*(r + (cae*u**2.2 if math.sin(a) > 0 else 0)))*(1 + .030*math.cos(a*7 + u*3)*u) for a in (2*math.pi*(k + .5)/n for k in range(n))]))
    m.loft(S, lambda u, kk, c, nn: col(u, kk, nn), 'Tela', (True, False), jit=.035); cen = lambda q: q.mean(0); m.loft([cen(q) + (q - cen(q))*.93 for q in S[::-1][:4]], lambda *a: E4, 'Tela', (False, False), hueco=True, jit=.02)
    a, b = S[-1], S[-1] + (S[-1] - S[-2])*.10; return S

def lona(m, E, col, pz='Capa', y0=1.405, y1=.880, w0=70, w1=74, sale=(.060, .185), viento=V(0, 0, 0), nx=17, ny=13, grosor=.012, onda_=.022, puntas=0.0):
    """Una capa corta, que termina justo sobre la cola para que se mueva libre. Devuelve su superficie f(x, t), con x de -1 a 1 y t de 0 a 1 hacia abajo."""
    f = torso_en(E); m.pieza(pz, (0, 0, 0)); vi = np.asarray(viento, float)
    def p(x, t):
        g = 180 - x*mz(w0, w1, t); y = y0 - (y0 - y1)*t - puntas*max(0.0, t)**6*(.5 + .5*math.cos(x*9.4)); b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); hombro = .055*math.exp(-((abs(x) - .92)/.30)**2)*math.exp(-((t - .10)/.22)**2)
        return b + n*(mz(sale[0], sale[1], max(0.0, t)**1.2) + hombro + onda_*t*math.cos(x*8.5 + .7)*(1 - .3*abs(x))) + vi*t*t*(1 - .2*x*x) - Y*max(0, .87 - y)
    s = superficie(p, lambda x, t: f(180 - x*70, 1.15, -.30)); pano(m, s, np.linspace(-1, 1, nx), np.linspace(0, 1, ny), grosor, col, 'Tela', jit=.035); return lambda x, t, k=grosor: (lambda q: (q[0] + q[1]*k, q[1]))(s(x, t))


# ============================================================================== CHAMÁN
def bolsa(m, a, d, s, k=1.0):
    """La bolsa de las cosas perdidas: a cada una le anda buscando el dueño."""
    c = a - Y*.105*k + d*.050*k; m.loft([ovalo(c + Y*y*k, s, d, w*k, t*k, n=14, p=2.5, fase=.5) for y, w, t in ((-.122, .040, .026), (-.112, .086, .058), (-.075, .118, .084), (-.030, .121, .087), (.020, .098, .068), (.056, .070, .048), (.074, .068, .047), (.100, .094, .066))], lambda u, kk, cc, n: mz(L2, L0, .45 + .4*n[1]), 'Cuero', jit=.05); P = [c + (s*math.cos(t)*.074 + d*math.sin(t)*.052 + Y*.064)*k for t in np.linspace(0, 2*math.pi, 17)]; cuerda(m, P, .0100*k, K0, K2); [m.mechon(c + (s*math.cos(t)*.088 + d*math.sin(t)*.061 + Y*.094)*k, uni(s*math.cos(t) + d*math.sin(t) + Y*.9), .034*k, .020*k, .008*k, L2, L0, quilla=.6, mat='Cuero') for t in np.linspace(0, 2*math.pi, 12)[:-1]]
    relieve_ = c + d*.080*k - Y*.030*k; m.caja(relieve_ + s*.030*k, s, Y, d, (.030*k, .026*k, .005), T1, 'Cuero', b=.3); costura(m, [(relieve_ + (s*(.030 + dx) + Y*dy)*k + d*.004, d, s if dy else Y) for dx, dy in ((-.026, 0), (.026, 0), (0, .022), (0, -.022))], .010*k, .0035*k, K0)
    o = c + Y*.105*k                                                                                                  # lo que se asoma: el ovillo de un gato, una llave, un botón, una pluma y un cascabel
    q = o + s*.034*k + d*.012*k + Y*.012*k; bola(m, q, .050*k, R1, 'Tela', n=12, jit=.03)
    for e, f0 in ((V(.3, 1, .2), 0), (V(1, .2, .3), .4), (V(-.3, .4, 1), .8), (V(.7, -.6, .5), 1.2)): aro(m, q, e, .0505*k, .0065*k, R0, 'Tela', n=14, n2=5)
    q = o - s*.040*k + Y*.030*k + d*.010*k; u_ = uni(Y + s*-.25); aro(m, q + u_*.020*k, d, .022*k, .0065*k, O1, n=12, n2=6); m.tubo([q, q - u_*.060*k], [.0065*k]*2, O2, 'Metal', n=6)
    pluma_(m, o - s*.010*k - d*.020*k, uni(Y + s*.20 - d*.10), d, .150*k, .022*k, W3, W2, W0); disco(m, o + s*.002*k + d*.050*k - Y*.004*k, uni(d + Y*.5), .024*k, .006*k, W1, 'Piel', n=12, col_canto=W2); [m.gema(o + (s*(.002 + dx) + Y*(-.004 + dy*.8) + d*(.057 - dy*.4))*k, uni(d + Y*.5), .0042*k, .002, W3, 'Piel', n=5) for dx in (-.007, .007) for dy in (-.007, .007)]
def calabaza(m, a, d, s, k=1.0):
    """Agua del río, para el que llegue cansado."""
    c = a - Y*.070*k + d*.046*k; m.loft([ovalo(c + Y*y*k, s, d, r*k, r*k, n=12, p=2.1, fase=.5) for y, r in ((-.120, .030), (-.108, .060), (-.060, .078), (-.010, .064), (.022, .036), (.044, .034), (.066, .044), (.086, .036), (.096, .020))], lambda u, kk, cc, n: mz(T2, T0, .35 + .45*n[1] + .2*u), 'Piel', jit=.04); m.loft([ovalo(c + Y*y*k, s, d, r*k, r*k, n=8, fase=.5) for y, r in ((.090, .016), (.112, .020), (.122, .014))], M1, jit=.05); aro(m, c + Y*.030*k, Y, .038*k, .0085*k, E2, 'Tela', n=14, n2=5)
    rr = lambda y: float(np.interp(y, (-.120, -.108, -.060, -.010, .022), (.030, .060, .078, .064, .036)))
    for y0, c_1, w in ((-.052, W0, .0050), (-.068, W3, .0044)): P = [(c + (uni(d*math.cos(t) + s*math.sin(t))*rr(y0 + .007*math.sin(t*7))*.985 + Y*(y0 + .007*math.sin(t*7)))*k) for t in np.linspace(0, 2*math.pi, 57)]; m.tubo(P, [w*k]*57, c_1, 'Piel', n=5, jit=0, tapas=(False, False))

def cinto_chaman(m):
    m.pieza('Cinto', (0, .870, -.005), 'Cadera')
    for y, k, f0 in ((.868, .060, 0), (.838, .062, .5)): cuerda(m, [G.P_C(g, y, k) for g in np.linspace(0, 360, 41)], .0205, K0, K2, n=6)
    d = polar(0); a = G.P_C(0, .850, .082); q = superficie(lambda x, y: a + X*x + Y*y - Z*(x*x + y*y)*.5, lambda x, y: a - Z); disco(m, a, Z, .076, .016, M1, 'Cuero', n=16, col_canto=M0); sol(m, q, 0, 0, .070, alza=.014, rayos=12, alto=.007)
    for x, L in ((-.045, .20), (-.068, .16)): P = [a + V(x, -.050, .004), a + V(x - .010, -.050 - L*.5, .020), a + V(x - .004, -.050 - L, .014)]; cuerda(m, P, .0100, K0, K2); bola(m, P[-1] - Y*.012, .017, T1, 'Piel', n=8); [m.mechon(P[-1] - Y*.020, uni(V(math.cos(t)*.25, -1, math.sin(t)*.25)), .055, .008, .006, K2, K0, quilla=.8) for t in np.linspace(0, 5.2, 6)]
    for g, fn, k in ((52, bolsa, 1.38), (-56, calabaza, 1.28)): d = polar(g); fn(m, G.P_C(g, .862, .070), d, uni(np.cross(Y, d)), k)

def sandalia(m, sg, col0, col1, hojita=True):
    """Suela, correas y una hoja en el empeine. Los dedos quedan afuera: con ellos nada y se agarra."""
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; K = TOBILLO*V(sg, 1, 1); R = RODILLA*V(sg, 1, 1); e = uni(K - R); m.en('Pie' + l); bo = lambda z, y, a, b: ovalo(V(x + sg*.004, y, z), X, Y, a, b, b, n=14, p=2.6, fase=.5)
    m.loft([bo(-.160, .026, .074, .022), bo(-.120, .024, .110, .026), bo(-.030, .022, .132, .026), bo(.070, .022, .146, .026), bo(.150, .024, .148, .024), bo(.190, .026, .130, .016)], lambda u, k, c, n: L3 if n[1] < .4 else L1, 'Cuero', jit=.05)
    for z, h, w, r in ((.086, .078, .146, .021), (.010, .102, .134, .021)): m.tubo([V(x + sg*.004 + math.sin(a)*w, .070 + math.cos(a)*h, z - .012*math.cos(a)) for a in np.linspace(-1.75, 1.75, 13)], [r]*13, lambda u, k, c, n: mz(L2, L0, .45 + .5*n[1]), 'Cuero', n=6, aplana=.55)
    if hojita: hoja(m, V(x, .186, -.020), V(0, -.42, 1), V(0, 1, .4), .150, .050, H3, H1, dobla=-.12); hoja(m, V(x + .012, .192, -.024), V(.55, -.32, .8), V(.2, 1, .3), .110, .036, H3, H0, dobla=-.10); m.gema(V(x, .196, -.004), V(0, 1, .4), .020, .014, R1, 'Piel', n=8)
    m.en('Canilla' + l); RC_ = G.RC                                                                                   # las vendas de la canilla
    for i, t in enumerate(np.arange(.26, 1.0, .095)): r = RC_(t) + .022; S, N = marco(e, V(0, .1, 1)); q = lambda tt, r_: np.array([p + e*.018*(1 if i % 2 else -1)*np.dot(uni(p - mz(R, K, tt)), S) for p in ovalo(mz(R, K, tt), S, N, r_, r_, n=14, p=2.2, fase=.5)]); m.loft([q(t - .060, r - .014), q(t - .042, r + .001), q(t + .042, r - .001), q(t + .060, r - .015)], col0 if i % 2 else col1, 'Tela', jit=.05)

def muneca_chaman(m, sg):
    """Vendas en un brazo y pulseras de cuentas en el otro."""
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); S, N = marco(e, V(sg, .35, -.35)); m.en('Antebrazo' + l)
    if sg > 0:
        for i, t in enumerate(np.arange(.42, .96, .085)): r = G.RA(t) + .017; q = lambda tt, r_: np.array([p + e*.016*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W, tt)), S) for p in ovalo(mz(C, W, tt), S, N, r_, r_, n=13, p=2.2, fase=.5)]); m.loft([q(t - .054, r - .013), q(t - .038, r + .001), q(t + .038, r - .001), q(t + .054, r - .014)], E2 if i % 2 else E1, 'Tela', jit=.05)
    else:
        for t, r, cols in ((.90, .0150, (R1, R1, T1)), (.80, .0125, (E1, T0, E2)), (.71, .0140, (M1, M0))): c = mz(C, W, t); rr = G.RA(t) + r*.7; cuentas(m, [c + (S*math.cos(a) + N*math.sin(a))*rr for a in np.linspace(0, 2*math.pi, 21)], r, cols)

def corona(m):
    """La corona, de ramitas de su propio palo: le brotan hojas, una bellota y una flor. Deja libres las orejas y el remolino."""
    m.pieza('Casco', h_(0, .20, 0), 'Cabeza'); an = np.linspace(0, 2*math.pi, 33); P = []
    for a in an: q = m.pegar(['Cabeza', 'Copete'], [h_(math.sin(a)*1.0, .205 + .045*math.cos(a) + (.0 if abs(math.sin(a)) < .8 else .02), math.cos(a)*1.0 - .02)], [V(-math.sin(a), 0, -math.cos(a))])[0]; P.append((q[0] + q[1]*.012) if q else P[-1])
    P = [mz(p, (P[i - 1] + P[(i + 1) % 32])/2, .5) for i, p in enumerate(P[:-1])]; P.append(P[0])
    for k, r, f0, co in ((0, .0175, 0, (M1, M3)), (1, .0145, 2.1, (M0, M2)), (2, .0135, 4.2, (M2, M3))): m.tubo([p + uni((p - h_(0, p[1] - HC[1], -.02)))*.016*math.cos(i*1.15 + f0) + Y*.018*math.sin(i*1.15 + f0) for i, p in enumerate(P)], [r]*33, lambda u, kk, c, n, co=co: mz(co[1], co[0], min(1, max(0, .45 + .5*n[1]))), 'Cuero', n=6, tapas=(False, False), jit=.06)
    en = lambda g: P[int(round((g % 360)/360*32)) % 32]; az = random.Random(21)
    for sg in (1, -1):                                                                                                # dos ramas, como astas chicas
        b = en(sg*68) + V(0, .006, -.02); t0 = [b, b + V(sg*.050, .110, -.030), b + V(sg*.078, .210, -.015), b + V(sg*.060, .310, .010), b + V(sg*.074, .392 if sg > 0 else .350, .000)]; m.tubo(t0, [.026, .021, .017, .012, .006], lambda u, k, c, n: mz(M3, M1, min(1, max(0, .45 + .5*n[1]))), 'Cuero', n=6, jit=.07)
        for i, dx, dy, dz, L in ((1, .9, .55, .1, .120), (2, -.55, .75, .15, .100), (3, .85, .65, -.1, .085)): a = t0[i]; e = a + uni(V(sg*dx, dy, dz))*L; m.tubo([a, mz(a, e, .5) + Y*.010, e], [.014, .010, .004], lambda u, k, c, n: mz(M3, M1, min(1, max(0, .45 + .5*n[1]))), 'Cuero', n=5, jit=.07); hoja(m, e - uni(e - a)*.012, uni(V(sg*dx, .35, dz + .3)), V(0, .6, .8), .100, .034, H3, H1 if i != 2 else E0, dobla=-.18); hoja(m, e - uni(e - a)*.018, uni(V(sg*dx*.3, 1, dz - .2)), V(0, .3, 1), .082, .028, H3, H0, dobla=-.12)
        hoja(m, t0[-1] - Y*.012, V(sg*.3, 1, .15), V(0, .1, 1), .100, .032, H3, H0, dobla=-.1)
    for i, g in enumerate((-46, -34, -21, 21, 34, 46, 92, 108, 124, 140, 156, 172, 188, 204, 220, 236, 252, 268)):       # hojas echadas hacia atrás alrededor de la cinta
        p = en(g); d = uni((p - h_(0, p[1] - HC[1], -.02))*V(1, 0, 1)); ade = abs(((g + 180) % 360) - 180) < 60; hoja(m, p + d*.014, uni(V(d[0]*(1.2 if ade else .6), .55 if ade else -.25, d[2]*.4 - (.25 if ade else .0)) + (0 if ade else V(0, -.25 if i % 2 else .45, 0))), uni(d + Y*.4), az.uniform(.100, .125), .036, E3 if i % 3 else T2, (H1, H0, E2)[i % 3] if i % 5 else T1, dobla=-.14)
    p = en(0); m.gema(p + V(0, .008, .022), V(0, .15, 1), .036, .026, V(1, 1, 1), GEMA, n=8); aro(m, p + V(0, .008, .018), V(0, .15, 1), .037, .0085, O1, n=14, n2=6)
    p = en(-33) + V(-.004, .016, .024); bola(m, p, (.022, .030, .022), T1, 'Piel', n=9, eje=uni(V(-.3, -1, .4))); m.loft([ovalo(p + uni(V(.3, 1, -.4))*h, X, Z, r, r, n=9, fase=.5) for h, r in ((.004, .027), (.018, .025), (.028, .010))], M2, 'Cuero', jit=.08)      # la bellota
    p = en(33) + V(.004, .014, .026)
    for k in range(6): a = 2*math.pi*k/6; hoja(m, p, uni(V(math.cos(a), math.sin(a), .35)), V(0, 0, 1), .042, .015, K1, K0, nervio=False, dobla=.1)
    m.gema(p + V(0, 0, .010), Z, .012, .010, T1, 'Piel', n=7)
    p = en(-88) + V(-.020, -.010, .010); q = [p, p + V(-.020, -.080, .010), p + V(-.014, -.165, .016)]; cuentas(m, q, .0145, (R1, T0, R1, E1, R1)); pluma_(m, q[-1] - Y*.004, V(-.10, -1, .06), V(-1, 0, .3), .165, .030, R3, R1, K0); pluma_(m, q[-1] - Y*.004, V(.12, -1, -.10), V(-1, 0, .3), .125, .024, W3, W1)      # el colgante rojo de siempre

def totem(m, Q, a, d, largo=(1.02, 1.12), k=1.0, brota=1.0):
    """El bastón: el primer palo que le tiraron. Arriba tallado con la cara de un perro; al medio, las marcas de sus propios dientes. Q: dónde lo toma; a: hacia arriba; d: hacia dónde
    mira la cara tallada."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + a*y + d*z)*k; m.pieza('Totem', (0, 0, 0)); az = random.Random(3); co = lambda u, kk, c, n: mz(M3, M0, min(1, max(0, .42 + .30*float(np.dot(n, Y)) + .20*(kk % 2) + .16*float(np.dot(n, d)))))
    y0, y1 = -largo[0], largo[1] - .34; N = 17; L = [(.020*math.sin(y*5.1 + 1) + .012*math.sin(y*11), y, .016*math.cos(y*4.3)) for y in np.linspace(y0, y1, N)]; cen = lambda y: (float(np.interp(y, [p[1] for p in L], [p[0] for p in L])), float(np.interp(y, [p[1] for p in L], [p[2] for p in L]))); L = [(x*(min(1, abs(y)/.22)), y, z*(min(1, abs(y)/.22))) for x, y, z in L]
    rr = lambda y: .034 + .006*math.sin(y*9) + .010*max(0, (y - .4)/.5) - .006*max(0, (-.6 - y)/.4); m.tubo([q(*p) for p in L], [rr(p[1])*k*(1.25 if i == 0 else 1) for i, p in enumerate(L)], co, 'Cuero', n=8, arriba=d, jit=.07)
    for y, t, r in ((.30, .6, .030), (-.34, 3.4, .026), (-.72, 1.8, .028), (.52, 4.4, .026)): x, z = cen(y); e = s*math.cos(t) + d*math.sin(t); m.gema(q(x, y, z) + e*rr(y)*k*.86, e, r*k, .016*k, M2, 'Cuero', n=7); m.gema(q(x, y, z) + e*rr(y)*k*1.10, e, r*.5*k, .010*k, M3, 'Cuero', n=6)      # nudos
    # la empuñadura de cuero verde y las marcas de los dientes
    for i, y in enumerate(np.arange(-.085, .10, .030)): m.loft([ovalo(q(*(lambda c: (c[0]*min(1, abs(y)/.22), y + dy, c[1]*min(1, abs(y)/.22)))(cen(y))), s, d, r*k, r*k, n=9, fase=.5) for dy, r in ((-.017, .035), (-.010, .041), (.010, .041), (.017, .035))], E2 if i % 2 else E3, 'Tela', jit=.05)
    for y, t in ((.185, .9), (.215, .55), (.245, .9), (.205, -.5), (.238, -.8), (.180, -.85)): e = d*math.cos(t) + s*math.sin(t); x, z = cen(y); f0 = min(1, abs(y)/.22); m.trazo([(q(x*f0, y - .012, z*f0) + e*rr(y)*k*1.01, e), (q(x*f0, y, z*f0) + e*rr(y)*k*1.03, e), (q(x*f0, y + .012, z*f0) + e*rr(y)*k*1.01, e)], .0085*k, .003*k, M0, 'Cuero', lambda w: .4 + math.sin(math.pi*w)*.8)
    cx, cz = cen(y1); T = lambda x, y, z=0.0: q(cx + x, y1 + y, cz + z)                                                # la cabeza tallada
    li = lambda b=.5: lambda u, kk, c, n: mz(M3, M0, min(1, max(0, b + .30*float(np.dot(n, a)) + .30*float(np.dot(n, d)))))
    ov = lambda y, w, f, b, z=0.0: ovalo(T(0, y, z), s, d, w*k, f*k, b*k, n=14, p=3.2, fase=.5); m.loft([ov(-.040, .052, .052, .052), ov(-.010, .098, .090, .090), ov(.030, .118, .104, .104), ov(.150, .122, .106, .108), ov(.215, .112, .096, .100), ov(.245, .078, .066, .070)], li(.46), 'Cuero', jit=.05)
    m.loft([ovalo(T(0, .070 + dy, z), s, a, w*k, h*k, n=12, p=2.6, fase=.5) for z, w, h, dy in ((.080, .070, .052, 0), (.130, .064, .046, -.002), (.166, .050, .036, -.004), (.176, .030, .020, -.002))], li(.58), 'Cuero', jit=.05); bola(m, T(0, .092, .172), (.026*k, .018*k, .016*k), M4, 'Cuero', n=9, eje=a); m.tubo([T(-.040, .038, .164), T(-.018, .030, .176), T(0, .038, .178), T(.018, .030, .176), T(.040, .038, .164)], [.0045*k]*5, M4, 'Cuero', n=5)
    for sg in (1, -1):
        m.gema(T(sg*.050, .150, .100), d, .026*k, .018*k, M4, 'Cuero', n=9); m.gema(T(sg*.050, .150, .106), d, .0185*k, .016*k, V(1, 1, 1), GEMA, n=8)                                                              # los ojos, que brillan verdes al curar
        m.loft([ovalo(T(sg*x, y, z), d, a, w*k, .020*k, n=8, p=2.6, fase=.5) for x, y, z, w in ((.105, .205, .010, .046), (.142, .190, .014, .056), (.156, .120, .018, .054), (.150, .060, .022, .034), (.146, .030, .022, .010))], li(.36), 'Cuero', jit=.05)      # orejas caídas
        m.trazo([(T(sg*.030, .178 + .004, .106), d), (T(sg*.054, .188, .104), d), (T(sg*.078, .176, .096), d)], .0075*k, .006*k, M4, 'Cuero', lambda w: 1)
        p = [T(sg*.156, .050, .020), T(sg*.166, -.020, .024), T(sg*.160, -.085, .024)]; cuentas(m, p, .0135*k, (R1, T0, R1)); pluma_(m, p[-1], uni(-a + s*sg*.12), d, .150*k, .028*k, R3, R1, K0); pluma_(m, p[-1] - d*.012, uni(-a - s*sg*.18), d, .112*k, .022*k, E3, E1)
    # arriba, la piedra verde agarrada por las ramas, y las hojas que le brotaron
    c = T(0, .330, 0); m.gema(c, a, .060*k, .088*k, V(1, 1, 1), GEMA, n=7, h2=.064*k)
    for i in range(5): t = 2*math.pi*i/5 + .3; e = s*math.cos(t) + d*math.sin(t); m.tubo([T(0, .225, 0) + e*.056*k, T(0, .275, 0) + e*.086*k, T(0, .335, 0) + e*.074*k, T(0, .385 + .03*(i % 2), 0) + e*.048*k], [.020*k, .016*k, .011*k, .004*k], co, 'Cuero', n=6, jit=.06)
    for i in range(int(round(9*brota))): t = 2*math.pi*i/9 + .5; e = s*math.cos(t) + d*math.sin(t); y = .240 + .030*(i % 3); hoja(m, T(0, y, 0) + e*.082*k, uni(e*.9 + a*(.65 if i % 2 else .15)), a, (.150 if i % 3 else .115)*k, .046*k, E3, (H1, H0, E2)[i % 3], dobla=-.22)
    for y, t in ((-.50, .4), (.42, 2.6), (.60, 5.2)):
        x, z = cen(y); e = s*math.cos(t) + d*math.sin(t); p = q(x, y, z) + e*rr(y)*k; hoja(m, p, uni(e + a*.7), a, .110*k, .036*k, H3, H1, dobla=-.2); hoja(m, p, uni(e*.8 + a*.1 + np.cross(e, a)*.6), a, .085*k, .028*k, H3, H0, dobla=-.2)
    if RAREZA == 'epico':
        for i in range(6): t = 2*math.pi*i/6; e = s*math.cos(t) + d*math.sin(t); m.gema(T(0, .235, 0) + e*.105*k, uni(e + a*.9), .022*k, .062*k, V(1, 1, 1), 'GemaE', n=6)
    if RAREZA == 'legendario':
        f = superficie(lambda x, y: T(x, .140 + y, -.120), lambda x, y: T(x, .14 + y, 0) + d*9*0 + d*.5)
        for i in range(16): t = 2*math.pi*i/16; e = s*math.cos(t) + a*math.sin(t); L_ = (.150 if i % 2 == 0 else .095)*k; m.mechon(T(0, .150, -.080) + e*.180*k, e, L_, .028*k, .012*k, O1, O0, arriba=d, quilla=1, mat='Metal', perfil=((0, .8), (.3, 1), (1, 0)))
        aro(m, T(0, .150, -.080), d, .185*k, .015*k, O1, n=26, n2=6)
    return c

def tela_chaman(m, E, d):
    """La túnica verde de siempre, con su ribete naranja y su franja al medio; encima, una esclavina de hojas, y por la espalda el sol con la huella y las olas del río."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float)
    ver = lambda n, a=0.0: mz(E3, E1, min(1, max(0, .42 + .45*n[1] + .22*n[2] + a))); fr = lambda g, w: abs(((g + 180) % 360) - 180) < w; nar = lambda n: mz(T2, T0, min(1, max(0, .45 + .45*n[1] + .2*n[2])))
    tunica(m, E, .850, 1.420, .034, lambda y, g, n: nar(n) if fr(g, 13) else ver(n)); S = falda(m, E, .875, .375, .040, .085, lambda u, g, n: (mz(nar(n), T0, .25) if u > .92 else nar(n)) if u > .82 else E4 if .77 < u <= .82 else nar(n) if fr(g, 13) else ver(n, -.02), viento=vi*V(1, 0, 1), puntas=.034, npuntas=12, amp=.030, pliegues=10)
    m.pieza('Faldones', (0, 0, 0)); fk = torso_en(E); az = random.Random(12)                                              # hojas grandes que cuelgan del cinto, con su costura
    for i, (g, L, w, c0, c1) in enumerate(((27, .300, .082, H4, H2), (-27, .300, .082, H4, H2), (84, .315, .088, H4, H2), (-84, .315, .088, H4, H2), (112, .290, .084, H4, H1), (-112, .290, .084, H4, H1), (143, .270, .080, H4, H2), (-143, .270, .080, H4, H2), (180, .250, .076, H4, H1))):
        p = fk(g, .862, .062); d = uni(E.giro('Cadera', polar(g))); s_ = np.array([S[j].mean(0) for j in range(len(S))]); q = min((x for j in (5,) for x in S[j]), key=lambda x: -float(np.dot(uni((x - s_[5])*V(1, 0, 1)), d))); dn = uni(q + d*.020 - p); hoja(m, p, dn, d, L, w, c0, c1, forma=((0, .55), (.12, .74), (.30, .95), (.48, 1.0), (.68, .78), (.86, .38), (1, .02)), pliegue=.22)
        for t in (.22, .36, .50, .64):
            for sd in (1, -1): x = p + dn*L*t + np.cross(d, dn)*sd*w*.66 + d*.004; m.tubo([x - dn*.010 + d*.003, x + d*.008, x + dn*.010 + d*.003], [.0034, .0040, .0034], T0, 'Tela', n=4, jit=0)
    f = torso_en(E); sp = superficie(lambda g, y: f(g, y, .044), lambda g, y: f(g, y, -.2))                               # rombos bordados en la franja
    for y in (1.255, 1.165, 1.075, .985): relieve(m, sp, [(0 + x*5.2, y + z*.030) for x, z in ((1, 0), (0, 1), (-1, 0), (0, -1))], [(0, 0), (.4, .008)], lambda *a: E2, 'Tela', esc=ESC_T)
    for l in 'DI': manga(m, E, l, .42 if l == 'I' else .34, .158, .178, lambda u, k, n: nar(n) if u > .87 else E4 if u > .82 else ver(n), cae=.055)
    # la capa corta, con el sol
    ca = lona(m, E, lambda u, v, c, n: (nar(n) if u > .93 or v < .03 or v > .97 else ver(n, .02)) if n[2] < .3 else E4, viento=vi*.9, sale=(.052, .150))
    es = (.44, .525); sol(m, ca, 0, .585, .185, esc=es, alza=.001, mat='Metal', rayos=16, cen=E4, alto=.010)
    for v0, a_, r, c in ((.875, .016, .0085, W1), (.905, .013, .0060, W3)): ribete(m, ca, [(x, v0 + a_*math.sin(x*22)) for x in np.linspace(-.90, .90, 61)], r, c, 'Tela', alza=.002, n=5)
    # la esclavina: tres vueltas de hojas grandes sobre los hombros
    m.pieza('Hojas', (0, 0, 0)); az = random.Random(5)
    def hom(g, t): s_, c_2 = math.sin(math.radians(g)), math.cos(math.radians(g)); y = float(np.interp(t, (0, .45, 1), (1.455, 1.395, 1.245))); rx_ = float(np.interp(t, (0, .45, 1), (.205, .400, .530))); rz_ = float(np.interp(t, (0, .45, 1), (.205, .275, .325))); return E.mundo('Pecho', V(s_*rx_, y, .010 + c_2*rz_))
    sh = superficie(hom, lambda g, t: hom(g, t) - Y*.3 - (hom(g, t) - E.mundo('Pecho', V(0, 1.3, 0)))*.3)
    for j, (t, n, L, w) in enumerate(((.78, 17, .270, .074), (.46, 15, .260, .072), (.14, 12, .230, .066))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); p, nn = sh(g, t); q, _ = sh(g, min(1.0, t + .12)); dn = uni(q - p); k = (i*3 + j*2) % 7; c0, c1 = ((H3, H1), (H3, H0), (H4, H1), (H3, H2), (H4, H2), (H3, H1), (T2, T0))[k]; hoja(m, p + nn*(.016 + .012*j), uni(dn + nn*.12), nn, L*az.uniform(.92, 1.08)*(1 if frente(g) < 140 else .80), w, c0, c1, dobla=-.10 if j else -.05)
    # el collar: cuentas y una piedra del río que da luz
    P = [E.mundo('Pecho', V(math.sin(math.radians(g))*.285, 1.475 - .225*math.cos(math.radians(g*.72))**2, .030 + math.cos(math.radians(g))*.335)) for g in np.linspace(-78, 78, 15)]; cuentas(m, P, .0195, (T1, R1, K1, E1, R1)); c = E.mundo('Pecho', V(0, 1.205, .372)); m.gema(c, E.giro('Pecho', Z), .044, .026, V(1, 1, 1), GEMA, n=9); aro(m, c, E.giro('Pecho', Z), .046, .0105, O1, n=16, n2=6); m.gema(c - E.giro('Pecho', Y)*.075, E.giro('Pecho', Y), .014, .030, T1, 'Piel', n=6)


# ============================================================================== GUARDIÁN
def cabeza_sup(m, k):
    """La superficie de la cabeza por fuera, f(a, el): a = grados hacia un lado; el = grados desde la frente, pasando por arriba, hasta la nuca."""
    AS, ES = np.arange(-96, 97, 8.0), np.arange(0, 211, 10.0); TE = V(0, .02, -.02); D_ = lambda a, e: V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e))); L = [(a, e) for e in ES for a in AS]
    q = m.pegar(['Cabeza'], [HC + TE + D_(a, e)*1.3 for a, e in L], [-D_(a, e) for a, e in L]); T = np.array([np.linalg.norm(x[0] - HC - TE) if x else .30 for x in q]).reshape(len(ES), len(AS))
    for _ in range(2): T = .5*T + .25*(np.roll(T, 1, 1) + np.roll(T, -1, 1)); T[:, 0], T[:, -1] = T[:, 1], T[:, -2]
    def p(a, e):
        x, y = min(len(AS) - 1.001, max(0, (a + 96)/8)), min(len(ES) - 1.001, max(0, e/10)); i, j = int(x), int(y); u, v = x - i, y - j; r = (T[j, i]*(1 - u) + T[j, i + 1]*u)*(1 - v) + (T[j + 1, i]*(1 - u) + T[j + 1, i + 1]*u)*v; return HC + TE + D_(a, e)*(r + (k(a, e) if callable(k) else k))
    return superficie(p, lambda a, e: HC + TE)
def concha(m, c, P, O, Zs, R, col0, col1, rib, ps=112, al=78, nr=7, grosor=.014, borde=.0105, sale=.050):
    """Una concha de abanico: nace en la bisagra (hacia P), se abre hacia O y se reparte a los lados con Zs."""
    P = uni(P); O = uni(np.asarray(O, float) - P*np.dot(O, P)); Zs = uni(np.asarray(Zs, float) - P*np.dot(Zs, P) - O*np.dot(Zs, O)); lo = lambda x: abs(math.cos(x*nr*math.pi/2))
    def p(x, t): t2 = t*(1 - .085*(1 - lo(x))) ; ps_ = math.radians(10 + ps*t2); a = math.radians(al*x*(.55 + .45*t)); r = R*(1 + (sale*lo(x) - .012)*min(1, t*1.6)); return c + (P*math.cos(ps_) + (O*math.cos(a) + Zs*math.sin(a))*math.sin(ps_))*r
    f = superficie(p, lambda x, t: c); nx = nr*4 + 1; pano(m, f, np.linspace(-1, 1, nx), np.linspace(0, 1, 8), grosor, lambda u, v, cc, n: mz(col0, col1, min(1, max(0, .10 + .55*u + .40*lo(v*2 - 1) - .15))) if u < .86 else B0, 'Metal', jit=.03); g = lambda x, t: (lambda q: (q[0] + q[1]*grosor, q[1]))(f(x, t)); ribete(m, g, [(x, 1.0) for x in np.linspace(-1, 1, nx*2 - 1)], borde, oro, n=6); return g

def peto(m):
    f = superficie(lambda g, y: G.P_T(g, y, .046 + .016*gau(frente(g), 0, 30)*gau(y, 1.22, .16)), lambda g, y: G.P_T.eje(y)); m.pieza('Peto', (0, 1.150, .010), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=22, fase=.5) for y, z, a, b, c in ((1.34, .010, .300, .222, .232), (1.40, .016, .250, .200, .212), (1.44, .022, .226, .188, .200))], lambda u, k, c, n: B4, 'Tela', jit=.04)      # la gola acolchada
    for y0, y1, k, lam in ((.868, .985, .030, 0), (.948, 1.070, .038, 1)):                                                # dos fajas de escamas, con el borde en ondas
        fl = superficie(lambda g, y, k=k: G.P_T(g, y, k) if y > .9 else G.P_C(g, y, k - .004) if y < .86 else mz(G.P_C(g, y, k - .004), G.P_T(g, y, k), (y - .86)/.04), lambda g, y: G.P_T.eje(max(y, .85))); m.en('Torso'); N = 18
        for c0 in (0, 180): bajo = [(c0 + g, y0 - .013*abs(math.sin(math.radians((g + 90*lam/9)*N/4)))) for g in np.linspace(-89.9, 89.9, 61)]; chapa(m, fl, bajo + [(c0 + 89.9, y1), (c0 - 89.9, y1)], du=10, dv=.040, grosor=.014, col=azul(.40 + .06*lam), esc=ESC_T, interior=False); ribete(m, fl, bajo, .0078, oro, alza=.004, esc=ESC_T, n=5)
    m.en('Peto'); fr = [(0, 1.040), (38, 1.052), (74, 1.090, 1), (86, 1.170), (78, 1.262), (60, 1.345, 1), (30, 1.372), (0, 1.380)]
    for c0, es_ in ((0, 1), (180, .96)): B = [(c0 + g, y) for g, y in linea(espejado(fr), cerrada=True, n=4)]; chapa(m, f, B, du=8, dv=.045, grosor=.022, col=azul(.47), esc=ESC_T); ribete(m, f, B, .0112, oro, cerrada=True, alza=.004, paso=.05, esc=ESC_T)
    sol(m, f, 0, 1.215, .132, esc=ESC_T, alza=.006, rayos=16, cen=B4, alto=.012)
    for sg in (1, -1): ribete(m, f, [(sg*(28 + 44*u), 1.120 + .012*math.sin(u*19) + .030*u) for u in np.linspace(0, 1, 19)], .0070, W0, 'Metal', alza=.006, esc=ESC_T, n=5); ribete(m, f, [(sg*(30 + 42*u), 1.094 + .010*math.sin(u*19 + .6) + .026*u) for u in np.linspace(0, 1, 19)], .0052, W1, 'Metal', alza=.006, esc=ESC_T, n=5); [m.gema(*(lambda q: (q[0] + q[1]*.006, q[1]))(f(sg*g, y)), .0150, .010, O1, 'Metal', n=7) for g, y in ((60, 1.300), (76, 1.200))]

def hombrera_concha(m, sg):
    """Hombreras de concha: las encontró en el fondo del río y no aparecía el dueño."""
    l = 'D' if sg > 0 else 'I'; H = HOMBRO*V(sg, 1, 1); m.pieza('Hombrera' + l, H, 'Hombro' + l); c = H + V(sg*.004, -.030, 0); P, O = V(-sg*.42, 1, 0), V(sg*1, .1, 0); concha(m, c + Y*.004, P, O, Z, .196, B4, B2, 5, ps=116, al=84, nr=9, sale=.04); concha(m, c + V(sg*.010, .018, 0), P, O, Z, .212, B4, B1, 5, ps=88, al=78, nr=7, sale=.075); q = c + uni(P)*.216 + V(sg*.020, .012, 0); m.gema(q, uni(P + O*.2), .034, .026, O1, 'Metal', n=9)

def guante_acero(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: G.RA(t) + .026 + .010*gau(((g + 180) % 360) - 180, 0, 26)); esc = (math.radians(1)*.115, float(np.linalg.norm(W - C)))
    LA, LB = ((-178, .30, 1), (-90, .25), (0, .10), (90, .25), (178, .30, 1)), ((178, .92, 1), (90, .95), (0, 1.0), (-90, .95), (-178, .92, 1)); chapa(m, f, linea(LA + LB, cerrada=True, n=4), du=20, dv=.10, grosor=.018, col=azul(.46), esc=esc); [ribete(m, f, linea(q, n=5), .0100, oro, alza=.003, paso=.05, esc=esc, n=5) for q in (LA, LB)]
    for t0, c_1, r in ((.52, W0, .0062), (.62, W1, .0048)): ribete(m, f, [(g, t0 + .030*math.sin(math.radians(g*5))) for g in np.linspace(-80, 80, 25)], r, c_1, 'Metal', alza=.004, esc=esc, n=5)

def cinto_cuero(m, hebilla=True, k=.048):
    m.pieza('Cinto', (0, .870, -.005), 'Cadera'); q = lambda y, r: np.array([G.P_C(g, y, r) for g in np.linspace(0, 360, 31)[:-1]]); m.loft([q(.822, k - .016), q(.830, k), q(.896, k), q(.904, k - .016)], lambda u, kk, c, n: mz(L2, L1, .5 + .4*n[1]), 'Cuero', jit=.05); f = superficie(lambda g, y: G.P_C(g, y, k), lambda g, y: G.P_C.eje(y))
    for y in (.840, .886): costura(m, [(*f(g, y), f(g + 1, y)[0] - f(g, y)[0]) for g in range(-170, 180, 12) if abs(g) > 20], .014, .0036, K1)
    if hebilla: a = G.P_C(0, .863, k + .010); qf = superficie(lambda x, y: a + X*x + Y*y - Z*(x*x + y*y)*.4, lambda x, y: a - Z); disco(m, a, Z, .080, .016, O2, n=18, col_canto=O1); sol(m, qf, 0, 0, .076, alza=.014, rayos=14, alto=.008, cen=O3)
def escama(m, p, s, dn, n, w, h, g, c0, c1):
    P_ = [(-1, 0), (1, 0), (1, .52), (.82, .80), (.42, .97), (0, 1.02), (-.42, .97), (-.82, .80), (-1, .52)]; q = lambda z, k: np.array([p + s*x*w*k + dn*h*(.45 + (y - .45)*k) + n*z for x, y in P_]); m.loft([q(0, .97), q(g*.55, 1.0), q(g, .84)], lambda u, k, cc, nn: c0 if np.dot(nn, n) > .80 else c1, 'Metal', jit=.05)
def faldones(m):
    """Escamas de pez sobre cuero, y al medio un paño blanco con las olas del río."""
    for i, (g, w, L) in enumerate(((38, .098, .270), (-38, .098, .270), (76, .102, .262), (-76, .102, .262), (114, .100, .240), (-114, .100, .240))):
        d = polar(g); A = G.P_C(g, .838, .040); m.pieza(f'Faldon{i}', A, 'Cadera'); s_ = uni(np.cross(Y, d)); ab = .22; fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x*(1 + .10*t) - Y*L*t + d*(ab*L*t + .010 - (x/.11)**2*.020), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2)
        chapa(m, fl, linea([(-w, .0, 1), (w, .0, 1), (w, .84, 1), (0, .97), (-w, .84, 1)], cerrada=True, n=3), du=.05, dv=.25, grosor=.012, col=lambda *a: L2, mat='Cuero', esc=(1, L)); az = random.Random(5 + i)
        for j, t in enumerate((.68, .46, .24, .02)):
            nt = 3; ww = w*1.02/nt; o_ = ww*(.5 if j % 2 else 0)
            for q_ in range(nt + (j % 2) - 1 + (j % 2 == 0)): x = (q_ - 1)*ww*2 + (o_*2 - 0 if False else 0) + (ww if j % 2 else 0) - (0 if j % 2 == 0 else ww); p, n = fl(x, t); p2, _ = fl(x, t + .06); dn = uni(p2 - p); n = uni(n - dn*.10); escama(m, p + n*(.005 + .006*j), uni(np.cross(dn, n))*(1 if np.dot(np.cross(dn, n), s_) > 0 else -1), dn, n, ww*.95, L*.315, .014, mz(B4, B1, az.uniform(.20, .85)), B0)
        ribete(m, fl, [(-w*1.02, .02), (0, .02), (w*1.02, .02)], .0110, oro, alza=.020, n=5, esc=(1, L), paso=.05)
    m.pieza('FaldonM', (0, .845, .250), 'Cadera'); f = superficie(lambda x, t: V(x*(.088 + .020*t) + .006*math.sin(t*3), .842 - .330*t - .030*max(0, t)**4*(1 - abs(x)), .268 + .070*t + .012*math.sin(x*4.2 + t*3)*t - .020*x*x), lambda x, t: V(0, .7, 0)); pano(m, f, np.linspace(-1, 1, 9), np.linspace(0, 1, 11), .012, lambda u, v, c, n: O1 if u > .91 or v < .06 or v > .94 else mz(E3, E1, .55 + .4*n[2]) if RAREZA == 'legendario' else mz(K2, K0, .55 + .4*n[2]), 'Tela')
    g = lambda x, t: (lambda q: (q[0] + q[1]*.012, q[1]))(f(x, t))
    for t0, c, r in ((.60, O1 if RAREZA == 'legendario' else B2, .0085), (.70, W1, .0075), (.80, O1 if RAREZA == 'legendario' else B2, .0085)): ribete(m, g, [(x, t0 + .022*math.sin(x*9)) for x in np.linspace(-.82, .82, 23)], r, c, 'Tela', alza=.001, n=5)
    huella(m, g, 0, .30, .056, O1 if RAREZA == 'legendario' else B2, (.098, .33), .001, 'Tela', .008)

def greba(m, sg):
    l = 'D' if sg > 0 else 'I'; R, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R); m.en('Canilla' + l); f = alrededor(R, K, V(0, .1, 1), lambda g, t: G.RC(max(-.05, t)) + .026 + .014*gau(((g + 180) % 360) - 180, 0, 24)); esc = (math.radians(1)*.120, float(np.linalg.norm(K - R)))
    LA, LB = ((-168, .24, 1), (-84, .20), (0, .06), (84, .20), (168, .24, 1)), ((168, .92, 1), (80, .97), (0, 1.03), (-80, .97), (-168, .92, 1)); chapa(m, f, linea(LA + LB, cerrada=True, n=4), du=17, dv=.11, grosor=.018, col=azul(.44), esc=esc); [ribete(m, f, linea(q, n=5), .0104, oro, alza=.003, paso=.045, esc=esc, n=5) for q in (LA, LB)]
    for t0, c_1, r in ((.58, W0, .0062), (.69, W1, .0048)): ribete(m, f, [(g, t0 + .034*math.sin(math.radians(g*5))) for g in np.linspace(-84, 84, 25)], r, c_1, 'Metal', alza=.004, esc=esc, n=5)
    for t in (.42, .74): tt = [mz(R, K, t) + (f(g, t)[0] - mz(R, K, t)) for g in range(160, 201, 10)]; m.tubo(tt, [.013]*len(tt), L1, 'Cuero', n=5, aplana=1.6)
    m.pieza('Rodillera' + l, R, 'Canilla' + l); concha(m, R + V(0, .010, .028), V(0, -1, .45), V(0, .9, .6), V(1, 0, 0), .122, B4, B1, 5, ps=96, al=74, nr=7, borde=.0085, sale=.07); m.gema(R + V(0, -.070, .118), V(0, -.5, 1), .026, .020, O1, 'Metal', n=8)
    m.en('Pie' + l); x = K[0]; bo = lambda z, y, a, b: ovalo(V(x + sg*.004, y, z), X, Y, a, b, b, n=14, p=2.6, fase=.5); m.loft([bo(-.160, .026, .074, .022), bo(-.120, .024, .110, .026), bo(-.030, .022, .132, .026), bo(.070, .022, .146, .026), bo(.150, .024, .148, .024), bo(.190, .026, .130, .016)], lambda u, k, c, n: L3 if n[1] < .4 else L1, 'Cuero', jit=.05)
    for z0, z1, h, w in ((.074, .156, .078, .146), (.010, .098, .098, .140), (-.050, .036, .120, .126)):
        fp = superficie(lambda g, t, z0=z0, z1=z1, h=h, w=w: V(x + sg*.004 + math.sin(math.radians(g))*w*(1 + .04*t), .064 + math.cos(math.radians(g))*(h + .014*(1 - t)), z0 + (z1 - z0)*t), lambda g, t, z0=z0, z1=z1: V(x, .03, (z0 + z1)/2)); ec = (math.radians(1)*w, z1 - z0); B = linea([(-96, 0, 1), (96, 0, 1), (98, .7, 1), (40, 1.0), (0, 1.10), (-40, 1.0), (-98, .7, 1)], cerrada=True, n=3); chapa(m, fp, B, du=22, dv=.5, grosor=.014, col=azul(.42), esc=ec); ribete(m, fp, linea([(98, .7, 1), (40, 1.0), (0, 1.10), (-40, 1.0), (-98, .7, 1)], n=4), .0086, oro, alza=.003, paso=.04, esc=ec, n=5)

def cresta(p, d0, d1, L, w):
    """Una pluma de la ola: sale hacia atrás y rompe hacia adelante. Es gordita, para que se vea clara por todos lados."""
    x = np.asarray(p, float).copy(); d0, d1 = uni(d0), uni(d1); K = 9; S = []
    for i in range(K + 1): u = i/K; d = uni(mz(d0, d1, u*u*(3 - 2*u))); a = uni(np.cross(d, X)); r = w*float(np.interp(u, (0, .2, .5, .8, 1), (.62, .92, 1.0, .62, .05))); S.append(ovalo(x, X, a, r*.80, r*1.05, n=7, p=1.7, fase=.5)); x = x + d*L/K
    return S
def yelmo(m):
    """Un casco abierto, con las orejas afuera y una ola de cimera: rompe hacia adelante, como él."""
    m.pieza('Casco', h_(0, .20, 0), 'Cabeza'); f = cabeza_sup(m, .030); es = (math.radians(1)*.33, math.radians(1)*.33); az = random.Random(4)
    fr = [(0, 40), (16, 44), (34, 50), (52, 58), (62, 74, 1), (66, 98), (70, 124), (62, 150, 1), (30, 162), (0, 166)]; B = linea(espejado(fr), cerrada=True, n=4); chapa(m, f, B, du=11, dv=10, grosor=.022, col=azul(.40), esc=es); ribete(m, f, B, .0135, oro, cerrada=True, alza=.004, paso=.05, esc=es)
    ribete(m, f, linea([(0, 47), (18, 51), (36, 58), (54, 68)], n=5), .0075, oro, alza=.004, paso=.05, esc=es, n=5); ribete(m, f, linea([(0, 47), (-18, 51), (-36, 58), (-54, 68)], n=5), .0075, oro, alza=.004, paso=.05, esc=es, n=5)
    for sg in (1, -1): p, n = f(sg*58, 82); concha(m, p - n*.030, V(0, -1, .2)*1.0 + n*.5, V(0, 1, 0) + n*.6, V(0, 0, 1), .100, B4, B1, 5, ps=92, al=76, nr=5, borde=.0075, sale=.09, grosor=.010)
    p, n = f(0, 53); q = superficie(lambda x, y: p + n*.012 + X*x + uni(np.cross(n, X))*(-y) - n*(x*x + y*y)*.8, lambda x, y: p - n); sol(m, q, 0, 0, .066, rayos=12, cen=B4, alto=.009, alza=.004)
    ribete(m, f, [(0, e) for e in np.linspace(62, 160, 15)], .020, oro, alza=.010, esc=es, n=6)
    for i, e in enumerate(np.linspace(66, 158, 12)):                                                                      # la ola
        p, n = f(0, e); u = i/11; H = float(np.interp(u, (0, .25, .6, 1), (.24, .34, .33, .22))); at = uni(np.cross(X, n)*-1); at = at if np.dot(at, V(0, 0, 1)) > 0 or e > 90 else -at
        for x, L, w, c0, c1 in ((0, 1.0, .040, E2, O0), (.034, .84, .034, E3, E0), (-.034, .84, .034, E3, E0), (.060, .62, .030, E3, E1), (-.060, .62, .030, E3, E1)) if RAREZA == 'legendario' else ((0, 1.0, .040, B2, W0), (.034, .84, .034, B3, W1), (-.034, .84, .034, B3, W1), (.060, .62, .030, B3, B1), (-.060, .62, .030, B3, B1)): g_ = lambda uu, k_, c, nn, c0=c0, c1=c1: mz(c0, c1, min(1, max(0, 1.25*uu - .05))); m.loft(cresta(p + X*x*.7 - n*.010, uni(n*1.0 - V(0, 0, .30) + X*x*3), uni(V(0, .05 + .30*u, 1.0) + X*x*4), H*L*az.uniform(.94, 1.06), w*1.15), g_, 'Tela', jit=.04)

def toalla(m, E, d):
    """La capa es su toalla de playa, a rayas: siempre sale mojado."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); ra = lambda u, v, c, n: T1 if u > .90 or abs(v - .5) > .47 else (mz(E3, E1, .5) if RAREZA == 'legendario' else mz(W3, W2, .3 + .5*max(0, -n[2]))) if int(u*9.5) % 2 else mz(K2, K0, .60 + .35*max(0, -n[2])); ca = lona(m, E, ra, 'Toalla', viento=vi*.9, y0=1.395, y1=.780, w0=62, w1=66, sale=(.075, .175), onda_=.026, grosor=.018); es = (.40, .620); huella(m, ca, 0, .475, .135, B1, es, .001, 'Tela', .010); az = random.Random(4)
    for x in np.linspace(-.98, .98, 34): p, n = ca(x, .995, .008); m.mechon(p, uni(-Y + n*.12 + X*az.uniform(-.2, .2)), .060*az.uniform(.85, 1.15), .0095, .008, K1, K0, quilla=.8, perfil=((0, .7), (.5, 1), (.85, .9), (1, .4)), mat='Tela')
    for sg in (1, -1): p, n = ca(sg*.80, .035); m.gema(p + n*.010, n, .032, .022, O1, 'Metal', n=9)
    m.pieza('CapaCordon', (0, 0, 0)); cuerda(m, [ca(.86, .03)[0], E.mundo('Pecho', V(.215, 1.400, .200)), E.mundo('Pecho', V(0, 1.352, .285)), E.mundo('Pecho', V(-.215, 1.400, .200)), ca(-.86, .03)[0]], .0140, O1, O2)

def tabla_rescate(m, c, N, U=Y, k=1.0):
    """El escudo es una tabla de rescate: flota, y tiene cuerdas para que el que cayó al agua se agarre."""
    N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); c = np.asarray(c, float); hw, hh = .335*k, .720*k; m.pieza('Escudo', (0, 0, 0)); az = random.Random(2)
    borde = lambda t, q=1.0: (hw*q*math.copysign(abs(math.cos(t))**.80, math.cos(t))*(1 - .20*max(0, math.sin(t))**2 - .06*max(0, -math.sin(t))**2), hh*q*math.copysign(abs(math.sin(t))**(.94), math.sin(t)) + (.030*k*max(0, math.sin(t))**8)); su = lambda z0: superficie(lambda x, y: c + S*x + U*y + N*(z0 - .55*x*x/k - .10*y*y/k + .16*max(0, y - .45*k)**2), lambda x, y: c + S*x + U*y - N*2); f = su(.030); B = [borde(t) for t in np.linspace(0, 2*math.pi, 49)[:-1]]
    chapa(m, f, B, du=.036*k, dv=.038*k, grosor=.030, col=lambda u, v, p, n, d: B0 if d < .010 else mz(B4, B1, min(1, max(0, .44 + .16*math.sin(v*7 + u*3) + .45*np.dot(n, uni(Y + N*.3))*.6))), dentro=M2); ribete(m, f, B, .0185*k, oro, cerrada=True, alza=-.004, paso=.06, n=6); ribete(m, f, [borde(t, .84) for t in np.linspace(0, 2*math.pi, 57)[:-1]], .0085*k, W0, 'Metal', cerrada=True, alza=.001, paso=.06, n=5)
    sol(m, f, 0, .135*k, .205*k, alza=.003, rayos=16, cen=B4, alto=.016)
    for y0, r, co, a_ in ((-.215, .0120, W0, .026), (-.270, .0100, W1, .024), (-.325, .0120, W0, .022), (-.380, .0100, W1, .020)): w_ = hw*(1 - ((-y0*k)/hh)**2)**.5*.80; ribete(m, f, [(x, y0*k + a_*k*math.sin(x/k*24)) for x in np.linspace(-w_, w_, 33)], r*k, co, 'Metal', alza=.003, n=5)
    huella(m, f, 0, -.520*k, .062*k, lambda i, j, c_, n: mz(O2, O0, .5 + .5*n[1]), alza=.003, alto=.010)
    an = [math.radians(a) for a in (18, 54, 126, 162, 198, 236, 304, 342)]; R = []                                          # las cuerdas alrededor, en sus argollas
    for t in an: x, y = borde(t, .99); p, n = f(x, y); o = uni(S*x/hw**2 + U*y/hh**2); q = p + o*.012 + n*.010; aro(m, q, uni(np.cross(o, n)), .026*k, .0085*k, O1, n=12, n2=5); R.append((q, o))
    for (p, o), (q, o2) in zip(R, R[1:] + R[:1]): ce = (p + q)/2 + uni(o + o2)*.060*k - Y*.020; cuerda(m, [p, mz(p, ce, .6), ce, mz(q, ce, .6), q], .0130*k, K0, R1)
    g = su(-.004); [m.caja(c + S*x*k - N*(.022 + .55*x*x*k + .012*(abs(x) > .2)) + U*.0, uni(S - N*x*1.1), U, uni(N + S*x*1.1), (.058*k, (.60 - .62*abs(x))*k, .012), mz(M2, M1, az.random()), b=.2, mat='Cuero', jit=.07) for x in (-.24, -.12, 0, .12, .24)]; [m.caja(c + U*y*k - N*.066, S, U, N, (.24*k, .034*k, .012), M2, b=.3, mat='Cuero', jit=.05) for y in (.30, -.30)]; m.tubo([c - N*.040 + U*(-.10) , c - N*.095 + U*(-.06), c - N*.105, c - N*.095 + U*.06, c - N*.040 + U*.10], [.020, .021, .021, .021, .020], L1, 'Cuero', n=7)

def lanza(m, Q, a, d, largo=(.90, 1.42), k=1.0):
    """La lanza de siempre, con dos flotadores de corcho: si se le cae al agua, no se pierde."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + d*z)*k + a*y; m.pieza('Lanza', (0, 0, 0)); y1 = largo[1] - .42; m.tubo([q(0, y) for y in np.linspace(-largo[0], y1, 9)], [.0255*k]*9, lambda u, kk, c, n: mz(M3, M0, min(1, max(0, .40 + .30*n[1] + .25*(kk % 2)))), 'Cuero', n=8, jit=.06)
    m.loft([ovalo(q(0, -largo[0] + y), s, d, r*k, r*k, n=8, fase=.5) for y, r in ((-.075, .006), (-.020, .030), (.040, .036), (.056, .030))], oro, 'Metal', jit=.03)
    for i, y in enumerate(np.arange(-.10, .115, .030)): m.loft([ovalo(q(0, y + dy), s, d, r*k, r*k, n=9, fase=.5) for dy, r in ((-.017, .028), (-.010, .034), (.010, .034), (.017, .028))], L1 if i % 2 else L2, 'Cuero', jit=.05)
    for y in (y1 - .335, y1 - .180): m.loft([ovalo(q(0, y + dy), s, d, r*k, r*k, n=12, fase=.5) for dy, r in ((-.066, .036), (-.056, .064), (-.024, .075), (-.0239, .076), (.024, .076), (.0241, .075), (.056, .064), (.066, .036))], lambda u, kk, c, n: K0 if .40 < u < .60 else T1, 'Tela', jit=.04)
    m.loft([ovalo(q(0, y1 + y), s, d, r*k, r*k, n=9, fase=.5) for y, r in ((-.075, .030), (-.060, .046), (-.030, .040), (.010, .050), (.030, .034))], oro, 'Metal', jit=.03); H = [(0, .030), (.045, .074), (.105, .098), (.18, .090), (.29, .056), (.385, .020), (.42, .001)]
    m.loft([np.array([q(w, y1 + y), q(w*.35, y1 + y, .020*min(1, w/.05)), q(0, y1 + y, .028*min(1, w/.05)), q(-w*.35, y1 + y, .020*min(1, w/.05)), q(-w, y1 + y), q(-w*.35, y1 + y, -.020*min(1, w/.05)), q(0, y1 + y, -.028*min(1, w/.05)), q(w*.35, y1 + y, -.020*min(1, w/.05))]) for y, w in H], lambda u, kk, c, n: A0 if kk in (0, 3, 4, 7) else mz(W2, W1, .5 + .4*n[1]), 'Metal', jit=.03)
    for i, (an, L) in enumerate(((.4, .20), (-.5, .165))): p = q(0, y1 - .070) + d*.030; cuentas(m, [p, p + s*math.sin(an)*.05 - Y*.05 + d*.02], .012, (R1, T0)); pluma_(m, p + s*math.sin(an)*.05 - Y*.055 + d*.02, uni(-Y + s*math.sin(an)*.5), d, L, .030, W3 if i else B3, W1 if i else B1, W0)


# ============================================================================== RASTREADOR
def camisa(m, E, d):
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); ver = lambda n, a=0.0: mz(E4, E2, min(1, max(0, .48 + .45*n[1] + .22*n[2] + a)))
    tunica(m, E, .850, 1.425, .030, lambda y, g, n: ver(n), amp=.010, pliegues=12)
    for l in 'DI': manga(m, E, l, .06, .160, .122, lambda u, k, n: ver(n) if u < .82 else mz(E3, E1, .5 + .4*n[1]), cae=.012, n=18)
    f = torso_en(E); g_ = superficie(lambda g, y: f(g, y, .052), lambda g, y: f(g, y, -.2)); cu = lambda u, v, p, n, dd: L0 if dd < .010 else mz(L3, L1, min(1, max(0, .44 + .40*n[1] + .22*n[2])))      # el chaleco
    m.pieza('Chaleco', (0, 0, 0))
    for sg in (1, -1): B = [(sg*x, y) for x, y, *_ in linea([(17, .905, 1), (50, .888), (92, .890, 1), (92, 1.120), (70, 1.225), (58, 1.330), (46, 1.405, 1), (30, 1.402, 1), (22, 1.27), (15, 1.10)], cerrada=True, n=4)]; chapa(m, g_, B, du=9, dv=.048, grosor=.020, col=cu, mat='Cuero', esc=ESC_T); costura(m, [(*g_(sg*x, y), g_(sg*x, y + .01)[0] - g_(sg*x, y)[0]) for x, y in ((21, .93), (19.5, .98), (18.5, 1.03), (18, 1.08), (19, 1.13), (21, 1.18), (23, 1.23))], .013, .0036, K1)
    B = [(180 + x, y) for x, y in linea(espejado([(0, .885), (50, .888), (92, .890, 1), (92, 1.120), (70, 1.225), (58, 1.330), (46, 1.405, 1), (0, 1.41)]), cerrada=True, n=4)]; chapa(m, g_, B, du=9, dv=.048, grosor=.020, col=cu, mat='Cuero', esc=ESC_T)
    for sg, y, w, h in ((1, 1.000, .062, .050), (-1, 1.000, .062, .050)):                                               # bolsillos, con lo que encuentra
        p, n = g_(sg*52, y); s_ = uni(np.cross(Y, n)); m.caja(p + n*.018, s_, uni(np.cross(n, s_)), n, (w, h, .020), lambda u, k, c, nn: mz(L3, L1, .5 + .4*nn[1]), 'Cuero', b=.25, jit=.05); m.caja(p + n*.036 + Y*h*.62, s_, uni(np.cross(n, s_)), n, (w*1.08, h*.42, .010), L0, 'Cuero', b=.35, jit=.05); m.gema(p + n*.050 + Y*h*.40, n, .012, .008, O1, 'Metal', n=7)
    # la bandolera, del hombro izquierdo a la cadera derecha
    s1 = superficie(lambda g, y: f(g, y, .078), lambda g, y: f(g, y, -.2)); P = [(58, 1.385), (40, 1.300), (18, 1.205), (-6, 1.115), (-30, 1.030), (-55, .950), (-76, .895)]; L_ = linea(P, n=6); m.pieza('Bandolera', (0, 0, 0)); S = []
    for i, (g, y) in enumerate(L_): p, n = s1(g, y); a, b = s1(*L_[max(0, i - 1)])[0], s1(*L_[min(len(L_) - 1, i + 1)])[0]; t = uni(b - a); n = uni(n - t*np.dot(n, t)); w = np.cross(n, t); S.append((p, t, n, w))
    m.loft([np.array([p + w*.036, p + w*.030 + n*.010, p - w*.030 + n*.010, p - w*.036, p - n*.004]) for p, t, n, w in S], L1, 'Cuero', jit=.05)
    for k in range(7): p, t, n, w = S[4 + k*4]; m.tubo([p - w*.040 + n*.024, p + w*.030 + n*.024], [.0165]*2, lambda u, kk, c, nn: mz(R3, R1, .5 + .4*nn[1]), 'Tela', n=8); m.tubo([p - w*.062 + n*.024, p - w*.040 + n*.024], [.0180, .0175], oro, 'Metal', n=8); m.caja(p + n*.030, t, w, n, (.020, .012, .016), L2, 'Cuero', b=.3)
    b2 = [(58, 1.385), (90, 1.400), (125, 1.37), (150, 1.29), (180, 1.18), (212, 1.07), (245, .96), (284, .895)]; ribete(m, superficie(lambda g, y: f(g, y, .070), lambda g, y: f(g, y, -.2)), linea(b2, n=5), .026, L1, 'Cuero', n=6, aplana=.45, esc=ESC_T, paso=.06)
def panuelo(m, E, d, h=.058):
    """El pañuelo rojo con huellitas: no hay Golden sin pañuelo."""
    m.pieza('Panuelo', (0, 0, 0)); PP = lambda g, y, k: E.mundo('Pecho', V(math.sin(math.radians(g))*(.268 + k + h*.6), y, .022 + math.cos(math.radians(g))*((.246 + h if math.cos(math.radians(g)) > 0 else .238 + h*.75) + k)))
    def p(x, t): g = x*104*(1 - .93*t**.85); y = 1.425 - .040*math.cos(math.radians(x*104)) - .310*t + .02*x*x*(1 - t); return PP(g, y, .030 + .105*t*(1 - .35*t) + .014*math.cos(x*9)*t)
    f = superficie(lambda x, t: p(x, max(0.0, t)), lambda x, t: E.mundo('Pecho', V(0, 1.3, 0))); pano(m, f, np.linspace(-1, 1, 21), np.linspace(0, 1, 10), .012, lambda u, v, c, n: K0 if (u + abs(v - .5)*.0) > .90 or (abs(v - .5) > .455 and u > .08) else mz(P2, P0, min(1, max(0, .45 + .40*n[1] + .30*n[2]))), 'Tela', jit=.04)
    g = lambda x, t: (lambda q: (q[0] + q[1]*.012, q[1]))(f(x, t))
    for x, t, r in ((0, .42, .044), (-.40, .22, .030), (.40, .22, .030), (0, .74, .024)): huella(m, g, x, t, r, K0 if RAREZA != 'legendario' else R1, (.36*(1 - .85*t), .300), .001, 'Tela', .005)
    P = [PP(g, 1.414 - .034*math.cos(math.radians(g)), .034) for g in np.linspace(-180, 180, 41)]; m.tubo(P, [.030]*41, lambda u, k, c, n: mz(P2, P0, .5 + .4*n[1]), 'Tela', n=7, tapas=(False, False), jit=.05); b = PP(180, 1.41, .062); bola(m, b, (.042, .036, .034), P1, 'Tela', n=9)
    for sg, L in ((1, .19), (-1, .165)): q = b - Z*.004; tela(m, [[(q + X*(sg*(.012 + .075*t) + x*(.016 + .030*t)) - Y*L*t - Z*(.030*math.sin(t*2.4)), -Z) for x in (-1, -.3, .3, 1)] for t in np.linspace(0, 1, 6)], .010, lambda u, v, c, n: P1 if u < .82 else K0, 'Tela')

def pantalon(m):
    co = lambda u, k, c, n: mz(E3, E1, min(1, max(0, .30 + .45*n[1] + .25*n[2]))); m.en('Cadera'); m.loft([ovalo((0, y, z), X, Z, a + .026, b + .026, c + .026, n=22, p=2.2, fase=.5) for y, z, a, b, c in CADERA[1:]], co, 'Tela', jit=.05)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); m.en('Muslo' + l); m.hueso(H - d*.03, R + d*.03, [(t, G.RM(t) + .022 + .010*(t > .8), G.RM(t) + .024 + .010*(t > .8), G.RM(t) + .022 + .010*(t > .8)) for t in (0, .10, .30, .50, .72, .90, 1)], co, 'Tela', n=14, jit=.05)
        m.en('Canilla' + l); m.hueso(R - e*.03, mz(R, K, .30), [(t, G.RC(.1) + .034, G.RC(.1) + .034, G.RC(.1) + .034) for t in (0, .5, 1)], co, 'Tela', n=14, jit=.05); c = R + V(0, .022, .152); f = superficie(lambda x, y: c + X*x + Y*y - Z*(x*x*2.6 + y*y*1.2), lambda x, y: c - Z); chapa(m, f, [(-.070, -.066), (.070, -.066), (.070, .066), (-.070, .066)], du=.032, dv=.03, grosor=.012, col=lambda *a: T1 if sg > 0 else R1, mat='Tela'); costura(m, [(c + V(x, y, .002 - x*x*2.6 - y*y*1.2), Z, V(0, 1, 0) if abs(x) > .05 else X) for x, y in ((-.064, -.03), (-.064, .02), (.064, -.02), (.064, .03), (-.03, .060), (.02, .060), (-.02, -.060), (.03, -.060))], .011, .004, K0)

def calzon(m):
    """Debajo de la túnica: un pantalón corto, para que al abrir las piernas no asome la rodilla pelada."""
    co = lambda u, k, c, n: E4 if u > .90 else mz(E4, E2, min(1, max(0, .20 + .40*n[1] + .25*n[2])))
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H, R_, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R_ - H), uni(K - R_); m.en('Muslo' + l); m.hueso(H + d*.05, R_ + d*.03, [(t, G.RM(t) + .014, G.RM(t) + .016, G.RM(t) + .014) for t in (.2, .45, .70, .90, 1)], co, 'Tela', n=14, jit=.05); m.en('Canilla' + l); m.hueso(R_ - e*.03, mz(R_, K, .36), [(t, G.RC(.1) + .026, G.RC(.1) + .026, G.RC(.1) + .026) for t in (0, .5, 1)], co, 'Tela', n=14, jit=.05)

def polaina(m, sg):
    l = 'D' if sg > 0 else 'I'; R, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R); m.en('Canilla' + l); f = alrededor(R, K, V(0, .1, 1), lambda g, t: G.RC(max(-.05, t)) + .026); esc = (math.radians(1)*.115, float(np.linalg.norm(K - R)))
    m.hueso(R, K, [(t, G.RC(t) + k_, G.RC(t) + k_, G.RC(t) + k_) for t, k_ in ((.24, .018), (.27, .032), (.60, .028), (1.02, .030), (1.10, .024))], lambda u, k, c, n: mz(L3, L0, min(1, max(0, .36 + .45*n[1] + .25*n[2]))), 'Cuero', n=14, jit=.05)
    for t in (.40, .62, .84): P = [mz(R, K, t) + (f(g, t)[0] - mz(R, K, t))*1.06 for g in np.linspace(0, 360, 21)]; m.tubo(P, [.012]*21, L3, 'Cuero', n=5, aplana=1.5, tapas=(False, False)); p, n = f(sg*62, t); m.caja(p + n*.012, uni(np.cross(e, n)), e, n, (.022, .018, .007), O1, 'Metal', b=.3)
    m.en('Pie' + l); x = K[0]; bo = lambda z, y, a, b: ovalo(V(x + sg*.004, y, z), X, Y, a, b, b, n=14, p=2.6, fase=.5); m.loft([bo(-.160, .026, .074, .022), bo(-.120, .024, .110, .026), bo(-.030, .022, .132, .026), bo(.070, .022, .146, .026), bo(.150, .024, .148, .024), bo(.190, .026, .130, .016)], lambda u, k, c, n: L3 if n[1] < .4 else L1, 'Cuero', jit=.05); m.loft([ovalo(V(x, y, z), X, Z, a, b, n=14, p=2.2, fase=.5) for y, z, a, b in ((.205, -.036, .112, .118), (.140, -.030, .122, .138), (.070, -.034, .130, .150), (.040, -.034, .130, .150))], lambda u, k, c, n: mz(L3, L1, .5 + .4*n[2]), 'Cuero', jit=.05)
    for z, h, w in ((.082, .080, .146),): m.tubo([V(x + sg*.004 + math.sin(a)*w, .070 + math.cos(a)*h, z) for a in np.linspace(-1.75, 1.75, 13)], [.022]*13, L1, 'Cuero', n=6, aplana=.55)
def munequera(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); m.en('Antebrazo' + l); m.hueso(C, W, [(t, G.RA(t) + k_, G.RA(t) + k_, G.RA(t) + k_) for t, k_ in ((.42, .012), (.45, .026), (.70, .024), (.98, .030), (1.02, .018))], lambda u, k, c, n: mz(L3, L0, min(1, max(0, .40 + .45*n[1]))), 'Cuero', n=13, jit=.05); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: G.RA(t) + .026)
    for t in (.54, .70, .86): p, n = f(20, t); q, _ = f(-20, t); m.tubo([p + n*.006, (p + q)/2 + n*.014, q + n*.006], [.006]*3, K1, 'Tela', n=5)

def pato(m, a, d, s, k=1.0):
    """El pato de madera. Lo sacó del agua creyendo que se ahogaba; igual quedaron amigos."""
    d = uni(d); s = uni(s); q = lambda x, y, z=0.0: a + (s*x + Y*y + d*z)*k; li = lambda c0, c1: lambda u, kk, c, n: mz(c0, c1, min(1, max(0, .5 + .45*n[1] + .2*np.dot(n, d)))); m.loft([ovalo(q(x, y), d, Y, w*k, h*k, b*k, n=14, p=2.2, fase=.5) for x, y, w, h, b in ((-.170, .040, .010, .010, .010), (-.145, .030, .038, .022, .024), (-.090, .006, .072, .046, .050), (-.010, -.004, .088, .062, .058), (.070, .002, .078, .062, .056), (.118, .012, .050, .046, .040), (.140, .016, .018, .018, .016))], lambda u, kk, c, n: mz(M2, M0, min(1, max(0, .5 + .45*n[1] + .2*np.dot(n, d)))) if np.dot(c - a, s) < .055*k else mz(R3, T1, .55 + .4*n[1]), 'Cuero', jit=.06)
    for z in (1, -1): w = [(.062, .014), (.020, .040), (-.050, .038), (-.110, .012), (-.132, .020), (-.090, -.022), (-.010, -.030), (.050, -.014)]; f = superficie(lambda x, y, z=z: q(x, y, z*(.092 - 3.2*(x + .02)**2 - 5*(y - .0)**2)), lambda x, y: q(x, y, 0)); relieve(m, f, w, [(0, 0), (.3, .010)], li(M3, M1), 'Cuero', jit=.05); [m.trazo([f(x, y) if False else (f(x, y)[0] + f(x, y)[1]*.010, f(x, y)[1]) for x, y in ((.030 - .045*i, .020), (.015 - .045*i, .000), (-.010 - .045*i, -.012))], .0055*k, .003, M4, 'Cuero') for i in range(3)]
    m.loft([ovalo(q(x, y), d, uni(Y - s*.2), r*k, r*k, n=12, fase=.5) for x, y, r in ((.086, .036, .054), (.096, .074, .046), (.102, .094, .046))], li(K1, K0), 'Cuero', jit=.04); bola(m, q(.108, .132), (.050*k, .050*k, .046*k), E2, 'Cuero', n=12, jit=.05); m.loft([ovalo(q(x, y), d, Y, w*k, h*k, n=10, fase=.5) for x, y, w, h in ((.146, .126, .026, .018), (.180, .118, .030, .010), (.204, .116, .026, .007), (.212, .116, .012, .004))], li(T2, T0), 'Cuero', jit=.04)
    for z in (1, -1): n = uni(d*z + s*.35 + Y*.15); m.gema(q(.128, .146, z*.040), n, .0125*k, .006*k, K0, 'Piel', n=9); m.gema(q(.129, .146, z*.043), n, .0070*k, .006*k, U2, 'Piel', n=8)
def colgados_rastro(m):
    for g, k in ((64, 1.22),): d = polar(g); a = G.P_C(g, .745, .175); s = -uni(np.cross(Y, d)); m.pieza('Pato', G.P_C(g, .85, .05), 'Cadera'); pato(m, a, d, s, k); cuerda(m, [a + s*.10*k + Y*.045*k + d*.05, G.P_C(g, .845, .060) + s*.03, a - s*.10*k + Y*.025*k + d*.05], .0085, K0, K2)
    g = -60; d = polar(g); a = G.P_C(g, .845, .052); s = uni(np.cross(Y, d)); m.pieza('Cuerno', a, 'Cadera'); c = a - Y*.080 + d*.045; m.caja(c, s, Y, d, (.084, .074, .042), lambda u, k, cc, n: mz(L3, L1, .5 + .4*n[1]), 'Cuero', b=.35, jit=.05); m.caja(c + Y*.038 + d*.040, s, Y, d, (.088, .040, .012), L0, 'Cuero', b=.35, jit=.05); m.gema(c + Y*.010 + d*.056, d, .017, .010, O1, 'Metal', n=8); [m.tubo([c + s*x + Y*.060 - d*.01, c + s*x + Y*.125 - d*.01], [.0165]*2, R2, 'Tela', n=8) or m.tubo([c + s*x + Y*.125 - d*.01, c + s*x + Y*.142 - d*.01], [.0175]*2, oro, 'Metal', n=8) for x in (-.048, -.010, .030)]

def sombrero(m):
    """De ala ancha, gastado y con una pluma. Las orejas le quedan afuera, para oír."""
    m.pieza('Casco', h_(0, .22, -.03), 'Cabeza'); inc = rx(math.radians(-9)) @ rz(math.radians(4)); O_ = h_(0, .178, -.034); q = lambda x, y, z: O_ + inc @ V(x, y, z); co = lambda u, k, c, n: mz(L3, L0, min(1, max(0, .40 + .45*n[1] + .20*n[2])))
    def aro_(y, r, on=0.0, n=30): return np.array([q(math.sin(a)*r*1.02, y + on*math.cos(2*a), math.cos(a)*r*1.0) for a in (2*math.pi*(i + .5)/n for i in range(n))])
    m.loft([aro_(-.010, .300), aro_(-.012, .400, -.022), aro_(-.004, .500, -.052), aro_(.010, .512, -.054), aro_(.016, .496, -.050), aro_(.020, .400, -.022), aro_(.030, .300)], co, 'Cuero', (False, False), jit=.05); m.loft([aro_(.012, .300), aro_(.014, .200), aro_(.016, .020)], L3, 'Cuero', (False, True)); m.loft([aro_(-.020, .330), aro_(.060, .318), aro_(.150, .290), aro_(.220, .250), aro_(.262, .180, .018), aro_(.250, .090, .010), aro_(.236, .020)], co, 'Cuero', (False, True), jit=.05)
    P = [q(math.sin(a)*.332, .046, math.cos(a)*.326) for a in np.linspace(0, 2*math.pi, 33)]; m.tubo(P, [.026]*33, lambda u, k, c, n: mz(E4, E2, .5 + .4*n[1]), 'Tela', n=6, aplana=1.5, tapas=(False, False)); P = [q(math.sin(a)*.508, .004 - .054*math.cos(2*a), math.cos(a)*.500) for a in np.linspace(0, 2*math.pi, 45)]; m.tubo(P, [.0125]*45, L1, 'Cuero', n=5, tapas=(False, False))
    c = q(.10, .056, .330); disco(m, c, inc @ V(.28, .12, 1), .046, .010, O2, n=14, col_canto=O1); f = superficie(lambda x, y: c + (inc @ uni(V(1, 0, -.28)))*x + (inc @ Y)*y, lambda x, y: c - Z); huella(m, f, 0, 0, .032, O0, alza=.010, alto=.006)
    b = q(-.300, .050, .130); pluma_(m, b, inc @ uni(V(-.55, .95, -.55)), V(-.6, .1, .8), .420, .058, W3, W2, W0); pluma_(m, b + V(.01, 0, .02), inc @ uni(V(-.35, 1, -.30)), V(-.6, .1, .8), .290, .044, R3, R1, K0)
    return
def mochila(m):
    """La mochila, con la cama enrollada arriba y un catalejo para mirar lejos."""
    f = lambda y: G.P_T(180, y, .060); m.pieza('Mochila', (0, 1.15, -.28), 'Pecho'); c = V(0, 1.115, -.395); co = lambda u, k, cc, n: mz(L3, L1, min(1, max(0, .46 + .42*n[1] - .10*n[2]))); m.loft([ovalo(c + Y*y, X, Z, a, b, b*.75, n=16, p=3.2, fase=.5) for y, a, b in ((-.170, .130, .060), (-.155, .176, .098), (-.050, .190, .112), (.080, .182, .106), (.135, .160, .090), (.150, .120, .060))], co, 'Cuero', jit=.05)
    t = [[(c + V(x*(.186 - .006*u), .160 - .150*u - .055*(1 - x*x)*u, -(.030 + .092*math.sin(min(1, .25 + u)*1.45)) - .014 + .018*x*x), uni(V(0, 1 - u, -1))) for x in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 6)]; tela(m, t, .014, lambda u, v, cc, n: L0 if u > .86 else mz(L2, L1, .5 + .4*n[1]), 'Cuero'); [m.caja(c + V(sg*.080, -.045, -.112), X, Y, Z, (.016, .070, .008), L3, 'Cuero', b=.3) or m.caja(c + V(sg*.080, -.066, -.122), X, Y, Z, (.024, .020, .008), O1, 'Metal', b=.3) for sg in (1, -1)]
    r = c + V(0, .222, -.010); E_ = [ovalo(r + X*x, Y, Z, .084*k, .084*k, n=14, p=2.0, fase=.5) for x, k in ((-.262, .70), (-.254, .96), (-.120, 1), (-.119, 1.0), (.119, 1), (.120, 1.0), (.254, .96), (.262, .70))]; m.loft(E_, lambda u, k, cc, n: T1 if abs(n[0]) > .5 else K0 if .150 < abs(cc[0]) < .19 else mz(R3, R1, .5 + .4*n[1]), 'Tela', jit=.05)
    for sg in (1, -1): aro(m, r + X*sg*.090, X, .090, .012, L2, 'Cuero', n=16, n2=5); [m.tubo([r + X*sg*(.264) + V(0, .055*math.cos(a)*(1 - a/16), .055*math.sin(a)*(1 - a/16)) for a in np.linspace(0, 12, 26)], [.0060]*26, K1, 'Tela', n=4)]
    p = c + V(.205, -.060, -.020); [m.tubo([p + Y*(y0), p + Y*(y1)], [r_]*2, co_, mt, n=10) for y0, y1, r_, co_, mt in ((-.09, .05, .034, L2, 'Cuero'), (.05, .068, .038, oro, 'Metal'), (.068, .160, .028, L1, 'Cuero'), (.160, .178, .032, oro, 'Metal'))]
    for sg in (1, -1): f2 = superficie(lambda g, y: G.P_T(g, y, .086), lambda g, y: G.P_T.eje(y)); ribete(m, f2, linea([(sg*150, 1.230), (sg*140, 1.330), (sg*122, 1.395), (sg*92, 1.400), (sg*66, 1.335), (sg*66, 1.22), (sg*88, 1.090), (sg*120, 1.010), (sg*150, 1.000)], n=4), .024, L2, 'Cuero', n=6, aplana=.45, esc=ESC_T, paso=.06)

def escopeta(m, Q, u, up, k=1.0):
    """Escopeta de dos cañones: culata de nogal con la huella, y una cinta para no perderla en el agua. Q: el puño; u: hacia la boca del cañón; up: hacia la mira."""
    u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k; m.pieza('Escopeta', (0, 0, 0)); ma = lambda uu, kk, c, n: mz(M3, M0, min(1, max(0, .40 + .30*np.dot(n, up) + .30*n[1] + .10*(kk % 2))))
    m.loft([ovalo(q(x, y), s, up, w*k, h*k, n=12, p=2.6, fase=.5) for x, y, w, h in ((-.480, -.105, .030, .088), (-.470, -.104, .038, .100), (-.360, -.082, .038, .086), (-.230, -.050, .034, .058), (-.110, -.018, .032, .040), (.000, .004, .033, .038), (.090, .022, .036, .046), (.150, .030, .036, .046))], ma, 'Cuero', jit=.05); m.loft([ovalo(q(x, y), s, up, w*k, h*k, n=12, p=2.6, fase=.5) for x, y, w, h in ((-.500, -.106, .032, .096), (-.478, -.105, .042, .106), (-.466, -.104, .042, .104))], oro, 'Metal', jit=.03)
    m.caja(q(.165, .046), u, up, s, (.080*k, .046*k, .040*k), lambda uu, kk, c, n: mz(A4, A1, .45 + .4*n[1]), 'Metal', b=.3)                                                                    # la caja de acero, con el sol grabado
    for z in (1, -1): f = superficie(lambda x, y, z=z: q(.165 + x, .046 + y, z*.041), lambda x, y: q(.165 + x, .046 + y, 0)); sol(m, f, 0, 0, .036*k, rayos=10, alto=.005, cen=A4); m.tubo([q(.075, .080, z*.018), q(.060, .118, z*.018), q(.036, .132, z*.018)], [.012*k, .010*k, .006*k], A1, 'Metal', n=6)
    m.loft([ovalo(q(x, y), s, up, w*k, h*k, n=12, p=2.6, fase=.5) for x, y, w, h in ((.245, .020, .036, .026), (.290, .012, .044, .034), (.500, .012, .044, .032), (.590, .020, .036, .022), (.610, .024, .018, .012))], ma, 'Cuero', jit=.05)
    for z in (1, -1): m.tubo([q(x, .062, z*.0275) for x in (.200, .400, .600, .800, .930)], [.0290*k, .0275*k, .0265*k, .0260*k, .0260*k], lambda uu, kk, c, n: mz(A4, A1, min(1, max(0, .42 + .45*n[1]))), 'Metal', n=10, tapas=(True, False), jit=.03); m.loft([ovalo(q(x, .062, z*.0275), s, up, r*k, r*k, n=10, p=2, fase=.5) for x, r in ((.900, .027), (.925, .036), (.960, .037), (.968, .033))], oro, 'Metal', (False, False), jit=.03); m.loft([ovalo(q(x, .062, z*.0275), s, up, r*k, r*k, n=10, p=2, fase=.5) for x, r in ((.968, .033), (.965, .022), (.900, .020))], U2, 'Pelo', (False, True), hueco=True)
    m.tubo([q(.220, .092), q(.930, .090)], [.0075*k]*2, A2, 'Metal', n=5); m.gema(q(.945, .102), up, .010*k, .012*k, O0, 'Metal', n=6)
    for x in (.330, .720): m.loft([ovalo(q(x + dx, .055), s, up, .062*k, .040*k, n=12, p=2.6, fase=.5) for dx in (-.012, .012)], oro, 'Metal', jit=.03)
    m.tubo([q(.120, -.012), q(.105, -.062), q(.060, -.082), q(.010, -.066), q(-.010, -.030)], [.0080*k]*5, oro, 'Metal', n=6); m.tubo([q(.075, -.010), q(.070, -.036), q(.080, -.052)], [.0070*k]*3, A1, 'Metal', n=5)
    f = superficie(lambda x, y: q(-.350 + x, -.082 + y, .0385), lambda x, y: q(-.35 + x, -.08 + y, 0)); huella(m, f, 0, 0, .042*k, O1, alza=.0, alto=.005)
    for i, x in enumerate((-.13, -.105, -.080)): m.loft([ovalo(q(x + dx, -.022), s, up, .042*k, .050*k, n=10, p=2.4, fase=.5) for dx in (-.011, .011)], R1 if i % 2 else R2, 'Tela', jit=.05)
    p = q(-.105, -.075); [tela(m, [[(p + up*(-.0) - Y*L*t + (u*x*.018 + u*sg*.05*t), s) for x in (-1, 0, 1)] for t in np.linspace(0, 1, 5)], .007, R1, 'Tela') for sg, L in ((1, .15), (-1, .12))]


def _armazon(Q, u, up, k):
    u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); return u, up, s, lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k
def rifle(m, Q, u, up, k=1.0):
    """El rifle: el cañón largo y, por mira, el catalejo de la mochila amarrado con cordel. Con él busca lo que está lejos; lo que alcanza, después lo va a buscar."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Rifle', (0, 0, 0)); ma = lambda uu, kk, c, n: mz(M4, M1, min(1, max(0, .40 + .30*np.dot(n, up) + .30*n[1] + .10*(kk % 2)))); ov = lambda x, y, w, h, z=0.0, n=12, p=2.6: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); ac = lambda uu, kk, c, n: mz(A4, A1, min(1, max(0, .42 + .45*n[1])))
    m.loft([ov(*a) for a in ((-.510, -.118, .028, .080), (-.500, -.116, .036, .096), (-.400, -.092, .037, .082), (-.300, -.066, .033, .058), (-.225, -.046, .029, .040), (-.110, -.018, .030, .038), (.000, .004, .032, .036), (.110, .020, .036, .044), (.180, .026, .037, .044), (.420, .022, .034, .034), (.660, .030, .028, .026), (.700, .034, .018, .014))], ma, 'Cuero', jit=.05)
    m.loft([ov(x, y, w, h) for x, y, w, h in ((-.532, -.118, .030, .088), (-.512, -.117, .040, .102), (-.498, -.116, .040, .100))], oro, 'Metal', jit=.03); m.loft([ov(x, -.082, w, h) for x, w, h in ((-.392, .040, .090), (-.380, .044, .094), (-.352, .043, .090), (-.340, .039, .084))], L1, 'Cuero', jit=.04)      # la cantonera y una carrillera de cuero, para apoyar el hocico
    m.caja(q(.120, .052), u, up, s, (.105*k, .036*k, .038*k), ac, 'Metal', b=.3)
    for z in (1, -1): f = superficie(lambda x, y, z=z: q(.120 + x, .050 + y, z*.039), lambda x, y: q(.12 + x, .05 + y, 0)); huella(m, f, 0, 0, .026*k, O1, alto=.005)
    m.tubo([q(.150, .058, .036), q(.150, .052, .066), q(.140, .020, .084)], [.0095*k]*3, A1, 'Metal', n=6); bola(m, q(.138, .010, .086), .0165*k, O1, 'Metal', n=8)                                                                                  # el cerrojo
    m.tubo([q(x, .066) for x in (.200, .420, .640, .900, 1.160)], [.0270*k, .0250*k, .0235*k, .0220*k, .0215*k], ac, 'Metal', n=10, tapas=(True, False), jit=.03)
    for x in (.330, .610, .980): m.loft([ov(x + dx, .054 if x < .9 else .066, (.040 if x < .9 else .027), (.040 if x < .9 else .027)) for dx in (-.012, .012)], oro, 'Metal', jit=.03)
    m.loft([ov(x, .066, r, r, n=10, p=2) for x, r in ((1.120, .023), (1.140, .034), (1.185, .036), (1.196, .031))], oro, 'Metal', (False, False), jit=.03); m.loft([ov(x, .066, r, r, n=10, p=2) for x, r in ((1.196, .031), (1.192, .015), (1.120, .014))], U2, 'Pelo', (False, True), hueco=True); m.gema(q(1.130, .100), up, .008*k, .012*k, O0, 'Metal', n=6)
    m.tubo([q(.150, -.012), q(.135, -.060), q(.090, -.080), q(.040, -.064), q(.020, -.030)], [.0080*k]*5, oro, 'Metal', n=6); m.tubo([q(.100, -.010), q(.095, -.034), q(.105, -.050)], [.0070*k]*3, A1, 'Metal', n=5)
    yc = .148                                                                                                          # el catalejo
    for x0, x1, r, co, mt in ((-.060, .060, .036, L1, 'Cuero'), (.060, .078, .040, oro, 'Metal'), (.078, .215, .030, L2, 'Cuero'), (.215, .232, .038, oro, 'Metal'), (-.078, -.060, .040, oro, 'Metal')): m.tubo([q(x0, yc), q(x1, yc)], [r*k]*2, co, mt, n=12)
    m.gema(q(.234, yc), u, .030*k, .010*k, W1, 'Piel', n=10, h2=.002); m.gema(q(-.080, yc), -u, .026*k, .006*k, W2, 'Piel', n=10, h2=.002)
    for x in (-.010, .150): m.caja(q(x, .098), u, up, s, (.014*k, .020*k, .018*k), A2, 'Metal', b=.3); [cuerda(m, [q(x + dx, yc + math.cos(a)*(.040 if math.cos(a) > 0 else .072), math.sin(a)*.040) for a in np.linspace(0, 2*math.pi, 13)], .0065*k, K0, K2, n=5) for dx in (-.009, .009)]
    p = q(-.225, -.082); pluma_(m, p, uni(-Y*.9 - u*.4), s, .175*k, .026*k, W3, W2, W0); pluma_(m, p + u*.012, uni(-Y*.9 + u*.1), s, .130*k, .022*k, R3, R1, K0); m.loft([ov(x, -.046, .037, .052, n=10, p=2.4) for x in (-.240, -.212)], R1, 'Tela', jit=.05)

def pistola(m, Q, u, up, lado=1, k=1.0):
    """Una de las dos pistolas, hermanas: cachas de nogal, una huella de oro en cada una y un cañón corto y gordo. Q: el puño; u: hacia la boca; up: hacia la mira."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Pistola', (0, 0, 0)); ov = lambda x, y, w, h, n=12, p=2.6, z=0.0: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); ac = lambda uu, kk, c, n: mz(A4, A0, min(1, max(0, .40 + .45*n[1] + .10*np.dot(n, up))))
    ma = lambda uu, kk, c, n: mz(M3, M0, min(1, max(0, .42 + .26*np.dot(n, up) + .34*n[1] + .08*(kk % 2)))); eje = uni(up*.94 - u*.34); fr = uni(np.cross(s, eje))
    m.loft([ovalo(q(0, 0) + eje*y*k + fr*b*k, s, fr, w*k, h*k, n=11, p=2.5, fase=.5) for y, b, w, h in ((-.150, -.016, .026, .034), (-.138, -.014, .036, .050), (-.090, -.004, .036, .044), (-.020, .000, .034, .038), (.050, .004, .034, .042), (.096, .016, .032, .050))], ma, 'Cuero', jit=.05); m.loft([ovalo(q(0, 0) + eje*y*k + fr*b*k, s, fr, w*k, h*k, n=11, p=2.5, fase=.5) for y, b, w, h in ((-.166, -.018, .024, .032), (-.156, -.017, .038, .053), (-.142, -.015, .038, .052))], oro, 'Metal', jit=.03)
    for z in (1, -1): f = superficie(lambda x, y, z=z: q(0, 0) + eje*(-.052 + y)*k + fr*x*k + s*z*.0365*k, lambda x, y: q(0, 0) + eje*(-.052 + y)*k + fr*x*k); huella(m, f, 0, 0, .026, O1, alto=.005)
    m.caja(q(.060, .112), u, up, s, (.085*k, .038*k, .036*k), ac, 'Metal', b=.35); m.loft([ov(x, .112, r, r, n=8, p=2.0) for x, r in ((.052, .040), (.064, .050), (.118, .050), (.130, .040))], lambda uu, kk, c, n: mz(A3, A1, .5 + .4*n[1]) if kk % 2 else A4, 'Metal', jit=.03)      # el tambor
    m.tubo([q(x, .122) for x in (.130, .240, .350)], [.0310*k, .0290*k, .0285*k], ac, 'Metal', n=10, tapas=(True, False), jit=.03); m.tubo([q(.140, .084), q(.300, .088)], [.0150*k, .0130*k], lambda uu, kk, c, n: mz(A4, A2, .5 + .4*n[1]), 'Metal', n=8)
    m.loft([ov(x, .122, r, r, n=10, p=2) for x, r in ((.322, .030), (.338, .041), (.374, .043), (.384, .037))], oro, 'Metal', (False, False), jit=.03); m.loft([ov(x, .122, r, r, n=10, p=2) for x, r in ((.384, .037), (.380, .021), (.310, .020))], U2, 'Pelo', (False, True), hueco=True); m.gema(q(.352, .168), up, .008*k, .012*k, O0, 'Metal', n=6)
    m.tubo([q(-.020, .130), q(-.048, .158), q(-.070, .156)], [.0120*k, .0100*k, .0070*k], A1, 'Metal', n=6); m.tubo([q(.090, .070), q(.085, .026), q(.050, .008), q(.018, .024)], [.0070*k]*4, oro, 'Metal', n=6); m.tubo([q(.046, .070), q(.050, .042), q(.040, .030)], [.0060*k]*3, A1, 'Metal', n=5)
    m.loft([ovalo(q(0, 0) + eje*y*k, s, fr, .038*k, .043*k, n=10, p=2.4, fase=.5) for y in (.066, .084)], R1 if lado > 0 else T1, 'Tela', jit=.05)                                                                                                   # la cinta de cada una: roja la de un lado, naranja la del otro
def funda(m, Q, u, sg):
    """La funda de la pistola, amarrada al muslo. Q: dónde queda el puño guardada; u: hacia dónde apunta el cañón."""
    u = uni(u); fu = uni(V(sg, 0, -.12)); fu = uni(fu - u*np.dot(fu, u)); s = np.cross(u, fu); q = lambda x, y, z=0.0: np.asarray(Q, float) + u*x + fu*y + s*z; b = .112                                                              # el cañón va corrido hacia adelante del puño
    c = Q + s*0; m.loft([ovalo(q(x, 0, z_), s, fu, a, h, n=12, p=2.6, fase=.5) for x, a, h, z_ in ((.020, .074, .046, sg*-.085), (.032, .080, .052, sg*-.085), (.130, .070, .050, sg*-.100), (.250, .056, .046, sg*-.112), (.345, .044, .040, sg*-.116), (.352, .036, .032, sg*-.116))], lambda uu, kk, cc, n: L1 if uu < .12 else mz(L3, L1, min(1, max(0, .46 + .45*n[1] + .2*np.dot(n, fu)))), 'Cuero', jit=.05)
    f = superficie(lambda x, y: q(.150 + y, .050, sg*-.102 + x), lambda x, y: q(.15 + y, 0, sg*-.1 + x)); huella(m, f, 0, 0, -.034, O1, alto=.006)
    ce = lambda y: V(sg*.200, y, .024); m.loft([ovalo(ce(y), V(1, 0, 0), V(0, 0, 1), .186 + k_, .190 + k_, n=14, p=2.3) for y, k_ in ((.452, .000), (.450, .014), (.402, .010), (.400, -.004))], lambda uu, kk, cc, n: L2 if .2 < uu < .8 else L3, 'Cuero', (False, False), jit=.04); m.caja(ce(.426) + V(-sg*.030, 0, .204), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), (.034, .032, .010), O1, 'Metal', b=.3)      # la correa que la amarra a la pierna


# ============================================================================== en qué va cada clase
def vestir(m, t):
    """Lo rígido: sigue a cada pieza del cuerpo."""
    materiales_ropa(m); copete(m, t == 'chaman'); S_ = (1, -1); [G.pelaje_pata(m, s) for s in S_]
    if t == 'chaman':
        for s in S_: G.pelaje_brazo(m, s, desde=2, codo=False, ante=.36 if s > 0 else .66); muneca_chaman(m, s); sandalia(m, s, E2, E1)
        calzon(m); cinto_chaman(m); corona(m)
    if t == 'guardian':
        for s in S_: G.pelaje_brazo(m, s, desde=.30, codo=False, ante=.10); G.pelaje_pierna(m, s, True, False); guante_acero(m, s); greba(m, s); hombrera_concha(m, s)
        G.pelaje_cadera(m); peto(m); cinto_cuero(m); faldones(m); yelmo(m)
    if t == 'rastreador':
        for s in S_: G.pelaje_brazo(m, s, desde=2, codo=False, ante=.30, corto=True); munequera(m, s); polaina(m, s)
        for s in S_: l = 'D' if s > 0 else 'I'; H = HOMBRO*V(s, 1, 1); m.pieza('Hombrera' + l, H, 'Hombro' + l); bola(m, H + V(-s*.006, -.010, 0), (.172, .170, .168), lambda u, k, c, n: mz(E4, E2, min(1, max(0, .48 + .45*n[1] + .22*n[2]))), 'Tela', n=14, jit=.04)
        pantalon(m); cinto_cuero(m); colgados_rastro(m); sombrero(m); mochila(m)
def telas(m, E, t, d):
    """Lo blando y las armas: se hacen con la postura ya puesta."""
    if t == 'chaman':
        tela_chaman(m, E, d)
        if d.get('arma'): Q, a, de = E.agarre('I'); a = a*(1 if a[1] > 0 else -1); totem(m, Q, a, d.get('mira', V(.25, 0, 1)), largo=d.get('largo', (.90, 1.12)))
    if t == 'guardian':
        toalla(m, E, d)
        if d.get('arma'):
            Q, a, de = E.agarre('I'); a = a*(1 if a[1] > 0 else -1) if 'lanza' not in d else a*(1 if a[2] > 0 else -1); lanza(m, Q, a, d.get('mira', V(.25, 0, 1)), largo=d.get('largo', (.90, 1.42)))
            c, N, U = d.get('escudo') or (E.agarre('D')[0] + V(.10, -.02, .10), V(.62, 0, .78), Y); tabla_rescate(m, c, N, U)
    if t == 'rastreador':
        camisa(m, E, d); panuelo(m, E, d)
        if d.get('arma'): Q, a, de = E.agarre('I'); escopeta(m, Q, d['arma'][1], d.get('mira', V(-.55, .75, .35)))
