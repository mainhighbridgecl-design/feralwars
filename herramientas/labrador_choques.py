"""Qué se atraviesa en el Labrador brujo: el báculo y su calavera con el cuerpo, la cabeza y la ropa; las manos con la cara y el cuerpo; las alas de ella y la capa con la cabeza; y lo que se hunde en el suelo.
Las cuentas son las de esfinge_choques.py: la piel y la tela se doblan enteras en cada cuadro y se pregunta por cada punto si quedó adentro.

    python3 labrador_choques.py el|ella [--solo=Ataque1,Idle] [--fps=12] [--ropa=superior] [--cada]
"""
import os, sys, time
os.environ['ESF_DATOS'] = os.environ.get('LABRADOR_DATOS', '/tmp/evk'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import esfinge_choques as EC; from esfinge_choques import *
TELAS = ('TunicaA', 'TunicaT', 'Picos', 'EstolaA', 'MangaA', 'CuelloA', 'CostillasA', 'EspinazoA', 'PelusaA', 'Capa', 'AlitaA', 'TulipanH', 'DiademaA', 'Frasco', 'SartaA', 'FajaA', 'BrocheA', 'Bombacho')
EC.TELAS = TELAS
_Mira = EC.Mira
class Mira(_Mira):
    def cuadro(s, p, manos=True):
        r = _Mira.cuadro(s, p, manos); a = s.a; W, X = a.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, a.pv); viva = np.abs(W).max((1, 2)) > .01; ve = a.caras(s.ropa) & viva[a.B[::3, 0]]; q = np.nonzero(ve)[0]; v = (q[:, None]*3 + np.arange(3)).ravel(); P, B, w = f32(a.T.reshape(-1, 3)[v]), np.ascontiguousarray(a.B[v]), f32(a.W[v]); o = np.zeros_like(P); Mf = f32(M); CI._lib().dobla(len(P), pt(P), pt(B), pt(w), pt(Mf), pt(o)); T = o.reshape(-1, 3, 3); nz = s.nom[s.pz[q]]
        cu, ca = T[nz == 'Piel'], T[nz == 'PielCabeza']
        for nm, pz, cada in (('luna', ('Cubo', 'FarolB', 'Papeles', 'OrbitaA'), 160), ('campanas', tuple(f'Campana{i}' for i in range(4)), 80), ('ala D', ('AlitaAD', 'Capa0D', 'Capa1D', 'Capa2D'), 320), ('ala I', ('AlitaAI', 'Capa0I', 'Capa1I', 'Capa2I'), 320)):
            Q = T[np.isin(nz, pz)].reshape(-1, 3)
            if not len(Q): continue
            Q = Q[::max(1, len(Q)//cada)]
            for z, mal in (('cabeza', ca),) if nm[:3] == 'ala' else (('cabeza', ca), ('cuerpo', cu)):
                d = adentro(Q, mal)
                if d.mean() > (.03 if nm[:3] != 'ala' else .02): r.append((f'{nm} en {z}', 100*d.mean(), s.cerca(Q[d].mean(0), W, X)))
        y = T[..., 1].min(1)*a.esc*100; j = y.argmin()
        if y[j] < -5: r.append(('bajo el suelo ' + str(nz[j]), -float(y[j]), ''))
        return r
if __name__ == '__main__': EC.Mira = Mira; src = open(EC.__file__).read(); exec(compile(src[src.index("if __name__ == '__main__':"):], 'esfinge_choques', 'exec'), dict(vars(EC), __name__='__main__', Mira=Mira))
