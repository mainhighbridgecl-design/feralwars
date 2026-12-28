"""Qué se atraviesa en el Mau egipcio: el arco, la cuerda y la flecha con el cuerpo, la cabeza y la ropa; las manos con la cara y el cuerpo; el carcaj con la cabeza.
La piel y la tela se doblan, así que se dobla la malla entera en cada cuadro (las cuentas son las de esfinge_choques.py).

    python3 mau_choques.py el|ella [--solo=Ataque1,Idle] [--fps=15] [--ropa=superior]
"""
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + '/esfinge_pelicula', AQUI + '/esfinge_boceto', '/tmp/ev']; os.environ.setdefault('ESF_DATOS', '/tmp/evm')
import esfinge_choques as K; from esfinge_choques import adentro, cruces, f32, pt, CI
import mini
TELAS = ('Jubon', 'Pelerina', 'Pano', 'Faldon', 'Lino', 'Capa', 'Gorro', 'PlumaC', 'HombreraD', 'HombreraI', 'AstroD', 'AstroI', 'Bolsa', 'Soga', 'Frasco', 'Cinto', 'Bufanda', 'Carcaj', 'Correa')
class Mira:
    def __init__(s, q, ropa='superior'): s.a = mini.Actor(q); s.ropa = ropa; s.pz = np.load(f'{CI.DATOS}/piel_{q}.npz')['PZ']; s.nom = np.array(s.a.hu); import pickle; s.a.H = {n.replace('_loop', ''): (T, fps, P, n.endswith('_loop')) for n, (T, fps, P) in pickle.load(open(f'{CI.DATOS}/H_{q}.pkl', 'rb')).items()}
    def cuadro(s, p, arma=True):
        a = s.a; W, X = a.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, a.pv); ve = a.caras(s.ropa); viva = np.abs(W).max((1, 2)) > .01; ve = ve & viva[a.B[::3, 0]]; q = np.nonzero(ve)[0]; v = (q[:, None]*3 + np.arange(3)).ravel(); P, B, w = f32(a.T.reshape(-1, 3)[v]), np.ascontiguousarray(a.B[v]), f32(a.W[v]); o = np.zeros_like(P); Mf = f32(M); CI._lib().dobla(len(P), pt(P), pt(B), pt(w), pt(Mf), pt(o)); T = o.reshape(-1, 3, 3); nz = s.nom[s.pz[q]]; r = []; ix = a.ix; es = 100*1.0; x = lambda n: X[ix[n]]
        cu = T[nz == 'Piel']; ca = T[nz == 'PielCabeza']; te = np.isin(nz, [n for n in set(nz) if n.startswith(TELAS)]); mD, mI = x('DedosD'), x('DedosI')
        if arma and s.ropa:
            S = []
            for l in 'AB': c = [x('Arco'), x(f'Pala{l}0'), x(f'Pala{l}1'), x(f'Cuerda{l}')]; S += [('arco', c[i], c[i + 1], .16) for i in range(3)]; g = T[nz == f'Cuerda{l}'].reshape(-1, 3); o_ = x(f'Cuerda{l}'); S.append(('cuerda', o_, g[np.linalg.norm(g - o_, axis=1).argmax()], .10))          # la punta de la cuerda de verdad, que puede ir corrida
            if viva[ix['Flecha']]: g = T[nz == 'Flecha'].reshape(-1, 3); f0 = x('Flecha'); d = g[np.linalg.norm(g - f0, axis=1).argmax()]; S.append(('flecha', f0, d, .13))
            for nm, A, Bb, lib in S:
                L = np.linalg.norm(Bb - A); pu = A + (Bb - A)*np.linspace(0, 1, 40)[:, None]; le = (np.linalg.norm(pu - mD, axis=1) > lib) & (np.linalg.norm(pu - mI, axis=1) > lib)
                if not le.any(): continue
                for z, mal in (('cuerpo', cu), ('cabeza', ca)):
                    d = adentro(pu[le], mal)
                    if d.any(): r.append((f'{nm} en {z}', d.sum()/40*L*es))
                u = cruces(T[te], A, Bb); h = u >= 0; y = A + (Bb - A)*u[:, None]; h &= (np.linalg.norm(y - mD, axis=1) > lib + .03) & (np.linalg.norm(y - mI, axis=1) > lib + .03)
                for n in set(nz[te][h]): r.append((f'{nm} por {n}', float(h[nz[te] == n].sum())))
        for l in 'DI':
            g = np.isin(nz, ['Dedos' + l, 'Puntas' + l, 'Pulgar' + l]); Q = T[g].reshape(-1, 3); Q = Q[::max(1, len(Q)//90)]
            for z, mal in (('cuerpo', cu), ('cabeza', ca)):
                d = adentro(Q, mal)
                if d.mean() > .12: r.append((f'mano {l} en {z}', 100*d.mean()))
        if s.ropa:
            Q = T[nz == 'Carcaj'].reshape(-1, 3); Q = Q[::max(1, len(Q)//160)]; d = adentro(Q, ca)
            if d.any(): r.append(('carcaj en cabeza', 100*d.mean()))
        y0 = float(T[~np.isin(nz, ['Flecha'])][..., 1].min()*100)
        if y0 < -4: r.append(('bajo el suelo ' + str(nz[T[..., 1].min(1).argmin()]), -y0))
        return r
SIN_ARMA = ('Libre', 'Guardia_libre', 'Caminar_libre', 'Correr_libre', 'Zarpazo1', 'Zarpazo2')
def uno(j):
    q, ropa, c, fps = j; M = uno.m[(q, ropa)]; T = M.a.largo(c); k = max(2, int(round(T*fps))); R = {}
    for i in range(k + 1):
        for nm, v in M.cuadro(M.a.pose(c, T*i/k*.9999), c not in SIN_ARMA): R.setdefault(nm, []).append((T*i/k, v))
    return c, k + 1, R
uno.m = {}
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}; q = [a for a in sys.argv[1:] if not a.startswith('--')][0]; ropa = op.get('ropa', 'superior'); ropa = '' if ropa == 'nada' else ropa; fps = float(op.get('fps', 12)); t0 = time.time(); uno.m[(q, ropa)] = m = Mira(q, ropa); cl = op['solo'].split(',') if 'solo' in op else list(m.a.H); n = mal = 0
    with ProcessPoolExecutor(int(op.get('proc', 2)), mp_context=mp.get_context('fork')) as ex:
        for c, k, R in ex.map(uno, [(q, ropa, c, fps) for c in cl]):
            n += k; mal += len({t for nm, L in R.items() if ' en ' in nm and not nm.startswith('mano') for t, v in L if v > 2}); W_ = sorted(R.items(), key=lambda z: -len(z[1])*max(x[1] for x in z[1]))
            if W_: print('%-20s %3d ' % (c, k) + ' | '.join('%s %.0f (%.2f s) x%d' % (nm, *max(((v, t) for t, v in L)), len(L)) for nm, L in W_[:6]), flush=True)
    print(f'{q} {ropa or "nada"}: {n} cuadros, {mal} con arco, cuerda, flecha o carcaj adentro del cuerpo. {time.time() - t0:.0f} s')
