"""Las piezas sueltas de las habilidades de la Maine Coon: arte3d/vivos/gato_maine_coon_hembra/efectos.glb (las usa juego3d/habilidades/recetas_leon.gd).

    python3 herramientas/maine_coon_hembra_efectos.py

Los mismos nombres que las de él (maine_coon_efectos.py), para que las recetas sirvan igual, con otras formas: la que ruge es la leona de su broche, sin melena, con
un collar de hojas de acero que se abre como una flor (LeonMelena0..3); la corona es su tiara de hojas y el escudo del Muro, una sola hoja enorme.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon_hembra_copias import copia, E
from maine_coon_efectos import escribir
EF = copia('maine_coon_efectos', maine_coon=E); globals().update({k: v for k, v in vars(EF).items() if not k.startswith('__') and k not in ('EF', 'E', 'escribir')})
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'gato_maine_coon_hembra', 'efectos.glb')
M0, M1, M2 = rgb('#b58ccf'), rgb('#8a5fae'), rgb('#5b3a80'); P0, P1 = rgb('#e2508f'), rgb('#a52a63')

def hoja_(m, base, d, sube, N, L, w, a, b, borde=G0):
    """Una hoja de acero con ribete y nervadura de oro, que sale de `base` hacia `d` y se levanta hacia `sube`."""
    d, N = uni(d), uni(N); S = uni(np.cross(d, N)); f = lambda t, x: base + d*L*t + sube*L*t*t*.45 + S*w*x + N*(-.10*w*x*x - .04*L*t*t); an = lambda t: math.sin(math.pi*min(1, t*.62 + .12))**.9*(1 - max(0, t - .55)/.45)**.75 if t < 1 else 0.0
    T = np.linspace(0, .985, 8)
    for s in (1, -1):
        for t0, t1 in zip(T[:-1], T[1:]):
            q = np.array([f(t0, 0) + N*.018, f(t1, 0) + N*.018, f(t1, s*an(t1)), f(t0, s*an(t0))]); n = uni(np.cross(q[1] - q[0], q[2] - q[0])); n = n if n @ N > 0 else -n
            for lado in (1, -1): p = q if np.cross(q[1] - q[0], q[2] - q[0]) @ (n*lado) > 0 else q[::-1]; m.cara(p + n*lado*.004, n*lado, mz(a, b, t0) if s > 0 else mz(a, b, min(1, t0 + .25)), 'Metal')
        m.tubo([f(t, s*an(t)) for t in T] + [f(1.0, 0)], [w*.075]*len(T) + [w*.03], borde, 'Metal', n=4, jit=0)
    m.tubo([f(t, 0) + N*.024 for t in (.04, .4, .75, .98)], [w*.06, w*.055, w*.04, w*.02], borde, 'Metal', n=4, jit=0)

def leona(m):
    """La misma talla de oro, sin melena ni barba: más angosta, con las orejas altas, los ojos rasgados con pestañas y una hoja en la frente."""
    g = EF.guedeja; EF.guedeja = lambda *a, **k: None
    try: LEON(m)
    finally: EF.guedeja = g
    for r in range(4): del m.piezas[f'LeonMelena{r}']; m.orden.remove(f'LeonMelena{r}')
    def chata(p, c):                                                                                                   # el hocico corto y la nariz chica: de felino, no de oso
        p = np.asarray(p, float).copy(); z = p[:, 2]; na = (z > .765) & (c[0] > 2.2*c[1]); p[na, 0] *= .66; p[na, 1] = p[na, 1]*.70 + .012; col = (p[:, 1] < -.29) & (z > .56); p[col, 1] = -.29 + (p[col, 1] + .29)*.42; p[:, 2] = np.where(z > .28, .28 + (z - .28)*.60, z); p[:, 0] *= .93; return p
    for n in ('Leon', 'LeonQuijada'):
        L = []
        for p, nn, c, mt in m.piezas[n]['caras']:
            if mt == 'Luz': continue                                                                                   # los ojos se los hago yo
            q = chata(p, c); r = m._normal(q); r = uni(r) if np.linalg.norm(r) > 1e-9 else nn; L.append([q, r if r @ np.asarray(nn, float) > 0 else -r, c, mt])
        m.piezas[n]['caras'] = L
    m.en('Leon')
    for sg in (1, -1):
        for L, w, col, dz in ((.66, .185, G2, 0), (.52, .120, P1, .045)): m.mechon(V(sg*.270, .330, .05 + dz), uni(V(sg*.42, 1, .02)), L, w, .055, col, mz(col, G1, .5), arriba=Z, dobla=V(sg*.06, 0, .02), quilla=.8, mat='Pelo', perfil=((0, .85), (.35, 1), (.75, .55), (1, .05)), jit_p=.02)
        e = V(sg*.178, .088, .352); d = uni(V(sg*.45, .02, 1)); S = uni(V(1, sg*.42, -sg*.45)); m.gema(e, d, .108, .040, G3*.40, 'Pelo', n=9, aplana=.50, arriba=uni(np.cross(d, S))); m.gema(e + d*.024, d, .088, .050, V(1, 1, 1), 'Luz', n=8, aplana=.46, arriba=uni(np.cross(d, S)))
        for i in range(3): m.mechon(e + V(sg*(.070 + .024*i), .045 + .004*i, -.02 - .02*i), uni(V(sg*(.7 + .3*i), .75 - .15*i, .30)), .115, .020, .014, G3*.45, G3*.35, arriba=Y, dobla=V(0, .35, 0), mat='Pelo', jit_p=0)
    hoja_(m, V(0, .235, .335), V(0, 1, -.25), V(0, 0, -.2), V(0, .35, 1), .36, .085, M0, M1); m.gema(V(0, .235, .365), uni(V(0, .35, 1)), .038, .028, V(1, 1, 1), 'Zafiro', n=8)
    az = random.Random(4)
    for r, (n, r0, L, w, z, a, b, fa, tira) in enumerate(((11, .345, .30, .100, .02, M0, M1, .5, .34), (13, .380, .62, .125, -.08, P0, P1, .5, .14), (15, .400, .84, .130, -.22, M1, M2, 0, -.02), (13, .400, 1.08, .110, -.34, G1, G2, .5, -.16))):
        m.pieza(f'LeonMelena{r}', (0, .02, z))
        for i in range(n):
            t = 2*math.pi*(i + fa)/n + math.pi/2; c, s_ = math.cos(t), math.sin(t)
            if s_ < -.90: continue
            hoja_(m, V(c*r0, .04 + s_*r0*1.02, z), V(c, s_, tira), V(0, .10, 0), Z, L*(1 + .22*max(0, s_))*az.uniform(.92, 1.08), w, a, b)

def tiara(m):
    m.pieza('Corona', (0, 0, 0)); n = 21; R = .25; m.loft([np.array([V(math.cos(t)*R*k, y, math.sin(t)*R*k) for t in np.linspace(0, 2*math.pi, n + 1)[:-1]]) for y, k in ((-.050, .93), (-.040, 1.03), (.000, 1.02), (.030, 1.04), (.034, .97), (-.050, .87))], lambda u, k, c, nn: G0 if .3 < u < .6 else G1, 'Metal', tapas=(False, False), jit=.02)
    for i in range(9): t = 2*math.pi*i/9 + math.pi/2; e = V(math.cos(t), 0, math.sin(t)); L = (.34, .24, .28)[0 if i == 0 else 1 + i % 2]; hoja_(m, e*R + V(0, .01, 0), Y + e*.22, e*.25, e, L, .062, M0 if i % 2 else G0, M1 if i % 2 else G1); m.gema(e*R*1.05, e, .026, .018, V(1, 1, 1), ('Rubi', 'Zafiro')[i % 2], n=7)

def escudo_hoja(m):
    """Una hoja de acero de cuerpo entero, con la leona del broche en el medio, de los dos lados."""
    m.pieza('Escudo', (0, 0, 0))
    for sg, z in ((1, .02), (-1, -.02)):
        N = Z*sg; f = lambda x, y: V(x, y, z + sg*(.12 - .32*x*x - .05*y*y)); C = [(0, .92), (.20, .72), (.42, .46), (.55, .12), (.54, -.20), (.40, -.52), (.18, -.78), (0, -.92)]
        for s in (1, -1):
            for i in range(7):
                (x0, y0), (x1, y1) = C[i], C[i + 1]
                for a_, b_, col in ((0, .5, A1), (.5, .92, A0 if i % 2 else M0)):
                    q = np.array([f(s*x0*a_, y0), f(s*x1*a_, y1), f(s*x1*b_, y1*.985), f(s*x0*b_, y0*.985)]); q = q[[k for k in range(4) if k == 0 or np.linalg.norm(q[k] - q[k - 1]) > 1e-6]]
                    if len(q) > 3 and np.linalg.norm(q[-1] - q[0]) < 1e-6: q = q[:-1]
                    if len(q) < 3: continue
                    n = uni(np.cross(q[1] - q[0], q[2] - q[0])); q, n = (q, n) if n @ N > 0 else (q[::-1], -n); m.cara(q, n, col, 'Metal')
            m.tubo([f(s*x, y) for x, y in C], [.030]*8, G1, 'Metal', n=5, jit=.02)
            for y, dy in ((.40, .16), (.10, .20), (-.22, .20), (-.52, .16)): w = np.interp(-y, [-c[1] for c in C], [c[0] for c in C]); m.tubo([f(0, y) + N*.01, f(s*w*.45, y + dy*.6) + N*.01, f(s*w*.84, y + dy) + N*.006], [.014, .011, .006], G0, 'Metal', n=4, jit=0)
        m.tubo([f(0, y) + N*.012 for y in (.86, .3, -.3, -.88)], [.012, .020, .020, .010], G0, 'Metal', n=5, jit=0); c = f(0, 0) + N*.03
        bola(m, c, (.135, .125, .050), lambda u, k, cc, nn: alto(G1, G0, nn[1]), 'Metal', n=12, jit=.02); bola(m, c + V(0, -.045, 0) + N*.035, (.070, .050, .040), G0, 'Metal', n=9, jit=.02)
        for s in (1, -1): bola(m, c + V(s*.100, .105, 0), (.045, .050, .030), G1, 'Metal', n=8, jit=.02); m.gema(c + V(s*.055, .025, 0) + N*.045, N, .026, .014, V(1, 1, 1), 'Zafiro', n=6, aplana=.55)

LEON = EF.leon; EF.leon, EF.corona, EF.escudo = leona, tiara, escudo_hoja
if __name__ == '__main__': os.makedirs(os.path.dirname(SAL), exist_ok=True); m = EF.construir(); escribir(m, os.path.abspath(SAL))
