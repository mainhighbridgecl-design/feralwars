"""Los 18 ataques de la Hiena Carroñera en el formato con que pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

Escribe juego/datos/ataques_hiena_carronera.json, que lee juego3d/combate/hiena_carronera.gd: ahí está el código de lo que solo hace ella. Los números
salen de carronera_tabla.py; acá va lo que falta para jugarlo: en qué segundo del clip pega, qué forma tiene y a qué distancia lo elige. Corre las mismas
pruebas que los demás: que se alcance a salir, tope de daño y nunca más de 2 s sin mando.

    python3 herramientas/carronera_juego.py [tabla]          la corre con los modelos de la versión para jugar

Lo que entiende solo hiena_carronera.gd (bloques y segundos del clip):
  pasa      el golpe es un frente que avanza, [[segundo, a cuántos bloques va], ...]: pega cuando pasa por donde está el jugador (la onda del tambor, las
            sombras, la cuchilla que vuela, ella corriendo). Con `centro`, la onda no parte de ella sino de más adelante
  sigue     el golpe queda abierto esos segundos: pega la primera vez que lo pilla adentro (el fuego de Tizón, el cuerno)
  mas       el círculo cae esos bloques más adelante que el primero (la Marcha avanza con cada tajo)      cono      grados del golpe «propio»: solo adelante
  carriles  la franja son varias, a esos bloques de costado: en el hueco no pega                          seguros   círculos [x, z, radio] donde no pega: sus soldados
  camino    bloques parejos que necesita por delante para usarlo                                         cuando    «sin_estandarte»: solo si no tiene uno plantado
  si_pega   si ya le pegó, termina en ese segundo; si no, sigue de largo (la cuchilla queda clavada y ella abierta)
  si_falla  si no le pegó a nadie, desde qué segundo y cuánto queda mareada                              cura      % de su vida que recupera si le pega
  planta    el estandarte: cuándo lo clava, cuántos golpes aguanta, cuánto dura y cuánto más fuerte pega ella      otra_vez   vuelve a marcar el piso para el segundo golpe
  color     lo que te va a pasar: el de los aros del tambor                       balde     le queda puesto en la cabeza al que le pegó
  pasado    desde qué medida del modelo se estira lo que sale volando (antes de eso lo tiene ella en la mano)
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import ataques_monstruos as AM, carronera_tabla as TB
from ataques_monstruos import g, ataque, RAIZ
from carronera_ataques2 import R_ONDA          # (y de paso registra los clips y sus segundos)
from carronera_ataques import IMP as I
from marcial import k1
EMPUJON, SUBE = .35, 1.8          # segundos que dura un empujón; bloques que eleva
E = 1.25                          # su escala
SUYOS = ('se_cura', 'enfurecida')          # lo que se pone ella misma va aparte

def est(clip):
    """Los estados de la tabla, como los pide el juego: (cuál, segundos, valor)."""
    a = TB.DE[clip]; return [dict(empujado=('empujado', EMPUJON, q['valor']), elevado=('elevado', q['dura'], SUBE), quemado=('quemado', q['dura'], a['extra']), veneno=('veneno', q['dura'], a['extra']), aterrorizado=('aterrorizado', q['dura'], 2.4)).get(q['estado'], (q['estado'], q['dura'], q['valor'])) for q in a['estados'] if q['estado'] not in SUYOS]
def tec(clip, golpes, **k):
    a = TB.DE[clip]; k.setdefault('aviso', a['aviso']); k.setdefault('color', a['estados'][0]['estado'] if a['estados'] else 'danio')
    return ataque(clip, a['nombre'], golpes, espera=a['espera'], vida=a['vida'], esquiva=a['esquiva'][0].upper() + a['esquiva'][1:] + '.', **k)
def G(clip, t, estados=None, mult=None, **k): a = TB.DE[clip]; k.setdefault('r', a['radio']); return g(t, a['danio'] if mult is None else mult, *(est(clip) if estados is None else estados), **k)
def F(clip, t, largo, ancho, **k): return G(clip, t, forma='franja', largo=largo, ancho=ancho, **k)
def P(clip, t, r=None, **k): return G(clip, t, forma='propio', r=r or TB.DE[clip]['radio'], **k)
def frente(z, t0, t1, n=7, tope=99.0):
    """Muestra por dónde va un frente: z(t) en medidas del modelo -> [[segundo, bloques], ...]."""
    S = [[round(t, 3), round(min(tope, z(t)*E), 2)] for t in (t0 + (t1 - t0)*i/(n - 1) for i in range(n))]
    while len(S) > 2 and S[-2][1] >= tope: S.pop()          # llegó al borde: hasta ahí pega
    return S
_t = lambda c, i=0: I[c][i]

# por dónde van las cosas en los clips de la versión para jugar (carronera_ataques.py y carronera_ataques2.py)
ONDA = lambda h: frente(lambda t: .1 + (R_ONDA - .1)*(1 - (1 - min(1.0, (t - h)/.85))**2.4), h, h + .85, 18, 4.6)
VUELA = frente(lambda t: 1.05 + 4.55*(t - 1.84)/.50, 1.84, 2.34, 3)
BUSCA = frente(lambda t: .80 + k1(t, (3.25, .10), (4.0, 2.70, 'a'), (4.42, 4.88, 'd')), 3.25, 4.42, 9)
TRONCO = [[1.44, .5]] + frente(lambda t: 2.38 + k1(t, (0, 0), (1.46, 0), (2.0, 4.9 - .15 - 1.22 - 1.16, 'a'), (2.30, 7.3 - .95 - 1.22 - 1.10, 'l')), 1.46, 2.30, 9)
SOMBRAS = frente(lambda t: -1.9 + 9.8*(t - 1.50), 1.694, 2.265, 3)
SOLDADOS = [[.25*E, (3.6 + 2.15)*E, 1.05], [2.0*E, (3.6 - .75)*E, 1.05], [-1.75*E, (3.6 - .80)*E, 1.05]]          # Balde, Colador y Escoba en «La horda entera»

CARRONERA = dict(id='hiena_carronera', nombre='Hiena Carroñera', modelo='carronera/Hiena_carronera.glb', rival='carronera/Recluta_de_la_carronera.glb', escala=E, raiz='Hiena', camina=1.29, corre=3.75, corre_desde=1.9,
    ficha=dict(nivel=19, rango='minijefe', velocidad=3.0, alto=2.45, radio=.7, alcance=2.1), respiro=(.55, 1.0),
    gestos=dict(Pasa_lista=2, Sopa=2, Nadie_se_queda_atras=1.5, Fuego_de_Tizon=2, Afila=2, Baila=1.5), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={}, pulso=TB.TIEMPO,
    ataques=dict(
        tajo=tec('Tajo', [G('Tajo', _t('Tajo'))], z=1.75, de=0, hasta=2.8, peso=4, corta=3.45, grupo='basico', si_pega=2.55, abierto=(2.3, 3.45)),
        marcha=tec('Tres_tajos', [G('Tres_tajos', t, mas=round(.25*i*E, 2), **({} if i == 2 else dict(estados=()))) for i, t in enumerate(I['Tres_tajos'])], z=1.85, de=0, hasta=3.4, peso=2.2, corta=3.7, entra=1.6),
        reves=tec('Reves', [P('Reves', _t('Reves'), 2.6)], z=1.75, de=0, hasta=2.5, peso=2.0, corta=2.65, entra=.3, cono=180),
        cabezazo=tec('Cabezazo', [G('Cabezazo', _t('Cabezazo'))], z=1.4, de=0, hasta=2.0, peso=1.8, corta=3.3),
        desentierro=tec('Desentierro', [G('Desentierro', _t('Desentierro'))], z=1.65, de=.6, hasta=2.6, peso=1.8, corta=3.3),
        aplaston=tec('Aplaston', [G('Aplaston', _t('Aplaston'))], z=2.95, de=2.0, hasta=6.5, peso=2.0, corta=5.3, entra=5.0, viaja=(1.45, 2.0), abierto=(2.2, 4.7), despues=[(3.4, 2.2)]),
        bocado=tec('Bocado', [G('Bocado', _t('Bocado'))], z=1.4, de=0, hasta=2.0, peso=1.6, corta=3.6, cura=4),
        herrumbre=tec('Cuchilla', [F('Cuchilla', 1.84, 7.0, .8, pasa=VUELA), F('Cuchilla', 3.25, 6.9, .8, pasa=BUSCA)], z=2.9, de=2.6, hasta=6.8, peso=2.0, corta=4.75, entra=.2, camino=6.5, otra_vez=dict(t=2.55, hasta=4.42, golpe=1)),
        red=tec('Red', [G('Red', _t('Red'))], z=2.9, de=2.0, hasta=6.0, peso=1.6, corta=3.0, entra=.4, estira=1.9, piezas=['RedBola', 'RedAbierta', 'Fx'], pasado=.80),
        tambor=tec('Tambor', [P('Tambor', t, 4.6, salta=1, centro=round(.84*E, 2), pasa=ONDA(t)) for t in I['Tambor']], z=1.0, de=0, hasta=4.4, peso=1.6, corta=4.95, entra=.1),
        cuerno=tec('Cuerno', [P('Cuerno', _t('Cuerno'), 5.0, sigue=1.2)], z=1.9, de=0, hasta=4.0, peso=1.4, corta=3.7, entra=.2, cono=64),
        estandarte=tec('Estandarte', [], z=1.0, de=0, hasta=8.0, peso=1.6, corta=3.25, entra=0, cuando='sin_estandarte', planta=dict(t=_t('Estandarte'), golpes=3, s=8.0, mas=25)),
        aliento=tec('Aliento', [P('Aliento', _t('Aliento'), 4.6, sigue=1.2)], z=2.4, de=.8, hasta=4.4, peso=1.8, corta=3.9, entra=.2, cono=70),
        estofado=tec('Estofado', [G('Estofado', _t('Estofado'))], z=2.9, de=1.6, hasta=6.0, peso=1.8, corta=2.75, entra=.6, estira=1.7, piezas=['Fx'], pasado=1.2, deja=dict(s=TB.DE['Estofado']['zona'], r=TB.DE['Estofado']['radio'], cada=.5, veneno=TB.DE['Estofado']['extra'], freno=0, color='caldo')),
        soldado=tec('Soldado', [G('Soldado', _t('Soldado'))], z=4.3, de=2.8, hasta=8.0, peso=1.8, corta=3.4, entra=1.6, estira=1.5, piezas=['Balde', 'Cubo', 'Fx'], pasado=1.6, balde=3),
        ariete=tec('Ariete', [F('Ariete', 1.44, 8.0, 1.2, pasa=TRONCO)], z=4.4, de=3.0, hasta=7.5, peso=1.8, corta=3.3, entra=.2, camino=8.0, si_falla=dict(t=2.95, s=TB.DE['Ariete']['abre'])),
        mil_voces=tec('Mil_voces', [F('Mil_voces', 1.72, 7.0, .62, pasa=SOMBRAS, carriles=[round(x*E, 2) for x in (-1.7, 0, 1.7, 3.4)])], z=3.0, de=1.0, hasta=6.5, peso=1.4, corta=2.9, entra=.2),
        horda=tec('Horda', [G('Horda', _t('Horda'), seguros=SOLDADOS)], z=3.6, de=0, hasta=5.5, peso=6, corta=8.4, entra=1.0, aviso=4.8, parte=0.0, abierto=(6.15, 8.4), despues=[(6.6, .75)]),
    ))
def partes():
    """clip -> segundo en que empieza su aviso. Antes hay un compás de guardia (así caen a ritmo en el video): carronera_juego.py lo recorta."""
    return {a['clip']: a['parte'] if 'parte' in a else round(max(0.0, a['golpes'][0]['t'] - a['aviso']), 2) for a in CARRONERA['ataques'].values() if a['golpes']}
def corre_(v, p):
    """Todos los segundos de un ataque, contados desde `p`."""
    c = lambda t: round(max(0.0, t - p), 3); v = {k: q for k, q in v.items() if k != 'parte'}; v['corta'] = c(v['corta']); v['despues'] = [(c(t), q) for t, q in v['despues']]
    v['golpes'] = [dict(q, t=c(q['t']), **({'pasa': [[c(t), r] for t, r in q['pasa']]} if 'pasa' in q else {})) for q in v['golpes']]
    for k in ('viaja', 'abierto'):
        if v.get(k): v[k] = tuple(c(t) for t in v[k])
    if v.get('si_pega'): v['si_pega'] = c(v['si_pega'])
    for k in ('si_falla', 'otra_vez'):
        if v.get(k): v[k] = {n: c(q) if n in ('t', 'hasta') else q for n, q in v[k].items()}
    return v
def arma(modelo, rival):
    """Pasa por las mismas cuentas y pruebas que los demás."""
    D = partes(); A = {k: corre_(v, D[v['clip']]) for k, v in CARRONERA['ataques'].items() if v['golpes']}
    AM._ATAQUES = dict(hiena_carronera=[v['clip'] for v in CARRONERA['ataques'].values() if v['golpes']]); J = AM.arma(dict(CARRONERA, modelo=modelo, rival=rival, ataques=A))
    q = J['ataques']['horda']; q['fijas'][0].update(t=.02, s=round(q['aviso'] - .02, 2), va=[.03, .66])          # el círculo y sus tres soldados no giran con ella: quedan fijos desde que empieza (y ella se acomoda antes de soltar al primero)
    p = CARRONERA['ataques']['estandarte']; J['ataques']['estandarte'] = dict({k: v for k, v in p.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], fijas=[], ritmos=[[0.0, 1.0]], dura=p['corta'], total=0, sin_mando=0)          # no le pega a nadie: no pasa por las cuentas del golpe
    return J
def escribe(modelo, rival, tropa=(), efectos=()):
    J = arma(modelo, rival); J['con_tropa'] = sorted(tropa); J['con_efectos'] = sorted(set(J['con_efectos']) | set(efectos))          # en qué clips salen sus soldados (ahí los que están parados en su campamento se guardan) y cuáles muestran la malla de los efectos
    json.dump({'hiena_carronera': J}, open(os.path.join(RAIZ, 'juego/datos/ataques_hiena_carronera.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, a in J['ataques'].items(): print(f"{a['nombre']:22} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} tabla {TB.DE[a['clip']]['aviso']:<5} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    print(len(J['ataques']), TB.revisa() or 'cumple las reglas del juego', '| vida', J['ficha']['vida'], 'ataque', J['ficha']['ataque'])
