"""ojos_perro.py: los ojos tallados de los perros, hermanos de los de gato (ojos_tallados.py): la misma talla en facetas, la cuenca con canto, el párpado con volumen y su línea gruesa.
wAr los pidió el 28-dic-2026 («crea ojos similares para los perros»). Se suman a los cinco de botón que ya había elegido (golden_retriever_ojos.py), que siguen igual y van primero en la lista.

Qué los hace de perro: la punta de afuera cae en vez de subir, la pupila siempre es redonda, y de fábrica son color miel. El párpado se hace aquí, porque los de botón traen uno finito.
Todo en grados sobre el globo del ojo: x hacia la oreja, y hacia arriba. Solo numpy."""
import math
import numpy as np
import ojos_tallados as T
from ojos_tallados import V, mz, rgb, U0, U1, U2, puesto, cuenca, iris, cuenta, brillos, bola, altura, brillo, negro, deg, arriba

MIEL = (1.0, .79, .43), (.77, .45, .19), (.41, .21, .10)                                     # el color de fábrica: la luz, el medio y el borde
BOTON = ('grande', 'clasico', 'chiquito', 'ovalado', 'sol')                                  # los de golden_retriever_ojos.ORDEN: en la lista para elegir van antes que estos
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

def gota(g):
    """Gota: la gota cuelga hacia afuera, como en los perros de ojos caídos. Negra y brillante, con el color corriendo por debajo hasta la punta."""
    P = T._gota(26, 0, 43.0, -30, 1, 16); mx, my = ((P[:, i].min() + P[:, i].max())/2 for i in (0, 1)); C, cen, a, y0 = puesto(g, P - (mx, my), (-mx, -my)); m, az = g.m, g.m.az; cuenca(g, C, cen, lambda p: 4.4); g.m.en('Cabeza')
    def pinta(i, k, ang, no):
        b = deg(ang, 300)
        if i == 0 and b < 100: return ('I0' if b < 40 else 'I3' if b < 68 else 'I7'), V(1, 1, 1)*(1.10 - .28*b/100)*az.uniform(.93, 1.05)
        if i == 1 and b < 66: return ('I2' if b < 34 else 'I6'), V(1, 1, 1)*(.98 - .50*b/66)*az.uniform(.92, 1.06)
        return negro(g, no)
    bola(g, C, cen, ((1.0, .0080), (.845, .0170), (.68, .0232), (.44, .0285), (.18, .0310)), pinta); x0, yc = cen[0]*g.sg, cen[1]
    q = np.array([(0, -6.8), (5.2, -4.4), (6.6, .4), (4.8, 5.4), (0, 12.6), (-4.8, 5.4), (-6.6, .4), (-5.2, -4.4)])*a; z = np.array((5.5*a + x0, 6.0*a + yc)); brillo(g, q + z, z)
    brillo(g, g.ovalo(-8.5*a + x0, -7.5*a + yc, 3.6*a, 3.6*a, 6, 0), (-8.5*a + x0, -7.5*a + yc)); brillo(g, g.ovalo(9.0*a + x0, -9.0*a + yc, 4.0*a, 3.8*a, 6, 0), (9.0*a + x0, -9.0*a + yc), 'PupilaG', .0040); brillo(g, g.ovalo(-12.0*a + x0, 5.0*a + yc, 2.6*a, 2.6*a, 5, 0), (-12.0*a + x0, 5.0*a + yc), 'PupilaG', .0040)

def canica(g):
    """Canica: vidrio tallado, todo color, con las vetas que giran. En vez de la raya del gato, la pupila redonda y chica del perro de nieve."""
    n = 14; C, cen, a, y0 = puesto(g, redondo(32, 27.5, n, 27), (0, 0)); T.vetas(g, C, cen, lambda p: 4.4); g.m.en('Pupila'); botoncito(g, 0, y0, 10.8*a, .0008); g.m.en('PupilaG'); botoncito(g, 0, y0, 18.5*a, .0036)
    brillo(g, g.ovalo(9.5*a, 11.0*a + y0, 7.0*a, 5.6*a, 7, -28), (9.5*a, 11.0*a + y0), sale=.0086); brillo(g, g.ovalo(-12.5*a, -11.0*a + y0, 3.0*a, 2.6*a, 5, 0), (-12.5*a, -11.0*a + y0), sale=.0078)
def botoncito(g, x0, y0, r, sube, n=10, F=((1, .0006), (.66, .0030), (.28, .0040))):
    """Una pupila redonda apoyada en la bola, con sus facetas."""
    E = [[g.q(x0 + math.cos(t)*r*f, y0 + math.sin(t)*r*f, altura(g, x0 + math.cos(t)*r*f, y0 + math.sin(t)*r*f) + sube + h) for t in (2*math.pi*(k + .5)/n for k in range(n))] for f, h in F]; M = g.q(x0, y0, altura(g, x0, y0) + sube + F[-1][1])
    for A, B in zip(E, E[1:] + [[M]*n]):
        for k in range(n): P = np.array([A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]]); P = P[:3] if B[0] is M else P; no = np.cross(P[1] - P[0], P[2] - P[0]); no /= np.linalg.norm(no); s_ = 1 if no @ g.n > 0 else -1; g.m.cara(P[::s_], no*s_, *negro(g, no*s_)[::-1])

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
    ('cachorro', 'Cachorro', cachorro, {}), ('luna', 'Luna', luna, dict(monta=2.0)), ('eclipse', 'Eclipse', eclipse, dict(inclina=0.0, cae=1.5, cierra=.92)), ('gota', 'Gota', gota, dict(inclina=0.0, cae=-2.0, monta=2.0, cierra=.90)), ('canica', 'Canica', canica, dict(inclina=0.0, cae=2.0)))}
ORDEN = BOTON + tuple(PERROS)                                                                # el número que va a guardar el servidor: no reordenar, los nuevos al final
def talla(nombre, sg, c, n, s, u, R, pelo=PELO):
    """El ojo entero, en sus piezas: Cabeza (lo quieto), Pupila, PupilaG (la que crece de noche) y Parpado."""
    q = PERROS[nombre]; g = T.Talla(sg, c, n, s, u, R, False, q); q['hace'](g); parpado(g, pelo); return g
def ojo(nombre, sg, c, n, s, u, R, e, tonos=MIEL, pelo=PELO):
    """Las caras como quedan en el juego (lo mismo que ojos_tallados.ojo), con el párpado y la bolsita de abajo incluidos."""
    return T.como_quedan(talla(nombre, sg, np.asarray(c)/e, n, s, u, R, pelo), e, tonos)
