"""arma.py luz pose…: arma cada pose y la guarda lista para fotografiar. quieto-puerta = quieto sin la puerta; hoy = el de vóxeles; gato y gata = los bocetos de los
Maine Coon; gato_solo y gato_vestido = el Maine Coon del juego, para comparar."""
import sys, time, numpy as np
import cumbre; F = cumbre.F; import mastin_tibetano as G
def gato_real(p, r):
    """El Maine Coon terminado, el del juego, en su reposo y a la escala de los bocetos: gato_solo sin nada y sin espada, gato_vestido completo. Es la vara: todo boceto nuevo se mira al lado de este."""
    import importlib, choques; solo = p == 'gato_solo'; clip = 'Libre' if solo else 'Idle'; m = importlib.import_module('maine_coon_vivo').construir(True, solo=[clip]); ch = choques.Choques(m, '' if solo else 'superior'); W, X = ch.mundo({c[0].replace('_loop', ''): c for c in m.clips}[clip][2](1.0)); T_, C_, E_, M_ = [], [], [], []
    for n in ch.vis:
        if solo and any(k in n for k in ('Mandoble', 'Cinta', 'Cascabel')): continue
        T = []
        for f in ch.caras[n]:
            P = np.asarray(f[0], float); q = m.mats[f[3]]
            for a in range(1, len(P) - 1): T.append((P[0], P[a], P[a + 1])); C_.append(np.asarray(f[2], float)[:3]*np.array(q['base'])); E_.append(np.array(q['emis'], float)*q['fuerza'] if q['emis'] is not None else np.zeros(3)); M_.append(1.0 if q['met'] >= .3 else 0.0)
        if not T: continue
        P = np.array(T).reshape(-1, 3)
        if n in m.blandas:                                                                                               # lo blando sigue a varios huesos a la vez
            B, w = m.blandas[n](P/m.escala); w = np.asarray(w, float); Q = np.zeros((len(P), 3))
            for k, b in enumerate(B): Q += w[:, k:k + 1]*((P - ch.pv[b]) @ W[b].T + X[b])
            Q /= np.maximum(1e-9, w.sum(1, keepdims=True))
        else: Q = (P - ch.pv[n]) @ W[n].T + X[n]
        T_.append(Q.reshape(-1, 3, 3))
    np.savez(r, np.concatenate(T_).astype(np.float32)/.78, np.array(C_, np.float32), np.array(E_, np.float32), np.array(M_, np.float32)); print(p, sum(len(t) for t in T_), flush=True)
def uno(p, luz):
    r = F.TMP + f'/M/{p}.npz'; t = time.time()
    if p == 'hoy':
        A = F.HERR + '/../arte3d/'; P = [F.de_glb(A + 'personajes/perro_mastin_tibetano/quieto.glb')] + [F.de_glb(A + f'caras/perro_mastin_tibetano/{n}.glb') for n in ('vestida_ojos_0', 'vestida_boca_0')]; q = [np.concatenate([x[i] for x in P]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(r, *q); return
    if p == 'gato': import maine_coon as E; F.guarda(E.construir('quieto', luz), r); return
    if p == 'gata': import maine_coon_hembra as E; F.guarda(E.construir('quieta', luz), r); return
    if p in ('gato_solo', 'gato_vestido'): gato_real(p, r); return
    if p == 'dentro':                                                                                                    # la puerta sola, clavada en la nieve, para mirarla por la espalda
        from prismas import Modelo, V
        m = Modelo('Puerta', 5); G.materiales(m); G.puerta(m, V(0, .735, 0), V(0, 0, 1), nieve=1.0); m.hornear_luz(sin_mats=G.LUCES, dirs=luz); F.guarda(m, r); np.savez(F.TMP + '/M/dentro_luz.npz', luz=np.array(m.luz_farol, float)); return
    q, ojo = p.split('+') if '+' in p else (p, None)
    if ojo: d = G.POSES[q](); d['p'] = G.con(d['p'], **{k: dict(c=1.0, m=.66)[ojo] for k in ('parpadoD', 'parpadoI')}); G.POSES[q] = lambda: d                       # firme+c, firme+m: la misma postura con los ojos cerrados o a medio cerrar, para el pestañeo
    m = G.construir(q.split('-')[0], luz, tuple(q.split('-')[1:]))
    if ojo:                                                                                                             # con el párpado abajo se apaga el brillo, que si no asoma por delante
        for l in 'DI': z = m.piezas['Pupila' + l]; z['caras'] = [] if ojo == 'c' else [f for f in z['caras'] if f[3] != 'Brillo']
    F.guarda(m, r); np.savez(F.TMP + f'/M/{p}_luz.npz', luz=np.array(getattr(m.pose, 'luz', None) if getattr(m.pose, 'luz', None) is not None else (m.luz_farol if getattr(m, 'luz_farol', None) is not None else (0, -99, 0)), float))
    N = [n for n in m.orden if m.piezas[n]['caras']]; E = m.pose; np.savez(F.TMP + f'/M/{p}_piezas.npz', n=np.array(N), c=np.array([sum(len(f[0]) - 2 for f in m.piezas[n]['caras']) for n in N]), pos=np.array([E.pos.get(n, (0, 0, 0)) for n in N], float), W=np.array([E.W.get(n, np.eye(3)) for n in N], float)); print(p, len(F.abre(r)[0]), round(time.time() - t, 1), flush=True)      # qué triángulos son de qué pieza y dónde quedó: con eso vuelta.py lo hace respirar
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: [f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]]
