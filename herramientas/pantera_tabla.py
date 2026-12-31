"""Tabla de ataques de la Pantera Muay Thai. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide Rober.

La idea: pega con ocho armas (puños, codos, rodillas y canillas) y primero se enciende la que va a pegar, así que se lo lee mirándolo a él. No persigue al que huye ni le pega al caído.
Todo lo suyo es electricidad: rayos, chispas y, en la ulti, un dragón. No invoca nada. Rojo en el piso = por ahí va a pegar.
Mismas reglas que los demás (caracol_tabla.py): el aviso dura por lo menos radio / 3 + 0,47 s; ningún golpe pasa de 2 veces su ataque; pocos quitan el control y solo UNO eleva; hay un
solo agarre, con stun de 1 segundo; cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total. valor: % del estado, o bloques si empuja. alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos.
vida: desde qué fracción de vida lo usa. forma: cómo avisa en el piso.

    python3 herramientas/pantera_tabla.py      muestra la tabla y revisa sus reglas
"""
from caracol_tabla import VELOCIDAD, REACCION, TOPE, CONTROL, ESTADOS, num, texto_estado, color
def A(clip, nombre, tipo, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, forma, **k): return dict(dict(clip=clip, nombre=nombre, tipo=tipo, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve, forma=forma), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)
F_, M_ = 'físico', 'mágico'
ATAQUES = [
    A('Uno_dos', 'Uno, dos... codo', F_, .35, 1.7, .4, .63, 1.5, [], 'retrocede: el codo es el más corto', 'El golpe básico. Tres seguidos.', 'abanico', golpes=3),
    A('Canillazo', 'Canillazo', F_, 1.1, 1.9, .8, .93, 6, [e('frenado', 2.5, 35)], 'aléjate cuando gira la cadera', 'Con lo mismo que rompe piedras. Quedas cojeando.', 'abanico'),
    A('Teep', 'Patada de freno', F_, .8, 2.2, .45, .80, 8, [e('empujado', 0, 3)], 'un paso al lado cuando sube la rodilla', 'La planta del pie en el pecho: te saca de encima.', 'franja'),
    A('Rodillazo_volador', 'Rodillazo volador', F_, 1.4, 5.0, .95, 1.17, 12, [e('empujado', 0, 2)], 'sal del círculo: cae donde estabas', 'Llega de lejos y llega con todo.', 'círculo', abre=.8),
    A('Codo_giratorio', 'Codo giratorio', F_, .9, 1.5, 1.45, .97, 9, [e('cegado', 3, 35)], 'aléjate cuando te da la espalda', 'Te abre la ceja: ves la mitad.', 'círculo'),
    A('Clinch', 'Clinch', F_, .45, 1.6, .5, .80, 14, [e('aturdido', 1.0)], 'no te quedes pegado cuando abre los brazos', 'El único agarre: tres rodillazos y te suelta.', 'franja', golpes=3, abre=.7),
    A('Barrida', 'Barrida', F_, .7, 1.9, 1.9, 1.13, 10, [e('derribado', .8)], 'salta, o sal del círculo', 'A ras de piso y en redondo, para cuando lo rodean.', 'círculo'),
    A('Contragolpe', 'Contragolpe', F_, 1.3, 1.4, .8, .95, 13, [e('debilitado', 4, 30)], 'no le pegues con los ojos cerrados', 'Baja la guardia. Si caes en la trampa, te contesta.', 'aro de oro', abre=1.2),
    A('Rayo_alto', 'Rayo alto', M_, 1.0, 9, .45, .93, 8, [e('frenado', 2, 30)], 'un paso al lado: va derecho', 'Junta la corriente entre las palmas y la suelta a la altura del pecho.', 'franja'),
    A('Rayo_bajo', 'Rayo bajo', M_, .9, 9, .60, 1.00, 9, [e('frenado', 2, 30)], 'sáltalo, y no pises el piso electrizado', 'Corre a ras de piso y lo deja con corriente.', 'franja', extra=.4, zona=3),
    A('Gancho_de_trueno', 'Gancho de trueno', M_, 1.5, 1.8, 1.1, .90, 12, [e('elevado', 1.0)], 'aléjate cuando se agacha', 'Sube con el puño y el cielo le contesta con un rayo. Es el único que te levanta.', 'círculo', abre=1.0),
    A('Ocho_armas', 'El sello de las ocho armas', M_, .7, 3.6, .30, .80, 14, [e('marcado', 4, 20)], 'párate entre dos rayos, y después donde ya salieron', 'Pisa su emblema y la corriente corre por las ocho puntas. Dos veces.', 'ocho rayos', golpes=2),
    A('Cien_patadas', 'Cien patadas', M_, .24, 2.7, 2.6, 1.36, 16, [e('empujado', 0, 3)], 'pásate a su espalda: mientras patea no gira', 'Patea tan rápido que se le ven diez piernas. La última te saca volando.', 'abanico', golpes=9, abre=.9),
    A('Paso_del_rayo', 'Paso del rayo', M_, .35, 6, 1.35, 1.10, 18, [e('frenado', 2, 30)], 'sal del círculo apenas desaparece', 'Se hace rayo y te cruza cinco veces, cada vez con un arma distinta.', 'círculo', golpes=5),
    A('Wai_khru', 'Wai khru', M_, .4, 1.6, 1.6, 2.70, 25, [e('empujado', 0, 2)], 'pégale tres veces y lo cortas', 'Reza de rodillas y la corriente le sube por los tatuajes: medio daño mientras dura y se enciende entero.', 'aro de oro', vida=.7, abre=0),
    A('Dragon_de_rayo', 'Dragón de rayo', M_, 1.4, 16.8, 2.4, 3.46, 35, [e('derribado', .8)], 'cuenta hasta ocho y sal de la franja; después, sal del círculo', 'LA ULTI. Enciende sus ocho armas y suelta un dragón de rayo: barre el camino, sube y cae.', 'franja ancha y círculo', golpes=2, vida=.5, abre=2.0),
    A('Por_fin', '¡Por fin!', 'rabieta', .30, 3.0, 1.1, 1.60, 40, [e('frenado', 2, 30)], 'aléjate cuando sonríe; después queda sin aire', 'Con poca vida, sonríe: alguien le aguantó. Las ocho armas seguidas.', 'abanico', golpes=9, vida=.25, abre=2.5)]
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
    for a in ATAQUES: print(f"{a['tipo'][:3]} {a['nombre']:27} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':34} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas')
