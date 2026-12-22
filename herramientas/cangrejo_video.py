"""Video del Cangrejo boxeador: sus técnicas de boxeo en el cuadrilátero, con saco, rivales, cámara, rótulos y sonido.

Uso: python3 herramientas/cangrejo_video.py prueba <escena> 0.5,1.2 [salida.jpg]    cuadros sueltos
     python3 herramientas/cangrejo_video.py mirar salida.jpg [escena ...]            tres cuadros chicos de cada escena
     python3 herramientas/cangrejo_video.py rodar [<escena>...]                      graba escenas (un .mp4 cada una)
     python3 herramientas/cangrejo_video.py acciones [salida.jpg]                    lámina con un cuadro de cada acción
     python3 herramientas/cangrejo_video.py junta salida.mp4                         une todo y le pone el sonido
"""
import math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
NV = nivel_de('cangrejo')
from vista import slerp
from prismas import *
from actor import ks, suave, lim, campana, vuela
from ardilla import cinta
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('CANGREJO', os.path.join(RAIZ, 'arte3d/pruebas/cangrejo/Cangrejo_boxeador.glb')); OUT = os.environ.get('SALIDA', '/tmp/cangrejo_video'); W, H, FPS = 1280, 720, 30; TAU = 2*math.pi
RING, SACO = os.path.join(OUT, 'ring.glb'), os.path.join(OUT, 'saco.glb'); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); GENTE = os.path.join(RAIZ, 'arte3d/personajes')
VIEJO = dict(ganancia=1.0, emision=.22)          # la luz de los personajes del juego

# ------------------------------------------------------------------------------ utilería
MR = 2.55          # medio ring
def hacer_ring(ruta):
    """Cuadrilátero del puerto: postes de muelle con esquineros de color, tres sogas y la lona pintada. Cada lado es una pieza (se esconde el que tapa la cámara)."""
    m = Modelo('Ring', 3); m.material('Pelo', (.5, .5, .5), rug=.85); m.material('Nuez', (.5, .5, .5), met=.35, rug=.35)
    p0, p1, p2 = (rgb(c) for c in ('#c08a57', '#8f5f38', '#5f3d24')); ro, bl, az, oro = (rgb(c) for c in ('#e4283a', '#fbf6ea', '#2f5fe0', '#f7b92a')); cl = rgb('#a9c0ee')
    m.pieza('Lona', (0, 0, 0)); e = MR - .16
    for s in (1, -1):
        m.caja(V(0, .001, s*e), X, Y, Z, (e + .035, .0028, .035), bl, b=.1); m.caja(V(s*e, .001, 0), X, Y, Z, (.035, .0028, e - .035), bl, b=.1)
    m.loft([ovalo((0, .0022, 0), X, Z, r, r, n=48, p=2) for r in (1.02, 1.08)], cl, tapas=(False, False), jit=0); m.loft([ovalo((0, .0022, 0), X, Z, r, r, n=48, p=2)[::-1] for r in (1.02, 1.08)], cl, tapas=(False, False), jit=0)
    L_ = [(X, Z), (-Z, X), (-X, -Z), (Z, -X)]          # (hacia afuera, a lo largo)
    for i, (o, d) in enumerate(L_):
        m.pieza(f'Lado{i}', (0, 0, 0)); c = o*MR + d*MR; col = (ro, bl, az, bl)[i]
        m.tubo([c - Y*.05, c + Y*.5, c + Y*1.36], [.082, .076, .070], lambda u, k, q, n: mz(p0, p1, .7*(k % 2)), n=9, jit=.08); m.loft([ovalo(c + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((1.35, .086), (1.39, .092), (1.43, .070), (1.44, .03))], [p2, p1], jit=.05)
        m.loft([ovalo(c - (o + d)*.055 + Y*y, uni(o - d), uni(o + d), .115*q, .070*q, n=10, p=2.6) for y, q in ((.30, .7), (.33, 1), (1.22, 1), (1.25, .7))], lambda u, k, q, n: col if n[1] < .6 else mz(col, bl, .3), 'Nuez', jit=.03)
        for y in (.42, .78, 1.14):
            P = [o*MR - d*MR + (d*2*MR)*u + Y*(y - .030*math.sin(math.pi*u)) for u in np.linspace(.015, .985, 15)]; m.tubo(P, [.0175]*15, {.42: az, .78: bl, 1.14: ro}[y], n=6, jit=.04)
        for u in (.33, .67):
            q = o*MR - d*MR + d*2*MR*u; m.tubo([q + Y*(1.14 - .026), q + Y*.39], [.010, .010], p0, n=5)
    m.escribir(ruta)

ANCLA = 2.12
def hacer_saco(ruta):
    """Saco de boxeo colgado de un palo de muelle. En el cuero, con tiza, la cara de un gato y la de un perro: entrena contra los dos."""
    m = Modelo('Saco', 4); m.material('Pelo', (.5, .5, .5), rug=.85); m.material('Nuez', (.5, .5, .5), met=.35, rug=.35); p0, p1, p2, s0, s1 = (rgb(c) for c in ('#c08a57', '#8f5f38', '#5f3d24', '#f0d9a4', '#c09a5c')); c0, c1, c2 = (rgb(c) for c in ('#6a4fa8', '#3c2a78', '#20153f')); oro, bl = rgb('#f7b92a'), rgb('#fbf6ea')
    m.pieza('Palo', (0, 0, 0)); a = V(0, 0, .92); m.tubo([a - Y*.02, a + Y*.8, a + Y*2.20], [.072, .064, .056], lambda u, k, q, n: mz(p0, p1, .7*(k % 2)), n=9, jit=.08); m.tubo([a + Y*2.12 + Z*.14, a + Y*2.13 - Z*.4, V(0, 2.15, -.13)], [.050, .046, .038], lambda u, k, q, n: mz(p0, p1, .7*(k % 2)), n=8, jit=.08); m.tubo([a + Y*1.70, V(0, 2.10, .46)], [.030, .028], [p1, p0], n=7)
    for t in range(4): g = TAU*(t + .5)/4; m.caja(a + V(math.cos(g)*.18, .035, math.sin(g)*.18), uni(V(math.cos(g), 0, math.sin(g))), Y, uni(V(-math.sin(g), 0, math.cos(g))), (.20, .035, .050), mz(p1, p2, .5*(t % 2)), jit=.06)
    m.tubo([V(math.cos(g)*.060, 2.14 + math.sin(g)*.062, 0) for g in np.linspace(0, TAU, 12)], [.013]*12, s0, n=5, tapas=(False, False), jit=.06)
    m.pieza('Saco', (0, ANCLA, 0), 'Palo'); m.tubo([V(0, ANCLA, 0), V(0, 1.80, 0)], [.014, .014], lambda u, k, q, n: mz(s0, s1, k % 2), n=5)
    for t in range(4): g = TAU*(t + .5)/4; m.tubo([V(0, 1.80, 0), V(math.cos(g)*.165, 1.56, math.sin(g)*.165)], [.0095, .0085], s1, n=5)
    m.gema(V(0, 1.80, 0), Y, .030, .024, oro, 'Nuez', n=8, h2=.02); m.pieza('Cuero', (0, 1.56, 0), 'Saco'); R = .188; an = lambda y, r: ovalo(V(0, y, 0), X, Z, r, r, n=18, p=2)
    m.loft([an(.470, .10), an(.478, .165), an(.500, R*.985), an(.70, R*1.02), an(.95, R*1.03), an(1.20, R), an(1.50, R*.97), an(1.545, R*.95), an(1.555, .14)], lambda u, k, q, n: mz(c1, c0, min(1, max(0, .35 + .5*n[1] + .25*(k % 3 == 0)))), 'Nuez', jit=.04)
    for y in (.56, 1.46): m.loft([an(y - .034, R*1.0), an(y - .030, R*1.05), an(y + .030, R*1.05), an(y + .034, R*1.0)], lambda u, k, q, n: oro if n[1] < .7 else mz(oro, bl, .4), 'Nuez', jit=.03)
    for g in range(4): t = TAU*g/4 + .4; d = V(math.cos(t), 0, math.sin(t)); m.tubo([d*(R*1.012) + Y*y for y in (.60, .80, 1.0, 1.20, 1.42)], [.0048]*5, c2, n=4)
    def tiza(P, cen, ancho=.0085): m.trazo([(lambda q: (q[0] + q[1]*.012, q[1]))(m.pegar(['Cuero'], [V(math.sin(cen + x/R)*.6, y, -math.cos(cen + x/R)*.6)], [V(-math.sin(cen + x/R), 0, math.cos(cen + x/R))], .9)[0]) for x, y in P], ancho, .0025, bl, 'Pelo', perfil=lambda u: .75 + .25*math.sin(9*u))
    for cen, perro in ((-.95, False), (.95, True)):          # de un lado el gato, del otro el perro
        y0 = 1.06; r = .095; tiza([(r*math.cos(t), y0 + r*.92*math.sin(t)) for t in np.linspace(0, TAU, 15)], cen)
        for s in (1, -1):
            tiza([(s*.038, y0 + .010), (s*.056, y0 + .038)], cen, .007); tiza([(s*.038, y0 + .038), (s*.056, y0 + .010)], cen, .007)
            if perro: tiza([(s*.070, y0 + .066), (s*.128, y0 + .058), (s*.120, y0 - .020), (s*.094, y0 + .010)], cen)
            else: tiza([(s*.084, y0 + .040), (s*.086, y0 + .150), (s*.030, y0 + .088)], cen); [tiza([(s*.050, y0 - .024 - .014*q), (s*.140, y0 - .010 - .030*q)], cen, .005) for q in (0, 1)]
        tiza([(-.012, y0 - .012), (.012, y0 - .012)], cen, .009); tiza([(-.034, y0 - .050), (0, y0 - .034), (.034, y0 - .050)], cen, .006)
    m.hornear_luz(dist=.3, minimo=.5, gama=.9, tinte=(1, .94, .9)); m.escribir(ruta)
def bamboleo(t, golpes, f=.78, ap=1.05):
    """Cuánto se inclina el saco: [(segundo, para atrás, para el lado)] en grados."""
    x = z = 0.0
    for a, fx, fz in golpes:
        if t >= a: q = math.exp(-ap*(t - a))*math.sin(TAU*f*(t - a)); x += fx*q; z += fz*q
    return x, z

# ------------------------------------------------------------------------------ guion
def C(t, giro, alt, dist, x, y, z, f='s'): return (t, np.array([giro, alt, dist, x, y, z], float), f)
E = lambda texto, clip, dur, *cam, **k: dict(texto=texto, clip=clip, dur=dur, cam=cam, **k)
def saco(x, z, golpes, **k): return dict(p=(x, z), golpes=golpes, **k)

HUSKY, MAIN = 'perro_husky_siberiano', 'gato_maine_coon'
def rival(quien, z, pasos, x=0.0, vuelo=None, embiste=.12):
    """Un personaje del juego enfrente. pasos: [(segundo, pose)]; vuelo: (segundo, velocidad, giros por segundo) cuando lo mandan a volar."""
    def f(t):
        p = [q for a, q in pasos if t >= a - 1e-6][-1]; ult = [a for a, q in pasos if t >= a - 1e-6][-1]; at = p and (p.endswith('2') or p.endswith('zarpazo1') and quien == HUSKY); dz = -embiste*math.exp(-5*(t - ult)) if at and ult > 0 else 0.0; M = np.eye(4); M[:3, :3] = ry(math.pi); M[:3, 3] = (x, 0, z + dz)
        if vuelo and t >= vuelo[0]:
            t0, v, w = vuelo; q = vuela(t, t0, (x, .95, z), v, g=7.6, rebota=.26, piso=.34, giro_=(0, 0, 0), roce=.62); T = t - t0; ai = 2*v[1]/7.6 + .25; an = -90*w*min(1.0, T/ai) if w < 1.5 else -(360*(w - .25))*min(1.0, T/ai); R = ry(math.pi) @ giro(x=an); M[:3, :3] = R; M[:3, 3] = q[0] - R @ V(0, .95, 0) + V(0, .0, 0)
        return quien, p, M
    return f
ESCENAS = [
    E('Sale de la arena', 'Sale', 2.1, C(0, -14, 7, 2.5, 0, .22, .05), C(.90, -6, 6, 2.1, 0, .20, .05), C(1.14, -14, 4, 4.5, 0, .94, .05, 'd'), C(2.1, -18, 6, 4.1, 0, .72, .05), titulo=True, tiembla=[(1.04, .020), (1.52, .014)], ring=False),
    E('En guardia: nunca se queda quieto', 'Idle_loop', 3.2, C(0, -18, 6, 4.1, 0, .72, .05), C(3.2, 20, 5, 3.8, 0, .72, .08), titulo=True),
    E('¡Suena la campana!', 'Te_vio', 1.8, C(0, -4, 4, 3.9, 0, .78, .05), C(.60, -2, 3, 3.7, 0, .78, .1), C(1.10, 0, 3, 3.1, 0, .82, .1), C(1.8, 6, 4, 3.6, 0, .74, .1), tiembla=[(.74, .008), (1.04, .014)]),
    E('Jab', 'Jab', 1.50, C(0, -64, 7, 4.5, 0, .82, .66), C(1.5, -56, 7, 4.3, 0, .82, .68), rep=.74, saco=saco(-.03, 1.485, [(.195, 7, 0), (.935, 9, 0)]), corte=True),
    E('Uno-dos', 'Uno_dos', 1.45, C(0, -54, 7, 4.4, 0, .82, .68), C(.40, -56, 7, 4.2, 0, .84, .70), C(.60, -60, 7, 4.5, 0, .84, .80, 'd'), C(1.45, -58, 7, 4.5, 0, .82, .74), saco=saco(.05, 1.50, [(.185, 6, 0), (.465, 21, 0)]), tiembla=(.465, .014)),
    E('Gancho', 'Gancho', 1.40, C(0, 66, 9, 4.3, 0, .84, .46), C(.42, 60, 9, 4.0, 0, .86, .48), C(1.4, 54, 10, 4.4, 0, .84, .48), saco=saco(-.175, 1.02, [(.435, 6, 25)]), tiembla=(.435, .014), corte=True),
    E('Uppercut', 'Uppercut', 1.60, C(0, -52, 6, 4.3, 0, .84, .44), C(.40, -56, 5, 4.0, 0, .72, .46), C(.62, -58, 4, 4.5, 0, .98, .46, 'd'), C(1.6, -50, 6, 4.4, 0, .84, .46), saco=saco(.10, 1.03, [(.545, 24, -4)]), tiembla=(.545, .018), corte=True),
    E('Gancho al hígado', 'Higado', 1.45, C(0, 44, 8, 4.2, 0, .74, .42), C(.45, 38, 7, 3.8, 0, .66, .46), C(1.45, 48, 8, 4.3, 0, .74, .46), saco=saco(-.27, 1.03, [(.445, 9, 24)]), tiembla=(.445, .015), corte=True),
    E('Péndulo con ganchos', 'Pendulo', 2.95, C(0, 146, 15, 4.5, 0, .84, .46), C(2.95, 196, 15, 4.4, 0, .84, .46), saco=saco(.02, 1.06, [(.665, 4, 20), (1.365, 4, -27), (2.045, 4, 26), (2.415, 5, -34)]), tiembla=[(.665, .010), (1.365, .010), (2.045, .010), (2.415, .016)], corte=True),
    E('La combinación completa', 'Combo', 2.90, C(0, -58, 7, 4.5, 0, .82, .70), C(.95, -52, 7, 4.3, 0, .82, .82), C(1.55, -46, 6, 4.1, 0, .76, .82), C(1.80, -50, 4, 4.9, 0, 1.18, .84, 'd'), C(2.9, -40, 6, 4.6, 0, .92, .62), saco=saco(.02, 1.50, [(.185, 6, 0), (.435, 7, 0), (.695, 17, 0), (1.075, 4, 24)], corta=1.725), tiembla=[(.695, .010), (1.075, .012), (1.725, .030)], corte=True),
    E('Esquiva... y te dice que no', 'Esquivas', 2.60, C(0, 158, 13, 4.5, 0, .92, .46), C(1.42, 176, 13, 4.3, 0, .90, .46), C(1.45, -14, 4, 3.1, .02, .92, .10, 'p'), C(2.6, -4, 4, 2.9, .02, .92, .10), rival=rival(HUSKY, 1.20, [(0, 'cuerpo_quieto'), (.20, 'cuerpo_zarpazo2'), (.44, 'cuerpo_quieto'), (.58, 'cuerpo_zarpazo1'), (.82, 'cuerpo_quieto'), (.98, 'cuerpo_zarpazo2'), (1.24, 'cuerpo_quieto'), (1.43, None)], embiste=.26), corte=True),
    E('Guardia cerrada', 'Cubre', 1.80, C(0, -80, 6, 4.4, 0, .88, .60), C(1.8, -66, 6, 4.1, 0, .88, .50), rival=rival(HUSKY, 1.38, [(0, 'cuerpo_quieto'), (.38, 'cuerpo_zarpazo2'), (.72, 'cuerpo_zarpazo1'), (1.06, 'cuerpo_zarpazo2'), (1.34, 'cuerpo_quieto')], embiste=.20), tiembla=[(.40, .007), (.74, .007), (1.08, .009)], corte=True),
    E('Contragolpe', 'Contragolpe', 1.75, C(0, -58, 8, 5.0, 0, .92, .76), C(.45, -56, 8, 4.8, 0, .90, .76), C(.80, -60, 8, 6.3, 0, 1.12, 1.35, 'd'), C(1.75, -54, 10, 6.8, 0, .92, 2.15), rival=rival(MAIN, 1.62, [(0, 'ataque1'), (.15, 'ataque2'), (.50, 'quieto')], vuelo=(.66, V(.10, 3.4, 3.1), 1.0), embiste=.18), tiembla=(.65, .026), corte=True),
    E('Avanza sin cruzar los pies', 'Caminar_loop', 1.80, C(0, -72, 6, 4.1, 0, .70, .05), C(1.8, -52, 6, 3.9, 0, .70, .05), vel=.90, ring=False, corte=True),
    E('Te rodea', 'Lateral_loop', 1.68, C(0, -8, 7, 4.1, 0, .70, .05), C(1.68, 14, 7, 3.9, 0, .70, .05), velx=.80, ring=False, corte=True),
    E('Corre de lado, como cangrejo', 'Correr_loop', 1.86, C(0, -78, 6, 4.4, 0, .68, .05), C(1.86, -44, 7, 4.2, 0, .68, .05), vel=2.30, ring=False, corte=True),
    E('El cambio de pies', 'Cambio_de_pies', 2.10, C(0, -8, 5, 3.9, 0, .72, 0), C(.8, -4, 2, 3.0, 0, .46, 0), C(1.4, 2, 3, 3.3, 0, .60, 0), C(2.1, 6, 5, 3.9, 0, .74, .05), corte=True),
    E('Salta la cuerda', 'Cuerda_loop', 2.40, C(0, -26, 5, 4.5, 0, .84, .05), C(2.4, -6, 4, 4.3, 0, .84, .05), corte=True),
    E('Hace sombra', 'Sombra', 3.60, C(0, 16, 6, 4.3, 0, .80, .16), C(1.3, -14, 6, 4.3, 0, .80, .2), C(2.4, -34, 5, 4.2, 0, .78, .2), C(3.6, -42, 5, 4.4, 0, .86, .2), corte=True),
    E('Descansa entre rounds', 'Esquina_loop', 3.20, C(0, -58, 9, 4.0, 0, .58, .12), C(3.2, -38, 8, 3.6, 0, .60, .12), corte=True),
    E('Te provoca', 'Provoca', 2.70, C(0, -12, 4, 3.8, 0, .74, .08), C(.6, -10, 3, 3.1, 0, .82, .1), C(1.4, 4, 3, 3.3, 0, .84, .1), C(2.7, 8, 4, 3.7, 0, .74, .08), corte=True),
    E('Afloja los hombros', 'Afloja', 2.80, C(0, 10, 5, 3.8, 0, .74, .05), C(2.8, -8, 4, 3.6, 0, .76, .05), corte=True),
    E('Le pegan fuerte... y aguanta', 'Golpe_fuerte', 1.90, C(0, -34, 6, 4.2, 0, .76, -.04), C(.7, -22, 5, 3.5, 0, .82, -.08), C(1.9, -14, 5, 3.8, 0, .76, 0), tiembla=(0, .022), corte=True),
    E('Piernas de gelatina', 'Aturdido_loop', 2.40, C(0, -14, 5, 3.9, 0, .74, .05), C(2.4, 10, 4, 3.6, 0, .78, .05), corte=True),
    E('A los ocho está de pie', 'Cuenta', 3.90, C(0, -36, 8, 4.2, 0, .72, .05), C(.62, -34, 9, 3.6, 0, .48, .08), C(2.0, -24, 6, 3.0, 0, .50, .10), C(2.6, -20, 4, 3.4, 0, .66, .08), C(3.9, -10, 4, 3.8, 0, .76, .08), tiembla=[(0, .018), (.62, .018)], cuenta=(.78, .185), corte=True),
    E('¡Campeón!', 'Victoria', 4.20, C(0, -10, 4, 4.3, 0, .84, .05), C(.5, -8, 1, 4.8, 0, 1.06, 0), C(1.6, -4, 3, 3.8, 0, .82, .05), C(2.1, 0, 1, 4.4, 0, 1.06, .05), C(3.0, 6, 2, 4.0, 0, 1.06, .05), C(3.5, 6, 3, 3.0, 0, .88, .08), C(4.2, 4, 4, 3.6, 0, .76, .08), corte=True),
    E('Nocaut: tiran la toalla', 'Muerte', 3.60, C(0, -40, 7, 4.6, 0, .78, 0), C(1.1, -48, 9, 4.6, 0, .70, -.1), C(1.7, 34, 26, 4.6, 0, .32, -.42, 's'), C(3.6, 26, 30, 3.9, 0, .30, -.50), tiembla=[(0, .026), (1.62, .030)], corte=True),
    E('', 'Nocaut_loop', 2.20, C(0, 26, 30, 3.9, 0, .30, -.50), C(2.2, 14, 36, 3.5, 0, .30, -.56), pegado=True, apaga=.9),
]

class Rodaje:
    MEZCLA = .14
    def __init__(s, i):
        os.makedirs(OUT, exist_ok=True); s.i, s.e, s.a = i, ESCENAS[i], Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .6; s.g = {}
        for f, r in ((hacer_ring, RING), (hacer_saco, SACO)):
            if not os.path.exists(r): f(r)
        s.ring, s.saco = Escena(RING), Escena(SACO); s.ixs = {n['name']: k for k, n in enumerate(s.saco.nodos)}; s.T = s.R = None
        if s.e['texto']: s.R = pastilla(f"{sum(1 for q in ESCENAS[:i + 1] if q['texto']):02d}", s.e['texto'])
        T = Image.new('RGBA', (1000, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), NV, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(NV, font=f) + 26, 4), 'CANGREJO BOXEADOR', font=f, fill=(*CLARO, 255)); s.T = np.array(T); s.N = {}

    def _loc(s, e, t): t = t % e['rep'] if e.get('rep') and t < 2*e['rep'] else t; d = s.a.duracion(e['clip']); return s.a.locales(e['clip'], t % d if e['clip'].endswith('_loop') else min(d, max(0, t)))
    def pose(s, t):
        L = s._loc(s.e, t); f = t/s.MEZCLA
        if s.i and not s.e.get('corte') and not s.e.get('pegado') and f < 1: a = ESCENAS[s.i - 1]; A = s._loc(a, a['dur'] + t); f = suave(f); L = {k: [A[k][0]*(1 - f) + L[k][0]*f, slerp(A[k][1], L[k][1], f), A[k][2]*(1 - f) + L[k][2]*f] for k in L}
        return s.a.componer(L)
    def cam(s, t):
        v = ks(t, *s.e['cam']); q = s.e.get('tiembla', []); q = [q] if isinstance(q, tuple) else q; dy = dx = 0.0
        for a, am in q:
            if t >= a: u = t - a; dy += am*math.exp(-9*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-9*u)*math.sin(u*57)
        return dict(giro=math.radians(v[0]), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5])), v[0]
    def _saco(s, t):
        q = s.e['saco']; x, z = q['p']; L = s.saco.locales(None, 0); bx, bz = bamboleo(t, q['golpes']); b2, b3 = bamboleo(t - .07, q['golpes'], 1.9, 2.6); cu = q.get('corta'); k = max([campana(t, a + .02, .06) for a, *_ in q['golpes']] + [0.0])
        L[s.ixs['Saco']][1] = cuat(giro(bx if cu is None or t < cu else 9*math.exp(-1.6*(t - cu))*math.sin(9*(t - cu)), 0, -bz*0 + 0)); L[s.ixs['Saco']][1] = cuat(giro(-bx if False else -0 + -(-bx), 0, 0) @ giro(0, 0, bz) if cu is None or t < cu else giro(8*math.exp(-1.6*(t - cu))*math.sin(9*(t - cu)), 0, 6*math.exp(-1.6*(t - cu))*math.sin(7*(t - cu)))); L[s.ixs['Cuero']][1] = cuat(giro(-.35*b2, 0, -.35*b3)); L[s.ixs['Cuero']][2] = np.array([1 + .05*k, 1 - .05*k, 1 - .07*k])
        M = np.eye(4); M[:3, 3] = (x, 0, z); G = {j: M @ v for j, v in s.saco.componer(L).items()}
        if cu is not None and t >= cu: u = t - cu; j = s.ixs['Cuero']; R = giro(-560*u, 60*u, 200*u); N = np.eye(4); N[:3, :3] = R; c = V(x, 1.0, z) + V(.35*u, 7.2*u - 5.4*u*u, 3.4*u); N[:3, 3] = c - R @ V(0, 1.02, 0) + R @ V(0, 1.56, 0); G[j] = N
        return s.st.triangulos(s.saco, G, **LUZ_JUEGO)
    def _gente(s, t):
        q, p, M = s.e['rival'](t)
        if p is None: return tuple(np.zeros((0, *x), np.float64) for x in ((3, 3), (3,), (3,), ()))
        r = os.path.join(GENTE, q, p + '.glb'); g = s.g.setdefault(r, None) or s.g.__setitem__(r, Escena(r)) or s.g[r]; return s.st.sobre_piso(s.st.triangulos(g, {k: M @ v for k, v in g.pose(None, 0).items()}, **VIEJO))
    def avance(s, t): v = s.e.get('vel', 0); return v*t
    def cuadro(s, t):
        e = s.e; c, g = s.cam(t); f = c['foco']; T = [s.st.sobre_piso(s.st.triangulos(s.a, s.pose(t), **LUZ_JUEGO))]
        if e.get('ring', True): d = V(math.sin(math.radians(g)), 0, math.cos(math.radians(g))); T.append(s.st.triangulos(s.ring, s.ring.pose(None, 0), ocultar=[f'Lado{i}' for i, o in enumerate((X, -Z, -X, Z)) if np.dot(o, d) > .30], **LUZ_JUEGO))
        if 'saco' in e: T.append(s._saco(t))
        if 'rival' in e: T.append(s._gente(t))
        U = s.st.dibujar(T, camara(**c), fov=26, amb=taller(g, 40, 44, True), corre=(-e.get('velx', 0)*t*-1, s.avance(t)), centro=(f[0], .6, f[2]), radio=2.7 if c['distancia'] < 4.6 else 3.3, vineta=.26, glow=1.0)
        if e.get('titulo'): s._pega(U, s.T, 32, 26, (1 - suave((t - 2.6)/.5)) if s.i else suave((t - .1)/.3))
        if e.get('cuenta'): s._cuenta(U, t, *e['cuenta'])
        if s.R is not None: s._pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else suave((t + .05)/.16))*(1 - suave((t - e['dur'] + .12)/.12)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
    def _cuenta(s, U, t, t0, paso):
        """La cuenta del árbitro, en grande: del uno al ocho."""
        k = int((t - t0)/paso)
        if t < t0 or k > 7:
            if k > 7 and t < t0 + 8*paso + .30: k = 7
            else: return
        u = (t - t0 - k*paso)/paso; n = k + 1
        if n not in s.N: im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((150, 150), str(n), font=letra(230, 900), fill=(*(ORO if n < 8 else (255, 84, 70)), 255), anchor='mm', stroke_width=10, stroke_fill=(20, 24, 38, 255)); s.N[n] = np.array(im)
        e = 1.0 + .35*max(0, 1 - u*3.2); q = cv2.resize(s.N[n], None, fx=e, fy=e, interpolation=cv2.INTER_LINEAR); h, w = q.shape[:2]; x, y = 1050 - w//2, 210 - h//2; s._pega(U, q[max(0, -y):, :W - x], x, max(0, y), 1.0 if k < 7 or u < 1.2 else max(0, 1 - (u - 1.2)*3))
    @staticmethod
    def _pega(U, R, x, y, a):
        if a <= .004: return
        h, w = R.shape[:2]; q = U[y:y + h, x:x + w].astype(np.float32); k = R[..., 3:].astype(np.float32)/255*a; U[y:y + h, x:x + w] = (q*(1 - k) + R[..., :3]*k + .5).astype(np.uint8)

def pastilla(n, tx):
    p = letra(27, 600); d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(n, font=letra(24, 800)), d.textlength(tx, font=p); w, h = int(w1 + w2 + 62), 48; k = 4; R = Image.new('RGBA', (w, h), (22, 25, 38, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=222); R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(R); d.text((22, h/2), n, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 14, h/2), tx, font=p, fill=(247, 245, 252, 255), anchor='lm'); return np.array(R)
def cuadros(i): return int(round(ESCENAS[i]['dur']*FPS))
def rodar(i):
    r = Rodaje(i); fin, tmp = f'{OUT}/escena_{i:02d}.mp4', f'{OUT}/escena_{i:02d}.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(cuadros(i)): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, fin); print('escena', i, ESCENAS[i]['texto'], cuadros(i), 'cuadros', flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prueba':
        r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; c = min(3, len(ims)); o = Image.new('RGB', (W*c, H*math.ceil(len(ims)/c)))
        for k, q in enumerate(ims): o.paste(q, ((k % c)*W, (k//c)*H))
        o.save(a[3] if len(a) > 3 else f'{OUT}/prueba_{a[1]}.jpg', quality=88)
    elif a[0] == 'mirar':          # tres cuadros chicos de cada escena
        L = [int(i) for i in a[2:]] or range(len(ESCENAS)); w, h = 400, 225; o = Image.new('RGB', (w*6, h*math.ceil(len(L)/2)))
        for j, i in enumerate(L):
            r = Rodaje(i); M = r.e.get('mira', (.16, .45, .84))
            for k, u in enumerate(M): o.paste(Image.fromarray(r.cuadro(u*r.e['dur'])).resize((w, h), Image.LANCZOS), (((j % 2)*3 + k)*w, (j//2)*h))
        o.save(a[1], quality=88)
    elif a[0] == 'acciones':
        Q = [(0, 1.32), (2, 1.07), (3, .215), (4, .50), (5, .47), (6, .66), (7, .47), (8, 2.07), (9, 1.80), (10, .32), (11, .43), (12, .98), (13, .20), (15, .20), (16, .95), (17, .62), (18, 3.02), (19, 1.6), (20, .66), (22, .30), (23, .9), (24, 1.80), (25, .56), (25, 2.45), (26, 3.35)]
        L = Lamina(2400, 1604, NV, 'CANGREJO BOXEADOR', 'así boxea'); w, h = 456, 274; tx = {0: 'sale de la arena', 2: '¡suena la campana!', 9: 'la combinación completa', 10: 'esquiva', 13: 'avanza', 15: 'corre de lado', 22: 'le pegan fuerte', 25: '¡campeón!'}
        for k, (i, t) in enumerate(Q):
            r = Rodaje(i); r.R = None; r.e = dict(r.e, titulo=False, apaga=None); n = 'su cinturón' if k == 23 else tx.get(i, r.e['texto'][0].lower() + r.e['texto'][1:]); im = Image.fromarray(r.cuadro(t)); L.panel(20 + (k % 5)*(w + 20), 140 + (k//5)*(h + 18), w, h, im.crop((40, 0, 1240, 720)), n, tam=26)
        L.guardar(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/cangrejo_boxeador_acciones.jpg'))
    elif a[0] == 'rodar': [rodar(int(i)) for i in (a[1:] or range(len(ESCENAS)))]
    elif a[0] == 'junta': import cangrejo_sonido as S; S.junta(a[1])
