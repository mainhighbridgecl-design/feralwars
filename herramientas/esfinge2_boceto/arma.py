"""arma.py luz quien-pose…: arma cada uno en su pose y lo guarda listo para fotografiar en /tmp/esfinge/M2 (el-quieto, ella-quieto…)."""
import os, sys, time; A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(A), 'esfinge_boceto')]
import foto as F, esfinge2 as G
os.makedirs(F.TMP + '/M2', exist_ok=True)
for p in sys.argv[2:]:
    t = time.time(); q = p.split('-'); m = G.construir(q[0], q[1], int(sys.argv[1]), tuple(q[2:])); F.guarda(m, F.TMP + f'/M2/{p}.npz'); print(p, len(F.abre(F.TMP + f'/M2/{p}.npz')[0]), round(time.time() - t, 1))
