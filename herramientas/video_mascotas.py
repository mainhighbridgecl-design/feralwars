#!/usr/bin/env python3
"""El video de las mascotas adentro del juego: graba cada escena de pruebas/mascotas_video.tscn, la recorta, le empareja el sonido y las pega.

    python3 herramientas/video_mascotas.py salida.mp4                       graba las que falten (unos 2 minutos cada una) y arma el video
    python3 herramientas/video_mascotas.py salida.mp4 rival cromante        vuelve a grabar esas dos y arma el video de nuevo

Los .avi quedan en /tmp/mascotas_video (o en la carpeta que diga CARPETA=). Antes de grabar conviene mirar cuadros sueltos:
    python3 herramientas/graba_godot.py fotos pruebas/mascotas_video.tscn 1280x720 ESCENA=rival FOTOS=/tmp/fotos CADA=0.85
"""
import os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CARPETA = os.environ.get('CARPETA', '/tmp/mascotas_video')
ESCENAS = ['menu', 'zarpamiel', 'bastionte', 'lumisan', 'cromante', 'astarco', 'rival']
SALTA = {'menu': 0.9}            # segundos del principio que se cortan: el video parte con la pantalla de las mascotas ya abierta
HASTA = {'zarpamiel': 11.2}      # y hasta dónde llega, si no es entera
LUFS = -16.0


def corre(orden, **k):
    r = subprocess.run(orden, capture_output=True, text=True, **k)
    if r.returncode: sys.exit('%s\n%s' % (' '.join(orden[:6]), r.stderr[-1500:]))
    return r.stdout + r.stderr


def graba(e):
    avi, reg = os.path.join(CARPETA, e + '.avi'), os.path.join(CARPETA, e + '.log')
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'graba_godot.py'), 'video', 'pruebas/mascotas_video.tscn', avi, '1280x720', 'ESCENA=' + e], capture_output=True, text=True)
    open(reg, 'w').write(r.stdout + r.stderr)
    if 'TERMINA' not in r.stdout + r.stderr: sys.exit('%s no terminó: mira %s' % (e, reg))


def arma(e):
    """Una escena recortada y con su sonido parejo, en mp4."""
    avi, sale = os.path.join(CARPETA, e + '.avi'), os.path.join(CARPETA, e + '.mp4')
    t = open(os.path.join(CARPETA, e + '.log')).read()
    a = int(re.search(r'EMPIEZA (\d+)', t).group(1)) + 2 + round(SALTA.get(e, 0) * 30)
    b = int(re.search(r'TERMINA (\d+)', t).group(1)) - 1
    if e in HASTA: b = min(b, a + round(HASTA[e] * 30))
    ini, dur = a / 30, (b - a) / 30
    mide = corre(['ffmpeg', '-hide_banner', '-ss', '%.4f' % ini, '-t', '%.4f' % dur, '-i', avi, '-vn', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'])
    sube = max(-6.0, min(8.0, LUFS - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', mide)[-1])))
    corre(['ffmpeg', '-y', '-v', 'error', '-ss', '%.4f' % ini, '-t', '%.4f' % dur, '-i', avi, '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-r', '30', '-g', '60',
           '-af', 'volume=%.2fdB,alimiter=limit=0.85:attack=2:release=80:level=false,afade=t=in:d=0.12,afade=t=out:st=%.3f:d=0.25' % (sube, dur - 0.25), '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', sale])
    print('  %-10s %5.1f s · sonido %+.1f dB' % (e, dur, sube))
    return sale


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    salida, otra_vez = sys.argv[1], sys.argv[2:]
    os.makedirs(CARPETA, exist_ok=True)
    for e in ESCENAS:
        if e in otra_vez or not os.path.exists(os.path.join(CARPETA, e + '.avi')): print('graba', e, flush=True); graba(e)
    lista = os.path.join(CARPETA, 'lista.txt')
    open(lista, 'w').write(''.join("file '%s'\n" % arma(e) for e in ESCENAS))
    corre(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', '-movflags', '+faststart', salida])
    print(salida, '%.1f MB' % (os.path.getsize(salida) / 1e6))


if __name__ == '__main__': main()
