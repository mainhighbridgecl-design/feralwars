"""rottweiler_adornos.py: lo que aparece y desaparece en sus animaciones (el rastro al rojo de los filos, chispas, hollín, piedras, la onda, resoplidos).
Cada cosa es una pieza que nace en 0,002 y cada clip la prende. Todo sale del yunque: nada de aros ni de rayos."""
import math, random
from rottweiler import *
import rottweiler_ropa as RO
from rottweiler_ropa import A2, A4
EFECTOS = ('Chi', 'Polvo', 'Escama', 'Onda', 'Humo', 'Piedra', 'Destello', 'Bufido', 'Estrella', 'Zeta', 'Cora', 'Admira', 'Tizon', 'Grieta')
N_ESC = 9                                                       # escamas por rastro
CALOR = (6, 5, 5, 4, 4, 3, 3, 2, 1)                             # la que va pegada al filo está casi blanca; la última, apagándose
def placa(m, P, n, g, col, mat, mat_d=None):
    """Una lámina plana de fierro, con el canto. P: contorno; n: hacia dónde mira; g: grosor."""
    P = np.array(P, float); P = P if np.dot(np.cross(P - P.mean(0), np.roll(P, -1, 0) - P.mean(0)).sum(0), n) > 0 else P[::-1]; a, b = P + n*g/2, P - n*g/2; m.cara(a, n, col, mat); m.cara(b[::-1], -n, col, mat_d or mat); k = len(P)
    for i in range(k):
        j = (i + 1) % k; q = np.array([a[i], b[i], b[j], a[j]]); e = np.cross(P[j] - P[i], n); L = np.linalg.norm(e)
        if L > 1e-9: m.cara(q, e/L, col, mat)
def escama(m, i, calor, az):
    """Un pedazo del rastro: x = hacia donde va el filo, y = hacia afuera, z = lo ancho. Montadas una sobre otra son una hoja de fuego martillada: el canto casi blanco, el medio
    naranja y por dentro el rojo que se enfría, con su cáscara negra."""
    B = lambda k: f'Brasa{max(0, min(6, calor + k))}'; j = lambda k: az.uniform(-k, k); z = .010*((i % 3) - 1); U = V(1, 1, 1)
    def capa(L, mat, col=U): m.loft([np.array([V(x, y0, z), V(x + .02, (y0 + y1)/2, z + g), V(x, y1, z), V(x + .02, (y0 + y1)/2, z - g)]) for x, y0, y1, g in L], col, mat, jit=.02)
    capa(((-.92, -.36 + j(.10), -.16, .002), (-.46, -.80 + j(.10), -.34, .010), (.02, -1.06 + j(.10), -.42, .014), (.36, -.94 + j(.08), -.40, .010), (.58, -.60, -.30, .002)), B(-2))
    capa(((-.84, -.24, -.08, .003), (-.40, -.52 + j(.05), -.05, .017), (.05, -.66 + j(.05), -.02, .022), (.40, -.60 + j(.05), -.02, .017), (.64, -.34, -.08, .003)), B(0))
    capa(((-.80, -.06, -.02, .004), (-.35, -.13, .030, .024), (.10, -.17, .045, .032), (.46, -.13, .030, .024), (.72, -.05, .0, .004)), B(1))
    if i > 1:
        for k in range(2): x, y = az.uniform(-.5, .3), az.uniform(-.92, -.50); m.gema((x, y, z), V(1, j(.5), 0), .055, .13, N6, 'Polvo', n=4, jit=.1, jit_p=.2)
def nube(m, col, mat, r, az, n=4):
    """Hollín: una nube baja de varias caras, no una pelota."""
    for k in range(n): a = 2*math.pi*k/n + az.uniform(-.4, .4); s = az.uniform(.62, 1.0); bola(m, (math.cos(a)*r*.62, r*az.uniform(-.05, .30), math.sin(a)*r*.62), (r*.74*s, r*.56*s, r*.74*s), lambda u, k, c, n: col*(.62 + .55*max(0, n[1])), mat, n=6, filas=(-.88, -.10, .58, .92), jit=.16)
def efectos(m):
    az = random.Random(91); P = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    for i in range(26): P(f'Chi{i}'); m.gema((0, 0, 0), Y, .0085, .030, V(1, 1, 1), f'Brasa{(4, 5, 6)[i % 3]}', n=4, jit=0, jit_p=0)
    for a in range(2):
        for i in range(N_ESC): P(f'Escama{a}_{i}'); escama(m, i, CALOR[i], az)
    for i in range(12): P(f'Polvo{i}'); nube(m, V(.30, .245, .215), 'Polvo', .082, az)
    for i in range(8): P(f'Humo{i}'); nube(m, V(.17, .16, .17), 'Humo', .078, az)
    for i in range(6): P(f'Bufido{i}'); nube(m, V(.60, .58, .60), 'Humo', .048, az, 3)
    for i in range(10): P(f'Piedra{i}'); m.gema((0, 0, 0), uni(V(az.uniform(-1, 1), .7, az.uniform(-1, 1))), az.uniform(.026, .054), az.uniform(.022, .048), mz(A4, A2, az.random())*V(.62, .56, .54), 'Polvo', n=5, jit=.10, jit_p=.30)
    for i in range(6): P(f'Tizon{i}'); m.gema((0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .026, .022, V(1, 1, 1) if i % 2 else N5, f'Brasa{2 + i % 3}' if i % 2 else 'Piel', n=6, jit=.15)
    for i in range(3):                                                                                                  # la onda: el piso que se calienta alrededor, en lajas sueltas, rotas y al rojo
        P(f'Onda{i}'); K = 34; q = random.Random(40 + i); u = lambda r, g: V(math.sin(g)*r, 0, math.cos(g)*r)
        for k in range(K):
            a = 2*math.pi*(k + q.uniform(-.30, .30))/K; w = 2*math.pi/K*q.uniform(.20, .44); r1 = q.uniform(.955, 1.05); r0 = r1 - q.uniform(.045, .115); c = q.choice((2, 2, 3, 3, 4)); g = q.uniform(.4, .9)
            placa(m, [u(r0, a - w*.35), u(r0 - .02*q.random(), a + w*.2), u(mz(r0, r1, .5), a + w), u(r1, a + w*.55), u(r1 + .02, a - w*.3), u(mz(r0, r1, .6), a - w)], Y, .05*g, V(1, 1, 1), f'Brasa{c}')
            if k % 3 == 0: r = q.uniform(.60, .84); g2 = a + q.uniform(-.1, .1); placa(m, [u(r, g2 - .035), u(r + .03, g2 + .02), u(r + .075, g2 + .03), u(r + .06, g2 - .03)], Y, .03, V(1, 1, 1), f'Brasa{q.choice((1, 2, 5))}')
    for i in range(5):                                                                                                  # la grieta al rojo que deja un golpe en el piso: lo hondo está más caliente
        P(f'Grieta{i}'); a = 2*math.pi*i/5 + az.uniform(-.2, .2); Q = [V(0, 0, 0)]; d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0])
        for j in range(5): Q.append(d*(.11 + .15*j) + s*az.uniform(-.05, .05))
        m.tubo(Q, [.032, .028, .022, .017, .011, .003], V(1, 1, 1), 'Brasa3', n=5, jit=.05); m.tubo([q + Y*.010 for q in Q[:-1]], [.018, .016, .012, .008, .003], V(1, 1, 1), 'Brasa6', n=5, jit=.05)
    for i in range(2): P(f'Destello{i}'); [m.gema((0, 0, 0), uni(V(math.cos(a), math.sin(a), 0)), .030, .17 if j % 2 == 0 else .10, V(1, 1, 1), 'TajoB', n=4, jit=0, jit_p=0) for j, a in enumerate(np.linspace(0, 2*math.pi, 9)[:-1])]
    for i in range(5): P(f'Estrella{i}'); [m.gema((0, 0, 0), uni(V(math.cos(a), math.sin(a), 0)), .018, .052, V(1, 1, 1), 'TajoB', n=4, jit=0, jit_p=0) for a in np.linspace(math.pi/2, 2.5*math.pi, 6)[:-1]]
    for i in range(3):
        P(f'Zeta{i}'); k = .058; [m.tubo([V(*a), V(*b)], [.017]*2, V(1, 1, 1), 'Sueno', n=6, jit=0) for a, b in (((-k, k, 0), (k, k, 0)), ((k, k, 0), (-k, -k, 0)), ((-k, -k, 0), (k, -k, 0)))]
        P(f'Cora{i}'); m.loft([np.array([V(.052*(16*math.sin(t)**3)/16*f, .052*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))/16*f, z) for t in np.linspace(0, 2*math.pi, 21)[:-1]]) for f, z in ((.6, -.022), (1, -.008), (1, .008), (.6, .022))], V(1, 1, 1), 'Amor', jit=0)
    P('Admira'); m.gema((0, .055, 0), Y, .024, .062, V(1, 1, 1), 'Rabia', n=6, jit=0); m.gema((0, -.050, 0), Y, .020, .020, V(1, 1, 1), 'Rabia', n=6, jit=0)
