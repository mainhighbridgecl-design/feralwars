"""Los 18 ataques del Zorrillo Granadero en el formato con que pelean el sapo, el lince, el halcón y la Hiena Punk (ataques_monstruos.py).

    python3 herramientas/zorrillo_juego.py tabla     escribe juego/datos/ataques_zorrillo_granadero.json

Los números salen de zorrillo_tabla.py; acá va lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Pasa
por las mismas pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando. Lo que solo hace él lo juega
juego3d/combate/zorrillo_granadero.gd, y se lo dicen estas palabras:
    pide      «nube»: solo si hay una nube de tufo en el piso; apunta a ella y la revienta entera (a él también, si está adentro)
    mina      lo que tira se queda en el piso `s` segundos y salta cuando la pisan (mina_zorrillo.gd)
    deja      lo que queda en el piso: tufo (envenena), huevo (frena) o ají (una pared de fuego de lado a lado)
    donde     (x, z) en medidas del modelo: cae ahí y no donde apunta
    cubre     recibe menos daño por delante, `media` grados para cada lado
    tumba     tantos golpes por la espalda se lo cortan
    huye      bloques que se aleja en el salto, entre los segundos de `vuela`
    mas_alla  apunta esos bloques más allá del jugador
"""
import json, os, sys
os.environ['ZORRILLO_JUEGO'] = '1'          # los lugares son los de la versión que se juega
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, zorrillo_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import zorrillo_clips, zorrillo_ataques2          # noqa: registra los clips y sus segundos
from zorrillo_ataques import IMP as T_, RAFAGA_X, CINTURON
EMPUJON, SUBE = .35, 1.6          # segundos que dura un empujón; bloques que levanta la mina

def est(clip, *cuales):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    a = TB.DE[clip]; o = []
    for q in a['estados']:
        n = q['estado']
        if not cuales or n in cuales: o.append(dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), veneno=('veneno', q['dura'], a['extra']), quemado=('quemado', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.0)).get(n, (n, q['dura'], q['valor'])))
    return o
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, mult=None, estados=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
LEJOS = dict(entra=.6, estira=2.8, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador
I = T_; C = I['Todo_el_cinturon']; RA = I['Rafaga_del_tambor']

ZORRILLO = dict(id='zorrillo_granadero', nombre='Zorrillo Granadero', modelo=None, rival=None, escala=1.4, raiz='Zorrillo', camina=.91, corre=3.4, corre_desde=1.9,
    ficha=dict(nivel=11, rango='normal', velocidad=2.8, alto=1.75, radio=.5, alcance=1.8), respiro=(.45, .95),
    gestos=dict(Se_bana=2, Colonia=2.5, Puesto_guardado=2, La_foto=1.5, Limpia_a_Margarita=2.5, Malabares=2, El_calcetin_formado=2, Estornudo=2, Cuerpo_a_tierra=1), sorpresa=('Te_vio', 1.4, 2.6), gana=('Victoria', 1.0, 6.4), quieto=('Guardia', 1.0), aparte={},
    ataques=dict(
        granadazo=tec('Granadazo', [G('Granadazo', I['Granadazo'][1], .35), G('Granadazo', I['Granadazo'][3], .35, reapunta=1)], z=2.8, de=2.4, hasta=12, peso=3, corta=2.75, grupo='basico', **LEJOS),
        tufo=tec('Bomba_de_tufo', [G('Bomba_de_tufo', I['Bomba_de_tufo'][1])], z=2.8, de=2.2, hasta=10, peso=2.6, corta=3.0, grupo='granada', deja=dict(que='tufo', s=TB.DE['Bomba_de_tufo']['zona'], r=2.0, cada=.5, veneno=.13), **LEJOS),
        chispazo=tec('Chispazo', [G('Chispazo', I['Chispazo'][1])], z=2.6, de=1.0, hasta=12, peso=14, corta=3.4, pide='nube', abierto=(2.3, 3.4), **LEJOS),
        cebolla=tec('Bomba_de_cebolla', [G('Bomba_de_cebolla', I['Bomba_de_cebolla'][2])], z=2.6, de=2.0, hasta=10, peso=2.4, corta=3.2, grupo='granada', **LEJOS),
        huevo=tec('Huevo_podrido', [G('Huevo_podrido', I['Huevo_podrido'][2])], z=2.5, de=1.8, hasta=9, peso=2.4, corta=2.9, grupo='granada', deja=dict(que='huevo', s=TB.DE['Huevo_podrido']['zona'], r=1.5, cada=.4, freno=45), **LEJOS),
        aji=tec('Aji_picante', [G('Aji_picante', I['Aji_picante'][1])], z=1.7, de=1.6, hasta=7.5, peso=2.2, corta=2.4, grupo='granada', deja=dict(que='aji', s=TB.DE['Aji_picante']['zona'], largo=2.0, ancho=.6, cada=.4, quema=.2), **LEJOS),
        rafaga=tec('Rafaga_del_tambor', [G('Rafaga_del_tambor', x + .25, donde=(RAFAGA_X[i], 2.9), **({'reapunta': 1} if i == 3 else {})) for i, x in enumerate(RA[:6])], z=2.9, de=2.0, hasta=9, peso=2, corta=5.2, despues=[(RA[2] + .25, .23), (RA[3] + .25, 1.0)], abierto=(2.7, 5.0), **LEJOS),          # dos tandas de tres: entre una y otra vuelve a apuntar
        mortero=tec('Mortero', [G('Mortero', I['Mortero'][3], estados=()), G('Mortero', I['Mortero'][4], estados=(), reapunta=1), G('Mortero', I['Mortero'][5], reapunta=1)], z=3.0, de=3.0, hasta=14, peso=2.4, corta=4.4, despues=[(I['Mortero'][3], .52)], **LEJOS),
        mina=tec('Mina', [G('Mina', I['Mina'][1], TB.DE['Mina']['danio'] + TB.DE['Mina']['extra'])], z=1.8, de=1.6, hasta=6, peso=1.8, corta=2.45, mina=dict(s=TB.DE['Mina']['zona'], arma=TB.DE['Mina']['aviso'], salta=.28), entra=.6, estira=2.6, piezas=['Fx']),
        patada=tec('Patada_a_la_granada', [G('Patada_a_la_granada', I['Patada_a_la_granada'][2], salta=1)], z=2.45, de=1.6, hasta=8, peso=2.4, corta=1.9, **LEJOS),
        boleadoras=tec('Boleadoras', [G('Boleadoras', I['Boleadoras'][1], salta=1), g(I['Boleadoras'][2], TB.DE['Boleadoras']['extra'], r=1.0, si=0)], z=2.6, de=2.0, hasta=8, peso=2, corta=3.6, **LEJOS),
        calcetin=tec('El_calcetin', [G('El_calcetin', I['El_calcetin'][2])], z=2.3, de=1.8, hasta=8, peso=1.8, corta=3.4, **LEJOS),
        culatazo=tec('Culatazo', [G('Culatazo', I['Culatazo'][0])], z=.95, de=0, hasta=1.6, peso=3, corta=1.5, entra=.5),
        coletazo=tec('Coletazo', [G('Coletazo', I['Coletazo'][1], forma='propio')], z=.9, de=0, hasta=2.2, peso=2.2, corta=1.9, entra=.2, cuando='rodeado'),
        salto_cohete=tec('Salto_cohete', [G('Salto_cohete', I['Salto_cohete'][0], forma='propio')], z=.4, de=0, hasta=1.25, peso=2.4, corta=2.4, entra=.1, huye=5.0, vuela=I['Salto_cohete']),
        trinchera=tec('Trinchera', [], z=2.9, de=3.5, hasta=11, peso=1.2, corta=5.2, cubre=dict(desde=1.15, hasta=5.2, reduce=.6, media=80)),
        cola_en_alto=tec('Cola_en_alto', [G('Cola_en_alto', I['Cola_en_alto'][5], estados=est('Cola_en_alto', 'veneno', 'cegado'), forma='propio', r=TB.DE['Cola_en_alto']['alcance']), g(I['Cola_en_alto'][5] + .02, 0, *est('Cola_en_alto', 'aterrorizado'), si=0, cerca=3.0)], z=2.1, de=0, hasta=5.5, peso=5, corta=5.0, entra=.2, cono=70, tumba=dict(golpes=3, s=1.7), abierto=(3.6, 5.0)),
        cinturon=tec('Todo_el_cinturon', [g(C[1] + .12*i, TB.DE['Todo_el_cinturon']['danio'], *e, r=TB.DE['Todo_el_cinturon']['radio'], donde=CINTURON[i], color=k) for i, (k, e) in enumerate((('ambar', ()), ('verde', est('Todo_el_cinturon', 'veneno')), ('lila', est('Todo_el_cinturon', 'cegado')), ('yema', est('Todo_el_cinturon', 'frenado')), ('rojo', est('Todo_el_cinturon', 'quemado')), ('ambar', ())))], z=2.8, mas_alla=1.2, ronda=1.0, de=0, hasta=10, peso=6, corta=6.6, abierto=(3.4, 6.4), entra=.4, estira=2.0, piezas=['Fx']),
    ))

def arma(modelo, rival):
    """Pasa por las mismas cuentas y pruebas que los demás."""
    M = dict(ZORRILLO, modelo=modelo, rival=rival); AM._ATAQUES = dict(zorrillo_granadero=[v['clip'] for v in M['ataques'].values() if v['golpes']]); J = AM.arma(dict(M, ataques={k: v for k, v in M['ataques'].items() if v['golpes']}))
    p = M['ataques']['trinchera']; r = [[0.0, 1.0], [1.7, .8]]          # no le pega a nadie: no pasa por las cuentas del golpe
    J['ataques']['trinchera'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre', 'entra')}, golpes=[], fijas=[], ritmos=r, dura=round(AM.Reloj([tuple(q) for q in r]).real(p['corta']), 2), total=0, sin_mando=0)
    d = M['ataques']['aji']['deja']; J['ataques']['aji']['golpes'][0].update(forma='muro', largo=d['largo'], ancho=d['ancho'])          # el círculo era para la cuenta: pega en lo que arde
    f = J['ataques']['cinturon']['fijas'][0]; rel = AM.Reloj([tuple(q) for q in J['ataques']['cinturon']['ritmos']]); f.update(t=.3, s=round(rel.real(C[1]) - rel.real(.3), 2)); f['va'][0] = .3          # son seis círculos para leer: se marcan antes
    J['ataques']['mina']['total'] = 0; return J          # el golpe es de la mina, si la pisan
def escribe(modelo, rival):
    J = arma(modelo, rival); json.dump({'zorrillo_granadero': J}, open(os.path.join(RAIZ, 'juego/datos/ataques_zorrillo_granadero.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
