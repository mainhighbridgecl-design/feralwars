"""Tabla de ataques del Caracol ermitaño. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: es el más lento del pantano, así que nunca te persigue; hace que tú te equivoques. Avisa mucho, pega fuerte y casi todo sale de lo que lleva puesto (la casa, la puerta,
la campana, el farol, los bigotes, la baba). Café = barro (ensucia y frena), oro = campana (golpe y ruido), verde agua = fuego fatuo y silencio (magia).
Mismas reglas que los demás (zorrillo_tabla.py): el aviso dura por lo menos radio / 3 + 0,47 s; ningún golpe pasa de 2 veces su ataque; cinco quitan el control y solo UNO eleva;
cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total. valor: % del estado, o bloques si empuja o atrae. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos.
vida: desde qué fracción de vida lo usa.

    python3 herramientas/caracol_tabla.py      muestra la tabla y revisa sus reglas
"""
VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
ESTADOS = dict(veneno=('Veneno', '#7ed63a'), cegado=('Cegado', '#a86be8'), frenado=('Frenado', '#f2c22e'), quemado=('Quemado', '#ff5a2a'), debilitado=('Debilitado', '#6fa3d8'), derribado=('Derribado', '#ff9a3c'),
               elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe15a'), enredado=('Enredado', '#d9a26a'), empujado=('Empujado', '#e8e2d2'), atraido=('Atraído', '#d8b48a'), marcado=('Marcado', '#ff8a7a'))
def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)
ATAQUES = [
    A('Farolazo', 'Farolazo', .8, 1.7, .7, .72, 1.6, [], 'retrocede cuando levanta el farol', 'El golpe básico: lento, pero duele.'),
    A('Bigotazo', 'Bigotazo doble', .45, 1.8, .9, .80, 6, [e('empujado', 0, 1.5)], 'sal hacia atrás antes del segundo', 'De ida y de vuelta. El segundo te aleja.', golpes=2),
    A('Portazo', 'Portazo', 1.1, 1.45, .8, 1.0, 9, [e('empujado', 0, 3)], 'no te pares frente a la puerta', 'Se encierra y espera a que te acerques a mirar.', abre=.9),
    A('Cuello_de_resorte', 'Cuello de resorte', 1.3, 3.1, .4, .94, 10, [e('aturdido', .8)], 'un paso al lado cuando abre un ojo', 'Junta paciencia y dispara derecho.', abre=1.0),
    A('Concha_rodante', 'Concha rodante', 1.0, 4.4, .55, 1.10, 14, [e('derribado', .8), e('frenado', 1.5, 35)], 'sal de la franja: va y vuelve', 'Deja barro que frena y sale mareado.', zona=3, abre=1.4),
    A('Templazo', 'Templazo', 1.2, 2.2, 2.2, 1.22, 15, [e('elevado', 1.0)], 'sal del círculo mientras tiembla', 'Deja caer la casa. Es el único que te levanta.', abre=.8),
    A('Campanazo', 'Campanazo', 1.4, 2.9, 1.0, 1.28, 12, [e('marcado', 4, 20)], 'no te quedes donde apunta', 'Quedas sonando: todo te duele 20 % más.', abre=1.0),
    A('Coletazo', 'Coletazo de barro', .6, 1.9, 1.9, 1.11, 9, [e('cegado', 3, 35)], 'aléjate o salta la cola', 'Para cuando lo rodean varios.'),
    A('Rastro_de_baba', 'Rastro de baba', .2, 3.5, 1.75, 1.10, 13, [e('frenado', 2.5, 45)], 'sal antes de que cierre el anillo', 'Sobre su baba es un rayo; para ti es pegamento.', zona=4),
    A('Shhh', 'Shhh', .3, 3.4, 1.4, 1.20, 12, [e('debilitado', 4, 30)], 'corre de lado: los anillos van derecho', 'Pegas menos mientras dure el silencio.'),
    A('Fuegos_fatuos', 'Fuegos fatuos', .35, 8, .8, 1.02, 11, [e('quemado', 3)], 'corre en curva: doblan mal', 'Despierta al que duerme en el farol y llegan sus primos.', golpes=4, extra=.5),
    A('Burbujas_de_pantano', 'Burbujas de pantano', .25, 6, 1.35, 1.16, 11, [e('veneno', 3)], 'sal del charco antes de la grande', 'Tres golpes de bastón y el piso hierve.', golpes=5, extra=.6),
    A('Lluvia_de_un_siglo', 'Lluvia de un siglo', .3, 8, .46, 1.04, 16, [], 'mira los círculos: caen en orden', 'Nueve gotas que llevaban cien años cayendo.', golpes=9),
    A('Espiral_de_barro', 'Espiral de barro', .9, 7, 1.95, 1.12, 15, [e('atraido', 0, 1), e('enredado', 1.0)], 'corre hacia afuera apenas aparece', 'Te arrastra al centro y te hunde hasta la cintura.'),
    A('Meditacion', 'Meditación', 0, 0, 0, 0, 25, [], 'pégale tres veces seguidas y se cae', 'Se cura mientras haya silencio.', vida=.6, abre=1.6),
    A('La_hora_del_silencio', 'La hora del silencio', 2.0, 3.4, 3.4, 3.32, 40, [e('derribado', .8)], 'tres campanadas: en el 0, estar lejos', 'El letrero cuenta al revés. Después se queda dormido.', vida=.5, abre=2.5),
    A('Silencio', '¡SILENCIO!', .5, 4.2, 1.6, 1.07, 30, [e('empujado', 0, 3)], 'ponte a su espalda', 'Con poca vida grita más fuerte que nadie... y le da vergüenza.', vida=.35, abre=2.5)]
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
        if a['danio'] > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    if sum(any(q['estado'] in CONTROL for q in a['estados']) for a in ATAQUES) > 5: mal.append('más de cinco quitan el control')
    return mal
if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':50} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas')
