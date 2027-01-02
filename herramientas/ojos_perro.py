"""ojos_perro.py: los ojos tallados de los perros, hermanos de los de gato (ojos_tallados.py): la misma talla en facetas, la cuenca con canto, el párpado con volumen y su línea gruesa.
wAr los pidió el 28-dic-2026 («crea ojos similares para los perros»). Quedaron tres: Cachorro, Luna y Eclipse. Gota y Canica los sacó («no me gustaron») y en sus lugares eligió dos de botón, D y 4:
Brillo de sol y Botón clásico. El sexto, Globo, son los de botón grandes que lleva el Golden. Los tres se dibujaron para él, en golden_retriever_ojos.py (rama golden-retriever); aquí van los mismos, en grados del globo de cada
raza y con un párpado que cierra entero. Chiquito y ovalado quedan guardados allá, fuera de la lista.

Qué hace de perro a los tallados: la punta de afuera cae en vez de subir, la pupila siempre es redonda, y de fábrica son color miel. Los de botón son negros enteros, sin blanco ni iris: su color no cambia.
Todo en grados sobre el globo del ojo: x hacia la oreja, y hacia arriba. Solo numpy."""
import math
import numpy as np
import ojos_tallados as T
from raton_ladron import tela
from ojos_tallados import V, mz, rgb, U0, U1, U2, puesto, cuenca, iris, cuenta, brillos, bola, brillo, negro, deg, arriba

MIEL = (1.0, .79, .43), (.77, .45, .19), (.41, .21, .10)                                     # el color de fábrica: la luz, el medio y el borde
PELO = tuple(rgb(c) for c in ('#fcd994', '#f2be6a', '#dd9e46', '#bd7a30', '#fee4b6'))        # del Golden: al sol, claro, medio, en sombra y bajo el ojo

def redondo(a, b, n, b2=None): return [(math.cos(q)*a, math.sin(q)*(b if math.sin(q) > 0 else b2 or b)) for q in (2*math.pi*(k + .5)/n for k in range(n))]
def estrella(x, y, r, puntas=4, hondo=.38): return [(x + math.cos(q)*r*(1 if i % 2 == 0 else hondo), y + math.sin(q)*r*(1 if i % 2 == 0 else hondo)) for i, q in enumerate(np.linspace(math.pi/2, 2.5*math.pi, 2*puntas + 1)[:-1])], (x, y)

def cachorro(g):
    """Cachorro: el del perrito que pide comida. Pupila enorme, color miel alrededor y la punta de afuera caída."""
    C, cen, a, y0 = puesto(g, [(36, 1), (30.5, 13), (20, 22), (6, 27), (-9, 27), (-22, 21), (-31, 11), (-35, -1), (-31, -13), (-21, -21.5), (-7, -26), (9, -26.5), (23, -22.5), (34, -13)], (0, 0))
    cuenca(g, C, cen, lambda p: 4.8 + 4.0*max(0, (p[0] - 24)/12)*(p[1] < 4)); iris(g, C, cen); g.m.en('Pupila'); cuenta(g, 22.0*a, 22.5*a, 0, y0 + .8, 0, 12, 70); g.m.en('PupilaG'); cuenta(g, 25.5*a, 25.0*a, 0, y0 + .6, .0022, 12)
    brillos(g, ((8.0*a, 10.5*a + y0, 6.8*a, 7.8*a, 6, -18, .0345), (-8.5*a, -8.5*a + y0, 3.8*a, 4.0*a, 6, 10, .0335), (-13.5*a, .5*a + y0, 1.7*a, 1.7*a, 5, 0, .0325)))

def luna(g):
    """Luna: el que le aúlla. Un ojo negro de noche con la luna y su estrella, y abajo el color como una puesta de sol."""
    C, cen, a, y0 = puesto(g, [(35, -1), (30, 11), (19, 20), (5, 25), (-10, 25), (-23, 19), (-32, 9), (-35, -3), (-31, -15), (-20, -23), (-6, -27.5), (9, -28), (23, -23.5), (33, -13)], (0, -1)); m, az = g.m, g.m.az
    cuenca(g, C, cen, lambda p: 4.6 + 2.6*max(0, (p[0] - 24)/12)*(p[1] < 2)); g.m.en('Cabeza')
    def pinta(i, k, ang, no):
        b = deg(ang, 270)
        if i == 0 and b < 80: return ('I0' if b < 30 else 'I2' if b < 56 else 'I6'), V(1, 1, 1)*(1.10 - .22*b/80)*az.uniform(.93, 1.05)
        if i == 1 and b < 68: return ('I1' if b < 30 else 'I4'), V(1, 1, 1)*(1.08 - .30*b/68)*az.uniform(.93, 1.05)
        if i == 2 and b < 54: return 'I5', V(1, 1, 1)*(.86 - .44*b/54)*az.uniform(.92, 1.06)
        return negro(g, no)
    bola(g, C, cen, ((1.0, .0075), (.84, .0170), (.66, .0235), (.42, .0290), (.18, .0312)), pinta); T.lunita(g, 5.0*a, 4.0*a + y0, 11.5*a, 32)
    brillo(g, *estrella(-12.0*a, .5*a + y0, 5.0*a)); [brillo(g, *estrella(x*a, y*a + y0, r*a), hueso='PupilaG', sale=.0042) for x, y, r in ((-17.0, 10.5, 3.6), (17.5, -4.5, 4.4), (-4.0, -7.5, 3.4))]

def eclipse(g):
    """Eclipse: redondo, con la pupila enorme justo al medio y el anillo encendido alrededor."""
    n = 16; C, cen, a, y0 = puesto(g, redondo(32, 31, n), (0, 0)); T.corona(g, C, cen, a, y0, 32, 31, n)

def boton(g):
    """De botón: el globo negro con sus brillos y, abajo, un reflejo café muy oscuro. Lo del Golden, llevado de su radio (Rb) al del globo de la raza."""
    q, m = g.de, g.m; f = q['Rb']/g.R; hw, up, dn = q['hb']*f, q['Ub']*f, q['Db']*f; C, cen, _, _ = puesto(g, [(hw*math.cos(a), math.sin(a)*(up if math.sin(a) > 0 else dn)) for a in (2*math.pi*(i + .5)/26 for i in range(26))], (0, 0))
    m.en('Cabeza'); aro = lambda k, r: np.array([g.q(*(p*k), r) for p in C]); m.loft([aro(1.05, -.030), aro(1.012, .004), aro(1, .0140), aro(.8, .0140), aro(.4, .0140)], U2, 'Pelo', (False, True), .01, 0.0)
    def abanico(P, r, col, mat, ce): P = np.array(P, float); ce = np.asarray(ce, float); m.loft([np.array([g.q((ce[0] + (x - ce[0])*k)*g.sg, ce[1] + (y - ce[1])*k, r) for x, y in P])[::g.sg] for k in (1, .5)], col, mat, (False, True), .01, 0.0)
    def disco(y0, r):                                                                        # aplastado y recortado por el borde del ojo
        P = []
        for a in (2*math.pi*(i + .5)/24 for i in range(24)): x = max(-hw*.9, min(hw*.9, math.cos(a)*r*1.2)); k = math.sqrt(1 - (x/hw)**2); P.append((x, max(-dn*k*.9, min(up*k*.9, y0 + math.sin(a)*r*.62))))
        return P
    m.en('Pupila')
    for y0, r, alto, col, mat in q['reflejo']: abanico(disco(y0*f, r*f), alto, V(*col), mat, (0, y0*f))
    for x, y, r, *sol in q['luces']:
        x, y, r = x*f, y*f, r*f; k = (lambda i: (1 if i % 2 == 0 else .40)*(.62 if i % 4 == 2 else 1)) if sol else (lambda i: 1); A = np.linspace(0, 2*math.pi, 17 if sol else 11)[:-1]; E = [g.q((x + math.cos(a)*r*k(i))*g.sg, y + math.sin(a)*r*k(i), .0225) for i, a in enumerate(A)]; M = g.q(x*g.sg, y, .0235)
        for i in range(len(E)): T_ = np.array([E[i], E[(i + 1) % len(E)], M]); m.cara(T_ if np.cross(T_[1] - T_[0], T_[2] - T_[0]) @ g.n > 0 else T_[::-1], g.n, V(1, 1, 1), 'Brillo')      # en gajos desde el centro: el solcito tiene puntas

def parpado_boton(g, pelo=PELO):
    """El de los de botón: liso, con la línea fina. La funda sube hasta la frente, para que al cerrarse no quede una ranura."""
    q, m = g.de, g.m; f = q['Rb']/g.R; hw, up, dn = q['hb']*f, q['Ub']*f, q['Db']*f; W = hw + 7; arco = lambda x: math.sqrt(max(0.0, 1 - min(1.0, abs(x)/hw)**2)); sube = descansa(up, dn); F = []; todo = up + dn + sube; m.en('Parpado')      # todo: lo que tiene que tapar cerrado; de ahí para arriba la funda se mete rápido en la frente
    for de, k0 in ((-.6, .930), (0, 1.006), (q['linea']*f, 1.010), (7, 1.004), (14, 1.000), (24, .998), (.62*todo, .994), (.84*todo, .988), (todo, .980), (todo + 7, .860), (todo + 14, .600)):
        r = []
        for t in (-1, -.90, -.78, -.60, -.40, -.20, 0, .20, .40, .60, .78, .90, 1):
            x = t*W*(1 - .05*min(1, max(0, de - 5)/52) - .36*min(1, max(0, de/todo - .66)/.34)); y = mz(up - .0042*x*x, up*arco(x) - max(0, abs(x) - hw)*.55, max(0, 1 - max(0, de)/46)) + sube + de; k1 = 1 - .10*max(0, (abs(t) - .72)/.28)**2 if de < 7 else 1 - .23*max(0, (abs(t) - .88)/.12);      # los costados se hunden en la cara
            d = g.d(x*g.sg, y) if de < 30 else g.dp(x*g.sg, y); d = d/np.linalg.norm(d); r.append((g.c + d*(g.R + q['alza'])*k0*k1, d))
        F.append(r)
    tela(m, F, .008, lambda uu, v, c, no: U1 if uu < .16 else pelo[3] if uu < .28 else mz(mz(pelo[2], pelo[1], min(1, max(0, uu - .5)*3)), pelo[0 if m.az.random() < .5 else 3], m.az.uniform(0, .20)*(uu > .5)), jit=.04)
    m.en('Cabeza'); m.tubo([g.q(x*1.06*g.sg, -dn*arco(x) - 2.4*f, .001) for x in np.linspace(-1, 1, 13)*hw*1.02], [.005 + .0125*math.sin(math.pi*(i + .6)/13.2) for i in range(13)], lambda uu, k, c, no: mz(pelo[2], pelo[4], .55 + .3*no[1]), 'Pelo', n=6)      # el de abajo

def parpado(g, pelo=PELO):
    """El párpado de arriba, con su línea gruesa y la funda de pelo en facetas que sube hasta la frente: por arriba sigue por encima de la pupila, para que al cerrarse la tape entera (hueso Parpado, gira sobre el lado del ojo), y la bolsita de abajo (Cabeza)."""
    m, az, C, de = g.m, g.m.az, g.C, g.de; x0, x1 = C[:, 0].min(), C[:, 0].max(); top = C[:, 1].max(); X = [x0 - 7.5, *np.linspace(x0 - 3.2, x1 + 3.2, 8), x1 + 7.5]; m.en('Parpado')
    def y_(x): d = max(0, x0 + 1.5 - x, x - x1 + 1.5); return arriba(C, min(x1 - 1.5, max(x0 + 1.5, x))) - de['monta'] - de['cae']*(x > 0)*max(0, x/x1)**2 - d*(.9 if x < 0 else 1.0)
    base = [y_(x) for x in X]; arco = lambda x: top - de['monta'] - .0062*x*x; F = []
    for j, (sube, r) in enumerate(((-.4, .012), (-.9, .0372), (4.6, .0418), (5.4, .0372), (15, .0405), (27, .0385), (40, .0375), (52, .0360), (62, .0200), (74, -.040))):
        k = min(1, max(0, (sube - 5)/34)); f = []                                                       # los costados se hunden en la cara: de lado no queda una ranura
        for i, (x, y) in enumerate(zip(X, base)):
            pun = i in (0, 9); xx = x*(1 - .05*k) + (az.uniform(-1.6, 1.6) if 3 < j < 8 and 0 < i < 9 else 0); yy = mz(y, arco(x), k) + sube + (az.uniform(-1.6, 1.6) if 3 < j < 8 else 0); d = g.d(xx, yy) if sube < 20 else g.dp(xx, yy); f.append(g.c + d/np.linalg.norm(d)*(g.R + r - pun*(.012 if j == 0 else .040 if j < 4 else .052)))
        F.append(f)
    def cara(P, mat, c, s=1.0): P = np.array(P); no = np.cross(P[1] - P[0], P[2] - P[0]); no /= max(1e-12, np.linalg.norm(no)); s_ = 1 if no @ (P.mean(0) - g.c) > 0 else -1; m.cara(P[::s_], no*s_, np.asarray(c)*s, mat)
    for j in range(len(F) - 1):
        for i in range(len(X) - 1):
            a, b, c, d = F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i]
            if j < 3: cara((a, b, c, d), 'Pelo', mz(U2, U1, .75 if j == 1 else .25), az.uniform(.9, 1.1)); continue
            co = mz(pelo[2], pelo[1], min(1, (j - 3)/3)); T_ = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
            for t in T_: cara(t, 'Pelo', mz(co, pelo[0 if az.random() < .5 else 3], az.uniform(0, .22)), az.uniform(.94, 1.05))
    m.en('Cabeza'); B = [p for p in C if p[1] < g.cen[1] - 4]; B = sorted(B, key=lambda p: p[0]); L = []; v = lambda p, w: p + (p - g.cen)/np.linalg.norm(p - g.cen)*w
    for w, r in ((5.0, -.006), (6.4, .0065), (10.5, .0045), (15.5, -.020)): L.append([g.q(*v(p, w*(.80 if i in (0, len(B) - 1) else 1)), r - (.012 if i in (0, len(B) - 1) else 0)) for i, p in enumerate(B)])
    for j in range(3):
        for i in range(len(B) - 1): cara((L[j][i], L[j][i + 1], L[j + 1][i + 1]), 'Pelo', mz(pelo[2], pelo[4], .35 + .2*j), az.uniform(.94, 1.04)); cara((L[j][i], L[j + 1][i + 1], L[j + 1][i]), 'Pelo', mz(pelo[2], pelo[4], .35 + .2*j), az.uniform(.94, 1.04))

# az, el, R y sale: dónde va el globo en la cara, su radio y cuánto asoma · ceja: la altura de la ceja · U y D: cuánto abre, para saber cuánto baja el párpado · lo demás, como en ojos_tallados.py. El párpado propio ya pasa por encima de la pupila, así que no hace falta abultarlo
COMUN = dict(az=25.5, el=10.2, R=.126, sale=.036, hw=31, U=27, D=27, ceja=32.0, cierra=.82, mira=.6, abulta=1.0, tope=1.0, baja=(0, 20), achica=.94, mete=1.0, sube=0.0, inclina=-.03, monta=3.0, cae=5.0,
             gestos=dict(decidido=dict(parpadoD=.35, parpadoI=.35), preocupado=dict(parpadoD=.24, parpadoI=.24)))
PERROS = {k: dict(COMUN, n=n, hace=f, **mas) for k, n, f, mas in (
    ('cachorro', 'Cachorro', cachorro, {}), ('luna', 'Luna', luna, dict(monta=2.0)), ('eclipse', 'Eclipse', eclipse, dict(inclina=0.0, cae=1.5, cierra=.92)))}
# Los de botón: Rb es el radio que tienen en el Golden; hb, Ub y Db, cuánto abren sobre ese radio; luces, como allá (x, y, radio, si es un solcito); reflejo: a qué altura, radio, cuánto sale, color y material
CAFE = ((-11, 13, .0160, U1*.65 + U0*.35, 'Pelo'),)
PERROS.update({k: {**COMUN, **dict(n=n, hace=boton, parpado=parpado_boton, achica=1.0, inclina=0.0, linea=1.9, alza=.0245, reflejo=CAFE), **mas} for k, n, mas in (
    ('sol', 'Brillo de sol', dict(Rb=.116, hb=30, Ub=31, Db=30, ceja=28.0, luces=((7.5, 9.5, 12.5, 1), (-10.0, -8.0, 2.6)), reflejo=((-13, 17, .0152, (.20, .11, .065), 'Fijo'), (-17, 11.5, .0166, (.36, .20, .11), 'Fijo')))),
    ('clasico', 'Botón clásico', dict(Rb=.105, hb=29, Ub=31, Db=29, linea=1.0, alza=.0190, ceja=25.5, luces=((9.5, 12.0, 8.0), (-9.0, -11.0, 3.4)))),
    ('grande', 'Globo', dict(Rb=.130, hb=30, Ub=31, Db=30, ceja=30.0, luces=((8.5, 11.0, 8.6), (-9.5, -10.5, 4.2), (-12.5, -1.0, 1.9)))))})
def descansa(up, dn): return max(15.0, 62*(up + dn)/58)*.10 - .6                               # cuántos grados por encima del ojo queda el párpado de los de botón, abierto
def cierra(nombre, R, Rb=None):
    """Cuánto gira el párpado al lado de las animaciones, que para cerrar dan 60 grados. En los de botón depende del globo de la raza: en uno más grande ocupan menos grados."""
    q = PERROS[nombre]
    if 'Rb' not in q: return q['cierra']
    k = (Rb or q['Rb'])/R; up, dn = q['Ub']*k, q['Db']*k; return round((up + dn + descansa(up, dn) + 1)/60, 2)
for k_, q in PERROS.items():
    if 'Rb' in q: q.update(hw=q['hb']*q['Rb']/q['R'], U=q['Ub']*q['Rb']/q['R'], D=q['Db']*q['Rb']/q['R'], cierra=cierra(k_, q['R']))
ORDEN = ('cachorro', 'luna', 'eclipse', 'sol', 'clasico', 'grande')                          # como en la lámina. Es el número que va a guardar el servidor: desde que entre el primer perro, no reordenar
def talla(nombre, sg, c, n, s, u, R, pelo=PELO, de=None):
    """El ojo entero, en sus piezas: Cabeza (lo quieto), Pupila, PupilaG (la que crece de noche) y Parpado. de: lo que esa raza lleva distinto (el Husky, un reflejo de cada color)."""
    q = {**PERROS[nombre], **(de or {})}; g = T.Talla(sg, c, n, s, u, R, False, q); q['hace'](g); q.get('parpado', parpado)(g, pelo); return g
def ojo(nombre, sg, c, n, s, u, R, e, tonos=MIEL, pelo=PELO, de=None):
    """Las caras como quedan en el juego (lo mismo que ojos_tallados.ojo), con el párpado y la bolsita de abajo incluidos."""
    return T.como_quedan(talla(nombre, sg, np.asarray(c)/e, n, s, u, R, pelo, de), e, tonos)
