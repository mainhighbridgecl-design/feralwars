"""Une el video de los rasgos nuevos y la peluquería con las mismas herramientas de monta.py.  python3 monta_rasgos.py salida.mp4"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AQUI, 'monta.py')).read().replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); exec(src)      # sin fundido al empezar: el primer cuadro es la portada
T = {'rg_corre': [(.0, 4.1, 'MÁS RASGOS PARA TU MAINE COON', 'melena, patas, nariz y marcas', '', 'centro', 56)],
     'rg_pantalla': [],
     'rg_llega': [(.3, 3.6, 'La peluquería de Miraluna', 'saliendo de la plaza hacia el este', '')],
     'rg_corte': [(9.7, 13.2, '50 de oro por cambio', 'cambies una cosa o todas', '')],
     'rg_grupo': [(.3, 5.3, 'Cada uno a su gusto', 'y los demás te ven igual que tú', '', 'centro', 54)]}
ORDEN = list(T); MUSICA = [('titulo.ogg', 'rg_corre', 0), ('pueblo.ogg', 'rg_llega', 0)]
GAN = {'rg_corre': 1.2, 'rg_pantalla': 1.5, 'rg_llega': 1.6, 'rg_corte': 1.5, 'rg_grupo': 1.4}
main()
