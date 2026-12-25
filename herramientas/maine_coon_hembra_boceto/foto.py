"""foto.py: fotos de estudio de los modelos de prismas.py, hechas aquí (sin Godot): luz principal y contraluz con sombra, relleno, cielo, brillo y fondo desenfocado."""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR]; TMP = os.path.join(tempfile.gettempdir(), 'mc_hembra'); [os.makedirs(os.path.join(TMP, q), exist_ok=True) for q in 'MS']
from prismas import rgb
_C = r'''
#include <math.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
#define CAJA(W_,H_) float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; \
  int x0=(int)mx(0,floorf(mn(v[0],mn(v[3],v[6])))),x1=(int)mn(W_-1,ceilf(mx(v[0],mx(v[3],v[6])))),y0=(int)mx(0,floorf(mn(v[1],mn(v[4],v[7])))),y1=(int)mn(H_-1,ceilf(mx(v[1],mx(v[4],v[7])))); \
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue;
void mapa(int S,int n,const float*Q,float*Z){ for(int t=0;t<n;t++){ const float*v=Q+t*9; CAJA(S,S) float z=a*v[2]+b*v[5]+c*v[8]; if(z<Z[y*S+x]) Z[y*S+x]=z; } } }
void ids(int W,int H,int n,const float*P,float*IZ,int*ID){ for(int t=0;t<n;t++){ const float*v=P+t*9; if(v[2]<=0||v[5]<=0||v[8]<=0) continue; CAJA(W,H) float z=a*v[2]+b*v[5]+c*v[8]; if(z>IZ[y*W+x]){IZ[y*W+x]=z;ID[y*W+x]=t;} } } }
static float som(const float*Z,int S,const float*M,const float*p,float bias,float ab){ float u=dot(M,p)+M[3],v=dot(M+4,p)+M[7],d=dot(M+8,p)+M[11]-bias,s=0,w=0; for(int j=-3;j<=3;j++) for(int i=-3;i<=3;i++){ float q=1-(i*i+j*j)/20.0f; if(q<=0) continue; int x=(int)(u+i*ab),y=(int)(v+j*ab); w+=q; if(x<0||y<0||x>=S||y>=S||Z[y*S+x]>=d) s+=q; } return s/w; }
/* luces: 12 numeros cada una: direccion(3) color(3) sombra(-1 o cual mapa) capa(0 todos, 1 solo personaje) espec, 3 libres. PL puntos: pos(3) col(3) alcance capa */
void sombrear(int W,int H,const int*ID,const float*T,const float*N,const float*C,const float*E,const float*ME,const float*CA,int nl,const float*L,int S,const float*SM,const float*MM,int np,const float*PL,const float*AM,const float*cam,const float*r,const float*u,const float*f,float foc,float*o,float*em,float*zb){
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ int k=y*W+x,id=ID[k]; if(id<0){ zb[k]=1e6f; continue; } float a=(x+.5f-W*.5f)/foc,b=-(y+.5f-H*.5f)/foc,d[3]; for(int q=0;q<3;q++) d[q]=f[q]+r[q]*a+u[q]*b;
    const float*p0=T+id*9; float n[3]={N[id*3],N[id*3+1],N[id*3+2]},w[3]={p0[0]-cam[0],p0[1]-cam[1],p0[2]-cam[2]}; float dd=dot(d,n),t=fabsf(dd)>1e-7f?dot(w,n)/dd:0; float p[3]={cam[0]+d[0]*t,cam[1]+d[1]*t,cam[2]+d[2]*t}; zb[k]=t;
    float l=1/sqrtf(dot(d,d)); float v[3]={-d[0]*l,-d[1]*l,-d[2]*l}; if(dot(n,v)<0) for(int q=0;q<3;q++) n[q]=-n[q]; const float*c=C+id*3; float me=ME[id],ca=CA[id]; float h=.5f+.5f*n[1],nv=mx(0,dot(n,v)); float z[3];
    for(int q=0;q<3;q++) z[q]=(AM[q]*h+AM[3+q]*(1-h)); float es[3]={0,0,0};
    for(int i=0;i<nl;i++){ const float*q=L+i*12; if(q[7]>0&&ca<.5f) continue; float nl_=dot(n,q); if(nl_<=0) continue; float s=1; if(q[6]>=0){ int j=(int)q[6]; float g[3]; for(int m=0;m<3;m++) g[m]=p[m]+n[m]*.010f; s=som(SM+j*S*S,S,MM+j*12,g,.010f,q[9]); if(q[10]>0&&ca>.5f) s=q[10]+(1-q[10])*s; }
      float hv[3]={q[0]+v[0],q[1]+v[1],q[2]+v[2]}; float hl=1/sqrtf(dot(hv,hv)+1e-9f); float nh=mx(0,dot(n,hv)*hl); float e=me>0?powf(nh,26)*1.5f:powf(nh,12)*.05f; for(int m=0;m<3;m++){ z[m]+=q[3+m]*nl_*s; es[m]+=q[3+m]*e*s*q[8]; } }
    for(int i=0;i<np;i++){ const float*q=PL+i*8; if(q[7]>0&&ca<.5f) continue; float g[3]={q[0]-p[0],q[1]-p[1],q[2]-p[2]}; float D=sqrtf(dot(g,g)); if(D>q[6]) continue; float at=1-D/q[6]; at*=at; float cc=mx(0,dot(n,g)/D)*.8f+.2f; for(int m=0;m<3;m++) z[m]+=q[3+m]*at*cc; }
    float fr=powf(1-nv,3)*(.4f+.6f*h)*ca; float ry=2*nv*n[1]-v[1]; float re=.5f+.5f*ry; re=re*re;
    for(int m=0;m<3;m++){ float cc=c[m]*z[m]; if(me>0) cc=cc*.72f+c[m]*(AM[3+m]*(1-re)+AM[9+m]*re)*.75f; o[k*3+m]=cc+es[m]*(me>0?.35f+c[m]:1)+fr*AM[6+m]*(.3f+.7f*c[m])+E[id*3+m]; em[k*3+m]=E[id*3+m]; } } }
'''
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'foto_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', f'{f}.{os.getpid()}', f + '.c', '-lm'], check=True); os.replace(f'{f}.{os.getpid()}', f + '.so')
        L = ctypes.CDLL(f + '.so'); p, i, fl = ctypes.c_void_p, ctypes.c_int, ctypes.c_float; L.mapa.argtypes = [i, i, p, p]; L.ids.argtypes = [i, i, i, p, p, p]; L.sombrear.argtypes = [i, i] + [p]*7 + [i, p, i, p, p, i] + [p]*6 + [fl, p, p, p]; _lib.x = L
    return _lib.x
_lib.x = None

def de_modelo(m, sin=()):
    T, C, E, M = [], [], [], []
    for n in m.orden:
        if n in sin: continue
        for p, nor, c, mt in m.piezas[n]['caras']:
            q = m.mats[mt]; e = np.array(q['emis'], float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); c = np.asarray(c)[:3]*np.array(q['base'])
            for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1])); C.append(c); E.append(e); M.append(1.0 if q['met'] >= .3 else 0.0)
    return tuple(np.array(x, np.float32) for x in (T, C, E, M))
def guarda(m, ruta, sin=()): np.savez(ruta, *de_modelo(m, sin)); return ruta
def abre(ruta): z = np.load(ruta); return tuple(z[k] for k in ('arr_0', 'arr_1', 'arr_2', 'arr_3'))
def pon(t, giro=0.0, esc=1.0, x=(0, 0, 0), tono=1.0): a = math.radians(giro); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], np.float32); return (t[0]*esc @ R.T + np.asarray(x, np.float32), t[1]*tono, t[2]*tono, t[3])
def de_glb(ruta):
    """Los modelos de vóxeles del juego: una o más mallas con colores de vértice."""
    import json, struct
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(B, t, a['count']*k, o).reshape(-1, k) if v.get('byteStride') in (None, k*np.dtype(t).itemsize) else np.lib.stride_tricks.as_strided(np.frombuffer(B, t, offset=o)[:1], (a['count'], k), (v['byteStride'], np.dtype(t).itemsize)).copy()
    T, C, E = [], [], []
    for no in j['nodes']:
        if 'mesh' not in no: continue
        for p in j['meshes'][no['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']).astype(np.float32)*np.array(no.get('scale', [1, 1, 1]), np.float32) + np.array(no.get('translation', [0, 0, 0]), np.float32); I = acc(p['indices']).reshape(-1, 3) if 'indices' in p else np.arange(len(P)).reshape(-1, 3); md = j['materials'][p['material']] if 'material' in p else {}
            ba = np.array(md.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3], np.float32); c = acc(p['attributes']['COLOR_0'])[:, :3].astype(np.float32) if 'COLOR_0' in p['attributes'] else np.ones((len(P), 3), np.float32); c = c/(65535 if c.max() > 255 else 255 if c.max() > 1.5 else 1); T.append(P[I]); C.append(c[I].mean(1)*ba); E.append(np.zeros((len(I), 3), np.float32))
    T, C, E = (np.concatenate(q) for q in (T, C, E)); return T, C, E, np.zeros(len(T), np.float32)
hx = rgb
def dire(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])
def luz(az, el, col, e, sombra=False, solo=False, espec=.5, suave=1.6, deja=0.0): return dict(d=dire(az, el), c=hx(col)*e, sombra=sombra, solo=solo, espec=espec, suave=suave, deja=deja)

ESTUDIO = dict(luces=[luz(-32, 42, 'fff1dc', 2.55, True), luz(152, 34, 'ffd2a0', 1.5, solo=True), luz(70, 12, 'b9c8ff', .55, solo=True)], cielo='c9d4f2', cielo_e=.80, suelo='a58c86', suelo_e=.42, borde='ffffff', borde_e=.22, refleja='f2f6ff', refleja_e=1.0)
def tn(x): return x/(1 + x*.30)*1.14
def foto(capas, cam, W, H, amb=ESTUDIO, ss=2, fondo=None, abre=0.0, puntos=(), glow=.55, centro=(0, 1.0, 0), radio=2.6, satura=1.06, contraste=1.04, S=3000, expone=1.0, niebla=None):
    """capas: [(tris, capa)] con capa 1 = personaje. cam = dict(giro, alt, dist, mira, fov). fondo(dirs) -> color lineal; abre: cuánto se desenfoca lo que está detrás del personaje."""
    L_ = _lib(); f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32)); vivos = []; P_ = lambda a: (vivos.append(a), a.ctypes.data)[1]; w, h = W*ss, H*ss
    T = f32(np.concatenate([q[0][0] for q in capas])); C = f32(np.concatenate([q[0][1] for q in capas])); E = f32(np.concatenate([q[0][2] for q in capas])); ME = f32(np.concatenate([q[0][3] for q in capas])); CA = f32(np.concatenate([np.full(len(q[0][0]), q[1]) for q in capas]))
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = f32(N/np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))); d = dire(cam.get('giro', 0), cam.get('alt', 8)); m = np.asarray(cam.get('mira', (0, 1, 0)), float); pos = m + d*cam.get('dist', 6); f = -d; r = np.array([d[2], 0, -d[0]]); r /= np.linalg.norm(r); u = np.cross(d, r); foc = (h/2)/math.tan(math.radians(cam.get('fov', 26))/2)
    R = T - pos; z = np.maximum(R @ f, 1e-6); z = np.where(R @ f < .03, -1, z); PP = f32(np.stack([w/2 + (R @ r)/z*foc, h/2 - (R @ u)/z*foc, 1/z], 2)); de = (N*(pos - T.mean(1))).sum(1) <= 0; PP[de & (CA > .5)] = -1; IZ, ID = np.zeros((h, w), np.float32), np.full((h, w), -1, np.int32); L_.ids(w, h, len(T), P_(PP), P_(IZ), P_(ID))
    LU, SM, MM = [], [], []
    for q in amb['luces']:
        j = -1
        if q['sombra']:
            j = len(SM); dl = q['d']; a1 = np.cross([0, 1, 0], dl); a1 /= np.linalg.norm(a1); a2 = np.cross(dl, a1); k = S/(2*radio); c = np.asarray(centro, float); M = np.array([[*(a1*k), S/2 - np.dot(a1, c)*k], [*(a2*k), S/2 - np.dot(a2, c)*k], [*(-dl), np.dot(dl, c)]]); Q = f32(T.reshape(-1, 3) @ M[:, :3].T + M[:, 3]); Z = np.full((S, S), 1e9, np.float32); mate = E.max(1) < .5; Q = f32(Q.reshape(-1, 9)[mate]); L_.mapa(S, len(Q), P_(Q), P_(Z)); SM.append(Z); MM.append(M)
        LU.append([*q['d'], *q['c'], j, 1.0 if q['solo'] else 0.0, q['espec'], q['suave'], q['deja'], 0])
    LU = f32(LU); SM = f32(np.stack(SM)) if SM else np.zeros((1, 1, 1), np.float32); MM = f32(np.stack(MM)) if len(MM) else np.zeros((1, 3, 4), np.float32); PL = f32([[*p, *(hx(c)*e), al, 1.0 if so else 0.0] for p, c, e, al, so in puntos]) if len(puntos) else np.zeros((1, 8), np.float32); AM = f32(np.concatenate([hx(amb['cielo'])*amb['cielo_e'], hx(amb['suelo'])*amb['suelo_e'], hx(amb['borde'])*amb['borde_e'], hx(amb['refleja'])*amb['refleja_e']]))
    o, em, zb = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); L_.sombrear(w, h, P_(ID), P_(T), P_(N), P_(C), P_(E), P_(ME), P_(CA), len(LU), P_(LU), S, P_(SM), P_(MM), len(puntos), P_(PL), P_(AM), P_(f32(pos)), P_(f32(r)), P_(f32(u)), P_(f32(f)), foc, P_(o), P_(em), P_(zb))
    if niebla: k = (1 - np.exp(-np.maximum(0, zb - niebla[1])/niebla[2]))[..., None]*niebla[3]*(ID >= 0)[..., None]*(np.where(ID >= 0, CA[ID], 0) < .5)[..., None]; k = np.where(em.max(2, keepdims=True) > .4, k*.25, k); o = o*(1 - k) + hx(niebla[0])*k
    v = ID < 0
    if fondo is not None and v.any(): yy, xx = np.nonzero(v); dd = f + np.outer((xx + .5 - w/2)/foc, r) - np.outer((yy + .5 - h/2)/foc, u); dd /= np.linalg.norm(dd, axis=1, keepdims=True); c = fondo(dd); o[v] = c
    pe = np.zeros((h, w), np.float32); pe[~v] = CA[ID[~v]]
    red = lambda a: a.reshape(H, ss, W, ss, -1).mean((1, 3)); o2, e2, pe2 = red(o), red(em), red(pe); ojo_ = Image.fromarray((np.clip(pe2[..., 0], 0, 1)*255).astype(np.uint8))
    if abre > 0:                                                                                     # lo de atrás, desenfocado; el personaje se recorta con su propia máscara
        al = pe2; B = o2*(1 - al); peso = 1 - al; s = abre*H/1000; bl = lambda a, s_: _bl(a, s_); fo = bl(B, s)/np.maximum(1e-3, bl(peso, s)); per = np.where(al > 1e-3, (o2 - 0), 0); zz = red(np.minimum(zb, 60)); k = np.clip((zz - (cam.get('dist', 6) + 1.0))/3.0, 0, 1)*(1 - al); o2 = o2*(1 - k) + fo*k
    b = _bl(e2 + np.maximum(0, o2 - 1.25)*.5, 3*H/1000)*.45 + _bl(e2 + np.maximum(0, o2 - 1.25)*.5, 10*H/1000)*.35 + _bl(e2, 28*H/1000)*.25; o2 = (o2 + b*glow)*expone; g = o2.mean(2, keepdims=True); o2 = np.maximum(0, g + (o2 - g)*satura); mm = o2.max(2, keepdims=True); o2 = np.where(mm > 1e-6, o2*(tn(mm)/np.maximum(mm, 1e-6)*.70 + tn(o2)/np.maximum(o2, 1e-6)*.30), 0)
    s = np.where(o2 <= .0031308, o2*12.92, 1.055*np.maximum(o2, 1e-9)**(1/2.4) - .055); s = (s - .5)*contraste + .5; im = Image.fromarray((np.clip(s, 0, 1)*255 + .5).astype(np.uint8)); im.mascara = ojo_; return im
def _bl(a, s):
    k = max(1, int(s/2.5)); H, W = a.shape[:2]; f = lambda q, wh, m: np.asarray(Image.fromarray(q).resize(wh, m)); c = a.shape[2]
    if k > 1: q = np.stack([f(a[..., i], (max(1, W//k), max(1, H//k)), Image.BOX) for i in range(c)], 2)
    else: q = a
    s = s/k; r = int(s*3) + 1; g = np.exp(-(np.arange(-r, r + 1)/s)**2/2); g /= g.sum()
    for e in (0, 1):
        p = np.pad(q, [(r, r) if i == e else (0, 0) for i in range(3)], 'edge'); q = sum(w*np.take(p, range(i, i + q.shape[e]), e) for i, w in enumerate(g)).astype(np.float32)
    return np.stack([f(q[..., i], (W, H), Image.BILINEAR) for i in range(c)], 2) if k > 1 else q
def liso(c1='8fa39c', c2='71877f'): a, b = hx(c1), hx(c2); return lambda d: (a + (b - a)*np.clip(.5 - d[:, 1:2]*1.6, 0, 1)).astype(np.float32)
def tira(ims, cols=4):
    from PIL import Image as I
    w, h = ims[0].size; n = len(ims); o = I.new('RGB', (w*min(cols, n), h*((n + cols - 1)//cols)))
    for i, q in enumerate(ims): o.paste(q, (i % cols*w, i//cols*h))
    return o
