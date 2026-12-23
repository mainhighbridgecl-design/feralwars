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
    l = Lamina(d); cabeza(l, 'el ciervo arquero y su garza')
    l.fila([('ahora', '', (.48, .56), 1.30), ('cara', 'De frente', (.50, .50), 1.22)], 860, [1.25, .90])
    l.fila([('lado', 'De lado', (.50, .54), 1.22), ('atras', 'De atrás', (.50, .54), 1.22), ('escala', 'Junto a su dueño', (.52, .54), 1.18)], 500)
    l.titulo('Las astas son el arco. Las flechas son las plumas de ella', 'Saeta muerde la cuerda y la pluma, se echa para atrás con todo el cuerpo y suelta. Él agacha la frente y apunta.')
    l.fila([('tira_1', 'Ella muerde la cuerda', (.46, .46), 1.06), ('tira_2', 'La estira', (.46, .48), 1.06), ('tira_3', 'Y él apunta', (.50, .50), 1.14)], 540)
    l.titulo('Cada ataque que acierta le abre un copihue', 'Son ocho. Con los ocho abiertos se le enciende la savia y puede soltar el tiro grande.')
    l.fila([('flores_1', 'Ninguno', (.50, .52), 1.16), ('flores_2', 'Tres', (.50, .52), 1.16), ('flores_3', 'Seis', (.50, .52), 1.16), ('flores_4', 'Los ocho', (.50, .52), 1.16)], 470)
    l.titulo('El equipo completo', 'Lumisán sana, Astarco dispara, Zarpamiel pelea de cerca, Cromante hace magia y Bastionte protege.')
    l.fila([('equipo', '', (.50, .58), 1.18)], 900)
    l.titulo('De cerca')
    l.fila([('rostro', 'Pestañas largas: sabe que es bonito', (.50, .46), 1.02), ('saeta', 'Saeta, la que manda', (.50, .50), 1.02), ('copihue', 'Los copihues', (.50, .50), 1.02)], 540)
    l.fila([('pechera', 'La pechera', (.50, .50), 1.02), ('brazal', 'Brazales de arquero', (.50, .50), 1.02), ('pintas', 'Las pintas del lomo', (.50, .50), 1.02)], 480)
    l.titulo('Cómo son', 'Él, elegante y un poco vanidoso. Ella, severa y con una puntería perfecta.')
    for g in ((('victoria', 'Victoria'), ('reverencia', 'Saluda como corresponde'), ('miedo', 'Miedo'), ('estornudo', 'Es alérgico a sus flores')), (('enojo', 'Enojo'), ('afecto', 'Cariño'), ('tristeza', 'Pena: ella lo consuela'), ('alegria', 'Alegría')), (('dormir', 'Dormidos los dos'), ('ko', 'Se desmaya y ella lo abanica'), ('recuperar_aturdimiento', 'Lo despierta a picotazos'), ('curiosidad', 'Curiosidad'))): l.fila([(n, t, (.50, .53), 1.24) for n, t in g], 450)
    fin(l, sal)
def ataques(d, sal):
    l = Lamina(d); cabeza(l, 'sus ataques'); T = lambda t, s=None: l.titulo(t, s)
    T('Flecha: el ataque básico', 'No tiene espera: mientras las habilidades se recargan, puede seguir tirando una tras otra.'); l.fila([('flecha_1', 'Apunta', (.52, .50), 1.10), ('flecha_2', 'Suelta', (.50, .52), 1.0), ('flecha_3', 'Y da', (.42, .50), 1.10)], 520)
    T('Abanico', 'Tres plumas en la misma cuerda, una para cada enemigo.'); l.fila([('abanico_1', '', (.50, .48), 1.10), ('abanico_2', '', (.50, .52), 1.0)], 620, [.85, 1.15])
    T('Lluvia de plumas', 'Una sube y caen muchas en el círculo marcado.'); l.fila([('lluvia_1', '', (.56, .50), 1.10), ('lluvia_2', '', (.52, .54), 1.0)], 640, [.8, 1.2])
    T('Brinco', 'Si se le acercan, salta hacia atrás y dispara en el aire.'); l.fila([('brinco_1', '', (.50, .50), 1.0), ('brinco_2', '', (.50, .50), 1.0)], 600)
    T('Marca', 'Saeta va, le da un picotazo a uno y lo deja marcado seis segundos. Las flechas doblan en el aire para darle.'); l.fila([('marca_1', 'El picotazo', (.40, .52), 1.14), ('marca_2', 'Vuelve a su lugar', (.50, .50), 1.0), ('marca_3', 'Y la flecha dobla', (.52, .52), 1.0)], 520)
    T('Primavera', 'Solo con los ocho copihues abiertos. Pone toda la fuerza de sus flores en una flecha.'); l.fila([('primavera_1', 'Se carga', (.48, .52), 1.02), ('primavera_2', 'Sale', (.50, .52), 1.0)], 680, [.85, 1.15]); l.fila([('primavera_3', 'Por donde pasa brota el pasto', (.50, .54), 1.0)], 860); l.fila([('primavera_4', 'Y donde cae se abre una flor gigante', (.48, .52), 1.0)], 860)
    T('Y además'); l.fila([('estornudo', 'Es alérgico: a veces estornuda y se le escapa una flecha', (.46, .48), 1.05), ('llenas', 'Con los ocho abiertos se le enciende la savia', (.50, .50), 1.05)], 640)
    fin(l, sal)
def fin(l, sal): l.y += M - 24; l.im.crop((0, 0, W, l.y)).save(sal, quality=90); print(sal, W, l.y, os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': globals()[sys.argv[3] if len(sys.argv) > 3 else 'diseno'](*sys.argv[1:3])
