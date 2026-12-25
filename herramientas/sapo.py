"""Sapo barquero (Pantano, Nv 15), diseñado desde cero al nivel del Ratón ladrón: un sapo de verdad, panzón y verrugoso, con su propio esqueleto.

Quién es: el barquero del pantano. Cruza a todos en su balsa de nenúfar, pero cobra peaje, y al que no paga lo muele a remazos.
Gruñón, flojo y glotón: fuma su pipa de caña, cuenta las monedas del peaje, croa cuando se enoja y no para de intentar cazar
una mosca que lo sigue a todas partes y que nunca logra comerse. Una vez lo pescaron y se soltó: todavía lleva el anzuelo clavado
en el labio, de recuerdo, y desde entonces odia a los pescadores (o sea, a los gatos).
Lo que lleva encima lo cuenta: un impermeable amarillo de pescador, gigante y abierto porque no le cierra en la panza, con el cuello
parado, la capucha caída, parches y el ruedo rasgado; un pañuelo rojo de lunares al cuello; la red de pesca roja cruzada como
bandolera, con corchos, una boya y una espina de pescado enredada; un cinturón de soga con un frasco de moscas (su merienda),
un caracol que usa de monedero y un anzuelo grande; un nenúfar de sombrero con una flor roja; la pipa de caña en la comisura,
y el remo de barquero con un bichero de fierro en la punta, marcas de cuántos no pagaron y un ojo rojo pintado en la pala.

Cuerpo: piel verde oliva con verrugas y manchas oscuras, raya clara por el lomo, panza crema con pliegues, ojos de oro saltones con
pupila horizontal y párpados pesados, cresta sobre los ojos, glándulas detrás de ellos, boca de lado a lado, buche que se infla,
lengua larga, brazos cortos con dedos de yema redonda y patas traseras gruesas y rayadas con pies palmeados.

Las piezas Fx (gotas, burbujas, humo, estrellas...) esperan escondidas en escala 0.002; las usan sapo_clips.py.

Uso: python3 herramientas/sapo.py [salida.glb] [Clip1,Clip2 | -]   (por defecto arte3d/pruebas/sapo/Sapo_barquero.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

V0, V1, V2, V3, V4 = (rgb(c) for c in ('#9db354', '#7a9440', '#5c7630', '#405622', '#2a3a17'))      # piel verde oliva
MANCHA, MANCHA2 = rgb('#3a4a1e'), rgb('#56502a')
RAYA = rgb('#c8cf7a')
VERR0, VERR1 = rgb('#b4c26a'), rgb('#7d8c3c')
PANZA0, PANZA1, PANZA2 = rgb('#f0e2a8'), rgb('#d6c486'), rgb('#ab9860')
BUCHE0, BUCHE1 = rgb('#fff2bc'), rgb('#ffc86a')
BOCA0, BOCA1, LENGUA = rgb('#d97a7c'), rgb('#9e4656'), rgb('#e95a70')
ORO0, ORO1, ORO2 = rgb('#f8cc40'), rgb('#d08c1c'), rgb('#6e3e0c')
NEGRO, BLANCO = rgb('#120d0c'), rgb('#fff8ea')
ROJO, ROJO2, ROJO3 = rgb('#ff2828'), rgb('#b01a1c'), rgb('#5e0d10')
IMP0, IMP1, IMP2 = rgb('#eabc3e'), rgb('#c09028'), rgb('#7e5c16')          # impermeable amarillo
MUGRE = rgb('#6e7034')
MADERA0, MADERA1, MADERA2 = rgb('#8a6844'), rgb('#664a30'), rgb('#40301f')
FIERRO0, FIERRO1, OXIDO = rgb('#7a7672'), rgb('#4b4744'), rgb('#8e4224')
SOGA0, SOGA1 = rgb('#c8aa6e'), rgb('#8a7044')
RED0, RED1 = rgb('#c22a26'), rgb('#7a1818')
NENU0, NENU1, NENU2, NENU3 = rgb('#7cb04a'), rgb('#5a8c32'), rgb('#3c6622'), rgb('#7a2430')
FLOR0, FLOR1, FLOR2 = rgb('#ff8f9e'), rgb('#ee3c4c'), rgb('#ffd860')
AGUA0, AGUA1 = rgb('#a8dcf0'), rgb('#4a9ac8')
VIDRIO = rgb('#bfe0d8')
CORCHO0, CORCHO1 = rgb('#d0a066'), rgb('#9a7040')
ALGA0, ALGA1 = rgb('#6a9a40'), rgb('#2e5a26')
PARCHE0, PARCHE1 = rgb('#8a5a3a'), rgb('#56708a')
HILO = rgb('#e8dcb0')
HUESO0, HUESO1 = rgb('#efe6cf'), rgb('#bfb193')
CONCHA0, CONCHA1, CONCHA2 = rgb('#e8c890'), rgb('#b07a48'), rgb('#6a4224')
HUMO0, HUMO1 = rgb('#a8c878'), rgb('#6e9248')


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # lustre (piel mojada, vidrio, metal)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Iris', (0.04, 0.03, 0.01), emis=(1.0, 0.72, 0.18), fuerza=.85, rug=0.5)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.55, 0.20), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxVerde', (0.02, 0.03, 0.01), emis=(0.55, 0.95, 0.25), fuerza=1.0, rug=0.7)
    m.material('FxAgua', (0.02, 0.04, 0.06), emis=(0.45, 0.80, 1.0), fuerza=.75, rug=0.4)


def ruido(c, a=53.0, b=47.0, d=61.0):
    return math.sin(c[0]*a + 1.3)*math.sin(c[1]*b + .7)*math.sin(c[2]*d + 2.1)

def piel(c, n, k=1.0):
    """Verde oliva: más claro arriba, manchas oscuras, raya clara por el medio del lomo."""
    s = max(0.0, float(np.dot(n, uni(V(-.3, .85, .3)))))
    col = mz(mz(V3, V2, .5 + .5*float(n[1])), V1, .55*s)
    h = ruido(c)
    if h > .30: col = mz(col, MANCHA if h > .45 else MANCHA2, .75)
    elif h < -.55: col = mz(col, V0, .5)
    return col*k


# ------------------------------------------------------------------------------ tronco: pera panzona, panza crema con pliegues
TRONCO = [(.095, .040, .035, .035, .000), (.115, .120, .110, .100, .010), (.150, .180, .160, .140, .020), (.200, .212, .188, .155, .030), (.260, .222, .196, .160, .032),
          (.320, .214, .184, .155, .026), (.380, .195, .160, .148, .015), (.430, .172, .136, .140, .004), (.470, .160, .124, .132, -.004), (.505, .150, .112, .120, -.012), (.530, .110, .080, .090, -.020)]
def medida(y):
    T = np.array(TRONCO); return tuple(float(np.interp(y, T[:, 0], T[:, i])) for i in range(1, 5))
def sobre(y, g, dr=0.0):
    """Punto de la piel del tronco a la altura y, ángulo g (0 adelante, + hacia la derecha +x)."""
    rx, rf, rb, zc = medida(y); e = rf if math.cos(g) >= 0 else rb
    return V(math.sin(g)*(rx + dr), y, zc + math.cos(g)*(e + dr))
def normal_t(y, g):
    rx, rf, rb, zc = medida(y); e = rf if math.cos(g) >= 0 else rb
    return uni(V(math.sin(g)/max(rx, 1e-3), 0, math.cos(g)/max(e, 1e-3)))

def color_tronco(u, k, c, n):
    if n[2] > .25 and abs(c[0]) < .16 and c[1] < .47:          # panza: crema con pliegues
        f = (c[1]*70) % 1.0; col = mz(PANZA1, PANZA0, .4 + .5*max(0.0, float(n[1]) + .3))
        if f < .14: col = mz(col, PANZA2, .55)
        return col
    return piel(c, n)

def tronco(m):
    m.pieza('Sapo', (0, 0, 0)); m.pieza('Cuerpo', (0, .260, 0), 'Sapo')
    ys = [t[0] for t in TRONCO]
    m.loft([ovalo(V(0, y, medida(y)[3]), X, Z, medida(y)[0], medida(y)[1], medida(y)[2], n=30, p=2.1) for y in ys], color_tronco, jit=.03) if False else m.loft([ovalo(V(0, y, medida(y)[3]), X, Z, medida(y)[0], medida(y)[1], medida(y)[2], n=52, p=2.1) for y in np.linspace(.095, .530, 22)], color_tronco, jit=.03)
    # la panza va aparte: respira, tiembla al saltar y se infla cuando está contento
    m.pieza('Panza', V(0, .270, .060), 'Cuerpo')
    S = []
    for y in np.linspace(.150, .440, 11):
        a = mz(.95, .70, (y - .15)/.29); G = np.linspace(-a, a, 15); bulto = .010*math.sin(math.pi*(y - .15)/.29)
        S.append(np.array([sobre(y, g, .004 + bulto*math.cos(g)) for g in G] + [sobre(y, g, -.010) for g in G[::-1]]))
    m.loft(S, color_tronco, jit=.03)
    m.gema(sobre(.235, 0, .013), Z, .009, .002, PANZA2, 'Pelo', n=7)
    for y in np.linspace(.17, .42, 9):          # pliegues de la panza
        a = mz(.75, .55, (y - .17)/.25); m.trazo([(sobre(y, g, .006 + .010*math.sin(math.pi*(y - .15)/.29)*math.cos(g)), normal_t(y, g)) for g in np.linspace(-a, a, 9)], .0026, .0015, PANZA2, 'Pelo')
    for i in range(22):
        y = m.az.uniform(.16, .43); g = m.az.uniform(-.65, .65); m.gema(sobre(y, g, .006 + .010*math.sin(math.pi*(y - .15)/.29)*math.cos(g)), normal_t(y, g), .0055, .003, PANZA1, 'Pelo', n=5)


# ------------------------------------------------------------------------------ impermeable amarillo: abierto, cuello parado, capucha, ruedo rasgado
def abre(y): return mz(1.15, .62, lim((y - .135)/.335))
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))
def color_imp(u, k, c, n):
    s = max(0.0, float(np.dot(n, uni(V(-.3, .75, .45))))); col = mz(IMP1, IMP0, .3 + .6*s)
    if c[1] < .17 and ruido(c, 31, 29, 37) > -.1: col = mz(col, MUGRE, .45*(1 - (c[1] - .10)/.07))
    elif ruido(c, 23, 19, 27) > .62: col = mz(col, IMP2, .35)
    return col

def impermeable(m):
    m.en('Cuerpo')
    S = []
    for y, dr in ((.135, .050), (.145, .041), (.155, .034), (.175, .027), (.200, .022), (.230, .021), (.260, .020), (.290, .020), (.320, .020), (.350, .020), (.380, .021), (.405, .022), (.430, .023), (.450, .024), (.470, .026)):
        a = abre(y); G = np.linspace(a, TAU - a, 47)
        ond = lambda g: .0025*math.sin(g*5 + 1.0)*lim((.40 - y)/.25)
        fuera = [sobre(y, g, dr + .010 + ond(g)) for g in G]; dentro = [sobre(y, g, dr + ond(g)) for g in G[::-1]]; S.append(np.array(fuera + dentro))
    m.loft(S, color_imp, jit=.03)
    for g in ():          # pliegues verticales
        m.trazo([(sobre(y, g, .050 + (.036 - .050)*(y - .14)/.20), normal_t(y, g)) for y in np.linspace(.14, .30, 5)], .0035, .003, IMP2, 'Pelo')
    for s_ in (1, -1):          # ribete en las dos orillas y costura de pespunte
        P = [sobre(y, s_*abre(y), mz(.050, .030, lim((y - .135)/.3)) + .006) for y in np.linspace(.135, .47, 12)]
        m.tubo(P, [.0050]*12, IMP2, n=4)
        for y in np.linspace(.15, .45, 14): q = sobre(y, s_*(abre(y) + .10), .036 + .002); m.trazo([(q - Y*.006, normal_t(y, s_*abre(y))), (q + Y*.006, normal_t(y, s_*abre(y)))], .0016, .002, IMP2, 'Pelo')
    G_ = np.linspace(abre(.135), TAU - abre(.135), 30); m.tubo([sobre(.135, g, .060 + .006) for g in G_], [.0055]*30, IMP2, n=4, tapas=(False, False))
    # solapas vueltas a los dos lados de la abertura
    for s in (1, -1):
        for y0, y1 in ((.300, .470),):
            P = []
            for f in np.linspace(0, 1, 5):
                y = mz(y0, y1, f); a = abre(y); P.append((y, a))
            b = sobre(.455, s*abre(.455), .034); d = uni(V(s*.5, -1, .25))
            m.mechon(b, d, .150, .034, .005, IMP0, IMP1, arriba=uni(normal_t(.40, s*abre(.40)) + V(0, 0, .2)), dobla=V(s*.03, 0, .02), perfil=((0, .5), (.25, 1.0), (.8, .55), (1, .05)), quilla=.3)
    # botones de palito al lado derecho, presillas de soga al izquierdo
    for y in (.225, .300, .375):
        a = abre(y); p = sobre(y, a + .06, .035); n_ = normal_t(y, a); t_ = uni(np.cross(Y, n_))
        m.tubo([p - Y*.0, p + V(0, .001, 0) + uni(V(.4, 1, 0))*.0], [.0], MADERA0) if False else None
        m.tubo([p - uni(V(.3, 1, .2))*.016, p + uni(V(.3, 1, .2))*.016], [.0060, .0060], lambda u, k, q, nn: mz(MADERA1, MADERA0, max(0.0, float(nn[1]))), n=6)
        q = sobre(y, -a - .02, .034); m.tubo([q + V(0, -.008, 0), q + V(.012, 0, .012) + n_*.0, q + V(0, .008, 0)], [.0024]*3, SOGA0, n=4)
    # cuello parado detrás de la cabeza
    S = []
    for y, dr in ():
        G = np.linspace(1.55, TAU - 1.55, 19); fuera = [sobre(min(y, .505), g, dr + .010) + V(0, y - min(y, .505), 0) for g in G]; dentro = [sobre(min(y, .505), g, dr) + V(0, y - min(y, .505), 0) for g in G[::-1]]; S.append(np.array(fuera + dentro))
    # capucha caída en la espalda, con pliegues
    hc = V(0, .455, -.150)
    m.loft([ovalo(hc + Y*y + Z*dz, X, Z, w, a, b, n=16, p=2.0) for y, w, a, b, dz in ((-.080, .030, .015, .015, .010), (-.060, .095, .040, .040, 0), (-.025, .128, .050, .056, -.010), (.015, .122, .050, .058, -.012), (.045, .090, .040, .044, -.006), (.062, .040, .020, .020, 0))], color_imp, jit=.05)
    m.tubo([hc + V(.11*math.sin(a), .040 + .010*math.cos(a), -.050*math.cos(a) - .018) for a in np.linspace(-1.5, 1.5, 9)], [.0080]*9, IMP1, n=5)
    for x in (-.06, 0, .06): m.trazo(m.pegar(['Cuerpo'], [hc + V(x, y, -.30) for y in np.linspace(-.04, .03, 4)], [Z]*4, .5), .0030, .003, IMP2, 'Pelo')
    # placa de bronce de barquero, con un ancla grabada
    y, g = .380, -abre(.380) - .22; p = sobre(y, g, .040); n_ = normal_t(y, g); t_ = uni(np.cross(Y, n_))
    m.loft([ovalo(p + n_*z, t_, Y, .024*f, .018*f, n=16, p=2.0) for z, f in ((-.002, .9), (.002, 1.0), (.005, .9))], lambda u, k, q, nn: mz(rgb('#a86a24'), rgb('#f0c060'), max(0.0, float(np.dot(nn, n_)))), 'Nuez', jit=.01)
    q = p + n_*.0058
    m.trazo([(q + Y*.010, n_), (q - Y*.010, n_)], .0026, .0012, rgb('#6a3e10'), 'Pelo'); m.trazo([(q + Y*.004 - t_*.007, n_), (q + Y*.004 + t_*.007, n_)], .0022, .0012, rgb('#6a3e10'), 'Pelo')
    m.trazo([(q - t_*.010 - Y*.003, n_), (q - Y*.011, n_), (q + t_*.010 - Y*.003, n_)], .0022, .0012, rgb('#6a3e10'), 'Pelo')
    m.tubo([p + Y*.018 + n_*.002 + t_*.006, p + Y*.034 + t_*.002 + n_*-.004], [.0016, .0016], ROJO2, n=3)
    # cordón de la capucha con dos topes
    for s_ in (1, -1):
        b0 = sobre(.47, s_*1.4, .040); m.tubo([b0, b0 + V(s_*.004, -.040, .012), b0 + V(s_*.002, -.075, .016)], [.0026]*3, SOGA0, n=4)
        m.tubo([b0 + V(s_*.002, -.075, .016), b0 + V(s_*.002, -.092, .016)], [.0065, .0060], MADERA0, n=6)
    # una botella de licor de pantano asomando del bolsillo de atrás
    p = sobre(.200, math.pi - .35, .050); n_ = normal_t(.2, math.pi - .35); bd = uni(Y + n_*.25 + V(.15, 0, 0))
    m.tubo([p - bd*.020, p + bd*.040, p + bd*.060, p + bd*.090], [.017, .017, .008, .0065], lambda u, k, q, nn: mz(rgb('#3a6a2a'), rgb('#7ab060'), max(0.0, float(nn[1]))), 'Nuez', n=8)
    m.tubo([p + bd*.088, p + bd*.100], [.0072, .0068], CORCHO0, n=6); m.caja(p + bd*.012 + n_*.017, uni(np.cross(bd, n_)), bd, n_, (.012, .014, .0012), rgb('#e8dcb0'), b=.2)
    m.gema(p + bd*.012 + n_*.019, n_, .006, .0006, ROJO2, 'Pelo', n=3)
    # bolsillos con tapa: el derecho con la cola de un pescado asomando
    for s in (1, -1):
        y, g = .185, s*1.45; p = sobre(y, g, .036); n_ = normal_t(y, g); t_ = uni(np.cross(Y, n_))
        m.caja(p, t_, Y, n_, (.034, .028, .004), IMP1, b=.2)
        m.caja(p + Y*.026 + n_*.006, t_, Y, n_, (.037, .010, .005), IMP0, b=.3)
        m.gema(p + Y*.022 + n_*.012, n_, .005, .003, MADERA0, 'Pelo', n=5)
        m.trazo([(p + t_*x + Y*.018 + n_*.005, n_) for x in np.linspace(-.03, .03, 5)], .0012, .002, IMP2, 'Pelo')
        if s > 0:
            b = p + Y*.020 + n_*.004
            m.loft([ovalo(b + Y*y, uni(t_), n_, w, w*.4, n=8, p=2.2) for y, w in ((-.010, .010), (.020, .008), (.040, .005))], AGUA1, 'Nuez', jit=.03)
            for k_ in (1, -1): m.mechon(b + Y*.040, uni(Y + t_*k_*.8), .032, .014, .002, rgb('#a8c4d8'), rgb('#5a7a98'), arriba=n_, perfil=((0, .3), (.5, 1), (1, .7)), quilla=.2)
        else:
            for j in range(3): m.gema(p + Y*(.020 + .004*j) + t_*(-.012 + .012*j) + n_*.003, uni(Y + n_*.3), .010, .002, rgb('#f0c858'), 'Nuez', n=8, arriba=n_)
    # parches cosidos y un tajo zurcido con hilo rojo en la espalda
    for y, g, w, h, col in ((.300, math.pi - .55, .036, .032, PARCHE0), (.180, math.pi + .80, .030, .026, PARCHE1)):
        p = sobre(y, g, .034); n_ = normal_t(y, g); t_ = uni(np.cross(Y, n_)); m.caja(p, t_, Y, n_, (w, h, .003), col, b=.2)
        for j in range(5): f = (j - 2)/2; m.trazo([(p + t_*w*f + Y*h*1.05 + n_*.004, n_), (p + t_*w*f*1.02 + Y*h*.75 + n_*.004, n_)], .0014, .002, HILO, 'Pelo')
    p0, p1 = sobre(.360, math.pi + .35, .036), sobre(.250, math.pi + .15, .036); n_ = normal_t(.30, math.pi + .25)
    m.trazo([(mz(p0, p1, f), n_) for f in np.linspace(0, 1, 6)], .0030, .002, IMP2, 'Pelo')
    for f in np.linspace(.08, .92, 6):
        q = mz(p0, p1, f); d = uni(np.cross(p1 - p0, n_))
        m.trazo([(q - d*.010 + n_*.003, n_), (q + d*.010 + n_*.003, n_)], .0016, .003, ROJO2, 'Pelo')
    # faldones del ruedo, rasgados: se mueven solos
    m.faldon = []
    for i, g in enumerate(np.linspace(1.45, TAU - 1.45, 6)):
        p = sobre(.150, g, .058); n_ = normal_t(.112, g); t_ = uni(np.cross(Y, n_)); nm = f'Faldon{i}'
        m.pieza(nm, p, 'Cuerpo'); m.faldon.append(nm)
        L = .040 + .014*((i*7) % 3)
        m.mechon(p + Y*.006, uni(-Y + n_*.50), L, .052, .0025, IMP1, mz(IMP1, MUGRE, .5), arriba=n_, perfil=((0, 1.0), (.7, 1.0), (.82, .7), (.9, .95), (1, .35)), quilla=.4)


# ------------------------------------------------------------------------------ red de pesca cruzada como bandolera, con corchos, boya y una espina
def bandolera(m):
    m.en('Cuerpo')
    ruta = [(.470, .95), (.430, .60), (.370, .25), (.300, -.10), (.235, -.45), (.180, -.85), (.150, -1.30), (.160, -1.85), (.205, -2.45), (.270, -2.95), (.340, -3.45), (.410, -3.95), (.470, -4.55), (.505, -5.10), (.470, -5.33)]
    def punto(y, g, extra=0.0):
        dr = .016 if abs(math.sin((g + math.pi) % TAU - math.pi)) < .62 and math.cos(g) > 0 else .046
        if y > .46 and math.cos(g) < .7: dr += .008
        return sobre(min(y, .505), g, dr + extra) + V(0, max(0.0, y - .505), 0)
    P = [punto(y, g) for y, g in ruta]
    T = []
    for i, p in enumerate(P):
        d = uni(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); n_ = uni(V(p[0], 0, p[2] - .02)); b = uni(np.cross(d, n_)); T.append((p, d, n_, b))
    W = .026
    for s in (1, -1): m.tubo([p + b*s*W for p, d, n_, b in T], [.0040]*len(T), RED1, n=4, tapas=(False, False))
    for i in range(len(T) - 1):          # malla: diagonales cruzadas entre las dos orillas
        (p0, d0, n0, b0), (p1, d1, n1, b1) = T[i], T[i + 1]
        for f0, f1 in ((0, .5), (.5, 1)):
            a = mz(p0, p1, f0); c = mz(p0, p1, f1); ba = mz(b0, b1, f0); bc = mz(b0, b1, f1)
            m.tubo([a + ba*W, c - bc*W], [.0022, .0022], RED0, n=3); m.tubo([a - ba*W, c + bc*W], [.0022, .0022], RED0, n=3)
    for k, i in enumerate((1, 3, 9, 11)):          # corchos
        p, d, n_, b = T[i]; q = p + n_*.012; m.tubo([q - d*.020, q + d*.020], [.012, .012], lambda u, kk, c, nn: mz(CORCHO1, CORCHO0, max(0.0, float(nn[1]) + .3)), n=8)
        m.trazo([(q - d*.004 + n_*.012, n_), (q + d*.004 + n_*.012, n_)], .0040, .002, ROJO, 'Pelo')
    p, d, n_, b = T[10]          # una espina de pescado enredada en la espalda
    q = p + n_*.010; m.tubo([q - b*.060, q + b*.050], [.0035, .0020], HUESO0, n=4)
    for j in range(7):
        f = j/6; c = mz(q - b*.050, q + b*.040, f)
        for s in (1, -1): m.tubo([c, c + (d*s + b*.4)*.022*(1 - .4*f)], [.0016, .0006], HUESO1, n=3)
    m.loft([ovalo(q - b*.066 + b*z, d, n_, w, w*.6, n=8, p=2.2) for z, w in ((-.010, .004), (-.002, .020), (.012, .016), (.020, .004))], HUESO0, jit=.05)
    m.gema(q - b*.060 + n_*.010, n_, .004, .002, NEGRO, 'Pelo', n=5)
    # la boya roja y blanca colgando de la cadera izquierda
    p, d, n_, b = T[6]; m.pieza('Boya', p + n_*.010, 'Cuerpo')
    m.tubo([p + n_*.010, p + n_*.020 - Y*.030], [.0025, .0025], SOGA1, n=4)
    c = p + n_*.030 - Y*.060
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=14, p=2.0) for y, r in ((-.036, .004), (-.030, .018), (-.014, .032), (0, .036), (.014, .032), (.030, .018), (.036, .004))],
           lambda u, k, q, nn: ROJO if (int((q[1] - c[1] + .040)*55) % 2) else BLANCO, 'Nuez', jit=.02)
    m.gema(c + Y*.040, Y, .006, .006, FIERRO1, 'Nuez', n=6)


# ------------------------------------------------------------------------------ cinturón de soga: frasco de moscas, caracol-monedero, anzuelo grande
def cinturon(m):
    m.en('Cuerpo')
    G = np.linspace(0, TAU, 33); P = [sobre(.168, g, .046 if math.cos(g) < .25 else .010) for g in G]
    m.tubo(P, [.0085]*len(P), lambda u, k, c, n: SOGA0 if int(u*90) % 2 else SOGA1, n=5, tapas=(False, False))
    m.tubo([q + V(0, .006, 0) for q in P], [.0030]*len(P), SOGA1, n=3, tapas=(False, False))
    k = sobre(.168, -.55, .022); m.loft([ovalo(k + Z*z, X, Y, w, w, n=8, p=2.2) for z, w in ((-.010, .010), (0, .020), (.012, .016), (.018, .006))], SOGA0, jit=.05)          # nudo
    for s in (1, -1): m.tubo([k, k + V(s*.012, -.040, .010), k + V(s*.018, -.075, .006)], [.0070, .0062, .0050], SOGA0, n=5)
    # frasco de moscas (su merienda), colgado a la derecha
    p = sobre(.168, 1.55, .056); m.pieza('Frasco', p, 'Cuerpo'); c = p + V(.006, -.052, .008)
    m.tubo([p, c + Y*.040], [.0025, .0025], SOGA1, n=4)
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2.0) for y, r in ((-.036, .018), (-.032, .026), (.020, .027), (.028, .021), (.032, .016), (.036, .016))], lambda u, k, q, nn: mz(VIDRIO, AGUA0, .4), 'Nuez', jit=.02)
    m.tubo([c + Y*.034, c + Y*.046], [.0170, .0160], CORCHO0, n=8)
    for j in range(4):          # moscas adentro
        a = TAU*j/4 + .4; q = c + V(math.cos(a)*.012, -.016 + .012*j, math.sin(a)*.012); m.gema(q, uni(V(math.cos(a), .2, math.sin(a))), .0055, .004, NEGRO, 'Nuez', n=5)
        m.gema(q + V(0, .004, 0), Y, .0035, .001, rgb('#d8e0e8'), 'Pelo', n=4, aplana=.4)
    m.caja(c + Z*.027 + Y*-.004, X, Y, Z, (.014, .012, .0015), rgb('#e8dcb0'), b=.2)          # etiqueta
    m.tubo([c + Z*.0290 + V(-.008, -.002, 0), c + Z*.0290 + V(.008, -.006, 0)], [.0012, .0012], ROJO2, n=3)
    # caracol que usa de monedero, colgado atrás a la izquierda
    p = sobre(.168, -2.25, .056); m.pieza('Caracol', p, 'Cuerpo'); c = p + V(-.010, -.045, -.010)
    m.tubo([p, c + Y*.026], [.0025, .0025], SOGA1, n=4)
    ax = uni(V(-1, 0, -.4))
    for j in range(22):
        f = j/21; a = f*TAU*2.3; r = .032*(1 - .82*f); q = c + (Y*math.cos(a) + np.cross(ax, Y)*math.sin(a))*r*.9 + ax*(.004 + .010*f)
        m.gema(q, uni(q - c), .012*(1 - .7*f) + .003, .010*(1 - .6*f), mz(CONCHA1, CONCHA0, .5 + .5*math.cos(a*.5)) if j % 3 else CONCHA2, 'Nuez', n=6, arriba=ax)
    m.gema(c - ax*.010 + Y*.010, -ax, .012, .002, rgb('#f0c858'), 'Nuez', n=9, arriba=Y)          # moneda asomando
    # anzuelo grande colgando adelante
    p = sobre(.168, -1.00, .046); m.pieza('Anzuelo', p, 'Cuerpo')
    m.tubo([p, p + V(0, -.050, 0), p + V(0, -.074, .006), p + V(.016, -.078, .010), p + V(.020, -.062, .008)], [.0030, .0030, .0030, .0030, .0010], FIERRO0, 'Nuez', n=5)
    m.tubo([p + V(.020, -.062, .008), p + V(.014, -.066, .008)], [.0026, .0005], FIERRO0, 'Nuez', n=4)


# ------------------------------------------------------------------------------ pañuelo rojo de lunares
def panuelo(m):
    m.en('Cuerpo')
    S = []
    for y, dr in ((.468, .010), (.488, .014)):
        G = np.linspace(-1.4, 1.4, 13); S.append(np.array([sobre(y, g, dr + .008) for g in G] + [sobre(y, g, dr) for g in G[::-1]]))
    m.loft(S, ROJO2, jit=.03)
    t0 = sobre(.465, 0, .016)          # el triángulo sobre el pecho
    m.mechon(t0 + V(0, .010, -.004), uni(V(0, -1, .32)), .090, .060, .005, ROJO, ROJO2, arriba=Z, dobla=V(0, 0, .015), perfil=((0, 1.0), (.4, .80), (.8, .32), (1, .02)), quilla=.3)
    for j, (x, y) in enumerate(((-.030, -.010), (.026, -.018), (0, -.034), (-.012, -.058), (.016, -.066), (.004, -.082))):
        q = m.pegar(['Cuerpo'], [t0 + V(x, y, .20)], [-Z], .4)[0]
        if q: m.gema(q[0] + q[1]*.001, q[1], .0070 - .0008*j, .0010, BLANCO, 'Pelo', n=7)
    k = sobre(.476, 1.05, .022); m.pieza('Panuelo', k, 'Cuerpo')
    m.loft([ovalo(k + V(0, 0, z), X, Y, w, w*.9, n=8, p=2.2) for z, w in ((-.012, .008), (-.004, .018), (.008, .016), (.014, .006))], ROJO2, jit=.04)
    for s, L, nm in ((1, .070, 'CintaD'), (-1, .055, 'CintaI')):
        m.pieza(nm, k + V(.004*s, -.006, .004), 'Panuelo')
        m.mechon(k + V(.004*s, -.006, .004), uni(V(.45 + .25*s, -1, .15*s)), L, .018, .003, ROJO, ROJO2, arriba=uni(V(1, 0, .4)), dobla=V(.01, 0, .01*s), perfil=((0, .6), (.4, 1), (.85, .9), (1, .2)), quilla=.3)
        for j in range(3): q = m.pegar([nm], [k + V(.004*s, -.006, .004) + uni(V(.45 + .25*s, -1, .15*s))*L*(.25 + .25*j) + V(.1, 0, .05)], [uni(V(-1, 0, -.4))], .3)[0]; q and m.gema(q[0] + q[1]*.001, q[1], .0045, .0008, BLANCO, 'Pelo', n=6)


# ------------------------------------------------------------------------------ cabeza: ancha, boca de lado a lado, ojos saltones, cresta y glándulas
HC = V(0, .560, .024); LABIO = -.045
ARRIBA_C = [(-.125, .100, .060, .030), (-.095, .155, .085, .038), (-.050, .190, .100, .042), (0, .200, .100, .044), (.050, .192, .092, .042), (.095, .168, .078, .038), (.125, .140, .066, .034), (.150, .112, .052, .028), (.166, .076, .038, .020), (.176, .040, .024, .012), (.181, .010, .008, .005)]
ABAJO_C = [(-.110, .140, .070), (-.060, .184, .084), (0, .196, .090), (.050, .186, .084), (.095, .160, .070), (.128, .128, .056), (.152, .100, .044), (.166, .064, .030), (.174, .018, .014)]
def ancho_c(z):
    T = np.array(ARRIBA_C); return float(np.interp(z, T[:, 0], T[:, 1]))

def color_cabeza(u, k, c, n):
    y = c[1] - HC[1]
    if y < LABIO + .010 and n[1] < -.55: return BOCA1          # paladar
    if abs(c[0]) < .010 and n[1] > .5: return RAYA
    return piel(c, n)

def color_mandibula(u, k, c, n):
    if n[1] > .55: return mz(BOCA1, BOCA0, .6)
    if n[1] < -.35 or (n[2] > .6 and c[1] < HC[1] + LABIO - .030): return mz(PANZA1, PANZA0, .5 + .4*max(0.0, -float(n[1])))
    return piel(c, n)

def cabeza(m):
    m.pieza('Cuello', (0, .490, -.040), 'Cuerpo'); m.pieza('Cabeza', (0, .520, -.050), 'Cuello')
    m.loft([ovalo(HC + V(0, LABIO, z), X, Y, w, a + b, .006, n=44, p=2.15) for z, w, a, b in ARRIBA_C], color_cabeza, jit=.03)
    # labio de arriba: un borde grueso que baja en las comisuras (cara de pocos amigos)
    L = []
    for z in np.linspace(-.095, .168, 12): w = ancho_c(z)*.985; L.append(HC + V(w, LABIO - .004 - .010*lim((-.02 - z)/.07), z))
    L = [V(-p[0], p[1], p[2]) for p in L[::-1]] + [V(.0, HC[1] + LABIO - .001, .172)] + L
    L = sorted(L, key=lambda p: p[0])
    m.tubo(L, [.0105]*len(L), lambda u, k, c, n: mz(V4, NEGRO, .3), n=6, aplana=.7)
    # orificios de la nariz
    for s in (1, -1): m.gema(HC + V(s*.030, .033, .160), uni(V(s*.3, .6, 1)), .0060, .003, V4, 'Pelo', n=6, aplana=.6)
    # torretas de los ojos y glándulas detrás
    for s in (1, -1):
        c = HC + V(s*.110, .088, .070)
        m.loft([ovalo(c + Y*y + Z*z, X, Z, r, r*.95, n=14, p=2.1) for y, z, r in ((-.080, -.010, .060), (-.050, -.004, .064), (-.020, 0, .060), (-.004, .002, .052))], lambda u, k, q, n: piel(q, n), jit=.03)
        g = HC + V(s*.138, .050, -.072)
        m.loft([ovalo(g + Z*z, X, Y, w, w*.75, w*.4, n=12, p=2.1) for z, w in ((-.050, .010), (-.040, .030), (-.010, .040), (.025, .034), (.045, .014))], lambda u, k, q, n: mz(piel(q, n), MANCHA2, .25), jit=.04)
        for j in range(10):
            q = m.pegar(['Cabeza'], [g + V(s*m.az.uniform(-.02, .03), .10, m.az.uniform(-.04, .04))], [-Y], .3)[0]
            if q: m.gema(q[0], q[1], .0030, .0012, V4, 'Pelo', n=4)
    # verrugas por toda la cabeza
    for j in range(95):
        x = m.az.uniform(-.19, .19); z = m.az.uniform(-.12, .14)
        if abs(abs(x) - .110) < .065 and abs(z - .070) < .065: continue
        q = m.pegar(['Cabeza'], [HC + V(x, .30, z)], [-Y], .5)[0]
        if q is None or q[1][1] < .1: continue
        r = m.az.uniform(.0040, .0095); m.gema(q[0] - q[1]*r*.3, q[1], r, r*.55, lambda u, k, c, n: mz(VERR1, VERR0, max(0.0, float(n[1]))), 'Pelo', n=7)
    # mejillas que se inflan (de gusto o de rabia) y comisuras que suben o se caen
    for l, s in (('D', 1), ('I', -1)):
        c = HC + V(s*.168, LABIO + .022, -.020); m.pieza('Mejilla' + l, c, 'Cabeza')
        m.loft([ovalo(c + V(s*x, 0, 0), Z, Y, r1, r2, n=14, p=2.0) for x, r1, r2 in ((-.030, .010, .008), (-.018, .040, .030), (0, .048, .036), (.012, .040, .030), (.020, .014, .010))], lambda u, k, q, n: piel(q, n, 1.06), jit=.03)
        for j in range(4): m.gema(c + V(s*.018, .010 - .010*j, -.020 + .014*j), uni(V(s, .3, 0)), .0050, .0025, VERR1, 'Pelo', n=5)
        k = HC + V(s*.176, LABIO - .004, -.030); m.pieza('Comisura' + l, k, 'Cabeza')
        m.tubo([k + V(-s*.016, .002, .030), k, k + V(s*.006, -.016, -.014), k + V(s*.004, -.034, -.034), k + V(s*.000, -.046, -.046)], [.0105, .0115, .0105, .0080, .0035], lambda u, kk, q, n: mz(V4, NEGRO, .35), n=6, aplana=.7)
    # la mandíbula: se abre de lado a lado; adentro, la lengua enrollada
    m.pieza('Mandibula', HC + V(0, LABIO, -.100), 'Cabeza')
    m.loft([ovalo(HC + V(0, LABIO - .004, z), X, Y, w, .010, b, n=22, p=2.15) for z, w, b in [(z_, min(w_, ancho_c(z_)*.97), b_) for z_, w_, b_ in ABAJO_C]], color_mandibula, jit=.03)
    L2 = []
    for z in np.linspace(-.085, .162, 11): w = float(np.interp(z, [q[0] for q in ABAJO_C], [q[1] for q in ABAJO_C]))*.99; L2.append(HC + V(w, LABIO - .010 - .008*lim((-.02 - z)/.07), z))
    L2 = sorted([V(-p[0], p[1], p[2]) for p in L2] + [V(0, HC[1] + LABIO - .010, .168)] + L2, key=lambda p: p[0])
    m.tubo(L2, [.0095]*len(L2), lambda u, k, c, n: mz(V3, V4, .5), n=6, aplana=.7)
    m.loft([ovalo(HC + V(0, LABIO + .002, z), X, Y, w, .010, .004, n=10, p=2.2) for z, w in ((-.060, .050), (-.010, .068), (.050, .058), (.100, .032), (.125, .010))], lambda u, k, c, n: mz(LENGUA, BOCA1, .25), 'Nuez', jit=.03)
    # el anzuelo que le quedó clavado en el labio, con su pedazo de sedal
    a = HC + V(-.072, LABIO - .010, .150); K = 1.8
    m.tubo([a + V(0, .010, -.004)*K, a + V(0, -.004, .006)*K, a + V(.004, -.016, .004)*K, a + V(.012, -.016, -.002)*K, a + V(.014, -.006, -.004)*K], [.0032, .0032, .0032, .0030, .0008], rgb('#c8ccd4'), 'Nuez', n=5)
    m.tubo([a + V(.014, -.006, -.004)*K, a + V(.008, -.008, -.004)*K], [.0026, .0004], rgb('#c8ccd4'), 'Nuez', n=4)
    m.tubo([a + V(0, .010, -.004), a + V(-.006, .002, .020), a + V(-.014, -.030, .030), a + V(-.010, -.060, .024)], [.0008]*4, rgb('#e8e8f0'), n=3)
    # el buche: se infla al croar
    m.pieza('Buche', HC + V(0, LABIO - .060, .030), 'Mandibula')
    bc = HC + V(0, LABIO - .060, .058)
    m.loft([ovalo(bc + Y*y, X, Z, w, w*.95, w*.7, n=16, p=2.0) for y, w in ((.024, .040), (.012, .066), (-.008, .078), (-.030, .074), (-.050, .056), (-.064, .030), (-.070, .006))],
           lambda u, k, c, n: mz(BUCHE0, BUCHE1, .45 + .45*math.sin(c[0]*110)**2), 'Pelo', jit=.02)


OJO = dict(r=.054)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        c = HC + V(s*.110, .088, .070); e = uni(V(s*.42, .30, .86)); S, N = marco(e, Y); r = OJO['r']
        m.ojo[l] = dict(c=c, e=e, S=S, N=N)
        m.pieza('Ojo' + l, c, 'Cabeza')
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        Q = [np.array([c + dirp(a, TAU*(k + .5)/18)*r for k in range(26)]) for a in (0, 10, 22, 36, 50, 64, 80, 100, 125, 150, 180)]
        def pinta(u, k, x, n_, c=c, e=e, S=S, N=N):
            v = uni(x - c); a = float(np.dot(v, e)); sx, sy = float(np.dot(v, S)), float(np.dot(v, N))
            if a > .42: return mz(ORO1, ORO0, .5 + .5*math.sin(sx*40 + sy*25)) if a < .85 else ORO0
            if a > .34: return ORO2
            return V3
        m.loft(Q, pinta, 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.loft([np.array([c + dirp(a, TAU*(k + .5)/26)*r*1.004 for k in range(26)]) for a in (24, 40, 56, 63)], lambda u, k, x, n_: ORO0 if u < .6 else ORO1, 'Iris', tapas=(False, False), jit=0, jit_p=0)
        pc = c + e*r; m.pieza('Pupila' + l, pc, 'Ojo' + l)
        m.loft([np.array([c + uni(e + (S*math.cos(g)*.30 + N*math.sin(g)*.30)*f)*r*1.010 for g in np.linspace(0, TAU, 16, endpoint=False)]) for f in (1.0, .6, .25)] + [np.array([c + e*r*1.012]*16)], lambda u, k, x, n_: NEGRO if u < .3 else rgb('#2a1408'), 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.gema(c + uni(e + S*.16 + N*.10)*r*1.02, uni(e + S*.16 + N*.10), .0060, .0008, BLANCO, 'Brillo', n=6)
        m.en('Ojo' + l)
        m.en('Cabeza')
        for a, b_, rr in ((-18, 22, .0110), (14, -12, .0050)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b_))); m.gema(c + d*r*1.02, d, rr, .0010, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.tubo([c + (S*math.cos(g) + N*math.sin(g))*r*.98 - e*r*.10 for g in np.linspace(0, TAU, 19)], [.0065]*19, V3, n=4, tapas=(False, False))          # borde
        # párpado pesado de sapo gruñón (de arriba), con verrugas
        m.pieza('Parpado' + l, c, 'Cabeza')
        m.loft([np.array([c + (e*math.cos(math.radians(a))*math.cos(math.radians(g)) + S*math.sin(math.radians(g))*math.cos(math.radians(a)) + N*math.sin(math.radians(a)))*r*1.10 for g in np.linspace(-100, 100, 15)]) for a in (205, 180, 155, 132, 112, 96, 84, 76)],
               lambda u, k, x, n_: V4 if u > .9 else piel(x, n_, 1.05), tapas=(False, False), jit=.02, jit_p=0)
        for j in range(5):
            a = math.radians(60 + 25*(j % 2)); g = math.radians(-60 + 30*j); d = e*math.cos(a)*math.cos(g) + S*math.sin(g)*math.cos(a) + N*math.sin(a)
            m.gema(c + d*r*1.11, d, .0050, .0025, VERR1, 'Pelo', n=5)
        # cresta sobre el ojo, de la nariz hasta la glándula
        m.pieza('Ceja' + l, c + N*r*1.0 - e*.010, 'Cabeza')
        P = [c + N*r*.70 + e*r*.75 - S*s*r*.35, c + N*r*1.05 + e*r*.20 - S*s*r*.10, c + N*r*1.05 - e*r*.45 + S*s*r*.25, c + N*r*.70 - e*r*1.10 + S*s*r*.55]
        m.tubo(P, [.010, .015, .014, .009], lambda u, k, q, n_: mz(V4, V3, .5 + .5*max(0.0, float(n_[1]))), n=6)
        for f in (.2, .45, .7): q = mz(P[1], P[2], f); m.gema(q + N*.012, uni(N + e*.2), .0045, .003, VERR0, 'Pelo', n=5)


# ------------------------------------------------------------------------------ sombrero de nenúfar con flor roja
def sombrero(m):
    c = HC + V(0, .095, -.068); m.pieza('Sombrero', c, 'Cabeza'); up = uni(V(-.12, 1, -.45)); S, F = marco(up, Z); F = -F if F[2] < 0 else F; S = uni(np.cross(up, F))
    R = .165; corte = (math.radians(196), math.radians(226))
    def pt(r, a, h): return c + (S*math.cos(a) + F*math.sin(a))*r + up*h
    def alto(r): return .016*(1 - (r/R)**2) - .010*max(0.0, (r - .13)/.035)**2
    perfil = [(0, 0), (.035, 0), (.075, 0), (.110, 0), (.140, 0), (.158, 0), (R, -.002)]
    A = np.linspace(corte[1], corte[0] + TAU, 64); secs = []
    for a in A:
        top = [pt(r, a, alto(r) + dh) for r, dh in perfil]; bot = [pt(r, a, alto(r) - .007 + dh) for r, dh in perfil[::-1]]; secs.append(np.array(top + bot))
    def col(u, k, q, n_):
        d = float(np.dot(n_, up))
        if d < -.3: return mz(NENU3, ROJO3, .4)
        if d < .3: return NENU2
        rr = float(np.linalg.norm((q - c) - up*np.dot(q - c, up)))
        return mz(NENU1, NENU0, .45 + .4*math.sin(rr*90)**2)
    m.loft(secs, col, jit=.02)
    for a in np.linspace(corte[1] + .15, corte[0] + TAU - .15, 13):          # nervaduras
        m.trazo([(pt(r, a, alto(r) + .0015), up) for r in np.linspace(.012, .150, 6)], .0028, .0015, NENU2, 'Pelo')
    for j in range(5):          # gotas de agua
        a = m.az.uniform(0, TAU); r = m.az.uniform(.04, .13)
        if corte[0] - .3 < a < corte[1] + .3: continue
        m.gema(pt(r, a, alto(r) + .003), up, .0080, .006, AGUA0, 'FxAgua', n=7, h2=.002)
    # un caracolito de paseo en el borde del nenúfar
    q = pt(.130, math.radians(300), alto(.130) + .004)
    m.loft([ovalo(q + F*z, S, up, w, w*.6, n=8, p=2) for z, w in ((-.022, .002), (-.014, .006), (.010, .007), (.020, .004))], rgb('#c8b890'), 'Nuez', jit=.03)
    for j in range(14):
        f = j/13; a = f*TAU*2; rr = .014*(1 - .8*f); m.gema(q + up*(.014 + rr*math.cos(a)) + F*(-.006 + rr*math.sin(a)) + S*.002*f, uni(up*math.cos(a) + F*math.sin(a)), .007*(1 - .6*f) + .002, .006, mz(CONCHA1, CONCHA0, .5 + .5*math.cos(a)), 'Nuez', n=5, arriba=S)
    for k_ in (1, -1): m.tubo([q + F*.018 + up*.004, q + F*.026 + up*.016 + S*k_*.004], [.0012, .0010], rgb('#c8b890'), n=3)
    # tallo cortado que asoma por el corte
    m.tubo([pt(.010, 0, .006), pt(.040, math.radians(211), .010), pt(.070, math.radians(211), .006)], [.0060, .0055, .0050], NENU1, n=6)
    # la flor: pétalos rojos en punta, centro amarillo
    fc = pt(.105, math.radians(40), alto(.105) + .004); m.pieza('Flor', fc, 'Sombrero')
    for ring, (n_, L, w, c0, c1, lev) in enumerate(((8, .060, .020, FLOR1, FLOR0, .35), (7, .046, .016, FLOR0, mz(FLOR0, BLANCO, .4), .9))):
        for i in range(n_):
            a = TAU*(i + .5*ring)/n_; d = uni((S*math.cos(a) + F*math.sin(a)) + up*lev)
            m.mechon(fc + up*.004*ring, d, L, w, .004, c0, c1, arriba=up, dobla=up*.012, perfil=((0, .4), (.45, 1), (.85, .6), (1, .02)), quilla=.2)
    for i in range(9): a = TAU*i/9; m.gema(fc + up*.012 + (S*math.cos(a) + F*math.sin(a))*.010, up, .0045, .008, FLOR2, 'Pelo', n=5)
    m.gema(fc + up*.010, up, .010, .006, rgb('#e8a030'), 'Pelo', n=7)


# ------------------------------------------------------------------------------ brazos: manga amarilla arremangada, antebrazo verrugoso, dedos de yema
def brazos(m):
    m.brazo = {}; m.mano = {}
    for l, s in (('D', 1), ('I', -1)):
        S_ = V(s*.188, .420, .020); E = S_ + V(s*.050, -.105, .045); W = E + V(s*.006, -.086, .070)
        m.brazo[l] = dict(S=S_, E=E, W=W)
        m.pieza('Brazo' + l, S_, 'Cuerpo')
        m.hueso(S_ + V(-s*.012, .020, 0), E, [(-.15, .050, .052, .048), (.30, .052, .056, .050), (.75, .046, .050, .044), (1.02, .042, .046, .042)], color_imp, n=16)
        for f in (.35, .6): m.trazo(m.pegar(['Brazo' + l], [mz(S_, E, f) + V(s*.2, .0, z) for z in (.04, .0, -.04)], [V(-s, 0, 0)]*3, .3), .0030, .003, IMP2, 'Pelo')
        m.pieza('Codo' + l, E, 'Brazo' + l); d0 = uni(W - E); S0, N0 = marco(d0, V(s, 0, 0))
        m.loft([ovalo(E + d0*z, S0, N0, r, r, n=12, p=2.2) for z, r in ((-.024, .054), (-.010, .064), (.010, .064), (.022, .054))], lambda u, k, c, n: mz(IMP1, IMP0, .5 + .4*max(0.0, float(n[1]))), jit=.04)          # manga arremangada
        for z in (-.010, .010): m.tubo([E + d0*z + (S0*math.cos(a) + N0*math.sin(a))*.065 for a in np.linspace(0, TAU, 13)], [.0030]*13, IMP2, n=3, tapas=(False, False))
        m.hueso(E, W, [(.05, .036, .038, .034), (.40, .040, .042, .038), (1.0, .026, .028, .026)], lambda u, k, c, n: mz(PANZA1, PANZA0, .5) if float(np.dot(n, N0)) < -.5 else piel(c, n), n=11)
        for j in range(16):
            f = .2 + .7*m.az.random(); g = m.az.uniform(0, TAU); o = S0*math.cos(g) + N0*math.sin(g)
            if float(np.dot(o, N0)) < -.4: continue
            m.gema(mz(E, W, f) + o*mz(.040, .027, f), o, .0055, .003, VERR1, 'Pelo', n=5)
        if l == 'I':          # pulsera de anzuelos
            for f in (.80,): m.tubo([mz(E, W, f) + (S0*math.cos(a) + N0*math.sin(a))*.030 for a in np.linspace(0, TAU, 13)], [.0022]*13, SOGA1, n=3, tapas=(False, False))
            for a in (.5, 2.1, 3.9): q = mz(E, W, .80) + (S0*math.cos(a) + N0*math.sin(a))*.032; m.tubo([q, q - d0*.004 + (S0*math.cos(a) + N0*math.sin(a))*.006 - Y*.012, q - Y*.016 + d0*.006], [.0018, .0018, .0005], FIERRO0, 'Nuez', n=3)
        else:          # soga enrollada en la muñeca
            for f in (.72, .79, .86): m.tubo([mz(E, W, f) + (S0*math.cos(a) + N0*math.sin(a))*(.031 - .004*f) for a in np.linspace(0, TAU, 11)], [.0042]*11, SOGA0 if f != .79 else SOGA1, n=4, tapas=(False, False))
        m.pieza('Mano' + l, W, 'Codo' + l); d = d0; S2, N2 = marco(d, V(s, 0, 0))
        m.loft([ovalo(W + d*z, S2, N2, w, w*.52, w*.52, n=12, p=2.2) for z, w in ((-.006, .022), (.012, .030), (.030, .032), (.040, .026))], lambda u, k, c, n: mz(PANZA1, PANZA0, .5) if float(np.dot(n, N2)) < -.5 else piel(c, n), jit=.03)
        m.mano[l] = dict(W=W, d=d, S=S2, N=N2)
        m.pieza('Dedos' + l, W + d*.036, 'Mano' + l)
        for j in range(4):          # dedos largos con yemas redondas
            f = (j - 1.5)/1.5; b = W + d*.038 + S2*f*.022; dd = uni(d + S2*f*.30 - N2*.30); L = .046 - .008*abs(f)
            m.tubo([b, b + dd*L*.5, b + dd*L - N2*.010], [.0068, .0058, .0050], lambda u, k, c, n: piel(c, n), n=6)
            m.gema(b + dd*(L + .004) - N2*.012, uni(dd - N2*.5), .0085, .004, mz(PANZA0, V0, .3), 'Nuez', n=7)
        for j in range(4): f = (j - 1.5)/1.5; m.gema(W + d*.040 + S2*f*.022 - N2*.004, uni(d - N2), .0060, .0025, VERR1, 'Pelo', n=5)          # nudillos
        b = W + d*.010 + S2*(-.030); m.pieza('Pulgar' + l, b, 'Mano' + l); dd = uni(d - S2*.9 - N2*.3); m.tubo([b, b + dd*.030], [.0068, .0055], lambda u, k, c, n: piel(c, n), n=6)          # pulgar
        m.gema(b + dd*.034, dd, .0075, .004, mz(PANZA0, V0, .3), 'Nuez', n=7)


# ------------------------------------------------------------------------------ el remo del barquero: pala con un ojo rojo pintado, marcas, bichero de fierro arriba
def remo(m):
    W = m.brazo['D']['W']; md = m.mano['D']; g = W + md['d']*.026 - md['N']*.006
    m.pieza('Remo', g, 'Sapo'); m.remo = dict(g=g)
    x, z = g[0], g[2]; a, b = V(x, .270, z), V(x, .930, z)
    m.tubo([a, mz(a, b, .3) + V(.003, 0, 0), mz(a, b, .6) - V(.003, 0, 0), b], [.0145, .0140, .0135, .0140], [MADERA1, MADERA0, MADERA1, MADERA0], n=8, jit=.06)          # caña
    # pala: ancha abajo, con el ojo pintado de los dos lados y la punta gastada
    S = []
    for y, w in ((.012, .030), (.030, .052), (.090, .058), (.170, .052), (.230, .034), (.270, .016)):
        S.append(biselada(V(x, y, z), X, Z, w, .0090 if y > .02 else .006, b=.6))
    m.loft(S, lambda u, k, q, n_: ROJO2 if q[1] < .045 else mz(MADERA1, MADERA0, .5 + .4*max(0.0, float(n_[1]) + float(abs(n_[2])))), jit=.04)
    for sz in (1, -1):
        c = V(x, .130, z + sz*.0098); nz = V(0, 0, sz)
        m.loft([ovalo(c, X, Y, .034, .020, n=14, p=2.0, fase=.5), ovalo(c + nz*.0008, X, Y, .034, .020, n=14, p=2.0, fase=.5)], BLANCO, tapas=(False, True), jit=0, jit_p=0)
        m.gema(c + nz*.0012, nz, .016, .0012, ROJO, 'Iris', n=10); m.loft([ovalo(c + nz*.0024, X, Y, .004, .014, n=8, p=2.0), ovalo(c + nz*.0026, X, Y, .004, .014, n=8, p=2.0)], NEGRO, tapas=(False, True), jit=0, jit_p=0)
        for k in (-1, 1): m.trazo([(c + V(k*.038, .006, sz*.0008), nz), (c + V(k*.030, .020, sz*.0008), nz), (c + V(0, .025, sz*.0008), nz)], .0030, .001, ROJO3, 'Pelo')          # pestañas
    for y in (.050, .056): m.trazo([(V(x + xx, y, z + .0095), Z) for xx in np.linspace(-.05, .05, 6)], .0030, .001, ROJO3, 'Pelo')
    # banda roja y cuero en la empuñadura
    for y in np.linspace(.300, .330, 3): m.tubo([V(x + .0155*math.cos(q), y, z + .0155*math.sin(q)) for q in np.linspace(0, TAU, 11)], [.0030]*11, ROJO, n=3, tapas=(False, False))
    for y0, y1 in ((g[1] - .040, g[1] + .040), (.640, .700)):
        for y in np.linspace(y0, y1, 7): m.tubo([V(x + .0160*math.cos(q), y + .003*math.sin(q), z + .0160*math.sin(q)) for q in np.linspace(0, TAU, 9)], [.0030]*9, SOGA0 if int(y*220) % 2 else SOGA1, n=4, tapas=(False, False))
    # marcas: uno por cada gato que no pagó
    for i in range(9):
        y = .430 + .016*i + (.010 if i >= 5 else 0); m.caja(V(x, y, z + .013), X, Y, Z, (.006, .0018, .002), MADERA2, b=.3)
    m.caja(V(x, .430 + .016*2 + .002, z + .0145), uni(V(1, .9, 0)), uni(V(-.9, 1, 0)), Z, (.030, .0018, .002), MADERA2, b=.3)
    # bichero: casquillo, gancho y pincho
    c = b + V(0, .008, 0)
    m.tubo([c + V(0, -.020, 0), c + V(0, .004, 0), c + V(0, .016, 0)], [.018, .020, .016], FIERRO1, 'Nuez', n=8)
    for xx in (-.010, .010): m.gema(c + V(xx, -.010, .018), Z, .0035, .002, FIERRO0, 'Nuez', n=5)
    cl = lambda u, k, q, n_: OXIDO if int(u*7) % 3 == 1 else mz(FIERRO1, FIERRO0, max(0.0, float(n_[1]) + .5))
    m.tubo([c + V(0, .014, 0), c + V(0, .090, 0), c + V(0, .120, 0)], [.0090, .0060, .0004], cl, 'Nuez', n=6)
    H = [c + V(0, .020, .004), c + V(0, .040, .040), c + V(0, .070, .058), c + V(0, .098, .050), c + V(0, .110, .030), c + V(0, .100, .016)]
    m.tubo(H, [.0080, .0075, .0070, .0065, .0050, .0006], cl, 'Nuez', n=6, aplana=.7, arriba=X)
    m.tubo([H[-1], H[-1] + V(0, .002, .014)], [.0040, .0004], cl, 'Nuez', n=4)
    # algas colgando del gancho y de la pala
    for k_, (p, L) in enumerate(((H[2] + V(0, -.004, .004), .060), (c + V(.010, .005, -.010), .045), (V(x - .045, .100, z), .055), (V(x + .040, .170, z), .040))):
        m.pieza(f'Alga{k_}', p, 'Remo')
        for j in range(2): m.mechon(p + V(.004*j, 0, .003*j), uni(V(.15*(k_ - 1.5) + .2*j, -1, .1)), L*(1 - .3*j), .006, .0012, ALGA0, ALGA1, arriba=Z, dobla=V(.01, 0, .01), perfil=((0, .8), (.5, 1), (1, .2)), quilla=.2)
        m.mechon(p, uni(V(.15*(k_ - 1.5), -1, .1)), L, .007, .0015, ALGA0, ALGA1, arriba=Z, dobla=V(.01, 0, .01), perfil=((0, .8), (.5, 1), (1, .2)), quilla=.2)


# ------------------------------------------------------------------------------ patas traseras: muslos gruesos y rayados, pies palmeados
def patas(m):
    m.pata = {}
    for l, s in (('D', 1), ('I', -1)):
        H = V(s*.098, .178, -.030); K = V(s*.192, .128, .080); A = V(s*.124, .052, -.036); T = V(s*.150, .010, .160)
        m.pata[l] = dict(H=H, K=K, A=A)
        def rayas(u, k, c, n, H=H, K=K):
            if n[1] < -.4: return mz(PANZA1, PANZA0, .5)
            f = float(np.dot(c - H, uni(K - H)))/float(np.linalg.norm(K - H)); col = piel(c, n)
            return mz(col, V4, .55) if int(f*7 + .3) % 2 else col
        m.pieza('Muslo' + l, H, 'Cuerpo'); m.hueso(H, K, [(-.15, .068, .074, .070), (.30, .074, .080, .074), (.70, .060, .064, .060), (1.08, .040, .042, .040)], rayas, n=18)
        for j in range(18):
            f = .15 + .8*m.az.random(); g = m.az.uniform(0, TAU); S9, N9 = marco(K - H, Y); o = S9*math.cos(g) + N9*math.sin(g)
            if o[1] < -.3: continue
            m.gema(mz(H, K, f) + o*mz(.074, .045, f), o, .0060, .0032, VERR1, 'Pelo', n=5)
        m.pieza('Pierna' + l, K, 'Muslo' + l)
        def rayas2(u, k, c, n, K=K, A=A):
            if n[1] < -.4: return mz(PANZA1, PANZA0, .5)
            f = float(np.dot(c - K, uni(A - K)))/float(np.linalg.norm(A - K)); col = piel(c, n)
            return mz(col, V4, .55) if int(f*5) % 2 else col
        m.hueso(K, A, [(-.10, .036, .038, .036), (.5, .030, .032, .030), (1.05, .022, .024, .022)], rayas2, n=14)
        for j in range(4): f = .2 + .2*j; m.gema(mz(K, A, f) + V(s*.018, .018, .010), uni(V(s, 1, .3)), .0055, .003, VERR1, 'Pelo', n=5)
        if l == 'I':          # venda vieja en la canilla, amarrada con hilo rojo
            for f in (.35, .45, .55): m.tubo([mz(K, A, f) + (marco(A - K)[0]*math.cos(a) + marco(A - K)[1]*math.sin(a))*.034 + uni(A - K)*.006*a/TAU for a in np.linspace(0, TAU, 12)], [.0050]*12, rgb('#e6dcc4') if f != .45 else rgb('#c8b890'), n=4, tapas=(False, False))
            q = mz(K, A, .45) + V(-.034, 0, .006); m.tubo([q, q + V(-.010, -.016, .004)], [.0018, .0018], ROJO, n=3); m.tubo([q, q + V(-.006, -.020, -.004)], [.0018, .0018], ROJO, n=3)
        m.pieza('Pie' + l, A, 'Pierna' + l)
        h = V(A[0], .016, A[2] - .010); d = uni(T - h)
        m.loft([ovalo(mz(h, T, u) + V(0, .006*math.sin(math.pi*u), 0), X, Y, w, a, .010, n=10, p=2.2) for u, w, a in ((-.08, .014, .012), (.15, .026, .022), (.50, .030, .016), (.75, .028, .010), (.85, .022, .008))], lambda u, k, c, n: mz(V2, V1, max(0.0, float(n[1]))*.8), jit=.03)
        m.hueso(A, h + V(0, .012, .010), [(-.2, .022, .024, .022), (1.0, .020, .024, .020)], V2, n=8)
        D = []
        for j in range(5):          # cinco dedos en abanico con yemas, y la membrana entre ellos
            f = (j - 2)/2; b = mz(h, T, .78) + V(f*.022, -.003, 0); dd = uni(V(f*.55 + s*.08, -.05, 1)); L = .060 - .012*abs(f) + (.010 if j == 3 - s else 0)
            P = [b, b + dd*L*.5, b + dd*L - V(0, .004, 0)]; D.append(P)
            m.tubo(P, [.0062, .0052, .0045], lambda u, k, c, n: mz(V2, V1, max(0.0, float(n[1]))), n=5)
            m.gema(P[-1] + dd*.006, dd, .0080, .004, mz(PANZA0, V0, .4), 'Nuez', n=7)
        for a_, b_ in zip(D, D[1:]):
            sec = lambda u: np.array([mz(a_[0], b_[0], .5) + V(0, .002, 0), mz(a_[1], b_[1], .5)*0 + mz(a_[1], a_[2], u*.0)*0 + a_[1] + (a_[2] - a_[1])*u*.6 + V(0, .0015, 0), mz(b_[1], b_[2], u*.6) + V(0, .0015, 0), mz(a_[0], b_[0], .5) - V(0, .0015, 0)])
            Q = [np.array([a_[0], a_[1] + (a_[2] - a_[1])*.7, b_[1] + (b_[2] - b_[1])*.7, b_[0]]) + V(0, .0018, 0), np.array([a_[0], a_[1] + (a_[2] - a_[1])*.7, b_[1] + (b_[2] - b_[1])*.7, b_[0]]) - V(0, .0018, 0)]
            m.loft([Q[0], Q[1]], mz(V2, V3, .3), tapas=(True, True), jit=.03)


# ------------------------------------------------------------------------------ la pipa de caña y la mosca que nunca se come
def pipa(m):
    c = HC + V(.150, LABIO - .002, .072); m.pieza('Pipa', c, 'Sapo'); d = uni(V(.45, -.35, .82)); m.pipa = dict(c=c, d=d)
    m.tubo([c - d*.010, c + d*.050, c + d*.080], [.0052, .0050, .0046], lambda u, k, q, n_: mz(rgb('#c8b070'), rgb('#9a8048'), .5 + .5*math.sin(u*30)), n=6)
    for f in (.30, .62): m.tubo([c + d*.080*f + (marco(d)[0]*math.cos(a) + marco(d)[1]*math.sin(a))*.0060 for a in np.linspace(0, TAU, 9)], [.0016]*9, rgb('#7a6034'), n=3, tapas=(False, False))
    b = c + d*.086 - Y*.004
    m.loft([ovalo(b + Y*y, X, Z, r, r, n=10, p=2.1) for y, r in ((-.016, .006), (-.012, .016), (.002, .019), (.016, .018), (.020, .015))], lambda u, k, q, n_: mz(MADERA2, MADERA0, .3 + .5*max(0.0, float(n_[1]))), jit=.04)
    m.loft([ovalo(b + Y*.017, X, Z, .014, .014, n=8, p=2), ovalo(b + Y*.020, X, Z, .009, .009, n=8, p=2)], BLANCO, 'FxSol', jit=0, jit_p=0)
    m.pieza('Brasa', b + Y*.022, 'Pipa')
    for k in range(3): a = TAU*k/3; m.gema(b + Y*.022 + V(math.cos(a)*.005, 0, math.sin(a)*.005), Y, .0040, .004, BLANCO, 'FxSol', n=5)

def mosca(m):
    o = V(0, .90, .25); m.pieza('Mosca', o, 'Sapo'); K = 2.0
    m.loft([ovalo(o + Z*z*K, X, Y, w*K, w*.9*K, n=8, p=2.1) for z, w in ((-.010, .002), (-.006, .0060), (.002, .0070), (.008, .0055), (.012, .0060), (.016, .0040))], lambda u, k, c, n: mz(NEGRO, rgb('#2a4a3a'), max(0.0, float(n[1]))), 'Nuez', jit=.04)
    for s in (1, -1):
        m.gema(o + V(s*.0040, .0020, .0150)*K, uni(V(s, .2, .6)), .0034*K, .002*K, ROJO, 'Iris', n=6)
        m.pieza('Ala' + ('D' if s > 0 else 'I'), o + V(s*.003, .005, .004)*K, 'Mosca')
        m.mechon(o + V(s*.003, .005, .004)*K, uni(V(s*.9, .25, -.35)), .016*K, .0060*K, .0008, rgb('#e0eef4'), rgb('#b8d0dc'), arriba=Y, perfil=((0, .5), (.5, 1), (1, .4)), quilla=.2)
        for z in (-.002, .004): m.tubo([o + V(s*.003, -.004, z)*K, o + V(s*.009, -.010, z + .002)*K], [.0008*K, .0005*K], NEGRO, n=3)
    m.en('Mosca')


# ------------------------------------------------------------------------------ efectos escondidos
FX = dict(Gota=14, Burbuja=6, Humo=8, Estrella=3, Chapo=6, Moneda=6, Hoja=4, Renacuajo=4, Destello=3)
def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Sapo', escala=.002)
    for i in range(FX['Gota']):
        chico(f'FxGota{i}'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.014, .002), (-.010, .010), (.000, .012), (.010, .008), (.022, .001))], AGUA0 if i % 2 else AGUA1, 'FxAgua', jit=.03)
    for i in range(FX['Burbuja']):
        chico(f'FxBurbuja{i}'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=10, p=2) for y, r in ((-.040, .004), (-.030, .028), (-.010, .040), (.010, .040), (.030, .028), (.040, .004))], mz(AGUA0, BLANCO, .3), 'FxAgua', jit=0, jit_p=0)
        m.gema(o + V(-.016, .018, .030), uni(V(-.4, .5, 1)), .008, .002, BLANCO, 'Brillo', n=5)
    for i in range(FX['Humo']):          # humo de la pipa: verdoso y espeso
        chico(f'FxHumo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=9, p=2) for y, r in ((-.055, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .012))], mz(HUMO0, HUMO1, .5*(i % 2)), jit=.06)
        for k in range(3): a = TAU*k/3 + i; m.gema(o + V(math.cos(a)*.045, .01, math.sin(a)*.045), uni(V(math.cos(a), .3, math.sin(a))), .014, .008, mz(HUMO0, BLANCO, .3), 'Pelo', n=5)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat in ((.090, .036, .022, 'FxRojo'), (.050, .022, .030, 'Brillo')):
            A = [V(math.cos(TAU*k/10), math.sin(TAU*k/10), 0)*(r1 if k % 2 == 0 else r2) for k in range(10)]
            for s in (1, -1):
                for k in range(10): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % 10]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Chapo']):          # salpicón de agua de pantano
        chico(f'FxChapo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=8, p=2) for y, r in ((-.040, .010), (-.024, .036), (.004, .044), (.026, .030), (.040, .008))], mz(AGUA1, rgb('#4a7a5a'), .4*(i % 2)), 'FxAgua', jit=.06)
    for i in range(FX['Moneda']): chico(f'FxMoneda{i}'); m.gema(o, Z, .018, .003, rgb('#f0c858'), 'Nuez', n=10)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo')
    chico('FxMarca')          # círculo rojo en el suelo donde va a caer
    m.tubo([o + V(.30*math.sin(a), .006, .30*math.cos(a)) for a in np.linspace(0, TAU, 33)], [.012]*33, BLANCO, 'FxRojo', n=4, tapas=(False, False))
    m.tubo([o + V(.18*math.sin(a), .006, .18*math.cos(a)) for a in np.linspace(0, TAU, 25)], [.006]*25, BLANCO, 'FxRojo', n=4, tapas=(False, False))
    for k in range(3):
        a = TAU*k/3; q = o + V(.12*math.sin(a), .006, .12*math.cos(a)); m.tubo([q, o + V(.24*math.sin(a), .006, .24*math.cos(a))], [.010, .002], BLANCO, 'FxRojo', n=4)
    chico('FxOnda')          # ola de agua al caer: aro azul que se abre
    m.loft([np.array([o + V(math.cos(TAU*k/22)*r, y, math.sin(TAU*k/22)*r) for k in range(22)]) for r, y in ((.30, 0), (.35, .05), (.41, .03), (.44, 0))], lambda u, k, q, n: mz(AGUA0, AGUA1, u), 'FxAgua', jit=.06, tapas=(False, False))
    chico('FxAnillo')          # croar: anillo de sonido que empuja
    m.loft([np.array([o + V(math.cos(TAU*k/24)*r, y, math.sin(TAU*k/24)*r) for k in range(24)]) for r, y in ((.30, -.025), (.33, 0), (.30, .025), (.27, 0), (.30, -.025))], BLANCO, 'FxVerde', jit=0, jit_p=0, tapas=(False, False))
    chico('FxLengua')          # la lengua estirada: mide 1 hacia +y, el clip la estira
    m.tubo([o + V(0, y, 0) for y in np.linspace(0, 1, 9)], [.020, .018, .016, .015, .015, .015, .015, .016, .018], lambda u, k, q, n: mz(LENGUA, BOCA0, .3 + .3*math.sin(u*40)), 'Nuez', n=8)
    chico('FxPunta')          # la punta pegajosa de la lengua
    m.loft([ovalo(o + Y*y, X, Z, r, r*.9, n=10, p=2) for y, r in ((-.030, .010), (-.020, .030), (.000, .036), (.020, .030), (.032, .010))], mz(LENGUA, BLANCO, .1), 'Nuez', jit=.03)
    chico('FxBaba')          # escupitajo venenoso
    m.loft([ovalo(o + Z*z, X, Y, r, r, n=10, p=2) for z, r in ((-.060, .004), (-.040, .018), (-.010, .032), (.016, .034), (.032, .020), (.040, .004))], BLANCO, 'FxVerde', jit=.04)
    for k in range(4): a = TAU*k/4; m.gema(o + V(math.cos(a)*.020, math.sin(a)*.020, -.040), Z*-1, .008, .010, BLANCO, 'FxVerde', n=5)
    chico('FxCharco')          # charco verde venenoso que deja
    m.loft([np.array([o + V(math.cos(TAU*k/16)*r*(1 + .2*math.sin(3*TAU*k/16)), y, math.sin(TAU*k/16)*r*(1 + .2*math.sin(3*TAU*k/16))) for k in range(16)]) for r, y in ((.22, .003), (.20, .010), (.04, .012))], lambda u, k, q, n: mz(rgb('#3a6a1a'), BLANCO, .2*u), 'FxVerde', jit=.04, tapas=(False, True))
    chico('FxBarro')          # bola de barro que tira con el remo
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=10, p=2) for y, r in ((-.045, .010), (-.030, .036), (0, .046), (.030, .036), (.045, .010))], lambda u, k, q, n: mz(rgb('#5a4a2a'), rgb('#3a3018'), .5 + .5*math.sin(q[0]*90)), jit=.10)
    for k in range(3): a = TAU*k/3; m.mechon(o + V(math.cos(a)*.030, .030, math.sin(a)*.030), uni(V(math.cos(a), .4, math.sin(a))), .040, .008, .002, ALGA0, ALGA1, arriba=Y)
    chico('FxTajo')          # arco que deja el barrido del remo
    Q = []
    for j in range(10): a = mz(-1.4, 1.4, j/9); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/9); Q.append(np.array([o + d*(.60 + .050*f), o + d*.58 + V(0, .022*f, 0), o + d*(.60 - .070*f), o + d*.58 - V(0, .022*f, 0)]))
    m.loft(Q, BLANCO, 'FxAgua', jit=0, jit_p=0)
    for i in range(FX['Hoja']):          # nenúfares chicos que vuelan con el agua
        chico(f'FxHoja{i}'); A = np.linspace(.35, TAU - .05, 14); r = .040 + .008*(i % 2)
        m.loft([np.array([o + V(math.cos(a)*r*f, .003*(1 - f), math.sin(a)*r*f) for a in A] + [o + V(math.cos(a)*r*f, -.003*(1 - f), math.sin(a)*r*f) for a in A[::-1]]) for f in (.05, .6, 1.0)], lambda u, k, q, n: NENU0 if n[1] > 0 else NENU3, jit=.03)
    for i in range(FX['Renacuajo']):          # renacuajos que saltan del agua
        chico(f'FxRenacuajo{i}')
        m.loft([ovalo(o + Z*z, X, Y, w, w*.85, n=9, p=2.1) for z, w in ((-.012, .004), (-.004, .012), (.008, .014), (.016, .010), (.020, .003))], lambda u, k, q, n: mz(rgb('#2a2a20'), rgb('#5a5a3a'), max(0.0, float(n[1]))), 'Nuez', jit=.04)
        m.mechon(o + Z*-.010, uni(V(.3*math.sin(i), 0, -1)), .040, .010, .0015, rgb('#3a3a2a'), rgb('#8a8a6a'), arriba=Y, dobla=V(.02*(1 if i % 2 else -1), 0, 0), perfil=((0, .6), (.5, 1), (1, .1)), quilla=.2)
        for s_ in (1, -1): m.gema(o + V(s_*.008, .006, .014), uni(V(s_, .4, .5)), .0030, .002, BLANCO, 'Brillo', n=5)
    for i in range(FX['Destello']):          # destello del golpe: estrella de rayos blancos y amarillos
        chico(f'FxDestello{i}')
        for k in range(8):
            a = TAU*k/8 + .2*i; d = V(math.cos(a), math.sin(a), 0); L = .11 if k % 2 == 0 else .07
            m.mechon(o, d, L, .016, .003, BLANCO, rgb('#fff2a0'), arriba=Z, perfil=((0, .5), (.25, 1), (1, .0)), quilla=1.0, mat='Brillo')
        m.gema(o, Z, .028, .010, BLANCO, 'Brillo', n=10)
    chico('FxOla')          # ola del pantano: una pared de agua curva con espuma
    Q = []
    for j in range(9):
        a = mz(-.9, .9, j/8); d = V(math.sin(a), 0, math.cos(a)); f = math.cos(a*1.2)
        Q.append(np.array([o + d*.32 + V(0, .002, 0), o + d*.34 + V(0, .10*f, 0) + d*.02, o + d*.30 + V(0, .16*f, 0), o + d*.26 + V(0, .12*f, 0) - d*.02, o + d*.25 + V(0, .002, 0)]))
    m.loft(Q, lambda u, k, q, n: BLANCO if q[1] - o[1] > .12 else mz(AGUA1, AGUA0, (q[1] - o[1])/.14), 'FxAgua', jit=.04)
    chico('FxBurbujota')          # burbuja trampa
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=16, p=2) for y, r in ((-.20, .01), (-.17, .10), (-.10, .17), (0, .20), (.10, .17), (.17, .10), (.20, .01))], mz(AGUA0, BLANCO, .35), 'FxAgua', jit=0, jit_p=0)
    for a_, b_, rr in ((-.08, .10, .030), (-.05, .14, .014)): m.gema(o + V(a_, b_, .14), uni(V(a_, b_, .14)), rr, .004, BLANCO, 'Brillo', n=7)
    chico('FxArco')          # estela de agua del remo: media luna azul
    Q = []
    for j in range(12): a = mz(-1.6, 1.6, j/11); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/11); Q.append(np.array([o + d*(.62 + .05*f), o + d*.60 + V(0, .030*f, 0), o + d*(.60 - .09*f), o + d*.60 - V(0, .030*f, 0)]))
    m.loft(Q, lambda u, k, q, n: mz(AGUA0, BLANCO, .3*math.sin(math.pi*u)), 'FxAgua', jit=0, jit_p=0)
    emociones(m)
    chico('FxZzz')          # burbuja de dormir que sale de la nariz
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.050, .004), (-.036, .036), (-.012, .050), (.012, .050), (.036, .036), (.050, .004))], mz(AGUA0, BLANCO, .5), 'FxAgua', jit=0, jit_p=0)


# ------------------------------------------------------------------------------ lo que siente, dibujado en la cara: escondido hasta que lo usa un clip
def emociones(m):
    def fx(n, p, padre='Sapo'): m.pieza(n, p, padre, escala=.002)
    for l, s in (('D', 1), ('I', -1)):
        E_ = m.ojo[l]; c, e, S, N = E_['c'], E_['e'], E_['S'], E_['N']; r = OJO['r']; f0 = c + e*r*1.12
        fx('FxFeliz' + l, f0)          # ojos felices: un arco ^ sobre el párpado cerrado
        m.tubo([f0 + S*r*.55*math.cos(a) + N*r*.45*math.sin(a) - N*r*.12 for a in np.linspace(.15, math.pi - .15, 9)], [.0060]*9, NEGRO, n=5)
        fx('FxX' + l, f0)          # nocaut: una X
        for k in (1, -1): m.tubo([f0 - S*r*.45 - N*r*.45*k, f0 + S*r*.45 + N*r*.45*k], [.0065, .0065], NEGRO, n=5)
        fx('FxEspiral' + l, f0)          # mareado: espiral
        m.tubo([f0 + (S*math.cos(a) + N*math.sin(a))*r*.62*a/(TAU*2.2) + e*.001*a for a in np.linspace(.2, TAU*2.2, 26)], [.0040]*26, NEGRO, n=4)
        q = c + N*(-r*.55) + e*r*.75 + S*s*r*.15; fx('FxLagrima' + l, q)          # chorrito de lágrimas que baja por la mejilla
        m.tubo([q, q + V(s*.010, -.030, .006), q + V(s*.016, -.065, .004), q + V(s*.018, -.090, .000)], [.0080, .0090, .0100, .0060], AGUA0, 'FxAgua', n=6)
        m.loft([ovalo(q + V(s*.018, -.098 + y, 0), X, Z, rr, rr, n=8, p=2) for y, rr in ((-.010, .002), (-.006, .010), (.002, .011), (.010, .004))], AGUA0, 'FxAgua')
        q = HC + V(s*.150, LABIO + .015, .040); fx('FxRubor' + l, q)          # rubor
        m.loft([ovalo(q + V(s*.002*y, 0, 0) + uni(V(s, .1, .5))*y, Z, Y, rr, rr*.6, n=12, p=2) for y, rr in ((-.002, .026), (.003, .028), (.005, .018))], rgb('#ff7090'), 'FxRojo', jit=0, jit_p=0)
        q = HC + V(s*.200, .060, -.020); fx('FxSudor' + l, q)          # gotón de sudor
        m.loft([ovalo(q + Y*y, X, Z, rr, rr, n=10, p=2) for y, rr in ((.026, .001), (.016, .008), (0, .016), (-.012, .014), (-.018, .004))], AGUA0, 'FxAgua')
        m.gema(q + V(s*-.004, .002, .014), Z, .004, .001, BLANCO, 'Brillo', n=5)
    q = HC + V(.120, .150, .020); fx('FxVena', q)          # vena de enojo: cuatro arcos rojos
    for k in range(4):
        a = TAU*k/4 + math.pi/4; cc = q + V(math.cos(a)*.022, math.sin(a)*.022, 0)
        m.tubo([cc + V(math.cos(a + b)*.014, math.sin(a + b)*.014, 0) for b in np.linspace(-1.9, 1.9, 7)], [.0055]*7, ROJO, 'FxRojo', n=4)
    q = HC + V(-.080, .260, .060); fx('FxPregunta', q)          # signo de pregunta
    m.tubo([q + V(.030*math.sin(a), .040 + .030*math.cos(a), 0) for a in np.linspace(-1.6, 2.6, 11)] + [q + V(0, .010, 0)], [.0110]*12, BLANCO, 'Brillo', n=6)
    m.gema(q + V(0, -.016, 0), Z, .012, .008, BLANCO, 'Brillo', n=8)
    for i in range(3):          # corazones (le encanta la plata)
        q = HC + V(-.08 + .08*i, .24 + .03*(i % 2), .05); fx(f'FxCorazon{i}', q)
        for s_ in (1, -1): m.loft([ovalo(q + V(s_*.016, .010, 0) + V(s_*.004, -.010, 0)*f, X, Y, .016*(1 - .4*f), .016*(1 - .4*f), n=10, p=2) for f in (0,)] + [np.array([q + V(s_*.010, -.020, 0)]*10)], ROJO, 'FxRojo', jit=0, jit_p=0)
        m.gema(q + V(0, -.004, 0), Z, .024, .010, ROJO, 'FxRojo', n=4)
    for i in range(3):          # notas musicales (cuando croa contento)
        q = HC + V(.12 - .06*i, .22 + .04*i, .06); fx(f'FxNota{i}', q)
        m.loft([ovalo(q + Z*z, X, Y, .014, .010, n=10, p=2) for z in (-.004, .004)], BLANCO, 'Brillo', jit=0, jit_p=0); m.tubo([q + V(.012, 0, 0), q + V(.012, .050, 0)], [.0030, .0030], BLANCO, 'Brillo', n=4)
        m.mechon(q + V(.012, .050, 0), uni(V(1, -.6, 0)), .022, .006, .002, BLANCO, BLANCO, arriba=Z, mat='Brillo')
    q = HC + V(0, .34, -.02); fx('FxNube', q)          # nubarrón de pena con lluvia
    for a_, r_ in ((-.06, .040), (0, .055), (.06, .042), (-.03, .040), (.035, .040)): m.loft([ovalo(q + V(a_, y, (.0 if r_ < .045 else -.01)), X, Z, rr, rr, n=10, p=2) for y, rr in ((-.6*r_, .2*r_), (-.3*r_, .9*r_), (0, r_), (.4*r_, .8*r_), (.7*r_, .1*r_))], rgb('#606878'), jit=.05)
    for k in range(5): m.tubo([q + V(-.06 + .03*k, -.05 - .02*(k % 2), 0), q + V(-.065 + .03*k, -.09 - .02*(k % 2), 0)], [.0030, .0010], AGUA0, 'FxAgua', n=4)


def construir(con_clips=True, solo=None):
    m = Modelo('Sapo_barquero', 19); materiales(m)
    tronco(m); impermeable(m); bandolera(m); cinturon(m); panuelo(m); cabeza(m); ojos(m); sombrero(m); brazos(m); remo(m); patas(m); pipa(m); mosca(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Ojo', 'Parpado', 'Mosca', 'Ala', 'Remo', 'Pipa', 'Brasa', 'Buche'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo', 'Iris', 'FxSol', 'FxRojo', 'FxVerde', 'FxAgua'), dist=.34, minimo=.42, gama=.80, tinte=(1.0, .96, .88))
    if con_clips:
        import sapo_clips; sapo_clips.animar(m, solo)
    return m


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/sapo/Sapo_barquero.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = construir(solo != {'-'}, None if solo in (None, {'-'}) else solo); print(m.escribir(sal))
