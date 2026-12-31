"""Tabla de ataques del Tigre Muay Thai. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide Rober.

La idea: pelea con las ocho armas del Muay Thai (puños, codos, rodillas y canillas), con el clinch y con una novena que es solo suya: la cola vendada. Todo lo que pega, quema: es el fuego del Cangrejo boxeador.
Se le encienden las rayas de la parte que va a pegar, y arde: así se lo lee mirándolo a él. Rojo en el piso = por ahí va a pegar. Oro = se puede cortar.
Su ulti: enciende las ocho armas, las junta en un puño y suelta un dragón de fuego que barre hacia adelante y cae donde estabas.
Su regla: siete lo tumbaron y siempre se levantó. Cuando cae a su última vida, se cuentan siete en el piso, y a la octava se levanta: ahí empieza la rabieta.
Mismas reglas que los demás: el aviso dura por lo menos radio / 3 + 0,47 s; ningún golpe pasa de 2 veces su ataque; pocos quitan el control y solo UNO eleva; hay un solo agarre; cada ataque
fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. valor: % del estado, o bloques si empuja. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. vida: desde qué fracción de vida lo usa.

    python3 herramientas/tigre_tabla.py      muestra la tabla y revisa sus reglas
"""
from pantera_tabla import A, e, F_, M_
from caracol_tabla import VELOCIDAD, REACCION, TOPE, CONTROL, num, texto_estado, color
ATAQUES = [
    A('Volado', 'Uno, dos y volado', F_, .42, 2.2, .95, .79, 2.6, [], 'sal de su frente cuando gira el hombro', 'El golpe básico: dos puños derechos y el tercero, que viene de arriba.', 'círculo', golpes=3),
    A('Tres_canillas', 'Tres canillas', F_, .58, 2.9, 2.9, 1.44, 9, [e('frenado', 2.5, 40), e('empujado', 0, 2.4)], 'pégate a su espalda: patea hacia adelante', 'Al muslo, a las costillas y a la cabeza. La primera te frena.', 'abanico', golpes=3),
    A('Paso_del_tigre', 'Paso del tigre', F_, 1.4, 4.6, .75, 1.30, 10, [e('empujado', 0, 3)], 'un paso al lado: va derecho', 'Dos trancos en cuatro patas y la rodilla por delante.', 'franja', abre=.8),
    A('Codo_en_picada', 'Codo en picada', F_, .85, 2.0, 1.05, 1.07, 12, [e('aturdido', 1.0)], 'retrocede cuando se le enciende el codo', 'Te usa de escalón: pisa el muslo, sube y baja el codo.', 'dos círculos', golpes=2, abre=.9),
    A('La_novena', 'La novena arma', F_, .75, 2.6, 2.4, 1.31, 10, [e('empujado', 0, 3)], 'aléjate apenas se le enciende la cola', 'Dos vueltas con la cola vendada: la primera te barre los pies, la segunda te saca del patio.', 'círculo', golpes=2),
    A('Clinch', 'Clinch', F_, .6, 1.95, .5, .95, 14, [e('aturdido', 1.2)], 'no te quedes pegado cuando abre las manos', 'Su único agarre: te toma la nuca, dos rodillas, y te tira por encima de la cadera.', 'franja', golpes=3, abre=.8),
    A('Codos_que_suben', 'Codos que suben', F_, .75, 2.6, 2.0, 1.14, 11, [e('elevado', 1.0)], 'sal del círculo cuando se hunde', 'Dos codos seguidos y una columna de fuego que sube con él. Es el único que te levanta.', 'círculo', golpes=2, abre=.9),
    A('Puno_meteoro', 'Puño meteoro', F_, 1.8, 5.4, 2.2, 1.40, 15, [e('empujado', 0, 3)], 'corre lejos del círculo mientras está arriba', 'Salta más alto que los techos y baja con el puño encendido.', 'círculo', abre=1.2),
    A('Dos_llamaradas', 'Dos llamaradas', M_, .9, 8.4, 1.15, 1.18, 10, [e('quemado', 3)], 'un paso al lado en la primera, y salta la segunda', 'Una patada alta y otra a ras de piso; las dos sueltan fuego.', 'dos franjas', golpes=2, extra=.4),
    A('Zarpazo_de_fuego', 'Zarpazo de fuego', M_, 1.5, 4.0, 4.0, 1.81, 13, [e('empujado', 0, 4)], 'pásate a su espalda: barre todo su frente', 'Abre la mano y cada garra deja un surco de fuego en el aire.', 'abanico', abre=1.0),
    A('Siete_punos', 'Siete puños', M_, .8, 6.3, 1.02, 1.17, 17, [e('quemado', 2)], 'métete donde ya cayó uno: ahí no cae otro', 'Cada raya que se le apaga es un puñetazo de fuego que cruza el patio.', 'siete círculos', golpes=7, extra=.3),
    A('Molino_de_fuego', 'Molino de fuego', M_, .35, 7.0, 1.55, 1.43, 20, [e('empujado', 0, 1)], 'hazlo dar vueltas: termina mareado y recibe 30 % más', 'Gira pateando, con fuego en los talones, y te va siguiendo.', 'un círculo que te sigue', golpes=7, abre=2.6),
    A('Juramento', 'Juramento', M_, 0, 0, 0, 3.30, 24, [], 'pégale tres veces antes de que apriete el nudo', 'Se amarra otra vuelta de soga y la prende. Si termina, 25 % más rápido por 8 s.', 'aro de oro', vida=.75, abre=3.0),
    A('Dragon_de_fuego', 'Dragón de fuego', M_, 1.4, 16.8, 2.4, 3.46, 30, [e('derribado', 1.1)], 'cuenta hasta ocho y sal de la franja; después, sal del círculo', 'LA ULTI. Muestra sus ocho armas y suelta de un directo un dragón de fuego: barre el camino, sube y cae.', 'franja ancha y círculo', golpes=2, vida=.5, abre=1.8),
    A('Cola_que_corta', 'Cola que corta', M_, 1.0, 7.3, .80, 1.18, 13, [e('marcado', 5, 25)], 'sal de la raja: un rato después revienta', 'Da una vuelta en el aire y baja la cola como un hacha. Por la raja sale fuego.', 'franja', golpes=2, zona=1),
    A('Dos_palmas', 'Dos palmas', M_, 1.7, 6.1, 1.55, 2.20, 18, [e('empujado', 0, 3)], 'corre hacia él: por el medio no pasan', 'Empuja con las dos palmas: dos corrientes de fuego se abren y se cierran donde estás.', 'dos franjas y un círculo', abre=.8),
    A('La_octava', 'La octava', 'rabieta', .45, 5.0, 1.3, 1.27, 60, [e('frenado', 2, 30)], 'no pares: después del último puñetazo queda abierto', 'En el piso se cuentan siete. A la octava se prende entero y se levanta: cinco cruces, un arma por vez, y al final revienta el patio de un puñetazo.', 'círculo', golpes=6, vida=.2, abre=2.6)]
DE = {a['clip']: a for a in ATAQUES}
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
    if [sum(a['tipo'] == t for a in ATAQUES) for t in (F_, M_, 'rabieta')] != [8, 8, 1]: mal.append('no son 8 físicos, 8 mágicos y la rabieta')
    return mal
if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['tipo'][:3]} {a['nombre']:20} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':34} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas')
