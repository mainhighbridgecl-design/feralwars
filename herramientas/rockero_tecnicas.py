"""Los 18 ataques del Jabalí Rockero en el formato con que pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

Escribe juego/datos/ataques_jabali_rockero.json, que lee juego3d/combate/jabali_rockero.gd: ahí está el código de lo que solo hace él. Los números
salen de rockero_tabla.py; acá va lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

    python3 herramientas/rockero_juego.py tabla          la corre con los modelos de la versión para jugar

Reemplaza al Jabalí bravo sin cambiarle el id (jabali_bravo): conserva sus lugares del mapa, lo que suelta y su carta.

Lo que entiende solo jabali_rockero.gd:
  cono      grados del golpe «propio»: 75 = solo hacia donde apunta (Acople, Grito gutural)     recorre   la franja es lo que alcanza a correr, no más (Mosh, Derrape)
  vuela     las púas: cuándo salen, cuánto demoran en llegar a `largo` y en qué ángulos van      si_falla  si no le pegó a nadie: cuánto queda mareado, o tirado en el piso
  planta    el parlante: cuánto se queda, cada cuánto empuja y con cuántos golpes se rompe        canta     la balada: hasta dónde canta, cuánto se cura y con cuántos golpes se corta
  deja      el camino de fuego                                                                    camino    bloques parejos que necesita por delante
  sigue     lo que hace apenas termina, si pegó (la Cuerda suelta trae al jugador y viene el Hachazo)
  cuando    «rodeado»: solo con dos o más cerca, o si le pegan por la espalda
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, rockero_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import rockero_clips, rockero_ataques2          # noqa: registra los clips y sus segundos
from rockero_ataques import IMP as I, EJ as E
QUIEN = 'jabali_rockero'; EMPUJON, SUBE, JALA = .35, 1.6, .22          # segundos que dura un empujón; bloques que eleva; segundos en que lo trae

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), atraido=('atraido', JALA, 9.0), quemado=('quemado', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.4)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados']]
def tec(clip, golpes, **k):
    """aviso: el de la tabla y, si es algo que vuela, lo que demora en llegar (así la cuenta de Fusa se oye entera)."""
    a = TB.DE[clip]; k.setdefault('aviso', round(a['aviso'] + golpes[0]['t'] - I[clip][0], 2)); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
LEJOS = dict(entra=.4, estira=2.4, piezas=['Fx'])          # lo que sale volando se alarga hasta donde está el jugador
# los que se mueven: el modelo del juego los hace en su lugar y al monstruo lo corre el juego. clip -> (parte, llega, cuánto de lo que resbala después se queda en el clip)
VIAJA = dict(Mosh=(1.12, I['Mosh'][0], 1.0), Salto_del_escenario=(1.0, I['Salto_del_escenario'][0], 1.0), Derrape_de_rodillas=(1.0, I['Derrape_de_rodillas'][0], .45)); va = lambda c: VIAJA[c][:2]
T = lambda c: TB.DE[c]

ROCKERO = dict(id=QUIEN, nombre='Jabalí Rockero', modelo='rockero/Jabali_rockero.glb', rival='rockero/Recluta_del_rockero.glb', escala=E, raiz='Jabali', camina=1.09, corre=3.94, corre_desde=1.9, ficha=dict(nivel=18, rango='minijefe', velocidad=2.6, alto=2.4, radio=.6, alcance=1.9), respiro=(.40, .80),
    gestos=dict(Prueba_de_sonido=2, Afina=2.5, Cancion_de_cuna=1.5, La_carta=1.5, Miedo_escenico=1.5, Firma_autografos=2, Se_peina=2.5, Headbang=2.5), sorpresa=('Te_vio', 1.0, 3.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        hachazo=tec('Hachazo', [G('Hachazo', I['Hachazo'][0])], z=1.5, de=0, hasta=2.9, peso=4, corta=2.4, grupo='basico'),
        riff=tec('Riff_de_hachazos', [G('Riff_de_hachazos', t) for t in I['Riff_de_hachazos']], z=1.5, de=0, hasta=2.9, peso=2.2, corta=3.2),
        acorde=tec('Acorde_de_poder', [F('Acorde_de_poder', I['Acorde_de_poder'][0], 6.0, .8)], z=2.4, de=1.0, hasta=5.8, peso=2.4, corta=2.8, entra=.3),
        puas=tec('Puas_de_regalo', [F('Puas_de_regalo', I['Puas_de_regalo'][1], 10.0, .30)], z=3.2, de=3.0, hasta=9.5, peso=2.6, corta=2.9, entra=0, vuela=dict(t=I['Puas_de_regalo'][0], dura=.60, largo=10.0, angulos=[-30, -15, 0, 15, 30])),
        mosh=tec('Mosh', [F('Mosh', I['Mosh'][0], 7.0, 1.0)], z=1.08, de=2.4, hasta=7.0, peso=2.2, corta=3.3, entra=6.0, viaja=va('Mosh'), recorre=1.0, si_falla=dict(t=1.98, s=T('Mosh')['abre'])),
        colmillazo=tec('Colmillazo', [G('Colmillazo', I['Colmillazo'][0])], z=1.3, de=0, hasta=2.4, peso=1.8, corta=3.4),
        acople=tec('Acople', [P('Acople', I['Acople'][0], T('Acople')['alcance'])], z=1.2, de=0, hasta=3.0, peso=1.6, corta=3.7, entra=.2, cono=75),
        bombo=tec('Bombo', [P('Bombo', t, r, salta=1) for t, r in zip(I['Bombo'], (1.8, 2.4, 3.0))], z=1.0, de=0, hasta=2.8, peso=1.8, corta=3.4, entra=.2),
        cuerda=tec('Cuerda_suelta', [F('Cuerda_suelta', I['Cuerda_suelta'][0], 7.0, .6)], z=2.8, de=2.6, hasta=6.8, peso=2.2, corta=2.6, trae=1.7, entra=.3, estira=2.0, piezas=['Fx'], sigue='hachazo'),
        platillazo=tec('Platillazo', [F('Platillazo', I['Platillazo'][1], 8.0, .5), F('Platillazo', I['Platillazo'][2], 8.0, .5, reapunta=1)], z=2.8, de=2.0, hasta=7.8, peso=2.0, corta=3.6, entra=.3, estira=2.2, piezas=['FxPlato']),
        parlante=tec('Parlante_plantado', [G('Parlante_plantado', I['Parlante_plantado'][0])], z=.84, de=0, hasta=2.7, peso=1.4, corta=2.3, entra=.2, planta=dict(s=T('Parlante_plantado')['zona'], cada=2*TB.TIEMPO, pulsos=round(T('Parlante_plantado')['zona']/(2*TB.TIEMPO)), vida=3)),
        salto=tec('Salto_del_escenario', [G('Salto_del_escenario', I['Salto_del_escenario'][0])], z=-.20, de=2.5, hasta=8.0, peso=2.0, corta=3.4, entra=8.0, viaja=va('Salto_del_escenario'), si_falla=dict(t=1.95, s=T('Salto_del_escenario')['abre'], tirado=.30)),
        molinete=tec('Molinete', [P('Molinete', I['Molinete'][0])], z=1.0, de=0, hasta=2.2, peso=5, corta=3.3, entra=.2, cuando='rodeado'),
        grito=tec('Grito_gutural', [P('Grito_gutural', I['Grito_gutural'][0], T('Grito_gutural')['alcance'])], z=1.4, de=0, hasta=3.8, peso=1.4, corta=3.4, entra=.2, cono=70),
        balada=tec('Balada_triste', [P('Balada_triste', I['Balada_triste'][0], T('Balada_triste')['radio'])], z=1.0, de=0, hasta=6.0, peso=1.6, corta=5.9, entra=0, canta=dict(desde=I['Balada_triste'][0], hasta=I['Balada_triste'][1], cura=.06, corta_con=3, r=T('Balada_triste')['radio'], cada=2*TB.TIEMPO)),
        barro=tec('Barro_en_primera_fila', [G('Barro_en_primera_fila', I['Barro_en_primera_fila'][1])], z=2.05, de=1.6, hasta=5.0, peso=1.8, corta=3.2, **LEJOS),
        derrape=tec('Derrape_de_rodillas', [F('Derrape_de_rodillas', I['Derrape_de_rodillas'][0], 7.0, 1.0)], z=.71, de=2.4, hasta=6.0, peso=2.0, corta=3.9, entra=6.0, viaja=va('Derrape_de_rodillas'), recorre=1.6, camino=2.4, abierto=(2.9, 2.9 + T('Derrape_de_rodillas')['abre']), deja=dict(s=T('Derrape_de_rodillas')['zona'], ancho=.8, cada=.5, quema=T('Derrape_de_rodillas')['extra'], largo=7.6)),
        solo=tec('Solo_final', [P('Solo_final', I['Solo_final'][0], 4.0)], z=1.0, de=0, hasta=4.5, peso=6, corta=6.0 + T('Solo_final')['abre'], entra=.2, abierto=(6.0, 6.0 + T('Solo_final')['abre'])),
    ))

def partes():
    """clip -> segundo en que empieza su aviso. Antes hay un compás de guardia (así caen a ritmo en el video): rockero_juego.py lo recorta."""
    return {a['clip']: round(max(0.0, a['golpes'][0]['t'] - a['aviso']), 2) for a in ROCKERO['ataques'].values()}
def corre_(v, p):
    """Todos los segundos de un ataque, contados desde `p`."""
    c = lambda t: round(max(0.0, t - p), 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta']))
    for k in ('viaja', 'abierto'):
        if v.get(k): v[k] = tuple(c(t) for t in v[k])
    for k in ('si_falla', 'vuela'):
        if v.get(k): v[k] = dict(v[k], t=c(v[k]['t']))
    if v.get('canta'): v['canta'] = dict(v['canta'], desde=c(v['canta']['desde']), hasta=c(v['canta']['hasta']))
    return v
def arma(modelo, rival):
    """Pasa por las mismas cuentas y pruebas que los demás."""
    D = partes(); A = {k: corre_(v, D[v['clip']]) for k, v in ROCKERO['ataques'].items()}
    AM._ATAQUES = {QUIEN: [v['clip'] for v in A.values()]}; J = AM.arma(dict(ROCKERO, modelo=modelo, rival=rival, ataques=A))
    f = J['ataques']['puas']['fijas'][0]; h = J['ataques']['puas']['golpes'][0]['t']; f.update(t=.30, s=round(h - .30, 3), va=[.30, h])         # de cerca la púa llega mucho antes que a los 10 bloques: marca antes
    from scipy.spatial.transform import Rotation; W = AM.Glb(modelo).mundo('Parlante_plantado', 'Ampli', J['ataques']['parlante']['golpes'][0]['t'] + .10); q = Rotation.from_matrix(W[:3, :3]/np.linalg.norm(W[:3, :3], axis=0)).as_quat()
    J['ataques']['parlante']['planta']['queda'] = [round(float(x), 3) for x in (*W[:3, 3], *q)]; return J          # dónde y cómo lo deja en el clip: ahí mismo aparece el que late solo
def escribe(modelo, rival):
    J = arma(modelo, rival); json.dump({QUIEN: J}, open(os.path.join(RAIZ, f'juego/datos/ataques_{QUIEN}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for a in J['ataques'].values(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0):<5} velocidad {a['ritmos'][0][1]}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
