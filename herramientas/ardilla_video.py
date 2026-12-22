"""Video de la Ardilla bellotera: sus 29 acciones seguidas, con cámara que acompaña la actuación, rótulos y sonido.

Uso: python3 herramientas/ardilla_video.py prueba <escena> 0.5,1.2 [salida.jpg]    cuadros sueltos
     python3 herramientas/ardilla_video.py rodar <escena> [<escena>...]             graba escenas (un .mp4 cada una)
     python3 herramientas/ardilla_video.py junta salida.mp4                         une todo y le pone el sonido
"""
import math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
from vista import slerp

from prismas import *
from actor import ks, suave
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('ARDILLA', os.path.join(RAIZ, 'arte3d/pruebas/ardilla/Ardilla_bellotera.glb')); OUT = os.environ.get('SALIDA', '/tmp/ardilla_video'); W, H, FPS = 1280, 720, 30; MUNECO = os.path.join(OUT, 'muneco.glb'); TAU = 2*math.pi


# ------------------------------------------------------------------------------ el muñeco de práctica: un saco disfrazado de Ratón ladrón
def hacer_muneco(ruta):
    m = Modelo('Muneco', 5); m.material('Pelo', (.5, .5, .5), rug=.85); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    s0, s1, pa, pj, pal, gr, gr2, ros, neg, oro = (rgb(c) for c in ('#d9b479', '#a97f49', '#f2cf63', '#c99a35', '#8a5a33', '#a9abc6', '#7f82a3', '#f08c9a', '#221d3a', '#ffc629')); rojo, bl = rgb('#d8392f'), rgb('#fbf3e2')
    m.pieza('Suelo', (0, 0, 0)); [m.caja(V(0, .020, 0), uni(V(math.cos(a), 0, math.sin(a))), Y, uni(V(-math.sin(a), 0, math.cos(a))), (.150, .018, .022), pal, b=.3) for a in (.5, .5 + math.pi/2)]
    m.pieza('Palo', (0, .02, 0), 'Suelo'); m.tubo([V(0, .0, 0), V(.006, .30, 0), V(0, .66, 0)], [.022, .020, .020], [pal, s1], n=6, jit=.08); m.tubo([V(-.260, .500, 0), V(0, .492, 0), V(.260, .505, 0)], [.015, .017, .015], pal, n=6, jit=.08)
    m.loft([ovalo((0, y, 0), X, Z, r, r*.86, n=11, p=2.2) for y, r in ((.235, .060), (.262, .118), (.330, .148), (.420, .146), (.500, .120), (.548, .066))], lambda u, k, c, n: mz(s0, s1, .5*(k % 3 == 0) + .25*(n[1] < 0)), jit=.07)
    for r, col, z in ((.092, rojo, .1290), (.066, bl, .1330), (.040, rojo, .1370), (.016, bl, .1410)): m.gema(V(0, .385, z), Z, r, .004, col, 'Pelo', n=12, h2=.02)          # el blanco
    for s in (1, -1):
        for i in range(6): a = TAU*i/6; m.mechon(V(s*.250, .503, 0), uni(V(s, .4*math.sin(a) - .1, .4*math.cos(a))), .085, .010, .008, pa, pj, arriba=Y)
        m.tubo([V(s*.246, .503, 0) + V(0, .020*math.cos(a), .020*math.sin(a)) for a in np.linspace(0, TAU, 8)], [.006]*8, rojo, n=4)
    for i in range(9): a = TAU*i/9; m.mechon(V(.05*math.sin(a), .245, .05*math.cos(a)), uni(V(.5*math.sin(a), -1, .5*math.cos(a))), .085, .012, .008, pa, pj, arriba=V(math.sin(a), .3, math.cos(a)))
    c = V(0, .690, 0); m.pieza('Cara', (0, .555, 0), 'Palo'); m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.92, n=12, p=2.1) for y, r in ((-.140, .040), (-.110, .105), (-.030, .160), (.060, .150), (.120, .095), (.140, .030))], lambda u, k, q, n: mz(gr, gr2, .5*(k % 4 == 0)), jit=.05)
    m.tubo([V(.050*math.sin(a), .556, .050*math.cos(a)) for a in np.linspace(0, TAU, 11)], [.012]*11, rojo, n=5)
    for s in (1, -1):
        for r, col, z in ((.088, gr2, 0), (.060, ros, .010)): m.gema(c + V(s*.140, .140, z), uni(V(s*.15, 0, 1)), r, .010, col, 'Pelo', n=11, h2=.010)
        m.gema(c + V(s*.058, .022, .142), uni(V(s*.3, 0, 1)), .030, .010, oro, 'Pelo', n=8, h2=.01); m.gema(c + V(s*.055, .020, .153), uni(V(s*.3, 0, 1)), .012, .006, neg, 'Pelo', n=6)
        for i in (-1, 1): m.mechon(c + V(s*.040, -.042, .150), uni(V(s, .15*i, .1)), .130, .0045, .0045, pa, pj)
    m.loft([ovalo(c + V(0, y, 0), X, Z, r, r*.92, n=12, p=2.1) for y, r in ((-.012, .1655), (.058, .1575))], neg, tapas=(False, False), jit=.04); m.mechon(c + V(0, .02, -.140), uni(V(.4, -.3, -1)), .16, .030, .010, neg, neg); m.gema(c + V(0, -.040, .158), Z, .024, .018, ros, 'Pelo', n=8)
    m.tubo([c + V(x, -.078 - .012*math.cos(x*40), .132 - abs(x)*.30) for x in (-.055, -.02, .02, .055)], [.0035]*4, neg, n=4); m.hornear_luz(dist=.3, minimo=.45, gama=.85, tinte=(1, .92, .86)); m.escribir(ruta)

APLASTA = lambda t: (float(ks(t, (.572, 0), (.600, 76), (.640, 86, 'd'), (1.0, 81), (1.09, 58), (1.22, -26, 'd'), (1.36, 13), (1.50, -5), (1.65, 1))), 0.0)
def bamboleo(t, golpes, f=2.6, ap=3.2):
    """Cuánto se inclina el muñeco: [(segundo, fuerza hacia atrás, hacia el lado)]."""
    if callable(golpes): return golpes(t)
    x = z = 0.0
    for a, fx, fz in golpes:
        if t >= a: q = math.exp(-ap*(t - a))*math.sin(TAU*f*(t - a)); x += fx*q; z += fz*q
    return x, z


# ------------------------------------------------------------------------------ guion
def C(t, giro, alt, dist, x, y, z, f='s'): return (t, np.array([giro, alt, dist, x, y, z], float), f)
E = lambda texto, clip, dur, *cam, **k: dict(texto=texto, clip=clip, dur=dur, cam=cam, **k)
def muneco(z, golpes, x=0.0, desde=0.0): return dict(p=(x, z), golpes=golpes, desde=desde)
R0, R1 = 1.36, .135
ESCENAS = [
    E('Quieta', 'Idle_loop', 4.8, C(0, 34, 7, 3.15, 0, .58, 0), C(4.8, -20, 4, 2.95, 0, .60, 0), titulo=True),
    E('Vigila su tesoro', 'Vigila', 3.7, C(0, -20, 4, 2.95, 0, .60, 0), C(1.9, -14, 3, 3.0, 0, .64, 0), C(2.7, -12, 2, 2.15, .01, .66, .05), C(3.7, -16, 3, 2.9, 0, .62, 0)),
    E('Roe una... y la otra mira', 'Roe', 4.4, C(0, -16, 3, 2.9, 0, .62, 0), C(.8, -20, 3, 3.2, 0, .74, -.03), C(1.9, -20, 2, 2.6, 0, .74, 0), C(2.4, -22, 2, 2.35, 0, .72, 0), C(4.4, -18, 3, 3.0, 0, .62, 0)),
    E('Le hace cariño', 'Carino', 3.6, C(0, -18, 3, 3.0, 0, .62, 0), C(1.2, -10, 2, 2.15, .02, .64, .03), C(2.4, -16, 2, 2.05, .03, .65, .03), C(3.6, -26, 4, 3.0, 0, .58, .03)),
    E('Esconde su tesoro', 'Esconde', 6.9, C(0, -26, 4, 3.0, 0, .58, .03), C(.9, -44, 7, 3.0, 0, .44, .12), C(3.5, -46, 8, 2.6, 0, .36, .16), C(4.2, -32, 3, 2.9, .02, .56, .08), C(5.1, -26, 2, 2.35, .02, .62, .06), C(5.6, -34, 4, 2.7, 0, .50, .08), C(6.9, -14, 2, 2.6, 0, .62, 0)),
    E('Una mariquita en la nariz', 'Mariquita', 5.0, C(0, -14, 2, 2.6, 0, .62, 0), C(.6, -10, 3, 2.9, 0, .78, 0), C(1.6, -8, 2, 1.75, 0, .70, .04), C(3.0, -4, 1, 1.45, 0, .69, .06), C(3.10, -8, 2, 2.7, 0, .60, .10, 'd'), C(3.9, -10, 3, 2.7, 0, .72, .05), C(5.0, -16, 3, 3.0, 0, .62, 0)),
    E('Busca en su despensa', 'Despensa', 4.1, C(0, -16, 3, 3.0, 0, .62, 0), C(.6, -34, 5, 2.8, -.05, .62, -.05), C(1.7, -34, 4, 2.7, -.05, .62, -.03), C(2.3, -18, 1, 3.2, 0, .80, 0), C(2.9, -16, 2, 2.4, 0, .66, .03), C(4.1, -12, 2, 2.8, 0, .62, 0)),
    E('Se ríe de ti', 'Rie', 2.7, C(0, -12, 2, 2.8, 0, .62, 0), C(.7, -8, 1, 2.3, 0, .66, .03), C(2.7, -6, 2, 2.6, 0, .60, .02)),
    E('Duerme tapada con la cola', 'Duerme_loop', 4.0, C(0, -34, 11, 3.2, .12, .50, 0), C(4.0, -6, 8, 2.9, .12, .50, .03), corte=True),
    E('Camina a saltitos', 'Caminar_loop', 2.52, C(0, -66, 5, 3.3, 0, .60, -.10), C(2.52, -36, 5, 3.2, 0, .60, -.06), vel=.95, corte=True),
    E('Corre con ella en la boca', 'Correr_loop', 2.76, C(0, -82, 7, 3.9, 0, .44, -.22), C(2.76, -42, 7, 3.5, 0, .44, -.12), vel=2.28, corte=True),
    E('Retrocede apuntando', 'Retrocede_loop', 1.6, C(0, 40, 4, 2.9, 0, .62, .05), C(1.6, 26, 3, 2.8, 0, .64, .05), vel=-.25, corte=True),
    E('¡Te vio!', 'Te_vio', 1.9, C(0, -14, 2, 3.0, 0, .62, 0), C(.12, -14, 1, 4.0, 0, .92, 0, 'd'), C(1.12, -12, 1, 3.8, 0, .90, 0), C(1.45, -8, 1, 2.3, 0, .64, .06), C(1.9, -6, 1, 2.2, 0, .64, .06), corte=True),
    E('Bellotazo', 'Bellotazo', 1.65, C(0, -52, 7, 3.9, 0, .50, .36), C(.40, -55, 8, 4.35, 0, .64, .42), C(.56, -56, 8, 4.35, 0, .62, .42), C(.66, -58, 8, 3.8, 0, .46, .50, 'd'), C(1.65, -48, 7, 3.8, 0, .48, .34), muneco=muneco(1.06, APLASTA), tiembla=(.60, .030), corte=True),
    E('Resorterazo', 'Resorterazo', 1.85, C(0, 58, 5, 3.0, 0, .58, .10), C(.60, 48, 3, 2.5, 0, .60, .18), C(.93, 46, 3, 2.4, 0, .60, .20), C(1.12, 62, 5, 4.9, 0, .56, 1.36, 'd'), C(1.85, 58, 5, 4.7, 0, .56, 1.32), muneco=muneco(2.44, [(1.185, 50, 0)]), corte=True),
    E('Ráfaga de cachetes', 'Rafaga', 3.2, C(0, -14, 2, 2.9, 0, .66, 0), C(.95, -8, 1, 2.35, 0, .68, .03), C(1.30, -8, 1, 2.1, 0, .68, .03), C(1.52, -58, 5, 4.7, 0, .58, 1.26, 'd'), C(2.25, -62, 5, 4.6, 0, .58, 1.28), C(2.62, -26, 2, 2.6, 0, .62, .05), C(3.2, -20, 2, 2.6, 0, .62, 0), muneco=muneco(2.49, [(R0 + R1*i + .25, 14, 6*(-1)**i) for i in range(6)]), corte=True),
    E('Coletazo', 'Coletazo', 1.45, C(0, -16, 12, 4.3, 0, .42, 0), C(1.45, 4, 14, 4.3, 0, .42, 0), munecos=[muneco(.62, [(.565, 8, 62)], .98), muneco(-.30, [(.465, 8, 62)], -1.08)], tiembla=[(.47, .012), (.57, .012)], corte=True),
    E('Rueda como bellota', 'Rueda', 2.0, C(0, -66, 7, 3.3, 0, .50, 0), C(1.2, -52, 6, 3.2, 0, .50, 0), C(2.0, -22, 3, 2.9, 0, .62, 0), vel=lambda t: 3.0*suave((t - .16)/.2)*(1 - suave((t - 1.05)/.25)), corte=True),
    E('Paraguas de cola', 'Escudo', 2.9, C(0, 20, 4, 3.3, 0, .62, 0), C(1.4, 24, 4, 3.3, 0, .64, .04), C(1.9, 30, 2, 2.3, .02, .56, .08), C(2.9, 14, 3, 2.9, 0, .62, 0), tiembla=[(.62, .008), (.98, .008), (1.34, .010)], corte=True),
    E('Lluvia de bellotas', 'Lluvia', 3.3, C(0, 0, 6, 3.6, 0, .66, 0), C(.9, -8, 8, 5.2, 0, 1.0, 0), C(1.5, -12, 11, 4.7, 0, .72, .05), C(2.1, -14, 6, 3.4, 0, .74, .03), C(3.3, -16, 3, 2.7, 0, .64, 0), corte=True),
    E('Se esconde... casi', 'Se_esconde', 3.0, C(0, -34, 5, 3.2, 0, .54, .10), C(.9, -36, 7, 3.4, 0, .46, .18), C(2.0, -26, 4, 3.0, 0, .46, .22), C(3.0, -20, 3, 2.8, 0, .46, .22), corte=True),
    E('...y sale', 'Sale', 1.65, C(0, -20, 3, 2.8, 0, .46, .22), C(.30, -22, 4, 3.0, 0, .50, .2), C(.55, -26, 3, 3.9, 0, .72, .05, 'd'), C(1.65, -30, 3, 3.0, 0, .60, 0), pegado=True),
    E('Voltereta', 'Voltereta', 1.2, C(0, -52, 4, 3.6, 0, .70, 0), C(1.2, -40, 4, 3.5, 0, .64, 0), corte=True),
    E('Le pegan', 'Golpe', .95, C(0, 14, 3, 2.7, 0, .60, 0), C(.95, 8, 2, 2.6, 0, .60, 0), tiembla=(0, .014), corte=True),
    E('Le pegan fuerte', 'Golpe_fuerte', 2.75, C(0, -30, 5, 3.4, 0, .52, 0), C(.5, -26, 6, 3.0, .05, .40, -.18), C(1.2, -18, 4, 2.2, .0, .44, -.22), C(1.9, -16, 3, 2.2, 0, .46, -.20), C(2.75, -12, 3, 2.8, 0, .58, 0), tiembla=(0, .022), corte=True),
    E('Ve estrellitas', 'Aturdida_loop', 2.4, C(0, -16, 4, 2.9, 0, .66, 0), C(2.4, 12, 3, 2.7, 0, .68, 0), corte=True),
    E('Baila cuando gana', 'Baila', 4.2, C(0, -14, 3, 3.2, 0, .62, 0), C(1.6, 8, 3, 3.0, 0, .62, 0), C(2.3, 4, 4, 3.4, 0, .64, 0), C(3.2, -8, 3, 2.9, 0, .62, 0), C(3.6, -6, 1, 2.6, 0, .68, 0), C(4.2, -6, 1, 2.5, 0, .68, 0), corte=True),
    E('Muere y desparrama todo', 'Muerte', 3.6, C(0, -34, 6, 3.7, 0, .56, 0), C(1.0, -40, 9, 4.1, 0, .46, -.05), C(1.8, -52, 17, 3.7, 0, .24, -.10), C(2.3, -54, 15, 3.0, -.02, .26, -.16), C(3.6, -48, 11, 2.35, -.02, .34, -.22), tiembla=[(0, .022), (1.16, .024)], corte=True),
    E('Bandera blanca', 'Derrotada_loop', 3.4, C(0, -48, 11, 2.35, -.02, .34, -.22), C(3.4, -26, 9, 2.15, -.03, .36, -.22), pegado=True, apaga=.8),
]


class Rodaje:
    MEZCLA = .14
    def __init__(s, i):
        os.makedirs(OUT, exist_ok=True); s.i, s.e, s.a = i, ESCENAS[i], Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.v = 0.0
        if not os.path.exists(MUNECO): hacer_muneco(MUNECO)
        s.m = Escena(MUNECO); s.ix = {n['name']: k for k, n in enumerate(s.m.nodos)}
        p = letra(27, 600); t = f'{i + 1:02d}'; d = ImageDraw.Draw(Image.new('L', (4, 4))); w1, w2 = d.textlength(t, font=letra(24, 800)), d.textlength(s.e['texto'], font=p); w, h = int(w1 + w2 + 62), 48; k = 4; s.R = Image.new('RGBA', (w, h), (22, 25, 38, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=222); s.R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.R); d.text((22, h/2), t, font=letra(24, 800), fill=(*ORO, 255), anchor='lm'); d.text((22 + w1 + 14, h/2), s.e['texto'], font=p, fill=(247, 245, 252, 255), anchor='lm'); s.R = np.array(s.R)
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), 'Nv 3', font=f, fill=(*ORO, 255)); d.text((2 + d.textlength('Nv 3', font=f) + 26, 4), 'ARDILLA BELLOTERA', font=f, fill=(*CLARO, 255)); s.T = np.array(T)

    def _loc(s, e, t): d = s.a.duracion(e['clip']); return s.a.locales(e['clip'], t % d if e['clip'].endswith('_loop') else min(d, max(0, t)))
    def pose(s, t):
        L = s._loc(s.e, t); f = t/s.MEZCLA
        if s.i and not s.e.get('corte') and not s.e.get('pegado') and f < 1: a = ESCENAS[s.i - 1]; A = s._loc(a, a['dur'] + t); f = suave(f); L = {k: [A[k][0]*(1 - f) + L[k][0]*f, slerp(A[k][1], L[k][1], f), A[k][2]*(1 - f) + L[k][2]*f] for k in L}
        return s.a.componer(L)

    def cam(s, t):
        K = s.e['cam']; v = ks(t, *K); g = v[0]; q = s.e.get('tiembla', []); q = [q] if isinstance(q, tuple) else q; dy = dx = 0.0
        for a, am in q:
            if t >= a: u = (t - a); dy += am*math.exp(-9*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-9*u)*math.sin(u*57)
        return dict(giro=math.radians(g), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5])), g

    def avance(s, t):
        v = s.e.get('vel', 0)
        return sum(v(q/240)/240 for q in range(int(t*240))) if callable(v) else v*t

    def cuadro(s, t):
        e = s.e; T = [s.st.sobre_piso(s.st.triangulos(s.a, s.pose(t), **LUZ_JUEGO))]; av = s.avance(t)
        for q in ([e['muneco']] if 'muneco' in e else e.get('munecos', [])):
            L = s.m.locales(None, 0); bx, bz = bamboleo(t, q['golpes']); x, z = q['p']; ang = math.atan2(-x, -z); L[s.ix['Palo']][1] = cuat(giro(-min(86, bx), 0, bz)); L[s.ix['Cara']][1] = cuat(giro(-.5*bamboleo(t - .05, q['golpes'])[0], 0, .5*bamboleo(t - .05, q['golpes'])[1])); M = np.eye(4); M[:3, :3] = ry(ang); M[:3, 3] = (x, 0, z - 0*av); T.append(s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO))
        c, g = s.cam(t); f = c['foco']; U = s.st.dibujar(T, camara(**c), fov=26, amb=taller(g, 40, 44, True), corre=(0, av), centro=(f[0], .5, f[2]), radio=2.4 if c['distancia'] < 4.4 else 3.0, vineta=.26, glow=1.0)
        if e.get('titulo'): s._pega(U, s.T, 32, 26, 1 - suave((t - 4.0)/.5))
        s._pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else suave((t + .05)/.16))*(1 - suave((t - e['dur'] + .12)/.12)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U

    @staticmethod
    def _pega(U, R, x, y, a):
        if a <= .004: return
        h, w = R.shape[:2]; q = U[y:y + h, x:x + w].astype(np.float32); k = R[..., 3:].astype(np.float32)/255*a; U[y:y + h, x:x + w] = (q*(1 - k) + R[..., :3]*k + .5).astype(np.uint8)


def cuadros(i): return int(round(ESCENAS[i]['dur']*FPS))
def rodar(i):
    r = Rodaje(i); fin, tmp = f'{OUT}/escena_{i:02d}.mp4', f'{OUT}/escena_{i:02d}.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(cuadros(i)): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, fin); print('escena', i, ESCENAS[i]['texto'], cuadros(i), 'cuadros', flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prueba':
        r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; c = min(3, len(ims)); o = Image.new('RGB', (W*c, H*math.ceil(len(ims)/c)))
        for k, q in enumerate(ims): o.paste(q, ((k % c)*W, (k//c)*H))
        o.save(a[3] if len(a) > 3 else f'{OUT}/prueba_{a[1]}.jpg', quality=88)
    elif a[0] == 'mirar':          # tres cuadros chicos de cada escena
        L = [int(i) for i in a[2:]] or range(len(ESCENAS)); w, h = 400, 225; o = Image.new('RGB', (w*6, h*math.ceil(len(L)/2)))
        for j, i in enumerate(L):
            r = Rodaje(i)
            for k, u in enumerate((.12, .5, .84)): o.paste(Image.fromarray(r.cuadro(u*r.e['dur'])).resize((w, h), Image.LANCZOS), (((j % 2)*3 + k)*w, (j//2)*h))
        o.save(a[1], quality=88)
    elif a[0] == 'rodar': [rodar(int(i)) for i in (a[1:] or range(len(ESCENAS)))]
    elif a[0] == 'junta':
        import ardilla_sonido as S; S.junta(a[1])
