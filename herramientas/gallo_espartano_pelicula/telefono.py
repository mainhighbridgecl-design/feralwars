"""telefono.py : cuánto de cada golpe se oye en el parlante del teléfono (energía sobre 250 Hz) y si algún sonido salta (clics) o satura"""
import sys, wave, numpy as np
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas']
import gallo_espartano_pelea as K
from scipy.signal import butter, sosfilt
H = butter(4, 250, 'hp', fs=44100, output='sos')
def lee(n): w = wave.open('/tmp/gallo/audio/%s.wav' % n); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768; return x
G = dict(Estocada=[K.G_EST], Barrido=[K.G_BAR], Escudazo=[K.G_ESC], Doble=list(K.G_DOB), Patada=[K.G_PAT], Espolonazo=list(K.G_ESP), Falange=list(K.G_FAL), Lluvia=list(K.G_LLU)[:3], Jabalina=list(K.G_JAB), Escudo_volador=list(K.G_VOL), Testudo=[K.G_TES], Canto=[K.G_CAN], Furia=[K.G_FUR[3]], Impacto=[.02], Impacto_fuerte=[.03], Muerte=[3.45], Aparecer=[K.G_APA])
db = lambda q: 20*np.log10(np.sqrt((q**2).mean()) + 1e-6)
for n, L in G.items():
    x = lee(n); y = sosfilt(H, x); print('%-15s pico %.2f  ' % (n, np.abs(x).max()) + '  '.join('%.2fs todo %.0f sobre250 %.0f antes %.0f' % (t, db(x[int(t*44100):int((t + .15)*44100)]), db(y[int(t*44100):int((t + .15)*44100)]), db(y[max(0, int((t - .25)*44100)):max(1, int((t - .03)*44100))])) for t in L))
