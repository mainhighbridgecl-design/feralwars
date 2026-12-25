"""Une el video del porte con las mismas herramientas de monta.py.  python3 monta_porte.py salida.mp4  (antes y ahora van partidos: gr_a a la izquierda, gr_b a la derecha)"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AQUI, 'monta.py')).read().replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); exec(src)      # sin fundido al empezar: el primer cuadro es la portada
X = 204; ia, ib = next(leer('gr_a')), next(leer('gr_b')); D = e('gr_a')['dura']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ia/F), '-t', str(D), '-i', f'{V}/gr_a.avi', '-ss', str(ib/F), '-t', str(D), '-i', f'{V}/gr_b.avi', '-filter_complex',
    f'[0:v]crop=638:720:{X}:0,pad=642:720:0:0:color=0xffce5c[a];[1:v]crop=638:720:{X}:0[b];[a][b]hstack,format=yuv444p[j];color=0xff00ff:s=1280x720:r={F}:d={1.01/F:.4f},format=yuv444p[m];[m][j]concat=n=2:v=1[v];[1:a]adelay={1000/F:.0f}:all=1[s]',
    '-map', '[v]', '-map', '[s]', '-r', str(F), '-c:v', 'mjpeg', '-q:v', '2', '-pix_fmt', 'yuvj444p', '-c:a', 'pcm_s16le', f'{V}/gr_ab.avi'], check=True)
json.dump(dict(e('gr_a'), nombre='gr_ab'), open('/tmp/peli/e/gr_ab.json', 'w'))
T = {'gr_pecho': [(.15, 3.55, 'Sin el corazón', 'en el pecho queda solo su pelo', '')],
     'gr_fila': [(.25, 4.3, 'EL MÁS GRANDE DE LOS GATOS', 'pasó de 1,9 a 2,3 bloques', '', 'centro', 58)],
     'gr_ab': [(.25, 2.7, 'ANTES', '', '', 320, 48), (.25, 2.7, 'AHORA', '', '', 962, 48)],
     'gr_puerta': [(.25, 4.1, 'Pasa sin agacharse', 'por la puerta de la ciudad', '')],
     'gr_lobo': [(.25, 4.3, 'Con el Lobo feroz', 'los jefes siguen siendo mucho más grandes', '')]}
ORDEN = list(T); MUSICA = [('pueblo.ogg', 'gr_pecho', 0), ('jefe.ogg', 'gr_lobo', 0)]
GAN = {'gr_pecho': 1.7, 'gr_fila': 1.7, 'gr_ab': 1.2, 'gr_puerta': 1.2, 'gr_lobo': .7}
main()
