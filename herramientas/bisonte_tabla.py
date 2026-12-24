"""Tabla de ataques del Bisonte Blindado. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: es el tanque del pelotón. Pega cerca, avisa mucho, manda en el terreno (empuja, trae, provoca) y protege a los que están detrás. Se le gana
rodeándolo: el escudo cubre solo por delante y cada ataque fuerte lo deja abierto.
El faro de la frente es la señal: amarillo tranquilo, rojo cuando va a embestir.
Reglas que siguen todos (las mismas del zorrillo y de ataques_monstruos.py):
  - Se puede esquivar siempre: el aviso dura por lo menos radio / 3 + 0,47 s.
  - Ningún golpe pasa de 2 veces su ataque.
  - Solo UNO eleva. Ningún control dura más de 1,5 s y nunca hay más de 2 s seguidos sin mando; después, «firme» 3 s (estados.gd).

danio, extra: veces su ATQ. valor: % del estado, o bloques si empuja. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos.

    python3 herramientas/bisonte_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/bisonte_tecnicas.py   la pasa al formato con que pelean los monstruos (criatura_tecnica.gd)
"""
VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
ESTADOS = dict(aturdido=('Aturdido', '#ffe15a'), derribado=('Derribado', '#ff9a3c'), elevado=('Elevado', '#5fe0f2'), enredado=('Enredado', '#ff8f86'), empujado=('Empujado', '#e8e2d2'), frenado=('Frenado', '#c9a06a'),
               cegado=('Cegado', '#b9c6d6'), provocado=('Provocado', '#ff4a3a'), debilitado=('Debilitado', '#6fa3d8'), atraido=('Te trae', '#ffb7ae'), protege=('Protege', '#7fd0ff'), devuelve=('Devuelve', '#ffd23a'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

ATAQUES = [
    A('Escudazo', 'Escudazo', .8, 1.9, .9, .8, 2.0, [e('empujado', 0, 1)], 'un paso atrás', 'El ataque básico: te separa de los que protege.'),
    A('Cabezazo', 'Cabezazo', .9, 1.7, .8, .85, 7, [e('aturdido', .5)], 'retrocede cuando echa la cabeza atrás', 'Castiga al que se queda pegado al escudo.'),
    A('Embestida', 'Embestida', 1.6, 9, .9, 1.4, 12, [e('aturdido', 1.2)], 'faro rojo: hazte a un lado. Si choca, el mareado es él', 'Su firma. Si no te encuentra, se estrella y queda abierto.', abre=2.0),
    A('Cornada_al_cielo', 'Cornada al cielo', .6, 1.8, .9, .95, 13, [e('elevado', 1.0)], 'aléjate cuando baja los cuernos', 'Te manda a volar. Es el único que eleva.', extra=.5),
    A('Topadora', 'Topadora', .25, 5, .9, 1.0, 14, [e('empujado', 0, 4)], 'sal por un costado', 'Te barre con el escudo hasta sacarte de la zona.', golpes=4),
    A('Barrido', 'Barrido de escudo', .8, 2.6, 2.4, 1.3, 9, [e('empujado', 0, 2.5)], 'sal del círculo', 'Para cuando lo rodean varios.'),
    A('Pisoton', 'Pisotón', .9, 2.8, 2.8, 1.45, 11, [e('derribado', .6)], 'sal del círculo o salta', 'Hace temblar todo a su alrededor.'),
    A('Rompesuelo', 'Rompesuelo', 1.3, 7, .8, 1.2, 13, [e('frenado', 2.5, 45)], 'sal de la línea', 'Parte el piso: la grieta te frena si la pisas.', zona=4, abre=.8),
    A('Planchazo', 'Planchazo', 1.7, 4, 1.8, 1.3, 18, [e('derribado', 1.0)], 'corre: cae donde estabas', 'El golpe más fuerte. Después le cuesta pararse: pégale.', abre=2.4),
    A('Lazo_de_lana', 'Lazo de lana', .3, 8, .7, 1.0, 15, [e('atraido', 0, 5), e('enredado', .9)], 'muévete de lado', 'Te laza y te trae: no lo puedes ignorar desde lejos.'),
    A('Abrazo_blindado', 'Abrazo blindado', .3, 1.8, .9, .95, 17, [e('enredado', 1.3)], 'aléjate cuando abre los brazos', 'Te aprieta tres veces. Después pide perdón.', golpes=3),
    A('Bola_Bolita', 'Bola Bolita', .6, 10, .8, .9, 8, [e('frenado', 2, 35)], 'un paso al lado, y ojo cuando vuelve', 'Su ataque a distancia: Bolita va, te pega y vuelve.', extra=.3),
    A('Resoplido', 'Resoplido', .3, 4, 1.4, 1.1, 10, [e('cegado', 2.5, 40)], 'ponte a su espalda', 'Una nube de vapor: tus golpes fallan más.'),
    A('Bramido', 'Bramido', .2, 6, 3.6, 1.7, 20, [e('provocado', 3), e('debilitado', 3, 25)], 'aléjate cuando toma aire', 'Tres segundos en que solo le puedes pegar a él.'),
    A('Trineo', 'Trineo', 1.1, 8, .9, 1.2, 14, [e('derribado', .7)], 'hazte a un lado', 'Se tira de guata sobre el escudo y te arrolla.', abre=1.0),
    A('Muro', 'Muro', 0, 0, 0, 1.0, 20, [], 'rodéalo: detrás no hay escudo', 'Los que están detrás reciben 60 % menos durante 6 s.', zona=6),
    A('Devuelve_el_golpe', 'Devuelve el golpe', 1.0, 2.2, .9, .8, 12, [e('aturdido', .8)], 'no le pegues mientras el escudo brilla', 'Si le pegas por delante, te lo devuelve.'),
    A('Estampida', 'Estampida', 1.1, 12, 1.0, 1.8, 40, [e('empujado', 0, 1), e('derribado', .8)], 'tres pasadas, tres esquivas; al final queda sin aire', 'Con poca vida pasa tres veces: las dos primeras empujan y la última derriba.', golpes=3, vida=.3, abre=3.0)]
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{x:g}'.replace('.', ',')
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] in ('empujado', 'atraido'): return f"{n} {num(q['valor'])} bloque{'s' if q['valor'] != 1 else ''}"
    return n + (f" {q['valor']} %" if q['valor'] else '') + f" {num(q['dura'])} s"
def color(q): return ESTADOS[q['estado']][1]
def revisa():
    """Que la propuesta cumpla sus propias reglas."""
    mal = []
    for a in ATAQUES:
        if a['aviso'] + 1e-6 < a['radio']/VELOCIDAD + REACCION and a['radio']: mal.append(f"{a['nombre']}: avisa {a['aviso']} s y salir toma {a['radio']/VELOCIDAD + REACCION:.2f}")
        if max(a['danio'], a['extra']) > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    return mal

if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:20} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':44} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas')
