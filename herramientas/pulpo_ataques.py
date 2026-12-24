"""Los ataques del Pulpo vanidoso: ocho físicos y ocho mágicos (uno por brazo), más el berrinche cuando se enfurece.

Todos salen de lo mismo: un señor que se adora, con ocho brazos, un espejo, una peluca con barco y un público que solo ve él.

  Físicos   Abanico       tres cortes con las navajas del abanico; el último las lanza
            Cachetadas    tira todo al aire, ocho cachetadas, una por brazo, y ataja todo sin mirar
            Pirueta       vuelta de bailarina con los ocho brazos abiertos; la peluca frena después que él
            Andanada      baja la cabeza y el velero de la peluca dispara tres andanadas de perlas
            Cambio_look   mete al rival en una nube de peinetas y tijeras: sale con peluca y boca pintada
            Falda         salta, se abre como un paraguas y se lo come con la falda
            Peinazo       el peine de espina va y vuelve, y pega las dos veces
            Espejazo      un espejazo en la cabeza... ¡y revisa si se rayó el espejo!
  Rabia     Berrinche     se le cae la peluca: silencio, rojo de la cabeza a las puntas, anillos azules y pataleta de ocho brazos
  Mágicos   Devuelve      le tiran un hechizo; lo recibe en el espejo sin mirar, lo arregla y lo devuelve por tres
            Salon         seis espejos de pie encierran al rival y un rayo rebota de uno en otro
            Beso          tres besos de tinta, cada uno más grande
            Hipnosis      anillos de colores, el rival camina solo hasta la cachetada
            Perfume       "Agua de Pulpo": la nube se junta en una calavera enamorada
            Autografo     la pluma le firma el piso debajo de los pies y la firma revienta
            Reflejos      salen tres reflejos suyos del espejo y cada uno pega la suya
            Ovacion       se prende el foco, saluda, y le llueven rosas con espinas (al rival)

El segundo de cada golpe está en GOLPES: la animación, el video, el sonido y el juego lo leen de ahí. Todo lo que cae avisa antes en el suelo.
"""
import math
import numpy as np
from prismas import *
import pulpo_clips as PC
from pulpo_clips import *
from pulpo_efectos import TRAZOS
from pulpo import NOM
from actor import _lista

Fr = lambda *k: [q/30 for q in k]
GOLPES = dict(Abanico=Fr(13, 24, 43), Cachetadas=Fr(18, 24, 30, 35, 40, 45, 50, 55, 68), Pirueta=Fr(26, 34, 42), Andanada=Fr(40, 46, 52), Cambio_look=Fr(15, 32, 42, 52, 62, 72), Falda=Fr(39, 51, 61, 71, 80), Peinazo=Fr(24, 39), Espejazo=Fr(24),
              Berrinche=Fr(54, 60, 66, 72, 78, 88), Devuelve=Fr(66, 70, 74), Salon=[(40 + 4*i)/30 for i in range(7)] + Fr(80), Beso=Fr(33, 41, 50), Hipnosis=Fr(93), Perfume=Fr(56, 66, 76, 86), Autografo=Fr(84), Reflejos=Fr(57, 66, 75, 88), Ovacion=[(48 + 5*i)/30 for i in range(8)])
def hoja(psi, e=0.0, roll=0.0):
    """Algo largo (su +y) apuntando a psi grados del frente (+ hacia x) y e grados hacia arriba."""
    return ry(rad(psi)) @ rx(rad(90 - e)) @ ry(rad(roll))
def dirp(psi, R=1.0, y=0.0, z=0.0): return V(math.sin(rad(psi))*R, y, math.cos(rad(psi))*R + z)
def aire_arco(t, a, b, L0, L1, alto, vueltas=(0, 0, 0)):
    """Una cosa tirada al aire (medidas del cuerpo): sube, da vueltas y vuelve justo a la mano."""
    u = lim((t - a)/(b - a)); p = np.asarray(L0['p'], float)*(1 - u) + np.asarray(L1['p'], float)*u + V(0, 4*alto*u*(1 - u), 0); return cu(tuple(p), mezcla_giro(mat(L0['g']), mat(L1['g']), u) @ giro(*(360*x*u for x in vueltas)))
def w_(q, w): return [(1 - w, None), (w, q)]
def mez(A, B, w): return A if w <= 0 else (B if w >= 1 else [(q[0]*(1 - w), q[1]) for q in _lista(A)] + [(q[0]*w, q[1]) for q in _lista(B)])
def coqueto(t, a, T): return pulso(t, a, a + .20, T - .35, T - .08)

# ------------------------------------------------------------------------------ físicos
T_ABA_ = 2.5
def p_abanico(t):
    """Corte, revés y, con el abanico arriba, un latigazo que suelta cinco navajas. Los ojos, casi todo el rato, en el espejo."""
    psi = K(t, (0, -34), (.22, -116, 'd'), (.30, -124), (.46, 62, 'a'), (.56, 80, 'd'), (.67, 82), (.83, -70, 'a'), (.95, -92, 'd'), (1.12, -60), (2.5, -34)); el = K(t, (0, 40), (.24, 14), (.46, -4), (.62, 16), (.83, -2), (1.0, 20), (1.12, 60)); gu = pulso(t, .02, .22, 1.62, 1.95); h1, h2, h3 = campana(t, .433, .10), campana(t, .80, .10), campana(t, 1.32, .12); co = coqueto(t, 1.80, 2.5)
    A = cu(tuple(dirp(psi, 1.02, .86 + .14*lim(el/40), .12)), hoja(psi, el, 0)); ARR = cu((-.52, 1.86, -.10), hoja(-10, 112, 0)); TIR = cu((-.16, 1.18, 1.10), hoja(0, -6, 0))
    ab = ABA_G if t <= 0 else mv(t, ABA_G, (.02, .22, A), (.98, 1.18, ARR), (1.24, 1.335, TIR), (1.62, 1.95, abanica(t, 1.6, 1.3, ABA_G))) if (t < .22 or t > .98) else A
    tw = .30*psi*gu*(t < 1.05) - 10*pulso(t, 1.0, 1.16, 1.24, 1.32) + 8*h3; z = K(t, (.24, 0), (.44, .30), (.70, .28), (.82, .42), (1.12, .10), (1.33, .40, 'a'), (1.60, .36), (2.0, 0))
    r0 = V(-.16, 1.22, 1.62); nav = {}
    for i in range(5):
        a = (i - 2)*11.0; u = (t - 1.30)/.42; d = dirp(a, 1, -.13)
        if 0 <= u <= 1: nav[f'FxNavaja{i}'] = dict(p=r0 + d*(2.7*u) + V(0, 0, 0), g=mirando(d) @ rz(rad(720*u + 40*i)), s=1.35*lim(u*12)*lim((1 - u)*5))
    return g_(abanico=ab, abre_ab=K(t, (0, 1), (.20, .12), (.36, .15), (.44, 1.0), (.62, .85), (.80, 1.0), (1.02, 1), (1.18, .35), (1.33, 1.0, 'a'), (2.5, 1)), base=(0, -.06 - .05*(h1 + h2 + h3) + .05*pulso(t, 1.0, 1.16, 1.24, 1.30), .04 + z), baseg=(5 + 7*(h1 + h2) + 14*h3 - 8*pulso(t, 1.0, 1.18, 1.24, 1.31), tw, -.04*psi*gu), cuello=(2, -.4*tw, 0), cab=(-4 - 6*(h1 + h2) + 4*h3, 14*pulso(t, .05, .2, .95, 1.1) - .3*tw + 14*co, 3*co), mira=(30*pulso(t, .1, .2, 1.0, 1.1) + 24*co, 0), parp=(.20 + .14*co, .20 + .14*co), ceno=(16*(1 - co), 16*(1 - co)), cejas=((.02, 4), (.03, -4)), boca=10*(h1 + h2) + 24*h3 + 3*co, beso=0, aplasta=1 - .04*(h1 + h2 + h3),
              brazos=dict(D0=mv(t, B_G['D0'], (.10, .30, piso(.62, 1.05, (.5, -.1, 1))), (1.7, 2.1, B_G['D0'])), I0=mv(t, B_G['I0'], (.10, .30, piso(-.40, 1.08, (-.4, -.1, 1))), (1.7, 2.1, B_G['I0'])), I1=toma('Abanico', -.03, 200, giro=-1, r=.02, fija=.93)), camaron=dict(mira=(0, -8), brazos=((60 + 70*(h1 + h2 + h3), 30), (60 + 70*(h1 + h2 + h3), 30)), corta=.4 + .6*(h1 + h2 + h3)), viento=.5 + 1.4*(h1 + h2 + h3),
              fx=junta(tajo(t, .37, .60, -10 + 60*(t - .433), 1.66, .84, .30, False, 4, 0), tajo(t, .74, .98, -60*(t - .80), 1.70, .82, .40, True, -6, 1), estrella(t, .433, V(-.18, .74, 1.66), 0, 1.0, .22), estrella(t, .80, V(-.14, .72, 1.66), 1, 1.1, .22), estrella(t, 1.433, V(0, .72, 1.95), 2, 1.5, .26), chispas(t, 1.433, V(0, .75, 1.95), 8, 0, 2.6, .55, 1.0, .9), nav, polvo(t, .44, V(0, .02, .7), 0, 3, .4, .7, .4), polvo(t, .81, V(0, .02, .8), 3, 3, .4, .7, .4)))

ORDEN = ('D0', 'I0', 'D1', 'I1', 'D2', 'I2', 'D3', 'I3'); T_CAC = 3.4; GIRO_C = dict(D0=0, I0=0, D1=-14, I1=14, D2=-34, I2=34, D3=-52, I3=52)
def cachetada(t, th, s, fuerza=1.0, z=1.70, y=.72, k=0):
    """Un brazo que carga atrás, cruza la cara del rival en th y sigue de largo. Devuelve (brazo, cuánto manda)."""
    p = KV(t, (th - .30, (s*.95, .80, .55)), (th - .13, (s*1.30, 1.30 + .10*(k % 2), .60)), (th - .085, (s*1.34, 1.32, .62)), (th, (s*.04, y, z + .06), 'a'), (th + .07, (-s*.72, y + .16, z - .28), 'd'), (th + .16, (-s*.70, y + .20, z - .42)), (th + .40, (-s*.10, .70, .90))); q = sube(t, th - .10, th + .07)
    d = uni(V(s*.7, .35, .3)*(1 - q) + V(-s*.95, .15, .25)*q); return br(p, tuple(d), 10.6, en='cuerpo', rizo=8 + 16*(1 - q), eje=(0, s*.9, .2), sal=(1, .35, 0), fija=.97, onda=.0), pulso(t, th - .32, th - .15, th + .15, th + .40)
def p_cachetadas(t):
    """Tira el espejo, el abanico, el peine y el perfume al aire. Ocho cachetadas, una por brazo, cada vez más rápido; se sopla la punta,
    da la última con dos juntas y ataja las cuatro cosas sin mirar."""
    H = GOLPES['Cachetadas']; b = {}; gi = 0.0; sac = 0.0
    for i, n in enumerate(ORDEN):
        s = 1 if n[0] == 'D' else -1; q, w = cachetada(t, H[i], s, z=1.62 - .10*(i > 5), k=i); A = B_G[n]
        if n in ('D1', 'I1', 'D2', 'I2'): A = mv(t, T_ESP if n == 'D1' else T_ABA if n == 'I1' else T_PEI if n == 'D2' else T_PER, (.22, .34, aire((s*1.05, 1.10, .30 - .4*(n[1] == '2')), (s, .4, .1), 9, rizo=24)), (2.42, 2.68, B_G[n]))
        b[n] = mez(A, q, w); gi += -s*20*campana(t, H[i], .10) + GIRO_C[n]*campana(t, H[i] - .01, .11)*.8; sac += campana(t, H[i], .07)
    f = H[8]
    for n in ('D0', 'I0'): s = 1 if n[0] == 'D' else -1; q, w = cachetada(t, f, s, z=1.72, y=.78); b[n] = mez(b[n], q, w) if t > H[1] + .3 else b[n]
    fi = campana(t, f, .12); sop = pulso(t, 1.98, 2.03, 2.10, 2.16)*0; carg = pulso(t, 1.95, 2.12, 2.18, 2.27); at = pulso(t, 2.45, 2.62, 3.05, 3.3); L = [(ESP_G, 1.95, (0, 1, 1)), (ABA_G, 1.65, (1, 0, 2)), (PEI_G, 1.80, (2, 0, 1)), (PER_G, 1.55, (1, 1, 0))]
    ob = [dict(q) if t < .24 or t > 2.62 else aire_arco(t, .24 + .02*i, 2.62 - .02*i, q, q, al, v) for i, (q, al, v) in enumerate(L)]
    return g_(espejo=ob[0], abanico=ob[1], peine=ob[2], perfume=ob[3], brazos=b, abre_ab=1 - .9*pulso(t, .20, .34, 2.40, 2.62), base=(0, -.06 - .03*sac + .10*carg - .07*fi + .05*pulso(t, .14, .24, .30, .42), .04 + .42*pulso(t, .34, .56, 2.35, 2.75)), baseg=(6 + 5*sac + 12*fi - 8*carg, gi, .15*gi), cuello=(2, -.5*gi, 0), cab=(-4 - 16*pulso(t, .16, .26, .34, .48) - 6*carg - 14*at, -.45*gi, 5*at), mira=(0, 20*pulso(t, .2, .28, .36, .46) + 0), parp=(.14 + .72*at, .14 + .72*at), ceno=(20*(1 - at), 20*(1 - at)), cejas=((.0 + .035*at, 14 - 26*at),)*2, boca=8 + 14*sac*(1 - at) + 30*fi - 6*at, bigote=(-6 + 10*at, 0), aplasta=1 - .03*sac - .06*fi + .05*carg,
              camaron=dict(mira=(0, 24*pulso(t, .3, .4, 2.3, 2.5)), brazos=((60 + 60*sac, 30), (60 + 60*sac, 30)), corta=.3 + .7*sac, salta=.04*sac), viento=.5 + .9*sac,
              fx=junta(*[estrella(t, H[i], V(-.16, .74, 1.68), i % 5, .80 + .05*i, .17) for i in range(8)], estrella(t, f, V(0, .80, 1.95), 5, 2.0, .28), chispas(t, f, V(0, .80, 1.95), 10, 0, 3.0, .6, 1.1, 1.0), onda(t, f + .02, V(0, .03, 1.7), 1.2, .4), polvo(t, .42, V(0, .02, .5), 0, 4, .6, .8, .5), brillos(t, 2.62, (0, 1.7, .9), 4, 0, .95, .5, .05, 1.0)))

T_PIR = 3.4
def p_pirueta(t):
    """Primera posición, carga... y gira con los ocho brazos abiertos. Frena de golpe en pose; la peluca, no: da una vuelta más sola."""
    g = K(t, (0, 0), (.42, -70, 's'), (.56, -78), (.80, 60, 'a'), (1.52, 660, 'l'), (1.78, 734, 'd'), (1.95, 720)); g = 0.0 if t > 1.95 else g; ab = pulso(t, .54, .80, 1.60, 1.90); car = pulso(t, .10, .42, .54, .66); pose = pulso(t, 1.80, 1.98, 2.75, 3.15); pe = K(t, (.56, 0), (.80, -46, 'd'), (1.55, -40), (1.80, 0), (2.42, 360, 'd'), (2.6, 360)); pe = 0.0 if t > 2.55 else pe; ma = pulso(t, 2.05, 2.25, 2.60, 2.85); y = .10*ab
    A = lambda n: math.degrees(math.atan2(RAD[n][0], RAD[n][2])); R_ = lambda n, r=1.42, yy=.98: aire(tuple(dirp(A(n), r, yy + .05*math.sin(7*t + A(n)))), tuple(dirp(A(n), 1, -.05)), 10, rizo=-3, sal=(1, .15, 0), fija=.25)
    b = {n: mv(t, B_G[n], (.12, .42, aire(tuple(dirp(A(n)*.62, .62, 1.18)), (0, 1, .1), 9, rizo=20)), (.56, .80, R_(n)), (1.60, 1.90, piso(1.05*math.sin(rad(A(n))), 1.0*math.cos(rad(A(n))))), (2.8, 3.2, B_G[n])) for n in ('D0', 'I0', 'D3', 'I3')}
    ob = lambda L, n, r, P: mv(t, L, (.56, .80, cu(tuple(dirp(A(n), r, 1.02)), hoja(A(n), 8, 0))), (1.60, 1.88, P), (2.80, 3.2, L))
    return g_(girar=(0, g, 0), eje=(0, .7, 0), espejo=ob(ESP_G, 'D1', 1.12, cu((.95, 1.42, .55), (-4, -44, -16))), abanico=ob(ABA_G, 'I1', 1.12, cu((-1.05, 1.36, .50), (-10, 14, 44))), peine=ob(PEI_G, 'D2', 1.15, cu((1.10, 1.70, -.10), (10, 0, -30))), perfume=ob(PER_G, 'I2', 1.15, cu((-1.10, 1.62, -.10), (0, 30, 30))), brazos=b, base=(0, -.06 - .14*car + .16*ab + .08*pose, .04), baseg=(5*(1 - ab) - 9*pose, 0, 4*pose - 5*ma*math.sin(TAU*1.6*t)), cuello=(0, 0, 0), cab=(-6 - 8*pose, .10*g*car - 14*pose, 7*pose + 8*ma*math.sin(TAU*1.6*t + 1)), pelucag=(0, pe, 0), aplasta=1 - .06*car + .07*ab, parp=(.14 + .55*pose*(1 - ma) + .5*car, .14 + .55*pose*(1 - ma) + .5*car), mareo=1.0 if ma > .5 else 0.0, pup=1 - .998*(ma > .5), ceno=(10*(1 - pose), 10*(1 - pose)), cejas=((.01 + .035*pose, 8 - 22*pose),)*2, boca=6 + 16*ab + 6*ma, bigote=(-6 + 14*ab, 10*ab),
              camaron=dict(mira=(20*math.sin(9*t)*ab, 0), brazos=((60 + 90*ab, 30 + 40*ab), (60 + 90*ab, 30 + 40*ab)), corta=.4 + .6*ab, ladea=16*ma*math.sin(TAU*1.6*t)), viento=.4,
              fx=junta(*[tajo(t, a, b_, g + 20 + 120*k, 1.86, 1.0, 0, False, 5*(-1)**k, k) for k, (a, b_) in enumerate(((.74, 1.64), (.86, 1.70), (.98, 1.76)))], *[estrella(t, h, V((-1)**i*.35 if i < 2 else .1, .78, 1.75), i, 1.2, .22) for i, h in enumerate(GOLPES['Pirueta'])], polvo(t, .66, V(0, .02, 0), 0, 5, 1.0, .9, .6), polvo(t, 1.20, V(0, .02, 0), 5, 5, 1.1, .9, .6, semi=1), brillos(t, 1.95, (0, 1.6, .8), 4, 0, .95, .5, .06, 1.1)))

T_AND = 3.2; ZA = 2.35
def p_andanada(t):
    """¡Apunten! Agacha la cabeza sujetándose la peluca; el camarón baja la tijera y el velero dispara por la borda. Con cada andanada la
    peluca recula. Al final se sopla el humo de los rizos."""
    ap = pulso(t, .15, .55, 2.05, 2.45); D_ = [.98 + .20*i for i in range(3)]; fu = sum(campana(t, d + .05, .10) for d in D_); or_ = pulso(t, .55, .75, .90, .98); so = pulso(t, 2.35, 2.50, 2.78, 2.95)
    bD = br((.50, 1.92, .16), (-.35, .85, .1), 9.2, en='cabeza', rizo=22, sal=(1, .4, 0), fija=.6); bI = br((-.50, 1.92, .16), (.35, .85, .1), 9.2, en='cabeza', rizo=22, sal=(1, .4, 0), fija=.6)
    def fx(e):
        o = {}; mt = [recuerda(e, ('can', j, i), t, D_[j] + .03*i, lambda i=i: en_pza(e, 'Barco', e.m.canon[i])) for j in range(3) for i in range(3)]
        for j in range(3):
            for i in range(3):
                k = 3*j + i; t0 = D_[j] + .03*i; tf = GOLPES['Andanada'][j] + .02*i; a = mt[k]; b_ = V((i - 1)*.26 + .10*(j - 1), .55 - .12*j, ZA); u = (t - t0)/(tf - t0)
                if 0 <= u <= 1: p = a*(1 - u) + b_*u + V(0, .60*u*(1 - u), 0); o[f'FxPerla{k}'] = dict(p=p, g=mirando(b_ - a), s=1.15); o[f'FxCometa{k}'] = dict(p=p, g=mirando(b_ - a + V(0, .60*(1 - 2*u), 0)), s=1.15*lim(u*6))
                elif 1 < u and t < tf + .55: w = t - tf; v = V((i - 1)*1.6 + .4*(-1)**j, 2.6, 1.3 + .3*i); y = abs(b_[1] + v[1]*w - 5.5*w*w); o[f'FxPerla{k}'] = dict(p=V(b_[0] + v[0]*w, max(.08, y), b_[2] + v[2]*w), g=(300*w, 0, 0), s=1.0*lim((tf + .55 - t)*6))
            o.update({f'FxFogon{i}': dict(p=mt[3*j + i], g=mirando(e.W['Barco'] @ Z), s=max(.002, 1.5*(1 - q)*lim(q*20 + .3))) for i in range(3) for q in [(t - D_[j] - .03*i)/.14] if 0 <= q <= 1}); o.update({f'FxHumo{(i + j) % 5}': dict(p=mt[3*j + i] + (e.W['Barco'] @ Z)*.35*q + V(0, .30*q, 0), g=(0, 90*q, 0), s=max(.002, 2.0*math.sin(math.pi*min(1, q*1.05))**.7*(1 - .5*q))) for i in range(3) for q in [(t - D_[j] - .03*i - .04)/.55] if 0 <= q <= 1})
        return o
    return g_(base=(0, -.06 - .10*ap, .04 - .07*fu + .10*ap), baseg=(5 + 8*ap, 0, 0), cuello=(2 + 8*ap, 0, 0), cab=(-4 + 20*ap - 6*fu, 0, 5*so), pelucag=(-7*fu, 0, 0), pelucap=(0, .02*fu, -.05*fu), barcog=(-10*fu, 0, 3*temb(t, 9)*fu), brazos=dict(D0=mv(t, B_G['D0'], (.12, .42, bD), (2.15, 2.6, B_G['D0'])), I0=mv(t, B_G['I0'], (.16, .46, bI), (2.15, 2.6, B_G['I0']))), mira=(0, 14*ap), parp=(.10 + .55*fu + .4*so, .10 + .55*fu + .4*so), ceno=(20, 20), cejas=((.0, 14), (.004, 12)), boca=6*ap + 10*fu, beso=1.0*so, aplasta=1 - .05*fu,
              camaron=dict(mira=(0, -10 + 16*or_), brazos=((60 + 100*or_ - 50*fu, 10), (60 + 20*ap, 40)), corta=(.3 + .7*or_, .4), salta=.05*campana(t, .70, .12) + .06*fu, giro=0), viento=.4 + 1.2*fu, espejo=mv(t, ESP_G, (.12, .5, cu((1.28, .74, .10), (10, -40, -50))), (2.1, 2.5, ESP_G)), fx=junta(marca(t, .45, 1.25, V(0, .02, ZA), .75) if not PARA_JUEGO else {}, fx, *[estrella(t, h, V(.10*(-1)**i, .62, ZA - .05), i, 1.1 + .15*i, .22) for i, h in enumerate(GOLPES['Andanada'])], chispas(t, GOLPES['Andanada'][2], V(0, .5, ZA), 8, 0, 2.4, .6, 1.0, .8), (lambda e: {f'FxHumo{i}': dict(p=en_cab(e, (0, 1.24, .62)) + V(.08*(i - 1), .25*u, .5*u), g=(0, 60*u, 0), s=max(.002, 1.1*math.sin(math.pi*u))) for i in range(3) for u in [(t - 2.52 - .05*i)/.40] if 0 <= u <= 1})))

T_LOO = 4.6; ZL0, ZL1 = 2.10, 1.42
def LOOK(t):
    """El rival: lo agarran, entra a la nube, sale peinado, se ve en el espejo y se desmaya. (z de sus pies, inclinación hacia atrás, ladeo)"""
    z = K(t, (.50, ZL0), (.60, ZL0 + .05), (.82, ZL1, 'a'), (2.55, ZL1), (2.72, ZL1 + .22, 'd')); g = K(t, (.50, 0), (.58, 12, 'd'), (.80, -26), (.95, 0), (2.60, 0), (2.70, -10), (2.82, 6), (2.92, 0), (3.50, 0), (3.56, -8), (3.80, 86, 'a'), (3.88, 78, 'd'), (3.98, 86)); y = K(t, (2.55, -130), (2.90, -126), (3.02, -150), (3.18, -98), (3.28, -104), (3.42, 0, 'd')); return z, g, y
def p_cambio_look(t):
    """«Así no puedes andar.» Lo agarra con dos brazos, lo mete en una nube de pelea y trabaja: peine, tijera, perfume, boca pintada. Lo
    saca, le muestra el espejo... y el rival se desmaya. Él aplaude su obra."""
    H = GOLPES['Cambio_look']; me = pulso(t, .74, .90, 2.42, 2.58); ag = pulso(t, .16, .48, .52, .60); sac = sum(campana(t, h, .09) for h in H[1:]); mu = pulso(t, 2.75, 3.0, 3.75, 4.1); ap = pulso(t, 3.72, 3.85, 4.2, 4.4); N0 = V(0, .74, ZL1 + .05); z, g, yw = LOOK(t); cu_ = V(0, .555, 0)
    ar = lambda s: br((s*.17, .52, ZL0 + .02), (-s*.7, -.1, .7), 10, en='mundo', rizo=34, eje=(0, -s, 0), sal=(1, .2, 0), fija=.8); den = lambda s, f: br((s*(.34 + .22*math.sin(TAU*2.1*t + f)), .74 + .30*math.cos(TAU*1.7*t + f), ZL1 - .20 + .18*math.sin(TAU*1.3*t + f)), (s*.3, .5*math.sin(TAU*2*t + f), .8), 9, en='mundo', rizo=22, sal=(1, .2, 0), fija=.7)
    apl = lambda s: aire((s*(.10 + .26*abs(math.sin(TAU*2.2*t))), 1.05, .98), (-s*.2, .8, .4), 10, rizo=10)
    b = {n: mv(t, B_G[n], (.10, .24, aire((s*.62, .95, .55), (s*.3, .5, .8), 9, rizo=26)), (.34, .48, ar(s)), (.76, .92, den(s, s)), (2.42, 2.66, B_G[n]), (3.72, 3.9, apl(s)), (4.15, 4.45, B_G[n])) for n, s in (('D0', 1), ('I0', -1))}
    tr = lambda f, x0, y0: cu((x0 + .22*math.sin(TAU*2.3*t + f), y0 + .26*math.cos(TAU*1.9*t + f), ZL1 - .42), hoja(20*math.sin(TAU*2.3*t + f), 30*math.cos(TAU*1.9*t + f), 0))
    pr = {'FxPelucaR': dict(p=V(0, 0, z) + rx(rad(g)) @ cu_, g=rx(rad(g)) @ ry(math.pi + rad(yw)), s=1.0)} if 2.52 < t < 4.58 else {}
    def nb(t):
        o = {}; s = K(t, (.74, 0), (.92, 1.12, 'r'), (1.0, 1.0), (2.45, 1.0), (2.60, .002, 'a')) + .08*sac
        for i in range(3): o[f'FxNubarron{i}'] = dict(p=N0 + V(.04*temb(t, 7 + i), .04*temb(t, 6, 1), 0), g=(0, (-1)**i*420*t + 90*i, 60*math.sin(3*t + i)), s=max(.002, s*(.80 + .10*i)))
        for i in range(3): u = ((t - .9)/.50 + i/3) % 1.0; a = 2.4*i + 5*int((t - .9)/.50 + i/3); o[f'FxEstrella{3 + i}'] = dict(p=N0 + V(math.sin(a), .8*math.cos(a), .4)*(.65 + .55*u), g=(0, 0, 200*u), s=max(.002, .8*math.sin(math.pi*u)))
        return o if .74 < t < 2.60 else {}
    return g_(brazos=b, base=(.03*temb(t, 6)*me, -.06 - .05*me + .02*sac, .04 + .22*pulso(t, .30, .48, .60, .78) + .10*me), baseg=(5 + 10*ag + 8*me, 6*math.sin(TAU*1.6*t)*me, 4*math.sin(TAU*2.2*t)*me), cuello=(2, 0, 0), cab=(-4 + 6*me - 10*ap, 9*math.sin(TAU*1.1*t)*me, 7*math.sin(TAU*1.6*t)*me + 7*mu), mira=(8*math.sin(TAU*1.4*t)*me, -10*me - 8*mu), parp=(.14 + .16*me, .14 + .16*me + .10*mu), ceno=(12*(1 - mu), 12*(1 - mu)), cejas=((.004 + .035*mu, 10 - 20*mu),)*2, boca=6 + 6*sac + 14*ap, lengua=1 + .3*me, feliz=(.95*ap, .95*ap),
              peine=mv(t, PEI_G, (.80, 1.0, tr(0, .42, 1.0)), (2.40, 2.7, PEI_G)), perfume=mv(t, PER_G, (.80, 1.0, cu((-.55, 1.16 + .12*math.sin(TAU*1.4*t), ZL1 - .55), (0, 74, 14))), (2.40, 2.7, PER_G)), pez=1 - .4*sum(campana(t, h, .08) for h in H[1::2]), espejo=mv(t, ESP_G, (2.72, 3.0, cu((.52, .62, .92), hoja(10, 78, 0) @ rx(rad(8)))), (3.9, 4.3, ESP_G)),
              camaron=dict(mira=(0, -30), inclina=30*me, brazos=((60 + 60*sac, 20), (90 - 50*sac, 20)), corta=.3 + .7*abs(math.sin(TAU*4*t))*me + .5*ap, salta=.05*ap*abs(math.sin(TAU*2.2*t))), viento=.5,
              fx=junta(estrella(t, H[0], V(0, .62, ZL0 - .1), 0, .9, .2), nb(t), *[lambda e, i=i, h=h: bruma(t, h, boquilla(e), N0 + V(0, .1, -.4), i, .12, .45, .5) for i, h in enumerate(H[1::2])], corazones(t, 1.1, N0 + V(0, .5, 0), 5, 0, (0, .9, .1), .26, .8, .9, .8), estrella(t, 2.60, N0, 0, 2.2, .28), chispas(t, 2.60, N0, 10, 0, 2.6, .6, 1.0, 1.0), brillos(t, 2.80, (0, .95, ZL1 + .10), 3, 0, .35, .5, .1, .9), pr, aviso(t, 3.08, (0, 1.75, ZL1 + .2), .6, .7) if g < 40 else {}, polvo(t, 3.80, V(0, .02, ZL1 + .8), 0, 6, .45, .8, .5), notas(t, 1.0, 1.4, (.8, 2.1, .4))))

T_FAL = 4.0; ZF = 1.75
def p_falda(t):
    """Salta, los ocho brazos se abren como un paraguas y cae justo encima. Debajo de la falda pasan cosas. Se limpia la boca, lo escupe y
    vuelve a su lugar como si no hubiera comido."""
    H = GOLPES['Falda']; cr = pulso(t, .08, .32, .40, .48); u = lim((t - .46)/(H[0] - .46)); va = 1.0 if .46 < t < H[0] else 0.0; y = 4*1.45*u*(1 - u)*va; z = K(t, (.46, 0), (H[0], ZF, 'l'), (3.02, ZF), (3.46, 0, 's')); y2 = .35*math.sin(math.pi*lim((t - 3.02)/.44)); ab = pulso(t, .55, .80, 1.05, 1.22); ce = pulso(t, 1.12, 1.28, 2.56, 2.66); ap = sum(campana(t, h, .12) for h in H[1:4]); la = campana(t, H[0] + .03, .10); es = pulso(t, 2.60, 2.68, 2.80, 3.0); re = pulso(t, 2.34, 2.46, 2.56, 2.64); hin = ce*(1 - lim((t - H[0])*20 + 0)) 
    def br_(n):
        a = math.degrees(math.atan2(RAD[n][0], RAD[n][2])); s = lambda r, yy, dd, g=9, rz_=14: aire(tuple(dirp(a, r, yy)), tuple(dirp(a, *dd)), g, rizo=rz_, sal=(1, .15, 0), fija=.55); P = s(1.28, .98, (1, -.25), 10, 8); C_ = s(.80, .16, (.35, -1), 8.6, 30) if t < 1.9 else s(.80 + .05*math.sin(9*t + a), .14, (.35, -1), 8.6, 30); E_ = s(1.12, 1.15, (.8, .6), 10, 12)
        A = B_G[n]; q = mv(t, A, (.10, .32, piso(.72*math.sin(rad(a)), .80*math.cos(rad(a)))), (.50, .78, P), (1.10, 1.28, C_), *([(2.58, 2.68, E_)] if n in ('D0', 'I0') else []), (2.86, 3.1, s(.95, .35, (1, -.4), 8, 20)), (3.40, 3.72, A)); return q
    def falda(e):          # se abre en el aire, tapa al rival, se le notan los golpes de adentro y se recoge
        a = K(t, (.52, 0), (.78, 1.0, 'r'), (1.18, 1.05), (H[0], 1.10), (H[0] + .07, 1.32, 'd'), (H[0] + .20, 1.12), (H[4] - .06, 1.10), (H[4] + .05, 1.30, 'd'), (3.02, 1.0), (3.40, 0, 'a'))
        if a < .02: return {}
        h = K(t, (.52, .3), (.80, .55), (1.12, .50), (H[0], 1.0, 'a'), (H[0] + .07, .72, 'd'), (H[0] + .2, 1.02), (H[4], 1.0), (3.0, .8), (3.4, .4)); b_ = sum(campana(t, x, .11) for x in H[1:4]); w = .05*math.sin(TAU*5*t)*pulso(t, H[0] + .15, H[0] + .25, H[4] - .15, H[4] - .05); o = e.pos['Base'] + e.W['Base'] @ (V(0, .66, 0) - e.P['Base'])
        return {'FxFalda': dict(p=V(o[0], o[1] - .80*h*(1 - .0), o[2]) + V(0, .06, 0), g=(0, 24*math.sin(3*t)*(t > H[0]) + 60*max(0, H[0] - t), 0), s=a*(1 + .12*b_)*np.ones(3))}
    fl = lambda L, P: mv(t, L, (.46, .72, P), (1.25, 1.55, cu(tuple(np.asarray(P['p'])*V(.92, .86, 1)), P['g'])), (3.40, 3.72, L))
    b = {n: br_(n) for n in ('D0', 'I0', 'D3', 'I3', 'D1', 'I1')}; b['D2'], b['I2'] = T_PEI, T_PER
    b['D1'] = mv(t, T_ESP, (.40, .55, b['D1'][-1][1] if isinstance(b['D1'], list) else b['D1'])) if False else T_ESP; b['I1'] = T_ABA
    return g_(raiz=(0, y + y2, z), brazos=b, base=(0, -.06 - .16*cr - .24*ce*(1 - va) - .08*la + .05*ap + .04*es, 0), baseg=(5 - 6*va + 4*ce, 0, 4*math.sin(TAU*3*t)*ce*(1 - va)), cab=(-4 + 14*va*sube(t, .85, 1.1) - 8*ap - 6*re, 0, 5*math.sin(TAU*1.5*t)*ce*(1 - va)), aplasta=1 - .07*cr + .06*va - .12*la + .05*ap - .05*re, mira=(0, -20*va*sube(t, .8, 1.0) + 8*ce*(1 - va)), parp=(.12 + .5*ce*(1 - va)*(1 - re) + .3*ap, .12 + .5*ce*(1 - va)*(1 - re) + .3*ap), ceno=(16*(1 - ce), 16*(1 - ce)), cejas=((.004 + .03*ce, 10 - 16*ce),)*2, boca=10*va + 30*es + 8*ap, beso=.9*pulso(t, 1.45, 1.55, 1.62, 1.70) + .9*pulso(t, 3.2, 3.3, 3.55, 3.7), pup=1 + .1*ce, bigote=(-6 + 10*ap, 0),
              espejo=fl(ESP_G, cu((1.20, 1.62, .42), (-10, -44, -24))), abanico=fl(ABA_G, cu((-1.20, 1.55, .46), (-10, 20, 40))), peine=fl(PEI_G, cu((1.10, 1.95, -.15), (0, 0, -24))), perfume=fl(PER_G, cu((-1.12, 1.85, -.15), (0, 30, 24))), camaron=dict(mira=(0, -20), brazos=((60 + 90*va, 40), (60 + 90*va, 40)), corta=.5, salta=.14*va*sube(t, .9, 1.1)*0 + .05*ap), viento=.4 + 1.2*va,
              fx=junta(falda, sombra(t, .55, H[0] + .02, V(0, .012, ZF), .3, 1.15), marca(t, .30, 1.12, V(0, .02, ZF), .95) if not PARA_JUEGO else {}, polvo(t, .46, V(0, .02, 0), 0, 5, .8, .9, .5), polvo(t, H[0], V(0, .02, ZF), 0, 10, 1.25, 1.2, .65, semi=1), onda(t, H[0], V(0, .03, ZF), 1.8, .5), *[estrella(t, h, V(.55*(-1)**i, .55 + .15*i, ZF + .62), i, .9, .2) for i, h in enumerate(H[1:4])], *[estrella(t, h + .05, V(-.30*(-1)**i, .30, ZF + .85), 3 + i % 2, .7, .2) for i, h in enumerate(H[1:4])], estrella(t, H[4], V(0, .55, ZF + 1.0), 5, 1.5, .25), gotas(t, H[4], V(0, .5, ZF + .9), 8, 0, 2.2, .7, 1.2, .9)))

T_PEI_ = 2.9; ZP = 2.10
def p_peinazo(t):
    """Se da una última pasada, lo besa y lo lanza: el peine de espina gira como bumerán, pega yendo y pega volviendo. Lo ataja sin mirar y
    sigue peinándose."""
    H = GOLPES['Peinazo']; car = pulso(t, .28, .48, .58, .66); S0 = V(.42, 1.36, .92); TC_ = 1.70; vu = .62 < t < TC_; ti = campana(t, .64, .10); at = campana(t, TC_, .10); esp = pulso(t, .72, .85, 1.45, 1.6); po = coqueto(t, 1.85, 2.9)
    P = KV(t, (.62, tuple(S0)), (H[0], (.05, .74, ZP), 'l'), (1.04, (-1.05, .95, 3.10), 'd'), (H[1], (.05, .78, ZP + .05), 'a'), (TC_, (.98, 1.45, .30), 'l'))
    L = mu(P, ry(rad(1500*t)) @ rx(rad(90)) @ rz(.4), 1 + .55*pulso(t, .64, .78, 1.50, 1.68)) if vu else mv(t, PEI_G, (.02, .20, dict(PEI_Q, p=(.76, 1.80, -.02))), (.28, .48, cu((1.05, 1.62, -.42), (-50, 0, -30))), (.54, .62, cu(tuple(S0), hoja(0, 10)))) if t <= .62 else mv(t, cu((.98, 1.45, .30), (20, 10, -40)), (TC_, 2.0, peina(t, .5, .8)), (2.55, 2.85, PEI_G))
    D2 = mv(t, T_PEI, (.62, .68, aire((.55, 1.15, 1.10), (.1, -.1, 1), 9, rizo=6)), (.90, 1.20, aire((.98, 1.40, .30), (.3, .8, .4), 9, rizo=12)), (1.62, TC_ + .02, T_PEI)); est = {}
    if vu:
        for i in range(3): tt = t - .045*(i + 1); q = np.asarray(KV(tt, (.62, tuple(S0)), (H[0], (.05, .74, ZP), 'l'), (1.04, (-1.05, .95, 3.10), 'd'), (H[1], (.05, .78, ZP + .05), 'a'), (TC_, (.98, 1.45, .30), 'l'))); est[f'FxEco{i}'] = dict(p=q, g=(90, 0, 0), s=(.36 - .08*i)*(tt > .62))
    return g_(peine=L, brazos=dict(D2=D2), base=(0, -.06 - .04*car, .04 - .10*car + .26*pulso(t, .56, .68, .9, 1.3)), baseg=(5 - 8*car + 12*ti, -26*car + 20*ti - 6*at, 0), cuello=(2, 10*car, 0), cab=(-4 + 4*ti - 10*po, 16*car + 14*po, 6*po), mira=(-16*pulso(t, .8, .95, 1.1, 1.3) + 26*po + 10*campana(t, .12, .12), 4*po), parp=(.14 + .30*po, .14 + .30*po), ceno=(18*(1 - po), 18*(1 - po)), cejas=((.004 + .03*po, 12 - 20*po),)*2, boca=4 + 20*ti, bigote=(-6 + 8*po, 0), aplasta=1 - .04*ti,
              camaron=dict(mira=(-30*pulso(t, .8, 1.0, 1.1, 1.3), -6), brazos=((60 + 40*esp, 30), (60 + 40*esp, 30)), corta=.3 + .4*esp), viento=.5 + 1.4*ti, fx=junta(est, *[estrella(t, h, V(0, .74, ZP + .02), i, 1.2 + .2*i, .24) for i, h in enumerate(H)], chispas(t, H[1], V(0, .74, ZP), 7, 0, 2.2, .5, .9, .8), estrella(t, TC_, V(.98, 1.62, .32), 2, .7, .18), brillos(t, 2.0, (.7, 1.9, .3), 3, 0, .22, .5, .12, .8)))

T_ESZ = 3.6; ZE = 1.62
def p_espejazo(t):
    """Lo levanta con cara de no querer... ¡PAF! Y entonces el horror: ¿se rayó? Le echa el aliento, lo pule, se ve igual de lindo que
    siempre y le da un beso."""
    h = GOLPES['Espejazo'][0]; al = pulso(t, .10, .50, .60, .70); go = campana(t, h, .10); sus = pulso(t, 1.08, 1.18, 1.75, 1.95); pul = pulso(t, 1.95, 2.10, 2.65, 2.8); bes = pulso(t, 2.88, 3.0, 3.15, 3.3); fro = math.sin(TAU*3.2*t)*pul
    ATR = cu((.42, 1.92, -.10), hoja(0, 118, 180)); PEG = cu((.10, 1.05, 1.14), hoja(0, -8, 180)); VER = cu((.34, .98, .92), (-8, -168, -2)); VER = cu((.50, 1.06, .92), (-6, -74, -6))
    ES = mv(t, ESP_G, (.08, .50, ATR), (.66, h, PEG), (1.0, 1.16, VER), (3.2, 3.5, ESP_G)) if not .66 < t < h else cu(tuple(mz(ATR['p'], PEG['p'], suave((t - .66)/(h - .66))**1.5) + V(0, .10, .10)*math.sin(math.pi*(t - .66)/(h - .66))), hoja(0, 118 - 126*((t - .66)/(h - .66))**1.7, 180))
    return g_(espejo=ES, brazos=dict(D0=mv(t, B_G['D0'], (1.92, 2.10, br((.40, 1.52 + .10*fro, 1.10 + .05*math.cos(TAU*3.2*t)), (.2, .9, -.1), 10.6, en='cuerpo', rizo=6, sal=(1, .1, 0), fija=.8)), (2.70, 2.95, B_G['D0'])), I0=mv(t, B_G['I0'], (1.08, 1.20, br((-.12, 1.16, .68), (.7, .5, .2), 10, en='cabeza', rizo=14, sal=(1, .4, 0))), (1.8, 2.0, B_G['I0']))), base=(0, -.06 + .06*al - .10*go, .04 + .30*pulso(t, .62, h, .95, 1.15)), baseg=(5 - 12*al + 20*go, 6*al, 0), cuello=(2, 0, 0), cab=(-4 - 6*al + 8*go + 3*sus - 3*pul, 18*sus + 16*pul + 20*bes, -6*al + 5*pul), mira=(24*(sus + pul + bes), -2*sus), pup=1 - .45*sus, parp=(.14 + .8*campana(t, h, .12) - .14*sus + .30*pul + .6*bes, .14 + .8*campana(t, h, .12) - .14*sus + .30*pul + .6*bes), ceno=(16*(1 - sus - pul - bes), 16*(1 - sus - pul - bes)), cejas=((.004 + .02*al + .055*sus + .03*(pul + bes), 12 - 34*sus - 22*(pul + bes) - 10*al),)*2, boca=12*al + 26*go + 30*sus + 6*pul, beso=1.0*bes, bigote=(-6 - 8*sus + 14*(pul + bes), 0), aplasta=1 + .05*al - .08*go, abanico=mv(t, ABA_G, (1.08, 1.2, cu((-.98, .84, .62), (-30, 30, 60))), (2.0, 2.4, ABA_G)),
              camaron=dict(mira=(20*sus, -10), brazos=((60 + 90*sus, 20), (60 + 90*sus, 20)), corta=.4, salta=.08*campana(t, h + .04, .10)), viento=.5 + 2*go,
              fx=junta(estrella(t, h, V(0, .95, ZE + .05), 0, 2.0, .28), chispas(t, h, V(0, .85, ZE), 8, 0, 2.6, .6, 1.0, .9), onda(t, h + .02, V(0, .03, ZE), 1.2, .42), polvo(t, h, V(0, .02, ZE), 0, 6, .7, .9, .5), aviso(t, 1.10, (0, 3.2, .1), .7, .8), (lambda e: brillos(t, 2.72, vidrio(e), 4, 0, .22, .5, .07, 1.0)), (lambda e: corazones(t, 2.92, vidrio(e), 3, 0, (0, .6, .15), .05, .50, .9, .4))))


# ------------------------------------------------------------------------------ la rabia
T_BER = 4.8; PEL_B = mu((.78, .05, .98), (0, 40, 8))
def p_berrinche(t):
    """Se le resbala la peluca. Silencio. Se toca la cabeza: tres pelos y un percebe. Y entonces se pone rojo de la pelada a las puntas, le
    salen anillos azules y hace una pataleta con todos los brazos. Se la encaja de un golpe y resopla."""
    H = GOLPES['Berrinche']; g1 = pulso(t, .05, .30, .50, .60); sil = pulso(t, .62, .72, 1.25, 1.45); toc = pulso(t, .82, 1.0, 1.25, 1.42); R = K(t, (1.20, 0), (1.72, 1, 'l'), (3.55, 1), (4.35, 0, 'l')); fu = pulso(t, 1.62, 1.78, 3.0, 3.2); tm = temb(t, 13)*pulso(t, 1.3, 1.6, 3.0, 3.2); PO = 3.50; enc = campana(t, PO + .03, .10); res = pulso(t, 3.72, 3.85, 4.2, 4.4); sac = sum(campana(t, h, .09) for h in H); gr = campana(t, H[5], .22)
    PE = None if t < .42 or t >= PO else (mu(arco_(t, .42, .78, (.12, 1.84, .02), PEL_B['p'], .30), ry(rad(40*lim((t - .42)/.36))) @ rz(rad(-34*math.sin(math.pi*lim((t - .42)/.36)) + 8*lim((t - .42)/.36)))) if t < .78 else mv(t, PEL_B, (3.12, 3.34, cu((.05, 2.55, .20), (0, 0, 0))), (3.40, PO, lugar('cabeza', (0, 1.76, -.04)))))
    def golpea(n, hs, x, z):
        s = 1 if x > 0 else -1; A = B_G[n]
        for h_ in hs: w = pulso(t, h_ - .20, h_ - .10, h_ + .06, h_ + .18); y = K(t, (h_ - .22, .3), (h_ - .09, 1.55, 'd'), (h_, .10, 'a'), (h_ + .1, .10)); A = mez(A, br((x, y, z), (x*.4, .9 if y > .6 else -.2, .5), 9, en='cuerpo', rizo=20, sal=(1, .3, 0), fija=.75, onda=0), w)
        return A
    b = dict(D0=golpea('D0', (H[0], H[2], H[4], H[5]), .55, 1.10), I0=mv(t, golpea('I0', (H[1], H[3], H[5]), -.50, 1.12), (.78, .98, br((-.10, 2.06, .12), (.8, .3, 0), 10, en='cabeza', rizo=18, sal=(1, .5, 0), fija=.6)), (1.28, 1.45, B_G['I0'])) if t < 1.5 else golpea('I0', (H[1], H[3], H[5]), -.50, 1.12), D3=golpea('D3', (H[1], H[4]), .95, -.80), I3=golpea('I3', (H[0], H[3]), -.95, -.80))
    if t > 3.05: b['D0'] = mv(t, B_G['D0'], (3.05, 3.16, br((.55, .55, 1.0), (.5, -.6, .3), 10, en='mundo', rizo=26, sal=(1, .1, 0))), (3.16, 3.36, br((.40, 2.55, .24), (-.8, .4, 0), 10, en='cuerpo', rizo=22, sal=(1, .6, 0), fija=.6)), (3.62, 3.95, B_G['D0'])); b['I0'] = mv(t, B_G['I0'], (3.10, 3.36, br((-.36, 2.55, .24), (.8, .4, 0), 10, en='cuerpo', rizo=22, sal=(1, .6, 0), fija=.6)), (3.62, 3.95, B_G['I0']))
    fur = {}
    for i, h_ in enumerate((H[0], H[2], H[5])):
        u = (t - h_)/.62
        if 0 <= u <= 1: fur[f'FxFuria{i}'] = dict(p=V(0, .06 + .25*(i == 2), .15), g=(0, 60*u, 0), s=max(.002, (.6 + (2.0 + .8*(i == 2))*(1 - (1 - u)**2))*lim((1 - u)*4)))
    return g_(peluca=PE, pelucag=(0, 0, -14*g1), tono=dict(R=R), brazos=b, base=(.02*tm, -.06 - .08*sil + .05*sac*0 - .06*sac + .14*pulso(t, 2.62, 2.78, 2.84, 2.92) - .08*enc, .04), baseg=(5 - 5*toc + 6*sac + 14*gr - 10*pulso(t, 2.62, 2.78, 2.84, 2.92), 6*(campana(t, H[0], .12) - campana(t, H[1], .12) + campana(t, H[2], .12) - campana(t, H[3], .12)), 2*tm), cuello=(2, 0, 0), cab=(-4 + 4*sil - 10*fu + 10*sac + 6*res, 8*toc - 3*tm, 7*toc + 3*tm), aplasta=1 - .04*sil + .04*fu + .02*tm - .05*sac - .16*enc + .06*campana(t, PO + .16, .10), mira=(-6*toc, 16*toc), pup=1 - .55*sil - .35*fu, parp=(.16 - .10*sil + .10*fu + .8*enc, .16 - .10*sil + .10*fu + .8*enc), ceno=(16 - 16*sil + 14*fu, 16 - 16*sil + 14*fu), cejas=((.004 + .05*sil - .012*fu, 12 - 26*sil + 16*fu),)*2, boca=7*sil + 44*fu + 4*res, lengua=1.2, beso=.9*res, bigote=(-6 - 6*sil + 18*fu, 6*fu),
              espejo=mv(t, ESP_G, (1.5, 1.7, cu((1.14, 1.40, .30), (-20, -40, -40 + 6*tm))), (3.3, 3.7, ESP_G)), abanico=mv(t, ABA_G, (1.5, 1.7, cu((-1.14, 1.40, .30), (-20, 30, 50 + 6*tm))), (3.3, 3.7, ABA_G)), peine=mv(t, PEI_G, (1.5, 1.7, cu((1.05, 1.85, -.20), (0, 0, -30 + 8*tm))), (3.3, 3.7, PEI_G)), perfume=mv(t, PER_G, (1.5, 1.7, cu((-1.05, 1.80, -.20), (0, 30, 30 + 8*tm))), (3.3, 3.7, PER_G)), pez=1 + .45*fu,
              camaron=dict(mira=(0, 20*pulso(t, .8, 1.0, 3.1, 3.3)), brazos=((60 + 90*pulso(t, .45, .55, 1.1, 1.3) + 90*fu, 20), (60 + 90*pulso(t, .45, .55, 1.1, 1.3) + 90*fu, 20)), corta=.3, salta=.05*sac, inclina=0), viento=.4,
              fx=junta(polvo(t, .78, V(.78, .02, .98), 0, 5, .5, .8, .5), fur, *[polvo(t, h_, V(*c), 2*i % 10, 2, .3, .9, .4) for i, (h_, c) in enumerate(zip(H, ((.55, .02, 1.1), (-.5, .02, 1.12), (.55, .02, 1.1), (-.5, .02, 1.12), (.55, .02, 1.1))))], onda(t, H[5], V(0, .03, .2), 2.6, .6), *[estrella(t, h_, V(*c), i % 5, .8, .18) for i, (h_, c) in enumerate(zip(H, ((.58, .15, 1.2), (-.52, .15, 1.2), (.58, .15, 1.2), (-.52, .15, 1.2), (.58, .15, 1.2))))], (lambda e: ecos(t, 1.80, boca_(e), V(0, -.12, 1), 3, .26, 1.3, 2.2, .7) if t < 3.2 else {}), chispas(t, H[5], V(0, .25, 1.2), 10, 0, 3.0, .7, 1.1, .8), estrella(t, PO, V(0, 2.1, .4), 5, 1.2, .22), (lambda e: {f'FxHumo{i}': dict(p=en_cab(e, ((-1)**i*.12, 1.30, .60)) + V((-1)**i*.35*u, .22*u, .40*u), g=(0, 60*u, 0), s=max(.002, 1.5*math.sin(math.pi*u))) for i in range(4) for u in [(t - 3.80 - .12*(i//2))/.42] if 0 <= u <= 1}), aviso(t, .80, (0, 2.55, .1), .5, .7)))


# ------------------------------------------------------------------------------ mágicos
T_DEV = 3.6; ZD = 2.75
def p_devuelve(t):
    """Le tiran un hechizo. Él se está mirando las uñas (las ventosas). Pone el espejo sin levantar la vista: ¡glup! Lo mira adentro: qué
    cosa más fea. Le pone un beso, lo empuja y salen tres, rosados y con estela."""
    H = GOLPES['Devuelve']; AB = 1.0; un = pulso(t, .10, .35, .88, 1.02); glu = campana(t, AB + .05, .13); mir = pulso(t, 1.18, 1.36, 1.62, 1.74); bes = pulso(t, 1.42, 1.52, 1.60, 1.70); em = pulso(t, 1.74, 1.86, 2.10, 2.35); co = coqueto(t, 2.5, 3.6); LZ = [1.93 + .13*i for i in range(3)]
    PON = cu((.10, 1.02, .98), (0, -2, 0)); VER = cu((.46, 1.04, .90), (-6, -84, -4)); EMP = cu((.02, .98, 1.18), (8, 0, 0)); carga = pulso(t, AB, AB + .08, 1.95, 2.3)
    hz = {'FxHechizo': dict(p=mz(V(0, .78, 3.7), V(.10, 1.50, 1.12), min(1, u)) + V(.10*math.sin(9*u), .25*math.sin(math.pi*u), 0), g=(200*t, 300*t, 0), s=max(.002, 1.15*lim(u*6)*(1 if u < .97 else lim((1.12 - u)*8))))} if 0 <= (u := (t - .42)/(AB - .42)) <= 1.12 else {}
    def dv(e):
        o = {}
        for i in range(3):
            a = recuerda(e, ('dev', i), t, LZ[i], lambda: vidrio(e)); b_ = V((i - 1)*.16, .62 + .10*(i == 1), ZD); u = (t - LZ[i])/(H[i] - LZ[i])
            if 0 <= u <= 1: p = mz(a, b_, u) + V((i - 1)*.75*math.sin(math.pi*u), .35*math.sin(math.pi*u), 0); d = b_ - a + V((i - 1)*.75*math.pi*math.cos(math.pi*u), .35*math.pi*math.cos(math.pi*u), 0); o[f'FxDevuelto{i}'] = dict(p=p, g=mirando(d) @ rz(9*t + i), s=1.0*lim(u*9 + .2))
        return o
    un_ = aire((.40, 1.36 + .02*math.sin(5*t), .86), (-.35, .9, .1), 9.5, rizo=16)
    return g_(espejo=mv(t, ESP_G, (.62, .90, PON), (1.14, 1.34, VER), (1.70, 1.84, PON), (1.86, 1.95, EMP), (2.45, 2.8, ESP_G)), destello=(.55 + .45*glu + .15*math.sin(20*t))*carga, brazos=dict(D0=mv(t, B_G['D0'], (.08, .34, un_), (1.0, 1.25, B_G['D0']))), base=(0, -.06 + .02*glu, .04 - .14*glu + .16*em), baseg=(5 - 8*glu + 6*em, 0, 0), cuello=(2, 0, 0), cab=(-4 + 6*un + 4*em - 8*co, 14*un + 18*mir - 20*co*0 + 14*co, 8*un + 5*co), mira=(4*un + 24*mir + 22*co, -8*un), parp=(.14 + .30*un - .12*glu + .18*mir + .28*co, .14 + .30*un - .12*glu + .18*mir + .28*co), pup=1 - .3*glu, ceno=(12*(1 - un - mir - co), 12*(1 - un - mir - co)), cejas=((.004 + .02*un + .05*glu + .01*mir + .03*co, 8 - 16*un - 20*glu + 10*mir - 18*co), (.004 + .035*un + .05*glu + .04*mir + .03*co, 8 - 20*un - 20*glu - 12*mir - 18*co)), boca=10*glu + 8*mir*(1 - bes) + 20*em, beso=1.0*bes, bigote=(-6 + 8*un, 0), aplasta=1 - .05*glu,
              camaron=dict(mira=(0, -8 + 14*un), brazos=((60 + 70*un*(t > .6), 20), (60 + 70*un*(t > .6), 20)), corta=.4), viento=.4 + 1.6*glu, fx=junta(hz, aviso(t, .45, (0, 3.3, .1), .5, .7), estrella(t, AB, V(.10, 1.52, 1.15), 0, 1.2, .24), chispas(t, AB, V(.10, 1.52, 1.10), 8, 0, 1.8, .45, .8, .6), (lambda e: corazones(t, 1.56, vidrio(e), 3, 0, (0, .5, .2), .07, .5, .9, .4)), dv, *[estrella(t, h, V((i - 1)*.16, .66, ZD - .05), 1 + i, 1.3 + .25*i, .26) for i, h in enumerate(H)], *([chispas(t, H[2], V(0, .6, ZD), 10, 0, 3.0, .7, 1.2, 1.1)] if t > 1.9 else []), brillos(t, H[2], (0, .8, ZD), 4, 0, .5, .5, .05, 1.0)))

T_SAL = 4.4; CS = V(0, 0, 2.40); RS = 1.32; AZ = (28, -140, 62, 155, 95, 126); LUNAS = [CS + dirp(a, RS) for a in AZ]
SAL_P = [None] + [p + V(0, y, 0) for p, y in zip(LUNAS, (.86, .70, .92, .66, .84, .74))] + [CS + V(0, .55, 0)]
def p_salon(t):
    """Golpea dos veces con la punta: del piso salen seis espejos y encierran al rival. Tira un destello con el suyo y el rayo rebota de uno
    en otro. Chasquea y revientan todos."""
    H = GOLPES['Salon']; al = pulso(t, .08, .32, .44, .56); sac = campana(t, .50, .08); ap = pulso(t, .95, 1.18, 2.15, 2.45); chas = campana(t, H[7] - .05, .07); fi = pulso(t, 2.40, 2.55, 2.72, 2.95); co = coqueto(t, 3.0, 4.4); RY = [1.30 + 4*i/30 for i in range(7)]; APU = cu((.06, 1.02, 1.02), (0, 0, 0)); BR = 2.62
    def fx(e):
        o = {}; P = [recuerda(e, 'sal', t, RY[0], lambda: vidrio(e))] + SAL_P[1:]
        for i, c in enumerate(LUNAS):
            t0 = .56 + .055*i; u = K(t, (t0, 0), (t0 + .24, 1, 'r')); v = P[i + 1]; tb = temb(t, 14)*pulso(t, 2.35, 2.45, 2.6, 2.62)
            if t0 < t < BR: o[f'FxLuna{i}'] = dict(p=c + V(.02*tb, -1.95*(1 - u), 0), g=(0, math.degrees(math.atan2(CS[0] - c[0], CS[2] - c[2])) + 2*tb, 0), s=1.0)
        for i in range(7):
            u = (t - RY[i]); a, b_ = P[i], P[i + 1]; L = float(np.linalg.norm(b_ - a)); vis = lim(u*30)*lim((.62 - u)*9)
            if u >= 0 and vis > 0: o[f'FxRayo{i}'] = dict(p=a, g=mirando(b_ - a), s=L)
        for i in range(6): o.update(brillos(t, RY[i] + .04, P[i + 1], 1, i % 5, 0, .32, .1, .9))
        for i in range(12):
            u = (t - BR)/.55; c = LUNAS[i % 6] + V(.18*(-1)**i, .75 + .35*(i // 6), 0)
            if 0 <= u <= 1: q = CS + V(.25*math.sin(i*2.4), .45 + .2*math.cos(i*2.4), .25*math.cos(i*1.7)); p = mz(c, q, min(1, u/.27)**1.3) if u < .27 else q + V(math.sin(i*2.4)*1.6, 1.6 - 6*(u - .27), math.cos(i*2.4)*1.6)*(u - .27); o[f'FxVidrio{i}'] = dict(p=V(p[0], max(.03, p[1]), p[2]), g=(500*u + 40*i, 300*u, 90*i), s=1.5*lim((1 - u)*5))
        return o
    vara = aire((.62, 1.48, .70), (.25, .95, .1), 9.5, rizo=12); pisa = aire((.52, .30, 1.10), (.2, -.9, .4), 10, rizo=20)
    return g_(brazos=dict(D0=mv(t, B_G['D0'], (.08, .30, vara), (.42, .50, pisa), (.70, 1.0, B_G['D0']), (2.36, 2.52, vara), (2.9, 3.3, B_G['D0']))), espejo=mv(t, ESP_G, (.92, 1.18, APU), (2.2, 2.5, ESP_G)), destello=(.8 + .2*math.sin(30*t))*pulso(t, 1.08, 1.24, 2.0, 2.25), base=(0, -.06 + .07*al - .06*sac + .05*fi, .04 + .10*ap), baseg=(5 - 6*al + 8*sac - 6*fi, 0, 0), cuello=(2, 0, 0), cab=(-4 - 8*al + 4*sac - 8*fi - 6*co, 8*ap + 14*co, 5*fi + 5*co), mira=(24*co, 0), parp=(.14 + .16*ap + .30*co, .14 + .16*ap + .30*co - .0*fi), ceno=(18*(1 - co), 18*(1 - co)), cejas=((.004 + .03*al + .03*fi + .02*co, 12 - 14*al - 18*fi - 14*co),)*2, boca=8*al + 16*fi + 5*ap, bigote=(-6 + 10*fi, 0),
              camaron=dict(mira=(10*math.sin(9*t)*ap, 0), brazos=((60 + 60*ap, 30), (60 + 60*ap, 30)), corta=.3), viento=.5, fx=junta(fx, polvo(t, .50, V(.52, .02, 1.1), 0, 3, .3, .7, .4), *[polvo(t, .58 + .055*i, LUNAS[i], (3 + i) % 10, 1, .2, 1.2, .5) for i in range(6)], *[estrella(t, h, CS + V(0, .72, -.15), i % 5, .75, .15) for i, h in enumerate(H[:7])], estrella(t, H[7], CS + V(0, .6, 0), 5, 2.4, .32), chispas(t, H[7], CS + V(0, .6, 0), 10, 0, 3.0, .7, 1.2, 1.0), estrella(t, 2.53, V(.62, 1.62, .72), 4, .6, .16)))

T_BES = 2.9; ZB = 2.55
def p_beso(t):
    """Se pinta la boca con el dedo, toma aire y tira tres besos de tinta, cada uno más grande. El tercero le deja la marca."""
    H = GOLPES['Beso']; L_ = [.73, .97, 1.22]; pi = pulso(t, .08, .22, .38, .50); ca = [pulso(t, a - .20, a - .06, a - .02, a + .03) for a in L_]; ti = [campana(t, a + .02, .09) for a in L_]; C_ = sum(ca); T_ = sum(ti); co = coqueto(t, 1.85, 2.9)
    def fx(e):
        o = {}
        for i, a in enumerate(L_):
            p0 = recuerda(e, ('bes', i), t, a, lambda: en_cab(e, (0, 1.22, .74))); p1 = V((0, .06, 0)[i], .70, ZB); u = (t - a)/(H[i] - a)
            if 0 <= u <= 1: p = mz(p0, p1, u) + V(.22*math.sin(TAU*u)*(-1)**i, .20*math.sin(math.pi*u), 0); o[f'FxBeso{i}'] = dict(p=p, g=mirando(p1 - p0) @ rz(rad(12*math.sin(9*u))), s=(.55 + .35*i + .5*u)*lim(u*8 + .15))
        if H[2] < t < 2.75: o['FxHuella'] = dict(p=V(-.125, .67, ZB - .115), g=(0, 180 + 47, 8), s=1.15*lim((t - H[2])*20)*lim((2.75 - t)*8))
        return o
    ded = br((.06 + .10*math.sin(TAU*3*t), 1.23, .64), (-.8, .2, .1), 11, en='cabeza', rizo=6, sal=(1, .4, 0), fija=.7)
    return g_(brazos=dict(D0=mv(t, B_G['D0'], (.05, .20, ded), (.40, .62, B_G['D0']), (1.95, 2.2, br((.16, 1.24, .66), (-.8, .4, .1), 10, en='cabeza', rizo=12, sal=(1, .4, 0))), (2.5, 2.8, B_G['D0']))), espejo=mv(t, ESP_G, (.05, .22, cu((.62, 1.12, .88), (-4, -78, -8))), (.42, .66, ESP_G)), base=(0, -.06 + .06*C_ - .05*T_, .04 - .12*C_ + .20*T_), baseg=(5 - 10*C_ + 13*T_, 0, 0), cuello=(2 - 4*C_ + 8*T_, 0, 0), cab=(-4 - 6*C_ + 8*T_ - 6*co, 14*pi, 4*(ti[0] - ti[1]) + 9*co), aplasta=1 + .06*C_ - .08*T_, mira=(24*pi, 0), parp=(.14 + .55*C_ + .75*T_ + .2*pi + .75*pulso(t, 2.15, 2.25, 2.45, 2.55), .14 + .55*C_ + .75*T_ + .2*pi), ceno=(8*(1 - pi - co), 8*(1 - pi - co)), cejas=((.02 + .02*C_ + .02*co, -6 - 8*co),)*2, boca=6*pi, beso=max(.0, min(1.2, 1.0*pulso(t, .50, .58, 1.40, 1.55) + .25*T_)), bigote=(6*C_ - 10*T_ + 10*co, 6*T_),
              camaron=dict(mira=(0, -8), brazos=((60 + 60*T_, 20), (60 + 60*T_, 20)), corta=.4), viento=.4 + T_, fx=junta(fx, *[corazones(t, a, V(0, 1.30, 1.0), 2, 2*i, (0, .5, .6), .05, .6, .7, .5) for i, a in enumerate(L_)], *[estrella(t, h, V(0, .72, ZB - .15), i, 1.1 + .35*i, .24) for i, h in enumerate(H)], gotas(t, H[0], V(0, .7, ZB), 5, 0, 1.8, .6, .9, .8) if t < H[1] else (gotas(t, H[1], V(0, .7, ZB), 6, 5, 2.0, .3, .9, .9, 1) if t < H[2] - .01 else gotas(t, H[2], V(0, .7, ZB), 12, 0, 2.9, .9, 1.4, 1.2, 2)), {'FxCharco': dict(p=V(0, .012, ZB), s=max(.002, .95*sube(t, H[2] + .10, H[2] + .35)*(1 - sube(t, 2.45, 2.8))))} if t > H[2] else {}, ting(t, 2.20, (-.40, 1.62, .60), 1.2, 0)))

T_HIP = 4.4; ZH0, ZH1 = 2.95, 1.52
def HIP(t): return K(t, (1.15, ZH0), (2.80, ZH1, 'l'), (3.1, ZH1))
def p_hipnosis(t):
    """«Mírame.» Los ojos se le vuelven espirales, los colores le corren por la piel y salen anillos. El rival camina solito, paso a paso,
    hasta quedar justo a la distancia de una cachetada."""
    h = GOLPES['Hipnosis'][0]; on = pulso(t, .45, .70, 2.70, 2.95); ab = pulso(t, .15, .50, 2.55, 2.85); s = math.sin(TAU*.8*t); q, w = cachetada(t, h, 1, z=ZH1 - .06, y=.70); car = pulso(t, h - .30, h - .14, h - .08, h); go = campana(t, h, .10); co = coqueto(t, 3.45, 4.4); f = ((t - .55)/.75) % 3.0; fase = lambda k: (lim((f - k)*2.2) - lim((f - k - 1.0)*3.0))*on if f >= k else 0.0
    ven = aire((.44, 1.15 + .05*s, 1.00), (.1, .6 + .35*math.sin(TAU*1.6*t), .7), 9, rizo=22 + 20*math.sin(TAU*1.6*t))
    def fx(e):
        o = {}; c = en_cab(e, (0, 1.52, .62)); d = V(0, .62, HIP(t) - .1)
        for i in range(6):
            u = ((t - .60)/1.10 + i/6) % 1.0; nac = t - u*1.10
            if .60 <= nac <= 2.62 and t < 2.85: o[f'FxHipno{i}'] = dict(p=mz(c, d, u), g=mirando(d - c) @ rz(2.4*t + i), s=max(.002, (.10 + .72*u**.8)*lim(u*10)*lim((1 - u)*7)))
        return o
    return g_(tono=dict(G=fase(0), R=fase(1), P=fase(2)), brazos=dict(D0=mez(mv(t, B_G['D0'], (.15, .45, ven), (2.70, 2.85, B_G['D0'])), q, w), I0=mv(t, B_G['I0'], (.15, .45, aire((-.46, 1.10 - .05*s, 1.00), (-.1, .6 - .35*math.sin(TAU*1.6*t), .7), 9, rizo=22 - 20*math.sin(TAU*1.6*t))), (2.70, 3.0, B_G['I0']))), base=(.05*s*on, -.06 + .05*ab, .04 + .10*ab + .24*go), baseg=(5 + 5*ab + 8*go, -10*car + 14*go, 3*s*on), cuello=(2 + 4*ab, 0, 0), cab=(-4 + 6*ab, -8*car - 6*go + 16*co, 6*s*on + 6*co), mareo=1.0 if on > .5 else 0.0, pup=.002 if on > .5 else 1.0, ritmo=dict(mareo=-9.0), mira=(0 if on > .1 else 24*co, 0), parp=(.02 + .12*(1 - on) + .30*co, .02 + .12*(1 - on) + .30*co), ceno=(10*(1 - co), 10*(1 - co)), cejas=((.03*on + .02*co, 6 - 16*on - 18*co),)*2, boca=5 + 3*s*on + 18*go, bigote=(-6 + 8*s*on, 0),
              espejo=mv(t, ESP_G, (.15, .5, cu((1.10, 1.34, .40), (-4, -40, -24))), (2.8, 3.2, ESP_G)), abanico=mv(t, ABA_G, (.15, .5, cu((-1.10, 1.30, .46), (-10, 20, 40))), (2.8, 3.2, ABA_G)), camaron=dict(mira=(14*s*on, -8), brazos=((60 + 30*s*on, 30), (60 - 30*s*on, 30)), corta=.3, ladea=10*s*on), viento=.4 + 1.6*go,
              fx=junta(fx, estrella(t, h, V(0, .78, ZH1 + .05), 0, 1.9, .28), chispas(t, h, V(0, .78, ZH1), 8, 0, 2.6, .55, 1.0, .9), onda(t, h + .02, V(0, .03, ZH1), 1.0, .4), brillos(t, .50, (0, 1.6, .9), 2, 0, .30, .4, .05, 1.0)))

T_PER_ = 4.2; CP = V(0, 0, 2.45)
def p_perfume(t):
    """«Agua de Pulpo.» Cuatro apretones al pobre pez y la nube se va juntando arriba del rival hasta que mira: una calavera con ojos de
    corazón que lo aprieta. Él se tapa la nariz con el abanico."""
    H = GOLPES['Perfume']; Q_ = [.56 + .22*i for i in range(4)]; ap = sum(campana(t, a, .09) for a in Q_); inf = sum(campana(t, a - .11, .08) for a in Q_); sa = pulso(t, .12, .45, 1.40, 1.75); ta = pulso(t, 1.62, 1.90, 3.35, 3.7); mor = sum(campana(t, h, .12) for h in H); fin = 3.05
    PF = cu((-.34, 1.24, 1.06), (0, 88, 6)); gx = 8*ap
    def fx(e):
        o = {}
        for i in range(10):
            j = i % 4; t0 = Q_[j] + .03*(i//4); a = recuerda(e, ('per', i), t, t0, lambda: boquilla(e)); an = i*2.4; b_ = CP + V(.62*math.sin(an), .55 + .50*((i*3) % 5)/5, .55*math.cos(an)); u = (t - t0)/.75
            if u < 0 or t > fin + .55: continue
            k = 1 - (1 - min(1, u))**2; p = mz(a, b_, k) + V(.05*math.sin(3*t + i), .05*math.sin(2.3*t + 2*i), 0); ju = sube(t, 1.65, 2.0); p = p*(1 - .30*ju) + (CP + V(0, .85, 0))*(.30*ju); ab = 1 + .8*sube(t, fin, fin + .5); p = CP + V(0, .8, 0) + (p - CP - V(0, .8, 0))*ab if t > fin else p; o[f'FxNube{i}'] = dict(p=p, g=(0, 40*t + 50*i, 10*math.sin(t + i)), s=max(.002, (.18 + .92*k)*(1 - .10*mor)*lim(u*10)*(1 - sube(t, fin, fin + .5))))
        s = K(t, (1.60, 0), (1.90, 1.15, 'r'), (2.0, 1.0), (fin, 1.0), (fin + .22, .002, 'a'))
        if 1.6 < t < fin + .22: o['FxCalavera'] = dict(p=CP + V(.03*math.sin(4*t), 1.34 - .50*mor + .05*math.sin(3*t), .10), g=(4 + 14*mor, -24 + 10*math.sin(2*t), 5*math.sin(3*t)), s=s*(1 + .10*mor))
        return o
    return g_(perfume=mv(t, PER_G, (.10, .42, PF), (1.45, 1.85, PER_G)), pez=1 - .42*ap + .38*inf, abanico=mv(t, ABA_G, (.10, .42, cu((-1.06, 1.16, .30), (-10, 30, 50))), (1.55, 1.85, cu((-.20, 1.04, .96), (-6, 0, 4))), (3.35, 3.75, ABA_G)), brazos=dict(I0=B_G['I0']), base=(0, -.06 - .03*ap, .04 - .05*ap - .06*ta), baseg=(5 + 4*sa - 6*ta, 6*sa, 0), cuello=(2, 0, 0), cab=(-4 - 6*sa - 3*ta + 3*ap, -12*sa + 6*ta, 8*sa - 4*ta), mira=(-6*sa, 4*ta), parp=(.14 + .30*sa + .5*ap + .10*ta, .14 + .30*sa + .5*ap + .10*ta), ceno=(8, 8), cejas=((.02 + .03*sa + .02*ta, -4 - 10*sa), (.012 + .03*sa + .04*ta, -4 - 10*sa)), boca=6*sa, bigote=(-6 + 10*sa, 0), aplasta=1 - .02*ap,
              camaron=dict(mira=(-20*sa, -8), brazos=((60 + 90*ta, 6), (60 + 90*ta, 6)), corta=.1), viento=.4 - 1.0*ta, fx=junta(fx, *[estrella(t, h, CP + V(.12*(-1)**i, .74, -.25), i, .9 + .1*i, .22) for i, h in enumerate(H)], corazones(t, H[0], CP + V(0, 1.0, 0), 5, 0, (0, .9, 0), .24, .8, .8, .9), marca(t, .80, 1.60, CP + V(0, .02, 0), .95) if not PARA_JUEGO else {}))

T_AUT = 4.4; CA = V(0, 0, 2.30); NT = len(TRAZOS); TR0, TR1 = .70, 2.12
def pluma_en(t):
    """Dónde va la punta de la pluma mientras escribe (y cuánto la levanta entre letra y letra)."""
    x = lim((t - TR0)/(TR1 - TR0))*NT; i = min(NT - 1, int(x)); f = x - i; T = TRAZOS[i]; k = f*(len(T) - 1); j = min(len(T) - 2, int(k)) if len(T) > 1 else 0; p = mz(T[j], T[min(len(T) - 1, j + 1)], k - j); al = 0.0
    if i and np.linalg.norm(TRAZOS[i - 1][-1] - T[0]) > .05 and f < .5: p = mz(TRAZOS[i - 1][-1], p, suave(f*2)); al = .16*math.sin(math.pi*min(1, f*2))
    return CA + p + V(0, .03 + al, 0)
def p_autografo(t):
    """Se saca la pluma de la peluca y la suelta: ella sola le firma el piso al rival mientras él dirige como orquesta. YO, con rúbrica. Tira
    un beso, y la firma revienta en tentáculos de tinta."""
    h = GOLPES['Autografo'][0]; sac = pulso(t, .10, .34, .44, .62); di = pulso(t, .55, .75, 2.05, 2.25); b1 = pulso(t, 2.28, 2.42, 2.52, 2.66); fi = pulso(t, 2.68, 2.80, 3.05, 3.35); co = coqueto(t, 3.4, 4.4); PT = pluma_en(t); q = (PT - CA)*V(1, 0, 1)
    con_ = aire((-.42 + .26*q[0], 1.22 + .10*math.sin(9*t), .92 + .16*q[2]), (.2, .55, .8), 9.5, rizo=8)
    def fx(e):
        o = {}; PL = lambda: en_pza(e, 'Pluma', e.P['Pluma'])
        if t <= .38: o['FxPlumon'] = dict(p=PL(), g=(20, 0, 60), s=.002)
        elif t >= 2.52: o['FxPlumon'] = dict(p=PL(), g=(-14, 300, 60), s=.002)
        else:
            a = recuerda(e, 'pl', t, .45, PL); PA = K(t, (.40, 1.0), (.55, 1.0), (2.52, 1.0)); ini = V(-.75, 1.75, .85); vib = 16*math.sin(TAU*5*t)*pulso(t, .7, .8, 1.95, 2.05)
            if t < .55: p, g_l = mz(a, ini, sube(t, .40, .55)), (20, 0, 60)
            elif t < TR0: u = suave((t - .55)/(TR0 - .55)); p, g_l = mz(ini, pluma_en(TR0), u) + V(0, .5*math.sin(math.pi*u), 0), (20*(1 - u) - 14*u, 0, 60*(1 - u) - 18*u)
            elif t < TR1: p, g_l = PT, (-14 + .4*vib, 0, -18 + vib)
            else: u = suave((t - TR1)/(2.50 - TR1)); p, g_l = mz(pluma_en(TR1), PL(), u) + V(0, .7*math.sin(math.pi*u), 0), (-14 - 360*u*0, 300*u, -18 + 78*u)
            o['FxPlumon'] = dict(p=p, g=g_l, s=.55 + .45*pulso(t, .40, .60, 2.2, 2.48))
        lat = 1 + .10*math.sin(TAU*6*t)*sube(t, 2.45, 2.7) if t > 2.45 else 1.0
        for i in range(NT):
            t0 = TR0 + (TR1 - TR0)*(i + .5)/NT
            if t0 <= t < h + .06: o[f'FxTrazo{i}'] = dict(p=CA + TRAZOS[i][0]*lat, s=lat)
        for i in range(8):
            a = TAU*i/8 + .3; r = .0 if i == 7 else .70; t0 = h + .02*(i % 3); u = (t - t0); c = CA + V(math.sin(a)*r, 0, math.cos(a)*r); s = K(u, (0, 0), (.10, 1.12, 'd'), (.18, 1.0), (.55, .95), (.85, 0, 'a'))
            if 0 <= u <= .85 and s > .01: o[f'FxTinta{i}'] = dict(p=c, g=ry(a) @ rx(rad(14)) if i != 7 else np.eye(3), s=s*(1.35 if i == 7 else .95))
        return o
    return g_(pluma=1 - lim((t - .38)*30)*(1 - lim((t - 2.46)*20)), brazos=dict(I0=mv(t, B_G['I0'], (.08, .32, br((-.62, 2.10, .05), (.2, .8, -.5), 10, en='cabeza', rizo=26, sal=(1, .5, 0), fija=.6)), (.42, .58, aire((-.72, 1.55, .80), (.1, .6, .7), 9.5, rizo=14)), (.60, .76, con_), (2.10, 2.36, br((-.10, 1.24, .66), (.7, .5, .2), 11, en='cabeza', rizo=8, sal=(1, .4, 0), fija=.6)), (2.50, 2.72, aire((-.50, 1.45, 1.10), (-.2, .6, .7), 10, rizo=10)), (3.1, 3.5, B_G['I0']))), base=(.05*q[0]*di, -.06 + .03*math.sin(9*t)*di + .06*fi, .04), baseg=(5 + 3*di - 8*fi, 8*q[0]*di, 0), cuello=(2, 0, 0), cab=(-4 + 7*di - 8*fi - 6*co, 10*q[0]*di - 10*sac + 16*co, 5*math.sin(6*t)*di + 6*co), mira=(20*q[0]*di + 24*co, -14*di), parp=(.14 + .20*di + .5*b1 + .28*co, .14 + .20*di + .28*co), ceno=(8*(1 - di - co), 8*(1 - di - co)), cejas=((.02 + .02*di + .03*fi, -4 - 8*di),)*2, boca=6*di + 24*fi, beso=1.0*b1, bigote=(-6 + 8*di, 0),
              camaron=dict(mira=(14*q[0]*di, -14*di), brazos=((60 + 40*math.sin(9*t)*di, 30), (60 - 40*math.sin(9*t)*di, 30)), corta=.3), viento=.4, fx=junta(fx, corazones(t, 2.52, V(-.35, 1.45, 1.2), 3, 0, (.2, -.45, 1.1), .05, .32, 1.0, .1), estrella(t, h, CA + V(0, .5, 0), 0, 2.4, .32), gotas(t, h, CA + V(0, .2, 0), 12, 0, 3.6, 1.0, 1.7, 1.4), onda(t, h, CA + V(0, .03, 0), 1.7, .45), {'FxCharco': dict(p=CA + V(0, .010, 0), s=max(.002, 1.25*sube(t, h, h + .16)*(1 - sube(t, 3.75, 4.2))))} if t > h else {}))

T_REF = 4.4; CR_ = V(0, 0, 2.35); REF = [V(-1.02, 0, 1.62), V(1.10, 0, 2.05), V(.42, 0, 3.45)]
def p_reflejos(t):
    """«¿Quién es el más lindo?» «Tú.» «Tú.» «Tú.» Del espejo saltan tres reflejos, rodean al rival y le pegan por turnos; después, los tres
    juntos. Él mira y se aplaude."""
    H = GOLPES['Reflejos']; al = pulso(t, .15, .45, 1.45, 1.80); J = [.70 + .20*i for i in range(3)]; em = sum(campana(t, a, .10) for a in J); ord_ = pulso(t, 2.62, 2.78, 2.86, 2.95); ap = pulso(t, 3.15, 3.35, 3.95, 4.2); fin = 3.42; ES_ = cu((.62, 1.36, .84), (-10, -14, -6))
    apl = lambda s: aire((s*(.10 + .26*abs(math.sin(TAU*2.2*t))), 1.05, .98), (-s*.2, .8, .4), 10, rizo=10); sen = aire((.12, 1.42, 1.05), (0, .3, 1), 10, rizo=2)
    def fx(e):
        o = {}
        for i in range(3):
            a = recuerda(e, ('ref', i), t, J[i], lambda: vidrio(e)); u = (t - J[i])/.42; c = REF[i]; yaw = math.degrees(math.atan2(CR_[0] - c[0], CR_[2] - c[2]))
            if u < 0 or t > fin + .1*i: continue
            pe = max(pulso(t, h - .07, h - .02, h + .12, h + .20) for h in (H[i], H[3])); lun = max(campana(t, h, .12) for h in (H[i], H[3])); d = uni(CR_ - c)
            if u < 1: p = mz(a, c, u) + V(0, .9*math.sin(math.pi*u), 0); s = .10 + .60*suave(u); g = (0, yaw*u + 360*(1 - u), 0)
            else: w = (u - 1)*.42; p = c + d*(.16*lun) + V(0, .05*abs(math.sin(TAU*1.4*t + i)), 0); s = .70*(1 + .10*math.exp(-8*w)*math.sin(24*w)); g = (0, yaw, 4*math.sin(TAU*1.4*t + i))
            s = s*lim((fin + .1*i - t)*9); o[('FxReflejoB' if pe > .5 else 'FxReflejo') + str(i)] = dict(p=p, g=g, s=max(.002, s))
        return o
    return g_(espejo=mv(t, ESP_G, (.12, .45, ES_), (1.5, 1.85, ESP_G)), destello=(.75 + .25*math.sin(24*t))*pulso(t, .42, .60, 1.25, 1.45), brazos=dict(D0=mv(t, B_G['D0'], (2.55, 2.76, sen), (2.95, 3.25, apl(1)), (3.95, 4.25, B_G['D0'])), I0=mv(t, B_G['I0'], (.15, .45, aire((-.55, 1.30, .70), (-.3, .9, .2), 9.5, rizo=18)), (1.5, 1.9, B_G['I0']), (2.95, 3.25, apl(-1)), (3.95, 4.25, B_G['I0']))), base=(0, -.06 + .06*al - .03*em + .04*ap, .04 - .05*em + .08*ord_), baseg=(5 - 5*al + 4*em + 5*ord_ - 4*ap, 0, 0), cuello=(2, 0, 0), cab=(-4 - 8*al - 8*ap, 12*al, 6*al + 5*ap), mira=(18*al, 6*al), parp=(.14 + .16*al, .14 + .16*al), feliz=(.95*ap, .95*ap), ceno=(12*(1 - al - ap), 12*(1 - al - ap)), cejas=((.01 + .03*al + .03*ap, 6 - 14*al - 16*ap),)*2, boca=6*al + 10*em + 18*ord_ + 12*ap, bigote=(-6 + 8*al + 10*ap, 0),
              camaron=dict(mira=(10*math.sin(5*t), -6), brazos=((60 + 60*ap, 30), (60 + 60*ap, 30)), corta=.3 + .7*ap*abs(math.sin(TAU*2.2*t)), salta=.05*ap*abs(math.sin(TAU*2.2*t))), viento=.4, fx=junta(fx, *[(lambda e, i=i: {k.replace('0', str(i)): v for k, v in estrella(t, J[i], recuerda(e, ('rf2', i), t, J[i], lambda: vidrio(e)), 0, 1.0, .22).items()}) for i in range(3)], *[polvo(t, J[i] + .42, REF[i], 3*i, 3, .35, .8, .5) for i in range(3)], *[estrella(t, H[i], CR_ + V(0, .72, 0) + uni(REF[i] - CR_)*.2, i, 1.1, .22) for i in range(3)] if t > 1.6 else [], estrella(t, H[3], CR_ + V(0, .8, 0), 5, 2.3, .3), chispas(t, H[3], CR_ + V(0, .8, 0), 10, 0, 3.0, .7, 1.2, 1.1), *[brillos(t, fin + .1*i - .05, REF[i] + V(0, .8, 0), 2, 2*i % 5, .3, .5, .06, 1.2) for i in range(3)]))

T_OVA = 4.8; CO = V(0, 0, 2.45); OVA = [CO + V(math.sin(i*2.39996 + .5), 0, math.cos(i*2.39996 + .5))*(.0 if i == 0 else .40 + .085*i) for i in range(8)]
def p_ovacion(t):
    """Se prende un foco (¿de dónde?). Canta una nota, saluda, y la platea le tira rosas. Pero las rosas tienen espinas y caen donde está
    el rival. La última la ataja él."""
    H = GOLPES['Ovacion']; fo = pulso(t, .10, .30, 3.95, 4.30); ca = pulso(t, .35, .60, 1.35, 1.55); re = pulso(t, 2.95, 3.25, 3.65, 3.95); vi = math.sin(TAU*6*t)*ca; s = math.sin(TAU*.9*t); mirar = pulso(t, 1.55, 1.75, 2.75, 2.95)
    can = lambda s_: aire((s_*.95, 1.42 + .06*vi*.3, .72), (s_*.6, .75, .2), 10, rizo=20, sal=(1, .4, 0)); rev = aire((.14, .84, .82), (-.8, -.1, .3), 10, rizo=18)
    def fx(e):
        o = {'FxFoco': dict(p=V(0, .02, .05), g=(0, 0, 0), s=max(.002, 1.30*fo)), 'FxPista': dict(p=V(0, .008, .05), s=max(.002, 1.30*fo))} if fo > .01 else {}
        for i, h in enumerate(H):
            if h - .42 < t < 3.55: o[f'FxRosa{i}'] = rosa_cae(t, h - .42, OVA[i], 3.55, i, 4.2)
            if h - .80 < t < h + .05 and not PARA_JUEGO: o[f'FxMira{i}'] = dict(p=OVA[i] + V(0, .012, 0), g=(0, 60*t, 0), s=max(.002, 1.0*lim((t - h + .80)*6)*lim((h + .05 - t)*14)))
        for i in range(10):
            u = ((t - 1.3)/2.2 + i*.1) % 1.0
            if 1.3 + .22*i < t < 4.0: o[f'FxPetalo{i}'] = dict(p=CO + V(1.3*math.sin(i*2.4 + 1), 3.8 - 3.7*u, 1.1*math.cos(i*2.4 + 1)) + V(.18*math.sin(u*9 + i), 0, .1*math.cos(u*7 + i)), g=(200*u + 40*i, 90*u + 60*i, 150*u), s=lim(u*8)*lim((1 - u)*8)*lim((4.0 - t)*5))
        return o
    return g_(brazos=dict(D0=mv(t, B_G['D0'], (.12, .45, can(1)), (1.45, 1.75, aire((.52, 1.05, 1.05), (.2, .3, .9), 9.5, rizo=14)), (2.85, 3.2, rev), (3.75, 4.2, B_G['D0'])), I0=mv(t, B_G['I0'], (.12, .45, can(-1)), (1.45, 1.75, B_G['I0']), (2.85, 3.2, aire((-.95, .75, .10), (-.8, .5, -.4), 9, rizo=26)), (3.75, 4.2, B_G['I0']))), base=(.04*s*ca, -.06 + .10*ca - .10*re + .03*sum(campana(t, h, .06) for h in H), .04), baseg=(5 - 14*ca + 26*re, 6*s*ca, 0), cuello=(2 - 4*ca + 10*re, 0, 0), cab=(-4 - 14*ca + 12*re, 10*s*ca, 5*s), aplasta=1 + .05*ca + .012*vi, mira=(0, 6*ca), parp=(.14 + .80*ca + .5*re, .14 + .80*ca + .5*re), ceno=(10*(1 - ca - re), 10*(1 - ca - re)), cejas=((.01 + .05*ca + .02*re, 4 - 20*ca - 10*re),)*2, boca=(34 + 6*vi)*ca + 8*mirar, lengua=1.0, bigote=(-6 + 14*ca + 4*vi, 0),
              espejo=mv(t, ESP_G, (.12, .45, cu((1.12, 1.62, .20), (-4, -34, -30))), (1.4, 1.8, ESP_G)), abanico=mv(t, ABA_G, (.12, .45, cu((-1.12, 1.58, .22), (-10, 14, 48))), (1.4, 1.8, ABA_G)), camaron=dict(mira=(0, 14*ca), brazos=((60 + 90*ca, 30), (60 + 90*ca, 30)), corta=.4 + .5*ca*math.sin(TAU*2*t), inclina=30*re), viento=.3,
              fx=junta(fx, notas(t, .50, 1.2, (.35, 1.75, .95), (.35, .8, .2)), *[estrella(t, h, OVA[i] + V(0, .55, 0), i % 5, .9 + .05*i, .2) for i, h in enumerate(H)], *[polvo(t, h, OVA[i], i % 10, 1, .15, .8, .4) for i, h in enumerate(H)], brillos(t, .30, (0, 1.6, .8), 4, 0, .95, .55, .08, 1.1), ting(t, 4.05, (.40, 1.72, .60), 1.3)))

_g = lambda n, T, f, e=.06, s=.25: (n, T, desde(f, p_guardia, e, s, T))
FISICOS = [_g('Abanico', T_ABA_, p_abanico), _g('Cachetadas', T_CAC, p_cachetadas), _g('Pirueta', T_PIR, p_pirueta), _g('Andanada', T_AND, p_andanada), _g('Cambio_look', T_LOO, p_cambio_look), _g('Falda', T_FAL, p_falda), _g('Peinazo', T_PEI_, p_peinazo), _g('Espejazo', T_ESZ, p_espejazo)]
RABIA = [_g('Berrinche', T_BER, p_berrinche)]
MAGICOS = [_g('Devuelve', T_DEV, p_devuelve), _g('Salon', T_SAL, p_salon), _g('Beso', T_BES, p_beso), _g('Hipnosis', T_HIP, p_hipnosis), _g('Perfume', T_PER_, p_perfume), _g('Autografo', T_AUT, p_autografo), _g('Reflejos', T_REF, p_reflejos), _g('Ovacion', T_OVA, p_ovacion)]
ATAQUES = FISICOS + RABIA + MAGICOS
TODOS = PC.CLIPS[:10] + ATAQUES + PC.CLIPS[10:]
def animar(m, solo=None, procesos=4): PC.animar(m, solo, TODOS, procesos)
