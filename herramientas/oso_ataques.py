"""Los ataques del Oso forzudo: ocho físicos y ocho mágicos, más la rabieta por Gramo.

Todos salen de lo mismo: un campeón de sumo que no mide su fuerza, su montaña de entrenar, el ring, la nieve y un lemming de treinta gramos que lo imita.

  Físicos   Palmadas      lluvia de palmadas, siete seguidas y la última con las dos manos
            Embestida     los puños al suelo, silencio... y sale como un tren
            Panzazo       salta y cae de panza
            Enganagatos   un aplauso en la nariz: de verdad es una jugada de sumo y de verdad se llama así
            Llave         el único agarre: te toma, te da dos vueltas y te suelta
            Losa          levanta un pedazo de ring y te lo da vuelta como panqueque
            Roca          saca un peñón de hielo del piso y lo tira (Gramo tira su piedrita)
            Montanazo     va a buscar la montaña al hoyo y la usa de martillo
  Rabia     Rabieta       ¡con Gramo no!
  Mágicos   Pisoton       pisa y brotan tres filas de púas de hielo
            Avalancha     tres bolas de nieve gigantes; Gramo corre arriba de la del medio
            Sal           la sal de la suerte: la tira al cielo y llueve brillando
            Aplauso       aplaude y dos manos de nieve aplauden con él
            Ventisca      se come una bola de nieve enorme, se le congela el cerebro y sopla una ventisca
            Abanicazo     la paleta de árbitro, tamaño oso, y un tornado de nieve
            Aurora        le salen seis brazos de aurora y pega con los ocho
            Osa_Mayor     prende las siete estrellas una por una y cae la zarpa

El segundo de cada golpe está en GOLPES: la animación, el video, el sonido y el juego lo leen de ahí. Todo lo que cae o corre avisa antes en el suelo.
"""
import math
import numpy as np
from prismas import *
import oso_clips as PC
from oso_clips import *
from oso_clips import _mz
from oso_actor import *
from actor import _lista
from oso_efectos import OSA

Fr = lambda *k: [q/30 for q in k]
GOLPES = dict(Palmadas=Fr(13, 18, 23, 28, 33, 38, 52), Embestida=Fr(44), Panzazo=Fr(40, 47), Enganagatos=Fr(26), Llave=Fr(27, 57, 66), Losa=Fr(34, 50), Roca=Fr(66), Montanazo=Fr(58),
              Rabieta=Fr(76, 92, 108), Pisoton=Fr(36, 39, 42, 45, 48, 51), Avalancha=Fr(42, 63), Sal=Fr(50, 54, 58, 62, 66, 70), Aplauso=Fr(54), Ventisca=Fr(84, 90, 96, 102, 108, 114), Abanicazo=Fr(34, 52, 58, 64, 70), Aurora=Fr(54, 58, 62, 66, 70, 74, 78, 88), Osa_Mayor=Fr(112))
NOTAS_O = Fr(22, 32, 42, 52, 62, 72, 82)          # cuándo se prende cada estrella de la Osa Mayor (lo lee también el sonido)
ZT = 1.32          # dónde está el rival
PARA_JUEGO = False          # True: las marcas del suelo las pone el juego
def M_(t, t0, t1, c, s, k=0): return {} if PARA_JUEGO else marca(t, t0, t1, c, s, k)
def F_(t, t0, t1, p, yaw=0.0, s=1.0, k=0): return {} if PARA_JUEGO else franja(t, t0, t1, p, yaw, s, k)
def pies_g(z=0.0, D=(0, 0, 0, 0), I=(0, 0, 0, 0)):
    """Los pies de la guardia, corridos: x, y, z, talón de cada uno."""
    return dict(D=pie(x=.110 + D[0], y=D[1], z=.060 + z + D[2], talon=D[3], giro_=26), I=pie(x=-.110 + I[0], y=I[1], z=-.050 + z + I[2], talon=I[3], giro_=-30))
def camina(t, *S, alto=.07):
    """Camina en el mundo: tramos (desde, hasta, z0, z1, pasos). Devuelve z del cuerpo y los pies de guardia, cada uno clavado mientras pisa."""
    zc = S[0][2]; z = dict(D=S[0][2], I=S[0][2]); y = dict(D=0.0, I=0.0)
    for a, b, z0, z1, n in S:
        if t < a: break
        h = (b - a)/n; zc = z0 + (z1 - z0)*suave((t - a)/(b - a)); z = dict(D=z0, I=z0); y = dict(D=0.0, I=0.0)
        for k in range(n):
            l = 'DI'[k % 2]; u = lim((t - a - k*h)/h); q1 = z1 if k >= n - 2 else z0 + (z1 - z0)*min(1, (k + 1.5)/n)
            if u > 0: z[l] = z[l]*(1 - suave(u)) + q1*suave(u); y[l] = alto*math.sin(math.pi*u) if u < 1 else 0.0
    return zc, pies_g(0, (0, y['D'], z['D'], 120*y['D']), (0, y['I'], z['I'], 120*y['I']))
def cara(c, p, x=0.0): return 3 - c - p + x          # cuánto tiene que levantar la cabeza para no mirar el piso
def EMP(l, x=.13, y=.98, z=.70, en='pecho'): return palma_en(sg[l], (sg[l]*x, y, z), (sg[l]*.12, 1, .10), (0, .05, 1), en, codo=(1, -.5, -.3))          # la palma que empuja
def PUNO(l, x, y, z, en='pecho', codo=(1, -.3, -.6)): return mano((sg[l]*x, y, z), en, codo=codo)
def palmas(t, h, p, tam=1.0, k=0, dura=.24, va=.42, g=(0, 0, 0)):
    """La palma de luz que sigue de largo cuando la mano frena."""
    u = (t - h)/dura
    return {f'FxPalma{k % 8}': dict(p=np.asarray(p, float) + mat(g) @ V(0, 0, va*(1 - (1 - u)**2)), g=g, s=max(.002, tam*(.75 + .45*u)*lim((1 - u)*2.2)))} if 0 <= u <= 1 else {}
def rayas(t, a, b, c, n=5, L=1.0, R=.5, yaw=0.0):
    if not a < t < b: return {}
    out = {}; Ry = ry(rad(yaw))
    for i in range(n): u = ((t - a)/.22 + i/n) % 1.0; q = 2.4*i + 1; out[f'FxRaya{i}'] = dict(p=np.asarray(c, float) + Ry @ V(math.sin(q)*R, .15 + .30*(i % 4), .6 - 1.3*u), g=Ry, s=L*math.sin(math.pi*u)*lim((t - a)*12)*lim((b - t)*12))
    return out
def bolon(e, l='D'): return e._en(l)[1]((0, 0, 0))

# ------------------------------------------------------------------------------ físicos
T_PAL = 2.7
def p_palmadas(t):
    """La lluvia de palmadas: avanza empujando de a una mano, más rápido de lo que uno espera de alguien así de ancho, y cierra con las dos. Gramo
    palmotea el aire al mismo ritmo."""
    H = GOLPES['Palmadas']; z, PP = camina(t, (.12, .42, 0, .12, 2), (.55, 1.25, .12, .30, 4), (2.00, 2.55, .30, 0, 4), alto=.05); ex = {'D': 0.0, 'I': 0.0}
    for k, h in enumerate(H[:6]): l = 'DI'[k % 2]; ex[l] = max(ex[l], K(t, (h - .13, 0), (h, 1, 'a'), (h + .05, 1), (h + .20, 0)))
    ca = pulso(t, 1.32, 1.50, H[6] - .10, H[6]); fi = K(t, (H[6] - .10, 0), (H[6], 1, 'a'), (1.98, 1), (2.20, 0)); ret = ex['D'] - ex['I']; ju = pulso(t, .10, .34, 1.95, 2.35)
    A = lambda l: dict(FRENTE[l]) if ju <= 0 else [(1 - ju, FRENTE[l]), (ju*(1 - lim(ex[l] + ca + fi)), EMP(l, .26, .96, .46)), (ju*ex[l]*(1 - lim(ca + fi)), EMP(l, .07, 1.12, .76)), (ju*ca*(1 - fi), EMP(l, .30, .92, .36)), (ju*fi, EMP(l, .15, 1.20, .78))]
    def w(L): s_ = sum(q[0] for q in _lista(L)); return [(q[0]/s_, q[1]) for q in _lista(L)]
    pe_ = 9 + 6*ju - 14*ca + 13*fi
    return g_(raiz=(0, -.080 - .05*ca - .02*fi, .010 + z + .10*fi - .05*ca), girar=(0, -12*(1 - ju), 0), hombros=((0, 0, .11*lim(ex['D'] + fi) - .03*ex['I']), (0, 0, .11*lim(ex['I'] + fi) - .03*ex['D'])), cadg=(9, -9*ret, 0), pecho=(pe_, -25*ret, 3*ret), cab=(cara(9, pe_), 8*(1 - ju) + 26*ret, 0), manos=dict(D=w(A('D')), I=w(A('I'))), puno=(.06, .06), pies=PP, boca=10*lim(ex['D'] + ex['I']) + 24*fi, ceno=(18, 18),
              gramo=dict(brazos=((10, 95 + 40*ex['D'] + 40*fi), (10, 95*ju + 40*ex['I'] + 40*fi)), aplasta=1 + .06*ret, boca=1.0*(ju > .5)), fx=junta(M_(t, .12, H[0] - .08, (0, 0, ZT), .55), *[palmas(t, h, ((-1)**k*.10, .80 + .06*(k % 3), 1.02 + .02*k), .85, k) for k, h in enumerate(H[:6])], palmas(t, H[6], (0, .94, 1.22), 2.0, 6, .34, .70), *[estrella(t, h, V((-1)**k*.10, .80 + .06*(k % 3), 1.22), k % 6, .70, .16) for k, h in enumerate(H[:6])], estrella(t, H[6], V(0, .92, 1.36), 0, 1.9, .30), onda(t, H[6], (0, 0, 1.2), .9, .4, .7), puff(t, H[6], (0, .02, .55), 0, 8, .9, .5), rayas(t, H[0] - .1, 1.36, (0, .5, 1.0), 5, .55, .42)))

T_EMB, ZE = 3.4, 1.75
def p_embestida(t):
    """El arranque: rodilla, puño, el otro puño. Silencio. La mirada. Y sale con todo de una vez; frena dejando dos zanjas y vuelve a su lugar trotando."""
    h = GOLPES['Embestida'][0]; ag = pulso(t, .10, .50, 1.12, 1.20); p1, p2 = sube(t, .22, .46), sube(t, .62, .84); te = temb(t, 14)*pulso(t, .86, 1.0, 1.10, 1.14); f = K(t, (1.16, 0), (h + .06, 1, 'a'), (1.75, 1)); fr = pulso(t, h, h + .10, 1.95, 2.25); go = pulso(t, 1.14, 1.22, h + .06, h + .22)
    if t < 1.16: z, PP = 0.0, pies_g(0, (.04*ag, 0, -.10*ag, 0), (-.04*ag, 0, -.20*ag, 26*ag))
    elif t < h + .10: z = ZE*f; u = (t - 1.16)/(h + .10 - 1.16); a = TAU*2.0*u; PP = pies_g(z - .10, (0, .12*max(0, math.sin(a)), .22*math.cos(a), 30*max(0, math.sin(a))), (0, .12*max(0, -math.sin(a)), -.22*math.cos(a), 30*max(0, -math.sin(a)))); PP = pasa(PP, pies_g(ZE), sube(t, h, h + .10))
    else: z, PP = camina(t, (h + .5, 3.05, ZE, 0, 8), alto=.08)
    BAJO = lambda l, q: palma_en(sg[l], (sg[l]*.26, .10, .52), (0, -.6, .7), (0, -1, -.3), 'mundo', codo=(1.1, .3, -.4))
    HOM_ = dict(D=palma_en(1, (.16, .92, .54), (-.6, .7, .2), (0, 0, 1), codo=(1.2, -.2, .5)), I=palma_en(-1, (-.16, .84, .54), (.6, .7, .2), (0, 0, 1), codo=(1.2, -.2, .5)))
    pe_ = 9 + 34*ag + 22*go - 10*fr
    return g_(raiz=(0, -.070 - .13*ag - .03*go - .05*fr + .006*te, .010 + z - .06*ag), girar=(0, -12*(1 - lim(t*3))*(t < 2) - 12*sube(t, 2.9, 3.3), 0), cadg=(9 + 12*ag + 6*go, 0, 0), pecho=(pe_, 0, 0), cab=(cara(9 + 12*ag + 6*go, pe_, -2*ag), 8*(t > 2.9)*sube(t, 2.9, 3.3) + 8*(1 - lim(t*3)), 0), aplasta=1 - .03*ag + .05*go - .05*campana(t, h, .08),
              manos=dict(D=mv(t, FRENTE['D'], (.18, .46, BAJO('D', 0)), (1.14, 1.24, HOM_['D']), (h + .02, h + .16, EMP('D', .20, 1.14, .72)), (2.0, 2.4, FRENTE['D'])), I=mv(t, FRENTE['I'], (.58, .84, BAJO('I', 0)), (1.14, 1.24, HOM_['I']), (h + .02, h + .16, EMP('I', .20, 1.14, .72)), (2.0, 2.4, FRENTE['I']))), puno=(.10 + .75*p1*(t < 1.2), .10 + .75*p2*(t < 1.2)), pies=PP, rodillas=1.1, viento=(0, 0, -4.0*go), boca=26*go, ceno=(18, 18), parp=(.10 + .16*ag,)*2, pup=1 - .22*ag, orejas=((-18*go, 0),)*2,
              gramo=dict(brazos=((10, 120 - 90*p1*(t < 1.12)), (30 + 60*go, 60*p2*(t < 1.12))), giro=(20*ag*0 - 26*go, 0, 0), boca=1.0*(t > 1.1 and t < 1.9), aplasta=1 - .1*ag, ojos='cierra' if go > .4 else 'abre', paleta=1.0), fx=junta(F_(t, .20, h - .06, (0, 0, .55), 0, .72), ting(t, .98, lambda e: en_cab(e, (.10, 1.33, .36)), .9, 0, .3), puff(t, .46, (.28, .02, .55), 0, 3, .45, .16, .4), puff(t, .84, (-.28, .02, .55), 3, 3, .45, .16, .4), puff(t, 1.17, (0, .03, -.25), 0, 12, 1.4, .75, .7, .2, dire=None) if False else puff(t, 1.17, (0, .03, -.25), 0, 12, 1.4, .75, .7, .2),
              rayas(t, 1.18, h + .05, (0, .4, z + .1), 6, 1.2, .60), estrella(t, h, V(0, .80, ZE + .66), 0, 2.2, .30), onda(t, h, (0, 0, ZE + .4), 1.2, .5, 1.0), chispas(t, h, V(0, .8, ZE + .6), 10, 0, 2.6, .5), *[puff(t, h + .06 + .09*k, ((-1)**k*.30, .02, ZE + .15 + .05*k), 3*(k % 4), 3, .7, .22, .45) for k in range(4)]))

T_PAN = 3.5
def p_panzazo(t):
    """Se agacha, mira para arriba, se tira... y por un momento es de noche. Rebota en su propia panza y se levanta de un envión."""
    h, h2 = GOLPES['Panzazo']; Z = 1.10; ag = pulso(t, .12, .50, .62, .74); u = lim((t - .70)/(h - .70)); vu = float(.70 < t < h); r2 = K(t, (2.30, 0), (2.62, 1), (2.90, 1)); v2 = lim((t - 2.42)/.46)
    pit = K(t, (.70, 0), (.95, 24), (h - .02, 88, 'a'), (2.28, 88), (2.42, 80), (2.86, 0)); y = 1.02*4*u*(1 - u) if vu else 0.0; b1 = campana(t, (h + h2)/2, (h2 - h)/2) if h < t < h2 else 0.0; b2 = campana(t, h2 + .13, .13) if h2 < t < h2 + .26 else 0.0; su = 4*v2*(1 - v2)*.40 if 0 < v2 < 1 else 0.0; tie = float(t >= h)*(1 - suave(v2)); z = Z*suave(u)*(t < h) + (Z*(1 - suave(v2)))*(t >= h); yb = -.075*tie + .20*b1 + .07*b2
    AIRE = dict(D=pc(x=.10, y=.0, z=-.02, talon=34, g=20), I=pc(x=-.10, y=.0, z=-.02, talon=34, g=-20)); PP = pies_g(0, (.05*ag, 0, 0, 0), (-.05*ag, 0, 0, 0)) if t < .72 else (AIRE if t < 2.80 else pasa(pies_g(Z*(1 - suave(v2)), (0, .04*(1 - v2), 0, 0), (0, .04*(1 - v2), 0, 0)), pies_g(0), sube(t, 2.8, 2.9)))
    SUP = lambda l: mano((sg[l]*.60, 1.34, .10), codo=(1, .2, -.5), g=palma(sg[l], (sg[l]*.5, 1, 0), (0, 0, 1))); LAG = lambda l: palma_en(sg[l], (sg[l]*.66, 1.02, .30), (sg[l]*.5, .8, 0), (0, 0, 1), codo=(1, .2, -.5)); EMPJ = lambda l: palma_en(sg[l], (sg[l]*.36, .92, .50), (0, 1, 0), (0, 0, 1), codo=(1.2, -.3, -.6))
    lib = float(t > .72)*(1 - suave(lim((t - 2.76)/.1)))
    return g_(raiz=(0, (-.070 - .13*ag)*(1 - lib) + y + yb + su - .05*campana(t, 2.98, .12), .010*(1 - lib) + z), girar=(pit, -12*(1 - lim(t*3)) - 12*sube(t, 3.0, 3.4), 0), eje=(0, .60, 0), aplasta=1 + .06*vu*(1 - u) - .04*ag, panza=-.20*campana(t, h + .02, .07) + .12*b1 - .12*campana(t, h2 + .02, .06), cadg=(9*(1 - lib) + 6*ag, 0, 0), pecho=(9*(1 - lib) + 10*ag - 10*lib, 0, 0), cab=(-15*(1 - lib) - 26*ag*(t < .7) - 58*lib, 8*(1 - lim(t*3)) + 8*sube(t, 3.0, 3.4), 0),
              manos=dict(D=mv(t, FRENTE['D'], (.12, .46, CUELGA['D']), (.64, .92, SUP('D')), (h - .06, h + .06, LAG('D')), (2.0, 2.24, EMPJ('D')), (2.62, 3.0, FRENTE['D'])), I=mv(t, FRENTE['I'], (.12, .46, CUELGA['I']), (.64, .92, SUP('I')), (h - .06, h + .06, LAG('I')), (2.0, 2.24, EMPJ('I')), (2.62, 3.0, FRENTE['I']))), puno=(.08, .08), pies=PP, rodillas=1.0, boca=24*vu + 10*ag + 12*b1 + 8*pulso(t, h2 + .2, h2 + .4, 1.95, 2.2), feliz=(.95*pulso(t, h2 + .15, h2 + .3, 1.95, 2.15),)*2, ceno=(16*(1 - lib), 16*(1 - lib)), parp=(.10, .10),
              gramo=dict(brazos=((40 + 100*vu, 60*ag), (40 + 100*vu, 60*ag)), giro=(-50*lib*(t < 2.5), 0, 0), ojos='cierra' if vu or b1 > 0 else 'abre', boca=1.0*(vu + b1 > 0), salta=.10*b1 + .06*b2), viento=(0, 2.0*vu*(u > .5), 0), fx=junta(M_(t, .30, h, (0, 0, Z + .15), .95), puff(t, .74, (0, .02, 0), 0, 8, .9, .5), puff(t, h, (0, .03, Z + .1), 0, 12, 1.9, 1.15, .9, .30), onda(t, h, (0, 0, Z + .1), 1.75, .6, 1.4), onda(t, h2, (0, 0, Z + .1), 1.1, .45, .7, 1), grieta(t, h, 2.5, (0, 0, Z + .1), 1.25), trozos(t, h, (0, .1, Z + .1), 12, fuerza=3.2, abre=1.5), copos(t, h + .05, (0, .4, Z), 12, 0, 1.1, 1.5, .1, 1.1, .8), estrella(t, h, V(0, .30, Z + .75), 0, 1.6, .25), puff(t, 2.92, (0, .02, 0), 0, 6, .8, .4)))

T_ENG = 2.5
def p_enganagatos(t):
    """Levanta las manos con toda solemnidad... y te aplaude en la nariz. No duele: te vuela los bigotes y te manda para atrás. Le causa una gracia bárbara."""
    h = GOLPES['Enganagatos'][0]; ab = pulso(t, .10, .50, h - .12, h - .02); cl = K(t, (h - .12, 0), (h, 1, 'a'), (h + .22, 1), (h + .46, 0)); ri = pulso(t, 1.22, 1.40, 2.05, 2.30); rr = abs(math.sin(TAU*2.8*t))*ri; z, PP = camina(t, (.20, .60, 0, .16, 2), (1.95, 2.35, .16, 0, 2), alto=.04)
    A = lambda l: palma_en(sg[l], (sg[l]*(.62 - .595*cl), 1.02 + .06*ab, .50 + .22*cl), (sg[l]*.1, .55, 1 - .4*ab), (-sg[l], 0, .10), codo=(1.1, -.2, -.3)); pe_ = 9 - 12*ab + 9*cl - 4*ri
    return g_(raiz=(0, -.070 + .02*ab - .02*cl - .010*rr, .010 + z + .05*cl), girar=(0, -12 + 12*pulso(t, .1, .4, 1.9, 2.3), 0), cadg=(9, 0, 0), pecho=(pe_, 0, 0), cab=(cara(9, pe_) - 6*ab + 4*rr, 8 - 8*pulso(t, .1, .4, 1.9, 2.3), 3*math.sin(TAU*1.4*t)*ri), panza=.03*rr, manos=dict(D=mv(t, FRENTE['D'], (.08, .42, A('D')), (1.20, 1.45, PANZA_M['D']), (2.05, 2.32, FRENTE['D'])), I=mv(t, FRENTE['I'], (.08, .42, A('I')), (1.20, 1.45, PANZA_M['I']), (2.05, 2.32, FRENTE['I']))), puno=(.04, .04), pies=PP,
              parp=(.10 + .60*ab*(t < h - .1),)*2, ceno=(16*(1 - ri), 16*(1 - ri)), cejas=((-.004 + .02*lim(ab + ri), 17*(1 - ri) - 8*ri),)*2, feliz=(.95*ri, .95*ri), boca=12*cl*(t < 1.2) + (12 + 12*rr/max(.01, ri) if ri > .01 else 0)*ri, orejas=((-10*cl, 0),)*2, gramo=dict(brazos=((14 + 60*rr, 90*ab + 90*cl*(t < 1.2)), (14 + 60*rr, 90*ab + 90*cl*(t < 1.2))), ojos='risa' if ri > .3 else 'abre', boca=1.0*(ri > .3), giro=(-10*rr, 0, 0)),
              fx=junta(M_(t, .10, h - .06, (0, 0, ZT + .05), .62), estrella(t, h, V(0, 1.02, .98), 0, 2.3, .28), brillos(t, h, (0, 1.02, 1.0), 5, 0, .45, .4, .02, 1.5), *[(lambda u, i: {f'FxAire{i}': dict(p=V(0, 1.0 - .25*u, .95 + 1.5*u), g=(0, 0, 30*i), s=max(.002, (.5 + 1.5*u)*lim((1 - u)*3)))} if 0 < u < 1 else {})((t - h - .05*i)/.36, i) for i in range(3)], copos(t, h, (0, 1.1, 1.1), 10, 0, .7, .9, .5, 1.0), puff(t, h + .03, (0, .02, 1.0), 0, 8, .9, .7)))

T_LLA = 4.0
def yaw_llave(t): return K(t, (1.02, 0), (1.90, 720, 'a'), (2.02, 720)) % 720 if t < 1.90 else 0.0
def p_llave(t):
    """El único que te agarra, y te avisa: la marca primero, los brazos abiertos después. Te toma del cinturón, dos vueltas, y chau. Queda mareado y Gramo también."""
    ga, su_, _ = GOLPES['Llave']; ab = pulso(t, .10, .45, ga - .10, ga); ag = K(t, (ga - .12, 0), (ga, 1, 'a'), (su_, 1), (su_ + .10, 0)); gi = pulso(t, 1.02, 1.3, su_ - .02, su_ + .1); yw = yaw_llave(t); ti = K(t, (su_ - .04, 0), (su_ + .08, 1, 'd'), (2.30, 1), (2.6, 0)); ma = pulso(t, 2.25, 2.5, 3.30, 3.60); s = math.sin(TAU*.9*(t - 2.3))*ma
    z = .16*pulso(t, ga - .22, ga, 1.0, 1.2); PP = pies_a(yw, .10, 0, math.sin(rad(yw*1.5))) if 1.02 < t < su_ else pies_g(0, (0, .05*campana(t, ga - .1, .08), z + .06*ti, 0), (0, 0, z*.4 - .04*ti, 16*ti)); PP = pasa(PP, pies_g(0), sube(t, 2.3, 2.6)) if t > 2.3 else PP
    AB = lambda l: palma_en(sg[l], (sg[l]*.66, .98, .40), (sg[l]*.4, .5, 1), (-sg[l], 0, .4), codo=(1.1, -.2, -.4)); TO = lambda l: palma_en(sg[l], (sg[l]*.20, .84, .72), (-sg[l]*.15, .2, 1), (-sg[l], 0, .1), codo=(1.2, -.2, -.3)); SO = lambda l: palma_en(sg[l], (sg[l]*.30, 1.12, .74), (sg[l]*.2, .5, 1), (-sg[l]*.4, .2, 1), codo=(1, -.4, -.3)); TA = mano((.52, .78, .28), codo=(1, -.3, -.6)); TB = mano((-.52, .78, .28), codo=(1, -.3, -.6))
    pe_ = 9 - 5*ab + 8*ag - 16*gi + 12*ti
    return g_(raiz=(.03*s, -.080 - .04*ag, .010 + z*.8 + .04*ti), girar=(4*math.cos(TAU*.9*(t - 2.3))*ma - 7*gi, yw - 12*(1 - pulso(t, .05, .3, 3.5, 3.9)), -6*s), cadg=(9, 0, 0), pecho=(pe_, 0, -5*s), cab=(cara(9, pe_, -4*ma), 8*(1 - pulso(t, .05, .3, 3.5, 3.9)), -9*math.sin(TAU*.9*(t - 2.3) + 1)*ma), manos=dict(D=mv(t, FRENTE['D'], (.08, .40, AB('D')), (ga - .12, ga, TO('D')), (su_ - .03, su_ + .06, SO('D')), (2.25, 2.55, TA), (3.45, 3.85, FRENTE['D'])), I=mv(t, FRENTE['I'], (.08, .40, AB('I')), (ga - .12, ga, TO('I')), (su_ - .03, su_ + .06, SO('I')), (2.25, 2.55, TB), (3.45, 3.85, FRENTE['I']))), puno=(.10 + .60*ag, .10 + .60*ag), pies=PP,
              mareo=1.0 if ma > .35 else 0.0, parp=(.10 - .04*ma,)*2, ceno=(17*(1 - ma),)*2, bajo=(.25*(1 - ma),)*2, cejas=((-.004 + .024*ma, 17 - 28*ma),)*2, boca=10*ab + 22*gi + 20*ti*(t < 2.2) + 10*ma, viento=(0, 0, 0), ritmo=dict(lengua=9.0, mareo=9.0),
              gramo=dict(brazos=((14 + 70*ab + 90*gi, 40*ag), (14 + 70*ab + 90*gi, 40*ag)), giro=(0, 0, -20*gi - 9*s), ojos='cierra' if gi > .3 else ('risa' if ma > .4 else 'abre'), boca=1.0*(gi > .3 or ma > .4), cab=(0, 0, 16*s)), fx=junta(M_(t, .06, ga - .04, (0, 0, ZT - .15), .62), estrella(t, ga, V(0, .74, 1.0), 0, .9, .2), *[(lambda a, i: {f'FxRaya{i}': dict(p=V(math.sin(a)*1.35, .45 + .22*(i % 3), math.cos(a)*1.35), g=(0, math.degrees(a) + 90, 0), s=1.2*gi)})(rad(yw) - .5 - .9*i, i) for i in range(6) if gi > .05], puff(t, 1.25, (0, .02, 0), 0, 6, .9, .7), puff(t, 1.60, (0, .02, 0), 6, 6, 1.0, .8, semi=1), palmas(t, su_, (0, .95, 1.1), 1.5, 0, .30, .8), onda(t, su_, (0, 0, .5), 1.0, .4, .6),
              {f'FxEstrella{3 + i}': dict(p=V(math.sin(t*5 + TAU*i/3)*.36, 1.86, math.cos(t*5 + TAU*i/3)*.36), g=(0, 200*t, 0), s=.55*ma) for i in range(3)} if ma > .02 else {}))

T_LOS, ZL = 3.6, 2.00
def p_losa(t):
    """Mete las garras en el ring, tira y sale un pedazo entero con raíces y todo. Lo da vuelta como un panqueque, con lo que tenga arriba. Después empareja el piso con el pie."""
    h, h2 = GOLPES['Losa']; ba = pulso(t, .12, .55, .92, 1.10); te = temb(t, 15)*pulso(t, .60, .70, .92, 1.0); le = K(t, (.94, 0), (h, .42, 'a'), (h2, 1, 'a')); al = pulso(t, 1.00, 1.22, 1.75, 2.05); em = pulso(t, 2.35, 2.55, 2.95, 3.20); pa = abs(math.sin(TAU*2.1*(t - 2.45)))*em; an = 178*le
    GA = lambda l: palma_en(sg[l], (sg[l]*.30, .06 + .02*te, .74), (0, -.8, .8), (0, .5, 1), 'mundo', codo=(1.1, .3, -.4)); r = 1.28; ZB = ZL - r*math.cos(rad(min(an, 105))); YB = r*math.sin(rad(min(an, 105)))
    SI = lambda l: palma_en(sg[l], (sg[l]*.30, min(1.30, .08 + YB), min(ZB, 1.05) - .02), (0, 1, .3), (0, .3, 1), 'mundo', codo=(1.1, -.2, -.4)); EM = lambda l: EMP(l, .26, 1.06, .76); pe_ = 9 + 34*ba - 8*al
    return g_(raiz=(0, -.070 - .15*ba + .03*al + .005*te, .010 + .10*ba + .10*al), girar=(0, -12*(1 - pulso(t, .05, .35, 3.1, 3.5)), 0), cadg=(9 + 18*ba, 0, -3*em), pecho=(pe_, 0, 2*te), cab=(cara(9 + 18*ba, pe_, 4*ba + 10*em), 8*(1 - pulso(t, .05, .35, 3.1, 3.5)), 0), manos=dict(D=mv(t, FRENTE['D'], (.12, .50, GA('D')), (.94, .98, SI('D')), (h2 - .30, h2 - .12, EM('D')), (2.0, 2.3, CADERA_['D']), (3.15, 3.5, FRENTE['D'])), I=mv(t, FRENTE['I'], (.16, .54, GA('I')), (.94, .98, SI('I')), (h2 - .30, h2 - .12, EM('I')), (2.0, 2.3, CADERA_['I']), (3.15, 3.5, FRENTE['I']))), puno=(.35*ba + .08, .35*ba + .08),
              pies=dict(D=pie(x=.12 - .06*em, y=.12*pa, z=.10*lim(ba + al) + .16*em + .06, talon=-16*pa, giro_=24), I=pie(x=-.12, z=-.10*lim(ba + al) - .05, giro_=-28)), rodillas=1.1, boca=10*ba + 22*al*(t < 1.7) + 6*em, parp=(.10 + .5*pulso(t, .6, .7, .92, 1.0) + .1*em,)*2, ceno=(16*(1 - em),)*2, mira=(0, 14*em), cejas=((-.004 + .012*em, 17*(1 - em)),)*2, gramo=dict(brazos=((14, 60*ba + 150*al), (14, 60*ba + 150*al)), aplasta=1 - .12*ba + .1*al, ojos='cierra' if te else 'abre', boca=1.0*(al > .3), cab=(12*em, 0, 0)),
              fx=junta(M_(t, .10, .96, (0, 0, ZT), .66), grieta(t, .56, .96, (0, 0, ZT), .75), {'FxHueco': dict(p=V(0, .004, ZL), g=(0, 180, 0), s=lim((3.45 - t)*3))} if .94 < t < 3.45 else {}, {'FxLosa': dict(p=V(0, .02 + .06*math.sin(rad(an)), ZL), g=rx(rad(an)) @ ry(math.pi), s=lim((2.62 - t)*8))} if .60 < t < 2.62 else {}, puff(t, .58, (0, .03, .78), 0, 5, .6, .4, .45), puff(t, .98, (0, .05, .85), 5, 7, .9, .5, .5), trozos(t, 1.0, (0, .2, 1.2), 8, fuerza=3.4, abre=1.1), estrella(t, h, V(0, .55, 1.45), 0, 1.4, .25), puff(t, h2, (0, .04, ZL + .65), 0, 12, 1.5, .9, .8, .25), onda(t, h2, (0, 0, ZL + .6), 1.3, .5, 1.0), trozos(t, 2.55, (0, .10, ZL + .6), 12, abre=1.0, fuerza=1.6, dura=.7) if t > 2.0 else {}, puff(t, 2.56, (0, .04, ZL + .6), 0, 10, 1.2, .7), copos(t, h2, (0, .5, ZL + .6), 10, 0, .9, 1.2, .2, 1.0, .5)))

T_ROC, ZR = 3.9, 2.45
def p_roca(t):
    """Un pisotón y salta un peñón de hielo. Lo ataja con las dos manos, lo hace girar en un dedo y lo tira. Gramo tira su piedrita: llega hasta sus propios pies."""
    h = GOLPES['Roca'][0]; pi = pulso(t, .10, .36, .44, .54); pu = campana(t, .56, .10); at = K(t, (.95, 0), (1.05, 1)); car = pulso(t, 1.50, 1.76, 1.84, 1.92); la = K(t, (1.80, 0), (1.94, 1, 'a'), (2.25, 1), (2.6, 0)); gi = pulso(t, 1.08, 1.20, 1.50, 1.62); LZ = 1.92; u = lim((t - LZ)/(h - LZ)); g2 = pulso(t, 2.62, 2.80, 2.92, 3.0); ve = pulso(t, 3.0, 3.2, 3.55, 3.75)
    y1 = .1 + 7.4*(t - .56) - 7.2*(t - .56)**2; AR = lambda l: palma_en(sg[l], (sg[l]*.30, 1.55, .12), (sg[l]*.3, .6, .3), (-sg[l]*.8, .8, 0), codo=(1.1, .0, -.2)); AT = lambda l: palma_en(sg[l], (sg[l]*.34, 1.52, -.05), (sg[l]*.3, .6, -.4), (-sg[l]*.6, .5, .6), codo=(1.1, .1, .1)); TI = lambda l: EMP(l, .22, 1.10, .74); DE = palma_en(1, (.36, 1.42, .30), (0, 1, 0), (-.3, .2, -1), codo=(1, -.2, -.2)); pe_ = 9 - 8*at*(1 - la) - 14*car + 20*la
    TOP = V(0, 2.02, .10); pr = V(0, y1, .62) if t < .95 else TOP
    def fx(e):
        o = {}
        if .56 < t < h:
            m_ = .5*(e._en('D')[1]((0, 0, 0)) + e._en('I')[1]((0, 0, 0))); up = V(0, .37, .04)
            if t < 1.02: c = mz(V(0, max(.1, y1), .72 - .62*sube(t, .7, 1.0)), m_ + up, sube(t, .86, 1.02))
            elif t < LZ: c = m_ + up; c = mz(c, bolon(e, 'D') + V(-.02, .46, 0), gi)
            else: c0 = recuerda(e, 'roca', t, LZ, lambda: m_ + up); c = mz(c0, V(0, .38, ZR), u) + V(0, 2.3*u*(1 - u), 0)
            o['FxRoca'] = dict(p=c, g=(330*u*2 + 40, 60 + 900*suave(lim((t - 1.12)/.45)), 12), s=.86*lim((t - .56)*14 + .2)); e.roca = c
        return o
    ROC = [mz(V(0, max(.1, y1) + .1, .72 - .62*sube(t, .7, 1.0)), V(0, 2.02, .06), sube(t, .86, 1.02)), V(.36, 2.02, .30)]; cr = mz(ROC[0], ROC[1], gi) + V(0, -.02*car, 0); arr = pulso(t, .86, 1.00, 1.84, 1.98); gg = mz(en_mono(), cr + V(0, .39, 0), 1.0) if arr >= 1 else mz(en_mono(), cr + V(0, .39, 0), arr) + V(0, .18*math.sin(math.pi*arr), 0); wg = 1.0 if .84 < t < 2.0 else 0.0; zap = math.sin(TAU*6*t)*wg*lim(gi*2)
    pg = V(0, 1.62, .04); q = V(.18, .02, .62); w = lim((t - 2.92)/.62); r = recu = None
    PI = None
    if 2.55 < t < 3.75: PI = lugar('Mono', tuple(P_GRAMO + V(0, .235, .02))) if t < 2.95 else mu(mz(pg + V(0, .22, .08), q, lim((t - 2.95)/.48)) + V(0, .25*4*lim((t - 2.95)/.48)*(1 - lim((t - 2.95)/.48)), 0), (400*t, 0, 0), lim((3.72 - t)*8))
    return g_(raiz=(.10*pi, -.070 - .05*pu - .03*at + .02*car - .04*la, .010 + .10*la), girar=(0, -12*(1 - pulso(t, .05, .3, 3.3, 3.8)), -14*pi), cadg=(9*(1 - at) + 9*la + 3*at, 0, 0), pecho=(pe_, 10*gi, 4*pi), cab=(cara(9*(1 - at) + 9*la + 3*at, pe_) - 18*at*(1 - la)*(1 - car) + 16*ve, 8*(1 - pulso(t, .05, .3, 3.3, 3.8)) + 8*ve, 8*pi), manos=dict(D=mv(t, FRENTE['D'], (.70, .95, AR('D')), (1.06, 1.20, DE), (1.44, 1.60, AR('D')), (1.62, 1.80, AT('D')), (1.84, 1.95, TI('D')), (2.3, 2.6, FRENTE['D'])), I=mv(t, FRENTE['I'], (.70, .95, AR('I')), (1.06, 1.20, CADERA_['I']), (1.44, 1.60, AR('I')), (1.62, 1.80, AT('I')), (1.84, 1.95, TI('I')), (2.3, 2.6, FRENTE['I']))), puno=(.10 + .35*gi, .10),
              pies=dict(D=pie(x=.11, z=.06 + .14*la, giro_=26), I=pie(x=-.11 - .12*pi, y=.30*pi, z=-.05 - .10*la, giro_=-30, ladeo=-20*pi, talon=18*la)), boca=12*pu + 8*gi + 24*la*(t < 2.3) + 9*ve, feliz=(.95*ve, .95*ve), ceno=(16*(1 - ve),)*2, mira=(0, -14*at*(1 - la)), parp=(.10 + parpadea(t, 1.3),)*2,
              gramo=dict(lugar=mu(gg), w=wg, pies=(48*zap, -48*zap), brazos=((14 + 10*g2 + 66*wg, 168*pulso(t, 2.55, 2.7, 2.94, 3.0) + 60*pulso(t, 2.94, 3.0, 3.2, 3.4)), (14 + 66*wg, 168*pulso(t, 2.55, 2.7, 2.94, 3.0) + 60*pulso(t, 2.94, 3.0, 3.2, 3.4))), giro=(-14*g2 + 24*pulso(t, 2.94, 3.0, 3.1, 3.3), 0, 0), boca=1.0*(2.6 < t < 3.3 or .9 < t < 1.9), ojos='cierra' if 2.6 < t < 3.0 else ('risa' if ve > .4 else 'abre'), paleta=1 - pulso(t, 2.45, 2.55, 3.3, 3.5)), piedra=PI,
              fx=junta(fx, M_(t, .95, h, (0, 0, ZR), .80), puff(t, .56, (-.36, .02, .0), 0, 5, .8, .4), onda(t, .56, (-.3, 0, .1), .8, .4, .6), puff(t, .58, (0, .04, .72), 5, 7, .9, .4), trozos(t, .58, (0, .1, .72), 6, fuerza=3.0), brillos(t, 1.22, (.36, 2.05, .3), 3, 0, .35, .4, .08, .9), rayas(t, LZ, h, mz(V(0, 1.9, .4), V(0, .3, ZR), u), 5, .9, .3), estrella(t, h, V(0, .5, ZR), 0, 2.2, .3), onda(t, h, (0, 0, ZR), 1.5, .55, 1.2, 1), grieta(t, h, 3.3, (0, 0, ZR), .9), saltan('FxCristal', 14, t, h, V(0, .4, ZR), 0), saltan('FxTrozo', 12, t, h, V(0, .4, ZR), 6, 6, 3.0, .9, 1.3), puff(t, h, (0, .05, ZR), 0, 12, 1.5, .9, .8, .3), puas_rotas(t, h, ZR), ting(t, 3.45, (.18, .10, .66), .7, 0)))
P_GRAMO = V(0, 1.620, .042)
def puas_rotas(t, h, z):
    """Los cristales que quedan clavados donde reventó el peñón."""
    if not h < t < h + 1.1: return {}
    k = K(t, (h, .2), (h + .08, 1.15, 'd'), (h + .16, 1))*lim((h + 1.1 - t)*5); return {f'FxPua{i}': dict(p=V(math.sin(TAU*i/5)*.40, 0, z + math.cos(TAU*i/5)*.40), g=ry(TAU*i/5) @ rx(rad(26)), s=(.55 + .2*(i % 2))*k) for i in range(5)}

T_MON, ZM = 4.6, 1.75
def p_montanazo(t):
    """Mete un brazo en el hoyo sin dejar de mirarte, saca la montaña, y te la baja encima. Tiembla todo. Después la tira por arriba del hombro, y vuelve sola al hoyo."""
    h = GOLPES['Montanazo'][0]; ba = pulso(t, .15, .55, .85, 1.12); te = temb(t, 14)*pulso(t, .62, .72, .88, .95); sac = K(t, (.88, 0), (1.32, 1, 'd')); ar = pulso(t, 1.12, 1.36, 1.72, 1.80); go = K(t, (1.72, 0), (h, 1, 'a')); sos = pulso(t, h, h + .05, 2.75, 2.95); ti = K(t, (2.80, 0), (3.24, 1)); ti2 = K(t, (3.24, 0), (3.62, 1, 'a')); ec = pulso(t, 3.05, 3.35, 3.55, 3.80); fe = pulso(t, 3.70, 3.86, 4.1, 4.3)
    hoy = V(.14, 0, -.62); ALT = V(.10, 1.98, -.16); FIN = V(0, .435, ZM)
    if t < .80: MO = None
    elif t < 1.72: c = mz(hoy + V(0, -1.35, 0), ALT, sac) + V(.10*math.sin(math.pi*sac), 0, -.22*math.sin(math.pi*sac)); MO = mu(c, (-10*math.sin(math.pi*sac), 0, 4*te), 1.0)
    elif t < 2.80: a = rad(100*go); c = mz(ALT, FIN, go) + V(0, .62*math.sin(math.pi*go), .10*math.sin(math.pi*go)); MO = mu(c + V(0, .015*math.exp(-6*max(0, t - h))*math.sin(60*(t - h)), 0), (16*math.sin(math.pi*go), 0, 0), 1.0)
    elif t < 3.24: b_ = ALT + V(0, .10, -.2); MO = mu(V(b_[0]*ti, FIN[1] + (b_[1] - FIN[1])*suave(lim(ti*1.6)) + .22*math.sin(math.pi*ti), FIN[2] + (b_[2] - FIN[2])*suave(lim((ti - .22)/.78))), (-14*math.sin(math.pi*ti), 0, 0), 1.0)
    elif t < 3.66: MO = mu(mz(ALT + V(0, .10, -.2), hoy + V(0, -1.55, 0), ti2) + V(0, .25*math.sin(math.pi*ti2), -.2*math.sin(math.pi*ti2)), (-20*ti2, 0, 0), 1.0 if ti2 < .97 else .002)
    else: MO = None
    HO = palma_en(1, (.34, .10 + .02*te, -.58), (0, -1, -.1), (-1, 0, 0), 'mundo', codo=(1, .2, -1)); ARR = lambda l: palma_en(sg[l], (sg[l]*.30, 1.52, .0), (sg[l]*.2, .2, -.8), (0, 1, 0), 'cuerpo', codo=(1.1, .1, .1)); GOL = lambda l: palma_en(sg[l], (sg[l]*.36, .80, .74), (sg[l]*.1, .3, 1), (-sg[l]*.9, -.2, .3), codo=(1.1, -.1, -.3)); pe_ = 9 - 5*ba - 12*ar + 26*lim(go - ti)*(t < 3.3) - 6*ec
    return g_(raiz=(-.05*ba, -.070 - .13*ba + .05*ar - .07*sos, .010 - .04*ba + .12*lim(go - ti)), girar=(0, -12*(1 - pulso(t, .05, .3, 4.0, 4.4)) - 26*ba*0, 0), cadg=(9 + 2*ba + 6*lim(go - ti), 0, 8*ba), pecho=(pe_, 38*ba, -16*ba), cab=(cara(9 + 6*lim(go - ti), pe_) - 6*fe, 8*(1 - pulso(t, .05, .3, 4.0, 4.4)) - 36*ba, 6*ba), aplasta=1 - .05*campana(t, h + .02, .08) + .03*ar, manos=dict(D=mv(t, FRENTE['D'], (.15, .55, HO), (.90, 1.30, ARR('D')), (1.74, h, GOL('D')), (2.84, 3.22, ARR('D')), (3.52, 3.80, CADERA_['D']), (4.1, 4.45, FRENTE['D'])), I=mv(t, FRENTE['I'], (.15, .5, PUNO('I', .46, .86, .40)), (.98, 1.32, ARR('I')), (1.74, h, GOL('I')), (2.84, 3.22, ARR('I')), (3.52, 3.80, CADERA_['I']), (4.1, 4.45, FRENTE['I']))), puno=(.12 + .4*ba, .12),
              pies=dict(D=pie(x=.12, z=.06 + .10*lim(go - ti), giro_=26), I=pie(x=-.12, z=-.05 - .06*ba - .10*lim(go - ti), giro_=-30, talon=14*lim(go - ti))), rodillas=1.1, parp=(.10 + .35*pulso(t, .6, .7, .9, 1.0),)*2, boca=10*ba + 8*ar + 28*pulso(t, 1.74, 1.84, 2.3, 2.5) + 12*fe, ceno=(18*(1 - fe),)*2, feliz=(.95*fe, .95*fe), orejas=((10*campana(t, h + .05, .15), 0),)*2, montana=0.0, monte=MO, nube=t/T_MON,
              gramo=dict(brazos=((14, 70*ba + 165*ar + 60*sos), (14, 70*ba + 165*ar + 60*sos)), giro=(0, -80*ba, 0), salta=.16*campana(t, h + .14, .14) + .06*campana(t, 3.66, .1), ojos='cierra' if h < t < h + .3 or te else 'abre', boca=1.0*(ar > .3 or fe > .3 or h < t < h + .6)),
              fx=junta(hoyo_(t, .10, 4.30, tuple(hoy)), M_(t, .90, h, (0, 0, ZM), 1.05), puff(t, .92, tuple(hoy + V(0, .05, 0)), 0, 12, 1.3, .7, .7, .25), trozos(t, .92, tuple(hoy + V(0, .1, 0)), 8, fuerza=3.0), estrella(t, h, V(0, .30, ZM + .55), 0, 2.4, .32), onda(t, h, (0, 0, ZM), 2.3, .65, 1.9), onda(t, h + .10, (0, 0, ZM), 1.5, .5, 1.2, 1), grieta(t, h, 4.0, (0, 0, ZM), 1.8), puff(t, h, (0, .05, ZM), 0, 12, 2.2, 1.4, 1.0, .4), trozos(t, h, (0, .2, ZM), 12, fuerza=4.0, abre=1.9, dura=1.1), copos(t, h + .06, (0, .8, ZM), 12, 0, 1.4, 1.8, .2, 1.2, .9), puff(t, 3.62, tuple(hoy + V(0, .05, 0)), 0, 8, .9, .6), brillos(t, 3.80, (0, 1.9, .2), 4, 0, .3, .5, .06, .9)))

# ------------------------------------------------------------------------------ rabia
T_RAB = 6.0
def p_rabieta(t):
    """Un golpe perdido le da a Gramo, que cae desmayado en su mano. Lo mira. Lo guarda en el moño con dos dedos, despacito. Se le prende la pintura de la cara.
    Y ahora sí: tres pisotones, cada uno con una ola más grande. Al final Gramo estaba bien: se hacía."""
    H = GOLPES['Rabieta']; gol = campana(t, .12, .10); ca = K(t, (.10, 0), (.50, 1)); mi = pulso(t, .40, .62, 1.55, 1.80); gu = pulso(t, 1.55, 1.80, 2.02, 2.20); rab = pulso(t, 1.90, 2.15, 4.6, 5.0); ru = pulso(t, 2.04, 2.16, 2.34, 2.44); ho = max(pulso(t, x - .34, x - .10, x - .06, x) for x in H); pu = max(campana(t, x + .02, .10) for x in H); k = 0 if t < H[0] + .1 else (1 if t < H[1] + .1 else 2); l = -1 if k % 2 == 0 else 1; fin = pulso(t, 4.55, 4.75, 5.35, 5.60); te = temb(t, 17)*rab*(1 - fin); lag = pulso(t, .75, .9, 1.4, 1.5)
    PAL = palma_en(1, (.14, .98, .54), (-.4, .1, 1), (0, 1, 0), codo=(1.1, -.4, -.1)); MON = palma_en(1, (.14, 1.60, .16), (-.4, .5, -.6), (-.4, -.7, -.5), 'cuerpo', codo=(1.2, .2, .3)); TAP = palma_en(-1, (-.10, 1.06, .56), (.6, .1, .8), (0, -1, 0), codo=(1.1, -.3, -.1)); RUG = lambda s_: PUNO(s_, .62, .96, .26)
    pD = en_mono(); wG = 1.0 if t < .56 else 0.0; gp = mz(pD, V(.15, 1.00, .60), ca) + V(.10*math.sin(math.pi*ca), .30*math.sin(math.pi*ca), .10*math.sin(math.pi*ca))
    GL = lugar('D', (-.030, .02, .0), rz(rad(90)))          # acostado en la palma
    if t < .50: gl, w = mu(gp), 1.0 if t > .06 else 0.0
    elif t < 1.98: gl, w = GL, 1.0
    else: gl, w = GL, 1 - lim((t - 1.98)/.12)
    des = pulso(t, .10, .20, 4.55, 4.62)
    pe_ = 9 + 6*mi - 12*ru + 8*ho*0 + 14*pu + 4*rab
    return g_(raiz=(.12*ho*(-l), -.070 + .03*mi - .08*pu - .03*rab + .006*te, .010), girar=(0, -12*(1 - pulso(t, .3, .6, 5.3, 5.8)), 17*ho*l), cadg=(9, 0, 0), pecho=(pe_, 0, -4*ho*l), cab=(cara(9, pe_) + 20*mi - 10*ru, 8*(1 - pulso(t, .3, .6, 5.3, 5.8)) + 9*mi, 5*mi - 8*ho*l), aplasta=1 - .05*pu + .03*ru, manos=dict(D=mv(t, FRENTE['D'], (.16, .46, PAL), (1.60, 1.86, MON), (2.02, 2.18, RUG('D')), (4.5, 4.8, CADERA_['D']), (5.4, 5.85, FRENTE['D'])), I=mv(t, FRENTE['I'], (.55, .85, TAP), (1.35, 1.6, CUELGA['I']), (2.02, 2.18, RUG('I')), (4.5, 4.8, CADERA_['I']), (5.4, 5.85, FRENTE['I']))), puno=(.10 + .75*rab, .10 + .75*rab),
              pies=dict(D=pie(x=.12 + .10*ho*(l > 0), y=.36*ho*(l > 0), z=.06, giro_=26, ladeo=22*ho*(l > 0)), I=pie(x=-.12 - .10*ho*(l < 0), y=.36*ho*(l < 0), z=-.05, giro_=-30, ladeo=-22*ho*(l < 0))), rodillas=1.1, brilla=(.75 + .25*math.sin(TAU*3*t))*rab, boca=6*mi + 40*ru + 26*rab*(1 - ru)*(1 - fin) + 9*fin, parp=(.10 - .06*mi + .55*fin,)*2, pup=1 - .30*rab*(1 - fin), ceno=(17 - 17*mi + 4*rab,)*2, cejas=((-.004 + .034*mi, 17 - 40*mi + 6*rab*(1 - fin)),)*2, orejas=((-12*mi - 14*rab*(1 - fin), 0),)*2, mira=(10*mi, 16*mi - 12*fin),
              gramo=dict(lugar=gl, w=w, giro=(-90*des*(w > .5) + (360*ca if t < .5 else 0), 0, 0) if w > .02 else (0, 0, 74*pulso(t, 2.0, 2.12, 4.50, 4.62)), brazos=((60, 0), (60, 0)) if t < 4.55 else ((28 + 0*fin, 165*fin), (28, 0)), ojos='cierra' if t < 4.60 else ('risa' if t < 5.4 else 'abre'), boca=1.0*(4.6 < t < 5.4), salta=.02*des*(w < .5)),
              fx=junta(estrella(t, .10, V(.05, 1.72, .16), 0, 1.0, .22), lambda e: {f'FxSudor{i}': dict(p=en_cab(e, ((-1)**i*.13, 1.26 - .30*u, .40 + .03*u)), g=(0, 0, 0), s=1.3*math.sin(math.pi*u)) for i in range(2) for u in [((t - .78)/.5 + .5*i) % 1.0]} if lag > .1 else {}, *[M_(t, x - .46, x, (0, 0, 0), r, j) for j, (x, r) in enumerate(zip(H, (1.25, 1.95, 2.75)))], *[onda(t, x, (0, 0, .1), r*1.0, .60, a, j) for j, (x, r, a) in enumerate(zip(H, (1.25, 1.95, 2.75), (1.2, 1.8, 2.5)))], *[puff(t, x, ((-1)**(j + 1)*.36, .02, .06), 4*j, 4, 1.2, .5) for j, x in enumerate(H)], *[grieta(t, x, x + .5, (0, 0, .05), .9 + .5*j) for j, x in enumerate(H)], trozos(t, H[0], (0, .1, .3), 6, fuerza=3, abre=1.5), trozos(t, H[1], (0, .1, .3), 6, n0=6, fuerza=3.6, abre=1.9), copos(t, H[2], (0, .8, .2), 12, 0, 1.8, 1.6, .3, 1.2, .8), vapor(t, 2.05, (0, 1.55, .0), 8, 0, .8, 1.0, .6, .28, .30), brillos(t, 4.70, (0, 1.95, .1), 4, 0, .25, .5, .06, .8)))

# ------------------------------------------------------------------------------ mágicos
T_PIS = 3.2; ANG = (-30, 0, 30)
def p_pisoton(t):
    """La pierna arriba, bien arriba, como en la ceremonia. Donde pisa, corre el hielo: tres filas de púas que brotan una detrás de otra."""
    H = GOLPES['Pisoton']; pi = pulso(t, .14, .70, .98, H[0] - .02); pu = campana(t, H[0] + .03, .13); ba = pulso(t, H[0] - .04, H[0] + .05, 2.05, 2.45); ab = pulso(t, H[0], H[0] + .12, 2.0, 2.4)
    MUS = lambda l: palma_en(sg[l], (sg[l]*.40, .56, .24), (-sg[l]*.4, -.5, .8), (-sg[l]*.3, -1, -.2), codo=(1.2, .2, -.6)); AB = lambda l: palma_en(sg[l], (sg[l]*.56, .86, .52), (sg[l]*.4, .3, 1), (0, -1, .2), codo=(1.1, .0, -.4)); pe_ = 9 - 4*pi + 14*ba
    q = {}
    for j, a in enumerate(ANG):
        for i, h in enumerate(H):
            r = .78 + .44*i; k = K(t, (h, .05), (h + .07, 1.20, 'd'), (h + .15, 1.0))*lim((2.75 + .04*i - t)*6) if h <= t < 2.95 + .04*i else 0
            if k > 0: q[f'FxPua{6*j + i}'] = dict(p=V(math.sin(rad(a))*r, 0, math.cos(rad(a))*r + .05), g=ry(rad(a)) @ rx(rad(10)), s=max(.002, k*(.74 + .11*i)))
    return g_(raiz=(.175*pi, -.070 + .06*pi - .09*pu - .05*ba, .010), girar=(0, -12*(1 - pulso(t, .05, .4, 2.6, 3.0)), -26*pi), cadg=(9 - 5*pi, 0, 0), pecho=(pe_, 0, 7*pi), cab=(cara(9 - 5*pi, pe_), 8*(1 - pulso(t, .05, .4, 2.6, 3.0)), 15*pi), aplasta=1 - .06*pu, manos=dict(D=mv(t, FRENTE['D'], (.12, .5, MUS('D')), (H[0] - .06, H[0] + .06, AB('D')), (2.2, 2.6, FRENTE['D'])), I=mv(t, FRENTE['I'], (.12, .5, MUS('I')), (H[0] - .06, H[0] + .06, AB('I')), (2.2, 2.6, FRENTE['I']))), puno=(.10, .10),
              pies=dict(D=pie(x=.10, z=.05, giro_=24), I=pie(x=-.11 - .42*pi, y=.60*pi, z=-.05*(1 - pi) + .06*pi + .10*ba, giro_=-30, ladeo=-50*pi)), rodillas=1.1, boca=8*pi + 24*ab*(t < 1.7), ceno=(18, 18), gramo=dict(giro=(0, 0, 14*pi), pies=(0, -60*pi), brazos=((14 + 40*pi, 20), (14 + 40*pi, 20)), salta=.12*campana(t, H[0] + .12, .12), boca=1.0*(t > H[0]) if t < 2.2 else 0.0),
              fx=junta(q, *[F_(t, .20 + .08*j, H[0] + .10, (math.sin(rad(a))*.35, 0, math.cos(rad(a))*.35), a, .62, j) for j, a in enumerate(ANG)], puff(t, H[0], (-.34, .02, .16), 0, 8, 1.2, .55), onda(t, H[0], (-.2, 0, .1), 1.1, .5, .9), *[puff(t, h, (math.sin(rad(a))*(.78 + .44*i), .02, math.cos(rad(a))*(.78 + .44*i)), (i*3 + j) % 12, 1, .7, .1, .4) for i, h in enumerate(H[1:], 1) for j, a in enumerate(ANG)], copos(t, H[1], (0, .5, 1.4), 12, 0, 1.4, 1.4, .3, 1.0, .5), saltan('FxTrozo', 12, t, 2.76, V(0, .25, 1.6), 12, 0, 1.6, .42, 2.4)))

T_AVA = 4.2; XL = .98
def p_avalancha(t):
    """Junta nieve, la aprieta, la empuja: primero la del medio, después una por cada lado. Crecen rodando y se tragan lo que encuentran. Gramo corre arriba de la primera."""
    h1, h2 = GOLPES['Avalancha']; am = pulso(t, .12, .40, .80, .95); L1, L2 = .96, 1.66; e1, e2 = pulso(t, .82, L1, 1.12, 1.30), pulso(t, 1.50, L2, 1.86, 2.10); am2 = pulso(t, 1.24, 1.42, 1.50, 1.60); r_ = abs(math.sin(TAU*2.4*t))*lim(am + am2)
    def rueda(i, t0, x):
        d = 1.05; u = (t - t0)/d
        if u < -.55 or u > 1.0: return {}
        if u < 0: s = .42*lim((u + .55)/.35); z = .84; y = s*.46
        else: s = .42 + .62*u; z = .84 + 3.3*u**1.25; y = s*.46
        return {f'FxBola{i}': dict(p=V(x*(1 if u < 0 else 1), y, z), g=(math.degrees((z - .84)/(.46*max(.4, s))), 0, 0), s=max(.002, s))}
    B = junta(rueda(0, L1, 0.0), rueda(1, L2, XL), rueda(2, L2, -XL))
    AM = lambda l: palma_en(sg[l], (sg[l]*(.20 + .05*r_), .62 + .05*r_, .74), (0, .3, 1), (-sg[l], -.4, 0), codo=(1.1, .1, -.4)); LAD = lambda l: palma_en(sg[l], (sg[l]*.62, .60, .60), (sg[l]*.3, .1, 1), (-sg[l]*.3, -1, 0), codo=(1.1, .1, -.4)); EML = lambda l: palma_en(sg[l], (sg[l]*.56, .84, .72), (sg[l]*.2, 1, .2), (0, 0, 1), codo=(1, -.4, -.3)); pe_ = 9 + 16*am + 12*am2 + 10*lim(e1 + e2)
    uB = lim((t - L1)/1.05); zB = .84 + 3.3*uB**1.25; sB = .42 + .62*uB; q0 = en_mono(); corr = math.sin(TAU*5*t)
    if t < .72: gp, w = q0, 0.0
    elif t < L1: gp, w = salto_g(t, .72, L1, q0, V(0, .84*.46, .84), .30), 1.0
    elif t < h1 + .30: gp, w = V(0, 2*.46*sB - .02, zB), 1.0
    elif t < 2.55: gp, w = salto_g(t, h1 + .30, 2.55, V(0, 2*.46*(.42 + .62*lim((h1 + .30 - L1)/1.05)) - .02, .84 + 3.3*lim((h1 + .30 - L1)/1.05)**1.25), q0, 1.30), 1.0
    else: gp, w = q0, 0.0
    enb = float(L1 < t < h1 + .30); vol = float(h1 + .30 <= t < 2.55); fe = pulso(t, 2.60, 2.8, 3.5, 3.8)
    return g_(raiz=(0, -.070 - .10*am - .07*am2 - .03*lim(e1 + e2), .010 + .08*lim(e1 + e2)), girar=(0, -12*(1 - pulso(t, .05, .3, 3.4, 3.9)), 0), cadg=(9 + 8*am + 5*am2, 0, 0), pecho=(pe_, 0, 0), cab=(cara(9 + 8*am + 5*am2, pe_, 5*am) - 6*fe, 8*(1 - pulso(t, .05, .3, 3.4, 3.9)), 0), manos=dict(D=mv(t, FRENTE['D'], (.12, .4, AM('D')), (.84, .97, EMP('D', .16, .84, .78)), (1.18, 1.40, LAD('D')), (1.54, 1.68, EML('D')), (2.2, 2.6, CADERA_['D']), (3.4, 3.85, FRENTE['D'])), I=mv(t, FRENTE['I'], (.12, .4, AM('I')), (.84, .97, EMP('I', .16, .84, .78)), (1.18, 1.40, LAD('I')), (1.54, 1.68, EML('I')), (2.2, 2.6, CADERA_['I']), (3.4, 3.85, FRENTE['I']))), puno=(.10, .10),
              pies=dict(D=pie(x=.12, z=.06 + .08*lim(am + e1), giro_=26), I=pie(x=-.12, z=-.05 - .06*lim(am + e1), giro_=-30, talon=10*lim(e1 + e2))), rodillas=1.1, boca=6*am + 20*lim(e1 + e2) + 12*fe, feliz=(.95*fe,)*2, ceno=(16*(1 - fe),)*2, gramo=dict(lugar=mu(gp, (0, 180*enb*0, 0)), w=w, giro=(-720*suave(lim((t - h1 - .30)/.85))*vol, 0, 6*corr*enb), pies=(46*corr*enb, -46*corr*enb), brazos=((60 + 30*corr*enb, 40), (60 - 30*corr*enb, 40)) if w else ((28, 0), (28, 165*fe)), ojos='abre' if not vol else 'risa', boca=1.0*(w > .5 or fe > .4)),
              fx=junta(B, F_(t, .30, L1 + .35, (0, 0, .95), 0, .92, 0), F_(t, 1.05, L2 + .35, (XL, 0, .95), 0, .92, 1), F_(t, 1.05, L2 + .35, (-XL, 0, .95), 0, .92, 2), copos(t, .30, (0, .55, .80), 8, 0, .5, .7, .3), puff(t, L1, (0, .03, .80), 0, 4, .8, .4), puff(t, L2, (XL, .03, .80), 4, 3, .8, .3), puff(t, L2, (-XL, .03, .80), 7, 3, .8, .3), *[polvo(t, a + 1.05, V(x, .10, 4.1), n, k, .7, 1.6, .7, .3) for a, x, n, k in ((L1, 0, 0, 6), (L2, XL, 0, 6), (L2, -XL, 6, 6))], estrella(t, h1, V(0, .5, ZT + .35), 0, 1.3, .25), estrella(t, h2, V(XL, .5, ZT + .35), 1, 1.2, .25), estrella(t, h2, V(-XL, .5, ZT + .35), 2, 1.2, .25), copos(t, L1 + 1.05, (0, .5, 4.0), 6, 0, .9, .9, .2, 1.2, .5), copos(t, L2 + 1.05, (0, .5, 4.0), 6, 6, 1.3, .9, .2, 1.2, .5)))

T_SAL, ZS = 3.6, 1.55
def p_sal(t):
    """Antes de pelear, los luchadores tiran sal para la buena suerte. Él tira un puñado entero al cielo y vuelve brillando, como agujas. Con lo que sobra se condimenta."""
    H = GOLPES['Sal']; me = pulso(t, .12, .42, .62, .84); ti = K(t, (.84, 0), (1.06, 1, 'a'), (1.75, 1), (2.15, 0)); be = pulso(t, 2.30, 2.55, 2.95, 3.15); can = K(t, (.06, 0), (.22, 1, 'r'), (3.05, 1), (3.25, 0))
    CAN = palma_en(-1, (-.30, .80, .52), (.7, .1, .7), (0, 1, 0), codo=(1.1, -.3, -.2)); MET = palma_en(1, (-.14, 1.00, .54), (-.6, -.6, .5), (-.3, -1, 0), codo=(1.1, .1, -.1)); BOCA = palma_en(1, (.10, 1.30, .56), (-.7, .3, -.4), (0, -.5, -1), codo=(1.2, -.2, .1)); pe_ = 9 + 6*me - 16*ti + 4*be
    def fx(e):
        o = {}
        if can > .01: c = e._en('I')[1]((-.0, .0, .0)) + V(.02, .10, .0); o['FxCanasto'] = dict(p=c, g=(0, 0, 0), s=1.25*can)
        for i in range(14):
            a = 2.4*i; r = .80*math.sqrt((i + .5)/14); h = H[i % 6] + .015*(i // 6); T0 = 1.02; p = V(math.sin(a)*r, 0, ZS + math.cos(a)*r)
            if T0 < t < T0 + .42: q = recuerda(e, 'sal', t, T0, lambda: e._en('D')[1]((0, 0, .05))); u = (t - T0)/.42; o[f'FxCristal{i}'] = dict(p=mz(q, V(p[0], 3.4, p[2]), u) + V(0, .4*math.sin(math.pi*u), 0), g=(0, 0, 0), s=.8*lim(u*8))
            elif h - .24 < t < h + .75: y = max(0, (h - t)/.24)*3.0; k = lim((h + .75 - t)*5); o[f'FxCristal{i}'] = dict(p=V(p[0], y + .05 - .02*(t > h), p[2]), g=(0, 60*i, 8*(-1)**i), s=1.35*k)
        if .62 < t < T0 + .02:
            for i in range(3): o[f'FxBrillo{i}'] = dict(p=e._en('D')[1]((-.02 + .03*i, .02, .06)), g=(0, 0, 200*t + 60*i), s=.35)
        return o
    return g_(raiz=(0, -.070 + .05*ti - .01*me, .010), girar=(0, -12*(1 - pulso(t, .05, .3, 3.0, 3.4)), 0), cadg=(9 - 6*ti, 0, 0), pecho=(pe_, -14*me + 8*ti, 0), cab=(cara(9 - 6*ti, pe_, 9*me) - 14*ti*(t < 1.7) - 12*be, 8*(1 - pulso(t, .05, .3, 3.0, 3.4)) - 12*me, 0), manos=dict(D=mv(t, FRENTE['D'], (.12, .42, MET), (.62, .84, palma_en(1, (.40, .80, .10), (.2, -.4, .6), (0, .4, 1), codo=(1.1, .1, -.8))), (.86, 1.04, ARRIBA('D', .30, 1.60, .30)), (1.75, 2.10, CUELGA['D']), (2.28, 2.55, BOCA), (3.1, 3.45, FRENTE['D'])), I=mv(t, FRENTE['I'], (.06, .36, CAN), (3.1, 3.5, FRENTE['I']))), puno=(.10 + .55*pulso(t, .44, .56, .98, 1.04) + .55*be, .20), pies=P_G,
              boca=12*ti*(t < 1.8) + 18*be, lengua=.8*be, ceno=(14*(1 - be),)*2, parp=(.10 + .5*pulso(t, 2.8, 2.95, 3.05, 3.2),)*2, mira=(0, -14*ti), feliz=(.95*pulso(t, 2.95, 3.05, 3.25, 3.4),)*2, gramo=dict(brazos=((28 + 110*pulso(t, 1.5, 1.6, 2.4, 2.6), 0), (28 + 110*pulso(t, 1.5, 1.6, 2.4, 2.6), 0)), aplasta=1 - .28*pulso(t, 1.5, 1.6, 2.4, 2.6), ojos='cierra' if 1.5 < t < 2.5 else 'abre', cab=(0, 0, 0)),
              fx=junta(fx, M_(t, .60, H[5], (0, 0, ZS), 1.0), brillos(t, 1.05, (.3, 2.1, .4), 5, 0, .5, .5, .04, 1.2) if t > 1.04 else {}, *[estrella(t, h, V(math.sin(2.4*i)*.80*math.sqrt((i + .5)/14), .12, ZS + math.cos(2.4*i)*.80*math.sqrt((i + .5)/14)), i, .65, .16) for i, h in enumerate(H)], *[puff(t, h, (math.sin(2.4*i)*.5, .02, ZS + math.cos(2.4*i)*.5), 2*i, 2, .5, .12, .35) for i, h in enumerate(H)], brillos(t, 2.2, (0, .15, ZS), 5, 0, .7, .5, .06, 1.0)))

T_APL, ZA = 3.6, 1.55
def p_aplauso(t):
    """Abre los brazos y del suelo salen dos manos de nieve, grandes como él. Aplaude. Ellas también. Gramo saluda: cree que es para él."""
    h = GOLPES['Aplauso'][0]; ab = pulso(t, .14, .60, h - .16, h - .02); cl = K(t, (h - .16, 0), (h, 1, 'a'), (h + .30, 1), (h + .55, 0)); sa = K(t, (.42, 0), (.86, 1, 'r')); ju = K(t, (h - .16, 0), (h, 1, 'a')); des = K(t, (h + .55, 0), (h + .95, 1, 'a')); re = pulso(t, 2.45, 2.70, 3.0, 3.25)
    A = lambda l: palma_en(sg[l], (sg[l]*(.74 - .715*cl), 1.08 - .04*cl, .34 + .34*cl), (sg[l]*.25*(1 - cl), .8, .6), (-sg[l], 0, .15), codo=(1.1, -.2, -.3)); pe_ = 9 - 14*ab + 8*cl + 14*re; te = .02*temb(t, 12)*pulso(t, .4, .5, .8, .95); X0 = 1.42
    man = {f'FxManoN{i}': dict(p=V(g*(X0 - (X0 - .34)*ju + te), -1.35*(1 - sa) - 1.35*des, ZA), g=(0, 0, g*(14*(1 - ju) - 5*ju)), s=1.12) for i, g in ((0, 1), (1, -1))} if .42 < t < h + .97 else {}
    return g_(raiz=(0, -.070 + .04*ab - .02*cl - .02*re, .010), girar=(0, -12*(1 - pulso(t, .05, .4, 3.0, 3.4)), 0), cadg=(9 - 4*ab, 0, 0), pecho=(pe_, 0, 0), cab=(cara(9 - 4*ab, pe_) + 8*re, 8*(1 - pulso(t, .05, .4, 3.0, 3.4)), 0), manos=dict(D=mv(t, FRENTE['D'], (.10, .50, A('D')), (2.35, 2.65, CUELGA['D']), (3.05, 3.4, FRENTE['D'])), I=mv(t, FRENTE['I'], (.10, .50, A('I')), (2.35, 2.65, CUELGA['I']), (3.05, 3.4, FRENTE['I']))), puno=(.04, .04), pies=P_G, boca=9*ab + 22*cl*(t < h + .3), ceno=(16*(1 - re),)*2, parp=(.10 + .6*re,)*2, orejas=((-8*cl, 0),)*2,
              gramo=dict(brazos=((40 + 60*ab, 60*cl), (40 + 60*ab, 60*cl)) if t < h + .3 else ((60 + 50*math.sin(TAU*1.6*t)*pulso(t, 2.1, 2.2, 3.0, 3.2), 0), (100, 0)), giro=(24*re, 0, 0), ojos='abre' if t < h + .3 else 'risa', boca=1.0*(t > h) if t < 3.2 else 0.0), fx=junta(man, M_(t, .30, h, (0, 0, ZA), .72), *[puff(t, .46, (g*1.42, .04, ZA), 6*i, 6, 1.0, .5) for i, g in enumerate((1, -1))], *[trozos(t, .48, (g*1.42, .1, ZA), 4, n0=4*i, fuerza=2.4) for i, g in enumerate((1, -1))], estrella(t, h, V(0, .85, ZA + .15), 0, 2.4, .30), *[(lambda u, i: {f'FxAire{i}': dict(p=V(0, .75, ZA + (.2 + 1.0*u)*(1 if i else -1)*0 + .0), g=(0, 90, 40*i), s=max(.002, (.5 + 1.5*u)*lim((1 - u)*3)))} if 0 < u < 1 else {})((t - h - .06*i)/.40, i) for i in range(2)], onda(t, h, (0, 0, ZA), 1.5, .55, 1.2), puff(t, h, (0, .7, ZA), 0, 12, 1.5, .9, .8, .3), copos(t, h, (0, 1.3, ZA), 12, 0, 1.2, 1.5, 1.0, 1.2, .5), trozos(t, h, (0, .8, ZA), 12, fuerza=2.4, abre=1.6), brillos(t, h - .02, (0, 1.05, .74), 4, 0, .3, .35, .02, 1.0), *[puff(t, h + .62, (g*.34, .04, ZA), 6*i, 6, .9, .5) for i, g in enumerate((1, -1))]))

T_VEN = 5.2
def p_ventisca(t):
    """Merienda de campeón. Saca del suelo una bola de nieve de su porte, se la come en tres mascadas (así se cura), se le infla la panza y... se le congela el cerebro. Le sale escarcha por las orejas y sopla una ventisca."""
    H = GOLPES['Ventisca']; baja = pulso(t, .08, .30, .40, .66); al = pulso(t, .58, .88, 1.60, 1.80); MA_ = (1.00, 1.24, 1.48); tr = math.sin(TAU*2.1*t)*pulso(t, .95, 1.0, 1.55, 1.62); lle = pulso(t, .95, 1.60, 2.75, 3.9); qu = pulso(t, 1.95, 2.05, 2.20, 2.32); aj = pulso(t, 2.18, 2.34, 2.64, 2.76); fu = pulso(t, H[0] - .10, H[0] - .02, H[5] + .10, H[5] + .24); des = pulso(t, 4.10, 4.3, 4.75, 5.0); te = temb(t, 19)*(aj + .25*fu); ba = 24*math.sin(TAU*(t - H[0])/1.2)*fu
    bo = K(t, (.24, 0), (.46, 1, 'r')); queda = 1 - .30*K(t, (MA_[0], 0), (MA_[0] + .05, 1)) - .32*K(t, (MA_[1], 0), (MA_[1] + .05, 1)) - .38*K(t, (MA_[2], 0), (MA_[2] + .06, 1)); ab_ = max(pulso(t, h - .12, h - .05, h - .01, h + .05) for h in MA_); mas = abs(math.sin(TAU*4*t))*pulso(t, MA_[2] + .06, MA_[2] + .1, 1.88, 1.95)
    BAJ = lambda l: palma_en(sg[l], (sg[l]*.30, .30, .62), (sg[l]*.1, .2, 1), (-sg[l], .35, 0), codo=(1.2, .2, -.4)); OLL = lambda l: palma_en(sg[l], (sg[l]*(.29 - .10*(1 - queda)), .80 + .13*al + .10*ab_, .62 - .02*al), (sg[l]*.1, .3, 1), (-sg[l], .1, 0), codo=(1.2, -.2, -.2)); CAR = lambda l: palma_en(sg[l], (sg[l]*.42, 1.40, .02), (-sg[l]*.35, 1, .1), (-sg[l]*.95, 0, .1), codo=(1.2, -.1, -.1)); FUE = lambda l: PUNO(l, .58, .74, .02, codo=(1, -.1, -1)); pe_ = 9 + 18*baja - 6*al + 10*aj + 14*fu
    def fx(e):
        o = {}
        c = .5*(e._en('D')[1]((0, 0, 0)) + e._en('I')[1]((0, 0, 0)))
        if bo > .01 and queda > .02: o['FxBolon'] = dict(p=c + V(0, .06*(1 - al) + .02*al, .03), g=mat((-40*al, 25, 0)), s=max(.002, bo*queda**.7))
        if fu > .01:          # nace en la boca, se abre y gira: hilos de viento, nieve y copos
            b = en_cab(e, (0, 1.165, .42)); d = e.W['Cabeza'] @ uni(V(0, -.24, 1))
            for i in range(12):
                u = ((t - H[0] + .1)/.50 + (i*7 % 12)/12) % 1.0; a = 2.4*i + 5*t; q = i % 3; R_ = (.10, .20, .30)[q]
                q_ = b + d*(.06 + (2.45, 2.35, 2.2)[q]*u) + V(math.sin(a), abs(math.cos(a))*.8, 0)*R_*u*2.0; k = (.55 + 1.9*u)*lim(u*14 + .25)*lim((1 - u)*3.2)
                o[f'FxVentisca{i}'] = dict(p=q_, g=lleva_a(d + V(0, .14*u, 0)) @ rz(5*t + i), s=max(.002, k*fu))
        if aj > .05 or fu > .05:
            for i in range(6):
                g = (-1)**i; u = ((t - 2.2)/.42 + i/6) % 1.0; o[f'FxVapor{i}'] = dict(p=en_cab(e, (g*(.25 + .42*u), 1.46 + .22*u, -.02)), g=(0, 90*u, 0), s=max(.002, (.35 + .7*u)*lim(u*8)*lim((1 - u)*3)*lim(aj + fu)))
        return o
    return g_(raiz=(0, -.070 - .11*baja + .03*al + .008*te - .04*fu, .010 + .03*baja + .06*fu), girar=(0, -12*(1 - pulso(t, .05, .3, 4.6, 5.0)), 0), cadg=(9 + 6*baja - 6*al, 0, 0), pecho=(pe_, .55*ba, 0), cab=(cara(9 + 6*baja - 6*al, pe_) + 9*ab_ + 6*aj + 2*fu + 7*mas, 8*(1 - pulso(t, .05, .3, 4.6, 5.0)) + .45*ba, 5*te), panza=.13*lle + .02*tr + .03*des*abs(math.sin(TAU*3*t)), manos=dict(D=mv(t, FRENTE['D'], (.06, .26, BAJ('D')), (.36, .62, OLL('D')), (1.60, 1.84, PANZA_M['D']), (2.08, 2.30, CAR('D')), (2.62, 2.78, FUE('D')), (4.05, 4.3, PANZA_M['D']), (4.7, 5.05, FRENTE['D'])), I=mv(t, FRENTE['I'], (.06, .26, BAJ('I')), (.36, .62, OLL('I')), (1.60, 1.84, PANZA_M['I']), (2.08, 2.30, CAR('I')), (2.62, 2.78, FUE('I')), (4.05, 4.3, PANZA_M['I']), (4.7, 5.05, FRENTE['I']))), puno=(.12 + .7*fu, .12 + .7*fu), pies=P_G, rodillas=1.1 + .2*baja,
              parp=(.10 + .55*lim(al - ab_) + .5*mas - .06*lim(qu) + .75*aj + .5*des, .10 + .55*lim(al - ab_) + .5*mas - .06*lim(qu) + .55*aj + .5*des), pup=1 - .55*lim(qu + aj), brilla=lim(aj + fu)*(.8 + .2*math.sin(TAU*6*t)), boca=30*ab_ + 9*mas + 6*qu + 16*aj*(.7 + .3*te) + 34*fu + 8*des, lengua=.5*aj, ceno=(16*(1 - lim(al + qu + aj + des)),)*2, cejas=((-.004 + .036*lim(qu + aj), 17*(1 - lim(al + qu + aj + des)) - 14*lim(qu + aj)),)*2, orejas=((10*aj, 0),)*2,
              gramo=dict(brazos=((28 + 70*lim(qu + aj), 60*al), (28 + 70*lim(qu + aj), 0)), giro=(0, 0, 4*te), ojos='abre', boca=1.0*(aj > .3 or fu > .3), salta=.05*aj*abs(math.sin(TAU*4*t)), cab=(14*al, 0, 0)), fx=junta(fx, puff(t, .27, (0, .06, .66), 0, 8, 1.0, .5), trozos(t, .30, (0, .1, .66), 5, fuerza=1.8), *[copos(t, h, (0, 1.05, .66), 3, 3*k, .30, .6, .7, .5, .1) for k, h in enumerate(MA_)], M_(t, 2.0, H[0], (0, 0, 1.75), .95), brillos(t, 1.55, (0, .85, .60), 5, 0, .40, .6, .10, .9), *[puff(t, h, (0, .25, 1.95), 6*(i % 2), 6, .9, .55) for i, h in enumerate(H)], vapor(t, 4.12, (0, 1.12, .58), 3, 0, .6, .8, .35, .08, .05)))

T_ABA = 3.8
def p_abanicazo(t):
    """Gramo tira su paleta para arriba, crece, y él la ataja tamaño oso. Un abanicazo para juntar viento, otro para soltarlo: el tornado de nieve se lleva todo por delante."""
    H = GOLPES['Abanicazo']; cre = K(t, (.22, .16), (.62, 1, 's')); at = sube(t, .52, .70); c1 = K(t, (.74, 0), (.96, 1), (H[0], -1, 'a'), (1.34, -1), (1.62, 1), (H[1], -1, 'a'), (2.05, -1), (2.5, 0)); ar = pulso(t, .56, .76, 2.35, 2.7); fin = K(t, (2.62, 1), (2.96, .14)); y2 = pulso(t, 2.55, 2.8, 2.92, 3.10)
    def ab(e=None): return V(.52*c1 + .02, 1.02 + .20*abs(c1)*(c1 > 0), .60 - .10*abs(c1))
    MA = mano((.30 + .30*c1, .92 + .14*(c1 > 0)*c1, .50 - .16*abs(c1)), codo=(1.1, -.2, -.3), g=palma(1, (-.35, .10, 1), (-1, 0, -.2))); MB = mano((-.08 + .34*c1, .74 + .14*(c1 > 0)*c1, .56 - .14*abs(c1)), codo=(1.1, -.2, -.2), g=palma(-1, (.35, .10, 1), (1, 0, -.2))); pe_ = 9 + 4*abs(c1) - 4*ar
    def fx(e):
        o = {}
        if .14 < t < 2.98:
            d_ = e._en('D')[1]((-.02, 0, .02)); i_ = e._en('I')[1]((.02, 0, .02)); m_ = mz(d_, i_, .4); eje_ = uni(V(.55*c1, 1.0 - .25*c1, .55*(1 - c1) + .35)) if c1 > 0 else uni(V(1.25*c1, 1.0 + .95*c1, .90 + .55*c1)); R = lleva(Y_, eje_) @ ry(rad(90*0 + 62*c1)); pA = V(.1, 2.05 + .35*math.sin(math.pi*lim((t - .14)/.5)), .12); w = at*(1 - y2); p = mz(pA, m_, w); o['FxAbanico'] = dict(p=p + R @ V(0, .02, 0)*w, g=mezcla_giro(rx(rad(1100*lim((t - .14)/.45)))*1.0, R, w) if t < 2.5 else mezcla_giro(R, np.eye(3), y2), s=1.32*(cre if t < 2.62 else fin))
        return o
    tor = {}; u = (t - H[1])/1.15
    if 0 < u < 1.0:
        z = .95 + 2.9*u**1.1; k = lim(u*6)*lim((1 - u)*5)
        for i in range(5): tor[f'FxTornado{i}'] = dict(p=V(.10*math.sin(t*9 + i*.9)*(1 + .4*i), 0, z + .08*math.cos(t*8 + i)), g=(0, -(900 - 90*i)*t, 0), s=max(.002, 1.15*k))
    return g_(raiz=(.04*c1, -.070 - .02*abs(c1), .010 + .04*ar), girar=(0, -12*(1 - pulso(t, .05, .3, 3.0, 3.5)) + 10*c1, 0), cadg=(9, 8*c1, 0), pecho=(pe_, 24*c1, -3*c1), cab=(cara(9, pe_) - 14*pulso(t, .15, .3, .5, .7) - 12*y2, 8*(1 - pulso(t, .05, .3, 3.0, 3.5)) - 30*c1, 0), manos=dict(D=mv(t, FRENTE['D'], (.30, .56, ARRIBA('D', .22, 1.55, .26, (0, 0, -1))), (.60, .82, MA), (2.45, 2.75, ARRIBA('D', .24, 1.45, .30, (-1, 0, 0))), (2.95, 3.35, FRENTE['D'])), I=mv(t, FRENTE['I'], (.56, .82, MB), (2.45, 2.75, FRENTE['I']))), puno=(.10 + .65*at*(1 - y2), .10 + .65*at*(1 - y2)), pies=pies_g(0, (.04*ar, 0, .04*c1, 14*max(0, -c1)), (-.04*ar, 0, -.04*c1, 14*max(0, c1))), boca=20*pulso(t, H[0] - .1, H[0], H[0] + .1, H[0] + .3) + 26*pulso(t, H[1] - .1, H[1], H[1] + .3, H[1] + .5), ceno=(18, 18),
              gramo=dict(paleta=(1.0 if t < .16 else 0.0) if t < 2.9 else lim((t - 2.92)*12), brazos=((14, 168*pulso(t, .06, .16, .40, .60) + 168*pulso(t, 2.6, 2.75, 2.95, 3.2)), (14 + 60*abs(c1), 0)), giro=(-12*pulso(t, .1, .16, .3, .5), 0, -10*c1), boca=1.0*(.14 < t < .6 or 1.6 < t < 2.4), ojos='cierra' if abs(c1) > .5 and 1.0 < t < 2.2 else 'abre'), viento=(0, 0, 0), fx=junta(fx, tor, F_(t, .40, H[1] + .2, (0, 0, .70), 0, 1.05), brillos(t, .56, (.1, 2.1, .2), 4, 0, .4, .4, .05, 1.0), *[(lambda u, i: {f'FxAire{i}': dict(p=V(-.1, .85, .9 + 1.3*u), g=(0, 0, 50*i), s=max(.002, (.5 + .9*u)*lim((1 - u)*3)))} if 0 < u < 1 else {})((t - h)/.34, i) for i, h in enumerate(H[:2])], copos(t, H[0], (0, .9, 1.4), 12, 0, .9, 1.0, .3) if t < H[1] else {f'FxCopo{i}': dict(p=V(math.sin(t*11 + i*.52)*(.3 + .06*i), .2 + .13*i, .95 + 2.9*lim(u)**1.1 + math.cos(t*11 + i*.52)*(.3 + .06*i)), g=(0, 300*t, 60*i), s=1.3*lim(u*6)*lim((1.12 - u)*6)) for i in range(12)} if u < 1.12 else {}, *[estrella(t, h, V(.12*(-1)**i, .5 + .2*i, .95 + 2.9*((h - H[1])/1.15)**1.1), i, .9, .2) for i, h in enumerate(H[2:])], puff(t, H[1], (0, .03, .95), 0, 8, 1.1, .6), puff(t, H[1] + 1.10, (0, .05, 3.7), 0, 10, 1.4, .9, .7, .3)))

T_AUR = 4.4; BR = ((.50, 1.46, 34), (-.50, 1.46, 34), (.50, .98, 4), (-.50, .98, 4), (.42, .66, -22), (-.42, .66, -22))          # de dónde nace cada brazo de luz: x, y, grados hacia arriba
def p_aurora(t):
    """Junta las palmas, cierra los ojos. Atrás se prende un sol de aurora y le salen seis brazos más. Ocho en total, y los usa todos."""
    H = GOLPES['Aurora']; me = pulso(t, .12, .50, 1.42, 1.62); na = K(t, (.70, 0), (1.25, 1, 'r'), (3.30, 1), (3.70, 0)); ex = [0.0]*8
    for k, h in enumerate(H[:7]):
        for j in (k % 8, (k + 3) % 8, (k + 5) % 8): ex[j] = max(ex[j], K(t, (h - .12, 0), (h, 1, 'a'), (h + .04, 1), (h + .15, 0)))
    f = K(t, (H[7] - .14, 0), (H[7], 1, 'a'), (H[7] + .28, 1), (H[7] + .5, 0)); ca = pulso(t, H[6] + .06, H[6] + .16, H[7] - .14, H[7]); ju = pulso(t, 1.45, 1.70, 3.35, 3.75); ex = [max(q, f)*(1 - ca) for q in ex]; ret = ex[6] - ex[7]
    ORA = lambda l: palma_en(sg[l], (sg[l]*.022, 1.02, .48), (0, 1, .15), (-sg[l], 0, 0), codo=(1.2, -.5, 0)); pe_ = 9 - 8*me + 6*ju - 8*ca + 10*f
    def fx(e):
        o = {}
        if na > .01:
            o['FxAureola'] = dict(p=e.pos['Pecho'] + V(0, .28, -.36), g=(0, 0, 26*t), s=max(.002, na*(1.02 + .03*math.sin(t*7) + .10*f)))
            for i, (x, y, a) in enumerate(BR):
                n = K(t, (.80 + .06*i, 0), (1.12 + .06*i, 1, 'r'), (3.30, 1), (3.62, 0)); g = 1 if x > 0 else -1; yw = g*(34*(1 - ex[i]) - 12*ex[i]) + 5*math.sin(t*3 + i); pi_ = -a*(1.5 - 1.1*ex[i]) - 16*(1 - ex[i]) + 4*math.sin(t*2.6 + 1.7*i)
                o[f'FxBrazo{i}'] = dict(p=e.pos['Pecho'] + V(x*.80, y - .86, -.10 + .30*ex[i]), g=ry(rad(yw)) @ rx(rad(pi_)), s=max(.002, n*(.80 + .34*ex[i])))
        return o
    A = lambda l, j: _mz(_mz(FRENTE[l], ORA(l), lim(me*1.0)), _mz(EMP(l, .24, .96, .46), EMP(l, .12, 1.0, .82), ex[j]), ju)
    return g_(raiz=(0, -.070 + .05*me - .03*ju, .010 + .05*ju + .06*f), girar=(0, -12*(1 - pulso(t, .05, .35, 3.6, 4.1)), 0), cadg=(9 - 5*me, 0, 0), pecho=(pe_, -10*ret, 0), cab=(cara(9 - 5*me, pe_, 7*me), 8*(1 - pulso(t, .05, .35, 3.6, 4.1)) + 8*ret, 0), manos=dict(D=A('D', 6), I=A('I', 7)), puno=(.05, .05), pies=P_G, parp=(.10 + .9*me,)*2, brilla=na*.9, boca=8*lim(sum(ex)) + 22*f, ceno=(18*(1 - me),)*2, bajo=(.25*(1 - me),)*2, cejas=((-.004 + .010*me, 17*(1 - me)),)*2,
              gramo=dict(brazos=((14, 105*me + 95*ju + 40*ex[6]), (14, 105*me + 95*ju + 40*ex[7])), ojos='cierra' if me > .5 else 'abre', aplasta=1 + .05*ret, boca=1.0*(ju > .5), paleta=1 - lim(me*3)*(t < 1.6)), fx=junta(fx, M_(t, .60, H[0] - .06, (0, 0, ZT + .1), .72), brillos(t, .72, (0, 1.2, -.2), 5, 0, .7, .7, .08, 1.2), *[palmas(t, h, ((.30, -.26, .0, .28, -.30, .1, -.1)[k], (.95, .72, 1.05, .60, .88, .70, .98)[k], 1.10), .8, k) for k, h in enumerate(H[:7])], *[estrella(t, h, V((.30, -.26, .0, .28, -.30, .1, -.1)[k]*.7, (.95, .72, 1.05, .60, .88, .70, .98)[k]*.9, 1.34), k % 6, .8, .16) for k, h in enumerate(H[:7])], palmas(t, H[7], (0, .85, 1.25), 2.6, 7, .40, 1.0), estrella(t, H[7], V(0, .85, 1.45), 0, 2.4, .32), onda(t, H[7], (0, 0, 1.3), 1.2, .5, .9), chispas(t, H[7], V(0, .85, 1.4), 10, 0, 2.8, .6, 1.2), puff(t, H[7], (0, .02, .7), 0, 8, 1.0, .6)))

T_OSA, ZO = 5.4, 1.60
def p_osa(t):
    """Apunta con la garra y prende las estrellas de a una, cada una con su nota: el mango, la olla... la Osa Mayor. Es la tía. Le hace una reverencia chica y la tía
    baja la zarpa."""
    h = GOLPES['Osa_Mayor'][0]; N = NOTAS_O; ap = pulso(t, .20, .60, 2.80, 3.0); k = sum(1 for q in N if t >= q - .16); tg = [OSA[min(6, i)] for i in range(7)]; i0 = max(0, min(6, k - 1)); a_, b_ = tg[max(0, i0 - 1)], tg[i0]; uu = sube(t, N[i0] - .16, N[i0] - .02); q = mz(a_, b_, uu); lev = pulso(t, 2.86, 3.08, 3.40, 3.52); ba = K(t, (3.46, 0), (h, 1, 'a'), (4.35, 1), (4.75, 0)); re = pulso(t, 4.40, 4.62, 4.85, 5.10)
    HM = V(.35, 1.0, 0); d = uni(q - HM - V(0, 0, 0)); SE = palma_en(1, tuple(HM + V(.03, .06, .10) + d*.52), tuple(d), tuple(V(-.5, -.3, 1)), codo=(1, .1, -.4)); ALT = lambda l: ARRIBA(l, .36, 1.60, .16); BAJ = lambda l: palma_en(sg[l], (sg[l]*.26, .70, .76), (0, .1, 1), (0, -1, 0), codo=(1.1, -.1, -.3)); pe_ = 9 - 8*ap - 10*lev + 18*ba + 10*re; cabx = -26*ap - 10*lev
    def fx(e):
        o = {}
        for i in range(7):
            if t >= N[i] and t < h + .10: s = K(t, (N[i], .05), (N[i] + .10, 1.5, 'd'), (N[i] + .26, .80))*(1 + .10*math.sin(t*9 + i*2)) + .55*campana(t, 3.05, .22); z = K(t, (3.46, 0), (h - .02, 1, 'a')); p = mz(OSA[i], V((OSA[i][0] + .2)*.5, 1.0, ZO), z*.0); o[f'FxAstro{i}'] = dict(p=p + V(0, .3*z, 0), g=(0, 0, 24*math.sin(t*2 + i)), s=max(.002, s*(1 - z)))
        for i in range(6):
            u = lim((t - N[i + 1])/.16)*(1 - lim((t - 3.50)/.16))
            if u > 0: o[f'FxLinea{i}'] = dict(p=OSA[i], g=(0, 0, 0), s=max(.002, u))
        if 3.02 < t < h + .72:
            na = K(t, (3.02, .05), (3.40, 1.0, 'r')); y = 2.75 - 2.66*K(t, (3.46, 0), (h, 1, 'a')) + .10*campana(t, h + .09, .08); o['FxZarpa'] = dict(p=V(0, max(.10, y), ZO), g=(-32*(1 - ba), 0, 0), s=max(.002, 1.32*na*lim((h + .72 - t)*4)))
        return o
    return g_(raiz=(0, -.070 + .04*ap + .05*lev - .06*ba, .010 + .05*ba), girar=(0, -12*(1 - pulso(t, .05, .4, 4.8, 5.2)), 0), cadg=(9 - 5*ap + 6*ba, 0, 0), pecho=(pe_, 14*ap*lim(q[0]), 0), cab=(cara(9 - 5*ap + 6*ba, pe_) + cabx*(t < 3.5) + 8*re, 8*(1 - pulso(t, .05, .4, 4.8, 5.2)) + 20*q[0]*ap, 0), manos=dict(D=mv(t, FRENTE['D'], (.18, .55, SE), (2.84, 3.08, ALT('D')), (3.46, h, BAJ('D')), (4.3, 4.6, CUELGA['D']), (4.85, 5.25, FRENTE['D'])), I=mv(t, FRENTE['I'], (.18, .5, CADERA_['I']), (2.84, 3.08, ALT('I')), (3.46, h, BAJ('I')), (4.3, 4.6, CUELGA['I']), (4.85, 5.25, FRENTE['I']))), puno=(.10 + .25*ap, .10), pies=P_G, boca=5*ap + 26*pulso(t, 3.4, 3.5, 4.0, 4.3), mira=(16*q[0]*ap, -14*lim(ap + lev)), parp=(.10 + .55*re,)*2, ceno=(16*(1 - lim(ap + re)) + 6*lev,)*2, cejas=((-.004 + .018*ap, 17 - 20*ap),)*2, brilla=.9*lev + .9*ba,
              gramo=dict(brazos=((14, 150*ap*(.7 + .3*(k % 2)) + 168*lev + 30*ba), (28, 168*lev + 30*ba)), giro=(0, 26*q[0]*ap, 0), cab=(-18*lim(ap + lev), 0, 0), salta=.10*campana(t, h + .14, .13), boca=1.0*(lev > .2 or ba > .3), ojos='abre' if not h < t < h + .3 else 'cierra'),
              fx=junta(fx, M_(t, 2.30, h, (0, 0, ZO), 1.10), *[ting(t, n, tuple(OSA[i] + V(0, 0, .06)), .8, i % 5, .3) for i, n in enumerate(N)], estrella(t, h, V(0, .35, ZO + .4), 0, 2.4, .32), onda(t, h, (0, 0, ZO), 2.1, .65, 1.7), onda(t, h + .1, (0, 0, ZO), 1.4, .5, 1.0, 1), grieta(t, h, 4.8, (0, 0, ZO), 1.4), chispas(t, h, V(0, .4, ZO), 10, 0, 3.6, .7, 1.4), puff(t, h, (0, .04, ZO), 0, 12, 1.9, 1.3, .9, .3), copos(t, h + .1, (0, 1.6, ZO), 12, 0, 1.4, 1.6, 1.2, 1.1, .3), brillos(t, h + .4, (0, .5, ZO), 5, 0, .8, .7, .06, 1.2)))


_g = lambda n, T, f, e=.06, s=.25: (n, T, desde(f, p_guardia, e, s, T))
FISICOS = [_g('Palmadas', T_PAL, p_palmadas), _g('Embestida', T_EMB, p_embestida), _g('Panzazo', T_PAN, p_panzazo), _g('Enganagatos', T_ENG, p_enganagatos), _g('Llave', T_LLA, p_llave), _g('Losa', T_LOS, p_losa), _g('Roca', T_ROC, p_roca), _g('Montanazo', T_MON, p_montanazo)]
RABIA = [_g('Rabieta', T_RAB, p_rabieta)]
MAGICOS = [_g('Pisoton', T_PIS, p_pisoton), _g('Avalancha', T_AVA, p_avalancha), _g('Sal', T_SAL, p_sal), _g('Aplauso', T_APL, p_aplauso), _g('Ventisca', T_VEN, p_ventisca), _g('Abanicazo', T_ABA, p_abanicazo), _g('Aurora', T_AUR, p_aurora), _g('Osa_Mayor', T_OSA, p_osa)]
ATAQUES = FISICOS + RABIA + MAGICOS; TODOS = PC.CLIPS + ATAQUES
def animar(m, solo=None, procesos=4): PC.animar(m, solo, TODOS, procesos)
