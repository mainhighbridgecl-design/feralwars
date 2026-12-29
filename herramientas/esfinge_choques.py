"""Qué se atraviesa en el Esfinge: el bastón con el cuerpo y con la ropa, y las manos con la cara, el pecho y las piernas. choques.py es para piezas duras;
aquí la piel y la tela se doblan, así que se dobla la malla entera en cada cuadro y se pregunta por cada punto si quedó adentro (número de vueltas) o si el palo cruza una tela.

    python3 esfinge_choques.py el|ella [--solo=Ataque1,Idle] [--fps=15] [--ropa=superior]
"""
import ctypes, hashlib, os, subprocess, sys, tempfile, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + '/esfinge_pelicula']
import cine as CI
_C = r'''
#include <math.h>
/* vueltas de la malla alrededor de cada punto: 1 adentro, 0 afuera */
void vueltas(int np,const float*P,int nt,const float*T,float*o){ for(int i=0;i<np;i++){ const float*p=P+3*i; float s=0; for(int t=0;t<nt;t++){ const float*v=T+9*t; float a0=v[0]-p[0],a1=v[1]-p[1],a2=v[2]-p[2],b0=v[3]-p[0],b1=v[4]-p[1],b2=v[5]-p[2],c0=v[6]-p[0],c1=v[7]-p[1],c2=v[8]-p[2];
  float la=sqrtf(a0*a0+a1*a1+a2*a2),lb=sqrtf(b0*b0+b1*b1+b2*b2),lc=sqrtf(c0*c0+c1*c1+c2*c2); float n=a0*(b1*c2-b2*c1)-a1*(b0*c2-b2*c0)+a2*(b0*c1-b1*c0); float d=la*lb*lc+(a0*b0+a1*b1+a2*b2)*lc+(b0*c0+b1*c1+b2*c2)*la+(c0*a0+c1*a1+c2*a2)*lb; s+=atan2f(n,d); } o[i]=s/6.2831853f; } }
/* cruces del segmento a-b con los triangulos: u de cada cruce (o -1) */
void cruza(int nt,const float*T,const float*a,const float*b,float*u){ float d[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]}; for(int t=0;t<nt;t++){ const float*v=T+9*t; float e1[3],e2[3],s[3]; for(int k=0;k<3;k++){ e1[k]=v[3+k]-v[k]; e2[k]=v[6+k]-v[k]; s[k]=a[k]-v[k]; } u[t]=-1;
  float h0=d[1]*e2[2]-d[2]*e2[1],h1=d[2]*e2[0]-d[0]*e2[2],h2=d[0]*e2[1]-d[1]*e2[0],D=e1[0]*h0+e1[1]*h1+e1[2]*h2; if(fabsf(D)<1e-12f) continue; float f=1/D,x=f*(s[0]*h0+s[1]*h1+s[2]*h2); if(x<0||x>1) continue; float q0=s[1]*e1[2]-s[2]*e1[1],q1=s[2]*e1[0]-s[0]*e1[2],q2=s[0]*e1[1]-s[1]*e1[0],y=f*(d[0]*q0+d[1]*q1+d[2]*q2); if(y<0||x+y>1) continue; float w=f*(e2[0]*q0+e2[1]*q1+e2[2]*q2); if(w>=0&&w<=1) u[t]=w; } }
'''
def lib():
    if lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'esfch_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f'{f}.{os.getpid()}', f + '.c', '-lm'], check=True); os.replace(f'{f}.{os.getpid()}', f + '.so')
        L = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int; L.vueltas.argtypes = [i, p, i, p, p]; L.cruza.argtypes = [i, p, p, p, p]; lib.x = L
    return lib.x
lib.x = None; f32, pt = CI.f32, CI.pt
def adentro(P, T): P, T = f32(P), f32(T); o = np.zeros(len(P), np.float32); lib().vueltas(len(P), pt(P), len(T), pt(T), pt(o)); return o > .5
def cruces(T, a, b): T = f32(T); u = np.zeros(len(T), np.float32); a, b = f32(a), f32(b); lib().cruza(len(T), pt(T), pt(a), pt(b), pt(u)); return u
TELAS = ('Tunica', 'Pelerina', 'Enagua', 'Pano', 'Faldon', 'Petalo', 'Estola', 'Capa', 'Capucha', 'Punta', 'Cogotera', 'Embozo', 'Velo', 'MangaD', 'MangaI', 'HombreraD', 'HombreraI', 'AstroD', 'AstroI', 'Grimorio', 'Estuche', 'Frasco', 'Cinto', 'Farol', 'Cinta', 'Lazo', 'Gargantilla', 'Canillera')
class Mira:
    def __init__(s, q, ropa='superior'):
        s.a = CI.Actor(q); z = np.load(f'{CI.DATOS}/piel_{q}.npz'); s.pz = z['PZ']; s.ropa = ropa; hu = s.a.hu; s.nom = np.array(hu); ve = s.a.caras(ropa); T = s.a.T
        k = [i for i, n in enumerate(hu) if n == 'Baston']; Pb = T[ve & np.isin(s.pz, k)].reshape(-1, 3); s.pal = Pb - s.a.pv[k[0]] if len(Pb) else np.zeros((0, 3)); s.ib = k[0]; s.pal0 = s.pal; s.nada = np.zeros((0, 3))
    def cuadro(s, p, manos=True):
        """[(qué, cuánto, con qué)] de una pose."""
        a = s.a; W, X = a.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, a.pv); ve = a.caras(s.ropa); viva = np.abs(W).max((1, 2)) > .01; ve = ve & viva[a.B[::3, 0]]; q = np.nonzero(ve)[0]; v = (q[:, None]*3 + np.arange(3)).ravel(); P, B, w = f32(a.T.reshape(-1, 3)[v]), np.ascontiguousarray(a.B[v]), f32(a.W[v]); o = np.zeros_like(P); Mf = f32(M); CI._lib().dobla(len(P), pt(P), pt(B), pt(w), pt(Mf), pt(o)); T = o.reshape(-1, 3, 3); nz = s.nom[s.pz[q]]; r = []; ix = a.ix; es = a.esc*100
        cu = T[nz == 'Piel']; ca = T[nz == 'PielCabeza']; mano = X[ix['ManoI']]
        if len(s.pal) and viva[s.ib]:
            Wb, Xb = W[s.ib], X[s.ib]; Q = s.pal @ Wb.T + Xb; y = s.pal[:, 1]; ej = Wb[:, 1]/np.linalg.norm(Wb[:, 1]); c0 = np.array([np.median(s.pal[:, 0]), 0, np.median(s.pal[:, 2])]); A_, B_ = Wb @ (c0 + [0, y.min(), 0]) + Xb, Wb @ (c0 + [0, y.max(), 0]) + Xb; L = np.linalg.norm(B_ - A_); pun = A_ + (B_ - A_)*np.linspace(0, 1, 90)[:, None]; lejos = np.linalg.norm(pun - X[ix['DedosI']], axis=1) > .17
            for nm, mal in (('cuerpo', cu), ('cabeza', ca)):
                d = adentro(pun[lejos], mal)
                if d.any(): j = pun[lejos][d].mean(0); r.append(('palo en ' + nm, d.sum()/90*L*es, s.cerca(j, W, X)))
            t = np.isin(nz, [n for n in set(nz) if n.startswith(TELAS) and n != 'FarolB']); u = cruces(T[t], A_, B_); h = u >= 0; h &= np.linalg.norm(A_ + (B_ - A_)*u[:, None] - X[ix['DedosI']], axis=1) > .19
            for n in set(nz[t][h]): uu = u[h & (nz[t] == n)]; r.append(('palo por ' + n, (uu.max() - uu.min())*L*es if len(uu) > 1 else .1, '%d cruces u=%.2f' % (len(uu), uu.mean())))
            cab = Q[y > y.max() - .42]; cab = cab[::max(1, len(cab)//110)]
            for nm, mal in (('cuerpo', cu), ('cabeza', ca)):
                d = adentro(cab, mal)
                if d.any(): r.append(('remate en ' + nm, 100*d.mean(), s.cerca(cab[d].mean(0), W, X)))
        if manos:
            for l in 'DI':
                g = np.isin(nz, ['Dedos' + l, 'Puntas' + l, 'Pulgar' + l]); Q = T[g].reshape(-1, 3); Q = Q[::max(1, len(Q)//90)]
                for nm, mal in (('cuerpo', cu), ('cabeza', ca)):
                    if np.linalg.norm(Q.mean(0) - mal.reshape(-1, 3).mean(0)) > 1.6: continue
                    d = adentro(Q, mal)
                    if d.mean() > .12: r.append((f'mano {l} en ' + nm, 100*d.mean(), s.cerca(Q[d].mean(0), W, X)))
        return r
    HU = ('Cabeza', 'Cuello', 'Pecho', 'Torso', 'Cadera', 'BrazoD', 'AntebrazoD', 'ManoD', 'BrazoI', 'AntebrazoI', 'ManoI', 'MusloD', 'CanillaD', 'PieD', 'MusloI', 'CanillaI', 'PieI', 'Cola2', 'Cola5')
    def cerca(s, p, W, X): return min(s.HU, key=lambda n: np.linalg.norm(X[s.a.ix[n]] - p))
def uno(j):
    q, ropa, c, fps = j; M = uno.m.get((q, ropa)) or uno.m.setdefault((q, ropa), Mira(q, ropa)); T = M.a.largo(c); M.pal = M.nada if c in ('Libre', 'Guardia_libre', 'Caminar_libre', 'Correr_libre', 'Zarpazo1', 'Zarpazo2') else M.pal0; k = max(2, int(round(T*fps))); R = {}
    for i in range(k + 1):
        for nm, v, d in M.cuadro(M.a.pose(c, T*i/k*.9999)): R.setdefault(nm, []).append((T*i/k, v, d))
    return c, k + 1, R
uno.m = {}
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}; q = [a for a in sys.argv[1:] if not a.startswith('--')][0]; ropa = op.get('ropa', 'superior'); ropa = '' if ropa == 'nada' else ropa; fps = float(op.get('fps', 15)); t0 = time.time(); m = Mira(q, ropa); uno.m[(q, ropa)] = m; cl = op['solo'].split(',') if 'solo' in op else list(m.a.H); n = mal = 0
    with ProcessPoolExecutor(int(op.get('proc', 3)), mp_context=mp.get_context('fork')) as ex:
        for c, k, R in ex.map(uno, [(q, ropa, c, fps) for c in cl]):
            n += k; ma = {t for nm, L in R.items() if nm.startswith('palo') and not nm.startswith('palo por') for t, v, d in L if v > 2} | {t for nm, L in R.items() if nm.startswith('remate') for t, v, d in L if v > 6}; mal += len(ma); W_ = sorted(R.items(), key=lambda z: -len(z[1])*max(x[1] for x in z[1]))
            if 'cada' in op: print(c, {nm: [(round(t, 2), round(float(v))) for t, v, d in L] for nm, L in R.items()})
            print('%-20s %3d/%-3d ' % (c, len(ma), k) + ' | '.join('%s %.0f (%.2f s %s) x%d' % (nm, *max(((v, t, d) for t, v, d in L), key=lambda z: z[0]), len(L)) for nm, L in W_[:7]), flush=True)
    print(f'{q} {ropa or "nada"}: {n} cuadros, {mal} con el bastón adentro del cuerpo. {time.time() - t0:.0f} s')
