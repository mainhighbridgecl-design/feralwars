"""El Golden Retriever, corazón de sol, para jugar con él: el boceto de golden_retriever.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos que se levantan, comisuras, colmillos, lengua de tres tramos que le cuelga para un lado, el párpado de abajo, brillo que crece y se achica,
             cejas de pelo claro y ojos cerrados de contento o de sueño
  orejas     dobladas entre dos huesos: aletean al correr, y la izquierda se le da vuelta y no se entera
  pelo       la gorguera en 8 gajos por vuelta, las patillas, la nuca y el remolino de la coronilla, cada uno con su resorte
  cola       nueve tramos y la bandera de plumas aparte, que siempre busca quedar abajo
  ropa       la falda es tela de verdad que da la vuelta entera; la capa del Chamán y la toalla del Guardián son la misma tela con otro dibujo; las hojas de la esclavina
             se levantan con los hombros; las mangas se doblan en el codo y cuelgan de la muñeca

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma, con lo del Chamán, que es su clase de siempre. Lo del Guardián y lo del Rastreador va en
«armadura_guardian», «armadura_rastreador»…; «sin_<ranura>» es lo que se ve cuando no la lleva (sin nada puesto no lleva NADA: solo pelo), y «_epico» y «_legendario», los
adornos de esas rarezas (golden_retriever_adornos.py).
Uso: python3 golden_retriever_vivo.py salida.glb [--clase=guardian] [--rareza=epico] [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import golden_retriever as MC                                   # se llama MC, como en el Maine Coon: así sirven las herramientas que leen G.MC
import golden_retriever_ropa as RO, golden_retriever_ojos as OJ, ojos_perro as OP
from golden_retriever import *
from golden_retriever_copias import GV

ESCALA = .78                                                    # del modelo a bloques. En el juego se agranda con su porte: 2,1 bloques
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
CLASES = ('chaman', 'guardian', 'rastreador')                   # la primera es la de siempre
en_ranura = lambda r, c: r if c == 'chaman' else f'{r}_{c}'
ARMAS_R = ('', '_pistolas', '_rifle')                           # las tres armas del Rastreador: escopeta, pistolas y rifle
EJE_COM = {}                                                    # eje alrededor del que gira cada comisura
I3_ = np.eye(3)
OJO = OP.PERROS['grande']; MC.ESTILO = 'grande'                 # los que eligió wAr para él; los otros cinco los suma ojos_al_juego.py

class Quieto:
    """El cuerpo en su reposo, sin pose: para dibujar encima, con las funciones del boceto, las telas que allá se hacían sobre el cuerpo ya posado."""
    def __init__(s, m): s.m = m
    @property
    def pos(s): return {n: q['pivote'] for n, q in s.m.piezas.items()}
    def mundo(s, n, x): return np.asarray(x, float)
    def giro(s, n, d): return np.asarray(d, float)

class taller:
    """Mientras dura: pedir una pieza que ya existe solo la elige; las que nacen toman su pivote y su madre de «nace» {nombre: (pivote, madre[, otro nombre])}; y las funciones de
    dibujo de «manos» {(módulo, función): f(original, m, ...)} pasan por la que se diga, para repartir en huesos lo que en el boceto era una sola pieza."""
    def __init__(s, m, nace=None, manos=None): s.m, s.nace, s.manos = m, nace or {}, manos or {}
    def __enter__(s):
        m, f = s.m, type(s.m).pieza.__get__(s.m)
        def pieza(n, pv, pa=None, *a, **k):
            if n in s.nace: pv, pa, *otro = s.nace[n]; n = otro[0] if otro else n
            return (m.en(n), n)[1] if n in m.piezas else f(n, pv, pa, *a, **k)
        s.era = m.__dict__.get('pieza'); m.pieza = pieza; s.orig = {}
        for (mo, n), g in s.manos.items(): s.orig[mo, n] = getattr(mo, n); setattr(mo, n, (lambda o, g: lambda m, *a, **k: g(o, m, *a, **k))(s.orig[mo, n], g))
        return m
    def __exit__(s, *a):
        if s.era is None: del s.m.pieza
        else: s.m.pieza = s.era
        for (mo, n), o in s.orig.items(): setattr(mo, n, o)
def en_pieza(m, n, f, *a, **k):
    """Dibuja f en la pieza n y vuelve a la que estaba elegida."""
    antes = m.act; m.en(n); r = f(m, *a, **k); m.en(antes); return r
suaves = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1))


# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'], GESTO['labio'] = 'abierta', (-.80, .05)                                                                            # por dentro se pinta siempre: cerrada no se ve
    era = MC.belfo, MC.boca; MC.belfo, MC.boca = lambda *a: None, lambda *a: None
    try: cabeza(m)
    finally: MC.belfo, MC.boca = era
    m.en('Cabeza'); bola(m, h_(0, -.160, .130), (.150, .090, .105), BOCA, 'Piel', n=12, jit=.03); en = m.en
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                 # el belfo de cada lado: se levanta para gruñir y para sonreír
        m.pieza('Hocico' + l, h_(sg*.145, -.070, .330), 'Cabeza'); m.pieza('Bigotes' + l, h_(sg*.170, -.140, .420), 'Hocico' + l); n0 = len(m.piezas['Hocico' + l]['caras']); m.en = lambda n, l=l: en('Hocico' + l if n == 'Cabeza' else n); peg = m.pegar; m.pegar = lambda P, *a, l=l, **k: peg(['Hocico' + l], *a, **k)
        try: belfo(m, sg)
        finally: del m.en, m.pegar
        q = m.piezas['Hocico' + l]['caras']; big = [f for f in q[n0:] if len(f[0]) <= 4 and np.allclose(np.ptp(f[2]), np.ptp(f[2])) and f[0][:, 2].max() > 0 and _de_bigote(f, sg)]; ids = {id(f) for f in big}; m.piezas['Bigotes' + l]['caras'] = big; q[:] = [f for f in q if id(f) not in ids]
        cl = [(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)]; P = [curva(cl, u) for u in np.linspace(0, 1, 21)]; D_ = [V(sg*.25, -.45 if i < 14 else -.10, .20 if i < 5 else .05) for i in range(21)]        # el borde oscuro del labio
        T = [x for x in m.pegar(['Hocico' + l, 'Cabeza'], [h_(p[0], p[1] - (.10 if i < 14 else .0), p[2]) + d for i, (p, d) in enumerate(zip(P, D_))], [-d for d in D_], 1.2) if x is not None]; k = len(T) - 6
        m.en('Hocico' + l); m.trazo(T[:k + 1], .0110, .0090, U1, 'Piel', lambda w: 1.0 - .20*w); m.pieza('Comisura' + l, T[k][0], 'Hocico' + l); EJE_COM[l] = uni(T[k + 1][1]); m.trazo(T[k:], .0100, .0088, U1, 'Piel', lambda w: .92 - .72*w**1.2)      # la punta sube o baja con el ánimo
        m.pieza('Colmillo' + l, h_(sg*.076, -.186, .500), 'Cabeza'); diente(m, h_(sg*.076, -.190, .500), V(sg*.06, -1, .06), .078, .0195); m.en('Cabeza'); [diente(m, h_(sg*x, -.190, z), V(0, -1, 0), .030, .0170) for x, z in ((.112, .430), (.128, .362), (.140, .295))]
    m.pieza('Dientes', h_(0, -.180, .530), 'Cabeza'); [diente(m, h_(sg*x, -.186, z), V(0, -1, .05), .034, .0135) for sg in (1, -1) for x, z in ((.015, .532), (.042, .526))]
    m.pieza('Mandibula', h_(0, -.150, .090), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.4, fase=.5) for z, y, a, b, c in ((.030, -.224, .196, .034, .060), (.120, -.236, .188, .034, .064), (.225, -.240, .166, .034, .060), (.330, -.240, .140, .034, .054), (.425, -.234, .112, .034, .048), (.490, -.226, .082, .030, .040), (.522, -.220, .048, .020, .026))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(C2, C0, min(1, max(0, .42 + .3*u - .2*n[1]))), jit=.03)
    bor = [(.182, -.206, .080), (.176, -.204, .185), (.152, -.206, .300), (.124, -.206, .398), (.090, -.202, .474), (.044, -.198, .514)]; bor = bor + [(0, -.196, .523)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0115]*len(bor), U1, 'Piel', n=6, jit=.03)
    m.pieza('DientesB', h_(0, -.206, .470), 'Mandibula')
    for sg in (1, -1): diente(m, h_(sg*.066, -.206, .466), V(sg*.10, 1, .06), .058, .0180); [diente(m, h_(sg*x, -.206, z), V(0, 1, .04), .024, .0120) for x, z in ((.016, .500), (.042, .490))]
    lengua_viva(m); gruñido(m)
def _de_bigote(f, sg):
    """Las hebras del bigote salen muy afuera del labio; lo demás del belfo queda pegado al hocico."""
    q = f[0].mean(0) - HC; return bool(np.ptp(f[0], axis=0).max() < .040 and abs(q[0]) > float(np.interp(q[2], (.10, .28, .42, .52, .60), (.268, .256, .218, .172, .110))) + .002)

LEN = [(0, V(0, -.215, .060)), (.22, V(0, -.198, .170)), (.45, V(0, -.190, .285)), (.66, V(0, -.190, .385)), (.85, V(0, -.196, .455)), (1, V(0, -.203, .492))]
def lengua_viva(m):
    """Ancha y larga, en tres tramos, con el surco al medio y su pequita: adentro está escondida; cuando jadea sale, dobla sobre el labio y le cuelga."""
    an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.062, .086, .092, .094, .072, .024))); g = lambda t: .022*(1 - .30*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .50), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))):
        pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .20 + .95*(a + (b - a)*u) + (.10 if k in (0, 1, 4, 5) else -.12))) if k < 6 else LENGUA2, 'Piel', jit=.025)
    S = sec(.84); m.gema(mz(S[1], S[2], .4) + Y*.003, Y, .0135, .003, rgb('#a83f55'), 'Piel', n=7, jit=0, jit_p=0)

def gruñido(m):
    """Las arrugas del hocico: solo cuando (casi nunca) muestra los dientes."""
    m.pieza('Arrugas', h_(0, .010, .400), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.470, .412, .354)): m.trazo(m.pegar(['Cabeza'], [h_(sg*x, .5, z - .09*t) for x, t in ((.030, 0), (.062, .20), (.098, .60), (.126, 1.0))], [V(0, -1, 0)]*4), .0095 - .001*j, .010, D3, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

def ojo_vivo(m, sg):
    """El Globo, de botón (ojos_perro.py), con lo que hace falta para actuar: el brillo grande es una pieza aparte (crece de noche y cuando se enternece, se achica del susto), el
    párpado de abajo y los ojos cerrados, de contento (^) y de sueño (u)."""
    q = OJO; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el'], ('Cabeza',)); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = OJ.direc(n, s, u); g = OP.talla('grande', sg, c, n, s, u, R, pelo=tuple((D1, D2, D3, D4, C1)))
    m.pieza('Ojo' + l, c, 'Cabeza'); [m.cara(*f) for f in g.m.piezas['Cabeza']['caras']]; m.pieza('Pupila' + l, c, 'Cabeza'); L = [f for f in g.m.piezas['Pupila']['caras'] if f[3] == 'Brillo']; gr, k = L[:len(L)//3], .62; o = np.mean([f[0].mean(0) for f in gr], 0)
    [m.cara(*f) for f in g.m.piezas['Pupila']['caras'] if not any(f is x for x in gr)]; m.pieza('PupilaG' + l, o, 'Pupila' + l); [m.cara(o + (f[0] - o)/k, *f[1:]) for f in gr]                                                        # al 62 % es la de siempre
    m.pieza('Parpado' + l, c, 'Cabeza'); [m.cara(*f) for f in g.m.piezas['Parpado']['caras']]; hw, D_, z = q['hw'], q['D'], q['hw']/30; rd = math.radians
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0255; filas = []                                                    # el de abajo: escondido hasta que sonríe con los ojos
    for e_, k0 in ((-D_ - 8, 1.004), (-D_ - 13, 1.002), (-D_ - 25, .975), (-D_ - 39, .92), (-D_ - 55, .82)):
        f = []
        for x in (np.array((-46, -36, -24, -12, 0, 12, 24, 36, 46))*z).tolist(): xx = rd(x); y = rd(e_ + .0062/z*x*x); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*(1 - .10*max(0, (abs(x)/z - 30)/16)), d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .16 else mz(D2, C2, .5), jit=.04); k = hw/37*1.12
    for nom, contento in (('Feliz', True), ('Sueno', False)):                                                           # la línea va gorda: es lo único que queda del ojo
        m.pieza(nom + l, c, 'Cabeza', .002); R2_ = R + .0385; tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(D2, C1, min(1, max(0, uu*1.5 - .50))), jit=.04)
        L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0095) for x, y in L], [.0085, .0145, .0190, .0205, .0190, .0145, .0085], U2, 'Pelo', n=6, jit=0)

OREJA_C = [(0, V(.226, .196, -.020)), (.13, V(.306, .206, -.004)), (.30, V(.356, .146, .026)), (.52, V(.378, .024, .054)), (.74, V(.368, -.106, .074)), (.90, V(.344, -.196, .084)), (1, V(.328, -.244, .088))]
PUNTA_O = {l: h_(*(OREJA_C[-1][1]*V(sg, 1, 1))) for sg, l in ((1, 'D'), (-1, 'I'))}
def orejas_vivas(m):
    """La oreja del boceto, doblada entre dos huesos: la base y la mitad que cuelga."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        oreja(m, sg); ce = np.array([h_(*(curva(OREJA_C, t)*V(sg, 1, 1))) for t in np.linspace(0, 1, 61)]); q = m.piezas['Oreja' + l]; q['pivote'] = ce[5].copy(); m.pieza('OrejaP' + l, ce[24], 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l); m.piezas['OrejaM' + l]['caras'] = q['caras']; q['caras'] = []
        def pesos(X_, ce=ce, l=l): t = np.linalg.norm(X_[:, None] - ce[None], axis=2).argmin(1)/60; k = suaves((t - .24)/.34); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos

def pelo_cabeza(m):
    """El pelo de la cara, las patillas (con su resorte) y la nuca."""
    for sg, l in ((1, 'D'), (-1, 'I')): m.pieza('Patilla' + l, h_(sg*.270, -.070, .000), 'Cabeza')
    with taller(m, manos={(MC, 'onda'): lambda o, m, p, *a, **k: en_pieza(m, 'PatillaD' if p[0] > 0 else 'PatillaI', o, p, *a, **k)}): pelusa(m)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Rubor' + l, en_cara(m, sg*47, -12)[0], 'Cabeza', .002)                                                # cachetes colorados: solo cuando se enternece
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(47 + da) + sg*dx, -12 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0140, .012, rgb('#ff7f73'), 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))

def copete_vivo(m):
    """La nuca, siempre. Lo de arriba, con su remolino, cuando no lleva nada en la cabeza o lleva la corona, que lo deja libre: por eso va dos veces."""
    m.pieza('Copete', h_(0, .250, .060), 'Cabeza'); m.pieza('Remolino', h_(-.012, .272, .085), 'Cabeza'); m.pieza('NucaP', h_(0, .150, -.230), 'Cabeza')
    for vez, ranura in enumerate(('sin_casco', 'casco')):
        def onda_(o, m, p, *a, **k):
            d = np.asarray(p, float) - HC - V(0, .02, -.02)
            if k.get('perfil') is RAIZ: return en_pieza(m, 'Remolino', o, p, *a, **k)
            if math.degrees(math.atan2(d[1], d[2])) % 360 < 129: return en_pieza(m, 'Copete', o, p, *a, **k)
            if vez == 0: return en_pieza(m, 'NucaP', o, p, *a, **k)
        with taller(m, manos={(MC, 'onda'): onda_}): viste(m, lambda n, c: None if n == 'NucaP' else ranura, copete, m)


# ------------------------------------------------------------------------------ la gorguera
GOLA = {}                                                       # gajo -> (grados, hacia afuera)
CORTA = {'sin_armadura': (False, 1.0), 'armadura': (True, 1.0), 'armadura_guardian': (True, .80), 'armadura_rastreador': (True, .62)}
def gorguera_viva(m):
    """El collar de pelo claro. Cada gajo es un hueso con su resorte; lo que cambia con la ropa va una vez por ranura."""
    GOLA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.235, 1.365, .010 + d[2]*.185), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.205, 1.500, .044 + d[2]*.165), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    def gajo(o, m, p, *a, **k): g = math.degrees(math.atan2(p[0], p[2] - .03)); return en_pieza(m, f"{'Gola' if p[1] < 1.372 else 'Gorja'}{int(round(g/45)) % 8}", o, p, *a, **k)
    with taller(m, {'Gorguera': ((0, 0, 0), 'Torso')}, {(MC, 'onda'): gajo}): [viste(m, r, gorguera, m, Quieto(m), V(0, 0, 0), v, c) for r, (v, c) in CORTA.items()]


# ------------------------------------------------------------------------------ la cola
N_COLA = 9; PLUMA = {}; R_COLA = lambda u: float(np.interp(u, (0, .12, .35, .65, .88, 1), (.098, .102, .092, .074, .048, .022)))
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """Cola de nutria: gruesa en la raíz, a la altura del lomo o un poco más arriba, nunca enroscada; de abajo le cuelga la bandera de plumas claras."""
    f = curva_cola(); az = random.Random(31); K = 18; X_ = [f(i/K) for i in range(K + 1)]; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6)); PLUMA.clear(); caen = {}
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i in range(1, N_COLA): m.pieza(f'Pluma{i}', f((i + .35)/N_COLA), f'Cola{i}')
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .15 else (M[-1][2] if M else uni(-Z)); M.append((x, d, ab, np.cross(d, ab)))
    def ejes(u): k = min(K - 1e-6, max(0, u*K)); i = int(k); d, o = uni(mz(M[i][1], M[i + 1][1], k - i)), mz(M[i][2], M[i + 1][2], k - i); o = uni(o - d*np.dot(o, d)); return f(u), d, o, np.cross(d, o)
    for i in range(N_COLA): a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); m.loft([ovalo(x, S, o, R_COLA(u), R_COLA(u), n=11, p=2.1, fase=.5) for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4) for x, d, o, S in (ejes(u),)], D4, jit=.05)      # cada tramo entra un poco en el que sigue
    for i in range(0, K):                                                                                               # arriba y a los lados: pelo dorado, peinado hacia la punta
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); m.en(f'Cola{tr(u)}')
        for q in range(10):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/10; e = o*math.cos(t) + S*math.sin(t)
            if math.cos(t) > .60 and u > .12: continue
            a, b = ((D5, D2), (D4, D2), (D4, D1))[(q*2 + i) % 3]; onda(m, x + e*r*.70 - d*.02, uni(d*.80 + e*.45), uni(d*1.0 + e*.08 - Y*.12*(math.cos(t) > 0)), e, float(np.interp(u, (0, .3, 1), (.150, .175, .165)))*az.uniform(.92, 1.08), .046, .020, a, b, riz=.06, fase=i*1.3, jit_p=.05)
    for i in range(2, K + 1):                                                                                           # la bandera
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); la = float(np.interp(u, (.10, .28, .55, .80, 1), (.200, .330, .400, .370, .260))); s = max(1, tr(max(0, u - .02))); m.en(f'Pluma{s}')
        for q in range(5 + i % 2):
            g = -58 + 116*(q + (0 if i % 2 else .5))/5 + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); a, b = ((C3, C0), (C2, C0), (D3, C1), (D3, C0))[(q*3 + i) % 4] if abs(g) < 48 else ((D4, C1), (D3, D1))[(q + i) % 2]; d0, d1 = uni(e*.90 + d*.55), uni(d*(.55 + .25*u) - Y*1.0 + e*.12); caen.setdefault(s, []).append(d0*.4 + d1)
            onda(m, x + e*r*.55, d0, d1, uni(S*(1 if math.sin(t) >= 0 else -1) + e*.4), la*(1 - .18*abs(g)/58)*az.uniform(.90, 1.10), .050, .024, a, b, riz=.09, fase=i*.9, jit_p=.05)
    x, d, o, S = M[-1]; m.en(f'Pluma{N_COLA - 1}')
    for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0))): onda(m, x + (S*a + o*b)*.014 - d*.03, uni(d + (S*a + o*b)*.35), uni(d*.9 + (S*a + o*b)*.10 - Y*.45), S*a + o*b + Z*.01, .25*az.uniform(.9, 1.1), .042, .022, D3 if j % 2 else C2, C0, riz=.10, fase=j)
    PLUMA.update({s: uni(np.mean(v, 0)) for s, v in caen.items()})

def _capsula_el(a, b, r): u = b - a; L = float(np.linalg.norm(u)); u = u/max(L, 1e-6); S, N = marco(u); return (a + b)/2, np.stack([S, u, N], 1), np.array([r, L/2 + r*.75, r])
def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con lo gordo de la cola sumado: la espalda, las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .080
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [_capsula_el(A, B, .160 + g), _capsula_el(B, C, .115 + g), _capsula_el(C, C + W['Pie' + l] @ V(0, -.09, .13), .110 + g)]
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.16, 0) - P['Torso']), W['Torso'], np.array([.35 + g, .38 + g, .28 + g]))); return Q
SUELO_COLA = [.12, .15, .17, .18, .18, .18, .17, .15, .12]


# ------------------------------------------------------------------------------ las telas
def pesos_torso(X_): w = suaves((X_[:, 1] - .80)/.20); return ['Cadera', 'Torso'], np.stack([1 - w, w], 1)              # entre la cadera y el torso, como las hacía torso_en en el boceto
def pesos_manga(l, sg):
    H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = C - H, W - C; a, b = np.linalg.norm(d), np.linalg.norm(e); d, e = d/a, e/b; ab = uni(-Y - e*np.dot(-Y, e))
    def f(X_):
        t0, t1 = (X_ - H) @ d/a, (X_ - C) @ e/b; p0, p1 = H + np.clip(t0, -.3, 1)[:, None]*d*a, C + np.clip(t1, 0, 1.2)[:, None]*e*b; u = np.where(np.linalg.norm(X_ - p0, axis=1) < np.linalg.norm(X_ - p1, axis=1), np.minimum(1, t0), 1 + np.maximum(0, t1)); an = suaves((u - .78)/.44); ho = 1 - suaves((u + .16)/.34); pu = suaves((u - 1.06)/.32)*(.30 + .70*suaves(((X_ - p1) @ ab)/.20 + .25)); w = np.stack([ho, (1 - ho)*(1 - an), an*(1 - pu), an*pu], 1); return ['Hombro' + l, 'Brazo' + l, 'Antebrazo' + l, 'MangaP' + l], w
    return f
PUNTA_MANGA = {}

FF, CF = 9, 24; Y_F = (.875, .375); FHF, CHF = (0, 3, 6, 8), tuple(range(0, 24, 2)); FALDA = {}                          # la falda: 9 vueltas de 24 puntos; la doblan 3 x 12 huesos
ATRAS = [(f, c) for f in (1, 2) for c in (11, 12, 13)]                                                                    # por donde sale la cola va cosida a la cadera
def reja_falda(S):
    """De las secciones del boceto (más finas) a la reja que se simula, sin los pliegues: esos van dibujados."""
    S = np.array(S); n = S.shape[1]; c = S.mean(1); s = np.linspace(0, len(S) - 1, FF); Q = np.zeros((FF, CF, 3))
    for i, x in enumerate(s):
        a = min(len(S) - 2, int(x)); A = mz(S[a], S[a + 1], x - a); k = np.array([1, 2, 3, 2, 1], float); k /= k.sum(); r = sum(np.roll(A, j - 2, 0)*k[j] for j in range(5))
        for j in range(CF): q = j/CF*n; b = int(q) % n; Q[i, j] = mz(r[b], r[(b + 1) % n], q - int(q)); Q[i, j, 1] = c[a][1]*(1 - (x - a)) + c[a + 1][1]*(x - a)
    return Q
def pesos_falda(X_):
    """Cada punto, entre los cuatro huesos que tiene alrededor. La vuelta se cierra: después de la última columna viene la primera."""
    M = FALDA['malla']; yf = M[:, :, 1].mean(1); fi = np.interp(-X_[:, 1], -yf, np.arange(FF)); ce = np.array([np.interp(fi, np.arange(FF), M[:, :, k].mean(1)) for k in (0, 2)]).T; g = np.degrees(np.arctan2(X_[:, 0] - ce[:, 0], X_[:, 2] - ce[:, 1])) % 360; co = g/360*CF
    fh = np.array(FHF, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); K = len(CHF); j0 = np.floor(co/2).astype(int) % K; b = co/2 - np.floor(co/2); j1 = (j0 + 1) % K; H = ['Cadera'] + [f'Falda{r}_{c}' for r in FHF[1:] for c in CHF]; w = np.zeros((len(X_), len(H))); n = np.arange(len(X_)); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
    for r, c, q in ((i, j0, (1 - a)*(1 - b)), (i, j1, (1 - a)*b), (i + 1, j0, a*(1 - b)), (i + 1, j1, a*b)): np.add.at(w, (n, ix(r, c)), q)
    return H, w
def choques_falda(P, W, pos):
    from pano import capsula, elipsoide
    Q = [elipsoide(pos['Cadera'] + W['Cadera'] @ (V(0, .760, -.010) - P['Cadera']), W['Cadera'], (.315, .150, .275))]
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [capsula(A, B, .205, .170), capsula(B, C, .165, .130), capsula(C, C + W['Pie' + l] @ V(0, -.07, .16), .125, .110)]
    return Q

FM, CM = 10, 13; FHM, CHM = (0, 3, 6, 9), (0, 3, 6, 9, 12); MANTA = {}; ANG_M = 74; Y_M = (1.400, .780)                   # la capa: 10 filas de 13 puntos, doblada entre 3 x 5 huesos
def espalda(x, t):
    """La espalda por donde cae la capa: x de -1 a 1 (de su izquierda a su derecha), t de 0 a 1 hacia abajo."""
    g = 180 - x*ANG_M; y = Y_M[0] - (Y_M[0] - Y_M[1])*t; f = RO.torso_en(Quieto(None)); b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); hombro = .055*math.exp(-((abs(x) - .92)/.30)**2)*math.exp(-((t - .10)/.22)**2); return b + n*(mz(.066, .180, max(0.0, t)**1.2) + hombro) - Y*max(0, .87 - y)
def plano_manta(): return MANTA['malla']
def agarre_manta(): return MANTA['malla'][0].copy()
def brazos_manta(W, pos):
    L = []
    for l in 'DI':
        L.append((pos['Brazo' + l], pos['Antebrazo' + l], .175, .140))
        if 'Mano' + l in pos: x = pos['Mano' + l]; L += [(pos['Antebrazo' + l], x, .140, .125), (x, x + W['Mano' + l] @ (EJES_MANO[l][0]*.16), .125, .105)]
    return L
def choques_manta(P, W, pos):
    from pano import elipsoide, capsula
    en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); b = lambda n, x, r: elipsoide(en(n, x), W[n], r)
    Q = [b('Torso', V(0, 1.240, .006), (.385, .28, .312)), b('Torso', V(0, 1.350, .008), (.330, .15, .285)), b('Torso', V(0, 1.030, .004), (.315, .25, .285)), b('Cadera', V(0, .800, -.010), (.335, .18, .305))]
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], W['Torso'], (.195, .190, .200))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .200, .165))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: x = [pos[f'Cola{i}'] for i in range(N_COLA)]; x.append(x[-1] + W['Cola8'] @ (JUNTAS[9] - JUNTAS[8])); Q += [capsula(x[i], x[i + 1], R_COLA(i/9) + .030, R_COLA((i + 1)/9) + .030) for i in range(N_COLA)]
    return Q
def huesos_manta(m):
    from pano import Pano
    MANTA['malla'] = np.array([[espalda(-1 + 2*c/(CM - 1), f/(FM - 1)) for c in range(CM)] for f in range(FM)]); p = Pano(MANTA['malla']); p.poner(MANTA['malla']); MANTA['marcos'] = p.marcos(FHM, CHM)
    for a in FHM[1:]:
        for c in CHM: m.pieza(f'Manta{a}_{c}', MANTA['marcos'][a, c][0], 'Torso')
def pesos_manta(X_):
    x = np.degrees(np.arctan2(X_[:, 0], -(X_[:, 2] - .005)))/ANG_M; co = (np.clip(x, -1, 1) + 1)/2*(CM - 1); fi = np.clip((Y_M[0] - X_[:, 1])/(Y_M[0] - Y_M[1]), 0, 1)*(FM - 1); fh, chh = np.array(FHM, float), np.array(CHM, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(chh, co, 'right') - 1, 0, len(chh) - 2); K = len(CHM); H = ['Torso'] + [f'Manta{a}_{c}' for a in FHM[1:] for c in CHM]; w = np.zeros((len(X_), len(H)))
    a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - chh[j])/(chh[j + 1] - chh[j]), 0, 1); n = np.arange(len(X_)); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
    for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, c)), q)
    return H, w


# ------------------------------------------------------------------------------ Chamán
HOJAS = {}
def chaman_vivo(m):
    E = Quieto(m); HOJAS.clear(); T0 = ((0, 0, 0), 'Torso'); sec = []
    for k in range(8): d = polar(45*k); m.pieza(f'Hojas{k}', V(d[0]*.250, 1.425, .010 + d[2]*.215), 'Torso'); HOJAS[f'Hojas{k}'] = (45*k, d)
    for l, sg in (('D', 1), ('I', -1)): mangas_vivas(m, l, sg)
    def hoja_(o, m, p, *a, **k):
        if m.act != 'Hojas': return o(m, p, *a, **k)
        return en_pieza(m, f'Hojas{int(round(math.degrees(math.atan2(p[0]/.53, (p[2] - .010)/.325))/45)) % 8}', o, p, *a, **k)
    def falda_(o, m, *a, **k): S = o(m, *a, **k); sec.append(S); return S
    def pieza_de(ranura):                                                                                              # lo de la cintura para abajo es del pantalón
        return lambda n, c: 'pantalones' if n in ('Falda', 'Faldones') else 'armadura'
    with taller(m, {'Tunica': T0, 'Falda': ((0, 0, 0), 'Cadera'), 'Faldones': ((0, 0, 0), 'Cadera'), 'MangaD': T0, 'MangaI': T0, 'Capa': T0, 'Hojas': ((0, 1.30, .20), 'Torso', 'Hojas')}, {(RO, 'hoja'): hoja_, (RO, 'falda'): falda_}): viste(m, pieza_de(0), RO.tela_chaman, m, E, {})
    FALDA['malla'] = reja_falda(sec[0]); p = Vuelo(FALDA['malla']); p.poner(FALDA['malla']); FALDA['marcos'] = p.marcos(FHF, CHF)
    for r in FHF[1:]:
        for c in CHF: m.pieza(f'Falda{r}_{c}', FALDA['marcos'][r, c][0], 'Cadera')
    m.blandas.update(Tunica=pesos_torso, Falda=pesos_falda, Faldones=pesos_falda, MangaD=pesos_manga('D', 1), MangaI=pesos_manga('I', -1), Capa=pesos_manta)
    for s in (1, -1): viste(m, 'armadura', pelaje_brazo, m, s, 2, False, .36 if s > 0 else .66); viste(m, 'armadura', RO.muneca_chaman, m, s); viste(m, 'zapatos', RO.sandalia, m, s, RO.E2, RO.E1)
    viste(m, 'pantalones', RO.calzon, m); viste(m, 'pantalones', cinto_vivo, m); viste(m, 'casco', corona_viva, m); viste(m, 'arma', baston_vivo, m)
def mangas_vivas(m, l, sg):
    C, W = CODO*V(sg, 1, 1), MUNECA*V(sg, 1, 1)
    if 'MangaP' + l not in m.piezas: m.pieza('MangaP' + l, mz(C, W, .16), 'Antebrazo' + l)
def cinto_vivo(m):
    def cuelga(nom):
        def g(o, m, a, *r, **k): m.pieza(nom, a, 'Cadera'); q = o(m, a, *r, **k); m.en('Cinto'); return q
        return g
    def cuerda_(o, m, P, *a, **k):
        if len(P) == 3 and m.act in ('Cinto', 'Cordones'): m.pieza('Cordones', P_C(0, .800, .086), 'Cadera')
        return o(m, P, *a, **k)
    with taller(m, manos={(RO, 'bolsa'): cuelga('Bolsa'), (RO, 'calabaza'): cuelga('Calabaza'), (RO, 'cuerda'): cuerda_}): RO.cinto_chaman(m)
def corona_viva(m):
    p = []
    def cu(o, m, P, *a, **k): p.append(P[0]); m.pieza('Colgante', P[0], 'Casco'); return o(m, P, *a, **k)
    with taller(m, manos={(RO, 'cuentas'): cu, (RO, 'pluma_'): lambda o, m, *a, **k: (m.en('Colgante'), o(m, *a, **k))[1]}): RO.corona(m)

def _ejes_arma(): d, n, s = EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); return AGARRE(W0, d, n), uni(s), uni(d), uni(np.cross(uni(s), uni(d)))
LARGO = (.90, 1.12)                                             # del agarre a cada punta del bastón
def baston_vivo(m):
    """Se llama Mandoble, como el arma del Maine Coon: las herramientas y el juego la buscan con ese nombre. La cara tallada mira para donde van los dedos."""
    G_, a, f, n = _ejes_arma(); s = np.cross(a, f); m.pieza('Mandoble', G_, 'ManoI')
    def dije(o, m, p, *r, **k): q = np.asarray(p[0] if isinstance(p, list) else p, float); l = 'D' if (q - G_) @ s > 0 else 'I'; m.pieza('Dije' + l, q, 'Mandoble'); x = o(m, p, *r, **k); m.en('Mandoble'); return x
    with taller(m, {'Totem': (G_, 'ManoI', 'Mandoble')}, {(RO, 'cuentas'): dije, (RO, 'pluma_'): dije}): RO.totem(m, G_, a, f, largo=LARGO)


# ------------------------------------------------------------------------------ Guardián
LARGO_L = (.90, 1.42)
ASA = V(0, 0, -.105)                                            # dónde se agarra, desde el centro del escudo: (a lo ancho, a lo alto, hacia adelante)
def _ejes_escudo():
    """El escudo en reposo, en la mano izquierda: (lugar del agarre, S a lo ancho, U hacia arriba, N hacia adelante, centro). El asa va a lo alto: el pulgar mira hacia arriba."""
    d, n, s = EJES_MANO['D']; G_ = AGARRE(MUNECA, d, n); U = uni(s); N = -uni(n); N = uni(N - U*np.dot(N, U)); S = np.cross(U, N); return G_, S, U, N, G_ - (S*ASA[0] + U*ASA[1] + N*ASA[2])
def guardian_vivo(m):
    r = lambda q: q + '_guardian'; E = Quieto(m); T0 = ((0, 0, 0), 'Torso')
    with taller(m, {'Toalla': T0, 'CapaCordon': T0, 'Lanza': (_ejes_arma()[0], 'ManoI', 'Mandoble'), 'Escudo': (_ejes_escudo()[0], 'ManoD')}):
        for s in (1, -1): viste(m, r('armadura'), pelaje_brazo, m, s, .30, False, .10); viste(m, r('pantalones'), pelaje_pierna, m, s, True, False); viste(m, r('armadura'), RO.guante_acero, m, s); viste(m, r('zapatos'), RO.greba, m, s); viste(m, r('armadura'), RO.hombrera_concha, m, s)
        viste(m, r('pantalones'), pelaje_cadera, m); viste(m, r('armadura'), RO.peto, m); viste(m, r('pantalones'), RO.cinto_cuero, m); viste(m, r('pantalones'), RO.faldones, m); viste(m, r('armadura'), RO.toalla, m, E, {})
        q = m.piezas.get('Casco', {}).get('caras', []); n0 = len(q); viste(m, r('casco'), RO.yelmo, m); q = m.piezas['Casco']['caras']; ola = [f for f in q[n0:] if f[3].startswith('Tela')]; ids = {id(f) for f in ola}; q[:] = [f for f in q if id(f) not in ids]; m.pieza('Ola', h_(0, .300, -.030), 'Casco'); m.piezas['Ola']['caras'] += ola      # la cimera, que se mece
        G_, a, f, n = _ejes_arma(); viste(m, r('arma'), RO.lanza, m, G_, a, f, largo=LARGO_L); g, S, U, N, c = _ejes_escudo(); viste(m, r('arma'), RO.tabla_rescate, m, c, N, U)
    m.blandas['Toalla'] = pesos_manta


# ------------------------------------------------------------------------------ Rastreador
MIRA_E = (-.62, .78)                                            # hacia dónde queda la mira de la escopeta en la mano: (en contra de los dedos, hacia el dorso)
def _mira_e(): G_, a, f, n = _ejes_arma(); return uni(f*MIRA_E[0] + n*MIRA_E[1])
FUNDA = {l: (V(sg*.414, .590, .085), uni(V(-sg*.015, -1, -.03))) for l, sg in (('D', 1), ('I', -1))}                       # la funda de cada pistola en el muslo: dónde queda el puño y hacia dónde apunta
def rastreador_vivo(m):
    r = lambda q: q + '_rastreador'; E = Quieto(m); T0 = ((0, 0, 0), 'Torso')
    with taller(m, {'Tunica': T0, 'MangaD': T0, 'MangaI': T0, 'Chaleco': T0, 'Bandolera': T0, 'Panuelo': T0, 'Mochila': ((0, 1.150, -.280), 'Torso')}):
        for s in (1, -1):
            l = 'D' if s > 0 else 'I'; viste(m, r('armadura'), pelaje_brazo, m, s, 2, False, .30, True); viste(m, r('armadura'), RO.munequera, m, s); viste(m, r('zapatos'), RO.polaina, m, s); m.en('Hombrera' + l)
            viste(m, r('armadura'), bola, m, HOMBRO*V(s, 1, 1) + V(-s*.006, -.010, 0), (.172, .170, .168), lambda u, k, c, n: mz(RO.E4, RO.E2, min(1, max(0, .48 + .45*n[1] + .22*n[2]))), 'Tela', n=14, jit=.04)
        viste(m, r('armadura'), RO.camisa, m, E, {}); viste(m, r('armadura'), RO.panuelo, m, E, {}); viste(m, r('armadura'), RO.mochila, m); viste(m, r('pantalones'), RO.pantalon, m); viste(m, r('pantalones'), RO.cinto_cuero, m); viste(m, r('pantalones'), RO.colgados_rastro, m)
        def pl(o, m, p, *a, **k): m.pieza('PlumaS', p, 'Casco'); q = o(m, p, *a, **k); m.en('Casco'); return q
        with taller(m, manos={(RO, 'pluma_'): pl}): viste(m, r('casco'), RO.sombrero, m)
    m.pieza('PanueloP', V(0, 1.385, .290), 'Torso'); m.pieza('PanueloN', V(0, 1.405, -.300), 'Torso')
    def pp(X_): a = suaves((1.375 - X_[:, 1])/.20)*(X_[:, 2] > 0); b = suaves((1.395 - X_[:, 1])/.10)*(X_[:, 2] < -.20); return ['Torso', 'PanueloP', 'PanueloN'], np.stack([1 - a - b, a, b], 1)
    m.blandas.update(Chaleco=pesos_torso, Bandolera=pesos_torso, Panuelo=pp); G_, a, f, n = _ejes_arma()
    m.pieza('Escopeta', G_, 'ManoI')
    with taller(m, {'Escopeta': (G_, 'ManoI'), 'Rifle': (G_, 'ManoI', 'Escopeta')}): viste(m, r('arma'), RO.escopeta, m, G_, a, _mira_e()); viste(m, r('arma') + '_rifle', RO.rifle, m, G_, a, _mira_e())
    for l, sg in (('D', 1), ('I', -1)):
        d, n_, s_ = EJES_MANO[l]; g = AGARRE(MUNECA*V(sg, 1, 1), d, n_); m.pieza('Pistola' + l, g, 'Mano' + l)
        with taller(m, {'Pistola': (g, 'Mano' + l, 'Pistola' + l)}): viste(m, r('arma') + '_pistolas', RO.pistola, m, g, *ejes_pistola(l), lado=sg)
        m.en('Muslo' + l); viste(m, r('arma') + '_pistolas', RO.funda, m, *FUNDA[l], sg)
def ejes_pistola(l):
    """El cañón sale hacia donde van los dedos y un poco hacia el pulgar; la mira, para el lado del pulgar."""
    d, n, s = EJES_MANO[l]; u = uni(uni(d) + uni(s)*.12); return u, uni(uni(s) - u*np.dot(uni(s), u))


class Vuelo:
    """La falda: la misma tela de pano.py, pero que da la vuelta entera, y cosida atrás por donde sale la cola."""
    def __init__(s, reposo, gravedad=13.0, aire=3.4, doblez=.16, sesgo=.40, roce=.18):
        from pano import Pano
        P = np.asarray(reposo, float); p = s.p = Pano(P, gravedad=gravedad, aire=aire, freno=1.4, roce=roce, doblez=doblez, sesgo=sesgo); F, C = P.shape[:2]; s.F, s.C = F, C; k = lambda f, c: f*C + c % C; pares, tr = [], []
        for f in range(F):
            for c in range(C):
                for df, dc, q in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, sesgo), (1, -1, sesgo), (0, 2, -doblez), (2, 0, -doblez)):
                    if f + df < F and not (f == 0 and df == 0): pares.append((k(f, c), k(f + df, c + dc), float(np.linalg.norm(P[f + df, (c + dc) % C] - P[f, c]))*(1.05 if df == 0 and f > 1 else 1), q))
                if f < F - 1: a, b, d, e = k(f, c), k(f, c + 1), k(f + 1, c), k(f + 1, c + 1); tr += [(a, d, b), (b, d, e)] if (f + c) % 2 else [(a, d, e), (a, e, b)]
        pares.sort(key=lambda q: (q[0]//C, q[3])); p.ci = np.array([q[:2] for q in pares], np.int32).copy(); p.cl = np.array([q[2] for q in pares], np.float32); p.ck = np.array([q[3] for q in pares], np.float32); p.tr = np.array(tr, np.int32); s.fijos = [(0, c) for c in range(C)] + ATRAS; p.fijos = s.fijos; p.w = np.ones(F*C, np.float32); p.w[[k(*q) for q in s.fijos]] = 0; s.ag = np.array([P[q] for q in s.fijos])
    def poner(s, X_): s.p.poner(X_)
    def paso(s, agarre, choques, dt, viento): s.p.paso(agarre, choques, dt, viento)
    def malla(s): return s.p.x.reshape(s.F, s.C, 3).astype(float)
    def marcos(s, filas, cols):
        X_ = s.malla(); C = s.C; f, c = (np.array(q) for q in zip(*[(f, c) for f in filas for c in cols])); dv = X_[np.maximum(0, f - 1), c] - X_[np.minimum(s.F - 1, f + 1), c]; dv /= np.maximum(1e-9, np.linalg.norm(dv, axis=1, keepdims=True)); du = X_[f, (c + 1) % C] - X_[f, (c - 1) % C]; du = du - dv*(du*dv).sum(1)[:, None]; du /= np.maximum(1e-9, np.linalg.norm(du, axis=1, keepdims=True)); R_ = np.stack([du, dv, np.cross(du, dv)], 2); return {(int(a), int(b)): (X_[a, b], R_[i]) for i, (a, b) in enumerate(zip(f, c))}


# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    MC.materiales(m); RO.materiales_ropa(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.12, .02, .03), (1.0, .16, .20)); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('OroLuz', (.12, .07, .01), (1.0, .52, .045)); W('Aureola', (.12, .10, .04), (1.0, .78, .26), 1.25); W('Agua', (.05, .10, .14), (.24, .62, 1.0), 1.0, .4); W('Brote', (.05, .12, .04), (.34, .95, .28), 1.0)
    m.material('Cristal', (.62, .62, .62), rug=.25); m.material('Pluma', (.70, .70, .70), rug=.7)
LUCES_ = LUCES + ('GemaE', 'Vela', 'Amor', 'Rabia', 'Sueno', 'Aureola', 'OroLuz', 'Brote')

def armar(m, clases=CLASES):
    """Todo él con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, gorguera, cola, manos y patas."""
    for d in (EJES_MANO, EJE_OJO, EJE_COM): d.clear()
    cuerpo(m); cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                           # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try:
        orejas_vivas(m)
        for s in (1, -1): viste(m, 'var_ojos_0', ojo_vivo, m, s); ceja(m, s, OJO['ceja'])
        pelo_cabeza(m)
    finally: en_cara.__defaults__ = antes
    for s in (1, -1): brazo(m, s); pierna(m, s); pelaje_pata(m, s); viste(m, 'sin_armadura', hombro_peludo, m, s); viste(m, 'sin_armadura', pelaje_brazo, m, s); viste(m, 'sin_pantalones', pelaje_pierna, m, s, True, False); viste(m, 'sin_zapatos', pelaje_pierna, m, s, False, True)
    copete_vivo(m); viste(m, 'sin_armadura', pelaje_torso, m); viste(m, 'sin_pantalones', pelaje_cadera, m); gorguera_viva(m); cola_viva(m); huesos_manta(m)
    r = RO.RAREZA; chaman_vivo(m); RO.pal(r, 'guardian'); guardian_vivo(m); RO.pal(r, 'rastreador'); rastreador_vivo(m); RO.pal(r, 'chaman')
    import golden_retriever_adornos as AD; AD.epico(m); AD.legendario(m); AD.efectos(m); GV.EFECTOS = AD.EFECTOS; GV.LUCES_ = LUCES_; m.extra = dict(estado={n: dict(q) for n, q in _estado().items()})

def _estado(): return dict(GOLA=GOLA, HOJAS=HOJAS, PLUMA=PLUMA, FALDA=FALDA, MANTA=MANTA, EJE_COM=EJE_COM, EJES_MANO=EJES_MANO, EJE_OJO=EJE_OJO)
def despierta(m):
    """El modelo recién traído del horno: vuelve a llenar las medidas que se anotan al armarlo."""
    for n, q in _estado().items(): q.clear(); q.update(m.extra['estado'][n])
    return m

def efectos_de(m): return GV.efectos_de(m)
def luz(m, dirs=90, dist=.75, minimo=.34, gama=.85, tinte=(1.0, .94, .9)):
    """La sombra de los rincones, según lo que lleve puesto: el cuerpo se sombrea sin la ropa y la ropa con el cuerpo debajo, una vez por clase. Las armas, solas."""
    L = GV.prismas_lib(); g = math.pi*(3 - math.sqrt(5)); D = []
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); fx = set(efectos_de(m)); tn = np.asarray(tinte); fr = [(ranura_de(f[3]), f) for n in m.orden if n not in fx and m.piezas[n]['escala'] > .5 for f in m.piezas[n]['caras'] if f[3].split('|')[0] not in LUCES_]
    base = lambda r: r == '' or (r.startswith('sin_') and r[4:] in RANURAS); P_ = [(base, lambda r: base(r) or r.startswith('var_'))]
    for c in CLASES: suyo = {en_ranura(q, c) for q in RANURAS if q != 'arma'}; P_ += [(lambda r, s=suyo: r == '' or r in s, lambda r, s=suyo: r in s), (lambda r, s=suyo, c=c: r == '' or r in s or r in {f'{q}_{k}' for q in s for k in ('epico', 'legendario')}, lambda r, s=suyo: r in {f'{q}_{k}' for q in s for k in ('epico', 'legendario')})]
    for a in sorted({r for r, _ in fr if r.startswith('arma') and not r.startswith('armadura')}): P_.append((lambda r, a=a: r == a or r == a.rsplit('_', 1)[0] and a.endswith(('_epico', '_legendario')), lambda r, a=a: r == a))
    for tapan, reciben in P_:
        T = [(f[0][0], f[0][a], f[0][a + 1]) for r, f in fr if tapan(r) for a in range(1, len(f[0]) - 1)]; F = [f for r, f in fr if reciben(r)]
        if not F or not T: continue
        T = np.ascontiguousarray(np.array(T, np.float32)); L.preparar(T.ctypes.data, len(T)); P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar()
        for f, a in zip(F, o): k = minimo + (1 - minimo)*float(a)**gama; f[2] = np.asarray(f[2])*k*(1 - (1 - tn)*(1 - k))

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90, rareza='superior'):
    RO.pal(rareza, 'chaman'); m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import golden_retriever_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def desviste(m, puesto, clase='chaman', modo=''):
    """Deja solo lo que se vería con esa ropa. puesto: {ranura: rareza}."""
    from bipedo import punta
    m.puntas = {n: punta(m, {n: m.piezas[n]['pivote']}, n) for n in m.orden if m.piezas[n]['caras']}; c = '' if clase == 'chaman' else '_' + clase
    va = {'', 'var_ojos_0'} | {('sin_' + r) for r in RANURAS if r not in puesto} | {r + c + (modo if r == 'arma' and clase == 'rastreador' else '') for r in puesto} | {f'{r}_{q}' for r, q in puesto.items()} | {f'{r}{c}_{q}' for r, q in puesto.items()}
    for q in m.piezas.values(): q['caras'] = [f for f in q['caras'] if ranura_de(f[3]) in va]
    return m

if __name__ == '__main__':
    import golden_retriever_vivo as G_
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/gr/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G_.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40)), rareza=op.get('rareza', 'superior')); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G_.desviste(m, ro, op.get('clase', 'chaman'), op.get('modo', '')).escribir(sal, piel=True, sueltas=G_.efectos_de(m)))
