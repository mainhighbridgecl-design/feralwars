"""Lo que hace la Ardilla bellotera: 29 acciones con el motor de actor.py.

Su tic es la bellota con carita: nunca la suelta. Si necesita las dos manos, se la sostiene con la cola. La resortera se la guarda en el
cinturón. La mariquita vive en el casco y el gusanito en la bandolera: los dos reaccionan a lo que pasa.
"""
import math, random
import numpy as np
from prismas import *
from actor import *
import actor

PARA_JUEGO = False          # True (ardilla_juego.py): los disparos, las bellotas que llueven y los golpes de práctica los pone el juego, no el clip

#            pieza      Hz  freno tope aire peso piso
CUELGA = [('OrejaD', 7.5, .30, 38, 1.0, .3, .04), ('OrejaI', 7.2, .30, 38, 1.0, .3, .04), ('Pluma', 4.6, .26, 34, 2.4, .6, .03), ('HojaA', 3.0, .28, 46, 3.0, 1.6, .02), ('HojaB', 3.4, .28, 46, 3.0, 1.6, .02),
          ('Nuez', 2.8, .22, 34, .8, 2.6, .03), ('Cartel', 3.6, .30, 30, 3.4, .8, .02)] + [(f'Falda{i}', 3.4 + .25*i, .28, 50, 2.6, 1.4, .012) for i in range(5)]

RB = .094          # radio de su bellota
def agarra(l, punto, dedos, cara, en='pecho', codo=(1, -.55, -.75)):
    """Mano con la palma apoyada en un punto. dedos = hacia dónde apuntan, cara = hacia dónde mira la palma."""
    s = 1 if l == 'D' else -1; R = palma(s, dedos, cara); return mano(np.asarray(punto, float) - R @ V(-s*.003, 0, .029), en, R, codo=codo)
def sobre(l, d, dedos, r=RB, codo=(1, -.55, -.75)):
    """Mano apoyada sobre la bellota, por el lado d."""
    d = uni(d); return agarra(l, d*r, dedos, -d, 'bellota', codo)

PIES = dict(D=pie(.016, 0, .024, 0, 16), I=pie(-.022, 0, -.014, 0, -22)); JUNTOS = dict(D=pie(.004, 0, 0, 0, 10), I=pie(-.004, 0, 0, 0, -10))
ABRAZO = lugar('pecho', (.158, .392, .172), (6, 16, -8))                    # la bellota contra el costado
M_ABRAZO = sobre('D', (.80, -.42, .12), (-.30, .15, 1))
M_HONDA = agarra('I', (-.262, .352, .128), (-.20, .10, 1), (1, .10, .15))      # la resortera a un lado, lista
CINTO = lugar('cadera', (-.150, .252, -.075), (0, 82, 16))                 # resortera guardada en el cinturón
EN_COLA = lugar('cola', (0, 1.075, -.395), (0, 0, 0))                       # la sostiene la punta de la cola
def dos_manos(alto=.42, z=.205, x=0.0, g=(0, 0, 0)): return lugar('pecho', (x, alto, z), g)
M2 = dict(D=sobre('D', (.86, -.40, -.10), (-.15, .25, 1)), I=sobre('I', (-.86, -.40, -.10), (.15, .25, 1)))
BRAZOS = dict(D=M_ABRAZO, I=M_HONDA)
QUIETA = con(pies=PIES, manos=BRAZOS, bellota=ABRAZO, cad=(.010, -.010, 0), cadg=(0, -5, 3), pecho=(1, 6, -4), cab=(0, -4, 5), cola=dict(onda=5))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def mezcla_manos(a, b, w):
    """De una mano a otra (mismo espacio)."""
    return mano(np.asarray(a['p'])*(1 - w) + np.asarray(b['p'])*w, a['en'], mezcla_giro(mat(a['g']), mat(b['g']), w), codo=tuple(np.asarray(a['codo'])*(1 - w) + np.asarray(b['codo'])*w))
def resp(t, T=2.4, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .085) for c in cuando] + [0.0])


# ------------------------------------------------------------------------------ quieta
T_IDLE = 4.8
def p_idle(t):
    """Quieta: respira, vigila de reojo a un lado, se derrite mirando su bellota y vuelve a desconfiar."""
    b = resp(t); y = float(ks(t, (0, -4), (.95, -4), (1.07, -32, 'd'), (1.95, -30), (2.12, 24, 'd'), (3.10, 26), (3.22, 38, 'd'), (4.10, 36), (4.32, -4, 'd'), (4.8, -4))); a = pulso(t, 2.05, 2.25, 3.0, 3.15); d = pulso(t, 3.15, 3.27, 4.05, 4.25) + pulso(t, 1.0, 1.1, 1.85, 2.05)*.7
    ym = float(ks(t, (0, 2), (.90, 2), (.98, -20, 'd'), (1.88, -16), (1.98, 14, 'd'), (3.05, 12), (3.14, 24, 'd'), (4.05, 22), (4.2, 2, 'd'), (4.8, 2))); p = parpadea(t, .50, 1.98, 4.18); s = seno(t, T_IDLE)
    return q_(cad=(.012 + .008*s, -.010 + .005*b, 0), cadg=(0, -5 + y*.06, 3 + 1.5*s), pecho=(1 - 1.5*b, 6 + y*.16, -4 - 1.5*s), cab=(1 + 13*a - 2*b + 3*d, y, 5 + 7*a - 5*d), respira=b, mira=(ym, -10*a), parp=(p + .30*d, p + .46*d), ceno=(16*d - 3, 16*d - 3), bajo=(.35*a + .35*d, .35*a + .35*d), feliz=(.96*a, .96*a),
              cejas=((.006*a - .006*d, 12*d - 4), (.010*a + .004*d, 14*d - 4)), boca=2*b + 5*a, orejas=((-6*a + 10*campana(t, 1.35, .15) + 4*d, 0), (-6*a + 12*campana(t, 3.5, .15) + 4*d, 0)), cola=dict(onda=6, fase=t/T_IDLE*2, sube=2*s), bicho=dict(giro=30*seno(t, T_IDLE)), cach=(1 + .05*a, 1 + .05*a), gusano=pulso(t, 1.22, 1.36, 1.84, 1.95) + pulso(t, 3.38, 3.52, 4.00, 4.12), ritmo=dict(gusano=TAU*5/T_IDLE, bandera=11.0, lengua=9.0, mareo=7.5),
              bellota=lugar('pecho', (.158, .392 + .012*a*seno(t, .5), .172), (6, 16, -8 + 5*a*seno(t, 1.0))))



HONDA_MANO = lugar('ManoI', (0, 0, 0))          # prep() pone el lugar real del mango en la mano
def honda(t, *pasos):
    """La resortera va y viene entre la mano y el cinturón."""
    return cadena(t, HONDA_MANO, *pasos)
def prep(m):
    """Medidas del modelo que usan los clips."""
    g = m.honda['g']; HONDA_MANO['p'] = tuple(g); EN_COLA['p'] = tuple(m.piezas[f'Cola7']['pivote'] + V(0, .130, .052))

AL_CINTO = agarra('I', (-.175, .300, -.040), (0, -.3, -1), (1, 0, 0))
def cola_arriba(w=1.0, onda=4, fase=0.0, lado=0.0): return dict(onda=onda, fase=fase, lado=lado, sube=5*w, enrolla=lambda k: -13*w if k > .8 else 1.5*w)          # la punta hace de asiento para la bellota
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)

# ------------------------------------------------------------------------------ en calma
T_VIG = 3.7
def p_vigila(t):
    """Vigila su tesoro: se estira en puntas de pie, mira a tirones para todos lados y al final te clava los ojos a ti."""
    up = pulso(t, .13, .25, 1.95, 2.14); cer = pulso(t, 2.05, 2.35, 3.05, 3.40); y = float(ks(t, (0, -4), (.34, -4), (.43, -56, 'd'), (1.0, -53), (1.09, 56, 'd'), (1.55, 54), (1.64, 12, 'd'), (1.98, 10), (2.18, -10), (3.05, -12), (3.4, -4), (3.7, -4))); ar = pulso(t, 1.57, 1.66, 1.90, 2.05)
    ym = float(ks(t, (0, 2), (.30, 2), (.37, -14, 'd'), (.95, -6), (1.03, 14, 'd'), (1.5, 6), (1.6, 0, 'd'), (2.1, 10), (3.1, 12), (3.7, 2))); tl = 30*up; p = parpadea(t, .98, 2.04); dip = campana(t, .08, .10) + .7*campana(t, 2.08, .12)
    return q_(pies=dict(D=pie(.012, 0, .02, tl, 14), I=pie(-.016, 0, -.01, tl, -18)), aplasta=1 - .07*dip + .05*up, cad=(.010, -.010 - .030*dip + .030*up - .030*cer, .030*cer), cadg=(4*cer, -5 + y*.10, 3*(1 - up)), pecho=(1 - 7*up + 15*cer, 6 + y*.20, -4*(1 - up)),
              cab=(-3*up - 24*ar + 2*cer + 3*temb(t, 1.3)*0, y, 5*(1 - up) - 9*cer), cabp=(0, .012*up, .020*cer), respira=.2 + .3*cer, mira=(ym, 16*ar), abre=1 + .07*up, pup=1 - .30*up + .05*cer, parp=(p + .42*cer - .1*up, p + .50*cer - .1*up), bajo=(.62*cer, .62*cer), ceno=(12*cer, 12*cer),
              cejas=((.012*up - .008*cer, -8*up + 16*cer), (.012*up + .010*cer, -8*up - 4*cer)), orejas=((-12*up + 6*cer, -4*up), (-12*up + 6*cer, -4*up)), cola=dict(sube=-6*up + 6*cer, onda=2 + 5*cer, fase=t*.5), esponja=1 + .12*up, boca=0,
              manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (2.05, 2.35, agarra('I', (-.150, .400, .225), (.10, .12, 1), (1, 0, .1))), (3.05, 3.4, M_HONDA))), bellota=cadena(t, ABRAZO, (.15, .35, lugar('pecho', (.110, .400, .180), (4, 6, 4))), (3.05, 3.45, ABRAZO)))

T_ROE = 4.4
BOCA_ = (0, .574, .262)          # delante de los dientes, medido en la cabeza
def migas(t, a, b, c, n=5):
    """Miguitas que saltan de la boca mientras mastica. c: punto en el mundo."""
    out = {}
    for i in range(n):
        u = (t - a)*2.6 + i/n; k = math.floor(u); u -= k; t0 = a + (k - i/n)/2.6
        if t0 < a or t0 > b: continue
        s_ = 1 if (i + k) % 2 else -1; h = u/2.6; q = np.asarray(c, float) + V(s_*(.10 + .25*((i*7 + k*3) % 5)/5)*h*2.2, .55*h - 4.5*h*h, (.30 + .2*((i + k) % 3))*h*2)
        if q[1] > .012: out[f'FxMiga{i}'] = dict(p=q, g=(u*500, i*70, u*300), s=(1.0 + .5*((i + k) % 2))*(1 - .3*u))
    return out
def p_roe(t):
    """Roe una bellota de la bandolera: le pasa la favorita a la cola, dos ráfagas de mordiscos y en el medio te mira de reojo."""
    g1, g2 = pulso(t, .92, 1.0, 1.88, 1.96), pulso(t, 2.42, 2.50, 3.22, 3.30); g = g1 + g2; mira_ = pulso(t, 1.92, 2.02, 2.36, 2.46); f = 8.2; mord = max(0, math.sin(TAU*f*t))*g; en = pulso(t, .30, .75, 3.45, 3.85); trag = campana(t, 3.62, .13); cac = float(ks(t, (0, 1), (1.0, 1), (1.9, 1.26), (2.5, 1.26), (3.25, 1.46), (3.48, 1.46), (3.66, 1.0, 'd'), (4.4, 1)))
    mast = pulso(t, 1.95, 2.05, 2.36, 2.44)*math.sin(TAU*4.2*t); tam = float(ks(t, (0, 0), (.44, 0), (.52, 1.18), (1.0, 1.18), (1.9, .92), (2.5, .92), (3.22, .55), (3.36, .55), (3.44, 0), (4.4, 0))); vueltas = 40*math.floor(f*t/2)*g + (1 - g)*0
    md = lambda s: agarra('D' if s > 0 else 'I', (s*.050, .566, .258), (-s*.30, .35, 1), (-s*1, .10, .15), 'cabeza', (1, -.9, -.3))
    pecho_ = agarra('D', (.085, .400, .185), (-.7, .1, .7), (-.5, 0, -1)); fx = {}
    def fx(e):
        R, F = e._en('cabeza'); o = {}
        if tam > .01:
            if t < .52: q = e.pos['ManoD'] + e.W['ManoD'] @ V(-.05, 0, .05); o['FxBel0'] = dict(p=q, s=tam)
            else: o['FxBel0'] = dict(p=F(V(*BOCA_) + V(0, .006*mord, .012*(1 - mord))*g), g=R @ giro(x=62, y=0, z=0) @ giro(y=vueltas), s=tam)
        o.update(migas(t, 1.0, 1.9, F(V(0, .56, .25)))); o.update(migas(t, 2.5, 3.24, F(V(0, .56, .25)))); return o
    return q_(manos=dict(D=cadena(t, M_ABRAZO, (.28, .46, pecho_), (.50, .72, md(1)), (3.50, 3.90, M_ABRAZO)), I=cadena(t, M_HONDA, (.10, .30, AL_CINTO), (.42, .70, md(-1)), (3.50, 3.78, AL_CINTO), (3.88, 4.2, M_HONDA))),
              bellota=cadena(t, ABRAZO, (.05, .40, EN_COLA), (3.62, 4.05, ABRAZO)), honda=honda(t, (.24, .30, CINTO), (3.78, 3.84, HONDA_MANO)), cola=cola_arriba(pulso(t, .0, .35, 3.7, 4.2), 3, t*.6), colaf=1.4,
              cad=(.010, -.010 - .022*en, 0), pecho=(1 + 9*en + 1.2*mord, 6 - 6*en, -4 + 4*en), cab=(8*en - 9*mira_ - 7*trag + 2.4*mord, -4 - 14*mira_ + 4*en, 5 - 3*en - 5*mira_), cabp=(0, .014*trag, 0), boca=10*g*(1 - math.sin(TAU*f*t))*.5 + 3*abs(mast) + 9*campana(t, 3.38, .12), cach=(cac + .10*mast, cac - .10*mast),
              mira=(-26*mira_, -14*g + 2*mira_), abre=1 + .05*g, pup=1 - .16*g, parp=(.30*mira_ + campana(t, 3.62, .16), .30*mira_ + campana(t, 3.62, .16)), feliz=(pulso(t, 3.70, 3.80, 4.1, 4.2),)*2, cejas=((.008*g - .006*mira_, -6*g + 8*mira_), (.008*g + .012*mira_, -6*g - 6*mira_)), orejas=((3*temb(t, f)*g, 0), (-3*temb(t, f)*g, 0)), respira=.3 + .5*campana(t, 3.9, .3), fx=fx)

T_CAR = 3.6
def p_carino(t):
    """Le hace cariño a su bellota: la alza, le refriega el cachete, la mira embobada y le da un beso."""
    al = pulso(t, .10, .50, 2.85, 3.30); re = pulso(t, .55, .80, 1.55, 1.80); s1 = math.sin(TAU*1.35*(t - .55))*re; mi = pulso(t, 1.70, 1.92, 2.10, 2.22); be = campana(t, 2.30, .17); lat = pulso(t, 2.32, 2.45, 2.8, 3.0)
    B = lugar('pecho', (.052*re, .470 + .030*mi + .012*s1, .250 + .020*mi - .030*re - .012*be), (-8*mi - 6*re, -12 + 200*0, -14*re + 6*s1)); B0 = ABRAZO
    fx = estrella(t, 9, (0, 0, 0), 0)
    if 2.30 < t < 3.45: u = (t - 2.30)/1.15; fx = {'FxCorazon': dict(p=(.04 + .03*math.sin(u*7), .74 + .42*u, .34 + .04*u), g=(0, 24*math.sin(u*8), 10*math.sin(u*6)), s=float(ks(u, (0, 0), (.22, 1.25, 'd'), (.34, .95), (.44, 1.1), (.80, 1.0), (1, 0, 'a'))))}
    return q_(bellota=cadena(t, B0, (.10, .50, B), (2.90, 3.35, B0)), manos=dict(D=cadena(t, M_ABRAZO, (.10, .45, M2['D']), (2.90, 3.30, M_ABRAZO)), I=cadena(t, M_HONDA, (.02, .20, AL_CINTO), (.22, .55, M2['I']), (2.75, 3.0, AL_CINTO), (3.08, 3.45, M_HONDA))),
              honda=honda(t, (.14, .22, CINTO), (3.0, 3.08, HONDA_MANO)), cad=(.010 + .012*s1, -.010 + .006*al, 0), cadg=(0, -5 + 5*al, 3 + 3*s1), pecho=(1 - 3*mi + 6*be, 6 - 6*al, -4 + 4*al - 3*s1), cab=(3*re - 4*mi + 13*be - 3*lat, -4 + 4*al - 16*re, 5 + 15*re + 5*s1 + 8*mi - 4*be), cabp=(0, 0, .028*be),
              feliz=((1.0 if .52 < t < 1.72 or 2.24 < t < 2.98 else 0.0),)*2, mira=(0, -8*mi), abre=1 + .08*mi, pup=1 + .22*mi, boca=9*re + 11*mi + 13*lat - 0*be, cejas=((.012*al, -10*al),)*2, cach=(1 + .10*re + .08*lat, 1 + .08*lat), orejas=((8*re, 10*re), (8*re, 10*re)), cola=dict(onda=5 + 6*al, fase=t*.75, sube=4*al), fx=fx, respira=.3 + .5*al)

T_RIE = 2.7
def p_rie(t):
    """Se ríe de ti: te apunta con la resortera, se agarra la guata y se sacude entera. El gusanito también se ríe."""
    en = pulso(t, .10, .32, 2.1, 2.5); f = 5.2; r = math.sin(TAU*f*t)*en; ap = pulso(t, .12, .32, 1.05, 1.30); dob = pulso(t, 1.12, 1.40, 1.95, 2.25)
    return q_(manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (.10, .32, agarra('I', (-.120, .455, .250), (.18, .10, 1), (1, -.2, 0))), (1.08, 1.36, agarra('I', (-.090, .330, .205), (.8, 0, .5), (.3, .1, -1))), (2.15, 2.5, M_HONDA))),
              cad=(.010, -.010 - .018*en + .010*r, 0), cadg=(3*dob, -5, 3 + 1.5*r), pecho=(1 - 12*ap + 17*dob + 2.6*r, 6 - 6*ap, -4 + 3*en), cab=(-13*ap - 4*dob + 4.5*r, -4 + 6*ap, 5 + 8*en*math.sin(TAU*.9*t)), feliz=(1.0 if en > .55 else 0.0,)*2, parp=(lim(en*1.5)*(en <= .55),)*2,
              boca=en*(27 + 8*math.sin(TAU*f*t + 1)), cach=(1 + .10*en + .05*r, 1 + .10*en - .05*r), cejas=((.016*en, -14*en),)*2, orejas=((10*en + 6*r, 8*en), (10*en - 6*r, 8*en)), cola=dict(onda=4 + 6*en, fase=t*1.6, sube=8*ap - 6*dob), esponja=1 + .05*en, gusano=pulso(t, .55, .72, 2.2, 2.4)*(1 + .10*r), respira=.5 + .5*r, lengua=0)

T_DOR = 4.0
def p_duerme(t):
    """Duerme sentada, tapada con la cola, abrazada a la bellota y con el casco hasta los ojos. Le sale un globito por la nariz."""
    b = resp(t, T_DOR); s1 = seno(t, T_DOR, -.2); fx = {}
    def fx(e):
        R, F = e._en('cabeza'); o = {}; q = F(V(.022, .640, .275)); k = .35 + .95*b; o['FxBurbuja'] = dict(p=q + R @ V(.020, -.006, .040)*k, g=R, s=k)
        for i in range(3):
            u = (t/T_DOR + i/3) % 1.0; o[f'FxZeta{i}'] = dict(p=F(V(.16, .84, .06)) + V(.16*u + .025*math.sin(TAU*u*1.5), .46*u, 0), g=(0, 14*math.sin(TAU*(u + .2)), -10 + 12*math.sin(TAU*u)), s=(.45 + .75*u)*lim(u*7)*lim((1 - u)*5))
        return o
    return con(cad=(0, -.128 + .004*b, -.02), cadg=(-10 + 1.5*b, 0, 2), pecho=(13 - 3*b, 4, 3), cab=(22 - 5*b, 6, 9 + 1.5*s1), pies=dict(D=pie(.035, .012, .115, -58, 22), I=pie(-.035, .012, .125, -54, -24)), manos=dict(D=sobre('D', (.90, .10, .25), (-.55, -.2, .8)), I=sobre('I', (-.82, .20, .45), (.75, -.25, .5))),
               bellota=lugar('pecho', (.010, .355, .205), (-6, 4, 8)), honda=CINTO, parp=(1, 1), respira=b, boca=2 + 5*b, cejas=((.004, -10),)*2, orejas=((26 + 3*s1, 22), (26 - 3*s1, 22)), gorro=(.006, -.050, .076, 0), gorrog=(29 + 1.5*b, 0, 5), esponja=1.12 + .03*b,
               cola=dict(forma=lambda k: (-38 - 222*k**.80, 3 + 9*math.sin(math.pi*k)), onda=1.2, fase=t/T_DOR, en=None), fx=fx, bicho=dict(giro=70, dt=(0, 0, 0)))


HOYO = V(0, 0, .300)
def tierra(t, a, b, c, dire=(0, 1.5, -1.5), n=5):
    """Terrones que vuelan mientras escarba."""
    out = {}
    for i in range(n):
        u = (t - a)*2.2 + i/n; k = math.floor(u); u -= k; t0 = a + (k - i/n)/2.2
        if t0 < a or t0 > b: continue
        h = u/2.2*1.9; q = np.asarray(c, float) + V(dire[0] + (((i*7 + k*5) % 7)/7 - .5)*.9, dire[1]*(.8 + .5*((i*3 + k) % 4)/4), dire[2]*(.7 + .6*((i + k*2) % 5)/5))*h*.75 - V(0, 3.4*h*h, 0)
        if q[1] > .015: out[f'FxTierra{i}'] = dict(p=q, g=(u*600, i*70, u*200), s=.8 + .5*((i + k) % 3)/3)
    return out
def dir_mira(q, cabeza=(0, .70, .05), f=.75): d = np.asarray(q, float) - np.asarray(cabeza); return lim(math.degrees(math.atan2(d[0], max(.12, d[2])))*f, -30, 30), lim(math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))*f, -24, 24)

T_ESC = 6.9
def p_esconde(t):
    """Esconde su tesoro: revisa que nadie mire, cava, entierra la bellota (se le ve el cabito), la aplasta, se hace la inocente
    silbando... y no aguanta: la desentierra y la abraza."""
    ag = pulso(t, .72, 1.0, 3.62, 3.95); cava = pulso(t, 1.02, 1.10, 1.92, 2.0); sac = pulso(t, 5.62, 5.80, 6.0, 6.25); f = 4.6; a1 = TAU*f*t; pal = sum(campana(t, c, .10) for c in (3.10, 3.32, 3.54)); ino = pulso(t, 3.85, 4.15, 5.12, 5.22); ner = pulso(t, 5.15, 5.25, 5.58, 5.66); fel = 1.0 if 6.02 < t < 6.62 else 0.0; ba = max(ag, sac)
    y = float(ks(t, (0, -4), (.10, -4), (.18, -46, 'd'), (.40, -44), (.48, 46, 'd'), (.70, 44), (.88, 0), (3.7, 0), (4.05, 26), (4.62, 24), (4.75, -20), (5.12, -20), (5.2, 0, 'd'), (6.1, 0), (6.9, -4)))
    def m_(g): s_ = 1 if g == 'D' else -1; ph = a1 + (0 if s_ > 0 else math.pi); return agarra(g, (s_*.050, .050 + .060*max(0, math.sin(ph)), .300 - .075*math.cos(ph)), (-s_*.15, -.75, .5), (0, -.5, -1), 'mundo', (1, .1, -.5))
    pl = lambda g: agarra(g, ((.055 if g == 'D' else -.055), .115 + .085*(1 - min(1, pal)) - .045*pulso(t, 2.98, 3.06, 3.60, 3.70), .295), (0, -.2, 1), (0, -1, -.1), 'mundo', (1, .1, -.5)); atr = lambda g: agarra(g, ((.050 if g == 'D' else -.050), .270, -.165), (-.8 if g == 'D' else .8, -.3, 0), (0, 0, -1), 'cadera', (1, -.2, -.9))
    hb = lugar('mundo', (0, .110, .300), (0, 0, 0)); hondo = lugar('mundo', (0, -.045 - .010*pal, .300), (8, 14, 6)); fuera_ = lugar('pecho', (.02, .430, .220), (-6, 0, 0))
    cu = pulso(t, 2.42, 2.95, 5.66, 5.72); fx = {}
    if 1.05 < t < 5.72: fx['FxHoyo'] = dict(p=HOYO + V(0, 0, 0), s=float(ks(t, (1.05, 0), (1.9, .74), (2.45, .74), (2.95, .30), (5.72, .30))))
    if cu > .01: fx['FxMonte'] = dict(p=HOYO, s=np.array([1.24 + .10*pal, (1.15 - .30*pal)*1.0, 1.24 + .10*pal])*cu)
    fx.update(tierra(t, 1.08, 1.90, HOYO + V(0, .05, -.03))); fx.update(tierra(t, 2.45, 2.85, HOYO + V(0, .08, 0), (0, .9, .1)) if t > 2.4 else {}); fx.update(tierra(t, 5.68, 5.80, HOYO + V(0, .05, 0), (0, 2.0, .2)) if t > 5.6 else {}); fx.update(polvo(t, 5.70, HOYO, 0, 5, .24, .75))
    for c in (3.10, 3.32, 3.54): fx.update(polvo(t, c, HOYO + V(0, .02, 0), 0, 3, .17, .40, .20))
    for i, (t0, x) in enumerate(((4.10, .10), (4.52, .20))):
        u = (t - t0)/1.0
        if 0 < u < 1: fx[f'FxNota{i}'] = dict(p=(x + .22*u + .03*math.sin(u*9), .74 + .34*u, .24), g=(0, 0, 16*math.sin(u*10)), s=lim(u*6)*lim((1 - u)*4)*1.05)
    if 5.18 < t < 5.72: u = (t - 5.18)/.54; fx['FxGota'] = dict(p=(.19, .86 - .10*u, .13), s=lim(u*7)*lim((1 - u)*6)*1.3)
    guarda = [(.42, .62, AL_CINTO)]; D = cadena(t, M_ABRAZO, (.74, .95, m_('D')), (2.0, 2.20, M2['D']), (2.42, 2.62, pl('D')), (3.66, 3.98, atr('D')), (5.56, 5.68, agarra('D', (.085, .070, .300), (-.2, -.6, .5), (-1, 0, 0), 'mundo')), (5.72, 5.86, M2['D']), (6.45, 6.78, M_ABRAZO))
    I = cadena(t, M_HONDA, (.42, .62, AL_CINTO), (.76, .98, m_('I')), (2.0, 2.20, M2['I']), (2.42, 2.62, pl('I')), (3.66, 3.98, atr('I')), (5.56, 5.68, agarra('I', (-.085, .070, .300), (.2, -.6, .5), (1, 0, 0), 'mundo')), (5.72, 5.86, M2['I']), (6.30, 6.48, AL_CINTO), (6.56, 6.85, M_HONDA))
    B = cadena(t, ABRAZO, (.55, .90, EN_COLA), (1.95, 2.18, hb), (2.24, 2.42, hondo), (5.68, 5.88, fuera_), (6.45, 6.78, ABRAZO))
    return q_(pies=dict(D=pie(.030*ba + .012, 0, .010, 24*ba + 9*ino*max(0, seno(t, .8)), 18), I=pie(-.030*ba - .014, 0, -.004, 24*ba + 9*ino*max(0, -seno(t, .8)), -20)), manos=dict(D=D, I=I), bellota=B, honda=honda(t, (.60, .66, CINTO), (6.48, 6.54, HONDA_MANO)),
              cad=(.010*(1 - ba), -.010 - .088*ba - .012*pal*ag, -.035*ba), cadg=(17*ba, -5*(1 - ba), 3*(1 - ba) + 2*seno(t, .8)*ino), pecho=(1 + 31*ba + 5*pal*ag - 5*ino + 7*ner, 6*(1 - ba) + 4*math.sin(a1)*cava, -4*(1 - ba) + 5*math.sin(a1)*cava),
              cab=(-15*ba - 15*ino + 19*ner + 3*temb(t, 14)*ner, y, 5*(1 - ba) + 6*ino*seno(t, .8, .1) + 2*temb(t, 11)*ner), mira=(float(ks(t, (0, 0), (.1, -14, 'd'), (.4, 14, 'd'), (.9, 0), (4.1, 10), (4.6, -14, 'd'), (4.85, -14), (4.9, 12, 'd'), (5.15, 0), (6.9, 0))), -12*ba + float(ks(t, (4.5, 0), (4.58, -24, 'd'), (4.86, -24), (4.92, 10, 'd'), (5.12, 10), (5.2, -22, 'd'), (5.7, -22), (5.9, 0)))),
              abre=1 + .07*ner, pup=1 - .30*ner, feliz=(fel, fel), parp=(.10*ino, .10*ino), cejas=((.022*ino + .014*ner, -12*ino - 14*ner),)*2, boca=5*ino + 9*fel, lengua=cava*.95, cach=(1 + .05*ino, 1 + .05*ino), orejas=((6*ba + 4*temb(t, 12)*ner, 0),)*2,
              cola=dict(onda=3 + 3*ino, fase=t*.9, sube=cola_arriba(pulso(t, .55, .90, 2.0, 2.3))['sube'] + 12*ba*0 + 9*temb(t, 9)*ner, enrolla=lambda k, w=pulso(t, .55, .90, 2.0, 2.3): -13*w if k > .8 else 1.5*w + 3*ba), esponja=1 + .10*ner, colaf=1.2, fx=fx, respira=.3 + .4*ino)

T_MAR = 5.0
def vuelo_mariquita(t):
    """Por dónde anda la mariquita: (lugar, peso, alas)."""
    N_ = lugar('cabeza', (0, .668, .272), (-14, 180, 0)); a = float(ks(t, (.40, 0), (1.45, 1))); an = TAU*(1.35*a) + .6; r = .40*math.sin(math.pi*min(1, .12 + a*.88))**.5
    P = lambda a_: V(r*math.sin(TAU*1.35*a_ + .2), .98 + .18*math.sin(math.pi*a_) - .12*a_ + .05*math.sin(a_*15), .10 + r*math.cos(TAU*1.35*a_ + .2)); v = P(a + .01) - P(a); vue = lugar('mundo', P(a), (0, math.degrees(math.atan2(v[0], v[2])), 14))
    if t < 1.40: return vue, sube(t, .34, .52), pulso(t, .22, .34, 1.52, 1.60), P(a)
    if t < 3.10: return cadena(t, vue, (1.40, 1.60, N_)), 1.0, pulso(t, .2, .3, 1.55, 1.62), V(0, .66, .30)
    u = (t - 3.10)/1.35; W = lambda u_: V(.05 + .42*math.sin(math.pi*u_*1.05) + .03*math.sin(u_*23), .66 + .62*math.sin(math.pi*min(1, u_*.86))**.8 + .30*u_*u_, .30 + 1.0*u_*(1 - u_)*2.2 - .20*u_)
    q = W(min(1, u)); return lugar('mundo', q, (900*(1 - min(1, u*2.2))**2, 180*(1 - min(1, u)) + 60*math.sin(u*9), 40*math.sin(u*14)*(1 - u))), 1 - sube(t, 4.30, 4.50), pulso(t, 3.25, 3.35, 4.44, 4.52), q
def p_mariquita(t):
    """La mariquita despega del casco, da una vuelta y se le para en la nariz: se pone bizca, le pica... y ¡achís!"""
    L, w, ala, q = vuelo_mariquita(t); nar = pulso(t, 1.50, 1.62, 3.05, 3.07); sig = pulso(t, .40, .55, 1.40, 1.50); i1, i2 = pulso(t, 2.12, 2.34, 2.42, 2.52), pulso(t, 2.56, 2.86, 3.00, 3.05); chu = campana(t, 3.12, .09) + .0; des = float(ks(t, (3.04, 0), (3.10, 1, 'd'), (3.24, 1), (3.55, 0))); mx, my = dir_mira(q); hu = pulso(t, 3.75, 3.95, 4.40, 4.62); fr = math.sin(TAU*4.5*t)*hu; at = pulso(t, 3.50, 3.60, 4.42, 4.55); pic = temb(t, 13)*nar*pulso(t, 1.85, 2.0, 3.0, 3.05)
    bz = nar*(1 - .9*i1)*(1 - i2); mD, mI = (mx*(sig + .7*at)*(1 - nar) - 33*bz, my*(sig + .7*at)*(1 - nar) - 12*bz), (mx*(sig + .7*at)*(1 - nar) + 33*bz, my*(sig + .7*at)*(1 - nar) - 12*bz)
    fx = polvo(t, 3.08, (0, .60, .34), 0, 5, .50, .62, .50, .05, dire=(0, .05, 1)); fx.update({k: v for k, v in estrella(t, 3.07, (0, .62, .36), 0, .9).items()})
    return q_(bicho=dict(p=L, w=w, ala=ala), cad=(.010, -.010 + .012*i1 + .020*i2 - .045*des, -.010*i2 + .020*des), cadg=(-3*i2 + 6*des, -5, 3), pecho=(1 - 6*i1 - 11*i2 + 20*des, 6*(1 - i2 - des), -4), aplasta=1 + .02*i1 + .05*i2 - .08*des, pies=dict(D=pie(.016, 0, .024, 24*des, 16), I=pie(-.022, 0, -.014, 24*des, -22)),
              cab=(-4*nar - 8*i1 - 19*i2 + 15*des + .8*pic - 4*sig, (mx*.35)*(sig + .8*at) + pic*.8 - 4*(1 - sig - nar), 5*(1 - nar) + 4*fr*.3), mira=(mD, mI), abre=1 + .07*nar*(1 - i2), pup=1 - .22*nar*(1 - i1), parp=(.45*i1 + .92*i2 + des + .10*nar, .45*i1 + .92*i2 + des + .10*nar), bajo=(.5*i1 + .8*i2 + .6*hu,)*2, feliz=(1.0 if 3.92 < t < 4.42 else 0.0,)*2,
              boca=9*i1 + 25*i2 + 16*des, cach=(1 - .03*i2 + .10*campana(t, 3.02, .06), 1 - .03*i2 + .10*campana(t, 3.02, .06)), cejas=((.012*nar + .014*i1 + .024*i2 - .010*des, -10*nar - 12*i2 + 16*des),)*2, orejas=((8*nar + 14*i2 - 26*des, 0),)*2, respira=.3 + .5*i1 + .7*i2,
              cola=dict(onda=4, fase=t*.6, sube=-8*i2 - 6*des), esponja=1 + .06*i1 + .14*i2 + .18*des, manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (3.70, 3.95, agarra('I', (-.022 + .022*fr, .640, .285), (.9, .25, .05), (0, -.1, -1), 'cabeza', (1, -.7, .1))), (4.42, 4.72, M_HONDA))), honda=None, fx=fx, gusano=pulso(t, 3.30, 3.45, 3.95, 4.1))

T_DES = 4.1
def p_despensa(t):
    """Busca en su despensa: mete la mano en la cola, tira para atrás lo que no le gusta, encuentra la buena, la lanza y la ataja con la boca."""
    ba = pulso(t, .12, .48, 1.72, 2.0); f = 3.4; h = math.sin(TAU*f*t)*pulso(t, .5, .6, 1.60, 1.70); aj = campana(t, 1.84, .16); lz = pulso(t, 2.05, 2.18, 2.76, 2.88); cae = campana(t, 2.80, .09); pal = max(0, math.sin(TAU*3.0*(t - 3.0)))*pulso(t, 2.98, 3.05, 3.55, 3.62); gor = float(ks(t, (0, 1), (2.76, 1), (2.84, 1.62, 'd'), (2.96, 1.42), (3.62, 1.42), (3.80, 1.0), (4.1, 1)))
    den = agarra('I', (-.215 + .020*h, .560 + .060*h, -.215 - .045*abs(h)), (.35, .15, -1), (1, -.2, .2), 'mundo', (1, -.2, -.3)); mostr = agarra('I', (-.120, .590, .255), (.2, .5, .8), (.6, .6, -.1)); lanza_ = agarra('I', (-.075, .470 + .16*campana(t, 2.18, .11), .275), (.2, .2, 1), (.1, 1, 0)); cach = agarra('I', (-.205 + .030*pal, .575, .155), (.4, .6, .5), (1, 0, -.1), 'cabeza', (1, -.8, 0)); fx = {}
    for i, t0 in enumerate((.86, 1.26)):
        r = vuela(t, t0, (-.17, .62, -.18), (-.55 + .8*i, 2.3, -.9 - .3*i), piso=.045, giro_=(700, 150, 90))
        if r is not None and t < t0 + 1.5: fx[f'FxBel{i + 1}'] = dict(p=r[0], g=r[1], s=lim((t0 + 1.5 - t)*5)*(1.0 - .1*i))
    if 1.70 < t < 2.80:
        def pos(e): return e.pos['ManoI'] + e.W['ManoI'] @ V(.045, .010, .045)
    base = dict(fx)
    def fx(e):
        o = dict(base)
        if 1.66 < t <= 2.18: o['FxBel0'] = dict(p=e.pos['ManoI'] + e.W['ManoI'] @ V(.050, .006, .050), g=(0, 0, 10), s=1.12*lim((t - 1.66)*9)); o.update(estrella(t, 1.76, o['FxBel0']['p'] + V(-.04, .06, .06), 0, .8, .36))
        elif 2.18 < t < 2.79: u = (t - 2.18)/.61; R, F = e._en('cabeza'); q = V(-.06, .60, .30)*(1 - u) + F(V(0, .575, .235))*u + V(0, .74*4*u*(1 - u), 0); o['FxBel0'] = dict(p=q, g=(900*u, 0, 200*u), s=1.12)
        return o
    ym = float(ks(t, (0, -4), (.10, -4), (.30, -58, 'd'), (1.70, -56), (1.86, -12, 'd'), (2.05, -4), (4.1, -4)))
    return q_(manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (.02, .18, AL_CINTO), (.26, .50, den), (1.70, 1.88, mostr), (1.98, 2.12, lanza_), (2.86, 3.02, cach), (3.60, 3.76, AL_CINTO), (3.84, 4.06, M_HONDA))), honda=honda(t, (.16, .22, CINTO), (3.76, 3.82, HONDA_MANO)),
              cad=(.010 - .012*ba, -.010 - .012*ba - .02*cae + .010*aj, 0), cadg=(0, -5 - 9*ba, 3 - 4*ba), pecho=(1 - 3*ba - 8*lz + 3*cae, 6 - 34*ba + 6*lz, -4 + 7*ba + 2*h), cab=(-6*ba - 3*aj - 24*lz + 14*cae + 5*pal, ym, 5 - 10*ba + 5*h*.4 - 8*pal), cabp=(0, .008*lz, 0),
              mira=(-10*ba*(1 - abs(h)*.4), 6*h + 18*lz), abre=1 + .10*aj, pup=1 + .20*aj, lengua=pulso(t, .52, .60, 1.62, 1.70), parp=(.12*ba, .30*ba), feliz=(1.0 if 2.96 < t < 3.66 else 0.0,)*2, boca=3*ba + 16*aj + 25*pulso(t, 2.30, 2.50, 2.76, 2.82) + 3*pal, cach=(1 + (gor - 1)*.35, gor + .05*pal),
              cejas=((.004*ba + .018*aj, 6*ba - 14*aj), (-.004*ba + .018*aj, 12*ba - 14*aj)), orejas=((-8*aj + 6*h, 0), (-8*aj - 6*h, 0)), cola=dict(lado=34*ba, ladea=8*ba, onda=3 + 4*(1 - ba), fase=t*.7, tuerce=3*h), esponja=1 + .06*ba + .05*h, colaf=1.2, fx=fx, respira=.3)


# ------------------------------------------------------------------------------ moverse
T_CAM = .84; D_CAM = .40          # dos saltitos por vuelta; D = lo que avanza en cada uno
def p_caminar(t):
    """Camina a saltitos, como ardilla: se agacha, empuja, vuela y cae; un pie adelante y después el otro."""
    u = 2*t/T_CAM; n = int(u) % 2; h = u % 1.0; c = .42; lado = lambda q: 1 - 2*(int(math.floor(q)) % 2); sg = lado(u) if h < c else lado(u) + (lado(u + 1) - lado(u))*suave((h - c)/(1 - c)); a = D_CAM*c/2
    if h < c: k = h/c; z, y, tl, ry, dip = a*(1 - 2*k), 0.0, 36*suave((k - .50)/.50) - 10*(1 - suave(k/.25)), 0.0, math.sin(math.pi*k**.8)
    else: k = (h - c)/(1 - c); ry = .092*math.sin(math.pi*k**.92); z, y, tl, dip = -a + 2*a*suave(k*1.05), ry*1.05 + .010*math.sin(math.pi*k), 36*(1 - suave(k*2.2)) - 14*suave((k - .55)/.45), 0.0
    P_ = lambda s: pie(s*.006, y, z + s*sg*.030, tl, s*9); vu = math.sin(math.pi*lim((h - c)/(1 - c)))
    return q_(pies=dict(D=P_(1), I=P_(-1)), raiz=(0, ry, 0), aplasta=1 - .055*dip + .035*vu, cad=(.008*sg, -.010 - .040*dip, -.012), cadg=(4 + 5*dip, 5*sg, 2.5*sg), pecho=(6 + 5*dip - 5*vu, 6 - 8*sg, -3*sg), cab=(-9 - 4*dip + 6*vu, -4 + 3*sg, 3 - 2*sg), respira=.5,
              mira=(4*sg, 0), parp=(campana(t, .30, .06),)*2, boca=3 + 3*vu, orejas=((12*vu - 4*dip, 0),)*2, cola=dict(onda=3, fase=t/T_CAM, sube=-5 + 9*vu), viento=2*D_CAM/T_CAM*.8, bicho=dict(giro=12*sg),
              bellota=lugar('pecho', (.158, .392 + .008*vu, .172), (6, 16, -8 + 3*sg)), manos=dict(D=M_ABRAZO, I=agarra('I', (-.250, .356 + .022*vu - .014*dip, .110 + .030*sg), (-.16, .10 + .25*vu, 1), (1, .10, .15))), gorro=(0, 0, 0, .006*vu))

T_COR = .46; D_COR = 1.05
MASTICA = lugar('cabeza', (0, .556, .322), (4, 0, 0))          # la bellota en la boca
def p_correr(t):
    """Corre en cuatro patas con la bellota en la boca: se estira en el aire, planta las manos, se encoge y empuja con las patas."""
    u = (t/T_COR) % 1.0; co = math.cos(TAU*(u - .30)); f1, f2 = lim((u - .15)/.35), lim((u - .65)/.35); vu = .080*math.sin(math.pi*f1) + .052*math.sin(math.pi*f2); a = D_COR*.15/2
    if u < .15: k = u/.15; z, y, tl = a*(1 - 2*k), 0.0, 46*suave(k)
    else: k = (u - .15)/.85; z = -a - .13*math.sin(math.pi*min(1, k*1.6)) + 2*a*suave((k - .30)/.62) + .10*math.sin(math.pi*suave((k - .5)/.5)); y = vu + .070*math.sin(math.pi*k)**1.1; tl = float(ks(k, (0, 46), (.25, 66), (.7, 10), (.92, -18), (1, 0)))
    P_ = lambda s: pie(s*(.014 + .020*suave((u - .5)*4)*(1 - suave((u - .92)*12))), y, z - .020 + s*.022, tl, s*8)
    def M_(s):
        v = (u - .50 - .035*s) % 1.0
        if v < .15: k = v/.15; q, dd = V(s*.082, .026, .300 - .155*k), (0, -.25 - .3*k, 1)
        else: k = (v - .15)/.85; q = V(s*(.082 + .030*math.sin(math.pi*k)), .026 + .135*math.sin(math.pi*k**.8) + vu*.9*0 + .030*math.sin(math.pi*k), .145 - .10*math.sin(math.pi*min(1, k*1.7))*(k < .59) + (.300 - .145)*suave((k - .35)/.65) + .045*math.sin(math.pi*suave((k - .55)/.45))); dd = (0, float(ks(k, (0, -.55), (.35, -1.6), (.75, .35), (1, -.25))), 1)
        return agarra('D' if s > 0 else 'I', q, dd, (0, -1, -.25), 'mundo', (.8, .1, -1))
    return con(pies=dict(D=P_(1), I=P_(-1)), manos=dict(D=M_(1), I=M_(-1)), raiz=(0, vu, 0), cad=(0, -.030 + .012*co, -.095), cadg=(56 + 15*co, 0, 0), pecho=(14 - 19*co, 0, 0), cab=(-64 + 7*co, 0, 0), cabp=(0, .006, .014), aplasta=1.0, respira=.6,
               bellota=lugar('cabeza', (0, .556 + .006*math.sin(TAU*u), .322), (4 + 5*math.sin(TAU*(u + .1)), 0, 3*math.sin(TAU*u))), honda=lugar('cadera', (-.160, .262, -.060), (0, 82, 40)), boca=17, cach=(1.06, 1.06), mira=(0, 4), ceno=(8, 8), cejas=((-.004, 10),)*2, orejas=((34 + 8*co, 10),)*2,
               cola=dict(forma=lambda k: (0, 24 + 30*math.sin(TAU*(u - .62*k - .05)) - 10*k), onda=0, en='Cuerpo'), esponja=1.04, viento=D_COR/T_COR, colaf=1.6)

def apunta(b=None, tira=1.0, tie=0.0, **k):
    """Pose de tiro: de lado, brazo de la resortera estirado, la liga atrás junto al cuello, un ojo cerrado y la lengua afuera."""
    g = agarra('I', (-.040, .398 + tie, .368), (0, .04, 1), (1, 0, 0), 'cuerpo', (1, -.3, .1)); d0, d1 = V(-.020, .505, .315), V(.105, .492 + tie, .118); q = d0*(1 - tira) + d1*tira
    p = dict(manos=dict(D=agarra('D', q + V(.012, .004, -.016), (-.30, .10, 1), (-1, -.1, -.2), 'cuerpo', (1, .15, -.55)), I=g), honda=HONDA_MANO, bellota=EN_COLA, tiro=(1.0, lugar('D', (-.020, 0, .020), (0, 0, 0))), cadg=(2, 20, 2), pecho=(1, 23, -3), cab=(5, -40, 9), pies=dict(D=pie(.030, 0, -.075, 0, 34), I=pie(-.014, 0, .070, 0, -4)), cad=(.004, -.018, -.004),
             parp=(.05, 1.0), bajo=(.2, .85), ceno=(6, 0), cejas=((.012, 0), (-.012, 14)), lengua=1.0, boca=5, mira=(0, 0), cola=cola_arriba(1.0, 2), colaf=1.5); p.update(k); return con(QUIETA if b is None else b, **p)
T_RET = .80; A_RET = .058
def p_retrocede(t):
    """Retrocede de a pasitos sin dejar de apuntarte."""
    def P_(s, f, z0, gi, x):
        v = (t/T_RET + f) % 1.0; c = .58
        if v < c: return pie(x, 0, z0 - A_RET + 2*A_RET*v/c, 12*(1 - suave(v/c*4)), gi)
        k = (v - c)/(1 - c); return pie(x, .040*math.sin(math.pi*k), z0 + A_RET - 2*A_RET*suave(k), 18*math.sin(math.pi*k)**.7, gi)
    s2 = seno(t, T_RET/2, .1); s1 = seno(t, T_RET); q = apunta(tie=.006*s2 + .002*temb(t, 12.5))
    q.update(pies=dict(D=P_(1, 0, -.075, 34, .030), I=P_(-1, .5, .070, -4, -.014)), cad=(.004 + .010*s1, -.024 + .008*s2, -.004), cadg=(2 - 1.5*s2, 20 + 3*s1, 2 + 2*s1), pecho=(1 + 1.5*s2, 23 - 3*s1, -3 - 2*s1), cab=(5, -40, 9 + 1.2*s1), viento=-.4); return q


# ------------------------------------------------------------------------------ pelear
T_VIO = 1.8
def p_te_vio(t):
    """¡Te vio! Pega un salto del susto, se le eriza la cola, ataja la bellota en el aire y te apunta furiosa."""
    sa = lim((t - .08)/.36); y = .30*math.sin(math.pi*sa) if 0 < sa < 1 else 0.0; ai = pulso(t, .07, .13, .38, .46); dip = campana(t, .05, .055); ca = campana(t, .50, .11); fu = pulso(t, .82, .98, 9, 10); su = pulso(t, .06, .12, .74, .90); vb = lim((t - .10)/.42)
    P_ = lambda s: pie(s*(.010 + .050*ai), y*1.02 + .020*ai, s*.018 + .02*ai, 40*ai - 26*sube(t, .30, .40)*ai, s*(18 + 14*ai)); fx = polvo(t, .44, (0, 0, 0), 0, 6, .30, .70)
    if .08 < t < 1.22: e = float(ks(t, (.08, 0), (.20, 1.35, 'd'), (.30, .95), (.38, 1.10), (1.04, 1.05), (1.20, 0, 'a'))); fx['FxAviso'] = dict(p=(0, 1.40 + y*.55 + .02*temb(t, 6)*pulso(t, .3, .32, .7, .9), .06), g=(0, 0, 9*math.sin(t*26)*math.exp(-3.5*(t - .08))), s=e*1.25)
    alto = .30*4*vb*(1 - vb)
    B = cadena(t, ABRAZO, (.09, .10, lugar('pecho', (.135, .440 + alto, .215), (300*vb, 0, 160*vb)))) if t < .50 else cadena(t, lugar('pecho', (.135, .440, .215), (300, 0, 160 - 160)), (.50, .62, ABRAZO)) if False else (lugar('pecho', (.135, .440 + alto, .205), (360*vb, 16*vb, -8*vb)) if .09 < t < .52 else cadena(t, lugar('pecho', (.135, .440, .205), (0, 16, -8)), (.52, .64, ABRAZO)) if t >= .52 else ABRAZO)
    aire = lambda s: agarra('D' if s > 0 else 'I', (s*.235, .560, .150), (s*.5, .9, .35), (0, .3, 1), 'pecho', (1, .1, -.5)); ata = agarra('D', (.200, .400, .175), (-.4, .1, 1), (-.8, .35, -.2)); AP = agarra('I', (-.150, .440, .300), (.05, .06, 1), (1, 0, 0), 'cuerpo', (1, -.4, 0))
    return q_(raiz=(0, y, 0), aplasta=1 - .12*dip + .09*ai - .17*ca, pies=dict(D=P_(1), I=P_(-1)), cad=(.010*(1 - ai), -.010 - .040*dip - .045*ca - .020*fu, -.010*fu), cadg=(-6*ai + 5*fu, -5 + 12*fu, 3*(1 - su)), pecho=(-9*ai + 9*ca + 9*fu, 6 + 10*fu, -4*(1 - su)), cab=(-9*ai + 9*ca + 3*fu, -4 - 18*fu, 5*(1 - su) - 4*fu),
              abre=1 + .17*su, pup=1 - .56*su, parp=(-.30*su + .16*fu, -.30*su + .16*fu), ceno=(27*fu, 27*fu), bajo=(.35*fu,)*2, cejas=((.034*su - .012*fu, -16*su + 26*fu),)*2, boca=22*su + 9*fu, orejas=((-16*su + 34*fu, 14*fu),)*2, cach=(1 + .05*su, 1 + .05*su),
              esponja=1 + .50*float(ks(t, (.06, 0), (.16, 1, 'd'), (.8, .85), (1.3, .35), (1.8, .30))), cola=dict(onda=2 + 4*fu, fase=t*1.2, sube=-10*su + 6*fu), colaf=1.0 + .8*su, gorro=(0, 0, 0, .11*math.sin(math.pi*lim((t - .13)/.42)) if .13 < t < .55 else 0), gorrog=(-10*ai, 0, 8*ai),
              bellota=B, manos=dict(D=cadena(t, M_ABRAZO, (.08, .16, aire(1)), (.40, .52, ata), (.54, .66, M_ABRAZO)), I=cadena(t, M_HONDA, (.08, .16, aire(-1)), (.44, .62, M_HONDA), (.82, .97, AP))), honda=HONDA_MANO, fx=fx, bicho=dict(dt=(0, .10*math.sin(math.pi*lim((t - .14)/.44)) if .14 < t < .58 else 0, 0)), gusano=pulso(t, .16, .24, .62, .72))

EN_PUNTA = lugar('cola', (0, 1.072, -.504), (0, 0, 0))          # en la mera punta de la cola, para pegar con ella
T_BEL, T_BEL_GOLPE = 1.55, .60
def estela(i, u, c, g, r=1.0, grueso=2.2, punta=0):
    """Un tramo de la estela de la cola (u de 0 a 1): nace entero y después se recoge hacia donde iba la punta (0 = comienzo del tramo, 1 = final)."""
    if not 0 <= u < 1: return {}
    k = 1 - lim((u - .35)/.65)**1.4; a = TAU*(.121 if punta else .004); R = g if isinstance(g, np.ndarray) else giro(*g); e = V(math.sin(a), 0, math.cos(a))*.96
    return {f'FxArco{i}': dict(p=np.asarray(c, float) + R @ (e*r*(1 - k)), g=R, s=np.array([r*k, grueso*k, r*k]))}

def p_bellotazo(t):
    """Bellotazo: le pasa la bellota a la cola (la bellota se asusta), salta, gira en el aire y la deja caer como un martillo."""
    an = pulso(t, .04, .24, .27, .36); s1 = lim((t - .27)/.29); s2 = lim((t - .98)/.26); y = .24*math.sin(math.pi*s1) + .11*math.sin(math.pi*s2); gy = float(ks(t, (0, 0), (.24, -34, 'd'), (.30, -24), (.55, 180, 's'), (.98, 180), (1.26, 360, 's'))); imp = campana(t, .635, .085); ab = pulso(t, .52, .60, .98, 1.12); tm = temb(t, 21)*math.exp(-9*max(0, t - .60))*(t > .59); at = pulso(t, .44, .58, 1.02, 1.16)
    el = float(ks(t, (.0, 88), (.24, 58, 'd'), (.44, 112), (.50, 116), (.60, -4, 'a'), (.67, 15, 'd'), (.76, 0, 'a'), (.98, 4), (1.18, 84), (1.55, 84))); w = pulso(t, .06, .22, 1.16, 1.36); fz = float(ks(t, (0, 1.3), (.40, 3.5), (.52, 7), (.72, 7), (.95, 2.5), (1.3, 1.3)))
    base = {}; G = V(0, .10, 1.12); base.update(estrella(t, .60, G + V(0, .12, .05), 0, 2.0, .30)); base.update(estrella(t, .63, G + V(.22, .22, 0), 1, .85, .26)); base.update(estrella(t, .66, G + V(-.21, .17, .05), 2, .8, .26)); base.update(polvo(t, .605, G - V(0, .09, 0), 0, 6, .44, 1.0))
    for i, (e0, ton) in enumerate(((82, .5515), (41, .5760), (2, .5945))):          # la estela del martillazo: el arco por donde bajó la punta
        u = (t - ton)/.17
        base.update(estela(i, u, (0, .20, .14), giro(-e0, 0, 0) @ giro(0, 0, 90), 1.0, 3.2, 0))
    P_ = lambda s: pie(s*.016, y, 0, 34*math.sin(math.pi*s1)*(s1 < 1) + 30*math.sin(math.pi*s2) + 14*an, s*13, en='cuerpo'); L = lambda q: pie(q['x'], q['y']*0 + .02*math.sin(math.pi*s1) + .015*math.sin(math.pi*s2), q['z'], q['talon'], q['giro'], en='cuerpo')
    return q_(raiz=(0, y, 0), girar=(0, gy, 0), aplasta=1 - .09*campana(t, .20, .10) + .08*math.sin(math.pi*s1) - .17*imp - .10*campana(t, 1.28, .08), pies=dict(D=L(P_(1)), I=L(P_(-1))), manos=dict(D=cadena(t, M_ABRAZO, (.06, .20, agarra('D', (.235, .430, .080), (.4, .3, 1), (-.4, -1, 0))), (1.18, 1.38, M_ABRAZO)), I=cadena(t, M_HONDA, (.10, .26, agarra('I', (-.250, .440, .060), (-.4, .3, 1), (1, 0, 0))), (1.15, 1.40, M_HONDA))),
              bellota=cadena(t, ABRAZO, (.03, .20, EN_COLA), (.26, .40, EN_PUNTA), (1.12, 1.36, ABRAZO)), carita='B' if .12 < t < .595 else ('C' if .595 <= t < 1.30 else 'A'), cad=(0, -.010 - .035*an - .050*ab, -.012*an), cadg=(6*an + 20*ab, -5*an + 12*at, 0), pecho=(10*an + 17*ab + 1.5*tm, 6*(1 - at) + 34*at, -4*(1 - at) - 4*at), cab=(6*an - 18*ab + 2*tm, -4 + 62*at, 5 + 4*tm),
              ceno=(22*(an + ab), 22*(an + ab)), parp=(.12*an + .55*imp, .12*an + .55*imp), bajo=(.45*an + .4*ab,)*2, mira=(14*at, 0), cejas=((-.008*(an + ab), 22*(an + ab)),)*2, boca=10*an + 16*ab, orejas=((22*(an + ab), 10),)*2, gorro=(0, 0, 0, .03*math.sin(math.pi*s1)),
              cola=dict(forma=lambda k: (0, el*(.90 + .14*k) + (10*k if t < .5 else 0)), peso=w, en='Cuerpo', onda=2, fase=t), colaf=fz, choque=.30*(1 - pulso(t, .27, .32, 1.1, 1.2)), esponja=1 + .10*w, fx=base, respira=.4)

T_RES, T_RES_TIRO = 1.75, .94
def p_resorterazo(t):
    """Resorterazo: la cola sostiene la bellota, carga una de la bandolera, cierra un ojo, saca la lengua, tiembla y suelta."""
    en = pulso(t, .02, .34, 1.32, 1.68); tir = float(ks(t, (.34, 0), (.68, 1, 'd'), (.94, 1.06), (.965, -.35), (1.03, .16), (1.09, 0))); te = temb(t, 15)*pulso(t, .62, .74, .93, .94); ret = float(ks(t, (.94, 0), (.99, 1, 'd'), (1.30, 0))); fi = pulso(t, 1.12, 1.22, 1.34, 1.50); A = apunta(tira=min(1, max(0, tir)), tie=.003*te); mu = agarra('D', (.060, .405, .185), (-.7, .1, .7), (-.5, 0, -1)); suel = agarra('D', (.215, .560, -.030), (.4, .7, .2), (.2, .2, 1), 'cuerpo', (1, .2, -.6))
    fest = agarra('D', (.215, .560 - .05*math.sin(TAU*5*t), .150), (0, 1, .1), (-1, 0, 0)); fx = {}; tv = (t - .945)/.24
    if .22 < t < .945:
        def fx(e): return dict(FxBel0=dict(p=e.pos['ManoD'] + e.W['ManoD'] @ V(-.030, .004, .052), g=e.W['ManoD'], s=.92*lim((t - .22)*12)))
    elif 0 <= tv < 1: z = .36 + 2.0*tv; q = V(-.030, .575 + .03*math.sin(math.pi*tv), z); fx = {'FxBel0': dict(p=q, g=(0, 0, 900*tv), s=.95), 'FxEstela': dict(p=q - V(0, 0, .05), s=np.array([1.2, 1.2, 1.35])*lim(tv*5)*1.0)}
    elif 1 <= tv < 3.2: q = V(-.030, .575, 2.36); fx = {**estrella(t, 1.185, q, 0, 1.7, .28), **estrella(t, 1.21, q + V(.16, .14, 0), 1, .8, .25), **polvo(t, 1.185, q, 0, 6, .30, .8, .5, .0)}
    if .94 < t < 1.12 and isinstance(fx, dict): fx.update(polvo(t, .94, (-.03, .58, .44), 0, 0)); fx.update(estrella(t, .94, (-.03, .575, .46), 2, .9, .14))
    if PARA_JUEGO and t >= .945: fx = estrella(t, .94, (-.03, .575, .46), 2, .9, .14)
    I = cadena(t, M_HONDA, (.02, .32, A['manos']['I']), (1.34, 1.66, M_HONDA)); D = cadena(t, M_ABRAZO, (.10, .24, mu), (.27, .40, A['manos']['D'])) if t < .94 else cadena(t, A['manos']['D'], (.94, 1.00, suel), (1.10, 1.22, fest), (1.40, 1.66, M_ABRAZO))
    m = lambda a, b: tuple(np.asarray(a, float)*(1 - en) + np.asarray(b, float)*en); oj = pulso(t, .40, .52, .95, 1.02); P_ = {l: {k: (QUIETA['pies'][l][k]*(1 - en) + A['pies'][l][k]*en if k != 'en' else 'mundo') for k in QUIETA['pies'][l]} for l in 'DI'}
    return q_(manos=dict(D=D, I=I), bellota=cadena(t, ABRAZO, (.02, .30, EN_COLA), (1.36, 1.68, ABRAZO)), tiro=(lim(max(0, tir)*3) if t < .945 else 0.0, lugar('D', (-.022, 0, .026))) if t < .945 else None, pies=P_, cad=m(QUIETA['cad'], (.004, -.018 - .006*te, -.020*lim(tir) - .030*ret)), cadg=m(QUIETA['cadg'], (2 - 5*ret, 20, 2)), pecho=m(QUIETA['pecho'], (1 - 4*lim(tir) - 10*ret + .5*te, 23, -3)),
              cab=m(QUIETA['cab'], (5 - 9*ret, -40, 9*oj + .8*te)), parp=(.05*oj + .6*campana(t, .97, .05), 1.0*oj), bajo=(.25*oj, .8*oj), ceno=(9*en*(1 - fi), 0), cejas=((.012*oj + .012*fi, -8*fi), (-.012*oj + .012*fi, 14*oj - 8*fi)), lengua=oj, boca=5*oj + 14*ret + 15*fi, feliz=(1.0 if 1.16 < t < 1.52 else 0.0,)*2, orejas=((26*ret + 8*oj, 0),)*2,
              cola=cola_arriba(pulso(t, .0, .28, 1.4, 1.75), 2, t), colaf=1.4, fx=fx, respira=.7*pulso(t, .5, .7, .93, .95))


T_RAF, RAF0, RAF1, RAF_N = 3.1, 1.36, .135, 6          # primer disparo, cada cuánto y cuántos
def p_rafaga(t):
    """Ráfaga de cachetes: se atraganta de bellotas a dos manos, se infla, se aprieta los cachetes y las escupe una tras otra."""
    me = [(.36, 1), (.53, -1), (.70, 1), (.87, -1)]; ll = pulso(t, .20, .34, .92, 1.02); inf = pulso(t, .98, 1.18, RAF0 - .06, RAF0 + .02); fin = RAF0 + RAF1*RAF_N; dis = pulso(t, RAF0 - .08, RAF0 - .01, fin - .04, fin + .10); g = max([campana(t, RAF0 + RAF1*i + .022, .055) for i in range(RAF_N)] + [0]); tos = campana(t, fin + .17, .09); lim_ = pulso(t, fin + .34, fin + .46, fin + .66, fin + .78); fr = math.sin(TAU*3.6*t)
    kc = [(0, 1.0), (.30, 1.0)]
    for i, (a, _) in enumerate(me): kc += [(a, 1.0 + .15*i), (a + .06, 1.0 + .15*(i + 1) + .04, 'd'), (a + .12, 1.0 + .15*(i + 1))]
    kc += [(1.0, 1.60), (1.22, 1.78, 'd'), (RAF0, 1.74)]
    for i in range(RAF_N): kc += [(RAF0 + RAF1*i + .05, 1.74 - .125*(i + 1), 'd'), (RAF0 + RAF1*(i + 1) - .01, 1.74 - .125*(i + 1) + .03)]
    kc += [(fin + .1, 1.0)]; ca = float(ks(t, *kc)) + .03*temb(t, 14)*inf; bolsa = dict(D=agarra('D', (.205, .330, .100), (0, -1, .2), (-.3, 0, -1)), I=agarra('I', (-.020, .395, .200), (.6, .1, .7), (.3, 0, -1))); boca_ = lambda s: agarra('D' if s > 0 else 'I', (s*.030, .572, .275), (-s*.35, .45, .8), (-s*.3, .1, -1), 'cabeza', (1, -.7, 0)); apr = lambda s: agarra('D' if s > 0 else 'I', (s*(.150 + .118*ca - .035*g), .588, .160), (-s*.30, .55, .75), (-s, -.05, -.10), 'cabeza', (1, -.35, -.4))
    def mano_(l):
        s_ = 1 if l == 'D' else -1; p0 = M_ABRAZO if s_ > 0 else M_HONDA; pasos = [(.14, .28, bolsa[l])] if s_ > 0 else [(.02, .16, AL_CINTO), (.24, .40, bolsa[l])]
        for a, q in me:
            if q == s_: pasos += [(a - .10, a - .01, boca_(s_)), (a + .03, a + .13, bolsa[l])]
        pasos = [p for p in pasos if True]; pasos.append((1.02, 1.20, apr(s_))); pasos += [(fin + .28, fin + .44, M_ABRAZO)] if s_ > 0 else [(fin + .28, fin + .42, agarra('I', (-.010 + .030*fr*lim_, .575, .285), (.95, .2, 0), (0, 0, -1), 'cabeza', (1, -.6, .2))), (fin + .70, fin + .82, AL_CINTO), (fin + .88, fin + 1.05, M_HONDA)]
        return cadena(t, p0, *pasos)
    def fx(e):
        o = {}; R, F = e._en('cabeza'); b = F(V(0, .574, .262))
        for i, (a, q) in enumerate(me):
            if a - .20 < t < a + .02: l = 'D' if q > 0 else 'I'; o[f'FxBel{i}'] = dict(p=e.pos['Mano' + l] + e.W['Mano' + l] @ V(-q*.045, 0, .050), g=e.W['Mano' + l], s=.95*lim((t - a + .20)*20))
        for i in range(RAF_N):
            u = (t - RAF0 - RAF1*i)/.26
            if 0 <= u < 1 and not PARA_JUEGO: d = V(.10*math.sin(i*2.4), .03*math.cos(i*1.7), 0); q = V(0, .575, .40) + V(d[0]*u, d[1]*u + .04*math.sin(math.pi*u), 2.0*u); o[f'FxBel{i}'] = dict(p=q, g=(700*u, 0, 300*u + 60*i), s=.95*lim((1 - u)*8)); o['FxEstela'] = dict(p=q - V(0, 0, .04), s=np.array([1.0, 1.0, .80])*lim(u*5)*lim((1 - u)*6))
            o.update(estrella(t, RAF0 + RAF1*i, V(0, .575, .42), i % 2, .75, .11)); o.update({} if PARA_JUEGO else estrella(t, RAF0 + RAF1*i + .25, V(.10*math.sin(i*2.4), .575, 2.42), 2, 1.15, .13))
        o.update(polvo(t, fin + .15, b + V(0, 0, .06), 0, 3, .22, .75, .45, .10, dire=(0, .25, 1)))
        u = t - fin - .24
        if 0 < u < .42: o['FxMiga0'] = dict(p=V(b[0], max(.012, b[1] - .02 - 4.5*u*u), b[2] + .03 + .10*u), g=(500*u, 0, 0), s=1.5)
        return o
    return q_(manos=dict(D=mano_('D'), I=mano_('I')), bellota=cadena(t, ABRAZO, (.02, .26, EN_COLA), (fin + .28, fin + .52, ABRAZO)), honda=honda(t, (.14, .20, CINTO), (fin + .82, fin + .88, HONDA_MANO)), cola=cola_arriba(pulso(t, .0, .26, fin + .3, fin + .6), 2 + 3*inf, t), colaf=1.4, esponja=1 + .22*inf + .12*dis,
              cad=(0, -.010 + .016*inf - .022*dis - .010*g, -.020*inf - .030*g*dis), cadg=(-4*inf + 6*dis - 5*g*dis, 0, 0), pecho=(3*ll - 14*inf + 12*dis - 9*g*dis + 9*tos, 0, 0), cab=(3*ll - 9*inf + 4*dis - 7*g*dis + 9*tos, 0, 3*fr*lim_), cabp=(0, 0, .020*dis - .020*g*dis), aplasta=1 + .04*inf - .03*g*dis, raiz=(0, 0, -.05*dis*lim((t - RAF0)*1.3)), pies=dict(D=pie(.030, 0, -.045*dis, 0, 16), I=pie(-.030, 0, .030*dis, 0, -16)),
              cach=(ca, ca), boca=22*sum(campana(t, a - .02, .07) for a, _ in me) + 3*inf + 20*g*dis + 6*dis + 18*tos, abre=1 + .08*ll + .12*inf, pup=1 - .25*ll - .45*inf, parp=(-.1*inf + .45*g*dis + .7*tos, -.1*inf + .45*g*dis + .7*tos), ceno=(20*dis, 20*dis), bajo=(.3*dis, .3*dis), mira=(0, -8*ll) if inf < .5 else ((-14, 0), (14, 0)), cejas=((.018*inf - .008*dis, -10*inf + 22*dis),)*2,
              feliz=(1.0 if fin + .40 < t < fin + .86 else 0.0,)*2, orejas=((-6*inf + 20*g*dis, 0),)*2, fx=fx, respira=1.0*inf + .3)

T_COL = 1.30
def giro_col(t): return float(ks(t, (0, 0), (.27, -42, 'd'), (.33, -40), (.74, 385, 's'), (.92, 360, 's'), (1.3, 360)))
def p_coletazo(t):
    """Coletazo: se enrosca, da una vuelta entera y barre todo a la redonda con la cola."""
    an = pulso(t, .02, .26, .32, .44); gi = pulso(t, .34, .42, .72, .88); y0 = giro_col(t); de = campana(t, .86, .12); w = pulso(t, .14, .34, .84, 1.12); fx = {}
    for i in range(8):          # el barrido se enciende por donde va pasando la punta
        ang = -30 + 45*i; tt = next((q/200 for q in range(66, 150) if giro_col(q/200) > ang + 20), 9); u = (t - tt)/.27
        fx.update(estela(i, u, (0, .27 + .05*math.sin(i*1.9), 0), (0, ang + 180 - 22, 0), 1.02, 2.2, 1))
    fx.update(polvo(t, .40, (0, 0, 0), 0, 6, .52, .80, .50))
    tl = 30*gi; P_ = lambda s: pie(s*.018, .010*gi, s*.012*(1 - gi), tl*(1 if s > 0 else .6), s*14, en='cuerpo')
    return q_(girar=(0, y0, 0), pies=dict(D=P_(1), I=P_(-1)), aplasta=1 - .07*an - .06*gi - .08*de, cad=(0, -.010 - .030*an - .035*gi - .020*de, 0), cadg=(4*gi, -5 - 14*an + 10*gi, 6*gi - 5*de), pecho=(8*an + 9*gi, 6 - 26*an + 22*gi, -4 + 9*gi - 6*de), cab=(-4*gi, -4 + 30*an + 24*gi, 5 - 8*gi + 8*de),
              manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (.04, .26, agarra('I', (-.060, .400, .240), (.9, 0, .5), (.4, 0, -1))), (.34, .48, agarra('I', (-.300, .455, .040), (-1, .15, .2), (.1, -1, 0))), (.84, 1.12, M_HONDA))), ceno=(18*(an + gi), 18*(an + gi)), parp=(.12*an + .20*gi, .12*an + .20*gi), cejas=((-.006, 18*(an + gi)),)*2, boca=8*an + 15*gi, orejas=((24*gi + 8*an, 10*gi),)*2,
              cola=dict(forma=lambda k: (30*an - 6*gi, 12 + 7*k), peso=w, en='Cuerpo', onda=0), colaf=1.4 + 1.6*gi, esponja=1 + .16*w, choque=.30*(1 - gi), fx=fx, mareo=0, pup=1 - .12*gi)

T_RUE = 1.9
def p_rueda(t):
    """Rueda como bellota: se hace un ovillo con la cola, da tres vueltas y se abre de un salto, algo mareada."""
    ov = pulso(t, .10, .28, 1.16, 1.32); gx = 1080*float(ks(t, (.16, 0), (.34, .14, 'a'), (1.10, .86, 'l'), (1.30, 1, 'd'))); s1 = lim((t - .08)/.24); s2 = lim((t - 1.10)/.30); y = .10*math.sin(math.pi*s1) + .20*math.sin(math.pi*s2) + ov*(.105 + .035*abs(math.sin(TAU*2.6*t))); ta = pulso(t, 1.40, 1.50, 1.72, 1.88); de = campana(t, 1.42, .08); ma = pulso(t, 1.36, 1.42, 1.74, 1.86); fx = {}
    for i, t0 in enumerate((.36, .62, .88)): fx.update(polvo(t, t0, (0, 0, -.22), i*2, 2, .26, .72, .42, .10, dire=(0, .35, -1)))
    fx.update(polvo(t, 1.41, (0, 0, 0), 0, 6, .32, .7) if t > 1.40 else {}); P_ = lambda s: pie(s*(.010 + .030*ta), .075*ov + .020*math.sin(math.pi*s2)*(1 - ov), .075*ov, -30*ov + 20*math.sin(math.pi*s2)*(1 - ov), s*(12 + 8*ta), en='cuerpo')
    return q_(raiz=(0, y, 0), girar=(gx, 0, 0), eje=(0, .400, .010), aplasta=1 - .08*campana(t, .06, .07) - .16*de + .06*math.sin(math.pi*s2), pies=dict(D=P_(1), I=P_(-1)), cad=(0, -.010 - .02*ov, 0), cadg=(-14*ov, 0, 0), pecho=(38*ov - 6*ta, 0, 4*ma*seno(t, .5)), cab=(34*ov - 6*ta, 0, 5 + 12*ma*seno(t, .5, .1)), cabp=(0, -.010*ov, .010*ov),
              manos=dict(D=cadena(t, M_ABRAZO, (.10, .26, M2['D']), (1.20, 1.36, agarra('D', (.265, .520, .110), (.5, .8, .3), (0, .3, 1))), (1.70, 1.88, M_ABRAZO)), I=cadena(t, M_HONDA, (.12, .28, agarra('I', (-.100, .330, .190), (.5, .2, .9), (.6, .2, -.8))), (1.20, 1.36, agarra('I', (-.275, .520, .110), (-.5, .8, .3), (1, 0, .2))), (1.70, 1.88, M_HONDA))),
              bellota=cadena(t, ABRAZO, (.10, .28, lugar('pecho', (.02, .345, .195))), (1.20, 1.36, lugar('D', (-.105, .02, .02))), (1.68, 1.88, ABRAZO)), carita='C' if .45 < t < 1.75 else 'A', feliz=(0, 0), parp=(.95*ov, .95*ov), mareo=0, mira=((22*ma*math.sin(t*16), 14*ma*math.cos(t*16)), (-22*ma*math.sin(t*16 + 1), 14*ma*math.cos(t*16 + 1))), boca=17*ta, lengua=ma*(t > 1.42), cejas=((.016*ma, -10*ma),)*2, orejas=((36*ov, 18*ov),)*2,
              cola=dict(forma=lambda k: (0, 84 + 176*k), peso=ov, en='Cadera', onda=0, suelo=1 - .45*ov), colaf=1.3 + 22*ov, choque=.27, esponja=1 + .06*ov, fx=fx, gorro=(0, 0, 0, 0))

T_ESD = 2.9
def p_escudo(t):
    """Se tapa con la cola: la hace paraguas, le rebotan tres golpes, espía con un ojo y la guarda de un latigazo."""
    G = (.62, .98, 1.34); en = pulso(t, .04, .30, 2.16, 2.36); g = max(campana(t, a + .04, .10) for a in G); es = pulso(t, 1.66, 1.80, 2.06, 2.18); or_ = pulso(t, 2.42, 2.56, 2.75, 2.9); fx = {}; N_ = V(0, 1.02, .04)
    for i, a in enumerate(G):
        u = (t - a + .30)/.30; o0 = V((-.55, .60, .05)[i], 1.75, 1.35); N1 = N_ + V((-.10, .12, 0)[i], (0, -.03, .02)[i], (.04, 0, .06)[i])
        if 0 <= u < 1: fx[f'FxBel{i}'] = dict(p=o0*(1 - u) + N1*u + V(0, .10*math.sin(math.pi*u), 0), g=(600*u, 0, 200*u), s=1.0)
        r = vuela(t, a, N1, ((-1.1, 1.3, .2)[i], 1.9, (1.0, .5, 1.6)[i]), giro_=(600, 100, 200))
        if r is not None and t < a + 1.3: fx[f'FxBel{i}'] = dict(p=r[0], g=r[1], s=lim((a + 1.3 - t)*6))
        fx.update(estrella(t, a, N1 + V(0, .03, .06), i, .95, .22))
    if PARA_JUEGO: fx = {}
    return q_(pies=dict(D=pie(.030*en + .016, 0, .024, 0, 18), I=pie(-.030*en - .022, 0, -.014, 0, -22)), aplasta=1 - .06*en - .07*g, cad=(.010*(1 - en) + .020*es, -.010 - .058*en - .016*g, .020*en), cadg=(9*en, -5*(1 - en), 3 + 5*es), pecho=(15*en + 5*g - 5*or_, 6 - 6*en + 8*es, -4 - 7*es), cab=(8*en + 6*g - 9*es - 7*or_, -4 + 20*es, 5 - 14*es), cabp=(0, -.018*en, .008*en),
              manos=dict(D=cadena(t, M_ABRAZO, (.06, .28, M2['D']), (2.30, 2.55, M_ABRAZO)), I=cadena(t, M_HONDA, (.08, .30, agarra('I', (-.125, .395, .205), (.5, .3, .9), (.7, 0, -.7))), (2.28, 2.52, M_HONDA))), bellota=cadena(t, ABRAZO, (.06, .28, lugar('pecho', (.035, .372, .198), (-4, 0, 4))), (2.28, 2.55, ABRAZO)), carita='B' if .2 < t < 2.2 else 'A',
              parp=(en*(.94 - .70*es) - .1*or_, en*.94), bajo=(en*(.5 + .1*es), en*.5), feliz=(1.0 if t > 2.44 and t < 2.8 else 0.0,)*2, mira=(10*es, 6*es), ceno=(-8*en*(1 - es), -8*en*(1 - es)), cejas=((.012*en + .012*es, -12*en), (.012*en, -12*en)), orejas=((26*en - 16*es, 14*en), (26*en, 14*en)), boca=6*g + 14*or_, lengua=0,
              cola=dict(forma=lambda k: (0, float(np.interp(k, (0, .28, .45, .60, .75, 1), (84, 88, 100, 132, 168, 196)))), peso=en, en='Cuerpo', onda=1.5, fase=t), colaf=1.2 + 2.2*en - 1.5*g, esponja=1 + .30*en, choque=.31, fx=fx, respira=.5)

T_LLU, LLU = 3.3, (1.50, 1.62, 1.72, 1.84, 1.95, 2.12)          # cuándo cae cada bellota
def sitio_lluvia(i): a = TAU*(i/5 + .07); return V(math.sin(a)*(.78 + .16*(i % 2)), 0, math.cos(a)*(.78 + .16*(i % 2)) + .10)
def p_lluvia(t):
    """Lluvia de bellotas: sacude la cola, salen volando, se afirma el casco y caen alrededor. La última le cae a ella."""
    ag = pulso(t, .04, .24, .98, 1.14); f = 6.4; sh = math.sin(TAU*f*t)*pulso(t, .26, .36, .92, 1.0); mir = pulso(t, 1.04, 1.18, 1.42, 1.50); ta = pulso(t, 1.42, 1.54, 2.24, 2.44); toc = campana(t, 2.15, .09); ay = pulso(t, 2.14, 2.20, 2.62, 2.78); ri = pulso(t, 2.66, 2.80, 3.06, 3.24); fx = {}
    for i, tc in enumerate(LLU):
        if PARA_JUEGO and i < 5: continue
        ts = .38 + .095*i; fin_ = sitio_lluvia(i) + V(0, .05, 0) if i < 5 else V(.02, 1.02, .06); p0 = V(.05*math.sin(i*2.1), .86, -.36); u = (t - ts)/(tc - ts); H = 2.55 - .06*i
        if 0 <= u < 1: q = p0*(1 - u) + fin_*u; q[1] += (H - 1.0)*4*u*(1 - u); fx[f'FxBel{i}'] = dict(p=q, g=(700*u, 90*i, 260*u), s=1.25*lim(u*12))
        elif u >= 1:
            v = V(0, 1.5, 0) + uni(V(fin_[0], 0, fin_[2]))*.5 if i < 5 else V(.75, 1.5, .55); r = vuela(t, tc, fin_, v, giro_=(400, 60, 90)); fx[f'FxBel{i}'] = dict(p=r[0], g=r[1] @ giro(700, 90*i, 260), s=1.25*lim((3.15 - t)*7))
        if i < 5 and tc <= t < tc + .45: fx.update({k: v for k, v in polvo(t, tc, fin_ - V(0, .04, 0), i, 1, .10, .95, .42, .12).items()}); fx.update(estrella(t, tc, fin_ + V(0, .06, .03), i % 3, .95, .20))
    fx.update(estrella(t, 2.12, V(.02, 1.06, .10), 0, 1.3, .30))
    ca_ = agarra('I', (-.205, .752, .105), (.35, .85, .25), (1, -.2, -.3), 'cabeza', (1, .1, .2))
    return q_(pies=dict(D=pie(.022, 0, .024, 0, 18), I=pie(-.030, 0, -.014, 0, -22)), aplasta=1 - .05*ag - .16*toc, cad=(.010 + .010*sh, -.010 - .045*ag - .030*ta - .025*toc, .020*ag), cadg=(20*ag + 4*ta, -5 + 10*sh, 3 + 5*sh), pecho=(16*ag - 6*mir + 8*ta - 6*ri, 6 - 10*sh, -4 - 4*sh), cab=(-14*ag - 26*mir + 9*ta + 9*toc - 5*ri, -4 - 4*sh, 5 + 5*ri*seno(t, .25)),
              cabp=(0, -.018*ta - .02*toc, 0), manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (1.16, 1.24, AL_CINTO), (1.32, 1.50, ca_), (2.62, 2.80, AL_CINTO), (2.88, 3.12, M_HONDA))), honda=honda(t, (1.22, 1.28, CINTO), (2.80, 2.86, HONDA_MANO)), mira=(0, 20*mir), abre=1 + .12*mir + .04*ay, pup=1 - .40*mir, parp=(.80*ta*(1 - ay) + .85*toc, .80*ta*(1 - ay) + .85*toc), bajo=(.5*ta*(1 - ay) + .5*ay,)*2,
              mareo=0, ceno=(-9*ta + 14*ag, -9*ta + 14*ag), feliz=(1.0 if 2.76 < t < 3.18 else 0.0,)*2, cejas=((.020*mir + .010*ta - .006*ay, -12*mir - 12*ta + 10*ag),)*2, boca=7*ag + 14*mir + 9*ay + 13*ri, lengua=.95*ay*(1 - ri), cach=(1 + .06*ri, 1 + .06*ri), orejas=((20*ta + 8*sh - 8*mir, 14*ta), (20*ta - 8*sh - 8*mir, 14*ta)), gorro=(0, -.012*toc, 0, 0), gorrog=(3*ta + 9*toc, 0, 7*pulso(t, 2.12, 2.16, 3.0, 3.2)),
              cola=dict(sube=14*ag - 6*ta, lado=24*sh, onda=4, fase=t*.8, tuerce=2*sh), esponja=1 + .32*ag, colaf=1 + 1.0*ag, fx=fx, bicho=dict(dt=(0, 0, 0)), gusano=pulso(t, 2.20, 2.34, 2.9, 3.05))


# ------------------------------------------------------------------------------ esconderse y esquivar
T_HOY = 2.9; ENTERRADA = dict(raiz=(0, -.47, .290), girar=(92, 0, 0), eje=(0, .25, 0)); HOYO2 = V(0, 0, .245)
def cola_parada(t, w=1.0, miedo=1.0, busca=0.0): return dict(forma=lambda k: (0, 90 - busca*30*k*k + miedo*(2.2*temb(t, 11)*k + 7*math.sin(TAU*(t*1.25 - k*.5))*k)), peso=w, en=None, onda=0)
def p_se_esconde(t):
    """Se esconde... pero se le ve la cola: cava a toda velocidad, se tira de cabeza y la cola queda afuera, tiritando."""
    f = 7.0; cava = pulso(t, .16, .24, .62, .68); ba = pulso(t, .08, .24, .66, .74); a1 = TAU*f*t; u = lim((t - .68)/.30); den = sube(t, .70, .92); y = .26*math.sin(math.pi*min(1, u*1.15))*(u < .87)
    gx = 92*float(ks(u, (0, 0), (1, 1, 'a'))) if u < 1 else 92.0; R0 = np.array(ENTERRADA['raiz']); r = R0*float(ks(u, (0, 0), (.45, .10), (1, 1, 'a'))) + V(0, y, 0); E = V(0, .42, 0)*(1 - lim(u*3)) + V(*ENTERRADA['eje'])*lim(u*3)
    def m_(g): s_ = 1 if g == 'D' else -1; ph = a1 + (0 if s_ > 0 else math.pi); return agarra(g, (s_*.050, .050 + .070*max(0, math.sin(ph)), .280 - .080*math.cos(ph)), (-s_*.15, -.75, .5), (0, -.5, -1), 'mundo', (1, .1, -.5))
    zam = lambda g: agarra(g, ((.05 if g == 'D' else -.05), .78, .16), (0, 1, .1), (-1 if g == 'D' else 1, 0, 0), 'cuerpo', (1, .3, -.3)); fx = {'FxHoyo': dict(p=HOYO2, s=float(ks(t, (.16, .0), (.62, .95), (2.9, .95))))} if t > .17 else {}
    fx.update(tierra(t, .20, .72, HOYO2 + V(0, .06, -.02), (0, 1.9, -1.8))); fx.update(tierra(t, .90, 1.0, HOYO2 + V(0, .05, 0), (0, 2.4, 0)) if t > .88 else {}); fx.update(polvo(t, .93, HOYO2, 0, 6, .36, .95))
    P_ = lambda s: pie(s*.030*ba + s*.012, .02*u, 0, 30*ba + 30*u, s*14, en='mundo' if u <= 0 else 'cuerpo'); bus = pulso(t, 1.70, 1.85, 2.35, 2.50)*math.sin(TAU*.8*(t - 1.7))
    return q_(raiz=tuple(r), girar=(gx, 0, 0), eje=tuple(E), pies=dict(D=P_(1), I=P_(-1)), cad=(0, -.010 - .085*ba, -.035*ba), cadg=(17*ba, 0, 0), pecho=(1 + 31*ba, 5*math.sin(a1)*cava, 6*math.sin(a1)*cava), cab=(-15*ba + 12*u, 8*temb(t, 3)*cava, 4), abre=1 + .07*ba, pup=1 - .35*ba, boca=6*ba, lengua=0, cejas=((.018, -14),)*2, orejas=((10, 0),)*2,
              manos=dict(D=cadena(t, M_ABRAZO, (.06, .18, m_('D')), (.66, .76, zam('D'))), I=cadena(t, M_HONDA, (.0, .08, AL_CINTO), (.10, .20, m_('I')), (.66, .76, zam('I')))), honda=honda(t, (.05, .10, CINTO)), bellota=cadena(t, ABRAZO, (.04, .20, EN_COLA), (.60, .78, lugar('pecho', (0, .40, .22)))),
              cola=(cola_parada(t, 1.0, 1.0 - .6*pulso(t, 1.6, 1.75, 2.4, 2.6), 0) | dict(tuerce=0)) if t > .82 else dict(cola_arriba(1 - ba*0, 3) if t < .6 else {}, forma=lambda k: (0, 90), peso=sube(t, .68, .82), en=None), colaf=1.3 + .8*den, esponja=1 + .10*den, choque=0.0 if t > .66 else .30, fx=fx, gorro=(0, 0, 0, 0), final=None if t < 1.7 else (lambda e, o, b=bus: None))

T_SAL = 1.65
def p_sale(t):
    """Sale del hoyo: la cola se pone tensa, salta para afuera dando una vuelta y se sacude la tierra."""
    u = lim((t - .30)/.46); te = pulso(t, .02, .22, .28, .34); R0 = np.array(ENTERRADA['raiz']); r = R0*(1 - suave(lim(u*1.35))) + V(0, .62*math.sin(math.pi*u)**.9*(u > 0)*(u < 1), 0); gx = 92 + (360 - 92)*float(ks(u, (0, 0), (.2, .06), (1, 1, 'l'))); de = campana(t, .79, .09); sa = pulso(t, .92, 1.0, 1.26, 1.36); f = 7.5; sh = math.sin(TAU*f*t)*sa; ta = pulso(t, 1.30, 1.40, 1.58, 1.65); du = 1 - lim(u*1.5)
    fx = {}
    if t < .62: fx['FxHoyo'] = dict(p=HOYO2, s=.95*(1 - sube(t, .45, .62)))
    fx.update(tierra(t, .30, .40, HOYO2 + V(0, .06, 0), (0, 2.6, 0)) if t > .29 else {}); fx.update(polvo(t, .30, HOYO2, 0, 6, .40, 1.0)); fx.update(polvo(t, .77, (0, 0, 0), 0, 6, .32, .75) if t >= .77 else {}); fx.update({k: v for k, v in tierra(t, .94, 1.26, (0, .85, .05), (0, .6, .1)).items()} if t > .9 else {})
    P_ = lambda s: pie(s*(.014 + .02*sa), .060*math.sin(math.pi*u)*(u < 1), 0, 30*math.sin(math.pi*u), s*14, en='cuerpo'); zam = lambda g: agarra(g, ((.05 if g == 'D' else -.05), .70, .20), (0, 1, .1), (-1 if g == 'D' else 1, 0, 0), 'cuerpo', (1, .3, -.3))
    return q_(raiz=tuple(r), girar=(gx if u < 1 else 0, 0, 0), eje=tuple(V(*ENTERRADA['eje'])*du + V(0, .42, 0)*(1 - du)), aplasta=1 + .08*math.sin(math.pi*u)*(u < 1) - .17*de, pies=dict(D=P_(1), I=P_(-1)), cad=(0, -.010 - .030*de - .018*sa, 0), cadg=(4*sa, 7*sh, 0), pecho=(8*sa + 4*de, -11*math.sin(TAU*f*(t - .02))*sa, 6*sh), cab=(6*sa - 5*ta, 24*math.sin(TAU*f*(t - .035))*sa, 5 + 15*math.sin(TAU*f*(t + .01))*sa),
              parp=(lim(sa*1.4),)*2, bajo=(.6*sa,)*2, feliz=(1.0 if t > 1.36 and t < 1.6 else 0.0,)*2, boca=5*sa + 15*ta + 8*math.sin(math.pi*u)*(u < 1), orejas=((14*sh, 12*sa), (-14*sh, 12*sa)), cach=(1 + .08*sh, 1 - .08*sh), manos=dict(D=cadena(t, zam('D'), (.52, .74, M_ABRAZO)), I=cadena(t, zam('I'), (.50, .66, AL_CINTO), (.78, .96, M_HONDA))), honda=honda(t, (-1, -.9, CINTO), (.70, .78, HONDA_MANO)), bellota=cadena(t, lugar('pecho', (0, .40, .22)), (.52, .74, ABRAZO)),
              cola=cola_parada(t, 1 - sube(t, .34, .56), 1 - te) | dict(lado=16*sh, onda=4*(t > .6), fase=t), colaf=1.4 + 2*te, esponja=1.10 + .20*te - .10*sube(t, .5, .8) + .10*sa, choque=0.0 if t < .60 else .30, fx=fx)

T_VOL = 1.10
def p_voltereta(t):
    """Voltereta hacia atrás para esquivar: se agacha, da una vuelta entera hecha un ovillo y cae plantada."""
    an = pulso(t, .02, .16, .18, .26); u = lim((t - .19)/.52); y = .56*4*u*(1 - u); gx = -360*float(ks(u, (0, 0), (.14, .04), (.86, .95, 'l'), (1, 1))); tu = pulso(t, .24, .34, .54, .66); de = campana(t, .76, .10); fx = polvo(t, .20, (0, 0, .05), 0, 3, .24, .65); fx.update(polvo(t, .71, (0, 0, 0), 0, 6, .32, .75) if t >= .71 else {}); z = -.10*math.sin(math.pi*u)
    P_ = lambda s: pie(s*.014, .105*tu + .01*math.sin(math.pi*u), .055*tu, 40*math.sin(math.pi*u)*(1 - tu) - 24*tu, s*14, en='cuerpo')
    return q_(raiz=(0, y, z), girar=(gx, 0, 0), eje=(0, .40, 0), aplasta=1 - .12*an + .10*math.sin(math.pi*lim(u*3)) - .17*de, pies=dict(D=P_(1), I=P_(-1)), cad=(.010*(1 - tu), -.010 - .055*an - .040*de, -.020*an), cadg=(8*an - 6*tu + 6*de, -5*(1 - tu), 3*(1 - tu)), pecho=(12*an + 26*tu + 10*de, 6*(1 - tu), -4*(1 - tu)), cab=(-6*an + 20*tu - 8*de, -4, 5*(1 - tu)), parp=(.25*tu + .35*de,)*2, ceno=(14*(an + tu + de),)*2, cejas=((-.004, 14*(an + tu + de)),)*2,
              boca=8*de, orejas=((20*tu + 10*an, 6*tu),)*2, manos=dict(D=cadena(t, M_ABRAZO, (.20, .32, M2['D']), (.58, .74, M_ABRAZO)), I=cadena(t, M_HONDA, (.04, .16, agarra('I', (-.270, .340, -.020), (-.3, -.5, -.6), (1, 0, 0))), (.22, .34, agarra('I', (-.170, .350, .200), (.4, .1, .9), (1, 0, -.3))), (.60, .80, agarra('I', (-.310, .460, .060), (-.7, .3, .4), (1, 0, .3))), (.88, 1.06, M_HONDA))), bellota=cadena(t, ABRAZO, (.20, .32, lugar('pecho', (.055, .385, .195))), (.58, .74, ABRAZO)),
              cola=dict(sube=10*an + 16*tu, enrolla=9*tu, onda=3), colaf=1.1 + .5*tu, fx=fx)


# ------------------------------------------------------------------------------ recibir
T_GOL = .75
def p_golpe(t):
    """Le pegan: se le va la cabeza, se le salta una bellota del cachete y vuelve con cara de pocos amigos."""
    g = float(ks(t, (0, 0), (.05, 1, 'd'), (.12, .92), (.34, -.10), (.48, 0))); en = pulso(t, .26, .36, .58, .75); fx = estrella(t, 0.0, (-.17, .66, .22), 0, 1.35, .24); fx.update(estrella(t, .03, (-.26, .78, .16), 1, .7, .20)); r = vuela(t, .04, (0, .575, .25), (.75, 1.35, .95), giro_=(700, 200, 0))
    if r is not None and t < .72: fx['FxBel0'] = dict(p=r[0], g=r[1], s=lim((.72 - t)*9))
    return q_(raiz=(.03*g, 0, -.055*g), aplasta=1 - .05*g, cad=(.010 + .022*g, -.010 - .016*g, -.012*g), cadg=(-4*g, -5 + 8*g, 3 - 4*g), pecho=(1 - 9*g + 5*en, 6 + 16*g, -4 - 7*g), cab=(-10*g + 5*en, -4 + 30*g - 6*en, 5 - 22*g), parp=(lim(1.2*g) + .15*en, lim(1.2*g) + .22*en), bajo=(.6*lim(g) + .3*en,)*2, ceno=(20*en, 20*en), cejas=((.010*g - .008*en, -10*g + 20*en),)*2, boca=24*lim(g) + 5*en, cach=(1 + .16*g, 1 - .10*g),
              orejas=((22*g + 8*en, 10*g),)*2, manos=dict(D=M_ABRAZO, I=cadena(t, agarra('I', (-.262, .352, .128), (-.20, .10, 1), (1, .10, .15)), (.0, .07, agarra('I', (-.310, .440, .090), (-.6, .5, .5), (1, .1, .2))), (.22, .48, M_HONDA))), carita='B' if t < .45 else 'A', cola=dict(onda=3, sube=-10*g, lado=-8*g), esponja=1 + .18*lim(g), gorro=(0, 0, 0, .03*lim(g)), gorrog=(0, 0, 10*g), fx=fx)

T_FUE = 2.75
def p_golpe_fuerte(t):
    """Le pegan fuerte: sale volando, cae sentada con el casco en los ojos y se le desparrama el bolso. Se levanta el casco y se para furiosa."""
    v = lim((t - .03)/.36); y = .20*4*v*(1 - v); sen = pulso(t, .12, .36, 2.02, 2.20); re = campana(t, .44, .09); cu = pulso(t, .34, .42, 1.26, 1.44); al = pulso(t, 1.06, 1.24, 1.62, 1.80); fu = pulso(t, 1.44, 1.60, 2.45, 2.75); br = pulso(t, 2.02, 2.10, 2.22, 2.32); at = pulso(t, .0, .06, .30, .40); mr = pulso(t, .46, .56, 1.10, 1.24); vb = lim((t - 2.06)/.24); yb = .10*4*vb*(1 - vb); de = campana(t, 2.32, .08); z = -.34*float(ks(t, (.03, 0), (.39, 1, 'd'), (2.06, 1), (2.30, 0)))
    fx = estrella(t, 0.0, (0, .44, .26), 0, 1.9, .28); fx.update(estrella(t, .03, (.18, .58, .22), 1, .9, .24)); fx.update(estrella(t, .05, (-.19, .54, .20), 2, .8, .24)); fx.update(polvo(t, .40, (0, 0, -.34), 0, 6, .36, .85))
    for i in range(5):
        r = vuela(t, .05 + .02*i, (.17, .30, .0), ((.7, 1.1, -.2, .5, -.9)[i], (2.1, 1.7, 2.4, 2.7, 2.0)[i], (.9, -.1, 1.2, .3, .6)[i]), giro_=(500 + 60*i, 120, 90*i))
        if r is not None: fx[f'FxBel{i}'] = dict(p=r[0], g=r[1], s=lim((2.30 - t)*5))
    P_ = lambda s: pie(s*(.014 + .030*sen), (.030 + .07*at)*sen + yb, .178*sen + z, -56*sen + 26*br, s*(14 + 14*sen))
    lev = agarra('I', (-.135, .660 + .125*al, .262 - .040*al), (.55, .80, .1), (.5, -.1, -1), 'cabeza', (1, -.2, .2))
    return q_(raiz=(0, y + yb, z), aplasta=1 - .15*re - .10*de, pies=dict(D=P_(1), I=P_(-1)), cad=(.010*(1 - sen), -.010 - .118*sen, -.020*sen), cadg=(-13*sen - 16*at, -5*(1 - sen), 3*(1 - sen)), pecho=(1 - 14*at + 11*sen*(1 - at) + 7*re, 6*(1 - sen), -4*(1 - sen) + 3*mr*seno(t, .5)), cab=(-14*at + 8*re + 6*mr + 5*fu, -4*(1 - mr) + 8*mr*seno(t, .55), 5 + 7*mr*seno(t, .55, .2) - 6*al),
              gorro=(.010*cu, -.100*cu*(1 - .96*al), .118*cu*(1 - .86*al), .05*at), gorrog=(36*cu*(1 - .95*al), 0, 8*mr*seno(t, .5) - 12*al), gorros=1 + .30*cu*(1 - .9*al), abre=1 + .06*al, parp=(1.0*at + .55*mr + .18*fu, 1.0*at + .55*mr + .18*fu), bajo=(.35*fu, .35*fu), ceno=(24*fu, 24*fu), cejas=((.018*at - .010*fu, -14*at + 24*fu),)*2, mira=(6*al*(1 - fu), -4*al), boca=24*at + 6*mr + 9*fu, cach=(1 + .14*at + .10*fu*campana(t, 1.72, .2), 1 + .14*at + .10*fu*campana(t, 1.72, .2)), orejas=((26*at + 22*sen, 16*sen), (26*at + 22*sen, 16*sen)),
              manos=dict(D=M_ABRAZO, I=cadena(t, M_HONDA, (.0, .10, agarra('I', (-.290, .520, .160), (-.4, .8, .4), (1, .1, .2))), (.34, .50, agarra('I', (-.285, .245, .060), (-.5, -.5, .6), (.3, -1, .2))), (.92, 1.12, lev), (1.72, 1.95, M_HONDA))), honda=honda(t, (.84, .92, CINTO), (1.90, 1.96, HONDA_MANO)), bellota=lugar('pecho', (.158, .392 + .02*at, .172), (6, 16, -8)), carita='B' if t < .42 else ('C' if t < 1.5 else 'A'), gusano=pulso(t, .70, .84, 1.5, 1.65),
              cola=dict(onda=3, fase=t*.8, sube=-10*at - 26*sen, enrolla=6*sen), esponja=1 + .20*at + .24*fu, colaf=1 - .3*at, fx=fx, bicho=dict(dt=(0, 0, 0)))

T_ATU = 2.4
def p_aturdida(t):
    """Aturdida: los ojos en espiral, la lengua afuera, se bambolea y le dan vueltas las estrellas con la mariquita."""
    a = TAU*t/T_ATU; c1, s1 = math.cos(a), math.sin(a)
    def fx(e):
        R, F = e._en('cabeza'); c = F(V(0, 1.06, .0)); o = {}
        for i in range(3): b = 2*a + TAU*(i + 1)/4; o[f'FxEstrella{i}'] = dict(p=c + V(.27*math.sin(b), .030*math.sin(b*1 + .8), .27*math.cos(b)), g=(0, math.degrees(b)*0, 40*math.sin(b)), s=.60 + .10*math.sin(3*a + i*2))
        return o
    b = 2*a; mq = lambda: lugar('cabeza', (.27*math.sin(b), 1.075 + .03*math.sin(b + .8), .27*math.cos(b)), (0, math.degrees(b) + 90, 16))
    return q_(pies=dict(D=pie(.030, 0, .010, 10*max(0, -s1), 18), I=pie(-.030, 0, .010, 10*max(0, s1), -18)), cad=(.036*s1, -.026 + .008*math.cos(2*a), .024*c1), cadg=(4*c1, 0, -7*s1), pecho=(6 + 6*c1, 6*s1, 5*math.sin(a - .5)), cab=(5 + 9*math.cos(a - .7), 7*math.sin(a - .4), 13*math.sin(a - .9)), mareo=1.0, parp=(.12 + .05*s1, -.02), cejas=((.016, -14), (.006, 10)), boca=13 + 3*c1, lengua=1.0,
              orejas=((14 + 10*s1, 22), (14 - 10*s1, 16)), gorro=(0, -.006, .010, 0), gorrog=(5, 0, 11 + 4*s1), manos=dict(D=sobre('D', (.62, -.75, .10), (-.35, .1, 1)), I=agarra('I', (-.255 + .015*s1, .290, .060 + .02*c1), (-.25, -.95, .2), (1, -.1, .1))), bellota=lugar('pecho', (.165 + .008*s1, .335, .165), (8, 16, -16 + 6*s1)), carita='C', cola=dict(onda=9, fase=t/T_ATU, sube=-12, enrolla=3), colaf=.55,
              bicho=dict(p=mq(), w=1.0, ala=1.0), fx=fx, ritmo=dict(gusano=TAU*3/T_ATU, bandera=TAU*5/T_ATU, lengua=TAU*3/T_ATU, mareo=TAU*3/T_ATU), respira=.5 + .4*math.sin(2*a))

T_BAI, PUL = 4.2, .40
def p_baila(t):
    """Baila cuando gana: caderazos con la bellota en alto, vuelta, meneo de cola y pose final. El gusanito baila con ella."""
    b = t/PUL; a1 = pulso(t, .05, .30, 1.50, 1.62); a2 = pulso(t, 1.60, 1.70, 2.18, 2.32); a3 = pulso(t, 2.34, 2.46, 3.10, 3.20); sal = lim((t - 3.16)/.28); po = pulso(t, 3.20, 3.36, 3.92, 4.18); cd = math.sin(math.pi*b); lado = math.copysign(abs(cd)**.6, cd); reb = abs(math.sin(math.pi*b)); f3 = math.sin(TAU*b*1.25); gy = 360*float(ks(t, (1.60, 0), (2.22, 1, 's'))); y = .11*math.sin(math.pi*lim((t - 1.62)/.30)) + .10*math.sin(math.pi*lim((t - 1.94)/.28)) + .26*math.sin(math.pi*sal)*(sal < 1); de = campana(t, 3.47, .08); w = pulso(t, .02, .28, 3.95, 4.2)
    PA = agarra('D', (.292, .530 + .080*(reb*a1 + a3*abs(f3)) + .09*a2 + .130*po, .105), (.15, .15, 1), (-.25, 1, 0), 'pecho', (1, -.5, -.4)); PI_ = agarra('I', (-.290 - .015*lado*a1, .475 + .095*(1 - reb)*a1 + .075*a2 + .06*a3*f3 + .13*po, .110), (-.25, .35 + .5*po, 1), (1, .10, .15)); fx = {}
    for i, (t0, x) in enumerate(((.30, .32), (.95, -.34), (1.70, .36), (2.45, -.33), (3.1, .34))):
        u = (t - t0)/1.05
        if 0 < u < 1: fx[f'FxNota{i % 2}'] = dict(p=(x*(1 + .25*u) + .05*math.sin(u*8), .72 + .50*u, .16), g=(0, 0, 18*math.sin(u*9)), s=1.25*lim(u*6)*lim((1 - u)*4))
    fx.update(estrella(t, 3.42, (.36, .92, .16), 0, .9, .34)); fx.update(estrella(t, 3.50, (-.34, .98, .12), 1, .7, .30)); fx.update(polvo(t, 3.44, (0, 0, 0), 0, 6, .32, .7))
    P_ = lambda s: pie(s*(.022 + .016*po), y + .045*max(0, s*lado)*reb*a1, s*.012, 26*max(0, s*lado)*a1 + 22*abs(f3)*a3*.5*(1 if s*f3 > 0 else 0) + 30*math.sin(math.pi*sal)*(sal < 1), s*(14 + 6*po), en='cuerpo' if 0 < gy < 360 else 'mundo'); fe = 1.0 if .22 < t < 4.05 else 0.0
    if 0 < gy < 360: P_ = lambda s: pie(s*.018, .012, 0, 28, s*10, en='cuerpo')
    return q_(raiz=(0, y + .034*reb*a1, 0), girar=(0, gy if gy < 360 else 0, 0), aplasta=1 - .065*(1 - reb)*a1 + .05*math.sin(math.pi*sal)*(sal < 1) - .14*de, pies=dict(D=P_(1), I=P_(-1)), cad=(-.052*lado*a1 + .010*(1 - w), -.010 - .022*(1 - reb)*a1 - .034*a3 - .02*de, 0), cadg=(5*a3, -5*(1 - w) + 13*lado*a1 + 16*f3*a3, 13*lado*a1 + 3*(1 - w) - 5*po), pecho=(-4*a1 + 9*a3 - 7*po, 6*(1 - w) - 13*lado*a1 - 24*f3*a3, -17*lado*a1 - 4*(1 - w) + 6*po), cab=(-3*a1 - 4*po + 2*a3, -4*(1 - w) + 8*f3*a3, 5*(1 - w) + 16*lado*a1 + 12*a3*math.sin(TAU*b*.625) + 7*po),
              feliz=(fe, fe) if t < 3.50 or t > 3.86 else (0.0, 1.0), parp=(.05, .05), boca=10*a1*(.6 + .4*reb) + 16*a2 + 11*a3 + 19*po, lengua=0, cejas=((.012*w, -10*w),)*2, cach=(1 + .06*w, 1 + .06*w), orejas=((6*lado*a1 - 4*po, 4*reb), (-6*lado*a1 - 4*po, 4*reb)), manos=dict(D=cadena(t, M_ABRAZO, (.04, .26, PA), (3.94, 4.16, M_ABRAZO)), I=cadena(t, M_HONDA, (.04, .26, PI_), (3.94, 4.16, M_HONDA))), bellota=cadena(t, ABRAZO, (.04, .26, lugar('D', (-.100, .0, .006), (0, 8*lado*a1, 90 + 7*lado*a1))), (3.94, 4.16, ABRAZO)),
              cola=dict(onda=4, fase=b*.25, lado=-15*lado*a1 + 20*f3*a3, sube=8*a3 + 5*po, tuerce=-1.5*lado*a1), esponja=1 + .06*w + .12*a3 + .14*po, fx=fx, gusano=pulso(t, .42, .56, 3.9, 4.05), ritmo=dict(gusano=math.pi/PUL, bandera=11, lengua=9, mareo=7.5), respira=.4 + .4*reb, bicho=dict(dt=(0, .030*reb*w, 0), giro=20*lado))


# ------------------------------------------------------------------------------ caer
T_MUE, T_PISO = 3.5, 1.16
T_DRR = 2.4; R_DRR = dict(gusano=TAU*3/T_DRR, bandera=TAU*5/T_DRR, lengua=0.0, mareo=0.0)
def tirada(t):
    """Todo lo que queda desparramado: casco, resortera, bellota favorita y las de munición. Sirve también para «Derrotada»."""
    cas = cae(t, T_PISO - .03, (0, .40, -.62), (-.50, 2.1, -.55), (168, 40, 14), .070, 1.3, giro_=(420, 60, 120)); hon = cae(t, .62, (-.30, .62, .16), (-.85, 1.9, .95), (86, 28, 6), .030, 1.1, giro_=(500, 240, 60)); bel = cae(t, .80, (.24, .62, .10), (.42, 2.35, .55), (-12, -24, 20), .088, 1.5, giro_=(420, 30, 80), rebota=.50); B = {}
    for i in range(6):
        r = vuela(t, T_PISO + .012*i, (.10*math.sin(i*2.2), .14, -.10 + .06*math.cos(i*1.7)), ((.95, -.95, .55, -.35, 1.15, -1.25)[i], (2.3, 2.0, 2.8, 1.8, 1.6, 2.6)[i], (.70, .85, 1.20, 1.35, -.10, .20)[i]), giro_=(500 + 70*i, 150, 80*i), piso=.036)
        if r is not None: B[f'FxBel{i}'] = dict(p=r[0], g=r[1], s=1.0)
    return cas, hon, bel, B
def acostada(t, **k):
    """Postura final: de espaldas, brazos y patas abiertos, la cola enroscada en el piso, la cara hacia la cámara."""
    pt = k.pop('pata', 0.0); d = dict(raiz=(0, -.052, 0), girar=(-86, 10, 0), eje=(0, .235, -.012), pies=dict(D=pie(.040, .030, .030, 34, 26, en='cuerpo'), I=pie(-.045, .045 + .05*pt, .075 + .02*pt, 20 - 24*pt, -30, en='cuerpo')), cad=(0, 0, 0), cadg=(-6, 0, 0), pecho=(-4, 0, 3), cab=(4, -40, -15), equis=1.0, parp=(1, 1), boca=15, lengua=1.0, cejas=((.010, -16),)*2, orejas=((-10, 40), (-4, 30)), respira=0.0,
                      manos=dict(D=agarra('D', (.345, .500, -.095), (.8, .5, .15), (-.1, .1, 1), 'cuerpo', (.4, -1, .2)), I=agarra('I', (-.335, .440, -.100), (-.9, .2, .2), (.1, .1, 1), 'cuerpo', (.4, -1, .2))), cola=dict(forma=lambda k_: (-104 - 96*k_, 3 + 8*math.sin(math.pi*k_)), en=None, onda=0), colaf=2.0, choque=0.0, ritmo=R_DRR, honda=None, bellota=ABRAZO, carita='C'); d.update(k); return d
def pon_tirada(t): (cp, cR), (hp, hR), (bp, bR), B = tirada(t); return cp, cR, hp, hR, bp, bR, B
def mezcla_pose(A, B, w):
    """Mezcla números y tuplas de dos posturas (las manos y pies, por partes)."""
    o = dict(B)
    for n in ('raiz', 'girar', 'eje', 'cad', 'cadg', 'pecho', 'cab', 'parp', 'boca', 'respira', 'colaf', 'choque'):
        if n in A and n in B: o[n] = tuple(np.asarray(A[n], float)*(1 - w) + np.asarray(B[n], float)*w) if np.ndim(B[n]) else A[n]*(1 - w) + B[n]*w
    for n in ('cejas', 'orejas'): o[n] = tuple(tuple(np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w) for a, b in zip(A[n], B[n]))
    o['manos'] = {l: [(1 - w, A['manos'][l]), (w, B['manos'][l])] if not isinstance(A['manos'][l], list) else [(q[0]*(1 - w), q[1]) for q in A['manos'][l]] + [(w, B['manos'][l])] for l in 'DI'}; return o
def p_muerte(t):
    """Muere y desparrama todo: aguanta el golpe, gira tambaleándose, se le escapa la bellota y cae de espaldas. El gusanito saca bandera blanca."""
    g = float(ks(t, (0, 0), (.05, 1, 'd'), (.30, .55), (.70, .5))); ta = pulso(t, .12, .30, .95, 1.1); w = TAU*1.7*t; gy = float(ks(t, (.14, 0), (.92, 360, 's'))); al = sube(t, .74, .90); c = float(ks(t, (.88, 0), (T_PISO, 1, 'a'))); re = math.exp(-6.5*max(0, t - T_PISO))*abs(math.sin(TAU*1.9*max(0, t - T_PISO)))*(t > T_PISO); cp, cR, hp, hR, bp, bR, B = pon_tirada(t); fx = dict(B); fx.update(estrella(t, 0, (0, .50, .26), 0, 2.0, .28)); fx.update(estrella(t, .03, (.18, .66, .22), 1, .9, .24)); fx.update(estrella(t, .05, (-.18, .62, .2), 2, .8, .24)); fx.update(polvo(t, T_PISO, (0, .0, -.24), 0, 6, .46, 1.15))
    pasos_ = lambda s: pie(s*.022, .050*max(0, math.sin(w*1.5 + (0 if s > 0 else math.pi)))*ta, .030*math.sin(w*1.5 + (0 if s > 0 else math.pi))*ta, 20*max(0, math.sin(w*1.5 + (0 if s > 0 else math.pi)))*ta, s*16, en='cuerpo')
    A = q_(raiz=(.030*math.sin(w)*ta, 0, -.05*g), girar=(0, gy if gy < 360 else 0, 0), eje=(0, .235, -.012), pies=dict(D=pasos_(1), I=pasos_(-1)), cad=(.03*math.sin(w)*ta, -.018, .02*math.cos(w)*ta), cadg=(-8*g + 6*math.cos(w)*ta, 0, 9*math.sin(w)*ta), pecho=(-12*g + 9*math.cos(w + .6)*ta - 14*al, 8*math.sin(w)*ta, 9*math.sin(w - .7)*ta), cab=(-14*g + 10*math.cos(w + 1)*ta - 8*al, 20*g*(1 - ta) + 10*math.sin(w - .8)*ta, 5 + 14*math.sin(w - 1.1)*ta), parp=(.9*pulso(t, 0, .05, .16, .26),)*2, boca=22*g, respira=.2, colaf=.9, choque=.30, cejas=((.024, -16),)*2, orejas=((20*g, 12),)*2,
           manos=dict(D=cadena(t, M_ABRAZO, (.56, .74, agarra('D', (.265, .560, .150), (.4, .9, .3), (-.3, .2, 1)))), I=cadena(t, M_HONDA, (.05, .18, agarra('I', (-.300, .500 + .04*math.sin(w*2), .130), (-.6, .7, .4), (1, .1, .2))))))
    F = acostada(t); p = mezcla_pose(A, F, c) if c > 0 else A
    if c <= 0: p.update(abre=1 + .10*(1 - sube(t, .5, .8)), pup=.55, mareo=pulso(t, .34, .42, 9, 10), lengua=0.0, cola=dict(onda=8, fase=t*1.3, sube=-6*g, lado=16*math.sin(w)*ta))
    else:
        p.update(raiz=tuple(np.asarray(p['raiz']) + V(0, .055*re + .10*math.sin(math.pi*c)*(c < 1)*0, 0)), equis=1.0 if t > T_PISO - .04 else 0.0, mareo=0.0 if t > T_PISO - .04 else 1.0, lengua=sube(t, T_PISO, T_PISO + .08), abre=1.0, pup=1.0, parp=(sube(t, T_PISO - .08, T_PISO - .03),)*2, cola=dict(forma=F['cola']['forma'], peso=c, en=None, onda=0, sube=0), aplasta=1.0, ritmo=R_DRR)
        k = pulso(t, T_PISO, T_PISO + .10, T_PISO + .18, T_PISO + .62)          # al caer las patas se levantan y vuelven
        for l, s_ in (('D', 1), ('I', -1)): q = dict(F['pies'][l]); q0 = A['pies'][l]; p['pies'] = dict(p.get('pies', {})); p['pies'][l] = {n: (q0[n]*(1 - c) + q[n]*c if n != 'en' else 'cuerpo') for n in q}; p['pies'][l]['y'] += .035*k; p['pies'][l]['z'] += .16*k; p['pies'][l]['talon'] -= 40*k
        p['cab'] = tuple(np.asarray(p['cab']) + V(-9*re, 0, 0)); p['orejas'] = F['orejas'] if t > T_PISO + .1 else p['orejas']
    p['bellota'] = cadena(t, ABRAZO, (.56, .74, lugar('pecho', (.205, .590, .215), (0, 10, -20)))) if t < .80 else lugar('mundo', bp, bR); p['honda'] = None if t < .62 else lugar('mundo', hp, hR); p['casco'] = None if t < T_PISO - .03 else lugar('mundo', cp, cR); p['carita'] = 'B' if t < 1.55 else 'C'
    p['gorro'] = (0, 0, 0, .03*g); p['esponja'] = 1 + .2*g*(1 - c); p['gusano'] = sube(t, 2.30, 2.48); p['bandera'] = float(ks(t, (2.56, 0), (2.74, 1, 'r'))); p['bicho'] = vuelo_final(t); p['fx'] = fx; return con(QUIETA, **{k_: v for k_, v in p.items() if k_ in BASE or k_ == 'choque'})
def vuelo_final(t):
    """La mariquita se sale del casco y se le para en la guata."""
    F = lugar('pecho', (-.035, .385, .162), (-86, 40, 0)); a = lim((t - 1.40)/.95); q = V(-.05 - .35*math.sin(math.pi*a), .30 + .55*math.sin(math.pi*a**.8) + .05*a, -.70 + .62*a); L = cadena(t, lugar('mundo', q, (0, 40 + 200*a, 12)), (2.05, 2.35, F))
    return None if t < T_PISO - .03 else dict(p=L, w=sube(t, 1.36, 1.50) if t < 2.4 else 1.0, ala=pulso(t, 1.28, 1.38, 2.28, 2.36))
def p_derrotada(t):
    """Derrotada: no se mueve más que una pata que le tirita; el gusanito agita la bandera blanca."""
    cp, cR, hp, hR, bp, bR, B = pon_tirada(T_MUE); d = acostada(t, pata=.5*campana(t, .62, .07) + .7*campana(t, .80, .07) + .4*campana(t, .96, .06)); d.update(bellota=lugar('mundo', bp, bR), honda=lugar('mundo', hp, hR), casco=lugar('mundo', cp, cR), gusano=1.0, bandera=1.0, bicho=vuelo_final(T_MUE), fx=B); return con(QUIETA, **{k_: v for k_, v in d.items() if k_ in BASE or k_ == 'choque'})


# ------------------------------------------------------------------------------ solo para el juego
T_GUA = 1.2
def p_guardia(t):
    """En guardia: agazapada, rebota en las patas, protege la bellota con el cuerpo y no te saca la resortera de encima."""
    a = TAU*t/T_GUA; s1, c2 = math.sin(a), math.cos(2*a)
    return q_(pies=dict(D=pie(.030, 0, -.055, 5 + 5*max(0, s1), 26), I=pie(-.026, 0, .060, 5 + 5*max(0, -s1), -10)), aplasta=1 + .014*c2, cad=(.012*s1, -.036 + .009*c2, .004), cadg=(9, 12 + 2*s1, 2*s1), pecho=(13 + 1.5*c2, 12, -3 - 2*s1), cab=(-8 - 1.5*c2, -22 - 2*s1, 5 + 2*s1), ceno=(24, 24), bajo=(.32, .32), parp=(.10, .10), cejas=((-.008, 22),)*2, boca=8 + 2*c2,
              orejas=((26 + 5*c2, 12), (26 - 5*c2, 12)), cach=(1.04, 1.04), esponja=1.16, cola=dict(onda=6, fase=t/T_GUA, sube=9 + 3*c2, lado=7*s1), colaf=1.2, respira=.5 + .4*c2, manos=dict(D=M_ABRAZO, I=agarra('I', (-.120, .432 + .008*c2, .318), (.05, .06, 1), (1, 0, 0), 'cuerpo', (1, -.4, 0))), ritmo=dict(gusano=TAU*2/T_GUA, bandera=TAU/T_GUA, lengua=TAU/T_GUA, mareo=TAU/T_GUA))

T_ALE = 1.2
def rumbo_de(v): return math.degrees(math.atan2(v[0], -v[2])), math.degrees(math.atan2(v[1], math.hypot(v[0], v[2])))
def p_aleta(t):
    """Aleta de tiburón: va por debajo de la tierra y lo único que se le ve es la cola, que viene derecho hacia ti."""
    a = TAU*t/T_ALE; p = dict(p_se_esconde(T_HOY)); fx = {'FxMonte': dict(p=HOYO2, s=np.array([1.75 + .08*math.sin(2*a), 1.50 + .16*math.sin(2*a + 1), 1.95]))}
    for i in range(5):          # terrones que salta a los lados
        u = (3*t/T_ALE + i/5) % 1.0; h = .40*u; g = 1 if i % 2 else -1; fx[f'FxTierra{i}'] = dict(p=HOYO2 + V(g*(.10 + (.35 + .12*(i % 3))*h), max(.02, .05 + 1.55*h - 4.6*h*h), .02 - .95*h), g=(u*500, i*70, u*200*g), s=(.95 + .25*(i % 3))*lim(u*9)*lim((1 - u)*6))
    for i in range(4): u = (2*t/T_ALE + i/4) % 1.0; g = 1 if i % 2 else -1; fx[f'FxPolvo{i}'] = dict(p=HOYO2 + V(g*(.07 + .10*u), .05 + .12*u, -.12 - .60*u), g=(40*i, 90*u, 0), s=(.35 + .75*u)*lim(u*8)*lim((1 - u)*2.5))
    p.update(cola=dict(forma=lambda k: rumbo_de(V(.42*math.sin(a - 2.0*k)*(.25 + k), 1.0, -.10 - .80*k*k)), peso=1.0, en=None, onda=0), colaf=2.6, esponja=1.04, choque=0.0, fx=fx, viento=1.2, ritmo=dict(gusano=TAU/T_ALE, bandera=TAU/T_ALE, lengua=TAU/T_ALE, mareo=TAU/T_ALE)); return p

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Vigila', T_VIG, p_vigila), ('Roe', T_ROE, p_roe), ('Carino', T_CAR, p_carino), ('Rie', T_RIE, p_rie), ('Duerme_loop', T_DOR, p_duerme),
         ('Esconde', T_ESC, p_esconde), ('Mariquita', T_MAR, p_mariquita), ('Despensa', T_DES, p_despensa),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Retrocede_loop', T_RET, p_retrocede),
         ('Te_vio', T_VIO, p_te_vio), ('Bellotazo', T_BEL, p_bellotazo), ('Resorterazo', T_RES, p_resorterazo),
         ('Rafaga', T_RAF, p_rafaga), ('Coletazo', T_COL, p_coletazo), ('Rueda', T_RUE, p_rueda), ('Escudo', T_ESD, p_escudo), ('Lluvia', T_LLU, p_lluvia),
         ('Se_esconde', T_HOY, p_se_esconde), ('Sale', T_SAL, p_sale), ('Voltereta', T_VOL, p_voltereta), ('Golpe', T_GOL, p_golpe), ('Golpe_fuerte', T_FUE, p_golpe_fuerte), ('Aturdida_loop', T_ATU, p_aturdida), ('Baila', T_BAI, p_baila), ('Muerte', T_MUE, p_muerte), ('Derrotada_loop', T_DRR, p_derrotada)]

CLIPS_JUEGO = CLIPS + [('Guardia_loop', T_GUA, p_guardia), ('Aleta_loop', T_ALE, p_aleta)]

def animar(m, solo=None, lista=None):
    prep(m); a = Actor(m); r = Resortes(a, CUELGA)
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, r, n, T, f)
