"""Los 18 ataques de la Hiena Carroñera en el formato con que ya pelean el sapo, el lince y el halcón (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr. Escribe juego/datos/ataques_hiena_carronera.json, que el juego no lee. Los números salen de
carronera_tabla.py; acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerla: reemplaza a la «Hiena Carroñera» de cuadritos conservando su id (hiena_carronera), sus campamentos y su carta; cambian la malla y el kit.
Hay que sumar CARRONERA a MONSTRUOS en ataques_monstruos.py con la ficha de abajo, agregarla a MODULO en tecnicas_juego.py y resolver lo que dice FALTA.

    python3 herramientas/carronera_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, carronera_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import carronera_ataques2          # noqa: registra los clips y sus segundos
from carronera_ataques import IMP as I
EMPUJON, SUBE = .35, 1.8          # segundos que dura un empujón; bloques que eleva
SUYOS = ('se_cura', 'enfurecida')          # lo que se pone ella misma va aparte

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), quemado=('quemado', q['dura'], a['extra']), veneno=('veneno', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.4)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados'] if q['estado'] not in SUYOS]
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
LEJOS = dict(entra=.6, estira=2.4, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador
_t = lambda c, i=0: I[c][i]

CARRONERA = dict(id='hiena_carronera', nombre='Hiena Carroñera', modelo='carronera/Hiena_carronera.glb', rival='carronera/Recluta_de_la_carronera.glb', escala=1.25, raiz='Hiena', camina=1.03, corre=3.0, corre_desde=1.9, ficha=None, respiro=(.55, 1.0),
    gestos=dict(Pasa_lista=2, Sopa=2, Nadie_se_queda_atras=1.5, Fuego_de_Tizon=2, Afila=2, Baila=1.5), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        tajo=tec('Tajo', [G('Tajo', _t('Tajo'))], z=1.75, de=0, hasta=2.8, peso=4, corta=2.7, grupo='basico'),
        marcha=tec('Tres_tajos', [G('Tres_tajos', t, **({} if i == 2 else dict(estados=()))) for i, t in enumerate(I['Tres_tajos'])], z=1.8, de=0, hasta=3.4, peso=2.2, corta=3.8, entra=1.6),
        reves=tec('Reves', [P('Reves', _t('Reves'), 2.6)], z=1.75, de=0, hasta=2.8, peso=2.0, corta=2.9, entra=.3, cono=180),
        cabezazo=tec('Cabezazo', [G('Cabezazo', _t('Cabezazo'))], z=1.4, de=0, hasta=2.0, peso=1.8, corta=3.4),
        desentierro=tec('Desentierro', [G('Desentierro', _t('Desentierro'))], z=1.65, de=.6, hasta=2.6, peso=1.8, corta=3.9),
        aplaston=tec('Aplaston', [G('Aplaston', _t('Aplaston'))], z=2.7, de=2.0, hasta=6.5, peso=2.0, corta=4.4, entra=5.0, viaja=(1.45, 2.0), abierto=(2.2, 2.2 + TB.DE['Aplaston']['abre'])),
        bocado=tec('Bocado', [G('Bocado', _t('Bocado'))], z=1.4, de=0, hasta=2.0, peso=1.6, corta=3.2, da=dict(estado='se_cura', valor=4, si_pega=1)),
        herrumbre=tec('Cuchilla', [F('Cuchilla', _t('Cuchilla'), 8.0, .8), F('Cuchilla', _t('Cuchilla', 1), 6.0, .8, reapunta=1)], z=2.9, de=2.8, hasta=8.0, peso=2.0, corta=5.0, entra=.4, estira=2.4, piezas=['Cuchilla']),
        red=tec('Red', [G('Red', _t('Red'))], z=2.9, de=2.0, hasta=6.0, peso=1.6, corta=3.2, entra=.4, estira=2.2, piezas=['RedBola', 'RedAbierta', 'Fx']),
        tambor=tec('Tambor', [P('Tambor', t, 4.6, salta=1, **({} if i == 0 else dict(estados=()))) for i, t in enumerate(I['Tambor'])], z=1.0, de=0, hasta=4.4, peso=1.6, corta=5.0, entra=.1, onda=1),
        cuerno=tec('Cuerno', [P('Cuerno', _t('Cuerno'), 5.0)], z=1.9, de=0, hasta=4.0, peso=1.4, corta=3.6, entra=.2, cono=60),
        estandarte=tec('Estandarte', [], z=1.0, de=0, hasta=8.0, peso=1.4, corta=2.7, entra=0, planta=dict(golpes=3, r=8.0, da=dict(estado='enfurecida', s=8, valor=25))),
        aliento=tec('Aliento', [P('Aliento', _t('Aliento'), 4.6)], z=2.4, de=.8, hasta=4.4, peso=1.8, corta=3.7, entra=.2, cono=70),
        estofado=tec('Estofado', [G('Estofado', _t('Estofado'))], z=2.6, de=1.6, hasta=6.0, peso=1.8, corta=3.6, deja=dict(s=TB.DE['Estofado']['zona'], r=TB.DE['Estofado']['radio'], cada=.5, veneno=.1, freno=0, color='caldo'), **LEJOS),
        soldado=tec('Soldado', [G('Soldado', _t('Soldado'))], z=3.9, de=2.8, hasta=8.0, peso=1.8, corta=3.6, entra=.4, estira=2.0, piezas=['Balde', 'Cubo', 'Fx']),
        ariete=tec('Ariete', [F('Ariete', _t('Ariete'), 8.0, 1.2)], z=5.0, de=3.0, hasta=8.0, peso=1.8, corta=4.6, entra=.4, viaja=(1.46, 2.75), si_falla=dict(clip='Aturdido_loop', s=TB.DE['Ariete']['abre'])),
        mil_voces=tec('Mil_voces', [F('Mil_voces', _t('Mil_voces'), 7.0, TB.DE['Mil_voces']['radio'])], z=2.7, de=1.0, hasta=6.5, peso=1.4, corta=3.6, entra=.2, carriles=[-2.55, -.85, .85, 2.55]),
        horda=tec('Horda', [G('Horda', _t('Horda'))], z=3.2, de=0, hasta=5.5, peso=6, corta=8.6, entra=1.0, seguros=[(.25, 2.15, 1.0), (2.0, -.75, 1.0), (-1.75, -.8, 1.0)], abierto=(6.4, 6.4 + TB.DE['Horda']['abre'])),
    ))
FALTA = ['parte: que el clip empiece en ese segundo y no en cero (lo de antes es para que en el video caiga a ritmo)', 'tambor: los golpes de tambor y los aros del color del estado son el aviso; hay que tocarlos junto con la marca del piso, y que suenen aunque la cámara no la mire',
         'cono: el Revés (medio círculo al frente), el Cuerno (60 grados) y el Aliento (70). Hoy el juego tiene círculo y franja', 'onda: el Tambor suelta un aro que crece por el piso; pega cuando pasa, no de una vez, y se esquiva saltando',
         'da: el Bocado la cura 4 % solo si te pega', 'planta: el Estandarte es un objeto que se queda en el mundo, aguanta tres golpes y la enfurece mientras siga en pie', 'deja: lo que queda en el piso hoy es una nube verde y redonda; para el Estofado sirve, solo cambia el dibujo',
         'carriles: en Mil voces pegan cuatro franjas paralelas y el seguro es el hueco entre dos', 'seguros: en La horda entera no pega a un bloque de cada soldado; y el que abraza a uno sale con un balde en la cabeza', 'si_falla: el Ariete la deja mareada solo cuando choca sin pillar a nadie',
         'soldados: Balde, Colador y Escoba se paran cerca suyo cuando está tranquila (tres mallas quietas); son los mismos del ataque final']

def corre_(v, p):
    """En el juego el pedazo de guardia del principio se salta: todo se cuenta desde `parte`."""
    c = lambda t: round(t - p, 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta']))
    for k in ('viaja', 'abierto'):
        if v.get(k): v[k] = tuple(max(0.0, c(t)) for t in v[k])
    if v.get('despues'): v['despues'] = [(c(t), q) for t, q in v['despues']]
    return dict(v, parte=round(p, 2))
def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. La ficha es la de la Hiena Carroñera de hoy, solo para poder probar: no se guarda."""
    A = {k: corre_(v, max(0.0, v['golpes'][0]['t'] - v['aviso'])) for k, v in CARRONERA['ataques'].items() if v['golpes']}; hoy = next(m for m in json.load(open(os.path.join(RAIZ, 'juego/datos/monstruos.json'), encoding='utf-8'))['monstruos'] if m['id'] == 'hiena_carronera')
    AM._ATAQUES = dict(hiena_carronera=[v['clip'] for v in CARRONERA['ataques'].values() if v['golpes']]); J = AM.arma(dict(CARRONERA, ataques=A, ficha={k: hoy[k] for k in ('nivel', 'rango', 'velocidad', 'alto', 'radio', 'alcance')})); J['ficha'] = None; J['aparte'] = {}
    p = CARRONERA['ataques']['estandarte']; J['ataques']['estandarte'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], dura=p['corta'], total=0, sin_mando=0)          # no le pega a nadie: no pasa por las cuentas del golpe
    return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_hiena_carronera.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego')
