"""Tabla de ataques del Armadillo caballero. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: es un caballero y pelea con reglas. Todo lo anuncia, todo va derecho y nada dobla: el que se corre al costado, gana. Después de cada ataque grande queda desarmado, enterrado o de
espaldas, y ahí se le pega. Acero = golpe de su cuerpo o su equipo; dorado = honor (magia). Nada sale de la nada: pega con la lanza, el escudo, la cola de maza, su propio caparazón,
la lengua, sus títulos o Miga y su colonia.
Mismas reglas que los demás (caracol_tabla.py): el aviso dura por lo menos radio / 3 + 0,47 s; ningún golpe pasa de 2 veces su ataque; cinco quitan el control y solo UNO eleva;
cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. valor: % del estado, o bloques si empuja o atrae. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. vida: desde qué fracción de vida lo usa.
Todos los estados ya existen en el juego (juego/scripts/sistemas/estados.gd).

    python3 herramientas/armadillo_tabla.py      muestra la tabla y revisa sus reglas
"""
VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
ESTADOS = dict(pulgas=('Pulgas', '#a3e05e'), cegado=('Cegado', '#a86be8'), frenado=('Frenado', '#f2c22e'), debilitado=('Debilitado', '#6fa3d8'), derribado=('Derribado', '#ff9a3c'),
               elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe15a'), enredado=('Enredado', '#d9a26a'), empujado=('Empujado', '#e8e2d2'), atraido=('Atraído', '#d8b48a'), marcado=('Marcado', '#ff8a7a'))
def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)
ATAQUES = [
    A('Lanzazo', 'Lanzazo', .8, 2.9, .45, .74, 2.0, [], 'no retrocedas, la lanza llega: hazte a un lado', 'El golpe básico: una estocada derecha, con saludo y todo.'),
    A('Escudazo', 'Escudazo', .9, 1.7, .75, .82, 8, [e('empujado', 0, 2.5)], 'aléjate cuando se esconde detrás del escudo', 'Se asoma por arriba, apunta y embiste. ¡CLANG!', abre=.6),
    A('Colazo', 'Colazo de maza', 1.0, 2.1, 1.2, 1.00, 9, [e('debilitado', 3, 25)], 'retrocede cuando te da la espalda', 'La cola termina en maza. Él dice que es puro adorno.', abre=.7),
    A('Justa', 'Justa de verdad', 1.3, 6.5, .60, 1.25, 13, [e('derribado', .8)], 'sal de la franja: Miga no dobla', 'Montado en Miga, a todo galope. Ella pone las patas y la cara.', abre=1.0),
    A('Rodada', 'Rodada', .7, 6, .70, 1.10, 11, [e('empujado', 0, 1.5)], 'sigue las flechas: rebota y vuelve por el mismo lado', 'Se cierra en bola, pasa de largo, rebota en la barrera y vuelve.', golpes=2, abre=.9),
    A('Topo', 'Desde abajo', 1.1, 6, 1.0, .95, 14, [e('elevado', .9)], 'corre cuando la tierra deja de seguirte', 'Cava, te busca por debajo y sale con todo. Es el único que eleva.', abre=.9),
    A('Catapulta', 'Catapulta Miga', 1.2, 7, 1.3, 1.15, 14, [e('derribado', .7)], 'mira la sombra y sal de la marca', 'Las hormigas cargan 50 veces su peso. También lo lanzan.', abre=1.0),
    A('Molinete', 'Molinete', .35, 2.8, 2.8, 1.42, 10, [e('empujado', 0, 1.5)], 'sal del círculo; cuando se maree, pégale', 'Gira con la lanza estirada para sacarse a varios de encima. El pendón lo marea.', golpes=3, abre=1.1),
    A('Guantazo', 'El guantazo', .3, 6, .45, .85, 10, [e('marcado', 4, 20)], 'hazte a un lado: el guante va derecho', 'Te reta a duelo como se debe: todo te duele 20 % más.'),
    A('Titulos', 'Todos sus títulos', .2, 4.5, 1.3, 1.45, 16, [e('aturdido', 1.0)], 'aléjate antes de que llegue a la letra chica', 'Lee la lista completa. Nadie ha llegado despierto al final. Ni él.', abre=.8),
    A('Lenguazo', 'Lenguazo', .5, 4.5, .45, .92, 11, [e('atraido', 0, 2.5), e('frenado', 2, 40)], 'muévete de lado cuando se tapa la boca', 'Su lengua no juró nada. Él pide mil disculpas mientras te arrastra.'),
    A('Colonia', 'La colonia te lleva', .5, 5, 1.1, 1.15, 15, [e('atraido', 0, 3)], 'salta cuando la fila te llegue a los pies', 'Miga silba y su familia te lleva en andas hasta él.'),
    A('Lluvia', 'Lluvia de lanzas', .3, 7, .62, 1.10, 12, [], 'camina entre las marcas: caen en orden', 'Levanta la lanza y el honor responde: cinco lanzas de luz.', golpes=5),
    A('Estandarte', 'Campo de honor', .2, 4, 2.2, 1.30, 17, [e('frenado', 3, 45)], 'sal del círculo dorado: adentro nadie corre', 'Clava la lanza y declara el campo de honor. Ahí se pelea caminando.', zona=5),
    A('Muralla', 'Muralla de escudos', .7, 5, 0, 1.20, 13, [e('empujado', 0, 2)], 'pasa por uno de los tres huecos', 'Golpea el escudo y salen nueve de luz, en ronda.'),
    A('Caballo', 'El caballo de la colonia', 2.0, 10, .95, 3.20, 40, [e('derribado', .8)], 'cruza la franja y sal por el costado', 'Setenta y dos hormigas le arman el caballo que nunca tuvo. Después se desarma, con él encima.', vida=.5, abre=2.5),
    A('Montura', 'Cambio de montura', .9, 8, .70, 1.55, 30, [e('empujado', 0, 2)], 'espérala y salta al lado en el último momento', 'Con poca vida se hace bola y ahora la jinete es Miga.', vida=.35, abre=2.0)]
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
    for a in ATAQUES: print(f"{a['nombre']:26} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':50} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas', '| quitan el control:', [a['nombre'] for a in ATAQUES if any(q['estado'] in CONTROL for q in a['estados'])])
