"""pelicula.py: la película del Bobtail japonés. Cada escena es (nombre, cuánto dura, plano(t), rótulo(t), sonidos).
  python3 pelicula.py muestra salida.jpg [n] [escena,...] [ancho]   una tira con n cuadros de cada escena
  python3 pelicula.py filma carpeta [proc] [escena,...]             todos los cuadros (salta los que ya están)
  python3 monta.py carpeta salida.mp4                               junta cuadros, rótulos y sonido"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from estudio import *
from rodaje import _A
import estudio
cuadro = estudio.cuadro
FPS = 24; RAIZ = '/home/user/gatos-vs-perros/'
mz = lambda a, b, u: a + (b - a)*u
ps = lambda t, a, b: suave((t - a)/(b - a))
def cam(giro, alt, dist, mira, fov=28): return dict(giro=giro, alt=alt, dist=dist, mira=tuple(mira), fov=fov)
def P_(q, L, t, x=(0, 0, 0), giro=0, ropa='superior', brillo=1.0): return dict(q=q, p=sigue(q, L, t)[0], x=x, giro=giro, ropa=ropa, brillo=brillo)
ESC = []
def escena(n, T, f, rot=None, son=()): ESC.append((n, T, f, rot or (lambda t: None), list(son)))

# ------------------------------------------------------------------------------ quién es
def f(t):
    u = suave(t/6.0); return dict(quien=[P_('el', [('Idle', 0, .4), ('Saludo', 1.2), ('Idle', 3.1, 0)], t, (-.80, 0, 0), 9), P_('ella', [('Idle', 0, 2.0), ('Saludo', 2.0), ('Idle', 3.9, 0)], t, (.80, 0, 0), -9)], cam=cam(mz(-26, 14, u), mz(2, 7, u), mz(5.6, 6.8, u), (0, mz(1.22, .98, u), 0), 27), centro=(0, 1, 0), radio=2.6)
escena('apertura', 5.8, f, lambda t: ('titulo', 'Bobtail japonés', 'El samurái, macho y hembra') if .5 < t < 5.6 else None, [('el', 'Saludo', 1.2), ('ella', 'Saludo', 2.0)])

# ------------------------------------------------------------------------------ sin nada puesto
def f(t):
    if t < 5.0: g = mz(28, -20, suave(t/5)); a = [('Libre', 0, .2), ('Se_lame', .5), ('Libre', 4.1, 0)]; b = [('Libre', 0, 1.), ('Se_estira', 1.0), ('Libre', 4.2, 0)]; c = cam(g, 7, mz(5.4, 4.8, suave(t/5)), (0, .96, 0), 27)
    else: w = t - 5.0; g = mz(150, 212, suave(w/4.4)); a = [('Baile', 0)]; b = [('Baile', 0, 1.0)]; t = w; c = cam(g, 9, 5.4, (0, .94, 0), 27)
    k = .74 if c['alt'] == 7 else .95; return dict(quien=[P_('el', a, t, (-k, 0, 0), 6, ''), P_('ella', b, t, (k, 0, 0), -6, '')], cam=c, centro=(0, 1, 0), radio=2.6)
escena('sin_nada', 9.0, f, lambda t: ('pie', 'Sin armadura', 'Manchas doradas él, tres colores ella, y rabito de pompón'), [('el', 'Se_lame', .5), ('ella', 'Se_estira', 1.0), ('el', 'Baile', 5.0), ('ella', 'Baile', 5.0)])
import bobtail_vivo as MV
TOQ = [(dict(), dict(), 'nada', 'liso', 'oreja', 'jopo'), (dict(piel=2, tinta=4, ojo=1), dict(tinta=9, ojo=5), 'cicatriz', 'patillas', 'nada', 'liso'), (dict(tinta=6, ojo=3), dict(piel=8, tinta=3, ojo=6), 'nada', 'jopo', 'cicatriz', 'patillas'), (dict(piel=6, tinta=1, ojo=8), dict(piel=5, tinta=6, ojo=9), 'oreja', 'liso', 'nada', 'jopo'), (dict(piel=1, dibujo=2, tinta=3, ojo=4), dict(piel=1, dibujo=4, ojo=3), 'las_dos', 'los_dos', 'las_dos', 'patillas')]
def f(t):
    i = min(4, int(t/.95)); d = t - .95*i; a, b, m1, k1, m2, k2 = TOQ[i]; br = 1 + (.7*math.exp(-d/.10) if i else 0); Q = [P_('el', [('Libre', 0, .4)], t, (-.62, 0, 0), 12, '', br), P_('ella', [('Libre', 0, 2.)], t, (.62, 0, 0), -12, '', br)]
    for q, tn, ma, me in ((Q[0], a, m1, k1), (Q[1], b, m2, k2)): q['tono'] = {**tn, 'formas': MV.formas(ma, me)}
    return dict(quien=Q, cam=cam(mz(-16, 16, t/4.8), 5, 4.2, (0, 1.16, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('a_gusto', 4.8, f, lambda t: ('pie', 'A gusto de cada uno', 'Pelo, manchas, ojos, nariz, oreja, cicatriz y mechones'), [('ef', 'hab_luz', .95*i, .35, 1 + .06*i) for i in (1, 2, 3, 4)])

# ------------------------------------------------------------------------------ se viste
ORDEN = ('zapatos', 'pantalones', 'armadura', 'casco', 'arma'); NOM = dict(zapatos='Zapatos', pantalones='Pantalones', armadura='Armadura', casco='Casco', arma='Katana'); TV = [.6, 1.35, 2.1, 2.85, 3.6]
def f(t):
    n = sum(t >= x for x in TV); on = list(ORDEN[:n]); d = min([t - x for x in TV if t >= x], default=9); br = 1 + .9*math.exp(-d/.10); L = [('Libre', 0), ('Idle', TV[4])] if n < 5 else [('Libre', 0), ('Victoria', TV[4] + .15)]
    return dict(quien=[P_('el', L, t, (-.80, 0, 0), 8, on if n < 5 else 'superior', br), P_('ella', L, t, (.80, 0, 0), -8, on if n < 5 else 'superior', br)], cam=cam(mz(20, -14, suave(t/5.6)), 6, mz(6.0, 6.6, suave(t/5.6)), (0, 1.0, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('se_viste', 5.8, f, lambda t: ('pie', 'Con armadura', ' + '.join(NOM[o] for o in ORDEN[:sum(t >= x for x in TV)]) or 'Cada pieza aparece al equiparla'), [('ef', 'hab_mejora', x, .5, 1 + .06*i) for i, x in enumerate(TV)] + [('el', 'Victoria', 3.75), ('ella', 'Victoria', 3.75)])
RR = (('normal', 'Normal'), ('superior', 'Superior'), ('epico', 'Épico'), ('legendario', 'Legendario'))
def f(t):
    i = min(3, int(t/1.7)); d = t - 1.7*i; br = 1 + (.8*math.exp(-d/.10) if i else 0); return dict(quien=[P_('el', [('Idle', 0, .3)], t, (-.80, 0, 0), 8, RR[i][0], br), P_('ella', [('Idle', 0, 1.8)], t, (.80, 0, 0), -8, RR[i][0], br)], cam=cam(mz(-24, 22, suave(t/6.8)), 6, mz(6.4, 5.8, t/6.8), (0, 1.06, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('rarezas', 6.8, f, lambda t: ('pie', RR[min(3, int(t/1.7))][1], 'Sus colores según la rareza del equipo'), [('ef', 'hab_luz', 1.7*i, .4, .9 + .1*i) for i in (1, 2, 3)])

# ------------------------------------------------------------------------------ andar
VC, VR = dict(el=1.07, ella=1.01), dict(el=3.22, ella=3.04)
def f(t):
    if t < 2.4: z = lambda q: -1.6 + VC[q]*t; L = [('Caminar', 0)]; Q = [P_('el', L, t, (-1.05, 0, z('el'))), P_('ella', L, t, (1.05, 0, z('ella')))]; m = -1.6 + 1.0*t; return dict(quien=Q, cam=cam(24, 7, 6.2, (0, 1.0, m), 27), centro=(0, 1, m), radio=2.6)
    w = t - 2.4
    if w < 2.5: z = lambda q: -4.6 + VR[q]*w; m = -4.6 + 3.05*w; return dict(quien=[P_('el', [('Correr', 0)], w, (-1.05, 0, z('el'))), P_('ella', [('Correr', 0)], w, (1.05, 0, z('ella')))], cam=cam(180 + mz(14, -16, w/2.5), 17, 6.0, (0, 1.05, m + .3), 30), centro=(0, 1, m), radio=2.8)
    w -= 2.5; z = lambda q: -2.2 + VR[q]*min(w, 1.25) + 0*w; T0 = .62; TA = .72; y = max(0, 4.6*(w - T0 + .04) - .5*12.4*(w - T0 + .04)**2) if w > T0 - .04 else 0; L = [('Correr', 0), ('Salto', T0 - .10), ('Aire', T0 + .22), ('Aterriza', T0 - .04 + TA), ('Idle', T0 + TA + .36)]; zz = lambda q: -2.2 + VR[q]*min(w, T0 + TA) + .12*min(1, max(0, (w - T0 - TA)/.2)); m = -2.2 + 3.0*min(w, T0 + TA)*1.0
    return dict(quien=[P_('el', L, w, (-1.05, y, zz('el'))), P_('ella', L, w, (1.05, y, zz('ella')))], cam=cam(62, 8, 6.7, (0, 1.05 + .55*y, m), 28), centro=(0, 1, m), radio=2.8)
escena('andar', 7.0, f, lambda t: ('pie', 'Caminar' if t < 2.4 else 'Correr' if t < 4.9 else 'Saltar', 'Las patas pisan sin resbalar'), [('pasos', c, a, b) for c, a, b in ((.44, 0, 2.4), (.28, 2.4, 4.9), (.28, 4.9, 5.5))] + [('ef', 'hab_viento', 5.42, .35, 1.2), ('el', 'Salto', 5.42)])

# ------------------------------------------------------------------------------ pelear
def bicho(n, x, z, pe, t, fuerte=True, emp=None, ciego=None, gira=None):
    """Mira al gato, y desde el primer golpe que le llega lo acusa. emp: para dónde lo empujan. ciego: (desde, hasta), queda mareado."""
    b = mob(n); g = math.degrees(math.atan2(-x, -z)) if gira is None else gira; ya = [p for p in pe if t >= p]; q = 'Guardia' if 'Guardia' in b.an else 'Idle'
    if not ya: return dict(m=n, L=[(q, t + x, 1)], x=(x, 0, z), giro=g)
    w = t - ya[-1]; c = 'Impacto_fuerte' if (fuerte and len(ya) == 1) else 'Impacto'; T = b.largo(c); mar = 'Aturdido' if ciego is None or t < ciego[1] else q; k = min(1, max(0, (w - T)/.18)); L = [(c, min(w, T), 1 - k), (mar, max(0, w - T), k)] if w > T else [(c, w, 1)]; d = .30*suave((t - ya[0])/.25) if fuerte else .10*suave((t - ya[0])/.2); r = math.hypot(x, z) or 1; e = emp or (x/r, z/r); return dict(m=n, L=L, x=(x + e[0]*d, 0, z + e[1]*d), giro=g, brillo=1 + 1.4*math.exp(-w/.05))
def f(t):
    TT = (('Ataque1', .35), ('Ataque2', 1.25), ('Ataque3', 2.15)); L = [('Guardia', 0)] + list(TT) + [('Guardia', 2.95, 0)]; p, c, w = sigue('el', L, t); H = []; pe = []; bl = [(0, 1.7, 1.5)]
    for c_, t0 in TT:
        s = lanza('el', c_, max(0, t - t0), (0, 0, 0), 0, bl); pe += [t0 + x for x in s[2]['pega']]
        if 0 <= t - t0 < 1.4: H.append(s)
    u = [t - x for x in pe if 0 <= t - x < .3]; R = dict(quien=[dict(q='el', p=p)], mobs=[bicho('hiena_punk', 0, 1.75, pe, t, False)], hechizos=H, cam=cam(mz(66, 44, t/3.9), 9, 5.9, (0, 1.05, .85), 29), centro=(0, 1, 1), radio=3.0)
    if u: R['sacude'] = (.4*math.exp(-min(u)/.09), t)
    return R
IMP = 'impacto_contundente'
escena('basico', 3.9, f, lambda t: ('pie', 'Ataque básico', 'Tres cortes con la katana; el cuarto golpe seguido es el corte limpio'), [('el', 'Ataque1', .35), ('el', 'Ataque2', 1.25), ('el', 'Ataque3', 2.15)] + [('ef', 'hab_garras', .35 + .9*i + h, .45, 1.2 + .1*j) for i in range(3) for j, h in enumerate((.30,))])
def f(t):
    L = [('Guardia_libre', 0), ('Zarpazo1', .25), ('Zarpazo2', 1.05), ('Guardia_libre', 1.85, 0)]; return dict(quien=[P_('ella', L, t, (0, 0, 0), 0, '')], mobs=[bicho('raton_ladron', 0, 1.05, [.25 + .32, 1.05 + .32], t, False)], cam=cam(58, 9, 4.8, (0, .85, .5), 28), centro=(0, .8, .5), radio=2.4)
escena('zarpazos', 2.4, f, lambda t: ('pie', 'Sin katana', 'Pega con las garras'), [('ella', 'Zarpazo1', .25), ('ella', 'Zarpazo2', 1.05)] + [('ef', 'hab_garras', x, .5, 1.1 + .05*i) for i, x in enumerate((.54, 1.34))])
G3 = [(0, 1.75), (1.35, 2.15), (-1.35, 2.05)]; G1 = [(0, 1.75)]; G5 = [(0, 2.3), (2.1, .7), (-2.1, .8), (1.3, -1.9), (-1.4, -1.8)]
SOLO = ('Corte_en_cruz', 'Contragolpe', 'Filo_de_viento')
def habil(q, c, nombre, dice, T, bi, ef, ca, G=G3, t0=.25):
    h = {'raton_ladron': .86, 'sapo_ninja': 1.0, 'hiena_punk': 1.6}[bi]; bl = [(x, z, h) for x, z in G]
    def f(t):
        w = t - t0; La = actor(q).largo(c); S = lanza(q, c, max(0.0, w), (0, 0, 0), 0, bl); d = S[2]; pe = d['pega']; n = len(G); u = suave(t/T); Q = dict(q=q, p=sigue(q, [('Guardia', 0), (c, t0), ('Guardia', t0 + La, 0)], t)[0]); ap = d.get('aparece'); ya = ap and w >= ap[0]; ci = d.get('ciega')
        if ya: Q['x'] = tuple(float(v) for v in ap[1]); Q['giro'] = ap[2]
        if d.get('borra'): a0, a1 = d['borra']; Q.update(velo=float(mz(-.1, 2.35, suave((w - a0)/(a1 - a0)))*1.0 if w < T - t0 - .75 else mz(2.35, -.1, suave((w - (T - t0 - .75))/.4)))) if w > a0 else None
        mo = []
        for i, (x, z) in enumerate(G):
            if c in ('Tormenta_de_cerezos', 'Mil_filos'): L = pe
            elif c == 'Guardia_de_acero': L = []
            elif c in SOLO: L = pe if i == 0 else []
            else: L = [pe[min(i, len(pe) - 1)]] if pe else []
            b = bicho(bi, x, z, [t0 + y for y in L], t, c in ('Corte_ascendente', 'Hoja_de_luna', 'Contragolpe', 'Kiai'), emp=None, ciego=(t0 + ci[0], t0 + ci[1]) if ci else None)
            if c == 'Guardia_de_acero' and i == 0: t2 = t - t0 - .62; k = min(1, max(0, t2/.12))*(1 - min(1, max(0, (t2 - 1.0)/.15))); b = dict(m=bi, L=[('Guardia', t, 1 - k), ('Candadazo', max(0, t2), k)], x=(x, 0, z), giro=180)       # le pega al aro y rebota
            mo.append(b)
        gol = [w - y for y in pe if 0 <= w - y < .35]; sa = (1.0 if d.get('fuerte') else .5)*math.exp(-min(gol)/.10) if gol else 0; R = dict(quien=[Q], mobs=mo, hechizos=[S] if w >= 0 else [], cam=cam(mz(ca[0], ca[1], u), ca[2], mz(ca[3], ca[4], u), ca[5], 30), centro=(0, 1, ca[5][2]), radio=ca[6] if len(ca) > 6 else 3.4)
        if sa > .03: R['sacude'] = (sa, t)
        return R
    escena(c, T, f, lambda t: ('pie', nombre, dice), [(q, c, t0)] + [('ef', n, t0 + a, v, k) for n, a, v, k in ef])
FU, HI, RA = 'raton_ladron', 'sapo_ninja', 'hiena_punk'; GA = 'impacto_corte'
P1_, P2_, P3_ = 'Katana · ', 'Guardia · ', 'Ki · '
habil('el', 'Tajo_del_cerezo', 'Tajo del cerezo', P1_ + 'un medio cielo rosado lleno de pétalos', 1.9, FU, [(GA, .19, .7, 1.0), ('hab_viento', .15, .5, 1.3)], (56, 40, 13, 7.4, 7.0, (0, .95, .9)))
habil('ella', 'Corte_en_cruz', 'Corte en cruz', P1_ + 'la equis queda escrita en el aire y se rompe', 2.0, RA, [(GA, .19, .7, 1.1), (GA, .44, .8, 1.2), ('hab_luz', .94, .7, 1.3)], (-60, -44, 9, 6.2, 5.6, (0, 1.10, .9)), G1)
habil('el', 'Corte_ascendente', 'Corte ascendente', P1_ + 'los levanta con una ola de pétalos', 2.0, HI, [(GA, .19, .8, .9), ('hab_viento', .16, .7, 1.1)], (60, 42, 11, 7.6, 7.2, (0, 1.15, 1.0)))
habil('ella', 'Hoja_de_luna', 'Hoja de luna', P1_ + 'atraviesa a todos en línea', 2.3, FU, [(GA, .24, .8, .9), ('hab_viento', .2, .8, .9), ('hab_luz', .22, .5, .9)], (-66, -48, 13, 9.6, 9.2, (0, .95, 2.4), 5.2), [(0, 1.9), (.25, 3.3), (-.2, 4.7)])
habil('el', 'Tormenta_de_cerezos', 'Tormenta de cerezos', P1_ + 'tres segundos de remolino… y al envainar, ¡clac!', 5.0, FU, [(GA, .19 + .375*i, .55, 1.0 + .04*i) for i in range(8)] + [('hab_viento', .1, .7, .9), ('hab_luz', 3.31, .9, 1.1), (IMP, 3.32, .7, 1.1)], (44, -8, 16, 9.0, 8.2, (0, .95, .3), 4.6), G5)
habil('el', 'Guardia_de_acero', 'Guardia de acero', P2_ + 'un aro dorado que para los golpes', 2.6, RA, [('hab_escudo', .1, .6, 1.0), (IMP, 1.2, .7, 1.4)], (62, 46, 9, 6.6, 6.0, (0, 1.10, .9)), G1)
habil('ella', 'Kiai', 'Kiai', P2_ + 'su grito enciende el sol en el suelo', 2.0, HI, [('hab_luz', .2, .7, .8), (IMP, .22, .7, .8)], (-40, -22, 17, 8.6, 8.0, (0, .95, .3), 4.4), G5[:3] + [(1.2, -1.6)])
habil('el', 'Contragolpe', 'Contragolpe', P2_ + 'desvía y atraviesa de una estocada', 1.8, RA, [(IMP, .08, .5, 1.5), (GA, .2, 1.0, .8), (IMP, .21, .8, 1.0)], (64, 48, 9, 6.4, 5.8, (0, 1.05, .9)), G1)
habil('ella', 'Postura_de_la_grulla', 'Postura de la grulla', P2_ + 'una grulla la acompaña y se va volando', 3.6, FU, [('hab_mejora', .1, .7, 1.1)], (-30, -4, 7, 6.8, 6.4, (0, 1.35, .1)), [(2.4, -2.0), (-2.3, -2.3)])
habil('el', 'Voluntad_inquebrantable', 'Voluntad inquebrantable', P2_ + 'fuego dorado que no lo deja caer', 3.4, FU, [('hab_mejora', .2, .7, .8), ('hab_fuego', .5, .6, .9)], (26, -6, 6, 6.4, 5.6, (0, 1.20, .1)), [(2.4, -2.0), (-2.3, -2.3)])
habil('el', 'Paso_fugaz', 'Paso fugaz', P3_ + 'deja atrás su silueta de oro', 1.8, FU, [('hab_viento', .0, .8, 1.4)], (78, 62, 10, 9.4, 8.8, (0, 1.0, 1.9), 4.6), [(1.2, 1.7), (-1.3, 2.4)])
habil('ella', 'Onda_de_filo', 'Onda de filo', P3_ + 'una hoja de oro que corre por el suelo', 2.3, FU, [('hab_luz', .42, .6, .9), ('hab_viento', .44, .7, 1.2), (GA, .55, .7, .9)], (-68, -52, 11, 9.6, 9.2, (0, 1.0, 2.4), 5.2), [(0, 1.9), (.25, 3.3), (-.2, 4.7)])
habil('el', 'Filo_de_viento', 'Filo de viento', P3_ + 'una media luna que gira con pétalos adentro', 1.9, HI, [('hab_viento', .17, .8, 1.4), (GA, .36, .8, 1.1)], (68, 54, 9, 8.4, 7.8, (0, 1.0, 1.8), 4.2), [(0, 3.6)])
habil('ella', 'Mil_filos', 'Mil filos', P3_ + 'las líneas cruzan todo a la vez', 2.5, FU, [(GA, .19 + .25*i, .7, 1.1 + .08*i) for i in range(5)], (-46, -30, 19, 9.0, 8.6, (0, .85, 1.2), 4.8), [(0, 1.9), (1.4, 2.5), (-1.4, 2.4), (.4, 3.4)])
habil('el', 'Duelo_de_honor', 'Duelo de honor', P3_ + 'marca a su rival y planta el estandarte', 3.3, RA, [('hab_invocar', .2, .7, .9), (IMP, .78, .8, .8)], (32, 14, 8, 8.0, 7.4, (0, 1.25, 1.2), 4.2), [(0, 2.6)])

# ------------------------------------------------------------------------------ lo que siente
def pareja(n, a, b, T, na, nb, ro='superior', dist=5.0, g=(14, -8), ia=0., ib=0., my=1.12):
    def f(t): return dict(quien=[P_('el', [(a, 0, ia)], t, (-.80, 0, 0), 10, ro), P_('ella', [(b, 0, ib)], t, (.80, 0, 0), -10, ro)], cam=cam(mz(g[0], g[1], suave(t/T)), 6, dist, (0, my, 0), 27), centro=(0, 1, 0), radio=2.6)
    escena(n, T, f, lambda t: ('dos', na, nb), [('el', a, -ia), ('ella', b, -ib)])
pareja('siente1', 'Risa', 'Carino', 2.6, 'Risa', 'Cariño', ib=.3)
pareja('siente2', 'Enojo', 'Sorpresa', 2.1, 'Enojo', 'Sorpresa')
pareja('siente3', 'Tristeza', 'Orgullo', 2.9, 'Tristeza', 'Orgullo', dist=6.0, ia=.6)
pareja('a_solas', 'Petalo', 'Te', 3.8, 'Corta un pétalo sin mirar', 'Toma té', dist=5.7, g=(-12, 12), my=1.28)
pareja('moneda', 'Pule', 'Moneda', 4.3, 'Pule su katana', 'Tira la moneda de la suerte', dist=5.7, g=(12, -10), my=1.28)
def f(t): return dict(quien=[P_('el', [('Sentado', 0, .4)], t, (-.72, 0, 0), 12), P_('ella', [('Dormido', 0), ('Despierta', 2.2)], t, (.72, 0, 0), -12, '')], cam=cam(mz(16, -8, suave(t/3.2)), 8, 4.6, (0, .72, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('sentado', 3.2, f, lambda t: ('dos', 'Medita', 'Duerme hecha un pan'), [('ella', 'Despierta', 2.2)])
def f(t):
    L = [('Guardia', 0), ('Impacto_fuerte', .35), ('Aturdido', 1.05), ('Cae', 2.6), ('Caido', 3.62), ('Levanta', 4.0), ('Victoria', 5.1)]; G = lambda a: [('Guardia', a, 1)]
    c = t + .60 if t < 1.15 else t - 1.65 if t >= 1.65 and t < 3.4 else None; k = 1 if c is None else min(1, max(0, (t - .95)/.20)) if t < 1.15 else min(1, max(0, 1 - (t - 1.65)/.2)) if t < 1.85 else min(1, max(0, (t - 3.15)/.25)); hi = [dict(m='hiena_punk', L=G(t) if k >= 1 else [('Candadazo', c, 1 - k), ('Guardia', t, k)], x=(0, 0, 2.05), giro=180)] if t < 5.0 else []
    sa = max([math.exp(-(t - x)/.10) for x in (.35, 2.6) if t >= x], default=0); R = dict(quien=[P_('el', L, t, (0, 0, 0), 0)], mobs=hi, cam=cam(mz(52, 30, suave(t/7)), mz(9, 16, ps(t, 2.4, 3.2)) - 9*ps(t, 4.6, 5.4), 6.0, (0, mz(1.05, .75, ps(t, 2.4, 3.2)) + .30*ps(t, 4.6, 5.4), mz(.8, .3, ps(t, 4.4, 5.2))), 28), centro=(0, 1, 1), radio=3.2)
    if sa > .03: R['sacude'] = (.8*sa, t)
    return R
escena('golpes', 6.9, f, lambda t: ('pie', 'Golpeado' if t < 1.05 else 'Aturdido' if t < 2.6 else 'Cae' if t < 4.0 else 'Se levanta' if t < 5.1 else 'Victoria', 'Todo lo que le pasa se le nota'), [('el', 'Aturdido', 1.05), ('el', 'Cae', 2.6), ('el', 'Levanta', 4.0), ('el', 'Victoria', 5.1), ('ef', IMP, .35, .9, .9), ('ef', IMP, 2.6, .9, .8)])

# ------------------------------------------------------------------------------ el porte
def coon(q):
    k = 'mc' + q
    if k not in _A: n = 'gato_maine_coon' + ('' if q == 'el' else '_hembra'); _A[k] = Mob(RAIZ + f'arte3d/vivos/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo', 'casco', 'armadura', 'pantalones', 'zapatos', 'arma', 'var_mordida', 'var_cicatriz')), tono=1.0); estudio.con_ojos(_A[k], RAIZ + f'arte3d/vivos/{n}'); _A['m', k] = _A[k]
    return k
def f(t):
    g = 6; return dict(quien=[P_('ella', [('Idle', 0, 1.)], t, (-.66, 0, 0), g), P_('el', [('Idle', 0, .2)], t, (.68, 0, 0), g)], mobs=[dict(m='raton_ladron', L=[('Idle', t, 1)], x=(-1.95, 0, .1), giro=g + 10), dict(m=coon('ella'), L=[('Idle', t, 1)], x=(2.15, 0, 0), giro=g, esc=1.134), dict(m=coon('el'), L=[('Idle', t + .7, 1)], x=(3.75, 0, 0), giro=g, esc=1.22)], cam=cam(mz(10, -6, suave(t/4.6)), 5, 9.2, (.92, 1.12, 0), 27), centro=(.9, 1, 0), radio=4.2)
escena('porte', 4.8, f, lambda t: ('pie', 'Al lado de los Maine Coon', 'Porte propuesto: él 1,95 bloques y ella 1,85'))
def f(t):
    return dict(quien=[P_('el', [('Orgullo', 0, .2), ('Idle', 2.7, 0)], t, (-.80, 0, 0), 10, 'legendario'), P_('ella', [('Orgullo', 0, 0.), ('Idle', 2.9, 0)], t, (.80, 0, 0), -10, 'legendario')], cam=cam(mz(12, -10, suave(t/4)), mz(6, 2, suave(t/4)), mz(6.4, 5.4, suave(t/4)), (0, 1.12, 0), 27), centro=(0, 1, 0), radio=2.6)
escena('cierre', 4.0, f, lambda t: ('titulo', 'Bobtail japonés', 'Todavía no está en el juego') if t > .6 else None, [('el', 'Orgullo', -.2), ('ella', 'Orgullo', 0)])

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
