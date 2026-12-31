"""pelicula.py: la película del Labrador brujo. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos), como en angora2_pelicula/pelicula.py.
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
def P_(q, L, t, x=(0, 0, 0), giro=0, ropa='superior', brillo=1.0): return dict(q=q, p=sigue(q, L, t)[0], x=x, giro=giro, ropa=ropa, brillo=brillo)
ESC = []
def escena(n, T, f, rot=None, son=()): ESC.append((n, T, f, rot or (lambda t: None), list(son)))
IMP = 'impacto_contundente'

# ------------------------------------------------------------------------------ quién es
def f(t):
    u = suave(t/6.0); return dict(quien=[P_('el', [('Idle', 0, .4), ('Saludo', 1.2), ('Idle', 3.4, 0)], t, (-.90, 0, 0), 9), P_('ella', [('Idle', 0, 2.0), ('Saludo', 2.0), ('Idle', 4.2, 0)], t, (.90, 0, 0), -9)], cam=cam(mz(-26, 14, u), mz(2, 7, u), mz(5.9, 7.2, u), (0, mz(1.30, 1.04, u), 0), 27), centro=(0, 1, 0), radio=2.8)
escena('apertura', 5.8, f, lambda t: ('titulo', 'El Labrador', 'El brujo, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Báculo'); TV = [.7, 1.45, 2.2, 2.95, 3.7]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4] - .42), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.88, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.88, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.8)), 6, mz(6.4, 7.0, suave(t/5.8)), (0, 1.08, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('se_viste', 6.0, f, lambda t: ('pie', 'Sin armadura' if t < TV[0] else 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'El mismo labrador, sin nada puesto'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.85), ('ella', 'Victoria', 3.85)])
def f(t): u = suave(t/4.6); return dict(quien=[P_('el', [('Idle', 0, 1.), ('Orgullo', .9)], t, (-1.05, 0, 0), 0), P_('ella', [('Idle', 0, 2.4), ('Orgullo', 1.2)], t, (1.05, 0, 0), 0)], verde=.22, cam=cam(mz(150, 206, u), 7, mz(6.6, 7.8, u), (0, 1.14, 0), 27), centro=(0, 1, 0), radio=3.0)
escena('espalda', 4.6, f, lambda t: ('pie', 'Por la espalda', 'Él lleva una luna enjaulada, y ella unas alas de polilla') if t > .9 else None, [('el', 'Orgullo', .9), ('ella', 'Orgullo', 1.2)])
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.88, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.88, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.9, 6.3, t/6.8), (0, 1.16, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=1.194, ella=1.131), dict(el=3.594, ella=3.446)
def f(t):
    if t < 2.4: z = lambda q: -1.8 + VC[q]*t; L = [('Caminar', 0)]; m = -1.8 + 1.16*t; return dict(quien=[P_('el', L, t, (-1.05, 0, z('el'))), P_('ella', L, t, (1.05, 0, z('ella')))], cam=cam(24, 7, 6.5, (0, 1.05, m), 27), centro=(0, 1, m), radio=2.8)
    w = t - 2.4
    if w < 2.0: z = lambda q: -4.4 + VR[q]*w; m = -4.4 + 3.52*w; return dict(quien=[P_('el', [('Correr', 0)], w, (-1.05, 0, z('el'))), P_('ella', [('Correr', 0)], w, (1.05, 0, z('ella')))], verde=.22, cam=cam(180 + mz(14, -16, w/2.0), 17, 6.3, (0, 1.08, m + .3), 30), centro=(0, 1, m), radio=2.9)
    w -= 2.0; T0 = .62; TA = .72; y = max(0, 4.6*(w - T0 + .04) - .5*12.4*(w - T0 + .04)**2) if w > T0 - .04 else 0; L = [('Correr', 0), ('Salto', T0 - .10), ('Aire', T0 + .22), ('Aterriza', T0 - .04 + TA), ('Idle', T0 + TA + .36)]; zz = lambda q: -2.6 + VR[q]*min(w, T0 + TA) + .12*min(1, max(0, (w - T0 - TA)/.2)); m = -2.6 + 3.52*min(w, T0 + TA)
    return dict(quien=[P_('el', L, w, (-1.05, y, zz('el'))), P_('ella', L, w, (1.05, y, zz('ella')))], cam=cam(62, 8, 7.0, (0, 1.08 + .55*y, m), 28), centro=(0, 1, m), radio=2.9)
escena('andar', 6.5, f, lambda t: ('pie', 'Caminar' if t < 2.4 else 'Correr' if t < 4.4 else 'Saltar', 'Las patas pisan sin resbalar'), [('pasos', c, a, b) for c, a, b in ((.44, 0, 2.4), (.28, 2.4, 4.4), (.28, 4.4, 5.0))] + [('ef', 'hab_viento', 4.92, .35, 1.2), ('el', 'Salto', 4.92)])

# ------------------------------------------------------------------------------ pelear
def bicho(n, x, z, pe, t, fuerte=True, gira=None, empuja=.30, piedra=0.0):
    """Mira al perro, y desde el primer golpe que le llega lo acusa. empuja: bloques que lo corren. piedra: cuántos segundos queda gris y quieto."""
    b = mob(n); g = math.degrees(math.atan2(-x, -z)) if gira is None else gira; ya = [p for p in pe if t >= p]; q = 'Guardia' if 'Guardia' in b.an else 'Idle'
    if not ya: return dict(m=n, L=[(q, t + x, 1)], x=(x, 0, z), giro=g)
    if piedra and t - ya[0] < piedra: return dict(m=n, L=[('Impacto', min(.12, t - ya[0]), 1)], x=(x, 0, z), giro=g, brillo=1 + 1.4*math.exp(-(t - ya[0])/.05), tinte=((.42, .42, .47), .85))
    w = t - ya[-1] if not piedra else max(0, t - ya[0] - piedra + .12); c = 'Impacto_fuerte' if (fuerte and len(ya) == 1) else 'Impacto'; T = b.largo(c); k = min(1, max(0, (w - T)/.18)); L = [(c, min(w, T), 1 - k), ('Aturdido', max(0, w - T), k)] if w > T else [(c, w, 1)]; r = math.hypot(x, z) or 1; d = empuja*suave((t - ya[0])/.25) if not piedra else 0
    return dict(m=n, L=L, x=(x + x/r*d, 0, z + z/r*d), giro=g, brillo=1 + 1.4*math.exp(-w/.05)*(not piedra))
def f(t):
    TT = (('Ataque1', .35), ('Ataque2', 1.25), ('Ataque3', 2.15)); L = [('Guardia', 0)] + list(TT) + [('Guardia', 2.95, 0)]; p, c, w = sigue('el', L, t); H = []; pe = []; bl = [(0, 4.2, 1.5)]; estudio.CAM[0] = mz(64, 48, t/3.9)
    for c_, t0 in TT:
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2]['pega']]
        if 0 <= t - t0 < 1.5: H.append(s)
    u = [t - x for x in pe if 0 <= t - x < .3]; R = dict(quien=[dict(q='el', p=p)], mobs=[bicho('hiena_punk', 0, 4.2, pe, t, False)], hechizos=H, cam=cam(estudio.CAM[0], 9, 8.2, (0, 1.12, 2.0), 29), centro=(0, 1, 2), radio=4.0)
    if u: R['sacude'] = (.25*math.exp(-min(u)/.09), t)
    return R
escena('basico', 3.9, f, lambda t: ('pie', 'Ataque básico', 'Un orbe de sombra que sale de la luna de su báculo'), [('el', 'Ataque1', .35), ('el', 'Ataque2', 1.25), ('el', 'Ataque3', 2.15)] + [('ef', 'lanzar_magia', x + .30, .9, 1) for x in (.35, 1.25, 2.15)] + [('ef', 'impacto_magia', x + .51, .9, 1) for x in (.35, 1.25, 2.15)])
G3 = [(0, 4.2), (1.5, 4.9), (-1.4, 5.1)]
FUERTES = ('Orbe_sombrio', 'Aullido_fantasma', 'Rayo_oscuro'); SEGUIDOS = ('Vacio', 'Eclipse', 'Plaga', 'Maldicion_ancestral', 'Manada_espectral')
CERCA = dict(Eclipse=1.04, Mal_de_ojo=1.02, Aullido_fantasma=.98, Orbe_sombrio=.94, Hueso_fantasma=.94, Maldicion_ancestral=.94, Plaga=.92)     # cuánto se acerca la cámara en cada una: que entre todo
def habil(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25, pega_yo=()):
    """ca: giro de y a, alto, distancia de y a, a dónde mira, radio de la sombra. pega_yo: los segundos en que los monstruos le pegan a él (al escudo)."""
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6}.get(bi, 1.0); bl = [(x, z, h) for x, z in G] or [(0, 3.0, 1.0)]; me = MEC.get(c.lower(), {}); pi = float(me['estado']['s']) if me.get('estado', {}).get('tipo') == 'petrificado' else 0.0
    def f(t):
        w = t - t0; La = actor(q).largo(c); u = suave(t/T); g = mz(ca[0], ca[1], u); estudio.CAM[0] = g; S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl); d = S[2]; pe = list(d.get('pega', ())); de = list(d.get('quien', range(len(pe)))); quien = [dict(q=q, p=sigue(q, [('Guardia', 0), (c, t0), ('Guardia', t0 + La, 0)], t)[0])]; mo = []
        for i, (x, z) in enumerate(G):
            L = [t0 + y for y, k in zip(pe, de) if k == i]
            if c in SEGUIDOS and L: L = [y for y in (L[0] + 1.0*j for j in range(6)) if y <= t] or L[:1]
            if c == 'Manada_espectral': L = [t0 + 2.9 + .12*i + 1.0*j for j in range(5)]
            b = bicho(bi, x, z, L, t, c in FUERTES, None, .22 if c not in SEGUIDOS else .05, pi if L else 0); at = [y for y in pega_yo if y - .35 <= t < y + .45]
            if at: n = 'Candadazo' if 'Candadazo' in mob(bi).an else 'Ataque1' if 'Ataque1' in mob(bi).an else 'Impacto'; b['L'] = [(n, t - at[0] + .35, 1)]
            mo.append(b)
        gol = [w - y for y in pe if 0 <= w - y < .35]; sa = (1.0 if c in ('Orbe_sombrio', 'Garras_del_abismo', 'Sello_de_piedra', 'Maldicion_ancestral') else .35)*math.exp(-min(gol)/.10) if gol else 0; R = dict(quien=quien, mobs=mo, hechizos=[S] if w >= 0 else [], cam=cam(g, ca[2], mz(ca[3], ca[4], u)*CERCA.get(c, .88), ca[5], 30), centro=(0, 1, ca[5][2]), radio=ca[6])
        if sa > .03: R['sacude'] = (sa, t)
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0)] + [('an', n, t0 + a, v) for n, a, v in ef])
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; S1_, S2_, S3_ = 'Sombra · ', 'Maldiciones · ', 'Espíritus · '
habil('el', 'Orbe_sombrio', 'Orbe sombrío', S1_ + 'una bola de sombra que revienta al chocar', 2.4, FU, [('junta', .08, .8), ('orbe', .60, 1), ('revienta', .87, 1)], (-56, -40, 9, 9.6, 9.0, (0, 1.1, 2.2), 4.6), [(0, 4.2), (1.1, 4.7), (-1.0, 4.9)])
habil('ella', 'Garras_del_abismo', 'Garras del abismo', S1_ + 'salen del suelo y los dejan de piedra', 2.7, FU, [('garras', .55, 1), ('piedra', .98, .8)], (-48, -32, 14, 9.6, 9.0, (0, 1.0, 2.3), 4.6), [(0, 2.4), (.3, 4.4)])
habil('ella', 'Rayo_oscuro', 'Rayo oscuro', S1_ + 'atraviesa a todos los de la fila', 2.0, RA, [('grunido', .05, .6), ('rayo', .60, 1)], (-56, -42, 9, 11.0, 10.4, (0, 1.15, 3.4), 5.2), [(0, 3.6), (.2, 6.2)])
habil('el', 'Vacio', 'Vacío', S1_ + 'un pozo que se traga la luz y los frena', 3.8, FU, [('vacio_carga', .06, .8), ('vacio', 1.0, 1)], (-40, -22, 18, 11.8, 10.8, (0, 1.05, 3.0), 5.4), [(0, 5), (1.3, 5.8), (-1.4, 4.4)])
habil('ella', 'Eclipse', 'Eclipse', S1_ + 'se hace de noche encima de ellos', 4.6, FU, [('eclipse_carga', .05, .8), ('eclipse', 1.5, 1)], (-34, -18, 13, 15.0, 13.8, (0, 2.62, 2.9), 6.6), [(0, 5), (1.8, 6.2), (-2, 5.4)])
habil('el', 'Maldicion_de_pulgas', 'Maldición de pulgas', S2_ + 'se rascan tanto que pegan más lento', 2.5, FU, [('pulgas', .20, 1)], (-50, -36, 9, 7.6, 7.2, (0, 1.0, 1.8), 3.8), [(0, 3.4)])
habil('ella', 'Mirada_de_piedra', 'Mirada de piedra', S2_ + 'lo mira fijo y queda hecho una estatua', 3.0, RA, [('mirada_carga', .06, .8), ('mirada', 1.0, 1), ('piedra', 1.22, .9)], (-52, -38, 9, 9.0, 8.4, (0, 1.1, 2.2), 4.4), [(0, 4.4)])
habil('el', 'Mal_de_ojo', 'Mal de ojo', S2_ + 'un ojo que no le quita la vista de encima', 2.9, RA, [('ojo', .60, 1)], (-52, -36, 9, 9.6, 9.0, (0, 1.62, 2.4), 4.6), [(0, 4.4)])
habil('ella', 'Plaga', 'Plaga', S2_ + 'destapa un frasco y lo revienta en el suelo', 3.7, FU, [('burbujas', .20, .8), ('frasco', 1.26, 1), ('plaga', 1.30, 1)], (-44, -26, 16, 11.4, 10.6, (0, 1.05, 3.0), 5.4), [(0, 5), (1.6, 5.6), (-1.5, 4.4)])
habil('el', 'Maldicion_ancestral', 'Maldición ancestral', S2_ + 'un perro de hueso sube a buscarlos', 4.4, FU, [('ancestral_carga', .05, .8), ('ancestral', 1.5, 1)], (-44, -26, 12, 13.2, 12.2, (0, 1.7, 3.0), 6.0), [(0, 5), (1.9, 5.8), (-1.8, 4.4)])
habil('ella', 'Hueso_fantasma', 'Hueso fantasma', S3_ + 'rebota entre tres', 2.0, HI, [('hueso', .18, 1), ('hueso_da', .32, .9), ('hueso_da', .50, .9), ('hueso_da', .68, .9)], (-46, -32, 13, 11.0, 10.4, (0, 1.0, 2.9), 5.2), [(0, 3.6), (2.2, 4.8), (-1.6, 6)])
habil('el', 'Sello_de_piedra', 'Sello de piedra', S3_ + 'un golpe en el suelo y todos quedan de piedra', 2.5, FU, [('sello', .20, 1), ('piedra', .34, .8)], (-30, -10, 20, 10.4, 9.8, (0, .95, .2), 4.8), [(0, 2.2), (1.8, .5), (-1.8, .8)])
habil('ella', 'Espiritu_guardian', 'Espíritu guardián', S3_ + 'silba y llega un perro fantasma a cuidarlo', 3.2, FU, [('guardian', .20, 1)], (-24, -2, 12, 8.2, 7.6, (0, 1.12, .2), 3.8), [(1.6, 1.7), (-1.6, 1.5)], pega_yo=(1.5, 2.3))
habil('el', 'Aullido_fantasma', 'Aullido fantasma', S3_ + 'aúlla, y los espíritus aúllan con él', 2.7, FU, [('aullido', .20, 1)], (-34, -14, 14, 12.0, 11.2, (0, 1.75, .4), 5.4), [(0, 3), (2.2, 1), (-2.4, 1.4)])
habil('ella', 'Manada_espectral', 'Manada espectral', S3_ + 'cuatro lobos fantasma corren a morder', 4.9, RA, [('manada_carga', .05, .8), ('manada', 1.5, 1)], (-40, -20, 14, 11.8, 10.8, (0, 1.15, 1.8), 5.4), [(0, 4.6), (2.0, 5.0)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.4, g=(14, -8), ia=0., ib=0., my=1.16):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.90, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.90, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, my, 0), 27), centro=(0, 1, 0), radio=2.8)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.6, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa', dist=6.0, my=1.26)
pareja('siente3', 'Orgullo', 'Tristeza', 2.9, 'Orgullo', 'Tristeza', dist=6.4, ib=.6)
pareja('a_solas', 'Escarba', 'Polilla', 5.5, 'Encuentra un hueso y lo guarda', 'Juega con una polilla', dist=6.6, g=(-10, 12), my=1.02)
pareja('rasca', 'Se_rasca', 'Se_sacude', 3.0, 'Se rasca una pulga', 'Se sacude entera', dist=5.8, g=(12, -10), ia=.3, my=1.02)
pareja('baile', 'Baile', 'Baile', 3.0, 'Baile', 'Baile', dist=6.2, ib=1.0)
def f(t): return dict(quien=[P_('el', [('Sentado', 0, .4)], t, (-.84, 0, 0), 12), P_('ella', [('Dormido', 0), ('Despierta', 1.9)], t, (.84, 0, 0), -12)], cam=cam(mz(16, -8, suave(t/3)), 8, 5.4, (0, .78, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('sentado', 2.9, f, lambda t: ('dos', 'Se sienta', 'Duerme'), [('ella', 'Despierta', 1.9)])
def f(t):
    L = [('Guardia', 0), ('Impacto_fuerte', .35), ('Aturdido', 1.05), ('Cae', 2.4), ('Caido', 3.42), ('Levanta', 3.8), ('Victoria', 4.8)]; G = lambda a: [('Guardia', a, 1)]
    c = t + .60 if t < 1.15 else t - 1.45 if t >= 1.45 and t < 3.2 else None; k = 1 if c is None else min(1, max(0, (t - .95)/.20)) if t < 1.15 else min(1, max(0, 1 - (t - 1.45)/.2)) if t < 1.65 else min(1, max(0, (t - 2.95)/.25)); hi = [dict(m='hiena_punk', L=G(t) if k >= 1 else [('Candadazo', c, 1 - k), ('Guardia', t, k)], x=(0, 0, 2.10), giro=180)] if t < 4.7 else []
    sa = max([math.exp(-(t - x)/.10) for x in (.35, 2.4) if t >= x], default=0); R = dict(quien=[P_('el', L, t, (0, 0, 0), 0)], mobs=hi, cam=cam(mz(-52, -30, suave(t/6.6)), mz(9, 16, ps(t, 2.2, 3.0)) - 9*ps(t, 4.3, 5.1), 6.4, (0, mz(1.10, .78, ps(t, 2.2, 3.0)) + .32*ps(t, 4.3, 5.1), mz(.8, .3, ps(t, 4.1, 4.9))), 28), centro=(0, 1, 1), radio=3.2)
    if sa > .03: R['sacude'] = (.8*sa, t)
    return R
escena('golpes', 6.6, f, lambda t: ('pie', 'Golpeado' if t < 1.05 else 'Aturdido' if t < 2.4 else 'Cae' if t < 3.8 else 'Se levanta de un salto' if t < 4.8 else 'Victoria', 'Todo lo que le pasa se le nota'), [('el', 'Aturdido', 1.05), ('el', 'Cae', 2.4), ('el', 'Levanta', 3.8), ('el', 'Victoria', 4.8), ('ef', IMP, .35, .9, .9), ('ef', IMP, 2.4, .9, .8)])
def f(t):
    return dict(quien=[P_('el', [('Orgullo', 0, .2), ('Idle', actor('el').largo('Orgullo') - .2, 0)], t, (-.95, 0, 0), 10, 'legendario'), P_('ella', [('Orgullo', 0, 0.), ('Idle', actor('ella').largo('Orgullo'), 0)], t, (.95, 0, 0), -10, 'legendario')], cam=cam(mz(12, -10, suave(t/4)), mz(6, 2, suave(t/4)), mz(7.2, 6.2, suave(t/4)), (0, 1.20, 0), 27), centro=(0, 1, 0), radio=2.8)
escena('cierre', 4.2, f, lambda t: ('titulo', 'El Labrador brujo', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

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
