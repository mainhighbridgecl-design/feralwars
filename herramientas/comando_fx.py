"""Efectos del Lince Comando: piezas(m) las modela y cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...).
Van todas en el .glb del lince, también las que le pasan al rival (los pollitos que le dan vueltas en la cabeza)."""
import math
import numpy as np
from prismas import *
from escultura import *
from raton_ladron import bola, aro as aro_, disco
from marcial import *
from shinobi_fx import une, bocanada, chispa, aro, dice, junta, notas, zetas, corazones, tajo

BLANCO, NEGRO = rgb('#fffaf0'), rgb('#1c161a'); P0, P1, P2 = rgb('#fff0a0'), rgb('#ffcf3a'), rgb('#ff8a2a')
PALABRAS = dict(FxPum=('PUM!', .17, 'FxSol', 6), FxPaf=('PAF!', .16, 'FxNaranja', -7), FxCrac=('CRAC!', .16, 'FxRojo', 5), FxToc=('TOC!', .15, 'FxSol', -5), FxAu=('AU!', .14, 'FxRosa', 6), FxEpa=('?', .20, 'FxSol', 0), FxAlerta=('!', .24, 'FxRojo', 4), FxAlerta2=('!!', .20, 'FxRojo', -4))
def TRAZOS_():
    from shinobi import TRAZOS
    TRAZOS.update({'K': [[(.10, 0), (.10, 1.0)], [(.88, 1.0), (.14, .46), (.90, 0)]], 'I': [[(.5, 0), (.5, 1.0)]], 'E': [[(.88, 1.0), (.10, 1.0), (.10, 0), (.88, 0)], [(.10, .52), (.70, .52)]], 'Y': [[(.02, 1.0), (.5, .48), (.98, 1.0)], [(.5, .48), (.5, 0)]], 'L': [[(.12, 1.0), (.12, 0), (.88, 0)]], 'S': [[(.88, .84), (.60, 1.0), (.26, .96), (.10, .74), (.32, .54), (.70, .46), (.90, .24), (.66, .02), (.30, 0), (.08, .16)]]}); return TRAZOS

def piezas(m):
    from shinobi import palabra, plana, grumo, nubecita; TRAZOS_(); R = 'Lince'
    F = lambda n, p=(0, 0, 0), pa=R: m.pieza(n, p, pa, .002); lil = lambda a, b: (lambda c, n, u=0, v=0: mz(a, b, min(1, max(0, .5 + .5*float(n[1])))))
    HUM = lil(rgb('#a88f6a'), rgb('#fff2da'))
    for i in range(16): F(f'FxHumo{i}'); nubecita(m, .10, HUM, i, 4)
    for i in range(7):
        F(f'FxEstrella{i}')
        for mat_, k, z in (('FxNaranja' if i % 2 else 'FxRojo', 1.0, 0), ('FxSol', .72, .010), ('Brillo', .42, .018)): plana(m, [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/16, (.17 if j % 4 == 0 else .115) if j % 2 == 0 else .048) for j in range(16))], .012 + z*1.6, mat_)
    for i in range(4):          # medialunas de las patadas
        F(f'FxTajo{i}')
        for mat_, w, h, r0 in ((('FxNaranja', 'FxRojo')[i % 2], .20, .004, 1.0), ('FxSol', .115, .008, 1.012), ('Brillo', .040, .012, 1.020)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); o = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([o*(r0 + .012), o*(r0 - f*.35) + Y*h, o*(r0 - f), o*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mat_, jit=0)
    for k in range(2):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxRojo' if i > 5 else ('FxNaranja' if i > 1 else 'FxSol')), jit=0)
    for i in range(3): F(f'FxOnda{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .004), (.955, .022), (.86, .006), (.86, .002), (1.0, .002))], BLANCO, ('FxSol', 'FxNaranja', 'FxRojo')[i], (False, False), jit=0)
    for i in range(4): F(f'FxAnillo{i}'); aro_(m, V(0, 0, 0), Z, 1.0, .045, BLANCO, ('FxSol', 'FxRojo')[i % 2], n=30, n2=5)
    # el zarpazo: tres tajos en punta (gato al fin)
    for i in range(3):
        F(f'FxZarpa{i}')
        for mat_, w, z in (('FxRojo', 1.0, 0), ('FxNaranja', .62, .012), ('Brillo', .30, .022)):
            P = [(-.02, .5), (.030, .22), (.040, -.05), (.020, -.32), (-.030, -.5), (-.012, -.30), (-.002, -.05), (-.010, .22)]; plana(m, [V(x*w, y*(.72 + .28*w), 0) for x, y in P], .006 + z, mat_)
    F('FxMarca')          # el círculo rojo del suelo: una mira con cuatro garras
    for r, g in ((1.0, .030), (.70, .014)): aro_(m, V(0, .006, 0), Y, r*.42, g*.42, BLANCO, 'FxRojo', n=34, n2=4, arriba=Z)
    for k in range(4):
        a = TAU*k/4; o, t = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); m.loft([np.array([o*r + t*w + Y*.004, o*r + Y*.012, o*r - t*w + Y*.004]) for r, w in ((.445, .002), (.40, .020), (.16, .003))], BLANCO, 'FxRojo', jit=0)
    disco(m, V(0, .006, 0), Y, .040, .006, BLANCO, 'FxRojo', n=14)
    for n, (tx, al, mt, gi) in PALABRAS.items(): F(n); palabra(m, V(0, 0, 0), tx, al, mt, BLANCO, gira=gi, crece=.06)
    for i in range(4): F(f'FxCorazon{i}'); H = [(0, -.95), (.62, -.32), (.98, .22), (.84, .70), (.46, .84), (.12, .64), (0, .42), (-.12, .64), (-.46, .84), (-.84, .70), (-.98, .22), (-.62, -.32)]; plana(m, [V(x*.062, y*.062, 0) for x, y in H], .026, ('FxRojo', 'FxRosa')[i % 2]); m.gema(V(-.030, .030, .020), Z, .010, .006, BLANCO, 'Brillo', n=6)
    for i in range(3):
        F(f'FxNota{i}'); mt = ('FxSol', 'FxVerde', 'FxAgua')[i]; m.gema(V(-.018, -.040, 0), Z, .026, .014, BLANCO, mt, n=9, aplana=.75); m.tubo([V(.006, -.036, 0), V(.006, .050, 0), V(.034, .030, 0), V(.040, .008, 0)], [.0065, .0065, .008, .002], BLANCO, mt, n=5, jit=0)
        F(f'FxZzz{i}'); k = .035 + .010*i; m.tubo([V(-k, k, 0), V(k, k, 0), V(-k, -k, 0), V(k, -k, 0)], [.0095]*4, BLANCO, 'FxAgua', n=5, arriba=Z, jit=0)
    for i in range(3):          # los pollitos del mareo
        F(f'FxPio{i}'); bola(m, (0, 0, 0), .040, P1, 'Tela', n=10); bola(m, (0, .040, .012), .031, P0, 'Tela', n=10); m.gema(V(0, .036, .046), Z, .010, .016, P2, 'Tela', n=5); [m.gema(V(s*.016, .048, .036), V(s*.4, .1, 1), .0062, .004, NEGRO, 'Tinta', n=6) for s in (1, -1)]; [m.mechon(V(s*.034, .004, -.004), (s*.9, .35, -.5), .040, .015, .004, P1, P0, arriba=Y, mat='Tela') for s in (1, -1)]; m.mechon(V(0, .068, .006), (0, 1, .1), .018, .006, .003, P1, P0, arriba=Z, mat='Tela')
    F('FxNube'); [grumo(m, V(x, y, 0), r, lil(rgb('#4d5a78'), rgb('#a9b6d0')), 'Humo', 50 + i, n=8) for i, (x, y, r) in enumerate(((0, 0, .085), (.085, -.012, .062), (-.085, -.010, .064), (.040, .040, .055)))]
    for i in range(6): F(f'FxGota{i}'); m.loft([ovalo((0, y, 0), X, Z, r, r, n=7) for y, r in ((-.016, .003), (-.010, .008), (0, .0085), (.012, .004), (.020, .0006))], BLANCO, 'FxAgua', jit=0)
    # sobre la cara: lagrimones, sudor, vena, rubor y el resoplido
    from comando import EC, grande, cara_, HC
    for l, s in (('D', 1), ('I', -1)):
        c = grande(EC[l] + V(s*.028, -.070, .052)); F('FxLagrima' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.8, n=9) for y, r in ((-.026, .004), (-.020, .015), (-.006, .0195), (.012, .012), (.030, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006, -.004, .016), Z, .0045, .003, BLANCO, 'Brillo', n=6)
        c = grande(cara_(s*58, 26, .012)); F('FxSudor' + l, c, 'Cabeza'); m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.8, n=9) for y, r in ((-.030, .005), (-.022, .017), (-.006, .021), (.014, .012), (.034, .0010))], BLANCO, 'FxAgua', jit=0); m.gema(c + V(-.006*s, -.004, .017), Z, .005, .003, BLANCO, 'Brillo', n=6)
        c = grande(cara_(s*34, -14, .004)); n = uni(c - grande(HC)); F('FxRubor' + l, c, 'Cabeza'); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.036*k + w*math.sin(a)*.021*k for a in (TAU*j/12 for j in range(12))]) for h, k in ((-.004, 1), (.004, .92), (.006, .05))], BLANCO, 'FxRosa', jit=0)
        c = grande(cara_(s*12, -10, .03)); F('FxBufa' + l, c, 'Cabeza'); grumo(m, c, .026, HUM, 'Humo', 90 + s, n=7)
    c = grande(cara_(-44, 40, .020)); n = uni(c - grande(HC)); t, w = marco(n); F('FxVena', c, 'Cabeza')
    for a in range(4): r = lambda x, y, a=a: c + t*(x*math.cos(a*TAU/4) - y*math.sin(a*TAU/4)) + w*(x*math.sin(a*TAU/4) + y*math.cos(a*TAU/4)); m.tubo([r(.012, .046), r(.014, .016), r(.044, .012)], [.0050, .0078, .0050], BLANCO, 'FxRojo', n=5, jit=0)

# ------------------------------------------------------------------------------ funciones
def golpe(i, t, t0, p, s=1.0, en=None, gy=-50):
    """El estallido del contacto: estrella y un aro que se abre, mirando a la cámara."""
    u = (t - t0 + 1e-6)/.17; o = {}
    if 0 <= u < 1: d = dict(p=p, g=(0, gy, 40*i + 60*u), s=s*1.55*(min(1, (u + .30)/.4)*(1 - u**2.4))); d.update(dict(en=en, gira=False) if en else {}); o[f'FxEstrella{i % 7}'] = d
    u = (t - t0 + 1e-6)/.20
    if 0 <= u < 1: q = 1 - (1 - u)**2.4; k = s*(.05 + .17*q); f = max(.02, (1 - u)**.8); d = dict(p=p, g=(0, gy, 0), s=(k, k, k*f)); d.update(dict(en=en, gira=False) if en else {}); o[f'FxAnillo{i % 4}'] = d
    return o
def suelo(i, t, t0, x, z, r=.9, dur=.42): return aro(i, t, t0, (x, .012, z), (.10, r), dur, que='FxOnda')
def palabra_(n, t, t0, p, s=1.0, dura=.55, gy=-50, tiembla=.004): return dice(n, t, t0, t0 + dura, p, s, tiembla=tiembla*math.exp(-6*max(0, t - t0)), sube_=.10, gy=gy)
def zarpazo(t, t0, p, g=(0, 0, 0), s=1.0, dur=.34, sep=.115):
    """Tres rasguños de luz que bajan uno tras otro."""
    o = {}; R = mat(g)
    for i in range(3):
        u = (t - t0 - i*.012)/dur
        if 0 <= u < 1: b = min(1, (u + .08)/.22); f = 1 - max(0, (u - .35)/.65)**1.5; o[f'FxZarpa{i}'] = dict(p=np.asarray(p, float) + R @ V((i - 1)*sep*s, (.5 - .5*b)*s, .02*i), g=R @ rz(math.radians(-10)), s=(s*f*1.5, s*b*(1.0 - .12*abs(i - 1)), s))
    return o
def mareo(t, t0, t1, en='o:Cabeza', p=(0, 1.36, 0), r=.20, n=3, s=.9, vel=1.15, echado=False):
    """Pollitos que dan vueltas alrededor de la cabeza."""
    o = {}; k = s*pulso(t, t0, t0 + .2, t1 - .2, t1)
    if k < .02: return o
    if echado: p, r = (0, 1.12, .30*float(echado)), .17
    for i in range(n): a = TAU*(t*vel + i/n); o[f'FxPio{i}'] = dict(p=np.asarray(p, float) + V(math.sin(a)*r, math.cos(a)*r, .025*math.sin(t*13 + i*2)), en=en, gira=False, g=(0, math.degrees(a)*-1, 10*math.sin(t*16 + i)), s=k) if echado else dict(p=np.asarray(p, float) + V(math.sin(a)*r, .025*math.sin(t*13 + i*2), math.cos(a)*r), en=en, g=(0, math.degrees(a) + 90, 10*math.sin(t*16 + i)), s=k)
    return o
def lagrimas(t, t0, t1, f=1.0, vel=1.1):
    o = {}
    for l, g, d in (('D', 1, 0.0), ('I', -1, .5)):
        if t0 <= t <= t1: v = ((t - t0)*vel + d) % 1.0; o['FxLagrima' + l] = dict(d=(g*.030*v, -.01 - .30*max(0, v - .30)**1.5*1.4, .010*math.sin(v*3) - .03*max(0, v - .6)), s=f*1.25*min(1, v/.3)*(1 if v < .92 else max(0, (1 - v)/.08)))
    return o
def sudor(t, t0, t1, l='D', s=1.1): return {} if not t0 < t < t1 else {'FxSudor' + l: dict(d=(0, -.10*sube(t, t0 + .25, t1), 0), s=s*pulso(t, t0, t0 + .14, t1 - .12, t1))}
def rubor(t, t0, t1, s=1.1): k = s*pulso(t, t0, t0 + .25, t1 - .25, t1); return {} if k < .02 else {'FxRuborD': dict(s=k), 'FxRuborI': dict(s=k)}
def vena(t, t0, t1, s=1.1): return {} if not t0 < t < t1 else {'FxVena': dict(s=s*pulso(t, t0, t0 + .10, t1 - .12, t1)*(1 + .14*math.sin(t*22)))}
def bufa(t, t0, n=1, cada=.5):
    """Resoplido por la nariz."""
    o = {}
    for l, g in LADO:
        for i in range(n):
            u = (t - t0 - i*cada)/.42
            if 0 <= u < 1: o['FxBufa' + l] = dict(d=(g*.16*u**.6, -.05*u, .10*u**.6), g=(u*90, 0, 0), s=1.5*min(1, u/.2)*(1 - u)**.7*(1 + u))
    return o
def corazones_(t, t0, c=(0, 1.5, .1), dur=1.3, n=4, r=.28): return corazones(t, t0, dur, c, n, r)
def nube_triste(t, t0, t1, p=(0, 1.86, .02)):
    k = pulso(t, t0, t0 + .3, t1 - .3, t1); o = {}
    if k < .02: return o
    o['FxNube'] = dict(p=np.asarray(p, float) + Y*.012*math.sin(t*3), g=(0, -30, 3*math.sin(t*2)), s=1.25*k)
    for i in range(6): v = (t*1.9 + i*.37) % 1.0; o[f'FxGota{i}'] = dict(p=np.asarray(p, float) + V(.045*(i - 2.5), -.06 - .30*v, .03*math.sin(i*2)), s=k*1.1*min(1, (1 - v)/.1))
    return o
def arco(i, t, t0, p, g, r=.6, dur=.17, barre=80, s=1): return tajo(i, t, t0, p, g, r, dur, barre, s)
def pelea(t, t0, t1, c, r=.46):
    """La nube de las peleas de dibujos: una bola de polvo que se sacude y suelta estrellas."""
    k = pulso(t, t0, t0 + .12, t1 - .10, t1 + .02); o = {}
    if k < .02: return o
    for i in range(16):
        e = 1 - 2*(i + .5)/16; h = math.sqrt(1 - e*e); a = i*2.39996 + t*3.1; w = .80 + .24*math.sin(t*23 + i*1.9); p = np.asarray(c, float) + V(h*math.cos(a), e*.72, h*math.sin(a))*r*w; q = k*(2.0 + .45*math.sin(t*19 + i*2.7)); p[1] = max(p[1], .07*q); o[f'FxHumo{i}'] = dict(p=p, g=(t*200 + i*40, i*31, t*120*(1 if i % 2 else -1)), s=q)
    for i in range(7): v = (t*2.6 + i*.29) % 1.0; a = i*2.1 + math.floor(t*2.6 + i*.29)*1.3; o[f'FxEstrella{i}'] = dict(p=np.asarray(c, float) + V(math.cos(a), .75*math.sin(a*1.7) + .3, math.sin(a))*r*(.9 + .9*v), g=(0, -50, t*300), s=k*.95*math.sin(math.pi*v)**.6)
    return o
