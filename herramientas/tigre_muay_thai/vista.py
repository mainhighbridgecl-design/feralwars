"""Vista rápida: dibuja el modelo del juego con sus huesos en milésimas (z-buffer en C). hoja(...) arma una hoja de cuadros; peli(...) un video."""
import ctypes, os, subprocess, hashlib
import numpy as np, cv2
C_ = r'''
#include <math.h>
#include <string.h>
void tris(const float*P,const unsigned char*C,int n,int w,int h,float*Z,unsigned char*I){
 for(int t=0;t<n;t++){const float*a=P+9*t,*b=a+3,*c=a+6; if(a[2]<.05f||b[2]<.05f||c[2]<.05f)continue;
  float A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(A<=1e-6f)continue; float iA=1/A;
  float mx=fminf(a[0],fminf(b[0],c[0])),Mx=fmaxf(a[0],fmaxf(b[0],c[0])),my=fminf(a[1],fminf(b[1],c[1])),My=fmaxf(a[1],fmaxf(b[1],c[1]));
  int x0=mx<0?0:(int)mx,x1=Mx>w-1?w-1:(int)Mx+1,y0=my<0?0:(int)my,y1=My>h-1?h-1:(int)My+1; if(x1>w-1)x1=w-1; if(y1>h-1)y1=h-1;
  float ia=1/a[2],ib=1/b[2],ic=1/c[2];
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
   float u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*iA,v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*iA,q=1-u-v; if(u<0||v<0||q<0)continue;
   float z=u*ia+v*ib+q*ic; int k=y*w+x; if(z>Z[k]){Z[k]=z; I[3*k]=C[3*t];I[3*k+1]=C[3*t+1];I[3*k+2]=C[3*t+2];}}}}
'''
def _lib():
    r = f'/tmp/vista_{hashlib.md5(C_.encode()).hexdigest()[:8]}'
    if not os.path.exists(r + '.so'): open(r + '.c', 'w').write(C_); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', r + '.so', r + '.c', '-lm'])
    return ctypes.CDLL(r + '.so')
L_ = _lib(); fp = ctypes.POINTER(ctypes.c_float); up = ctypes.POINTER(ctypes.c_ubyte)
class Vista:
    def __init__(s, m, mallas):
        """mallas: [(P, N, C, J, I)] como para escribir_juego."""
        s.m = m; s.ix = {n: i for i, n in enumerate(m.orden)}; s.R0 = np.array([m.reposo(n) for n in m.orden]); s.pad = [s.ix.get(m.piezas[n]['padre'], -1) for n in m.orden]; s.P0 = np.array([m.piezas[n]['pivote'] for n in m.orden], float); s.e0 = np.array([m.piezas[n]['escala'] for n in m.orden], float); L = []
        for P, N, C, J, I in mallas:
            jj = np.zeros((len(P), 4), int); jj[:, 0] = J; ww = np.zeros((len(P), 4), np.float32); ww[:, 0] = 1
            for n in m.blandas:
                k = np.where(J == s.ix[n])[0]
                if len(k): a, b = m._pesos(n, P[k], s.ix); jj[k] = a; ww[k] = np.asarray(b, np.float32)/255
            i = I.reshape(-1); L.append((P[i], C[i[::3]].astype(np.float32), jj[i], ww[i]))
        s.P, s.C, s.J, s.W = (np.concatenate(q) for q in zip(*L)); s.P = s.P.astype(np.float32)
    def huesos(s, o):
        n = len(s.pad); W = np.zeros((n, 3, 3)); X = np.zeros((n, 3)); od = s.m.orden
        for i, nm in enumerate(od):
            q = o.get(nm); R = q['r'] if q and 'r' in q else np.eye(3); t = s.R0[i] + (np.asarray(q['t']) if q and 't' in q else 0); e = np.asarray(q['s'], float)*np.ones(3) if q and 's' in q else np.ones(3)*s.e0[i]; p = s.pad[i]
            if p < 0: W[i] = R*e; X[i] = t
            else: W[i] = W[p] @ (R*e); X[i] = X[p] + W[p] @ t
        return W, X
    def tris(s, o):
        W, X = s.huesos(o); B = X - np.einsum('nij,nj->ni', W, s.P0); out = np.zeros_like(s.P)
        for k in range(4):
            w = s.W[:, k]; q = w > 0
            if not q.any(): continue
            j = s.J[q, k]; out[q] += (w[q, None]*(np.einsum('nij,nj->ni', W[j].astype(np.float32), s.P[q]) + B[j].astype(np.float32)))
        return out.reshape(-1, 3, 3)
    def foto(s, o, w=300, h=380, giro=-25, alza=6, dist=5.2, mira=(0, .95, 0), fov=28, fondo=(58, 74, 60), aa=2, piso=True, corre=(0, 0, 0)):
        T = s.tris(o) + np.asarray(corre, np.float32); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; T, n, C = T[ok], n[ok]/l[ok, None], s.C[ok]
        g, a = np.radians(giro), np.radians(alza); mi = np.asarray(mira, float); ca = mi + dist*np.array([np.sin(g)*np.cos(a), np.sin(a), np.cos(g)*np.cos(a)]); f = (mi - ca)/dist; r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); W_, H_ = w*aa, h*aa; k = H_/2/np.tan(np.radians(fov/2))
        so = np.array([.45, .75, .50])/np.linalg.norm([.45, .75, .50]); lu = np.clip(n @ so, 0, 1); ci = .5 + .5*n[:, 1]; br = C[:, 3] < 140; sh = (.34 + .20*ci + .62*lu); sh[br] = 1.12; col = np.clip(C[:, :3]*sh[:, None], 0, 255).astype(np.uint8)
        def pro(Q): q = Q - ca; z = q @ f; x = q @ r; y = q @ u; return np.stack([W_/2 + x/np.maximum(z, 1e-3)*k, H_/2 - y/np.maximum(z, 1e-3)*k, z], -1).astype(np.float32)
        I = np.empty((H_, W_, 3), np.uint8); I[:] = fondo; Z = np.zeros((H_, W_), np.float32); d = lambda P, c: L_.tris(np.ascontiguousarray(P).ctypes.data_as(fp), np.ascontiguousarray(c).ctypes.data_as(up), len(P), W_, H_, Z.ctypes.data_as(fp), I.ctypes.data_as(up))
        if piso:
            G = []; c = []
            for x in range(-6, 7):
                for z in range(-6, 9): q = np.array([[x*.5, 0, z*.5], [x*.5, 0, z*.5 + .5], [x*.5 + .5, 0, z*.5 + .5], [x*.5 + .5, 0, z*.5]], float); G += [q[[0, 1, 2]], q[[0, 2, 3]]]; v = (96, 122, 88) if (x + z) % 2 else (88, 112, 80); c += [v, v]
            G = pro(np.array(G)); c = np.array(c, np.uint8); d(G, c); d(G[:, ::-1], c)
            S = T.copy(); t_ = S[..., 1]/so[1]; S = S - so[None, None]*t_[..., None]; S[..., 1] = .004; S = pro(S); c = np.full((len(S), 3), (56, 74, 52), np.uint8); d(S, c); d(S[:, ::-1], c)
        P = pro(T)[:, ::-1]; d(P, col); return cv2.resize(I, (w, h), interpolation=cv2.INTER_AREA)[..., ::-1]
def hoja(v, clips, ruta, cols=8, w=230, h=290, **k):
    """clips: [(titulo, pose, [segundos])]"""
    F = []
    for tt, f, ts in clips:
        for t in ts: I = v.foto(f(t), w, h, **k).copy(); cv2.putText(I, f'{tt} {t:.2f}', (5, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1, cv2.LINE_AA); F.append(I)
    F += [F[0]*0]*((-len(F)) % cols); cv2.imwrite(ruta, np.vstack([np.hstack(F[i:i + cols]) for i in range(0, len(F), cols)]), [1, 90])
