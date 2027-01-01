"""Las láminas del Labrador adentro del juego, con cuadros de lo filmado. Usa las ayudas de la del Golden Retriever macho (../golden_retriever_pelicula/lamina.py).
    python3 lamina.py brujo|chaman|rastreador|gestos salida.jpg [tira.jpg]      tira.jpg: los cuadros enteros, para elegir los segundos"""
import importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('lamina_del_golden', os.path.join(os.path.dirname(AQUI), 'golden_retriever_pelicula', 'lamina.py')); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
L.FONDO, L.TX, L.OR = (24, 20, 48), (238, 234, 248), (255, 214, 110)
_cuadros = L.cuadros
def cuadros(n, S):
    """Los de noche, un poco más claros, igual que en la película."""
    o = _cuadros(n, S); return {k: q.point([min(255, int(255*(i/255)**.80)) for i in range(256)]*3) for k, q in o.items()} if n in ('lb_sombra', 'lb_maldicion', 'lb_espiritu', 'lb_ocio2', 'lb_duerme') else o
L.cuadros = cuadros
A = (.5, .575, .85)
# (qué, segundos desde que la lanza, (centro x, centro y, qué parte del ancho se ve), qué hace)
BR = [('Sombra', 'labrador', 'lb_sombra', [('orbe_sombrio', .45, A, 'Se le escapa un eructo de noche'), ('garras_del_abismo', .70, A, 'Escarba, y sale lo que enterró'), ('rayo_oscuro', .45, A, 'Toda la luz que se comió'), ('vacio', 1.0, A, 'Su plato no tiene fondo'), ('eclipse', 1.6, (.5, .47, .94), 'Se come la luna de a mordiscos')]),
      ('Maldiciones', 'labrador', 'lb_maldicion', [('maldicion_de_pulgas', .55, A, 'Se sacude, y cambian de perro'), ('mirada_de_piedra', .75, A, 'La de cuando hay pollo en la mesa'), ('mal_de_ojo', .65, A, 'Le echa el ojo, con hambre'), ('plaga', 1.2, A, 'La olla de la abuela'), ('maldicion_ancestral', 1.0, A, 'Lee la página que no se comió')]),
      ('Espíritus', 'labrador', 'lb_espiritu', [('hueso_fantasma', .55, A, 'Y el cachorro lo va a buscar'), ('sello_de_piedra', .8, A, 'Se sienta con toda la panza'), ('espiritu_guardian', 1.4, A, 'El cachorro al que le convidó'), ('aullido_fantasma', .6, A, 'Lo que ruge es la panza'), ('manada_espectral', 1.1, A, '¡A comer!')])]
CH = [('Tótems', 'golden_retriever', 'lb_cura', [('toque_sanador', .98, (.5, .5, .95), 'Con luna en las almohadillas'), ('semilla_de_vida', .8, A, 'Le planta una galleta en la cabeza'), ('totem_de_vida', 1.2, A, 'Abajo, él de cachorro'), ('circulo_ancestral', 1.3, (.5, .5, .95), 'La luna, según cuánto le faltaba'), ('gran_espiritu', 1.4, (.5, .47, .94), 'Aúlla él mismo, enorme')]),
      ('Río', 'golden_retriever', 'lb_rio', [('espiritu_del_rio', .45, A, 'El pescado que se comió'), ('lluvia_sanadora', 1.3, A, 'Llueve tibio y salen hongos'), ('ola', .55, A, 'Se sacude el agua de encima'), ('torrente', .55, A, 'Abre la llave del patio'), ('tormenta_del_espiritu', 1.3, A, 'Se le cae la luna al agua')]),
      ('Bosque', 'golden_retriever', 'lb_bosque', [('raices_atrapantes', .8, A, 'Escarba acá, salen allá'), ('piel_de_roble', .8, (.5, .5, .95), 'Se pone lo que tiene enterrado'), ('espinas_del_bosque', .55, A, 'Hongos, y abajo dientes'), ('furia_del_roble', .75, A, 'El hueso que nunca le contó a nadie'), ('bosque_vivo', 1.5, A, 'A sombrerazos')])]
RA = [('Trabuco', 'beagle', 'lb_tiros', [('virote_certero', .28, A, 'Un puñado de galletas duras'), ('rafaga', .35, A, 'Galletas sin parar'), ('disparo_doble', .28, A, 'Los dos cañones a la vez'), ('virote_perforante', .28, A, 'La galleta del abuelo'), ('disparo_de_caceria', .55, A, 'Galletas de ají')]),
      ('Bizcocheras', 'beagle', 'lb_postre', [('cepo', .8, A, 'El cachorro agarra la pierna'), ('red', .7, A, 'Hora del postre'), ('boleadora', .45, A, 'Una, la otra, una, la otra'), ('trampa_de_humo', .8, A, 'La de harina'), ('campo_minado', 1.0, A, 'Convida a todos, a la fuerza')]),
      ('Rifle', 'beagle', 'lb_caza', [('marcar_presa', .8, A, 'Lo busca con la lupa'), ('aullido_de_caceria', .3, A, 'Le pasa silbando por la oreja'), ('mordisco', .25, A, 'Culatazo, y le roba un mordisco'), ('persecucion_salvaje', .28, A, 'La galleta entera'), ('jauria', .62, (.5, .52, .95), 'Un segundo sin relamerse')])]
B = (.5, .44, .80)
GE = [('Lo que siente', None, None, [('lb_emo1', 1.3, B, 'Se ríe'), ('lb_emo1', 3.5, B, 'Se enoja'), ('lb_emo1', 8.0, B, 'La olla está vacía'), ('lb_emo1', 10.9, B, 'Orgulloso de su panza'), ('lb_baile', 2.5, B, 'Baila'), ('lb_ocio2', 7.2, B, 'Pide')]),
      ('Cuando nadie lo apura', None, None, [('lb_ocio1', 1.3, B, 'Sigue un olor'), ('lb_ocio1', 7.4, B, 'Desentierra un hueso'), ('lb_ocio2', 4.9, (.55, .52, .82), 'Le convida la mitad de la luna'), ('lb_investiga', 1.5, B, 'Busca pistas, de Rastreador'), ('lb_duerme', 6.4, (.5, .56, .78), 'Sueña que come'), ('lb_ropa', 4.0, (.5, .5, .72), 'Brujo legendario')])]
L.QUE = {'brujo': ('DE BRUJO', 'Labrador', BR), 'chaman': ('DE CHAMÁN', 'Labrador', CH), 'rastreador': ('DE RASTREADOR', 'Labrador', RA), 'gestos': ('CÓMO ES', 'El que siempre tiene hambre', GE)}
if __name__ == '__main__': L.hacer(*sys.argv[1:4])
