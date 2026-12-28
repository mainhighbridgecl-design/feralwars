"""Las posturas del boceto del Angora: el gato solo, las tres clases quietas y peleando, su historia, su secreto y sus caras."""
import math, random
import numpy as np
from prismas import *
import angora as G
from angora import X, Y, Z, con, mas, pie, man, ase, COLA, H_, KC, HC
import angora_magia as MG
from angora_pelo import spl


def baston(x, z, y, inc=(0, 0), sg=-1, d=(0, 0, 1), f=(1, 0, 0), cierra=1.0, **k):
    """Un bastón parado en el suelo, en (x, z), y la mano que lo toma a la altura y. Devuelve la postura de la mano y los datos del arma."""
    a = uni(V(inc[0], 1, inc[1])); Q = V(x, 0, z) + a*(y/a[1]); return ase(sg, Q, a, d, cierra, **k), dict(G_=Q, a=a, f=f, base=-y/a[1] + .012)
def en_mano(sg, Q, a, d, abajo, f=(1, 0, 0), k=1.0, **kw):
    """Un bastón en el aire: la mano lo toma en Q."""
    return ase(sg, Q, a, d, 1.0, **kw), dict(G_=V(*Q), a=uni(a), f=f, base=-abajo, k=k)

# ------------------------------------------------------------------------------ quietos
def solo():
    """Sin nada puesto, parado como en el juego: liviano, el peso en una pierna y la oreja que oye hacia uno."""
    return dict(p=con(cadera=(.012, -.018, 0), giro=(0, 2, 1.2), torso=(-1, -2, -1.5), cabeza=(-3, 2, 4), pieD=pie(.020, 0, .050, 0, 14), pieI=pie(-.006, 0, -.030, 0, -22), manoD=man((.440, .830, .150), (-.66, .22, .72), (.34, -.88, .34), .22, 'R', polo=(1.0, -.4, -.5)), manoI=man((-.430, .800, .110), (.58, .10, .80), (-.14, -.98, .15), .28)), viento=V(.05, 0, -.05), cola=COLA)
def clerigo():
    """De pie, con el cayado; la otra mano, con la palma hacia arriba, espera a que baje una pluma. La cabeza un poco ladeada, para oír con la oreja buena."""
    ma, ar = baston(-.640, .250, .985, (-.050, .015), d=(.45, 0, 1), f=(.90, 0, .45), polo=(1.0, -.7, -.2)); ar['k'] = 1.12
    def pluma(m, E): m.pieza('PlumaAire', (0, 0, 0)); h = E.pos['ManoD'] + V(.02, .32, .12); MG.pluma_oro(m, h, V(.75, .55, .10), V(-.3, .45, .85), .29, .046); MG.motas(m, 9, ((h[0] - .16, h[0] + .16), (h[1] - .24, h[1] + .14), (h[2] - .06, h[2] + .10)), random.Random(3))
    return dict(traje='clerigo', arma=ar, extra=[pluma], p=con(cadera=(.010, -.014, 0), giro=(0, 3, 1.0), torso=(-1, -3, -1), cabeza=(-2, 3, 5), pieD=pie(.020, 0, .055, 0, 16), pieI=pie(-.010, 0, -.030, 0, -20), manoI=ma, manoD=man((.500, 1.010, .330), (.80, .05, .50), (.20, .12, 1), .10, 'R', polo=(1.0, -.8, -.3))), viento=V(.05, 0, -.06), cola=COLA)
def mago():
    """Curioso: una ceja arriba, el bastón de un lado y una llamita que le baila en la otra mano."""
    ma, ar = baston(-.640, .230, .960, (-.045, .010), d=(.45, 0, 1), f=(.94, 0, .34), polo=(1.0, -.7, -.2)); ar['k'] = 1.08
    def llama(m, E): m.pieza('LlamaMano', (0, 0, 0)); h = E.pos['ManoD'] + V(.03, .09, .10); [MG.flama(m, h + V(x, 0, z), V(x*1.2, 1, 0), L, w, dobla=V(.10, .1, 0)) for x, z, L, w in ((0, .02, .30, .062), (-.045, .0, .19, .042), (.050, .0, .21, .044))]; MG.motas(m, 8, ((h[0] - .12, h[0] + .14), (h[1] + .12, h[1] + .42), (h[2] - .04, h[2] + .08)), random.Random(4), 'LlamaA', (.006, .011))
    return dict(traje='mago', arma=ar, extra=[llama], p=con(cadera=(-.010, -.014, 0), giro=(0, -3, -1.0), torso=(-1, 3, 1), cabeza=(-3, -3, -5), cejaD=.10, cenoD=-9, parpadoD=.06, parpadoI=.16, orejaD=(2, 23, 14), orejaI=(4, 34, -18), pieD=pie(.020, 0, .060, 0, 20), pieI=pie(-.010, 0, -.030, 0, -18), manoI=ma, manoD=man((.500, 1.060, .320), (.80, .05, .50), (.20, .16, 1), .12, 'R', polo=(1.0, -.9, -.2))), viento=V(.05, 0, -.06), cola=COLA)
def arquero():
    """El arco en una mano y, en el guante de la otra, el halcón: se paran igual, como dos que ya se conocen."""
    Q = V(-.610, .930, .240); a = uni(V(-.07, 1, .05)); f = V(-1, 0, .34)
    return dict(traje='arquero', arma=dict(G_=Q, a=a, f=f, k=1.0), p=con(cadera=(.012, -.014, 0), giro=(0, 4, 1.2), torso=(-1, -2, -1), cabeza=(-3, 8, 4), pieD=pie(.020, 0, .060, 0, 18), pieI=pie(-.012, 0, -.030, 0, -20), manoI=ase(-1, Q, a, (.45, 0, 1), polo=(1.0, -.6, -.4)), manoD=man((.500, 1.060, .330), (.10, 1, .10), (.10, .06, 1), .85, 'R', polo=(.8, -1.0, -.3))),
                halcon=lambda E: dict(P0=E.pos['ManoD'] + V(-.004, .066, .040), d=(-.35, 0, 1), mira=(-22, 0), k=1.18), viento=V(.05, 0, -.06), cola=COLA)

# ------------------------------------------------------------------------------ peleando
def renace(sello=True):
    """Clérigo. Renacer: levanta el cayado, los pies se le despegan del suelo y las dos alitas de la espalda se abren, de pura luz."""
    ma, ar = en_mano(-1, (-.600, 1.500, .270), (-.20, 1, .08), (.30, .10, 1), 1.02, f=(.92, 0, .38), k=1.12, polo=(1.0, -.5, -.3)); sube = .34
    def luz(m, E):
        MG.alas_luz(m, E, 1.0); az = random.Random(9)
        if sello: m.pieza('Sello', (0, 0, 0)); MG.sello(m, V(0, .012, .02), 1.12, 'Estrella', 'estrella')
        m.pieza('Plumas', (0, 0, 0))
        for x, y, z, an, L in ((-1.52, 1.62, .35, 70, .28), (-1.20, .62, .55, -40, .30), (-.98, 2.52, .10, 20, .26), (.42, .98, .62, 12, .31), (1.24, 2.62, .15, -35, .30), (1.46, 1.12, .40, 55, .27), (-.46, .30, .70, 80, .25), (.98, .34, .62, -62, .28))[:8 if sello else 5]: a = math.radians(an); MG.pluma_oro(m, V(x, y, z), V(math.sin(a), math.cos(a), .12), V(az.uniform(-.35, .35), az.uniform(-.1, .5), 1), L, .042)      # cada una por su lado y de cara a quien mira: encimadas parecían conchitas
        MG.motas(m, 60, ((-1.5, 1.5), (.05, 2.9), (-.5, .9)), az)
    return dict(traje='clerigo', arma=ar, extra=[luz], abre=16, p=con(raiz=(0, sube, 0), cadera=(0, 0, 0), giro=(4, 0, 0), torso=(-7, 0, 0), cabeza=(-6, 0, 3), orejaD=(4, 4, 4), pieD=pie(.010, .02, -.020, 0, 12, 34), pieI=pie(-.004, .120, -.130, 0, -14, 48), manoI=ma, manoD=man((.640, 1.340, .240), (.20, .05, 1), (.88, .28, .20), .06, 'R', polo=(.8, -1, -.3))),
                gesto=dict(ojos='sereno'), viento=V(.03, .10, -.16), falda=dict(vuelo=.21, A=.045), cola=[(0, .845, -.165), (.050, .700, -.330), (.200, .560, -.480), (.440, .470, -.520), (.680, .560, -.480), (.820, .780, -.440), (.880, 1.020, -.450), (.990, 1.200, -.480)])
def renace_poster(): return renace(False)
def elementos(limpio=False):
    """Mago. Con una mano prende y con la otra congela: el fuego sale del lado del ojo ámbar, el hielo del lado del azul, y en el medio salta el rayo."""
    if limpio: ma, ar = baston(-.610, .330, .860, (-.060, .010), d=(.45, 0, 1), f=(.94, 0, .34), polo=(1.0, -.7, -.2)); ar['k'] = 1.04
    else: ma, ar = en_mano(-1, (-.560, 1.330, .360), (-.42, 1, .12), (.30, .10, 1), .92, f=(.94, .30, .20), k=1.10, polo=(1.0, -.4, -.4))
    def magia(m, E):
        az = random.Random(6); m.pieza('Fuego', (0, 0, 0)); h = E.pos['ManoD'] + V(.09, .06, .08); P = spl([h, h + V(.10, .12, .12), h + V(.22, .36, .10), h + V(.14, .66, -.06), h + V(-.06, .88, -.14), h + V(-.10, 1.10, -.12), h + V(.04, 1.34, -.10)] if limpio else [h, h + V(.16, .10, .12), h + V(.36, .34, .10), h + V(.30, .66, -.06), h + V(.02, .84, -.14), h + V(-.20, 1.06, -.12), h + V(-.06, 1.34, -.10)], 30); MG.mechas_fuego(m, P, az, 1.15, 34)
        m.pieza('Hielo', (0, 0, 0)); c = m.luz_arma
        for i in range(11):
            t = 2*math.pi*i/11 + .3; r = (.30 if limpio else .36) + .08*math.sin(i*2.3); d = V(math.cos(t), math.sin(t)*.86, .12*math.sin(i*1.7)); MG.cristal(m, c + d*r, uni(d + V(0, .15, 0)), .15 + .10*((i*5) % 3)/2, .030 + .010*((i*3) % 3)/2, i)
        for i in range(5 if limpio else 14):
            t = i*2.4; r = .34 + .050*i; p_ = V(math.cos(t)*r, math.sin(t)*r*.8 - .05*i, .10*math.sin(i))
            if p_[0] < .22: MG.copo(m, c + p_, V(math.sin(i)*.4, .2, 1), .040 + .020*(i % 3), giro_=i)
        if limpio: P = [c]
        else: P = spl([c + V(-.05, -.34, .1), c + V(-.28, -.62, .16), c + V(-.18, -.92, .20), c + V(.10, -1.14, .16)], 14)
        for i, p in enumerate(P[1:]): MG.cristal(m, p, V(az.uniform(-.7, .7), 1, az.uniform(-.3, .3)), .07 + .05*(i % 3), .018, i); (i % 3 == 0) and MG.copo(m, p + V(-.12, .05, .02), Z, .045, giro_=i)
        if limpio: return
        m.pieza('Rayo', (0, 0, 0)); a, b = c + V(.05, .30, .02), h + V(-.10, 1.26, -.06); q = V((a[0] + b[0])/2 - .05, 3.02, .02); MG.rayo(m, a, q, az, .013, .12, 4); MG.rayo(m, q, b, az, .013, .12, 4); MG.rayo(m, a + V(-.05, .02, 0), a + V(-.42, .52, 0), az, .008, .14, 2); MG.rayo(m, b, b + V(.42, .30, 0), az, .008, .14, 2)
    return dict(traje='mago', arma=ar, extra=[magia], p=con(boca=32, cadera=(.02, -.080, .02), giro=(2, -4, 0), torso=(-4, 4, -2), cabeza=(-6, 0, -3), parpadoD=.0, parpadoI=.0, cenoD=7, cenoI=7, cejaD=.02, cejaI=.02, orejaD=(-4, 23, 14), orejaI=(0, 34, -18), pieD=pie(.120, 0, .110, 0, 26), pieI=pie(-.120, 0, -.060, 0, -30), manoI=ma, manoD=man((.640, 1.330, .300), (.35, .15, 1), (.80, .55, -.05), .10, 'R', polo=(.9, -1, -.3))),
                gesto=dict(boca='abierta', pupila=1.0), viento=V(.12, .04, -.24), falda=dict(vuelo=.235, A=.050), cola=[(0, .790, -.165), (-.020, .680, -.340), (.120, .620, -.520), (.340, .700, -.640), (.480, .930, -.660), (.500, 1.220, -.640), (.440, 1.480, -.660), (.500, 1.700, -.720)])
def elementos_poster(): return elementos(True)
def dispara_poster(): return dispara((-.40, 2.52, .10))
def dispara(ave=(-.98, 2.42, .30)):
    """Arquero. Disparo cargado: apunta con el ojo ámbar, el azul lo cierra, y el halcón sale volando junto a la flecha."""
    nk = V(.090, 1.262, .425); f = uni(V(-.93, .075, .36)); Q = nk + f*.800; a = uni(V(-.36, 1, -.02) - f*np.dot(V(-.36, 1, -.02), f))
    def hojas(m, E):
        import angora_ropa as R; m.pieza('Hojas', (0, 0, 0)); az = random.Random(5); s = uni(cruz(f, Y)); u = cruz(s, f); c = nk + f*.92; ca = E.mundo('Cabeza', H_(0, 0, .10))
        for i in range(26):
            t = i*.62; r = .10 + .012*i; p = c + f*(.25 - .045*i) + (s*math.cos(t) + u*math.sin(t))*r
            if np.linalg.norm((p - ca)*V(1, 1, .35)) < .60: continue
            d = uni(-s*math.sin(t) + u*math.cos(t) - f*.7); L = .075 + .02*(i % 3); R.hoja(m, spl([p, p + d*L*.5, p + d*L], 5), [uni(s*math.cos(t) + u*math.sin(t))]*6, .024, *((R.V2, R.V0) if i % 3 else (R.V3, R.V1)), R.V0)
        for i in range(30): t = i*1.9; r = az.uniform(.04, .26); p = c + f*(.34 - .024*i) + (s*math.cos(t) + u*math.sin(t))*r; m.gema(p, f, .008, .040*az.uniform(.5, 1.5), V(1, 1, 1), 'SaviaC' if i % 3 == 0 else 'Savia', n=4, jit=0)
    return dict(traje='arquero', arma=dict(G_=Q, a=a, f=f, k=1.0, tensa=1.22, flecha=True, brilla=1.0), extra=[hojas], gesto=dict(ojos='guino'), gola=.80, p=con(cadera=(.02, -.060, .0), giro=(0, 24, 0), torso=(-2, 12, 2), cabeza=(-1, -34, 5), parpadoD=.16, cenoD=6, orejaD=(-10, 8, 6), pieD=pie(.140, 0, .020, 0, 34), pieI=pie(-.130, 0, .050, 0, -44), manoI=ase(-1, Q, a, uni(f*.9 + V(.25, 0, .4)), polo=(.4, -1.0, -.3)), manoD=ase(1, nk - f*.02, a, uni(f*.86 + V(-.1, 0, -.25)), .82, polo=(1.0, .25, -.5))),
                halcon=lambda E: dict(P0=V(*ave), d=f + V(0, .06, .10), up=V(.10, 1, .78), vuela=1.0, k=1.30, mira=(26, 4), aleteo=9), viento=V(.22, .02, -.10), cola=[(0, .800, -.165), (.120, .700, -.300), (.340, .640, -.400), (.580, .720, -.420), (.760, .930, -.380), (.860, 1.180, -.360), (.900, 1.420, -.380), (1.020, 1.600, -.420)])

# ------------------------------------------------------------------------------ su historia y su secreto
def pluma_nariz(L=.37, w=.047, d=(-.10, 1, .34), sube=0.0):
    """La pluma, parada en la punta de la nariz: si respira, se le cae."""
    def f(m, E):
        import angora_ropa as R; m.pieza('PlumaNariz', (0, 0, 0)); gi = lambda *x: E.giro('Cabeza', V(*x)); R.primera(m, E.mundo('Cabeza', H_(0, -.036 + sube, .398)) + gi(*d)*L*.17, gi(*d), gi(.05, -.34, 1), L, w, .22)
    return f
def secreto():
    """Su secreto: sentado, bizco, con una pluma en la nariz y a punto de estornudar."""
    return dict(p=con(cadera=(0, -.595, -.040), giro=(-6, 0, 0), torso=(8, 0, 0), cabeza=(-8, 0, 6), parpadoD=-.06, parpadoI=-.06, cenoD=-4, cenoI=-4, cejaD=.06, cejaI=.06, orejaD=(-8, 8, 0), orejaI=(2, 30, -10), pieD=pie(.120, .040, .420, 0, 28, -62), pieI=pie(-.120, .040, .420, 0, -28, -62), manoD=man((.275, .640, .420), (.15, .95, .20), (.10, .55, .80), .45, 'R', polo=(1.0, -.5, -.4)), manoI=man((-.275, .640, .420), (-.15, .95, .20), (-.10, .55, .80), .45, 'R', polo=(1.0, -.5, -.4))),
                viento=V(.03, .02, -.03), cola=[(.030, .250, -.250), (.280, .150, -.360), (.600, .150, -.320), (.900, .280, -.240), (1.060, .560, -.200), (1.060, .880, -.200), (1.160, 1.120, -.220)], cae=.9, gesto=dict(pupila=2.3, bizco=13, mira=(0, 5), boca='lengua'), extra=[pluma_nariz()])
def gatito():
    """Su historia: hundido hasta el cuello en la nieve, todavía sin nombre, mirando la pluma que acaba de caerle en la nariz."""
    return dict(p=con(cadera=(0, -.595, 0), cabeza=(-6, 0, 7), parpadoD=-.10, parpadoI=-.10, cenoD=-15, cenoI=-15, cejaD=.06, cejaI=.06, orejaD=(-4, 14, 0), orejaI=(2, 34, -10), pieD=pie(.120, .040, .420, 0, 28, -62), pieI=pie(-.120, .040, .420, 0, -28, -62)), viento=V(.10, .03, -.04), gola=.75, cola=[(0, .250, -.250), (0, .15, -.4), (.1, .1, -.5), (.2, .1, -.6)], gesto=dict(pupila=2.3, bizco=12, mira=(0, 6), boca='o'), extra=[pluma_nariz(.40, .056, (-.72, .80, .34), .055)])
def cara(gesto, **k):
    def f(): d = solo(); d['p'] = con(d['p'], **k); d['gesto'] = gesto; return d
    return f
CARAS = dict(c_sereno=cara(dict(ojos='sereno'), cabeza=(2, 0, 4)), c_contento=cara(dict(ojos='feliz', boca='abierta'), boca=30, cabeza=(-8, 0, -7), orejaD=(-6, 0, 4), orejaI=(0, 22, -14)), c_curioso=cara(dict(pupila=1.7, mira=(-4, 4)), cabeza=(-4, 6, 15), cejaD=.10, cenoD=-10, parpadoD=.0, parpadoI=.10, orejaD=(-10, -2, -10)),
             c_pluma=cara(dict(pupila=2.35, mira=(6, 12), boca='o'), cabeza=(-9, 4, -5), parpadoD=.0, parpadoI=.0, cenoD=-10, cenoI=-10, orejaD=(-10, 0, -4), orejaI=(-4, 22, -4)), c_enojo=cara(dict(pupila=.85, boca='seria'), cabeza=(5, 0, 0), parpadoD=.24, parpadoI=.24, cenoD=13, cenoI=13, orejaD=(14, 26, 18), orejaI=(16, 44, -26)))
G.POSES.update(CARAS)
G.POSES.update(solo=solo, clerigo=clerigo, mago=mago, arquero=arquero, renace=renace, renace_poster=renace_poster, elementos=elementos, elementos_poster=elementos_poster, dispara_poster=dispara_poster, dispara=dispara, secreto=secreto, gatito=gatito)
