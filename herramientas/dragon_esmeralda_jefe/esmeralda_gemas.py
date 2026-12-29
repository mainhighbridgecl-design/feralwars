"""Las esmeraldas: cada una creció donde lo hirieron. Espinazo, hombro izquierdo, medio cuerno, corazón, cola, y la costura que le cruza la cara."""
import math, numpy as np
from forma import *
import esmeralda as e
from esmeralda import cb, EC, CAB0, IX, GEMA, MENTA, CUE0, CUED, CUEL, COL0, COLD, COLL, NC, NT, H, ORO

def pon(M, base, d, r, L, rg, J, W, grupo='gemas', **k):
    P, T, u, kk = cristal(base, d, r, L, rg, **k); n = len(P); t6 = rg.permutation([.34, .55, .80, 1.05, 1.45, .62]); T = T if L >= fino.chico else T[:0]; u, kk = u[:len(T)], kk[:len(T)]; c = mz(GEMA*.45, GEMA, u[:, None])*t6[np.maximum(kk, 0) % 6][:, None]*rg.uniform(.9, 1.1, (len(T), 1)); q = u > .8; c[q] = mz(GEMA, MENTA, .45)*t6[(np.maximum(kk[q], 0) + 2) % 6][:, None]
    J = np.asarray(J); W = np.asarray(W); M.pon(grupo, P, T, np.clip(c, 0, 1), np.tile(J, (n, 1)) if J.ndim else int(J), np.tile(W, (n, 1)) if J.ndim else None, .0, extra=np.tile([0, L, 0], (n, 1)))

def racimo(M, c, n, R, tam, cuantos, rg, abre=.75, sup=None, hu=None):
    """Racimo que revienta desde la piel: el mayor al medio y los demás abiertos alrededor."""
    S, U = marco(n, V(0, 0, 1) if abs(n[1]) > .8 else V(0, 1, 0))
    for i in range(cuantos):
        f = 0 if i == 0 else math.sqrt(rg.uniform(.06, 1)); a = i*2.4 + rg.uniform(-.3, .3); q = c + (S*math.cos(a) + U*math.sin(a))*R*f; d = uni(n + (S*math.cos(a) + U*math.sin(a))*abre*f + rg.normal(0, .06, 3)); L = tam*(1 - .62*f)*rg.uniform(.8, 1.15); 
        if sup is not None: q = sup.posar(q[None], 5)[0]
        J, W = e.pesos(q[None], hu or e.TRONCO + e.PATAS); pon(M, q, d, L*rg.uniform(.17, .23), L, rg, J[0], W[0])

def gemas(D, rg):
    M = D.malla; b = D.bulto; T_ = e.TRONCO
    # espinazo: filas de cristales; altos en la cruz, bajos en la cadera y vuelven a crecer hacia la cola
    def fila(p, up, atr, L, r, k=1):
        q = b.posar(p[None], 8)[0]; J, W = e.pesos(q[None], T_); pon(M, q - up*.03, uni(up*1.0 + atr*.62), r, L, rg, J[0], W[0])
        for s in (-1, 1):
            if L > .20 and rg.random() < .80: q2 = b.posar((q + V(s*r*rg.uniform(1.1, 1.7), -.02, 0) + atr*rg.uniform(-.1, .1))[None], 6)[0]; l = L*rg.uniform(.35, .60); pon(M, q2, uni(up + atr*.6 + V(s*rg.uniform(.35, .6), 0, 0)), l*.20, l, rg, J[0], W[0])
    upc = V(0, CUED[2], -CUED[1])
    for i, u in enumerate(np.linspace(.90, .04, 11)): L = mz(.34, .86, (1 - u))*(1.14 if i % 2 else .78); fila(CUE0 + CUED*CUEL*u + upc*.6, upc, -CUED, L, L*.17)
    for i, z in enumerate(np.linspace(1.45, -2.3, 10)): L = np.interp(z, [-2.3, -1, .3, 1.45], [.44, .60, 1.22, 1.05])*(1.14 if i % 2 else .80); fila(V(0, 4.3, z), V(0, 1, 0), V(0, 0, -1), L, L*.175)
    for i, u in enumerate(np.linspace(.03, .90, 17)): L = np.interp(u, [0, .5, .9], [.46, .36, .26])*(1.15 if i % 2 else .85); fila(COL0 + COLD*COLL*u + V(0, .5, 0), V(0, 1, 0), COLD, L, L*.17)
    # hombro izquierdo: la herida más grande
    racimo(M, V(-1.12, 3.42, 1.02), uni(V(-.80, .62, .16)), .50, 1.42, 17, rg, .88, b, ['hombroI', 'pecho']); racimo(M, V(-1.0, 2.75, -1.75), uni(V(-.95, .30, -.05)), .26, .58, 8, rg, .8, b, ['musloI', 'cadera']); racimo(M, V(1.05, 3.02, .1), uni(V(.95, .30, 0)), .24, .50, 7, rg, .8, b, ['pecho', 'lomo2'])
    racimo(M, V(-1.15, 1.30, .92), uni(V(-1, .25, .2)), .10, .26, 5, rg, .7, b, ['codoI'])
    # corazón: una esmeralda tallada en el pecho
    n = uni(V(0, -.18, 1)); c = V(0, 2.62, 2.05); q = b.posar(c[None], 14)[0]; nn = b.normal(q[None])[0]; S, U = marco(nn, V(0, 1, 0)); D.anclas['corazon'] = (q, nn); a = TAU*np.arange(6)/6 + TAU/12
    an = lambda r, z: q + nn*z + (np.cos(a)[:, None]*S*.80 + np.sin(a)[:, None]*U*1.12)*r
    P, T, u, k = loft([an(.24, -.10), an(.36, .02), an(.355, .055), an(.255, .13), an(.150, .165)]); J, W = e.pesos(q[None], T_); JC, WC = J[0], W[0]; c_ = mz(GEMA*.6, GEMA, u[:, None])*np.where(k % 2 == 0, 1.15, .85)[:, None]; M.pon('corazon', P, T, np.clip(c_, 0, 1), np.tile(JC, (len(P), 1)), np.tile(WC, (len(P), 1)), 1.0, extra=np.tile([0, .3, 0], (len(P), 1)))
    for i in range(6):                                            # engaste de placas de oro viejo
        x, y = a[i], a[(i + 1) % 6]; p0 = q + (math.cos(x)*S*.80 + math.sin(x)*U*1.12)*.385; p1 = q + (math.cos(y)*S*.80 + math.sin(y)*U*1.12)*.385; P, T, u, k = tubo([p0, (p0 + p1)/2 + nn*.02, p1], [.040, .052, .040], 5); M.pon('cuerpo', P, T, ORO*(.55 + .18*(i % 2)), np.tile(JC, (len(P), 1)), np.tile(WC, (len(P), 1)))
    for i in range(16): x = TAU*i/16 + rg.uniform(-.1, .1); d = math.cos(x)*S*.85 + math.sin(x)*U*1.10; p = b.posar((q + d*.50)[None], 8)[0]; l = rg.uniform(.10, .22); pon(M, p, uni(nn + d*.9), l*.24, l, rg, JC, WC)
    # medio cuerno de esmeralda: un prisma grande que sigue la curva del que falta
    P0, R, C = D.anclas['cuerno_roto']; k = len(P0) - 1; fin = C[-1]; d = uni(C[k + 3] - C[k - 1]); m = C[min(k + 6, len(C) - 2)]; pon(M, P0[k] - d*.06, uni(m - P0[k]), R[k]*1.10, np.linalg.norm(m - P0[k])*1.25, rg, IX['cabeza'], None, raiz=.10, punta=.35); pon(M, mz(P0[k], m, .72), uni(fin - m), R[k]*.74, np.linalg.norm(fin - m)*1.35, rg, IX['cabeza'], None, raiz=.25, punta=.55)
    S, U = marco(d)
    for i in range(7): a_ = i*.9 + .3; p = P0[k] - d*rg.uniform(.02, .12) + (S*math.cos(a_) + U*math.sin(a_))*R[k]*.8; l = rg.uniform(.13, .27)*EC; pon(M, p, uni(d*1.1 + (S*math.cos(a_) + U*math.sin(a_))*.7), l*.21, l, rg, IX['cabeza'], None)
    # frente: una sola, plana, de seis caras
    cr = D.craneo; p = cr.posar(V(0, .5, .42)[None], 14)[0]; nn = cr.normal(p[None])[0]; pon(M, cb(0, 0, 0) + p*EC, uni(nn + V(0, .1, .10)), .082*EC, .115*EC, rg, IX['cabeza'], None, punta=.55, chato=.58, gira=0.0)
    # la costura: baja de la frente, cruza la ceja y el ojo izquierdos y termina en la quijada. Una veta tallada, con brotes chicos
    cam = catmull([V(-.09, .50, .30), V(-.17, .47, .40), V(-.25, .45, .47), V(-.33, .40, .56), V(-.37, .28, .60)], 14); cam2 = catmull([V(-.42, .07, .60), V(-.43, -.01, .52), V(-.45, -.05, .40), V(-.47, -.12, .28), V(-.44, -.18, .18)], 14)
    for C_, w0 in ((cam, (.35, 1.0)), (cam2, (1.0, .25))):
        q = cr.posar(C_, 14); nn = cr.normal(q); n = len(q); secs = []
        for i in range(n):
            t = uni(q[min(i + 1, n - 1)] - q[max(i - 1, 0)]); lado = uni(np.cross(nn[i], t)); w = .030*mz(w0[0], w0[1], i/(n - 1))*(1 + .35*math.sin(i*2.3)); h = .016 + .010*(i % 2); z = lado*.012*math.sin(i*1.9); secs.append(np.array([q[i] + z + lado*w - nn[i]*.02, q[i] + z + lado*w*.55 + nn[i]*(h + .010), q[i] + z - lado*w*.55 + nn[i]*(h + .010), q[i] + z - lado*w - nn[i]*.02]))
        P, T, u, kk = loft(secs); M.pon('costura', cb(0, 0, 0) + P*EC, T, GEMA*np.array([.6, 1.3, .8, .4])[np.maximum(kk, 0) % 4][:, None], IX['cabeza'], None, .5)
        for i in range(1, n, 3): lado = uni(np.cross(nn[i], uni(q[min(i + 1, n - 1)] - q[i - 1]))); l = rg.uniform(.055, .10); pon(M, cb(0, 0, 0) + q[i]*EC, uni(nn[i] + lado*rg.choice([-.8, .8])), l*.27*EC, l*EC, rg, IX['cabeza'], None)
    # cola: lanza de esmeralda con cuatro hojas
    p = COL0 + COLD*COLL; hu = IX[f'cola{NT-1}']; pon(M, p - COLD*.25, COLD, .165, 1.30, rg, hu, None, punta=.55, aplana=.62)
    for i, (a_, L) in enumerate(((.35, .85), (2.79, .80), (1.57, .72), (4.71, .50), (.95, .52), (2.2, .50))): d = V(math.cos(a_), math.sin(a_), 0); pon(M, p - COLD*(.32 + .05*i), uni(COLD*.95 + d*.80), .095*(L/.8), L, rg, hu, None, punta=.5, aplana=.6)
