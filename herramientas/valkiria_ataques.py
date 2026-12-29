"""Los 16 ataques del Águila valkiria y su rabieta (motor: valkiria_actor.py; gracias y ayudas: valkiria_clips.py).

El rival está a D = 1,75 de ella, sobre el eje z. GOLPES dice en qué segundo pega cada cosa (en múltiplos de 1/30, porque se hornea a 30 por segundo): de ahí
leen la animación, los muñecos del video, el sacudón de la cámara y el sonido. Todo avisa en rojo en el suelo antes de pegar. El único que sujeta es «¿Digno?»:
un segundo de aturdido y se suelta solo.

Todo sale de lo que ella lleva o de lo que ella es: la lanza pararrayos, el escudo, las alas, las trenzas, el cuerno, las piedras de la bolsa, Chisme, su vista de
águila... y del cielo de la cumbre: el trueno, la aurora y la cabalgata de las valkirias.
"""
import math, os, pickle, tempfile
import numpy as np
from valkiria_clips import *
from valkiria_clips import _par, _funde, _mezc
import valkiria_clips as VC
D = 1.75; B0_ = V(0, .62, D)          # dónde está el rival y a qué altura se le apunta
GOLPES = dict(Tres_estocadas=[.70, 1.0, 1.60], Media_luna=[.90, 1.60], Trineo=[1.40, 2.50], Picada=[2.0], Digno=[1.0, 2.40], Golpe_de_alas=[.90, 1.50], Latigo_de_trenzas=[.90, 1.20, 1.50], Lanza_que_vuelve=[1.0, 2.20],
              Rayo_en_la_lanza=[1.10, 1.90], Runas_de_trueno=[1.60, 2.10, 2.60], El_telar=[1.80, 2.70], Muro_de_escudos=[.50, .80, 1.10, 1.70], Ojo_de_aguila=[2.10, 2.70], Huevo_de_trueno=[1.50, 3.10], Lluvia_de_lanzas=[1.50, 1.70, 1.90, 2.10, 2.30, 2.50, 3.0], La_cabalgata=[2.60, 3.10, 3.60, 5.10], Rabieta=[1.80, 2.50, 3.20, 4.0])
FISICOS = ['Tres_estocadas', 'Media_luna', 'Trineo', 'Picada', 'Digno', 'Golpe_de_alas', 'Latigo_de_trenzas', 'Lanza_que_vuelve']; MAGICOS = ['Rayo_en_la_lanza', 'Runas_de_trueno', 'El_telar', 'Muro_de_escudos', 'Ojo_de_aguila', 'Huevo_de_trueno', 'Lluvia_de_lanzas', 'La_cabalgata']
NOMBRES = dict(Tres_estocadas='Tres estocadas', Media_luna='Media luna', Trineo='El trineo', Picada='La picada de la valkiria', Digno='¿Digno?', Golpe_de_alas='Golpe de alas', Latigo_de_trenzas='Látigo de trenzas', Lanza_que_vuelve='La lanza que vuelve', Rayo_en_la_lanza='Rayo en la lanza', Runas_de_trueno='Runas de trueno', El_telar='El telar', Muro_de_escudos='Muro de escudos', Ojo_de_aguila='Ojo de águila', Huevo_de_trueno='Huevo de trueno', Lluvia_de_lanzas='Lluvia de lanzas', La_cabalgata='La cabalgata', Rabieta='¿¡GALLINA!?')
def linea(t, t0, t1, a, b, k=0, largo=None):
    """Aviso en el piso: una raya roja de a hacia b."""
    u = lim((t - t0)/.18)*(1 - lim((t - t1)/.10)); a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = largo or math.hypot(d[0], d[2]); return {f'FxLinea{k}': dict(p=V(a[0], .002*k, a[2]), g=(0, math.degrees(math.atan2(d[0], d[2])), 0), s=np.array([1.0 + .15*math.sin(t*22), 1, L/3.0])*max(.002, u))} if u > .01 else {}
def filo(t, t0, c, d, k=0, tam=1.0, dura=.16):
    """La punta que entra: aguja de luz que se adelanta y se apaga."""
    u = (t - t0 + .034)/dura
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxFilo{k % 3}': dict(p=(np.asarray(c(e) if callable(c) else c, float)) + uni(np.asarray(d, float))*(.22*u - .10), g=lleva_a(d) @ rz(9*u), s=max(.002, tam*lim(u*8 + .3)*lim((1 - u)*2.5)))}
def media(t, t0, c, yaw, k=0, R=1.5, dura=.26, izq=True, incl=0.0):
    """Medialuna que deja la lanza. yaw: hacia dónde queda la cabeza. izq: la lanza va de su derecha a su izquierda."""
    u = (t - t0 + .067)/dura
    if not 0 <= u <= 1: return {}
    return {f'FxMedia{k % 2}': dict(p=V(*c), g=giro(incl, yaw, 0) @ (rz(math.pi) if izq else np.eye(3)), s=max(.002, R*(.92 + .10*u)*lim(u*6 + .2)*lim((1 - u)*3)))}
def libre(p, d, z=(0, .25, 1)): return lz(p, d, z, 'mundo')
MANO_D = QG['manos']['D']
def lucha(**k): return g_(**{**dict(ceno=(28, 28), parp=(.16, .16)), **k})


# ================================================================================ FÍSICOS
@clip('Tres_estocadas', 2.6, 'Guardia')
def Tres_estocadas(t):
    """Dos pinchazos rápidos, un paso y el tercero a fondo, con el trueno en la punta."""
    H = GOLPES['Tres_estocadas']; k = [K(t, (h - .26, 0), (h - .12, -1), (h, 1, 'a'), (h + .06, 1), (h + .24, 0)) for h in H[:2]]; k3 = K(t, (1.12, 0), (1.40, -1), (H[2], 1, 'a'), (H[2] + .22, .95), (2.15, 0)); e_ = k[0] + k[1]; av = K(t, (1.36, 0), (H[2], .46, 'a'), (2.0, .46), (2.35, 0)); f3 = max(0, k3); at = min(0, e_, k3); ad = max(0, k[0], k[1])
    z_ = .150 + .30*ad + .12*at + .30*f3; y_ = .800 + .035*ad - .02*f3 + .05*at; ld = V(-.13*(1 - .4*f3), .04 - .06*f3, 1)
    P = dict(D=camino(t, (.0, PG['D']), (H[2], PG['D']), (H[2] + .05, PG['D'])), I=camino(t, (1.38, PG['I']), (H[2], su3(PG['I'], z=.46)), (2.02, su3(PG['I'], z=.46)), (2.32, PG['I']), alto=.09)); P['D'] = su3(P['D'], talon=26*f3, giro=8*f3)
    return lucha(raiz=(0, 0, av*.62), pies=P, cad=(0, -.050 - .085*f3, .04*ad), cadg=(3 + 6*f3, -10 + 16*ad + 22*f3 - 10*(-at), 0), pecho=(7 + 5*ad + 13*f3 + 4*at, 4 + 14*ad + 20*f3 + 24*at, 0), cab=(-5 - 4*ad - 16*f3, 6 - 24*ad - 34*f3 - 12*at, 0), lanza=lz((.330 - .10*ad - .13*f3, y_, z_), tuple(ld), (0, 1, -.1), 'pecho'), manos=dict(D=toma('Lanza', -.30*f3 - .10*ad, codo=(1, -.35, -.9)), I=toma('Escudo')), escudo=esc((-.250 - .05*ad - .10*f3, .775 + .03*f3, .330 - .10*ad - .20*f3), (-.18 - .5*f3 - .3*ad, .04, 1), e='pecho'), alas=ala(.40 + .16*ad + .52*f3, alza=16 + 8*ad + 14*f3, barre=6 + 12*ad + 16*f3, codo=6, muneca=-6 + 6*f3), alitas=(10 + 8*ad + 14*f3, 8), boca=20*max(ad*.5, f3), luzl=1.0 if 1.18 < t < 2.0 else 0.0, luz=pulso(t, 1.2, 1.4, 1.9, 2.1), viento=(0, 0, -1.6*f3), chisme=ch(t, 2.6, 'agarra' if t > 1.3 and t < 2.1 else 'apunta'),
                 fx=junta(franja(t, .08, H[2], (0, 0, .35), 0, .74), *[filo(t, h, lambda e: punta_(e), (-.05, 0, 1), i, .85) for i, h in enumerate(H[:2])], *[estrella(t, h, (.02, .74 + .1*i, D - .28), 1 + 2*i, .8, .2) for i, h in enumerate(H[:2])], carga(t, 1.20, H[2], lambda e: punta_(e), 0, .55), filo(t, H[2], lambda e: punta_(e), (0, 0, 1), 2, 1.7, .24), descarga(t, H[2], (0, .70, D - .05), 1, 1.7, .30), corre(t, H[2] + .03, (0, 0, D), (0, 0, D + 1.5), 0, .24), chispas(t, H[2], (0, .7, D - .1), 10, 0, 2.4, .5, 1.0), puff(t, H[2], (.0, .02, .62), 0, 6, .7, .35), plumas(t, H[2], (0, 1.0, .3), 4, 0, .9, .6, .4, .5, .9)))

def barrido(t, *S, y=.840, r=.40):
    """La lanza acostada alrededor del cuerpo. S = claves (segundo, ángulo[, forma]): 0 = adelante, 90 = a su derecha."""
    f = K(t, *S); a = rad(f); return f, V(math.sin(a), 0, math.cos(a))
@clip('Media_luna', 2.6, 'Guardia')
def Media_luna(t):
    """Se tuerce entera y barre de lado a lado con la lanza tomada del final; después, la vuelta."""
    H = GOLPES['Media_luna']; f, d = barrido(t, (.10, 8), (.62, 118, 's'), (.76, 122), (H[0], 6, 'a'), (H[0] + .13, -74, 'd'), (1.30, -96), (1.46, -98), (H[1], 0, 'a'), (H[1] + .13, 84, 'd'), (2.05, 60), (2.40, 8)); w = pulso(t, .10, .50, 2.0, 2.40); gir = K(t, (.10, 0), (.70, 30), (H[0], -14, 'a'), (1.05, -30, 'd'), (1.46, -34), (H[1], 10, 'a'), (1.74, 30, 'd'), (2.35, 0)); v = campana(t, H[0], .16) + campana(t, H[1], .16)
    p = V(.150 + .235*math.sin(rad(f)), .850 - .03*v, .120 + .315*max(-.15, math.cos(rad(f)))); L = lz(tuple(p + d*.36*w), tuple(d + V(0, -.05*w + .10*(1 - w), 0)), (0, 1, 0), 'mundo')
    return lucha(cad=(-.02*gir/30, -.055 - .035*w, .02*w), cadg=(4, -10*(1 - w) + gir*.55, 0), pecho=(9 + 3*v, 4*(1 - w) + gir*.9, -.12*gir), cab=(-8, 6*(1 - w) - gir*1.25, 0), pies=dict(D=camino(t, (.1, PG['D']), (.35, pie(.10, 0, -.08, 0, 38)), (2.0, pie(.10, 0, -.08, 0, 38)), (2.3, PG['D'])), I=camino(t, (.35, PG['I']), (.62, pie(-.10, 0, .12, 0, -22)), (2.2, pie(-.10, 0, .12, 0, -22)), (2.5, PG['I']))), lanza=[(1 - w, LG), (w, L)], manos=dict(D=toma('Lanza', -.36*w, codo=(1, -.4, -.8)), I=toma('Escudo')), escudo=esc((-.300 - .05*w, .800, .260 - .10*w), (-.7*w - .18, .04, 1), e='pecho'), alas=ala(.40 + .40*w, alza=16 + 8*w, barre=6 + .12*gir*w, codo=6), alitas=(10 + 12*v, 8), boca=18*v, trz=None, viento=(-2.2*campana(t, H[0], .2) + 2.2*campana(t, H[1], .2), 0, -.4), chisme=ch(t, 2.6, 'agarra'),
                 fx=junta(abanico(t, .12, H[1], (0, 0, .15), 2.0), media(t, H[0], (0, .82, .12), -10, 0, 1.46, .28), media(t, H[1], (0, .82, .12), 10, 1, 1.46, .28, False), *[estrella(t, h, ((-1)**i*.10, .78, D - .25), 1 + i, 1.3, .24) for i, h in enumerate(H)], *[chispas(t, h, (0, .76, D - .2), 7, 5*i, 2.0, .45, .85) for i, h in enumerate(H)], *[puff(t, h, ((-1)**i*.6, .02, 1.1), 7*i, 6, .7, .5) for i, h in enumerate(H)]))

@clip('Trineo', 3.7, 'Guardia')
def Trineo(t):
    """Tira el escudo al suelo, se sube y se te viene encima como en un trineo, con Chisme de capitana. Frena, da la vuelta y pasa otra vez."""
    H = GOLPES['Trineo']; Z0, Z1 = .52, 3.35; zf = lambda t: K(t, (1.0, Z0), (H[0], D, 'a'), (1.78, Z1, 'd'), (2.10, Z1), (H[1], D, 'a'), (2.86, Z0, 'd')); z = zf(t); v = (zf(t + .02) - zf(t - .02))/.04; yaw = K(t, (1.62, 0), (2.02, 180), (2.78, 180), (3.02, 360))*(t < 3.02); lad = 30*campana(t, 1.80, .30) - 22*campana(t, 2.90, .26); on = pulso(t, .84, .96, 2.98, 3.08); so = 4*lim((t - .60)/.34)*(1 - lim((t - .60)/.34)); ba = 4*lim((t - 3.0)/.36)*(1 - lim((t - 3.0)/.36)); ag = pulso(t, .40, .56, .60, .70); yg = rad(yaw); fw = V(math.sin(yg), 0, math.cos(yg))
    pz = K(t, (.60, 0), (.92, Z0)) if t < 1 else (z if t < 3.0 else Z0*(1 - sube(t, 3.0, 3.34))); py = .50*so + .40*ba + .055*on
    ep = V(0, .075 + .03*abs(math.sin(t*31))*lim(abs(v)*.3), pz if t > .92 else Z0); eg = giro(0, yaw, 0) @ giro(0, 0, lad) @ np.column_stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)]) @ rz(TAU*0); tira = mu(ep, eg); E_ = mv(t, EG, (.20, .44, esc((-.10, .55, .42), (0, -.8, .6))), (.44, .60, tira)) if t < 3.02 else mv(t, tira, (3.06, 3.36, EG))
    q = .55 - .25*lim(abs(v)*.2); R_ = giro(0, yaw, 0); f = lambda s: dict(pie(s*(-.02), .055 + .045*0, s*(-.115) + pz, 0, 0)); fp = lambda l: (lambda s: (lambda c: dict(x=float(c[0] - (.136 if s > 0 else -.136)), y=py + .052*on, z=float(c[2] + pz), talon=0.0 if on > .5 else 18*so, giro=yaw + 58, ladeo=0.0, en='mundo'))(R_ @ V(.0 + .02*s, 0, -.13*s)))(1 if l == 'D' else -1)
    w = pulso(t, .48, .66, 3.10, 3.42); P = {}
    for l in 'DI': a, b = PG[l], fp(l); b = dict(b, giro=b['giro'] - 360*(2.5 <= t < 3.02)); P[l] = {k: (a[k]*(1 - w) + b[k]*w if k != 'en' else 'mundo') for k in a}
    P = P if w > 0 else PG; pal = lz((.340, .840, .180), (1, .12 + .10*math.sin(t*7), .25), (0, 0, 1), 'pecho'); L = mv(t, LG, (.50, .80, pal), (3.05, 3.40, LG))
    I = mv(t, toma('Escudo'), (.44, .62, pa('I', (-.560, 1.000, .120), (-.9, .3, .2), (0, -1, 0), codo=(1, -.4, -.5))), (3.02, 3.28, toma('Escudo')))
    chp = mu(ep + R_ @ V(0, .050, .195), giro(0, yaw, 0) @ giro(0, 0, lad*.8)); CA = CASA
    C = ch(t, 3.7, 'alerta') if t < .98 else (dict(ch(t, 3.7, 'apunta'), **brinco(t, .98, 1.14, CA, chp, .22)) if t < 2.90 else dict(ch(t, 3.7, 'agarra'), **brinco(t, 2.90, 3.14, chp, CA, .30))); C = ardi(**{k: v_ for k, v_ in C.items()})
    fx = [franja(t, .20, 1.10, (0, 0, .20), 0, 1.0), franja(t, 1.72, 2.20, (0, 0, 3.4), 180, 1.0) if t > 1.7 else {}, puff(t, .62, (0, .02, Z0), 0, 6, .6, .4), *[puff(t, 1.08 + .10*i, (.18*(-1)**i, .02, zf(1.08 + .10*i) - .2), (3*i) % 12, 3, .75, .28, .45) for i in range(7)], *[puff(t, 2.16 + .10*i, (.18*(-1)**i, .02, zf(2.16 + .10*i) + .2), (3*i) % 12, 3, .75, .28, .45) for i in range(7)], trozos(t, 1.74, (0, .05, Z1), 10, 0, tam=.8, fuerza=2.4, dire=(-.8, 0, 1.0)), puff(t, 1.76, (.1, .02, Z1 + .2), 0, 9, 1.1, .7), *[junta(estrella(t, h, (0, .62, D), 1 + 2*i, 1.6, .28), chispas(t, h, (0, .4, D), 8, 0, 2.4, .5, 1.0)) for i, h in enumerate(H)]]
    return lucha(raiz=(0, py, pz), girar=(0, yaw, lad*.7), eje=(0, 0, 0), pies=P, cad=(0, -.05 - .09*ag - .115*on, 0), cadg=(3 + 6*on, -10*(1 - on) - 46*on, 0), pecho=(7 + 12*ag + 7*on, 4 + 34*on, 0), cab=(-5 - 12*on - 8*ag, 6 + 2*on, -.3*lad), lanza=L, manos=dict(D=MANO_D, I=I), puno=(1, 1 - .8*on), escudo=E_, alas=(ala(.40 + .55*on, alza=16 + 10*on + 6*math.sin(t*13)*on, barre=6 + 14*on), ala(.40 + .55*on, alza=16 + 10*on - 6*math.sin(t*13)*on, barre=6 + 14*on)), alitas=(10 + 16*on, 8 + 8*on), boca=22*on, feliz=(0, 0), ceno=(28 - 20*on,)*2, viento=tuple(-fw*min(2.6, abs(v)*.7)), chisme=C, fx=junta(*fx))

@clip('Picada', 3.7, 'Guardia')
def Picada(t):
    """Sube hasta perderse. Se oye un trueno, el círculo rojo se aprieta... y baja como un rayo, con la lanza por delante."""
    H = GOLPES['Picada'][0]; ag = pulso(t, .14, .40, .44, .56); up = lim((t - .44)/.70); y = 5.2*up**1.25 if t < 1.62 else 0.0; TB = 1.70; u = lim((t - TB)/(H - TB)); cae_ = TB <= t < H; tr = t >= H; sal = lim((t - 2.95)/.40); ba = 4*sal*(1 - sal); cai = K(t, (H, 0), (H + .04, 1, 'd'), (H + .55, .85), (2.95, 0)); ph = TAU*(t - .44)/.36 + math.pi/2
    if t < 1.62: pos = V(0, y, .1*up)
    elif t < H: pos = V(0, 5.2*(1 - u**1.15) + .10*0, .30 + (D - .62 - .30)*u)
    else: pos = V(0, .42*ba, (D - .62)*(1 - suave(sal)))
    vol = 1.0 if .52 < t < H else 0.0; pit = 0.0 if t < TB - .1 or tr else 118 - 74*lim((u - .72)/.28); bj = lz((.150, .800, .330), (-.12, -.10, 1), (0, 1, 0), 'pecho'); cl_ = libre((.030, .640, D - .30 - .02), (0, -.93, .30), (0, .3, 1)); LAf = mv(t, LG, (.16, .40, lz((.330, .800, .120), (0, .5, 1), (0, 1, 0), 'pecho')))
    L = LAf if t < TB - .06 else (bj if t < H - 1/60 else mv(t, cl_, (2.72, 3.05, LG))); PV_ = dict(D=pie(-.03, .06, -.10, 60, 4, en='cuerpo'), I=pie(.03, .02, -.10, 60, -4, en='cuerpo')); PC_ = dict(D=pie(.10, 0, D - .62 - .10, 0, 38), I=pie(-.08, 0, D - .62 + .16, 0, -14))
    if t < .50: P = PG
    elif t < H: P = PV_
    else: P = {l: camino(t, (2.95, PC_[l]), (3.35, PG[l]), alto=.38) for l in 'DI'}
    A = ala(.40 + .5*ag, alza=16 + 30*ag, barre=6) if t < .44 else (bate(ph, 42, 1.0, 10) if t < 1.62 else (ala(.42, alza=-16, barre=34, codo=-20, muneca=-30, fan=.6) if t < H else mezcla(ala(1, alza=30 - 16*sube(t, H, H + .5), barre=-6), _par_g(t, 3.7), sube(t, 2.75, 3.3))))
    c = (0, 0, D)
    return lucha(raiz=tuple(pos), girar=(pit, 0, 0), eje=(0, .85, 0), pies=P, cad=(0, -.05 - .15*ag - .17*cai, 0) if not vol else (0, 0, 0), cadg=(3 + 9*ag + 12*cai, -10*(1 - vol)*(1 - cai), 0), pecho=(7 + 14*ag + 16*cai, 4*(1 - vol), 0), cab=(-5 - 20*ag - 24*cai - (20 if .5 < t < 1.6 else 0) - 30*(pit > 1)*lim(pit/60), 6*(1 - vol), 0), lanza=L, manos=dict(D=MANO_D, I=toma('Escudo')), escudo=mv(t, EG, (H, H + .12, esc((-.420, .800, .100), (-.8, .1, .5), e='pecho')), (2.7, 3.1, EG)), alas=A, alitas=(10 + 12*vol, 8), boca=22*(cae_ or t < H + .3 and tr), luz=1.0 if 1.6 < t < 2.6 else 0.0, luzl=1.0 if 1.6 < t < 2.7 else 0.0, viento=(0, -3.0*up*(t < 1.2) + 3.4*cae_, 0), aplasta=1 - .07*campana(t, H + .04, .10), chisme=ch(t, 3.7, 'agarra' if t < 2.5 else 'fiesta'),
                 fx=junta(puff(t, .48, (0, .02, 0), 0, 10, 1.0, .8), onda(t, .48, (0, 0, 0), 1.2, .5, .8, 0), plumas(t, .56, (0, 1.4, 0), 5, 0, 1.4, .6, .3, 1.3), marca(t, .60, H, c, 1.35 - .50*sube(t, .8, H), 0), rayo(t, 1.34, (-.9, 0, D + .9), 1, .9, .28, tam=.6),
                          (lambda e: {'FxCometa': dict(p=punta_(e, .98), g=lleva(Y, uni(V(0, 5.2, .30 - D + .62))) @ ry(t*20), s=1.0*lim((t - TB)*14 + .1))}) if cae_ else {}, rayo(t, H, c, 0, 1.15, .40, tam=1.7), onda(t, H, c, 1.7, .60, 1.6, 0), onda(t, H + .05, c, 1.25, .5, 1.0, 1), grieta(t, H, 3.45, c, 1.05), trozos(t, H, (0, .1, D), 12, 0, tam=1.0, fuerza=3.2, abre=1.3), puff(t, H, (0, .03, D), 0, 14, 1.3, 1.0, .8, .2), chispas(t, H, (0, .3, D), 12, 0, 3.0, .6, 1.2), *[corre(t, H + .03*i, c, (1.5*math.sin(a), 0, D + 1.5*math.cos(a)), i, .26) for i, a in enumerate((.9, 3.1, 5.2))], plumas(t, H + .05, (0, 1.2, D - .5), 6, 6, .9*1.4, .9, .5, 1.1)))
def _par_g(t, T): return _par(Guardia((t - T) % 1.6)['alas'])[0]

T_DI = 1.40          # dónde queda parada para levantarlo
def digno_rival(t):
    """Dónde cuelga el rival en «¿Digno?»: lo leen el video y la animación. Devuelve (altura, z) o None si está libre."""
    H = GOLPES['Digno']
    if t < H[0] or t > H[1]: return None
    k = K(t, (H[0], 0), (H[0] + .30, 1, 'r'), (H[1] - .22, 1), (H[1] - .10, .85), (H[1], 1.15, 'a')); return .80*k, D - .22*k
@clip('Digno', 3.9, 'Guardia')
def Digno(t):
    """Te engancha con la cruz de la lanza y te levanta. Chisme corre por el asta con la lupa, te mira de cerca y... «¡NO DIGNO!» De un sacudón te manda a volar."""
    H = GOLPES['Digno']; est = K(t, (.42, 0), (.72, -1), (H[0], 1, 'a')); al = K(t, (H[0], 0), (H[0] + .30, 1, 'r'), (H[1] - .24, 1), (H[1] - .10, .82), (H[1], 1.35, 'a'), (H[1] + .14, 1.1), (3.0, 0)); hold = pulso(t, H[0] + .02, H[0] + .25, H[1], H[1] + .2); S = [1.98, 2.16, 2.30]; av = K(t, (.50, 0), (H[0], .20, 'a'), (3.0, .20), (3.4, 0)); f = lim(est) if t < H[0] else 1.0; w3 = pulso(t, .40, .70, 3.0, 3.45)
    d = V(-.06, .02 + .92*max(0, al)*.62, 1); L = lz((.250 - .02*al, .770 + .03*al, .200 + .30*max(0, est)*(t < H[0]) + .30*(t >= H[0])*(1 - .5*lim(al)) - .10*min(0, est)*(-1)), tuple(d), (0, 1, -.1), 'mundo'); Lq = [(1 - w3, LG), (w3, dict(L, p=su(L['p'], (0, 0, av))))]
    if t < 1.20: C = ch(t, 3.9, 'alerta')
    elif t < 2.44:
        r1 = lambda q: en('lanza', (0, .02 + .60*q, .058), marco3((0, 0, 1), (0, 1, 0))); q = K(t, (1.32, 0), (1.62, 1, 's'), (2.20, 1), (2.42, .1)); lu = pulso(t, 1.50, 1.62, 1.95, 2.05); pas = math.sin(TAU*7*t)*(t < 1.64 or t > 2.2); base = dict(giro=(6 + 6*math.sin(TAU*1.6*t)*lu, K(t, (2.0, 0), (2.10, 170), (2.24, 170), (2.34, 180)), 0), cab=(6*lu - 14*(1 - lu), 14*math.sin(TAU*1.7*t)*lu, 0), brazos=((96*lu + 60, 10), (30 + 100*pulso(t, 1.98, 2.08, 2.22, 2.3), 14)), lupa=lu, boca=dice(t, *S, d=.13, amp=1.0), cola=(-20 + 10*pas, 8*pas), pies=(26*pas, -26*pas), salta=.012*abs(pas))
        lug = [(1 - sube(t, 1.20, 1.34), CASA), (sube(t, 1.20, 1.34), r1(q))] if t < 1.6 else r1(q); C = ardi(lugar=lug, **dict(base, salta=base['salta'] + .12*campana(t, 1.27, .08)))
    else: C = dict(ch(t, 3.9, 'fiesta'), **brinco(t, 2.44, 2.76, en('lanza', (0, .08, .058), marco3((0, 0, 1), (0, 1, 0))), CASA, .22))
    P = dict(D=PG['D'], I=camino(t, (.55, PG['I']), (H[0], su3(PG['I'], z=.24)), (3.05, su3(PG['I'], z=.24)), (3.4, PG['I']), alto=.07)); dn = pulso(t, 1.9, 2.02, 2.3, 2.5)
    return lucha(raiz=(0, 0, av*.6), pies=P, cad=(0, -.05 - .05*max(0, est)*(1 - lim(al)) - .02*hold, -.03*lim(al)), cadg=(3 - 5*lim(al), -10 + 14*f*w3, 0), pecho=(7 + 9*max(0, est)*(1 - lim(al)) - 13*lim(al), 4 + 12*w3 + 8*min(0, est), 0), cab=(-5 - 6*lim(al), 6 - 20*w3, 4*pulso(t, 1.3, 1.5, 1.9, 2.0)), mira=(0, 10*hold), parp=(.16 + .16*hold, .16 + .02*hold), ceno=(28 - 10*hold,)*2, cejas=((-.004, 8), (-.004 + .018*pulso(t, 1.3, 1.5, 1.9, 2.0), 8 - 14*pulso(t, 1.3, 1.5, 1.9, 2.0))), boca=dice(t, *S, d=.17, amp=26) + 14*campana(t, H[1], .1), lanza=Lq, manos=dict(D=toma('Lanza', -.16*w3, codo=(1, -.5, -.8)), I=toma('Escudo')), escudo=esc((-.300, .760, .250), (-.5, .04, 1), e='pecho'), alas=ala(.40 + .3*w3, alza=16 + 10*w3, barre=10), alitas=(10 + 10*campana(t, H[1], .2), 8), chisme=C,
                 fx=junta(marca(t, .20, H[0], (0, 0, D), .66), estrella(t, H[0], (0, .60, D - .22), 1, 1.0), puff(t, H[0], (0, .02, D), 0, 5, .6, .35), ting(t, 1.74, lambda e: en_pza(e, 'Chisme', (-.27, 1.20, .14)), .6, 0), estrella(t, H[1], (0, 1.45, D - .1), 3, 1.4), chispas(t, H[1], (0, 1.4, D - .1), 8, 0, 2.2, .5, .9), puff(t, H[1], (.1, .02, .5), 6, 5, .6, .35)))

@clip('Golpe_de_alas', 2.4, 'Guardia')
def Golpe_de_alas(t):
    """Echa las alas atrás y las cierra de golpe: dos ventarrones que te sacan volando."""
    H = GOLPES['Golpe_de_alas']; c = K(t, (.10, 0), (.62, -1), (.76, -1.05), (H[0], 1, 'a'), (H[0] + .12, 1.05), (1.36, -1), (H[1], 1, 'a'), (H[1] + .14, 1.05), (2.15, 0)); w = pulso(t, .10, .5, 1.85, 2.2); at, ad = max(0, -c), max(0, c); v = campana(t, H[0], .13) + campana(t, H[1], .13)
    A = mezcla(ala(.40, alza=16, barre=6, codo=6, muneca=-6), ala(1.0, alza=20*at - 10*ad, barre=30*at - 74*ad, codo=6*at, muneca=10*at - 4*ad, comba=-14*ad + 10*at, incl=-6*ad), w); X_L = lz((.360, .760, .060), (.55, .40, .75), (0, 1, 0), 'pecho')
    return lucha(raiz=(0, 0, -.05*ad*w), cad=(0, -.05 - .06*at*w - .02*ad, -.04*at*w + .05*ad*w), cadg=(3 - 5*at*w + 6*ad*w, -10*(1 - w), 0), pecho=(7 - 13*at*w + 15*ad*w, 4*(1 - w), 0), cab=(-5 + 9*at*w - 19*ad*w, 6*(1 - w), 0), lanza=[(1 - w, LG), (w, X_L)], escudo=[(1 - w, EG), (w, esc((-.390, .740, .040), (-.8, .1, .5), e='pecho'))], alas=A, alitas=(10 - 20*at + 26*ad, 8 + 8*ad), boca=26*v, viento=(0, 0, -1.6*v), pies=dict(D=pie(.06, 0, -.12, 0, 32), I=pie(-.05, 0, .12, 0, -16)), chisme=ch(t, 2.4, 'agarra'), fx=junta(abanico(t, .12, H[1], (0, 0, .15), 2.1), *[soplo(t, h - .02, (0, .62 + .1*(i % 2), .45), y_, i + 3*j, 1.9, .46, .55, 1.9) for j, h in enumerate(H) for i, y_ in enumerate((0, -24, 24))], *[plumas(t, h, (0, .85, .5), 7, 7*j, .85, .9, .25, .3, 1.0, j, (0, .1, 1.6)) for j, h in enumerate(H)], *[puff(t, h + .04, (0, .02, 1.0), 7*j, 7, .9, .9, .55) for j, h in enumerate(H)], *[estrella(t, h + .06, (.0, .72, D - .2), j, 1.0) for j, h in enumerate(H)]))

@clip('Latigo_de_trenzas', 2.7, 'Guardia')
def Latigo_de_trenzas(t):
    """Baja la cabeza, gira como trompo y las trenzas zumban como dos látigos con argollas de oro."""
    H = GOLPES['Latigo_de_trenzas']; g = K(t, (.10, 0), (.50, -70), (H[0], 360, 'a'), (H[1], 720, 'l'), (H[2], 1080, 'l'), (1.95, 1440, 'd')) if t < 1.95 else 1440.0; w = pulso(t, .46, .66, 1.62, 1.95); z = K(t, (.55, 0), (H[0], .78), (1.62, .86), (2.35, 0)); pr = pulso(t, .10, .42, .50, .62); an = math.radians(g); d = lambda a: V(math.sin(a), 0, math.cos(a)); cl = g - 1440 if t >= 1.95 else g
    P = {}
    for l, s in (('D', 1), ('I', -1)): a = g + (90 if s > 0 else -90); q = d(math.radians(a))*.13; P[l] = dict(x=float(q[0] - s*.136)*w + PG[l]['x']*(1 - w), y=.045*max(0, math.sin(an*1.0 + (0 if s > 0 else math.pi)))*w, z=float(q[2]) * w + PG[l]['z']*(1 - w) + z, talon=24*w, giro=g*(w > .01)*1.0 + s*14*w + PG[l]['giro']*(1 - w), ladeo=0.0, en='mundo')
    if t >= 1.95: P = {l: camino(t, (1.95, su3(PG[l], z=z*0 + .86*(1 - 0))), (2.35, PG[l]), alto=.06) for l in 'DI'}
    fl = K(t, (.45, 0), (.62, .95), (1.70, .95), (2.05, 0)); T_ = (dict(D=(.92, .10, -.40), I=(-.92, .10, .40)), fl) if fl > .01 else None; ab_ = lz((.300, .640, .100), (.30, -.95, .1), (0, 0, 1), 'pecho')
    return lucha(raiz=(0, 0, z), girar=(0, cl, 0), eje=(0, 0, 0), pies=P, cad=(0, -.05 - .05*pr - .03*w, 0), cadg=(3, -10*(1 - w), 0), pecho=(7 + 5*w + 6*pr, 4*(1 - w) - 10*pr, 0), cab=(-5 + 10*w + 8*pr, 6*(1 - w), 0), parp=(.16 + .5*w,)*2, trz=T_, lanza=[(1 - w, LG), (w, ab_)], escudo=[(1 - w, EG), (w, esc((-.330, .700, .120), (-.9, .1, .3), e='pecho'))], alas=ala(.40 - .30*w, alza=16 - 14*w, barre=6 + 8*w), alitas=(10 + 20*w, 8 + 10*w), boca=20*w, viento=(0, 0, 0), chisme=ch(t, 2.7, 'agarra' if t < 1.9 else 'susto', giro=(10, 0, 12*math.sin(t*30)*w)), mareo=0.0,
                 fx=junta(marca(t, .14, H[2], (0, 0, .86), 1.10), *[media(t, h - .10*j, (0, .98 - .04*i, z), -20 + 180*j + 60*i, (i + j) % 2, 1.02, .24, False) for i, h in enumerate(H) for j in (0, 1)], *[estrella(t, h, (.12*(-1)**i, .86, D - .20), i, 1.1, .22) for i, h in enumerate(H)], *[chispas(t, h, (0, .84, D - .15), 4, 4*i, 1.8, .4, .8) for i, h in enumerate(H)], *[puff(t, .72 + .16*i, (.2*(-1)**i, .02, .7), (3*i) % 12, 3, .7, .5, .45) for i in range(6)]))

@clip('Lanza_que_vuelve', 3.2, 'Guardia')
def Lanza_que_vuelve(t):
    """Tira la lanza, no la mira más: se lustra las garras. Silba, estira la mano... y la lanza vuelve sola (y te pega por la espalda)."""
    H = GOLPES['Lanza_que_vuelve']; TT, TC = .90, 2.40; ZF = 4.4; w = K(t, (.10, 0), (.62, -1), (TT, 1, 'a'), (1.15, 1), (1.45, 0)); at, ad = max(0, -w), max(0, w); esp = pulso(t, 1.30, 1.55, 2.02, 2.16); ex = pulso(t, 2.06, 2.22, TC + .10, 2.80)
    q0 = V(.300, 1.120, .420); atr = lz((.340, 1.080, -.080), (-.16, .06, 1), (0, 1, 0), 'mundo'); sol = lz(tuple(q0), (-.10, -.06, 1), (0, 1, 0), 'mundo')
    def vuela_l(t):
        if t < 1.42: u = (t - TT)/(1.42 - TT); z = q0[2] + (ZF - q0[2])*(1 - (1 - u)**1.7); y = 1.12 - .34*u; x = .30*(1 - lim(u*2.2)); return V(x, y, z), 0.0
        if t < 1.78: return V(0, .78 + .10*math.sin((t - 1.42)*9), ZF), 180*suave((t - 1.42)/.36)
        u = (t - 1.78)/(TC - 1.78); z = ZF + (.46 - ZF)*(u**1.35); x = .36*lim((u - .72)/.28); y = .86 + .16*u; return V(x, y, z), 180.0
    if t < TT: L = mv(t, LG, (.10, .55, atr), (.70, TT, sol))
    elif t < TC: p, a = vuela_l(t); L = mu(p, giro(0, a, 0) @ marco3((-.02, -.05, 1), (0, 1, 0)) @ ry(t*22*(t < 1.42 or t > 1.8)))
    else: L = mv(t, mu((.36, 1.02, .46), giro(0, 180, 0) @ marco3((-.02, -.05, 1), (0, 1, 0))), (TC, 2.80, lz((.420, .900, .260), (.2, 1, -.2), (0, 0, 1), 'mundo')), (2.72, 3.05, LG))
    unas = pa('D', (.130, .985, .390), (-.50, .75, .15), (0, .2, -1), codo=(1.1, -.6, -.4)); abi = pa('D', (.400, 1.000, .420), (.25, .55, .8), (-.7, .1, .5), codo=(1.1, -.4, -.5)); fuera = pa('D', (.130, .900, .500), (-.1, -.1, 1), (0, -1, 0), codo=(1.1, -.4, -.5))
    D_ = MANO_D if t < TT - .001 else mv(t, pa('D', tuple(q0 - V(0, 0, 0)), (-.1, 0, 1), (-.9, 0, .1), 'mundo'), (TT, TT + .16, fuera), (1.18, 1.52, unas), (2.02, 2.20, abi), (TC - .02, TC + .02, toma('Lanza', 0, codo=(1.1, -.4, -.6))))
    P = dict(D=camino(t, (.62, PG['D']), (TT, su3(PG['D'], z=.05, talon=24)), (1.4, PG['D'])), I=camino(t, (.55, PG['I']), (TT - .05, su3(PG['I'], z=.10)), (1.5, su3(PG['I'], z=.10)), (1.8, PG['I'])))
    return lucha(pies=P, cad=(0, -.05 - .03*at + .03*esp, -.04*at + .07*ad), cadg=(3, -10 + 26*at*(-1) + 20*ad + 6*esp, 0), pecho=(7 - 12*at + 13*ad - 9*esp, 4 - 34*at*(-1)*(-1) + 26*ad, 0), cab=(-5 + 4*at - 12*ad + 9*esp - 6*ex, 6 + 38*at - 30*ad - 26*esp + 8*ex, -8*esp), mira=(-10*esp + 14*ex*(t < TC), -10*esp), parp=(.16 + .32*esp, .16 + .30*esp), ceno=(28 - 18*esp,)*2, cejas=((-.004 + .010*esp, 8 - 6*esp), (-.004 + .018*esp, 8 - 14*esp)), boca=22*ad*(t < 1.2) + 6*pulso(t, 1.66, 1.72, 1.96, 2.02), lanza=L, manos=dict(D=D_, I=toma('Escudo')), puno=(1 - .85*pulso(t, TT, TT + .06, 1.3, 1.5) - .35*esp - .9*pulso(t, 2.06, 2.2, TC - .04, TC + .02), 1), escudo=[(1 - ad*.6, EG), (ad*.6, esc((-.40, .740, .100), (-.8, .1, .5), e='pecho'))], alas=ala(.40 + .3*(at + ad) - .22*esp, alza=16 + 10*ad - 8*esp, barre=6 + 10*at), alitas=(10 + 12*ad + 10*campana(t, 1.72, .12), 8), chisme=ch(t, 3.2, 'apunta' if t < 1.4 else 'fiesta'),
                 fx=junta(franja(t, .20, H[0], (0, 0, .35), 0, 1.0), franja(t, 1.44, H[1], (0, 0, 3.5), 180, 1.0) if t > 1.4 else {}, filo(t, H[0], (0, .95, D - .2), (0, -.03, 1), 0, 1.4, .24), estrella(t, H[0], (0, .92, D - .2), 1, 1.2), chispas(t, H[0], (0, .9, D), 7, 0, 2.0, .45, .9), notas(t, 1.68, 1.95, lambda e: en_cab(e, (0, 1.12, .48)), 2, .7, (.05, .25, .40), .7), descarga(t, 1.62, lambda e: e._en('lanza')[1]((0, .9, 0)), 2, .8, .3), filo(t, H[1], (0, .92, D + .2), (0, .03, -1), 1, 1.4, .24), estrella(t, H[1], (0, .90, D + .2), 2, 1.4), chispas(t, H[1], (0, .9, D), 8, 0, 2.2, .5, 1.0), ting(t, TC, lambda e: e._en('D')[1]((0, .05, .08)), 1.0, 0), puff(t, TT, (.05, .02, .1), 0, 4, .5, .25)))


# ================================================================================ MÁGICOS
@clip('Rayo_en_la_lanza', 3.2, 'Guardia')
def Rayo_en_la_lanza(t):
    """La lanza es un pararrayos: la alza, le cae el rayo encima, le quedan las plumas de punta... y te lo devuelve entero."""
    TR, H = GOLPES['Rayo_en_la_lanza']; al = pulso(t, .15, .60, 1.45, 1.66); ap = pulso(t, 1.45, 1.70, 2.40, 2.80); ca = pulso(t, TR, TR + .06, H, H + .15); tr = temb(t, 15)*ca; k = K(t, (H, 0), (H + .05, 1, 'd'), (H + .45, .3), (2.5, 0)); alz = lz((.330, 1.180, .160), (-.10, 1, .10), (0, 0, 1), 'mundo'); apu = lz((.300, .860, .210), (-.10, -.06, 1), (0, 1, -.1), 'pecho'); L = mv(t, LG, (.12, .58, alz), (1.42, 1.68, apu), (2.45, 2.85, LG))
    return lucha(raiz=(0, 0, -.10*k), cad=(0, -.05 + .05*al - .04*ap - .03*k, 0), cadg=(3 - 2*al, -10, 0), pecho=(7 - 15*al + .8*tr + 3*ap - 10*k, 4 + 4*ap, 0), cab=(-5 - 12*al + tr + 4*ap, 6 - 6*ap, 0), mira=(0, 14*al), parp=(.16 + .1*ap - .14*ca, .16 + .35*ap*(t < H) - .14*ca), lanza=L, escudo=[(1 - al, EG), (al, esc((-.420, .800, .080), (-.8, .1, .5), e='pecho'))], alas=ala(.40 + .55*max(al, k), alza=16 + 16*al + 3*tr + 12*k, barre=6 + 10*k, codo=6 + 2*tr), alitas=(10 + 26*max(al, ca) + 4*tr, 8 + 14*ca), trz=((.0, 1, -.2), .0) if not .01 < ca else (dict(D=(.8, .75, .1), I=(-.8, .75, .1)), .75*ca), boca=18*pulso(t, .55, .7, 1.0, 1.1) + 24*k, luz=lim(max(al, ap)*1.3), luzl=1.0 if TR - .3 < t < 2.5 else 0.0, viento=(0, 0, -1.6*k), chisme=ch(t, 3.2, 'tapa' if .5 < t < 1.5 else ('agarra' if t < 2.4 else 'fiesta')),
                 fx=junta(franja(t, 1.12, H, (0, 0, .35), 0, 1.0), carga(t, .60, TR, lambda e: punta_(e), 2, .45), (lambda e: rayo(t, TR, tuple(punta_(e)), 0, .85, .34, desc=False)), descarga(t, TR, lambda e: punta_(e), 0, 1.7, .30), carga(t, TR + .28, H, lambda e: punta_(e), 1, .95), carga(t, TR + .10, H - .1, lambda e: en_pza(e, 'Pecho', (.10*math.sin(t*50), .9, .25)), 3, .45),
                          *[haz_rayo(t, H + .05*i, lambda e: punta_(e), (0, .66, D + 1.7), i) for i in range(5)], descarga(t, H, (0, .70, D), 2, 1.45, .36), chispas(t, H, (0, .7, D), 12, 0, 2.8, .55, 1.1), *[corre(t, H + .06*i, (0, 0, .6), (.35*(-1)**i, 0, D + 1.4), i, .22) for i in range(3)], puff(t, H + .05, (0, .02, D), 0, 8, .9, .6), puff(t, H, (0, .02, .1), 8, 5, .6, .4)))
def haz_rayo(t, t0, a, b, k=0, dura=.10):
    u = t - t0
    if not 0 <= u < dura: return {}
    def f(e): p = np.asarray(a(e) if callable(a) else a, float); d = np.asarray(b, float) - p; L = float(np.linalg.norm(d)); return {f'FxRayoL{k % 3}': dict(p=p - uni(d)*.05, g=lleva_a(d) @ rz(2.1*k + int(u*30)), s=L*1.02)}
    return f

RU = [(-.62, 0, D - .42), (.62, 0, D - .42), (0, 0, D + .62)]          # dónde caen las tres piedras
@clip('Runas_de_trueno', 3.4, 'Guardia')
def Runas_de_trueno(t):
    """Tres piedras con glifos de su bolsa, de un puñado. Se encienden una por una y ahí mismo cae el rayo: donde ya cayó, no vuelve a caer."""
    H = GOLPES['Runas_de_trueno']; TS = .70; w = pulso(t, .08, .34, 2.6, 3.0); la = K(t, (.50, 0), (TS, 1, 'a'), (.92, 1), (1.25, 0)); ma = [campana(t, h, .15) for h in H]; g = sum(ma); saca = pa('D', (.200, .560, .160), (-.1, -.7, .5), (-1, 0, 0), codo=(1.3, .1, -.6)); atr = pa('D', (.300, .780, .060), (.1, -.3, .9), (0, -1, .2), codo=(1.3, 0, -.6)); sue = pa('D', (.230, 1.000, .500), (-.1, .25, 1), (0, 1, 0), codo=(1.1, -.4, -.5)); mando = pa('D', (.330, 1.180 - .22*g, .300), (0, .9 - 1.3*g, .5 + .3*g), (-.2, 0, 1), codo=(1.2, -.4, -.4))
    D_ = mv(t, MANO_D, (.08, .30, saca), (.36, .52, atr), (.54, TS, sue), (1.05, 1.38, mando), (2.70, 3.05, MANO_D)); L = mv(t, LG, (.04, .28, CLAVA), (2.72, 3.08, LG))
    def fx(e):
        o = {}
        for i, c in enumerate(RU):
            c = V(*c); t1 = TS + .30 + .06*i; on = t >= H[i]
            if .46 < t < TS: o[f'FxTrozo{i}'] = dict(p=e._en('D')[1]((.05*(i - 1), .03, .08)), g=(40*i, 90*i, 0), s=.42)
            elif TS <= t < t1: u = (t - TS)/(t1 - TS); a = np.asarray(recuerda(e, ('ru', i), t, TS, lambda: e._en('D')[1]((0, .04, .08)))); o[f'FxTrozo{i}'] = dict(p=a*(1 - u) + (c + V(0, .05, 0))*u + V(0, .42*4*u*(1 - u), 0), g=(700*u, 300*u, 90*i), s=.45 + .3*u)
            elif t < H[i]: o[f'FxTrozo{i}'] = dict(p=c + V(0, .05, 0), g=(8, 40*i, 6), s=.75); v = (t - t1)/(H[i] - t1); o[f'FxRuna{i}'] = dict(p=c + V(0, .012 + .008*i, 0), g=(0, 30*t*(-1)**i, 0), s=1.42*lim((t - t1)*7)*(1 + .05*math.sin(t*(12 + 26*v))))
            elif t < H[i] + .28: o[f'FxRuna{i}'] = dict(p=c + V(0, .012 + .008*i, 0), g=(0, 60*t, 0), s=max(.002, 1.42*(1 + 1.2*(t - H[i]))*lim((H[i] + .28 - t)*6)))
        return o
    return lucha(respira=resp(t, 1.4), cad=(0, -.05 + .03*w - .02*g, .04*la), cadg=(3, -10 + 10*w, 0), pecho=(7 - 6*w + 12*la + 7*g, 4 + 10*la, 0), cab=(-5 + 4*w - 10*la + 5*g, 6 - 12*la + (K(t, (1.2, 0), (H[0], -14), (H[1] - .2, -14), (H[1], 14), (H[2] - .2, 14), (H[2], 0))), 0), mira=(0, -8*w), manos=dict(D=D_, I=toma('Escudo')), puno=(1 - .3*pulso(t, .1, .2, .3, .35) - .85*pulso(t, TS - .03, TS + .03, 1.0, 1.2) - .5*pulso(t, 1.2, 1.35, 2.6, 2.8) + .4*g, 1), lanza=L, alas=ala(.40 + .25*w, alza=16 + 10*w - 14*g, barre=6), alitas=(10 + 12*g, 8), boca=20*g, luz=pulso(t, 1.1, 1.3, 2.6, 2.8), chisme=ch(t, 3.4, 'apunta' if t < 1.4 else 'fiesta'),
                 fx=junta(fx, *[marca(t, TS + .32 + .06*i, H[i], RU[i], .80, i) for i in range(3)], *[puff(t, TS + .30 + .06*i, RU[i], 3*i, 3, .45, .16, .4) for i in range(3)], *[junta(rayo(t, h, RU[i], i, 1.0, .30, tam=1.3), onda(t, h, RU[i], .85, .42, .9, i), chispas(t, h, V(*RU[i]) + V(0, .25, 0), 4, 4*i, 1.9, .45, .9), trozos(t, h, V(*RU[i]) + V(0, .05, 0), 3, 3 + 3*i, tam=.6, fuerza=2.2, semi=i), puff(t, h, V(*RU[i]) + V(0, .02, 0), (4*i) % 12, 4, .8, .5, .5)) for i, h in enumerate(H)]))

TE1 = [-1.10, -.02, 1.06]; TE2 = [-.56, .52]          # la primera trama deja libres los cuadros del medio; la segunda, los de los hilos de antes
@clip('El_telar', 3.7, 'Guardia')
def El_telar(t):
    """Las valkirias tejen el destino: rasguea la lanza como un arpa y en el suelo aparece la trama. Cuando pega un tirón, los hilos se levantan. Después, otra trama corrida."""
    H = GOLPES['El_telar']; w = pulso(t, .10, .50, 2.95, 3.35); ti = [K(t, (h - .30, 0), (h - .10, -.6), (h, 1, 'a'), (h + .30, 0)) for h in H]; tt = sum(ti); ra = math.sin(TAU*2.6*t)*pulso(t, .5, .65, H[1] - .35, H[1] - .25)*(1 - lim(abs(ti[0])*3)); LA = lz((-.080, .780, .300), (.10, 1, .02), (0, 0, 1), 'pecho'); LB = lz((-.080, .840 + .10*max(0, tt), .300), (.10, 1, .02), (0, 0, 1), 'pecho'); arp = pa('D', (.120 + .10*max(0, tt), .900 + .13*ra + .20*max(0, tt) - .10*max(0, -tt), .420 - .12*max(0, tt)), (-.85, .1 + .3*max(0, tt), .35), (0, -.4, -1), codo=(1.1, -.5, -.4))
    I = mv(t, toma('Escudo'), (.14, .32, pa('I', (-.420, .640, .150), (0, -.5, .6), (.8, 0, -.2))), (.32, .52, toma('Lanza', .0, codo=(1.1, -.6, -.4))), (2.98, 3.12, pa('I', (-.420, .640, .150), (0, -.5, .6), (.8, 0, -.2))), (3.12, 3.30, toma('Escudo'))); E_ = mv(t, EG, (.04, .32, APOYA), (3.06, 3.36, EG)); DD = mv(t, MANO_D, (.34, .52, arp), (2.95, 3.20, MANO_D))
    def hilos(T, h, t0, n0, kk):
        o = {}; a, b = lim((t - t0)/.30), lim((h + .42 - t)*6)
        if a <= 0 or b <= 0: return o
        su = K(t, (h - .03, 0), (h + .03, 1, 'd'), (h + .42, .6))
        for i, x in enumerate(T):
            for j in (0, 1): c = V(x, .004*j, D) if j == 0 else V(0, .004*j, D + x); s = max(.002, a*b); o[f'FxHilo{(n0 + 2*i + j) % 10}'] = dict(p=c, g=(0, 90*j, 0), s=np.array([1.0 + 1.6*su, .10 + 2.0*su, .92*a])*b)
        return o
    lin = lambda T, a, b, k0: [linea(t, a + .05*i, b, V(x, .02, D - 1.5) if j == 0 else V(-1.5, .02, D + x), V(x, .02, D + 1.5) if j == 0 else V(1.5, .02, D + x), k0 + 2*i + j) for i, x in enumerate(T) for j in (0, 1)]
    L1 = lin(TE1, .62, H[0], 0) if t < H[0] + .15 else lin(TE2, H[0] + .34, H[1], 0)
    return lucha(respira=resp(t, 1.4), cad=(0, -.05 + .04*w + .03*max(0, tt) - .03*max(0, -tt), 0), cadg=(3, -10 + 10*w, 0), pecho=(7 - 4*w - 9*tt, 4 - 4*w + 4*ra, 0), cab=(-5 + 5*w - 5*max(0, tt) + 2*ra, 6 - 12*w + 4*ra, 5*ra), parp=(.16 + .34*w*(1 - lim(abs(tt)*2)),)*2, ceno=(28 - 20*w + 18*max(0, tt),)*2, manos=dict(D=DD, I=I), puno=(1 - .75*w + .7*w*lim(abs(tt)*2), 1), lanza=[(1 - w, LG), (w, LB)], escudo=E_, alas=ala(.40 + .45*w, alza=16 + 6*w + 12*tt, barre=6 - 10*w, codo=6), alitas=(10 + 4*ra + 16*max(0, tt), 8), boca=18*max(0, tt), luz=lim(w*1.2), luzl=1.0 if .6 < t < 3.0 else 0.0, chisme=ch(t, 3.7, 'fiesta' if t > .6 and t < 3 else 'alerta'),
                 fx=junta(*L1, hilos(TE1, H[0], .70, 0, 0), hilos(TE2, H[1], H[0] + .45, 6, 1) if t > H[0] + .43 else {}, notas(t, .62, H[1] - .4, lambda e: e._en('lanza')[1]((0, .25, .05)), 5, 1.1, (.30, .50, .25), .7), *[junta(descarga(t, h, (0, .35, D), i, 1.5, .3), chispas(t, h, (0, .3, D), 12, 0, 2.6, .5, .9, 1.3), onda(t, h, (0, 0, D), 1.5, .5, .5, 2)) for i, h in enumerate(H)]))

@clip('Muro_de_escudos', 3.0, 'Guardia')
def Muro_de_escudos(t):
    """Tres golpes de lanza contra el escudo y le contestan sus hermanas: ocho escudos de luz la rodean... y salen disparados."""
    H = GOLPES['Muro_de_escudos']; hz = K(t, *[q for h in H[:3] for q in ((h - .16, 0), (h, 1, 'a'), (h + .10, .1))]) if t < 1.3 else 0.0; w = pulso(t, .08, .34, 1.25, 1.45); ex = K(t, (1.20, 0), (1.55, -1), (H[3], 1, 'a'), (2.10, .8), (2.60, 0)); at, ad = max(0, -ex), max(0, ex); EB = esc((-.110, .870 + .02*hz, .360), (.30, .10, 1), e='pecho'); LB = lz((.300 - .02*hz, .760 + .02*hz, .330 + .02*hz), (-.40 + .06*hz - .20*(1 - hz)*0 + .34*(1 - hz), 1, .22 - .06*hz), (0, 0, 1), 'pecho')
    def fx(e):
        o = {}
        for i in range(8):
            a = TAU*i/8; tn = H[min(2, i//3)] + .04*(i % 3); s = K(t, (tn, 0), (tn + .16, 1, 'r'), (2.30, 1), (2.42, 0)); r = .72 - .10*at; b = a
            if t >= H[3]: u = (t - H[3])/.62; r = .72 + 2.6*u**.9
            else: b = a + rad(260*(1 - suave(lim((t - tn)/.6))))*0 + rad(-90*(1 - suave(lim((H[3] - .18 - tn) and (t - tn)/(H[3] - .18 - tn)))))
            d = V(math.sin(b), 0, math.cos(b))
            if s > .01: o[f'FxEscu{i}'] = dict(p=d*r + V(0, .52 + .03*math.sin(t*6 + i), 0), g=giro(0, math.degrees(b), 0) @ rz(t*(3 + 9*(t > H[3]))), s=s*(1.0 + .25*lim((t - H[3])*3)))
        return o
    return lucha(cad=(0, -.05 - .08*at + .04*ad - .015*hz, 0), cadg=(3, -10 + 6*w, 0), pecho=(7 + 9*at - 13*ad + 3*hz, 4 + 5*w, 0), cab=(-5 - 8*at + 2*ad + 2*hz, 6 - 6*w, 0), lanza=mv(t, LG, (.06, .32, LB), (1.20, 1.48, lz((.360, .780, .120), (.35, .9, .3), (0, 0, 1), 'pecho')), (2.35, 2.72, LG)), escudo=mv(t, EG, (.06, .32, EB), (1.20, 1.48, esc((-.330, .780, .200), (-.6, .1, .8), e='pecho')), (2.35, 2.72, EG)), alas=ala(.40 - .25*at + .60*ad, alza=16 - 14*at + 16*ad, barre=6 - 20*at + 6*ad), alitas=(10 + 12*hz + 22*ad, 8), boca=16*hz + 28*ad, luz=pulso(t, .5, .6, 2.3, 2.6), chisme=ch(t, 3.0, 'tapa' if t < 1.4 else 'fiesta'),
                 fx=junta(fx, *[linea(t, H[min(2, i//3)], H[3], (.5*math.sin(TAU*i/8), 0, .5*math.cos(TAU*i/8)), (3.0*math.sin(TAU*i/8), 0, 3.0*math.cos(TAU*i/8)), i) for i in range(8)], *[junta(descarga(t, h, lambda e: e._en('escudo')[1]((.10, .10, .07)), i, .8, .22), brillos(t, h, lambda e: e._en('escudo')[1]((.10, .10, .07)), 2, 2*i, .16, .35, .04, .8)) for i, h in enumerate(H[:3])], onda(t, H[3], (0, 0, 0), 2.2, .55, .9, 2), puff(t, H[3], (0, .02, 0), 0, 10, .9, .8), estrella(t, H[3] + .20, (0, .60, D - .2), 1, 1.3), chispas(t, H[3] + .20, (0, .6, D - .1), 9, 0, 2.2, .5, 1.0)))

def ojo_sigue(t):
    """Por dónde anda el reflector en «Ojo de águila» (y el rival, que trata de escapársele): (x, z)."""
    H = GOLPES['Ojo_de_aguila'][0]; return KV(t, (.55, (0, D + .9)), (.85, (0, D)), (1.20, (-.62, D + .15)), (1.60, (.58, D - .10)), (H - .12, (.10, D + .05)), (H, (0, D)))
@clip('Ojo_de_aguila', 3.7, 'Guardia')
def Ojo_de_aguila(t):
    """Cierra un ojo y del cielo baja un foco que te sigue a todas partes. Cuando se pone rojo ya te vio: ahí cae el rayo, con lanza y todo."""
    TF, H = GOLPES['Ojo_de_aguila']; w = pulso(t, .15, .50, 2.95, 3.35); q = ojo_sigue(t); on = K(t, (.50, 0), (.80, 1, 'r'), (H + .10, 1), (H + .30, 0)); fij = pulso(t, TF, TF + .12, H, H + .1); ti = K(t, (TF + .10, 0), (H - .12, -1), (H, 1, 'a'), (H + .4, .6), (3.1, 0)); at, ad = max(0, -ti), max(0, ti); vis = pa('D', (.150, 1.300, .280), (-.90, .25, .15), (0, -.6, .8), 'cabeza', codo=(1.2, -.3, -.2)); baja = pa('D', (.280, .860 + .26*at - .10*ad, .420), (-.05, .5 - 1.0*ad, 1), (0, -1, 0), codo=(1.1, -.4, -.5)); yaw = math.degrees(math.atan2(q[0], q[1]))
    D_ = mv(t, MANO_D, (.18, .50, vis), (TF - .04, TF + .22, baja), (3.0, 3.35, MANO_D)); L = mv(t, LG, (.04, .28, CLAVA), (3.02, 3.38, LG))
    def fx(e):
        o = {}
        if on > .01: c = V(q[0], .0, q[1]); s = on*(1 - .30*fij + .04*math.sin(t*(8 + 30*fij))); o['FxOjo'] = dict(p=c + V(0, .010, 0), g=(0, 40*math.sin(t*2)*(1 - fij), 0), s=max(.002, s*1.15)); o['FxHaz'] = dict(p=c, g=(4*math.sin(t*3), 0, 5*math.sin(t*2.3)), s=max(.002, s))
        if H - .20 < t < H + .75: u = lim((t - H + .20)/.20); o['FxLanza1'] = dict(p=V(0, 3.4*(1 - u*u) + .02, D), g=(0, 60, 0), s=1.45*lim((H + .75 - t)*5))
        return o
    return lucha(respira=resp(t, 1.6), cad=(0, -.05 + .035*w, .02*w), cadg=(3, -10 + 10*w, 0), pecho=(7 - 4*w - 8*at + 12*ad, 4 - 4*w + .4*yaw*w, 0), cab=(-5 + 2*w + 5*ad, 6 - 6*w + .7*yaw*w*(1 - fij), 7*w*(1 - fij)), mira=(.5*yaw*w, -6*w), parp=(.16 + .10*w, .16 + .84*w*(1 - .0)*(t < 3.0)), bajo=(.25, .25 + .4*w), pup=1 - .30*w, cejas=((-.004 + .014*w, 8 - 4*w), (-.004 - .004*w, 8 + 6*w)), manos=dict(D=D_, I=toma('Escudo')), puno=(1 - .95*w + .5*fij, 1), lanza=L, alas=ala(.40 + .10*w + .45*ad, alza=16 + 8*at, barre=6), alitas=(10 + 8*w*math.sin(t*5) + 16*ad, 8), boca=22*ad*(t < H + .3), luz=w, chisme=ch(t, 3.7, 'apunta' if t < H else 'fiesta', giro=(14, 22 + yaw, 0)),
                 fx=junta(fx, marca(t, TF, H, (0, 0, D), .74), aviso(t, TF, (0, 1.88, .05), .55, .8), rayo(t, H, (0, 0, D), 0, 1.1, .40, tam=1.8), rayo(t, H + .10, (0, 0, D), 2, 1.1, .30, tam=1.2), onda(t, H, (0, 0, D), 1.4, .55, 1.3, 1), grieta(t, H, 3.45, (0, 0, D), .75), trozos(t, H, (0, .1, D), 10, 0, tam=.9, fuerza=2.8), puff(t, H, (0, .02, D), 0, 11, 1.1, .8), chispas(t, H, (0, .4, D), 12, 0, 2.8, .55, 1.1)))

Z_H = .80
def pollo_va(t):
    """El pollito de trueno: (x, y, z, rumbo, dónde está la patita). Sale del huevo, te ve y corre."""
    H0, H = GOLPES['Huevo_de_trueno']; ta = 2.02; u = lim((t - ta)/(H - ta)); z = Z_H + (D - .16 - Z_H)*(u**1.4); x = .24*math.sin(math.pi*2*u)*(1 - u); sal = abs(math.sin(math.pi*(t - ta)/.13))*(0 < u < 1); y0 = .30*4*lim((t - H0)/.26)*(1 - lim((t - H0)/.26)); return x, .10 + .055*sal + y0, z, 24*math.cos(math.pi*2*u)*(0 < u < 1), sal
@clip('Huevo_de_trueno', 4.0, 'Guardia')
def Huevo_de_trueno(t):
    """Se le escapa un huevo de debajo del ala. «¡No es mío!» Se quiebra, sale un pollito de trueno, te encuentra cara de mamá... y corre a abrazarte. No lo abraces."""
    H0, H = GOLPES['Huevo_de_trueno']; TS = .62; sus = pulso(t, TS + .06, TS + .16, 1.35, 1.5); niega = math.sin(TAU*3*t)*pulso(t, .92, 1.0, 1.32, 1.42); esf = pulso(t, .12, .36, .56, .66); S = serie(.94, 3, .15); m_ = pulso(t, 2.0, 2.2, H + .1, H + .4); boom = campana(t, H + .04, .16)
    def fx(e):
        o = {}
        if TS <= t < H0:
            b = np.asarray(recuerda(e, 'hu', t, TS, lambda: en_pza(e, 'Cadera', (.02, .62, .16))), float); u = t - TS; q = lim(u/.34); p = b*(1 - q) + V(0, .10, Z_H)*q; y = b[1] - .5*9*min(u, .34)**2*1.0; p[1] = max(.10, y) if u < .34 else .10 + .10*abs(math.sin(math.pi*(u - .34)/.22))*lim((.78 - u)*3); tb = lim((t - 1.12)*3); o['FxHuevo'] = dict(p=p + V(.012*math.sin(t*70)*tb, 0, 0), g=(0, 30*u, 12*math.sin(t*38)*tb + 8*math.sin(u*9)*(1 - tb)), s=.66*lim(u*12 + .3))
        elif H0 <= t < H:
            x, y, z, g, sal = pollo_va(t); fl = 50*math.sin(t*(48 if t > 2.0 else 20)); o['FxPollo'] = dict(p=(x, y, z), g=(8*sal, g + 180*pulso(t, H0 + .02, H0 + .03, 1.80, 1.96), 12*math.sin(t*30)*(t > 2.0)), s=.95*lim((t - H0)*14 + .4)); P_ = e.P; [o.update({'FxPollo' + l: dict(p=P_['FxPollo' + l], g=(0, 0, k*(20 + fl)), s=1.0)}) for l, k in (('A', 1), ('B', -1))]
        if H0 <= t < H0 + .9:
            for i in range(4): a = TAU*i/4 + .4; u = t - H0; p = V(0, .12, Z_H) + V(math.sin(a)*.9, 1.7, math.cos(a)*.9)*u - V(0, 4.5*u*u, 0); p[1] = max(.03, p[1]); o[f'FxCasc{i}'] = dict(p=p, g=(400*min(u, .5), 90*i, 300*min(u, .5)), s=.60*lim((.9 - u)*5))
        return o
    pz = pollo_va(t)
    return lucha(respira=resp(t, 1.4), cad=(0, -.05 - .07*esf + .03*sus, -.03*esf), cadg=(3 + 8*esf, -10, 5*esf), pecho=(7 + 8*esf - 7*sus - 8*boom, 4, 0), cab=(-5 + 4*esf + 16*pulso(t, TS + .06, TS + .16, .86, .94) + 10*m_*(1 - lim((t - 2.4)*2)) - 8*boom, 6 + 22*niega, 3*math.sin(t*4)*m_), mira=(8*niega, -20*pulso(t, TS + .06, TS + .16, .86, .94) - 14*m_*(t < H)), parp=(.16 + .6*esf - .14*sus,)*2, ceno=(28 - 30*max(sus, esf*.6, .8*m_*(t < H)),)*2, cejas=((-.004 + .020*max(sus, .7*m_), 8 - 14*max(sus, m_)),)*2, pup=1 - .35*sus, boca=dice(t, *S, d=.14, amp=24) + 10*sus*(t < .9) + 20*boom, bajo=(.25 + .3*m_*(t < H),)*2, escudo=mv(t, EG, (.90, 1.02, esc((-.330, .740, .300), (-.7, .1, .7), e='pecho')), (1.5, 1.9, EG)), alas=(ala(.40 + .10*esf + .35*boom, alza=16 - 18*esf + 12*sus), ala(.40 + .10*esf + .35*boom, alza=16 - 18*esf + 12*sus)), alitas=(10 - 24*esf + 26*sus + 10*niega + 20*boom, 8 + 12*sus), chisme=ch(t, 4.0, 'risa' if .8 < t < 2.4 else ('tapa' if 2.4 <= t < H + .2 else 'fiesta')),
                 fx=junta(fx, plumas(t, TS, (0, .62, .2), 3, 0, 1.0, .25, .2, .4, .8), sudor(t, .95, 1.5, 1), puff(t, TS + .34, (0, .02, Z_H), 0, 3, .4, .16), descarga(t, H0, (0, .16, Z_H), 0, .9, .3), estrella(t, H0, (0, .2, Z_H), 1, .8), marca(t, 2.02, H, (0, 0, D), .92), *[puff(t, 2.10 + .13*i, (pollo_va(2.1 + .13*i)[0], .02, pollo_va(2.1 + .13*i)[2]), 6 + (2*i) % 6, 2, .35, .10, .35) for i in range(7)],
                          junta(descarga(t, H, (0, .40, D), 1, 1.9, .36), descarga(t, H + .06, (0, .7, D), 2, 1.4, .3), onda(t, H, (0, 0, D), 1.35, .55, 1.4, 1), chispas(t, H, (0, .4, D), 12, 0, 3.0, .6, 1.2, 1.3), puff(t, H, (0, .02, D), 0, 14, 1.1, .8, .7, .2), plumas(t, H, (0, .6, D), 8, 3, 1.0*.85, .8, .5, .6, .8), *[corre(t, H + .02*i, (0, 0, D), (1.4*math.sin(TAU*i/5 + .4), 0, D + 1.4*math.cos(TAU*i/5 + .4)), i, .24) for i in range(3)])))

LL = [(-.62, 0, D + .35), (.66, 0, D - .15), (-.15, 0, D - .72), (.30, 0, D + .85), (-.95, 0, D - .35), (.95, 0, D + .55), (0, 0, D)]          # dónde cae cada lanza; la última es la grande
@clip('Lluvia_de_lanzas', 4.0, 'Guardia')
def Lluvia_de_lanzas(t):
    """Dibuja un círculo en el cielo con la punta y las lanzas de sus hermanas caen una por una. Quedan clavadas un rato: ahí no vuelve a caer nada. La última es la de ella."""
    H = GOLPES['Lluvia_de_lanzas']; w = pulso(t, .10, .50, 2.55, 2.75); c = TAU*1.4*(t - .4); tr = campana(t, H[6], .14); arr = lz((.330, 1.150, .180), (.16*math.sin(c), 1, .16*math.cos(c)), (0, 0, 1), 'mundo'); TL = 2.62; TB = 3.38; ab = pulso(t, .12, .5, 3.0, 3.5); baja = K(t, (2.60, 0), (2.78, .8), (H[6], 1, 'a'), (3.2, .8), (3.5, 0)); LV = lz((.05, .66, D - .02), (0, -1, .02), (0, 0, 1), 'mundo')
    if t < TL: L = mv(t, LG, (.12, .48, arr))
    elif t < H[6]: u = (t - TL)/(H[6] - TL); L = lz((.33*(1 - u), 1.15 + 3.0*lim(u*2.4) if u < .42 else 4.6*(1 - ((u - .42)/.58)**1.6) + .66, .18 + (D - .20)*lim((u - .3)/.3)), (0, 1 if u < .42 else -1, .02), (0, 0, 1), 'mundo')
    else: L = mv(t, LV, (3.18, TB, lz((.390, .900, .380), (.1, .9, .3), (0, 0, 1), 'mundo')), (TB, 3.72, LG))
    alt_ = pa('D', (.330, 1.180, .200), (0, 1, .1), (-.2, 0, 1), codo=(1.1, -.4, -.4)); tira_ = pa('D', (.300, .820, .440), (0, -.3, 1), (0, -1, 0), codo=(1.1, -.4, -.5)); pide = pa('D', (.390, .900, .400), (.2, .5, .8), (-.7, .1, .5), codo=(1.1, -.4, -.5)); D_ = MANO_D if t < TL else mv(t, alt_, (2.76, H[6], tira_), (3.10, 3.24, pide), (TB - .02, TB + .02, toma('Lanza', 0, codo=(1.1, -.4, -.6))))
    def fx(e):
        o = {}
        for i in range(6):
            t0 = H[i] - .24; p = V(*LL[i]); cl = K(t, (H[i], 0), (H[i] + .03, 1), (H[i] + .30, 0)); fin = H[i] + 1.0
            if t0 <= t < fin: u = lim((t - t0)/.24); d = uni(V(.10*math.sin(2.1*i), -1, .10*math.cos(2.1*i))); q = p - d*(4.2*(1 - u)) + d*(.22*lim((t - H[i])*30)); o[f'FxLanza{i}'] = dict(p=q, g=lleva(Y, -d) @ rz(rad(5*math.sin(t*50)*cl)), s=.95*lim((fin - t)*5))
        return o
    ci = pulso(t, .45, .75, 2.5, 2.7)
    return lucha(respira=resp(t, 1.4), cad=(0, -.05 + .05*ab - .06*baja, .03*baja), cadg=(3 - 2*ab, -10 + 6*ab, 0), pecho=(7 - 13*w + 14*baja, 4 + 6*baja, 0), cab=(-5 - 12*w + 2*baja, 6 - 6*ab, 2.5*math.sin(c)*w), mira=(0, 14*w), lanza=L, manos=dict(D=D_, I=toma('Escudo')), puno=(1 - .8*pulso(t, TL, TL + .06, TB - .06, TB), 1), escudo=[(1 - ab, EG), (ab, esc((-.410, .800, .120), (-.8, .1, .5), e='pecho'))], alas=ala(.40 + .52*ab, alza=16 + 14*w - 16*baja, barre=6), alitas=(10 + 16*w, 8), boca=20*pulso(t, .55, .7, 1.2, 1.4) + 26*campana(t, H[6] - .06, .16), luz=ab, luzl=1.0 if .4 < t < 3.3 else 0.0, chisme=ch(t, 4.0, 'fiesta' if t < 3.4 else 'alerta'),
                 fx=junta(fx, onda(t, .55, (0, 2.9, .35), .9, .9, .15, 2), carga(t, .5, TL, lambda e: punta_(e), 3, .5), *[marca(t, max(.70 + .10*i, H[i] - .75), H[i], LL[i], .40, i % 4) for i in range(6)], marca(t, 2.56, H[6], LL[6], .85, 3) if t > 2.5 else {}, *[junta(puff(t, H[i], V(*LL[i]) + V(0, .02, 0), (3*i) % 12, 3, .55, .22, .45), chispas(t, H[i], V(*LL[i]) + V(0, .15, 0), 2, (2*i) % 12, 1.4, .4, .8), descarga(t, H[i], V(*LL[i]) + V(0, .12, 0), i, .7, .2)) for i in range(6)], rayo(t, H[6], LL[6], 0, 1.1, .38, tam=1.7), onda(t, H[6], LL[6], 1.45, .55, 1.4, 1), grieta(t, H[6], 3.75, LL[6], .8), trozos(t, H[6], (0, .1, D), 10, 0, tam=.85, fuerza=2.8), puff(t, H[6], (0, .02, D), 0, 12, 1.0, .8), chispas(t, H[6], (0, .3, D), 12, 0, 2.8, .55, 1.1), ting(t, TB, lambda e: e._en('D')[1]((0, .05, .08)), 1.0, 0)))

CX = [-.98, .98, 0.0]          # los tres carriles de la cabalgata, en el orden en que pasan
@clip('La_cabalgata', 6.4, 'Guardia')
def La_cabalgata(t):
    """Toca el cuerno y se apaga el cielo. Contestan sus hermanas: tres bandadas de águilas de luz, una por carril. Y al final baja ella por el del medio, hecha un rayo."""
    H = GOLPES['La_cabalgata']; TOC = [.80, 1.02, 1.24, 1.46]; so = max([math.sin(math.pi*lim((t - s)/d))**.4 for s, d in zip(TOC, (.18, .18, .18, .75))]); bo = pulso(t, .40, .72, 2.18, 2.42); w = pulso(t, .06, .40, 5.7, 6.1); dir_ = pulso(t, 2.35, 2.55, 3.75, 3.95); go = K(t, (3.95, 0), (4.25, -1), (4.40, -1), (4.70, 0)); TV, TF, HB = 4.42, 5.42, H[3]
    CB = V(0, 1.105, .470); Rb = giro(-20 - 5*so, 0, 0); cu_ = lugar('cabeza', tuple(CB - Rb @ V(0, .005, -.12)), Rb); cint = lugar('cadera', (-.196, .600, .060), giro(28, 172, 0)); CU = None if not .30 < t < 2.86 else mv(t, cint, (.34, .70, cu_), (2.22, 2.80, cint)); ag = dict(mano((-.036, .015, -.050), 'cuerno', palma(-1, (.35, .1, .9), (.9, .1, -.35)), codo=(1.2, -.3, -.4)))
    I = mv(t, toma('Escudo'), (.12, .28, pa('I', (-.250, .620, .120), (.2, -.5, .8), (.8, 0, -.2), codo=(1.3, .2, -.6))), (.30, .44, ag), (2.70, 2.90, pa('I', (-.420, .760, .200), (-.2, .1, 1), (.6, -.6, 0))), (2.95, 3.20, toma('Escudo'))); EE = esc((-.300, .800, .250), (-.4, .1, 1), e='pecho')
    esc_ = mv(t, EG, (.04, .30, APOYA), (2.80, 3.20, EE), (5.7, 6.1, EG))
    # el vuelo final: sube hacia atrás, baja en picada por el carril y vuelve por arriba
    fly = TV <= t < 5.92; u = lim((t - TV)/(TF - TV)); zz = lambda q: K(q, (TV, 0), (4.72, -.55, 'd'), (HB, D, 'a'), (TF, 3.5, 'd'), (5.90, 0)); yy = lambda q: K(q, (TV, 0), (4.72, 1.45, 'd'), (HB - .04, .10, 'a'), (HB + .06, .10), (TF, 1.35, 'd'), (5.72, .75), (5.90, 0, 'a')); z, y = zz(t), yy(t); vz, vy = (zz(t + .02) - zz(t - .02))/.04, (yy(t + .02) - yy(t - .02))/.04; pic = pulso(t, 4.72, 4.86, 5.24, 5.44); pit = K(t, (TV, 0), (4.72, -18), (4.90, 62), (HB, 40), (5.30, -30), (5.46, 0))
    vol = lim((y - .02)*8) if fly else 0.0; ph = TAU*(t - TV)/.40 + math.pi/2; PVv = dict(D=pie(-.03, .06, -.09, 56, 4, en='cuerpo'), I=pie(.03, .03, -.07, 56, -4, en='cuerpo')); P = PVv if fly and y > .06 else (PG if t > 3 else dict(D=camino(t, (.1, PG['D']), (.4, PI['D']), (4.0, PI['D']), (4.3, PG['D'])), I=camino(t, (.3, PG['I']), (.6, PI['I']), (4.1, PI['I']), (4.4, PG['I']))))
    P = P if t > 5 or t < 4.0 and t < 3.0 or fly else dict(D=camino(t, (3.95, PI['D']), (4.2, PG['D'])), I=camino(t, (4.05, PI['I']), (4.3, PG['I'])))
    man = [campana(t, h - .10, .22) for h in H[:3]]; q = -man[0] + man[1]; LA = lz((.400, 1.110 + .03*so, .110), (.16, 1, .06), (0, 0, 1), 'mundo'); LD = lz((.340 + .05*q, 1.020, .330), (.45*q - .05, .55 - .55*max(man), .8), (0, .5, -1), 'pecho'); LP = lz((.120, .860, .360), (-.09, -.04, 1), (0, 1, 0), 'pecho')
    L = mv(t, LG, (.10, .46, LA), (2.25, 2.50, LD), (3.90, 4.30, lz((.340, .800, .060), (-.1, .25, 1), (0, 1, -.1), 'pecho')), (4.60, 4.84, LP), (5.40, 5.85, LG))
    A = mezcla(ala(.40, alza=16, barre=6, codo=6, muneca=-6), ala(.95, alza=22, barre=2, codo=5, muneca=5), max(bo, dir_, pulso(t, 2.2, 2.4, 4.0, 4.2)))
    if fly: A = bate(ph, 40, 1.0, 10) if t < 4.76 else (ala(.44, alza=-14, barre=32, codo=-18, muneca=-26, fan=.6) if t < 5.22 else bate(ph, 34, 1.0, 14))
    if t >= 5.92: A = mezcla(ala(1, alza=26), _par_g(t, 6.4), sube(t, 5.92, 6.2))
    def fx(e):
        o = {}
        for c in range(3):          # dos águilas por carril: pasan por el rival en H[c]
            for j in range(2):
                t0 = H[c] - .52 + .10*j; u = (t - t0)/1.15
                if 0 <= u <= 1: zq = -2.6 + 8.0*u; yq = .62 + .62*(1 - math.sin(math.pi*lim(u*1.02)))**1.4 + .30*j; xq = CX[c] + (.0 if j == 0 else .30*(-1)**c)*1.0; s = (1.35 - .35*j)*lim(u*8)*lim((1 - u)*5); n = f'FxAguila{2*c + j}'; o[n] = dict(p=(xq, yq, zq), g=(-14*math.cos(math.pi*u), 0, 8*math.sin(u*9)), s=max(.002, s)); fl = 30*math.sin(TAU*2.6*t + j*2 + c); [o.update({n + l: dict(p=e.P[n + l], g=(0, 0, g*fl), s=1.0)}) for l, g in (('D', 1), ('I', -1))]
        if 4.80 < t < 5.26: d = uni(V(0, vy, max(.1, vz))); o['FxCometa'] = dict(p=np.asarray(punta_(e, .98)), g=lleva(Y, -d) @ ry(t*20), s=1.05*lim((t - 4.80)*10)*lim((5.26 - t)*9))
        return o
    return lucha(respira=1.5*pulso(t, .5, .7, .78, .95) + so, raiz=(0, y, z) if fly else (0, 0, 0), girar=(pit if fly else 0, 0, 0), eje=(0, .80, 0), pies=P, cad=(0, 0, 0) if vol > .5 else (0, -.05 + .05*w - .13*max(0, -go) - .10*campana(t, 5.95, .16), 0), cadg=(3 - 3*w + 8*max(0, -go), (-10 + 10*w)*(1 - vol), 0), pecho=(7 - 12*bo - 6*dir_ + 10*max(0, -go) - 3*max(man), 4*(1 - w) + 12*q, 0), cab=(-5 - 6*bo - 3*dir_ + 5*max(man) - (.5*pit if fly and pit > 0 else 0), 6*(1 - w) + 14*q, 0), parp=(.16 + .55*bo*(t < 2.2),)*2, ceno=(28 - 10*bo,)*2, boca=4*bo + 22*max(man) + 26*pulso(t, 4.80, 4.88, 5.25, 5.4), lanza=L, escudo=esc_, manos=dict(D=MANO_D, I=I), cuerno=CU, alas=A, alitas=(10 + 12*so + 14*max(man) + 12*vol, 8 + 6*bo), luz=lim(w*1.2), luzl=1.0 if .6 < t < 5.7 else 0.0, viento=(0, -.8*vy if fly else 0, -.6*vz if fly else -.3*bo), chisme=ch(t, 6.4, 'fiesta' if t < 4.2 else ('agarra' if t < 5.95 else 'fiesta')),
                 fx=junta(fx, *[onda_cuerno(t, s, i) for i, s in enumerate(TOC + [1.72, 1.98])], notas(t, .8, 2.1, lambda e: e._en('cuerno')[1](e.m.cuerno_p), 5, 1.1, (.05, .60, .60), .85), rayo(t, 1.50, (-1.3, 0, -1.2), 1, 1.0, .32, tam=.8), rayo(t, 1.86, (1.4, 0, -1.3), 2, 1.0, .32, tam=.8), *[franja(t, H[c] - .85, H[c] + .02, (CX[c], 0, .10), 0, .96, c) for c in range(3)], franja(t, 4.10, HB, (0, 0, .10), 0, 1.1, 0) if t > 4.05 else {}, *[junta(chispas(t, H[c], (CX[c], .6, D), 6, 6*(c % 2), 2.0, .45, .9), puff(t, H[c], (CX[c], .02, D), 4*c, 4, .7, .4, .5), descarga(t, H[c], (CX[c], .55, D), c, 1.2, .26)) for c in range(3)],
                          puff(t, TV + .03, (0, .02, 0), 0, 9, 1.0, .8), rayo(t, HB, (0, 0, D), 0, 1.2, .42, tam=2.0), rayo(t, HB + .10, (-.8, 0, D + .5), 1, 1.0, .3, tam=1.0), rayo(t, HB + .16, (.85, 0, D + .3), 2, 1.0, .3, tam=1.0), onda(t, HB, (0, 0, D), 2.0, .65, 1.8, 0), onda(t, HB + .06, (0, 0, D), 1.4, .55, 1.0, 1), grieta(t, HB, 6.1, (0, 0, D), 1.1), trozos(t, HB, (0, .1, D), 12, 0, tam=1.0, fuerza=3.2, abre=1.3), puff(t, HB, (0, .02, D), 0, 14, 1.3, 1.0, .7, .2), chispas(t, HB, (0, .5, D), 12, 0, 3.0, .6, 1.2), plumas(t, HB, (0, 1.0, D), 8, 0, 1.15, .9, .5, .9, 1.1), puff(t, 5.92, (0, .02, 0), 0, 6, .7, .45)))

@clip('Rabieta', 5.6, 'Guardia')
def Rabieta(t):
    """Alguien dijo «gallina». Le tiembla un ojo. «¡NO SOY!» «¡UNA!» «¡GALLINA!», tres pisotones cada uno más grande que el otro... y ahí mismo se le escapa el «¡co-co-coó!»."""
    H = GOLPES['Rabieta']; oye = pulso(t, .10, .18, 1.30, 1.40); tic = max(0, math.sin(TAU*4.5*t))*pulso(t, .45, .55, 1.15, 1.25); inf = K(t, (.70, 0), (1.45, 1)); k = [K(t, (h - .34, 0), (h - .12, -1), (h, 1, 'a'), (h + .22, 0)) for h in H[:3]]; at, ad = max(0, -min(k)), max(0, max(k)); fur = pulso(t, 1.2, 1.5, 3.55, 3.75); tr = temb(t, 14)*max(fur, .4*inf*(t < 1.5)); COC = [H[3], H[3] + .17, H[3] + .38]; coc = max(campana(t, c + .05, .10) for c in COC); tapa = pulso(t, 4.52, 4.66, 5.10, 5.35); la = K(t, (4.70, 0), (4.80, -30), (4.92, -30), (5.04, 30), (5.18, 30), (5.30, 0)); S = [H[0] - .16, H[0] + .02, H[1] - .08, H[1] + .08, H[2] - .16, H[2] + .02, H[2] + .18]
    pisa = lambda l, i: dict(su3(PG[l], y=.30*max(0, -k[i]) + .02), talon=-24*max(0, -k[i])) if abs(k[i]) > .02 and k[i] < .3 and t < H[i] else PG[l]; P = dict(D=pisa('D', 0) if t < 2.1 else pisa('D', 2), I=pisa('I', 1))
    alz = lz((.360, 1.060 - .12*ad, .200), (.10, 1, .10), (0, 0, 1), 'mundo'); L = mv(t, LG, (.60, 1.40, alz), (3.45, 3.90, LG)); E_ = mv(t, EG, (.7, 1.4, esc((-.420, .860, .120), (-.8, .2, .5), e='pecho')), (4.42, 4.60, esc((-.040, 1.040, .440), (.04, .20, 1), e='pecho')), (5.05, 5.35, EG))
    return lucha(raiz=(0, 0, 0), respira=.4 + 1.8*inf*(t < 3.6) + .3*tr, pies=P, cad=(0, -.05 + .05*inf*(t < 3.6) + .05*at - .10*ad - .03*tapa, 0), cadg=(3, -10 + 10*fur, 5*max(0, -k[0]) - 5*max(0, -k[1]) + 5*max(0, -k[2])), pecho=(7 - 12*at*fur + 13*ad + .7*tr + 5*tapa, 4*(1 - fur), .5*tr), cab=(-5 - 11*at + 10*ad + tr - 6*oye*(t < .5) - 10*coc + 3*tapa, 6*(1 - fur) + .6*la + 14*math.sin(t*22)*coc*.3, tr*.6 - 6*tic), mira=(la, 0), parp=(.16 - .14*oye + .06*fur, .16 - .14*oye + .55*tic), abre=1 + .10*oye, pup=1 - .5*oye - .35*fur - .35*tapa, ceno=(28*(1 - oye) + 8*fur - 34*tapa - 34*pulso(t, 3.95, 4.05, 4.5, 4.6),)*2, bajo=(.25 + .2*fur, .25 + .4*tic), cejas=((-.004 + .014*oye*(t < .7) + .016*tapa, 8*fur - 8*tapa), (-.004 + .014*oye*(t < .7) + .016*tapa, 8*fur - 8*tapa)), boca=dice(t, *S, d=.17, amp=34)*(t < 3.7) + 30*coc, lengua=fur, lanza=L, escudo=E_, alas=ala(.40 + .55*inf*(t < 3.7) - .2*tapa, alza=16 + 18*at*fur - 10*ad + 1.5*tr, barre=6 + 4*tr, codo=6), alitas=(10 + 26*oye*(t < .7) + 10*tr*fur + 20*coc - 40*tapa, 8 + 16*fur), trz=(dict(D=(.8, .7, 0), I=(-.8, .7, 0)), .55*fur) if fur > .02 else None, colaa=(-20*coc, .1), luz=fur, luzl=1.0 if 1.4 < t < 3.6 else 0.0, chisme=ch(t, 5.6, 'susto' if t < 1.6 else ('agarra' if t < 3.7 else 'risa')),
                 fx=junta(aviso(t, .12, (0, 1.90, .05), .6, 1.0), carga(t, .9, 1.6, lambda e: en_cab(e, (.16*math.sin(t*40), 1.42, .1)), 0, .5), *[marca(t, h - .62, h, (0, 0, .15), (1.15, 1.75, 2.35)[i], i) for i, h in enumerate(H[:3])], *[junta(onda(t, h, (0, 0, .15), (1.25, 1.85, 2.5)[i], .60, 1.2 + .5*i, i % 3), puff(t, h, (0, .02, .15), (5*i) % 10, 5, .9, .6 + .2*i), trozos(t, h, (0, .05, .3), 4, 4*i, tam=.7, fuerza=2.2 + .3*i, abre=1.0, semi=i), rayo(t, h, ((-1)**i*(.9 + .3*i), 0, .9 + .3*i), i, 1.0, .32, tam=1.0), rayo(t, h + .07, ((-1)**(i + 1)*(1.0 + .3*i), 0, -.5), i + 2, .95, .30, tam=.9)) for i, h in enumerate(H[:3])], rayo(t, H[2], (0, 0, D), 1, 1.15, .38, tam=1.6), grieta(t, H[2], 5.3, (0, 0, .2), 1.3), plumas(t, H[0], (0, 1.0, 0), 5, 0, 1.0, .7, .4, .6), plumas(t, COC[0], lambda e: en_cab(e, (0, 1.2, .45)), 6, 6, 1.4, .45, .3, 1.0, .9), notas(t, COC[0], COC[2] + .1, lambda e: en_cab(e, (0, 1.15, .5)), 3, .7, (.1, .3, .45), .7), sudor(t, 4.6, 5.3, 2)))


# ------------------------------------------------------------------------------ hornear
def _uno(m, n):
    a = Brunilda(m); r = Resortes(a); f, T, _ = CLIPS[n]; hornear(m, r, n, T, f); nm, Tr, g, fps = m.clips.pop(); mal = {}
    if os.environ.get('MIDE'):          # a qué mano no le alcanzó el brazo
        r.reinicia()
        for i in range(int(T*15)):
            r.paso(f(i/15), i/15, 1/15); [mal.setdefault(l, []).append((round(i/15, 2), round(a.falta[l], 2))) for l in 'DI' if a.falta[l] > .05]
        if mal: print(n, {l: (len(v), v[0][0], v[-1][0], 'peor', max(v, key=lambda q: q[1])) for l, v in mal.items()}, flush=True)
    return nm, Tr, [g(i/fps) for i in range(int(round(Tr*fps)) + 1)], fps
def animar(m, solo=None, procesos=4):
    """Hornea los clips repartidos entre varios procesos (fork) y los deja en m.clips en su orden."""
    N = [n for n in CLIPS if solo is None or n in solo]; peso = sorted(N, key=lambda n: -CLIPS[n][1]); G = [[] for _ in range(max(1, min(procesos, len(N))))]; W = [0.0]*len(G)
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
