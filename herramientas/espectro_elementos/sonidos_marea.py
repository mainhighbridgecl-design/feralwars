"""Sonidos del kit del Espectro de la Marea (sintetizados, 48 kHz mono): burbuja abisal, cañón de marea, garrazo
(derecho e izquierdo), reflujo, cúpula de marea y el golpe contra la cúpula.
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

def garrazo(variante=0):
    """Zarpazo de agua: sube el brazo, barrido rápido, tajo de agua y golpe; gotas al final."""
    D = 1.0; y = np.zeros(int(D*SR)); f = 1.0 + 0.1*variante
    poner(y, soplo(0.28, 220*f, 650*f)*0.8, 0.06, 0.3)                                   # sube el brazo
    poner(y, soplo(0.15, 900*f, 3400*f)*1.8, 0.35, 1.0)                                  # barrido rápido
    poner(y, chapoteo(0.32, 4500, grave=False), 0.45, 0.85)                               # tajo de agua
    n = int(0.12*SR); poner(y, np.sin(2*np.pi*(95 + 10*variante)*np.arange(n)/SR)*env(n, 0.002, 0.04), 0.47, 1.1)   # golpe
    n = int(0.07*SR); poner(y, banda(ruido(n), 2500, 7500)*env(n, 0.001, 0.02), 0.465, 0.6)                          # garras
    for t0 in np.arange(0.58, 0.95, 0.08):
        poner(y, gotita(), t0 + rng.uniform(0, 0.03), 0.12)
    return nivel(y, None)

def reflujo():
    """Se derrite gorgoteando, cae al charco y se va (glup); el agua corre al charco nuevo, sube y se forma."""
    D = 2.0; y = np.zeros(int(D*SR))
    n = int(0.4*SR); t = np.arange(n)/SR
    poner(y, np.sin(2*np.pi*np.cumsum(420 - 300*(t/0.4))/SR)*(0.4 + 0.6*np.abs(np.sin(2*np.pi*11*t)))*np.sin(np.pi*t/0.4), 0.12, 0.35)
    poner(y, soplo(0.4, 1200, 300)*1.2, 0.12, 0.5)                                       # se escurre
    tt = 0.14
    while tt < 0.5:
        poner(y, burbujita(rng.uniform(300, 650) - 300*(tt - 0.14)), tt, 0.22); tt += 0.045
    poner(y, chapoteo(0.5, 3000), 0.47, 0.9)                                              # cae en el charco
    poner(y, barrido(520, 140, 0.16)*env(int(0.16*SR), 0.003, 0.06), 0.53, 0.7)          # glup: se va
    poner(y, soplo(0.3, 300, 900), 0.62, 0.45)                                            # llega: el agua corre
    tt = 0.66
    while tt < 0.95:
        poner(y, burbujita(rng.uniform(400, 900)), tt + rng.uniform(0, 0.02), 0.2); tt += 0.04
    poner(y, soplo(0.36, 250, 2200)*1.6, 0.88, 0.8)                                       # sube la columna
    n = int(0.3*SR); t = np.arange(n)/SR
    poner(y, np.sin(2*np.pi*np.cumsum(140 + 380*(t/0.3)**1.5)/SR)*np.sin(np.pi*t/0.3)**0.5, 0.9, 0.35)
    poner(y, chapoteo(0.45, 4000, False), 1.22, 0.75)                                      # se forma
    n = int(0.15*SR); poner(y, np.sin(2*np.pi*75*np.arange(n)/SR)*env(n, 0.003, 0.05), 1.22, 0.8)
    for t0 in np.arange(1.35, D - 0.1, 0.11):
        poner(y, gotita(), t0 + rng.uniform(0, 0.05), 0.14)
    return nivel(y, None)

def cupula():
    """La cúpula sale del suelo y se infla, zumba mientras protege, se hincha y revienta."""
    D = 6.3; y = np.zeros(int(D*SR))
    poner(y, soplo(0.55, 200, 1400)*1.4, 0.05, 0.6)                                       # el agua sube del suelo
    n = int(0.45*SR); t = np.arange(n)/SR
    poner(y, np.sin(2*np.pi*np.cumsum(55 + 70*(t/0.45))/SR)*np.sin(np.pi*t/0.45)**0.6, 0.22, 0.8)    # bwoom grave
    poner(y, barrido(180, 620, 0.3, lambda u: u**0.6)*env(int(0.3*SR), 0.01, 0.12), 0.28, 0.5)       # se infla
    poner(y, chapoteo(0.4, 3000, False), 0.3, 0.35)
    a, b_ = 0.6, 4.55                                                                      # sostiene: agua que corre
    n = int((b_ - a)*SR); t = np.arange(n)/SR
    ent = np.minimum(1, t/0.3)*np.minimum(1, (t[-1] - t)/0.2)
    hum = (pasa(ruido(n), 500)*0.9 + banda(ruido(n), 600, 1800)*0.25)*(0.8 + 0.2*np.sin(2*np.pi*1.3*t))
    hum = hum + np.sin(2*np.pi*70*t)*0.25 + np.sin(2*np.pi*105*t + 1)*0.12
    poner(y, hum*ent, a, 0.45)
    for t0 in np.arange(a + 0.1, b_, 0.13):
        poner(y, burbujita(rng.uniform(500, 1100)), t0 + rng.uniform(-0.03, 0.03), 0.1)
    n = int(0.3*SR); t = np.arange(n)/SR                                                   # se hincha
    poner(y, np.sin(2*np.pi*np.cumsum(70 + 160*(t/0.3)**2)/SR)*(t/0.3), 4.55, 0.6)
    poner(y, soplo(0.3, 300, 2500)*1.4, 4.55, 0.6)
    poner(y, pasa(ruido(int(0.006*SR)), 3000, 'high')*4, 4.85, 0.5)                        # revienta
    n = int(0.4*SR); poner(y, np.sin(2*np.pi*45*np.arange(n)/SR)*env(n, 0.002, 0.15), 4.85, 1.5)
    poner(y, chapoteo(1.2, 5000), 4.86, 1.3)
    poner(y, soplo(0.6, 2500, 400)*1.4, 4.88, 0.6)                                         # empuja
    for t0 in np.arange(5.2, D - 0.1, 0.09):                                                # llueve agua
        poner(y, gotita(), t0 + rng.uniform(0, 0.05), 0.14)
    return nivel(y, None)

def golpe_cupula():
    """Un golpe contra la cúpula (el juego lo pone cada vez que le pegan)."""
    D = 0.5; y = np.zeros(int(D*SR))
    n = int(0.25*SR); poner(y, barrido(320, 110, 0.25)*env(n, 0.002, 0.08), 0.0, 0.9)
    poner(y, chapoteo(0.25, 3500, False), 0.0, 0.5)
    n = int(0.05*SR); poner(y, banda(ruido(n), 1500, 5000)*env(n, 0.001, 0.015), 0.0, 0.5)
    return nivel(y, None)*0.8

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
    escribir(os.path.join(sal, 'Burbuja_abisal.wav'), burbuja_abisal(leer(os.path.join(ent, 'Orbe_de_tormenta.wav'))))
    escribir(os.path.join(sal, 'Canon_de_marea.wav'), canon(leer(os.path.join(ent, 'Drenaje_vital.wav'))))
    rng = np.random.default_rng(11)           # el kit nuevo con su propio azar
    escribir(os.path.join(sal, 'Garrazo_derecho.wav'), garrazo(0))
    escribir(os.path.join(sal, 'Garrazo_izquierdo.wav'), garrazo(1))
    escribir(os.path.join(sal, 'Reflujo.wav'), reflujo())
    escribir(os.path.join(sal, 'Cupula_de_marea.wav'), cupula())
    escribir(os.path.join(sal, 'Cupula_golpe.wav'), golpe_cupula())
    for f in sorted(os.listdir(sal)):
        x = leer(os.path.join(sal, f)); print(f, round(len(x)/SR, 2), 's', 'rms', round(float(np.sqrt(np.mean(x**2))), 3), 'pico', round(float(np.abs(x).max()), 2))
