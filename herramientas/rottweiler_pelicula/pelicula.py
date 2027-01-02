"""La película del Rottweiler berserker, filmada en su fragua con la luz de pantera_luz.py: sin Godot y sin nada subido.

    python3 pelicula.py mirar 4 salida.jpg [escenas]        cuadros chicos de cada escena
    python3 pelicula.py prueba <escena> 0.5,1.2 salida.jpg  cuadros enteros
    python3 pelicula.py rodar [escenas] | junta salida.mp4 [pelea|vida]
Una escena es una animación (o varias seguidas) con una o más tomas. Cada toma mueve la cámara por puntos C(segundo, giro, altura, distancia, x, y, z).
"""
import math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.realpath(__file__)); HERR = os.environ.get('HERR', os.path.dirname(AQUI)); [sys.path.insert(0, q) for q in (os.path.join(HERR, 'rottweiler_boceto'), HERR, AQUI)]
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import pelicula_cosas as CO, fragua as FR, pantera_luz as L, estudio
from pelicula_cosas import ry, rz, V, f32
from prismas import curva, suave
OUT = os.environ.get('SALIDA', '/tmp/rottweiler/video'); GLB = os.environ.get('GLB', '/tmp/rottweiler/vivo.glb'); W, H, FPS = 1280, 720, 30; ESC = 1/.78; FUENTES = os.path.join(AQUI, '..', '..', 'juego', 'fuentes')
L.MATERIALES.update(PeloF=L.MATERIALES['Pelo'], Polvo=(.95, 0, 0, .3, .1, 0, 0, .05, 8, 0), Humo=(.95, 0, 0, .3, .1, 0, 0, .05, 8, .15), Llama=(.9, 0, 0, .3, 0, 0, 0, 0, 1, 0))
ORO, BRASA, CLARO = (246, 184, 84), (255, 122, 38), (244, 234, 220); RAMA = dict(HACHAS=(236, 74, 40), FURIA=(255, 138, 30), AGUANTE=(150, 170, 200))
def letra(n, t, p=None):
    f = ImageFont.truetype(os.path.join(FUENTES, n), t)
    if p: f.set_variation_by_axes([p])
    return f
def C(t, g, a, d, x, y, z): return (t, (g, a, d, x, y, z))
def E_(texto, clip, t0, t1, *tomas, lu=(0, 0, 0), rama='', mu=None, fre=(), tie=(), gol=(), lz=None, nota='', fondo='fragua', extra=None, parte='pelea', **k):
    """clip: nombre o [(nombre, segundos)] seguidos. lu: dónde está parado y hacia dónde mira (x, z, giro) o una función del segundo. mu(t, dt): el muñeco. fre: instantes que se congelan [(segundo, cuánto)].
    tie: temblores de la cámara [(segundo, fuerza)]. gol: golpes [(segundo, 'fierro'|'paja'|'piso', fuerza[, lugar, hacia])]."""
    return dict(texto=texto, clip=clip if isinstance(clip, list) else [(clip, 1e9)], t0=t0, t1=t1, tomas=[list(q) for q in tomas], lu=lu, rama=rama, mu=mu, fre=list(fre), tie=list(tie), gol=list(gol), lz=lz or {}, nota=nota, fondo=fondo, extra=extra, parte=parte, **k)
def ade(lu, d, lado=0.0, y=0.0): a = math.radians(lu[2]); return V(lu[0] + math.sin(a)*d + math.cos(a)*lado, y, lu[1] + math.cos(a)*d - math.sin(a)*lado)          # un punto delante de él
def hacia(lu, x=0.0): a = math.radians(lu[2]); return np.array([math.sin(a) + x*math.cos(a), math.cos(a) - x*math.sin(a)])
def MU(lu, d=1.45, golpes=(), vuelan=None, faltan=(), lado=0.0, g=0.0, **k):
    """Un muñeco delante de él. golpes: [(segundo, para qué lado, grados)], en las direcciones de él."""
    p = ade(lu, d, lado); G_ = [(h, hacia(lu, x), q) for h, x, q in golpes]; a = math.radians(lu[2]); de = lambda v: (v[2]*math.sin(a) + v[0]*math.cos(a), v[1], v[2]*math.cos(a) - v[0]*math.sin(a)); vu = {n: (h, de(v), gi) for n, (h, v, gi) in (vuelan or {}).items()}; return lambda t, dt: CO.muneco(t, dt, p, lu[2]*(-.25) + g, G_, vu, faltan, **k)          # le muestra la cara a la cámara
def varios(*F): return lambda t, dt: [q for f in F for q in f(t, dt)]

# ------------------------------------------------------------------------------ el guion
def guion():
    P1, P2 = .144, .496; A = (-.72, .35, 66); B = (.72, .35, -66); N0 = (0, .15, 0); F_ = 'fierro'
    corre = lambda t: (-2.9 + 3.85*t, .45, 90); camina = lambda t: (.0, -1.05 + 1.28*t, 0); cae = lambda t: (-2.25 + 1.75*suave((t - .10)/.35), .35, 78)
    def vuela_entero(t):          # el cabezazo: se va con poste y todo
        u = t - .205
        return None if u <= 0 else (CO.R_eje(V(0, 0, -1), 5.2*u) @ CO.R_eje(V(1, 0, 0), 1.6*u), V(5.6*u, 3.7*u - 4.9*u*u, 1.2*u))
    def salta(k, h=.205, v=2.3):          # el pisotón: saltan en su sitio
        def f(t):
            u = t - h; T = 2*v/9.8; y = v*u - 4.9*u*u if 0 < u < T else 0.0; return None if u <= 0 else (rz(k*14*math.sin(min(1, u/T)*math.pi)) @ ry(k*30*min(1, u/T)), V(0, y, 0))
        return f
    tres = [(-1.52, .05, -1), (1.55, .10, 1), (.95, -1.25, 0)]
    def ronda(t, dt):
        S = []
        for i, (x, z, sx) in enumerate(((1.45, .62, 1), (-1.50, .50, -1), (.55, -1.20, 0))): h = (.200, .450, .320)[i]; d = np.array([x, z])/math.hypot(x, z); S += CO.muneco(t, dt, (x, 0, z + .15), math.degrees(math.atan2(-x, -z)), [(h, d, 30), (h + .25, d, 24)], {'Olla': (h, (d[0]*2.4 + .8, 3.6, d[1]*2.0), (300, 200, 500)), ('BrazoA' if i % 2 else 'BrazoB'): (h + .25, (d[0]*2.8, 2.6, d[1]*2.4), (200, 500, 300))})
        return S
    def sega(t, dt): return [q for i, (x, d, h) in enumerate(((-.02, 1.52, .215), (.92, 1.30, .180))) for q in MU(A, d, [(h, -.8, 58)], {'Olla': (h, (-1.0, 3.2, 2.0), (200, 400, 300)), 'Cuerpo': (h, (.2 + .4*i, 1.7, 2.6), (0, 90, 240)), 'Cabeza': (h, (.6 + .3*i, 2.8, 1.9), (100, 200, 300)), 'BrazoA': (h, (.2, 1.8, 2.4), (200, 400, 100)), 'BrazoB': (h, (.9, 2.6, 1.6), (300, 200, 100))}, lado=x, g=-14 + 30*i)(t, dt)]
    def pisa(t, dt): return [q for x, z, sx in tres for q in CO.muneco(t, dt, (x, 0, z), -18*sx, [(.205 + .47, np.array([.5*sx + .1, .6]), 18)], {'Olla': (.205, (sx*1.1, 4.4, .4), (300, 100, 400))}, entero=salta(sx or .5))]
    lejos = lambda t: 1.0*suave((t - .16)/.1)
    def huye(t, dt): g = 175*suave((t - .45)/.75); p = ade(A, 1.75); return CO.muneco(t, dt, p + V(.30*suave((t - .5)/.7), 0, .05), -30 + g*.72, [(.16, hacia(A), 13)], tiembla=lejos)
    hierro = lambda t, dt: virotes(t, dt, ((.42, (.34, 1.20, .84)), (.67, (-.32, 1.18, .88)), (.89, (.02, 1.02, .92))))
    return [
        E_('', 'Idle_loop', 2.10, 5.50, [C(2.10, -20, -4, 6.2, -1.05, 1.36, .15), C(5.50, -7, -5, 4.0, -.78, 1.64, .15)], lu=N0, titulo=True, tie=[(3.42, .10), (3.80, .10)]),
        E_('Pesa. No se apura nunca', 'Caminar_loop', 0, 1.92, [C(0, 9, -5, 5.6, 0, 1.10, 0), C(1.92, 5, -6, 4.5, 0, 1.30, .75)], lu=camina, tie=[(.06, .10), (.54, .10), (1.02, .12), (1.50, .14)]),
        E_('Avisa. Uno... dos... tres', 'Enojo', .22, 2.42, [C(.22, 22, 0, 4.8, .12, 1.22, .15), C(1.30, 14, -2, 4.3, .10, 1.32, .15), C(1.52, 10, -4, 3.7, .02, 1.56, .15), C(2.42, 4, -5, 3.3, 0, 1.70, .15)], lu=N0, tie=[(.46, .25), (.90, .45), (1.36, .9), (1.52, .5)], fre=[(1.36, .06)], gol=[(1.36, 'piso', .8, None, None)]),
        E_('Corre como toro', 'Correr_loop', 0, 1.90, [C(0, 13, 1, 5.3, -2.1, 1.05, .45), C(.95, 17, 0, 5.0, 1.45, 1.08, .45), C(1.90, 24, -1, 4.8, 5.0, 1.12, .45)], lu=corre, sigue=True, lz=dict(frente=4.2, luna=2.4), tie=[(q, .10) for q in (.10, .39, .68, .97, 1.26, 1.55)]),
        E_('Pega como en el yunque', [('Ataque1', .80), ('Ataque2', .80), ('Ataque3', .95)], 0, 2.42, [C(0, -10, 3, 5.0, 0, 1.12, .45), C(1.55, 4, 2, 4.7, .06, 1.12, .45), C(2.42, 10, 0, 4.6, .12, 1.02, .45)], lu=A, fre=[(P1, .03), (P2, .05), (.80 + P1, .03), (.80 + P2, .05), (1.60 + P2, .10)], tie=[(P1, .3), (P2, .4), (.80 + P1, .3), (.80 + P2, .4), (1.6 + P1, .3), (1.6 + P2, 1.0)], gol=[(P1, F_, .8), (P2, F_, .9), (.8 + P1, F_, .8), (.8 + P2, F_, .9), (1.6 + P1, F_, .7), (1.6 + P2, F_, 1.4), (1.6 + P2, 'piso', .8, ade(A, 1.2), None)],
           mu=MU(A, 1.50, [(P1, .3, 22), (P2, -.3, 26), (.8 + P1, 0, 22), (.8 + P2, .4, 26), (1.6 + P1, 0, -20), (1.6 + P2, 0, 34)], {'Olla': (1.6 + P1, (.5, 5.2, .5), (300, 120, 500))})),
        # ---- hachas
        E_('Doble hachazo', 'Doble_hachazo', 0, .95, [C(0, 8, 3, 4.9, 0, 1.12, .45), C(.40, 0, 0, 4.2, -.06, 1.05, .45), C(.95, -6, 0, 4.5, -.06, 1.05, .45)], lu=B, rama='HACHAS', fre=[(.20, .05), (.40, .10)], tie=[(.20, .4), (.40, .9)], gol=[(.20, F_, 1.0), (.40, F_, 1.5), (.402, 'piso', .6, ade(B, 1.2), None)], mu=MU(B, 1.50, [(.20, .4, 26), (.40, -.4, 38)], {'BrazoA': (.20, (1.6, 2.4, 1.0), (200, 300, 500)), 'BrazoB': (.40, (-1.6, 3.0, 1.6), (300, 500, 100))}, ('Olla',))),
        E_('Torbellino de hachas', 'Torbellino', 0, 1.15, [C(0, -18, 14, 6.4, 0, 1.05, .15), C(.70, 6, 17, 6.0, 0, 1.0, .15), C(1.15, 14, 9, 5.2, .10, 1.0, .30)], lu=(0, .15, 0), rama='HACHAS', fre=[(.812, .08)], tie=[(.20, .3), (.45, .3), (.70, .3), (.812, .8)], gol=[(.20, F_, .7), (.45, F_, .7), (.70, F_, .7), (.812, F_, 1.2)], mu=ronda),
        E_('Hachazo de lado', 'De_lado', 0, 1.0, [C(0, 4, 5, 5.4, .10, 1.0, .45), C(.30, -6, 2, 5.0, .15, .95, .45), C(1.0, -14, 1, 5.2, .15, .95, .45)], lu=A, rama='HACHAS', fre=[(.215, .10)], tie=[(.205, .8)], gol=[(.175, F_, .8), (.215, F_, 1.1), (.255, F_, .8)], mu=sega),
        E_('Hacha voladora', 'Voladora', 0, 1.34, [C(0, 10, 3, 6.6, .10, 1.20, .35), C(.24, 4, 2, 7.0, .20, 1.20, .35), C(.93, -2, 2, 6.8, -.10, 1.20, .35), C(1.34, -8, 1, 5.6, -.9, 1.20, .35)], lu=(-2.55, .35, 84), rama='HACHAS', fre=[(.563, .10)], tie=[(.563, .7), (.934, .3)], gol=[(.563, F_, 1.4, 'hacha', None)], mu=MU((-2.55, .35, 84), 5.05, [(.563, 0, 42)], {'Cabeza': (.563, (.4, 4.6, 1.9), (420, 60, 80)), 'Olla': (.563, (-.6, 5.4, 1.4), (200, 300, 600))}, ('BrazoA',))),
        E_('Ejecutar', 'Ejecutar', 0, 1.32, [C(0, 14, -3, 4.8, .06, 1.35, .45), C(.40, 8, -6, 4.4, .04, 1.45, .45), C(.52, 6, 0, 4.4, .12, 1.0, .45), C(1.32, -2, 0, 4.0, .10, .98, .45)], lu=A, rama='HACHAS', fre=[(.38, .22), (.45, .16)], tie=[(.45, 1.5)], gol=[(.45, F_, 2.2), (.45, 'piso', 1.2, ade(A, 1.25), None)], mu=MU(A, 1.45, [(.45, 0, 50)], {'Cuerpo': (.452, (.7, 2.2, 2.6), (60, 40, 260)), 'Cabeza': (.452, (1.0, 4.2, 1.2), (400, 200, 90)), 'Poste': (.452, (1.9, 2.6, 1.8), (0, 100, -300)), 'BrazoB': (.452, (-.8, 3.4, 2.2), (300, 200, 400))}, ('Olla', 'BrazoA'))),
        # ---- furia
        E_('Rabia', 'Rabia', 0, 1.55, [C(0, -16, 2, 4.6, 0, 1.15, .15), C(.46, -12, 0, 3.9, 0, 1.12, .15), C(.56, -8, -7, 4.6, 0, 1.45, .15), C(1.55, 6, -8, 4.1, 0, 1.55, .15)], lu=N0, rama='FURIA', tie=[(.50, 1.2), (.75, .6), (1.0, .4)], gol=[(.50, 'piso', 1.0, V(0, 0, .15), None)]),
        E_('Salto furioso', 'Salto_furioso', 0, 1.30, [C(0, 6, 2, 6.2, -.55, 1.30, .35), C(.30, 2, 0, 6.2, -.40, 1.75, .35), C(.47, 2, -2, 5.4, .10, 1.05, .35), C(1.30, -4, -3, 4.4, .06, 1.05, .35)], lu=cae, rama='FURIA', fre=[(.45, .16)], tie=[(.45, 1.7)], gol=[(.45, F_, 2.0, ade((-.5, .35, 78), 1.35, 0, .45), (.3, 1, .2)), (.45, 'piso', 1.6, ade((-.5, .35, 78), 1.2), None)], mu=MU((-.5, .35, 78), 1.42, [(.45, 0, 60)], {'Olla': (.452, (.4, 6.0, .8), (200, 100, 700)), 'Cabeza': (.452, (-1.0, 4.2, 1.8), (300, 200, 200)), 'BrazoA': (.452, (2.2, 3.2, 1.2), (300, 200, 400)), 'BrazoB': (.452, (-2.4, 3.0, 1.0), (100, 200, 500)), 'Cuerpo': (.452, (.3, 1.6, 2.0), (200, 20, 60)), 'Poste': (.452, (-1.9, 2.6, 1.4), (0, 100, 300))})),
        E_('Cabezazo', 'Cabezazo', 0, 1.05, [C(0, 8, 1, 5.0, .10, 1.15, .45), C(.24, 4, 0, 4.8, .30, 1.15, .45), C(1.05, -4, -1, 4.6, -.10, 1.30, .45)], lu=(-.90, .35, 80), rama='FURIA', fre=[(.20, .12)], tie=[(.20, 1.0)], gol=[(.20, F_, 1.2, ade((-.90, .35, 80), 1.22, 0, 1.12), None), (.20, 'paja', 1.4, ade((-.90, .35, 80), 1.30, 0, 1.12), None)], mu=MU((-.90, .35, 80), 1.42, [], {'Olla': (.202, (.2, 4.6, 2.2), (300, 100, 600))}, entero=vuela_entero)),
        E_('Pisotón furioso', 'Pisoton', 0, 1.15, [C(0, -12, 7, 6.2, 0, 1.05, .35), C(.22, -6, 9, 5.7, 0, .98, .35), C(1.15, 4, 10, 5.9, 0, .98, .35)], lu=(0, .15, 0), rama='FURIA', fre=[(.20, .12)], tie=[(.20, 1.5), (.675, .5)], gol=[(.20, 'piso', 1.7, V(.23, 0, .55), None)], mu=pisa),
        E_('Frenesí', 'Frenesi', 0, 1.42, [C(0, -14, 1, 4.0, 0, 1.42, .30), C(.94, -4, 0, 3.4, 0, 1.52, .30), C(1.08, 0, -4, 4.4, 0, 1.55, .20), C(1.42, 2, -5, 4.2, 0, 1.58, .20)], lu=N0, rama='FURIA', tie=[(q, .18 + .06*i) for i, q in enumerate((.18, .40, .58, .72, .84, .94))] + [(1.08, .7)], gol=[(q, F_, .5 + .12*i, 'choque', (0, 1, .7)) for i, q in enumerate((.18, .40, .58, .72, .84, .94))]),
        # ---- aguante
        E_('Gruñido', 'Grunido', 0, 1.18, [C(0, -2, 3, 4.9, .10, 1.15, .45), C(1.18, 6, 1, 4.2, .02, 1.22, .45)], lu=A, rama='AGUANTE', tie=[(.18, .25), (.45, .15)], mu=huye),
        E_('Segundo aire', 'Segundo_aire', 0, 1.86, [C(0, -10, 2, 3.7, .02, 1.42, .20), C(.90, -4, 1, 2.9, .02, 1.36, .30), C(1.32, -2, -2, 3.5, 0, 1.45, .20), C(1.50, 0, -6, 4.3, 0, 1.55, .15), C(1.86, 3, -6, 4.2, 0, 1.55, .15)], lu=N0, rama='AGUANTE', tie=[(1.18, .3), (1.44, .8)], gol=[(1.18, F_, .5, 'horno', (0, .6, 1))]),
        E_('Rugido de reto', 'Reto', 0, 1.60, [C(0, 6, 1, 4.4, .02, 1.42, .15), C(.50, 3, 0, 4.0, .02, 1.45, .15), C(.76, 0, -2, 3.8, -.04, 1.42, .30), C(1.60, -3, -3, 3.4, -.08, 1.46, .35)], lu=(0, .15, 6), rama='AGUANTE', tie=[(.22, .4), (.43, .5)], gol=[(.22, F_, .9, 'yunque', (.3, 1, .5)), (.43, F_, 1.1, 'yunque', (.3, 1, .5))]),
        E_('Aguante de hierro', 'Hierro', 0, 1.45, [C(0, -10, 3, 4.6, 0, 1.12, .20), C(.24, -8, 1, 4.1, 0, 1.10, .25), C(1.45, 4, 0, 3.7, 0, 1.15, .30)], lu=N0, rama='AGUANTE', tie=[(.18, .4), (.42, .4), (.67, .4), (.89, .4)], gol=[(q, F_, .9, tuple(p), (0, .6, 1)) for q, p in ((.42, (.34, 1.20, .99)), (.67, (-.32, 1.18, 1.03)), (.89, (.02, 1.02, 1.07)))], extra=hierro),
        E_('Imparable', 'Imparable', 0, 1.56, [C(0, 26, 1, 5.0, .10, 1.05, .30), C(.62, 18, 0, 4.5, .10, 1.08, .30), C(.84, 8, -5, 4.6, 0, 1.50, .20), C(1.56, 0, -7, 4.4, 0, 1.62, .20)], lu=lambda t: (-.25*(1 - suave((t - .60)/.2)), .15, 44*(1 - suave((t - .58)/.24))), rama='AGUANTE', tie=[(.26, .15), (.51, .15), (.80, 1.1)], gol=[(.80, 'piso', .9, V(0, 0, .15), None)]),
        E_('Una sola vez: ya está', 'Victoria', 0, 2.70, [C(0, 12, 0, 5.0, 0, 1.30, .15), C(.50, 6, -8, 4.9, 0, 1.65, .15), C(1.55, -2, -9, 4.6, 0, 1.72, .15), C(2.70, -6, -4, 3.8, 0, 1.55, .15)], lu=N0, tie=[(.30, .3), (.52, .9)], gol=[(.52, 'piso', .8, V(0, 0, .15), None)]),
        # ---- su otra cara
        E_('Se aguanta la risa... hasta que no', 'Risa', .10, 2.42, [C(.10, -8, 0, 3.4, 0, 1.55, .20), C(.70, -5, 0, 3.0, 0, 1.62, .20), C(.90, -3, -1, 3.7, 0, 1.55, .15), C(2.42, 4, -1, 3.2, 0, 1.62, .20)], lu=N0, parte='vida'),
        E_('Le arregla el filo a su hacha', 'Afila', .30, 3.55, [C(.30, 14, 2, 4.4, 0, 1.45, .20), C(1.75, 6, 0, 3.7, .06, 1.55, .25), C(2.20, 2, 0, 3.4, .06, 1.62, .25), C(3.55, -4, 0, 3.1, .02, 1.66, .25)], lu=N0, parte='vida', tie=[(q, .22) for q in (.86, 1.28, 1.70)], gol=[(q, F_, .7, 'yunta', (-.3, 1, .7)) for q in (.86, 1.28, 1.70)]),
        E_('Danza de guerra de los herreros', [('Baile_loop', 1e9)], 0, 4.0, [C(0, -16, 3, 5.6, 0, 1.18, .15), C(2.0, 4, 0, 4.9, 0, 1.25, .15), C(4.0, 14, -4, 4.4, 0, 1.38, .15)], lu=N0, parte='vida', tie=[(q*.5, .22) for q in range(8)], gol=[(q, F_, .7, 'choque', (0, 1, .6)) for q in (.25, 1.25, 2.25, 3.25)]),
        E_('Del susto se le abre el horno', 'Sorpresa', 0, 1.62, [C(0, -6, 0, 4.0, 0, 1.45, .15), C(.18, -4, 0, 3.5, 0, 1.45, .15), C(1.62, 4, 0, 3.2, 0, 1.55, .15)], lu=N0, parte='vida', tie=[(.10, .3), (.72, .3)], gol=[(.72, F_, .5, 'horno', (0, .5, 1))]),
        E_('A veces se le apaga', 'Tristeza', .20, 3.20, [C(.20, -12, 2, 3.9, 0, 1.40, .20), C(1.40, -6, 1, 3.0, 0, 1.42, .28), C(3.20, 2, 0, 3.0, 0, 1.45, .28)], lu=N0, parte='vida', lz=dict(fuego=.45, frente=1.5, luna=1.5)),
        E_('No sabe decir te quiero: te hace un lugar al fuego', 'Carino', .22, 2.80, [C(.22, -10, 1, 3.7, .05, 1.40, .20), C(1.10, -4, 0, 3.3, .10, 1.45, .25), C(2.80, 4, 0, 3.0, .08, 1.50, .25)], lu=N0, parte='vida'),
        E_('Se calienta en su propio pecho', [('Se_sienta', 1.10), ('Sentado_loop', 1e9)], .10, 3.50, [C(.10, -20, 3, 5.0, 0, 1.0, .25), C(1.10, -14, 3, 4.2, 0, .85, .40), C(3.50, -4, 3, 3.5, 0, .82, .45)], lu=N0, parte='vida', tie=[(.74, .6)]),
        E_('Las noches de helada deja una brasa y...', 'Secreto', .10, 5.30, [C(.10, 24, 3, 5.6, .70, 1.15, .60), C(1.50, 16, 2, 4.6, .80, 1.20, .60), C(2.60, 8, 3, 3.9, .95, 1.10, .70), C(3.30, 6, 9, 3.3, 1.12, .56, .95), C(4.10, 2, 8, 3.6, 1.08, .68, .90), C(5.30, -4, 3, 4.6, .95, 1.10, .60)], lu=(.95, .05, 0), parte='vida', fondo='puerta'),
        E_('...duerme en la puerta del que no tiene leña', 'Dormido_loop', .2, 5.0, [C(.2, -10, 4, 4.2, .95, .78, .30), C(5.0, 4, 6, 7.0, .30, 1.25, .10)], lu=(.95, .06, 0), parte='vida', fondo='puerta', apaga=.9)]

def virotes(t, dt, L_):
    """Las flechas que le tiran cuando aguanta: rebotan en el fierro cruzado."""
    S = []
    for i, (h, p) in enumerate(L_):
        u = t - h; p = np.asarray(p, float) + V(0, 0, .15); de = V((.8, -1.2, .3)[i], 1.7, 6.0); T0 = .22
        if -T0 < u < .9:
            f = lambda u: (p + (de - p)*(-u/T0), CO.uni(p - de), 0.0) if u <= 0 else (p + V((1.6, -1.9, .7)[i], 2.4, 1.9)*u - V(0, 4.9*u*u, 0), CO.uni(p - de), 900*u)
            x, d, g = f(u); M = CO.marco(d); R = np.array([M[0], d, M[1]]).T @ CO.rx(g); s = 1.0 if u < .55 else max(.01, 1 - (u - .55)/.35)
            c = _virote(); q = CO.mueve(c, R, s, np.maximum(x, (-9, .03, -9))); x2, d2, g2 = f(u - dt); R2 = np.array([M[0], d, M[1]]).T @ CO.rx(g2); q.Tp = (c.T*s) @ np.asarray(R2, f32).T + np.asarray(np.maximum(x2, (-9, .03, -9)), f32); S.append(q)
    return S
_VI = []
def _virote():
    if not _VI:
        m = CO.Modelo('v', 1); FR.materiales(m); [m.material(n, (.5, .5, .5), rug=.8) for n in ('Metal', 'Tela')]; m.pieza('v', (0, 0, 0)); m.tubo([V(0, -.30, 0), V(0, .24, 0)], [.016, .016], FR.M0, 'Madera', n=6); m.gema(V(0, .28, 0), V(0, 1, 0), .034, .075, FR.A1, 'Metal', n=4)
        for g in (0, 120, 240): a = math.radians(g); d = V(math.cos(a), 0, math.sin(a)); m.loft([np.array([V(0, y, 0) + d*r0 + s for r0, s in ((.01, V(0, 0, 0)), (r, V(0, -.03, 0)), (r, V(.004, -.03, .004)), (.01, V(.004, 0, .004)))]) for y, r in ((-.31, .055), (-.17, .045))], V(.55, .06, .04), 'Tela')
        _VI.append(L.de_mundo(m))
    return _VI[0]

# ------------------------------------------------------------------------------ rodaje
def enciende(c, k, sem=5):
    """El pelo de fuego según la Furia: la punta casi blanca y la raíz al rojo."""
    i = [j for j, n in enumerate(c.nombres) if n.startswith('PeloF')]; q = np.isin(c.M, i)
    if k <= .01 or not q.any(): return c
    r = np.random.default_rng(sem).random(len(c.T))[q]; C_ = c.C[q]; l = np.clip((np.log(np.maximum(C_[:, 0], 1e-3)) - math.log(.075*2))/(math.log(.95*2) - math.log(.075*2)), 0, 1); l = np.where(r > .09, l, l*.35); v = np.clip(5.4*l**1.7*k + (r - .5)*.9, 0, 5.99); B = np.array(CO.BR); j = np.floor(v).astype(int); a = (v - j)[:, None]; Em = B[j]*(1 - a) + B[np.minimum(6, j + 1)]*a; w = (min(1.0, k)**1.25)*np.clip(.30 + 1.5*l, 0, 1)[:, None]; c.E = c.E.copy(); c.C = c.C.copy(); c.E[q] = Em*w; c.C[q] = C_*(1 - .80*w); return c
_E = []
def esc():
    if not _E: e = estudio.Escena(GLB); e.id = {n['name']: i for i, n in enumerate(e.nodos)}; _E.append(e)
    return _E[0]
def claves(t, K): return curva(K, t)
_DU = {}
class Rodaje:
    def __init__(s, i, e=None):
        os.makedirs(OUT, exist_ok=True); s.i, s.e = i, e or guion()[i]; s.a = esc(); s.ini = [q[0][0] for q in s.e['tomas']]; s.k = -1; s.F = None; s.fre = sorted(s.e['fre']); s.seq = []; x = 0.0
        for n, d in s.e['clip']: s.seq.append((x, n)); x += d
    def reloj(s, tv):
        """Segundo de la escena para el segundo tv del video: en los golpes fuertes el tiempo se detiene casi del todo un instante."""
        x = tv + s.e['t0']
        for a, d in s.fre: a += .012; x = a + max(.10*min(x - a, d), x - a - d*.90) if x > a else x
        return x
    def largo(s): return s.e['t1'] - s.e['t0'] + sum(.90*d for _, d in s.fre)
    def cuadros(s): return int(round(s.largo()*FPS))
    def clip(s, t):
        a, n = [q for q in s.seq if q[0] <= t + 1e-9][-1]; d = s.a.anims[n][1]; u = t - a; return n, (u % d if n.endswith('_loop') else min(d - 1e-4, max(0, u)))
    def lu(s, t): q = s.e['lu']; return q(t) if callable(q) else q
    def cam(s, t):
        v = claves(t, s.e['tomas'][s.k]); dx = dy = 0.0
        for a, k in s.e['tie']:
            if t >= a: u = t - a; f = math.exp(-8.0*u)*k*.030; dy += f*math.sin(u*66 + 1.3); dx += f*.7*math.sin(u*53)
        g, al, d = v[:3]; return FR.camara(d*(1 + .5*dx), v[3:] + np.array([dx, dy, 0]), al, g)
    def punto(s, M, n, p=(0, 0, 0)): return (M[s.a.id[n]] @ np.array([*p, 1.0]))[:3]
    def al_mundo(s, x, lu): return (np.asarray(x, float)*ESC) @ ry(lu[2]).T + V(lu[0], 0, lu[1])
    def lugar(s, q, M, lu):
        """Dónde está el golpe: un punto dado, o una parte suya."""
        if q is not None and not isinstance(q, str): return np.asarray(q, float)
        n = dict(hacha='Mandoble', horno='Puerta', yunque='HombreraD').get(q or '', None)
        if n == 'HombreraD': return s.al_mundo(s.punto(M, n, (.08, .20, .02)), lu)
        if n: return s.al_mundo(s.punto(M, n), lu)
        a, b = s.al_mundo(s.punto(M, 'FiloI'), lu), s.al_mundo(s.punto(M, 'FiloD'), lu)
        if q in ('choque', 'yunta'): return (a + b)/2
        f = ade((0, 0, lu[2]), 1); return max((a, b, (a + b)/2), key=lambda z: float(z @ f))
    def luces(s, t, M, lu):
        """El fuego que tiembla, y todo lo que él lleva encendido."""
        e = s.e; fl = 1 + .05*math.sin(9.1*t + s.i) + .04*math.sin(14.7*t + 2*s.i); nodo = lambda n: float(np.linalg.norm(M[s.a.id[n]][:3, 0]))/s.k0
        if e['fondo'] == 'puerta': import puerta as PU; Z_ = PU.luces_noche()[:2] + PU.luces_noche()[4:]
        else:
            z = {**dict(fuego=.70, frente=2.55, luna=1.45), **e['lz']}; z['fuego'] *= fl; Z_ = FR.luces(**z); Z_[3] = (Z_[3][0], lu[0] + 1.5 if e.get('sigue') else Z_[3][1] + (lu[0]*.9 if abs(lu[0]) > .3 else 0), *Z_[3][2:])
            if e.get('sigue'): Z_[4] = (Z_[4][0], lu[0] - 1.7, 2.6, -1.0, *Z_[4][4:])          # corriendo, la luna lo recorta por atrás
        w = lambda n, p=(0, 0, 0): s.al_mundo(s.punto(M, n, p), lu)
        for n in 'ID':
            k = nodo('Rojo' + n)
            if k > .05 and nodo('Filo' + n) > .5: Z_.append(L.farol(w('Filo' + n), tuple(np.array([5.2, 1.5, .24])*k), .16))
        k = nodo('Furia')
        if k > .08: Z_.append(L.farol(w('Cuello', (0, .10, -.42)), tuple(np.array([6.0, 1.9, .28])*k), .30))
        p = M[s.a.id['PuertaH']][:3, :3] @ (np.linalg.inv(M[s.a.id['Puerta']][:3, :3])); ab = math.degrees(math.acos(np.clip((np.trace(p) - 1)/2, -1, 1)))/126
        if ab > .08: c = w('Puerta'); f = ade((0, 0, lu[2]), 1); Z_.append(L.farol(c + f*.30, tuple(np.array([2.6, .82, .12])*min(1, ab)*(2.1 if e['fondo'] == 'puerta' else 1)), .14))
        if e['fondo'] == 'puerta' and nodo('Tizon1') > .3 and s.clip(t)[0] == 'Secreto': Z_.append(L.farol(w('Tizon1') + V(0, .20, .12), (1.9, .60, .09), .10))
        for g in e['gol']:
            u = t - g[0]
            if 0 <= u < .30: Z_.append(L.farol(s._go(g, M, lu) + V(0, .06, .12), tuple(np.array([26., 11., 3.])*g[2]*(.35 if g[1] == 'piso' else .55)*math.exp(-u/.055)), .14))
        return Z_
    def _go(s, g, M, lu):
        """El lugar de un golpe queda fijo desde que pega."""
        k = (s.i, g[0], g[1])
        if k not in _DU: lu = s.lu(g[0]); _DU[k] = s.lugar(g[3] if len(g) > 3 else None, s.a.pose(*s.clip(g[0] + .002)), lu)
        return _DU[k]
    def cuadro(s, tv, letrero=True, solo=False):
        t = s.reloj(tv); k = max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1); e = s.e; dt = max(1e-4, t - s.reloj(max(0, tv - 1/FPS))) if tv > 0 else 1/FPS; s.k0 = .78
        if k != s.k or solo:
            if s.F is None: s.F = L.Filma(W, H, None, muestras=int(os.environ.get('MUESTRAS', 4)), caminos=2, vueltas=3)
            s.F.corta(); s.k = k
        n, u = s.clip(t); M = s.a.pose(n, u); M = {i: M[i] for i in range(len(s.a.nodos))} if not isinstance(M, dict) else M; n2, u2 = s.clip(max(0, t - dt)); Ma = s.a.pose(n2, u2) if n2 == n and u2 <= u else M; s.k0 = float(np.linalg.norm(M[s.a.id['Cadera']][:3, 0])); lu, la = s.lu(t), s.lu(max(0, t - dt)); c = L.de_modelo(s.a, M, antes=Ma); c = enciende(c, float(np.linalg.norm(M[s.a.id['Furia']][:3, 0]))/s.k0); T_ = (c.T*ESC) @ ry(lu[2]).astype(f32).T + np.asarray(V(lu[0], 0, lu[1]), f32); c.Tp = (c.Tp*ESC) @ ry(la[2]).astype(f32).T + np.asarray(V(la[0], 0, la[1]), f32); c.T = T_
        cm = s.cam(t); tr = t + 7.3*s.i
        if e['fondo'] == 'puerta': import puerta as PU; K = [PU.estudio(False), CO.copos(tr, ojo=cm[0]), c]; am = PU.ambiente_noche(); nu = [(q[0], q[1]) for q in ()]; ex = None
        else: K = [FR.estudio(('llamas',)), CO.llamas(tr, .82 + .18*min(1, e['lz'].get('fuego', .7)/.7)), CO.pavesas(tr, ojo=cm[0]), c]; am = FR.ambiente(1.7); ex = None
        if e['mu']: K += e['mu'](t, dt)
        if e['extra']: K += e['extra'](t, dt)
        N = []
        for g in e['gol']:
            u = t - g[0]
            if not 0 < u < 1.6: continue
            p = s._go(g, M, lu); q, f = g[1], g[2]; d = g[4] if len(g) > 4 and g[4] is not None else tuple(ade((0, 0, s.lu(g[0])[2]), -.35, 0, .9)); sm = s.i*3 + int(g[0]*50)
            if q == 'fierro': K.append(CO.chispazo(t, g[0], p, d, int(40*f), min(1.5, .75 + .3*f), sm)); e['mu'] and K.append(CO.paja(t, g[0], p, d, int(12*f), min(1.5, .8 + .3*f), sm)); e['mu'] and f > 1 and K.append(CO.astillas(t, g[0], p, d, int(9*f), 1.0, sm))
            if q == 'paja': K.append(CO.paja(t, g[0], p, d, int(26*f), 1.3, sm)); K.append(CO.astillas(t, g[0], p, d, 10, 1.0, sm))
            if q == 'piso':
                for i in range(9): a = 2*math.pi*(i + .5*math.sin(3*i))/9; ab = 1 - math.exp(-3.2*u); N.append((p + V(math.cos(a)*1.05*ab, .10 + .32*u, math.sin(a)*.95*ab)*min(1.4, f), (.16 + .42*ab)*min(1.3, f), '7a6250', .34*min(1, f)*max(0, 1 - u/1.1)*min(1, u/.05)))
        K = [q for q in K if q is not None]; fr = max([0.0] + [.9*math.exp(-9*(t - g[0])) for g in e['gol'] if t >= g[0] - .001]); U = s.F.cuadro(K, cm, e.get('fov', 32), s.luces(t, M, lu), am, extra=L.nubes(N) if N else None, fresco=min(1.0, fr), vineta=.26); return s.letras(U, tv) if letrero else U
    # ---- letreros
    def letras(s, U, tv):
        U = U.copy(); D = s.largo(); e = s.e
        if not hasattr(s, 'R'): s.R = letrero(e['texto'], e['rama']) if e['texto'] else None; s.Ti = titulo() if e.get('titulo') else None
        if s.R is not None: k = suave(tv/.10); pega(U, s.R, 30 - int(26*(1 - k)), H - 34 - s.R.shape[0], k*(1 - suave((tv - D + .10)/.10)))
        if s.Ti is not None: pega(U, s.Ti, 44, H - 44 - s.Ti.shape[0], suave((tv - .25)/.5)*(1 - suave((tv - D + .25)/.22)))
        if s.i == 0 and tv < .5: U = cv2.convertScaleAbs(U, alpha=suave(tv/.5))
        if e.get('apaga') and tv > D - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((tv - D + e['apaga'])/(e['apaga'] - .06))))
        return U
def letrero(tx, rama=''):
    """El nombre, grande: Rober mira todo en el celular."""
    f = letra('Montserrat.ttf', 36, 650); g = letra('Montserrat.ttf', 21, 800); d = ImageDraw.Draw(Image.new('L', (4, 4))); w1 = d.textlength(rama, font=g) + 26 if rama else 0; w, h = int(d.textlength(tx, font=f) + w1 + 52), 62; k = 4; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), 14*k, fill=205); R = Image.new('RGBA', (w, h), (20, 14, 13, 0)); R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(R)
    if rama: c = RAMA[rama]; d.rounded_rectangle((12, 14, 12 + w1 - 6, h - 14), 9, fill=(*c, 255)); d.text((12 + (w1 - 6)/2, h/2), rama, font=g, fill=(24, 12, 8, 255), anchor='mm')
    d.text((26 + w1 - (4 if rama else 0), h/2 - 1), tx, font=f, fill=(*CLARO, 255), anchor='lm'); return np.array(R)
def titulo():
    f, g = letra('Cardo-Bold.ttf', 104), letra('Montserrat.ttf', 34, 750); T = Image.new('RGBA', (820, 186), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    for dx, dy, c in ((3, 5, (12, 7, 6, 225)), (0, 0, (*ORO, 255))): d.text((4 + dx, -4 + dy), 'ROTTWEILER', font=f, fill=c)
    for dx, dy, c in ((2, 3, (12, 7, 6, 225)), (0, 0, (*CLARO, 255))): d.text((8 + dx, 128 + dy), 'B E R S E R K E R', font=g, fill=c)
    return np.array(T)
def pega(U, q, x, y, al):
    if al <= .004: return
    x, y = int(x), int(y); h_, w = q.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(U.shape[1], x + w), min(U.shape[0], y + h_)
    if x1 <= x0 or y1 <= y0: return
    q = q[y0 - y:y1 - y, x0 - x:x1 - x]; a = q[..., 3:4].astype(np.float32)/255*al; v = U[y0:y1, x0:x1]; v[:] = (v*(1 - a) + q[..., :3]*a + .5).astype(np.uint8)
def rodar(cuales=None):
    os.makedirs(OUT, exist_ok=True); n = len(guion()); L_ = [Rodaje(i).largo() for i in range(n)]
    for i in (cuales if cuales is not None else sorted(range(n), key=lambda i: -L_[i])):
        f = f'{OUT}/e_{i:02d}.mp4'; c = f'{OUT}/e_{i:02d}.rodando'
        if os.path.exists(f): continue
        try: os.close(os.open(c, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        r = Rodaje(i); t0 = time.time(); t = f'{f}.{os.getpid()}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE); N = r.cuadros()
        for k in range(N): p.stdin.write(r.cuadro(k/FPS).tobytes())
        p.stdin.close(); p.wait(); os.replace(t, f); os.remove(c); print('lista', i, r.e['clip'][0][0], N, 'cuadros', round(time.time() - t0), 's', round((time.time() - t0)/N, 2), 's por cuadro', flush=True)
def tramo(i, a, b, previos=8):
    """Los cuadros a..b de la escena i en e_NN.a.mp4: unos cuadros antes, sin guardarlos, para que la luz llegue asentada."""
    r = Rodaje(i); N = r.cuadros(); b = min(b, N); f = f'{OUT}/t_{i:02d}_{a:04d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', f + '.x.mp4'], stdin=subprocess.PIPE); t0 = time.time()
    for k in range(max(0, a - previos), b): im = r.cuadro(k/FPS); k >= a and p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.replace(f + '.x.mp4', f); print('tramo', i, a, b, round(time.time() - t0), 's', flush=True)
def une(i):
    """Junta los tramos de una escena."""
    import glob
    L_ = sorted(glob.glob(f'{OUT}/t_{i:02d}_*.mp4')); q = f'{OUT}/t_{i:02d}.txt'; open(q, 'w').writelines(f"file '{x}'\n" for x in L_ if not x.endswith('.x.mp4')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', q, '-c', 'copy', f'{OUT}/e_{i:02d}.mp4'], check=True); v = cv2.VideoCapture(f'{OUT}/e_{i:02d}.mp4'); print('unida', i, int(v.get(7)), 'de', Rodaje(i).cuadros())
def _chico(r, tv, w, h_, ms):
    global W, H
    a, b = W, H; W, H = w, h_; os.environ['MUESTRAS'] = str(ms); r.k = -1; r.F = None
    try: im = r.cuadro(tv, letrero=False, solo=True)
    finally: W, H = a, b; os.environ.pop('MUESTRAS'); r.F = None
    return im
def mirar(n, salida, cuales=None, ancho=int(os.environ.get('ANCHO', 384)), ms=6):
    I = []
    for i in (cuales if cuales is not None else range(len(guion()))):
        r = Rodaje(i); D = r.largo()
        for k in range(n): tv = D*(k + .5)/n; im = _chico(r, tv, ancho, ancho*9//16, ms); cv2.putText(im, f'{i} {r.e["clip"][0][0]} {r.reloj(tv):.2f}', (6, ancho*9//16 - 8), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
    c = n if (cuales is None or len(cuales) > 1) and n <= 6 else min(6, n); I += [np.zeros_like(I[0])]*((-len(I)) % c); Image.fromarray(np.concatenate([np.concatenate(I[k:k + c], 1) for k in range(0, len(I), c)])).save(salida, quality=90)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'mirar': mirar(int(a[1]), a[2], [int(x) for x in a[3].split(',')] if len(a) > 3 else None)
    elif a[0] == 'prueba': r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t), solo=True)) for t in a[2].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[3], quality=92)
    elif a[0] == 'rodar': rodar([int(x) for x in a[1:]] or None)
    elif a[0] == 'tramo': tramo(int(a[1]), int(a[2]), int(a[3]))
    elif a[0] == 'une': une(int(a[1]))
    elif a[0] == 'largo': L_ = [(i, e['clip'][0][0], round(Rodaje(i).largo(), 2), e['parte']) for i, e in enumerate(guion())]; print(*L_, sep='\n'); print({p: round(sum(q[2] for q in L_ if q[3] == p), 1) for p in ('pelea', 'vida')})
    elif a[0] == 'junta': import pelicula_sonido as PSO; PSO.junta(a[1], a[2] if len(a) > 2 else None)
