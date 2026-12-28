"""El guion de la película, toma por toma."""
import esmeralda_cine as K
from esmeralda_cine import *
from esmeralda_clips import con, suma, GUARDIA, ERGUIDO, ALAS, CALMA
RUGE = (.98, .98)
def anclado(P, x, z, rumbo):
    """La misma postura en otro lugar y mirando hacia otro lado (los pies van en medidas del piso)."""
    P = {**BASE, **P}; R = RY(rumbo); r = R @ V(P['raiz'][0], 0, P['raiz'][1]); o = {}
    for q, b in PIE0.items(): f = P['pies'].get(q) or (P['raiz'][0] + b[0], P['raiz'][1] + b[1], P['rumbo'], 0, 0); v = R @ V(f[0], 0, f[1]); o[q] = (v[0] + x, v[2] + z, f[2] + rumbo, f[3], f[4])
    return {**P, 'raiz': (r[0] + x, r[2] + z), 'rumbo': P['rumbo'] + rumbo, 'pies': o}
clipf = lambda n: C.CLIPS[n][2]
salto = lambda t, a, b, h: 4*h*((t - a)/(b - a))*(1 - (t - a)/(b - a)) if a < t < b else 0.0
TIERRA = (.50, .40, .36); TIERRA_N = (.10, .20, .17)
def sacude(F, S, t, t0, p, fuerza=1.0, noche=False, sem=0, cristales=True):
    """Golpe pesado contra el piso: onda, polvo, piedras y grietas que brillan."""
    q = t - t0
    if q <= 0: return
    x, _, z = p; pol = TIERRA_N if noche else TIERRA; F.post.polvareda(q, p, int(26*fuerza), 3.0*fuerza, sem, pol, 1.9, 1.3*fuerza, .50, .95*fuerza, .35); F.salpica(q, p, int(34*fuerza), 8.2*fuerza**.5, sem, .15*fuerza, gema=.35); F.post.chispas(q, V(x, .2, z), int(34*fuerza), 9*fuerza, sem, CLARO if noche else (1, .8, .5), .7); k = q/.55
    if k < 1: F.onda(x, z, 1.0 + 9.5*fuerza*(1 - (1 - k)**2), 1.1*(1 - k*.6), 1.6*(1 - k)**1.3, VERDE_L if noche else (.55, .95, .62), grosor=1.6)
    F.luz(V(x, 1.0, z), (.45, 1, .62), 420*math.exp(-q*9)*fuerza, .5)

# =================================================================== ataques con el cuerpo (atardecer)
@toma('01_zarpazo', 2.75, rotulo=(1, 'Zarpazo', 'Sal del abanico rojo hacia atrás'), golpes=[(1.27, 1.0)])
def _(S):
    S.drag = clipf('Zarpazo'); G = S.c.G; S.gato = Cuento(G, [(0, 'Guardia_loop', 1), (1.29, 'Impacto_fuerte_x2', 2), (1.95, 'Guardia_loop', 1)], [(0, -.1, 5.2), (1.28, -.1, 5.2), (1.80, -4.4, 6.9, 'd'), (2.75, -4.5, 7.0)], (0, 1), lambda t: salto(t, 1.28, 1.72, .95), lambda t: RY(-300*entra(t, 1.28, 1.8)))
    S.camk((0, (8.2, 2.7, 11.8), (-.3, 2.7, 3.0), 44), (1.15, (7.6, 2.4, 11.6), (-.4, 2.5, 3.4), 43), (1.6, (7.4, 2.3, 12.0), (-1.2, 2.3, 3.9), 45, 0), (2.75, (7.2, 2.3, 12.2), (-1.3, 2.4, 3.8), 45))
    def fx(t, F, pu):
        F.cono(0, .9, -6, 118, 5.0, (t - .2)/1.05, entra(t, .12, .3)*(1 - entra(t, 1.27, 1.4)))
        for k, (dy, a) in enumerate(((0, 2.6), (.24, 1.8), (-.16, 1.8), (.46, 1.1))): S.estela(F, 'manoD', t, 1.10, 1.46, a, .22, 'corazon', .62 - .1*k, VERDE_L if k else CLARO, dy)
        F.post.polvareda(t - 1.24, pu('manoD')*V(1, 0, 1), 12, 1.6, 3, TIERRA, 1.2, .5, .4, .7); F.salpica(t - 1.26, V(.2, .1, 4.4), 16, 6.5, 4, .10, dire=(-1, .55, .35), abre=.7); F.post.chispas(t - 1.27, V(-.2, 1.1, 5.0), 26, 9, 5, (1, .85, .6), .5, dire=(-1, .4, .2)); F.post.brillo(V(-.2, 1.2, 5.0), .75, 2.6*math.exp(-max(0, t - 1.27)*14)*(t > 1.26), CLARO)
    S.fx = fx
@toma('02_dentellada', 2.6, rotulo=(2, 'Dentellada', 'Salta hacia atrás cuando abre la boca'), golpes=[(1.21, .8)])
def _(S):
    S.drag = clipf('Dentellada'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.98, 'Salto', 1.3), (1.2, 'Aire_loop', 1), (1.45, 'Aterriza', 1), (1.85, 'Guardia_loop', 1)], [(0, .1, 6.9), (1.0, .1, 6.9), (1.47, .5, 10.9, 'l'), (1.75, .5, 11.2, 'd')], (0, 0), lambda t: salto(t, 1.0, 1.47, 1.35))
    S.camk((0, (9.6, 2.2, 10.2), (0, 2.8, 4.9), 43), (1.05, (9.2, 1.7, 10.6), (0, 2.6, 5.4), 42), (1.35, (8.7, 1.6, 11.0), (.1, 2.0, 7.0), 41), (2.6, (8.5, 1.8, 11.4), (.1, 2.3, 7.0), 42))
    def fx(t, F, pu):
        F.franja(0, 0, 0, 8.4, 2.5, (t - .2)/1.0, entra(t, .15, .35)*(1 - entra(t, 1.21, 1.34)), desde=4.2); b = pu('boca'); q = t - 1.20; F.post.chispas(q, b, 40, 10, 7, (1, .9, .7), .55); F.post.brillo(b, .8, 1.8*math.exp(-max(0, q)*16)*(q > -.01), (1, .85, .6)); F.luz(b + V(0, 0, .5), (1, .9, .7), 260*math.exp(-max(0, q)*12)*(q > -.01)); F.post.polvareda(q, V(b[0], .1, b[2]), 14, 1.9, 8, TIERRA, 1.3, .7, .40, .7, .5); F.post.polvareda(t - 1.0, V(.1, 0, 6.9), 7, .8, 9, TIERRA, .8, .4, .35, .45); F.post.polvareda(t - 1.47, V(.5, 0, 11), 8, .9, 10, TIERRA, .8, .3, .35, .45)
    S.fx = fx
@toma('03_coletazo', 3.0, rotulo=(3, 'Coletazo', 'Salta por encima de la cola'), golpes=[(1.42, .9)])
def _(S):
    S.drag = clipf('Coletazo'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.12, 'Salto', 1.2), (1.36, 'Aire_loop', 1), (1.86, 'Aterriza', 1), (2.25, 'Guardia_loop', 1)], [(0, .2, 6.4), (3, .2, 6.4)], (0, 0), lambda t: salto(t, 1.16, 1.88, 2.5))
    S.camk((0, (8.6, 5.0, 14.2), (0, 1.9, 2.4), 45), (1.1, (8.0, 4.4, 14.0), (0, 1.9, 2.8), 45), (1.9, (6.8, 3.6, 14.2), (0, 1.9, 3.2), 46), (3, (6.6, 3.6, 14.2), (0, 2.2, 2.6), 46))
    def fx(t, F, pu):
        F.circulo(0, 0, 8.6, (t - .2)/1.05, entra(t, .15, .35)*(1 - entra(t, 1.55, 1.7))); c = pu('cola'); v = pulso(t, 1.02, 1.12, 1.75, 1.95)
        for dy, a, w in ((0, 2.2, .9), (.25, 1.3, .7), (-.2, 1.2, .8)): S.estela(F, 'cola', t, 1.02, 1.85, a, .24, 'corazon', w, VERDE_L, dy)
        for i in range(9):
            t0 = 1.06 + i*.085; p = S.en('cola', t0)*V(1, 0, 1); F.post.polvareda(t - t0, p, 6, .9, 20 + i, TIERRA, 1.3, .8, .42, .8); F.salpica(t - t0, p, 5, 5, 40 + i, .09)
        F.post.chispas(t - 1.42, S.en('cola', 1.42), 20, 7, 12, (1, .85, .6), .5)
    S.fx = fx
@toma('04_derrumbe', 3.1, rotulo=(4, 'Derrumbe', 'Aléjate del círculo antes de que caiga'), golpes=[(1.45, 2.6)])
def _(S):
    S.drag = clipf('Derrumbe'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.75, 'Sorpresa_x2', 1.6), (1.47, 'Cae_x2', 1.7), (2.6, 'Caido_loop', 1)], [(0, -1.2, 6.6), (1.47, -1.2, 6.6), (2.05, -2.6, 10.6, 'd'), (3.1, -2.7, 10.8)], (0, 0), lambda t: salto(t, 1.47, 2.0, 1.7))
    S.camk((0, (6.4, 1.5, 13.8), (-.1, 3.6, 1.6), 48), (1.0, (5.9, 1.0, 13.2), (-.1, 4.9, 1.2), 52), (1.32, (5.9, 1.0, 13.2), (-.1, 4.9, 1.2), 52), (1.6, (6.0, 1.4, 14.8), (-.9, 2.8, 3.2), 53), (3.1, (6.0, 2.0, 16.0), (-1.1, 2.7, 4.2), 53))
    def fx(t, F, pu):
        F.circulo(0, 3.0, 5.4, (t - .25)/1.2, entra(t, .2, .4)*(1 - entra(t, 1.45, 1.55))); sacude(F, S, t, 1.45, V(0, .1, 2.6), 1.25, sem=50)
        for i in range(11): a = TAU*(i + .3)/11; d = 4.6 + .7*math.sin(i*2.3); k = entra(t, 1.46 + .012*i, 1.66 + .012*i)*(1 - .9*entra(t, 2.55 + .03*i, 3.0)); F.racimo(math.sin(a)*d, 2.6 + math.cos(a)*d*.82, 1.5 + .5*math.sin(i*1.7), k, 60 + i, 5, .5)
    S.fx = fx; S.piso = lambda t: .3 + 2.2*math.exp(-max(0, t - 1.45)*3.5)*(t > 1.45)
@toma('05_aletazo', 2.8, rotulo=(5, 'Aletazo', 'Te empuja lejos: no te pares de espaldas al borde'), golpes=[(1.27, .9)])
def _(S):
    S.drag = clipf('Aletazo'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.05, 'Muro_x2', 1.3), (2.45, 'Guardia_loop', 1)], [(0, .6, 6.8), (1.27, .6, 6.8), (2.05, 1.2, 12.2, 'd'), (2.8, 1.2, 12.4)], (0, 0))
    S.camk((0, (-6.4, 2.6, 14.2), (.4, 4.2, 1.2), 50), (1.05, (-6.2, 2.3, 14.4), (.4, 4.9, 1.0), 54), (1.4, (-6.4, 2.3, 15.4), (.4, 3.7, 3), 54), (2.8, (-6.6, 2.4, 16.2), (.5, 3.5, 3.2), 53))
    V_ = [(azar(900 + i).uniform(-44, 44), azar(950 + i).uniform(.25, 3.6), azar(970 + i).uniform(0, .42), azar(990 + i).uniform(9, 14)) for i in range(34)]
    def fx(t, F, pu):
        F.cono(0, 1.2, 0, 92, 11.5, (t - .25)/1.0, entra(t, .2, .4)*(1 - entra(t, 1.3, 1.45)))
        for i, (a, y, dt, L) in enumerate(V_):
            q = (t - 1.22 - dt)/.55
            if not 0 < q < 1: continue
            u = np.linspace(max(0, q*1.5 - .5), min(1, q*1.5), 16); g = np.radians(a*(1 + .15*u)); d = 1.6 + u*L; P = np.stack([np.sin(g)*d, y + .30*np.sin(u*7 + i) + .4*u, 1.0 + np.cos(g)*d], 1); w = .035 + .06*math.sin(i*3.1)**2; F.cinta(P, P + V(0, w, 0), (.75, 1, .85), .85*np.sin(np.linspace(0, math.pi, 16))*math.sin(math.pi*q), 4)
        for i in range(12): g = math.radians(-46 + i*8.4); d = V(math.sin(g), 0, math.cos(g)); F.post.polvareda(t - 1.24 - .02*(i % 4), d*(2.2 + i % 3) + V(0, .05, .6), 7, 1.3, 200 + i, TIERRA, 1.5, .9, .30, 1.15, viento=d*13)
        F.salpica(t - 1.3, V(0, .1, 4.5), 22, 8, 210, .08, dire=(0, .35, 1), abre=1.5)
    S.fx = fx
@toma('06_embestida', 3.0, rotulo=(6, 'Embestida', 'Corre hacia un lado, no hacia atrás'), golpes=[(1.3, .8), (1.6, .8), (1.9, .8)])
def _(S):
    S.drag = clipf('Embestida'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.55, 'Correr_loop', 1.25), (1.35, 'Guardia_loop', 1)], [(0, .2, 8.6), (.55, .2, 8.6), (1.35, -5.6, 9.4, 'l'), (3, -5.6, 9.4)], lambda t: ks(t, (0, 180), (.52, 180), (.68, 278), (1.3, 278), (1.55, 120), (3, 80)))
    S.camk((0, (7.6, 1.9, 17.6), (-.3, 2.6, 4), 42), (1.0, (7.2, 1.5, 17.4), (-.4, 2.5, 4.6), 41), (1.7, (8.0, 1.6, 19.6), (-1.0, 2.6, 11.0), 48), (3.0, (8.8, 2.2, 21.0), (-1.2, 2.9, 12.8), 50))
    def fx(t, F, pu):
        F.franja(0, 1.5, 0, 15.5, 4.4, (t - .2)/1.0, entra(t, .15, .35)*(1 - entra(t, 1.5, 1.8)))
        for i, k in enumerate((.32, .68)): F.salpica(t - k, V(1.0, .1, 1.2), 10, 5.5, 300 + i, .09, dire=(.1, .5, -1), abre=.8); F.post.polvareda(t - k, V(1.0, .1, .8), 8, 1.1, 310 + i, TIERRA, 1.1, .6, .42, .8)
        for i in range(9): t0 = 1.12 + i*.13; z = S.en('corazon', t0)[2] - 1.2; x = .95*(-1)**i; F.post.polvareda(t - t0, V(x, .1, z), 9, 1.3, 320 + i, TIERRA, 1.5, .9, .46, 1.05); F.salpica(t - t0, V(x, .1, z), 7, 6, 340 + i, .11)
        F.post.polvareda(t - 2.05, V(0, .1, 13.8), 18, 2.6, 360, TIERRA, 1.5, 1.0, .45, 1.1); F.post.chispas(t - 2.0, V(0, .1, 13.0), 26, 7, 361, (1, .8, .5), .6, dire=(0, .4, 1))
    S.fx = fx
@toma('07_picada', 4.2, rotulo=(7, 'Picada', 'Sigue la marca: ahí cae'), golpes=[(.62, .7), (2.95, 2.4)])
def _(S):
    S.drag = clipf('Picada'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.0, 'Sorpresa_x2', 1.6), (2.0, 'Correr_loop', 1.25), (2.85, 'Impacto_fuerte_x2', 1.7), (3.7, 'Guardia_loop', 1)], [(0, .3, 7.4), (2.0, .3, 7.4), (2.85, -4.9, 9.8, 'l'), (3.35, -6.2, 10.8, 'd'), (4.2, -6.2, 10.8)], lambda t: ks(t, (0, 180), (1.95, 180), (2.1, 298), (2.85, 298), (3.1, 480), (4.2, 480)), lambda t: salto(t, 2.95, 3.3, .7))
    S.camk((0, (8.6, 1.8, 17.2), (-.4, 3.2, 2), 45), (.6, (8.6, 1.7, 17.2), (-.4, 3.4, 2), 45), (1.5, (8.4, 1.2, 17.2), (0, 9.6, 3.2), 54), (2.2, (8.4, 1.1, 17.4), (0, 11.2, 5.6), 58), (2.52, (8.4, 1.1, 17.6), (0, 11.0, 6), 58), (2.95, (8.2, 1.2, 17.4), (-.8, 3.2, 6.8), 50), (4.2, (8.4, 1.8, 18.2), (-1.4, 3.0, 7.0), 50))
    def fx(t, F, pu):
        F.circulo(0, 6.8, 5.2, (t - 1.0)/1.95, entra(t, .95, 1.2)*(1 - entra(t, 2.95, 3.05))); F.post.polvareda(t - .62, V(0, .1, 0), 22, 3.4, 400, TIERRA, 1.5, 1.0, .5, 1.2, .3); F.salpica(t - .62, V(0, .1, .3), 16, 6, 401, .1); sacude(F, S, t, 2.95, V(0, .1, 6.8), 1.35, sem=410)
        for i in range(9): a = TAU*(i + .5)/9; k = entra(t, 2.96 + .012*i, 3.14 + .012*i)*(1 - .9*entra(t, 3.8, 4.15)); F.racimo(math.sin(a)*4.9, 6.8 + math.cos(a)*4.3, 1.35 + .4*math.sin(i*2.7), k, 420 + i, 5, .5)
    S.fx = fx; S.piso = lambda t: .3 + 2.0*math.exp(-max(0, t - 2.95)*3.5)*(t > 2.95)
@toma('08_bajo_la_garra', 3.8, rotulo=(8, 'Bajo la garra', 'El único agarre: 1 segundo de stun y te suelta'), golpes=[(1.25, 1.5)])
def _(S):
    S.drag = clipf('Bajo_la_garra'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.18, 'Caido_loop', .8), (2.62, 'Levanta', 1.15), (3.5, 'Guardia_loop', 1)], [(0, .15, 5.0), (2.65, .15, 5.0), (3.6, -.6, 7.4)], 200)
    S.camk((0, (5.8, 2.4, 11.2), (0, 2.95, 4.0), 46), (1.1, (5.2, 1.8, 10.8), (0, 2.95, 4.0), 46), (1.35, (4.6, 1.4, 10.1), (0, 2.15, 4.5), 45), (2.4, (4.2, 1.4, 9.7), (-.1, 2.1, 4.7), 43), (3.8, (5.0, 1.9, 11.4), (-.2, 2.7, 4.7), 46))
    def fx(t, F, pu):
        F.circulo(.15, 5.0, 1.65, (t - .2)/1.05, entra(t, .15, .35)*(1 - entra(t, 1.25, 1.35))); q = t - 1.25; F.post.polvareda(q, V(.15, .05, 5.0), 18, 1.9, 500, TIERRA, 1.4, .7, .5, .8, .6); F.salpica(q, V(.15, .1, 5.0), 20, 5.2, 501, .08); k = q/.4
        if 0 < k < 1: F.onda(.15, 5.0, .8 + 3.2*k, .5*(1 - k), 1.2*(1 - k), (.55, .95, .62), grosor=.7)
        v = pulso(t, 1.35, 1.5, 2.25, 2.45)
        for i in range(6): a = i*TAU/6 + t*4.2; F.post.brillo(V(.15 + math.sin(a)*.62, 1.02 + .07*math.sin(a*2), 6.05 + math.cos(a)*.42), .085, 1.7*v, (1, .92, .45))
    S.fx = fx

# =================================================================== ataques de esmeralda (noche de tormenta)
NO = dict(ira=1)
def cargado(t, t0, t1, t2, t3, f=1.0):
    """La luz sube del corazón a la boca entre t0 y t1, y se apaga entre t2 y t3."""
    return dict(cora=1.6 + 2.2*pulso(t, t0, t1, t2, t3), garg=ks(t, (t0, .10, 's'), (t1, 1.12, 'l')), gf=f*pulso(t, t0, t0 + .15, t2, t3), heridas=3.2, furia=1.0, ojo=1.8)
def boca_carga(F, S, t, t0, t1, pu):
    b = pu('boca'); k = pulso(t, t0, t1, t1, t1 + .12); F.post.brillo(b, .55*k + .1, 2.6*k, VERDE_L); rg = azar(8)
    for i in range(14):
        q = (t - t0 - i*(t1 - t0)/20)/.32
        if 0 < q < 1: d = uni(rg.normal(size=3))*(1 - q)*1.7; F.post.chispa(b + d, -d, .22, 1.6*q, CLARO, 1.4)
        else: rg.normal(size=3)
def al_piso(p, d, largo=14.0, y=.08): L = min(largo, (p[1] - y)/max(1e-3, -d[1])) if d[1] < -.01 else largo; return p + d*L, L
@toma('09_aliento', 4.2, rotulo=(9, 'Aliento de esmeralda', 'Corre hacia donde va y sal del abanico: donde pasa, crecen cristales'), **NO)
def _(S):
    S.drag = clipf('Aliento'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.0, 'Correr_loop', 1.3), (2.75, 'Guardia_loop', 1)], [(0, .6, 9.6), (1.0, .6, 9.6), (2.75, -8.6, 9.0, 'l'), (4.2, -8.7, 9.0)], lambda t: ks(t, (0, 180), (.95, 180), (1.12, 267), (2.7, 267), (2.95, 130), (4.2, 130)))
    S.camk((0, (-3.4, 2.7, 17.8), (-.2, 3.6, 3.5), 48), (1.3, (-3.8, 2.3, 17.6), (-.4, 3.4, 4.2), 50), (2.8, (-5.0, 2.4, 17.8), (-2.2, 2.8, 5), 51), (4.2, (-5.2, 2.6, 18.2), (-1.4, 2.9, 5), 50)); S.brillo = lambda t: cargado(t, .35, 1.15, 2.85, 3.3, 1.1)
    hb = lambda t: pulso(t, 1.32, 1.42, 2.72, 2.88); TT = np.arange(1.40, 2.74, .075); S.golpes = [(q, .32) for q in np.arange(1.35, 2.7, .12)]
    def tiro(t): p = S.en('boca', t); d = uni(S.dire('cabeza', t) + V(0, -.12, 0)); return p, *al_piso(p, d, 13.5)
    def fx(t, F, pu):
        F.cono(0, 3.0, 0, 66, 9.6, (t - .2)/1.1, entra(t, .15, .35)*(1 - entra(t, 1.5, 1.9))); boca_carga(F, S, t, .45, 1.30, pu); h = hb(t)
        if h > .01:
            p, b, L = tiro(t); F.haz(p, b, .20, .85, 1.15*h, t); F.luz(p + V(0, .2, .4), (.2, 1, .5), 420*h); F.luz(mz(p, b, .55) + V(0, .8, 0), (.2, 1, .5), 520*h, .6); F.luz(b + V(0, .9, -.4), (.35, 1, .6), 900*h, .6); F.post.brillo(b + V(0, .3, 0), 1.5, 1.1*h); F.post.brillo(p, .55, 1.6*h, CLARO); rg = azar(int(t*FPS)*7 + 1); m = ejes(uni(b - p))
            for i in range(26): u = rg.random(); a = rg.uniform(0, TAU); r = mz(.2, .95, u)*rg.uniform(.6, 1.35); F.esquirla(mz(p, b, u) + (m[:, 0]*math.cos(a) + m[:, 1]*math.sin(a))*r, b - p + rg.normal(0, 1.2, 3), rg.uniform(.02, .055), rg.uniform(.18, .5), i, 1.5)
            for i in range(20): F.post.chispa(b + V(*rg.normal(0, .35, 3))*V(1, .4, 1) + V(0, .3, 0), uni(rg.normal(size=3) + V(0, .9, 0))*rg.uniform(1, 5), .13, 1.6, CLARO, 1.5)
            F.post.humo(b + V(0, .5, 0), 1.5, .26*h, (.10, .62, .32), int(t*FPS), t*40)
        for i, q in enumerate(TT):
            if t < q: break
            _, b, L = tiro(q); k = entra(t, q + .02, q + .30)*(1 - .35*entra(t, 3.7, 4.2)); d = uni(V(b[0], 0, b[2] - 3)); F.racimo(b[0], b[2], 1.15 + .75*math.sin(i*2.4)**2, k, 700 + i, 5, .5 + 1.6*math.exp(-(t - q)*3.5), 0, .7); F.salpica(t - q, b, 4, 5.5, 720 + i, .09, gema=.8); F.post.polvareda(t - q, b, 3, .8, 740 + i, (.08, .30, .19), 1.7, 1.5, .34, 1.0)
    S.fx = fx
@toma('10_raices', 3.1, rotulo=(10, 'Raíces de cristal', 'Párate entre dos franjas'), golpes=[(1.12, 1.0), (1.35, .7), (1.55, .7)], **NO)
def _(S):
    S.drag = clipf('Raices'); O = V(-1.05, 0, 3.2); an = (16, -17, 50); T0 = (1.14, 1.34, 1.54); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.35, 'Correr_loop', 1.1), (1.0, 'Guardia_loop', 1), (1.5, 'Sorpresa_x2', 1.8), (2.5, 'Guardia_loop', 1)], [(0, 2.0, 11.0), (.35, 2.0, 11.0), (1.0, -1.2, 10.2, 'l'), (3.1, -1.2, 10.2)], lambda t: ks(t, (0, 190), (.3, 190), (.45, 255), (.95, 255), (1.15, 178), (3.1, 178)))
    S.camk((0, (5.8, 4.8, 17.4), (-.2, 2.3, 4.8), 46), (1.1, (5.2, 4.2, 17.0), (-.2, 2.1, 5.2), 45), (3.1, (3.6, 3.8, 17.4), (-.1, 2.0, 5.4), 46)); S.brillo = lambda t: {**cargado(t, 0, 1, 1, 1, 0), 'cora': 1.6 + 2.5*pulso(t, .5, 1.1, 1.4, 2.0)}
    def fx(t, F, pu):
        for a, q in zip(an, T0): F.franja(O[0], O[2], a, 12.2, 1.7, (t - .2)/(q - .2), entra(t, .15, .35)*(1 - entra(t, q + .1, q + .35)), desde=.6)
        sacude(F, S, t, 1.12, O + V(0, .1, 0), .45, True, 800)
        for j, (a, q) in enumerate(zip(an, T0)):
            g = math.radians(a); d = V(math.sin(g), 0, math.cos(g))
            for i in range(12):
                t0 = q + i*.028; p = O + d*(1.2 + i*.98); k = entra(t, t0, t0 + .13)*(1 - entra(t, 2.55 + i*.02, 2.95 + i*.02)); L = 1.5 + 1.1*math.sin(i*1.9 + j)**2; 
                if k > .01: lado = (-1)**i; w = V(d[2], 0, -d[0])*lado; F.cristal(p - V(0, .15, 0) + w*.22, V(d[0]*.55, 1, d[2]*.55) + w*.35, L*.15, L, k, 810 + j*20 + i, .45 + 2.2*math.exp(-(t - t0)*5)); F.cristal(p - V(0, .15, 0) - w*.30, V(d[0]*.35, 1, d[2]*.35) - w*.65, L*.10, L*.62, k, 880 + j*20 + i, .45 + 2.0*math.exp(-(t - t0)*5)); F.cristal(p + d*.4 - V(0, .15, 0) + w*.05, V(d[0]*.9, 1, d[2]*.9), L*.08, L*.5, k, 940 + j*20 + i, .5)
                F.salpica(t - t0, p, 3, 5, 830 + j*20 + i, .10, gema=.6); F.post.polvareda(t - t0, p, 2, .5, 860 + j*20 + i, TIERRA_N, 1.2, .9, .36, .7)
            u = (t - q)/.4
            if 0 < u < 1.4: F.luz(O + d*(1 + 11*min(1, u)) + V(0, 1.0, 0), (.3, 1, .55), 620*(1 - u/1.4), .5)
    S.fx = fx
@toma('11_lluvia', 3.9, rotulo=(11, 'Lluvia de esquirlas', 'Muévete entre los círculos'), **NO)
def _(S):
    S.drag = clipf('Lluvia'); rg = azar(61); C_ = [(-3.4, 6.4), (.2, 5.4), (3.6, 7.0), (-1.3, 8.7), (2.0, 10.2), (-4.6, 10.4), (5.6, 10.8), (-1.6, 12.6), (4.4, 4.2), (-6.4, 7.2)]; TH = [1.75 + .105*i for i in range(10)]; S.golpes = [(q, .45) for q in TH]
    S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.15, 'Correr_loop', 1.2), (2.05, 'Guardia_loop', 1), (2.30, 'Correr_loop', 1.2), (2.95, 'Guardia_loop', 1)], [(0, .3, 10.4), (1.15, .3, 10.4), (2.05, -.0, 7.2, 'l'), (2.3, 0, 7.1), (2.95, 1.6, 8.0, 'l'), (3.9, 1.7, 8.0)], lambda t: ks(t, (0, 180), (2.25, 184), (2.4, 65), (2.9, 65), (3.1, 190), (3.9, 190)))
    S.camk((0, (7.4, 3.6, 17.6), (-.2, 3.6, 3.4), 47), (.75, (7.4, 3.4, 17.6), (-.2, 4.4, 3.2), 50), (1.35, (7.0, 4.4, 17.6), (-.1, 4.0, 4.4), 52), (3.9, (6.0, 5.2, 17.8), (-.1, 2.2, 5.8), 48)); S.brillo = lambda t: {**cargado(t, 0, 1, 1, 1, 0), 'heridas': 3.2 + 7*pulso(t, .3, .75, 1.1, 1.6), 'cora': 1.8 + 1.5*pulso(t, .3, .7, 1.1, 1.5)}
    def fx(t, F, pu):
        for (x, z), q in zip(C_, TH): F.circulo(x, z, 1.35, (t - .95)/(q - .95), entra(t, .9, 1.1)*(1 - entra(t, q, q + .12)))
        for i in range(34):
            r = azar(1000 + i); t0 = .66 + r.uniform(0, .38); q = t - t0
            if 0 < q < .75: o = S.en('lomo', t0) + V(r.uniform(-.5, .5), r.uniform(-.1, .5), r.uniform(-1.6, 1.0)); v = V(r.uniform(-3.4, 3.4), r.uniform(13, 21), r.uniform(-2, 5)); F.esquirla(o + v*q, v, .075, .95*r.uniform(.6, 1.2), i, 1.6); F.post.chispa(o + v*q, v, .06, 1.1, VERDE_L, 2.2)
        F.luz(pu('lomo') + V(0, 1.3, 0), (.2, 1, .5), 700*pulso(t, .4, .8, 1.05, 1.5))
        for i, ((x, z), q) in enumerate(zip(C_, TH)):
            u = (t - (q - .26))/.26; D = uni(V(.10, -1, .16))
            if 0 < u < 1: p = V(x, 0, z) - D*15*(1 - u); F.esquirla(p, D, .24, 3.2, 60 + i, 1.3); F.cinta(np.stack([p - D*(1.0 + k*.5) for k in range(10)]), np.stack([p - D*(1.0 + k*.5) + V(.22, 0, 0) for k in range(10)]), VERDE_L, 1.5*np.linspace(1, 0, 10), 2)
            if t > q: k = 1 - .97*entra(t, q + 1.25, q + 1.6); F.cristal(V(x, -.35, z), -D + V(.06*math.sin(i*3), 0, 0), .25, 2.7, k, 1100 + i, .5 + 3*math.exp(-(t - q)*5)); F.salpica(t - q, V(x, .1, z), 11, 6.2, 1120 + i, .11, gema=.65); F.post.polvareda(t - q, V(x, .1, z), 8, 1.2, 1140 + i, TIERRA_N, 1.3, .9, .40, .75); F.post.chispas(t - q, V(x, .3, z), 14, 7, 1160 + i, CLARO, .5); F.luz(V(x, .8, z), (.3, 1, .55), 420*math.exp(-(t - q)*9), .4)
            if 0 < t - q < .35: g = (t - q)/.35; F.onda(x, z, .4 + 1.7*g, .45*(1 - g), 1.6*(1 - g), VERDE_L, grosor=.5)
    S.fx = fx
TONOS = (np.array([.02, .85, .72]), VERDE_L, np.array([.52, 1.0, .10]))
@toma('12_prisma', 4.0, rotulo=(12, 'Prisma', 'El cristal parte su aliento en tres: quédate entre dos rayos'), **NO)
def _(S):
    S.drag = clipf('Prisma'); PZ = V(.05, 0, 7.0); an = (-36, 0, 36); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.55, 'Correr_loop', 1.1), (1.35, 'Guardia_loop', 1), (1.6, 'Muro_x2', .8), (3.1, 'Guardia_loop', 1)], [(0, -.6, 11.2), (.55, -.6, 11.2), (1.35, -1.95, 12.4, 'l'), (4, -1.95, 12.4)], lambda t: ks(t, (0, 178), (.5, 178), (.65, 310), (1.3, 310), (1.5, 162), (4, 162)))
    S.camk((0, (6.6, 4.4, 18.2), (0, 2.6, 5.2), 46), (1.45, (6.2, 3.9, 18.2), (0, 2.3, 5.8), 46), (4, (4.6, 4.6, 19.4), (-.1, 2.2, 6.0), 47)); S.brillo = lambda t: cargado(t, .75, 1.38, 2.75, 3.2, 1.1); hb = lambda t: pulso(t, 1.56, 1.68, 2.70, 2.86); S.golpes = [(q, .3) for q in np.arange(1.6, 2.7, .14)]
    def fx(t, F, pu):
        kc = entra(t, .42, .72); F.salpica(t - .45, PZ + V(0, .1, 0), 14, 5, 1200, .1, gema=.7); F.post.polvareda(t - .45, PZ, 10, 1.1, 1201, TIERRA_N, 1.3, .8, .4, .8); h = hb(t); br = .4 + 5*h
        if t < 2.92: F.cristal(PZ - V(0, .2, 0), V(0, 1, 0), .62, 3.5, kc, 1210, br, 1.15, .24); [F.cristal(PZ + V(math.sin(a)*.75, -.1, math.cos(a)*.55), V(math.sin(a)*.7, 1, math.cos(a)*.7), .20, 1.1, kc, 1212 + i, .4 + 2*h) for i, a in enumerate((.6, 2.4, 3.9, 5.3))]
        F.franja(PZ[0], 3.2, 0, PZ[2] - 3.6, 1.3, (t - .5)/1.1, entra(t, .5, .7)*(1 - entra(t, 1.6, 1.8)))
        for a in an: F.franja(PZ[0], PZ[2], a, 9.6, 1.5, (t - .5)/1.15, entra(t, .5, .7)*(1 - entra(t, 1.65, 1.9)), desde=.9)
        boca_carga(F, S, t, .85, 1.52, pu); c = PZ + V(0, 1.75, 0)
        if h > .01:
            p = pu('boca'); F.haz(p, c, .20, .30, 1.2*h, t); F.post.brillo(c, 1.5, 1.9*h, CLARO); F.luz(p + V(0, .2, .4), (.2, 1, .5), 380*h); F.luz(c + V(.9, .6, 1.2), (.3, 1, .55), 900*h, .5); rg = azar(int(t*FPS)*5 + 3)
            for j, a in enumerate(an): g = math.radians(a); d = uni(V(math.sin(g), -.11, math.cos(g))); b, L = al_piso(c + d*.5, d, 9.6, .4); F.haz(c + d*.45, b, .16, .52, 1.0*h, t + j, TONOS[j], mz(TONOS[j], (1, 1, 1), .6), j*5); F.luz(b + V(0, .8, 0), tuple(TONOS[j]), 420*h, .5); [F.post.chispa(mz(c, b, rg.random()) + V(*rg.normal(0, .25, 3)), d*8, .07, 1.3, mz(TONOS[j], (1, 1, 1), .4), 1.4) for _ in range(9)]
        F.salpica(t - 2.92, c, 46, 7.5, 1230, .22, gema=.95, vida=1.3); F.post.chispas(t - 2.92, c, 40, 9, 1231, CLARO, .7)
        for j, a in enumerate(an):
            g = math.radians(a)
            for i in range(6): d = 2.4 + i*1.35; t0 = 1.72 + i*.05; F.racimo(PZ[0] + math.sin(g)*d, PZ[2] + math.cos(g)*d, .55 + .35*math.sin(i*2 + j)**2, entra(t, t0, t0 + .25)*(1 - entra(t, 3.4, 3.8)), 1250 + j*10 + i, 4, .6 + 1.5*h, 0, .8)
    S.fx = fx
@toma('13_muralla', 3.4, rotulo=(13, 'Muralla', 'Busca el pasillo sin rojo y deja que la ola pase'), **NO)
def _(S):
    S.drag = clipf('Muralla'); RH = ea.RH; rg = azar(5); cel = []; pas = (4, 27)
    for q in range(-14, 15):
        for r in range(-14, 15):
            x, z = RH*1.5*q, RH*math.sqrt(3)*(r + q/2); d = math.hypot(x, z); a = math.degrees(math.atan2(x, z))
            if 3.7 < d < 12.4 and abs(a) < 78 and not (pas[0] - 1.5 < a < pas[1] + 1.5): cel.append((x, z, d, a, rg.uniform(.75, 1.25), ea.ROCA[rg.integers(5)]*rg.uniform(.9, 1.4), rg.random()))
    S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.4, 'Correr_loop', 1.2), (1.12, 'Guardia_loop', 1), (1.5, 'Sorpresa_x2', 1.7), (2.6, 'Guardia_loop', 1)], [(0, -1.6, 9.4), (.4, -1.6, 9.4), (1.12, 2.35, 8.6, 'l'), (3.4, 2.35, 8.6)], lambda t: ks(t, (0, 170), (.38, 170), (.5, 100), (1.05, 100), (1.25, 195), (3.4, 195)))
    S.camk((0, (-4.4, 5.6, 17.8), (.2, 2.5, 4.4), 46), (1.2, (-3.8, 5.4, 17.8), (.3, 2.6, 4.4), 47), (3.4, (-2.0, 5.0, 18.4), (.6, 2.4, 5.0), 48)); f_ = lambda d: 1.28 + (d - 3.7)/8.7*.85; S.golpes = [(1.3 + i*.14, .6) for i in range(6)]; S.brillo = lambda t: {**cargado(t, 0, 1, 1, 1, 0), 'cora': 1.8 + 2.2*pulso(t, .6, 1.2, 1.5, 2.2)}
    _a = _HEXA = np.arange(6)*TAU/6
    def fx(t, F, pu):
        v = entra(t, .15, .4)*(1 - entra(t, 1.9, 2.2)); F.cono(0, 0, (pas[0] - 78)/2, 78 + pas[0], 12.4, (t - .2)/1.05, v, r0=3.4); F.cono(0, 0, (78 + pas[1])/2, 78 - pas[1], 12.4, (t - .2)/1.05, v, r0=3.4)
        for x, z, d, a, h, col, w in cel:
            q = t - f_(d)
            if not 0 < q < .62: continue
            k = ks(q, (0, 0.0), (.09, 1.0, 'd'), (.24, .92), (.62, 0.0, 'a')); y = 2.5*h*k; R = .64; c, s_ = np.cos(_HEXA)*R, np.sin(_HEXA)*R; P = np.concatenate([np.stack([x + c, np.full(6, -.2), z + s_], 1), np.stack([x + c, np.full(6, y), z + s_], 1)]); T = [t_ for i in range(6) for t_ in ((i, 6 + i, 6 + (i + 1) % 6), (i, 6 + (i + 1) % 6, (i + 1) % 6))]; F.so(P, T, np.repeat(col*np.array([.7, 1.1, 1.3, .9, .6, .8])[:, None], 2, 0), 0); T2 = [(0, i + 1, i) for i in range(1, 5)]; F.so(P[6:], T2, col*1.7, 0); F.cristal(V(x, y - .1, z), V(.1*math.sin(x*9), 1, .1*math.sin(z*9)), .26, 1.05*h, min(1, k*1.1), int(x*50 + z*7) % 999, .5 + 2.2*math.exp(-q*7))
            if w < .30: F.salpica(q, V(x, .1, z), 3, 5.5, int(x*31 + z*17) % 9999, .12, gema=.4)
            if w > .72: F.post.polvareda(q, V(x, .1, z), 3, .7, int(x*13 + z*29) % 9999, TIERRA_N, 1.2, 1.4, .40, .95)
        u = (t - 1.28)/.85
        if 0 < u < 1.1: [F.luz(V(math.sin(math.radians(a))*(3.7 + 8.7*u), 1.6, math.cos(math.radians(a))*(3.7 + 8.7*u)), (.3, 1, .55), 480*(1.1 - u), .7) for a in (-40, 52)]
    S.fx = fx
@toma('14_estrella', 4.6, rotulo=(14, 'Estrella de seis rayos', 'Camina con ella, siempre entre dos rayos'), golpes=[(1.30, .9)], **NO)
def _(S):
    S.drag = clipf('Estrella'); th = lambda t: 8 + 21*max(0, min(t, 3.7) - 1.30); R1 = 12.2; fz = lambda t: pulso(t, 1.26, 1.36, 3.5, 3.85); rad = 7.6
    def pos(t): a = math.radians(th(t) - 28 + (0 if t > 1.3 else 0)); return V(math.sin(a)*rad, 0, math.cos(a)*rad)
    S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.25, 'Correr_loop', .85), (3.72, 'Guardia_loop', 1)], [(0, 0, 0), (1, 0, 0)], lambda t: (lambda a: ks(t, (0, a + 180), (1.2, a + 180), (1.4, a + 100), (3.65, a + 100), (3.9, a + 180), (4.6, a + 180)))(th(t) - 28)); S.gato.donde = pos
    S.camk((0, (-2.8, 6.4, 18.2), (0, 2.4, 3.4), 47), (1.2, (-2.4, 7.6, 17.8), (0, 2.5, 2.6), 49), (4.6, (2.6, 9.0, 17.2), (.1, 1.9, 2.4), 49)); S.brillo = lambda t: {**cargado(t, 0, 1, 1, 1, 0), 'cora': 1.8 + 3.2*pulso(t, .5, 1.25, 3.5, 4.1)}; S.piso = lambda t: 1.0 + 3.0*fz(t)
    def fx(t, F, pu):
        v = entra(t, .15, .4)*(1 - entra(t, 1.30, 1.45)); h = fz(t)
        for k in range(6):
            a = th(t) + k*60; F.franja(0, 0, a, R1, 1.25, (t - .2)/1.1, v, desde=1.6)
            if h < .01: continue
            g = math.radians(a); d = V(math.sin(g), 0, math.cos(g)); l = V(d[2], 0, -d[0]); u = np.linspace(1.5, R1*min(1, max(.1, (t - 1.26)/.16)), 22); fl = .75 + .5*ruido1(u*1.3 - t*9, k); al = h*fl*(1 - ss(R1*.86, R1, u)*.7); B0 = d*u[:, None] + V(0, .06, 0); alt = (1.7 + .5*np.sin(u*1.7 - t*11 + k))
            F.cinta(B0, B0 + V(0, 1, 0)*alt[:, None], VERDE_L, .85*al, 3); F.cinta(B0, B0 + V(0, 1, 0)*(alt*.35)[:, None], CLARO, 1.6*al, 3); F.cinta(B0, B0 + l*.62, VERDE_L, 1.3*al, 2); F.cinta(B0, B0 - l*.62, VERDE_L, 1.3*al, 2); rg = azar(int(t*FPS)*11 + k)
            for i in range(6): q = rg.uniform(1.8, R1); F.post.chispa(d*q + V(0, rg.uniform(.1, 1.8), 0), V(0, rg.uniform(2, 5), 0), .07, 1.2*h, CLARO, 1.4)
            if k in (0, 1, 4, 5): F.luz(d*6.4 + V(0, 1.0, 0), (.2, 1, .5), 300*h, .6)
        q = t - 1.28
        if 0 < q < .5: F.onda(0, 0, 1 + 11*q/.5, .8*(1 - q/.5), 1.6*(1 - q/.5), VERDE_L)
    S.fx = fx
@toma('15_reflejo', 3.8, rotulo=(15, 'Reflejo', 'Golpea dos veces: primero él y después su reflejo'), golpes=[(1.82, .9), (2.72, .9)], **NO)
def _(S):
    z_ = clipf('Zarpazo'); S.drag = clipf('Reflejo'); rx, rz, rr = 6.6, 1.2, -34; S.fant_f = lambda t: anclado(z_(max(0, min(2.6, t - 1.45))), rx, rz, rr); S.fant_a = lambda t: pulso(t, .25, .95, 3.0, 3.6)
    S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.42, 'Salto', 1.4), (1.6, 'Aire_loop', 1), (1.92, 'Aterriza', 1.3), (2.22, 'Correr_loop', 1.3), (2.9, 'Guardia_loop', 1)], [(0, .1, 6.0), (1.45, .1, 6.0), (1.93, 1.0, 8.6, 'l'), (2.2, 1.0, 8.7), (2.9, -4.2, 9.6, 'l'), (3.8, -4.2, 9.6)], lambda t: ks(t, (0, 180), (2.15, 170), (2.3, 280), (2.85, 280), (3.1, 140), (3.8, 140)), lambda t: salto(t, 1.45, 1.93, 1.2))
    S.camk((0, (-4.8, 2.9, 16.2), (2.0, 3.3, 2.0), 49), (1.4, (-4.6, 2.7, 16.2), (2.1, 3.2, 2.2), 49), (3.8, (-5.4, 2.7, 16.6), (1.5, 3.0, 2.8), 50)); M_ = RY(rr); mund = lambda p: M_ @ p + V(rx, 0, rz)
    S.brillo = lambda t: {**cargado(t, 0, 1, 1, 1, 0), 'cora': 1.8 + 2*pulso(t, .1, .6, .9, 1.5)}
    def fx(t, F, pu):
        F.cono(0, .9, -6, 118, 5.0, (t - .6)/1.2, entra(t, .55, .75)*(1 - entra(t, 1.82, 1.95))); o = mund(V(0, 0, .9)); F.cono(o[0], o[2], -6 + rr, 118, 5.0, (t - 1.3)/1.4, entra(t, 1.2, 1.4)*(1 - entra(t, 2.72, 2.85)))
        for k, (dy, a) in enumerate(((0, 2.4), (.24, 1.6), (-.16, 1.6))): S.estela(F, 'manoD', t, 1.65, 2.01, a, .22, 'corazon', .6 - .1*k, VERDE_L if k else CLARO, dy)
        q0 = t - .90                                               # la estela del reflejo: la misma, 0.90 s después y en su lugar
        if 1.65 <= q0 < 2.2:
            T = np.linspace(max(1.65, q0 - .22), min(q0, 2.01), 14)
            if T[-1] > T[0] + .01:
                for dy, a in ((0, 2.4), (.24, 1.6), (-.16, 1.6)): A = np.array([mund(S.en('manoD', q)) for q in T]) + V(0, dy, 0); D_ = np.array([mund(S.en('corazon', q)) for q in T]) - A; D_ /= np.linalg.norm(D_, axis=1, keepdims=True); u = np.linspace(0, 1, 14); F.cinta(A, A + D_*(.6*u**.7)[:, None], CLARO, a*u**1.5*(1 - ss(2.01, 2.2, q0)), 3)
        F.salpica(t - 1.82, V(.2, .1, 4.4), 14, 6, 1500, .1, dire=(-1, .55, .35)); F.post.polvareda(t - 1.82, V(0, .1, 4.4), 10, 1.5, 1501, TIERRA_N, 1.2, .6, .4, .8); p = mund(V(.2, .1, 4.4)); F.salpica(t - 2.72, p, 20, 6, 1502, .11, gema=1.0); F.post.chispas(t - 2.72, p + V(0, .6, 0), 26, 8, 1503); F.luz(mund(V(0, 2.4, 2.6)), (.2, 1, .5), 420*S.fant_a(t), .9); e = pulso(t, .25, .5, .9, 1.3); rg = azar(3)
        for i in range(30): a = V(*rg.normal(0, 1, 3))*V(1.6, 1.4, 2.4) + V(0, 2.8, 0); F.post.brillo(mz(a, mund(a), min(1, max(0, (t - .2 - rg.uniform(0, .3))/.6))), .10, 1.6*e, CLARO)
        for i in range(24): a = mund(V(*rg.normal(0, 1, 3))*V(1.2, 1.2, 2.2) + V(0, 2.6, 0)); q = (t - 3.05 - rg.uniform(0, .3))/.5; (F.esquirla(a + V(0, q*1.2, 0), rg.normal(size=3), .05*(1 - q), .4*(1 - q), i, 1.4) if 0 < q < 1 else None)
    S.fx = fx
@toma('16_corazon', 6.0, rotulo=(16, 'Corazón de la montaña', 'El ataque final: escóndete detrás de un cristal'), golpes=[(4.0, 3.0)], **NO)
def _(S):
    S.drag = clipf('Corazon'); CX = V(-2.5, 0, 8.2); aw = math.degrees(math.atan2(CX[0], CX[2])); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.0, 'Correr_loop', 1.2), (2.75, 'Muro_x2', .9), (4.6, 'Herido_loop', 1), (5.3, 'Guardia_loop', 1)], [(0, 3.6, 8.6), (1.0, 3.6, 8.6), (2.0, 1.2, 11.4, 'l'), (2.8, -2.95, 10.6, 'l'), (4.0, -2.95, 10.6), (4.35, -3.1, 11.2, 'd'), (6, -3.1, 11.2)], lambda t: ks(t, (0, 200), (.95, 200), (1.1, 320), (1.95, 320), (2.1, 262), (2.7, 262), (2.95, 164), (6, 164)))
    S.camk((0, (6.6, 3.6, 18.6), (-.2, 2.8, 4.6), 45), (2.2, (4.2, 3.0, 18.2), (-.5, 2.4, 4.8), 43), (3.8, (2.4, 2.6, 17.6), (-.7, 2.5, 4.6), 40), (4.15, (2.6, 3.0, 19.8), (-.5, 3.3, 4.0), 48), (6, (3.2, 3.6, 20.6), (-.4, 3.0, 4.4), 47))
    ca = lambda t: ks(t, (.5, 0.0), (3.85, 1.0, 'a'), (4.0, 1.0), (4.6, .12), (6, .05)); S.luz = lambda t: (1, 0, ks(t, (0, 1.0), (.6, 1.0), (3.7, .42), (3.98, .42), (4.05, 1.5), (4.9, 1.0))); S.brillo = lambda t: dict(cora=1.6 + 11*ca(t), heridas=3.2 + 5*ca(t), furia=1.0 + 3.0*ca(t), ojo=1.8, garg=1.1*entra(t, 3.8, 4.0), gf=1.2*pulso(t, 3.8, 4.0, 4.7, 5.2)); S.expo = lambda t: 1 + 1.5*math.exp(-max(0, t - 4.0)*7)*(t >= 4.0); S.piso = lambda t: .9 + 1.6*ca(t)*(.6 + .4*np.sin(S.c.A.inc_n*1.2 + t*9)) + 6*math.exp(-max(0, t - 4.0)*3)*(t >= 4)
    def fx(t, F, pu):
        v = entra(t, .5, .8)*(1 - entra(t, 4.0, 4.1)); F.cono(0, 0, aw + 180, 342, 13.6, (t - .6)/3.4, v, r0=.4); F.cono(0, 0, aw, 18, 7.4, (t - .6)/3.4, v, r0=.4); c = pu('corazon'); k = ca(t); kr = 1 if t < 4.12 else 0
        if kr: F.cristal(CX - V(0, .3, 0), V(-.05, 1, .04), .95, 4.0, entra(t, .15, .6), 1600, .35 + 1.0*k, 1.1); [F.cristal(CX + V(math.sin(a)*1.05, -.2, math.cos(a)*.6), V(math.sin(a)*.6, 1, math.cos(a)*.5), .30, 1.7, entra(t, .25, .7), 1601 + i, .35 + .8*k) for i, a in enumerate((.9, 2.2, 3.7, 5.2))]
        F.salpica(t - .2, CX + V(0, .1, 0), 18, 5, 1610, .12, gema=.6); F.post.polvareda(t - .2, CX, 12, 1.3, 1611, TIERRA_N, 1.3, .9, .4, .9)
        if t < 4.0:
            F.bola(c, .25 + 1.05*k, .9*k); F.post.brillo(c, .7 + 1.4*k, 2.2*k, VERDE_L); F.luz(c + V(0, .2, .9), (.2, 1, .5), 1500*k, .5); rg = azar(16)
            for i in range(90):
                f0, a, r, y, T_ = rg.random(), rg.uniform(0, TAU), rg.uniform(4, 12), rg.uniform(.2, 6.5), rg.uniform(.7, 1.25); q = (t/T_ + f0) % 1; q2 = q*q; b = lambda z_: (lambda qq: mz(V(math.sin(a + 2.4*qq)*r, y, math.cos(a + 2.4*qq)*r), c, qq))(z_*z_); p = b(q); F.post.chispa(p, (p - b(max(0, q - .03)))/.03, .055*(1 + q), 1.7*math.sin(math.pi*min(1, q*1.05))*entra(t, .5, 1.6), mz(VERDE_L, CLARO, q), 1.7)
        q = t - 4.0
        if q >= 0:
            for j, (dt, w) in enumerate(((0, 1.0), (.10, .55))):
                u = (q - dt)/.62
                if 0 < u < 1: F.domo(V(0, 0, 0), 1.5 + 17*(1 - (1 - u)**2.2), 1.9*w*(1 - u)**1.2)
            F.onda(0, 0, 1.5 + 19*(1 - math.exp(-3.6*q)), 1.9*math.exp(-2.2*q), 2.4*math.exp(-3.2*q), VERDE_L, grosor=2.4); F.luz(V(0, 3.0, 1.5), (.35, 1, .6), 5200*math.exp(-q*6), 1.2); F.post.brillo(c, 3.4, 2.4*math.exp(-q*8), CLARO); F.post.polvareda(q, V(0, .1, 0), 46, 9.5, 1630, TIERRA_N, 2.0, 1.6, .45, 1.9, .35); F.salpica(q, V(0, .1, .5), 40, 12, 1631, .2, gema=.6); F.salpica(t - 4.12, CX + V(0, 1.4, 0), 60, 8.0, 1632, .26, gema=1.0, dire=(-.25, .55, 1), abre=1.6, vida=1.7); F.post.chispas(q, c, 70, 16, 1633, CLARO, .9)
    S.fx = fx

# =================================================================== la historia
RN = 38.0; _c = RY(RN) @ V(-3.05, 0, -.1); NX, NZ = ea.HUEVO[0] - _c[0], ea.HUEVO[2] - _c[2]        # acurrucado alrededor del huevo
en_nido = lambda P: anclado(P, NX, NZ, RN)
TITULO = lambda im, t, a, b, tx, sub: _titulo(im, t, a, b, tx, sub)
def _titulo(im, t, a, b, tx, sub):
    from PIL import Image, ImageDraw, ImageFilter
    v = pulso(t, a, a + .7, b - .5, b)
    if v < .01: return im
    W, H = im.size; e = H/720; capa = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); f = letra(CA, int(78*e)); sep = (7 + 5*entra(t, a, b))*e; ws = [f.getlength(c) for c in tx]; w = sum(ws) + sep*(len(tx) - 1); x = W/2 - w/2; y = H - 138*e; A = int(255*v)
    for c, q in zip(tx, ws): d.text((x, y), c, font=f, fill=(255, 250, 235, A), anchor='ls'); x += q + sep
    l = w/2*entra(t, a + .1, a + 1.0); yb = y + 24*e; d.line([(W/2 - l, yb), (W/2 - 22*e, yb)], fill=(130, 245, 185, A), width=max(1, int(2*e))); d.line([(W/2 + 22*e, yb), (W/2 + l, yb)], fill=(130, 245, 185, A), width=max(1, int(2*e))); r = 11*e; P = [(W/2 + r*math.sin(k*TAU/6), yb - r*math.cos(k*TAU/6)) for k in range(6)]; d.polygon(P, fill=(22, 190, 110, A), outline=(190, 255, 215, A)); d.text((W/2, yb + 36*e), sub, font=letra(MM, int(23*e)), fill=(214, 250, 228, A), anchor='mm')
    so = capa.split()[3].filter(ImageFilter.GaussianBlur(9*e)).point(lambda q: min(255, int(q*1.7))); im.paste((0, 14, 9), (0, int(4*e)), so.point(lambda q: int(q*.85))); im.paste(capa, (0, 0), capa); return im
def aliento_tibio(F, t, p, d, n=5, sem=0, a=.10):
    for i in range(n): q = (t*.45 + i/n) % 1; F.post.humo(p + np.asarray(d, float)*(.2 + 1.3*q) + V(0, .5*q*q, 0), .18 + .55*q, a*math.sin(math.pi*q), (1.0, .86, .74), sem + i, i*70 + t*20)
@toma('a1_dormido', 5.2, calienta=2)
def _(S):
    S.drag = lambda t: en_nido(C.dormido(t)); S.gato = Cuento(S.c.G, [(0, 'Caminar_loop', 1.0), (3.6, 'Idle_loop', 1)], [(0, -7.9, -1.0), (3.7, -5.3, -5.3, 'l'), (5.2, -5.3, -5.3)], lambda t: ks(t, (0, 150), (3.5, 150), (4.1, 138)))
    S.camk((0, (-7.4, 3.0, 2.6), (.2, 1.9, -11), 44), (5.2, (-5.9, 2.3, -.4), (.5, 1.6, -11.6), 40), suave='s'); S.clave = lambda t: ((-7, 7, -3), (1, 1, -12), (1, .84, .62), 620, 4); S.contra = lambda t: ((6, 5, -17), (1, 1.4, -12), (1, .60, .34), 380); S.huevo = lambda t: 1.2 + .5*latido(t, 1.7)
    S.fx = lambda t, F, pu: (aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t)), F.luz(ea.HUEVO + V(-.3, .2, 1.6), (.3, 1, .55), 60 + 40*latido(t, 1.7), .4))
    S.extra = lambda im, t: im; S.sub = [(1.0, 4.4, 'Nadie sube a los Picos del Aullido desde hace mil años.')]
@toma('a2_ojo_verde', 2.6, calienta=2, f=5.0)
def _(S):
    S.drag = lambda t: en_nido(C.dormido(t + 1)); S.brillo = lambda t: dict(cora=1.0, ojo=1.5 + .5*latido(t, 1.7), heridas=1.6 + .5*latido(t, 1.7)); S.camera = None; S.huevo = lambda t: 1.3 + .6*latido(t, 1.7); S.foco = lambda t, pu: pu('ojoI')
    def cam(t): q = S.en('ojoI', t); d = uni(S.dire('cabeza', t, (-.62, .62, 1.0))); return q + d*(2.25 - .12*t), q + S.dire('cabeza', t, (.10, -.10, .10)), 32, 0
    S.cam = cam; S.clave = lambda t: (S.en('ojoI', t) + S.dire('cabeza', t, (-2.5, 3.0, 2.4)), S.en('ojoI', t), (.80, 1, .88), 130, 1.6); S.sub = [(.25, 2.45, 'Su ojo de esmeralda nunca deja de cuidarlo.')]
@toma('a3_ojo_oro', 2.4, calienta=2, f=5.0)
def _(S):
    S.drag = lambda t: en_nido(con(C.despierta(.35 + t*.95), parp=(ks(t, (0, 1.0), (.55, 1.0), (.85, .34, 'd'), (1.10, .62), (1.25, .62), (1.55, .10, 'd'), (2.4, .12)), .05), ojos=(ks(t, (0, 0), (1.6, 0), (1.78, 13, 'd'), (2.4, 13)), 0))); S.foco = lambda t, pu: pu('ojoD')
    def cam(t): q = S.en('ojoD', t); d = uni(S.dire('cabeza', t, (1, .22, .55))); return q + d*(2.5 - .22*t), q + S.dire('cabeza', t, (0, -.10, .10)), 30, 0
    S.cam = cam; S.clave = lambda t: (S.en('ojoD', t) + S.dire('cabeza', t, (2.6, 2.6, 2.2)), S.en('ojoD', t), (1, .82, .60), 170, 1.6); S.fx = lambda t, F, pu: aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), a=.12)
@toma('a4_levanta', 5.0, calienta=2, golpes=[(2.75, .8)])
def _(S):
    S.drag = lambda t: en_nido(C.despierta(min(6.9, 1.9 + t*1.05))); S.gato = Cuento(S.c.G, [(0, 'Idle_loop', 1), (.9, 'Sorpresa_x2', 1.7), (2.9, 'Guardia_loop', 1)], [(0, -5.3, -5.6), (1.0, -5.3, -5.6), (1.6, -5.7, -4.9, 'd'), (5.0, -5.7, -4.9)], 140)
    S.camk((0, (-6.6, 1.6, -1.0), (.5, 2.0, -11.4), 46), (2.0, (-6.8, 1.3, -.8), (.6, 3.0, -11.4), 49), (5.0, (-7.0, 1.1, -.6), (.8, 4.3, -11), 53)); S.clave = lambda t: ((-8, 9, -2), (1, 4, -12), (1, .84, .62), 900, 4); S.contra = lambda t: ((8, 8, -18), (1, 4, -12), (1, .60, .34), 700)
    S.fx = lambda t, F, pu: (F.post.polvareda(t - 1.2, V(NX, 0, NZ + 1), 24, 3.6, 60, TIERRA, 2.4, 1.4, .34, 1.3, .3), F.salpica(t - 1.3, V(NX, 1.2, NZ), 26, 3.5, 61, .10, gema=.3), F.post.polvareda(t - 2.7, V(NX + 1.5, 0, NZ + 1.6), 12, 1.8, 62, TIERRA, 1.5, .8, .4, .9)); S.sub = [(2.7, 4.8, '«Otra vez… ladrones.»')]
@toma('a5_titulo', 5.0, calienta=1.2)
def _(S):
    S.drag = lambda t: C.abre(max(0, min(3.99, t*.86))); S.camk((0, (1.4, 1.1, 14.6), (0, 4.2, 0), 44), (1.6, (.9, 1.0, 14.4), (0, 4.6, 0), 50), (5.0, (-.3, 1.3, 16.6), (0, 4.2, 0), 52)); S.contra = lambda t: ((-7, 9, -10), (0, 5, 0), (1, .62, .34), 1500); S.clave = lambda t: ((6, 5, 14), (0, 4, 2), (1, .90, .80), 620)
    S.fx = lambda t, F, pu: (F.post.polvareda(t - 1.5, V(0, 0, 1), 30, 5.5, 70, TIERRA, 2.6, 1.0, .30, 1.5, .4), None)
    S.extra = lambda im, t: _titulo(im, t, 1.55, 4.95, 'DRAGÓN ESMERALDA', 'Jefe mundial  ·  Picos del Aullido')
@toma('a6_rugido', 3.3, golpes=[(.97 + i*.16, .75 - i*.05) for i in range(9)])
def _(S):
    S.drag = clipf('Rugido'); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (.85, 'Muro_x2', 1.1), (2.7, 'Guardia_loop', 1)], [(0, -1.9, 9.4), (1.0, -1.9, 9.4), (2.3, -2.3, 10.7), (3.3, -2.3, 10.7)], lambda t: 168)
    S.camk((0, (4.2, 2.4, 13.4), (-.2, 3.7, 3.4), 44), (.95, (3.9, 2.2, 13.0), (-.2, 3.7, 3.6), 42), (1.15, (3.6, 2.1, 12.8), (-.3, 3.7, 3.9), 46), (3.3, (3.4, 2.2, 13.4), (-.4, 3.6, 3.8), 46)); S.brillo = lambda t: dict(cora=1.0 + 1.6*pulso(t, .5, .95, 2.2, 2.8), garg=ks(t, (.5, .1), (1.0, 1.1)), gf=.55*pulso(t, .6, .95, 2.3, 2.7), heridas=1 + 1.5*pulso(t, .7, 1, 2.3, 2.8), ojo=1.2)
    def fx(t, F, pu):
        b = pu('boca'); d = uni(S.dire('cabeza', t)); m = ejes(d)
        g_ = azar(404); ab_ = pulso(t, .95, 1.05, 2.2, 2.6)
        for i in range(70):
            a, r0, ph, w_, l_ = g_.uniform(0, TAU), g_.uniform(.18, 1)**.7, g_.random(), g_.uniform(.7, 1.5), g_.uniform(1.0, 2.6); q = (t*2.3*w_ + ph) % 1; x = .8 + 8.5*q; rr = r0*(.35 + .34*x); p = b + d*x + (m[:, 0]*math.cos(a) + m[:, 1]*math.sin(a))*rr
            if p[1] > .1 and ab_ > .02: F.post.chispa(p, uni(d + (m[:, 0]*math.cos(a) + m[:, 1]*math.sin(a))*r0*.34), l_*(.4 + .6*q), .20*ab_*math.sin(math.pi*q)**.8, (1, .96, .90), 2.2)
        for i in range(8): g = math.radians(-38 + i*11); v = V(math.sin(g), 0, math.cos(g)); F.post.polvareda(t - 1.0 - (i % 3)*.05, v*3.6, 8, 1.4, 80 + i, TIERRA, 1.9, .9, .28, 1.1, viento=v*9)
        F.salpica(t - 1.0, V(0, .1, 4), 26, 6, 90, .07, dire=(0, .5, 1), abre=2)
    S.fx = fx; S.sub = [(1.0, 3.2, '«¡VÁYANSE!»')]

# =================================================================== lo que siente
emo = lambda n, tip, **k: dict(rotulo=(None, n, tip), **k)
@toma('b1_ternura', 5.6, **emo('Ternura', 'Le da su aliento tibio y espera que le conteste'))
def _(S):
    S.drag = lambda t: {**C.ternura(t), 'raiz': (0, -4.6), 'rumbo': 180, 'pies': anclado(C.ternura(t), 0, -4.6, 180)['pies']}; S.camk((0, (-5.6, 2.3, -7.6), (.1, 2.0, -10.4), 40), (5.6, (-4.3, 1.9, -8.6), (-.1, 1.75, -10.8), 37)); S.clave = lambda t: ((-4.5, 5, -6.0), (0, 2, -10), (1, .84, .66), 210, 2.5); S.contra = lambda t: ((5, 4, -14), (0, 2, -10), (1, .58, .34), 260); r = lambda t: math.exp(-((t - 4.15)/.10)**2) + .7*math.exp(-((t - 4.42)/.11)**2); S.huevo = lambda t: 1.1 + .35*latido(t, 1.7)*(t < 3.6) + 2.2*r(t); S.cria = lambda t: .10*r(t)
    def fx(t, F, pu):
        k = pulso(t, 1.0, 1.3, 2.5, 3.0); aliento_tibio(F, t*1.4, pu('boca'), S.dire('cabeza', t), 7, 5, .22*k); F.luz(ea.HUEVO + V(-.6, .3, 1.5), (.35, 1, .58), 30 + 44*r(t), -.4); [F.onda(ea.HUEVO[0], ea.HUEVO[2], .8 + 2.6*(t - q)/.8, .30, .9*(1 - (t - q)/.8), VERDE_L, .32, grosor=.5) for q in (4.15, 4.42) if 0 < t - q < .8]
        for i in range(16): g = azar(50 + i); q = (t - 4.1 - g.uniform(0, .3))/1.3; (F.post.brillo(ea.HUEVO + V(g.uniform(-.7, .7), g.uniform(-.2, .8) + 1.2*q, g.uniform(.1, .8)), .045, 1.5*math.sin(math.pi*q), CLARO) if 0 < q < 1 else None)
    S.fx = fx
@toma('b2_orgullo', 3.6, **emo('Orgullo', 'Cada herida le sanó en esmeralda'))
def _(S):
    S.drag = lambda t: C.orgullo(.9 + t*.9); S.brillo = lambda t: dict(cora=1.1, heridas=1.2 + 2.6*pulso(t, .8, 1.6, 2.6, 3.4), ojo=1.3)
    def cam(t): q = S.en('ojoI', t); a = entra(t, 0, 3.6); p = mz(V(-6.6, 3.9, 9.4), V(-4.7, 6.2, 7.3), a); return p, mz(V(-.7, 4.5, 1.9), q + V(.2, .10, -.5), entra(t, .1, 2.9)), 41 - 6*a, 0
    S.cam = cam; S.clave = lambda t: ((-6, 8, 9), (0, 5, 2), (1, .92, .84), 520, 3); S.contra = lambda t: ((-6, 6, -6), (0, 5, 1), (1, .55, .30), 700)
    def fx(t, F, pu):
        for i, n in enumerate(('cristI', 'ojoI', 'frente')): k = camp(t, .9 + i*.55, .30); F.post.brillo(pu(n), .10 + .12*k, 2.4*k, CLARO); [F.post.chispa(pu(n) + V(0, 0, .1), V(math.cos(a), math.sin(a), 0), .55*k, 1.6*k, CLARO, 1.2) for a in (0, math.pi/2, math.pi, -math.pi/2)]
    S.fx = fx
@toma('b3_pena', 4.6, **emo('Pena', 'Guarda en cristal las armas de los valientes que cayeron'))
def _(S):
    a = 66; d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); q = d*12.8; o = d*6.0; S.drag = lambda t: anclado(C.pena(.35 + t), o[0], o[2], a); l = V(d[2], 0, -d[0]); S.camk((0, tuple(q - d*1.2 - l*-6.8 + V(0, 2.3, 0)), tuple(q - d*2.6 + V(0, 2.6, 0)), 40), (4.6, tuple(q - d*1.0 - l*-5.6 + V(0, 1.9, 0)), tuple(q - d*1.7 + V(0, 2.0, 0)), 36))
    S.clave = lambda t: (q + l*5 + V(0, 5, 0) - d*2, q - d*2 + V(0, 2, 0), (1, .84, .68), 300, 2.5); S.contra = lambda t: (q - l*6 + V(0, 4, 0), q - d*1 + V(0, 2, 0), (1, .56, .32), 420)
    def fx(t, F, pu):
        F.luz(q + V(0, 1.3, 0) + l*1.2, (.35, 1, .6), 110*pulso(t, 1.4, 2.4, 3.8, 4.5), -.3); aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), 5, 9, .10)
        for i in range(12): g = azar(70 + i); k = (t - 1.6 - g.uniform(0, .9))/1.8; (F.post.brillo(q + V(g.uniform(-.4, .4), .4 + 2.4*k, g.uniform(-.4, .4)), .04, 1.2*math.sin(math.pi*k), CLARO) if 0 < k < 1 else None)
    S.fx = fx
@toma('b4_desconfia', 4.0, **emo('Desconfianza', 'Te huele antes de decidir qué hacer contigo'))
def _(S):
    d_ = C.CLIPS['Desconfia'][0]; S.drag = lambda t: C.desconfia(min(d_ - .02, .2 + t*d_/4.3)); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', .7), (1.0, 'Idle_loop', .6), (2.7, 'Sorpresa_x2', 1.5)], [(0, .15, 7.6), (2.7, .15, 7.6), (3.1, .2, 8.3, 'd'), (4, .2, 8.3)], 180)
    S.camk((0, (5.8, 2.2, 11.2), (0, 2.4, 5.8), 40), (4.0, (4.6, 1.7, 10.6), (0, 1.9, 6.6), 36)); S.clave = lambda t: ((5, 6, 12), (0, 2.4, 6), (1, .90, .78), 420, 3); S.fx = lambda t, F, pu: aliento_tibio(F, t*1.3, pu('boca') + V(0, .1, 0), S.dire('cabeza', t), 6, 3, .16)
@toma('b5_desprecio', 3.2, **emo('Desprecio', 'Si no eres una amenaza, ni te mira'))
def _(S):
    S.drag = lambda t: C.desprecio(.15 + t*1.05); S.gato = Cuento(S.c.G, [(0, 'Guardia_loop', 1), (1.35, 'Enojo', 1.1)], [(0, -.6, 8.6), (3.2, -.6, 8.6)], 180); S.camk((0, (-3.3, 2.5, 13.6), (.1, 3.2, 3.4), 46), (3.2, (-3.0, 2.4, 13.2), (.2, 3.25, 3.4), 45)); S.clave = lambda t: ((-5, 8, 12), (0, 4.6, 3), (1, .90, .78), 650, 3); S.fx = lambda t, F, pu: aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), 5, 21, .15*pulso(t, 1.2, 1.5, 2.2, 2.8))

# =================================================================== media vida
@toma('f1_huevo', 2.2, golpes=[(.62, .7)])
def _(S):
    S.drag = lambda t: anclado(C.guardia(t), 1.0, 0, 8); S.gato = Cuento(S.c.G, [(0, 'Impacto_fuerte_x2', 1.4), (.95, 'Sorpresa_x2', 1.3)], [(0, -5.0, -3.6), (.62, -2.9, -7.5, 'l'), (1.0, -2.5, -8.3, 'd'), (2.2, -2.5, -8.3)], lambda t: ks(t, (0, 40), (.7, 60), (1.15, 135), (2.2, 135)), lambda t: salto(t, -.4, .62, 1.9)); S.camk((0, (-3.6, 2.0, -3.6), (-.9, 1.5, -10.6), 44), (2.2, (-3.2, 1.8, -4.4), (-.7, 1.55, -11.0), 39)); S.clave = lambda t: ((-5, 5, -5), (0, 1.5, -10), (1, .84, .66), 230, 2.5); S.contra = lambda t: ((5, 5, -15), (0, 1.6, -11), (1, .56, .32), 300)
    S.huevo = lambda t: 1.3 + 1.6*latido(t, .55); S.fx = lambda t, F, pu: (F.post.polvareda(t - .62, V(-2.8, .05, -7.6), 16, 1.6, 95, TIERRA, 1.3, .6, .26, .7, viento=V(1, 0, -1.6)), F.salpica(t - .62, V(-2.8, .1, -7.6), 12, 4, 96, .07), F.luz(ea.HUEVO + V(-.6, .3, 1.5), (.35, 1, .58), 90 + 170*latido(t, .55), -.4))
@toma('f2_furia', 5.0, golpes=[(2.1 + i*.17, 1.1 - i*.08) for i in range(11)])
def _(S):
    S.drag = clipf('Furia'); g = lambda t: entra(t, 1.75, 2.5); S.luz = lambda t: (g(t), 0, 1 - .35*pulso(t, 1.0, 1.9, 2.05, 2.25)); S.brillo = lambda t: dict(cora=1.0 + 3.0*entra(t, 1.0, 2.1), heridas=1 + 4.5*entra(t, 1.4, 2.2), furia=1.5*entra(t, 1.6, 2.3), ojo=1 + 1.2*entra(t, 1.2, 2.1), garg=ks(t, (1.4, .1), (2.1, 1.12)), gf=1.0*pulso(t, 1.5, 2.1, 3.8, 4.4)); S.piso = lambda t: mz(.3, 1.0, g(t)) + 4.5*np.exp(-((S.c.A.inc_n - (t - 2.1)*16)/1.6)**2)*(t > 2.1)
    S.camk((0, (2.2, 1.7, 13.0), (0, 3.4, 3.0), 42), (1.9, (1.2, 1.5, 11.4), (0, 3.6, 3.4), 40), (2.25, (.9, 1.2, 13.6), (0, 4.4, 1.8), 54), (5.0, (-.6, 1.4, 15.6), (0, 4.5, 1.2), 55)); S.clave = lambda t: ((5, 7, 13), (0, 4, 3), tuple(mz((1, .9, .78), (.78, 1, .92), g(t))), 800); S.contra = lambda t: ((-8, 8, -8), (0, 4, 1), tuple(mz((1, .62, .36), (.35, 1, .66), g(t))), 700); S.mota_col = lambda i, a: tuple(mz((1, .72, .42), (.35, 1, .62), i)); S.expo = lambda t: 1 + .7*math.exp(-max(0, t - 2.1)*6)*(t >= 2.1)
    def fx(t, F, pu):
        q = t - 2.1; F.onda(0, 0, 1 + 16*(1 - math.exp(-3*max(0, q))), 1.7*math.exp(-2*max(0, q)), 2.0*math.exp(-3*max(0, q))*(q > 0), VERDE_L, grosor=2.2); F.post.polvareda(q, V(0, .1, 0), 40, 7, 98, mz(TIERRA, TIERRA_N, g(t)), 2.4, 1.3, .36, 1.7, .4); F.salpica(q, V(0, .1, 1), 40, 9, 99, .13, gema=.7); F.post.chispas(q, V(0, 3, 2), 60, 12, 97, CLARO, 1.1); b = pu('boca'); F.luz(b, (.3, 1, .55), 520*pulso(t, 1.9, 2.15, 3.8, 4.4)); F.luz(V(0, 2.2, 5), (.3, 1, .55), 1500*math.exp(-max(0, q)*5)*(q > 0), .8)
        for i in range(12): a = TAU*(i + .5)/12; k = entra(t, 2.12 + .02*i, 2.4 + .02*i); F.racimo(math.sin(a)*8.2, math.cos(a)*7.2 - .5, 1.5 + .8*math.sin(i*2.1)**2, k, 100 + i, 5, .7 + 2*math.exp(-max(0, q)*3), 0, .7) if abs(math.degrees(a) - 0) > 24 and abs(math.degrees(a) - 360) > 24 else None
    S.fx = fx; S.sub = [(2.1, 4.4, '«¡A ELLA NO!»', (190, 255, 214))]

# =================================================================== el final
@toma('m1_cae', 4.4, golpes=[(.2, .9), (3.4, .7)], ira=1)
def _(S):
    S.drag = lambda t: C.muerte(t*.92); S.gato = Cuento(S.c.G, [(0, 'Corte_del_rey_x2', 2.2), (1.0, 'Guardia_loop', 1)], [(0, .3, 5.6), (.6, .5, 6.6, 'd'), (1.2, 1.0, 9.0), (4.4, 1.1, 9.2)], lambda t: 184); S.luz = lambda t: (1 - .35*entra(t, 1.0, 4.4), .15*entra(t, 2, 4.4), 1.0); S.camk((0, (-6.4, 2.6, 12.6), (.4, 3.2, 3.2), 45), (4.4, (-5.4, 2.2, 13.4), (.5, 2.8, 3.4), 43)); S.brillo = lambda t: (lambda k: dict(cora=.35 + 1.4*k + .5*latido(t, 1.5), heridas=.6 + 2.6*k, furia=k, ojo=.7 + 1.0*k))(1 - entra(t, .3, 3.0)); S.piso = lambda t: .25 + .7*(1 - entra(t, .3, 3))
    S.fx = lambda t, F, pu: (F.post.brillo(V(.1, 2.4, 3.9), .9, 2.8*math.exp(-max(0, t - .18)*12)*(t > .18), (1, .96, .85)), F.salpica(t - .18, V(.1, 2.4, 3.6), 34, 7, 1700, .12, gema=.9, dire=(0, .5, 1), abre=1.8, vida=1.6), F.post.chispas(t - .18, V(.1, 2.4, 3.9), 40, 9, 1701, CLARO, .8), aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), 6, 1702, .13))
@toma('m2_piedra', 8.2, calienta=1.5)
def _(S):
    S.drag = lambda t: en_nido(C.muerte(min(10.98, 4.6 + t*.84))); cr = lambda t: ks(t, (4.3, 0.0), (7.3, 1.0, 'l')); S.luz = lambda t: (.6*(1 - entra(t, 0, 3.0)), entra(t, .5, 6.0), 1.0); S.brillo = lambda t: dict(cora=(.6 + .8*latido(t, 1.6))*(1 - .85*entra(t, 6, 7.4)), heridas=.7, ojo=.8*(1 - entra(t, 5.5, 7)), crist=float(cr(t))); S.gato = Cuento(S.c.G, [(0, 'Caminar_loop', .8), (1.9, 'Libre_loop', 1), (5.2, 'Tristeza', .9)], [(0, -7.4, -3.4), (1.9, -4.9, -6.9, 'l'), (8.2, -4.9, -6.9)], 134)
    S.camk((0, (-7.0, 2.6, 1.6), (.4, 1.8, -11.4), 42), (8.2, (-6.3, 2.7, -1.2), (.3, 1.5, -11.8), 37)); S.clave = lambda t: ((-7, 7, -3), (1, 1.5, -12), (1, .88, .74), 620, 4); S.contra = lambda t: ((7, 5, -16), (1, 1.5, -12), (1, .74, .52), 420); S.huevo = lambda t: 1.0 + .7*latido(t, 1.6); S.mota_col = lambda i, a: (1, .84, .60); S.piso = lambda t: .25; S.grado = lambda t: (1.04, .30, (0, 0, 0))
    def fx(t, F, pu):
        aliento_tibio(F, t, pu('boca'), S.dire('cabeza', t), 6, 1710, .13*(1 - entra(t, 3.5, 5.0))); F.luz(ea.HUEVO + V(-.6, .3, 1.5), (.35, 1, .58), 90 + 60*latido(t, 1.6), -.4); k = cr(t)
        if .01 < k < .99: [F.post.brillo(V(NX, 1.6, NZ) + (RY(RN) @ V(*azar(1720 + i).normal(0, 1, 3)))*V(1.4, .8, 2.4), .06, 1.5*camp((t*1.7 + i*.37) % 1, .5, .5), CLARO) for i in range(26)]
    S.fx = fx; S.sub = [(1.4, 4.0, '«Mil años… cuidándote.»'), (4.5, 7.2, '«Ahora te toca a ti.»')]
@toma('m3_nace', 5.6, calienta=.2, f=4.5, golpes=[(1.5, .15), (2.6, .2), (3.3, .3)])
def _(S):
    q0 = C.muerte(10.98); S.drag = lambda t: en_nido(q0); S.luz = lambda t: (0, 1.0, 1.0); S.brillo = lambda t: dict(cora=.12, heridas=.5, ojo=.15, crist=1.0); H0 = ea.HUEVO; S.foco = lambda t, pu: H0 + V(-.25, .1, .6)
    S.camk((0, (-2.9, 2.0, -7.7), (.05, 1.45, -11.5), 34), (5.6, (-2.15, 1.75, -8.75), (0, 1.42, -11.5), 30)); S.clave = lambda t: ((-4, 4, -6), (0, 1.5, -11.6), (1, .88, .70), 130, 1.6); S.contra = lambda t: ((4, 3, -14), (0, 1.5, -11.6), (1, .74, .50), 170); ab = lambda t: entra(t, 3.25, 3.6); S.huevo = lambda t: 1.0 + .8*latido(t, 1.0) + 1.0*entra(t, 1.4, 3.2) - .5*ab(t); S.cria = lambda t: .05*(camp(t, 1.5, .12) + camp(t, 2.6, .14) + camp(t, 3.25, .14)); S.grado = lambda t: (1.05, .30, (0, 0, 0)); S.piso = lambda t: .25; S.mota_col = lambda i, a: (1, .84, .60)
    n = uni(V(-2.4, .15, 2.9)); l = uni(np.cross(V(0, 1, 0), n)); u = np.cross(n, l); M0 = H0 + V(0, .16, 0)
    def piel(a, b): d = uni(n + l*a + u*b); y = (M0 + d*.66)[1] - H0[1] + 2.05*.42; v = np.clip(y/2.05, .02, .98); r = .70*math.sin(math.pi*v**.86)**.82; h = uni(V(d[0], 0, d[2])); return V(H0[0], M0[1] + d[1]*.66, H0[2]) + h*r*1.03
    hoyo = [(-.34, .02), (-.20, .27), (.03, .20), (.20, .33), (.38, .06), (.24, -.16), (.02, -.10), (-.18, -.24)]; hoyo = [(a*1.30, b*1.30) for a, b in hoyo]; ra = []
    g = azar(31)
    for i, (a, b) in enumerate(hoyo):
        P = [(a, b)]; da, db = a, b; L = math.hypot(a, b) + 1e-6
        for k in range(5): P.append((P[-1][0] + da/L*.13 + g.normal(0, .06), P[-1][1] + db/L*.13 + g.normal(0, .06)))
        ra.append(P)
    def fx(t, F, pu):
        F.luz(H0 + V(-.7, .4, 1.6), (.40, 1, .60), 60 + 70*latido(t, 1.0) + 120*ab(t), .3); av = ks(t, (1.45, 0), (1.65, .38), (2.55, .42), (2.75, .85), (3.2, 1.0)); w = .013
        for P in [hoyo + [hoyo[0]]] + ra:
            m = max(2, int(round(1 + (len(P) - 1)*min(1, av*(1 if P in ra else 1.3))))) if av > .02 else 0
            if m < 2 or (P not in ra and t > 3.3): continue
            Q = np.array([piel(a, b) for a, b in P[:m]]) + n*.012; F.cinta(Q, Q + V(0, w, 0) + l*w, CLARO, 2.2*min(1, av*2), 3); F.cinta(Q, Q - V(0, w*2.4, 0) - l*w*1.4, VERDE_L, 1.4*min(1, av*2), 3)
        k = ab(t)
        if t > 3.28:
            C_ = piel(.03, .05) + n*.012; Q = np.array([piel(a, b) for a, b in hoyo]); T = [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)]; T = [q if np.dot(np.cross((Q - C_)[q[1] - 1], (Q - C_)[q[2] - 1]), n) > 0 else (q[0], q[2], q[1]) for q in T]; F.ma(np.concatenate([[C_], Q + n*.022]), T, (.0, .035, .022), 0, 1.0)
            q = t - 3.28
            for i in range(8): a, b = hoyo[i]; v = n*1.5 + l*a*4 + u*(b*4 + 1.0); p = piel(a*.6, b*.6) + v*q*.75 - V(0, 4.2*q*q, 0); (F.piedra(p, .11, 1740 + i, q*7, GEMA_L*1.1, .5) if p[1] > .3 else None)
            F.post.chispas(q, C_, 34, 3.0, 1750, CLARO, .9, g=2.5, w=1.1)
            ab_ = ks(t, (3.75, .02), (4.05, .55), (4.2, .15), (4.45, .95, 'd'), (5.6, 1.0)); mi = V(0, 0, 0) + l*ks(t, (4.5, .0), (4.75, -.012, 'd'), (5.1, .01), (5.6, .01)); E0 = C_ + n*.012 + u*.03; R_ = .150; an = np.linspace(0, TAU, 25)
            disco = lambda r, z, col, lu, sx=1, sy=1: F.so(np.concatenate([[E0 + n*z + mi]] + [[E0 + n*z + mi + l*math.cos(a)*r*sx + u*np.clip(math.sin(a)*r*sy, -R_*1.2*ab_*(1 - .75*min(1, abs(math.cos(a)*r*sx)/R_/1.3)**2), R_*1.12*ab_*(1 - .75*min(1, abs(math.cos(a)*r*sx)/R_/1.3)**2)) for a in an[:-1]]]), [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)], col, lu)
            if t > 3.75: [disco(R_*q, z, c, e, sx, sy) for q, z, c, e, sx, sy in ((1.16, .0, (.02, .20, .11), 0, 1.10, 1.02), (1.0, .003, (.05, .018, .004), 0, 1, 1), (.92, .006, (.80, .22, .01), .22, 1, 1), (.74, .009, (1.0, .42, .03), .34, 1, 1), (.52, .012, (1.0, .66, .10), .45, 1, 1), (.80, .016, (.004, .006, .004), 0, .24, 1.04))]; F.so(np.array([E0 + n*.022 + mi + l*(-.045 + .024*math.cos(q)) + u*(.050 + .024*math.sin(q))*min(1, ab_*1.1) for q in np.linspace(0, TAU, 9)[:-1]]), [(0, i, i + 1) for i in range(1, 7)], (1, 1, .95), 1.6*(ab_ > .3)); F.so(np.array([E0 + n*.022 + mi + l*(.040 + .010*math.cos(q)) + u*(-.045 + .010*math.sin(q))*min(1, ab_*1.1) for q in np.linspace(0, TAU, 9)[:-1]]), [(0, i, i + 1) for i in range(1, 7)], (1, .9, .6), .9*(ab_ > .3))
    S.fx = fx; S.extra = lambda im, t: _fundido(im, entra(t, 5.15, 5.58))
def _fundido(im, a):
    from PIL import Image; return Image.blend(im, Image.new('RGB', im.size, (2, 6, 5)), float(min(1, a))) if a > .01 else im

# =================================================================== la película: orden y qué pedazo de cada toma entra (segundos)
PELI = ['a1_dormido', 'a2_ojo_verde', 'a3_ojo_oro', 'a4_levanta', 'a5_titulo', 'a6_rugido', 'b4_desconfia', 'b2_orgullo', 'b1_ternura', 'b3_pena', 'b5_desprecio',
        '01_zarpazo', '02_dentellada', '03_coletazo', '04_derrumbe', '05_aletazo', '06_embestida', '07_picada', '08_bajo_la_garra', 'f1_huevo', 'f2_furia',
        '09_aliento', '10_raices', '11_lluvia', '12_prisma', '13_muralla', '14_estrella', '15_reflejo', '16_corazon', 'm1_cae', 'm2_piedra', 'm3_nace']
CORTE = {'01_zarpazo': (.15, 2.55), '02_dentellada': (.15, 2.4), '03_coletazo': (.15, 2.9), '04_derrumbe': (.2, 2.8), '05_aletazo': (.15, 2.6), '06_embestida': (.2, 2.75), '07_picada': (.15, 3.9), '08_bajo_la_garra': (.15, 3.7),
         '09_aliento': (.15, 3.9), '10_raices': (.15, 2.9), '11_lluvia': (.2, 3.7), '12_prisma': (.15, 3.8), '13_muralla': (.15, 3.2), '14_estrella': (.2, 4.4), '15_reflejo': (.15, 3.6), 'a5_titulo': (0, 4.9), 'f2_furia': (.2, 4.6), 'm1_cae': (0, 3.6), 'b2_orgullo': (0, 3.5), 'b4_desconfia': (.1, 3.8)}
def tramo(n): a, b = CORTE.get(n, (0, TOMAS[n][0])); return int(round(a*FPS)), int(round(b*FPS))
