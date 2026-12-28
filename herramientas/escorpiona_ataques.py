"""Los ataques de la Escorpiona sobreprotectora: ocho físicos, ocho mágicos y la rabieta (motor: escorpiona_actor.py; efectos: escorpiona_efectos.py).

Todo sale de lo que es y lo que lleva: las pinzas, el aguijón, las pantuflas, la cola, los siete hijos, la cuna, el móvil, los palillos, el ovillo y la
luna que la hace brillar (los escorpiones de verdad brillan así). GOLPES dice el segundo exacto de cada golpe, en múltiplos de 1/30: de ahí leen la
animación, los muñecos, el sacudón y el sonido.

Encierra una sola vez en los dieciséis (Agarra y pican): con marca antes, aturde un segundo y suelta solo. La canción de cuna duerme un segundo.
"""
from escorpiona_clips import *
import escorpiona_actor, os, pickle, tempfile
D = 1.75          # a qué distancia pelea
F_ = lambda n: n/30
GOLPES = dict(Pinzazos=[F_(12), F_(23), F_(42)], Aguijonazos=[F_(16), F_(29), F_(46)], Agarra_y_pican=[F_(21), F_(30), F_(34), F_(38), F_(42), F_(46), F_(50)], Chancla=[F_(29), F_(42)], Estampida=[F_(30)], Coletazo=[F_(25)], Lanzame_mama=[F_(45)], Por_abajo=[F_(51)],
              Lluvia_de_veneno=[F_(42), F_(47), F_(52)], Cancion_de_cuna=[F_(33)], Brillo_de_luna=[F_(36), F_(54)], Ovillo=[F_(35)], Punto_cruz=[F_(25), F_(33), F_(41), F_(51)], Todos_adentro=[F_(50)], Siete_colas=[F_(24 + 4*i) for i in range(6)], Hasta_tres=[F_(70)], Rabieta=[F_(40), F_(55), F_(72)])
FISICOS = ['Pinzazos', 'Aguijonazos', 'Agarra_y_pican', 'Chancla', 'Estampida', 'Coletazo', 'Lanzame_mama', 'Por_abajo']; MAGICOS = ['Lluvia_de_veneno', 'Cancion_de_cuna', 'Brillo_de_luna', 'Ovillo', 'Punto_cruz', 'Todos_adentro', 'Siete_colas', 'Hasta_tres']
def ng(t, T, animo='reto', **k): return ninos(t, T, animo, **k)
def abaj(t, a, b): return dict(aplasta=1 - .40*pulso(t, a - .10, a - .02, b, b + .12), hunde=.25*pulso(t, a - .10, a - .02, b, b + .12), cab=(26*pulso(t, a - .10, a - .02, b, b + .12), 0, 0), ojos='cierra' if a - .06 < t < b + .06 else 'abre')

# ------------------------------------------------------------------------------ físicos
@clip('Pinzazos', 2.1, 'Guardia')
def Pinzazos(t):
    """Clac, clac... ¡CLAC!"""
    a, b, c = GOLPES['Pinzazos']; B = lambda u: (0, K(u, (.15, 0), (a, .30, 's'), (b, .52), (b + .25, .42), (c, .62, 'a'), (c + .25, .62), (1.95, 0)), 0)
    atr = lambda s: garra((s*.62, .98, .16), (s*.30, .45, .80), (0, .8, -.6), 'cuerpo', codo=(1.3, -.1, -.7)); pega = lambda s: garra((s*.05, .84, 1.06), (-s*.16, -.10, 1), (s*.2, 1, 0), 'cuerpo', codo=(1.1, -.3, -.3)); abre = lambda s: garra((s*.80, 1.06, .36), (s*.42, .34, .80), (0, .8, -.5), 'cuerpo', codo=(1.2, -.1, -.7)); cie = lambda s: garra((s*.10, .84, 1.06), (-s*.45, -.05, .9), (0, 1, 0), 'cuerpo', codo=(1.4, -.1, -.3)); s_ = dict(D=1, I=-1)
    M = dict(D=mv(t, MG['D'], (.08, .28, atr(1)), (a - .10, a, pega(1)), (a + .08, a + .30, abre(1)), (c - .10, c, cie(1)), (c + .30, c + .60, MG['D'])), I=mv(t, MG['I'], (.36, .58, atr(-1)), (b - .10, b, pega(-1)), (b + .08, b + .32, abre(-1)), (c - .10, c, cie(-1)), (c + .30, c + .60, MG['I'])))
    ga = lambda h: K(t, (h - .20, .85), (h - .05, 1.0), (h, .0, 'a'), (h + .14, .0), (h + .30, .8)); tw = K(t, (.08, 0), (.28, 26), (a, -26, 'a'), (.58, -28), (b, 26, 'a'), (b + .32, 0), (c, 0)); alza = pulso(t, b + .12, b + .38, c - .10, c)
    def fx(e):
        o = {}; P = V(0, .84, B(t)[1] + 1.10); u = t - c
        if -.42 < u < .30:          # la pinza de luz
            k = K(t, (c - .42, .1), (c - .20, 1.12, 'r'), (c + .10, 1.12), (c + .30, .6))*lim((.30 - u)*8); an = K(t, (c - .42, 10), (c - .16, 48), (c, 2, 'a')); base = P + V(0, .02, -.35); o['FxClacA'] = dict(p=base, g=(0, an, 0), s=1.25*k); o['FxClacB'] = dict(p=base, g=(0, -an, 0), s=1.25*k)
        return o
    return g_(**anda(t, B, .11, y=.035*alza, abre=1.07), cad=(0, -.055 + .05*alza - .05*campana(t, c, .12), 0), cadg=(2 - 7*alza + 6*campana(t, c, .14), 0, 0), pecho=(9 + 8*campana(t, a, .14) + 8*campana(t, b, .14) - 20*alza + 14*pulso(t, c - .06, c, c + .2, c + .5), tw, 0), cab=(-9 + 14*alza - 10*pulso(t, c - .06, c, c + .2, c + .5), -tw*.75, 0), manos=M, pinza=(ga(a) if t < .85 else ga(c), ga(b) if t < 1.0 else ga(c)), boca=('A', .7) if min(abs(t - a), abs(t - b)) < .10 or alza > .3 or c - .05 < t < c + .22 else ('M', 1), crias=ng(t, 2.1), brinca=1.2,
              cola=rc(t, (0, C_G), (.3, rabo((.30, 1.72, -.18), (-.1, -.2, 1))), (b, rabo((.10, 1.72, -.18), (0, -.2, 1))), (c - .15, rabo((0, 1.84, -.40), (0, .1, 1))), (c, rabo((0, 1.66, .02), (0, -.5, 1)), 'a'), (2.0, C_G)), colaf=.5,
              fx=junta(marca(t, .55, c - .02, (0, 0, D), .75, 0), fx, estrella(t, a, (.04, .86, 1.36), 0, 1.0, .20), estrella(t, b, (-.04, .86, 1.58), 1, 1.0, .20), estrella(t, c, (0, .86, D), 2, 2.0, .30), brillos(t, c, (0, .86, D), 5, 0, .50, .4, .03, 1.1), chispas(t, c, (0, .8, D), 8, 0, 2.6, .5), puff(t, c, (0, .04, D - .3), 0, 6, .9, .5)))

@clip('Aguijonazos', 2.5, 'Guardia')
def Aguijonazos(t):
    """Tres picadas por encima de la cabeza; Siete se agacha en cada una. La última se queda clavada."""
    a, b, c = GOLPES['Aguijonazos']; B = lambda u: (0, K(u, (.2, 0), (a, .42), (c, .58), (2.0, .58), (2.4, 0)), 0); al = lambda x, y, z: V(x, y, z)
    def pica(tip, d): d = uni(V(*d)); g = V(*tip) - d*.285; return rabo(tuple(g), tuple(d), (0, 1, .25), 'mundo', q=.9)
    carga = lambda x: rabo((x, 1.70, -.42), (0, .35, 1), (0, .10, -1), 'cuerpo', q=1.1); P1, P2, P3 = (-.16, .62, D - .06), (.18, .74, D - .04), (0, .02, D - .16)
    co = rc(t, (0, C_G), (.30, carga(.15)), (a - .10, carga(.15)), (a, pica(P1, (-.05, -.72, .70)), 'a'), (a + .07, pica(P1, (-.05, -.72, .70))), (b - .10, carga(-.1), 'd'), (b, pica(P2, (.05, -.66, .75)), 'a'), (b + .07, pica(P2, (.05, -.66, .75))), (b + .30, rabo((0, 1.86, -.50), (0, .5, .8), (0, .1, -1), 'cuerpo', q=1.1), 'd'), (c - .10, rabo((0, 1.86, -.50), (0, .5, .8), (0, .1, -1), 'cuerpo', q=1.1)), (c, pica(P3, (0, -.92, .40)), 'a'), (c + .46, pica(P3, (0, -.92, .40))), (c + .60, rabo((0, 1.75, -.40), (0, .2, 1)), 'd'), (2.35, C_G))
    ag = max(pulso(t, h - .12, h - .02, h + (.46 if h == c else .08), h + (.56 if h == c else .20)) for h in (a, b, c)); tir = pulso(t, c + .14, c + .2, c + .42, c + .46)*math.sin(t*46); ni = ng(t, 2.5); ni[6] = {**ni[6], 'aplasta': 1 - .42*ag, 'ojos': 'cierra' if ag > .3 else 'abre', 'cab': (30*ag, 0, 0), 'pin': ((-20*ag, 80*ag + 30), (-20*ag, 80*ag + 30))}
    return g_(**anda(t, B, .13, y=-.05*ag, abre=1.07), cad=(0, -.055, .05*ag - .03*tir), cadg=(2 + 9*ag, 0, 2*tir), lomo=(-4*ag, 0, 0), pecho=(9 + 42*ag, 8*math.sin(t*4)*0, 0), cab=(-9 - 36*ag, 0, 5*tir), manos=manos_(t, MG, (.1, .35, par((.46, .84, .52), (.12, .30, .92), (.3, .9, -.2), codo=(1.2, -.3, -.5))), (2.05, 2.4, MG)), pinza=(.5, .5), cola=co, colaf=.97 if ag > .05 or t > .25 and t < c + .5 else .5, boca=('A', .6) if ag > .4 and t < c + .1 else ('M', 1), cejas=((-.004, 17 - 24*pulso(t, c + .1, c + .16, c + .42, c + .5)),)*2, crias=ni, nuca=dict(mira=(0, 20), parp=.0),
              fx=junta(marca(t, .12, a, (-.16, 0, D), .38, 0), marca(t, a, b, (.18, 0, D), .38, 1), marca(t, b, c, (0, 0, D - .1), .62, 2), estrella(t, a, P1, 0, .9, .18), estrella(t, b, P2, 1, .9, .18), gotas(t, a, P1, 4, 0, tam=.45), gotas(t, b, P2, 4, 4, tam=.45), estrella(t, c, V(*P3) + V(0, .15, 0), 2, 1.5, .26), charco(t, c + .02, 2.42, P3, .95, 0), gotas(t, c, V(*P3) + V(0, .1, 0), 8, 0, tam=.65, fuerza=2.4, abre=1.2, dura=.7), grieta(t, c, 2.4, P3, .6), sudor(t, c + .12, c + .5),
                       lambda e: {f'FxRaya{i}': dict(p=punta_(e) + V(0, .10*i, -.06*i), g=lleva_a(V(0, -.7, .7)), s=.8) for h in (a, b, c) if h - .10 < t < h for i in range(3)}))

@clip('Agarra_y_pican', 3.0, 'Guardia')
def Agarra_y_pican(t):
    """Te sujeta un segundo y los niños saltan a picarte. Después te suelta sola."""
    a = GOLPES['Agarra_y_pican'][0]; P = GOLPES['Agarra_y_pican'][1:]; su_ = a + 1.0; B = lambda u: (0, K(u, (.35, 0), (a, .62, 'a'), (su_ + .1, .62), (2.55, 0)), 0); alza = pulso(t, a + .05, a + .25, su_ - .10, su_ + .06)
    ab = lambda s: garra((s*.62, .84, .74), (s*.30, .05, .95), (0, 1, 0), 'cuerpo', codo=(1.3, -.1, -.5)); ag = lambda s: garra((s*.19, .60 + .16*alza, 1.02), (-s*.52, 0, .85), (0, 1, 0), 'cuerpo', codo=(1.5, .1, -.3)); s_ = dict(D=1, I=-1); M = {l: mv(t, MG[l], (.10, .40, ab(s_[l])), (a - .12, a, ag(s_[l])) if t < a + .04 else (-1, 0, ag(s_[l])), (su_ - .02, su_ + .14, ab(s_[l])), (2.2, 2.6, MG[l])) for l in 'DI'}
    tem = pulso(t, a + .1, a + .2, su_ - .1, su_); ni = ng(t, 3.0); cen = V(0, .72 + .16*alza, D - .06); quien = [0, 2, 3, 1, 5, 6]
    for j, i in enumerate(quien):
        h = P[j]; an = [-1.0, .9, -.35, .45, 1.9, .0][j]; y = [.10, .16, .34, -.10, .02, .40][j]; q = cen + V(.24*math.sin(an), y, -.20*math.cos(an) + (.02 if j == 5 else 0)); sal = h - .34; vue = su_ + .02 + .05*j; yaw = math.degrees(an); casa = en('mono' if i == 6 else 'cuna', SITIO[i], (0, MIRA[i], 0))
        if sal - .12 < t < sal: ni[i]['aplasta'] = .78
        if sal <= t < vue: k = campana(t, h, .08) + .6*sum(campana(t, h + .22*n, .07) for n in (1, 2, 3)); ni[i] = dict(sube_a(t, sal, h, casa, mu(q + V(0, -.05, 0), (0, yaw + 180*0, 0)), .42), pin=((20, 60), (20, 60)), cola=(-60*k, 0), cab=(10*k, 0, 0), ojos='risa' if t > h else 'abre', boca=.8 if t > h else .5, corre=t*3 if t < h else None, capa=-60 if t < h else -10)
        elif vue <= t < vue + .45: ni[i] = dict(sube_a(t, vue, vue + .45, mu(q + V(0, -.05, 0), (0, yaw, 0)), casa, .50), ojos='risa', boca=.8, pin=((30, 110), (30, 110)), capa=-60)
        elif t < vue + .60 and t > vue: ni[i]['aplasta'] = .80
    def fx(e):
        o = {}
        for j, h in enumerate(P): o.update(estrella(t, h, cen + V(.24*math.sin(1.4*j), .14*(j % 3) - .05, -.20), j % 6, .55, .18))
        return o
    return g_(**anda(t, B, .12, y=-.02*tem, abre=1.07), cad=(0, -.055 + .02*alza, 0), pecho=(9 + 14*pulso(t, a - .12, a, su_, su_ + .3) - 10*pulso(t, .1, .35, a - .12, a), 0, 1.5*math.sin(t*40)*tem), cab=(-9 - 12*pulso(t, a - .12, a, su_, su_ + .3), 0, 3*math.sin(t*9)*tem), manos=M, pinza=(K(t, (.1, .85), (.4, 1.0), (a - .06, 1.0), (a, .34, 'a'), (su_, .34), (su_ + .12, 1.0), (2.6, .85)),)*2, boca=('S', 1) if a < t < su_ + .4 else ('A', .8) if a - .14 < t < a else ('M', 1), parp=(.24, .24) if a < t < su_ else (.14, .14), cola=rc(t, (0, C_G), (.4, rabo((.24, 1.80, -.34), (0, .1, 1))), (a, rabo((.26, 1.72, .06), (-.2, -.55, .9)), 'a'), (su_, rabo((.26, 1.72, .06), (-.2, -.55, .9))), (2.6, C_G)), crias=ni, brinca=.7,
              fx=junta(marca(t, .08, a, (0, 0, D), .80, 0), estrella(t, a, cen, 0, 1.1, .2), fx, puff(t, su_ + .30, (0, .04, D + .2), 0, 6, .7, .4)))

@clip('Chancla', 2.4, 'Guardia')
def Chancla(t):
    """La chancla: ida y vuelta. Pega dos veces."""
    a, b = GOLPES['Chancla']; tira = .73; vuelve = 1.72; LEJOS = 3.1; saca = .30; pone = 2.02; pd = REST['D0']; pie_ = lambda k: paso(pd[0]*1.07 + .05*k, pd[1]*1.07 + .10*k, pd[2], .34*k, -20*k)
    lev = pulso(t, .05, .24, .34, .52) + pulso(t, 1.80, 1.94, 2.04, 2.22); ga = garra((.42, .50, .56), (.0, -.55, .85), (0, .8, .6), 'cuerpo', codo=(1.2, -.1, -.4)); atr = garra((.62, 1.22, -.22), (.35, .75, -.55), (0, .5, .9), 'cuerpo', codo=(1.3, .2, -.6)); lan = garra((.16, .98, .98), (-.15, .05, 1), (0, 1, 0), 'cuerpo', codo=(1.1, -.3, -.3)); coge = garra((.42, 1.10, .74), (.05, .30, .95), (0, 1, -.2), 'cuerpo', codo=(1.2, -.3, -.4))
    M = dict(D=mv(t, MG['D'], (.06, .26, ga), (.34, .60, atr), (tira - .09, tira + .02, lan), (1.05, 1.5, coge), (1.78, 1.96, ga), (2.06, 2.34, MG['D'])), I=mv(t, MG['I'], (.3, .58, garra((-.40, .92, .74), (.1, .15, 1), (0, 1, 0), 'cuerpo', codo=(1.2, -.4, -.3))), (.75, 1.1, MJ['I']), (2.0, 2.3, MG['I'])))
    tw = K(t, (.3, 0), (.60, 34), (tira, -24, 'a'), (1.1, 0), (2.4, 0)); B = lambda u: (0, 0, 0); ps = dict(QG['pies']); ps['D0'] = pie_(lev) if lev > .01 else paso(pd[0]*1.07, pd[1]*1.07, pd[2])
    z = K(t, (tira, .95), (1.22, LEJOS, 'd'), (vuelve, .95, 'a')); x = .55*math.sin(math.pi*lim((t - 1.22)/(vuelve - 1.22)))*(t > 1.22) - .10*math.sin(math.pi*lim((t - tira)/(1.22 - tira)))
    def fx(e):
        o = {}
        if saca <= t < tira or vuelve <= t < pone: o['FxChancla'] = dict(p=garra_(e, 'D') + e.W['PinzaD'] @ V(0, .02, .10), g=e.W['PinzaD'] @ giro(x=-60, y=0), s=1.15 if t < tira else K(t, (vuelve, 1.7), (vuelve + .15, 1.15)))
        elif tira <= t < vuelve: o['FxChancla'] = dict(p=V(x, .84 + .10*math.sin(t*5), z), g=ry(rad(1400*(t - tira))) @ rx(rad(-14)), s=K(t, (tira, 1.15), (tira + .14, 2.9, 'r'), (vuelve - .15, 2.9), (vuelve, 1.7))); [o.__setitem__(f'FxRaya{2*i + 1}', dict(p=V(x, .84, z) + V(.18*(-1)**i, .06*i, 0), g=lleva_a(V(0, 0, 1 if t < 1.22 else -1)), s=1.3)) for i in range(3)]
        return o
    ni = ng(t, 2.4, 'fiesta' if a < t < 1.6 else 'reto')
    return g_(pies=ps, cad=(0, -.055, 0), cadg=(2, 0, 3*lev), pecho=(9 + 14*pulso(t, .05, .24, .34, .5) - 8*pulso(t, .4, .6, tira - .05, tira) + 10*pulso(t, tira - .04, tira + .03, .95, 1.3) + 14*pulso(t, 1.78, 1.94, 2.04, 2.25), tw, 0), cab=(-9 - 6*pulso(t, tira - .04, tira + .03, .95, 1.3), -tw*.8 + 0, 0), mira=KV(t, (0, (0, 0)), (.14, (10, -22)), (.34, (0, 0)), (1.78, (0, 0)), (1.9, (10, -22)), (2.2, (0, 0))), manos=M, pinza=(K(t, (.1, .85), (.24, .8), (saca, .12), (tira - .02, .12), (tira + .04, 1.0), (vuelve - .02, 1.0), (vuelve + .02, .15, 'a'), (pone, .15), (pone + .1, .85)), .15 if .3 < t < 2 else .7), descalza=('D0',) if saca <= t < pone else (), boca=('A', .95) if tira - .05 < t < 1.05 else (('S', 1) if 1.35 < t < 2.0 else ('M', 1)), parp=(.14, .14), cola=rc(t, (0, C_G), (.6, rabo((.05, 1.76, -.34), (0, -.1, 1))), (tira + .06, rabo((.28, 1.70, .05), (-.1, -.5, 1)), 'a'), (2.2, C_G)), crias=ni,
              fx=junta(franja(t, .15, tira + .1, (0, 0, .75), 0, .80, 0), fx, estrella(t, a, (0, .95, D), 0, 1.5, .24), estrella(t, b, (.12, .85, D), 1, 1.5, .24), brillos(t, a, (0, .95, D), 3, 0, .4, .35, .03), brillos(t, b, (0, .85, D), 3, 3, .4, .35, .03), ting(t, vuelve, lambda e: garra_(e, 'D'), 1.0, 5)))

@clip('Estampida', 2.6, 'Guardia')
def Estampida(t):
    """Sale corriendo derecho con las ocho pantuflas."""
    a = GOLPES['Estampida'][0]; B = lambda u: (0, K(u, (.68, -.12), (.74, -.10), (1.24, 2.70, 'l'), (1.42, 2.95, 'd'), (1.55, 2.95), (2.45, 0)) if u > .60 else K(u, (.10, 0), (.55, -.12)), 0); co = pulso(t, .66, .76, 1.22, 1.40); fr = pulso(t, 1.22, 1.30, 1.42, 1.60); pt = pulso(t, .10, .2, .60, .68); h = .075 if .66 < t < 1.36 else .15
    ps = patea(t, B, .075, abre=1.07, alto=.12, talon=34, desde=.675, hasta=1.425) if .675 < t < 1.425 else (patea(t, B, .13, abre=1.07, desde=1.425) if t >= 1.425 else patea(t, B, .13, abre=1.07, hasta=.675))
    if pt > .3 and t < .62:          # patea el piso, como un toro
        for n, f in (('D0', 0), ('I0', .5)): u = (t*3.4 + f) % 1.0; q = ps[n]; ps = dict(ps, **{n: dict(q, z=q['z'] - .14*u, y=.06*math.sin(math.pi*u), talon=20*(1 - u))})
    s = math.sin(TAU*t/.15); b = B(t)
    def huellas(e): return {f'FxHuella{k}': dict(p=V((-1)**k*.36, 0, .15 + .24*k), g=(0, (-1)**k*12, 0), s=1.7*lim((t - tk)*12)*lim((tk + .75 - t)*3)) for k in range(12) for tk in [.76 + .042*k] if tk < t < tk + .75}
    return g_(raiz=(0, -.05*pt + .02*abs(s)*co, b[1]), pies=ps, cad=(0, -.055, 0), cadg=(2 + 6*co - 12*fr, 0, 2.5*s*co), pecho=(9 + 14*pt + 16*co - 34*fr, 4*s*co, 0), cab=(-9 - 10*pt - 16*co + 26*fr, 0, 0), manos=manos_(t, MG, (.12, .50, par((.34, .88, .42), (-.35, .30, .88), (0, 1, -.2), codo=(1.3, -.3, -.5))), (.66, .80, par((.40, .92, .66), (-.10, .30, .95), (0, 1, -.2), codo=(1.2, -.3, -.6))), (1.26, 1.40, ABRE), (1.75, 2.2, MG)), pinza=(.6, .6), boca=('A', 1.0) if .60 < t < 1.36 else ('M', 1), abre=1 + .10*(co + fr), cejas=((-.004 + .03*fr, 17 - 36*fr),)*2, ceno=(13*(1 - fr),)*2, cola=rc(t, (0, C_G), (.55, rabo((.10, 1.70, -.50), (0, .2, 1))), (.85, rabo((0, 1.40, -1.05), (0, .10, 1), (0, .5, -.6)), 'a'), (1.24, rabo((0, 1.40, -1.05), (0, .10, 1), (0, .5, -.6))), (1.42, rabo((0, 1.72, .10), (0, -.7, .8)), 'a'), (1.75, C_G)), viento=(0, 0, -7*co), brinca=1.4, crias=ng(t, 2.6, 'fiesta' if .7 < t < 1.6 else 'reto'), nuca=dict(mira=(0, 0), parp=0),
              fx=junta(franja(t, .08, .74, (0, 0, .35), 0, .95, 0), huellas, patitas(t, B, .10, 0, 6, .75, .72, 1.40), puff(t, 1.30, (0, .04, 3.3), 6, 8, 1.0, .6, .6), estrella(t, a, (0, .7, D + .1), 0, 1.7, .26), chispas(t, a, (0, .6, D), 8, 0, 2.4, .5), {f'FxRaya{i}': dict(p=V(.5*(-1)**i, .35 + .22*i, b[1] - .5 - .1*i), g=(0, 0, 0), s=1.6*co) for i in range(6)} if co > .5 else {}))

@clip('Coletazo', 2.1, 'Guardia')
def Coletazo(t):
    """Gira entera y la cola barre todo alrededor."""
    a = GOLPES['Coletazo'][0]; g0, g1 = .60, 1.06; yaw = K(t, (.10, 0), (.52, 42), (g0, 44), (g1, -360, 's'), (1.4, -360)); gi = pulso(t, g0 - .04, g0 + .06, g1 - .06, g1 + .06); yaw = yaw if t < 1.40 else 0.0; sal = .10*math.sin(math.pi*lim((t - g0)/(g1 - g0)))
    if g0 - .02 < t < g1 + .02: ps = {n: paso(x*.86, z*.86, y, .02 + .05*math.sin(t*30 + i), 16, 'cuerpo') for i, (n, (x, z, y)) in enumerate(REST.items())}
    else: ps = patea(t, lambda u: (0, 0, K(u, (.10, 0), (.52, 42), (g0, 44)) if u < .8 else 0), .12, abre=1.07)
    if t >= g1 + .02: ps = QG['pies']
    baja_ = rabo((.0, .34, -1.72), (0, -.05, -1), (0, 1, 0), 'cuerpo', q=.9); ni = ng(t, 2.1, 'susto' if g0 < t < 1.2 else 'reto', w=1)
    def fx(e):
        o = {}
        if a - .16 < t < a + .26: u = (t - a + .16)/.42; [o.__setitem__(f'FxBarre{i}', dict(p=V(0, .30 + .05*i, 0), g=(0, yaw + 180 - 6*i, 0), s=K(u, (0, 1.6), (.4, 2.05), (1, 2.15))*lim((1 - u)*4))) for i in range(3)]
        return o
    return g_(raiz=(0, sal, 0), girar=(0, yaw, 0), pies=ps, cad=(0, -.055 - .04*pulso(t, .2, .5, g0, g0 + .05), 0), pecho=(9 + 6*gi, K(t, (.1, 0), (.52, 24), (g0 + .1, -20, 'a'), (g1, -10), (1.4, 0)), 0), cab=(-9, K(t, (.1, 0), (.52, -50), (g0 + .1, 0), (g1, 10), (1.4, 0)), 0), manos=manos_(t, MG, (.55, .70, par((.62, .72, .10), (.85, .05, .30), (0, 1, 0), 'pecho', codo=(1.2, 0, -.6))), (1.15, 1.6, MG)), pinza=(.5, .5), boca=('A', .8) if g0 < t < g1 + .1 else ('M', 1), cola=[(q*w, c) for w, L in ((1 - pulso(t, .30, .55, 1.12, 1.6), C_G), (pulso(t, .30, .55, 1.12, 1.6), baja_)) if w > 1e-3 for q, c in [(1.0, L)]], colaf=.90 if .3 < t < 1.2 else .5, crias=ni, cejas=((-.004, 17), (-.004, 17)), nuca=dict(mira=(0, 0), parp=0, abre=1.1),
              fx=junta(marca(t, .08, a, (0, 0, 0), 1.95, 0), fx, estrella(t, a, (0, .55, D), 0, 1.7, .26), brillos(t, a, (0, .55, D), 4, 0, .45, .4, .03), puff(t, g1, (0, .04, 0), 0, 10, .8, .7, .5), chispas(t, a, (0, .5, D), 6, 0, 2.2, .45)))

@clip('Lanzame_mama', 3.3, 'Guardia')
def Lanzame_mama(t):
    """Siete se sube a la cola y se dispara solo. Mamá no puede ni mirar."""
    a = GOLPES['Lanzame_mama'][0]; sale = .98; vue = a + .16; llega = 2.22; CAR = rabo((0, 1.12, -1.18), (0, .82, -.35), (0, .15, -1), 'cuerpo', q=1.0); LAN = rabo((0, 1.78, .12), (0, .10, 1), (0, .3, -1), 'cuerpo'); cola_ = rc(t, (0, C_G), (.36, rabo((.0, 1.52, -.10), (0, -.10, 1))), (.50, rabo((0, 1.52, -.10), (0, -.1, 1))), (.90, CAR, 'd'), (sale - .06, CAR), (sale + .04, LAN, 'a'), (1.5, C_G))
    casa = en('mono', SITIO[6], (0, 8, 0)); sob = en('punta', (0, .10, -.12), (0, 0, 0)); blanco = V(0, .02, D); ni = ninos(t, 3.3, 'fiesta' if t < 1.7 else 'miran', (0, 0))
    if t < .26: ni[6].update(aplasta=1 - .2*pulso(t, .1, .2, .24, .28), cab=(-20, 0, 0))
    elif t < sale: ni[6] = dict(sube_a(t, .26, .50, casa, sob, .22), ojos='risa' if t > .6 else 'abre', boca=.9, pin=((20, 110), (20, 110)), capa=-20)
    elif t < a: u = (t - sale)/(a - sale); p0 = V(0, 1.86, .42); ni[6] = dict(lugar=mu(p0*(1 - u) + blanco*u + V(0, .95*4*u*(1 - u)*.6, 0), (50*u, 0, 0)), giro=(-10 + 0*u, 0, 0), pin=((-10, 165), (-10, 165)), ojos='abre', boca=1.0, capa=-85, tam=1 + .55*math.sin(math.pi*min(1, u*1.1)))
    elif t < vue: ni[6] = dict(lugar=mu(blanco + V(0, .0, 0), (0, 180, 0)), aplasta=K(t, (a, .45), (vue, 1.2)), ojos='cierra', pin=((40, 20), (40, 20)), tam=1.15)
    elif t < llega: u = (t - vue)/(llega - vue); ni[6] = dict(lugar=[(1 - u, mu(blanco, (0, 180, 0))), (u, en('D', (-.05, .03, .02), (0, 60, 0)))], salta=1.15*4*u*(1 - u), giro=(-360*u, 0, 0), ojos='risa', boca=1.0, pin=((30, 100), (30, 100)), capa=-50)
    else: ni[6] = dict(lugar=[(1 - sube(t, 2.78, 3.0), en('D', (-.05, .03, .02), (0, 60, 0))), (sube(t, 2.78, 3.0), casa)], salta=.12*campana(t, 2.89, .11), ojos='risa', boca=.7*(t < 2.8), aplasta=1 - .16*pulso(t, 2.35, 2.45, 2.65, 2.75), pin=((20, 60), (20, 60)), capa=-20)
    tapa = pulso(t, 1.02, 1.16, 1.66, 1.86); no = pulso(t, .34, .5, .92, 1.02); bus = pulso(t, 1.8, 2.0, 2.2, 2.3); mi = pulso(t, 2.22, 2.32, 2.76, 2.9); espia = pulso(t, 1.36, 1.44, 1.66, 1.8)
    coge = par((.15, 1.10, .60), (-.25, .75, .55), (0, .5, -1), codo=(1.2, -.4, -.3)); abr = dict(D=garra((.06, .90, .50), (-.80, .25, .20), (0, .6, .9), codo=(1.2, -.5, -.3)), I=garra((-.13, .96, .52), (.80, .15, .20), (0, .7, .8), codo=(1.2, -.5, -.3))); alc = par((.42, 1.36, .0), (-.25, .85, -.35), (0, .3, 1), codo=(1.2, .1, -.4))
    TA = dict(D=garra((.105, 1.06 - .10*espia, .455), (-.45, .82, -.20), (0, .2, 1), codo=(1.2, -.6, 0)), I=garra((-.105, 1.06, .455), (.45, .82, -.20), (0, .2, 1), codo=(1.2, -.6, 0)))
    return g_(raiz=(0, 0, -.06*campana(t, sale + .05, .2)), cad=(0, -.055 - .03*pulso(t, .6, .9, sale - .05, sale), 0), cadg=(2 - 5*pulso(t, .6, .9, sale - .05, sale) + 6*campana(t, sale + .06, .16), 0, 0), pecho=(9 - 12*no + 4*tapa - 8*bus, 0, 0), cab=(-9 - 16*no + 12*tapa - 14*bus + 14*mi, 0, 10*mi + 3*math.sin(t*30)*tapa), mira=KV(t, (0, (0, 0)), (.3, (0, 24)), (.95, (0, 26)), (1.0, (0, 0)), (1.7, (0, 10)), (2.2, (0, 24)), (2.35, (4, -16)), (2.9, (0, 0))), abre=1 + .18*no + .10*bus, pup=1 - .45*no - .2*bus, parp=(.05 + .95*tapa*(1 - espia), .05 + .95*tapa), ceno=(13*(1 - lim(no + tapa + bus + mi)),)*2, cejas=((.04*lim(no + bus + tapa), 17 - 40*lim(no + tapa + bus + .8*mi)),)*2, feliz=(mi, mi), boca=('A', 1.0) if no > .3 or bus > .3 else (('M', 1) if t < 2.25 else ('S', 1)), manos=manos_(t, MG, (.36, .60, alc), (.98, 1.14, TA), (1.76, 2.05, coge), (2.2, 2.40, abr), (2.82, 3.15, MG)), pinza=(K(t, (.3, .85), (.6, .9), (1.1, .3), (1.7, .3), (2.0, .9), (2.3, .25), (2.8, .25), (3.2, .85)),)*2, cola=cola_, colaf=.95 if .3 < t < 1.3 else .5, crias=ni, quel=1.2, brinca=.8,
              fx=junta(marca(t, .40, a, blanco, .85, 0), aviso(t, .40, (0, 1.95, .2), .6), estrella(t, a, blanco + V(0, .25, 0), 0, 1.7, .28), onda(t, a, blanco, 1.0, .5, 1.0, 0), grieta(t, a, 2.4, blanco, .8), trozos(t, a, blanco + V(0, .1, 0), 10, tam=.8), puff(t, a, blanco + V(0, .04, 0), 0, 8, 1.0, .6), sudor(t, 1.1, 1.8), corazones(t, 2.3, lambda e: garra_(e, 'D') + V(0, .3, 0), 4),
                       lambda e: {f'FxRaya{i}': dict(p=ni[6]['lugar']['p'] + V(.10*math.sin(2*i), .06 + .05*i, -.25), g=lleva_a(V(0, 1.2 - 3.0*(t - sale)/(a - sale), 1)), s=1.0) for i in range(4)} if sale + .03 < t < a - .02 else {}))

@clip('Por_abajo', 3.4, 'Guardia')
def Por_abajo(t):
    """Se mete en la tierra; el corcho asoma como aleta de tiburón... y sale debajo tuyo."""
    a = GOLPES['Por_abajo'][0]; HON = -1.86; Z1 = D; z = K(t, (.70, 0), (.95, .35), (1.42, Z1, 's')) if t < 2.35 else K(t, (2.35, Z1), (3.05, 0)); cava = pulso(t, .16, .24, .50, .60)
    y = K(t, (.30, 0), (.66, HON, 'a'), (a - .14, HON), (a + .16, .52, 'd'), (a + .46, 0, 'a')) if t < a + .46 else K(t, (2.40, 0), (2.62, .22, 'd'), (2.84, 0, 'a'))
    baj = .30 < t < a + .30; ps = {n: paso(x_*K(t, (.3, 1.0), (.6, .55), (a - .1, .5), (a + .1, .9), (a + .3, 1.07)), z_*K(t, (.3, 1.0), (.6, .55), (a - .1, .5), (a + .1, .9), (a + .3, 1.07)), y_, .0 - .05*math.sin(t*22 + i)*0, -30*pulso(t, a - .1, a, a + .2, a + .4), 'cuerpo') for i, (n, (x_, z_, y_)) in enumerate(REST.items())}
    if t >= a + .44 or t < .30:
        ps = patea(t, lambda u: (0, (Z1 if u < 2.40 else K(u, (2.4, Z1), (3.05, 0))) if u > 1 else 0, 0), .13, abre=1.07, desde=0 if t < 1 else a + .44)
        if t < .30: ps = {n: dict(q, z=q['z'] + .05*math.sin(t*50 + i)*cava, y=.05*abs(math.sin(t*50 + i))*cava) for i, (n, q) in enumerate(ps.items())}
    zc = z; ale = pulso(t, .58, .74, a - .26, a - .12); F1 = rabo((0, .02 + .10*ale - .4*(1 - ale), zc - .02), (0, 1, .10), (0, .3, -1), 'mundo'); lib = t < .52 or t > a - .02
    co = [(1 - w, C_G if t < 1.2 else rabo((0, 1.60, .10), (0, -.5, 1))) for w in [sube(t, .38, .66)]] + [(sube(t, .38, .66), F1)] if t < a - .10 else rc(t, (a - .10, rabo((0, 1.60, .0), (0, .6, .6))), (a + .10, rabo((0, 1.80, -.40), (0, .5, .8)), 'd'), (a + .5, rabo((.2, 1.60, .05), (0, -.6, .9))), (2.5, C_G))
    co = [q for q in co if q[0] > 1e-3] if isinstance(co, list) else co; ni = ng(t, 3.4, 'susto' if .2 < t < a else ('fiesta' if t < 2.4 else 'reto'), w=1); r = 0
    def fx(e):
        o = {}
        if .30 < t < 3.2: o['FxHoyo'] = dict(p=V(0, .0, 0), s=1.0*K(t, (.30, .1), (.55, 1.0))*lim((3.0 - t)*3)) if t < a - .02 else dict(p=V(0, 0, Z1), s=1.12*lim((t - a + .02)*20)*lim((3.0 - t)*3))
        if .74 < t < a: q = K(t, (.74, .2), (.9, 1.0), (1.42, 1.0), (a - .02, 1.5, 'a')); o['FxMonton'] = dict(p=V(0, 0, zc), g=(0, 6*math.sin(t*30), 0), s=.92*q)
        for i in range(6):
            zi = .25 + .25*i; ti = .80 + .10*i
            if ti < t < 2.9: o[f'FxSurco{i}'] = dict(p=V(0, 0, zi), s=lim((t - ti)*8)*lim((2.9 - t)*4))
        return o
    M = manos_(t, MG, (.10, .24, par((.30, .52, .62), (-.1, -.75, .6), (0, .6, .8), 'pecho', codo=(1.2, .3, -.3))), (.35, .60, par((.12, 1.30, .22), (-.05, 1, .05), (0, 0, -1), 'pecho', codo=(1, -.2, -.3))), (a - .02, a + .12, par((.42, 1.52, .20), (.15, .95, .15), (0, .2, -1), 'pecho', codo=(1.2, -.2, -.3))), (a + .3, 2.2, MG))
    return g_(raiz=(0, y, z), pies=ps, cad=(0, -.055 - .03*cava, 0), cadg=(2 + 6*cava, 0, 3*math.sin(t*50)*cava), pecho=(9 + 24*cava - 14*pulso(t, a - .1, a, a + .3, a + .5), 0, 0), cab=(-9 - 14*cava, 0, 0), manos=M, pinza=(.3 + .6*(t > a) + .4*cava*math.sin(t*50), .3 + .6*(t > a) - .4*cava*math.sin(t*50)), corcho=1.0 if .45 < t < a else 0.0, boca=('A', 1.0) if a - .1 < t < a + .45 else ('M', 1), cola=co, colaf=.96 if .4 < t < a + .3 else .5, crias=ni, brinca=.3 if t < a + .3 else 1.2,
              fx=junta(fx, puff(t, .30, (0, .04, .2), 0, 7, .9, .6), trozos(t, .24, (0, .1, .5), 6, tam=.6, fuerza=2.4), trozos(t, .42, (0, .1, 0), 6, 6, tam=.6, fuerza=2.6), marca(t, .95, a, (0, 0, Z1), .85, 0), estrella(t, a + .03, (0, .7, Z1 + .2), 0, 2.0, .30), onda(t, a, (0, 0, Z1), 1.2, .5, 1.2, 0), trozos(t, a, (0, .15, Z1), 12, tam=1.0, fuerza=3.4, abre=1.3), puff(t, a, (0, .05, Z1), 7, 7, 1.3, .9, .8), puff(t, a + .46, (0, .04, Z1), 0, 7, .8, .7), lambda e: gotas(t, a + .06, punta_(e), 4, tam=.4)))


# ------------------------------------------------------------------------------ mágicos
LL = [V(0, 0, D), V(1.32, 0, 1.05), V(.88, 0, 2.38)]
@clip('Lluvia_de_veneno', 2.9, 'Guardia')
def Lluvia_de_veneno(t):
    """Apunta al cielo, aprieta y llueve veneno donde están las marcas."""
    H = GOLPES['Lluvia_de_veneno']; c0, c1 = .52, .92; ap = pulso(t, .15, .42, 1.05, 1.35); sq = pulso(t, c0 - .1, c0, c1, c1 + .1)
    def fx(e):
        o = {}
        if c0 < t < c1 + .15: p = punta_(e); d = uni(V(0, 1, .28)); o['FxChorro'] = dict(p=p, g=lleva(Y, d), s=(np.array([1, 1, 1])*1.5*lim((t - c0)*9))*lim((c1 + .15 - t)*7)); [o.__setitem__(f'FxGota{9 + i}', dict(p=p + d*(.4 + 3.2*u), g=(0, 0, 0), s=.9)) for i in range(3) for u in [((t - c0)*2.6 + i/3) % 1.0]]
        for k, h in enumerate(H):
            for j in range(3):          # tres goterones por marca, uno grande
                dx = V(.24*math.sin(2.1*j + k), 0, .24*math.cos(2.1*j + k))*(j > 0); tt = h + .05*j; u = (t - tt + .30)/.30
                if 0 < u < 1: o[f'FxGota{3*k + j}'] = dict(p=LL[k] + dx + V(0, .1 + 3.4*(1 - u), 0), s=(2.0 if j == 0 else 1.1))
        return o
    return g_(cad=(0, -.055 - .03*sq, 0), cadg=(2 - 4*ap, 0, 0), pecho=(9 - 13*ap, 0, 1.2*math.sin(t*50)*sq), cab=(-9 - 12*ap + 14*pulso(t, 1.2, 1.4, 1.9, 2.3), 0, 0), mira=(0, 20*ap), manos=manos_(t, MG, (.14, .42, par((.56, 1.18, .12), (.25, .92, .1), (0, .1, -1), codo=(1.2, -.4, -.4))), (1.15, 1.45, par((.50, 1.02, .52), (.05, -.30, .95), (0, 1, .2), codo=(1.2, .1, -.4))), (2.2, 2.6, MG)), pinza=(.3 + .6*(1 - sq),)*2, boca=('A', .5 + .4*sq) if ap > .4 else ('M', 1), parp=(.14 + .3*sq,)*2, cola=rc(t, (0, C_G), (.42, rabo((0, 1.86, -.44), (0, 1, .25), (0, .2, -1))), (c0, rabo((0, 1.72, -.46), (0, 1, .25), (0, .2, -1)), 'a'), (c1, rabo((0, 1.96 + .02*math.sin(t*50), -.42), (0, 1, .25), (0, .2, -1))), (1.4, rabo((0, 1.8, -.4), (0, .5, 1))), (2.5, C_G)), colaf=.75, crias=ng(t, 2.9, 'susto' if .9 < t < 2.0 else 'miran', mira=(0, -20), w=1), quel=1.0,
              fx=junta(*[marca(t, .50 + .08*k, H[k], LL[k], .56, k) for k in range(3)], fx, *[junta(gotas(t, H[k], LL[k] + V(0, .1, 0), 4, (4*k) % 12, tam=.5, fuerza=2.0), charco(t, H[k], 2.70, LL[k], 1.12, k), estrella(t, H[k], LL[k] + V(0, .25, 0), k, 1.0, .2)) for k in range(3)]))

@clip('Cancion_de_cuna', 3.4, 'Guardia')
def Cancion_de_cuna(t):
    """Canta, y el móvil te duerme un segundo."""
    a = GOLPES['Cancion_de_cuna'][0]; w = pulso(t, .15, .5, 2.5, 2.9); s = math.sin(TAU*t/1.7); c = V(0, 1.96, D)
    def fx(e):
        o = {}; m0 = e.pos['Movil'] + V(0, -.1, 0); u = sube(t, .35, .85)
        if .30 < t < 2.85: o['FxMovilG'] = dict(p=m0*(1 - u) + c*u + V(0, .45*math.sin(math.pi*u) + .03*math.sin(t*4), 0), g=(5*math.sin(t*2), 150*t, 5*math.cos(t*2)), s=(.10 + 1.0*u)*lim((2.85 - t)*5)*lim((t - .3)*9))
        for i in range(6):
            v = (t - .45 - .20*i)/1.15
            if 0 < v < 1: b = en_cab(e, (0, .98, .40)); o[f'FxNota{i}'] = dict(p=b + (V(0, .75, D - .1) - b)*v + V(.30*math.sin(v*7 + i*2), .25*math.sin(math.pi*v), 0), g=(0, 15*math.sin(t*5 + i), 14*math.sin(t*6 + i)), s=1.15*lim(v*6)*lim((1 - v)*4))
        for i in range(3):          # las zetas del que duerme
            v = ((t - a)/1.0 + i/3) % 1.0
            if a < t < a + 1.05: o[f'FxZeta{i}'] = dict(p=V(.20 + .18*v, 1.15 + .45*v, D), g=(0, -20, 14*math.sin(v*TAU)), s=(.7 + .8*v)*lim(v*6)*lim((1 - v)*4)*lim((a + 1.05 - t)*6))
        return o
    ni = ninos(t, 3.4, 'calma'); [ni[i].update(ojos='cierra', cab=(18, 0, 14*s*(-1)**i)) for i in range(6) if .8 + .1*i < t < 2.6]
    return g_(cad=(.04*s*w, -.05 + .02*w, 0), cadg=(2, 0, 4*s*w), pecho=(9 - 7*w, 8*s*w, -4*s*w), cab=(-9 + 6*w, 0, 11*s*w), ceno=(13*(1 - w),)*2, parp=(.14 + .52*w,)*2, cejas=((-.004 + .02*w, 17 - 28*w),)*2, bajo=(.2*(1 - w),)*2, boca=('O', .9 + .35*abs(math.sin(TAU*t*1.2))) if .4 < t < 2.5 else ('M' if t > 2.7 or t < .3 else 'S', 1), manos=dict(D=mv(t, MG['D'], (.12, .5, garra((.42 + .08*s, .98 + .05*s, .50), (.10 + .2*s, .75, .55), (0, .5, -.8), codo=(1.2, -.5, -.3))), (2.5, 2.95, MG['D'])), I=mv(t, MG['I'], (.12, .5, garra((-.42 + .08*s, .98 - .05*s, .50), (-.10 + .2*s, .75, .55), (0, .5, -.8), codo=(1.2, -.5, -.3))), (2.5, 2.95, MG['I']))), pinza=(.25, .25), cola=rc(t, (0, C_G), (.5, rabo((.12*s, 1.76, -.30), (.2*s, -.40, 1))), (2.5, rabo((.12*s, 1.76, -.30), (.2*s, -.40, 1))), (3.0, C_G)), movil=1.5*t, cuna=(0, 9*s*w), crias=ni, luz=-1.0 if .15 < t < 2.9 else 0.0,
              fx=junta(marca(t, .25, a, (0, 0, D), .95, 0), fx, onda(t, a, (0, 0, D), 1.1, .7, .3, 1), brillos(t, a, (0, 1.0, D), 4, 0, .4)))

@clip('Brillo_de_luna', 3.1, 'Guardia')
def Brillo_de_luna(t):
    """Sale la luna, ella se enciende y dispara ocho rayos; después ocho más, por el medio."""
    a, b = GOLPES['Brillo_de_luna']; w = pulso(t, .20, .60, 2.2, 2.6); lu = .52 < t < 2.45; pu = campana(t, a, .10) + campana(t, b, .10)
    def fx(e):
        o = {}; q = K(t, (.10, 0), (.65, 1, 'd'), (2.3, 1), (2.75, 0)); o['FxLunaG'] = dict(p=V(0, 1.0 + 1.55*q, -.95), g=(0, 0, 20*t), s=max(.002, 1.15*lim(q*2.2)*(1 + .10*pu)))
        for i in range(8):
            for h, of in ((a, 0), (b, 22.5)):
                av = h - .50 < t < h; ti = h <= t < h + .30
                if av: q2 = lim((t - h + .50)*6); o[f'FxLinea{i}'] = dict(p=V(0, 0, 0), g=(0, 45*i + of, 0), s=np.array([1.0, 1.0, 1.0])*(q2*(1 + .06*math.sin(t*40))))
                if ti: f = 1 - lim((t - h - .16)/.14); o[f'FxRayo{i}'] = dict(p=V(0, 0, 0), g=(0, 45*i + of, 0), s=np.array([.5 + .5*f, f + .05, .98]))
        return o
    return g_(raiz=(0, .02*w, 0), cad=(0, -.055 + .04*w - .06*pu, 0), cadg=(2 - 3*w, 0, 0), pecho=(9 - 15*w + 12*pu, 0, 0), cab=(-9 - 4*w + 10*pu, 0, 0), mira=(0, 8*w), manos=manos_(t, MG, (.15, .55, par((.60, 1.30, .05), (.40, .90, .0), (0, .1, -1), codo=(1.2, -.4, -.4))), (a - .08, a, par((.78, .92, .28), (.88, -.05, .35), (0, 1, 0), codo=(1.2, 0, -.4))), (a + .14, a + .36, par((.60, 1.30, .05), (.40, .90, .0), (0, .1, -1), codo=(1.2, -.4, -.4))), (b - .08, b, par((.78, .92, .28), (.88, -.05, .35), (0, 1, 0), codo=(1.2, 0, -.4))), (2.2, 2.65, MG)), pinza=(.3 + .7*pu,)*2, boca=('A', .6 + .4*pu) if pu > .1 else ('M', 1), parp=(.05, .05), abre=1 + .08*w, cola=rc(t, (0, C_G), (.55, rabo((0, 1.95, -.42), (0, .9, .4), (0, .2, -1))), (a, rabo((0, 1.86, -.30), (0, .3, 1)), 'a'), (a + .3, rabo((0, 1.95, -.42), (0, .9, .4), (0, .2, -1))), (b, rabo((0, 1.86, -.30), (0, .3, 1)), 'a'), (2.6, C_G)), colaf=.6, luz=1.0 if lu else 0.0, crias=ng(t, 3.1, 'fiesta' if .6 < t < 2.3 else 'reto'), movil=t,
              fx=junta(fx, onda(t, a, (0, 0, 0), 1.0, .4, .5, 1), estrella(t, a, (0, .55, D), 0, 1.5, .24), brillos(t, a, (0, .6, D), 4, 0, .4, .4, .03), estrella(t, b, (0, .55, D), 1, 1.2, .22) if False else {}, chispas(t, a, (0, .3, 0), 10, 0, 4.0, .5), chispas(t, b, (0, .3, 0), 10, 0, 4.0, .5), lambda e: brillos(t, .50, punta_(e), 3, 0, .2, .5, .06)))

@clip('Ovillo', 2.8, 'Guardia')
def Ovillo(t):
    """Se saca la lana del moño, hace un ovillo enorme y te lo tira rodando."""
    a = GOLPES['Ovillo'][0]; tira = .84; v = (D - .42 - .95)/(a - tira); arr = par((.30, 1.50, .28), (-.35, .85, .30), (0, .3, 1), codo=(1.3, .1, -.4)); atr = par((.34, 1.42, -.06), (-.35, .85, -.10), (0, .3, 1), codo=(1.3, .2, -.5)); pega = par((.24, .72, .98), (-.05, -.25, 1), (0, 1, .1), 'cuerpo', codo=(1.2, .0, -.3)); f = math.sin(TAU*5*t)*pulso(t, .15, .25, .55, .65)
    def fx(e):
        o = {}
        if .14 < t < tira: c = (garra_(e, 'D') + garra_(e, 'I'))/2; s = K(t, (.14, .06), (.62, 1.0, 'r')); o['FxOvillo'] = dict(p=c + V(0, .10 + .34*s, .03), g=(700*t, 300*t, 0), s=s)
        elif t < 2.5 and t >= tira:
            u = t - tira; z = .95 + v*u if t < a else D - .42 + 2.6*(1 - math.exp(-2.6*(t - a)))*.78; y = K(t, (tira, 1.15), (tira + .13, .42, 'a'), (tira + .20, .52, 'd'), (tira + .27, .42, 'a')) + .30*campana(t, a + .13, .13); s = 1.08*lim((2.5 - t)*5)*(1 - .25*sube(t, a, 2.3)); o['FxOvillo'] = dict(p=V(0, y*(1 - .25*sube(t, a, 2.3)) + .02, z), g=(rad(1)*0 + 150*(z - .95)/.42*1.0, 0, 0), s=s)
            for i in range(6):
                zi = 1.05 + .46*i
                if zi < z - .2 and t < 2.6: o[f'FxHilo{i}'] = dict(p=V(.05*math.sin(i*2), 0, zi), s=lim((2.6 - t)*4))
        return o
    alz = pulso(t, .60, .72, tira - .06, tira); ni = ng(t, 2.8, 'fiesta' if tira < t < 2.0 else 'miran', mira=(0, 10)); ni[6].update(abaj(t, .15, tira))
    return g_(cad=(0, -.055 + .03*alz, .06*pulso(t, tira - .05, tira + .03, 1.2, 1.5)), cadg=(2 - 5*alz + 6*campana(t, tira + .04, .16), 0, 0), pecho=(9 - 12*pulso(t, .2, .5, tira - .08, tira) - 8*alz + 24*pulso(t, tira - .06, tira + .03, 1.15, 1.5), 0, 5*f), cab=(-9 + 6*pulso(t, .2, .5, tira - .08, tira) - 18*pulso(t, tira - .06, tira + .03, 1.15, 1.5), 0, 6*f), mira=KV(t, (0, (0, 0)), (.25, (0, 20)), (.7, (0, 8)), (.9, (0, 0))), manos=manos_(t, MG, (.06, .22, par((.12, 1.46, .02), (-.5, .3, -.4), (0, 1, .3), codo=(1.3, .3, .1))), (.26, .55, {l: dict(q, p=su(q['p'], (.04*f, .03*f*(1 if l == 'D' else -1), 0))) for l, q in arr.items()}), (.60, .74, atr), (tira - .08, tira + .03, pega), (1.5, 1.95, MG)), pinza=(.5, .5), boca=('A', .9) if tira - .1 < t < 1.2 else ('S' if t < .7 or 1.2 < t < 2.2 else 'M', 1), cola=rc(t, (0, C_G), (.6, rabo((.10, 1.66, -.66), (0, .1, 1))), (tira + .06, rabo((.24, 1.72, .02), (-.1, -.4, 1)), 'a'), (2.2, C_G)), crias=ni, quel=1.4 if t < .8 else .8,
              fx=junta(franja(t, .10, tira + .12, (0, 0, .80), 0, .95, 0), fx, puff(t, tira + .13, (0, .04, 1.30), 0, 5, .7, .4), estrella(t, a, (0, .60, D - .1), 0, 1.8, .28), brillos(t, a, (0, .7, D), 4, 0, .45, .4, .03), chispas(t, a, (0, .5, D), 6, 0, 2.2, .5)))

CZ = [V(.42, 0, .98), V(-.40, 0, 1.32), V(.34, 0, 1.66), V(0, 0, 2.02)]
@clip('Punto_cruz', 3.0, 'Guardia')
def Punto_cruz(t):
    """Dos palillos de luz cosen el piso, puntada por puntada, hacia donde estás."""
    H = GOLPES['Punto_cruz']; w = pulso(t, .12, .45, 2.0, 2.4); k = sum(t > h - .13 for h in H); pin = max(campana(t, h, .10) for h in H)
    def aguja(e, q):
        """La aguja q (0, 1) clava una puntada por medio y espera arriba."""
        yo = [i for i in range(4) if i % 2 == q]; ti = [.28] + [H[i] for i in yo]; s = 1 if q == 0 else -1; des = [en_pza(e, 'Mono', V(.0, 1.38, .02))] + [CZ[i] + V(0, .03, 0) for i in yo]; p = des[0]; alto = lambda i: des[i] + V(s*.10, 1.15, -.10)
        if t < .28: return None
        for i in range(1, len(ti)):
            a0 = ti[i - 1] + (.10 if i > 1 else 0); h = ti[i]
            if t < h: u = lim((t - a0)/(h - .11 - a0)); p = (des[i - 1] if i == 1 else des[i - 1])*(1 - suave(u)) + alto(i)*suave(u) + V(0, .35*math.sin(math.pi*u), 0) if t < h - .11 else alto(i)*(1 - FORMA_a((t - h + .11)/.11)) + des[i]*FORMA_a((t - h + .11)/.11); break
            p = des[i]
        else:
            u = sube(t, ti[-1] + .25, ti[-1] + .8); p = des[-1]*(1 - u) + (des[-1] + V(s*.3, 1.4, 0))*u
        return dict(p=p, g=(-16 + 6*math.sin(t*4), 20*s, -s*24), s=1.05*lim((t - .28)*5)*lim((2.45 - t)*4))
    def fx(e):
        o = {}
        for q in (0, 1):
            A = aguja(e, q)
            if A: o[f'FxAguja{q}'] = A
        for i, h in enumerate(H):
            if h - .02 < t < 2.75: o[f'FxCruz{i}'] = dict(p=CZ[i], g=(0, 20*(-1)**i, 0), s=(1.0 if i < 3 else 1.35)*K(t, (h - .02, .2), (h + .08, 1.18, 'd'), (h + .2, 1.0))*lim((2.75 - t)*4))
        return o
    s1 = [H[0], H[2]]; s2 = [H[1], H[3]]; pd = max(campana(t, h, .12) for h in s1); pi_ = max(campana(t, h, .12) for h in s2); D_ = garra((.44, 1.16 - .30*pd, .50), (-.10, .55 - 1.0*pd, .75), (0, .8, -.4), codo=(1.2, -.2, -.4)); I_ = garra((-.44, 1.16 - .30*pi_, .50), (.10, .55 - 1.0*pi_, .75), (0, .8, -.4), codo=(1.2, -.2, -.4))
    return g_(cad=(0, -.055 - .02*pin, 0), pecho=(9 - 5*w + 7*pin, 10*(pd - pi_), 0), cab=(-9 + 6*w, -6*(pd - pi_), 5*(pd - pi_)), mira=(10*(pd - pi_), -10*w), parp=(.22, .22), manos=dict(D=mv(t, MG['D'], (.12, .42, D_), (2.05, 2.5, MG['D'])), I=mv(t, MG['I'], (.12, .42, I_), (2.05, 2.5, MG['I']))), pinza=(.12, .12), boca=('S', 1) if .3 < t < 2.4 else ('M', 1), quel=1.6*w + .5, cola=rc(t, (0, C_G), (.5, rabo((.0, 1.76, -.34), (0, -.2, 1))), (2.0, rabo((0, 1.76, -.34), (0, -.2, 1))), (2.6, C_G)), crias=ng(t, 3.0, 'miran', mira=(0, -8)),
              fx=junta(*[marca(t, h - .46, h, CZ[i], .52 if i < 3 else .66, i % 3) for i, h in enumerate(H)], fx, *[junta(estrella(t, h, CZ[i] + V(0, .15, 0), i, .9 if i < 3 else 1.6, .22), trozos(t, h, CZ[i] + V(0, .05, 0), 3, 3*i, tam=.5, fuerza=1.9), chispas(t, h, CZ[i] + V(0, .1, 0), 4, 3*i, 1.6, .4, .7)) for i, h in enumerate(H)]))
FORMA_a = lambda u: lim(u)**2.4

@clip('Todos_adentro', 3.0, 'Guardia')
def Todos_adentro(t):
    """¡Todos adentro! Una colcha de luz los cubre, y cuando se abre empuja a todos."""
    a = GOLPES['Todos_adentro'][0]; do = .56; w = pulso(t, .34, .60, a - .12, a); fu = pulso(t, a - .05, a + .02, a + .25, a + .6); cu = par((.34, .92, -.30), (-.60, -.05, -.78), (0, 1, 0), 'cuerpo', codo=(1.4, .2, -.5)); yaw = K(t, (.30, 0), (.58, 24), (a - .16, 24), (a, 0, 'a'))
    def fx(e):
        o = {}
        if do - .10 < t < a + .24: s = K(t, (do - .10, .1), (do + .16, 1.42, 'r'), (a - .22, 1.42), (a - .05, 1.22), (a + .24, 2.35, 'd')); o['FxDomo'] = dict(p=V(0, -.02, -.05), g=(0, 14*t, 0), s=s*(1 + .015*math.sin(t*22)))
        return o
    ni = ninos(t, 3.0, 'susto' if .30 < t < a - .04 else ('fiesta' if t < a + .7 else 'reto'), w=lim((t - .3)*6)); ni[6] = dict(ni[6]); q = pulso(t, .16, .36, a + .02, a + .22); ni[6].update(lugar=en('cuna', (0, .74, -.30), (0, 0, 0)), w=q, salta=.35*(4*q*(1 - q)), ojos='cierra' if .4 < t < a else 'risa')
    return g_(cad=(0, -.055 - .06*w + .06*fu, 0), cadg=(2 + 3*w - 8*fu, 0, 0), pecho=(9 + 8*w - 22*fu, yaw, 0), cab=(-9 + 6*w - 6*fu, yaw*.6, 0), abre=1 + .14*pulso(t, .10, .18, .45, .6), parp=(K(t, (.4, .1), (.62, .75), (a - .1, .75), (a, .05)),)*2, cejas=((.03*pulso(t, .1, .2, a - .1, a) - .004, 17 - 34*pulso(t, .1, .2, a - .1, a)),)*2, ceno=(13*(1 - pulso(t, .1, .2, a - .1, a)),)*2, boca=('A', 1.05) if .10 < t < .50 or a - .04 < t < a + .35 else ('M', 1), manos=manos_(t, MG, (.05, .18, par((.16, .98, .62), (-.35, .80, .30), (0, .3, 1), codo=(1.1, -.5, -.1))), (.32, .56, cu), (a - .08, a + .03, ABRE), (a + .45, a + .85, MG)), pinza=(K(t, (.1, .3), (.5, .1), (a - .06, .1), (a, 1.0)),)*2, colcha=1 + .5*w, cola=rc(t, (0, C_G), (.5, rabo((0, 1.32, .04), (0, -.8, .5), (0, .5, -1))), (a - .12, rabo((0, 1.32, .04), (0, -.8, .5), (0, .5, -1))), (a + .06, rabo((0, 1.94, -.36), (0, .5, .8)), 'd'), (2.6, C_G)), colaf=.7, crias=ni, brinca=.9,
              fx=junta(aviso(t, .10, (0, 1.95, .2), .6), fx, marca(t, .75, a, (0, 0, 0), 2.10, 0), brillos(t, do + .1, (0, 1.1, .8), 5, 0, .8, .5, .05), onda(t, a, (0, 0, 0), 2.2, .55, 1.4, 1), onda(t, a + .06, (0, 0, 0), 1.7, .5, .9, 0), estrella(t, a + .07, (0, .6, D), 0, 1.8, .28), chispas(t, a, (0, .8, 0), 12, 0, 4.2, .6, 1.2), puff(t, a, (0, .04, 0), 0, 12, 1.0, 1.3, .7)))

@clip('Siete_colas', 2.9, 'Guardia')
def Siete_colas(t):
    """Cada hijo dispara una estrella con su colita. Cinco también, dormido y para atrás."""
    H = GOLPES['Siete_colas']; OR = [0, 2, 3, 1, 5, 6]; dis = lambda j: H[j] - .22; ni = ng(t, 2.9, 'reto'); t5 = dis(3) + .06; w = pulso(t, .10, .36, 2.0, 2.4)
    for j, i in enumerate(OR): k = campana(t, dis(j), .13); c = pulso(t, .2, .45, dis(j) - .05, dis(j)); ni[i].update(salta=.05*w + .06*k, cola=(24*c - 70*k, 0), cab=(-4, -MIRA[i]*.8, 0), aplasta=1 - .12*c + .16*k, ojos='risa' if t > dis(j) + .1 else 'abre', boca=.8*(k > .1))
    ni[4].update(cola=(24 - 60*campana(t, t5, .13), 0), aplasta=1 + .2*campana(t, t5, .1), salta=.06*campana(t, t5 + .04, .1))
    def fx(e):
        o = {}
        for j, i in enumerate(OR):
            a0 = dis(j); u = (t - a0)/.22
            if -.30 < t - a0 < 0: q = e.pos[f'C{i}'] + e.W[f'C{i}'] @ V(0, .24, -.02); o[f'FxDardo{i}'] = dict(p=q, g=(0, 0, 400*t), s=.75*lim((t - a0 + .3)*4))
            elif 0 <= u < 1: q = recuerda(e, f'd{i}', t, a0, lambda i=i: e.pos[f'C{i}'] + e.W[f'C{i}'] @ V(0, .24, -.02)); b = V(.10*math.sin(j*2.3), .62 + .10*math.cos(j*1.7), D - .12); p = q + (b - q)*u + V(0, .45*math.sin(math.pi*u), 0); d = b - q + V(0, .45*math.pi*math.cos(math.pi*u), 0); o[f'FxDardo{i}'] = dict(p=p, g=lleva_a(d) @ rz(rad(500*t)), s=1.6)
            o.update(estrella(t, H[j], V(.10*math.sin(j*2.3), .62 + .10*math.cos(j*1.7), D - .12), j, .85, .16))
        u = (t - t5)/.8
        if 0 <= u < 1: q = recuerda(e, 'd4', t, t5, lambda: e.pos['C4'] + V(0, .26, 0)); o['FxDardo4'] = dict(p=q + V(-.5*u, 1.3*u - 1.6*u*u + .1, -1.7*u), g=(0, 0, 500*t), s=.9*lim((1 - u)*5))
        return o
    ap = garra((.34, .98, .80), (-.10, .10, 1), (0, 1, 0), codo=(1.2, -.4, -.3))
    return g_(cad=(0, -.055 - .03*w, 0), pecho=(9 + 8*w, 0, 0), cab=(-9 - 8*w, 0, 0), manos=dict(D=mv(t, MG['D'], (.15, .42, ap), (2.0, 2.45, MG['D'])), I=mv(t, MG['I'], (.15, .42, MJ['I']), (2.0, 2.45, MG['I']))), pinza=(.10, .15), boca=('A', .4 + .5*max(campana(t, dis(j) - .06, .07) for j in range(6))) if .4 < t < 1.6 else ('M' if t < .4 or t > 2.2 else 'S', 1), feliz=(pulso(t, 1.65, 1.75, 2.1, 2.25),)*2, cola=rc(t, (0, C_G), (.4, rabo((.46, 1.50, -.46), (0, -.1, 1), (.3, .3, -1))), (2.0, rabo((.46, 1.50, -.46), (0, -.1, 1), (.3, .3, -1))), (2.5, C_G)), crias=ni, movil=t, luz=-1.0 if .2 < t < 1.7 else 0.0, colcha=1 + .3*w,
              fx=junta(marca(t, .18, H[0] + .3, (0, 0, D), .70, 0), fx))

@clip('Hasta_tres', 3.9, 'Guardia')
def Hasta_tres(t):
    """Voy a contar hasta tres. Uno... dos... ¡tres!"""
    a = GOLPES['Hasta_tres'][0]; N = [.42, .96, 1.50]; k = sum(t >= n for n in N); pt = max(campana(t, n + .04, .16) for n in N); w = pulso(t, .12, .36, 1.90, 2.05); ba = pulso(t, 1.98, a, a + .5, a + .95); dd = garra((.36, 1.16 + .10*pt, .55), (-.05, 1, .10), (0, .1, -1), codo=(1.2, -.5, -.2)); alt = garra((.40, 1.50, .10), (.10, 1, -.1), (0, 0, -1), codo=(1.2, -.2, -.3)); baj = garra((.12, .62, 1.02), (0, -.55, .85), (0, 1, .4), 'cuerpo', codo=(1.2, .1, -.3))
    def fx(e):
        o = {}
        for i, n in enumerate(N):
            u = t - n
            if 0 <= u < .52: o[f'FxNum{i + 1}'] = dict(p=V(0, 2.18 + .06*i, .15), g=(0, 0, 8*math.sin(u*20)*math.exp(-u*7)), s=(.80 + .30*i)*K(u, (0, .2), (.09, 1.25, 'd'), (.18, 1.0), (.40, 1.0), (.52, .002)))
        if 1.86 < t < 3.35: y = K(t, (1.86, 3.4), (a - .16, 3.2), (a, 0, 'a'), (a + .10, .10, 'd'), (a + .20, 0)); o['FxAguijonG'] = dict(p=V(0, max(-.12, y - .10), D), g=(0, -24 + 300*(min(t, a) - a), 0), s=1.25*K(t, (1.86, .1), (2.05, 1.0, 'r'))*lim((3.35 - t)*4))
        return o
    ni = ng(t, 3.9, 'reto'); [ni[i].update(pin=((8, 100*pt), (8, 20 + 20*pt)), boca=.9*pt) for i in (0, 1, 2, 3, 5, 6)]
    if a < t < a + .6: ni = ninos(t, 3.9, 'fiesta')
    return g_(raiz=(0, 0, 0), cad=(0, -.055 + .02*pt - .05*ba, 0), cadg=(2 + 5*ba, 0, 0), pecho=(9 - 4*w + 5*pt*w + 16*ba, -6*w, 0), cab=(-9 + 4*w + 4*pt*w - 12*ba, 6*w, 6*pt*(-1)**k*w), parp=(.30 - .06*k, .30 - .06*k), ceno=(13 + 3*k*w,)*2, cejas=((-.004 + .012*(k == 1)*w, 17), (-.004, 17 + 3*k*w)), boca=('A', .55 + .45*pt) if pt > .15 or 2.0 < t < a + .3 else ('M', 1), manos=dict(D=mv(t, MG['D'], (.12, .36, dd), (1.86, 2.08, alt), (a - .10, a, baj), (a + .5, a + .95, MG['D'])), I=mv(t, MG['I'], (.12, .36, MJ['I']), (2.2, 2.6, MG['I']))), pinza=(K(t, (.3, .1), (1.86, .1), (2.1, .9), (a, .1, 'a'), (a + .8, .85)), .15), luz=1.0 if 1.45 < t < a + .7 else 0.0, cola=rc(t, (0, C_G), (.4, rabo((.24, 1.76, -.20), (-.1, -.2, 1))), (1.85, rabo((.24, 1.76, -.20), (-.1, -.2, 1))), (2.10, rabo((0, 1.96, -.44), (0, .9, .4), (0, .2, -1))), (a, rabo((0, 1.70, .02), (0, -.8, .8)), 'a'), (a + .5, rabo((0, 1.70, .02), (0, -.8, .8))), (3.5, C_G)), colaf=.7, crias=ni, quel=.6,
              fx=junta(marca(t, N[0], a, (0, 0, D), .55, 0) if t < N[1] else marca(t, N[1] - .3, a, (0, 0, D), .75 if t < N[2] else 1.05, 0), fx, estrella(t, a, (0, .45, D), 0, 2.4, .32), onda(t, a, (0, 0, D), 1.7, .65, 1.6, 1), onda(t, a + .09, (0, 0, D), 1.1, .5, 1.0, 0), grieta(t, a, 3.4, (0, 0, D), 1.35), trozos(t, a, (0, .15, D), 12, tam=1.1, fuerza=3.2, abre=1.4), puff(t, a, (0, .05, D), 0, 14, 1.5, 1.1, .9, .3), chispas(t, a, (0, .4, D), 12, 0, 3.4, .7, 1.4), brillos(t, a + .08, (0, 1.0, D), 6, 0, .9, .6, .05, 1.2)))

# ------------------------------------------------------------------------------ la rabieta
@clip('Rabieta', 4.8, 'Guardia')
def Rabieta(t):
    """«¿¡Y SIETE!?» Tres golpes al piso, uno peor que el otro. Estaba en su moño."""
    H = GOLPES['Rabieta']; pan = pulso(t, .10, .26, 2.75, 3.0); re = pulso(t, 3.05, 3.2, 4.3, 4.6); alz = max(pulso(t, h - .30, h - .10, h - .06, h) for h in H); gol = max(pulso(t, h - .04, h, h + .08, h + .20) for h in H); tem = math.sin(t*52)*pan; bus = pulso(t, .28, .4, .98, 1.06)
    arr = lambda s, i: garra((s*(.36 + .06*i), 1.52, .05), (s*.10, 1, -.15), (0, 0, -1), codo=(1.2, -.2, -.4)); ab = lambda s: garra((s*.36, .06, .92), (0, -.80, .60), (0, .6, .8), 'mundo', codo=(1.3, .3, -.3)); s_ = dict(D=1, I=-1); mej = par((.225, .99, .390), (-.45, .72, -.25), (.2, .2, 1), codo=(1.1, -.6, .1))
    M = {l: mv(t, MG[l], (.10, .30, mej[l]), *[q for i, h in enumerate(H) for q in ((h - .32, h - .12, arr(s_[l], i)), (h - .07, h, ab(s_[l])))], (H[2] + .25, 2.95, mej[l]), (3.15, 3.45, garra((.10, 1.46, .16), (-.45, .15, -.60), (0, 1, .4), 'cabeza', codo=(1.3, .3, .1)) if l == 'D' else mej['I']), (4.15, 4.55, MG[l])) for l in 'DI'}
    ni = ninos(t, 4.8, 'susto' if .2 < t < 2.8 else 'miran', (0, 20), w=lim(t*4)); ni[6] = dict(ninos(t, 4.8, 'miran')[6]); sen = pulso(t, 2.72, 2.8, 3.10, 3.2); ni[6].update(cab=(0, 30*math.sin(t*4)*(1 - sen), 14*math.sin(t*3)), aplasta=1 - .10*pulso(t, 3.35, 3.5, 4.1, 4.3) + .05*campana(t, 3.3, .1), pin=((20, 30 + 70*abs(math.sin(t*16))*sen), (20, 30)), giro=(30*sen, 0, 0), ojos='risa' if t > 3.2 else 'abre', boca=.8*sen, salta=.03*gol)
    cuna_ = .5*tem
    def ojos_(e): return {f'FxVapor{2*i + j}': dict(p=en_cab(e, (s*(.27 + .28*u), 1.14 + .10*u, .02)), g=(0, 60*u, 30*u), s=(.35 + .6*u)*lim(u*7)*lim((1 - u)*3)) for i, s in enumerate((1, -1)) for j in range(2) for u in [((t*2.2 + .5*j + .25*i) % 1.0)] if .35 < t < 2.7}
    return g_(cad=(0, -.055 + .06*alz - .07*gol, 0), cadg=(2 - 8*alz + 10*gol, 0, .8*tem), pecho=(9 - 18*alz + 44*gol - 6*re, 28*math.sin(t*9)*bus, 1.2*tem), cab=(-9 + 6*alz - 30*gol - 8*pulso(t, 2.75, 2.95, 3.4, 3.6), 44*math.sin(t*9 - .4)*bus, 2*tem + 6*re*math.sin(t*4)), mira=KV(t, (0, (0, 0)), (2.7, (0, 0)), (2.95, (0, 24)), (3.3, (4, 24)), (4.2, (0, 0))), abre=1 + .20*pan, pup=1 - .55*pan, parp=(.04 + .1*re,)*2, ceno=(16*(1 - re)*(1 - .6*bus),)*2, cejas=((.03*pan*bus + .02*re, 17 + 8*pan*(1 - bus) - 34*re - 34*bus),)*2, feliz=(pulso(t, 3.45, 3.6, 4.25, 4.45),)*2, boca=('A', 1.0 + .15*math.sin(t*30)) if pan > .3 else (('O', 1.1) if t < 3.4 and t > 2.7 else (('S', 1) if re > .2 else ('M', 1))), manos=M, pinza=(K(t, (.1, .8), (.4, .4), (2.8, .4), (3.4, .1), (4.4, .85)),)*2,
              cola=rc(t, (0, C_G), (.25, rabo((0, 1.92, -.44), (0, .5, 1))), *[q for h in H for q in ((h - .10, rabo((0, 1.94, -.50), (0, .6, .8))), (h, rabo((0, 1.60, .02), (0, -.6, 1)), 'a'))], (2.8, rabo((0, 1.84, -.36), (0, 0, 1))), (4.4, C_G)), colaf=.7, quel=1.6*pan, movil=3*t, brinca=1.5, crias=ni, nuca=dict(mira=(24*math.sin(t*12)*pan, 0), parp=0, abre=1 + .15*pan), orejas=((-20*pan, 0), (-20*pan, 0)),
              fx=junta(aviso(t, .12, (0, 1.98, .1), .8, 1.3), ojos_, *[marca(t, h - .40, h, (0, 0, .35), (1.05, 1.55, 2.1)[i], i) for i, h in enumerate(H)], *[junta(onda(t, h, (0, 0, .35), (1.15, 1.7, 2.35)[i], .60, 1.0 + .35*i, 2 if i != 1 else 0), estrella(t, h, (.36, .12, .95), 2*i, 1.0 + .25*i, .22), estrella(t, h, (-.36, .12, .95), 2*i + 1, 1.0 + .25*i, .22), trozos(t, h, (0, .1, .9), 6 + 3*i, tam=.7 + .2*i, fuerza=2.2 + .5*i, semi=i), puff(t, h, (0, .04, .9), 0, 8, .9 + .25*i, .7 + .3*i, .55), grieta(t, h, h + .55 if i < 2 else 4.2, (0, 0, .85), .7 + .35*i)) for i, h in enumerate(H)], sudor(t, 3.1, 3.6), corazones(t, 3.6, lambda e: en_pza(e, 'Mono', SITIO[6]) + V(0, .16, 0), 4)))


# ------------------------------------------------------------------------------ hornear
def _uno(m, n):
    a = Ponzona(m); r = Resortes(a); f, T, _ = CLIPS[n]; hornear(m, r, n, T, f); nm, Tr, g, fps = m.clips.pop(); mal = {}
    if os.environ.get('MIDE'):          # a qué pinza no le alcanzó el brazo
        for i in range(int(T*15)):
            a.resolver(f(i/15), i/15); [mal.setdefault(l, []).append((round(i/15, 2), round(a.falta[l], 2))) for l in 'DI' if a.falta[l] > .06]
        if mal: print(n, {l: (len(v), max(v, key=lambda q: q[1])) for l, v in mal.items()}, flush=True)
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
