"""pelicula.py: la película del Beagle rastreador. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos), como en labrador_pelicula/pelicula.py.
  python3 pelicula.py muestra salida.jpg [n] [escena,...] [ancho]   una tira con n cuadros de cada escena
  python3 pelicula.py filma carpeta [proc] [escena,...]             todos los cuadros (salta los que ya están)
  python3 monta.py carpeta salida.mp4                               junta cuadros, rótulos y sonido"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from estudio import *
import estudio
cuadro = estudio.cuadro
FPS = 24; RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
mz = lambda a, b, u: a + (b - a)*u
ps = lambda t, a, b: suave((t - a)/(b - a))
def cam(giro, alt, dist, mira, fov=28): return dict(giro=giro, alt=alt, dist=dist, mira=tuple(mira), fov=fov)
def P_(q, L, t, x=(0, 0, 0), giro=0, ropa='superior', brillo=1.0, forma=None): return dict(q=q, p=sigue(q, L, t, forma=forma)[0], x=x, giro=giro, ropa=ropa, brillo=brillo)
ESC = []
def escena(n, T, f, rot=None, son=()): ESC.append((n, T, f, rot or (lambda t: None), list(son)))
IMP = 'impacto_contundente'

# ------------------------------------------------------------------------------ quién es
def f(t):
    u = suave(t/6.0); return dict(quien=[P_('el', [('Idle', 0, .4), ('Saludo', 1.2), ('Idle', 3.1, 0)], t, (-.90, 0, 0), 9), P_('ella', [('Idle', 0, 2.0), ('Saludo', 2.0), ('Idle', 3.9, 0)], t, (.90, 0, 0), -9)], cam=cam(mz(-26, 14, u), mz(2, 7, u), mz(5.5, 6.8, u), (0, mz(1.24, 1.0, u), 0), 27), centro=(0, 1, 0), radio=2.8)
escena('apertura', 5.8, f, lambda t: ('titulo', 'El Beagle', 'El rastreador, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Arma'); TV = [.7, 1.45, 2.2, 2.95, 3.7]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4] - .42), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.88, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.88, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.8)), 6, mz(6.0, 6.7, suave(t/5.8)), (0, 1.04, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('se_viste', 6.0, f, lambda t: ('pie', 'Sin armadura' if t < TV[0] else 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'El mismo beagle, sin nada puesto'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.85), ('ella', 'Victoria', 3.85)])
def f(t): u = suave(t/4.6); return dict(quien=[P_('el', [('Idle', 0, 1.), ('Orgullo', .9)], t, (-1.05, 0, 0), 0), P_('ella', [('Idle', 0, 2.4), ('Orgullo', 1.2)], t, (1.05, 0, 0), 0)], verde=.22, cam=cam(mz(150, 206, u), 7, mz(6.3, 7.4, u), (0, 1.10, 0), 27), centro=(0, 1, 0), radio=3.0)
escena('espalda', 4.6, f, lambda t: ('pie', 'Por la espalda', 'Él lleva un cuerno de caza, y ella la estrella de los vientos') if t > .9 else None, [('el', 'Orgullo', .9), ('ella', 'Orgullo', 1.2)])
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.88, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.88, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.6, 6.1, t/6.8), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])
# el arma, que es una sola: en cada forma se para como se para con ella
TF = (1.5, 3.0)
def f(t):
    k = sum(t >= x for x in TF); d = min([t - x for x in TF if t >= x], default=9); br = 1 + 1.3*math.exp(-d/.09); L = [('Guardia', 0)] if k == 0 else [('Guardia', 0), ('Guardia_p', TF[0])] if k == 1 else [('Guardia_p', 0), ('Guardia', TF[1]), ('Apunta', TF[1] + .05)]
    return dict(quien=[P_('el', L, t, (-.95, 0, 0), 16, 'superior', br, (0, 1, 2)[k]), P_('ella', L, t, (.95, 0, 0), -16, 'superior', br, (0, 1, 2)[k])], cam=cam(mz(-30, 24, suave(t/4.6)), 7, 6.2, (0, 1.02, .15), 27), centro=(0, 1, 0), radio=2.9)
escena('formas', 4.6, f, lambda t: ('pie', ('Escopeta', 'Dos pistolas', 'Rifle')[sum(t >= x for x in TF)], 'Es una sola arma, y cambia con cada habilidad'), [('an', 'cambia', x - .04, 1.5) for x in TF] + [('an', 'bombea', .5, 1.0), ('an', 'gira', TF[0] + .5, 1.0), ('an', 'cerrojo', TF[1] + .45, 1.0)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=1.088, ella=1.027), dict(el=3.302, ella=3.132)
def f(t):
    if t < 2.4: z = lambda q: -1.8 + VC[q]*t; L = [('Caminar', 0)]; m = -1.8 + 1.05*t; return dict(quien=[P_('el', L, t, (-1.05, 0, z('el'))), P_('ella', L, t, (1.05, 0, z('ella')))], cam=cam(24, 7, 6.1, (0, 1.02, m), 27), centro=(0, 1, m), radio=2.8)
    w = t - 2.4
    if w < 2.0: z = lambda q: -4.4 + VR[q]*w; m = -4.4 + 3.18*w; L = [('Correr_p', 0)]; return dict(quien=[P_('el', L, w, (-1.05, 0, z('el'))), P_('ella', L, w, (1.05, 0, z('ella')))], verde=.22, cam=cam(180 + mz(14, -16, w/2.0), 17, 6.0, (0, 1.05, m + .3), 30), centro=(0, 1, m), radio=2.9)
    w -= 2.0; T0 = .62; TA = .72; y = max(0, 4.6*(w - T0 + .04) - .5*12.4*(w - T0 + .04)**2) if w > T0 - .04 else 0; L = [('Correr', 0), ('Salto', T0 - .10), ('Aire', T0 + .22), ('Aterriza', T0 - .04 + TA), ('Idle', T0 + TA + .36)]; zz = lambda q: -2.6 + VR[q]*min(w, T0 + TA) + .12*min(1, max(0, (w - T0 - TA)/.2)); m = -2.6 + 3.18*min(w, T0 + TA)
    return dict(quien=[P_('el', L, w, (-1.05, y, zz('el'))), P_('ella', L, w, (1.05, y, zz('ella')))], cam=cam(62, 8, 6.7, (0, 1.05 + .55*y, m), 28), centro=(0, 1, m), radio=2.9)
escena('andar', 6.5, f, lambda t: ('pie', 'Caminar' if t < 2.4 else 'Correr' if t < 4.4 else 'Saltar', 'Con la escopeta a dos manos' if t < 2.4 else 'Con una pistola en cada mano' if t < 4.4 else 'Las orejas llegan después'), [('pasos', c, a, b) for c, a, b in ((.44, 0, 2.4), (.28, 2.4, 4.4), (.28, 4.4, 5.0))] + [('ef', 'hab_viento', 4.92, .35, 1.2)])

# ------------------------------------------------------------------------------ pelear
def bicho(n, x, z, pe, t, fuerte=True, gira=None, empuja=.30):
    """Mira al perro, y desde el primer golpe que le llega lo acusa. empuja: bloques que lo corren."""
    b = mob(n); g = math.degrees(math.atan2(-x, -z)) if gira is None else gira; ya = [p for p in pe if t >= p]; q = 'Guardia' if 'Guardia' in b.an else 'Idle'
    if not ya: return dict(m=n, L=[(q, t + x, 1)], x=(x, 0, z), giro=g)
    w = t - ya[-1]; c = 'Impacto_fuerte' if (fuerte and len(ya) == 1) else 'Impacto'; T = b.largo(c); k = min(1, max(0, (w - T)/.18)); L = [(c, min(w, T), 1 - k), ('Aturdido', max(0, w - T), k)] if w > T else [(c, w, 1)]; r = math.hypot(x, z) or 1; d = empuja*suave((t - ya[0])/.25)
    return dict(m=n, L=L, x=(x + x/r*d, 0, z + z/r*d), giro=g, brillo=1 + 1.4*math.exp(-w/.05))
def f(t):
    TT = (('Ataque1', .35), ('Ataque2', 1.25), ('Ataque1_p', 2.25), ('Ataque3_p', 3.10), ('Ataque1', 4.15)); FO = (0, 0, 1, 1, 2); L = [('Guardia', 0)] + list(TT[:2]) + [('Guardia_p', 2.02)] + list(TT[2:4]) + [('Guardia', 3.92), TT[4], ('Guardia', 4.95, 0)]; fo = 0 if t < 2.02 else 1 if t < 3.92 else 2; p = sigue('el', L, t, forma=fo)[0]; H = []; pe = []; bl = [(0, 3.9, 1.5)]; estudio.CAM[0] = mz(66, 46, t/5.2)
    for (c_, t0), k in zip(TT, FO):
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2]['pega']]
        if 0 <= t - t0 < 1.3: H.append(s)
    u = [t - x for x in pe if 0 <= t - x < .3]; d = min([t - x for x in (2.02, 3.92) if t >= x], default=9); R = dict(quien=[dict(q='el', p=p, brillo=1 + 1.0*math.exp(-d/.09))], mobs=[bicho('hiena_punk', 0, 3.9, pe, t, False)], hechizos=H, cam=cam(estudio.CAM[0], 9, 7.6, (0, 1.05, 1.85), 29), centro=(0, 1, 2), radio=4.0)
    if u: R['sacude'] = (.25*math.exp(-min(u)/.09), t)
    return R
escena('basico', 5.2, f, lambda t: ('pie', 'Ataque básico', 'Con la escopeta' if t < 2.02 else 'Con las dos pistolas' if t < 3.92 else 'Con el rifle'), [('an', 'escopeta', x + .32, 1) for x in (.35, 1.25)] + [('an', 'pistola', 2.57, 1), ('an', 'pistola', 3.42, 1), ('an', 'rifle', 4.47, 1)] + [('an', 'cambia', x, 1.2) for x in (1.98, 3.88)] + [('ef', IMP, x, .7, 1) for x in (.80, 1.70, 2.70, 3.55, 4.55)])
G3 = [(0, 4.2), (1.5, 4.9), (-1.4, 5.1)]
CERCA = dict(Tiro_cabeza=.96, Alto_calibre=.95, Danza=.92, Plomo=.90, Perforante=.90, Mira=.90, Supresion=.92, Aliento=.88)          # cuánto se acerca la cámara en cada una: que entre todo
FUERTES = ('Escopetazo', 'Doble', 'Alto_calibre', 'Culatazo', 'Tiro_cabeza', 'Supresion')
def habil(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25):
    """ca: giro de y a, alto, distancia de y a, a dónde mira, radio de la sombra."""
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6}.get(bi, 1.0); bl = [(x, z, h) for x, z in G]; fo = estudio.forma_de(c); gu = 'Guardia_p' if fo == 1 else 'Guardia'; ca_ = estudio.CASTEO if c == 'Tiro_cabeza' else 0.0
    def f(t):
        w = t - t0; La = actor(q).largo(c); u = suave(t/T); g = mz(ca[0], ca[1], u); estudio.CAM[0] = g; S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl); d = S[2]; pe = list(d.get('pega', ())); de = list(d.get('quien', range(len(pe)))); L = [(gu, 0)] + ([('Apunta', t0)] if ca_ else []) + [(c, t0 + ca_), (gu, t0 + ca_ + La, 0)]; quien = [dict(q=q, p=sigue(q, L, t, forma=fo)[0])]; mo = []
        for i, (x, z) in enumerate(G): mo.append(bicho(bi, x, z, [t0 + y for y, k in zip(pe, de) if k == i], t, c in FUERTES, None, .45 if c in ('Doble', 'Alto_calibre') else .12 if c in ('Eagle', 'Rafaga', 'Plomo', 'Danza') else .25))
        gol = [w - y for y in pe if 0 <= w - y < .35]; tir = [w - y for y in (estudio.SALE + ca_,) if 0 <= w - y < .35]; sa = (1.0 if c in ('Doble', 'Alto_calibre', 'Tiro_cabeza', 'Aliento') else .35)*max([math.exp(-min(x)/.10) for x in (gol, tir) if x], default=0); R = dict(quien=quien, mobs=mo, hechizos=[S] if w >= 0 else [], cam=cam(g, ca[2], mz(ca[3], ca[4], u)*CERCA.get(c, .85), ca[5], 30), centro=(0, 1, ca[5][2]), radio=ca[6])
        if sa > .03: R['sacude'] = (sa, t)
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0 + ca_)] + [('an', n, t0 + a, v) for n, a, v in ef])
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; S1_, S2_, S3_ = 'Escopeta · ', 'Pistolas · ', 'Rifle · '
habil('el', 'Escopetazo', 'Escopetazo', S1_ + 'un abanico de fuego y hojas', 2.1, FU, [('escopetazo', .20, 1)], (-58, -42, 11, 9.2, 8.7, (0, 1.0, 1.9), 4.4), [(0, 3.3), (1.2, 3.5), (-1.1, 3.7)])
habil('ella', 'Rafaga', 'Ráfaga', S1_ + 'cuatro tiros seguidos, cada uno más fuerte', 2.3, RA, [('escopeta', .35, 1), ('escopeta', .50, 1), ('escopeta', .65, 1), ('escopetazo', .80, 1)], (-58, -42, 9, 9.0, 8.5, (0, 1.05, 2.0), 4.4), [(0, 4.0)])
habil('el', 'Doble', 'Disparo doble', S1_ + 'los dos cañones juntos, y los bota de espaldas', 2.3, RA, [('doble', .20, 1)], (-56, -38, 10, 9.4, 8.9, (0, 1.05, 1.9), 4.5), [(-.6, 3.1), (.8, 3.5)])
habil('ella', 'Perforante', 'Tiro perforante', S1_ + 'una bala de bronce que pasa por todos', 2.0, FU, [('perforante', .20, 1)], (-60, -46, 10, 10.6, 10.0, (0, 1.0, 3.2), 5.0), [(0, 2.9), (.25, 4.6), (-.2, 6.2)])
habil('el', 'Aliento', 'Aliento de dragón', S1_ + 'un sabueso de fuego sale a morder', 3.3, FU, [('aliento_carga', .20, 1), ('aliento', .50, 1)], (-54, -30, 15, 11.6, 10.8, (0, 1.15, 2.7), 5.4), [(-1.1, 3.5), (1.0, 4.4), (0, 5.4)])
habil('el', 'Rodilla', 'Tiro a la rodilla', S2_ + 'las raíces lo agarran y no lo sueltan', 2.5, RA, [('pistola', .20, 1), ('raices', .47, 1)], (-54, -38, 10, 9.2, 8.7, (0, 1.0, 2.0), 4.4), [(0, 4.2)])
habil('ella', 'Plomo', 'Lluvia de plomo', S2_ + 'dispara para arriba y cae sobre ellos', 2.7, FU, [('pistola', .20 + .2*i, .8) for i in range(5)] + [('lluvia', .40 + .2*i, .9) for i in range(5)], (-46, -28, 17, 12.0, 11.2, (0, 1.25, 2.9), 5.6), [(0, 5), (1.4, 5.8), (-1.3, 4.4)])
habil('el', 'Eagle', 'Doble Desert Eagle', S2_ + 'seis tiros, y la brújula se cierra', 2.3, RA, [('eagle', .20 + .12*i, .9) for i in range(6)] + [('brujula', .96, 1)], (-56, -40, 9, 9.4, 8.9, (0, 1.05, 2.1), 4.5), [(0, 4.4)])
habil('ella', 'Cegadora', 'Bala cegadora', S2_ + 'una estrella que lo deja viendo blanco', 2.5, RA, [('pistola', .20, 1), ('destello', .50, 1)], (-54, -38, 10, 9.6, 9.0, (0, 1.2, 2.2), 4.6), [(0, 4.5)])
habil('el', 'Danza', 'Danza de balas', S2_ + 'gira disparando en medio de un remolino', 3.4, FU, [('danza', .20, 1)] + [('pistola', .20 + .25*i, .75) for i in range(8)], (-24, 10, 24, 12.6, 11.8, (0, .95, 0), 5.8), [(2.6, 1.4), (-2.3, -1.6), (-1.2, 3.0), (1.6, -2.4)])
habil('ella', 'Mira', 'Mira telescópica', S3_ + 'huele, apunta y lo deja marcado', 2.2, RA, [('mira', .20, 1), ('clic', .38, 1)], (-56, -42, 9, 10.0, 9.4, (0, 1.1, 2.4), 4.8), [(0, 5.0)])
habil('el', 'Supresion', 'Tiro de supresión', S3_ + 'no suena casi nada, hasta que le suena la cabeza', 2.1, RA, [('supresion', .20, 1), ('campana', .34, 1)], (-58, -44, 9, 11.6, 11.0, (0, 1.1, 3.1), 5.4), [(0, 6.2)])
habil('ella', 'Culatazo', 'Culatazo', S3_ + 'si se acercan mucho, con la madera', 1.8, RA, [('culatazo', .10, 1), ('madera', .20, 1)], (-46, -30, 11, 7.0, 6.6, (0, 1.02, .8), 3.4), [(0, 1.6)])
habil('el', 'Alto_calibre', 'Alto calibre', S3_ + 'se lleva el aire por delante', 2.5, FU, [('calibre', .20, 1)], (-60, -42, 12, 13.0, 12.2, (0, 1.2, 3.9), 6.2), [(0, 3.8), (.3, 6.0), (-.2, 8.0)])
habil('ella', 'Tiro_cabeza', 'Tiro a la cabeza', S3_ + 'aguanta la respiración, y corre un sabueso de estrellas', 3.9, RA, [('apunta', .05, 1), ('cabeza', 1.20, 1), ('ladrido', 1.26, .9), ('mordida', 1.68, 1)], (-58, -40, 10, 12.2, 11.2, (0, 1.2, 3.2), 5.6), [(0, 6.6)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.2, g=(14, -8), ia=0., ib=0., my=1.10):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.90, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.90, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, my, 0), 27), centro=(0, 1, 0), radio=2.8)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.4, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa', dist=5.8, my=1.18)
pareja('siente3', 'Orgullo', 'Tristeza', 2.9, 'Orgullo', 'Tristeza', dist=6.0, ib=.6)
pareja('a_solas', 'Galleta', 'Petalo', 4.9, 'Le rebota la galleta', 'Se le posa un pétalo', dist=5.4, g=(-10, 12), my=1.06)
pareja('rastrea', 'Rastrea', 'Rastrea', 4.9, 'Sigue un rastro', 'La veleta le da la razón', dist=6.2, g=(-26, 16), ib=.35, my=.98)
pareja('rasca', 'Se_rasca', 'Se_sacude', 2.7, 'Se rasca detrás de la oreja', 'Se sacude entera', dist=5.6, g=(12, -10), ia=.9, my=1.0)
pareja('baile', 'Baile', 'Baile', 3.0, 'Baile', 'Baile', dist=5.8, ib=1.0)
def f(t): return dict(quien=[P_('el', [('Sentado', 0, .4)], t, (-.84, 0, 0), 12), P_('ella', [('Dormido', 0), ('Despierta', 1.9)], t, (.84, 0, 0), -12)], cam=cam(mz(16, -8, suave(t/3)), 8, 5.2, (0, .74, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('sentado', 2.9, f, lambda t: ('dos', 'Se sienta', 'Duerme con las orejas de antifaz'), [('ella', 'Despierta', 1.9)])
def f(t):
    L = [('Guardia', 0), ('Impacto_fuerte', .35), ('Aturdido', 1.05), ('Cae', 2.4), ('Caido', 3.42), ('Levanta', 3.8), ('Victoria', 4.8)]; G = lambda a: [('Guardia', a, 1)]
    c = t + .60 if t < 1.15 else t - 1.45 if t >= 1.45 and t < 3.2 else None; k = 1 if c is None else min(1, max(0, (t - .95)/.20)) if t < 1.15 else min(1, max(0, 1 - (t - 1.45)/.2)) if t < 1.65 else min(1, max(0, (t - 2.95)/.25)); hi = [dict(m='hiena_punk', L=G(t) if k >= 1 else [('Candadazo', c, 1 - k), ('Guardia', t, k)], x=(0, 0, 2.10), giro=180)] if t < 4.7 else []
    sa = max([math.exp(-(t - x)/.10) for x in (.35, 2.4) if t >= x], default=0); R = dict(quien=[P_('el', L, t, (0, 0, 0), 0)], mobs=hi, cam=cam(mz(-52, -30, suave(t/6.6)), mz(9, 16, ps(t, 2.2, 3.0)) - 9*ps(t, 4.3, 5.1), 6.2, (0, mz(1.06, .78, ps(t, 2.2, 3.0)) + .30*ps(t, 4.3, 5.1), mz(.8, .3, ps(t, 4.1, 4.9))), 28), centro=(0, 1, 1), radio=3.2)
    if sa > .03: R['sacude'] = (.8*sa, t)
    return R
escena('golpes', 6.6, f, lambda t: ('pie', 'Golpeado' if t < 1.05 else 'Aturdido' if t < 2.4 else 'Cae' if t < 3.8 else 'Se levanta y se sacude' if t < 4.8 else 'Victoria', 'Todo lo que le pasa se le nota'), [('el', 'Aturdido', 1.05), ('el', 'Cae', 2.4), ('el', 'Levanta', 3.8), ('el', 'Victoria', 4.8), ('ef', IMP, .35, .9, .9), ('ef', IMP, 2.4, .9, .8)])
def f(t):
    return dict(quien=[P_('el', [('Orgullo', 0, .2), ('Idle', actor('el').largo('Orgullo') - .2, 0)], t, (-.95, 0, 0), 10, 'legendario'), P_('ella', [('Orgullo', 0, 0.), ('Idle', actor('ella').largo('Orgullo'), 0)], t, (.95, 0, 0), -10, 'legendario')], cam=cam(mz(12, -10, suave(t/4)), mz(6, 2, suave(t/4)), mz(6.9, 6.0, suave(t/4)), (0, 1.16, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('cierre', 4.2, f, lambda t: ('titulo', 'El Beagle rastreador', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

DURA = [int(round(e[1]*FPS)) for e in ESC]
def carga():
    for q in ('el', 'ella'): actor(q); hech(q); [actor(q).color(r) for r in ('normal', 'epico', 'legendario')]
    plaza(); [mob(n) for n in ('raton_ladron', 'sapo_ninja', 'hiena_punk')]
def _uno(j):
    i, k, W, H, sal = j; im = cuadro(ESC[i][2](k/FPS), W, H, 2)
    if sal: cv2.imwrite(sal + '.tmp.jpg', im[..., ::-1], [1, 95]); os.replace(sal + '.tmp.jpg', sal); return None
    im = im[..., ::-1].copy(); cv2.putText(im, f'{ESC[i][0]} {k/FPS:.2f}', (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); return im
if __name__ == '__main__':
    import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    carga(); print('total', sum(DURA)/FPS, 's', sum(DURA), 'cuadros', flush=True); cx = mp.get_context('fork')
    if sys.argv[1] == 'muestra':
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; so = sys.argv[4].split(',') if len(sys.argv) > 4 else [e[0] for e in ESC]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 426
        J = [(i, int(DURA[i]*(a + .5)/n), W, W*9//16, None) for i, e in enumerate(ESC) if e[0] in so for a in range(n)]
        with ProcessPoolExecutor(4, mp_context=cx) as ex: I = list(ex.map(_uno, J))
        c = 2*n if n <= 3 else n; I += [I[0]*0]*(-len(I) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)]), [1, 88])
    if sys.argv[1] == 'filma':
        D = sys.argv[2]; os.makedirs(D, exist_ok=True); so = sys.argv[4].split(',') if len(sys.argv) > 4 else None; J = [(i, k, 1280, 720, f'{D}/{e[0]}_{k:04d}.jpg') for i, e in enumerate(ESC) for k in range(DURA[i]) if so is None or e[0] in so]; J = [j for j in J if not os.path.exists(j[4])]; print('faltan', len(J), flush=True)
        with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 4, mp_context=cx) as ex:
            for a, _ in enumerate(ex.map(_uno, J, chunksize=4)):
                if a % 100 == 99: print(a + 1, flush=True)
        print('filmado', flush=True)
