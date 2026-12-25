"""Los 18 ataques del Zorrillo Granadero en el formato con que ya pelean el sapo, el lince y el halcón (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr, y su nivel, rango y lugar los decide wAr. Escribe juego/datos/ataques_zorrillo_granadero.json, que
el juego no lee. Los números salen de zorrillo_tabla.py; acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a
qué distancia lo elige. Corre las mismas pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerlo: sumar ZORRILLO a MONSTRUOS en ataques_monstruos.py con su ficha (nivel, rango, velocidad, alto, radio, alcance), agregarlo a MODULO en
tecnicas_juego.py, y resolver lo que dice FALTA, que ese código todavía no sabe hacer.

    python3 herramientas/zorrillo_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, zorrillo_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import zorrillo_clips, zorrillo_ataques2          # noqa: registra los clips y sus segundos
from zorrillo_ataques import IMP as T_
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

ZORRILLO = dict(id='zorrillo_granadero', nombre='Zorrillo Granadero', modelo='zorrillo/Zorrillo_granadero.glb', rival='zorrillo/Recluta_del_zorrillo.glb', escala=1.4, raiz='Zorrillo', camina=.67, corre=2.4, corre_desde=1.7, ficha=None, respiro=(.45, .95),
    gestos=dict(Se_bana=2, Colonia=2.5, Puesto_guardado=2, La_foto=1.5, Limpia_a_Margarita=2.5, Malabares=2, El_calcetin_formado=2, Estornudo=2, Cuerpo_a_tierra=1), sorpresa=('Te_vio', 1.4, 2.6), gana=('Victoria', 1.0, 6.4), quieto=('Guardia', 1.0), aparte={},
    ataques=dict(
        granadazo=tec('Granadazo', [G('Granadazo', I['Granadazo'][1], .35), G('Granadazo', I['Granadazo'][3], .35, reapunta=1)], z=2.8, de=2.4, hasta=12, peso=3, corta=2.75, grupo='basico', **LEJOS),
        tufo=tec('Bomba_de_tufo', [G('Bomba_de_tufo', I['Bomba_de_tufo'][1])], z=2.8, de=2.2, hasta=10, peso=2.6, corta=3.0, grupo='granada', deja=dict(s=5.0, r=2.0, cada=.5, veneno=.13, freno=0), **LEJOS),
        chispazo=tec('Chispazo', [G('Chispazo', I['Chispazo'][1])], z=2.6, de=2.2, hasta=12, peso=5, corta=3.4, pide='nube', **LEJOS),
        cebolla=tec('Bomba_de_cebolla', [G('Bomba_de_cebolla', I['Bomba_de_cebolla'][2])], z=2.6, de=2.0, hasta=10, peso=2.4, corta=3.2, grupo='granada', **LEJOS),
        huevo=tec('Huevo_podrido', [G('Huevo_podrido', I['Huevo_podrido'][2])], z=2.5, de=1.8, hasta=9, peso=2.4, corta=2.9, grupo='granada', deja=dict(s=4.0, r=1.5, cada=.5, veneno=0, freno=45), **LEJOS),
        aji=tec('Aji_picante', [G('Aji_picante', I['Aji_picante'][1])], z=1.7, de=1.6, hasta=9, peso=2.2, corta=2.4, grupo='granada', deja=dict(s=3.0, r=1.2, cada=.5, veneno=.1, freno=0), **LEJOS),
        rafaga=tec('Rafaga_del_tambor', [G('Rafaga_del_tambor', t, reapunta=1) if i == 3 else G('Rafaga_del_tambor', t) for i, t in enumerate(x + .25 for x in RA[:6])], z=2.9, de=2.0, hasta=9, peso=2, corta=5.2, despues=[(RA[2] + .25, .23), (RA[3] + .25, 1.0)], abierto=(2.7, 5.0), **LEJOS),          # dos tandas de tres: entre una y otra vuelve a apuntar
        mortero=tec('Mortero', [G('Mortero', I['Mortero'][3], estados=()), G('Mortero', I['Mortero'][4], estados=(), reapunta=1), G('Mortero', I['Mortero'][5], reapunta=1)], z=3.0, de=3.0, hasta=14, peso=2.4, corta=4.4, despues=[(I['Mortero'][3], .52)], **LEJOS),
        mina=tec('Mina', [G('Mina', I['Mina'][3], TB.DE['Mina']['danio'] + TB.DE['Mina']['extra'])], z=1.8, de=0, hasta=6, peso=1.8, corta=4.4, aviso=1.8, mina=dict(s=TB.DE['Mina']['zona'], r=TB.DE['Mina']['radio'], avisa=TB.DE['Mina']['aviso']), entra=.6, estira=2.0, piezas=['Fx']),
        patada=tec('Patada_a_la_granada', [G('Patada_a_la_granada', I['Patada_a_la_granada'][2], salta=1)], z=2.45, de=1.6, hasta=8, peso=2.4, corta=1.9, **LEJOS),
        boleadoras=tec('Boleadoras', [G('Boleadoras', I['Boleadoras'][1], salta=1), g(I['Boleadoras'][2], TB.DE['Boleadoras']['extra'], r=1.0, si=0)], z=2.6, de=2.0, hasta=8, peso=2, corta=3.6, **LEJOS),
        calcetin=tec('El_calcetin', [G('El_calcetin', I['El_calcetin'][2])], z=2.3, de=1.8, hasta=8, peso=1.8, corta=3.4, **LEJOS),
        culatazo=tec('Culatazo', [G('Culatazo', I['Culatazo'][0])], z=.95, de=0, hasta=1.6, peso=3, corta=1.5, entra=.5),
        coletazo=tec('Coletazo', [G('Coletazo', I['Coletazo'][1], forma='propio')], z=.9, de=0, hasta=2.2, peso=2.2, corta=1.9, entra=.2, cuando='atras'),
        salto_cohete=tec('Salto_cohete', [G('Salto_cohete', I['Salto_cohete'][0], forma='propio')], z=.4, de=0, hasta=1.6, peso=2.4, corta=2.4, entra=.1, huye=5.0),
        trinchera=tec('Trinchera', [], z=2.9, de=4.0, hasta=12, peso=1.2, corta=5.2, cubre=dict(s=TB.DE['Trinchera']['zona'], reduce=.6, media=80)),
        cola_en_alto=tec('Cola_en_alto', [G('Cola_en_alto', I['Cola_en_alto'][5], estados=est('Cola_en_alto', 'veneno', 'cegado')), g(I['Cola_en_alto'][5] + .02, 0, *est('Cola_en_alto', 'aterrorizado'), r=1.2, si=0)], z=2.1, de=0, hasta=8, peso=5, corta=5.0, estira=2.2, piezas=['Fx'], entra=.4, tumba=3),
        cinturon=tec('Todo_el_cinturon', [g(C[1] + .12*i, TB.DE['Todo_el_cinturon']['danio'], *e, r=TB.DE['Todo_el_cinturon']['radio'], donde=p) for i, (p, e) in enumerate((((-.92, 2.25), ()), ((.92, 2.18), est('Todo_el_cinturon', 'veneno')), ((-.98, 3.32), est('Todo_el_cinturon', 'cegado')), ((0, 1.78), est('Todo_el_cinturon', 'frenado')), ((.96, 3.30), est('Todo_el_cinturon', 'quemado')), ((0, 3.80), ())))], z=2.6, de=0, hasta=10, peso=6, corta=6.6, abierto=(3.4, 6.4), entra=.4, estira=2.0, piezas=['Fx']),
    ))
FALTA = ['pide «nube»: el Chispazo solo sale si quedó una nube de tufo en el suelo, y la revienta entera (a él también, si está adentro)', 'mina: que la Mina espere en el suelo hasta 12 s y salte recién cuando alguien la pisa', 'deja de fuego y de huevo: la nube que queda hoy es siempre verde y de veneno; el ají es una franja de fuego y el huevo un charco que frena',
         'cubre: la Trinchera recibe menos daño solo por delante durante 5 s', 'tumba: tres golpes por la espalda cortan la Cola en alto', 'donde: las seis granadas de Todo el cinturón caen en lugares distintos y cada una deja un hueco', 'huye: el Salto cohete lo aleja 5 bloques']

def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. La ficha es prestada, solo para poder probar: no se guarda."""
    AM._ATAQUES = dict(zorrillo_granadero=[v['clip'] for v in ZORRILLO['ataques'].values() if v['golpes']]); M = dict(ZORRILLO, ficha=dict(nivel=11, rango='normal', velocidad=3.0, alto=1.75, radio=.5, alcance=1.8), ataques={k: v for k, v in ZORRILLO['ataques'].items() if v['golpes']}); J = AM.arma(M)
    J['ficha'] = None; J['aparte'] = {}; J['ataques'].update({k: {q: x for q, x in v.items() if x not in (None, [], '')} for k, v in ZORRILLO['ataques'].items() if not v['golpes']}); return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_zorrillo_granadero.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo. Nivel, rango y lugar están sin decidir.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(TB.revisa() or 'cumple las reglas del juego')
