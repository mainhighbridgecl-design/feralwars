"""El Labrador, corazón de luna, para jugar con él: el boceto de labrador_luna.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos que se levantan, comisuras, colmillos, lengua de tres tramos y otra, la de relamerse, que se asoma por cada lado y se limpia el bigote; el párpado de
             abajo, brillo que crece y ojos cerrados de contento o de sueño
  orejas     caídas, de dos huesos: se levantan solas cuando huele comida
  cola       de nutria, nueve tramos en una sola piel que se dobla sin cortes
  sombrero   la punta quebrada es una cadena de tres huesos y el huesito le cuelga al final
  ropa       la toga es tela de verdad de la cintura para abajo, con las fases de la luna en el ruedo; la capa corta, la misma tela con su luna mordida; los paños del Chamán
             cuelgan de esa misma falda; el libro, la ollita, la calabaza, el saquito y el farol se mecen desde donde están amarrados
  arma       a los dos báculos les cuelgan sus dijes como péndulos; el trabuco se carga a dos manos

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma, con lo del Brujo, que es su clase de siempre. Lo del Chamán y lo del Rastreador va en
«armadura_chaman», «armadura_rastreador»…; «sin_<ranura>» es lo que se ve cuando no la lleva (sin nada puesto no lleva NADA: solo pelo), y «_epico» y «_legendario», los
adornos de esas rarezas (labrador_luna_adornos.py). El que está hoy en el juego (labrador_*.py) no se toca.
Uso: python3 labrador_luna_vivo.py salida.glb [--clase=chaman] [--rareza=epico] [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labrador_luna as MC, labrador_luna_ropa as RO, ojos_perro as OP
from labrador_luna import *
from labrador_luna_copias import GV, RV, G
H = MC

ESCALA = .6765                                                  # del modelo a bloques: de pie mide lo mismo que todos (1,68). En el juego se agranda con su porte: 2,3 bloques
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
CLASES = RV.CLASES = ('brujo', 'chaman', 'rastreador')          # la primera es la de siempre
en_ranura = RV.en_ranura = lambda r, c: r if c == 'brujo' else f'{r}_{c}'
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
EJE_COM, GOLA, FALDA, MANTA = RV.EJE_COM, RV.GOLA, RV.FALDA, RV.MANTA
TIRAS = {}                                                      # las cadenas de tela: nombre -> puntos de las junturas
def crecido(x): return PCA + (np.asarray(x, float) - PCA)*KC    # un punto de la cabeza, del tamaño del dibujo al suyo
def encogido(x): return PCA + (np.asarray(x, float) - PCA)/KC


# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def labio(sg):
    """El borde del labio, de adelante hacia la comisura, y las tres puntas de la comisura."""
    k_ = GESTO.get('sonrisa', 1.0)*(1.0 if sg > 0 else .60); P = [h_(0, -.158, .578)]
    for z, x, y, a, b, c in [q_ for q_ in H.BELFO[::-1] if q_[0] > .15]: t = math.radians(np.interp(z, (.20, .28, .36, .44, .54), (mz(-48, 2, k_), mz(-56, -24, k_), mz(-64, -48, k_), -68, -80))); P.append(h_(sg*(x + (a + .002)*math.cos(t)), y + .046*k_*max(0, (.30 - z)/.18) + (c + .002)*math.sin(t), z))
    f = P[-1]; return P, [f] + [f + V(sg*x, y*k_ + (1 - k_)*-.004, z) for x, y, z in ((.012, .028, -.022), (.014, .052, -.040), (.004, .074, -.054))]
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'], GESTO['sonrisa'], GESTO['labio'] = 'abierta', .80, (-.78, .10)                         # por dentro se pinta siempre: cerrada no se ve
    era = H.belfo, H.boca; H.belfo, H.boca = lambda *a: None, lambda *a: None
    try: cabeza(m)
    finally: H.belfo, H.boca = era
    m.en('Cabeza'); bola(m, h_(0, -.160, .130), (.150, .090, .105), BOCA, 'Piel', n=12, jit=.03); en, tubo = m.en, m.tubo; los = c_('#fff8ea')[0]
    di = lambda p, d, L, r: m.loft([np.array([p + uni(d)*L*t + (marco(d, Z)[0]*math.cos(a) + marco(d, Z)[1]*math.sin(a)*.85)*r*w for a in (2*math.pi*(k + .5)/7 for k in range(7))]) for t, w in ((-.15, .95), (.10, 1.0), (.50, .78), (.82, .36), (1, .04))], los, 'Piel', jit=.02, jit_p=.01)
    for sg, l in LADOS:                                                                                                 # el belfo de cada lado: se levanta para gruñir y para sonreír
        m.pieza('Hocico' + l, h_(sg*.140, -.070, .310), 'Cabeza'); m.pieza('Bigotes' + l, h_(sg*.165, -.140, .400), 'Hocico' + l); peg = m.pegar
        m.en = lambda n, l=l: en('Hocico' + l if n == 'Cabeza' else n); m.pegar = lambda P, *a, l=l, **k: peg(['Hocico' + l], *a, **k); m.tubo = lambda *a, l=l, **k: en_pieza(m, 'Bigotes' + l, lambda m, *a, **k: tubo(*a, **k), *a, **k)
        try: belfo(m, sg)
        finally: del m.en, m.pegar, m.tubo
        P, Q = labio(sg); m.en('Hocico' + l); m.tubo(P, [.0078, .0080, .0088, .0094, .0098, .0100, .0098, .0092, .0090][-len(P):], U2, 'Piel', n=6, jit=.02)      # el borde oscuro del labio
        m.pieza('Comisura' + l, Q[0], 'Hocico' + l); EJE_COM[l] = uni(V(sg*.94, .06, .30)); m.tubo(Q, [.0092, .0084, .0070, .0034], U2, 'Piel', n=6, jit=.02)
        m.pieza('Colmillo' + l, h_(sg*.082, -.192, .488), 'Cabeza'); di(h_(sg*.082, -.196, .488), V(sg*.06, -1, .06), .054, .0200); m.en('Cabeza'); [di(h_(sg*x, -.188, z), V(0, -1, 0), .030, .0180) for x, z in ((.118, .420), (.134, .352), (.146, .285))]
    m.pieza('Dientes', h_(0, -.180, .520), 'Cabeza'); [di(h_(sg*x, -.184, z), V(0, -1, .05), .023, .0135) for sg in (1, -1) for x, z in ((.016, .522), (.045, .515))]
    m.pieza('Mandibula', h_(0, -.150, .090), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.5, fase=.5) for z, y, a, b, c in ((.030, -.222, .190, .034, .066), (.120, -.232, .182, .034, .070), (.225, -.236, .162, .034, .066), (.330, -.236, .138, .034, .058), (.420, -.230, .110, .034, .050), (.482, -.222, .080, .030, .040), (.512, -.216, .046, .020, .026))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(C3, C1, min(1, max(0, .36 + .3*u - .2*n[1]))), jit=.02)
    bor = [(.176, -.204, .080), (.170, -.202, .185), (.148, -.204, .300), (.122, -.204, .392), (.090, -.200, .464), (.044, -.196, .504)]; bor = bor + [(0, -.194, .513)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0120]*len(bor), U1, 'Piel', n=6, jit=.03)
    m.pieza('DientesB', h_(0, -.204, .456), 'Mandibula')
    for sg in (1, -1): di(h_(sg*.066, -.204, .456), V(sg*.10, 1, .06), .042, .0185); [di(h_(sg*x, -.204, z), V(0, 1, .04), .018, .0120) for x, z in ((.016, .490), (.042, .480))]
    lengua_viva(m); gruñido(m)
    for sg, l in LADOS: relamida(m, sg, l)

LEN = [(0, V(0, -.213, .060)), (.22, V(0, -.196, .165)), (.45, V(0, -.188, .275)), (.66, V(0, -.188, .372)), (.85, V(0, -.194, .440)), (1, V(0, -.201, .478))]
def lengua_viva(m):
    """Ancha y larga, en tres tramos: adentro está escondida; cuando jadea sale, dobla sobre el labio y le cuelga."""
    an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.062, .088, .096, .098, .076, .026))); g = lambda t: .022*(1 - .30*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .50), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))):
        pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .20 + .95*(a + (b - a)*u) + (.10 if k in (0, 1, 4, 5) else -.12))) if k < 6 else LENGUA2, 'Piel', jit=.025)
def relamida(m, sg, l):
    """La lengua que se le escapa por la comisura y sube a limpiarse el bigote: la misma del boceto, una por lado, escondida hasta que la pide."""
    n = len(m.piezas['Mandibula']['caras']); esc = type(m).pieza.__get__(m); m.pieza = lambda nom, pv, pa=None, *a, **k: esc('Relame' + l, V(pv[0]*sg, pv[1], pv[2]), 'Cabeza', .002)
    try: relame(m, 1.0)
    finally: del m.pieza
    if sg < 0:
        for f in m.piezas['Relame' + l]['caras']: f[0] = (f[0]*np.array([-1, 1, 1]))[::-1].astype(f[0].dtype); f[1] = np.asarray(f[1]*np.array([-1, 1, 1]), f[1].dtype)
def gruñido(m):
    """Las arrugas del hocico: solo cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .010, .400), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.450, .396, .342)): m.trazo([q for q in m.pegar(['Cabeza'], [h_(sg*x, .5, z - .09*t) for x, t in ((.030, 0), (.062, .20), (.096, .60), (.122, 1.0))], [V(0, -1, 0)]*4) if q], .0095 - .001*j, .010, D5, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

# ------------------------------------------------------------------------------ ojos: Botón clásico, de fábrica; los otros cinco los suma ojos_al_juego.py
R_OJO = .120; SRGB = lambda c: tuple(float(x*12.92 if x <= .0031308 else 1.055*x**(1/2.4) - .055) for x in c); LIN = lambda x: np.where(np.asarray(x, float) <= .04045, np.asarray(x, float)/12.92, ((np.asarray(x, float) + .055)/1.055)**2.4)
PELO_BOTON = (mz(D2, C1, .25), D2, D3, D4, C1)
REFLEJO = ((-13, 17, .0152, SRGB((.110, .046, .012)), 'Fijo'), (-17, 11.5, .0166, SRGB((.460, .215, .055)), 'Fijo'))    # la miel del fondo
RB_ = dict(clasico=.116, sol=.116, grande=.124)
def lo_suyo(nombre, sg=1):
    """Lo que este ojo lleva distinto en él (ojos_perro.talla)."""
    return dict(Rb=RB_[nombre], reflejo=REFLEJO) if nombre in RB_ else {}
_Q = OP.PERROS['clasico']; HW, D_OJO = _Q['hb']*RB_['clasico']/R_OJO, _Q['Db']*RB_['clasico']/R_OJO
def ojo_vivo(m, sg):
    """Con lo que hace falta para actuar: el brillo grande es una pieza aparte (crece de noche y cuando ve comida, se achica del susto), el párpado de abajo y los ojos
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
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .16 else mz(D3, D2, .6), jit=.04); k = hw/37*1.12
    for nom, contento in (('Feliz', True), ('Sueno', False)):                                                           # la línea va gorda: es lo único que queda del ojo
        m.pieza(nom + l, c, 'Cabeza', .002); R2_ = R + .0385; tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(D3, D1, min(1, max(0, uu*1.5 - .50))), jit=.04)
        L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0095) for x, y in L], [.0085, .0145, .0190, .0205, .0190, .0145, .0085], U2, 'Pelo', n=6, jit=0)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
OREJA_A = [(0, V(.232, .176, -.080)), (.12, V(.316, .202, -.040)), (.28, V(.384, .150, .004)), (.50, V(.414, .030, .030)), (.72, V(.410, -.098, .046)), (.90, V(.388, -.190, .058)), (1, V(.370, -.236, .064))]      # la línea del medio, caída
PUNTA_O = {l: crecido(h_(*(OREJA_A[-1][1]*V(sg, 1, 1)))) for sg, l in LADOS}
def orejas_vivas(m):
    """La oreja del boceto, doblada entre dos huesos: la base y la mitad que cuelga. Va una vez suelta y otra agachada bajo el ala del sombrero, que si no la atraviesa."""
    for sg, l in LADOS:
        ce = np.array([h_(*(curva(OREJA_A, t)*V(sg, 1, 1))) for t in np.linspace(0, 1, 61)]); m.pieza('Oreja' + l, ce[5].copy(), 'Cabeza'); m.pieza('OrejaP' + l, ce[22], 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l)
        with taller(m, {}, {}):
            esc = m.pieza; m.pieza = lambda n, *a, esc=esc, l=l, **k: esc('OrejaM' + l if n == 'Oreja' + l else n, *a, **k)
            try: [viste(m, r, oreja, m, sg) for r in ('sin_casco', 'casco_chaman', 'casco_rastreador', 'casco')]
            finally: m.pieza = esc
        def pesos(X_, ce=ce, l=l): t = np.linalg.norm(X_[:, None] - ce[None], axis=2).argmin(1)/60; k = suaves((t - .20)/.34); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos
    m.orejas = lambda l: [f for f in m.piezas['OrejaM' + l]['caras'] if ranura_de(f[3]) == 'casco']
def pelo_cabeza(m):
    """El pelo corto de la cara, peinado hacia atrás, y los cachetes colorados."""
    pelusa(m)
    for sg, l in LADOS:
        m.pieza('Rubor' + l, en_cara(m, sg*46, -12)[0], 'Cabeza', .002)
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(46 + da) + sg*dx, -12 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0130, .012, rgb('#ff8a80'), 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))
def copete_vivo(m):
    """Arriba, liso y pegado, cuando no lleva nada en la cabeza; la nuca, siempre."""
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); m.pieza('NucaP', h_(0, .150, -.230), 'Cabeza')
    def on(o, m, p, *a, **k): d = np.asarray(p, float) - HC - V(0, .02, -.02); return en_pieza(m, 'Copete' if math.degrees(math.atan2(d[1], d[2])) % 360 < 137 else 'NucaP', o, p, *a, **k)
    with taller(m, manos={(H, 'onda'): on}): viste(m, lambda n, c: 'sin_casco' if n == 'Copete' else None, copete, m)

# ------------------------------------------------------------------------------ el cuello de toro
CORTA = {'sin_armadura': 1.0, 'armadura': MELENA['brujo'], 'armadura_chaman': MELENA['chaman'], 'armadura_rastreador': MELENA['rastreador']}
def _gajo(p): return f"{'Gola' if p[1] < 1.785 else 'Gorja'}{int(round(math.degrees(math.atan2(p[0], p[2] - .03))/45)) % 8}"
def gorguera_viva(m):
    """El collar de pelo. Cada gajo es un hueso con su resorte; lo que cambia con la ropa va una vez por ranura."""
    GOLA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.330, 1.735, .010 + d[2]*.235), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.235, 1.900, .050 + d[2]*.190), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    with taller(m, {'Gorguera': ((0, 0, 0), 'Torso')}, {(H, 'onda'): lambda o, m, p, *a, **k: en_pieza(m, _gajo(p), o, p, *a, **k)}): [viste(m, r, gorguera, m, Quieto(m), V(0, 0, 0), r != 'sin_armadura', c) for r, c in CORTA.items()]

# ------------------------------------------------------------------------------ la cola de nutria
N_COLA = 9; R_COLA = lambda u: float(np.interp(u, (0, .10, .30, .60, .85, .95, 1), (.128, .134, .126, .100, .068, .046, .018)))
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """Gruesa en la raíz, redonda y sin flecos, en una sola piel: cada punto se reparte entre los dos tramos que tiene más cerca."""
    TIRAS['Cola'] = JUNTAS; pa = 'Cadera'
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    with taller(m, {'Cola': ((0, 0, 0), 'Cadera', 'ColaM')}): cola(m, COLA)
    m.blandas['ColaM'] = pesos_tira('Cola', 'Cadera', .12)
_capsula_el = RV._capsula_el
def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con lo gordo de la cola sumado: la espalda con lo que lleve, las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .100
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [_capsula_el(A, B, .205 + g), _capsula_el(B, C, .140 + g), _capsula_el(C, C + W['Pie' + l] @ V(0, -.11, .16), .130 + g)]
    en = lambda x: pos['Torso'] + W['Torso'] @ (np.asarray(x, float) - P['Torso']); Q += [(en((0, 1.55, 0)), W['Torso'], np.array([.440 + g, .40 + g, .360 + g])), (en((0, 1.25, 0)), W['Torso'], np.array([.330 + g, .26 + g, .250 + g]))]; return Q
SUELO_COLA = [.15, .17, .18, .18, .17, .16, .14, .12, .09]

# ------------------------------------------------------------------------------ las telas
pesos_falda, reja_falda = RV.pesos_falda, RV.reja_falda
def pesos_torso(X_): w = suaves((X_[:, 1] - (RO.CINTURA[0] - .06))/.22); return ['Cadera', 'Torso'], np.stack([1 - w, w], 1)      # entre la cadera y el torso, igual que RO.torso_en
RV.pesos_torso = pesos_torso
FF, CF, FHF, CHF, FM, CM, FHM, CHM = RV.FF, RV.CF, RV.FHF, RV.CHF, RV.FM, RV.CM, RV.FHM, RV.CHM
plano_manta, agarre_manta, brazos_manta = RV.plano_manta, RV.agarre_manta, RV.brazos_manta
def pesos_cuello(X_):
    """Lo que rodea el cuello: abajo va con el pecho y arriba acompaña a medias."""
    k = suaves((X_[:, 1] - 1.74)/.18)*.55; return ['Torso', 'Cuello'], np.stack([1 - k, k], 1)
def pesos_bota(l):
    def f(X_): k = suaves((X_[:, 2] - .098)/.091); return ['Pie' + l, 'Garra' + l], np.stack([1 - k, k], 1)
    return f
def pesos_tira(nom, madre, ancho=None):
    """Lo que se dobla a lo largo de una cadena: cada punto, entre los dos huesos que tiene más cerca."""
    def f(X_):
        J = np.array(TIRAS[nom]); n = len(J) - 1; best = np.full(len(X_), 1e9); s_ = np.zeros(len(X_))
        for i in range(n): d = J[i + 1] - J[i]; t = np.clip((X_ - J[i]) @ d/float(d @ d), 0, 1); e = np.linalg.norm(X_ - J[i] - t[:, None]*d, axis=1); q = e < best; best[q] = e[q]; s_[q] = (i + t)[q]
        k = s_ - .5; w = np.zeros((len(X_), n + 1)); i = np.clip(np.floor(k).astype(int), -1, n - 1); a = np.clip(k - i, 0, 1); a = np.where(i >= n - 1, 0, a); r = np.arange(len(X_)); w[r, i + 1] += 1 - a; w[r, np.minimum(n, i + 2)] += a; return [madre] + [f'{nom}{j}' for j in range(n)], w
    return f
def cadena(m, nom, P, n, madre):
    """Los n huesos de una cinta que sigue los puntos P, repartidos parejo."""
    P = np.array(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); J = [np.array([np.interp(s[-1]*i/n, s, P[:, k]) for k in range(3)]) for i in range(n + 1)]; TIRAS[nom] = J; pa = madre
    for i in range(n): pa = m.pieza(f'{nom}{i}', J[i], pa)
def choques_falda(P, W, pos):
    from pano import capsula, elipsoide
    Q = [elipsoide(pos['Cadera'] + W['Cadera'] @ (V(0, 1.000, -.014) - P['Cadera']), W['Cadera'], (.372, .190, .325))]
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [capsula(A, B, .268, .215), capsula(B, C, .215, .188), capsula(C, C + W['Pie' + l] @ V(0, -.09, .22), .175, .150)]
    return Q
# la capa: la misma superficie que dibuja el boceto (GR.lona), y de ahí los puntos que se simulan
CAPA = dict(y0=1.800, y1=1.175, w0=46, w1=56, sale=(.070, .215))
def espalda(x, t):
    """La espalda por donde cae la capa: x de -1 a 1 (de su izquierda a su derecha), t de 0 a 1 hacia abajo."""
    q = CAPA; f = RO.torso_en(Quieto(None)); g = 180 - x*mz(q['w0'], q['w1'], t); y = q['y0'] - (q['y0'] - q['y1'])*t; b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); ho = .055*math.exp(-((abs(x) - .92)/.30)**2)*math.exp(-((t - .10)/.22)**2); return b + n*(mz(*q['sale'], max(0.0, t)**1.2) + ho)
RV.espalda = espalda; huesos_manta = RV.huesos_manta
_RED = {}
def pesos_manta(X_):
    """De qué lugar de la capa es cada punto (x, t), y de ahí, entre los cuatro huesos que tiene alrededor."""
    if not _RED: from scipy.spatial import cKDTree; U = [(x, t) for t in np.linspace(0, 1, 41) for x in np.linspace(-1, 1, 61)]; _RED.update(u=np.array(U), k=cKDTree(np.array([espalda(*u) for u in U])))
    X_ = np.asarray(X_, float); u = _RED['u'][_RED['k'].query(X_)[1]]; co = (u[:, 0] + 1)/2*(CM - 1); fi = u[:, 1]*(FM - 1); fh, chh = np.array(FHM, float), np.array(CHM, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(chh, co, 'right') - 1, 0, len(chh) - 2); K = len(CHM); N = ['Torso'] + [f'Manta{a}_{c}' for a in FHM[1:] for c in CHM]; w = np.zeros((len(X_), len(N)))
    a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - chh[j])/(chh[j + 1] - chh[j]), 0, 1); n = np.arange(len(X_)); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
    for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, c)), q)
    return N, w
def choques_manta(P, W, pos):
    from pano import elipsoide, capsula
    en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); b = lambda n, x, r: elipsoide(en(n, x), W[n], r)
    Q = [b('Torso', V(0, 1.630, .010), (.470, .33, .350)), b('Torso', V(0, 1.300, .000), (.345, .28, .285)), b('Cadera', V(0, 1.020, -.014), (.385, .22, .345))]
    for l, sg in LADOS_: Q.append(elipsoide(pos['Brazo' + l], W['Torso'], (.220, .215, .220))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .250, .205))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: x = [pos[f'Cola{i}'] for i in range(N_COLA)]; x.append(x[-1] + W['Cola8'] @ (JUNTAS[9] - JUNTAS[8])); Q += [capsula(x[i], x[i + 1], R_COLA(i/9) + .045, R_COLA((i + 1)/9) + .045) for i in range(N_COLA)]
    return Q
LADOS_ = (('D', 1), ('I', -1))
T0, K0_ = ((0, 0, 0), 'Torso'), ((0, 0, 0), 'Cadera')
def _ejes_arma(): d, n, s = EJES_MANO['I']; G_ = AGARRE(MUNECA*V(-1, 1, 1), d, n); return G_, uni(s), uni(d), uni(np.cross(uni(s), uni(d)))
RV._ejes_arma = _ejes_arma
def botas(m, r, f, *a):
    """La bota se dobla en los dedos: va entre el pie y la garra."""
    for sg, l in LADOS:
        if 'Bota' + l not in m.piezas: m.pieza('Bota' + l, (0, 0, 0), 'Pie' + l); m.blandas['Bota' + l] = pesos_bota(l)
    with desvia(m, {'PieD': 'BotaD', 'PieI': 'BotaI'}): viste(m, r, f, m, *a)
def colgado(m, r, nom, f, g, y, k, esc, sube=0.0, lejos=0.0):
    """Algo que se mece desde el cinto: f(m, a, hacia afuera, a lo ancho, tamaño)."""
    a, d, s = RO.en_cinto(g, y, k); a = a + d*lejos; m.pieza(nom, a, 'Cadera'); viste(m, r, f, m, a, uni(d + Y*sube), s, esc)

# ------------------------------------------------------------------------------ Brujo
K_BASTON, ABAJO = 1.06, 1.150                                   # el báculo: del agarre a la punta de abajo. Plantado, llega justo al suelo
CANO = .590                                                     # de la empuñadura del trabuco a donde lo toma cuando lo usa de bastón: así la culata llega justo al suelo
def brujo_vivo(m):
    E = Quieto(m); sec = []; va = lambda f, *a, **k: viste(m, 'armadura', f, m, *a, **k); va(H.pectorales); va(H.pelaje_torso, lambda y: RO.AB_BRUJO(y) + 6)
    for s in (1, -1): va(H.trapecio, s); va(H.hombro_peludo, s); va(H.pelaje_brazo, s, ante=.20); va(RO.brazal_brujo, s)
    def falda_(o, m, *a, **k): S = o(m, *a, **k); sec.append(S); return S
    abajo = ('Faldon', 'RuedoLuna')
    with taller(m, {'Toga': T0, 'Solapas': T0, **{n: K0_ for n in abajo}}, {(RO.GR, 'falda'): falda_}): viste(m, lambda n, c: 'pantalones' if n in abajo else 'armadura', RO.toga, m, E, {})
    m.sec = sec[0]; FALDA['malla'] = reja_falda(sec[0]); p = Vuelo(FALDA['malla']); p.poner(FALDA['malla']); FALDA['marcos'] = p.marcos(FHF, CHF)
    for f in FHF[1:]:
        for c in CHF: m.pieza(f'Falda{f}_{c}', FALDA['marcos'][f, c][0], 'Cadera')
    with taller(m, {'Capa': T0, 'LunaCapa': T0, 'Esclavina': T0}): va(RO.capa, E, {}); va(RO.esclavina, E, {})
    m.blandas.update(Toga=pesos_torso, Solapas=pesos_torso, **{n: pesos_falda for n in abajo}, Capa=pesos_manta, LunaCapa=pesos_manta, Esclavina=pesos_cuello)
    viste(m, 'pantalones', RO.pantalon, m, lambda u, k, c, n: mz(RO.P2, mz(RO.P1, RO.P0, .5), RO.sube(n, .45, .5, .25)) if k % 4 < 2 else RO.tela_(n, .40)); viste(m, 'pantalones', RO.cinturon, m, 1.150, .090)
    colgado(m, 'pantalones', 'Libro', RO.libro, -52, 1.140, .088, 1.16, .06, .034); colgado(m, 'pantalones', 'Ollita', RO.ollita, 66, 1.140, .088, 1.18, 0, .030); botas(m, 'zapatos', RO.botas_brujo)
    def cono(P): cadena(m, 'Punta', P, 3, 'Casco'); m.pieza('ConoM', (0, 0, 0), 'Casco'); m.blandas['ConoM'] = pesos_tira('Punta', 'Casco')
    m.partes = dict(cono=cono, casco=lambda: m.en('Casco'), colgante=lambda p: m.pieza('HuesoC', p, 'Punta2')); viste(m, 'casco', RO.sombrero, m); m.partes = None; viste(m, 'arma', baston_vivo, m, RO.baculo_luna)
def baston_vivo(m, f):
    """Se llama Mandoble, como el arma del Maine Coon: las herramientas y el juego la buscan con ese nombre. La luna mira para donde van los dedos."""
    G_, a, d, n = _ejes_arma(); m.partes = dict(arma=lambda: m.en('Mandoble'), **{'dije' + l: (lambda p, l=l: m.pieza(('DijeC' if f is RO.raiz else 'Dije') + l, p, 'Mandoble')) for l in 'DI'})
    with taller(m, {'Baculo': (G_, 'ManoI', 'Mandoble')}): f(m, G_, a, d, K_BASTON, ABAJO)
    m.partes = None

# ------------------------------------------------------------------------------ Chamán
def chaman_vivo(m):
    r = lambda q: q + '_chaman'; E = Quieto(m); va = lambda f, *a, **k: viste(m, r('armadura'), f, m, *a, **k); va(H.pectorales); va(H.pelaje_torso)
    for s in (1, -1): va(H.trapecio, s); va(H.hombro_peludo, s); va(H.pelaje_brazo, s, ante=.30); viste(m, lambda n, c: r('zapatos') if n.startswith('Canilla') else r('armadura'), RO.brazos_chaman, m, s); viste(m, r('pantalones'), H.pelaje_pierna, m, s, True, False); viste(m, r('zapatos'), H.pelaje_pierna, m, s, False, True)
    with taller(m, {'Panos': K0_}, {(RO.GR, 'falda'): lambda o, m, *a, **k: (m.pieza('Panos', (0, 0, 0)), m.sec)[1]}): viste(m, r('pantalones'), RO.taparrabo, m, E, {})      # cuelgan de la misma falda que la toga del Brujo
    with taller(m, {'Correa': T0, 'Collar': T0, 'Tambor': (V(0, 1.700, -.350), 'Torso')}): va(RO.tambor, E); va(RO.correa, E, [(-150, 1.72), (-100, 1.79), (-50, 1.74), (-20, 1.58), (16, 1.42), (56, 1.28), (100, 1.24), (150, 1.30)], .034, .050); va(RO.collar_chaman, E)
    m.blandas.update(Panos=pesos_falda, Correa=pesos_torso, Collar=pesos_torso); viste(m, r('pantalones'), RO.calzon, m, lambda u, k, c, n: mz(RO.P2, RO.P0, RO.sube(n, .5, .5, .2)))
    def cinto(m): RO.cinturon(m, 1.150, .064, .052, False, lambda u, k, c, n: RO.TEJIDO((1, 4, 0, 4, 2, 4)[k % 6], n)); c = RO.PC(0, 1.150, .078); disco(m, c, Z, .086, .020, RO.M2, 'Cuero', n=18, col_canto=RO.M1); m.gema(c + Z*.016, Z, .058, .030, mz(RO.S1, RO.S0, .4), 'Piedra', n=8)
    viste(m, r('pantalones'), cinto, m); colgado(m, r('pantalones'), 'Calabacin', RO.calabacin, -64, 1.135, .078, 1.15, 0, .022); colgado(m, r('pantalones'), 'Saquito', RO.saquito, 62, 1.140, .078, 1.15, 0, .022)
    m.partes = dict(plumas=lambda p: m.pieza('Plumas', p, 'Casco')); viste(m, r('casco'), RO.mascara, m); m.partes = None; viste(m, r('arma'), baston_vivo, m, RO.raiz)

# ------------------------------------------------------------------------------ Rastreador
MIRA_E = RV.MIRA_E                                              # hacia dónde queda la mira en la mano: (en contra de los dedos, hacia el dorso)
def _mira_e(): G_, a, f, n = _ejes_arma(); return uni(f*MIRA_E[0] + n*MIRA_E[1])
RV._mira_e = _mira_e
K_TRABUCO = 1.12
def rastreador_vivo(m):
    r = lambda q: q + '_rastreador'; E = Quieto(m); va = lambda f, *a, **k: viste(m, r('armadura'), f, m, *a, **k); G_, a, f, n = _ejes_arma()
    for s in (1, -1): va(H.pelaje_brazo, s, ante=.36); va(RO.mangas, s)
    with taller(m, {'Camisa': T0, 'Chaleco': T0, 'Bolsillos': T0, 'Panuelo': T0, 'Hueso': (V(0, 1.700, -.340), 'Torso')}): va(RO.camisa, E); va(RO.chaleco, E); va(RO.panuelo, E); va(RO.hueso_gigante, E)
    m.pieza('PanueloP', V(0, 1.690, .330), 'Torso'); m.pieza('PanueloN', V(0, 1.770, -.330), 'Torso')
    def pp(X_): a = suaves((1.690 - X_[:, 1])/.20)*(X_[:, 2] > 0); b = suaves((1.765 - X_[:, 1])/.10)*(X_[:, 2] < -.20); c = suaves((X_[:, 1] - 1.74)/.18)*.55*(1 - a)*(1 - b); return ['Torso', 'PanueloP', 'PanueloN', 'Cuello'], np.stack([1 - a - b - c, a, b, c], 1)
    m.blandas.update(Camisa=pesos_torso, Chaleco=pesos_torso, Bolsillos=pesos_torso, Panuelo=pp)
    viste(m, r('pantalones'), RO.pantalon, m, lambda u, k, c, n: mz(RO.P2, RO.P0, RO.sube(n, .44, .5, .25))); viste(m, r('pantalones'), RO.cinturon, m, 1.150, .074); viste(m, r('pantalones'), RO.cartuchera, m)
    colgado(m, r('pantalones'), 'Farol', RO.farol, 62, 1.140, .092, 1.25, 0, .022); colgado(m, r('pantalones'), 'SaquitoR', RO.saquito, -62, 1.140, .092, 1.15, 0, .022); botas(m, r('zapatos'), RO.botas_rastro); viste(m, r('casco'), RO.gorra, m)
    with taller(m, {'Trabuco': (G_, 'ManoI', 'Escopeta'), 'Rifle': (G_, 'ManoI', 'Escopeta')}): viste(m, r('arma'), RO.trabuco, m, G_, a, _mira_e(), K_TRABUCO); viste(m, r('arma') + '_rifle', RO.rifle, m, G_, a, _mira_e(), K_RIFLE)
    for l, sg in (('D', 1), ('I', -1)):
        g = AGARRE(MUNECA*V(sg, 1, 1), *EJES_MANO[l][:2]); m.pieza('Pistola' + l, g, 'Mano' + l)
        with taller(m, {'Pistola': (g, 'Mano' + l, 'Pistola' + l)}): viste(m, r('arma') + '_pistolas', RO.pistola, m, g, *ejes_pistola(l), lado=sg, k=K_PISTOLA)
        m.en('Muslo' + l); viste(m, r('arma') + '_pistolas', RO.funda, m, *FUNDA[l], sg)
ARMAS_R = ('', '_pistolas', '_rifle')                           # las tres armas del Rastreador: el trabuco, las bizcocheras y el largo
K_RIFLE, K_PISTOLA = 1.06, 1.22
FUNDA = {l: (V(sg*.500, .855, -.030), uni(V(-sg*.030, -1, -.03))) for l, sg in (('D', 1), ('I', -1))}                     # la funda de cada pistola en el muslo: dónde queda el puño y hacia dónde apunta
def ejes_pistola(l):
    """El cañón sale hacia donde van los dedos y un poco hacia el pulgar; la mira, para el lado del pulgar."""
    d, n, s = EJES_MANO[l]; u = uni(uni(d) + uni(s)*.12); return u, uni(uni(s) - u*np.dot(uni(s), u))

# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    H.materiales(m); RO.materiales_ropa(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.12, .02, .03), (1.0, .16, .20)); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('OroLuz', (.12, .07, .01), (1.0, .52, .045)); W('Aureola', (.12, .10, .04), (1.0, .78, .26), 1.25); W('Agua', (.05, .10, .14), (.24, .62, 1.0), 1.0, .4); W('Eclipse', (.14, .03, .05), (1.0, .17, .10), 1.0); W('Noche', (.02, .015, .05), (.055, .025, .150), 1.0)
    m.material('Cristal', (.62, .62, .62), rug=.25)
LUCES_ = ()
def crece_cabeza(m):
    """Lo mismo que agranda_cabeza, sin olvidar lo que se dobla entre huesos: esas telas preguntan por el dibujo, así que se les da el punto en su medida de antes."""
    de = {'Cabeza'}
    for n in m.orden:
        if m.piezas[n]['padre'] in de: de.add(n)
    agranda_cabeza(m)
    for n in de & set(m.blandas): f = m.blandas[n]; m.blandas[n] = lambda X_, f=f: f(encogido(X_))
    TIRAS['PuntaJ'] = [crecido(q) for q in TIRAS['Punta']]

def armar(m, clases=CLASES):
    """Todo él con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, orejas, cola y manos."""
    global LUCES_
    for d in (EJES_MANO, EJE_OJO, EJE_COM, TIRAS): d.clear()
    cuerpo(m); cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                           # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try:
        orejas_vivas(m)
        for s in (1, -1): viste(m, 'var_ojos_0', ojo_vivo, m, s); ceja(m, s, H.O.OJOS['clasico']['ceja'])
        pelo_cabeza(m)
    finally: en_cara.__defaults__ = antes
    for s in (1, -1):
        l = 'D' if s > 0 else 'I'; brazo(m, s); pierna(m, s, True); K = TOBILLO*V(s, 1, 1)
        with taller(m): m.pieza('Pie' + l, K, 'Canilla' + l); [(viste(m, r, pata, m, s, l, K), viste(m, r, pelaje_pata, m, s)) for r in ('sin_zapatos', 'zapatos_chaman')]      # con botas no asoman los dedos
        viste(m, 'sin_armadura', trapecio, m, s); viste(m, 'sin_armadura', hombro_peludo, m, s); viste(m, 'sin_armadura', pelaje_brazo, m, s); viste(m, 'sin_pantalones', pelaje_pierna, m, s, True, False); viste(m, 'sin_zapatos', pelaje_pierna, m, s, False, True)
    copete_vivo(m); viste(m, 'sin_armadura', pectorales, m); viste(m, 'sin_armadura', pelaje_torso, m); viste(m, 'sin_pantalones', pelaje_cadera, m); gorguera_viva(m); cola_viva(m); _RED.clear(); huesos_manta(m); r = RO.RAREZA
    with taller(m):                                                                                                     # pedir una pieza que ya existe solo la elige
        for c, f in (('brujo', brujo_vivo), ('chaman', chaman_vivo), ('rastreador', rastreador_vivo)): RO.pal(r, c); f(m)
    RO.pal(r, 'brujo'); import labrador_luna_adornos as AD; AD.epico(m); AD.legendario(m); crece_cabeza(m); AD.halo(m); AD.efectos(m); GV.EFECTOS = AD.EFECTOS
    LUCES_ = GV.LUCES_ = RV.LUCES_ = tuple(sorted({n.split('|')[0] for n, q in m.mats.items() if q['emis'] is not None and n.split('|')[0] not in ('Queso', 'Piedra', 'Sombra')})); m.extra = dict(estado={n: dict(q) for n, q in _estado().items()}, luces=LUCES_)

def _estado(): return dict(GOLA=GOLA, FALDA=FALDA, MANTA=MANTA, EJE_COM=EJE_COM, EJES_MANO=EJES_MANO, EJE_OJO=EJE_OJO, TIRAS=TIRAS)
def despierta(m):
    """El modelo recién traído del horno: vuelve a llenar las medidas que se anotan al armarlo."""
    global LUCES_
    for n, q in _estado().items(): q.clear(); q.update(m.extra['estado'][n])
    LUCES_ = GV.LUCES_ = RV.LUCES_ = m.extra['luces']; _RED.clear(); return m
efectos_de = GV.efectos_de
def luz(m, dirs=90):
    """La sombra de los rincones. El pelo corto no se ensucia: entre pelito y pelito la sombra no pasa de cierto punto."""
    an = [(f, np.array(f[2], float)) for n in m.orden for f in m.piezas[n]['caras'] if f[3].split('|')[0] == 'Pelo']; RV.luz(m, dirs, tinte=(.98, .95, .96))
    for f, c0 in an: k_ = float(np.sum(f[2])/max(1e-6, np.sum(c0))); f[2] = np.asarray(f[2]*(PISO/k_), float) if k_ < PISO else f[2]

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90, rareza='superior'):
    RO.pal(rareza, 'brujo'); m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import labrador_luna_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def desviste(m, puesto, clase='brujo', modo=''):
    """Deja solo lo que se vería con esa ropa. puesto: {ranura: rareza}."""
    from bipedo import punta
    m.puntas = {n: punta(m, {n: m.piezas[n]['pivote']}, n) for n in m.orden if m.piezas[n]['caras']}; c = '' if clase == 'brujo' else '_' + clase
    va = {'', 'var_ojos_0'} | {('sin_' + r) for r in RANURAS if r not in puesto} | {r + c for r in puesto} | {f'{r}{c}_{q}' for r, q in puesto.items()}
    if modo and 'arma' in puesto: va = {q for q in va if not q.startswith('arma_rastreador')} | {'arma_rastreador' + modo, f"arma_rastreador{modo}_{puesto['arma']}"}
    for q in m.piezas.values(): q['caras'] = [f for f in q['caras'] if ranura_de(f[3]) in va]
    return m

if __name__ == '__main__':
    import labrador_luna_vivo as G_
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/lab/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G_.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40)), rareza=op.get('rareza', 'superior')); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G_.desviste(m, ro, op.get('clase', 'brujo')).escribir(sal, piel=True, sueltas=G_.efectos_de(m)))
