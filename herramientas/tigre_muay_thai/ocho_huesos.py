"""Cómo se mueve Ocho en el juego: el esqueleto de bipedo.py, la cola, y lo que cuelga con su propio peso (cintas, sogas, faja, collares, guirnalda, orejas, bigotes)."""
from ocho_modelo import *
from bipedo import Bipedo, Inercia, Cadena, posturas, pie, mano, espejo, hornear, mezcla
import bipedo
from poses import POSES, PD, PI, g_, GD, GI, adapta, ORIG
import tigre_huesos as TH
EJE_OJO_J = {}
for l, s in (('D', 1), ('I', -1)): n, la, u = tigre_cabeza.eje_ojo(s); la = la if np.dot(np.cross(la, u), n) > 0 else -la; EJE_OJO_J[l] = (CO[l], n, la, u, .06)
BASE = dict(TH.BASE, cola=(0, 0, 0, 0), onda=(0.0, 0.0), garras=0.0)          # cola: (alza, lado, enrosca, estira); onda: (cuánto, en qué parte de la vuelta va)
ATRASO = dict(cabeza=.03, torso=.02, manoD=.0, manoI=.0, orejaD=.05, orejaI=.05, cola=.10)
con, mas, claves = posturas(BASE, ATRASO)
P_ = {n: con(**{k: v for k, v in d['p'].items()}) for n, d in POSES.items()}
CARA = dict(calma=dict(parpadoD=.22, parpadoI=.22, cenoD=5, cenoI=5, boca=0, cejaD=0, cejaI=0), fiero=dict(parpadoD=.30, parpadoI=.30, cenoD=17, cenoI=17, boca=0), ruge=dict(parpadoD=.16, parpadoI=.16, cenoD=22, cenoI=22, boca=31, nariz=-10, bigoteD=(-8, 10, 0), bigoteI=(-8, 10, 0), orejaD=(-22, 14, 0), orejaI=(-22, 14, 0)),
    aprieta=dict(parpadoD=.42, parpadoI=.42, cenoD=21, cenoI=21, boca=9, nariz=-6, orejaD=(-30, 10, 0), orejaI=(-30, 10, 0)), feliz=dict(parpadoD=1.0, parpadoI=1.0, cenoD=-8, cenoI=-8, cejaD=.13, cejaI=.13, boca=22, bigoteD=(0, -6, 12), bigoteI=(0, -6, 12)),
    duele=dict(parpadoD=.92, parpadoI=.86, cenoD=-14, cenoI=-14, boca=20, orejaD=(-34, 26, 0), orejaI=(-34, 26, 0)), susto=dict(parpadoD=0, parpadoI=0, cenoD=-16, cenoI=-16, cejaD=.20, cejaI=.20, ojo=1.10, boca=14, orejaD=(8, -4, 0), orejaI=(8, -4, 0)))
def cara(p, n, **k): return con(p, **{**CARA[n], **k})
def _cola(b, p, poner, o, W, pos):
    al, la, en, es = p['cola']; am, fa = p['onda']
    for i in range(9): u = i/8; f = TAU*(fa - .42*u); poner(f'Cola{i}', giro(x=al*(.34 if i == 0 else .11) + en*(u - .35)*.9 + am*.35*math.sin(f*2 + 1)*u, y=la*(.30 if i == 0 else .12) + am*(1.0 + 1.1*u)*math.sin(f)))
def punta_(m, P, n): V_ = np.concatenate([(f.V if isinstance(f, Bloque) else np.asarray(f[0])) for f in m.piezas[n]['caras']]).astype(float) - P[n]; d = np.linalg.norm(V_, axis=1); return V_[d > np.percentile(d, 70)].mean(0)
class Ocho:
    def __init__(s, m, codos=30):
        s.m = m; s.e = Bipedo(m, 'Ocho', TH.EJES_MANO, EJE_OJO_J, centro=(0, .78, 0), planta=(0, -.080*TH.GF, .125*TH.GF), parpado=62, rodillas=.24, codos=codos, extras=_cola); P = s.e.P
        fin = lambda n: np.asarray(m.caminos[n][-1], float); pu = lambda n, k: [f'{n}{i}' for i in range(k)]
        cad = [Cadena(s.e, pu('Cola', 9), fin('Cola'), hz=(6.0, 3.0), amortigua=.34, aire=.8, peso=.0, tope=.42, base=.50, suelo=.055)]
        for l in 'DI': cad += [Cadena(s.e, pu('Cinta' + l, 3), fin('Cinta' + l), hz=(1.7, 1.1), amortigua=.24, aire=2.4, peso=.55, tope=.85, base=1.0), Cadena(s.e, pu('Soga' + l, 2), fin('Soga' + l), hz=(1.8, 1.4), amortigua=.22, aire=1.0, peso=.9, tope=.9, base=1.3), Cadena(s.e, pu('Lazo' + l, 2), fin('Lazo' + l), hz=(1.9, 1.4), amortigua=.22, aire=1.6, peso=.8, tope=.9, base=1.2)]
        cad += [Cadena(s.e, pu('Faja', 3), fin('Faja'), hz=(1.5, 1.2), amortigua=.28, aire=1.4, peso=.85, tope=.7, base=.9, choca=s._piernas), Cadena(s.e, pu('Colgante', 2), fin('Colgante'), hz=(2.0, 1.7), amortigua=.24, aire=.8, peso=.8, tope=.6, base=.5)]
        n1 = [(f'Collar{i}', np.array([0, -.11, 0]) + V(P[f'Collar{i}'][0], 0, P[f'Collar{i}'][2])*.12, 0, 2.6, 46, .5, 1.0, .02) for i in range(5)]
        for l in 'DI': n1 += [('Oreja' + l, punta_(m, P, 'Oreja' + l), 6.5, .26, 20, .5, .1, -1), ('Bigote' + l, punta_(m, P, 'Bigote' + l), 7.5, .20, 16, 1.0, .1, -1)]
        s.ine = Inercia(s.e, [n1], cadenas=cad)
    def _piernas(s, W, pos): return [((pos['Muslo' + l] + pos['Canilla' + l])/2, W['Muslo' + l], np.array([.135, .26, .135])) for l in 'DI']
    def quieto(s, p):
        """La postura con lo que cuelga ya en su lugar (para mirar poses)."""
        s.ine.reinicia()
        for i in range(90): r = s.ine.paso(p, 1/60)
        return r[0]
