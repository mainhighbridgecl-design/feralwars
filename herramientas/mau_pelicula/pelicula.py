"""pelicula.py: la película del Mau egipcio arquero. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos).
  python3 pelicula.py muestra salida.jpg [n] [escena,...]   una tira con n cuadros de cada escena
  python3 pelicula.py filma carpeta [proc]                  todos los cuadros (salta los que ya están)
  python3 pelicula.py monta carpeta salida.mp4              junta cuadros, rótulos y sonido (monta.py)"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from estudio import *
from rodaje import _A
FPS = 24; RAIZ = '/home/user/gatos-vs-perros/'
mz = lambda a, b, u: a + (b - a)*u
ps = lambda t, a, b: suave((t - a)/(b - a))
def cam(giro, alt, dist, mira, fov=28): return dict(giro=giro, alt=alt, dist=dist, mira=tuple(mira), fov=fov)
def P_(q, L, t, x=(0, 0, 0), giro=0, ropa='superior', brillo=1.0): return dict(q=q, p=sigue(q, L, t)[0], x=x, giro=giro, ropa=ropa, brillo=brillo)
ESC = []
def escena(n, T, f, rot=None, son=()): ESC.append((n, T, f, rot or (lambda t: None), list(son)))

# ------------------------------------------------------------------------------ quién es
def f(t):
    u = suave(t/6.0); return dict(quien=[P_('el', [('Idle', 0, .4), ('Saludo', 1.2), ('Idle', 3.1, 0)], t, (-.80, 0, 0), 9), P_('ella', [('Idle', 0, 2.0), ('Saludo', 2.0), ('Idle', 3.9, 0)], t, (.80, 0, 0), -9)], cam=cam(mz(-26, 14, u), mz(3, 7, u), mz(5.6, 6.9, u), (0, mz(1.22, .98, u), 0), 27), centro=(0, 1, 0), radio=2.6)
escena('apertura', 5.8, f, lambda t: ('titulo', 'Mau egipcio', 'El gato arquero, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])

# ------------------------------------------------------------------------------ sin nada puesto
def f(t):
    if t < 5.0: g = mz(28, -20, suave(t/5)); a = [('Libre', 0, .2), ('Se_lame', .5), ('Libre', 4.1, 0)]; b = [('Libre', 0, 1.), ('Se_estira', 1.0), ('Libre', 4.2, 0)]; c = cam(g, 7, mz(5.6, 5.0, suave(t/5)), (0, .98, 0), 27)
    else: w = t - 5.0; g = mz(150, 212, suave(w/4.4)); a = [('Baile', 0)]; b = [('Baile', 0, 1.0)]; t = w; c = cam(g, 9, 5.5, (0, .96, 0), 27)
    k = .74 if c['dist'] != 5.5 else .98; return dict(quien=[P_('el', a, t, (-k, 0, 0), 6, ''), P_('ella', b, t, (k, 0, 0), -6, '')], cam=c, centro=(0, 1, 0), radio=2.6)
escena('sin_nada', 9.0, f, lambda t: ('pie', 'Sin armadura', 'Mechones en punta, manchas y cola con anillos'), [('el', 'Se_lame', .5), ('ella', 'Se_estira', 1.0), ('el', 'Baile', 5.0), ('ella', 'Baile', 5.0)])
import mau_vivo as MV
TOQ = [(dict(), dict(), 'nada', 'liso', 'oreja', 'jopo'), (dict(piel=1, tinta=1), dict(piel=6, tinta=2, ojo=5), 'cicatriz', 'patillas', 'nada', 'liso'), (dict(piel=4, ojo=1, nariz=2), dict(piel=5, tinta=5, ojo=3), 'nada', 'jopo', 'cicatriz', 'patillas'), (dict(piel=9, tinta=6, ojo=2), dict(piel=8, tinta=4, dibujo=2, ojo=4), 'oreja', 'liso', 'nada', 'jopo'), (dict(piel=7, tinta=3, ojo=3), dict(piel=3, tinta=1, ojo=8), 'las_dos', 'los_dos', 'las_dos', 'patillas')]
def f(t):
    i = min(4, int(t/.95)); d = t - .95*i; a, b, m1, k1, m2, k2 = TOQ[i]; br = 1 + (.7*math.exp(-d/.10) if i else 0); Q = [P_('el', [('Libre', 0, .4)], t, (-.62, 0, 0), 12, '', br), P_('ella', [('Libre', 0, 2.)], t, (.62, 0, 0), -12, '', br)]
    for q, tn, ma, me in ((Q[0], a, m1, k1), (Q[1], b, m2, k2)): q['tono'] = {**tn, 'formas': MV.formas(ma, me)}
    return dict(quien=Q, cam=cam(mz(-16, 16, t/4.8), 5, 4.3, (0, 1.20, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('a_gusto', 4.8, f, lambda t: ('pie', 'A gusto de cada uno', 'Pelo, manchas, ojos, nariz, oreja, cicatriz y mechones'), [('ef', 'hab_luz', .95*i, .35, 1 + .06*i) for i in (1, 2, 3, 4)])

# ------------------------------------------------------------------------------ se viste
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Arco y carcaj'); TV = [.6, 1.35, 2.1, 2.85, 3.6]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4])] if n < 5 else [('Libre', 0), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.80, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.80, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.6)), 6, mz(6.2, 6.8, suave(t/5.6)), (0, 1.0, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('se_viste', 5.8, f, lambda t: ('pie', 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'Cada pieza aparece al equiparla'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.75), ('ella', 'Victoria', 3.75)])
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.80, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.80, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.6, 5.9, t/6.8), (0, 1.06, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=1.39, ella=1.31), dict(el=4.31, ella=4.07)
def f(t):
    if t < 2.4: z = lambda q: -2.0 + VC[q]*t; L = [('Caminar', 0)]; Q = [P_('el', L, t, (-1.05, 0, z('el'))), P_('ella', L, t, (1.05, 0, z('ella')))]; m = -2.0 + 1.3*t; return dict(quien=Q, cam=cam(24, 7, 6.4, (0, 1.0, m), 27), centro=(0, 1, m), radio=2.6)
    w = t - 2.4
    if w < 2.5: z = lambda q: -5.5 + VR[q]*w; m = -5.5 + 4.0*w; return dict(quien=[P_('el', [('Correr', 0)], w, (-1.05, 0, z('el'))), P_('ella', [('Correr', 0)], w, (1.05, 0, z('ella')))], cam=cam(180 + mz(14, -16, w/2.5), 17, 6.2, (0, 1.05, m + .3), 30), centro=(0, 1, m), radio=2.8)
    w -= 2.5; z = lambda q: -2.6 + VR[q]*min(w, 1.25) + 0*w; T0 = .62; TA = .72; y = max(0, 4.6*(w - T0 + .04) - .5*12.4*(w - T0 + .04)**2) if w > T0 - .04 else 0; L = [('Correr', 0), ('Salto', T0 - .10), ('Aire', T0 + .22), ('Aterriza', T0 - .04 + TA), ('Idle', T0 + TA + .36)]; zz = lambda q: -2.6 + VR[q]*min(w, T0 + TA) + .12*min(1, max(0, (w - T0 - TA)/.2)); m = -2.6 + 4.0*min(w, T0 + TA)*1.0
    return dict(quien=[P_('el', L, w, (-1.05, y, zz('el'))), P_('ella', L, w, (1.05, y, zz('ella')))], cam=cam(62, 8, 6.9, (0, 1.10 + .55*y, m), 28), centro=(0, 1, m), radio=2.8)
escena('andar', 7.0, f, lambda t: ('pie', 'Caminar' if t < 2.4 else 'Correr' if t < 4.9 else 'Saltar', 'Las patas pisan sin resbalar'), [('pasos', c, a, b) for c, a, b in ((.44, 0, 2.4), (.28, 2.4, 4.9), (.28, 4.9, 5.5))] + [('ef', 'hab_viento', 5.42, .35, 1.2)])

# ------------------------------------------------------------------------------ pelear
def bicho(n, x, z, pe, t, fuerte=True, h=None, aqui=(0, 0)):
    """Mira al arquero, y desde el primer golpe que le llega lo acusa."""
    b = mob(n); g = math.degrees(math.atan2(aqui[0] - x, aqui[1] - z)); ya = [p for p in pe if t >= p]; q = 'Guardia' if 'Guardia' in b.an else 'Idle'
    if not ya: return dict(m=n, L=[(q, t + x, 1)], x=(x, 0, z), giro=g)
    w = t - ya[-1]; c = 'Impacto_fuerte' if (fuerte and len(ya) == 1) else 'Impacto'; T = b.largo(c); k = min(1, max(0, (w - T)/.18)); L = [(c, min(w, T), 1 - k), ('Aturdido', max(0, w - T), k)] if w > T else [(c, w, 1)]; d = .30*suave((t - ya[0])/.25) if fuerte else .10*suave((t - ya[0])/.2); r = math.hypot(x, z); return dict(m=n, L=L, x=(x*(1 + d/r), 0, z*(1 + d/r)), giro=g, brillo=1 + 1.4*math.exp(-w/.05))
def f(t):
    L = [('Guardia', 0), ('Ataque1', .35), ('Ataque2', 1.15), ('Ataque3', 1.95), ('Guardia', 2.75, 0)]; p, c, w = sigue('el', L, t); H = []; pe = []; bl = [(0, 4.6, 1.5)]
    for c_, t0 in (('Ataque1', .35), ('Ataque2', 1.15), ('Ataque3', 1.95)): 
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2].get('pega', [])[:1]]
        if 0 <= t - t0 < 1.6: H.append(s)
    return dict(quien=[dict(q='el', p=p)], mobs=[bicho('hiena_punk', 0, 4.6, pe, t, len(pe) == 3 and t > pe[-1])], hechizos=H, cam=cam(mz(62, 48, t/3.6), 10, 7.0, (0, 1.1, 2.15), 30), centro=(0, 1, 2), radio=4.0)
escena('basico', 3.7, f, lambda t: ('pie', 'Ataque básico', 'Tres flechas seguidas'), [('el', 'Ataque1', .35), ('el', 'Ataque2', 1.15), ('el', 'Ataque3', 1.95)] + [('ef', 'impacto_flecha', .35 + .8*i + .32 + .33, .8, 1.0) for i in range(3)])
def f(t):
    L = [('Guardia_libre', 0), ('Zarpazo1', .25), ('Zarpazo2', .95), ('Guardia_libre', 1.75, 0)]; return dict(quien=[P_('ella', L, t, (0, 0, 0), 0, '')], mobs=[bicho('raton_ladron', 0, 1.05, [.25 + .28, .95 + .28], t, False)], cam=cam(58, 9, 5.0, (0, .85, .5), 28), centro=(0, .8, .5), radio=2.4)
escena('zarpazos', 2.4, f, lambda t: ('pie', 'Sin arco', 'Pega con las garras'), [('ella', 'Zarpazo1', .25), ('ella', 'Zarpazo2', .95), ('ef', 'hab_garras', .45, .5, 1.1), ('ef', 'hab_garras', 1.15, .5, 1.2)])
G3 = [(0, 4.2), (1.55, 4.9), (-1.55, 4.7)]
def hechizo(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25):
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6, 'erizo': .95}[bi]; bl = [(x, z, h) for x, z in G]
    def f(t):
        w = t - t0; La = actor(q).largo(c); p = sigue(q, [('Guardia', 0), (c, t0), ('Guardia', t0 + La, 0)], t)[0]; S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl); d = S[2]; pe = d['pega']; mu = len(pe) > 3
        if c == 'Nada': pe = [.2 + math.hypot(x, z)/9 for x, z in G]
        mo = [bicho(bi, x, z, ([t0 + y for y in (pe[i::3] if c in ('Nada',) else pe)] if mu else [t0 + pe[min(i, len(pe) - 1)]] if pe else []), t) for i, (x, z) in enumerate(G)]
        if c == 'Fragmentos_de_hielo' or not mu: pass
        u = suave(t/T); e_ = .90; mi = ca[5] if c in ('Salto_atras', 'Ojo_del_halcon', 'Trampa_de_espinas') else (0, ca[5][1], max(2.75, ca[5][2])); cc = cam(mz(ca[0], ca[1], u), ca[2], mz(ca[3], ca[4], u)*e_, mi, 30); gol = [w - y for y in pe if 0 <= w - y < .35]; sa = (1.0 if d.get('fuerte') else .45)*math.exp(-min(gol)/.10) if gol else 0
        R = dict(quien=[dict(q=q, p=p)], mobs=mo, hechizos=[S] if w >= 0 else [], cam=cc, centro=(0, 1, 2.2), radio=5.2)
        if sa > .03: R['sacude'] = (sa, t)
        co = d.get('corre')
        if co: R['quien'][0]['x'] = (0, 0, co[2]*suave((w - co[0])/(co[1] - co[0])))
        if d.get('amarra'):                                                                                             # enredado: no sale volando, forcejea en su lugar
            a0, a1 = d['amarra']; x, z = G[0]; k = suave((w - a0)/.12); R['mobs'][0] = dict(m=bi, L=[('Aturdido' if a0 < w < a1 else 'Idle', t, 1)], x=(x + .03*math.sin(23*t)*(a0 < w < a1), 0, z), giro=math.degrees(math.atan2(-x, -z)))
        if c == 'Trampa_de_espinas':                                                                                    # el ratón camina hasta la trampa
            z = mz(5.0, 1.6, min(1, max(0, w/1.5))); b_ = mob(bi); an = 'Caminar' if 'Caminar' in b_.an else 'Idle'; R['mobs'][0] = dict(m=bi, L=[(an, t, 1)] if w < 1.5 else [('Aturdido', t, 1)], x=(0, 0, z), giro=180)
        if d.get('cura'): R['mobs'] = []; q2 = 'el' if q == 'ella' else 'ella'; tc = t0 + d['cura']; R['quien'].append(dict(q=q2, p=sigue(q2, [('Herido', 0), ('Orgullo' if False else 'Victoria', tc + .5), ('Idle', tc + 2.5, 0)], t)[0], x=(0, 0, G[0][1]), giro=180, brillo=1 + .5*math.exp(-max(0, t - tc)/.15)*(t > tc)))
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0)] + [('ef', n, t0 + a, v, k) for n, a, v, k in ef])
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; FL = 'impacto_flecha'
P1_, P2_, P3_ = 'Puntería · ', 'Lluvia · ', 'Naturaleza · '
hechizo('el', 'Tiro_rapido', 'Tiro rápido', P1_ + 'una flecha veloz', 1.7, FU, [(FL, .42, .8, 1.1)], (58, 52, 10, 8.0, 7.6, (0, 1.0, 2.2)))
hechizo('el', 'Flecha_perforante', 'Flecha perforante', P1_ + 'atraviesa a todos los de la fila', 2.0, FU, [(FL, .45, .7, 1.1), (FL, .55, .7, 1.2), ('hab_viento', .20, .5, 1.3)], (64, 54, 10, 9.2, 8.8, (0, 1.0, 2.6)), [(0, 3.6), (.1, 5.0), (-.1, 6.4)])
hechizo('el', 'Disparo_cargado', 'Disparo cargado', P1_ + 'mientras más carga, más pega', 3.2, RA, [('hab_cargar', .2, .5, 1.0), ('hab_viento', 1.50, .7, 1.0), (FL, 1.75, 1.0, .8)], (62, 48, 9, 9.6, 9.6, (0, 1.2, 2.4)), [(0, 4.6)])
hechizo('ella', 'Flecha_explosiva', 'Flecha explosiva', P1_ + 'estalla al llegar', 2.7, HI, [('hab_fuego', .20, .4, 1.3), ('hab_fuego', .54, 1.0, .75)], (-60, -50, 11, 9.0, 8.6, (0, 1.05, 2.2)))
hechizo('ella', 'Ojo_del_halcon', 'Ojo del halcón', P1_ + 'ocho segundos de flechas doradas', 2.8, FU, [('hab_luz', .24, .9, .9), ('hab_mejora', .30, .6, 1.0)], (-34, -16, 6, 9.6, 9.0, (-1.0, 1.72, -.45)), [(1.6, 5.2), (-1.7, 5.0)])
hechizo('ella', 'Flecha_multiple', 'Flecha múltiple', P2_ + 'cinco flechas en abanico', 2.0, HI, [(FL, .52, .7, 1.1), (FL, .56, .7, 1.2), (FL, .60, .7, 1.0)], (-56, -44, 14, 9.0, 8.6, (0, 1.0, 2.35)))
hechizo('ella', 'Disparo_de_retirada', 'Disparo de retirada', P2_ + 'tres flechas que frenan', 2.0, FU, [(FL, .42, .7, 1.0), ('hab_tierra', .12, .4, 1.4)], (-60, -50, 11, 8.6, 8.2, (0, 1.0, 2.0)), [(0, 3.4), (1.3, 3.6), (-1.3, 3.5)])
hechizo('el', 'Salto_atras', 'Salto atrás', P2_ + 'salta cuatro bloques y tira en el aire', 2.0, FU, [('hab_viento', .05, .7, 1.2), (FL, .72, .8, 1.0)], (66, 58, 10, 10.4, 10.4, (0, 1.15, .2)), [(0, 3.0), (1.3, 3.6)])
hechizo('el', 'Tormenta_de_flechas', 'Tormenta de flechas', P2_ + 'cinco oleadas sobre el grupo', 3.0, RA, [(FL, .62 + .3*i, .8, .95 + .05*i) for i in range(5)] + [('hab_viento', .6, .4, .8)], (60, 46, 11, 10.8, 10.8, (0, 1.7, 2.5)))
hechizo('ella', 'Lluvia_de_flechas', 'Lluvia de flechas', P2_ + 'cinco segundos sin parar', 5.4, FU, [('hab_viento', .22, .7, .9)] + [(FL, 1.10 + .5*i, .75, .9 + .07*(i % 4)) for i in range(9)], (-60, -36, 12, 11.4, 12.0, (0, 1.7, 2.6)))
hechizo('el', 'Flecha_de_enredadera', 'Flecha de enredadera', P3_ + 'lo deja amarrado dos segundos', 3.2, RA, [('hab_naturaleza', .22, .6, 1.1), ('hab_naturaleza', .53, 1.0, .85)], (56, 46, 10, 8.4, 7.8, (0, 1.1, 2.7)), [(0, 4.0)])
hechizo('el', 'Trampa_de_espinas', 'Trampa de espinas', P3_ + 'se esconde y se abre al pisarla', 3.8, FU, [('hab_trampa', .20, .7, 1.0), ('hab_trampa', 1.50, .9, .8), ('hab_naturaleza', 1.52, .9, .9)], (52, 40, 15, 7.6, 7.2, (0, .9, 1.7)), [(0, 5.0)])
hechizo('ella', 'Flecha_de_savia', 'Flecha de savia', P3_ + 'cura a un compañero', 3.4, FU, [('hab_naturaleza', .20, .4, 1.3), ('hab_curar', .72, 1.0, 1.0)], (-64, -52, 9, 8.8, 8.4, (0, 1.25, 2.2)), [(0, 4.2)])
hechizo('ella', 'Enjambre', 'Enjambre', P3_ + 'escarabajos dorados que pican', 4.4, HI, [('hab_invocar', .15, .7, 1.1), ('hab_viento', .4, .3, 1.5)] + [('hab_veneno', .95 + 1.0*i, .5, 1.3) for i in range(4)], (-56, -36, 11, 9.4, 9.4, (0, 1.2, 2.6)))
hechizo('el', 'Halcon_companero', 'Halcón compañero', P3_ + 'cae en picada y se queda peleando', 4.6, RA, [('hab_invocar', .3, .5, 1.2), ('hab_viento', .8, .8, 1.2)] + [('hab_garras', 1.28 + i, .9, 1.1) for i in range(4)], (58, 34, 8, 9.8, 9.8, (0, 1.7, 2.6)), [(0, 4.2)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.1, g=(14, -8), ia=0., ib=0.):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.80, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.80, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, 1.16, 0), 27), centro=(0, 1, 0), radio=2.6)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.6, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa')
pareja('siente3', 'Tristeza', 'Orgullo', 2.9, 'Tristeza', 'Orgullo', dist=6.3, ia=.6)
def f(t): return dict(quien=[P_('el', [('Pluma', 0, .2)], t, (-.80, 0, 0), 10), P_('ella', [('Escarabajo', 0, .0)], t, (.80, 0, 0), -10)], cam=cam(mz(-12, 12, suave(t/3.7)), 5, 5.3, (0, 1.24, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('a_solas', 3.7, f, lambda t: ('dos', 'Juega con una pluma', 'Se le posa un escarabajo'), [('el', 'Pluma', -.2), ('ella', 'Escarabajo', 0.)])
def f(t): return dict(quien=[P_('el', [('Afina', 0, .1)], t, (-.80, 0, 0), 14), P_('ella', [('Afina', 0, .0)], t, (.80, 0, 0), -10)] if False else [P_('el', [('Afina', 0, .1)], t, (0, 0, 0), 14)], cam=cam(mz(-58, -30, suave(t/3.9)), 5, 4.5, (0, 1.10, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('afina', 3.9, f, lambda t: ('pie', 'Afina el arco', 'Lo que hace si lo dejas solo'), [('el', 'Afina', -.1)])
def f(t): return dict(quien=[P_('el', [('Sentado', 0, .4)], t, (-.72, 0, 0), 12), P_('ella', [('Dormido', 0), ('Despierta', 2.2)], t, (.72, 0, 0), -12, '')], cam=cam(mz(16, -8, suave(t/3.2)), 8, 4.6, (0, .72, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('estatua', 3.2, f, lambda t: ('dos', 'Se sienta como estatua', 'Duerme hecha un pan'), [('ella', 'Despierta', 2.2)])
def f(t):
    L = [('Guardia', 0), ('Impacto_fuerte', .35), ('Aturdido', 1.05), ('Cae', 2.6), ('Caido', 3.62), ('Levanta', 4.0), ('Victoria', 5.1)]; G = lambda a: [('Guardia', a, 1)]
    c = t + .60 if t < 1.15 else t - 1.65 if t >= 1.65 and t < 3.4 else None; k = 1 if c is None else min(1, max(0, (t - .95)/.20)) if t < 1.15 else min(1, max(0, 1 - (t - 1.65)/.2)) if t < 1.85 else min(1, max(0, (t - 3.15)/.25)); hi = [dict(m='hiena_punk', L=G(t) if k >= 1 else [('Candadazo', c, 1 - k), ('Guardia', t, k)], x=(0, 0, 2.05), giro=180)] if t < 5.0 else []
    sa = max([math.exp(-(t - x)/.10) for x in (.35, 2.6) if t >= x], default=0); R = dict(quien=[P_('el', L, t, (0, 0, 0), 0)], mobs=hi, cam=cam(mz(52, 30, suave(t/7)), mz(9, 16, ps(t, 2.4, 3.2)) - 9*ps(t, 4.6, 5.4), 6.2, (0, mz(1.05, .75, ps(t, 2.4, 3.2)) + .35*ps(t, 4.6, 5.4), mz(.8, .3, ps(t, 4.4, 5.2))), 28), centro=(0, 1, 1), radio=3.2)
    if sa > .03: R['sacude'] = (.8*sa, t)
    return R
escena('golpes', 6.9, f, lambda t: ('pie', 'Golpeado' if t < 1.05 else 'Aturdido' if t < 2.6 else 'Cae' if t < 4.0 else 'Se levanta' if t < 5.1 else 'Victoria', 'Todo lo que le pasa se le nota'), [('el', 'Aturdido', 1.05), ('el', 'Cae', 2.6), ('el', 'Levanta', 4.0), ('el', 'Victoria', 5.1), ('ef', 'impacto_contundente', .35, .9, .9), ('ef', 'impacto_contundente', 2.6, .9, .8)])

# ------------------------------------------------------------------------------ el porte
def coon(q):
    k = 'mc' + q
    if k not in _A: n = 'gato_maine_coon' + ('' if q == 'el' else '_hembra'); _A[k] = Mob(RAIZ + f'arte3d/vivos/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo', 'casco', 'armadura', 'pantalones', 'zapatos', 'arma', 'var_mordida', 'var_cicatriz')), tono=1.0); _A['m', k] = _A[k]
    return k
def f(t):
    g = 6; return dict(quien=[P_('ella', [('Idle', 0, 1.)], t, (-.66, 0, 0), g), P_('el', [('Idle', 0, .2)], t, (.68, 0, 0), g)], mobs=[dict(m='raton_ladron', L=[('Idle', t, 1)], x=(-1.95, 0, .1), giro=g + 10), dict(m=coon('ella'), L=[('Idle', t, 1)], x=(2.15, 0, 0), giro=g, esc=1.134), dict(m=coon('el'), L=[('Idle', t + .7, 1)], x=(3.75, 0, 0), giro=g, esc=1.22)], cam=cam(mz(10, -6, suave(t/4.6)), 5, 9.2, (.92, 1.12, 0), 27), centro=(.9, 1, 0), radio=4.2)
escena('porte', 4.8, f, lambda t: ('pie', 'Al lado de los Maine Coon', 'Porte propuesto: él 1,95 bloques y ella 1,85'))
def f(t):
    return dict(quien=[P_('el', [('Orgullo', 0, .2), ('Idle', 2.7, 0)], t, (-.80, 0, 0), 10, 'legendario'), P_('ella', [('Orgullo', 0, 0.), ('Idle', 2.9, 0)], t, (.80, 0, 0), -10, 'legendario')], cam=cam(mz(12, -10, suave(t/4)), mz(6, 3, suave(t/4)), mz(6.4, 5.4, suave(t/4)), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('cierre', 4.0, f, lambda t: ('titulo', 'Mau egipcio', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

DURA = [int(round(e[1]*FPS)) for e in ESC]
def carga():
    for q in ('el', 'ella'): actor(q); [actor(q).color(r) for r in ('normal', 'epico', 'legendario')]
    plaza(); hech(); [mob(n) for n in ('raton_ladron', 'sapo_ninja', 'hiena_punk')]; coon('el'); coon('ella')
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
