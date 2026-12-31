"""Qué se atraviesa en el Siamés monje: puños, palmas y brazales con la cabeza y el cuerpo, y las piernas por fuera de la túnica. Las cuentas son las de esfinge_choques.py.

    python3 siames_choques.py el|ella [--solo=Ataque1,Idle] [--fps=12]
"""
import os, sys
os.environ['ESF_DATOS'] = os.environ.get('SIAMES_DATOS', '/tmp/evj'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import negro_choques as NC; from negro_choques import *
class Mira(NC.Mira):
    def cuadro(s, p, arma=True):
        a = s.a; W, X = a.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, a.pv); ve = a.caras(s.ropa) & (np.abs(W).max((1, 2)) > .01)[a.B[::3, 0]]; q = np.nonzero(ve)[0]; v = (q[:, None]*3 + np.arange(3)).ravel(); P, B, w = f32(a.T.reshape(-1, 3)[v]), np.ascontiguousarray(a.B[v]), f32(a.W[v]); o = np.zeros_like(P); Mf = f32(M); CI._lib().dobla(len(P), pt(P), pt(B), pt(w), pt(Mf), pt(o)); T = o.reshape(-1, 3, 3); nz = s.nom[s.pz[q]]; r = []; hb = s.nom[a.B[v].reshape(len(q), 3, -1)[:, 0, 0]]; cu_ = {l: T[(nz == 'Piel') & ~np.isin(hb, ('Brazo' + l, 'Antebrazo' + l, 'Mano' + l, 'Dedos' + l))] for l in 'DI'};          # el puño siempre toca su propia muñeca: eso no cuenta
        ca = T[nz == 'PielCabeza']
        for l in 'DI':
            for nm, pz in (('mano', ('Dedos' + l, 'Puntas' + l, 'Pulgar' + l)), ('puño', ('PunoS' + l,)), ('brazal', ('CuerdaS' + l,))):
                Q = T[np.isin(nz, pz)].reshape(-1, 3); Q = Q[::max(1, len(Q)//90)]
                if not len(Q): continue
                for z, mal in (('cuerpo', cu_[l]), ('cabeza', ca)):
                    d = adentro(Q, mal) if not (nm == 'brazal' and z == 'cuerpo') else np.zeros(1, bool)          # el brazal rodea el antebrazo
                    if d.mean() > .12: r.append((f'{nm} {l} en {z}', 100*d.mean()))
        y0 = float(T[..., 1].min()*100)
        if y0 < -4: r.append(('bajo el suelo ' + str(nz[T[..., 1].min(1).argmin()]), -y0))
        return r
if __name__ == '__main__': NC.Mira = Mira; src = open(NC.__file__).read(); exec(compile(src[src.index("if __name__ == '__main__':"):], 'negro_choques', 'exec'), dict(vars(NC), __name__='__main__', Mira=Mira))
