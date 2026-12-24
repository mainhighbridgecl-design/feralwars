"""Las mascotas en el juego: qué hace cada ataque, cuánto pega, qué estado deja, cada cuánto y con qué se consigue. Escribe juego/datos/mascotas.json, que leen el
juego (juego3d/mascotas/) y el servidor (servidor/modulos/mascotas.lua).
    python3 herramientas/mascotas.py
Todo el daño va en % del dueño: su ataque medio o su poder, el que sea mayor (sube solo con su nivel y su equipo). Un dueño saca cerca de 230 % por segundo entre
ataque básico y habilidades; las tres que pegan suman cerca del 15 % de eso, y al final este archivo saca la cuenta de cada una.
    pct: lo que quita cada golpe (número, o {parte: %} si el ataque pega varias veces; «*» = las demás)   radio: a todos los que estén a esa distancia del golpe (0 = solo al elegido)
    espera: segundos hasta poder repetirlo   min / max: a qué distancia del borde del enemigo lo usa   juntos: cuántos enemigos tiene que haber cerca   atras: para el que se le pone atrás
    estados: [tipo, segundos, valor, parte]  (estados.gd; en quemado el valor es % del dueño en total)   elemento: el del ataque (elementos.gd)
«fuerte» es el del botón: se junta peleando (carga_s segundos) y se gasta entero.   fisico: contra jugadores, sus golpes los frena la defensa (y no la resistencia)"""
import json, os
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def h(id, nombre, texto, espera=0, pct=0, radio=0, min=0, max=2, juntos=1, atras=False, estados=(), elemento='', dura=0, **mas):
    r = dict(id=id, nombre=nombre, texto=texto, pct=pct)
    for k, v, nada in (('espera', espera, 0), ('radio', radio, 0), ('min', min, 0), ('max', max, None), ('juntos', juntos, 1), ('atras', atras, False), ('elemento', elemento, ''), ('dura', dura, 0)):
        if v != nada: r[k] = v
    if estados: r['estados'] = [dict(tipo=e[0], s=e[1], **({'valor': e[2]} if len(e) > 2 and e[2] is not None else {}), **({'parte': e[3]} if len(e) > 3 else {})) for e in estados]
    r.update(mas); return r

REGLAS = dict(
    correa=13,                      # bloques: si el enemigo se aleja más que esto de su dueño, la mascota vuelve
    ve=9,                           # a cuántos bloques se da cuenta de que atacan a su dueño
    memoria=6,                      # segundos que sigue peleando contra lo último que atacó su dueño
    control_jugador_cada=8,         # a un mismo jugador no lo puede volver a aturdir, derribar o levantar antes de esto
    control_jugador=0.6,            # y le dura esta parte
    control_jefe=0.5,               # a un jefe, esta
    tope_segundo=1.6,               # servidor: lo más que una mascota puede quitar por segundo, en veces el ataque de su dueño (con margen; el fuerte aparte)
    ajenas=[6, 5, 3, 1],            # cuántas mascotas de otros se dibujan, por calidad
    lejos=26)                       # y hasta a cuántos bloques

MASCOTAS = [
  dict(id='bastionte', nombre='Bastionte', animal='Rinoceronte bastión', rol='Tanque', venta='tienda', producto='mascota_bastionte', color='#b79bf0',
    texto='Una fortaleza con cuatro patas, y con un vigía en la torre. Se pone adelante, provoca a los monstruos y recibe parte de los golpes que van para ti.',
    escala=0.92, sitio=[-1.5, 1.35], pasos=dict(caminar=0.9, correr=2.5, sprint=4.4), fisico=True, elemento='naturaleza',
    cubre=15,                       # % de cada golpe que recibe él en vez de su dueño, si está cerca
    basico=h('cornada', 'Cornada', 'Un lado y después el otro, sin espera.', pct=5.5, max=1.0),
    habilidades=[
      h('provocacion', 'Provocación', 'Ruge, y los monstruos cercanos lo atacan a él.', 14, 2, 6, max=7, dura=4.0, aguante=35),      # aguante: % de la vida del dueño que soporta mientras tanto; si lo pasan, queda mareado
      h('pisoton', 'Pisotón', 'Sacude el suelo y aturde a los que lo rodean.', 12, 15, 2.3, max=1.3, estados=[('aturdido', 0.8)]),
      h('embestida', 'Embestida', 'Corre en línea recta y los derriba.', 15, 27, 1.5, min=2.6, max=7.5, estados=[('derribado', 0.9)]),
      h('cuerno_barrido', 'Barrido', 'Barre de lado a lado y los empuja.', 9, 17, 1.5, max=1.1, estados=[('empujado', 0.35, 1.2)]),
      h('cuerno_estocada', 'Estocada', 'Una cornada directa.', 7.5, 22, max=1.1, estados=[('debilitado', 3, 15)]),
      h('interceptar', 'Interceptar', 'Si te pegan fuerte, se cruza y te cubre con un escudo.', 18, 14, 1.4, max=9, estados=[('empujado', 0.35, 1.6)], dura=3.0, escudo=7, si_golpe=7)],      # se usa cuando de un golpe le quitan a su dueño este % de la vida
    fuerte=h('escudo', 'Muralla', 'Levanta su muralla: un escudo del 22 % de tu vida por 6 segundos, y provoca a todos.', 0, 0, 6, max=99, dura=6.0, escudo=22, carga_s=40)),
  dict(id='lumisan', nombre='Lumisán', animal='Ajolote cantor', rol='Sanador', venta='tienda', producto='mascota_lumisan', color='#ff9ecb',
    texto='Canta, y lo que canta te hace bien: vida, maná o velocidad para ti y hasta dos de tu grupo que estén en su círculo.',
    escala=0.95, sitio=[-0.9, 1.25], pasos=dict(volar=2.2, sprint=5.2), quieto='flotar', vuela=True, pegada=True, elemento='agua',      # pegada: pelea desde el lado de su dueño, para que los cantos lo alcancen
    basico=h('chorrito', 'Chorrito', 'Escupe un globo de agua, sin espera y sin dejar de cantar.', pct=5.5, max=6.5, elemento='agua'),
    habilidades=[
      h('canto_verde', 'Canto de Vida', 'Cura 5 % de la vida al empezar y 1 % más por segundo, 6 segundos.', 18, radio=4, max=99, dura=6.0, cura=5, cura_s=1, si_vida=80),
      h('canto_azul', 'Canto de Maná', 'Devuelve 2 % del maná por segundo, 6 segundos.', 30, radio=4, max=99, dura=6.0, mana_s=2, si_mana=70),
      h('canto_morado', 'Canto del Viento', 'Los que están en el círculo se mueven 20 % más rápido, 6 segundos.', 20, radio=4, max=99, dura=6.0, velocidad=20),
      h('coletazo', 'Coletazo', 'Al que se le acerca lo aparta de un coletazo.', 7, 14, 1.0, max=0.9, estados=[('empujado', 0.4, 1.6)])],
    fuerte=h('manantial_arcano', 'Gran canto', 'Cura 12 % de la vida de una vez, limpia los estados malos y sigue con el Canto de Vida.', 0, radio=6, max=99, dura=6.0, cura=12, cura_s=1, limpia=True, carga_s=60)),
  dict(id='zarpamiel', nombre='Zarpamiel', animal='Tejón de la miel', rol='Cuerpo a cuerpo', venta='tienda', producto='mascota_zarpamiel', color='#ffb648',
    texto='No le tiene miedo a nada. Mientras más pelea, más se le llena la franja de miel; cuando hierve, nadie lo para. Bufanda, su cobra, te cuida.',
    escala=0.95, sitio=[-1.2, 1.15], pasos=dict(caminar=0.83, correr=2.2, sprint=3.9), fisico=True,
    basico=h('aranazo', 'Arañazo', 'Una mano y después la otra, sin espera.', pct=9, max=1.2),
    habilidades=[
      h('salto_zarpa', 'Salto con garras', 'Salta, se cuelga, lo muele y lo manda lejos de una patada.', 11, {'*': 8, '9': 30}, min=1.6, max=6.0, estados=[('aturdido', 0.9, None, 0), ('derribado', 0.9, None, 9)]),
      h('molinete', 'Molinete', 'Gira con las garras afuera y les pega a todos.', 10, 14, 1.75, max=1.0, juntos=2, estados=[('empujado', 0.35, 1.2, 2)]),
      h('zarpazos', 'Tres zarpazos', 'Izquierda, derecha y en cruz: el último lo deja pegando más despacio.', 7, {'*': 13, '2': 22}, max=1.4, estados=[('debilitado', 4, 15, 2)]),
      h('excavada', 'Excavada', 'Se mete bajo tierra y sale justo debajo de él.', 14, 40, 1.1, min=1.2, max=6.0, estados=[('elevado', 0.9, 1.3)])],
    fuerte=h('furia', 'Furia', 'Hierve: diez zarpazos y un remate que los levanta a todos.', 0, {'*': 10, '99': 75}, max=6.0, radio_parte={'99': 2.9}, estados=[('elevado', 1.0, 1.4, 99)], carga_s=35)),
  dict(id='cromante', nombre='Cromante', animal='Camaleón mago', rol='Mago', venta='tienda', producto='mascota_cromante', color='#8fe0c8',
    texto='Nació sin color: cada elemento le presta el suyo. Mirándolo se sabe qué va a tirar. Con las tres gemas del sombrero encendidas suelta el prisma.',
    escala=0.95, sitio=[-1.35, 1.15], pasos=dict(caminar=0.58, correr=2.05, sprint=3.6),
    basico=h('escupo', 'Escupo', 'Un globo de pintura, cada vez de otro color, sin espera.', pct=11, max=6.5),
    habilidades=[
      h('brasa', 'Brasa', 'Una bola de fuego que estalla y los deja quemados.', 9, 44, 1.5, max=7.0, estados=[('quemado', 3, 18)], elemento='fuego'),
      h('copo', 'Copo', 'Un copo que pega al ir y al volver: el primero congela y el segundo los deja lentos.', 11, 22, 1.1, min=0.8, max=7.0, estados=[('congelado', 0.8, None, 0), ('frenado', 2.5, 40, 1)], elemento='hielo'),
      h('centella', 'Centella', 'Un rayo que salta hasta a dos enemigos más.', 10, {'0': 36, '1': 24, '2': 16}, max=7.0, estados=[('aturdido', 0.6, None, 0)], elemento='electrico'),
      h('lenguetazo', 'Lengüetazo', 'Le roba el color con la lengua: pega 15 % menos por 4 segundos.', 9, 24, max=3.6, estados=[('debilitado', 4, 15)])],
    fuerte=h('prisma', 'Prisma', 'Los tres elementos en un solo rayo, y al final revienta.', 0, {'*': 21, '9': 105}, max=8.0, radio=0.9, radio_parte={'9': 2.7}, estados=[('elevado', 0.9, 1.2, 9)], carga_s=35)),
  dict(id='astarco', nombre='Astarco y Saeta', animal='Gran ciervo y garza arquera', rol='Arquero', venta='pase', producto='', color='#ffd873',
    texto='Él lleva el nido en el lomo; ella dispara de pie sobre él, y sus dos polluelos miran. Cada ataque que acierta le sube la savia por las astas.',
    escala=0.92, sitio=[-1.9, 1.75], pasos=dict(caminar=0.95, correr=3.4, sprint=7.4), fisico=True, elemento='naturaleza',
    basico=h('flecha', 'Flecha', 'Una pluma tras otra, sin espera.', pct=9.3, max=8.0),
    habilidades=[
      h('coz', 'Coz', 'Al que se le pone atrás lo despide con las dos patas.', 10, 24, max=0.9, atras=True, estados=[('empujado', 0.4, 2.5)]),
      h('brinco', 'Brinco', 'Si se le acercan, salta hacia atrás y ella dispara en el aire.', 9, 20, max=1.1, estados=[('frenado', 1.5, 35)]),
      h('marca', 'Marca', 'Lo deja marcado 6 segundos: recibe 8 % más de daño, también del tuyo.', 14, 11, max=8.5, estados=[('marcado', 6, 8)]),
      h('lluvia', 'Lluvia de plumas', 'Una sube y caen muchas en el círculo marcado.', 12, 6, 0.95, min=1.0, max=8.0, estados=[('frenado', 1.2, 30)]),
      h('raices', 'Raíces', 'La flecha pesada: donde da, una enredadera no lo deja caminar.', 13, {'0': 31, '1': 15}, min=1.0, max=8.5, estados=[('enredado', 2.4, None, 0)], elemento='naturaleza'),
      h('abanico', 'Abanico', 'Tres plumas en la misma cuerda, una para cada enemigo.', 8, 14, min=0.8, max=8.0),
      h('vuelo', 'Vuelo rasante', 'Saeta les pasa por encima lanzando sus plumas.', 16, 6, 0.6, min=1.6, max=7.0),
      h('embestida', 'Embestida', 'Agacha las astas encendidas, corre y se lleva todo por delante.', 17, 42, 1.5, min=3.0, max=8.0, estados=[('derribado', 1.0)])],
    fuerte=h('primavera', 'Primavera', 'Toda la fuerza del bosque en una sola flecha. Donde clava, se abre una flor gigante.', 0, {'0': 30, '99': 138}, radio=0.8, radio_parte={'99': 2.8}, min=0, max=9.0, estados=[('elevado', 1.0, 1.3, 99)], elemento='naturaleza', carga_s=35)),
]
PARTES = dict(zarpazos=3, salto_zarpa=6, molinete=3, furia=11, copo=2, centella=1, prisma=6, lluvia=4, abanico=3, vuelo=5, primavera=2, raices=1)      # cuántas le llegan a uno solo
CADENA = dict(bastionte=.56, lumisan=.52, zarpamiel=.44, cromante=.50, astarco=.60)
def total(a):
    p = a['pct']; n = PARTES.get(a['id'], 1)
    if not isinstance(p, dict): return p*n
    fijas = {k: v for k, v in p.items() if k != '*'}
    return sum(fijas.values()) + p.get('*', 0)*(n - len(fijas)) if '*' in p else sum(list(p.values())[:n])
def cuenta(m):
    """% del dueño por segundo contra uno solo, con sus ataques en cuanto puede y el básico en lo que sobra (cada habilidad ocupa cerca de 1,3 s)."""
    hs = [a for a in m['habilidades'] if a['pct']]; hab = sum(total(a)/a['espera'] for a in hs); f = total(m['fuerte'])/m['fuerte']['carga_s']; libre = max(.25, 1 - sum(1.3/a['espera'] for a in m['habilidades']))
    return hab + f + m['basico']['pct']/CADENA[m['id']]*libre*.8
if __name__ == '__main__':
    sal = os.path.join(AQUI, 'juego/datos/mascotas.json'); json.dump(dict(version=1, reglas=REGLAS, mascotas=MASCOTAS), open(sal, 'w', encoding='utf8'), ensure_ascii=False, indent=1); open(sal, 'a').write('\n')
    for m in MASCOTAS: c = cuenta(m); print(f"{m['nombre']:16} {c:5.1f} % del dueño por segundo · suma {c/230*100:4.1f} % a su daño")
