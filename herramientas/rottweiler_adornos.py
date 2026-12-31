"""rottweiler_adornos.py: lo que aparece y desaparece en sus animaciones (chispas, polvo, tajos, humo, resoplidos). Cada cosa es una pieza que nace en 0,002 y cada clip la prende."""
import math, random
from rottweiler import *
import rottweiler_ropa as RO
from rottweiler_ropa import A2, A4
EFECTOS = ('Chi', 'Polvo', 'Estela', 'Onda', 'Humo', 'Piedra', 'Destello', 'Bufido', 'Estrella', 'Zeta', 'Cora', 'Admira', 'Tizon', 'Grieta')
def efectos(m):
    az = random.Random(91); P = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    for i in range(26): P(f'Chi{i}'); m.gema((0, 0, 0), Y, .0085, .030, V(1, 1, 1), f'Brasa{(4, 5, 6)[i % 3]}', n=4, jit=0, jit_p=0)
    for i in range(12): P(f'Polvo{i}'); bola(m, (0, 0, 0), (.085, .070, .085), lambda u, k, c, n: V(.34, .27, .22)*(.75 + .4*max(0, n[1])), 'Polvo', n=9, jit=.10)
    for i in range(8): P(f'Humo{i}'); bola(m, (0, 0, 0), (.080, .080, .080), lambda u, k, c, n: V(.17, .16, .17)*(.7 + .5*max(0, n[1])), 'Humo', n=9, jit=.10)
    for i in range(6): P(f'Bufido{i}'); bola(m, (0, 0, 0), (.055, .045, .055), lambda u, k, c, n: V(.62, .60, .62)*(.8 + .3*max(0, n[1])), 'Humo', n=8, jit=.08)
    for i in range(10): P(f'Piedra{i}'); m.gema((0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), az.uniform(.026, .050), az.uniform(.020, .040), mz(A4, A2, az.random())*.8, 'Laca' if 'Laca' in m.mats else 'Piel', n=6, jit=.15)
    for i in range(6): P(f'Tizon{i}'); m.gema((0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .026, .022, V(1, 1, 1) if i % 2 else N5, f'Brasa{2 + i % 3}' if i % 2 else 'Piel', n=6, jit=.15)
    for i in range(3): P(f'Onda{i}'); m.tubo([V(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 2*math.pi, 41)], [.034]*41, V(1, 1, 1), 'Tajo', n=5, tapas=(False, False), jit=0)
    for i in range(5):                                                                                                  # la grieta al rojo que deja un golpe en el piso
        P(f'Grieta{i}'); a = 2*math.pi*i/5 + az.uniform(-.2, .2); Q = [V(0, 0, 0)]; d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0])
        for j in range(5): Q.append(d*(.11 + .15*j) + s*az.uniform(-.05, .05))
        m.tubo(Q, [.030, .026, .021, .016, .011, .003], V(1, 1, 1), 'Tajo', n=5, jit=.05)
    for i in range(2): P(f'Destello{i}'); [m.gema((0, 0, 0), uni(V(math.cos(a), math.sin(a), 0)), .030, .17 if j % 2 == 0 else .10, V(1, 1, 1), 'TajoB', n=4, jit=0, jit_p=0) for j, a in enumerate(np.linspace(0, 2*math.pi, 9)[:-1])]
    for i in range(5): P(f'Estrella{i}'); [m.gema((0, 0, 0), uni(V(math.cos(a), math.sin(a), 0)), .018, .052, V(1, 1, 1), 'TajoB', n=4, jit=0, jit_p=0) for a in np.linspace(math.pi/2, 2.5*math.pi, 6)[:-1]]
    for i in range(3):
        P(f'Zeta{i}'); k = .05; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.013]*4, V(1, 1, 1), 'Sueno', n=5, jit=0)
        P(f'Cora{i}'); m.loft([np.array([V(.052*(16*math.sin(t)**3)/16*f, .052*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))/16*f, z) for t in np.linspace(0, 2*math.pi, 21)[:-1]]) for f, z in ((.6, -.022), (1, -.008), (1, .008), (.6, .022))], V(1, 1, 1), 'Amor', jit=0)
    P('Admira'); m.gema((0, .055, 0), Y, .024, .062, V(1, 1, 1), 'Rabia', n=6, jit=0); m.gema((0, -.050, 0), Y, .020, .020, V(1, 1, 1), 'Rabia', n=6, jit=0)
