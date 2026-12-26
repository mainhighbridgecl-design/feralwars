"""Los 18 ataques del Bisonte Blindado en el formato con que pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

Escribe juego/datos/ataques_bisonte_blindado.json, que lee juego3d/combate/bisonte_blindado.gd: ahí está el código de lo que solo hace él. Los números
salen de bisonte_tabla.py; acá va lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

    python3 herramientas/bisonte_juego.py [tabla]          la corre con los modelos de la versión para jugar

Lo que entiende solo bisonte_blindado.gd:
  ruta      las carreras, por tramos: desde, hasta, z = [[segundo, cuánto avanza]], fija (cuándo deja de apuntar), mas (cuántos bloques sigue después del
            jugador), llega (a cuántos bloques de él se detiene), k = (lo menos, lo más) que se acorta o alarga, choca (si da con un muro queda mareado)
  arrolla   (desde, hasta): el golpe es su propio cuerpo mientras corre       cuerpo   el golpe se mide desde su cuerpo, a tantos bloques por delante
  tope      la franja llega hasta donde estaba el jugador, no más             deja     la grieta: frena al que la pisa
  tira      el lazo: desde qué segundo la cuerda mide lo que haya hasta él    cubre    el Muro: protege a los que están detrás
  provoca   el Bramido: esos segundos no se le puede pegar a otro monstruo    cuando   «rodeado» o «aliados»
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, bisonte_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import bisonte_clips, bisonte_ataques2          # noqa: registra los clips y sus segundos
from bisonte_ataques import IMP as I
EMPUJON, SUBE = .35, 1.6          # segundos que dura un empujón; bloques que levanta la cornada
CHOQUE = 1.40          # Se_estrella, desde el segundo en que da con la cabeza

def est(clip, *cuales, parte=1.0):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    o = []
    for q in TB.DE[clip]['estados']:
        n = q['estado']
        if not cuales or n in cuales: o.append(dict(empujado=('empujado', EMPUJON, q['valor']*parte), elevado=('elevado', q['dura'], SUBE), atraido=('atraido', .60, q['valor'])).get(n, (n, q['dura'], q['valor'])))
    return o
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, mult=None, estados=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def C(clip, desde, hasta, **k): return F(clip, desde + .04, 1.0, .95, arrolla=(desde, hasta), **k)          # lo que se lleva por delante cuando corre
D_ = TB.DE; ABRE = lambda t, clip: (t, t + D_[clip]['abre'])
P1, P2, P3 = (1.42, 2.54), (3.02, 4.14), (4.62, 5.84)          # las tres pasadas de la Estampida
fin = I['Estampida'][3]

BISONTE = dict(id='bisonte_blindado', nombre='Bisonte Blindado', modelo='bisonte/Bisonte_blindado.glb', rival='bisonte/Recluta_del_bisonte.glb', escala=1.35, raiz='Bisonte', camina=.65, corre=2.3, corre_desde=1.7, ficha=dict(nivel=12, rango='normal', velocidad=2.5, alto=2.5, radio=.8, alcance=2.0), respiro=(.55, 1.05),
    gestos=dict(Teje=2.5, Bufanda_para_Bolita=2, Se_esconde=2, Casi_la_pisa=2, Espejo=2, Revolcon=1.5, Toma_mate=2.5, Se_rasca=2, Levanta_tronco=1.5, La_mosca=2, La_foto_del_peloton=1.5), sorpresa=('Te_vio', 1.4, 3.2), gana=('Victoria', 1.0, 6.8), quieto=('Guardia', 1.0), aparte={},
    ataques=dict(
        escudazo=tec('Escudazo', [G('Escudazo', I['Escudazo'][0])], z=1.25, de=0, hasta=2.6, peso=3, corta=1.5, grupo='basico'),
        cabezazo=tec('Cabezazo', [G('Cabezazo', I['Cabezazo'][0])], z=1.05, de=0, hasta=1.8, peso=2.4, corta=1.9, entra=.6),
        embestida=tec('Embestida', [C('Embestida', 1.42, 2.60)], z=4.1, de=3.0, hasta=8.0, peso=4, corta=4.2, entra=0, despues=[(1.52, .85), (2.70, 1.0)], abierto=ABRE(2.12, 'Embestida'),
            ruta=[dict(desde=1.42, hasta=2.64, mas=2.2, k=(.75, 1.60), choca=1)]),
        cornada=tec('Cornada_al_cielo', [G('Cornada_al_cielo', I['Cornada_al_cielo'][0]), g(I['Cornada_al_cielo'][1], D_['Cornada_al_cielo']['extra'], r=1.0, si=0)], z=1.15, de=0, hasta=1.9, peso=2.6, corta=3.4, entra=.5),
        topadora=tec('Topadora', [G('Topadora', t, estados=est('Topadora', parte=.25), r=1.0, cuerpo=.95) for t in I['Topadora']], z=1.6, de=0, hasta=2.8, peso=2.4, corta=2.9, entra=0, ruta=[dict(desde=.80, hasta=2.14, k=(1.0, 1.0))]),
        barrido=tec('Barrido', [G('Barrido', I['Barrido'][1], forma='propio')], z=.9, de=0, hasta=2.4, peso=5.0, corta=2.2, entra=.1, cuando='rodeado'),
        pisoton=tec('Pisoton', [G('Pisoton', I['Pisoton'][0], forma='propio', salta=1)], z=.9, de=0, hasta=2.6, peso=2.2, corta=2.2, entra=.1),
        rompesuelo=tec('Rompesuelo', [F('Rompesuelo', I['Rompesuelo'][0] + .16, D_['Rompesuelo']['alcance'], D_['Rompesuelo']['radio'])], z=2.6, de=1.6, hasta=6.5, peso=2.6, corta=3.3, entra=.2, abierto=(2.12, 2.12 + D_['Rompesuelo']['abre']), deja=dict(s=D_['Rompesuelo']['zona'], cada=.5, freno=D_['Rompesuelo']['estados'][0]['valor'], largo=D_['Rompesuelo']['alcance'], ancho=D_['Rompesuelo']['radio'])),
        planchazo=tec('Planchazo', [G('Planchazo', I['Planchazo'][0])], z=2.2, de=1.0, hasta=4.2, peso=2.6, corta=4.7, entra=0, abierto=ABRE(1.7, 'Planchazo'), ruta=[dict(desde=.95, hasta=1.50, llega=.27, k=(.25, 1.55)), dict(desde=1.50, hasta=4.75)]),
        lazo=tec('Lazo_de_lana', [F('Lazo_de_lana', I['Lazo_de_lana'][1], 9.0, D_['Lazo_de_lana']['radio'], estados=est('Lazo_de_lana', 'enredado'), tope=.7), g(I['Lazo_de_lana'][1] + .18, 0, *est('Lazo_de_lana', 'atraido'), r=1.0, si=0)], z=4.2, de=3.0, hasta=8.0, peso=3, corta=3.4, entra=.2, estira=2.6, piezas=['Fx'], trae=1.9, tira=I['Lazo_de_lana'][1] + .18),
        abrazo=tec('Abrazo_blindado', [G('Abrazo_blindado', t, estados=()) for t in I['Abrazo_blindado'][1:]], z=.95, de=0, hasta=1.8, peso=1.8, corta=4.4, entra=.5, agarre=dict(t=I['Abrazo_blindado'][0], hasta=I['Abrazo_blindado'][0] + D_['Abrazo_blindado']['estados'][0]['dura'], estado='enredado', r=.9)),
        bola=tec('Bola_Bolita', [F('Bola_Bolita', I['Bola_Bolita'][1], 10.5, .55, salta=1, tope=.8), F('Bola_Bolita', 1.64, 10.5, .55, mult=D_['Bola_Bolita']['extra'], estados=(), tope=.8)], z=3.8, de=2.4, hasta=9.5, peso=3, corta=2.9, entra=.2, estira=2.6, piezas=['Fx', 'BolaF']),
        resoplido=tec('Resoplido', [G('Resoplido', I['Resoplido'][1])], z=2.0, de=0, hasta=4.0, peso=2, corta=2.8, entra=.3, estira=1.5, piezas=['Fx']),
        bramido=tec('Bramido', [G('Bramido', I['Bramido'][0] + .30, forma='propio')], z=.9, de=0, hasta=3.5, peso=2, corta=3.4, entra=0),
        trineo=tec('Trineo', [C('Trineo', .90, 2.60)], z=3.8, de=2.6, hasta=7.5, peso=2.4, corta=4.2, entra=0, abierto=(2.9, 2.9 + D_['Trineo']['abre']), ruta=[dict(desde=.50, hasta=2.96, mas=2.0, k=(.70, 1.25), choca=1), dict(desde=2.96, hasta=4.30)]),
        muro=tec('Muro', [], z=1.0, de=0, hasta=9.0, peso=3.0, corta=4.55, entra=0, cuando='aliados', cubre=dict(desde=I['Muro'][0], hasta=4.40, reduce=.6, r=3.4)),
        devuelve=tec('Devuelve_el_golpe', [G('Devuelve_el_golpe', I['Devuelve_el_golpe'][1], r=1.2)], z=1.2, de=0, hasta=2.6, peso=2, corta=2.6, entra=.6, contra=dict(desde=.45, hasta=I['Devuelve_el_golpe'][0], dura=1.4, reduce=.8)),
        estampida=tec('Estampida', [C('Estampida', *p, estados=est('Estampida', 'derribado' if i == 2 else 'empujado'), **(dict(reapunta=1) if i else {})) for i, p in enumerate((P1, P2, P3))], z=3.0, de=0, hasta=10.0, peso=7, corta=fin + 3.1, entra=0, despues=[(P1[1], .5), (P2[0], 1.0), (P2[1], .5), (P3[0], 1.0)], abierto=ABRE(fin, 'Estampida'),
            ruta=[dict(desde=a, hasta=b, mas=2.4, k=(.60, 1.45), choca=1) for a, b in (P1, P2, P3)]),
    ))
def partes():
    """clip -> segundo en que empieza su aviso. Antes hay un compás de guardia (así caen a ritmo en el video): bisonte_juego.py lo recorta."""
    o = {a['clip']: round(max(0.0, min([a['golpes'][0]['t']] + ([a['agarre']['t']] if a['agarre'] else [])) - a['aviso']), 2) for a in BISONTE['ataques'].values() if a['golpes'] and 'contra' not in a}
    return dict(o, Se_estrella=CHOQUE)
def corre_(v, p):
    """Todos los segundos de un ataque, contados desde `p`."""
    c = lambda t: round(max(0.0, t - p), 3); v = dict(v, golpes=[dict(q, t=c(q['t']), **({'arrolla': [c(x) for x in q['arrolla']]} if 'arrolla' in q else {})) for q in v['golpes']], corta=c(v['corta'])); v['despues'] = [(c(t), q) for t, q in v['despues']]
    if v.get('abierto'): v['abierto'] = tuple(c(t) for t in v['abierto'])
    if v['agarre']: v['agarre'] = dict(v['agarre'], t=c(v['agarre']['t']), hasta=c(v['agarre']['hasta']))
    if v.get('ruta'): v['ruta'] = [dict(q, desde=c(q['desde']), hasta=c(q['hasta'])) for q in v['ruta']]
    if v.get('tira'): v['tira'] = c(v['tira'])
    return v
def traza(K, a, b):
    """El pedazo de la ruta entre dos segundos, contando desde cero."""
    import numpy as np; t, z = np.array(K).T; q = lambda s: float(np.interp(s, t, z)); return [[round(s, 3), round(q(s) - q(a), 3)] for s in (a, *[x for x in t if a + .004 < x < b - .004], b)]
def arma(modelo, rival, rutas):
    """Pasa por las mismas cuentas y pruebas que los demás."""
    D = partes(); R = json.load(open(rutas)); A = {k: corre_(v, D.get(v['clip'], 0.0)) for k, v in BISONTE['ataques'].items() if v['golpes']}
    AM._ATAQUES = dict(bisonte_blindado=[v['clip'] for v in BISONTE['ataques'].values() if v['golpes']]); J = AM.arma(dict(BISONTE, modelo=modelo, rival=rival, ataques=A)); e = BISONTE['escala']
    for a in J['ataques'].values():
        if not a.get('ruta'): continue
        tr = [q for q in a['ruta'] if 'k' in q]
        for q in a['ruta']: q['z'] = traza(R[a['clip']], q['desde'], q['hasta']); q['largo'] = round(q['z'][-1][1]*e, 2)
        for q, f in zip(tr, a['fijas']): q['fija'] = f['t']; assert q['fija'] < q['desde'], (a['nombre'], q['fija'], q['desde'])
        a['fijas'] = a['fijas'][:1]          # desde ahí manda la ruta: con las demás, el motor lo hacía volver a apuntar en plena carrera
    p = BISONTE['ataques']['muro']; c = p['cubre']; lento = round((c['hasta'] - 1.5)/(D_['Muro']['zona'] - (1.5 - c['desde'])), 3)
    J['ataques']['muro'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], fijas=[], ritmos=[[0.0, 1.0], [1.5, lento], [c['hasta'], 1.0]], dura=round(1.5 + (c['hasta'] - 1.5)/lento + p['corta'] - c['hasta'], 2), total=0, sin_mando=0)          # no le pega a nadie: no pasa por las cuentas del golpe
    J['ataques']['bramido']['provoca'] = D_['Bramido']['estados'][0]['dura']; J['choque'] = dict(clip='Se_estrella', ritmo=1.5, corta=round(5.70 - CHOQUE, 2)); return J
def escribe(modelo, rival, rutas):
    J = arma(modelo, rival, rutas); json.dump({'bisonte_blindado': J}, open(os.path.join(RAIZ, 'juego/datos/ataques_bisonte_blindado.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0):<5}", ' '.join(f"{q['largo']}b x{q['k'][0]}-{q['k'][1]}" for q in a.get('ruta', []) if 'k' in q))
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
