"""Pulga luchadora (Pantano Pulga, Nv 17), hecha desde cero: La Picazón, enmascarada de lucha libre, y Roncha, la garrapata que espera el relevo en su hombro.

Una pulga es dos patas enormes con alguien encima, así que todo sale de ahí: muslos de tambor, canillas largas en zeta y botas de lucha. Parada mide medio gato y algo; estirada,
el doble. Tiene cuatro brazos (seis patas menos las dos de saltar), la guata de placas que ya parecía un abdomen marcado, y las cerdas del lomo peinadas en una cresta.
Nadie le ha visto la cara, y nunca le han contado hasta tres.

    python3 herramientas/pulga.py salida.glb [--quieto | Clip1,Clip2]

Ejes: y arriba, +z adelante, «D» = +x. Medidas en bloques (el Maine Coon mide 1,83).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pulga_formas import *
from blando import Blando, marco3
RAIZ = os.path.dirname(AQUI); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/pulga/Pulga_luchadora.glb'); NOMBRE = 'Pulga_luchadora'
LADOS = (('D', 1), ('I', -1))

# ------------------------------------------------------------------------------ cabeza: toda máscara
HC = V(0, 1.060, .050)
CAB = Masa(elip(HC + V(0, .024, -.022), (.200, .182, .194)), (elip(HC + V(.086, -.074, .060), (.088, .078, .092)), .07), (elip(HC + V(-.086, -.074, .060), (.088, .078, .092)), .07), (elip(HC + V(0, -.090, .112), (.094, .062, .086)), .06), (elip(HC + V(0, -.142, .080), (.062, .042, .056)), .05))
def cara_(az, el, h=0.0): return CAB.desde(HC, az, el, h)
def angulos(c): q = np.asarray(c, float) - HC; r = np.linalg.norm(q); return math.degrees(math.atan2(q[0], q[2])), math.degrees(math.asin(q[1]/r))
AB = 27.0                                                       # hasta qué ángulo llega la boca
def boca_el(a): return -34.0 + 7.0*(min(abs(a), AB)/AB)**1.7 + 2.0*max(-1, min(1, a/AB))          # sonrisa de lado: se tiene fe
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
OV = 31.5                                                       # hasta dónde llega el hoyo de la boca en la máscara
def ov(a, k): return boca_el(a) + (13.5 if k > 0 else -17.5)*math.sqrt(max(0.0, 1 - (a/OV)**2))          # borde de arriba (k > 0) y de abajo del hoyo
def color_mascara(c, n, u=0, v=0):
    az, el = angulos(c); b = mz(mz(AZ2, AZ1, lim_(.25 + .75*float(n[1]))), AZ3, lim_(-float(n[1]))*.6); b = mz(b, AZ0, .30*lim_(float(n[1])*2 - 1.2))
    return b
def color_hocico(c, n, u=0, v=0): az, el = angulos(c); b = mz(mz(VI1, VI0, lim_(.70 + .6*float(n[1]))), MEN, lim_(.15 - 1.5*float(n[1])))*(1 + .55*lim_(-float(n[1]))); return mz(b, FU0, .55*lim_(1.15 - math.hypot((abs(az) - 25)/9, (el - boca_el(az) - 4)/8)))
RO = .082                                                       # radio del ojo
EC = {l: HC + V(s*.090, .017, .134) for l, s in LADOS}
def cabeza(m):
    m.pieza('Cabeza', HC + V(0, -.150, -.045), m.nombre); az = simetrico([0, 4, 8.5, 13.5, 19, 24, AB, 32, 40, 50, 60, 72, 86, 102, 119, 136, 153, 167]) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= AB else boca_el(math.copysign(AB, a)) - 50*suave((abs(a) - AB)/28); hi = lambda a: ov(a, 1) if abs(a) <= AB else lo(a) + (ov(AB, 1) - boca_el(AB))*(1 - suave((abs(a) - AB)/14)) + 5*suave((abs(a) - AB)/14); fr = (0, .07, .15, .24, .34, .45, .57, .70, .84, 1.0)
    malla(m, np.array([[cara_(a, hi(a) + (89.6 - hi(a))*f) for a in az] for f in fr]), color_mascara, 'Mascara', cv=True, ref=HC, jit=.030); den = [a for a in az if abs(a) <= AB]; malla(m, np.array([[cara_(a, lo(a) + (hi(a) - lo(a))*f) for a in den] for f in (0, .30, .66, 1.0)]), color_hocico, 'Piel', ref=HC, jit=.025)
    for s in (1, -1): malla(m, np.array([[cara_(a, lo(a) + (hi(a) - lo(a))*f) for a in [q for q in az if q*s >= AB - .1]] for f in (0, 1.0)]), color_mascara, 'Mascara', ref=HC, jit=.03)
    # paladar, labio y dientes de arriba (le falta uno); los colmillos asoman aunque cierre la boca
    bo = np.array([cara_(a, boca_el(a), -.004) for a in np.linspace(-AB, AB, 19)]); ce = HC + V(0, -.074, .020); malla(m, np.array([bo*(1 - f) + (ce + V(0, .022*math.sin(math.pi*f), 0))*f for f in (0, .2, .55, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), 'Piel', ref=lambda c: -Y, jit=.03)
    m.tubo([cara_(a, boca_el(a) + .7, .0008) for a in np.linspace(-AB - 1.5, AB + 1.5, 21)], [.0015] + [.0044]*19 + [.0015], mz(Q2, FU2, .30), 'Piel', n=6, jit=.02)
    A_ = np.linspace(-36, 36, 13); malla(m, np.array([[cara_(a, boca_el(a) + 6 + (-70 - boca_el(a) - 6)*f, -.016 - .030*math.cos(math.radians(a*2.4))*math.sin(math.pi*f)) for a in A_] for f in (0, .2, .45, .7, 1.0)]), lambda c, n, u, v: mz(BOCA, BOCA2, lim_(u*1.6)), 'Piel', ref=HC, jit=.02)          # el fondo oscuro de la boca
    for s in (1, -1): p = cara_(s*OV, boca_el(s*OV), .0030); n = CAB.normal(p); aro(m, p + n*.002, n, .0088, .0040, AM1, 'Bronce', n=9, n2=5)          # ojal de cada comisura
    for i, a in enumerate(np.linspace(-18, 18, 7)):
        if i == 4: continue
        p = cara_(a, boca_el(a) - .3, -.017); n = CAB.normal(cara_(a, -28)); la = uni(np.cross(Y, n)); m.caja(p - Y*.0085, la, -Y, uni(np.cross(la, -Y)), (.0078, .0095, .0045), BL0, 'Piel', b=.35, jit=.02)
    for a in (-21.5, 21.5): p = cara_(a, boca_el(a) + .3, .0005); n = CAB.normal(p); m.mechon(p, uni(-Y*1.0 + n*.10), .0230, .0085, .0060, BL0, BL0, arriba=n, mat='Piel', perfil=((0, .9), (.35, 1), (.7, .6), (1, 0)), jit=.02)
    m.tubo([cara_(OV*math.sin(q), ov(OV*math.sin(q), 1), .0030) for q in np.radians(np.linspace(-90, 90, 25))], [.0058]*25, lambda u, k, c, n: BL0 if int(u*25) % 2 else BL2, 'Mascara', n=6, jit=.02)
    # la franja que parte la frente, la nariz y el sello de la picazón
    for l, s in LADOS: m.tubo([cara_(s*(4.8 + 1.7*((i % 2)*2 - 1)), e, .0012) for i, e in enumerate(np.linspace(-8, 84, 17))], [.0040]*17, AM1, 'Mascara', n=5, jit=.02)
    P = np.array([[cara_(x, e, 0) for x in (-3.4, 0, 3.4)] for e in np.linspace(-9, 86, 18)]); N = np.array([[CAB.normal(q) for q in f] for f in P]); pano(m, P, N, .0045, lambda c, n, u, v: mz(FU2, FU1, lim_(.3 + .7*float(n[1]))), 'Mascara', jit=.03)
    c = cara_(0, -12, -.004); m.pieza('Nariz', c, 'Cabeza'); bola(m, c + Z*.007, (.0245, .0185, .021), lambda u, k, q, n: mz(FU2, FU1, lim_(.35 + .7*float(n[1]))), 'Mascara', n=11, filas=(-.96, -.7, -.2, .35, .75, .96)); [m.gema(c + V(s*.0095, -.009, .024), uni(V(s*.5, -.5, 1)), .0038, .0014, FU3, 'Mascara', n=6) for s in (1, -1)]
    llamas(m); mandibula(m); ojos(m); cresta(m); antenas(m); cordones(m)

LLAMA = ((-18, 25.5), (-6, 28.5), (2, 38), (12, 29), (25, 47), (37, 30.5), (52, 41), (64, 29), (84, 28.5), (106, 26), (130, 25), (156, 24.6), (182, 24.8), (208, 25.2), (236, 25.6), (262, 26.0), (288, 26.0), (314, 26.4), (330, 26.6))
AE = {l: angulos(EC[l]) for l, _ in LADOS}
def llamas(m):
    """Las llamas amarillas alrededor de los ojos: es lo primero que se reconoce."""
    for l, s in LADOS:
        a, e = AE[l]; f = lambda x, y, h, a=a, e=e, s=s: cara_(a + s*x/max(.35, math.cos(math.radians(e + y))), e + y, h)
        calco(m, f, polar([(q, r*1.075) for q, r in LLAMA]), AZ4, h=.0035, centro=(0, 0), pasos=(1.0, .72, .20)); calco(m, f, polar(LLAMA), lambda c, n: mz(AM2, AM1, lim_(.35 + .8*float(n[1]))), borde=AM2, h=.0075, centro=(0, 0), pasos=(1.0, .72, .20))
    # sello: una roncha con sus tres rayitas de picazón
    f = lambda x, y, h: cara_(x/math.cos(math.radians(47)), 47 + y, h); calco(m, f, polar([(q, 10.6) for q in range(0, 360, 24)]), AM1, h=.0085, borde=AM2, centro=(0, 0)); calco(m, f, polar([(q, 7.2) for q in range(0, 360, 30)]), lambda c, n: RR2, h=.0135, borde=RR3, hundido=-.004, centro=(0, 0)); calco(m, f, polar([(q, 3.4) for q in range(0, 360, 45)], -1.6, 1.8), RR0, h=.0165, hundido=-.012, centro=(-1.6, 1.8))

def mandibula(m):
    m.pieza('Mandibula', HC + V(0, -.070, -.012), 'Cabeza'); az = simetrico([0, 4, 8.5, 13.5, 19, 24, AB]); ba = lambda a: ov(a, -1)
    malla(m, np.array([[cara_(a, boca_el(a) - .9 + (ba(a) - boca_el(a) + .9)*f, -.0010) for a in az] for f in (0, .28, .62, 1.0)]), color_hocico, 'Piel', ref=HC, jit=.025); az2 = simetrico([0, 8.5, 19, AB, 37, 48]); ar = lambda a: ba(a) if abs(a) <= AB else boca_el(math.copysign(AB, a)) - 50*suave((abs(a) - AB)/28) + 5
    malla(m, np.array([[cara_(a, ar(a) + (-88 - ar(a))*f, -.0010 - .0065*lim_((abs(a) - AB)/8)) for a in az2] for f in (0, .28, .62, 1.0)]), color_mascara, 'Mascara', ref=HC, jit=.03)
    m.tubo([cara_(a, boca_el(a) - 2.0, .0006) for a in np.linspace(-AB + 1, AB - 1, 21)], [.0015] + [.0052]*19 + [.0015], mz(Q1, FU1, .35), 'Piel', n=6, jit=.02)
    bo = np.array([cara_(a, boca_el(a) - 1.6, -.005) for a in np.linspace(-AB + 1, AB - 1, 19)]); ce = HC + V(0, -.092, .022); malla(m, np.array([bo*(1 - f) + (ce - V(0, .020*math.sin(math.pi*f), 0))*f for f in (0, .2, .55, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), 'Piel', ref=lambda c: Y, jit=.03)
    q = lambda z, a, h, y: ovalo((0, HC[1] + y, HC[2] + z), X, Y, a, h, h*.7, n=11, fase=.5, p=2.4); m.pieza('Lengua', HC + V(0, -.090, .040), 'Mandibula'); m.loft([q(z, a, h, y) for z, a, h, y in ((.050, .026, .008, -.098), (.090, .036, .011, -.101), (.130, .037, .011, -.104), (.158, .026, .009, -.107), (.170, .010, .005, -.108))], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Piel')
    m.act = 'Mandibula'; m.tubo([cara_(OV*math.sin(q), ov(OV*math.sin(q), -1), .0030) for q in np.radians(np.linspace(-89, 89, 23))], [.0058]*23, lambda u, k, c, n: BL0 if int(u*23) % 2 else BL2, 'Mascara', n=6, jit=.02)

def ojos(m):
    """Ojos enormes dentro de la máscara: párpados con sombra fucsia, pestañas y una llama por ceja. Miran al frente en reposo; los párpados giran sobre el eje de los costados."""
    capa = lambda c, r, f0, f1, nf, l0=-86, l1=86, nl=13: np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    anillos = lambda c, r, an, n=24: np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in LADOS:
        c = EC[l]; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 11, 20, 28.5, 34.5, 37.5, 52, 68, 88, 110)); cols = (LI0, LI0, LI1, LI2, LI3)
        for i in range(9): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, nn, u, v: mz(mz(q, LI0, .60*lim_((c[1] - p[1])/.03)), LI2, .40*(int(v*24) % 2 == 0)*(i in (2, 3))) if i < 4 else q))(cols[i]) if i < 5 else (lambda p, nn, u, v: mz(ESCL, ESCL2, lim_((p[1] - c[1])/.07))), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.035 if i < 4 else .01)
        Q = lambda x, y, h=0.0, c=c: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([Q(17*k*math.cos(g), 18.5*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-13, 15, 8.6), (12, -14, 4.2), (1, 26, 2.6)): f = lambda k, h: np.array([Q(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + (.0092 if sg > 0 else .0070); malla(m, capa(c, r, 0, sg*150, 10), lambda p, nn, u, v, sg=sg: FU3 if u < .05 else (mz(FU2, FU1, lim_(.2 + u*1.4)) if sg > 0 else mz(Q1, Q0, .30 + .30*(int(u*9) % 2))), 'Piel', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), FU3, 'Piel', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 17)); m.tubo([c + (r + .0010)*V(math.sin(q), 0, math.cos(q)) for q in bs], [.004] + [.0082 if sg > 0 else .0054]*15 + [.004], OSC if sg > 0 else Q2, 'Piel', n=6, jit=.02)
            if sg > 0:          # pestañas
                for b, L, up in ((38, .034, .55), (54, .043, .75), (70, .045, 1.0), (84, .036, 1.25)): q = math.radians(s*b); o = V(math.sin(q), .10, math.cos(q)); m.mechon(c + uni(o)*(r - .002), uni(o*.85 + V(s*.55, up*.55, 0)), L, .0072, .0052, OSC, OSC, arriba=uni(V(0, 1, 0)), dobla=V(0, .5, 0), mat='Piel', perfil=((0, 1), (.4, .85), (1, 0)))
        # ceja: la llama de más arriba, que es de género grueso y se mueve
        r = RO + .015; e = lambda b: math.radians(47 + 5*(b/60)**2); arco = lambda b: c + r*V(math.sin(math.radians(s*b)), math.cos(math.radians(b))*math.sin(e(b)), math.cos(math.radians(b))*math.cos(e(b))); m.pieza('Ceja' + l, c + r*V(0, math.sin(math.radians(47)), math.cos(math.radians(47))), 'Ojo' + l)
        C_a = [arco(b) for b in (-52, -40, -26, -10, 6, 22, 38, 52)] + [arco(60) + V(s*.022, .024, -.012), arco(62) + V(s*.044, .058, -.030)]; G_ = (.0045, .0110, .0150, .0168, .0172, .0168, .0155, .0130, .0085, .0012); secs = []
        for i, p in enumerate(C_a): d = uni(C_a[min(i + 1, 9)] - C_a[max(i - 1, 0)]); o = uni(p - c); o = uni(o - d*np.dot(o, d)); secs.append(ovalo(p, np.cross(o, d), o, G_[i]*1.18, G_[i]*.72, n=7, p=2.0))
        m.loft(secs, lambda u, k, q, nn: mz(AM2, AM1, lim_(.45 + .8*float(nn[1]))) if nn[1] > -.35 else AM3, 'Mascara', jit=.03); m.mechon(arco(44) + V(0, .008, -.004), uni(V(s*.35, 1, -.45)), .046, .0150, .0100, AM1, AM1, arriba=Z, dobla=V(s*.3, 0, 0), mat='Mascara', perfil=((0, 1), (.4, .8), (1, 0)))
        fr = Q(0, 0); sup = lambda x, y, h=.021, Q=Q: Q(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -12 + 25*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0092]*7 + [.003], OSC, 'Piel', n=5, jit=0)
        m.pieza('Paz' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, 2 - 17*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0092]*7 + [.003], OSC, 'Piel', n=5, jit=0)
        m.pieza('Aprieta' + l, fr, 'Ojo' + l, .002); m.tubo([sup(-s*30, 20, .029), sup(s*22, 0, .033), sup(-s*30, -20, .029)], [.005, .0105, .005], OSC, 'Piel', n=5, jit=0)          # > <
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); [m.tubo([sup(-26*k, -26), sup(0, 0, .025), sup(26*k, 26)], [.008, .010, .008], OSC, 'Piel', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(31)], [.0052]*30 + [.002], AZ4, 'Piel', n=4, jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b_), -.32 - .20*math.cos(b_*1.1), math.cos(b_)*.92) for b_ in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

# ------------------------------------------------------------------------------ cresta, antenas y cordones de la máscara
def meridiano(q, h=0.0):
    """Por la línea del medio: q = grados desde la frente (0 = al frente a la altura de los ojos), por arriba, hasta la nuca (180)."""
    return cara_(0, q, h) if q <= 89.5 else cara_(180, 180 - q, h)
CREST = ((64, .082), (74, .112), (85, .138), (96, .154), (107, .160), (118, .152), (129, .134), (141, .110), (153, .082))
def cresta(m):
    """Las cerdas del lomo, peinadas para arriba con barro del pantano y teñidas."""
    az = m.az
    for g in range(3): m.pieza(f'Cresta{g}', meridiano((72, 103, 140)[g], -.004), 'Cabeza')
    for i, (q, L) in enumerate(CREST):
        m.act = f'Cresta{min(2, i//3)}'; p = meridiano(q, -.006); n = CAB.normal(meridiano(q)); at = uni(np.cross(X, n)); at = at if np.dot(at, V(0, 0, -1)) > -.2 or q > 90 else -at; d = uni(n + V(0, .30, -.12))
        for s in (0, 1, -1): k = 1 - .30*abs(s); b = p + X*s*.0135 - n*.004*abs(s); m.mechon(b, uni(d + X*s*.24), L*k*az.uniform(.95, 1.06), .0255, .0195, FU2, FU0 if (i + s) % 2 else FU1, arriba=uni(np.cross(X, d)), dobla=V(0, 0, -.42), mat='Pelo', quilla=.8, perfil=((0, .72), (.28, 1), (.66, .66), (1, 0)))
        [m.mechon(p + X*s*.024, uni(d*.7 + X*s*.75), L*.30, .0110, .0080, Q4, FU3, arriba=Z, mat='Pelo') for s in (1, -1)]
AN = {l: (cara_(s*78, 40), uni(V(s*.70, .78, .06))) for l, s in LADOS}
def antenas(m):
    """Cortas y con mazo en la punta, como las de una pulga: hacen de orejas."""
    for l, s in LADOS:
        b, d = AN[l]; n = CAB.normal(b); aro(m.en('Cabeza'), b + n*.003, n, .0225, .0060, AM1, 'Mascara', n=12, n2=6); g = uni(d + V(s*.35, -.25, .10)); p = b - d*.010; P = [p, b + d*.050, b + d*.050 + uni(d + g)*.046]; P.append(P[2] + g*.070)
        for i in range(3):
            m.pieza(f'Antena{l}{i}', P[i], 'Cabeza' if i == 0 else f'Antena{l}{i - 1}'); a, e = P[i], P[i + 1]
            if i < 2: m.tubo([a, mz(a, e, .5), e], [(.0150, .0125), (.0135, .0110), (.0125, .0115)][i] if 0 else ([.0155, .0120, .0125] if i == 0 else [.0125, .0105, .0120]), mz(Q2, Q1, .4), 'Piel', n=8, jit=.03); aro(m, e, uni(e - a), .0118, .0040, AM1, 'Mascara', n=9, n2=5)
            else:
                S_, N_ = marco(g, Z); m.loft([ovalo(a + g*.070*t, S_, N_, r*(1 + .10*(j % 2)), r*.80*(1 + .10*(j % 2)), n=9, p=2.1) for j, (t, r) in enumerate(((-.05, .0095), (.10, .0165), (.24, .0195), (.38, .0225), (.52, .0225), (.66, .0220), (.80, .0180), (.93, .0110), (1.0, .0030)))], lambda u, k, c, nn: mz(Q2, Q0, lim_(.45 + .5*float(nn[1]))) if int(u*8) % 2 else mz(Q3, Q1, .5), 'Piel', jit=.04)
NL, LL = 4, .235
def cordones(m):
    """La máscara se amarra atrás. Dos puntas largas: de ahí se agarra Roncha cuando ella vuela."""
    m.act = 'Cabeza'; f = lambda x, e, h=.005: cara_(180 + x, e, h); E_ = np.linspace(40, -6, 5)
    P = np.array([[f(x, e, .0005) for x in (-15, -8, 0, 8, 15)] for e in np.linspace(47, -34, 12)]); N = np.array([[CAB.normal(q) for q in g] for g in P]); pano(m, P, N, .0035, lambda c, n, u, v: AZ4, 'Mascara', jit=.03)
    for s in (1, -1): m.tubo([f(s*16, e, .004) for e in np.linspace(48, -35, 14)], [.0052]*14, AM1, 'Mascara', n=6, jit=.02); [aro(m, f(s*12, e, .006), CAB.normal(f(s*12, e)), .0068, .0026, O1, 'Bronce', n=8, n2=4) for e in E_]
    for i in range(4):
        for s in (1, -1): m.tubo([f(s*12, E_[i], .008), f(0, (E_[i] + E_[i + 1])/2, .0125 if s > 0 else .009), f(-s*12, E_[i + 1], .008)], [.0040]*3, BL0 if s > 0 else BL1, 'Tela', n=5, jit=.02)
    k = f(0, -11, .014); bola(m, k, (.0150, .0125, .0110), BL1, 'Tela', n=9)
    for s in (1, -1): m.tubo([k, k + V(s*.034, .024, -.008), k + V(s*.054, .008, -.014), k + V(s*.030, -.012, -.010), k], [.0050, .0058, .0062, .0058, .0050], BL0, 'Tela', n=6)
    for l, s in LADOS:
        b = k + V(s*.008, -.002, -.008); d = uni(V(s*.22, -.62, -.76)); an = 'Cabeza'
        for i in range(NL): m.pieza(f'Lazo{l}{i}', b + d*LL*i/NL, an); an = f'Lazo{l}{i}'; a, e = b + d*LL*i/NL, b + d*LL*(i + 1)/NL; m.tubo([a - d*.003, mz(a, e, .5), e + d*.003], [.0058]*3, BL0 if i % 2 else BL1, 'Tela', n=6, jit=.03)
        e = b + d*LL; m.tubo([e - d*.004, e + d*.022, e + d*.030], [.0074, .0062, .0024], O1, 'Bronce', n=7)

# ------------------------------------------------------------------------------ armado
def construir(con_clips=True, solo=None, fx=True, procesos=2, partes=None):
    import pulga_cuerpo as B, pulga_roncha as O
    m = Blando(NOMBRE, 17); m.jit, m.jit_p = .035, .04; materiales(m); m.pieza(NOMBRE, (0, 0, 0)); cabeza(m); B.cuerpo(m); O.roncha(m)
    if fx:
        import pulga_fx as F; F.piezas(m)
    m.madre = {n: m.piezas[n]['padre'] for n in m.orden}          # quién cuelga de quién lo lleva el actor; en el archivo todas cuelgan de la raíz: así una pieza que se aplasta no deforma a las que siguen
    for n in m.orden[1:]: m.piezas[n]['padre'] = NOMBRE
    hornear_luz(m)
    if con_clips:
        import pulga_clips as K; K.animar(m, solo, procesos)
    else: m.clip('Reposo', .1, lambda t: {'Cabeza': dict(t=V(0, 3e-5, 0)), **{n + l: dict(r=g) for l in 'DI' for n, g in (('Parpado', giro(x=-27)), ('Bajo', giro(x=36)), ('Ceja', giro(z=(1 if l == 'D' else -1)*9)))}})
    return m
def hornear_luz(m):
    """Sombra de contacto por grupos: lo que se mueve suelto no le deja mancha a lo demás."""
    luz = dict(sin_mats=SIN_LUZ, minimo=.46, gama=.85, tinte=(1.0, .93, .96)); viva = [n for n in m.orden if m.piezas[n]['escala'] > .5]; fuera = lambda *g: [n for n in m.orden if n not in viva or not any(n.startswith(q) for q in g)]
    cab = ('Cabeza', 'Mandibula', 'Nariz', 'Ojo', 'Globo', 'Parpado', 'Bajo', 'Ceja', 'Cresta', 'Antena'); m.hornear_luz(sin_piezas=fuera(*cab), dist=.16, suelo=-1e9, **luz)
    m.hornear_luz(sin_piezas=fuera('Cadera', 'Cinturon', 'Panza', 'Pecho', 'Cuello', 'Gaster', 'Tirantes'), dist=.14, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Muslo', 'Canilla', 'Pie', 'Punta'), dist=.10, suelo=-1e9, **luz)
    m.hornear_luz(sin_piezas=fuera('Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Yemas', 'Pulgar'), dist=.06, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Ro'), dist=.07, suelo=-1e9, **luz)
def sueltas(m): return [n for n in m.orden if n.startswith('Fx')]
def guardar(m, ruta): os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); return m.escribir(ruta, sueltas=sueltas(m))

if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; quieto = '--quieto' in sys.argv; m = construir(not quieto, set(a[1].split(',')) if len(a) > 1 else None, fx=not quieto); print(guardar(m, a[0] if a else SALIDA), len(m.orden), 'piezas')
