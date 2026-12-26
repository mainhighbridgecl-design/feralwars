"""El tigre de rayas dibujado a pincel: trazos con cerdas que se secan al final, puestos sobre un domo para poder girarlo."""
import math, random, sys
import numpy as np, cairocffi as cairo, cv2
from scipy.interpolate import PchipInterpolator as Pc
def perfil(nombre):
    P = dict(raya=((0, .10), (.08, .62), (.28, 1.0), (.60, .78), (.86, .38), (1, .04)), cuna=((0, .06), (.18, .78), (.5, 1.0), (.82, .72), (1, .05)), linea=((0, .55), (.2, .9), (.6, 1), (.9, .7), (1, .25)), fina=((0, 1), (.5, .7), (1, .06)), gota=((0, .02), (.55, .75), (.85, 1), (1, .45)), garra=((0, 1), (.5, .80), (1, .02)))[nombre]; f = Pc(*zip(*P)); return lambda u: np.clip(f(np.clip(u, 0, 1)), 0, None)
def linea(P, n=60):
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.linspace(0, L[-1], n); return np.stack([Pc(L, P[:, i])(t) for i in range(2)], 1) if len(P) > 2 else np.stack([np.interp(t, L, P[:, i]) for i in range(2)], 1)
class Pincel:
    def __init__(s, lado, escala, centro, proyecta=None, semilla=3, solido=False):
        s.solido = solido
        s.n = lado; s.e, s.c = escala, np.asarray(centro, float); s.pr = proyecta or (lambda P: np.asarray(P, float)); s.sup = cairo.ImageSurface(cairo.FORMAT_A8, lado, lado); s.x = cairo.Context(s.sup); s.az = random.Random(semilla)
    def _p(s, P): Q = s.pr(P); return np.stack([s.c[0] + Q[:, 0]*s.e, s.c[1] - Q[:, 1]*s.e], 1)
    def trazo(s, P, w, pf='raya', seco=.35, op=1.0, cerdas=None, temblor=.03):
        """seco: desde qué parte del final empieza a abrirse el pincel."""
        C = linea(P); n = len(C); u = np.linspace(0, 1, n); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); f = perfil(pf)(u)*w; x = s.x; x.set_line_cap(cairo.LINE_CAP_ROUND); x.set_line_join(cairo.LINE_JOIN_ROUND)
        k = 1 - seco; m = max(3, int(n*k)); az = s.az; rug = np.array([az.gauss(0, 1) for _ in range(n)]); rug = np.convolve(rug, np.ones(5)/5, 'same')*temblor
        A = s._p(C[:m] + N[:m]*(f[:m]*(1 + rug[:m]))[:, None]*.5); rug2 = np.convolve(np.array([az.gauss(0, 1) for _ in range(n)]), np.ones(5)/5, 'same')*temblor; B = s._p(C[:m] - N[:m]*(f[:m]*(1 + rug2[:m]))[:, None]*.5); x.set_source_rgba(1, 1, 1, op); x.move_to(*A[0]); [x.line_to(*p) for p in A[1:]]; [x.line_to(*p) for p in B[::-1]]; x.close_path(); x.fill()
        nc = cerdas or max(5, int(w*s.e/7)); 
        for i in range(nc):
            v = (i + .5)/nc*2 - 1; a = max(0, m - 6); fin = int(n*(k + seco*(1 - .55*abs(v)**1.5)*az.uniform(.45, 1.05))); fin = min(n, max(a + 2, fin)); G = s._p(C[a:fin] + N[a:fin]*(f[a:fin]*.5*v)[:, None]); g = w*s.e/nc*az.uniform(.75, 1.5); x.set_line_width(g); q_ = az.uniform(.65, 1); x.set_source_rgba(1, 1, 1, op*(1 if s.solido else q_)); j0 = 0
            while j0 < len(G) - 1:          # la cerda se levanta y vuelve a apoyar
                j1 = min(len(G) - 1, j0 + az.randint(5, 16)); x.move_to(*G[j0]); [x.line_to(*p) for p in G[j0 + 1:j1 + 1]]; x.stroke(); j0 = j1 + (az.randint(1, 3) if j1 > (m - a) + 3 else 0)
    def mancha(s, P, op=1.0, borra=False):
        Q = s._p(np.asarray(P, float)); x = s.x; x.set_operator(cairo.OPERATOR_DEST_OUT if borra else cairo.OPERATOR_OVER); x.set_source_rgba(1, 1, 1, op); x.move_to(*Q[0]); [x.line_to(*p) for p in Q[1:]]; x.close_path(); x.fill(); x.set_operator(cairo.OPERATOR_OVER)
    def punto(s, p, r, op=1.0): q = s._p(np.array([p], float))[0]; s.x.set_source_rgba(1, 1, 1, op); s.x.arc(q[0], q[1], r*s.e, 0, 2*math.pi); s.x.fill()
    def imagen(s): s.sup.flush(); st = s.sup.get_stride(); return np.frombuffer(s.sup.get_data(), np.uint8).reshape(s.n, st)[:, :s.n].copy()
def domo(giro=0.0, alza=0.0, persp=.30):
    """La cara no es plana: hocico salido y mejillas que se van hacia atrás."""
    g, a = math.radians(giro), math.radians(alza)
    def f(P):
        P = np.asarray(P, float); x, y = P[:, 0], P[:, 1]; z = .55 - .62*(x/1.05)**2 - .22*(np.maximum(0, y - .35))**2 + .34*np.exp(-((x/.34)**2 + ((y + .34)/.30)**2)) + .12*np.exp(-((x/.16)**2 + ((y - .05)/.35)**2)); X = x*math.cos(g) + z*math.sin(g); Z = -x*math.sin(g) + z*math.cos(g); Y_ = y*math.cos(a) - Z*math.sin(a); Z = y*math.sin(a) + Z*math.cos(a); k = 1/(1 - persp*Z*.5); return np.stack([X*k, Y_*k], 1)
    return f
def cara_de_rayas(lado=3000, giro=0.0, alza=0.0, escala=None, centro=None, semilla=3, frente=True):
    """Devuelve (rayas, ojos): dos máscaras de lado x lado. Abierta de boca, rugiendo."""
    e = escala or lado*.300; c = centro or (lado*.5, lado*.47); pr = domo(giro, alza); b = Pincel(lado, e, c, pr, semilla); o = Pincel(lado, e, c, pr, semilla + 1)
    par = lambda P, w, pf='raya', **k: [b.trazo([(s*x, y) for x, y in P], w*(1 if s > 0 else .97), pf, **k) for s in (1, -1)]
    # frente: la última raya, la que a él le falta
    if frente:
        b.trazo([(0, .98), (.012, .82), (0, .66), (0, .40)], .125, 'cuna', seco=.12); par([(.085, .52), (.155, .66), (.30, .755), (.47, .75)], .082); par([(.075, .73), (.14, .86), (.27, .945), (.42, .95)], .074); par([(.055, .93), (.10, 1.03), (.19, 1.10)], .056)
    # cejas y ojos
    par([(.120, .175), (.25, .315), (.44, .395), (.66, .365)], .105); par([(.155, .330), (.30, .470), (.48, .545), (.68, .530)], .074)
    par([(.115, .020), (.19, .105), (.32, .195), (.47, .225), (.63, .185)], .062, 'linea', seco=.10); par([(.115, .020), (.22, .000), (.36, .030), (.50, .100), (.63, .185)], .034, 'linea', seco=.08); par([(.63, .185), (.74, .20), (.86, .26)], .050, 'fina'); par([(.130, .035), (.105, -.06), (.125, -.17)], .042, 'raya')
    for s in (1, -1):
        F = [(s*x, y) for x, y in ((.145, .030), (.205, .088), (.32, .160), (.46, .190), (.585, .172), (.49, .108), (.36, .050), (.23, .020))]; C = linea(F + F[:1], 60); o.mancha(C, .32); q = (s*.350, .110); o.punto(q, .082, 1.0); o.mancha([(q[0] + .018*math.cos(t), q[1] + .062*math.sin(t)) for t in np.linspace(0, 2*math.pi, 24)], 1, True)
    # lomo de la nariz, arrugas del gruñido y la nariz
    par([(.055, .24), (.075, .10), (.095, -.02)], .030, 'cuna'); par([(.030, .030), (.080, .046), (.120, .030)], .030, 'cuna', seco=.1); par([(.032, -.045), (.095, -.022), (.150, -.050)], .034, 'cuna', seco=.1); par([(.040, -.120), (.115, -.090), (.190, -.125)], .034, 'cuna', seco=.1)
    b.mancha(linea([(-.150, -.195), (-.07, -.178), (0, -.186), (.07, -.178), (.150, -.195), (.142, -.250), (.075, -.300), (.0, -.345), (-.075, -.300), (-.142, -.250), (-.150, -.195)], 70)); [b.mancha([(s*.085 + .040*math.cos(t)*(1 + .3*math.sin(t)), -.248 + .016*math.sin(t) + s*.010*math.cos(t)*0) for t in np.linspace(0, 2*math.pi, 20)], 1, True) for s in (1, -1)]
    # labio de arriba, comisura y quijada
    b.trazo([(0, -.335), (0, -.420)], .030, 'linea', seco=.05); par([(0, -.415), (.090, -.470), (.215, -.462), (.335, -.400), (.430, -.385), (.505, -.455), (.520, -.590), (.470, -.720)], .048, 'linea', seco=.10); par([(.470, -.740), (.410, -.880), (.270, -.985), (.110, -1.020), (0, -1.022)], .052, 'cuna', seco=.12)
    # colmillos: es lo que más se lee
    for s in (1, -1):
        for F in ([(.165, -.468), (.215, -.462), (.268, -.440), (.252, -.560), (.214, -.700), (.176, -.580)], [(.165, -.985), (.235, -.985), (.248, -.900), (.220, -.770), (.180, -.880)]): o.mancha(linea([(s*x, y) for x, y in F + F[:1]], 40), .95)
        for x, y0, y1, w in ((.040, -.452, -.505, .022), (.090, -.470, -.520, .020), (.135, -.475, -.518, .018), (.330, -.420, -.500, .022), (.385, -.405, -.470, .020), (.050, -.990, -.935, .020), (.100, -.988, -.930, .020)): o.mancha([(s*(x - w), y0), (s*(x + w), y0), (s*x, y1)], .9)
    par([(.0, -.855), (.075, -.835), (.135, -.880), (.150, -.950)], .026, 'fina'); b.trazo([(0, -.82), (0, -.95)], .016, 'fina')
    # mejillas: cuatro rayas gordas que entran desde afuera
    for P, w in (([(1.02, .330), (.90, .285), (.76, .245)], .080), ([(1.10, .130), (.94, .060), (.76, .035), (.60, .015)], .105), ([(1.12, -.110), (.96, -.150), (.78, -.140), (.62, -.090)], .112), ([(1.06, -.350), (.92, -.360), (.76, -.310), (.63, -.215)], .104), ([(.95, -.570), (.83, -.545), (.70, -.460), (.61, -.350)], .090), ([(.80, -.770), (.72, -.715), (.63, -.610)], .072)): par(P, w)
    # patillas: puntas de pelo que se van hacia afuera
    for P, w in (([(.90, .62), (1.06, .60), (1.22, .50)], .062), ([(1.00, .44), (1.18, .37), (1.34, .23)], .072), ([(1.10, .22), (1.28, .10), (1.42, -.08)], .078), ([(1.13, -.02), (1.30, -.17), (1.42, -.38)], .080), ([(1.10, -.26), (1.25, -.43), (1.33, -.66)], .078), ([(1.02, -.48), (1.14, -.67), (1.18, -.90)], .072), ([(.90, -.68), (.98, -.88), (.98, -1.10)], .066), ([(.74, -.86), (.78, -1.05), (.74, -1.25)], .058), ([(.55, -1.00), (.56, -1.17), (.49, -1.34)], .050), ([(.33, -1.08), (.32, -1.22), (.25, -1.37)], .044)): par(P, w)
    b.trazo([(0, -1.08), (.01, -1.22), (-.02, -1.40)], .040)
    # orejas
    par([(.50, .80), (.545, 1.02), (.68, 1.16), (.84, 1.12), (.93, .95), (.92, .76)], .060, 'linea', seco=.12); par([(.62, .84), (.66, .96), (.73, 1.03)], .040); par([(.70, .80), (.76, .92), (.83, .96)], .034)
    # bigotes
    for y0, P in ((-.300, ((.75, -.250), (1.25, -.120), (1.66, .070))), (-.345, ((.78, -.340), (1.32, -.290), (1.78, -.190))), (-.390, ((.76, -.430), (1.26, -.470), (1.70, -.480)))): par([(.300, y0)] + list(P), .013, 'fina', seco=.05)
    for x, y in ((.215, -.330), (.285, -.300), (.250, -.385), (.330, -.350), (.170, -.385)): [b.punto((s*x, y), .011) for s in (1, -1)]
    for _ in range(70):          # salpicado
        a = b.az.random()*2*math.pi; r = b.az.uniform(1.05, 1.75); b.punto((r*math.cos(a)*.95, r*math.sin(a)*.95 - .1), b.az.uniform(.003, .016)*b.az.random()**.5, b.az.uniform(.4, 1))
    return b.imagen(), o.imagen()
def garra_de_rayas(lado=1600, semilla=6):
    """La zarpa gigante, de costado y con las uñas afuera: (rayas, uñas)."""
    e = lado*.300; c = (lado*.47, lado*.44); b = Pincel(lado, e, c, None, semilla); o = Pincel(lado, e, c, None, semilla + 1)
    for x, w, op in ((-1.42, .085, .45), (-1.20, .100, .65), (-.96, .115, .85), (-.70, .125, 1), (-.43, .130, 1), (-.15, .125, 1)): b.trazo([(x + .10, .36 + .03*x), (x - .02, .16), (x - .04, -.04), (x + .07, -.31 - .04*x)], w, 'cuna', seco=.22, op=op)
    b.trazo([(-.02, .40), (.24, .515), (.55, .47), (.82, .29)], .070, 'linea', seco=.15); b.trazo([(.16, .40), (.30, .24), (.33, .02)], .085, 'raya'); b.trazo([(.44, .42), (.57, .24), (.58, .00)], .080, 'raya'); b.trazo([(.02, .24), (.10, .06), (.06, -.16)], .080, 'raya')
    for P in ([(.80, .29), (1.03, .25), (1.10, .06), (.93, -.05)], [(.92, -.03), (1.12, -.10), (1.10, -.30), (.90, -.35)], [(.86, -.33), (1.01, -.44), (.92, -.61), (.72, -.58)], [(.68, -.56), (.76, -.72), (.60, -.84), (.42, -.72)]): b.trazo(P, .062, 'linea', seco=.12)
    b.trazo([(.42, -.72), (.22, -.54), (-.02, -.43)], .070, 'linea', seco=.2); b.mancha([(.30 + .17*math.cos(t), -.33 + .11*math.sin(t) + .05*math.cos(t)) for t in np.linspace(0, 2*math.pi, 30)], .9)
    for P, w in (([(1.06, .16), (1.34, .16), (1.56, -.02), (1.64, -.26)], .150), ([(1.07, -.20), (1.33, -.27), (1.48, -.47), (1.50, -.70)], .150), ([(.95, -.52), (1.17, -.66), (1.25, -.87), (1.20, -1.08)], .140), ([(.64, -.78), (.80, -.95), (.82, -1.13), (.74, -1.30)], .130)): o.trazo(P, w, 'garra', seco=.05)
    for _ in range(60): a = b.az.random()*2*math.pi; r = b.az.uniform(.6, 1.45); b.punto((r*math.cos(a), r*math.sin(a)*.8), b.az.uniform(.004, .020)*b.az.random()**.5)
    return b.imagen(), o.imagen()
def tarjeta_png(R, O, ruta, cae=0.0, fuerte=1.0):
    """Junta las dos máscaras en los canales que usa b_escena.tarjeta: R tapa, G hacia blanco, B brilla."""
    n = R.shape[0]; r, o = R.astype(np.float32)/255, cv2.GaussianBlur(O, (0, 0), n*.0015).astype(np.float32)/255; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)/n; d = np.hypot((xx - .5)/.5, (yy - .47)/.5); des = np.clip(1.2 - cae*d**2, 0, 1); cv2.imwrite(ruta, (np.dstack([np.maximum(r*(.6 + .4*des), o*1.5)/1.5*fuerte, np.clip(o + .12*r, 0, 1), np.maximum(r*des, o)]).clip(0, 1)*255).astype(np.uint8))
def vista(R, O, fondo=(40, 34, 4)):
    r, o = R.astype(np.float32)/255, O.astype(np.float32)/255; im = np.ones((*R.shape, 3), np.float32)*np.array(fondo, np.float32)
    for m, col in ((r, (60, 170, 255)), (o, (170, 235, 255))): im = im*(1 - m[..., None]) + np.array(col, np.float32)*m[..., None]
    g = cv2.GaussianBlur(cv2.resize(im - np.array(fondo, np.float32), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), R.shape[0]/160); return np.clip(im + cv2.resize(g, R.shape[::-1])*.45, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    cv2.imwrite(sys.argv[1], np.hstack([cv2.resize(vista(*cara_de_rayas(1400, g, a)), (900, 900), interpolation=cv2.INTER_AREA) for g, a in ((0, 0), (-24, 6))]), [1, 92])
