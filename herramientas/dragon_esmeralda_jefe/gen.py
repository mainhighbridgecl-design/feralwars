import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esmeralda as e, pickle
D=e.construir(); pickle.dump(D.g,open('/tmp/esm_g.pkl','wb')); pickle.dump(dict(H=e.H,NOM=e.NOM,anclas=D.anclas,EJE=e.EJE),open('/tmp/esm_h.pkl','wb'))
