"""Ardilla bellotera (Bosque de los Bigotes, Nv 3), rehecha desde cero como personaje.

Quién es: una acaparadora de bellotas, acelerada y desconfiada, que jura que todos le quieren robar. Todo lo que lleva encima lo
cuenta: casco de cúpula de bellota con una pluma y una mariquita que vive ahí, resortera de rama, bandolera con bellotas de munición (en
una vive un gusanito), bolso de cáscara de nuez, bufanda y faldón de hojas de roble, y una cola que usa de despensa, con el cartel de
«se busca» del Ratón ladrón clavado atrás. Su bellota favorita tiene carita tallada. Nada de metal: cuero, madera, cáscaras y hojas.

Los ojos son esferas con párpados que giran sobre ellas: según dónde se junten y cuánto se inclinen, sale contenta, enojada o asustada.
Las piezas Fx (estrellas, polvo, migas, el «!»...) van escondidas en escala 0.002 y las usan los clips de ardilla_clips.py.

Uso: python3 herramientas/ardilla.py [salida.glb]   (por defecto arte3d/pruebas/ardilla/Ardilla_bellotera.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

R0, R1, R2, R3, R4, R5 = (rgb(c) for c in ('#ffb955', '#ff9a3a', '#f07a29', '#cd5519', '#94340f', '#5a1d0b'))          # pelaje
C0, C1, C2 = (rgb(c) for c in ('#fff7e6', '#ffe8c2', '#f4cb90'))                                                       # crema
G0, G1, G2 = (rgb(c) for c in ('#8a4526', '#5d2814', '#38160c'))                                                       # guantes y pies
N0, N1, N2, N3 = (rgb(c) for c in ('#ffc766', '#dc9136', '#a45c1c', '#6b3510'))                                        # bellota
K0, K1, K2, K3 = (rgb(c) for c in ('#c0925e', '#96683b', '#6b4524', '#402512'))                                        # cúpula y corteza
H0, H1, H2, H3 = (rgb(c) for c in ('#c3e35f', '#86bf3e', '#4f8c2c', '#2c5c20'))                                        # hojas
L0, L1, L2, HILO = (rgb(c) for c in ('#b87440', '#8c4f27', '#5b2f17', '#f3dcab'))                                      # cuero
T0, T1 = rgb('#e8483c'), rgb('#a3202b')                                                                                # tela roja
I0, I1, I2, I3 = (rgb(c) for c in ('#d2f268', '#6fd044', '#259043', '#0d3a22'))                                        # iris
A0, A1, A2, A3 = (rgb(c) for c in ('#a8e0ff', '#4aa3ee', '#2360b8', '#152347'))                                        # pluma
P0, P1, TINTA = rgb('#f8e7bb'), rgb('#dcbd7f'), rgb('#3b2317')                                                         # pergamino
BLANCO, NEGRO, OJO, NARIZ, BOCA, LENGUA, ROSA = (rgb(c) for c in ('#fffdf4', '#17100f', '#1d0c0a', '#4a1c1a', '#5c1520', '#e07a78', '#f08a74'))
DIENTE, DIENTE2, ORO = rgb('#fffaf0'), rgb('#f2dfba'), rgb('#ffc629')

PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))          # mechón largo y afinado
CORTO = ((0, .62), (.42, 1.0), (1, 0))
HC = V(0, .672, .030)                                       # centro de la cabeza


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # lustre de bellota
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxNaranja', (0.03, 0.02, 0.01), emis=(1.0, 0.42, 0.10), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)


# ------------------------------------------------------------------------------ ayudas
def peinar(m, pieza, rayos, flujo, L, w, c0, c1, alza=.24, t=.018, adentro=.10, perfil=PLUMA):
    """Pelo que sigue la piel. rayos = [(origen, dirección, f)], con f de -1 a 1 (los del centro van encima); flujo = hacia dónde se
    peina (vector o función del punto). Primero busca la piel de toda la fila, así ninguna se apoya en la anterior."""
    Q = [(q, r[2]) for q, r in zip(m.pegar([pieza], [r[0] for r in rayos], [r[1] for r in rayos], .8), rayos) if q is not None]; val = lambda c, f: c(f) if callable(c) else c
    for (p, n), f in sorted(Q, key=lambda q: -abs(q[1])):
        fl = np.asarray(flujo(p) if callable(flujo) else flujo, float); tg = uni(fl - n*np.dot(fl, n))
        m.mechon(p - n*.006, uni(tg + n*alza), L*(1 - .22*f*f)*(1 + m.az.uniform(-.07, .07)), w, t, val(c0, f), val(c1, f), arriba=n, dobla=-n*adentro, perfil=perfil)

def vuelta(c, y, medio, abre, n, r=.45):
    """Rayos en abanico alrededor de un eje vertical: medio = ángulo del centro (0 adelante, pi atrás), abre = cuánto a cada lado."""
    out = []
    for i in range(n):
        f = (i - (n - 1)/2)/max(1, (n - 1)/2); a = medio + f*abre; d = V(math.sin(a), 0, math.cos(a)); out.append((V(c[0], y, c[2]) + d*r, -d, f))
    return out

def escamas(m, c, eje, radios, alturas, cuantas, L, w, cols, arriba=Z):
    """Escamas de cúpula de bellota, en filas trabadas."""
    S, N = marco(eje, arriba)
    for f, (r, h) in enumerate(zip(radios, alturas)):
        n = cuantas[f]
        for i in range(n):
            g = TAU*(i + .5*(f % 2))/n; o = S*math.cos(g) + N*math.sin(g); p = c + eje*h + o*r; nor = uni(o + eje*(.35 + .55*f)); d = uni(-eje*1.0 + o*(.55 + .10*f)); m.mechon(p - nor*.004, d, L[f], w[f], .0095*w[f]/.02, cols[(i + f) % 2], cols[2], arriba=nor, perfil=((0, .72), (.45, 1.0), (1, .10)), jit_p=.05)

def bellota_chica(m, c, eje, k=1.0, arriba=Z, tono=0.0):
    """Bellota de munición: pocas caras. k = 1 mide 0.056 de alto."""
    e = uni(eje); S, N = marco(e, arriba); c = np.asarray(c, float); a = lambda y, r: ovalo(c + e*y*k, S, N, r*k, r*k, n=7, p=2)
    m.loft([a(-.030, .003), a(-.021, .012), a(-.004, .0185), a(.010, .0170)], lambda u, q, x, n: mz(mz(mz(N2, N1, min(1, u*1.6)), N0, max(0, np.dot(n, uni(V(-.4, .6, .7))))*.5), N3, tono), 'Nuez', jit=.03)
    m.loft([a(.006, .0200), a(.012, .0225), a(.021, .0165), a(.026, .0060)], [K2, K1, K0], jit=.12); m.loft([a(.025, .0038), a(.034, .0030)], K2, jit=0)

def hoja(m, p0, d, L, w, arriba, c0, c1, dobla=(0, 0, 0), pliegue=.30):
    """Hoja de roble con lóbulos: dos mitades plegadas por la nervadura, con espesor."""
    p0, d, g = np.asarray(p0, float), uni(d), np.asarray(dobla, float); B = [(0, .07), (.10, .20), (.21, .36), (.29, .21), (.43, .52), (.53, .28), (.68, .50), (.78, .24), (.90, .24), (1.0, .02)]; esp = .0045
    def pt(u, x, cara): c = p0 + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, arriba); return c + S*x*w + N*(-abs(x)*w*pliegue + (esp if cara > 0 else -esp))
    for s in (1, -1):
        for i in range(len(B) - 1):
            (u0, w0), (u1, w1) = B[i], B[i + 1]; col = mz(c0, c1, (u0 + u1)/2)*(1.0 if s > 0 else .86)
            for cara in (1, -1):
                q = np.array([pt(u0, 0, cara), pt(u0, s*w0, cara), pt(u1, s*w1, cara), pt(u1, 0, cara)]); n = Modelo._normal(q)
                if np.linalg.norm(n) < 1e-10: continue
                n = uni(n); S, N = marco(d, arriba)
                if np.dot(n, N)*cara < 0: q, n = q[::-1], -n
                m.cara(q, n, np.clip(col*(1 if cara > 0 else .62)*(1 + m.az.uniform(-.05, .05)), 0, 1), 'Pelo')
    m.tubo([p0 + (d*u + g*u*u)*L + marco(d + 2*g*u, arriba)[1]*.004 for u in (-.14, .3, .96)], [.0058, .0046, .0012], mz(c1, C1, .35), n=4, jit=0)

def cinta(m, pts, w, t, col, mat='Pelo', tapas=(True, True)):
    """Tira plana de cuero por una línea de [(punto, normal)]."""
    S_ = []
    for i, (p, n) in enumerate(pts):
        d = uni(pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); S_.append(np.array([p + s*w - n*.004, p + s*w*.94 + n*t, p - s*w*.94 + n*t, p - s*w - n*.004]))
    m.loft(S_, col, mat, tapas, jit=.05)

def trenza(m, c, rx_, rz_, ondas, gr, cols, n=28, dy=lambda a: 0.0, lado=5):
    """Dos cuerdas que se cruzan alrededor del cuerpo."""
    for f, col in ((0, cols[0]), (.5, cols[1])):
        m.tubo([V(c[0] + (rx_ + gr*.6*math.sin(a*ondas + TAU*f))*math.sin(a), c[1] + dy(a) + gr*math.cos(a*ondas + TAU*f), c[2] + (rz_ + gr*.6*math.sin(a*ondas + TAU*f))*math.cos(a)) for a in np.linspace(0, TAU, n + 1)], [gr]*(n + 1), col, n=lado, tapas=(False, False))


# ------------------------------------------------------------------------------ tronco
#          y     ancho adelante atrás  corrimiento z
CADERA = [(.126, .070, .060, .070, -.012), (.146, .120, .106, .120, -.010), (.184, .153, .141, .151, -.006), (.232, .164, .154, .158, 0), (.284, .159, .149, .149, .004), (.330, .147, .137, .131, .007), (.366, .131, .122, .113, .009), (.392, .094, .088, .081, .010)]
PECHO = [(.284, .090, .088, .078, .008), (.324, .122, .115, .106, .010), (.360, .139, .131, .121, .012), (.402, .140, .135, .122, .013), (.452, .126, .124, .110, .016), (.502, .100, .100, .092, .020), (.540, .062, .062, .060, .022)]

def color_tronco(u, k, c, n):
    if n[2] > .48 and abs(c[0]) < .084 + .20*max(0, .30 - abs(c[1] - .24)): return mz(C1, C2, min(1, max(0, (.34 - c[1])/.24)))          # pancita
    if n[1] < -.55: return C2
    a = min(1, max(0, (c[1] - .12)/.36)); return mz(mz(R3, R2, a), R1, .25*max(0, n[1]))

def tronco(m):
    m.pieza('Ardilla', (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), 'Ardilla')
    m.pieza('Cadera', (0, .235, -.012), 'Cuerpo'); m.pieza('Panza', (0, .235, -.012), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in CADERA], color_tronco)
    m.pieza('Pecho', (0, .335, -.008), 'Cadera'); m.pieza('Torso', (0, .335, -.008), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in PECHO], color_tronco)

def pelo_tronco(m):
    """Pechera crema esponjosa y lomo rojo en capas."""
    ab = V(0, -1, 0); lom = lambda a, b, k: (lambda f: mz(mz(a, b, k), R1, .22*abs(f)))
    m.en('Torso'); e = V(0, 0, .014)
    for y, n, k in ((.366, 7, 0), (.416, 7, .4), (.466, 6, 1)): peinar(m, 'Torso', vuelta(e, y, 0, .92 - .10*k, n), ab, .104, .036, mz(C2, C1, .4 + .6*k), mz(C1, C0, k), alza=.26)
    for y, n, k in ((.372, 8, .4), (.430, 7, .7), (.486, 6, 1)): peinar(m, 'Torso', vuelta(e, y, math.pi, 1.36, n), ab, .112, .040, lom(R4, R3, k), lom(R3, R1, .3 + .5*k), alza=.24)
    m.en('Panza'); e = V(0, 0, 0)
    for y, n, k in ((.176, 7, .3), (.232, 8, .4), (.290, 8, .5), (.338, 8, .6)): peinar(m, 'Panza', vuelta(e, y, math.pi, 1.30, n), ab, .104, .042, lom(R4, R3, k), lom(R3, R2, .3 + k), alza=.24)
    for s in (1, -1):
        for y in (.226, .322): peinar(m, 'Panza', vuelta(e, y, s*.98, .34, 3), V(-s*.18, -1, 0), .100, .036, R3, R1, alza=.22)


# ------------------------------------------------------------------------------ patas
def piernas(m):
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = V(s*.084, .216, -.008), V(s*.112, .122, .044), V(s*.104, .046, -.030)
        m.pieza('Muslo' + l, cad, 'Cadera')
        m.hueso(cad, rod, [(-.42, .046, .050, .054), (-.12, .076, .078, .082), (.25, .085, .086, .086), (.62, .076, .078, .076), (.96, .060, .060, .058), (1.18, .036, .036, .036)], lambda u, k, c, n: mz(R3, R1, min(1, max(0, .35 + .5*n[1]))) if s*n[0] > -.35 else R4, n=11, p=2.2)
        ce = mz(cad, rod, .4)
        for y, n_, L, k in ((.128, 7, .078, .5), (.170, 8, .092, .75), (.212, 7, .090, 1)): peinar(m, 'Muslo' + l, vuelta(ce, y, s*1.35, 1.75, n_, .3), V(s*.10, -1, -.12), L, .036, mz(R4, R3, k), mz(R2, R1, k), alza=.30)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l)
        m.hueso(rod, tob, [(-.15, .036, .038, .038), (.15, .042, .044, .044), (.55, .036, .038, .038), (.95, .030, .031, .031), (1.18, .024, .024, .024)], [R3, R4, G1, G1], n=8, p=2.2)
        if s > 0:          # rodillera: media cáscara de avellana con su cordón
            d = uni(V(.12, .25, 1)); S, N = marco(d, Y); c = rod + d*.034 + V(0, -.010, 0)
            m.loft([ovalo(c + d*z, S, N, r, r*1.12, n=9, p=2) for z, r in ((-.014, .036), (.004, .035), (.018, .026), (.026, .012))], [N3, N2, N1], 'Nuez', tapas=(False, True), jit=.05); m.gema(c + d*.026, d, .007, .008, N3, 'Pelo', n=5)
            m.tubo([rod + V(.041*math.sin(a), -.012 - .004*math.cos(a), .041*math.cos(a)) for a in np.linspace(.6, TAU - .6, 9)], [.0055]*9, L2, n=4)
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l)
        m.loft([ovalo(V(s*x, y, z), X*s, Y, w, a, b, n=8, p=2.4) for z, x, y, w, a, b in ((-.076, .103, .032, .017, .015, .019), (-.058, .103, .036, .032, .029, .032), (-.012, .105, .036, .037, .031, .033), (.048, .110, .031, .042, .026, .029), (.104, .115, .026, .047, .021, .024), (.134, .117, .023, .040, .015, .020))],
               lambda u, k, c, n: G0 if n[1] > .55 else (G1 if n[1] > -.4 else G2))
        for x, z, r, ap in ((.112, .088, .026, .80), (.104, -.036, .021, 1.05)): m.gema(V(s*x, .0055, z), -Y, r, .0040, ROSA, 'Pelo', n=8, h2=.006, arriba=Z, aplana=ap)          # almohadillas
        for i in range(4):          # dedos con uñita
            f = (i - 1.5)/1.5; p0 = V(s*.117 + s*.034*f, .021, .124 - .010*abs(f)); d = uni(V(s*.20*f, -.04, 1))
            m.hueso(p0, p0 + d*.052, [(0, .011, .013, .012), (.45, .0135, .0145, .0135), (.85, .011, .011, .011), (1.0, .005, .006, .006)], [G0, G1], n=6, p=2.2)
            m.gema(p0 + d*.026 - V(0, .0125, 0), -Y, .0095, .0024, ROSA, 'Pelo', n=6, h2=.004, arriba=Z)
            m.mechon(p0 + d*.046 + V(0, .001, 0), uni(d + V(0, -.25, 0)), .022, .0056, .0060, G2, OJO, perfil=((0, 1), (1, 0)))

def brazos(m):
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = V(s*.118, .452, .018), V(s*.186, .360, .000), V(s*.170, .346, .126)
        m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.24, .024, .026, .026), (-.05, .044, .046, .044), (.30, .048, .050, .048), (.75, .040, .042, .040), (1.12, .030, .032, .030)], [R1, R2, R3], n=9, p=2.2)
        dr = uni(cod - hom); S, N = marco(dr, V(s, .2, 0))
        for t, L, n_ in ((.02, .080, 6), (.46, .082, 7)):
            Q = []
            for i in range(n_): g = (i/(n_ - 1) - .5)*4.0; o = N*math.cos(g) + S*math.sin(g); Q.append((mz(hom, cod, t) + o*.2, -o, (i/(n_ - 1) - .5)*2))
            peinar(m, 'Brazo' + l, Q, dr, L, .028, mz(R3, R2, .5 + .5*(t < .3)), mz(R2, R1, .7), t=.015)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l)
        m.hueso(cod, mun, [(-.12, .028, .030, .030), (.10, .037, .038, .037), (.45, .034, .035, .034), (.80, .027, .028, .027), (1.04, .024, .025, .024)], [R3, R4, G1, G1], n=8, p=2.2)
        d = uni(mun - cod); S, N = marco(d, Y); an = lambda t, r, n=10: ovalo(mz(cod, mun, t), S, N, r, r, n=n, p=2.1)
        if s > 0:          # muñequera de corteza, atada con enredadera
            m.loft([an(.34, .0385), an(.38, .0440), an(.60, .0425), an(.90, .0390), an(.94, .0330)], lambda u, k, c, n: K1 if k % 3 else K3, jit=.10, tapas=(True, True))
            for t0 in (.47, .78): m.tubo([mz(cod, mun, t0 + .03*math.sin(a*2)) + (S*math.cos(a) + N*math.sin(a))*.0445 for a in np.linspace(0, TAU, 11)], [.0052]*11, H2, n=4, tapas=(False, False))
            hoja(m, mz(cod, mun, .47) + (N*.7 + S*.7)*.046, uni(S*.5 + N*.3 + d*-.8), .060, .036, uni(N + S), H2, H0)
        else:          # vendas
            for i, t0 in enumerate((.40, .54, .68, .82)): m.loft([an(t0 - .075, .0345 - .0015*i), an(t0 - .06, .0390 - .0018*i), an(t0 + .06, .0385 - .0018*i), an(t0 + .075, .0340 - .0015*i)], lambda u, k, c, n, i=i: mz(C1, C2, .6*((i + k) % 2)), jit=.05)
            m.mechon(mz(cod, mun, .52) - N*.034 + S*s*.012, uni(-N - d*.5 + S*s*.3), .070, .012, .004, C2, C1, arriba=S*s, dobla=V(0, -.1, -.2), perfil=((0, 1), (.8, 1.1), (1, .7)))
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); k_ = 1.22; c = mun + V(-s*.003, 0, .024)
        m.loft([ovalo(c + V(0, 0, z*k_), X, Y, w*k_, a*k_, a*k_, n=8, p=2.4) for z, w, a in ((-.026, .015, .016), (-.012, .021, .026), (.010, .023, .027), (.026, .018, .023))], lambda u, k, q, n: G0 if n[1] > .4 else G1)
        for i, dy in enumerate((.0165, 0, -.0165)):          # dedos que se cierran hacia adentro, y el pulgar
            P = [c + V(-s*x, dy*(1 - .10*j), z)*k_ for j, (x, z) in enumerate(((-.004, .020), (0, .040), (.018, .050), (.034, .042), (.038, .028)))]; m.tubo(P, [.0098*k_, .0100*k_, .0095*k_, .0080*k_, .0030], [G1, G0, G1], n=5)
        m.tubo([c + V(-s*x, y, z)*k_ for x, y, z in ((.010, .018, -.006), (.024, .027, .006), (.034, .024, .020))], [.0100*k_, .0088*k_, .0030], G0, n=5)


# ------------------------------------------------------------------------------ cola
COLA = [V(0, .204, -.118), V(0, .200, -.224), V(0, .268, -.324), V(0, .392, -.382), V(0, .538, -.394), V(0, .690, -.372), V(0, .832, -.346), V(0, .956, -.366), V(0, 1.030, -.454)]
GRUESO = [.050, .084, .116, .136, .146, .146, .130, .096, .040]      # radio de la carne de la cola en cada punto
PELO = [.100, .165, .215, .240, .250, .240, .205, .150, .100]        # largo del pelo
NC = len(COLA) - 1
def eje_cola(i): return uni(COLA[min(i + 1, NC)] - COLA[max(i - 1, 0)])
def val_cola(L, u): i = min(NC - 1, int(u)); return L[i]*(1 - (u - i)) + L[i + 1]*(u - i)
def punto_cola(u):
    """Centro, eje y lomo de la cola a la altura u (0 a 8). El lomo es la cara que mira a la espalda; la que se ve de atrás es la otra."""
    i = min(NC - 1, int(u)); d = uni(mz(eje_cola(i), eje_cola(i + 1), u - i)); return mz(COLA[i], COLA[i + 1], u - i), d, uni(np.cross(X, d))

def color_cola(k, lado, lomo):
    """k: de la base (0) a la punta (1). Los costados más claros, el espinazo más oscuro y la punta crema."""
    c = mz(mz(R3, R2, min(1, k*2)), R1, .55*lado); c = mz(c, R3, .55*lomo*(1 - k)); return mz(c, C1, max(0, (k - .74)/.26)*.9)

def cola(m):
    """Un plumero en S más alto que ella: un volumen gordo con pelo largo encima, que nace hacia afuera y se peina hacia la punta."""
    n = NC
    def anillo(u, k=1.0): c, d, N = punto_cola(u); r = val_cola(GRUESO, u)*k; return ovalo(c, X, N, r*1.10, r*.90, n=11, p=2.1)
    for i in range(n):
        m.pieza(f'Cola{i}', COLA[i], 'Cadera'); eN = uni(np.cross(X, eje_cola(i)))
        m.loft([anillo(max(0, i - .12), .80), anillo(i + .12, .985), anillo(i + .56), anillo(min(n, i + 1.04), .975)], lambda u, k, c, nn, i=i, eN=eN: color_cola((i + u)/n, abs(nn[0]), max(0, float(np.dot(nn, eN)))), jit=.05)
        for t, cuan, fa in ((.10, 7, 0), (.58, 7, .5)):
            u = i + t; c, d, N = punto_cola(u); L = val_cola(PELO, u); r = val_cola(GRUESO, u); k2 = min(1, u/(n - .3))
            for q in range(cuan):
                g = TAU*(q + fa + m.az.uniform(-.16, .16))/cuan; o = X*math.cos(g) + N*math.sin(g); lom, lado = max(0, math.sin(g)), abs(math.cos(g)); az = m.az.uniform(-.16, .16)
                p = c + (X*math.cos(g)*1.10 + N*math.sin(g)*.90)*r*.93 + d*L*.10*az; ab = curva([(0, .30), (1.2, .55), (4, .62), (6, .46), (8, .16)], u)*(.24 if math.sin(g) < -.45 and 2.8 < u < 5.5 else 1)          # cuánto se abre (bajo el cartel va acostado)
                m.mechon(p, uni(d + o*ab + X*m.az.uniform(-.08, .08)), L*(1 + az), .044 + .012*math.sin(math.pi*k2), .024, color_cola(k2*.92, lado, lom), mz(color_cola(min(1, k2 + .16), lado, lom*.6), R0, .30 + .35*lado*k2), arriba=o, dobla=-o*(.20 + .10*k2) + d*.10, perfil=PLUMA)
    c, d, N = punto_cola(n - .10)          # la punta: un copete cerrado
    for q in range(8):
        g = TAU*q/8; o = X*math.cos(g) + N*math.sin(g); m.mechon(c - d*.030 + o*.026, uni(d + o*(.40 if q % 2 else .16)), .150 if q % 2 else .200, .044, .026, C1, C0, arriba=o, dobla=-o*.26 - N*.06, perfil=PLUMA)
    m.mechon(c - d*.03, d, .225, .046, .036, C1, C0, arriba=N, perfil=PLUMA)
    m.punta_cola = COLA[-1]

def despensa(m):
    """Lo que guarda en la cola: bellotas, una avellana, un hongo y una ramita con hojas."""
    def sitio(u, g, fuera): c, d, N = punto_cola(u); o = X*math.cos(math.radians(g)) + N*math.sin(math.radians(g)); r = val_cola(GRUESO, u); m.en(f'Cola{min(NC - 1, int(u))}'); return c + (X*math.cos(math.radians(g))*1.10 + N*math.sin(math.radians(g))*.90)*r + o*fuera, uni(d*.7 + o), o, d
    for u, g, k in ((5.35, -32, 1.55), (6.15, 208, 1.45), (4.45, 172, 1.40), (6.55, 62, 1.35), (3.35, 128, 1.5)): p, e, o, d = sitio(u, g, .050); bellota_chica(m, p, e, k, arriba=d)
    p, e, o, d = sitio(5.05, 214, .052); S, N = marco(e, d)          # avellana
    m.loft([ovalo(p + e*y, S, N, r, r, n=8, p=2.1) for y, r in ((-.034, .012), (-.018, .030), (.006, .034), (.024, .024), (.036, .006))], [N3, N2, N1, N0], 'Nuez', jit=.04)
    p, e, o, d = sitio(6.45, -18, .046); S, N = marco(e, d)          # hongo colorado con lunares
    m.loft([ovalo(p + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.040, .013), (-.010, .012), (.016, .015))], [C2, C0]); cup = ((.006, .040), (.016, .046), (.034, .038), (.050, .020), (.056, .006))
    m.loft([ovalo(p + e*y, S, N, r, r, n=9, p=2) for y, r in cup], [T1, T0, T0]); m.loft([ovalo(p + e*y, S, N, r, r, n=9, p=2) for y, r in ((.0055, .040), (.013, .015))], C2, tapas=(True, False))
    for a, y, r in ((.3, .028, .0085), (1.7, .036, .0070), (2.9, .026, .0080), (4.2, .038, .0085), (5.3, .024, .0070)): q = S*math.cos(a) + N*math.sin(a); rr = curva([(c_[0], c_[1]) for c_ in cup], y); m.gema(p + e*y + q*rr, uni(q + e*.7), r, .003, C0, 'Pelo', n=6)
    p, e, o, d = sitio(5.75, 152, .030); q = uni(d*.6 + o); m.tubo([p - q*.03, p + q*.06, p + q*.12 + d*.02], [.0070, .0060, .0030], [K2, K1], n=5)          # ramita
    hoja(m, p + q*.070, uni(q + X*.9 + d*.3), .085, .052, o, H2, H0, dobla=V(0, -.12, 0)); hoja(m, p + q*.105, uni(q*.8 - X*.8 + d*.6), .078, .048, o, H1, rgb('#f0b73c'), dobla=V(0, -.12, 0))

TRAZOS = dict(S=((.9, 1, .1, 1), (.1, 1, .1, .5), (.1, .5, .9, .5), (.9, .5, .9, 0), (.9, 0, .1, 0)), E=((.1, 1, .1, 0), (.1, 1, .9, 1), (.1, .5, .75, .5), (.1, 0, .9, 0)), B=((.1, 1, .1, 0), (.1, 1, .75, 1), (.75, 1, .85, .75), (.85, .75, .7, .5), (.1, .5, .7, .5), (.7, .5, .92, .25), (.92, .25, .8, 0), (.8, 0, .1, 0)),
              U=((.1, 1, .1, .1), (.1, 0, .9, 0), (.9, 1, .9, .1)), C=((.9, 1, .1, 1), (.1, 1, .1, 0), (.1, 0, .9, 0)), A=((.0, 0, .5, 1), (.5, 1, 1, 0), (.22, .38, .78, .38)))

def cartel(m):
    """«Se busca» con la cara del Ratón ladrón, clavado con una espina en la parte de atrás de la cola."""
    c, d, N = punto_cola(4.62); r = val_cola(GRUESO, 4.62)*.90; n = uni(Y*.08 - N); U = uni(Y - n*np.dot(Y, n)); S = np.cross(U, n); o = c + n*(r + .050) + U*.030; an, al = .098, .120; m.pieza('Cartel', o + U*al*.92, 'Cola4')
    pt = lambda x, y, z=0.0: o + S*x + U*y + n*z
    F = [(-al, .030), (-al*.70, .008), (-al*.25, 0), (al*.35, 0), (al*.80, .004), (al, .018)]          # se enrolla abajo y arriba
    for j in range(len(F) - 1):
        (y0, z0), (y1, z1) = F[j], F[j + 1]
        for i in range(4):
            x0, x1 = -an + an*.5*i, -an + an*.5*(i + 1); w = lambda x: .010*(abs(x)/an)**2; q = np.array([pt(x0, y0, z0 + w(x0)), pt(x1, y0, z0 + w(x1)), pt(x1, y1, z1 + w(x1)), pt(x0, y1, z1 + w(x0))]); nn = uni(np.cross(q[1] - q[0], q[2] - q[0])); nn = nn if np.dot(nn, n) > 0 else -nn
            q = q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), nn) > 0 else q[::-1]; col = mz(P0, P1, .8*(j in (0, 4)) + .25*(i in (0, 3)))*(1 + m.az.uniform(-.04, .04)); m.cara(q + n*.002, nn, np.clip(col, 0, 1), 'Pelo'); m.cara(q[::-1] - n*.002, -nn, P1*.7, 'Pelo')
    alza = lambda x, y: float(np.interp(y, [f_[0] for f_ in F], [f_[1] for f_ in F])) + .010*(abs(x)/an)**2
    def poli(P, col, z=.006): q = np.array([pt(x, y, z - .002 + alza(x, y)) for x, y in P]); q = q if np.dot(Modelo._normal(q), n) > 0 else q[::-1]; m.cara(q, n, col, 'Pelo')
    disco = lambda x, y, rx_, ry_, col, z, k=10: poli([(x + rx_*math.cos(TAU*i/k), y + ry_*math.sin(TAU*i/k)) for i in range(k)], col, z)
    def linea(x0, y0, x1, y1, g, col, z=.006): v = np.array([x1 - x0, y1 - y0]); v = v/np.linalg.norm(v); p = np.array([-v[1], v[0]])*g; e = v*g*.6; poli([(x0 - e[0] + p[0], y0 - e[1] + p[1]), (x1 + e[0] + p[0], y1 + e[1] + p[1]), (x1 + e[0] - p[0], y1 + e[1] - p[1]), (x0 - e[0] - p[0], y0 - e[1] - p[1])], col, z)
    x = -.081
    for ch in 'SE BUSCA':
        if ch != ' ':
            for a, b, e, f in TRAZOS[ch]: linea(x + a*.0155, .074 + b*.024, x + e*.0155, .074 + f*.024, .0021, TINTA)
        x += .0215 if ch != ' ' else .0115
    gris, gris2, rosa = rgb('#9a9cb8'), rgb('#6d6f90'), rgb('#f08c9a'); y = .004
    for s in (1, -1): disco(s*.042, y + .030, .0285, .0290, gris2, .006); disco(s*.042, y + .030, .0200, .0205, rosa, .0072)
    disco(0, y - .002, .0400, .0330, gris, .0078, 12); poli([(-.041, y + .010), (.041, y + .010), (.036, y - .008), (0, y - .002), (-.036, y - .008)], rgb('#231d3d'), .0090); poli([(-.017, y - .014), (.017, y - .014), (0, y - .038)], C0, .0090)
    for s in (1, -1): disco(s*.0160, y + .0020, .0078, .0070, ORO, .0102, 7); disco(s*.0145, y + .0020, .0030, .0040, NEGRO, .0112, 5); [linea(s*.010, y - .026, s*.034, y - .024 + .006*i, .0009, TINTA, .0102) for i in (-1, 1)]
    disco(0, y - .035, .0052, .0045, rosa, .0104, 7); m.gema(pt(-.030, -.068, .010), U, .0110, .015, N1, 'Nuez', n=7); m.gema(pt(-.030, -.056, .010), U, .0130, .006, K1, 'Pelo', n=7)          # recompensa: una bellota por 9
    linea(-.008, -.074, .004, -.060, .0018, TINTA); linea(-.008, -.060, .004, -.074, .0018, TINTA)
    for a, b, e, f in ((.9, .5, .1, .5), (.1, .5, .1, 1), (.1, 1, .9, 1), (.9, 1, .9, 0), (.9, 0, .2, 0)): linea(.016 + a*.014, -.078 + b*.024, .016 + e*.014, -.078 + f*.024, .0020, TINTA)
    m.gema(pt(0, al*.90, .012), n, .0125, .012, T0, 'Nuez', n=7, h2=.004)


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.170, .062, .060, .062, .000), (-.140, .128, .118, .116, .002), (-.075, .186, .164, .150, .004), (0, .206, .178, .160, .004), (.070, .203, .172, .158, .002), (.128, .178, .148, .146, -.002), (.168, .134, .108, .118, -.008), (.190, .078, .060, .074, -.014)]

def color_cabeza(u, k, c, n):
    y = c[1] - HC[1]; z = c[2] - HC[2]
    if n[1] > .55: return mz(R2, R1, .55)
    if y < -.075: return mz(C2, C1, .6) if z > -.03 else mz(R2, C2, .35)
    return mz(R3, R1, min(1, max(0, .45 + .5*n[1] + 1.2*z)))

def cabeza(m):
    m.cabeza_c = HC + V(0, .02, 0); m.pieza('Cabeza', (0, .528, .012), 'Pecho')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=16, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza)
    # hocico: por abajo es el paladar
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=10, p=2.2) for z, y, w, a, b in ((.130, -.052, .094, .064, .056), (.182, -.054, .080, .056, .048), (.214, -.056, .056, .044, .036), (.230, -.056, .030, .027, .022))], lambda u, k, c, n: BOCA if n[1] < -.72 and abs(c[0]) < .05 else mz(C1, C0, .5 + .5*n[1]))
    m.gema(HC + V(0, -.026, .228), uni(V(0, .35, 1)), .0215, .013, NARIZ, 'Pelo', n=6, h2=.014, arriba=Y, aplana=.80); m.gema(HC + V(.006, -.020, .2395), uni(V(0, .4, 1)), .0044, .003, C0, 'Brillo', n=5)
    piel = lambda x, y: (lambda q: q[0] + q[1]*.0016)(m.pegar(['Cabeza'], [HC + V(x, y, .5)], [V(0, 0, -1)], .6)[0])
    m.tubo([piel(0, y) for y in (-.040, -.056, -.074)], [.0030, .0034, .0034], NARIZ, n=4, jit=0, jit_p=0)          # rayita
    for s in (1, -1): m.tubo([piel(s*x, y) for x, y in ((0, -.072), (.016, -.083), (.034, -.083), (.050, -.073), (.061, -.058))], [.0034, .0040, .0040, .0036, .0012], NARIZ, n=4, jit=0, jit_p=0)          # sonrisa
    m.caja(HC + V(.0118, -.0965, .2070), X, uni(V(0, 1, -.10)), uni(V(0, .10, 1)), (.0108, .0215, .0046), lambda u, k, c, n: DIENTE if n[1] > -.6 else DIENTE2, b=.32)          # paletas: una quebrada de tanto morder
    q = lambda z: np.array([HC + V(x, y, .2070 + z - (y + .0965)*.10) for x, y in ((-.0010, -.0760), (-.0010, -.1080), (-.0068, -.1010), (-.0112, -.1060), (-.0222, -.0950), (-.0222, -.0760))]); m.loft([q(-.0046), q(.0046)], DIENTE, jit=.02)
    m.pieza('Mandibula', HC + V(0, -.080, .095), 'Cabeza')
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=9, p=2.2) for z, y, w, a, b in ((.100, -.096, .050, .008, .024), (.150, -.099, .047, .008, .024), (.186, -.100, .034, .008, .018), (.203, -.098, .016, .006, .010))], lambda u, k, c, n: BOCA if n[1] > .5 else C1)
    m.loft([ovalo(HC + V(0, -.0895, z), X, Y, w, .006, n=7, p=2) for z, w in ((.115, .020), (.160, .025), (.188, .014))], LENGUA)
    q = piel(.030, -.084); m.pieza('Lengua', q - Z*.010, 'Cabeza', escala=.002); d = uni(V(.45, -.55, .62)); S, N = marco(d, V(0, 1, .6)); m.loft([ovalo(q + d*y, S, N, w, .0060, n=8, p=2.1) for y, w in ((-.012, .0125), (.010, .0145), (.024, .0130), (.032, .0070))], [LENGUA, LENGUA], jit=.03)
    for l, s in (('D', 1), ('I', -1)):          # cachetes llenos
        c = HC + V(s*.118, -.070, .084); m.pieza('Cachete' + l, c + V(-s*.030, .006, -.016), 'Cabeza'); e = uni(V(s*.62, -.10, 1)); S, N = marco(e, Y)
        m.loft([ovalo(c + e*z, S, N, .084*k, .080*k, .080*k, n=11, p=2.1) for z, k in ((-.088, .30), (-.066, .72), (-.026, .98), (.018, 1.0), (.052, .78), (.076, .40))], lambda u, k, q, n: mz(mz(R1, C1, min(1, max(0, .75 - 2.2*n[1] + .5*u))), ROSA, .62 if u > .97 else (.26 if u > .78 else 0)))
        for i, (a, L) in enumerate(((.62, .075), (.12, .088), (-.40, .088), (-.92, .078))):          # pelo del cachete, hacia atrás
            d = uni(V(s*.80, math.sin(a)*.75, -.72)); p = c + V(s*.052*math.cos(a*.8), math.sin(a)*.058, -.026); m.mechon(p, d, L, .032, .018, mz(C2, R1, .5*max(0, a)), C0 if a < .3 else R0, arriba=uni(V(s, .3, .5)), dobla=V(0, .10, -.12), perfil=CORTO)
        for i, dy in enumerate((.012, -.004, -.020)): p = HC + V(s*.066, -.046 + dy, .196); m.mechon(p, uni(V(s*1, .10 + dy*6, .14)), .150 - .012*i, .0022, .0022, G1, G2, dobla=V(0, -.16, -.10), perfil=((0, 1), (.6, .8), (1, 0)), jit=0, jit_p=0)          # bigotes

RO, HONDO, ALTO = .0720, .0440, 1.12          # ojo: radio de la esfera, cuánto se hunde su centro en la cara y cuánto se estira a lo alto
ANGULO = dict(arriba=33.0, abajo=-52.0)       # bordes de los párpados en calma (grados sobre el ojo: 0 = al medio)

def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*.101, HC[1] + .016, .6)], [V(0, 0, -1)], 1.0)[0][0]; e = uni(V(s*.44, 0, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        m.en('Cabeza'); aro = []          # borde de la cuenca, pegado a la piel
        for i in range(17): a = TAU*i/16; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0665 + e*.2], [-e], .4)[0]; aro.append((q[0] if q else p) + e*.0012)
        m.tubo(aro, [.0075]*17, lambda u, k, x, n_: mz(C1, C2, .4) if x[1] < p[1] + .030 else mz(R2, R3, .4), n=5, tapas=(False, False), jit=.02, jit_p=0)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))          # a grados del centro de la mirada
        def casquete(aa, r, col, cierra=True, n=14, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            return BLANCO*(.80 + .20*min(1, max(0, .7 - 1.6*y))) if a > 38.4 else (I3 if a > 32.5 else mz(I1, I0, min(1, max(0, -y*2.6))) if y < 0 else mz(I1, I2, min(1, y*2.9)))
        m.pieza('Ojo' + l, c, 'Cabeza')          # los dos brillos quedan quietos, como el reflejo del cielo
        for a, b, r in ((-15, 21, .0150), (16, -15, .0068)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.010, d, r, .0012, C0, 'Brillo', n=7, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 40, 37, 31, 20), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((20.5, 13, 6), RO*1.010, NEGRO)
        def tapa(r, lado, col):          # párpado: cuarto de esfera con el borde en 0 grados
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(6, 174, 10)); PH = np.radians((0, 21, 42, 63, 86, 116, 150))*lado
            for i in range(9):
                for j in range(6):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.076, 1, lambda j: mz(R2, R1, min(1, .35 + .2*j)))
        th = np.radians(np.linspace(8, 172, 11) if s > 0 else np.linspace(172, 8, 11)); m.tubo([pt(a, .02)*1.0 + uni(pt(a, 0) - c)*.0022 for a in th], [.0085, .0074, .0072, .0072, .0072, .0070, .0066, .0060, .0052, .0044, .0014], mz(OJO, G2, .4), n=5, jit=0, jit_p=0)          # línea de pestañas
        for i, (a, L) in enumerate(((6, .030), (17, .026))):          # dos pestañas hacia afuera
            a = math.radians(a if s > 0 else 180 - a); q = pt(a, .02); m.mechon(q, uni(S*s + N*(.10 + .5*i) + e*.25), L, .0052, .0040, OJO, OJO, arriba=e, dobla=N*.35, perfil=((0, 1), (.5, .7), (1, 0)), jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.070, -1, lambda j: mz(R1, C1, .45 if j else .75))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO)          # espiral de mareo
        m.tubo([c + dirp(3 + 34*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0020 + .0036*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.110 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0040, .0078, .0092, .0098, .0102, .0104, .0102, .0098, .0092, .0078, .0040], mz(OJO, G2, .3), n=5, jit=0, jit_p=0)          # ojito de risa
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.125), d, np.cross(e, d), e, (.040, .0085, .0060), OJO, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.096 + e*.3], [-e], .6)[0]; b, nc = q; m.pieza('Ceja' + l, b + nc*.004, 'Cabeza'); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.ojo[l].update(ceja=nc, alt=alt)
        for dx, dy, L, w in ((-.050, .006, .112, .0185), (-.044, -.004, .086, .0150)): m.mechon(b + lad*dx + alt*dy + nc*.004, uni(lad + alt*.06), L, w, .013, mz(R5, NEGRO, .25), R5, arriba=nc, dobla=-alt*.24 - nc*.12, perfil=((0, .60), (.36, 1.0), (.72, .62), (1, 0)))

def orejas(m):
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.142, .118, -.030); d = uni(V(s*.42, 1, -.10)); S, N = marco(d, V(s*.35, 0, 1)); m.pieza('Oreja' + l, b, 'Cabeza')
        F = ((-.030, .036, .020, 0), (.020, .050, .021, 0), (.062, .050, .017, 0), (.104, .034, .012, 0), (.136, .014, .007, 0)) if s > 0 else ((-.030, .036, .020, 0), (.020, .050, .021, 0), (.050, .051, .018, 0), (.062, .036, .017, -.014), (.076, .047, .015, -.001), (.104, .034, .012, 0), (.136, .014, .007, 0))          # la izquierda tiene un mordisco
        m.loft([ovalo(b + d*y - N*.006 + S*s*cx, S, N, w, g*.45, g, n=9, p=2.2) for y, w, g, cx in F], lambda u, k, c, n: mz(R2, R3, u))
        m.loft([ovalo(b + d*y + N*(.0045 + .0035*(y > .01)) + S*s*cx, S, N, w*.62, .0040, .010, n=7, p=2.2) for y, w, g, cx in F[:-1]], [ROSA, mz(ROSA, C1, .4)], jit=.02)
        for x0, x1 in ((0, .012), (-.004, -.018)): m.tubo([b + d*y + N*.0145 + S*s*x for y, x in ((.010, x0), (.045, (x0 + x1)/2), (.080, x1))], [.0026, .0022, .0008], mz(ROSA, T1, .55), n=4, jit=0)          # venitas
        for i, (g, L) in enumerate(((-.42, .110), (0, .145), (.40, .112))): m.mechon(b + d*.112 + S*g*.030, uni(d + S*g*.55 - N*.15), L, .0185, .013, R4, R5, arriba=N, dobla=-N*.22 + S*g*.2, perfil=CORTO)          # penacho
        for i in range(3): m.mechon(b + d*(.004 + .014*i) + S*(-s)*.012*(i - 1) + N*.012, uni(d*.7 + N*.6 + S*(i - 1)*.3), .052, .016, .010, C2, C1, arriba=N, perfil=CORTO)          # pelito de adentro

def coronilla(m):
    m.en('Cabeza'); lom = lambda k: (lambda f: mz(mz(R3, R2, k), R1, .3*abs(f)))
    for z, n, L, k in ((-.128, 6, .092, .2), (-.088, 7, .096, .5), (-.040, 7, .096, .8)):          # nuca: sigue la piel
        Q = []
        for i in range(n): f = (i - (n - 1)/2)/((n - 1)/2); a = math.pi/2 + f*1.45; o = V(math.cos(a), math.sin(a), 0); Q.append((HC + V(0, -.02, z) + o*.4, -o, f))
        peinar(m, 'Cabeza', Q, V(0, -.30, -1), L, .042, lom(k), lom(min(1, k + .3)), alza=.22)
    for x, L, a, w in ((-.034, .070, -.50, .024), (.030, .070, .52, .024), (-.002, .092, .02, .027)): m.mechon(HC + V(x, .146, .092), uni(V(math.sin(a), .42, 1)), L, w, .018, R3, R1, arriba=uni(V(0, 1, -.5)), dobla=V(.1*a, -.70, -.10), perfil=CORTO)          # flequillo que se escapa del casco

def gorro(m):
    """Casco de cúpula de bellota, ladeado: cabito con una hoja, pluma de arrendajo y barbiquejo de cuero. La mariquita vive ahí."""
    e = uni(V(-.20, 1, -.10)); c = HC + V(-.010, .128, -.012); m.pieza('Gorro', c, 'Cabeza'); S, N = marco(e, Z); m.casco = dict(c=c, e=e, S=S, N=N)
    P = ((-.012, .120), (.006, .136), (.036, .130), (.064, .104), (.086, .064), (.096, .026))
    m.loft([ovalo(c + e*y, S, N, r, r, n=14, p=2.05) for y, r in P], [K2, K1, K1, K0], tapas=(False, True)); m.loft([ovalo(c + e*y, S, N, r, r, n=14, p=2.05) for y, r in ((-.012, .120), (.004, .104), (.010, .060))], K3, tapas=(False, True))
    escamas(m, c, e, (.128, .112, .082, .046), (.028, .058, .084, .098), (13, 12, 9, 6), (.046, .045, .040, .032), (.031, .029, .027, .022), (K1, mz(K1, K2, .55), K0))
    t = c + e*.092; m.tubo([t, t + e*.034 + V(-.006, 0, 0), t + e*.062 + V(-.022, 0, .004), t + e*.078 + V(-.044, 0, .006)], [.0150, .0120, .0105, .0135], [K2, K1, K0], n=6); hoja(m, t + e*.050 + V(-.010, 0, 0), uni(V(.75, .55, .25)), .078, .046, uni(V(-.3, 1, .4)), H2, H0, dobla=V(0, -.25, 0))
    for s in (1, -1):          # barbiquejo, por detrás de los cachetes
        Q = [q for q in m.pegar(['Cabeza', 'Cachete' + ('D' if s > 0 else 'I')], [HC + V(s*x, y, z) for x, y, z in ((.40, .110, .010), (.40, .040, .012), (.40, -.030, .012), (.40, -.095, .020))], [V(-s, 0, 0)]*4, .6) if q is not None]
        Q += [q for q in m.pegar(['Cabeza'], [HC + V(s*x, -.5, .040) for x in (.10, .05, 0)], [Y]*3, .6) if q is not None]; m.en('Gorro'); cinta(m, [(p + n*.004, n) for p, n in Q], .0085, .006, [L1, L0])
    p = c + e*.030 - V(.112, 0, 0) + V(0, 0, .040); m.pieza('Pluma', p, 'Gorro'); d = uni(V(-.10, .96, -.10)); g = V(-.34, -.10, -.36); SS = []          # pluma azul con barras
    for u, f in ((0, .20), (.10, .55), (.24, .90), (.40, 1.0), (.55, .98), (.70, .86), (.84, .60), (.94, .30), (1, .04)): q = p + (d*u + g*u*u)*.290; s_, n_ = marco(d + 2*g*u, V(-.2, .2, 1)); SS.append(np.array([q + s_*.042*f, q + n_*.0065, q - s_*.030*f, q - n_*.0050]))
    m.loft(SS, lambda u, k, x, n: BLANCO if u > .90 else (A3 if int(u*8) % 2 else (A1 if k in (0, 3) else A2) if u < .6 else (A0 if k in (0, 3) else A1)), jit=.05); m.tubo([p + (d*u + g*u*u)*.290 + marco(d + 2*g*u, V(-.2, .2, 1))[1]*.006 for u in (0, .3, .6, .92)], [.0040, .0034, .0026, .0008], C0, n=4, jit=0)
    m.gema(p + d*.010 + V(-.004, 0, .010), uni(V(-.5, .1, 1)), .0190, .014, T0, 'Nuez', n=7)          # baya que la sujeta

def mariquita(m):
    h = m.casco; o = uni(h['N']*.86 - h['S']*.50 + h['e']*.52); c = m.pegar(['Gorro'], [h['c'] + h['e']*.040 + o*.4], [-o], .6)[0]; p, n = c; n = uni(n + o); f = uni(V(.35, -.25, 1)); f = uni(f - n*np.dot(f, n)); S = np.cross(n, f); b = p + n*.004; m.bicho = dict(n=n, f=f)          # mira hacia adelante
    m.pieza('Mariquita', b, 'Gorro'); m.loft([ovalo(b + f*z, S, n, w, a, .004, n=8, p=2.1) for z, w, a in ((-.030, .008, .006), (-.018, .021, .012), (.004, .026, .014), (.020, .020, .012), (.027, .010, .008))], NEGRO)
    m.loft([ovalo(b + f*z + n*.006, S, n, w, a, .007, n=8, p=2.1) for z, w, a in ((.018, .013, .009), (.028, .015, .010), (.038, .009, .006))], NEGRO)
    for s in (1, -1):
        m.gema(b + f*.034 + S*s*.0090 + n*.0125, uni(f + n*.6 + S*s*.4), .0062, .0040, BLANCO, 'Pelo', n=6); m.gema(b + f*.0375 + S*s*.0085 + n*.0142, uni(f + n*.5), .0028, .0024, NEGRO, 'Pelo', n=5); m.tubo([b + f*.034 + S*s*.004 + n*.014, b + f*.044 + S*s*.008 + n*.026, b + f*.052 + S*s*.014 + n*.028], [.0016, .0014, .0022], NEGRO, n=4, jit=0)
        m.pieza('Elitro' + ('D' if s > 0 else 'I'), b + f*.018 + n*.010 + S*s*.003, 'Mariquita'); A = []
        for z, w, a in ((-.034, .004, .008), (-.024, .020, .021), (-.004, .0285, .028), (.012, .024, .024), (.021, .012, .015)): q = b + f*z; A.append(np.array([q + n*a + S*s*.0004, q + n*a*.80 + S*s*w*.62, q + n*a*.42 + S*s*w*.95, q + n*.002 + S*s*w, q + n*.002 + S*s*.0004]))
        m.loft(A, lambda u, k, x, nn: mz(T0, T1, .5*(u < .25)), 'Nuez', jit=.03)
        for z, ang, r in ((.004, 48, .0070), (-.016, 38, .0062), (-.004, 14, .0055)): a = math.radians(ang); q = b + f*z + n*(.0275*math.sin(a) + .001)*.96 + S*s*.0275*math.cos(a); m.gema(q, uni(n*math.sin(a) + S*s*math.cos(a)), r, .0016, NEGRO, 'Pelo', n=6, h2=.004)


# ------------------------------------------------------------------------------ lo que lleva
def bellota(m, c, k=1.0):
    """Su bellota favorita, con la carita que ella misma le talló."""
    e = uni(V(.06, 1, .04)); S, N = marco(e, Z); m.pieza('Bellota', c, 'Ardilla')
    P = ((-.100, .004), (-.088, .018), (-.072, .042), (-.044, .066), (-.006, .075), (.026, .070), (.044, .060)); m.loft([ovalo(c + e*y*k, S, N, r*k, r*k, n=12, p=2.05) for y, r in P], lambda u, q, x, n: mz(mz(N2, N1, min(1, u*1.5)), N0, max(0, np.dot(n, uni(V(-.4, .6, .65))))**2*.7), 'Nuez', jit=.03)
    Q = ((.022, .076), (.034, .083), (.054, .075), (.071, .052), (.080, .020)); m.loft([ovalo(c + e*y*k, S, N, r*k, r*k, n=12, p=2.05) for y, r in Q], [K2, K1, K0], tapas=(True, True)); escamas(m, c, e, (.077*k, .060*k, .035*k), (.047*k, .066*k, .078*k), (11, 9, 6), (.028*k, .027*k, .022*k), (.021*k, .020*k, .016*k), (K1, mz(K1, K2, .55), K0))
    t = c + e*.076*k; m.tubo([t, t + e*.020*k, t + e*.038*k + S*.012*k], [.0090*k, .0072*k, .0085*k], [K2, K1], n=5)
    cara = lambda x, y: m.pegar(['Bellota'], [c + S*x*k + e*y*k + N*.3], [-N], .5)[0]
    boton = lambda x, y, r, h, col, ap=1.0, mat='Pelo', n=8, dz=.0004: (lambda q: m.gema(q[0] + q[1]*dz, q[1], r*k, h, col, mat, n=n, h2=.003, arriba=e, aplana=ap))(cara(x, y))
    raya = lambda P, g=.0036: m.trazo([cara(x, y) for x, y in P], g*k, .0030, OJO, 'Pelo', perfil=lambda u: 1.0)
    Q = {}
    for n_ in 'ABC': Q[n_] = [(x, y) for x, y in ((-.026, -.002), (.026, -.002))]
    m.pieza('CaraA', c + N*.060*k, 'Bellota')          # contenta
    for x, y in Q['A']: boton(x, y, .0098, .0020, OJO, 1.25); boton(x - .003, y + .004, .0034, .0014, C0, mat='Brillo', n=5, dz=.002)
    for sg in (1, -1): boton(sg*.044, -.022, .0085, .0014, ROSA, .6, n=7)
    raya(((-.016, -.020), (-.009, -.029), (0, -.032), (.009, -.029), (.016, -.020)))
    m.pieza('CaraB', c + N*.060*k, 'Bellota', escala=.002)          # «¡no, no, no!»
    for x, y in Q['B']: boton(x, y + .002, .0165, .0020, BLANCO, 1.15, n=9); boton(x, y + .001, .0062, .0014, OJO, 1.1, n=6, dz=.002); raya(((x - .012, y + .026 + .004*(x < 0)), (x + .012, y + .026 + .004*(x > 0))), .0028)
    boton(0, -.034, .0115, .0020, BOCA, 1.3)
    m.pieza('CaraC', c + N*.060*k, 'Bellota', escala=.002)          # vio estrellitas
    for x, y in Q['C']: raya(((x - .011, y - .011), (x + .011, y + .011)), .0034); raya(((x - .011, y + .011), (x + .011, y - .011)), .0034)
    raya(((-.018, -.030), (-.010, -.024), (-.002, -.031), (.007, -.024), (.018, -.031)))

def resortera(m):
    """Rama en Y con mango de tela roja, dos ligas y badana de cuero. Las ligas nacen apuntando hacia atrás: los clips las estiran."""
    s = -1; g = m.piezas['ManoI']['pivote'] + V(-s*.026, 0, .050); m.pieza('Resortera', g, 'ManoI'); m.honda = dict(g=g, puntas=[g + V(q*.068, .182, 0) for q in (1, -1)], largo=.10)
    m.tubo([g + V(0, y, 0) + V(.004*math.sin(y*60), 0, .003*math.cos(y*50)) for y in (-.092, -.060, -.02, .03, .064)], [.0125, .0145, .0135, .0135, .0160], [K2, K1, K1], n=7, jit=.08); m.gema(g + V(0, -.093, 0), -Y, .0118, .003, N0, 'Pelo', n=7)
    for q in (1, -1):
        A = [g + V(q*x, y, 0) for x, y in ((0, .058), (.030, .086), (.055, .120), (.063, .160), (.069, .194))]; m.tubo(A, [.0160, .0145, .0130, .0124, .0116], [K1, K1, K0], n=6, jit=.08); m.gema(A[-1], uni(V(q*.15, 1, 0)), .0112, .003, N0, 'Pelo', n=6)
        m.tubo([g + V(q*.0665 + .0145*math.cos(a), .182, .0145*math.sin(a)) for a in np.linspace(0, TAU, 8)], [.0050]*8, T1, n=4, tapas=(False, False))
    for y, r in ((-.034, .0175), (-.018, .0182), (-.002, .0182), (.014, .0178), (.030, .0172)): m.loft([ovalo(g + V(0, y + z, 0), X, Z, r*f, r*f, n=8, p=2) for z, f in ((-.0085, .88), (-.004, 1.0), (.004, 1.0), (.0085, .88))], mz(T0, T1, .35*(int(y*100) % 2)), jit=.06)
    m.mechon(g + V(.010, -.036, -.012), uni(V(.3, -.8, -.6)), .062, .011, .004, T0, T1, arriba=V(0, .3, -1), dobla=V(.3, -.1, -.2), perfil=((0, .8), (.7, 1.1), (1, .5)))
    for i, q in enumerate((1, -1)):
        p = m.honda['puntas'][i]; m.pieza(f'Liga{i}', p, 'Resortera'); m.loft([np.array([p + V(x, y, -z) for x, y in ((.0040, .0068), (-.0040, .0068), (-.0040, -.0068), (.0040, -.0068))]) for z in (0, .05, .10)], [T1, T0], jit=.03)
    b = g + V(0, .182, -.095); m.pieza('Badana', b, 'Resortera'); m.loft([np.array([b + V(x, y, .006*abs(x/.026)**1.5 + z) for y, z in ((.014*f, -.004), (.014*f, .004), (-.014*f, .004), (-.014*f, -.004))]) for x, f in ((-.030, .45), (-.016, 1.0), (.016, 1.0), (.030, .45))], [L1, L0, L1], jit=.05)

def bandolera(m):
    """Cuero cosido de hombro a cadera con bellotas de munición. En la de arriba vive un gusanito."""
    m.pieza('Bandolera', (0, .400, .010), 'Pecho'); P = []
    for a in np.linspace(-.30, TAU - .30, 27):          # plano inclinado: alto en el hombro izquierdo, bajo en la cadera derecha
        an = a - .62; d = V(math.sin(an), 0, math.cos(an)); y = .384 - .112*math.sin(an) - .012*math.cos(an); q = m.pegar(['Torso', 'Panza'], [V(0, y, .010) + d*.5], [-d], .7)[0]
        if q is not None: P.append((q[0] + q[1]*.0215, uni(q[1])))
    P = [(p, uni(P[max(0, i - 1)][1] + n + P[min(len(P) - 1, i + 1)][1])) for i, (p, n) in enumerate(P)]; cinta(m, P, .0195, .0075, lambda u, k, c, n: L1 if k == 1 else L2, tapas=(False, False))
    fr = [i for i, (p, n) in enumerate(P) if n[2] > .35]
    for i in fr[:-1]:          # costuras
        p, n = mz(P[i][0], P[i + 1][0], .5), uni(P[i][1] + P[i + 1][1]); d = uni(P[i + 1][0] - P[i][0]); s = np.cross(n, d)
        for q in (1, -1): m.caja(p + s*q*.0145 + n*.0082, d, s, n, (.0085, .0017, .0012), HILO, b=.2)
    L = []; acum = 0.0
    for i in range(len(fr) - 1): a, b = P[fr[i]], P[fr[i + 1]]; h = np.linalg.norm(b[0] - a[0]); L.append((acum, h, a, b)); acum += h
    def en(x):
        for a0, h, a, b in L:
            if x <= a0 + h: t = (x - a0)/h; return mz(a[0], b[0], t), uni(mz(a[1], b[1], t)), uni(b[0] - a[0])
        return b[0], b[1], uni(b[0] - a[0])
    m.municion = []
    for j, f in enumerate((.20, .40, .60, .80)):
        p, n, d = en(acum*f); s = np.cross(n, d); s = s if s[1] > 0 else -s; k = 1.16 if j != 1 else 1.42; c = p + n*(.0075 + .0165*k); bellota_chica(m, c, uni(s + n*.12), k, arriba=n)
        m.tubo([c + (d*math.cos(a)*.0225 + n*math.sin(a)*.0225)*k - s*.004*k for a in np.linspace(-.35, math.pi + .35, 8)], [.0052]*8, L2, n=4)          # presilla
        m.municion.append((c, n, s, d, k))
    c, n, s, d, k = m.municion[1]; b = c + n*.0165*k + s*.002; o = uni(n + s*.10); m.gema(b, o, .0115, .0012, N3, 'Pelo', n=8, h2=.003); m.gema(b + o*.0008, o, .0085, .0012, NEGRO, 'Pelo', n=8, h2=.003)
    m.pieza('Gusano', b, 'Bandolera', escala=.002); q = lambda u: b + n*(.004 + .050*math.sin(u*1.35)) + s*(.052*(1 - math.cos(u*1.45))) + d*.004*math.sin(u*4)
    m.tubo([q(u) for u in (0, .22, .44, .66, .84)], [.0085, .0098, .0090, .0100, .0092], lambda u, k_, x, n_: rgb('#b9e05a') if int(u*4) % 2 else rgb('#d9f28a'), n=7); h = q(1.0); m.gema(h, uni(s + n*.4), .0145, .0140, rgb('#d9f28a'), 'Pelo', n=8, h2=.012, arriba=n)
    for t in (1, -1): m.gema(h + n*.0095 + s*.0055 + d*t*.0066, uni(n + s*.3), .0066, .0040, BLANCO, 'Pelo', n=7); m.gema(h + n*.0130 + s*.0052 + d*t*.0058, uni(n + s*.2), .0034, .0022, NEGRO, 'Pelo', n=5)
    m.tubo([h + n*.0128 - s*.0035 + d*x + s*y for x, y in ((-.0060, .0010), (0, -.0020), (.0060, .0010))], [.0012, .0018, .0012], T1, n=4, jit=0)
    f = q(.70) + n*.010; m.asta = s; m.pieza('Banderita', f, 'Gusano', escala=.002); m.tubo([f - s*.016, f + s*.062, f + s*.128], [.0036, .0032, .0026], K1, n=5); A = f + s*.126          # la bandera blanca
    for sg in (1, -1): [(lambda Q: (lambda nn: m.cara(Q if sg > 0 else Q[::-1], nn*sg, BLANCO, 'Pelo'))(uni(Modelo._normal(Q))))(np.array([A + d*x0 + n*z0, A - s*.066 + d*x0 + n*z0, A - s*.064 + d*x1 + n*z1, A - s*.002 + d*x1 + n*z1])) for x0, z0, x1, z1 in ((0, 0, .030, .008), (.030, .008, .060, -.003), (.060, -.003, .088, .006))]

def cinturon(m):
    m.en('Cadera'); y0 = .268; trenza(m, V(0, y0, .002), .180, .168, 8, .0092, (L0, L2), n=26, dy=lambda a: -.006*math.cos(a), lado=4)
    c = V(0, y0 - .004, .186); d = uni(V(0, .12, 1)); S, N = marco(d, Y)          # margarita de hebilla
    for i in range(10): g = TAU*i/10; o = S*math.cos(g) + N*math.sin(g); m.mechon(c + o*.010, uni(o + d*.16), .036, .0120, .0045, mz(C1, BLANCO, .5), BLANCO, arriba=d, dobla=-d*.10, perfil=((0, .45), (.62, 1.0), (1, .45)), jit_p=.03)
    m.loft([ovalo(c + d*z, S, N, r, r, n=8, p=2) for z, r in ((-.002, .0155), (.007, .0160), (.013, .0085))], [rgb('#f09a1c'), ORO])
    for i, (a, L, c0, c1) in enumerate(((-.78, .125, H2, H1), (-1.28, .150, H3, H1), (.62, .118, H2, rgb('#eab63e')), (2.15, .140, H3, H2), (-2.05, .140, H2, H1))):          # faldón de hojas
        o = V(math.sin(a), 0, math.cos(a)); p = V(o[0]*.176, y0 - .008, .002 + o[2]*.166); m.pieza(f'Falda{i}', p, 'Cadera'); hoja(m, p + o*.010, uni(V(0, -1, 0) + o*.30), L, .074, uni(o + V(0, .3, 0)), c0, c1, dobla=o*.06 + V(0, 0, 0))

def nuez(m):
    """Bolso: media cáscara de nuez con la otra mitad de tapa, reventando de bellotas."""
    p = V(.176, .258, .026); m.pieza('Nuez', p, 'Cadera'); c = p + V(.034, -.066, .004)
    def cas(y, r, a=0.0): return np.array([c + V(math.cos(g)*r*.74*(1 + .055*math.cos(g*7 + a)), y, math.sin(g)*r*(1 + .055*math.cos(g*7 + a))) for g in (TAU*k/14 for k in range(14))])
    m.loft([cas(-.056, .010), cas(-.047, .034, .5), cas(-.024, .056, 1.0), (cas(.004, .064, 1.5)), cas(.016, .061, 1.8)], lambda u, k, x, n: mz(rgb('#c08a4e'), rgb('#8d5a2b'), .75*(k % 2)), jit=.05, tapas=(True, False)); m.loft([cas(.016, .061, 1.8), cas(.012, .050), cas(-.010, .044)], K3, hueco=True, tapas=(False, True))
    m.tubo([c + V(math.cos(g)*.0475, .016, math.sin(g)*.0640) for g in np.linspace(0, TAU, 13)], [.0055]*13, rgb('#e0b57a'), n=4, tapas=(False, False))
    for x, y, z, k, e in ((-.010, .024, -.024, 1.35, V(.3, 1, -.4)), (.012, .026, .006, 1.45, V(.6, 1, .1)), (-.012, .024, .030, 1.30, V(-.1, 1, .6))): bellota_chica(m, c + V(x, y, z), uni(e), k)
    for z in (-.026, .026): m.tubo([c + V(-.030, .014, z*1.6), p + V(-.004, .012, z*.7)], [.0045, .0045], L2, n=4)
    h = c + V(-.044, .020, 0); m.pieza('TapaNuez', h, 'Nuez'); w = uni(V(.52, .86, 0)); u_ = uni(np.cross(Z, w)); b = h + w*.054; q = lambda y, r, a=0.0: np.array([b + (w*math.cos(g)*.86 + Z*math.sin(g))*r*(1 + .05*math.cos(g*7 + a)) + u_*y for g in (TAU*k/14 for k in range(14))])
    m.loft([q(0, .058), q(.014, .056, .5), q(.032, .040, 1.0), q(.042, .014, 1.4)], lambda u, k, x, n: mz(rgb('#c08a4e'), rgb('#8d5a2b'), .75*(k % 2)), jit=.05, tapas=(False, True)); m.loft([q(0, .058), q(.004, .046), q(.012, .024)], rgb('#e0b57a'), hueco=True, tapas=(False, True))

def bufanda(m):
    """Tallo trenzado con hojas de roble: cortas adelante, largas atrás como capita, y dos que cuelgan del nudo."""
    m.pieza('Bufanda', (0, .512, .014), 'Pecho'); c = V(0, .514, .018); r = (.122, .116); trenza(m, c, r[0], r[1], 7, .0115, (H1, H2), n=26, dy=lambda a: -.010*math.cos(a))
    for i in range(11):
        a = TAU*(i + .5)/11; o = V(math.sin(a), 0, math.cos(a)); at = max(0, -o[2]); hoja(m, c + V(o[0]*r[0], .004, o[2]*r[1]) + o*.006, uni(o*(.75 - .25*at) + V(0, -.62 - .5*at, 0) + V(o[2], 0, -o[0])*(.35 if i % 2 else -.30)*(1 - at)), .088 + .080*at + .010*(i % 3), .056 + .026*at, uni(o + V(0, .8 - .4*at, 0)), mz(H2, H1, .5*(i % 2)), H1 if i % 2 else H0, dobla=V(0, -.18, 0))
    n = c + V(.052, -.006, .112); m.gema(n, uni(V(.35, .1, 1)), .024, .016, H1, 'Pelo', n=7, h2=.02)
    for l, dx, L, a in (('A', .010, .150, .40), ('B', -.014, .120, -.10)): p = n + V(dx, -.012, .004); m.pieza('Hoja' + l, p, 'Bufanda'); hoja(m, p, uni(V(a, -1, .42)), L, .078, uni(V(.3, .25, 1)), H2, H0 if l == 'A' else H1, dobla=V(.05, 0, .06))


# ------------------------------------------------------------------------------ efectos facetados (escondidos hasta que un clip los usa)
FX = dict(Estrella=3, Polvo=6, Miga=5, Tierra=5, Bel=6, Nota=2, Arco=8)
def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Ardilla', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], rgb('#ffffff'), 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), rgb('#ffffff'), 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat, n in ((.105, .042, .026, 'FxSol', 8), (.060, .026, .036, 'Brillo', 8)):
            A = [V(math.cos(TAU*k/(2*n)), math.sin(TAU*k/(2*n)), 0)*(r1 if k % 2 == 0 else r2)*(1.0 if k % 4 == 0 else .82) for k in range(2*n)]
            for s in (1, -1):
                for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, C0, mat)
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#efe6d6'), rgb('#cdbfa8'), .5*(i % 2)), jit=.05)
    for i in range(FX['Miga']): chico(f'FxMiga{i}'); m.gema(o, V(.2, 1, .1), .012, .014, N0 if i % 2 else N1, 'Pelo', n=4)
    for i in range(FX['Tierra']): chico(f'FxTierra{i}'); m.gema(o, V(.3, 1, .2), .024, .022, mz(K2, K3, .5*(i % 2)), 'Pelo', n=5)
    chico('FxMonte'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r*.92, n=9, p=2) for y, r in ((-.02, .115), (.014, .098), (.042, .062), (.058, .022))], lambda u, k, c, n: mz(K2, K1, m.az.uniform(0, .8)), jit=.10)
    for i in range(FX['Bel']): chico(f'FxBel{i}'); bellota_chica(m, o, Y, 1.55)
    chico('FxEstela'); m.loft([np.array([o + V(math.cos(a)*r, math.sin(a)*r, -z) for a in (TAU*k/6 for k in range(6))]) for z, r in ((0, .016), (.06, .026), (.24, .014), (.42, .001))], C0, 'FxSol', jit=0, jit_p=0)
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); col = rgb('#fff3c4')
        for x in ((-.030, .030) if i else (0,)): m.gema(o + V(x - .012, -.050, 0), Z, .022, .010, col, 'FxSol' if i else 'FxNaranja', n=8, aplana=.8); m.caja(o + V(x + .006, 0, 0), X, Y, Z, (.0042, .052, .0042), col, 'FxSol' if i else 'FxNaranja')
        if i: m.caja(o + V(.006, .048, 0), uni(V(1, .15, 0)), uni(V(-.15, 1, 0)), Z, (.034, .009, .0045), col, 'FxSol')
        else: m.mechon(o + V(.006, .050, 0), uni(V(.7, -.5, 0)), .050, .010, .005, col, col, arriba=Z, mat='FxNaranja')
    chico('FxCorazon'); A = [V(16*math.sin(a)**3, 13*math.cos(a) - 5*math.cos(2*a) - 2*math.cos(3*a) - math.cos(4*a), 0)*.0040 for a in (TAU*k/18 for k in range(18))]
    for s in (1, -1):
        for k in range(18): q = np.array([o + V(0, 0, s*.024), o + A[k], o + A[(k + 1) % 18]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, C0, 'FxRojo')
    chico('FxHoyo'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=12, p=2) for y, r in ((.004, .120), (.005, .02))], K3*.35, tapas=(False, True), jit=0)
    for i in range(12): a = TAU*i/12; m.gema(o + V(math.sin(a)*.142, .012, math.cos(a)*.142), V(m.az.uniform(-.3, .3), 1, m.az.uniform(-.3, .3)), .046 + m.az.uniform(-.008, .010), .034, mz(K1, K2, m.az.uniform(0, 1)), 'Pelo', n=5, h2=.02)
    chico('FxBurbuja'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=9, p=2) for y, r in ((-.040, .006), (-.028, .028), (0, .040), (.028, .028), (.040, .006))], [A1, A0, BLANCO], 'Nuez', jit=0); m.gema(o + V(-.016, .018, .032), uni(V(-.4, .5, 1)), .0085, .003, C0, 'Brillo', n=6)
    for i in range(3): chico(f'FxZeta{i}'); m.caja(o + V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); m.caja(o - V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); d = uni(V(.052, .060, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.040, .0085, .0078), BLANCO)
    chico('FxGota'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .016), (-.004, .018), (.014, .010), (.036, .001))], [A1, A0, BLANCO], 'Nuez', jit=0)
    for i in range(FX['Arco']):          # barrido: tramos de un aro que aparecen uno tras otro
        chico(f'FxArco{i}'); w = 1.0; a0, a1 = TAU*.004, TAU*.121; Q = []
        for j in range(7): a = mz(a0, a1, j/6); d = V(math.sin(a), 0, math.cos(a)); f = w*math.sin(math.pi*(.16 + .68*j/6)); Q.append(np.array([o + d*(.98 + .070*f), o + d*.95 + V(0, .022*f, 0), o + d*(.98 - .115*f), o + d*.95 - V(0, .022*f, 0)]))
        m.loft(Q, C0, 'Brillo' if i % 3 != 1 else 'FxNaranja', jit=0, jit_p=0)


def construir(con_clips=True, solo=None):
    m = Modelo('Ardilla_bellotera', 11); materiales(m)
    tronco(m); pelo_tronco(m); cola(m); despensa(m); cartel(m); piernas(m); brazos(m); cabeza(m); ojos(m); orejas(m); coronilla(m); gorro(m); mariquita(m)
    bandolera(m); cinturon(m); nuez(m); bufanda(m); resortera(m); bellota(m, V(.150, .392, .215), 1.12); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Globo', 'Pupila', 'Parpado', 'Bajo', 'Equis', 'Mareo', 'Risa', 'Lengua', 'Ojo', 'Bellota', 'Cara', 'Resortera', 'Liga', 'Badana', 'Gusano', 'Banderita', 'Mariquita', 'Elitro'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo',), dist=.34, minimo=.40, gama=.80, tinte=(1.0, .90, .84))
    for grupo in (('Bellota', 'CaraA'), ('Resortera', 'Liga', 'Badana'), ('Mariquita', 'Elitro')): m.hornear_luz(sin_piezas=[n for n in m.orden if not n.startswith(grupo)], sin_mats=('Brillo',), dist=.10, minimo=.50, gama=.8, tinte=(1.0, .90, .84), suelo=-1e9)
    if con_clips:
        import ardilla_clips as A; A.animar(m, solo)
    return m

if __name__ == '__main__':
    # python3 herramientas/ardilla.py [salida.glb] [Clip1,Clip2]     sin clips arma los 29 (unos 100 s); con dos o tres, 10 s
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/ardilla/Ardilla_bellotera.glb'); m = construir(True, set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None); print(m.escribir(ruta), ruta)
