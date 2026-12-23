"""Junta las fotos de Zarpamiel en dos láminas: el diseño y los ataques.
    python3 herramientas/graba_godot.py copia
    python3 herramientas/graba_godot.py fotos pruebas/zarpamiel.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno      (o PARTE=ataques)
    python3 herramientas/zarpamiel_lamina.py /carpeta referencias/monstruos/zarpamiel.jpg diseno      (o zarpamiel_ataques.jpg ataques)"""
import os, sys
import lumisan_lamina as L
L.FONDO, L.ROSA, L.CLARO, L.GRIS = '#1f1712', '#ffb84d', '#fff6e6', '#c9b59b'
from lumisan_lamina import Lamina, letra, W, M

def cabeza(l, sub):
    f = letra('Bold', 118); l.g.text((M, l.y - 14), 'Zarpamiel', font=f, fill=L.CLARO); l.g.text((M + l.g.textlength('Zarpamiel', font=f) + 30, l.y + 74), sub, font=letra('Medium', 38), fill=L.GRIS); l.y += 158
def diseno(d, sal):
    l = Lamina(d); cabeza(l, 'el tejón de la miel')
    l.fila([('ahora', '', (.50, .54), 1.24), ('cara', 'De frente', (.50, .52), 1.18)], 820, [1.30, .90])
    l.fila([('lado', 'De lado', (.50, .54), 1.18), ('atras', 'De atrás', (.50, .54), 1.18), ('escala', 'Junto a su dueño', (.52, .54), 1.14)], 480)
    l.titulo('La franja del lomo es su jarro de rabia', 'Cada golpe que recibe la llena de miel encendida, de la cola a la frente. Llena del todo, hierve.')
    l.fila([('franja_1', 'Tranquilo', (.50, .54), 1.22), ('franja_2', 'Se está enojando', (.50, .54), 1.22), ('franja_3', 'Más', (.50, .54), 1.22), ('franja_4', 'Hierve', (.50, .54), 1.22)], 430)
    l.titulo('Lumisán sana, Zarpamiel pelea, Cromante hace magia y Bastionte protege')
    l.fila([('equipo', '', (.50, .55), 1.16)], 860)
    l.titulo('De cerca')
    l.fila([('hocico', 'Una curita y un colmillo que se asoma', (.50, .50), 1.0), ('bufanda', 'Bufanda, la cobra', (.50, .50), 1.0), ('jarro', 'Ella le guarda la miel', (.50, .50), 1.0)], 520)
    l.fila([('garras', 'Las garras y la mano vendada', (.50, .52), 1.0), ('oreja', 'La oreja mordida', (.50, .50), 1.0), ('pelo', 'El pelaje', (.50, .50), 1.0)], 470)
    l.titulo('Cómo es', 'No le tiene miedo a nada. La que tiene miedo es Bufanda.')
    for g in ((('enojo', 'Enojo'), ('miedo', '¿Miedo? Ella, no él'), ('alegria', 'Alegría'), ('afecto', 'Cariño')), (('tristeza', 'Pena'), ('victoria', 'Victoria'), ('dormir', 'Dormidos los dos'), ('ko', 'Desmayado')), (('miel', 'Su momento favorito'), ('miel_2', 'Se relame'), ('sorpresa', 'Sorpresa'), ('provoca', '«Ven, ven»'))): l.fila([(n, t, (.52, .54), 1.20) for n, t in g], 440)
    fin(l, sal)
def ataques(d, sal):
    l = Lamina(d); cabeza(l, 'sus ataques'); T = lambda t, s=None: l.titulo(t, s)
    T('Zarpazos', 'Se acerca de un paso. El tercero los manda a volar.'); l.fila([('zarpazos_1', 'Derecha', (.46, .52), 1.18), ('zarpazos_2', 'Izquierda', (.46, .52), 1.18), ('zarpazos_3', 'Y las dos en cruz', (.46, .52), 1.12)], 520)
    T('Salto zarpa', 'Para alcanzar al que está lejos.'); l.fila([('salto_1', 'Se le tira encima', (.50, .48), 1.08), ('salto_2', 'Se le cuelga y lo muele a zarpazos', (.50, .50), 1.08), ('salto_3', 'Y se va con una voltereta', (.50, .48), 1.08)], 520)
    T('Molinete', 'Para cuando lo rodean. Les pega a todos.'); l.fila([('molinete', '', (.50, .54), 1.0)], 860)
    T('Excavada', 'Se mete bajo tierra y aparece donde no lo esperan.'); l.fila([('excavada_1', 'Cava', (.50, .54), 1.12), ('excavada_2', 'Va por abajo', (.46, .54), 1.08), ('excavada_3', 'Y sale justo debajo del enemigo', (.50, .52), 1.05)], 520)
    T('Furia', 'Solo cuando la franja está llena. Suelta toda la miel de una vez y queda vacía.'); l.fila([('furia_1', 'Hierve', (.50, .52), 1.08), ('furia_2', 'Brama', (.44, .50), 1.0)], 700, [.8, 1.2]); l.fila([('furia_3', 'Diez zarpazos seguidos', (.46, .50), 1.0), ('furia_4', 'Y remata con las dos manos', (.50, .52), 1.0)], 700); l.fila([('furia_5', 'El suelo queda hecho un panal', (.50, .60), 1.0)], 760)
    T('Y además'); l.fila([('provoca', 'Provoca: «ven, ven»', (.50, .50), 1.15), ('siesta', 'Si lo tumban, se duerme una siesta', (.48, .54), 1.15), ('despierta', 'y a los dos segundos, de pie y más enojado', (.48, .54), 1.15)], 500)
    fin(l, sal)
def fin(l, sal): l.y += M - 24; l.im.crop((0, 0, W, l.y)).save(sal, quality=90); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': globals()[sys.argv[3] if len(sys.argv) > 3 else 'diseno'](*sys.argv[1:3])
