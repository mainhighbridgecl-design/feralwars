"""Los ojos del Angora: uno de ámbar (D, su izquierda) y uno de hielo (I, su derecha).

Rober los devolvió tres veces por lo mismo, «parecen de sapo» (28 y 29-dic-2026). Lo que hace a un sapo, y que aquí no puede volver:
  ojos grandes          ->  chicos: de ancho, un cuarto de la cara. Se veían enormes con un tercio
  globo y párpado que hacen bulto en la frente  ->  el globo va hundido, a ras de la cara; del párpado apenas se ve una orilla y encima viene el pelo
  párpado con pliegues  ->  liso, del pelo de la cara, con una sola línea oscura
  separados, hacia los lados                    ->  juntos y de frente: entre uno y otro cabe otro ojo
Cada forma es un renglón de FORMAS; ESTILO dice cuál se usa. Rober eligió la de «leon», como los del Maine Coon (30-dic-2026). Las medidas van en grados sobre el globo.
"""
import math, random
import numpy as np
from prismas import *
from raton_ladron import tela
from angora_pelo import W0, W1, W2, W3, W4, W5, W6

Y, Z = V(0, 1, 0), V(0, 0, 1); LUZ1 = V(1, 1, 1)
U0, U1, U2 = (rgb(c) for c in ('#5b4c6d', '#2b2037', '#130c1b'))
# del brillo de abajo al borde en sombra
AMBAR = ('#fff3a0', '#ffd84a', '#ffb51f', '#f58b0c', '#cf6206', '#8f3c08', '#4f1f0a')
HIELO = ('#d2fbff', '#86e9ff', '#3fc4ff', '#1896f5', '#0f66cf', '#123f93', '#121f55')
# az, el: dónde va en la cara · R: radio del globo · asoma: cuánto sale de la cara · A, U, D: medio ancho, alto hacia arriba y hacia abajo · q: 1 punta afilada, .5 elipse · incl: cuánto sube hacia la oreja
# pup: medio ancho, medio alto y punta de la pupila · linea: grueso de la línea de arriba, de abajo y largo de la punta hacia la sien · ceja: tipo · abre: cuánto baja el párpado en reposo
FORMAS = {
    'almendra': dict(az=26.5, el=4.0, R=.110, asoma=.013, A=40, U=24, D=19.5, q=.80, incl=.24, pup=(13.5, 20.5, .35), linea=(5.6, 3.0, 6.0), ceja='suave'),
    'leon':     dict(az=26.5, el=4.5, R=.112, asoma=.015, A=37, U=26, D=24, q=.42, incl=.22, pup=(13.5, 23.0, .50), linea=(5.6, 4.0, 1.5), ceja='gruesa'),
    'dulce':    dict(az=26.0, el=3.0, R=.108, asoma=.013, A=37, U=29, D=26, q=.50, incl=.12, pup=(20.0, 24.0, .08), linea=(5.2, 2.6, 3.0), ceja='alta'),
    'rasgado':  dict(az=27.0, el=4.0, R=.118, asoma=.012, A=41, U=17, D=14.5, q=.95, incl=.32, pup=(11.0, 15.5, .35), linea=(5.6, 2.8, 8.5), ceja='filosa')}
ESTILO = 'leon'; K_ = .60                                    # K_: los relieves se midieron en el globo de antes, más grande
AIRE = .0275*K_                                                 # a qué altura del globo va el párpado: debajo caben la pupila grande y los brillos
NOMBRES = [f'Ambar{k}' for k in range(7)] + [f'Hielo{k}' for k in range(7)]                          # materiales con luz propia

def materiales(m):
    for nom, L in (('Ambar', AMBAR), ('Hielo', HIELO)):
        for k, h in enumerate(L): c = rgb(h); m.material(f'{nom}{k}', tuple(c*.12), emis=tuple(float(q) for q in c), fuerza=1.0, rug=.4)

class Globo:
    """Un ojo visto en grados: x hacia la oreja, y hacia arriba."""
    def __init__(g, m, sg, p, F): g.m, g.sg, g.l, g.F = m, sg, 'D' if sg > 0 else 'I', F; g.n = uni(V(sg*F.get('nx', .37), F.get('ny', .17), 1)); g.R = F['R']; g.c = p + g.n*(F['asoma'] - g.R); g.s = uni(np.cross(Y, g.n)); g.u = np.cross(g.n, g.s); g.t = 'Ambar' if sg > 0 else 'Hielo'
    def d(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.n*math.cos(x)*math.cos(y) + g.s*math.sin(x)*math.cos(y) + g.u*math.sin(y)
    def q(g, x, y, r): return g.c + g.d(x, y)*(g.R + r*K_)
    def dp(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.s*math.sin(x) + (g.n*math.cos(y) + g.u*math.sin(y))*math.cos(x)       # para lo que gira de costado: párpados
    def cara(g, P, mat, c=LUZ1): P = np.array(P); no = np.cross(P[2] - P[0], P[-1] - P[1]) if len(P) > 3 else np.cross(P[1] - P[0], P[2] - P[0]); no = no/max(1e-12, np.linalg.norm(no)); s = 1 if no @ g.n > 0 else -1; g.m.cara(P[::s], no*s, c, mat)
def contorno(F, n=18):
    """La abertura del ojo, punto a punto, ya inclinada."""
    o = []
    for k in range(n): t = 2*math.pi*(k + .5)/n; x = math.cos(t); h = max(0.0, 1 - x*x)**F['q']; o.append((F['A']*x, (F['U'] if math.sin(t) > 0 else -F['D'])*h + F['A']*x*F['incl']))
    return np.array(o)
def dentro(C, cen, f, k):
    """Un punto del contorno (k puede caer entre dos), llevado hacia el centro."""
    n = len(C); i = int(math.floor(k)) % n; a = k - math.floor(k); return cen + (C[i]*(1 - a) + C[(i + 1) % n]*a - cen)*f

def iris(g, C, cen):
    """Anillos de facetas corridas media cara entre uno y otro, como una piedra tallada: arriba la sombra del párpado, abajo se junta la luz."""
    n = len(C); az = g.m.az; F = ((1.03, .0085, 0), (.80, .0122, .5), (.55, .0142, 0), (.27, .0150, .5)); Q = [[g.q(*dentro(C, cen, f, k + co), r) for k in range(n)] for f, r, co in F]
    def tono(i, k):
        v = dentro(C, cen, 1, k) - cen; an = math.atan2(v[1], v[0]*1.0); al = math.sin(an); la = math.cos(an); b = (3.3, 2.3, 1.8, 2.2)[i] + (2.0, 1.5, 1.0, .8)[i]*max(0, al) - (1.0, 1.4, 1.6, 1.0)[i]*max(0, -al) + .4*la*(al > 0); return g.t + str(int(min(6, max(0, round(b + az.uniform(-.6, .6))))))
    for i in range(3):
        a, b = Q[i], Q[i + 1]; co = F[i][2]
        for k in range(n):                                       # cada anillo, en triángulos que se alternan
            k2 = (k + 1) % n
            if co == 0: g.cara((a[k], a[k2], b[k]), tono(i, k + .5)); g.cara((a[k2], b[k2], b[k]), tono(i, k + 1.0))
            else: g.cara((a[k], a[k2], b[k2]), tono(i, k + 1.0)); g.cara((a[k], b[k2], b[k]), tono(i, k + .5))
    M = g.q(*cen, .0150)
    for k in range(n): g.cara((Q[3][k], Q[3][(k + 1) % n], M), g.t + '3')
def cuenta(g, x0, y0, a, b, sube, n=14, punta=.55):
    """La pupila: una cuenta negra con volumen. punta: 0 redonda, 1 rombo."""
    E = np.array([(x0 + math.copysign(abs(math.cos(t))**(1 + punta), math.cos(t))*a, y0 + math.sin(t)*b) for t in (2*math.pi*(k + .5)/n for k in range(n))]); ce = np.array((x0, y0)); F = ((1, .0156), (.80, .0186), (.46, .0206)); Q = [[g.q(*(ce + (p - ce)*f), r + sube) for p in E] for f, r in F]; M = g.q(x0, y0, .0212 + sube)
    for i in range(3):
        for k in range(n):
            k2 = (k + 1) % n; P = np.array((Q[i][k], Q[i][k2], Q[i + 1][k2], Q[i + 1][k]) if i < 2 else (Q[2][k], Q[2][k2], M)); no = np.cross(P[1] - P[0], P[2] - P[0]); no /= max(1e-12, np.linalg.norm(no)); no = no if no @ g.n > 0 else -no; g.cara(P, 'Pelo', mz(U2, U0, max(0, min(1, .02 + .8*(no @ g.u))))*g.m.az.uniform(.9, 1.1))
def gema(g, x, y, a, b, r, n, gira=0.0):
    """Un brillo: cae del mismo lado en los dos ojos."""
    t0 = math.radians(gira); E = [((x + math.cos(t)*a*math.cos(t0) - math.sin(t)*b*math.sin(t0))*g.sg, y + math.cos(t)*a*math.sin(t0) + math.sin(t)*b*math.cos(t0)) for t in (2*math.pi*(k + .5)/n for k in range(n))]; M = g.q(x*g.sg, y, r + .0014); Q = [g.q(*p, r) for p in E]
    for k in range(n): g.cara((Q[k], Q[(k + 1) % n], M), 'Brillo')

def reborde(g, C, cen):
    """La línea oscura que lo rodea: gruesa arriba, fina abajo, y hacia la sien se va en punta."""
    F = g.F; a1, a2, ala = F['linea']; n = len(C); u = np.array([uni(np.append(p - cen, 0))[:2] for p in C]); al = C[:, 1] - C[:, 0]*F['incl']; W = np.array([a2 + (a1 - a2)*(a > 0) + ala*max(0, (p[0]/F['A'] - .74)/.26)**1.6 + 1.2*max(0, (-p[0]/F['A'] - .80)/.20) for p, a in zip(C, al)]); u = np.array([uni(np.append(q + ((.35, .25) if p[0] > .88*F['A'] else (0, 0)), 0))[:2] for q, p in zip(u, C)])
    aro = lambda k, r: np.array([g.q(*(p + d*w*k), r) for p, d, w in zip(C, u, W)]); g.m.loft([aro(1.35, -.030), aro(.95, .0020), aro(.38, .0140), aro(0, .0125), aro(-.24, .0070)], lambda uu, k, c, no: mz(U1, U0, .20 + .5*max(0, no[1])) if uu < .5 else U2, 'Pelo', (False, False), .05, 0.0)

def pelo(n, k=0.0): return mz(W0, W3, min(1, max(0, .34 - .62*n[1] - .10*n[2] + k)))
def tapa_(n): return mz(W3, W4, min(1, max(0, .30 + .62*n[1])))                                       # el pelo del párpado, en la sombra de la ceja: si va blanco, parece un huevo
def visera(g, filas, col, grueso=.006, gap=0.0):
    """Un párpado: filas = [(grados de alto, cuánto del radio, curva, inclinación)] desde el filo hacia atrás."""
    k2 = lambda x: float(np.interp(abs(x), (0, 40, 50, 60), (1, 1, .955, .80))); xs = np.linspace(-60, 60, 19); tela(g.m, [[(lambda d: (g.c + d*(g.R + AIRE + gap)*k*k2(x), d))(g.dp(x, e - cu*x*x + x*inc)) for x in xs] for e, k, cu, inc in filas], grueso, col, 'Pelo', jit=.035)

def ojo_vivo(m, sg):
    import angora as A
    F = FORMAS[ESTILO]; p, _ = A.en_cara(m, sg*F['az'], F['el']); g = Globo(m, sg, p, F); l = g.l; A.EJE_OJO[l] = (g.c, g.n, g.s, g.u, g.R); C = contorno(F); cen = np.array((-.5, (F['U'] - F['D'])*.5)); a, b, pu = F['pup']; U, D_, inc = F['U'], F['D'], F['incl']
    m.pieza('Ojo' + l, g.c, 'Cabeza'); reborde(g, C, cen); iris(g, C, cen); k = min(1.0, (U + D_)/46); gema(g, 8.5*k, 9.5*k, 7.0*k, 8.0*k, .0236, 7, -20); gema(g, -9.0*k, -8.5*k, 3.4*k, 3.8*k, .0230, 6, 10)
    y0 = (U - D_)*.42; m.pieza('Pupila' + l, g.c, 'Cabeza'); cuenta(g, -1.5, y0, a, b, 0, 14, pu)
    m.pieza('PupilaG' + l, g.q(-1.5, y0, .0165), 'Pupila' + l, .002); cuenta(g, -1.5, y0, min(24, a*1.7), min(b*1.08, (U + D_)*.5), .0012, 14, .06)
    # el de arriba: una orilla lisa del pelo de la cara con su línea oscura; lo demás queda debajo de la frente
    cu = lambda e: (U*.92)/(F['A']**2)*(1.0 if e < 12 else .72 if e < 25 else .4); m.pieza('Parpado' + l, g.c, 'Cabeza'); visera(g, [(U + e, k, cu(e), inc*(1 - min(1, e/70))) for e, k in ((1.5, 1.000), (4.5, 1.012), (9.0, 1.010), (16.0, 1.004), (26.0, 1.0), (38.0, 1.0), (50.0, .995), (60.0, .975), (70.0, .92), (82.0, .83))], lambda uu, v, cc, no: mz(U1, U0, .15*max(0, no[1])) if uu < .15 else tapa_(no))
    m.pieza('ParpadoB' + l, g.c, 'Cabeza'); visera(g, [(-D_ - e, k, -(D_*.90)/(F['A']**2), inc) for e, k in ((4.0, 1.000), (7.0, 1.008), (12.0, 1.002), (22.0, .982), (36.0, .94), (52.0, .87), (66.0, .78))], lambda uu, v, cc, no: U1 if uu < .15 else mz(W2, W3, .7), .005)
    for nom, s in (('Feliz', 1), ('Sereno', -1)):                                                                                    # cerrados: de contento (^ ^) y serenos, como quien reza
        L = [(x*F['A']/37, y*.80) for x, y in (((-37, -13), (-27, -2), (-14, 7), (0, 10.5), (14, 8), (27, 0), (38, -11)) if s > 0 else ((-37, 6), (-27, -4), (-14, -11), (0, -13.5), (14, -12), (27, -6), (39, 4)))]
        m.pieza(nom + l, g.c, 'Cabeza', .002); K2 = contorno(F, 22); A_ = [np.array([g.q(*(q*f), r) for q in K2]) for f, r in ((1.34, -.012), (1.10, .0065), (.78, .0095), (.42, .0110), (.12, .0112))]          # un parche de pelo a ras de la cara: sin globo ni párpado debajo, no hace bulto
        m.loft(A_, lambda uu, k, ce, no: tapa_(no), 'Pelo', (False, True), .03, 0.0); q = [g.c + g.dp(x, y + x*inc*.7)*(g.R + .0112*K_ + .0055) for x, y in linea(L, n=3)]; K = len(q); m.tubo(q, [.0050 + .0085*math.sin(math.pi*(i + .6)/K) for i in range(K)], U2, 'Pelo', n=6, jit=0)
    return g

def linea(L, n=5):
    from placas import linea as f
    return f(L, n=n)
def cierra(): F = FORMAS[ESTILO]; return F['U'] + F['D'] + 4                                      # cuántos grados baja el párpado para cerrar
def suave_(x): x = min(1.0, max(0.0, x)); return x*x*(3 - 2*x)
def saca_parpado(pa, tapado=0.0):
    """Cuánto sale el párpado de debajo de la frente, según lo cerrado que está: abierto del todo no se ve, y por eso no hace bulto; cerrado del todo se aplana. tapado: el ojo cerrado de contento o de rezo, que va sin párpado."""
    return (1 - .30*(1 - suave_((pa - .085)/.12)) - .075*suave_((pa - .45)/.45))*(1 - .34*tapado)
def hunde_ojo(pa, tapado=0.0):
    """El ojo se mete un poco para adentro cuando lo tapan: así el párpado cerrado queda a ras."""
    return (1 - .115*suave_((pa - .40)/.45))*(1 - .30*tapado)
def saca_abajo(b, tapado=0.0):
    """Lo mismo para el de abajo: si no, en reposo se veía una segunda línea debajo del ojo."""
    return (1 - .30*(1 - suave_(b/.18)))*(1 - .30*tapado)
SIN_SOMBRA = tuple(n + l for n in ('Parpado', 'ParpadoB', 'Feliz', 'Sereno') for l in 'DI')                    # la sombra se calcula en reposo, cuando están guardados: saldrían grises al bajar
SUBE_ABAJO = 15                                                 # grados que sube el párpado de abajo cuando sonríe
# las cejas, pegadas a la frente: (az, el) de dónde nace cada guedeja, largo, ancho, y cuánto apunta hacia arriba (1) o hacia la sien (0)
CEJAS = {
    'suave':  ((12, 19, .175, .040, .40), (22, 26, .150, .034, .10), (13, 26, .100, .028, .78)),
    'gruesa': ((10, 15, .190, .052, .36), (20, 23, .180, .046, .04), (13, 23, .115, .036, .66), (33, 25, .125, .030, -.24)),
    'alta':   ((16, 27, .120, .032, .40), (25, 32, .100, .025, .06)),
    'filosa': ((10, 14, .195, .038, .50), (22, 24, .165, .030, .26), (13, 21, .105, .028, .84))}
def montura(m):
    """La cara alrededor de cada ojo: una ladera suave desde la línea oscura hasta el cráneo, del mismo color que la frente. El ojo queda engarzado y no puesto encima, que es lo que hace a un sapo."""
    import angora as A
    F = FORMAS[ESTILO]; n = 26; C = contorno(F, n); FA = (1.06, 1.22, 1.42, 1.68, 2.0, 2.4)
    for sg, l in ((1, 'D'), (-1, 'I')):
        c, n_, s, u, R = A.EJE_OJO[l]; g = Globo(m, sg, c + n_*(R - F['asoma']), F); A_ = []
        for i, f in enumerate(FA):
            f_ = []
            for q in C: x, y = q*f; x = max(-75, min(75, x)); y = max(-62, min(70, y)); f_.append(g.d(x, y))
            H = m.pegar(['Cabeza'], [g.c + d*.6 for d in f_], [-d for d in f_]); k = i/(len(FA) - 1); k = k*k*(3 - 2*k); an = []
            for d, h in zip(f_, H): rs = float((h[0] - g.c) @ d) if h[0] is not None else R; an.append(g.c + d*(mz(R + .0015, rs - .006, k) if rs < R else max(R + .0015, rs*k + (1 - k)*min(rs, R + .004)) - .006*k))
            A_.append(np.array(an))
        m.en('Cabeza'); m.loft(A_, lambda uu, k, ce, no: mz(mz(W4, mz(W5, W6, .55), max(0, min(1, no[1]*1.6 + .1))), A.color_cabeza(uu, k, ce, no), min(1, max(0, uu*1.5 - .22))), 'Pelo', (False, False), .04, .004)
def ceja(m, sg):
    """Cejas de plata, cortas y con punta: en un gato blanco son las que dicen qué siente. Giran alrededor del ojo."""
    import angora as A
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = A.EJE_OJO[l]; S = s*sg; m.pieza('Ceja' + l, c, 'Cabeza'); L_ = CEJAS[FORMAS[ESTILO]['ceja']]
    for i, (az, el, L, w, sube) in enumerate(L_): p, no = A.en_cara(m, sg*az, el); d = S*math.cos(sube) + u*math.sin(sube); d = uni(d - no*(d @ no)); m.en('Ceja' + l); m.mechon(p + no*(.026 - .003*i) - d*.026, uni(d + no*.20), L, w, w*.72, mz(W6, W5, .45 + .2*i), mz(W5, W3, .55), arriba=no, dobla=-no*.32 - u*.16, quilla=.5, perfil=((0, .06), (.10, .62), (.28, 1), (.60, .70), (1, 0)), jit_p=.02)
def marco(m):
    """El pelo corto que nace alrededor de cada ojo y corre hacia afuera: la frente deja de verse pelada."""
    import angora as A
    az = random.Random(41); F = FORMAS[ESTILO]; C = contorno(F, 40); m.en('Cabeza')
    def mata(o, d0, hacia, L, w, g_, a, b, abre, atras=.022):
        q = m.pegar(['Cabeza'], [o], [d0])[0]
        if q[0] is None: return
        p, n = q; d = uni(hacia - n*(hacia @ n)); la = np.cross(n, d); m.mechon(p - n*.003 - d*atras, uni(d + n*abre + la*az.uniform(-.18, .18)), L*az.uniform(.84, 1.20), w, g_, a, b, arriba=n, dobla=-n*.16, quilla=.4, perfil=((0, .52), (.22, 1), (.50, .80), (.78, .40), (1, 0)), jit_p=.05)
    for sg, l in ((1, 'D'), (-1, 'I')):
        c, n, s, u, R = A.EJE_OJO[l]; g = Globo(m, sg, c + n*(R - F['asoma']), F)
        for k_, n_, L, w, col, at in ((1.44, 12, .100, .030, (W4, W2), .004), (2.15, 11, .135, .038, (W3, W0), .022)):
            for i in range(n_):
                a = 2*math.pi*(i + .5*(n_ % 2) + az.uniform(-.12, .12))/n_; q = C[int(a/(2*math.pi)*40) % 40]*k_; x, y = q
                if x < -F['A']*.72 or (y < -F['D']*.95 and x < F['A']*.55) or y < -F['D']*1.9: continue                              # ni sobre la nariz ni sobre el hocico
                d = g.d(x, y); R_ = g.s*sg*math.cos(a) + g.u*math.sin(a); hacia = R_*.75 + Y*(.45 if y > 0 else -.10) - V(0, 0, .55); mata(g.c + d*.5, -d, hacia, L, w, .017, *(col if i % 3 else (W4, W1)), .17, at)
    for el, xs in ((25, (-6, 6)), (37, (-12, 0, 12)), (50, (-22, -8, 8, 22))):                                    # el entrecejo
        for a in xs: p, n = A.en_cara(m, a, el); mata(p + n*.2, -n, Y*.8 - V(0, 0, .6) + V(a*.014, 0, 0), .125, .038, .018, W3, W1, .17)
    for a, el, L, x in ((-20, 56, .130, -.95), (-9, 60, .165, -.80), (3, 58, .180, -.62), (14, 61, .170, -.40), (24, 56, .130, -.10), (-3, 50, .120, -.55), (9, 51, .115, -.25)): p, n = A.en_cara(m, a, el); m.mechon(p - n*.010, uni(V(x, 1, .10)), L, .040, .022, W3, W0, arriba=uni(n + Z*.6), dobla=V(-.22, -.04, -.16), quilla=.4, perfil=((0, .50), (.22, 1), (.55, .78), (1, 0)), jit_p=.05)          # donde nace el jopo: van para el mismo lado que él
