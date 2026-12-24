"""Los 18 ataques del Bisonte Blindado en el formato con que ya pelean el sapo, el lince y el halcón (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr, y su nivel, rango y lugar los decide wAr. Escribe juego/datos/ataques_bisonte_blindado.json, que
el juego no lee. Los números salen de bisonte_tabla.py; acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a
qué distancia lo elige. Corre las mismas pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerlo: sumar BISONTE a MONSTRUOS en ataques_monstruos.py con su ficha (nivel, rango, velocidad, alto, radio, alcance), agregarlo a MODULO en
tecnicas_juego.py, y resolver lo que dice FALTA, que ese código todavía no sabe hacer.

    python3 herramientas/bisonte_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, bisonte_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import bisonte_clips, bisonte_ataques2          # noqa: registra los clips y sus segundos
from bisonte_ataques import IMP as I
EMPUJON, SUBE = .35, 1.6          # segundos que dura un empujón; bloques que levanta la cornada

def est(clip, *cuales, parte=1.0):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    o = []
    for q in TB.DE[clip]['estados']:
        n = q['estado']
        if not cuales or n in cuales: o.append(dict(empujado=('empujado', EMPUJON, q['valor']*parte), elevado=('elevado', q['dura'], SUBE), atraido=('atraido', .45, q['valor'])).get(n, (n, q['dura'], q['valor'])))
    return o
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, mult=None, estados=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
LINEA = dict(entra=.4, estira=2.6, piezas=['Fx'])          # lo que corre por el suelo se alarga hasta donde está el jugador
D_ = TB.DE

BISONTE = dict(id='bisonte_blindado', nombre='Bisonte Blindado', modelo='bisonte/Bisonte_blindado.glb', rival='bisonte/Recluta_del_bisonte.glb', escala=1.35, raiz='Bisonte', camina=.65, corre=2.3, corre_desde=1.7, ficha=None, respiro=(.55, 1.05),
    gestos=dict(Teje=2.5, Bufanda_para_Bolita=2, Se_esconde=2, Casi_la_pisa=2, Espejo=2, Revolcon=1.5, Toma_mate=2.5, Se_rasca=2, Levanta_tronco=1.5, La_mosca=2, La_foto_del_peloton=1.5), sorpresa=('Te_vio', 1.4, 3.2), gana=('Victoria', 1.0, 6.8), quieto=('Guardia', 1.0), aparte={},
    ataques=dict(
        escudazo=tec('Escudazo', [G('Escudazo', I['Escudazo'][0])], z=1.25, de=0, hasta=2.6, peso=3, corta=1.5, grupo='basico'),
        cabezazo=tec('Cabezazo', [G('Cabezazo', I['Cabezazo'][0])], z=1.05, de=0, hasta=1.8, peso=2.4, corta=1.9, entra=.6),
        embestida=tec('Embestida', [G('Embestida', I['Embestida'][2])], z=4.1, de=3.0, hasta=9, peso=4, corta=4.2, viaja=(1.42, I['Embestida'][2]), despues=[(I['Embestida'][2] - .1, 1.0)], choca=dict(s=D_['Embestida']['abre'], clip='Se_estrella', desde=1.42)),
        cornada=tec('Cornada_al_cielo', [G('Cornada_al_cielo', I['Cornada_al_cielo'][0]), g(I['Cornada_al_cielo'][1], D_['Cornada_al_cielo']['extra'], r=1.0, si=0)], z=1.15, de=0, hasta=1.9, peso=2.6, corta=3.4, entra=.5),
        topadora=tec('Topadora', [G('Topadora', t, estados=est('Topadora', parte=.25), salta=1) if i == 0 else g(t, D_['Topadora']['danio'], *est('Topadora', parte=.25), r=1.1, si=0) for i, t in enumerate(I['Topadora'])], z=1.6, de=0, hasta=3.0, peso=2.4, corta=2.9, entra=.8, lleva=(I['Topadora'][0], I['Topadora'][3])),
        barrido=tec('Barrido', [G('Barrido', I['Barrido'][1], forma='propio')], z=.9, de=0, hasta=2.4, peso=2.2, corta=2.2, entra=.1, cuando='rodeado'),
        pisoton=tec('Pisoton', [G('Pisoton', I['Pisoton'][0], forma='propio', salta=1)], z=.9, de=0, hasta=2.6, peso=2.2, corta=2.2, entra=.1),
        rompesuelo=tec('Rompesuelo', [g(I['Rompesuelo'][1], D_['Rompesuelo']['danio'], *est('Rompesuelo'), forma='franja', r=.8, largo=D_['Rompesuelo']['alcance'], ancho=D_['Rompesuelo']['radio'])], z=1.0, de=1.6, hasta=7, peso=2.6, corta=3.3, deja=dict(s=D_['Rompesuelo']['zona'], r=.8, cada=.5, veneno=0, freno=45, franja=1), **LINEA),
        planchazo=tec('Planchazo', [G('Planchazo', I['Planchazo'][0])], z=2.2, de=1.2, hasta=4.4, peso=2.6, corta=4.7, abierto=(1.9, 4.3)),
        lazo=tec('Lazo_de_lana', [G('Lazo_de_lana', I['Lazo_de_lana'][1]), g(I['Lazo_de_lana'][2], 0, r=1.0, si=0)], z=4.2, de=3.0, hasta=8, peso=3, corta=3.4, **LINEA),
        abrazo=tec('Abrazo_blindado', [G('Abrazo_blindado', I['Abrazo_blindado'][1]), *[g(t, D_['Abrazo_blindado']['danio'], r=1.0, si=0) for t in I['Abrazo_blindado'][2:]]], z=.85, de=0, hasta=1.7, peso=1.8, corta=4.4, entra=.5),
        bola=tec('Bola_Bolita', [G('Bola_Bolita', I['Bola_Bolita'][1], salta=1), g(I['Bola_Bolita'][2], D_['Bola_Bolita']['extra'], forma='franja', r=.6, largo=4.0, ancho=.5)], z=3.8, de=2.4, hasta=10, peso=3, corta=2.9, **LINEA),
        resoplido=tec('Resoplido', [G('Resoplido', I['Resoplido'][1])], z=2.0, de=0, hasta=4, peso=2, corta=2.8, entra=.4),
        bramido=tec('Bramido', [G('Bramido', I['Bramido'][0] + .30, forma='propio')], z=.9, de=0, hasta=5, peso=2, corta=3.4, entra=0, cuando='aliados'),
        trineo=tec('Trineo', [G('Trineo', I['Trineo'][1])], z=3.8, de=2.6, hasta=8, peso=2.4, corta=4.2, viaja=(I['Trineo'][0], I['Trineo'][1]), abierto=(2.9, 3.9)),
        muro=tec('Muro', [], z=1.0, de=0, hasta=9, peso=2.4, corta=4.5, cubre=dict(s=D_['Muro']['zona'], reduce=.6, aliados=1, atras=2.7), cuando='aliados'),
        devuelve=tec('Devuelve_el_golpe', [], z=1.2, de=0, hasta=2.6, peso=2, corta=2.6, devuelve=dict(desde=.45, hasta=I['Devuelve_el_golpe'][0], mult=D_['Devuelve_el_golpe']['danio'], estados=[dict(tipo=n, s=s, valor=v) for n, s, v in est('Devuelve_el_golpe')], frente=80)),
        estampida=tec('Estampida', [G('Estampida', t, estados=est('Estampida', 'derribado' if i == 2 else 'empujado'), **(dict(reapunta=1) if i else {})) for i, t in enumerate(I['Estampida'][:3])], z=3.0, de=0, hasta=12, peso=6, corta=8.8, viaja=(1.42, I['Estampida'][0]), abierto=(I['Estampida'][3], 9.0)),
    ))
FALTA = ['cubre con aliados: el Muro protege a los monstruos que están detrás suyo (reciben 60 % menos durante 6 s); hoy nadie protege a otro', 'provocado sobre el jugador: mientras dura el Bramido solo puede tener de blanco al bisonte; hoy ese estado no existe para jugadores', 'atraido desde lejos: el estado ya existe; falta probar que el Lazo de lana arrastre desde 8 bloques y que el lazo dibujado se estire hasta el jugador', 'deja en franja: la grieta del Rompesuelo frena a lo largo de una línea, no en un círculo',
         'choca: si la Embestida no encuentra a nadie y da con un muro o un árbol, juega Se_estrella y queda 2 s abierto', 'lleva: la Topadora empuja al jugador con el escudo mientras corre', 'vuelta de Bolita: la Bola Bolita pega también cuando regresa', 'devuelve: rebota el golpe solo si se lo dieron por delante mientras el escudo brilla', 'reapunta con corrida: las tres pasadas de la Estampida cruzan la zona de lado a lado', 'cuando=aliados: Muro y Bramido salen solo si hay otro monstruo cerca']

def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. La ficha es prestada, solo para poder probar: no se guarda."""
    P = {k: v for k, v in BISONTE['ataques'].items() if v['golpes']}; AM._ATAQUES = dict(bisonte_blindado=[v['clip'] for v in P.values()]); J = AM.arma(dict(BISONTE, ficha=dict(nivel=12, rango='normal', velocidad=2.6, alto=2.4, radio=.7, alcance=2.0), ataques=P))
    J['ficha'] = None; J['aparte'] = {}; J['ataques'].update({k: {q: x for q, x in v.items() if x not in (None, [], '')} for k, v in BISONTE['ataques'].items() if not v['golpes']}); return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_bisonte_blindado.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo. Nivel, rango y lugar están sin decidir.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(TB.revisa() or 'cumple las reglas del juego')
