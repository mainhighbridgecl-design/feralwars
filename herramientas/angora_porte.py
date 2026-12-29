"""El porte del Angora.

El primer cuerpo era de bailarín, con las manos y las patas finas. Al lado de los demás se veía chico y flaco, y a Rober no le gustó (29-dic-2026). Aquí se lo hace grande y macizo sin tener
que dibujar todo de nuevo: cada hueso dice cuánto se ensancha y hacia dónde se corre, y el pelo y la ropa de las tres clases van con él.

    agranda(m, G)       con el modelo ya armado en sus medidas de antes (angora_vivo.armar). Mueve caras, pivotes, telas, pesos y ejes

Lo que sostiene la figura (tronco, brazos, piernas) crece a lo ancho y a lo hondo, no a lo alto: así las alturas de las animaciones siguen valiendo. Las cosas chicas y redondas de la ropa
(hebillas, gemas, estrellas, emblemas) se corren a su lugar nuevo y crecen parejas: estiradas de lado quedaban ovaladas.
"""
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from prismas import *
import angora as A

D3 = lambda x, y=None, z=None: np.diag((x, x if y is None else y, x if z is None else z)).astype(float)
TRONCO, CADERA, CUELLO = D3(1.32, 1, 1.25), D3(1.32, 1, 1.25), D3(1.32, 1, 1.25)
GOLA = D3(1.40, 1.08, 1.34)                                     # la melena del cuello, más grande todavía: es lo que lo hace imponente
CABEZA, CACHETE = .97, 1.05                                     # la cabeza casi no cambia; el pelo de los cachetes y la nuca, un poco más tupido
BRAZO, ANTE, MANO = 1.32, 1.34, 1.32
MUSLO, CANILLA, PIE = 1.23, 1.28, D3(1.32, 1.14, 1.26)
CINTURA = ((.70, .930), (.82, .905), (.93, .870), (1.02, .905), (1.14, .995), (1.24, 1.035))              # alto -> cuánto se angosta: espalda ancha y cintura recogida, si no parece un barril
COLA, ARMA, ARCO, ADORNO = 1.16, 1.16, 1.12, 1.14
CODO_ = V(.200, -.248, -.052)                                   # del hombro al codo y del codo a la muñeca: los brazos separados del cuerpo
MUNECA_ = V(.140, -.248, .118)
RODILLA, TOBILLO = V(.200, .474, .056), V(.216, .188, -.034)
NUEVO = {}                                                      # las medidas que quedan, para el esqueleto

def _gira(a, b):
    """El giro más corto que lleva la dirección a en la b."""
    a, b = uni(a), uni(b); v = np.cross(a, b); c = float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K/(1 + c)
def _hueso(O, F, N, F2, r):
    """El hueso que iba de O a F va ahora de N a F2, r veces más grueso."""
    a, L, L2 = uni(F - O), np.linalg.norm(F - O), np.linalg.norm(F2 - N); R = _gira(a, F2 - N); return O, N, R @ (np.eye(3)*r + np.outer(a, a)*(L2/L - r))
def cintura(P):
    a, b = zip(*CINTURA); k = np.interp(P[..., 1], a, b); return np.stack([P[..., 0]*k, P[..., 1], P[..., 2]*(1 + (k - 1)*.8)], -1)
def lleva_(q, x): O, N, M = q; return N + (np.asarray(x, float) - O) @ M.T

def mapas(m, G):
    """{pieza: (de dónde, a dónde, cuánto)}. La que no dice nada va con su madre."""
    P = {n: np.asarray(q['pivote'], float) for n, q in m.piezas.items()}; pa = {n: q['padre'] for n, q in m.piezas.items()}; Q = {}
    cad = (P['Cadera'], P['Cadera'], CADERA); Q['Cadera'] = cad; tor = Q['Torso'] = (P['Torso'], lleva_(cad, P['Torso']), TRONCO); Q['Pecho'] = tor; Q['Cuello'] = (P['Cuello'], lleva_(tor, P['Cuello']), CUELLO); cab = Q['Cabeza'] = (P['Cabeza'], lleva_(Q['Cuello'], P['Cabeza']), D3(CABEZA))
    for n in P:
        if n.startswith('Gola'): Q[n] = (V(0, 1.365, .005), lleva_(tor, V(0, 1.365, .005)), GOLA)
        elif n.startswith('Gorja'): Q[n] = (V(0, 1.498, .023), lleva_(Q['Cuello'], V(0, 1.498, .023)), GOLA)
        elif n.startswith(('Nuca', 'Patilla')): Q[n] = (A.HC, lleva_(cab, A.HC), D3(CABEZA*CACHETE*1.03, CABEZA, CABEZA*CACHETE))
    b0 = P['Cola0']; b1 = lleva_(cad, b0)
    for n in P:
        if n.startswith('Cola') and n[4:5] in tuple('E012345678'): Q[n] = (b0, b1, D3(COLA))
    for sg, l in ((1, 'D'), (-1, 'I')):
        s = V(sg, 1, 1); H, C, W, I_, R, K = (P[n + l] for n in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie')); H2 = cintura(lleva_(tor, H)); C2 = H2 + CODO_*s; W2 = C2 + MUNECA_*s; I2 = cintura(lleva_(cad, I_)); R2, K2 = RODILLA*s, TOBILLO*s
        Q['Hombro' + l] = tor; Q['Brazo' + l] = _hueso(H, C, H2, C2, BRAZO); Q['Antebrazo' + l] = _hueso(C, W, C2, W2, ANTE); Q['Mano' + l] = (W, W2, D3(MANO)); Q['Muslo' + l] = _hueso(I_, R, I2, R2, MUSLO); Q['Canilla' + l] = _hueso(R, K, R2, K2, CANILLA); Q['Pie' + l] = (K, K2, PIE)
    g, a, f, _ = G._ejes_arma(); Q['Mandoble'] = (g, lleva_(Q['ManoI'], g), D3(ARMA) + np.outer(a, a)*(1 - ARMA)); Q['Arco'] = (g, lleva_(Q['ManoI'], g), D3(ARCO))
    for n in G.efectos_de(m):
        if n.startswith('AlaLuz'): Q[n] = (P['Torso'], lleva_(cad, P['Torso']), D3(1.22))
        elif pa[n] == G.NOMBRE: Q[n] = (V(0, 0, 0), V(0, 0, 0), np.eye(3))
    Q[G.NOMBRE] = (V(0, 0, 0), V(0, 0, 0), np.eye(3))
    def de(n):
        if n not in Q: Q[n] = de(pa[n])
        return Q[n]
    for n in P: de(n)
    return Q

def _islas(P, cara, lim=.30):
    """Grupos de caras chicas que se tocan entre sí (una hebilla con su emblema, una gema con su engaste) dentro de una pieza. P: puntos; cara: de qué cara es cada uno. Devuelve, por punto, el
    número de su isla, o -1 si es parte de algo grande."""
    _, u = np.unique(np.round(P*2e4).astype(np.int64), axis=0, return_inverse=True); u = u.ravel(); n = u.max() + 1; ini = np.concatenate([[0], np.nonzero(np.diff(cara))[0] + 1]); prim = np.repeat(u[ini], np.diff(np.append(ini, len(u)))); K, c = connected_components(coo_matrix((np.ones(len(u)), (prim, u)), shape=(n, n)), directed=False); c = c[u]
    lo, hi = np.full((K, 3), 9.0), np.full((K, 3), -9.0); np.minimum.at(lo, c, P); np.maximum.at(hi, c, P); chica = np.linalg.norm(hi - lo, axis=1) < lim; ix = np.nonzero(chica)[0]
    if not len(ix): return np.full(len(P), -1)
    a, b = lo[ix] - .004, hi[ix] + .004; to = np.ones((len(ix), len(ix)), bool)
    for k in range(3): to &= (a[:, None, k] <= b[None, :, k]) & (b[:, None, k] >= a[None, :, k])
    _, g = connected_components(coo_matrix(to), directed=False); r = np.full(K, -1); r[ix] = g; lo2, hi2 = np.full((g.max() + 1, 3), 9.0), np.full((g.max() + 1, 3), -9.0); np.minimum.at(lo2, g, lo[ix]); np.maximum.at(hi2, g, hi[ix]); suelta = np.linalg.norm(hi2 - lo2, axis=1) >= lim*1.7; r[ix[suelta[g]]] = -1; return r[c]

def normales(P, ini, fin):
    """La normal de cada cara, por el método de Newell (sirve para cualquier polígono)."""
    N = np.zeros((len(ini), 3)); cara = np.repeat(np.arange(len(ini)), fin - ini); sig = np.arange(len(P)) + 1; sig[fin - 1] = ini; a, b = P, P[sig]
    for i, (j, k) in enumerate(((1, 2), (2, 0), (0, 1))): np.add.at(N[:, i], cara, (a[:, j] - b[:, j])*(a[:, k] + b[:, k]))
    return N/np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))

class _Es(tuple):
    def __contains__(s, x): return any(x is q for q in s)
def agranda(m, G):
    Q = mapas(m, G); TR = _Es((Q['Cadera'], Q['Torso'])); ropa = lambda mt: G.ranura_de(mt).split('_')[0] in G.RANURAS; PESOS = {}
    REDONDAS = ('Frasco', 'Vendas', 'Senuelo', 'Broche', 'PlumaB', 'Cordon', 'Carcaj', 'Hombro', 'Lucero', 'Campana', 'Brasa', 'Cristal', 'Chispazo')          # lo que cuelga o es un objeto: entero, parejo
    for n in m.orden:
        C_ = m.piezas[n]['caras']
        if not C_: continue
        P = np.concatenate([c[0] for c in C_]); la = np.array([len(c[0]) for c in C_]); fin = np.cumsum(la); ini = fin - la; N0 = np.array([c[1] for c in C_])
        if n in m.blandas: B, W = m.blandas[n](P); W = np.asarray(W, float); W = W/np.maximum(1e-9, W.sum(1, keepdims=True)); PESOS[n] = (list(B), W)
        else: B, W = [n], np.ones((len(P), 1))
        OO, NN, MM = (np.array([Q[b][k] for b in B], float) for k in range(3)); P2 = np.einsum('nb,bni->ni', W, np.stack([NN[k] + (P - OO[k]) @ MM[k].T for k in range(len(B))])); tw = W[:, [Q[b] in TR for b in B]].sum(1)[:, None]; P2 = P2 + (cintura(P2) - P2)*tw; esr = np.array([ropa(c[3]) for c in C_])
        if n.startswith(REDONDAS) and n[:7] not in ('HombroD', 'HombroI'): isl = np.zeros(len(P), int)
        elif esr.any() and n not in ('Mandoble',): pr = np.repeat(esr, la); isl = np.full(len(P), -1); isl[pr] = _islas(P[pr], np.repeat(np.arange(len(la)), la)[pr])
        else: isl = np.full(len(P), -1)
        for i in np.unique(isl[isl >= 0]):                                                                              # la isla se corre entera: su centro va donde le toca, su forma crece pareja
            k = isl == i; c = (P[k].min(0) + P[k].max(0))/2; w = W[k].mean(0); c2 = sum(w[j]*(NN[j] + MM[j] @ (c - OO[j])) for j in range(len(B))); c2 = c2 + (cintura(c2) - c2)*float(tw[k].mean()); M = sum(w[j]*MM[j] for j in range(len(B))); U_, S_, Vt = np.linalg.svd(M); P2[k] = c2 + (P[k] - c) @ (U_ @ Vt).T*min(1.24, float(np.prod(S_))**(1/3))
        N2 = normales(P2, ini, fin); Mi = np.linalg.inv(np.einsum('nb,bij->nij', W[ini], MM)); N1 = np.einsum('nji,nj->ni', Mi, N0); N2 *= np.where((N1*N2).sum(1) < 0, -1.0, 1.0)[:, None]
        for c, a, b, q in zip(C_, ini, fin, N2): c[0], c[1] = P2[a:b], q
        if n in PESOS: ar = cKDTree(P2); m.blandas[n] = (lambda X_, ar=ar, B=PESOS[n][0], W=W: (B, W[ar.query(np.asarray(X_, float))[1]]))
    viejo = {n: np.asarray(q['pivote'], float).copy() for n, q in m.piezas.items()}
    for n, q in m.piezas.items():
        if n not in m.blandas: x = lleva_(Q[n], viejo[n]); q['pivote'] = cintura(x) if Q[n] in TR else x
    # las telas: la misma grilla, en su forma nueva
    for nombre, K in G.TELAS.items():
        c = K['campo']; q = Q[c.agarre]; X0 = lleva_(q, np.asarray(K['X0'], float).reshape(-1, 3)).reshape(np.shape(K['X0'])); X0 = cintura(X0) if q in TR else X0; p = G.nueva_tela(nombre, X0, K); c2 = G.Campo(c.n, X0, c.filas, c.cols, c.agarre, anillo=c.anillo, tajo=c.tajo); c2.marcos = p.marcos(c.filas, c.cols, X0); K.update(plano=X0, X0=X0, agarre=X0[0].copy(), campo=c2)
        for f in c.filas[1:]:
            for k in c.cols: m.piezas[f'{c.n}{f}_{k}']['pivote'] = c2.marcos[f, k][0]
        if 'eje' in K: l = nombre[-1]; D, W_ = m.piezas['Antebrazo' + l]['pivote'], m.piezas['Mano' + l]['pivote']; d = uni(W_ - D); ce = X0[0].mean(0); s = float((ce - D) @ d); m.piezas['AroManga' + l]['pivote'] = ce; K.update(eje=D + d*s, s=s, c0=ce, radio=float(np.linalg.norm(X0[0] - ce, axis=1).mean()))
    for k in G.CADENAS.values(): k['punta'] = lleva_(Q['Cabeza'], k['punta'])
    for l, (c, n, s, u, R) in list(A.EJE_OJO.items()): A.EJE_OJO[l] = (lleva_(Q['Cabeza'], c), n, s, u, R*CABEZA)
    G.JUNTAS[:] = [lleva_(Q['Cola0'], x) for x in G.JUNTAS_0]; G.NUEVO.update(juntas=list(G.JUNTAS), agarre=lleva_(Q['ManoI'], G._ejes_arma()[0]), planta=PIE @ (A.PLANTA - A.TOBILLO), mano=MANO*A.KM, hombro=m.piezas['BrazoD']['pivote'].copy(), cabeza=(Q['Cabeza']), arco=ARCO, mapa=Q)
