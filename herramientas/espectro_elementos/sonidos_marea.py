"""Sonidos de las habilidades nuevas del Espectro de la Marea (sintetizados, 48 kHz mono).
Uso: python3 sonidos_marea.py <carpeta audio_Agua (v1)> <salida>"""
import sys, os, wave, math, numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)

def leer(ruta):
    with wave.open(ruta) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)/32768
    return x

def escribir(ruta, x):
    x = np.clip(x, -1, 1)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())

def pasa(x, f, tipo='low', orden=4):
    return sosfilt(butter(orden, f, btype=tipo, fs=SR, output='sos'), x)

def banda(x, f0, f1, orden=3):
    return sosfilt(butter(orden, [f0, f1], btype='band', fs=SR, output='sos'), x)

def ruido(n): return rng.normal(0, 1, n)

def env(n, ataque, caida):
    t = np.arange(n)/SR
    return np.minimum(1, t/max(ataque, 1e-4))*np.exp(-t/max(caida, 1e-4))

def poner(dest, x, t, g=1.0):
    i = int(t*SR)
    if i >= len(dest): return
    n = min(len(x), len(dest) - i)
    dest[i:i + n] += x[:n]*g

def barrido(f0, f1, dur, forma=None):
    n = int(dur*SR); t = np.arange(n)/SR
    f = f0 + (f1 - f0)*(t/dur if forma is None else forma(t/dur))
    return np.sin(2*np.pi*np.cumsum(f)/SR)

def burbujita(f=None):
    f = f or rng.uniform(450, 1500); d = rng.uniform(0.025, 0.06)
    return barrido(f, f*rng.uniform(1.4, 2.2), d)*env(int(d*SR), 0.003, d*0.35)

def gotita():
    f = rng.uniform(1100, 2200); d = 0.05
    return barrido(f*1.3, f, d)*env(int(d*SR), 0.001, 0.012)

def chapoteo(dur=0.6, f_corte=3500, grave=True):
    n = int(dur*SR)
    x = pasa(ruido(n), f_corte)*env(n, 0.004, dur*0.3)
    x += banda(ruido(n), 600, 2400)*env(n, 0.01, dur*0.18)*0.6
    if grave: x += np.sin(2*np.pi*70*np.arange(n)/SR)*env(n, 0.002, 0.09)*1.4
    return x

def soplo(dur, f0, f1):
    n = int(dur*SR); t = np.arange(n)/SR; out = np.zeros(n); paso = 1024
    for k in range(0, n, paso):
        c = f0 + (f1 - f0)*k/n
        seg = banda(ruido(paso + 2048), max(60, c*0.6), min(SR/2 - 100, c*1.6))[2048:]
        out[k:k + paso] = seg[:min(paso, n - k)]
    return out*np.sin(np.pi*np.clip(t/dur, 0, 1))**0.7

def estirar(x, factor, ventana=2048):
    """Estira el tiempo sin cambiar el tono (suma de ventanas solapadas)."""
    hop_s = ventana//4; hop_a = hop_s/factor
    n_out = int(len(x)*factor) + ventana
    out = np.zeros(n_out); peso = np.zeros(n_out); w = np.hanning(ventana)
    k = 0
    while True:
        a = int(k*hop_a); s = k*hop_s
        if a + ventana > len(x) or s + ventana > n_out: break
        out[s:s + ventana] += x[a:a + ventana]*w; peso[s:s + ventana] += w; k += 1
    return (out/np.maximum(peso, 1e-3))[:int(len(x)*factor)]

def nivel(x, ref):
    """Golpes fuertes sin saturar: normaliza por los picos (percentil 99,7) y limita suave."""
    p = np.percentile(np.abs(x), 99.7) + 1e-9
    y = x/p*0.62
    return np.tanh(y/0.95)*0.95

def toque(base):
    D = 4.6; y = np.zeros(int(D*SR))
    poner(y, base, 0.0, 1.0)
    poner(y, barrido(170, 560, 0.2, lambda u: u**0.6)*env(int(0.2*SR), 0.005, 0.08), 1.27, 0.7)      # bloop: se forma la burbuja
    poner(y, chapoteo(0.35, 2500, False), 1.27, 0.35)
    n = int(1.95*SR)                                                                               # adentro del agua
    amb = pasa(ruido(n), 380)*0.5*np.sin(np.pi*np.linspace(0, 1, n))**0.4
    poner(y, amb, 1.38, 0.6)
    for t in np.arange(1.4, 3.3, 1/9):
        poner(y, burbujita(), t + rng.uniform(-0.04, 0.04), 0.2)
    poner(y, pasa(ruido(int(0.004*SR)), 3000, 'high')*4, 3.32, 0.5)                                  # revienta
    poner(y, pasa(ruido(int(0.12*SR)), 2000, 'high')*env(int(0.12*SR), 0.001, 0.03), 3.32, 0.8)
    poner(y, chapoteo(0.7), 3.33, 0.9)
    poner(y, np.sin(2*np.pi*85*np.arange(int(0.2*SR))/SR)*env(int(0.2*SR), 0.002, 0.05), 3.6, 0.9)  # cae
    poner(y, chapoteo(0.3, 3000, False), 3.6, 0.45)
    for t in np.arange(3.45, D - 0.1, 0.17):                                                       # queda mojado: gotea
        poner(y, gotita(), t + rng.uniform(0, 0.08), 0.18)
    return nivel(y, base)

def lanzas(base):
    """Lanzas de marea: brazo, mano que se clava, ola bajo el suelo, burbujeo de aviso, estallido de púas, caída."""
    D = 3.2; y = np.zeros(int(D*SR))
    T_CLAVA, T_BROTA, T_CAEN, T_ATERRIZA = 1.27, 1.53, 1.95, 1.55 + 2*math.sqrt(2*9.8*0.75)/9.8
    poner(y, pasa(base, 1000), 0.0, 0.8)                                                            # la voz y el brazo del espectro
    poner(y, np.sin(2*np.pi*55*np.arange(int(0.3*SR))/SR)*env(int(0.3*SR), 0.002, 0.09), T_CLAVA, 1.3)   # clava la mano
    poner(y, chapoteo(0.45, 3000), T_CLAVA, 0.8)
    poner(y, soplo(T_BROTA - T_CLAVA + 0.05, 300, 1400)*1.6, T_CLAVA, 0.6)                          # la ola corre bajo el suelo
    for t0 in np.arange(T_CLAVA + 0.06, T_BROTA, 0.03):                                             # el suelo burbujea (aviso)
        poner(y, burbujita(rng.uniform(300, 700)), t0 + rng.uniform(0, 0.02), 0.25)
    poner(y, np.sin(2*np.pi*48*np.arange(int(0.35*SR))/SR)*env(int(0.35*SR), 0.002, 0.12), T_BROTA, 1.4)  # brotan las púas
    poner(y, chapoteo(0.9, 5000), T_BROTA, 1.3)
    poner(y, soplo(0.3, 600, 3500)*1.5, T_BROTA, 0.7)
    n = int((T_CAEN - T_BROTA)*SR)
    poner(y, banda(ruido(n), 250, 1200)*env(n, 0.02, 0.4), T_BROTA + 0.05, 0.35)                     # agua que corre por las púas
    poner(y, chapoteo(0.6, 3500), T_CAEN + 0.03, 0.8)                                               # se deshacen en agua
    poner(y, np.sin(2*np.pi*85*np.arange(int(0.2*SR))/SR)*env(int(0.2*SR), 0.002, 0.05), T_ATERRIZA, 0.9)   # cae el oponente
    poner(y, chapoteo(0.35, 3000, False), T_ATERRIZA, 0.5)
    for t0 in np.arange(T_ATERRIZA + 0.1, D - 0.1, 0.15):
        poner(y, gotita(), t0 + rng.uniform(0, 0.06), 0.15)
    return nivel(y, base)

def burbuja_abisal(base):
    D = 6.2; y = np.zeros(int(D*SR))
    # cuerpo del espectro: el original con los tiempos nuevos del clip (carga estirada, lanzamiento comprimido)
    nudos = [(0.0, 0.0), (0.3, 0.3), (1.25, 2.2), (1.45, 2.42), (2.15, 2.62), (3.0, 3.5)]
    partes = []
    for (o0, n0), (o1, n1) in zip(nudos[:-1], nudos[1:]):
        seg = base[int(o0*SR):int(o1*SR)]
        partes.append(estirar(seg, (n1 - n0)/(o1 - o0)) if len(seg) > 4096 else seg)
    cuerpo = pasa(np.concatenate(partes), 1000)
    poner(y, cuerpo, 0.0, 0.8)
    n = int(1.9*SR); t = np.arange(n)/SR                                                           # carga: burbujeo que crece
    hum = np.sin(2*np.pi*np.cumsum(80 + 90*t/1.9)/SR)*(0.2 + 0.8*t/1.9)*(1 + 0.3*np.sin(2*np.pi*6*t))
    poner(y, hum, 0.35, 0.35)
    poner(y, soplo(1.9, 300, 1300), 0.35, 0.3)
    tt = 0.35
    while tt < 2.3:
        poner(y, burbujita(rng.uniform(400, 900) + 700*(tt - 0.35)/1.9), tt, 0.22)
        tt += 0.12 - 0.08*(tt - 0.35)/1.9
    poner(y, barrido(500, 1400, 0.14)*env(int(0.14*SR), 0.05, 0.1), 2.28, 0.25)                     # aprieta
    poner(y, soplo(0.24, 400, 3200)*2.2, 2.4, 0.9)                                                  # la lanza
    T_EN, T_RO = 2.62, 2.62 + 2.5
    poner(y, np.sin(2*np.pi*60*np.arange(int(0.2*SR))/SR)*env(int(0.2*SR), 0.002, 0.06), T_EN, 0.9)    # llega y lo envuelve
    poner(y, chapoteo(0.45, 3000, False), T_EN, 0.6)
    poner(y, barrido(160, 520, 0.22, lambda u: u**0.6)*env(int(0.22*SR), 0.005, 0.09), T_EN + 0.02, 0.8)
    n = int((T_RO - T_EN - 0.1)*SR)                                                                # encerrado bajo el agua
    amb = pasa(ruido(n), 380)*0.5*np.sin(np.pi*np.linspace(0, 1, n))**0.4
    poner(y, amb, T_EN + 0.1, 0.6)
    for t0 in np.arange(T_EN + 0.15, T_RO - 0.05, 1/9):
        poner(y, burbujita(), t0 + rng.uniform(-0.04, 0.04), 0.2)
    poner(y, pasa(ruido(int(0.004*SR)), 3000, 'high')*4, T_RO, 0.5)                                # revienta
    poner(y, pasa(ruido(int(0.12*SR)), 2000, 'high')*env(int(0.12*SR), 0.001, 0.03), T_RO, 0.8)
    poner(y, chapoteo(0.7), T_RO + 0.01, 0.9)
    poner(y, np.sin(2*np.pi*85*np.arange(int(0.2*SR))/SR)*env(int(0.2*SR), 0.002, 0.05), T_RO + 0.29, 0.9)   # cae
    poner(y, chapoteo(0.3, 3000, False), T_RO + 0.29, 0.45)
    for t0 in np.arange(T_RO + 0.15, D - 0.1, 0.17):                                               # queda mojado: gotea
        poner(y, gotita(), t0 + rng.uniform(0, 0.08), 0.18)
    return nivel(y, base)

def canon(base):
    D = 5.8; y = np.zeros(int(D*SR))
    poner(y, pasa(base, 900), 0.0, 0.6)                                                             # la voz grave del espectro
    poner(y, soplo(0.85, 200, 1600)*1.4, 0.1, 0.7)                                                  # carga
    n = int(0.85*SR); t = np.arange(n)/SR
    poner(y, np.sin(2*np.pi*np.cumsum(90 + 200*(t/0.85)**2)/SR)*(t/0.85), 0.1, 0.3)
    poner(y, np.sin(2*np.pi*55*np.arange(int(0.3*SR))/SR)*env(int(0.3*SR), 0.002, 0.1), 0.95, 1.3)  # dispara
    poner(y, chapoteo(0.5, 5000, False), 0.95, 0.8)
    n = int((4.8 - 0.95)*SR); t = np.arange(n)/SR                                                    # el chorro: rugido de agua
    trem = 1 + 0.22*np.sin(2*np.pi*7*t) + 0.1*np.sin(2*np.pi*13*t)
    rug = pasa(ruido(n), 700)*1.6 + banda(ruido(n), 900, 3500)*0.5 + pasa(ruido(n), 4000, 'high')*0.18
    ent = np.minimum(1, t/0.05)*np.minimum(1, (t[-1] - t)/0.15)
    poner(y, rug*trem*ent, 0.95, 0.75)
    for t0 in np.arange(1.05, 4.7, 0.21):                                                           # salpica en el objetivo
        poner(y, chapoteo(0.25, 3000, False), t0 + rng.uniform(0, 0.08), 0.25)
    poner(y, chapoteo(0.6, 3500), 4.8, 0.6)                                                         # se corta: último golpe
    poner(y, soplo(0.45, 1800, 500)*1.2, 4.82, 0.35)                                                # lo tira hacia atrás
    poner(y, np.sin(2*np.pi*80*np.arange(int(0.22*SR))/SR)*env(int(0.22*SR), 0.002, 0.06), 5.35, 1.0)   # cae
    poner(y, chapoteo(0.35, 3000, False), 5.35, 0.5)
    return nivel(y, base)

if __name__ == '__main__':
    ent, sal = sys.argv[1], sys.argv[2]
    os.makedirs(sal, exist_ok=True)
    escribir(os.path.join(sal, 'Lanzas_de_marea.wav'), lanzas(leer(os.path.join(ent, 'Toque_de_la_muerte.wav'))))
    escribir(os.path.join(sal, 'Burbuja_abisal.wav'), burbuja_abisal(leer(os.path.join(ent, 'Orbe_de_tormenta.wav'))))
    escribir(os.path.join(sal, 'Canon_de_marea.wav'), canon(leer(os.path.join(ent, 'Drenaje_vital.wav'))))
    for f in sorted(os.listdir(sal)):
        x = leer(os.path.join(sal, f)); print(f, round(len(x)/SR, 2), 's', 'rms', round(float(np.sqrt(np.mean(x**2))), 3), 'pico', round(float(np.abs(x).max()), 2))
