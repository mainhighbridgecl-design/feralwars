"""Tabla de ataques del Jabalí Rockero. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: pelea a ritmo. Fusa, su pulga baterista, golpea las baquetas una vez por tiempo antes de cada ataque y el golpe cae siempre en el tiempo que
sigue. El que escucha, esquiva. Un tiempo dura 0,4 segundos.
Reglas que siguen todos:
  - Se puede esquivar siempre. El jugador camina a 3 bloques por segundo y reacciona en unos 0,47 s: el aviso dura por lo menos radio / 3 + 0,47.
  - Ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta).
  - Solo cinco quitan el control (dos derriban, uno eleva, uno asusta, uno aturde) y ninguno junta dos. Después de uno, el jugador queda «firme»
    DESCANSO segundos (la regla del aguante de estados.gd: nunca más de 2 s seguidos sin mando).
  - Cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total (fuego). valor: % del estado, o bloques si empuja.
alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. zona = cuánto queda lo que deja. cuenta = golpes de baqueta antes de pegar.

    python3 herramientas/rockero_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/rockero_tecnicas.py   la pasa al formato con que pelean los monstruos (criatura_tecnica.gd)
"""

VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0          # los mismos de ataques_monstruos.py y estados.gd
TIEMPO = .40                                                      # un golpe de baqueta: 150 por minuto
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
# estado -> (cómo se lee, color). Los mismos colores de los otros monstruos: un color, un estado.
ESTADOS = dict(empujado=('Empujado', '#e8e2d2'), aturdido=('Aturdido', '#ffe15a'), derribado=('Derribado', '#ff9a3c'), elevado=('Elevado', '#5fe0f2'), frenado=('Frenado', '#f2c22e'), cegado=('Cegado', '#a86be8'), debilitado=('Debilitado', '#6fa3d8'),
               quemado=('Quemado', '#ff5a2a'), aterrorizado=('Asustado', '#ff6fa8'), atraido=('Atraído', '#7ee08a'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

ATAQUES = [
    A('Hachazo', 'Hachazo', .8, 2.2, .9, .8, 1.8, [], 'un paso al lado', 'El ataque básico: baja la guitarra derecho.'),
    A('Riff_de_hachazos', 'Riff de hachazos', .45, 2.6, .9, .8, 8, [], 'retrocede tres tiempos', 'Tres golpes seguidos a compás: castiga al que se queda pegado.', golpes=3),
    A('Acorde_de_poder', 'Acorde de poder', .7, 6, 1.4, 1.2, 9, [e('empujado', 0, 3.5)], 'sal de la franja hacia el lado', 'El acorde te manda lejos y te corta la carrera.'),
    A('Puas_de_regalo', 'Púas de regalo', .35, 10, .5, .8, 6, [], 'métete entre dos púas', 'Para que de lejos no estés tranquilo.', golpes=5),
    A('Mosh', 'Mosh', 1.1, 7, 1.0, 1.2, 11, [e('derribado', .9)], 'sal de la franja: si falla, se marea', 'Embiste con la cabeza. Si no te pega, tienes 1,6 s para pegarle.', abre=1.6),
    A('Colmillazo', 'Colmillazo', .8, 1.7, .9, .8, 12, [e('elevado', 1.0)], 'retrocede cuando agacha la cabeza', 'Es el único que eleva.'),
    A('Acople', 'Acople', .2, 3.2, 2.6, 1.6, 14, [e('debilitado', 4, 30)], 'aléjate del chillido', 'Pegas menos mientras te zumban los oídos.'),
    A('Bombo', 'Bombo', .4, 3.0, 2.1, 1.2, 10, [e('frenado', 2, 40)], 'salta cada onda', 'Tres pisotones: cada onda llega más lejos que la otra.', golpes=3),
    A('Cuerda_suelta', 'Cuerda suelta', .3, 7, .6, .8, 11, [e('atraido', 0)], 'un paso al lado', 'Te trae hasta él. Sal al tiro: después viene el hachazo.'),
    A('Platillazo', 'Platillazo', .5, 8, .8, .8, 9, [], 'esquívalo dos veces: va y vuelve', 'Lo tira Fusa. Te obliga a mirar atrás.', golpes=2),
    A('Parlante_plantado', 'Parlante plantado', .25, 4, 2.0, 1.2, 18, [e('empujado', 0, 1.5)], 'aléjate o rómpelo con tres golpes', 'Deja el amplificador en el piso: cada dos tiempos empuja.', golpes=5, zona=4),
    A('Salto_del_escenario', 'Salto del escenario', 1.2, 8, 1.9, 1.2, 13, [e('derribado', .8)], 'sal del círculo: si falla, cae de guata', 'Cae donde estabas. Si no te pega, queda tirado 1,4 s.', abre=1.4),
    A('Molinete', 'Molinete', .7, 2.2, 2.1, 1.2, 9, [e('empujado', 0, 2)], 'sal del círculo', 'Para cuando lo rodean varios.'),
    A('Grito_gutural', 'Grito gutural', .3, 4, 3.0, 1.6, 16, [e('aterrorizado', .9)], 'ponte a su espalda', 'Sales corriendo asustado, hacia el otro lado.'),
    A('Balada_triste', 'Balada triste', 0, 0, 3.2, 1.6, 26, [e('frenado', 3, 45)], 'tres golpes le cortan la canción', 'Si lo dejas terminar, recupera 6 % de su vida.', zona=3.2, vida=.7),
    A('Barro_en_primera_fila', 'Barro en primera fila', .3, 5, .9, .8, 10, [e('cegado', 3, 40)], 'corre de lado', 'Tus golpes fallan más: te hace esperar.'),
    A('Derrape_de_rodillas', 'Derrape de rodillas', .6, 7, 1.0, 1.2, 14, [e('quemado', 3)], 'cruza la franja antes que él', 'Deja un camino de fuego de 6 bloques por 3 s.', extra=.6, zona=3, vida=.6, abre=.8),
    A('Solo_final', 'Solo final', 1.6, 5, 4.0, 3.2, 40, [e('aturdido', 1.4)], 'sal del círculo antes del último acorde', 'El solo dura ocho tiempos. Después se le corta una cuerda: es tu momento.', vida=.35, abre=3.2)]
for a in ATAQUES: a['cuenta'] = int(round(a['aviso']/TIEMPO))
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{x:g}'.replace('.', ',')
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] == 'empujado': return f"{n} {num(q['valor'])} bloques"
    if q['estado'] == 'atraido': return n
    return n + (f" {q['valor']} %" if q['valor'] else '') + f" {num(q['dura'])} s"
def color(q): return ESTADOS[q['estado']][1]
def revisa():
    """Que la propuesta cumpla sus propias reglas."""
    mal = []
    for a in ATAQUES:
        if a['aviso'] + 1e-6 < a['radio']/VELOCIDAD + REACCION and a['radio']: mal.append(f"{a['nombre']}: avisa {a['aviso']} s y salir toma {a['radio']/VELOCIDAD + REACCION:.2f}")
        if abs(a['aviso']/TIEMPO - a['cuenta']) > 1e-6: mal.append(a['nombre'] + ': no cae en el tiempo')
        if max(a['danio'], a['danio'] + (a['extra'] if not a['estados'] else 0)) > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    if sum(any(q['estado'] in CONTROL for q in a['estados']) for a in ATAQUES) > 5: mal.append('demasiados quitan el control')
    return mal

if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} ({a['cuenta']}) cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':28} {a['esquiva']}")
    print(len(ATAQUES), revisa() or 'cumple sus reglas')
