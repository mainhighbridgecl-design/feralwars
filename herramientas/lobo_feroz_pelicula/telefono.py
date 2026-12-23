"""telefono.py : cuánto de cada golpe se oye en el parlante del teléfono (energía sobre 250 Hz), y si el golpe suena más que la carga"""
import sys, wave, numpy as np
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas']
import lobo_feroz_pelea as K
from scipy.signal import butter, sosfilt
H = butter(4, 250, 'hp', fs=44100, output='sos')
def lee(n): w = wave.open('/tmp/lobo/audio/s/%s.wav' % n); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
G = dict(Alerta=[K.G_ALE], Hachazo=[K.G_HAC], Barrido=[K.G_BAR], Zarpazos=list(K.G_ZAR), Comerte=[K.G_COM], Arbol=[*K.CORTA, K.G_ARB], Piedras=[g + K.V_PIE for g in K.G_PIE][:4], Oveja=[K.G_OVE], Aullido=[K.G_AUL + .5], Furia=[K.G_FUR], Soplare=[K.SOPLOS[0][0] + .2, K.ROMPE[1], K.ROMPE[2], K.G_SOP], Impacto=[.02], Impacto_fuerte=[.03], Muerte=[K.REVIENTA + .5, K.CAE], Aparecer=[.2, K.G_APA])
db = lambda q: 20*np.log10(np.sqrt((q**2).mean()) + 1e-6)
for n, L in G.items():
    x = lee(n); y = sosfilt(H, x); print('%-15s pico %.2f  ' % (n, np.abs(x).max()) + '  '.join('%.2fs %.0f/%.0f antes %.0f' % (t, db(x[int(t*44100):int((t + .15)*44100)]), db(y[int(t*44100):int((t + .15)*44100)]), db(y[max(0, int((t - .25)*44100)):max(1, int((t - .03)*44100))])) for t in L))
