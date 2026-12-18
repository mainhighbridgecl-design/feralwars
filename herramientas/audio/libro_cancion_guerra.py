"""Cuarta música del libro: «El Último Juramento», para orquesta.

Pedida por Rober: que parta suave, que después cambie a algo heroico, de guerra, y que
al final baje el ritmo y quede tranquilo, como si la guerra hubiera terminado, pero no
del todo. Pieza original en mi menor:

1. Suave (66): arpa, flauta y clarinete con el tema, cuerdas en piano.
2. Se acerca (acelera a 84): trémolo grave, redoble de timbal, llamada lejana de trompa.
3. Guerra (84): ostinato de cuerdas, redoblante, bombo, timbales; el tema vuelto heroico
   en las trompas, después en trompetas, violines y coro, hasta si mayor.
4. Calma inquieta (frena hasta 48): el tema en el violín solo, la trompa recuerda la
   guerra a lo lejos, el bombo sigue latiendo bajito y termina en un acorde abierto
   (mi menor con fa sostenido arriba y si en el bajo) que no se resuelve del todo.

Muestras de orquesta real (VSCO 2 CE, CC0) por orquesta.py; coro de FluidR3 (MIT).
Uso: python3 herramientas/audio/libro_cancion_guerra.py  -> juego/audio/musica/libro_guerra.ogg
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import orquesta as oq  # noqa: E402
import libro_cancion_epica as ep  # noqa: E402
from libro_cancion_epica import SITIO, frase, nota, voces  # noqa: E402

RAIZ = ep.RAIZ
SALIDA = os.path.join(RAIZ, "juego", "audio", "musica", "libro_guerra.ogg")
TMP = ep.TMP
rnd = ep.rnd

ep.ACORDES.update({"Em": "E G B", "B": "B D# F#", "Am": "A C E", "Bm": "B D F#", "Em9": "E G B F#"})


def tempos():
    """BPM de cada compás (48 compases)."""
    t = [66.0] * 10
    t += [70.0, 77.0]                       # 10-11 acelera
    t += [84.0] * 16                        # 12-27 guerra
    t += [80.0, 74.0, 68.0, 64.0, 60.0, 58.0, 56.0, 54.0, 51.0, 48.0, 46.0, 46.0]  # 28-39 frena
    return t


class Obra(ep.Obra):
    def __init__(self, I, segundos):
        super().__init__(I, segundos)
        self.bpm = tempos()
        self.ini = [0.0]
        for b in self.bpm:
            self.ini.append(self.ini[-1] + 4 * 60.0 / b)

    def t(self, compas, negra=0.0):
        compas += int(negra // 4)
        negra = negra % 4
        if compas >= len(self.bpm):
            return self.ini[-1] + ((compas - len(self.bpm)) * 4 + negra) * 60.0 / self.bpm[-1]
        return self.ini[compas] + negra * 60.0 / self.bpm[compas]

    def toca(self, parte, compas, negra, m, dur_negras, vel, cresc=(1.0, 1.0), nivel=1.0,
             legato=True, ins=None, ataque=None, suelta=None, sitio=None):
        ins_ = self.I[ins or parte]
        t0 = self.t(compas, negra)
        d = self.t(compas, negra + dur_negras) - t0 + (0.09 if legato else 0.0)
        a = ins_.nota(m, vel, d, cresc, ataque=ataque, suelta=suelta, desafina=rnd.uniform(-4, 4))
        pan, rev = SITIO[sitio or parte]
        self.mx.poner(a, max(0.0, t0 + rnd.uniform(-0.008, 0.012)), pan, rev, nivel)

    def colchon(self, compas, acordes, partes, vel, nivel=1.0, cresc=(1.0, 1.0), coro=0):
        for i, a in enumerate(acordes):
            trozos = a.split()
            for k, ac in enumerate(trozos):
                largo = 4 / len(trozos)
                neg = k * largo
                raiz, alto = voces(ac, 2, 57)
                for parte, notas in partes(raiz, alto).items():
                    for m in notas:
                        self.toca(parte.split(":")[0], compas + i, neg, m, largo, vel, cresc, nivel,
                                  sitio=parte.split(":")[-1] if ":" in parte else None)
                if coro:
                    _, alto_c = voces(ac, 3, 55)
                    t0 = self.t(compas + i, neg)
                    d = self.t(compas + i, neg + largo) - t0 + 0.15
                    for m in alto_c + [alto_c[0] + 12]:
                        self.coro.append((t0, m, d, coro))


def suaves(raiz, alto):
    return {"cb": [raiz], "vc": [raiz + 12], "vla": [alto[0] + 12 if alto[0] < 60 else alto[0], alto[2]]}


def componer(I):
    o = Obra(I, 175)
    # ---------------- 1. Suave (0-9)
    AC1 = ["Em", "C", "G", "D", "Em", "Am", "C D", "Em"]
    TEMA = ("E5:1.5 F#5:.5 G5:1 B5:1 | C6:2 B5:1 A5:1 | G5:1.5 A5:.5 B5:1 D6:1 | A5:3 F#5:1 |"
            "E5:1.5 F#5:.5 G5:1 B5:1 | C6:1 E6:1 D6:1 C6:1 | B5:1 A5:1 G5:1 F#5:1 | E5:4")
    for c in range(2):
        o.toca("cb", c, 0, nota("E2"), 4, 44, (0.5, 1.0) if c == 0 else (1, 1))
        o.toca("vc", c, 0, nota("B2"), 4, 40, (0.4, 1.0) if c == 0 else (1, 1))
        o.toca("vla", c, 0, nota("G3"), 4, 36, (0.3, 1.0) if c == 0 else (1, 1))
    for k, n in enumerate("E3 B3 E4 G4 B4 E5 B4 G4".split()):
        o.toca("arpa", 1, k * 0.5, nota(n), 2, 58 - k * 2, legato=False, nivel=0.9)
    o.melodia("fl", 2, TEMA, 64, nivel=1.0, oct_=-1)
    o.melodia("cl", 6, "r:4 | A4:2 G4:2 | G4:2 F#4:2 | G4:4", 52, nivel=0.7, oct_=-1)
    o.colchon(2, AC1, suaves, 40, 0.8)
    for i, ac in enumerate(AC1):
        raiz, alto = voces(ac.split()[0], 3, 55)
        pat = [raiz, raiz + 7, raiz + 12, alto[1] + 12, alto[2] + 12, alto[1] + 12]
        for k, m in enumerate(pat):
            o.toca("arpa", 2 + i, k * 0.66, m, 1.5, 48 + (8 if k == 0 else 0), legato=False, nivel=0.75)

    # ---------------- 2. Se acerca (10-11)
    for c in (10, 11):
        o.toca("vc_tr", c, 0, nota("E3"), 4, 50 + (c - 10) * 30, (0.6, 1.2))
        o.toca("cb", c, 0, nota("E2"), 4, 54 + (c - 10) * 30, (0.6, 1.2))
        o.toca("vln_tr", c, 0, nota("B4"), 4, 40 + (c - 10) * 35, (0.5, 1.25), nivel=0.7)
    o.toca("timp_r", 10, 0, nota("E2"), 8, 50, (0.3, 1.3))
    o.melodia("cor", 10, "E4:1 B4:1 B4:2 | r:4", 70, nivel=0.7, arco=False)
    o.toca("perc", 11, 0, 48, 4, 80, legato=False, nivel=1.1)       # platillo que crece
    for g in (2, 2.5, 3, 3.25, 3.5, 3.75):
        o.toca("perc", 11, g, 38, 0.25, 60 + g * 10, legato=False, nivel=0.9)

    # ---------------- 3. Guerra (12-27)
    G0 = 12
    ACG = ["Em", "C", "D", "Em", "Em", "C", "Am", "B",
           "C", "D", "Bm", "Em", "C", "D", "B", "B"]
    H1 = ("E4:1 B4:1 B4:2 | C5:1 B4:1 A4:1 G4:1 | A4:1.5 B4:.5 A4:1 F#4:1 | G4:2 E4:2 |"
          "E4:1 B4:1 E5:2 | E5:1 D5:1 C5:1 B4:1 | C5:1 B4:1 A4:1 E4:1 | F#4:2 D#5:2")
    H2 = ("E5:2 G5:1 E5:1 | F#5:2 A5:1 F#5:1 | D5:1.5 E5:.5 F#5:1 B4:1 | E5:4 |"
          "G5:2 E5:1 C5:1 | A5:2 F#5:1 D5:1 | D#5:2 F#5:1 B5:1 | B5:4")
    o.melodia("cor", G0, H1, 98, nivel=1.25)
    o.melodia("cor", G0, H1, 90, nivel=0.9, oct_=-1)
    o.melodia("vc", G0 + 4, " | ".join(H1.split("|")[4:]), 80, nivel=0.6, oct_=-1)
    o.melodia("tpt", G0 + 8, H2, 106, nivel=1.1, oct_=-1)
    o.melodia("cor", G0 + 8, H2, 100, nivel=1.1, oct_=-1)
    o.melodia("vln", G0 + 8, H2, 104, nivel=1.15)
    o.melodia("vln", G0 + 8, H2, 96, nivel=0.7, oct_=1, sitio="vln2")
    o.colchon(G0 + 8, ACG[8:], lambda r, a: {"vla": [a[0], a[2]], "tbn": [a[0] - 12, a[1] - 12]}, 88, 0.9, coro=84)
    for i, ac in enumerate(ACG):
        raiz, alto = voces(ac, 1, 60)
        fuerte = 1.0 if i >= 8 else 0.85
        pat = [raiz + 36, raiz + 43, raiz + 48, raiz + 43] if raiz + 48 <= 86 else [raiz + 24, raiz + 31, raiz + 36, raiz + 31]
        for j in range(8):
            o.toca("vln_sp", G0 + i, j * 0.5, pat[j % 4], 0.45, (84 + (12 if j % 2 == 0 else 0)) * fuerte, legato=False, nivel=0.75)
            o.toca("vc_sp", G0 + i, j * 0.5, raiz + 24 if j % 2 == 0 else raiz + 31, 0.45, 88 * fuerte, legato=False, nivel=0.8)
        o.toca("cb", G0 + i, 0, raiz + 12, 4, 90 * fuerte)
        o.toca("tuba", G0 + i, 0, raiz + 12, 2, 86 * fuerte, nivel=0.8)
        tim = raiz + 24 if raiz + 24 <= 55 else raiz + 12
        for g, v in [(0, 104), (1.5, 82), (2, 96), (3, 84), (3.5, 80)]:
            o.toca("timp", G0 + i, g, tim, 0.5, v * fuerte, legato=False)
        for g, v in [(0, 100), (2, 92)]:
            o.toca("perc", G0 + i, g, 36, 1, v * fuerte, legato=False, nivel=1.3)
        # redoblante de marcha
        for g, v in [(0, 70), (1, 52), (1.5, 48), (1.75, 54), (2, 66), (3, 52), (3.5, 50), (3.75, 58)]:
            o.toca("perc", G0 + i, g, 38, 0.2, v * fuerte, legato=False, nivel=0.55)
        if i % 2 == 1 and i < 8:
            for m in alto:
                o.toca("tbn", G0 + i, 3, m - 12, 1, 96, legato=False, nivel=0.8, ataque=0.01)
    o.toca("perc", G0, 0, 49, 4, 104, legato=False, nivel=1.2)
    o.toca("perc", G0 + 8, 0, 49, 4, 112, legato=False, nivel=1.4)
    o.toca("perc", G0 + 14, 0, 50, 8, 96, legato=False, nivel=1.3)
    o.toca("timp_r", G0 + 14, 0, nota("B1"), 8, 90, (0.6, 1.3))
    for g in (0, 1, 2, 2.5, 3, 3.5):
        o.toca("perc", G0 + 15, g, 36, 1, 110, legato=False, nivel=1.4)

    # ---------------- 4. Calma inquieta (28-39)
    C0 = 28
    o.toca("perc", C0, 0, 49, 6, 96, legato=False, nivel=1.2)   # el último golpe de la guerra
    for m in [nota("E2"), nota("B2"), nota("E3"), nota("G3"), nota("B3"), nota("E4")]:
        o.toca("cb" if m < 45 else "vc" if m < 57 else "vla", C0, 0, m, 4, 84, (1.0, 0.35))
    ACC = ["Em", "C", "Am", "Em", "C", "D", "Em", "C", "Em9", "Em9"]
    o.colchon(C0 + 1, ACC[:8], suaves, 40, 0.75, coro=38)
    o.melodia("solo", C0 + 2, ("E5:1.5 F#5:.5 G5:1 B5:1 | C6:2 B5:1 A5:1 | G5:1.5 A5:.5 B5:1 G5:1 | E5:4 |"
                              "C5:1.5 D5:.5 E5:2 | B4:4"), 66, nivel=1.0, oct_=-1)
    # la trompa recuerda la guerra, lejos
    o.melodia("cor", C0 + 6, "E4:1 B4:1 B4:2 | r:4", 52, nivel=0.5, arco=False, sitio="cor")
    # el bombo sigue latiendo
    for c, v in [(C0 + 1, 64), (C0 + 3, 56), (C0 + 5, 50), (C0 + 7, 46), (C0 + 9, 52), (C0 + 11, 44)]:
        o.toca("perc", c, 0, 36, 1, v, legato=False, nivel=0.9)
        o.toca("timp", c, 0, nota("E2") + 12, 1, v - 4, legato=False, nivel=0.7)
    # final abierto: mi menor con fa# arriba y si en el bajo; no se resuelve
    F0 = C0 + 9
    o.toca("cb", F0, 0, nota("B1") + 12, 12, 50, (1.0, 0.3))
    o.toca("vc", F0, 0, nota("E3"), 12, 46, (1.0, 0.3))
    o.toca("vla", F0, 0, nota("G3"), 12, 42, (1.0, 0.3))
    o.toca("vln", F0, 0, nota("B4"), 12, 40, (1.0, 0.3))
    o.toca("vln", F0, 0, nota("F#5"), 12, 38, (1.0, 0.25), sitio="vln2")
    for k, n in enumerate("E3 B3 E4 F#4 G4 B4".split()):
        o.toca("arpa", F0, k * 0.4, nota(n), 4, 50, legato=False, nivel=0.8)
    o.toca("timp_r", F0, 0, nota("B1") + 12, 10, 40, (0.8, 0.05))
    o.toca("cl", F0 + 1, 0, nota("D#4"), 2, 40, (0.8, 0.6), nivel=0.55)   # una nota que queda en el aire
    o.toca("cl", F0 + 1, 2, nota("E4"), 3, 38, (0.6, 0.2), nivel=0.55)
    return o


def main():
    os.makedirs(TMP, exist_ok=True)
    I = ep.cargar()
    o = componer(I)
    coro = ep.coro_wav(o)
    rms = np.sqrt((coro ** 2).mean()) + 1e-9
    o.mx.poner(coro * (0.04 / rms), 0.0, 0.0, 0.55, 1.0)
    audio = o.mx.sala(3.8)
    fin = int((o.t(40) + 6.0) * oq.SR)
    print("duración %.1f s" % (fin / oq.SR))
    audio = audio[:fin]
    vivo = np.where(np.abs(audio).max(1) > np.abs(audio).max() * 0.004)[0]
    audio = audio[: min(len(audio), vivo[-1] + int(1.0 * oq.SR))]
    print("recortada a %.1f s" % (len(audio) / oq.SR))
    wav = os.path.join(TMP, "libro_guerra.wav")
    oq.Mezcla.guardar_wav(audio, wav)
    filtros = ("highpass=f=28,acompressor=threshold=-20dB:ratio=2:attack=30:release=400,"
               "loudnorm=I=-18:TP=-1.5:LRA=15,areverse,afade=t=in:d=3,areverse")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", filtros, "-ar", "44100",
                    "-c:a", "libvorbis", "-q:a", "7", SALIDA], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SALIDA, "-c:a", "libmp3lame", "-q:a", "1",
                    os.path.join(TMP, "libro_guerra.mp3")], check=True)
    print("escrito", SALIDA)


if __name__ == "__main__":
    main()
