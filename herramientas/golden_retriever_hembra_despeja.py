"""Que nada se atraviese en la Golden Retriever hembra: el buscador del macho (golden_retriever_despeja.py), en una copia privada, con lo que lleva ella.

    python3 herramientas/golden_retriever_hembra_despeja.py [Clip,Clip]        escribe herramientas/golden_retriever_hembra_despeja.json; el del macho no se toca

En cada cuadro junta los puntos hundidos (el bastón en la enagua, el girasol en el hocico, una mano en el pecho) y busca el movimiento más chico que los saca. El ala del
sombrero de lluvia y el macetero cuentan como cabeza: por eso las pistolas y la lanza los esquivan.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from golden_retriever_hembra_copias import copia
GD = copia('golden_retriever_despeja'); D, K = GD.D, GD.K; RUTA = D.RUTA = os.path.join(GD.AQUI, 'golden_retriever_hembra_despeja.json'); D._T = None
for d in (GD.TRONCO, GD.CABEZA, GD.DURO, GD.VARA_EN, GD.ESCUDO_EN, *GD.EN.values()): d.pop('Mochila', None)
GD.FALDA.clear(); GD.FALDA.update({n: -.025 for n in [f'Faldon{i}' for i in range(6)] + ['FaldonM', 'Bolsa', 'Palita', 'HuesoC']}); GD.PELO.clear(); GD.PELO.update({n: -.070 for n in [f'{a}{k}' for a in ('Gola', 'Gorja') for k in range(8)]})
_v = {**GD.DURO, 'Reja': .004, 'Rollo': .004, **GD.PIERNA, **GD.BR, **GD.FALDA, **GD.PELO, **GD.COLA, 'Escudo': .006}
for n in GD.EN: base = GD.EN[n]; GD.EN[n] = {**{k: v for k, v in base.items() if k not in ('Calabaza', 'Pato', 'Cuerno') and not k.startswith('Hojas')}}
GD.EN['Mandoble'] = _v; GD.EN['Escopeta'] = {k: v for k, v in _v.items() if k != 'Escudo'}; GD.EN['Escudo'].update({n: -.045 for n in GD.FALDA}); GD.VARA_EN, GD.ESCUDO_EN = _v, GD.EN['Escudo']
D.SALE.update({'Aterriza_g': 'Aire_g', 'Aterriza_r': 'Aire_r', 'Tiro_cabeza': 'Apunta'}); aplica, en, APAGADO = GD.aplica, GD.en, GD.APAGADO
def pasadas(clips):
    """[(clase, modo, clips)]: con qué ropa y qué armas se revisa cada animación."""
    import golden_retriever_hembra_guardian as GU, golden_retriever_hembra_rastreador as RA
    n = lambda q: q[0].replace('_loop', ''); g = {n(q) for q in GU.clips()}; r = {n(q) for q in RA.clips()}; PI = {'Rodilla', 'Plomo', 'Eagle', 'Cegadora', 'Danza'} | {q for q in r if q.endswith('_p')}
    return [('chaman', '', [q for q in clips if q not in g and q not in r]), ('guardian', '', [q for q in clips if q in g]), ('rastreador', '_rifle', [q for q in clips if q in r - PI]), ('rastreador', '_pistolas', [q for q in clips if q in PI])]

if __name__ == '__main__':
    import golden_retriever_hembra_vivo as G, golden_retriever_hembra_clips as C, golden_retriever_hembra_pelea as PE, golden_retriever_hembra_gestos as GE, golden_retriever_hembra_guardian as GU, golden_retriever_hembra_rastreador as RA, golden_retriever_hembra_despeja as YO
    K = YO.K; M = YO.D; K.H = .010; K.Bulto.__init__.__defaults__ = (.010,)                                             # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] not in ('', '-') else None; pr = int(os.environ.get('PROCESOS', '4')); t0 = time.time(); m = G.construir(False, escala=1.0, luz_=0); e = C.preparar(m, G)[0]
    sal = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(YO.RUTA)).items()} if solo and os.path.exists(YO.RUTA) else {}
    for clase, modo, L in YO.pasadas([q[0].replace('_loop', '') for q in C.clips(e, G)]):
        L = [n for n in L if solo is None or n in solo]
        if not L: continue
        ch = YO.GD.Choques(m, clase, modo); print('==', clase, modo, len(L), '%.0f s' % (time.time() - t0), flush=True); sal, mal = M.todo(m, ch, C, G, (PE, GE, GU, RA), solo=set(L), viejo=sal, procesos=pr); M.guarda(sal, YO.RUTA)
    print('%.0f s' % (time.time() - t0))
