"""El dragón de la ulti para el juego: arte3d/monstruos/tigre_muay_thai/dragon.glb. Es uno solo; juego3d/materiales/dragon_ulti.gdshader lo pinta de fuego (Tigre) o de rayo (Pantera).

    python3 herramientas/muay_thai_dragon_juego.py [salida.glb]            escribe el modelo
    python3 herramientas/muay_thai_dragon_juego.py mira salida.jpg          lo dobla como lo dobla dragon_ulti.gd y lo pinta como el juego

Es el mismo de muay_thai_dragon.py con un hueso cada PASO bloques: el primero lleva la cabeza, «Mandibula» la abre, y los demás siguen el camino. No trae animaciones: las posturas las pone el juego.
En cada punto va lo que el sombreador necesita: UV = (dónde queda a lo largo del cuerpo, cuánto ondea) y COLOR = (calor en fuego, calor en rayo, qué parte es, su momento propio).
«Halo» es un tubo liso alrededor del cuerpo: hace de resplandor, porque en el celular no hay.
"""
import json, math, os, struct, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = os.path.dirname(AQUI)
import numpy as np
import muay_thai_dragon as DR
from muay_thai_dragon import ESCAMA, NUCLEO, PANZA, CRESTA, CUERNO, OJO, DIENTE, BOCA, MELENA, BIGOTE, GARRA, CARA, CALOR_F, CALOR_R, LARGO, GROSOR, cur, TAU
PASO, NUCA = .50, -.30; N_H = int(math.ceil((LARGO + 1.2)/PASO)) + 1          # huesos: el 0 en la nuca y los demás hacia la cola
FINO = .70
def datos(fino=FINO):
    """Los triángulos con lo que lleva cada esquina."""
    D = DR.Dragon(fino=fino); T, K, U = D.T.copy(), D.K, D.U; hoja = np.isin(K, (CRESTA, MELENA)); fijo = np.isin(K, (OJO, DIENTE, BOCA)); b = lambda C, f: np.where(hoja, ((.86 - .62*U**.85) if f else (.20 + .62*U**1.4)) + D.H, np.array([C[k] for k in range(12)])[K] + D.H*(1.0 if f else 1.15))
    col = np.stack([np.clip(b(CALOR_F, True)/1.3, 0, 1), np.clip(b(CALOR_R, False)/1.3, 0, 1), np.where(fijo, 1.0, np.where(hoja, .5, np.where(np.isin(K, (ESCAMA, CARA, CUERNO)), 0.0, .25))), D.fase/TAU], 1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-7; return dict(T=T[a], N=np.repeat(N[a][:, None], 3, 1), UV=np.stack([T[a][..., 2], D.F[a]], -1), C=np.repeat(col[a][:, None], 3, 1), Q=D.Q[a])
def halo(n=9, paso=.40):
    """Un tubo liso, más ancho que el cuerpo, con las normales suaves."""
    z = np.concatenate([[1.30, 1.10, .70, .20, -.35], np.arange(-.8, -LARGO - .9, -paso), [-LARGO - 1.0]]); r = np.array([.02, .42, .62, .86, .92] + [float(cur(GROSOR, -x))*1.75 + .20 for x in z[5:-1]] + [.02]); P = np.array([[(math.sin(TAU*j/n)*a, math.cos(TAU*j/n)*a + (.12 if i < 5 else .06), x) for j in range(n)] for i, (x, a) in enumerate(zip(z, r))]); N = np.array([[(math.sin(TAU*j/n), math.cos(TAU*j/n), 0) for j in range(n)] for _ in z]); T, M = [], []
    for i in range(len(z) - 1):
        for j in range(n): q = (j + 1) % n; [(T.append([P[a] for a in c]), M.append([N[a] for a in c])) for c in (((i, j), (i, q), (i + 1, q)), ((i, j), (i + 1, q), (i + 1, j)))]
    T, M = np.array(T), np.array(M); return dict(T=T, N=M, UV=np.stack([T[..., 2], np.zeros(T.shape[:2])], -1), C=np.tile([.5, .5, .25, 0.0], (len(T), 3, 1)), Q=np.full(len(T), 2))
def pesos(d):
    """Cada punto sigue a los dos huesos entre los que queda. La cabeza va dura y la mandíbula tiene el suyo (el último)."""
    z = d['T'][..., 2]; f = np.clip((NUCA - z)/PASO, 0, N_H - 1.001); i = np.floor(f).astype(int); w = f - i; J = np.stack([i, i + 1, 0*i, 0*i], -1); W = np.stack([1 - w, w, 0*w, 0*w], -1); m = d['Q'] == 1; J[m] = (N_H, 0, 0, 0); W[m] = (1, 0, 0, 0); return J.astype(np.uint8), W          # sin contar la raíz
def escribe(ruta=None):
    ruta = ruta or f'{RAIZ}/arte3d/monstruos/tigre_muay_thai/dragon.glb'; buf = bytearray(); bv, ac = [], []
    def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
        while len(buf) % 4: buf.append(0)
        bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        ac.append(d); return len(ac) - 1
    H = [f'D{i}' for i in range(N_H)] + ['Mandibula']; piv = [(0, 0, NUCA - PASO*i) for i in range(N_H)] + [(0, 0, 0)]; nodos = [dict(name='Dragon', children=list(range(1, N_H + 2)))] + [dict(name=n, translation=list(p)) for n, p in zip(H, piv)]; mallas = []; tri = {}
    for nom, d in (('Cuerpo', datos()), ('Halo', halo())):
        J, W = pesos(d); w8 = np.round(W*255).astype(np.uint8); w8[..., 0] = 255 - w8[..., 1:].sum(-1); c8 = np.round(np.clip(d['C'], 0, 1)*255).astype(np.uint8); F = lambda a: a.reshape(-1, a.shape[-1]); n = len(d['T'])*3; tri[nom] = len(d['T'])
        mallas.append(dict(name=nom, primitives=[dict(attributes=dict(POSITION=dato(F(d['T']).astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(F(d['N']).astype(np.float32), 'VEC3', 5126, 34962), TEXCOORD_0=dato(F(d['UV']).astype(np.float32), 'VEC2', 5126, 34962), COLOR_0=dato(F(c8), 'VEC4', 5121, 34962, norm=True), JOINTS_0=dato(F(np.where(w8 > 0, J + 1, 0).astype(np.uint8)), 'VEC4', 5121, 34962), WEIGHTS_0=dato(F(w8), 'VEC4', 5121, 34962, norm=True)),
                                                    indices=dato(np.arange(n, dtype=np.uint16 if n < 65536 else np.uint32), 'SCALAR', 5123 if n < 65536 else 5125, 34963))])); nodos.append(dict(name=nom, mesh=len(mallas) - 1, skin=0))
    ib = np.tile(np.eye(4, dtype=np.float32), (N_H + 2, 1, 1)); ib[1:, 3, :3] = -np.array(piv, np.float32); sk = dict(joints=list(range(N_H + 2)), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=0)
    while len(buf) % 4: buf.append(0)
    js = json.dumps(dict(asset=dict(version='2.0', generator='muay_thai_dragon_juego.py'), scene=0, scenes=[dict(nodes=[0, N_H + 2, N_H + 3])], nodes=nodos, meshes=mallas, skins=[sk], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))]), separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    print(ruta, os.path.getsize(ruta)//1024, 'KB', tri, 'huesos', N_H + 1)

# ------------------------------------------------------------------------------ para mirarlo sin el juego
#        calor   fuego (r, v, a)              rayo: los mismos de RAMPA, ya revelados: en el celular nada brilla más que el blanco
RAMPAS = dict(fuego=[(0, '#4a0b06'), (.12, '#7d1608'), (.26, '#c22f0a'), (.42, '#ee6412'), (.60, '#ff9a24'), (.80, '#ffc64a'), (1.0, '#ffe994'), (1.3, '#fffbe6')], rayo=[(0, '#0b1048'), (.12, '#13247e'), (.26, '#1a4bc4'), (.42, '#2a86f0'), (.60, '#58b8ff'), (.80, '#96dcff'), (1.0, '#d2f2ff'), (1.3, '#ffffff')])
def _lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])/255; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def rampa(cual, x): R = RAMPAS[cual]; C = np.array([_lin(c) for _, c in R]); return np.stack([np.interp(x, [a for a, _ in R], C[:, i]) for i in range(3)], -1)
def doblado(d, u, cab, t, boca, k):
    """Los puntos de una malla con los huesos sobre el camino de la ulti: lo mismo que hace dragon_ulti.gd."""
    Z = cab + (NUCA - PASO*np.arange(N_H))*k; P, X, Y, F = u.M(Z); M = np.tile(np.eye(4), (N_H + 1, 1, 1)); M[:N_H, :3, 0], M[:N_H, :3, 1], M[:N_H, :3, 2], M[:N_H, :3, 3] = X*k, Y*k, F*k, P; a = math.radians(boca); R = np.array([[1, 0, 0, 0], [0, math.cos(a), -math.sin(a), -.10], [0, math.sin(a), math.cos(a), -.02 - NUCA], [0, 0, 0, 1.0]]); M[N_H] = M[0] @ R
    IB = np.tile(np.eye(4), (N_H + 1, 1, 1)); IB[:N_H, 2, 3] = -(NUCA - PASO*np.arange(N_H)); S = M @ IB; J, W = pesos(d); T = d['T'].copy(); f = np.arctan2(T[..., 1], T[..., 0])*2; z, w = d['UV'][..., 0], d['UV'][..., 1]; T = T + w[..., None]*np.stack([np.sin(t*9 + z*3.1 + f)*.55, np.cos(t*8 + z*2.6 + f*1.3)*.60, 0*z], -1); return sum(W[..., q, None]*(np.einsum('nvij,nvj->nvi', S[J[..., q]][..., :3, :3], T) + S[J[..., q]][..., :3, 3]) for q in (0, 1))
def pinta(d, T, cual, t, ojo):
    z = d['UV'][:, 0, 0]; c = d['C'][:, 0]; q = c[:, 2]; r1 = np.sin(z*2.3 + t*13)*.5 + np.sin(z*5.1 + t*21)*.3 + np.sin(z*.9 + t*7)*.35; b = c[:, 0 if cual == 'fuego' else 1]*1.3 + r1*np.where(q > .8, 0, .11); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True)); v = np.asarray(ojo) - T.mean(1); v /= np.linalg.norm(v, axis=1, keepdims=True); b = b + np.where(q < .1, .34*(1 - np.abs((n*v).sum(1)))**2.2, 0) + .05*n[:, 1]; return rampa(cual, b)
def mira(salida, w=960, h=600):
    """Rasteriza a mano, sin luces: el juego lo dibuja con su color y nada más."""
    import cv2, muay_thai_ulti as U; D, H = datos(), halo(); I = []
    for cual, p0 in (('fuego', (0, 1.22, 1.5)), ('rayo', (0, 1.12, 1.3))):
        u = U.Ulti(cual, 0.0, None, p0, fino=.5)
        for t, ojo, foco in ((.42, (7.5, 2.6, 9.5), (0, 1.7, 4.2)), (1.55, (13.5, 1.5, 15), (0, 5.0, 8.6))):
            ojo, foco = np.array(ojo, float), np.array(foco, float); f = foco - ojo; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); up = np.cross(r, f); fo = h/2/math.tan(math.radians(21)); im = np.full((h, w, 3), _lin('#5f8f4e')) if t < 1 else np.full((h, w, 3), _lin('#8ec3ea')); T = doblado(D, u, u.cab(t), t, u.boca(t), u.k); T2 = doblado(H, u, u.cab(t), t, u.boca(t), u.k); C = pinta(D, T, cual, t, ojo)
            pr = lambda P: (lambda q: (np.stack([w/2 + (q @ r)/np.maximum(.05, q @ f)*fo, h/2 - (q @ up)/np.maximum(.05, q @ f)*fo], -1), q @ f))(P - ojo); xy, zz = pr(T); o = np.argsort(-zz.mean(1)); ok = (zz.min(1) > .1) & (T[..., 1].max(1) > 0)
            n = H['N']; J, W = pesos(H); xy2, z2 = pr(T2); lu = np.zeros((h, w), np.float32); nn = np.cross(T2[:, 1] - T2[:, 0], T2[:, 2] - T2[:, 0]); nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True)); v = ojo - T2.mean(1); v /= np.linalg.norm(v, axis=1, keepdims=True); fr = np.abs((nn*v).sum(1))**1.8
            for i in np.nonzero(z2.min(1) > .1)[0]: m = np.zeros((h, w), np.float32); x0, y0 = np.maximum(0, np.floor(xy2[i].min(0)).astype(int)); x1, y1 = np.minimum((w, h), np.ceil(xy2[i].max(0)).astype(int) + 1); x1 > x0 and y1 > y0 and (nn[i] @ v[i] > 0) and cv2.fillConvexPoly(lu, np.round(xy2[i]*8).astype(np.int32), float(fr[i]), cv2.LINE_8, 3)
            lu = cv2.GaussianBlur(lu, (0, 0), 5); im = im + lu[..., None]*(np.array([1.0, .30, .04]) if cual == 'fuego' else np.array([.08, .36, 1.0]))*.75; im = np.ascontiguousarray(im.astype(np.float32))
            for i in o:
                if ok[i]: cv2.fillConvexPoly(im, np.round(xy[i]*8).astype(np.int32), tuple(float(x) for x in C[i]), cv2.LINE_8, 3)
            I.append((np.where(im <= .0031308, im*12.92, 1.055*np.clip(im, 0, 1)**(1/2.4) - .055).clip(0, 1)*255).astype(np.uint8))
    cv2.imwrite(salida, np.vstack([np.hstack(I[:2]), np.hstack(I[2:])])[..., ::-1])
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'mira': mira(sys.argv[2])
    else: escribe(sys.argv[1] if len(sys.argv) > 1 else None)
