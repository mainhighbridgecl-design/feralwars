"""Junta la película. python3 esmeralda_junta.py tiempos | video salida.mp4 [crf] | gif salida.gif"""
import sys, os, json, subprocess, glob
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); CU = os.environ.get('CUADROS', AQ + '/cuadros'); TI = os.environ.get('TIEMPOS', '/tmp/tiempos.json'); FPS = 24
def tiempos():
    import esmeralda_guion as g; t = 0; T, F = {}, {}
    for n in g.PELI: a, b = g.tramo(n); T[n] = t/FPS; F[n] = (a/FPS, b/FPS); t += b - a
    json.dump(dict(T=T, F=F, total=t/FPS), open(TI, 'w')); print(len(T), 'tomas', t, 'cuadros', round(t/FPS, 2), 's')
def lista(solo=None):
    Z = json.load(open(TI)); L = []
    for n, (a, b) in Z['F'].items(): L += [f'{CU}/{n}_{i:04d}.jpg' for i in range(round(a*FPS), round(b*FPS))] if solo is None or n in solo else []
    falta = [q for q in L if not os.path.exists(q)]; print('cuadros', len(L), 'faltan', len(falta), falta[:3]); return [q for q in L if os.path.exists(q)]
def video(sal, crf='23', wav='/tmp/pista.wav'):
    open('/tmp/lista.txt', 'w').writelines(f"file '{q}'\nduration {1/FPS:.7f}\n" for q in lista())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-r', str(FPS), '-i', '/tmp/lista.txt', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-r', str(FPS), '-af', 'aresample=192000,alimiter=limit=0.76:attack=1:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', sal], check=True); print(sal, round(os.path.getsize(sal)/1e6, 1), 'MB')
if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
