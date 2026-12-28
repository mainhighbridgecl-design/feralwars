"""Efectos del Zorrillo Granadero: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Lo sólido va aquí (granadas que vuelan, círculos de aviso, charco de huevo, señales de cada estado). Nubes de tufo, humo, fuego y chispas son
partículas: las pone zorrillo_video.py, que lee de estas piezas dónde y cuándo.

La regla que hace que se entienda: un color, un estado. El círculo del piso, la granada, el estallido y la señal sobre el rival son del mismo color.
"""
import math, os
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, junta, notas, zetas, corazones, tajo
import zorrillo as Zo
from zorrillo import VERDE, MORA, YEMA, AJI, CELE, MINA, R0, R1, R2, granada, letras, EC, grande, cara_, HC, KC

JUEGO = os.environ.get('ZORRILLO_JUEGO') == '1'          # lo prende zorrillo_juego.py: la versión que se mete al juego
GY = 0 if JUEGO else -50          # hacia dónde miran palabras y estallidos: al jugador, que lo tiene de frente, o a la cámara del video
BLANCO, NEGRO = rgb('#fffaf0'), rgb('#1c161a')
PALABRAS = dict(FxPum=('PUM!', .19, 'FxSol', 6), FxBum=('BUM!', .27, 'FxNaranja', -6), FxPaf=('PAF!', .17, 'FxNaranja', -7), FxToc=('TOC!', .16, 'FxSol', -5), FxFlop=('FLOP!', .15, 'FxSol', 5), FxPuaj=('PUAJ!', .17, 'FxVerde', -5), FxClic=('CLIC', .11, 'FxRojo', 4), FxAlerta=('!', .22, 'FxRojo', 4), FxAlerta2=('!!', .20, 'FxRojo', -4), FxEpa=('?', .19, 'FxSol', 0))
TONOS = ('FxNaranja', 'FxVerde', 'FxLila', 'FxSol', 'FxRojo', 'FxAgua')          # 0 explosiva, 1 tufo, 2 cebolla, 3 huevo, 4 ají, 5 calcetín y mina

def piezas(m):
    from shinobi import palabra, plana, grumo; letras(); R = 'Zorrillo'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1])))))
    estre = lambda r1, r0, n_, k=1.0, f=0.0: [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/n_ + f, (r1 if j % 4 == 0 else r1*.68) if j % 2 == 0 else r0) for j in range(n_))]
    for i in range(7): F(f'FxEstrella{i}'); [plana(m, estre(.17, .048, 16, k), .012 + z*1.6, mt) for mt, k, z in (('FxNaranja' if i % 2 else 'FxRojo', 1.0, 0), ('FxSol', .72, .010), ('Brillo', .42, .018))]
    for i in range(3): F(f'FxEstV{i}'); [plana(m, estre(.17, .060, 16, k), .012 + z*1.6, mt) for mt, k, z in ((TONOS[1 + i], 1.0, 0), ('Brillo', .50, .012))]          # estallidos de color: verde, morado, amarillo
    for i in range(2):          # medialunas del coletazo y del culatazo
        F(f'FxTajo{i}')
        for mt, w, h, r0 in (('FxLila' if i == 0 else 'FxNaranja', .22, .004, 1.0), ('FxSol' if i else 'Brillo', .115, .008, 1.012)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); o = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([o*(r0 + .012), o*(r0 - f*.35) + Y*h, o*(r0 - f), o*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mt, jit=0)
    for k in range(2):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxLila', 'FxNaranja')[k] if i > 1 else 'Brillo', jit=0)
    for i in range(4): F(f'FxOnda{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .004), (.955, .022), (.86, .006), (.86, .002), (1.0, .002))], BLANCO, ('FxNaranja', 'FxVerde', 'FxLila', 'FxSol')[i], (False, False), jit=0)
    for i in range(4): F(f'FxAnillo{i}'); aro_(m, V(0, 0, 0), Z, 1.0, .045, BLANCO, ('FxSol', 'FxNaranja', 'FxVerde', 'FxLila')[i], n=30, n2=5)
    # el círculo del piso avisa dónde y de qué color; el aro de adentro crece y al tocar el borde, cae
    for i, mt in enumerate(TONOS):
        F(f'FxMarca{i}'); aro_(m, V(0, .006, 0), Y, 1.0, .030, BLANCO, mt, n=40, n2=4, arriba=Z)
        for k in range(8): a = TAU*k/8; o, t = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); m.loft([np.array([o*r + t*w + Y*.004, o*r + Y*.012, o*r - t*w + Y*.004]) for r, w in ((.96, .060), (.86, .036), (.78, .002))], BLANCO, mt, jit=0)
        F(f'FxLleno{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .003), (.975, .010), (.93, .003))], BLANCO, mt, (False, False), jit=0)
    F('FxFranja'); [m.caja(V(x*.5, .006, 0), X, Y, Z, (.012, .004, .5), BLANCO, 'FxNaranja', b=.2, jit=0) for x in (1, -1)]; [m.loft([np.array([V(w, .005, z), V(0, .010, z), V(-w, .005, z)]) for z, w in ((q - .035, .26), (q + .035, .002))], BLANCO, 'FxNaranja', jit=0) for q in np.linspace(-.42, .42, 7)]          # tiro recto: una franja con flechas
    for n, (tx, al, mt, gi) in PALABRAS.items(): F(n); palabra(m, V(0, 0, 0), tx, al, mt, BLANCO, gira=gi, crece=.06)
    # granadas que vuelan
    o = V(0, 0, 0)
    for i in range(6): F(f'FxNar{i}'); granada(m, 'nar', o, Y, .050)
    for n, t, r in (('FxTufo', 'tufo', .058), ('FxCeb', 'cebolla', .060), ('FxHuevo', 'huevo', .056), ('FxAji', 'aji', .054), ('FxCalce', 'calcetin', .066), ('FxMina', 'mina', .056), ('FxBola0', 'bola', .046), ('FxBola1', 'bola', .046)): F(n); granada(m, t, o, Y, r)
    F('FxLuzM'); m.gema(V(0, 0, 0), Y, .030, .026, BLANCO, 'FxRojo', n=10)          # la luz de la mina
    for i in range(6): F(f'FxSoga{i}'); m.loft([ovalo(V(0, 0, z), X, Y, .011, .011, n=6, p=2) for z in (0, 1)], Zo.H1, 'Tela', jit=0)
    F('FxCharco'); r = np.random.default_rng(4); bo = [1 + .16*math.sin(3*a + 1) + .10*math.sin(5*a) + .05*math.sin(9*a + 2) for a in (TAU*k/34 for k in range(34))]; q = lambda k, y: np.array([V(math.cos(TAU*j/34)*bo[j]*k, y, math.sin(TAU*j/34)*bo[j]*k) for j in range(34)]); m.loft([q(.86, .002), q(.84, .010), q(.72, .016), q(.02, .017)], [rgb('#fff6dc'), rgb('#fff0b8')], 'Goma', (False, True), jit=.02)
    for x, z, s in ((-.20, .10, .34), (.34, -.18, .22), (.10, .48, .16)): m.loft([np.array([V(x + math.cos(a)*s*k, y, z + math.sin(a)*s*k) for a in (TAU*j/16 for j in range(16))]) for k, y in ((1, .012), (.92, .040), (.60, .064), (.05, .070))], [YEMA[1], YEMA[0]], 'Goma', (False, True), jit=.02)
    for x, z, g in ((.55, .30, .4), (-.58, -.30, 2.1), (.05, -.62, 3.5)): m.mechon(V(x, .012, z), V(math.cos(g), .5, math.sin(g)), .16, .09, .010, BLANCO, BLANCO, arriba=Y, mat='Tela')
    F('FxQuema'); q = lambda k, y: np.array([V(math.cos(a)*(1 + .10*math.sin(a*4 + 1) + .07*math.sin(a*7))*k, y, math.sin(a)*(1 + .10*math.sin(a*4 + 1) + .07*math.sin(a*7))*k) for a in (TAU*j/30 for j in range(30))]); m.loft([q(.95, .002), q(.90, .004), q(.62, .005), q(.02, .006)], [rgb('#6a5a48'), rgb('#54463a'), rgb('#3c322c')], 'Tela', (False, True), jit=.05)
    # las señales de cada estado, para leerlas de lejos
    for i in range(6): F(f'FxBurb{i}'); bola(m, o, (.026, .026, .026), lil(VERDE[1], VERDE[0]), 'FxVerde', n=9); m.gema(V(-.009, .010, .019), V(-.3, .3, 1), .007, .003, BLANCO, 'Brillo', n=6)
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, 'FxLila', BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .052 if j % 2 == 0 else .023) for j in range(10))], .016, 'FxSol')
    F('FxCaracol'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: YEMA[2] if u < .3 or u > .7 else YEMA[1], 'Goma', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], AJI[2], 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], YEMA[0], 'Goma', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], YEMA[0], 'Goma', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, 'FxAgua')
    for i in range(3): F(f'FxSube{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/30 for j in range(30))]) for r, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, 'FxAgua', (False, False), jit=0)
    for i in range(3): F(f'FxNudo{i}'); cordel(m, [V(math.sin(g)*.19, .020*math.sin(g*2 + i), math.cos(g)*.165) for g in np.linspace(0, TAU, 26)], .0135, [Zo.H1, Zo.L0], 'Tela', cierra=True)
    for i in range(4): F(f'FxFuego{i}'); [m.mechon(V(0, -.02, 0), V(.12*(i - 1.5)*k, 1, 0), L, w, w*.6, BLANCO, BLANCO, arriba=Z, dobla=(.10*(1 if i % 2 else -1), 0, 0), perfil=((0, .55), (.28, 1), (.62, .58), (1, 0)), mat=mt) for mt, L, w, k in (('FxRojo', .17, .046, 1), ('FxNaranja', .125, .034, 1), ('FxSol', .080, .021, 1))]
    F('FxGrito'); palabra(m, o, '!', .24, 'FxRosa', BLANCO)
    for i in range(4): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, 'Brillo', jit=0)
    F('FxCuna'); [m.tubo([V(math.sin(math.radians(g))*r, .008, math.cos(math.radians(g))*r) for r in (.10, 1.0)], [.012, .012], BLANCO, 'FxVerde', n=4, jit=0) for g in (-32, 32)]; [m.tubo([V(math.sin(math.radians(g))*r, .008, math.cos(math.radians(g))*r) for g in np.linspace(-32, 32, 15)], [w]*15, BLANCO, 'FxVerde', n=4, jit=0) for r, w in ((1.0, .012), (.66, .006), (.33, .005))]          # el cono de la cola en alto
    # caritas y ánimo
    for i in range(4): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.062, y*.062, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(3):
        F(f'FxNota{i}'); mt = ('FxSol', 'FxVerde', 'FxLila')[i]; m.gema(V(-.018, -.040, 0), Z, .026, .014, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.006, -.036, 0), V(.006, .050, 0), V(.034, .030, 0), V(.040, .008, 0)], [.0065, .0065, .008, .002], BLANCO, mt, n=5, jit=0); F(f'FxZzz{i}'); k = .035 + .010*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0095]*4, BLANCO, 'FxAgua', n=5, arriba=Z, jit=0)
    for i in range(3): F(f'FxMosca{i}'); bola(m, o, (.013, .011, .018), NEGRO, 'Tinta', n=8); [m.mechon(V(s*.006, .008, -.002), V(s*.8, .55, -.35), .030, .011, .002, rgb('#cfe6f2'), BLANCO, arriba=Y, mat='Goma') for s in (1, -1)]; [m.gema(V(s*.008, .003, .014), V(s*.5, .2, 1), .0055, .003, AJI[1], 'Goma', n=6) for s in (1, -1)]
    F('FxNube'); [grumo(m, V(x, y, 0), r_, lil(rgb('#4d5a78'), rgb('#a9b6d0')), 'Humo', 50 + i, n=8) for i, (x, y, r_) in enumerate(((0, 0, .085), (.085, -.012, .062), (-.085, -.010, .064), (.040, .040, .055)))]
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for i in range(9): F(f'FxPetalo{i}'); m.mechon(V(0, 0, -.022), Z, .050, .0165, .0038, Zo.W1, Zo.W0, arriba=Y, dobla=(0, .3, 0), perfil=((0, .45), (.35, .95), (.72, 1.0), (.95, .55), (1, .30)), mat='Tela')
    for l, s in (('D', 1), ('I', -1)):
        c = grande(EC[l] + V(s*.026, -.068, .050)); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.026, .004), (-.020, .015), (-.006, .0195), (.012, .012), (.030, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .016), Z, .0045, .003, BLANCO, 'Brillo', n=6)
        c = grande(cara_(s*66, 10, .016)); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.030, .005), (-.022, .017), (-.006, .021), (.014, .012), (.034, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .017), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = grande(cara_(s*38, -10, .004)); n = uni(c - grande(HC)); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.034*k + w*math.sin(a)*.021*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)

# ------------------------------------------------------------------------------ vuelos
def boca(C): return C[0].espacio('Arma')[1](C[0].m.arma['boca'])          # por dónde sale el tiro
class Tiro:
    """Algo que vuela: sale de donde esté la boca del cañón (o la mano) en el segundo t0 y llega en t1 a «hasta». alto = cuánto sube el arco."""
    def __init__(s, pieza, t0, t1, hasta, alto=.0, desde=None, gira=(720, 0, 0), tam=1.5, queda=0.0, g0=(0, 0, 0)): s.n, s.t0, s.t1, s.b, s.h, s.de, s.g, s.e, s.q, s.g0 = pieza, t0, t1, np.asarray(hasta, float), alto, desde, gira, tam, queda, g0; s.a = None
    def lugar(s, u): p = s.a*(1 - u) + s.b*u; return p + Y*4*s.h*u*(1 - u)
    def __call__(s, t, C):
        if t < s.t0 - 1e-4 or s.a is None: s.a = np.asarray(s.de(C) if s.de else boca(C), float).copy()
        if not s.t0 <= t < s.t1 + s.q: return {}
        u = lim((t - s.t0)/(s.t1 - s.t0)); return {s.n: dict(p=s.lugar(u), g=tuple(np.asarray(s.g0, float) + np.asarray(s.g, float)*u*(s.t1 - s.t0)), s=s.e*min(1, .5 + (t - s.t0)/.06))}

def marca(i, t, t0, t1, p, r):
    """Aviso en el piso: el borde aparece en t0 y el aro de adentro lo alcanza en t1, justo cuando cae."""
    if not t0 <= t < t1: return {}
    k = min(1.0, (t - t0)/.10); u = (t - t0)/(t1 - t0); q = V(p[0], .012, p[-1]); la = 1 + .035*math.sin(t*22)*(u > .55); return {f'FxMarca{i}': dict(p=q, g=(0, 30*u, 0), s=(r*k*la, 1, r*k*la)), f'FxLleno{i}': dict(p=q + Y*.004, s=(max(.01, r*u), 1, max(.01, r*u)))}
def franja(t, t0, t1, a, b, ancho=.5):
    if not t0 <= t < t1: return {}
    a, b = V(a[0], .012, a[-1]), V(b[0], .012, b[-1]); d = b - a; L = float(np.linalg.norm(d)); k = min(1.0, (t - t0)/.12)*min(1.0, (t1 - t)/.08); return {'FxFranja': dict(p=(a + b)/2, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(ancho*k, 1, L*(1 + .0)))}
def cuna(t, t0, t1, p, largo, giro_=0.0): u = lim((t - t0)/.35); return {} if not t0 <= t < t1 else {'FxCuna': dict(p=(p[0], .012, p[-1]), g=(0, giro_, 0), s=(largo*u, 1, largo*u))}
def estalla(i, t, t0, p, s=1.0, tono=0, gy=GY, piso=True):
    """El estallido: estrella, aro y onda del color de la granada."""
    p = np.asarray(p, float); o = {}; u = (t - t0 + 1e-6)/.20; es = f'FxEstV{tono - 1}' if tono in (1, 2, 3) else f'FxEstrella{i % 7}'; an = {0: 1, 1: 2, 2: 3, 3: 0}.get(tono, 1)
    if 0 <= u < 1: o[es] = dict(p=p, g=(0, gy, 40*i + 50*u), s=s*2.0*(min(1, (u + .30)/.4)*(1 - u**2.4)))
    u = (t - t0 + 1e-6)/.26
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .30*q); f = max(.02, (1 - u)**.8); o[f'FxAnillo{an}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*f))
    if piso: o.update(onda({0: 0, 1: 1, 2: 2, 3: 3}.get(tono, 0), t, t0, p[0], p[2], .85*s))
    return o
def onda(i, t, t0, x, z, r=.9, dur=.42): return aro(i, t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def fogon(i, t, t0, C, s=.8):
    """Fogonazo en la boca del cañón."""
    u = (t - t0 + 1e-6)/.10
    if not 0 <= u < 1: return {}
    R, f = C[0].espacio('Arma'); return {f'FxEstrella{i % 7}': dict(p=f(C[0].m.arma['boca'] + V(0, 0, .05)), g=(0, GY, 77*i + 60*u), s=s*1.3*(1 - u**2))}
def golpe(i, t, t0, p, s=1.0, en=None, gy=GY):
    u = (t - t0 + 1e-6)/.17; o = {}; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: o[f'FxEstrella{i % 7}'] = dict(p=p, g=(0, gy, 40*i + 60*u), s=s*1.55*(min(1, (u + .30)/.4)*(1 - u**2.4)), **ex)
    return o
def palabra_(n, t, t0, p, s=1.0, dura=.55, gy=GY, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)
def soga(a, b, n=6, cae=.03):
    """Cuerda entre dos puntos (boleadoras)."""
    a, b = np.asarray(a, float), np.asarray(b, float); P = [a + (b - a)*k/n - Y*cae*4*(k/n)*(1 - k/n) for k in range(n + 1)]; o = {}
    for k in range(n): d = P[k + 1] - P[k]; L = max(1e-4, float(np.linalg.norm(d))); z = d/L; x = uni(np.cross(Y, z) if abs(z[1]) < .95 else X); o[f'FxSoga{k}'] = dict(p=P[k], g=np.column_stack([x, np.cross(z, x), z]), s=(1, 1, L))
    return o
def charco(t, t0, t1, x, z, r=.62):
    k = min(1, (t - t0)/.16) if t >= t0 else 0; k *= 1 - sube(t, t1 - .5, t1); return {} if k <= .01 else {'FxCharco': dict(p=(x, .006, z), g=(0, 20, 0), s=(r*(1.08 - .08*k)*k, .5 + .5*k, r*k))}
def quema(t, t0, t1, x, z, r=.5): k = min(1, (t - t0)/.08) if t >= t0 else 0; k *= 1 - sube(t, t1 - .6, t1); return {} if k <= .01 else {'FxQuema': dict(p=(x, .005, z), s=(r*k, 1, r*k))}

# ------------------------------------------------------------------------------ cómo se ve cada estado en quien lo recibe
def veneno(t, t0, t1, en='o:Cabeza', p=(0, 1.02, .02)):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .25, t1)
    if k < .02: return o
    for i in range(6): v = (t*.95 + i*.171) % 1.0; a = i*2.4; o[f'FxBurb{i}'] = dict(p=np.asarray(p, float) + V(math.cos(a)*.17 + .02*math.sin(t*5 + i), .10 + .42*v, math.sin(a)*.15), en=en, gira=False, s=k*(.75 + .35*(i % 3)/2)*math.sin(math.pi*min(1, v*1.05))**.5)
    return o
def cegado(t, t0, t1, en='o:Cabeza', p=(0, 1.40, 0), gy=GY):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): o[f'FxDuda{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.17, .05*math.sin(t*4 + i*2) + (.06 if i == 1 else 0), 0), en=en, gira=False, g=(0, gy, 14*math.sin(t*3 + i*2)), s=k*(1.05 if i == 1 else .8))
    return o
def aturdido(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.22):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .18, t1)
    if k < .02: return o
    for i in range(5): a = TAU*(t*1.05 + i/5); o[f'FxGiro{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, .022*math.sin(t*9 + i*2), math.cos(a)*r), en=en, gira=False, g=(0, -50, t*200 + 40*i), s=k*1.1)
    return o
def frenado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=-90):
    k = pulso(t, t0, t0 + .2, t1 - .25, t1); return {} if k < .02 else {'FxCaracol': dict(p=np.asarray(p, float) + V(0, .012*abs(math.sin(t*4)), 0), en=en, gira=False, g=(0, gy + 12*math.sin(t*1.4), 0), s=(k*1.5, k*1.5*(1 + .10*math.sin(t*4)), k*1.5*(1 - .10*math.sin(t*4))))}
def debilitado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=GY):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): v = (t*1.1 + i/3) % 1.0; o[f'FxBaja{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.15, .14 - .22*v, 0), en=en, gira=False, g=(0, gy, 0), s=k*1.05*math.sin(math.pi*v)**.6)
    return o
def quemado(t, t0, t1, en='o:Pecho'):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .3, t1)
    if k < .02: return o
    for i, q in enumerate(((.17, .86, .06), (-.15, .74, .10), (.05, .62, -.14), (-.10, .92, -.10))): f = .85 + .30*math.sin(t*19 + i*1.7); o[f'FxFuego{i}'] = dict(p=q, en=en, gira=False, g=(0, -50 + 20*math.sin(t*7 + i), 8*math.sin(t*13 + i)), s=(k*.95, k*f*1.05, k*.95))
    return o
def elevado(t, t0, t1, C, i=0):
    """Aros que suben por debajo: algo te tiene en el aire."""
    o = {}; k = pulso(t, t0, t0 + .10, t1 - .15, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for j in range(3): v = (t*1.6 + j/3) % 1.0; o[f'FxSube{j}'] = dict(p=(p[0], max(.02, (p[1] - .42)*v), p[2]), s=(k*(1.15 - .35*v), k, k*(1.15 - .35*v)))
    return o
def enredado(t, t0, t1):
    k = pulso(t, t0, t0 + .10, t1 - .06, t1); return {} if k < .02 else {f'FxNudo{i}': dict(p=(0, y, 0), en=e, s=(k*s*(1 + .4*(1 - k)), k, k*s)) for i, (y, e, s) in enumerate(((.66, 'o:Pecho', 1.02), (.80, 'o:Pecho', 1.10), (.52, 'o:Cadera', 1.0)))}
def asustado(t, t0, t1, p=(0, 1.44, 0), en='o:Cabeza', gy=GY): k = pulso(t, t0, t0 + .08, t1 - .15, t1); return {} if k < .02 else {'FxGrito': dict(p=np.asarray(p, float) + V(.010*math.sin(t*61), .02, 0), en=en, gira=False, g=(0, gy, 6*math.sin(t*50)), s=k*1.1)}
def empujado(t, t0, t1, C):
    """Rayas de velocidad detrás del que sale empujado."""
    o = {}; k = pulso(t, t0, t0 + .05, t1 - .12, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for i, (x, y) in enumerate(((.16, .85), (-.18, .62), (.10, .40), (-.08, .98))): o[f'FxRaya{i}'] = dict(p=(p[0] + x, y, p[2] - .42 - .06*i), s=(k, k, .42*k + .06*math.sin(t*40 + i)))
    return o

# ------------------------------------------------------------------------------ ánimo
def lagrimas(t, t0, t1, f=1.0, vel=1.1):
    o = {}
    for l, g, d in (('D', 1, 0.0), ('I', -1, .5)):
        if t0 <= t <= t1: v = ((t - t0)*vel + d) % 1.0; o['FxLagrima' + l] = dict(d=(g*.030*v, -.01 - .30*max(0, v - .30)**1.5*1.4, .010*math.sin(v*3) - .03*max(0, v - .6)), s=f*1.25*min(1, v/.3)*(1 if v < .92 else max(0, (1 - v)/.08)))
    return o
def sudor(t, t0, t1, l='D', s=1.1): return {} if not t0 < t < t1 else {'FxSudor' + l: dict(d=(0, -.10*sube(t, t0 + .25, t1), 0), s=s*pulso(t, t0, t0 + .14, t1 - .12, t1))}
def rubor(t, t0, t1, s=1.1): k = s*pulso(t, t0, t0 + .25, t1 - .25, t1); return {} if k < .02 else {'FxRuborD': dict(s=k), 'FxRuborI': dict(s=k)}
def corazones_(t, t0, c=(0, 1.5, .1), dur=1.3, n=4, r=.28): return corazones(t, t0, dur, c, n, r)
def moscas(t, t0, t1, en='Cabeza', p=(0, 1.30, 0), r=.30, n=3):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .2, t1)
    if k < .02: return o
    for i in range(n): a = TAU*(t*(.55 + .09*i)*(1 if i % 2 else -1) + i/n); q = np.asarray(p, float) + V(math.sin(a)*r*(1 + .15*math.sin(t*5 + i)), .06*math.sin(t*7 + i*2.4), math.cos(a)*r); o[f'FxMosca{i}'] = dict(p=q, en=en, gira=False, g=(0, math.degrees(a) + (90 if i % 2 else -90), 20*math.sin(t*31)), s=k*1.15)
    return o
def nube_triste(t, t0, t1, p=(0, 1.72, .02)):
    k = pulso(t, t0, t0 + .3, t1 - .3, t1); o = {}
    if k < .02: return o
    o['FxNube'] = dict(p=np.asarray(p, float) + Y*.012*math.sin(t*3), g=(0, -30, 3*math.sin(t*2)), s=1.25*k)
    for i in range(6): v = (t*1.9 + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.045*(i - 2.5), -.06 - .30*v, .03*math.sin(i*2)), s=k*1.1*min(1, (1 - v)/.1))
    return o
def petalo(i, t, t0, a, dur=1.4, viento=(.10, 0, .05)):
    """Un pétalo que cae meciéndose."""
    u = (t - t0)/dur
    if u < 0: return {}
    v = min(1.0, u); a = np.asarray(a, float); p = a + np.asarray(viento, float)*v + V(.07*math.sin(v*9 + i), 0, .05*math.sin(v*7 + 2*i)); p[1] = max(.012, a[1]*(1 - v**1.25)); return {f'FxPetalo{i}': dict(p=p, g=(24*math.sin(v*9 + i)*(v < 1), 60*i + 140*v, 40*math.sin(v*8 + i)*(v < 1)), s=1.15)}

# ------------------------------------------------------------------------------ la versión para el juego
# El aviso del piso, lo que queda en él y los estados del que recibe los pone el juego (a él le consta si le pegó): acá se callan.
if JUEGO:
    _nada = lambda *a, **k: {}
    marca = franja = cuna = charco = quema = veneno = cegado = frenado = debilitado = quemado = elevado = enredado = asustado = empujado = _nada
    _estrellitas = aturdido
    def aturdido(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _estrellitas(t, t0, t1, en, *a, **k)
