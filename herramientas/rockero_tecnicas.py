"""Los 18 ataques del Jabalí Rockero en el formato con que ya pelean el sapo, el lince y el halcón (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr. Escribe juego/datos/ataques_jabali_rockero.json, que el juego no lee. Los números salen de
rockero_tabla.py; acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerlo: reemplaza al «Jabalí bravo» conservando su id (jabali_bravo) y su carta; cambian solo la malla y el kit. Hay que sumar ROCKERO a
MONSTRUOS en ataques_monstruos.py con la ficha de abajo, agregarlo a MODULO en tecnicas_juego.py y resolver lo que dice FALTA.

    python3 herramientas/rockero_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, rockero_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import rockero_clips, rockero_ataques2          # noqa: registra los clips y sus segundos
from rockero_ataques import IMP as I
EMPUJON, SUBE, JALA = .35, 1.6, .22          # segundos que dura un empujón; bloques que eleva; segundos en que lo trae

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), atraido=('atraido', JALA, 9.0), quemado=('quemado', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.0)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados']]
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
LEJOS = dict(entra=.6, estira=2.6, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador

ROCKERO = dict(id='jabali_rockero', nombre='Jabalí Rockero', modelo='rockero/Jabali_rockero.glb', rival='rockero/Recluta_del_rockero.glb', escala=1.4, raiz='Jabali', camina=.50, corre=2.4, corre_desde=1.7, ficha=None, respiro=(.40, .80),
    gestos=dict(Prueba_de_sonido=2, Afina=2.5, Cancion_de_cuna=1.5, La_carta=1.5, Miedo_escenico=1.5, Firma_autografos=2, Se_peina=2.5), sorpresa=('Te_vio', 1.0, 3.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        hachazo=tec('Hachazo', [G('Hachazo', I['Hachazo'][0])], z=1.05, de=0, hasta=2.4, peso=4, corta=2.4, grupo='basico'),
        riff=tec('Riff_de_hachazos', [G('Riff_de_hachazos', t) for t in I['Riff_de_hachazos']], z=1.05, de=0, hasta=2.6, peso=2.4, corta=3.4, entra=1.4),
        acorde=tec('Acorde_de_poder', [F('Acorde_de_poder', I['Acorde_de_poder'][0], 6.0, .7)], z=2.2, de=1.0, hasta=5.5, peso=2.4, corta=2.6, **LEJOS),
        puas=tec('Puas_de_regalo', [F('Puas_de_regalo', I['Puas_de_regalo'][1], 10.0, .25)], z=2.8, de=3.0, hasta=9.0, peso=2.6, corta=2.8, abanico=5, **LEJOS),
        mosh=tec('Mosh', [F('Mosh', I['Mosh'][0], 7.0, 1.0)], z=1.0, de=2.4, hasta=6.5, peso=2.2, corta=3.2, entra=5.5, viaja=(.95, I['Mosh'][0]), si_falla=dict(clip='Aturdido_loop', s=TB.DE['Mosh']['abre'])),
        colmillazo=tec('Colmillazo', [G('Colmillazo', I['Colmillazo'][0])], z=1.0, de=0, hasta=1.8, peso=1.8, corta=3.4),
        acople=tec('Acople', [P('Acople', I['Acople'][0], TB.DE['Acople']['alcance'])], z=1.0, de=0, hasta=3.0, peso=1.6, corta=3.6, entra=.2, cono=75, estira=1.4, piezas=['Fx']),
        bombo=tec('Bombo', [P('Bombo', t, r, salta=1) for t, r in zip(I['Bombo'], (1.0, 1.6, 2.1))], z=1.0, de=0, hasta=2.4, peso=1.8, corta=3.4, entra=.2),
        cuerda=tec('Cuerda_suelta', [F('Cuerda_suelta', I['Cuerda_suelta'][0], 7.0, .6), G('Hachazo', I['Cuerda_suelta'][1], (), si=0)], z=2.4, de=2.4, hasta=6.5, peso=2.2, corta=3.2, trae=1.4, estira=2.8, piezas=['Fx'], entra=.4),
        platillazo=tec('Platillazo', [F('Platillazo', I['Platillazo'][1], 8.0, .5), F('Platillazo', I['Platillazo'][2], 8.0, .5)], z=2.6, de=2.0, hasta=7.5, peso=2.0, corta=3.6, **LEJOS),
        parlante=tec('Parlante_plantado', [P('Parlante_plantado', t) for t in I['Parlante_plantado']], z=1.0, de=0, hasta=4.0, peso=1.4, corta=2.2, entra=.2, planta=dict(s=TB.DE['Parlante_plantado']['zona'], cada=2*TB.TIEMPO, golpes=3)),
        salto=tec('Salto_del_escenario', [G('Salto_del_escenario', I['Salto_del_escenario'][0])], z=2.4, de=2.5, hasta=7.5, peso=2.0, corta=3.4, entra=6.0, viaja=(1.05, I['Salto_del_escenario'][0]), si_falla=dict(clip='Golpe_fuerte', s=TB.DE['Salto_del_escenario']['abre'])),
        molinete=tec('Molinete', [P('Molinete', I['Molinete'][0])], z=1.0, de=0, hasta=2.2, peso=1.6, corta=3.2, entra=.2, cuando='atras'),
        grito=tec('Grito_gutural', [P('Grito_gutural', I['Grito_gutural'][0], TB.DE['Grito_gutural']['alcance'])], z=1.4, de=0, hasta=3.6, peso=1.4, corta=3.4, entra=.2, cono=70, estira=1.4, piezas=['Fx']),
        balada=tec('Balada_triste', [P('Balada_triste', I['Balada_triste'][0], 3.2)], z=1.0, de=0, hasta=6.0, peso=1.6, corta=5.6, entra=.2, canta=dict(desde=I['Balada_triste'][0], hasta=I['Balada_triste'][1], cura=.06, corta_con=3)),
        barro=tec('Barro_en_primera_fila', [G('Barro_en_primera_fila', I['Barro_en_primera_fila'][1])], z=2.2, de=1.6, hasta=5.0, peso=1.8, corta=3.0, **LEJOS),
        derrape=tec('Derrape_de_rodillas', [F('Derrape_de_rodillas', I['Derrape_de_rodillas'][0], 7.0, 1.0)], z=3.0, de=2.0, hasta=7.0, peso=2.0, corta=4.0, entra=6.0, viaja=(1.3, 2.45), deja=dict(s=TB.DE['Derrape_de_rodillas']['zona'], r=1.0, cada=.5, veneno=.1, freno=0, forma='franja', largo=6.0, color='fuego')),
        solo=tec('Solo_final', [P('Solo_final', I['Solo_final'][0])], z=1.0, de=0, hasta=4.5, peso=6, corta=8.0, entra=.2, abierto=(6.0, 9.2)),
    ))
FALTA = ['parte: que el clip empiece en ese segundo y no en cero (lo de antes es un compás de guardia, para que en el video caiga a ritmo)', 'cono: el Acople y el Grito gutural pegan solo hacia un lado (75 y 70 grados). Hoy el juego tiene círculo y franja; sin esto pegarían en redondo y ponerse a su espalda no serviría',
         'abanico: las Púas de regalo son cinco franjas angostas que se abren, con un hueco entre cada una', 'si_falla: el Mosh y el Salto del escenario lo dejan tirado solo cuando no le pega a nadie',
         'planta: el Parlante plantado se queda en el piso 4 s empujando cada dos tiempos mientras él pelea aparte, y se rompe con tres golpes', 'canta: la Balada triste le devuelve 6 % de su vida si la termina, y tres golpes se la cortan',
         'deja de fuego en franja: la nube que queda hoy es siempre verde, redonda y de veneno', 'pulso: que cada ataque parta en el tiempo de la canción (0,4 s) y que las baquetas de Fusa suenen aunque no se vea la marca']

def corre_(v, p):
    """Los clips parten con un compás de guardia (así caen a ritmo en el video). En el juego ese pedazo se salta: todo se cuenta desde `parte`."""
    c = lambda t: round(t - p, 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta']))
    if v.get('viaja'): v['viaja'] = tuple(max(0.0, c(t)) for t in v['viaja'])
    if v.get('abierto'): v['abierto'] = tuple(c(t) for t in v['abierto'])
    if v.get('canta'): v['canta'] = dict(v['canta'], desde=c(v['canta']['desde']), hasta=c(v['canta']['hasta']))
    return dict(v, parte=round(p, 2))
def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. La ficha es la del Jabalí bravo de hoy, solo para poder probar: no se guarda."""
    A = {k: corre_(v, max(0.0, v['golpes'][0]['t'] - v['aviso'])) for k, v in ROCKERO['ataques'].items()}
    AM._ATAQUES = dict(jabali_rockero=[v['clip'] for v in A.values()]); J = AM.arma(dict(ROCKERO, ataques=A, ficha=dict(nivel=18, rango='minijefe', velocidad=2.6, alto=1.7, radio=.6, alcance=2.28))); J['ficha'] = None; J['aparte'] = {}; return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_jabali_rockero.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(TB.revisa() or 'cumple las reglas del juego')
