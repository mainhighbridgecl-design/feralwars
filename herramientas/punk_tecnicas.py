"""Los 18 ataques de la Hiena Punk en el formato con que pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

Escribe juego/datos/ataques_hiena_punk.json, que lee juego3d/combate/hiena_punk.gd: ahí está el código de lo que solo hace ella. Los números salen de
punk_tabla.py; acá va lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas pruebas que
los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

    python3 herramientas/punk_juego.py [tabla]          la corre con los modelos de la versión para jugar

Lo que entiende solo hiena_punk.gd:
  hueco     el golpe «propio» no alcanza al que está más cerca que esto (Vaivén)          cono      grados del golpe «propio»: 50 al frente, 240 = todo menos la espalda
  seguros   círculos [x, z, radio] donde no pega (los ojos de la Obra maestra)             deja      charco que frena o raya de fuego (color, forma)
  persigue  el globo de chicle: desde qué segundo, a qué velocidad y cuánto dura           canta     el Pogo: hasta dónde baila, con cuántos golpes se corta y qué le da
  si_falla  si no mordió a nadie: desde qué segundo y cuánto queda mareada                  oculto    dentro del hoyo no se le puede pegar
  cuando    «rodeada»: solo con dos o más cerca, o si le pegan por la espalda               camino    bloques parejos que necesita por delante para usarlo
  lata      el color que agita al avisar
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, punk_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import punk_clips, punk_ataques2          # noqa: registra los clips y sus segundos
from punk_ataques import IMP as I
from punk_fx import OJO_M, en_mural
EMPUJON, SUBE = .35, 1.8          # segundos que dura un empujón; bloques que eleva

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor). Lo que se pone ella misma (se acelera) va aparte."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), quemado=('quemado', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.4)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados'] if q['estado'] != 'acelerada']
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
LEJOS = dict(entra=.6, estira=2.6, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador
AMARILLO, ROJO, MORADO, NEGRO = 'limon', 'rojo', 'morado', 'negro'          # el color de la lata que agita al avisar
E = 1.2          # su escala: lo pintado en el piso crece con ella
OJOS = [[round(float(q), 2) for q in (*(en_mural(x, y, TB.DE['Obra_maestra']['radio'])[[0, 2]]*E), r*TB.DE['Obra_maestra']['radio']*E)] for x, y, r in OJO_M]          # los dos ojos del dibujo

PUNK = dict(id='hiena_punk', nombre='Hiena Punk', modelo='punk/Hiena_punk.glb', rival='punk/Recluta_del_punk.glb', escala=E, raiz='Hiena', camina=.96, corre=3.2, corre_desde=1.9, ficha=dict(nivel=20, rango='minijefe', velocidad=3.1, alto=2.35, radio=.6, alcance=1.9), respiro=(.40, .80),
    gestos=dict(Firma_el_muro=2, Truco=2, Globo=2, Cruce=1.5, Cresta_de_Pelusa=1.5, Risa_triste=1, Recicla=2, Baila=2.5), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        candadazo=tec('Candadazo', [G('Candadazo', I['Candadazo'][0])], z=2.1, de=0, hasta=3.0, peso=4, corta=2.5, grupo='basico'),
        vaiven=tec('Vaiven', [P('Vaiven', t, 3.2, hueco=1.4) for t in I['Vaiven']], z=2.0, de=1.6, hasta=3.4, peso=2.2, corta=3.2, entra=.2),
        rompehuesos=tec('Rompehuesos', [G('Rompehuesos', I['Rompehuesos'][0])], z=1.3, de=0, hasta=1.9, peso=2.0, corta=3.0),
        pintura=tec('Pintura_en_la_cara', [P('Pintura_en_la_cara', I['Pintura_en_la_cara'][0], 2.3)], z=1.95, de=0, hasta=2.35, peso=1.6, corta=3.0, entra=.2, cono=50, estira=1.4, piezas=['Fx'], lata=MORADO),
        firma=tec('Firma_pegajosa', [G('Firma_pegajosa', I['Firma_pegajosa'][0], (('frenado', 2, 45),))], z=2.35, de=1.0, hasta=5.0, peso=1.8, corta=3.3, deja=dict(s=TB.DE['Firma_pegajosa']['zona'], r=1.6, cada=.5, freno=45, color='pintura'), lata=AMARILLO, **LEJOS),
        raya=tec('Raya_caliente', [F('Raya_caliente', I['Raya_caliente'][0], 6.0, .9)], z=2.75, de=1.0, hasta=5.5, peso=2.0, corta=3.2, deja=dict(s=TB.DE['Raya_caliente']['zona'], ancho=.9, cada=.5, quema=TB.DE['Raya_caliente']['extra'], largo=6.0, color='fuego'), lata=ROJO, entra=.6),
        paseo=tec('Paseo', [G('Paseo', I['Paseo'][0] + .02, ())], z=2.9, de=1.8, hasta=5.0, peso=1.6, corta=3.62, entra=.4, estira=1.6, piezas=['Eslabon', 'Candado'], camino=7.5, agarre=dict(t=I['Paseo'][0], hasta=3.30, estado='derribado', r=.6), despues=[(I['Paseo'][0] + .04, 1.60), (3.30, 1.0)]),
        tobillo=tec('Candado_al_tobillo', [F('Candado_al_tobillo', I['Candado_al_tobillo'][0], 6.0, .6, salta=1)], z=2.8, de=2.0, hasta=6.0, peso=1.8, corta=3.2, entra=.4, estira=2.4, piezas=['Eslabon', 'Candado']),
        palanca=tec('Palanca', [G('Palanca', I['Palanca'][0])], z=1.28, de=0, hasta=1.8, peso=1.8, corta=3.4),
        patineta=tec('Patineta_suelta', [F('Patineta_suelta', I['Patineta_suelta'][0], 8.0, .6, salta=1), F('Patineta_suelta', I['Patineta_suelta'][1], 8.0, .6, estados=(), salta=1, reapunta=1)], z=3.1, de=2.4, hasta=8.0, peso=2.2, corta=3.7, entra=.4, estira=2.6, piezas=['Patineta']),
        derrape=tec('Derrape', [F('Derrape', I['Derrape'][0], 6.0, 1.0)], z=4.2, de=3.4, hasta=7.0, peso=2.2, corta=3.4, entra=2.0, camino=5.0, abierto=(1.6, 1.6 + TB.DE['Derrape']['abre'])),
        hoyo=tec('Hoyo_pintado', [G('Hoyo_pintado', I['Hoyo_pintado'][0])], z=2.9, de=2.5, hasta=8.0, peso=1.8, corta=4.6, entra=5.0, viaja=(1.4, 2.0), oculto=(1.35, 2.6), si_falla=dict(t=3.45, s=TB.DE['Hoyo_pintado']['abre']), lata=NEGRO, aviso=2.3),
        carcajada=tec('Carcajada', [P('Carcajada', I['Carcajada'][0], TB.DE['Carcajada']['radio'])], z=1.4, de=0, hasta=3.4, peso=1.3, corta=4.6, entra=.2, cono=240),
        bombardeo=tec('Bombardeo', [G('Bombardeo', t, **({} if i == 0 else dict(reapunta=1))) for i, t in enumerate(I['Bombardeo'])], z=2.7, de=2.0, hasta=8.0, peso=1.8, corta=3.6, entra=.1, estira=2.6, piezas=['Fx', 'Pelusa'], despues=[(1.36, .82)]),
        remolino=tec('Remolino', [P('Remolino', t, **({} if i == 2 else dict(estados=()))) for i, t in enumerate(I['Remolino'])], z=1.6, de=0, hasta=2.4, peso=5, corta=3.2, entra=.2, cuando='rodeada'),
        globo=tec('Globo_de_chicle', [G('Globo_de_chicle', I['Globo_de_chicle'][0])], z=2.8, de=2.0, hasta=6.0, peso=1.6, corta=4.0, entra=.2, persigue=dict(t=1.42, velocidad=1.6, s=7.0), aviso=2.3),
        pogo=tec('Pogo', [], z=1.0, de=0, hasta=8.0, peso=1.4, corta=3.6, entra=0, canta=dict(desde=0.0, hasta=I['Pogo'][0], corta_con=3, da=dict(estado='acelerada', s=6, valor=25))),
        obra=tec('Obra_maestra', [P('Obra_maestra', I['Obra_maestra'][0], round(TB.DE['Obra_maestra']['radio']*E, 2), seguros=OJOS)], z=1.0, de=0, hasta=5.0, peso=6, corta=5.8 + TB.DE['Obra_maestra']['abre'], entra=.2, abierto=(5.8, 5.8 + TB.DE['Obra_maestra']['abre']), lata=ROJO, aviso=5.2),
    ))
def partes():
    """clip -> segundo en que empieza su aviso. Antes hay un compás de guardia (así caen a ritmo en el video): punk_juego.py lo recorta."""
    return {a['clip']: round(max(0.0, min([a['golpes'][0]['t']] + ([a['agarre']['t']] if a['agarre'] else [])) - a['aviso']), 2) for a in PUNK['ataques'].values() if a['golpes']}
def corre_(v, p):
    """Todos los segundos de un ataque, contados desde `p`."""
    c = lambda t: round(max(0.0, t - p), 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta'])); v['despues'] = [(c(t), q) for t, q in v['despues']]
    for k in ('viaja', 'abierto', 'oculto'):
        if v.get(k): v[k] = tuple(c(t) for t in v[k])
    if v['agarre']: v['agarre'] = dict(v['agarre'], t=c(v['agarre']['t']), hasta=c(v['agarre']['hasta']))
    for k in ('si_falla', 'persigue'):
        if v.get(k): v[k] = dict(v[k], t=c(v[k]['t']))
    return v
def arma(modelo, rival):
    """Pasa por las mismas cuentas y pruebas que los demás."""
    D = partes(); A = {k: corre_(v, D[v['clip']]) for k, v in PUNK['ataques'].items() if v['golpes']}
    AM._ATAQUES = dict(hiena_punk=[v['clip'] for v in PUNK['ataques'].values() if v['golpes']]); J = AM.arma(dict(PUNK, modelo=modelo, rival=rival, ataques=A)); p = PUNK['ataques']['pogo']; o = J['ataques']['obra']; o['fijas'][0].update(t=.02, s=round(o['aviso'] - .02, 2))          # el dibujo no gira con ella: queda fijo desde que empieza
    J['ataques']['pogo'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], fijas=[], ritmos=[[0.0, 1.0]], dura=p['corta'], total=0, sin_mando=0)          # no le pega a nadie: no pasa por las cuentas del golpe
    return J
def escribe(modelo, rival):
    J = arma(modelo, rival); json.dump({'hiena_punk': J}, open(os.path.join(RAIZ, 'juego/datos/ataques_hiena_punk.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
