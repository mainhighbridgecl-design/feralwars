"""Sapo ninja (Pantano), diseñado desde cero: un sapo atlético y venenoso, entrenado en las artes de las sombras del pantano.

Quién es: el último ninja del clan de la Hoja Hundida. Serio, dramático y muy orgulloso de su técnica: posa con el viento a favor,
medita flotando entre hojas y no deja que nadie lo vea dos veces en el mismo lugar. Le tiene pánico a las garzas, entrena a un
renacuajo aprendiz que lleva en una bola de agua colgada del cinturón (lo imita en todo) y se pone insoportable cuando le sale un truco.
Todo su equipo lo sacó del pantano: hoz con cadena (kusarigama) con la pesa hecha de una piedra de río amarrada, shurikens de hoja
de nenúfar con filo, kunai de espina, bombas de humo hechas de hongos bejín con mecha roja, una hombrera de caparazón de escarabajo
y un pergamino de técnicas amarrado a la espalda. La máscara le tapa la boca y tiene una sonrisa de dientes cosida con hilo rojo;
se la baja cuando ataca con la lengua.

Cuerpo: piel negra y brillante de rana venenosa con manchas rojas (avisa que es tóxico), panza roja oscura moteada, ojos grandes de
rubí con pupila que cambia, brazos largos y fibrosos, patas traseras largas y potentes con dedos de yema roja y membranas.
Ropa: chaqueta corta de musgo oscuro cruzada al pecho, faja ancha con nudo atrás y cordón rojo trenzado, pantalón hasta la rodilla,
vendas en canillas y antebrazos, cinta en la frente con una placa de la hoja hundida y dos colas largas que flamean.

Las piezas Fx (humo, hojas, shurikens, kunai, veneno, tronco...) esperan escondidas en escala 0.002; las usan sapo_ninja_clips.py.

Uso: python3 herramientas/sapo_ninja.py [salida.glb] [Clip1,Clip2 | -]   (por defecto arte3d/pruebas/sapo_ninja/Sapo_ninja.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))

N0, N1, N2, N3 = (rgb(c) for c in ('#4a4458', '#302c3c', '#1e1b26', '#110f16'))          # piel negra brillante
R0, R1, R2, R3 = (rgb(c) for c in ('#ff4a3a', '#ff2828', '#c01820', '#6e0e14'))          # rojo veneno
PZ0, PZ1, PZ2 = rgb('#8a2a2e'), rgb('#5e1a20'), rgb('#3a1016')                            # panza roja oscura
YEMA = rgb('#ff6a50')
OJO0, OJO1, OJO2 = rgb('#ff5a3a'), rgb('#d01e1e'), rgb('#5a0a10')
NEGRO, BLANCO = rgb('#0c0a0e'), rgb('#fff8ea')
M0, M1, M2, M3 = (rgb(c) for c in ('#5e7c5a', '#3e5a42', '#283c2e', '#16241a'))          # tela musgo oscuro
VENDA0, VENDA1 = rgb('#6a6658'), rgb('#4a463c')
CORDON0, CORDON1 = rgb('#e8302c'), rgb('#8e1418')
MADERA0, MADERA1, MADERA2 = rgb('#6a4a32'), rgb('#4a3220'), rgb('#2a1c12')
ACERO0, ACERO1, ACERO2 = rgb('#d8dce4'), rgb('#9aa0ac'), rgb('#4e5460')
PIEDRA0, PIEDRA1 = rgb('#8a8a80'), rgb('#5a5a52')
PAPEL0, PAPEL1 = rgb('#e8dcb8'), rgb('#bfae84')
HOJA0, HOJA1, HOJA2 = rgb('#7cb04a'), rgb('#4c7e2c'), rgb('#2e5a1e')
HONGO0, HONGO1 = rgb('#c8b494'), rgb('#8a7458')
ESC0, ESC1, ESC2 = rgb('#c82028'), rgb('#6a0e14'), rgb('#2a0608')          # caparazón de escarabajo
AGUA0, AGUA1 = rgb('#a8dcf0'), rgb('#4a9ac8')
VIDRIO = rgb('#cfe8e4')
HUMO0, HUMO1 = rgb('#8a8094'), rgb('#4e4658')
VENENO0, VENENO1 = rgb('#c0306a'), rgb('#6a1a5a')
CORTEZA0, CORTEZA1 = rgb('#7a5a3a'), rgb('#4a3422')


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Piel', (0.5, 0.5, 0.5), met=0.12, rug=0.32)          # piel mojada de rana
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)
    m.material('Acero', (0.5, 0.5, 0.5), met=0.6, rug=0.25)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Iris', (0.04, 0.01, 0.01), emis=(1.0, 0.25, 0.12), fuerza=.9, rug=0.5)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.55, 0.20), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxVerde', (0.02, 0.03, 0.01), emis=(0.55, 0.95, 0.25), fuerza=1.0, rug=0.7)
    m.material('FxAgua', (0.02, 0.04, 0.06), emis=(0.45, 0.80, 1.0), fuerza=.75, rug=0.4)
    m.material('FxMorado', (0.03, 0.01, 0.03), emis=(0.85, 0.20, 0.60), fuerza=.9, rug=0.6)


def ruido(c, a=53.0, b=47.0, d=61.0): return math.sin(c[0]*a + 1.3)*math.sin(c[1]*b + .7)*math.sin(c[2]*d + 2.1)
def piel(c, n, k=1.0):
    """Negro brillante con manchas rojas de veneno, más rojas arriba (el lomo avisa)."""
    s = max(0.0, float(np.dot(n, uni(V(-.3, .85, .3))))); col = mz(mz(N3, N2, .5 + .5*float(n[1])), N0, .6*s)
    return col*k
def panza(c, n):
    col = mz(PZ1, PZ0, .4 + .5*max(0.0, float(n[1]) + .3))
    return mz(col, N2, .8) if ruido(c, 140, 131, 127) > .55 else col


# ------------------------------------------------------------------------------ tronco atlético: pecho ancho, cintura fina
TRONCO = [(.160, .050, .045, .045, .000), (.185, .115, .095, .095, .000), (.230, .138, .112, .108, .004), (.285, .128, .106, .102, .008), (.345, .152, .122, .116, .012),
          (.405, .172, .132, .122, .012), (.455, .166, .122, .116, .002), (.500, .138, .100, .100, -.010), (.535, .098, .078, .080, -.022)]
def medida(y):
    T = np.array(TRONCO); return tuple(float(np.interp(y, T[:, 0], T[:, i])) for i in range(1, 5))
def sobre(y, g, dr=0.0):
    rx, rf, rb, zc = medida(y); e = rf if math.cos(g) >= 0 else rb
    return V(math.sin(g)*(rx + dr), y, zc + math.cos(g)*(e + dr))
def normal_t(y, g):
    rx, rf, rb, zc = medida(y); e = rf if math.cos(g) >= 0 else rb
    return uni(V(math.sin(g)/max(rx, 1e-3), 0, math.cos(g)/max(e, 1e-3)))
def manchas(m, pieza, centro, n, radio, rmin=.006, rmax=.016, evita=None, arriba_min=-1.0):
    """Manchas rojas redondas de rana venenosa, pegadas a la piel con rayos desde afuera."""
    m.en(pieza); k = 0; intentos = 0
    while k < n and intentos < n*8:
        intentos += 1; d = uni(V(m.az.uniform(-1, 1), m.az.uniform(-1, 1), m.az.uniform(-1, 1)))
        if d[1] < arriba_min: continue
        q = m.pegar([pieza], [np.asarray(centro, float) + d*radio], [-d], radio*1.5)[0]
        if q is None or (evita and evita(q[0])): continue
        r = m.az.uniform(rmin, rmax); p, nn = q
        m.gema(p - nn*r*.15, nn, r, r*.18, R1, 'Piel', n=8); m.gema(p + nn*r*.02, nn, r*.55, r*.20, R0, 'Piel', n=6); k += 1

def color_tronco(u, k, c, n): return panza(c, n) if n[2] > .35 and abs(c[0]) < .10 else piel(c, n)

def tronco(m):
    m.pieza('Sapo', (0, 0, 0)); m.pieza('Cuerpo', (0, .300, 0), 'Sapo')
    m.loft([ovalo(V(0, y, medida(y)[3]), X, Z, medida(y)[0], medida(y)[1], medida(y)[2], n=48, p=2.1) for y in np.linspace(.160, .535, 22)], color_tronco, 'Piel', jit=.03)
    for s in (1, -1):          # pectorales y abdominales marcados (se ven por el cruce de la chaqueta)
        for y, g, w in ((.425, s*.25, .060), (.370, s*.18, .045)):
            p = sobre(y, g, -.004); n_ = normal_t(y, g); t_ = uni(np.cross(Y, n_))
            m.loft([ovalo(p + n_*z, t_, Y, w*f, w*.6*f, n=12, p=2.2) for z, f in ((-.004, .9), (.006, 1.0), (.010, .6))], lambda u, k, q, nn: panza(q, nn), 'Piel', jit=.02)


# ------------------------------------------------------------------------------ chaqueta corta cruzada, faja con nudo atrás y cordón rojo
def abre(y): return 0.02 if y < .31 else mz(.08, .62, lim((y - .31)/.20))
def tela(c, n, k=1.0):
    s = max(0.0, float(np.dot(n, uni(V(-.3, .75, .45))))); col = mz(M3, M1, .25 + .55*s)
    if ruido(c, 33, 29, 31) > .55: col = mz(col, M3, .4)
    return col*k

def chaqueta(m):
    m.en('Cuerpo')
    S = []
    for y, dr in ((.300, .022), (.330, .018), (.360, .016), (.390, .016), (.420, .017), (.450, .018), (.475, .020), (.500, .022), (.520, .026)):
        a = abre(y); G = np.linspace(a, TAU - a, 41)
        S.append(np.array([sobre(y, g, dr + .008) for g in G] + [sobre(y, g, dr) for g in G[::-1]]))
    m.loft(S, lambda u, k, q, n: tela(q, n), jit=.03)
    for s in (1, -1):          # solapas cruzadas: banda más oscura en la orilla, con pespunte rojo
        P = [sobre(y, s*abre(y), .030) for y in np.linspace(.31, .52, 10)]
        m.tubo(P, [.0080]*10, lambda u, k, q, n: mz(M3, M2, .5), n=5, aplana=.6)
        for y in np.linspace(.33, .50, 9): q = sobre(y, s*(abre(y) + .08), .031); m.trazo([(q - Y*.005, normal_t(y, s*abre(y))), (q + Y*.005, normal_t(y, s*abre(y)))], .0016, .002, CORDON1, 'Pelo')
    # cuello alto atrás
    S = []
    for y, dr in ((.505, .026), (.535, .030), (.555, .036)):
        G = np.linspace(1.3, TAU - 1.3, 17); yy = min(y, .535); S.append(np.array([sobre(yy, g, dr + .008) + V(0, y - yy, 0) for g in G] + [sobre(yy, g, dr) + V(0, y - yy, 0) for g in G[::-1]]))
    m.loft(S, lambda u, k, q, n: tela(q, n, .9), jit=.03)
    # costura de la espalda y un remiendo
    m.trazo([(sobre(y, math.pi, .031), normal_t(y, math.pi)) for y in np.linspace(.31, .52, 8)], .0026, .002, M3, 'Pelo')
    p = sobre(.40, math.pi - .6, .031); n_ = normal_t(.40, math.pi - .6); t_ = uni(np.cross(Y, n_)); m.caja(p, t_, Y, n_, (.026, .022, .002), M3, b=.2)
    for j in range(4): f = (j - 1.5)/1.5; m.trazo([(p + t_*.026*f + Y*.024 + n_*.003, n_), (p + t_*.026*f + Y*.018 + n_*.003, n_)], .0014, .002, CORDON0, 'Pelo')
    # faja ancha
    S = []
    for y, dr in ((.235, .026), (.250, .030), (.270, .030), (.290, .030), (.305, .026)):
        G = np.linspace(0, TAU, 41); S.append(np.array([sobre(y, g, dr) for g in G[:-1]]))
    m.loft(S + [S[0]*0 + S[-1]], lambda u, k, q, n: tela(q, n, 1.08), jit=.03, tapas=(False, False)) if False else m.loft([np.array([sobre(y, g, dr) for g in np.linspace(0, TAU, 41)[:-1]]) for y, dr in ((.232, .020), (.236, .028), (.268, .031), (.300, .028), (.304, .020))], lambda u, k, q, n: tela(q, n, 1.1), jit=.03)
    # cordón rojo trenzado encima, con nudo y borlas adelante a la derecha
    for k in range(2):
        P = [sobre(.262 + .012*k + .004*math.sin(g*14 + k*math.pi), g, .034) for g in np.linspace(0, TAU, 49)]
        m.tubo(P, [.0042]*49, lambda u, kk, q, n: CORDON0 if int(u*96) % 2 else CORDON1, n=4, tapas=(False, False))
    k0 = sobre(.268, .55, .040); m.loft([ovalo(k0 + Z*z, X, Y, w, w, n=8, p=2) for z, w in ((-.006, .008), (0, .014), (.008, .012), (.012, .004))], CORDON0, jit=.04)
    m.borla = []
    for s, nm in ((1, 'BorlaD'), (-1, 'BorlaI')):
        b = k0 + V(s*.006, -.004, .004); m.pieza(nm, b, 'Cuerpo'); m.borla.append(nm)
        m.tubo([b, b + V(s*.004, -.040, .006)], [.0032, .0030], CORDON1, n=4)
        for j in range(6): a = TAU*j/6; m.mechon(b + V(s*.004, -.040, .006) + V(math.cos(a)*.004, 0, math.sin(a)*.004), uni(V(math.cos(a)*.15, -1, math.sin(a)*.15)), .028, .004, .0015, CORDON0, CORDON1, arriba=Z, perfil=((0, .8), (1, .4)))
    # nudo grande de la faja atrás, con dos colas que flamean
    nb = sobre(.268, math.pi, .036)
    m.loft([ovalo(nb + Z*z, X, Y, w, h, n=12, p=2.2) for z, w, h in ((.010, .020, .016), (-.004, .032, .024), (-.016, .028, .020), (-.022, .012, .010))], lambda u, k, q, n: tela(q, n, 1.1), jit=.04)
    for s in (1, -1): m.mechon(nb + V(s*.010, .004, -.006), uni(V(s, .5, -.4)), .050, .018, .006, M1, M2, arriba=Z, perfil=((0, .5), (.5, 1), (1, .3)))
    m.faja = []
    for s, nm, L in ((1, 'FajaD', .105), (-1, 'FajaI', .085)):
        b = nb + V(s*.012, -.010, -.008); m.pieza(nm, b, 'Cuerpo'); m.faja.append(nm)
        m.mechon(b, uni(V(s*.55, -1, -.45)), L, .026, .004, M2, M3, arriba=uni(V(0, .2, -1)), dobla=V(s*.03, 0, -.03), perfil=((0, .8), (.4, 1), (.9, .9), (.95, .5), (1, .9)), quilla=.3)
    # el pergamino de técnicas amarrado en diagonal a la espalda
    a, b = sobre(.49, math.pi + .55, .066), sobre(.31, math.pi - .55, .066)
    m.tubo([a, b], [.024, .024], lambda u, k, q, n: PAPEL0 if .08 < u < .92 else R2, n=12)
    for q in (a, b): m.gema(q + uni(q - mz(a, b, .5))*.002, uni(q - mz(a, b, .5)), .027, .007, MADERA1, 'Nuez', n=10)
    for f in (.3, .7):
        c = mz(a, b, f); d = uni(b - a); S_, N_ = marco(d, Y)
        m.tubo([c + (S_*math.cos(t) + N_*math.sin(t))*.026 for t in np.linspace(0, TAU, 12)], [.0030]*12, CORDON0, n=3, tapas=(False, False))
        m.tubo([c + uni(c - V(0, c[1], 0))*.02, sobre(c[1], math.pi + (1 if f < .5 else -1)*1.4, .035)], [.0028, .0028], CORDON1, n=3)
    m.trazo([(mz(a, b, f) + V(0, 0, -.021), -Z) for f in np.linspace(.25, .75, 6)], .0030, .001, R3, 'Pelo')


# ------------------------------------------------------------------------------ cabeza de rana: ojos de rubí arriba, máscara con dientes cosidos, cinta en la frente
HC = V(0, .600, .030); LABIO = -.036
ARRIBA_C = [(-.110, .085, .050, .025), (-.080, .130, .070, .032), (-.040, .155, .082, .036), (0, .160, .082, .036), (.040, .150, .074, .034), (.080, .128, .062, .030),
            (.110, .100, .050, .026), (.132, .070, .038, .020), (.146, .040, .024, .012), (.153, .010, .007, .004)]
ABAJO_C = [(-.095, .115, .055), (-.050, .148, .068), (0, .156, .070), (.050, .146, .064), (.090, .120, .052), (.120, .090, .040), (.140, .054, .026), (.150, .016, .012)]
def ancho_c(z):
    T = np.array(ARRIBA_C); return float(np.interp(z, T[:, 0], T[:, 1]))
def color_cabeza(u, k, c, n):
    if c[1] - HC[1] < LABIO + .008 and n[1] < -.55: return R3
    return piel(c, n)

def cabeza(m):
    m.pieza('Cuello', (0, .525, -.030), 'Cuerpo'); m.pieza('Cabeza', (0, .555, -.040), 'Cuello')
    m.loft([ovalo(HC + V(0, LABIO, z), X, Y, w, a + b, .006, n=44, p=2.15) for z, w, a, b in ARRIBA_C], color_cabeza, 'Piel', jit=.03)
    L = []
    for z in np.linspace(-.085, .150, 12): L.append(HC + V(ancho_c(z)*.985, LABIO - .003 - .008*lim((-.02 - z)/.06), z))
    L = sorted([V(-p[0], p[1], p[2]) for p in L] + [V(0, HC[1] + LABIO - .001, .154)] + L, key=lambda p: p[0])
    m.tubo(L, [.0080]*len(L), mz(R3, NEGRO, .3), n=5, aplana=.7)
    for s in (1, -1): m.gema(HC + V(s*.026, .024, .146), uni(V(s*.3, .6, 1)), .0050, .003, NEGRO, 'Pelo', n=6, aplana=.6)
    # torretas de los ojos, cejas óseas y manchas rojas en la nuca
    for s in (1, -1):
        c = HC + V(s*.095, .072, .060)
        m.loft([ovalo(c + Y*y, X, Z, r, r*.95, n=16, p=2.1) for y, r in ((-.075, .060), (-.045, .066), (-.016, .062), (-.002, .054))], lambda u, k, q, n: piel(q, n), 'Piel', jit=.03)
    for j in range(60):
        x = m.az.uniform(-.16, .16); z = m.az.uniform(-.11, .13)
        if abs(abs(x) - .095) < .065 and abs(z - .060) < .065: continue
        q = m.pegar(['Cabeza'], [HC + V(x, .30, z)], [-Y], .5)[0]
        if q is None or q[1][1] < .15: continue
        r = m.az.uniform(.0035, .0075); m.gema(q[0] - q[1]*r*.3, q[1], r, r*.5, lambda u, k, c, n: mz(N2, N0, max(0.0, float(n[1]))) if ruido(c, 41, 37, 45) < .3 else R1, 'Piel', n=6)
    # mandíbula (debajo de la máscara), con la lengua enrollada
    m.pieza('Mandibula', HC + V(0, LABIO, -.090), 'Cabeza')
    m.loft([ovalo(HC + V(0, LABIO - .004, z), X, Y, min(w, ancho_c(z)*.97), .010, b, n=22, p=2.15) for z, w, b in ABAJO_C], lambda u, k, c, n: R2 if n[1] > .55 else panza(c, n), 'Piel', jit=.03)
    m.loft([ovalo(HC + V(0, LABIO + .002, z), X, Y, w, .010, .004, n=10, p=2.2) for z, w in ((-.050, .040), (-.010, .056), (.040, .046), (.080, .026), (.100, .010))], mz(R1, R2, .3), 'Nuez', jit=.03)
    m.pieza('Buche', HC + V(0, LABIO - .052, .030), 'Mandibula')
    bc = HC + V(0, LABIO - .052, .052)
    m.loft([ovalo(bc + Y*y, X, Z, w, w*.95, w*.7, n=14, p=2.0) for y, w in ((.020, .034), (.008, .054), (-.010, .062), (-.028, .056), (-.044, .040), (-.054, .018), (-.058, .004))], lambda u, k, c, n: mz(PZ0, R2, .35 + .35*math.sin(c[0]*110)**2), 'Piel', jit=.02)
    # la máscara: tela que tapa la boca, con una sonrisa de dientes cosida en rojo. Se baja para usar la lengua.
    m.pieza('Mascara', HC + V(0, LABIO - .070, .040), 'Mandibula')
    S = []
    for z in np.linspace(-.070, .160, 13):
        z = min(z, .148); w = max(.020, ancho_c(z)*1.03 + .004); top = LABIO + .016 - .010*lim((z - .12)/.04); bot = LABIO - .074 + .030*lim((z - .10)/.06)
        S.append(np.array([HC + V(w*math.cos(a), mz(bot, top, .5 + .5*math.sin(a)), z) for a in np.linspace(-math.pi/2, math.pi/2, 9)] + [HC + V(-w*math.cos(a), mz(bot, top, .5 + .5*math.sin(a)), z) for a in np.linspace(math.pi/2, -math.pi/2, 9)]))
    m.loft(S, lambda u, k, q, n: mz(N3, M3, .5 + .4*max(0.0, float(n[1]))), jit=.03)
    for s in (1, -1):          # pliegues de la tela y amarras detrás
        for j in range(3): m.trazo(m.pegar(['Mascara'], [HC + V(s*.30, LABIO - .015 - .015*j, z) for z in (.02, .06, .10)], [V(-s, 0, 0)]*3, .4), .0024, .002, M3, 'Pelo')
        m.tubo([HC + V(s*.140, LABIO - .010, -.060), HC + V(s*.090, LABIO - .010, -.115), HC + V(s*.030, LABIO, -.125)], [.0050]*3, M2, n=4)
    Pz = []; c0 = HC + V(0, LABIO - .030, .010)
    for j in range(17):          # dientes cosidos: zigzag rojo de comisura a comisura
        a = mz(-1.25, 1.25, j/16); d = V(math.sin(a), 0, math.cos(a))
        q = m.pegar(['Mascara'], [c0 + d*.4 + V(0, .013 if j % 2 else -.011, 0)], [-d], .6)[0]
        if q: Pz.append((q[0] + q[1]*.002, q[1]))
    m.trazo(Pz, .0048, .003, CORDON0, 'Pelo')
    for q in Pz[1::2]: m.trazo([(q[0] + V(0, .004, 0), q[1]), (q[0] - V(0, .022, 0), q[1])], .0022, .003, mz(BLANCO, CORDON0, .3), 'Pelo')
    for q in Pz[2:-1:2]: m.trazo([(q[0] - V(0, .004, 0), q[1]), (q[0] + V(0, .022, 0), q[1])], .0022, .003, mz(BLANCO, CORDON0, .3), 'Pelo')


OJO = dict(r=.058)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        c = HC + V(s*.095, .072, .060); e = uni(V(s*.48, .30, .82)); S, N = marco(e, Y); r = OJO['r']
        m.ojo[l] = dict(c=c, e=e, S=S, N=N)
        m.pieza('Ojo' + l, c, 'Cabeza')
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        Q = [np.array([c + dirp(a, TAU*(k + .5)/26)*r for k in range(26)]) for a in (0, 10, 22, 36, 50, 64, 80, 100, 125, 150, 180)]
        def pinta(u, k, x, n_, c=c, e=e, S=S, N=N):
            v = uni(x - c); a = float(np.dot(v, e)); sx, sy = float(np.dot(v, S)), float(np.dot(v, N))
            if a > .42: return mz(OJO1, OJO0, .5 + .5*math.sin(sx*44 + sy*30)) if a < .88 else OJO0
            if a > .34: return OJO2
            return N3
        m.loft(Q, pinta, 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.loft([np.array([c + dirp(a, TAU*(k + .5)/26)*r*1.004 for k in range(26)]) for a in (24, 40, 56, 63)], lambda u, k, x, n_: OJO0 if u < .6 else OJO1, 'Iris', tapas=(False, False), jit=0, jit_p=0)
        pc = c + e*r; m.pieza('Pupila' + l, pc, 'Ojo' + l)
        m.loft([np.array([c + uni(e + (S*math.cos(g)*.30 + N*math.sin(g)*.30)*f)*r*1.010 for g in np.linspace(0, TAU, 16, endpoint=False)]) for f in (1.0, .6, .25)] + [np.array([c + e*r*1.012]*16)], lambda u, k, x, n_: NEGRO, 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.gema(c + uni(e + S*.16 + N*.12)*r*1.02, uni(e + S*.16 + N*.12), .0068, .0008, BLANCO, 'Brillo', n=6)
        m.en('Ojo' + l)
        m.en('Cabeza')
        for a, b_, rr in ((-18, 22, .0100), (14, -12, .0045)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b_))); m.gema(c + d*r*1.02, d, rr, .0010, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.tubo([c + (S*math.cos(g) + N*math.sin(g))*r*.98 - e*r*.10 for g in np.linspace(0, TAU, 21)], [.0060]*21, N3, n=4, tapas=(False, False))
        m.pieza('Parpado' + l, c, 'Cabeza')
        m.loft([np.array([c + (e*math.cos(math.radians(a))*math.cos(math.radians(g)) + S*math.sin(math.radians(g))*math.cos(math.radians(a)) + N*math.sin(math.radians(a)))*r*1.10 for g in np.linspace(-100, 100, 15)]) for a in (205, 180, 155, 132, 112, 96, 84, 76)],
               lambda u, k, x, n_: R2 if u > .9 else piel(x, n_, 1.05), 'Piel', tapas=(False, False), jit=.02, jit_p=0)
        m.pieza('Ceja' + l, c + N*r*1.0 - e*.010, 'Cabeza')          # ceja: una cresta negra con borde rojo, fiera
        P = [c + N*r*.75 + e*r*.70 - S*s*r*.40, c + N*r*1.08 + e*r*.20 - S*s*r*.10, c + N*r*1.05 - e*r*.40 + S*s*r*.30, c + N*r*.75 - e*r*1.00 + S*s*r*.60]
        m.tubo(P, [.009, .015, .014, .007], lambda u, k, q, n_: mz(N3, N1, max(0.0, float(n_[1]))), 'Piel', n=6)
        for l2, s2 in ((l, s),):          # mejillas y comisuras (para las emociones)
            q = HC + V(s*.150, LABIO + .020, -.030); m.pieza('Mejilla' + l, q, 'Cabeza')
            m.loft([ovalo(q + V(s*x, 0, 0), Z, Y, r1, r2, n=12, p=2.0) for x, r1, r2 in ((-.028, .010, .008), (-.016, .034, .026), (0, .042, .032), (.010, .034, .026), (.016, .012, .010))], lambda u, k, qq, n_: piel(qq, n_, 1.05), 'Piel', jit=.03)
            q = HC + V(s*.158, LABIO - .004, -.050); m.pieza('Comisura' + l, q, 'Cabeza')
            m.tubo([q + V(-s*.014, .002, .026), q, q + V(s*.005, -.014, -.012), q + V(s*.003, -.030, -.030)], [.0080, .0090, .0080, .0035], mz(R3, NEGRO, .3), n=6, aplana=.7)


def cinta(m):
    """Cinta en la frente (hachimaki) con la placa de la Hoja Hundida y dos colas largas que flamean."""
    m.en('Cabeza'); hb = HC + V(0, .010, -.020)
    P = []
    for a in np.linspace(0, TAU, 41)[:-1]:
        d = uni(V(math.sin(a), .30*math.cos(a) + .06, math.cos(a)))
        q = m.pegar(['Cabeza'], [hb + d*.4], [-d], .6)[0]
        if q: P.append(q[0] + q[1]*.004)
    if P: P.append(P[0]); m.tubo(P, [.0120]*len(P), lambda u, k, q, n: mz(M2, M1, max(0.0, float(n[1]))), n=5, aplana=.5, tapas=(False, False))
    d = uni(V(0, .36, 1)); q = m.pegar(['Cabeza'], [hb + d*.4], [-d], .6)[0]
    if q:
        p, n_ = q; t_ = uni(np.cross(Y, n_)); p = p + n_*.010
        m.caja(p, t_, uni(Y - n_*np.dot(Y, n_)), n_, (.030, .016, .003), lambda u, k, qq, nn: mz(ACERO1, ACERO0, max(0.0, float(np.dot(nn, n_)))), 'Acero', b=.3)
        for k in range(5):          # la hoja hundida grabada: una hoja con su nervadura, y un tajo
            a = mz(-.9, .9, k/4); m.trazo([(p + n_*.0035, n_), (p + n_*.0035 + t_*.018*math.sin(a) + Y*.012*math.cos(a), n_)], .0016, .001, ACERO2, 'Pelo')
        m.trazo([(p + n_*.0036 - t_*.026 + Y*.012, n_), (p + n_*.0036 + t_*.026 - Y*.012, n_)], .0020, .001, R1, 'Pelo')
        for s in (1, -1): m.gema(p + t_*s*.026 + n_*.003, n_, .0028, .0015, ACERO2, 'Acero', n=5)
    k = HC + V(0, -.020, -.125); m.loft([ovalo(k + Z*z, X, Y, w, w*.8, n=10, p=2.2) for z, w in ((.010, .010), (0, .018), (-.012, .016), (-.018, .006))], M2, jit=.04)
    m.cinta = []
    for s, nm, L in ((1, 'CintaD', .20), (-1, 'CintaI', .17)):
        b = k + V(s*.010, -.006, -.010); m.pieza(nm, b, 'Cabeza'); m.cinta.append(nm)
        m.mechon(b, uni(V(s*.45, -.9, -1)), L, .024, .003, M1, M2, arriba=uni(V(-s, .3, 0)), dobla=V(s*.03, -.05, 0), perfil=((0, .8), (.3, 1), (.86, 1), (.9, .6), (1, .9)), quilla=.3)
        for f in (.88, .94): m.trazo(m.pegar([nm], [b + uni(V(s*.35, -.6, -1))*L*f + V(s*.04*f, .2, 0)], [-Y], .4), .0030, .002, R1, 'Pelo')


# ------------------------------------------------------------------------------ brazos largos con vendas, hombrera de escarabajo, manos de dedos largos
def brazos(m):
    m.brazo = {}; m.mano = {}
    for l, s in (('D', 1), ('I', -1)):
        S_ = V(s*.170, .465, .010); E = S_ + V(s*.045, -.115, .040); W = E + V(s*.008, -.095, .070)
        m.brazo[l] = dict(S=S_, E=E, W=W)
        m.pieza('Brazo' + l, S_, 'Cuerpo')
        m.hueso(S_ + V(-s*.010, .018, 0), E, [(-.15, .046, .048, .044), (.30, .048, .050, .046), (.80, .038, .040, .036), (1.05, .034, .036, .034)], lambda u, k, c, n: piel(c, n), 'Piel', n=16)
        d1 = uni(E - S_); S1, N1_ = marco(d1, V(s, 0, 0))
        m.loft([ovalo(S_ + d1*z, S1, N1_, r, r, n=14, p=2.2) for z, r in ((-.020, .052), (.010, .060), (.040, .056), (.055, .050))], lambda u, k, c, n: tela(c, n), jit=.03)          # manga corta
        if l == 'I':          # hombrera de caparazón de escarabajo, roja con negro, amarrada
            m.pieza('Hombrera', S_ + V(-s*.0, .025, 0), 'Brazo' + l); c = S_ + V(s*.020, .028, .004)
            m.loft([ovalo(c + uni(V(s, .8, 0))*y, Z, uni(np.cross(uni(V(s, .8, 0)), Z)), rr, rr*.85, n=16, p=2.0) for y, rr in ((-.012, .070), (0, .074), (.016, .066), (.030, .046), (.038, .020), (.041, .004))],
                   lambda u, k, q, n: ESC2 if abs(float(np.dot(q - c, Z))) < .004 else (mz(ESC1, ESC0, max(0.0, float(n[1]))) if ruido(q, 70, 70, 70) < .4 else ESC2), 'Nuez', jit=.02)
            for z in (-.04, .04): m.gema(c + uni(V(s, .8, 0))*.036 + Z*z*.6, uni(V(s, .8, 0)), .004, .003, BLANCO, 'Brillo', n=5)
            m.tubo([c + V(-s*.050, -.010, .050), S_ + V(-s*.10, -.040, .080), sobre(.40, -.6, .035)], [.0030]*3, CORDON1, n=4)
        m.pieza('Codo' + l, E, 'Brazo' + l); d0 = uni(W - E); S0, N0_ = marco(d0, V(s, 0, 0))
        m.hueso(E, W, [(.0, .032, .034, .030), (.40, .036, .038, .034), (1.0, .024, .026, .024)], lambda u, k, c, n: piel(c, n), 'Piel', n=14)
        for j in range(5):          # vendas de tela oscura en espiral, con cordón rojo
            f = .30 + .13*j; q = mz(E, W, f); r = mz(.038, .027, f) + .002
            m.tubo([q + (S0*math.cos(a) + N0_*math.sin(a))*r + d0*.012*a/TAU for a in np.linspace(0, TAU, 12)], [.0058]*12, VENDA0 if j % 2 else VENDA1, n=4, tapas=(False, False))
        q = mz(E, W, .86); m.tubo([q + (S0*math.cos(a) + N0_*math.sin(a))*.028 for a in np.linspace(0, TAU, 12)], [.0026]*12, CORDON0, n=3, tapas=(False, False))
        m.pieza('Mano' + l, W, 'Codo' + l); d = d0; S2, N2_ = marco(d, V(s, 0, 0))
        m.loft([ovalo(W + d*z, S2, N2_, w, w*.5, w*.5, n=12, p=2.2) for z, w in ((-.006, .020), (.012, .027), (.028, .029), (.038, .023))], lambda u, k, c, n: piel(c, n), 'Piel', jit=.03)
        m.mano[l] = dict(W=W, d=d, S=S2, N=N2_)
        m.pieza('Dedos' + l, W + d*.034, 'Mano' + l)
        for j in range(4):
            f = (j - 1.5)/1.5; b = W + d*.036 + S2*f*.020; dd = uni(d + S2*f*.28 - N2_*.30); L = .052 - .009*abs(f)
            m.tubo([b, b + dd*L*.5, b + dd*L - N2_*.010], [.0060, .0050, .0044], lambda u, k, c, n: piel(c, n), 'Piel', n=6)
            m.gema(b + dd*(L + .004) - N2_*.012, uni(dd - N2_*.5), .0078, .004, YEMA, 'Nuez', n=7)
        b = W + d*.010 + S2*(-.028); m.pieza('Pulgar' + l, b, 'Mano' + l); dd = uni(d - S2*.9 - N2_*.3); m.tubo([b, b + dd*.030], [.0060, .0050], lambda u, k, c, n: piel(c, n), 'Piel', n=6)
        m.gema(b + dd*.034, dd, .0070, .004, YEMA, 'Nuez', n=7)


# ------------------------------------------------------------------------------ la kusarigama: hoz de mango con cordón rojo, cadena y una piedra de río de pesa
def hoz(m):
    W = m.brazo['D']['W']; md = m.mano['D']; g = W + md['d']*.024 - md['N']*.006
    m.pieza('Hoz', g, 'Sapo'); m.hoz = dict(g=g)
    x, z = g[0], g[2]; a, b = V(x, g[1] - .060, z), V(x, g[1] + .170, z)
    m.tubo([a, mz(a, b, .5), b], [.0120, .0115, .0125], lambda u, k, q, n: mz(MADERA1, MADERA0, max(0.0, float(n[0]))), n=8)
    for y in np.linspace(g[1] - .040, g[1] + .060, 14):          # empuñadura con cordón rojo cruzado
        m.tubo([V(x + .0128*math.cos(t), y + .004*math.sin(t*2), z + .0128*math.sin(t)) for t in np.linspace(0, TAU, 9)], [.0026]*9, CORDON0 if int((y - g[1])*300) % 2 else CORDON1, n=3, tapas=(False, False))
    m.tubo([a + V(0, -.004, 0), a + V(0, .008, 0)], [.0150, .0145], ACERO2, 'Acero', n=8)
    m.tubo([a + V(0, -.018, 0) + V(.010*math.cos(t), .010*math.sin(t), 0) for t in np.linspace(0, TAU, 11)], [.0030]*11, ACERO2, 'Acero', n=4, tapas=(False, False))          # argolla
    m.hoz['pomo'] = a + V(0, -.028, 0)
    c = b + V(0, .004, 0)          # la hoja: curva hacia adelante y abajo, filo con brillo rojo
    m.tubo([c + V(0, -.012, 0), c + V(0, .014, 0)], [.0150, .0140], ACERO2, 'Acero', n=8)
    P = [c + V(0, .006, .006), c + V(0, .016, .050), c + V(0, .012, .095), c + V(0, -.004, .132), c + V(0, -.028, .154), c + V(0, -.050, .160)]
    S = []
    for i, p in enumerate(P):
        f = i/(len(P) - 1); w = .022*(1 - .9*f**1.4) + .002; d = uni(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); up = uni(np.cross(X, d)); up = up if up[1] > -.2 else -up
        S.append(np.array([p + up*w, p + X*.0045, p - up*w*.15 + X*.0008, p - up*w*.30, p - up*w*.15 - X*.0008, p - X*.0045]))
    m.loft(S, lambda u, k, q, n: R1 if k in (2, 3, 4) and u > .1 else mz(ACERO1, ACERO0, max(0.0, abs(float(n[0])))), 'Acero', jit=.02)
    m.trazo([(mz(P[1], P[3], f) + V(.0048, .006, 0), X) for f in np.linspace(0, 1, 5)], .0018, .0005, ACERO2, 'Pelo')          # grabado en la hoja
    # la pesa: una piedra de río amarrada con cordón, con una púa
    W2 = m.brazo['I']['W']; mi = m.mano['I']; pc = W2 + mi['d']*.030 - mi['N']*.020
    m.pieza('Pesa', pc, 'Sapo'); m.pesa = dict(c=pc)
    m.loft([ovalo(pc + Y*y, X, Z, r, r*.85, n=12, p=2.0) for y, r in ((-.024, .006), (-.018, .018), (-.004, .026), (.010, .024), (.020, .014), (.025, .004))], lambda u, k, q, n: mz(PIEDRA1, PIEDRA0, .5 + .5*float(n[1])), 'Pelo', jit=.08)
    for t0 in (0, .9): m.tubo([pc + V(.026*math.cos(t), .010*math.sin(t*2) + .002, .022*math.sin(t)) for t in np.linspace(0, TAU, 13)], [.0026]*13, CORDON1, n=3, tapas=(False, False))
    m.tubo([pc + V(0, .024, 0), pc + V(0, .036, 0)], [.0040, .0030], ACERO2, 'Acero', n=5)
    m.pesa['ojal'] = pc + V(0, .036, 0)
    for k in range(2):          # la cadena: dos tramos de 1 hacia +y que el clip estira entre el pomo y la pesa
        o = V(0, .40, 0); m.pieza(f'Cadena{k}', o, 'Sapo', escala=.002)
        for j in range(16):
            y = j/16; q = o + V(0, y + .03, 0); a_ = math.pi/2*(j % 2)
            m.tubo([q + V(.008*math.cos(a_ + t), .022*math.sin(t), .008*math.sin(a_ + t)*0 + .008*math.cos(t)*(j % 2)) for t in np.linspace(0, TAU, 9)], [.0026]*9, ACERO1, 'Acero', n=3, tapas=(False, False))


# ------------------------------------------------------------------------------ patas largas y potentes: pantalón a la rodilla, vendas, pies palmeados con yemas rojas
def patas(m):
    m.pata = {}
    for l, s in (('D', 1), ('I', -1)):
        H = V(s*.085, .200, -.020); K = V(s*.168, .150, .092); A = V(s*.108, .054, -.032); T = V(s*.128, .010, .165)
        m.pata[l] = dict(H=H, K=K, A=A)
        m.pieza('Muslo' + l, H, 'Cuerpo')
        m.hueso(H, K, [(-.15, .060, .066, .062), (.30, .064, .070, .064), (.75, .050, .054, .050), (1.08, .036, .038, .036)], lambda u, k, c, n: piel(c, n), 'Piel', n=18)
        m.hueso(H, K, [(-.15, .068, .074, .070), (.30, .072, .078, .072), (.70, .060, .064, .058), (.86, .052, .056, .050)], lambda u, k, c, n: tela(c, n), n=16, tapas=(False, False))          # pantalón
        q = mz(H, K, .86); dd = uni(K - H); S9, N9 = marco(dd, Y)
        m.tubo([q + (S9*math.cos(a) + N9*math.sin(a))*.056 for a in np.linspace(0, TAU, 15)], [.0050]*15, M3, n=4, tapas=(False, False))
        if l == 'D':          # funda de kunai amarrada al muslo
            p = mz(H, K, .45) + V(s*.072, .004, .0); m.pieza('Funda', p, 'Muslo' + l)
            m.caja(p, uni(V(0, .2, 1)), Y, X*s, (.032, .022, .008), lambda u, k, q, n: mz(MADERA1, MADERA0, .5), b=.3)
            for f in (-.6, .6): m.tubo([p + V(-s*.075, .002, .0) + V(0, 0, .045*f) + V(.075*math.cos(a)*s, 0, .07*math.sin(a)) for a in np.linspace(-1.2, 1.2, 7)], [.0028]*7, CORDON1, n=3)
            for j in range(2):
                b = p + V(s*.010, .020, -.012 + .022*j); m.tubo([b, b + V(0, .040, .004)], [.0050, .0042], lambda u, k, q, n: mz(CORTEZA1, CORTEZA0, u), n=6)
                m.tubo([b + V(0, .040, .004) + V(.006*math.cos(a), .004*math.sin(a), .006*math.sin(a)) for a in np.linspace(0, TAU, 9)], [.0016]*9, CORDON0, n=3, tapas=(False, False))
        for j in range(10):
            f = .15 + .55*m.az.random(); g = m.az.uniform(0, TAU); o = S9*math.cos(g) + N9*math.sin(g)
            if o[1] < -.3: continue
            m.gema(mz(H, K, 1.0) + o*.040 - dd*.03*f, o, .0045, .0025, R1, 'Piel', n=5)
        m.pieza('Pierna' + l, K, 'Muslo' + l)
        m.hueso(K, A, [(-.10, .034, .036, .034), (.5, .028, .030, .028), (1.05, .020, .022, .020)], lambda u, k, c, n: piel(c, n), 'Piel', n=14)
        d2 = uni(A - K); S2, N2_ = marco(d2, Z)
        for j in range(5):          # vendas de canilla con cordón rojo cruzado
            f = .25 + .13*j; q = mz(K, A, f); r = mz(.034, .022, f) + .003
            m.tubo([q + (S2*math.cos(a) + N2_*math.sin(a))*r + d2*.010*a/TAU for a in np.linspace(0, TAU, 12)], [.0055]*12, VENDA0 if j % 2 else VENDA1, n=4, tapas=(False, False))
        for f0, f1 in ((.25, .75), (.75, .25)): m.tubo([mz(K, A, mz(f0, f1, u)) + (S2*math.cos(u*TAU) + N2_*math.sin(u*TAU))*(mz(.034, .022, mz(f0, f1, u)) + .007) for u in np.linspace(0, 1, 9)], [.0022]*9, CORDON0, n=3)
        m.pieza('Pie' + l, A, 'Pierna' + l)
        h = V(A[0], .016, A[2] - .010)
        m.loft([ovalo(mz(h, T, u) + V(0, .005*math.sin(math.pi*u), 0), X, Y, w, a, .009, n=10, p=2.2) for u, w, a in ((-.08, .013, .012), (.15, .024, .020), (.50, .026, .014), (.78, .024, .009), (.86, .019, .007))], lambda u, k, c, n: piel(c, n), 'Piel', jit=.03)
        m.hueso(A, h + V(0, .012, .010), [(-.2, .020, .022, .020), (1.0, .018, .022, .018)], N2, 'Piel', n=8)
        D = []
        for j in range(5):
            f = (j - 2)/2; b = mz(h, T, .76) + V(f*.020, -.003, 0); dd = uni(V(f*.6 + s*.08, -.05, 1)); L = .066 - .012*abs(f) + (.012 if j == 3 - s else 0)
            P = [b, b + dd*L*.5, b + dd*L - V(0, .004, 0)]; D.append(P)
            m.tubo(P, [.0056, .0048, .0042], lambda u, k, c, n: piel(c, n), 'Piel', n=5)
            m.gema(P[-1] + dd*.006, dd, .0076, .004, YEMA, 'Nuez', n=7)
        for a_, b_ in zip(D, D[1:]):
            Q = np.array([a_[0], a_[1] + (a_[2] - a_[1])*.7, b_[1] + (b_[2] - b_[1])*.7, b_[0]])
            m.loft([Q + V(0, .0016, 0), Q - V(0, .0016, 0)], mz(R2, R3, .4), tapas=(True, True), jit=.03)


# ------------------------------------------------------------------------------ cinturón: bombas de hongo, bolsita de shurikens y el renacuajo aprendiz
def equipo_cinto(m):
    m.en('Cuerpo')
    m.bombas = []
    for j, g in enumerate((-1.25, -1.55)):          # bombas de humo: hongos bejín con mecha roja
        p = sobre(.270, g, .052); m.pieza(f'Bomba{j}', p, 'Sapo'); m.bombas.append(p)
        c = p + V(0, -.024, 0)
        m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2.0) for y, r in ((-.022, .006), (-.016, .018), (-.002, .024), (.012, .021), (.020, .012), (.023, .004))], lambda u, k, q, n: mz(HONGO1, HONGO0, .4 + .5*float(n[1])), jit=.05)
        for k in range(6): a = TAU*k/6 + j; m.gema(c + V(math.cos(a)*.020, .006, math.sin(a)*.020), uni(V(math.cos(a), .6, math.sin(a))), .0030, .0015, HONGO1, 'Pelo', n=4)
        m.tubo([c + V(0, .022, 0), c + V(.004, .034, .002), c + V(.010, .040, .004)], [.0020, .0018, .0016], CORDON0, n=3)
        m.gema(c + V(.010, .042, .004), Y, .0030, .003, rgb('#ffb040'), 'FxSol', n=5)
        m.en('Cuerpo'); m.tubo([p, p + V(0, .010, 0)], [.0024, .0024], CORDON1, n=3)
    # bolsita de shurikens de hoja, atrás a la derecha
    p = sobre(.262, 2.2, .050); n_ = normal_t(.262, 2.2); t_ = uni(np.cross(Y, n_))
    m.loft([biselada(p + n_*z, t_, Y, .026*f, .030*f, b=.5) for z, f in ((-.010, .9), (.004, 1.0), (.014, .95), (.018, .8))], lambda u, k, q, n: mz(MADERA1, MADERA0, .5), jit=.04)
    m.caja(p + Y*.026 + n_*.014, t_, Y, n_, (.028, .010, .004), MADERA2, b=.4)
    for k in range(3): a = -.5 + .5*k; m.gema(p + Y*.034 + t_*.012*(k - 1) + n_*.006, uni(Y + t_*a), .014, .002, HOJA1, 'Pelo', n=4, arriba=n_)
    # el renacuajo aprendiz en su bola de agua, colgado adelante a la izquierda
    p = sobre(.250, -.62, .040); m.pieza('Aprendiz', p, 'Cuerpo'); c = p + V(-.004, -.046, .010); m.aprendiz = dict(c=c)
    m.tubo([p, c + V(0, .030, 0)], [.0020, .0020], CORDON1, n=3)
    m.tubo([c + V(0, .028, 0), c + V(0, .036, 0)], [.0090, .0085], MADERA1, n=8)
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=14, p=2.0) for y, r in ((-.030, .004), (-.024, .020), (-.010, .030), (.006, .030), (.020, .022), (.028, .010))], mz(VIDRIO, AGUA0, .5), 'FxAgua', jit=0, jit_p=0)
    m.gema(c + V(-.014, .012, .024), uni(V(-.4, .4, 1)), .0050, .001, BLANCO, 'Brillo', n=5)
    m.pieza('Renacuajo', c, 'Aprendiz')
    m.loft([ovalo(c + Z*z, X, Y, w, w*.85, n=9, p=2.1) for z, w in ((-.006, .003), (-.002, .008), (.006, .010), (.012, .007), (.015, .002))], lambda u, k, q, n: mz(N2, N0, max(0.0, float(n[1]))), 'Nuez', jit=.04)
    m.mechon(c + Z*-.004, -Z, .022, .006, .0012, N1, N0, arriba=Y, perfil=((0, .6), (.5, 1), (1, .1)), quilla=.2)
    m.tubo([c + V(.0105*math.cos(a), .004 + .002*math.sin(a), .006 + .0105*math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 9)], [.0018]*9, CORDON0, n=3)          # su cintita roja
    for s_ in (1, -1): m.gema(c + V(s_*.006, .005, .010), uni(V(s_, .4, .5)), .0026, .002, BLANCO, 'Brillo', n=5)


# ------------------------------------------------------------------------------ efectos escondidos
FX = dict(Humo=10, Hoja=10, Shuriken=5, Kunai=4, Veneno=6, Destello=3, Polvo=4, Estrella=3, Gota=6)
def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Sapo', escala=.002)
    for i in range(FX['Humo']):          # humo de bomba: violáceo y espeso
        chico(f'FxHumo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=10, p=2) for y, r in ((-.060, .016), (-.040, .050), (.002, .066), (.040, .048), (.060, .014))], mz(HUMO0, HUMO1, .5*(i % 2)), jit=.06)
        for k in range(3): a = TAU*k/3 + i; m.gema(o + V(math.cos(a)*.048, .01, math.sin(a)*.048), uni(V(math.cos(a), .3, math.sin(a))), .016, .010, mz(HUMO0, BLANCO, .25), 'Pelo', n=5)
    for i in range(FX['Hoja']):          # hojas del torbellino y de la meditación
        chico(f'FxHoja{i}'); d = uni(V(1, .1*(i % 3), .2)); L = .060 + .010*(i % 2)
        m.mechon(o - d*L*.5, d, L, .020, .0025, HOJA0 if i % 2 else HOJA1, HOJA2, arriba=Y, dobla=Y*.006, perfil=((0, .2), (.3, .9), (.6, 1), (1, .05)), quilla=.5)
        m.trazo([(o - d*L*.45 + Y*.003, Y), (o + d*L*.45 + Y*.003, Y)], .0014, .0008, HOJA2, 'Pelo')
    for i in range(FX['Shuriken']):          # shuriken de hoja de nenúfar con filo de acero
        chico(f'FxShuriken{i}')
        for k in range(4):
            a = TAU*k/4; d = V(math.cos(a), math.sin(a), 0); t_ = V(-math.sin(a), math.cos(a), 0)
            m.loft([np.array([o + d*.012 - t_*.016, o + d*.012 + t_*.016 + Z*.003, o + d*.064 + t_*.004, o + d*.012 - t_*.016 - Z*.003][:4])] + [np.array([o + d*.012 - t_*.016, o + d*.012 + t_*.016 - Z*.003, o + d*.064 + t_*.004 - Z*.0001, o + d*.012 - t_*.016 + Z*.003])], HOJA1, tapas=(True, True), jit=0) if False else None
            m.mechon(o + d*.010, d, .060, .020, .0030, HOJA0, ACERO0, arriba=Z, dobla=t_*.010, perfil=((0, 1), (.5, .7), (1, .0)), quilla=1.0, punta='Acero')
        m.gema(o, Z, .016, .006, ACERO2, 'Acero', n=8); m.gema(o, Z, .006, .008, R1, 'Pelo', n=6)
    for i in range(FX['Kunai']):          # kunai de espina de cardo, con cordón rojo
        chico(f'FxKunai{i}')
        m.tubo([o + V(0, -.050, 0), o + V(0, -.004, 0)], [.0050, .0055], lambda u, k, q, n: mz(CORTEZA1, CORTEZA0, u), n=6)
        m.tubo([o + V(0, -.004, 0), o + V(0, .030, 0), o + V(0, .070, 0)], [.0120, .0085, .0002], lambda u, k, q, n: mz(ACERO1, ACERO0, max(0.0, float(n[0]))), 'Acero', n=4, aplana=.35, arriba=Z)
        m.tubo([o + V(0, -.058, 0) + V(.008*math.cos(a), .008*math.sin(a), 0) for a in np.linspace(0, TAU, 11)], [.0020]*11, CORDON0, n=3, tapas=(False, False))
    for i in range(FX['Veneno']):          # niebla venenosa: rosado y morado
        chico(f'FxVeneno{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=10, p=2) for y, r in ((-.055, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .012))], mz(VENENO0, VENENO1, .5*(i % 2)), 'FxMorado', jit=.06)
        for k in range(3): a = TAU*k/3 + i; m.gema(o + V(math.cos(a)*.040, .03, math.sin(a)*.040), Y, .010, .008, R1, 'FxRojo', n=5)
    for i in range(FX['Destello']):
        chico(f'FxDestello{i}')
        for k in range(8):
            a = TAU*k/8 + .2*i; d = V(math.cos(a), math.sin(a), 0); L = .11 if k % 2 == 0 else .07
            m.mechon(o, d, L, .016, .003, BLANCO, rgb('#ffd0c0'), arriba=Z, perfil=((0, .5), (.25, 1), (1, .0)), quilla=1.0, mat='Brillo')
        m.gema(o, Z, .028, .010, BLANCO, 'Brillo', n=10)
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=8, p=2) for y, r in ((-.050, .012), (-.030, .042), (.002, .052), (.030, .038), (.048, .012))], mz(rgb('#7a7062'), rgb('#4e4a40'), .5*(i % 2)), jit=.06)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat in ((.090, .036, .022, 'FxRojo'), (.050, .022, .030, 'Brillo')):
            A = [V(math.cos(TAU*k/10), math.sin(TAU*k/10), 0)*(r1 if k % 2 == 0 else r2) for k in range(10)]
            for s in (1, -1):
                for k in range(10): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % 10]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Gota']):
        chico(f'FxGota{i}'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.014, .002), (-.010, .010), (.000, .012), (.010, .008), (.022, .001))], AGUA0 if i % 2 else AGUA1, 'FxAgua', jit=.03)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo')
    chico('FxMarca')
    m.tubo([o + V(.30*math.sin(a), .006, .30*math.cos(a)) for a in np.linspace(0, TAU, 33)], [.012]*33, BLANCO, 'FxRojo', n=4, tapas=(False, False))
    for k in range(4):          # la marca es la hoja hundida: cuatro tajos
        a = TAU*k/4 + .4; m.tubo([o + V(.08*math.sin(a), .006, .08*math.cos(a)), o + V(.26*math.sin(a + .3), .006, .26*math.cos(a + .3))], [.012, .002], BLANCO, 'FxRojo', n=4)
    chico('FxOnda')
    m.loft([np.array([o + V(math.cos(TAU*k/20)*r, y, math.sin(TAU*k/20)*r) for k in range(20)]) for r, y in ((.30, 0), (.36, .04), (.42, .02), (.45, 0))], lambda u, k, q, n: mz(rgb('#7a7062'), rgb('#4e4a40'), u), jit=.08, tapas=(False, False))
    chico('FxTajo')          # el arco rojo de la hoz
    Q = []
    for j in range(12): a = mz(-1.5, 1.5, j/11); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/11); Q.append(np.array([o + d*(.60 + .040*f), o + d*.58 + V(0, .018*f, 0), o + d*(.60 - .080*f), o + d*.58 - V(0, .018*f, 0)]))
    m.loft(Q, BLANCO, 'FxRojo', jit=0, jit_p=0)
    chico('FxTajo2')          # un segundo arco, más fino, para los combos
    Q = []
    for j in range(12): a = mz(-1.3, 1.3, j/11); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/11); Q.append(np.array([o + d*(.50 + .025*f), o + d*.49 + V(0, .010*f, 0), o + d*(.50 - .050*f), o + d*.49 - V(0, .010*f, 0)]))
    m.loft(Q, BLANCO, 'Brillo', jit=0, jit_p=0)
    chico('FxTronco')          # el tronco de la sustitución, con la máscara pintada
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2.2) for y, r in ((-.16, .060), (-.14, .066), (.10, .062), (.14, .058), (.15, .040))], lambda u, k, q, n: mz(CORTEZA1, CORTEZA0, .5 + .5*math.sin(q[1]*80 + q[0]*30)) if n[1] < .6 else PAPEL1, jit=.08)
    for k in range(6): a = TAU*k/6; m.trazo([(o + V(math.cos(a)*.064, -.12, math.sin(a)*.064), V(math.cos(a), 0, math.sin(a))), (o + V(math.cos(a)*.064, .09, math.sin(a)*.064), V(math.cos(a), 0, math.sin(a)))], .004, .004, CORTEZA1, 'Pelo')
    m.loft([ovalo(o + V(0, .03, .062) + Z*z, X, Y, w, w*.5, n=12, p=2) for z, w in ((0, .055), (.004, .050))], M2, jit=0)
    for k in range(7): m.trazo([(o + V(-.04 + .013*k, .03 + (.006 if k % 2 else -.006), .067), Z)], .003, .002, CORDON0, 'Pelo') if False else None
    m.trazo([(o + V(-.040 + .0133*k, .030 + (.008 if k % 2 else -.008), .067), Z) for k in range(7)], .0030, .002, CORDON0, 'Pelo')
    chico('FxLengua')
    m.tubo([o + V(0, y, 0) for y in np.linspace(0, 1, 9)], [.018, .016, .015, .014, .014, .014, .014, .015, .017], lambda u, k, q, n: mz(R1, R2, .3 + .3*math.sin(u*40)), 'Piel', n=8)
    chico('FxPunta')          # punta de la lengua con un kunai amarrado
    m.loft([ovalo(o + Y*y, X, Z, r, r*.9, n=10, p=2) for y, r in ((-.026, .008), (-.016, .026), (.000, .030), (.016, .024), (.026, .008))], R1, 'Piel', jit=.03)
    m.tubo([o + V(0, .010, 0), o + V(0, .050, 0), o + V(0, .090, 0)], [.0110, .0080, .0002], ACERO0, 'Acero', n=4, aplana=.35, arriba=Z)
    chico('FxEstela')          # líneas de velocidad
    for k in range(5):
        a = TAU*k/5; m.mechon(o + V(math.cos(a)*.06, math.sin(a)*.06, 0), -Z, .40 + .08*(k % 2), .006, .002, BLANCO, BLANCO, arriba=V(math.cos(a), math.sin(a), 0), perfil=((0, 1), (1, 0)), mat='Brillo')
    chico('FxGarza')          # silueta de garza (le tiene pánico)
    m.loft([ovalo(o + Z*z, X, Y, w, w*1.2, n=10, p=2) for z, w in ((-.10, .006), (-.06, .030), (.0, .040), (.05, .026), (.08, .008))], rgb('#cfd4dc'), jit=.04)
    m.tubo([o + V(0, .02, .06), o + V(0, .10, .08), o + V(0, .15, .06), o + V(0, .16, .10)], [.010, .008, .010, .008], rgb('#cfd4dc'), n=6)
    m.tubo([o + V(0, .16, .10), o + V(0, .15, .18)], [.006, .0006], rgb('#e8b030'), 'Nuez', n=5)
    for s in (1, -1): m.tubo([o + V(s*.012, -.03, -.01), o + V(s*.014, -.20, -.01)], [.003, .003], rgb('#e8b030'), n=4)
    m.gema(o + V(.008, .158, .105), X, .004, .002, NEGRO, 'Pelo', n=5)
    for i in range(3): clon(m, i)
    chico('FxLuna')          # luna roja (la Caída de la luna)
    Q = []
    for a in np.linspace(-2.5, 2.5, 26):
        po = o + V(math.cos(a), math.sin(a), 0)*.34; ce = V(.15, 0, 0); r2 = .30; ang = math.atan2(math.sin(a)*.34, math.cos(a)*.34 - .15)
        pi_ = o + ce + V(math.cos(ang), math.sin(ang), 0)*r2
        if np.linalg.norm(pi_ - o) > .34: pi_ = po
        Q.append(np.array([po + Z*.01, pi_ + Z*.01, pi_ - Z*.01, po - Z*.01]))
    m.loft(Q, BLANCO, 'FxRojo', jit=0, jit_p=0)
    chico('FxHojota')          # hoja grande de nenúfar para esconderse
    m.tubo([o + V(0, -.40, 0), o + V(.01, -.10, .01), o + V(0, .02, 0)], [.010, .009, .008], HOJA2, n=6)
    m.loft([np.array([o + V(math.cos(a)*r*1.0, .20 + math.sin(a)*r*1.1, .02*math.cos(a*2) - .03*(r/.26)) for a in np.linspace(.12, TAU - .12, 30)]) for r in (.002, .10, .20, .26)], lambda u, k, q, n: mz(HOJA2, HOJA0, .3 + .6*u) if ruido(q, 40, 40, 40) < .5 else HOJA1, jit=.02, tapas=(False, False))
    for k in range(9): a = .4 + (TAU - .8)*k/8; m.trazo([(o + V(0, .20, -.004), Z), (o + V(math.cos(a)*.24, .20 + math.sin(a)*.26, -.02), Z)], .0030, .002, HOJA2, 'Pelo')
    chico('FxCorte')          # corte en X, rojo
    for s_ in (1, -1): m.mechon(o + V(-.24, -.24*s_, 0), uni(V(1, s_, 0)), .68, .030, .004, BLANCO, BLANCO, arriba=Z, perfil=((0, 0), (.5, 1), (1, 0)), quilla=1.0, mat='FxRojo')
    chico('FxZzz')
    for k, (dx, dy, w) in enumerate(((0, 0, .030), (.04, .06, .040), (.09, .14, .050))):
        q = o + V(dx, dy, 0); m.tubo([q + V(-w, w, 0), q + V(w, w, 0), q + V(-w, -w, 0), q + V(w, -w, 0)], [.006]*4, BLANCO, 'Brillo', n=4)
    emociones(m)


def clon(m, i):
    """Clon de sombra: la silueta del sapo hecha de humo negro y morado, con los ojos rojos y la hoz; se deshace en jirones por abajo."""
    o = V(0, .40, 0); m.pieza(f'FxClon{i}', o, 'Sapo', escala=.002); b = o - V(0, .40, 0)
    oscuro = lambda u, k, q, n: mz(mz(N3, VENENO1, .35), HUMO1, .3 + .4*max(0.0, float(n[1])))
    m.loft([ovalo(b + V(0, y, medida(y)[3]), X, Z, medida(y)[0]*1.04, medida(y)[1]*1.04, medida(y)[2]*1.04, n=20, p=2.1) for y in np.linspace(.20, .53, 9)], oscuro, 'FxMorado', jit=.05)
    m.loft([ovalo(b + HC + V(0, LABIO, z), X, Y, w*1.03, a + bb, .060, n=20, p=2.1) for z, w, a, bb in ARRIBA_C[::2] + ARRIBA_C[-1:]], oscuro, 'FxMorado', jit=.05)
    for s in (1, -1):
        c = b + HC + V(s*.095, .072, .060); m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.06, .060), (-.02, .064), (.01, .050), (.03, .010))], oscuro, 'FxMorado', jit=.04)
        m.gema(c + uni(V(s*.48, .30, .82))*.060, uni(V(s*.48, .30, .82)), .032, .010, R1, 'FxRojo', n=10)
        m.tubo([b + V(s*.17, .47, .01), b + V(s*.22, .37, .08), b + V(s*.20, .30, .16)], [.040, .032, .024], oscuro, 'FxMorado', n=8)
        m.tubo([b + V(s*.09, .22, 0), b + V(s*.17, .15, .09), b + V(s*.11, .05, -.03), b + V(s*.13, .01, .14)], [.050, .040, .025, .018], oscuro, 'FxMorado', n=8)
        for k in range(3): m.mechon(b + V(s*(.05 + .05*k), .20, -.04*k), uni(V(s*.3, -1, -.4)), .14, .040, .006, mz(N3, VENENO1, .4), HUMO1, arriba=Z, perfil=((0, 1), (1, 0)), mat='FxMorado')
    g = b + V(.20, .30, .16); m.tubo([g + V(0, -.06, 0), g + V(0, .17, 0)], [.010, .010], N3, n=6)
    m.mechon(g + V(0, .17, 0), uni(V(0, .3, 1)), .16, .022, .004, mz(N3, VENENO1, .3), R1, arriba=Y, dobla=V(0, -.04, 0), perfil=((0, 1), (1, 0)), quilla=1.0, mat='FxRojo')


def emociones(m):
    def fx(n, p): m.pieza(n, p, 'Sapo', escala=.002)
    for l, s in (('D', 1), ('I', -1)):
        E_ = m.ojo[l]; c, e, S, N = E_['c'], E_['e'], E_['S'], E_['N']; r = OJO['r']; f0 = c + e*r*1.12
        fx('FxFeliz' + l, f0); m.tubo([f0 + S*r*.55*math.cos(a) + N*r*.45*math.sin(a) - N*r*.12 for a in np.linspace(.15, math.pi - .15, 9)], [.0060]*9, BLANCO, 'Brillo', n=5)
        fx('FxX' + l, f0)
        for k in (1, -1): m.tubo([f0 - S*r*.45 - N*r*.45*k, f0 + S*r*.45 + N*r*.45*k], [.0065, .0065], BLANCO, 'Brillo', n=5)
        fx('FxEspiral' + l, f0); m.tubo([f0 + (S*math.cos(a) + N*math.sin(a))*r*.62*a/(TAU*2.2) + e*.001*a for a in np.linspace(.2, TAU*2.2, 26)], [.0040]*26, BLANCO, 'Brillo', n=4)
        q = c + N*(-r*.55) + e*r*.75 + S*s*r*.15; fx('FxLagrima' + l, q)
        m.tubo([q, q + V(s*.010, -.030, .006), q + V(s*.016, -.065, .004), q + V(s*.018, -.090, .000)], [.0080, .0090, .0100, .0060], AGUA0, 'FxAgua', n=6)
        q = HC + V(s*.122, LABIO + .042, .050); fx('FxRubor' + l, q)
        m.loft([ovalo(q + uni(V(s, .1, .5))*y, Z, Y, rr, rr*.6, n=12, p=2) for y, rr in ((-.002, .024), (.003, .026), (.005, .016))], rgb('#ff7090'), 'FxRojo', jit=0, jit_p=0)
        q = HC + V(s*.175, .055, -.020); fx('FxSudor' + l, q)
        m.loft([ovalo(q + Y*y, X, Z, rr, rr, n=10, p=2) for y, rr in ((.026, .001), (.016, .008), (0, .016), (-.012, .014), (-.018, .004))], AGUA0, 'FxAgua')
    q = HC + V(.110, .150, .020); fx('FxVena', q)
    for k in range(4):
        a = TAU*k/4 + math.pi/4; cc = q + V(math.cos(a)*.022, math.sin(a)*.022, 0)
        m.tubo([cc + V(math.cos(a + b)*.014, math.sin(a + b)*.014, 0) for b in np.linspace(-1.9, 1.9, 7)], [.0055]*7, R1, 'FxRojo', n=4)
    q = HC + V(-.080, .250, .060); fx('FxPregunta', q)
    m.tubo([q + V(.030*math.sin(a), .040 + .030*math.cos(a), 0) for a in np.linspace(-1.6, 2.6, 11)] + [q + V(0, .010, 0)], [.0110]*12, BLANCO, 'Brillo', n=6); m.gema(q + V(0, -.016, 0), Z, .012, .008, BLANCO, 'Brillo', n=8)
    for i in range(3):
        q = HC + V(-.08 + .08*i, .24 + .03*(i % 2), .05); fx(f'FxCorazon{i}', q)
        for s_ in (1, -1): m.loft([ovalo(q + V(s_*.016, .010, 0), X, Y, .016, .016, n=10, p=2)] + [np.array([q + V(s_*.010, -.020, 0)]*10)], R1, 'FxRojo', jit=0, jit_p=0)
        m.gema(q + V(0, -.004, 0), Z, .024, .010, R1, 'FxRojo', n=4)
    for i in range(3):          # chispas de orgullo (cuando posa)
        q = HC + V(.13 - .13*i, .20 + .05*(i % 2), .08); fx(f'FxBrillo{i}', q)
        for k in range(4): a = TAU*k/4; m.mechon(q, V(math.cos(a), math.sin(a), 0), .035 if k % 2 == 0 else .022, .008, .002, BLANCO, rgb('#fff0a0'), arriba=Z, perfil=((0, 1), (1, 0)), mat='Brillo')
    q = HC + V(0, .34, -.02); fx('FxNube', q)
    for a_, r_ in ((-.06, .040), (0, .055), (.06, .042), (-.03, .040), (.035, .040)): m.loft([ovalo(q + V(a_, y, 0), X, Z, rr, rr, n=10, p=2) for y, rr in ((-.6*r_, .2*r_), (-.3*r_, .9*r_), (0, r_), (.4*r_, .8*r_), (.7*r_, .1*r_))], rgb('#606878'), jit=.05)
    for k in range(5): m.tubo([q + V(-.06 + .03*k, -.05 - .02*(k % 2), 0), q + V(-.065 + .03*k, -.09 - .02*(k % 2), 0)], [.0030, .0010], AGUA0, 'FxAgua', n=4)


def todas_las_manchas(m):
    ojo = lambda p: any(np.linalg.norm(p - m.ojo[l]['c']) < OJO['r']*1.25 for l in ('D', 'I')) or (p[1] < HC[1] + LABIO + .02 and p[2] > HC[2] - .02)
    manchas(m, 'Cabeza', HC + V(0, .02, 0), 34, .30, .006, .018, ojo, -.2)
    for l in ('D', 'I'):
        b = m.brazo[l]; manchas(m, 'Codo' + l, mz(b['E'], b['W'], .2), 5, .15, .005, .010)
        p = m.pata[l]; manchas(m, 'Pierna' + l, mz(p['K'], p['A'], .15), 6, .15, .005, .010, None, -.3); manchas(m, 'Pie' + l, p['A'] + V(0, -.02, .09), 6, .15, .004, .008, None, .2)
        manchas(m, 'Muslo' + l, mz(p['H'], p['K'], .95), 5, .15, .005, .011, lambda q: q[1] < .14)
    manchas(m, 'Cuerpo', V(0, .52, -.02), 10, .30, .006, .014, lambda q: q[1] < .505, .2)

def construir(con_clips=True, solo=None):
    m = Modelo('Sapo_ninja', 23); materiales(m)
    tronco(m); chaqueta(m); cabeza(m); ojos(m); cinta(m); brazos(m); hoz(m); patas(m); equipo_cinto(m); todas_las_manchas(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Ojo', 'Parpado', 'Pupila', 'Hoz', 'Pesa', 'Cadena', 'Buche', 'Renacuajo', 'Aprendiz'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo', 'Iris', 'FxSol', 'FxRojo', 'FxVerde', 'FxAgua', 'FxMorado'), dist=.34, minimo=.48, gama=.80, tinte=(1.0, .96, .94))
    if con_clips:
        import sapo_ninja_clips; sapo_ninja_clips.animar(m, solo)
    return m


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/sapo_ninja/Sapo_ninja.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = construir(solo != {'-'}, None if solo in (None, {'-'}) else solo); print(m.escribir(sal))
