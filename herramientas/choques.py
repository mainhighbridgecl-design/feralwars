"""Qué se mete dentro de qué: la espada en el cuerpo, los brazos en el pecho, la capa en la espalda. Sirve para cualquier personaje de prismas.py ya horneado.

    python3 herramientas/choques.py /tmp/gato.pkl maine_coon_vivo [--solo=Idle,Ataque1] [--ropa=superior] [--tira=Ataque1]

Cada pieza se llena de cubitos de 7 mm (adentro o afuera) y se le mide a cada cubito cuánto le falta para salir. Después, cuadro por cuadro, se pregunta por los
puntos de la otra pieza: cuánto se hundieron y dónde. Así se encuentran los choques de las 59 animaciones en un minuto, sin mirar una por una.
--tela=Manta dice por dónde asoma el cuerpo a través de una capa. La misma cuenta sirve para lo que pasa en el juego de verdad (mezclas entre animaciones, pegar mientras corre): --juego=poses.json, que escribe pruebas/maine_coon.gd.
"""
import ctypes, hashlib, json, os, subprocess, sys, tempfile, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A

H = .007                                                        # lado del cubito, en bloques
C = r"""
#include <math.h>
#include <string.h>
// suma, en cada columna de cubitos, por dónde entra y por dónde sale cada triángulo. eje: hacia dónde corren las columnas
void cruces(int nt, const float *T, const float *N, const float *o, float h, const int *n, int eje, short *W){
  int a=(eje+1)%3, b=(eje+2)%3; long s[3]={(long)n[1]*n[2], n[2], 1};
  for(int i=0;i<nt;i++){ const float *p=T+9*i; float g=N[3*i+eje]; if(fabsf(g)<1e-7f) continue; int sg=g>0?-1:1;
    float x[3],y[3],z[3]; for(int k=0;k<3;k++){ x[k]=(p[3*k+a]-o[a])/h; y[k]=(p[3*k+b]-o[b])/h; z[k]=(p[3*k+eje]-o[eje])/h; }
    float d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(d)<1e-9f) continue;
    float x0=fminf(x[0],fminf(x[1],x[2])),x1=fmaxf(x[0],fmaxf(x[1],x[2])),y0=fminf(y[0],fminf(y[1],y[2])),y1=fmaxf(y[0],fmaxf(y[1],y[2]));
    for(int u=(int)ceilf(x0);u<=(int)floorf(x1);u++){ if(u<0||u>=n[a]) continue; for(int v=(int)ceilf(y0);v<=(int)floorf(y1);v++){ if(v<0||v>=n[b]) continue;
      float l1=((u-x[0])*(y[2]-y[0])-(x[2]-x[0])*(v-y[0]))/d, l2=((x[1]-x[0])*(v-y[0])-(u-x[0])*(y[1]-y[0]))/d; if(l1<0||l2<0||l1+l2>1) continue;
      int k=(int)ceilf(z[0]+l1*(z[1]-z[0])+l2*(z[2]-z[0])); if(k<0) k=0; if(k>=n[eje]) continue; long q[3]; q[eje]=k; q[a]=u; q[b]=v; W[q[0]*s[0]+q[1]*s[1]+q[2]]+=sg; } } }
}
// para cada punto (ya en el marco de la pieza): cuánto está hundido; 0 si está afuera
void hondo(int np, const float *P, const double *R, const double *t, const float *o, float h, const int *n, const float *D, float *sal){
  long s0=(long)n[1]*n[2], s1=n[2];
  for(int i=0;i<np;i++){ const float *p=P+3*i; int q[3]; int ok=1;
    for(int k=0;k<3;k++){ double x=R[3*k]*p[0]+R[3*k+1]*p[1]+R[3*k+2]*p[2]+t[k]; double c=(x-o[k])/h+.5; if(c<0||c>=n[k]){ ok=0; break; } q[k]=(int)c; }
    sal[i]= ok? D[q[0]*s0+q[1]*s1+q[2]] : 0.f; }
}
"""
_L = None
def lib():
    global _L
    if _L is None:
        so = os.path.join(tempfile.gettempdir(), 'choques_%s.so' % hashlib.md5(C.encode()).hexdigest()[:10])
        if not os.path.exists(so): c = so[:-3] + '.c'; open(c, 'w').write(C); subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', so, c, '-lm'], check=True)
        _L = ctypes.CDLL(so)
        _L.cruces.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_float, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        _L.hondo.argtypes = [ctypes.c_int] + [ctypes.c_void_p]*4 + [ctypes.c_float] + [ctypes.c_void_p]*3
    return _L


def tris(caras):
    """Triángulos y normales de una lista de caras."""
    T, N = [], []
    for f in caras:
        for a in range(1, len(f[0]) - 1): T.append((f[0][0], f[0][a], f[0][a + 1])); N.append(f[1])
    return np.ascontiguousarray(np.array(T, np.float32).reshape(-1, 3, 3)), np.ascontiguousarray(np.array(N, np.float32).reshape(-1, 3))


class Bulto:
    """Lo macizo de una pieza: una caja de cubitos con lo hundido que está cada uno."""
    def __init__(s, T, N, pv, h=H):
        from scipy.ndimage import distance_transform_edt
        T = T - np.asarray(pv, np.float32); a, b = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); s.o = np.ascontiguousarray((a - 2.37*h).astype(np.float32)); s.n = np.ascontiguousarray((np.ceil((b - a)/h) + 5).astype(np.int32)); s.h = h; L = lib(); voto = np.zeros(tuple(s.n), np.int8); T = np.ascontiguousarray(T)
        for e in range(3):
            W = np.zeros(tuple(s.n), np.int16); L.cruces(len(T), T.ctypes.data, N.ctypes.data, s.o.ctypes.data, h, s.n.ctypes.data, e, W.ctypes.data); w = np.cumsum(W, axis=e); fin = np.take(w, [-1], axis=e); w = np.where(fin != 0, 0, w); voto += (w > 0)
        s.D = np.ascontiguousarray((distance_transform_edt(voto >= 2)*h).astype(np.float32)); s.c, s.r = (a + b)/2, float(np.linalg.norm(b - a)/2)
    def hondo(s, P, R, t):
        """P: puntos en otro marco; R, t: cómo pasar de ese marco al de esta pieza."""
        sal = np.zeros(len(P), np.float32); R, t = np.ascontiguousarray(R, np.float64), np.ascontiguousarray(t, np.float64); lib().hondo(len(P), P.ctypes.data, R.ctypes.data, t.ctypes.data, s.o.ctypes.data, s.h, s.n.ctypes.data, s.D.ctypes.data, sal.ctypes.data); return sal


def puesta(ropa):
    """Qué ranuras se ven con esa ropa (superior, epico, legendario, '' = nada puesto)."""
    R = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma'); return {'', 'var_ojos_0'} | (set(R) | {f'{r}_{ropa}' for r in R} if ropa else {'sin_' + r for r in R} | {'arma'})          # var_ojos_0: los ojos con que nacen los perros

def muestras(caras, pv, paso=.016):
    """Puntos repartidos por la superficie de una pieza, en su marco."""
    T, _ = tris(caras); P = [T.reshape(-1, 3)]
    for t in T:
        a = np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0]))/2; n = int(min(12, np.ceil(np.sqrt(2*a)/paso)))
        if n > 1: P.append(np.array([t[0] + (t[1] - t[0])*(i + .33)/n + (t[2] - t[0])*(j + .33)/n for i in range(n) for j in range(n - i)], np.float32))
    P = np.concatenate(P); q = np.unique(np.round(P/(paso*.6)).astype(np.int32), axis=0, return_index=True)[1]; return np.ascontiguousarray((P[q] - np.asarray(pv, np.float32)).astype(np.float32))


class Choques:
    def __init__(s, m, ropa='superior', macizas=None):
        s.m = m; va = puesta(ropa); s.caras = {n: [f for f in q['caras'] if (f[3].split('|')[1] if '|' in f[3] else '') in va] for n, q in m.piezas.items()}; s.B, s.Q, s.te = {}, {}, {}; s.pv = {n: np.asarray(q['pivote'], float) for n, q in m.piezas.items()}; s.pa = {n: q['padre'] for n, q in m.piezas.items()}
        s.vis = [n for n in m.orden if m.piezas[n]['escala'] > .5]
    def bulto(s, n):
        if n not in s.B: T, N = tris(s.caras[n]); s.B[n] = Bulto(T, N, s.pv[n]) if len(T) else None
        return s.B[n]
    def puntos(s, n):
        if n not in s.Q: s.Q[n] = muestras(s.caras[n], s.pv[n]) if s.caras[n] else np.zeros((0, 3), np.float32)
        return s.Q[n]
    def mundo(s, p):
        """Giro (con escala) y lugar de cada pieza a la vista en la pose p."""
        W, X = {}, {}
        for n in s.m.orden:
            q = p.get(n, {}); a = s.pa[n]; e = q.get('s', s.m.piezas[n]['escala']); R = np.asarray(q.get('r', np.eye(3)), float)*np.asarray(e, float); d = s.pv[n] - (s.pv[a] if a else 0) + np.asarray(q.get('t', (0, 0, 0)), float)
            if a: W[n], X[n] = W[a] @ R, X[a] + W[a] @ d
            else: W[n], X[n] = R, d
        return W, X
    def tela(s, n, W, X):
        """Los puntos de una pieza blanda (capa, moño) en el mundo, con sus huesos ya movidos."""
        if n not in s.te:
            P = muestras(s.caras[n], (0, 0, 0), .02); B, w = s.m.blandas[n](np.asarray(P, float)/s.m.escala); s.te[n] = (P, list(B), np.asarray(w, float))
        P, B, w = s.te[n]; r = np.zeros((len(P), 3))
        for k, b in enumerate(B):
            q = w[:, k] > 1e-4
            if q.any(): r[q] += w[q, k:k + 1]*((P[q] - s.pv[b]) @ W[b].T + X[b])
        return r/np.maximum(1e-9, w.sum(1, keepdims=True))
    def tapa(s, n, en, W, X):
        """Cuánto del cuerpo asoma a través de una tela: [(hondura, puntos, pieza)]."""
        P = s.tela(n, W, X).astype(np.float32); sal = []
        for b in en:
            B = s.bulto(b)
            if B is None or b not in W: continue
            Ri = np.linalg.inv(W[b]); d = B.hondo(np.ascontiguousarray(P), Ri, Ri @ -X[b])
            if d.max() > .004: sal.append((float(d.max()), int((d > .010).sum()), b))
        return sorted(sal, reverse=True)
    def cruza(s, a, b, W, X, cuales=None):
        """Cuánto se hunde cada punto de la pieza a en la pieza b."""
        B = s.bulto(b); P = s.puntos(a) if cuales is None else cuales
        if B is None or not len(P): return np.zeros(len(P), np.float32)
        Ri = np.linalg.inv(W[b])
        if cuales is None and np.linalg.norm(Ri @ (X[a] - X[b]) - B.c) > B.r + np.abs(P).max()*1.8: return np.zeros(len(P), np.float32)
        return B.hondo(P, Ri @ W[a], Ri @ (X[a] - X[b]))


# qué se mira: (nombre, piezas que entran, piezas en las que no tienen que entrar, cuánto se perdona en metros)
TRONCO = ['Torso', 'Pecho', 'Peto', 'Cadera', 'Cinto']; CABEZA = ['Cabeza', 'HocicoD', 'HocicoI', 'Mandibula', 'OrejaD', 'OrejaI', 'Copete', 'Nariz']; PELO = [f'{a}{k}' for a in ('Gola', 'Gorja') for k in range(8)] + [f'Nuca{a}{k}' for a in 'AB' for k in range(5)] + ['PatillaD', 'PatillaI', 'PatillaBD', 'PatillaBI']
def brazo(l): return ['Brazo' + l, 'Antebrazo' + l, 'Hombrera' + l, 'Mano' + l, 'Dedos' + l]
def pierna(l): return ['Muslo' + l, 'Canilla' + l, 'Rodillera' + l, 'Pie' + l, 'Garra' + l]
COLA = [f'Cola{i}' for i in range(9)]; FALDA = [f'Faldon{i}' for i in range(6)] + ['Tabardo', 'Ovillo', 'Bolsa']
PARES = [('espada en el tronco', ['Mandoble'], TRONCO, .004), ('espada en la cabeza', ['Mandoble'], CABEZA, .004), ('espada en la hombrera', ['Mandoble'], ['HombreraD', 'HombreraI'], .012), ('espada en los brazos', ['Mandoble'], ['BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI'], .006),
         ('espada en las piernas', ['Mandoble'], pierna('D') + pierna('I'), .004), ('espada en la falda', ['Mandoble'], FALDA, .010), ('espada en la cola', ['Mandoble'], COLA, .030), ('espada en la melena', ['Mandoble'], PELO, .030),
         ('mano izquierda en el cuerpo', ['ManoD', 'DedosD', 'PuntasD', 'PulgarD'], TRONCO + CABEZA + pierna('D') + pierna('I') + ['HombreraI', 'BrazoI', 'AntebrazoI'], .018), ('mano derecha en el cuerpo', ['ManoI', 'DedosI', 'PuntasI', 'PulgarI'], TRONCO + CABEZA + pierna('D') + pierna('I') + ['HombreraD', 'BrazoD', 'AntebrazoD'], .018),
         ('antebrazo izquierdo en el cuerpo', ['AntebrazoD'], TRONCO + CABEZA + pierna('D') + pierna('I') + ['AntebrazoI', 'HombreraI'], .022), ('antebrazo derecho en el cuerpo', ['AntebrazoI'], TRONCO + CABEZA + pierna('D') + pierna('I') + ['HombreraD'], .022),
         ('hombrera en la cabeza', ['HombreraD', 'HombreraI'], CABEZA, .015), ('una pierna en la otra', pierna('D'), pierna('I'), .018), ('cola en las piernas', COLA[2:], pierna('D') + pierna('I') + brazo('D') + TRONCO, .050)]

EN_EL_PISO = [n for l in 'DI' for n in ('Pie' + l, 'Garra' + l, 'Canilla' + l, 'Rodillera' + l, 'Mano' + l, 'Dedos' + l)] + COLA + ['Cadera', 'Torso', 'Cabeza']
def bajo_el_piso(ch, W, X):
    """Lo que se hunde en el suelo: [(cuánto, pieza)]."""
    sal = []
    for n in EN_EL_PISO:
        if n not in W: continue
        P = ch.puntos(n)
        if len(P): y = float((P @ W[n][1]).min() + X[n][1]); sal.append((-y, n))
    return max(sal, default=(0, ''))

def medir(ch, W, X, pares=PARES):
    """[(nombre, hondura, cuántos puntos, de qué pieza, en qué pieza, lugar)] de un cuadro."""
    sal = []
    for nom, A_, B_, perd in pares:
        mejor = None; n = 0
        for a in A_:
            if a not in W: continue
            P = ch.puntos(a); d_ = np.zeros(len(P), np.float32); q_ = np.zeros(len(P), np.int32)
            for j, b in enumerate(B_):
                if b not in W: continue
                d = ch.cruza(a, b, W, X); m = d > d_; d_[m] = d[m]; q_[m] = j
            k = int(d_.argmax()) if len(d_) else 0; n += int((d_ > perd).sum())
            if len(d_) and d_[k] > perd and (mejor is None or d_[k] > mejor[0]): mejor = (float(d_[k]), a, B_[q_[k]], X[a] + W[a] @ P[k])
        if mejor: sal.append((nom, mejor[0], n, mejor[1], mejor[2], mejor[3]))
    return sal


def repaso(ch, clips, pares=PARES, fps=None):
    """{clip: {par: [(segundo, hondura, puntos, pieza, pieza)]}}"""
    R = {}
    for nombre, T, pose, f0 in clips:
        k = max(2, int(round(T*(fps or min(30, f0))))); r = {}
        for i in range(k + 1):
            t = T*i/k; W, X = ch.mundo(pose(t))
            for nom, d, n, a, b, x in medir(ch, W, X, pares): r.setdefault(nom, []).append((round(t, 3), round(d, 3), n, a, b))
        R[nombre.replace('_loop', '')] = r
    return R


def resumen(R, minimo=.0):
    for c, r in R.items():
        for nom, L in sorted(r.items(), key=lambda q: -max(x[1] for x in q[1])):
            p = max(L, key=lambda q: q[1])
            if p[1] > minimo: print(f'{c:16s} {nom:34s} {p[1]*100:5.1f} cm  a los {p[0]:.2f} s ({p[3]} en {p[4]}, {p[2]} puntos)   {len(L)} cuadros, de {L[0][0]:.2f} a {L[-1][0]:.2f}')


def juego(ch, ruta, pares=PARES):
    """Lo mismo, pero con lo que pasó de verdad en el juego (pruebas/maine_coon.gd con POSES=ruta)."""
    g = json.load(open(ruta + '.json')); H = g['huesos']; L = g['cuadros']; M = np.fromfile(ruta, np.float32).reshape(len(L), len(H), 3, 4).astype(float); ix = {n: i for i, n in enumerate(H)}; R = {}; m = ch.m
    for k, (nota, clip, t, piernas, arma) in enumerate(L):
        W, X = {}, {}
        for n in m.orden:
            if n in ix: W[n], X[n] = M[k, ix[n], :, :3], M[k, ix[n], :, 3]
            else: a = ch.pa[n]; W[n], X[n] = W[a], X[a] + W[a] @ (ch.pv[n] - ch.pv[a])                             # la pieza que se fundió con su madre
        for nom, d, n_, a, b, x in medir(ch, W, X, pares):
            if a == 'Mandoble' and not arma: continue
            R.setdefault((nota, clip + ('+piernas' if piernas else '')), {}).setdefault(nom, []).append((k, d, n_, a, b, t))
        h, n = bajo_el_piso(ch, W, X)
        if h > .02 and not clip.startswith(('Monta', 'Aire', 'Salto')): R.setdefault((nota, clip + ('+piernas' if piernas else '')), {}).setdefault('bajo el piso', []).append((k, h, 1, n, 'piso', t))
    return R, L

if __name__ == '__main__':
    op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}; ar = [a for a in sys.argv[1:] if not a.startswith('--')]; t0 = time.time()
    m = A.cargar(ar[0], ar[1]); ch = Choques(m, op.get('ropa', 'superior')); so = op['solo'].split(',') if 'solo' in op else None
    if 'juego' in op:
        R, L = juego(ch, op['juego']); tot = {}
        for (nota, clip), r in R.items():
            z = [(max(v, key=lambda q: q[1]), nom, sum(q[1] > .02 for q in v)) for nom, v in r.items()]; z = [q for q in z if q[0][1] >= float(op.get('minimo', .03))]
            if z: print('%-34s %-22s' % (nota, clip), ' | '.join('%s %.1f cm (%s-%s, %.2f s) x%d' % (nom.replace('espada en ', 'E:').replace(' en el cuerpo', ''), p[1]*100, p[3], p[4], p[5], k) for p, nom, k in sorted(z, key=lambda q: -q[0][1])))
        mal = {k for r in R.values() for nom, v in r.items() if nom.startswith('espada') for k, d, *_ in v if d > .02}; mal2 = {k for r in R.values() for nom, v in r.items() if not nom.startswith(('espada', 'hombrera', 'cola')) for k, d, *_ in v if d > .03}; print('%d cuadros; con la espada adentro de algo (más de 2 cm): %d; con un brazo o una pierna adentro (más de 3 cm): %d. %.0f s' % (len(L), len(mal), len(mal2), time.time() - t0)); sys.exit()
    if 'tela' in op:                                             # --tela=Manta: por dónde asoma el cuerpo a través de la capa. Cuenta puntos y no hondura: una chapa fina la cruza entera con 1 cm
        EN = [n for n in ch.vis if n != op['tela'] and not n.startswith(('Hombr', 'Gola', 'Gorja', 'Nuca', 'Patilla', 'Nudo'))]; tot = 0
        for nom, T, pose, _ in m.clips:
            if so and nom.replace('_loop', '') not in so: continue
            k = int(round(T*(20 if T < 1.5 else 10))); d = {}; mal = 0
            for i in range(k + 1):
                W, X = ch.mundo(pose(T*i/k)); s_ = 0
                for h, q, b in ch.tapa(op['tela'], EN, W, X):
                    if h > .010: d.setdefault(b, []).append((q, h, T*i/k)); s_ += q
                mal += s_ > 25
            tot += mal; print('%-18s %3d/%-3d ' % (nom.replace('_loop', ''), mal, k + 1), ' | '.join('%s %d puntos, %.1f cm (%.2f s) x%d' % (b, *(max(v)[0], max(v)[1]*100, max(v)[2]), len(v)) for b, v in sorted(d.items(), key=lambda q: -max(q[1])[0])[:4] if max(v)[0] > 8) or 'limpia', flush=True)
        print('%d cuadros con algo a la vista. %.0f s' % (tot, time.time() - t0)); sys.exit()
    R = repaso(ch, [c for c in m.clips if so is None or c[0].replace('_loop', '') in so]); resumen(R); print('%.0f s' % (time.time() - t0))
    if 'json' in op: json.dump(R, open(op['json'], 'w'))
