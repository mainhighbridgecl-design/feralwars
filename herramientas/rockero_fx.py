"""Efectos del Jabalí Rockero: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).

Lo sólido va aquí (ondas de sonido, marcas del piso, el vinilo del solo, púas, barro y las señales de cada estado). Humo, fuego, chispas y polvo son
partículas: las pone rockero_video.py, que lee de estas piezas dónde y cuándo.

La regla que hace que se entienda: un color, un estado. La marca del piso, la onda y la señal sobre el rival son del color que dice rockero_tabla.py.
Y Fusa cuenta: cada golpe de baqueta muestra su número (cuenta).
"""
import math, os
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, chispa, aro, dice, junta, notas, zetas, corazones, tajo
import rockero as Ro, rockero_tabla as TB
from rockero import pua, platillo, letras, EC, cara_, HC, CUE

BLANCO, NEGRO = rgb('#fffaf0'), rgb('#1c161a')
JUEGO = os.environ.get('ROCKERO_JUEGO') == '1'          # lo prende rockero_juego.py: la versión que se mete al juego
GY = 0 if JUEGO else -50          # hacia dónde miran las palabras y los números: a la cámara del video o al jugador, que lo tiene de frente
EST = ('empujado', 'aturdido', 'derribado', 'elevado', 'frenado', 'cegado', 'debilitado', 'quemado', 'aterrorizado', 'atraido', 'danio')          # el número de cada color
COL = {e: (TB.ESTADOS[e][1] if e in TB.ESTADOS else '#f22a2a') for e in EST}; NUM = {e: i for i, e in enumerate(EST)}
MATE = {e: 'FxE_' + e for e in EST}
PALABRAS = dict(FxPum=('PUM!', .24, 'danio', 6), FxCrac=('CRAC!', .24, 'danio', -6), FxChan=('CHAN!', .28, 'empujado', -5), FxTon=('TOOON!', .26, 'empujado', 5), FxSkri=('SKRIII!', .20, 'debilitado', -4), FxBom0=('BOM', .20, 'frenado', 5), FxBom1=('BOM', .24, 'frenado', -5), FxBom2=('BOM!', .29, 'frenado', 6), FxTin=('TIN!', .19, 'atraido', 5), FxTss=('TSSS!', .18, 'danio', -6), FxGroa=('GROAAA!', .25, 'aterrorizado', 5), FxPlaf=('PLAF!', .23, 'derribado', -6), FxFlop=('FLOP!', .19, 'cegado', 5), FxZas=('ZAS!', .24, 'elevado', -6), FxSolo=('CHAAAN!', .32, 'aturdido', 5),
                FxAlerta=('!', .24, 'danio', 4), FxAlerta2=('!!', .22, 'danio', -4), FxEpa=('?', .21, 'aturdido', 0), FxOtra=('OTRA!', .20, 'aturdido', 4), FxGracias=('GRACIAS', .15, 'empujado', 3))
DIG = {'1': [[(.22, .78), (.52, 1.0), (.52, 0)], [(.22, 0), (.82, 0)]], '2': [[(.08, .78), (.30, 1.0), (.70, 1.0), (.90, .76), (.80, .52), (.10, 0), (.92, 0)]], '3': [[(.10, .90), (.42, 1.0), (.82, .86), (.78, .60), (.40, .52), (.82, .42), (.88, .16), (.50, 0), (.10, .10)]], '4': [[(.70, 0), (.70, 1.0), (.06, .30), (.96, .30)]]}

def _lin(h): c = rgb(h); return tuple(float(x) for x in np.where(np.asarray(c) <= .04045, np.asarray(c)/12.92, ((np.asarray(c) + .055)/1.055)**2.4))
def piezas(m):
    from shinobi import palabra, plana, grumo; T = letras(); T.update(DIG); R = 'Jabali'; F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda *q: mz(a, b, min(1, max(0, .5 + .5*float([w for w in q if np.ndim(w) == 1][-1][1])))))
    for e in EST: c = _lin(COL[e]); m.material(MATE[e], tuple(.05*x + .008 for x in c), emis=c, fuerza=1.12, rug=.7)
    ring = lambda r, y, n=40: np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/n for j in range(n))]); o = V(0, 0, 0)
    estre = lambda r1, r0, n_, k=1.0, f=0.0: [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/n_ + f, (r1 if j % 4 == 0 else r1*.68) if j % 2 == 0 else r0) for j in range(n_))]
    for i in range(8): F(f'FxEstrella{i}'); [plana(m, estre(.17, .048, 16, k), .012 + z*1.6, mt) for mt, k, z in (('FxNaranja' if i % 2 else 'FxRojo', 1.0, 0), ('FxSol', .72, .010), ('Brillo', .42, .018))]
    for i, e in enumerate(EST[:-1]): F(f'FxEstV{i}'); [plana(m, estre(.17, .060, 16, k), .012 + z*1.6, mt) for mt, k, z in ((MATE[e], 1.0, 0), ('Brillo', .50, .012))]
    for i in range(4):          # medialunas del filo: roja, blanca, celeste y hueso
        F(f'FxTajo{i}')
        for mt, w, h, r0 in ((('FxRojo', 'FxRojo', MATE['elevado'], MATE['empujado'])[i], .24, .004, 1.0), (('FxSol', 'Brillo', 'Brillo', 'Brillo')[i], .115, .008, 1.012)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); u = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([u*(r0 + .012), u*(r0 - f*.35) + Y*h, u*(r0 - f), u*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mt, jit=0)
    for k in range(3):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxRojo', MATE['elevado'], 'FxNaranja')[k] if i > 1 else 'Brillo', jit=0)
    for i, e in enumerate(EST): F(f'FxOnda{i}'); m.loft([ring(r, y) for r, y in ((1.0, .004), (.960, .028), (.875, .008), (.875, .002), (1.0, .002))], BLANCO, MATE[e], (False, False), jit=0)
    for i in range(3): F(f'FxPiso{i}'); m.loft([ring(r, y) for r, y in ((1.0, .004), (.985, .085), (.955, .110), (.915, .060), (.90, .004))], BLANCO, MATE['frenado'], (False, False), jit=0); m.loft([ring(r, y) for r, y in ((1.004, .004), (1.012, .010), (.89, .010))], BLANCO, 'Brillo', (False, False), jit=0)          # la onda del bombo: alta, para que se vea que hay que saltarla
    for i in range(5): F(f'FxAnillo{i}'); aro_(m, o, Z, 1.0, .045, BLANCO, (MATE['empujado'], 'FxRojo', MATE['aturdido'], MATE['debilitado'], MATE['aterrorizado'])[i], n=30, n2=5)
    # ondas de sonido: arcos con forma de onda, que viajan hacia adelante
    for i in range(6):
        F(f'FxAcorde{i}'); A = np.linspace(-46, 46, 47); zig = lambda a, j: .055*(1 if j % 2 else -1)*(.35 + .65*math.cos(math.radians(a*1.9)))
        for mt, w, h, dr in ((MATE['empujado'], .060, .030, 0), ('FxRojo', .030, .046, .004)): m.loft([np.array([u*(1 + dr) + Y*(y + h), u*(1 + dr - w*.5) + Y*y, u*(1 + dr) + Y*(y - h), u*(1 + dr + w*.5) + Y*y]) for a, j in zip(A, range(47)) for u, y in ((V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))), zig(a, j)),)], BLANCO, mt, jit=0)
    for i in range(4):          # chillido: el mismo arco, más fino, de otro color
        F(f'FxChillo{i}'); A = np.linspace(-62, 62, 75); m.loft([np.array([u + Y*(y + .016), u*.984 + Y*y, u + Y*(y - .016), u*1.016 + Y*y]) for j, a in enumerate(A) for u, y in ((V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))), .030*(1 if j % 2 else -1)),)], BLANCO, MATE['debilitado'] if i < 2 else MATE['aterrorizado'], jit=0)
    # el círculo del piso avisa dónde y de qué color; el aro de adentro crece y al tocar el borde, cae
    for i, e in enumerate(EST):
        mt = MATE[e]; F(f'FxMarca{i}'); aro_(m, V(0, .006, 0), Y, 1.0, .026, BLANCO, mt, n=44, n2=4, arriba=Z)
        for k in range(8):          # adentro, ocho púas apuntando al centro
            a = TAU*k/8; u, t = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); m.loft([np.array([u*r + t*w + Y*.004, u*r + Y*.012, u*r - t*w + Y*.004]) for r, w in ((.955, .020), (.93, .052), (.87, .050), (.79, .018), (.77, .002))], BLANCO, mt, jit=0)
        F(f'FxLleno{i}'); m.loft([ring(r, y, 36) for r, y in ((1.0, .003), (.975, .010), (.93, .003))], BLANCO, mt, (False, False), jit=0)
    for e in ('empujado', 'derribado', 'atraido', 'quemado', 'danio'): F('FxFranja_' + e); [m.caja(V(x*.5, .006, 0), X, Y, Z, (.012, .004, .5), BLANCO, MATE[e], b=.2, jit=0) for x in (1, -1)]; [m.loft([np.array([V(w, .005, z*s), V(0, .010, z*s), V(-w, .005, z*s)]) for z, w in ((q - .035, .26), (q + .035, .002))], BLANCO, MATE[e], jit=0) for q in np.linspace(-.42, .42, 7) for s in ((-1 if e == 'atraido' else 1),)]          # en la que atrae, las flechas vienen
    for e in ('danio', 'cegado', 'aterrorizado', 'debilitado'): F('FxCuna_' + e); an = 40 if e != 'cegado' else 22; mt = MATE[e]; [m.tubo([V(math.sin(math.radians(g))*r, .008, math.cos(math.radians(g))*r) for r in (.10, 1.0)], [.010, .010], BLANCO, mt, n=4, jit=0) for g in (-an, an)]; [m.tubo([V(math.sin(math.radians(g))*r, .008, math.cos(math.radians(g))*r) for g in np.linspace(-an, an, 15)], [w]*15, BLANCO, mt, n=4, jit=0) for r, w in ((1.0, .010), (.66, .005), (.33, .004))]
    # el solo: un vinilo gigante; la aguja da una sola vuelta y cuando la cierra, suena el último acorde
    F('FxVinilo'); mt = MATE['aturdido']; [m.loft([ring(r, .004, 56), ring(r - w*.5, .004 + h, 56), ring(r - w, .004, 56)], BLANCO, mt, (False, False), jit=0) for r, w, h in ((1.0, .022, .012), (.90, .006, .004), (.80, .006, .004), (.70, .006, .004), (.60, .006, .004), (.50, .006, .004), (.40, .010, .006), (.16, .012, .008))]; [m.loft([np.array([V(math.sin(a)*r + math.cos(a)*w, .005, math.cos(a)*r - math.sin(a)*w), V(math.sin(a)*r, .012, math.cos(a)*r), V(math.sin(a)*r - math.cos(a)*w, .005, math.cos(a)*r + math.sin(a)*w)]) for r, w in ((.16, .018), (.38, .030))], BLANCO, mt, jit=0) for a in (TAU*k/6 for k in range(6))]
    F('FxAguja'); m.loft([np.array([V(w, .010, z), V(0, .026, z), V(-w, .010, z)]) for z, w in ((.02, .012), (.90, .010), (.93, .034), (1.0, .002))], BLANCO, 'Brillo', jit=0); m.gema(V(0, .012, 0), Y, .05, .02, BLANCO, 'Brillo', n=10)
    for i in range(24): F(f'FxVuelta{i}'); a0, a1 = TAU*i/24 + .012, TAU*(i + 1)/24 - .012; m.loft([np.array([V(math.sin(a)*r, y, math.cos(a)*r) for r, y in ((1.0, .008), (.965, .024), (.93, .008))]) for a in np.linspace(a0, a1, 4)], BLANCO, mt, jit=0)
    for n, (tx, al, e, gi) in PALABRAS.items(): F(n); palabra(m, o, tx, al, MATE[e], BLANCO, gira=gi, crece=.05)
    for k in '1234': F('FxNum' + k); palabra(m, o, k, .15, 'FxSol' if k != '4' else 'FxRojo', BLANCO)
    F('FxClic'); plana(m, estre(.075, .022, 12), .010, 'Brillo')
    # lo que vuela
    for i in range(5): F(f'FxPua{i}'); pua(m, o, Z, Y, 5.2, BLANCO, 'FxRojo'); pua(m, V(0, .004, 0), Z, Y, 3.2, BLANCO, 'FxSol')
    F('FxPlato'); platillo(m, o, .30); aro_(m, V(0, -.028, 0), Y, .300, .010, BLANCO, 'FxSol', n=28, n2=4)
    for i in range(12): F(f'FxCuerda{i}'); m.loft([ovalo(V(0, 0, z), X, Y, .010, .010, n=5, p=2) for z in (0, 1)], BLANCO, MATE['atraido'], jit=0)
    ba0, ba1, ba2 = rgb('#8a5a34'), rgb('#6a4226'), rgb('#4a2d1a')
    for i in range(7): F(f'FxBarro{i}'); grumo(m, o, .060 + .018*(i % 3), lil(ba2, ba0), 'Goma', 70 + i, n=8)
    F('FxMancha'); bo = [1 + .22*math.sin(3*a + 1) + .18*math.sin(5*a + .4) + .10*math.sin(9*a + 2) for a in (TAU*k/30 for k in range(30))]; q = lambda k, z: np.array([V(math.cos(TAU*j/30)*bo[j]*k, math.sin(TAU*j/30)*bo[j]*k*.82, z - .30*(k**2)*.12) for j in range(30)]); m.loft([q(.135, -.010), q(.130, .012), q(.095, .024), q(.004, .028)], [ba2, ba1, ba0], 'Goma', (False, True), jit=.05); [m.mechon(V(x, -.075, .010), (0, -1, .05), L, .020, .012, ba1, ba2, arriba=Z, mat='Goma', perfil=((0, .8), (.6, .8), (.9, 1), (1, .3))) for x, L in ((-.065, .10), (.010, .13), (.070, .08))]          # en plena cara
    F('FxCharco'); q = lambda k, y: np.array([V(math.cos(TAU*j/30)*bo[j]*k, y, math.sin(TAU*j/30)*bo[j]*k) for j in range(30)]); m.loft([q(.95, .003), q(.90, .012), q(.55, .016), q(.02, .014)], [ba2, ba1, ba1], 'Goma', (False, True), jit=.05)
    LL = [(0, -.02), (.042, -.012), (.060, .030), (.046, .072), (.062, .118), (.030, .092), (.020, .128), (.004, .205), (-.014, .132), (-.030, .090), (-.054, .128), (-.044, .066), (-.058, .026), (-.040, -.012)]
    for i in range(12): F(f'FxFuego{i}'); [plana(m, [V((x + .010*(1 if i % 2 else -1)*(y > .1))*k, y*k*(.92 + .08*(i % 3)) - .02*(1 - k), 0) for x, y in LL], .010 + z, mt) for mt, k, z in (('FxRojo', 1.0, 0), ('FxNaranja', .72, .012), ('FxSol', .42, .022))]
    F('FxQuema'); m.loft([np.array([V(x*w, .003 + y, z) for x, y in ((-1, 0), (-.55, .003), (.55, .003), (1, 0))]) for z, w in ((-.5, .10), (-.46, .34), (-.2, .40), (.1, .36), (.42, .40), (.5, .12))], [rgb('#5a4a3c'), rgb('#33291f'), rgb('#5a4a3c')], 'Tela', (False, False), jit=.05)
    # las señales de cada estado, las mismas que usan los otros monstruos
    for i in range(3): F(f'FxDuda{i}'); palabra(m, o, '?', .15 + .02*i, MATE['cegado'], BLANCO)
    for i in range(5): F(f'FxGiro{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/10 + math.pi/2, .056 if j % 2 == 0 else .025) for j in range(10))], .016, MATE['aturdido'])
    F('FxCaracol'); am0, am1, am2 = rgb('#ffe98a'), rgb('#f2c22e'), rgb('#b8820f'); bola(m, V(0, .050, -.010), (.026, .046, .046), lambda u, k, c, n: am2 if u < .3 or u > .7 else am1, 'Goma', n=12, eje=X); m.tubo([V(.030, .050 + .030*(1 - k/22)*math.cos(k*.62), -.010 + .030*(1 - k/22)*math.sin(k*.62)) for k in range(20)], [.0055]*19 + [.002], Ro.R2, 'Tela', n=4, jit=0); m.tubo([V(0, .012, -.080), V(0, .014, -.02), V(0, .016, .040), V(0, .034, .066), V(0, .058, .076)], [.004, .017, .018, .015, .013], am0, 'Goma', n=8); [m.tubo([V(s*.006, .066, .078), V(s*.014, .094, .086)], [.004, .0035], am0, 'Goma', n=4) for s in (1, -1)]; [m.gema(V(s*.014, .096, .087), Y, .007, .006, NEGRO, 'Tinta', n=6) for s in (1, -1)]
    for i in range(3): F(f'FxBaja{i}'); plana(m, [V(x, y, 0) for x, y in ((0, -.085), (.066, -.010), (.028, -.010), (.028, .070), (-.028, .070), (-.028, -.010), (-.066, -.010))], .020, MATE['debilitado'])
    for i in range(3): F(f'FxCura{i}'); plana(m, [V(x, y, 0) for x, y in ((.022, .070), (.022, .022), (.070, .022), (.070, -.022), (.022, -.022), (.022, -.070), (-.022, -.070), (-.022, -.022), (-.070, -.022), (-.070, .022), (-.022, .022), (-.022, .070))], .020, 'FxVerde')
    for i in range(3): F(f'FxSube{i}'); m.loft([ring(r, y, 30) for r, y in ((.27, 0), (.285, .012), (.27, .024), (.255, .012))], BLANCO, MATE['elevado'], (False, False), jit=0)
    F('FxGrito'); palabra(m, o, '!', .24, MATE['aterrorizado'], BLANCO)
    for i in range(4): F(f'FxRaya{i}'); m.loft([biselada(V(0, 0, z), X, Y, w, w*.5, .5) for z, w in ((-.5, .002), (-.1, .016), (.5, .010))], BLANCO, MATE['empujado'], jit=0)
    # caritas y ánimo
    for i in range(5): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.066, y*.066, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(10):          # notas: negras, corcheas y dobles
        F(f'FxNota{i}'); mt = (MATE['aturdido'], 'FxRojo', MATE['empujado'], MATE['elevado'], 'FxRosa')[i % 5]
        if i % 3 < 2: m.gema(V(-.024, -.052, 0), Z, .034, .018, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.008, -.046, 0), V(.008, .066, 0)] + ([V(.044, .040, 0), V(.052, .010, 0)] if i % 3 else [V(.008, .070, 0)]), [.0080, .0080, .010, .003] if i % 3 else [.0080, .0080, .006], BLANCO, mt, n=5, jit=0)
        else: [m.gema(V(x - .024, -.052, 0), Z, .031, .017, BLANCO, mt, n=9, aplana=.75) for x in (-.034, .054)]; [m.tubo([V(x + .006, -.046, 0), V(x + .006, .060, 0)], [.0076]*2, BLANCO, mt, n=5, jit=0) for x in (-.034, .054)]; m.tubo([V(-.032, .060, 0), V(.064, .068, 0)], [.0125]*2, BLANCO, mt, n=4, jit=0)
    for i in range(3): F(f'FxZzz{i}'); k = .040 + .011*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0105]*4, BLANCO, MATE['debilitado'], n=5, arriba=Z, jit=0)
    F('FxNube'); [grumo(m, V(x, y, 0), r_, lil(rgb('#2f3850'), rgb('#6d7a98')), 'Humo', 50 + i, n=8) for i, (x, y, r_) in enumerate(((0, 0, .105), (.105, -.012, .076), (-.105, -.010, .078), (.050, .048, .068)))]
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r_, r_, n=7) for y, r_ in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    for i in range(3): F(f'FxHumo{i}'); grumo(m, o, .085, lil(rgb('#5a5560'), rgb('#a8a2ac')), 'Humo', 90 + i, n=8)
    F('FxBrasa'); m.gema(o, Y, .10, .05, BLANCO, 'FxRojo', n=9)
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l] + V(s*.030, -.070, .046); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.030, .005), (-.023, .018), (-.007, .023), (.014, .014), (.036, .0010))], [rgb('#5f6f8f'), BLANCO], 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*70, 14, .018); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r_, r_*.8, n=9) for y, r_ in ((-.032, .005), (-.024, .018), (-.007, .023), (.015, .013), (.037, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*50, -6, .004); n = uni(c - HC); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.040*k + w*math.sin(a)*.025*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)

# ------------------------------------------------------------------------------ marcas y ondas
def _n(e): return NUM[e] if isinstance(e, str) else e
def marca(e, t, t0, t1, p, r):
    """Aviso en el piso: el borde aparece en t0 y el aro de adentro lo alcanza en t1, justo cuando pega."""
    if not t0 <= t < t1: return {}
    i = _n(e); k = min(1.0, (t - t0)/.10); u = (t - t0)/(t1 - t0); q = V(p[0], .012, p[-1]); la = 1 + .05*math.exp(-6*(((t - t0)/.4) % 1.0)); return {f'FxMarca{i}': dict(p=q, g=(0, 20*u, 0), s=(r*k*la, 1, r*k*la)), f'FxLleno{i}': dict(p=q + Y*.004, s=(max(.01, r*u), 1, max(.01, r*u)))}
def franja(e, t, t0, t1, a, b, ancho=.5):
    if not t0 <= t < t1: return {}
    a, b = V(a[0], .012, a[-1]), V(b[0], .012, b[-1]); d = b - a; L = float(np.linalg.norm(d)); k = min(1.0, (t - t0)/.12)*min(1.0, (t1 - t)/.08); la = 1 + .06*math.exp(-6*(((t - t0)/.4) % 1.0)); return {'FxFranja_' + e: dict(p=(a + b)/2, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(ancho*k*la, 1, L))}
def cuna(e, t, t0, t1, p, largo, giro_=0.0): u = lim((t - t0)/.30); return {} if not t0 <= t < t1 else {'FxCuna_' + e: dict(p=(p[0], .012, p[-1]), g=(0, giro_, 0), s=(largo*u, 1, largo*u))}
def onda(e, t, t0, x, z, r=.9, dur=.42): return aro(_n(e), t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def estalla(i, t, t0, p, s=1.0, e=None, gy=GY, piso=True, an=None):
    """El estallido: estrella, aro y onda del color del estado."""
    an = dict(empujado=0, elevado=0, aturdido=2, debilitado=3, aterrorizado=4).get(e, 1) if an is None else an; p = np.asarray(p, float); o = {}; u = (t - t0 + 1e-6)/.20; es = f'FxEstV{_n(e)}' if e and e != 'danio' else f'FxEstrella{i % 8}'
    if 0 <= u < 1: o[es] = dict(p=p, g=(0, gy, 40*i + 50*u), s=s*2.0*(min(1, (u + .30)/.4)*(1 - u**2.4)))
    u = (t - t0 + 1e-6)/.26
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.06 + .32*q); f = max(.02, (1 - u)**.8); o[f'FxAnillo{an}'] = dict(p=p, g=(0, gy, 0), s=(k, k, k*f))
    if piso: o.update(onda(e or 'danio', t, t0, p[0], p[2], .95*s))
    return o
def golpe(i, t, t0, p, s=1.0, en=None, gy=GY, e=None):
    u = (t - t0 + 1e-6)/.17; o = {}; ex = dict(en=en, gira=False) if en else {}
    if 0 <= u < 1: o[f'FxEstV{_n(e)}' if e else f'FxEstrella{i % 8}'] = dict(p=p, g=(0, gy, 40*i + 60*u), s=s*1.55*(min(1, (u + .30)/.4)*(1 - u**2.4)), **ex)
    return o
def palabra_(n, t, t0, p, s=1.0, dura=.55, gy=GY, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)
def acordes(t, t0, C, n=3, r0=.35, r1=6.0, dur=.62, cada=.07, y=.78, ancho=1.0, de='raiz', p=(0, 0, .30), chillo=None):
    """El acorde: ondas del ancho de la franja que viajan derecho. Con chillo, arcos finos que se abren como un cono."""
    o = {}; R, f = C[0].espacio(de); c = f(p); fw = uni((R @ Z)*V(1, 0, 1)); gy = math.degrees(math.atan2(fw[0], fw[2]))
    for i in range(n):
        u = (t - t0 - cada*i)/dur
        if not 0 <= u < 1: continue
        r = r0 + (r1 - r0)*u; k = min(1, u/.06)*(1 - u**5)
        if chillo is None: w = ancho*(.55 + .45*min(1, u/.25)); q = c + fw*(r - .62); o[f'FxAcorde{i}'] = dict(p=(q[0], y + .02*math.sin(i*2.1), q[2]), g=(0, gy, 0), s=(w, (.85 - .06*i)*k, .62))
        else: o[f'FxChillo{chillo + i % 2}'] = dict(p=(c[0], y, c[2]), g=(0, gy, 0), s=(r*ancho, (2.2 + 1.2*u)*k, r))
    return o
def pisoton(i, t, t0, x, z, r, dur=.36):
    """Una onda del bombo: corre por el piso y es alta como una vereda."""
    u = (t - t0)/dur
    if not 0 <= u < 1.25: return {}
    q = min(1, u)**.75; k = 1 - lim((u - .85)/.4); return {f'FxPiso{i}': dict(p=(x, .004, z), s=(r*max(.08, q), .4 + 1.0*k*math.sin(math.pi*min(1, .25 + u*.6)), r*max(.08, q)))}
def vinilo(t, t0, t1, p, r):
    """El círculo del solo: gira como un disco y la aguja da una sola vuelta."""
    if not t0 <= t < t1 + .12: return {}
    q = V(p[0], .010, p[-1]); k = suave((t - t0)/.30)*(1 - lim((t - t1)/.12)); u = lim((t - t0)/(t1 - t0)); la = 1 + .025*math.exp(-6*(((t - t0)/.4) % 1.0)); o = {'FxVinilo': dict(p=q, g=(0, -(t - t0)*70, 0), s=(r*k*la, 1, r*k*la)), 'FxAguja': dict(p=q + Y*.012, g=(0, 180 + 360*u, 0), s=(r*k, 1, r*k))}
    for i in range(24):
        if u*24 >= i + .5: o[f'FxVuelta{i}'] = dict(p=q + Y*.006, g=(0, 180, 0), s=(r*k*la, 1, r*k*la))
    return o

# ------------------------------------------------------------------------------ Fusa cuenta
def cuenta(t, golpes, C):
    """El número salta sobre Fusa en cada golpe de baqueta; el golpe del jabalí cae en el tiempo que sigue."""
    o = {}
    if not golpes: return o
    n = 'Fusa'; q = C[0].pos[n] + C[0].W[n] @ V(0, .175, .055); arr = C[0].pos[n] + V(0, .36, 0)
    for i, g in enumerate(golpes):
        u = (t - g + 1e-6)/.36
        if 0 <= u < 1: k = min(1, (u + .22)/.32)*(1 - lim((u - .72)/.28)); o[f'FxNum{i % 4 + 1}'] = dict(p=arr + V(0, .05*u, 0), g=(0, C[0].gy_ if hasattr(C[0], 'gy_') else GY, 8*(-1)**i), s=k*1.35*(1 + .5*max(0, 1 - u*5)))
        u = (t - g + 1e-6)/.12
        if 0 <= u < 1: o['FxClic'] = dict(p=q, g=(0, GY, 60*u), s=1.4*(1 - u*u))
    return o
def baquetas(golpes, sube_=.17):
    """Claves de Fusa para esos golpes: junta las baquetas arriba de la cabeza en cada tiempo."""
    K = [(max(0.0, golpes[0] - .22), dict(fcab=(-10, 0, 0), fceja=.7, fant=1), 's', .16)] if golpes else []
    for g in golpes: K += [(g - .10, dict(fbD=(118, 44), fbI=(118, 44), fu=(.012, 0, 0, 0)), 's', .12), (g, dict(fbD=(92, 10), fbI=(92, 10), fu=(0, 0, 0, 0)), 'a', .08)]
    if golpes: K += [(golpes[-1] + .22, dict(fbD=(0, 0), fbI=(0, 0)), 's', .14), (golpes[-1] + .3, dict(fcab=(0, 0, 0), fceja=0))]
    return K

# ------------------------------------------------------------------------------ lo que vuela
class Tiro:
    """Algo que vuela: sale de donde diga «desde» en el segundo t0 y llega en t1 a «hasta». alto = cuánto sube el arco."""
    def __init__(s, pieza, t0, t1, hasta, alto=.0, desde=None, gira=(0, 900, 0), tam=1.0, queda=0.0, g0=(0, 0, 0), aplana=None): s.n, s.t0, s.t1, s.b, s.h, s.de, s.g, s.e, s.q, s.g0, s.ap = pieza, t0, t1, np.asarray(hasta, float), alto, desde, gira, tam, queda, g0, aplana; s.a = None
    def lugar(s, u): p = s.a*(1 - u) + s.b*u; return p + Y*4*s.h*u*(1 - u)
    def __call__(s, t, C):
        if t < s.t0 - 1e-4 or s.a is None: s.a = np.asarray(s.de(C), float).copy()
        if not s.t0 <= t < s.t1 + s.q: return {}
        u = lim((t - s.t0)/(s.t1 - s.t0)); return {s.n: dict(p=s.lugar(u), g=tuple(np.asarray(s.g0, float) + np.asarray(s.g, float)*u*(s.t1 - s.t0)), s=s.e*min(1, .5 + (t - s.t0)/.06))}
def cuerda(P):
    """La cuerda suelta, por una línea de 13 puntos."""
    o = {}
    for k in range(12): d = P[k + 1] - P[k]; L = max(1e-4, float(np.linalg.norm(d))); z = d/L; x = uni(np.cross(Y, z) if abs(z[1]) < .95 else X); o[f'FxCuerda{k}'] = dict(p=P[k], g=np.column_stack([x, np.cross(z, x), z]), s=(1, 1, L*1.03))
    return o
def fuego_en(t, t0, t1, a, b, n=12, llega=.35):
    """Un camino de fuego de a hasta b: prende de a poco y se apaga al final."""
    a, b = np.asarray(a, float), np.asarray(b, float); o = {}; d = b - a; L = float(np.linalg.norm(d)); u = lim((t - t0)/llega) if t >= t0 else 0
    if u <= 0 or t >= t1: return o
    ap = 1 - sube(t, t1 - .6, t1); o['FxQuema'] = dict(p=(a + d*u/2)*V(1, 0, 1) + Y*.006, g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=(1.15, 1, max(.02, L*u)))
    for i in range(n):
        w = (i + .5)/n
        if w <= u: k = ap*(.80 + .35*math.sin(t*17 + i*2.3))*min(1, (u - w)*8 + .3 + (t - t0 - w*llega)*4); q = a + d*w + V(.13*math.sin(i*2.4), 0, .05*math.cos(i*3.1)); o[f'FxFuego{i}'] = dict(p=(q[0], .02, q[2]), g=(0, GY + 25*math.sin(t*5 + i), 7*math.sin(t*13 + i)), s=(max(.01, 1.7*k), max(.01, 2.1*k*(1 + .2*math.sin(t*23 + i))), max(.01, 1.7*k)))
    return o

# ------------------------------------------------------------------------------ cómo se ve cada estado en quien lo recibe
def cegado(t, t0, t1, en='o:Cabeza', p=(0, 1.42, 0), gy=GY):
    o = {}; k = pulso(t, t0, t0 + .2, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): o[f'FxDuda{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.17, .05*math.sin(t*4 + i*2) + (.06 if i == 1 else 0), 0), en=en, gira=False, g=(0, gy, 14*math.sin(t*3 + i*2)), s=k*(1.05 if i == 1 else .8))
    return o
def aturdido(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.22):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .18, t1)
    if k < .02: return o
    for i in range(5): a = TAU*(t*1.05 + i/5); o[f'FxGiro{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, .022*math.sin(t*9 + i*2), math.cos(a)*r), en=en, gira=False, g=(0, GY, t*200 + 40*i), s=k*1.1)
    return o
def frenado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=-90): k = pulso(t, t0, t0 + .2, t1 - .25, t1); return {} if k < .02 else {'FxCaracol': dict(p=np.asarray(p, float) + V(0, .012*abs(math.sin(t*4)), 0), en=en, gira=False, g=(0, gy + 12*math.sin(t*1.4), 0), s=(k*1.5, k*1.5*(1 + .10*math.sin(t*4)), k*1.5*(1 - .10*math.sin(t*4))))}
def debilitado(t, t0, t1, p=(0, 1.42, 0), en='o:Cabeza', gy=GY):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): v = (t*1.1 + i/3) % 1.0; o[f'FxBaja{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.15, .14 - .22*v, 0), en=en, gira=False, g=(0, gy, 0), s=k*1.05*math.sin(math.pi*v)**.6)
    return o
def cura(t, t0, t1, p=(0, 1.55, .1), en='mundo', gy=GY):
    o = {}; k = pulso(t, t0, t0 + .15, t1 - .25, t1)
    if k < .02: return o
    for i in range(3): v = (t*.9 + i/3) % 1.0; o[f'FxCura{i}'] = dict(p=np.asarray(p, float) + V((i - 1)*.24, .34*v, 0), en=en, gira=False, g=(0, gy, 0), s=k*1.15*math.sin(math.pi*v)**.6)
    return o
def quemado(t, t0, t1, en='o:Pecho'):
    o = {}; k = pulso(t, t0, t0 + .12, t1 - .3, t1)
    if k < .02: return o
    for i, q in enumerate(((.17, .86, .06), (-.15, .74, .10), (.05, .62, -.14), (-.10, .92, -.10))): f = .85 + .30*math.sin(t*19 + i*1.7); o[f'FxFuego{i + 8}'] = dict(p=q, en=en, gira=False, g=(0, GY + 20*math.sin(t*7 + i), 8*math.sin(t*13 + i)), s=(k*.95, k*f*1.05, k*.95))
    return o
def elevado(t, t0, t1, C):
    o = {}; k = pulso(t, t0, t0 + .10, t1 - .15, t1)
    if k < .02: return o
    p = C[1].pos['Cadera']
    for j in range(3): v = (t*1.6 + j/3) % 1.0; o[f'FxSube{j}'] = dict(p=(p[0], max(.02, (p[1] - .42)*v), p[2]), s=(k*(1.15 - .35*v), k, k*(1.15 - .35*v)))
    return o
def asustado(t, t0, t1, p=(0, 1.44, 0), en='o:Cabeza', gy=GY): k = pulso(t, t0, t0 + .08, t1 - .15, t1); return {} if k < .02 else {'FxGrito': dict(p=np.asarray(p, float) + V(.010*math.sin(t*61), .02, 0), en=en, gira=False, g=(0, gy, 6*math.sin(t*50)), s=k*1.1)}
def empujado(t, t0, t1, C, i_=1, d=(0, 0, 1)):
    """Rayas de velocidad detrás del que sale empujado (d = hacia dónde va)."""
    o = {}; k = pulso(t, t0, t0 + .05, t1 - .12, t1)
    if k < .02: return o
    p = C[i_].pos['Cadera']; d = uni(np.asarray(d, float)); la = np.cross(Y, d); gy = math.degrees(math.atan2(d[0], d[2]))
    for i, (x, y) in enumerate(((.16, .85), (-.18, .62), (.10, .40), (-.08, .98))): q = p + la*x - d*(.46 + .06*i); o[f'FxRaya{i}'] = dict(p=(q[0], y, q[2]), g=(0, gy, 0), s=(k, k, .46*k + .06*math.sin(t*40 + i)))
    return o

# ------------------------------------------------------------------------------ ánimo
def lagrimas(t, t0, t1, f=1.0, vel=1.1):
    o = {}
    for l, g, d in (('D', 1, 0.0), ('I', -1, .5)):
        if t0 <= t <= t1: v = ((t - t0)*vel + d) % 1.0; o['FxLagrima' + l] = dict(d=(g*.045*v, -.01 - .32*max(0, v - .30)**1.5*1.4, .010*math.sin(v*3) - .03*max(0, v - .6)), s=f*1.25*min(1, v/.3)*(1 if v < .92 else max(0, (1 - v)/.08)))
    return o
def sudor(t, t0, t1, l='D', s=1.1): return {} if not t0 < t < t1 else {'FxSudor' + l: dict(d=(0, -.11*sube(t, t0 + .25, t1), 0), s=s*pulso(t, t0, t0 + .14, t1 - .12, t1))}
def rubor(t, t0, t1, s=1.1): k = s*pulso(t, t0, t0 + .25, t1 - .25, t1); return {} if k < .02 else {'FxRuborD': dict(s=k), 'FxRuborI': dict(s=k)}
def corazones_(t, t0, c=(0, 1.85, .1), dur=1.3, n=4, r=.32): return corazones(t, t0, dur, c, n, r)
def melodia(t, t0, t1, p=(.10, .80, .45), n=(0, 6), r=.55, alto=.75, vel=.75, en=None, abre=1.0):
    """Notas que salen de la guitarra y suben meciéndose."""
    o = {}
    if not t0 < t < t1 + .6: return o
    for j, i in enumerate(range(*n)):
        a = (t - t0)*vel + j/(n[1] - n[0]); v = a % 1.0; na = t - v/vel
        if na < t0 or na > t1: continue
        h = math.floor(a)*2.399 + j*1.7; q = np.asarray(p, float) + V(math.sin(h)*r*v*abre + .05*math.sin(v*9 + j), alto*v, .10*math.cos(h)*v); d = dict(p=q, g=(0, 0, 16*math.sin(v*8 + j)), s=1.15*min(1, v/.14)*(1 - v**4))
        if en: d.update(en=en, gira=False)
        o[f'FxNota{i}'] = d
    return o
def nube_triste(t, t0, t1, p=(0, 2.0, .05)):
    k = pulso(t, t0, t0 + .3, t1 - .3, t1); o = {}
    if k < .02: return o
    o['FxNube'] = dict(p=np.asarray(p, float) + Y*.012*math.sin(t*3), g=(0, -20, 3*math.sin(t*2)), s=1.35*k)
    for i in range(6): v = (t*1.9 + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.055*(i - 2.5), -.07 - .30*v, .03*math.sin(i*2)), s=k*1.2*min(1, (1 - v)/.1))
    return o
def humito(t, t0, t1, en, p, s=1.0):
    """Tres bocanadas que suben de algo que se quemó."""
    o = {}
    for i in range(3):
        v = ((t - t0)*.8 + i/3) % 1.0
        if t0 + i*.2 < t < t1: o[f'FxHumo{i}'] = dict(p=np.asarray(p, float) + V(.05*math.sin(v*6 + i), .42*v, 0), en=en, gira=False, g=(v*60, 40*i, 0), s=s*(.45 + 1.0*v)*(1 - v**3)*min(1, (t1 - t)/.2))
    return o

# ------------------------------------------------------------------------------ la versión para el juego
# El aviso del piso y los estados del que recibe los pone el juego (a él le consta si le pegó): acá se callan.
if JUEGO:
    _nada = lambda *a, **k: {}
    marca = franja = cuna = vinilo = cegado = frenado = debilitado = quemado = elevado = asustado = empujado = _nada
    _mareo = aturdido
    def aturdido(t, t0, t1, en='o:Cabeza', *a, **k): return {} if en.startswith('o:') else _mareo(t, t0, t1, en, *a, **k)
