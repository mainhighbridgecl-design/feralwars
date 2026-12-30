"""La Golden Retriever hembra, corazón de primavera, para jugar con ella: el boceto de golden_retriever_hembra.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos que se levantan, comisuras, colmillos chicos, lengua de tres tramos y, aparte, la puntita que se le olvida afuera; el párpado de abajo, brillo que crece,
             pestañas que bajan con el párpado y ojos cerrados de contento o de sueño
  orejas     dobladas entre dos huesos: las puntas, que nunca se pudo aplastar, se le paran solas cuando algo le interesa
  pelo       la chasquilla y la gorguera (8 gajos por vuelta), las patillas, la nuca y el remolino, cada uno con su resorte
  cola       nueve tramos y, en cada uno, las plumas del plumero, que llegan con retraso
  ropa       la enagua es tela de verdad que da la vuelta entera, y se lleva los pétalos; la hoja de nalca y el mapa son la misma tela con otro dibujo; las tejas del Guardián
             se levantan con los muslos; las matas del hombro, la campana del bastón y todo lo que cuelga se mece
  abejorro   va y viene: descansa en la rosa de la corona, en el sombrero o en el girasol, y cuando ella hace algo que le interesa, sale a mirar

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma, con lo del Chamán, que es su clase de siempre. Lo del Guardián y lo del Rastreador va en
«armadura_guardian», «armadura_rastreador»…; «sin_<ranura>» es lo que se ve cuando no la lleva (sin nada puesto no lleva NADA: solo pelo), y «_epico» y «_legendario», los
adornos de esas rarezas (golden_retriever_hembra_adornos.py).
Uso: python3 golden_retriever_hembra_vivo.py salida.glb [--clase=guardian] [--rareza=epico] [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import golden_retriever_hembra as MC, golden_retriever_hembra_ropa as RO, ojos_perro as OP
from golden_retriever_hembra import *
from golden_retriever_hembra_copias import GV, RV, G
H = MC

ESCALA = .78                                                    # del modelo a bloques. En el juego se agranda con su porte: 2,0 bloques
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
CLASES = ('chaman', 'guardian', 'rastreador')
en_ranura = lambda r, c: r if c == 'chaman' else f'{r}_{c}'
ARMAS_R = ('', '_pistolas', '_rifle')
Quieto, taller, suaves, Vuelo = RV.Quieto, RV.taller, RV.suaves, RV.Vuelo
def en_pieza(m, pieza_, f, /, *a, **k):
    """Dibuja f en esa pieza y vuelve a la que estaba elegida."""
    antes = m.act; m.act = pieza_; r = f(m, *a, **k); m.act = antes; return r
EJE_COM, GOLA, PLUMA, FALDA, MANTA = RV.EJE_COM, RV.GOLA, RV.PLUMA, RV.FALDA, RV.MANTA
OJO = OP.PERROS['sol']; LADOS = ((1, 'D'), (-1, 'I')); PELO_OJO = (D1, D2, D3, D4, C1)      # Brillo de sol, uno de los seis que eligió wAr; los otros cinco los suma ojos_al_juego.py
R_OJO, HW, D_OJO = .120, OJO['hb']*OJO['Rb']/.120, OJO['Db']*OJO['Rb']/.120

# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'] = 'abierta'                                                                             # por dentro se pinta siempre: cerrada no se ve
    era = H.belfo, H.boca; H.belfo, H.boca = lambda *a: None, lambda *a: None
    try: cabeza(m)
    finally: H.belfo, H.boca = era
    m.en('Cabeza'); bola(m, h_(0, -.166, .110), (.138, .086, .100), BOCA, 'Piel', n=12, jit=.03); en, tubo = m.en, m.tubo
    for sg, l in LADOS:                                                                                                 # el belfo de cada lado: se levanta para gruñir y para sonreír
        m.pieza('Hocico' + l, h_(sg*.120, -.070, .270), 'Cabeza'); m.pieza('Bigotes' + l, h_(sg*.140, -.150, .340), 'Hocico' + l); peg = m.pegar
        m.en = lambda n, l=l: en('Hocico' + l if n == 'Cabeza' else n); m.pegar = lambda P, *a, l=l, **k: peg(['Hocico' + l], *a, **k); m.tubo = lambda *a, l=l, **k: en_pieza(m, 'Bigotes' + l, lambda m, *a, **k: tubo(*a, **k), *a, **k)
        try: belfo(m, sg)
        finally: del m.en, m.pegar, m.tubo
        cl = [(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)]; P = [curva(cl, u) for u in np.linspace(0, 1, 21)]; D_ = [V(sg*.25, -.45 if i < 14 else -.10, .20 if i < 5 else .05) for i in range(21)]        # el borde oscuro del labio
        T = [x for x in m.pegar(['Hocico' + l, 'Cabeza'], [h_(p[0], p[1] - (.10 if i < 14 else .0), p[2]) + d for i, (p, d) in enumerate(zip(P, D_))], [-d for d in D_], 1.2) if x is not None]; k = len(T) - 6
        m.en('Hocico' + l); m.trazo(T[:k + 1], .0095, .0080, U1, 'Piel', lambda w: 1.0 - .20*w); m.pieza('Comisura' + l, T[k][0], 'Hocico' + l); EJE_COM[l] = uni(T[k + 1][1]); m.trazo(T[k:], .0088, .0078, U1, 'Piel', lambda w: .92 - .72*w**1.2)
        m.pieza('Colmillo' + l, h_(sg*.062, -.200, .398), 'Cabeza'); G.diente(m, h_(sg*.062, -.204, .398), V(sg*.06, -1, .06), .036, .0145); m.en('Cabeza'); [G.diente(m, h_(sg*x, -.204, z), V(0, -1, 0), .024, .0140) for x, z in ((.092, .340), (.108, .280), (.120, .220))]
    m.pieza('Dientes', h_(0, -.196, .430), 'Cabeza'); [G.diente(m, h_(sg*x, -.200, z), V(0, -1, .05), .018, .0105) for sg in (1, -1) for x, z in ((.012, .428), (.034, .422))]
    m.pieza('Mandibula', h_(0, -.156, .080), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.3, fase=.5) for z, y, a, b, c in ((.024, -.228, .184, .034, .058), (.105, -.243, .174, .035, .062), (.195, -.250, .150, .035, .058), (.282, -.251, .122, .034, .051), (.352, -.247, .093, .031, .044), (.400, -.239, .062, .025, .034), (.422, -.232, .034, .015, .020))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(C2, C0, min(1, max(0, .46 + .3*u - .2*n[1]))), jit=.025)
    bor = [(.170, -.212, .070), (.163, -.212, .160), (.138, -.216, .255), (.109, -.217, .330), (.076, -.214, .384), (.038, -.210, .414)]; bor = bor + [(0, -.209, .421)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0100]*len(bor), U1, 'Piel', n=6, jit=.03)
    m.pieza('DientesB', h_(0, -.214, .380), 'Mandibula')
    for sg in (1, -1): G.diente(m, h_(sg*.054, -.214, .378), V(sg*.10, 1, .06), .026, .0130); [G.diente(m, h_(sg*x, -.214, z), V(0, 1, .04), .014, .0092) for x, z in ((.013, .402), (.034, .394))]
    lengua_viva(m); gruñido(m)

LEN = [(0, V(0, -.224, .055)), (.22, V(0, -.207, .145)), (.45, V(0, -.201, .235)), (.66, V(0, -.202, .310)), (.85, V(0, -.207, .360)), (1, V(0, -.213, .390))]
def lengua_viva(m):
    """Ancha y corta, en tres tramos. Aparte va la puntita: esa se le olvida afuera con la boca cerrada."""
    an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.060, .080, .084, .078, .054, .020))); g = lambda t: .019*(1 - .30*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .50), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))):
        pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .20 + .95*(a + (b - a)*u) + (.10 if k in (0, 1, 4, 5) else -.12))) if k < 6 else LENGUA2, 'Piel', jit=.025)
    m.pieza('Puntita', h_(0, -.215, .380), 'Mandibula'); w = .040; x0 = .012; se = []; le = .55
    for z, y, a, g_ in ((.380, -.222, .8, .012), (.438, -.226, .95, .014), (.466, -.238, 1.0, .015), (.474, -.258, .98, .014), (.470, -.278, .80, .012), (.462, -.291, .40, .008)): N = uni(V(0, 1, .35)) if z < .45 else uni(V(0, .25, 1)); se.append(np.array([h_(x0, y - .010*le, z) + X*w*a*q_ + N*g_*h for q_, h in ((-1, 0), (-.7, .85), (-.25, 1), (0, .55), (.25, 1), (.7, .85), (1, 0), (.6, -.6), (0, -.8), (-.6, -.6))]))
    m.loft(se, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .35 + .75*u)), 'Piel', jit=.02)
def gruñido(m):
    """Las arrugas del hocico: solo cuando (casi nunca) muestra los dientes."""
    m.pieza('Arrugas', h_(0, .010, .340), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.400, .350, .300)): m.trazo([q for q in m.pegar(['Cabeza'], [h_(sg*x, .5, z - .08*t) for x, t in ((.024, 0), (.052, .20), (.084, .60), (.108, 1.0))], [V(0, -1, 0)]*4) if q], .0085 - .001*j, .009, D3, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

def ojo_vivo(m, sg):
    """Brillo de sol, de botón (ojos_perro.py), con lo que hace falta para actuar: el solcito es una pieza aparte (crece de noche y cuando se enternece, se achica del susto),
    el párpado de abajo y los ojos cerrados, de contento (^) y de sueño (u)."""
    lin = lambda x: np.where(np.asarray(x, float) <= .04045, np.asarray(x, float)/12.92, ((np.asarray(x, float) + .055)/1.055)**2.4)
    def pon(P, no, col, mat):                                                                                           # el reflejo café del fondo tiene su propia luz: no cambia con la hora
        if mat == 'Fijo': mat = f'Fijo{round(col[0]*99)}'; m.material(mat, tuple(lin(col)*.17), emis=tuple(lin(col)), fuerza=1.0, rug=.4) if mat not in m.mats else None; col = V(1, 1, 1)
        m.cara(P, no, col, mat)
    q = H.O.OJOS['sol']; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el'], ('Cabeza',)); n = uni(V(sg*.34, .03, 1)); R = R_OJO; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = H.O.direc(n, s, u); g = OP.talla('sol', sg, c, n, s, u, R, pelo=PELO_OJO)
    m.pieza('Ojo' + l, c, 'Cabeza'); [pon(*f) for f in g.m.piezas['Cabeza']['caras']]; m.pieza('Pupila' + l, c, 'Cabeza'); L = [f for f in g.m.piezas['Pupila']['caras'] if f[3] == 'Brillo']; gr, k = L[:16], .62; o = np.mean([f[0].mean(0) for f in gr], 0)
    [pon(*f) for f in g.m.piezas['Pupila']['caras'] if not any(f is x for x in gr)]; m.pieza('PupilaG' + l, o, 'Pupila' + l); [m.cara(o + (f[0] - o)/k, *f[1:]) for f in gr]                                                        # al 62 % es la de siempre
    m.pieza('Parpado' + l, c, 'Cabeza'); [pon(*f) for f in g.m.piezas['Parpado']['caras']]; hw, D_, z = HW, D_OJO, HW/30; rd = math.radians
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0255; filas = []                                                    # el de abajo: escondido hasta que sonríe con los ojos
    for e_, k0 in ((-D_ - 8, 1.004), (-D_ - 13, 1.002), (-D_ - 25, .975), (-D_ - 39, .92), (-D_ - 55, .82)):
        f = []
        for x in (np.array((-46, -36, -24, -12, 0, 12, 24, 36, 46))*z).tolist(): xx = rd(x); y = rd(e_ + .0062/z*x*x); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*(1 - .10*max(0, (abs(x)/z - 30)/16)), d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .16 else mz(D2, C2, .5), jit=.04); k = hw/37*1.12
    for nom, contento in (('Feliz', True), ('Sueno', False)):                                                           # la línea va gorda: es lo único que queda del ojo
        m.pieza(nom + l, c, 'Cabeza', .002); R2_ = R + .0385; tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(D2, C1, min(1, max(0, uu*1.5 - .50))), jit=.04)
        L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0095) for x, y in L], [.0085, .0145, .0190, .0205, .0190, .0145, .0085], U2, 'Pelo', n=6, jit=0)
def pestanas_vivas(m, sg):
    """Van con el cuerpo y no con el ojo: así las tienen los seis que se pueden elegir."""
    l = 'D' if sg > 0 else 'I'; pestanas(m, sg, 'sol'); c, n, s, u, R = EJE_OJO[l]; di = H.O.direc(n, s, u); k = HW/37*1.12
    for nom, L in (('Feliz', ((30, -4, .044, .55, .8), (39, -14, .050, .10, 1.0))), ('Sueno', ((22, -15, .040, -.55, .55), (31, -8, .048, -.30, .90), (39, 0, .050, .05, 1.0)))):
        m.en(nom + l)
        for t, y, la, al, ab in L: p = c + di(sg*t*k, y*k)*(R + .046); d = uni(u*al + s*sg*ab + n*.25); P = [p + (d*v + u*.40*v*v)*la for v in np.linspace(0, 1, 5)]; m.tubo(P, [.0080*(1 - v)**.7 + .0010 for v in np.linspace(0, 1, 5)], U2, 'Pelo', n=5, jit=0)

OREJA_C = [(0, V(.206, .222, -.030)), (.12, V(.290, .238, -.016)), (.28, V(.350, .182, .010)), (.48, V(.376, .066, .032)), (.68, V(.376, -.056, .046)), (.86, V(.392, -.156, .056)), (1, V(.436, -.226, .066))]
PUNTA_O = {l: h_(*(OREJA_C[-1][1]*V(sg, 1, 1))) for sg, l in LADOS}
def orejas_vivas(m):
    """La oreja del boceto, doblada entre dos huesos: la base y la punta que se le para."""
    for sg, l in LADOS:
        oreja(m, sg); ce = np.array([h_(*(curva(OREJA_C, t)*V(sg, 1, 1))) for t in np.linspace(0, 1, 61)]); q = m.piezas['Oreja' + l]; q['pivote'] = ce[5].copy(); m.pieza('OrejaP' + l, ce[27], 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l); m.piezas['OrejaM' + l]['caras'] = q['caras']; q['caras'] = []
        def pesos(X_, ce=ce, l=l): t = np.linalg.norm(X_[:, None] - ce[None], axis=2).argmin(1)/60; k = suaves((t - .30)/.36); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos

def pelo_cabeza(m):
    """El pelo de la cara, las patillas (con su resorte) y un rubor más fuerte para cuando se enternece."""
    for sg, l in LADOS: m.pieza('Patilla' + l, h_(sg*.262, -.060, .010), 'Cabeza')
    with taller(m, manos={(H, 'onda'): lambda o, m, p, *a, **k: en_pieza(m, 'PatillaD' if p[0] > 0 else 'PatillaI', o, p, *a, **k)}): pelusa(m)
    for sg, l in LADOS:
        m.pieza('Rubor' + l, en_cara(m, sg*46, -14)[0], 'Cabeza', .002)
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(46 + da) + sg*dx, -14 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0130, .012, rgb('#ff7f8c'), 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))

def copete_vivo(m):
    """La nuca, siempre. Lo de arriba, cuando no lleva nada o lleva la corona. La chasquilla le asoma por debajo de todo lo que se pone: cada casco la deja caer a su altura."""
    m.pieza('Copete', h_(0, .264, .050), 'Cabeza'); m.pieza('Remolino', h_(-.010, .286, .120), 'Cabeza'); m.pieza('NucaP', h_(0, .150, -.230), 'Cabeza'); m.pieza('Chasquilla', h_(-.020, .262, .150), 'Cabeza')
    for vez, (ranura, baja) in enumerate((('sin_casco', 0), ('casco', 11), ('casco_guardian', 10), ('casco_rastreador', 10))):
        def onda_(o, m, p, *a, **k):
            if k.get('perfil') is RAIZ: return en_pieza(m, 'Remolino', o, p, *a, **k)
            d = np.asarray(p, float) - HC - V(0, .024, -.02); arr = math.degrees(math.atan2(d[1], d[2])) % 360 < 124.5
            if arr and vez < 2: return en_pieza(m, 'Copete', o, p, *a, **k)
            if not arr and vez == 0: return en_pieza(m, 'NucaP', o, p, *a, **k)
        def barre(o, m, *a, **k): return en_pieza(m, 'Chasquilla', o, *a, **k)
        with taller(m, manos={(H, 'onda'): onda_, (H, 'barrido'): barre}): viste(m, lambda n, c: None if n == 'NucaP' else ranura, copete, m, vez < 2, baja)

# ------------------------------------------------------------------------------ la gorguera
CORTA = {'sin_armadura': (False, 1.0), 'armadura': (True, 1.0), 'armadura_guardian': (True, .80), 'armadura_rastreador': (True, .60)}
def gorguera_viva(m):
    """El collar de pelo claro. Cada gajo es un hueso con su resorte; lo que cambia con la ropa va una vez por ranura."""
    GOLA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.196, 1.318, .014 + d[2]*.160), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.150, 1.448, .044 + d[2]*.146), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    def gajo(o, m, p, *a, **k): g = math.degrees(math.atan2(p[0], p[2] - .03)); return en_pieza(m, f"{'Gola' if p[1] < 1.364 else 'Gorja'}{int(round(g/45)) % 8}", o, p, *a, **k)
    with taller(m, {'Gorguera': ((0, 0, 0), 'Torso')}, {(H, 'onda'): gajo}): [viste(m, r, gorguera, m, Quieto(m), V(0, 0, 0), v, c) for r, (v, c) in CORTA.items()]

# ------------------------------------------------------------------------------ la cola: el plumero
N_COLA = 9; R_COLA = lambda u: float(np.interp(u, (0, .12, .35, .65, .88, 1), (.084, .088, .080, .066, .046, .022)))
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """La lleva en alto, hacia su izquierda. Las plumas de cada tramo se abren hacia afuera de la curva y son una pieza aparte, con su propio resorte."""
    f = curva_cola(); az = random.Random(131); K = 18; X_ = [f(i/K) for i in range(K + 1)]; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6)); PLUMA.clear(); caen = {}; cen = np.mean([np.array(q, float) for q in COLA], 0) + V(-.06, .10, .22)
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i in range(N_COLA): m.pieza(f'Pluma{i}', f((i + .30)/N_COLA), f'Cola{i}')
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); o = x - cen; o = uni(o - d*np.dot(o, d)); M.append((x, d, o, np.cross(d, o)))                                                            # o: hacia afuera de la curva
    def ejes(u): k = min(K - 1e-6, max(0, u*K)); i = int(k); d, o = uni(mz(M[i][1], M[i + 1][1], k - i)), mz(M[i][2], M[i + 1][2], k - i); o = uni(o - d*np.dot(o, d)); return f(u), d, o, np.cross(d, o)
    for i in range(N_COLA): a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); m.loft([ovalo(x, S, o, R_COLA(u), R_COLA(u), n=11, p=2.1, fase=.5) for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4) for x, d, o, S in (ejes(u),)], D3, jit=.05)      # cada tramo entra un poco en el que sigue
    for i in range(K):                                                                                                  # por adentro de la curva, pelo corto peinado hacia la punta
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); m.en(f'Cola{tr(u)}')
        for q in range(9):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/9; e = o*math.cos(t) + S*math.sin(t)
            if math.cos(t) > .45 and u > .10: continue
            a, b = ((D4, D1), (D3, D1), (D4, D2))[(q*2 + i) % 3]; onda(m, x + e*r*.70 - d*.02, uni(d*.80 + e*.45), uni(d + e*.10), e, float(np.interp(u, (0, .3, 1), (.140, .165, .160)))*az.uniform(.92, 1.08), .046, .019, a, b, riz=.09, fase=i*1.3, jit_p=.04)
    for i in range(1, K + 1):                                                                                           # las plumas
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); la = float(np.interp(u, (.05, .20, .45, .75, 1), (.150, .290, .400, .420, .330))); s = tr(max(0, u - .02)); m.en(f'Pluma{s}')
        for q in range(7 - i % 2):
            g = -84 + 168*(q + (0 if i % 2 else .0))/(6 - i % 2) + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); a, b = (H._s(D3, D0), (D1, C0), H._s(D3, C1), (D2, D0))[(q*3 + i) % 4] if abs(g) < 60 else (H._s(D3, C1), H._s(D3, D0))[(q + i) % 2]
            d0, d1 = uni(e*.95 + d*.50), uni(e*.62 + d*(.70 + .25*u) - Y*.42); caen.setdefault(s, []).append(d0*.4 + d1); onda(m, x + e*r*.55, d0, d1, uni(S*(1 if math.sin(t) >= 0 else -1) + e*.4 + d*.1), la*(1 - .30*abs(g)/84)*az.uniform(.90, 1.10), .052, .022, a, b, riz=.12, fase=i*.9 + q*.3, jit_p=.04)
    x, d, o, S = M[-1]; m.en(f'Pluma{N_COLA - 1}')
    for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0), (.7, .7), (.7, -.7))): onda(m, x + (S*a + o*b)*.014 - d*.03, uni(d + (S*a + o*b)*.40), uni(d*.8 + (S*a + o*b)*.40 - Y*.30), S*a + o*b + Z*.01, .30*az.uniform(.9, 1.1), .044, .021, D2 if j % 2 else D1, C0, riz=.14, fase=j)
    PLUMA.update({s: uni(np.mean(v, 0)) for s, v in caen.items()})
_capsula_el = RV._capsula_el
def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con lo gordo de la cola sumado: la espalda (con la capa puesta), las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .070
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [_capsula_el(A, B, .165 + g), _capsula_el(B, C, .110 + g), _capsula_el(C, C + W['Pie' + l] @ V(0, -.09, .13), .110 + g)]
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.10, -.05) - P['Torso']), W['Torso'], np.array([.30 + g, .36 + g, .29 + g]))); return Q
SUELO_COLA = [.12, .15, .17, .18, .18, .18, .17, .15, .12]

# ------------------------------------------------------------------------------ las telas
pesos_torso, pesos_manga, pesos_falda, pesos_manta, reja_falda, huesos_manta = RV.pesos_torso, RV.pesos_manga, RV.pesos_falda, RV.pesos_manta, RV.reja_falda, RV.huesos_manta
FF, CF, FHF, CHF, FM, CM, FHM, CHM = RV.FF, RV.CF, RV.FHF, RV.CHF, RV.FM, RV.CM, RV.FHM, RV.CHM
plano_manta, agarre_manta, brazos_manta = RV.plano_manta, RV.agarre_manta, RV.brazos_manta
def choques_falda(P, W, pos):
    from pano import capsula, elipsoide
    Q = [elipsoide(pos['Cadera'] + W['Cadera'] @ (V(0, .735, -.012) - P['Cadera']), W['Cadera'], (.312, .150, .270))]
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [capsula(A, B, .205, .165), capsula(B, C, .160, .130), capsula(C, C + W['Pie' + l] @ V(0, -.07, .16), .125, .110)]
    return Q
RV.ANG_M, RV.Y_M = 82, (1.322, .790)
def espalda(x, t):
    """La espalda por donde caen la hoja de nalca y el mapa: x de -1 a 1 (de su izquierda a su derecha), t de 0 a 1 hacia abajo."""
    g = 180 - x*RV.ANG_M; y = RV.Y_M[0] - (RV.Y_M[0] - RV.Y_M[1])*t; f = RO.torso_en(Quieto(None)); b = f(g, max(y, .87)); n = uni((b - f(g, max(y, .87), -.05))*V(1, .15, 1)); hombro = .075*math.exp(-((abs(x) - .95)/.30)**2)*math.exp(-((t - .10)/.25)**2); return b + n*(mz(.080, .215, max(0.0, t)**1.2) + hombro) - Y*max(0, .87 - y)
RV.espalda = espalda
def choques_manta(P, W, pos):
    from pano import elipsoide, capsula
    en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); b = lambda n, x, r: elipsoide(en(n, x), W[n], r)
    Q = [b('Torso', V(0, 1.180, .006), (.345, .26, .285)), b('Torso', V(0, 1.300, .008), (.290, .14, .255)), b('Torso', V(0, .980, .004), (.275, .24, .255)), b('Cadera', V(0, .755, -.012), (.340, .17, .310))]
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], W['Torso'], (.180, .175, .185))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .205, .165))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: x = [pos[f'Cola{i}'] for i in range(N_COLA)]; x.append(x[-1] + W['Cola8'] @ (JUNTAS[9] - JUNTAS[8])); Q += [capsula(x[i], x[i + 1], R_COLA(i/9) + .030, R_COLA((i + 1)/9) + .030) for i in range(N_COLA)]
    return Q

# ------------------------------------------------------------------------------ el abejorro
EJE_ABEJA = {}                                                  # cómo quedó orientada cada una, para poder echarla a volar
def abeja_viva(m, pz, madre, c, d, up=Y, k=1.0):
    """El cuerpo y las dos alas de cada lado, que en vuelo baten. Se puede dibujar varias veces en la misma pieza: una por ranura."""
    c = np.asarray(c, float); d = uni(d); u_ = uni(np.asarray(up, float) - d*np.dot(up, d)); s = np.cross(u_, d); EJE_ABEJA.setdefault(pz, np.stack([s, u_, d], 1)); n0 = len(m.piezas[pz]['caras']) if pz in m.piezas else 0
    with taller(m, {pz: (c, madre)}): RO.abejorro(m, c, d, up, k, pz=pz)
    q = m.piezas[pz]['caras']; ala = [f for f in q[n0:] if f[3].split('|')[0] == 'Ala']; ids = {id(f) for f in ala}; q[:] = [f for f in q if id(f) not in ids]
    for sg, l in LADOS:
        n = f'{pz}A{l}'
        if n not in m.piezas: m.pieza(n, c + (s*sg*.020 + u_*.044)*k, pz)
        m.piezas[n]['caras'] += [f for f in ala if (f[0].mean(0) - c) @ s*sg > 0]
    m.en(pz)
ABEJA = V(.232, .392, .196)                                     # dónde se posa, desde el centro de la cabeza
def posada(m, d):
    """Encima de lo que lleve en la cabeza: en la rosa, o en la copa del sombrero."""
    p = m.pegar(['Casco'], [h_(ABEJA[0], .95, ABEJA[2])], [V(0, -1, 0)])[0]; abeja_viva(m, 'Abejorro', 'Cabeza', (p[0] if p else h_(*ABEJA)) + Y*.050, d)

# ------------------------------------------------------------------------------ Chamán
def cuelga(nom, madre='Cadera'):
    """Lo que dibuje esa función, y lo que venga después, va en su propia pieza, que se mece desde donde está amarrada."""
    def g(o, m, a, *r, **k): m.pieza(nom, a, madre) if nom not in m.piezas else m.en(nom); return o(m, a, *r, **k)
    return g
def mangas_vivas(m):
    for sg, l in LADOS:
        C, W = CODO*V(sg, 1, 1), MUNECA*V(sg, 1, 1)
        if 'MangaP' + l not in m.piezas: m.pieza('MangaP' + l, mz(C, W, .16), 'Antebrazo' + l)
def farol_pesos(l, sg):
    """La manga globo: por arriba sigue al hombro y por abajo al brazo."""
    A, B = HOMBRO*V(sg, 1, 1), CODO*V(sg, 1, 1); d = uni(B - A)
    def f(X_): t = (X_ - A) @ d; w = suaves((t + .035)/.11); return ['Hombro' + l, 'Brazo' + l], np.stack([1 - w, w], 1)
    return f
def chaman_vivo(m):
    E = Quieto(m); T0 = ((0, 0, 0), 'Torso'); K0_ = ((0, 0, 0), 'Cadera'); sec = []
    def falda_(o, m, *a, **k): S = o(m, *a, **k); sec.append(S); return S
    with taller(m, {'Tunica': T0, 'Enagua': K0_, 'Petalos': K0_, 'MangaD': (*T0, 'FarolD'), 'MangaI': (*T0, 'FarolI')}, {(RO, 'falda'): falda_}): viste(m, lambda n, c: 'pantalones' if n in ('Enagua', 'Petalos') else 'armadura', RO.vestido, m, E, {})
    FALDA['malla'] = reja_falda(sec[0]); p = Vuelo(FALDA['malla']); p.poner(FALDA['malla']); FALDA['marcos'] = p.marcos(FHF, CHF)
    for r in FHF[1:]:
        for c in CHF: m.pieza(f'Falda{r}_{c}', FALDA['marcos'][r, c][0], 'Cadera')
    with taller(m, {'Capa': T0, 'Broche': (V(0, 1.215, .262), 'Torso')}, {(RO, 'copihue'): lambda o, m, *a, **k: en_pieza(m, 'BrocheC', o, *a, **k)}): m.pieza('BrocheC', V(0, 1.212, .276), 'Torso'); viste(m, 'armadura', RO.nalca, m, E, {})
    m.blandas.update(Tunica=pesos_torso, Enagua=pesos_falda, Petalos=pesos_falda, Capa=pesos_manta, FarolD=farol_pesos('D', 1), FarolI=farol_pesos('I', -1))
    for s in (1, -1): viste(m, 'armadura', pelaje_brazo, m, s, .55, True); viste(m, 'zapatos', pelaje_pierna, m, s, False, True); viste(m, 'zapatos', RO.tobillera, m, s); viste(m, 'armadura', RO.pulseras, m, s)
    with taller(m, manos={(RO, 'semillas'): cuelga('Bolsa'), (RO, 'palita'): cuelga('Palita'), (RO, 'hueso'): cuelga('HuesoC')}): viste(m, 'pantalones', RO.cinto_chaman, m); viste(m, 'pantalones', RO.bombachos, m)
    m.pieza('Casco', h_(0, .22, 0), 'Cabeza')
    with taller(m, manos={(RO, 'copihue'): cuelga('Colgante', 'Casco')}): viste(m, 'casco', RO.corona, m)
    viste(m, 'casco', posada, m, V(-.35, .05, 1)); viste(m, 'arma', cayado_vivo, m)

_ejes_arma = RV._ejes_arma
LARGO = (.86, 1.10)                                             # del agarre a cada punta del bastón
def cayado_vivo(m):
    """Se llama Mandoble, como el arma del Maine Coon: las herramientas y el juego la buscan con ese nombre. El gancho mira para donde van los dedos."""
    G_, a, f, n = _ejes_arma(); s = np.cross(a, f); m.pieza('Mandoble', G_, 'ManoI'); k = [0]
    def dije(o, m, p, *r, **kw):
        nom = 'Campana' if kw.get('gema') else ('DijeD', 'DijeI')[min(1, k[0])]; k[0] += not kw.get('gema'); m.pieza(nom, p, 'Mandoble'); x = o(m, p, *r, **kw); m.en('Mandoble'); return x
    with taller(m, {'Baston': (G_, 'ManoI', 'Mandoble')}, {(RO, 'copihue'): dije}): RO.cayado(m, G_, a, f, largo=LARGO)

# ------------------------------------------------------------------------------ Guardián
LARGO_L = (.86, 1.34)
ASA = RV.ASA = V(0, 0, -.100)                                   # dónde se agarra, desde el centro del escudo: (a lo ancho, a lo alto, hacia adelante)
_ejes_escudo = RV._ejes_escudo
def guardian_vivo(m):
    r = lambda q: q + '_guardian'; E = Quieto(m); T0 = ((0, 0, 0), 'Torso'); m.pieza('Matas', HOMBRO + V(.110, .060, .024), 'HombreraD')
    def maceta_(o, m, *a, **k): q = o(m, *a, **k); m.en('Matas'); return q
    with taller(m, {'Reja': (V(0, 1.060, -.280), 'Torso'), 'Lanza': (_ejes_arma()[0], 'ManoI', 'Mandoble'), 'Escudo': (_ejes_escudo()[0], 'ManoD')}):
        for s in (1, -1): viste(m, r('armadura'), pelaje_brazo, m, s, .30, False, .10); viste(m, r('pantalones'), pelaje_pierna, m, s, True, False); viste(m, r('armadura'), RO.brazal, m, s); viste(m, r('zapatos'), RO.greba, m, s)
        with taller(m, manos={(RO, 'maceta'): maceta_}): [viste(m, r('armadura'), RO.hombreras, m, s) for s in (1, -1)]
        viste(m, r('pantalones'), pelaje_cadera, m); viste(m, r('armadura'), RO.faja, m); viste(m, r('armadura'), RO.peto, m); viste(m, r('pantalones'), RO.cinto, m, (RO.K0, RO.K2)); viste(m, r('pantalones'), RO.tejado, m)
        n0 = len(m.piezas['Casco']['caras']); viste(m, r('casco'), RO.yelmo, m); q = m.piezas['Casco']['caras']; flor_ = [f for f in q[n0:] if f[0][:, 1].min() > HC[1] + .470]; ids = {id(f) for f in flor_}; q[:] = [f for f in q if id(f) not in ids]; m.pieza('Margarita', h_(.010, .468, -.030), 'Casco'); m.piezas['Margarita']['caras'] += flor_      # la que salió por el hoyo, que se mece
        viste(m, r('armadura'), RO.reja, m, E, {}); G_, a, f, n = _ejes_arma(); viste(m, r('arma'), RO.tutor, m, G_, a, f, largo=LARGO_L); g, S, U, N, c = _ejes_escudo(); viste(m, r('arma'), RO.girasol, m, c, N, U)
        viste(m, r('arma'), abeja_viva, m, 'AbejaE', 'Escudo', c + U*.330 + S*.09 + N*.030, uni(N*1.0 - S*.3), uni(U + N*.1), .95)

# ------------------------------------------------------------------------------ Rastreador
MIRA_E = (-.62, .78)                                            # hacia dónde queda la mira de la escopeta en la mano: (en contra de los dedos, hacia el dorso)
def _mira_e(): G_, a, f, n = _ejes_arma(); return uni(f*MIRA_E[0] + n*MIRA_E[1])
FUNDA = {l: (V(sg*.462, .742, .050), uni(V(sg*.10, -1, -.04))) for sg, l in LADOS}                                      # la funda de cada pistola, colgada del cinto: dónde queda el puño y hacia dónde apunta
CADERA_F = {l: V(sg*.350, .862, .030) for sg, l in LADOS}                                                                # y desde dónde cuelga
ejes_pistola = RV.ejes_pistola
def rastreador_vivo(m):
    r = lambda q: q + '_rastreador'; E = Quieto(m); T0 = ((0, 0, 0), 'Torso'); K0_ = ((0, 0, 0), 'Cadera')
    with taller(m, {'Tunica': T0, 'Falda': (*K0_, 'Vuelo'), 'Forro': (*K0_, 'Vuelo'), 'Tapeta': (*K0_, 'Tapeta'), 'MangaD': T0, 'MangaI': T0, 'Capucha': T0, 'Panuelo': T0, 'CintoR': K0_, 'Mapa': (*T0, 'Mapa'), 'Rollo': T0, 'Pala': (V(0, 1.150, -.360), 'Torso')}):
        for s in (1, -1): viste(m, r('zapatos'), RO.botas, m, s); m.en('Hombrera' + ('D' if s > 0 else 'I')); viste(m, r('armadura'), bola, m, HOMBRO*V(s, 1, 1) + V(-s*.004, -.008, 0), (.132, .132, .130), lambda u, k, c, n: mz(RO.I3, RO.I1, RO.sube(n)), 'Tela', n=14, jit=.04)
        viste(m, r('armadura'), RO.impermeable, m, E, {}); viste(m, r('armadura'), RO.panuelo, m, E, {}); viste(m, r('pantalones'), RO.pantalon, m); viste(m, r('pantalones'), RO.cinto_rastro, m, E); viste(m, r('armadura'), RO.mapa, m, E, {}); viste(m, r('armadura'), RO.pala, m, E, {}); viste(m, r('casco'), RO.sombrero, m); viste(m, r('casco'), posada, m, V(-.25, .05, 1))
    m.pieza('PanueloP', V(0, 1.330, .270), 'Torso'); m.pieza('PanueloN', V(0, 1.352, -.250), 'Torso')
    def pp(X_): a = suaves((1.320 - X_[:, 1])/.20)*(X_[:, 2] > 0); b = suaves((1.345 - X_[:, 1])/.10)*(X_[:, 2] < -.18); return ['Torso', 'PanueloP', 'PanueloN'], np.stack([1 - a - b, a, b], 1)
    def tap(X_):                                                                                                        # la tapeta y los bolsillos: del pecho al ruedo
        A, wa = pesos_falda(X_); B, wb = pesos_torso(X_); k = suaves((.900 - X_[:, 1])/.06)[:, None]; H_ = list(A) + [b for b in B if b not in A]; w = np.zeros((len(X_), len(H_))); w[:, :len(A)] += wa*k
        for j, b in enumerate(B): w[:, H_.index(b)] += wb[:, j]*(1 - k[:, 0])
        return H_, w
    m.blandas.update(Vuelo=pesos_falda, Tapeta=tap, Mapa=pesos_manta, CintoR=pesos_torso, Panuelo=pp, MangaD=pesos_manga('D', 1), MangaI=pesos_manga('I', -1)); G_, a, f, n = _ejes_arma()
    m.pieza('Escopeta', G_, 'ManoI')
    with taller(m, {'Escopeta': (G_, 'ManoI'), 'Rifle': (G_, 'ManoI', 'Escopeta')}): viste(m, r('arma'), RO.escopeta, m, G_, a, _mira_e()); viste(m, r('arma') + '_rifle', RO.rifle, m, G_, a, _mira_e())
    for sg, l in LADOS:
        d, n_, s_ = EJES_MANO[l]; g = AGARRE(MUNECA*V(sg, 1, 1), d, n_); m.pieza('Pistola' + l, g, 'Mano' + l)
        with taller(m, {'Pistola': (g, 'Mano' + l, 'Pistola' + l)}): viste(m, r('arma') + '_pistolas', RO.pistola, m, g, *ejes_pistola(l), lado=sg)
        m.pieza('Funda' + l, CADERA_F[l], 'Cadera'); viste(m, r('arma') + '_pistolas', RO.funda, m, *FUNDA[l], sg)

# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    H.materiales(m); RO.materiales_ropa(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.12, .02, .05), (1.0, .20, .34)); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('OroLuz', (.12, .07, .01), (1.0, .52, .045)); W('Aureola', (.12, .10, .04), (1.0, .78, .26), 1.25); W('Agua', (.05, .10, .14), (.24, .62, 1.0), 1.0, .4); W('Brote', (.05, .12, .04), (.34, .95, .28), 1.0); W('Polen', (.14, .10, .03), (1.0, .74, .22), 1.0)
    m.material('Cristal', (.62, .62, .62), rug=.25); m.material('Pluma', (.70, .70, .70), rug=.7)
LUCES_ = tuple(dict.fromkeys(H.LUCES + ('GemaE', 'Vela', 'Amor', 'Rabia', 'Sueno', 'Aureola', 'OroLuz', 'Brote', 'Polen', 'Tinta', 'Fijo20', 'Fijo36')))

def armar(m, clases=CLASES):
    """Toda ella con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, gorguera, cola y manos."""
    for d in (EJES_MANO, EJE_OJO, EJE_COM, EJE_ABEJA): d.clear()
    cuerpo(m); cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                           # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try:
        orejas_vivas(m)
        for s in (1, -1): viste(m, 'var_ojos_0', ojo_vivo, m, s); pestanas_vivas(m, s); ceja(m, s, H.O.OJOS['sol']['ceja'])
        pelo_cabeza(m)
    finally: en_cara.__defaults__ = antes
    for s in (1, -1):
        l = 'D' if s > 0 else 'I'; brazo(m, s); pierna(m, s, True); K = TOBILLO*V(s, 1, 1)
        with taller(m): m.pieza('Pie' + l, K, 'Canilla' + l); [(viste(m, r, pata_sucia, m, s, l, K), viste(m, r, pelaje_pata, m, s)) for r in ('sin_zapatos', 'zapatos', 'zapatos_guardian')]      # con las botas de agua no asoman los dedos
        viste(m, 'sin_armadura', hombro_peludo, m, s); viste(m, 'sin_armadura', pelaje_brazo, m, s); viste(m, 'sin_pantalones', pelaje_pierna, m, s, True, False); viste(m, 'sin_zapatos', pelaje_pierna, m, s, False, True)
    copete_vivo(m); viste(m, 'sin_armadura', pelaje_torso, m); viste(m, 'sin_pantalones', pelaje_cadera, m); gorguera_viva(m); cola_viva(m); huesos_manta(m)
    r = RO.RAREZA; chaman_vivo(m); mangas_vivas(m); RO.pal(r, 'guardian'); guardian_vivo(m); RO.pal(r, 'rastreador'); rastreador_vivo(m); RO.pal(r, 'chaman')
    import golden_retriever_hembra_adornos as AD; AD.epico(m); AD.legendario(m); AD.efectos(m); GV.EFECTOS = AD.EFECTOS; GV.LUCES_ = RV.LUCES_ = LUCES_; m.extra = dict(estado={n: dict(q) for n, q in _estado().items()})
def pata_sucia(m, s, l, K):
    G.C0, G.C1, G.C2 = H.sucio(.98, C0, C0)[1], H.sucio(.90, C1, C1)[1], H.sucio(1.0, C2, C2)[0]
    try: G.pata_limpia(m, s, l, K)
    finally: G.C0, G.C1, G.C2 = C0, C1, C2

def _estado(): return dict(GOLA=GOLA, PLUMA=PLUMA, FALDA=FALDA, MANTA=MANTA, EJE_COM=EJE_COM, EJES_MANO=EJES_MANO, EJE_OJO=EJE_OJO, EJE_ABEJA=EJE_ABEJA)
def despierta(m):
    """El modelo recién traído del horno: vuelve a llenar las medidas que se anotan al armarlo."""
    for n, q in _estado().items(): q.clear(); q.update(m.extra['estado'][n])
    return m
efectos_de, luz = GV.efectos_de, RV.luz

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90, rareza='superior'):
    RO.pal(rareza, 'chaman'); m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import golden_retriever_hembra_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
desviste = RV.desviste

if __name__ == '__main__':
    import golden_retriever_hembra_vivo as G_
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/gh/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G_.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40)), rareza=op.get('rareza', 'superior')); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G_.desviste(m, ro, op.get('clase', 'chaman'), op.get('modo', '')).escribir(sal, piel=True, sueltas=G_.efectos_de(m)))
