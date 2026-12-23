"""Junta las fotos de Bastionte en una lámina (con las mismas piezas que la de Lumisán).
    python3 herramientas/graba_godot.py copia
    python3 herramientas/graba_godot.py fotos pruebas/bastionte.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta
    python3 herramientas/bastionte_lamina.py /carpeta referencias/monstruos/bastionte.jpg"""
import os, sys
import lumisan_lamina as L
L.FONDO, L.ROSA, L.CLARO, L.GRIS = '#1b1a2c', '#ffcf62', '#f7f2e8', '#b9b3cd'
from lumisan_lamina import Lamina, letra, W, M

def main(d, sal):
    l = Lamina(d); f = letra('Bold', 118); l.g.text((M, l.y - 14), 'Bastionte', font=f, fill=L.CLARO)
    l.g.text((M + l.g.textlength('Bastionte', font=f) + 30, l.y + 74), 'el rinoceronte bastión · versión 4', font=letra('Medium', 38), fill=L.GRIS); l.y += 158
    l.fila([('antes', 'Antes', (.50, .52), 1.10), ('ahora', 'Ahora', (.50, .52), 1.10)], 760, [.8, 1.2])
    l.fila([('cara', 'De frente', (.50, .50), 1.0), ('lado', 'De lado', (.50, .50), 1.02), ('atras', 'De atrás', (.50, .50), 1.06), ('escala', 'Junto a su dueño', (.50, .50), 1.0)], 400)
    l.titulo('Cada veta de oro es un golpe que recibió por su dueño', 'Se rompió muchas veces y siempre lo pegaron con oro.')
    l.fila([('cuerno', 'El cuerno, pegado', (.50, .50), 1.0), ('oreja', 'La oreja, cosida', (.50, .50), 1.0), ('losas', 'Las losas, igual', (.50, .50), 1.0), ('llave', 'La llave del bastión', (.50, .50), 1.0), ('vigia', 'Su vigía, en la torre', (.50, .50), 1.0)], 400)
    l.titulo('Sus habilidades', 'Cada una en su mejor momento, con la misma cámara. Los tiempos son los de antes.')
    for g in ((('provocacion', 'Provocación'), ('escudo', 'Escudo'), ('interceptar', 'Interceptar')), (('embestida', 'Embestida'), ('cuerno_barrido', 'Barrido de cuerno'), ('pisoton', 'Pisotón'))):
        l.fila([('antes_' + n, 'Antes', (.50, .52), 1.0) for n, _ in g], 310); l.fila([(n, t, (.50, .52), 1.0) for n, t in g], 500); l.y += 14
    l.titulo('Lo que siente')
    for g in ((('dormir', 'Duerme echado'), ('afecto', 'Cariño'), ('alegria', 'Alegría'), ('enojo', 'Enojo: el vigía se infla')), (('miedo', 'Miedo: el vigía se esconde'), ('aturdido', 'Aturdidos los dos'), ('ko', 'Si cae, el vigía lo cuida'), ('levantarse', 'Se levanta y le vuelve el oro'))):
        l.fila([(n, t, (.50, .50), 1.0) for n, t in g], 400)
    l.y += M - 24; l.im.crop((0, 0, W, l.y)).save(sal, quality=90); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:3])
