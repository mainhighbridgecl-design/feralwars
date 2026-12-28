"""Que nada se atraviese en el Berserker ni en el Chamán: el mismo buscador del Paladín, con su ropa puesta y sus armas en la mano.

    python3 herramientas/mastin_tibetano_clases_despeja.py berserker|chaman [Clip,Clip] [--mide]        escribe mastin_tibetano_despeja_<clase>.json; --mide solo cuenta lo que hay

--piso dice cuánto se entierra cada arma en cada animación.
"""
import importlib, json, os, sys, time, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mastin_tibetano_vivo as G, mastin_tibetano_clips as C, mastin_tibetano_pelea as PE, mastin_tibetano_clases as Q
MOD = {'berserker': 'mastin_tibetano_berserker', 'chaman': 'mastin_tibetano_chaman'}
def graba(mods):
    """Que cada animación recuerde en qué segundos tiene posturas escritas a mano; cada archivo con su propia manera de unirlas."""
    for q in mods:
        o = q.claves
        if getattr(o, 'graba', False): continue
        def f(L, *a, _o=o, **k): g = _o(L, *a, **k); g.claves_ = [x[0] for x in L]; return g
        f.graba = True; q.claves = f
def prepara(clase):
    sys.path.insert(0, '/tmp/mastin'); import cla; m, _ = cla.arma(clase, False); e, ine = C.preparar(m, G); K = importlib.import_module(MOD[clase]); Q.alma(e, ine, clase, K); DES = Q.despeja(clase); DES.K.H = .010; DES.K.Bulto.__init__.__defaults__ = (.010,)
    ch = DES.K.Choques(m, 'superior'); va = cla.se_ven(clase, {r: 'superior' for r in cla.R}); ch.caras = {n: [f for f in q['caras'] if G.ranura_de(f[3]) in va] for n, q in m.piezas.items()}; ch.B, ch.Q, ch.te = {}, {}, {}; return m, e, ine, K, DES, ch
def piso(e, L, ch, fps=30):
    """[(cuánto se entierra, cuándo, qué arma)] de cada clip."""
    for n, T, f, *_ in L:
        r = {}; e._mem = {}; e._dt = 1/fps
        for i in range(int(T*fps) + 1):
            o, W, X = e.resolver(f(min(T, i/fps)))
            for a in ('Mandoble', 'Puerta'):
                P = ch.puntos(a)
                if len(P): y = float((P @ W[a][1]).min() + X[a][1]); r[a] = min(r.get(a, (9, 0)), (y, i/fps))
        e._dt = None; m_ = [(a, *v) for a, v in r.items() if v[0] < -.02]
        if m_: print('%-18s' % n, ' '.join('%s %.2f a los %.2f' % q for q in m_), flush=True)
if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; clase = ar[0]; solo = ar[1].split(',') if len(ar) > 1 else None; t0 = time.time(); m, e, ine, K, DES, ch = prepara(clase)
    if '--piso' in sys.argv:
        if '--solo' in sys.argv: DES.D.APAGADO = True
        piso(e, Q.clips(K, e, clase), ch)
    elif '--mide' in sys.argv:                                                                                           # rápido: lo que se atraviesa ahora, en cm
        import multiprocessing; DES.D.APAGADO = '--crudo' in sys.argv; L = [q for q in Q.clips(K, e, clase) if solo is None or q[0].replace('_loop', '') in solo]; DD = DES.D.Despeja(m, ch, C, G); [DD.solido(x) for x in ('Torso', 'Pecho', 'Cabeza')]
        def uno(i):
            n, T, f, fx, fps, u = L[i]; q = DES.Clip(DD, n, T, f, bucle=n.endswith('_loop'), fps=20); q.c[:] = 0; q.pose = lambda i_, c=None: f(q.T*i_/q.K); r = q.mide(); return n, ' | '.join('%s %.1f a los %.2f (%s-%s) x%d' % (k, *(lambda z: (z[1], z[0], z[2], z[3]))(max(v, key=lambda z: z[1])), len(v)) for k, v in sorted(r.items(), key=lambda z: -max(x[1] for x in z[1])) if max(x[1] for x in v) >= 3.0) or 'limpia'
        with multiprocessing.get_context('fork').Pool(2) as po: [print('%-18s' % n, r, flush=True) for n, r in po.imap(uno, range(len(L)))]
    else:
        graba((C, PE, K)); D = DES.D; D.graba_claves = lambda *a: None; D.SALE = {'Levanta': 'Caido', 'Aterriza': 'Aire'}; D.LLEGA = {'Cae': 'Caido', 'Salto': 'Aire'}; C2 = types.SimpleNamespace(E_=C.E_, clips=lambda e_, R: Q.clips(K, e, clase))
        viejo = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(DES.RUTA)).items()} if solo and os.path.exists(DES.RUTA) else None; sal, mal = D.todo(m, ch, C2, G, (), solo=solo, viejo=viejo); D.guarda(sal, DES.RUTA)
    print('%.0f s' % (time.time() - t0))
