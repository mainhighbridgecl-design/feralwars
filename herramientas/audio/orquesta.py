"""Pequeño sampler de orquesta para renderizar música del juego sin programas externos.

Lee los instrumentos .sfz de VSCO 2 Community Edition (muestras de orquesta reales,
licencia CC0: https://github.com/sgossner/VSCO-2-CE, rama SFZ) y mezcla notas con numpy:
elige la región por tecla y fuerza, cambia el tono remuestreando, aplica un envolvente
con crescendo, panea en el escenario y suma una reverb de sala por convolución.

Las muestras (5 GB) no van en el repo: clonar la rama SFZ en VSCO (variable de entorno
VSCO o /home/claude/muestras/vsco).
"""
import os
import random
import re
import wave

import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
VSCO = os.environ.get("VSCO", "/home/claude/muestras/vsco")
NOMBRES = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def _tecla(v):
    v = v.strip().lower()
    if v.lstrip("-").isdigit():
        return int(v)
    m = re.match(r"([a-g])([#b]?)(-?\d+)", v)
    n = NOMBRES[m.group(1)] + (1 if m.group(2) == "#" else -1 if m.group(2) == "b" else 0)
    return n + 12 * (int(m.group(3)) + 1)


def _leer_wav(ruta):
    w = wave.open(ruta)
    n, c, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        x = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        x = np.where(x >= 1 << 23, x - (1 << 24), x)
        a = x.astype(np.float32) / float(1 << 23)
    else:
        a = (np.frombuffer(raw, np.uint8).astype(np.float32) - 128) / 128.0
    a = a.reshape(-1, c)
    if c == 1:
        a = np.repeat(a, 2, axis=1)
    if sr != SR:
        t = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.stack([np.interp(t, np.arange(len(a)), a[:, k]) for k in range(2)], 1).astype(np.float32)
    return a


class Instrumento:
    """Un .sfz de VSCO: regiones con tecla, fuerza, tono y volumen."""

    _cache = {}

    def __init__(self, sfz, ataque=0.02, suelta=0.4, gan=1.0):
        self.ataque, self.suelta, self.gan = ataque, suelta, gan
        texto = open(os.path.join(VSCO, sfz), encoding="latin-1").read()
        texto = re.sub(r"//[^\n]*", "", texto)
        base = ""
        m = re.search(r"default_path=([^\n]+)", texto)
        if m:
            base = m.group(1).strip().replace("\\", "/")
        self.regiones = []
        glob, grupo, actual = {}, {}, None
        for linea in re.split(r"(<\w+>)|\n", texto):
            if not linea:
                continue
            linea = linea.strip()
            if linea.startswith("<"):
                actual = linea
                if actual == "<group>":
                    grupo = {}
                elif actual == "<region>":
                    self.regiones.append(dict(glob, **grupo))
                continue
            ops = dict((k, v.strip()) for k, v in re.findall(r"(\w+)=(.+?)(?=\s+\w+=|$)", linea))
            if not ops or actual is None:
                continue
            if actual == "<global>":
                glob.update(ops)
            elif actual == "<group>":
                grupo.update(ops)
            elif actual == "<region>":
                self.regiones[-1].update(ops)
        out = []
        for r in self.regiones:
            if "sample" not in r:
                continue
            lo = _tecla(r.get("lokey", r.get("key", "0")))
            hi = _tecla(r.get("hikey", r.get("key", "127")))
            out.append({
                "ruta": os.path.join(VSCO, base, r["sample"].replace("\\", "/")),
                "lo": lo, "hi": hi,
                "centro": _tecla(r.get("pitch_keycenter", r.get("key", str(lo)))),
                "vlo": int(r.get("lovel", 0)), "vhi": int(r.get("hivel", 127)),
                "vol": float(r.get("volume", 0)) + float(glob.get("volume", 0)) * 0,
                "afina": float(r.get("tune", 0)),
                "seq": int(r.get("seq_position", 1)),
            })
        self.regiones = out
        self.rnd = random.Random(len(out))

    def _region(self, m, vel):
        cand = [r for r in self.regiones if r["lo"] <= m <= r["hi"] and r["vlo"] <= vel <= r["vhi"]]
        if not cand:
            cand = [r for r in self.regiones if r["vlo"] <= vel <= r["vhi"]] or self.regiones
            d = min(abs(r["centro"] - m) for r in cand)
            cand = [r for r in cand if abs(r["centro"] - m) == d]
        return self.rnd.choice(cand)

    def muestra(self, ruta):
        if ruta not in Instrumento._cache:
            Instrumento._cache[ruta] = _leer_wav(ruta)
        return Instrumento._cache[ruta]

    def nota(self, m, vel, dur, cresc=(1.0, 1.0), ataque=None, suelta=None, desafina=0.0):
        """Devuelve el audio estéreo de una nota (dur en segundos) ya con envolvente."""
        r = self._region(m, int(max(1, min(127, vel))))
        s = self.muestra(r["ruta"])
        paso = 2 ** ((m - r["centro"] + (r["afina"] + desafina) / 100.0) / 12.0)
        ataque = self.ataque if ataque is None else ataque
        suelta = self.suelta if suelta is None else suelta
        largo = int((dur + suelta) * SR)
        maximo = int((len(s) - 2) / paso)
        if largo > maximo:
            largo = maximo
        t = np.arange(largo) * paso
        i = t.astype(np.int64)
        f = (t - i).astype(np.float32)[:, None]
        a = s[i] * (1 - f) + s[np.minimum(i + 1, len(s) - 1)] * f
        env = np.ones(largo, np.float32)
        na = min(largo, max(1, int(ataque * SR)))
        env[:na] *= np.linspace(0, 1, na) ** 1.5
        nd = min(largo, int(dur * SR))
        env[:nd] *= np.linspace(cresc[0], cresc[1], nd)
        env[nd:] *= cresc[1]
        nr = largo - nd
        if nr > 0:
            env[nd:] *= np.linspace(1, 0, nr) ** 2
        else:
            k = min(largo, int(0.05 * SR))
            env[-k:] *= np.linspace(1, 0, k)
        g = 10 ** (r["vol"] / 20.0) * (vel / 127.0) ** 1.3 * self.gan
        return a * (env * g)[:, None]


class Mezcla:
    def __init__(self, segundos):
        self.n = int(segundos * SR)
        self.seco = np.zeros((self.n, 2), np.float32)
        self.envio = np.zeros((self.n, 2), np.float32)

    def poner(self, audio, t, pan=0.0, rev=0.3, gan=1.0):
        i = int(t * SR)
        if i >= self.n:
            return
        a = audio[: self.n - i]
        ang = (pan + 1) * np.pi / 4
        izq, der = np.cos(ang) * 1.414, np.sin(ang) * 1.414
        # balance: sin perder el estéreo propio de la muestra
        b = a * gan
        b = np.stack([b[:, 0] * izq, b[:, 1] * der], 1)
        self.seco[i:i + len(b)] += b * (1 - rev * 0.5)
        self.envio[i:i + len(b)] += b * rev

    def sala(self, segundos=3.4, pre=0.025):
        """Reverb de sala grande: ruido con caída exponencial que se oscurece con el tiempo."""
        rnd = np.random.default_rng(3)
        n = int(segundos * SR)
        t = np.arange(n) / SR
        ir = np.zeros((n, 2), np.float32)
        for k in range(2):
            ruido = rnd.standard_normal(n).astype(np.float32)
            bajo = sosfilt(butter(2, 2500, fs=SR, output="sos"), ruido)
            mezcla_t = np.clip(t / 1.2, 0, 1)
            r = ruido * (1 - mezcla_t) + bajo * mezcla_t * 1.6
            ir[:, k] = r * np.exp(-t * 6.9 / segundos)
            for d, g in [(0.013, 0.5), (0.021, 0.35), (0.034, 0.3), (0.047, 0.22)]:
                j = int((d + 0.004 * k) * SR)
                ir[j, k] += g * 8
        ir[: int(pre * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum(0, keepdims=True))
        sos = butter(2, 160, "highpass", fs=SR, output="sos")
        envio = sosfilt(sos, self.envio, axis=0)
        mojado = np.stack([fftconvolve(envio[:, k], ir[:, k])[: self.n] for k in range(2)], 1)
        return self.seco + mojado.astype(np.float32) * 0.9

    @staticmethod
    def guardar_wav(audio, ruta):
        pico = np.abs(audio).max() + 1e-9
        a = audio / pico * 0.89
        with wave.open(ruta, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((a * 32767).astype("<i2").tobytes())
