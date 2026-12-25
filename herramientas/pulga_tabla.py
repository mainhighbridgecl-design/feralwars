"""Tabla de ataques de la Pulga luchadora. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: la lucha es en el aire. Casi todo es un salto, así que casi todo se esquiva mirando el piso: donde está la marca roja, ahí cae. Después de cada salto grande queda un momento
desparramada, y ahí se le pega. Amarillo = golpe de lucha; fucsia = picazón (magia). Nada sale de la nada: pega con el cuerpo, la capa, el cinturón, los tirantes, sus polvos o Roncha.
Mismas reglas que los demás (caracol_tabla.py): el aviso dura por lo menos radio / 3 + 0,47 s; ningún golpe pasa de 2 veces su ataque; cinco quitan el control y solo UNO eleva;
cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total. valor: % del estado, o bloques si empuja o atrae. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos.
vida: desde qué fracción de vida lo usa. Todos los estados ya existen en el juego (juego/scripts/sistemas/estados.gd); «Pulgas» es el que hace atacar más lento.

    python3 herramientas/pulga_tabla.py      muestra la tabla y revisa sus reglas
"""
VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
ESTADOS = dict(pulgas=('Pulgas', '#a3e05e'), cegado=('Cegado', '#a86be8'), frenado=('Frenado', '#f2c22e'), debilitado=('Debilitado', '#6fa3d8'), derribado=('Derribado', '#ff9a3c'),
               elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe15a'), enredado=('Enredado', '#d9a26a'), empujado=('Empujado', '#e8e2d2'), atraido=('Atraído', '#d8b48a'), marcado=('Marcado', '#ff8a7a'))
def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)
ATAQUES = [
    A('Manazo', 'Manazo', .8, 1.6, .7, .72, 1.6, [], 'retrocede cuando echa el brazo atrás', 'El golpe básico: una palma abierta con todo el cuerpo detrás.'),
    A('Patadas', 'Patadas voladoras', 1.1, 2.6, .6, .95, 8, [e('empujado', 0, 2.5)], 'un paso al lado cuando se agacha', 'Con los dos pies al pecho. Rebota en su propia panza.', abre=.8),
    A('Resortera', 'Resortera', 1.3, 4.6, .5, 1.22, 12, [e('derribado', .8)], 'sal de la franja: vuela en línea recta', 'Roncha la estira de los tirantes y la suelta.', abre=.9),
    A('Plancha', 'Plancha', 1.2, 7, 1.3, .95, 12, [e('debilitado', 3, 25)], 'corre cuando la marca deja de seguirte', 'Sube hasta que no se ve y cae con todo.', abre=1.0),
    A('Avion', 'Avión', 1.2, 1.7, .9, .95, 16, [e('elevado', 1.0)], 'aléjate cuando abre los cuatro brazos', 'Te levanta, te da dos vueltas y te suelta. Es el único agarre.', abre=.9),
    A('Cuenta_de_tres', 'Cuenta de tres', .4, 3.2, .55, .92, 11, [e('aturdido', .8)], 'sal del círculo antes del «uno»', 'Rebota en tu cabeza. A ella nunca le han contado hasta tres; a ti sí.', golpes=3, abre=.8),
    A('Capazo', 'Trompo de capa', .35, 1.6, 1.6, 1.12, 9, [e('empujado', 0, 1.5)], 'sal del círculo o sáltala', 'Para cuando la rodean varios. Roncha va de pasajero.', golpes=2),
    A('Cinturonazo', 'Cinturonazo', 1.0, 2.0, .8, .98, 9, [e('marcado', 4, 20)], 'aléjate mientras lo revolea', 'Te deja su huella en la frente: todo te duele 20 % más.'),
    A('Pica_pica', 'Polvos pica-pica', .3, 3.4, 1.3, 1.05, 12, [e('pulgas', 4, 25)], 'corre de lado: la nube va derecho', 'Te rascas y atacas 25 % más lento.'),
    A('Ronchas', 'Ronchas', .3, 7, .62, 1.10, 11, [], 'mira cuál late más rápido: revientan en orden', 'Le pega cuatro palmadas al piso y al piso le salen ronchas.', golpes=5),
    A('Roncha_mayor', 'La roncha mayor', 1.1, 8, .4, .80, 16, [], 'hazte a un lado; si te pega, aléjate de los tuyos', 'Se hincha en tu cabeza y revienta a los 2 segundos: 1,5 bloques.', extra=.2, zona=2),
    A('Destello', 'Destello de campeona', .2, 5, 1.3, 1.05, 14, [e('cegado', 3, 35)], 'dale la espalda cuando lustra el cinturón', 'El cinturón le devuelve el sol a cualquiera.'),
    A('Ola_de_picazon', 'Ola de picazón', .6, 4.4, 0, 1.15, 12, [e('frenado', 2.5, 45)], 'sáltala', 'Aguanta la comezón, aguanta... y la suelta de un pisotón.'),
    A('Cuatro_esquinas', 'Las cuatro esquinas', 1.2, 6, 1.0, 1.35, 18, [], 'quédate entre dos esquinas, lejos de la equis', 'Tres copias de pura picazón y ella: se cruzan justo donde estás.', abre=.8),
    A('Invasion', 'Invasión de ring', .5, 6, 1.2, 1.30, 17, [e('enredado', 1.0)], 'rompe la fila: salta por encima o corre', 'Salta la hinchada desde su capa y se te cuelga de las piernas.'),
    A('Caida_del_siglo', 'La caída del siglo', 2.0, 3.4, 3.4, 3.30, 40, [e('derribado', .8)], 'tres, dos, uno: sal del círculo grande', 'Salta a la luna. Queda clavada de cabeza: es tu momento.', vida=.5, abre=2.5),
    A('Relevo', '¡RELEVO!', .9, 5, .75, 1.50, 30, [e('empujado', 0, 3)], 'sal de la franja: Roncha no sabe doblar', 'Con poca vida le da el relevo. Llevaba años esperando.', vida=.35, abre=2.0)]
DE = {a['clip']: a for a in ATAQUES}
def num(x): return f'{x:g}'.replace('.', ',')
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] in ('empujado', 'atraido'): return f"{n} {num(q['valor'])} bloque" + ('s' if q['valor'] != 1 else '')
    return n + (f" {q['valor']} %" if q['valor'] else '') + f" {num(q['dura'])} s"
def color(q): return ESTADOS[q['estado']][1]
def revisa():
    """Que la propuesta cumpla sus propias reglas."""
    mal = []
    for a in ATAQUES:
        if a['radio'] and a['aviso'] + 1e-6 < a['radio']/VELOCIDAD + REACCION: mal.append(f"{a['nombre']}: avisa {a['aviso']} s y salir toma {a['radio']/VELOCIDAD + REACCION:.2f}")
        if a['danio']*a['golpes'] > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    if sum(any(q['estado'] in CONTROL for q in a['estados']) for a in ATAQUES) > 5: mal.append('más de cinco quitan el control')
    return mal
if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':50} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas', '| quitan el control:', [a['nombre'] for a in ATAQUES if any(q['estado'] in CONTROL for q in a['estados'])])
