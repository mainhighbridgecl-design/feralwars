"""arma.py luz quien-pose…: arma cada uno en su pose y lo guarda listo para fotografiar en /tmp/esfinge/M (el-quieto, ella-quieto…)."""
import sys, time, foto as F, esfinge as G
for p in sys.argv[2:]:
    t = time.time(); q = p.split('-'); m = G.construir(q[0], q[1], int(sys.argv[1]), tuple(q[2:])); F.guarda(m, F.TMP + f'/M/{p}.npz'); print(p, len(F.abre(F.TMP + f'/M/{p}.npz')[0]), round(time.time() - t, 1))
