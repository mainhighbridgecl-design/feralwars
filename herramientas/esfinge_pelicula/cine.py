"""cine.py: el estudio de la película del Esfinge, sin Godot. Dobla cada modelo por sus huesos, pone los hechizos y saca la foto con luces, sombras, brillo y velos.

Actor(quien)            él o ella ya horneados (piel_*.npz y H_*.pkl, los escribe hornea.py)
Mob(ruta)               un monstruo del juego, leído de su modelo.glb, con sus propias animaciones
Hechizos()              las mallas de esfinge_hechizos.py
toma(...)               la foto
"""
import ctypes, hashlib, json, math, os, pickle, struct, subprocess, sys, tempfile
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, HERR + '/esfinge_boceto']
import foto as F
from prismas import rgb, V
DATOS = os.environ.get('ESF_DATOS', '/tmp/ev')
_C = r'''
#include <math.h>
#include <string.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
/* dobla n puntos: P (reposo), B y W (6 huesos y pesos), M: matrices 3x4 por hueso */
void dobla(int n,const float*P,const short*B,const float*W,const float*M,float*o){
  for(int i=0;i<n;i++){ const float*p=P+i*3; float r[3]={0,0,0}; for(int k=0;k<6;k++){ float w=W[i*6+k]; if(w<=0) continue; const float*m=M+B[i*6+k]*12; for(int j=0;j<3;j++) r[j]+=w*(m[j*4]*p[0]+m[j*4+1]*p[1]+m[j*4+2]*p[2]+m[j*4+3]); } o[i*3]=r[0];o[i*3+1]=r[1];o[i*3+2]=r[2]; } }
#define CAJA(W_,H_) float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; \
  int x0=(int)mx(0,floorf(mn(v[0],mn(v[3],v[6])))),x1=(int)mn(W_-1,ceilf(mx(v[0],mx(v[3],v[6])))),y0=(int)mx(0,floorf(mn(v[1],mn(v[4],v[7])))),y1=(int)mn(H_-1,ceilf(mx(v[1],mx(v[4],v[7])))); \
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue;
/* velos: ya ordenados de atras hacia adelante. Q: pixeles y 1/z; c: color por vertice; al: cuanto tapa (0 = se suma) */
void velos(int W,int H,int n,const float*P,const float*c_,const float*al,const float*IZ,float*o,float*em){ for(int t=0;t<n;t++){ const float*v=P+t*9; if(v[2]<=0||v[5]<=0||v[8]<=0) continue; const float*k=c_+t*9; float A=al[t]; CAJA(W,H) float z=a*v[2]+b*v[5]+c*v[8]; float zz=IZ[y*W+x]; if(z<=zz) continue; float s=zz>0?mn(1,(1/zz-1/z)/.12f):1; float*g=o+(y*W+x)*3,*e=em+(y*W+x)*3; for(int j=0;j<3;j++){ float q=a*k[j]+b*k[3+j]+c*k[6+j]; g[j]=g[j]*(1-A*s)+q*s*(A>0?A:1); e[j]=e[j]*(1-A*s)+q*s*(A>0?A*.5f:.35f); } } } }
'''
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'cine_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f'{f}.{os.getpid()}', f + '.c', '-lm'], check=True); os.replace(f'{f}.{os.getpid()}', f + '.so')
        L = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int; L.dobla.argtypes = [i] + [p]*5; L.velos.argtypes = [i, i, i] + [p]*6; _lib.x = L
    return _lib.x
_lib.x = None
f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32)); pt = lambda a: a.ctypes.data
def ry_(g): a = math.radians(g); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])

# ------------------------------------------------------------------------------ mezclar poses
def _cuat(R):
    m = R; t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0: s = math.sqrt(t + 1)*2; return np.array([(m[2, 1] - m[1, 2])/s, (m[0, 2] - m[2, 0])/s, (m[1, 0] - m[0, 1])/s, s/4])
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k]))*2; q = np.zeros(4); q[i] = s/4; q[j] = (m[j, i] + m[i, j])/s; q[k] = (m[k, i] + m[i, k])/s; q[3] = (m[k, j] - m[j, k])/s; return q
def _giro(q): x, y, z, w = q/np.linalg.norm(q); return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
_I = np.eye(3)
def mezcla(a, b, k, esc):
    if k <= 0: return a
    if k >= 1: return b
    r = {}
    for n in a.keys() | b.keys():
        p, q = a.get(n, {}), b.get(n, {}); s0, s1 = p.get('s', esc[n]), q.get('s', esc[n]); m0, m1 = float(np.max(s0)), float(np.max(s1)); o = {}
        if m0 < .01 and m1 >= .01: r[n] = q if k > .5 else p; continue                                                  # un efecto no viaja de una pose a la otra
        if m1 < .01 and m0 >= .01: r[n] = p if k < .5 else q; continue
        A, B = _cuat(np.asarray(p.get('r', _I), float)), _cuat(np.asarray(q.get('r', _I), float)); B = B if A @ B >= 0 else -B; o['r'] = _giro(A*(1 - k) + B*k); o['t'] = np.asarray(p.get('t', (0, 0, 0)), float)*(1 - k) + np.asarray(q.get('t', (0, 0, 0)), float)*k; o['s'] = np.asarray(s0, float)*(1 - k) + np.asarray(s1, float)*k; r[n] = o
    return r
RAN = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')
def puesta(ropa, arma=True):
    """'superior', 'epico', 'legendario', '' = nada; o una lista de ranuras sueltas."""
    if isinstance(ropa, (list, tuple, set)): on = set(ropa); return {''} | on | {'sin_' + r for r in RAN if r not in on}
    on = set(RAN) if ropa else set(); return {''} | on | {'sin_' + r for r in RAN if r not in on} | ({f'{r}_{ropa}' for r in RAN} if ropa in ('epico', 'legendario') else set())
TINTAS = (V(1.0, .28, .03), V(.20, .72, 1.0), V(1.0, .80, .22))
class Actor:
    ALTO = dict(el=2.0/(2.4300*.78), ella=1.9/(2.4714*.78))
    def __init__(s, q, esc=None):
        z = np.load(f'{DATOS}/piel_{q}.npz'); s.q, s.T, s.C, s.E, s.M, s.R, s.B, s.W = q, z['T'], z['C'], z['E'], z['M'], z['R'], z['B'], z['W']; s.RA = [str(x) for x in z['RA']]; s.hu = [str(x) for x in z['hu']]; s.pa, s.pv, s.es = z['pa'], z['pv'].astype(float), z['es']; s.ix = {n: i for i, n in enumerate(s.hu)}; s.escd = {n: float(e) for n, e in zip(s.hu, s.es)}
        s.H = pickle.load(open(f'{DATOS}/H_{q}.pkl', 'rb')); s.H = {n.replace('_loop', ''): (T, fps, P, n.endswith('_loop')) for n, (T, fps, P) in s.H.items()}; s.esc = esc or s.ALTO[q]; s.d = s.pv - np.where((s.pa >= 0)[:, None], s.pv[np.maximum(0, s.pa)], 0); s.cache = {}
        s.tinta = z['TI'] if 'TI' in z.files else None; s.colores = {}
    def largo(s, c): return s.H[c][0]
    def pose(s, c, t):
        T, fps, P, bu = s.H[c]; k = len(P) - 1; t = t % T if bu else min(T, max(0, t)); u = t/T*k; i = min(k - 1, int(u)); f = u - i
        return P[i] if f < .02 else P[i + 1] if f > .98 else mezcla(P[i], P[i + 1], f, s.escd)
    def huesos(s, p):
        n = len(s.hu); W, X, E = np.zeros((n, 3, 3)), np.zeros((n, 3)), np.ones((n, 3))
        for i, nm in enumerate(s.hu):
            q = p.get(nm); a = s.pa[i]
            if q is None: R, d = _I*s.es[i], s.d[i]
            else: e = q.get('s', s.es[i]); R = np.asarray(q.get('r', _I), float)*np.asarray(e, float); t = q.get('t'); d = s.d[i] if t is None else s.d[i] + t
            if a >= 0: W[i], X[i] = W[a] @ R, X[a] + W[a] @ d
            else: W[i], X[i] = R, d
        return W, X
    def caras(s, ropa, arma=True):
        k = repr(ropa)
        if k not in s.cache: va = puesta(ropa); s.cache[k] = np.isin(s.R, [i for i, r in enumerate(s.RA) if r in va])
        return s.cache[k]
    def color(s, ropa):
        """Los colores de cada rareza, con la misma cuenta que hará el sombreador del juego (esfinge_juego.pinta)."""
        k = ropa if ropa in ('normal', 'epico', 'legendario') else ''
        if not k: return s.C
        if k not in s.colores:
            import esfinge_juego as J; z = np.load(f'{DATOS}/piel_{s.q}.npz'); r, C, cl, _ = J.papeles(z); c = J.pinta(r, C, cl, J.RAREZAS[s.q][k]); li = np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4); s.colores[k] = np.where((r > 0)[:, None], li, s.C).astype(np.float32)
        return s.colores[k]
    def elegido(s, tono):
        """Los colores que eligió el jugador (esfinge_tonos): (color, luz, tinta)."""
        k = 't' + repr(sorted(tono.items()))
        if k not in s.colores:
            import esfinge_juego as J, esfinge_tonos as TO
            if not hasattr(s, 'zt'): s.zt = dict(np.load(f'{DATOS}/piel_{s.q}.npz')); n = np.array([str(x) for x in s.zt['hu']])[s.zt['PZ']]; s.zt['nariz'] = n == 'Nariz'; s.zt['ceja'] = np.char.startswith(n, 'Ceja'); s.clt = TO.clases(s.zt, J.RANURAS)
            s.colores[k] = TO.colorea(s.zt, s.clt, s.E, **tono)
        return s.colores[k]
    def tris(s, p, ropa='superior', x=(0, 0, 0), giro=0.0, brillo=1.0, alza=0.0, tono=None):
        """Los triángulos ya doblados y puestos en su lugar; deja en s.lug el marco para saber dónde quedó cada cosa."""
        W, X = s.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, s.pv); s.W_, s.X_ = W, X; s.Rg, s.x = ry_(giro)*s.esc, np.asarray(x, float) + V(0, alza, 0)
        ve = s.caras(ropa); viva = np.abs(W).max((1, 2)) > .01; ve = ve & viva[s.B[::3, 0]]; q = np.nonzero(ve)[0]; v = (q[:, None]*3 + np.arange(3)).ravel(); P, B, w = f32(s.T.reshape(-1, 3)[v]), np.ascontiguousarray(s.B[v]), f32(s.W[v]); o = np.zeros_like(P); Mf = f32(M); _lib().dobla(len(P), pt(P), pt(B), pt(w), pt(Mf), pt(o)); T = (o @ s.Rg.T + s.x).astype(np.float32).reshape(-1, 3, 3); E = s.E[q]; Ct, Et, tt = s.elegido(tono) if tono else (None, None, None); E = Et[q] if tono else E
        if s.tinta is not None:
            tv = (tt if tono else s.tinta)[q]; br = [float(np.max(W[s.ix['Brillo' + l]][0])) if 'Brillo' + l in s.ix else 0 for l in 'FHR']
            if max(br) > .02: E = E + tv[:, None]*sum(np.float32(c*b*1.15) for c, b in zip(TINTAS, br))
        C = s.color(ropa if isinstance(ropa, str) else '')
        if tono: C = np.where((s.clt[0] > 0)[:, None], Ct, C)
        return (T, C[q]*brillo, E*brillo if brillo != 1 else E, s.M[q])
    def en(s, hueso, d=(0, 0, 0)): i = s.ix[hueso]; return (s.X_[i] + s.W_[i] @ np.asarray(d, float)) @ s.Rg.T + s.x
    def fuera(s, p): return p @ np.linalg.inv(s.Rg).T - s.x                                                             # (para depurar)

# ------------------------------------------------------------------------------ los monstruos del juego
class Mob:
    def __init__(s, ruta, malla='Piel', tono=1.0):
        b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); Bn = b[28 + n:]; s.j = j
        def acc(i):
            a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride')
            q = np.frombuffer(Bn, t, a['count']*k, o).reshape(-1, k) if st in (None, k*np.dtype(t).itemsize) else np.lib.stride_tricks.as_strided(np.frombuffer(Bn, t, offset=o)[:1], (a['count'], k), (st, np.dtype(t).itemsize)).copy()
            return q.astype(np.float32)/{np.uint16: 65535, np.uint8: 255, np.int16: 32767, np.int8: 127}[t] if a.get('normalized') else q
        s.no = j['nodes']; s.pad = {c: i for i, q in enumerate(s.no) for c in q.get('children', [])}; T, C, J, Wt, A = [], [], [], [], []; sk = j['skins'][0]; s.jo = sk['joints']; s.ib = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        for m in j['meshes']:
            if m['name'] not in ((malla,) if isinstance(malla, str) else malla): continue
            for p in m['primitives']:
                a = p['attributes']; P = acc(a['POSITION']); I = acc(p['indices']).reshape(-1).astype(int); c = acc(a['COLOR_0']); c = c if c.max() <= 1.001 else c/255; T.append(P[I]); C.append(c[I]); J.append(acc(a['JOINTS_0'])[I].astype(np.int16)); w = acc(a['WEIGHTS_0'])[I]; Wt.append(w/np.maximum(1e-6, w.sum(1, keepdims=True)))
        T, C, J, Wt = (np.concatenate(q) for q in (T, C, J, Wt)); s.T = f32(T); s.J = np.ascontiguousarray(np.hstack([J, np.zeros((len(J), 2), np.int16)])); s.W = f32(np.hstack([Wt, np.zeros((len(Wt), 2), np.float32)])); c = C.reshape(-1, 3, 4).mean(1); li = np.where(c[:, :3] <= .04045, c[:, :3]/12.92, ((c[:, :3] + .055)/1.055)**2.4); al = c[:, 3]; br = al < .56; s.C = (np.where(br[:, None], .05, li)*tono).astype(np.float32); s.E = np.where(br[:, None], li*(al/.4)[:, None], 0).astype(np.float32); s.M = ((al > .7) & (al < .9)).astype(np.float32); s.an = {}
        for a in j['animations']:
            ch = {}; 
            for c_ in a['channels']: sa = a['samplers'][c_['sampler']]; ch[(c_['target']['node'], c_['target']['path'])] = (acc(sa['input']).ravel(), acc(sa['output']).astype(float))
            s.an[a['name'].replace('_loop', '')] = (max(float(q[0][-1]) for q in ch.values()), ch, a['name'].endswith('_loop'))
        s.base = {(i, k): np.array(q.get(k2, d), float) for i, q in enumerate(s.no) for k, k2, d in (('translation', 'translation', (0, 0, 0)), ('rotation', 'rotation', (0, 0, 0, 1)), ('scale', 'scale', (1, 1, 1)))}; s.ord = []
        def baja(i): s.ord.append(i); [baja(c) for c in s.no[i].get('children', [])]
        [baja(i) for i in range(len(s.no)) if i not in s.pad]
    def largo(s, c): return s.an[c][0]
    def local(s, c, t):
        T, ch, bu = s.an[c]; t = t % T if bu else min(T, max(0, t)); r = {}
        for k, (ti, va) in ch.items():
            i = int(np.searchsorted(ti, t, 'right')) - 1
            if i < 0: r[k] = va[0]
            elif i >= len(ti) - 1: r[k] = va[-1]
            else: u = (t - ti[i])/max(1e-6, ti[i + 1] - ti[i]); a, b = va[i], va[i + 1]; b = -b if k[1] == 'rotation' and a @ b < 0 else b; r[k] = a*(1 - u) + b*u
        return r
    def tris(s, L, x=(0, 0, 0), giro=0.0, esc=1.0, brillo=1.0, tinte=None, inclina=None):
        """L: [(clip, segundo, peso)] que se mezclan."""
        P = [(s.local(c, t), w) for c, t, w in L if w > .001]; W = {}
        def v(i, k):
            q = [(p.get((i, k), s.base[(i, k)]), w) for p, w in P]; o = sum((-a if k == 'rotation' and a @ q[0][0] < 0 else a)*w for a, w in q)/sum(w for _, w in q); return o
        for i in s.ord: M = np.eye(4); M[:3, :3] = _giro(v(i, 'rotation'))*v(i, 'scale'); M[:3, 3] = v(i, 'translation'); W[i] = W[s.pad[i]] @ M if i in s.pad else M
        M = f32(np.array([(W[j] @ ib)[:3] for j, ib in zip(s.jo, s.ib)])); o = np.zeros_like(s.T); _lib().dobla(len(s.T), pt(s.T), pt(s.J), pt(s.W), pt(M), pt(o)); R = ry_(giro)*esc; R = R if inclina is None else inclina @ R; T = (o @ R.T + np.asarray(x, float)).astype(np.float32).reshape(-1, 3, 3); C = s.C*brillo
        if tinte is not None: c, k = tinte; C = (C*(1 - k) + np.asarray(c, np.float32)*k*(.5 + C.mean(1, keepdims=True))).astype(np.float32)
        return (T, C, s.E*brillo, s.M)

# ------------------------------------------------------------------------------ los hechizos
class Hechizos:
    def __init__(s):
        import esfinge_hechizos as H; s.H = H; m = H.mallas(); s.m = {}
        for n, q in m.piezas.items():
            T, C, E, M, A = [], [], [], [], []
            for p, nor, c, mt in q['caras']:
                k = m.mats[mt]; e = np.array(k['emis'], float)*k['fuerza'] if k['emis'] is not None else np.zeros(3); c = np.asarray(c)[:3]*np.array(k['base'])
                for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1])); C.append(c); E.append(e); M.append(0.0); A.append(k['alfa'])
            A = np.array(A, np.float32); T, C, E, M = (np.array(x_, np.float32) for x_ in (T, C, E, M)); o = A >= 1; s.m[n] = ((T[o], C[o], E[o], M[o]) if o.any() else None, (T[~o], E[~o], A[~o]) if (~o).any() else None)
    def tris(s, L, x=(0, 0, 0), giro=0.0):
        """L: [(malla, número, lugar, giro, escala)] en el marco del mago -> (macizos, velos)."""
        R0 = ry_(giro); x = np.asarray(x, float); O, Vv = [], []
        for n, k, p, R, e in L:
            A = (R0 @ np.asarray(R, float))*(np.asarray(e, float) if np.ndim(e) else float(e)); q = R0 @ np.asarray(p, float) + x; f = lambda T: (T.reshape(-1, 3) @ A.T + q).astype(np.float32).reshape(-1, 3, 3); ma, ve = s.m[n]
            if ma is not None: O.append((f(ma[0]), *ma[1:]))
            if ve is not None: Vv.append((f(ve[0]), ve[1], ve[2], n))
        return O, Vv

# ------------------------------------------------------------------------------ la foto
LUZ_P = dict(F='ff7a22', H='66c8ff', R='ffe08a', A='7fb0ff', V='9a5cff', E='ff5cae')
def _velos(Vv, cam_, w, h, foc, IZ, o, em):
    if not Vv: return
    pos, r, u, f = cam_; T = np.concatenate([q[0] for q in Vv]); C = np.concatenate([q[1] for q in Vv]); A = np.concatenate([q[2] for q in Vv]); c = np.repeat(C[:, None], 3, 1).astype(np.float32)
    k0 = 0
    for t, _, _, n in Vv:                                                                                               # los haces se apagan hacia arriba y hacia el canto
        if n.startswith('Haz'): y = t[..., 1]; a, b = y.min(1, keepdims=True), y.max(1, keepdims=True); pl = t[..., [0, 2]]; ce = (pl.reshape(-1, 2).min(0) + pl.reshape(-1, 2).max(0))/2; ra = pl - ce; ra /= np.maximum(1e-6, np.linalg.norm(ra, axis=-1, keepdims=True)); vi = np.array([pos[0], pos[2]]) - ce; vi /= max(1e-6, np.linalg.norm(vi)); fr = np.clip(np.abs(ra @ vi), 0, 1); c[k0:k0 + len(t)] *= ((1 - (y - a)/np.maximum(1e-6, b - a))*(.06 + 1.25*fr**1.6))[..., None]
        k0 += len(t)
    R = T - pos; z = R @ f; ok = z.min(1) > .05; T, R, z, c, A = T[ok], R[ok], z[ok], c[ok], A[ok]; od = np.argsort(-z.mean(1)); P = f32(np.stack([w/2 + (R @ r)/z*foc, h/2 - (R @ u)/z*foc, 1/z], 2)[od]); c, A = f32(c[od]), f32(A[od]); _lib().velos(w, h, len(P), pt(P), pt(c), pt(A), pt(IZ), pt(o), pt(em))
def toma(capas, cam, W, H, amb, velos=(), ss=2, fondo=None, puntos=(), glow=.55, centro=(0, 1.0, 0), radio=2.6, satura=1.06, contraste=1.04, S=2048, expone=1.0, niebla=None, abre=0.0, fijo=None):
    """Como foto.foto, con velos encima y el decorado ya preparado (fijo = su mapa de sombra no se rehace)."""
    L_ = F._lib(); vivos = []; P_ = lambda a: (vivos.append(a), a.ctypes.data)[1]; w, h = W*ss, H*ss; hx = F.hx
    T = f32(np.concatenate([q[0][0] for q in capas])); C = f32(np.concatenate([q[0][1] for q in capas])); E = f32(np.concatenate([q[0][2] for q in capas])); ME = f32(np.concatenate([q[0][3] for q in capas])); CA = f32(np.concatenate([np.full(len(q[0][0]), q[1]) for q in capas]))
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = f32(N/np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))); d = F.dire(cam.get('giro', 0), cam.get('alt', 8)); m = np.asarray(cam.get('mira', (0, 1, 0)), float); pos = m + d*cam.get('dist', 6); f = -d; r = np.array([d[2], 0, -d[0]]); r /= np.linalg.norm(r); u = np.cross(d, r); foc = (h/2)/math.tan(math.radians(cam.get('fov', 26))/2)
    if cam.get('rueda'): a = math.radians(cam['rueda']); r, u = r*math.cos(a) + u*math.sin(a), u*math.cos(a) - r*math.sin(a)
    R = T - pos; z = np.maximum(R @ f, 1e-6); z = np.where(R @ f < .05, -1, z); PP = f32(np.stack([w/2 + (R @ r)/z*foc, h/2 - (R @ u)/z*foc, 1/z], 2)); de = (N*(pos - T.mean(1))).sum(1) <= 0; PP[de & (CA > .5) & (CA < 1.5)] = -1; IZ, ID = np.zeros((h, w), np.float32), np.full((h, w), -1, np.int32); L_.ids(w, h, len(T), P_(PP), P_(IZ), P_(ID))
    LU, SM, MM = [], [], []
    for q in amb['luces']:
        j = -1
        if q['sombra']:
            j = len(SM); dl = q['d']; a1 = np.cross([0, 1, 0], dl); a1 /= np.linalg.norm(a1); a2 = np.cross(dl, a1); k = S/(2*radio); c = np.asarray(centro, float); M = np.array([[*(a1*k), S/2 - np.dot(a1, c)*k], [*(a2*k), S/2 - np.dot(a2, c)*k], [*(-dl), np.dot(dl, c)]]); mate = E.max(1) < .5; ce = T[:, 0] - c; mate &= (np.abs(ce @ a1) < radio*1.3) & (np.abs(ce @ a2) < radio*1.3); Q = f32((T[mate].reshape(-1, 3) @ M[:, :3].T + M[:, 3]).reshape(-1, 9)); Z = np.full((S, S), 1e9, np.float32); L_.mapa(S, len(Q), P_(Q), P_(Z)); SM.append(Z); MM.append(M)
        LU.append([*q['d'], *q['c'], j, 1.0 if q['solo'] else 0.0, q['espec'], q['suave'], q['deja'], 0])
    LU = f32(LU); SM = f32(np.stack(SM)); MM = f32(np.stack(MM)); PL = f32([[*p, *(hx(c)*e), al, 1.0 if so else 0.0] for p, c, e, al, so in puntos]) if len(puntos) else np.zeros((1, 8), np.float32); AM = f32(np.concatenate([hx(amb['cielo'])*amb['cielo_e'], hx(amb['suelo'])*amb['suelo_e'], hx(amb['borde'])*amb['borde_e'], hx(amb['refleja'])*amb['refleja_e']]))
    o, em, zb = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); CS = f32(np.minimum(CA, 1)); L_.sombrear(w, h, P_(ID), P_(T), P_(N), P_(C), P_(E), P_(ME), P_(CS), len(LU), P_(LU), S, P_(SM), P_(MM), len(puntos), P_(PL), P_(AM), P_(f32(pos)), P_(f32(r)), P_(f32(u)), P_(f32(f)), foc, P_(o), P_(em), P_(zb))
    v = ID < 0
    if niebla: k = (1 - np.exp(-np.maximum(0, zb - niebla[1])/niebla[2]))*niebla[3]*(~v)*(np.where(v, 0, CS[np.maximum(ID, 0)]) < .5); k = np.where(em.max(2) > .4, k*.25, k)[..., None]; o = o*(1 - k) + hx(niebla[0])*k; o = o.astype(np.float32)
    if fondo is not None and v.any():
        yy, xx = np.nonzero(v[::ss, ::ss] | v[1::ss, 1::ss]) if ss == 2 else np.nonzero(v); dd = f + np.outer((xx*ss*1.0 + ss/2 - w/2)/foc, r) - np.outer((yy*ss*1.0 + ss/2 - h/2)/foc, u); dd /= np.linalg.norm(dd, axis=1, keepdims=True); c = fondo(dd); lo = np.zeros((H, W, 3), np.float32); lo[yy, xx] = c; up = np.repeat(np.repeat(lo, ss, 0), ss, 1); o[v] = up[v]
    o, em = np.ascontiguousarray(o), np.ascontiguousarray(em); _velos(velos, (pos, r, u, f), w, h, foc, IZ, o, em)
    red = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); o2, e2 = red(o), red(em); bl = lambda a, s_: _bl(a, s_*H/1000)
    if abre > 0:
        pe = np.zeros((h, w), np.float32); pe[~v] = CS[ID[~v]]; al = red(pe)[..., None]; zz = red(np.minimum(zb, 60))[..., None]; B = o2*(1 - al); fo = bl(B, abre)/np.maximum(1e-3, bl(1 - al, abre).reshape(H, W, -1)); k = np.clip((zz - (cam.get('dist', 6) + 2.5))/6.0, 0, 1)*(1 - al); o2 = o2*(1 - k) + fo*k
    bri = e2 + np.maximum(0, o2 - 1.25)*.5; b = bl(bri, 3)*.45 + bl(bri, 10)*.35 + bl(e2, 28)*.25; o2 = (o2 + b*glow)*expone; g = o2.mean(2, keepdims=True); o2 = np.maximum(0, g + (o2 - g)*satura); mm = o2.max(2, keepdims=True); o2 = np.where(mm > 1e-6, o2*(F.tn(mm)/np.maximum(mm, 1e-6)*.70 + F.tn(o2)/np.maximum(o2, 1e-6)*.30), 0)
    s = np.where(o2 <= .0031308, o2*12.92, 1.055*np.maximum(o2, 1e-9)**(1/2.4) - .055); s = (s - .5)*contraste + .5; return (np.clip(s, 0, 1)*255 + .5).astype(np.uint8)
def _bl(a, s):
    k = max(1, int(s/2.0)); H, W = a.shape[:2]; q = cv2.resize(a, (max(1, W//k), max(1, H//k)), interpolation=cv2.INTER_AREA) if k > 1 else a; q = cv2.GaussianBlur(q, (0, 0), max(.4, s/k)); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR) if k > 1 else q; return q if q.ndim == 3 else q[..., None]
