"""Video final del Espectro de la Marea con todo su kit, en este orden: garrazo (derecho e izquierdo), burbuja abisal,
cañón de marea, reflujo y cúpula de marea. Junta las escenas ya hechas por video_kit2.py y video_mover2.py (mismo
tamaño y misma codificación) y les pone el sonido de cada escena.
Uso: python3 video_kit2.py 0 1 2 3; python3 video_mover2.py 0 1; python3 video_completo.py"""
import sys, os, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_kit2 as K2, video_mover2 as M2
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
ORDEN = [('kit2', 0), ('kit2', 1), ('mover2', 0), ('mover2', 1), ('kit2', 2), ('kit2', 3)]


def audio_mover2(e):
    """El sonido del clip desde t0, del largo exacto de la escena."""
    with wave.open(f'{BASE}/salida/audio_Marea/{e["clip"]}.wav') as wv:
        tasa = wv.getframerate(); x = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float64)/32768
    n = int(round((e['t1'] - e['t0'])*M2.FPS))*tasa//M2.FPS
    a = int(round(e['t0']*tasa))
    if a < 0: x = np.concatenate([np.zeros(-a), x]); a = 0
    seg = x[a:a + n]
    if len(seg) < n: seg = np.concatenate([seg, np.zeros(n - len(seg))])
    f = np.ones(n); m = int(0.01*tasa); f[:m] = np.linspace(0, 1, m); f[-m:] = np.linspace(1, 0, m)
    return seg*f


if __name__ == '__main__':
    out = f'{BASE}/video_final'; os.makedirs(out, exist_ok=True)
    segs, partes = [], []
    for mod, i in ORDEN:
        if mod == 'kit2':
            segs.append(f'{BASE}/video_kit2/seg_{i}.mp4'); partes.append(K2.audio_escena(K2.ESCENAS[i]()))
        else:
            segs.append(f'{BASE}/video_mover2/seg_{i}.mp4'); partes.append(audio_mover2(M2.ESCENAS[i]()))
    with open(f'{out}/lista.txt', 'w') as f:
        f.writelines(f"file '{s}'\n" for s in segs)
    x = np.clip(np.concatenate(partes), -1, 1)
    with wave.open(f'{out}/sonido.wav', 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(48000); wv.writeframes((x*32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{out}/lista.txt', '-c', 'copy', f'{out}/solo.mp4'], check=True)
    tmp = f'{out}/Espectro_Marea_completo.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{out}/solo.mp4', '-i', f'{out}/sonido.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', tmp], check=True)
    os.replace(tmp, f'{out}/Espectro_Marea_completo.mp4')
    print('listo', len(x)/48000, 's')
