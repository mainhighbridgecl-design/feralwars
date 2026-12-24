"""Los 18 ataques de la Hiena Punk en el formato con que ya pelean el sapo, el lince y el halcón (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr. Escribe juego/datos/ataques_hiena_punk.json, que el juego no lee. Los números salen de punk_tabla.py;
acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas pruebas que los demás:
que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerla: reemplaza a la «Hiena Carroñera» conservando su id (hiena_carronera), sus campamentos y su carta; cambian solo la malla y el kit. Hay que sumar
PUNK a MONSTRUOS en ataques_monstruos.py con la ficha de abajo, agregarla a MODULO en tecnicas_juego.py y resolver lo que dice FALTA.

    python3 herramientas/punk_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, punk_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import punk_clips, punk_ataques2          # noqa: registra los clips y sus segundos
from punk_ataques import IMP as I
EMPUJON, SUBE = .35, 1.8          # segundos que dura un empujón; bloques que eleva

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor). Lo que se pone ella misma (se acelera) va aparte."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), quemado=('quemado', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.4), arrastrado=('arrastrado', q['dura'], 6.0)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados'] if q['estado'] != 'acelerada']
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
LEJOS = dict(entra=.6, estira=2.6, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador
AMARILLO, ROJO, MORADO, CELESTE = 'limon', 'rojo', 'morado', 'celeste'          # el color de la lata que agita al avisar

PUNK = dict(id='hiena_punk', nombre='Hiena Punk', modelo='punk/Hiena_punk.glb', rival='punk/Recluta_del_punk.glb', escala=1.2, raiz='Hiena', camina=.96, corre=3.2, corre_desde=1.9, ficha=None, respiro=(.40, .80),
    gestos=dict(Firma_el_muro=2, Truco=2, Globo=2, Cruce=1.5, Cresta_de_Pelusa=1.5, Risa_triste=1, Recicla=2, Baila=2.5), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        candadazo=tec('Candadazo', [G('Candadazo', I['Candadazo'][0])], z=2.1, de=0, hasta=3.0, peso=4, corta=2.5, grupo='basico'),
        vaiven=tec('Vaiven', [P('Vaiven', t, 3.2, hueco=1.4) for t in I['Vaiven']], z=2.0, de=1.6, hasta=3.4, peso=2.2, corta=3.2, entra=.2),
        rompehuesos=tec('Rompehuesos', [G('Rompehuesos', I['Rompehuesos'][0])], z=1.3, de=0, hasta=1.9, peso=2.0, corta=3.0),
        pintura=tec('Pintura_en_la_cara', [P('Pintura_en_la_cara', I['Pintura_en_la_cara'][0], 1.6)], z=1.95, de=0, hasta=3.0, peso=1.6, corta=3.0, entra=.2, cono=50, estira=1.4, piezas=['Fx'], lata=MORADO),
        firma=tec('Firma_pegajosa', [G('Firma_pegajosa', I['Firma_pegajosa'][0], (('frenado', 2, 45),))], z=2.35, de=1.0, hasta=5.0, peso=1.8, corta=4.2, deja=dict(s=TB.DE['Firma_pegajosa']['zona'], r=1.6, cada=.5, veneno=0, freno=45, color='pintura'), lata=AMARILLO, **LEJOS),
        raya=tec('Raya_caliente', [F('Raya_caliente', I['Raya_caliente'][0], 6.0, .9)], z=2.75, de=1.0, hasta=5.5, peso=2.0, corta=3.2, deja=dict(s=TB.DE['Raya_caliente']['zona'], r=.9, cada=.5, veneno=.1, freno=0, forma='franja', largo=6.0, color='fuego'), lata=ROJO, **LEJOS),
        paseo=tec('Paseo', [F('Paseo', I['Paseo'][0], 5.0, .6)], z=2.9, de=1.8, hasta=5.0, peso=1.6, corta=3.6, entra=.4, estira=2.0, piezas=['Eslabon', 'Candado'], arrastra=dict(s=1.2, bloques=6)),
        tobillo=tec('Candado_al_tobillo', [F('Candado_al_tobillo', I['Candado_al_tobillo'][0], 6.0, .6, salta=1)], z=2.8, de=2.0, hasta=6.0, peso=1.8, corta=3.2, entra=.4, estira=2.4, piezas=['Eslabon', 'Candado']),
        palanca=tec('Palanca', [G('Palanca', I['Palanca'][0])], z=1.28, de=0, hasta=1.8, peso=1.8, corta=3.4),
        patineta=tec('Patineta_suelta', [F('Patineta_suelta', I['Patineta_suelta'][0], 8.0, .6, salta=1), F('Patineta_suelta', I['Patineta_suelta'][1], 8.0, .6, estados=(), salta=1, reapunta=1)], z=3.1, de=2.4, hasta=8.0, peso=2.2, corta=3.7, entra=.4, estira=2.6, piezas=['Patineta']),
        derrape=tec('Derrape', [F('Derrape', I['Derrape'][0], 6.0, 1.0)], z=1.6, de=2.4, hasta=6.5, peso=2.2, corta=3.4, entra=6.0, viaja=(.75, I['Derrape'][0]), abierto=(1.6, 1.6 + TB.DE['Derrape']['abre'])),
        hoyo=tec('Hoyo_pintado', [G('Hoyo_pintado', I['Hoyo_pintado'][0])], z=2.4, de=2.5, hasta=8.0, peso=1.8, corta=4.6, entra=7.0, viaja=(1.4, 2.0), escondida=(1.35, 2.6), si_falla=dict(clip='Aturdido_loop', s=TB.DE['Hoyo_pintado']['abre'])),
        carcajada=tec('Carcajada', [P('Carcajada', I['Carcajada'][0], TB.DE['Carcajada']['radio'])], z=1.4, de=0, hasta=3.4, peso=1.3, corta=4.6, entra=.2, cono=240),
        bombardeo=tec('Bombardeo', [G('Bombardeo', t, **({} if i == 0 else dict(reapunta=1))) for i, t in enumerate(I['Bombardeo'])], z=2.6, de=2.0, hasta=8.0, peso=1.8, corta=3.6, entra=.1, estira=2.6, piezas=['Fx', 'Pelusa'], suelta=1, despues=[(1.36, .82)]),
        remolino=tec('Remolino', [P('Remolino', t, **({} if i == 2 else dict(estados=()))) for i, t in enumerate(I['Remolino'])], z=1.6, de=0, hasta=2.4, peso=1.6, corta=3.2, entra=.2, cuando='rodeada'),
        globo=tec('Globo_de_chicle', [G('Globo_de_chicle', I['Globo_de_chicle'][0])], z=2.8, de=2.0, hasta=6.0, peso=1.6, corta=4.0, persigue=dict(velocidad=1.6, vida=1), **LEJOS),
        pogo=tec('Pogo', [], z=1.0, de=0, hasta=8.0, peso=1.4, corta=3.6, entra=0, canta=dict(desde=0.0, hasta=I['Pogo'][0], corta_con=3, da=dict(estado='acelerada', s=6, valor=25))),
        obra=tec('Obra_maestra', [P('Obra_maestra', I['Obra_maestra'][0], TB.DE['Obra_maestra']['radio'], seguros=[(-1.5, 1.0, .8), (1.5, 1.0, .8)])], z=1.0, de=0, hasta=5.0, peso=6, corta=5.6, entra=.2, abierto=(5.8, 5.8 + TB.DE['Obra_maestra']['abre']), lata=ROJO),
    ))
FALTA = ['parte: que el clip empiece en ese segundo y no en cero (lo de antes es un compás de guardia, para que en el video caiga a ritmo)', 'lata: el color de la pintura que agita antes de atacar, y el sonido de la bolita, son el aviso; hay que prenderlos con la marca del piso',
         'hueco: el Vaivén pega en un anillo, así que pegarse a ella es seguro. Hoy el juego tiene círculo y franja', 'cono: la Pintura en la cara (50 grados al frente) y la Carcajada (240, todo menos la espalda)',
         'deja: hoy lo que queda en el piso es una nube verde, redonda y de veneno; la Firma pegajosa necesita un charco que solo frena y la Raya caliente una franja de fuego', 'arrastra: el Paseo lleva al jugador seis bloques detrás de la patineta; en los estados del juego está «atraído», que lo acerca, pero no uno que se lo lleve',
         'escondida: mientras está dentro del Hoyo pintado no se le puede pegar ni marcar', 'suelta: las latas del Bombardeo las tira Pelusa, y ella puede seguir caminando mientras caen', 'persigue: el Globo de chicle sigue lento al jugador y se revienta con un golpe a distancia',
         'canta y da: el Pogo la acelera 6 s si lo termina, y tres golpes se lo cortan', 'seguros: en la Obra maestra los dos ojos del dibujo no arden', 'si_falla: el Hoyo pintado la deja mareada solo cuando sale y no muerde a nadie', 'cuando rodeada: el Remolino sale solo si tiene a dos o más cerca']

def corre_(v, p):
    """Los clips parten con un compás de guardia (así caen a ritmo en el video). En el juego ese pedazo se salta: todo se cuenta desde `parte`."""
    c = lambda t: round(t - p, 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta']))
    for k in ('viaja', 'abierto', 'escondida'):
        if v.get(k): v[k] = tuple(max(0.0, c(t)) for t in v[k])
    if v.get('despues'): v['despues'] = [(c(t), q) for t, q in v['despues']]
    return dict(v, parte=round(p, 2))
def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. La ficha es la de la Hiena Carroñera de hoy, solo para poder probar: no se guarda."""
    A = {k: corre_(v, max(0.0, v['golpes'][0]['t'] - v['aviso'])) for k, v in PUNK['ataques'].items() if v['golpes']}; hoy = next(m for m in json.load(open(os.path.join(RAIZ, 'juego/datos/monstruos.json'), encoding='utf-8'))['monstruos'] if m['id'] == 'hiena_carronera')
    AM._ATAQUES = dict(hiena_punk=[v['clip'] for v in PUNK['ataques'].values() if v['golpes']]); J = AM.arma(dict(PUNK, ataques=A, ficha={k: hoy[k] for k in ('nivel', 'rango', 'velocidad', 'alto', 'radio', 'alcance')})); J['ficha'] = None; J['aparte'] = {}
    p = PUNK['ataques']['pogo']; J['ataques']['pogo'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], dura=p['corta'], total=0, sin_mando=0)          # no le pega a nadie: no pasa por las cuentas del golpe
    return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_hiena_punk.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego')
