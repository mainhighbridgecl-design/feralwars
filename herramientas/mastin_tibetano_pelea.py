"""El Mastín tibetano jugable, peleando: la seguidilla (mazazo, portazo y martillazo), los manotazos cuando no lleva arma, Portazo, Provocar y lo que le pasa cuando le pegan.
Las demás habilidades de Paladín están en mastin_tibetano_paladin.py. Las de cuando era Tanque quedan guardadas aquí (guardadas()).

Los segundos salen del juego (lanzador.gd, golpe_arma.gd): el golpe normal entra a los 0,32 s; Portazo, a los 0,20. De las guardadas: Empujón, Mazazo y Bola de nieve, a los
0,20; Temblor, a los 0,45; Alud cae a los 0,60; Terremoto pega a los 0, 0,5 y 1 s; Avalancha lo lleva seis bloques en menos de medio segundo; y las demás, en el acto.
Pega como lo que es: arranca de los pies, el peso va adelante del golpe y después le cuesta frenarlo. Todos salen de Guardia y vuelven a Guardia.
"""
import os
from mastin_tibetano_clips import *
import mastin_tibetano_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
def copos(t, t0, c, n=8, r=1.0, dura=.70, base=0, sem=5, sube=.5):
    """Nieve que salta: copos que giran y caen."""
    d = {}; az = random.Random(sem)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.45, 1.0), az.uniform(.3, 1.0), az.uniform(0, .08); u = (t - t0 - dl)/dura
        if 0 < u < 1: d[f'Copo{base + i}'] = (np.asarray(c, float) + V(math.sin(g)*v*r*(1 - (1 - u)**2), (sube*y*u*2.6 - 1.7*sube*u*u)*r, math.cos(g)*v*r*(1 - (1 - u)**2)), ry(g + 3*u) @ rz(4*u + i), 1.5*nace(u, .10, .35))
    return d
def nevada(t, t0, c, n=5, r=1.0, dura=.50, base=0, abre=.45): return {k: v for k, v in humo(t, t0, c, n, r, dura, .16, abre, 17 + base, base, 'Nevada').items()}
def rocas(t, t0, c, n=6, r=1.0, dura=.60, base=0, sem=8):
    """Piedras que saltan del suelo."""
    d = {}; az = random.Random(sem)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.35, .95), az.uniform(.55, 1.15), az.uniform(0, .05); u = (t - t0 - dl)/dura
        if 0 < u < 1: d[f'Roca{base + i}'] = (np.asarray(c, float) + V(math.sin(g)*v*r*u, max(.02, (y*2.3*u - 2.3*y*u*u)*r*.9), math.cos(g)*v*r*u), eje_giro(V(math.cos(g), .3, -math.sin(g)), 7*u), 1.25*nace(u, .06, .25)*r)
    return d

# ------------------------------------------------------------------------------ la seguidilla
LADO = dict(c=(1.010, .930, .230), N=(.86, .02, .51), U=(-.06, 1, -.02), polo=(.35, -.20, -1.0))                                                 # la puerta a un costado, para que pase la maza
def _ataque1():
    """El mazazo: de atrás del hombro derecho hacia abajo y adelante, con todo el cuerpo detrás."""
    a = GU(cadera=(-.055, -.150, -.080), giro=(-3, -46, 0), torso=(-7, -20, 7), cabeza=(2, 8, -4), pieD=pie(.060, 0, .260, 0, 6), pieI=pie(-.105, 0, -.250, 0, -48), **escudo((.780, .930, .560), (.46, .05, .89), (.02, 1, -.06)), **espada((-.690, 1.480, -.120), (-.42, .74, -.53), (.6, .4, .7), d=(.20, .60, .60), polo=(1.0, .10, -.5)), grune=(.4, .5))
    b = GU(cadera=(-.010, -.150, .030), giro=(6, -18, 0), torso=(9, -8, 2), cabeza=(3, 4, 0), pieD=pie(.065, 0, .330, 0, 10), pieI=pie(-.105, 0, -.225, 24, -36), **escudo((.860, .950, .460), (.70, .04, .71), (-.02, 1, -.04)), **espada((-.480, 1.430, .390), (-.30, .90, .30), (.3, -.4, .9), d=(.45, .30, .85), polo=(1.0, .05, -.55)), grune=(.8, .9), boca=8)
    g = GU(cadera=(.040, -.205, .100), giro=(10, 16, 0), torso=(16, 16, -4), cabeza=(5, -2, 2), pieD=pie(.065, 0, .370, 0, 12), pieI=pie(-.100, 0, -.215, 46, -30), **escudo(**LADO), **espada((-.170, 1.030, .700), (.10, -.10, .99), (.45, -.89, 0), d=(.45, -.45, .30), polo=(1.0, -.30, -.45)), grune=(1, 1), boca=16)
    h = con(g, cadera=(.050, -.235, .110), giro=(13, 22, 0), torso=(22, 22, -5), **espada((-.040, .860, .660), (.26, -.52, .82), (.45, -.8, -.4), d=(.55, -.45, .30), polo=(1.0, -.30, -.45)), boca=9)
    s = con(h, cadera=(.045, -.215, .095), torso=(20, 22, -5), boca=5, grune=(.5, .6)); r = GU(cadera=(.005, -.150, .015), giro=(6, -8, 0), torso=(12, 4, 0), **escudo((.680, .930, .640), (.50, .03, .87), (-.02, 1, -.04)), **espada((-.420, 1.000, .520), (-.30, .55, .78), (.3, -.5, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)), grune=(.3, .4))
    return claves([(0, G0()), (.155, a), (.250, b), (.325, g), (.395, h), (.500, s), (.660, r), (TG, G0())])
def _ataque2():
    """El portazo corto: mete el hombro y le cierra la puerta en la cara."""
    a = GU(cadera=(-.030, -.160, -.080), giro=(4, -10, 0), torso=(6, 14, 0), cabeza=(4, -2, 0), pieD=pie(.060, 0, .220, 0, 8), pieI=pie(-.105, 0, -.240, 0, -44), **escudo((.750, .930, .450), (.32, .04, .95), (.04, 1, -.05), d=(-.35, -.25, .90)), **espada((-.720, 1.080, -.060), (-.46, .70, -.54), (.6, 0, .7), polo=(1.0, -.1, -.6)), grune=(.5, .6))
    g = GU(cadera=(.030, -.190, .150), giro=(12, -26, 0), torso=(14, -20, 0), cabeza=(2, 4, -3), pieD=pie(.065, 0, .460, 0, 10), pieI=pie(-.105, 0, -.225, 42, -34), **escudo((.300, .960, 1.380), (.04, .10, .99), (.02, 1, -.12), d=(-.10, .02, 1), polo=(1.0, .05, -.4)), **espada((-.760, 1.130, -.180), (-.52, .70, -.49), (.6, 0, .7), polo=(1.0, 0, -.6)), grune=(1, 1), boca=18)
    g2 = con(g, cadera=(.030, -.185, .135), **escudo((.320, .955, 1.320), (.06, .07, .99), (.02, 1, -.09), d=(-.10, .02, 1), polo=(1.0, .05, -.4)), boca=10); r = GU(cadera=(.005, -.150, .040), giro=(7, -24, 0), torso=(11, -8, 0), grune=(.4, .5))
    return claves([(0, G0()), (.170, a), (.320, g), (.430, g2), (.610, r), (TG, G0())])
def _ataque3():
    """El remate: la maza por encima de la cabeza y de lleno contra el suelo."""
    a = GU(raiz=(0, .030, 0), cadera=(-.035, .010, -.060), giro=(-9, -30, 0), torso=(-14, -16, 6), cabeza=(8, 6, -2), pieD=pie(.060, .090, .200, 0, 10, 10), pieI=pie(-.105, .010, -.210, 26, -40), **escudo((.680, 1.000, .660), (.50, .12, .86), (.02, 1, -.14)), **espada((-.560, 1.720, .060), (-.20, .70, -.68), (.2, .7, .7), d=(.15, .80, .50), polo=(1.0, .25, -.35)), grune=(.7, .8), boca=12, gola=.25)
    b = GU(raiz=(0, .050, .050), cadera=(0, -.050, .040), giro=(8, -10, 0), torso=(12, -6, 0), cabeza=(8, 2, 0), pieD=pie(.065, .030, .360, 0, 10, -8), pieI=pie(-.105, 0, -.200, 30, -34), **escudo((.920, .970, .440), (.76, .06, .64), (-.02, 1, -.08), polo=(.35, -.20, -1.0)), **espada((-.360, 1.560, .480), (-.14, .86, .49), (.1, -.5, .85), d=(.25, .35, .90), polo=(1.0, .15, -.5)), grune=(1, 1), boca=20, gola=.3)
    g = GU(raiz=(0, 0, .070), cadera=(.010, -.260, .080), giro=(17, 4, 0), torso=(26, 6, 0), cabeza=(8, 0, 0), pieD=pie(.070, 0, .400, 0, 12), pieI=pie(-.105, 0, -.215, 46, -30), **escudo((1.030, .860, .230), (.88, .02, .47), (-.10, 1, .06), polo=(.35, -.20, -1.0)), **espada((-.200, .830, .780), (.10, -.42, .90), (0, -.9, -.42), d=(.30, -.40, .60), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=24, gola=.35)
    h = con(g, cadera=(.010, -.305, .095), giro=(22, 5, 0), torso=(32, 6, 0), **espada((-.180, .720, .760), (.10, -.62, .78), (0, -.78, -.62), d=(.30, -.45, .55), polo=(1.0, -.25, -.45)), boca=14); s = con(h, cadera=(.010, -.290, .085), torso=(30, 6, 0), boca=6, grune=(.6, .7)); r = GU(cadera=(0, -.170, .030), giro=(9, -8, 0), torso=(16, 0, 0), **escudo((.700, .930, .640), (.52, .03, .85), (-.02, 1, -.02)), **espada((-.400, .980, .560), (-.26, .50, .82), (.1, -.6, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)), grune=(.4, .5))
    return claves([(0, G0()), (.150, a), (.255, b), (.325, g), (.375, h), (.510, s), (.660, r), (TG, G0())])
def suelo_maza(W, pos): return en_hoja(W, pos, .66)*V(1, 0, 1) + V(0, .04, 0)
def fx_ataque3(t, W, pos): c = fijo('a3', t, .350, suelo_maza(W, pos)); return junta(polvo(t, .345, c, 6, .85, .44, base=0, abre=.55), rocas(t, .345, c, 4, .75, .42))
def _manotazo(l):
    """Un manotazo de oso, con la palma entera."""
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; gd = {'mano' + o: puño(o, (-sg*.310, 1.200, .620), (sg*.25, .55, -.80), (sg*.20, .80, .52), 'T', polo=(1.0, -.7, -.2))}; pp = lambda c, d, n, ci=.36, po=(1.0, .1, -.4): {'mano' + l: palma(l, c, d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.025, -.150, -.050), giro=(0, -10 + sg*24, 0), torso=(-3, sg*24, sg*-6), cabeza=(3, 0, 0), **pp((sg*.800, 1.600, .160), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.035, -.215, .110), giro=(10, -10 - sg*16, 0), torso=(15, -sg*24, sg*4), cabeza=(5, 0, 0), pieD=pie(.065, 0, .320, 0, 10), pieI=pie(-.105, 0, -.215, 40, -32), **pp((sg*.020, 1.060, .880), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=16); s = con(g, torso=(16, -sg*28, sg*4), **pp((-sg*.280, .860, .740), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .5), boca=8); return a, g, s
def _manotazos(orden): (a1, g1, s1), (a2, g2, s2) = _manotazo(orden[0]), _manotazo(orden[1]); return claves([(0, GL0()), (.085, a1), (.165, g1), (.230, s1), (.400, a2), (.520, g2), (.585, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ escudo
T_POR = .82
def _portazo():
    """Golpe de escudo: se recoge detrás de la puerta y revienta hacia adelante con el hombro."""
    a = GU(cadera=(-.030, -.210, -.110), giro=(8, -4, 0), torso=(12, 16, 0), cabeza=(6, -6, 0), pieD=pie(.060, 0, .200, 0, 8), pieI=pie(-.110, 0, -.260, 0, -46), **escudo((.740, .910, .400), (.32, .05, .95), (.05, 1, -.06), d=(-.40, -.20, .90)), **espada((-.740, 1.080, -.120), (-.46, .66, -.60), (.6, 0, .7), polo=(1.0, -.1, -.6)), grune=(.8, .9), parpadoD=.42, parpadoI=.42)
    g = GU(raiz=(0, 0, .060), cadera=(.040, -.190, .200), giro=(18, -30, 0), torso=(16, -24, 0), cabeza=(-4, 8, -5), pieD=pie(.065, 0, .560, 0, 8), pieI=pie(-.110, 0, -.260, 50, -30), **escudo((.240, 1.000, 1.500), (.02, .16, .98), (.04, 1, -.18), d=(-.05, .10, 1), polo=(1.0, .10, -.4)), **espada((-.820, 1.230, -.260), (-.56, .68, -.47), (.6, 0, .7), polo=(1.0, .1, -.6)), grune=(1, 1), boca=30, gola=.4, orejaD=(-10, -30, 0), orejaI=(-10, -30, 0))
    g2 = con(g, cadera=(.040, -.185, .190), boca=16, gola=.2); r = GU(cadera=(.005, -.150, .040), giro=(7, -26, 0), torso=(11, -8, 0), grune=(.5, .6)); return claves([(0, G0()), (.105, a), (.205, g), (.360, g2), (.590, r), (T_POR, G0())])
T_PRO = 1.50
def _provocar():
    """¡TOC, TOC, TOC! Golpea el suelo con la puerta como quien llama, y se asoma por el costado a ladrar: ven a mí."""
    P = lambda y, k=0.0: escudo((.770, .800 + y, .640), (.26, .02 + k, .97), (.02, 1, -.02), d=(-.30, -.45, .80)); base = dict(cadera=(0, -.110, -.020), giro=(3, -8, 0), torso=(5, 0, 0), pieD=pie(.110, 0, .180, 0, 20), pieI=pie(-.120, 0, -.130, 0, -30), grune=(.4, .5), cabeza=(4, 0, 0)); ma = espada((-.720, 1.230, .180), (-.42, .90, -.10), (.6, 0, .8), polo=(1.0, -.1, -.5)); a = GU(**base, **P(.200), **ma); k = GU(**{**base, 'cadera': (0, -.150, -.010), 'torso': (9, 0, 0)}, **P(-.030), **ma)
    z = GU(**{**base, 'cadera': (-.040, -.090, .060), 'torso': (14, -4, 5), 'grune': (1, 1), 'cabeza': (-6, -6, 6)}, **P(-.030), **espada((-.660, 1.330, .420), (-.30, .84, .45), (.6, 0, .8), polo=(1.0, -.1, -.5)), asoma=(.050, .010), boca=28, gola=.60, cenoD=16, cenoI=16, parpadoD=.30, parpadoI=.30, lengua=(.15, 0), orejaD=(-8, -22, 0), orejaI=(-8, -22, 0))
    def suma(p, t):
        for c in (.120, .300, .480): p['toca'][0] += 30*campana(t, c + .02, .07)
        q = tramo(t, .66, 1.18, .06, .12); mas(p, cabeza=(1.4*q*math.sin(TAU*t*14), 0, 1.0*q*math.sin(TAU*t*11)), boca=8*q*math.sin(TAU*t*3.8), cola=(0, 10*math.sin(TAU*t*2)*q, 0))
    return claves([(0, G0()), (.060, a), (.120, k), (.210, a), (.300, k), (.390, a), (.480, k), (.560, k), (.70, z), (1.16, z), (T_PRO, G0())], suma=suma)
def fx_provocar(t, W, pos): return junta(*[polvo(t, t0 - .005, V(.74, .05, .66), 2, .8, .34, base=2*i, abre=.5) for i, t0 in enumerate((.120, .300, .480))], *[{f'Destello{i}': (V(.62 + .16*i, .30 + .10*i, .78), rz(.6*i), 1.3*nace((t - t0)/.20, .15, .5))} for i, t0 in enumerate((.120, .300, .480)) if 0 < (t - t0)/.20 < 1])
T_EMP = .86
def _empujon():
    """Con las dos manos: la puerta de frente, como quien mueve un ropero."""
    a = GU(cadera=(0, -.240, -.100), giro=(12, -4, 0), torso=(14, 4, 0), cabeza=(4, 0, 0), pieD=pie(.110, 0, .200, 0, 14), pieI=pie(-.120, 0, -.260, 0, -40), **escudo((.140, .880, 1.030), (0, .05, 1), (0, 1, -.05), d=(-.55, -.15, .80)), **espada((-.560, 1.060, .260), (-.72, .66, -.20), (.3, 0, 1), d=(.55, .05, .80), polo=(1.0, -.4, -.4)), grune=(.8, .9))
    g = GU(raiz=(0, 0, .050), cadera=(0, -.200, .180), giro=(20, -6, 0), torso=(14, 2, 0), cabeza=(-8, 0, 0), pieD=pie(.115, 0, .520, 0, 12), pieI=pie(-.120, 0, -.280, 52, -30), **escudo((.120, .980, 1.540), (0, .12, .99), (0, 1, -.14), d=(-.10, .05, 1), polo=(1.0, 0, -.4)), **espada((-.440, 1.160, 1.060), (-.80, .58, .10), (.2, 0, 1), d=(.30, .05, .95), polo=(1.0, -.3, -.4)), grune=(1, 1), boca=24, gola=.35)
    g2 = con(g, cadera=(0, -.190, .200), boca=10); r = GU(cadera=(0, -.150, .040), giro=(8, -20, 0), torso=(11, -4, 0), grune=(.4, .5)); return claves([(0, G0()), (.105, a), (.205, g), (.420, g2), (.630, r), (T_EMP, G0())])
def fx_empujon(t, W, pos): return junta(polvo(t, .200, V(.20, .05, 1.05), 4, 1.0, .50, base=0, abre=.55), polvo(t, .230, V(-.30, .05, .80), 4, .9, .50, base=4, abre=.55))
T_COR_ = 1.20
def _coraza():
    """Se hace piedra: un pisotón, se encoge detrás de la puerta y cierra los ojos como quien espera el golpe."""
    a = GU(cadera=(-.060, -.060, -.010), giro=(-2, -14, -3), torso=(-6, 0, -6), cabeza=(-4, 0, 0), pieD=pie(.120, .210, .180, 0, 18, -10), pieI=pie(-.120, 0, -.120, 0, -34), **espada((-.660, 1.320, .200), (-.40, .90, -.10), (.6, 0, .8), polo=(1.0, 0, -.5)), grune=(.7, .7)); g = GU(cadera=(0, -.300, .000), giro=(12, -10, 0), torso=(17, -2, 0), cabeza=(14, 0, 0), pieD=pie(.120, 0, .200, 0, 18), pieI=pie(-.130, 0, -.170, 6, -36), **escudo((.180, .800, 1.060), (.06, .03, 1), (.02, 1, -.03), d=(-.50, -.20, .80)), **espada((-.520, .960, .420), (-.30, .92, .24), (.5, 0, .8), d=(.6, 0, .8), polo=(1.0, -.4, -.4)), parpadoD=.80, parpadoI=.80, cenoD=17, cenoI=17, grune=(1, 1), gola=.55, orejaD=(12, 0, 0), orejaI=(12, 0, 0))
    def suma(p, t): k = tramo(t, .16, .90, .05, .20); mas(p, cadera=(.004*k*math.sin(TAU*t*21), 0, 0), gola=.05*k*math.sin(TAU*t*9))
    return claves([(0, G0()), (.075, a), (.165, g), (.86, con(g, cadera=(0, -.285, 0))), (T_COR_, G0())], suma=suma)
def fx_coraza(t, W, pos): return junta(polvo(t, .150, V(.30, .05, .25), 5, .8, .45, base=0, abre=.5), rocas(t, .150, V(.10, .04, .25), 6, .9, .55))
T_BAS = 1.90
B_PTA = dict(c=(-.060, .764, 1.180), N=(.02, .02, 1), U=(0, 1, -.02))
def _bastion():
    """Su definitiva: levanta la puerta, la clava en el suelo y se agacha detrás. Donde la planta, hay casa. Al final se asoma por la mirilla."""
    a = GU(raiz=(0, .040, 0), cadera=(0, .010, -.030), giro=(-6, -6, 0), torso=(-14, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.110, .060, .120, 0, 20, 14), pieI=pie(-.120, 0, -.130, 20, -30), **escudo((.640, 1.420, .860), (.10, .10, 1), (0, 1, -.10), d=(-.20, .70, .60), polo=(1.0, .1, -.5)), **espada((-.720, 1.320, .180), (-.46, .88, .06), (.6, 0, .8), polo=(1.0, 0, -.5)), grune=(1, 1), boca=18, gola=.4)
    g = GU(cadera=(0, -.340, .000), giro=(16, 0, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.130, 0, .190, 0, 24), pieI=pie(-.140, 0, -.120, 6, -34), **escudo(**B_PTA, d=(-.45, -.25, .85)), pta=plantada(**B_PTA), **espada((-.620, 1.000, .420), (-.34, .92, .20), (.6, 0, .8), polo=(1.0, -.2, -.5)), grune=(1, 1), boca=26, gola=.55, cenoD=16, cenoI=16)
    m_ = con(g, cadera=(.070, -.530, -.120), giro=(17, 0, 0), torso=(20, 0, 0), cabeza=(5, 0, 0), pieD=pie(.190, 0, .120, 0, 26), pieI=pie(-.080, 0, .040, 0, -30), boca=0, grune=(0, 0), gola=.1, cenoD=-4, cenoI=-4, cejaD=.10, cejaI=.10, parpadoD=.02, parpadoI=.02); m2 = con(m_, mirada=(-9, 0), cabeza=(2, -6, 0)); m3 = con(m_, mirada=(9, 0), cabeza=(2, 6, 0)); r = GU(cadera=(0, -.150, 0), giro=(5, -16, 0), torso=(9, 0, 0), **escudo((.560, .860, .900), (.24, .03, .97), (.03, 1, -.04)))
    return claves([(0, G0()), (.090, a), (.185, g), (.60, con(g, cadera=(0, -.325, 0), boca=6, gola=.2)), (.80, m_), (.98, m2), (1.14, m2), (1.30, m3), (1.44, m3), (1.58, con(m_, pta=(0, *plantada(**B_PTA)[1:]))), (1.70, r), (T_BAS, G0())])
def fx_bastion(t, W, pos): return junta(polvo(t, .175, V(.10, .05, .85), 8, 1.25, .60, base=0, abre=.70), rocas(t, .175, V(.05, .04, .90), 6, 1.2, .60), nevada(t, .19, V(-.10, .06, .70), 6, 1.0, .55))

# ------------------------------------------------------------------------------ maza
T_MAZ = 1.00
def _mazazo():
    """La maza baja derecho desde lo más alto y le queda la vibración en el brazo."""
    a = GU(raiz=(0, .030, 0), cadera=(-.030, .000, -.080), giro=(-10, -28, 0), torso=(-16, -18, 6), cabeza=(8, 6, 0), pieD=pie(.060, .080, .160, 0, 10, 10), pieI=pie(-.110, .010, -.220, 26, -40), **escudo((.700, 1.000, .640), (.52, .12, .85), (.02, 1, -.14)), **espada((-.580, 1.760, .000), (-.18, .56, -.81), (.2, .8, .56), d=(.15, .85, .40), polo=(1.0, .25, -.35)), grune=(.9, .9), boca=16, gola=.4)
    b = GU(raiz=(0, .050, .060), cadera=(0, -.060, .050), giro=(8, -8, 0), torso=(14, -4, 0), cabeza=(8, 0, 0), pieD=pie(.065, .030, .380, 0, 10, -8), pieI=pie(-.110, 0, -.200, 30, -34), **escudo((.940, .960, .420), (.80, .05, .60), (-.04, 1, -.06), polo=(.35, -.20, -1.0)), **espada((-.330, 1.570, .520), (-.10, .78, .62), (.1, -.6, .8), d=(.25, .35, .90), polo=(1.0, .15, -.5)), grune=(1, 1), boca=26, gola=.5)
    g = GU(raiz=(0, 0, .080), cadera=(.010, -.350, .090), giro=(24, 3, 0), torso=(33, 5, 0), cabeza=(6, 0, 0), pieD=pie(.075, 0, .430, 0, 12), pieI=pie(-.110, 0, -.215, 50, -30), **escudo((1.050, .840, .200), (.90, .02, .43), (-.12, 1, .10), polo=(.35, -.20, -1.0)), **espada((-.180, .720, .800), (.08, -.60, .80), (0, -.8, -.6), d=(.30, -.42, .55), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=26, gola=.5)
    def suma(p, t): k = campana(t, .30, .16); mas(p, manoI=(.006*k*math.sin(TAU*t*31), .012*k*math.sin(TAU*t*28), *[0]*15), cabeza=(0, 1.8*k*math.sin(TAU*t*22), 0))
    g2 = con(g, cadera=(.010, -.335, .080), torso=(31, 5, 0), boca=8, gola=.2); r = GU(cadera=(0, -.180, .020), giro=(9, -8, 0), torso=(16, 0, 0), **escudo((.700, .930, .640), (.52, .03, .85), (-.02, 1, -.02)), **espada((-.410, .980, .540), (-.28, .52, .81), (.1, -.6, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)), grune=(.4, .5)); return claves([(0, G0()), (.095, a), (.150, b), (.205, g), (.44, g2), (.70, r), (T_MAZ, G0())], suma=suma)
def fx_mazazo(t, W, pos): c = fijo('maz', t, .215, suelo_maza(W, pos)); return junta(polvo(t, .205, c, 8, 1.05, .55, base=0, abre=.65), rocas(t, .205, c, 6, 1.0, .55))
T_TEM = 1.15
def _temblor():
    """Salta con las cuatro patas (bueno, con las dos) y cae con la maza por delante."""
    a = GU(cadera=(0, -.290, -.050), giro=(20, -6, 0), torso=(20, -4, 0), cabeza=(-8, 0, 0), **escudo((.900, .840, .360), (.76, .02, .65), (-.04, 1, .02), polo=(.35, -.20, -1.0)), **espada((-.780, .940, .020), (-.52, .22, -.82), (0, 1, .2), d=(0, -.7, .5), polo=(1.0, -.1, -.6)), grune=(.6, .7)); b = AIRE(raiz=(0, .300, .020), cadera=(0, .020, 0), giro=(-12, -8, 0), torso=(-18, -8, 0), cabeza=(12, 4, 0), pieD=pie(.080, .210, .150, 0, 14, 26, 0, 1), pieI=pie(-.090, .160, -.180, 0, -16, 56, 0, 1), **espada((-.560, 1.740, .000), (-.14, .62, -.77), (.2, .8, .6), d=(.15, .85, .40), polo=(1.0, .25, -.35)), grune=(1, 1), boca=24, gola=.5, cenoD=12, cenoI=12, parpadoD=.2, parpadoI=.2, pupila=.6)
    c = con(b, raiz=(0, .160, .030), giro=(4, -4, 0), torso=(8, -2, 0), **espada((-.320, 1.540, .520), (-.10, .74, .66), (.1, -.6, .8), d=(.25, .35, .90), polo=(1.0, .15, -.5))); g = GU(cadera=(.010, -.390, .050), giro=(26, 2, 0), torso=(33, 4, 0), cabeza=(4, 0, 0), pieD=pie(.150, 0, .300, 0, 28), pieI=pie(-.150, 0, -.120, 24, -34), **escudo((1.050, .830, .210), (.90, .02, .43), (-.14, 1, .10), polo=(.35, -.20, -1.0)), **espada((-.170, .700, .770), (.08, -.60, .80), (0, -.8, -.6), d=(.30, -.42, .55), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=26, gola=.5, orejaD=(24, 0, 0), orejaI=(24, 0, 0))
    g2 = con(g, cadera=(.010, -.365, .040), torso=(31, 4, 0), boca=8, gola=.2, orejaD=(0, 0, 0), orejaI=(0, 0, 0)); r = GU(cadera=(0, -.180, .020), giro=(9, -8, 0), torso=(16, 0, 0), **escudo((.700, .930, .640), (.52, .03, .85), (-.02, 1, -.02)), **espada((-.410, .980, .540), (-.28, .52, .81), (.1, -.6, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)), grune=(.4, .5)); return claves([(0, G0()), (.090, a), (.240, b), (.340, b), (.400, c), (.450, g), (.68, g2), (.90, r), (T_TEM, G0())])
def fx_temblor(t, W, pos): return junta(polvo(t, .445, V(0, .05, .45), 8, 1.35, .60, base=0, abre=.85), rocas(t, .445, V(0, .04, .45), 6, 1.35, .62))
T_SIS = 1.00
def _sismico():
    """Un golpe rápido al suelo, de abajo hacia adelante: la grieta sale corriendo desde la maza."""
    a = GU(cadera=(-.020, -.200, -.040), giro=(4, -30, 0), torso=(8, -14, 0), cabeza=(2, 6, 0), **escudo((.700, .950, .420), (.66, .04, .75), (-.02, 1, -.04)), **espada((-.600, 1.420, .200), (-.30, .92, -.20), (.2, .3, .9), d=(.25, .45, .85), polo=(1.0, .1, -.5)), grune=(.9, .9), boca=12); g = GU(raiz=(0, 0, .060), cadera=(.020, -.380, .140), giro=(20, 14, 0), torso=(30, 14, 0), cabeza=(2, -6, 0), pieD=pie(.075, 0, .480, 0, 10), pieI=pie(-.110, 0, -.250, 54, -28), **escudo((1.060, .830, .260), (.90, .02, .43), (-.12, 1, .10), polo=(.35, -.20, -1.0)), **espada((-.110, .700, .900), (.02, -.56, .83), (0, -.83, -.56), d=(.25, -.40, .70), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=26, gola=.4)
    s = con(g, cadera=(.020, -.370, .165), **espada((-.100, .690, .960), (.02, -.55, .84), (0, -.84, -.55), d=(.25, -.40, .70), polo=(1.0, -.25, -.45)), boca=14); r = GU(cadera=(0, -.180, .030), giro=(9, -8, 0), torso=(16, 0, 0), **escudo((.700, .930, .640), (.52, .03, .85), (-.02, 1, -.02)), **espada((-.410, .980, .540), (-.28, .52, .81), (.1, -.6, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)), grune=(.4, .5)); return claves([(0, G0()), (.055, a), (.125, g), (.30, s), (.46, s), (.72, r), (T_SIS, G0())])
def fx_sismico(t, W, pos):
    c = fijo('sis', t, .135, suelo_maza(W, pos)); d = junta(polvo(t, .125, c, 5, .9, .45, base=0, abre=.5)); [d.update(rocas(t, .130 + .045*i, c + V(0, 0, .42*i), 2, .85 + .1*i, .50, base=2*i, sem=8 + i)) for i in range(3)]; return d
T_TER = 1.75
def _terremoto():
    """Tres pisotones: uno con cada pata y el último con las dos. La montaña baila."""
    LA = {**escudo((1.010, .930, .200), (.88, .03, .47), (-.10, 1, .06), polo=(.35, -.20, -1.0)), **espada((-.780, 1.080, .180), (-.50, .86, -.05), (.6, 0, .8), polo=(1.0, -.1, -.5))}; z = lambda l, y: GU(cadera=((.075 if l == 'I' else -.075), -.050, 0), giro=(0, 0, (5 if l == 'I' else -5)), torso=(-2, 0, (-9 if l == 'I' else 9)), cabeza=(-4, 0, 0), pieD=pie(.150, y if l == 'D' else 0, .100, 0, 28, -12 if l == 'D' else 0), pieI=pie(-.150, y if l == 'I' else 0, .040, 0, -30, -12 if l == 'I' else 0), **LA, grune=(.8, .8), gola=.3)
    p_ = lambda l: con(z(l, 0), cadera=((.02 if l == 'I' else -.02), -.235, .010), giro=(8, 0, 0), torso=(12, 0, 0), boca=22, grune=(1, 1), gola=.5, orejaD=(20, 0, 0), orejaI=(20, 0, 0)); s = AIRE(raiz=(0, .220, 0), cadera=(0, .010, 0), giro=(-4, 0, 0), torso=(-8, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.150, .140, .080, 0, 28, 10, 0, 1), pieI=pie(-.150, .140, .040, 0, -30, 10, 0, 1), **LA, grune=(1, 1), boca=20, gola=.5, cenoD=10, cenoI=10, parpadoD=.2, parpadoI=.2); f = con(p_('I'), cadera=(0, -.360, .020), giro=(16, 0, 0), torso=(20, 0, 0), boca=30, gola=.6)
    return claves([(0, G0()), (.035, z('I', .10)), (.080, p_('I')), (.24, con(p_('I'), cadera=(0, -.15, 0), torso=(4, 0, 0))), (.42, z('D', .26)), (.54, p_('D')), (.70, con(p_('D'), cadera=(0, -.22, 0))), (.88, s), (.96, s), (1.05, f), (1.28, con(f, cadera=(0, -.320, .01), boca=6, gola=.2)), (T_TER, G0())])
def fx_terremoto(t, W, pos): return junta(polvo(t, .075, V(-.42, .05, .10), 3, .9, .45, base=0, abre=.5), polvo(t, .535, V(.42, .05, .16), 3, .9, .45, base=3, abre=.5), rocas(t, .075, V(-.40, .04, .12), 2, 1.0, .45, base=0), rocas(t, .535, V(.40, .04, .16), 2, 1.0, .45, base=2, sem=9), rocas(t, 1.045, V(0, .04, .20), 2, 1.5, .55, base=4, sem=12), nevada(t, 1.045, V(0, .05, .10), 8, 1.5, .60, abre=.85))
T_AVA = 1.00
def _avalancha():
    """Se esconde entero detrás de la puerta y arranca: lo que haya adelante, se lo lleva. El juego lo corre seis bloques."""
    E_P = escudo((.060, .900, 1.280), (0, .08, 1), (0, 1, -.08), d=(-.50, -.15, .85)); M_A = espada((-.740, .980, -.200), (-.50, .30, -.81), (0, 1, .3), d=(-.1, -.7, .5), polo=(1.0, 0, -.6)); a = GU(cadera=(0, -.280, -.080), giro=(24, -6, 0), torso=(18, 0, 0), cabeza=(0, 0, 0), pieD=pie(.080, 0, .220, 0, 10), pieI=pie(-.100, 0, -.300, 34, -34), **E_P, **M_A, grune=(1, 1), boca=12, tela=(.45, 50)); c1 = GU(cadera=(0, -.220, .060), giro=(25, -4, 0), torso=(9, 0, 0), cabeza=(6, 0, 0), pieD=pie(.080, .060, .440, 0, 10, -14), pieI=pie(-.100, .130, -.440, 0, -20, 56), **E_P, **M_A, grune=(1, 1), boca=26, gola=.25, colaF=(0, 0, 0, 1), orejaD=(4, -44, 8), orejaI=(4, -44, 8), viento=2.2, tela=(.45, 50)); c2 = con(c1, cadera=(0, -.180, .060), pieD=pie(.080, .150, -.400, 0, 10, 60), pieI=pie(-.100, .050, .420, 0, -20, -14))
    g = GU(raiz=(0, 0, .040), cadera=(0, -.250, .200), giro=(18, -8, 0), torso=(8, -4, 0), cabeza=(-8, 0, 0), pieD=pie(.090, 0, .500, 0, 10), pieI=pie(-.110, 0, -.200, 36, -36), **escudo((.120, .960, 1.480), (0, .16, .98), (0, 1, -.18), d=(-.10, .05, 1), polo=(1.0, 0, -.4)), **M_A, grune=(1, 1), boca=30, gola=.5); return claves([(0, G0()), (.050, a), (.130, c1), (.235, c2), (.330, con(c1, pieD=pie(.080, .03, .440, 0, 10, -8))), (.420, g), (.560, g), (T_AVA, G0())])
def fx_avalancha(t, W, pos):
    d = {}; k = tramo(t, .06, .62, .05, .12)
    if k > .01:
        for i in range(6): u = (t*3.4 + i/6) % 1.0; sg = 1 if i % 2 else -1; d[f'Roca{i}'] = (V(sg*(.45 + .20*(i//2)), .10 + .30*abs(math.sin(math.pi*u)), 1.10 - .35*(i//2) - .5*u), rx(9*t + i), 1.7*k)
        for i in range(8): u = (t*2.6 + i/8) % 1.0; sg = 1 if i % 2 else -1; d[f'Nevada{i}'] = (V(sg*(.40 + .45*u), .12 + .55*u, .75 - 1.5*u), ry(i + 3*u), 2.6*k*nace(u, .15, .45))
    return d

# ------------------------------------------------------------------------------ montaña
T_PEL = 1.45
def _pelaje():
    """Se sacude como todo perro, del hocico a la cola, y le queda la nieve encima."""
    a = GU(cadera=(0, -.180, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(8, 0, 0), pieD=pie(.140, 0, .120, 0, 24), pieI=pie(-.150, 0, -.080, 0, -28), **escudo((1.010, .900, .250), (.88, .03, .47), (-.10, 1, .04), polo=(.35, -.20, -1.0)), **espada((-.780, 1.000, .240), (-.46, .84, .20), (.6, 0, .8), polo=(1.0, -.2, -.5)), parpadoD=.85, parpadoI=.85, cenoD=0, cenoI=0, grune=(0, 0), sonrie=(.4, .4)); f = con(a, cadera=(0, -.080, 0), giro=(-2, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 0), parpadoD=.30, parpadoI=.30, gola=.45, boca=8, sonrie=(.6, .6))
    def suma(p, t):
        k = tramo(t, .06, .92, .08, .22); w = lambda d: math.sin(TAU*(t - d)*5.4); mas(p, cabeza=(0, 26*k*w(0), 15*k*w(.02)), torso=(0, 13*k*w(.035), 6*k*w(.035)), giro=(0, 7*k*w(.07), 4*k*w(.07)), cola=(0, 30*k*w(.10), 20*k*w(.13)), gola=.30*k, orejaD=(0, -30*k*abs(w(.03)), 0), orejaI=(0, -30*k*abs(w(.03)), 0))
    return claves([(0, G0()), (.090, a), (.86, a), (1.06, f), (T_PEL, G0())], suma=suma)
def fx_pelaje(t, W, pos):
    d = {}
    for i in range(8):
        for q in range(3):
            t0 = .10 + .085*i + .30*q; u = (t - t0)/.62; g = TAU*(i*.381 + q*.27)
            if 0 < u < 1: d[f'Nevada{i}' if q % 2 else f'Copo{i}'] = (V(math.sin(g)*(.35 + .85*u), 1.25 + .45*math.sin(3*i) + .35*u - 1.1*u*u, math.cos(g)*(.30 + .75*u)), ry(g + 5*u) @ rz(6*u), (1.5 if q % 2 else 1.6)*nace(u, .12, .4))
    return d
T_AUL = 1.65
def _aullido():
    """El aullido que baja por el valle: toma aire, echa la cabeza atrás y lo suelta largo hacia adelante."""
    LA = {**escudo((.980, .940, .280), (.82, .03, .57), (-.06, 1, .02), polo=(.35, -.20, -1.0)), **espada((-.780, 1.060, .060), (-.50, .80, -.34), (.6, 0, .8), polo=(1.0, -.1, -.6))}; g = GU(cadera=(0, -.100, .030), giro=(6, -6, 0), torso=(2, 0, 0), cabeza=(-15, 2, 0), asoma=(.060, .020), boca=30, grune=(0, 0), sonrie=(-.7, -.7), gola=.45, parpadoD=.75, parpadoI=.75, cenoD=-10, cenoI=-10, cejaD=.08, cejaI=.08, orejaD=(20, -10, 6), orejaI=(20, -10, 6), pieD=pie(.080, 0, .220, 0, 12), pieI=pie(-.110, 0, -.190, 6, -34), **LA, cola=(10, 0, 0)); g2 = con(g, cabeza=(-32, 2, 0), torso=(-9, 0, 0), giro=(0, -6, 0), boca=24, asoma=(.030, .030))
    def suma(p, t): k = tramo(t, .12, 1.22, .06, .20); mas(p, cabeza=(1.0*k*math.sin(TAU*t*7), 3.0*k*math.sin(TAU*t*.9), 0), boca=1.6*k*math.sin(TAU*t*7), respira=1.2*k, gola=.05*k*math.sin(TAU*t*8))
    return claves([(0, G0()), (.085, g), (.50, con(g, cabeza=(-18, 2, 0))), (.80, g2), (1.20, g2), (T_AUL, G0())], suma=suma)
def fx_aullido(t, W, pos):
    d = {}
    for i in range(3):
        for k in range(3):
            u = (t - .10 - .13*i - .42*k)/.60
            if 0 < u < 1: d[f'Onda{i}'] = (en_cab(W, pos, 0, -.16, .62) + V(0, -.12*u, .95*u), rx(math.pi/2 - .3), (1.2 + 3.2*u)*nace(u, .10, .5))
    return junta(d, copos(t, .12, en_cab(W, pos, 0, -.16, .70), 8, 1.1, 1.0, sube=.35))
T_BOL = .92
def _bola():
    """Junta nieve, la tira al aire y le pega con la maza como quien batea. La pelota sale a los 0,20."""
    LA = escudo((1.000, .930, .220), (.88, .03, .47), (-.08, 1, .04), polo=(.35, -.20, -1.0)); a = GU(cadera=(-.040, -.150, -.060), giro=(0, -50, 0), torso=(-2, -26, 4), cabeza=(2, 34, -3), pieD=pie(.080, .050, .300, 0, 4, -8), pieI=pie(-.110, 0, -.220, 0, -56), **LA, **espada((-.640, 1.200, -.280), (-.30, .72, -.63), (.8, 0, -.5), d=(-.2, .2, .9), polo=(1.0, .1, -.6)), grune=(.3, .4), lengua=(.25, .3), boca=6); g = GU(cadera=(.030, -.170, .070), giro=(4, 0, 0), torso=(6, 6, 0), cabeza=(2, -4, 2), pieD=pie(.080, 0, .360, 0, 8), pieI=pie(-.105, 0, -.200, 40, -28), **LA, **espada((-.260, 1.060, .660), (-.12, .04, .99), (.99, 0, .12), d=(.50, -.20, .60), polo=(1.0, -.3, -.45)), grune=(.8, .8), boca=14)
    h = con(g, giro=(2, 24, 0), torso=(2, 26, -5), cabeza=(-6, -10, 3), **espada((.120, 1.140, .640), (.70, .30, .64), (.6, 0, -.7), d=(.60, .05, .40), polo=(1.0, -.1, -.5)), boca=8, grune=(.2, .2)); s = con(h, cabeza=(-14, -6, 3), sonrie=(.7, .7), parpadoD=.05, parpadoI=.05, cenoD=0, cenoI=0); return claves([(0, G0()), (.100, a), (.200, g), (.290, h), (.52, s), (.66, s), (T_BOL, G0())])
def fx_bola(t, W, pos): return junta(copos(t, .195, V(-.32, 1.10, 1.30), 6, .8, .45), nevada(t, .195, V(-.32, 1.10, 1.25), 4, .6, .35))
T_ALU = 1.40
def _alud():
    """Levanta la maza y la hace girar: allá arriba algo se suelta. A los 0,60 la baja, y con ella la nieve."""
    LA = escudo((.960, .940, .340), (.80, .04, .60), (-.06, 1, -.02), polo=(.35, -.20, -1.0)); a = GU(cadera=(0, -.060, -.020), giro=(-4, -10, 0), torso=(-12, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.110, 0, .150, 0, 20), pieI=pie(-.120, 0, -.140, 0, -30), **LA, **espada((-.560, 1.800, .220), (-.10, .98, .16), (.6, 0, .8), d=(.1, .6, .8), polo=(1.0, .1, -.3)), grune=(.7, .7), boca=18, gola=.4); g = GU(raiz=(0, 0, .040), cadera=(.010, -.220, .110), giro=(14, 6, 0), torso=(18, 8, 0), cabeza=(-6, -4, 0), pieD=pie(.090, 0, .400, 0, 10), pieI=pie(-.110, 0, -.210, 44, -30), **LA, **espada((-.150, 1.120, .840), (.04, .02, 1), (0, -1, 0), d=(.35, -.30, .75), polo=(1.0, -.3, -.45)), grune=(1, 1), boca=30, gola=.55)
    def suma(p, t):
        k = tramo(t, .14, .50, .06, .08); f = TAU*(t - .14)*3.0; q = p['manoI']; R = rx(.34*k*math.sin(f)) @ rz(.34*k*math.cos(f)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .05*k*math.cos(f); q[2] += .05*k*math.sin(f)
    return claves([(0, G0()), (.130, a), (.500, a), (.600, g), (.82, con(g, boca=10, gola=.25)), (T_ALU, G0())], suma=suma)
def fx_alud(t, W, pos): return copos(t, .15, en_hoja(W, pos, .75), 8, .9, .9, sube=.25)
T_HIM = 1.90
def _himalaya():
    """Guardián del Himalaya: clava la puerta, abre el pecho y se le para toda la melena. Mientras dure, no hay quien lo tumbe."""
    P = dict(c=(.900, .764, .380), N=(.24, .02, .97), U=(0, 1, -.02)); a = GU(cadera=(0, -.180, -.020), giro=(12, -4, 0), torso=(16, 0, 0), cabeza=(12, 0, 0), pieD=pie(.140, 0, .120, 0, 26), pieI=pie(-.150, 0, -.080, 0, -30), **escudo(**P), pta=plantada(**P), **espada((-.660, 1.060, .260), (-.40, .88, .24), (.6, 0, .8), polo=(1.0, -.2, -.5)), parpadoD=.9, parpadoI=.9, grune=(.6, .6)); g = GU(cadera=(0, .000, 0), giro=(-4, 0, 0), torso=(-15, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.140, 0, .120, 0, 26), pieI=pie(-.150, 0, -.080, 0, -30), pta=plantada(**P), manoD=mano(tuple(en_puerta(plantada(**P), -.200, .835, -.150)), (-.90, .16, .12), (.10, -.30, .95), .34, 'R', polo=(1.0, -.05, -.45)), **espada((-.700, 1.620, .200), (-.28, .95, .12), (.6, 0, .8), polo=(1.0, 0, -.4)), boca=40, grune=(1, 1), gola=1.0, cenoD=15, cenoI=15, parpadoD=.30, parpadoI=.30, orejaD=(20, -46, 10), orejaI=(20, -46, 10), colaF=(.8, 0, 0, 0), viento=.9)
    def suma(p, t): k = tramo(t, .24, 1.30, .06, .22); mas(p, cabeza=(1.2*k*math.sin(TAU*t*15), 1.0*k*math.sin(TAU*t*12), 0), boca=2.5*k*math.sin(TAU*t*17), gola=.06*k*math.sin(TAU*t*9), respira=1.4*k)
    return claves([(0, G0()), (.110, a), (.190, a), (.300, g), (1.28, g), (1.50, GU(cadera=(0, -.090, 0), torso=(4, 0, 0), **escudo((.800, .860, .520), (.42, .02, .91), (0, 1, -.02)), gola=.3)), (T_HIM, G0())], suma=suma)
def fx_himalaya(t, W, pos): return junta(polvo(t, .115, V(.80, .05, .45), 5, .9, .45, base=0, abre=.5), copos(t, .30, V(0, 1.9, .2), 8, 1.6, 1.2, sube=.7))

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .44, .80
def _impacto():
    """Le duele, pero no se mueve del lugar: ladea la cabeza y aprieta los dientes."""
    g = GU(cadera=(0, -.150, -.060), giro=(-3, -20, 0), torso=(-7, 8, 5), cabeza=(-9, 16, 12), parpadoD=.85, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .6), boca=8, gola=.35, orejaD=(-6, -24, 0), orejaI=(-6, -24, 0), pieI=pie(-.110, 0, -.270, 8, -40)); return claves([(0, G0()), (.055, g), (.14, con(g, cabeza=(-6, 11, 8), torso=(-4, 6, 3))), (T_IMP, G0())])
def _impacto_fuerte():
    """Uno de los que duelen: se dobla, retrocede un paso arrastrando la pata y sacude la cabeza."""
    g = GU(cadera=(0, -.220, -.140), giro=(10, -16, 0), torso=(22, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-10, cenoI=-10, cejaD=.12, cejaI=.12, grune=(.5, .5), boca=26, lengua=(.4, .2), gola=.55, pupila=.36, orejaD=(6, -34, 0), orejaI=(6, -34, 0), pieD=pie(.060, .040, .160, 0, 10), pieI=pie(-.110, 0, -.310, 10, -40), **escudo((.800, .860, .520), (.46, .02, .89), (.10, 1, -.02)), **espada((-.720, 1.000, .160), (-.66, .30, .69), (0, 1, 0), polo=(1.0, -.2, -.6))); s = GU(cadera=(0, -.160, -.040), torso=(13, 0, 0), cabeza=(8, 0, 0), parpadoD=.95, parpadoI=.95, cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .32, .66, .06, .10); p['cabeza'][1] += 22*k*math.sin(TAU*(t - .32)*6.0); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .32)*6.0 + 1); p['gola'][0] += .3*k
    return claves([(0, G0()), (.060, g), (.16, con(g, cadera=(0, -.200, -.170), torso=(20, 4, 0))), (.36, s), (.60, s), (T_IMF, G0())], suma=suma)
T_ATU, T_CAE, T_CAI, T_LEV = 2.4, 1.00, 3.6, 1.45
def p_aturdido(t):
    """Mareado: la cabeza da vueltas sola, la lengua afuera y los ojos cada uno para su lado."""
    T = T_ATU; a = TAU*t/T; p = GU(cadera=(.045*math.sin(a), -.170 - .02*math.cos(2*a), .030*math.cos(a)), giro=(6 + 4*math.cos(a), -12, 6*math.sin(a)), torso=(10 + 3*math.cos(a), 0, -8*math.sin(a - .4)), cabeza=(6 + 9*math.cos(a - .8), 0, 13*math.sin(a - .8)), parpadoD=.42, parpadoI=.16, cenoD=-9, cenoI=-5, cejaD=.06, cejaI=.09, grune=(0, 0), sonrie=(-.4, .2), boca=13, lengua=(.85, .9), pupila=.42, mirada=(10*math.cos(a*2), 8*math.sin(a*2)), gola=.05, orejaD=(8, -6 + 6*math.sin(a), 0), orejaI=(8, -6 - 6*math.sin(a), 0), cola=(-20, 10*math.sin(a), 0), colaF=(0, .6, 0, 0), pieD=pie(.110, 0, .180, 0, 18), pieI=pie(-.130, 0, -.120, 0, -34), **escudo((.760 + .03*math.sin(a), .800, .360), (.66, .02, .75), (-.10, 1, .02)), **espada((-.720, .900, .200), (-.40, -.40, .82), (0, 1, 0), d=(.1, -.7, .6), polo=(1.0, -.2, -.6))); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .52, .02); return {f'Estrella{i}': (c + V(.42*math.cos(g), .05*math.sin(2*g), .42*math.sin(g)), ry(-g*2), 1.05 + .12*math.sin(3*g)) for i in range(5) for g in (TAU*(t/T_ATU*2 + i/5),)}
PC = dict(c=(1.060, .070, .580), N=(.03, 1, .02), U=(.20, 0, -.98)); MC_ = (1, -1.020, .165, .300, -.10, .02, .99, 0, 1, 0)                              # la puerta y la maza, tiradas
def _TUMBADO(**k):
    """De espaldas, como una montaña caída: los brazos abiertos, la lengua a un lado."""
    return con(**{**dict(cadera=(0, -.560, -.050), giro=(-82, 0, 0), torso=(-2, 0, 4), cabeza=(-64, 18, 0), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, sonrie=(-.3, .2), boca=12, lengua=(.9, 1.0), pieD=pie(.170, .040, .540, 0, 34, -78), pieI=pie(-.150, .020, .580, 0, -30, -84), manoD=palma('D', (.960, .110, -.420), (.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoI=palma('I', (-.900, .110, -.620), (-.80, 0, -.60), (0, 1, 0), .35, polo=(.6, 1, 0)), pta=plantada(**PC), espL=MC_, orejaD=(0, -30, 0), orejaI=(0, -30, 0), colaF=(0, 0, 1, 0), tela=(.2, 88)), **k})
def _cae():
    """Tarda en caer: se tambalea, busca apoyo en la puerta, se le va, y la tierra tiembla."""
    a = GU(cadera=(0, -.200, -.100), giro=(-8, -10, 0), torso=(-16, 6, 8), cabeza=(-18, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-12, cenoI=-12, cejaD=.12, cejaI=.12, pupila=.36, boca=24, grune=(.3, .3), gola=.5, **escudo((.860, 1.040, .420), (.56, .10, .82), (-.20, 1, 0)), **espada((-.780, 1.260, .160), (-.80, .50, .34), (0, 0, 1), d=(.2, .2, .9))); a2 = con(a, cadera=(.04, -.330, -.120), torso=(-10, 0, -4), cabeza=(-6, -8, -8), boca=12, **escudo((.980, .800, .440), (.50, .02, .86), (-.24, 1, 0)), **espada((-.880, .800, .260), (-.60, -.30, .74), (0, 1, 0), d=(.1, -.6, .7)))
    b = con(_TUMBADO(), cadera=(0, -.380, -.170), giro=(-42, 0, 6), torso=(8, 0, 4), cabeza=(-10, 6, 6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.130, 0, .380, 0, 26, -20), pieI=pie(-.130, 0, .300, 0, -26, -10), manoD=palma('D', (.980, .760, .200), (.9, .2, .3), (0, -1, 0), .1), manoI=palma('I', (-.980, .700, .060), (-.9, .2, .3), (0, -1, 0), .2), pta=(1, 1.060, .620, .560, .40, .55, .73, -.05, .80, -.60), espL=(1, -.960, .340, .280, -.30, -.10, .95, 0, 1, 0)); d = _TUMBADO(); r = con(d, cadera=(0, -.525, -.050), giro=(-77, 0, 0), cabeza=(-50, 18, 0), pieD=pie(.170, .120, .520, 0, 34, -62), pieI=pie(-.150, .100, .560, 0, -30, -68), pta=(1, 1.060, .150, .590, .06, .98, .12, .18, .12, -.97))
    return claves([(0, G0()), (.12, a), (.32, a2), (.50, b), (.66, con(d, cabeza=(-72, 18, 0))), (.76, r), (.90, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .640, V(.34, .05, -.60), 4, 1.1, .55, base=0, abre=.65), polvo(t, .640, V(-.34, .05, -.60), 4, 1.1, .55, base=4, abre=.65), rocas(t, .650, V(0, .04, -.4), 4, 1.1, .5))
def p_caido(t): T = T_CAI; b = aire(t, T/2); p = _TUMBADO(); mas(p, respira=1.9*b, torso=(-1.4*b, 0, 0), cola=(0, 3*seno(t, T), 12*campana(t, 1.9, .3)), lengua=(0, .10*b)); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .42, .10); return {f'Estrella{i}': (c + V(.36*math.cos(g), .035*math.sin(3*g), .36*math.sin(g)), ry(-g*2), .95 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se da vuelta, empuja el suelo y se levanta con la puerta en la mano. Se sacude el polvo y la vuelve a plantar."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.510, -.060), giro=(-28, 0, 0), torso=(22, 0, 0), cabeza=(8, 0, 0), parpadoD=.60, parpadoI=.50, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoD=palma('D', (.680, .120, -.280), (.6, 0, .6), (0, -1, 0), .1), manoI=palma('I', (-.680, .120, -.280), (-.6, 0, .6), (0, -1, 0), .1), pieD=pie(.130, 0, .420, 0, 26, -30), pieI=pie(-.130, 0, .180, 0, -26))
    P2 = (1, 1.030, .420, .500, .30, .62, .72, -.10, .74, -.66); b = con(P0(), cadera=(0, -.330, 0), giro=(20, 0, 0), torso=(24, 0, 0), cabeza=(6, 0, 0), manoI=palma('I', (-.700, .360, .380), (-.2, -.7, .6), (.9, 0, 0), .5), manoD=palma('D', (.700, .760, .420), (.35, -.35, .85), (0, -.8, -.3), .4), pta=P2, espL=MC_, parpadoD=1, parpadoI=1); c = QUI(cadera=(.02, -.130, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(2, 0, 0), parpadoD=1, parpadoI=1); l = QUI(cadera=(.02, -.020, 0), torso=(-6, 0, 0), cabeza=(-6, 0, 0))
    def suma(p, t): k = tramo(t, .74, 1.12, .07, .12); p['cabeza'][1] += 24*k*math.sin(TAU*(t - .74)*5.6); p['cabeza'][2] += 8*k*math.sin(TAU*(t - .74)*5.6 + 1); p['torso'][1] += 8*k*math.sin(TAU*(t - .78)*5.6); p['gola'][0] += .35*k
    return claves([(0, d), (.24, a), (.50, b), (.70, c), (.96, c), (1.18, l), (T_LEV, P0())], suma=suma)
def fx_levanta(t, W, pos): return junta(polvo(t, .69, en_puerta(PTA, 0, -.70, .1), 4, .8, .4, base=0, abre=.45), polvo(t, .80, V(0, 1.5, .1), 4, .9, .5, base=4, abre=.6))
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, colgado de la puerta plantada, respirando con la lengua afuera."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); p = QUI(cadera=(.060, -.190, .030), giro=(13, 4, 0), torso=(19, 4, 4), cabeza=(9, 0, 7), parpadoD=.50, parpadoI=.42, cenoD=-12, cenoI=-10, cejaD=.05, cejaI=.05, sonrie=(-.5, -.5), boca=13, lengua=(.60, .7), orejaD=(8, 0, 0), orejaI=(8, 0, 0), manoD=mano(tuple(en_puerta(PTA, -.120, .800, -.110)), (-.92, .10, .08), (.06, -.45, .90), .45, 'R', polo=(.9, .15, -.7)), colaF=(0, .9, 0, 0)); p['manoI'][:] = EN_BASTON(.93); mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.8*b, lengua=(0, .12*b), cola=(0, 4*s, 0), parpadoD=.5*parpadeo(t, 1.7), parpadoI=.5*parpadeo(t, 1.7)); return p
T_VIC = 2.2
def _victoria():
    """Subió de nivel: los dos puños al cielo, un salto que hace temblar el piso, la lengua afuera y la cola que no la para nadie."""
    a = QUI(cadera=(.02, -.250, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, manoD=puño('D', (.600, .960, .420), (-.2, .8, .5), (-.2, .4, .9)), manoI=puño('I', (-.600, .960, .420), (.2, .8, .5), (.2, .4, .9))); UP = lambda y: dict(manoD=puño('D', (.720, 1.700 + y, .200), (.1, .3, -.9), (.1, .95, .3)), manoI=puño('I', (-.720, 1.700 + y, .200), (-.1, .3, -.9), (-.1, .95, .3)))
    g = QUI(raiz=(0, .170, 0), cadera=(0, .030, 0), torso=(-11, 0, 0), cabeza=(-16, 0, 0), boca=28, lengua=(.75, .5), sonrie=(1, 1), feliz=1.0, gola=.45, **UP(.02), pieD=pie(.130, .090, .060, 0, 24, 30), pieI=pie(-.130, .050, -.040, 0, -24, 40), colaF=(.8, 0, 0, 0), orejaD=(4, -44, 8), orejaI=(4, -44, 8)); h = con(g, raiz=(0, 0, 0), cadera=(0, -.190, 0), torso=(-2, 0, 0), pieD=pie(.130, 0, .060, 0, 24), pieI=pie(-.130, 0, -.040, 0, -24), **UP(-.16), cabeza=(-10, 0, 6), boca=24, orejaD=(16, 0, 0), orejaI=(16, 0, 0)); k = con(h, cadera=(0, -.040, 0), cabeza=(-14, 0, -7), **UP(-.02), boca=28); z = QUI(sonrie=(.9, .9), cabeza=(-7, 0, 5), boca=14, lengua=(.5, .5), cadera=(.02, -.02, 0))
    def suma(p, t): q = tramo(t, .30, 1.95, .15, .25); p['cola'][1] += 32*q*math.sin(TAU*t*3.4); p['giro'][1] += 4*q*math.sin(TAU*t*3.4 + .6)
    return claves([(0, P0()), (.22, a), (.42, g), (.62, h), (.82, k), (1.00, h), (1.20, k), (1.42, h), (1.74, z), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.85, 1.15); u = (t - .42 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.65 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.6*nace(u, .12, .35))
    return junta(d, polvo(t, .605, V(0, .05, .05), 8, 1.1, .5, abre=.7))

def guardadas():
    """Los gestos de cuando era Tanque (hasta el 28 dic 2026). No van en el modelo del juego, para que no pese lo que nadie usa; con MASTIN_GUARDADAS=1 vuelven a hornearse, y sus
    efectos siguen en recetas_montana.gd. El de Bastion es el que ahora usa Refugio (mastin_tibetano_paladin.py)."""
    GG = ('G', 'G')
    return [('Empujon', T_EMP, _empujon(), fx_empujon, 60, GG), ('Coraza', T_COR_, _coraza(), fx_coraza, 60, GG), ('Bastion', T_BAS, _bastion(), fx_bastion, 60, GG), ('Mazazo', T_MAZ, _mazazo(), fx_mazazo, 60, GG), ('Temblor', T_TEM, _temblor(), fx_temblor, 60, GG),
            ('Sismico', T_SIS, _sismico(), fx_sismico, 60, GG), ('Terremoto', T_TER, _terremoto(), fx_terremoto, 60, GG), ('Avalancha', T_AVA, _avalancha(), fx_avalancha, 60, GG), ('Pelaje', T_PEL, _pelaje(), fx_pelaje, 60, GG), ('Aullido', T_AUL, _aullido(), fx_aullido, 60, GG),
            ('Bola', T_BOL, _bola(), fx_bola, 60, GG), ('Alud', T_ALU, _alud(), fx_alud, 60, GG), ('Himalaya', T_HIM, _himalaya(), fx_himalaya, 60, GG)]
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _manotazos('ID'), None, 60, KK), ('Zarpazo2', TG, _manotazos('DI'), None, 60, KK),
            ('Portazo', T_POR, _portazo(), None, 60, GG), ('Provocar', T_PRO, _provocar(), fx_provocar, 60, GG), *(guardadas() if os.environ.get('MASTIN_GUARDADAS') else []),
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), fx_levanta, 60, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
