"""El Husky siberiano, corazón de aurora, para jugar con él: el boceto de husky_siberiano.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos firmes que se levantan, comisuras, colmillos (uno le asoma con la boca cerrada), lengua de tres tramos, el párpado de abajo, brillo que crece y ojos
             cerrados de contento o de sueño; cada ojo con su reflejo: celeste el izquierdo, miel el derecho
  orejas     paradas, de dos huesos: la punta de la izquierda se le dobla cuando se está aguantando un secreto
  máscara    arriba, solo para pelear; abajo, escondida en la bufanda. Se la baja para aullar
  cinta      las dos puntas del nudo son cadenas que se van con el viento
  bufanda    la vuelta sigue al cuello y las dos puntas son cadenas largas que se van con el viento
  Don Tronco pieza suelta, al cinto, con su propia bufandita: lo toma, le habla, lo deja de señuelo
  cola       nueve tramos en hoz, con sus mechones: con ella borra las huellas
  ropa       el abrigo del Brujo es tela de verdad que da la vuelta entera, con las bandas de aurora en el ruedo; su capa, la misma tela con la constelación del trineo; el frasco
             cuelga del báculo como un péndulo; el manto del Berserker son 8 gajos que se levantan con los hombros

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma, con lo del Ninja, que es su clase de siempre. Lo del Brujo y lo del Berserker va en
«armadura_brujo», «armadura_berserker»…; «sin_<ranura>» es lo que se ve cuando no la lleva (sin nada puesto no lleva NADA: solo pelo), y «_epico» y «_legendario», los
adornos de esas rarezas (husky_siberiano_adornos.py).
Uso: python3 husky_siberiano_vivo.py salida.glb [--clase=brujo] [--rareza=epico] [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import husky_siberiano as MC, husky_siberiano_ropa as RO, ojos_perro as OP
from husky_siberiano import *
from husky_siberiano_copias import GV, RV, G
H = MC

ESCALA = .6317                                                  # del modelo a bloques: de pie mide lo mismo que todos (1,71). En el juego se agranda con su porte: 2,5 bloques
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
CLASES = RV.CLASES = ('ninja', 'brujo', 'berserker')            # la primera es la de siempre
en_ranura = RV.en_ranura = lambda r, c: r if c == 'ninja' else f'{r}_{c}'
taller, suaves, Vuelo = RV.taller, RV.suaves, RV.Vuelo
LADOS = ((1, 'D'), (-1, 'I')); I3_ = np.eye(3)
class Quieto(RV.Quieto):
    """El cuerpo en su reposo, para dibujar encima con las funciones del boceto las telas que allá se hacían sobre el cuerpo ya posado."""
    @property
    def W(s): return {n: I3_ for n in s.m.piezas}
def en_pieza(m, pieza_, f, /, *a, **k):
    """Dibuja f en esa pieza y vuelve a la que estaba elegida."""
    antes = m.act; m.act = pieza_; r = f(m, *a, **k); m.act = antes; return r
class desvia:
    """Mientras dura, lo que se dibujaría en una pieza va a otra: {'PieD': 'BotaD'}."""
    def __init__(s, m, mapa): s.m, s.mapa = m, mapa
    def __enter__(s): en = type(s.m).en.__get__(s.m); s.m.en = lambda n: en(s.mapa.get(n, n)); return s.m
    def __exit__(s, *a): del s.m.en
def cuelga(nom, madre='Cadera', pivote=None):
    """Lo que dibuje esa función, y lo que venga después, va en su propia pieza, que se mece desde donde está amarrada."""
    def g(o, m, a, *r, **k): m.pieza(nom, a if pivote is None else pivote, madre) if nom not in m.piezas else m.en(nom); return o(m, a, *r, **k)
    return g
def aparte(nom, madre):
    """Solo lo que dibuje esa función (una cinta: el primer argumento es su línea) va en su propia pieza; después sigue la que estaba."""
    def g(o, m, P, *a, **k):
        antes = m.act
        if nom not in m.piezas: m.pieza(nom, P[0], madre); m.act = antes
        return en_pieza(m, nom, o, P, *a, **k)
    return g
nudo_ = aparte('NudoC', 'Casco')                                # las dos puntas del nudo de la capucha del Brujo
VAINA = tuple(V(x*1.24, ya(y), z - .072) for x, y, z in ((-.215, 1.485, -.300), (.205, .870, -.300), (.3, 1.2, -.3))); BOCA = .190      # la vaina: la boca, la punta y un lado; cuánto asoma el mango
TRONCO_EJES = (V(.16, 1, .06), V(-.50, .04, -1)); LUGAR_TRONCO = V(-.330, 1.085, -.330)
EJE_COM, GOLA, FALDA, MANTA, HOJAS = RV.EJE_COM, RV.GOLA, RV.FALDA, RV.MANTA, RV.HOJAS
TIRAS = {}                                                      # las cadenas de tela: nombre -> puntos de las junturas


# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'] = 'abierta'; GESTO['sonrisa'] = .35                                                     # por dentro se pinta siempre: cerrada no se ve
    era = H.belfo, H.boca; H.belfo, H.boca = lambda *a: None, lambda *a: None
    try: cabeza(m)
    finally: H.belfo, H.boca = era
    m.en('Cabeza'); bola(m, h_(0, -.146, .118), (.140, .084, .100), BOCA, 'Piel', n=12, jit=.03); en, tubo = m.en, m.tubo
    for sg, l in LADOS:                                                                                                 # el belfo de cada lado: se levanta para gruñir y para sonreír
        m.pieza('Hocico' + l, h_(sg*.118, -.074, .270), 'Cabeza'); m.pieza('Bigotes' + l, h_(sg*.140, -.130, .350), 'Hocico' + l); peg = m.pegar
        m.en = lambda n, l=l: en('Hocico' + l if n == 'Cabeza' else n); m.pegar = lambda P, *a, l=l, **k: peg(['Hocico' + l], *a, **k); m.tubo = lambda *a, l=l, **k: en_pieza(m, 'Bigotes' + l, lambda m, *a, **k: tubo(*a, **k), *a, **k)
        try: belfo(m, sg)
        finally: del m.en, m.pegar, m.tubo
        cl = [(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)]; P = [curva(cl, u) for u in np.linspace(0, 1, 21)]; D_ = [V(sg*.25, -.45 if i < 14 else -.10, .20 if i < 5 else .05) for i in range(21)]        # el borde oscuro del labio
        T = [x for x in m.pegar(['Hocico' + l, 'Cabeza'], [h_(p[0], p[1] - (.10 if i < 14 else .0), p[2]) + d for i, (p, d) in enumerate(zip(P, D_))], [-d for d in D_], 1.2) if x is not None]; k = len(T) - 6
        m.en('Hocico' + l); m.trazo(T[:k + 1], .0100, .0085, U1, 'Piel', lambda w: 1.0 - .20*w); m.pieza('Comisura' + l, T[k][0], 'Hocico' + l); EJE_COM[l] = uni(T[k + 1][1]); m.trazo(T[k:], .0095, .0082, U1, 'Piel', lambda w: .92 - .72*w**1.2)
        m.pieza('Colmillo' + l, h_(sg*.066, -.178, .416), 'Cabeza'); G.diente(m, h_(sg*.066, -.182, .416), V(sg*.06, -1, .06), .052, .0165); m.en('Cabeza'); [G.diente(m, h_(sg*x, -.176, z), V(0, -1, 0), .026, .0150) for x, z in ((.098, .352), (.118, .294), (.133, .238))]
    m.pieza('Afuera', h_(.098, -.200, .430), 'HocicoD'); G.diente(m, h_(.096, -.180, .426), V(.10, -1, .10), .074, .0170)                                        # el que no le cabe
    m.pieza('Dientes', h_(0, -.168, .450), 'Cabeza'); [G.diente(m, h_(sg*x, -.172, z), V(0, -1, .05), .020, .0115) for sg in (1, -1) for x, z in ((.013, .452), (.037, .446))]
    m.pieza('Mandibula', h_(0, -.138, .080), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.3, fase=.5) for z, y, a, b, c in ((.024, -.200, .172, .030, .056), (.105, -.206, .156, .030, .056), (.195, -.207, .128, .030, .050), (.285, -.206, .100, .028, .043), (.362, -.203, .076, .026, .036), (.410, -.198, .052, .021, .028), (.432, -.193, .028, .013, .017))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(B2, B0, min(1, max(0, .46 + .3*u - .2*n[1]))), jit=.02)
    bor = [(.166, -.188, .070), (.158, -.188, .165), (.136, -.190, .262), (.109, -.190, .344), (.076, -.188, .402), (.038, -.184, .432)]; bor = bor + [(0, -.183, .440)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0100]*len(bor), U1, 'Piel', n=6, jit=.03)
    m.pieza('DientesB', h_(0, -.188, .392), 'Mandibula')
    for sg in (1, -1): G.diente(m, h_(sg*.058, -.188, .392), V(sg*.10, 1, .06), .044, .0150); [G.diente(m, h_(sg*x, -.186, z), V(0, 1, .04), .016, .0100) for x, z in ((.013, .420), (.034, .413))]
    lengua_viva(m); gruñido(m)

LEN = [(0, V(0, -.200, .060)), (.22, V(0, -.184, .150)), (.45, V(0, -.177, .235)), (.66, V(0, -.177, .310)), (.85, V(0, -.182, .370)), (1, V(0, -.190, .410))]
def lengua_viva(m):
    """Angosta y larguísima, en tres tramos: adentro está escondida; cuando corre se le olvida afuera."""
    an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.060, .080, .084, .078, .054, .020))); g = lambda t: .019*(1 - .30*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .50), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))):
        pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .20 + .95*(a + (b - a)*u) + (.10 if k in (0, 1, 4, 5) else -.12))) if k < 6 else LENGUA2, 'Piel', jit=.025)
def gruñido(m):
    """Las arrugas del hocico: solo cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .000, .340), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.396, .346, .296)): m.trazo([q for q in m.pegar(['Cabeza'], [h_(sg*x, .5, z - .08*t) for x, t in ((.022, 0), (.048, .20), (.078, .60), (.100, 1.0))], [V(0, -1, 0)]*4) if q], .0085 - .001*j, .009, N3, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

# ------------------------------------------------------------------------------ ojos: Botón clásico, de fábrica; los otros cinco los suma ojos_al_juego.py
R_OJO = .110; SRGB = lambda c: tuple(float(x*12.92 if x <= .0031308 else 1.055*x**(1/2.4) - .055) for x in c); LIN = lambda x: np.where(np.asarray(x, float) <= .04045, np.asarray(x, float)/12.92, ((np.asarray(x, float) + .055)/1.055)**2.4)
PELO_BOTON, PELO_TALLA = (B0, B1, B2, B3, B1), (N1, N2, N3, N4, B1)                                                     # el párpado: blanco como la cara en los de botón, gris en los tallados
REFLEJOS = {sg: ((-13, 17, .0152, SRGB(REFLEJO[sg][0]), 'Fijo'), (-17, 11.5, .0166, SRGB(REFLEJO[sg][1]), 'Fijo')) for sg in (1, -1)}      # el celeste y el miel, abajo
RB_ = dict(clasico=.108, sol=.112, grande=.120)                                                                        # su cara es más angosta que la del Golden: los de botón, un poco menos grandes
def lo_suyo(nombre, sg):
    """Lo que este ojo lleva distinto en él (ojos_perro.talla)."""
    return dict(Rb=RB_[nombre], reflejo=REFLEJOS[sg]) if nombre in RB_ else {}
_Q = OP.PERROS['clasico']; HW, D_OJO = _Q['hb']*RB_['clasico']/R_OJO, _Q['Db']*RB_['clasico']/R_OJO
def ojo_vivo(m, sg):
    """Con lo que hace falta para actuar: el brillo grande es una pieza aparte (crece de noche y cuando se enternece, se achica del susto), el párpado de abajo y los ojos
    cerrados, de contento (^) y de sueño (u)."""
    def pon(P, no, col, mat):                                                                                           # el reflejo del fondo tiene su propia luz: no cambia con la hora
        if mat == 'Fijo':
            col = np.asarray(col, float); mat = 'Fijo' + ''.join(f'{round(float(x)*99):02d}' for x in col); m.material(mat, tuple(LIN(col)*.17), emis=tuple(LIN(col)), fuerza=1.0, rug=.4) if mat not in m.mats else None; col = V(1, 1, 1)
        m.cara(P, no, col, mat)
    q = H.O.OJOS['clasico']; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el'], ('Cabeza',)); n = uni(V(sg*.34, .03, 1)); R = R_OJO; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = H.O.direc(n, s, u); g = OP.talla('clasico', sg, c, n, s, u, R, pelo=PELO_BOTON, de=lo_suyo('clasico', sg))
    m.pieza('Ojo' + l, c, 'Cabeza'); [pon(*f) for f in g.m.piezas['Cabeza']['caras']]; m.pieza('Pupila' + l, c, 'Cabeza'); L = [f for f in g.m.piezas['Pupila']['caras'] if f[3] == 'Brillo']; gr, k = L[:10], .62; o = np.mean([f[0].mean(0) for f in gr], 0)
    [pon(*f) for f in g.m.piezas['Pupila']['caras'] if not any(f is x for x in gr)]; m.pieza('PupilaG' + l, o, 'Pupila' + l); [m.cara(o + (f[0] - o)/k, *f[1:]) for f in gr]                                                        # al 62 % es la de siempre
    m.pieza('Parpado' + l, c, 'Cabeza'); [pon(*f) for f in g.m.piezas['Parpado']['caras']]; hw, D_, z = HW, D_OJO, HW/30; rd = math.radians
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0255; filas = []                                                    # el de abajo: escondido hasta que sonríe con los ojos
    for e_, k0 in ((-D_ - 8, 1.004), (-D_ - 13, 1.002), (-D_ - 25, .975), (-D_ - 39, .92), (-D_ - 55, .82)):
        f = []
        for x in (np.array((-46, -36, -24, -12, 0, 12, 24, 36, 46))*z).tolist(): xx = rd(x); y = rd(e_ + .0062/z*x*x); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*(1 - .10*max(0, (abs(x)/z - 30)/16)), d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .16 else mz(B2, B1, .6), jit=.04); k = hw/37*1.12
    for nom, contento in (('Feliz', True), ('Sueno', False)):                                                           # la línea va gorda: es lo único que queda del ojo
        m.pieza(nom + l, c, 'Cabeza', .002); R2_ = R + .0385; tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(B1, B0, min(1, max(0, uu*1.5 - .50))), jit=.04)
        L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0095) for x, y in L], [.0085, .0145, .0190, .0205, .0190, .0145, .0085], U2, 'Pelo', n=6, jit=0)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
L_OREJA, DOBLEZ = .345, .56
def eje_oreja(sg): return h_(sg*.176, .150, -.034), uni(V(sg*.20, 1, -.06)), uni(V(sg*.30, .05, 1))
PUNTA_O = {l: eje_oreja(sg)[0] + eje_oreja(sg)[1]*L_OREJA for sg, l in LADOS}
EJE_DOBLEZ = {l: uni(np.cross(eje_oreja(sg)[1], eje_oreja(sg)[2])) for sg, l in LADOS}                                  # alrededor de esto se le dobla la punta hacia adelante
def orejas_vivas(m):
    """La oreja del boceto, parada, entre dos huesos: la base y la punta."""
    for sg, l in LADOS:
        oreja(m, sg); A, su, mi = eje_oreja(sg); q = m.piezas['Oreja' + l]; q['pivote'] = A + su*.03; m.pieza('OrejaP' + l, A + su*L_OREJA*DOBLEZ - mi*.012, 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l); m.piezas['OrejaM' + l]['caras'] = q['caras']; q['caras'] = []
        def pesos(X_, A=A, su=su, l=l): k = suaves(((X_ - A) @ su/L_OREJA - DOBLEZ + .13)/.26); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos

def pelo_cabeza(m):
    """El pelo de la cara, el borde del antifaz, las patillas (con su resorte) y los cachetes colorados. Con cinta, casco o capucha se le ve igual."""
    for sg, l in LADOS: m.pieza('Patilla' + l, h_(sg*.262, -.030, .000), 'Cabeza')
    lado = {(H, 'onda'): lambda o, m, p, *a, **k: en_pieza(m, 'PatillaD' if p[0] > 0 else 'PatillaI', o, p, *a, **k)}
    with taller(m, manos=lado): pelusa(m)
    antifaz(m)
    for sg, l in LADOS:
        m.pieza('Rubor' + l, en_cara(m, sg*46, -12)[0], 'Cabeza', .002)
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(46 + da) + sg*dx, -12 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0130, .012, rgb('#ff8f98'), 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))
def copete_vivo(m):
    """La cresta corta y la nuca: sin nada en la cabeza, y también con la cinta del Ninja, que se las deja afuera."""
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); m.pieza('NucaP', h_(0, .150, -.230), 'Cabeza')
    def onda_(o, m, p, *a, **k): d = np.asarray(p, float) - HC - V(0, .02, -.02); return en_pieza(m, 'Copete' if math.degrees(math.atan2(d[1], d[2])) % 360 < 134 else 'NucaP', o, p, *a, **k)
    for r in ('sin_casco', 'casco'):
        with taller(m, manos={(H, 'onda'): onda_}): viste(m, r, copete, m)

# ------------------------------------------------------------------------------ la gorguera
CORTA = {'sin_armadura': (False, 1.0), 'armadura': (True, MELENA['ninja']), 'armadura_brujo': (True, MELENA['brujo']), 'armadura_berserker': (True, MELENA['berserker'])}      # cuánta melena le deja ver la ropa
def _gajo(p): return f"{'Gola' if p[1] < 1.805 else 'Gorja'}{int(round(math.degrees(math.atan2(p[0], p[2] - .03))/45)) % 8}"
def gorguera_viva(m):
    """El cuello de invierno. Cada gajo es un hueso con su resorte; lo que cambia con la ropa va una vez por ranura."""
    GOLA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.300, 1.715, .010 + d[2]*.225), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.205, 1.880, .048 + d[2]*.175), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    with taller(m, {'Gorguera': ((0, 0, 0), 'Torso')}, {(H, 'onda'): lambda o, m, p, *a, **k: en_pieza(m, _gajo(p), o, p, *a, **k)}): [viste(m, r, gorguera, m, Quieto(m), V(0, 0, 0), v, c) for r, (v, c) in CORTA.items()]

# ------------------------------------------------------------------------------ la cola en hoz
N_COLA = 9; K_COLA = 1.30; R_COLA = lambda u: K_COLA*float(np.interp(u, (0, .10, .35, .65, .88, 1), (.070, .076, .074, .064, .046, .024)))
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """Sale baja, barre a su izquierda y remata en alto, gorda y pareja como una escobilla: gris por el lomo, blanca por afuera de la curva y en la punta."""
    f = curva_cola(); az = random.Random(231); K = 20; X_ = [f(i/K) for i in range(K + 1)]; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6)); P = [np.array(q, float) for q in COLA]; cen = (P[0] + P[-1])/2*.55 + np.mean(P, 0)*.45
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); o = x - cen; o = o - d*np.dot(o, d); o = uni(o) if np.linalg.norm(o) > .03 else (M[-1][2] if M else uni(Y - d*d[1])); M.append((x, d, o, np.cross(d, o)))      # o: hacia afuera de la curva
    def ejes(u): k = min(K - 1e-6, max(0, u*K)); i = int(k); d, o = uni(mz(M[i][1], M[i + 1][1], k - i)), mz(M[i][2], M[i + 1][2], k - i); o = uni(o - d*np.dot(o, d)); return f(u), d, o, np.cross(d, o)
    for i in range(N_COLA): a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); m.loft([ovalo(x, S, o, R_COLA(u), R_COLA(u), n=11, p=2.1, fase=.5) for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4) for x, d, o, S in (ejes(u),)], N4, jit=.05)      # cada tramo entra un poco en el que sigue
    for i in range(K + 1):
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); n = 13; la = K_COLA*float(np.interp(u, (0, .12, .30, .60, .85, 1), (.110, .150, .205, .225, .215, .180))); m.en(f'Cola{tr(max(0, u - .012))}')
        for q in range(n):
            t = 360*(q + (.5 if i % 2 else 0))/n + az.uniform(-6, 6); co, se_ = math.cos(math.radians(t)), math.sin(math.radians(t)); e = o*co + S*se_; bl = co > .15 or u > .80 + .10*co; a, b = (BLANCO[(q + i) % 3] if bl else (PASO if co > -.20 else LOMO if co < -.62 else COSTADO)[(q*2 + i) % 3])
            onda(m, x + e*r*.62 - d*.012, uni(e*.90 + d*.62), uni(e*(.32 - .08*u) + d*.95 - Y*.10), e, la*(1.06 + .16*max(0, co))*az.uniform(.92, 1.08), .066, .030, a, b, riz=.03, fase=i*1.1 + q, perfil=PUA, jit_p=.04)
    x, d, o, S = M[-1]; m.en(f'Cola{N_COLA - 1}')
    for j in range(9): a = 2*math.pi*j/8; e = (S*math.cos(a) + o*math.sin(a))*(1 if j < 8 else 0); onda(m, x + e*.014 - d*.03, uni(d + e*.55), uni(d + e*.16), e + o*.01, .200*K_COLA*az.uniform(.92, 1.08), .046, .024, B2 if j % 2 else B3, B0, riz=.03, fase=j, perfil=PUA)
_capsula_el = RV._capsula_el
def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con lo gordo de la cola sumado: la espalda con lo que lleve (Don Tronco, el manto o la capa), las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .105
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [_capsula_el(A, B, .195 + g), _capsula_el(B, C, .135 + g), _capsula_el(C, C + W['Pie' + l] @ V(0, -.11, .16), .130 + g)]
    en = lambda x: pos['Torso'] + W['Torso'] @ (np.asarray(x, float) - P['Torso']); Q.append((en((0, 1.58, 0)), W['Torso'], np.array([.430 + g, .36 + g, .330 + g]))); Q.append((en((0, 1.28, 0)), W['Torso'], np.array([.270 + g, .26 + g, .230 + g])))
    if 'Tronco' in pos: Q.append(_capsula_el(pos['Tronco'] - W['Tronco'] @ V(.035, .20, .01), pos['Tronco'] + W['Tronco'] @ V(.035, .20, .01), .125 + g))
    return Q
SUELO_COLA = [.16, .19, .21, .22, .22, .22, .21, .18, .15]

# ------------------------------------------------------------------------------ las telas
pesos_falda, pesos_manta, reja_falda, huesos_manta = RV.pesos_falda, RV.pesos_manta, RV.reja_falda, RV.huesos_manta
def pesos_torso(X_): w = suaves((X_[:, 1] - 1.09)/.22); return ['Cadera', 'Torso'], np.stack([1 - w, w], 1)              # entre la cadera y el torso, igual que RO.torso_en
RV.pesos_torso = pesos_torso
FF, CF, FHF, CHF, FM, CM, FHM, CHM = RV.FF, RV.CF, RV.FHF, RV.CHF, RV.FM, RV.CM, RV.FHM, RV.CHM
plano_manta, agarre_manta, brazos_manta = RV.plano_manta, RV.agarre_manta, RV.brazos_manta
def pesos_cuello(X_):
    """La vuelta de la bufanda: abajo va con el pecho y arriba acompaña a medias al cuello."""
    k = suaves((X_[:, 1] - 1.76)/.20)*.55; return ['Torso', 'Cuello'], np.stack([1 - k, k], 1)
def pesos_bota(l):
    def f(X_): k = suaves((X_[:, 2] - .098)/.091); return ['Pie' + l, 'Garra' + l], np.stack([1 - k, k], 1)
    return f
def pesos_tira(nom, madre):
    """Una cinta larga: cada punto, entre los dos huesos de la cadena que tiene más cerca."""
    def f(X_):
        J = np.array(TIRAS[nom]); n = len(J) - 1; m_ = []; best = np.full(len(X_), 1e9); s_ = np.zeros(len(X_))
        for i in range(n): d = J[i + 1] - J[i]; t = np.clip((X_ - J[i]) @ d/float(d @ d), 0, 1); e = np.linalg.norm(X_ - J[i] - t[:, None]*d, axis=1); q = e < best; best[q] = e[q]; s_[q] = (i + t)[q]
        k = s_ - .5; w = np.zeros((len(X_), n + 1)); i = np.clip(np.floor(k).astype(int), -1, n - 1); a = np.clip(k - i, 0, 1); a = np.where(i >= n - 1, 0, a); r = np.arange(len(X_)); w[r, i + 1] += 1 - a; w[r, np.minimum(n, i + 2)] += a; return [madre] + [f'{nom}{j}' for j in range(n)], w
    return f
def cadena(m, nom, P, n, madre):
    """Los n huesos de una cinta que sigue los puntos P, repartidos parejo."""
    P = np.array(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); J = [np.array([np.interp(s[-1]*i/n, s, P[:, k]) for k in range(3)]) for i in range(n + 1)]; TIRAS[nom] = J; pa = madre
    for i in range(n): pa = m.pieza(f'{nom}{i}', J[i], pa)
def choques_falda(P, W, pos):
    from pano import capsula, elipsoide
    Q = [elipsoide(pos['Cadera'] + W['Cadera'] @ (V(0, 1.045, -.014) - P['Cadera']), W['Cadera'], (.352, .190, .300))]
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [capsula(A, B, .256, .222), capsula(B, C, .222, .188), capsula(C, C + W['Pie' + l] @ V(0, -.09, .22), .175, .150)]
    return Q
RV.ANG_M, RV.Y_M, Y_MV = 76, (ya(1.270), ya(.900)), (1.270, .900)
def espalda(x, t):
    """La espalda por donde cae la capa de estrellas: x de -1 a 1 (de su izquierda a su derecha), t de 0 a 1 hacia abajo."""
    g = 180 - x*mz(62, 80, t); y = Y_MV[0] - (Y_MV[0] - Y_MV[1])*t; f = RO.torso_en(Quieto(None)); b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); hombro = .055*math.exp(-((abs(x) - .92)/.30)**2)*math.exp(-((t - .10)/.22)**2); return b + n*(mz(.050, .205, max(0.0, t)**1.2) + hombro) - Y*max(0, .87 - y)
RV.espalda = espalda
def choques_manta(P, W, pos):
    from pano import elipsoide, capsula
    en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); b = lambda n, x, r: elipsoide(en(n, x), W[n], r)
    Q = [b('Torso', V(0, 1.600, .010), (.470, .32, .345)), b('Torso', V(0, 1.310, .000), (.300, .26, .262)), b('Cadera', V(0, 1.065, -.014), (.360, .22, .335))]
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], W['Torso'], (.215, .210, .215))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .245, .205))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: x = [pos[f'Cola{i}'] for i in range(N_COLA)]; x.append(x[-1] + W['Cola8'] @ (JUNTAS[9] - JUNTAS[8])); Q += [capsula(x[i], x[i + 1], R_COLA(i/9) + .055, R_COLA((i + 1)/9) + .055) for i in range(N_COLA)]
    return Q
T0, K0_ = ((0, 0, 0), 'Torso'), ((0, 0, 0), 'Cadera')
_ejes_arma, EJES_MANO_ = RV._ejes_arma, EJES_MANO
def _ejes_otra(): d, n, s = EJES_MANO['D']; G_ = AGARRE(MUNECA, d, n); return G_, uni(s), uni(d), uni(np.cross(uni(s), uni(d)))      # lo mismo, en su mano izquierda
def botas(m, r, f):
    """La bota se dobla en los dedos: va entre el pie y la garra."""
    for sg, l in LADOS:
        if 'Bota' + l not in m.piezas: m.pieza('Bota' + l, (0, 0, 0), 'Pie' + l); m.blandas['Bota' + l] = pesos_bota(l)
        with desvia(m, {'Pie' + l: 'Bota' + l}): viste(m, r, f, m, sg)

# ------------------------------------------------------------------------------ Ninja
def ninja_vivo(m):
    E = Quieto(m); q_ = [0]; va = lambda f, *a, **k: viste(m, 'armadura', f, m, *a, **k)
    for s in (1, -1): va(H.trapecio, s); va(H.hombro_peludo, s); va(H.pelaje_brazo, s, ante=.10); va(RO.brazal_ninja, s)
    va(RO.sode, 1)
    def cinta_(o, m, P, *a, **k):                                                                                       # las dos puntas de la bufanda: cada una, su cadena; lo que sigue (el copo, los flecos) va con ella
        nom, n = (('BufA', 6), ('BufB', 5))[q_[0]]; q_[0] += 1; cadena(m, nom, P, n, 'Torso'); m.pieza(nom + 'M', (0, 0, 0), 'Torso'); m.blandas[nom + 'M'] = pesos_tira(nom, 'Torso'); return o(m, P, *a, **k)
    with taller(m, {n: T0 for n in ('Jaqueta', 'Solapas', 'Pechera', 'CuerdaPecho', 'Emblema')}): va(RO.jaqueta, E, {}); va(RO.cuerda_pecho, E); va(RO.emblema_espalda, E)
    with taller(m, {'Bufanda': T0}, {(RO, 'bola'): cuelga('NudoB', 'Torso'), (RO, 'cinta'): cinta_}): va(RO.bufanda, E, {}, True)
    m.blandas.update(Jaqueta=pesos_torso, Solapas=pesos_torso, Pechera=pesos_torso, CuerdaPecho=pesos_torso, Emblema=pesos_torso, Bufanda=pesos_cuello)
    with taller(m, {'Vaina': (VAINA[0], 'Torso'), 'Tronco': (LUGAR_TRONCO, 'Cadera')}, {(RO, 'cinta'): aparte('BufT', 'Tronco'), (RO, 'cuerda'): lambda o, m, P, *a, **k: (m.pieza('CuerdaT', P[0], 'Cadera'), o(m, P, *a, **k))[1] if m.act == 'Tronco' and P[0][1] > 1.13 else o(m, P, *a, **k)}): viste(m, lambda n, c: 'arma' if n == 'Vaina' else 'armadura', RO.espalda_ninja, m, E, True)
    viste(m, 'pantalones', RO.pantalon_ninja, m)
    with taller(m, manos={(RO, 'bola'): cuelga('ObiP')}): viste(m, 'pantalones', RO.obi, m)
    m.en('Cinto')
    with taller(m, manos={(RO, 'frasco_sapo'): cuelga('FrascoS'), (RO, 'cascabeles'): cuelga('Cascabel'), (RO, 'disco'): cuelga('CoposC', pivote=RO.PC(-54, .850, .066)), (RO, 'cuerda'): cuelga('KunaiC', pivote=RO.PC(-104, .862, .062))}): viste(m, 'pantalones', RO.colgados_ninja, m)
    viste(m, 'pantalones', RO.faldones_ninja, m); botas(m, 'zapatos', RO.tabi); viste(m, 'casco', RO.cinta_ninja, m); c_ = [0]
    def punta_(o, m, P, *a, **k):                                                                                       # las puntas del nudo de la cinta, una cadena cada una
        nom = ('CinA', 'CinB')[c_[0]]; c_[0] += 1; cadena(m, nom, P, 3, 'Casco'); m.pieza(nom + 'M', (0, 0, 0), 'Casco'); m.blandas[nom + 'M'] = pesos_tira(nom, 'Casco'); return o(m, P, *a, **k)
    with taller(m, {'CintaNudo': (h_(0, .060, -.330), 'Casco', 'NudoC')}, {(RO, 'cinta'): punta_}): viste(m, 'casco', RO.nudo_cinta, m, E, {})
    viste(m, 'casco', RO.mascara, m); viste(m, 'arma', ninjato_vivo, m); viste(m, 'arma', shuriken_vivo, m)
K_ESPADA = 1.40
def ninjato_vivo(m):
    """Se llama Mandoble, como el arma del Maine Coon: las herramientas y el juego la buscan con ese nombre. El filo mira para donde van los dedos."""
    G_, a, f, n = _ejes_arma(); p = G_ - a*.186*K_ESPADA
    def borla(o, m, c, *r, **k):
        if np.linalg.norm(np.asarray(c, float) - p) > .12: return o(m, c, *r, **k)
        q = m.piezas['Mandoble']['caras']; hilo = [x for x in q if x[3].startswith('Tela') and np.linalg.norm(x[0].mean(0) - p) < .075 and (x[0].mean(0) - G_) @ a < -.180*K_ESPADA]; ids = {id(x) for x in hilo}; q[:] = [x for x in q if id(x) not in ids]
        m.pieza('Borla', p, 'Mandoble'); m.piezas['Borla']['caras'] += hilo; return o(m, c, *r, **k)
    with taller(m, {'Ninjato': (G_, 'ManoI', 'Mandoble')}, {(RO, 'bola'): borla}): RO.ninjato(m, G_, a, f, K_ESPADA)
LUGAR_SHU = .167                                                # del puño a donde sostiene el copo, hacia los dedos
def shuriken_vivo(m): G_, a, f, n = _ejes_otra(); m.pieza('Shuriken', G_ + f*LUGAR_SHU, 'ManoD'); RO.copo_acero(m, G_ + f*LUGAR_SHU, f, .205, a)

# ------------------------------------------------------------------------------ Brujo
def pesos_manto(X_):
    """El manto (el de piel del Brujo y el de pelo del Berserker): en el cuello va con el pecho y hacia afuera se reparte entre los dos gajos que tenga al lado."""
    g = np.degrees(np.arctan2(X_[:, 0]/.44, (X_[:, 2] - .010)/.34)) % 360; q = np.sqrt((X_[:, 0]/.30)**2 + ((X_[:, 2] - .020)/.25)**2); k = suaves(np.maximum((q - 1.05)/.75, (1.72 - X_[:, 1])/.38)); a = g/45; i = np.floor(a).astype(int) % 8; b = a - np.floor(a); w = np.zeros((len(X_), 9)); n = np.arange(len(X_)); w[:, 0] = 1 - k; w[n, 1 + i] += k*(1 - b); w[n, 1 + (i + 1) % 8] += k*b; return ['Torso'] + [f'Manto{j}' for j in range(8)], w
def gajos_manto(m):
    HOJAS.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Manto{k}', V(d[0]*.300, 1.790, .018 + d[2]*.245), 'Torso'); HOJAS[f'Manto{k}'] = (45*k, d)
def brujo_vivo(m):
    r = lambda q: q + '_brujo'; E = Quieto(m); sec = []; va = lambda f, *a, **k: viste(m, r('armadura'), f, m, *a, **k)
    for s in (1, -1): va(H.trapecio, s); va(H.hombro_peludo, s); va(H.pelaje_brazo, s, ante=.12); va(RO.brazal_aurora, s)
    def falda_(o, m, *a, **k): S = o(m, *a, **k); sec.append(S); return S
    abajo = ('AbrigoFalda', 'AbrigoCanto', 'RuedoLuz')
    with taller(m, {'Abrigo': T0, **{n: K0_ for n in abajo}}, {(RO.GR, 'falda'): falda_}): viste(m, lambda n, c: r('pantalones') if n in abajo else r('armadura'), RO.abrigo, m, E, {})
    FALDA['malla'] = reja_falda(sec[0]); p = Vuelo(FALDA['malla']); p.poner(FALDA['malla']); FALDA['marcos'] = p.marcos(FHF, CHF)
    for f in FHF[1:]:
        for c in CHF: m.pieza(f'Falda{f}_{c}', FALDA['marcos'][f, c][0], 'Cadera')
    m.blandas.update(Abrigo=pesos_torso, **{n: pesos_falda for n in abajo}, Capa=pesos_manta, Astros=pesos_manta, CuelloPiel=pesos_manto)
    with taller(m, {'Capa': T0, 'Estrellas': (*T0, 'Astros')}): va(RO.capa_estrellas, E, {})
    with taller(m, {'CuelloPiel': T0}): va(RO.cuello_piel, E, {})
    viste(m, r('pantalones'), RO.pantalon_ninja, m, lambda u, k, c, n: mz(RO.E4, RO.E3, RO.sube(n, .5)), .60, .012); viste(m, r('pantalones'), RO.cinto_brujo, m); n_ = [0]
    def fr(o, m, a, *q, **k): nom = 'FrascoABC'[:6] + 'ABC'[n_[0]]; n_[0] += 1; return cuelga(nom)(o, m, a, *q, **k)
    m.en('Cinto'); cua = RO.PC(-46, .860, .092); hu = RO.PC(-84, .860, .092); caja, tubo = m.caja, m.tubo
    def tubo_(P, *a, **k):                                                                                              # el cuaderno y el hueso parten cada uno con su correa
        if m.act != 'Cinto' or n_[0] == 3:
            for nom, x in (('Cuaderno', cua), ('HuesoC', hu)):
                if np.linalg.norm(np.asarray(P[0], float) - x) < 1e-6: m.pieza(nom, x, 'Cadera')
        else: m.en('Cinto')
        return tubo(P, *a, **k)
    def fr2(o, m, a, *q, **k): r_ = fr(o, m, a, *q, **k); m.en('Cinto'); return r_
    m.tubo = tubo_
    with taller(m, manos={(RO, 'frasquito'): fr2}): viste(m, r('pantalones'), RO.colgados_brujo, m)
    del m.tubo
    botas(m, r('zapatos'), RO.bota_fieltro); viste(m, r('casco'), capucha_viva, m); viste(m, r('arma'), patin_vivo, m)
def capucha_viva(m):
    """La punta que se le cae es una cadena de dos huesos, y la estrella le cuelga al final."""
    tubo = m.tubo; punta = [None]
    def tubo_(P, R, *a, **k):
        if k.get('n') == 15: cadena(m, 'Punta', P, 3, 'Casco'); m.pieza('PuntaM', (0, 0, 0), 'Casco'); m.blandas['PuntaM'] = pesos_tira('Punta', 'Casco'); punta[0] = P[-1]; return en_pieza(m, 'PuntaM', lambda m, *a, **k: tubo(*a, **k), P, R, *a, **k)
        if punta[0] is not None and np.linalg.norm(np.asarray(P[0], float) - punta[0]) < 1e-6: m.pieza('AstroC', P[0], 'Punta2'); r = tubo(P, R, *a, **k); m.en('Casco'); return r
        return tubo(P, R, *a, **k)
    m.tubo = tubo_
    with taller(m, manos={(RO, 'cinta'): nudo_, (RO, 'estrella'): lambda o, m, f, u, v, r, *a, **k: en_pieza(m, 'AstroC' if abs(r - .064) < 1e-6 else 'Casco', o, f, u, v, r, *a, **k)}): RO.capucha_bruja(m)
    del m.tubo
def patin_vivo(m):
    """El báculo: la curva mira para donde van los dedos, y el frasco le cuelga como un péndulo."""
    G_, a, f, n = _ejes_arma()
    def fra(o, m, c, k=1.0): m.pieza('Frasco', np.asarray(c, float) + Y*.33, 'Mandoble'); return o(m, c, k)
    with taller(m, {'Baculo': (G_, 'ManoI', 'Mandoble')}, {(RO, 'frasco_aurora'): fra}): RO.patin(m, G_, a, f)

# ------------------------------------------------------------------------------ Berserker
def berserker_vivo(m):
    r = lambda q: q + '_berserker'; E = Quieto(m); va = lambda f, *a, **k: viste(m, r('armadura'), f, m, *a, **k); va(H.pelaje_torso)
    for s in (1, -1): va(H.trapecio, s); va(H.hombro_peludo, s); va(H.pelaje_brazo, s); va(RO.brazal_hierro, s); viste(m, r('zapatos'), RO.grampon, m, s)
    va(RO.hierro_hombro, -1)
    with taller(m, {'Manto': (*T0, 'MantoM'), 'Arnes': T0}): viste(m, r('armadura'), RO.manto_invierno, m, E, {}); viste(m, r('armadura'), RO.arnes, m, E)
    m.blandas.update(MantoM=pesos_manto, Arnes=pesos_torso)
    viste(m, r('pantalones'), RO.pantalon_ninja, m, lambda u, k, c, n: RO.tela_(n, .46)); viste(m, r('pantalones'), RO.parches, m)
    with taller(m, manos={(RO, 'cuerda'): cuelga('CuerdaC', pivote=RO.PC(58, .846, .070) - Y*.050)}): viste(m, r('pantalones'), RO.cinto_berserker, m)
    viste(m, r('pantalones'), RO.faldar, m); viste(m, r('casco'), RO.casco_hierro, m); q = m.piezas['Casco']['caras']; pe = [f for f in q if f[3] == 'Pelo|' + r('casco')]; ids = {id(f) for f in pe}; q[:] = [f for f in q if id(f) not in ids]; m.piezas['NucaP']['caras'] += pe      # la melena de la nuca, con su resorte
    viste(m, r('arma'), hachas_vivas, m)
K_HACHA = 1.55
def hachas_vivas(m):
    """Los dos frenos: el de la derecha se llama Mandoble, como todas las armas; el otro, Hacha2."""
    for l, (G_, a, f, n), nom in (('I', _ejes_arma(), 'Mandoble'), ('D', _ejes_otra(), 'Hacha2')):
        def soga(o, m, P, *q, l=l, nom=nom, **k): m.pieza('Dije' + l, P[0], nom); r = o(m, P, *q, **k); m.en(nom); return r
        with taller(m, {'Hacha' + l: (G_, 'Mano' + l, nom)}, {(RO, 'cuerda'): soga}): RO.hacha(m, G_, a, f, K_HACHA, 'Hacha' + l)

# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    H.materiales(m); RO.materiales_ropa(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.12, .02, .05), (1.0, .20, .34)); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('OroLuz', (.12, .07, .01), (1.0, .52, .045)); W('Aureola', (.12, .10, .04), (1.0, .78, .26), 1.25); W('Agua', (.05, .10, .14), (.24, .62, 1.0), 1.0, .4); W('Nieve', (.60, .64, .70), (.42, .52, .66), .9); W('Escarcha', (.10, .16, .20), (.34, .78, 1.0), 1.05)
    W('Tajo', (.12, .16, .20), (.52, .86, 1.0), 1.1); W('Humo', (.10, .10, .13), (.105, .110, .150), 1.0); W('Humo2', (.12, .12, .15), (.185, .195, .255), 1.0); W('Sombra', (.02, .02, .04), (.030, .034, .070), 1.0)
    m.material('Cristal', (.62, .62, .62), rug=.25)
LUCES_ = ()

def armar(m, clases=CLASES):
    """Todo él con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, orejas, cola y manos."""
    global LUCES_
    for d in (EJES_MANO, EJE_OJO, EJE_COM, TIRAS): d.clear()
    cuerpo(m); cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                           # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try:
        orejas_vivas(m)
        for s in (1, -1): viste(m, 'var_ojos_0', ojo_vivo, m, s); delineado(m, s, 'clasico'); ceja(m, s, H.O.OJOS['clasico']['ceja'])
        pelo_cabeza(m)
    finally: en_cara.__defaults__ = antes
    for s in (1, -1):
        l = 'D' if s > 0 else 'I'; brazo(m, s); pierna(m, s, True); K = TOBILLO*V(s, 1, 1)
        with taller(m): m.pieza('Pie' + l, K, 'Canilla' + l); [(viste(m, r, pata, m, s, l, K), viste(m, r, pelaje_pata, m, s)) for r in ('sin_zapatos', 'zapatos_berserker')]      # con botas no asoman los dedos
        viste(m, 'sin_armadura', trapecio, m, s); viste(m, 'sin_armadura', hombro_peludo, m, s); viste(m, 'sin_armadura', pelaje_brazo, m, s); viste(m, 'sin_pantalones', pelaje_pierna, m, s, True, False); viste(m, 'sin_zapatos', pelaje_pierna, m, s, False, True)
    copete_vivo(m); viste(m, 'sin_armadura', pelaje_torso, m); viste(m, 'sin_pantalones', pelaje_cadera, m); gorguera_viva(m); cola_viva(m); huesos_manta(m)
    gajos_manto(m); r = RO.RAREZA
    with taller(m):                                                                                                     # pedir una pieza que ya existe solo la elige
        for c, f in (('ninja', ninja_vivo), ('brujo', brujo_vivo), ('berserker', berserker_vivo)): RO.pal(r, c); f(m)
    RO.pal(r, 'ninja'); agranda_patas(m)
    import husky_siberiano_adornos as AD; AD.epico(m); AD.legendario(m); AD.efectos(m); GV.EFECTOS = AD.EFECTOS; LUCES_ = GV.LUCES_ = RV.LUCES_ = tuple(sorted({n.split('|')[0] for n, q in m.mats.items() if q['emis'] is not None})); m.extra = dict(estado={n: dict(q) for n, q in _estado().items()}, luces=LUCES_)

def _estado(): return dict(GOLA=GOLA, FALDA=FALDA, MANTA=MANTA, HOJAS=HOJAS, EJE_COM=EJE_COM, EJES_MANO=EJES_MANO, EJE_OJO=EJE_OJO, TIRAS=TIRAS)
def despierta(m):
    """El modelo recién traído del horno: vuelve a llenar las medidas que se anotan al armarlo."""
    global LUCES_
    for n, q in _estado().items(): q.clear(); q.update(m.extra['estado'][n])
    LUCES_ = GV.LUCES_ = RV.LUCES_ = m.extra['luces']; return m
efectos_de = GV.efectos_de
def luz(m, dirs=90): return RV.luz(m, dirs, tinte=(.95, .97, 1.0))

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90, rareza='superior'):
    RO.pal(rareza, 'ninja'); m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import husky_siberiano_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def desviste(m, puesto, clase='ninja', modo=''):
    """Deja solo lo que se vería con esa ropa. puesto: {ranura: rareza}."""
    from bipedo import punta
    m.puntas = {n: punta(m, {n: m.piezas[n]['pivote']}, n) for n in m.orden if m.piezas[n]['caras']}; clase = 'ninja' if clase == 'chaman' else clase; c = '' if clase == 'ninja' else '_' + clase
    va = {'', 'var_ojos_0'} | {('sin_' + r) for r in RANURAS if r not in puesto} | {r + c for r in puesto} | {f'{r}{c}_{q}' for r, q in puesto.items()}
    for q in m.piezas.values(): q['caras'] = [f for f in q['caras'] if ranura_de(f[3]) in va]
    return m

if __name__ == '__main__':
    import husky_siberiano_vivo as G_
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/hs/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G_.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40)), rareza=op.get('rareza', 'superior')); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G_.desviste(m, ro, op.get('clase', 'ninja')).escribir(sal, piel=True, sueltas=G_.efectos_de(m)))
