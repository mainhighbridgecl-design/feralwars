"""Que nada se atraviese en el Husky siberiano: el buscador del Golden Retriever (golden_retriever_despeja.py), en una copia privada, con lo que lleva cada una de sus clases.

    python3 herramientas/husky_siberiano_despeja.py [Clip,Clip]        escribe herramientas/husky_siberiano_despeja.json; los de las otras razas no se tocan

En cada cuadro junta los puntos hundidos (la espada en el muslo, un hacha en el hocico, una mano en el pecho) y busca el movimiento más chico que los saca. Los gestos se revisan con la
ropa del Ninja; el báculo plantado y las hachas clavadas quedan donde él no llega.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from husky_siberiano_copias import copia
GD = copia('golden_retriever_despeja'); D, K = GD.D, GD.K; RUTA = D.RUTA = os.path.join(GD.AQUI, 'husky_siberiano_despeja.json'); D._T = None
for q in (GD.TRONCO, GD.DURO, GD.CABEZA): q.pop('Mochila', None)
for n in ('Torso', 'Pecho'): GD.TRONCO[n] = GD.DURO[n] = .030                                                         # la jaqueta, el abrigo y el arnés van encima
GD.DURO['Mascara'] = GD.CABEZA['Mascara'] = .004; GD.DURO.pop('Nariz', None)
CUELGAN = ('ObiP', 'FrascoS', 'Cascabel', 'CoposC', 'KunaiC', 'FrascoA', 'FrascoB', 'FrascoC', 'Cuaderno', 'HuesoC', 'CuerdaC')
GD.FALDA.clear(); GD.FALDA.update({n: -.030 for n in [f'Faldon{i}' for i in range(4)] + [f'Tira{i}' for i in range(10)] + list(CUELGAN)}); GD.PELO.clear(); GD.PELO.update({n: -.075 for n in [f'{a}{k}' for a in ('Gola', 'Gorja', 'Manto') for k in range(8)]}); GD.COLA.clear(); GD.COLA.update({f'Cola{i}': -.080 for i in range(9)})
_v = {**GD.DURO, **GD.PIERNA, **GD.BR, **GD.FALDA, **GD.PELO, **GD.COLA, 'Tronco': .0, 'Vaina': -.03}; OTRA = {k: v for k, v in _v.items() if k not in ('AntebrazoI', 'Vaina')}
GD.EN.clear(); GD.EN.update({'Mandoble': {**_v, 'Hacha2': .004}, 'Shuriken': {**{k: v for k, v in _v.items() if k not in GD.COLA}, 'AntebrazoD': -.03}, 'Hacha2': {**OTRA, 'AntebrazoI': .003, 'Mandoble': .004}}); GD.VARA_EN = _v
D.SALE.clear(); D.SALE.update({'Levanta': 'Caido', 'Se_duerme': 'Sentado', 'Despierta': 'Dormido', 'Se_para': 'Sentado', 'Aterriza': 'Aire', 'Aterriza_b': 'Aire_b', 'Aterriza_k': 'Aire_k'}); D.LLEGA.clear(); D.LLEGA.update({'Cae': 'Caido', 'Se_duerme': 'Dormido', 'Despierta': 'Sentado', 'Se_sienta': 'Sentado', 'Salto': 'Aire', 'Salto_b': 'Aire_b', 'Salto_k': 'Aire_k'})
D.LETRA.clear(); D.LETRA.update({'I': 'Idle', 'G': 'Guardia', 'L': 'Libre', 'K': 'Guardia_libre', 'b': 'Idle_b', 'h': 'Guardia_b', 'j': 'Idle_k', 'q': 'Guardia_k'}); _aplica, en, APAGADO = GD.aplica, GD.en, GD.APAGADO
def aplica(p, c, e): return _aplica(p, c, getattr(e, 'viejo', e))
GD.aplica = D.aplica = aplica

class Choques(K.Choques):
    """Lo que se ve con la ropa de una clase puesta."""
    def __init__(s, m, clase, modo=''):
        super().__init__(m, 'superior'); c = '' if clase == 'ninja' else '_' + clase; va = {''} | {r + c for r in ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')}; s.caras = {n: [f for f in q['caras'] if (f[3].split('|')[1] if '|' in f[3] else '') in va] for n, q in m.piezas.items()}; s.clase = clase; s.modo = modo
class Despeja(D.Despeja.__mro__[1]):
    def __init__(s, m, ch, C, G):
        super().__init__(m, ch, C, G); s.e = C.E_['nuevo']                                                              # mira al de ahora; las correcciones van en la postura, escrita para el viejo
        for n, k in (('Shuriken', 60), ('Hacha2', 420)): P = ch.puntos(n); s.P[n] = D.raleo(P, k) if len(P) else P
D.Despeja = Despeja
class Clip(GD.Clip):
    def _que(s, p):
        """Lo que lleva en la mano derecha y lo que lleva en la izquierda."""
        c = s.D.ch.clase; f = lambda k, i=0: float(p[k][i])
        if s.libre: return None, None, False
        return ('Mandoble' if f('espL') < .5 and f('enfu') < .5 and f('tamE') > .5 else None), ('Shuriken' if c == 'ninja' and f('shu') > .5 else 'Hacha2' if c == 'berserker' and f('hacL') < .5 else None), False
D.Clip = GD.Clip = Clip
CU, BZ = list(GD.DURO) + list(GD.PIERNA), list(GD.BR)
PARES = GD.PARES = D.K.PARES = [('el arma en el cuerpo', ['Mandoble', 'Hacha2'], CU, .004), ('el arma en los brazos', ['Mandoble', 'Hacha2'], BZ, .006), ('un hacha en la otra', ['Mandoble'], ['Hacha2'], .006), ('el copo en el cuerpo', ['Shuriken'], CU, .010), ('brazos en el cuerpo', ['ManoD', 'ManoI', 'DedosD', 'DedosI', 'AntebrazoD', 'AntebrazoI'], list(GD.DURO), .018)]
def pasadas(clips):
    """[(clase, modo, clips)]: con qué ropa y qué armas se revisa cada animación."""
    import husky_siberiano_brujo as BR, husky_siberiano_berserker as BE, husky_siberiano_clips as C
    n = lambda q: q[0].replace('_loop', ''); b = {n(q) for q in BR.clips()}; k = {n(q) for q in BE.clips()}; clips = [q for q in clips if not C.VARIANTES(q)]; return [('ninja', '', [q for q in clips if q not in b and q not in k]), ('brujo', '', [q for q in clips if q in b]), ('berserker', '', [q for q in clips if q in k])]

if __name__ == '__main__':
    import husky_siberiano_vivo as G, husky_siberiano_clips as C, husky_siberiano_despeja as YO
    K = YO.K; M = YO.D; K.H = .010; K.Bulto.__init__.__defaults__ = (.010,)                                             # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] not in ('', '-') else None; pr = int(os.environ.get('PROCESOS', '4')); t0 = time.time(); m = G.construir(False, escala=1.0, luz_=0); e = C.preparar(m, G)[0]
    import husky_siberiano_pelea as PE, husky_siberiano_gestos as GE, husky_siberiano_brujo as BR, husky_siberiano_berserker as BE         # sus posturas se miden con el esqueleto ya armado
    sal = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(YO.RUTA)).items()} if solo and os.path.exists(YO.RUTA) else {}
    for clase, modo, L in YO.pasadas([q[0].replace('_loop', '') for q in C.clips(e, G)]):
        L = [n for n in L if solo is None or n in solo]
        if not L: continue
        ch = YO.Choques(m, clase, modo); print('==', clase, modo, len(L), '%.0f s' % (time.time() - t0), flush=True); sal, mal = M.todo(m, ch, C, G, (PE, GE, BR, BE), solo=set(L), viejo=sal, procesos=pr); M.guarda(sal, YO.RUTA)
    print('%.0f s' % (time.time() - t0))
