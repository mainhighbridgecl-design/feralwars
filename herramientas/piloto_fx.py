"""Efectos del Halcón Piloto: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).
Lo que es humo de verdad (estelas, bengalas, polvo) son partículas del video; aquí van las cosas que se dibujan: plumas, aros, palabras y dibujos en el aire."""
import math
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from aereo import *
from marcial import pulso, sube, k1, lim, mat, X, Y, Z, TAU, LADO
from shinobi_fx import une, bocanada, chispa, aro, dice, junta, notas, zetas, corazones, tajo

BLANCO, NEGRO = rgb('#fffaf0'), rgb('#131a2b')
PALABRAS = dict(FxBum=('BUM!', .22, 'FxNaranja', 5), FxPum=('PUM!', .17, 'FxSol', 6), FxPaf=('PAF!', .16, 'FxNaranja', -7), FxCrac=('CRAC!', .16, 'FxRojo', 5), FxToc=('TOC!', .15, 'FxSol', -5), FxFiu=('FIUU!', .13, 'FxCielo', 8), FxAu=('AY!', .14, 'FxRosa', 6), FxEpa=('?', .20, 'FxSol', 0), FxAlerta=('!', .24, 'FxRojo', 4), FxAlerta2=('!!', .20, 'FxRojo', -4))
NPLUMA, NPLUMON = 12, 10
def TRAZOS_():
    from comando_fx import TRAZOS_ as T; q = T(); q.update({'B': [[(.10, 0), (.10, 1.0), (.60, 1.0), (.82, .84), (.76, .62), (.50, .52), (.10, .52)], [(.50, .52), (.86, .42), (.92, .20), (.66, 0), (.10, 0)]]}); return q

def piezas(m):
    from shinobi import palabra, plana, grumo, nubecita; import piloto as PI; TRAZOS_(); R = 'Halcon'
    F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda c, n, u=0, v=0: mz(a, b, min(1, max(0, .5 + .5*float(n[1])))))
    for i in range(7):
        F(f'FxEstrella{i}')
        for mat_, k, z in (('FxNaranja' if i % 2 else 'FxRojo', 1.0, 0), ('FxSol', .72, .010), ('Brillo', .42, .018)): plana(m, [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/16, (.17 if j % 4 == 0 else .115) if j % 2 == 0 else .048) for j in range(16))], .012 + z*1.6, mat_)
    for i in range(4):          # medialunas de aire que deja un ala (celestes) o una garra (naranjas)
        F(f'FxTajo{i}')
        for mat_, w, h, r0 in ((('FxCielo', 'FxNaranja')[i % 2], .20, .004, 1.0), (('FxAgua', 'FxSol')[i % 2], .115, .008, 1.012), ('Brillo', .040, .012, 1.020)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); o = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([o*(r0 + .012), o*(r0 - f*.35) + Y*h, o*(r0 - f), o*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mat_, jit=0)
    for k in range(4):          # cintas: 0 y 1 el aire de las puntas de las alas, 2 y 3 las garras y el pico
        for i in range(NCINTA): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('Brillo' if i < 3 else 'FxCielo') if k < 2 else ('FxRojo' if i > 6 else ('FxNaranja' if i > 1 else 'FxSol')), jit=0)
    for i in range(3): F(f'FxOnda{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .004), (.955, .022), (.86, .006), (.86, .002), (1.0, .002))], BLANCO, ('FxCielo', 'FxNaranja', 'FxSol')[i], (False, False), jit=0)
    for i in range(6): F(f'FxAnillo{i}'); aro_(m, V(0, 0, 0), Z, 1.0, .045 if i < 4 else .070, BLANCO, ('FxSol', 'FxNaranja', 'FxCielo', 'Brillo', 'FxCielo', 'Brillo')[i], n=30, n2=5)
    # el cono de vapor de la barrera del sonido: pétalos de aire abiertos hacia atrás (la punta mira a +z)
    for j in range(2):
        F(f'FxCono{j}')
        for i in range(26):
            a = TAU*i/26 + j*.12; L = 1.0 if i % 2 else .72; r0, r1 = .10, .62 + .10*(i % 3 == 0); q = lambda u, da, h=0.0: (lambda rr: V(math.cos(a + da)*(rr + h), math.sin(a + da)*(rr + h), .15 - L*u))(r0 + (r1 - r0)*u**.72); w = .085 if j == 0 else .040; m.loft([np.array([q(u, -w*k), q(u, 0, .014), q(u, w*k), q(u, 0, -.004)]) for u, k in ((0, .25), (.25, .85), (.6, 1.0), (.85, .6), (1.0, .05))], BLANCO, ('FxCielo', 'Brillo')[j], jit=0)
    # sus plumas como dardos (vuelan hacia +z) y los plumones que se le caen
    for i in range(NPLUMA):
        F(f'FxPluma{i}'); PI.pluma(m, (0, 0, -.13), Z, Y, X, .27, .032, lambda u, lomo, filo: PI.N1 if u > .74 else (PI.W0 if u > .62 else mz(PI.A2, PI.A0, u)), PI.PRIM, t=.008, asim=.7); m.tubo([V(0, .004, -.17), V(0, .006, .08)], [.0046, .0024], PI.C0, 'Pluma', n=5); m.loft([biselada(V(0, .004, z), X, Y, w, .003, .3) for z, w in ((-.17, .004), (-.24, .012), (-.40, .001))], BLANCO, 'FxCielo', jit=0)
    for i in range(NPLUMON): F(f'FxPlumon{i}'); PI.pluma(m, (0, 0, -.055), Z, Y, X, .115, .026, (lambda u, lomo, filo: PI.C0 if u < .7 else PI.C1) if i % 2 else (lambda u, lomo, filo: mz(PI.A2, PI.A0, u)), PI.CORTA, t=.006, comba=.30); m.tubo([V(0, .002, -.085), V(0, .004, .01)], [.0032, .0016], PI.C1, 'Pluma', n=4)
    # el viento: rulos de aire que avanzan hacia +z
    for i in range(6):
        F(f'FxViento{i}'); S = -1 if i % 2 else 1; P = [V(S*.02*math.sin(u*5), .05*math.sin(u*3.2), -.55 + .75*u) for u in np.linspace(0, 1, 9)] + [V(S*.02, .05*math.sin(3.2), .20) + V(0, .085*(1 - math.cos(g))*(1 - g/9), .10*math.sin(g)*(1 - g/11)) for g in np.linspace(.5, 5.2, 11)]; n = len(P); m.tubo(P, [.003 + .017*math.sin(math.pi*min(1, (k + .4)/(n - .2)))**.7 for k in range(n)], BLANCO, ('FxCielo', 'Brillo', 'FxAgua')[i % 3], n=5, jit=0, arriba=X)
    # bengalas
    for i in range(4): F(f'FxBengala{i}'); m.gema(V(0, 0, 0), Z, .034, .034, BLANCO, 'Brillo', n=8); [plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/12, .125 if j % 2 == 0 else .036) for j in range(12))], .020, mt) for mt in (('FxNaranja', 'FxRojo')[i % 2],)]
    # la mira que se cierra sobre el blanco y el círculo del suelo
    F('FxMira')
    for r, g, mt in ((.30, .014, 'FxRojo'), (.20, .009, 'FxNaranja')): aro_(m, V(0, 0, 0), Z, r, g, BLANCO, mt, n=34, n2=4, arriba=Y)
    for k in range(4): a = TAU*k/4; o, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0); m.loft([np.array([o*r + t*w, o*r + Z*.012, o*r - t*w, o*r - Z*.012]) for r, w in ((.40, .003), (.31, .026), (.14, .003))], BLANCO, 'FxRojo', jit=0)
    F('FxMarca')
    for r, g in ((1.0, .030), (.70, .014)): aro_(m, V(0, .006, 0), Y, r*.42, g*.42, BLANCO, 'FxRojo', n=34, n2=4, arriba=Z)
    al = [(0, .30), (.05, .12), (.30, .02), (.40, -.10), (.22, -.05), (.07, -.07), (.10, -.26), (0, -.20)]; al = al + [(-x, y) for x, y in al[-2:0:-1]]; m.loft([np.array([V(x*.95, h, y*.95) for x, y in al[::-1]]) for h in (.004, .012)], BLANCO, 'FxRojo', (False, True), jit=0)          # la silueta de un halcón, como sombra que se acerca
    # el sol a sus espaldas
    F('FxSolazo')
    for k, mt, z in ((1.0, 'FxNaranja', -.02), (.86, 'FxSol', 0), (.62, 'Brillo', .012)): plana(m, [V(math.cos(a)*r*k, math.sin(a)*r*k, z) for a, r in ((TAU*j/48, (.98 if j % 4 == 0 else .78) if j % 2 == 0 else .60) for j in range(48))], .02, mt)
    # la escuadrilla de aire: siluetas de halcón que vuelan con él
    for i in range(4):
        F(f'FxEscolta{i}'); mt = 'FxCielo' if i < 2 else 'FxAgua'; m.loft([ovalo((0, 0, z), X, Y, w, h, h*.8, n=8) for z, w, h in ((.30, .004, .004), (.24, .040, .034), (.12, .075, .062), (-.02, .085, .060), (-.18, .046, .034), (-.42, .030, .008))], BLANCO, mt, jit=0)
        for s in (1, -1): m.loft([np.array([V(s*x, y, z0), V(s*x, y + .012, (z0 + z1)/2), V(s*x, y, z1), V(s*x, y - .008, (z0 + z1)/2)][::s]) for x, y, z0, z1 in ((.05, .01, .16, -.08), (.24, .05, .26, -.03), (.42, .04, .14, -.06), (.62, .00, -.10, -.18), (.74, -.02, -.28, -.29))], BLANCO, mt, jit=0)
    for n, (tx, alt, mt, gi) in PALABRAS.items(): F(n); palabra(m, V(0, 0, 0), tx, alt, mt, BLANCO, sombra=NEGRO, gira=gi, crece=.06)
    for i in range(4): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.062, y*.062, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(3):
        F(f'FxNota{i}'); mt = ('FxSol', 'FxVerde', 'FxAgua')[i]; m.gema(V(-.018, -.040, 0), Z, .026, .014, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.006, -.036, 0), V(.006, .050, 0), V(.034, .030, 0), V(.040, .008, 0)], [.0065, .0065, .008, .002], BLANCO, mt, n=5, jit=0)
        F(f'FxZzz{i}'); k = .035 + .010*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0095]*4, BLANCO, 'FxAgua', n=5, arriba=Z, jit=0)
        F(f'FxDestello{i}'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, 0) for a, r in ((TAU*j/8, .070 if j % 2 == 0 else .012) for j in range(8))], .010, 'Brillo'); plana(m, [V(math.cos(a)*r, math.sin(a)*r, -.004) for a, r in ((TAU*(j + 1)/8, .040 if j % 2 == 0 else .010) for j in range(8))], .008, 'FxCielo')
        # avioncitos de papel que dan vueltas cuando queda mareado
        F(f'FxPapel{i}'); co = (PI.W0, PI.O0, PI.A0)[i]
        for s in (1, -1): m.loft([np.array([V(s*.002, .004, z), V(s*w, .012, z - .010), V(s*w, .008, z - .010), V(s*.002, -.002 - .30*w, z)][::-s]) for z, w in ((.075, .002), (-.055, .050))], lambda u, k, c, n, co=co: co if n[1] > 0 else mz(co, PI.W2, .5), 'Tela', jit=0)
    F('FxNube'); [grumo(m, V(x, y, 0), r, lil(rgb('#4d5a78'), rgb('#a9b6d0')), 'Humo', 50 + i, n=8) for i, (x, y, r) in enumerate(((0, 0, .085), (.085, -.012, .062), (-.085, -.010, .064), (.040, .040, .055)))]
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r, r, n=7) for y, r in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    # sobre la cara
    EC, cara_, HC = PI.EC, PI.cara_, PI.HC
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l] + V(s*.012, -.066, .046); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.8, n=9) for y, r in ((-.024, .004), (-.018, .014), (-.005, .018), (.011, .011), (.028, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .015), Z, .0045, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*80, 30, .035); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.8, n=9) for y, r in ((-.030, .005), (-.022, .017), (-.006, .021), (.014, .012), (.034, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .017), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = cara_(s*46, -26, .030); n = uni(c - HC); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.032*k + w*math.sin(a)*.018*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.010, 1), (.003, .92), (.005, .05))], BLANCO, 'FxRosa', jit=0)
    c = PI.CC + V(-.150, .165, .130); n = uni(V(-.55, .6, .75)); t, w = marco(n); F('FxVena', c, 'Cabeza')
    for a in range(4): r = lambda x, y, a=a: c + n*.02 + t*(x*math.cos(a*TAU/4) - y*math.sin(a*TAU/4)) + w*(x*math.sin(a*TAU/4) + y*math.cos(a*TAU/4)); m.tubo([r(.012, .046), r(.014, .016), r(.044, .012)], [.0050, .0078, .0050], BLANCO, 'FxRojo', n=5, jit=0)

# ------------------------------------------------------------------------------ funciones
from comando_fx import golpe, palabra_, zarpazo, lagrimas, sudor, rubor, vena, nube_triste
def bocanada(*a, **k): return {}          # el humo y el polvo son solo partículas: hechos con piezas parecen bolitas de plumavit
def suelo(i, t, t0, x, z, r=.9, dur=.42): return aro(i, t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def aire(i, t, t0, p, g=(0, 0, 0), r=(.1, 1.0), dur=.40): return aro(i, t, t0, p, r, dur, g, que='FxAnillo')
def cono(t, t0, p, g, s=1.0, dur=.34):
    """El cono de vapor: nace en el hocico, se abre y se queda atrás."""
    o = {}
    for j in range(2):
        u = (t - t0 - .02*j)/dur
        if 0 <= u < 1: q = 1 - (1 - u)**2.2; k = s*(.30 + 1.0*q); f = (1 - u)**.7; o[f'FxCono{j}'] = dict(p=np.asarray(p, float), g=mat(g) @ rz(j*.4 + u*1.2), s=(k, k, k*max(.05, f)*(1 - .3*j)))
    return o
def mareo(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.21, n=3, s=1.0, vel=.95, echado=False):
    """Avioncitos de papel que dan vueltas alrededor de la cabeza."""
    o = {}; k = s*pulso(t, t0, t0 + .2, t1 - .2, t1)
    if k < .02: return o
    if echado: p, r = (0, 1.12, .30*float(echado)), .18
    for i in range(n):
        a = TAU*(t*vel + i/n); h = .025*math.sin(t*9 + i*2)
        o[f'FxPapel{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, math.cos(a)*r, h), en=en, gira=False, g=rz(-a) @ rz(-math.pi/2) @ giro(-90, 0, 0) @ rz(.5), s=k) if echado else dict(p=np.asarray(p, float) + V(math.sin(a)*r, h, math.cos(a)*r), en=en, g=(4*math.sin(t*7 + i), math.degrees(a) + 90, 24), s=k)
    return o
def dardo(i, t, t0, t1, a, b, comba=(0, 0, 0), s=1.0, clava=0.0, gira=9.0):
    """Una pluma que sale de a en t0 y llega a b en t1 (a, b en el mundo). clava = cuántos segundos queda ahí."""
    if not t0 <= t <= t1 + clava: return {}
    u = min(1.0, (t - t0)/(t1 - t0)); f = lambda v: np.asarray(a, float)*(1 - v) + np.asarray(b, float)*v + np.asarray(comba, float)*4*v*(1 - v); p = f(u); d = uni(f(min(1, u + .02)) - f(min(1, u + .02) - .04)); x = np.cross(Y, d); x = uni(x) if np.linalg.norm(x) > .05 else X; R = np.column_stack([x, np.cross(d, x), d]) @ rz(gira*u*(1 - .0))
    if u >= 1: R = R @ rx(math.radians(9*math.exp(-9*(t - t1))*math.sin((t - t1)*60)))
    return {f'FxPluma{i}': dict(p=p, g=R, s=s*min(1, (t - t0)/.03 + .4)*(1 if u < 1 else min(1, (t1 + clava - t)/.12)))}
def plumones(t, t0, c, n=(0, 6), r=.35, dur=1.6, s=1.0, alza=.20, dirige=(0, 0, 0)):
    """Plumas chicas que saltan y bajan meciéndose."""
    o = {}
    for j, i in enumerate(range(*n)):
        u = (t - t0 - .02*j)/(dur*(.8 + .4*((i*.618) % 1)))
        if not 0 <= u < 1: continue
        a = j*2.39996 + i; q = 1 - (1 - u)**3.2; p = np.asarray(c, float) + V(math.cos(a), .35*math.sin(a*1.7) + .3, math.sin(a))*r*q + np.asarray(dirige, float)*q + Y*(alza*q - 1.05*max(0, u - .18)**1.35) + V(math.sin(u*11 + i), 0, math.cos(u*9 + i))*.05*u; p[1] = max(.012, p[1]); quieto = p[1] <= .0125
        o[f'FxPlumon{i}'] = dict(p=p, g=(0 if quieto else 28*math.sin(u*11 + i), math.degrees(a) + 60*math.sin(u*5 + i), 0 if quieto else 38*math.sin(u*9 + i*2)), s=s*min(1, u/.05)*(1 - u**8))
    return o
def rafaga(t, t0, t1, a, b, s=1.0, ancho=.42, alto=.30, vel=2.4):
    """Rulos de viento que van de a hacia b."""
    o = {}; a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); x = uni(np.cross(Y, d)); R = np.column_stack([x, np.cross(d, x), d])
    for i in range(6):
        f = ((t - t0)*vel + i*.381) % 1.0; k = math.floor((t - t0)*vel + i*.381); n0 = t0 + (k - i*.381)/vel
        if n0 < t0 - .02 or n0 > t1: continue
        w = ((i*.618 + k*.37) % 1) - .5; h = ((i*.414 + k*.73) % 1) - .5; o[f'FxViento{i}'] = dict(p=a*(1 - f) + b*f + x*w*2*ancho + Y*h*2*alto, g=R @ rz(w*3), s=s*math.sin(math.pi*min(1, f*1.04))**.6*(1.0 + .3*w))
    return o
def pluma_cae(i, t, t0, t1, a, b):
    """UNA pluma: baja planchada, meciéndose, hasta el piso (para el drama)."""
    if t < t0: return {}
    u = min(1.0, (t - t0)/(t1 - t0)); w = 1 - u**6; p = np.asarray(a, float)*(1 - u) + np.asarray(b, float)*u + V(.16*math.sin(u*TAU*2.2), 0, .05*math.cos(u*TAU*2.2))*w*min(1, u*5); p[1] = max(.014, p[1]); return {f'FxPlumon{i}': dict(p=p, g=(12*w*math.sin(u*TAU*2.2 + 1), 70 + 30*u, 34*w*math.cos(u*TAU*2.2)), s=1.7)}
