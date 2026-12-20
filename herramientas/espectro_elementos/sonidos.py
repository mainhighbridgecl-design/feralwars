"""Sonidos del Espectro por elemento.

Cada sonido original se separa en dos bandas: la grave (el cuerpo fantasmal: soplido, gemido)
se conserva, y la aguda (el chisporroteo eléctrico) se reemplaza por una capa del elemento que
sigue la MISMA envolvente en el tiempo. Así cada golpe, pulso y estallido suena en el mismo
instante que en el original y la animación sigue sincronizada. Mismo largo, 48 kHz, mono, 16 bits.
"""
import os, sys, wave, zlib
import numpy as np
from scipy import signal

SR = 48000
NOMBRES = ['Idle', 'Acecho', 'Retroceso', 'Amenaza', 'Toque_de_la_muerte', 'Paso_espectral', 'Orbe_de_tormenta',
           'Desvanecer', 'Aparecer', 'Impacto', 'Aturdido', 'Muerte', 'Disipado', 'Recomponerse', 'Drenaje_vital']

def leer(ruta):
    with wave.open(ruta) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)/32768
    return x

def escribir(ruta, x):
    y = np.clip(x, -1, 1)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y*32767).astype(np.int16).tobytes())

def lp(x, f, o=4): return signal.sosfiltfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=4): return signal.sosfiltfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=3): return signal.sosfiltfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x)

def envolvente(x, f=25):
    return np.sqrt(np.maximum(lp(x*x, f, 2), 0))

def unidad(x):
    r = np.sqrt(np.mean(x*x))
    return x/r if r > 1e-12 else x

def eventos(rnd, tasa, n):
    """Instantes (muestras) de un proceso de Poisson con tasa variable (eventos por segundo)."""
    p = np.clip(tasa/SR, 0, 1)
    return np.nonzero(rnd.random(n) < p)[0]

def ruido_lento(rnd, n, f):
    return unidad(lp(rnd.normal(size=n), f, 2))

def poner(dst, pos, onda):
    fin = min(len(dst), pos + len(onda))
    if fin > pos: dst[pos:fin] += onda[:fin-pos]

# ------------------------------------------------------------------ capas
def capa_fuego(n, env, rnd):
    t = np.arange(n)/SR
    rugido = bp(rnd.normal(size=n), 110, 900)*(0.6 + 0.4*np.tanh(ruido_lento(rnd, n, 9)))
    cruje = np.zeros(n)
    for p in eventos(rnd, 1.5 + 60*env**1.5, n):
        L = int(SR*rnd.uniform(0.002, 0.012)); tt = np.arange(L)/SR
        poner(cruje, p, rnd.normal(size=L)*np.exp(-tt/rnd.uniform(0.0015, 0.004))*rnd.uniform(0.3, 1.0))
    cruje = hp(cruje, 1400)
    soplo = hp(rnd.normal(size=n), 3200)*0.15*env
    return unidad(rugido)*0.8 + unidad(cruje)*1.2 + unidad(soplo)*0.15

def capa_agua(n, env, rnd):
    burb = np.zeros(n)
    for p in eventos(rnd, 3 + 34*env, n):
        d = rnd.uniform(0.025, 0.075); L = int(SR*d); tt = np.arange(L)/SR
        f0 = rnd.uniform(350, 1400); f = f0*(1 + rnd.uniform(0.3, 0.8)*tt/d)
        onda = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt/(d*0.35))*rnd.uniform(0.4, 1.0)
        poner(burb, p, onda)
    salpica = bp(rnd.normal(size=n), 300, 2600)*env**0.5
    gorgoteo = bp(rnd.normal(size=n), 140, 520)*(0.5 + 0.5*np.sin(2*np.pi*14*np.arange(n)/SR))
    return unidad(burb)*1.35 + unidad(salpica)*0.5 + unidad(gorgoteo)*0.3

def capa_hielo(n, env, rnd):
    tin = np.zeros(n)
    for p in eventos(rnd, 1.5 + 20*env, n):
        d = rnd.uniform(0.08, 0.3); L = int(SR*d*4); tt = np.arange(L)/SR
        f1 = rnd.uniform(2200, 6500); f2 = f1*rnd.uniform(1.5, 2.7)
        onda = (np.sin(2*np.pi*f1*tt) + 0.5*np.sin(2*np.pi*f2*tt))*np.exp(-tt/d)*rnd.uniform(0.3, 1.0)
        poner(tin, p, onda)
    cruje = np.zeros(n)
    for p in eventos(rnd, 30 + 320*env, n):
        L = int(SR*rnd.uniform(0.001, 0.003))
        poner(cruje, p, rnd.normal(size=L)*np.hanning(L)*rnd.uniform(0.2, 1.0))
    cruje = hp(cruje, 2500)
    viento = bp(rnd.normal(size=n), 500, 1800)
    return unidad(tin)*1.0 + unidad(cruje)*0.6 + unidad(viento)*0.25

def capa_naturaleza(n, env, rnd):
    roce = np.zeros(n)
    base = bp(rnd.normal(size=n), 1200, 6500)
    gran = np.zeros(n)
    for p in eventos(rnd, 12 + 130*env, n):
        L = int(SR*rnd.uniform(0.005, 0.025))
        poner(gran, p, np.hanning(L)*rnd.uniform(0.3, 1.0))
    roce = base*gran
    cruj = np.zeros(n)
    for p in eventos(rnd, 0.3 + 3.2*env, n):
        d = rnd.uniform(0.12, 0.4); L = int(SR*d)
        r0 = rnd.uniform(22, 60); r1 = r0*rnd.uniform(0.6, 1.6)
        fase = np.cumsum(np.linspace(r0, r1, L))/SR
        imp = (np.diff(np.floor(fase), prepend=0) > 0).astype(float)*np.hanning(L)
        fr = rnd.uniform(170, 430); k = np.arange(int(SR*0.02))/SR
        nucleo = np.sin(2*np.pi*fr*k)*np.exp(-k/0.006)
        poner(cruj, p, np.convolve(imp, nucleo)[:L]*rnd.uniform(0.5, 1.0))
    return unidad(roce)*1.0 + unidad(cruj)*0.8

def capa_luz(n, env, rnd):
    t = np.arange(n)/SR
    coro = np.zeros(n)
    for f in (220.0, 277.18, 329.63, 440.0, 554.37, 659.25):
        f = f*rnd.uniform(0.997, 1.003)
        vib = 1 + 0.004*np.sin(2*np.pi*rnd.uniform(4.5, 5.5)*t + rnd.uniform(0, 6))
        coro += np.sin(2*np.pi*np.cumsum(f*vib)/SR + rnd.uniform(0, 6))
    coro *= lp(env, 6, 2).clip(0)**0.8
    camp = np.zeros(n)
    for p in eventos(rnd, 0.6 + 6*env, n):
        f0 = rnd.uniform(880, 1760); d = rnd.uniform(0.4, 1.1); L = int(SR*d*3); tt = np.arange(L)/SR
        onda = sum(a*np.sin(2*np.pi*f0*r*tt)*np.exp(-tt/(d/r**0.5)) for r, a in ((1, 1), (2.76, 0.5), (5.4, 0.25), (8.93, 0.12)))
        poner(camp, p, onda*rnd.uniform(0.3, 0.9))
    chis = np.zeros(n)
    for p in eventos(rnd, 2 + 26*env, n):
        L = int(SR*rnd.uniform(0.02, 0.06)); tt = np.arange(L)/SR
        poner(chis, p, np.sin(2*np.pi*rnd.uniform(5000, 9000)*tt)*np.exp(-tt/0.012)*rnd.uniform(0.2, 0.8))
    return unidad(coro)*0.7 + unidad(camp)*0.8 + unidad(chis)*0.35

def golpes(env, minimo=0.15):
    d = np.diff(lp(env, 12, 2), prepend=0)
    umbral = np.percentile(d, 99.5)*0.5
    pos = []; ult = -10**9
    for i in np.nonzero((d > umbral) & (np.roll(d, 1) <= umbral))[0]:
        if i - ult > SR*minimo: pos.append(i); ult = i
    return pos

def capa_oscuridad(n, env, rnd):
    t = np.arange(n)/SR
    f = 52 + 12*ruido_lento(rnd, n, 3)
    fase = np.cumsum(f)/SR
    sierra = 2*(fase % 1) - 1
    grunido = np.tanh(lp(sierra, 520)*3.0)*(0.35 + 0.65*env)**0.7
    susurro = np.zeros(n); fuente = rnd.normal(size=n)
    for f1, f2 in ((600, 900), (1100, 1600), (2300, 3100)):
        susurro += bp(fuente, f1, f2, 2)
    silabas = np.clip(ruido_lento(rnd, n, 6), 0, None)
    susurro *= silabas*(0.3 + 0.7*env)
    golpe = np.zeros(n)
    for p in golpes(env):
        L = int(SR*0.35); tt = np.arange(L)/SR
        poner(golpe, p, np.sin(2*np.pi*(46 - 10*tt)*tt)*np.exp(-tt/0.12))
    chispa = np.zeros(n)
    for p in eventos(rnd, 2 + 18*env, n):
        L = int(SR*rnd.uniform(0.002, 0.008))
        poner(chispa, p, rnd.normal(size=L)*np.hanning(L)*rnd.uniform(0.2, 0.8))
    chispa = bp(chispa, 600, 4000)
    return unidad(grunido)*1.0 + unidad(susurro)*0.55 + unidad(golpe)*0.9 + unidad(chispa)*0.2

def capa_neutro(n, env, rnd):
    t = np.arange(n)/SR
    f = 330 + 70*ruido_lento(rnd, n, 0.8)
    f = f*(1 + 0.012*np.sin(2*np.pi*5.5*t))
    fase = np.cumsum(f)/SR
    lamento = (np.sin(2*np.pi*fase) + 0.25*np.sin(4*np.pi*fase))*lp(env, 5, 2).clip(0)
    aliento = np.zeros(n); fuente = rnd.normal(size=n)
    for f1, f2 in ((500, 900), (1300, 2100), (2600, 3400)):
        aliento += bp(fuente, f1, f2, 2)
    aliento *= (0.25 + 0.75*env)*(0.6 + 0.4*np.clip(ruido_lento(rnd, n, 3), -1, 1))
    return unidad(lamento)*0.6 + unidad(aliento)*0.8

CAPAS = {'Fuego': capa_fuego, 'Agua': capa_agua, 'Hielo': capa_hielo, 'Naturaleza': capa_naturaleza,
         'Luz': capa_luz, 'Oscuridad': capa_oscuridad, 'Sin_elemento': capa_neutro}
# cómo se trata la banda grave (el cuerpo del espectro) en cada elemento
GRAVE = {'Fuego': (1.0, None), 'Agua': (1.0, 650), 'Hielo': (0.9, None), 'Naturaleza': (1.0, None),
         'Luz': (0.8, None), 'Oscuridad': (1.15, 700), 'Sin_elemento': (1.0, None)}
MEZCLA = {'Fuego': 1.0, 'Agua': 0.9, 'Hielo': 0.85, 'Naturaleza': 0.9, 'Luz': 0.8, 'Oscuridad': 1.0, 'Sin_elemento': 0.7}

def convertir(x, elem, rnd):
    n = len(x)
    grave = lp(x, 1000)
    agudo = x - grave
    e_ag = envolvente(agudo)
    e_n = e_ag/max(e_ag.max(), 1e-9)
    g, corte = GRAVE[elem]
    cuerpo = (lp(grave, corte) if corte else grave)*g
    capa = CAPAS[elem](n, e_n, rnd)
    capa = unidad(capa)*e_ag*MEZCLA[elem]*1.6
    y = cuerpo + capa
    # mismo volumen (RMS) que el original y sin recortes
    r0 = np.sqrt(np.mean(x*x)); r1 = np.sqrt(np.mean(y*y))
    if r1 > 1e-9: y *= r0/r1
    pico = np.abs(y).max()
    lim = max(np.abs(x).max(), 0.5)*1.05
    if pico > lim:
        y = np.tanh(y/lim)*lim
    # sin chasquido al principio ni al final
    f = int(SR*0.004)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y

if __name__ == '__main__':
    # uso: python3 sonidos.py <carpeta audio original> <carpeta de salida> [Elemento ...]
    origen, salida = sys.argv[1], sys.argv[2]
    elems = sys.argv[3:] or list(CAPAS)
    for e in elems:
        dst = os.path.join(salida, e)
        os.makedirs(dst, exist_ok=True)
        for nm in NOMBRES:
            x = leer(f'{origen}/{nm}.wav')
            rnd = np.random.default_rng(zlib.crc32(f'{e}|{nm}'.encode()))
            y = convertir(x, e, rnd)
            escribir(f'{dst}/{nm}.wav', y)
        print(e, 'listo')
