"""Los 18 ataques de la Salamandra Malabarista en el formato con que ya pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

NO ESTÁ CONECTADO AL JUEGO: espera el sí de wAr. Escribe juego/datos/ataques_salamandra_malabarista.json, que el juego no lee. Los números salen de
malabarista_tabla.py; acá va solo lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

Para ponerla: reemplaza a la «Salamandra de lava» de cuadritos conservando su id (salamandra_lava), sus campamentos y su carta; cambian la malla y el kit.
La Salamandra ígnea (Nv 62) y el Lagarto de arena (Nv 46) usan esa malla vieja con otro color: hay que dejársela con otro nombre para que no cambien.

    python3 herramientas/malabarista_tecnicas.py
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, malabarista_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
import malabarista_ataques2          # noqa: registra los clips y sus segundos
from malabarista_ataques import IMP as I
EMPUJON, SUBE = .35, 1.8          # segundos que dura un empujón; bloques que eleva

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor). Lo que la cura a ella va aparte."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), quemado=('quemado', q['dura'], a['extra'])).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados'] if q['estado'] != 'curada']
def tec(clip, golpes, **k): a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
def solo_el_ultimo(clip, f=G, **k): n = len(I[clip]); return [f(clip, t, **k, **({} if i == n - 1 else dict(estados=()))) for i, t in enumerate(I[clip])]
def lejos(*piezas, estira=2.2): return dict(entra=.6, estira=estira, piezas=[*piezas, 'Fx'])          # lo que sale volando se alarga hasta donde está el jugador
_t = lambda c, i=0: I[c][i]
ZEBRA = (1.25, 2.55, .95)          # el paso de cebra del Gran final: x, z y radio, medidos desde ella

MALABARISTA = dict(id='salamandra_lava', nombre='Salamandra Malabarista', modelo='malabarista/Salamandra_malabarista.glb', rival='malabarista/Recluta_de_la_malabarista.glb', escala=1.0, raiz='Salamandra', camina=1.18, corre=2.95, corre_desde=2.0,
    ficha=dict(nivel=20, rango='normal', velocidad=2.6, alto=1.95, radio=.5, alcance=1.8), respiro=(.45, .95),
    gestos=dict(Saludo=2, Torre_de_bolas=2, Se_le_cae=2, Pasa_el_sombrero=1.5, Se_pinta=1.5, Hipo_de_fuego=1.5, Publico_de_piedras=1.5, Baila=1.5, Foquito_se_apaga=1, Aburrida=1), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0),
    aparte={'Rabieta': 'Gesto. Cuando le esquivas tres seguidos.', 'Llueve': 'Gesto. Solo si está lloviendo.'}, pulso=TB.TIEMPO,
    ataques=dict(
        bola=tec('Bola_caliente', [G('Bola_caliente', _t('Bola_caliente'))], z=4.0, de=0, hasta=8.0, peso=4, corta=2.7, grupo='basico', **lejos('Bola', 'Fuego')),
        clavazo=tec('Clavazo', [G('Clavazo', t) for t in I['Clavazo']], z=1.40, de=0, hasta=2.2, peso=4, corta=2.7, grupo='basico'),
        cinco=tec('Cinco_al_hilo', solo_el_ultimo('Cinco_al_hilo'), z=4.3, de=1.5, hasta=8.0, peso=2.4, corta=3.6, persigue=.67, **lejos('Bola', 'Fuego')),
        lluvia=tec('Lluvia_de_bolas', [G('Lluvia_de_bolas', t, corrido=c) for t, c in zip(I['Lluvia_de_bolas'], ((0, 0), (-1.15, -.55), (1.10, .15), (-.55, 1.0), (.35, -1.15)))], z=3.3, de=1.5, hasta=8.0, peso=2.2, corta=4.6, deja=dict(s=TB.DE['Lluvia_de_bolas']['zona'], r=TB.DE['Lluvia_de_bolas']['radio'], cada=.5, quema=.1, freno=0, color='fuego'), **lejos('Bola', 'Fuego')),
        clavas=tec('Clavas_que_vuelven', [F('Clavas_que_vuelven', _t('Clavas_que_vuelven'), 7.0, .8, estados=()), F('Clavas_que_vuelven', _t('Clavas_que_vuelven', 1), 7.0, .8)], z=3.0, de=1.5, hasta=7.0, peso=2.2, corta=3.3, **lejos('Clava')),
        luz_roja=tec('Luz_roja', [], z=4.2, de=1.5, hasta=6.0, peso=1.8, corta=4.6, entra=.2, quieto=dict(desde=_t('Luz_roja'), hasta=4.0, r=6.0, mult=TB.DE['Luz_roja']['danio'], estados=[dict(zip(('tipo', 's', 'valor'), est('Luz_roja')[0]))])),
        malabar=tec('Malabar_con_publico', [G('Malabar_con_publico', _t('Malabar_con_publico', 3), estados=())], z=1.62, de=0, hasta=2.2, peso=2.0, corta=5.2, despues=[(1.36, 1.48), (4.1, 1.0)], agarre=dict(t=_t('Malabar_con_publico'), hasta=_t('Malabar_con_publico', 3), estado='elevado', r=.9)),
        salto=tec('Salto_por_el_aro', [G('Salto_por_el_aro', _t('Salto_por_el_aro'))], z=2.55, de=1.5, hasta=7.0, peso=2.0, corta=4.2, entra=4.5, viaja=(1.10, 1.76)),
        aro=tec('Aro_apretado', [G('Aro_apretado', _t('Aro_apretado'))], z=3.3, de=1.5, hasta=7.0, peso=1.8, corta=2.9, **lejos('Aro')),
        ula=tec('Ula_ula', solo_el_ultimo('Ula_ula', P), z=1.95, de=0, hasta=2.6, peso=5, corta=4.2, entra=.2, cuando='rodeada'),
        trago=tec('Trago_de_fuego', [F('Trago_de_fuego', _t('Trago_de_fuego'), 3.8, 1.2)], z=2.45, de=0, hasta=3.4, peso=2.0, corta=4.2, entra=.3),
        pelotazo=tec('Pelotazo', [F('Pelotazo', _t('Pelotazo'), 7.0, 1.0)], z=3.4, de=1.5, hasta=7.0, peso=2.0, corta=3.2 + TB.DE['Pelotazo']['abre'], entra=4.0, viaja=(1.12, 1.9), abierto=(3.2, 3.2 + TB.DE['Pelotazo']['abre'])),
        rebote=tec('Rebote', [G('Rebote', t, adelante=z, **({} if i == 2 else dict(estados=()))) for i, (t, z) in enumerate(zip(I['Rebote'], (1.0, 2.0, 2.95)))], z=2.95, de=1.2, hasta=6.0, peso=2.0, corta=4.4, entra=3.0, viaja=(1.24, 3.0)),
        foquitazo=tec('Foquitazo', [], z=2.6, de=0, hasta=6.0, peso=1.6, corta=3.0, entra=.2, destello=dict(t=_t('Foquitazo'), r=6.0, mult=TB.DE['Foquitazo']['danio'], estados=[dict(zip(('tipo', 's', 'valor'), est('Foquitazo')[0]))], giro=70)),
        sombrero=tec('Sombrero_prestado', [G('Sombrero_prestado', _t('Sombrero_prestado'))], z=3.1, de=1.5, hasta=6.0, peso=1.6, corta=2.9, **lejos('Bombin')),
        semaforazo=tec('Semaforazo', [F('Semaforazo', _t('Semaforazo'), 3.4, .8)], z=1.98, de=.6, hasta=3.2, peso=2.0, corta=2.9 + TB.DE['Semaforazo']['abre'], entra=.6, abierto=(2.9, 2.9 + TB.DE['Semaforazo']['abre'])),
        aplausos=tec('Aplausos', [], z=2.7, de=0, hasta=8.0, peso=1.4, corta=3.5, entra=0, canta=dict(desde=_t('Aplausos') - TB.DE['Aplausos']['aviso'], hasta=3.0, corta_con=3, da=dict(estado='se_cura', valor=TB.DE['Aplausos']['estados'][0]['valor']))),
        gran_final=tec('Gran_final', [P('Gran_final', _t('Gran_final'), seguros=[ZEBRA])], z=1.2, de=0, hasta=6.0, peso=6, corta=7.6 + TB.DE['Gran_final']['abre'], entra=.2, abierto=(7.6, 7.6 + TB.DE['Gran_final']['abre'])),
    ))
FALTA = ['parte: que el clip empiece en ese segundo y no en cero (lo de antes es para que en el video caiga a ritmo)', 'semáforo: se pone amarillo cuando empieza el aviso y rojo en el golpe; ya va dentro del clip, y es la señal que hay que mirar',
         'persigue: en Cinco al hilo cada bola se apunta 0,67 s antes de caer, aunque la anterior siga en el aire. Hoy el juego apunta una por vez', 'corrido: en Lluvia de bolas cada una cae a un lado de donde apuntó; con las cinco marcas a la vista desde el principio',
         'quieto: en ¡Luz roja! se quema solo el que camina, salta o ataca mientras está en rojo (se mira cuánto se movió desde que se puso roja). La música del juego también se calla', 'destello: en Foquitazo se ciega solo el que lo está mirando (70 grados)',
         'adelante: los tres botes del Rebote van en fila hacia el jugador y las tres marcas se ven desde el principio', 'seguros: en el Gran final no pega adentro del paso de cebra, que aparece pintado en el piso con el aviso', 'canta: los Aplausos se cortan con tres golpes, y si nadie se los corta se cura 12 %',
         'deja: el fuego que queda en el piso; hoy hay una nube verde, cambia el dibujo', 'pelota: camina arriba de ella y rueda según lo que avanza. En una bajada fuerte se baja y la lleva al lado', 'lluvia: si el clima del juego llueve, hace «Llueve»']

def corre_(v, p):
    """En el juego el pedazo de guardia del principio se salta: todo se cuenta desde `parte`."""
    c = lambda t: round(max(0.0, t - p), 3); v = dict(v, golpes=[dict(q, t=c(q['t'])) for q in v['golpes']], corta=c(v['corta'])); v['despues'] = [(c(t), q) for t, q in v['despues']]
    for k in ('viaja', 'abierto'):
        if v.get(k): v[k] = tuple(c(t) for t in v[k])
    if v['agarre']: v['agarre'] = dict(v['agarre'], t=c(v['agarre']['t']), hasta=c(v['agarre']['hasta']))
    for k in ('quieto', 'canta'):
        if v.get(k): v[k] = dict(v[k], desde=c(v[k]['desde']), hasta=c(v[k]['hasta']))
    if v.get('destello'): v['destello'] = dict(v['destello'], t=c(v['destello']['t']))
    return dict(v, parte=round(p, 2))
def primero(v): return min([q['t'] for q in v['golpes']] + ([v['agarre']['t']] if v['agarre'] else []) + ([v['quieto']['desde']] if v.get('quieto') else []) + ([v['destello']['t']] if v.get('destello') else []) + ([v['canta']['desde'] + v['aviso']] if v.get('canta') else []))
def arma():
    """Pasa por las mismas cuentas y pruebas que los demás. Los que no pegan de la forma normal (¡Luz roja!, Foquitazo, Aplausos) van aparte: no pasan por las cuentas del golpe."""
    M = MALABARISTA; P_ = {k: max(0.0, primero(v) - v['aviso']) for k, v in M['ataques'].items()}; parte = {v['clip']: P_[k] for k, v in M['ataques'].items()}; G_ = AM.Glb
    class Corrido(G_):          # el agarre se mide en el clip completo, que empieza antes
        def mundo(s, clip, pieza, t): return super().mundo(clip, pieza, t + parte.get(clip, 0.0))
    AM.Glb = Corrido; A = {k: corre_(v, P_[k]) for k, v in M['ataques'].items() if v['golpes']}; AM._ATAQUES = dict(salamandra_lava=[v['clip'] for v in A.values()]); J = AM.arma(dict(M, ataques=A)); AM.Glb = G_
    for k, v in M['ataques'].items():
        if not v['golpes']: q = corre_(v, P_[k]); e = v.get('quieto') or v.get('destello') or {}; J['ataques'][k] = dict({x: y for x, y in q.items() if y not in (None, [], '') and x not in ('viaja', 'despues', 'agarre')}, golpes=[], dura=q['corta'], total=e.get('mult', 0), sin_mando=0)
    J['ataques'] = {k: J['ataques'][k] for k in M['ataques']}; return J

if __name__ == '__main__':
    J = arma(); f = os.path.join(RAIZ, 'juego/datos/ataques_salamandra_malabarista.json')
    json.dump(dict(aviso='Propuesta: los números los decide wAr. El juego no lee este archivo.', falta=FALTA, tabla=TB.ATAQUES, tecnicas=J), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
