"""Cuervo Cartero (Pueblo Tejado, Nv 5), rehecho desde cero como personaje con el motor de la Ardilla bellotera.

Quién es: el cartero del pueblo. Reparte las cartas de los gatos de tejado en tejado... y antes las lee todas: sabe los chismes de
todo el mundo. Lo que lleva encima lo cuenta: gorra de cartero con insignia y una carta metida en la cinta (ahí vive una polilla que
se come las esquinas de las cartas), su carta urgente con carita y lacre rojo, que no entrega nunca, bandolera con sobres de
munición, saco de cartas, honda para los perros que muerden, cuello de plumas erizadas y alas que hacen de manos. En la cola lleva
clavado el cartel de «Se busca» del Ratón ladrón: él los pega por todo el pueblo.

Se arma con las mismas piezas que la ardilla (los clips de ardilla_clips.py le sirven), pero con plumas negro azulado, pico, alas con
plumas largas, cola de plumas, penachos en vez de orejas, patas de ave y sus propias cosas.

Uso: python3 herramientas/cuervo.py [salida.glb] [Clip1,Clip2]   (por defecto arte3d/pruebas/cuervo/Cuervo_cartero.glb)
"""
import inspect, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import ardilla as A

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

# ------------------------------------------------------------------------------ paleta: plumas negro azulado con brillo, pecho gris azulado
PAL = dict(R=('#6c7896', '#4a5470', '#343c54', '#252b3e', '#191d2b', '#0f111a'), C=('#a9b4cc', '#8893ad', '#69738d'), G=('#4d4c55', '#36353d', '#222127'),
           N=('#ffe08a', '#e2b347', '#a87a22', '#6b4a12'), I=('#f2f8ff', '#a9cdf2', '#5a8ac4', '#1c2b4a'), H=('#55648a', '#3a4562', '#283048', '#181d2d'))
for k, cs in PAL.items():
    for i, c in enumerate(cs): setattr(A, f'{k}{i}', rgb(c))
A.NARIZ = rgb('#16151b'); A.ROSA = rgb('#c98a9c')
PICO0, PICO1, PICO2 = rgb('#6d6f7c'), rgb('#44454f'), rgb('#26262d')
AZUL0, AZUL1, AZUL2 = rgb('#3d5596'), rgb('#2a3d72'), rgb('#1b2950')          # gorra
PAPEL0, PAPEL1, PAPEL2 = rgb('#fbf4e2'), rgb('#ecdfbf'), rgb('#cdb98d')
LACRE0, LACRE1 = rgb('#e0322b'), rgb('#9c1a1c')
POLILLA0, POLILLA1, POLILLA2 = rgb('#e8dcc0'), rgb('#bba987'), rgb('#7c6a4f')
CUERO0, CUERO1, CUERO2 = rgb('#a8703f'), rgb('#7c4e2a'), rgb('#52321a')

# tronco: un poco más de pecho, como pájaro
A.PECHO = [(y, w*1.05, f*1.12, b*1.02, z + .006) for y, w, f, b, z in A.PECHO]
# cola de plumas: baja, larga y hacia atrás, sube recién en la punta
A.COLA = [V(0, .204, -.118), V(0, .196, -.236), V(0, .226, -.360), V(0, .298, -.462), V(0, .404, -.522), V(0, .532, -.540), V(0, .656, -.522), V(0, .756, -.512), V(0, .826, -.560)]
A.GRUESO = [.050, .078, .100, .114, .120, .116, .102, .078, .040]
A.PELO = [.110, .178, .225, .250, .262, .252, .222, .172, .124]


def _parchar(fn, cambios):
    """Rehace una función de ardilla.py con su código cambiado."""
    s = inspect.getsource(fn)
    for a, b in cambios:
        assert a in s, f'no está en {fn.__name__}: {a[:70]}'; s = s.replace(a, b)
    exec(compile(s, A.__file__, 'exec'), A.__dict__)


def color_cola(k, lado, lomo, i=None):
    """Plumas negras con brillo azul en los costados; el espinazo más oscuro."""
    c = mz(mz(A.R4, A.R3, min(1, k*1.6)), A.R1, .55*lado); return mz(c, A.R5, .45*lomo*(1 - k))
A.color_cola = color_cola
_parchar(A.cola, [
    ("color_cola((i + u)/n, abs(nn[0]), max(0, float(np.dot(nn, eN))))", "color_cola((i + u)/n, abs(nn[0]), max(0, float(np.dot(nn, eN))), i)"),
    ("color_cola(k2*.92, lado, lom), mz(color_cola(min(1, k2 + .16), lado, lom*.6), R0, .30 + .35*lado*k2)", "color_cola(k2, lado, lom, i), mz(color_cola(k2, lado, lom*.6, i), R0, .18 + .30*lado*k2)"),
    (".044 + .012*math.sin(math.pi*k2), .024,", ".060 + .016*math.sin(math.pi*k2), .012,"),          # plumas anchas y planas, no pelo
    ("*(.24 if math.sin(g) < -.45 and 2.8 < u < 5.5 else 1)", "*(.24 if math.sin(g) < -.45 and 2.8 < u < 5.5 else 1)*(.42 + .30*abs(math.cos(g)))"),          # pegadas a la cola, abiertas a los lados: abanico
    ("C1, C0, arriba=o, dobla=-o*.26", "R3, R1, arriba=o, dobla=-o*.26"), ("C1, C0, arriba=N, perfil=PLUMA", "R3, R1, arriba=N, perfil=PLUMA")])


def color_cabeza(u, k, c, n):
    """Cabeza negra con brillo azul arriba y una ceja de plumas más clara."""
    x, y, z = abs(c[0]), c[1] - A.HC[1], c[2] - A.HC[2]
    if z > .03 and x > .030 and .050 < y < .078: return mz(A.R1, A.R0, .4)          # ceja
    if n[1] > .55: return mz(A.R2, A.R1, .55)
    if y < -.070 and z > -.02: return mz(A.C2, A.R2, .5)          # garganta
    return mz(A.R4, A.R2, min(1, max(0, .35 + .5*n[1] + 1.0*z)))
A.color_cabeza = color_cabeza

PICO = lambda u, k, c, n: A.BOCA if n[1] < -.72 and abs(c[0]) < .03 else mz(mz(PICO2, PICO1, min(1, max(0, .5 + .8*n[1]))), PICO0, max(0, n[1] - .6)*1.5)
A.PICO = PICO; A.PICO0, A.PICO1, A.PICO2 = PICO0, PICO1, PICO2
_parchar(A.cabeza, [          # el hocico pasa a ser un pico largo y curvo; sin nariz, sin bigotes, sin paletas
    ("((.130, -.052, .094, .064, .056), (.182, -.054, .080, .056, .048), (.214, -.056, .056, .044, .036), (.230, -.056, .030, .027, .022))], lambda u, k, c, n: BOCA if n[1] < -.72 and abs(c[0]) < .05 else mz(C1, C0, .5 + .5*n[1]))",
     "((.108, -.036, .086, .058, .042), (.160, -.042, .074, .048, .034), (.215, -.050, .056, .036, .026), (.270, -.060, .036, .024, .017), (.315, -.074, .019, .013, .009), (.345, -.094, .006, .004, .003))], PICO)"),
    ("m.gema(HC + V(0, -.026, .228)", "0 and m.gema(HC + V(0, -.026, .228)"), ("m.gema(HC + V(.006, -.020, .2395)", "0 and m.gema(HC + V(.006, -.020, .2395)"),
    ("m.tubo([piel(0, y) for y in (-.040, -.056, -.074)]", "0 and m.tubo([piel(0, y) for y in (-.040, -.056, -.074)]"),
    ("for s in (1, -1): m.tubo([piel(s*x, y)", "for s in (): m.tubo([piel(s*x, y)"),
    ("m.caja(HC + V(.0118, -.0965, .2070)", "0 and m.caja(HC + V(.0118, -.0965, .2070)"),
    ("m.loft([q(-.0046), q(.0046)], DIENTE, jit=.02)", "pass"),
    ("((.100, -.096, .050, .008, .024), (.150, -.099, .047, .008, .024), (.186, -.100, .034, .008, .018), (.203, -.098, .016, .006, .010))], lambda u, k, c, n: BOCA if n[1] > .5 else C1)",
     "((.100, -.088, .060, .008, .022), (.160, -.085, .050, .008, .020), (.220, -.084, .036, .007, .014), (.270, -.086, .020, .005, .008), (.300, -.090, .006, .003, .003))], lambda u, k, c, n: BOCA if n[1] > .5 else mz(PICO2, PICO1, .4))"),
    ("for i, dy in enumerate((.012, -.004, -.020)): p = HC + V(s*.066", "for i, dy in enumerate(()): p = HC + V(s*.066"),
    ("mz(mz(R1, C1, min(1, max(0, .75 - 2.2*n[1] + .5*u))), ROSA, .62 if u > .97 else (.26 if u > .78 else 0))", "mz(mz(R3, C2, min(1, max(0, .55 - 2.2*n[1] + .5*u))), ROSA, .35 if u > .97 else 0)"),          # cachetes de plumas, apenas sonrojados
])
_cabeza_ardilla = A.cabeza
def cabeza(m):
    _cabeza_ardilla(m)
    m.en('Cabeza')
    for s in (1, -1): m.gema(A.HC + V(s*.022, -.028, .232), uni(V(s*.5, .6, .6)), .0055, .0016, A.NARIZ, 'Pelo', n=6, h2=.002, aplana=.5)          # narinas
    for s in (1, -1):          # plumitas cerdosas sobre el pico (las tienen los cuervos de verdad)
        for i in range(4): m.mechon(A.HC + V(s*(.012 + .010*i), -.018 + .004*i, .150 - .006*i), uni(V(s*.15, .05, 1)), .050 - .006*i, .012, .004, A.R3, A.R2, arriba=Y, dobla=V(0, -.10, 0), perfil=((0, 1), (1, .2)))
    for s in (1, -1):          # comisura del pico
        m.gema(A.HC + V(s*.046, -.058, .128), uni(V(s, 0, .4)), .010, .003, PICO2, 'Pelo', n=6)
A.cabeza = cabeza


def orejas(m):
    """Sin orejas: dos penachos de plumas que se paran cuando se enoja y se aplastan cuando tiene miedo (los mueven los mismos clips)."""
    for l, s in (('D', 1), ('I', -1)):
        b = A.HC + V(s*.118, .132, -.040); d = uni(V(s*.42, 1, -.55)); S, N = marco(d, V(s*.35, 0, 1)); m.pieza('Oreja' + l, b, 'Cabeza')
        m.loft([ovalo(b + d*y, S, N, w, w*.8, n=8, p=2.1) for y, w in ((-.020, .018), (.010, .028), (.040, .018), (.060, .004))], [A.R4, A.R3], jit=.05)
        for i, (g, L) in enumerate(((-.70, .098), (-.42, .124), (-.14, .152), (.14, .146), (.42, .124), (.68, .094))):
            m.mechon(b + d*.010 + S*g*.022, uni(d + S*g*.55 - N*.20), L, .030, .010, A.R4, A.R1, arriba=N, dobla=-N*.30 + S*g*.15, perfil=A.PLUMA)
        for i in range(3): m.mechon(b - d*.012 + S*(i - 1)*.014 + N*.010, uni(d*.5 - N*.8 + S*(i - 1)*.3), .060, .022, .008, A.R3, A.R1, arriba=d, perfil=A.CORTO)          # plumitas de la base
A.orejas = orejas


def gorra(m):
    """Gorra de cartero azul con cinta roja, visera e insignia de sobre dorado. En la cinta, una carta metida (hace de «pluma»)."""
    e = uni(V(-.12, 1, -.10)); c = A.HC + V(-.004, .118, -.010); m.pieza('Gorro', c, 'Cabeza'); S, N = marco(e, Z); m.casco = dict(c=c, e=e, S=S, N=N)
    def pinta(u, k, x, n):
        y = float(np.dot(x - c, e))
        if .006 < y < .040: return LACRE0 if int(k) % 2 else mz(LACRE0, LACRE1, .3)
        return mz(mz(AZUL2, AZUL1, min(1, max(0, .5 + .6*float(np.dot(n, e))))), AZUL0, max(0, float(np.dot(n, uni(V(-.4, .6, .6)))))*.4)
    P = [(-.014, .112, .108), (-.006, .124, .118), (.040, .128, .122), (.070, .138, .132), (.090, .150, .142), (.102, .148, .140), (.108, .120, .112), (.110, .040, .036)]
    m.loft([ovalo(c + e*y + N*(.012*(y > .05)), S, N, rx, rn, n=18, p=2.2) for y, rx, rn in P], pinta, tapas=(False, True), jit=.02)
    m.loft([ovalo(c + e*y, S, N, rx*.94, rn*.94, n=18, p=2.2) for y, rx, rn in ((-.014, .112, .108), (-.004, .104, .100), (.050, .100, .096))], AZUL2, tapas=(False, True), jit=0, hueco=True)
    v0 = c + e*.000 + N*.090; ab = uni(N*.9 - e*.30)          # visera
    m.loft([ovalo(v0 + S*x*.110, ab, e, max(.004, .070*math.sqrt(max(0, 1 - x*x))), .006, n=8, p=2.3) for x in np.linspace(-.98, .98, 13)], lambda u, k, x, n: mz(rgb('#15181f'), rgb('#3a4050'), max(0, float(n[1]))), jit=0)
    for g in np.linspace(0, TAU, 8, endpoint=False):          # costuras de la copa
        Q = [m.pegar(['Gorro'], [c + e*y + (S*math.cos(g) + N*math.sin(g))*.5], [-(S*math.cos(g) + N*math.sin(g))], .7)[0] for y in (.046, .066, .086, .100)]
        m.trazo([q for q in Q if q is not None], .0020, .0016, AZUL2, 'Pelo')
    m.gema(c + e*.112, e, .016, .006, AZUL1, 'Pelo', n=8, h2=.004)          # botón de arriba
    for s_ in (1, -1): m.gema(c + e*.012 + S*s_*.112 + N*.020, uni(S*s_ + N*.2), .010, .004, A.N1, 'Nuez', n=7, h2=.003)          # botones del barbiquejo
    m.tubo([v0 + S*.108*math.sin(a) + ab*.066*math.cos(a) for a in np.linspace(-math.pi/2, math.pi/2, 13)], [.0034]*13, rgb('#2a2f3b'), n=4, tapas=(False, False))          # ribete de la visera
    b = m.pegar(['Gorro'], [c + e*.072 + N*.6], [-N], .7)[0]          # insignia
    if b is not None:
        p, n = b; m.gema(p + n*.004, n, .026, .006, A.N2, 'Nuez', n=8, h2=.006, arriba=e)
        m.caja(p + n*.010, S, e, n, (.015, .010, .003), A.N0, 'Nuez', b=.3)
        m.trazo([q for q in m.pegar(['Gorro'], [p + n*.3 + S*x + e*y for x, y in ((-.015, .010), (0, -.001), (.015, .010))], [-n]*3, .6) if q is not None], .0022, .0050, A.N3, 'Nuez')
    for s in (1, -1):          # barbiquejo
        Q = [q for q in m.pegar(['Cabeza', 'Cachete' + ('D' if s > 0 else 'I')], [A.HC + V(s*x, y, z) for x, y, z in ((.40, .100, .010), (.40, .040, .012), (.40, -.030, .012), (.40, -.095, .020))], [V(-s, 0, 0)]*4, .6) if q is not None]
        Q += [q for q in m.pegar(['Cabeza'], [A.HC + V(s*x, -.5, .040) for x in (.10, .05, 0)], [Y]*3, .6) if q is not None]; m.en('Gorro'); A.cinta(m, [(p + n*.004, n) for p, n in Q], .0075, .005, [rgb('#15181f'), rgb('#2a2f3b')])
    p = c + e*.026 - S*.112 + N*.010; m.pieza('Pluma', p, 'Gorro'); d = uni(V(-.30, .95, -.10))          # la carta metida en la cinta, asomando
    m.caja(p + d*.060, uni(np.cross(d, Z)), d, Z, (.042, .060, .004), lambda u, k, x, n: PAPEL0 if abs(n[2]) > .5 else PAPEL2, b=.2)
    m.gema(p + d*.088 + Z*.006, Z, .010, .003, LACRE0, 'Nuez', n=7)
A.gorro = gorra


def mariquita(m):
    """Una polilla que vive en la gorra y se come las esquinas de las cartas (las piezas se llaman como las de la mariquita)."""
    h = m.casco; o = uni(h['N']*.86 - h['S']*.50 + h['e']*.52); c = m.pegar(['Gorro'], [h['c'] + h['e']*.090 + o*.4], [-o], .6)[0]; p, n = c; n = uni(n + o)
    f = uni(V(.35, -.25, 1)); f = uni(f - n*np.dot(f, n)); S = np.cross(n, f); b = p + n*.006; m.bicho = dict(n=n, f=f)
    m.pieza('Mariquita', b, 'Gorro')
    m.loft([ovalo(b + f*z + n*.008, S, n, w, a, a, n=8, p=2.1) for z, w, a in ((-.038, .004, .004), (-.026, .010, .009), (-.010, .012, .011), (.004, .011, .011), (.014, .009, .009))], [POLILLA2, POLILLA1, POLILLA0], jit=.04)
    for s in (1, -1):
        m.gema(b + f*.016 + S*s*.0075 + n*.012, uni(f + S*s*.9 + n*.3), .0050, .0045, A.NEGRO, 'Nuez', n=6)
        m.tubo([b + f*.016 + S*s*.004 + n*.016, b + f*.030 + S*s*.014 + n*.030, b + f*.036 + S*s*.024 + n*.030], [.0012, .0012, .0028], POLILLA2, n=4, jit=0)          # antenas plumosas
        m.pieza('Elitro' + ('D' if s > 0 else 'I'), b - f*.002 + n*.016 + S*s*.004, 'Mariquita'); q0 = b - f*.002 + n*.017 + S*s*.004
        A_ = []
        for z, w in ((0, .004), (.010, .022), (.022, .032), (.034, .030), (.044, .016), (.048, .004)): q = q0 - f*z; A_.append(np.array([q + S*s*.0004 + n*.002, q + S*s*w + n*.001, q + S*s*w - n*.001, q + S*s*.0004 - n*.002]))
        m.loft(A_, lambda u, k, x, nn: POLILLA1 if u < .3 else POLILLA0, jit=.02, jit_p=0)
        m.gema(q0 - f*.022 + S*s*.018 + n*.0035, n, .0060, .0010, POLILLA2, 'Pelo', n=7); m.gema(q0 - f*.022 + S*s*.018 + n*.0045, n, .0030, .0010, A.NEGRO, 'Pelo', n=6)          # ojo falso en el ala
A.mariquita = mariquita


def _sobre(m, c, S, U, N, w, h, d, papel=(PAPEL0, PAPEL1, PAPEL2), lacre=True, k=1.0):
    """Sobre cerrado: S ancho, U alto, N hacia adelante. La solapa va atrás, con el lacre."""
    m.caja(c, S, U, N, (w*k, h*k, d*k), lambda u, q, x, n: papel[0] if float(np.dot(n, N)) > .6 else (papel[1] if float(np.dot(n, N)) > -.6 else papel[2]), b=.35)
    atras = lambda x, y: c + S*x*k + U*y*k - N*(d*k + .0008)
    for a, b in (((-w*.96, h*.94), (0, -h*.10)), ((w*.96, h*.94), (0, -h*.10))):
        m.trazo([(atras(*a), -N), (atras(*b), -N)], .0028*k, .0010, papel[2], 'Pelo', perfil=lambda u: 1.0)
    if lacre: m.gema(atras(0, -h*.10) - N*.002, -N, .016*k, .004*k, LACRE0, 'Nuez', n=9, h2=.004*k)


def bellota(m, c, k=1.0):
    """Su carta urgente: dice URGENTE, tiene carita y lacre rojo. Nunca la entrega."""
    e = uni(V(.06, 1, .04)); S, N = marco(e, Z); m.pieza('Bellota', c, 'Ardilla')
    _sobre(m, c, S, e, N, .086, .062, .016, k=k)
    m.tubo([c + S*x*k + e*.052*k + N*.017*k for x in (-.080, .080)], [.0030*k]*2, LACRE0, n=4, jit=0)          # franja roja de «urgente»
    m.tubo([c + S*x*k - e*.052*k + N*.017*k for x in (-.080, .080)], [.0030*k]*2, rgb('#3f62b4'), n=4, jit=0)
    m.caja(c + S*.058*k + e*.034*k + N*.017*k, S, e, N, (.016*k, .019*k, .0016*k), lambda u, q, x, n: rgb('#6fb35a') if float(np.dot(n, N)) > .5 else PAPEL2, b=.2)          # estampilla
    for a_ in np.linspace(0, TAU, 14, endpoint=False):          # dientes de la estampilla
        m.gema(c + S*(.058 + .017*math.cos(a_))*k + e*(.034 + .020*math.sin(a_))*k + N*.0185*k, N, .0022*k, .0008, PAPEL0, 'Pelo', n=5)
    m.gema(c + S*.058*k + e*.034*k + N*.0195*k, N, .0075*k, .001, rgb('#2f6b2a'), 'Pelo', n=8)          # el dibujo de la estampilla
    for sg, u0 in ((1, .062), (-1, .062)):          # cordel atado por detrás, con moño
        m.tubo([c + S*x*k + e*sg*0*k - N*(.0175*k) for x in (-.089, -.045, 0, .045, .089)], [.0022*k]*5, rgb('#c8a46a'), n=4, jit=0)
        m.tubo([c + e*y*k - N*(.0175*k) for y in (-.065, -.030, 0, .030, .065)], [.0022*k]*5, rgb('#c8a46a'), n=4, jit=0)
    for g_ in (1, -1): m.mechon(c - N*.019*k, uni(S*g_ + e*.4 - N*.3), .030*k, .010*k, .003*k, rgb('#c8a46a'), rgb('#e0c08a'), arriba=-N, perfil=((0, .6), (.5, 1.0), (1, .4)))
    for i, y in enumerate((-.040, -.050)): m.tubo([c + S*x*k + e*y*k + N*.0172*k for x in (-.070, -.010 - .012*i)], [.0016*k]*2, rgb('#7f8cae'), n=4, jit=0)          # renglones de la dirección
    esq = c + S*.086*k - e*.062*k + N*.016*k; m.cara(np.array([esq, esq - S*.020*k, esq + e*.020*k]) + N*.0012, N, PAPEL2, 'Pelo')          # esquina doblada
    cara = lambda x, y: m.pegar(['Bellota'], [c + S*x*k + e*y*k + N*.3], [-N], .5)[0]
    boton = lambda x, y, r, h, col, ap=1.0, mat='Pelo', n=8, dz=.0004: (lambda q: m.gema(q[0] + q[1]*dz, q[1], r*k, h, col, mat, n=n, h2=.003, arriba=e, aplana=ap))(cara(x, y))
    raya = lambda P, g=.0036: m.trazo([cara(x, y) for x, y in P], g*k, .0030, A.OJO, 'Pelo', perfil=lambda u: 1.0)
    Q = [(-.024, .000), (.024, .000)]
    m.pieza('CaraA', c + N*.060*k, 'Bellota')          # contenta
    for x, y in Q: boton(x, y, .0098, .0020, A.OJO, 1.25); boton(x - .003, y + .004, .0034, .0014, A.C0, mat='Brillo', n=5, dz=.002)
    for sg in (1, -1): boton(sg*.044, -.020, .0085, .0014, rgb('#f08a9a'), .6, n=7)
    raya(((-.016, -.018), (-.009, -.027), (0, -.030), (.009, -.027), (.016, -.018)))
    m.pieza('CaraB', c + N*.060*k, 'Bellota', escala=.002)          # «¡no me abras!»
    for x, y in Q: boton(x, y + .002, .0165, .0020, A.BLANCO, 1.15, n=9); boton(x, y + .001, .0062, .0014, A.OJO, 1.1, n=6, dz=.002); raya(((x - .012, y + .026 + .004*(x < 0)), (x + .012, y + .026 + .004*(x > 0))), .0028)
    boton(0, -.032, .0115, .0020, A.BOCA, 1.3)
    m.pieza('CaraC', c + N*.060*k, 'Bellota', escala=.002)          # mareada
    for x, y in Q: raya(((x - .011, y - .011), (x + .011, y + .011)), .0034); raya(((x - .011, y + .011), (x + .011, y - .011)), .0034)
    raya(((-.018, -.028), (-.010, -.022), (-.002, -.029), (.007, -.022), (.018, -.029)))
A.bellota = bellota


_CUENTA = [0]
def bellota_chica(m, c, eje, k=1.0, arriba=Z, tono=0.0):
    """Munición y correo: sobrecitos de colores (y de vez en cuando una estampilla doblada)."""
    i = _CUENTA[0]; _CUENTA[0] += 1; ej = uni(eje); arr = arriba if abs(float(np.dot(uni(arriba), ej))) < .9 else X; S, N = marco(ej, arr)
    papel = [(PAPEL0, PAPEL1, PAPEL2), (rgb('#ffe3e8'), rgb('#f2bfc9'), rgb('#c98e9b')), (rgb('#e2efff'), rgb('#bcd3f2'), rgb('#8aa4c9')), (rgb('#fff6c8'), rgb('#efe09a'), rgb('#c2ac5c'))][i % 4]
    _sobre(m, c, S, N, ej, .024, .017, .004, papel=papel, lacre=i % 2 == 0, k=k)
A.bellota_chica = bellota_chica


_brazos_ardilla = A.brazos
def brazos(m):
    """Brazos de ardilla vestidos de ala: plumas largas que cuelgan del antebrazo y la mano, y cobertoras en el brazo."""
    _brazos_ardilla(m)
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = V(s*.118, .452, .018), V(s*.186, .360, .000), V(s*.170, .346, .126)
        m.en('Antebrazo' + l)
        for i in range(6):          # primarias y secundarias: de la muñeca al codo, cada vez más cortas
            t = 1 - i/5; p = mz(cod, mun, .15 + .80*t) + V(s*.022, -.008, -.012); d = uni(V(s*(.62 - .06*i), -1.0, -.42 + .10*t))
            m.mechon(p, d, .185 + .075*t, .056, .010, mz(A.R4, A.R3, t), mz(A.R2, A.R0, .25 + .2*t), arriba=uni(V(s, .3, 0)), dobla=V(0, -.10, .06), perfil=((0, .45), (.25, 1.0), (.8, .85), (1, .15)))
        for i in range(5):          # cobertoras, encima
            t = 1 - i/4; p = mz(cod, mun, .20 + .65*t) + V(s*.026, .002, -.004); d = uni(V(s*.55, -1.0, -.45))
            m.mechon(p, d, .095 + .025*t, .044, .010, A.R3, A.R1, arriba=uni(V(s, .4, 0)), dobla=V(0, -.06, 0), perfil=A.CORTO)
        m.en('Brazo' + l)
        for i in range(4): t = i/3; p = mz(hom, cod, .30 + .55*t) + V(s*.030, -.004, -.010); m.mechon(p, uni(V(s*.60, -1.0, -.40)), .100 + .030*t, .046, .010, A.R4, A.R2, arriba=uni(V(s, .3, 0)), perfil=A.CORTO)
A.brazos = brazos

# patas de ave: escamas grises y sin almohadillas rosadas
_parchar(A.piernas, [("ROSA, 'Pelo', n=8, h2=.006, arriba=Z, aplana=ap)", "G2, 'Pelo', n=8, h2=.006, arriba=Z, aplana=ap)"), ("ROSA, 'Pelo', n=6, h2=.004, arriba=Z)", "G2, 'Pelo', n=6, h2=.004, arriba=Z)")])


def nuez(m):
    """Saco de cartero de cuero, reventando de cartas. La tapa es una pieza: se abre cuando saca algo."""
    p = V(.176, .258, .026); m.pieza('Nuez', p, 'Cadera'); c = p + V(.040, -.066, .006); S, U, N = Z*-1, Y, X          # cuelga del costado derecho, mirando afuera
    m.caja(c, Z, Y, X, (.070, .056, .030), lambda u, q, x, n: mz(CUERO1, CUERO0, max(0, float(n[1]))*.6 + max(0, float(n[0]))*.3), b=.35)
    for j, (dz, dy, a) in enumerate(((-.034, .058, -12), (-.004, .066, 6), (.026, .060, 14), (.044, .052, -6))):          # cartas que asoman
        g = math.radians(a); u_ = uni(V(0, math.cos(g), math.sin(g))); m.caja(c + V(.006 - .010*(j % 2), dy, dz), uni(np.cross(u_, X)), u_, X, (.030, .028, .0025), lambda u, q, x, n, j=j: [PAPEL0, rgb('#ffe3e8'), rgb('#e2efff'), PAPEL1][j] if abs(n[0]) > .5 else PAPEL2, b=.15)
    for z in (-.026, .026): m.tubo([c + V(-.030, .040, z*1.6), p + V(-.004, .012, z*.7)], [.0045, .0045], CUERO2, n=4)
    for y in np.linspace(-.048, .046, 9):          # costuras de los costados
        for z in (-.068, .068): m.caja(c + V(.031, y, z), Y, Z, X, (.0055, .0012, .0012), A.HILO, b=.2)
    for z in np.linspace(-.060, .060, 11): m.caja(c + V(.031, -.054, z), Z, Y, X, (.0045, .0012, .0012), A.HILO, b=.2)
    for z in (-.064, .064): m.tubo([c + V(.006 + .010*math.cos(a), .058 + .010*math.sin(a), z) for a in np.linspace(0, TAU, 9)], [.0025]*9, A.N2, 'Nuez', n=4, tapas=(False, False))          # argollas
    t = c + V(.034, -.020, -.058); m.tubo([t + V(0, .012, 0), t], [.0012, .0012], A.HILO, n=3, jit=0); m.caja(t + V(.002, -.016, 0), Z, Y, X, (.010, .014, .0012), PAPEL1, b=.2); m.gema(t + V(.0035, -.006, 0), X, .0020, .001, A.NEGRO, 'Pelo', n=5)          # etiqueta
    h = c + V(.012, .056, 0); m.pieza('TapaNuez', h, 'Nuez')
    m.caja(h + V(.020, -.022, 0), Z, uni(V(-.55, 1, 0)), uni(V(1, .55, 0)), (.074, .034, .005), lambda u, q, x, n: mz(CUERO2, CUERO0, max(0, float(n[0]) + float(n[1]))*.5), b=.3)
    m.caja(h + V(.036, -.046, 0), Z, Y, X, (.010, .012, .004), A.N1, 'Nuez', b=.3); m.gema(h + V(.041, -.046, 0), X, .004, .003, A.N3, 'Nuez', n=6)          # hebilla
A.nuez = nuez


def construir(con_clips=True, solo=None):
    m = A.construir(False)
    m.nombre = 'Cuervo_cartero'
    if con_clips: clips_del_cuervo().animar(m, solo)
    return m


def clips_del_cuervo():
    """Los clips de la ardilla con los puntos de la cara del cuervo: la punta del pico queda más adelante y más abajo."""
    import ardilla_clips as K
    if getattr(K, 'es_cuervo', False): return K
    K.MASTICA = K.lugar('cabeza', (0, .552, .392), (4, 0, 0))          # la carta en el pico, no en la boca
    def parcha(fn, cambios):
        s = inspect.getsource(fn)
        for a, b in cambios: assert a in s, (fn.__name__, a); s = s.replace(a, b)
        exec(compile(s, K.__file__, 'exec'), K.__dict__)
    parcha(K.vuelo_mariquita, [("lugar('cabeza', (0, .668, .272)", "lugar('cabeza', (0, .646, .350)"), ("V(0, .66, .30)", "V(0, .64, .35)")])          # la polilla se para en la punta del pico
    parcha(K.p_mariquita, [("(0, .60, .34)", "(0, .58, .40)"), ("(0, .62, .36)", "(0, .60, .42)")])
    parcha(K.p_duerme, [("F(V(.022, .640, .275))", "F(V(.022, .628, .300))")])
    parcha(K.p_correr, [("bellota=lugar('cabeza', (0, .556 + .006*math.sin(TAU*u), .322)", "bellota=lugar('cabeza', (0, .552 + .006*math.sin(TAU*u), .392)")])
    parcha(K.p_rafaga, [("V(0, .575, .40)", "V(0, .560, .46)"), ("V(0, .575, .42)", "V(0, .560, .48)")])
    K.CLIPS = [(n, T, K.__dict__[f.__name__]) for n, T, f in K.CLIPS]
    K.CLIPS_JUEGO = [(n, T, K.__dict__[f.__name__]) for n, T, f in K.CLIPS_JUEGO]
    K.es_cuervo = True; return K


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cuervo/Cuervo_cartero.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    os.makedirs(os.path.dirname(os.path.abspath(sal)), exist_ok=True)
    m = construir(True, solo); m.escribir(sal); print(sal)
