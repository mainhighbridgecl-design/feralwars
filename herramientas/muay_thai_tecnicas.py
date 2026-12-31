"""Los ataques de la Pantera y del Tigre Muay Thai para el juego, en el formato de criatura_tecnica.gd con lo que agrega muay_thai.gd.

    python3 herramientas/muay_thai_tecnicas.py      escribe juego/datos/ataques_pantera_muay_thai.json y ataques_tigre_muay_thai.json, y revisa sus reglas

Daños, estados y esperas salen de pantera_tabla.py y tigre_tabla.py; los segundos y las marcas del piso, de pantera_ataques.py y tigre_ataques.py: el daño cae donde
se ve. Acá está lo que falta: a qué distancia elige cada uno, cuánto se acerca y lo que solo entiende muay_thai.gd:
  forma: circulo (en, r) · abanico (en, r, abre: grados a cada lado) · franja (en, dir, largo, ancho: media franja) · rayos (ocho, desde el centro) · busca (cae donde estaba el jugador)
  en, dir: [a su izquierda, al frente] · avisa: segundo en que se pinta · corre: bloques por segundo de lo que sale volando · salta: se esquiva saltando
  canta: se corta con `corta_con` golpes; si termina, anda más rápido · sigue: camina hacia el jugador mientras gira · mareo: [desde, hasta], recibe 30 % más · piso_vivo: lo que queda por donde pasó
  efectos: lo que se ve, segundo a segundo (muay_thai_guion.py). Los dibuja muay_thai_fx.gd con las llamas del Cangrejo boxeador o con relámpagos. Los de los gestos, la muerte y el desafío van en la tabla de cada uno
Reglas que revisa: se alcanza a salir caminando, ningún golpe pasa de 2 veces su ataque y ninguno deja más de 2 s sin mando.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = os.path.dirname(AQUI)
import numpy as np
from scipy.spatial.transform import Rotation as Ro
import ataques_monstruos as AM
from ataques_monstruos import PASO, REACCION, PEGADO, CONTROL, Reloj
ESCALA = 1.60          # <- su tamaño: 3,6 bloques, dos gatos. Los dos igual, porque el desafío está hecho para que sus frentes se toquen
r2 = lambda x, n=2: round(float(x), n)
# clip: z = a cuánto de él pega (tamaño 1) · de, hasta: a qué distancia lo elige (bloques) · peso · entra: cuánto se acerca · corta: segundo en que ya puede hacer otra cosa · mas: lo demás
def q(ident, z, de, hasta, peso, entra, corta, grupo='', **mas): return dict(id=ident, z=z, de=de, hasta=hasta, peso=peso, entra=entra, corta=corta, grupo=grupo, mas=mas)
PANTERA = dict(
    Uno_dos=q('uno_dos', 1.30, 0, 3.2, 4, 1.0, 1.60, 'basico'), Canillazo=q('canillazo', 1.40, 0, 3.4, 2.4, .9, 1.70), Teep=q('teep', 1.45, 0, 3.6, 2.2, .9, 1.55),
    Rodillazo_volador=q('rodillazo', 3.75, 4.2, 8.2, 3, 1.6, 2.45), Codo_giratorio=q('codo', 1.0, 0, 2.8, 2.2, .5, 1.65), Clinch=q('clinch', 1.15, 0, 3.0, 1.8, .9, 2.75), Barrida=q('barrida', 1.0, 0, 3.0, 2.2, 0, 1.80),
    Contragolpe=q('contragolpe', 1.0, 0, 3.0, 1.6, 0, 2.35, contra=dict(desde=.45, hasta=1.2, dura=1.6, reduce=.7)), Rayo_alto=q('rayo_alto', 4.0, 3.0, 12.5, 2.4, 0, 1.95, corre=15.0),
    Rayo_bajo=q('rayo_bajo', 4.0, 3.0, 12.5, 2.2, 0, 2.2, corre=13.0, salta=1, piso_vivo=dict(s=3.0, tipo='frenado', valor=30)), Gancho_de_trueno=q('gancho', .95, 0, 2.8, 2, .8, 2.15), Ocho_armas=q('ocho_armas', 1.8, 0, 5.4, 2, 0, 2.35), Cien_patadas=q('cien_patadas', 1.45, 0, 3.6, 2, .9, 3.95, abierto=(3.35, 3.9)),
    Paso_del_rayo=q('paso_rayo', 2.9, 2.0, 7.6, 2, 1.4, 3.5), Wai_khru=q('wai_khru', 1.0, 0, 9.0, 1.4, 0, 3.4, canta=dict(desde=.5, hasta=2.7, corta_con=3, cubre=.5, da=dict(s=8, valor=20))),
    Dragon_de_rayo=q('dragon', 4.6, 0, 13.0, 5, 0, 6.5, abierto=(4.9, 6.4)), Por_fin=q('por_fin', 1.45, 0, 5.0, 30, 1.2, 7.4, abierto=(4.7, 7.3)))
TIGRE = dict(
    Volado=q('volado', 1.55, 0, 3.4, 4, 1.0, 1.95, 'basico'), Tres_canillas=q('canillas', 1.62, 0, 3.8, 2.4, .6, 3.05), Paso_del_tigre=q('paso', 3.70, 3.8, 7.6, 3, 1.2, 2.75), Codo_en_picada=q('picada', 1.75, 1.0, 3.8, 2.2, 1.0, 2.75),
    La_novena=q('novena', 1.0, 0, 3.8, 2.2, 0, 2.45), Clinch=q('clinch', 1.44, 0, 3.4, 1.8, .9, 3.70), Codos_que_suben=q('codos', 1.3, 0, 3.2, 2, .4, 2.75), Puno_meteoro=q('meteoro', 3.2, 3.0, 8.0, 2.4, 1.6, 3.0, abierto=(2.05, 2.95)),
    Dos_llamaradas=q('llamaradas', 4.0, 3.0, 12.0, 2.4, 0, 3.05, corre=24.0), Zarpazo_de_fuego=q('zarpazo', 2.0, 0, 5.6, 2, .3, 2.95), Siete_punos=q('siete_punos', 3.3, 2.0, 8.0, 2, 1.0, 4.2),
    Molino_de_fuego=q('molino', 1.0, 0, 7.0, 2, 0, 5.0, sigue=dict(desde=1.5, hasta=3.3, v=2.6), mareo=(3.34, 4.8)), Juramento=q('juramento', 1.0, 0, 9.0, 1.4, 0, 4.5, canta=dict(desde=.3, hasta=3.6, corta_con=3, da=dict(s=8, valor=25))),
    Dragon_de_fuego=q('dragon', 5.0, 0, 13.0, 5, 0, 6.5, abierto=(4.9, 6.4)), Cola_que_corta=q('cola', 3.2, 1.6, 10.0, 2, 0, 3.05), Dos_palmas=q('palmas', 4.6, 4.4, 9.0, 2, 1.4, 3.2), La_octava=q('octava', 2.6, 0, 9.0, 30, 1.6, 10.2, abierto=(8.0, 10.1)))
R_CAE = 1.80          # medio ancho de donde cae el dragón, en tamaño 1: en el juego cae donde estabas, y desde el centro se alcanza a salir
FICHAS = dict(
    pantera=dict(id='pantera_muay_thai', nombre='Pantera Muay Thai', raiz='Pantera_muay_thai', nivel=34, camina=.67, corre=3.68, gestos=dict(Saluda=2, Espera=3, Te_invita=1.5, Se_venda=2, Cruje=2, Sombra=2, Medita=1.5, Prueba_la_chispa=1.5), aturdido='Aturdido'),
    tigre=dict(id='tigre_muay_thai', nombre='Tigre Muay Thai', raiz='Tigre_muay_thai', nivel=46, camina=.65, corre=5.53, gestos=dict(Saludo=2, Wai_khru=1.5, Sombra=2, Cuenta_rayas=2, Aprieta_soga=2, Respira_brasas=1.5, Parate=1.5), aturdido='Aturdido'))
QUEMA = dict(Dos_llamaradas=.35, Siete_punos=.30)

def presa(A, clip, t0, t1, real, clip_de):
    """El camino de la cadera del jugador mientras lo lleva, del rival de los videos: [segundo, lugar, giro]."""
    n = max(8, int((real(t1) - real(t0))*15)); K, ant = [], None
    for r in np.linspace(real(t0), real(t1), n):
        t = clip_de(r); p = A.RIVAL[clip](t); p = p[0] if isinstance(p, (list, tuple)) else p
        R_ = Ro.from_euler('YXZ', [p['mira'], 0, 0], degrees=True)*Ro.from_euler('YXZ', [p['girar'][1], p['girar'][0] + .55*p['cuerpo'][0], p['girar'][2]], degrees=True); u = R_.as_quat(); L = np.asarray(p['lugar'], float) + (0, .50, 0)
        if ant is not None and u @ ant < 0: u = -u
        ant = u; K.append([r2(v, 3) for v in (t, *L, *u)])
    return K
def marca(m, e=ESCALA):
    """Una marca de *_ataques.py en bloques. En los modelos +x es su izquierda, igual que en Godot."""
    f, d = m[0], m[1]
    if f in ('circulo', 'oro'): return dict(forma='circulo', en=[r2(d[0][0]*e), r2(d[0][2]*e)], r=r2(d[1]*e))
    if f == 'abanico': return dict(forma='abanico', en=[r2(d[0][0]*e), r2(d[0][2]*e)], dir=_dir(d[1]), r=r2(d[2]*e), abre=float(d[3]))
    if f == 'franja': return dict(forma='franja', en=[r2(d[0][0]*e), r2(d[0][2]*e)], dir=_dir(d[1]), largo=r2(d[2]*e), ancho=r2(d[3]*e), r=r2(d[3]*e))
    return dict(forma='rayos', en=[r2(d[0][0]*e), r2(d[0][2]*e)], giro=float(d[1]), desde=r2(d[2]*e), largo=r2(d[3]*e), ancho=r2(d[4]*e), r=r2(d[4]*e))
def _dir(v): v = np.array([v[0], v[2]], float); v /= np.linalg.norm(v); return [r2(v[0], 3), r2(v[1], 3)]
def salir(g): return g['ancho'] if g['forma'] in ('franja', 'rayos') else max(.3, g['r'] - (PEGADO if g['forma'] == 'abanico' or abs(g['en'][1]) + abs(g['en'][0]) < 1.1 else 0))
def golpes_de(A, clip, a):
    """Cada golpe con su marca: la de ese segundo o la última que ya estaba en el piso."""
    G = A.GOLPES[clip]; M = [(marca(m), m[2], m[3]) for m in A.MARCAS.get(clip, []) if m[0] != 'oro']; E = [dict(tipo=e['estado'], s=e['dura'], valor=e['valor']) for e in a['estados']]; o = []
    if clip in ('Juramento', ): return []
    if clip == 'Wai_khru': return [dict(t=G[1], mult=a['danio'], estados=E, avisa=.5, forma='circulo', en=[0, 0], r=r2(1.6*ESCALA))]
    if clip.startswith('Dragon_'):          # pasa de largo y después cae: la segunda marca va donde estabas
        (f, d, _), (c, d2, _) = M; return [dict(t=r2(G[8], 4), mult=a['danio'], estados=E, avisa=r2(d, 3), **f), dict(t=r2(G[9], 4), mult=a['danio'], estados=[], avisa=r2(d2 - .10, 3), forma='busca', en=[0, 0], r=r2(R_CAE*ESCALA))]
    if clip == 'Contragolpe': return [dict(t=G[0], mult=a['danio'], estados=E, avisa=1.2, forma='abanico', en=[0, 0], dir=[0, 1], r=r2(1.75*ESCALA), abre=60.0)]
    if clip == 'Dos_palmas':
        for i, (m, d, h) in enumerate(M): o.append(dict(t=h if i == 0 else 1.75 if m['en'][1] < 2.5 else 2.05, mult=a['danio'] if i == 0 else .5, estados=E if i == 0 else [], avisa=d, **m))
        return sorted(o, key=lambda g: g['t'])
    if clip == 'Clinch': G = G[:4] if A.__name__.startswith('tigre') else G[:5]
    if clip in ('Rayo_alto', 'Rayo_bajo'): G = G[:1]
    for i, t in enumerate(G):
        c = [(m, d, h) for m, d, h in M if abs(h - t) < .02] or [x for x in M if x[1] <= t][-1:] or M[-1:]; m, d, h = c[0]; g = dict(t=r2(t, 4), mult=a['danio'], estados=[], avisa=r2(d, 3), **m)
        if i and abs(h - t) > .02 or i and d < 0: g['misma'] = 1          # sigue la marca de antes
        o.append(g)
    ult = o[-1]; prim = o[0]
    if clip == 'Tres_canillas': prim['estados'], ult['estados'] = E[:1], E[1:]
    elif clip == 'Dos_llamaradas': o[0]['estados'] = o[1]['estados'] = E; o[1]['salta'] = 1
    elif clip in ('La_octava', 'Por_fin'): prim['estados'] = E
    elif clip in ('Ocho_armas', 'Siete_punos', 'Molino_de_fuego'):
        for g in o: g['estados'] = E
    elif clip == 'Clinch':
        prim['mult'] = 0
        for g in o[1:]: g['si'] = 0; g.pop('misma', None)
        if A.__name__.startswith('pantera'): ult['mult'] = 0; ult['estados'] = [dict(tipo='empujado', s=.3, valor=2.0)]
    else: ult['estados'] = E
    if clip == 'Barrida': ult['salta'] = 1
    if clip == 'Uno_dos':          # el golpe de todos los días: más corto, para que no tenga que prepararlo en cámara lenta
        for g in o: g['r'] = 2.3
    if clip == 'Cola_que_corta': prim['estados'], ult['estados'] = [], E
    return o
def _limpio(v):
    if isinstance(v, (bool, np.bool_)): return int(v)
    if isinstance(v, (int, np.integer)): return int(v)
    if isinstance(v, (float, np.floating)): return r2(v, 3)
    if isinstance(v, (list, tuple, np.ndarray)): return [_limpio(x) for x in v]
    return v
SOBRA = ('prende', 'nota')          # al jugador el fuego o la corriente se los pone el golpe; el destello de cada arma ya va en «arde»
def efectos_de(PL, clip):
    """El guion de un clip, en el orden en que pasa: [[qué, {...}], ...]. Lo que cae sobre alguien del video no va."""
    o = []
    for q, d in PL.guion(clip):
        if q in SOBRA or (q == 'arde' and d['t1'] - d['t'] < .15): continue          # un parpadeo tan corto no se alcanza a ver en el juego
        if q == 'dragon':          # las ocho armas que se encienden, la carga y recién ahí el dragón
            h = d['t']; o += [('arde', dict(n=n, t=t, t1=h + .05, k=1.0)) for n, t in d['armas']] + [('enciende', dict(n=n, t=t, k=.6)) for n, t in d['armas']] + [('junta', dict(n=d['junta'], t=h - .62, t1=h, k=1.6)), ('dragon', dict(t=h, p0=d['p0'], zc=d['zc']))]
        else: o.append((q, d))
    if clip == 'Muerte' and PL.cual == 'rayo': o.append(('aura', dict(t=0, t1=1.3, k=.6)))          # se le va la corriente
    import inspect, muay_thai_efectos as X
    def entero(q, d): f = getattr(X.Obra, q, None); return d if f is None or q == 'dragon' else {**{k: v.default for k, v in inspect.signature(f).parameters.items() if v.default is not inspect.Parameter.empty}, **d}          # con lo que el guion da por sabido
    return [[q, {k: _limpio(v) for k, v in entero(q, d).items() if v is not None}] for q, d in sorted(o, key=lambda x: x[1]['t'])]
def arma(quien):
    A = __import__(quien + '_ataques'); T = __import__(quien + '_tabla'); C = dict(pantera=PANTERA, tigre=TIGRE)[quien]; F = FICHAS[quien]; import muay_thai_pelea as MP; from muay_thai_juego import NOMBRES; PL = MP.Pelea(quien); glb = AM.Glb(f'{RAIZ}/arte3d/monstruos/{F["id"]}/modelo.glb'); S = {}; mal = []
    assert set(C) == {a['clip'] for a in T.ATAQUES}, set(C) ^ {a['clip'] for a in T.ATAQUES}
    for a in T.ATAQUES:
        c = C[a['clip']]; clip = a['clip']; assert clip in glb.C, clip; G = golpes_de(A, clip, a); mas = dict(c['mas']); corre, salta = mas.pop('corre', None), mas.pop('salta', None)
        for g in G:
            if corre: g['corre'] = corre
            if salta: g['salta'] = 1
            for e in g['estados']:
                if e['tipo'] == 'quemado': e['valor'] = QUEMA[clip]
                if e['tipo'] == 'empujado' and not e['s']: e['s'] = .3
                if e['tipo'] == 'elevado': e['valor'] = 1.9
        b = dict(clip=clip, nombre=a['nombre'], golpes=G, z=c['z'], de=c['de'], hasta=c['hasta'], peso=c['peso'], espera=max(2.6, a['espera']) if c['grupo'] == 'basico' else a['espera'], corta=c['corta'], esquiva=a['esquiva'], vida=a['vida'], entra=c['entra'], grupo=c['grupo'])
        if a['tipo'] == 'rabieta': b['rabieta'] = 1
        cont = mas.get('contra'); canta = mas.get('canta')
        if cont: tramos = [(0.0, 1.0), (cont['desde'], (cont['hasta'] - cont['desde'])/cont['dura']), (cont['hasta'], 1.0)]; fijas = [dict(t=1.205, golpe=0, s=.2, va=[1.21, 1.36])]; aviso = 0
        elif not G or canta: tramos = [(0.0, 1.0)]; fijas = [dict(t=r2(max(.05, G[0]['avisa'])), golpe=0, s=r2(G[0]['t'] - G[0]['avisa']), va=[.05, .3])] if G else []; aviso = G[0]['t'] if G else 0
        else:
            g = G[0]; t1 = g['t']; pide = max([salir(g)/PASO + REACCION] + ([salir(x)/PASO + REACCION + .04 - (x['t'] - t1) for x in G] if clip == 'Dos_palmas' else [])); prim = max(a['aviso'], pide + .03, t1 if clip == 'La_octava' or clip.startswith('Dragon_') else 0); suelta = t1 - .12; rp = suelta/(prim - .12) if clip != 'La_octava' else 1.0
            if clip == 'La_octava': prim = t1
            tramos = [(0.0, rp), (suelta, 1.0)]
            if clip == 'Clinch' and quien == 'tigre': tramos.append((t1 + .02, 1.32)); tramos.append((G[-1]['t'] + .3, 1.0))
            if not .4 <= rp <= 1.9: mal.append(f"{a['nombre']}: prepara a {rp:.2f}")
            rel = Reloj(tramos); tf = max(.01, min(rel.clip(rel.real(t1) - pide), max(.01, g['avisa'] if clip == 'Siete_punos' else 9))); va = [r2(max(.02, tf - .02), 3), r2(t1 - .05, 3)]
            if c['entra']: va = [r2(tf, 3), r2(min(t1 - .04, tf + max(.25, .55*(t1 - tf))), 3)]
            fijas = [dict(t=r2(tf, 3), golpe=0, s=r2(rel.real(t1) - rel.real(tf)), va=va)]; aviso = rel.real(t1)
        rel = Reloj(tramos)
        for i, g in enumerate(G):          # ninguna marca sale antes de que decida hacia dónde pega, y todas con tiempo de salir
            g['avisa'] = r2(max(g['avisa'], fijas[0]['t']) if g['forma'] != 'busca' else g['avisa'], 3); hay = rel.real(g['t']) - rel.real(g['avisa']); pide = salir(g)/PASO + REACCION; g['s'] = r2(hay)
            assert g['mult'] <= 2.0, clip
            if i and not g.get('misma') and 'si' not in g and clip not in ('Tres_canillas', 'Volado', 'Uno_dos') and hay + .02 < pide:
                falta = rel.clip(max(rel.real(fijas[0]['t']), rel.real(g['t']) - pide)); g['avisa'] = r2(falta, 3); g['s'] = r2(rel.real(g['t']) - rel.real(falta))
                if g['s'] + .03 < pide: mal.append(f"{a['nombre']}: el golpe {i + 1} avisa {g['s']} y salir toma {pide:.2f}")
        if clip == 'Clinch':
            t0, t1 = G[0]['t'], G[-1]['t'] + (.18 if quien == 'tigre' else 0); s = rel.real(t1) - rel.real(t0); b['agarre'] = dict(t=t0, hasta=r2(t1, 3), estado='aturdido', r=r2(1.0), s=r2(s), claves=presa(A, clip, t0, t1, rel.real, rel.clip))
            G[0].update(r=1.0)
        ctl = AM.control(dict(golpes=[dict(g) for g in G], agarre=b.get('agarre')), rel)
        if ctl > AM.RACHA_MAX: mal.append(f"{a['nombre']}: deja {ctl:.2f} s sin mando")
        b.update(mas); b['aviso'], b['dura'], b['sin_mando'], b['total'] = r2(aviso), r2(rel.real(c['corta'])), r2(ctl), r2(sum(g['mult'] for g in G)); b['ritmos'] = [[r2(x, 3), r2(y, 3)] for x, y in tramos]; b['fijas'] = fijas; b['efectos'] = efectos_de(PL, clip)
        S[c['id']] = {k: v for k, v in b.items() if v not in (None, '')}
    clips = {n: NOMBRES.get(n, n).replace('_loop', '') for n in PL.dur if n not in C and NOMBRES.get(n, n).replace('_loop', '') in glb.C and (not n.endswith('_loop') or n == 'Duelo_loop')}; vida = {v: x for n, v in clips.items() for x in [efectos_de(PL, n)] if x}          # los que van y vuelven sin parar no llevan
    f = dict(nivel=F['nivel'], rango='minijefe', velocidad=3.4, alto=r2(2.25*ESCALA), radio=.85, alcance=2.1, id=F['id'], nombre=F['nombre'], agresivo=True, enfriamiento=2.0, reaparece=120, escala=ESCALA, kit=F['id'], impulso=14.0, elemento=dict(pantera='electrico', tigre='fuego')[quien]); f.update(AM._stats(F['nivel'], 'minijefe'))
    J = dict(nombre=F['nombre'], ficha=f, raiz=F['raiz'], camina=r2(F['camina']*ESCALA), corre=r2(F['corre']*ESCALA), corre_desde=2.3, respiro=[.45, .9], gestos=F['gestos'], sorpresa=['Te_vio', 1.15, 3.0], gana=['Victoria', 1.0, 5.4], quieto=['Guardia', 1.0], cadera=r2(glb.mundo('Idle_loop', 'Cadera', 0)[1, 3], 3), con_efectos=[], ataques=S, efectos=vida)
    return J, mal
if __name__ == '__main__':
    malo = 0
    for quien in sys.argv[1:] or ('pantera', 'tigre'):
        J, mal = arma(quien); k = J['ficha']['id']; json.dump({k: J}, open(f'{RAIZ}/juego/datos/ataques_{k}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('==', J['nombre'], J['ficha']['vida'], J['ficha']['ataque'], J['ficha']['exp'])
        for i, a in J['ataques'].items(): print(f"  {i:12} daño {a['total']:<5} avisa {a['aviso']:<5} prepara a {a['ritmos'][0][1]:<6} dura {a['dura']:<5} sin mando {a['sin_mando']:<5} golpes {len(a['golpes'])} {sorted({g['forma'] for g in a['golpes']})} efectos {len(a['efectos'])}")
        print('  MAL:' if mal else '  cumple sus reglas', *mal, sep='\n   ' if mal else ' '); malo += len(mal)
    sys.exit(bool(malo))
