"""Los efectos de la Pantera Muay Thai: piezas escondidas en el modelo (escala .002) que una postura muestra con fx=dict(FxLuna=dict(p=..., g=..., s=...)).

Todo sale de sus tatuajes, que guardan la luz de los faroles: el rugido es su propia cabeza hecha de luz, el gancho dibuja la luna de su sello y cada golpe deja la estela de la parte
que pega. Por eso todo es del mismo oro encendido.
"""
import math
import numpy as np
from pantera_formas import *
from prismas import Modelo

def materiales_fx(m):
    m.material('FxMiel', (.06, .03, .01), emis=(1.0, .48, .06), fuerza=1.45, rug=.7); m.material('FxHondo', (.05, .02, .01), emis=(.50, .035, .01), fuerza=.80, rug=.7); m.material('FxVerde', (.02, .05, .03), emis=(.10, .95, .34), fuerza=1.25, rug=.7); m.material('FxFucsia', (.05, .02, .03), emis=(1.0, .14, .42), fuerza=1.25, rug=.7)
    m.material('FxBrasa', (.04, .01, .01), emis=(.52, .035, .005), fuerza=.62, rug=.8)
    for i, (c, f) in enumerate((((.72, .06, .005), .55), ((1.0, .15, .008), .80), ((1.0, .32, .02), 1.0), ((1.0, .56, .08), 1.20), ((1.0, .88, .48), 1.55))): m.material(f'FxRug{i}', (.05, .03, .01), emis=c, fuerza=f, rug=.7)          # la cabeza de luz: oscura abajo, blanca donde le da el aire
SIN_LUZ_FX = ('FxBrasa', 'FxMiel', 'FxHondo', 'FxVerde', 'FxFucsia', 'FxRug0', 'FxRug1', 'FxRug2', 'FxRug3', 'FxRug4')
O_ = V(0, 0, 0)
def _pz(m, n): m.pieza(n, O_, m.nombre, .002)

def medialuna(m, a0, a1, w, n=40, r=1.0, punta=1.5, capas=((.0, .30, 'FxOro2'), (.30, .68, 'FxOro'), (.68, 1.0, 'FxMiel')), z=0.0, gordo=.085):
    """Una hoja de luz en forma de luna, en el plano x-y y con radio r. a0 a a1 en grados: a1 es la punta que va adelante."""
    for c0, c1, mt in capas:
        S_ = []
        for k in range(n + 1):
            u = k/n; a = math.radians(a0 + (a1 - a0)*u); o = V(math.cos(a), math.sin(a), 0); ww = w*max(.002, math.sin(math.pi*u**punta))**.85; e = lambda q: r - ww*q; lomo = lambda q: gordo*ww/w*math.sin(math.pi*min(1, q*.9 + .05))**.7*w*4; S_.append(np.array([o*e(c0) + Z*(z + lomo(c0)), o*e(c1) + Z*(z + lomo(c1)), o*e(c1) - Z*(lomo(c1) - z), o*e(c0) - Z*(lomo(c0) - z)]))
        m.loft(S_, BLANCO, mt, jit=0, jit_p=0)
def hilos(m, L, mt='FxOro2'):
    """Rayas finas que acompañan un arco: (a0, a1, radio, grosor)."""
    for a0, a1, r, g in L: P = [V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)*r for a in np.linspace(a0, a1, 18)]; m.tubo(P, [g*math.sin(math.pi*min(1, .03 + .97*i/17))**.7 + .0004 for i in range(18)], BLANCO, mt, n=4, jit=0)
def esquirlas(m, L, mt=('FxOro2', 'FxOro', 'FxMiel')):
    """Astillas de luz: (posición, hacia dónde, largo, ancho)."""
    for i, (p, d, l, w) in enumerate(L): d = uni(V(*d)); A = Y if abs(d[1]) < .9 else X; m.mechon(V(*p), d, l*.70, w, w*.7, BLANCO, BLANCO, arriba=A, mat=mt[i % len(mt)], perfil=((0, 1), (1, 0)), jit=0, jit_p=0); m.mechon(V(*p), -d, l*.30, w, w*.7, BLANCO, BLANCO, arriba=A, mat=mt[i % len(mt)], perfil=((0, 1), (1, 0)), jit=0, jit_p=0)
def signo(m, k):
    """Un trazo de sus tatuajes, suelto y encendido, de cara a +z: la estrella de ocho, la luna o las lanzas."""
    import pantera_cuerpo as B
    f = lambda x, y, h=0.0: V(x, y, h); D = (B._estrella8(.86), [luna(1.0, 0, .30), B._rombo(0, .42, .16, .22), B._lanza(0, .72, .11, .40)], [B._gira(B._lanza(0, .16, .20, .84), 90*q) for q in range(4)] + [B._gira(B._rombo(0, .62, .085, .11), 45 + 90*q) for q in range(4)])[k % 3]
    for P in D: tinta(m, f, P, True, centro=np.mean(np.array(P), 0), h=.010)

def cabeza_de_luz(m):
    """Su cabeza, hecha de luz y rugiendo: se copia de la de verdad, con la boca abierta y el pelo estirado hacia atrás como una llama. Mira a +z; radio 1 más o menos."""
    _pz(m, 'FxRugido'); c = m.piezas['Cabeza']['pivote'] + V(0, .13, .06); k = 3.4; J = m.piezas['Mandibula']['pivote']; R = giro(x=35); az = np.random.default_rng(4); src = [('Cabeza', None), ('Mandibula', R), ('OrejaD0', None), ('OrejaD1', None), ('OrejaI0', None), ('OrejaI1', None), ('Nariz', None)]
    def lleva(P):
        q = (P - c)*k; z = np.minimum(0, q[:, 2] + .18); f = 1 + 1.15*np.abs(z)**1.2; q = q.copy(); q[:, 2] += z*1.9*np.abs(z)**.35; q[:, 0] /= f**.30; q[:, 1] = q[:, 1]/f**.22 + .10*np.abs(z); return q
    from pantera_cara import CAB, HC, EC
    KC = np.linalg.norm(m.piezas['OjoD']['pivote'] - m.piezas['OjoI']['pivote'])/np.linalg.norm(EC['D'] - EC['I']); cm = HC + V(0, -.15, -.05)          # cuánto se agrandó la cabeza después de modelarla
    for n, G in src:
        for P, nn, col, mt in list(m.piezas[n]['caras']):
            P = np.asarray(P, float); P0 = cm + (P - cm)/KC
            if n in ('Cabeza', 'Mandibula') and max(float(CAB(q_)) for q_ in P0) > .0040 and np.asarray(col, float)[:3].max() < .80: continue          # sin pelo suelto: con melena parecía león
            P = P if G is None else J + (P - J) @ G.T
            q = lleva(P); e = Modelo._normal(q)
            if np.linalg.norm(e) < 1e-10: continue
            e = uni(e); co = np.asarray(col, float); r_, g_, b_ = co[:3]
            if mt == 'Brillo': continue
            if r_ > .84 and g_ > .80: mat = 'FxOro2'
            elif r_ > g_*1.7 and r_ > b_*1.12: mat = 'FxHondo'
            else: t = .43 + .50*e[1] + .22*e[2] - .10*lim_(-q[:, 2].mean() - .2) + .09*az.uniform(-1, 1); mat = 'FxRug0' if t < .12 else 'FxRug1' if t < .37 else 'FxRug2' if t < .62 else 'FxRug3' if t < .88 else 'FxRug4'          # la luz le da de arriba y de frente
            m.piezas['FxRugido']['caras'].append([q, e, np.asarray(BLANCO, float), mat])
    lleva1 = lambda p: lleva((cm + (np.asarray(p, float) - cm)*KC)[None])[0]
    OJ = [(-.046, -.018), (-.022, .003), (.008, .017), (.038, .025), (.064, .030), (.046, .006), (.020, -.015), (-.012, -.026)]; ce_ = V(0, 0, 0)          # ojos rasgados y bravos, con la pupila en raya
    for s in (1, -1):
        a0, e0 = 33.0, 7.0; k_ = math.cos(math.radians(e0)); f = lambda x, y, h=0.0, s=s: lleva1(CAB.desde(HC, s*(a0 + math.degrees(x/.215)/k_), e0 + math.degrees(y/.215), h))
        for esc, mt, h in ((1.42, 'FxBrasa', .0030), (1.0, 'FxOro2', .0050)): mancha(m, f, [(x*esc, y*esc) for x, y in OJ], BLANCO, mt, h, centro=(.004, -.001))
        mancha(m, f, [(.006 + .0085*math.cos(t), -.001 + .0190*math.sin(t)) for t in (TAU*i/8 for i in range(8))], TINTA, 'Tinta', .0072); None
    from pantera_cara import cara_, boca_el
    for s in (1, -1):          # colmillos al rojo blanco: arriba los sables, abajo los de la mandíbula
        p = lleva1(cara_(s*12.9, boca_el(12.9) + 1.6, .003)); m.mechon(p, uni(V(s*.05, -1, .16)), .47, .088, .072, BLANCO, BLANCO, arriba=Z, mat='FxRug4', perfil=((0, .85), (.25, 1), (.62, .66), (1, 0)), dobla=V(0, 0, -.10), jit=0)
        q_ = cm + (np.asarray(cara_(s*9.6, boca_el(9.6) - 1.6, -.004), float) - cm)*KC; p = lleva((J + (q_ - J) @ R.T)[None])[0]; m.mechon(p, uni(R @ V(s*.08, 1, .12)), .30, .066, .056, BLANCO, BLANCO, arriba=Z, mat='FxRug4', perfil=((0, .85), (.25, 1), (.62, .66), (1, 0)), jit=0)
        f = lambda x, y, h=0.0, s=s: lleva1(CAB.desde(HC, s*(30.0 + math.degrees(x/.215)), 13.5 + math.degrees(y/.215), h)); mancha(m, f, [(-.066, -.030), (-.050, -.012), (-.010, .010), (.040, .030), (.078, .036), (.050, .012), (.004, -.012), (-.040, -.034)], BLANCO, 'FxBrasa', .0075, centro=(.0, -.002))          # el ceño
    for s in (1, -1):          # sus rosetas, en brasa
        for i, (a, e, r) in enumerate(((26, 54, .026), (52, 44, .028), (74, 26, .032), (66, 2, .026), (90, 2, .036), (98, 34, .036), (108, -20, .034), (80, -22, .026), (10, 64, .020), (116, 10, .034), (92, -44, .024), (52, -16, .015), (44, -28, .013), (124, 40, .030), (128, -12, .030))):
            q_ = max(.35, math.cos(math.radians(e))); f = lambda x, y, h=0.0, a=a, e=e, q_=q_, s=s: lleva1(CAB.desde(HC, s*a + math.degrees(x/.215)/q_, e + math.degrees(y/.215), h))
            for P in petalos_roseta(r*1.15, 200 + i + 20*(s > 0), 4): mancha(m, f, P, BLANCO, 'FxBrasa', .0055)
    # las llamas que deja atrás
    for fila in range(6):          # mechones de llama pegados al cuello: tapan las caras grandes del estirado
        for i in range(17):
            a, e = 100 + 13*fila, -62 + 7.6*i + 3.8*(fila % 2)
            for s in (1, -1):
                p0 = lleva1(CAB.desde(HC, s*a, e, .004)); p1 = lleva1(CAB.desde(HC, s*(a + 12), e*.96, .016)); m.mechon(p0, uni(p1 - p0 + V(0, 0, -.10)), .34 + .10*fila + .12*az.random(), .085, .045, BLANCO, BLANCO, arriba=uni(V(p0[0], p0[1] - .05, 0) + V(0, 1e-4, 0)), mat=('FxRug2', 'FxRug3', 'FxRug1', 'FxRug2', 'FxRug3')[(i*2 + fila) % 5] if e > -25 else ('FxRug1', 'FxRug0', 'FxRug2')[(i + fila) % 3], perfil=((0, .5), (.25, 1), (.62, .62), (1, 0)), jit=0)
    for i in range(66):
        a = TAU*((i*.618) % 1); q = (i % 6)/6; r = .60 - .16*q; o = V(math.cos(a), math.sin(a)*.95, 0); L = (1.05 + .95*az.random())*(1.15 - .35*q); m.mechon(o*r*.92 + V(0, .10, -.10 - .62*q), uni(V(0, .06, -1) + o*(.26 - .20*q)), L, .20 - .05*q, .11, BLANCO, BLANCO, arriba=o, dobla=-o*.20, mat=('FxRug1', 'FxRug2', 'FxRug3', 'FxRug1', 'FxRug2', 'FxRug4')[(i*5) % 6], perfil=((0, .45), (.22, 1), (.60, .58), (1, 0)), jit=0)
def _ang(q): r = np.linalg.norm(q); return math.degrees(math.atan2(q[0], q[2])), math.degrees(math.asin(q[1]/r))

N_FAROL, N_LANZA = 9, 8
def faroles(m):
    """Nueve faroles encendidos, cada uno con la huella de un rival; uno en blanco, apagado, y el último, con la huella de Nin. También la luciérnaga. Alto 1 más o menos; la boca queda abajo, en el origen."""
    import pantera_selva as S
    S.materiales_(m)
    for i in range(N_FAROL): _pz(m, f'FxFarol{i}'); S.farol_cielo(m, O_, 2.0, .7*i, 0.0, firma=(0, 1, 2)[i % 3])
    _pz(m, 'FxPapel'); P_ = ((0, .118), (.05, .138), (.15, .168), (.27, .184), (.37, .172), (.445, .124), (.475, .044)); m.loft([ovalo(Y*y*2, X, Z, r*2, r*2, n=12, p=2) for y, r in P_], lambda u, k, c, n: rgb('#efe6cf')*(1 if k % 2 else .93), 'Papel', (False, True), jit=.02); aro(m, O_, Y, .240, .017, rgb('#6a3d20'), 'Cuerda', n=12, n2=4)          # el farol en blanco, sin encender
    _pz(m, 'FxBicho'); m.gema(O_, Z, .012, .026, BLANCO, 'Bicho', n=6, h2=.020); [m.mechon(V(s*.008, .010, -.004), uni(V(s*1, .45, -.3)), .040, .012, .002, rgb('#9fd8c8'), rgb('#e6fff4'), arriba=Y, mat='Tela', perfil=((0, .4), (.5, 1), (1, .3)), jit=0) for s in (1, -1)]
    _pz(m, 'FxFarolN'); S.farol_cielo(m, O_, 2.0, .3, 0.0); f = lambda x, y, h=0.0: (lambda w, yy: V(math.sin(w)*(r_(yy) + h + .012), yy*2.0, math.cos(w)*(r_(yy) + h + .012)))(x/.34, .235 + y/2.0); P = ((0, .118), (.05, .138), (.15, .168), (.27, .184), (.37, .172), (.445, .124), (.475, .044)); r_ = lambda yy: float(np.interp(yy, [q[0] for q in P], [q[1] for q in P]))*2.0*math.cos(math.pi/24)
    for g in range(4): S.huella(m, lambda x, y, h, g=g: (lambda q: ry(math.pi/2*g) @ q)(f(x, y, h)), .235, False)          # su huella, grande y por los cuatro lados: el farol 1001
def _al_calor(m, n, sesgo=0.0):
    """Pinta una pieza de luz según hacia dónde mira cada cara: roja abajo, casi blanca arriba."""
    az = np.random.default_rng(len(n) + 3)
    for f in m.piezas[n]['caras']: t = .44 + .46*float(f[1][1]) + .20*float(f[1][2]) + .06*az.uniform(-1, 1) + sesgo; f[3] = 'FxRug0' if t < .10 else 'FxRug1' if t < .34 else 'FxRug2' if t < .60 else 'FxRug3' if t < .88 else 'FxRug4'; f[2] = np.asarray(BLANCO, float)
#            cadera      pecho        cabeza       hombro-codo-mano D            hombro-codo-mano I             cadera-rodilla-pie D              I
_MAE = [((0, .92, 0), (.02, 1.36, .10), (.03, 1.66, .20), ((.24, 1.42, .14), (.34, 1.42, .46), (.10, 1.46, .86)), ((-.22, 1.40, .02), (-.34, 1.14, .16), (-.12, 1.46, .34)), ((.12, .90, .02), (.20, .48, .26), (.18, .04, .10)), ((-.12, .90, -.02), (-.20, .46, -.10), (-.26, .04, -.42))),          # el puño
        ((0, .88, .02), (.02, 1.32, .16), (-.03, 1.62, .24), ((.24, 1.40, .20), (.20, 1.44, .56), (-.08, 1.36, .40)), ((-.22, 1.34, .08), (-.36, 1.12, .18), (-.14, 1.40, .36)), ((.12, .86, .04), (.22, .46, .34), (.20, .04, .16)), ((-.12, .86, 0), (-.22, .44, -.10), (-.26, .04, -.44))),          # el codo
        ((0, 1.06, .04), (0, 1.50, -.02), (0, 1.80, .06), ((.24, 1.54, -.02), (.40, 1.30, .16), (.16, 1.58, .34)), ((-.24, 1.54, -.02), (-.40, 1.30, .16), (-.16, 1.58, .34)), ((.12, 1.04, .06), (.10, 1.30, .60), (.12, .88, .44)), ((-.12, 1.02, .02), (-.14, .56, -.10), (-.14, .14, -.40))),          # la rodilla
        ((0, .96, 0), (-.08, 1.36, -.12), (-.10, 1.66, -.12), ((.16, 1.42, -.12), (.38, 1.18, -.30), (.46, .86, -.40)), ((-.30, 1.40, -.06), (-.36, 1.16, .16), (-.12, 1.42, .28)), ((.12, .98, .06), (.16, 1.16, .52), (.10, 1.26, .98)), ((-.10, .92, 0), (-.12, .48, .04), (-.12, .04, -.06))),          # la canilla
        ((0, .98, -.06), (0, 1.38, -.26), (0, 1.66, -.26), ((.24, 1.42, -.26), (.40, 1.14, -.20), (.38, .86, -.10)), ((-.24, 1.42, -.24), (-.32, 1.18, -.02), (-.10, 1.44, .10)), ((.12, 1.00, 0), (.10, 1.10, .50), (.08, 1.08, .98)), ((-.10, .94, -.06), (-.12, .48, -.02), (-.12, .04, -.14)))]          # el teep
def _cinta(m, P, w, mt, sube=None):
    """Una cinta plana de luz por una línea de puntos (dos caras)."""
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; t = uni(b - a); n = uni(V(0, .2, 1) if sube is None else sube(mz(a, b, .5))); q = uni(np.cross(n, t)); wa, wb = (w[k], w[k + 1]) if hasattr(w, '__len__') else (w, w); m.cara([a - q*wa, a + q*wa, b + q*wb, b - q*wb], n, BLANCO, mt)
def maestros(m):
    """Los cinco maestros: las cinco líneas de su espalda. Panteras de luz con músculo, faja y cabeza de fiera, una por golpe, mirando a +z. Lo que dejan atrás es llama. Miden como él."""
    fl = lambda p, d, L, w, mt, dobla=(0, 0, 0): m.mechon(np.asarray(p, float), uni(V(*d)), L, w, w*.45, BLANCO, BLANCO, arriba=Y if abs(uni(V(*d))[1]) < .9 else X, dobla=V(*dobla), mat=mt, perfil=((0, .45), (.25, 1), (.62, .62), (1, 0)), jit=0, jit_p=0)
    for i, (ca, pe, cb, bd, bi, pd, pi) in enumerate(_MAE):
        n = f'FxMaestro{i}'; _pz(m, n); az = np.random.default_rng(40 + i); ca, pe, cb = (np.asarray(q, float) for q in (ca, pe, cb)); hd, hi = np.asarray(bd[0], float), np.asarray(bi[0], float); ej = uni(hd - hi); fr = uni(np.cross(ej, uni(pe - ca))); ar = uni(pe - ca); T = lambda x, y, z: ca + ej*x + ar*y + fr*z; H = float(np.linalg.norm(pe - ca))
        # tronco en V: cintura, costillas, pecho y espalda
        m.loft([ovalo(T(0, y, z), ej, fr, a, b, n=10, p=2.5) for y, a, b, z in ((-.10, .150, .125, 0), (.02, .142, .120, 0), (H*.42, .155, .118, .005), (H*.72, .215, .145, .010), (H*.96, .245, .150, .0), (H*1.12, .200, .115, -.01), (H*1.22, .090, .085, .0))], BLANCO, 'FxOro', jit=0)
        for s in (1, -1): bola(m, T(s*.098, H*.88, .112), (.100, .078, .052), BLANCO, 'FxOro', n=8, filas=(-.85, -.3, .4, .9), jit=0)
        m.tubo([T(0, H*1.02, -.02), mz(T(0, H*1.14, -.02), cb, .45), cb - Y*.04 - fr*.02], [.150, .098, .090], BLANCO, 'FxOro', n=9, jit=0); [m.tubo([T(s*.06, H*1.24, -.03), T(s*.155, H*1.10, -.03), T(s*.225, H*1.00, -.01)], [.045, .062, .040], BLANCO, 'FxOro', n=7, jit=0) for s in (1, -1)]          # cuello y trapecios
        for L_, s in ((bd, 1), (bi, -1)):
            a, b, c = (np.asarray(q, float) for q in L_); bola(m, a, (.105, .100, .100), BLANCO, 'FxOro', n=7, filas=(-.85, -.1, .75), jit=0); d1, d2 = uni(b - a), uni(c - b); m.tubo([a, mz(a, b, .45), mz(a, b, .85), b], [.078, .086, .060, .062], BLANCO, 'FxOro', n=6, jit=0); m.tubo([b, mz(b, c, .30), mz(b, c, .78), c - d2*.03], [.060, .076, .056, .058], BLANCO, 'FxOro', n=6, jit=0); bola(m, c + d2*.015, (.074, .070, .078), BLANCO, 'FxOro', n=7, eje=d2, filas=(-.85, -.2, .5, .92), jit=0)
        for L_, s in ((pd, 1), (pi, -1)):
            h, k, a = (np.asarray(q, float) for q in L_); m.tubo([ca + (h - ca)*.7, h, mz(h, k, .45), mz(h, k, .88), k], [.115, .130, .122, .078, .076], BLANCO, 'FxOro', n=7, jit=0); q = uni(a - k); at = uni(np.cross(np.cross(q, uni(k - h) + V(1e-3, 0, 0)), q)); m.tubo([k, mz(k, a, .28) - at*.022, mz(k, a, .62), a], [.074, .086, .056, .044], BLANCO, 'FxOro', n=6, jit=0); d = uni(q*.30 + Z*.85) if a[1] < .3 else uni(q*.35 + Y*.75); m.tubo([a - d*.045, a + d*.03, a + d*.13, a + d*.20], [.044, .056, .064, .030], BLANCO, 'FxOro', n=6, aplana=.72, jit=0)
        # cabeza de pantera: cráneo, hocico, orejas
        R = np.column_stack([ej, Y, uni(np.cross(ej, Y))]); hh = lambda x, y, z: cb + R @ V(x, y, z); bola(m, cb, (.142, .140, .158), BLANCO, 'FxOro', n=10, filas=(-.92, -.55, 0, .5, .9), jit=0); m.loft([ovalo(hh(0, y, z), R[:, 0], Y, a, b, n=8, p=2.5) for z, y, a, b in ((.09, -.045, .088, .072), (.17, -.050, .070, .056), (.215, -.040, .046, .036))], BLANCO, 'FxOro', jit=0)
        for s in (1, -1): m.mechon(hh(s*.098, .098, -.01), uni(R @ V(s*.55, 1, -.05)), .125, .060, .030, BLANCO, BLANCO, arriba=R[:, 2], mat='FxOro', perfil=((0, 1), (.55, .85), (1, .10)), jit=0, jit_p=0)
        _al_calor(m, n)
        m.loft([ovalo(T(0, y, z), ej, fr, a, b, n=14, p=2.3) for y, a, b, z in ((.05, .162, .140, 0), (-.04, .198, .172, 0), (-.13, .222, .200, .005), (-.22, .238, .218, .01))], lambda u, k, c, n: BLANCO, 'FxRug0', (True, False), jit=0)          # el short, en brasa
        for k in range(14): a = TAU*k/14; o = ej*math.sin(a) + fr*math.cos(a); m.piezas[n]['caras'].append([np.array([T(0, -.035, 0) + o*.196 - np.cross(ar, o)*.032, T(0, -.035, 0) + o*.196 + np.cross(ar, o)*.032, T(0, -.165, .006) + o*.224]), o, np.asarray(BLANCO, float), 'FxRug2'])
        _cinta(m, [T(0, H*u, .128 + .030*u) for u in (.20, .42, .62, .80)], [.004, .008, .008, .003], 'FxHondo', lambda p: fr); [_cinta(m, [T(s*.012, H*.72, .152), T(s*.10, H*.68, .146), T(s*.19, H*.80, .100)], [.004, .010, .003], 'FxHondo', lambda p, s=s: uni(fr + ej*s*.35)) for s in (1, -1)]; [_cinta(m, [T(s*.012, H*y, .134 + .02*y), T(s*.085, H*(y + .02), .112 + .02*y)], [.007, .002], 'FxHondo', lambda p, s=s: uni(fr + ej*s*.3)) for s in (1, -1) for y in (.30, .46, .60)]          # el corte de los músculos
        for L_, r0, r1 in ((pd, .124, .108), (pi, .124, .108), (bd, .088, .078), (bi, .088, .078)):          # sus rosetas, en brasa
            a, b = (np.asarray(q, float) for q in L_[:2]); d = uni(b - a); S, N = marco(d, Z)
            for k in range(5): g_ = TAU*(k*.618); u = .18 + .70*((k*.37) % 1); r = r0 + (r1 - r0)*u + .010; o = S*math.cos(g_) + N*math.sin(g_); c = mz(a, b, u) + o*r; t_ = np.cross(d, o); w_ = .020 + .008*(k % 3); [m.cara([c + (d*math.cos(z) + t_*math.sin(z))*w_*1.35, c + (d*math.cos(z + .9) + t_*math.sin(z + .9))*w_*1.35, c + (d*math.cos(z + .8) + t_*math.sin(z + .8))*w_*.55, c + (d*math.cos(z + .1) + t_*math.sin(z + .1))*w_*.55], o, BLANCO, 'FxBrasa') for z in (.2, 1.8, 3.3, 4.8)]
        # lo encendido: ojos, colmillos, ceño, corona, nudillos y las líneas de su tatuaje (tantas como su número)
        for s in (1, -1):
            m.mechon(hh(s*.026, .010, .142), uni(R @ V(s*1, .42, -.22)), .078, .020, .010, BLANCO, BLANCO, arriba=R[:, 2], mat='FxLuna', perfil=((0, .3), (.45, 1), (1, .1)), jit=0, jit_p=0); m.mechon(hh(s*.016, .030, .150), uni(R @ V(s*1, .55, -.22)), .105, .018, .016, BLANCO, BLANCO, arriba=R[:, 2], mat='FxHondo', perfil=((0, .7), (.4, 1), (1, .1)), jit=0, jit_p=0); m.mechon(hh(s*.036, -.080, .188), uni(V(s*.1, -1, .1)), .060, .013, .012, BLANCO, BLANCO, arriba=Z, mat='FxLuna', perfil=((0, 1), (1, 0)), jit=0)
        m.gema(hh(0, -.028, .226), R[:, 2], .024, .010, BLANCO, 'FxHondo', n=5, jit=0)
        aro(m, hh(0, .072, -.004), uni(R @ V(0, 1, .12)), .146, .019, BLANCO, 'FxOro2', n=12, n2=4, jit=0); [fl(hh(.0 + .046*(k - i/2), .082, .138 - .012*abs(k - i/2)), R @ V(.25*(k - i/2), 1, -.10), .115 - .016*abs(k - i/2), .026, 'FxOro2') for k in range(i + 1)]          # la corona: una llama por número
        for k in range(20):          # melena de llama echada hacia atrás
            a = math.radians(-158 + 316*((k*.618) % 1)); r = .118 + .02*(k % 3); q = (k % 4)/4; p = hh(r*math.sin(a), .03 + r*math.cos(a)*.95, -.055 - .06*q); o = uni(p - cb); fl(p, tuple(o*.45 + R @ V(0, .25, -1)), .20 + .13*az.random(), .056 - .010*q, ('FxRug2', 'FxRug3', 'FxRug1', 'FxRug2', 'FxRug4')[k % 5], tuple(Y*.07))
        for q in range(i + 1): x = .030*(q - i/2)*1.5; _cinta(m, [T(x*1.25, H*(.10 + .20*u), .122 + .038*u**1.2 + .010) + 0 for u in np.linspace(0, 3.4, 6)], [.002, .010, .011, .011, .010, .002], 'FxLuna', lambda p: fr)
        for L_ in (bd, bi):          # sogas en las muñecas
            b, c = (np.asarray(q, float) for q in L_[1:]); d2 = uni(c - b); [aro(m, mz(b, c, u), d2, .074 - .012*u, .014, BLANCO, 'FxOro2', n=8, n2=3, jit=0) for u in (.52, .66, .80)]
        for L_ in (pd, pi): k, a = (np.asarray(q, float) for q in L_[1:]); aro(m, mz(k, a, .80), uni(a - k), .057, .013, BLANCO, 'FxOro2', n=8, n2=3, jit=0)
        aro(m, T(0, .055, 0), ar, .158, .022, BLANCO, 'FxOro2', n=12, n2=4, jit=0)
        for k in range(10): a = TAU*k/10; o = ej*math.sin(a) + fr*math.cos(a); fl(T(0, -.19, .01) + o*.226, tuple(-ar + o*.35), .12 + .05*(k % 2), .060, ('FxRug3', 'FxRug1')[k % 2])
        # la cola y lo que deja atrás, en llamas
        t0 = T(0, .0, -.12); at = -fr; P = [t0, t0 + at*.20 - Y*.06, t0 + at*.42 - Y*.02, t0 + at*.60 + Y*.12, t0 + at*.64 + Y*.32]; m.tubo(P, [.046, .043, .038, .034, .026], BLANCO, 'FxRug2', n=7, jit=0); [aro(m, mz(P[q], P[q + 1], .6), uni(P[q + 1] - P[q]), .046 - .004*q, .010, BLANCO, 'FxRug0', n=6, n2=3, jit=0) for q in range(3)]; [fl(P[4], tuple(Y + (ej*math.cos(TAU*k/5) + at*math.sin(TAU*k/5))*.45), .20, .046, ('FxRug3', 'FxRug2', 'FxRug4')[k % 3]) for k in range(5)]
        for k in range(12): u = k/12; s = 1 if k % 2 else -1; p = T(s*(.06 + .15*u), H*(.35 + .75*u), -.11); fl(p, tuple(at*1.0 + Y*.55 + ej*s*.25), .22 + .12*az.random(), .062, ('FxRug1', 'FxRug2', 'FxRug3', 'FxRug1')[k % 4], tuple(Y*.10))
        for L_ in (pd, pi, bd, bi):
            b, c = (np.asarray(q, float) for q in L_[1:])
            for k in range(3): p = mz(b, c, .15 + .30*k); fl(p - fr*.05, tuple(at*.9 + Y*.6), .13 + .05*az.random(), .042, ('FxRug2', 'FxRug1', 'FxRug3')[k])
def lanzas(m):
    """Las ocho puntas del sello, para que salgan del piso: una hoja labrada de largo 1 hacia +z, como los pétalos de su tatuaje: brasa abajo, filo de oro, lomo casi blanco y dos barbas a cada lado."""
    W = lambda u: .118*math.sin(math.pi*min(1, u**.62))**.85*(1 - .25*u) + .002; HH = lambda u: .30*math.sin(math.pi*min(1, u**.80))**.8*(1 - .30*u) + .004
    for i in range(N_LANZA):
        n = f'FxLanza{i}'; _pz(m, n); U_ = (0, .06, .16, .30, .46, .64, .82, 1.0)
        m.loft([np.array([V(W(u), 0, u), V(W(u)*.86, HH(u)*.36, u), V(W(u)*.30, HH(u)*.80, u), V(0, HH(u)*.86, u), V(-W(u)*.30, HH(u)*.80, u), V(-W(u)*.86, HH(u)*.36, u), V(-W(u), 0, u)]) for u in U_], BLANCO, 'FxOro', jit=0, jit_p=0); _al_calor(m, n, -.12)
        for s in (1, -1):
            m.tubo([V(s*W(u)*.93, HH(u)*.38, u) for u in U_], [.004, .011, .015, .016, .015, .012, .008, .002], BLANCO, 'FxOro2', n=5, jit=0)          # el filo
            m.tubo([V(s*W(u)*.50, HH(u)*.74, u) for u in (.16, .30, .46, .64, .78)], [.002, .009, .010, .008, .001], BLANCO, 'FxOro', n=4, jit=0)          # la ranura de adentro
            for u, L, k in ((.10, .20, .9), (.30, .24, .75), (.52, .19, .6)): m.mechon(V(s*W(u)*.80, HH(u)*.22, u), uni(V(s*k, .16, 1)), L, .042, .020, BLANCO, BLANCO, arriba=Y, dobla=V(-s*.05, .02, .02), mat='FxRug3', perfil=((0, .8), (.35, 1), (1, 0)), jit=0, jit_p=0)          # las barbas
        m.tubo([V(0, HH(u)*.90, u) for u in (.02, .10, .24, .42, .62, .82, .985)], [.003, .014, .020, .019, .015, .010, .001], BLANCO, 'FxRug4', n=5, jit=0)
        for u, r in ((.27, .034), (.46, .026)): m.gema(V(0, HH(u)*.92 + .008, u), Y, r, .018, BLANCO, 'FxHondo', n=4, jit=0)
        for k in range(5): m.mechon(V(.03*(k - 2), .02, .03), uni(V(.22*(k - 2), 1, -.25)), .15 - .02*abs(k - 2), .034, .016, BLANCO, BLANCO, arriba=Z, mat=('FxRug2', 'FxRug4')[k % 2], perfil=((0, .6), (.3, 1), (1, 0)), jit=0, jit_p=0)
N_LLAMA = 9
def llamas(m):
    """Llamas bajas que quedan ardiendo en el piso: lenguas que se tuercen, blancas adentro. Alto 1; la base en el origen."""
    for i in range(N_LLAMA):
        n = f'FxLlama{i}'; _pz(m, n); az = np.random.default_rng(70 + i); m.gema(V(0, .03, 0), Y, .34, .05, BLANCO, 'FxRug0', n=8, h2=.02, jit=0)
        for k in range(13):
            fuera = k < 8; a = TAU*(k*.618 + .1*i); r = (.24 if fuera else .08)*az.uniform(.8, 1.15); o = V(math.sin(a), 0, math.cos(a)); L = (az.uniform(.34, .62) if fuera else az.uniform(.70, 1.05)); q = V(-o[2], 0, o[0])*az.uniform(-1, 1); m.mechon(o*r, uni(Y + o*(.42 if fuera else .10)), L, .115 if fuera else .095, .050, BLANCO, BLANCO, arriba=o, dobla=-o*(.30 if fuera else .05) + q*.22, mat=('FxRug1', 'FxRug2', 'FxRug1', 'FxRug0')[k % 4] if fuera else ('FxRug3', 'FxRug4', 'FxRug3', 'FxOro2', 'FxRug2')[k - 8], perfil=((0, .55), (.22, 1), (.48, .74), (.74, .38), (1, 0)), jit=0, jit_p=0)
N_ROS, N_RAYA = 14, 10
def piezas(m):
    materiales_fx(m); az = np.random.default_rng(8)
    _pz(m, 'FxLuna'); medialuna(m, -118, 82, .27, punta=1.45, capas=((.0, .24, 'FxOro2'), (.24, .60, 'FxOro'), (.60, 1.0, 'FxRug2'))); hilos(m, [(-96, 66, 1.09, .014), (-60, 74, 1.17, .009), (-104, 30, 1.24, .006)]); hilos(m, [(-84, 78, 1.045, .011)], 'FxLuna'); esquirlas(m, [((math.cos(a)*r, math.sin(a)*r, az.uniform(-.06, .06)), (-math.sin(a) + .5*math.cos(a), math.cos(a) + .5*math.sin(a), 0), az.uniform(.10, .26), az.uniform(.012, .028)) for a, r in ((math.radians(az.uniform(-100, 88)), az.uniform(1.06, 1.42)) for _ in range(22))])
    _pz(m, 'FxArco'); medialuna(m, -150, 28, .30, punta=1.75, capas=((.0, .22, 'FxOro2'), (.22, .58, 'FxOro'), (.58, 1.0, 'FxRug2'))); hilos(m, [(-128, 20, 1.08, .013), (-90, 26, 1.15, .008), (-140, -10, .52, .007), (-110, 6, .60, .010)]); hilos(m, [(-118, 27, 1.04, .010)], 'FxLuna'); esquirlas(m, [((math.cos(a)*r, math.sin(a)*r, az.uniform(-.05, .05)), (-math.sin(a) + .4*math.cos(a), math.cos(a) + .4*math.sin(a), 0), az.uniform(.10, .30), az.uniform(.012, .026)) for a, r in ((math.radians(az.uniform(-130, 32)), az.uniform(1.03, 1.34)) for _ in range(20))])
    for i in range(3):          # el golpe: estrella de astillas
        _pz(m, f'FxGolpe{i}'); g_ = math.pi*(3 - math.sqrt(5)); n = 26
        for k in range(n): y = 1 - 2*(k + .5)/n; h = math.sqrt(1 - y*y); d = V(h*math.cos(g_*k), y, h*math.sin(g_*k)); L = (1.0, .52, .72)[k % 3]*az.uniform(.85, 1.15); m.mechon(d*.05, d, L, .085*(.7 + .5*(k % 3 == 0)), .060, BLANCO, BLANCO, arriba=Y if abs(d[1]) < .9 else X, perfil=((0, .7), (.22, 1), (1, 0)), mat=('FxOro2', 'FxMiel', 'FxOro')[k % 3], quilla=1, jit=0, jit_p=0)
        bola(m, O_, .17, BLANCO, 'FxOro2', n=9, jit=0)
    for i in range(3): _pz(m, f'FxAnillo{i}'); aro(m, O_, Z, 1.0, .030, BLANCO, 'FxOro' if i % 2 else 'FxOro2', n=44, n2=5, jit=0)
    for i in range(N_ROS): _pz(m, f'FxRos{i}'); signo(m, i)
    for i in range(N_RAYA): _pz(m, f'FxRaya{i}'); m.mechon(O_, X, 1.0, .5, .5, BLANCO, BLANCO, arriba=Y, mat=('FxOro2', 'FxOro', 'FxLuna')[i % 3], perfil=((0, 1), (.12, .9), (1, 0)), jit=0, jit_p=0)
    cabeza_de_luz(m); faroles(m); maestros(m); lanzas(m); llamas(m)

# ------------------------------------------------------------------------------ cómo se ponen en una postura
PUNTA = dict(FxLuna=82.0, FxArco=28.0)
def arco_en(que, centro, punta, trae, r=None):
    """Pone un arco de modo que su punta caiga justo en «punta» y el resto venga desde el lado «trae» (una dirección)."""
    c, p = np.asarray(centro, float), np.asarray(punta, float); t = uni(p - c); b = np.asarray(trae, float); b = uni(b - t*np.dot(b, t)); a = math.radians(PUNTA[que]); l1 = V(math.cos(a), math.sin(a), 0); l2 = V(math.sin(a), -math.cos(a), 0); A = np.column_stack([l1, l2, np.cross(l1, l2)]); B = np.column_stack([t, b, np.cross(t, b)])
    return {que: dict(p=c, g=B @ A.T, s=float(np.linalg.norm(p - c)) if r is None else r)}
def golpe(i, p, s=.5, g=(0, 0, 0)): return {f'FxGolpe{i}': dict(p=p, g=g, s=s)}
def anillos(P, eje, desde=0):
    """Aros de aire alrededor de un eje: [(centro, radio, grosor)]."""
    d = uni(V(*eje)); x = uni(np.cross(Y if abs(d[1]) < .9 else Z, d)); R = np.column_stack([x, np.cross(d, x), d]); return {f'FxAnillo{(desde + i) % 3}': dict(p=p, g=R, s=(r, r, r*k)) for i, (p, r, k) in enumerate(P)}
def rayas(P, desde=0):
    """[(desde dónde, hacia dónde, largo, grosor)]"""
    out = {}
    for i, (p, d, l, w) in enumerate(P): d = uni(V(*d)); y = uni(np.cross(d, V(.01, .02, 1))); out[f'FxRaya{(desde + i) % N_RAYA}'] = dict(p=p, g=np.column_stack([d, y, np.cross(d, y)]), s=(l, w, w))
    return out
def rosas(P, giro_=(0, 0, 0), desde=0):
    """[(posición, tamaño)]: rosetas sueltas de cara a la cámara (giro_)."""
    return {f'FxRos{(desde + i) % N_ROS}': dict(p=p, g=(giro_[0], giro_[1], 37*i), s=s) for i, (p, s) in enumerate(P)}
