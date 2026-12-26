# Boceto de la Maine Coon hembra, «corazón de leona»

El modelo está en `../maine_coon_hembra.py`. Aquí está lo que arma el póster y la lámina, sin Godot (`foto.py` dibuja con numpy y un pedacito de C).

    python3 arma.py 90 quieta acecho cartel      # en paralelo: medio minuto por pose
    python3 arma.py 90 salto caja sola quieta-arma
    python3 arma.py 90 macho_quieto hoy
    python3 poster.py 1 ; python3 tomas.py 1 ; python3 lamina.py carpeta_de_salida

Para mirar rápido: `python3 ver.py quieta 0:4:6.4:0,1,0 180:4:6.4:0,1,0 --o=v.jpg` y `python3 tomas.py .5 cara cola`.
