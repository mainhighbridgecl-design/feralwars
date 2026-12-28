"""Los 16 ataques del Escorpión pistolero y su rabieta (motor: pistolero_actor.py; gracias y ayudas: pistolero_clips.py).

El rival está a D = 1,75 de él, sobre el eje z. GOLPES dice en qué segundo pega cada cosa (en múltiplos de 1/30, porque se hornea a 30 por segundo): de ahí
leen la animación, los muñecos del video, el sacudón de la cámara y el sonido. Todo avisa en rojo en el suelo antes de pegar. El único que sujeta es El lazo:
un segundo de aturdido y se suelta solo.

Todo sale de lo que él lleva o de lo que él es: el revólver de seis balas, la cola (que es la séptima), el lazo, la dinamita, las espuelas, el reloj, el poncho,
Rulo, y del desierto: el sol, los espejismos, los cactus, los remolinos y el ají.
"""
import math, os, pickle, tempfile
import numpy as np
from pistolero_clips import *
import pistolero_clips as PC
D = 1.75; B0_ = V(0, .62, D)          # dónde está el rival y a qué altura se le apunta
GOLPES = dict(Tiro_rapido=[.80, .90, 1.0, 1.10, 1.20, 1.30, 2.0], Culatazo=[.60, 1.10, 1.70], El_lazo=[1.40, 1.80], Baila=[.80, 1.10, 1.40, 1.70, 2.0, 2.30], Rodeo=[1.80, 2.70], La_moneda=[1.40], Voltereta=[.90, 1.0, 1.10, 1.50], Dinamita=[3.10],
              Duelo=[2.70], Espejismos=[1.60, 1.80, 2.0, 2.20, 2.60], Manos_arriba=[1.10, 1.40, 1.70], Espuelas_de_sol=[1.70, 2.40], Remolino=[2.0], Aliento_de_aji=[1.60, 1.80, 2.0, 2.20], Se_para_el_reloj=[2.70], Septimo_tiro=[.60, .90, 1.20, 1.50, 1.80, 2.10, 3.40], Rabieta=[1.80, 2.0, 2.60, 2.70, 2.80, 3.20, 3.30, 3.40, 3.50, 4.40])
FISICOS = ['Tiro_rapido', 'Culatazo', 'El_lazo', 'Baila', 'Rodeo', 'La_moneda', 'Voltereta', 'Dinamita']; MAGICOS = ['Duelo', 'Espejismos', 'Manos_arriba', 'Espuelas_de_sol', 'Remolino', 'Aliento_de_aji', 'Se_para_el_reloj', 'Septimo_tiro']
NOMBRES = dict(Tiro_rapido='Tiro rápido', Culatazo='Culatazo y espuelas', El_lazo='El lazo', Baila='¡Baila!', Rodeo='Rodeo en Rulo', La_moneda='La moneda', Voltereta='Voltereta', Dinamita='Dinamita', Duelo='Duelo al mediodía', Espejismos='Espejismos', Manos_arriba='¡Manos arriba!', Espuelas_de_sol='Espuelas de sol', Remolino='Remolino', Aliento_de_aji='Aliento de ají', Se_para_el_reloj='Se para el reloj', Septimo_tiro='El séptimo tiro', Rabieta='¡MI SOMBRERO!')
FUNDA = en('lomo', (.215, .760, -.030), (30, 177, 0))          # La Señora, en su funda
PA = V(.360, .880, .470)          # el brazo estirado de apuntar
def linea(t, t0, t1, a, b, k=0, largo=None):
    """Aviso en el piso: por dónde va a pasar una bala, de a hacia b."""
    u = lim((t - t0)/.18)*(1 - lim((t - t1)/.10)); a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = largo or math.hypot(d[0], d[2]); return {f'FxLinea{k}': dict(p=V(a[0], .002*k, a[2]), g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=np.array([1.0 + .5*math.sin(t*22)*.3, 1, L/3.0])*max(.002, u))} if u > .01 else {}
def soga(P, n=18):
    """Tramos de soga de largo fijo sobre una curva de puntos (escala pareja para que ningún motor la tuerza)."""
    P = np.array(P, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); L = s[-1]; o = {}; k = max(1, min(n, int(math.ceil(L/.184)))); q = lambda x: np.array([np.interp(x, s, P[:, j]) for j in range(3)])
    for i in range(k): a, b = q(L*i/k), q(L*(i + 1)/k); o[f'FxSoga{i}'] = dict(p=(a + b)/2, g=lleva_a(b - a + V(0, 1e-6, 0)), s=max(.4, L/k/.184*1.06))
    return o
def cuelga(a, b, flojo, onda_=0.0, f=0.0, n=20): a, b = np.asarray(a, float), np.asarray(b, float); return [a + (b - a)*u - V(0, flojo*4*u*(1 - u), 0) + V(math.sin(u*9 + f), math.cos(u*7 + f), 0)*onda_*math.sin(math.pi*u) for u in np.linspace(0, 1, n)]
def lib(p, d, up=(0, 1, 0), codo=(1.1, -.5, -.5), en_='mundo'): return garra(tuple(p), tuple(d), up, en_, codo)
def ama(t, h, a=.10, b=.02): return pulso(t, h - a, h - b, h - .01, h)          # el martillo se echa atrás antes de cada tiro


# ================================================================================ FÍSICOS
@clip('Tiro_rapido', 3.0, 'Guardia')
def Tiro_rapido(t):
    """Seis tiros en abanico dándole al martillo con la otra pinza. Clic, clic: vacía. Pone cara de «qué lástima»... y dispara la cola."""
    H = GOLPES['Tiro_rapido']; AN = [-20, 12, -4, 20, -12, 4]; k = patada(t, *H[:6]); n = sum(t >= h for h in H[:6]); cl = max(campana(t, 1.50, .05), campana(t, 1.66, .05)); of = pulso(t, 1.44, 1.52, 1.90, 1.98); kt = patada(t, H[6], baja_=.35); dst = lambda i: V(math.sin(rad(AN[i]))*D*1.25, .55, math.cos(rad(AN[i]))*D*1.25); i = min(n, 5)
    a0 = B0_ if t < .70 or t > 1.36 else dst(i)*(1 - 0) ; ap = mira_a((.300, .800, .520), a0, k, codo=(1.1, -.7, -.5)); enc = garra((.560, .860, .360), (.50, .20, .70), (-.4, .9, 0), codo=(1.1, -.5, -.5)); fan = lib((-.02, .195 + .035*math.sin(t*TAU*10), -.105 + .045*math.cos(t*TAU*10)), (.80, -.10, .35), (-.2, 1, .1), (1.0, -.5, -.6), 'arma')
    D_ = mv(t, MG['D'], (.10, .40, ap), (1.70, 1.80, enc), (2.45, 2.85, MG['D'])); I = mv(t, MG['I'], (.35, .66, fan), (1.34, 1.50, garra((-.30, .74, .42), (.5, .3, .7), (0, 1, 0))), (1.70, 1.80, garra((-.560, .860, .340), (-.50, .20, .70), (.4, .9, 0), codo=(1.1, -.5, -.5))), (2.45, 2.85, MG['I']))
    fx = [dispara(t, h, j, dst(j), impacto=False, tam=.85, casq=True) for j, h in enumerate(H[:6])] + [puff(t, h + .10, dst(j)*V(1, 0, 1), 2*j, 2, .5, .10, .4) for j, h in enumerate(H[:6])]
    return g_(respira=resp(t, 1.5), cad=(0, -.06 - .03*pulso(t, .4, .7, 1.3, 1.5), -.03*k), pecho=(7 + 4*pulso(t, .4, .7, 1.3, 1.5) - 6*of - 5*kt, 6, 0), hombros=((0, .05*of, 0), (0, .05*of, 0)), cab=(-3 - 3*k - 4*of, -6, 9*of), ceno=(12*(1 - of),)*2, bajo=(.25*(1 - of),)*2, parp=(.38 + .06*pulso(t, .4, .6, 1.3, 1.4) + .10*of, .38 - .1*of), cejas=((-.006 + .012*of, 15 - 11*of), (-.006 + .034*of, 15 - 28*of)), boca=('S', 1) if of > .3 or t > 2.0 else ('M', 1), manos=dict(D=D_, I=I), pinza=(.02, .15 + .35*of), balas=6 - n if t < 2.7 else 6, tambor=60*sum(sube(t, h - .07, h) for h in H[:6]) + 60*(sube(t, 1.48, 1.54) + sube(t, 1.64, 1.70)), martillo=max([ama(t, h, .07) for h in H[:6]] + [cl]), bigote=(-4 + 8*of, -6 + 14*of),
              cola=rc(t, (0, C_G), (1.62, C_G), (1.90, rabo((.02, 1.90, .06), (0, -.72, 1.0), (.0, .3, -1)), 'r'), (H[6], rabo((.02, 1.90, .06), (0, -.72, 1.0), (.0, .3, -1))), (H[6] + .05, rabo((.02, 2.00, -.22), (0, -.05, 1), (.0, .3, -1)), 'd'), (2.7, C_G)), colaf=.45 + .4*pulso(t, 1.8, 1.9, 2.1, 2.3), luzt=1.0 if 1.66 < t < 2.12 else 0.0, rulo=can(t, 3.0, 'alerta'),
              fx=junta(*fx, *[linea(t, .15 + .03*j, H[0] - .05, (.10, 0, .5), dst(j)*V(1, 0, 1), j) for j in range(6)], linea(t, 1.62, H[6] - .04, (0, 0, .4), (0, 0, D + .4), 6), ting(t, 1.72, lambda e: punta_(e), .9, 0, .3), dispara(t, H[6], 6, B0_ + V(0, .05, 0), punta_, tam=1.35, fog=.75, casq=False), puff(t, 1.50, (.32, .95, .95), 8, 1, .3, .03, .3), puff(t, 1.66, (.32, .95, .95), 9, 1, .3, .03, .3)))

@clip('Culatazo', 2.6, 'Guardia')
def Culatazo(t):
    """Se te viene encima: culatazo, combo con la pinza grande y remate con las espuelas de adelante."""
    H = GOLPES['Culatazo']; ZA = .62; B = lambda s: (0, ZA*sube(s, .12, .48) - ZA*sube(s, 1.95, 2.35), 0); w1 = K(t, (.18, 0), (.44, -1), (H[0], .55, 'a'), (H[0] + .10, 1, 'd'), (1.0, .3)); w2 = K(t, (.72, 0), (.95, -1), (H[1], .8, 'a'), (H[1] + .10, 1, 'd'), (1.5, 0)); em = K(t, (1.25, 0), (1.50, .9), (1.60, 1), (H[2], .75, 'a'), (H[2] + .12, .45), (2.05, 0)); pat = K(t, (1.45, 0), (1.58, -.4), (H[2], 1, 'a'), (H[2] + .10, .95), (2.0, 0))
    z0 = B(t)[1]; hD = garra((.440 - .34*w1, .900 + .18*(-w1 if w1 < 0 else 0) - .05*max(0, w1), .420 + .20*max(0, w1)), (-.55*max(0, w1) + .25*max(0, -w1), .65*max(0, -w1) + .10, 1), (-.5 + .3*w1, 1, 0), codo=(1.2, -.1, -.4)); hI = garra((-.430 + .36*max(0, w2), .820 + .02*w2, .360 - .22*max(0, -w2) + .44*max(0, w2)), (.30*max(0, w2) - .10, .05, 1), (0, 1, 0), codo=(1.2, .0, -.5))
    M = dict(D=mv(t, MG['D'], (.14, .36, hD), (.86, 1.15, MG['D'])), I=mv(t, MG['I'], (.66, .86, hI), (1.35, 1.6, garra((-.52, 1.0, .20), (-.4, .6, .6), (.3, .8, -.3))), (1.95, 2.3, MG['I']))); P = patea(t, B, .11, desde=0, hasta=2.35)
    for l, s in (('D', 1), ('I', -1)):
        n = l + '0'; b = P[n]; q = max(0.0, em); y = .10*q + .52*max(0, pat)*(1 if l == 'D' else .86) + .30*em; P[n] = paso(b['x']*(1 - .45*q), b['z'] + .16*max(0, pat)*2.1 - .10*max(0, -pat), b['giro']*(1 - .8*q), y, -52*max(0, pat) + 24*max(0, -pat)) if q > .02 else b
    return g_(raiz=(0, 0, z0), pies=P, cad=(0, -.06 + .10*em, .10*max(0, w1)*(t < .9) + .10*max(0, w2) - .06*em), cadg=(2 - 20*em, 5*w1*(t < .9) - 6*w2, 0), pecho=(9 + 8*max(0, w1)*(t < .9) + 10*max(0, w2) - 8*em, 26*(-w1)*(-1)*(t < .95) - 28*w2*(-1)*(-1) + 0, -4*w1*(t < .9)), cab=(-6 + 14*em, -16*w1*(t < .95) + 14*w2, 0), boca=('A', .9) if any(h - .06 < t < h + .2 for h in H) else ('M', 1), ceno=(16, 16), cejas=((-.008, 20),)*2, parp=(.28, .28), manos=M, pinza=(.02, .5 - .45*pulso(t, .8, .95, 1.3, 1.5)), cola=rc(t, (0, C_G), (.4, rabo((.10, 1.90, -.40), (0, -.2, 1))), (1.5, rabo((0, 1.95, -.70), (0, .1, 1))), (H[2], rabo((0, 1.80, -.20), (0, -.4, 1)), 'a'), (2.3, C_G)), bigote=(6*max(0, w1, w2, pat), 10*max(0, w1, w2, pat)), rulo=can(t, 2.6, 'fiesta'),
              fx=junta(marca(t, .05, H[2], (0, 0, D - .10), .78), estrella(t, H[0], (.04, .80, D - .30), 0, 1.2), estrella(t, H[1], (-.04, .72, D - .28), 1, 1.5), chispas(t, H[1], (0, .72, D - .25), 6, 0, 1.6, .4, .8), estrella(t, H[2], (0, .66, D - .20), 2, 2.0, .3), chispas(t, H[2], (0, .7, D - .2), 10, 0, 2.4, .5, 1.0), onda(t, H[2] + .32, (0, 0, ZA + .45), .9, .5, .9, 0), puff(t, H[2] + .32, (0, .02, ZA + .45), 0, 8, .8, .45), brillos(t, H[2], (0, .7, D - .15), 3, 0, .3, .4, .03, .9)))

@clip('El_lazo', 3.8, 'Guardia')
def El_lazo(t):
    """Revolea el lazo sobre el sombrero, lo tira y te pesca: un tirón y un segundo de aturdido. El nudo se suelta solo."""
    H = GOLPES['El_lazo']; TS = 2.80; gir = TAU*2.2*t; rev = pulso(t, .30, .55, 1.10, 1.20); tir = K(t, (H[1] - .22, 0), (H[1], 1, 'a'), (H[1] + .12, .85), (2.55, .7), (2.85, 0)); zz = D - .52*K(t, (H[1] - .08, 0), (H[1] + .16, 1, 'd'))
    arr = garra((-.330 + .07*math.sin(gir), 1.330, .120 + .07*math.cos(gir)), (.05 + .25*math.sin(gir), 1, .15 + .25*math.cos(gir)), (0, .2, -1), codo=(1.2, -.4, -.4)); lan = garra((-.200, .950, .640), (.18, .05, 1), (0, 1, 0), codo=(1.1, -.4, -.5)); jal = garra((-.400, .760, .260 - .10*tir), (.20, .18, 1), (0, 1, 0), codo=(1.3, 0, -.6)); aga = garra((.260, .720, .420 - .14*tir), (-.50, .20, .80), (0, 1, 0), codo=(1.2, -.2, -.6))
    I = mv(t, MG['I'], (.05, .26, garra((-.330, .560, .060), (.1, -.5, -.4), (0, .6, .6), codo=(1.3, .1, -.4))), (.28, .52, arr), (1.16, 1.32, lan), (1.44, 1.62, jal), (2.85, 3.25, MG['I'])); D_ = mv(t, MG['D'], (.02, .30, garra((.330, .800, .020), (-.1, -.45, -.7), (0, .6, -.6), codo=(1.4, .3, -.2))), (.34, .60, garra((.52, .80, .30), (.3, .2, .9), (0, 1, 0))), (1.40, 1.62, aga), (2.70, 2.95, garra((.330, .800, .020), (-.1, -.45, -.7), (0, .6, -.6), codo=(1.4, .3, -.2))), (3.05, 3.35, MG['D'])); gun = [(1 - pulso(t, .28, .34, 2.95, 3.02), dict(EN_MANO)), (pulso(t, .28, .34, 2.95, 3.02), FUNDA)]
    def fx(e):
        o = {}; m_ = garra_(e, 'I')
        if .34 < t < H[0]: # el lazo, girando arriba y volando
            u = lim((t - 1.18)/(H[0] - 1.18)); r = .10 + .32*lim((t - .34)*4); c0 = V(-.10, 2.02, .05) + V(.05*math.sin(gir), 0, .05*math.cos(gir)); c = c0*(1 - u) + V(0, .98, D)*u + V(0, .35*4*u*(1 - u), 0); g = (10*math.sin(gir)*(1 - u), 126*2.2*TAU*t*0 + math.degrees(gir), 10*math.cos(gir)*(1 - u)); o['FxLazo'] = dict(p=c, g=g, s=np.array([r, 1, r])*np.array([1, r, 1]) if False else r); R = giro(*g); o.update(soga(cuelga(m_, c + R @ V(0, 0, -r), .02 + .10*u, .03 + .05*u, gir)))
        elif H[0] <= t < TS + .35: ci = K(t, (H[0], 1), (H[0] + .16, 0, 'a')); su_ = sube(t, TS, TS + .30); r = .26 + .16*ci + .34*su_; c = V(0, .56 + .40*ci - .53*su_, zz); o['FxLazo'] = dict(p=c, g=(5*math.sin(t*30)*tir, 180, 0), s=r*lim((TS + .35 - t)*9)); o.update(soga(cuelga(m_, c + V(0, 0, -r), .16*(1 - tir) + .02, .015*tir*math.sin(t*60), t*3)) if t < TS + .12 else {})
        return o
    return g_(respira=resp(t, 1.3), cad=(0, -.06 - .07*tir, -.12*tir), cadg=(2 - 5*tir, 0, 0), pecho=(4 - 16*tir + 12*campana(t, 1.32, .16), 6 - 14*rev + 10*campana(t, 1.32, .16), 3*rev*math.sin(gir)), cab=(-3 - 6*rev + 10*tir, -6, 0), mira=(0, 10*rev), ceno=(12*(1 - rev),)*2, parp=(.34, .34), boca=('A', .8) if rev > .5 or .5 < tir else ('S', 1), manos=dict(D=D_, I=I), pinza=(.10, .06), arma=gun, soga=1 - pulso(t, .20, .26, 3.12, 3.18), rodillas=.2*tir, cola=rc(t, (0, C_G), (.5, rabo((.12, 1.94, -.46), (0, -.2, 1))), (H[1], rabo((.10, 1.86, -.66), (0, -.1, 1))), (3.3, C_G)), colaf=.3, bigote=(4 + 6*tir, 6 + 10*tir), rulo=can(t, 3.8, 'fiesta', giro=(-6, math.degrees(gir)*0 + 16*math.sin(gir)*rev, 0)),
              fx=junta(fx, marca(t, .35, H[0], (0, 0, D), .60), puff(t, H[1], (0, .02, D - .2), 0, 6, .7, .4), estrella(t, H[1] + .05, (0, .85, D - .4), 0, .9), puff(t, H[1], (.3, 0, .30), 6, 3, .5, .2), puff(t, H[1], (-.3, 0, .30), 9, 3, .5, .2)))

@clip('Baila', 3.2, 'Guardia')
def Baila(t):
    """«¡Baila!» Un tiro a cada pie, y cada vez más rápido. Rulo también baila."""
    H = GOLPES['Baila']; X_P = [-.34, .34, -.34, .34, -.34, .34]; Z_P = [-.12, .10, .16, -.16, .0, .04]; k = patada(t, *H); n = sum(t >= h for h in H); i = min(n, 5); C = [V(x, .03, D + z) for x, z in zip(X_P, Z_P)]; j0 = max(0, i - 1); w = sube(t, H[i] - .24, H[i] - .08) if n < 6 else 1; a = C[j0]*(1 - w) + C[i]*w if n else C[0]; rit_ = math.sin(TAU*(t - .8)/.6); ba = pulso(t, .55, .8, 2.4, 2.7)
    D_ = mv(t, MG['D'], (.08, .34, mira_a((.340, .930, .480), a, k)), (2.45, 2.85, MG['D'])); I = mv(t, MG['I'], (.12, .40, garra((-.480, .900 + .05*rit_*ba, .330), (.30, .75, .45), (-.4, .5, -.4), codo=(1.2, -.5, -.3))), (2.45, 2.85, MG['I']))
    return g_(cad=(.03*rit_*ba, -.05 + .02*abs(rit_)*ba, 0), cadg=(2, 0, 3*rit_*ba), pecho=(9 - 4*k, 4 - 4*rit_*ba, -3*rit_*ba), cab=(2 + 2*abs(rit_)*ba, -5, 6*rit_*ba), ceno=(0, 0), bajo=(.3, .3), mira=(4*rit_, -16), parp=(.36, .30), cejas=((.004, 8), (.022, -8)), boca=('A', .4 + .5*abs(rit_)) if .3 < t < 2.6 else ('S', 1), manos=dict(D=D_, I=I), pinza=(.02, .45 + .4*campana(t % .6, .2, .15)*ba), balas=6 - n if t < 2.9 else 6, tambor=60*sum(sube(t, h - .10, h) for h in H), martillo=max(ama(t, h, .09) for h in H), bigote=(6*rit_*ba, 10*rit_*ba), cola=rc(t, (0, C_G), (.6, rabo((0, 1.90, -.38), (0, -.4, 1))), (2.5, rabo((0, 1.90, -.38), (0, -.4, 1))), (2.9, C_G)), rulo=can(t, 3.2, 'fiesta'),
              fx=junta(*[marca(t, h - .42, h, C[j]*V(1, 0, 1), .27, j % 3) for j, h in enumerate(H)], *[dispara(t, h, j, C[j], tam=.95) for j, h in enumerate(H)], *[puff(t, h + .08, C[j], (3*j) % 12, 3, .7, .22, .5) for j, h in enumerate(H)], *[trozos(t, h + .08, C[j], 4, (4*j) % 12, tam=.42, fuerza=1.7, abre=.5, dura=.55, semi=j) for j, h in enumerate(H)]))

@clip('Rodeo', 4.6, 'Guardia')
def Rodeo(t):
    """Silba, Rulo crece y él se le sube encima: ida y vuelta por toda la franja, revoleando el sombrero."""
    H = GOLPES['Rodeo']; K3 = 3.0; R3 = RR*K3; ZR = .62; tam = 1 + (K3 - 1)*(K(t, (.72, 0), (.98, 1, 'r')) - K(t, (3.42, 0), (3.66, 1))); rr = RR*tam; zf = 2.85
    zb = K(t, (1.36, ZR), (H[0], D, 'a'), (2.12, zf, 'd'), (2.26, zf), (H[1], D, 'a'), (3.02, ZR, 'd')); arr = pulso(t, 1.02, 1.36, 3.08, 3.38); sal = campana(t, 1.19, .17) + campana(t, 3.23, .17); mon = pulso(t, 1.34, 1.36, 3.08, 3.10)
    y = arr*(2*R3 - .30) + .34*sal + .035*abs(math.sin(t*16))*mon; z = zb*arr if arr > 0 else 0.0
    P = patea(t, lambda s: (0, 0, 0), .10, desde=0, hasta=.01)
    if arr > .01:
        f = zb/R3; P = {}
        for n in NP: x0, z0, g0 = REST[n]; gr = 0 if n in GRUPO[0] else 1; ph = math.sin(f*7 + math.pi*gr); xs, zs = x0*(1 - .42*arr), z0*(1 - .46*arr) + .10*ph*mon; r2 = min(.96, (xs*xs + zs*zs)/(R3*R3)); P[n] = paso(xs, z + zs, g0, (y - .10*sal*0)*0 + arr*(R3 + R3*math.sqrt(1 - r2)) + .30*sal + .07*max(0, math.cos(f*7 + math.pi*gr))*mon, 0)
    v = (K(t + .03, (1.36, ZR), (H[0], D, 'a'), (2.12, zf, 'd'), (2.26, zf), (H[1], D, 'a'), (3.02, ZR, 'd')) - zb)/.03*mon
    if t < .30: ru = can(t, 4.6, 'fiesta')
    elif t < .66: ru = dict(can(t, 4.6), **brinco(t, .30, .66, SILLA, mu((0, RR, ZR), (0, 0, 0)), .75))
    elif t < 3.70: ru = dict(can(t, 4.6), lugar=mu((0, rr*(1 - .06*sal*mon), zb), (0, 0, 0)), rueda=math.degrees((zb - ZR)/R3) if t < 3.05 else 0.0, tam=tam, ojos='cierra' if mon > .5 else 'abre', aplasta=1 - .10*campana(t, 1.40, .10) + .05*campana(t, .98, .08), giro=(0, 0, 0))
    else: ru = dict(can(t, 4.6, 'fiesta'), **brinco(t, 3.70, 4.10, mu((0, RR, ZR), (0, 0, 0)), SILLA, .75))
    chi = garra((-.140, .960, .400), (.55, .65, -.10), (-.2, .3, 1), codo=(1.1, -.8, -.1)); som_ = garra((-.300, 1.300, .100), (.45, .60, .10), (-.7, .3, .3), 'cabeza', codo=(1.3, .2, -.1)); rev = TAU*2.6*t; agi = garra((-.480 + .12*math.sin(rev), 1.420 + .05*math.cos(rev), .100), (-.25 + .3*math.sin(rev), 1, .1), (0, .1, -1), codo=(1.2, -.3, -.3)); w = pulso(t, 1.30, 1.42, 3.10, 3.24)
    so = (-1, 0, 0) if w < .01 else [(1 - w, en('cabeza', tuple(PC.COP), (-1, 0, 0))), (w, en('I', (.02, .10, .20), (20, 0, 14*math.sin(rev))))]
    I = mv(t, MG['I'], (.04, .16, chi), (.40, .70, MG['I']), (1.12, 1.30, som_), (1.36, 1.50, agi), (3.06, 3.22, som_), (3.36, 3.7, MG['I'])); D_ = mv(t, MG['D'], (1.0, 1.3, garra((.500, .820, .420), (.15, .35, 1), (0, 1, 0))), (3.2, 3.6, MG['D']))
    return g_(raiz=(0, y, z), pies=P, cad=(0, -.06 - .05*mon, 0), cadg=(2 + 1.2*v, 0, 3*math.sin(t*11)*mon), pecho=(7 + 1.6*v - 8*sal, 4*math.sin(t*9)*mon, 0), cab=(-6 - 1.0*v, 0, 5*math.sin(t*9)*mon), sombrero=so, ceno=(0, 0) if mon > .5 else (12, 12), cejas=((.018*mon, -14*mon),)*2, parp=(.18, .18), feliz=(0, 0), boca=('O', 1) if .10 < t < .36 else (('A', 1.0) if mon > .3 else ('M', 1)), manos=dict(D=D_, I=I), pinza=(.02, .12), hombro=1.0, viento=(0, 0, -.5*v), bigote=(10*mon, 16*mon), cola=rc(t, (0, C_G), (1.2, rabo((0, 2.0, -.50), (0, 0, 1))), (3.1, rabo((0, 1.9, -.60), (0, 0, 1))), (3.6, C_G)), rulo=ru, balas=6,
              fx=junta(franja(t, .45, 1.36, (0, 0, .30), 0, 1.0), franja(t, 2.02, 2.26, (0, 0, .30), 0, 1.0) if t > 2 else {}, notas(t, .12, .3, lambda e: en_cab(e, (0, 1.02, .42)), 2, .6, (.10, .20, .20), .7), puff(t, .98, (0, .02, ZR), 0, 8, 1.0, .5), *[puff(t, 1.42 + .12*q, (.22*(-1)**q, .03, K(1.42 + .12*q, (1.36, ZR), (H[0], D, 'a'), (2.12, zf, 'd'), (2.26, zf), (H[1], D, 'a'), (3.02, ZR, 'd'))), (3*q) % 12, 3, .9, .3, .5) for q in range(13)], *[junta(estrella(t, h, (0, .75, D), 2*q, 1.8, .3), trozos(t, h, (0, .2, D), 8, 0, tam=.8, fuerza=2.6, semi=q), chispas(t, h, (0, .6, D), 8, 0, 2.4, .5, 1.0)) for q, h in enumerate(H)], puff(t, 3.66, (0, .1, ZR), 0, 7, .8, .35)))

@clip('La_moneda', 3.0, 'Guardia')
def La_moneda(t):
    """Tira una moneda, le dispara en el aire, y la bala se parte en tres y te cae por la espalda. Después ataja la moneda."""
    H = GOLPES['La_moneda'][0]; TT = H - .10; T0 = .52; CO = V(-.10, 1.98, D - .55); k = patada(t, TT); ca = 2.20; q0 = V(-.34, 1.02, .52); C = [V(0, .55, D), V(-.80, .02, D + .05), V(.80, .02, D + .05)]
    def mon(t):
        if t < T0: return None
        if t < TT: u = (t - T0)/(TT - T0); return q0*(1 - u) + CO*u + V(0, .42*4*u*(1 - u), 0)
        u = min(1, (t - TT)/(ca - TT)); return CO*(1 - u) + V(-.34, 1.10, .55)*u + V(0, .55*4*u*(1 - u), 0)
    ti = garra((-.340, .900 + .26*campana(t, T0, .10), .440), (.10, .62, .75), (0, .7, -.6), codo=(1.2, -.6, -.4)); at = garra((-.340, 1.010 - .10*campana(t, ca + .06, .10), .470), (.05, .45, .85), (0, .8, -.4), codo=(1.2, -.6, -.4)); bes = garra((-.180, .980, .480), (.45, .70, -.10), (-.2, .3, 1), codo=(1.1, -.8, -.1))
    D_ = mv(t, MG['D'], (.45, .85, mira_a((.360, .960, .420), CO, k)), (1.75, 2.15, MG['D'])); I = mv(t, MG['I'], (.10, .36, ti), (.80, 1.10, MG['I']), (1.75, 2.08, at), (2.36, 2.58, bes), (2.70, 2.95, MG['I'])); ar = pulso(t, .55, .8, 1.35, 1.6)
    def fx(e):
        o = {}; p = mon(t)
        if p is None and t > .14: o['FxMoneda'] = dict(p=garra_(e, 'I', (0, .02, .17)), g=(20, 0, 0), s=.8)
        elif p is not None and t < ca + .04: o['FxMoneda'] = dict(p=p, g=(1500*(t - T0), 0, 0) if t < TT else (2300*(t - TT), 40, 0), s=.95)
        elif p is not None and t < 2.80: o['FxMoneda'] = dict(p=garra_(e, 'I', (0, .04, .18)), g=(20, 0, 0), s=.8*lim((2.80 - t)*9))
        if TT + .02 <= t: # las tres esquirlas
            for i, c in enumerate(C):
                a, b = TT + .02, H + .03*(i > 0); u = (t - a)/(b - a); d = c - CO
                if u < 1: o[f'FxBala{7 + i}'] = dict(p=CO + d*max(0, u), g=lleva_a(d), s=1.0)
                elif t - b < .22: w = (t - b)/.22; o[f'FxImpacto{1 + i}'] = dict(p=c, g=(50*i, 90*i, 120*w), s=(.6 + .7*w)*lim((1 - w)*2.2))
        return o
    return g_(respira=resp(t, 1.5), pecho=(7 - 12*ar - 4*k, 6 + 5*ar, 0), cab=(-3 - 13*ar, -6, 0), mira=KV(t, (0, (0, 0)), (.5, (-10, -8)), (.8, (-2, 26)), (1.4, (0, 24)), (1.8, (-8, 20)), (2.2, (-12, 0)), (2.7, (0, 0))), parp=(.30 + .55*pulso(t, 2.42, 2.52, 2.68, 2.78), .30 + .55*pulso(t, 2.42, 2.52, 2.68, 2.78) + .5*pulso(t, .85, .95, TT, TT + .1)), ceno=(12*(1 - ar),)*2, cejas=((.004, 8), (.010, -4)), boca=('O', .9) if 2.40 < t < 2.72 else ('S', 1), manos=dict(D=D_, I=I), pinza=(.02, K(t, (0, .5), (.2, .06), (T0, .30, 'a'), (1.0, .6), (ca - .1, .7), (ca + .02, .05), (2.8, .5))), balas=6 if t < TT else 5, tambor=60*sube(t, TT - .1, TT), martillo=ama(t, TT, .14), cola=rc(t, (0, C_G), (.8, rabo((.16, 1.84, -.46), (0, .15, 1))), (1.7, rabo((.16, 1.84, -.46), (0, .15, 1))), (2.2, C_G)), bigote=(4*(t > 2.3), 10*(t > 2.3)), rulo=can(t, 3.0, 'alerta', giro=(-16*ar, 0, 0)),
              fx=junta(fx, dispara(t, TT, 0, CO, impacto=False), estrella(t, TT, CO, 0, 1.0), chispas(t, TT, CO, 7, 0, 1.6, .4, .7), ting(t, T0, lambda e: garra_(e, 'I', (0, .1, .2)), .7, 0), *[marca(t, .70 + .06*i, H, c*V(1, 0, 1), .36, i) for i, c in enumerate(C)], *[puff(t, H + .03, c*V(1, 0, 1), 3*i, 3, .7, .22, .5) for i, c in enumerate(C)], estrella(t, H, (0, .62, D), 1, 1.5), ting(t, ca + .02, lambda e: garra_(e, 'I', (0, .1, .2)), .9, 1), corazones(t, 2.5, lambda e: garra_(e, 'I', (0, .12, .2)), 2, tam=.6)))

@clip('Voltereta', 2.9, 'Guardia')
def Voltereta(t):
    """Salta dando una vuelta entera por encima de ti, dispara para abajo tres veces y cae con las ocho botas."""
    H = GOLPES['Voltereta']; TS, TL = .52, H[3]; u = lim((t - TS)/(TL - TS)); vu = 0 < u < 1; V2 = lim((t - 1.98)/.42); v2 = 0 < V2 < 1; z = D*suave(u)*(1 - suave(V2)); y = 1.55*4*u*(1 - u) + .42*4*V2*(1 - V2); g = 360*K(u, (0, 0), (.18, 0), (.86, 1), (1, 1)) if u < 1 else 0.0; ag = pulso(t, .16, .40, .46, .56); cai = K(t, (TL, 0), (TL + .06, 1, 'd'), (TL + .32, .25), (1.96, .5), (2.02, 0)); k = patada(t, *H[:3]); C = [V(-.42, .03, D - .20), V(.42, .03, D - .10), V(0, .03, D + .30)]; n = sum(t >= h for h in H[:3])
    P = {}
    enc = max(math.sin(math.pi*u), math.sin(math.pi*V2)*.8)
    for n_ in NP:
        x0, z0, g0 = REST[n_]; r = giro(g, 0, 0); q = r @ V(x0*(1 - .38*enc), -.50 + .20*enc, z0*(1 - .42*enc)) + V(0, .50 + y, z); P[n_] = paso(x0*(1 - .38*enc), z0*(1 - .42*enc), g0, .20*enc if (vu or v2) else 0.0, 10*enc, 'cuerpo') if (vu or v2) else paso(x0*1.05, z + z0*1.05, g0)
    ab = lambda c: garra((.300, .900, .420), (0, .1, 1)); obj = C[min(n, 2)]; bj = mira_a((.30, y + .62, z + .10), obj, k, up=(0, 0, 1)) if .70 < t < 1.22 else garra((.420, .800, .380), (.1, .2, 1), (0, 1, 0))
    D_ = mv(t, MG['D'], (.12, .40, garra((.460, .640, .200), (.1, -.2, 1), (0, 1, 0))), (.56, .82, bj), (1.14, 1.32, garra((.560, 1.000, .150), (.4, .7, .5), (-.3, .6, -.4))), (1.70, 1.95, MG['D'])); I = mv(t, MG['I'], (.56, .78, garra((-.280, 1.260, .130), (.45, .72, .25), (-.7, .2, .3), 'cabeza', codo=(1.4, .3, .1))), (1.14, 1.32, garra((-.560, 1.000, .150), (-.4, .7, .5), (.3, .6, -.4))), (1.70, 1.95, MG['I']))
    return g_(raiz=(0, y, z), girar=(g, 0, 0), eje=(0, .58, 0), pies=P, cad=(0, -.06 - .17*ag - .20*cai + .06*enc, 0), pecho=(8 + 14*ag + 12*cai + 16*enc, 0, 0), cab=(-6 - 8*ag, 0, 0), boca=('A', 1) if vu else ('M', 1), parp=(.22, .22), ceno=(14, 14), manos=dict(D=D_, I=I), pinza=(.02, .3), balas=6 - n if t < 2.7 else 6, tambor=60*sum(sube(t, h - .06, h) for h in H[:3]), cola=rc(t, (0, C_G), (.5, rabo((0, 1.70, -.60), (0, -.3, 1))), (.8, rabo((0, 1.40, -.80), (0, -.2, .9))), (1.45, rabo((0, 1.96, -.50), (0, .2, 1))), (1.6, rabo((0, 1.60, -.20), (0, -.5, 1)), 'a'), (2.4, C_G)), colaf=.6, bigote=(12*enc - 8*cai, 16*enc), vuelo=.5*enc, rulo=can(t, 2.9, 'fiesta', salta=.0, aplasta=.9), brinca=.6, aplasta=1 - .10*cai + .06*campana(t, TS + .04, .1),
              fx=junta(marca(t, .15, TL, (0, 0, D), .95), puff(t, TS, (0, .02, 0), 0, 8, .8, .45), *[dispara(t, h, j, C[j], tam=.95, hum=False) for j, h in enumerate(H[:3])], *[puff(t, h + .06, C[j], 8 + 2*j, 2, .6, .18, .4) for j, h in enumerate(H[:3])], onda(t, TL, (0, 0, D), 1.5, .6, 1.3, 0), grieta(t, TL, 2.75, (0, 0, D), .95), trozos(t, TL, (0, .1, D), 12, 0, tam=.9, fuerza=2.8, abre=1.3), puff(t, TL, (0, .03, D), 0, 14, 1.2, .9, .7, .2), estrella(t, TL, (0, .25, D), 4, 2.2, .3), chispas(t, TL, (0, .2, D), 10, 0, 2.8, .5, 1.0), puff(t, 2.42, (0, .02, 0), 0, 5, .6, .35)))

@clip('Dinamita', 4.6, 'Guardia')
def Dinamita(t):
    """Te tira un cartucho de dinamita. Rulo sale corriendo y... se la trae de vuelta. «¡No, Rulo, NO!» La batea con la culata y ahí sí te llega."""
    H = GOLPES['Dinamita'][0]; T1, T2 = .92, 1.26; P1 = V(.60, .06, D - .10); TB = 2.62; CA = V(.02, .62, .92); pan = pulso(t, 1.85, 1.95, 2.45, 2.6); X1 = V(.42, RR, .10)
    if t < .98: ru = can(t, 4.6, 'fiesta' if t > .3 else 'alerta')
    elif t < 1.22: ru = dict(can(t, 4.6, 'fiesta'), **brinco(t, .98, 1.22, SILLA, mu(X1, (0, 10, 0)), .22))
    elif t < 1.62: ru = dict(can(t, 4.6), **rueda(t, 1.22, 1.62, tuple(X1), (P1[0], RR, P1[2] - .20)))
    elif t < 2.30: u = suave((t - 1.72)/.50); m_ = math.sin(TAU*4*t); a = V(P1[0], RR, P1[2] - .20); b = V(.02, RR, .92); ru = dict(can(t, 4.6), lugar=mu(a*(1 - u) + b*u, (0, K(t, (1.62, 0), (1.74, -160 + 360*0), (2.3, -178)), 0)), menea=44*m_, salta=.07*abs(math.sin(t*20))*(0 < u < 1), boca=.35, lengua=.002, ojos='risa', giro=(-10, 0, 0))
    elif t < 3.55: ru = dict(can(t, 4.6), lugar=mu((.02 - .55*suave((t - 2.62)/.3), RR, .92 - .25*suave((t - 2.62)/.3)), (0, K(t, (2.3, -178), (2.75, -178), (2.95, 10)), 0)), ojos='abre' if t < H else 'cierra', boca=.6 if t < 2.7 else .05, orejas=(20, 20) if t < 2.7 else (-34, -40), menea=30*math.sin(t*24)*(t < 2.7), aplasta=1 - .15*pulso(t, 2.8, 2.95, 3.3, 3.5))
    elif t < 3.85: ru = dict(can(t, 4.6), **rueda(t, 3.55, 3.85, (-.53, RR, .67), (-.45, RR, .0)))
    else: ru = dict(can(t, 4.6), **brinco(t, 3.88, 4.20, mu((-.45, RR, .0), (0, 180, 0)), SILLA, .36))
    sac = garra((-.330, .560, -.220), (.10, -.30, -.90), (0, .6, .5), codo=(1.4, .1, -.3)); ens = garra((-.400, .960, .420), (.15, .70, .60), (-.2, .4, -.6), codo=(1.2, -.6, -.4)); atr = garra((-.460, 1.060, -.060), (-.1, .8, -.5), (0, .4, .8), codo=(1.3, .0, -.2)); tir = garra((-.200, .960, .620), (.2, -.1, 1), (0, 1, 0), codo=(1.1, -.3, -.5)); no_ = par((.360 + .10*math.sin(t*26), 1.020, .520), (.05, .75, .65), (0, .6, -.7), codo=(1.2, -.6, -.2)); ba0 = garra((.620, .700, .100), (.75, .25, -.45), (0, 1, .2), codo=(1.2, .1, -.4)); ba1 = garra((.060, .760, .560), (-.95, .12, .35), (0, 1, 0), codo=(1.2, .1, -.4)); tap = garra((-.200, 1.140, .200), (.55, .60, -.20), (-.4, .4, .6), 'cabeza', codo=(1.4, .2, .0))
    D_ = mv(t, MG['D'], (1.80, 1.96, no_['D']), (2.26, 2.48, ba0), (2.54, TB + .02, ba1), (2.80, 3.0, espejo(tap)), (3.45, 3.80, MG['D'])); I = mv(t, MG['I'], (.05, .28, sac), (.34, .58, ens), (.68, .84, atr), (.87, T1 + .02, tir), (1.2, 1.45, garra((-.42, .70, .34), (.3, .2, .9), (0, 1, 0))), (1.80, 1.96, no_['I']), (2.5, 2.65, garra((-.52, .84, .30), (-.3, .4, .8), (.3, .8, 0))), (2.80, 3.0, tap), (3.45, 3.80, MG['I']))
    fin = V(0, .10, D)
    def fx(e):
        o = {}; s = 1.1
        if .26 < t < T1: o['FxDina'] = dict(p=garra_(e, 'I', (0, .02, .16)), g=(0, 0, 0), s=s*lim((t - .26)*14))
        elif T1 <= t < T2: a = recuerda(e, 'di', t, T1, lambda: garra_(e, 'I', (0, .02, .16))); u = (t - T1)/(T2 - T1); o['FxDina'] = dict(p=a*(1 - u) + P1*u + V(0, .42*4*u*(1 - u), 0), g=(-900*u, 30, 90*u), s=s)
        elif t < 1.62: o['FxDina'] = dict(p=P1 + V(0, .05*abs(math.sin((t - T2)*22))*lim((1.45 - t)*6), 0), g=(0, 30, 90), s=s)
        elif t < 2.42: o['FxDina'] = dict(p=rulo_(e, (0, -.05, .19)), g=e.W['Rulo'] @ rz(rad(90)), s=s)
        elif t < TB: u = lim((t - 2.42)/(TB - 2.42)); a = V(.02, .22, .72); o['FxDina'] = dict(p=a*(1 - u) + V(-.05, .86, .92)*u, g=(200*u, 0, 90 - 90*u), s=s)
        elif t < H: u = min(1, (t - TB)/(H - .12 - TB)); o['FxDina'] = dict(p=V(-.05, .86, .92)*(1 - u) + fin*u + V(0, .75*4*u*(1 - u), 0), g=(1100*u, 0, 90*u), s=s*(1 + .25*abs(math.sin(t*50))*(u >= 1)))
        if H <= t < H + .42: u = (t - H)/.42; o['FxBoom'] = dict(p=V(0, .02, D), g=(0, 60*u, 0), s=np.array([1, 1, 1])*(.35 + .72*(1 - (1 - u)**3))*lim((1 - u)*3.2))
        return o
    return g_(respira=resp(t, 1.3), cad=(0, -.06 - .04*pan, -.05*pan), pecho=(7 - 8*pan - 10*pulso(t, .62, .8, .86, .92) + 12*campana(t, .95, .12) + 8*pulso(t, 2.8, 3.0, 3.4, 3.6), 6 + K(t, (.6, 0), (.8, -22), (.94, 20, 'a'), (1.3, 0), (2.26, 0), (2.48, 34), (TB, -34, 'a'), (2.9, 0)), 0), cab=(-3 - 4*pan + 16*pulso(t, 2.85, 3.05, 3.4, 3.6), 3*math.sin(t*34)*pan, 0), sombrero=(-1 - 10*campana(t, H + .08, .2), 0, 0), abre=1 + .14*pan, pup=1 - .4*pan, parp=(.34 - .28*pan + .66*pulso(t, 2.90, 3.02, 3.36, 3.6),)*2, ceno=(12*(1 - pan),)*2, cejas=((.030*pan - .004, 15 - 36*pan),)*2, mira=KV(t, (0, (0, 0)), (.4, (-14, 0)), (1.0, (6, 0)), (1.8, (4, -20)), (2.5, (0, -16)), (2.7, (0, 0))), boca=('A', 1.0 + .1*math.sin(t*30)) if pan > .3 else (('S', 1) if t < 1.75 or t > 3.5 else ('M', 1)), manos=dict(D=D_, I=I), pinza=(.02 + 0*pan, K(t, (0, .5), (.24, .4), (.30, .04), (T1, .04), (T1 + .03, .7), (1.9, .8), (2.5, .5))), gira=180*pulso(t, 2.30, 2.46, 2.86, 3.0)*0, dinas=(1, 1, 1) if t < .26 or t > 4.3 else (1, 0, 1), cola=rc(t, (0, C_G), (1.85, C_G), (2.0, rabo((0, 1.98, -.46), (0, .3, 1)), 'r'), (2.6, rabo((0, 1.98, -.46), (0, .3, 1))), (3.0, rabo((-.10, 1.52, -.10), (0, -.7, .6))), (3.7, C_G)), bigote=(-4 + 16*pan, -6 + 26*pan), rulo=ru, brinca=0.6,
              fx=junta(fx, aviso(t, 1.84, (0, 2.05, .1), .7, 1.1), marca(t, .55, T1 + .5, P1*V(1, 0, 1), .45, 0) if t < 1.5 else marca(t, 2.10, H, (0, 0, D), 1.05, 0), sudor(t, 1.9, 2.6), puff(t, T2, P1, 0, 3, .5, .2), estrella(t, TB, V(-.05, .86, .92), 0, 1.3), ting(t, TB, V(-.05, .9, .95), .9, 0), estrella(t, H, (0, .5, D), 1, 3.0, .30), onda(t, H, (0, 0, D), 1.7, .6, 1.4, 2), grieta(t, H, 4.4, (0, 0, D), 1.1), trozos(t, H, (0, .2, D), 12, 0, tam=1.0, fuerza=3.4, abre=1.6), puff(t, H + .10, (0, .10, D), 0, 14, 1.6, 1.0, 1.0, .45), chispas(t, H, (0, .5, D), 12, 0, 3.6, .7, 1.4), humo(t, H + .14, (0, .5, D), 7, 0, 1.6, 1.1, .9, .05, .35)))


# ================================================================================ MÁGICOS
@clip('Duelo', 4.2, 'Guardia')
def Duelo(t):
    """El sol se clava arriba y en la arena aparece un reloj. La sombra de la cola es la manecilla: tac... tac... Cuando da las doce, desenfunda."""
    H = GOLPES['Duelo'][0]; TI = [.60, 1.0, 1.40, 1.80, 2.20]; T12 = 2.50; ang = K(t, (0, -150), *[q for j, h in enumerate(TI) for q in ((h, -150 + 25*j), (h + .09, -125 + 25*j, 'r'))], (T12, -25), (T12 + .06, 0, 'a')); k = patada(t, H, sube_=.06, baja_=.45); des = K(t, (T12 + .04, 0), (H - .03, 1, 'a'))
    ded = math.sin(t*TAU*3.2)*(1 - sube(t, 2.2, 2.35)); q0 = garra((.440, .800, .060), (-.10, -.55, -.50), (.4, .6, -.5), codo=(1.4, .3, -.3)); tom = garra((.330, .800, .010), (-.10, -.45, -.70), (0, .6, -.6), codo=(1.4, .3, -.2)); ap = mira_a((.300, .800, .560), B0_, k, codo=(1.1, -.7, -.5))
    D_ = mv(t, MG['D'], (.08, .36, tom), (.44, .70, q0), (T12, T12 + .06, tom), (T12 + .07, H - .02, ap), (3.40, 3.80, MG['D'])); I = mv(t, MG['I'], (.10, .45, garra((-.470, .660, .160), (-.15, -.35, .75), (-.4, .8, .3), codo=(1.4, .1, -.5))), (H, H + .10, garra((-.560, .900, .200), (-.5, .5, .5), (.3, .8, 0))), (3.4, 3.8, MG['I'])); w = pulso(t, .30, .40, T12 + .06, T12 + .10); gun = [(1 - w, dict(EN_MANO)), (w, FUNDA)]
    r = .78*K(t, (.15, 0), (.50, 1, 'r'), (H + .30, 1), (H + .55, 0)); ten = pulso(t, .5, .8, T12, H)
    return g_(respira=resp(t, 2.0), cad=(0, -.075 - .03*ten, -.09*k), cadg=(2 - 5*k, 0, 0), pecho=(6 - 14*k, 10, 0), cab=(-5 - 4*k, -8, 0), sombrero=(1.5*ten, 0, 0), parp=(.52*ten + .30*(1 - ten),)*2, ceno=(14, 14), bajo=(.4*ten,)*2, manos=dict(D=D_, I=I), pinza=(.35 + .22*ded if .7 < t < T12 else .04, .35 + .2*math.sin(t*TAU*2.7)*ten), arma=gun, balas=6 if t < H else 5, martillo=ama(t, H, .10), rodillas=.25, cola=rabo((.02*ten + .200*(1 - ten), 1.93, -.20*ten - .12*(1 - ten)), (0, -.25 - .1*ten, 1), (0, .3, -1)), colaf=.45 + .3*ten, luz=1.0 if H - .02 < t < H + .5 else 0.0, bigote=(-4 + 14*k, -6 + 20*k), paja=1.0, rulo=can(t, 4.2, 'susto' if ten > .5 else 'alerta'),
              fx=junta({'FxReloj': dict(p=V(0, .004, 0), g=(0, 0, 0), s=max(.002, 1.5*r)), 'FxAguja': dict(p=V(0, .008, 0), g=(0, ang, 0), s=max(.002, 1.42*r))} if .15 < t < H + .55 else {}, ting(t, .18, (.9, 2.55, -.3), 1.8, 0, .7), *[ting(t, h + .05, V(math.sin(rad(-125 + 25*j))*1.12, .10, math.cos(rad(-125 + 25*j))*1.12), .7, 1 + j % 4, .3) for j, h in enumerate(TI)], franja(t, 1.75, H, (0, 0, 1.0), 0, .78), ting(t, T12 + .05, (0, .2, 1.15), 1.4, 5, .3),
                       {'FxFogon0': dict(p=V(.27, .96, 1.0), g=(0, 0, 40), s=1.6*lim((H + .16 - t)*7)), 'FxRayoG': dict(p=V(.16, .10, .78), g=(0, -5, 0), s=K(t, (H, .4), (H + .05, 1.0, 'd'), (H + .34, .85), (H + .46, .02)))} if H <= t < H + .46 else {}, estrella(t, H, (0, .70, D), 0, 2.8, .34), estrella(t, H + .10, (0, .8, D + .5), 1, 2.0, .3), chispas(t, H, (0, .7, D), 12, 0, 3.4, .6, 1.3), puff(t, H, (.3, 0, 0), 0, 5, .9, .5), puff(t, H, (-.3, 0, 0), 5, 5, .9, .5), humo(t, H + .10, lambda e: boca_(e), 6, 0, .8, 1.1, .5), humito(t, 3.1, 4.0, lambda e: boca_(e), 7)))

@clip('Espejismos', 3.6, 'Guardia')
def Espejismos(t):
    """El calor tiembla y aparecen cuatro iguales a él. Disparan por turno; el último es el de verdad (es el único con sombra)."""
    H = GOLPES['Espejismos']; AN = [58, -58, 30, -30]; P_E = [V(math.sin(rad(a))*2.0, 0, D - math.cos(rad(a))*2.0) for a in AN]; k = patada(t, H[4]); on = pulso(t, .25, .62, 3.0, 3.35); ap = sube(t, .30, .7)
    def fx(e):
        o = {}
        for i, (p, a) in enumerate(zip(P_E, AN)):
            s = lim((t - .30 - .07*i)*4)*(1 - lim((t - H[i] - .22)*4)); ki = patada(t, H[i])
            if s > .01: o[f'FxEspejo{i}'] = dict(p=p + V(.018*math.sin(t*9 + i*2), 0, 0) - V(-math.sin(rad(a)), 0, math.cos(rad(a)))*.09*ki, g=(-7*ki, -a, 1.6*math.sin(t*7 + i)), s=np.ones(3)*max(.002, s*(1 + .02*math.sin(t*13 + 2*i))))
        return o
    boc = lambda i: (lambda e: P_E[i] + ry(rad(-AN[i])) @ V(.32, 1.02, 1.08))
    des = garra((.520, .980, .200), (.10, .85, .35), (-.2, .3, -1), codo=(1.2, -.5, -.3)); D_ = mv(t, MG['D'], (.05, .30, des), (.60, .95, mira_a((.340, .900, .480), B0_, k)), (2.95, 3.35, MG['D'])); I = mv(t, MG['I'], (.05, .30, garra((-.520, .980, .240), (-.2, .85, .35), (.2, .3, -1), codo=(1.2, -.5, -.3))), (.65, 1.0, CINTO), (2.95, 3.35, MG['I']))
    return g_(respira=resp(t, 1.5), cad=(.02*math.sin(t*9)*on, -.05, -.04*k), pecho=(5 - 5*k, 4, 0), cab=(-3 + 3*math.sin(t*2.4)*0, -4, 0), sombrero=(4, 0, 0), parp=(.44, .44), boca=('S', 1), ceno=(10, 10), manos=dict(D=D_, I=I), pinza=(.02, .3), balas=5 if t > H[4] else 6, martillo=ama(t, H[4]), tambor=60*sube(t, H[4] - .10, H[4]), vuelo=.18*campana(t, .4, .3), cola=rc(t, (0, C_G), (.7, rabo((0, 1.92, -.40), (0, -.3, 1))), (3.0, C_G)), bigote=(4, 10), rulo=can(t, 3.6, 'alerta'),
              fx=junta(fx, *[puff(t, .30 + .07*i, p, 3*i, 3, .7, .35, .6) for i, p in enumerate(P_E)], *[linea(t, .72 + .06*i, H[i] - .04, p + (V(0, 0, D) - p)*.5, V(0, 0, D) + (V(0, 0, D) - p)*.45, i) for i, p in enumerate(P_E)], linea(t, 1.9, H[4] - .04, (0, 0, .5), (0, 0, D + .7), 4), *[dispara(t, H[i], i, B0_ + V(0, .1, 0), boc(i), casq=False, tam=1.0, hum=False) for i in range(4)], *[humo(t, H[i] + .22, P_E[i] + V(0, .8, 0), 2, 2*i, 1.0, .7, .5, .06, .3) for i in range(4)], dispara(t, H[4], 5, B0_ + V(0, .1, 0), tam=1.35), ting(t, 1.0, lambda e: en_cab(e, (.15, 1.62, .20)), 1.0, 0), ting(t, 2.30, lambda e: boca_(e), .8, 1), estrella(t, H[4] + .10, B0_ + V(0, .1, 0), 0, 1.7, .3)))

@clip('Manos_arriba', 3.4, 'Guardia')
def Manos_arriba(t):
    """«¡Manos arriba!» Patea el suelo y le hacen caso los cactus: salen tres filas, cada una más cerca de ti... y tú también levantas las manos."""
    H = GOLPES['Manos_arriba']; F = [(0, [(0, .80)]), (1, [(-.34, 1.26), (.34, 1.26)]), (2, [(0, D), (-.72, D - .05), (.72, D - .05)])]; TP = .84; alz = pulso(t, .42, .70, .76, TP); k = campana(t, TP + .03, .12); ma = pulso(t, .18, .42, 2.7, 3.0)
    C = [(H[f], x, z, f) for f, L in F for x, z in L]; pi = dict(PG); pi['I0'] = paso(REST['I0'][0]*1.02, REST['I0'][1]*1.05 + .10*alz, REST['I0'][2], .34*alz, -20*alz)
    arr = garra((.480, 1.240, .200), (.05, 1, .12), (-.1, .1, -1), codo=(1.1, -.5, -.3)); ar2 = garra((-.500, 1.280, .200), (-.08, 1, .15), (0, .2, -1), codo=(1.1, -.5, -.3)); D_ = mv(t, MG['D'], (.14, .42, arr), (2.7, 3.1, MG['D'])); I = mv(t, MG['I'], (.14, .42, ar2), (.86, 1.02, garra((-.520, .960, .420), (.05, .95, .30), (-.2, .3, -1), codo=(1.2, -.5, -.3))), (2.7, 3.1, MG['I']))
    def fx(e):
        o = {}
        for i, (h, x, z, f) in enumerate(C):
            u = t - h; fin = 2.75 + .05*i
            if -.03 < u and t < fin + .25: su_ = K(u, (-.03, 0), (.09, 1.16, 'd'), (.20, .96), (.30, 1.0)) - 1.15*sube(t, fin, fin + .22); o[f'FxCactus{i}'] = dict(p=V(x, -1.12*(1 - min(1.0, max(0, su_))), z), g=(0, 180 + 14*math.sin(i*2.2), 5*math.sin(t*9 + i)*lim(1 - u)), s=np.array([1, max(.4, min(1.18, su_)), 1])*(.95 + .10*(f == 2)*(x == 0)) if su_ > 1 else .95 + .10*(f == 2)*(x == 0))
        return o
    return g_(pies=pi, cad=(-.02*alz + .01, -.06 + .03*alz - .05*k, 0), cadg=(2, 0, -5*alz + 3*k), pecho=(5 - 6*ma + 6*k, 0, 0), cab=(-6 - 4*ma + 8*k, 0, 0), sombrero=(-4 - 6*k, 0, 0), ceno=(12, 12), parp=(.22, .22), boca=('A', 1.0) if .20 < t < .95 else (('S', 1) if t > 1.6 else ('M', 1)), manos=dict(D=D_, I=I), pinza=(.02, .75*ma), balas=6, cola=rc(t, (0, C_G), (.6, rabo((0, 1.98, -.44), (0, .1, 1)), 'r'), (2.7, C_I), (3.1, C_G)), bigote=(8*ma, 12*ma), rulo=can(t, 3.4, 'fiesta', giro=(-20*ma, 0, 0), orejas=(40*ma, 40*ma)),
              fx=junta(fx, onda(t, TP, (-.35, 0, .48), .7, .4, .8, 0), puff(t, TP, (-.35, .02, .48), 0, 5, .7, .3), *[marca(t, h - .52, h, (0, 0, L[0][1]) if f != 2 else (0, 0, D), (.30, .62, 1.0)[f], f) for (f, L), h in zip(F, H)], *[trozos(t, h, (x, .05, z), 4, (3*i) % 12, tam=.55, fuerza=2.0, abre=.6, semi=i) for i, (h, x, z, f) in enumerate(C)], *[puff(t, h, (x, .02, z), (2*i) % 14, 2 + (f == 2), .8, .25, .6) for i, (h, x, z, f) in enumerate(C)], estrella(t, H[2], (0, .5, D), 0, 1.8, .3), chispas(t, H[2], (0, .5, D), 7, 0, 1.8, .5, .9)))

@clip('Espuelas_de_sol', 3.4, 'Guardia')
def Espuelas(t):
    """Zapatea: de las espuelas salen dos ruedas de sol que dan la vuelta y te cierran por los lados. La tercera va derecho."""
    H = GOLPES['Espuelas_de_sol']; T0 = [.60, .80, 1.70]; za = lambda a: max(campana(t, a, .14), 0); z1, z2, z3 = za(T0[0]), za(T0[1]), campana(t, T0[2] - .08, .22)
    def cam(i, u): # recorrido de cada rueda
        if i < 2: s = 1 if i == 0 else -1; a = K(u, (0, 0), (1, 1)); return V(s*(.42 + 1.05*math.sin(math.pi*min(1, a*1.0)**.9)*(1 - a**3)) - s*.42*a**2, .52, .45 + (D - .45)*a**1.15)
        return V(0, .62, .55 + (D + 1.4 - .55)*u)
    dur = [H[0] - T0[0], H[0] - T0[1], (H[1] - T0[2])*(1.4 + D - .55)/(D - .55)]
    def fx(e):
        o = {}
        for i in range(3):
            u = (t - T0[i])/dur[i]
            if 0 <= u < 1.0: p, q = cam(i, u), cam(i, min(1, u + .02)); d = q - p; yaw = math.degrees(math.atan2(d[0], d[2])) if np.linalg.norm(d) > 1e-6 else 0; k = (1.0 if i < 2 else 1.28)*K(u, (0, .2), (.12, 1), (.93, 1), (1, .7 if i < 2 else .1)); o[f'FxRueda{i}'] = dict(p=p*V(1, k, 1), g=(1500*(t - T0[i]), yaw, 0), s=k)
        return o
    pi = dict(PG)
    for n, z in (('D0', z1), ('I0', z2), ('D3', z1*.6), ('I3', z2*.6)): b = PG[n]; pi[n] = dict(b, y=.20*z, z=b['z'] + .10*z, talon=-26*z)
    if z3 > 0: pi['D0'] = dict(PG['D0'], y=.42*z3, z=PG['D0']['z'] + .26*z3, x=PG['D0']['x']*(1 - .4*z3), talon=-48*z3)
    za_ = pulso(t, .3, .5, 1.0, 1.2); D_ = mv(t, MG['D'], (.12, .42, garra((.540, .820, .260), (.40, .25, .80), (-.3, 1, 0))), (2.6, 3.0, MG['D'])); I = mv(t, MG['I'], (.12, .42, garra((-.240, .740, .420), (.70, .40, .30), (0, .6, .8), codo=(1.4, -.2, -.5))), (2.6, 3.0, MG['I']))
    return g_(pies=pi, respira=resp(t, 1.2), cad=(.03*(z2 - z1), -.05 - .04*(z1 + z2) + .02*z3, 0), cadg=(2 - 9*z3, 0, 4*(z1 - z2)), pecho=(4 - 6*z3, 0, -4*(z1 - z2)), cab=(-5 + 5*z3, 0, 5*(z1 - z2)), ceno=(4, 4), parp=(.46, .46), boca=('S', 1), manos=dict(D=D_, I=I), pinza=(.02, .3), sombrero=(-4, 0, 0), cola=rc(t, (0, C_G), (.4, rabo((0, 1.97, -.44), (0, 0, 1)), 'r'), (2.6, C_I), (3.0, C_G)), bigote=(6, 12), rulo=can(t, 3.4, 'fiesta'),
              fx=junta(fx, *[brillos(t, a, (s*.36, .18, .30), 2, 2*j, .16, .35, .04, .8) for j, (a, s) in enumerate(((T0[0], 1), (T0[1], -1)))], *[puff(t, a + .02, (s*.36, .02, .46), 3*j, 3, .6, .2, .5) for j, (a, s) in enumerate(((T0[0], 1), (T0[1], -1), (T0[2] + .05, 1)))], *[linea(t, .12 + .05*j, 1.45, cam(i, .05 + .23*j)*V(1, 0, 1), cam(i, .05 + .23*(j + 1))*V(1, 0, 1), 4*i + j) for i in (0, 1) for j in range(4)], marca(t, .70, H[0], (0, 0, D), .55, 0), franja(t, 1.55, H[1], (0, 0, .62), 0, .72), *[puff(t, T0[i] + dur[i]*q, cam(i, q)*V(1, .04, 1), (5*i + 2*n) % 14, 2, .5, .14, .4) for i in range(3) for n, q in enumerate((.25, .5, .75))], estrella(t, H[0], (0, .6, D), 0, 2.0, .3), chispas(t, H[0], (0, .6, D), 10, 0, 2.6, .5, 1.1), estrella(t, H[1], (0, .7, D), 1, 2.4, .3), chispas(t, H[1], (0, .7, D), 10, 0, 2.8, .5, 1.2), brillos(t, H[1], (0, .8, D), 4, 0, .45, .5, .04, 1.1)))

@clip('Remolino', 3.8, 'Guardia')
def Remolino(t):
    """Gira y gira con el poncho abierto hasta que el poncho levanta un remolino de arena, y te lo manda: subes dando vueltas."""
    H = GOLPES['Remolino'][0]; T0, T1 = .30, 1.42; gy = K(t, (T0, 0), (.70, 300, 'a'), (T1, 1800, 'l'), (1.80, 2160, 'd')); g = gy if t < 1.80 else 0.0; vu = pulso(t, .40, .75, T1, 1.85); X_ = K(t, (.55, 0), (1.0, .8), (H - .5, 1.0), (3.05, 1.0), (3.35, 0)); mar = 1 - pulso(t, 1.80, 1.90, 2.4, 2.7)
    zt = K(t, (.9, .0), (1.45, .45, 's'), (H, D, 's'), (2.7, D), (3.3, D + 1.0)); xt = .34*math.sin((t - 1.3)*4.4)*lim((H - t)*3)*(t > 1.3); P = patea(t, lambda s: (0, 0, K(s, (T0, 0), (.70, 300, 'a'), (T1, 1800, 'l'), (1.80, 2160, 'd')) if s < 1.80 else 2160), .055, alto=.07, desde=T0, hasta=1.80); P = {n: dict(q, giro=q['giro'] if t < 1.8 else REST[n][2]) for n, q in P.items()} if t < 1.85 else dict(PG)
    ab = dict(D=garra((.620, .860, .160), (.80, .20, .40), (-.2, 1, 0), codo=(1, -.2, -.3)), I=garra((-.620, .860, .160), (-.80, .20, .40), (.2, 1, 0), codo=(1, -.2, -.3))); ma = garra((-.300, .940, .600), (.10, .35, 1), (0, 1, -.2), codo=(1.1, -.4, -.5)); D_ = mv(t, MG['D'], (.12, .45, ab['D']), (1.55, 1.85, MG['D'])); I = mv(t, MG['I'], (.12, .45, ab['I']), (1.52, 1.78, ma), (2.6, 3.0, MG['I'])); tam = pulso(t, 1.95, 2.1, 2.5, 2.7)
    def fx(e):
        o = {}; r = 1 + .10*math.sin(t*16)
        if X_ > .02: o['FxTolva0'] = dict(p=V(xt, .01, zt), g=(4*math.sin(t*7), -1100*t, 4*math.cos(t*6)), s=max(.002, X_*(1.0 + .22*tam)))
        if .45 < t < 1.75: o['FxTolva1'] = dict(p=V(0, .01, 0), g=(0, -900*t, 0), s=max(.002, .80*pulso(t, .45, .9, 1.35, 1.75)))
        return o
    return g_(raiz=(0, 0, 0), girar=(0, g, 0), pies=P, cad=(0, -.05 + .02*vu, 0), pecho=(5*(1 - vu), 0, 0), cab=(-4, 0, 0), hombro=1 - sube(t, .15, .5) + sube(t, 1.9, 2.5), vuelo=1.0*vu, parp=(.30 + .4*vu, .30 + .4*vu), boca=('A', .7) if vu > .5 else ('M', 1), manos=dict(D=D_, I=I), pinza=(.02, .6), mareo=0.0, cola=rc(t, (0, C_G), (.5, rabo((0, 1.95, -.36), (0, -.1, 1))), (1.8, rabo((0, 1.95, -.36), (0, -.1, 1))), (2.2, C_G)), colaf=.7, bigote=(12*vu, 20*vu), sombrero=(-1, 0, 0), rulo=can(t, 3.8, 'susto' if vu > .3 else 'alerta', giro=(0, 0, 14*math.sin(t*12)*pulso(t, 1.8, 1.9, 2.6, 2.9)), ojos='cierra' if vu > .5 else 'abre'), brinca=.3,
              fx=junta(fx, franja(t, .60, H, (0, 0, .55), 0, .74), *[puff(t, .55 + .12*q, (.5*math.sin(q*1.9), .03, .5*math.cos(q*1.9)), (2*q) % 14, 2, .8, .3, .5, semi=q) for q in range(9)], *[puff(t, 1.6 + .10*q, (.2*(-1)**q, .03, K(1.6 + .1*q, (1.45, .45), (H, D))), (3*q) % 12, 2, .8, .25, .5) for q in range(5)], trozos(t, H, (0, .1, D), 10, 0, tam=.7, fuerza=3.0, abre=1.0), estrella(t, H, (0, .5, D), 0, 1.4), puff(t, H, (0, .05, D), 0, 10, 1.1, .7, .8, .3)))

@clip('Aliento_de_aji', 3.6, 'Guardia')
def Aji(t):
    """Se come un ají del desierto entero. Le tiembla el bigote, se le encienden los cantos del caparazón... y suelta la llamarada."""
    H = GOLPES['Aliento_de_aji']; T0, T1 = H[0] - .06, 2.46; com = campana(t, .58, .12); cre = K(t, (.70, 0), (1.35, 1), (T0, 1.15), (T1, .25), (2.9, 0)); tem = math.sin(t*50)*pulso(t, .75, 1.0, T0, T0 + .05); so = pulso(t, T0, T0 + .06, T1 - .12, T1); bar = 11*math.sin((t - T0)*5.2)*so; al = pulso(t, 2.62, 2.75, 3.2, 3.4)
    sac = garra((-.200, .640, .420), (.40, -.35, .50), (.1, .7, .6), codo=(1.2, -.2, -.6)); bo = garra((-.160, .960, .470), (.50, .62, -.18), (-.2, .3, 1), codo=(1.1, -.8, -.1)); D_ = mv(t, MG['D'], (.75, 1.05, garra((.500, .640, .240), (.35, .10, .85), (0, 1, 0))), (2.5, 2.9, MG['D'])); I = mv(t, MG['I'], (.08, .26, sac), (.34, .54, bo), (.72, 1.0, garra((-.500, .600, .240), (-.35, .05, .85), (0, 1, 0))), (2.5, 2.68, garra((-.260 + .07*math.sin(t*26), 1.000, .480), (.50, .60, .10), (0, .4, .9), codo=(1.1, -.7, -.2))), (3.15, 3.45, MG['I']))
    def fx(e):
        o = {}
        if .24 < t < .62: o['FxAji'] = dict(p=garra_(e, 'I', (0, .03, .17)), g=(150, 0, 20), s=1.25)
        if t > T0 and t < T1 + .1:
            b = en_cab(e, (0, 1.00, .38)); 
            for i in range(12):
                u = ((t - T0)*2.6 + i/12) % 1.0; nace = t - u/2.6
                if nace < T0 or nace > T1 - .10: continue
                ya = rad(11*math.sin((nace - T0)*5.2) + 13*math.sin(i*2.4)); d = uni(V(math.sin(ya), -.20 + .07*math.sin(i*1.7), math.cos(ya))); o[f'FxLlama{i}'] = dict(p=b + d*(.08 + 1.35*u), g=lleva_a(d) @ rz(i*1.3 + 6*t), s=(.55 + .85*u)*lim((1 - u)*4)*lim(u*12 + .3))
        return o
    ore = lambda e: {f'FxHumo{2*i + j}': dict(p=en_cab(e, (s*(.25 + .30*u), 1.12 + .10*u, .02)), g=(0, 60*u, 30*u), s=(.30 + .55*u)*lim(u*7)*lim((1 - u)*3)) for i, s in enumerate((1, -1)) for j in range(2) for u in [((t*2.4 + .5*j + .25*i) % 1.0)] if .95 < t < T0 + .1}
    return g_(respira=1.8*pulso(t, 1.0, T0 - .1, T0, T0 + .1), cad=(0, -.06 + .03*pulso(t, 1.2, T0 - .1, T0 - .05, T0), .6*0), cadg=(2, 0, .6*tem), pecho=(5 - 14*pulso(t, 1.15, T0 - .10, T0 - .06, T0) + 14*so, bar*.8, .8*tem), cab=(-6 - 10*pulso(t, 1.15, T0 - .10, T0 - .06, T0) + 10*so + 5*com, bar, 1.4*tem), sombrero=(-3 - 16*so - 4*cre, 0, 0), abre=1 + .14*cre*(t < T0), pup=1 - .45*pulso(t, .80, 1.0, T0, T0 + .1), parp=(.40 - .34*pulso(t, .76, .9, T0, T0 + .1) + .34*so,)*2, ceno=(12 if t > T0 else 0,)*2, cejas=((.026*pulso(t, .76, .9, T0, T0 + .1), -22*pulso(t, .76, .9, T0, T0 + .1) + 16*so),)*2, boca=('A', 1.25) if so > .3 else (('O', .7 + .4*com) if .40 < t < .72 else (('M', 1) if t < T0 else ('O', .8) if al > .3 else ('S', 1))), manos=dict(D=D_, I=I), pinza=(.02, .10 if t < .6 else .4), paja=1 - sube(t, .36, .42) + sube(t, 3.2, 3.4), luz=1.0 if 1.0 < t < T1 and (t > 1.36 or math.sin(t*40) > 0) else 0.0, bigote=(26*min(1, cre) + 3*tem, 40*min(1, cre) + 6*tem), cola=rc(t, (0, C_G), (.8, C_I), (1.45, rabo((0, 1.98, -.52), (0, .3, 1))), (T1, rabo((0, 1.90, -.55), (0, 0, 1))), (3.1, C_G)), rulo=can(t, 3.6, 'susto' if .8 < t < 2.5 else 'calma'),
              fx=junta(fx, ore, sudor(t, .9, T0), *[linea(t, .60 + .04*i, T0, (0, 0, .55), (math.sin(rad(a))*2.5, 0, math.cos(rad(a))*2.5), i) for i, a in enumerate((-24, -12, 0, 12, 24))], *[estrella(t, h, (.10*(-1)**i, .6, D), i, 1.0, .2) for i, h in enumerate(H)], *[chispas(t, h, (0, .5, D), 4, 4*(i % 3), 1.6, .45, .8) for i, h in enumerate(H)], *[puff(t, h, (.3*(-1)**i, .02, D), 3*i, 3, .7, .3, .5) for i, h in enumerate(H)], humo(t, T1 + .02, lambda e: en_cab(e, (0, 1.0, .42)), 4, 0, .6, .9, .4)))

@clip('Se_para_el_reloj', 4.2, 'Guardia')
def Se_para(t):
    """Clic: el tiempo se para. Dispara con toda calma seis balas que quedan colgadas en el aire alrededor tuyo... y cierra el reloj."""
    H = GOLPES['Se_para_el_reloj'][0]; TC = .56; TT = [.96, 1.16, 1.36, 1.56, 1.76, 1.96]; ANG = [0, 60, -60, 120, -120, 180]; R1 = .98; HO = [V(math.sin(rad(180 + a))*R1, .62 + .10*math.sin(i*2.1), D + math.cos(rad(180 + a))*R1) for i, a in enumerate(ANG)]; k = patada(t, *TT); n = sum(t >= h for h in TT); i_ = min(n, 5); quiet = pulso(t, TC, TC + .05, H - .02, H)
    j0 = max(0, n - 1); w = sube(t, TT[i_] - .16, TT[i_] - .04) if n < 6 else 1; obj = HO[j0]*(1 - w) + HO[i_]*w if n else HO[0]
    sac = garra((-.200, .640, .420), (.40, -.35, .50), (.1, .7, .6), codo=(1.2, -.2, -.6)); mue = garra((-.340, .960, .520), (.25, .55, .55), (-.3, .6, -.4), codo=(1.2, -.6, -.3)); D_ = mv(t, MG['D'], (.70, .90, mira_a((.380, .920, .440), obj, k)), (2.05, 2.30, garra((.480, .860, .330), (.30, .75, .35), (-.3, .2, -1), codo=(1.1, -.6, -.4))), (3.4, 3.8, MG['D'])); I = mv(t, MG['I'], (.06, .24, sac), (.30, .50, mue), (3.2, 3.6, MG['I']))
    def fx(e):
        o = {}
        for i in range(6):
            a = TT[i]; h = HO[i]
            if t < a: continue
            b = recuerda(e, ('q', i), t, a, lambda: boca_(e)); u = (t - a)/.10; c = V(0, .62, D); d = uni(c - h)
            if t - a < .10: o[f'FxFogon{i % 2}'] = dict(p=b, g=lleva_a(h - b) @ rz(1.3*i), s=.8*(1.15 - 6*(t - a)))
            if t < H: v = min(1, u); q = lim((t - a - .08)*6); o[f'FxBala{i}'] = dict(p=b*(1 - v) + (h + V(0, .012*math.sin(t*5 + i), 0))*v, g=mezcla_giro(lleva_a(h - b), lleva_a(d), q) @ rz(1.2*t), s=.95)
            else:
                v = (t - H)/.075
                if v < 1: o[f'FxBala{i}'] = dict(p=h*(1 - v) + c*v, g=lleva_a(d), s=1.0)
        return o
    ab = K(t, (.40, 0), (TC, 1, 'r'), (H - .06, 1), (H, 0, 'a')); hor = 11.92 + .5*lim((t - 0)*1)*0 + (0 if t < H else (t - H)*3)
    return g_(respira=.2, cad=(0, -.05, 0), pecho=(3 - 4*k, 4, 0), cab=(-3, -6 + 8*math.sin(t*1.7)*quiet, 4*quiet), mira=(-8*pulso(t, .3, .5, .8, .9) - 10*pulso(t, 2.2, 2.4, H, H + .2), -6), sombrero=(2, 0, 0), ceno=(4, 4), parp=(.46, .40), cejas=((-.002, 6), (.014, -6)), boca=('S', 1), manos=dict(D=D_, I=I), pinza=(.02, .06), balas=6 - n if t < 3.6 else 6, tambor=60*sum(sube(t, h - .09, h) for h in TT), martillo=max(ama(t, h, .08) for h in TT), reloj=dict(lugar=en('I', (.02, .10, .17), (-36, 6, 0), s=1.25*pulso(t, .20, .30, 3.2, 3.4)), abre=ab, hora=hor) if .20 < t < 3.4 else None, cola=rc(t, (0, C_G), (.6, rabo((.04, 1.92, -.42), (0, -.25, 1))), (3.3, C_G)), colaf=.9, brinca=1 - quiet, bigote=(2, 6), rulo=perro(giro=(-6, 0, 8), menea=20, orejas=(20, 30), boca=.9) if quiet > .5 else can(t, 4.2, 'alerta'),
              fx=junta(fx, ting(t, TC, lambda e: e._en('reloj')[1]((0, .1, .05)), 1.2, 0), {'FxReloj': dict(p=V(0, .004, D), g=(0, 30*math.floor(t*2)*0, 0), s=1.12*K(t, (TC, .002), (TC + .16, 1, 'r'), (H, 1), (H + .12, .002)))} if TC < t < H + .12 else {}, *[linea(t, a + .10, H - .02, HO[i]*V(1, 0, 1), V(0, 0, D), i, .92) for i, a in enumerate(TT)], *[ting(t, a + .12, HO[i], .6, 1 + i % 5, .3) for i, a in enumerate(TT)], ting(t, H, lambda e: garra_(e, 'I', (0, .1, .17)), 1.2, 0), estrella(t, H + .07, (0, .62, D), 0, 2.4, .32), *[{f'FxImpacto{j}': dict(p=V(.14*math.sin(j*1.6), .62 + .12*math.cos(j*1.6), D), g=(90*j, 50*j, 200*(t - H)), s=(1.0 + 2*(t - H))*lim((H + .32 - t)*6))} for j in range(4) if H + .07 <= t < H + .32], onda(t, H + .07, (0, 0, D), 1.3, .5, .9, 1), chispas(t, H + .07, (0, .6, D), 12, 0, 2.8, .5, 1.2), puff(t, H + .07, (0, .03, D), 0, 8, .9, .5)))

@clip('Septimo_tiro', 5.0, 'Guardia')
def Septimo(t):
    """Seis tiros al suelo, uno por punta, y cuenta en voz alta. «Seis.» El revólver queda vacío y todos respiran. Siete."""
    H = GOLPES['Septimo_tiro']; H7 = H[6]; RH = .92; AH = [210, 270, 330, 30, 90, 150]; C = [V(math.sin(rad(a))*RH, .012, D + math.cos(rad(a))*RH) for a in AH]; k = patada(t, *H[:6]); n = sum(t >= h for h in H[:6]); i = min(n, 5); j0 = max(0, n - 1); w = sube(t, H[i] - .20, H[i] - .06) if n < 6 else 1; obj = C[j0]*(1 - w) + C[i]*w if n else C[0]; enc = pulso(t, 2.52, 2.68, 3.02, 3.14); sac = pulso(t, 2.26, 2.34, 2.50, 2.60); car = pulso(t, 2.95, 3.12, H7 - .02, H7); k7 = patada(t, H7, sube_=.05, baja_=.5)
    vac = garra((.340, .960, .500), (.10, -.55 + .3*math.sin(t*50)*sac, .70), (0, .8, .5), codo=(1.1, -.6, -.4)); en1 = garra((.580, .860, .330), (.55, .25, .60), (-.4, .9, 0), codo=(1.1, -.5, -.5)); D_ = mv(t, MG['D'], (.20, .48, mira_a((.340, .960, .460), obj, k)), (2.18, 2.34, vac), (2.48, 2.66, en1), (4.2, 4.6, MG['D'])); I = mv(t, MG['I'], (.10, .40, CINTO), (2.48, 2.66, garra((-.580, .860, .330), (-.55, .25, .60), (.4, .9, 0), codo=(1.1, -.5, -.5))), (3.05, 3.25, garra((-.300, 1.260, .160), (.45, .72, .25), (-.7, .2, .3), 'cabeza', codo=(1.4, .3, .1))), (4.2, 4.6, MG['I']))
    def fx(e):
        o = {}
        for j in range(6):
            a = H[j]; fin = H7 + .10
            if t > a + .07 and t < fin: o[f'FxPunto{j}'] = dict(p=C[j], g=(0, 60*t, 0), s=1.15*K(t - a - .07, (0, .2), (.10, 1.3, 'd'), (.22, 1.0))*(1 + .10*math.sin(t*14 + j))*(1 + .35*car))
            if a <= t < a + .85: u = (t - a)/.85; o[f'FxNum{j + 1}'] = dict(p=C[j] + V(0, .50 + .28*u, 0), g=(0, -30, 0), s=.95*K(u, (0, .3), (.14, 1.15, 'd'), (.28, 1), (.8, 1), (1, .002)))
            b = H[j + 1] if j < 5 else H[5] + .12
            if t > b and t < fin: p, q = C[j], C[(j + 1) % 6]; L = float(np.linalg.norm(q - p)); u = lim((t - b)*7); o[f'FxLado{j}'] = dict(p=p, g=(0, math.degrees(math.atan2(q[0] - p[0], q[2] - p[2])), 0), s=max(.002, L*u))
        if H7 - .30 < t < H7 + .5: u = (t - H7 + .30)/.8; o['FxNum7'] = dict(p=V(0, 2.25, .15), g=(0, -30, 0), s=1.6*K(u, (0, .2), (.12, 1.2, 'd'), (.22, 1), (.8, 1), (1, .002)))
        if H7 + .06 <= t < H7 + .62: u = (t - H7 - .06)/.56; o['FxSeptimo'] = dict(p=V(0, .01, D), g=(0, 50*u, 0), s=(.55 + .62*(1 - (1 - u)**3))*lim((1 - u)*3.2))
        return o
    TA = rabo((.0, 2.02, -.30), (0, -.42, 1), (0, .3, -1)); TB = rabo((.0, 1.88, .02), (0, -.75, 1.0), (0, .3, -1))
    return g_(respira=resp(t, 1.5), cad=(0, -.06 - .05*car, -.07*k7), cadg=(2 - 4*k7, 0, 0), pecho=(7 - 4*k - 8*enc + 8*car - 10*k7, 6, 0), hombros=((0, .05*enc, 0), (0, .05*enc, 0)), cab=(-1 - 6*enc + 4*sac + 1*car, -6, 9*enc), sombrero=(-1 - 2*car - 10*k7, 0, 0), mira=KV(t, (0, (0, -10)), (2.2, (0, -12)), (2.35, (14, -18)), (2.55, (0, 0))), ceno=(12*(1 - enc),)*2, parp=(.36 + .10*enc + .12*car, .36 - .08*enc + .12*car), cejas=((-.004 + .012*enc, 14 - 12*enc), (-.004 + .034*enc, 14 - 28*enc)), boca=('A', .75) if any(0 <= t - h < .16 for h in H) else (('O', .8) if 2.55 < t < 2.9 else ('S', 1) if t > 2.9 else ('M', 1)), manos=dict(D=D_, I=I), pinza=(.02, .25 + .4*enc), balas=6 - n if t < 4.7 else 6, tambor=60*sum(sube(t, h - .10, h) for h in H[:6]), martillo=max([ama(t, h, .09) for h in H[:6]] + [campana(t, 2.40, .05)]), bigote=(8*enc - 4*car, 14*enc), luz=1.0 if 3.05 < t < H7 + .5 else 0.0, luzt=1.0 if 3.0 < t < H7 + .3 else 0.0, cola=rc(t, (0, C_G), (.5, C_I), (2.9, C_I), (3.12, TA, 'r'), (3.28, TB, 's'), (H7, TB), (H7 + .06, rabo((0, 2.02, -.42), (0, .15, 1)), 'd'), (4.3, C_G)), colaf=.4 + .5*car, rulo=can(t, 5.0, 'alerta' if t < 2.4 else ('susto' if t < H7 + .2 else 'fiesta')),
              fx=junta(fx, *[dispara(t, h, j, C[j], tam=.95) for j, h in enumerate(H[:6])], *[puff(t, h + .08, C[j], (2*j) % 12, 2, .6, .18, .45) for j, h in enumerate(H[:6])], puff(t, 2.40, (.40, .85, .90), 12, 1, .3, .03, .3), marca(t, 2.62, H7, (0, 0, D), RH*1.02, 0), brillos(t, 3.06, lambda e: punta_(e), 4, 0, .20, .35, .04, .9), dispara(t, H7, 7, V(0, .1, D), punta_, tam=1.9, fog=.6, casq=False, impacto=False), onda(t, H7 + .06, (0, 0, D), 1.9, .65, 1.6, 1), onda(t, H7 + .14, (0, 0, D), 1.2, .5, 1.0, 0), grieta(t, H7 + .06, 4.75, (0, 0, D), 1.2), trozos(t, H7 + .06, (0, .1, D), 12, 0, tam=1.0, fuerza=3.4, abre=1.5), puff(t, H7 + .06, (0, .03, D), 0, 14, 1.4, 1.0, .9, .3), chispas(t, H7 + .06, (0, .5, D), 12, 0, 3.6, .7, 1.4), estrella(t, H7 + .06, (0, .4, D), 0, 2.6, .3), humito(t, 3.75, 4.6, lambda e: punta_(e), 7, .5)))

# ------------------------------------------------------------------------------ la rabieta
@clip('Rabieta', 6.0, 'Guardia')
def Rabieta(t):
    """Alguien le hizo un hoyo nuevo al sombrero. «¡MI SOMBRERO! ¿¡Quién fue!?» Rulo te señala. Tres descargas, cada una más grande; clic, clic... y la cola. Al final Rulo lo calma."""
    H = GOLPES['Rabieta']; TI = H[:9]; k = patada(t, *TI, sube_=.03, baja_=.10); n = sum(t >= h for h in TI); vis = pulso(t, .10, .25, .88, 1.02); fur = pulso(t, .95, 1.10, 4.3, 4.7); tem = math.sin(t*52)*fur; clc = max(campana(t, 3.80, .05), campana(t, 3.96, .05)); cal = pulso(t, 4.95, 5.15, 5.65, 5.85); kt = patada(t, H[9], baja_=.4)
    XT = [-.10, .16, -.62, .04, .64, -.86, -.26, .34, .92]; dst = [V(x, .58 if abs(x) < .3 else .04, D + .05*(-1)**j) for j, x in enumerate(XT)]; i = min(n, 8); j0 = max(0, n - 1); w = sube(t, TI[i] - .08, TI[i] - .02) if n < 9 else 1; obj = dst[j0]*(1 - w) + dst[i]*w if n else dst[0]
    som_ = garra((-.300, 1.290, .100), (.45, .60, .10), (-.7, .3, .3), 'cabeza', codo=(1.3, .2, -.1)); ver = garra((-.330, .700, .420), (.30, .10, .80), (-.3, .9, .1), codo=(1.3, -.1, -.4)); en_i = en('pecho', (-.10, .640, .640), (-58, 14, 0)); en_c = en('cabeza', tuple(PC.COP), (-1, 0, 0)); a_, b_ = pulso(t, .20, .26, .98, 1.10), 0
    so = (-1 - 26*campana(t, .06, .10), 0, 8*campana(t, .06, .10)) if t < .16 or t > 1.12 else [(1 - a_, en_c), (a_, en_i)]
    D_ = mv(t, MG['D'], (1.30, 1.62, mira_a((.350, .860, .480), obj, k)), (3.62, 3.76, garra((.340, .940, .500), (.10, .10 + .4*math.sin(t*40), .80), (0, 1, 0))), (4.55, 4.90, garra((.480, .660, .300), (.2, -.1, 1), (0, 1, 0))), (5.6, 5.9, MG['D'])); I = mv(t, MG['I'], (.06, .20, som_), (.26, .44, ver), (.86, 1.08, som_), (1.16, 1.40, garra((-.540, 1.020, .260), (-.2 + .2*math.sin(t*20), .9, .3), (.2, .3, -1), codo=(1.2, -.5, -.3))), (4.70, 5.05, lib((-.02, .16, .02), (.35, -.70, -.45), (-.6, .3, -.5), (1.4, .3, -.4), 'rulo')), (5.62, 5.9, MG['I']))
    if 1.02 < t < 1.55: ru = can(t, 6.0, 'alerta', giro=(-4, 24, 10), orejas=(-20, 96), cejas=(.006, -10), boca=.3)          # con la orejita te acusa: fue él
    elif t < 1.02: ru = can(t, 6.0, 'susto')
    elif t < 4.6: ru = can(t, 6.0, 'alerta', giro=(-6, 8*math.sin(t*9), 6*math.sin(t*11)), boca=.3 + .6*abs(math.sin(t*14)), lengua=.002)          # ladra
    else: ru = can(t, 6.0, 'fiesta' if t > 5.1 else 'calma')
    ore = lambda e: {f'FxHumo{2*i + j}': dict(p=en_cab(e, (s*(.25 + .30*u), 1.12 + .10*u, .02)), g=(0, 60*u, 30*u), s=(.32 + .6*u)*lim(u*7)*lim((1 - u)*3)) for i, s in enumerate((1, -1)) for j in range(2) for u in [((t*2.4 + .5*j + .25*i) % 1.0)] if 1.05 < t < 1.75}
    G_ = [(1.8, [0, 1]), (2.6, [2, 3, 4]), (3.2, [5, 6, 7, 8])]
    return g_(respira=resp(t, 1.0), cad=(0, -.055 + .02*vis - .03*k, -.02*k), cadg=(2, 0, .9*tem), pecho=(6 - 4*vis - 5*k - 5*kt + 6*cal, 6 - 10*cal, 1.2*tem), cab=(-4 + 13*vis - 5*campana(t, 1.10, .15) - 3*cal, -4*(1 - cal) - 16*cal, 1.8*tem + 5*cal), sombrero=so, mira=(-6*vis - 14*cal, -10*vis - 6*cal), abre=1 + .20*vis + .16*fur, pup=1 - .50*max(vis, fur*.9), parp=(.30 - .24*max(vis, fur) + .16*cal,)*2, ceno=(16*fur,)*2, cejas=((.030*vis - .004*fur, 15*(1 - vis) + 9*fur - 34*vis - 18*cal),)*2, feliz=(1.0*(5.3 < t < 5.7),)*2, boca=('A', 1.05 + .15*math.sin(t*32)) if (.45 < t < 1.75) or 2.0 < t < 3.6 else (('O', 1.0) if t < .45 else ('S', 1) if t > 4.9 else ('M', 1)), manos=dict(D=D_, I=I), pinza=(.02, .08 if t < 1.1 else .5), balas=max(0, 6 - n) if t < 4.9 else 6, tambor=60*sum(sube(t, h - .06, h) for h in TI) + 60*(sube(t, 3.78, 3.83) + sube(t, 3.94, 3.99)), martillo=max([ama(t, h, .06) for h in TI] + [clc]), luz=1.0 if 1.0 < t < 4.6 and (t > 1.3 or math.sin(t*40) > 0) else 0.0, luzt=1.0 if 4.1 < t < 4.6 else 0.0, bigote=(20*vis + 14*fur + 3*tem, 34*vis + 26*fur + 5*tem),
              cola=rc(t, (0, C_G), (.25, rabo((0, 2.0, -.50), (0, .4, 1)), 'r'), (1.0, rabo((0, 2.0, -.50), (0, .4, 1))), (1.3, C_G), (4.02, C_G), (4.28, rabo((0, 1.90, .02), (0, -.72, 1), (0, .3, -1)), 'r'), (H[9], rabo((0, 1.90, .02), (0, -.72, 1), (0, .3, -1))), (H[9] + .06, rabo((0, 2.02, -.42), (0, .1, 1)), 'd'), (5.2, C_I), (5.7, C_G)), colaf=.6, rulo=ru, brinca=1.3,
              fx=junta(ting(t, .05, (.10, 1.75, .28), 1.0, 0, .3), aviso(t, .42, (0, 2.10, .1), .7, 1.4), ore, *[marca(t, h - .55, L_ and TI[L_[-1]], (0, 0, D), (.45, .85, 1.18)[q], q) for q, (h, L_) in enumerate(G_)], *[dispara(t, h, j, dst[j], tam=1.0, hum=j % 2 == 0, fog=.85) for j, h in enumerate(TI)], *[puff(t, h + .08, dst[j]*V(1, 0, 1), (2*j) % 14, 2, .7, .2, .45) for j, h in enumerate(TI)], *[trozos(t, h + .08, dst[j]*V(1, 0, 1), 3, (3*j) % 12, tam=.5, fuerza=2.0, abre=.5, dura=.6, semi=j) for j, h in enumerate(TI)], marca(t, 3.86, H[9], (0, 0, D), .60, 0) if t > 3.6 else {}, ting(t, 4.20, lambda e: punta_(e), 1.0, 1), dispara(t, H[9], 9, V(0, .55, D), punta_, tam=1.7, fog=.65, casq=False), estrella(t, H[9] + .08, (0, .6, D), 1, 2.6, .3), onda(t, H[9] + .08, (0, 0, D), 1.5, .6, 1.2, 2), chispas(t, H[9] + .08, (0, .6, D), 12, 0, 3.0, .6, 1.3), grieta(t, H[9] + .08, 5.7, (0, 0, D), .9), corazones(t, 5.15, lambda e: rulo_(e, (0, .20, 0)), 4, .1, .8, .32, .7)))


# ------------------------------------------------------------------------------ hornear
def _uno(m, n):
    a = Pistolero(m); r = Resortes(a); f, T, _ = CLIPS[n]; hornear(m, r, n, T, f); nm, Tr, g, fps = m.clips.pop(); mal = {}
    if os.environ.get('MIDE'):          # a qué pinza no le alcanzó el brazo
        for i in range(int(T*15)):
            a.resolver(f(i/15), i/15); [mal.setdefault(l, []).append((round(i/15, 2), round(a.falta[l], 2))) for l in 'DI' if a.falta[l] > .06]
        if mal: print(n, {l: (len(v), max(v, key=lambda q: q[1])) for l, v in mal.items()}, flush=True)
    return nm, Tr, [g(i/fps) for i in range(int(round(Tr*fps)) + 1)], fps
def animar(m, solo=None, procesos=4):
    """Hornea los clips repartidos entre varios procesos (fork) y los deja en m.clips en su orden."""
    PC.COP = m.piezas['Sombrero']['pivote'].copy(); N = [n for n in CLIPS if solo is None or n in solo]; peso = sorted(N, key=lambda n: -CLIPS[n][1]); G = [[] for _ in range(max(1, min(procesos, len(N))))]; W = [0.0]*len(G)
    for n in peso: i = W.index(min(W)); G[i].append(n); W[i] += CLIPS[n][1] + 2.5
    d = tempfile.mkdtemp(); H = []
    for i, L in enumerate(G):
        pid = os.fork()
        if pid == 0:
            try: pickle.dump([_uno(m, n) for n in L], open(f'{d}/{i}', 'wb'), protocol=4); os._exit(0)
            except BaseException: import traceback; traceback.print_exc(); os._exit(1)
        H.append(pid)
    mal = [os.waitpid(p, 0)[1] for p in H]; assert not any(mal), 'un clip falló'; R = {}
    for i in range(len(G)):
        for nm, Tr, out, fps in pickle.load(open(f'{d}/{i}', 'rb')): R[nm] = (nm, Tr, (lambda t, out=out, Tr=Tr: out[min(len(out) - 1, int(round(t/Tr*(len(out) - 1))))]), fps)
    m.clips += [R[n] for n in N]
