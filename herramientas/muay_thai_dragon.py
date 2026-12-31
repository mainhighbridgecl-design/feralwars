"""El dragón de la ulti: uno solo de forma, hecho de fuego para el Tigre y de electricidad para la Pantera.

Es un dragón largo, de cuerpo de serpiente, con la cresta en llamas de los techos de los templos tailandeses, cuernos con ramas, melena, barbas largas, escamas en punta y cuatro garras.
Está modelado derecho, mirando a +z y con el cuerpo hacia -z, y después se dobla sobre un camino: por eso puede salir en espiral de las palmas.

    D = Dragon(); T = D.dobla(camino, cabeza, t)          triángulos en el mundo; cabeza = cuántos bloques lleva recorridos la punta
    L.de_colores(D.pinta(T, 'fuego', t, ojo))              con sus colores, listo para pantera_luz
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
V = lambda *a: np.array(a, float); TAU = 2*math.pi
lim = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
uni = lambda v: np.asarray(v, float)/max(1e-9, float(np.linalg.norm(v)))
def cur(C, x): return np.interp(x, [c[0] for c in C], [c[1] for c in C])
LARGO = 11.6          # del cuello a la punta de la cola
GROSOR = [[-.6, .24], [0, .26], [.6, .28], [1.6, .325], [3.4, .355], [5.8, .335], [7.8, .26], [9.6, .155], [10.9, .065], [LARGO, .012]]
# clases de cara: qué tan caliente es cada parte
ESCAMA, NUCLEO, PANZA, CRESTA, CUERNO, OJO, DIENTE, BOCA, MELENA, BIGOTE, GARRA, CARA = range(12)
CALOR_F = {ESCAMA: .10, NUCLEO: .72, PANZA: .40, CRESTA: .5, CUERNO: .24, OJO: 1.25, DIENTE: 1.10, BOCA: .40, MELENA: .5, BIGOTE: .62, GARRA: .95, CARA: .16}
CALOR_R = {ESCAMA: .10, NUCLEO: .74, PANZA: .38, CRESTA: .5, CUERNO: .26, OJO: 1.28, DIENTE: 1.05, BOCA: .33, MELENA: .5, BIGOTE: .72, GARRA: .92, CARA: .16}

class Dragon:
    u_ = 0.0          # 0 en la raíz de una hoja, 1 en la punta
    def __init__(s, sem=3, fino=1.0):
        """fino: 1 para láminas y video; menos para el celular."""
        s.az = np.random.default_rng(sem); s.fino = fino; s.T, s.K, s.H, s.F, s.Q, s.U = [], [], [], [], [], []          # triángulos, clase, calor extra, cuánto ondea cada esquina, pieza (0 cabeza, 1 mandíbula, 2 cuerpo)
        s.pz = 2; s._cuerpo(); s._patas(); s.pz = 0; s._cabeza(); s.pz = 1; s._mandibula(); s.T, s.K, s.H, s.F, s.Q, s.U = np.array(s.T, float), np.array(s.K), np.array(s.H, float), np.array(s.F, float), np.array(s.Q), np.array(s.U, float); s.fase = s.az.uniform(0, TAU, len(s.T)); s.ang = np.arctan2(s.T[:, :, 1].mean(1), s.T[:, :, 0].mean(1)); s.zm = s.T[:, :, 2].mean(1)
    # -------------------------------------------------------------- ladrillos
    def tri(s, a, b, c, k, h=0.0, f=(0, 0, 0)): s.T.append((a, b, c)); s.K.append(k); s.H.append(h); s.F.append(f); s.Q.append(s.pz); s.U.append(s.u_)
    def cuad(s, a, b, c, d, k, h=0.0, f=(0, 0, 0, 0)): s.tri(a, b, c, k, h, (f[0], f[1], f[2])); s.tri(a, c, d, k, h, (f[0], f[2], f[3]))
    def funda(s, A, k, h=None, jit=0.0, cierra=(False, False)):
        """Une anillos de igual cantidad de puntos."""
        A = [np.asarray(a, float) for a in A]; n = len(A[0])
        for i in range(len(A) - 1):
            for j in range(n):
                q = (j + 1) % n; hh = (h(i, j) if h else 0.0) + s.az.uniform(-jit, jit)
                if (i + j) % 2: s.tri(A[i][j], A[i][q], A[i + 1][q], k, hh); s.tri(A[i][j], A[i + 1][q], A[i + 1][j], k, hh + s.az.uniform(-jit, jit))
                else: s.tri(A[i][j], A[i][q], A[i + 1][j], k, hh); s.tri(A[i][q], A[i + 1][q], A[i + 1][j], k, hh + s.az.uniform(-jit, jit))
        for e, a in zip(cierra, (A[0], A[-1])):
            if e: c = a.mean(0); [s.tri(a[j], a[(j + 1) % n], c, k, h(0, j) if h else 0.0) for j in range(n)]
    def pua(s, p, d, L, w, g, arriba, dobla=(0, 0, 0), k=CRESTA, tramos=4, h0=.25, h1=-.25, flex=0.0, perfil=None, ese=0.0):
        """Una hoja con filo: raíz ancha, punta fina, curvada. ese: la doble curva de las llamas de los templos."""
        p, d = np.asarray(p, float), uni(d); b = uni(np.cross(d, arriba)); u = uni(np.cross(b, d)); dobla = np.asarray(dobla, float); PF = perfil or [[0, .70], [.18, 1], [.55, .66], [1, .0]]; A = []
        for i in range(tramos + 1):
            x = i/tramos; c = p + d*L*x + dobla*x*x*L + u*math.sin(x*TAU*.80)*ese*L; r = float(cur(PF, x)); A.append((c + u*w*r, c + b*g*r, c - u*w*r, c - b*g*r, x))
        for i in range(tramos):
            for j in range(4):
                q = (j + 1) % 4; a, b_ = A[i], A[i + 1]; x0, x1 = a[4], b_[4]; s.u_ = (x0 + x1)/2; hh = (.05 if j in (0, 3) else -.05) + (h0 + (h1 - h0)*(x0 + x1)/2 if k in (DIENTE, GARRA, CARA) else 0); f0, f1 = flex*x0*x0*L, flex*x1*x1*L
                if i == tramos - 1: s.tri(a[j], a[q], b_[j], k, hh, (f0, f0, f1))
                else: s.cuad(a[j], a[q], b_[q], b_[j], k, hh, (f0, f0, f1, f1))
        s.u_ = 0.0
    def cordon(s, P, R, k, n=5, h0=0.0, h1=0.0, flex=0.0):
        """Un tubo por una línea de puntos (bigotes, dedos, patas)."""
        P = np.asarray(P, float); m = len(P); A = []; d = np.gradient(P, axis=0); u = V(0, 1, .13); dist = np.concatenate([[0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))])
        for i in range(m): t = uni(d[i]); b = uni(np.cross(t, u)); v = np.cross(b, t); A.append([P[i] + (b*math.cos(TAU*j/n) + v*math.sin(TAU*j/n))*R[i] for j in range(n)])
        for i in range(m - 1):
            hh = h0 + (h1 - h0)*i/(m - 1); f0, f1 = flex*(dist[i]/dist[-1])**1.5, flex*(dist[i + 1]/dist[-1])**1.5
            for j in range(n): q = (j + 1) % n; s.cuad(A[i][j], A[i][q], A[i + 1][q], A[i + 1][j], k, hh, (f0, f0, f1, f1))
    # -------------------------------------------------------------- cuerpo
    def _cuerpo(s):
        fi = s.fino; n = 14 if fi >= 1 else 8; paso = .20/fi; zs = np.arange(-.35, LARGO + 1e-6, paso)
        s.funda([[(math.sin(TAU*j/n)*cur(GROSOR, z)*.93, math.cos(TAU*j/n)*cur(GROSOR, z)*.93, -z) for j in range(n)] for z in zs], NUCLEO, lambda i, j: .10*(j % 2))
        # escamas: una corrida sí y otra no, montadas como tejas, con el filo levantado hacia la cola
        dz = .165/fi; i = 0; z = -.15
        while z < LARGO - .5:
            r = float(cur(GROSOR, z)); m = max(4, int(round((13 if fi >= 1 else 8)*min(1, .45 + r*1.45)))); gr = math.radians(262); da = gr/m
            for j in range(m + (i % 2)):
                a = -gr/2 + (j + (.0 if i % 2 else .5))*da
                if abs(a) > gr/2 + .01: continue
                hw = da*.60; l = dz*2.05*(.72 + .75*r); alto = .035 + .12*r*(.75 + .5*math.cos(a)); f = lambda aa, zz, hh: ((math.sin(aa)*(cur(GROSOR, zz) + hh)), (math.cos(aa)*(cur(GROSOR, zz) + hh)), -zz)
                A, B, C, D_, E = f(a, z - l*.10, .004), f(a - hw, z + l*.36, .012), f(a, z + l, alto), f(a + hw, z + l*.36, .012), f(a, z + l*.40, alto*.92); v = s.az.uniform(-.07, .07)
                s.tri(A, B, E, ESCAMA, -.05 + v); s.tri(B, C, E, ESCAMA, .16 + v); s.tri(C, D_, E, ESCAMA, .16 + v); s.tri(D_, A, E, ESCAMA, -.05 + v); s.tri(B, D_, C, ESCAMA, .42)          # el revés, encendido
            z += dz*(.72 + .75*r)*.98; i += 1
        # panza: placas anchas
        z = -.1
        while z < LARGO - 1.0:
            r = float(cur(GROSOR, z)); l = .13 + .32*r; q = 5; gr = math.radians(96); f = lambda u, zz, hh: ((math.sin(math.pi + u)*(cur(GROSOR, zz) + hh)), (math.cos(math.pi + u)*(cur(GROSOR, zz) + hh)), -zz); v = s.az.uniform(-.05, .05)
            for j in range(q): a0, a1 = -gr/2 + gr*j/q, -gr/2 + gr*(j + 1)/q; c = 1 - abs((j + .5)/q*2 - 1); s.cuad(f(a0, z, .005), f(a1, z, .005), f(a1, z + l, .030 + .03*r), f(a0, z + l, .030 + .03*r), PANZA, v + .12*c); s.cuad(f(a0, z + l, .030 + .03*r), f(a1, z + l, .030 + .03*r), f(a1, z + l, .0), f(a0, z + l, .0), PANZA, .3)
            z += l*.92
        # cresta: llamas de templo a lo largo del lomo
        z = .30; i = 0
        while z < LARGO - .35:
            r = float(cur(GROSOR, z)); H = float(cur([[.3, .62], [1.2, .50], [3, .46], [6, .40], [8.4, .34], [LARGO, .24]], z))*(1.0 if i % 2 == 0 else .70); s.pua((0, r*.80, -z), (0, .80, -.75), H, .10 + .09*r, .030 + .02*r, (0, .4, 1), (0, .10, -.42), CRESTA, 5, .20, .42, .22, ese=.05); z += (.150 + .10*r)/min(1, fi*1.1); i += 1
        # la cola termina en una llama grande
        for a, L, w in ((0, 1.15, .17), (.62, .80, .12), (-.62, .80, .12), (1.15, .52, .09), (-1.15, .52, .09)): s.pua((0, 0, -LARGO + .22), (0, math.sin(a), -math.cos(a)), L, w, .035, (0, math.cos(a), math.sin(a)), (0, .22*math.cos(a), 0), CRESTA, 6, .25, .50, .55, ese=.07)
    # -------------------------------------------------------------- patas
    def _forro(s, P, R, m=6, paso=.105, h=.0):
        """Escamas montadas sobre un brazo o una pierna."""
        P = np.asarray(P, float); d = np.linalg.norm(P[1:] - P[:-1], axis=1); D_ = np.concatenate([[0], np.cumsum(d)]); en = lambda x: np.array([np.interp(x, D_, P[:, i]) for i in range(3)]); r_ = lambda x: float(np.interp(x, D_, R)); x, i = .03, 0
        while x < D_[-1] - paso*.6:
            t = uni(en(min(D_[-1], x + .05)) - en(max(0, x - .05))); b = uni(np.cross(t, (0, 1, .13))); v = np.cross(b, t); L = paso*1.9
            for j in range(m):
                a = TAU*(j + .5*(i % 2))/m; w = TAU/m*.62; f = lambda aa, y, k: en(min(D_[-1], y)) + (b*math.cos(aa) + v*math.sin(aa))*(r_(y) + k); A, B, C, D2, E = f(a, x - .02, .0), f(a - w, x + L*.36, .006), f(a, x + L, .050), f(a + w, x + L*.36, .006), f(a, x + L*.42, .046); q = s.az.uniform(-.06, .06) + h
                s.tri(A, B, E, ESCAMA, -.04 + q); s.tri(B, C, E, ESCAMA, .16 + q); s.tri(C, D2, E, ESCAMA, .16 + q); s.tri(D2, A, E, ESCAMA, -.04 + q); s.tri(B, D2, C, ESCAMA, .42)
            x += paso; i += 1
    def _patas(s):
        for z0, adel in ((2.15, 1), (6.6, -1)):
            r = float(cur(GROSOR, z0))
            for l in (1, -1):
                P0 = V(l*r*.72, -.10, -z0); P1 = P0 + (V(l*.44, -.16, -.30) if adel > 0 else V(l*.40, -.12, .26)); P2 = P1 + (V(l*.10, -.42, .46) if adel > 0 else V(l*.12, -.36, -.52)); P3 = P2 + (V(-l*.02, -.10, .22) if adel > 0 else V(0, -.16, -.20))
                a_, b_ = [P0, (P0 + P1)/2 + V(l*.03, .05, 0), P1], [P1, P1*.62 + P2*.38 + V(l*.03, 0, 0), P2, P3]; s.cordon(a_, [.19, .18, .115], NUCLEO, 7, -.05, .0); s.cordon(b_, [.115, .130, .075, .085], NUCLEO, 7, .0, .10); s._forro(a_, [.20, .19, .125], 7 if s.fino >= 1 else 5, .115/s.fino); s._forro(b_, [.125, .140, .085, .095], 6 if s.fino >= 1 else 4, .100/s.fino, .05)
                for q in range(3): s.pua(P1 + V(0, .02, 0), V(l*.35, .30 - .25*q, -.9), .46 - .08*q, .08, .025, (0, 1, 0), (0, .15, 0), CRESTA, 4, .2, .4, .30)          # llamas del codo
                d = uni(P3 - P2) if adel > 0 else V(0, -.55, -.35)
                for q in range(4):          # cuatro dedos abiertos, y uno atrás
                    a = math.radians(-48 + 32*q); f = uni(V(math.sin(a)*.95, -.28, math.cos(a)*.9) if adel > 0 else V(math.sin(a)*.9, -.75, -.10 - .45*math.cos(a))); k = P3 + f*.17 + V(0, .05, 0); s.cordon([P3, k, k + f*.12 + V(0, -.05, 0)], [.055, .058, .045], ESCAMA, 5, .15, .35); s.pua(k + f*.10 + V(0, -.03, 0), f + V(0, -.25, 0), .27, .045, .028, (0, 1, 0), (0, -.45, 0), GARRA, 4, 0, .2)
                s.pua(P3 + V(0, .02, 0), V(0, -.35, -1 if adel > 0 else 1), .24, .045, .028, (0, 1, 0), (0, -.4, 0), GARRA, 4, 0, .2)
    # -------------------------------------------------------------- cabeza
    @staticmethod
    def _aro(z, w, a, b, n=12, p=2.4):
        """Corte de la cabeza: medio ancho w, techo a, piso b."""
        o = []; c, h = (a + b)/2, (a - b)/2
        for j in range(n): q = TAU*(j + .5)/n; x, y = math.sin(q), math.cos(q); o.append((math.copysign(abs(x)**(2/p), x)*w, c + math.copysign(abs(y)**(2/p), y)*h, z))
        return o
    def _cabeza(s):
        A = [(-.42, .27, .27, -.27), (-.22, .33, .33, -.21), (.00, .375, .375, -.13), (.16, .33, .37, -.075), (.31, .245, .262, -.050), (.46, .200, .180, -.045), (.62, .178, .150, -.052), (.78, .190, .185, -.072), (.92, .212, .262, -.105), (1.03, .190, .250, -.165), (1.11, .095, .140, -.225)]
        s.funda([s._aro(*a, 12, 1.75 if 4 <= i <= 9 else 2.3) for i, a in enumerate(A)], CARA, lambda i, j: (.12 if j in (0, 11) else 0) + (.30 if j in (5, 6) else 0), .06, (False, True))
        s.funda([s._aro(z, w*.80, b + .018, b - .022, 8) for z, w, a, b in A[2:-1]], BOCA, lambda i, j: .15)          # paladar encendido
        for l in (1, -1):
            # ojo: una almendra encendida bajo una ceja pesada
            c = V(l*.262, .165, .285); f = uni(V(l*.80, .12, .58)); b = uni(np.cross((0, 1, 0), f)); u = np.cross(f, b); O = [c + b*x*l + u*y + f*(.012 + z) for x, y, z in ((-.150, -.022, 0), (-.04, .050, .024), (.095, .082, .012), (.155, .050, -.010), (.065, -.040, .020), (-.065, -.050, .018))]; m = c + f*.055 + b*.015*l
            for q in range(6): s.tri(O[q], O[(q + 1) % 6], m, OJO, .1)
            s.pua(V(l*.120, .215, .50), V(l*.42, .235, -.90), .66, .080, .075, (0, 1, 0), (l*.10, .20, 0), CARA, 5, .05, .25, 0, [[0, .35], [.3, 1], [.62, .85], [1, .05]])          # ceja
            s.pua(V(l*.190, .055, .56), V(l*.34, -.06, -.92), .62, .050, .050, (0, 1, 0), (l*.05, .06, 0), CARA, 4, .15, .30, 0, [[0, .3], [.4, 1], [1, .1]])          # pómulo
            s.pua(V(l*.120, .205, .98), V(l*.50, .55, -.62), .34, .070, .070, (0, 1, 0), (l*.1, .35, 0), CARA, 4, .30, .05, 0, [[0, .55], [.3, 1], [.7, .7], [1, .05]]); s.tri(V(l*.080, .150, 1.075), V(l*.165, .135, 1.010), V(l*.120, .215, 1.020), OJO, -.15)          # nariz, con el fuego adentro
            # cuerno grande con dos ramas
            P = [V(l*.18, .30, .04), V(l*.32, .62, -.16), V(l*.50, .90, -.48), V(l*.66, 1.08, -.94), V(l*.70, 1.34, -1.42), V(l*.62, 1.72, -1.74)]; s.cordon(P, [.125, .108, .090, .068, .042, .005], CUERNO, 7, -.12, .70); s.cordon([P[1], P[1] + V(l*.10, .30, .10), P[1] + V(l*.12, .62, .06)], [.072, .050, .005], CUERNO, 5, .0, .65); s.cordon([P[2], P[2] + V(l*.24, .14, -.02), P[2] + V(l*.46, .44, -.14)], [.064, .046, .005], CUERNO, 5, .05, .65); s.cordon([P[3], P[3] + V(l*.16, .06, -.24), P[3] + V(l*.36, .22, -.50)], [.050, .036, .004], CUERNO, 5, .15, .65)
            s.cordon([V(l*.33, .10, -.05), V(l*.50, .13, -.28), V(l*.60, .22, -.60)], [.062, .046, .004], CUERNO, 5, 0, .5)          # cuerno chico
            # aletas de la mejilla
            for q in range(5): a = math.radians(38 - 27*q); s.pua(V(l*(.34 - .015*q), .10 - .075*q, -.04 - .02*q), V(l*.66, math.sin(a)*.72, -.78), .62 - .055*abs(q - 1), .080, .022, (0, math.cos(a), math.sin(a)*.4), (l*-.10, .05, -.25), MELENA, 5, .05, .45, .20, ese=.05)
            # bigotes largos
            x = np.linspace(0, 1, 22 if s.fino >= 1 else 12); P = np.stack([l*(.17 + .80*np.sin(x*1.9)), .05 - .26*np.sin(x*3.1) + .80*x**2.2, 1.02 + .10*np.sin(x*6)*(1 - x) - 2.75*x**1.25], 1); s.cordon(P, .030*(1 - x)**.7 + .007, BIGOTE, 5, 0, .2, .55)
            # dientes de arriba
            s.pua(V(l*.150, -.130, .955), V(l*.12, -1, .22), .36, .050, .040, (0, 0, 1), (0, 0, -.34), DIENTE, 4, 0, .1); s.pua(V(l*.185, -.070, .66), V(l*.12, -1, .05), .18, .034, .028, (0, 0, 1), (0, 0, -.2), DIENTE, 3, 0, .1)
            for z, L in ((.84, .09), (.76, .08), (.56, .10), (.47, .085), (.38, .075), (.29, .065)): s.pua(V(l*float(np.interp(z, [.3, .5, .86], [.235, .192, .190])), -.062, z), V(l*.08, -1, 0), L, .026, .020, (0, 0, 1), (0, 0, 0), DIENTE, 2, 0, .1)
            s.pua(V(l*.055, -.200, 1.070), V(0, -1, .1), .09, .024, .018, (0, 0, 1), (0, 0, 0), DIENTE, 2, 0, .1)
        # cresta de la frente: cinco llamas que suben hacia atrás
        for z, H, w, a in ((.33, .36, .070, 1.12), (.20, .52, .092, 1.02), (.03, .70, .112, .98), (-.17, .88, .130, 1.05), (-.38, .82, .130, 1.18)): s.pua((0, float(np.interp(z, [-.4, 0, .16, .31, .48], [.24, .34, .35, .25, .19])), z), (0, math.cos(a), -math.sin(a)), H, w, .036, (0, math.sin(a), math.cos(a)), (0, .10, -.18), CRESTA, 6, .15, .55, .22, ese=.08)
        # melena: tres vueltas de llamas
        for k, (z, m, L) in enumerate(((-.20, 9, .72), (-.36, 11, .84), (-.52, 11, .78))):
            for q in range(m):
                a = math.radians(-138 + 276*(q + .5*(k % 2))/(m - 1 + .5)); R = .30; e = s.az.uniform(.85, 1.15); s.pua((math.sin(a)*R, math.cos(a)*R*.95, z), V(math.sin(a)*.72, math.cos(a)*.72 + .06, -.80), L*e*(.80 + .20*math.cos(a)), .088, .024, V(math.sin(a), math.cos(a), .6), V(math.sin(a)*-.15, .10, -.20), MELENA, 6, -.05, .50, .32, ese=.06*(1 if q % 2 else -1))
    def _mandibula(s):
        A = [(-.08, .29, .00, -.21), (.12, .25, .00, -.20), (.34, .195, .00, -.165), (.54, .165, .012, -.130), (.70, .172, .045, -.115), (.82, .145, .085, -.075), (.90, .070, .100, -.010)]
        s.funda([s._aro(*a, 10) for a in A], CARA, lambda i, j: .02 + (.16 if j in (4, 5) else 0), .07, (True, True)); s.funda([s._aro(z, w*.80, a + .020, a - .010, 6) for z, w, a, b in A[1:-1]], BOCA, lambda i, j: .15)
        for l in (1, -1):
            s.pua(V(l*.130, .07, .775), V(l*.16, 1, .14), .27, .044, .034, (0, 0, 1), (0, 0, -.2), DIENTE, 4, 0, .1)
            for z, L in ((.66, .09), (.57, .11), (.48, .095), (.39, .08), (.30, .07)): s.pua(V(l*float(np.interp(z, [.3, .5, .7], [.19, .155, .158])), float(np.interp(z, [.3, .5, .7], [0, .0, .035])), z), V(l*.08, 1, 0), L, .025, .019, (0, 0, 1), (0, 0, 0), DIENTE, 2, 0, .1)
            s.pua(V(l*.24, -.10, .05), V(l*.55, -.35, -.85), .46, .070, .022, (0, 1, 0), (0, .05, -.1), MELENA, 4, 0, .45, .2)
        for z, L, a in ((.80, .40, .30), (.62, .48, .55), (.44, .50, .78), (.24, .52, .95), (.02, .54, 1.1)): s.pua((0, -.09 - .10*(1 - z), z), (0, -math.cos(a), -math.sin(a)), L, .070, .024, (0, math.sin(a), -math.cos(a)), (0, 0, -.35), MELENA, 5, .05, .5, .25, ese=.06)          # barba
        # lengua: una llama
        x = np.linspace(0, 1, 9)
        for l in (1, -1): s.cordon(np.stack([l*.018 + l*.07*np.clip(x - .62, 0, 1)**1.2*3, .035 + .16*np.sin(x*2.6), .15 + 1.10*x], 1), .050*(1 - x)**.55 + .006, BOCA, 5, .25, .45, .16)
    # -------------------------------------------------------------- movimiento
    def dobla(s, camino, cabeza, t, boca=30.0, k=1.0, ondea=1.0, nace=0.0, gira=0.0):
        """camino(u) → punto del mundo a u bloques del comienzo. cabeza: hasta dónde llegó. k: tamaño. nace: lo que esté antes de ese punto del camino se afina hasta desaparecer (sale de las palmas). gira: cuánto rueda sobre sí mismo."""
        T = s.T.copy(); w = s.F[..., None]*ondea; z = T[..., 2]; f = s.fase[:, None]*0 + np.arctan2(T[..., 1], T[..., 0])*2; T = T + w*np.stack([np.sin(t*9 + z*3.1 + f)*.55, np.cos(t*8 + z*2.6 + f*1.3)*.60, np.zeros_like(z)], -1)
        if (s.Q == 1).any():
            j = s.Q == 1; a = math.radians(boca); q = T[j]; y, zz = q[..., 1], q[..., 2]; T[j] = np.stack([q[..., 0], y*math.cos(a) - zz*math.sin(a) - .10, y*math.sin(a) + zz*math.cos(a) - .02], -1)
        T = T*k; z = T[..., 2]; u = cabeza + z; M = camino if isinstance(camino, marcos) else marcos(camino, cabeza - LARGO*k*1.2 - 1.6*k, cabeza + 1.5*k); P, X, Y_, Z_ = M(np.where(z > -.30*k, cabeza - .30*k, u)); fr = np.where(z > -.30*k, z + .30*k, 0.0)          # la cabeza va dura
        if gira: a = gira + 0*u; c, sn = np.cos(a), np.sin(a); x, y = T[..., 0]*c - T[..., 1]*sn, T[..., 0]*sn + T[..., 1]*c
        else: x, y = T[..., 0], T[..., 1]
        e = np.clip((u - nace)/(1.6*k), 0, 1); e = e*e*(3 - 2*e); return (P + X*(x*e)[..., None] + Y_*(y*e)[..., None] + Z_*fr[..., None]).astype(np.float32), (e.min(1) > .004)
    def punto(s, camino, cabeza, z, k=1.0, x=0.0, y=0.0):
        """Un punto del dragón: z hacia adelante de la nuca (negativo: por el cuerpo)."""
        M = camino if isinstance(camino, marcos) else marcos(camino, cabeza - LARGO*k*1.2 - 1.6*k, cabeza + 1.5*k); q = z*k; a = np.array([cabeza - .30*k if q > -.30*k else cabeza + q]); P, X, Y_, Z_ = M(a); return (P + X*x*k + Y_*y*k + Z_*(q + .30*k if q > -.30*k else 0.0))[0]
    # -------------------------------------------------------------- color
    def pinta(s, T, cual, t, ojo=None, vivo=None, brillo=1.0, apaga=0.0):
        """(triángulos, color, luz propia). El calor corre por el cuerpo de la cabeza a la cola; de costado los bordes arden más. En el fuego la raíz de cada llama es lo más caliente; en el rayo, la punta."""
        z, K, U = s.zm, s.K, s.U; fu = cual == 'fuego'; r1 = np.sin(z*2.3 + t*13 + np.sin(s.ang*2 + t*3)*.9)*.5 + np.sin(z*5.1 + t*21 + s.ang*3)*.3 + np.sin(z*.9 + t*7)*.35; hoja = np.isin(K, (CRESTA, MELENA)); base = np.array([(CALOR_F if fu else CALOR_R)[k] for k in range(12)])[K] + s.H*(1.0 if fu else 1.15)
        base = np.where(hoja, ((.86 - .62*U**.85) if fu else (.20 + .62*U**1.4)) + s.H, base) + r1*np.where(np.isin(K, (OJO, DIENTE, BOCA)), 0, np.where(hoja, .10, .12))
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
        if ojo is not None: v = np.asarray(ojo, float) - T.mean(1); v /= np.linalg.norm(v, axis=1, keepdims=True); c = np.abs((n*v).sum(1)); base = base + np.where(np.isin(K, (ESCAMA, CARA, CUERNO)), .34*(1 - c)**2.2, 0)
        base = base + .05*n[:, 1]
        if not fu:
            q = int(t*22); az = np.random.default_rng(q*13 + 5); g = az.random(len(z)); base = base + np.where((K == ESCAMA) & (g > .972), .60, 0) + .06*math.sin(q*2.1)
            for _ in range(2): base = base + .42*np.exp(-((z - az.uniform(-LARGO, 1))/.40)**2)
        base = np.clip(base - apaga, 0, 1.3); C = RAMPA[cual]; E = np.stack([np.interp(base, C[:, 0], C[:, 1 + i]) for i in range(3)], 1)*brillo; B = np.clip(E*.10, .01, .5)
        if vivo is not None: T, B, E = T[vivo], B[vivo], E[vivo]
        return T, B.astype(np.float32), E.astype(np.float32)
RAMPA = dict(fuego=np.array([[0, .10, .004, .002], [.12, .34, .016, .004], [.26, 1.05, .085, .010], [.42, 2.3, .40, .035], [.60, 3.1, 1.05, .10], [.80, 3.7, 2.0, .35], [1.0, 4.4, 3.3, 1.35], [1.3, 5.6, 5.0, 3.4]]), rayo=np.array([[0, .008, .010, .085], [.12, .018, .032, .30], [.26, .035, .12, 1.05], [.42, .09, .46, 2.4], [.60, .28, 1.25, 3.5], [.80, 1.1, 2.6, 4.2], [1.0, 2.7, 3.8, 4.8], [1.3, 5.0, 5.4, 5.8]]))

class marcos:
    """Por dónde va el camino y hacia dónde mira en cada punto, sin torcerse de golpe."""
    def __init__(s, f, a, b, n=260):
        s.u = np.linspace(a, b, n); s.P = np.array([f(x) for x in s.u], float); d = np.gradient(s.P, axis=0); s.Z = d/np.maximum(1e-9, np.linalg.norm(d, axis=1, keepdims=True)); up = V(0, 1, 0); Y_ = [uni(up - s.Z[-1]*(up @ s.Z[-1]))]
        for i in range(n - 2, -1, -1): y = Y_[-1] - s.Z[i]*(Y_[-1] @ s.Z[i]); y = y + (up - s.Z[i]*(up @ s.Z[i]))*.045; Y_.append(uni(y))
        s.Y = np.array(Y_[::-1]); s.X = np.cross(s.Y, s.Z)
    def __call__(s, u): f = lambda A: np.stack([np.interp(u, s.u, A[:, i]) for i in range(3)], -1); return f(s.P), f(s.X), f(s.Y), f(s.Z)
