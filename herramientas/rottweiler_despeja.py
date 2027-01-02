"""Que nada se atraviese en el Rottweiler: el buscador del Golden Retriever (golden_retriever_despeja.py), en una copia privada, con sus dos hachas.

    python3 herramientas/rottweiler_despeja.py [Clip,Clip]        escribe herramientas/rottweiler_despeja.json; los de las otras razas no se tocan

En cada cuadro junta los puntos hundidos (un hacha en un cuerno, un puño en el mandil) y busca el movimiento más chico que los saca.
"""
import json, os, sys, time, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rottweiler_copias import copia
MC = copia('maine_coon_despeja'); GD = copia('golden_retriever_despeja', golden_retriever_copias=types.SimpleNamespace(copia=lambda n, **k: MC if n == 'maine_coon_despeja' else copia(n, **k)))
D, K = GD.D, GD.K; RUTA = D.RUTA = os.path.join(GD.AQUI, 'rottweiler_despeja.json'); D._T = None
for q in (GD.TRONCO, GD.DURO, GD.CABEZA): q.pop('Mochila', None); q.pop('Peto', None); q.pop('Nariz', None)
ROPA = {n: .012 for n in ('Mandil', 'Puerta', 'Fuelle', 'FuelleT', 'Collar')}; GD.TRONCO.update(ROPA); GD.DURO.update(ROPA)       # el mandil, el horno y el fuelle son parte de él
CUELGAN = ('Tenazas', 'Carbon', 'Lena', 'Tira0', 'Tira1', 'Tira2', 'Broche', 'Bolsa')
GD.FALDA.clear(); GD.FALDA.update({n: -.030 for n in CUELGAN}); GD.PELO.clear(); GD.PELO.update({n: -.075 for n in [f'{a}{k}' for a in ('Gola', 'Gorja') for k in range(8)]}); GD.COLA.clear(); GD.COLA.update({f'Cola{i}': -.080 for i in range(9)})
_v = {**GD.DURO, **GD.PIERNA, **GD.BR, **GD.FALDA, **GD.PELO, **GD.COLA}; OTRA = {k: v for k, v in _v.items() if k != 'AntebrazoI'}
GD.EN.clear(); GD.EN.update({'Mandoble': {**_v, 'Hacha2': .004}, 'Hacha2': {**OTRA, 'AntebrazoI': .003, 'Mandoble': .004}}); GD.VARA_EN = _v
D.SALE.clear(); D.SALE.update({'Levanta': 'Caido', 'Se_duerme': 'Sentado', 'Despierta': 'Dormido', 'Se_para': 'Sentado', 'Aterriza': 'Aire'}); D.LLEGA.clear(); D.LLEGA.update({'Cae': 'Caido', 'Se_duerme': 'Dormido', 'Despierta': 'Sentado', 'Se_sienta': 'Sentado', 'Salto': 'Aire'}); D.LETRA.clear(); D.LETRA.update({'I': 'Idle', 'G': 'Guardia', 'L': 'Libre', 'K': 'Guardia_libre'})
aplica, en, APAGADO = GD.aplica, GD.en, GD.APAGADO

class Choques(K.Choques):
    """Lo que se ve con todo puesto."""
    def __init__(s, m, clase='berserker', modo=''): super().__init__(m, 'superior'); va = {'', 'armadura', 'pantalones', 'zapatos', 'casco', 'arma'}; s.caras = {n: [f for f in q['caras'] if (f[3].split('|')[1] if '|' in f[3] else '') in va] for n, q in m.piezas.items()}; s.clase = clase; s.modo = modo
class Despeja(D.Despeja.__mro__[1]):
    def __init__(s, m, ch, C, G): super().__init__(m, ch, C, G); P = ch.puntos('Hacha2'); s.P['Hacha2'] = D.raleo(P, 420)
D.Despeja = Despeja
class Clip(GD.Clip):
    def _que(s, p):
        """Lo que lleva en la mano derecha y lo que lleva en la izquierda."""
        f = lambda k, i=0: float(p[k][i]); return (None, None, False) if s.libre else (('Mandoble' if f('espL') < .5 and f('tamE') > .5 else None), ('Hacha2' if f('hacL') < .5 else None), False)
D.Clip = GD.Clip = Clip
CU, BZ = list(GD.DURO) + list(GD.PIERNA), list(GD.BR)
PARES = GD.PARES = D.K.PARES = [('el hacha en el cuerpo', ['Mandoble', 'Hacha2'], CU, .004), ('el hacha en los brazos', ['Mandoble', 'Hacha2'], BZ, .006), ('un hacha en la otra', ['Mandoble'], ['Hacha2'], .006), ('brazos en el cuerpo', ['ManoD', 'ManoI', 'DedosD', 'DedosI', 'AntebrazoD', 'AntebrazoI'], list(GD.DURO), .018)]

if __name__ == '__main__':
    import rottweiler_vivo as G, rottweiler_clips as C, rottweiler_pelea as PE, rottweiler_gestos as GE, rottweiler_despeja as YO
    K = YO.K; M = YO.D; K.H = .010; K.Bulto.__init__.__defaults__ = (.010,)                                             # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] not in ('', '-') else None; pr = int(os.environ.get('PROCESOS', '2')); t0 = time.time(); m = G.construir(False, escala=1.0, luz_=0); e = C.preparar(m, G)[0]
    sal = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(YO.RUTA)).items()} if solo and os.path.exists(YO.RUTA) else {}
    ch = YO.Choques(m); print('piezas listas, %.0f s' % (time.time() - t0), flush=True)
    if '--mide' in sys.argv:                                                                                            # solo mirar cómo está, sin arreglar nada
        G_ = M.Despeja(m, ch, C, G)
        for q in C.clips(e, G):
            n = q[0].replace('_loop', '')
            if solo and n not in solo: continue
            r = YO.Clip(G_, n, q[1], q[2], libre=M.sin_espada(n), bucle=q[0].endswith('_loop'), fps=30).mide(); print('%-18s' % n, ' | '.join('%s %.1f a los %.2f (%s-%s) x%d' % (k, *(lambda p: (p[1], p[0], p[2], p[3]))(max(v, key=lambda z: z[1])), len(v)) for k, v in sorted(r.items(), key=lambda z: -max(x[1] for x in z[1])) if max(x[1] for x in v) >= 1.0) or 'limpia', flush=True)
    else: sal, mal = M.todo(m, ch, C, G, (PE, GE), solo=set(solo) if solo else None, viejo=sal, procesos=pr); M.guarda(sal, YO.RUTA)
    print('%.0f s' % (time.time() - t0))
