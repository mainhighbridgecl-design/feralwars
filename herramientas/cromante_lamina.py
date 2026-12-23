"""Junta las fotos de Cromante en dos láminas: el diseño y las habilidades.
    python3 herramientas/graba_godot.py copia
    python3 herramientas/graba_godot.py fotos pruebas/cromante.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno
    python3 herramientas/cromante_lamina.py /carpeta referencias/monstruos/cromante.jpg diseno"""
import os, sys
import lumisan_lamina as L
L.FONDO, L.ROSA, L.CLARO, L.GRIS = '#1a1733', '#b9a4ff', '#f8f4ff', '#b4adcf'
from lumisan_lamina import Lamina, letra, W, M

def cabeza(l, sub):
    f = letra('Bold', 118); l.g.text((M, l.y - 14), 'Cromante', font=f, fill=L.CLARO); l.g.text((M + l.g.textlength('Cromante', font=f) + 30, l.y + 74), sub, font=letra('Medium', 38), fill=L.GRIS); l.y += 158
def diseno(d, sal):
    l = Lamina(d); cabeza(l, 'el camaleón mago')
    l.fila([('ahora', '', (.49, .54), 1.36), ('cara', 'De frente', (.50, .52), 1.22)], 800, [1.32, .88])
    l.fila([('lado', 'De lado', (.50, .54), 1.22), ('atras', 'De atrás', (.50, .52), 1.22), ('escala', 'Junto a su dueño', (.52, .54), 1.18)], 470)
    l.titulo('Nace sin color. Cada elemento le presta el suyo', 'Con mirarlo ya se sabe qué va a tirar.')
    l.fila([('color_fuego', 'Fuego: llamas', (.53, .54), 1.32), ('color_hielo', 'Hielo: copos de nieve', (.53, .54), 1.32), ('color_rayo', 'Rayo: rayas de tigre', (.53, .54), 1.32)], 520)
    l.fila([('cambiando', 'El color le corre por el cuerpo, escama por escama', (.50, .54), 1.24), ('color_prisma', 'Los tres juntos: todos los colores', (.53, .54), 1.32)], 560)
    l.titulo('El tanque, el sanador y el mago')
    l.fila([('trio', '', (.50, .50), 1.0)], 830)
    l.titulo('De cerca')
    l.fila([('ojos', 'Cada ojo mira por su lado', (.51, .44), 1.12), ('prisma_cola', 'Su báculo es un prisma', (.52, .52), 1.10), ('chispa', 'Chispa, la que le da la luz', (.50, .44), 1.20)], 470)
    l.fila([('gemas', 'Una gema por cada elemento', (.50, .56), 1.16), ('libro', 'Su libro de colores', (.50, .58), 1.0), ('frascos', 'Un frasco de cada color', (.50, .52), 1.0)], 470)
    l.titulo('Lo que siente se le nota en la piel')
    for g in ((('enojo', 'Enojo'), ('miedo', 'Miedo'), ('afecto', 'Cariño'), ('tristeza', 'Pena')), (('alegria', 'Alegría'), ('dormir', 'Duerme con el sombrero encima'), ('antojo', 'Casi se come a Chispa'), ('ko', 'Si cae, queda gris'))): l.fila([(n, t, (.53, .54), 1.30) for n, t in g], 430)
    fin(l, sal)
def fin(l, sal): l.y += M - 24; l.im.crop((0, 0, W, l.y)).save(sal, quality=90); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': globals()[sys.argv[3] if len(sys.argv) > 3 else 'diseno'](*sys.argv[1:3])
