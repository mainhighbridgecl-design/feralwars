"""pelicula.py: la película del Angora clérigo. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos), como en siames_pelicula/pelicula.py.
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
escena('apertura', 5.8, f, lambda t: ('titulo', 'El Angora', 'El clérigo, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Bastón'); TV = [.7, 1.45, 2.2, 2.95, 3.7]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4] - .42), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.80, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.80, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.8)), 6, mz(6.0, 6.6, suave(t/5.8)), (0, 1.0, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('se_viste', 6.0, f, lambda t: ('pie', 'Sin armadura' if t < TV[0] else 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'El mismo angora, sin nada puesto'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.85), ('ella', 'Victoria', 3.85)])
def f(t): u = suave(t/4.6); return dict(quien=[P_('el', [('Idle', 0, 1.), ('Orgullo', .9)], t, (-1.05, 0, 0), 0), P_('ella', [('Idle', 0, 2.4), ('Orgullo', 1.2)], t, (1.05, 0, 0), 0)], cam=cam(mz(150, 206, u), 7, mz(6.6, 8.0, u), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=3.0)
escena('espalda', 4.6, f, lambda t: ('pie', 'Su capa son sus alas', 'Las abre al saltar, al celebrar y con sus milagros') if t > 1.1 else None, [('el', 'Orgullo', .9), ('ella', 'Orgullo', 1.2)])
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.80, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.80, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.6, 6.0, t/6.8), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=.99, ella=.94), dict(el=3.03, ella=2.88)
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
    TT = (('Ataque1', .35), ('Ataque2', 1.25), ('Ataque3', 2.15)); L = [('Guardia', 0)] + list(TT) + [('Guardia', 2.95, 0)]; p, c, w = sigue('el', L, t); H = []; pe = []; bl = [(0, 4.2, 1.5)]
    for c_, t0 in TT:
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2]['pega']]
        if 0 <= t - t0 < 1.5: H.append(s)
    u = [t - x for x in pe if 0 <= t - x < .3]; R = dict(quien=[dict(q='el', p=p)], mobs=[bicho('hiena_punk', 0, 4.2, pe, t, False)], hechizos=H, cam=cam(mz(64, 48, t/3.9), 9, 8.2, (0, 1.05, 2.0), 29), centro=(0, 1, 2), radio=4.0)
    if u: R['sacude'] = (.25*math.exp(-min(u)/.09), t)
    return R
escena('basico', 3.9, f, lambda t: ('pie', 'Ataque básico', 'Una estrella de vidrio con cola de plumas'), [('el', 'Ataque1', .35), ('el', 'Ataque2', 1.25), ('el', 'Ataque3', 2.15)])
G3 = [(0, 4.2), (1.5, 4.9), (-1.4, 5.1)]; G1 = [(0, 5.0)]; GR = [(0, 2.0), (1.8, .4), (-1.8, .6), (.9, -1.8)]
FUERTES = ('Martillo_de_luz', 'Estrella_fugaz', 'Juicio', 'Luz_cegadora')
def habil(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25, amigo=None, herido='Herido', sana='Victoria', atacan=()):
    """amigo: (quién, x, z) el que recibe el milagro. atacan: los segundos en que los monstruos le pegan (a la burbuja)."""
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6}.get(bi, 1.0); bl = [(x, z, h) for x, z in G] or [(0, 3.0, 1.0)]; al = [(amigo[1], amigo[2], 1.9)] if amigo else [(0, 0, 1.9)]
    def f(t):
        w = t - t0; La = actor(q).largo(c); S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl, al); d = S[2]; pe = list(d.get('pega', ())); u = suave(t/T); quien = [dict(q=q, p=sigue(q, [('Guardia', 0), (c, t0), ('Guardia', t0 + La, 0)], t)[0])]
        if amigo:
            cu = [t - t0 - x for x in d.get('cura', ()) if t - t0 >= x]; tc = t0 + min(d.get('cura', [.6])); quien.append(P_(amigo[0], [(herido, 0)] + ([('Levanta', tc + .45), ('Victoria', tc + 1.45)] if herido == 'Caido' else [(sana, tc + .12)]), t, (amigo[1], 0, amigo[2]), math.degrees(math.atan2(-amigo[1], -amigo[2])) + 28, 'superior', 1 + (.35*math.exp(-min(cu)/.15) if cu else 0)))
        mo = []
        for i, (x, z) in enumerate(G):
            L = pe if c == 'Chispas_santas' and 0 else [pe[min(i, len(pe) - 1)]] if pe else []; L = [L[0]] if L else []
            if c == 'Rayo_sagrado' and i: L = []
            b = bicho(bi, x, z, [t0 + y for y in L], t, c in FUERTES, None, empuja={'Rayo_sagrado': .4, 'Luz_cegadora': .5, 'Juicio': .35}.get(c, .22))
            at = [y for y in atacan if y - .35 <= t < y + .45]
            if at: n = 'Candadazo' if 'Candadazo' in mob(bi).an else 'Ataque1' if 'Ataque1' in mob(bi).an else 'Impacto'; b['L'] = [(n, t - at[0] + .35, 1)]
            mo.append(b)
        gol = [w - y for y in pe if 0 <= w - y < .35]; sa = (1.0 if d.get('fuerte') else .35)*math.exp(-min(gol)/.10) if gol else 0; R = dict(quien=quien, mobs=mo, hechizos=[S] if w >= 0 else [], cam=cam(mz(ca[0], ca[1], u), ca[2], mz(ca[3], ca[4], u)*.87, ca[5], 30), centro=(0, 1, ca[5][2]), radio=ca[6] if len(ca) > 6 else 3.4)
        if sa > .03: R['sacude'] = (sa, t)
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0)] + [('an', n, t0 + a, v) for n, a, v in ef] + ([(amigo[0], 'Victoria', t0 + (1.0 if herido != 'Caido' else 2.2))] if amigo and herido != 'Caido' else []))
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; S1_, S2_, S3_ = 'Sanación · ', 'Protección · ', 'Luz sagrada · '
habil('el', 'Luz_curativa', 'Luz curativa', S1_ + 'le regala una lamparita encendida', 3.0, FU, [('junta', .20, .8), ('cura', .93, 1)], (-64, -46, 8, 8.4, 7.8, (0, 1.15, 1.4), 3.8), [], amigo=('ella', 0, 3.0))
habil('ella', 'Circulo_de_luz', 'Círculo de luz', S1_ + 'seis tulipanes, uno por cada segundo que cura', 3.2, FU, [('circulo', .20, 1), ('late', 1.32, .7), ('late', 2.32, .7)], (-28, 10, 24, 10.6, 10.0, (0, .8, .2), 5.0), [], amigo=('el', 1.6, 1.0))
habil('ella', 'Bendicion', 'Bendición', S1_ + 'un puñado de plumas al aire', 3.2, FU, [('bendicion', .20, 1), ('late', 1.5, .6)], (30, 6, 20, 12.4, 11.6, (0, 1.2, .2), 6.0), [], amigo=('el', -1.8, 1.2))
habil('el', 'Oracion', 'Oración', S1_ + 'reza bajito y baja una columna de luz', 3.9, FU, [('reza', .10, .9), ('oracion', 1.50, 1)], (62, 44, 7, 9.4, 9.0, (0, 1.6, 1.4), 4.4), [], amigo=('ella', 0, 3.0))
habil('ella', 'Renacer', 'Renacer', S1_ + 'unas alas lo abrazan y lo levantan', 3.9, FU, [('renacer', .20, 1)], (-58, -38, 11, 8.6, 8.2, (0, 1.1, 1.3), 4.2), [], amigo=('el', 0, 2.7), herido='Caido')
habil('el', 'Escudo_de_luz', 'Escudo de luz', S2_ + 'una burbuja de vidrios de colores', 2.8, FU, [('escudo', .20, 1)], (-34, -14, 9, 7.4, 7.0, (0, 1.05, .3), 3.4), [(1.5, 1.6), (-1.5, 1.4)], atacan=(1.35, 2.05))
habil('ella', 'Purificar', 'Purificar', S2_ + 'gotas que se llevan lo malo', 2.6, FU, [('purifica', .20, 1)], (-66, -50, 9, 8.2, 7.8, (0, 1.05, 1.4), 3.8), [], amigo=('el', 0, 2.9), herido='Aturdido')
habil('el', 'Luz_cegadora', 'Luz cegadora', S2_ + 'un destello que los deja viendo estrellas', 2.2, FU, [('flash', .20, 1)], (40, 24, 16, 9.8, 9.2, (0, .95, .2), 4.8), GR)
habil('ella', 'Barrera_sagrada', 'Barrera sagrada', S2_ + 'un vitral entero que gira a su alrededor', 3.0, RA, [('barrera', .20, 1)], (-28, -4, 8, 8.4, 7.8, (0, 1.15, .3), 3.8), [(1.7, 1.5)], atacan=(1.6, 2.4))
habil('el', 'Santuario', 'Santuario', S2_ + 'doce plumas gigantes se cierran como un tulipán', 4.0, FU, [('santuario', .20, 1)], (36, 8, 13, 14.6, 13.4, (0, 1.7, .2), 6.5), [], amigo=('ella', 1.7, 1.0))
habil('el', 'Rayo_sagrado', 'Rayo sagrado', S3_ + 'derecho hasta el fondo', 1.8, RA, [('rayo', .20, 1)], (64, 48, 8, 9.8, 9.2, (0, 1.05, 2.6), 5.0), G1)
habil('ella', 'Martillo_de_luz', 'Martillo de luz', S3_ + 'suena como una campana', 2.6, FU, [('martillo', .20, 1)], (-54, -36, 13, 10.2, 9.6, (0, 1.4, 1.8), 5.0), [(0, 2.4), (1.5, 3.2), (-1.5, 3.0)])
habil('el', 'Chispas_santas', 'Chispas santas', S3_ + 'saltan de uno en uno, cada vez más agudo', 2.0, HI, [('chispa', .42, .9), ('chispa', .62, .9), ('chispa', .82, .9)], (58, 40, 12, 10.6, 10.0, (0, 1.0, 2.6), 5.2), [(0, 3.6), (2.0, 4.6), (-1.6, 5.4)])
habil('ella', 'Estrella_fugaz', 'Estrella fugaz', S3_ + 'pide un deseo y cae', 3.0, FU, [('estrella', .20, 1), ('estalla', 1.0, 1)], (-52, -34, 10, 14.4, 13.6, (0, 2.0, 3.4), 6.6), [(0, 5.4), (1.4, 6.0), (-1.3, 6.2)])
habil('el', 'Juicio', 'Juicio', S3_ + 'el cielo entero cae ahí', 3.4, RA, [('juicio', .20, 1)], (48, 28, 10, 14.8, 13.8, (0, 2.1, 2.8), 6.6), [(0, 4.6), (1.9, 5.2), (-1.8, 5.4)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.0, g=(14, -8), ia=0., ib=0., my=1.12):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.82, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.82, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, my, 0), 27), centro=(0, 1, 0), radio=2.6)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.6, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa')
pareja('siente3', 'Orgullo', 'Tristeza', 2.9, 'Orgullo', 'Tristeza', dist=6.4, ib=.6)
pareja('a_solas', 'Polilla', 'Vueltas', 5.0, 'La polilla de su lámpara', 'Da vueltas hasta marearse', dist=6.4, g=(-10, 12))
pareja('peina', 'Se_peina', 'Se_peina', 3.6, 'Se peina la cola', 'Se peina la cola', dist=5.4, g=(12, -10), ia=.4, ib=1.1, my=1.0)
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
escena('cierre', 4.2, f, lambda t: ('titulo', 'El Angora clérigo', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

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
