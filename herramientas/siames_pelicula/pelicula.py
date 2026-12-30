"""pelicula.py: la película del Siamés monje. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos), como en negro_pelicula/pelicula.py.
  python3 pelicula.py muestra salida.jpg [n] [escena,...] [ancho]   una tira con n cuadros de cada escena
  python3 pelicula.py filma carpeta [proc] [escena,...]             todos los cuadros (salta los que ya están)
  python3 monta.py carpeta salida.mp4                               junta cuadros, rótulos y sonido"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from estudio import *
import estudio
cuadro = estudio.cuadro
FPS = 24; RAIZ = '/home/user/gatos-vs-perros/'
mz = lambda a, b, u: a + (b - a)*u
ps = lambda t, a, b: suave((t - a)/(b - a))
def cam(giro, alt, dist, mira, fov=28): return dict(giro=giro, alt=alt, dist=dist, mira=tuple(mira), fov=fov)
def P_(q, L, t, x=(0, 0, 0), giro=0, ropa='superior', brillo=1.0): return dict(q=q, p=sigue(q, L, t)[0], x=x, giro=giro, ropa=ropa, brillo=brillo)
ESC = []
def escena(n, T, f, rot=None, son=()): ESC.append((n, T, f, rot or (lambda t: None), list(son)))
IMP = 'impacto_contundente'

# ------------------------------------------------------------------------------ quién es
def f(t):
    u = suave(t/6.0); return dict(quien=[P_('el', [('Idle', 0, .4), ('Saludo', 1.2), ('Idle', 3.2, 0)], t, (-.82, 0, 0), 9), P_('ella', [('Idle', 0, 2.0), ('Saludo', 2.0), ('Idle', 4.0, 0)], t, (.82, 0, 0), -9)], cam=cam(mz(-26, 14, u), mz(2, 7, u), mz(5.6, 6.8, u), (0, mz(1.22, .98, u), 0), 27), centro=(0, 1, 0), radio=2.6)
escena('apertura', 5.8, f, lambda t: ('titulo', 'El Siamés', 'El monje, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Puños'); TV = [.7, 1.45, 2.2, 2.95, 3.7]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4])] if n < 5 else [('Libre', 0), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.80, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.80, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.8)), 6, mz(6.0, 6.6, suave(t/5.8)), (0, 1.0, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('se_viste', 6.0, f, lambda t: ('pie', 'Sin armadura' if t < TV[0] else 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'El mismo siamés, sin nada puesto'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.85), ('ella', 'Victoria', 3.85)])
def f(t): u = suave(t/3.6); return dict(quien=[P_('el', [('Idle', 0, 1.)], t, (-.80, 0, 0), 0), P_('ella', [('Idle', 0, 2.4)], t, (.80, 0, 0), 0)], cam=cam(mz(120, 206, u), 7, 6.2, (0, 1.02, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('espalda', 3.6, f, lambda t: ('dos', 'Una cola de pavo real', 'El templo al amanecer') if t > .9 else None)
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.80, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.80, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.6, 6.0, t/6.8), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=1.04, ella=.98), dict(el=3.14, ella=2.96)
def f(t):
    if t < 2.4: z = lambda q: -1.6 + VC[q]*t; L = [('Caminar', 0)]; m = -1.6 + 1.0*t; return dict(quien=[P_('el', L, t, (-1.05, 0, z('el'))), P_('ella', L, t, (1.05, 0, z('ella')))], cam=cam(24, 7, 6.2, (0, 1.0, m), 27), centro=(0, 1, m), radio=2.6)
    w = t - 2.4
    if w < 2.3: z = lambda q: -4.6 + VR[q]*w; m = -4.6 + 3.05*w; return dict(quien=[P_('el', [('Correr', 0)], w, (-1.05, 0, z('el'))), P_('ella', [('Correr', 0)], w, (1.05, 0, z('ella')))], cam=cam(180 + mz(14, -16, w/2.3), 17, 6.0, (0, 1.05, m + .3), 30), centro=(0, 1, m), radio=2.8)
    w -= 2.3; T0 = .62; TA = .72; y = max(0, 4.6*(w - T0 + .04) - .5*12.4*(w - T0 + .04)**2) if w > T0 - .04 else 0; L = [('Correr', 0), ('Salto', T0 - .10), ('Aire', T0 + .22), ('Aterriza', T0 - .04 + TA), ('Idle', T0 + TA + .36)]; zz = lambda q: -2.2 + VR[q]*min(w, T0 + TA) + .12*min(1, max(0, (w - T0 - TA)/.2)); m = -2.2 + 3.0*min(w, T0 + TA)
    return dict(quien=[P_('el', L, w, (-1.05, y, zz('el'))), P_('ella', L, w, (1.05, y, zz('ella')))], cam=cam(62, 8, 6.7, (0, 1.05 + .55*y, m), 28), centro=(0, 1, m), radio=2.8)
escena('andar', 6.8, f, lambda t: ('pie', 'Caminar' if t < 2.4 else 'Correr' if t < 4.7 else 'Saltar', 'Las patas pisan sin resbalar'), [('pasos', c, a, b) for c, a, b in ((.44, 0, 2.4), (.28, 2.4, 4.7), (.28, 4.7, 5.3))] + [('ef', 'hab_viento', 5.22, .35, 1.2), ('el', 'Salto', 5.22)])

# ------------------------------------------------------------------------------ pelear
def bicho(n, x, z, pe, t, fuerte=True, gira=None, empuja=.30, sube=None):
    """Mira al gato, y desde el primer golpe que le llega lo acusa. empuja: bloques que lo corren (negativo, lo atraen). sube: (cuándo, cuánto alto)."""
    b = mob(n); g = math.degrees(math.atan2(-x, -z)) if gira is None else gira; ya = [p for p in pe if t >= p]; q = 'Guardia' if 'Guardia' in b.an else 'Idle'
    if not ya: return dict(m=n, L=[(q, t + x, 1)], x=(x, 0, z), giro=g)
    w = t - ya[-1]; c = 'Impacto_fuerte' if (fuerte and len(ya) == 1) else 'Impacto'; T = b.largo(c); k = min(1, max(0, (w - T)/.18)); L = [(c, min(w, T), 1 - k), ('Aturdido', max(0, w - T), k)] if w > T else [(c, w, 1)]; r = math.hypot(x, z) or 1; d = empuja*suave((t - ya[0])/.25) if empuja > 0 else empuja*suave((t - ya[0])/1.6); y = 0
    if sube and 0 < t - sube[0] < .9: u = (t - sube[0])/.9; y = sube[1]*4*u*(1 - u); g += 400*u
    return dict(m=n, L=L, x=(x + x/r*d, y, z + z/r*d), giro=g, brillo=1 + 1.4*math.exp(-w/.05))
def f(t):
    TT = (('Ataque1', .35), ('Ataque2', 1.25), ('Ataque3', 2.15)); L = [('Guardia', 0)] + list(TT) + [('Guardia', 2.95, 0)]; p, c, w = sigue('el', L, t); H = []; pe = []; bl = [(0, 1.55, 1.5)]
    for c_, t0 in TT:
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2]['pega']]
        if 0 <= t - t0 < 1.4: H.append(s)
    u = [t - x for x in pe if 0 <= t - x < .3]; R = dict(quien=[dict(q='el', p=p)], mobs=[bicho('hiena_punk', 0, 1.6, pe, t, False)], hechizos=H, cam=cam(mz(66, 44, t/3.9), 9, 5.9, (0, 1.05, .85), 29), centro=(0, 1, 1), radio=3.0)
    if u: R['sacude'] = (.4*math.exp(-min(u)/.09), t)
    return R
escena('basico', 3.9, f, lambda t: ('pie', 'Ataque básico', 'Codos, rodillas y patadas: ocho armas en vez de dos'), [('el', 'Ataque1', .35), ('el', 'Ataque2', 1.25), ('el', 'Ataque3', 2.15)])
G3 = [(0, 1.75), (1.35, 2.15), (-1.35, 2.05)]; G1 = [(0, 1.55)]; GR = [(0, 1.9), (1.7, .5), (-1.7, .7), (.9, -1.7)]; GL = [(0, 2.6), (.45, 5.2), (-.4, 8.0)]
SOLO = ('Rafaga_de_punos', 'Codazo', 'Cien_golpes', 'Palma_interior'); TODAS = ('Torbellino', 'Remolino', 'Mil_palmas'); FUERTES = ('Patada_voladora', 'Codazo', 'Puno_del_dragon', 'Palmada_de_aire', 'Explosion_de_chi', 'Tornado')
def habil(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25, amigo=None):
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6}.get(bi, 1.0); bl = [(x, z, h) for x, z in G] or [(0, 3.0, 1.0)]
    if amigo: bl = [(amigo[1], amigo[2], 1.1)]
    def f(t):
        w = t - t0; La = actor(q).largo(c); S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl); d = S[2]; pe = d['pega']; u = suave(t/T); Q = dict(q=q, p=sigue(q, [('Guardia', 0), (c, t0), ('Guardia', t0 + La, 0)], t)[0]); mv = d.get('mueve'); quien = [Q]
        if mv: k_ = min(1, max(0, (w - mv[0])/(mv[1] - mv[0]))); Q['x'] = (0, d.get('sube', 0)*math.sin(math.pi*k_), mv[2]*k_)
        if amigo: cu = [t - t0 - x for x in d.get('cura', ()) if t - t0 >= x]; a = amigo[0]; quien.append(P_(a, [('Herido', 0), ('Victoria', t0 + .62)], t, (amigo[1], 0, amigo[2]), math.degrees(math.atan2(-amigo[1], -amigo[2])) + 28, 'superior', 1 + (.6*math.exp(-min(cu)/.15) if cu else 0)))
        mo = []
        for i, (x, z) in enumerate(G):
            L = pe if c in TODAS else (pe if i == 0 else []) if c in SOLO else [pe[min(i, len(pe) - 1)]] if pe else []
            if c == 'Patada_voladora' and i and math.hypot(x, z - 4) > 1.7: L = []
            mo.append(bicho(bi, x, z, [t0 + y for y in L], t, c in FUERTES, None if c != 'Mil_palmas' else math.degrees(math.atan2(-x, -z)), empuja={'Torbellino': -.55, 'Remolino': .12, 'Palmada_de_aire': 1.3, 'Explosion_de_chi': 1.0, 'Patada_voladora': .5, 'Codazo': .55, 'Tornado': .3, 'Mil_palmas': .05}.get(c, .25), sube=(t0 + L[0], 1.5) if c == 'Tornado' and L else None))
        gol = [w - y for y in pe if 0 <= w - y < .35]; sa = (1.0 if d.get('fuerte') else .45)*math.exp(-min(gol)/.10) if gol else 0; R = dict(quien=quien, mobs=mo, hechizos=[S] if w >= 0 else [], cam=cam(mz(ca[0], ca[1], u), ca[2], mz(ca[3], ca[4], u), ca[5], 30), centro=(0, 1, ca[5][2]), radio=ca[6] if len(ca) > 6 else 3.4)
        if sa > .03: R['sacude'] = (sa, t)
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0)] + [('ef', n, t0 + a, v, k) for n, a, v, k in ef] + ([(amigo[0], 'Victoria', t0 + .62)] if amigo else []))
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; P1_, P2_, P3_ = 'Puños · ', 'Viento · ', 'Chi · '
habil('el', 'Rafaga_de_punos', 'Ráfaga de puños', P1_ + 'puño, codo y rodilla, cinco en medio segundo', 1.9, RA, [], (62, 48, 9, 5.8, 5.4, (0, 1.05, .8)), G1)
habil('el', 'Patada_voladora', 'Patada voladora', P1_ + 'el salto de Hanuman, con la rodilla por delante', 2.1, FU, [('hab_viento', .10, .5, 1.3), (IMP, .45, .8, .9)], (76, 58, 11, 9.4, 8.6, (0, .95, 2.5), 5.0), [(0, 4.45), (1.2, 4.9), (-1.2, 4.7)])
habil('ella', 'Codazo', 'Codazo', P1_ + 'cae de arriba y parte el piso como un coco', 1.6, HI, [(IMP, .2, .7, 1.1)], (-60, -46, 9, 5.8, 5.4, (0, 1.0, .8)), [(0, 1.35)])
habil('ella', 'Cien_golpes', 'Cien golpes', P1_ + 'una estampida de elefantes de oro', 2.3, RA, [(IMP, 1.04, .8, .9)], (-64, -44, 9, 6.0, 5.4, (0, 1.05, .8)), G1)
habil('el', 'Puno_del_dragon', 'Puño del dragón', P1_ + 'la naga de tres cabezas atraviesa toda la línea', 2.5, RA, [('hab_fuego', .2, .7, .9)], (-66, -50, 14, 14.6, 13.8, (0, 1.2, 5.0), 8.0), GL)
habil('ella', 'Torbellino', 'Torbellino', P2_ + 'su pierna hace viento y los atrae', 2.9, FU, [('hab_viento', .1, .6, .9)], (-44, -20, 18, 9.0, 8.4, (0, .90, .2), 4.6), GR)
habil('ella', 'Paso_del_viento', 'Paso del viento', P2_ + 'surfea una ráfaga seis bloques', 1.9, FU, [('hab_viento', .05, .7, 1.4)], (-78, -62, 10, 11.4, 10.6, (0, 1.0, 3.0), 5.6), [(1.6, 7.6), (-1.5, 7.9)])
habil('el', 'Palmada_de_aire', 'Palmada de aire', P2_ + 'un aplauso gigante que empuja', 2.1, HI, [('hab_viento', .19, .7, .8)], (60, 44, 12, 9.4, 8.8, (0, 1.0, 2.2), 5.0), [(0, 2.4), (.7, 3.6), (-.6, 4.4)])
habil('el', 'Remolino', 'Remolino', P2_ + 'baila, y cada vuelta siembra flores', 2.6, FU, [('hab_viento', .1, .5, 1.1)], (48, 24, 19, 9.2, 8.6, (0, .95, .2), 4.6), GR)
habil('ella', 'Tornado', 'Tornado', P2_ + 'un elefante de aire empuja su propia trompa', 2.6, HI, [('hab_viento', .2, .8, .7)], (-52, -30, 13, 14.0, 13.0, (0, 1.6, 4.4), 7.5), GL)
habil('el', 'Meditacion', 'Meditación', P3_ + 'hace cantar su cuenco y se abre el loto', 3.2, FU, [('hab_curar', .4, .5, .9)], (-26, 14, 6, 5.8, 5.2, (0, 1.10, 0)), [])
habil('ella', 'Palma_interior', 'Palma interior', P3_ + 'toca por delante y la naga sale por la espalda', 1.8, RA, [('hab_luz', .2, .5, .8)], (-66, -48, 9, 6.0, 5.6, (0, 1.05, .9)), G1)
habil('ella', 'Toque_vital', 'Toque vital', P3_ + 'un toquecito en la nariz y le florece un collar', 2.7, FU, [('hab_curar', .5, .7, 1.1)], (-70, -50, 9, 7.2, 6.6, (0, 1.05, 1.4), 3.6), [], amigo=('el', 0, 2.7))
habil('el', 'Explosion_de_chi', 'Explosión de chi', P3_ + 'rompe el piso y sale un loto gigante', 2.3, FU, [('hab_luz', .58, .8, .7), (IMP, .61, .8, .8)], (40, 22, 18, 10.4, 10.0, (0, .95, .2), 5.2), GR + [(-1.0, -1.9)])
habil('ella', 'Mil_palmas', 'Mil palmas', P3_ + 'abre mil brazos de oro, y el último lo tapa todo', 3.2, RA, [], (-46, -26, 17, 13.6, 12.6, (0, 1.5, 2.9), 7.0), [(0, 4.2), (1.7, 5.0), (-1.6, 5.2)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.0, g=(14, -8), ia=0., ib=0., my=1.12):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.82, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.82, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, my, 0), 27), centro=(0, 1, 0), radio=2.6)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.6, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa')
pareja('siente3', 'Orgullo', 'Tristeza', 2.9, 'Orgullo', 'Tristeza', dist=6.4, ib=.6)
pareja('a_solas', 'Coco', 'Habla', 4.0, 'Parte un coco', 'Conversa sin parar', dist=6.0, g=(-12, 12))
pareja('wai', 'Wai_kru', 'Wai_kru', 3.6, 'Saluda a su maestro', 'Saluda a su maestro', dist=6.4, g=(10, -10))
pareja('baile', 'Baile', 'Baile', 2.6, 'Baile', 'Baile', dist=6.0, ib=1.0)
def f(t): return dict(quien=[P_('el', [('Sentado', 0, .4)], t, (-.76, 0, 0), 12), P_('ella', [('Dormido', 0), ('Despierta', 1.9)], t, (.76, 0, 0), -12)], cam=cam(mz(16, -8, suave(t/3)), 8, 5.0, (0, .74, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('sentado', 2.9, f, lambda t: ('dos', 'Se sienta', 'Duerme'), [('ella', 'Despierta', 1.9)])
def f(t):
    L = [('Guardia', 0), ('Impacto_fuerte', .35), ('Aturdido', 1.05), ('Cae', 2.4), ('Caido', 3.42), ('Levanta', 3.8), ('Victoria', 4.8)]; G = lambda a: [('Guardia', a, 1)]
    c = t + .60 if t < 1.15 else t - 1.45 if t >= 1.45 and t < 3.2 else None; k = 1 if c is None else min(1, max(0, (t - .95)/.20)) if t < 1.15 else min(1, max(0, 1 - (t - 1.45)/.2)) if t < 1.65 else min(1, max(0, (t - 2.95)/.25)); hi = [dict(m='hiena_punk', L=G(t) if k >= 1 else [('Candadazo', c, 1 - k), ('Guardia', t, k)], x=(0, 0, 2.05), giro=180)] if t < 4.7 else []
    sa = max([math.exp(-(t - x)/.10) for x in (.35, 2.4) if t >= x], default=0); R = dict(quien=[P_('ella', L, t, (0, 0, 0), 0)], mobs=hi, cam=cam(mz(-52, -30, suave(t/6.6)), mz(9, 16, ps(t, 2.2, 3.0)) - 9*ps(t, 4.3, 5.1), 6.0, (0, mz(1.05, .75, ps(t, 2.2, 3.0)) + .30*ps(t, 4.3, 5.1), mz(.8, .3, ps(t, 4.1, 4.9))), 28), centro=(0, 1, 1), radio=3.2)
    if sa > .03: R['sacude'] = (.8*sa, t)
    return R
escena('golpes', 6.6, f, lambda t: ('pie', 'Golpeada' if t < 1.05 else 'Aturdida' if t < 2.4 else 'Cae' if t < 3.8 else 'Se levanta de un salto' if t < 4.8 else 'Victoria', 'Todo lo que le pasa se le nota'), [('ella', 'Aturdido', 1.05), ('ella', 'Cae', 2.4), ('ella', 'Levanta', 3.8), ('ella', 'Victoria', 4.8), ('ef', IMP, .35, .9, .9), ('ef', IMP, 2.4, .9, .8)])
def f(t):
    return dict(quien=[P_('el', [('Orgullo', 0, .2), ('Idle', actor('el').largo('Orgullo') - .2, 0)], t, (-.86, 0, 0), 10, 'legendario'), P_('ella', [('Orgullo', 0, 0.), ('Idle', actor('ella').largo('Orgullo'), 0)], t, (.86, 0, 0), -10, 'legendario')], cam=cam(mz(12, -10, suave(t/4)), mz(6, 2, suave(t/4)), mz(6.8, 5.8, suave(t/4)), (0, 1.14, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('cierre', 4.2, f, lambda t: ('titulo', 'El Siamés monje', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

DURA = [int(round(e[1]*FPS)) for e in ESC]
def carga():
    for q in ('el', 'ella'): actor(q); [actor(q).color(r) for r in ('normal', 'epico', 'legendario')]
    plaza(); hech(); [mob(n) for n in ('raton_ladron', 'sapo_ninja', 'hiena_punk')]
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
