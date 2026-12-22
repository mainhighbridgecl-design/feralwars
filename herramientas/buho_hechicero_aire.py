"""El Búho Hechicero (108) en el aire: agranda su pluma, se le para encima como en una tabla y desde ahí arriba ataca.

La altura va en la raíz (H sobre el piso) y la entidad sigue apoyada en el suelo: en el juego no cambia dónde está, solo que quedó arriba.
Todo lo del aire sale de Flotar_loop y vuelve a Flotar_loop; Despegar lo sube desde Guardia y Aterrizar y Derribado lo bajan.
"""
import math, random
import numpy as np
from buho_hechicero_clips import *
import bipedo

H = 1.55                                                           # a qué altura queda la pluma
B_ = 1.40                                                          # cuánto crece la pluma cuando la monta

# ------------------------------------------------------------------------------ parado sobre la pluma
TABLA = (1, 0, -.058, -.10, 0, 0, -1)                              # el bastón acostado bajo los pies, con el plumín adelante
def FL(**k):
    """Postura de vuelo: pie izquierdo adelante, cadera de costado y la cara siempre al frente, como quien va parado en una tabla."""
    return con(**{**dict(raiz=(0, H, 0), cadera=(0, -.190, .02), giro=(3, 34, 0), torso=(12, 6, 0), cabeza=(11, 0, 0), pieI=pie(.190, 0, .330, 0, 26, 0, 24), pieD=pie(-.190, 0, -.190, 0, 58, 0, 24),
        manoI=mano((-.88, 1.32, .40), (0, .95, -.10), (-.86, .20, .46), .08, 'R', polo=(1, -.5, -.5)), manoD=mano((.94, 1.44, -.22), (0, .95, .15), (.92, .24, -.20), .08, 'R', polo=(1, -.5, -.8)), alaI=(.66, .15, -1, -.35, .5), alaD=(.66, .15, -1, -.45, .5),
        libre=TABLA, tamB=B_, cara_b=(.42, .90, 0), viento=2.2, tela=(.5, 58), parpadoD=.10, parpadoI=.10, cenoD=15, cenoI=15, nina=.80, ojolib=(0, 0, 0), libA=(-1.30, 2.00, -.15, -60, 8, 20, .42, .4, 0, 0), libB=(-1.35, .80, -.10, 22, 0, -6, .80, .3, 0, 0), libC=(1.10, 2.35, -.15, 30, 0, 0, .55, 1.0, 0, 0)), **k})
T_FLO = 2.4
def p_flotar(t):
    """Se mece en su pluma: las alas de balancín, la túnica al viento y los ojos clavados en el de abajo."""
    T = T_FLO; a = TAU*t/T; s, c = math.sin(a), math.cos(a); s2 = math.sin(2*a); p = FL(); mas(p, raiz=(.035*s, .070*math.sin(a + .9), 0), raiz_g=(2.0*c, 1.5*s, 3.2*s), cadera=(-.012*s, -.012*s2, 0), torso=(1.2*s2, 2*s, -3.0*s), cabeza=(-1.6*c, -1.5*s, -2.2*s), respira=.5 + .5*s2,
        manoI=(-.010*s2, .075*s, .02*c, *[0]*14), manoD=(.010*s2, -.075*s, -.02*c, *[0]*14), alaI=(.06*s, 0, 0, 0, 0), alaD=(-.06*s, 0, 0, 0, 0), perla=(.25 + .10*s2, 360*t/T), parpadoD=.75*campana(t, 1.55, .11), parpadoI=.75*campana(t, 1.55, .11), ojolib=(.6*s, 0, 0)); return p
def F0(**k): return con(p_flotar(0.0), **k)
def polvillo(t, L=T_FLO, k=1.0, fin=False):
    """De la cola de la pluma se le va cayendo la noche. L = largo del clip: da vueltas enteras, así empalma con Flotar por los dos lados (fin: solo por el final)."""
    d = {}; T = T_FLO if fin else L/max(1, round(L/T_FLO)); t = t - L if fin else t
    if k < .01: return d
    for i in range(12): u = (t/T + i*.381) % 1.0; z = (i*5) % 12/12; d[f'Estre{i}'] = (V(.10*math.sin(7*i) + .06*math.sin(5*u + i), H - .06 - .62*u - .10*z, -.75 - .80*z - .35*u), rz(4*u + i), .70*k*nace(u, .25, .45))
    return d
def fx_flotar(t, W, pos): return polvillo(t)
def va_viene(t, L, a, b): return polvillo(t, L, max(1 - suave(t/a), suave((t - b)/(L - b)*1.0)))                                               # se corta al empezar y vuelve al final

# ------------------------------------------------------------------------------ ayudas del aire
QUIETO = ('raiz', 'raiz_g')
def rel(p, raiz=(0, H, 0)): return tuple(np.asarray(p, float) - np.asarray(raiz, float))                                                                # de medidas del piso a medidas de la raíz levantada
def aletea(p, f, k=1.0):
    """Aletazos sin nada en las manos: f, vueltas. Bajan fuerte y suben blandas."""
    a = TAU*f; s, c = math.sin(a + .35*math.sin(a)), math.cos(a); mas(p, manoD=(-.10*abs(c)*k, .46*s*k, -.30*c*k, 0, 0, 0, 0, .40*s*k, 0, *[0]*8), manoI=(.10*abs(c)*k, .46*s*k, -.30*c*k, 0, 0, 0, 0, .40*s*k, 0, *[0]*8), alaD=(0, 0, 0, .30*c*k, 0), alaI=(0, 0, 0, .30*c*k, 0), raiz=(0, -.10*s*k, 0), respira=.4*s*k); return p
def alas_vuelo(x=1.06, alto=1.46, z=.02, **k): return abiertas(x, alto, z, 1.0, (.10, -1, -.18), .5, **k)
COLG = dict(pieD=pie(-.02, .02, .03, 0, 10, 34, 26, 1), pieI=pie(.02, .06, .08, 0, -10, 30, 26, 1))                                                 # patas colgando

T_DSP = 1.75
def _despegar():
    G = lambda **k: con(GU(), **k); a = G(cadera=(0, -.16, -.05), torso=(14, 14, 0), giro=(3, 0, 0), cabeza=(-6, 2, 0), manoD=con_baston(.82, 1.62, -.02, (.10, .85, .42), (1, .1, .3)), alaD=(.7, .3, -1, -.2, .5), nina=.6)
    b = G(cadera=(0, -.24, .05), torso=(26, -8, 0), giro=(8, -10, 0), cabeza=(6, 4, 0), manoD=mano((.52, .95, .86), (0, .8, .5), (.2, -.5, .85), .15, 'R', polo=(1, -.4, -.3)), libre=(1, .02, .17, .55, .02, .06, -1), tamB=B_, cara_b=(.42, .90, 0), pieD=pie(.045, 0, .150, 0, 14), nina=.6)
    c = con(FL(), raiz=(0, .56, .02), cadera=(0, -.04, 0), torso=(4, 0, 0), giro=(0, 14, 0), cabeza=(14, 0, 0), libre=(1, 0, .17 - .56, .08, 0, 0, -1), pieI=pie(.150, .17, .260, 0, 10, 20, 10), pieD=pie(-.150, .24, -.060, 0, 30, 24, 10), **alas_vuelo(1.02, 1.72, -.06), ojo=1.06)
    d = con(FL(), raiz=(0, .20, 0), cadera=(0, -.34, .02), torso=(26, 4, 0), cabeza=(2, 0, 0), manoI=mano((-.92, .98, .30), (0, .95, .1), (-.9, -.1, .4), .08, 'R', polo=(1, -.5, -.5)), manoD=mano((.96, 1.02, -.10), (0, .95, .15), (.92, -.1, -.20), .08, 'R', polo=(1, -.5, -.8)))
    e = con(FL(), raiz=(0, H + .20, 0), raiz_g=(-9, 0, 0), cadera=(0, -.08, 0), torso=(2, 4, 0), cabeza=(6, 0, 0), **alas_vuelo(1.02, 1.24, .22), boca=16, perla=(1.2, 0), sombrero=(-.02, 3, 0)); al = lambda p, k: p
    return claves([(0, G0()), (.24, a), (.32, a), (.46, b), (.54, b), (.72, c), (.88, d), (.96, d), (1.34, e), (T_DSP, F0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_DSP), atraso=dict(cadera=0, giro=0))
def fx_despegar(t, W, pos):
    return junta(polvillo(t, T_DSP, suave((t - 1.0)/.5), True), brillo(t, .44, V(0, .25, .4), 0, 1.6, .34), brillo(t, .46, V(.05, .25, -.5), 1, 1.2, .34), aro_(t, .90, V(0, .03, 0), 2.2, .55), {k: v for k, v in polvo(t, .92, V(0, .04, 0), 6, 1.5, .55, abre=.9).items()}, estallido(t, .48, V(0, .2, .1), .8, .2, .3, nom='ChoqueV'))

# ------------------------------------------------------------------------------ 1. rasante: media tubería de noche, ida y vuelta
T_RAS, G_RAS, Z_RAS = 3.55, (.99, 2.23), 4.95; YB = .74
def _via(t):
    """Por dónde va la pluma: baja, pasa pegada al piso, sube del otro lado, da la vuelta y repite."""
    s1 = .5 - .5*math.cos(math.pi*min(1, max(0, (t - .46)/1.06))); s2 = .5 - .5*math.cos(math.pi*min(1, max(0, (t - 1.72)/1.02))); q = s1 if t < 1.62 else s2; an = suave(t/.40)*(1 - suave((t - .44)/.45)); yt = H + .16*suave(t/.4)*(1 - suave((t - 2.9)/.5)) + .10*campana(t, 1.62, .9)
    return V(-.92*math.sin(math.pi*s1) + .92*math.sin(math.pi*s2), YB + (yt - YB)*(2*q - 1)**2 + .16*an, Z_RAS*(s1 - s2) - .34*an)
def _rasante():
    alto_ = lambda x, y, z, d: mano((x, y, z), (0, .95, .1), d, .06, 'R', polo=(1, -.5, -.5))
    a = con(FL(), raiz=(0, 0, 0), cadera=(0, -.30, -.06), torso=(20, 14, 0), giro=(4, 40, 0), cabeza=(8, 0, 0), manoI=alto_(-.70, 1.70, .10, (-.7, .6, .3)), manoD=alto_(.80, 1.72, -.35, (.7, .6, -.3)), nina=.6, cenoD=20, cenoI=20)
    b = con(FL(), raiz=(0, 0, 0), cadera=(0, -.32, .06), torso=(28, 10, -6), giro=(8, 40, 0), cabeza=(-8, 6, 0), manoD=alto_(1.10, 1.02, .30, (1, -.10, .25)), alaD=(1, .05, -.55, -.85, .4), manoI=alto_(-.70, 1.70, -.20, (-.7, .6, -.3)), alaI=(.85, .1, -.6, -.8, .5), viento=4.0, nina=.6, cenoD=20, cenoI=20, boca=18, sombrero=(.03, -8, 0))
    g = con(FL(), raiz=(0, 0, 0), cadera=(0, -.30, .10), torso=(30, 26, 0), giro=(10, 44, 0), cabeza=(4, 20, 0), manoI=mano((-.14, .34, .94), (.9, .2, .3), (.1, -.75, .65), .8, 'R', polo=(1, -.3, .1)), alaI=(.25, .3, -1, -.4, .5), manoD=alto_(.72, 1.90, -.30, (.5, .85, -.1)), alaD=(.95, .2, -1, -.5, .5), viento=1.6, boca=14)                                                  # arriba, agarra la punta de la pluma
    v = con(FL(), raiz=(0, 0, 0), cadera=(0, -.12, 0), torso=(-4, 8, 0), giro=(0, 34, 0), cabeza=(2, 0, 0), **alas_vuelo(1.0, 1.80, -.02), viento=1.2, boca=20); f = con(F0(), raiz=(0, 0, 0), raiz_g=(0, 0, 0))
    base_ = claves([(0, f), (.36, a), (.46, a), (.86, b), (1.10, b), (1.50, g), (1.70, g), (2.10, b), (2.34, b), (2.72, v), (2.98, v), (T_RAS, f)], atraso=dict(cadera=0, giro=0)); f0 = F0()
    def suma(p, t):
        x = _via(t); h = 1/120; u = (_via(t + h) - _via(t - h))/(2*h); w = 1 - suave(t/.22) + suave((t - T_RAS + .42)/.42); giro_ = 180*suave((t - 1.42)/.46) + 180*suave((t - 2.60)/.50); pi_ = math.degrees(math.atan2(-u[1], max(1.3, abs(u[2]))))*.78 - 12*suave(t/.36)*(1 - suave((t - .42)/.26))
        ro = 30*campana(t, 1.63, .34) + 26*campana(t, 2.84, .36) - 15*campana(t, G_RAS[0], .34) - 15*campana(t, G_RAS[1], .34); p['raiz'] = x*(1 - w) + (f0['raiz'] + V(x[0], x[1] - H, x[2])*0)*w; p['raiz_g'] = V(pi_, giro_, ro)*(1 - w) + (f0['raiz_g'] + V(0, 360*round(giro_/360), 0))*w; p['perla'][1] = 1080*t/T_RAS
    def f_(t): p = base_(t); suma(p, t); return p
    return f_
def cola(W, pos, u=.86): return pos['Baston'] + W['Baston'] @ (E_['e'].ma['D']['a']*u*B_)                                   # un punto de la pluma agrandada
def fx_rasante(t, W, pos):
    d = va_viene(t, T_RAS, .22, 3.0); [d.update(ESTELAS[n](t)) for n in ('EstelaC', 'EstelaD')]
    for i, g in enumerate(G_RAS): c = V(0, 1.02, 2.45); d.update(estallido(t, g, c, 1.15, .26, .4*i, nom=('ChoqueV', 'Choque')[i])); d.update(salpica(t, g, c, (.8 - 1.6*i, 1.2, 1.4 - 2.8*i), 5, 5*i, .60, 1.7, 5 + i))
    b = V(0, .05, 2.45); return junta(d, {k: v for k, v in polvo(t, G_RAS[0] - .06, b - V(.9, 0, .3), 3, 1.3, .5, abre=.9).items()}, {k: v for k, v in polvo(t, G_RAS[1] - .06, b + V(.9, 0, .3), 3, 1.3, .5, base=3, abre=.9).items()}, brillo(t, 1.60, cola(W, pos, -1.05), 0, 1.3, .3), aro_(t, G_RAS[0] - .02, b, 1.9, .5) if t < 1.7 else aro_(t, G_RAS[1] - .02, b, 1.9, .5))

# ------------------------------------------------------------------------------ 2. la lanza: tira la pluma y vuelve sola
T_LAN, G_LAN = 2.75, 1.04; EJE_L = uni(V(-.05, .80, -.60)); PUNTA_L = V(0, -.10, 2.75)
def _lanza():
    arr = lambda **k: con(FL(), **{**dict(raiz=(0, H + .34, 0), cadera=(0, -.02, 0), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(16, 0, 0), viento=.6, nina=.65, cenoD=19, cenoI=19), **COLG, **alas_vuelo(), **k}); R0 = (0, H + .34, 0)
    a = con(FL(), cadera=(0, -.34, 0), torso=(24, 6, 0), cabeza=(6, 0, 0), manoI=mano((-.90, 1.02, .30), (0, .95, .1), (-.9, -.1, .4), .08, 'R', polo=(1, -.5, -.5)), manoD=mano((.94, 1.06, -.10), (0, .95, .15), (.92, -.1, -.20), .08, 'R', polo=(1, -.5, -.8)))
    b = arr(libre=(1, .92, 1.30, .62, -.10, .92, -.40), cara_b=(.2, .3, .9), perla=(1.2, 0)); c = arr(libre=(1, .86, 1.78, -.18, -.02, .60, -.80), cara_b=(.2, .6, .75), torso=(-8, 22, 0), cabeza=(16, 0, 0), perla=(1.8, 0), manoD=mano((.74, 1.74, -.36), (0, .95, .2), (.4, .8, -.3), .5, 'R', polo=(1, -.3, -.9)), alaD=(.85, .1, -1, -.3, .5))
    pv = PUNTA_L - EJE_L*bipedo_nib()*B_; cl = lambda da=0.0, db=0.0: (1, *rel(pv + V(0, da, 0), R0), *(EJE_L + V(db, 0, 0))); h = arr(libre=cl(), cara_b=(.3, .5, .8), torso=(20, -20, 0), giro=(6, -10, 0), cabeza=(20, 8, 0), manoD=mano((.36, 1.10, .88), (0, .9, -.1), (-.3, -.35, .9), .1, 'R', polo=(1, -.4, -.3)), alaD=(.8, .6, -.8, -.6, .5), boca=24, perla=(2.4, 0))
    s = arr(libre=cl(), cara_b=(.3, .5, .8), perla=(2.0, 0)); w = arr(libre=(1, *rel(pv + V(0, .55, -.35), R0), *EJE_L), cara_b=(.3, .5, .8), manoI=mano((-.50, 1.62, .66), (.1, .9, -.3), (.1, .6, .8), .5, 'R', polo=(1, -.5, -.3)), cabeza=(8, -4, 4), boca=10); x = arr(libre=(1, .15, .10, .80, .0, .20, -.97), cara_b=(.42, .9, .1), raiz=(0, H + .30, 0))
    y = con(FL(), raiz=(0, H - .14, 0), cadera=(0, -.34, 0), torso=(22, 6, 0), cabeza=(6, 0, 0), manoI=mano((-.92, 1.00, .30), (0, .95, .1), (-.9, -.1, .4), .08, 'R', polo=(1, -.5, -.5)), manoD=mano((.96, 1.02, -.10), (0, .95, .15), (.92, -.1, -.20), .08, 'R', polo=(1, -.5, -.8)))
    def suma(p, t):
        k = tramo(t, .34, 2.10, .18, .16)
        if k > 0: aletea(p, (t - .34)*2.15, k*(1 - .75*campana(t, .98, .20)))
        v = math.exp(-(t - G_LAN)*4.5)*(t > G_LAN)*(t < 1.75); p['libre'][4] += .16*math.sin(TAU*11*(t - G_LAN))*v; p['libre'][6] += .10*math.cos(TAU*11*(t - G_LAN))*v; p['perla'][1] = 1080*t/T_LAN; p['rueda'][0] = 720*suave((t - 1.72)/.42)
    return claves([(0, F0()), (.24, a), (.30, a), (.52, b), (.62, b), (.80, c), (.90, c), (G_LAN - .02, h), (1.16, h), (1.50, s), (1.70, w), (1.98, x), (2.16, y), (2.24, y), (T_LAN, F0())], suma=suma, atraso=dict(cadera=0, giro=0))
def bipedo_nib(): return E_['e'].R.NIB
def fx_lanza(t, W, pos):
    c = V(0, .02, 2.75); d = va_viene(t, T_LAN, .25, 2.2); u = (t - G_LAN)/.80
    if 0 < u < 1: a = 1 - (1 - min(1, u*8))**3; f = 1 - suave((u - .30)/.70); w = .62*a*f*(1 + .06*math.sin(50*u)); d['Columna'] = (c, ry(-3*u), V(w, .44*a*(1 - .3*u), w)); d['Columna2'] = (c, ry(5*u), V(w*1.05, .50*a*f**.5, w*1.05))
    k = suave((t - G_LAN)/.12)*(1 - suave((t - 1.95)/.35))
    if k > .01: d['Charco'] = (c + V(0, .004, 0), ry(.4), V(2.5*k, 1.0, 2.5*k)); d['Circulo2'] = (c + V(0, .020, 0), ry(1.6*(t - G_LAN)), .78*k)
    return junta(d, aro_(t, G_LAN, c, 2.7, .62, .3, alto=2.0), estallido(t, G_LAN, c + V(0, .5, 0), 1.9, .30, .2, nom='ChoqueV'), salpica(t, G_LAN, c + V(0, .1, 0), (0, 3.4, 0), 10, 0, .80, 2.4, 4, 1.5), {q: v for q, v in polvo(t, G_LAN, c, 6, 1.8, .6, abre=.9).items()}, brillo(t, .82, cola(W, pos, bipedo_nib()), 0, 1.5, .26), estallido(t, G_LAN + .36, c + V(0, .25, 0), 1.2, .26, .9), brillo(t, 1.66, pos['ManoI'] + V(0, .1, .1), 1, .8, .25))

# ------------------------------------------------------------------------------ 3. lluvia de plumas: tres aletazos, quince cuchillos
T_LLP, G_LLP = 2.75, (.78, 1.12, 1.46); VUELA_P = .19
def _blanco(i):
    k, j = divmod(i, 5); an = math.radians(((-26, -13, 0, 13, 26), (-20, -9, 3, 14, 23), (-17, -8, -1, 9, 17))[k][j]); r = ((2.15, 1.75, 2.05, 1.70, 2.25), (2.85, 2.55, 2.95, 2.60, 2.80), (3.55, 3.85, 3.40, 3.80, 3.60))[k][j]; return V(math.sin(an)*r, 0, math.cos(an)*r)
def _plumas():
    cap = mano((.24, 1.24, .60), (0, .9, .1), (-.72, .20, .60), .15, 'R', polo=(1, -.1, .1)); a = con(FL(), cadera=(0, -.36, .02), torso=(26, 0, 0), giro=(5, 14, 0), cabeza=(20, 0, 0), manoD=cap, manoI=espejo(cap), alaD=(.25, -.2, -1, .1, .4), alaI=(.25, -.2, -1, .1, .4), parpadoD=.75, parpadoI=.75, cenoD=21, cenoI=21)
    u = con(FL(), raiz=(0, H + .12, -.12), raiz_g=(-10, 0, 0), cadera=(0, -.06, 0), torso=(-10, 0, 0), giro=(0, 8, 0), cabeza=(12, 0, 0), **alas_vuelo(.92, 1.98, -.42), nina=.6, cenoD=20, cenoI=20); b = mano((.80, 1.08, .86), (0, .95, -.15), (.25, -.30, .92), .05, 'R', polo=(1, -.4, -.3))
    g = con(FL(), raiz=(0, H - .04, -.06), raiz_g=(8, 0, 0), cadera=(0, -.24, .06), torso=(24, 0, 0), giro=(6, 8, 0), cabeza=(2, 0, 0), manoD=b, manoI=espejo(b), alaD=(1, .45, -.85, .10, .5), alaI=(1, .45, -.85, .10, .5), boca=20, nina=.55, cenoD=20, cenoI=20); K = [(0, F0()), (.30, a), (.40, a), (.60, u)]
    for i, q in enumerate(G_LLP): K += [(q, g), (q + .05, g)] + ([(q + .20, u)] if i < 2 else [])
    return claves(K + [(1.78, con(g, boca=4)), (T_LLP, F0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_LLP), atraso=dict(cadera=0, giro=0, cabeza=.02, manoD=0, manoI=0, alaD=.01, alaI=.01))
def fx_plumas(t, W, pos):
    d = polvillo(t, T_LLP)
    for i in range(15):
        k, j = divmod(i, 5); t0 = G_LLP[k] - .045 + .014*j; b = _blanco(i); s = 1 if (i % 2) else -1; o = V(s*(.45 + .17*j), H + 1.18 + .10*(j % 2), .85); u = (t - t0)/VUELA_P; dr = uni(b - o)
        gi = .9*math.sin(2.7*i) + math.pi*(i % 3 == 1)
        if 0 < u < 1: q_ = mz(o, b - dr*.34, u); d[f'Daga{i}'] = (q_, M_(np.cross(Y1, dr), np.cross(dr, np.cross(Y1, dr))) @ rz(gi + TAU*(1 - u)), 1.75*min(1, u*4)); d[f'Filo{j}'] = (q_ - dr*.70, M_(np.cross(Y1, dr), np.cross(dr, np.cross(Y1, dr))), V(1.6, 1.6, 1.5*min(1, 3*u)))
        elif 1 <= u:
            w = t - t0 - VUELA_P; e = 1 - suave((w - .74 - .03*j)/.24)
            if e > .01: tie = .30*math.sin(TAU*12*w)*math.exp(-w*8); d2 = uni(dr + V(tie, 0, tie*.4)); d[f'Daga{i}'] = (b - dr*.34, M_(np.cross(Y1, d2), np.cross(d2, np.cross(Y1, d2))) @ rz(gi), 1.75*e)
            z = w/.30
            if 0 < z < 1: d[f'Quema{i % 8}'] = (b + V(0, .01, 0), ry(i), .95*nace(z, .15, .6))
    for k, g in enumerate(G_LLP): c = V(0, H + 1.05, 1.15); q = estallido(t, g - .02, c, 1.0, .20, .5*k, nom='Choque'); d.update(q)
    return junta(d, *[{n: v for n, v in polvo(t, g + VUELA_P, _blanco(5*k + 2), 2, 1.0, .38, base=2*k, abre=.8).items()} for k, g in enumerate(G_LLP)])

# ------------------------------------------------------------------------------ 4. rayo de luna: una luna enorme que barre el piso con luz
T_RAY, G_RAY = 3.75, (1.26, 2.62); LUNA_R = V(0, H + 3.10, .95)
def barrido(t): u = suave((t - G_RAY[0])/(G_RAY[1] - G_RAY[0])); return V(.42*math.sin(TAU*1.5*u)*(1 - .4*u), .02, mz(1.75, 4.70, u))
def _rayo():
    ar = mano((.86, 1.98, .30), (0, .75, -.6), (.30, .90, .30), .08, 'R', polo=(1, -.4, -.4)); a = con(FL(), raiz=(0, H - .05, 0), cadera=(0, -.26, 0), torso=(14, 0, 0), giro=(3, 12, 0), cabeza=(-10, 0, 0), manoD=ar, manoI=espejo(ar), alaD=(.95, .15, -1, -.2, .5), alaI=(.95, .15, -1, -.2, .5), mirada=(0, 12), parpadoD=0, parpadoI=0, cenoD=8, cenoI=8, nina=1.0)
    b = con(a, raiz=(0, H + .06, 0), cadera=(0, -.10, 0), torso=(-6, 0, 0), cabeza=(-20, 0, 0), nina=.7, respira=2.0, perla=(1.6, 0)); ec = mano((.88, 2.06, -.12), (0, .7, -.7), (.42, .85, -.2), .08, 'R', polo=(1, -.3, -.8)); c = con(b, manoD=ec, manoI=espejo(ec), torso=(-14, 0, 0), cabeza=(-4, 0, 0), raiz=(0, H + .10, -.10), cenoD=20, cenoI=20)
    fr = mano((.98, 1.20, .50), (0, .95, .10), (.62, -.05, .78), .05, 'R', polo=(1, -.4, -.4)); h = con(FL(), raiz=(0, H + .02, -.20), raiz_g=(-7, 0, 0), cadera=(0, -.24, .04), torso=(20, 0, 0), giro=(4, 10, 0), cabeza=(8, 0, 0), manoD=fr, manoI=espejo(fr), alaD=(1, .10, -.80, -.50, .5), alaI=(1, .10, -.80, -.50, .5), boca=28, nina=.45, ojo=1.06, cenoD=21, cenoI=21, viento=4.4, sombrero=(.04, -9, 0), perla=(2.0, 0)); h2 = con(h, raiz=(0, H + .10, -.46), cabeza=(-2, 0, 0))
    so = con(FL(), torso=(4, -4, 0), cabeza=(9, -20, -4), manoI=mano((-.36, 1.48, .84), (.3, .9, .2), (.10, .93, .30), .5, 'R', polo=(1, -.5, -.1)), alaI=(.10, .3, -1, -.3, .5), parpadoD=.42, parpadoI=.42, cenoD=-2, cenoI=-2, mirada=(-5, -6))
    def suma(p, t): k = tramo(t, G_RAY[0], G_RAY[1], .05, .12); mas(p, raiz=(.012*math.sin(TAU*23*t)*k, .010*math.sin(TAU*19*t)*k, 0), manoD=(.010*math.sin(TAU*21*t)*k, .010*math.sin(TAU*27*t)*k, *[0]*15), manoI=(.010*math.sin(TAU*25*t)*k, .010*math.sin(TAU*18*t)*k, *[0]*15), cabeza=(.8*math.sin(TAU*20*t)*k, 0, 0)); p['perla'][1] = 1080*t/T_RAY; mas(p, boca=12*campana(t, 3.20, .16))
    return claves([(0, F0()), (.42, a), (.60, a), (.92, b), (1.12, c), (1.20, c), (G_RAY[0] + .02, h), (G_RAY[1], h2), (2.92, con(so, boca=0)), (3.30, so), (T_RAY, F0())], suma=suma, atraso=dict(cadera=0, giro=0))
def fx_rayo(t, W, pos):
    d = {}; k = suave((t - .34)/.55)*(1 - suave((t - 2.66)/.30)); S_ = barrido(t); c = LUNA_R + V(0, .05*math.sin(3*t), 0); ap = suave((t - .98)/.26)*(1 - suave((t - 2.64)/.2)); dr = uni(S_ - c)
    if k > .01: # la luna crece dormida y después se vuelve hacia el piso
        R1 = M_(np.cross(np.cross(dr, V(0, 0, 1)) + V(0, 1e-3, 0), dr), np.cross(dr, V(0, 0, 1)) + V(1e-3, 0, 0)); Rq = np.column_stack([-dr, uni(np.cross(V(1, 0, 0), -dr)), np.cross(-dr, uni(np.cross(V(1, 0, 0), -dr)))]); Rf = mezcla_giro(rz(-.6 + .5*t), Rq, ap); pu = 1 + .06*math.sin(TAU*9*t)*tramo(t, .9, 2.6); d['Luna0'] = (c, Rf, 3.9*k*pu); d['Halo0'] = (c, Rf @ rz(-.35), 4.0*k*pu)
    j = suave((t - G_RAY[0])/.05)*(1 - suave((t - G_RAY[1])/.16))
    if j > .01:
        o = c + dr*.10; L = float(np.linalg.norm(S_ - o)); RR = M_(np.cross(V(0, 1, .2), dr), np.cross(dr, np.cross(V(0, 1, .2), dr))); w = j*(1.35 + .22*math.sin(TAU*17*t)); d['Rayo'] = (o, RR @ rz(7*t), V(w, w, L)); d['Rayo2'] = (o, RR @ rz(-15*t), V(w*1.12, w*1.12, L)); d['Choque'] = (S_ + V(0, .10, 0), rz(31*t), j*(1.05 + .30*math.sin(TAU*14*t))); q = ((t - G_RAY[0])/.26) % 1.0; d['Onda'] = (S_ + V(0, .02, 0), I3, V(mz(.25, 1.05, q), 1 - q, mz(.25, 1.05, q)))
    for i in range(8):
        ti = mz(G_RAY[0], G_RAY[1], (i + .35)/8); u = (t - ti)/.95
        if 0 < u < 1: b = barrido(ti); d[f'Quema{i}'] = (b + V(.10*math.sin(9*i), 0, 0), ry(2*i + 1.5*u), 1.25*nace(u, .10, .55)*(1 + .12*math.sin(31*t + i)))
    al = lambda i: LUNA_R + V(math.cos(i*2.4)*1.5, .7*math.sin(i*1.7), 1.0*math.sin(i*2.4)); return junta(d, estrellas(t, .40, .55, al, lambda i: LUNA_R, 12, 0, .05, .5, 1.1, .045, 5) if .38 < t < 1.6 else va_viene(t, T_RAY, .32, 2.8), brillo(t, G_RAY[0] - .06, c, 0, 2.6, .30), brillo(t, 2.74, c, 1, 1.8, .34), {n: v for n, v in humo(t, 3.12, pos['ManoI'] + V(0, .24, .12), 2, .5, .46, sube=.5, base=0).items()})

# ------------------------------------------------------------------------------ 5. bombazo: el grimorio se agranda y se deja caer con la boca abierta
T_BOM, G_BOM, C_BOM = 3.10, (1.26, 1.52, 1.72), V(0, 0, 2.75)
def _abanica(p, t): k = tramo(t, 2.06, 2.58, .08, .16); a = TAU*(t - 2.06)*4.6; p['perla'][1] = 360*t/T_BOM; mas(p, manoI=(.05*math.sin(a)*k, .02*math.cos(a)*k, 0, 0, 0, 0, .30*math.sin(a - .5)*k, 0, .25*math.sin(a - .5)*k, *[0]*8))                                     # se echa aire: qué mal aliento
def _bombazo():
    lb = lambda x, y, z, ca, ab, la=0, ya=0: (*rel((x, y, z)), ya, ca, la, ab, 0, 0, 1); T1 = lambda k: (k, 1, 1); se = mano((-.74, 1.92, .44), (.1, .8, -.5), (-.12, .85, .5), .1, 'R', polo=(1, -.5, -.4)); ap = mano((-.72, 1.96, .52), (.1, .75, -.6), (.02, .70, .71), .1, 'R', polo=(1, -.5, -.4)); ba = mano((-.78, .98, .60), (0, .95, -.15), (-.18, -.55, .82), .05, 'R', polo=(1, -.4, -.3)); at_ = mano((.90, 1.18, -.22), (0, .95, .2), (.86, -.10, -.50), .08, 'R', polo=(1, -.5, -.8))
    a = con(FL(), torso=(4, -4, 0), cabeza=(2, -14, 0), manoI=se, alaI=(.7, .3, -1, -.3, .5), mirada=(-9, 8), cejaI=.14, libA=(-1.10, 2.30, .35, -40, -10, 10, .50, .8, 0, 0), lengua=.4); b = con(FL(), torso=(12, 0, 0), cadera=(0, -.24, .05), cabeza=(4, 4, 0), manoI=ap, alaI=(.8, .2, -1, -.3, .5), libA=lb(0, 4.35, 2.75, 60, .30), tamL=T1(2.7), lengua=.8, parpadoD=.02, parpadoI=.02)
    c = con(b, libA=lb(0, 4.55, 2.75, 90, .74), lengua=1.0, torso=(8, 0, 0), cabeza=(0, 0, 0), cejaD=.14, cejaI=.14, nina=.6, boca=10); g = con(b, manoI=ba, alaI=(1, .3, -.9, -.2, .5), libA=lb(0, .74, 2.75, 90, .06), lengua=.4, torso=(4, 0, 0), cabeza=(24, 0, 0), raiz=(0, H + .10, 0), parpadoD=.80, parpadoI=.80, cadera=(0, -.12, 0), sombrero=(.05, -4, 0)); q = lambda ab, la, y=.74: con(b, libA=lb(0, y, 2.75, 90, ab, la), lengua=1.0, cabeza=(24, 2, 5), torso=(26, 0, 0), cadera=(0, -.26, .06), manoI=espejo(at_), manoD=at_, alaI=(.6, .15, -1, -.35, .5), nina=.85)
    e = con(b, libA=lb(.05, 1.05, 2.70, 38, .62, 0, 8), lengua=1.0, cabeza=(10, 14, -6), torso=(-2, 0, 0), parpadoD=.40, parpadoI=.40, cenoD=2, cenoI=2, giro=(2, 40, 0), manoI=mano((-.30, 1.16, .78), (.1, .9, .3), (.72, .30, .62), .1, 'R', polo=(1, -.3, -.1)), alaI=(.30, .3, -1, -.2, .5)); z = con(FL(), libA=(-.80, 2.10, .95, -30, 10, 10, .30, .8, 0, 0), tamL=T1(1.5), cabeza=(4, -10, 0), parpadoD=.34, parpadoI=.34, cenoD=0, cenoI=0)
    return claves([(0, F0()), (.26, a), (.40, a), (.82, b), (.98, c), (1.12, c), (G_BOM[0], g), (1.34, g), (1.44, q(.26, 6)), (G_BOM[1], q(.03, 3)), (1.63, q(.24, -6)), (G_BOM[2], q(.03, -2)), (1.86, q(.05, 0)), (2.04, e), (2.34, e), (2.70, z), (T_BOM, con(F0(), tamL=(1, 1, 1)))], suma=_abanica, atraso=dict(cadera=0, giro=0))
def fx_bombazo(t, W, pos):
    c = C_BOM + V(0, .02, 0); d = polvillo(t, T_BOM); k = suave((t - .46)/.16)*(1 - suave((t - G_BOM[0] + .02)/.08))
    if k > .01: d['Marca0'] = (c, ry(2.2*t), k*(1.15 - .22*suave((t - .5)/.7)))
    for g, e in zip(G_BOM, (1.9, .8, .9)): d.update(estallido(t, g, c + V(0, .28, .55), e, .24, g, nom='ChoqueV'))
    return junta(d, aro_(t, G_BOM[0], c, 2.6, .6, .5, alto=1.8), {n: v for n, v in polvo(t, G_BOM[0], c, 6, 2.2, .65, abre=1.0).items()}, hojas(t, [(G_BOM[0] + .015*i, c + V(.25*(i - 1.5), .5, .3), V((i - 1.5)*1.3, 1.7 + .3*(i % 2), 1.5 + .5*i)) for i in range(4)], .85, 1.3), hojas(t, [(99, V(0, 0, 0), V(0, 0, 0))]*4 + [(2.06, c + V(.05, 1.35, .75), V(.5, 1.9, 2.4)), (2.10, c + V(0, 1.35, .75), V(-.4, 1.6, 2.6))], .9, 1.2), {n: v for n, v in humo(t, 2.02, c + V(.05, 1.40, .75), 5, 1.1, .75, sube=.9, abre=.5).items()})

# ------------------------------------------------------------------------------ 6. lluvia de estrellas: dirige el cielo como una orquesta
T_EST = 5.70; CAE = .46; G_EST = (2.30, 2.62, 2.94, 3.26, 3.58, 3.90, 4.52); D_EST = uni(V(-.24, -1, .17)); CIELO_E = V(0, 0, 2.75) - D_EST*5.50; N_CIELO = uni(V(-.22, -1, .52))                                                                         # el círculo se inclina hacia adelante para que se vea entero
def lugar(i): a = math.radians((90, 234, 18, 162, 306, 54, 0)[i] + 20); r = (1.45, 1.40, 1.55, 1.45, 1.35, 1.10, 0)[i]; return V(math.sin(a)*r, 0, 2.75 + math.cos(a)*r*.95)
def alto_cielo(p): return float(np.dot(p - CIELO_E, N_CIELO)/np.dot(D_EST, N_CIELO))                                                               # cuánto hay desde p hasta el círculo, por donde cae la estrella
def _estrellas():
    cp = mano((.22, 1.34, .56), (0, .9, .1), (-.75, .25, .55), .2, 'R', polo=(1, -.1, .1)); sube = lambda y=.55, **k: con(FL(), **{**dict(raiz=(0, H + y, 0), torso=(4, 0, 0), giro=(2, 14, 0), viento=1.4), **k}); a = sube(.40, cadera=(0, -.30, 0), torso=(22, 0, 0), cabeza=(26, 0, 0), manoD=cp, manoI=espejo(cp), alaD=(.22, -.25, -1, .1, .4), alaI=(.22, -.25, -1, .1, .4), parpadoD=1, parpadoI=1, cenoD=4, cenoI=4)
    b = sube(.62, cadera=(0, -.02, 0), raiz_g=(-8, 0, 0), torso=(-10, 0, 0), cabeza=(-20, 0, 0), **alas_vuelo(1.10, 1.74, .02), parpadoD=-.03, parpadoI=-.03, nina=.42, ojo=1.10, boca=24, respira=2.4, perla=(2.2, 0), libA=(-1.55, 2.5, -.4, -60, 0, 20, .7, 1, 0, 0), libB=(1.55, 2.4, -.5, 40, 0, -10, .9, .6, 0, 0), libC=(0, 3.1, -.5, 180, 0, 0, .8, 1, 0, 0)); L = dict(libA=b['libA'], libB=b['libB'], libC=b['libC'])
    di = sube(.55, cadera=(0, -.10, 0), cabeza=(2, 0, 0), **alas_vuelo(.86, 2.06, .10), nina=.5, perla=(1.8, 0), cenoD=17, cenoI=17, **L); ab = mano((.78, 1.10, .74), (0, .95, -.1), (.35, -.45, .82), .05, 'R', polo=(1, -.4, -.3)); ar = mano((.74, 2.14, .02), (0, .8, -.4), (.35, .92, -.1), .08, 'R', polo=(1, -.4, -.6)); K = [(0, F0()), (.46, a), (.62, a), (.94, b), (1.45, b), (1.95, di)]
    for i, g in enumerate(G_EST[:6]):
        s = 1 if i % 2 else -1; p = lugar(i); an = math.degrees(math.atan2(p[0], p[2])); q = con(di, manoD=ab if s > 0 else ar, manoI=espejo(ar if s > 0 else ab), alaD=(.95, .4, -.9, -.2, .5) if s > 0 else (1, .1, -1, -.2, .5), alaI=(.95, .4, -.9, -.2, .5) if s < 0 else (1, .1, -1, -.2, .5), torso=(12, -14*s, 6*s), cabeza=(16, an*.8, 5*s), cadera=(0, -.18, .02), raiz=(0, H + .46, 0), boca=12); K += [(g - .03, q), (g + .06, q)]
    up = sube(.80, cadera=(0, 0, 0), raiz_g=(-10, 0, 0), torso=(-14, 0, 0), cabeza=(-16, 0, 0), **alas_vuelo(.70, 2.22, -.16), nina=.4, ojo=1.08, boca=20, respira=2.4, perla=(2.6, 0), cenoD=20, cenoI=20, **L); fi = sube(.22, raiz_g=(10, 0, 0), cadera=(0, -.32, .06), torso=(32, 0, 0), cabeza=(8, 0, 0), manoD=ab, manoI=espejo(ab), alaD=(1, .5, -.8, .1, .5), alaI=(1, .5, -.8, .1, .5), boca=30, nina=.45, cenoD=22, cenoI=22, perla=(2.6, 0), **L)
    K += [(4.22, up), (4.36, up), (G_EST[6] - .02, fi), (4.72, fi), (5.10, con(FL(), torso=(20, 0, 0), cabeza=(20, 0, 0), parpadoD=.9, parpadoI=.9, cenoD=-4, cenoI=-4, manoD=mano((.96, 1.34, -.05), (0, .95, .1), (.9, .1, .1), .08, 'R', polo=(1, -.5, -.6)), manoI=mano((-.24, 1.00, .64), (.1, .7, .5), (.85, .1, .5), .2, 'R', polo=(1, -.2, -.2)), alaI=(.15, .3, -1, -.3, .5))), (T_EST, F0())]
    return claves(K, suma=lambda p, t: p['perla'].__setitem__(1, 1440*t/T_EST), atraso=dict(cadera=0, giro=0, manoD=0, manoI=0))
def fx_estrellas(t, W, pos):
    d = {}
    for i, g in enumerate(G_EST):
        p = lugar(i); big = 2.3 if i == 6 else 1.0; tm = 1.10 + .15*i if i < 6 else 3.70; k = suave((t - tm)/.22)*(1 - suave((t - g)/.10))
        if k > .01: ap = suave((t - g + .7)/.7); d[f'Marca{i}'] = (p + V(0, .016 + .002*i, 0), ry((1.0 if i % 2 else -1.0)*1.6*t), k*(.70 if i < 6 else 1.55)*(1.12 - .22*ap)*(1 + .05*math.sin(TAU*5*t + i)*ap))
        ca = CAE if i < 6 else .62; u = (t - g + ca)/ca
        if 0 < u < 1: q = p - D_EST*(1 - u)*alto_cielo(p); s = M_(np.cross(V(0, 0, 1), D_EST), np.cross(D_EST, np.cross(V(0, 0, 1), D_EST))); d[f'Astro{i}'] = (q, s @ rz(9*t), 1.75*big*min(1, .15 + u*4))
        if 0 < u < .45: d[f'Destello{i % 3}'] = (p - D_EST*alto_cielo(p), I3, 1.9*big*math.sin(math.pi*u/.45))
        v = (t - g)/(.55 if i < 6 else .85)
        if 0 < v < 1: d[f'Crater{i}'] = (p, ry(i + .8*v), 1.30*(big if i < 6 else 2.0)*(1 - (1 - min(1, v*5))**3)*(1 - suave((v - .35)/.65)**1.3))
    ci = suave((t - .92)/.55)*(1 - suave((t - 4.55)/.40)); late = 1 + .05*math.sin(TAU*2.2*t)
    if ci > .01: Rc = M_(np.cross(-N_CIELO, V(0, 0, 1)), -N_CIELO); d['Circulo'] = (CIELO_E, Rc @ ry(.7*t), 1.60*ci*late); d['Circulo2'] = (CIELO_E + N_CIELO*.06, Rc @ ry(-1.1*t), 1.60*ci*late)
    g = G_EST[6]; c = lugar(6); u = (t - g)/.85
    if 0 < u < 1: a = 1 - (1 - min(1, u*7))**3; f = 1 - suave((u - .35)/.65); d['Columna2'] = (c, ry(4*u), V(1.45*a*f, 1.10*a*f**.4, 1.45*a*f)); d['Columna'] = (c, ry(-3*u), V(1.05*a*f, .80*a*f**.4, 1.05*a*f))
    n = max((i for i in range(7) if t >= G_EST[i]), default=None)
    if n is not None: d.update(estallido(t, G_EST[n], lugar(n) + V(0, .35, 0), 2.6 if n == 6 else 1.15, .30 if n == 6 else .22, n, nom='Choque' if n % 2 else 'ChoqueV')); d.update(aro_(t, G_EST[n], lugar(n) + V(0, .02, 0), 3.5 if n == 6 else 1.25, .70 if n == 6 else .32, .2))
    al = lambda i: pos[f"Pri{'D' if i % 2 else 'I'}{(i*4) % 9}b"]; d.update(estrellas(t, .90, .95, al, lambda i: CIELO_E + V(.9*math.cos(i*2.4), .5*.9*math.sin(i*2.4), .9*math.sin(i*2.4)), 12, 0, .10, .5, 1.8, .035, 7) if .88 < t < 2.5 else va_viene(t, T_EST, .40, 4.9)); return junta(d, brillo(t, .90, pos['Cabeza'] + V(0, .35, .45), 0, 2.4, .36), {k: v for k, v in polvo(t, g, c, 6, 2.3, .65, abre=1.0).items()})

# ------------------------------------------------------------------------------ le pegan arriba
T_IAI = .95
def _impacto_aire():
    h = con(FL(), raiz=(0, H + .06, -.26), raiz_g=(-24, 6, 8), cadera=(0, -.06, -.04), torso=(-14, 10, 0), cabeza=(-6, 6, 6), parpadoD=.9, parpadoI=.8, boca=22, sombrero=(.09, -12, 5), nina=.5, **alas_vuelo(.98, 1.86, .16), cejaD=.16, cejaI=.16, libC=(1.5, 2.9, -.4, 30, 20, 30, .9, 1, 0, 0)); c = con(FL(), raiz=(0, H - .10, .02), raiz_g=(13, -4, -10), cadera=(0, -.30, 0), torso=(20, 0, 0), cabeza=(2, 0, -4), parpadoD=.05, parpadoI=.05, nina=.5, boca=14)
    def suma(p, t): k = tramo(t, .10, .72, .06, .22); a = TAU*(t - .1)*3.0; mas(p, manoD=(0, .34*math.sin(a)*k, .30*math.cos(a)*k, *[0]*14), manoI=(0, .34*math.sin(a + 1.6)*k, .30*math.cos(a + 1.6)*k, *[0]*14), raiz_g=(0, 0, 7*math.sin(a*.8)*k))
    return claves([(0, F0()), (.08, h), (.18, h), (.46, c), (T_IAI, F0())], suma=suma, atraso=dict(cadera=0, giro=0))
def fx_impacto_aire(t, W, pos): c = V(.06, H + 1.28, .66); return junta(polvillo(t, T_IAI), estallido(t, .02, c, .95, .22, .3), plumones(t, .03, c - V(0, 0, .1), 6, .80, 12, 1.3))

T_DRB, Z_DRB = 3.50, -.62
def _derribado():
    al = lambda **k: con(FL(), **{**dict(viento=.4), **k}); h = al(raiz=(0, H + .22, -.20), raiz_g=(-46, 0, 0), cadera=(0, -.04, 0), torso=(-14, 0, 0), cabeza=(-4, 0, 0), parpadoD=1, parpadoI=1, boca=30, sombrero=(.16, -18, 6), **alas_vuelo(.92, 1.80, .30), **COLG, libre=(1, .10, .85, .35, .1, .85, -.5), cara_b=(.42, .9, .1)); m_ = al(raiz=(0, 1.02, -.44), raiz_g=(-190, 0, 0), torso=(16, 0, 0), cabeza=(24, 0, 0), parpadoD=1, parpadoI=1, boca=24, sombrero=(.12, -10, 4), **alas_vuelo(.86, 1.50, .40), **COLG, libre=(1, .0, .20, .30, .95, .30, .1))
    s = con(GU(), raiz=(0, -.345, Z_DRB), raiz_g=(-360, 0, 0), torso=(-8, 0, 0), giro=(-10, 0, 0), cabeza=(12, 0, 0), sombrero=(-.045, 15, -7), parpadoD=1, parpadoI=1, boca=10, pieD=pie(.10, .345, .46, 0, 26, -26, -10), pieI=pie(-.10, .345, .42, 0, -26, -26, -10), manoD=mano((.74, .74, -.05), (0, .4, .9), (.5, -.75, .2), .1, 'R', polo=(1, .2, -.6)), manoI=mano((-.74, .74, -.05), (0, .4, .9), (-.5, -.75, .2), .1, 'R', polo=(1, .2, -.6)), alaD=(.45, .7, -1, -.2, .5), alaI=(.45, .7, -1, -.2, .5), tamB=B_, mundo=1.0,
            libA=(-1.35, 1.9, -.5, -60, 0, 14, .4, .6, 0, 0), libB=(-1.5, 1.0, .1, 22, 0, -6, .6, .4, 0, 0), libC=(-.45, 2.75, -1.25, 150, 0, 0, .6, 1, 0, 0), libre=(1, .05, 3.9, Z_DRB + .10, .97, .25, .1), cara_b=(0, .3, 1))
    s2 = con(s, libre=(1, .04, 2.36, Z_DRB + .06, .99, .06, .05), cabeza=(14, 0, 0)); bo = con(s, libre=(1, .06, 2.02, Z_DRB + .08, .98, -.10, .05), cabeza=(24, 0, 4), sombrero=(-.09, 17, -4), torso=(4, 0, 0), raiz=(0, -.375, Z_DRB), boca=16); re = con(s, libre=(1, .50, 1.72, Z_DRB + .55, .75, .62, .10), cabeza=(8, -10, -8)); fl_ = con(s, libre=(1, .98, .98, Z_DRB + .52, .05, .99, .05), cara_b=(0, 0, 1), tamB=1.15, cabeza=(6, 10, 8), parpadoD=.30, parpadoI=.12, nina=.6, sombrero=(-.02, 8, -10), equis=0)
    le = con(s, mundo=1.0, libre=(0, .98, .98, Z_DRB + .52, .05, .99, .05), cara_b=(0, 0, 1), tamB=1.0, manoD=baston((.80, .40, Z_DRB + .52), (.05, 1, -.05), (.2, -.3, .9), u=-.20), cabeza=(-2, 0, 0), parpadoD=-.03, parpadoI=-.03, nina=.55, sombrero=(.03, -8, 0), manoI=mano((-.40, 1.72, Z_DRB + 1.0), (-.6, .3, .7), (.40, .88, .10), .5, 'R', polo=(1, -.4, .1))); pa = con(GU(), raiz_g=(-360, 0, 0), cadera=(0, -.22, -.04), torso=(24, 0, 0), cabeza=(-8, 0, 0), raiz=(0, 0, -.10), parpadoD=.3, parpadoI=.3, cenoD=20, cenoI=20)
    def suma(p, t):
        k = tramo(t, 1.24, 2.40, .15, .3); a = TAU*(t - 1.24)/.72; mas(p, cabeza=(4*math.cos(a)*k, 6*math.sin(a)*k, -9*math.sin(a)*k), mirada=(10*math.cos(a)*k, 10*math.sin(a)*k)); p['perla'][1] = 360*t/T_DRB
    fin = con(G0(), raiz_g=(-360, 0, 0)); return claves([(0, F0()), (.08, h), (.16, h), (.38, m_), (.60, s), (.72, s), (.98, s2), (1.14, bo), (1.22, bo), (1.50, re), (1.78, fl_), (2.36, fl_), (2.66, le), (2.86, le), (3.12, pa), (T_DRB, fin)], suma=suma, atraso=dict(cadera=0, giro=0, cabeza=.01, manoD=0, manoI=0))
def fx_derribado(t, W, pos):
    c = V(.04, H + 1.25, .66); d = junta(polvillo(t, k=1 - suave(t/.2)), estallido(t, .02, c, 1.6, .28, .3, nom='ChoqueV'), plumones(t, .04, c, 6, 1.7, 15, 2.0), {k: v for k, v in polvo(t, .58, V(0, .04, Z_DRB), 6, 1.9, .65, abre=.9).items()}, aro_(t, .58, V(0, .03, Z_DRB), 2.0, .5), estallido(t, 1.12, V(0, 2.02, Z_DRB + .10), .75, .20, .5)); h = pos['Sombrero'] + W['Sombrero'] @ V(0, .40, 0); k = suave((t - 1.20)/.2)*(1 - suave((t - 2.40)/.25))
    if k > .01: d.update({f'Vuelta{i}': (h + V(math.cos(TAU*(i/4 + t*.75))*.80, .06*math.sin(9*t + i), math.sin(TAU*(i/4 + t*.75))*.72), ry(-TAU*(i/4 + t*.75)), 1.7*k) for i in range(4)})
    return d

T_ATE = 1.60
def _aterrizar():
    a = con(FL(), cadera=(0, -.36, 0), torso=(24, 6, 0), cabeza=(8, 0, 0)); b = con(FL(), raiz=(0, H + .26, .02), raiz_g=(-6, 0, 0), cadera=(0, 0, 0), giro=(0, 0, 0), torso=(-6, 0, 0), cabeza=(16, 0, 0), **alas_vuelo(1.10, 1.66, .10), **COLG, viento=.2, tela=(.7, 50), libre=(1, .55, .10, .20, .25, .60, -.75), cara_b=(.2, .5, .8)); c = con(b, raiz=(0, .62, .0), libre=(1, .92, 1.08, .55, .05, .98, -.05), cara_b=(-.2, 0, 1), tamB=1.10, pieD=pie(.045, .04, .15, 0, 14, 10), pieI=pie(-.060, .08, -.05, 0, -24, 14), raiz_g=(-3, 0, 0), **{'manoD': mano((1.02, 1.62, .16), (0, .95, -.1), (.8, .3, .4), .3, 'R', polo=(1, -.5, -.7)), 'manoI': mano((-1.10, 1.74, .10), (0, .95, -.3), (-1, .22, .10), .06, 'R', polo=(1, -.5, -.7))})
    d = con(GU(), cadera=(0, -.22, .0), torso=(22, 0, 0), cabeza=(-6, 6, 0), giro=(5, -10, 0), alaD=(.6, .3, -1, -.3, .5), alaI=(.8, .3, -1, -.2, .5), manoI=mano((-.92, 1.16, .30), (.1, .92, -.1), (-.8, .1, .4), .08, 'R', polo=(1, -.5, -.6)), sombrero=(-.02, 5, 0))
    return claves([(0, F0()), (.20, a), (.26, a), (.46, b), (.98, c), (1.10, d), (1.20, d), (T_ATE, G0())], suma=lambda p, t: p['perla'].__setitem__(1, 720*t/T_ATE), atraso=dict(cadera=0, giro=0))
def fx_aterrizar(t, W, pos): return junta(polvillo(t, k=1 - suave(t/.3)), {k: v for k, v in polvo(t, 1.05, V(0, .04, .02), 5, 1.1, .5, abre=.9).items()}, brillo(t, .96, pos['ManoD'] + V(0, .1, .1), 0, 1.1, .28), plumones(t, .50, V(0, H + 1.2, 0), 4, .98, 5, 1.2))


# ------------------------------------------------------------------------------ lista
def estelas_aire(m, e, ine):
    R = e.R; az = random.Random(16)
    def noche(m, i, sec):
        for j in range(8):
            k = az.uniform(1.2, 6.8); a = int(k); q = mz(sec[a], sec[a + 1], k - a); w = az.uniform(.15, .90); p = mz(q[0], q[2], w); n = np.cross(q[2] - q[0], sec[a + 1][0] - sec[a][0])
            if np.linalg.norm(n) > 1e-9: n = uni(n); [R.chispita(m, p + n*l*(.016 + .004*l), n*l, az.uniform(.018, .050), 'Brillo' if j % 2 else 'Chispa', col=R.G0 if j % 2 else R.O0) for l in (1, -1)]
    def bordes(W, pos): c = cola(W, pos, .92); s = W['raiz_'] if 'raiz_' in W else W[e.raiz]; return c + s[:, 0]*.46, c - s[:, 0]*.46                       # una ola de noche del ancho de la pluma
    f = _rasante(); g = lambda t: {**f(t), 'tic': np.array([t, T_RAS])}
    ESTELAS['EstelaC'] = estela(m, e, ine, 'EstelaC', g, .60, 1.46, bordes, 12, 1.0, mat='Pelo', mat2='Magia', dura=.42, barre=.25, cols=(R.V3, R.V0), adorno=noche)
    ESTELAS['EstelaD'] = estela(m, e, ine, 'EstelaD', g, 1.86, 2.68, bordes, 12, 1.0, mat='Pelo', mat2='Magia', dura=.42, barre=.25, cols=(R.V3, R.V0), adorno=noche)
def clips_aire(e, R):
    FF = ('F', 'F')
    return [('Flotar_loop', T_FLO, p_flotar, fx_flotar, 30, 'F'), ('Despegar', T_DSP, _despegar(), fx_despegar, 30, ('G', 'F')), ('Rasante', T_RAS, _rasante(), fx_rasante, 60, FF), ('Lanza_pluma', T_LAN, _lanza(), fx_lanza, 60, FF), ('Lluvia_de_plumas', T_LLP, _plumas(), fx_plumas, 60, FF), ('Rayo_de_luna', T_RAY, _rayo(), fx_rayo, 30, FF),
            ('Bombazo', T_BOM, _bombazo(), fx_bombazo, 60, FF), ('Lluvia_de_estrellas', T_EST, _estrellas(), fx_estrellas, 30, FF), ('Impacto_aire', T_IAI, _impacto_aire(), fx_impacto_aire, 30, FF), ('Derribado', T_DRB, _derribado(), fx_derribado, 30, ('F', 'G')), ('Aterrizar', T_ATE, _aterrizar(), fx_aterrizar, 30, ('F', 'G'))]
