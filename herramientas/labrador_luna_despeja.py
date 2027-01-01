"""Que nada se atraviese en el Labrador: el buscador del Golden Retriever (golden_retriever_despeja.py), en una copia privada, con lo que lleva cada una de sus clases.

    python3 herramientas/labrador_luna_despeja.py [Clip,Clip]        escribe herramientas/labrador_luna_despeja.json; los de las otras razas no se tocan

En cada cuadro junta los puntos hundidos (el báculo en el muslo, el trabuco en el hocico, una mano en la guata) y busca el movimiento más chico que los saca. Mira el cuerpo de
ahora; las correcciones van en la postura, que está escrita para el viejo. Los gestos se revisan con la ropa del Brujo.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from labrador_luna_copias import copia, COPIAS
GD = copia('golden_retriever_despeja', golden_retriever_copias=COPIAS); D, K = GD.D, GD.K; RUTA = D.RUTA = os.path.join(GD.AQUI, 'labrador_luna_despeja.json'); D._T = None
for q in (GD.TRONCO, GD.DURO, GD.CABEZA): q.pop('Mochila', None); q.pop('Peto', None)
for n in ('Torso', 'Pecho', 'Cadera'): GD.TRONCO[n] = GD.DURO[n] = .034                                                # la toga, el chaleco y el panel van encima
GD.DURO.pop('Nariz', None)
CUELGAN = ('Libro', 'Ollita', 'Calabacin', 'Saquito', 'SaquitoR', 'Farol')
GD.FALDA.clear(); GD.FALDA.update({n: -.035 for n in CUELGAN}); GD.PELO.clear(); GD.PELO.update({n: -.075 for n in [f'{a}{k}' for a in ('Gola', 'Gorja') for k in range(8)]}); GD.COLA.clear(); GD.COLA.update({f'Cola{i}': -.080 for i in range(9)})
_v = {**GD.DURO, **GD.PIERNA, **GD.BR, **GD.FALDA, **GD.PELO, **GD.COLA}
GD.EN.clear(); GD.EN.update({'Mandoble': _v, 'Escopeta': {k: v for k, v in _v.items() if k not in CUELGAN}, 'PistolaD': {**GD.DURO, **GD.PIERNA, **{k: v for k, v in GD.BR.items() if k != 'AntebrazoD'}}, 'PistolaI': {**GD.DURO, **GD.PIERNA, **{k: v for k, v in GD.BR.items() if k != 'AntebrazoI'}}}); GD.VARA_EN = _v
for d, r in ((D.SALE, {'Levanta': 'Caido', 'Se_duerme': 'Sentado', 'Despierta': 'Dormido', 'Se_para': 'Sentado', 'Aterriza': 'Aire', 'Aterriza_r': 'Aire_r', 'Tiro_cabeza': 'Apunta'}), (D.LLEGA, {'Cae': 'Caido', 'Se_duerme': 'Dormido', 'Despierta': 'Sentado', 'Se_sienta': 'Sentado', 'Salto': 'Aire', 'Salto_r': 'Aire_r'}), (D.LETRA, {'I': 'Idle', 'G': 'Guardia', 'L': 'Libre', 'K': 'Guardia_libre', 'i': 'Idle_r', 'r': 'Guardia_r', 'p': 'Guardia_p'})): d.clear(); d.update(r)
_aplica, en, APAGADO = GD.aplica, GD.en, GD.APAGADO
def aplica(p, c, e): return _aplica(p, c, getattr(e, 'viejo', e))
GD.aplica = D.aplica = aplica
class Choques(K.Choques):
    """Lo que se ve con la ropa de una clase puesta."""
    def __init__(s, m, clase, modo=''): super().__init__(m, 'superior'); c = '' if clase == 'brujo' else '_' + clase; va = {''} | {r + c for r in ('armadura', 'pantalones', 'zapatos', 'casco')} | {'arma' + c + modo}; s.caras = {n: [f for f in q['caras'] if (f[3].split('|')[1] if '|' in f[3] else '') in va] for n, q in m.piezas.items()}; s.clase = clase; s.modo = modo
class Despeja(D.Despeja.__mro__[1]):
    def __init__(s, m, ch, C, G):
        super().__init__(m, ch, C, G); s.e = C.E_['nuevo']
        for n, k in (('Escopeta', 420), ('PistolaD', 120), ('PistolaI', 120)): P = ch.puntos(n); s.P[n] = D.raleo(P, k) if len(P) else P
D.Despeja = Despeja
CU, BZ = list(GD.DURO) + list(GD.PIERNA), list(GD.BR)
PARES = GD.PARES = D.K.PARES = [('el arma en el cuerpo', ['Mandoble', 'Escopeta', 'PistolaD', 'PistolaI'], CU, .004), ('el arma en los brazos', ['Mandoble', 'Escopeta'], BZ, .006), ('brazos en el cuerpo', ['ManoD', 'ManoI', 'DedosD', 'DedosI', 'AntebrazoD', 'AntebrazoI'], list(GD.DURO), .018)]
def pasadas(clips):
    """[(clase, modo, clips)]: con qué ropa y qué armas se revisa cada animación."""
    import labrador_luna_clips as C
    PI = {'Rodilla', 'Plomo', 'Eagle', 'Cegadora', 'Danza'} | {q for q in clips if q.endswith('_p')}; RI = {'Mira', 'Supresion', 'Culatazo', 'Alto_calibre', 'Tiro_cabeza', 'Apunta'}; r = [q for q in clips if C.clase_de(q) == 'rastreador']
    return [('brujo', '', [q for q in clips if C.clase_de(q) == 'brujo']), ('chaman', '', [q for q in clips if C.clase_de(q) == 'chaman']), ('rastreador', '', [q for q in r if q not in PI and q not in RI]), ('rastreador', '_rifle', [q for q in r if q in RI]), ('rastreador', '_pistolas', [q for q in r if q in PI])]

if __name__ == '__main__':
    import labrador_luna_vivo as G, labrador_luna_clips as C, labrador_luna_despeja as YO
    K = YO.K; M = YO.D; K.H = .010; K.Bulto.__init__.__defaults__ = (.010,)                                             # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] not in ('', '-') else None; pr = int(os.environ.get('PROCESOS', '4')); t0 = time.time(); m = G.construir(False, escala=1.0, luz_=0); e = C.preparar(m, G)[0]; MODS = C._otros(); MODS += [getattr(q, n) for q in list(MODS) for n in ('PE', 'RA', 'GE') if hasattr(q, n)] + [C.GC]        # también las copias del Golden, para saber en qué segundos tienen posturas escritas
    sal = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(YO.RUTA)).items()} if solo and os.path.exists(YO.RUTA) else {}
    for clase, modo, L in YO.pasadas([q[0].replace('_loop', '') for q in C.clips(e, G)]):
        L = [n for n in L if solo is None or n in solo]
        if not L: continue
        ch = YO.Choques(m, clase, modo); print('==', clase, modo, len(L), '%.0f s' % (time.time() - t0), flush=True); sal, mal = M.todo(m, ch, C, G, MODS, solo=set(L), viejo=sal, procesos=pr); M.guarda(sal, YO.RUTA)
    print('%.0f s' % (time.time() - t0))
