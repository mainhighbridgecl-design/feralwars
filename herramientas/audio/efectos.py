"""Efectos de sonido de Gatos vs Perros (todos sintetizados, mono, .ogg).

Uso: python3 herramientas/audio/efectos.py [nombre ...]
Escribe juego/audio/efectos/<nombre>.ogg y juego/audio/efectos/indice.json.
"""
import json
import os
import sys
import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(__file__))
from sinte import *  # noqa

RAIZ = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, "juego", "audio", "efectos")
rng = np.random.default_rng(5)


# ------------------------------------------------------------------ piezas
def mix(*partes):
    """Suma señales de distinto largo (rellena con ceros)."""
    m = max(len(p) for p in partes)
    y = np.zeros(m)
    for p in partes:
        y[: len(p)] += p
    return y


def T(seg):
    n = int(seg * SR)
    return n, np.arange(n) / SR


def sen(fi):
    """Seno con frecuencia que varía (array)."""
    return np.sin(2 * np.pi * np.cumsum(fi) / SR)


def barrido(seg, f0, f1, curva=1.0):
    n, t = T(seg)
    u = (t / seg) ** curva
    return f0 * (f1 / f0) ** u


def soplido(seg, f0, f1, ancho=0.6, pico=0.4, semilla=None, curva=1.0):
    """Ruido filtrado con centro que se mueve (whoosh)."""
    n, t = T(seg)
    r = ruido(n, semilla)
    fc = barrido(seg, f0, f1, curva)
    out = np.zeros(n)
    bloque = 512
    zi = None
    for i in range(0, n, bloque):
        c = fc[min(i + bloque // 2, n - 1)]
        lo, hi = c * (1 - ancho / 2), min(c * (1 + ancho / 2), SR * 0.45)
        sos = signal.butter(2, [lo, hi], "band", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        out[i:i + bloque], zi = signal.sosfilt(sos, r[i:i + bloque], zi=zi)
    env = np.sin(np.pi * np.clip(t / seg, 0, 1) ** (np.log(0.5) / np.log(pico))) ** 2
    return out * env


def golpe_seco(f0=120, f1=55, seg=0.18, ruido_amt=0.6, brillo=2500):
    n, t = T(seg)
    x = sen(f1 + (f0 - f1) * np.exp(-t / 0.02)) * np.exp(-t / (seg / 3.5))
    x += ruido_amt * paso_bajo(ruido(n), brillo) * np.exp(-t / 0.015)
    return x


def metalico(f, seg=0.6, parciales=(1, 2.76, 5.4, 8.9, 13.3), dec=4.0):
    n, t = T(seg)
    x = np.zeros(n)
    for k, r in enumerate(parciales):
        if f * r < 18000:
            x += np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t * dec * (1 + k * 0.7)) / (1 + k * 0.6)
    return x * np.minimum(t / 0.001, 1)


def chispas(seg, cuantas, f0=3000, f1=9000, vol=0.3, semilla=None):
    r = np.random.default_rng(semilla)
    n, t = T(seg)
    x = np.zeros(n)
    for _ in range(cuantas):
        i = int(r.uniform(0, 0.85) * n)
        f = r.uniform(f0, f1)
        m = int(0.05 * SR)
        tt = np.arange(m) / SR
        s = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.012)
        k = min(m, n - i)
        x[i:i + k] += s[:k] * r.uniform(0.4, 1.0)
    return x * vol


def crepitar(seg, densidad=120, vol=0.5, semilla=None):
    r = np.random.default_rng(semilla)
    n, t = T(seg)
    x = np.zeros(n)
    for _ in range(int(densidad * seg)):
        i = int(r.uniform(0, 1) * (n - 200))
        m = int(r.uniform(0.001, 0.004) * SR)
        x[i:i + m] += ruido(m) * r.uniform(0.2, 1.0) * np.exp(-np.arange(m) / (m / 3))
    return paso_alto(x, 1500) * vol


def burbujas(seg, cuantas, f0=400, f1=1200, semilla=None):
    r = np.random.default_rng(semilla)
    n, t = T(seg)
    x = np.zeros(n)
    for _ in range(cuantas):
        i = int(r.uniform(0, 0.85) * n)
        f = r.uniform(f0, f1)
        m = int(0.07 * SR)
        tt = np.arange(m) / SR
        s = sen(f * (1 + 2.5 * tt / 0.07)) * np.exp(-tt / 0.02) * np.minimum(tt / 0.002, 1)
        k = min(m, n - i)
        x[i:i + k] += s[:k] * r.uniform(0.4, 1.0)
    return x


def voz(f_ini, f_fin, seg, vocales, vib=0.0, ronco=0.0, curva=1.0):
    """Voz caricaturesca: tono armónico filtrado por formantes que cambian."""
    n, t = T(seg)
    fi = barrido(seg, f_ini, f_fin, curva)
    if vib:
        fi = fi * (1 + vib * np.sin(2 * np.pi * 7 * t))
    ph = 2 * np.pi * np.cumsum(fi) / SR
    # fuente: diente de sierra suave
    src = sum(np.sin(k * ph) / k for k in range(1, 40))
    if ronco:
        src += ronco * ruido(n) * 2
    F = {"i": (300, 2300, 3000), "e": (500, 1900, 2600), "a": (800, 1250, 2600),
         "o": (500, 850, 2500), "u": (330, 800, 2300), "w": (280, 700, 2200)}
    out = np.zeros(n)
    bloque = 256
    pos = np.linspace(0, len(vocales) - 1, n)
    zis = [None, None, None]
    for i in range(0, n, bloque):
        p = pos[min(i, n - 1)]
        a, b = int(np.floor(p)), min(int(np.floor(p)) + 1, len(vocales) - 1)
        w = p - a
        fs = [F[vocales[a]][j] * (1 - w) + F[vocales[b]][j] * w for j in range(3)]
        seg_out = np.zeros(min(bloque, n - i))
        for j, (fc, g) in enumerate(zip(fs, (1.0, 0.6, 0.25))):
            sos = signal.butter(1, [fc * 0.8, min(fc * 1.25, SR * 0.45)], "band", fs=SR, output="sos")
            if zis[j] is None:
                zis[j] = np.zeros((sos.shape[0], 2))
            y, zis[j] = signal.sosfilt(sos, src[i:i + bloque], zi=zis[j])
            seg_out += y * g
        out[i:i + bloque] = seg_out
    env = np.minimum(t / 0.015, 1) * np.minimum((seg - t) / 0.05, 1)
    return out * np.clip(env, 0, 1)


def notas(lista, inst, b, vol=1.0):
    """[(midi|nombre, inicio en tiempos, dur)] -> mono."""
    largo = max(i + d for _, i, d in lista) * b + 2.5
    n = int(largo * SR)
    x = np.zeros(n)
    for m, i, d in lista:
        m = nota(m) if isinstance(m, str) else m
        s = inst(frec(m), d * b, 0.85)
        k = int(i * b * SR)
        x[k:k + len(s)] += s[: n - k]
    return x * vol


def sala(x, seg=0.8, mezcla=0.2, oscuro=0.5):
    if mezcla <= 0:
        return x
    ir = respuesta_sala(seg, oscuro, semilla=40)[0]
    y = signal.oaconvolve(x, ir)
    xx = np.zeros(len(y))
    xx[: len(x)] = x
    return xx + y * mezcla


def terminar(x, pico=0.89, cola_db=-60):
    """Recorta el silencio del final, pone fundido corto y normaliza el pico."""
    a = np.abs(x)
    umbral = np.max(a) * 10 ** (cola_db / 20)
    idx = np.nonzero(a > umbral)[0]
    fin = idx[-1] + 1 if len(idx) else len(x)
    x = x[:fin].copy()
    f = min(int(0.02 * SR), len(x))
    x[-f:] *= np.linspace(1, 0, f)
    x = x - np.mean(x[: min(len(x), 2000)]) * 0
    return x / (np.max(np.abs(x)) + 1e-9) * pico


# ------------------------------------------------------------------ catálogo
EF = {}
VOL = {}  # volumen relativo sugerido (dB) para el juego


def ef(nombre, db=0.0):
    def d(fn):
        EF[nombre] = fn
        VOL[nombre] = db
        return fn
    return d


# ---- interfaz
@ef("ui_clic", -6)
def _():
    n, t = T(0.06)
    return sen(barrido(0.06, 1500, 700)) * np.exp(-t / 0.015) + 0.2 * paso_alto(ruido(n), 3000) * np.exp(-t / 0.003)


@ef("ui_abrir", -6)
def _():
    return sala(notas([("C6", 0, .5), ("G6", .5, 1)], marimba, 0.08), 0.5, 0.15)


@ef("ui_cerrar", -6)
def _():
    return sala(notas([("G6", 0, .5), ("C6", .5, 1)], marimba, 0.08), 0.5, 0.15)


@ef("ui_confirmar", -5)
def _():
    return sala(notas([("C6", 0, 1), ("E6", 1, 1), ("G6", 2, 2)], campana, 0.07), 0.8, 0.2)


@ef("ui_error", -6)
def _():
    return notas([("A3", 0, 1), ("F3", 1.1, 1.5)], lambda f, d, v: chip(f, d, v, ancho=0.5), 0.09)


@ef("ui_punto", -4)
def _():
    x = notas([("E6", 0, 1), ("A6", 0.7, 1), ("E7", 1.4, 2)], campana, 0.06)
    return sala(x + np.pad(chispas(0.4, 8, semilla=1), (0, max(0, len(x) - int(0.4 * SR))))[: len(x)], 0.8, 0.2)


# ---- movimiento
for k in range(3):
    @ef(f"paso_pasto_{k + 1}", -14)
    def _(k=k):
        n, t = T(0.11)
        r = paso_banda(ruido(n, 100 + k), 700 + 200 * k, 4500)
        e = np.minimum(t / 0.006, 1) * np.exp(-t / 0.035)
        return mix(r * e, 0.4 * golpe_seco(90, 60, 0.08, 0.0))

    @ef(f"paso_piedra_{k + 1}", -14)
    def _(k=k):
        n, t = T(0.12)
        return mix(golpe_seco(160 + 30 * k, 80, 0.1, 0.9, 3500),
                   0.3 * paso_banda(ruido(n, 110 + k), 2000, 6000) * np.exp(-t / 0.01))

    @ef(f"paso_agua_{k + 1}", -13)
    def _(k=k):
        n, t = T(0.25)
        x = paso_banda(ruido(n, 120 + k), 900, 6000) * np.minimum(t / 0.01, 1) * np.exp(-t / 0.06)
        x += 0.5 * burbujas(0.25, 2, 500, 900, semilla=130 + k)
        return x


@ef("salto", -9)
def _():
    n, t = T(0.22)
    tono = sen(barrido(0.22, 260, 620, 0.7)) * np.sin(np.pi * t / 0.22) ** 2 * 0.35
    return tono + soplido(0.22, 600, 1800, 0.8, 0.3, semilla=2) * 1.2


@ef("aterrizar", -8)
def _():
    n, t = T(0.25)
    return golpe_seco(110, 45, 0.25, 0.8, 1200) + 0.3 * paso_banda(ruido(n, 3), 400, 2500) * np.exp(-t / 0.04)


@ef("chapuzon", -6)
def _():
    n, t = T(0.9)
    x = paso_banda(ruido(n, 4), 500, 7000) * np.minimum(t / 0.01, 1) * np.exp(-t / 0.15)
    x = mix(x, 0.6 * golpe_seco(90, 50, 0.3, 0.3))
    return sala(x + 0.7 * burbujas(0.9, 9, 350, 1000, semilla=5), 0.6, 0.15)


# ---- armas (blandir)
ARMAS = {
    # nombre: (seg, f0, f1, ancho, extra)
    "espada": (0.30, 1800, 650, 0.7, "anillo"),
    "garrote": (0.34, 900, 280, 0.9, None),
    "dagas": (0.15, 3200, 1600, 0.6, "anillo"),
    "punos": (0.13, 1400, 700, 0.9, None),
    "hacha": (0.30, 1300, 420, 0.8, None),
    "lanza": (0.20, 900, 2400, 0.6, None),
    "maza": (0.32, 1000, 300, 0.9, None),
    "piolet": (0.24, 1600, 600, 0.7, None),
    "hueso": (0.22, 1200, 500, 0.8, None),
}
for arma, (seg, f0, f1, ancho, extra) in ARMAS.items():
    @ef(f"blandir_{arma}", -6)
    def _(seg=seg, f0=f0, f1=f1, ancho=ancho, extra=extra, arma=arma):
        x = soplido(seg, f0, f1, ancho, 0.45, semilla=hash(arma) % 1000)
        if extra == "anillo":
            m = metalico(3200 if arma == "dagas" else 2100, seg + 0.3, dec=8) * 0.06
            x = np.pad(x, (0, len(m) - len(x))) + m
        return x * 1.6


@ef("disparo_arco", -5)
def _():
    n, t = T(0.5)
    cuerda = sen(np.full(n, 110.0)) * np.exp(-t / 0.08) * 0.5
    cuerda += sen(np.full(n, 220.0)) * np.exp(-t / 0.05) * 0.3
    tw = paso_bajo(ruido(n, 7), 3000) * np.exp(-t / 0.006) * 0.5
    zumbido = np.pad(soplido(0.3, 2500, 1200, 0.5, 0.2, semilla=8) * 0.8, (int(0.03 * SR), 0))[:n]
    return mix(cuerda + tw, zumbido)


@ef("disparo_ballesta", -5)
def _():
    # escopeta del Beagle (el id sigue siendo "ballesta"): estampido, retumbo y el clac-clac de la corredera
    n, t = T(0.75)
    estampido = paso_bajo(ruido(n, 9), 6000) * np.exp(-t / 0.012) * 1.0
    cuerpo = paso_bajo(ruido(n, 19), 900) * np.exp(-t / 0.09) * 0.9
    x = mix(estampido + cuerpo, golpe_seco(110, 38, 0.35, 0.5, 1800) * 1.1)
    x = sala(x, 0.9, 0.25, 0.6)
    for k, (dt, f) in enumerate(((0.42, 2600), (0.55, 2100))):          # la corredera atrás y adelante
        clac = paso_alto(ruido(int(0.05 * SR), 30 + k), 1500) * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.006) * 0.35
        clac = mix(clac, metalico(f, 0.12, dec=30) * 0.05)
        x = mix(x, np.pad(clac, (int(dt * SR), 0)))
    return x


@ef("disparo_pistola", -6)
def _():
    # Desert Eagle del Beagle: estampido seco y corto, con el clic metálico de la corredera
    n, t = T(0.45)
    estampido = paso_bajo(ruido(n, 41), 7000) * np.exp(-t / 0.008)
    cuerpo = paso_banda(ruido(n, 42), 300, 2500) * np.exp(-t / 0.045) * 0.8
    x = mix(estampido + cuerpo, golpe_seco(160, 60, 0.2, 0.4, 2500) * 0.8)
    x = sala(x, 0.6, 0.2, 0.5)
    clic = paso_alto(ruido(int(0.03 * SR), 43), 2500) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.004) * 0.25
    return mix(x, np.pad(clic, (int(0.09 * SR), 0)))


@ef("disparo_rifle", -4)
def _():
    # fusil de francotirador: estampido fuerte, retumbo largo que se va lejos y el cerrojo al final
    n, t = T(1.3)
    estampido = paso_bajo(ruido(n, 51), 8000) * np.exp(-t / 0.01) * 1.1
    retumbo = paso_bajo(ruido(n, 52), 500) * np.exp(-t / 0.35) * 0.9
    x = mix(estampido + retumbo, golpe_seco(90, 32, 0.5, 0.5, 1500) * 1.2)
    x = sala(x, 1.6, 0.35, 0.7)
    for k, dt in enumerate((0.85, 1.0)):                                   # cerrojo atrás y adelante
        c = paso_alto(ruido(int(0.04 * SR), 53 + k), 1800) * np.exp(-np.arange(int(0.04 * SR)) / SR / 0.005) * 0.3
        c = mix(c, metalico(2400 - 300 * k, 0.1, dec=35) * 0.05)
        x = mix(x, np.pad(c, (int(dt * SR), 0)))
    return x


@ef("cambio_arma", -8)
def _():
    # el arma del Beagle cambia de forma: piezas de metal que se deslizan y encajan
    n, t = T(0.5)
    desliza = paso_banda(ruido(n, 61), 1500, 5000) * np.sin(np.pi * np.clip(t / 0.25, 0, 1)) * (t < 0.25) * 0.35
    x = desliza
    for k, dt in enumerate((0.08, 0.2, 0.3)):
        c = paso_alto(ruido(int(0.03 * SR), 62 + k), 2000) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.004) * 0.35
        c = mix(c, metalico(1800 + 500 * k, 0.15, dec=25) * 0.08)
        x = mix(x, np.pad(c, (int(dt * SR), 0)))
    return x


@ef("lanzar_magia", -6)
def _():
    n, t = T(0.6)
    fi = barrido(0.6, 300, 1400, 0.6)
    x = (sen(fi) + 0.5 * sen(fi * 1.5) + 0.3 * sen(fi * 2.01)) * np.sin(np.pi * t / 0.6) ** 2 * 0.3
    x += soplido(0.6, 800, 4000, 0.6, 0.5, semilla=11) * 0.8 + chispas(0.6, 10, semilla=12) * 0.7
    return sala(x, 0.8, 0.25)


@ef("lanzar_totem", -6)
def _():
    x = golpe_seco(150, 70, 0.3, 0.4) * 0.8
    c = notas([("D6", 0, 1), ("A6", 0.6, 1.5)], campana, 0.08) * 0.6
    return sala(np.pad(x, (0, len(c) - len(x))) + c, 0.8, 0.25)


@ef("lanzar_hueso", -6)
def _():
    n, t = T(0.35)
    giro = soplido(0.35, 900, 900, 0.8, 0.5, semilla=13) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t))
    return giro * 1.4


# ---- impactos
@ef("impacto", -4)
def _():
    return golpe_seco(140, 60, 0.18, 0.7, 3000)


@ef("impacto_corte", -4)
def _():
    n, t = T(0.22)
    x = golpe_seco(160, 70, 0.15, 0.4)
    x = np.pad(x, (0, n - len(x)))
    x += paso_alto(ruido(n, 14), 3000) * np.exp(-t / 0.03) * 0.7
    return x


@ef("impacto_contundente", -3)
def _():
    n, t = T(0.35)
    x = golpe_seco(110, 40, 0.35, 0.9, 1800)
    x += crepitar(0.35, 80, 0.4, semilla=15)[: len(x)] * np.exp(-t / 0.08)
    return x


@ef("impacto_critico", -2)
def _():
    n, t = T(0.7)
    x = np.pad(golpe_seco(160, 45, 0.3, 1.0, 4000), (0, n - int(0.3 * SR)))
    x += metalico(1760, 0.7, dec=3) * 0.35
    x += np.pad(chispas(0.5, 12, 4000, 10000, 0.6, semilla=16), (0, n - int(0.5 * SR)))
    return sala(x, 0.6, 0.2)


@ef("impacto_flecha", -5)
def _():
    n, t = T(0.2)
    x = golpe_seco(300, 180, 0.12, 0.6, 4000)
    return np.pad(x, (0, n - len(x))) + sen(np.full(n, 520.0)) * np.exp(-t / 0.04) * 0.2


@ef("impacto_magia", -4)
def _():
    n, t = T(0.5)
    x = np.pad(golpe_seco(200, 90, 0.15, 0.3), (0, n - int(0.15 * SR)))
    x += chispas(0.5, 14, 2500, 8000, 0.8, semilla=17)
    x += sen(barrido(0.5, 1200, 400)) * np.exp(-t / 0.1) * 0.3
    return sala(x, 0.7, 0.25)


@ef("bloqueo", -4)
def _():
    n, t = T(0.6)
    x = metalico(620, 0.6, (1, 2.32, 4.25, 6.63, 9.38), dec=5) * 0.8
    x += paso_alto(ruido(n, 18), 2000) * np.exp(-t / 0.01) * 0.6
    return x


@ef("fallo", -8)
def _():
    return soplido(0.2, 2000, 900, 0.7, 0.4, semilla=19)


# ---- personajes
@ef("gato_herido", -4)
def _():
    return voz(720, 520, 0.28, "iea", vib=0.02)


@ef("perro_herido", -4)
def _():
    return voz(900, 520, 0.18, "iu", curva=0.6)


@ef("gato_ko", -3)
def _():
    return sala(voz(650, 330, 0.8, "eaou", vib=0.025, curva=1.4), 0.6, 0.15)


@ef("perro_ko", -3)
def _():
    x = np.concatenate([voz(800, 600, 0.25, "iu"), np.zeros(int(0.05 * SR)), voz(700, 380, 0.55, "iuw", vib=0.03)])
    return sala(x, 0.6, 0.15)


@ef("maullido", -3)
def _():
    return sala(_maullar(0.6), 0.5, 0.12)


def _maullar(seg):
    # contorno subida-bajada: dividimos en dos tramos
    a = voz(500, 760, seg * 0.45, "ia", vib=0.01)
    b = voz(760, 430, seg * 0.55, "aou", vib=0.02)
    f = int(0.01 * SR)
    a[-f:] *= np.linspace(1, 0.6, f)
    b[:f] *= np.linspace(0.6, 1, f)
    return np.concatenate([a, b])


@ef("ladrido", -3)
def _():
    def guau(f):
        x = voz(f * 1.15, f * 0.8, 0.16, "wa", ronco=0.08, curva=0.5)
        return x
    x = np.concatenate([guau(420), np.zeros(int(0.09 * SR)), guau(450)])
    return sala(x, 0.5, 0.12)


# ---- monstruos
@ef("monstruo_herido", -5)
def _():
    return voz(170, 120, 0.22, "ao", ronco=0.15)


@ef("monstruo_alerta", -5)
def _():
    return notas([("A5", 0, .6), ("E6", .6, 1)], lambda f, d, v: chip(f, d, v, ancho=0.3), 0.07)


@ef("monstruo_muere", -3)
def _():
    n, t = T(0.9)
    tono = sen(barrido(0.5, 700, 160, 0.8)) * np.exp(-t[: int(0.5 * SR)] / 0.18) * 0.5
    poof = paso_banda(ruido(n, 22), 300, 3000) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.18)
    x = poof + np.pad(tono, (0, n - len(tono)))
    x[int(0.25 * SR):] += chispas(0.65, 10, 3000, 8000, 0.5, semilla=23)[: n - int(0.25 * SR)]
    return sala(x, 0.7, 0.2)


@ef("jefe_rugido", -1)
def _():
    n, t = T(1.5)
    x = voz(110, 80, 1.5, "aaou", vib=0.06, ronco=0.6, curva=1.2)
    x += paso_bajo(ruido(n, 24), 600) * np.sin(np.pi * t / 1.5) * 0.5
    return sala(x, 1.2, 0.25)


# ---- minijefes de las monturas (lince, lobo y jabalí salvajes)
@ef("lince_rugido", -3)
def _():
    n, t = T(0.75)
    x = voz(260, 150, 0.75, "eaa", vib=0.04, ronco=0.45, curva=0.7)
    x += paso_banda(ruido(n, 81), 900, 4200) * np.exp(-t / 0.25) * 0.35   # bufido de gato grande
    return sala(x, 0.7, 0.18)


@ef("lobo_aullido", -2)
def _():
    a = voz(240, 420, 0.5, "uo", vib=0.015, ronco=0.05, curva=0.6)
    b = voz(420, 400, 0.9, "ooa", vib=0.03, ronco=0.05)
    c = voz(400, 210, 0.6, "aou", vib=0.04, ronco=0.08, curva=1.4)
    f = int(0.02 * SR)
    for x0, x1 in ((a, b), (b, c)):
        x0[-f:] *= np.linspace(1, 0.7, f)
        x1[:f] *= np.linspace(0.7, 1, f)
    return sala(np.concatenate([a, b, c]), 1.6, 0.35)


@ef("jabali_bufido", -3)
def _():
    def gru(f, seg, sem):
        n, t = T(seg)
        x = voz(f, f * 0.7, seg, "oa", ronco=0.7, curva=0.6)
        return x + paso_bajo(ruido(n, sem), 500) * np.sin(np.pi * t / seg) * 0.6
    x = np.concatenate([gru(95, 0.22, 82), np.zeros(int(0.06 * SR)), gru(85, 0.4, 83)])
    return sala(x, 0.6, 0.15)


# ---- monturas (juego3d/jugador/montura.gd): el ruido que hacen cada tanto, tranquilas, y el aleteo del dragón
@ef("montura_lince", -8)
def _():
    n, t = T(0.9)
    ron = sen(np.full(n, 24.0)) * 0.5 + 0.5                          # ronroneo: un zumbido que late
    x = paso_banda(ruido(n, 91), 80, 700) * (0.35 + 0.65 * ron) * np.sin(np.pi * t / 0.9) ** 0.6
    return sala(x * 0.9, 0.5, 0.12)


@ef("montura_lobo", -8)
def _():
    a = voz(380, 460, 0.28, "iu", vib=0.03, ronco=0.05, curva=0.7)        # gemidito
    n, t = T(0.35)
    b = paso_banda(ruido(n, 92), 300, 2400) * np.exp(-t / 0.12) * 0.7    # resoplido
    return sala(np.concatenate([a, np.zeros(int(0.08 * SR)), b]), 0.6, 0.15)


@ef("montura_jabali", -7)
def _():
    def gru(f, seg, sem):
        n, t = T(seg)
        x = voz(f, f * 0.85, seg, "o", ronco=0.8, curva=0.6)
        return x + paso_bajo(ruido(n, sem), 420) * np.sin(np.pi * t / seg) * 0.5
    x = np.concatenate([gru(120, 0.12, 93), np.zeros(int(0.05 * SR)), gru(110, 0.12, 94),
                        np.zeros(int(0.05 * SR)), gru(100, 0.2, 95)])                       # oink oink grave
    return sala(x, 0.5, 0.12)


@ef("montura_dragon", -6)
def _():
    n, t = T(1.3)
    x = voz(70, 55, 1.3, "oou", vib=0.05, ronco=0.75, curva=1.1)            # gruñido hondo
    x += paso_bajo(ruido(n, 96), 300) * np.sin(np.pi * t / 1.3) * 0.5
    x += soplido(1.3, 400, 1800, 0.8, 0.5, semilla=97) * np.clip((t - 0.7) / 0.6, 0, 1) * 0.5   # bocanada de humo
    return sala(x, 1.0, 0.25)


# ---- minijefes vivos (juego3d/combate/vida_animal.gd): cada tanto hacen su ruido

@ef("animal_lince", -8)
def _():
    a = voz(520, 300, 0.45, "ia", vib=0.04, ronco=0.35, curva=0.8)          # bufido de gato montés
    n, t = T(0.3)
    b = paso_banda(ruido(n, 201), 1500, 6000) * np.exp(-t / 0.1) * 0.8     # fff
    return sala(np.concatenate([b, a]), 0.5, 0.15)


@ef("animal_lobo", -8)
def _():
    return sala(voz(330, 520, 1.1, "ouu", vib=0.03, ronco=0.08, curva=0.5), 1.0, 0.3)   # aullido corto


@ef("animal_jabali", -7)
def _():
    n, t = T(0.5)
    x = voz(115, 90, 0.5, "o", ronco=0.85, curva=0.6) + paso_bajo(ruido(n, 202), 400) * np.sin(np.pi * t / 0.5) * 0.6
    return sala(x, 0.5, 0.12)


@ef("animal_aguila", -9)
def _():
    def chillido(f, seg):
        return voz(f, f * 0.7, seg, "ii", vib=0.08, ronco=0.25, curva=0.4)
    x = np.concatenate([chillido(2100, 0.55), np.zeros(int(0.06 * SR)), chillido(1900, 0.22), np.zeros(int(0.05 * SR)),
                        chillido(1800, 0.18)])                                 # kiiiii-ki-ki de rapaz
    return sala(x, 1.4, 0.3)


@ef("animal_hiena", -8)
def _():
    partes = []
    for i in range(7):                                                        # la risa: jijiji que sube y se quiebra
        f = 520 + i * 45 + (60 if i % 2 else 0)
        partes += [voz(f, f * 1.15, 0.11, "i", vib=0.0, ronco=0.3, curva=1.0), np.zeros(int(0.045 * SR))]
    return sala(np.concatenate(partes), 0.7, 0.2)


@ef("animal_armadillo", -8)
def _():
    sn = []
    for k in range(3):                                                        # olfatea: snf snf snf
        n, t = T(0.09)
        sn += [paso_banda(ruido(n, 203 + k), 600, 3200) * np.sin(np.pi * t / 0.09), np.zeros(int(0.06 * SR))]
    n, t = T(0.35)
    golpe = paso_bajo(ruido(n, 207), 220) * np.exp(-t / 0.06) * 1.2            # las placas chocan
    return sala(np.concatenate(sn + [golpe]), 0.4, 0.1)


@ef("animal_cangrejo", -9)
def _():
    out = []
    for k in range(5):                                                        # clac-clac de la tenaza y burbujas
        n, t = T(0.05)
        out += [paso_banda(ruido(n, 210 + k), 1800, 7000) * np.exp(-t / 0.008) * 1.3, np.zeros(int((0.07 + 0.03 * (k % 2)) * SR))]
    for k in range(4):
        out += [voz(700 + k * 140, 1100 + k * 160, 0.05, "u", curva=0.5) * 0.4, np.zeros(int(0.04 * SR))]
    return sala(np.concatenate(out), 0.6, 0.2)


@ef("animal_pantera", -7)
def _():
    n, t = T(1.1)
    x = voz(95, 70, 1.1, "aao", vib=0.06, ronco=0.9, curva=0.9)              # gruñido grave que retumba
    x += paso_bajo(ruido(n, 215), 260) * np.sin(np.pi * t / 1.1) * 0.55
    return sala(x, 0.9, 0.2)


# ---- pose ociosa (juego3d/astra/esqueleto.gd): el gato se lame, el perro se rasca, se sacude y olfatea

@ef("gato_lamer", -12)
def _():
    out = []
    for k in range(3):                                                        # tres lamidas húmedas cortas
        n, t = T(0.11)
        x = paso_banda(ruido(n, 301 + k), 900, 4200) * np.sin(np.pi * t / 0.11) ** 2
        x *= 0.6 + 0.4 * np.sin(2 * np.pi * 38 * t)                           # el chasquido de la lengua
        out += [x, np.zeros(int(0.08 * SR))]
    return sala(np.concatenate(out), 0.3, 0.08)


@ef("perro_rascar", -12)
def _():
    n, t = T(0.9)
    golpes = (np.sin(2 * np.pi * 13 * t) > 0.55).astype(float)                # la pata contra el pelo, rapidito
    x = paso_banda(ruido(n, 310), 500, 3000) * golpes * np.sin(np.pi * t / 0.9) ** 0.5
    x += paso_bajo(ruido(n, 311), 180) * golpes * 0.5
    return sala(x, 0.3, 0.08)


@ef("perro_sacudir", -10)
def _():
    n, t = T(1.2)
    x = paso_banda(ruido(n, 320), 300, 2600) * (0.5 + 0.5 * np.sin(2 * np.pi * 15 * t)) * np.sin(np.pi * t / 1.2)
    x += paso_bajo(ruido(n, 321), 220) * np.abs(np.sin(2 * np.pi * 7.5 * t)) * np.sin(np.pi * t / 1.2) * 0.6   # orejas que aletean
    return sala(x, 0.4, 0.1)


@ef("perro_olfatear", -12)
def _():
    out = []
    for k in range(4):                                                        # snif snif snif snif
        n, t = T(0.07)
        out += [paso_banda(ruido(n, 330 + k), 1200, 5000) * np.sin(np.pi * t / 0.07), np.zeros(int(0.05 * SR))]
    return sala(np.concatenate(out), 0.25, 0.06)


@ef("aleteo", -11)
def _():
    n, t = T(0.32)
    x = soplido(0.32, 900, 180, 0.9, 0.3, semilla=98) * np.sin(np.pi * t / 0.32) ** 1.5
    x += paso_bajo(ruido(n, 99), 160) * np.exp(-t / 0.08) * 0.6        # golpe de aire grave
    return x


@ef("jefe_aparece", -2)
def _():
    x = notas([("D3", 0, 1), ("Ab3", 1, 1), ("D3", 2, 3)], lambda f, d, v: metal(f, d, v), 0.22)
    tp = np.zeros(len(x))
    for k in range(3):
        s = timpani(73, 0.9)
        i = int(k * 0.22 * SR)
        tp[i:i + len(s)] += s[: len(tp) - i]
    return sala(x + tp, 1.5, 0.3)


# ---- habilidades por elemento (icono de la habilidad)
@ef("hab_fuego", -3)
def _():
    n, t = T(0.9)
    x = soplido(0.9, 400, 1800, 0.9, 0.3, semilla=30) * 1.4
    x += crepitar(0.9, 160, 0.5, semilla=31) * np.exp(-t / 0.5)
    x += paso_bajo(ruido(n, 32), 250) * np.sin(np.pi * t / 0.9) * 0.8
    return sala(x, 0.8, 0.2)


@ef("hab_hielo", -3)
def _():
    n, t = T(1.0)
    x = np.zeros(n)
    for k, f in enumerate((2093, 2637, 3136, 3951, 4699)):
        m = metalico(f, 0.8, (1, 2.4, 4.1), dec=4) * 0.25
        i = int(k * 0.05 * SR)
        x[i:i + len(m)] += m[: n - i]
    x += np.pad(crepitar(0.4, 300, 0.6, semilla=33), (0, n - int(0.4 * SR)))
    x += soplido(1.0, 3000, 6000, 0.6, 0.2, semilla=34) * 0.4
    return sala(x, 1.2, 0.3)


@ef("hab_electricidad", -3)
def _():
    n, t = T(0.7)
    zum = paso_banda(ruido(n, 35), 1500, 9000) * (rng.uniform(0, 1, n // 300 + 1).repeat(300)[:n] > 0.45)
    zum *= np.exp(-t / 0.3)
    tono = sen(barrido(0.7, 2400, 300, 0.5)) * np.exp(-t / 0.2) * 0.4
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * np.exp(-t / 0.25) * 0.15
    return sala(zum + tono + paso_bajo(buzz, 3000), 0.6, 0.2)


@ef("hab_tierra", -2)
def _():
    n, t = T(1.0)
    x = paso_bajo(ruido(n, 36), 180) * np.exp(-t / 0.35) * 3
    x += np.pad(golpe_seco(90, 35, 0.5, 1.0, 900), (0, n - int(0.5 * SR))) * 1.2
    x += crepitar(1.0, 90, 0.6, semilla=37) * np.exp(-t / 0.4)
    return x


@ef("hab_agua", -3)
def _():
    n, t = T(0.9)
    x = paso_banda(ruido(n, 38), 600, 6000) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.2) * 0.9
    x += burbujas(0.9, 14, 300, 1300, semilla=39) * 0.7
    x += soplido(0.9, 500, 1500, 0.9, 0.3, semilla=40) * 0.6
    return sala(x, 0.8, 0.2)


@ef("hab_viento", -4)
def _():
    n, t = T(1.0)
    return sala(soplido(1.0, 400, 2400, 0.7, 0.4, semilla=41) * 1.3 + soplido(1.0, 1200, 600, 0.4, 0.6, semilla=42) * 0.6, 0.8, 0.2)


@ef("hab_sombra", -3)
def _():
    n, t = T(1.0)
    x = soplido(1.0, 2500, 250, 0.8, 0.85, semilla=43) * 1.2
    for c in (-30, 0, 25):
        x += sen(np.full(n, 82.4 * 2 ** (c / 1200))) * np.sin(np.pi * t / 1.0) ** 2 * 0.25
    return sala(x, 1.4, 0.35, oscuro=0.8)


@ef("hab_luz", -3)
def _():
    x = notas([("C6", 0, 2), ("E6", .5, 2), ("G6", 1, 2), ("C7", 1.5, 3)], campana, 0.06)
    n = len(x)
    x += np.pad(soplido(0.6, 1500, 6000, 0.5, 0.3, semilla=44) * 0.5, (0, n - int(0.6 * SR)))
    x += np.pad(chispas(0.8, 16, 4000, 11000, 0.5, semilla=45), (0, n - int(0.8 * SR)))
    return sala(x, 1.4, 0.3)


@ef("hab_veneno", -3)
def _():
    n, t = T(1.0)
    x = burbujas(1.0, 16, 150, 450, semilla=46) * 1.0
    x += paso_banda(ruido(n, 47), 3000, 9000) * np.minimum(t / 0.05, 1) * np.exp(-t / 0.3) * 0.4
    return sala(paso_bajo(x, 4000), 0.7, 0.2)


@ef("hab_naturaleza", -3)
def _():
    x = notas([("G5", 0, 1.5), ("B5", 0.5, 1.5), ("D6", 1, 1.5), ("G6", 1.5, 2)], punteo, 0.08)
    n = len(x)
    hojas = paso_banda(ruido(n, 48), 2000, 7000) * (rng.uniform(0, 1, n // 400 + 1).repeat(400)[:n] ** 3)
    hojas *= np.exp(-np.arange(n) / SR / 0.4) * 0.6
    return sala(x + hojas, 1.0, 0.25)


@ef("hab_escudo", -3)
def _():
    n, t = T(1.0)
    x = metalico(440, 1.0, (1, 2.0, 3.0, 4.2), dec=2) * 0.6
    fi = barrido(1.0, 200, 500, 0.5)
    x += (sen(fi) + 0.5 * sen(fi * 2)) * np.sin(np.pi * np.clip(t / 0.8, 0, 1)) ** 2 * 0.3
    return sala(x, 1.0, 0.3)


@ef("hab_garras", -3)
def _():
    n, t = T(0.45)
    x = np.zeros(n)
    for k in range(3):
        s = soplido(0.12, 4500, 2200, 0.5, 0.3, semilla=50 + k) + paso_alto(ruido(int(0.12 * SR), 53 + k), 4000) * np.exp(-np.arange(int(0.12 * SR)) / SR / 0.02) * 0.5
        i = int(k * 0.1 * SR)
        x[i:i + len(s)] += s[: n - i]
    return x * 1.2


@ef("hab_flecha", -3)
def _():
    x = EF["disparo_arco"]()
    y = np.pad(x, (0, int(0.12 * SR))) + np.pad(x, (int(0.12 * SR), 0)) * 0.7
    return y


@ef("hab_hueso", -3)
def _():
    n, t = T(0.5)
    x = soplido(0.5, 900, 900, 0.8, 0.5, semilla=56) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * 1.4
    m = marimba(frec(nota("E5")), 0.2, 0.8) * 0.4
    x[int(0.35 * SR):] += m[: n - int(0.35 * SR)]
    return x


@ef("hab_aturdido", -6)
def _():
    return sala(notas([("E7", 0, .5), ("C7", .5, .5), ("E7", 1, .5), ("C7", 1.5, 1)], campana, 0.08), 0.6, 0.2)


@ef("hab_curar", -4)
def _():
    x = notas([("C5", 0, 2), ("E5", .4, 2), ("G5", .8, 2), ("C6", 1.2, 2), ("E6", 1.6, 2.5)], punteo, 0.07)
    n = len(x)
    x += np.pad(chispas(1.0, 14, 3000, 9000, 0.4, semilla=57), (0, n - SR))
    return sala(x, 1.4, 0.35)


@ef("hab_mejora", -4)
def _():
    n, t = T(0.9)
    fi = barrido(0.9, 220, 880, 0.8)
    x = (sen(fi) + 0.5 * sen(fi * 1.5) + 0.3 * sen(fi * 2)) * np.sin(np.pi * t / 0.9) ** 0.5 * np.exp(-t / 0.7) * 0.4
    x += soplido(0.9, 500, 3500, 0.6, 0.7, semilla=58) * 0.6
    return sala(x, 0.9, 0.25)


@ef("hab_invocar", -3)
def _():
    n, t = T(1.1)
    fi = barrido(1.1, 300, 1200, 0.7) * (1 + 0.1 * np.sin(2 * np.pi * 9 * t))
    x = sen(fi) * np.sin(np.pi * t / 1.1) ** 2 * 0.35
    x += soplido(1.1, 300, 2000, 0.8, 0.7, semilla=59) * 0.8
    g = golpe_seco(300, 150, 0.2, 0.5)[: n - int(0.85 * SR)] * 0.7
    x[int(0.85 * SR):int(0.85 * SR) + len(g)] += g
    return sala(x, 1.0, 0.3)


@ef("hab_carrera", -4)
def _():
    return soplido(0.35, 600, 3000, 0.8, 0.25, semilla=60) * 1.4


@ef("hab_trampa", -4)
def _():
    n, t = T(0.35)
    x = paso_alto(ruido(n, 61), 1500) * np.exp(-t / 0.005)
    x += metalico(1400, 0.35, (1, 2.7, 5.1), dec=10) * 0.5
    i = int(0.09 * SR)
    x[i:] += (paso_alto(ruido(n - i, 62), 1500) * np.exp(-np.arange(n - i) / SR / 0.004))
    return x


@ef("hab_cargar", -6)
def _():
    n, t = T(0.6)
    fi = barrido(0.6, 200, 700, 0.8)
    x = (sen(fi) + 0.4 * sen(fi * 2)) * np.minimum(t / 0.5, 1) ** 2 * 0.35
    return x + soplido(0.6, 300, 1500, 0.6, 0.9, semilla=63) * 0.6


# ---- botín, progreso y jingles
@ef("botin_caer", -6)
def _():
    n, t = T(0.3)
    x = golpe_seco(500, 300, 0.1, 0.3) * 0.5
    return np.pad(x, (0, n - len(x))) + marimba(frec(nota("A5")), 0.1, 0.7)[:n] * 0.6


@ef("botin_recoger", -5)
def _():
    return sala(notas([("E6", 0, .7), ("B6", .5, 1.5)], campana, 0.07), 0.6, 0.15)


@ef("botin_epico", -3)
def _():
    x = notas([("A5", 0, 1), ("C#6", .5, 1), ("E6", 1, 1), ("A6", 1.5, 2.5)], campana, 0.08)
    n = len(x)
    x += np.pad(chispas(1.0, 18, 3000, 10000, 0.45, semilla=64), (0, n - SR))
    return sala(x, 1.2, 0.3)


@ef("botin_legendario", -1)
def _():
    b = 0.11
    lista = [("C5", 0, 1), ("E5", 1, 1), ("G5", 2, 1), ("C6", 3, 3), ("D6", 6, 1), ("E6", 7, 6)]
    x = notas(lista, metal, b) * 0.8
    x2 = notas([(m, i, d) for m, i, d in lista], campana, b) * 0.5
    co = notas([("C4", 3, 10), ("E4", 3, 10), ("G4", 3, 10)], coro, b) * 0.5
    m = max(len(x), len(x2), len(co))
    y = np.zeros(m)
    for s in (x, x2, co):
        y[: len(s)] += s
    y += np.pad(chispas(1.6, 30, 3000, 11000, 0.4, semilla=65), (0, m - int(1.6 * SR)))
    return sala(y, 1.8, 0.35)


@ef("equipar", -4)
def _():
    n, t = T(0.6)
    x = metalico(880, 0.6, (1, 2.3, 4.1, 6.2), dec=6) * 0.6
    x += np.pad(golpe_seco(240, 140, 0.12, 0.6), (0, n - int(0.12 * SR))) * 0.6
    return sala(x, 0.6, 0.15)


@ef("moneda", -6)
def _():
    return notas([("B6", 0, .5), ("E7", .5, 2)], lambda f, d, v: chip(f, d, v, ancho=0.5), 0.07)


@ef("subir_nivel", -1)
def _():
    b = 0.12
    lista = [("G4", 0, 1), ("C5", 1, 1), ("E5", 2, 1), ("G5", 3, 2), ("E5", 5, 1), ("G5", 6, 1),
             ("C6", 7, 6)]
    x = notas(lista, metal, b)
    ac = notas([("C4", 7, 8), ("E4", 7, 8), ("G4", 7, 8), ("C5", 7, 8)], cuerdas, b) * 0.9
    cam = notas([("C7", 7, 4), ("G6", 8, 4), ("E7", 9, 4)], campana, b) * 0.4
    m = max(len(x), len(ac), len(cam))
    y = np.zeros(m)
    for s in (x, ac, cam):
        y[: len(s)] += s
    tp = timpani(65, 0.9)
    i = int(7 * b * SR)
    y[i:i + len(tp)] += tp[: m - i] * 0.6
    ch = np.pad(chispas(1.2, 20, 3000, 10000, 0.3, semilla=66), (int(7 * b * SR), 0))[:m]
    y[: len(ch)] += ch
    return sala(y, 1.6, 0.3)


@ef("habilidad_nueva", -3)
def _():
    x = notas([("D6", 0, 1), ("F#6", .5, 1), ("A6", 1, 1), ("D7", 1.5, 3)], campana, 0.07)
    return sala(x, 1.2, 0.3)


@ef("ko_jugador", -3)
def _():
    lista = [("G4", 0, 1), ("F#4", 1, 1), ("F4", 2, 1), ("E4", 3, 4)]
    return sala(notas(lista, clarinete, 0.22), 1.4, 0.3)


@ef("reaparecer", -4)
def _():
    n, t = T(1.2)
    x = notas([("C5", 0, 1), ("G5", 1, 1), ("C6", 2, 1), ("E6", 3, 1), ("G6", 4, 3)], campana, 0.08)
    k = min(n, len(x))
    x[:k] += soplido(1.2, 300, 4000, 0.6, 0.6, semilla=67)[:k] * 0.5
    return sala(x, 1.2, 0.3)


@ef("victoria_jefe", 0)
def _():
    b = 0.15
    lista = [("C5", 0, 1), ("C5", 1, .5), ("C5", 1.5, .5), ("C5", 2, 2), ("Ab4", 4, 2), ("Bb4", 6, 2),
             ("C5", 8, 1.5), ("Bb4", 9.5, .5), ("C5", 10, 6)]
    x = notas(lista, metal, b)
    ac = notas([("C4", 10, 8), ("E4", 10, 8), ("G4", 10, 8)], cuerdas, b)
    m = max(len(x), len(ac))
    y = np.zeros(m)
    y[: len(x)] += x
    y[: len(ac)] += ac
    for k, tb in enumerate((0, 4, 6, 8, 10)):
        tp = timpani(65 if k != 1 else 52, 0.8)
        i = int(tb * b * SR)
        y[i:i + len(tp)] += tp[: m - i] * 0.6
    c = crash(0.7)
    i = int(10 * b * SR)
    y[i:i + len(c)] += c[: m - i]
    return sala(y, 1.8, 0.3)


# ---- monstruos de la Sombra (c_sombra, dic 2026; juego3d/combate/vida_sombra.gd)
@ef("sombra_nube", -8)
def _():
    """Lunito: un 'uuuh' dormilón y tierno que sube y baja, con estrellitas."""
    x = voz(520, 380, 0.55, "uwu", vib=0.03, curva=0.7) * 0.8
    x = mix(x, chispas(0.6, 6, 5000, 9000, 0.25, semilla=301))
    return sala(x, 0.6, 0.2)


@ef("sombra_nube_muere", -6)
def _():
    """Lunito al morir: bostezo que baja y se apaga en polvo de estrellas."""
    x = voz(480, 180, 0.9, "aou", vib=0.02, curva=1.4) * 0.8
    x = mix(x, chispas(1.2, 14, 3000, 10000, 0.35, semilla=302))
    return sala(x, 1.0, 0.3)


@ef("sombra_chillido", -5)
def _():
    """Sombrajo: chillido agudo y áspero de diablillo, en tres golpes."""
    partes = []
    for k, (f0, f1) in enumerate(((1400, 2200), (1900, 1200), (2300, 900))):
        v = voz(f0, f1, 0.14, "iai", ronco=0.5)
        partes.append(np.pad(v, (int(k * 0.11 * SR), 0)))
    x = mix(mix(*partes), crepitar(0.4, 200, 0.2, semilla=303))
    return sala(x, 0.5, 0.15, oscuro=0.6)


@ef("sombra_rezo", -6)
def _():
    """Heraldo: rezo grave en coro, como un canto al revés, con un zumbido."""
    n, t = T(2.2)
    x = coro(65.4, 2.2, 0.7, vocal="o") + coro(98.0, 2.2, 0.5, vocal="u") * 0.7 + coro(61.7, 2.2, 0.5, vocal="o") * 0.5
    x = x[:n] if len(x) >= n else np.pad(x, (0, n - len(x)))
    x = x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t) ** 2)
    x += soplido(2.2, 300, 120, 0.6, 0.3, semilla=304) * 0.3
    return sala(x, 2.0, 0.45, oscuro=0.85)


@ef("sombra_susurro", -7)
def _():
    """Doliente: susurro ronco, sílabas sin voz, que se arrastra."""
    n, t = T(1.6)
    x = np.zeros(n)
    for k, (c0, c1) in enumerate(((2200, 3200), (1800, 2600), (2600, 3800), (1500, 2400))):
        i = int((0.05 + k * 0.36) * SR)
        sil = soplido(0.3, c0, c1, 0.5, 0.6, semilla=305 + k)
        x[i:i + len(sil)] += sil[: n - i] * (0.8 if k % 2 else 1.0)
    return sala(x, 1.4, 0.4, oscuro=0.6)


@ef("sombra_cruje", -5)
def _():
    """Acechador: crujido de huesos del cuello, chasquidos secos que se juntan."""
    n, t = T(0.7)
    x = np.zeros(n)
    for k, ti in enumerate((0.0, 0.08, 0.13, 0.22, 0.27, 0.41, 0.46)):
        g = golpe_seco(900 + 300 * (k % 3), 300, 0.05, 0.9, 4500)
        i = int(ti * SR)
        x[i:i + len(g)] += g[: n - i] * (0.6 + 0.4 * (k % 2))
    x = mix(x, crepitar(0.6, 80, 0.3, semilla=311))
    return sala(x, 0.6, 0.2)


@ef("sombra_grunido", -4)
def _():
    """Gruñido grave y húmedo (Acechador, Engendro)."""
    n, t = T(1.3)
    x = voz(70, 55, 1.3, "oaou", vib=0.08, ronco=0.9, curva=1.2)
    x = x * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    x += paso_bajo(ruido(n, 312), 400) * 0.4 * np.sin(np.pi * t / 1.3)
    return sala(x, 1.0, 0.3, oscuro=0.8)


@ef("sombra_latido", -4)
def _():
    """Ojo del Abismo: latido doble, grave y húmedo."""
    n, t = T(1.0)
    x = np.zeros(n)
    for ti, v in ((0.0, 1.0), (0.22, 0.7)):
        g = golpe_seco(70, 40, 0.25, 0.3, 400)
        i = int(ti * SR)
        x[i:i + len(g)] += g[: n - i] * v
    x = mix(x, burbujas(0.8, 5, 150, 400, semilla=313) * 0.15)
    return sala(x, 0.8, 0.25, oscuro=0.9)


@ef("sombra_roca", -4)
def _():
    """Gólem Abismal: rocas que se arrastran y crujen, con un retumbo."""
    n, t = T(1.4)
    x = paso_bajo(ruido(n, 314), 300) * 0.8 * (0.5 + 0.5 * np.sin(np.pi * t / 1.4))
    x = mix(x, crepitar(1.4, 60, 0.6, semilla=315))
    g = golpe_seco(60, 35, 0.5, 0.5, 300)
    x[: len(g)] += g * 0.8
    return sala(x, 1.2, 0.3, oscuro=0.85)


@ef("sombra_grito", -3)
def _():
    """Engendro del Velo: alarido de muchas gargantas, desafinado."""
    partes = []
    for k, (f0, f1) in enumerate(((180, 120), (240, 150), (320, 210), (150, 95))):
        partes.append(voz(f0, f1, 1.3, "aeao", vib=0.05 + 0.02 * k, ronco=0.6))
    x = mix(mix(*partes), soplido(1.3, 3000, 600, 0.7, 0.5, semilla=316) * 0.4)
    return sala(x, 1.5, 0.4, oscuro=0.7)


@ef("sombra_muerte", -4)
def _():
    """Muerte de la Sombra: un suspiro que se va hacia adentro, con un golpe sordo."""
    n, t = T(1.4)
    x = soplido(1.4, 200, 3000, 0.7, 0.9, semilla=317, curva=0.6)[::-1] * 0.9
    x = mix(x, voz(160, 60, 1.2, "aou", ronco=0.7) * 0.5)
    g = golpe_seco(80, 40, 0.3, 0.4, 500)
    x[-len(g):] += g * 0.7
    return sala(x, 1.4, 0.35, oscuro=0.85)


# ------------------------------------------------------------------ main
if __name__ == "__main__":
    nombres = sys.argv[1:] or list(EF)
    os.makedirs(SALIDA, exist_ok=True)
    for nombre in nombres:
        x = terminar(np.asarray(EF[nombre](), dtype=float))
        guardar(x, os.path.join(SALIDA, nombre + ".ogg"), calidad=5)
        print(f"{nombre}: {len(x) / SR:.2f} s")
    if not sys.argv[1:]:
        with open(os.path.join(SALIDA, "indice.json"), "w", encoding="utf-8") as f:
            json.dump({"volumen_db": VOL}, f, ensure_ascii=False, indent=1)
