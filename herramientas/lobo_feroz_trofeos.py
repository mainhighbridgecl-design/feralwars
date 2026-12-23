"""Los trofeos del Lobo Feroz: las tres casas de los chanchitos hechas armadura, el hacha del leñador, el cinto con nariz de chancho, el disfraz de oveja y las
cosas de la abuelita.

  CasaI     la esquina de la casa de ladrillos en el hombro derecho: ventana prendida, postigos que se abren, puerta, tejas con nieve y chimenea
  PajaD     el techo de la casa de paja en el hombro izquierdo, con su veleta (gira con el viento, y como loca cuando él sopla)
  PalosD    los palos de la segunda casa en el antebrazo izquierdo, y la puerta con aldaba de escudo: toca antes de entrar
  Hacha     un tronco con corteza y una rama que todavía da hojas; el filo lo limó en dientes y atrás tiene un ablandador de carne
"""
import math, os, random
import numpy as np
from lobo_feroz import *
from lobo_feroz_ropa import remiendo, cuadros, tira, HILO
from placas import linea, franja, region, ribete, bisel

NEGRO = rgb('#15161f')
CORAZON = [(0, -1.0), (-.52, -.45), (-.95, .10), (-.98, .52), (-.70, .86), (-.34, .84), (0, .50), (.34, .84), (.70, .86), (.98, .52), (.95, .10), (.52, -.45)]
def plano(o, ex, ey, n): o, ex, ey, n = (np.asarray(q, float) for q in (o, ex, ey, n)); return lambda u, v: (o + ex*u + ey*v, n)
def nieve(m, P, r, aplana=.62, mat='Nieve', az=None):
    """Nieve acumulada: bolas aplastadas que se montan unas sobre otras."""
    az = az or m.az
    for p, k in P: bola(m, p, (r*k, r*k*aplana, r*k*az.uniform(.85, 1.1)), lambda u, q, c, n: mz(N2, N0, .5 + .5*n[1]), mat, n=8, giro_=az.uniform(0, 1), jit=.03)
def carambano(m, p, L, r, d=(0, -1, 0)): m.mechon(np.asarray(p, float) - uni(d)*.012, d, L, r, r, rgb('#eaf6ff'), rgb('#a9d4f5'), arriba=Z, mat='Piel', quilla=1.0, perfil=((0, 1.15), (.25, .85), (.6, .5), (1, 0)))
def numero(m, f, n, h, col, mat='Pelo', gr=.004, alza=.002, w=.16):
    """Un número pintado a mano, a trazos."""
    T_ = {1: [[(-.18, .30), (.06, .5), (.06, -.5)], [(-.18, -.5), (.28, -.5)]], 2: [[(-.28, .26), (-.10, .48), (.16, .46), (.28, .24), (.16, -.02), (-.28, -.48), (.30, -.48)]], 3: [[(-.26, .44), (.24, .46), (-.02, .10), (.22, .0), (.26, -.28), (.04, -.50), (-.26, -.40)]]}[n]
    for L in T_: placas.placa(m, f, franja([(a*h, b*h) for a, b in L], w*h), du=.5, dv=.5, grosor=gr, alza=alza + gr, col=col, mat=mat, cara_interior=False)


# ------------------------------------------------------------------------------ hombro derecho: la casa de ladrillos
CASA = {}
def casa(m):
    az = random.Random(77); O = V(-.700, 2.085, -.005); U = uni(V(-1, -.10, -.03)); v_ = uni(V(-.12, 1, -.03)); v_ = uni(v_ - U*np.dot(v_, U)); W = uni(np.cross(v_, U)); W = W if W[2] > 0 else -W; L = lambda u, v, w: O + U*u + v_*v + W*w; CASA.update(O=O, U=U, V=v_, W=W, L=L)
    hu, hw, H1, HG = .205, .200, .245, .185; m.pieza('CasaI', O, 'HombroI'); LA, AL, JU = .080, .0345, .0075
    TON = (B0, B1, B1, B2, B2, B3)
    def ladrillo(c, ex, ey, ez, lx, col=None): m.caja(c, ex, ey, ez, (lx, AL/2, .0145), col if col is not None else mz(TON[az.randrange(6)], TON[az.randrange(6)], .4), 'Pelo', b=.22, jit=.05)
    bajo = lambda u: -.030 - .185*max(0, (u + hu)/(2*hu))**1.25                                                        # la pared rota baja por el costado del hombro
    vent = (-.012, .118, .066, .070)                                                                                   # ventana: centro y medio tamaño
    def pared(ori, ex, n, a0, a1, abajo, techo, huecos=(), azul=0):
        """Una pared: placa de mezcla y encima, ladrillo por ladrillo, dejando rotos los de abajo."""
        filas = int((H1 + HG + .24)/(AL + JU)) + 1; celdas = []
        for j in range(filas):
            v0 = H1 + HG - (j + 1)*(AL + JU); vm = v0 + AL/2; x = a0 - (LA + JU)*(.5 if j % 2 else 0)
            while x < a1 - .008:
                xa, xb = max(a0, x), min(a1, x + LA); x += LA + JU; c = (xa + xb)/2
                if xb - xa < .014 or vm > techo(c) - .012 or vm < abajo(c) + az.uniform(-.016, .016): continue
                if any(abs(c - q[0]) < q[2] + (xb - xa)/2 - .010 and abs(vm - q[1]) < q[3] + AL/2 - .006 for q in huecos): continue
                celdas.append((xa, xb, v0)); ladrillo(ori + ex*c + v_*vm + n*(.004 + .004*az.uniform(-1, 1)), ex, v_, n, (xb - xa)/2)
        from shapely.geometry import box as caja_; from shapely.ops import unary_union
        z = unary_union([caja_(a - JU*.9, b - JU*.9, c + JU*.9, b + AL + JU*.9) for a, c, b in celdas])
        for q in huecos: z = z.union(caja_(max(a0, q[0] - q[2] - LA*.6), q[1] - q[3] - AL*.6, min(a1, q[0] + q[2] + LA*.6), q[1] + q[3] + AL*.8)).difference(caja_(q[0] - q[2] + .004, q[1] - q[3] + .004, q[0] + q[2] - .004, q[1] + q[3] - .004))
        placas.placa(m, plano(ori, ex, v_, n), z, du=.5, dv=.5, grosor=.022, alza=.004, col=MO, dentro=MO2, mat='Pelo', jit=.04)
    te = lambda c: H1 + HG*(1 - min(1, abs(c)/hu)) if abs(c) < hu else H1
    pared(L(0, 0, hw), U, W, -hu, hu, bajo, te, [vent]); pared(L(0, 0, -hw), U, -W, -hu, hu, bajo, te); pared(L(hu, 0, 0), W, U, -hw, hw, lambda c: -.200 + .03*math.sin(c*40), lambda c: H1, [(0, .052, .066, .115)]); pared(L(-hu, 0, 0), W, -U, -hw, hw, lambda c: -.02, lambda c: H1)
    m.loft([np.array([L(a*hu*.92, v, b*hw*.92) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]) for v in (-.020, -.002)], MO2, 'Pelo', jit=.03)                  # piso
    # adentro: la pieza calentita
    u0, v0, a, b = vent; q = lambda k, w: np.array([L(u0 + x*a*k, v0 + y*b*k, w) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); m.loft([q(1.75, hw - .175), q(1.75, hw - .165)], V(1, 1, 1), 'Luz', jit=0); m.loft([q(1.70, hw - .165), q(1.45, hw - .06), q(1.05, hw - .012)], rgb('#d98a3c'), 'Pelo', (False, False), jit=.05, hueco=True)
    # marco, alféizar con nieve y un macetero con un tulipán
    for x, y, lx, ly in ((0, 1, a + .016, .0125), (0, -1, a + .022, .0140), (1, 0, .0125, b), (-1, 0, .0125, b)): m.caja(L(u0 + x*(a + .004), v0 + y*(b + .004), hw + .010), U, v_, W, (lx, ly, .016), W0 if y >= 0 else W1, 'Pelo', b=.3)
    m.caja(L(u0, v0 - b - .020, hw + .030), U, v_, W, (a + .030, .0095, .030), W1, 'Pelo', b=.3); nieve(m, [(L(u0 + x, v0 - b - .008, hw + .036), k) for x, k in ((-.075, .9), (-.048, 1.1), (.055, 1.0), (.080, .8))], .024, .45, az=az)
    for sg, n in ((1, 'PostigoA'), (-1, 'PostigoB')):                                                                  # postigos: bisagra afuera, corazón calado
        o = L(u0 + sg*(a + .012), v0, hw + .018); m.pieza(n, o, 'CasaI'); ab = math.radians(128 if sg > 0 else 118); e = eje_giro(v_, -sg*ab*(1 if np.dot(np.cross(v_, U), W) < 0 else -1)) @ (-U*sg); nn = uni(np.cross(e, v_)); nn = nn if np.dot(nn, W) > 0 else -nn; CASA[n] = (e, nn, sg, ab); w = a*.98
        f = plano(o, e, v_, nn); placas.placa(m, f, [(.002, -b), (w, -b), (w, b), (.002, b)], [[(w*.5 + x*.0155, .020 + y*.0155) for x, y in CORAZON]], du=w/3, dv=.05, grosor=.010, alza=.005, col=lambda u, v, p, n_, d: (rgb('#3f8f5a'), rgb('#4fa56b'), rgb('#377f4f'))[int(u/w*3 - 1e-6) % 3], mat='Pelo', jit=.04)
        for y in (-b*.72, b*.78): m.caja(o + e*w*.5 + v_*y + nn*.009, e, v_, nn, (w*.46, .0075, .0045), rgb('#2c6a41'), 'Pelo', b=.3)
    m.en('CasaI')
    # la puerta del costado: arco de madera, bisagras negras y manilla de oro
    f = plano(L(hu, 0, 0), W, v_, U); ar = [(-.056, -.062), (.056, -.062), (.056, .095)] + [(.056*math.cos(t), .095 + .060*math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(-.056, .095)]; placas.placa(m, f, ar, du=.028, dv=.4, grosor=.018, alza=.008, desfase=(0, 0), col=lambda u, v, p, n, d: (W1, W2, W1, mz(W1, W0, .4))[int((u + .056)/.028) % 4], mat='Pelo', jit=.05)
    ribete(m, f, linea([(-.064, -.062, 1), (-.064, .095), (-.045, .142), (0, .164), (.045, .142), (.064, .095), (.064, -.062, 1)], n=3), .0095, MO, 'Pelo', n=5, alza=.012)
    for y in (-.020, .072): m.caja(L(hu + .013, y, -.026), W, v_, U, (.030, .0065, .004), NEGRO, 'Metal', b=.3)
    bola(m, L(hu + .020, .030, .034), .0095, O1, 'Metal', n=7); m.caja(L(hu + .020, -.074, 0), W, v_, U, (.074, .0120, .034), rgb('#a7a59d'), 'Pelo', b=.3); m.gema(L(hu + .012, .098, 0), U, .020, .004, O0, 'Luz', n=4)
    f = plano(L(hu, .200, .0), W, v_, U); placas.placa(m, f, [(-.036, -.022), (.036, -.022), (.036, .022), (-.036, .022)], du=.5, dv=.5, grosor=.010, alza=.014, col=rgb('#2d4a78'), mat='Metal'); numero(m, plano(L(hu + .014, .200, 0), W, v_, U), 3, .034, P0)
    # techo: tejas de pizarra, una cayéndose y un hueco con las tablas a la vista
    pe = math.atan2(HG, hu); ca, sa = math.cos(pe), math.sin(pe); LT = .292; WT = hw + .042; cum = H1 + HG + .012
    for sg in (1, -1):
        dn = U*sg*ca - v_*sa; no = U*sg*sa + v_*ca; o = L(0, cum, 0); m.loft([np.array([o + dn*t*LT + W*z*WT + no*h for t, h in ((-.02, .004), (1, .004), (1, -.014), (-.02, -.014))]) for z in (-1, -.5, 0, .5, 1)], W2, 'Pelo', jit=.06)
        for j in range(6):
            t = LT*(1.03 - (j + .55)/6.0); K = 7
            for i in range(K + (j % 2)):
                z = (-1 + 2*(i + (.5 if j % 2 == 0 else 0))/K)*WT*.985
                if sg > 0 and (j, i) in ((2, 4), (2, 5), (3, 4)): continue
                aw = WT/K*.94; aw = aw if j % 2 == 0 or 0 < i < K else aw*.55; z = z if j % 2 == 0 or 0 < i < K else math.copysign(WT - aw, z); ro = eje_giro(no, az.uniform(-.05, .05)) if (sg, j, i) != (1, 1, 3) else eje_giro(no, .55); ab = .13 + az.uniform(-.02, .03); d2 = uni(dn*math.cos(ab) + no*math.sin(ab)*.0 - no*0); c = o + dn*t + W*z + no*(.013 + .0045*(j % 2)); n2 = uni(no*math.cos(ab*.5) - dn*math.sin(ab*.5)*-1*0 + dn*0); m.caja(c, ro @ uni(dn - no*.13), n2, ro @ W, (LT/6*.80, .0062, aw), mz((T0, T1, T1, T2, T2, T3)[az.randrange(6)], T1, .35), 'Pelo', b=.35, jit=.05)
    m.tubo([L(0, cum + .016, w) for w in np.linspace(-WT, WT, 7)], [.0145]*7, T3, 'Pelo', n=6)
    for w, k in ((-.19, 1.0), (-.13, 1.25), (-.06, 1.0), (.02, 1.3), (.09, 1.1), (.15, 1.35), (.205, 1.0)): nieve(m, [(L(az.uniform(-.012, .012), cum + .022, w), k)], .042, .55, az=az)
    for sg, Q in ((1, ((.07, .19, 1.2), (.11, .185, 1.0), (.16, .19, .8), (.10, -.17, 1.1), (.23, .10, 1.2), (.245, .04, 1.0), (.24, .165, 1.0))), (-1, ((.06, .18, 1.1), (.12, .19, .9), (.24, .15, 1.2), (.25, .08, 1.0), (.245, -.02, .9), (.24, .20, 1.0)))):
        dn = U*sg*ca - v_*sa; no = U*sg*sa + v_*ca
        for t, w, k in Q: bola(m, L(0, cum, w) + dn*t + no*.024, (.043*k, .024*k, .042*k), lambda u, q, c, n: mz(N2, N0, .5 + .5*n[1]), 'Nieve', n=8, eje=no, jit=.03)
        for w, L_ in ((.21, .075), (.165, .050), (.115, .088), (.06, .045), (-.02, .070), (-.10, .050), (-.17, .080)): carambano(m, L(0, cum, w) + dn*(LT - .004) - no*.012, L_*az.uniform(.85, 1.2), .0085)
    for sg in (1, -1):                                                                                                 # tapacanes de la fachada
        dn = U*sg*ca - v_*sa; no = U*sg*sa + v_*ca
        for z in (WT, -WT): m.caja(L(0, cum, z) + dn*LT*.5 - no*.010, dn, no, W, (LT*.51, .0165, .0085), W0, 'Pelo', b=.3)
    f = plano(L(0, .338, hw + .014), U, v_, W); disco(m, L(0, .338, hw + .010), W, .031, .006, W1, 'Pelo', n=12, col_canto=W3); placas.placa(m, plano(L(0, .338, hw + .016), U, v_, W), [(x*.017, y*.017) for x, y in CORAZON], du=.5, dv=.5, grosor=.005, alza=.004, col=R1, mat='Pelo', cara_interior=False)
    # chimenea torcida
    c0 = L(.112, H1 + .085, -.085); up = uni(v_ + U*.16 - W*.05); e1 = uni(U - up*np.dot(U, up)); e2 = np.cross(up, e1); CASA['boca'] = c0 + up*.262
    for j in range(7):
        g = az.uniform(-.05, .05); a1, a2 = e1*math.cos(g) + e2*math.sin(g), -e1*math.sin(g) + e2*math.cos(g); k = 1.0 if j < 5 else 1.24; c = c0 + up*(.018 + .034*j) + e1*az.uniform(-.004, .004)
        for x in (1, -1):
            for y in (1, -1): (ladrillo(c + (a1*x*.024 + a2*y*.024)*k, a1, up, a2, .0225*k) if False else m.caja(c + (a1*x*.0235 + a2*y*.0235)*k, a1, up, a2, (.0220*k, .0152, .0220*k), mz(TON[az.randrange(6)], B2, .3), 'Pelo', b=.25, jit=.05))
    m.loft([ovalo(c0 + up*(.255 + h), e1, e2, r, r, n=8, fase=.5) for h, r in ((0, .036), (.030, .031))], NEGRO, 'Pelo'); nieve(m, [(c0 + up*.248 + e1*x + e2*y, k) for x, y, k in ((.045, .03, 1), (-.040, .035, .8), (.03, -.045, .9))], .022, .5, az=az)
    # correas de cuero que la amarran al hombro
    for w in (.105, -.115):
        P = [L(-.235, .060, w), L(-.262, -.040, w), L(-.200, -.105, w*1.0), L(-.05, -.150, w*1.05)]; N_ = [uni(p - V(-.50, 1.95, 0)) for p in P]; tira(m, P, N_, .026, lambda u, v, c, n: L1 if .2 < v < .8 else L2, grosor=.011)

def humo_casa(): return CASA['boca']


# ------------------------------------------------------------------------------ hombro izquierdo: la casa de paja, con su veleta
PAJA = {}
def paja(m):
    az = random.Random(88); C = V(.655, 2.030, .000); U = uni(V(.42, 1, -.02)); T_ = C + U*.300; m.pieza('PajaD', V(.560, 1.980, .0), 'HombroD'); PAJA.update(tope=T_, eje=U)
    e1 = uni(X - U*np.dot(X, U)); e2 = np.cross(U, e1); f = lambda g, s: C + U*(.285*math.cos(s*math.pi/2*1.12)) + (e1*math.sin(math.radians(g))*.270 + e2*-math.cos(math.radians(g))*.285)*math.sin(min(1, s)*math.pi/2)**.9
    ff = superficie(f, C - U*.05, eu=.5, ev=.01); m.loft([np.array([f(g, s) - (f(g, s) - C)*.05 for g in np.linspace(0, 360, 15)[:-1]]) for s in (.03, .25, .50, .75, 1.0)], S3, 'Pelo', jit=.10)
    TO = (S0, S1, S1, S2, S2, S3)
    for s, n, L, w in ((1.0, 28, .235, .0260), (.80, 27, .235, .0250), (.58, 23, .225, .0240), (.36, 17, .205, .0225)):
        for i in range(n):
            g = 360*(i + az.uniform(-.3, .3))/n; p, nn = ff(g, s*az.uniform(.94, 1.03)); q, _ = ff(g + az.uniform(-3, 3), s + .02); d = uni(q - p); a = mz(TO[az.randrange(6)], TO[az.randrange(6)], .5); m.mechon(p + nn*.004 - d*.055, uni(d + nn*az.uniform(.02, .24)), L*az.uniform(.80, 1.22), w, .0115, mz(a, S3, .45), a, arriba=nn, dobla=(0, -.16, 0), quilla=.4, perfil=((0, .8), (.35, 1), (.80, .82), (1, .12)), jit=.08)
    for k in range(26):                                                                                                # pajitas sueltas
        g = az.uniform(0, 360); s = az.uniform(.35, 1.05); p, nn = ff(g, s); q, _ = ff(g, s + .02); d = uni(uni(q - p) + nn*az.uniform(.25, .8) + e1*az.uniform(-.5, .5)); m.tubo([p + nn*.012, p + nn*.012 + d*az.uniform(.12, .24)], [.0042, .0030], TO[az.randrange(5)], n=4)
    for s, r in ((.52, .0135), (.86, .0120)):                                                                          # cuerda roja que la amarra
        cuerda(m, [ff(g, s)[0] + ff(g, s)[1]*.028 for g in np.linspace(0, 360, 30)], r, R1, R3)
    o, n = ff(38, .70); [m.tubo([o + n*.030, o + n*.050 + e*.05 - Y*.02, o + n*.045 + e*.075 - Y*.10], [.010, .009, .007], R1, n=5) for e in (uni(np.cross(Y, n)), -uni(np.cross(Y, n)))]; bola(m, o + n*.038, .021, R1, n=7)
    # el moño de arriba
    for i in range(13): g = 2*math.pi*i/13; d = uni(U + (e1*math.cos(g) + e2*math.sin(g))*az.uniform(.35, .75)); m.mechon(T_ - U*.055, d, .150*az.uniform(.8, 1.2), .0190, .0100, S2, TO[az.randrange(4)], arriba=-(e1*math.cos(g) + e2*math.sin(g)), quilla=.4, perfil=((0, .6), (.4, 1), (.85, .8), (1, .1)))
    aro(m, T_ - U*.020, U, .036, .0125, R1, 'Pelo', n=12)
    # letrero colgando: N° 1
    p, n = ff(4, .99); p = p + n*.030 - Y*.030; m.pieza('Letrero', p, 'PajaD'); s = uni(np.cross(Y, n)); nn = uni(np.cross(s, Y)); c = p - Y*.092; m.caja(c, s, Y, nn, (.062, .042, .0085), W1, 'Pelo', b=.25); m.caja(c + nn*.004, s, Y, nn, (.053, .033, .0075), W0, 'Pelo', b=.25); numero(m, plano(c + nn*.012, s, Y, nn), 1, .052, R2)
    for x in (.042, -.042): m.tubo([p + s*x*.4, c + s*x + Y*.040], [.0042, .0042], S3, n=4)
    # la veleta: un gallo de lata de oro sobre una flecha
    b = T_ + U*.02; m.pieza('VeletaP', b, 'PajaD'); m.tubo([b - U*.05, b + Y*.235], [.0085, .0070], A3, 'Metal', n=6); q = b + Y*.120
    for d, le in ((X, 0), (Z, 1), (-X, 2), (-Z, 3)): m.tubo([q, q + d*.052], [.0045, .0045], A2, 'Metal', n=4); m.gema(q + d*.058, d, .0120, .010, O1 if le == 1 else A1, 'Metal', n=4)
    v = b + Y*.200; m.pieza('Veleta', v, 'VeletaP'); d = Z; f = plano(v, d, Y, -X); m.tubo([v - d*.110, v + d*.120], [.0062, .0062], O2, 'Metal', n=5); m.loft([biselada(v + d*(.112 + t), X, Y, w, .0045, .3) for t, w in ((0, .030), (.045, .002))], O1, 'Metal'); [m.caja(v - d*.098 + Y*y, d, uni(Y + d*.7*(-1 if y > 0 else 1)), X, (.020, .0055, .0035), R1, 'Metal', b=.3) for y in (.012, -.012)]
    GA = [(-.085, .100), (-.100, .150), (-.075, .190), (-.040, .185), (-.045, .150), (-.020, .125), (.012, .120), (.030, .150), (.028, .180), (.022, .200), (.036, .192), (.044, .206), (.054, .192), (.066, .200), (.066, .178), (.088, .168), (.066, .158), (.066, .142), (.056, .130), (.058, .100), (.040, .066), (.014, .046), (.012, .010), (-.004, .010), (-.004, .044), (-.040, .058), (-.066, .078)]
    placas.placa(m, plano(v, d, Y, X), GA, du=.03, dv=.03, grosor=.012, alza=.006, col=lambda a, b_, p, n_, di: O1 if di > .010 else O2, mat='Piel', jit=.05); m.gema(v + d*.050 + Y*.172 + X*.008, X, .006, .003, NEGRO, 'Pelo', n=5); m.gema(v + d*.050 + Y*.172 - X*.008, -X, .006, .003, NEGRO, 'Pelo', n=5)


# ------------------------------------------------------------------------------ antebrazo izquierdo: los palos de la segunda casa y su puerta
PUERTA = {}
def palos(m):
    az = random.Random(99); C, W = CODO.copy(), MUNECA.copy(); d = uni(W - C); L = np.linalg.norm(W - C); n = uni(X - d*np.dot(X, d)); s = np.cross(d, n); m.pieza('PalosD', mz(C, W, .30), 'AntebrazoD'); r = lambda t: float(np.interp(t, (.0, .32, .62, .90), (.150, .172, .152, .118)))
    for i in range(12):
        g = 2*math.pi*(i + .2*az.uniform(-1, 1))/12; e = n*math.cos(g) + s*math.sin(g); a, b = -.20*az.uniform(.4, 1.25) if math.cos(g) > -.3 else .02, az.uniform(.80, .96); q = r(.05), r(.40), r(.88); k = az.uniform(.0165, .0235); co = mz(W2, W3, az.random()); P = [C + d*L*a + e*(q[0]*.98), C + d*L*.38 + e*q[1], C + d*L*b + e*q[2]]
        m.tubo(P, [k*.92, k, k*.86], lambda u, j, c, nn, co=co: mz(co, W4, .35*(j % 3 == 0)), n=6, jit=.08, tapas=(False, False))
        for p, dd in ((P[0], uni(P[0] - P[1])), (P[2], uni(P[2] - P[1]))): m.loft([ovalo(p + dd*h, *marco(dd), k*f, k*f, n=6, fase=.5) for h, f in ((-.004, .94), (.006, .74))], W0, jit=.05)
        if i % 4 == 1: p = mz(P[0], P[1], .5); m.tubo([p, p + uni(e + d*.3)*.050, p + uni(e + d*.6)*.078], [k*.55, k*.42, k*.20], W3, n=5)
    for t in (.14, .66):
        for h in (-.017, .017): cuerda(m, [C + d*(L*t + h) + (n*math.cos(g) + s*math.sin(g))*(r(t) + .021) for g in np.linspace(0, 2*math.pi, 24)], .0120, S1, S3)
    # la puerta de la casa de palos, arrancada con bisagras y todo
    nn = uni(n*1.0 - d*.0); up = -d; la = np.cross(up, nn); o = C + d*L*.40 + nn*(r(.4) + .046); m.pieza('Puerta', o, 'PalosD'); PUERTA.update(o=o, n=nn, up=up, la=la); f = plano(o, la, up, nn); hw, H0_, H1_ = .150, -.250, .185
    BO = [(-hw, H0_), (hw, H0_), (hw, H1_)] + [(hw*math.cos(t), H1_ + .082*math.sin(t)) for t in np.linspace(0, math.pi, 11)[1:-1]] + [(-hw, H1_)]; k = 5
    for i in range(k):
        x0, x1 = -hw + 2*hw*i/k, -hw + 2*hw*(i + 1)/k; c = (W1, mz(W1, W2, .5), W0, W1, mz(W1, W2, .7))[i]; z = region(BO).intersection(region([(x0 + .003, -1), (x1 - .003, -1), (x1 - .003, 1), (x0 + .003, 1)])).difference(region([(x*.034, .150 + y*.034) for x, y in CORAZON])); placas.placa(m, f, z, du=.5, dv=.11, grosor=.026, alza=.002 + .004*az.uniform(-1, 1), col=lambda u, v, p, q, d_, c=c: mz(c, W3, .22*(int(v*23 + i*3) % 3 == 0)), mat='Pelo', jit=.06)
        for y in (-.18, .02): m.tubo([o + la*(x0 + .5*(x1 - x0)) + up*(y + .03*az.uniform(-1, 1)) + nn*.004, o + la*(x0 + .5*(x1 - x0) + .008) + up*(y + .07) + nn*.004], [.0026, .0016], W3, n=4)
    for y in (-.175, .070): m.caja(o + up*y + nn*.013, la, up, nn, (hw*.96, .0230, .0120), W2, 'Pelo', b=.25, jit=.05); [disco(m, o + la*x + up*y + nn*.026, nn, .0080, .0035, A2, n=7) for x in (-.115, -.055, .055, .115)]
    a, b = V(-hw*.80, -.150, 0), V(hw*.80, .045, 0); dd = uni(la*(b - a)[0] + up*(b - a)[1]); m.caja(o + la*(a + b)[0]/2 + up*(a + b)[1]/2 + nn*.011, dd, np.cross(nn, dd), nn, (np.linalg.norm(b - a)/2, .0190, .0100), W2, 'Pelo', b=.25, jit=.05)
    for y in (-.175, .070): m.caja(o - la*(hw + .012) + up*y + nn*.018, la, up, nn, (.036, .0150, .0060), NEGRO, 'Metal', b=.3); m.tubo([o - la*(hw + .044) + up*(y + e) + nn*.016 for e in (-.022, .022)], [.0095]*2, NEGRO, 'Metal', n=6)
    # aldaba: una cabeza de chancho de fierro con su argolla
    c = o + la*.0 + up*-.052 + nn*.030; bola(m, c, (.030, .014, .027), A3, 'Metal', n=9, eje=nn); bola(m, c + nn*.014 - up*.004, (.0155, .010, .0120), A2, 'Metal', n=8, eje=nn); [m.gema(c + nn*.024 + la*x - up*.004, nn, .0035, .002, NEGRO, 'Pelo', n=5) for x in (-.006, .006)]; [m.mechon(c + la*x*.020 + up*.017, uni(up + la*x*.5), .022, .010, .006, A2, A3, arriba=nn, mat='Metal') for x in (1, -1)]
    m.pieza('Aldaba', c + nn*.018 - up*.012, 'Puerta'); aro(m, c + nn*.022 - up*.046, nn, .034, .0065, A1, n=14, arriba=up); bola(m, c + nn*.022 - up*.080, .0110, A0, 'Metal', n=7); m.en('Puerta')
    placas.placa(m, plano(o + up*.232 + nn*.004, la, up, nn), [(-.034, -.022), (.034, -.022), (.034, .022), (-.034, .022)], du=.5, dv=.5, grosor=.010, alza=.012, col=rgb('#2d4a78'), mat='Metal'); numero(m, plano(o + up*.232 + nn*.016, la, up, nn), 2, .034, P0)
    remiendo(m, ['Puerta'], o + la*.085 - up*.232 + nn*.4, -nn, .034, .020, 18, W0, hilo=A1, nu=2, nv=1, alza=.002, grosor=.008, arriba=up)


# ------------------------------------------------------------------------------ brazo derecho: muñequera de cuero con tachas y la cinta de Caperucita
def munequera(m):
    C, W = CODO*V(-1, 1, 1), MUNECA*V(-1, 1, 1); d = uni(W - C); L = np.linalg.norm(W - C); n = uni(-X - d*np.dot(-X, d)); s = np.cross(d, n); m.pieza('Munequera', mz(C, W, .75), 'AntebrazoI'); r = lambda t: float(np.interp(t, (.50, .62, .80, .97), (.156, .148, .128, .122))); f = lambda g, t: C + d*L*t + (n*math.cos(g) + s*math.sin(g))*r(t); G = np.linspace(0, 2*math.pi, 21)
    tela(m, [[(f(g, t), uni(n*math.cos(g) + s*math.sin(g))) for g in G] for t in (.55, .60, .72, .84, .95, .99)], .014, lambda u, v, c, q: L1 if .14 < u < .86 else L0, jit=.05)
    for t in (.64, .90):
        for g in np.linspace(0, 2*math.pi, 11)[:-1]: q = n*math.cos(g) + s*math.sin(g); m.mechon(f(g, t) + q*.010, q, .044, .0165, .0165, A2, A0, arriba=d, mat='Metal', quilla=1.0, perfil=((0, 1), (.35, .7), (1, 0)))
    for h in (.755, .790): aro(m, C + d*L*h, d, r(h) + .012, .0105, R1, 'Pelo', n=20, n2=5, arriba=n)
    p = f(math.radians(-40), .77); q = uni(n*math.cos(math.radians(-40)) + s*math.sin(math.radians(-40))); bola(m, p + q*.030, .022, R1, n=7)
    for i, e in enumerate((1, -1)): m.pieza(f'Tirita{i}', p + q*.030, 'Munequera'); tira(m, [p + q*(.034 + .02*t) + V(0, -.150*t, e*.045*t) for t in (0, .33, .66, 1)], q, [.010, .016, .018, .019], lambda u, v, c, nn: R0 if i else R1, grosor=.006)


# ------------------------------------------------------------------------------ el cinto y lo que cuelga de él
def y_cinto(g): return 1.300 + .035*(1 - math.cos(math.radians(g)))/2 - .030*max(0, math.cos(math.radians(g)))
def cinto(m):
    m.pieza('Cinto', (0, 1.300, -.030), 'Cadera'); f = lambda g, k, e: P_C(g, y_cinto(g) + k, .040 + e); G = np.linspace(0, 360, 33)
    tela(m, [[(f(g, k, 0), uni(polar(g) + Y*k*3)) for g in G] for k in (-.050, -.040, 0, .040, .050)], .016, lambda u, v, c, n: L1 if .15 < u < .85 else L0, jit=.05)
    for g in range(30, 331, 20):
        p = f(g, 0, .016); d = polar(g); disco(m, p, d, .0170, .0055, O1, n=8, col_canto=O2) if g % 40 == 30 else m.gema(p, d, .013, .012, A1, 'Metal', n=4)
    # hebilla: la nariz del chancho de la aldaba, en bronce, con la argolla
    p = f(0, 0, .010); c = p + Z*.030; aro(m, c, Z, .082, .0145, O1, n=20, n2=6); disco(m, c - Z*.004, Z, .078, .012, rgb('#b5522f'), n=20, col_canto=O3); bola(m, c + Z*.022, (.052, .030, .042), lambda u, k, cc, n: mz(rgb('#c9713f'), rgb('#f3a56b'), .5 + .5*n[1]), 'Metal', n=12, eje=Z); disco(m, c + Z*.050, Z, .040, .0065, rgb('#f0a070'), n=14, col_canto=rgb('#b86238'))
    for x in (-.0155, .0155): m.caja(c + V(x, .003, .056), X, Y, Z, (.0070, .0125, .004), NEGRO, 'Pelo', b=.5)
    m.pieza('Argolla', c + Z*.040 + Y*-.012, 'Cinto'); aro(m, c + V(0, -.060, .058), Z, .047, .0080, O0, n=18, n2=6)
    # la correa cruzada que sujeta la casa: del hombro derecho a la cadera izquierda
    m.en('Pecho'); A, B = V(-.40, 2.03, .20), V(.40, 1.47, .20); c0 = V(0, 1.72, .0)
    for por, nom, t0, t1 in ((1, 'Pecho', 0, 1), (-1, 'Pecho', 0, 1)):
        P, N_ = [], []
        for t in np.linspace(t0, t1, 15):
            q = mz(A, B, t); dd = uni(V(q[0]*.9, 0, por*math.sqrt(max(.02, .27 - q[0]**2)))); r = m.pegar(['Pecho', 'Torso', 'Panza'], [V(0, q[1], 0) + dd*1.2], [-dd])[0]
            if r is not None: P.append(r[0] + dd*.022); N_.append(uni(dd + r[1]*.3))
        m.en(nom); tira(m, P, N_, .036, lambda u, v, c, n: L1 if .2 < v < .8 else L2, grosor=.014, jit=.05)
        for i in range(1, len(P) - 1, 2): m.gema(P[i] + N_[i]*.016, N_[i], .0110, .008, O1, 'Metal', n=6)


LANA0, LANA1, LANA2 = rgb('#ffffff'), rgb('#f2ece0'), rgb('#cfc6b6')
def lana(m, P, az, r0=.050, mat='Pelo'):
    """Vellón: bultos redondos que se montan unos sobre otros. P = [(centro, tamaño)]."""
    for p, k in P: bola(m, p, (r0*k, r0*k*az.uniform(.84, 1.0), r0*k), lambda u, q, c, n: mz(LANA2, LANA0, min(1, max(0, .55 + .5*n[1]))), mat, n=8, giro_=az.uniform(0, 1), jit=.04, filas=(-.95, -.62, -.10, .45, .92))
def pata_oveja(m, p, d, az, L=.17):
    """Manga del disfraz con su pezuña de cartón."""
    d = uni(d); lana(m, [(p + d*L*t, k) for t, k in ((.05, .86), (.32, .92), (.60, .84), (.82, .70))], az, .042); q = p + d*L; S_, N_ = marco(d, Z); m.loft([ovalo(q + d*h, S_, N_, r, r, n=8, p=2.4, fase=.5) for h, r in ((-.010, .024), (.014, .028), (.052, .036), (.066, .032))], lambda u, k, c, n: U1 if k % 2 else U0, 'Piel'); m.caja(q + d*.044 + N_*.030, S_, d, N_, (.0035, .026, .012), NEGRO, 'Pelo', b=.2)

FALDAS = {}
def disfraz(m):
    """El disfraz de oveja amarrado a la cintura como un chaleco: rollo de lana, mangas anudadas adelante, faldones y la careta colgando con sus botones."""
    az = random.Random(55); m.pieza('Disfraz', (0, 1.215, -.030), 'Cadera'); r = lambda g, y, k: P_C(g, y, k); y0 = lambda g: 1.215 + .030*(1 - math.cos(math.radians(g)))/2 - .010*math.cos(math.radians(g))
    lana(m, [(r(g, y0(g) + az.uniform(-.012, .012), .062) + V(0, 0, 0), az.uniform(.95, 1.30)) for g in np.linspace(26, 338, 27)], az, .058); lana(m, [(r(g, y0(g) - .055, .050), az.uniform(.80, 1.05)) for g in np.linspace(40, 325, 20)], az, .054)
    k = r(14, 1.190, .105); bola(m, k, (.052, .044, .042), LANA1, n=9, jit=.05); lana(m, [(k + V(-.055, .015, -.02), .8), (k + V(.055, .015, -.015), .8)], az, .048)                                 # el nudo
    for i, (dx, L) in enumerate(((-.42, .20), (.36, .17))): m.pieza(f'Manga{i}', k + V(dx*.05, -.02, .015), 'Disfraz'); pata_oveja(m, k + V(dx*.06, -.035, .018), V(dx, -1, .18), az, L)
    # faldones: cuelgan y se abren con el muslo que sube
    for n, g0, an, y1, W in (('FaldaA', -20, 62, .930, .30), ('FaldaB', -78, 54, .860, .28), ('FaldaC', -132, 50, .820, .27), ('FaldaD', 132, 50, .845, .27), ('FaldaE', 76, 50, .955, .24)):
        c = r(g0, 1.170, .070); m.pieza(n, c, 'Disfraz'); d = polar(g0); s = np.cross(Y, d); FALDAS[n] = (g0, d); H = 1.170 - y1; NF = 5
        q = lambda x, t: c + s*x*W*.5*(1 + .18*t) + d*(.012 + .030*t - .10*(x*x)*W*.9) - Y*H*t
        m.loft([np.array([q(x, t) + d*h for x, h in ((-1, .012), (0, .012), (1, .012), (1, -.012), (0, -.012), (-1, -.012))]) for t in (0, .35, .7, 1)], LANA2, jit=.04)
        for j in range(NF): t = (j + .3)/NF; K = 4 if j < NF - 1 else 3; lana(m, [(q((-1 + 2*(i + .5 + .25*(j % 2))/K)*.92, t) + d*.026, az.uniform(.85, 1.25)*(1.05 - .15*t)) for i in range(K)], az, .044)
        if n in ('FaldaB', 'FaldaD'): b = q(0, .30) + d*.072; disco(m, b, d, .023, .006, rgb('#3f7fb8') if n == 'FaldaB' else R1, 'Pelo', n=10); [m.gema(b + d*.007 + s*x + Y*y, d, .0035, .002, NEGRO, 'Pelo', n=4) for x, y in ((.007, .007), (-.007, .007), (.007, -.007), (-.007, -.007))]
    for i, (g, L) in enumerate(((-105, .16), (158, .15))): p = r(g, 1.02 if i == 0 else 1.05, .125); m.pieza(f'Manga{i + 2}', p + Y*.02, 'Disfraz'); pata_oveja(m, p, V(polar(g)[0]*.15, -1, polar(g)[2]*.15), az, L)
    # la careta: cara de trapo con ojos de botón, sonrisa cosida y orejas de fieltro
    g = 62; p = r(g, 1.190, .150); m.pieza('Careta', p, 'Disfraz'); careta(m, p - Y*.115 + polar(g)*.020, uni(polar(g) + V(0, .10, .25)), Y, .105, az)

def careta(m, c, n, up, k, az):
    """Cabeza de oveja de trapo, mirando hacia n; k: medio alto."""
    n = uni(n); u = uni(np.asarray(up, float) - n*np.dot(up, n)); s = np.cross(u, n); T = lambda x, y, z: c + (s*x + u*y + n*z)*k; FI, FI2 = rgb('#3a3340'), rgb('#4d4553')
    m.loft([ovalo(T(0, y, z), s, n, a*k, b*k, n=11, p=2.3, fase=.5) for y, z, a, b in ((-1.02, .32, .20, .14), (-.86, .34, .42, .34), (-.50, .30, .52, .44), (-.05, .20, .62, .50), (.40, .08, .64, .52), (.72, .0, .46, .40), (.86, -.04, .20, .18))], lambda q, i, cc, nn: mz(FI, FI2, .5 + .5*np.dot(nn, u)), jit=.05)
    lana(m, [(T(x, y, z), f) for x, y, z, f in ((0, .92, .10, 1.25), (-.42, .80, .06, 1.1), (.42, .80, .06, 1.1), (-.24, .62, .40, .95), (.24, .64, .38, .95), (0, .72, .42, 1.0), (-.70, .48, -.12, 1.1), (.70, .48, -.12, 1.1), (-.76, .10, -.20, 1.1), (.76, .10, -.20, 1.1), (-.68, -.32, -.18, 1.0), (.68, -.32, -.18, 1.0), (0, .60, -.42, 1.3), (-.4, .2, -.45, 1.3), (.4, .2, -.45, 1.3), (0, -.2, -.35, 1.3), (-.40, -.55, -.10, .9), (.40, -.55, -.10, .9))], az, .33*k)
    for x, col, rr in ((-.29, rgb('#f7f2e4'), .20), (.30, rgb('#7fc4e8'), .235)):                                       # dos botones distintos
        b = T(x, .14, .66 if x < 0 else .66); disco(m, b, uni(n + s*x*.5), rr*k, .034*k, col, 'Piel', n=12, col_canto=mz(col, NEGRO, .3)); [m.gema(b + uni(n + s*x*.5)*.040*k + (s*a + u*e)*.055*k, n, .030*k, .015*k, NEGRO, 'Pelo', n=5) for a, e in ((1, 1), (-1, 1), (1, -1), (-1, -1))]; m.tubo([b + n*.050*k + (s*1 + u*1)*.055*k, b + n*.050*k - (s*1 + u*1)*.055*k], [.014*k]*2, R1, n=4); m.tubo([b + n*.050*k + (s*1 - u*1)*.055*k, b + n*.050*k - (s*1 - u*1)*.055*k], [.014*k]*2, R1, n=4)
    P = [T(x, -.50 - .16*(1 - (x/.34)**2) + .10, .72 - .30*x*x) for x in np.linspace(-.34, .34, 7)]; m.tubo(P, [.016*k]*7, HILO, n=4)
    for i in range(1, 6): p = P[i]; m.tubo([p + u*.055*k + n*.010*k, p - u*.055*k + n*.010*k], [.013*k]*2, HILO, n=4)
    m.tubo([T(-.10, -.16, .74), T(0, -.24, .80), T(.10, -.16, .74)], [.02*k, .035*k, .02*k], K0, n=5)
    for sg in (1, -1): b = T(sg*.62, .42, .10); d = uni(s*sg - u*.30 + n*.10); m.mechon(b, d, .72*k, .20*k, .055*k, FI, FI2, arriba=u, dobla=-u*.30, quilla=.5, perfil=((0, .6), (.4, 1), (.8, .7), (1, .05))); m.mechon(b + n*.02*k + u*.045*k, d, .60*k, .12*k, .03*k, K1, K0, arriba=u, dobla=-u*.30, quilla=.3, perfil=((0, .6), (.4, 1), (.8, .7), (1, .05)))


def alforjas(m):
    """Lo que le robó a la familia: la canasta de Caperucita, el saco de harina de los cabritos, el gorro y los lentes de la abuela."""
    az = random.Random(66)
    # canasta
    g = -102; d = polar(g); p = P_C(g, 1.255, .115); m.pieza('Canasta', p, 'Cinto'); c = p + d*.085 - Y*.205; s = np.cross(Y, d); R_ = lambda h: .092 + .030*h/.13; TR = (rgb('#d9a561'), rgb('#b57f3e'))
    for j in range(6):
        h = .13*j/5; q = lambda i, r: c + Y*(h + .013*(1 if i % 2 else -1)*0) + (s*math.cos(2*math.pi*i/18)*1.22 + d*math.sin(2*math.pi*i/18)*.90)*(r + .005*(1 if (i + j) % 2 else -1)); m.tubo([q(i, R_(h)) for i in range(19)], [.0125]*19, lambda u, k, cc, n, j=j: TR[(int(u*18) + j) % 2], n=5, tapas=(False, False))
    m.loft([ovalo(c + Y*h, s, d, 1.22*r, .90*r, n=16) for h, r in ((-.012, .075), (.0, .092), (.12, .112))], W3); aro(m, c + Y*.143, Y, 1.22*.126, .0135, TR[1], 'Pelo', n=20, n2=5, arriba=d, r2=.90*.126)
    m.tubo([c + Y*(.143 + .175*math.sin(t)) + s*math.cos(t)*.146 for t in np.linspace(0, math.pi, 13)], [.0110]*13, lambda u, k, cc, n: TR[int(u*24) % 2], n=6, arriba=d)
    M_ = [[(c + Y*(.150 + .034*math.sin(i*2.1 + j*1.3) - .075*max(0, max(abs(i - 3)/3, abs(j - 3)/3) - .70)/.30) + s*(i - 3)/3*.165 + d*(j - 3)/3*.128, Y) for i in range(7)] for j in range(7)]; tela(m, M_, .007, lambda u, v, cc, n: R1 if (int(u*6) + int(v*6)) % 2 else P0)
    m.tubo([c + Y*.13 - s*.055 + d*.01, c + Y*.215 - s*.080 + d*.02, c + Y*.245 - s*.088 + d*.022, c + Y*.280 - s*.096 + d*.025], [.030, .030, .013, .013], lambda u, k, cc, n: rgb('#2f7a4d') if u < .8 else L0, 'Metal', n=8)
    m.tubo([c + Y*.165 + s*.02, c + Y*.215 + s*.075 + d*.01, c + Y*.245 + s*.120 + d*.015], [.026, .032, .018], lambda u, k, cc, n: mz(rgb('#c98a3e'), rgb('#e9b765'), .5 + .5*n[1]), n=8)                                   # el pan
    # saco de harina
    g = 34; d = polar(g); p = P_C(g, 1.265, .095); m.pieza('Harina', p, 'Cinto'); c = p + d*.030 - Y*.105; s = np.cross(Y, d); AR, AR2 = rgb('#d8c49a'), rgb('#b49c6e')
    m.loft([ovalo(c + Y*y, s, d, a, a*.82, n=10, p=2.3, fase=.5) for y, a in ((-.082, .030), (-.070, .058), (-.030, .072), (.020, .066), (.058, .034), (.070, .024), (.086, .040), (.100, .046))], lambda u, k, cc, n: AR if k % 2 else mz(AR, AR2, .4), jit=.05); aro(m, c + Y*.066, Y, .029, .0075, R1, 'Pelo', n=10, r2=.025)
    for i in range(5): t = -.5 + i*.25; m.gema(c + d*.060 + s*t*.034 + Y*(-.004 + .016*math.cos(t*3)), d, .0085, .005, rgb('#c88a2c'), 'Pelo', n=5)
    m.tubo([c + d*.063 - Y*.050, c + d*.066 + Y*.010], [.003, .003], rgb('#c88a2c'), n=4); bola(m, c + Y*.100, (.036, .012, .030), N0, 'Nieve', n=8)
    # el gorro de dormir de la abuela, colgado atrás a la izquierda
    g = 118; d = polar(g); p = P_C(g, 1.265, .110); m.pieza('GorroC', p, 'Cinto'); gorro(m, p - Y*.02 + d*.030, uni(-Y + d*.08), d, .068)
    # los lentes, colgando del cuello con su cadenita
    c = V(-.150, 1.560, .430); r = m.pegar(['Pecho', 'Panza', 'Torso'], [V(-.150, 1.600, 1.2)], [-Z])[0]; c = (r[0] if r else c) + V(0, 0, .050); m.pieza('LentesC', c + V(.0, .245, -.010), 'Pecho'); lentes(m, c, uni(V(-.25, .10, 1)), .040)
    m.pieza('CadenaL', c + V(.0, .245, -.010), 'Pecho')
    for sg in (1, -1): Q = [c + V(sg*.070, .010, 0), c + V(sg*.075, .080, .0), c + V(sg*.052, .165, -.010), c + V(sg*.020, .245, -.030)]; [bola(m, mz(Q[i], Q[i + 1], t), .0058, O1, 'Metal', n=5, filas=(-.8, 0, .8)) for i in range(3) for t in (0, .25, .5, .75)]

def puestos(m):
    """Las mismas cosas, pero puestas: esperan escondidas y aparecen cuando se las pone."""
    az = random.Random(44); m.pieza('LentesP', h2(0, .050, .370), 'Cabeza', .002); lentes(m, h2(0, .050, .395), uni(V(0, .22, 1)), .098)
    for sg in (1, -1): m.tubo([h2(sg*.190, .055, .385), h2(sg*.235, .075, .200), h2(sg*.255, .060, .02)], [.008, .007, .006], O1, 'Metal', n=5)
    m.pieza('GorroP', h2(0, .200, .020), 'Cabeza', .002); gorro(m, h2(0, .205, .030), uni(V(.18, .86, -.42)), V(0, .5, 1), .235, 1.35)
    m.pieza('CaretaP', h2(0, .260, .180), 'Cabeza', .002); careta(m, h2(0, .330, .330), uni(V(0, .16, 1)), Y, .285, az)
    # el vellón puesto: una nube de lana que le tapa el lomo
    m.pieza('VellonP', (0, 1.800, -.050), 'Pecho', .002); P = []
    for j, (y, r, n) in enumerate(((2.02, .30, 9), (1.90, .52, 13), (1.74, .58, 14), (1.58, .56, 14))): P += [(V(math.sin(a)*r, y + az.uniform(-.03, .03), -.05 + math.cos(a)*r*.92), az.uniform(.85, 1.2)) for a in (2*math.pi*(i + .5*(j % 2))/n for i in range(n))]
    lana(m, P, az, .165); m.pieza('VellonC', (0, 1.250, -.050), 'Cadera', .002); P = []
    for j, (y, r, n) in enumerate(((1.42, .52, 13), (1.26, .50, 13), (1.10, .46, 12))): P += [(V(math.sin(a)*r, y + az.uniform(-.03, .03), -.05 + math.cos(a)*r*.92), az.uniform(.85, 1.2)) for a in (2*math.pi*(i + .5*(j % 2))/n for i in range(n))]
    lana(m, P, az, .165)
def h2(x, y, z): return hk(x, y, z)

def gorro(m, c, d, frente, r, cae=0.0):
    """Gorro de dormir rosado, con vuelo de encaje y pompón: d, hacia dónde cae la punta."""
    d = uni(d); S_, N_ = marco(d, frente); GA, GB = rgb('#f6b3c8'), rgb('#e98aa8'); Q = [(0, 1.0), (.5, 1.03), (.95, .86), (1.35, .66), (1.75, .50), (2.15, .37), (2.55, .27), (2.9, .19)]; ca = lambda t: c + (d*(t - .085*t*t*cae) + (S_*.75 - N_*.35 - Y*.55)*.115*t*t*cae)*r
    m.tubo([ca(t) for t, _ in Q], [r*k for _, k in Q], lambda u, k, cc, n: GA if (k//2) % 2 else GB, n=12, arriba=N_, jit=.03); bola(m, ca(3.12), r*.36, P0, n=8, jit=.06)
    for i in range(14): a = 2*math.pi*i/14; e = S_*math.cos(a) + N_*math.sin(a)*.80; m.mechon(c + e*r*.95 + d*r*.1, uni(e - d*.55), r*.52, r*.26, r*.06, P0, P0, arriba=d, quilla=.6, perfil=((0, .8), (.5, 1), (.85, .8), (1, .3)))
    aro(m, c + d*r*.12, d, r*1.04, r*.07, R1, 'Pelo', n=16, r2=r*.84, arriba=N_)
def lentes(m, c, n, r):
    n = uni(n); u = uni(Y - n*n[1]); s = np.cross(u, n)
    for sg in (1, -1): aro(m, c + s*sg*r*1.22, n, r, r*.14, O1, n=16, n2=5); disco(m, c + s*sg*r*1.22, n, r*.90, .0015, rgb('#cfe8f5'), 'Metal', n=12); m.gema(c + s*sg*r*1.22 + (s*-.35 + u*.40)*r + n*.003, n, r*.18, .002, H0, 'Brillo', n=5)
    m.tubo([c - s*r*.26 + u*r*.12, c + u*r*.30 + n*.004, c + s*r*.26 + u*r*.12], [r*.12]*3, O1, 'Metal', n=5)


# ------------------------------------------------------------------------------ el hacha
AGARRE = lambda W, d, n: W + d*.108 + n*.080
FILO_H = [(.40, .395), (.475, .29), (.515, .15), (.525, .0), (.505, -.15), (.455, -.30), (.365, -.440)]                # la curva del filo: (hacia adelante, a lo largo del mango)
U_CAB = 1.020
def hacha(m):
    """Mide 1,95 de punta a punta. El eje sigue al pulgar y el filo mira hacia donde apuntan los dedos."""
    d, n, s = EJES_MANO['I']; W = MUNECA*V(-1, 1, 1); g = AGARRE(W, d, n); a, fi, la = s, d, np.cross(s, d); az = random.Random(12); EJES['Hacha'] = (a, fi, la, g); m.pieza('Hacha', g, 'ManoI'); cur = lambda u: .030*math.sin((u + .75)*2.3)
    L = lambda u, f=0.0, l=0.0: g + a*u + fi*(f + cur(u) - cur(0)) + la*l; EJES['HachaL'] = L
    us = np.linspace(-.760, 1.100, 20); ra = lambda u: .0385 + .006*math.sin(u*9) + (.010 if u < -.66 else 0) + .004*gau(u, .60, .06)
    m.loft([ovalo(L(u), fi, la, ra(u)*1.12, ra(u)*.92, n=8, p=2.2, fase=.5) for u in us], lambda u, k, c, nn: (mz(W1, W0, .4) if (k + int(u*19)) % 3 else W1) if .05 < u < .30 else mz(W3, W4, .5*((k*5 + int(u*23)*3) % 4 > 1)), jit=.08)                                       # corteza; donde agarra, pelado
    for i in range(34):                                                                                                # costras de corteza
        u = az.uniform(-.70, .95)
        if abs(u) < .22 or -.58 < u < -.40: continue
        t = az.uniform(0, 2*math.pi); e = fi*math.cos(t)*1.12 + la*math.sin(t)*.92; m.mechon(L(u) + e*ra(u)*.92, uni(a*(1 if i % 2 else -1) + e*.10), az.uniform(.08, .15), .0165, .0080, W4, W3, arriba=e, quilla=.4, perfil=((0, .7), (.5, 1), (1, .15)))
    for u0, u1, c0 in ((-.185, .185, L1), (-.570, -.420, L1)):                                                         # cuero enrollado
        k = int((u1 - u0)/.036)
        for i in range(k): u = u0 + (u1 - u0)*(i + .5)/k; aro(m, L(u), uni(a + fi*.16), ra(u)*1.20, .0125, (L1, L0, L2)[i % 3], 'Pelo', n=9, n2=5, arriba=fi, r2=ra(u)*1.02)
    m.loft([ovalo(L(u), fi, la, r, r*.90, n=8, fase=.5) for u, r in ((-.780, .030), (-.770, .054), (-.715, .056), (-.700, .048))], lambda u, k, c, nn: A2 if k % 2 else A1, 'Metal'); m.gema(L(-.785), -a, .026, .050, A0, 'Metal', n=6)      # regatón
    # la rama que todavía da hojas
    p = L(.500) - fi*.030; m.tubo([p, p - fi*.055 + a*.035, p - fi*.085 + a*.085], [.0165, .0120, .0070], W3, n=5); [m.mechon(p - fi*.080 + a*.075, uni(-fi*x + a*y + la*z), .095, .026, .006, rgb('#3f8f3f'), rgb('#9bd45a'), arriba=la, dobla=-fi*.12, quilla=.4, perfil=((0, .3), (.4, 1), (.75, .7), (1, 0))) for x, y, z in ((1, .5, .3), (.2, 1, -.4), (1, -.35, -.3))]
    for i in range(4): u = .300 + .024*i; m.caja(L(u, .040), a, la, fi, (.0036, .028, .004), W0, 'Pelo', b=.3)          # cuentas: cuatro palitos cruzados
    m.caja(L(.336, .043), uni(a*1.0 + la*.55), uni(la - a*.55), fi, (.0036*1.0, .040, .004), W0, 'Pelo', b=.3)
    # trapo rojo
    for h in (-.018, .012): aro(m, L(.800 + h), uni(a + la*.1), ra(.8)*1.32, .0155, R1 if h > 0 else R2, 'Pelo', n=10, n2=5, arriba=fi, r2=ra(.8)*1.12)
    q = L(.800) - fi*.060; m.pieza('Trapo0', q, 'Hacha'); tira(m, [q - a*.20*t - fi*(.05*t) + la*.03*math.sin(t*4) for t in (0, .3, .6, 1)], -fi, [.014, .030, .036, .038], lambda u, v, c, nn: R1, grosor=.007); m.pieza('Trapo1', q, 'Hacha'); tira(m, [q - a*.145*t - fi*.10*t - la*.03*math.sin(t*4) for t in (0, .3, .6, 1)], uni(-fi + la*.3), [.014, .026, .031, .032], lambda u, v, c, nn: R2, grosor=.007); m.en('Hacha')
    # la cabeza: ojo de fierro, hoja ancha con un corazón calado, filo limado en dientes y ablandador de carne atrás
    H = lambda f, u, l=0.0: g + a*(U_CAB + u) + fi*(f + cur(U_CAB) - cur(0)) + la*l; EJES['HachaH'] = H
    m.loft([np.array([H(f, u, x*w) for u, w in ((h, .050), (h*.6, .062), (-h*.6, .062), (-h, .050))] + [H(f, u, -x*w) for u, w in ((-h, .050), (-h*.6, .062), (h*.6, .062), (h, .050))]) for f, h, x in ((-.075, .080, 1.0), (-.060, .092, 1.06), (.050, .100, 1.06), (.085, .092, .60))], lambda u, k, c, nn: A3 if abs(np.dot(nn, la)) > .5 else A2, 'Metal', jit=.05)
    LF = np.array(linea(FILO_H, n=5)); IN = [(.075, .092), (.170, .115), (.270, .195), (.340, .300), (.395, .365)], [(.355, -.405), (.285, -.290), (.215, -.170), (.140, -.108), (.075, -.092)]
    dentro = lambda p, k: (p[0] - k*1.0*.95 - 0, p[1]*(1 - k*.55)); CO = [(.245 + x*.052, -.010 + y*.052) for x, y in [(b, -a_) for a_, b in CORAZON]]; borde = IN[0] + [dentro(p, .075) for p in LF[1:-1]] + IN[1]
    for sd in (1, -1): placas.placa(m, plano(H(0, 0, 0), fi, a, la*sd), borde, [CO], du=.09, dv=.11, grosor=.020, alza=.020, col=lambda u, v, p, nn, dd: mz(A3, A2, min(1, max(0, (u - .05)/.35)))if dd > .016 else A1, mat='Metal', canto=A2, cara_interior=False, jit=.05)
    sec = []                                                                                                           # el bisel del filo y sus dientes
    for i, p in enumerate(LF): q = dentro(p, .075); z = (.0 if i % 3 else .0); sec.append(np.array([H(q[0], q[1], .020), H(p[0] - .022, p[1], .0070), H(p[0] - .010, p[1], 0), H(p[0] - .022, p[1], -.0070), H(q[0], q[1], -.020)]))
    m.loft(sec, lambda u, k, c, nn: A1 if k in (0, 3) else A0, 'Metal', jit=.04)
    K = 13; LL = [LF[int(round(j))] for j in np.linspace(0, len(LF) - 1, 4*K + 1)]; en = lambda t: V(np.interp(t, np.linspace(0, 1, len(LF)), LF[:, 0]), np.interp(t, np.linspace(0, 1, len(LF)), LF[:, 1]), 0)
    for i in range(K):
        t = (i + .5)/K; p = en(t); tg = uni(en(min(1, t + .02)) - en(max(0, t - .02))); no = V(-tg[1], tg[0], 0); no = no if no[0] > 0 else -no; w = .5*np.linalg.norm(LF[-1] - LF[0])*1.10/K; h = (.052 if i % 3 != 1 else .066); D = fi*no[0] + a*no[1]; T_ = fi*tg[0] + a*tg[1]; c = H(p[0] - .022, p[1])
        m.loft([np.array([c + T_*w*k*f + la*.0075*(1 - f*0)*z*(1 - q) + D*(.022 + h)*q for k, z in ((1, 0), (0, 1), (-1, 0), (0, -1))]) for q, f in ((0, 1.0), (.42, .92), (1.0, .04))], [A1, A0, H0], 'Metal', (True, False), jit=.03)
    for f, u in ((.150, .045), (.150, -.060)): [disco(m, H(f, u, sd*.024), la*sd, .0135, .006, O1, n=8) for sd in (1, -1)]
    f_ = lambda sd: plano(H(0, 0, 0) + la*sd*.022, fi, a, la*sd)
    for sd in (1, -1):                                                                                                 # mellas y grabado: tres patitas de lobo
        for x, y, k in ((.345, .175, 1.0), (.375, .010, 1.0), (.345, -.165, 1.0)): c = H(x, y, sd*.0215); [m.gema(c + (fi*b + a*e)*k, la*sd, r*k, .0022, A3, 'Pelo', n=6) for b, e, r in ((0, 0, .0150), (.020, .012, .0068), (.024, 0, .0070), (.020, -.012, .0068))]
    m.loft([np.array([H(-f, y, x) for x, y in ((h, h*1.05), (-h, h*1.05), (-h, -h*1.05), (h, -h*1.05))]) for f, h in ((.060, .046), (.100, .044), (.112, .060), (.175, .062), (.185, .056))], lambda u, k, c, nn: A2 if k % 2 else A3, 'Metal', jit=.05)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): c = H(-.183, j*.036, i*.034); m.loft([np.array([c + a*y*.0165 + la*x*.0155 for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]), np.array([c - fi*.030 + a*y*.002 + la*x*.002 for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])], lambda u, k, cc, nn: A0 if k % 2 else A1, 'Metal', (False, True), jit=.05)
