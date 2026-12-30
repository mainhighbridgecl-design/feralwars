"""Los adornos del Angora en épico y en legendario. Van sobre el cuerpo ya con su porte (angora_porte.py), así que se piden en sus medidas de verdad.

  épico        plumas talladas en amatista: le brotan de los hombros, del casco y del arma
  legendario   alas de verdad, cada clase las suyas. El Clérigo, de serafín: con las dos de la capa y las de los tobillos son seis, y detrás de la cabeza un sol de plumas. El Mago, una de
               fuego y una de hielo, y un eclipse que le da vueltas al sombrero. El Arquero, las de su halcón, de oro, y ramas de oro que le brotan de la capucha
"""
import math, random
import numpy as np
import angora_vivo as VI, angora_porte as PO, angora_ropa as R
from prismas import *
from angora import X, Y, Z, h_, H_, HC, KC
from angora_pelo import spl
from raton_ladron import aro, bola, estrella
viste, SUF = VI.viste, VI.SUF
AMA = tuple(rgb(c) for c in ('#f6e2ff', '#d29aff', '#9a4df0', '#5b1fae'))
W_ = V(1, 1, 1)

def en(n, x):
    """Un punto del diseño, donde quedó después de darle su porte."""
    q = VI.NUEVO['mapa'][n]; x = PO.lleva_(q, x); return PO.cintura(x) if n in ('Cadera', 'Torso', 'Pecho', 'HombroD', 'HombroI') else x
def cristal(m, p, d, L, w, n=-Z, dobla=.10):
    """Una pluma tallada en amatista: cuatro caras largas que terminan en punta, cada una con su tono."""
    d = uni(d); n = np.asarray(n, float); n = uni(n - d*np.dot(n, d)) if np.linalg.norm(np.cross(n, d)) > .05 else marco(d)[0]; s = np.cross(n, d); S = []
    for u, f in ((-.06, .34), (.14, .78), (.42, 1.0), (.72, .70), (1, .02)): c = np.asarray(p, float) + d*L*u - n*dobla*L*max(0, u)**2; S.append(np.array([c + s*w*f, c + n*w*.46*f, c - s*w*f, c - n*w*.46*f]))
    m.loft(S, lambda u, k, c, nn: AMA[(k + 2*(u > .5)) % 4 if k % 2 else (1 if u < .3 else 0)], 'Cristal', (False, False), jit=.05)

# ------------------------------------------------------------------------------ épico
def epico(m):
    G_, a, f, n = VI._ejes_arma()
    def hombros(c):
        for l, sg in (('D', 1), ('I', -1)):
            H = np.asarray(m.piezas['Brazo' + l]['pivote'], float); m.en('Hombro' + l)
            for x, y, z, dx, dy, dz, L, w in ((.085, .105, -.050, .55, 1, -.30, .400, .056), (.130, .080, .035, .95, .85, .10, .310, .046), (.115, .080, -.130, .85, .70, -.75, .320, .046), (.150, .040, -.045, 1.3, .55, -.15, .240, .040), (.035, .125, .040, .18, 1, .10, .260, .040)): cristal(m, H + V(sg*x, y, z), V(sg*dx, dy, dz), L, w, V(sg*.3, 0, -1))
    def corona():                                                                                                      # entre vela y vela
        m.en('Aureola'); O = en('Aureola', H_(-.012, .300, -.016)); N = uni(V(-.20, 1, .085)); S = uni(cruz(N, Z)); F = cruz(S, N); ra, rb = .352*KC*PO.CABEZA, .322*KC*PO.CABEZA
        for i in range(6): t = math.radians(120 + 60*i); e = S*math.cos(t) + F*math.sin(t); cristal(m, O + S*math.cos(t)*ra + F*math.sin(t)*rb + N*.020, N + e*.34, (.260, .205, .235, .190, .235, .205)[i], .040, e, -.12)
    def sombrero():                                                                                                    # un abanico en la cinta, al otro lado de la pluma
        m.en('Cabeza'); q = lambda x, y, z: en('Cabeza', H_(x, y, z))
        for x, z, dx, dy, dz, L in ((-.300, .080, -.62, 1, .10, .35), (-.262, .150, -.50, 1, .46, .30), (-.325, -.010, -.78, 1, -.28, .29), (-.215, .208, -.30, .9, .80, .21), (-.330, -.095, -.85, .75, -.62, .21)): cristal(m, q(x, .275, z), V(dx, dy, dz), L, .046, V(-.8, .1, .6))
    def capucha():
        m.en('Cabeza')
        for g, L in ((-60, .165), (-30, .215), (0, .275), (30, .215), (60, .165)): t = math.radians(g); e = V(math.sin(t), math.cos(t), 0); cristal(m, en('Cabeza', H_(math.sin(t)*.366, math.cos(t)*.336, .085)), e + V(0, .20, .16), L, .038, Z)
    q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z
    def ronda(u, r, k, L, w, abre, t0=.3): [cristal(m, q(u, math.cos(t)*r, math.sin(t)*r), a + (f*math.cos(t) + n*math.sin(t))*abre, L*(1 if i % 2 == 0 else .76), w, f*math.cos(t) + n*math.sin(t), -.10) for i, t in enumerate(np.linspace(0, 2*math.pi, k + 1)[:-1] + t0)]
    def cayado(): m.en('Mandoble'); ronda(.655, .030, 6, .230, .036, .62); cristal(m, q(-.950), -a, .085, .034, f)
    def baston(): m.en('Mandoble'); ronda(.545, .036, 6, .205, .034, .85); cristal(m, q(-.950), -a, .085, .036, f)
    def arco():
        for sg, L_ in ((1, 'A'), (-1, 'B')):
            for u, x, h, L in ((.20, .040, 0, .155), (.34, .066, 0, .190), (.52, .020, 1, .190), (.66, -.060, 1, .150)): m.en(f'Pala{L_}{h}'); cristal(m, G_ + (a*sg*u + f*x)*PO.ARCO, f*.62 + a*sg*.85, L, .032, n, .05)
    for c, k, w in (('clerigo', corona, cayado), ('mago', sombrero, baston), ('arquero', capucha, arco)): x = SUF[c]; viste(m, f'armadura{x}_epico', hombros, c); viste(m, f'casco{x}_epico', k); viste(m, f'arma{x}_epico', w)

# ------------------------------------------------------------------------------ legendario
HUESO = lambda sg: (V(sg*.165, 1.350, -.470), V(sg*.600, 1.690, -.640), V(sg*1.030, 2.010, -.680))                        # de dónde nace cada ala, su codo y su punta
PERFIL = ((0, .30), (.12, .62), (.34, .96), (.60, 1.0), (.80, .78), (.93, .42), (1, .03))
O0, O1, O2, O3 = (rgb(c) for c in ('#fffbd6', '#ffe27a', '#f5b138', '#a8681c'))
FU, HI = tuple(rgb(c) for c in ('#fff2a6', '#ffb52e', '#f4601c', '#a5221a', '#5c1016')), tuple(rgb(c) for c in ('#ffffff', '#b4ecff', '#55b8f6', '#2468c4', '#173c86'))
def plumon(m, p, d, L, w, tipo, chica=False):
    """Una pluma de las alas, según de quién es. Todas tienen el lomo levantado: se leen de a una desde cualquier lado."""
    d = uni(d); n = uni(-Z - d*np.dot(-Z, d)); s = np.cross(n, d); p = np.asarray(p, float); per = PERFIL if tipo != 'hielo' else ((0, .40), (.18, .80), (.46, 1.0), (.74, .62), (1, .02)); S = []
    for u, f in per: c = p + d*L*u - n*.10*L*u*u; g = .13 if tipo == 'hielo' else .16; k = f*(1 + (.16*math.sin(u*17) if tipo == 'fuego' and u > .3 else 0)); S.append(np.array([c + s*w*k - n*w*g*f, c + n*w*(.62 if tipo == 'hielo' else .30)*f, c - s*w*k - n*w*g*f, c - n*w*.05*f]))
    if tipo == 'angel': col = lambda u, k, c, nn: (O0 if u > .88 else O1) if u > .74 else mz(V(.80, .85, .96), W_, min(1, .25 + u*1.1 + (.2 if k in (0, 1) else 0)))
    elif tipo == 'fuego': col = lambda u, k, c, nn: (lambda x: mz(FU[int(x)], FU[int(x) + 1], x - int(x)))(min(3.999, max(0, (1 - u)*4.2 - (.35 if k in (0, 1) else 0))))
    elif tipo == 'hielo': col = lambda u, k, c, nn: HI[min(4, max(0, (k + (0 if u > .55 else 2 if u < .22 else 1))))] if k < 2 else HI[3 if u < .5 else 2]
    else: col = lambda u, k, c, nn: O0 if u > .92 else (O3 if int(u*8.5) % 2 and not chica else mz(O2, O1, u))
    m.loft(S, col, 'Pluma' if tipo not in ('hielo',) else 'Cristal', (False, False), jit=.04, jit_p=.04)
def luces(m, p, d, L, w, tipo):
    """El filo encendido de las largas: la punta del ala brilla con lo suyo."""
    d = uni(d); n = uni(-Z - d*np.dot(-Z, d)); q = lambda u: np.asarray(p, float) + d*L*u - n*(.10*L*u*u - w*.34*float(np.interp(u, [a for a, _ in PERFIL], [b for _, b in PERFIL]))); m.tubo([q(.18), q(.55), q(.90), q(1.04)], [.004, .0068, .0055, .0008], W_, dict(angel='EstrellaC', fuego='LlamaA', hielo='HieloC', halcon='Estrella')[tipo], n=3, jit=0)
def ala(m, l, tipo):
    sg = 1 if l == 'D' else -1; A, B, C = HUESO(sg); h0 = m.pieza('Ala' + l, A, 'Torso') if 'Ala' + l not in m.piezas else 'Ala' + l; h1 = m.pieza('AlaP' + l, B, h0) if 'AlaP' + l not in m.piezas else 'AlaP' + l; az = random.Random(7)
    oro = lambda u, k, c, n: mz(O2, O0, min(1, max(0, .5 + .5*n[1]))); hu = {'fuego': lambda u, k, c, n: mz(FU[3], FU[1], min(1, max(0, .45 + .5*n[1]))), 'hielo': lambda u, k, c, n: mz(HI[3], HI[0], min(1, max(0, .45 + .5*n[1])))}.get(tipo, oro)
    m.en(h0); m.tubo([A, mz(A, B, .5) + V(0, .045, -.01), B], [.040, .034, .028], hu, 'Metal', n=6, jit=.03); m.en(h1); m.tubo([B, mz(B, C, .5) + V(0, .040, -.01), C], [.028, .024, .010], hu, 'Metal', n=6, jit=.03); pr = lambda L, an, z: V(sg*L*math.cos(math.radians(an)), L*math.sin(math.radians(an)), z)
    for i in range(9):                                                                                                 # las largas, en abanico desde la mano
        t = i/8; p = mz(C, B, t**.85*.92); an = mz(82, -34, t**.92); L = mz(.70, .50, t)*(1.0 if i else .88); d = pr(1, an, -.10 - .02*i); m.en(h1); plumon(m, p + V(0, 0, .010*i), d, L, .070, tipo)
        if i % 2 == 0: luces(m, p + V(0, 0, .010*i), d, L, .070, tipo)
    for i in range(6): t = i/5; p = mz(B, A, t*.86); an = mz(-40, -72, t); m.en(h0); plumon(m, p + V(0, 0, .020 + .008*i), pr(1, an, -.12), mz(.50, .34, t), .068, tipo)
    for q, (P0, P1, N_, a0, a1) in enumerate(((C, B, 6, 58, -20), (B, A, 6, -30, -60))):                                       # las cortas, encima del hueso
        for i in range(N_): t = (i + .5)/N_; m.en((h1, h0)[q]); plumon(m, mz(P0, P1, t) - V(0, 0, .036), pr(1, mz(a0, a1, t), .02), .235, .056, tipo, True)
def tobillos(m, tipos):
    for l, sg in (('D', 1), ('I', -1)):
        K_ = np.asarray(m.piezas['Pie' + l]['pivote'], float); m.en('Pie' + l)
        for i, (an, L) in enumerate(((70, .215), (44, .195), (18, .160))): t = math.radians(an); plumon(m, K_ + V(sg*.105, .015 - .024*i, -.045), V(sg*.50, math.sin(t), -math.cos(t)), L, .038, tipos[0 if sg > 0 else 1])
def nimbo(m):
    """El sol de plumas que lleva detrás de la cabeza, como los ángeles de los retablos."""
    c = en('Cabeza', h_(0, .110, -.470)); m.en('Cabeza'); aro(m, c, Z, .470, .0130, W_, 'Estrella', n=36, n2=5); aro(m, c, Z, .415, .0060, W_, 'EstrellaC', n=32, n2=3)
    for i in range(18):
        t = 2*math.pi*(i + .5)/18; d = V(math.cos(t), math.sin(t), 0); L = .235 if i % 2 == 0 else .150; s = V(-d[1], d[0], 0)
        if d[1] < -.72: continue
        S = [np.array([c + d*(.492 + L*u) + s*.030*f, c + d*(.492 + L*u) + Z*.010*f, c + d*(.492 + L*u) - s*.030*f, c + d*(.492 + L*u) - Z*.010*f]) for u, f in ((0, .30), (.30, .95), (.62, .80), (1, .02))]; m.loft(S, W_, 'EstrellaC' if i % 2 else 'Estrella', (False, False), jit=0, jit_p=0)
def eclipse(m):
    """Un sol chico y una luna le dan vueltas al sombrero."""
    q = lambda x, y, z: en('Cabeza', H_(x, y, z)); c = q(0, .470, -.095); N = uni(V(.30, 1, -.05)); S = uni(cruz(N, Z)); F = cruz(S, N); r = .430; m.en('Cabeza')
    for t0, mt in ((-80, 'LlamaA'), (100, 'HieloC')): m.tubo([c + (S*math.cos(t) + F*math.sin(t))*r for t in np.radians(np.linspace(t0, t0 + 160, 17))], [.0015] + [.0115]*15 + [.0015], W_, mt, n=4, jit=0)
    s, l = c + S*r, c - S*r; bola(m, s, .078, W_, 'LlamaB', n=9, jit=0); [m.mechon(s + d*.074, d, .098 if i % 2 == 0 else .062, .024, .014, W_, arriba=N, quilla=1, mat='LlamaA', perfil=((0, 1), (.4, .7), (1, 0)), jit=0, jit_p=0) for i, d in enumerate(uni(S*math.cos(t) + Y*math.sin(t)) for t in np.linspace(0, 2*math.pi, 11)[:-1])]
    P = [(math.cos(t)*.112, math.sin(t)*.112) for t in np.radians(np.linspace(62, 298, 13))] + [(.052 + math.cos(t)*.099, math.sin(t)*.099) for t in np.radians(np.linspace(270, 90, 11))]; ex, ey, ez = uni(S), Y, uni(cruz(S, Y)); K = len(P)//2; I_ = [l + ex*x + ey*y for x, y in P[:13]]; J_ = [l + ex*x + ey*y for x, y in P[13:][::-1]]
    J_ = [J_[int(round(i*10/12))] for i in range(13)]; m.loft([np.array([a, (a + b)/2 + ez*.024, b, (a + b)/2 - ez*.024]) for a, b in zip(I_, J_)], W_, 'LuzB', (False, False), jit=0, jit_p=0)
    for t, k in ((38, .046), (62, .030), (142, .040), (222, .046), (246, .030), (318, .038)): t = math.radians(t); estrella(m, c + (S*math.cos(t) + F*math.sin(t))*(r + .012), k, .010, W_, 'EstrellaC', 4, .32, eje=uni(S*math.cos(t) + F*math.sin(t)))
def ramas(m):
    """Le brotan dos ramas de oro, como a un venado, con hojas y brotes de luz."""
    m.en('Cabeza')
    for sg in (1, -1):
        q = lambda x, y, z: en('Cabeza', H_(sg*x, y, z)); T = spl([q(.215, .270, -.060), q(.330, .420, -.110), q(.450, .520, -.080), q(.500, .690, -.100), q(.470, .860, -.070)], 12); oro = lambda u, k, c, n: mz(O3, O1, min(1, max(0, .45 + .5*n[1] + .3*u))); m.tubo(T, [.026*(1 - .80*i/12) for i in range(13)], oro, 'Metal', n=6, jit=.03)
        for i0, d, L in ((4, V(sg*.95, .55, .15), .240), (7, V(-sg*.35, 1, .10), .210), (9, V(sg*.85, .75, -.20), .170)): p = T[i0]; e = uni(d); Q = spl([p, p + e*L*.5 + Y*.015, p + e*L + Y*.05], 5); m.tubo(Q, [.0160, .0140, .0115, .0090, .0065, .0020], oro, 'Metal', n=5, jit=.03); [plumon(m, Q[k], uni(e*.6 + V(z*.7, .5, .3*z)), .105, .026, 'halcon', True) for k, z in ((3, 1), (5, -1), (5, 1))]; bola(m, Q[5], .013, W_, 'SaviaC', n=6, jit=0)
        [plumon(m, T[k], uni(V(z*sg*.9, .7, .25)), .120, .028, 'halcon', True) for k, z in ((3, -1), (6, 1), (10, -1), (12, 1), (12, -1))]; bola(m, T[12], .015, W_, 'SaviaC', n=6, jit=0)
def legendario(m):
    for c, t, k in (('clerigo', ('angel', 'angel'), nimbo), ('mago', ('fuego', 'hielo'), eclipse), ('arquero', ('halcon', 'halcon'), ramas)):
        x = SUF[c]; viste(m, f'armadura{x}_legendario', lambda: [ala(m, 'D', t[0]), ala(m, 'I', t[1])]); viste(m, f'casco{x}_legendario', k, m); viste(m, f'zapatos{x}_legendario', tobillos, m, t)
