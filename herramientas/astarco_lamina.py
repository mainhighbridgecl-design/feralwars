"""Junta las fotos de Astarco en dos láminas: el diseño y los ataques.
    python3 herramientas/graba_godot.py copia
    python3 herramientas/graba_godot.py fotos pruebas/astarco.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno      (o PARTE=ataques)
    python3 herramientas/astarco_lamina.py /carpeta referencias/monstruos/astarco.jpg diseno      (o astarco_ataques.jpg ataques)"""
import os, sys
import lumisan_lamina as L
L.FONDO, L.ROSA, L.CLARO, L.GRIS = '#12201a', '#ff8d7a', '#f6fff4', '#a9c4b2'
from lumisan_lamina import Lamina, letra, W, M

def cabeza(l, sub):
    f = letra('Bold', 118); l.g.text((M, l.y - 14), 'Astarco y Saeta', font=f, fill=L.CLARO); l.g.text((M + l.g.textlength('Astarco y Saeta', font=f) + 30, l.y + 74), sub, font=letra('Medium', 38), fill=L.GRIS); l.y += 158
def diseno(d, sal):
    l = Lamina(d); cabeza(l, 'el gran ciervo y su garza arquera')
    l.fila([('ahora', '', (.50, .50), 1.10), ('cara', 'De frente', (.50, .50), 1.04)], 900, [1.20, .90])
    l.fila([('lado', 'De lado', (.50, .50), 1.10), ('atras', 'De atrás', (.50, .50), 1.10), ('escala', 'Junto a su dueño', (.50, .50), 1.08)], 560)
    l.titulo('Una familia completa', 'Astarco lleva el nido en el lomo. Saeta va de pie y dispara. Pin, el de adelante, es el metiche; Pon, el dormilón.')
    l.fila([('rostro', 'Astarco: grande, noble y paciente', (.50, .48), 1.02), ('saeta', 'Saeta: la que manda', (.50, .48), 1.02), ('nido', 'Pin y Pon', (.50, .52), 1.02)], 580)
    l.fila([('comida', 'Ella les da de comer, uno por uno', (.50, .50), 1.04), ('vuelito', 'Pin aprende a volar', (.50, .50), 1.04), ('lame', 'Y él los lame', (.50, .50), 1.04)], 540)
    l.titulo('Cada ataque que acierta le hace subir la savia por las astas', 'Son ocho escalones. Con las astas llenas puede soltar el tiro grande.')
    l.fila([('savia_1', 'Vacías', (.50, .50), 1.06), ('savia_2', 'Tres', (.50, .50), 1.06), ('savia_3', 'Seis', (.50, .50), 1.06), ('savia_4', 'Llenas', (.50, .50), 1.06)], 470)
    l.titulo('El equipo completo', 'Lumisán sana, Zarpamiel pelea de cerca, Astarco y Saeta disparan, Cromante hace magia y Bastionte protege.')
    l.fila([('equipo', '', (.49, .50), 1.15)], 1060)
    l.titulo('De cerca')
    l.fila([('pechera', 'La pechera de hojas', (.50, .50), 1.02), ('montura', 'El nido y sus copihues', (.50, .50), 1.02), ('arco', 'El arco y las plumas flecha', (.50, .50), 1.02)], 520)
    l.fila([('trenza', 'Las trenzas', (.50, .50), 1.02), ('ala', 'Las plumas del brazo', (.50, .50), 1.02), ('pintas', 'Las pintas del lomo', (.50, .50), 1.02)], 480)
    l.titulo('Cómo son')
    for g in ((('victoria', 'Victoria'), ('reverencia', 'Saludan'), ('enojo', 'Enojo'), ('miedo', 'Miedo')), (('alegria', 'Alegría'), ('tristeza', 'Pena: ella lo consuela'), ('afecto', 'Cariño'), ('sorpresa', 'Sorpresa')), (('acicala', '¿Qué miras?'), ('dormir', 'Duermen juntos'), ('ko', 'Si cae, lo cuidan'), ('recuperar_aturdimiento', 'Lo despierta a picotazos'))): l.fila([(n, t, (.50, .50), 1.06) for n, t in g], 470)
    fin(l, sal)
def ataques(d, sal):
    l = Lamina(d); cabeza(l, 'sus ataques'); T = lambda t, s=None: l.titulo(t, s)
    T('Flecha: el ataque básico', 'No tiene espera: mientras las habilidades se recargan, puede seguir tirando una tras otra.'); l.fila([('flecha_1', 'Apunta', (.50, .50), 1.04), ('flecha_2', 'Suelta: la flecha pasa entre las astas', (.50, .50), 1.0), ('flecha_3', 'Y da', (.46, .50), 1.06)], 560)
    T('Abanico', 'Tres plumas en la misma cuerda, una para cada enemigo.'); l.fila([('abanico_1', '', (.50, .50), 1.04), ('abanico_2', '', (.50, .52), 1.0)], 620, [.85, 1.15])
    T('Lluvia de plumas', 'Salta del nido, dispara al cielo y caen muchas en el círculo marcado.'); l.fila([('lluvia_1', '', (.50, .50), 1.04), ('lluvia_2', '', (.50, .52), 1.0)], 640, [.8, 1.2])
    T('Marca', 'Elige a uno y lo deja marcado seis segundos. Las flechas doblan en el aire para darle.'); l.fila([('marca_1', 'Lo señala con el ala', (.50, .50), 1.04), ('marca_2', 'Queda marcado', (.50, .50), 1.0), ('marca_3', 'Y la flecha dobla', (.50, .52), 1.0)], 560)
    T('Raíces', 'La flecha pesada. Donde da, brota una enredadera que lo abraza y no lo deja caminar.'); l.fila([('raices_1', 'Tensa en tres tirones', (.50, .50), 1.0), ('raices_2', 'Brota', (.50, .52), 1.0), ('raices_3', 'Y no lo suelta', (.50, .52), 1.0)], 560)
    T('Brinco y coz', 'Si se le acercan, salta hacia atrás y ella dispara en el aire. Y al que se le pone atrás, lo despide con las dos patas.'); l.fila([('brinco', 'Brinco', (.50, .50), 1.0), ('coz', 'Coz', (.50, .50), 1.0)], 600)
    T('Embestida', 'Agacha las astas encendidas, corre y se lleva todo por delante.'); l.fila([('embestida_1', 'Carga', (.50, .50), 1.0), ('embestida_2', 'Corre', (.50, .50), 1.0), ('embestida_3', 'Topetazo', (.50, .50), 1.0)], 560)
    T('Vuelo rasante', 'Saeta sale del nido y pasa por encima de los enemigos lanzando sus plumas.'); l.fila([('vuelo_1', '', (.50, .50), 1.0), ('vuelo_2', '', (.50, .50), 1.0)], 640)
    T('Primavera', 'Solo con las astas llenas de savia. Toda la fuerza del bosque en una sola flecha.'); l.fila([('primavera_1', 'Se carga', (.50, .50), 1.0), ('primavera_2', 'Sale', (.50, .52), 1.0)], 680, [.85, 1.15]); l.fila([('primavera_3', 'Por donde pasa, florece', (.50, .52), 1.0), ('primavera_4', 'Y donde clava, se abre una flor gigante', (.50, .54), 1.0)], 680)
    fin(l, sal)
def fin(l, sal): l.y += M - 24; l.im.crop((0, 0, W, l.y)).save(sal, quality=90); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': globals()[sys.argv[3] if len(sys.argv) > 3 else 'diseno'](*sys.argv[1:3])
