"""python3 filma.py carpeta W H spp [paso/resto] toma[:t0,t1,...] ...   (sin tiempos = la toma entera). Salta los cuadros que ya existen."""
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import esmeralda_cine as K; import esmeralda_guion
d, W, H, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(d, exist_ok=True); a = sys.argv[5:]; m, q = (1, 0)
if '/' in a[0]: m, q = map(int, a[0].split('/')); a = a[1:]
c = K.Cine(W, H, spp)
G = esmeralda_guion; peli = a[0] in ('todo', 'peli')
for it in (G.PELI if a == ['todo'] else a[1:] if a[0] == 'peli' else a):
    n, _, ts = it.partition(':'); i0, i1 = G.tramo(n) if peli else (0, int(round(K.TOMAS[n][0]*K.FPS))); cu = [int(round(float(x)*K.FPS)) for x in ts.split(',')] if ts else [i for i in range(i0, i1) if i % m == q and not os.path.exists(f'{d}/{n}_{i:04d}.jpg')]
    try: (c.rueda(n, cu, d, dice=bool(ts)) if cu else None); print('lista', n, len(cu), flush=True)
    except Exception: traceback.print_exc()
