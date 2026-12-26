"""Efectos del Bisonte Blindado: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Lo sólido va aquí: avisos del piso, grietas, piedras, el lazo de lana, el muro, las señales de cada estado. Polvo, vapor, chispas y luces son
partículas: las pone bisonte_video.py, que lee de estas piezas dónde y cuándo.

Un color, un estado, igual que con el Zorrillo Granadero (las señales sobre el que recibe son las mismas): rojo embiste y provoca, naranjo derriba,
amarillo aturde y devuelve, celeste protege y eleva, coral enreda.
"""
import math, os
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, junta, notas, zetas, corazones, tajo
import zorrillo_fx as ZF
from zorrillo_fx import onda, elevado, enredado, empujado, lagrimas, sudor, rubor, moscas, nube_triste, marca, franja
import bisonte as B
from bisonte import R0, R1, R2, R3, EC, cara_, HC, letras, rgb, mz, EW, EH, esc_p, pezuna, S1, S2

JUEGO = os.environ.get('BISONTE_JUEGO') == '1'          # lo prende bisonte_juego.py: la versión que se mete al juego
GY = 0 if JUEGO else 50          # al bisonte se lo filma desde su derecha (el escudo va en la zurda y taparía la cara); en el juego, el jugador lo tiene de frente
def _derecha(f):
    # las señales del zorrillo miran a su cámara (-50); aquí, a la del bisonte
    def g(*a, **k):
        o = f(*a, **k); [v.__setitem__('g', (v['g'][0], GY, v['g'][2])) for v in o.values() if isinstance(v.get('g'), tuple) and v['g'][1] == -50]; return o
    return g
golpe, palabra_, cegado, aturdido, debilitado, asustado = map(_derecha, (ZF.golpe, ZF.palabra_, ZF.cegado, ZF.aturdido, ZF.debilitado, ZF.asustado))
def frenado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=90): return ZF.frenado(t, t0, t1, p, en, gy)
def corazones_(t, t0, c=(0, 1.7, .3), dur=1.4, n=4, r=.32): return corazones(t, t0, dur, c, n, r)

BLANCO, NEGRO = rgb('#fffaf0'), rgb('#1c161a')
PALABRAS = dict(FxPum=('PUM!', .21, 'FxSol', 6), FxTonk=('TONK!', .21, 'FxSol', -6), FxCrac=('CRAC!', .21, 'FxNaranja', 6), FxBum=('BUM!', .28, 'FxNaranja', -6), FxMuu=('MUUU!', .30, 'FxRojo', -4), FxClac=('CLAC', .11, 'FxSol', 4), FxPerdon=('PERDÓN', .13, 'FxRosa', 3), FxZas=('ZAS!', .19, 'FxCoral', -6), FxPoc=('POC!', .16, 'FxSol', 6), FxAlerta=('!', .22, 'FxRojo', 4), FxAlerta2=('!!', .20, 'FxRojo', -4), FxEpa=('?', .20, 'FxSol', 0))
TONOS = ('FxNaranja', 'FxRojo', 'FxSol', 'FxAgua', 'FxCoral')          # avisos: 0 derriba, 1 embiste, 2 aturde, 3 protege o eleva, 4 enreda

def piezas(m):
    from shinobi import palabra, plana, grumo, TRAZOS; letras(); TRAZOS['Ó'] = TRAZOS['O'] + [[(.44, 1.16), (.72, 1.36)]]; R = 'Bisonte'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1]))))); o = V(0, 0, 0)
    estre = lambda r1, r0, n_, k=1.0, f=0.0: [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/n_ + f, (r1 if j % 4 == 0 else r1*.68) if j % 2 == 0 else r0) for j in range(n_))]
    for i in range(7): F(f'FxEstrella{i}'); [plana(m, estre(.18, .050, 16, k), .012 + z*1.6, mt) for mt, k, z in (('FxNaranja' if i % 2 else 'FxRojo', 1.0, 0), ('FxSol', .72, .010), ('Brillo', .42, .018))]
    for i in range(3):          # medialunas: la del escudo, la de los cuernos y la del brazo
        F(f'FxTajo{i}')
        for mt, w, h, r0 in ((('FxSol', 'FxAgua', 'FxCoral')[i], .24, .004, 1.0), ('Brillo', .115, .008, 1.012)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); q = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([q*(r0 + .012), q*(r0 - f*.35) + Y*h, q*(r0 - f), q*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mt, jit=0)
    for k in range(3):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxSol', 'FxRojo', 'FxNaranja')[k] if i > 1 else 'Brillo', jit=0)
    for i in range(5): F(f'FxOnda{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .004), (.955, .024), (.86, .006), (.86, .002), (1.0, .002))], BLANCO, TONOS[i], (False, False), jit=0)
    for i in range(5): F(f'FxAnillo{i}'); aro_(m, o, Z, 1.0, .045, BLANCO, TONOS[i], n=30, n2=5)
    for i, mt in enumerate(TONOS):
        F(f'FxMarca{i}'); aro_(m, V(0, .006, 0), Y, 1.0, .030, BLANCO, mt, n=44, n2=4, arriba=Z)
        for k in range(8): a = TAU*k/8; q, t = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); m.loft([np.array([q*r + t*w + Y*.004, q*r + Y*.012, q*r - t*w + Y*.004]) for r, w in ((.96, .060), (.86, .036), (.78, .002))], BLANCO, mt, jit=0)
        F(f'FxLleno{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/40 for j in range(40))]) for r, y in ((1.0, .003), (.975, .010), (.93, .003))], BLANCO, mt, (False, False), jit=0)
    for n, mt, n_ in (('FxFranja', 'FxRojo', 11), ('FxFranjaB', 'FxNaranja', 9), ('FxFranjaC', 'FxCoral', 9)):
        F(n); [m.caja(V(x*.5, .006, 0), X, Y, Z, (.012, .004, .5), BLANCO, mt, b=.2, jit=0) for x in (1, -1)]; [m.loft([np.array([V(w, .005, z), V(0, .010, z), V(-w, .005, z)]) for z, w in ((q - .022, .28), (q + .026, .002))], BLANCO, mt, jit=0) for q in np.linspace(-.44, .44, n_)]
    for n, (tx, al, mt, gi) in PALABRAS.items(): F(n); palabra(m, o, tx, al, mt, BLANCO, gira=gi, crece=.05)
    # el piso que se parte: tramos de grieta, piedras y el cráter
    T0, T1, T2 = rgb('#7a6248'), rgb('#5c4835'), rgb('#2a1f1a')
    for i in range(9):
        F(f'FxGrieta{i}'); r = np.random.default_rng(40 + i); zz = np.linspace(-.02, 1.02, 7); xx = [0] + list(r.uniform(-.055, .055, 5)) + [0]; w = [.085*(1 + .4*math.sin(j*2.1 + i)) for j in range(7)]
        for k, mt, y, c in ((1.5, 'Tela', .008, T1), (1.0, 'FxNaranja', .013, BLANCO), (.58, 'Tinta', .017, NEGRO)): m.loft([np.array([V(x + w_*k, .001, z), V(x + w_*k*.8, y, z), V(x - w_*k*.8, y, z), V(x - w_*k, .001, z)]) for x, w_, z in zip(xx, w, zz)], c, mt, jit=.05 if mt == 'Tela' else 0)
        for s in (1, -1):
            for z in (.22, .68): h = r.uniform(.05, .11); m.caja(V(s*(.15 + r.uniform(0, .04)), h*.35, z + r.uniform(-.1, .1)), uni(V(1, s*.55, r.uniform(-.2, .2))), uni(V(-s*.55, 1, .1)), Z, (.085, h*.5, .10), T0 if s > 0 else T1, 'Tela', b=.4, jit=.10)
    for i in range(12): F(f'FxRoca{i}'); grumo(m, o, .055 + .012*(i % 4), lil(T1, rgb('#a0866a')), 'Tela', 70 + i, n=6, picos=.35)
    F('FxCrater'); r = np.random.default_rng(6); m.loft([np.array([V(math.cos(a)*q*(1 + .10*math.sin(a*5 + 1) + .06*math.sin(a*11)), y, math.sin(a)*q*(1 + .10*math.sin(a*5 + 1) + .06*math.sin(a*11))) for a in (TAU*j/40 for j in range(40))]) for q, y in ((.62, .003), (.58, .010), (.02, .012))], [T1, T1*.85], 'Tela', (False, True), jit=.10)
    for k in range(11):
        a = TAU*k/11 + r.uniform(-.12, .12); L = r.uniform(.78, 1.0); P = [V(math.cos(a + d)*q, 0, math.sin(a + d)*q) for q, d in ((.10, 0), (.34*L, r.uniform(-.13, .13)), (.62*L, r.uniform(-.10, .10)), (L, r.uniform(-.05, .05)))]
        for w, y, mt, c in ((.034, .014, 'FxNaranja', BLANCO), (.020, .018, 'Tinta', NEGRO)): m.loft([np.array([p + V(-math.sin(a), 0, math.cos(a))*w*f + Y*.002, p + Y*y, p - V(-math.sin(a), 0, math.cos(a))*w*f + Y*.002]) for p, f in zip(P, (1.2, 1, .7, .05))], c, mt, jit=0)
    # el lazo de lana
    for i in range(16): F(f'FxSoga{i}'); m.loft([ovalo(V(0, 0, z), X, Y, .022, .022, n=6, p=2) for z in (0, 1)], R1 if i % 3 else B.B0, 'Tela', jit=.04)
    F('FxLazo'); cordel(m, [V(math.sin(g), .02*math.sin(3*g), math.cos(g)) for g in np.linspace(0, TAU, 30)], .075, [R1, R2], 'Tela', cierra=True)
    for i in range(3): F(f'FxNudo{i}'); cordel(m, [V(math.sin(g)*.205, .022*math.sin(g*2 + i), math.cos(g)*.18) for g in np.linspace(0, TAU, 26)], .019, [R1, R0], 'Tela', cierra=True)
    # el muro: hexágonos de luz en arco, y el filo encendido del escudo
    F('FxMuro'); s_ = .30
    for f in range(4):
        for k in range(-3, 4):
            a = math.radians((k + .5*(f % 2))*17.5); y = .20 + f*s_*.90; ce = V(math.sin(a)*1.55, y, math.cos(a)*1.55); la, n_ = V(math.cos(a), 0, -math.sin(a)), V(math.sin(a), 0, math.cos(a))
            if abs(k + .5*(f % 2)) > 3.2: continue
            for r_, w, mt in ((s_*.52, .011, 'FxAgua'), (s_*.36, .004, 'Brillo')): m.tubo([ce + la*math.sin(g)*r_ + Y*math.cos(g)*r_ for g in np.linspace(0, TAU, 7)], [w]*7, BLANCO, mt, n=4, jit=0, tapas=(False, False))
    con = [(EW*u, -EH) for u in (-.70, 0, .70)] + [(EW, -.44), (EW, 0), (EW, .44)] + [(EW*u, EH) for u in (.70, 0, -.70)] + [(-EW, .44), (-EW, 0), (-EW, -.44), (-EW*.70, -EH)]
    for n, mt in (('FxFiloS', 'FxSol'), ('FxFiloA', 'FxAgua'), ('FxFiloR', 'FxRojo')): F(n, o, 'Escudo'); m.tubo([esc_p(x*1.03, y*1.02, .022) for x, y in con], [.030]*len(con), BLANCO, mt, n=5, jit=0, tapas=(False, False)); pezuna(m, lambda x, y: esc_p(x, -.080 + y, .043), .126, BLANCO, mt)
    for i in range(4):          # las olas del bramido
        F(f'FxOla{i}'); [m.tubo([V(math.sin(a)*r_, math.sin(a*15)*.030, math.cos(a)*r_) for a in np.radians(np.linspace(-40, 40, 33))], [w*min(1, .15 + 3.4*(1 - abs(k - 16)/16)**.8*.6) for k in range(33)], BLANCO, mt, n=5, jit=0) for r_, w, mt in ((1.0, .0135, 'FxRojo'), (.955, .0075, 'FxNaranja'), (.915, .0045, 'FxSol'))]
    # las señales de cada estado, iguales a las del zorrillo
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, 'FxLila', BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .056 if j % 2 == 0 else .025) for j in range(10))], .016, 'FxSol')
    Yo = (rgb('#ffe9a0'), rgb('#f2b63a'), rgb('#b9791c')); F('FxCaracol'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: Yo[2] if u < .3 or u > .7 else Yo[1], 'Goma', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], R2, 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], Yo[0], 'Goma', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], Yo[0], 'Goma', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, 'FxAgua')
    for i in range(3): F(f'FxSube{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/30 for j in range(30))]) for r, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, 'FxAgua', (False, False), jit=0)
    F('FxGrito'); palabra(m, o, '!', .24, 'FxRosa', BLANCO)
    for i in range(4): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, 'Brillo', jit=0)
    F('FxToro')          # provocado: una cabeza con cuernos, roja
    for s in (1, -1): m.tubo([V(s*.050, .040, 0), V(s*.110, .044, 0), V(s*.142, .088, 0), V(s*.128, .140, 0)], [.026, .024, .015, .002], BLANCO, 'FxRojo', n=6, arriba=Z, jit=0); m.gema(V(s*.034, .016, .030), Z, .016, .008, BLANCO, 'Brillo', n=7); m.gema(V(s*.018, -.052, .034), Z, .009, .005, NEGRO, 'Tinta', n=6)
    plana(m, [V(x, y, 0) for x, y in ((.072, .066), (.080, .010), (.050, -.070), (.022, -.092), (-.022, -.092), (-.050, -.070), (-.080, .010), (-.072, .066), (0, .078))], .036, 'FxRojo')
    # ánimo
    for i in range(4): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.070, y*.070, 0) for x, y in H], .028, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.034, .034, .022), Z, .011, .006, BLANCO, 'Brillo', n=6)
    for i in range(3):
        F(f'FxNota{i}'); mt = ('FxSol', 'FxCoral', 'FxAgua')[i]; m.gema(V(-.018, -.040, 0), Z, .028, .014, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.006, -.036, 0), V(.006, .050, 0), V(.034, .030, 0), V(.040, .008, 0)], [.0070, .0070, .009, .002], BLANCO, mt, n=5, jit=0); F(f'FxZzz{i}'); k = .040 + .012*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0105]*4, BLANCO, 'FxAgua', n=5, arriba=Z, jit=0)
    for i in range(3): F(f'FxMosca{i}'); bola(m, o, (.014, .012, .019), NEGRO, 'Tinta', n=8); [m.mechon(V(s*.006, .008, -.002), V(s*.8, .55, -.35), .032, .012, .002, rgb('#cfe6f2'), BLANCO, arriba=Y, mat='Goma') for s in (1, -1)]
    F('FxNube'); [grumo(m, V(x, y, 0), r_, lil(rgb('#4d5a78'), rgb('#a9b6d0')), 'Humo', 50 + i, n=8) for i, (x, y, r_) in enumerate(((0, 0, .085), (.085, -.012, .062), (-.085, -.010, .064), (.040, .040, .055)))]
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for i in range(8): F(f'FxHoja{i}'); m.mechon(V(0, 0, -.035), Z, .075, .022, .004, rgb('#4f8a34'), rgb('#9fcf5a'), arriba=Y, dobla=(0, .3, 0), mat='Tela')
    for l, s in (('D', 1), ('I', -1)):
        c = cara_(s*50, 0, .012); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.030, .004), (-.023, .018), (-.006, .023), (.014, .014), (.036, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.007, -.004, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = V(s*.215, 1.330, .470); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.034, .005), (-.026, .020), (-.006, .025), (.016, .014), (.040, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .020), Z, .006, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*44, -7, .004); n = uni(c - HC); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.036*k + w*math.sin(a)*.021*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)

# ------------------------------------------------------------------------------ avisos y golpes
def linea(t, t0, t1, a, b, ancho=.6, que='FxFranja'):
    q = franja(t, t0, t1, a, b, ancho); return {que: q['FxFranja']} if q else {}
def zona(i, t, t0, t1, p, r):
    """Un círculo que se queda: el terreno que manda."""
    k = min(1, max(0, (t - t0)/.22)); k = 1 - (1 - k)**2.4; k *= 1 - sube(t, t1 - .25, t1); return {} if k < .02 else {f'FxMarca{i}': dict(p=(p[0], .012, p[-1]), g=(0, 14*t, 0), s=(r*k, 1, r*k))}
def grieta(t, t0, a, b, n=8, t1=99, vel=.045):
    """La grieta corre desde a hasta b, tramo por tramo."""
    a, b = V(a[0], 0, a[-1]), V(b[0], 0, b[-1]); d = b - a; L = float(np.linalg.norm(d))/n; g = math.degrees(math.atan2(d[0], d[2])); o = {}
    for i in range(n):
        k = lim((t - t0 - i*vel)/.09); k = (k + .25*math.sin(math.pi*k))*(1 - sube(t, t1 - .4, t1))
        if k > .02: o[f'FxGrieta{i}'] = dict(p=a + d*(i/n) + Y*(.004 - .06*(1 - min(1, k))), g=(0, g, 0), s=(1.25*min(1, k*1.2), k, L*1.05))
    return o
def rocas(t, t0, p, r=.5, n=(0, 6), h=.7, dur=.75, s=1.2, abre=1.0):
    """Piedras que saltan con el golpe y vuelven a caer."""
    o = {}
    for j, i in enumerate(range(*n)):
        u = (t - t0 - .01*(j % 3))/(dur*(.8 + .3*((j*.37) % 1)))
        if not 0 <= u < 1.25: continue
        a = j*2.39996 + .5; v = min(1, u); hh = h*(.6 + .5*((j*.53) % 1)); d = V(math.cos(a), 0, math.sin(a)); o[f'FxRoca{i}'] = dict(p=V(p[0], .05, p[-1]) + d*r*(.35 + .85*abre*v) + Y*4*hh*v*(1 - v), g=(300*v + 40*j, 200*v, 90*j), s=s*(1 - .999*lim((u - 1.0)/.25)))
    return o
def crater(t, t0, p, r=1.0, t1=99): k = lim((t - t0 + 1e-6)/.10); k = 1 - (1 - k)**2; k *= 1 - sube(t, t1 - .5, t1); return {} if k < .02 or t < t0 else {'FxCrater': dict(p=(p[0], .004, p[-1]), g=(0, 20, 0), s=(r*k, 1, r*k))}
def impacto(i, t, t0, p, s=1.0, tono=0, gy=GY, piso=False, en=None):
    """Estrella y aro en el punto exacto del golpe."""
    o = golpe(i, t, t0, p, 1.15*s, en, gy); u = (t - t0 + 1e-6)/.24; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .34*q); o[f'FxAnillo{tono}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*max(.02, (1 - u)**.8)), **ex)
    if piso: o.update(onda(tono, t, t0, p[0], p[-1], 1.0*s))
    return o
def filo(t, t0, t1, que='S', f=1.0):
    """El borde del escudo encendido."""
    k = pulso(t, t0, t0 + .10, t1 - .12, t1)*f*(1 + .035*math.sin(t*26)); return {} if k < .05 else {'FxFilo' + que: dict(s=k)}
def muro(t, t0, t1, p=(0, 0, 0), yaw=0, s=1.0): k = min(1, max(0, (t - t0)/.30)); k = (1 - (1 - k)**3 + .10*math.sin(math.pi*k))*(1 - sube(t, t1 - .22, t1)); return {} if k < .02 else {'FxMuro': dict(p=(p[0], .02, p[-1]), g=(0, yaw, 0), s=(s*(.45 + .55*k), s*k, s*(.45 + .55*k)*(1 + .012*math.sin(t*9))))}
def olas(t, t0, t1, p, yaw=0, r=3.4, cada=.17, n=4):
    """El bramido avanza en olas."""
    o = {}
    for i in range(n):
        for k in range(8):
            s0 = t0 + cada*(i + n*k); u = (t - s0)/.55
            if s0 < t1 and 0 <= u < 1: q = .35 + (r - .35)*(1 - (1 - u)**1.5); o[f'FxOla{i}'] = dict(p=np.asarray(p, float) - Y*.25*u, g=(0, yaw, 10*math.sin(i*2.1)), s=(q, 1 + 1.2*u, q)) if u < .92 else dict(p=p, s=.002)
    return o
def soga(a, b, n=14, cae=.10, de=0, onda_=0.0, t=0.0):
    """El lazo de lana entre dos puntos."""
    a, b = np.asarray(a, float), np.asarray(b, float); d0 = b - a; la = uni(np.cross(Y, d0)) if np.linalg.norm(np.cross(Y, d0)) > 1e-4 else X; P = [a + d0*k/n - Y*cae*4*(k/n)*(1 - k/n) + (la*math.sin(k*1.1 - t*22) + Y*math.cos(k*1.3 - t*19))*onda_*math.sin(math.pi*k/n) for k in range(n + 1)]; o = {}
    for k in range(n): d = P[k + 1] - P[k]; L = max(1e-4, float(np.linalg.norm(d))); z = d/L; x = uni(np.cross(Y, z) if abs(z[1]) < .95 else X); o[f'FxSoga{k + de}'] = dict(p=P[k], g=np.column_stack([x, np.cross(z, x), z]), s=(1, 1, L*1.02))
    return o
def provocado(t, t0, t1, p=(0, 1.46, 0), en='o:Cabeza', gy=GY):
    """Una cabeza con cuernos: solo le puedes pegar a él."""
    k = pulso(t, t0, t0 + .12, t1 - .2, t1); return {} if k < .02 else {'FxToro': dict(p=np.asarray(p, float) + V(0, .015*math.sin(t*6), 0), en=en, gira=False, g=(0, gy, 5*math.sin(t*9)), s=k*(1.15 + .12*abs(math.sin(t*7))))}
def hojas(t, t0, p, n=(0, 8), dur=1.2, r=.5):
    o = {}
    for j, i in enumerate(range(*n)):
        u = (t - t0)/(dur*(.8 + .05*j))
        if 0 <= u < 1: a = j*2.4; o[f'FxHoja{i}'] = dict(p=np.asarray(p, float) + V(math.cos(a)*r*u**.6, .35*math.sin(math.pi*u*.9)*(1 - .4*u) - .10*u, math.sin(a)*r*u**.6), g=(200*u + 50*j, 140*j, 260*u), s=1.1*min(1, (1 - u)/.15))
    return o

# ------------------------------------------------------------------------------ la versión para jugar
if JUEGO:          # los avisos del piso, los estados del que recibe y lo que marca un golpe los pone el juego, cuando le consta que pegó
    _nada = lambda *a, **k: {}
    _giros = aturdido
    def aturdido(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _giros(t, t0, t1, en, *a, **k)
    marca = franja = linea = zona = impacto = elevado = enredado = empujado = cegado = debilitado = asustado = frenado = provocado = grieta = _nada
    pega_ = da_ = _nada
else: pega_, da_ = palabra_, onda          # la palabra y la onda de un golpe que alcanzó a alguien
