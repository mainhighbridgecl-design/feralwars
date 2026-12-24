"""extra.py Accion [n] : lo que lleva esa toma (muñeco, luz, viento...), en json, para pasos.py"""
import sys, json; sys.path.insert(0, '/tmp/lobo'); import guion as Q
g = [q for q in Q.G if q['anim'] == sys.argv[1]][int(sys.argv[2]) if len(sys.argv) > 2 else 0]; print(json.dumps({k: v for k, v in g.items() if k not in ('tit', 'anim', 't0', 't1', 'cam', 'cam2', 'corte', 'mezcla')}))
